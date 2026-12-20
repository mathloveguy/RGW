"""Forward-looking 2026-2035 coal-phaseout electrification flip rule across 5 coal-trapped grids.

Parametric accounting counterfactuals (NOT full power-sector capacity-expansion / LMP
re-equilibration models!) turning P5's 2025 coal-trap diagnostics into exact coal-retirement
crossover fractions (x*), grid AvgCI / MEF / COP_be flip thresholds, and investment timing
sequences across:
  - DE-LU (EUR, SMARD 2025, Ruhr ERA5, BEHG EUR 55/t gas)
  - PL (PLN, energy-charts 2025, Katowice ERA5, TGE non-ETS gas)
  - AU VIC1 (AUD ex-GST, AEMO MMSDM 2025, Melbourne ERA5, AUD 15/GJ gas)
  - MISO MEC.ALTW (USD, 2025 EIA-930 + EPA CAMPD MN+IA CEMS ref, Minneapolis ERA5, MN gas)
  - JP Shikoku (JPY ex-10% tax, Yonden direct TSO + JEPX, Takamatsu ERA5, city gas 13A)

Strictly native currencies (zero FX pooling across grids, zero new downloads, zero PJM data).

Counterfactual exit paths swept over x in [0, 1] (0%, 25%, 50%, 75%, 100% + exact bisection x*):
  (a) Coal -> VRE (0 kg/MWh):
        - AvgCI(x):    (co2_base - x * coal_co2) / gen
        - VRE_comp(x): coal CO2 removed proportionally inside fossil stack (upper-bound VRE credit)
        - VRE_surp(x): STRICT merit-order + surplus test — coal removed from thermal stack (so
                       remaining positive-net-load hours stay at gas/oil + remaining coal!), and
                       only hours pushed to nl_new = nl - x * coal <= 0 (plus baseline curt) = 0
  (b) Coal -> CCGT (EF_CCGT = 376-400 kg/MWh):
        - AvgCI_ccgt(x) and Phys_ccgt(x): coal EF linearly replaced by (1-x)*EF_coal + x*EF_CCGT
          (net load unchanged; baseline curtailment hours kept at 0)
  (c) Dispatch-signal re-optimization check (x = 50% & 100%):
        - VRE_reprice: cap spot_t <= floor_val on newly created nl_new <= 0 surplus hours, re-solve LP
        - EU ETS pass-through drop (DE-LU & PL, x=100% Coal -> CCGT): subtract (EF_coal-EF_CCGT)*73.43/1000
          on coal-dominant positive-price hours (floored at floor_val), re-solve LP

Epistemic status: AI-check parametric accounting counterfactuals & LP/MILP simulations on public
2025 caches; no site bills, vendor quotes, human expert review, adoption, or realized emissions.

Run from repository root:
  python3 -u projects/industrial-heat/marginal/coal_phaseout_flip.py
"""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timedelta, timezone
from math import fsum
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import coo_matrix

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import au_dispatch as aud  # noqa: E402
import causal_dispatch as cd  # noqa: E402
import de_dispatch as ded  # noqa: E402
import jp_dispatch as jpd  # noqa: E402
import pl_dk_dispatch as pldk  # noqa: E402
import process_realism as pr  # noqa: E402
import us_spp_nyiso as usn  # noqa: E402

BASE_MW_E = 0.40
TES_RTE = 0.95
TES_RET = 0.999
EST = timezone(timedelta(hours=-5))
JST = timezone(timedelta(hours=9))
XS = (0.00, 0.25, 0.50, 0.75, 1.00)


def lorenz_cop(t_air: np.ndarray, t_sink: float, eta_l: float) -> np.ndarray:
    t_hot = t_sink + 273.15 + 5.0
    t_cold = np.asarray(t_air, dtype=float) + 273.15 - 5.0
    return np.clip(eta_l * t_hot / np.maximum(t_hot - t_cold, 15.0), 1.2, 6.0)


