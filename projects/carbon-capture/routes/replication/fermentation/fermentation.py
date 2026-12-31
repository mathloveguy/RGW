#!/usr/bin/env python3
"""Blind rebuild: biogenic point source (ethanol fermentation CO2) -> dedicated geologic storage.
2025 USD per NET tonne. Stdlib only, deterministic, no network.
Writes results.csv; reconcile.py reruns it after unblinding. Never writes frozen.csv (made once, before the comparison step).
Tags: [S] opened source, [X] read only in a search-tool excerpt (counts as [U]), [D], [A]."""
import csv, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SEED, N = 20261231, 200_000
LB = 0.45359237 / 1000                       # t per lb
EF_ND = 920.1 * LB                           # [S] eGRID2023 rev2 MROW, lb/MWh -> t/MWh
EF_IL = 1239.8 * LB                          # [S] SRMW (used for Illinois and Indiana)
GP_T = 300e6 * 6.31 * LB                     # [D] 300 mmgy [S 10-K] x 6.31 lb/gal [S NETL]
GP_CAP = 104.2e6                             # [S] Green Plains 10-K FY2025, carbon equipment liabilities


def crf(r, n):
    return r * (1 + r) ** n / ((1 + r) ** n - 1)


def sink(n, r=0.03):
    """Yearly payment per $ due at the end of year n (3 % real fund)."""
    return r / ((1 + r) ** n - 1)


# (low, mode, high) for every input a plant's own record does not settle. All [A] unless noted.
PLANTS = {
 "Red Trail / Gevo ND": dict(
    cap=(38.5e6 * 1.05, 38.5e6 * 1.10, 38.5e6 * 1.15),   # [S] $38.5M capitalised FY2022; [A] price index
    extra=(1e6, 3e6, 7e6),                                # characterisation / permitting expensed earlier
    t=(150e3, 169e3, 180e3),                              # [S] 173,000 t in 2025; [X] 623,636 t by Feb 2026
    mwh=(0.17, 0.185, 0.20),                              # [S] 3.8 MW liquefaction for ~180 kt/y -> 0.185
    price=(50, 65, 85), ef=EF_ND, capshare=0.83, mon=(0.4e6, 0.9e6, 2.0e6),
    nf=(0.86, 0.89, 0.93), risk=0.0),                     # [S] 157,592 credited / ~180,000 captured = 0.876
 "Blue Flint": dict(
    cap=(68.9e6 * 0.85 * 1.1, 68.9e6 * 1.1, 68.9e6 * 1.25 * 1.1),  # [X] application budget, not final spend
    extra=(0, 1e6, 3e6), t=(170e3, 187e3, 205e3),          # [X] monthly state reports, ~390.5 kt in 25 months
    mwh=(0.17, 0.185, 0.20), price=(50, 65, 85), ef=EF_ND, capshare=0.75,
    mon=(0.4e6, 0.9e6, 2.0e6), nf=None, risk=0.0),
 "ADM Decatur CCS2": dict(
    cap=(207.94e6 * 1.3 * 0.6, 207.94e6 * 1.3 * 0.8, 207.94e6 * 1.3), # [S] project value; [A] share, index
    extra=(0, 0, 0), t=(420e3, 513e3, 650e3),              # [S] 3.8 Mt, Apr 2017 - Sep 2024 -> 513 kt/y
    mwh=(0.11, 0.13, 0.15), price=(60, 75, 95), ef=EF_IL, capshare=0.5,
    mon=(1.5e6, 3.0e6, 6.0e6), nf=None, risk=0.0),
 "PureField (Kansas)": dict(
    cap=(30e6, 45e6, 65e6), extra=(1e6, 3e6, 6e6), t=(110e3, 140e3, 150e3),
    mwh=(0.11, 0.13, 0.19), price=(60, 75, 95), ef=EF_ND, capshare=0.75,
    mon=(0.5e6, 1.0e6, 2.0e6), nf=None, risk=0.10),
 "Cardinal (Indiana)": dict(
    cap=(60e6, 78e6, 120e6), extra=(2e6, 4e6, 8e6), t=(300e3, 370e3, 400e3), # [X] ">$60 million", ~400 kt/y
    mwh=(0.11, 0.13, 0.15), price=(60, 75, 95), ef=EF_IL, capshare=0.7,
    mon=(0.8e6, 1.5e6, 3.0e6), nf=None, risk=0.15),
}
LINES = ["capital", "power", "capture O&M", "well operation and monitoring", "assurance and closure",
         "overhead, land, pore space", "verification"]


