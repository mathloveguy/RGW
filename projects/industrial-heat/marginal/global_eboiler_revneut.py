"""Global (USD, AUD, JPY, CAD) steam e-boiler vs HTHP, dual-fuel revenue-neutral tariff & connection CAPEX audit.

Extends EBOILER_STEAM.md (100-180 C steam) and TARIFF_REVENUE_NEUTRAL.md (Basis A Fix50+t200
dual-fuel free-riding fix + incremental grid-connection CAPEX break-even) from EUR grids to
10 non-European Pacific & North American grids across 4 strictly native currencies (ZERO FX
pooling, ZERO PJM data, ZERO CAPTCHAs/network calls; 100% read-only verified caches):

  USD (5): ERCOT HB_WEST, ERCOT HB_HOU, ISO-NE .Z.NEMASSBOST, NYISO N.Y.C., MISO MEC.ALTW
  AUD (2): AU SA1, AU VIC1 (ex-GST)
  JPY (2): JP Kyushu (FY2025), JP Tokyo (FY2025) (ex-10% consumption tax)
  CAD (1): ON IESO 2024 — BOTH Pre-Apr-1/EPS CAD 80/t AND Post-Apr-1 0 c/m3 (ex-HST)

All runs enforce:
  - Flat 1.0 MW_th process load, TES 95% RTE, 0.1%/h standing loss (retention = 0.999)
  - R290-calibrated Lorenz-Carnot air-source COP (eta_L = 0.42, 5 K pinches) at 90 C & 120 C
    matching EBOILER_STEAM.md exactly
  - Exact HiGHS LP with linear 12-mo/11-mo ratchets, exact mean 4CP/5CP, monthly NCP,
    top200_nl scarcity adders, volumetric exemptions (<= 0, or <= 10.01 JPY/MWh floor in JP),
    and no-discharge-on-floor guard outside peak/scarcity windows
  - Direct tariff re-billing assertion < 1.0 native unit/yr, max_sim < 1e-5, heat & cyclic TES
    balance < 1e-5, exact static R_ref calibration on 0.40 MW_e flat, Basis A invariance check
    on dual-fuel hybrids, and exact HiGHS MILP spot-checks on negative/floor bins in all 4 currencies.

Native-currency DEA equipment cost basis (NO cross-currency pooling):
  Anchors each currency's existing P5 native HTHP (high tier) and TES (mid tier) constants
  (ercot_dispatch / us_spp_nyiso / ca_isone_dispatch / au_dispatch / jp_dispatch) and scales
  DEA 310.1 / 302.a / 311.1c FOM & VOM_other ratios via k_cur = HP_native / 1,044,562.2 EUR.
  Electric steam boiler CAPEX 1x sits at ~9.4-9.5% of HTHP (~DEA 310.1 ratio 9.09%, within
  published local USD $100-400, AUD 150-300, JPY 15k-45k, CAD 150-350/kW_th ranges), plus
  explicit 1.5x small-skid sensitivity.

Epistemic status: AI-check modeled LP/MILP simulations only; no metered site bills, vendor
quotes, utility filings, human expert review, or realized emissions reductions.

Run from repository root:
  python3 projects/industrial-heat/marginal/global_eboiler_revneut.py
"""

from __future__ import annotations

import csv
import hashlib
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

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import au_dispatch as aud  # noqa: E402
import ca_isone_dispatch as cid  # noqa: E402
import eboiler_steam as ebs  # noqa: E402
import ercot_dispatch as erd  # noqa: E402
import fr_dispatch as frd  # noqa: E402
import jp_dispatch as jpd  # noqa: E402
import us_spp_nyiso as usn  # noqa: E402

WACC = 0.07
CONN_LIFE = 25.0
BASE_MW_E = 0.40          # 1.0 MW_th / Const COP 2.5 flat baseline customer
GAS_EFF_LHV = 0.90
EBOILER_ETA = 0.99
TES_RET = 0.999
ALPHAS = (0.00, 0.50, 0.75, 1.00)

CT = ZoneInfo("America/Chicago")
CST = timezone(timedelta(hours=-6))
EST = timezone(timedelta(hours=-5))
NY_TZ = ZoneInfo("America/New_York")
JST = timezone(timedelta(hours=9))

# Verified EIA 2025 Texas industrial natural gas monthly prices ($/Mcf)
# Source: https://www.eia.gov/dnav/ng/hist/n3035tx3m.htm (Release Date: 11/30/2026)
TX_GAS_2025_MONTHLY = (4.10, 3.66, 3.57, 3.42, 3.11, 3.17, 3.22, 3.03, 2.99, 2.95, 3.46, 4.30)
TX_GAS_MCF_2025 = float(np.mean(TX_GAS_2025_MONTHLY))  # $3.415/Mcf -> $13.87/MWh_th

# Native-currency DEA equipment cost parameters (strictly non-pooled; k_cur = hp_inv / DEA_302a_25)
DEA_REF_HP_EUR = 1_044_562.2  # pypsa_costs_2025.csv industrial heat pump medium temp (EUR/MW_th)
NATIVE_COST_BASIS = {
    "USD": dict(
        hp_inv=1_120_000.0,     # P5 USD high tier (ercot/us_spp_nyiso/ca_isone)
        eb_inv_1x=105_000.0,    # ~9.4% of HP ($105/kW_th; published range $100-400/kW_th)
        tes_inv=50_000.0,       # P5 USD mid tier ($50/kWh_th)
        conn_tiers=(0.0, 100.0, 200.0, 400.0),
        fmt_unit="$",
    ),
    "AUD": dict(
        hp_inv=1_700_000.0,     # au_dispatch.py HP high tier (AUD/MW_th, ex-GST)
        eb_inv_1x=160_000.0,    # ~9.4% of HP (AUD 160/kW_th; benchmark range AUD 150-300/kW_th)
        tes_inv=75_000.0,       # au_dispatch.py TES_CAPEX_PER_MWH (AUD 75/kWh_th)
        conn_tiers=(0.0, 150.0, 300.0, 600.0),
        fmt_unit="AUD ",
    ),
    "JPY": dict(
        hp_inv=168_000_000.0,   # jp_dispatch.py HP high tier (JPY/MW_th, ex-10% tax)
        eb_inv_1x=16_000_000.0, # ~9.5% of HP (JPY 16k/kW_th; benchmark range JPY 15k-45k/kW_th)
        tes_inv=7_500_000.0,    # jp_dispatch.py TES_JPY_KWH (JPY 7.5k/kWh_th)
        conn_tiers=(0.0, 15_000.0, 30_000.0, 60_000.0),
        fmt_unit="JPY ",
    ),
    "CAD": dict(
        hp_inv=1_535_000.0,     # ca_isone_dispatch.py HP_CAD_KW high tier (CAD/MW_th, ex-HST)
        eb_inv_1x=145_000.0,    # ~9.4% of HP (CAD 145/kW_th; benchmark range CAD 150-350/kW_th)
        tes_inv=68_500.0,       # ca_isone_dispatch.py TES_CAD_KWH (CAD 68.5/kWh_th)
        conn_tiers=(0.0, 140.0, 280.0, 560.0),
        fmt_unit="CAD ",
    ),
}


