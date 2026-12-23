"""Schedule fixed heat using day-ahead Ontario prices. See README.md."""

import csv
import hashlib
import sys
from datetime import datetime
from math import sqrt
from pathlib import Path

import numpy as np
import scipy.sparse as sp
from scipy.optimize import brentq, linprog

from read_reports import KEYS, require

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from storage import Model, Plant, check

SHA = "2b5437bc098cfb1385c1304840c16b3ef62122be2024b96643ae672a0d31f605"
PLANT = Plant(store=8, eta_c=sqrt(0.95), eta_d=sqrt(0.95), cyclic=False)


def hourly():
    path = HERE / "hourly.csv"
    require(hashlib.sha256(path.read_bytes()).hexdigest() == SHA, "input hash")
    with path.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(line for line in f if not line.startswith("#")))
    require([(r["date"], int(r["he"])) for r in rows] == KEYS, "hour order")
    require([r["status"] for r in rows] == ["Final"] * 1320 + ["Preliminary"] * 144, "LFDA status")
    require(all(datetime.fromisoformat(r["created"]).hour < 16 for r in rows), "created before cut")

    def col(name):
        return np.array([int(r[name]) for r in rows])

    da = col("da_cents")
    lf = col("lfda_cents")
    require(min(da) > 0 and min(da + lf) > 0, "this test assumes strictly positive prices")
    require(max(col("gas_quality")) < 0, "gas quality")
    return da / 100, (da + lf) / 100, col("gas_mwh"), col("total_mwh"), col("net_mw")


def audit(x, start=0, plant=PLANT):
    e, _, c, d, s = x
    prev = np.r_[start, s[:-1]]
    require(
        x.min() > -1e-7
        and np.max(
            x
            - np.array([plant.import_cap, 0.0, plant.charge, plant.discharge, plant.store])[:, None]
        )
        < 1e-7,
        "physical limits",
    )
    require(max(abs(plant.cop * e - c + d - plant.demand)) < 1e-7, "heat service")
    require(max(abs(s - plant.retention * prev - plant.eta_c * c + d / plant.eta_d)) < 1e-7, "tank")
    require(max(np.minimum(c, d)) < 1e-7 and abs(s[-1]) < 1e-7, "overlap or final stock")


def block(price, start=0, plant=PLANT):
    n = len(price)
    m = Model(plant, n)
    m.b[n] = plant.retention * start
    obj = m.cost_vector(price)
    x, cert = m.solve(obj)
    check(cert, 1, 1e-6)
    require(abs(cert["gap"]) < 1e-6, "objective gap")
    x = x.reshape(5, n)
    audit(x, start, plant)
    return x


def schedule(price, rule, plant=PLANT):
    n = len(price)
    require(n % 24 == 0 and n >= 48, "two or more complete days")
    if rule == "whole":
        return block(price, plant=plant)
    require(rule in ("reset", "roll"), "unknown rule")
    out = np.empty((5, n))
    pos = 0
    stock = 0.0
    # At 16:00 EST take the next file and replan through the following midnight.
    # Until then the last eight planned hours are provisional.
    for end in range(24, n + 1, 24):
        stop = end - 8 if rule == "roll" and end < n else end
        decision = block(price[pos:end], stock, plant)
        out[:, pos:stop] = decision[:, : stop - pos]
        pos = stop
        stock = out[4, stop - 1]
    audit(out, plant=plant)
    return out


def net_rate(price, gas, net):
    # Same bins and fallback as ca_isone_dispatch.fit_mefs.
    dn, dc = np.diff(net), 400 * np.diff(gas)
    bins = np.searchsorted([0.0, 30.0, 70.0], price)
    out = np.empty(len(price))
    for k in np.unique(bins):
        mask = bins[1:] == k
        if mask.sum() < 25 or np.std(dn[mask]) <= 1:
            mask = np.ones(len(dn), bool)
        out[bins == k] = max(0, float(np.polyfit(dn[mask], dc[mask], 1)[0]))
    return out


