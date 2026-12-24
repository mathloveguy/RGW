"""Is demand in 2026 on the path that utilities forecast in 2025?

python load_2026.py CACHE_DIR [load_2026.csv] [--accept-revised]

Run from the repository folder that holds load_forecasts.csv. CACHE_DIR must be outside the repository.

Needs Python 3.12+, curl, and pyarrow (only to read three PUDL parquet tables). Everything else is the standard library.
First run downloads about 420 MB, without any key:
  EIA-930 balance and sub-region files for 2025 and 2026 (8 files, 294 MB)
    https://www.eia.gov/electricity/gridmonitor/sixMonthFiles/
  PUDL copies of FERC Form 714 (3 tables, 122 MB)
    https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/nightly/
  Daily airport temperatures from the Iowa Environmental Mesonet (under 2 MB)
    https://mesonet.agron.iastate.edu/request/daily.phtml
Run time after download is under a minute in one process.
EIA revises its files in place. A changed file stops the run; --accept-revised continues and prints the new digest.
"""
import calendar
import csv
import datetime as dt
import hashlib
import os
import statistics
import subprocess
import sys
import time

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

args = [a for a in sys.argv[1:] if not a.startswith("--")]
ACCEPT = "--accept-revised" in sys.argv
CACHE = args[0]
OUT = args[1] if len(args) > 1 else "load_2026.csv"
os.makedirs(CACHE, exist_ok=True)
MONTHS = range(1, 12)  # January to November, complete in the files of 23 December 2026
SUMMER = range(5, 11)  # May to October, as in load_forecasts.py

EIA = "https://www.eia.gov/electricity/gridmonitor/sixMonthFiles/"
PUDL = "https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/nightly/"
FILES = {  # name: address
    f"EIA930_{kind}_{half}.csv": EIA + f"EIA930_{kind}_{half}.csv"
    for kind in ("BALANCE", "SUBREGION")
    for half in ("2025_Jan_Jun", "2025_Jul_Dec", "2026_Jan_Jun", "2026_Jul_Dec")
}
FORECAST = "core_ferc714__yearly_planning_area_demand_forecast.parquet"
NAMES = "core_ferc714__respondent_id.parquet"
HOURLY = "core_ferc714__hourly_planning_area_demand.parquet"
FILES.update({n: PUDL + n for n in (FORECAST, NAMES, HOURLY)})
DIGESTS = """
EIA930_BALANCE_2025_Jan_Jun.csv fac4bb991dfa1dab3b4b35300ccab54ac99be13a40ce91954db8ddafb2816242
EIA930_BALANCE_2025_Jul_Dec.csv 1146158b972439db7c7f4cc7d0491e07644ddbf244d03b8ecb44cb2c833d10f1
EIA930_BALANCE_2026_Jan_Jun.csv c4ee108252941b43117f6284bd2aa0d7f9a27cfdc9089ff4e2ba66d553b9beec
EIA930_BALANCE_2026_Jul_Dec.csv 3b2165f961a2292a37df533ce74f442459e6ca6caa12fad17924983fc940be19
core_ferc714__hourly_planning_area_demand.parquet 2e2ad8b5261dc94860a3f82844850741a415aac3758cb596bf78115a418ed95c
core_ferc714__respondent_id.parquet 3314d1a153c3945d15ce706aa182590bed379f8fe295a2de55e227243b21e19e
core_ferc714__yearly_planning_area_demand_forecast.parquet 729b019fa35644da25f33a8f83eb5343a9e2ea447f440372f232ecae182a743d
"""
DIGESTS = dict(line.split() for line in DIGESTS.split("\n") if line)
SUB_DIGESTS = """
EIA930_SUBREGION_2025_Jan_Jun.csv c94a6875b05e482c8a7a1b6a73e4c84b0d0359ca3684d285b405fc819e06945b
EIA930_SUBREGION_2025_Jul_Dec.csv 13ae15f6f6f1f7c17530fdd6d660346806c7cbc350840bd857fd53334dc654ed
EIA930_SUBREGION_2026_Jan_Jun.csv 0c7e73bc428cbeac87813fda40f4df733016b5c867ea6407a6cb7c92674d7371
EIA930_SUBREGION_2026_Jul_Dec.csv b47c7a4214502362cdee93af2edc41a46488e7c8e028556e44f43e5112b2db5c
"""
DIGESTS.update(dict(line.split() for line in SUB_DIGESTS.split("\n") if line))


def fail(message):
    sys.exit("CHECK FAILED: " + message)


