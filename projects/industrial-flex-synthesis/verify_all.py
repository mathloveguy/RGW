"""Automated verification suite for projects/industrial-flex-synthesis/."""

from __future__ import annotations

import csv
import sys
from pathlib import Path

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
    for fn in ("co_location_lp.csv", "seven_pillar_ledger.csv", "seven_pillar_macc.csv"):
        p = res / fn
        check(p.exists() and p.stat().st_size > 100, f"Missing/empty CSV: {fn}")

    # 1. Co-location LP checks (48 rows = 8 configs x 6 rows)
    with (res / "co_location_lp.csv").open() as f:
        rows = list(csv.DictReader(f))
    check(len(rows) == 48, f"Expected 48 co-location rows, got {len(rows)}")
    groups: dict[tuple[str, str, str], dict[str, dict]] = {}
    for r in rows:
        if r["status"] == "optimal":
            check(float(r["identity_err_m_yr"]) < 0.01, f"Identity err: {r['site']} {r['config']}")
            csum = float(r["power_m_yr"]) + float(r["plant_m_yr"]) + float(r["stor_m_yr"])
            check(abs(csum - float(r["total_m_yr"])) <= 0.03, f"Re-sum err: {r['site']} {r['config']}")
        check(0.0 <= float(r["curt_and_loss_pct"]) <= 75.0,
              f"Curtailment out of range: {r['site']} {r['window']} {r['config']} = {r['curt_and_loss_pct']}%")
        groups.setdefault((r["site"], r["window"], r["dt_h"]), {})[r["config"]] = r
    for key, g in groups.items():
        s_sum = float(g["STANDALONE_SUM_400MW"]["total_m_yr"])
        s_hub = float(g["COLOCATED_HUB_400MW"]["total_m_yr"])
        check(s_hub < s_sum, f"Co-located hub must beat standalone sum for {key}: {s_hub} >= {s_sum}")
        check(float(g["COLOCATED_HUB_400MW"]["lcoe_eff_usd_mwh"]) < float(g["STANDALONE_SUM_400MW"]["lcoe_eff_usd_mwh"]),
              f"Hub LCOE must beat standalone sum for {key}")

    # 2. Seven-pillar ledger checks (exact vertical sum + CH4 SLCP exclusion from TCRE sum!)
    with (res / "seven_pillar_ledger.csv").open() as f:
        lrows = list(csv.DictReader(f))
    parts = [r for r in lrows if r["pillar"] != "TOTAL_SEVEN_PILLARS_NON_CCS"]
    tot = [r for r in lrows if r["pillar"] == "TOTAL_SEVEN_PILLARS_NON_CCS"][0]
    check(len(parts) == 7, f"Expected 7 pillars, got {len(parts)}")
    check(abs(sum(float(r["cum_2030_2060_gt_co2e"]) for r in parts) - float(tot["cum_2030_2060_gt_co2e"])) <= 0.06,
          "7-pillar central cumulative sum mismatch")
    check(abs(sum(float(r["annual_ss_gt_co2e_yr"]) for r in parts) - float(tot["annual_ss_gt_co2e_yr"])) <= 0.02,
          "7-pillar steady-state annual sum mismatch")
    ll_c = sum(float(r["tcre_or_slcp_c"]) for r in parts if r["climate_metric"] != "CH4_SLCP_2060")
    check(abs(ll_c - float(tot["tcre_or_slcp_c"])) <= 0.0005,
          "Long-lived TCRE warming sum mismatch (must exclude CH4 SLCP)")
    check(float(tot["cum_2030_2060_gt_co2e"]) > 150.0, "Total 7-pillar potential must exceed 150 Gt CO2e")

    # 3. MACC sorting check
    with (res / "seven_pillar_macc.csv").open() as f:
        mrows = list(csv.DictReader(f))
    vals = [float(r["usd_per_tco2e"]) for r in mrows]
    check(vals == sorted(vals), "seven_pillar_macc.csv must be sorted ascending by $/tCO2e")

    print(f"\nSUMMARY: {CHECKS - len(FAILS)} / {CHECKS} checks passed, {len(FAILS)} failures.")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
