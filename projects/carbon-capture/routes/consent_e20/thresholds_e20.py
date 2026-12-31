#!/usr/bin/env python3
"""Size thresholds and related figures at the settled consent weights. Writes thresholds.csv only.

Cost model: consent_e20.py's restatement of the site note, imported and not changed. Stdlib, deterministic.
"t CO2-eq" = one mole of CO2 per equivalent of alkali destroyed (alkali_bound's basis).
Paper works are generated once at a unit size and scaled: tonnes and acid are linear in the load, and the
5,000 t stop rule never binds at the sizes solved here (all above 10,000 t CO2-eq).
"""
import csv
import os
import random
import sys

sys.dont_write_bytecode = True
import consent_e20 as C

HERE = os.path.dirname(os.path.abspath(__file__))
UNIT = 1e6                                   # t CO2-eq used to generate the paper worlds
TO_CO2EQ = C.MCO2 * 1e6                      # t CO2-eq per million equivalents
MODEL = 0.70 * 0.95                          # site note's size unit per t CO2-eq (paper_works "size")
CRF_STUDY, CRF_3PCT = C.CRF, 0.03 / (1 - 1.03 ** -30)

# (column, full, partial, share of acid left out under partial)
WEIGHTS = [("earlier_3_17_80", C.SITE_P[0], C.SITE_P[1], C.SITE_SHARE),
           ("settled_2_10_88", 0.02, 0.10, C.CHECK_SHARE),
           ("low_chances_0.3_3_96.7", 0.003, 0.03, C.CHECK_SHARE),
           ("high_chances_5_20_75", 0.05, 0.20, C.CHECK_SHARE)]

C.PAPER_MEQ = UNIT / TO_CO2EQ
PAPER = C.worlds(True)
assert not any(w[3] for w in PAPER)
ROS = C.worlds(False)
_rng = random.Random(C.SEED + 1)             # per-works costs inside a pool: effluent_sites.site_costs
POOL = [(C.tri(_rng, 1.0e5, 2.0e5, 4.0e5), C.tri(_rng, 0.2, 0.5, 1.5)) for _ in range(C.N)]  # mrv_site, fte_site


def scaled(w, k):
    c, full_net, keq, small, early, share_u, state_u = w
    return c, full_net * k, keq * k, small, early, share_u, state_u


_cache = {}


def paper_means(size, share):
    """state -> mean (cost, net) for one paper works destroying `size` t CO2-eq a year"""
    key = (size, share, C.CRF)
    if key not in _cache:
        k = size / UNIT
        _cache[key] = C.means([scaled(w, k) for w in PAPER], share)
    return _cache[key]


def alone(size, pf, pp, share):
    m = paper_means(size, share)
    cost, net = (pf * m["full"][i] + pp * m["partial"][i] + (1 - pf - pp) * m["no"][i] for i in (0, 1))
    return cost / net


def pooled(size, pf, pp, share):
    """alkali_bound.pooled_limit: shared method, central team and registry account spread to nothing"""
    k = size / UNIT
    key = ("pool", size, share, C.CRF)
    if key not in _cache:
        tot = {s: [0.0, 0.0] for s in ("full", "partial", "no")}
        for w, (mrv_site, fte_site) in zip(PAPER, POOL):
            c, full_net, _, _, early, share_u, _ = w
            for s, a in tot.items():
                a[0] += c["desk"] * C.CRF
                if s == "no" and early:
                    continue
                a[0] += c["permit"] * C.CRF
                if s == "no":
                    continue
                t = full_net * k * (1.0 if s == "full" else share[0] + share_u * (share[1] - share[0]))
                mult = c["cond_mrv"] if s == "partial" else 1.0
                capex = c["capex"] * (1.5 if s == "partial" else 1.0)
                fixed = mrv_site * mult + fte_site * C.FTE
                a[0] += capex * (1 + C.CLOSURE) * C.CRF + capex * 0.04 + fixed * (1 + c["ovh"])
                a[0] += (c["var"] + 1.0 * C.EURUSD) * t
                a[1] += t
        _cache[key] = tot
    m = _cache[key]
    cost, net = (pf * m["full"][i] + pp * m["partial"][i] + (1 - pf - pp) * m["no"][i] for i in (0, 1))
    return cost / net


def solve(fn, target):
    lo, hi = 1.0e4, 4.0e7
    assert fn(hi) <= target < fn(lo), (target, fn(lo), fn(hi))
    while hi / lo > 1.002:
        mid = (lo * hi) ** 0.5
        lo, hi = (lo, mid) if fn(mid) <= target else (mid, hi)
    return float(f"{hi:.3g}")


def proceeding(ws, pf, pp, share):
    """cost per net tonne over worlds that get consent and are built (not an E20 figure)"""
    cost = net = 0.0
    for state, p in (("full", pf), ("partial", pp)):
        for w in ws:
            if not w[3]:
                o = C.outcome(w, state, share)
                cost += p * o[0]
                net += p * o[1]
    return cost / net


def ros_expected(pf, pp, share):
    m = C.means(ROS, share)
    return C.mix(m, pf, pp, 0.0)[0]


def main():
    rows = []

    def row(item, unit, fn, basis):
        vals = [C.sig(fn(pf, pp, share)) for _, pf, pp, share in WEIGHTS]
        rows.append([item, unit] + vals + [basis])
        print(item, "|", unit, "|", " | ".join(vals), flush=True)

    for size in (20e3, 100e3, 200e3):          # "size" as in expected.paper_works: net t before losses
        row(f"paper works {int(size / 1000)},000 t/y, expected cost", "USD/net t",
            lambda pf, pp, sh: alone(size / MODEL, pf, pp, sh), "D on A: paper case")
    for target in (20, 50, 100):
        row(f"one works, size for expected USD {target}", "t CO2-eq/y",
            lambda pf, pp, sh: solve(lambda s: alone(s, pf, pp, sh), target), "D on A: paper case")
    for target in (20, 50):
        row(f"one works, size for USD {target} with full consent held", "t CO2-eq/y",
            lambda pf, pp, sh: solve(lambda s: alone(s, 1.0, 0.0, sh), target),
            "D on A: not E20; full consent, so the weights do not enter")
    for target in (20, 50):
        row(f"unlimited pool, size per works for expected USD {target}", "t CO2-eq/y",
            lambda pf, pp, sh: solve(lambda s: pooled(s, pf, pp, sh), target), "D on A: paper pool")
    row("unlimited pool, size per works for USD 20 with full consent held", "t CO2-eq/y",
        lambda pf, pp, sh: solve(lambda s: pooled(s, 1.0, 0.0, sh), 20), "D on A: not E20")
    row("Rosignano, expected (check against expected.csv)", "USD/net t", ros_expected, "D on A")
    row("Rosignano, sites that proceed", "USD/net t", lambda pf, pp, sh: proceeding(ROS, pf, pp, sh),
        "D on A: not E20")

    def at3(pf, pp, sh):
        C.CRF = CRF_3PCT
        try:
            return ros_expected(pf, pp, sh)
        finally:
            C.CRF = CRF_STUDY

    row("Rosignano, expected, capital at 3 % over 30 years (5.1 % a year)", "USD/net t", at3,
        "D on A: not the study's rule")
    with open(os.path.join(HERE, "thresholds.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["item", "unit"] + [x[0] for x in WEIGHTS] + ["basis_tag"])
        w.writerows(rows)


if __name__ == "__main__":
    main()
