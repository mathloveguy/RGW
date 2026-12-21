#!/usr/bin/env python3
"""Joint hourly service and cost threshold for a seven-month Jim Bridger 3 option."""

import argparse
import csv
import gzip
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import eye, hstack, vstack

from bridger_service import wind_output, sun_output, scale_to, WIND, SOLAR, SHARE
from michigan_cems import write

ROOT = Path(__file__).resolve().parent
P = 600.0
E = 2400.0
ETA = 0.85
K = 14.023e6
C = 68.604


def profiles(path):
    with gzip.open(path, "rt") as f:
        rows = list(csv.DictReader(f))
    t = np.array([r["hour_mst"] for r in rows])
    assert np.array_equal(
        t, np.arange("2006-01-01", "2026-01-01", dtype="datetime64[h]").astype(str)
    )

    def get(k):
        return np.array([float(r[k] or "nan") for r in rows])

    old = t < "2024"
    v, q = get("wind_100m_ms"), get("ghi_wm2")
    wind = WIND * wind_output(v, scale_to(wind_output, v[old], 0.39))
    solar = SOLAR * sun_output(q, scale_to(sun_output, q[old], 0.28))
    target = SHARE * (get("n3_mwh") + get("n4_mwh"))
    w, s = get("pace_wind_mw"), get("pace_solar_mw")

    def match(x, source, cap):
        def power(z, m):
            return np.minimum(m * z, cap)

        z = np.maximum(0, x)
        out = power(z, scale_to(power, z, source.mean()))
        assert abs(out.sum() - source.sum()) < 0.1
        return out

    for y in range(2022, 2026):
        ix = (t >= str(y)) & (t < str(y + 1))
        regional = match(w[ix], wind[ix], WIND) + match(s[ix], solar[ix], SOLAR)
        yield (
            y,
            t[ix],
            {
                "local": target[ix] - wind[ix] - solar[ix],
                "regional": target[ix] - regional,
                "wind_delayed": target[ix] - solar[ix],
            },
        )


def firm(net, special, energy=E, free_start=False, green=False):
    # Bound deficits relative to full charge. Initial and final half-full unless stress-testing.
    # If free_start, allow a full battery at entry and an empty one at exit.
    def valid(f):
        x = net - f - special
        if x.max() > P:
            return False
        charge = np.minimum(P, np.maximum(-x, 0))
        if green:
            charge = np.minimum(charge, np.maximum(-net, 0))
        draw = np.maximum(x, 0) - ETA * charge
        raw = np.cumsum(draw) + (0 if free_start else energy / 2)
        gap = raw - np.minimum(0, np.minimum.accumulate(raw))
        return gap.max() <= energy and (free_start or gap[-1] <= energy / 2)

    lo, hi = 0.0, max(float(net.max()), 0.0)
    assert valid(hi)
    if valid(lo):
        return 0.0
    for _ in range(28):
        mid = (lo + hi) / 2
        if valid(mid):
            hi = mid
        else:
            lo = mid
    return hi


def limits(path):
    for y, t, profiles_y in profiles(path):
        active = 349.0 * (t >= f"{y}-06-01")
        assert (active > 0).sum() == 5136
        for name, net in profiles_y.items():
            a = firm(net, 0)
            b = firm(net, active)
            pre = t < f"{y}-06-01"
            lower = firm(net[pre], 0, free_start=True)
            assert b + 0.0001 >= lower and a + 0.0001 >= b
            rec = dict(
                year=y,
                profile=name,
                firm_without_mw=round(a, 4),
                firm_with_mw=round(b, 4),
                best_pre_june_mw=round(lower, 4),
                green_without_mw=round(firm(net, 0, green=True), 4),
                green_with_mw=round(firm(net, active, green=True), 4),
                eight_hour_without_mw=round(firm(net, 0, energy=2 * E), 4),
                eight_hour_with_mw=round(firm(net, active, energy=2 * E), 4),
            )
            yield rec, net, active


def heat_budgets(year, active):
    from datetime import datetime, timedelta
    from bridger_daily import group, remaining, HR
    from scipy.sparse import csr_matrix

    with (ROOT / "bridger_daily.csv").open() as f:
        rows = {r["day"]: r for r in csv.DictReader(f)}
    t0 = datetime(year, 1, 1)
    ix = np.flatnonzero(active)
    days = [group(t0 + timedelta(hours=int(t))).isoformat() for t in ix]
    keys = sorted(set(days))
    pos = {k: i for i, k in enumerate(keys)}
    # A daily ceiling on MWh, reserving two thirds of units 1 and 2 heat for PacifiCorp.
    # The full baseline day is included even when only some hours permit new operation.
    n = len(active)
    mat = csr_matrix((np.ones(len(ix)), ([pos[d] for d in days], ix + n)), shape=(len(keys), 5 * n))
    return mat, np.array([remaining(rows[k]) / HR for k in keys])


