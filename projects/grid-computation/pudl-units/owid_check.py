"""Check that totals, shares, per-person values and yearly changes agree with each other in
Our World in Data's public energy and CO2 files.

    python3 owid_check.py     (needs pandas; downloads about 25 MB)
"""
import numpy as np
import pandas as pd

RAW = "https://raw.githubusercontent.com/owid/"
e = pd.read_csv(RAW + "energy-data/master/owid-energy-data.csv").sort_values(["country", "year"])
c = pd.read_csv(RAW + "co2-data/master/owid-co2-data.csv").sort_values(["country", "year"])
results = []


def check(d, column, computed, tolerance, relative=0.02):
    if column not in d:
        return
    p = d[column]
    ok = computed.notna() & p.notna() & np.isfinite(computed)
    off = ok & ((computed - p).abs() > np.maximum(tolerance, relative * np.maximum(computed.abs(), p.abs())))
    if ok.any():
        results.append((column, int(ok.sum()), int(off.sum()), ", ".join(d[off].country.value_counts().index[:4])))


def change(d, x):
    g = d.groupby("country")
    return (d[x] - g[x].shift()).where(d.year - g.year.shift() == 1)


for x in "biofuel coal fossil gas hydro low_carbon nuclear oil renewables solar wind".split():
    check(e, x + "_share_elec", e[x + "_electricity"] / e.electricity_generation * 100, 0.1)
    check(e, x + "_elec_per_capita", e[x + "_electricity"] * 1e9 / e.population, 1)
    f = "fossil_fuel" if x == "fossil" else x
    use = e[f + "_consumption"]
    check(e, x + "_share_energy", use / e.primary_energy_consumption * 100, 0.1)
    for name in (x + "_energy_per_capita", x + "_cons_per_capita"):
        check(e, name, use * 1e9 / e.population, 1)
    check(e, x + "_cons_change_twh", change(e, f + "_consumption"), 0.05)
    if x in ("coal", "gas", "oil"):
        check(e, x + "_prod_per_capita", e[x + "_production"] * 1e9 / e.population, 1)
        check(e, x + "_prod_change_twh", change(e, x + "_production"), 0.05)
check(e, "electricity_generation", e.fossil_electricity + e.low_carbon_electricity, 0.05)
check(e, "electricity_demand", e.electricity_generation + e.net_elec_imports, 0.05)
check(e, "energy_per_capita", e.primary_energy_consumption * 1e9 / e.population, 1)
check(e, "carbon_intensity_elec", e.greenhouse_gas_emissions * 1e3 / e.electricity_generation, 1)

world = c[c.country == "World"].set_index("year")
for x in c.columns:
    check(c, x + "_per_capita", c[x] * 1e6 / c.population if c[x].dtype.kind == "f" else np.nan * c.year, 0.02)
    check(c, "share_global_" + x, c[x] / c.year.map(world[x]) * 100 if c[x].dtype.kind == "f" else np.nan * c.year, 0.02)
    check(c, "cumulative_" + x, c.groupby("country")[x].cumsum() if c[x].dtype.kind == "f" else np.nan * c.year, 0.05)
parts = c[["coal_co2", "oil_co2", "gas_co2", "cement_co2", "flaring_co2", "other_industry_co2"]]
check(c, "co2", parts.sum(axis=1, min_count=1), 0.02)
check(c, "consumption_co2", c.co2 + c.trade_co2, 0.02)
check(c, "co2_including_luc", c.co2 + c.land_use_change_co2, 0.02)
check(c, "co2_per_unit_energy", c.co2 * 1e3 / c.primary_energy_consumption, 2)

r = pd.DataFrame(results, columns=["column", "values", "off", "mostly"])
print(f"{len(r)} columns checked, {(r.off == 0).sum()} with no mismatch, "
      f"{((r.off > 0) & (r.off / r['values'] <= .01)).sum()} with at most 1% off")
print(r[r.off / r["values"] > 0.01].to_string(index=False))

print("\nRegional totals including land use: published against the sum of the two parts")
c["fossil"] = c.co2.where(c.year >= 1850).fillna(0).groupby(c.country).cumsum()
now = c[c.year == 2024].set_index("country")
for name in ("Africa", "Asia", "Europe", "South America", "Low-income countries", "Lower-middle-income countries"):
    w = now.loc[name]
    year, total = w.co2 + w.land_use_change_co2, w.fossil + w.cumulative_luc_co2
    print(f"   {name:30s} 2024: {w.co2_including_luc:8,.0f} vs {year:8,.0f} Mt ({w.co2_including_luc / year - 1:+.1%})"
          f"   since 1850: {w.cumulative_co2_including_luc:9,.0f} vs {total:9,.0f} Mt ({w.cumulative_co2_including_luc / total - 1:+.1%})")