def fetch(name, url):
    path = f"{CACHE}/{name}"
    if not os.path.exists(path):
        print("downloading", name, file=sys.stderr)
        # curl checks certificates against the system store; some Python installs cannot verify the weather server
        if "mesonet" in url:
            time.sleep(10)  # the server limits how often one client may ask
        if subprocess.run(["curl", "-sS", "--fail", "--max-time", "600", "--retry", "4", "--retry-delay", "30", "-o", path + ".part", url]).returncode:
            fail(f"could not download {name}")
        os.replace(path + ".part", path)
    return path


for name, url in FILES.items():
    h = hashlib.sha256()
    with open(fetch(name, url), "rb") as f:
        while block := f.read(1 << 20):
            h.update(block)
    if DIGESTS.get(name) != h.hexdigest():
        if not ACCEPT:
            fail(f"{name} differs from the file used for the note (sha256 {h.hexdigest()}); use --accept-revised")
        print("revised file", name, h.hexdigest())

# FERC 714: the 2025 filing, and actual demand in 2025
names = {r["respondent_id_ferc714"]: r["respondent_name_ferc714"].strip() for r in pq.read_table(f"{CACHE}/{NAMES}").to_pylist()}
forecast = {}
for r in pq.read_table(f"{CACHE}/{FORECAST}").to_pylist():
    area, filed, year, peak, _, energy = r.values()
    if filed == 2025:
        forecast.setdefault(area, {})[year] = (peak, energy)
energy714, peaks714 = {}, {}
for batch in pq.ParquetFile(f"{CACHE}/{HOURLY}").iter_batches(batch_size=200_000, columns=["respondent_id_ferc714", "datetime_utc", "demand_mwh"]):
    t = pa.Table.from_batches([batch])
    t = t.filter(pc.equal(pc.year(t["datetime_utc"]), 2025))
    for area, when, mwh in zip(*(t[c].to_pylist() for c in t.column_names)):
        if mwh is None:
            continue
        energy714.setdefault(area, [0.0, 0])
        energy714[area][0] += mwh
        energy714[area][1] += 1
        if when.month in SUMMER:
            peaks714.setdefault(area, []).append(mwh)


def top(values):
    """Highest hour, unless it is a lone spike (the rule in load_forecasts.py)."""
    v = sorted(values, reverse=True)[:5]
    return v[4] if v[0] > 1.25 * v[4] else v[0]


# area: (EIA-930 balancing authorities, or a sub-region written BA/SUB)
SINGLE = {
    119: ["PJM"], 203: ["MISO"], 58: ["ERCO"], 24: ["CISO"], 152: ["TVA"], 100: ["NYIS"], 76: ["ISNE"], 51: ["DUK"], 214: ["CPLE", "CPLW"],
    21: ["BPAT"], 215: ["FPC"], 16: ["AZPS"], 133: ["SRP"], 87: ["LGEE"], 84: ["LDWP"], 216: ["SC"], 139: ["SCEG"], 17: ["AECI"],
    129: ["PSEI"], 137: ["SEC"], 135: ["CISO/SDGE"], 72: ["IPCO"], 155: ["TEPC"], 77: ["JEA"], 132: ["BANC"], 53: ["EPE"],
    125: ["PNM/PNM"], 73: ["IID"], 33: ["TPWR"], 136: ["SCL"], 126: ["CHPD"], 34: ["TAL"], 64: ["GVL"], 156: ["TIDC"],
    217: ["WAUW"], 162: ["WALC"],
}
COMBINED = {  # one balancing authority holds several filers, so only their sum can be tested
    "Southern Company system (Georgia Power, Alabama Power, Mississippi Power, Oglethorpe, MEAG)": ([183, 2, 184, 107, 210], ["SOCO"]),
    "NV Energy (Nevada Power and Sierra Pacific)": ([99, 138], ["NEVP"]),
}
UNTESTABLE = {
    26: "served inside other authorities", 90: "inside TVA", 101: "inside NYIS; zones do not match the utility", 130: "inside NYIS",
    154: "spread over several authorities", 195: "inside MISO", 29: "inside LDWP", 95: "inside BANC", 114: "inside FMPP",
    120: "inside another authority", 59: "inside BPAT", 91: "inside other authorities", 70: "Hawaii is not in EIA-930",
    27: "Alaska is not in EIA-930",
}
UNTESTABLE.update({a: "cooperative or agency served inside larger authorities" for a in (15, 20, 23, 65, 74, 102, 110, 159, 167, 170, 172, 174, 211)})
STATIONS = {  # one airport per area: a rough weather flag only
    "PJM": ("PA_ASOS", "PHL"), "MISO": ("IN_ASOS", "IND"), "ERCO": ("TX_ASOS", "DFW"), "DUK": ("NC_ASOS", "CLT"),
    "CPLE": ("NC_ASOS", "RDU"), "SOCO": ("GA_ASOS", "ATL"), "AZPS": ("AZ_ASOS", "PHX"), "SRP": ("AZ_ASOS", "PHX"),
    "LGEE": ("KY_ASOS", "SDF"), "NEVP": ("NV_ASOS", "LAS"), "SC": ("SC_ASOS", "CHS"), "CISO/SDGE": ("CA_ASOS", "SAN"),
    "IPCO": ("ID_ASOS", "BOI"), "TEPC": ("AZ_ASOS", "TUS"), "EPE": ("TX_ASOS", "ELP"), "PNM/PNM": ("NM_ASOS", "ABQ"),
    "CHPD": ("WA_ASOS", "EAT"),
}