def solve_lp(cop: np.ndarray | float, cap_e: float, tes_mwh: float, lin_price: np.ndarray,
             gas_fuel: float, gas_eff: float, floor_val: float = 0.0) -> dict:
    """Exact certified HiGHS LP (cyclic 365d TES, flat 1.0 MW_th, lazy-cut MILP fallback)."""
    T = len(lin_price)
    dem = np.ones(T)
    cop_arr = np.full(T, float(cop), dtype=float) if np.ndim(cop) == 0 else np.asarray(cop, dtype=float)
    eta = float(np.sqrt(TES_RTE))
    ch_cap = float((cap_e * cop_arr).max())
    dis_cap = 1.0
    oe, og, oc, od, os_ = 0, T, 2 * T, 3 * T, 4 * T
    nv = 5 * T
    t_idx = np.arange(T)

    lb = np.zeros(nv)
    ub = np.full(nv, np.inf)
    ub[oe:og] = cap_e
    ub[og:oc] = 1.0 / gas_eff
    ub[oc:od] = ch_cap
    ub[od:os_] = dis_cap
    ub[os_:nv] = tes_mwh
    ub_g = ub.copy()
    ub_g[od + np.where(lin_price <= floor_val)[0]] = 0.0

    cvec = np.zeros(nv)
    cvec[oe:og] = lin_price
    cvec[og:oc] = gas_fuel

    rr, cc, vv = [], [], []
    rr.append(t_idx); cc.append(oe + t_idx); vv.append(cop_arr)
    rr.append(t_idx); cc.append(og + t_idx); vv.append(np.full(T, gas_eff))
    rr.append(t_idx); cc.append(oc + t_idx); vv.append(np.full(T, -1.0))
    rr.append(t_idx); cc.append(od + t_idx); vv.append(np.ones(T))
    rr.append(T + t_idx); cc.append(os_ + t_idx); vv.append(np.ones(T))
    rr.append(T + t_idx); cc.append(os_ + np.roll(t_idx, 1)); vv.append(np.full(T, -TES_RET))
    rr.append(T + t_idx); cc.append(oc + t_idx); vv.append(np.full(T, -eta))
    rr.append(T + t_idx); cc.append(od + t_idx); vv.append(np.full(T, 1.0 / eta))
    A_eq = coo_matrix((np.concatenate(vv), (np.concatenate(rr), np.concatenate(cc))), shape=(2 * T, nv)).tocsc()
    b_eq = np.concatenate([dem, np.zeros(T)])

    res = linprog(cvec, A_eq=A_eq, b_eq=b_eq, bounds=np.c_[lb, ub_g], method="highs")
    assert res.success, res.message
    x = res.x
    cost = float(res.fun)
    max_sim = float(np.max(np.minimum(x[oc:od], x[od:os_])))
    if max_sim >= 1e-6:
        cut_set = set(int(t) for t in np.where(np.minimum(x[oc:od], x[od:os_]) >= 1e-6)[0])
        ae_c = A_eq.tocoo()
        for _ in range(20):
            cuts = sorted(cut_set)
            nb = len(cuts)
            nv_m = nv + nb
            c_m = np.r_[cvec, np.zeros(nb)]
            cons = [LinearConstraint(coo_matrix((ae_c.data, (ae_c.row, ae_c.col)), shape=(2 * T, nv_m)).tocsc(), b_eq, b_eq)]
            rr2, cc2, vv2, bb2 = [], [], [], []
            rk = 0
            for k, t in enumerate(cuts):
                rr2.extend([rk, rk]); cc2.extend([oc + t, nv + k]); vv2.extend([1.0, -ch_cap]); bb2.append(0.0); rk += 1
                rr2.extend([rk, rk]); cc2.extend([od + t, nv + k]); vv2.extend([1.0, dis_cap]); bb2.append(dis_cap); rk += 1
            cons.append(LinearConstraint(coo_matrix((vv2, (rr2, cc2)), shape=(rk, nv_m)).tocsc(), -np.inf, np.array(bb2)))
            mr = milp(c=c_m, integrality=np.r_[np.zeros(nv), np.ones(nb)],
                      bounds=Bounds(np.r_[lb, np.zeros(nb)], np.r_[ub, np.ones(nb)]),
                      constraints=cons, options={"mip_rel_gap": 1e-6})
            assert mr.success, mr.message
            x = mr.x[:nv]
            cost = float(mr.fun)
            max_sim = float(np.max(np.minimum(x[oc:od], x[od:os_])))
            bad = [int(t) for t in np.where(np.minimum(x[oc:od], x[od:os_]) >= 1e-5)[0] if int(t) not in cut_set]
            if not bad:
                break
            cut_set.update(bad)

    e, g, c_arr, dis_arr, s_arr = x[oe:og], x[og:oc], x[oc:od], x[od:os_], x[os_:nv]
    hb = float(np.max(np.abs(cop_arr * e + gas_eff * g - c_arr + dis_arr - dem)))
    sb = float(np.max(np.abs(s_arr - TES_RET * np.roll(s_arr, 1) - eta * c_arr + dis_arr / eta)))
    assert hb < 1e-5 and sb < 1e-5, f"bal err {hb} {sb}"
    assert max_sim < 1e-5, f"sim={max_sim}"
    reb = fsum(lin_price * e) + fsum(gas_fuel * g)
    err = abs(reb - cost)
    assert err < 1.0, f"rebill err {err}"
    return dict(e=e, g=g, cost=cost, err=err, max_sim=max_sim)