def sha12(path: str | Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()[:12]


def native_cat(dea: dict, cur: str, eb_mult: float = 1.0) -> dict:
    """Build native-currency equipment catalog anchored to DEA 310.1/302.a/311.1c physical ratios."""
    b = NATIVE_COST_BASIS[cur]
    k = b["hp_inv"] / DEA_REF_HP_EUR
    return dict(
        eboiler=dict(
            inv_25=b["eb_inv_1x"] * eb_mult,
            life=dea["eboiler"]["life"],
            fom=dea["eboiler"]["fom_raw_19"] * k,
            vom=dea["eboiler"]["vom_other_19"] * k,
        ),
        gas_boiler=dict(
            vom=dea["gas_boiler"]["vom_other_19"] * k,
        ),
        hthp=dict(
            inv_25=b["hp_inv"],
            life=dea["hthp_125"]["life"],
            fom=dea["hthp_125"]["fom_raw_19"] * k,
            vom=dea["hthp_125"]["vom_other_19"] * k,
        ),
        tes=dict(
            inv_25=b["tes_inv"],
            life=dea["tes_p5"]["life"],
            fom_frac=dea["tes_p5"]["fom_frac"],
        ),
    )


def arch_fixed(arch: dict, ncat: dict, cop_mean: float) -> tuple[float, float, float, float]:
    """Return (inc_capex, ann_capex, fom, vom_rate_th) in grid native currency."""
    kind = arch["kind"]
    cap_e = arch["cap_e"]
    tes = arch["tes"]
    if kind == "gas":
        return 0.0, 0.0, 0.0, ncat["gas_boiler"]["vom"]
    if kind == "eb":
        cap_th = cap_e * EBOILER_ETA
        eq_cap = cap_th * ncat["eboiler"]["inv_25"]
        eq_ann = eq_cap * ebs.crf(WACC, ncat["eboiler"]["life"])
        eq_fom = cap_th * ncat["eboiler"]["fom"]
        eq_vom = ncat["eboiler"]["vom"]
    elif kind in ("hp_c25", "hp90a", "hp120a"):
        cap_th = cap_e * cop_mean
        eq_cap = cap_th * ncat["hthp"]["inv_25"]
        eq_ann = eq_cap * ebs.crf(WACC, ncat["hthp"]["life"])
        eq_fom = cap_th * ncat["hthp"]["fom"]
        eq_vom = ncat["hthp"]["vom"]
    else:
        raise ValueError(kind)

    if tes <= 0.0:
        return eq_cap, eq_ann, eq_fom, eq_vom
    t_cap = tes * ncat["tes"]["inv_25"]
    t_ann = t_cap * ebs.crf(WACC, ncat["tes"]["life"])
    t_fom = t_cap * ncat["tes"]["fom_frac"]
    return eq_cap + t_cap, eq_ann + t_ann, eq_fom + t_fom, eq_vom


def solve_global_lp(
    demand: np.ndarray,
    cop: np.ndarray | float,
    cap_e: float,
    tes_mwh: float,
    lin_price: np.ndarray,
    gas_price_fuel: float,
    gas_eff: float = GAS_EFF_LHV,
    rte: float = 0.95,
    retention: float = TES_RET,
    dem_terms: list[tuple[np.ndarray, float]] | None = None,
    ratchet_spec: dict | None = None,
    no_dis_mask: np.ndarray | None = None,
    price_scale: float = 1.0,
) -> dict:
    """Exact HiGHS LP supporting dem_terms, annual/monthly ratchets, and direct re-billing check.

    ratchet_spec: optional dict with:
      - month_idx: int array (0..11) of length T
      - rates: float array of length 12 (rate per MW-month)
      - r: ratchet fraction in (0, 1] (e.g. 1.00 JP 12-mo, 0.50 Xcel A14, 0.80 Oncor dist)
      - masks: optional list of 12 bool masks (defaults to month_idx == m)
    Note: Exact mean-CP charges (4CP/5CP) are linear in e[h] and simply added to lin_price!
    """
    T = len(demand)
    d_arr = np.asarray(demand, float)
    cop_arr = np.full(T, float(cop), float) if np.ndim(cop) == 0 else np.asarray(cop, float)
    eta_c = eta_d = float(np.sqrt(rte))
    ch_cap = float((cap_e * cop_arr).max()) if tes_mwh > 0 else 0.0
    dis_cap = float(d_arr.max()) if tes_mwh > 0 else 0.0

    d_terms = dem_terms or []
    n_dem = len(d_terms)
    has_r = ratchet_spec is not None
    r_frac = float(ratchet_spec["r"]) if has_r else 0.0
    n_rvar = 0
    if has_r:
        # r == 1.0 simplifies to a single annual peak P_ann billed at sum(rates)
        n_rvar = 1 if abs(r_frac - 1.0) < 1e-12 else 25  # P_m(12), B_m(12), P_ann(1)

    n_base = 5 * T
    off_e, off_g, off_c, off_d, off_s = 0, T, 2 * T, 3 * T, 4 * T
    off_dm = n_base
    off_rv = n_base + n_dem
    n_var = off_rv + n_rvar
    t_idx = np.arange(T)

    lb = np.zeros(n_var)
    ub = np.full(n_var, np.inf)
    ub[off_e:off_g] = cap_e
    ub[off_g:off_c] = d_arr / gas_eff
    ub[off_c:off_d] = ch_cap
    ub[off_d:off_s] = np.minimum(dis_cap, d_arr)
    if no_dis_mask is not None:
        ub[off_d + np.where(no_dis_mask)[0]] = 0.0
    ub[off_s:n_base] = tes_mwh
    if n_dem + n_rvar > 0:
        ub[n_base:] = cap_e + 1.0

    cvec = np.zeros(n_var)
    cvec[off_e:off_g] = lin_price * price_scale
    cvec[off_g:off_c] = gas_price_fuel * price_scale
    for k, (_, rt) in enumerate(d_terms):
        cvec[off_dm + k] = rt * price_scale
    if has_r:
        rates_r = np.asarray(ratchet_spec["rates"], float)
        if n_rvar == 1:
            cvec[off_rv] = float(rates_r.sum()) * price_scale
        else:
            cvec[off_rv + 12:off_rv + 24] = rates_r * price_scale

    # Equalities: heat balance + cyclic TES
    rr = [t_idx, t_idx, t_idx, t_idx, T + t_idx, T + t_idx, T + t_idx, T + t_idx]
    cc = [off_e + t_idx, off_g + t_idx, off_c + t_idx, off_d + t_idx,
          off_s + t_idx, off_s + np.roll(t_idx, 1), off_c + t_idx, off_d + t_idx]
    vv = [cop_arr, np.full(T, gas_eff), np.full(T, -1.0), np.ones(T),
          np.ones(T), np.full(T, -retention), np.full(T, -eta_c), np.full(T, 1.0 / eta_d)]
    A_eq = coo_matrix((np.concatenate(vv), (np.concatenate(rr), np.concatenate(cc))), shape=(2 * T, n_var)).tocsc()
    b_eq = np.concatenate([d_arr, np.zeros(T)])

    # Inequalities
    ur, uc, uv, ub_list = [], [], [], []
    r0 = 0
    for k, (mask, _) in enumerate(d_terms):
        idxs = np.where(mask)[0]
        m = len(idxs)
        if m == 0:
            continue
        ur.append(r0 + np.arange(m)); uc.append(off_e + idxs); uv.append(np.ones(m))
        ur.append(r0 + np.arange(m)); uc.append(np.full(m, off_dm + k)); uv.append(np.full(m, -1.0))
        ub_list.append(np.zeros(m)); r0 += m

    if has_r:
        mo_r = ratchet_spec["month_idx"]
        masks_r = ratchet_spec.get("masks") or [(mo_r == m) for m in range(12)]
        if n_rvar == 1:
            ur.append(r0 + t_idx); uc.append(off_e + t_idx); uv.append(np.ones(T))
            ur.append(r0 + t_idx); uc.append(np.full(T, off_rv)); uv.append(np.full(T, -1.0))
            ub_list.append(np.zeros(T)); r0 += T
        else:
            p_ann = off_rv + 24
            for m in range(12):
                idxs = np.where(masks_r[m])[0]
                mm = len(idxs)
                if mm > 0:
                    ur.append(r0 + np.arange(mm)); uc.append(off_e + idxs); uv.append(np.ones(mm))
                    ur.append(r0 + np.arange(mm)); uc.append(np.full(mm, off_rv + m)); uv.append(np.full(mm, -1.0))
                    ub_list.append(np.zeros(mm)); r0 += mm
                # P_m - P_ann <= 0
                ur.append(np.array([r0, r0])); uc.append(np.array([off_rv + m, p_ann]))
                uv.append(np.array([1.0, -1.0])); ub_list.append(np.array([0.0])); r0 += 1
                # P_m - B_m <= 0
                ur.append(np.array([r0, r0])); uc.append(np.array([off_rv + m, off_rv + 12 + m]))
                uv.append(np.array([1.0, -1.0])); ub_list.append(np.array([0.0])); r0 += 1
                # r * P_ann - B_m <= 0
                ur.append(np.array([r0, r0])); uc.append(np.array([p_ann, off_rv + 12 + m]))
                uv.append(np.array([r_frac, -1.0])); ub_list.append(np.array([0.0])); r0 += 1

    if r0 > 0:
        A_ub = coo_matrix((np.concatenate(uv), (np.concatenate(ur), np.concatenate(uc))), shape=(r0, n_var)).tocsc()
        res = linprog(cvec, A_ub=A_ub, b_ub=np.concatenate(ub_list), A_eq=A_eq, b_eq=b_eq,
                      bounds=np.c_[lb, ub], method="highs")
    else:
        res = linprog(cvec, A_eq=A_eq, b_eq=b_eq, bounds=np.c_[lb, ub], method="highs")
    if not res.success:
        raise RuntimeError(f"HiGHS LP failed: {res.message}")

    x = res.x
    e, g, c, d, s = x[off_e:off_g], x[off_g:off_c], x[off_c:off_d], x[off_d:off_s], x[off_s:n_base]
    lp_cost = float(res.fun) / price_scale
    rebill = fsum(lin_price * e) + fsum(gas_price_fuel * g)
    for mask, rt in d_terms:
        if np.any(mask):
            rebill += float(e[mask].max()) * rt
    if has_r:
        rates_r = np.asarray(ratchet_spec["rates"], float)
        masks_r = ratchet_spec.get("masks") or [(ratchet_spec["month_idx"] == m) for m in range(12)]
        p_mo = np.array([float(e[msk].max()) if np.any(msk) else 0.0 for msk in masks_r])
        b_mo = np.maximum(p_mo, r_frac * float(p_mo.max()))
        rebill += float(fsum(rates_r * b_mo))

    err = abs(rebill - lp_cost)
    max_sim = float(np.max(np.minimum(c, d)))
    hb = float(np.max(np.abs(cop_arr * e + gas_eff * g - c + d - d_arr)))
    sb = float(np.max(np.abs(s - retention * np.roll(s, 1) - eta_c * c + d / eta_d)))
    assert err < 1.0, f"Re-bill err {err:.4f} (rebill={rebill:.2f} vs LP={lp_cost:.2f})"
    assert max_sim < 1e-5, f"max_sim={max_sim}"
    assert hb < 1e-5 and sb < 1e-5, f"hb={hb}, sb={sb}"
    return dict(
        cost=lp_cost, rebill=rebill, err=err, max_sim=max_sim, hb=hb, sb=sb,
        e=e, g=g, c=c, d=d, s=s,
        elec_mwh=float(e.sum()), gas_th_mwh=float(g.sum() * gas_eff),
        elec_th_mwh=float((cop_arr * e).sum()), peak_mw=float(e.max()),
    )


def solve_milp_floor_check(
    demand: np.ndarray, cop: float, cap_e: float, tes_mwh: float,
    lin_price: np.ndarray, gas_price_fuel: float, floor_val: float = 0.0,
    price_scale: float = 1.0, time_limit: float = 30.0,
) -> dict:
    """Exact HiGHS MILP prohibiting simultaneous charge/discharge on all <= floor_val bins."""
    T = len(demand)
    d_arr = np.asarray(demand, float)
    eta_c = eta_d = float(np.sqrt(0.95))
    ch_cap = cap_e * cop
    dis_cap = float(d_arr.max())
    neg_idx = np.where(lin_price <= floor_val)[0]
    nb = len(neg_idx)
    n_base = 5 * T
    n_var = n_base + nb
    off_e, off_g, off_c, off_d, off_s, off_b = 0, T, 2 * T, 3 * T, 4 * T, n_base
    t_idx = np.arange(T)

    lb = np.zeros(n_var)
    ub = np.full(n_var, np.inf)
    ub[off_e:off_g] = cap_e
    ub[off_g:off_c] = d_arr / GAS_EFF_LHV
    ub[off_c:off_d] = ch_cap
    ub[off_d:off_s] = np.minimum(dis_cap, d_arr)
    ub[off_s:n_base] = tes_mwh
    if nb > 0:
        ub[off_b:] = 1.0

    cvec = np.zeros(n_var)
    cvec[off_e:off_g] = lin_price * price_scale
    cvec[off_g:off_c] = gas_price_fuel * price_scale
    integ = np.zeros(n_var, dtype=int)
    if nb > 0:
        integ[off_b:] = 1

    rr = [t_idx, t_idx, t_idx, t_idx, T + t_idx, T + t_idx, T + t_idx, T + t_idx]
    cc = [off_e + t_idx, off_g + t_idx, off_c + t_idx, off_d + t_idx,
          off_s + t_idx, off_s + np.roll(t_idx, 1), off_c + t_idx, off_d + t_idx]
    vv = [np.full(T, cop), np.full(T, GAS_EFF_LHV), np.full(T, -1.0), np.ones(T),
          np.ones(T), np.full(T, -TES_RET), np.full(T, -eta_c), np.full(T, 1.0 / eta_d)]
    A_eq = coo_matrix((np.concatenate(vv), (np.concatenate(rr), np.concatenate(cc))), shape=(2 * T, n_var)).tocsc()
    cons = [LinearConstraint(A_eq, np.concatenate([d_arr, np.zeros(T)]), np.concatenate([d_arr, np.zeros(T)]))]
    if nb > 0:
        er, ec, ev, eb = [], [], [], []
        r0 = 0
        for j, t in enumerate(neg_idx):
            er.extend([r0, r0]); ec.extend([off_c + t, off_b + j]); ev.extend([1.0, -ch_cap]); eb.append(0.0); r0 += 1
            d_hi = min(dis_cap, float(d_arr[t]))
            er.extend([r0, r0]); ec.extend([off_d + t, off_b + j]); ev.extend([1.0, d_hi]); eb.append(d_hi); r0 += 1
        cons.append(LinearConstraint(coo_matrix((ev, (er, ec)), shape=(r0, n_var)).tocsc(), -np.inf, np.array(eb)))

    res = milp(c=cvec, integrality=integ, bounds=Bounds(lb, ub), constraints=cons,
               options={"mip_rel_gap": 1e-4, "time_limit": time_limit})
    if res.x is None:
        raise RuntimeError(f"MILP failed: {res.message}")
    c_a, d_a = res.x[off_c:off_d], res.x[off_d:off_s]
    max_sim = float(np.max(np.minimum(c_a, d_a)))
    neg_dis = float(d_a[neg_idx].sum()) if nb > 0 else 0.0
    assert max_sim < 1e-5, f"MILP sim={max_sim}"
    return dict(cost=float(res.fun) / price_scale, n_bin=nb, neg_dis=neg_dis, max_sim=max_sim,
                gap=float(getattr(res, "mip_gap", 0.0) or 0.0))


def load_temp_json(path: str | Path, tz_out, year: int = 2025, start_dt: datetime | None = None, n_hours: int = 8760) -> tuple[np.ndarray, str]:
    """Load Open-Meteo ERA5 hourly 2 m temperature aligned to exact UTC->local timestamps."""
    raw = json.loads(Path(path).read_text())
    h = raw["hourly"]
    off_s = int(raw.get("utc_offset_seconds", 0))
    tmap = {}
    for ts, v in zip(h["time"], h["temperature_2m"]):
        dt_utc = datetime.fromisoformat(ts).replace(tzinfo=timezone.utc) - timedelta(seconds=off_s)
        tmap[dt_utc] = float(v)
    if start_dt is None:
        start_utc = datetime(year, 1, 1, 0, 0, tzinfo=tz_out).astimezone(timezone.utc)
    else:
        start_utc = start_dt.astimezone(timezone.utc)
    vals = np.array([tmap[start_utc + timedelta(hours=i)] for i in range(n_hours)], float)
    assert not np.isnan(vals).any(), f"NaN in {path}"
    return vals, sha12(path)


def fit_simple_mefs(price: np.ndarray, co2: np.ndarray, fos: np.ndarray, nl: np.ndarray, avg_ci: np.ndarray,
                    bins: tuple[tuple[str, float, float], ...]) -> tuple[np.ndarray, np.ndarray]:
    """First-difference OLS-with-intercept price-bin MEF returning (mef_foss, mef_dnl)."""
    dp, dco2, dfos, dnl = price[1:], np.diff(co2), np.diff(fos), np.diff(nl)
    g_fos = max(0.0, float(np.polyfit(dfos, dco2, 1)[0]))
    g_nl = max(0.0, float(np.polyfit(dnl, dco2, 1)[0]))
    mf, mn = np.empty(len(price)), np.empty(len(price))
    for i, (_, lo, hi) in enumerate(bins):
        md = (dp <= hi) if i == 0 else ((dp > lo) & (dp <= hi))
        ml = (price <= hi) if i == 0 else ((price > lo) & (price <= hi))
        sf = float(np.polyfit(dfos[md], dco2[md], 1)[0]) if (md.sum() >= 25 and np.std(dfos[md]) > 1.0) else g_fos
        sn = float(np.polyfit(dnl[md], dco2[md], 1)[0]) if (md.sum() >= 25 and np.std(dnl[md]) > 1.0) else g_nl
        mf[ml] = max(0.0, sf)
        mn[ml] = max(0.0, sn)
    return mf, mn


def load_all_grids() -> tuple[dict[str, dict], list[tuple[str, str]]]:
    """Load all 10 non-EU grids strictly from verified read-only local caches."""
    shas = []
    grids = {}

    # Shared EIA-930 2025 files
    eia_dir = Path("/tmp/rgw_heat/us_spp_nyiso/eia")
    for fn in ("EIA930_BALANCE_2025_Jan_Jun.csv", "EIA930_BALANCE_2025_Jul_Dec.csv"):
        p = eia_dir / fn
        s = sha12(p)
        assert s == usn.EXPECTED_SHA[fn], f"SHA mismatch {fn}: {s}"
        shas.append((fn, s))

    # --- 1 & 2. ERCOT HB_WEST & HB_HOU (USD, 2025, 8,760 CST hrs) ---
    er_dir = Path("/tmp/rgw_ercot")
    rtm_p = er_dir / "RTMLZHBSPP_2025.csv"
    rtm25 = erd.load_rtm_15min(rtm_p, 2025)
    shas.append(("RTMLZHBSPP_2025.csv", sha12(rtm_p)))
    rtm23 = erd.load_rtm_15min(er_dir / "RTMLZHBSPP_2023.csv", 2023)
    sced23 = erd.load_sced_curt_2023(er_dir)
    # Hub-local SPP <= 0 absorption fractions from 2023 15-min SCED (matching ERCOT.md §1)
    f1k_west = float(np.minimum(sced23["west_pan"][rtm23["HB_WEST"] <= 0.0] / 1000.0, 1.0).mean())
    f1k_hou = float(np.minimum(sced23["non_west"][rtm23["HB_HOUSTON"] <= 0.0] / 1000.0, 1.0).mean())

    eia_er = usn.load_eia_ba(eia_dir, "ERCO")
    # Align EIA-930 ERCO (EST) -> CST by shifting +1h? Check timestamps:
    # START_EST = 2025-01-01 00:00 EST = 2024-12-31 23:00 CST.
    # For ERCOT CST hours 0..8759, pull index h_est = h_cst + 1 (last hour wraps/repeats last valid).
    def est_to_cst(a):
        out = np.empty_like(a)
        out[:-1] = a[1:]
        out[-1] = a[-1]
        return out
    er_dem = est_to_cst(eia_er["dem"])
    er_wnd = est_to_cst(eia_er["wind"])
    er_sol = est_to_cst(eia_er["sol"])
    er_gas = est_to_cst(eia_er["gas"])
    er_col = est_to_cst(eia_er["coal"])
    er_oil = est_to_cst(eia_er["oil"])
    er_nuc = est_to_cst(eia_er["nuc"])
    er_hyd = est_to_cst(eia_er["hyd"])
    er_fos = er_gas + er_col + er_oil
    er_gen = er_fos + er_nuc + er_hyd + er_wnd + er_sol
    er_co2 = er_gas * 400.0 + er_col * 950.0 + er_oil * 750.0
    er_avg = er_co2 / np.maximum(er_gen, 1.0)
    er_nl = er_dem - er_wnd - er_sol - er_nuc

    # 2025 ERCOT CST months/local hours & 4CP (Jun-Sep monthly system peak from EIA-930 ERCO)
    t0_cst = datetime(2025, 1, 1, 0, 0, tzinfo=CST)
    dt_er = [(t0_cst + timedelta(hours=h)).astimezone(CT) for h in range(8760)]
    mo_er = np.array([d.month - 1 for d in dt_er], int)
    hr_er = np.array([d.hour for d in dt_er], int)
    er_4cp_hrs = [int(np.flatnonzero(mo_er == m)[np.argmax(er_dem[mo_er == m])]) for m in (5, 6, 7, 8)]
    # Realistic 80-hour 4CP alert window: top 5 peak-load days per Jun-Sep month x 15:00-19:00 CDT
    er_80h = np.zeros(8760, dtype=bool)
    days_er = np.array([d.date() for d in dt_er])
    for m in (5, 6, 7, 8):
        mdays = sorted({days_er[i] for i in range(8760) if mo_er[i] == m})
        top5 = sorted(mdays, key=lambda dd: float(er_dem[days_er == dd].max()), reverse=True)[:5]
        for dd in top5:
            er_80h |= (days_er == dd) & (hr_er >= 15) & (hr_er < 19)
    assert all(er_80h[h] for h in er_4cp_hrs), "ERCOT 80h alert missed a 4CP hour!"
    er_gas_th = TX_GAS_MCF_2025 / (1.037 / 3.4121416) / 0.81
    er_bins = (("<=0", -1e9, 0.0), ("0-25", 0.0, 25.0), ("25-50", 25.0, 50.0), (">50", 50.0, 1e9))

    for gname, hub, efn, f1k in (
        ("ERCOT HB_WEST", "HB_WEST", "era5_west_tx_midland_2024_2025.json", f1k_west),
        ("ERCOT HB_HOU", "HB_HOUSTON", "era5_houston_2024_2025.json", f1k_hou),
    ):
        sp_h = rtm25[hub].reshape(-1, 4).mean(axis=1)
        temp, tsha = load_temp_json(er_dir / efn, CST, year=2025)
        shas.append((efn, tsha))
        mf, mn = fit_simple_mefs(sp_h, er_co2, er_fos, er_nl, er_avg, er_bins)
        curt1k = np.where(sp_h <= 0.0, mf * (1.0 - f1k), mf)
        r_4cp_yr = erd.ONCOR_TRANS_4CP * 12.0
        r_dist_mo = erd.ONCOR_TRANS_DIST
        r_ref = (r_4cp_yr + 12.0 * r_dist_mo) * BASE_MW_E
        cp_lin = np.zeros(8760)
        for h in er_4cp_hrs:
            cp_lin[h] = r_4cp_yr / 4.0
        # 80h alert variant (strictly cap on er_80h at exact 4CP rate!)
        grids[gname] = dict(
            cur="USD", price=sp_h, temp=temp, nl=er_nl, mo=mo_er, floor_val=0.0, price_scale=1.0,
            tax_mwh=0.0, gas_th=er_gas_th, gas_ef_th=usn.GAS_EF_MWH_TH,
            avg_ci=er_avg, foss=mf, mef_phys=curt1k, phys_lbl=f"Curt1k(f={f1k:.3f})",
            curt_arr=curt1k, curt_nl=np.where(sp_h <= 0.0, mn * (1.0 - f1k), mn),
            legacy_lbl="Oncor4CP+80r", r_ref=r_ref,
            legacy=dict(vol_net=cp_lin, dem_terms=None,
                        ratchet_spec=dict(month_idx=mo_er, rates=np.full(12, r_dist_mo), r=0.80),
                        sc_mask=np.array([i in er_4cp_hrs for i in range(8760)], bool)),
            cp_variants=[
                ("4CP_80h_alert", dict(vol_net=np.zeros(8760), dem_terms=[(er_80h, r_4cp_yr)],
                                       ratchet_spec=dict(month_idx=mo_er, rates=np.full(12, r_dist_mo), r=0.80),
                                       fixed_yr=0.0, sc_mask=er_80h, tax_mwh=0.0, cal_err=0.0)),
            ],
            milp_check=(gname == "ERCOT HB_WEST"),
        )

    # --- 3. ISO-NE .Z.NEMASSBOST (USD, 2025, 8,760 EST hrs) ---
    is_p = Path("/tmp/rgw_heat/ca_isone/isone/isone_rt_2025.csv")
    is_rt, _, _ = cid.load_isone_csv(is_p)
    shas.append(("isone_rt_2025.csv", sha12(is_p)))
    eia_is = usn.load_eia_ba(eia_dir, "ISNE")
    is_fos = eia_is["gas"] + eia_is["coal"] + eia_is["oil"]
    is_gen = is_fos + eia_is["nuc"] + eia_is["hyd"] + eia_is["wind"] + eia_is["sol"]
    is_co2 = eia_is["gas"] * 400.0 + eia_is["coal"] * 950.0 + eia_is["oil"] * 750.0
    is_avg = is_co2 / np.maximum(is_gen, 1.0)
    is_nl = eia_is["dem"] - eia_is["wind"] - eia_is["sol"] - eia_is["nuc"]
    p_bos = is_rt[".Z.NEMASSBOST"]
    t_bos, s_bos = load_temp_json("/tmp/rgw_heat/ca_isone/era5/era5_boston_2024_2025.json", EST, year=2025)
    shas.append(("era5_boston_2024_2025.json", s_bos))
    is_bins = (("<=0", -1e9, 0.0), ("0-35", 0.0, 35.0), ("35-75", 35.0, 75.0), (">75", 75.0, 1e9))
    is_mf, is_mn = fit_simple_mefs(p_bos, is_co2, is_fos, is_nl, is_avg, is_bins)
    mo_est = np.array([(datetime(2025, 1, 1, 0, 0, tzinfo=EST) + timedelta(hours=h)).astimezone(NY_TZ).month - 1 for h in range(8760)], int)
    is_gas_th = cid.MA_GAS_MCF_2025 / (cid.MA_GAS_MMBTU_MCF / 3.4121416) / 0.81
    r_ref_is = (12.0 * cid.EV_G3_TOT_MW_MO + cid.ISONE_FCA16_SENE) * BASE_MW_E
    is_fca40 = np.zeros(8760, dtype=bool)
    is_fca40[np.argsort(eia_is["dem"])[-40:]] = True
    grids["ISO-NE BOS"] = dict(
        cur="USD", price=p_bos, temp=t_bos, nl=is_nl, mo=mo_est, floor_val=0.0, price_scale=1.0,
        tax_mwh=0.0, gas_th=is_gas_th, gas_ef_th=usn.GAS_EF_MWH_TH,
        avg_ci=is_avg, foss=is_mf, mef_phys=is_mn, phys_lbl="dNL",
        curt_arr=is_mn, curt_nl=is_mn,
        legacy_lbl="EvG3+FCA16", r_ref=r_ref_is,
        legacy=dict(vol_net=np.zeros(8760),
                    dem_terms=[(mo_est == m, cid.EV_G3_TOT_MW_MO) for m in range(12)] + [(is_fca40, cid.ISONE_FCA16_SENE)],
                    sc_mask=is_fca40),
        cp_variants=[
            ("FCA16_40h_only", dict(vol_net=np.zeros(8760), dem_terms=[(is_fca40, r_ref_is / BASE_MW_E)],
                                    fixed_yr=0.0, sc_mask=is_fca40, tax_mwh=0.0, cal_err=0.0)),
        ],
        milp_check=True,
    )

    # --- 4. NYISO N.Y.C. (USD, 2025, 8,760 EST hrs, measured EPA CAMPD NY CEMS!) ---
    us_dir = Path("/tmp/rgw_heat/us_spp_nyiso")
    cems_ny = usn.load_cems_group([us_dir / "cems/emissions-hourly-2025-ny.csv"], {"NY": 0})
    shas.append(("emissions-hourly-2025-ny.csv", sha12(us_dir / "cems/emissions-hourly-2025-ny.csv")))
    ny_da, _ = usn.load_nyiso_da(us_dir / "nyiso", 2025, zones=("N.Y.C.",))
    ny_rt, _, _, _, _ = usn.load_nyiso_rt_hourly(us_dir / "nyiso", da_fallback=ny_da, zones=("N.Y.C.",))
    ny_fm, _, ny_load, _, _ = usn.load_nyiso_fuel_and_load(us_dir / "nyiso")
    ny_fos = ny_fm["Natural Gas"] + ny_fm["Dual Fuel"] + ny_fm["Other Fossil Fuels"]
    ny_gen = sum(ny_fm.values())
    ny_co2 = (ny_fm["Natural Gas"] + ny_fm["Dual Fuel"]) * cems_ny["mean_ci"] + ny_fm["Other Fossil Fuels"] * usn.EF_OIL_NET
    ny_avg = ny_co2 / ny_gen
    ny_nl = ny_load - ny_fm["Wind"] - ny_fm["Nuclear"] - ny_fm["Other Renewables"]
    ny_mef = usn.fit_price_bin_mef(ny_rt["N.Y.C."], ny_co2, ny_fos, ny_nl, cems_ny["chg"], cems_ny["lvl"], ny_avg)
    t_nyc, s_nyc = load_temp_json(us_dir / "era5/era5_nyc.json", EST, year=2025)
    shas.append(("era5_nyc.json", s_nyc))
    ny_gas_th = usn.GAS_MCF["NY"] / usn.MWH_HHV_PER_MCF / 0.81
    ce_rates = np.array([usn.CONED_LT_SUM if m in (5, 6, 7, 8) else usn.CONED_LT_WIN for m in range(12)])
    r_ref_ny = float((ce_rates.sum() + 8760.0 * usn.CONED_VOL_DEL) * BASE_MW_E)
    ny_1cp = int(np.argmax(ny_load))
    ny_1cp_m = np.zeros(8760, bool); ny_1cp_m[ny_1cp] = True
    grids["NYISO NYC"] = dict(
        cur="USD", price=ny_rt["N.Y.C."], temp=t_nyc, nl=ny_nl, mo=mo_est, floor_val=0.0, price_scale=1.0,
        tax_mwh=0.0, gas_th=ny_gas_th, gas_ef_th=usn.GAS_EF_MWH_TH,
        avg_ci=ny_avg, foss=ny_mef["cems_chg"], mef_phys=ny_mef["curt_nl"], phys_lbl="CurtNL(NY)",
        curt_arr=ny_mef["curt_nl"], curt_nl=ny_mef["curt_nl"],
        legacy_lbl="ConEd_SC9_LT", r_ref=r_ref_ny,
        legacy=dict(vol_net=np.full(8760, usn.CONED_VOL_DEL),
                    dem_terms=[(mo_est == m, float(ce_rates[m])) for m in range(12)],
                    sc_mask=None),
        cp_variants=[
            ("NYISO_1CP_cal", dict(vol_net=np.zeros(8760), dem_terms=[(ny_1cp_m, r_ref_ny / BASE_MW_E)],
                                   fixed_yr=0.0, sc_mask=ny_1cp_m, tax_mwh=0.0, cal_err=0.0)),
        ],
        milp_check=False,
    )

    # --- 5. MISO MEC.ALTW (USD, 2025, 8,760 EST hrs, measured EPA CAMPD MN+IA CEMS!) ---
    cems_mi = usn.load_cems_group([us_dir / "cems/emissions-hourly-2025-mn.csv",
                                   us_dir / "cems/emissions-hourly-2025-ia.csv"], {"MN": 1, "IA": 1})
    shas.append(("emissions-hourly-2025-mn.csv", sha12(us_dir / "cems/emissions-hourly-2025-mn.csv")))
    shas.append(("emissions-hourly-2025-ia.csv", sha12(us_dir / "cems/emissions-hourly-2025-ia.csv")))
    mi_rt = usn.load_miso_csv(us_dir / "miso_rt_hubs_2025.csv", "node")
    shas.append(("miso_rt_hubs_2025.csv", sha12(us_dir / "miso_rt_hubs_2025.csv")))
    eia_mi = usn.load_eia_ba(eia_dir, "MISO")
    mi_fos = eia_mi["coal"] + eia_mi["gas"] + eia_mi["oil"]
    mi_gen = mi_fos + eia_mi["nuc"] + eia_mi["hyd"] + eia_mi["wind"] + eia_mi["sol"]
    mi_co2 = eia_mi["coal"] * usn.EF_COAL_NET + eia_mi["gas"] * usn.EF_GAS_NET + eia_mi["oil"] * usn.EF_OIL_NET
    mi_avg = mi_co2 / np.maximum(mi_gen, 1.0)
    mi_nl = eia_mi["dem"] - eia_mi["wind"] - eia_mi["sol"] - eia_mi["nuc"]
    mi_mef = usn.fit_price_bin_mef(mi_rt["MEC.ALTW"], mi_co2, mi_fos, mi_nl, cems_mi["chg"], cems_mi["lvl"], mi_avg)
    t_msp, s_msp = load_temp_json(us_dir / "era5/era5_minneapolis.json", EST, year=2025)
    shas.append(("era5_minneapolis.json", s_msp))
    mi_gas_th = usn.GAS_MCF["MN"] / usn.MWH_HHV_PER_MCF / 0.81  # $26.93/MWh_th (IA $6.47/Mcf within 2.4%)
    xc_rates = np.array([usn.XCEL_A14_SUM if m in (5, 6, 7, 8) else usn.XCEL_A14_WIN for m in range(12)])
    r_ref_mi = float(xc_rates.sum() * BASE_MW_E)
    mi_12cp = [int(np.flatnonzero(mo_est == m)[np.argmax(eia_mi["dem"][mo_est == m])]) for m in range(12)]
    mi_12cp_m = np.zeros(8760, bool); mi_12cp_m[mi_12cp] = True
    mi_12cp_lin = np.zeros(8760)
    for h in mi_12cp:
        mi_12cp_lin[h] = (r_ref_mi / BASE_MW_E) / 12.0
    grids["MISO MEC.ALTW"] = dict(
        cur="USD", price=mi_rt["MEC.ALTW"], temp=t_msp, nl=mi_nl, mo=mo_est, floor_val=0.0, price_scale=1.0,
        tax_mwh=0.0, gas_th=mi_gas_th, gas_ef_th=usn.GAS_EF_MWH_TH,
        avg_ci=mi_avg, foss=mi_mef["cems_chg"], mef_phys=mi_mef["curt_nl"], phys_lbl="CurtNL(MN+IA)",
        curt_arr=mi_mef["curt_nl"], curt_nl=mi_mef["curt_nl"],
        legacy_lbl="XcelA14_50r", r_ref=r_ref_mi,
        legacy=dict(vol_net=np.zeros(8760), dem_terms=None,
                    ratchet_spec=dict(month_idx=mo_est, rates=xc_rates, r=0.50),
                    sc_mask=None),
        cp_variants=[
            ("MISO_12CP_cal", dict(vol_net=mi_12cp_lin, dem_terms=None, fixed_yr=0.0,
                                   sc_mask=mi_12cp_m, tax_mwh=0.0, cal_err=0.0)),
        ],
        milp_check=False,
    )

    # --- 6 & 7. AU SA1 & VIC1 (AUD ex-GST, 2025, 8,760 AEST hrs) ---
    au_dir = Path("workspace/agy/industrial-heat/au")
    z = np.load(au_dir / "nem_cache.npz")
    shas.append(("nem_cache.npz", sha12(au_dir / "nem_cache.npz")))
    regs = [str(x) for x in z["regs"]]
    cats = [str(x) for x in z["cats"]]
    ci_au = {c: i for i, c in enumerate(cats)}
    t0_aest = datetime(2025, 1, 1, 0, 0, tzinfo=aud.AEST)
    dts_utc_au = [(t0_aest + timedelta(hours=h)).astimezone(timezone.utc) for h in range(8760)]
    au_gas_th = aud.GAS_PRICE_HHV / aud.GAS_EFF_HHV  # AUD 66.67/MWh_th

    for reg, city, leg_lbl in (("SA1", "adelaide", "SAPN_LBAD"), ("VIC1", "melbourne", "Citi_CLLV1")):
        ri = regs.index(reg)
        rrp5 = z["y25_rrp"][ri].astype(float)
        dem5 = z["y25_dem"][ri].astype(float)
        ni5 = z["y25_net_int"][ri].astype(float)
        sc5 = np.maximum(0.0, z["y25_ss_sol_u"][ri] - z["y25_ss_sol_c"][ri]).astype(float)
        wc5 = np.maximum(0.0, z["y25_ss_wnd_u"][ri] - z["y25_ss_wnd_c"][ri]).astype(float)
        rrp_h = rrp5.reshape(-1, 12).mean(axis=1)
        dem_h = dem5.reshape(-1, 12).mean(axis=1)
        ni_h = ni5.reshape(-1, 12).mean(axis=1)
        curt_h = (sc5 + wc5).reshape(-1, 12).mean(axis=1)
        fh = z["y25_fuel_h"][ri].astype(float)
        mefs_au, _, _ = aud.build_region_mefs(reg, rrp_h, dem_h, ni_h, curt_h, fh, cats)
        nl_au = dem_h - fh[ci_au["wind"]] - fh[ci_au["solar"]]
        t_au, sha_t = aud.load_era5(str(au_dir), city, dts_utc_au)
        shas.append((f"era5_au_{city}_2024_2025.json", sha_t))
        dt_loc = [d.astimezone(aud.TZ_MAP[reg]) for d in dts_utc_au]
        wd = np.array([d.weekday() < 5 for d in dt_loc])
        hr = np.array([d.hour for d in dt_loc])
        mo = np.array([d.month - 1 for d in dt_loc], int)
        if reg == "SA1":
            is_pk_e = wd & (hr >= 7) & (hr < 21)
            is_pk_d = np.isin(mo + 1, [11, 12, 1, 2, 3]) & (hr >= 17) & (hr < 21)
            lbad_e = np.where(is_pk_e, aud.SAPN_PEAK_ENE, aud.SAPN_OFFP_ENE)
            all_h = np.ones(8760, bool)
            r_ref_au = (fsum(lbad_e * BASE_MW_E) + (aud.SAPN_PEAK_DEM_MW + aud.SAPN_ANYTIME_DEM_MW) * BASE_MW_E)
            leg_au = dict(vol_net=lbad_e, dem_terms=[(is_pk_d, aud.SAPN_PEAK_DEM_MW), (all_h, aud.SAPN_ANYTIME_DEM_MW)],
                          sc_mask=is_pk_d)
        else:
            roll_m = wd & (hr >= 7) & (hr < 19)
            sum_m = np.isin(mo + 1, [12, 1, 2, 3]) & wd & (hr >= 13) & (hr < 16)
            r_ref_au = (aud.CITI_ROLL_DEM_MW_YR + 4.0 * aud.CITI_SUM_INC_MW_MO) * BASE_MW_E
            leg_au = dict(vol_net=np.zeros(8760),
                          dem_terms=[(roll_m, aud.CITI_ROLL_DEM_MW_YR)] + [(sum_m & (mo == m), aud.CITI_SUM_INC_MW_MO) for m in (11, 0, 1, 2)],
                          sc_mask=roll_m)
        grids[f"AU {reg}"] = dict(
            cur="AUD", price=rrp_h, temp=t_au, nl=nl_au, mo=mo, floor_val=0.0, price_scale=1.0,
            tax_mwh=aud.ENV_FEE_MWH, gas_th=au_gas_th, gas_ef_th=aud.GAS_EF_TH,
            avg_ci=mefs_au["AvgCI"], foss=mefs_au["Foss"], mef_phys=mefs_au["Curt1000"], phys_lbl="Curt1000",
            curt_arr=mefs_au["Curt1000"], curt_nl=mefs_au["CurtNL"],
            legacy_lbl=leg_lbl, r_ref=r_ref_au, legacy=leg_au, cp_variants=[],
            milp_check=True,
        )

    # --- 8 & 9. JP Kyushu & JP Tokyo (JPY ex-10% tax, FY2025, 8,760 JST hrs) ---
    jp_dir = Path("/tmp/rgw_heat/jp")
    jepx, _ = jpd.load_jepx_all(jp_dir)
    shas.append(("spot_summary_2025.csv", sha12(jp_dir / "spot_summary_2025.csv")))
    ky_tso, ky_h = jpd.load_direct_tso(jp_dir / "raw/kyushu", interval_end=True, flip_interc=True)
    tk_tso, tk_h = jpd.load_jp_mirror(jp_dir / "raw/japanesepower/TokyoHalfHourlyData.csv")
    shas.append(("kyushu_tso_dir", ky_h[1][:12]))
    shas.append(("TokyoHalfHourlyData.csv", tk_h[1][:12]))
    t0_jp = datetime(2025, 4, 1)
    for area, tso_d, efn, basic85, td_vol, leg_lbl in (
        ("Kyushu", ky_tso, "era5_fukuoka_2024_2026.json", jpd.KYUDEN_TD_HV_BASIC_85, jpd.KYUDEN_TD_HV_VOL, "Kyuden_TD_HV"),
        ("Tokyo", tk_tso, "era5_tokyo_2024_2026.json", jpd.TEPCO_PG_HV_BASIC_85, jpd.TEPCO_PG_HV_VOL, "TEPCO_PG_HV"),
    ):
        _, ah = jpd.build_window(tso_d, jepx, area, t0_jp)
        mh = jpd.fit_empirical_mefs(ah)
        t_jp, s_jp = load_temp_json(jp_dir / efn, JST, start_dt=datetime(2025, 4, 1, 0, 0, tzinfo=JST), n_hours=8760)
        shas.append((efn, s_jp))
        basic_mo = basic85 * jpd.PF_100_MULT  # PF=100% discount 0.85x
        r_ref_jp = (12.0 * basic_mo + 8760.0 * td_vol) * BASE_MW_E
        grids[f"JP {area}"] = dict(
            cur="JPY", price=ah["price"], temp=t_jp, nl=ah["nl_flex"], mo=ah["month"], floor_val=10.01, price_scale=1e-3,
            tax_mwh=jpd.RE_LEVY_FY25, gas_th=jpd.GAS_MWH_TH_BASE, gas_ef_th=jpd.GAS_EF_MWH_TH_MOEJ,
            avg_ci=ah["avgci"], foss=mh["foss"], mef_phys=mh["curt1000"], phys_lbl="Curt1000",
            curt_arr=mh["curt1000"], curt_nl=mh["curt_nl"],
            legacy_lbl=leg_lbl, r_ref=r_ref_jp,
            legacy=dict(vol_net=np.full(8760, td_vol), dem_terms=None,
                        ratchet_spec=dict(month_idx=ah["month"], rates=np.full(12, basic_mo), r=1.00),
                        sc_mask=None),
            cp_variants=[],
            milp_check=(area == "Kyushu"),
        )

    # --- 10. ON IESO 2024 (CAD ex-HST, 8,784 EST hrs, Pre-Apr-1/EPS $80 vs Post-Apr-1 0 c/m3) ---
    on24 = cid.load_ieso_year(2024)
    shas.append(("PUB_PriceHOEPPredispOR_2024.csv", sha12("/tmp/rgw_heat/ca_isone/ieso/PUB_PriceHOEPPredispOR_2024.csv")))
    shas.append(("PUB_GenOutputbyFuelHourly_2024.xml", sha12("/tmp/rgw_heat/ca_isone/ieso/PUB_GenOutputbyFuelHourly_2024.xml")))
    t_on, s_on = load_temp_json("/tmp/rgw_heat/ca_isone/era5/era5_toronto_2024.json", EST, year=2024, n_hours=len(on24["hoep"]))
    shas.append(("era5_toronto_2024.json", s_on))
    on_bins = (("<=0", -1e9, 0.0), ("0-30", 0.0, 30.0), ("30-60", 30.0, 60.0), (">60", 60.0, 1e9))
    on_mf, on_mn = fit_simple_mefs(on24["hoep"], on24["co2"], on24["gen"]["GAS"], on24["nl"], on24["avg_ci"], on_bins)
    # Official distinct-day top-5 peak hours (2024 ICI rule)
    d_str = [k[0] for k in on24["keys"]]
    day_peak = {}
    for i, ds in enumerate(d_str):
        if ds not in day_peak or on24["on_dem"][i] > on24["on_dem"][day_peak[ds]]:
            day_peak[ds] = i
    cp5_hrs = [i for _, i in sorted(((on24["on_dem"][i], i) for i in day_peak.values()), reverse=True)[:5]]
    cp5_m = np.zeros(len(on24["hoep"]), bool); cp5_m[cp5_hrs] = True
    rate_5cp_24 = cid.ON_GA_POOL_2024 * 5.0 / float(on24["on_dem"][cp5_hrs].sum())  # CAD 344,425/MW-yr
    th_ncp_mo = cid.TH_DIST_MW_MO + cid.TH_RTSR_CONN_MW_MO
    cp5_lin = np.zeros(len(on24["hoep"]))
    for h in cp5_hrs:
        cp5_lin[h] = rate_5cp_24 / 5.0
    r_ref_on = (rate_5cp_24 + 12.0 * th_ncp_mo + len(on24["hoep"]) * cid.TH_RTSR_NET_MWH) * BASE_MW_E

    for gname, g_th in (("ON IESO PreApr", cid.ON_GAS_PRE_APR), ("ON IESO PostApr", cid.ON_GAS_POST_APR)):
        grids[gname] = dict(
            cur="CAD", price=on24["hoep"], temp=t_on, nl=on24["nl"], mo=on24["mo"], floor_val=0.0, price_scale=1.0,
            tax_mwh=0.0, gas_th=g_th, gas_ef_th=cid.ON_GAS_EF_MWH_TH,
            avg_ci=on24["avg_ci"], foss=on_mf, mef_phys=on_mn, phys_lbl="dNL",
            curt_arr=on_mn, curt_nl=on_mn,
            legacy_lbl="5CP+TH_GS", r_ref=r_ref_on,
            legacy=dict(vol_net=cp5_lin + cid.TH_RTSR_NET_MWH,
                        dem_terms=[(on24["mo"] == m, th_ncp_mo) for m in range(12)],
                        sc_mask=cp5_m),
            cp_variants=[
                ("5CP_only_cal", dict(vol_net=np.array([r_ref_on / BASE_MW_E / 5.0 if i in cp5_hrs else 0.0 for i in range(len(on24["hoep"]))]),
                                      dem_terms=None, fixed_yr=0.0, sc_mask=cp5_m, tax_mwh=0.0, cal_err=0.0)),
            ],
            milp_check=(gname == "ON IESO PreApr"),
        )

    # Precompute top-200 net-load scarcity mask & cheapest-20% net-load mask per grid
    for g in grids.values():
        T = len(g["price"])
        sc = np.zeros(T, bool); sc[np.argsort(g["nl"])[-200:]] = True
        g["nl_sc"] = sc
        nl20 = np.zeros(T, bool); nl20[np.argsort(g["nl"])[:int(round(0.20 * T))]] = True
        g["nl20_mask"] = nl20
        # Check whether floor overlaps top200_nl (asserted cleanly or disclosed)
        g["n_floor_sc_ov"] = int(((g["price"] <= g["floor_val"]) & sc).sum())
    return grids, shas


def make_design(g: dict, kind: str, cap_e: float = 0.0, basis_b: bool = False) -> dict:
    T = len(g["price"])
    tax = g["tax_mwh"]
    r_ref = g["r_ref"]
    sc = g["nl_sc"]
    mo = g["mo"]
    base_e = np.full(T, BASE_MW_E)

    if kind == "spot":
        return dict(vol_net=np.zeros(T), dem_terms=None, ratchet_spec=None, fixed_yr=0.0, sc_mask=None, tax_mwh=tax, cal_err=0.0)
    if kind == "legacy":
        lg = g["legacy"]
        return dict(vol_net=lg["vol_net"], dem_terms=lg.get("dem_terms"), ratchet_spec=lg.get("ratchet_spec"),
                    fixed_yr=0.0, sc_mask=lg.get("sc_mask"), tax_mwh=tax, cal_err=0.0)
    if kind.startswith("alpha_"):
        alpha = float(kind.split("_")[1])
        fixed_yr = alpha * r_ref if not basis_b else alpha * (r_ref / BASE_MW_E) * cap_e
        sc_rate = (1.0 - alpha) * r_ref / BASE_MW_E
        cal_err = abs(alpha * r_ref + sc_rate * float(base_e[sc].max()) - r_ref)
        assert cal_err < 1e-3, f"alpha cal err {cal_err}"
        dt = [(sc, sc_rate)] if sc_rate > 0.0 else None
        return dict(vol_net=np.zeros(T), dem_terms=dt, ratchet_spec=None, fixed_yr=fixed_yr,
                    sc_mask=(sc if sc_rate > 0.0 else None), tax_mwh=tax, cal_err=cal_err)
    if kind == "vol_floor_ex":
        chg = g["price"] > g["floor_val"]
        rate = r_ref / float(base_e[chg].sum())
        vol = np.where(chg, rate, 0.0)
        cal_err = abs(fsum(vol * base_e) - r_ref)
        assert cal_err < 1e-3
        return dict(vol_net=vol, dem_terms=None, ratchet_spec=None, fixed_yr=0.0, sc_mask=None, tax_mwh=tax, cal_err=cal_err)
    if kind == "vol_nl20_ex":
        chg = ~g["nl20_mask"]
        rate = r_ref / float(base_e[chg].sum())
        vol = np.where(chg, rate, 0.0)
        cal_err = abs(fsum(vol * base_e) - r_ref)
        assert cal_err < 1e-3
        return dict(vol_net=vol, dem_terms=None, ratchet_spec=None, fixed_yr=0.0, sc_mask=None, tax_mwh=tax, cal_err=cal_err)
    if kind == "ncp_mo":
        rate_mo = r_ref / (12.0 * BASE_MW_E)
        dterms = [(mo == m, rate_mo) for m in range(12)]
        cal_err = abs(sum(float(base_e[m].max()) * rt for m, rt in dterms) - r_ref)
        assert cal_err < 1e-3
        return dict(vol_net=np.zeros(T), dem_terms=dterms, ratchet_spec=None, fixed_yr=0.0, sc_mask=None, tax_mwh=tax, cal_err=cal_err)
    raise ValueError(kind)


def compute_net_fee(res: dict, des: dict, mo: np.ndarray) -> float:
    e = res["e"]
    fee = des["fixed_yr"] + fsum(des["vol_net"] * e)
    for msk, rt in des.get("dem_terms") or []:
        if np.any(msk):
            fee += float(e[msk].max()) * rt
    rs = des.get("ratchet_spec")
    if rs is not None:
        masks = rs.get("masks") or [(rs["month_idx"] == m) for m in range(12)]
        pm = np.array([float(e[msk].max()) if np.any(msk) else 0.0 for msk in masks])
        bm = np.maximum(pm, rs["r"] * float(pm.max()))
        fee += float(fsum(np.asarray(rs["rates"], float) * bm))
    return float(fee)


def solve_case(g: dict, des: dict, arch: dict, ncat: dict, conn_per_kw: float = 0.0) -> dict:
    T = len(g["price"])
    dem = np.ones(T)
    kind = arch["kind"]
    cap_e = arch["cap_e"]
    tes = arch["tes"]
    gas_on = arch["gas"]
    if kind == "hp_c25":
        cop_arr = np.full(T, 2.5)
    elif kind == "eb":
        cop_arr = np.full(T, EBOILER_ETA)
    elif kind == "hp90a":
        cop_arr = frd.lorenz_cop(g["temp"], t_sink_c=90.0, eta_l=0.42)
    elif kind == "hp120a":
        cop_arr = frd.lorenz_cop(g["temp"], t_sink_c=120.0, eta_l=0.42)
    else:
        raise ValueError(kind)

    lp = g["price"] + des["tax_mwh"] + des["vol_net"]
    sc = des["sc_mask"]
    nd = (lp <= g["floor_val"]) & (~sc if sc is not None else np.ones(T, bool))
    gas_fuel = (g["gas_th"] * GAS_EFF_LHV) if gas_on else (1e9 if g["cur"] == "JPY" else 1e6)

    res = solve_global_lp(
        demand=dem, cop=cop_arr, cap_e=cap_e, tes_mwh=tes, lin_price=lp, gas_price_fuel=gas_fuel,
        dem_terms=des.get("dem_terms"), ratchet_spec=des.get("ratchet_spec"),
        no_dis_mask=nd, price_scale=g["price_scale"],
    )
    if not gas_on:
        assert res["gas_th_mwh"] < 1e-6, f"All-electric used gas: {res['gas_th_mwh']}"
    net_fee = compute_net_fee(res, des, g["mo"])
    tot_bill = res["cost"] + des["fixed_yr"]
    decomp = fsum((g["price"] + des["tax_mwh"]) * res["e"]) + net_fee + fsum((g["gas_th"] * GAS_EFF_LHV) * res["g"])
    tol = 1.0 if g["cur"] == "JPY" else 0.05
    assert abs(decomp - tot_bill) < tol, f"Decomp mismatch {decomp:.2f} vs {tot_bill:.2f}"

    inc_cap, ann_cap, fom, vom_th = arch_fixed(arch, ncat, float(cop_arr.mean()))
    inc_mw = max(0.0, cap_e - 0.8) if kind == "eb" else 0.0
    conn_ann = inc_mw * 1000.0 * conn_per_kw * ebs.crf(WACC, CONN_LIFE)
    vom = res["gas_th_mwh"] * ncat["gas_boiler"]["vom"] + res["elec_th_mwh"] * vom_th
    lcoh = (tot_bill + ann_cap + conn_ann + fom + vom) / float(T)
    co2_avg = (fsum(g["avg_ci"] * res["e"]) + g["gas_ef_th"] * res["gas_th_mwh"]) / 1000.0
    co2_fos = (fsum(g["foss"] * res["e"]) + g["gas_ef_th"] * res["gas_th_mwh"]) / 1000.0
    co2_phy = (fsum(g["mef_phys"] * res["e"]) + g["gas_ef_th"] * res["gas_th_mwh"]) / 1000.0
    return dict(
        res=res, tot_bill=tot_bill, net_fee=net_fee, rev_pct=100.0 * net_fee / g["r_ref"],
        gsh=100.0 * res["gas_th_mwh"] / float(T), lcoh=lcoh,
        co2_avg=co2_avg, co2_fos=co2_fos, co2_phy=co2_phy,
        sc_pk=float(res["e"][g["nl_sc"]].max()), max_mw=float(res["e"].max()),
        err=res["err"], max_sim=res["max_sim"],
    )


def main():
    print("=" * 118)
    print("GLOBAL (USD, AUD, JPY, CAD) E-BOILER STEAM, REVENUE-NEUTRAL TARIFF & CONNECTION CAPEX AUDIT (ZERO FX POOLING, NO PJM)")
    print("=" * 118)

    dea = ebs.load_dea_catalog("/tmp/rgw_heat/real_load")
    grids, shas = load_all_grids()
    print("\n[0] Input SHA-256 prefixes (100% read-only local caches):")
    seen = set()
    for fn, s in shas:
        if (fn, s) not in seen:
            seen.add((fn, s))
            print(f"  {fn:<38} sha256={s}")

    # Summary table: P_e/P_g, floor hrs, CI_be, R_ref
    print("\n[1] Electricity-to-gas break-even, floor frequency, grid CI & static R_ref (0.40 MW_e flat, native currency)")
    print(f"  {'Grid':<16} {'Cur':>3} {'Hrs':>4} {'P_g_th':>8} {'P_e_thr':>8} {'P_e_mn':>8} {'<=flr':>5} {'<=thr%':>6} "
          f"{'CI_be':>5} {'AvgCI':>5} {'PhysCI':>6} {'fl∩sc':>5} {'Legacy':<12} {'R_ref/yr':>12} {'Tax/MWh':>8}")
    for nm, g in grids.items():
        T = len(g["price"])
        thr = EBOILER_ETA * g["gas_th"]
        ci_be = EBOILER_ETA * g["gas_ef_th"]
        n_flr = int((g["price"] <= g["floor_val"]).sum())
        p_thr = 100.0 * float((g["price"] + g["tax_mwh"] <= thr).mean())
        print(f"  {nm:<16} {g['cur']:>3} {T:4d} {g['gas_th']:8.2f} {thr:8.2f} {g['price'].mean():8.2f} {n_flr:5d} {p_thr:5.1f}% "
              f"{ci_be:5.1f} {g['avg_ci'].mean():5.1f} {g['mef_phys'].mean():6.1f} {g['n_floor_sc_ov']:5d} "
              f"{g['legacy_lbl']:<12} {g['r_ref']:12,.1f} {g['tax_mwh']:8.2f}")

    # Verify legacy static calibration on 0.40 MW_e flat
    max_cal = 0.0
    for nm, g in grids.items():
        T = len(g["price"])
        fake_res = dict(e=np.full(T, BASE_MW_E))
        leg_rev = compute_net_fee(fake_res, g["legacy"] | {"fixed_yr": 0.0}, g["mo"])
        err = abs(leg_rev - g["r_ref"])
        assert err < (1.0 if g["cur"] == "JPY" else 0.01), f"{nm} leg cal err {err}"
        max_cal = max(max_cal, err)
    print(f"  Static R_ref calibration max|legacy - R_ref| = {max_cal:.6f} native units")

    # Section 2: Steam competition (100-180 C) under spot, legacy, Fix50+t200, and CP variants
    print("\n[2] Steam competition (1.0 MW_th flat, 95% RTE, eta_L=0.42; native LCOH | Gas% | dAvg% | dFoss% | dPhys% | AbPhys/t)")
    steam_archs = [
        dict(label="HP90a 0.8/8",  kind="hp90a",  cap_e=0.8, tes=8.0,  gas=True),
        dict(label="HP120a 0.8/8", kind="hp120a", cap_e=0.8, tes=8.0,  gas=True),
        dict(label="E-b 1.5/8",    kind="eb",     cap_e=1.5, tes=8.0,  gas=True),
        dict(label="E-b 2.0/8",    kind="eb",     cap_e=2.0, tes=8.0,  gas=True),
        dict(label="E-b 4.0/24",   kind="eb",     cap_e=4.0, tes=24.0, gas=True),
    ]
    eb_conn_store = {}
    max_err_all, max_sim_all = 0.0, 0.0
    for nm, g in grids.items():
        T = len(g["price"])
        cur = g["cur"]
        ncat = native_cat(dea, cur, eb_mult=1.0)
        ncat15 = native_cat(dea, cur, eb_mult=1.5)
        gas_lcoh = g["gas_th"] + ncat["gas_boiler"]["vom"]
        gas_co2 = g["gas_ef_th"] * T / 1000.0
        cop90_m = float(frd.lorenz_cop(g["temp"], 90.0, 0.42).mean())
        cop120_m = float(frd.lorenz_cop(g["temp"], 120.0, 0.42).mean())
        print(f"\n  --- {nm} ({cur}, Gas LCOH={gas_lcoh:.2f}/MWh_th, GasCO2={gas_co2:.1f} t/yr, "
              f"COP90={cop90_m:.3f}, COP120={cop120_m:.3f}, Phys={g['phys_lbl']}) ---")
        regimes = [("spot", make_design(g, "spot")),
                   (g["legacy_lbl"], make_design(g, "legacy")),
                   ("Fix50+t200", make_design(g, "alpha_0.50"))]
        for vn, vd in g["cp_variants"]:
            regimes.append((vn, vd))
        for rn, des in regimes:
            print(f"    [{rn}]")
            row_map = {}
            for a in steam_archs:
                o = solve_case(g, des, a, ncat)
                max_err_all = max(max_err_all, o["err"])
                max_sim_all = max(max_sim_all, o["max_sim"])
                d_avg = 100.0 * (o["co2_avg"] - gas_co2) / gas_co2
                d_fos = 100.0 * (o["co2_fos"] - gas_co2) / gas_co2
                d_phy = 100.0 * (o["co2_phy"] - gas_co2) / gas_co2
                d_t = o["co2_phy"] - gas_co2
                ab = f"{(o['lcoh'] - gas_lcoh) * T / (-d_t):+8.0f}" if d_t < -1.0 else "     n/a"
                extra = ""
                if a["label"] == "E-b 2.0/8":
                    o15 = solve_case(g, des, a, ncat15)
                    extra = f" | 1.5xEB={o15['lcoh']:,.2f}"
                print(f"      {a['label']:<13} LCOH={o['lcoh']:9,.2f} Gas={o['gsh']:5.1f}% "
                      f"Avg={d_avg:+6.1f}% Fos={d_fos:+6.1f}% Phy={d_phy:+6.1f}% Ab={ab}{extra}")
                row_map[a["label"]] = o["lcoh"]
            if rn in ("spot", "Fix50+t200"):
                eb_conn_store[(nm, rn)] = (row_map["HP120a 0.8/8"], row_map["E-b 2.0/8"], row_map["E-b 4.0/24"])

    # Section 3: Exact dual-fuel revenue-shortfall audit across all 10 grids
    print("\n[3] Dual-fuel network-fee free-riding & revenue-neutral tariff matrix (%R_ref | scPk MW | Gas% | dPhys%)")
    rev_techs = [
        dict(label="All-el HP 0.8/8", kind="hp_c25", cap_e=0.8, tes=8.0, gas=False),
        dict(label="Hyb HP90a 0.8/8", kind="hp90a",  cap_e=0.8, tes=8.0, gas=True),
        dict(label="Hyb E-b 2.0/8",   kind="eb",     cap_e=2.0, tes=8.0, gas=True),
    ]
    designs_hdr = ("legacy", "alpha_0.00", "alpha_0.50", "alpha_0.75", "alpha_1.00", "vol_floor_ex", "vol_nl20_ex", "ncp_mo")
    for nm, g in grids.items():
        T = len(g["price"])
        cur = g["cur"]
        ncat = native_cat(dea, cur, 1.0)
        gas_co2 = g["gas_ef_th"] * T / 1000.0
        # All-electric no-TES spot CO2 baseline
        base_all = solve_case(g, make_design(g, "spot"), dict(kind="hp_c25", cap_e=0.8, tes=0.0, gas=False), ncat)["co2_phy"]
        print(f"\n  --- {nm} ({cur}, R_ref={g['r_ref']:,.1f}/yr, legacy={g['legacy_lbl']}, floor<={g['floor_val']}) ---")
        for tc in rev_techs:
            ref_co2 = base_all if not tc["gas"] else gas_co2
            parts = []
            a0_stat = None
            for dk in designs_hdr:
                des = make_design(g, dk, cap_e=tc["cap_e"], basis_b=False)
                o = solve_case(g, des, tc, ncat)
                max_err_all = max(max_err_all, o["err"])
                max_sim_all = max(max_sim_all, o["max_sim"])
                dp = 100.0 * (o["co2_phy"] - ref_co2) / ref_co2
                tag = {
                    "legacy": "Leg", "alpha_0.00": "t200", "alpha_0.50": "F50",
                    "alpha_0.75": "F75", "alpha_1.00": "F100", "vol_floor_ex": "Vflr",
                    "vol_nl20_ex": "Vnl20", "ncp_mo": "NCP",
                }[dk]
                if dk == "alpha_0.00" and tc["gas"]:
                    a0_stat = (o["gsh"], dp, o["sc_pk"])
                if dk in ("alpha_0.50", "alpha_0.75") and tc["gas"] and a0_stat is not None:
                    # Assert Basis A exact non-distortion on dual-fuel hybrids!
                    assert abs(o["gsh"] - a0_stat[0]) < 1e-3, f"{nm} {tc['label']} {dk} Gas distorted: {o['gsh']} vs {a0_stat[0]}"
                    assert abs(dp - a0_stat[1]) < 1e-2, f"{nm} {tc['label']} {dk} dPhys distorted: {dp} vs {a0_stat[1]}"
                    assert abs(o["sc_pk"] - a0_stat[2]) < 1e-4, f"{nm} {tc['label']} {dk} scPk distorted"
                if dk == "alpha_0.00":
                    parts.append(f"{tag}:{o['rev_pct']:5.1f}%/{o['sc_pk']:.2f}/{dp:+5.1f}%")
                elif dk == "alpha_1.00":
                    parts.append(f"{tag}:sc{o['sc_pk']:.2f}")
                else:
                    parts.append(f"{tag}:{o['rev_pct']:5.1f}%/{dp:+5.1f}%")
            print(f"    {tc['label']:<15} | " + " | ".join(parts))
        # Basis B per-kW_e check (alpha=0.50)
        b_eb = solve_case(g, make_design(g, "alpha_0.50", cap_e=2.0, basis_b=True), rev_techs[2], ncat)
        b_hp = solve_case(g, make_design(g, "alpha_0.50", cap_e=0.8, basis_b=True), rev_techs[1], ncat)
        a_eb = solve_case(g, make_design(g, "alpha_0.50", cap_e=2.0, basis_b=False), rev_techs[2], ncat)
        a_hp = solve_case(g, make_design(g, "alpha_0.50", cap_e=0.8, basis_b=False), rev_techs[1], ncat)
        print(f"    BasisB(a=0.50)  | E-b2.0 pay={b_eb['rev_pct']:5.1f}% LCOH {a_eb['lcoh']:,.2f}->{b_eb['lcoh']:,.2f} "
              f"| HP90a pay={b_hp['rev_pct']:5.1f}% LCOH {a_hp['lcoh']:,.2f}->{b_hp['lcoh']:,.2f}")

    # Section 4: Grid-connection CAPEX break-even (native unit per kW_e above 0.8 MW_e, 25 yr, 7% WACC)
    crf_c = ebs.crf(WACC, CONN_LIFE)
    print(f"\n[4] Grid-connection CAPEX break-even (native unit/kW_e above 0.8 MW_e, 25 yr, 7% WACC, CRF={crf_c:.6f})")
    for nm, g in grids.items():
        T = len(g["price"])
        cur = g["cur"]
        tiers = NATIVE_COST_BASIS[cur]["conn_tiers"]
        u = NATIVE_COST_BASIS[cur]["fmt_unit"]
        ncat15 = native_cat(dea, cur, eb_mult=1.5)
        for rn in ("spot", "Fix50+t200"):
            hp120, eb2, eb4 = eb_conn_store[(nm, rn)]
            be2 = (hp120 - eb2) * T / (1.2 * 1000.0 * crf_c)
            be4 = (hp120 - eb4) * T / (3.2 * 1000.0 * crf_c)
            # Also 1.5x EB CAPEX break-even check on E-b 2.0/8
            des = make_design(g, "spot" if rn == "spot" else "alpha_0.50")
            eb2_15 = solve_case(g, des, dict(kind="eb", cap_e=2.0, tes=8.0, gas=True), ncat15)["lcoh"]
            be2_15 = (hp120 - eb2_15) * T / (1.2 * 1000.0 * crf_c)
            print(f"  {nm:<16} [{rn:<10}] HP120={hp120:8,.2f} | EB2={eb2:8,.2f} BE2={u}{be2:+,.0f}/kW (1.5x:{be2_15:+,.0f}) | "
                  f"EB4={eb4:8,.2f} BE4={u}{be4:+,.0f}/kW | tiers={tiers}")

    # Section 5: Exact HiGHS MILP floor/negative-price checks across all 4 currencies!
    print("\n[5] Exact HiGHS MILP exclusivity checks (E-b 2.0/8, spot, <= floor_val bins)")
    for nm, g in grids.items():
        if not g["milp_check"]:
            continue
        T = len(g["price"])
        des = make_design(g, "spot")
        lp_p = g["price"] + des["tax_mwh"]
        gas_f = g["gas_th"] * GAS_EFF_LHV
        glp = solve_global_lp(np.ones(T), EBOILER_ETA, 2.0, 8.0, lp_p, gas_f,
                              no_dis_mask=(lp_p <= g["floor_val"]), price_scale=g["price_scale"])
        ml = solve_milp_floor_check(np.ones(T), EBOILER_ETA, 2.0, 8.0, lp_p, gas_f,
                                    floor_val=g["floor_val"], price_scale=g["price_scale"])
        print(f"  {nm:<16} ({g['cur']}): bins={ml['n_bin']:4d} (lp<= {g['floor_val']}) | "
              f"guardLP={glp['cost']:12,.2f} vs MILP={ml['cost']:12,.2f} (diff={glp['cost']-ml['cost']:+.2f}) | "
              f"neg_dis={ml['neg_dis']:.1f} sim={ml['max_sim']:.1e} gap={ml['gap']:.1e}")

    print(f"\nGlobal LP audit: max|rebill - LP| = {max_err_all:.6f} native units | max_sim = {max_sim_all:.2e}")
    print("ALL GLOBAL_EBOILER_REVNEUT SELF-CHECKS PASSED.")


if __name__ == "__main__":
    main()
