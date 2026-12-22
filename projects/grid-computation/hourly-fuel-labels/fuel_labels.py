"""Does EIA's hourly grid data count gas burned in former coal units as coal?

python fuel_labels.py fetch DIR            # about 2 minutes, reads PUDL's public nightly files from S3
python fuel_labels.py scan DIR scan.csv    # every plant with a former or part-time coal unit now burning gas, 2026
python fuel_labels.py units DIR            # unit by unit for the areas that failed, with ordinary gas plants as a control
python fuel_labels.py size DIR             # how much generation and CO2 is involved

Test: regress an area's hourly "coal" generation (EIA-930) on the measured hourly output (EPA) of its coal units and of each
gas-burning unit, with a separate constant per month. A coefficient near 1 means the unit is counted as coal, near 0 that it is not.
A unit's fuel is judged each month by its measured CO2 rate. Errors are clustered by day. Needs numpy, pandas and pyarrow.
"""
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import pyarrow.fs as pafs
import pyarrow.parquet as pq

ROOT = "pudl.catalyst.coop/nightly/"
COAL = ["BIT", "SUB", "LIG", "RC", "WC"]
START, END = "2025-01-01", "2026-10-01"  # EPA hourly data end 30 September 2026
CONTROL = {56237: "Lake Side", 56102: "Currant Creek", 55645: "Blue Spruce", 6112: "Fort St Vrain", 55835: "Rocky Mountain", 2322: "Clark", 55322: "Higgins"}
UNITS = {"PSCO": {"Pawnee 1": (6248, ["1"]), "Cherokee 4": (469, ["4"])}, "NEVP": {"North Valmy 1-2": (8224, ["1", "2"])}, "JEA": {"Northside 3": (667, ["3"])},
         "PACE": {"Jim Bridger 1-2": (8066, ["BW71", "BW72"]), "Naughton 1-2": (4162, ["1", "2"]), "Naughton 3": (4162, ["3"])},
         "MISO": {"Petersburg 3": (994, ["3"])}}
AREA = {470: "PSCO"}  # EIA's generator list puts Comanche in WACM, but its output appears in PSCO's hourly data
NEIGHBOR = {"PSCO": {"Laramie River": 6204, "Craig": 6021, "Nixon": 8219}}  # nearby coal plants outside the area, as a check on its footprint
# Electricity Maps' direct coal and gas factors, kg CO2 per MWh (eGRID 2023), config/zones at commit 0ccf4089, 21 December 2026
TRACKER = {"PSCO": (1086.65, 450.62), "NEVP": (1123.68, 403.26), "PACE": (1095.9, 411.65), "JEA": (1019.19, 575.99)}


def fetch(folder):
    os.makedirs(folder, exist_ok=True)
    fs = pafs.S3FileSystem(anonymous=True, region="us-west-2", proxy_options=os.environ.get("HTTPS_PROXY"))
    gens = pq.read_table(ROOT + "core_eia860m__changelog_generators.parquet", filesystem=fs,
                         columns=["report_date", "plant_id_eia", "plant_name_eia", "generator_id", "balancing_authority_code_eia", "capacity_mw", "energy_source_code_1"]).to_pandas()
    gens.to_parquet(folder + "/gens.parquet")
    keep = set(gens[gens.energy_source_code_1.isin(COAL) & (gens.capacity_mw >= 25)].plant_id_eia.astype(int)) | set(CONTROL)
    pq.write_table(pq.read_table(ROOT + "core_eia930__hourly_net_generation_by_energy_source.parquet", filesystem=fs,
                                 filters=[("datetime_utc", ">=", pd.Timestamp(START)), ("generation_energy_source", "in", ["coal", "gas"])]), folder + "/eia930.parquet")
    pq.write_table(pq.read_table(ROOT + "out_eia923__monthly_generation_fuel_combined.parquet", filesystem=fs, filters=[("report_date", ">=", pd.Timestamp(START))],
                                 columns=["report_date", "plant_id_eia", "energy_source_code", "prime_mover_code", "net_generation_mwh"]), folder + "/eia923.parquet")
    path = ROOT + "core_epacems__hourly_emissions.parquet"
    meta = pq.ParquetFile(fs.open_input_file(path)).metadata
    year = next(i for i in range(meta.num_columns) if meta.schema.column(i).path == "year")
    groups = [i for i in range(meta.num_row_groups) if meta.row_group(i).column(year).statistics.max >= 2025]

    def read(part):
        f, out = pq.ParquetFile(fs.open_input_file(path), metadata=meta), []
        for i in part:
            d = f.read_row_group(i, columns=["plant_id_eia", "emissions_unit_id_epa", "operating_datetime_utc", "operating_time_hours", "gross_load_mw", "co2_mass_tons"]).to_pandas()
            d = d[(d.operating_datetime_utc >= START) & d.plant_id_eia.isin(keep) & (d.gross_load_mw.fillna(0) > 0)]
            out.append(pd.DataFrame({"plant": d.plant_id_eia.astype(int), "unit": d.emissions_unit_id_epa.astype(str), "t": pd.to_datetime(d.operating_datetime_utc),
                                     "mwh": d.gross_load_mw * d.operating_time_hours, "co2": d.co2_mass_tons.fillna(0) * 0.90718474}))
        return pd.concat(out)

    with ThreadPoolExecutor(8) as pool:
        pd.concat(pool.map(read, [groups[k::8] for k in range(8)])).to_parquet(folder + "/epa.parquet")


