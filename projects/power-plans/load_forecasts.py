"""How often did US utilities' fast-growth forecasts come true?

python load_forecasts.py CACHE_DIR [load_forecasts.csv]

Compares ten-year forecasts filed with FERC (Form 714, reports for 2006-2025) with the hourly demand the same planning areas
later reported. Growth runs from the first forecast year to four years later, for the forecast and for actual demand alike.
Reads PUDL's public nightly tables (120 MB on first use). Needs pandas, numpy and pyarrow.
"""
import os
import sys

import numpy as np
import pandas as pd
import pyarrow.fs as pafs
import pyarrow.parquet as pq

cache = sys.argv[1]
os.makedirs(cache, exist_ok=True)
fs = pafs.S3FileSystem(anonymous=True, region="us-west-2", proxy_options=os.environ.get("HTTPS_PROXY"))


def table(name, columns):
    path = f"{cache}/{name}.parquet"
    if not os.path.exists(path):
        pq.write_table(pq.read_table(f"pudl.catalyst.coop/nightly/{name}.parquet", filesystem=fs, columns=columns), path)
    return pd.read_parquet(path)


f = table("core_ferc714__yearly_planning_area_demand_forecast", None)
f.columns = ["area", "filed", "year", "peak", "winter", "energy"]
names = table("core_ferc714__respondent_id", None).set_index("respondent_id_ferc714").respondent_name_ferc714.str.strip()
h = table("core_ferc714__hourly_planning_area_demand", ["respondent_id_ferc714", "datetime_utc", "demand_mwh"])
h.columns = ["area", "t", "mw"]
h["year"] = h.t.dt.year
g = h[h.t.dt.month.between(5, 10)].groupby(["area", "year"]).mw
summer = pd.DataFrame({"max": g.max(), "n": g.count(), "fifth": g.apply(lambda s: s.nlargest(5).iloc[-1])})
summer["mw"] = np.where(summer["max"] > 1.25 * summer.fifth, summer.fifth, summer["max"])  # a lone spike is a meter error
g = h.groupby(["area", "year"]).mw
total = pd.DataFrame({"mwh": g.sum(), "n": g.count()})
ACTUAL = {"energy": total[(total.n >= 8700) & (total.mwh > 0)].mwh.unstack(), "peak": summer[(summer.n >= 4300) & (summer.mw > 0)].mw.unstack()}


def growth(kind):
    actual, rows = ACTUAL[kind], []
    for (area, filed), d in f[f[kind] > 0].groupby(["area", "filed"]):
        s = d.set_index("year")[kind]
        if filed + 1 in s and filed + 5 in s and area in actual.index and filed in actual.columns:
            now = actual.loc[area, filed]
            if 0.8 < s[filed + 1] / now < 1.25:  # otherwise the forecast and the meter cover different areas
                rows.append((area, filed, s[filed + 5] / s[filed + 1] - 1, actual.loc[area].get(filed + 5, np.nan) / actual.loc[area].get(filed + 1, np.nan) - 1))
    return pd.DataFrame(rows, columns=["area", "filed", "forecast", "actual"])


z = {k: growth(k) for k in ACTUAL}
for kind, d in z.items():
    done = d.dropna()
    odd = done[done.actual.abs() >= 0.6]
    print(f"\n{kind}: {len(done)} finished forecasts; dropped {len(odd)} with actual change of 60% or more, of which {(odd.forecast >= 0.16).sum()} forecast 16% or more")
    done = done[done.actual.abs() < 0.6]
    for since in (2006, 2010):
        for lo, hi in ((-1, 0.04), (0.04, 0.08), (0.08, 0.16), (0.16, 9)):
            q = done[(done.forecast >= lo) & (done.forecast < hi) & (done.filed >= since)]
            print(f"filed since {since}, forecast {lo:.0%} to {hi:.0%}: {len(q)} forecasts by {q.area.nunique()} areas, median forecast {q.forecast.median():.1%}, "
                  f"actual {q.actual.median():.1%}, met {(q.actual >= q.forecast).sum()}, at least half {(q.actual >= q.forecast / 2).sum()}")
    fast = done[done.forecast >= 0.16].groupby("area")[["forecast", "actual"]].mean()
    print(f"one vote per area: forecast {fast.forecast.median():.1%}, actual {fast.actual.median():.1%}, met on average {(fast.actual >= fast.forecast).sum()} of {len(fast)}")
    print("forecasts of 16% or more by filing year:", d[d.forecast >= 0.16].groupby("filed").size().to_dict(), "| areas in 2025:", (d.filed == 2025).sum())

print("\nForecasts of 2025, all areas together")
for kind, actual in ACTUAL.items():
    for filed in range(2020, 2025):
        q = f[(f.filed == filed) & (f.year == 2025) & (f[kind] > 0)].set_index("area")[[kind]].join(actual[[filed, 2025]]).dropna()
        q = q[(q[kind] / q[filed]).between(0.7, 1.8) & (q[2025] / q[filed]).between(0.7, 1.8)].sum()
        print(f"{kind} filed for {filed}: forecast growth {q[kind] / q[filed] - 1:.1%}, actual {q[2025] / q[filed] - 1:.1%}")

out = pd.DataFrame({"planning_area": names})
for kind, d in z.items():
    past = d.dropna()[lambda x: x.actual.abs() < 0.6].groupby("area").agg(n=("filed", "size"), forecast=("forecast", "mean"), actual=("actual", "mean"))
    out[[f"{kind}_past_forecasts", f"{kind}_past_forecast_growth", f"{kind}_past_actual_growth"]] = past
    out[f"{kind}_forecast_2026_2030"] = d[d.filed == 2025].set_index("area").forecast
    recent = f[(f.filed == 2022) & (f.year == 2025)].set_index("area")[kind]
    out[f"{kind}_2022_forecast_of_2025_miss"] = (recent / ACTUAL[kind][2025] - 1).where(lambda s: s.abs() < 0.4)
out = out[out.energy_forecast_2026_2030.notna() | out.peak_forecast_2026_2030.notna()].join(ACTUAL["peak"][2025].rename("peak_2025_mw")).sort_values("peak_2025_mw", ascending=False)
out.round(3).to_csv(sys.argv[2] if len(sys.argv) > 2 else "load_forecasts.csv", index_label="ferc714_area")
print(out[out.planning_area.str.contains("Tennessee|Arizona Public|PacifiCorp|Idaho Power|Nevada Power|Sierra Pacific|Georgia Power|ERCOT|Grant|Louisville|New Mexico|Salt River|El Paso|Duke")].drop(columns=["peak_2025_mw"]).round(3).to_string())
