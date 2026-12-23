"""Monthly peak pricing for the Ontario heat storage model. See DEMAND.md."""

import csv
import sys
from dataclasses import replace

import numpy as np
import scipy.sparse as sp
from scipy.optimize import linprog

from settlement import PLANT, Model, audit, block, check, hourly, require, schedule
from storage import certify

BASE = PLANT.demand / PLANT.cop
RATE = 7.6543  # CAD/kW-month, distribution only
GA_PLAN = 60.0  # fixed scenario, CAD/MWh
MONTHS = [("Oct", slice(0, 744), 64.55), ("Nov", slice(744, 1464), 55.08)]


def peak_plan(price, rate, stock=0.0, incurred=BASE):
    """Add a bounded peak variable to the physical dispatch LP."""
    n = len(price)
    m = Model(PLANT, n)
    m.b[n] = PLANT.retention * stock
    cost = np.r_[m.cost_vector(price), 1000 * rate]
    a = sp.hstack([m.A, sp.csr_matrix((2 * n, 1))], format="csr")
    limit = sp.hstack([sp.eye(n, 5 * n), -np.ones((n, 1))], format="csr")
    rhs = np.zeros(n)
    lo, hi = np.r_[m.lb, incurred], np.r_[m.ub, PLANT.import_cap]
    result = linprog(cost, A_ub=limit, b_ub=rhs, A_eq=a, b_eq=m.b,
                     bounds=np.c_[lo, hi], method="highs",
                     options={"primal_feasibility_tolerance": 1e-9,
                              "dual_feasibility_tolerance": 1e-9})
    require(result.success, result.message)
    cert = certify(cost, a, m.b, lo, hi, result.x, result.eqlin.marginals,
                   limit, rhs, result.ineqlin.marginals)
    check(cert, 1, 1e-6)
    require(abs(cert["gap"]) < 1e-6 and cert["resid_ub"] < 1e-8, "peak certificate")
    x = result.x[:-1].reshape(5, n)
    audit(x, stock)
    require(abs(result.x[-1] - max(incurred, max(x[0]))) < 1e-8, "incorrect billed peak")
    return x


def myopic(price, rate):
    """Replan at 16:00 with the incurred peak and no value beyond the next midnight."""
    n = len(price)
    pos, stock, incurred = 0, 0.0, BASE
    out = np.empty((5, n))
    for end in range(24, n + 1, 24):
        stop = end - 8 if end < n else n
        x = peak_plan(price[pos:end], rate, stock, incurred)
        out[:, pos:stop] = x[:, :stop - pos]
        incurred = max(incurred, max(out[0, pos:stop]))
        stock, pos = out[4, stop - 1], stop
    audit(out)
    return out


def entry_rate(price):
    """First kW of extra peak, using the best discounted future sale per hour."""
    require(min(price) > 0, "positive prices required")
    rho = PLANT.retention
    eta = PLANT.eta_c * PLANT.eta_d
    future = np.zeros(len(price))
    for t in range(len(price) - 2, -1, -1):
        future[t] = rho * max(price[t + 1], future[t + 1])
    return np.maximum(eta * future - price, 0).sum() / 1000


def bill_change(price, e, rate):
    energy = price @ (e - BASE)
    peak = 1000 * rate * (max(e) - BASE)
    return energy, peak, energy + peak


def background_check(price, e, rate):
    """Sharp range of the change in metered peak over unknown background shapes."""
    kw = 1000 * (e - BASE)
    cutoff = -price @ (e - BASE) / rate
    for spread in (0, 40, 50, 200):
        low = max(min(kw), max(kw) - spread)
        # Put the background peak in one hour, first coincident with the
        # smallest pump load, then coincident with the largest.
        for hour, target in [(kw.argmin(), low), (kw.argmax(), max(kw))]:
            other = np.zeros(len(kw))
            other[hour] = spread
            require(abs(max(other + kw) - max(other) - target) < 1e-7, "meter envelope")
    print("break-even peak increase kW", cutoff, "minimum background spread kW",
          max(0, max(kw) - cutoff), file=sys.stderr)


def check_entry(price):
    threshold = entry_rate(price)
    # The small-cap solution is below the tank and discharge limits for any
    # routing of at most n charges. Compare its slope to the upper bound.
    delta = 0.0001
    require(delta * len(price) * PLANT.cop < min(PLANT.store, PLANT.discharge), "small step")
    x = block(price, plant=replace(PLANT, import_cap=BASE + delta))
    require(abs((BASE - x[0]) @ price - 1000 * delta * threshold) < 1e-6, "slope mismatch")
    off = peak_plan(price, threshold + 0.01)
    require(max(abs(off[0] - BASE)) < 1e-7, "positive use above threshold")
    return threshold