def load(folder):
    gens = pd.read_parquet(folder + "/gens.parquet")
    last = gens[gens.balancing_authority_code_eia.notna()].sort_values("report_date").drop_duplicates("plant_id_eia", keep="last").set_index("plant_id_eia")
    e = pd.read_parquet(folder + "/epa.parquet")
    e["area"], e["name"] = e.plant.map(last.balancing_authority_code_eia.astype(str)), e.plant.map(last.plant_name_eia.astype(str))
    e["area"] = e.plant.map(AREA).fillna(e.area)
    e["month"] = e.t.dt.to_period("M")
    m = e.groupby(["plant", "unit", "month"])[["mwh", "co2"]].sum()
    e = e.join((m.co2 / m.mwh).rename("rate"), on=["plant", "unit", "month"])
    b = pd.read_parquet(folder + "/eia930.parquet")
    return e, b[b.generation_energy_source == "coal"]


def regress(area, columns, b, start, end):
    """Return {column: (coefficient, standard error, TWh)} and R squared. Hours may be labelled by their start or end, so try both."""
    y = b[b.balancing_authority_code_eia == area].set_index("datetime_utc").net_generation_adjusted_mwh
    x = pd.DataFrame(columns).reindex(pd.date_range(start, end, freq="h", inclusive="left")).fillna(0)
    x = x.loc[:, x.sum() > 2e4]
    best = None
    for lag in (0, 1):
        d = x.join(y.rename("y").set_axis(y.index - pd.Timedelta(hours=lag))).dropna()
        if len(d) < 1000 or d.y.std() == 0:
            return {}, 0
        design = np.c_[d[x.columns], pd.get_dummies(d.index.month).astype(float)]
        beta = np.linalg.lstsq(design, d.y, rcond=None)[0]
        error = d.y - design @ beta
        r2 = 1 - (error**2).sum() / ((d.y - d.y.mean())**2).sum()
        if best is None or r2 > best[0]:
            best = r2, beta, design, error, d.index.floor("D")
    r2, beta, design, error, day = best
    score = pd.DataFrame(design * error.values[:, None]).groupby(day.values).sum().values
    bread = np.linalg.pinv(design.T @ design)
    se = np.sqrt(np.diag(bread @ score.T @ score @ bread))
    return {c: (beta[i], se[i], x[c].sum() / 1e6) for i, c in enumerate(x.columns)}, r2


def scan(folder, out):
    e, b = load(folder)
    e, rows = e[(e.t >= "2026-01-01") & ~e.plant.isin(CONTROL)], []
    for area, q in e.groupby("area"):
        u = q.groupby(["plant", "unit"])[["mwh", "co2"]].sum()
        steam = u.index[(u.co2 / u.mwh).between(0.47, 0.72) & (u.mwh > 8e4)]  # 0.47 excludes combined cycles; 0.72 excludes coal
        gas = q[q.set_index(["plant", "unit"]).index.isin(steam) & (q.rate < 0.72)]
        if gas.empty:
            continue
        columns = {"coal units": q[q.rate > 0.85].groupby("t").mwh.sum(), "mixed": q[q.rate.between(0.72, 0.85)].groupby("t").mwh.sum()}
        columns.update({n: g.groupby("t").mwh.sum() for n, g in gas.groupby("name")})
        result, r2 = regress(area, columns, b, "2026-01-01", END)
        for n, (k, se, twh) in result.items():
            sound = r2 >= 0.9 and 0.75 < result.get("coal units", (1,))[0] < 1.15  # the area's own coal units must fit
            verdict = "" if n in ("coal units", "mixed") else "unclear" if not sound else "counted as coal" if k - 2 * se > 0.5 else "not counted as coal" if k + 2 * se < 0.5 and k < 0.25 else "unclear"
            rows.append((area, n, round(twh, 2), round(k, 2), round(se, 2), round(r2, 2), verdict))
    r = pd.DataFrame(rows, columns=["area", "plant", "gross_twh", "coefficient", "standard_error", "r2", "verdict"])
    r.to_csv(out, index=False)
    print(r[r.verdict != ""].to_string(index=False))