def load_temp_jp(path: Path, start_dt: datetime, n_hours: int = 8760) -> np.ndarray:
    d = json.loads(path.read_text())["hourly"]
    mp = {int(datetime.fromisoformat(t).replace(tzinfo=timezone.utc).timestamp()): float(v)
          for t, v in zip(d["time"], d["temperature_2m"])}
    t0 = int(start_dt.timestamp())
    return np.array([mp[t0 + 3600 * i] for i in range(n_hours)], dtype=float)


def load_temp_tz(path: Path, tz, year: int = 2025) -> np.ndarray:
    d = json.loads(path.read_text())["hourly"]
    mp = {int(datetime.fromisoformat(t).replace(tzinfo=timezone.utc).timestamp()): float(v)
          for t, v in zip(d["time"], d["temperature_2m"])}
    t0 = int(datetime(year, 1, 1, 0, 0, tzinfo=tz).timestamp())
    return np.array([mp[t0 + 3600 * i] for i in range(8760)], dtype=float)


def build_coal_grids() -> list[dict]:
    out = []

    # 1. DE-LU (EUR, 2025)
    de = pr.load_de_2025("/tmp/rgw_de_heat")
    sm = json.load(open("/tmp/rgw_de_heat/smard_delu_2024_2025.json"))
    _, _, a25 = ded.load_smard_berlin(sm, 2025)
    lig = np.nan_to_num(a25["lignite"])
    hc = np.nan_to_num(a25["hard_coal"])
    gas = np.nan_to_num(a25["gas"])
    oth = np.nan_to_num(a25["other_conv"])
    coal = lig + hc
    coal_co2 = lig * ded.EF_LIGNITE + hc * ded.EF_HARD_COAL
    other_fos = gas + oth
    other_fos_co2 = gas * ded.EF_GAS + oth * ded.EF_OTHER_CONV
    gen = np.maximum(1.0, coal + other_fos + np.nan_to_num(a25["biomass"]) + np.nan_to_num(a25["hydro"])
                     + np.nan_to_num(a25["wind_on"]) + np.nan_to_num(a25["wind_off"]) + np.nan_to_num(a25["solar"])
                     + np.nan_to_num(a25["other_ren"]) + np.nan_to_num(a25["ps_gen"]))
    nl = np.nan_to_num(a25["load_resid"])
    the = float(np.mean(ded.THE_2025_MONTHLY_HS))
    de_g_th = (the + ded.GAS_BEHG_HS + ded.GAS_ENERGIESTEUER_MFG_HS + ded.GAS_GRID_IND_HS) * ded.GAS_HS_OVER_HI / ded.BOILER_ETA_LHV
    out.append(dict(
        name="DE-LU", cur="EUR", price=de["price"], tax=ded.IND_LEVIES_2025, floor_val=0.0,
        temp=de["temp"], nl=nl, r_ref=40_000.0, gas_th=de_g_th, gas_eff=ded.BOILER_ETA_LHV,
        gas_ef_th=ded.BOILER_CO2_TH, coal=coal, coal_co2=coal_co2, other_fos=other_fos,
        other_fos_co2=other_fos_co2, gen=gen, base_curt=(de["price"] <= 0.0),
        ccgt_ef=ded.EF_CCGT_POST_COAL, ets_per_t=ded.EU_ETS_2025_EUR_T,
        avg_ci_base=de["mef_avg"], mef_note="CurtPB base",
    ))

    # 2. PL (PLN, 2025)
    pl = pldk.load_pl_2025(Path("/tmp/rgw_heat/pl_dk"))
    pg = pl["gen"]
    bc = np.nan_to_num(pg["Fossil brown coal / lignite"])
    hc_pl = np.nan_to_num(pg["Fossil hard coal"])
    cg = np.nan_to_num(pg["Fossil coal-derived gas"])
    fg = np.nan_to_num(pg["Fossil gas"])
    fo = np.nan_to_num(pg["Fossil oil"])
    oth_pl = np.nan_to_num(pg["Others"])
    coal_pl = bc + hc_pl + cg
    coal_co2_pl = bc * pldk.EF_PL["Fossil brown coal / lignite"] + hc_pl * pldk.EF_PL["Fossil hard coal"] + cg * pldk.EF_PL["Fossil coal-derived gas"]
    ofos_pl = fg + fo + oth_pl
    ofos_co2_pl = fg * pldk.EF_PL["Fossil gas"] + fo * pldk.EF_PL["Fossil oil"] + oth_pl * pldk.EF_PL["Others"]
    gen_pl = np.maximum(1.0, sum(np.nan_to_num(v) for v in pg.values()))
    nl_pl = np.where(np.isfinite(pl["nl"]), pl["nl"], np.nanmedian(pl["nl"]))
    t_pl, _ = pldk.load_era5_utc(Path("/tmp/rgw_heat/pl_dk"), "pl_katowice", [d.timestamp() for d in pl["dt_utc"]])
    # Exact PGE B23 + K1 R_ref on 0.40 MW_e flat (matching pl_dk_dispatch.py)
    b23_v = np.empty(8760)
    moc_k1 = np.zeros(8760)
    for i, d in enumerate(pl["dt_loc"]):
        is_wd = (d.weekday() < 5) and (d.date() not in pldk.PL_HOLIDAYS_2025)
        h = d.hour
        if is_wd and 7 <= h < 13:
            b23_v[i] = pldk.PL_B23_MORN
        elif is_wd and ((d.month in (10, 11, 12, 1, 2, 3) and 16 <= h < 21) or (d.month in (4, 5, 6, 7, 8, 9) and 19 <= h < 22)):
            b23_v[i] = pldk.PL_B23_AFT
        else:
            b23_v[i] = pldk.PL_B23_OFF
        if is_wd and 7 <= h < 22:
            moc_k1[i] = pldk.PL_MOC_BASE * pldk.PL_MOC_MULT["K1"]
    pl_rref = float((pldk.PL_B23_CAP_MW_YR + fsum(b23_v + moc_k1)) * BASE_MW_E)
    pl_mefs, *_ = pldk.build_pl_mefs(pl)
    out.append(dict(
        name="PL", cur="PLN", price=pl["price_h"], tax=pldk.PL_FLAT_LEVIES, floor_val=0.0,
        temp=t_pl, nl=nl_pl, r_ref=pl_rref, gas_th=pldk.PL_GAS_PRICE_NONETS / pldk.GAS_EFF_HHV,
        gas_eff=pldk.GAS_EFF_HHV, gas_ef_th=pldk.GAS_EF_TH, coal=coal_pl, coal_co2=coal_co2_pl,
        other_fos=ofos_pl, other_fos_co2=ofos_co2_pl, gen=gen_pl,
        base_curt=(pl["price_h"] <= 0.0) | (np.asarray(pl_mefs["CurtNL"]) == 0.0),
        ccgt_ef=pldk.EF_PL["Fossil gas"], ets_per_t=pldk.EU_ETS_2025_EUR * pldk.FX_EUR_PLN,
        avg_ci_base=(coal_co2_pl + ofos_co2_pl) / gen_pl, mef_note="CurtNL base",
    ))

    # 3. AU VIC1 (AUD ex-GST, 2025)
    au_dir = Path("workspace/agy/industrial-heat/au")
    with np.load(au_dir / "nem_cache.npz", allow_pickle=True) as z:
        cats = [str(x) for x in z["cats"]]
        regs = [str(x) for x in z["regs"]]
        ci = {c: i for i, c in enumerate(cats)}
        ri = regs.index("VIC1")
        rrp_h = z["y25_rrp"][ri].reshape(-1, 12).mean(axis=1).astype(float)
        dem_h = z["y25_dem"][ri].reshape(-1, 12).mean(axis=1).astype(float)
        ni_h = z["y25_net_int"][ri].reshape(-1, 12).mean(axis=1).astype(float)
        curt_h = (z["y25_ss_wnd_c"][ri] + z["y25_ss_sol_c"][ri]).reshape(-1, 12).mean(axis=1).astype(float)
        fh = z["y25_fuel_h"][ri].astype(float)
    t0_aest = datetime(2025, 1, 1, 0, 0, tzinfo=aud.AEST)
    dts_utc_au = [(t0_aest + timedelta(hours=h)).astimezone(timezone.utc) for h in range(8760)]
    t_mel, _ = aud.load_era5(str(au_dir), "melbourne", dts_utc_au)
    bc_au = fh[ci["brown_coal"]]
    bl_au = fh[ci["black_coal"]]
    coal_au = bc_au + bl_au
    coal_co2_au = bc_au * aud.EF_AU["brown_coal"] + bl_au * aud.EF_AU["black_coal"]
    ofos_au = fh[ci["gas_ccgt"]] + fh[ci["gas_ocgt"]] + fh[ci["gas_steam"]] + fh[ci["liquid"]]
    ofos_co2_au = (fh[ci["gas_ccgt"]] * aud.EF_AU["gas_ccgt"] + fh[ci["gas_ocgt"]] * aud.EF_AU["gas_ocgt"]
                   + fh[ci["gas_steam"]] * aud.EF_AU["gas_steam"] + fh[ci["liquid"]] * aud.EF_AU["liquid"])
    gen_au = np.maximum(1.0, fh.sum(axis=0))
    nl_au = dem_h - fh[ci["wind"]] - fh[ci["solar"]]
    mefs_au, _, _ = aud.build_region_mefs("VIC1", rrp_h, dem_h, ni_h, curt_h, fh, cats)
    vic_rref = float((aud.CITI_ROLL_DEM_MW_YR + 4.0 * aud.CITI_SUM_INC_MW_MO) * BASE_MW_E)
    out.append(dict(
        name="AU VIC1", cur="AUD", price=rrp_h, tax=aud.ENV_FEE_MWH, floor_val=0.0,
        temp=t_mel, nl=nl_au, r_ref=vic_rref, gas_th=aud.GAS_PRICE_HHV / aud.GAS_EFF_HHV,
        gas_eff=aud.GAS_EFF_HHV, gas_ef_th=aud.GAS_EF_TH, coal=coal_au, coal_co2=coal_co2_au,
        other_fos=ofos_au, other_fos_co2=ofos_co2_au, gen=gen_au,
        base_curt=(rrp_h <= 0.0) | (np.asarray(mefs_au["Curt1000"]) == 0.0),
        ccgt_ef=aud.EF_AU["gas_ccgt"], ets_per_t=None,
        avg_ci_base=(coal_co2_au + ofos_co2_au) / gen_au, mef_note="Curt1000 base",
    ))

    # 4. MISO MEC.ALTW (USD, 2025 EIA-930 + Minneapolis ERA5)
    us_dir = Path("/tmp/rgw_heat/us_spp_nyiso")
    mi_rt = usn.load_miso_csv(us_dir / "miso_rt_hubs_2025.csv", "node")
    eia_mi = usn.load_eia_ba(us_dir / "eia", "MISO")
    coal_mi = np.nan_to_num(eia_mi["coal"])
    coal_co2_mi = coal_mi * usn.EF_COAL_NET
    ofos_mi = np.nan_to_num(eia_mi["gas"]) + np.nan_to_num(eia_mi["oil"])
    ofos_co2_mi = np.nan_to_num(eia_mi["gas"]) * usn.EF_GAS_NET + np.nan_to_num(eia_mi["oil"]) * usn.EF_OIL_NET
    gen_mi = np.maximum(1.0, coal_mi + ofos_mi + np.nan_to_num(eia_mi["nuc"]) + np.nan_to_num(eia_mi["hyd"])
                        + np.nan_to_num(eia_mi["wind"]) + np.nan_to_num(eia_mi["sol"]))
    nl_mi = np.nan_to_num(eia_mi["dem"]) - np.nan_to_num(eia_mi["wind"]) - np.nan_to_num(eia_mi["sol"]) - np.nan_to_num(eia_mi["nuc"])
    t_msp = load_temp_tz(us_dir / "era5/era5_minneapolis.json", EST, 2025)
    xc_rates = np.array([usn.XCEL_A14_SUM if m in (5, 6, 7, 8) else usn.XCEL_A14_WIN for m in range(12)])
    mi_rref = float(xc_rates.sum() * BASE_MW_E)
    mi_gas_th = usn.GAS_MCF["MN"] / usn.MWH_HHV_PER_MCF / 0.81
    out.append(dict(
        name="MISO MEC.ALTW", cur="USD", price=mi_rt["MEC.ALTW"], tax=0.0, floor_val=0.0,
        temp=t_msp, nl=nl_mi, r_ref=mi_rref, gas_th=mi_gas_th, gas_eff=0.81,
        gas_ef_th=usn.GAS_EF_MWH_TH, coal=coal_mi, coal_co2=coal_co2_mi, other_fos=ofos_mi,
        other_fos_co2=ofos_co2_mi, gen=gen_mi, base_curt=(mi_rt["MEC.ALTW"] <= 0.0),
        ccgt_ef=usn.EF_GAS_NET, ets_per_t=None,
        avg_ci_base=(coal_co2_mi + ofos_co2_mi) / gen_mi, mef_note="<=0 base (EIA stack)",
    ))

    # 5. JP Shikoku (JPY ex-10% tax, CY2025 — covers full 8,760h cached JEPX + Yonden!)
    jp_dir = Path("/tmp/rgw_heat/jp")
    jp_all, *_ = jpd.load_jepx_all(jp_dir)
    sh_tso, *_ = jpd.load_direct_tso(jp_dir / "raw/shikoku", interval_end=False, flip_interc=False)
    _, sh25 = jpd.build_window(sh_tso, jp_all, "Shikoku", datetime(2025, 1, 1))
    t_tak = load_temp_jp(jp_dir / "era5_takamatsu_2024_2026.json", datetime(2025, 1, 1, 0, 0, tzinfo=JST), 8760)
    coal_sh = np.asarray(sh25["coal"], dtype=float)
    coal_co2_sh = coal_sh * jpd.EF_COAL
    lng_sh = np.asarray(sh25["lng"], dtype=float)
    oil_sh = np.asarray(sh25["oil"], dtype=float)
    otht_sh = np.asarray(sh25["oth_th"], dtype=float)
    ofos_sh = lng_sh + oil_sh + otht_sh
    ofos_co2_sh = lng_sh * jpd.EF_LNG_CCGT + oil_sh * jpd.EF_OIL + otht_sh * jpd.EF_OTHER_TH
    gen_sh = np.maximum(1.0, np.asarray(sh25["pos_gen"], dtype=float))
    nl_sh = np.asarray(sh25["nl_flex"], dtype=float)
    curt_sh = np.asarray(sh25["curt"], dtype=float)
    sh_rref = float((12.0 * jpd.KYUDEN_TD_HV_BASIC_85 * jpd.PF_100_MULT + 8760.0 * jpd.KYUDEN_TD_HV_VOL) * BASE_MW_E)
    out.append(dict(
        name="JP Shikoku", cur="JPY", price=np.asarray(sh25["price"], dtype=float), tax=jpd.RE_LEVY_FY25,
        floor_val=10.01, temp=t_tak, nl=nl_sh, r_ref=sh_rref, gas_th=jpd.GAS_MWH_TH_BASE,
        gas_eff=jpd.ETA_HHV, gas_ef_th=jpd.GAS_EF_MWH_TH_MOEJ, coal=coal_sh, coal_co2=coal_co2_sh,
        other_fos=ofos_sh, other_fos_co2=ofos_co2_sh, gen=gen_sh,
        base_curt=(np.asarray(sh25["price"]) <= 10.01) | (curt_sh >= 100.0),
        ccgt_ef=jpd.EF_LNG_CCGT, ets_per_t=None,
        avg_ci_base=np.asarray(sh25["avgci"], dtype=float), mef_note="Curt100 base (Kyuden proxy)",
    ))
    return out


