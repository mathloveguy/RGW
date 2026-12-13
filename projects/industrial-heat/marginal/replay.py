"""Independent replay of the heat-pump-only storage effect for chosen cases.

Shares no model code with storage.py: variables are heat flows (MW_th) rather
than electricity, constraints are written out here, and HiGHS's interior
point method is used instead of its default simplex. A constant COP divides
out of the relative change, so it is not needed.

    python3 projects/industrial-heat/marginal/replay.py --cache DIR \
        "MISO Central" 2025
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import diags, eye, hstack, vstack

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_cambium import load  # noqa: E402


def replay(price, rates):
    T = len(price)
    I = eye(T, format="csr")
    # previous hour, cyclic: (P s)_t = s_{t-1}
    P = diags([np.ones(T - 1), [1.0]], [-1, T - 1], shape=(T, T), format="csr")
    Z = 0 * I
    # x = [q, c, d, s]: heat made, heat into store, heat out of store, state
    heat = hstack([I, -I, I, Z])
    store = hstack([Z, -0.98 * I, I / 0.98, I - 0.999 * P])
    A = vstack([heat, store]).tocsr()
    b = np.r_[np.ones(T), np.zeros(T)]
    bounds = [(0, 2)] * T + [(0, 1)] * (2 * T) + [(0, 12)] * T
    cost = np.r_[price, np.zeros(3 * T)]
    res = linprog(cost, A_eq=A, b_eq=b, bounds=bounds, method="highs-ipm")
    assert res.status == 0, res.message
    q = res.x[:T]
    assert np.max(np.abs(A @ res.x - b)) < 1e-6
    base = {k: float(r.sum()) for k, r in rates.items()}  # q = 1 throughout
    return res.fun / price.sum(), {k: float(r @ q) / base[k] - 1
                                   for k, r in rates.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("cases", nargs="+", help="region year region year ...")
    a = ap.parse_args()
    for region, year in zip(a.cases[::2], a.cases[1::2]):
        price = np.array(load(a.cache, region, int(year), "energy_cost_enduse"))
        rates = {k: np.array(load(a.cache, region, int(year), k))
                 for k in ("srmer_co2e", "lrmer_co2e", "aer_load_co2e")}
        ratio, change = replay(price, rates)
        print(f"{region} {year}: cost {1 - ratio:.1%} lower; " + ", ".join(
            f"{k.split('_')[0].upper()} {v:+.2%}" for k, v in change.items()))


if __name__ == "__main__":
    main()