def units(folder):
    e, b = load(folder)
    periods = ["2025-01-01", "2025-08-01", "2026-01-01", "2026-04-01", "2026-07-01", END]
    for area, cases in UNITS.items():
        q = e[(e.area == area)]
        cuts = [d.replace("07-01", "08-01") if area == "NEVP" else d for d in periods]  # Nevada's labels change on 1 August 2026
        for start, end in zip(cuts, cuts[1:]):
            w = q[(q.t >= start) & (q.t < end)]
            columns, used = {}, pd.Series(False, index=w.index)
            for n, (plant, ids) in cases.items():
                pick = (w.plant == plant) & w.unit.isin(ids)
                used |= pick
                columns[n] = w[pick].groupby("t").mwh.sum()
            coal = w[~used & (w.rate > 0.72)]
            if area == "MISO":
                columns["other coal"] = coal.groupby("t").mwh.sum()
            else:  # few enough units to fit one by one
                columns.update({f"{n} {u}": g.groupby("t").mwh.sum() for (n, u), g in coal.groupby(["name", "unit"])})
            for n, plant in NEIGHBOR.get(area, {}).items():
                columns[n + " (outside)"] = e[(e.plant == plant) & (e.t >= start) & (e.t < end) & (e.rate > 0.72)].groupby("t").mwh.sum()
            columns["ordinary gas plants"] = w[w.plant.isin(CONTROL)].groupby("t").mwh.sum()
            result, r2 = regress(area, columns, b, start, end)
            known = [(n, v) for n, v in result.items() if n in cases or n in ("other coal", "ordinary gas plants") or "outside" in n]
            rest = [v[0] for n, v in result.items() if n not in dict(known)]
            print(area, start, end, f"r2 {r2:.2f}", " | ".join(f"{n} {v[0]:.2f} ± {v[1]:.2f}" for n, v in known) + (f" | {len(rest)} coal units, median {np.median(rest):.2f}" if rest else ""))


def size(folder):
    e, b = load(folder)
    gas = pd.read_parquet(folder + "/eia930.parquet")
    gas = gas[gas.generation_energy_source == "gas"]
    f = pd.read_parquet(folder + "/eia923.parquet")
    f["report_date"] = pd.to_datetime(f.report_date)
    f = f[(f.report_date >= "2026-01-01") & (f.prime_mover_code == "ST")]
    months = f.report_date.max()
    end = months + pd.DateOffset(months=1)
    print("January to", months.strftime("%B %Y"))
    for area, cases in UNITS.items():
        stop = pd.Timestamp("2026-08-01") if area == "NEVP" else end  # Nevada stopped on 1 August
        coal, other = (d[(d.balancing_authority_code_eia == area) & (d.datetime_utc >= "2026-01-01 07:00") & (d.datetime_utc < stop + pd.Timedelta(hours=7))].net_generation_adjusted_mwh.sum()
                       for d in (b, gas))
        plants = {c[0] for c in cases.values()}
        net = f[f.plant_id_eia.isin(plants) & (f.energy_source_code == "NG") & (f.report_date < stop)].net_generation_mwh.sum()
        w = e[(e.t >= "2026-01-01") & (e.t < stop) & (e.rate < 0.72)]
        co2 = sum(w[(w.plant == p) & w.unit.isin(ids)].co2.sum() for p, ids in cases.values())
        line = f"{area}: 'coal' {coal / 1e6:.2f} TWh, gas burned in the units {net / 1e6:.2f} TWh net ({net / coal:.0%}), measured CO2 {co2 / 1e6:.2f} Mt"
        if area in TRACKER:
            high, low = TRACKER[area]
            extra = net * high / 1e9 - co2 / 1e6
            total = (coal * high + other * low) / 1e9
            line += f", at the tracker's coal factor {net * high / 1e9:.2f} Mt, overstated {extra:.2f} Mt or {extra / (total - extra):.1%} of corrected fossil CO2"
        print(line)
    c = f[(f.plant_id_eia.isin([8042, 2727, 2721]))]
    coal = b[(b.balancing_authority_code_eia == "DUK") & (b.datetime_utc >= "2026-01-01 05:00") & (b.datetime_utc < end + pd.Timedelta(hours=5))].net_generation_adjusted_mwh.sum()
    print(f"DUK: 'coal' {coal / 1e6:.2f} TWh, coal burned {c[c.energy_source_code.isin(COAL)].net_generation_mwh.sum() / 1e6:.2f}, gas burned in the same units {c[c.energy_source_code == 'NG'].net_generation_mwh.sum() / 1e6:.2f} TWh net")


{"fetch": fetch, "scan": scan, "units": units, "size": size}[sys.argv[1]](*sys.argv[2:])