def mef_profiles(g: dict, x: float, mode: str) -> tuple[np.ndarray, int]:
    """Return hourly (mef_kg_per_mwh, surplus_hours) for retirement fraction x in [0, 1]."""
    coal, c_co2 = g["coal"], g["coal_co2"]
    ofos, o_co2 = g["other_fos"], g["other_fos_co2"]
    gen = g["gen"]
    base_c = g["base_curt"]
    if mode == "avg_vre":
        arr = np.maximum(0.0, c_co2 * (1.0 - x) + o_co2) / gen
        return arr, int(base_c.sum())
    if mode == "vre_comp":
        # Proportional displacement of coal inside baseline fossil stack (upper-bound VRE credit)
        fos0 = np.maximum(1.0, coal + ofos)
        arr = np.where(base_c, 0.0, (c_co2 * (1.0 - x) + o_co2) / fos0)
        return arr, int(base_c.sum())
    if mode == "vre_surp":
        # Strict merit-order + surplus test: non-surplus hours keep remaining gas/oil+coal stack
        nl_new = g["nl"] - x * coal
        surp = base_c | (nl_new <= 0.0)
        fos_rem = np.maximum(1.0, coal * (1.0 - x) + ofos)
        # If remaining thermal drops to zero while not flagged surplus, fall back to 0
        rem_ef = np.where(coal * (1.0 - x) + ofos < 1.0, 0.0, (c_co2 * (1.0 - x) + o_co2) / fos_rem)
        arr = np.where(surp, 0.0, rem_ef)
        return arr, int(surp.sum())
    if mode == "avg_ccgt":
        arr = np.maximum(0.0, c_co2 * (1.0 - x) + coal * x * g["ccgt_ef"] + o_co2) / gen
        return arr, int(base_c.sum())
    if mode == "ccgt_phys":
        fos0 = np.maximum(1.0, coal + ofos)
        arr = np.where(base_c, 0.0, (c_co2 * (1.0 - x) + coal * x * g["ccgt_ef"] + o_co2) / fos0)
        return arr, int(base_c.sum())
    raise ValueError(mode)