def reduced_cost(price, rate):
    """Independent LP in discharge-ready heat, electricity and peak imports."""
    n = len(price)
    # Inventory change cannot exceed the smaller of the charging and
    # discharging lines. With positive prices the tightest line binds.
    eye = sp.eye(n, format="csr")
    diff = sp.diags([np.ones(n), np.full(n - 1, -0.999)], [0, -1])
    zero = sp.csr_matrix((n, 1))
    rows = [sp.hstack([diff, -2.5 * k * eye, zero]) for k in (1, 0.95)]
    rows.append(sp.hstack([sp.csr_matrix((n, n)), eye, -np.ones((n, 1))]))
    bounds = [(0, 8 * np.sqrt(0.95))] * (n - 1) + [(0, 0)] + [(0, 0.8)] * (n + 1)
    res = linprog(np.r_[np.zeros(n), price, 1000 * rate],
                  A_ub=sp.vstack(rows, format="csr"),
                  b_ub=np.repeat([-1, -0.95, 0], n), bounds=bounds, method="highs-ipm",
                  options={"primal_feasibility_tolerance": 1e-9, "dual_feasibility_tolerance": 1e-9})
    require(res.success, "reduced model")
    y, e = res.x[:n], res.x[n:2 * n]
    q = 2.5 * e - 1
    require(max(abs(y - 0.999 * np.r_[0, y[:-1]] - np.minimum(q, 0.95 * q))) < 1e-7,
            "reduced model balance")
    require(abs(max(e) - res.x[-1]) < 1e-7, "reduced peak")
    return res.fun


def verified_best(actual, rate):
    best = peak_plan(actual, rate)
    full = best[0] @ actual + 1000 * rate * max(best[0])
    gap = abs(full - reduced_cost(actual, rate))
    require(gap < 1e-6, "reduced cost mismatch")
    return best


def run():
    da, settlement = hourly()[:2]
    prior = {}
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["month", "cad_per_kw", "rule", "peak_kw", "extra_mwh", "oemp_saved_cad",
                     "ga_extra_cad", "peak_extra_cad", "net_saved_cad", "prelim_abs_mwh"])
    for month, sl, ga in MONTHS:
        # Two independent calendar months, empty at both ends.
        day, oemp = da[sl], settlement[sl]
        actual, signal = oemp + ga, day + GA_PLAN
        first = max(entry_rate(signal[max(0, end - 32):end]) for end in range(24, len(day) + 1, 24))
        require(first < RATE, "myopic entry is possible")
        print(month, "entry rates, monthly and max rolling", check_entry(actual), first, file=sys.stderr)
        fixed = {f"cap_{kw}": schedule(signal, "roll", replace(PLANT, import_cap=kw / 1000))
                 for kw in (450, 500, 600, 700, 800)}
        energy_only = schedule(day, "roll")
        background_check(actual, energy_only[0], RATE)
        # Second rate is an explicit sensitivity, not a tariff reconstruction.
        for rate in (RATE, RATE + 4.5787 + 2.5918):
            best = verified_best(actual, rate)
            optimal = -bill_change(actual, best[0], rate)[-1]
            naive = myopic(signal, rate)
            require(max(abs(naive[0] - BASE)) < 1e-7, "unexpected short-horizon entry")
            plans = {"energy_only": energy_only, "myopic": naive, **fixed}
            if rate in prior:
                plant = replace(PLANT, import_cap=prior[rate])
                plans["prior_month_cap"] = schedule(signal, "roll", plant)
            plans["hindsight"] = best
            # Only DA prices from the completed month enter the next month's cap.
            prior[rate] = max(peak_plan(signal, rate)[0])
            for name, x in plans.items():
                audit(x)
                e = x[0]
                delta = e - BASE
                extra = sum(delta)
                energy, peak, change = bill_change(actual, e, rate)
                require(-change <= optimal + 1e-6, name)
                saved = -oemp @ delta
                require(abs(energy + saved - ga * extra) < 1e-6, "settlement")
                exposed = np.abs(delta[-144:]).sum() if month == "Nov" else 0
                vals = [1000 * max(e), extra, saved, ga * extra, peak, -change, exposed]
                writer.writerow([month, f"{rate:.4f}", name,
                                 *(f"{0 if abs(v) < 5e-7 else v:.6f}" for v in vals)])


if __name__ == "__main__":
    run()
