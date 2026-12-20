"""Multi-year (2022-2025) global stress test of Basis A Fix50 + pwl_90_tu + r365 outside Europe.

Tests whether our winning smooth scarcity tariff (SMOOTH_SCARCITY_2022_2025.md /
SMOOTH_SCARCITY_GLOBAL.md) generalizes across 15 non-European grids in 4 strictly native
currencies (AUD ex-GST, JPY ex-10% tax, USD, CAD ex-HST; ZERO FX pooling, ZERO PJM Data Miner
data, ZERO CAPTCHA/403 bypasses):

  AUD (4 grids, 2022-2025, 12 transitions): AU SA1, AU VIC1, AU NSW1, AU QLD1
    - Official AEMO Nemweb MMSDM 5-min->hourly (au_2022_2023.npz + nem_cache.npz 2024-2025)
    - Consistent NL = TOTALDEMAND - SS_WIND_UIGF - SS_SOLAR_UIGF across all 4 years
  JPY (4 areas: Kyushu & Hokkaido FY2022-FY2025 [6 trans], Kansai & Tokyo FY2024-FY2025 [2 trans]):
    - Official JEPX spot_summary_{2022..2025}.csv (floor = 0.01 JPY/kWh = 10.01 JPY/MWh)
    - Official Kyuden (area_jyukyu_jisseki FY22-23 + eria_jukyu FY24-25), official HEPCO jisseki
      zips (Hokkaido FY22-25), official Kansai T&D (FY24-25; FY22-23 unavailable), japanesepower.org
      Tokyo mirror (FY24-25; tepco.co.jp 403 excluded without bypass)
  USD (6 grids, 13 transitions):
    - NYISO N.Y.C. & NORTH (2022-2025, 6 trans): mis.nyiso.com DAM + EIA-930 NYIS
    - ERCOT HB_WEST & HB_HOUSTON (2023-2025, 4 trans): RTMLZHBSPP_{2023..2025} + EIA-930 ERCO
      (2022 unavailable on public mirror; ercot.com 403 not bypassed)
    - ISO-NE Boston NEMA (2023-2025, 2 trans): iso-ne.com SMD hourly xlsx RT_LMP + EIA-930 ISNE
    - CAISO SP15 (2024-2025, 1 trans): oasis.caiso.com DAM (rolling ~39-mo retention starts Oct 2023)
      + EIA-930 CISO
  CAD (1 grid, 2 full-year transitions + Jan-Apr 2025 pre-MRP check):
    - Ontario IESO (2022-2024, 2 trans): reports-public.ieso.ca HOEP + Demand + GenFuel XML
      (May-Dec 2025 post-MRP OZP not archived >90 d; not fabricated)

Evaluates across every rolling t-1 -> t transition (Basis A alpha = 0.50, static 2025 R_ref held
fixed across years to isolate load/price-regime drift):
  - Tariffs: top200_cliff_c (billed ex-post on actual oracle top-200), pwl_90_fixed (calibrated
    once on year 0 and frozen), pwl_90_tu+r365 (daily-updated causal 365-day q_90 + bounded annual
    true-up k_t = k_{t-1} * clamp(R_var / rev_{t-1}, 0.7, 1.4)), NCP_mo, plus optional CP reference
    (ERCOT 4CP, ON 5CP, NYISO 1CP)
  - Metrics: Stat%R, AllEl%R, SavRet% (vs oracle Fix50+top200_nl), CNL% / CNL_ret%, <=flr%, 1hSpk/MW
  - Dual-fuel free-riding audit (HP90a Const 2.25 proxy & E-b 2.0/8 eta=0.99): naive_t200 (alpha=0)
    vs Fix50 + pwl_90_tu+r365 (alpha=0.50)
  - Synthetic +-10% cumulative NL drift stress test across all 8 full 4-year grids
  - Hardware causality bounds (c_t <= cop_t * e_t, d_t <= d_arr[t]) + lazy-cut HiGHS MILP on all
    hours, asserting |rebill - opt| < 1.0 native unit, max_sim < 1e-5, hb/sb < 1e-5, plus
    standalone exact MILP floor-bin spot-checks in all 4 native currencies (AUD, JPY, USD, CAD).

Epistemic status: AI-check modeled LP/MILP simulations on public historical data and published /
indicative tariff schedules; no metered site bills, vendor quotes, human expert review, adoption
forecasts, or realized emissions reductions.

Run from repository root:
  python3 -u projects/industrial-heat/marginal/multi_year_global.py
"""

from __future__ import annotations

import csv
import hashlib
import io
import sys
import xml.etree.ElementTree as ET
import zipfile
from datetime import date, datetime, timedelta, timezone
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
import ercot_dispatch as erd  # noqa: E402
import jp_dispatch as jpd  # noqa: E402
import us_spp_nyiso as usn  # noqa: E402

DATA = Path("/tmp/rgw_heat/my_global")
BASE_MW_E = 0.40
CAP_E = 0.80
TES_MWH = 8.0
ETA_C = ETA_D = float(np.sqrt(0.95))
TES_RET = 0.999
GAS_EFF_LHV = 0.90
EBOILER_ETA = 0.99
HP90_CONST_COP = 2.25  # Uniform constant proxy isolating multi-year tariff/price drift from weather

AEST = timezone(timedelta(hours=10))
JST = timezone(timedelta(hours=9))
EST = timezone(timedelta(hours=-5))
CT = ZoneInfo("America/Chicago")
NY_TZ = ZoneInfo("America/New_York")
PT = ZoneInfo("America/Los_Angeles")


