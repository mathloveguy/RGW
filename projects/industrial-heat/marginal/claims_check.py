"""Arithmetic behind CLAIMS_CHECK.md. Runs offline; no market data needed.

    python3 projects/industrial-heat/marginal/claims_check.py
    python3 projects/industrial-heat/marginal/claims_check.py --eia930 FILE

FILE is PUDL's core_eia930__hourly_net_generation_by_energy_source.parquet
(https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/nightly/). It rebuilds
the MISO coal and gas emission factor from EIA-930 instead of trusting the report.

Inputs marked "report" are copied from the named report, not recomputed.
"""
import argparse

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

# COAL_PHASEOUT_FLIP.md, x = 0%: gas-boiler kg/MWh_th, mean power factor with
# <=0-price hours at zero, number of such hours, published CO2 change for the
# COP 3.50 waste-heat pump, coal plant kg/MWh.
GRIDS = {
    "DE-LU":   (224.0, 713.8, 669, -15.0, 1032),
    "PL":      (224.0, 792.4, 356, -2.4, 971),
    "AU VIC1": (229.0, 860.6, 2077, -18.2, 1150),
    "MISO":    (223.5, 605.6, 601, -26.1, 950),
    "Shikoku": (218.6, 730.6, 745, -10.7, 864),
}
COP = 3.50


def pct(mef, gas, cop=COP):
    return 100.0 * (mef / cop / gas - 1.0)


def heat_pump():
    print("[A] COP 3.50 waste-heat pump against a gas boiler (CO2 change, %)")
    lorenz = (90 + 278.15) / ((90 + 278.15) - (40 + 268.15))
    print(f"    COP 3.50 for 40->90 C is {COP / lorenz:.2f} of the ideal limit used by lorenz_cop();"
          f" the study's own 0.42/0.50 give COP {0.42 * lorenz:.2f}/{0.50 * lorenz:.2f}")
    print(f"    {'grid':8s} {'break-even':>10s} {'published':>9s} {'flat run':>8s} {'>0-price h':>10s} {'coal h':>7s}"
          f" {'COP coal':>8s} | published case with: {'boiler 95%':>10s} {'+5% loss':>8s} {'COP 3.07':>8s}")
    for n, (gas, mean, zero_h, pub, coal) in GRIDS.items():
        eff = (1 + pub / 100) * COP * gas          # factor the published result implies (gas share ~0)
        nonzero = mean / (1 - zero_h / 8760)
        print(f"    {n:8s} {COP * gas:10.0f} {pub:+9.1f} {pct(mean, gas):+8.1f} {pct(nonzero, gas):+10.1f} {pct(coal, gas):+7.1f}"
              f" {coal / gas:8.2f} |{'':22s}{pct(eff, gas * 0.90 / 0.95):+10.1f} {pct(eff * 1.05, gas):+8.1f} {pct(eff, gas, 0.5 * lorenz):+8.1f}")
    leak = 0.015 * 3600 / 50.0 * 29.8 / 0.90       # 1.5% leak, 50 MJ/kg, GWP100 29.8, 90% boiler
    print(f"    1.5% methane leakage adds {leak:.0f} kg CO2e/MWh_th to the boiler; coal-hour result then:",
          ", ".join(f"{n} {pct(v[4], v[0] + leak):+.0f}%" for n, v in GRIDS.items()),
          "(no upstream emissions counted for coal)")


def trap():
    print("\n[B] Six-country portfolio, SECTOR_DECARB_MACC.md (Mt/yr, report)")
    print(f"    rows that cut {5.54 + 6.62:.2f} - rows that rise 6.62 = net cut 5.54; existing tariffs: net cut 7.71, rises 1.36")
    ets1 = 0.244 + 2.218 + 1.461 + 0.166 + 0.095
    print(f"    chemicals and pulp/paper are at least {ets1:.2f} of 6.62 ({100 * ets1 / 6.62:.0f}%)")