def dco2_pct(e: np.ndarray, g_fuel: np.ndarray, mef: np.ndarray, gas_ef_th: float, gas_eff: float) -> float:
    gas_co2 = 8760.0 * gas_ef_th / 1000.0
    tot = (fsum(mef * e) + fsum((gas_ef_th * gas_eff) * g_fuel)) / 1000.0
    return 100.0 * (tot / gas_co2 - 1.0)


def find_flip_x(g: dict, e: np.ndarray, g_fuel: np.ndarray, mode: str) -> str:
    """Exact bisection crossover x* in [0, 1] where dCO2 crosses 0 (+ -> -)."""
    d0 = dco2_pct(e, g_fuel, mef_profiles(g, 0.0, mode)[0], g["gas_ef_th"], g["gas_eff"])
    if d0 <= -1e-6:
        return "0% (now)"
    d1 = dco2_pct(e, g_fuel, mef_profiles(g, 1.0, mode)[0], g["gas_ef_th"], g["gas_eff"])
    if d1 > 0.0:
        return ">100%"
    if abs(d0) < 1e-6 and abs(d1) < 1e-6:
        return "flat 0%"
    lo, hi = 0.0, 1.0
    for _ in range(25):
        mid = 0.5 * (lo + hi)
        if dco2_pct(e, g_fuel, mef_profiles(g, mid, mode)[0], g["gas_ef_th"], g["gas_eff"]) <= 0.0:
            hi = mid
        else:
            lo = mid
    return f"{100.0 * hi:5.1f}%"


