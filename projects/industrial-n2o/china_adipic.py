"""First carbon credits for Chinese adipic acid plants: N2O destroyed per credit, and what days without treatment add.

python china_adipic.py

Reads china_adipic.csv, copied from the public project data reports. N2O left after treatment (tonnes) is from the verification reports
(registry files 135779, 135776, 135782). Days below 90% destroyed and venting times are listed in the project data reports.
"""
import os

import pandas as pd

GWP = 265
LEFT = {"CAR2050": 1266, "CAR2059": 95.73, "CAR2062": 126.72}
DAYS_BELOW = {"CAR2050": 35, "CAR2059": 18, "CAR2062": 1}
VENTS = {
    "CAR2050": [("2025-10-10 09:00", "2025-10-13 10:00"), ("2025-10-21 07:00", "2025-10-23 17:59"), ("2026-02-02 21:01", "2026-02-03 16:30"), ("2026-01-08 10:31", "2026-01-09 11:13"),
                ("2026-01-18 10:00", "2026-01-18 13:59"), ("2025-09-02 17:11", "2025-09-05 17:28"), ("2025-09-20 13:00", "2025-09-21 12:00")],
    "CAR2059": [("2025-10-15 12:00", "2025-10-27 05:59"), ("2025-11-03 17:00", "2025-11-06 21:59"), ("2025-12-24 10:00", "2025-12-24 13:59"), ("2026-02-01 16:00", "2026-02-01 19:59"),
                ("2026-02-24 16:00", "2026-02-24 17:59")],
    "CAR2062": [("2025-09-27 01:30", "2025-09-27 13:40"), ("2025-12-09 09:00", "2025-12-09 17:00")]}

d = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "china_adipic.csv"), parse_dates=["start", "end"])
rows = []
for code, g in d.groupby("project"):
    formed, credits, acid, left = g.n2o_formed_t.sum(), g.credits_tco2e.sum(), g.adipic_acid_t.sum(), LEFT[code]
    days = (g.end.max() - g.start.min()).days + 1
    counted = days - DAYS_BELOW[code]
    per_day = formed / counted  # tonnes of N2O formed on an average counted day
    vent_days = sum((pd.Timestamp(b) - pd.Timestamp(a)).total_seconds() for a, b in VENTS[code]) / 86400
    low, high = vent_days * per_day, DAYS_BELOW[code] * per_day  # full output released: only while venting, or on every day below 90%
    # Compare physical gas quantities, excluding energy and steam adjustments to credits.
    destroyed = formed - left
    at_ninety = destroyed / 0.90 - formed
    if not (0 < destroyed <= formed and counted > 0 and high > 0):
        raise ValueError(code)
    if abs(destroyed / (formed + at_ninety) - 0.90) > 1e-10:
        raise ValueError("90% threshold")
    rows.append({"plant": g.plant.iloc[0], "days": days, "below90": DAYS_BELOW[code], "vent_days": vent_days, "formed_t": formed, "left_t": left, "destroyed": 1 - left / formed,
                 "formed_below_pct_at_90": 100 * at_ninety / high,
                 "untreated_t_at_90": at_ninety, "all_days_destroyed_pct": 100 * destroyed / (formed + high),
                 "cut_mt": (formed - left) * GWP / 1e6, "credits": credits, "cut_per_credit": (formed - left) * GWP / credits, "formed_kg_t": 1000 * formed / acid, "left_kg_t": 1000 * left / acid,
                 "day_ktco2e": per_day * GWP / 1000, "day_credits": credits / counted, "uncounted_low_mt": low * GWP / 1e6, "uncounted_high_mt": high * GWP / 1e6,
                 "kg_t_with_vents": 1000 * (left + low) / (acid + vent_days * acid / counted), "kg_t_all_days": 1000 * (left + high) / (acid * days / counted),
                 "cut_mt_year": (formed - left) * GWP / 1e6 * 365 / days, "baseline_check": formed * 0.1 * GWP / g.baseline_tco2e.sum()})
t = pd.DataFrame(rows).set_index("plant")
print(t.T.round(3).to_string())
print(f"\nAll three: {t.formed_t.sum():,.0f} t formed, {t.formed_t.sum() - t.left_t.sum():,.0f} t destroyed = {t.cut_mt.sum():.1f} Mt CO2e, {t.credits.sum():,.0f} credits, "
      f"{t.cut_mt.sum() * 1e6 / t.credits.sum():.1f} t CO2e destroyed per credit, {t.cut_mt_year.sum():.0f} Mt a year at this pace")
print(f"Days not counted: {t.uncounted_low_mt.sum():.1f} to {t.uncounted_high_mt.sum():.1f} Mt CO2e if the usual output was released")
