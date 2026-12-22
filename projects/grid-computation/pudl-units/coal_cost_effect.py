"""What PowerGenome's $0 coal price does to plant costs in 2050, using only its published data.

Usage: python coal_cost_effect.py POWERGENOME_DATA_CLONE

Repair: last price of at least $1/MMBtu. In EIA's files every real price is above that and every
leftover price for a year without coal use is below it. New England is left out because it has no price.
"""
import sys
import pandas as pd

folder = sys.argv[1] + "/data/"
fuel = pd.read_parquet(folder + "fuel_prices.parquet").query("zone_set == 'z90'")
cost = pd.read_parquet(folder + "technology_costs_atb.parquet")
cost = cost[(cost.data_year == 2025) & (cost.cost_case == "Moderate") & (cost.basis_year == 2050)
            & (cost.financial_case == "R&D") & (cost.cap_recovery_years == 30)]
cost = cost.set_index(["technology", "tech_detail", "parameter"]).parameter_value
heat = pd.read_csv(folder + "technology_heat_rates_nrelatb.csv")
heat = heat[(heat.data_year == 2025) & (heat.cost_case == "Moderate") & (heat.basis_year == 2050)]
heat = heat.set_index(["technology", "tech_detail"]).heat_rate
OLD_COAL_HEAT_RATE, CAPACITY_FACTOR, YEARS = 10.5, 0.85, 30


def fixed(tech, detail):
    r = cost[tech, "*", "wacc_real"]
    annuity = r * (1 + r) ** YEARS / ((1 + r) ** YEARS - 1)
    return (cost[tech, detail, "capex_mw"] * annuity + cost[tech, detail, "fixed_o_m_mw"]) / (8760 * CAPACITY_FACTOR)


def running(tech, detail, price):
    return cost[tech, detail, "variable_o_m_mwh"] + heat[tech, detail] * price


for edition, case in ((2025, "reference"), (2026, "baseline")):
    p = fuel[(fuel.data_year == edition) & (fuel.scenario == case)]
    p = p.pivot_table(index=["region", "year"], columns="fuel", values="price").reset_index()
    p["repaired"] = p.coal.where(p.coal >= 1).groupby(p.region).ffill()
    z = p[(p.year == 2050) & (p.coal == 0)].dropna(subset="repaired")
    gas = running("NaturalGas", "2-on-1 Combined Cycle (H-Frame)", z.naturalgas)
    vom = cost["Coal", "new", "variable_o_m_mwh"]
    print(f"\nAEO{edition} {case}, 2050, {len(z)} regions at $0 outside New England; mean $/MWh as published -> repaired")
    old, new = vom + OLD_COAL_HEAT_RATE * z.coal, vom + OLD_COAL_HEAT_RATE * z.repaired
    print(f"  repaired coal price {z.repaired.min():.2f} to {z.repaired.max():.2f} $/MMBtu, mean {z.repaired.mean():.2f}")
    print(f"  running cost, existing coal {old.mean():.1f} -> {new.mean():.1f}; new gas combined cycle {gas.mean():.1f}")
    print(f"  regions where existing coal runs cheaper than new gas: {(old < gas).sum()} -> {(new < gas).sum()}")
    for detail in ("new", "95%-CCS"):
        a, b = (fixed("Coal", detail) + running("Coal", detail, x) for x in (z.coal, z.repaired))
        g = "2-on-1 Combined Cycle (H-Frame)" + (" 95% CCS" if "CCS" in detail else "")
        ref = fixed("NaturalGas", g) + running("NaturalGas", g, z.naturalgas)
        print(f"  full cost, coal {detail} {a.mean():.1f} -> {b.mean():.1f}; gas {g} {ref.mean():.1f}; coal cheaper in {(a < ref).sum()} -> {(b < ref).sum()}")
