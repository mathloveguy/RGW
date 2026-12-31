"""Automated verification suite for projects/primary-aluminum/."""

from __future__ import annotations

import csv
import sys
from pathlib import Path

from al_chem import (
    AL2O3_T_PER_T_AL_MIN,
    CO2_T_PER_T_AL_MIN,
    C_T_PER_T_AL_MIN,
    FARADAY,
    FARADAY_KAH_PER_T_AL,
    GWP100_C2F6,
    GWP100_CF4,
    M_AL,
    M_AL2O3,
    M_O2,
    O2_T_PER_T_AL_INERT,
    PATHWAYS,
    rxn_thermo_bath,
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

    # 1. Exact stoichiometry & mass closure
    # Al2O3 -> 2 Al + 1.5 O2
    check(abs(AL2O3_T_PER_T_AL_MIN - (1.0 + O2_T_PER_T_AL_INERT)) < 1e-12, "Inert anode mass closure failed")
    # Al2O3 + 1.5 C -> 2 Al + 1.5 CO2
    check(abs(AL2O3_T_PER_T_AL_MIN + C_T_PER_T_AL_MIN - (1.0 + CO2_T_PER_T_AL_MIN)) < 1e-12, "Carbon anode mass closure failed")
    # Faraday charge check: 3 mol e- per mol Al
    f_chk = 3.0 * FARADAY * (1e6 / M_AL) / 3.6e6
    check(abs(f_chk - FARADAY_KAH_PER_T_AL) < 1e-9, "Faraday kAh/t Al mismatch")
    check(2979.0 < FARADAY_KAH_PER_T_AL < 2981.0, f"Unexpected FARADAY_KAH_PER_T_AL={FARADAY_KAH_PER_T_AL:.2f}")
    # AR6 GWP100 PFCs
    check(GWP100_CF4 == 7380.0 and GWP100_C2F6 == 12400.0, "AR6 PFC GWPs mismatch")

    # 2. Bath thermochemistry at 960 C
    ct = rxn_thermo_bath({"Al2O3_a": 1.0, "C_gr": 1.5}, {"Al_s": 2.0, "CO2_g": 1.5})
    it = rxn_thermo_bath({"Al2O3_a": 1.0}, {"Al_s": 2.0, "O2_g": 1.5})
    check(1.16 < ct["e_rev_960C_V"] < 1.22, f"Carbon anode E_rev(960C)={ct['e_rev_960C_V']}")
    check(2.18 < it["e_rev_960C_V"] < 2.25, f"Inert anode E_rev(960C)={it['e_rev_960C_V']}")
    check(it["e_rev_960C_V"] - ct["e_rev_960C_V"] > 1.0, "Inert-vs-carbon E_rev gap must exceed 1.0 V")

    # 3. CSV checks
    for fn in ("al_thermo.csv", "al_voltage_budget.csv", "al_pathways.csv", "al_global_ledger.csv", "potline_thermal_ode.csv", "al_dispatch_lp.csv"):
        p = res / fn
        check(p.exists() and p.stat().st_size > 100, f"Missing/empty CSV: {fn}")

    # 4. Voltage budget sum check
    with (res / "al_voltage_budget.csv").open() as f:
        vrows = list(csv.DictReader(f))
    for r in vrows:
        s = sum(float(r[k]) for k in ("e_rev_960C_V", "anode_overpot_V", "cathode_overpot_V", "bath_ohmic_V", "bubble_res_V", "ext_bus_anode_V"))
        check(abs(s - float(r["v_cell_total_V"])) < 1e-6, f"Voltage budget sum error for {r['cell_design']}")

    # 5. Pathways & ledger check
    with (res / "al_pathways.csv").open() as f:
        prows = {r["pathway"]: r for r in csv.DictReader(f)}
    for k, r in prows.items():
        csum = sum(float(r[c]) for c in ("capex_ann_usd_t", "elec_usd_t", "alumina_usd_t", "anode_usd_t", "labor_maint_usd_t"))
        check(abs(csum - float(r["total_usd_t_al"])) <= 0.03, f"Pathway cost sum mismatch: {k}")
        gsum = sum(float(r[c]) for c in ("direct_co2_t_t", "pfc_co2e_t_t", "scope2_co2_t_t", "bayer_co2_t_t"))
        check(abs(gsum - float(r["total_co2e_t_t"])) <= 0.005, f"Pathway CO2e sum mismatch: {k}")
    check(float(prows["INERT_CONV_CATHODE"]["ac_mwh_t"]) > float(prows["HH_MODERN_ZERO_PWR"]["ac_mwh_t"]) + 2.5,
          "Inert anode without TiB2 must carry >2.5 MWh/t penalty")
    check(float(prows["HH_MODERN_ZERO_PWR"]["total_co2e_t_t"]) > 3.5,
          "Zero-power carbon HH must still emit >3.5 t CO2e/t (anode + PFC + 2.21 Bayer)")
    check(float(prows["HH_GLOBAL_AVG"]["total_co2e_t_t"]) > 12.0,
          "Core smelting+Bayer global avg must exceed 12 t CO2e/t Al")

    # 6. Thermal ODE check (realistic 40% sidewall fraction + actuator lag!)
    with (res / "potline_thermal_ode.csv").open() as f:
        orows = list(csv.DictReader(f))
    for cell in ("HH_MODERN_CARBON", "INERT_TIB2_WETTED"):
        blk = [r for r in orows if r["cell"] == cell and r["shell"] == "FIXED_SHELL" and float(r["i_frac"]) == 0.0][0]
        check(blk["safe_48h"] == "False" and float(blk["hours_to_superheat_loss"]) < 1.5, f"Blackout must breach rapidly: {cell}")
        enp85 = [r for r in orows if r["cell"] == cell and r["shell"] == "ACTIVE_SIDEWALL_40PCT" and float(r["i_frac"]) == 0.85][0]
        check(enp85["safe_48h"] == "True", f"Active 40% sidewall shell must stabilize I=0.85: {cell}")
        # Confirm sidewall-only 40% CANNOT stabilize extreme I=0.75 steady-state!
        enp75 = [r for r in orows if r["cell"] == cell and r["shell"] == "ACTIVE_SIDEWALL_40PCT" and float(r["i_frac"]) == 0.75][0]
        check(enp75["safe_48h"] == "False", f"Sidewall-only 40% must NOT stabilize I=0.75 steady-state: {cell}")

    # 7. Dispatch LP checks
    with (res / "al_dispatch_lp.csv").open() as f:
        lrows = list(csv.DictReader(f))
    check(len(lrows) >= 33, f"Expected >=33 LP rows (incl. SIDEWALL_ONLY_85_115), got {len(lrows)}")
    for r in lrows:
        check(r["status"] == "optimal", f"Non-optimal LP: {r['site']} {r['mode']}")
        check(float(r["identity_err"]) < 0.01, f"LP identity error: {r['site']} {r['mode']}")
        csum = sum(float(r[k]) for k in ("pv_usd_t", "wd_usd_t", "bess_usd_t", "smelter_cap_usd_t", "ingot_usd_t", "fixed_non_elec_usd_t"))
        check(abs(csum - float(r["total_usd_t_al"])) <= 0.03, f"LP component resum error: {r['site']} {r['mode']}")
    # MOD_ENPOT must beat RIGID in every site (2035)
    for site in ("pilbara", "odisha", "gujarat", "bahia", "sweden_se1", "west_texas", "pohang"):
        rm = [r for r in lrows if r["site"] == site and r["year"] == "2035" and r["mode"] == "MOD_ENPOT_75_115"][0]
        rr = [r for r in lrows if r["site"] == site and r["year"] == "2035" and r["mode"] == "RIGID_95_100"][0]
        check(float(rm["total_usd_t_al"]) < float(rr["total_usd_t_al"]), f"MOD_ENPOT must beat RIGID at {site}")

    # 8. Ledger check
    with (res / "al_global_ledger.csv").open() as f:
        grows = {r["scenario"]: r for r in csv.DictReader(f)}
    check(abs(float(grows["BAU_GLOBAL_AVG"]["avoided_vs_bau_gt_co2e"])) < 1e-6, "BAU avoided must be 0")
    check(float(grows["INERT_TIB2_ZERO_PWR_EBAYER"]["avoided_vs_bau_gt_co2e"]) > float(grows["COAL_EXIT_ONLY_ZERO_PWR"]["avoided_vs_bau_gt_co2e"]) + 3.0,
          "Inert+eBayer must avoid >3 Gt more than zero-power carbon HH")

    print(f"\nSUMMARY: {CHECKS - len(FAILS)} / {CHECKS} checks passed, {len(FAILS)} failures.")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