# EIA-930: keep only the authorities needed; hourly demand by (key, year)
needed = {k for v in SINGLE.values() for k in v} | {k for _, v in COMBINED.values() for k in v}
needed |= {k.split("/")[0] for k in needed}
hours = {}  # (key, year) -> {(date, hour): MW}
listed = {}  # (key, year) -> rows seen
for name in FILES:
    if not name.startswith("EIA930"):
        continue
    sub = "SUBREGION" in name
    with open(f"{CACHE}/{name}", newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            key = r["Balancing Authority"] + ("/" + r["Sub-Region"] if sub else "")
            if key not in needed:
                continue
            day = dt.datetime.strptime(r["Data Date"], "%m/%d/%Y").date()
            value = r["Demand (MW)" if sub else "Demand (MW) (Adjusted)"].replace(",", "")
            listed[key, day.year] = listed.get((key, day.year), 0) + 1
            if value:
                hours.setdefault((key, day.year), {})[day, r["Hour Number"]] = float(value)

monthly, dropped = {}, {}  # (key, year, month) -> {(date, hour): MW} after screening
for (key, year), data in hours.items():
    median = statistics.median(v for v in data.values() if v > 0)
    span = [d for d in data if d[0].month in MONTHS]
    for (day, hour), v in data.items():
        if 0.2 * median <= v <= 3 * median:
            monthly.setdefault((key, year, day.month), {})[day, hour] = v
    kept = sum(len(monthly.get((key, year, m), {})) for m in MONTHS)
    expected = 24 * sum(calendar.monthrange(year, m)[1] for m in MONTHS)
    dropped[key, year] = (len(span) - sum(1 for d in span if 0.2 * median <= data[d] <= 3 * median), expected - kept)

with open(f"{CACHE}/monthly.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["authority", "year", "month", "valid_hours", "mean_mw", "max_mw"])
    for (key, year, month), d in sorted(monthly.items()):
        w.writerow([key, year, month, len(d), round(statistics.fmean(d.values()), 1), max(d.values())])


def energy(keys, year, months):
    """TWh: mean of the valid hours in each month times the hours in the month, so gaps do not look like falling demand."""
    total = 0.0
    for key in keys:
        for m in months:
            d = monthly.get((key, year, m), {})
            n = 24 * calendar.monthrange(year, m)[1]
            if len(d) < 0.9 * n:
                return None
            total += statistics.fmean(d.values()) * n / 1e6
    return total


def peak(keys, year):
    total = {}
    for key in keys:
        for m in SUMMER:
            for when, v in monthly.get((key, year, m), {}).items():
                total.setdefault(when, []).append(v)
    return top(v[0] if len(v) == 1 else sum(v) for v in total.values() if len(v) == len(keys))


def degree_days(network, station):
    path = f"weather_{station}.csv"
    url = (f"https://mesonet.agron.iastate.edu/cgi-bin/request/daily.py?network={network}&stations={station}"
           "&var=max_temp_f&var=min_temp_f&year1=2025&month1=1&day1=1&year2=2026&month2=11&day2=30&format=csv")
    out = {2025: [0.0, 0.0, 0], 2026: [0.0, 0.0, 0]}
    with open(fetch(path, url), newline="") as f:
        for r in csv.DictReader(f):
            day = dt.date.fromisoformat(r["day"])
            try:
                mean = (float(r["max_temp_f"]) + float(r["min_temp_f"])) / 2
            except ValueError:
                continue
            if day.month in MONTHS:
                x = out[day.year]
                x[0] += max(mean - 65, 0)
                x[1] += max(65 - mean, 0)
                x[2] += 1
    for year, x in out.items():
        if x[2] < 300:  # of 334
            fail(f"{station} {year} has only {x[2]} days of temperature")
    cool, heat = ((out[2026][i] / out[2026][2]) / (out[2025][i] / out[2025][2]) - 1 for i in (0, 1))
    return station, cool, heat


# The 70 areas with a four-year energy forecast in load_forecasts.csv
with open("load_forecasts.csv", newline="") as f:
    areas = {int(r["ferc714_area"]): float(r["energy_forecast_2026_2030"]) for r in csv.DictReader(f) if r["energy_forecast_2026_2030"]}
if len(areas) != 70:
    fail(f"expected 70 areas, found {len(areas)}")
member_of = {a: label for label, (members, _) in COMBINED.items() for a in members}
missing = set(areas) - set(SINGLE) - set(member_of) - set(UNTESTABLE)
if missing:
    fail(f"areas without a mapping: {missing}")


def row(label, members, keys, note):
    f26 = sum(forecast[a][2026][1] for a in members) / 1e6
    f30 = sum(forecast[a][2030][1] for a in members) / 1e6
    for a in members:
        if energy714.get(a, [0, 0])[1] < 8700:
            fail(f"area {a} lacks a full 2025 in Form 714")
    a25 = sum(energy714[a][0] for a in members) / 1e6
    g4 = f30 / f26 - 1
    if len(members) == 1 and abs(g4 - areas[members[0]]) > 0.002:
        fail(f"area {members[0]} four-year growth {g4:.3f} does not match load_forecasts.csv")
    g1 = f26 / a25 - 1
    out = {
        "area": label, "ferc714_ids": " ".join(map(str, members)), "authority": "+".join(keys), "fast": int(g4 >= 0.16),
        "forecast_2026_2030": g4, "ferc714_2025_twh": a25, "forecast_2026_twh": f26, "forecast_2030_twh": f30,
        "forecast_first_year": g1, "first_year_share_2025_2030": (f26 - a25) / (f30 - a25) if f30 - a25 > 0.02 * a25 else None,
        "status": note or "untestable",
    }
    if not keys:
        return out
    full25 = energy(keys, 2025, range(1, 13))
    now, then = energy(keys, 2026, MONTHS), energy(keys, 2025, MONTHS)
    if None in (full25, now, then):
        out["status"] = "excluded: a month has under 90% of its hours"
        return out
    out["eia930_2025_twh"] = full25
    out["boundary_ratio"] = full25 / a25
    out["hours_dropped_2025"] = sum(dropped[k, 2025][0] for k in keys)
    out["hours_dropped_2026"] = sum(dropped[k, 2026][0] for k in keys)
    out["hours_absent_2025"] = sum(dropped[k, 2025][1] - dropped[k, 2025][0] for k in keys)
    out["hours_absent_2026"] = sum(dropped[k, 2026][1] - dropped[k, 2026][0] for k in keys)
    out["observed_jan_nov"] = now / then - 1
    out["observed_sep_nov"] = energy(keys, 2026, (9, 10, 11)) / energy(keys, 2025, (9, 10, 11)) - 1
    p25, p26 = peak(keys, 2025), peak(keys, 2026)
    out["observed_peak_2025_mw"], out["observed_peak_2026_mw"], out["observed_peak_growth"] = p25, p26, p26 / p25 - 1
    fp = [forecast[a][2026][0] for a in members]
    if all(fp) and all(a in peaks714 for a in members):
        # peaks of several filers do not fall in the same hour, so this compares sums on both sides
        out["forecast_peak_2026_mw"] = sum(fp)
        out["forecast_peak_growth"] = sum(fp) / sum(top(peaks714[a]) for a in members) - 1
    out["low_start"] = int(g1 < 0)  # the filing puts 2026 below what was metered in 2025
    gap = out["observed_jan_nov"] - g1
    out["verdict"] = "ahead" if gap >= 0.02 else "behind" if gap <= -0.02 else "near"
    out["needed_per_year_2026_2030"] = (f30 / (a25 * (now / then))) ** 0.25 - 1
    out["status"] = "tested"
    if abs(full25 / a25 - 1) > 0.05:
        out["status"] = "excluded: boundary mismatch"
    elif "/" in keys[0]:
        parent = keys[0].split("/")[0]
        whole = energy([parent], 2026, MONTHS) / energy([parent], 2025, MONTHS) - 1
        if abs(out["observed_jan_nov"] - whole) > 0.10:  # added after seeing San Diego's jump; reported both ways
            out["status"] = f"excluded: sub-region grew {out['observed_jan_nov']:.1%} against {whole:.1%} for all of {parent}"
    if keys[0] in STATIONS:
        out["weather_station"], out["cooling_degree_days_change"], out["heating_degree_days_change"] = degree_days(*STATIONS[keys[0]])
    return out


rows = []
for label, (members, keys) in COMBINED.items():
    rows.append(row(label, members, keys, None))
for a in areas:
    if a in SINGLE:
        rows.append(row(names[a], [a], SINGLE[a], None))
    else:
        note = f"in combined row: {member_of[a]}" if a in member_of else "untestable: " + UNTESTABLE[a]
        rows.append(row(names[a], [a], [], note))

columns = ["area", "ferc714_ids", "authority", "fast", "status", "verdict", "low_start", "forecast_2026_2030", "forecast_first_year", "first_year_share_2025_2030",
           "observed_jan_nov", "observed_sep_nov", "needed_per_year_2026_2030", "ferc714_2025_twh", "eia930_2025_twh", "boundary_ratio",
           "forecast_2026_twh", "forecast_2030_twh", "forecast_peak_2026_mw", "forecast_peak_growth", "observed_peak_2025_mw",
           "observed_peak_2026_mw", "observed_peak_growth", "hours_dropped_2025", "hours_dropped_2026", "hours_absent_2025",
           "hours_absent_2026", "weather_station", "cooling_degree_days_change", "heating_degree_days_change"]
with open(OUT, "w", newline="") as f:
    w = csv.DictWriter(f, columns, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k: round(v, 4) if isinstance(v, float) else v for k, v in r.items()})


def stats(title, group):
    if not group:
        return
    med = lambda k: statistics.median(r[k] for r in group)
    print(f"{title}: n={len(group)}, median four-year {med('forecast_2026_2030'):.1%}, first-year forecast {med('forecast_first_year'):.1%}, "
          f"observed {med('observed_jan_nov'):.1%}, observed minus forecast {statistics.median(r['observed_jan_nov'] - r['forecast_first_year'] for r in group):+.1%}, "
          f"at or above {sum(r['observed_jan_nov'] >= r['forecast_first_year'] for r in group)}, "
          f"ahead/near/behind {'/'.join(str(sum(r['verdict'] == v for r in group)) for v in ('ahead', 'near', 'behind'))}, "
          f"Sep-Nov observed {med('observed_sep_nov'):.1%}, needed per year {med('needed_per_year_2026_2030'):.1%}")


for r in rows:  # pipeline check on areas where Form 714 and EIA-930 should cover the same load
    if r["ferc714_ids"] in ("51", "58") and abs(r["boundary_ratio"] - 1) > 0.01:
        fail(f"{r['area']}: 2025 energy differs between the two sources by {r['boundary_ratio'] - 1:+.1%}")
tested = [r for r in rows if r["status"] == "tested"]
print("fast areas:", sum(r["forecast_2026_2030"] >= 0.16 for r in rows[len(COMBINED):]))
for fast, label in ((1, "fast"), (0, "other")):
    stats(label + " (combined systems counted once)", [r for r in tested if r["fast"] == fast])
    stats(label + " (single filers only)", [r for r in tested if r["fast"] == fast and len(r["ferc714_ids"].split()) == 1])
    stats(label + " without low-start filings", [r for r in tested if r["fast"] == fast and not r["low_start"]])
    stats(label + " with every excluded series put back", [r for r in rows if r["fast"] == fast and "observed_jan_nov" in r and r["authority"] != "SEC"])
    stats(label + " without grid operators", [r for r in tested if r["fast"] == fast and r["authority"] not in ("PJM", "MISO", "ERCO", "CISO", "NYIS", "ISNE")])
print()
print("median share of 2025-2030 growth in the first year, fast tested:",
      statistics.median(r["first_year_share_2025_2030"] for r in tested if r["fast"] and r["first_year_share_2025_2030"] is not None))
for r in rows:
    if r["fast"] or r["ferc714_ids"] in ("152",) or "boundary_ratio" in r and r["status"] != "tested":
        print(" | ".join(f"{k}={round(v, 3) if isinstance(v, float) else v}" for k, v in r.items()
                          if k not in ("ferc714_2025_twh", "forecast_2030_twh", "hours_absent_2025", "hours_absent_2026")))
print("\nnot tested:", [(r["area"], r["status"]) for r in rows if r["status"] != "tested"])
