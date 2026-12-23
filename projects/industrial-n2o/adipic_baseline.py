"""How many of the Florida adipic acid plant's 2022-2023 carbon credits depend on the choice of baseline years?

python adipic_baseline.py

Reads n2o_plants.csv. Credits = N2O the plant would have emitted at its baseline abatement rate, minus what it reported. The N2O formed before
abatement is not public for 2022-2023, so the range uses the amounts implied by years with a published abatement rate (press reports of EPA data).
"""
import os

import pandas as pd

d = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "n2o_plants.csv"))
p = d[(d.FacilityID == 1004962) & (d.process == "adipic acid")].set_index("year")
RATE = {2015: 0.91, 2018: 0.75, 2020: 0.70, 2021: 0.82}  # share of N2O destroyed
formed = {y: p.n2o_t[y] / (1 - r) for y, r in RATE.items()}
print("N2O formed, thousand tonnes:", {y: round(v / 1e3) for y, v in formed.items()})
for a, b in [(2012, 2015), (2016, 2020), (2022, 2023)]:
    print(f"Reported {a}-{b}: {p.n2o_t.loc[a:b].mean():,.0f} t a year, {p.n2o_t.loc[a:b].mean() * 265 / 1e6:.2f} Mt CO2e")
actual, issued = p.n2o_t.loc[2022:2023].mean(), p.credits_tco2e.loc[2022:2023].mean()
print(f"Credits issued to date {p.credits_tco2e.sum() / 1e6:.1f} million; 2022-2023 average {issued / 1e6:.2f} Mt a year")
for gwp in (265, 298):
    print(f"At {gwp} times CO2: implied baseline emissions {actual + issued / gwp:,.0f} t a year")
    for rate in (0.91, 0.90):
        share = [((1 - rate) * f - actual) * gwp / issued for f in (min(formed.values()), max(formed.values()))]
        print(f"  baseline of {rate:.0%} destroyed: {share[0]:.0%}-{share[1]:.0%} of the credits issued")
fixed = [((p.n2o_t.loc[2012:2015].mean() - actual) * g / issued) for g in (265, 298)]
print(f"Baseline equal to average 2012-2015 emissions: {fixed[0]:.0%}-{fixed[1]:.0%} of the credits issued")