def main():
    print("=" * 124)
    print("2026-2035 COAL-PHASEOUT ELECTRIFICATION FLIP RULE — 5 COAL-TRAPPED GRIDS (NATIVE CURRENCIES, ZERO FX POOLING, ZERO PJM)")
    print("=" * 124)
    grids = build_coal_grids()
    max_err, max_sim = 0.0, 0.0

    for g in grids:
        nm, cur = g["name"], g["cur"]
        coal_sh = 100.0 * float(g["coal"].sum() / g["gen"].sum())
        coal_ef = float(g["coal_co2"].sum() / max(1.0, g["coal"].sum()))
        q90 = float(np.quantile(g["nl"], 0.90))
        s0 = np.maximum(0.0, g["nl"] - q90)
        pwl_add = (0.50 * g["r_ref"] / (BASE_MW_E * float(s0.sum()))) * s0
        lp_fix50 = g["price"] + g["tax"] + pwl_add
        lp_spot = g["price"]
        gas_fuel = g["gas_th"] * g["gas_eff"]

        cop60 = lorenz_cop(g["temp"], 60.0, 0.42)
        cop90_42 = lorenz_cop(g["temp"], 90.0, 0.42)
        cop90_50 = lorenz_cop(g["temp"], 90.0, 0.50)
        techs = [
            ("HP60a(.42)", cop60, 0.80, 8.0),
            ("HP90a(.42)", cop90_42, 0.80, 8.0),
            ("HP90a(.50)", cop90_50, 0.80, 8.0),
            ("WH40->90", np.full(8760, 3.50), 0.80, 8.0),
            ("WH40->120", np.full(8760, 2.55), 0.80, 8.0),
            ("E-b 2.0/8", np.full(8760, 0.99), 2.00, 8.0),
        ]

        print("\n" + "=" * 124)
        print(f"[{nm}] ({cur}, T_air={g['temp'].mean():.2f} C, Coal={coal_sh:.1f}% gen @ {coal_ef:.0f} kg/MWh -> CCGT {g['ccgt_ef']:.0f}, "
              f"Gas={cur} {g['gas_th']:.2f}/MWh_th, GasEF={g['gas_ef_th']:.1f}, R_ref={cur} {g['r_ref']:,.0f}/yr)")
        print("=" * 124)
        print("  Path snapshot (mean grid intensity kg/MWh, COP_be = MEF / GasEF_th, surplus hrs nl_new<=0 | base_curt):")
        for x in XS:
            av, _ = mef_profiles(g, x, "avg_vre")
            vc, _ = mef_profiles(g, x, "vre_comp")
            vs, sh = mef_profiles(g, x, "vre_surp")
            cp, _ = mef_profiles(g, x, "ccgt_phys")
            print(f"    x={int(100*x):3d}% | Avg_VRE={av.mean():5.1f} (be={av.mean()/g['gas_ef_th']:.2f}) | "
                  f"VRE_comp={vc.mean():5.1f} (be={vc.mean()/g['gas_ef_th']:.2f}) | "
                  f"VRE_surp={vs.mean():5.1f} (be={vs.mean()/g['gas_ef_th']:.2f}, surp={sh:4d}h) | "
                  f"CCGT_phys={cp.mean():5.1f} (be={cp.mean()/g['gas_ef_th']:.2f})")

        for t_lbl, lp_arr in [("Basis A Fix50+pwl90 (fixed 2025 prices)", lp_fix50), ("Pure Spot (no levies/network, fixed 2025 prices)", lp_spot)]:
            print(f"\n  --- {t_lbl} ---")
            print(f"  {'Tech':11s} {'COP':>5s} {'Gas%':>6s} | {'x*_AvgVRE':>9s} {'x*_VREcmp':>9s} {'x*_VREsrp':>9s} {'x*_CCGT':>9s} | "
                  f"{'dVREs@0':>7s} {'@50':>7s} {'@100':>7s} | {'dCCGT@100':>9s}")
            for tn, cp, cap_e, tes in techs:
                r = solve_lp(cp, cap_e, tes, lp_arr, gas_fuel, g["gas_eff"], g["floor_val"])
                max_err = max(max_err, r["err"])
                max_sim = max(max_sim, r["max_sim"])
                gsh = 100.0 * fsum(g["gas_eff"] * r["g"]) / 8760.0
                if gsh >= 99.95:
                    print(f"  {tn:11s} {float(np.mean(cp)):5.2f} {gsh:5.1f}% | {'(100% gas — never runs)':>39s} | {'+0.0%':>7s} {'+0.0%':>7s} {'+0.0%':>7s} | {'+0.0%':>9s}")
                    continue
                x_av = find_flip_x(g, r["e"], r["g"], "avg_vre")
                x_vc = find_flip_x(g, r["e"], r["g"], "vre_comp")
                x_vs = find_flip_x(g, r["e"], r["g"], "vre_surp")
                x_cc = find_flip_x(g, r["e"], r["g"], "ccgt_phys")
                d0 = dco2_pct(r["e"], r["g"], mef_profiles(g, 0.0, "vre_surp")[0], g["gas_ef_th"], g["gas_eff"])
                d5 = dco2_pct(r["e"], r["g"], mef_profiles(g, 0.5, "vre_surp")[0], g["gas_ef_th"], g["gas_eff"])
                d1 = dco2_pct(r["e"], r["g"], mef_profiles(g, 1.0, "vre_surp")[0], g["gas_ef_th"], g["gas_eff"])
                dc = dco2_pct(r["e"], r["g"], mef_profiles(g, 1.0, "ccgt_phys")[0], g["gas_ef_th"], g["gas_eff"])
                print(f"  {tn:11s} {float(np.mean(cp)):5.2f} {gsh:5.1f}% | {x_av:>9s} {x_vc:>9s} {x_vs:>9s} {x_cc:>9s} | "
                      f"{d0:+6.1f}% {d5:+6.1f}% {d1:+6.1f}% | {dc:+8.1f}%")

        # Dispatch-signal check: VRE_reprice (newly surplus hours -> floor_val) + EU ETS pass-through drop
        print(f"\n  Dispatch-signal re-optimization check (Fix50+pwl90, HP90a(.42) & E-b 2.0/8):")
        for tn, cp, cap_e, tes in [("HP90a(.42)", cop90_42, 0.80, 8.0), ("E-b 2.0/8", np.full(8760, 0.99), 2.00, 8.0)]:
            for x in (0.50, 1.00):
                surp = g["base_curt"] | ((g["nl"] - x * g["coal"]) <= 0.0)
                p_re = np.where(surp, np.minimum(g["price"], g["floor_val"]), g["price"])
                r_re = solve_lp(cp, cap_e, tes, p_re + g["tax"] + pwl_add, gas_fuel, g["gas_eff"], g["floor_val"])
                max_err = max(max_err, r_re["err"])
                max_sim = max(max_sim, r_re["max_sim"])
                d_re = dco2_pct(r_re["e"], r_re["g"], mef_profiles(g, x, "vre_surp")[0], g["gas_ef_th"], g["gas_eff"])
                g_re = 100.0 * fsum(g["gas_eff"] * r_re["g"]) / 8760.0
                print(f"    VRE_reprice x={int(100*x):3d}% {tn:10s}: Gas={g_re:5.1f}% | dVRE_surp={d_re:+6.1f}% | surp={int(surp.sum()):4d}h")
            if g["ets_per_t"] is not None:
                # Coal->CCGT 100% pass-through drop on coal-dominant (>30% fossil) positive-price hours
                fos0 = np.maximum(1.0, g["coal"] + g["other_fos"])
                coal_ef_h = g["coal_co2"] / np.maximum(1.0, g["coal"])
                drop = np.where((g["coal"] / fos0 > 0.30) & (g["price"] > g["floor_val"]),
                                np.maximum(0.0, (coal_ef_h - g["ccgt_ef"]) / 1000.0 * g["ets_per_t"]), 0.0)
                p_et = np.maximum(g["floor_val"], g["price"] - drop)
                r_et = solve_lp(cp, cap_e, tes, p_et + g["tax"] + pwl_add, gas_fuel, g["gas_eff"], g["floor_val"])
                max_err = max(max_err, r_et["err"])
                max_sim = max(max_sim, r_et["max_sim"])
                d_et = dco2_pct(r_et["e"], r_et["g"], mef_profiles(g, 1.0, "ccgt_phys")[0], g["gas_ef_th"], g["gas_eff"])
                g_et = 100.0 * fsum(g["gas_eff"] * r_et["g"]) / 8760.0
                print(f"    ETS_drop   x=100% {tn:10s}: mean_drop={cur} {drop.mean():.2f}/MWh | Gas={g_et:5.1f}% | dCCGT={d_et:+6.1f}%")

    print(f"\nGlobal LP/MILP checks: max|rebill-LP| = {max_err:.6f} (native units), max_sim = {max_sim:.2e}")
    print("DONE COAL PHASEOUT FLIP AUDIT")


if __name__ == "__main__":
    main()
