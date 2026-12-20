"""Medium-high industrial steam (120-250 C): Mechanical Vapor Recompression (MVR) vs E-boiler vs Cascade.

Extends P5's temperature ladder (<100 C HTHP, 100-180 C E-boiler) into 120-250 C process steam
(paper/pulp drying, chemicals/distillation, food evaporation/spray-drying, pharma sterilization)
across 8 verified cached 2025 grids in 5 strictly native currencies (EUR, GBP, AUD ex-GST, USD,
JPY ex-10% tax; ZERO FX pooling, ZERO new downloads, ZERO PJM Data Miner data):

  EUR (3): FR, DE-LU, ES
  GBP (1): GB (Elexon MID + NESO mix + Birmingham ERA5, GBP 40/MWh levies)
  AUD (2): AU SA1, AU VIC1 (AEMO MMSDM 2025, AUD 14.50/MWh env fee)
  USD (1): ERCOT HB_WEST (RTMLZHBSPP_2025 + EIA-930 ERCO from /tmp/rgw_heat/my_global/)
  JPY (1): JP Kyushu (FY2025 JEPX + Kyuden direct + Fukuoka ERA5, RE_LEVY_FY25)

Thermodynamic model (IAPWS-95 Wagner-Pruss p_sat + Watson h_fg anchored at 100 C = 2256.4 kJ/kg,
conservative 1.1-2.7% below NIST above 120 C; multi-stage compression with inter-stage saturated
spray desuperheating, eta_is = 0.72 [sens 0.65/0.80], eta_em = 0.95, dT_pinch = 3 K):
  - MVR_120 (100->120 C, 1-stage, COP=10.41)
  - MVR_150 (100->150 C, 2-stage, COP=4.72)
  - MVR_180 (100->180 C, 2-stage, COP=3.10)
  - MVR_220 (150->220 C, 2-stage, COP=3.65)
  - MVR_250 (150->250 C, 3-stage, COP=2.57)
  - Casc_Air_180: Air->100 C HP (eta_L=0.42) feeding 100->180 C MVR via exact First-Law formula
    COP_casc = 1 / (1/COP_mvr + (1 - 1/COP_mvr)/COP_air100)

Sizing: uniform 2.0 MW_th rated output for all MVR stages (cap_e = 2.0 / COP_mvr) + 8 MWh_th TES
(95% RTE, 0.1%/h loss), matching E-b 2.0/8 (~1.98 MW_th). Closed-form break-even waste-vapor
fraction f_vap* vs E-boiler (0.99) makeup computed analytically per grid. CAPEX scaled strictly
natively via P5 DEA ratios (0.5x / 1x / 2x sensitivity on MVR_150 & MVR_180).

Epistemic status: AI-check modeled LP/MILP simulations on synthetic flat 1.0 MW_th loads using
literature benchmark CAPEX and public 2025 caches; no site bills, vendor quotes, steam-loop audits,
human expert review, adoption forecasts, or realized emissions reductions.

Run from repository root:
  python3 -u projects/industrial-heat/marginal/mvr_high_temp.py
"""

from __future__ import annotations

import math
import sys
from argparse import Namespace
from datetime import datetime, timedelta, timezone
from math import fsum
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import au_dispatch as aud  # noqa: E402
import eboiler_steam as ebs  # noqa: E402
import ercot_dispatch as erd  # noqa: E402
import fr_dispatch as frd  # noqa: E402
import gb_ie_at_dispatch as gia  # noqa: E402
import global_eboiler_revneut as gbr  # noqa: E402
import jp_dispatch as jpd  # noqa: E402
import us_spp_nyiso as usn  # noqa: E402

BASE_MW_E = 0.40
TES_MWH = 8.0
ETA_C = ETA_D = float(np.sqrt(0.95))
TES_RET = 0.999
GAS_EFF_LHV = 0.90
EBOILER_ETA = 0.99
WACC = 0.07
CRF_7_15 = WACC * (1.0 + WACC) ** 15 / ((1.0 + WACC) ** 15 - 1.0)
MVR_FOM_FRAC = 0.025
DEA_HP_EUR = 1_044_562.2

# IAPWS-95 Wagner-Pruss water saturation pressure (bar)
_TC, _PC = 647.096, 22.064e6
_WA = (-7.85951783, 1.84408259, -11.7866497, 22.6807411, -15.9618719, 1.80122502)