def check_schedule(price, rule, e):
    """Independent reduction to electricity and discharge-ready inventory."""

    def optimize(initial, px):
        n = len(px)
        # y = eta_d * s. With price positive, minimal e makes at least one
        # inequality tight. y - rho*y_prev = min(2.5*e-1, .95*(2.5*e-1)).
        a = sp.diags([np.ones(n), np.full(n - 1, -0.999)], [0, -1], format="csr")
        rhs = np.zeros(n)
        rhs[0] = 0.999 * initial
        rows = sp.vstack([sp.hstack([a, -2.5 * k * sp.eye(n)]) for k in (1, 0.95)], format="csr")
        bounds = [(0, 8 * sqrt(0.95))] * (n - 1) + [(0, 0)] + [(0, 0.8)] * n
        res = linprog(
            np.r_[np.zeros(n), px],
            A_ub=rows,
            b_ub=np.r_[rhs - 1, rhs - 0.95],
            bounds=bounds,
            method="highs-ipm",
            options={"primal_feasibility_tolerance": 1e-9, "dual_feasibility_tolerance": 1e-9},
        )
        require(res.success, "reduced LP solve")
        state, use = res.x.reshape(2, n)
        q = use * 2.5 - 1
        require(
            max(abs(state - 0.999 * np.r_[initial, state[:-1]] - np.minimum(q, 0.95 * q))) < 1e-8,
            "reduced LP balance",
        )
        return use, state

    n = len(price)
    if rule == "whole":
        alt = optimize(0, price)[0]
    elif rule == "reset":
        alt = np.hstack([optimize(0, x)[0] for x in price.reshape(-1, 24)])
    else:
        prior = 0.0
        segments = []
        for i in [0, *range(16, n - 8, 24)]:
            end = 24 if i == 0 else i + 32
            decision, state = optimize(prior, price[i:end])
            keep = 16 if i == 0 else (32 if end == n else 24)
            segments.append(decision[:keep])
            prior = state[keep - 1]
        alt = np.concatenate(segments)
    require(len(alt) == len(e) and max(abs(alt - e)) < 1e-7, "different hourly dispatch")
    return max(abs(alt - e))


def diagnostics(delta, gas, total, avg, nl):
    charged = np.maximum(delta, 0)
    avoided = np.maximum(-delta, 0)
    for title, rate in [("average", avg), ("net-load slope", nl)]:
        print(
            title,
            "charge/avoid kg/MWh",
            np.average(rate, weights=charged),
            np.average(rate, weights=avoided),
            file=sys.stderr,
        )
    print(
        "charge/avoid MWh",
        charged.sum(),
        avoided.sum(),
        "break-even ratio",
        charged.sum() / avoided.sum(),
        file=sys.stderr,
    )
    for period in [slice(0, 744), slice(744, None)]:
        print(
            "average change, %",
            100 * (delta[period] @ avg[period]) / (0.4 * avg[period].sum()),
            file=sys.stderr,
        )

    # Perturb only gas, also updating total output. Each hourly rate
    # increases with gas, so the worst sign follows the change in imports.
    require(gas.min() > 100 and min(total - gas) > 0, "gas sensitivity")

    def worst(eps):
        x = eps * np.sign(delta)
        return delta @ (400 * (gas + x) / (total + x))

    require(worst(44.21) < 0 < worst(44.22), "gas error bracket")
    print(
        "average delta kg", worst(0), "sign threshold MWh/h", brentq(worst, 0, 100), file=sys.stderr
    )


def run(data, days, writer):
    da, actual, gas, total, net = [z[: days * 24] for z in data]
    base = np.full(days * 24, 0.4)
    avg = 400 * gas / total
    nl = net_rate(actual, gas, net)
    best = None
    max_error = 0.0
    for label, signal in [("OEMP", actual), ("DA", da)]:
        for rule in ("whole", "reset", "roll"):
            x = schedule(signal, rule)
            e = x[0]
            max_error = max(max_error, check_schedule(signal, rule, e))
            delta = e - base
            bill = actual @ e
            saved = -actual @ delta
            if best is None:
                best = saved
            require(
                0 < saved <= best + 1e-6 and abs(bill + saved - base @ actual) < 1e-6, "settlement"
            )
            fields = [
                base @ actual,
                bill,
                saved,
                100 * saved / (base @ actual),
                100 * saved / best,
                delta.sum(),
                100 * delta.sum() / base.sum(),
                100 * (avg @ delta) / (avg @ base),
                100 * (nl @ delta) / (nl @ base),
            ]
            writer.writerow([days, label, rule, *(f"{z:.6f}" for z in fields)])
            if days == 55 and label == "DA" and rule == "roll":
                print("nights with heat remaining", sum(x[4, 23::24] > 1e-7), file=sys.stderr)
                diagnostics(delta, gas, total, avg, nl)
    print(days, "days, max import discrepancy MW", max_error, file=sys.stderr)


def main():
    data = hourly()
    da, actual = data[:2]
    for period in (slice(0, 744), slice(744, None)):
        print(
            "mean DA, LFDA and OEMP CAD/MWh",
            *[v[period].mean() for v in (da, actual - da, actual)],
            file=sys.stderr,
        )
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        [
            "days",
            "signal",
            "horizon",
            "base_cad",
            "bill_cad",
            "saved_cad",
            "saved_pct",
            "pct_of_best",
            "extra_mwh",
            "extra_pct",
            "avg_pct",
            "net_load_pct",
        ]
    )
    for days in (55, 61):
        run(data, days, writer)


if __name__ == "__main__":
    main()