class Mode:
    """Stand-in for random: returns modes, for the deterministic line table."""
    @staticmethod
    def triangular(a, b, m): return m
    @staticmethod
    def random(): return 1.0


def tri(g, x):
    return g.triangular(x[0], x[2], x[1]) if x[2] > x[0] else x[0]


def plant(g, p, r, c):
    """Yearly cost lines and net tonnes for one draw; c = inputs shared by all plants in the draw."""
    n = c["life"]
    cap = tri(g, p["cap"]) * c["idx"] + tri(g, p["extra"])
    gross = tri(g, p["t"]) * (1 - c["out"])
    mwh = tri(g, p["mwh"])
    dead = g.random() < p["risk"]             # permitted, not yet proven: never injects at scale
    L = dict.fromkeys(LINES, 0.0)
    if dead:
        L["capital"] = 0.6 * cap * crf(r, n)
        return L, 0.0
    L["capital"] = cap * crf(r, n)
    L["power"] = gross * mwh * tri(g, p["price"])
    L["capture O&M"] = cap * p["capshare"] * c["om"]
    L["well operation and monitoring"] = tri(g, p["mon"])
    L["assurance and closure"] = tri(g, (2e6, 5e6, 11e6)) * sink(n) + tri(g, (0.1e6, 0.25e6, 0.6e6))
    L["overhead, land, pore space"] = tri(g, (0.2e6, 0.4e6, 0.8e6)) + gross * (tri(g, (0, 0.5, 2.0)) + 0.08)
    L["verification"] = gross * c["mrv"]
    nf = tri(g, p["nf"]) if p["nf"] else 1 - mwh * p["ef"] * 1.04 - tri(g, (0.01, 0.02, 0.04))
    return L, gross * nf * (1 - c["loss"])


def pipeline(g, r, c):
    """Green Plains' three plants + ADM Columbus on the Trailblazer line. Capture capital per tonne from Green Plains."""
    n = c["life"]
    capacity = GP_T + 0.8e6                                 # [X] ADM Columbus "over 800,000 tons"
    cap = GP_CAP / GP_T * capacity * tri(g, (1.0, 1.1, 1.3))  # [A] owner-side work outside the financed sum
    gross = capacity * tri(g, (0.82, 0.92, 0.97)) * (1 - c["out"])
    mwh = tri(g, (0.11, 0.12, 0.14)) + tri(g, (0.005, 0.01, 0.02))
    L = dict.fromkeys(LINES, 0.0)
    L["capital"] = cap * crf(r, n)
    L["power"] = gross * mwh * tri(g, (55, 70, 90))
    L["capture O&M"] = cap * c["om"]
    L["transport and storage service"] = gross * tri(g, (20, 32, 50))  # [A] see README for bounds
    L["overhead, land, pore space"] = tri(g, (0.6e6, 1.2e6, 2.4e6))
    L["verification"] = gross * c["mrv"]
    nf = 1 - mwh * EF_ND * 1.04 - tri(g, (0.01, 0.02, 0.04))
    return L, gross * nf * (1 - c["loss"])


def common(g):
    return dict(life=max(12, round(tri(g, (15, 20, 30)))), idx=tri(g, (0.95, 1.0, 1.06)),
                out=tri(g, (0.0, 0.03, 0.15)),   # [S] ADM stopped ~11 months in ~8.7 y; pooled over 3 sites ~5 %
                om=tri(g, (0.04, 0.06, 0.09)),   # [S] NPC 7 % of capex; NETL 6.4 %
                mrv=tri(g, (0.5, 2.0, 4.0)), loss=tri(g, (0.0, 0.001, 0.01)))


