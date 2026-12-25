"""Are battery charging and geothermal power counted as gas in EIA's hourly data for California's main grid (CISO)?

python california_gas.py fetch DIR                       # about 1 minute, reads PUDL's public nightly files from S3
python california_gas.py run DIR california_gas.csv      # monthly comparison with two other records, and the test

Three records of gas output: EIA-930 hourly gas (reported), EPA hourly smokestack output, EIA-923 monthly fuel reports.
Test: regress hourly EIA-930 gas on stack output, battery charging and battery discharging. If charging is counted as gas, its
coefficient is near 1. If not, it is near 0. The last table shows the accounts around the change: "balance" is total generation minus
exports minus demand. Geothermal power had no column until that change, so night hours show whether it was inside gas. EIA-930 has no California battery column; batteries are in "other", negative when charging.
Errors are clustered by day. Needs numpy, pandas and pyarrow.
"""
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import pyarrow.fs as pafs
import pyarrow.parquet as pq

ROOT = "pudl.catalyst.coop/nightly/"
OTHER = 300  # MW of non-battery "other" output, about its level at night when batteries idle
pd.set_option("display.width", 200, "display.max_columns", 20)
FIX = pd.Timestamp("2025-12-16 08:00")  # first hour (UTC) of 16 December 2025, Pacific time
PERIODS = [("2019-01", "2021-01"), ("2021-01", "2022-01"), ("2022-01", "2022-07"), ("2022-07", "2023-01"), ("2023-01", "2023-07"), ("2023-07", "2024-01"),
           ("2024-01", "2025-01"), ("2025-01", FIX), (FIX, "2026-10-01")]


def fetch(folder):
    os.makedirs(folder, exist_ok=True)
    fs = pafs.S3FileSystem(anonymous=True, region="us-west-2", proxy_options=os.environ.get("HTTPS_PROXY"))
    read = lambda name, cols, flt: pq.read_table(ROOT + name + ".parquet", filesystem=fs, columns=cols, filters=flt)
    ciso = [("balancing_authority_code_eia", "=", "CISO"), ("datetime_utc", ">=", pd.Timestamp("2019-01-01"))]
    pq.write_table(read("core_eia930__hourly_net_generation_by_energy_source", ["datetime_utc", "generation_energy_source", "net_generation_reported_mwh"], ciso), folder + "/ca930.parquet")
    pq.write_table(read("core_eia930__hourly_operations", ["datetime_utc", "net_generation_reported_mwh", "interchange_reported_mwh", "demand_reported_mwh"], ciso), folder + "/caops.parquet")
    plants = read("core_eia860__scd_plants", ["plant_id_eia", "report_date", "balancing_authority_code_eia"], None).to_pandas().dropna()
    plants = plants.sort_values("report_date").drop_duplicates("plant_id_eia", keep="last")
    ids = plants[plants.balancing_authority_code_eia == "CISO"].plant_id_eia.astype(int).tolist()
    pq.write_table(read("core_eia923__monthly_generation_fuel", ["report_date", "plant_id_eia", "fuel_type_code_agg", "net_generation_mwh"],
                        [("fuel_type_code_agg", "in", ["NG", "GEO"]), ("plant_id_eia", "in", ids), ("report_date", ">=", pd.Timestamp("2019-01-01"))]), folder + "/ca923.parquet")
    pq.write_table(read("core_eia923__monthly_energy_storage", ["report_date", "plant_id_eia", "prime_mover_code", "fuel_consumed_for_electricity_units"],
                        [("prime_mover_code", "=", "BA"), ("plant_id_eia", "in", ids), ("report_date", ">=", pd.Timestamp("2019-01-01"))]), folder + "/castorage.parquet")
    stacks = lambda year: read("core_epacems__hourly_emissions", ["plant_id_eia", "operating_datetime_utc", "operating_time_hours", "gross_load_mw"],
                               [("state", "=", "CA"), ("year", "=", year)]).to_pandas()
    with ThreadPoolExecutor(8) as pool:
        e = pd.concat(pool.map(stacks, range(2019, 2027)))
    e = e[e.plant_id_eia.isin(ids)]
    (e.gross_load_mw * e.operating_time_hours).groupby(e.operating_datetime_utc).sum().rename("mwh").to_frame().to_parquet(folder + "/caepa.parquet")