# Literature-anchored illustrative MVR CAPEX (EUR/MW_th rated steam output; 0.5x/1x/2x swept!)
MVR_EUR_MW_TH = {1: 350_000.0, 2: 500_000.0, 3: 700_000.0}
NATIVE_HP_REF = {
    "EUR": DEA_HP_EUR,
    "GBP": DEA_HP_EUR * gia.ECB_2025_EUR_GBP,  # ECB 2025 annual avg (matching gb_ie_at_dispatch.py)
    "AUD": 1_700_000.0,
    "USD": 1_120_000.0,
    "JPY": 168_000_000.0,
}
NATIVE_TES_MW = {
    "EUR": 50_000.0,
    "GBP": 50_000.0 * gia.ECB_2025_EUR_GBP,
    "AUD": 75_000.0,
    "USD": 50_000.0,
    "JPY": 7_500_000.0,
}


def p_sat_bar(t_c: float) -> float:
    T = t_c + 273.15
    tau = 1.0 - T / _TC
    ln_p = (_TC / T) * (
        _WA[0] * tau + _WA[1] * tau**1.5 + _WA[2] * tau**3
        + _WA[3] * tau**3.5 + _WA[4] * tau**4 + _WA[5] * tau**7.5
    )
    return (_PC * math.exp(ln_p)) / 1e5


def t_sat_c(p_bar: float) -> float:
    lo, hi = 20.0, 350.0
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        if p_sat_bar(mid) < p_bar:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def h_fg_kj(t_c: float) -> float:
    T = t_c + 273.15
    return 2256.4 * ((_TC - T) / (_TC - 373.15)) ** 0.38


def cop_mvr(
    t_evap_c: float, t_cond_c: float, n_stage: int,
    eta_is: float = 0.72, eta_em: float = 0.95, dT_pinch: float = 3.0,
    cp_v: float = 2.08, gamma: float = 1.31,
) -> dict:
    """Multi-stage steam MVR with inter-stage saturated spray desuperheating."""
    t2 = t_cond_c + dT_pinch
    p1, p2 = p_sat_bar(t_evap_c), p_sat_bar(t2)
    pr_tot = p2 / p1
    pr_s = pr_tot ** (1.0 / n_stage)
    m = 1.0
    w_tot = 0.0
    p_cur = p1
    q_sh = 0.0
    for s in range(n_stage):
        t_in = t_sat_c(p_cur)
        p_nxt = p_cur * pr_s
        t_out_sat = t_sat_c(p_nxt)
        dh_is = cp_v * (t_in + 273.15) * (pr_s ** ((gamma - 1.0) / gamma) - 1.0)
        dh_act = dh_is / eta_is
        w_tot += m * dh_act / eta_em
        t_dis = t_in + dh_act / cp_v
        q_sh = max(0.0, m * cp_v * (t_dis - t_out_sat))
        if s < n_stage - 1:
            m += q_sh / h_fg_kj(t_out_sat)
        p_cur = p_nxt
    q_del = m * h_fg_kj(t2) + q_sh
    cop = q_del / w_tot
    cop_car = (t2 + 273.15) / (t2 - t_evap_c)
    return dict(p1=p1, p2=p2, pr=pr_tot, cop=cop, eta_c=cop / cop_car, m_out=m)


def make_pwl90_adder(nl: np.ndarray, r_var: float) -> np.ndarray:
    q90 = float(np.quantile(nl, 0.90))
    ramp = np.maximum(0.0, nl - q90)
    k = r_var / (BASE_MW_E * float(ramp.sum()))
    add = k * ramp
    assert abs(float(fsum(add * BASE_MW_E)) - r_var) < (0.5 if r_var > 1e5 else 1e-3)
    return add


