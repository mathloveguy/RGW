"""Ascend's Florida adipic acid credits (CAR1480): how other baselines would change them, and the uncredited quarter.

python adipic_baseline.py

Reads ascend_verified.csv (baseline, project emissions and credits per reporting period, from the public verification reports) and n2o_plants.csv
(emissions reported to EPA). The approved baseline destruction rate, 80.54%, is in the 2025 and 2026 project data reports (files 105357, 129897).
"""
import os

import pandas as pd

APPROVED = 0.8054
here = os.path.dirname(os.path.abspath(__file__))
v = pd.read_csv(os.path.join(here, "ascend_verified.csv"), parse_dates=["start", "end"])
v["days"] = (v.end - v.start).dt.days + 1
p = pd.read_csv(os.path.join(here, "n2o_plants.csv"))
epa = p[(p.FacilityID == 1004962) & (p.process == "adipic acid")].set_index("year").n2o_t
c = v.dropna(subset=["baseline_tco2e"])
year = c.start.dt.year

print("Verified figures by year, Mt CO2e")
print((c.groupby(year)[["baseline_tco2e", "project_tco2e", "credits_tco2e"]].sum() / 1e6).round(2).to_string())
print("\nProject emissions against EPA reports, tonnes N2O")
for y in (2022, 2023):
    n = (c.project_tco2e / c.gwp)[year == y].sum()
    print(f"  {y}: registry {n:,.0f}, EPA {epa[y]:,.0f} ({n / epa[y] - 1:+.0%})")

print("\nBaseline destruction rate, approved 80.54%")
q = c[year == 2021]
baseline_day = (q.baseline_tco2e / 298).sum() / q.days.sum()  # tonnes N2O
for r in (0.815, 0.82, 0.825):  # the press quotes 82% for 2021
    print(f"  if {r:.1%} was destroyed in 2021: {1 - baseline_day * 365 / (epa[2021] / (1 - r)):.1%}")
print(f"  known look-back years are 91% (2015), 83% (2017), 75% (2018) and 70% (2020), so 2016 and 2019 must average {(80.54 * 6 - 91 - 83 - 75 - 70) / 2:.0f}%")
for formed, base in ((26445, 1363221), (22231, 1145038)):  # April-June 2025 and 2026, from the same reports
    print(f"  {formed:,} t formed at 80.54% gives {formed * (1 - APPROVED) * 265:,.0f} t CO2e against {base:,} reported")

print("\nShare of the 2021-2025 credits that other baselines would give")
for alt in (0.91, 0.90):
    for floor in (False, True):
        e = c.baseline_tco2e * (1 - alt) / (1 - APPROVED) - c.project_tco2e
        print(f"  {alt:.0%}, {'periods below zero dropped' if floor else 'all periods netted'}: {(e.clip(lower=0) if floor else e).sum() / c.credits_tco2e.sum():.0%}")
mean = epa.loc[2012:2015].mean()
print(f"  average 2012-2015 emissions, 2022-2023 credits only: {(mean - epa.loc[2022:2023].mean()) * 265 * 2 / c.credits_tco2e[year.isin([2022, 2023])].sum():.0%}")

print("\nLargest possible distance below the mean, in standard deviations (the rule replaces years beyond 2)")
for n, k in ((5, 1), (6, 1), (6, 2)):  # reached when the k low years are equal and all the others are equal
    s = pd.Series([0.0] * k + [1.0] * (n - k))
    print(f"  {k} low year(s) of {n}: {s.mean() / s.std():.2f} (sample), {s.mean() / s.std(ddof=0):.2f} (population)")

print("\nJuly-September 2021, no credits requested")
rest = epa[2021] - (q.project_tco2e / 298).sum()
print(f"  EPA total {epa[2021]:,.0f} t, minus verified periods {(q.project_tco2e / 298).sum():,.0f} t, leaves {rest:,.0f} t for 1-19 January and July-September")
formed_day = baseline_day / (1 - APPROVED)
low, mid, high = 1763164, (1763164 + 1983336) / 2, 1983336  # baseline of the neighbouring quarters
for label, vented, total, base in [("central: January at the 2020 rate (30% vented)", 0.30, 1.0, mid), ("low: EPA total 5% too high, higher baseline", 0.30, 0.95, high),
                                   ("high: January at 20% vented, EPA total 5% too low, lower baseline", 0.20, 1.05, low), ("extreme: everything vented in January", 1.0, 1.0, mid)]:
    q3 = (rest + epa[2021] * (total - 1) - 19 * formed_day * vented) * 298
    print(f"  {label}: {q3 / 1e6:.2f} Mt against a baseline of about {base / 1e6:.2f}, excess {(q3 - base) / 1e6:+.2f} Mt")
