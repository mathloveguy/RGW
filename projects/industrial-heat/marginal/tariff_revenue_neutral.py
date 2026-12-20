"""Dual-fuel network-fee free-riding, revenue-neutral tariff design & grid-connection CAPEX audit (2025, EUR).

Closes the two policy & engineering gaps exposed by EBOILER_STEAM.md:
  1. Network-fee revenue shortfall & revenue-neutral tariff design across 5 EUR grids
     (FR, DE-LU, ES, NL, IT-North; strictly EUR ex-tax, zero FX pooling, zero PJM data):
       - Reference annual network revenue R_ref defined explicitly on a static flat 1.0 MW_th
         all-electric benchmark (0.40 MW_e constant load, 3,504 MWh_e/yr, pure network fee
         ex-energy-spot and ex-electricity-tax/excise).
       - 5 concrete tariff designs compared across:
           * All-electric HTHP 0.8/8 (Const COP = 2.5, pure electricity)
           * Hybrid Gas + HTHP 90 C 0.8/8 (air-source eta_L = 0.42)
           * Hybrid Gas + E-boiler 2.0/8 (eta = 0.99, pressurized TES)
         on flat 1.0 MW_th plus real metered VEA_62 (1-shift) & VEA_33 (2-shift) loads:
           (a) Legacy host tariff (TURPE 7 LU, DE std100, ES 6.1TD, NL Liander MS, IT MTA3)
           (b) Naive top200_nl (alpha = 0.00; exact EUR and % shortfall / free-riding)
           (c) Fixed Reservation + top200_nl (alpha in {0.00, 0.25, 0.50, 0.75, 1.00},
               calibrated statically on 0.40 MW_e baseline; plus Basis-B per-kW_e check!)
           (d) Negative-price-exempt volumetric network fee (vol_neg_ex: EUR 0 when spot <= 0)
               + top-20% surplus-exempt volumetric variant (vol_nl20_ex)
           (e) Non-coincident monthly kW demand charge (ncp_mo)
  2. Grid-connection / substation reinforcement CAPEX break-even (EUR 0/100/200/400 per kW_e
     incremental above 0.8 MW_e, 25 yr, 7% WACC) for E-boiler 2.0/8 & 4.0/24 vs HP120a & HP120w
     across FR, DE-LU, ES, and NL (spot & alpha=0.50 fixed+top200_nl, plus VEA_62 check).

Epistemic status: AI-check modeled LP/MILP simulation only; no site bills, utility filings,
vendor quotes, human expert review, or realized emissions reductions.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from math import fsum

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import de_dispatch as ded
import eboiler_steam as ebs
import es_dispatch as esd
import fr_dispatch as frd
import nl_it_dispatch as nlit
import real_load_vfd as rlv

WACC = 0.07
CONN_LIFE = 25.0
BASE_MW_E = 0.40          # 1.0 MW_th / Const COP 2.5 flat baseline customer
ALPHAS = (0.00, 0.25, 0.50, 0.75, 1.00)
CONN_TIERS = (0.0, 100.0, 200.0, 400.0)   # EUR/kW_e incremental above 0.8 MW_e
GAS_EFF = ebs.GAS_EFF_LHV
GAS_EF_TH = ebs.GAS_EF_TH


def build_net_configs(args) -> dict[str, dict]:
    """Load 5 EUR grids and compute exact ex-tax reference network revenue R_ref on 0.40 MW_e flat."""
    eur = ebs.build_eur_grids(args)
    all_h = np.ones(8760, dtype=bool)
    base_e = np.full(8760, BASE_MW_E)

    # Local timestamps / month masks for monthly NCP & legacy tariffs
    fr_d = frd.load_year(args.fr, 2025)
    fr_cls = np.array([frd.turpe_class(dt, "trad") for dt in fr_d["dt_loc"]])
    fr_mo = np.array([dt.month for dt in fr_d["dt_loc"]])
    fr_rref, _ = frd.turpe_net_fee(base_e, fr_cls, frd.T7_LU_B, frd.T7_LU_C)

    sm = json.load(open(os.path.join(args.de, "smard_delu_2024_2025.json")))
    _, dts_de, _ = ded.load_smard_berlin(sm, 2025)
    de_mo = np.array([dt.month for dt in dts_de])
    de_rref = 100_000.0 * BASE_MW_E  # EUR 40,000/yr benchmark HV/MV network charge (EUR 100/kW-yr)

    es_d = esd.load_year(args.es, 2025)
    es_per = np.array([esd.period_61td(dt) for dt in es_d["dt_loc"]])
    es_mo = np.array([dt.month for dt in es_d["dt_loc"]])
    es_net_ene = esd.PEAJES_61TD_ENE[es_per] + esd.CARGOS_SEG4_ENE[es_per]   # ex-IEE network+charges
    es_net_pow = (esd.PEAJES_61TD_POW + esd.CARGOS_SEG4_POW) * 1000.0        # EUR/MW-yr per period
    es_rref = float((es_net_pow.sum() * BASE_MW_E) + (es_net_ene * base_e).sum())

    nl_d = nlit.load_country(args.nlit, "NL", "ec_nl_price_2025.json", "ec_nl_power_2025.json",
                             "ec_nl_cbpf_2025.json", "ec_nl_price_2024.json", nlit.AMS, nlit.EF_NL)
    nl_mo = np.array([d.month for d in nl_d["dt_loc"]])
    nl_nl = np.where(np.isfinite(nl_d["nl"]), nl_d["nl"], np.nanmedian(nl_d["nl"]))
    nl_rref = float((nlit.NL_MS_KW_CONT_MW_YR + 12.0 * nlit.NL_MS_KW_MAX_MW_MO) * BASE_MW_E + 8760.0 * BASE_MW_E * nlit.NL_MS_VAR_MWH)

    it_d = nlit.load_country(args.nlit, "IT-North", "ec_itn_price_2025.json", "ec_it_power_2025.json",
                             "ec_it_cbpf_2025.json", "ec_itn_price_2024.json", nlit.ROM, nlit.EF_IT)
    it_mo = np.array([d.month for d in it_d["dt_loc"]])
    it_net_ene = nlit.IT_ASOS_ENE + nlit.IT_ARIM_ENE + nlit.IT_TRAS_ENE_IND  # 56.514 ex-accisa
    it_rref = float(nlit.IT_TOT_POW_MW_YR * BASE_MW_E + 8760.0 * BASE_MW_E * it_net_ene)

    # Net-load cheapest 20% (surplus-exempt volumetric variant)
    fr_nl = np.where(np.isfinite(fr_d["nl"]), fr_d["nl"], np.nanmedian(fr_d["nl"]))
    de_nl = sm_nl = None
    _, _, a25 = ded.load_smard_berlin(sm, 2025)
    de_nl = np.nan_to_num(a25["load_resid"])
    es_nl = np.where(np.isfinite(es_d["nl"]), es_d["nl"], np.nanmedian(es_d["nl"]))
    it_nl = np.where(np.isfinite(it_d["nl"]), it_d["nl"], np.nanmedian(it_d["nl"]))

    specs = {
        "FR": dict(tax_mwh=frd.ACCISE_EI, mo=fr_mo, r_ref=fr_rref, nl_arr=fr_nl,
                   legacy_lbl="TURPE7_LU",
                   legacy=dict(vol_net=frd.T7_LU_C[fr_cls], turpe_classes=fr_cls, turpe_b_mw=frd.T7_LU_B)),
        "DE-LU": dict(tax_mwh=ded.IND_LEVIES_2025, mo=de_mo, r_ref=de_rref, nl_arr=de_nl,
                      legacy_lbl="std100",
                      legacy=dict(vol_net=np.zeros(8760), dem_terms=[(all_h, 100_000.0)])),
        "ES": dict(tax_mwh=0.0, mo=es_mo, r_ref=es_rref, nl_arr=es_nl,
                   legacy_lbl="6.1TD_exIEE",
                   legacy=dict(vol_net=es_net_ene, dem_terms=[(es_per <= k, float(es_net_pow[k])) for k in range(6)])),
        "NL": dict(tax_mwh=nlit.NL_EB_ELEC_S5, mo=nl_mo, r_ref=nl_rref, nl_arr=nl_nl,
                   legacy_lbl="Liander_MS",
                   legacy=dict(vol_net=np.full(8760, nlit.NL_MS_VAR_MWH),
                               dem_terms=[(all_h, nlit.NL_MS_KW_CONT_MW_YR)] + [(nl_mo == m, nlit.NL_MS_KW_MAX_MW_MO) for m in range(1, 13)])),
        "IT-N": dict(tax_mwh=nlit.IT_ACCISE_HOST, mo=it_mo, r_ref=it_rref, nl_arr=it_nl,
                     legacy_lbl="MTA3_exAcc",
                     legacy=dict(vol_net=np.full(8760, it_net_ene), dem_terms=[(all_h, nlit.IT_TOT_POW_MW_YR)])),
    }

    out = {}
    for nm, g in eur.items():
        sp = specs[nm]
        # Exact static calibration check on 0.40 MW_e flat under legacy tariff
        leg = sp["legacy"]
        leg_rev = fsum(leg["vol_net"] * base_e)
        if "turpe_classes" in leg:
            p_sub, _ = frd.turpe_net_fee(base_e, leg["turpe_classes"], leg["turpe_b_mw"], np.zeros(5))
            leg_rev += float(p_sub)
        for msk, rt in leg.get("dem_terms", []):
            if np.any(msk):
                leg_rev += float(base_e[msk].max()) * rt
        assert abs(leg_rev - sp["r_ref"]) < 1e-6, f"{nm} legacy ref mismatch: {leg_rev} vs {sp['r_ref']}"

        # Also assert zero overlap between negative spot hours & top-200 net-load scarcity hours
        sc200 = g["nl_sc"]
        assert not np.any((g["price"] <= 0.0) & sc200), f"{nm} neg price overlapped top200_nl"

        # Precompute cheapest-20% net-load mask for vol_nl20_ex
        nl20_mask = np.zeros(8760, dtype=bool)
        nl20_mask[np.argsort(sp["nl_arr"])[:1752]] = True

        merged = dict(g)
        merged.update(sp)
        merged["nl20_mask"] = nl20_mask
        out[nm] = merged
    return out


def make_design(g: dict, kind: str, cap_e: float = 0.0, basis_b: bool = False) -> dict:
    """Build exact network-fee descriptor and verify static R_ref calibration residual < EUR 0.01/yr."""
    T = 8760
    sp = g["price"]
    tax = g["tax_mwh"]
    r_ref = g["r_ref"]
    sc = g["nl_sc"]
    mo = g["mo"]
    base_e = np.full(T, BASE_MW_E)

    if kind == "legacy":
        leg = g["legacy"]
        return dict(vol_net=leg["vol_net"], dem_terms=leg.get("dem_terms"),
                    turpe_classes=leg.get("turpe_classes"), turpe_b_mw=leg.get("turpe_b_mw"),
                    fixed_yr=0.0, sc_mask=None, tax_mwh=tax, cal_err=0.0)

    if kind.startswith("alpha_"):
        alpha = float(kind.split("_")[1])
        if not basis_b:
            fixed_yr = alpha * r_ref
        else:
            # Basis B: fixed reservation scaled per MW_e connected capacity (normalized at 0.40 MW_e)
            fixed_yr = alpha * (r_ref / BASE_MW_E) * cap_e
        sc_rate = (1.0 - alpha) * r_ref / BASE_MW_E
        # Static calibration check on 0.40 MW_e flat (same for Basis A and Basis B when cap_e=0.40)
        cal_rev = alpha * r_ref + sc_rate * float(base_e[sc].max())
        cal_err = abs(cal_rev - r_ref)
        assert cal_err < 1e-6, f"alpha cal err {cal_err}"
        dt = [(sc, sc_rate)] if sc_rate > 0.0 else None
        return dict(vol_net=np.zeros(T), dem_terms=dt, fixed_yr=fixed_yr,
                    sc_mask=(sc if sc_rate > 0.0 else None), tax_mwh=tax, cal_err=cal_err)

    if kind == "vol_neg_ex":
        pos = sp > 0.0
        mwh_pos = float(base_e[pos].sum())
        rate = r_ref / mwh_pos
        vol = np.where(pos, rate, 0.0)
        cal_err = abs(fsum(vol * base_e) - r_ref)
        assert cal_err < 1e-6
        return dict(vol_net=vol, dem_terms=None, fixed_yr=0.0, sc_mask=None, tax_mwh=tax, cal_err=cal_err)

    if kind == "vol_nl20_ex":
        chg = ~g["nl20_mask"]
        mwh_chg = float(base_e[chg].sum())
        rate = r_ref / mwh_chg
        vol = np.where(chg, rate, 0.0)
        cal_err = abs(fsum(vol * base_e) - r_ref)
        assert cal_err < 1e-6
        return dict(vol_net=vol, dem_terms=None, fixed_yr=0.0, sc_mask=None, tax_mwh=tax, cal_err=cal_err)

    if kind == "ncp_mo":
        rate_mo = r_ref / (12.0 * BASE_MW_E)
        dterms = [(mo == m, rate_mo) for m in range(1, 13)]
        cal_rev = sum(float(base_e[m].max()) * rt for m, rt in dterms)
        cal_err = abs(cal_rev - r_ref)
        assert cal_err < 1e-6
        return dict(vol_net=np.zeros(T), dem_terms=dterms, fixed_yr=0.0, sc_mask=None, tax_mwh=tax, cal_err=cal_err)

    if kind == "spot_only":
        return dict(vol_net=np.zeros(T), dem_terms=None, fixed_yr=0.0, sc_mask=None, tax_mwh=0.0, cal_err=0.0)

    raise ValueError(kind)


def compute_net_fee(res: dict, des: dict) -> float:
    """Exact ex-tax network revenue collected by utility (EUR/yr)."""
    e = res["e"]
    fee = des["fixed_yr"] + fsum(des["vol_net"] * e)
    if des.get("turpe_classes") is not None:
        p_sub, _ = frd.turpe_net_fee(e, des["turpe_classes"], des["turpe_b_mw"], np.zeros(5))
        fee += float(p_sub)
    for msk, rt in des.get("dem_terms") or []:
        if np.any(msk):
            fee += float(e[msk].max()) * rt
    return float(fee)


def solve_case(demand: np.ndarray, g: dict, des: dict, arch: dict, cat: dict) -> dict:
    """Solve LP with exact network-fee + tax + energy/gas pricing and verify billing identity."""
    kind = arch["kind"]
    cap_e = arch["cap_e"]
    tes = arch["tes"]
    gas_on = arch["gas"]
    if kind == "hp_c25":
        cop_arr = np.full(len(demand), 2.5)
    elif kind == "eb":
        cop_arr = np.full(len(demand), ebs.EBOILER_ETA)
    elif kind == "hp90a":
        cop_arr = frd.lorenz_cop(g["temp"], t_sink_c=90.0, eta_l=0.42)
    elif kind == "hp120a":
        cop_arr = frd.lorenz_cop(g["temp"], t_sink_c=120.0, eta_l=0.42)
    elif kind == "hp120w":
        cop_arr = np.full(len(demand), 2.55)
    else:
        raise ValueError(kind)

    lp = g["price"] + des["tax_mwh"] + des["vol_net"]
    sc = des["sc_mask"]
    nd = (lp <= 0.0) & (~sc if sc is not None else np.ones(len(lp), dtype=bool))
    gas_fuel = (g["gas_th"] * GAS_EFF) if gas_on else 1e6   # prohibit gas cleanly for all-electric

    res = ebs.solve_steam_lp(
        demand=demand, cop=cop_arr, cap_e=cap_e, tes_mwh=tes,
        lin_price=lp, gas_price_fuel=gas_fuel, gas_eff=GAS_EFF, rte=arch.get("rte", 0.95),
        dem_terms=des.get("dem_terms"), no_dis_mask=nd,
        turpe_classes=des.get("turpe_classes"), turpe_b_mw=des.get("turpe_b_mw"),
    )
    if not gas_on:
        assert res["gas_th_mwh"] < 1e-6, f"All-electric used gas: {res['gas_th_mwh']}"
    net_fee = compute_net_fee(res, des)
    tot_bill = res["cost"] + des["fixed_yr"]
    # Verify bill decomposition: spot + tax + net_fee + gas == tot_bill (< EUR 0.01)
    decomp = fsum((g["price"] + des["tax_mwh"]) * res["e"]) + net_fee + fsum((g["gas_th"] * GAS_EFF) * res["g"])
    assert abs(decomp - tot_bill) < 0.01, f"Decomp mismatch: {decomp:.4f} vs {tot_bill:.4f}"

    co2_avg = ebs.score_co2_t(res, g["avg_ci"])
    co2_phy = ebs.score_co2_t(res, g["mef_phys"])

    # Compute LCOH (for grid-connection & cross-arch comparison)
    eb_arch = dict(kind="eb" if kind == "eb" else ("hp120w" if kind == "hp120w" else ("hp120a" if kind == "hp120a" else "hp90a")),
                   cap_e=cap_e, tes=tes)
    inc_cap, ann_cap, fom, vom_th = ebs.arch_annual_fixed(eb_arch, cat, float(cop_arr.mean()), tes_mode="p5_25")
    vom = res["gas_th_mwh"] * cat["gas_boiler"]["vom_other_19"] + res["elec_th_mwh"] * vom_th
    lcoh = (tot_bill + ann_cap + fom + vom) / float(demand.sum())
    return dict(
        res=res, tot_bill=tot_bill, net_fee=net_fee, rev_pct=100.0 * net_fee / g["r_ref"],
        rev_gap=net_fee - g["r_ref"], gsh=100.0 * res["gas_th_mwh"] / float(demand.sum()),
        co2_avg=co2_avg, co2_phy=co2_phy, lcoh=lcoh, inc_cap=inc_cap, ann_cap=ann_cap, fom=fom, vom=vom,
        sc_pk_mw=float(res["e"][g["nl_sc"]].max()), max_mw=float(res["e"].max()),
        err=res["err"], max_sim=res["max_sim"],
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fr", default="/tmp/rgw_heat/fr")
    ap.add_argument("--de", default="/tmp/rgw_de_heat")
    ap.add_argument("--es", default="workspace/agy/industrial-heat/es")
    ap.add_argument("--nlit", default="/tmp/rgw_heat/nl_it")
    ap.add_argument("--real-load", default="/tmp/rgw_heat/real_load")
    args = ap.parse_args()

    print("=" * 116)
    print("DUAL-FUEL NETWORK-FEE FREE-RIDING, REVENUE-NEUTRAL TARIFF DESIGN & GRID-CONNECTION CAPEX AUDIT (2025, EUR)")
    print("=" * 116)

    cat = ebs.load_dea_catalog(args.real_load)
    grids = build_net_configs(args)
    flat = np.ones(8760)
    vea_profs, _, tsv_sha, mast_sha = rlv.load_vea_profiles(args.real_load)

    print("\n[0] Reference network revenue R_ref (static flat 0.40 MW_e = 1.0 MW_th / COP 2.5, 3,504 MWh_e/yr, EUR ex-tax)")
    for nm, g in grids.items():
        print(f"  {nm:<6}: legacy={g['legacy_lbl']:<11} | R_ref=EUR {g['r_ref']:9,.2f}/yr ({g['r_ref']/BASE_MW_E:,.0f}/MW-yr) | "
              f"fixed tax/levy=EUR {g['tax_mwh']:.2f}/MWh | Gas={g['gas_th']:.2f}/MWh_th | mef={g['mef_lbl']}")
    print(f"  VEA SHA-256: tsv={tsv_sha}, master={mast_sha} | Base gas CO2 = {8760*GAS_EF_TH/1000:.1f} t/yr")

    # Architectures for Tariff Matrix
    techs = [
        dict(label="All-el HP 0.8/8",  kind="hp_c25", cap_e=0.8, tes=8.0, gas=False),
        dict(label="Hyb HP90a 0.8/8",  kind="hp90a",  cap_e=0.8, tes=8.0, gas=True),
        dict(label="Hyb E-b 2.0/8",    kind="eb",     cap_e=2.0, tes=8.0, gas=True),
    ]
    designs_list = [
        ("legacy",      "Legacy"),
        ("alpha_0.00",  "top200 (a=0)"),
        ("alpha_0.25",  "Fix25+t200"),
        ("alpha_0.50",  "Fix50+t200"),
        ("alpha_0.75",  "Fix75+t200"),
        ("alpha_1.00",  "Fix100 (flat)"),
        ("vol_neg_ex",  "Vol_neg_ex"),
        ("vol_nl20_ex", "Vol_nl20_ex"),
        ("ncp_mo",      "NCP_monthly"),
    ]

    max_err = 0.0
    max_sim = 0.0
    max_cal = 0.0

    # [1] Full 5-EUR flat 1.0 MW_th matrix
    print("\n" + "=" * 116)
    print("[1] FLAT 1.0 MW_th: NETWORK REVENUE RECOVERY (Rev_net, % of R_ref, shortfall), BILL, sc_pk & dPhys%")
    print("=" * 116)
    gas_co2_flat = 8760.0 * GAS_EF_TH / 1000.0
    for nm, g in grids.items():
        print(f"\n  === {nm} (R_ref = EUR {g['r_ref']:,.0f}/yr, legacy = {g['legacy_lbl']}, mef = {g['mef_lbl']}) ===")
        for tech in techs:
            # All-electric reference = 0.40 MW_e flat under same tariff? Report vs flat no-TES (0.8/0) for dPhys
            ref0 = solve_case(flat, g, make_design(g, "spot_only"),
                              dict(kind=tech["kind"], cap_e=tech["cap_e"], tes=0.0, gas=tech["gas"]), cat)
            b_co2 = gas_co2_flat if tech["gas"] else ref0["co2_phy"]
            print(f"  -- {tech['label']} (dPhys vs {'gas base' if tech['gas'] else 'same-HP no-TES spot'}) --")
            print(f"    {'Tariff':<14} {'TotBill':>9} {'NetFee':>9} {'%Rref':>6} {'GapEUR':>9} {'Gas%':>6} {'scPk':>5} {'mxMW':>5} {'dAvg%':>7} {'dPhy%':>7}")
            for dk, dlbl in designs_list:
                des = make_design(g, dk, cap_e=tech["cap_e"], basis_b=False)
                max_cal = max(max_cal, des["cal_err"])
                o = solve_case(flat, g, des, tech, cat)
                max_err = max(max_err, o["err"]); max_sim = max(max_sim, o["max_sim"])
                b_avg = gas_co2_flat if tech["gas"] else ref0["co2_avg"]
                print(f"    {dlbl:<14} {o['tot_bill']:9,.0f} {o['net_fee']:9,.0f} {o['rev_pct']:5.1f}% {o['rev_gap']:+9,.0f} "
                      f"{o['gsh']:5.1f}% {o['sc_pk_mw']:5.2f} {o['max_mw']:5.2f} "
                      f"{100*(o['co2_avg']-b_avg)/b_avg:+6.1f}% {100*(o['co2_phy']-b_co2)/b_co2:+6.1f}%")

    # [2] Basis B check (per-kW_e connected capacity fixed fee) on E-boiler 2.0/8 vs HP90a 0.8/8
    print("\n" + "=" * 116)
    print("[2] BASIS-B CHECK: FIXED FEE SCALED PER kW_e CONNECTED (alpha=0.50: E-b 2.0 MW pays 2.5x HP 0.8 MW!)")
    print("=" * 116)
    for nm, g in grids.items():
        g_bill = 8760.0 * g["gas_th"]
        row = []
        for tech in techs[1:]:
            da = make_design(g, "alpha_0.50", cap_e=tech["cap_e"], basis_b=False)
            db = make_design(g, "alpha_0.50", cap_e=tech["cap_e"], basis_b=True)
            oa = solve_case(flat, g, da, tech, cat)
            ob = solve_case(flat, g, db, tech, cat)
            row.append(f"{tech['label']}: A={oa['net_fee']:,.0f}({oa['rev_pct']:.0f}%, LCOH={oa['lcoh']:.1f}) "
                       f"vs B={ob['net_fee']:,.0f}({ob['rev_pct']:.0f}%, LCOH={ob['lcoh']:.1f}, Gas={ob['gsh']:.0f}%)")
        print(f"  {nm:<6} (Gas={g_bill/8760:.1f}): " + " | ".join(row))

    # [3] Real metered VEA loads (VEA_62 1-shift & VEA_33 2-shift) — FR & DE-LU
    print("\n" + "=" * 116)
    print("[3] REAL METERED VEA LOADS (VEA_62 1-shift & VEA_33 2-shift) — FR & DE-LU (Hyb E-b 2.0/8 & Hyb HP90a 0.8/8)")
    print("=" * 116)
    for nm in ("FR", "DE-LU"):
        g = grids[nm]
        for plbl in ("VEA_62 1-shift day", "VEA_33 2-shift wd"):
            dem = vea_profs[plbl]
            for tech in (techs[1], techs[2]):
                print(f"\n  {nm} | {plbl} | {tech['label']} (R_ref={g['r_ref']:,.0f}):")
                for dk, dlbl in [("legacy", "Legacy"), ("alpha_0.00", "top200 (a=0)"),
                                 ("alpha_0.50", "Fix50+t200"), ("alpha_0.75", "Fix75+t200"),
                                 ("vol_neg_ex", "Vol_neg_ex"), ("vol_nl20_ex", "Vol_nl20_ex"), ("ncp_mo", "NCP_monthly")]:
                    o = solve_case(dem, g, make_design(g, dk, tech["cap_e"]), tech, cat)
                    max_err = max(max_err, o["err"]); max_sim = max(max_sim, o["max_sim"])
                    print(f"    {dlbl:<14}: Bill={o['tot_bill']:9,.0f} Net={o['net_fee']:8,.0f} ({o['rev_pct']:5.1f}%) "
                          f"Gas={o['gsh']:5.1f}% scPk={o['sc_pk_mw']:4.2f} dPhys={100*(o['co2_phy']-gas_co2_flat)/gas_co2_flat:+6.1f}%")

    # [4] Grid-connection / substation reinforcement CAPEX break-even (EUR/kW_e incremental above 0.8 MW_e, 25 yr, 7% WACC)
    print("\n" + "=" * 116)
    print("[4] GRID-CONNECTION REINFORCEMENT CAPEX BREAK-EVEN (EUR/kW_e above 0.8 MW_e, 25 yr, 7% WACC; P5 TES EUR 50/kWh)")
    print("=" * 116)
    crf_c = ebs.crf(WACC, CONN_LIFE)
    print(f"  CRF(7%, 25 yr) = {crf_c:.6f} => EUR 100/kW_e = EUR {100_000*crf_c:,.0f}/MW-yr = EUR {100_000*crf_c/8760:.2f}/MWh_th per MW_e")
    eb2 = dict(label="E-b 2.0/8",  kind="eb",     cap_e=2.0, tes=8.0,  gas=True)
    eb4 = dict(label="E-b 4.0/24", kind="eb",     cap_e=4.0, tes=24.0, gas=True)
    hp_a = dict(label="HP120a",    kind="hp120a", cap_e=0.8, tes=8.0,  gas=True)
    hp_w = dict(label="HP120w",    kind="hp120w", cap_e=0.8, tes=8.0,  gas=True)

    for nm in ("FR", "DE-LU", "ES", "NL"):
        g = grids[nm]
        for tk, tlbl in (("spot_only", "spot"), ("alpha_0.50", "Fix50+t200")):
            des = make_design(g, tk)
            o_e2 = solve_case(flat, g, des, eb2, cat)
            o_e4 = solve_case(flat, g, des, eb4, cat)
            o_ha = solve_case(flat, g, des, hp_a, cat)
            o_hw = solve_case(flat, g, des, hp_w, cat)
            be_2_a = (o_ha["lcoh"] - o_e2["lcoh"]) * 8760.0 / (1200.0 * crf_c)
            be_2_w = (o_hw["lcoh"] - o_e2["lcoh"]) * 8760.0 / (1200.0 * crf_c)
            be_4_a = (o_ha["lcoh"] - o_e4["lcoh"]) * 8760.0 / (3200.0 * crf_c)
            be_4_w = (o_hw["lcoh"] - o_e4["lcoh"]) * 8760.0 / (3200.0 * crf_c)
            print(f"\n  {nm:<5} ({tlbl:<10}): HP120a={o_ha['lcoh']:.2f}, HP120w={o_hw['lcoh']:.2f} | "
                  f"E-b 2.0/8 (dMW=+1.2): " + ", ".join(f"@{int(c)}={o_e2['lcoh'] + c*1200*crf_c/8760:.2f}" for c in CONN_TIERS)
                  + f" | BE vs a={be_2_a:+,.0f}, vs w={be_2_w:+,.0f} EUR/kW_e")
            print(f"                    E-b 4.0/24 (dMW=+3.2): " + ", ".join(f"@{int(c)}={o_e4['lcoh'] + c*3200*crf_c/8760:.2f}" for c in CONN_TIERS)
                  + f" | BE vs a={be_4_a:+,.0f}, vs w={be_4_w:+,.0f} EUR/kW_e")

    # VEA_62 1-shift grid-connection check on FR (HP120a needs 1.6 MW_e => dMW=+0.4 MW_e only!)
    g_fr = grids["FR"]
    dem62 = vea_profs["VEA_62 1-shift day"]
    des_f50 = make_design(g_fr, "alpha_0.50")
    oe2_62 = solve_case(dem62, g_fr, des_f50, dict(label="E-b 2.0/24", kind="eb", cap_e=2.0, tes=24.0, gas=True), cat)
    oha_62 = solve_case(dem62, g_fr, des_f50, dict(label="HP120a 1.6/8", kind="hp120a", cap_e=1.6, tes=8.0, gas=True), cat)
    ohw_62 = solve_case(dem62, g_fr, des_f50, dict(label="HP120w 0.8/8", kind="hp120w", cap_e=0.8, tes=8.0, gas=True), cat)
    print(f"\n  FR VEA_62 1-shift (Fix50+t200): E-b 2.0/24={oe2_62['lcoh']:.2f} vs HP120a 1.6/8={oha_62['lcoh']:.2f} "
          f"(dMW=+0.4 -> BE={(oha_62['lcoh']-oe2_62['lcoh'])*8760/(400*crf_c):+,.0f} EUR/kW_e) | "
          f"vs HP120w 0.8/8={ohw_62['lcoh']:.2f} (dMW=+1.2 -> BE={(ohw_62['lcoh']-oe2_62['lcoh'])*8760/(1200*crf_c):+,.0f} EUR/kW_e)")

    # [5] Exact HiGHS MILP exclusivity checks on vol_neg_ex (<=0 spot bins -> exact 0 net fee)
    print("\n" + "=" * 116)
    print("[5] EXACT HiGHS MILP EXCLUSIVITY CHECK (E-b 2.0/8 under vol_neg_ex, <=0 effective price bins)")
    print("=" * 116)
    for nm in ("FR", "DE-LU", "ES", "NL"):
        g = grids[nm]
        des = make_design(g, "vol_neg_ex")
        lp_eff = g["price"] + des["tax_mwh"] + des["vol_net"]
        lp_o = solve_case(flat, g, des, techs[2], cat)
        ml_o = ebs.solve_steam_milp_check(flat, ebs.EBOILER_ETA, 2.0, 8.0, lp_eff, g["gas_th"] * GAS_EFF, rte=0.95)
        print(f"  {nm:<6}: bins={ml_o['n_bin']:4d} | guardLP={lp_o['tot_bill']:10,.2f} (sim={lp_o['max_sim']:.1e}) | "
              f"MILP={ml_o['cost']:10,.2f} (sim={ml_o['max_sim']:.1e}, neg_dis={ml_o['neg_dis']:.1f}, gap={ml_o['gap']:.1e}) | "
              f"diff={lp_o['tot_bill']-ml_o['cost']:+.2f} EUR")
    print(f"  Global verification: max_cal_err = EUR {max_cal:.6f}/yr, max|rebill-LP| = EUR {max_err:.6f}/yr, max_sim = {max_sim:.2e}")
    print("\nDONE TARIFF REVENUE NEUTRAL AUDIT")


if __name__ == "__main__":
    main()