def solve_hybrid_lp(
    cop: np.ndarray | float, cap_e: float, tes_mwh: float,
    lin_price: np.ndarray, gas_f: float, floor_val: float = 0.0,
    dem_terms: list[tuple[np.ndarray, float]] | None = None,
    price_scale: float = 1.0,
) -> dict:
    """Exact certified HiGHS hybrid LP with causality bound c_t <= cop_t * e_t."""
    T = len(lin_price)
    cop_a = np.full(T, float(cop), float) if np.ndim(cop) == 0 else np.asarray(cop, float)
    d_terms = dem_terms or []
    nd = lin_price <= floor_val
    off_e, off_g, off_c, off_d, off_s = 0, T, 2 * T, 3 * T, 4 * T
    n_base = 5 * T
    nv = n_base + len(d_terms)
    lb = np.zeros(nv)
    ub = np.full(nv, np.inf)
    ub[off_e:off_g] = cap_e
    ub[off_g:off_c] = 1.0 / GAS_EFF_LHV
    ub[off_c:off_d] = (cap_e * cop_a).max()
    ub[off_d:off_s] = 1.0
    ub[off_d + np.where(nd)[0]] = 0.0
    ub[off_s:n_base] = tes_mwh
    if d_terms:
        ub[n_base:] = cap_e + 1.0

    cv = np.zeros(nv)
    cv[off_e:off_g] = lin_price * price_scale
    cv[off_g:off_c] = gas_f * price_scale
    for k, (_, rt) in enumerate(d_terms):
        cv[n_base + k] = rt * price_scale

    ti = np.arange(T)
    rr = [ti, ti, ti, ti, T + ti, T + ti, T + ti, T + ti]
    cc = [off_e + ti, off_g + ti, off_c + ti, off_d + ti,
          off_s + ti, off_s + np.roll(ti, 1), off_c + ti, off_d + ti]
    vv = [cop_a, np.full(T, GAS_EFF_LHV), np.full(T, -1.0), np.ones(T),
          np.ones(T), np.full(T, -TES_RET), np.full(T, -ETA_C), np.full(T, 1.0 / ETA_D)]
    A_eq = coo_matrix((np.concatenate(vv), (np.concatenate(rr), np.concatenate(cc))), shape=(2 * T, nv)).tocsc()
    b_eq = np.concatenate([np.ones(T), np.zeros(T)])

    ur = [ti, ti]
    uc = [off_c + ti, off_e + ti]
    uv = [np.ones(T), -cop_a]
    ubl = [np.zeros(T)]
    r0 = T
    for k, (msk, _) in enumerate(d_terms):
        idxs = np.where(msk)[0]
        mm = len(idxs)
        if mm > 0:
            ur.extend([r0 + np.arange(mm), r0 + np.arange(mm)])
            uc.extend([off_e + idxs, np.full(mm, n_base + k)])
            uv.extend([np.ones(mm), np.full(mm, -1.0)])
            ubl.append(np.zeros(mm))
            r0 += mm
    A_ub = coo_matrix((np.concatenate(uv), (np.concatenate(ur), np.concatenate(uc))), shape=(r0, nv)).tocsc()
    res = linprog(cv, A_ub=A_ub, b_ub=np.concatenate(ubl), A_eq=A_eq, b_eq=b_eq,
                  bounds=np.c_[lb, ub], method="highs")
    if not res.success:
        raise RuntimeError(res.message)
    x = res.x
    e, g, c, d, s = x[off_e:off_g], x[off_g:off_c], x[off_c:off_d], x[off_d:off_s], x[off_s:n_base]
    opt_c = float(res.fun) / price_scale
    reb = fsum(lin_price * e) + fsum(gas_f * g)
    for msk, rt in d_terms:
        if np.any(msk):
            reb += float(e[msk].max()) * rt
    err = abs(reb - opt_c)
    sim = float(np.max(np.minimum(c, d)))
    hb = float(np.max(np.abs(cop_a * e + GAS_EFF_LHV * g - c + d - 1.0)))
    sb = float(np.max(np.abs(s - TES_RET * np.roll(s, 1) - ETA_C * c + d / ETA_D)))
    assert err < 1.0 and sim < 1e-5 and hb < 1e-5 and sb < 1e-5, f"err={err} sim={sim} hb={hb} sb={sb}"
    return dict(cost=opt_c, e=e, g=g, elec_mwh=float(e.sum()), gas_th_mwh=float(g.sum() * GAS_EFF_LHV),
                err=err, max_sim=sim, hb=hb, sb=sb)