def shift_vs_tank(T=24 * 28, seed=0):
    """+-4 h free shifting of a flat 1 MW load versus an 8 MWh tank, same prices."""
    rng = np.random.default_rng(seed)
    h = np.arange(T)
    price = 60 + 35 * np.cos(2 * np.pi * (h - 19) / 24) + 25 * np.repeat(rng.normal(size=T // 24), 24) + 12 * rng.normal(size=T)
    cop, cap = 2.5, 0.8

    def shift(k=4):
        d = np.arange(-k, k + 1)
        due, off = np.repeat(h, len(d)), np.tile(d, T)
        served = (due + off) % T
        n = len(due)
        A = coo_matrix((np.ones(n), (due, np.arange(n))), shape=(T, n)).tocsr()
        B = coo_matrix((np.ones(n), (served, np.arange(n))), shape=(T, n)).tocsr()
        return linprog(price[served] / cop, A_ub=B, b_ub=np.full(T, cap * cop), A_eq=A, b_eq=np.ones(T), method="highs").fun

    def tank(mwh, rte, keep):
        eta, I = np.sqrt(rte), np.arange(T)        # columns: charge, discharge, level
        rows = np.r_[I, I, I, I]
        cols = np.r_[I, T + I, 2 * T + I, 2 * T + np.roll(I, 1)]
        vals = np.r_[np.full(T, -eta), np.full(T, 1 / eta), np.ones(T), np.full(T, -keep)]
        A = coo_matrix((vals, (rows, cols)), shape=(T, 3 * T)).tocsr()
        # heat made = 1 + charge - discharge, between 0 and the pump limit
        G = coo_matrix((np.r_[np.ones(T), -np.ones(T)], (np.r_[I, I], np.r_[I, T + I])), shape=(T, 3 * T)).tocsr()
        G2 = coo_matrix((np.r_[-np.ones(T), np.ones(T)], (np.r_[I, I], np.r_[I, T + I])), shape=(T, 3 * T)).tocsr()
        from scipy.sparse import vstack
        r = linprog(np.r_[price / cop, -price / cop, np.zeros(T)], A_ub=vstack([G, G2]),
                    b_ub=np.r_[np.full(T, cap * cop - 1), np.ones(T)], A_eq=A, b_eq=np.zeros(T),
                    bounds=[(0, None)] * T + [(0, 1)] * T + [(0, mwh)] * T, method="highs")
        return r.fun + price.sum() / cop

    flat = price.sum() / cop
    return [flat - c for c in (shift(), tank(8, 1.0, 1.0), tank(8, 0.95, 0.999), tank(8, 0.88, 0.99995))]


def storage():
    print("\n[C1] Bill saving on made-up prices, flat 1 MW load, 28 days (currency units)")
    print("     free +-4 h shift | 8 MWh tank without losses | 8 MWh tank as modelled | battery losses, same size")
    for s in range(5):
        a = shift_vs_tank(seed=s)
        print("     " + " | ".join(f"{v:10.2f}" for v in a))
        assert abs(a[0] - a[1]) < 1e-5 and a[1] > a[2] > a[3]
    print("     The first two agree: shifting is modelled as the same tank, without losses and without cost.")


def spike():
    print("\n[C2] 'Smaller 1-hour spike' (SMOOTH_SCARCITY_GLOBAL.md): ratio = 200-hour ratio / number of billed peaks")
    for n, cliff, others in (("Kyushu", 350.83, {12: 29.24}), ("ERCOT", 237.10, {4: 59.28, 12: 19.76}),
                             ("SA1", 171.97, {12: 14.33}), ("VIC1", 230.68, {12: 19.22}),
                             ("Ontario", 234.67, {5: 46.93, 12: 19.56}), ("NYISO", 243.36, {1: 243.36, 12: 20.28}),
                             ("MISO", 255.81, {12: 21.32})):
        for k, v in others.items():
            assert abs(cliff / k - v) < 0.01
        print(f"     {n:8s} {cliff:7.2f} / " + ", ".join(f"{k} = {cliff / k:.2f} (report {v})" for k, v in others.items()))


def ets2():
    print("\n[D] Gas carbon price 0 -> 120 EUR/t, EU_ETS2_2027.md (report)")
    print(f"    proposed tariff: net cut 5.19 -> 1.13 ({100 * (1.13 / 5.19 - 1):+.1f}%), rises 6.62 -> 10.54 ({100 * (10.54 / 6.62 - 1):+.1f}%)")
    print(f"    existing tariffs: net cut 6.88 -> 8.90 ({100 * (8.90 / 6.88 - 1):+.1f}%); proposed tariff at 65 EUR/t: 5.19 -> 4.39 ({100 * (4.39 / 5.19 - 1):+.1f}%)")
    extra = 1 + (52.4 - 33.5) / (68.8 - 61.5)      # added emissions per unit of extra electric heat
    print(f"    German electric boiler: the extra running hours carry {extra * 224 * 0.99:.0f} kg/MWh of electricity, i.e. a mostly-coal fossil mix")


def miso(path):
    import pandas as pd
    d = pd.read_parquet(path, filters=[("balancing_authority_code_eia", "==", "MISO"),
                                       ("datetime_utc", ">=", pd.Timestamp("2025-01-01")), ("datetime_utc", "<", pd.Timestamp("2026-01-01"))])
    d = d[d.generation_energy_source.isin(["coal", "gas"])]
    p = d.pivot(index="datetime_utc", columns="generation_energy_source", values="net_generation_adjusted_mwh").astype(float)
    avg = (950 * p.coal.sum() + 400 * p.gas.sum()) / (p.coal.sum() + p.gas.sum())
    dc, df = p.coal.diff().dropna(), (p.coal + p.gas).diff().dropna()
    sh = np.cov(dc, df)[0, 1] / df.var()
    m = 950 * sh + 400 * (1 - sh)
    print(f"\n[E] MISO 2025 from EIA-930 ({len(p)} h): fossil average {avg:.0f} kg/MWh, hour-to-hour swing {m:.0f} kg/MWh ({100 * sh:.0f}% coal)")
    print(f"    COP 3.50 pump run flat: {pct(avg, 223.5):+.1f}% and {pct(m, 223.5):+.1f}%; on 2025 MN+IA plant data (report: 663-771 kg/MWh)"
          f" {pct(663.4, 223.5):+.1f}% to {pct(770.5, 223.5):+.1f}%")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--eia930")
    a = ap.parse_args()
    heat_pump(); trap(); storage(); spike(); ets2()
    if a.eia930:
        miso(a.eia930)