def schedule(net, cap, active, c, price, limit=None):
    # One block each for standing supply, converted gas, charge, discharge and pre-hour storage.
    n = len(net)
    I = eye(n, format="csr")
    Z = I * 0
    A = vstack(
        [
            hstack([Z, Z, -ETA * I, I, I[np.roll(np.arange(n), -1)] - I]),
            hstack([Z, Z, Z, Z, I]).getrow(0),
        ]
    )
    B = hstack([-I, -I, I, -I, Z])
    ub = np.r_[np.full(n, cap), active, np.full(2 * n, P), np.full(n, E)]
    cost = np.r_[np.full(n, price), np.full(n, c), np.zeros(3 * n)]
    rhs = -net
    if limit is not None:
        B = vstack([B, limit[0]])
        rhs = np.r_[rhs, limit[1]]
    run = linprog(
        cost,
        A_ub=B,
        b_ub=rhs,
        A_eq=A,
        b_eq=np.r_[np.zeros(n), E / 2],
        bounds=np.column_stack((np.zeros(len(ub)), ub)),
        method="highs",
    )
    if not run.success:
        raise ValueError(run.message)
    dual = rhs @ run.ineqlin.marginals + E / 2 * run.eqlin.marginals[-1] + ub @ run.upper.marginals
    assert abs(run.fun - dual) < 0.01
    if limit is not None:
        assert np.max(limit[0] @ run.x - limit[1]) < 1.0e-5
    g, v, ch, dis, s = np.split(run.x, 5)
    assert abs(s[0] - E / 2) < 1e-5
    assert abs(s + ETA * ch - dis - np.roll(s, -1)).max() < 1e-5
    assert (g + v + dis - net - ch).min() > -1e-5
    assert np.minimum(ch, dis).max() < 1e-5
    return g.sum(), v.sum()


def threshold(net, active, cap, limit=None):
    base, _ = schedule(net, cap, active * 0, C, C)
    # Minimize (K+c*converted)/(base-standing) by fractional programming.
    # Each dispatch at price p finds the greatest energy saving achievable at p.
    # A positive displacement yields a break-even upper bound for the next step.
    price = C + 1000.0
    for _ in range(15):
        firm_mwh, gas = schedule(net, cap, active, C, price, limit)
        avoided = base - firm_mwh
        assert avoided > 0
        if abs(price * avoided - C * gas - K) < 0.01:
            break
        price = (K + C * gas) / avoided
    else:
        raise ValueError("No break-even solution")
    return dict(
        cap_mw=cap,
        base_mwh=round(base, 2),
        standing_mwh=round(firm_mwh, 2),
        gas_mwh=round(gas, 2),
        displaced_mwh=round(avoided, 2),
        standing_price=round(price, 4),
        spread=round(price - C, 4),
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", type=Path, default=ROOT / "bridger_hourly.csv.gz")
    ap.add_argument("--save", type=Path)
    args = ap.parse_args()
    cases = list(limits(args.input))
    full = []
    for r, net, active in cases:
        name = r["profile"]
        if name == "wind_delayed":
            full.append(
                dict(
                    r,
                    cap_mw="",
                    base_mwh="",
                    standing_mwh="",
                    gas_mwh="",
                    displaced_mwh="",
                    standing_price="",
                    spread="",
                )
            )
        else:
            cap = max(
                492,
                int(
                    np.ceil(
                        max(row["firm_without_mw"] for row, _, _ in cases if row["profile"] == name)
                    )
                ),
            )
            full.append({**r, **threshold(net, active, cap)})
        rec = full[-1]
        rec.update(fuel_ceiling_spread="", fuel_ceiling_gas_mwh="", fuel_ceiling_displaced_mwh="")
        if r["year"] >= 2024 and name != "wind_delayed":
            limited = threshold(net, active, cap, heat_budgets(r["year"], active))
            rec.update(
                fuel_ceiling_spread=limited["spread"],
                fuel_ceiling_gas_mwh=limited["gas_mwh"],
                fuel_ceiling_displaced_mwh=limited["displaced_mwh"],
            )
        print(*rec.values(), flush=True)
    if args.save:
        args.save.mkdir(exist_ok=True, parents=True)
        write(args.save / "bridger_bid.csv", full)