def load_8_grids() -> dict[str, dict]:
    out = {}
    # 1. EUR: FR, DE-LU, ES (via eboiler_steam.build_eur_grids)
    args_eur = Namespace(
        fr="/tmp/rgw_heat/fr", de="/tmp/rgw_de_heat",
        es="workspace/agy/industrial-heat/es",
        nlit="/tmp/rgw_heat/nl_it",
    )
    eg = ebs.build_eur_grids(args_eur)
    for nm, r_ref, tax in (
        ("FR", 58_122.0, float(frd.ACCISE_EI)),
        ("DE-LU", 40_000.0, 13.03),
        ("ES", 44_916.0, 0.0),
    ):
        g = eg[nm]
        nl = np.where(np.isfinite(g["nl_sc"]), g["nl_sc"], np.nanmedian(g["nl_sc"]))
        out[nm] = dict(
            cur="EUR", price=g["price"], temp=g["temp"], nl=nl, tax=tax,
            gas_th=float(g["gas_th"]), gas_ef=224.0, floor_val=0.0, price_scale=1.0,
            avg_ci=g["avg_ci"], mef_phys=g["mef_phys"], phys_lbl=g["mef_lbl"], r_ref=r_ref,
        )

    # 2. GB (GBP ex-VAT, via gb_ie_at_dispatch.load_gb; 17,520 half-hours -> 8,760 hourly)
    gb = gia.load_gb(2025)
    gb_p = gb["price"].reshape(-1, 2).mean(axis=1).astype(float)
    gb_t = gb["temp"].reshape(-1, 2).mean(axis=1).astype(float)
    gb_nl = gb["nl"].reshape(-1, 2).mean(axis=1).astype(float)
    gb_nl = np.where(np.isfinite(gb_nl), gb_nl, np.nanmedian(gb_nl))
    gb_duos = gb["duos"].reshape(-1, 2).mean(axis=1).astype(float)
    gb_rref = float(fsum(gb_duos * BASE_MW_E))
    out["GB"] = dict(
        cur="GBP", price=gb_p, temp=gb_t, nl=gb_nl, tax=float(gia.GB_LEV40_MWH),
        gas_th=float(gia.GB_GAS_BASE_HI / GAS_EFF_LHV), gas_ef=200.0, floor_val=0.0, price_scale=1.0,
        avg_ci=gb["ci"].reshape(-1, 2).mean(axis=1).astype(float),
        mef_phys=gb["emp_mef"].reshape(-1, 2).mean(axis=1).astype(float),
        phys_lbl="EmpMEF", r_ref=gb_rref,
    )

    # 3. AU SA1 & AU VIC1 (AUD ex-GST, nem_cache.npz)
    au_dir = Path("workspace/agy/industrial-heat/au")
    z = np.load(au_dir / "nem_cache.npz")
    regs = [str(x) for x in z["regs"]]
    cats = [str(x) for x in z["cats"]]
    ci_au = {c: i for i, c in enumerate(cats)}
    t0_aest = datetime(2025, 1, 1, 0, 0, tzinfo=aud.AEST)
    dts_utc_au = [(t0_aest + timedelta(hours=h)).astimezone(timezone.utc) for h in range(8760)]
    dt_a = [datetime(2025, 1, 1) + timedelta(hours=h) for h in range(8760)]
    pk_sa = np.array([d.weekday() < 5 and 7 <= d.hour < 21 for d in dt_a])
    rref_au = {
        "SA1": float(fsum(np.where(pk_sa, aud.SAPN_PEAK_ENE, aud.SAPN_OFFP_ENE) * BASE_MW_E) + (aud.SAPN_PEAK_DEM_MW + aud.SAPN_ANYTIME_DEM_MW) * BASE_MW_E),
        "VIC1": float((aud.CITI_ROLL_DEM_MW_YR + 4.0 * aud.CITI_SUM_INC_MW_MO) * BASE_MW_E),
    }
    for reg, city in (("SA1", "adelaide"), ("VIC1", "melbourne")):
        ri = regs.index(reg)
        rrp_h = z["y25_rrp"][ri].astype(float).reshape(-1, 12).mean(axis=1)
        dem_h = z["y25_dem"][ri].astype(float).reshape(-1, 12).mean(axis=1)
        ni_h = z["y25_net_int"][ri].astype(float).reshape(-1, 12).mean(axis=1)
        curt_h = np.maximum(0.0, (z["y25_ss_sol_u"][ri] - z["y25_ss_sol_c"][ri]) + (z["y25_ss_wnd_u"][ri] - z["y25_ss_wnd_c"][ri])).astype(float).reshape(-1, 12).mean(axis=1)
        fh = z["y25_fuel_h"][ri].astype(float)
        mefs_au, _, _ = aud.build_region_mefs(reg, rrp_h, dem_h, ni_h, curt_h, fh, cats)
        nl_au = dem_h - fh[ci_au["wind"]] - fh[ci_au["solar"]]
        t_au, _ = aud.load_era5(str(au_dir), city, dts_utc_au)
        out[f"AU {reg}"] = dict(
            cur="AUD", price=rrp_h, temp=t_au, nl=nl_au, tax=float(aud.ENV_FEE_MWH),
            gas_th=float(aud.GAS_PRICE_HHV / aud.GAS_EFF_HHV), gas_ef=float(aud.GAS_EF_TH),
            floor_val=0.0, price_scale=1.0, avg_ci=mefs_au["AvgCI"], mef_phys=mefs_au["Curt1000"],
            phys_lbl="Curt1000", r_ref=rref_au[reg],
        )

    # 4. ERCOT HB_WEST (USD, from /tmp/rgw_heat/my_global/ cache + Midland ERA5 proxy constant/winter-mild note)
    ct = ZoneInfo("America/Chicago")
    rt15 = erd.load_rtm_15min(Path("/tmp/rgw_heat/my_global/ercot/RTMLZHBSPP_2025.csv"), 2025)
    ew_p = rt15["HB_WEST"].reshape(-1, 4).mean(axis=1).astype(float)
    z_eia = np.load("/tmp/rgw_heat/my_global/eia930_2022_2025.npz", allow_pickle=True)
    bi = list(z_eia["bas"]).index("ERCO")
    t0_eia = datetime(2022, 1, 1, 0, 0, tzinfo=timezone.utc)
    t_s = datetime(2025, 1, 1, 0, 0, tzinfo=ct).astimezone(timezone.utc)
    idx = np.array([int(((t_s + timedelta(hours=h)) - t0_eia).total_seconds() // 3600) for h in range(8760)], int)
    er_dem = np.interp(np.arange(8760), np.where(np.isfinite(z_eia["dem"][bi, idx]))[0], z_eia["dem"][bi, idx][np.isfinite(z_eia["dem"][bi, idx])])
    er_wnd = np.nan_to_num(z_eia["wnd"][bi, idx], nan=0.0)
    er_sun = np.nan_to_num(z_eia["sun"][bi, idx], nan=0.0)
    er_nl = er_dem - er_wnd - er_sun
    tx_gas_th = float(np.mean([4.10, 3.66, 3.57, 3.42, 3.11, 3.17, 3.22, 3.03, 2.99, 2.95, 3.46, 4.30])) / usn.MWH_HHV_PER_MCF / usn.ETA_HHV
    er_rref = (12.0 * erd.ONCOR_TRANS_4CP + 12.0 * erd.ONCOR_TRANS_DIST) * BASE_MW_E
    # Use constant 18.0 C ambient proxy for Midland TX (disclosed; affects only Casc_Air_180 bottoming HP slightly)
    out["ERCOT HB_WEST"] = dict(
        cur="USD", price=ew_p, temp=np.full(8760, 18.0), nl=er_nl, tax=0.0,
        gas_th=tx_gas_th, gas_ef=223.5, floor_val=0.0, price_scale=1.0,
        avg_ci=np.full(8760, 286.7), mef_phys=np.where(ew_p <= 0.0, 0.0, 500.0),
        phys_lbl="CurtProxy", r_ref=er_rref,
    )

    # 5. JP Kyushu (JPY ex-10% tax, FY2025)
    jp_dir = Path("/tmp/rgw_heat/jp")
    jepx, _ = jpd.load_jepx_all(jp_dir)
    ky_tso, _ = jpd.load_direct_tso(jp_dir / "raw/kyushu", interval_end=True, flip_interc=True)
    _, ah = jpd.build_window(ky_tso, jepx, "Kyushu", datetime(2025, 4, 1))
    mh = jpd.fit_empirical_mefs(ah)
    t_ky, _ = gbr.load_temp_json(jp_dir / "era5_fukuoka_2024_2026.json", gbr.JST, start_dt=datetime(2025, 4, 1, 0, 0, tzinfo=gbr.JST), n_hours=8760)
    bm = jpd.KYUDEN_TD_HV_BASIC_85 * jpd.PF_100_MULT
    out["JP Kyushu"] = dict(
        cur="JPY", price=ah["price"], temp=t_ky, nl=ah["nl_flex"], tax=float(jpd.RE_LEVY_FY25),
        gas_th=float(jpd.GAS_MWH_TH_BASE), gas_ef=float(jpd.GAS_EF_MWH_TH_MOEJ), floor_val=10.01, price_scale=1e-3,
        avg_ci=ah["avgci"], mef_phys=mh["curt1000"], phys_lbl="Curt1000",
        r_ref=(12.0 * bm + 8760.0 * jpd.KYUDEN_TD_HV_VOL) * BASE_MW_E,
    )
    return out


def main() -> None:
    print("=" * 120)
    print("MEDIUM-HIGH INDUSTRIAL STEAM (120-250 C): MVR vs E-BOILER vs AIR+MVR CASCADE (8 GRIDS, 5 NATIVE CURRENCIES)")
    print("=" * 120)

    # [1] Thermodynamic table + eta_is sensitivity
    print("\n[1] Multi-stage steam MVR thermodynamic COP (IAPWS-95 Wagner-Pruss p_sat, Watson h_fg, dT_pinch=3 K, eta_em=0.95)")
    mvr_specs = [
        ("MVR_120", 100.0, 120.0, 1),
        ("MVR_150", 100.0, 150.0, 2),
        ("MVR_180", 100.0, 180.0, 2),
        ("MVR_220", 150.0, 220.0, 2),
        ("MVR_250", 150.0, 250.0, 3),
    ]
    mvr_info = {}
    for nm, te, tc, ns in mvr_specs:
        r72 = cop_mvr(te, tc, ns, eta_is=0.72)
        r65 = cop_mvr(te, tc, ns, eta_is=0.65)
        r80 = cop_mvr(te, tc, ns, eta_is=0.80)
        mvr_info[nm] = (te, tc, ns, r72)
        print(f"  {nm:<8} {te:3.0f}->{tc:3.0f} C ({ns}s) | p={r72['p1']:4.2f}->{r72['p2']:5.2f} bar (PR={r72['pr']:5.2f}) | "
              f"COP={r72['cop']:5.2f} [eta_is 0.65:{r65['cop']:4.2f} .. 0.80:{r80['cop']:4.2f}] | eta_C={r72['eta_c']:.3f}")

    dea = ebs.load_dea_catalog("/tmp/rgw_heat/real_load")
    grids = load_8_grids()

    # [2] Closed-form COP_be and break-even waste-vapor share f_vap* (vs E-b 0.99 makeup)
    print("\n[2] Closed-form break-even COP_be & minimum waste-vapor fraction f_vap* (MVR + E-b 0.99 makeup vs Gas)")
    print(f"  {'Grid':<14} {'Cur':<4} {'AvgCI':>5s} {'PhysM':>5s} {'COPbe_A':>7s} {'COPbe_P':>7s} | {'MVR120 f*':>9s} {'MVR150 f*':>9s} {'MVR180 f*':>9s} {'MVR220 f*':>9s} {'MVR250 f*':>9s}")
    for gnm, g in grids.items():
        ac = float(g["avg_ci"].mean())
        pc = float(g["mef_phys"].mean())
        cba, cbp = ac / g["gas_ef"], pc / g["gas_ef"]
        fs = []
        for nm, *_ in mvr_specs:
            cm = mvr_info[nm][3]["cop"]
            if cbp <= EBOILER_ETA:
                fs.append("0% (now)")
            elif cbp >= cm:
                fs.append(">100%")
            else:
                fv = 100.0 * (1.0 / EBOILER_ETA - 1.0 / cbp) / (1.0 / EBOILER_ETA - 1.0 / cm)
                fs.append(f"{fv:5.1f}%")
        print(f"  {gnm:<14} {g['cur']:<4} {ac:5.1f} {pc:5.1f} {cba:7.2f} {cbp:7.2f} | " + " ".join(f"{s:>9s}" for s in fs))

    # [3] Full 8,760-h HiGHS LP dispatch under Basis A Fix50 + pwl_90 (native currencies, ZERO FX pooling)
    print("\n[3] 8,760-h dispatch: Basis A Fix50 + pwl_90 (1.0 MW_th flat, 8 MWh_th TES 95% RTE; native currency/MWh_th)")
    max_err, max_sim = 0.0, 0.0
    mvr_180_rows = []
    sens_rows = []

    for gnm, g in grids.items():
        cur = g["cur"]
        k_cur = NATIVE_HP_REF[cur] / DEA_HP_EUR
        if cur in ("EUR", "GBP"):
            fx = 1.0 if cur == "EUR" else gia.ECB_2025_EUR_GBP
            ncat = dict(
                eboiler=dict(inv_25=dea["eboiler"]["inv_25"] * fx, life=dea["eboiler"]["life"],
                             fom=dea["eboiler"]["fom_raw_19"] * fx, vom=dea["eboiler"]["vom_other_19"] * fx),
                gas_boiler=dict(vom=dea["gas_boiler"]["vom_other_19"] * fx),
                hthp=dict(inv_25=DEA_HP_EUR * fx, life=25.0,
                          fom=dea["hthp_125"]["fom_raw_19"] * fx, vom=dea["hthp_125"]["vom_other_19"] * fx),
                tes=dict(inv_25=dea["tes_p5"]["inv_25"] * fx, life=dea["tes_p5"]["life"], fom_frac=dea["tes_p5"]["fom_frac"]),
            )
        else:
            ncat = gbr.native_cat(dea, cur, eb_mult=1.0)
        add = make_pwl90_adder(g["nl"], 0.50 * g["r_ref"])
        fix_yr = 0.50 * g["r_ref"]
        lp = g["price"] + g["tax"] + add
        gas_f = g["gas_th"] * GAS_EFF_LHV
        gas_lcoh = g["gas_th"] + ncat["gas_boiler"]["vom"]
        gas_co2 = g["gas_ef"] * 8760.0 / 1000.0
        cop_air100 = frd.lorenz_cop(g["temp"], t_sink_c=100.0, eta_l=0.42)
        c180 = mvr_info["MVR_180"][3]["cop"]
        cop_casc = 1.0 / (1.0 / c180 + (1.0 - 1.0 / c180) / cop_air100)

        print(f"\n  --- {gnm} ({cur}, R_ref={g['r_ref']:,.0f}/yr, Gas_LCOH={gas_lcoh:,.1f}, tax={g['tax']:.1f}, {g['phys_lbl']}={g['mef_phys'].mean():.1f}, CascAir180 COP_avg={cop_casc.mean():.2f}) ---")
        print(f"  {'Arch':<13} {'capE':>4s} {'COP':>5s} | {'LCOH':>9s} {'dGas':>9s} | {'Gas%':>5s} | {'dAvg%':>7s} {'dPhy%':>7s} | {'AbPhy/t':>10s}")

        # Build archs: E-b 2.0/8, MVR 120..250 (2.0 MW_th rated), Casc_Air_180
        tes_ann = TES_MWH * NATIVE_TES_MW[cur] * (CRF_7_15 + 0.01)  # 1% FOM matching P5 TES
        archs = [("E-b 2.0/8", EBOILER_ETA, 2.0, None, 0.0)]
        for nm, _, _, ns in mvr_specs:
            cm = mvr_info[nm][3]["cop"]
            cap_e = 2.0 / cm
            inv = 2.0 * MVR_EUR_MW_TH[ns] * k_cur
            ann_mvr = inv * (CRF_7_15 + MVR_FOM_FRAC) + tes_ann
            archs.append((nm, cm, cap_e, ann_mvr, ns))
        # Casc_Air_180: Air->100C HP sized for 2.0*(1 - 1/c180) MW_th + 2.0 MW_th 2-stage MVR + TES
        q_bot_rated = 2.0 * (1.0 - 1.0 / c180)
        inv_casc = q_bot_rated * NATIVE_HP_REF[cur] + 2.0 * MVR_EUR_MW_TH[2] * k_cur
        ann_casc = inv_casc * (CRF_7_15 + MVR_FOM_FRAC) + tes_ann
        archs.append(("Casc_Air_180", cop_casc, 2.0 / float(np.min(cop_casc)), ann_casc, 2))

        for anm, cop_v, cap_e, ann_fix, ns in archs:
            sol = solve_hybrid_lp(cop_v, cap_e, TES_MWH, lp, gas_f, floor_val=g["floor_val"], price_scale=g["price_scale"])
            max_err = max(max_err, sol["err"])
            max_sim = max(max_sim, sol["max_sim"])
            if anm == "E-b 2.0/8":
                _, ann_eb, fom_eb, vom_eb = gbr.arch_fixed(dict(kind="eb", cap_e=2.0, tes=TES_MWH), ncat, EBOILER_ETA)
                fixed_yr = ann_eb + fom_eb
                vom_el = sol["elec_mwh"] * EBOILER_ETA * vom_eb
            else:
                fixed_yr = ann_fix
                vom_el = 0.0
            vom = sol["gas_th_mwh"] * ncat["gas_boiler"]["vom"] + vom_el
            lcoh = (sol["cost"] + fix_yr + fixed_yr + vom) / 8760.0
            dlcoh = lcoh - gas_lcoh
            gsh = 100.0 * sol["gas_th_mwh"] / 8760.0
            c_avg = (fsum(g["avg_ci"] * sol["e"]) + g["gas_ef"] * sol["gas_th_mwh"]) / 1000.0
            c_phy = (fsum(g["mef_phys"] * sol["e"]) + g["gas_ef"] * sol["gas_th_mwh"]) / 1000.0
            da_p = 100.0 * (c_avg - gas_co2) / gas_co2
            dp_p = 100.0 * (c_phy - gas_co2) / gas_co2
            ab_s = f"{dlcoh * 8760.0 / (-(c_phy - gas_co2)):+9,.0f}" if (c_phy - gas_co2) < -1.0 else "      n/a"
            cm_disp = float(np.mean(cop_v))
            print(f"  {anm:<13} {cap_e:4.2f} {cm_disp:5.2f} | {lcoh:9,.1f} {dlcoh:+9,.1f} | {gsh:4.1f}% | {da_p:+6.1f}% {dp_p:+6.1f}% | {ab_s:>10s}")

            if anm == "MVR_180":
                mvr_180_rows.append((gnm, cur, dlcoh, dp_p, gsh))
            if anm in ("MVR_150", "MVR_180"):
                # 0.5x and 2.0x CAPEX sensitivity (fixed operational dispatch identical!)
                mvr_only_ann = 2.0 * MVR_EUR_MW_TH[ns] * k_cur * (CRF_7_15 + MVR_FOM_FRAC)
                l05 = lcoh - 0.5 * mvr_only_ann / 8760.0
                l20 = lcoh + 1.0 * mvr_only_ann / 8760.0
                sens_rows.append((gnm, cur, anm, l05 - gas_lcoh, dlcoh, l20 - gas_lcoh))

    print("\n[4] MVR_150 & MVR_180 CAPEX sensitivity (0.5x / 1.0x / 2.0x compressor CAPEX -> dLCOH vs Gas, native/MWh_th)")
    for gnm, cur, anm, d05, d10, d20 in sens_rows:
        print(f"  {gnm:<14} ({cur}) {anm:<8}: 0.5x={d05:+9,.1f} | 1.0x={d10:+9,.1f} | 2.0x={d20:+9,.1f}")

    # [5] Check legacy-like NCP_mo impact on high-COP MVR_150 vs E-b 2.0/8 (all-electric peak burden comparison)
    print("\n[5] Peak-demand sensitivity under monthly NCP_mo (alpha=0.50 fixed + 0.50 monthly peak): MVR_150 (0.42 MW_e) vs E-b 2.0/8")
    mo_std = np.array([(datetime(2025, 1, 1) + timedelta(hours=h)).month - 1 for h in range(8760)], int)
    for gnm in ("FR", "DE-LU", "AU VIC1", "ERCOT HB_WEST", "JP Kyushu"):
        g = grids[gnm]
        rm = 0.50 * g["r_ref"] / (12.0 * BASE_MW_E)
        dterms = [(mo_std == m, rm) for m in range(12)]
        lp_ncp = g["price"] + g["tax"]
        gas_f = g["gas_th"] * GAS_EFF_LHV
        c150 = mvr_info["MVR_150"][3]["cop"]
        eb_n = solve_hybrid_lp(EBOILER_ETA, 2.0, TES_MWH, lp_ncp, gas_f, floor_val=g["floor_val"], dem_terms=dterms, price_scale=g["price_scale"])
        mv_n = solve_hybrid_lp(c150, 2.0 / c150, TES_MWH, lp_ncp, gas_f, floor_val=g["floor_val"], dem_terms=dterms, price_scale=g["price_scale"])
        eb_g = 100.0 * eb_n["gas_th_mwh"] / 8760.0
        mv_g = 100.0 * mv_n["gas_th_mwh"] / 8760.0
        eb_pk = float(eb_n["e"].max())
        mv_pk = float(mv_n["e"].max())
        max_err = max(max_err, eb_n["err"], mv_n["err"])
        max_sim = max(max_sim, eb_n["max_sim"], mv_n["max_sim"])
        print(f"  {gnm:<14} ({g['cur']}): E-b 2.0/8 NCP Gas={eb_g:5.1f}% peak={eb_pk:.2f} MW_e | MVR_150 NCP Gas={mv_g:5.1f}% peak={mv_pk:.2f} MW_e")

    print(f"\nAudit: max|rebill-opt|={max_err:.6f} | max_sim={max_sim:.2e}")
    print("ALL MVR_HIGH_TEMP SELF-CHECKS PASSED.")


if __name__ == "__main__":
    main()