def sha12(p: str | Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()[:12]


def interp_nans(arr: np.ndarray) -> np.ndarray:
    a = np.asarray(arr, float).copy()
    ok = np.isfinite(a)
    if ok.all():
        return a
    if not ok.any():
        raise ValueError("all-NaN series")
    idx = np.arange(len(a))
    a[~ok] = np.interp(idx[~ok], idx[ok], a[ok])
    return a


def solve_dispatch(
    demand: np.ndarray,
    cop: float,
    cap_e: float,
    tes_mwh: float,
    lin_price: np.ndarray,
    dem_terms: list[tuple[np.ndarray, float]] | None = None,
    gas_price_fuel: float | None = None,
    floor_mask: np.ndarray | None = None,
    price_scale: float = 1.0,
) -> dict:
    """Exact certified HiGHS LP + hardware causality bounds + lazy-cut MILP on ALL hours."""
    T = len(lin_price)
    d_arr = np.asarray(demand, float)
    d_terms = dem_terms or []
    has_g = gas_price_fuel is not None
    n_base = (5 if has_g else 4) * T
    off_e, off_c, off_d, off_s = 0, T, 2 * T, 3 * T
    off_g = 4 * T if has_g else -1
    off_dm = n_base
    n_lp = n_base + len(d_terms)
    ch_cap = float(cap_e * cop)
    dis_cap = float(d_arr.max())
    t_idx = np.arange(T)

    def build_base(n_bin: int):
        nv = n_lp + n_bin
        lb = np.zeros(nv)
        ub = np.full(nv, np.inf)
        ub[off_e:off_c] = cap_e
        ub[off_c:off_d] = ch_cap
        ub[off_d:off_s] = np.minimum(dis_cap, d_arr)
        if floor_mask is not None:
            ub[off_d + np.where(floor_mask)[0]] = 0.0
        ub[off_s:4 * T] = tes_mwh
        if has_g:
            ub[off_g:n_base] = d_arr / GAS_EFF_LHV
        if len(d_terms) > 0:
            ub[off_dm:n_lp] = cap_e + 1.0
        if n_bin > 0:
            ub[n_lp:] = 1.0

        cv = np.zeros(nv)
        cv[off_e:off_c] = lin_price * price_scale
        if has_g:
            cv[off_g:n_base] = gas_price_fuel * price_scale
        for k, (_, rt) in enumerate(d_terms):
            cv[off_dm + k] = rt * price_scale

        # Heat balance & cyclic TES state equation
        rr = [t_idx, t_idx, t_idx, T + t_idx, T + t_idx, T + t_idx, T + t_idx]
        cc = [off_e + t_idx, off_c + t_idx, off_d + t_idx,
              off_s + t_idx, off_s + np.roll(t_idx, 1), off_c + t_idx, off_d + t_idx]
        vv = [np.full(T, cop), np.full(T, -1.0), np.ones(T),
              np.ones(T), np.full(T, -TES_RET), np.full(T, -ETA_C), np.full(T, 1.0 / ETA_D)]
        if has_g:
            rr.append(t_idx); cc.append(off_g + t_idx); vv.append(np.full(T, GAS_EFF_LHV))
        A_eq = coo_matrix((np.concatenate(vv), (np.concatenate(rr), np.concatenate(cc))), shape=(2 * T, nv)).tocsc()
        b_eq = np.concatenate([d_arr, np.zeros(T)])

        # Valid hardware causality bound: c_t <= cop * e_t (eliminates dissipative positive-price cycling)
        ur = [t_idx, t_idx]
        uc = [off_c + t_idx, off_e + t_idx]
        uv = [np.ones(T), np.full(T, -cop)]
        ubl = [np.zeros(T)]
        r0 = T
        for k, (msk, _) in enumerate(d_terms):
            idxs = np.where(msk)[0]
            mm = len(idxs)
            if mm > 0:
                ur.extend([r0 + np.arange(mm), r0 + np.arange(mm)])
                uc.extend([off_e + idxs, np.full(mm, off_dm + k)])
                uv.extend([np.ones(mm), np.full(mm, -1.0)])
                ubl.append(np.zeros(mm))
                r0 += mm
        return nv, lb, ub, cv, A_eq, b_eq, ur, uc, uv, ubl, r0

    def extract(x, fun_val):
        e = x[off_e:off_c]
        c = x[off_c:off_d]
        d = x[off_d:off_s]
        s = x[off_s:4 * T]
        g = x[off_g:n_base] if has_g else np.zeros(T)
        opt_c = float(fun_val) / price_scale
        reb = fsum(lin_price * e) + (fsum(gas_price_fuel * g) if has_g else 0.0)
        for msk, rt in d_terms:
            if np.any(msk):
                reb += float(e[msk].max()) * rt
        err = abs(reb - opt_c)
        sim_arr = np.minimum(c, d)
        hb = float(np.max(np.abs(cop * e + (GAS_EFF_LHV * g if has_g else 0.0) - c + d - d_arr)))
        sb = float(np.max(np.abs(s - TES_RET * np.roll(s, 1) - ETA_C * c + d / ETA_D)))
        return dict(cost=opt_c, e=e, g=g, c=c, d=d, err=err, max_sim=float(sim_arr.max()), sim_arr=sim_arr, hb=hb, sb=sb)

    nv, lb, ub, cv, A_eq, b_eq, ur, uc, uv, ubl, r0 = build_base(0)
    A_ub = coo_matrix((np.concatenate(uv), (np.concatenate(ur), np.concatenate(uc))), shape=(r0, nv)).tocsc()
    res = linprog(cv, A_ub=A_ub, b_ub=np.concatenate(ubl), A_eq=A_eq, b_eq=b_eq,
                  bounds=np.c_[lb, ub], method="highs")
    if not res.success:
        raise RuntimeError(f"LP failed: {res.message}")
    out = extract(res.x, res.fun)
    bin_set: set[int] = set()
    iters = 0
    while out["max_sim"] > 1e-5:
        new_b = set(int(i) for i in np.where(out["sim_arr"] > 1e-6)[0]) - bin_set
        if not new_b or iters >= 12:
            raise RuntimeError(f"Lazy cut failed: max_sim={out['max_sim']} bins={len(bin_set)}")
        bin_set |= new_b
        b_list = sorted(bin_set)
        nb = len(b_list)
        nv, lb, ub, cv, A_eq, b_eq, ur, uc, uv, ubl, r0 = build_base(nb)
        er, ec, ev, eb = [], [], [], []
        rr0 = r0
        for j, t in enumerate(b_list):
            er.extend([rr0, rr0]); ec.extend([off_c + t, n_lp + j]); ev.extend([1.0, -ch_cap]); eb.append(0.0); rr0 += 1
            dh = min(dis_cap, float(d_arr[t]))
            er.extend([rr0, rr0]); ec.extend([off_d + t, n_lp + j]); ev.extend([1.0, dh]); eb.append(dh); rr0 += 1
        ur.append(np.array(er)); uc.append(np.array(ec)); uv.append(np.array(ev)); ubl.append(np.array(eb))
        A_ub_m = coo_matrix((np.concatenate(uv), (np.concatenate(ur), np.concatenate(uc))), shape=(rr0, nv)).tocsc()
        integ = np.zeros(nv, dtype=int); integ[n_lp:] = 1
        mres = milp(c=cv, integrality=integ, bounds=Bounds(lb, ub),
                    constraints=[LinearConstraint(A_eq, b_eq, b_eq), LinearConstraint(A_ub_m, -np.inf, np.concatenate(ubl))],
                    options={"mip_rel_gap": 1e-6, "time_limit": 30.0})
        if mres.x is None:
            raise RuntimeError(f"Lazy MILP failed: {mres.message}")
        out = extract(mres.x, mres.fun)
        iters += 1

    assert out["err"] < 1.0, f"Rebill err {out['err']:.4f}"
    assert out["max_sim"] < 1e-5 and out["hb"] < 1e-5 and out["sb"] < 1e-5
    out["n_cuts"] = len(bin_set)
    return out


def exact_floor_milp(cop: float, cap_e: float, tes_mwh: float, lin_price: np.ndarray, floor_val: float, price_scale: float = 1.0) -> tuple[float, float, int]:
    """Standalone exact HiGHS MILP forbidding simultaneous c_t * d_t > 0 on all floor hours."""
    T = len(lin_price)
    neg = np.where(lin_price <= floor_val)[0]
    nb = len(neg)
    off_e, off_c, off_d, off_s = 0, T, 2 * T, 3 * T
    nv = 4 * T + nb
    lb = np.zeros(nv)
    ub = np.ones(nv)
    ub[off_e:off_c] = cap_e
    ub[off_c:off_d] = cap_e * cop
    ub[off_d:off_s] = 1.0
    ub[off_s:4 * T] = tes_mwh
    cv = np.zeros(nv)
    cv[off_e:off_c] = lin_price * price_scale
    integ = np.zeros(nv, dtype=int); integ[4 * T:] = 1
    ti = np.arange(T)
    rr = [ti, ti, ti, T + ti, T + ti, T + ti, T + ti]
    cc = [off_e + ti, off_c + ti, off_d + ti, off_s + ti, off_s + np.roll(ti, 1), off_c + ti, off_d + ti]
    vv = [np.full(T, cop), np.full(T, -1.0), np.ones(T), np.ones(T), np.full(T, -TES_RET), np.full(T, -ETA_C), np.full(T, 1.0 / ETA_D)]
    A_eq = coo_matrix((np.concatenate(vv), (np.concatenate(rr), np.concatenate(cc))), shape=(2 * T, nv)).tocsc()
    b_eq = np.concatenate([np.ones(T), np.zeros(T)])
    cons = [LinearConstraint(A_eq, b_eq, b_eq)]
    if nb > 0:
        er, ec, ev, eb = [], [], [], []
        r0 = 0
        ch = cap_e * cop
        for j, t in enumerate(neg):
            er.extend([r0, r0]); ec.extend([off_c + t, 4 * T + j]); ev.extend([1.0, -ch]); eb.append(0.0); r0 += 1
            er.extend([r0, r0]); ec.extend([off_d + t, 4 * T + j]); ev.extend([1.0, 1.0]); eb.append(1.0); r0 += 1
        cons.append(LinearConstraint(coo_matrix((ev, (er, ec)), shape=(r0, nv)).tocsc(), -np.inf, np.array(eb)))
    res = milp(c=cv, integrality=integ, bounds=Bounds(lb, ub), constraints=cons, options={"mip_rel_gap": 1e-6, "time_limit": 60.0})
    if res.x is None:
        raise RuntimeError(res.message)
    ms = float(np.max(np.minimum(res.x[off_c:off_d], res.x[off_d:off_s])))
    return float(res.fun) / price_scale, ms, nb


def make_pwl_cal(nl0: np.ndarray, r_var: float, qp: float = 0.90) -> tuple[float, float]:
    qval = float(np.quantile(nl0, qp))
    s0 = np.maximum(0.0, nl0 - qval)
    return qval, r_var / (BASE_MW_E * float(s0.sum()))


def make_roll_pwl_adder(nl_hist: np.ndarray, nl1: np.ndarray, k: float, qp: float = 0.90, win: int = 8760) -> np.ndarray:
    hist = np.concatenate([nl_hist, nl1])
    off = len(nl_hist)
    T = len(nl1)
    add = np.zeros(T)
    for d0 in range(0, T, 24):
        ie = off + d0
        qval = float(np.quantile(hist[max(0, ie - win):ie], qp))
        d1 = min(T, d0 + 24)
        add[d0:d1] = k * np.maximum(0.0, nl1[d0:d1] - qval)
    return add


# ---------------------------------------------------------------------------
# Multi-year data loaders (strictly cached local open datasets)
# ---------------------------------------------------------------------------
def load_au_panel() -> dict[str, dict]:
    z23 = np.load(DATA / "au_2022_2023.npz")
    z25 = np.load("workspace/agy/industrial-heat/au/nem_cache.npz")
    r23 = list(z23["regs"])
    r25 = list(z25["regs"])
    # Regional non-curtailed fossil EF proxy (kg/MWh, matching au_dispatch.py / AEMO 2025 SCADA mix)
    foss_ef = {"SA1": 495.0, "VIC1": 1080.0, "NSW1": 860.0, "QLD1": 850.0}
    dt25_l = [datetime(2025, 1, 1) + timedelta(hours=h) for h in range(8760)]
    pk25 = np.array([d.weekday() < 5 and 7 <= d.hour < 21 for d in dt25_l])
    sa_rref = float(fsum(np.where(pk25, aud.SAPN_PEAK_ENE, aud.SAPN_OFFP_ENE) * BASE_MW_E) + (aud.SAPN_PEAK_DEM_MW + aud.SAPN_ANYTIME_DEM_MW) * BASE_MW_E)
    citi_rref = float((aud.CITI_ROLL_DEM_MW_YR + 4.0 * aud.CITI_SUM_INC_MW_MO) * BASE_MW_E)
    ausg_rref = float(fsum(np.where(np.array([d.weekday() < 5 and 15 <= d.hour < 21 for d in dt25_l]), aud.AUSG_PEAK_ENE, aud.AUSG_OFFP_ENE) * BASE_MW_E) + aud.AUSG_CAP_MW_YR * BASE_MW_E)
    rrefs = {"SA1": sa_rref, "VIC1": citi_rref, "NSW1": ausg_rref, "QLD1": ausg_rref}
    au_gas_th = aud.GAS_PRICE_HHV / aud.GAS_EFF_HHV  # AUD 66.67/MWh_th

    out = {}
    for reg in ("SA1", "VIC1", "NSW1", "QLD1"):
        yrs = {}
        i23 = r23.index(reg)
        i25 = r25.index(reg)
        for yr in (2022, 2023):
            sf = f"y{yr % 100}"
            p = z23[f"{sf}_rrp"][i23].astype(float)
            dem = z23[f"{sf}_dem"][i23].astype(float)
            su = z23[f"{sf}_sol_u"][i23].astype(float)
            sc = z23[f"{sf}_sol_c"][i23].astype(float)
            wu = z23[f"{sf}_wnd_u"][i23].astype(float)
            wc = z23[f"{sf}_wnd_c"][i23].astype(float)
            nl = dem - su - wu
            curt = np.maximum(0.0, su - sc) + np.maximum(0.0, wu - wc)
            mef = np.where((p <= 0.0) | (curt >= 100.0), 0.0, foss_ef[reg])
            mo = np.array([(datetime(yr, 1, 1) + timedelta(hours=h)).month - 1 for h in range(len(p))], int)
            yrs[yr] = dict(price=p, nl=nl, dem=dem, mo=mo, mef=mef, curt_twh=float(curt.sum() / 1e6))
        for yr in (2024, 2025):
            sf = f"y{yr % 100}"
            p = z25[f"{sf}_rrp"][i25].reshape(-1, 12).mean(axis=1).astype(float)
            dem = z25[f"{sf}_dem"][i25].reshape(-1, 12).mean(axis=1).astype(float)
            su = z25[f"{sf}_ss_sol_u"][i25].reshape(-1, 12).mean(axis=1).astype(float)
            sc = z25[f"{sf}_ss_sol_c"][i25].reshape(-1, 12).mean(axis=1).astype(float)
            wu = z25[f"{sf}_ss_wnd_u"][i25].reshape(-1, 12).mean(axis=1).astype(float)
            wc = z25[f"{sf}_ss_wnd_c"][i25].reshape(-1, 12).mean(axis=1).astype(float)
            nl = dem - su - wu
            curt = np.maximum(0.0, su - sc) + np.maximum(0.0, wu - wc)
            mef = np.where((p <= 0.0) | (curt >= 100.0), 0.0, foss_ef[reg])
            mo = np.array([(datetime(yr, 1, 1) + timedelta(hours=h)).month - 1 for h in range(len(p))], int)
            yrs[yr] = dict(price=p, nl=nl, dem=dem, mo=mo, mef=mef, curt_twh=float(curt.sum() / 1e6))
        out[f"AU {reg}"] = dict(cur="AUD", tax=aud.ENV_FEE_MWH, r_ref=rrefs[reg], floor_val=0.0,
                                gas_th=au_gas_th, price_scale=1.0, years=yrs, cp_lbl=None,
                                note="AEMO MMSDM 5m->1h (exact UIGF-CLR curt)")
    return out


def _load_jepx_fy(path: Path, col_sub: str) -> np.ndarray:
    vals = []
    with open(path, encoding="cp932", newline="") as f:
        rd = csv.DictReader(f)
        col = [c for c in rd.fieldnames if col_sub in c][0]
        for r in rd:
            vals.append(float(r[col]) * 1000.0)  # JPY/kWh -> JPY/MWh
    a = np.asarray(vals, float)
    return a.reshape(-1, 2).mean(axis=1)


def _load_kyuden_fy22_23(fy: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    dem, vre, curt = [], [], []
    for q in ("1Q", "2Q", "3Q", "4Q"):
        lines = (DATA / f"kyushu_{fy}_{q}.csv").read_text(encoding="cp932").splitlines()
        for row in csv.reader(lines[2:]):
            if not row or not row[0].strip():
                continue
            d = float(row[1])
            s, sc, w, wc = float(row[7]), float(row[8]), float(row[9]), float(row[10])
            dem.append(d); vre.append(s + w); curt.append(sc + wc)
    return np.array(dem), np.array(vre), np.array(curt)


def _load_hepco_fy22_23(fy: int) -> tuple[np.ndarray, np.ndarray]:
    qs = [f"{fy}04-06", f"{fy}07-09", f"{fy}10-12", f"{fy+1}01-03"]
    dem_hh, vre_hh = [], []
    for q in qs:
        with zipfile.ZipFile(DATA / "hepco" / f"{q}_hokkaido_jukyu.zip") as z:
            for nm in sorted(n for n in z.namelist() if n.endswith("_jisseki.csv")):
                txt = z.read(nm).decode("cp932", errors="replace").splitlines()
                for r in csv.reader(txt[3:]):
                    if len(r) >= 7 and r[0].strip().isdigit():
                        dem_hh.append(float(r[4]) * 2.0 / 1000.0)  # kWh/30min -> MW
                        vre_hh.append(float(r[6]) * 2.0 / 1000.0)
    return np.array(dem_hh).reshape(-1, 2).mean(axis=1), np.array(vre_hh).reshape(-1, 2).mean(axis=1)


def load_jp_panel() -> dict[str, dict]:
    jp_dir = Path("/tmp/rgw_heat/jp")
    jepx_2425, _ = jpd.load_jepx_all(jp_dir)
    bm_kyu = jpd.KYUDEN_TD_HV_BASIC_85 * jpd.PF_100_MULT
    kyu_rref = (12.0 * bm_kyu + 8760.0 * jpd.KYUDEN_TD_HV_VOL) * BASE_MW_E
    bm_tep = jpd.TEPCO_PG_HV_BASIC_85 * jpd.PF_100_MULT
    tep_rref = (12.0 * bm_tep + 8760.0 * jpd.TEPCO_PG_HV_VOL) * BASE_MW_E
    foss_ef = {"Kyushu": 679.0, "Hokkaido": 695.0, "Kansai": 432.0, "Tokyo": 420.0}
    jp_col = {"Kyushu": "エリアプライス九州", "Hokkaido": "エリアプライス北海道"}

    out = {}
    # 4-year areas: Kyushu (official kyuden) & Hokkaido (official hepco)
    for area in ("Kyushu", "Hokkaido"):
        yrs = {}
        for fy in (2022, 2023):
            p = _load_jepx_fy(DATA / f"spot_summary_{fy}.csv", jp_col[area])
            if area == "Kyushu":
                dem, vre, curt = _load_kyuden_fy22_23(fy)
                mef = np.where((p <= 10.01) | (curt >= 100.0), 0.0, foss_ef[area])
                ctwh = float(curt.sum() / 1e6)
            else:
                dem, vre = _load_hepco_fy22_23(fy)
                mef = np.where(p <= 10.01, 0.0, foss_ef[area])
                ctwh = float("nan")
            nl = dem - vre
            mo = np.array([(datetime(fy, 4, 1) + timedelta(hours=h)).month - 1 for h in range(len(p))], int)
            yrs[fy] = dict(price=p, nl=nl, dem=dem, mo=mo, mef=mef, curt_twh=ctwh)
        if area == "Kyushu":
            tso_d, _ = jpd.load_direct_tso(jp_dir / "raw/kyushu", interval_end=True, flip_interc=True)
        else:
            tso_d, _ = jpd.load_jp_mirror(jp_dir / "raw/japanesepower/HokkaidoHalfHourlyData.csv")
        for fy in (2024, 2025):
            _, ah = jpd.build_window(tso_d, jepx_2425, area, datetime(fy, 4, 1))
            mh = jpd.fit_empirical_mefs(ah)
            yrs[fy] = dict(price=ah["price"], nl=ah["nl_vre"], dem=ah["dem"], mo=ah["month"],
                           mef=mh["curt1000"], curt_twh=float(ah["curt"].sum() / 1e6))
        out[f"JP {area}"] = dict(
            cur="JPY", tax=jpd.RE_LEVY_FY25, r_ref=kyu_rref, floor_val=10.01,
            gas_th=jpd.GAS_MWH_TH_BASE, price_scale=1e-3, years=yrs, cp_lbl=None,
            note=("Kyuden direct FY22-25" if area == "Kyushu" else "HEPCO FY22-23 + jp_org FY24-25 (HV_TD_proxy)"),
        )

    # 2-year areas: Kansai & Tokyo (FY24-25; older official archives unavailable/403)
    for area, dname, rr, note in (
        ("Kansai", "kansai", kyu_rref, "Kansai T&D FY24-25 (FY22-23 403/unavail; HV_TD_proxy)"),
        ("Tokyo",  None,     tep_rref, "jp_org mirror FY24-25 (tepco.co.jp 403)"),
    ):
        tso_d, _ = (jpd.load_direct_tso(jp_dir / "raw" / dname, interval_end=False, flip_interc=False)
                    if dname else jpd.load_jp_mirror(jp_dir / "raw/japanesepower/TokyoHalfHourlyData.csv"))
        yrs = {}
        for fy in (2024, 2025):
            _, ah = jpd.build_window(tso_d, jepx_2425, area, datetime(fy, 4, 1))
            mh = jpd.fit_empirical_mefs(ah)
            yrs[fy] = dict(price=ah["price"], nl=ah["nl_vre"], dem=ah["dem"], mo=ah["month"],
                           mef=mh["curt1000"], curt_twh=float(ah["curt"].sum() / 1e6))
        out[f"JP {area}"] = dict(cur="JPY", tax=jpd.RE_LEVY_FY25, r_ref=rr, floor_val=10.01,
                                 gas_th=jpd.GAS_MWH_TH_BASE, price_scale=1e-3, years=yrs, cp_lbl=None, note=note)
    return out


def _eia_slice_local(z_eia, ba: str, yr: int, tz_obj) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Slice EIA-930 UTC hourly arrays to exact local calendar year timestamps."""
    bas = list(z_eia["bas"])
    bi = bas.index(ba)
    t0_eia = datetime(2022, 1, 1, 0, 0, tzinfo=timezone.utc)
    t_s = datetime(yr, 1, 1, 0, 0, tzinfo=tz_obj).astimezone(timezone.utc)
    nh = 8784 if yr == 2024 else 8760
    # Check physical UTC hours for fixed EST (NYISO/ISO-NE) vs CT/PT local clock year
    t_u_list = [(t_s + timedelta(hours=h)) for h in range(nh)]
    idx = np.array([int((tu - t0_eia).total_seconds() // 3600) for tu in t_u_list], int)
    dem = interp_nans(z_eia["dem"][bi, idx])
    wnd = np.nan_to_num(z_eia["wnd"][bi, idx], nan=0.0)
    sun = np.nan_to_num(z_eia["sun"][bi, idx], nan=0.0)
    mo = np.array([tu.astimezone(tz_obj).month - 1 for tu in t_u_list], int)
    return dem, dem - wnd - sun, mo


def _load_isone_xlsx_nema(yr: int) -> np.ndarray:
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(DATA / "isone" / f"{yr}_smd_hourly.xlsx") as z:
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        sheets = [s.attrib["name"] for s in wb.findall(".//m:sheet", ns)]
        si = sheets.index("NEMA") + 1
        root = ET.fromstring(z.read(f"xl/worksheets/sheet{si}.xml"))
        rows = root.findall(".//m:sheetData/m:row", ns)
        # Col I = RT_LMP (confirmed from header: A=Date,B=Hr_End,C=DA_Dem,D=RT_Dem,E=DA_LMP,F=DA_EC,G=DA_CC,H=DA_MLC,I=RT_LMP)
        vals = []
        for r in rows[1:]:
            val_i = None
            for c in r.findall("m:c", ns):
                if "".join(ch for ch in c.attrib["r"] if ch.isalpha()) == "I":
                    v = c.find("m:v", ns)
                    val_i = float(v.text) if v is not None else np.nan
                    break
            vals.append(val_i if val_i is not None else np.nan)
    return interp_nans(np.array(vals, float))


def _load_ieso_local(yr: int) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, list[tuple[str, int]]]:
    base = Path("/tmp/rgw_heat/ca_isone/ieso") if yr == 2024 else (DATA / "ieso")
    hoep = []
    keys = []
    with open(base / f"PUB_PriceHOEPPredispOR_{yr}.csv", encoding="utf-8-sig", newline="") as f:
        rd = csv.reader(f)
        for row in rd:
            if len(row) >= 3 and row[0][:4] == str(yr) and row[1].strip().isdigit():
                hoep.append(float(row[2]))
                keys.append((row[0].strip(), int(row[1])))
    dem = []
    with open(base / f"PUB_Demand_{yr}.csv", encoding="utf-8-sig", newline="") as f:
        for row in csv.reader(f):
            if len(row) >= 4 and row[0][:4] == str(yr) and row[1].strip().isdigit():
                dem.append(float(row[3]))
    # XML wind + solar
    root = ET.parse(base / f"PUB_GenOutputbyFuelHourly_{yr}.xml").getroot()
    ns_uri = root.tag.split("}")[0] + "}" if root.tag.startswith("{") else ""
    vre = []
    for dy in root.findall(f".//{ns_uri}DailyData"):
        for hr in dy.findall(f"{ns_uri}HourlyData"):
            w = s = 0.0
            for fo in hr.findall(f".//{ns_uri}FuelTotal"):
                ft = fo.findtext(f"{ns_uri}Fuel")
                ov = float(fo.findtext(f"{ns_uri}EnergyValue/{ns_uri}Output") or 0.0)
                if ft == "WIND":
                    w += ov
                elif ft == "SOLAR":
                    s += ov
            vre.append(w + s)
    p = np.asarray(hoep, float)
    d = np.asarray(dem, float)
    v = np.asarray(vre, float)
    assert len(p) == len(d) == len(v), f"IESO {yr} length mismatch: {len(p)}/{len(d)}/{len(v)}"
    mo = np.array([int(k[0].split("-")[1]) - 1 for k in keys], int)
    return p, d - v, d, mo, keys


def load_na_panel() -> dict[str, dict]:
    z_eia = np.load(DATA / "eia930_2022_2025.npz", allow_pickle=True)
    out = {}

    # 1. NYISO N.Y.C. & NORTH (2022-2025 DAM LBMP + EIA-930 NYIS)
    zny23 = np.load(DATA / "nyiso_da_2022_2023.npz")
    zny_zones = list(zny23["zones"])
    ny_da24, _ = usn.load_nyiso_da(Path("/tmp/rgw_heat/us_spp_nyiso/nyiso"), 2024)
    ny_da25, _ = usn.load_nyiso_da(Path("/tmp/rgw_heat/us_spp_nyiso/nyiso"), 2025)
    ny_gas_th = usn.GAS_MCF["NY"] / usn.MWH_HHV_PER_MCF / usn.ETA_HHV  # $48.60/MWh_th
    ce_rref = float((sum(usn.CONED_LT_SUM if m in (5, 6, 7, 8) else usn.CONED_LT_WIN for m in range(12)) + 8760.0 * usn.CONED_VOL_DEL) * BASE_MW_E)
    ng_rref = float(12.0 * usn.NGRID_PRIM_IND * BASE_MW_E)
    for zn, lbl, rr, cpl in (
        ("N.Y.C.", "NYISO NYC",   ce_rref, "1CP"),
        ("NORTH",  "NYISO NORTH", ng_rref, "1CP"),
    ):
        yrs = {}
        for yr in (2022, 2023, 2024, 2025):
            dem, nl, mo = _eia_slice_local(z_eia, "NYIS", yr, EST)
            if yr in (2022, 2023):
                p = zny23[f"y{yr % 100}_lbmp"][zny_zones.index(zn)].astype(float)
            elif yr == 2024:
                p = np.asarray(ny_da24[zn], float)
            else:
                p = np.asarray(ny_da25[zn], float)
            assert len(p) == len(nl), f"NYISO {zn} {yr}: {len(p)} vs {len(nl)}"
            mef = np.where(p <= 0.0, 0.0, 414.2)  # NY CEMS chg proxy (us_spp_nyiso)
            yrs[yr] = dict(price=p, nl=nl, dem=dem, mo=mo, mef=mef, curt_twh=float("nan"))
        out[lbl] = dict(cur="USD", tax=0.0, r_ref=rr, floor_val=0.0, gas_th=ny_gas_th, price_scale=1.0,
                        years=yrs, cp_lbl=cpl, note="NYISO DAM LBMP + EIA-930 NYIS (2022-2025)")

    # 2. ERCOT HB_WEST & HB_HOUSTON (2023-2025 RT 15m->1h + EIA-930 ERCO)
    tx_gas_th = float(np.mean([4.10, 3.66, 3.57, 3.42, 3.11, 3.17, 3.22, 3.03, 2.99, 2.95, 3.46, 4.30])) / usn.MWH_HHV_PER_MCF / usn.ETA_HHV
    er_rref = (12.0 * erd.ONCOR_TRANS_4CP + 12.0 * erd.ONCOR_TRANS_DIST) * BASE_MW_E
    for hub, lbl in (("HB_WEST", "ERCOT HB_WEST"), ("HB_HOUSTON", "ERCOT HB_HOU")):
        yrs = {}
        for yr in (2023, 2024, 2025):
            rt15 = erd.load_rtm_15min(DATA / "ercot" / f"RTMLZHBSPP_{yr}.csv", yr)
            p = rt15[hub].reshape(-1, 4).mean(axis=1).astype(float)
            dem, nl, mo = _eia_slice_local(z_eia, "ERCO", yr, CT)
            assert len(p) == len(nl), f"ERCOT {hub} {yr}: {len(p)} vs {len(nl)}"
            mef = np.where(p <= 0.0, 0.0, 462.8 if hub == "HB_WEST" else 500.0)
            yrs[yr] = dict(price=p, nl=nl, dem=dem, mo=mo, mef=mef, curt_twh=float("nan"))
        out[lbl] = dict(cur="USD", tax=0.0, r_ref=er_rref, floor_val=0.0, gas_th=tx_gas_th, price_scale=1.0,
                        years=yrs, cp_lbl="4CP", note="ERCOT RTM 15m->1h + EIA-930 ERCO (2023-2025; 2022 unavail)")

    # 3. ISO-NE Boston NEMA (2023-2025 SMD RT_LMP + EIA-930 ISNE)
    ma_gas_th = cid.MA_GAS_MCF_2025 / usn.MWH_HHV_PER_MCF / usn.ETA_HHV  # $60.45/MWh_th
    is_rref = (12.0 * cid.EV_G3_TOT_MW_MO + cid.ISONE_FCA16_SENE) * BASE_MW_E
    yrs_is = {}
    for yr in (2023, 2024, 2025):
        p = _load_isone_xlsx_nema(yr)
        dem, nl, mo = _eia_slice_local(z_eia, "ISNE", yr, EST)
        assert len(p) == len(nl), f"ISO-NE {yr}: {len(p)} vs {len(nl)}"
        mef = np.where(p <= 0.0, 0.0, 258.0)  # dNL proxy (ca_isone_dispatch)
        yrs_is[yr] = dict(price=p, nl=nl, dem=dem, mo=mo, mef=mef, curt_twh=float("nan"))
    out["ISO-NE NEMA"] = dict(cur="USD", tax=0.0, r_ref=is_rref, floor_val=0.0, gas_th=ma_gas_th, price_scale=1.0,
                              years=yrs_is, cp_lbl=None, note="ISO-NE SMD RT_LMP + EIA-930 ISNE (2023-2025)")

    # 4. CAISO SP15 (2024-2025 OASIS DAM + EIA-930 CISO; rolling ~39-mo OASIS retention)
    zc = np.load(DATA / "caiso_sp15_da_2024_2025.npz")
    sp_all = interp_nans(zc["sp15_dam"].astype(float))
    # SCE TOU-8-RTP demand-charge R_ref on flat 0.40 MW_e (12*$23k + 4*$17.52k + 8*$3.16k)
    sce_rref = (12.0 * 23000.0 + 4.0 * 17520.0 + 8.0 * 3160.0) * BASE_MW_E
    ca_gas_th = (5.0 * 3.4121416) / 0.81  # $5/MMBtu baseline matching caiso_economics.py -> $21.06/MWh_th
    yrs_ca = {}
    for yr, s0, nh in ((2024, 0, 8784), (2025, 8784, 8760)):
        p = sp_all[s0:s0 + nh]
        # Exact UTC alignment matching sp15_dam t0_utc = 2024-01-01 00:00Z
        t0_eia = datetime(2022, 1, 1, 0, 0, tzinfo=timezone.utc)
        off = int((datetime(2024, 1, 1, 0, 0, tzinfo=timezone.utc) - t0_eia).total_seconds() // 3600) + s0
        bi = list(z_eia["bas"]).index("CISO")
        dem = interp_nans(z_eia["dem"][bi, off:off + nh])
        wnd = np.nan_to_num(z_eia["wnd"][bi, off:off + nh], nan=0.0)
        sun = np.nan_to_num(z_eia["sun"][bi, off:off + nh], nan=0.0)
        mo = np.array([(datetime(yr, 1, 1, 0, 0, tzinfo=timezone.utc) + timedelta(hours=h)).astimezone(PT).month - 1 for h in range(nh)], int)
        mef = np.where(p <= 0.0, 0.0, 400.0)  # CCGT proxy when not <= $0
        yrs_ca[yr] = dict(price=p, nl=dem - wnd - sun, dem=dem, mo=mo, mef=mef, curt_twh=float("nan"))
    out["CAISO SP15"] = dict(cur="USD", tax=0.0, r_ref=sce_rref, floor_val=0.0, gas_th=ca_gas_th, price_scale=1.0,
                             years=yrs_ca, cp_lbl=None, note="OASIS DAM + EIA-930 CISO (2024-2025; retention Oct 2023)")

    # 5. Ontario IESO (2022-2024 full calendar years, CAD ex-HST; post-May-2025 MRP OZP not archived)
    yrs_on = {}
    on_rref_24 = None
    for yr in (2022, 2023, 2024):
        p, nl, dem, mo, keys = _load_ieso_local(yr)
        mef = np.where(p <= 0.0, 0.0, 191.9)  # ca_isone_dispatch gas-on-margin proxy
        yrs_on[yr] = dict(price=p, nl=nl, dem=dem, mo=mo, mef=mef, curt_twh=float("nan"), keys=keys)
        if yr == 2024:
            by_d = {}
            for i, (dd, _) in enumerate(keys):
                if dd not in by_d or dem[i] > by_d[dd][0]:
                    by_d[dd] = (float(dem[i]), i)
            top5 = sorted(by_d.values(), reverse=True)[:5]
            pool_r = cid.ON_GA_POOL_2024 / sum(x[0] for x in top5) * 5.0
            on_rref_24 = (pool_r + 12.0 * (cid.TH_DIST_MW_MO + cid.TH_RTSR_CONN_MW_MO) + len(p) * cid.TH_RTSR_NET_MWH) * BASE_MW_E
    out["ON IESO"] = dict(cur="CAD", tax=0.0, r_ref=float(on_rref_24), floor_val=0.0, gas_th=cid.ON_GAS_POST_APR,
                          price_scale=1.0, years=yrs_on, cp_lbl="5CP",
                          note="IESO HOEP 2022-2024 (Jan-Apr 2025 pre-MRP only; May+ OZP unarchived)")
    return out


def build_cp_terms(cp_lbl: str, ydat: dict, r_var: float) -> list[tuple[np.ndarray, float]]:
    dem = ydat["dem"]
    mo = ydat["mo"]
    T = len(dem)
    if cp_lbl == "1CP":
        m = np.zeros(T, dtype=bool); m[int(np.argmax(dem))] = True
        return [(m, r_var / BASE_MW_E)]
    if cp_lbl == "4CP":
        hrs = [max([i for i in range(T) if mo[i] == mm], key=lambda i: float(dem[i])) for mm in (5, 6, 7, 8)]
        return [(np.arange(T) == h, (r_var / BASE_MW_E) / 4.0) for h in hrs]
    if cp_lbl == "5CP":
        by_d = {}
        for i, (dd, _) in enumerate(ydat["keys"]):
            if dd not in by_d or dem[i] > by_d[dd][0]:
                by_d[dd] = (float(dem[i]), i)
        top5 = [x[1] for x in sorted(by_d.values(), reverse=True)[:5]]
        return [(np.arange(T) == h, (r_var / BASE_MW_E) / 5.0) for h in top5]
    return []


def main() -> None:
    print("=" * 124)
    print("MULTI-YEAR GLOBAL (2022-2025) STRESS TEST: BASIS A Fix50 + pwl_90_tu + r365 OUTSIDE EUROPE (ZERO FX POOLING, ZERO PJM)")
    print("=" * 124)
    for fn in ("au_2022_2023.npz", "nyiso_da_2022_2023.npz", "eia930_2022_2025.npz", "caiso_sp15_da_2024_2025.npz",
               "spot_summary_2022.csv", "spot_summary_2023.csv"):
        print(f"  {fn:<30} sha256={sha12(DATA / fn)}")

    panel = {}
    panel.update(load_au_panel())
    panel.update(load_jp_panel())
    panel.update(load_na_panel())

    max_err_all, max_sim_all, tot_cuts = 0.0, 0.0, 0
    order = (
        "AU SA1", "AU VIC1", "AU NSW1", "AU QLD1",
        "JP Kyushu", "JP Hokkaido", "JP Kansai", "JP Tokyo",
        "NYISO NYC", "NYISO NORTH", "ERCOT HB_WEST", "ERCOT HB_HOU", "ISO-NE NEMA", "CAISO SP15",
        "ON IESO",
    )

    print("\n[1] Panel summary & annual price/<=flr diagnostics (native currencies)")
    for gnm in order:
        g = panel[gnm]
        yrs_s = sorted(g["years"])
        parts = []
        for y in yrs_s:
            yd = g["years"][y]
            flr_p = 100.0 * float((yd["price"] <= g["floor_val"]).mean())
            parts.append(f"{y}:{yd['price'].mean():,.1f}({flr_p:.1f}%,q90={np.quantile(yd['nl'],0.9):,.0f})")
        print(f"  {gnm:<13} ({g['cur']}) R_ref={g['r_ref']:>10,.0f} tax={g['tax']:6.1f} | " + " | ".join(parts))

    # [2] Rolling transitions t-1 -> t: top200_cliff_c vs pwl_90_fixed vs pwl_90_tu+r365 vs NCP_mo (+ CP)
    print("\n[2] Rolling transitions (Basis A alpha=0.50, 0.8/8, 95% RTE, Const COP=2.5; SavRet% vs oracle top200_nl)")
    print(f"  {'Grid':<13} {'Trans':<9} {'Tariff':<15} | {'Stat%':>6s} | {'AllEl%':>6s} | {'SavRet%':>7s} | {'CNL%':>7s} | {'CNLret%':>7s} | {'<=flr%':>6s} | {'1hSpk/MW':>11s}")
    tu_stats, fx_stats, cl_stats, nc_stats = [], [], [], []
    tu_savs, fx_savs, cl_savs, nc_savs = [], [], [], []
    spk_ratios_cl, spk_ratios_nc, spk_ratios_cp = [], [], []
    df_rows = []
    n_trans = 0

    for gnm in order:
        g = panel[gnm]
        cur, tax, flr, r_ref, ps = g["cur"], g["tax"], g["floor_val"], g["r_ref"], g["price_scale"]
        fix_fee = 0.50 * r_ref
        r_var = 0.50 * r_ref
        yrs_s = sorted(g["years"])
        y0 = yrs_s[0]
        q_fix, k_fix = make_pwl_cal(g["years"][y0]["nl"], r_var, 0.90)
        k_tu = k_fix
        nl_hist = g["years"][y0]["nl"].copy()

        for prev_y, yr in zip(yrs_s[:-1], yrs_s[1:]):
            n_trans += 1
            yp = g["years"][prev_y]
            yd = g["years"][yr]
            p, nl, mo, mef = yd["price"], yd["nl"], yd["mo"], yd["mef"]
            T = len(p)
            be_arr = np.full(T, BASE_MW_E)
            lp0 = p + tax
            h_pk = int(np.argmax(nl))

            # Oracle top200 reference
            orc_m = np.zeros(T, dtype=bool); orc_m[np.argsort(nl)[-200:]] = True
            orc_r = r_var / BASE_MW_E
            s_orc = solve_dispatch(np.ones(T), 2.5, CAP_E, TES_MWH, lp0, [(orc_m, orc_r)], floor_mask=(lp0 <= flr), price_scale=ps)
            b0_orc = float(fsum(lp0 * be_arr)) + fix_fee + orc_r * BASE_MW_E
            orc_sav = b0_orc - (s_orc["cost"] + fix_fee)
            pos_mef = float(np.mean(mef[p > flr])) if np.any(p > flr) else float(np.mean(mef))
            orc_cnl = 100.0 * float((s_orc["e"] - be_arr) @ mef) / max(1e-6, float(be_arr.sum() * pos_mef))

            # Prepare tariff variants
            thr_c = float(np.sort(yp["nl"])[-200])
            al_c = nl >= thr_c
            add_fix = k_fix * np.maximum(0.0, nl - q_fix)
            add_tu = make_roll_pwl_adder(nl_hist, nl, k_tu, qp=0.90, win=8760)
            ncp_r = r_var / (12.0 * BASE_MW_E)

            variants = [
                ("top200_cliff_c", np.zeros(T), [(al_c, orc_r)]),
                ("pwl_90_fixed",   add_fix,     []),
                ("pwl_90_tu+r365", add_tu,      []),
                ("NCP_mo",         np.zeros(T), [(mo == m, ncp_r) for m in range(12)]),
            ]
            if g["cp_lbl"]:
                variants.append((g["cp_lbl"], np.zeros(T), build_cp_terms(g["cp_lbl"], yd, r_var)))

            spk_by_v = {}
            for vn, add, dterms in variants:
                lp = lp0 + add
                sol = solve_dispatch(np.ones(T), 2.5, CAP_E, TES_MWH, lp, dterms, floor_mask=(lp <= flr), price_scale=ps)
                max_err_all = max(max_err_all, sol["err"])
                max_sim_all = max(max_sim_all, sol["max_sim"])
                tot_cuts += sol["n_cuts"]

                stat_rev = fix_fee + float(fsum(add * be_arr)) + sum(rt * BASE_MW_E * (1.0 if np.any(m) else 0.0) for m, rt in dterms)
                ae_rev = fix_fee + float(fsum(add * sol["e"])) + sum(rt * (float(sol["e"][m].max()) if np.any(m) else 0.0) for m, rt in dterms)
                if vn == "top200_cliff_c":
                    b_cau = float(fsum(lp0 * sol["e"])) + fix_fee + orc_r * float(sol["e"][orc_m].max())
                    sav = b0_orc - b_cau
                    flr_sh = 100.0 * int((al_c & (p <= flr)).sum()) / max(1, int(al_c.sum()))
                    spk = 0.80 * orc_r if al_c[h_pk] else 0.0
                elif vn in ("pwl_90_fixed", "pwl_90_tu+r365"):
                    b0 = float(fsum(lp * be_arr)) + fix_fee
                    sav = b0 - (sol["cost"] + fix_fee)
                    flr_sh = 100.0 * float(add[p <= flr].sum()) / float(add.sum()) if add.sum() > 0 else 0.0
                    spk = 0.80 * float(add[h_pk])
                elif vn == "NCP_mo":
                    b0 = float(fsum(lp * be_arr)) + fix_fee + sum(rt * BASE_MW_E for _, rt in dterms)
                    sav = b0 - (sol["cost"] + fix_fee)
                    flr_sh = 0.0
                    spk = 0.80 * ncp_r
                else:
                    b0 = float(fsum(lp * be_arr)) + fix_fee + sum(rt * BASE_MW_E for _, rt in dterms)
                    sav = b0 - (sol["cost"] + fix_fee)
                    cp_any = np.logical_or.reduce([m for m, _ in dterms])
                    flr_sh = 100.0 * int((cp_any & (p <= flr)).sum()) / max(1, int(cp_any.sum()))
                    spk = 0.80 * float(dterms[0][1])

                sav_ret = 100.0 * sav / orc_sav if orc_sav > 0 else 0.0
                cnl = 100.0 * float((sol["e"] - be_arr) @ mef) / max(1e-6, float(be_arr.sum() * pos_mef))
                cnl_ret = (100.0 * cnl / orc_cnl) if orc_cnl < -0.2 else np.nan
                spk_by_v[vn] = spk
                sr_pct = 100.0 * stat_rev / r_ref
                ar_pct = 100.0 * ae_rev / r_ref
                if vn == "pwl_90_tu+r365":
                    tu_stats.append(sr_pct); tu_savs.append(sav_ret)
                elif vn == "pwl_90_fixed":
                    fx_stats.append(sr_pct); fx_savs.append(sav_ret)
                elif vn == "top200_cliff_c":
                    cl_stats.append(sr_pct); cl_savs.append(sav_ret)
                elif vn == "NCP_mo":
                    nc_stats.append(sr_pct); nc_savs.append(sav_ret)

                cr_s = f"{cnl_ret:6.1f}%" if np.isfinite(cnl_ret) else "   n/a "
                print(f"  {gnm:<13} {prev_y%100:02d}->{yr%100:02d}    {vn:<15} | {sr_pct:5.1f}% | {ar_pct:5.1f}% | {sav_ret:6.1f}% | {cnl:+6.2f}% | {cr_s} | {flr_sh:5.2f}% | {spk:11,.0f}")

            if spk_by_v["pwl_90_tu+r365"] > 0:
                if spk_by_v["top200_cliff_c"] > 0:
                    spk_ratios_cl.append(spk_by_v["top200_cliff_c"] / spk_by_v["pwl_90_tu+r365"])
                spk_ratios_nc.append(spk_by_v["NCP_mo"] / spk_by_v["pwl_90_tu+r365"])
                if g["cp_lbl"]:
                    spk_ratios_cp.append(spk_by_v[g["cp_lbl"]] / spk_by_v["pwl_90_tu+r365"])

            # Dual-fuel free-riding check on latest year of each grid (HP90a Const 2.25 proxy & E-b 2.0/8)
            if yr == yrs_s[-1]:
                gas_f = g["gas_th"] * GAS_EFF_LHV
                for tnm, cop_t, ce_t in (("HP90a", HP90_CONST_COP, 0.8), ("EB2.0", EBOILER_ETA, 2.0)):
                    sn = solve_dispatch(np.ones(T), cop_t, ce_t, TES_MWH, lp0, [(orc_m, r_ref / BASE_MW_E)],
                                        gas_price_fuel=gas_f, floor_mask=(lp0 <= flr), price_scale=ps)
                    sf = solve_dispatch(np.ones(T), cop_t, ce_t, TES_MWH, lp0 + add_tu, [],
                                        gas_price_fuel=gas_f, floor_mask=(lp0 + add_tu <= flr), price_scale=ps)
                    rn_pct = 100.0 * (r_ref / BASE_MW_E * (float(sn["e"][orc_m].max()) if np.any(orc_m) else 0.0)) / r_ref
                    rf_pct = 100.0 * (fix_fee + float(fsum(add_tu * sf["e"]))) / r_ref
                    g_n = 100.0 * float(sn["g"].sum() * GAS_EFF_LHV) / float(T)
                    g_f = 100.0 * float(sf["g"].sum() * GAS_EFF_LHV) / float(T)
                    max_err_all = max(max_err_all, sn["err"], sf["err"])
                    max_sim_all = max(max_sim_all, sn["max_sim"], sf["max_sim"])
                    tot_cuts += sn["n_cuts"] + sf["n_cuts"]
                    df_rows.append((gnm, cur, yr, tnm, rn_pct, g_n, rf_pct, g_f))

            # Advance closed-loop bounded annual true-up
            rev_var_tu = float(fsum(add_tu * be_arr))
            k_tu *= float(np.clip(r_var / max(rev_var_tu, 1.0), 0.7, 1.4))
            nl_hist = np.concatenate([nl_hist, nl])

    print("\n[3] Cross-panel aggregate summary across ALL non-EU rolling transitions (n=" + str(n_trans) + ")")
    for lbl, st, sv in (
        ("top200_cliff_c", cl_stats, cl_savs),
        ("pwl_90_fixed",   fx_stats, fx_savs),
        ("pwl_90_tu+r365", tu_stats, tu_savs),
        ("NCP_mo",         nc_stats, nc_savs),
    ):
        print(f"  {lbl:<15}: Stat%R min/med/max = {min(st):5.1f} / {np.median(st):5.1f} / {max(st):5.1f}% | "
              f"SavRet% min/med/max = {min(sv):5.1f} / {np.median(sv):5.1f} / {max(sv):5.1f}%")
    print(f"  1hSpk/MW reduction of pwl_90_tu+r365: vs top200_cliff {min(spk_ratios_cl):.1f}x-{max(spk_ratios_cl):.1f}x (n={len(spk_ratios_cl)}) | "
          f"vs NCP_mo {min(spk_ratios_nc):.1f}x-{max(spk_ratios_nc):.1f}x | vs 1CP/4CP/5CP {min(spk_ratios_cp):.1f}x-{max(spk_ratios_cp):.1f}x")

    print("\n[4] Dual-fuel hybrid free-riding check (latest year per grid; HP90a Const 2.25 proxy & E-b 2.0/8)")
    for gnm, cur, yr, tnm, rn_p, gn_p, rf_p, gf_p in df_rows:
        print(f"  {gnm:<13} ({cur}, {yr}) {tnm:<5}: naive_t200(a=0) R_ref={rn_p:5.1f}% (Gas={gn_p:5.1f}%) | Fix50+tu+r365 R_ref={rf_p:5.1f}% (Gas={gf_p:5.1f}%)")

    # [5] Synthetic +-10% cumulative NL drift stress test on all 8 full 4-year grids
    print("\n[5] Synthetic +-10% cumulative NL drift (8 full 4-yr grids: AUx4, JP Kyu/Hok, NYISOx2; pwl_90_fixed vs tu+r365)")
    full4 = ("AU SA1", "AU VIC1", "AU NSW1", "AU QLD1", "JP Kyushu", "JP Hokkaido", "NYISO NYC", "NYISO NORTH")
    for dlbl, rate in (("0% (act)", 1.0), ("-10% cum", 0.90 ** (1.0 / 3.0)), ("+10% cum", 1.10 ** (1.0 / 3.0))):
        for mode in ("pwl_90_fixed", "pwl_90_tu+r365"):
            vals = []
            for gnm in full4:
                g = panel[gnm]
                yrs_s = sorted(g["years"])
                r_ref = g["r_ref"]
                fix_fee = r_var = 0.50 * r_ref
                nls = {y: g["years"][y]["nl"] * (rate ** k) for k, y in enumerate(yrs_s)}
                qf, kf = make_pwl_cal(nls[yrs_s[0]], r_var, 0.90)
                kc = kf
                nh = nls[yrs_s[0]].copy()
                for y in yrs_s[1:]:
                    nly = nls[y]
                    ad = make_roll_pwl_adder(nh, nly, kc, 0.90, 8760) if mode == "pwl_90_tu+r365" else kc * np.maximum(0.0, nly - qf)
                    rv = float(fsum(ad * np.full(len(nly), BASE_MW_E)))
                    vals.append(100.0 * (fix_fee + rv) / r_ref)
                    if mode == "pwl_90_tu+r365":
                        kc *= float(np.clip(r_var / max(rv, 1.0), 0.7, 1.4))
                    nh = np.concatenate([nh, nly])
            print(f"  {dlbl:<9} {mode:<15}: 24-cell Stat%R min/med/max = {min(vals):5.1f} / {np.median(vals):5.1f} / {max(vals):5.1f}%")

    # [6] Standalone exact HiGHS MILP floor-bin spot-checks (1 per native currency)
    print("\n[6] Standalone exact HiGHS MILP floor-bin spot-checks (4 native currencies, Fix50+pwl_90_tu+r365)")
    for gnm, yr in (("AU SA1", 2025), ("JP Kyushu", 2025), ("ERCOT HB_WEST", 2025), ("ON IESO", 2024)):
        g = panel[gnm]
        yd = g["years"][yr]
        prev_y = yr - 1
        r_var = 0.50 * g["r_ref"]
        _, kc = make_pwl_cal(g["years"][prev_y]["nl"], r_var, 0.90)
        ad = make_roll_pwl_adder(g["years"][prev_y]["nl"], yd["nl"], kc, 0.90, 8760)
        lp = yd["price"] + g["tax"] + ad
        gs = solve_dispatch(np.ones(len(lp)), 2.5, CAP_E, TES_MWH, lp, [], floor_mask=(lp <= g["floor_val"]), price_scale=g["price_scale"])
        mc, ms, nb = exact_floor_milp(2.5, CAP_E, TES_MWH, lp, g["floor_val"], price_scale=g["price_scale"])
        assert ms < 1e-5 and abs(gs["cost"] - mc) / max(1.0, abs(mc)) < 0.01, f"MILP mismatch {gnm}: {gs['cost']} vs {mc}"
        pct_d = 100.0 * (gs["cost"] - mc) / max(1.0, abs(mc))
        print(f"  {gnm:<13} ({g['cur']}, {yr}, {nb:4d} <=flr bins): guardLP={gs['cost']:,.2f} | MILP={mc:,.2f} | diff={gs['cost']-mc:+.2f} ({pct_d:+.3f}%) | sim={ms:.1e}")

    print(f"\nAudit: transitions={n_trans} | lazy_milp_cuts={tot_cuts} | max|rebill-opt|={max_err_all:.6f} | max_sim={max_sim_all:.2e}")
    print("ALL MULTI_YEAR_GLOBAL SELF-CHECKS PASSED.")


if __name__ == "__main__":
    main()
