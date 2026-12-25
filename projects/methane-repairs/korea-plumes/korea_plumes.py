#!/usr/bin/env python3
"""Every calculated number in README.md, from korea_plumes.csv and korea_looks.csv (standard library)."""
import csv, pathlib, statistics as st

H = pathlib.Path(__file__).resolve().parent
P = list(csv.DictReader(open(H / "korea_plumes.csv")))
L = list(csv.DictReader(open(H / "korea_looks.csv")))

# AR5 100-year factor (the one Korea's inventory uses) and AR5 20-year factor without feedbacks.
GWP100, GWP20 = 28, 84
# GIR inventory workbook 1990-2024 (2006 guidelines), sheet CH4, kt CO2-eq.
LANDFILL_2024 = 10962.7
CH4_2024 = 34220.8
NATGAS_FUGITIVE_2024 = 748.0
PETROCHEM_2024 = 216.5
# National inventory report 2025, table 7-14: landfill CH4 recovered in 2023, kt CH4.
LANDFILL_2023, RECOVERED_2023, OX = 11312.0, 93.2, 0.1
LANDFILLS = ["S01", "S02", "S04", "S06", "S13"]

def kt(kg_h):
    return kg_h * 8760 / 1e6

def source(sid):
    p = [r for r in P if r["source_id"] == sid]
    l = [r for r in L if r["source_id"] == sid]
    clear = [r for r in l if r["clear"] == "1"]
    by_date = {}
    for r in p:
        by_date.setdefault(r["time_utc"][:10], []).append(r)
    # Rate of a look = sum of its distinct plumes; records sharing one plume mask (column
    # shared_mask) count once, at their mean; a look with any unpublished rate is left out.
    def total(v):
        g = {}
        for r in v:
            g.setdefault(r["shared_mask"] or r["plume_id"], []).append(float(r["rate_kg_h"]))
        return sum(st.mean(x) for x in g.values())
    rates = [total(v) for v in by_date.values() if all(r["rate_kg_h"] for r in v)]
    quiet = [float(r["pod50_kg_h"]) for r in clear if r["plume"] == "0" and r["pod50_kg_h"]]
    mean = st.mean(rates) if rates else None
    # Share of all dates with a scene over the point, cloudy or not (the first pass counted a
    # cloudy date only when it held a plume, which raises the share).
    share = sum(r["plume"] == "1" for r in l) / len(l)
    return dict(sid=sid, plumes=len(p), scenes_dates=len(l), clear=len(clear), det=sum(r["plume"] == "1" for r in l),
                share=share, rated=len(rates), mean=mean,
                lo=min(rates) if rates else None, hi=max(rates) if rates else None,
                first=min(by_date), last=max(by_date),
                quiet_pod50=st.median(quiet) if quiet else None,
                low_kt=kt(mean * share) if rates else None,
                high_kt=kt(mean) if rates else None)

S = [source(s) for s in sorted({r["source_id"] for r in P})]

def f(v, n=0):
    return "-" if v is None else f"{v:,.{n}f}"

print(f"pulled {P[0]['pull_utc']}; methane plumes {len(P)}; with a published rate "
      f"{sum(bool(r['rate_kg_h']) for r in P)}; sources {len(S)}")
print("id  dates-covered clear det plumes rated mean_kg/h min max first last quiet_POD50")
for s in S:
    print(s["sid"], s["scenes_dates"], s["clear"], s["det"], s["plumes"], s["rated"], f(s["mean"]),
          f(s["lo"]), f(s["hi"]), s["first"], s["last"], f(s["quiet_pod50"]))

print("\nif-it-held-all-year scenario: low = mean x (plume dates/all pass dates), high = mean")
print("id  kt_CH4  ktCO2e_100  ktCO2e_20")
def line(name, lo, hi):
    print(name, f"{lo:.1f}-{hi:.1f}", f"{lo*GWP100:,.0f}-{hi*GWP100:,.0f}",
          f"{lo*GWP20:,.0f}-{hi*GWP20:,.0f}")
rated = [s for s in S if s["mean"] is not None]
for s in rated:
    line(s["sid"], s["low_kt"], s["high_kt"])
groups = {"all rated": rated,
          "landfills": [s for s in rated if s["sid"] in LANDFILLS],
          "S01+S02+S04+S06": [s for s in rated if s["sid"] in ("S01", "S02", "S04", "S06")]}
for n, g in groups.items():
    line(n, sum(s["low_kt"] for s in g), sum(s["high_kt"] for s in g))

lf_kt = LANDFILL_2024 / GWP100
lo = sum(s["low_kt"] for s in groups["landfills"])
hi = sum(s["high_kt"] for s in groups["landfills"])
print(f"\nlandfill inventory 2024: {lf_kt:.0f} kt CH4; five imaged landfills = "
      f"{100*lo/lf_kt:.0f}-{100*hi/lf_kt:.0f}% of it")
emitted = LANDFILL_2023 / GWP100
generated = emitted / (1 - OX) + RECOVERED_2023
print(f"inventory 2023: emitted {emitted:.0f} kt, recovered {RECOVERED_2023} kt, implied generation "
      f"{generated:.0f} kt, implied recovery share {100*RECOVERED_2023/generated:.0f}%")
print(f"inventory 2024, kt CH4: all sources {CH4_2024/GWP100:.0f}; natural gas fugitive "
      f"{NATGAS_FUGITIVE_2024/GWP100:.1f}; petrochemical process {PETROCHEM_2024/GWP100:.1f}; "
      f"landfill share of all methane {100*LANDFILL_2024/CH4_2024:.0f}%")
dae = next(s for s in S if s["sid"] == "S03")
print(f"S03 scenario vs petrochemical process line: "
      f"{dae['low_kt']/(PETROCHEM_2024/GWP100):.1f}-{dae['high_kt']/(PETROCHEM_2024/GWP100):.1f} times")
slc = [s for s in S if s["sid"] == "S02"][0]
print(f"S02 at 100-year factor vs Sudokwon corporation 2025 statement (996,488 tCO2e): "
      f"{100*slc['low_kt']*GWP100/996.488:.0f}-{100*slc['high_kt']*GWP100/996.488:.0f}%")
print(f"S02 power station 2024: 188.7 GWh from 50 MW = {100*188.7/(50*8.784):.0f}% load factor")

import math
pts = [(float(r["lon"]), float(r["lat"])) for r in P if r["source_id"] == "S03"]
print(f"S03 largest distance between plume origins: {max(math.hypot((a[0]-b[0])*111320*math.cos(math.radians(a[1])), (a[1]-b[1])*110950) for a in pts for b in pts):.0f} m")
tot = [s for s in S if s["mean"] is not None]
print(f"all rated sources, share of 57 Gt global at 100 years: {100*sum(s['low_kt'] for s in tot)*GWP100/57e6:.4f}-"
      f"{100*sum(s['high_kt'] for s in tot)*GWP100/57e6:.4f}%")