def stats(rows):
    C, T = sum(a for a, _ in rows), sum(b for _, b in rows)
    c = sorted(a / b if b > 0 else float("inf") for a, b in rows)
    n = len(c)
    sh = {k: sum(x <= k for x in c) / n for k in (20, 30, 50, 75, 100)}
    return dict(expected=C / T, median=c[n // 2], p10=c[n // 10], p90=c[9 * n // 10],
                none=sum(b <= 0 for _, b in rows) / n, mt=T / n / 1e6, **{f"le{k}": v for k, v in sh.items()})


def simulate(r, n=N):
    g = random.Random(SEED)
    keys = list(PLANTS) + ["case B: five on-site plants", "case C: Trailblazer shippers", "documented fleet (B + C)"]
    out = {k: [] for k in keys}
    for _ in range(n):
        c = common(g)
        tc = tt = 0.0
        for k, p in PLANTS.items():
            L, t = plant(g, p, r, c)
            s = sum(L.values()); out[k].append((s, t)); tc += s; tt += t
        out[keys[-3]].append((tc, tt))
        L, t = pipeline(g, r, c); s = sum(L.values())
        out[keys[-2]].append((s, t)); out[keys[-1]].append((tc + s, tt + t))
    return {k: stats(v) for k, v in out.items()}


def floor(g, r):
    """2035 judgment: one 0.4-1.0 Mt/y source on proven geology, compression only, no liquefaction."""
    n = 25
    t = tri(g, (0.4e6, 0.5e6, 1.0e6)) * tri(g, (0.88, 0.93, 0.97))
    cap = t * tri(g, (75, 105, 135)) + tri(g, (18e6, 28e6, 45e6))
    mwh = tri(g, (0.10, 0.115, 0.13))
    C = (cap * crf(r, n) + t * mwh * tri(g, (45, 60, 80)) + cap * 0.75 * tri(g, (0.035, 0.05, 0.07))
         + tri(g, (0.8e6, 1.5e6, 3e6)) + 6e6 * sink(n) + 0.25e6 + 0.5e6 + t * tri(g, (0.75, 2.0, 4.0)))
    return C, t * (1 - mwh * 0.35 - 0.02)


def sig(x):
    return "inf" if x == float("inf") else f"{float(f'{x:.3g}'):g}"


def main():
    rows = []
    print("Line table at modal inputs, 7.5 %, $ per net tonne")
    for k, p in PLANTS.items():
        L, t = plant(Mode, p, 0.075, common(Mode))
        print(f"  {k:24s} total {sum(L.values())/t:6.1f} | " + ", ".join(f"{a} {b/t:.1f}" for a, b in L.items()))
        rows += [["lines", k, "0.075", a, sig(b / t)] for a, b in L.items()] + [["lines", k, "0.075", "total", sig(sum(L.values()) / t)]]
    L, t = pipeline(Mode, 0.075, common(Mode))
    print(f"  {'Trailblazer shippers':24s} total {sum(L.values())/t:6.1f} | " + ", ".join(f"{a} {b/t:.1f}" for a, b in L.items() if b))
    rows += [["lines", "Trailblazer shippers", "0.075", a, sig(b / t)] for a, b in L.items()] + [["lines", "Trailblazer shippers", "0.075", "total", sig(sum(L.values()) / t)]]
    for r, n in ((0.075, N), (0.05, 40_000), (0.125, 40_000)):
        res = simulate(r, n)
        g = random.Random(SEED); res["2035 judgment: large on-site plant"] = stats([floor(g, r) for _ in range(n)])
        print(f"\nrate {r}")
        for k, s in res.items():
            print(f"  {k:36s} " + " ".join(f"{a}={sig(b)}" for a, b in s.items()))
            rows += [["expected (E20)", k, str(r), a, sig(b)] for a, b in s.items()]
    # audited-capital-only check for Red Trail: no assumption about running cost at all
    f = 38.5e6 * 1.10 * crf(0.075, 20) / (169e3 * 157592 / 180000)
    print(f"\nRed Trail capital charge alone: {f:.1f} $/net t; Green Plains capture capital {GP_CAP/GP_T:.0f} $ per t/y")
    rows += [["check", "Red Trail capital charge alone", "0.075", "usd_per_net_t", sig(f)],
             ["check", "Green Plains capture capital", "", "usd_per_tpy_capacity", sig(GP_CAP / GP_T)]]
    with open(os.path.join(HERE, "results.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n"); w.writerow(["block", "case", "rate", "quantity", "value"]); w.writerows(rows)


if __name__ == "__main__":
    main()