def run(folder, out):
    q = pd.read_parquet(folder + "/ca930.parquet").pivot(index="datetime_utc", columns="generation_energy_source", values="net_generation_reported_mwh")[["gas", "other", "geothermal"]].astype(float)
    q.index = pd.DatetimeIndex(q.index)
    stack = pd.read_parquet(folder + "/caepa.parquet").mwh
    stack.index = pd.DatetimeIndex(stack.index)
    m923 = pd.read_parquet(folder + "/ca923.parquet")
    m923 = m923.groupby([pd.to_datetime(m923.report_date).dt.strftime("%Y-%m"), "fuel_type_code_agg"]).net_generation_mwh.sum().unstack() / 1e6
    store = pd.read_parquet(folder + "/castorage.parquet")  # electricity drawn by batteries, from the same monthly reports
    store = store.groupby(pd.to_datetime(store.report_date).dt.strftime("%Y-%m")).fuel_consumed_for_electricity_units.sum() / 1e6

    print("period | hours | gas per MWh of stack output | of charging | of discharging | R2 | midday reported, stacks (GW)")
    clean = []
    for a, b in PERIODS:
        a, b = pd.Timestamp(a), pd.Timestamp(b)
        best = None
        for lag in (0, 1, 2):  # hours may be labelled by start or end, and California's labels ran an hour late until December 2025
            d = q.set_axis(q.index - pd.Timedelta(hours=lag)).loc[a:b - pd.Timedelta(hours=1)].join(stack).dropna(subset=["gas", "other", "mwh"])
            net = d.other - OTHER
            x = np.c_[np.ones(len(d)), d.mwh, -net.clip(upper=0), net.clip(lower=0)]
            beta = np.linalg.lstsq(x, d.gas, rcond=None)[0]
            err = d.gas - x @ beta
            r2 = 1 - (err**2).sum() / ((d.gas - d.gas.mean())**2).sum()
            if best is None or r2 > best[0]:
                best = r2, beta, x, err, d
        r2, beta, x, err, d = best
        s = pd.DataFrame(x * err.values[:, None]).groupby(d.index.floor("D").values).sum().values
        bread = np.linalg.pinv(x.T @ x)
        se = np.sqrt(np.diag(bread @ s.T @ s @ bread))
        hour = d.index.tz_localize("UTC").tz_convert("America/Los_Angeles").hour
        mid = d[(hour >= 10) & (hour < 14)]
        print(f"{a:%Y-%m-%d} to {b:%Y-%m-%d} | {len(d)} | " + " | ".join(f"{beta[i]:.2f} ± {se[i]:.2f}" for i in (1, 2, 3)) + f" | {r2:.3f} | {mid.gas.mean() / 1e3:.1f}, {mid.mwh.mean() / 1e3:.1f}")
        clean.append(d.assign(charging=-(d.other - OTHER).clip(upper=0)))
    d = pd.concat(clean)
    local = d.index.tz_localize("UTC").tz_convert("America/Los_Angeles")
    d["month"], mid = local.strftime("%Y-%m"), (local.hour >= 10) & (local.hour < 14)
    t = pd.DataFrame({"hours": d.groupby("month").size(), "eia930_twh": d.groupby("month").gas.sum() / 1e6, "eia923_twh": m923.NG, "stacks_gross_twh": d.groupby("month").mwh.sum() / 1e6,
                      "eia923_charging_twh": store, "eia923_geothermal_twh": m923.GEO, "eia930_geothermal_twh": d.groupby("month").geothermal.sum() / 1e6, "gas_minus_stacks_night_gw": (d.gas - d.mwh)[local.hour < 4].groupby(d.month[local.hour < 4]).mean() / 1e3, "eia930_midday_gw": d[mid].groupby("month").gas.mean() / 1e3,
                      "stacks_midday_gw": d[mid].groupby("month").mwh.mean() / 1e3, "charging_midday_gw": d[mid].groupby("month").charging.mean() / 1e3}).dropna(subset=["eia930_twh"])
    t = t[t.index >= "2019-01"]
    t.round(3).rename_axis("month").to_csv(out, lineterminator="\n")
    full = t.dropna().query("index < '2025-12' or index > '2025-12'")  # leave out the month of the change
    y = full.groupby(full.index.str[:4])[["eia930_twh", "eia923_twh", "eia923_charging_twh", "eia923_geothermal_twh", "eia930_geothermal_twh"]].sum()
    y["months"] = full.groupby(full.index.str[:4]).size()
    y["excess"] = y.eia930_twh - y.eia923_twh
    print(y.round(2))
    o = pd.read_parquet(folder + "/caops.parquet").set_index("datetime_utc").astype(float)
    o.index = pd.DatetimeIndex(o.index)
    o = q.join(o.assign(balance=o.net_generation_reported_mwh - o.interchange_reported_mwh - o.demand_reported_mwh))
    o["stacks"], o["charging"] = stack.reindex(o.index - pd.Timedelta(hours=1)).values, -(o.other - OTHER).clip(upper=0)
    local = o.index.tz_localize("UTC").tz_convert("America/Los_Angeles")
    o = o[(local.hour >= 11) & (local.hour < 15)]
    local = o.index.tz_localize("UTC").tz_convert("America/Los_Angeles")
    show = o[["gas", "stacks", "charging", "net_generation_reported_mwh", "demand_reported_mwh", "balance"]].rename(columns=lambda c: c.replace("_reported_mwh", "")) / 1e3
    near = (o.index >= FIX - pd.Timedelta(days=5)) & (o.index < FIX + pd.Timedelta(days=5))
    print("\nMidday GW by day around the change\n", show[near].groupby(local[near].date).mean().round(1))
    dark = q.assign(gap=q.gas - stack.reindex(q.index - pd.Timedelta(hours=1)).values)
    clock = dark.index.tz_localize("UTC").tz_convert("America/Los_Angeles")
    dark, clock = dark[(clock.hour < 4)], clock[clock.hour < 4]
    near = (dark.index >= FIX - pd.Timedelta(days=5)) & (dark.index < FIX + pd.Timedelta(days=5))
    print("\nMidnight-4 a.m. GW by day: gas minus stacks, geothermal\n", (dark[near].groupby(clock[near].date)[["gap", "geothermal"]].mean() / 1e3).round(2))
    print("\nMidday GW by year, split at the change\n", show.groupby([np.where(o.index < FIX, "before", "after"), local.year]).mean().round(1))


if __name__ == "__main__":
    {"fetch": fetch, "run": run}[sys.argv[1]](*sys.argv[2:])
