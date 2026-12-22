"""Would a 63% output cap change how much Comanche 2 (Pueblo, Colorado) runs?

python comanche.py days CEMS EIA930_OPERATIONS EIA930_GENERATION comanche_days.csv   # build the daily file
python comanche.py report comanche_days.csv EIA923_MONTHLY_GENERATION               # print the results
Inputs are in s3://pudl.catalyst.coop/nightly/: core_epacems__hourly_emissions.parquet, out_eia930__hourly_operations.parquet,
core_eia930__hourly_net_generation_by_energy_source.parquet and out_eia923__monthly_generation.parquet. A path may be a local
copy already filtered to plant 470 or balancing area PSCO. Needs pandas and pyarrow. Days are Mountain Standard Time.
"""
import sys
import pandas as pd

NET_MW, NAMEPLATE_MW, CAP = 335, 396, 0.63


def days(cems, operations, generation, out):
    c = pd.read_parquet(cems, filters=[("plant_id_eia", "==", 470), ("emissions_unit_id_epa", "==", "2"), ("year", ">=", 2024)])
    c = c.set_index(pd.to_datetime(c.operating_datetime_utc))
    h = pd.DataFrame({"gross_mwh": c.gross_load_mw.fillna(0) * c.operating_time_hours.fillna(0), "co2_t": c.co2_mass_tons.fillna(0) * 0.90718474,
                      "hours_on": (c.operating_time_hours.fillna(0) > 0).astype(int)})
    psco = [("balancing_authority_code_eia", "==", "PSCO")]
    demand = pd.read_parquet(operations, filters=psco).set_index("datetime_utc").demand_imputed_pudl_mwh
    g = pd.read_parquet(generation, filters=psco).pivot_table(index="datetime_utc", columns="generation_energy_source", values="net_generation_adjusted_mwh", aggfunc="first")
    renewable = 0
    for fuel in ("wind", "solar"):  # EIA split these categories by battery storage in mid-2024
        parts = [k for k in g if k.startswith(fuel) and k != fuel]
        renewable = renewable + g[fuel].fillna(g[parts].sum(axis=1, min_count=1))
    h = h.join(demand.rename("demand")).join((demand - renewable).rename("net_demand"))
    h["day"] = (h.index - pd.Timedelta(hours=7)).date
    d = h.groupby("day").agg(gross_mwh=("gross_mwh", "sum"), co2_t=("co2_t", "sum"), hours_on=("hours_on", "sum"), peak_demand_mw=("demand", "max"),
                             peak_net_demand_mw=("net_demand", "max"), net_demand_hours=("net_demand", "count"))
    d[pd.to_datetime(d.index).year >= 2024].round(0).astype("Int64").to_csv(out)


def report(path, monthly):
    m = pd.read_parquet(monthly)
    m = m[(m.plant_id_eia == 470) & (m.generator_id == "2")]
    net = m.groupby(pd.to_datetime(m.report_date).dt.year).net_generation_mwh.agg(["count", "sum"])
    net = net[net["count"] == 12]["sum"]
    print("net GWh and share of 335 MW\n" + "\n".join(f"{y}: {v / 1000:,.0f}  {v / NET_MW / (8784 if y % 4 == 0 else 8760):.1%}" for y, v in net.loc[2017:].items()))
    limit = CAP * 8760 * NET_MW
    print(f"cap: {limit / 1000:,.0f} GWh on {NET_MW} MW ({limit / net[2025] - 1:+.1%} against 2025), {CAP * 8.76 * NAMEPLATE_MW:,.0f} GWh on {NAMEPLATE_MW} MW ({CAP * 8760 * NAMEPLATE_MW / net[2025] - 1:+.1%})")
    d = pd.read_csv(path, parse_dates=["day"])
    d["year"] = d.day.dt.year
    for year, y in d.groupby("year"):
        print(f"{year}: {y.hours_on.sum():,} hours on of {len(y) * 24:,}, {y.gross_mwh.sum() / 1000:,.0f} GWh gross, {y.co2_t.sum() / 1e6:.2f} Mt CO2")
        for label, column, q in (("net demand", "peak_net_demand_mw", y[y.net_demand_hours >= 23]), ("demand", "peak_demand_mw", y)):
            shares = ", ".join(f"{n} days {q.nlargest(n, column).gross_mwh.sum() / q.gross_mwh.sum():.0%}" for n in (30, 60, 90, 120))
            print(f"   share of output on the days with the highest peak {label} ({len(q)} days with data): {shares}")
    y = d[d.year == 2025]
    rate = y.co2_t.sum() / net[2025]
    full = 120 * 24 * NET_MW
    print(f"120 days at full output: {full / 1000:,.0f} GWh, {full / 8760 / NET_MW:.0%} of the year; {limit / 1000 - full / 1000:,.0f} GWh below the 63% cap = {(limit - full) * rate / 1e6:.2f} Mt CO2 at the stack ({rate:.3f} t per net MWh)")


{"days": days, "report": report}[sys.argv[1]](*sys.argv[2:])
