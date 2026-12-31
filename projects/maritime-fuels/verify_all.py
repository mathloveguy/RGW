"""Hardened verification suite for projects/maritime-fuels/."""

from __future__ import annotations

import csv
import sys
from pathlib import Path

from shipping_fuels import (
    GLOBAL_SHIPPING_GT_YR,
    GWP100_CH4_FOSSIL,
    GWP100_N2O,
    GWP20_CH4_FOSSIL,
    N_FRAC_NH3,
    battery_range_wall,
    eval_fuel,
    load_pilbara_green_nh3,
)

CHECKS = 0
FAILS: list[str] = []


def check(cond: bool, msg: str) -> None:
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILS.append(msg)
        print(f"FAIL: {msg}")


def main() -> int:
    res = Path(__file__).parent / "results"
    check(GWP100_CH4_FOSSIL == 29.8 and GWP20_CH4_FOSSIL == 82.5 and GWP100_N2O == 273.0, "AR6 GWPs mismatch")

    for fn in ("marine_fuels.csv", "battery_range_wall.csv", "maritime_global_ledger.csv"):
        p = res / fn
        check(p.exists() and p.stat().st_size > 100, f"Missing/empty CSV: {fn}")

    with (res / "marine_fuels.csv").open() as f:
        rows = {r["fuel"]: r for r in csv.DictReader(f)}
    check(len(rows) == 10, f"Expected 10 fuels, got {len(rows)}")

    nh3_lp = load_pilbara_green_nh3()
    check(abs(float(rows["E_NH3_LOW_N2O_0P1"]["fuel_usd_t"]) - (nh3_lp + 40.0)) < 0.2,
          "e-NH3 bunker cost != Pilbara 2035 LP + $40/t")

    vlsfo = rows["VLSFO_MGO_ICE"]
    for k, r in rows.items():
        check(abs(float(r["fuel_usd_mwh_shaft"]) + float(r["capex_adder_usd_mwh"]) - float(r["total_usd_mwh_shaft"])) <= 0.02,
              f"Cost sum error: {k}")
        check(abs(float(r["co2_only_g_kwh"]) + float(r["slip_n2o_ch4_g_kwh_100"]) - float(r["total_g_kwh_100"])) <= 0.2,
              f"GHG100 sum error: {k}")
        exp_pct100 = 100.0 * (float(vlsfo["total_g_kwh_100"]) - float(r["total_g_kwh_100"])) / float(vlsfo["total_g_kwh_100"])
        check(abs(exp_pct100 - float(r["avoided_pct_100"])) <= 0.2, f"avoided_pct_100 mismatch: {k}")
        check(float(r["vol_ratio_vs_vlsfo"]) >= 1.0 - 1e-6, f"vol_ratio < 1 for {k}")
        if k not in ("VLSFO_MGO_ICE",) and float(r["total_g_kwh_100"]) < float(vlsfo["total_g_kwh_100"]):
            exp_ab = (float(r["total_usd_mwh_shaft"]) - float(vlsfo["total_usd_mwh_shaft"])) / ((float(vlsfo["total_g_kwh_100"]) - float(r["total_g_kwh_100"])) / 1000.0)
            check(abs(exp_ab - float(r["usd_per_tco2e100"])) <= 0.2, f"$/tCO2e mismatch: {k}")
        elif k != "VLSFO_MGO_ICE":
            check(r["usd_per_tco2e100"] == "", f"Net-worse fuel {k} must have blank $/tCO2e (no 9999 sentinel)")

    # Physical checks (incl. F-01 e-NH3 vs e-MeOH exact check and F-02 LNG no double-count!)
    lng_bad = rows["LNG_OTTO_SLIP_3P1"]
    lng_hpdi = rows["LNG_HPDI_SLIP_0P2"]
    nh3_ultra = rows["E_NH3_ULTRA_0P02"]
    nh3_ok = rows["E_NH3_LOW_N2O_0P1"]
    nh3_mid = rows["E_NH3_MID_N2O_0P5"]
    nh3_bad = rows["E_NH3_HIGH_N2O_2P0"]
    meoh_ps = rows["E_MEOH_PS_CO2"]
    meoh_dac = rows["E_MEOH_DAC_CO2"]
    lh2 = rows["LH2_CRYO_FC"]

    check(float(lng_bad["total_g_kwh_100"]) > float(vlsfo["total_g_kwh_100"]) and float(lng_bad["total_g_kwh_100"]) < 705.0,
          f"LNG Otto 3.1% corrected (no CH4 CO2 double-count) should be ~699 g/kWh, got {lng_bad['total_g_kwh_100']}")
    check(float(lng_bad["total_g_kwh_20"]) > 940.0, "LNG Otto GWP20 must exceed 940 g/kWh")
    check(float(lng_hpdi["usd_per_tco2e100"]) < 0.0, "LNG HPDI must show negative abatement cost vs $700/t VLSFO")
    check(float(nh3_ultra["total_g_kwh_100"]) > float(meoh_dac["total_g_kwh_100"]) + 20.0,
          "With 5% MGO pilot, e-NH3 0.02% (61.2) must remain above e-MeOH (34.3)")
    check(float(nh3_mid["total_g_kwh_100"]) > float(vlsfo["total_g_kwh_100"]),
          "Even 0.5% N-to-N2O slip in e-NH3 must be WORSE than VLSFO!")
    check(float(nh3_bad["total_g_kwh_100"]) > 4.0 * float(vlsfo["total_g_kwh_100"]),
          "2.0% N-to-N2O slip in e-NH3 must be >4x VLSFO!")
    check(float(nh3_ok["total_g_kwh_100"]) < 0.28 * float(vlsfo["total_g_kwh_100"]),
          "SCR-controlled 0.1% N2O e-NH3 must cut GHG100 >72%")
    check(abs(float(meoh_ps["vol_ratio_vs_vlsfo"]) - 2.28) <= 0.02, "e-MeOH vol ratio must be ~2.28x")
    check(abs(float(lh2["vol_ratio_vs_vlsfo"]) - 6.17) <= 0.02, "LH2 tanked vol ratio must be ~6.17x")

    # Battery range wall recomputation check
    b_exp = battery_range_wall()
    with (res / "battery_range_wall.csv").open() as f:
        brows = list(csv.DictReader(f))
    check(len(brows) == len(b_exp), "battery_range_wall.csv row count mismatch")
    for r, e in zip(brows, b_exp):
        check(r["vessel"] == e["vessel"] and abs(float(r["batt_pct_of_dwt"]) - e["batt_pct_of_dwt"]) < 0.1,
              f"Battery CSV mismatch: {r['vessel']} {r['range_nm']}")
    ferry20 = [r for r in brows if r["vessel"] == "COASTAL_FERRY_2MW" and int(r["range_nm"]) == 20][0]
    bulk5500 = [r for r in brows if r["vessel"] == "KAMSARMAX_BULK_9MW" and int(r["range_nm"]) == 5500][0]
    check(ferry20["feasible_lt_25pct_dwt"] == "True", "20 nm coastal ferry must be battery-feasible")
    check(bulk5500["feasible_lt_25pct_dwt"] == "False" and float(bulk5500["batt_pct_of_dwt"]) > 30.0,
          "5,500 nm Kamsarmax 9MW battery must exceed 30% DWT")

    # Ledger checks (incl. F-05 CH4 SLCP blank TCRE!)
    with (res / "maritime_global_ledger.csv").open() as f:
        grows = {r["scenario"]: r for r in csv.DictReader(f)}
    check(abs(float(grows["BAU_VLSFO"]["cum_2030_2060_gt_co2e"]) - 31.0 * GLOBAL_SHIPPING_GT_YR) <= 0.02, "BAU 31-yr sum mismatch")
    check(grows["LNG_LPDF_TRAP"]["tcre_warming_avoided_c"] == "", "LNG_LPDF_TRAP CH4 SLCP must leave TCRE blank")
    check(float(grows["E_NH3_0P5_N2O_TRAP"]["avoided_vs_bau_gt_co2e"]) < 0.0, "0.5% N2O trap must be negative")
    check(float(grows["E_NH3_0P02_ULTRA_SCR"]["avoided_vs_bau_gt_co2e"]) > 19.0, "0.02% e-NH3 must avoid >19 Gt")
    check(float(grows["E_MEOH_DAC"]["avoided_vs_bau_gt_co2e"]) > float(grows["E_NH3_0P02_ULTRA_SCR"]["avoided_vs_bau_gt_co2e"]),
          "e-MeOH DAC must avoid more than e-NH3 0.02% with 5% MGO pilot")

    print(f"\nSUMMARY: {CHECKS - len(FAILS)} / {CHECKS} checks passed, {len(FAILS)} failures.")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
