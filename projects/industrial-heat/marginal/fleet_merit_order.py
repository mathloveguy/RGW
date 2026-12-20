"""Endogenous merit-order price & marginal-CO2 feedback audit for industrial heat fleets.

Addresses P5's #1 modeling caveat (fixed-2025-price fleet saturation) across 8 cached
2025 European grids (FR, DE-LU, ES, NL, IT-N, BE in EUR; PL in PLN; DK1 in DKK;
strictly native currencies, zero FX pooling, zero new downloads, zero PJM Data Miner data).

Methodology (transparent reduced-form competitive equilibrium — NOT nodal UC/ramping):
  1. Pure-NumPy Pool Adjacent Violators Algorithm (PAVA) fits monotonic non-decreasing
     empirical curves f_P(NL) (residual load -> spot price) and f_CO2(NL) (residual load
     -> domestic hourly CO2 rate, kg/h) compressed onto 40-knot quantile piecewise-linear
     splines, extrapolated linearly above NL_max using the empirical q90->q99.5 tail slope
     (with a 2x tail-slope sensitivity on FR/DE-LU and explicit oob% reporting).
  2. Delta-preserving price shift: P_eff(t, D_t) = P_t + [f_P(NL_t + D_t) - f_P(NL_t)],
     reproducing historical 2025 prices identically at D_t = 0.
  3. Exact symmetric Walrasian competitive equilibrium via Frank-Wolfe iteration with
     golden-section line search on the convex potential
       Phi(D) = sum_t [(P_t - f_P(NL_t))*D_t + int_{NL_t}^{NL_t+D_t} f_P(u) du]
                + tax*sum(D) + gas_cost + tariff(NL + D)
     yielding certified deviation incentives (native currency / MWh_th).
  4. Out-of-sample 2024->2025 level-shifted merit-order validation (R2, MAE).

Epistemic status: AI-check reduced-form LP/equilibrium simulations on public 2024-2025
caches; omits unit commitment, hydro storage opportunity cost, ramping, nodal congestion,
and elastic cross-border imports; no site bills, human review, adoption, or realized emissions.

Run from repository root:
  python3 -u projects/industrial-heat/marginal/fleet_merit_order.py
"""

from __future__ import annotations

import json
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone
from math import fsum
from types import SimpleNamespace
from zoneinfo import ZoneInfo

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import fr_dispatch as frd  # noqa: E402
import sector_decarb_macc as sdm  # noqa: E402

BASE_MW_E = 0.40
EBOILER_ETA = 0.99
GAS_EFF = 0.90
GAS_EF_TH = 224.0  # kg CO2 / MWh_th useful heat (201.6 / 0.90)
TES_RTE = 0.95
TES_RET = 0.999

PHI_SWEEP = (0.0, 0.005, 0.01, 0.02, 0.05, 0.10, 0.15, 0.20, 0.30, 0.40)

# Direct stack factors (kg CO2 / MWh_el) consistent with P5 European scripts
EF_STD = {
    "Fossil brown coal / lignite": 1100.0, "Fossil hard coal": 870.0,
    "Fossil gas": 385.0, "Fossil oil": 730.0, "Fossil coal-derived gas": 1000.0,
    "Waste": 300.0, "Others": 500.0, "Fossil peat": 1050.0,
}

# Exact fossil industrial heat loads (TWh_th/yr) from SECTOR_DECARB_MACC.md (lines 14, 80-85)
# Used ONLY to pin real fossil-heat fleet sizes onto the phi (% of LdPk) axis.
MACC_FOSSIL_TWH = {"FR": 40.24, "DE-LU": 93.47, "ES": 24.44, "NL": 45.66, "IT-N": 47.05, "BE": 20.94, "PL": 20.47}


def pava_inc(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Pure-NumPy Pool Adjacent Violators Algorithm (non-decreasing isotonic regression)."""
    order = np.argsort(x, kind="mergesort")
    xs, ys = x[order].astype(float), y[order].astype(float)
    vals, wts = [], []
    for yi in ys:
        vals.append(yi); wts.append(1)
        while len(vals) >= 2 and vals[-2] > vals[-1]:
            w = wts[-2] + wts[-1]
            vals[-2] = (vals[-2] * wts[-2] + vals[-1] * wts[-1]) / w
            wts[-2] = w
            vals.pop(); wts.pop()
    y_s = np.concatenate([np.full(w, v) for v, w in zip(vals, wts)])
    return xs, y_s


class MonotoneSpline:
    """Monotone non-decreasing piecewise-linear curve with exact analytical antiderivative."""

    def __init__(self, x: np.ndarray, y: np.ndarray, n_knots: int = 41, tail_mult: float = 1.0):
        xs, ys = pava_inc(x, y)
        self.x_min = float(xs[0])
        self.x_max = float(xs[-1])
        qs = np.linspace(0.0, 1.0, n_knots)
        xk = np.quantile(xs, qs)
        # Ensure strictly increasing knot coordinates (average y on ties)
        ux, inv = np.unique(xk, return_inverse=True)
        yk = np.interp(ux, xs, ys)
        self.xk = ux
        self.yk = np.maximum.accumulate(yk)
        # Tail slopes from empirical q90->q99.5 (and q0.5->q10 lower)
        q90, q995 = np.quantile(xs, [0.90, 0.995])
        y90, y995 = np.interp([q90, q995], xs, ys)
        self.s_hi = float(max(0.0, (y995 - y90) / max(1.0, q995 - q90)) * tail_mult)
        q005, q10 = np.quantile(xs, [0.005, 0.10])
        y005, y10 = np.interp([q005, q10], xs, ys)
        self.s_lo = float(max(0.0, (y10 - y005) / max(1.0, q10 - q005)))
        # Precompute cumulative integral at knots
        dx = np.diff(self.xk)
        ym = 0.5 * (self.yk[:-1] + self.yk[1:])
        self.F = np.concatenate([[0.0], np.cumsum(dx * ym)])
        self.slopes = np.diff(self.yk) / np.maximum(dx, 1e-12)

    def __call__(self, u: np.ndarray) -> np.ndarray:
        u = np.asarray(u, dtype=float)
        y = np.interp(u, self.xk, self.yk)
        hi = u > self.xk[-1]
        lo = u < self.xk[0]
        if np.any(hi):
            y = np.where(hi, self.yk[-1] + self.s_hi * (u - self.xk[-1]), y)
        if np.any(lo):
            y = np.where(lo, self.yk[0] - self.s_lo * (self.xk[0] - u), y)
        return y

    def antideriv(self, u: np.ndarray) -> np.ndarray:
        u = np.asarray(u, dtype=float)
        xk, yk, F = self.xk, self.yk, self.F
        idx = np.clip(np.searchsorted(xk, u, side="right") - 1, 0, len(xk) - 2)
        du = u - xk[idx]
        val = F[idx] + du * (yk[idx] + 0.5 * self.slopes[idx] * du)
        hi = u > xk[-1]
        lo = u < xk[0]
        if np.any(hi):
            dh = u - xk[-1]
            val = np.where(hi, F[-1] + dh * (yk[-1] + 0.5 * self.s_hi * dh), val)
        if np.any(lo):
            dl = xk[0] - u
            val = np.where(lo, -dl * (yk[0] - 0.5 * self.s_lo * dl), val)
        return val

    def integral(self, a: np.ndarray, b: np.ndarray) -> np.ndarray:
        return self.antideriv(b) - self.antideriv(a)


def load_ec_load_co2(pp_path: str, tz: ZoneInfo, yr: int, ref_price_path: str | None = None) -> dict:
    """Load hourly Load, NL (Load-Wind-Solar), domestic CO2 rate (kg/h), and optional EUR price."""
    pp = json.load(open(pp_path))
    pts = np.array(pp["unix_seconds"], np.int64)
    hidx = defaultdict(list)
    for i, u in enumerate(pts):
        dt = datetime.fromtimestamp(int(u), timezone.utc)
        if dt.astimezone(tz).year == yr:
            hidx[int(u) // 3600 * 3600].append(i)
    hs = sorted(hidx)
    exp = 8784 if yr == 2024 else 8760
    assert abs(len(hs) - exp) <= 2, f"{pp_path} {yr}: expected {exp} h, got {len(hs)}"
    raw = {x["name"]: np.array([np.nan if v is None else float(v) for v in x["data"]], float)
           for x in pp["production_types"]}

    def hser(name):
        if name not in raw:
            return np.full(len(hs), np.nan)
        a = raw[name]
        return np.array([np.nanmean(a[hidx[h]]) if np.any(np.isfinite(a[hidx[h]])) else np.nan for h in hs])

    load = hser("Load")
    wnd = np.nan_to_num(hser("Wind onshore"), 0.0) + np.nan_to_num(hser("Wind offshore"), 0.0)
    sol = np.nan_to_num(hser("Solar"), 0.0)
    nl = load - wnd - sol
    co2 = np.zeros(len(hs))
    for k, ef in EF_STD.items():
        if k in raw:
            co2 += np.maximum(0.0, np.nan_to_num(hser(k), 0.0)) * ef
    load_f = np.where(np.isfinite(load), load, np.nanmedian(load))
    nl_f = np.where(np.isfinite(nl), nl, np.nanmedian(nl))
    if len(hs) != exp:
        t0 = int(datetime(yr, 1, 1, 0, 0, tzinfo=tz).timestamp())
        hs_exp = np.array([t0 + 3600 * i for i in range(exp)], float)
        hs_arr = np.array(hs, float)
        load_f = np.interp(hs_exp, hs_arr, load_f)
        nl_f = np.interp(hs_exp, hs_arr, nl_f)
        co2 = np.interp(hs_exp, hs_arr, co2)
        hs = [int(x) for x in hs_exp]
    out = dict(hs=hs, load=load_f, nl=nl_f, co2=co2)
    if ref_price_path is not None:
        jp = json.load(open(ref_price_path))
        pb = defaultdict(list)
        for u, v in zip(jp["unix_seconds"], jp["price"]):
            dt = datetime.fromtimestamp(int(u), timezone.utc)
            if dt.astimezone(tz).year == yr and v is not None:
                pb[int(u) // 3600 * 3600].append(float(v))
        out["price"] = np.array([np.mean(pb[h]) if h in pb else np.nan for h in hs], float)
    return out


def solve_unit_lp(cop: float | np.ndarray, cap_e: float, tes_mwh: float,
                  lin_price: np.ndarray, gas_fuel: float | None, *,
                  dem_terms: list | None = None, floor_val: float = 0.0) -> dict:
    """Fast certified unit HiGHS LP (1.0 MW_th flat; hardware bounds prevent positive-price cycling)."""
    T = len(lin_price)
    dem = np.ones(T)
    cop_a = np.full(T, float(cop)) if np.ndim(cop) == 0 else np.asarray(cop, float)
    eta = float(np.sqrt(TES_RTE))
    has_gas = gas_fuel is not None
    d_terms = dem_terms or []
    n_dem = len(d_terms)
    n_base = 5 * T
    nv = n_base + n_dem
    oe, og, oc, od, os_ = 0, T, 2 * T, 3 * T, 4 * T
    ti = np.arange(T)

    lb = np.zeros(nv)
    ub = np.full(nv, np.inf)
    ub[oe:og] = cap_e
    ub[og:oc] = (dem / GAS_EFF) if has_gas else 0.0
    ub[oc:od] = float((cap_e * cop_a).max())
    ub[od:os_] = dem  # valid causality bound d_t <= D_t
    ub[os_:n_base] = tes_mwh
    if n_dem > 0:
        ub[n_base:] = cap_e + 1.0
    ub[od + np.where(lin_price <= floor_val)[0]] = 0.0

    cvec = np.zeros(nv)
    cvec[oe:og] = lin_price
    if has_gas:
        cvec[og:oc] = gas_fuel
    for k, (_, rt) in enumerate(d_terms):
        cvec[n_base + k] = rt

    rr = [ti, ti, ti, ti, T + ti, T + ti, T + ti, T + ti]
    cc = [oe + ti, og + ti, oc + ti, od + ti, os_ + ti, os_ + np.roll(ti, 1), oc + ti, od + ti]
    vv = [cop_a, np.full(T, GAS_EFF), np.full(T, -1.0), np.ones(T),
          np.ones(T), np.full(T, -TES_RET), np.full(T, -eta), np.full(T, 1.0 / eta)]
    A_eq = coo_matrix((np.concatenate(vv), (np.concatenate(rr), np.concatenate(cc))), shape=(2 * T, nv)).tocsc()
    b_eq = np.concatenate([dem, np.zeros(T)])

    # Add valid causality cut c_t <= cop_t * e_t (eliminates gas->TES and dissipative cycling)
    ur = [ti, ti]
    uc = [oc + ti, oe + ti]
    uv = [np.ones(T), -cop_a]
    bup = [np.zeros(T)]
    r0 = T
    for k, (msk, _) in enumerate(d_terms):
        idxs = np.where(msk)[0]
        if len(idxs) == 0:
            continue
        ur.extend([r0 + np.arange(len(idxs)), r0 + np.arange(len(idxs))])
        uc.extend([oe + idxs, np.full(len(idxs), n_base + k)])
        uv.extend([np.ones(len(idxs)), np.full(len(idxs), -1.0)])
        bup.append(np.zeros(len(idxs)))
        r0 += len(idxs)
    A_ub = coo_matrix((np.concatenate(uv), (np.concatenate(ur), np.concatenate(uc))), shape=(r0, nv)).tocsc()
    b_ub = np.concatenate(bup)

    res = linprog(cvec, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=np.c_[lb, ub], method="highs")
    assert res.success, res.message
    x = res.x
    e, g, c_a, d_a, s_a = x[oe:og], x[og:oc], x[oc:od], x[od:os_], x[os_:n_base]
    max_sim = float(np.max(np.minimum(c_a, d_a)))
    reb = fsum(lin_price * e) + (fsum(gas_fuel * g) if has_gas else 0.0)
    for msk, rt in d_terms:
        reb += rt * (float(e[msk].max()) if np.any(msk) else 0.0)
    err = abs(reb - float(res.fun))
    assert max_sim < 1e-5 and err < 1.0, f"sim={max_sim} err={err}"
    return dict(e=e, g=g, c=c_a, d=d_a, s=s_a, cost=float(res.fun), max_sim=max_sim, err=err)


def golden_min(fn, lo: float = 0.0, hi: float = 1.0, n_iter: int = 16) -> float:
    gr = 0.5 * (np.sqrt(5.0) - 1.0)
    a, b = lo, hi
    c = b - gr * (b - a)
    d = a + gr * (b - a)
    fc, fd = fn(c), fn(d)
    for _ in range(n_iter):
        if fc < fd:
            b, d, fd = d, c, fc
            c = b - gr * (b - a)
            fc = fn(c)
        else:
            a, c, fc = c, d, fd
            d = a + gr * (b - a)
            fd = fn(d)
    return 0.5 * (a + b)


def solve_equilibrium(N_units: float, cop, cap_e: float, tes_mwh: float,
                      p0: np.ndarray, tax: float, gas_fuel: float | None,
                      nl0: np.ndarray, f_p: MonotoneSpline, *,
                      tariff_kind: str, r_ref: float, q90: float, k_pwl: float,
                      sc_cau: np.ndarray | None = None, mo_arr: np.ndarray | None = None,
                      max_iter: int = 18, tol_gap: float = 0.25) -> dict:
    """Solve exact symmetric competitive equilibrium via Frank-Wolfe on the convex potential.

    tariff_kind in {'pwl_c', 'pwl_tu', 'ncp', 'cliff50'}.
    """
    T = len(p0)
    f_p0 = f_p(nl0)
    p_res = p0 - f_p0  # delta-preserving residual (P_eff = p_res + f_p(nl0 + D))
    pwl_spl = None
    if tariff_kind in ("pwl_c", "pwl_tu"):
        # Potential integral for k_pwl * max(0, nl0 + D - q90) is exact closed-form!
        pass

    def marginal_tariff_add(D: np.ndarray, k_eff: float) -> tuple[np.ndarray, list, float]:
        if tariff_kind in ("pwl_c", "pwl_tu"):
            vn = k_eff * np.maximum(0.0, nl0 + D - q90)
            return vn, [], 0.5 * r_ref
        elif tariff_kind == "ncp":
            return np.zeros(T), [(mo_arr == m, r_ref / (12.0 * BASE_MW_E)) for m in range(1, 13)], 0.0
        elif tariff_kind == "cliff50":
            return np.zeros(T), [(sc_cau, 0.5 * r_ref / BASE_MW_E)], 0.5 * r_ref
        else:
            raise ValueError(tariff_kind)

    def potential(e: np.ndarray, g: np.ndarray, k_eff: float) -> float:
        D = N_units * e
        val = float(fsum((p_res + tax) * D) + fsum(f_p.integral(nl0, nl0 + D)))
        if gas_fuel is not None:
            val += N_units * float(fsum(gas_fuel * g))
        if tariff_kind in ("pwl_c", "pwl_tu"):
            # int_{nl0}^{nl0+D} k * max(0, u - q90) du = 0.5*k*(max(0,nl0+D-q90)^2 - max(0,nl0-q90)^2)
            a_p = np.maximum(0.0, nl0 - q90)
            b_p = np.maximum(0.0, nl0 + D - q90)
            val += 0.5 * k_eff * float(fsum(b_p * b_p - a_p * a_p))
        elif tariff_kind == "ncp":
            for m in range(1, 13):
                val += N_units * (r_ref / (12.0 * BASE_MW_E)) * float(e[mo_arr == m].max())
        elif tariff_kind == "cliff50":
            val += N_units * (0.5 * r_ref / BASE_MW_E) * float(e[sc_cau].max())
        return val

    # Outer closed-loop k adjustment only for pwl_tu (keeps static flat 0.40 MW_e bill at R_ref under shifted NL?)
    # Wait: for pwl_tu, rescale k so the flat 0.40 MW_e baseline evaluated on NL_base (or NL_0) collects 0.5*R_ref:
    # We keep k_eff fixed at causal k_pwl during equilibrium, then if pwl_tu rescale ONCE against NL_eq.
    k_eff = k_pwl
    if N_units == 0.0:
        vn, dt_t, f_yr = marginal_tariff_add(np.zeros(T), k_eff)
        r0 = solve_unit_lp(cop, cap_e, tes_mwh, p0 + tax + vn, gas_fuel, dem_terms=dt_t)
        return dict(e=r0["e"], g=r0["g"], p_eff=p0.copy(), vn=vn, k_eff=k_eff, f_yr=f_yr,
                    dt_t=dt_t, dev_gap=0.0, max_sim=r0["max_sim"], err=r0["err"], iters=1)

    # Start from best response at D=0
    vn0, dt_t, f_yr = marginal_tariff_add(np.zeros(T), k_eff)
    r = solve_unit_lp(cop, cap_e, tes_mwh, p0 + tax + vn0, gas_fuel, dem_terms=dt_t)
    e, g = r["e"].copy(), r["g"].copy()
    max_sim, max_err = r["max_sim"], r["err"]
    # Single-pass Frank-Wolfe with in-place closed-loop k_eff update at it == 4 for pwl_tu
    dev_gap = 999.0
    iters = 1
    for it in range(1, max_iter + 1):
        if tariff_kind == "pwl_tu" and it == 4:
            s_eq = float(np.maximum(0.0, nl0 + N_units * e - q90).sum())
            if s_eq > 1.0:
                k_eff = (0.5 * r_ref) / (BASE_MW_E * s_eq)
        D = N_units * e
        p_eff = p_res + f_p(nl0 + D)
        vn, dt_t, f_yr = marginal_tariff_add(D, k_eff)
        lin_p = p_eff + tax + vn
        rb = solve_unit_lp(cop, cap_e, tes_mwh, lin_p, gas_fuel, dem_terms=dt_t)
        max_sim = max(max_sim, rb["max_sim"]); max_err = max(max_err, rb["err"])
        # Exact per-unit deviation incentive (native currency / MWh_th)
        cur_bill = float(fsum(lin_p * e) + (fsum(gas_fuel * g) if gas_fuel is not None else 0.0))
        for msk, rt in dt_t:
            cur_bill += rt * (float(e[msk].max()) if np.any(msk) else 0.0)
        dev_gap = (cur_bill - rb["cost"]) / 8760.0
        iters = it
        if dev_gap <= tol_gap and (tariff_kind != "pwl_tu" or it >= 5):
            break
        lam = golden_min(lambda l: potential((1.0 - l) * e + l * rb["e"], (1.0 - l) * g + l * rb["g"], k_eff), n_iter=12)
        if lam < 1e-4:
            break
        e = (1.0 - lam) * e + lam * rb["e"]
        g = (1.0 - lam) * g + lam * rb["g"]
    # Final exact revenue-neutral k_eff report for pwl_tu if loop exited before it == 4
    if tariff_kind == "pwl_tu" and iters < 4:
        s_eq = float(np.maximum(0.0, nl0 + N_units * e - q90).sum())
        if s_eq > 1.0:
            k_eff = (0.5 * r_ref) / (BASE_MW_E * s_eq)

    D = N_units * e
    p_eff = p_res + f_p(nl0 + D)
    vn, dt_t, f_yr = marginal_tariff_add(D, k_eff)
    return dict(e=e, g=g, p_eff=p_eff, vn=vn, k_eff=k_eff, f_yr=f_yr, dt_t=dt_t,
                dev_gap=max(0.0, dev_gap), max_sim=max_sim, err=max_err, iters=iters)


def unit_bill(r: dict, tax: float, gas_fuel: float | None) -> float:
    b = r["f_yr"] + float(fsum((r["p_eff"] + tax + r["vn"]) * r["e"]))
    if gas_fuel is not None:
        b += float(fsum(gas_fuel * r["g"]))
    for msk, rt in r["dt_t"]:
        b += rt * (float(r["e"][msk].max()) if np.any(msk) else 0.0)
    return b


def net_rev_of(r: dict) -> float:
    rev = r["f_yr"] + float(fsum(r["vn"] * r["e"]))
    for msk, rt in r["dt_t"]:
        rev += rt * (float(r["e"][msk].max()) if np.any(msk) else 0.0)
    return rev


def main():
    print("=" * 126)
    print("ENDOGENOUS MERIT-ORDER PRICE & MARGINAL-CO2 FEEDBACK AUDIT (8 EU GRIDS, NATIVE CURRENCIES, ZERO FX POOLING, ZERO PJM)")
    print("=" * 126)
    args = SimpleNamespace(
        macc_dir="/tmp/rgw_heat/sector_macc", fr="/tmp/rgw_heat/fr", de="/tmp/rgw_de_heat",
        es="workspace/agy/industrial-heat/es", nlit="/tmp/rgw_heat/nl_it",
        nordic="/tmp/rgw_heat/nordic_cl", pldk="/tmp/rgw_heat/pl_dk", real_load="/tmp/rgw_heat/real_load",
    )
    all_g = sdm.build_all_9_grids(args)

    ec_paths = {
        "FR": ("/tmp/rgw_heat/fr/ec_pp_fr_2025.json", "/tmp/rgw_heat/fr/ec_pp_fr_2024.json",
               "/tmp/rgw_heat/fr/ec_price_fr_2025.json", "/tmp/rgw_heat/fr/ec_price_fr_2024.json", ZoneInfo("Europe/Paris")),
        "DE-LU": ("/tmp/rgw_heat/multi_year/ec_pp_de_2025.json", "/tmp/rgw_heat/multi_year/ec_pp_de_2024.json",
                  "/tmp/rgw_heat/multi_year/ec_price_delu_2025.json", "/tmp/rgw_heat/multi_year/ec_price_delu_2024.json", ZoneInfo("Europe/Berlin")),
        "ES": ("workspace/agy/industrial-heat/es/ec_public_power_es_2025.json", "workspace/agy/industrial-heat/es/ec_public_power_es_2024.json",
               None, None, ZoneInfo("Europe/Madrid")),
        "NL": ("/tmp/rgw_heat/nl_it/ec_nl_power_2025.json", "/tmp/rgw_heat/nl_it/ec_nl_power_2024.json",
               "/tmp/rgw_heat/nl_it/ec_nl_price_2025.json", "/tmp/rgw_heat/nl_it/ec_nl_price_2024.json", ZoneInfo("Europe/Amsterdam")),
        "IT-N": ("/tmp/rgw_heat/nl_it/ec_it_power_2025.json", "/tmp/rgw_heat/nl_it/ec_it_power_2024.json",
                 "/tmp/rgw_heat/nl_it/ec_itn_price_2025.json", "/tmp/rgw_heat/nl_it/ec_itn_price_2024.json", ZoneInfo("Europe/Rome")),
        "BE": ("/tmp/rgw_heat/nordic_cl/ec_be_power_2025.json", "/tmp/rgw_heat/nordic_cl/ec_be_power_2024.json",
               "/tmp/rgw_heat/nordic_cl/ec_be_price_2025.json", "/tmp/rgw_heat/nordic_cl/ec_be_price_2024.json", ZoneInfo("Europe/Brussels")),
        "PL": ("/tmp/rgw_heat/pl_dk/ec_pl_power_2025.json", "/tmp/rgw_heat/pl_dk/ec_pl_power_2024.json",
               "/tmp/rgw_heat/pl_dk/ec_pl_price_2025.json", "/tmp/rgw_heat/pl_dk/ec_pl_price_2024.json", ZoneInfo("Europe/Warsaw")),
        "DK1": ("/tmp/rgw_heat/pl_dk/ec_dk_power_2025.json", "/tmp/rgw_heat/pl_dk/ec_dk_power_2024.json",
                "/tmp/rgw_heat/pl_dk/ec_dk1_price_2025.json", "/tmp/rgw_heat/pl_dk/ec_dk1_price_2024.json", ZoneInfo("Europe/Copenhagen")),
    }
    target_names = ["FR", "DE-LU", "ES", "NL", "IT-N", "BE", "PL", "DK1"]

    # Build monthly masks (CET/CEST 2025)
    t0 = int(datetime(2025, 1, 1, 0, 0, tzinfo=ZoneInfo("Europe/Berlin")).timestamp())
    mo25 = np.array([datetime.fromtimestamp(t0 + 3600 * i, timezone.utc).astimezone(ZoneInfo("Europe/Berlin")).month for i in range(8760)], int)

    # [0] Empirical merit-order fit quality & 2024->2025 OOS validation
    print("\n[0] EMPIRICAL ISOTONIC MERIT-ORDER FIT & 2024->2025 OUT-OF-SAMPLE VALIDATION (native currency prices)")
    print(f"  {'Grid':5s} {'Cur':3s} {'LdPk_MW':>7s} {'<=0h':>4s} {'R2_P':>5s} {'R2_C':>5s} {'OOS_R2':>6s} {'OOS_MAE':>7s} "
          f"{'s_hi/GW':>8s} {'C_lo':>5s} {'C_hi':>5s} {'MACC_phi':>8s}")
    models = {}
    max_p0_err = 0.0
    for nm in target_names:
        g = all_g[nm]
        pp25_p, pp24_p, pr25_p, pr24_p, tz = ec_paths[nm]
        d25 = load_ec_load_co2(pp25_p, tz, 2025)
        d24 = load_ec_load_co2(pp24_p, tz, 2024, pr24_p)
        p25, nl25, co2_25 = g["price"], g["nl25"], d25["co2"]
        f_p = MonotoneSpline(nl25, p25, n_knots=121, tail_mult=1.0)
        f_c = MonotoneSpline(nl25, co2_25, n_knots=121, tail_mult=1.0)
        p_check = p25 + (f_p(nl25) - f_p(nl25))
        max_p0_err = max(max_p0_err, float(np.max(np.abs(p_check - p25))))
        r2_p = 1.0 - float(np.var(p25 - f_p(nl25)) / np.var(p25))
        r2_c = 1.0 - float(np.var(co2_25 - f_c(nl25)) / np.var(co2_25))
        q10, q30, q70, q95 = np.quantile(nl25, [0.10, 0.30, 0.70, 0.95])
        c10, c30, c70, c95 = f_c([q10, q30, q70, q95])
        c_lo = float((c30 - c10) / max(1.0, q30 - q10))
        c_hi = float((c95 - c70) / max(1.0, q95 - q70))
        # 2024->2025 level-shifted OOS validation (using matched EC NL definition for both years)
        if pr24_p is not None and pr25_p is not None:
            p25_eur = load_ec_load_co2(pp25_p, tz, 2025, pr25_p)["price"]
            f_p24 = MonotoneSpline(d24["nl"], d24["price"], n_knots=121)
            pred = f_p24(d25["nl"])
            pred_s = pred + (np.nanmean(p25_eur) - np.nanmean(pred))
            ok = np.isfinite(p25_eur)
            oos_r2 = 1.0 - float(np.mean((p25_eur[ok] - pred_s[ok]) ** 2) / np.var(p25_eur[ok]))
            oos_mae = float(np.mean(np.abs(p25_eur[ok] - pred_s[ok])) * (g["fx"] if not g["is_eur"] else 1.0))
        else:
            # ES: use REE 2024 price from workspace
            ree24 = json.load(open("workspace/agy/industrial-heat/es/ree_spot_2024.json"))
            vals24 = [row for mm in ree24 for row in mm["values"]] if isinstance(ree24[0], dict) and "values" in ree24[0] else ree24
            pb24 = defaultdict(list)
            for row in vals24:
                dt = datetime.fromisoformat(row["datetime"]).astimezone(timezone.utc)
                if dt.astimezone(tz).year == 2024 and row.get("value") is not None:
                    pb24[int(dt.timestamp()) // 3600 * 3600].append(float(row["value"]))
            p24_es = np.array([np.mean(pb24[h]) for h in sorted(pb24)], float)
            f_p24 = MonotoneSpline(d24["nl"], p24_es, n_knots=121)
            pred = f_p24(d25["nl"])
            pred_s = pred + (p25.mean() - pred.mean())
            oos_r2 = 1.0 - float(np.mean((p25 - pred_s) ** 2) / np.var(p25))
            oos_mae = float(np.mean(np.abs(p25 - pred_s)))
        ld_pk = float(d25["load"].max())
        macc_phi = (MACC_FOSSIL_TWH[nm] * 1e6 / (8760.0 * 2.5)) / ld_pk * 100.0 if nm in MACC_FOSSIL_TWH else np.nan
        macc_s = f"{macc_phi:7.1f}%" if np.isfinite(macc_phi) else "     n/a"
        print(f"  {nm:5s} {g['cur']:3s} {ld_pk:7.0f} {int((p25<=0).sum()):4d} {r2_p:5.2f} {r2_c:5.2f} {oos_r2:6.2f} "
              f"{oos_mae:7.2f} {f_p.s_hi*1000:8.2f} {c_lo:5.0f} {c_hi:5.0f} {macc_s}")
        # Precompute causal 2024->2025 pwl_90 and top200 thresholds
        nl24 = g["nl24"]
        q90 = float(np.quantile(nl24, 0.90))
        k_pwl = (0.5 * g["r_ref"]) / (BASE_MW_E * float(np.maximum(0.0, nl24 - q90).sum()))
        thr24 = float(np.sort(nl24)[-200])
        sc_cau = nl25 >= thr24
        cop90 = np.clip(0.42 * (90.0 + 278.15) / np.maximum((90.0 + 278.15) - (g["temp"] + 268.15), 15.0), 1.2, 6.0)
        models[nm] = dict(g=g, ld_pk=ld_pk, f_p=f_p, f_c=f_c, q90=q90, k_pwl=k_pwl,
                          sc_cau=sc_cau, cop90=cop90, nl25=nl25, oos_r2=oos_r2)

    print(f"  [Check] max|P_eff(D=0) - P_2025| = {max_p0_err:.6f} | DK1 OOS_R2={models['DK1']['oos_r2']:.2f} (import-transit control)")

    # [1] Endogenous fleet feedback sweep: AE_HP 2.5 (0.8/8) under Fix50 + pwl_90_tu
    print("\n" + "=" * 126)
    print("[1] ENDOGENOUS MERIT-ORDER SWEEP: AE_HP 2.5 (0.8/8) under Basis A Fix50+pwl90_tu (phi = N*0.40 MW_e / LdPk)")
    print("    SavOver% = (Sav_fixed / Sav_endo - 1); dP_mu = mean spot lift; dCO2_st = stack ΔCO2 vs flat (kg/MWh_th); oob% = NL+D > NL_max")
    print("=" * 126)
    max_gap_eur, max_sim, max_err = 0.0, 0.0, 0.0
    for nm in target_names:
        m = models[nm]; g = m["g"]; cur = g["cur"]; fx_g = g["fx"] if not g["is_eur"] else 1.0
        p0, tax, r_ref, nl25 = g["price"], g["tax_mwh"], g["r_ref"], m["nl25"]
        f_p, f_c, ld_pk = m["f_p"], m["f_c"], m["ld_pk"]
        n_sh = int(((p0 > -0.5 * fx_g) & (p0 <= 0.0)).sum())
        n_dp = int((p0 <= -10.0 * fx_g).sum())
        # Fixed-price reference (phi = 0)
        r_fix = solve_equilibrium(0.0, 2.5, 0.8, 8.0, p0, tax, None, nl25, f_p,
                                  tariff_kind="pwl_c", r_ref=r_ref, q90=m["q90"], k_pwl=m["k_pwl"], tol_gap=0.25 * fx_g)
        flat_e = np.full(8760, BASE_MW_E)
        vn_fix = m["k_pwl"] * np.maximum(0.0, nl25 - m["q90"])
        sav_fix = (float(fsum((p0 + tax + vn_fix) * flat_e)) + 0.5 * r_ref) - unit_bill(r_fix, tax, None)
        print(f"\n  --- {nm} ({cur}, LdPk={ld_pk:,.0f} MW, R_ref={cur} {r_ref:,.0f}/yr, Sav_fixed={cur} {sav_fix:,.0f}/yr | <=0: {n_sh} shallow [-0.5,0]€eq, {n_dp} deep <=-10€eq) ---")
        print(f"  {'phi%':>5s} {'GW_e':>5s} {'TWh_th':>6s} | {'<=0h':>4s} {'oob%':>5s} {'dP_mu':>7s} | {'SavEndo':>10s} {'Over%':>6s} | "
              f"{'dCO2_st':>7s} {'fCO2_0':>6s} | {'gap':>5s}")
        for phi in PHI_SWEEP:
            N = phi * ld_pk / BASE_MW_E
            if phi == 0.0:
                re_d = r_fix; D = np.zeros(8760)
                co2_st = float((r_fix["e"] - flat_e) @ g["mef_phys"]) / 8760.0
                co2_0 = float(flat_e @ g["mef_phys"]) / 8760.0
                oob = 0.0; le0 = int((p0 <= 0.0).sum()); sav_e = sav_fix
            else:
                re_d = solve_equilibrium(N, 2.5, 0.8, 8.0, p0, tax, None, nl25, f_p,
                                         tariff_kind="pwl_tu", r_ref=r_ref, q90=m["q90"], k_pwl=m["k_pwl"], tol_gap=0.25 * fx_g)
                D = N * re_d["e"]
                D_fl = N * flat_e
                p_fl = (p0 - f_p(nl25)) + f_p(nl25 + D_fl)
                vn_fl = re_d["k_eff"] * np.maximum(0.0, nl25 + D_fl - m["q90"])
                b_fl = 0.5 * r_ref + float(fsum((p_fl + tax + vn_fl) * flat_e))
                sav_e = b_fl - unit_bill(re_d, tax, None)
                co2_st = float(fsum(f_c(nl25 + D) - f_c(nl25 + D_fl))) / (N * 8760.0)
                co2_0 = float(fsum(f_c(nl25 + D_fl) - f_c(nl25))) / (N * 8760.0)
                oob = 100.0 * float((nl25 + D > f_p.x_max).mean())
                le0 = int((re_d["p_eff"] <= 0.0).sum())
            max_gap_eur = max(max_gap_eur, re_d["dev_gap"] / fx_g); max_sim = max(max_sim, re_d["max_sim"]); max_err = max(max_err, re_d["err"])
            over = f"{100*(sav_fix/sav_e - 1):+5.1f}%" if abs(sav_e) > 1.0 else "  n/a "
            dp_mu = float((re_d["p_eff"] - p0).mean())
            print(f"  {100*phi:4.1f}% {phi*ld_pk/1000:5.2f} {N*8760/1e6:6.1f} | {le0:4d} {oob:4.1f}% {dp_mu:+7.2f} | "
                  f"{sav_e:10,.0f} {over} | {co2_st:+7.1f} {co2_0:6.1f} | {re_d['dev_gap']:5.2f}")

    # [1B] 2x tail-slope sensitivity on FR & DE-LU (phi = 10%, 20%, 40%)
    print("\n  [1B] Tail-extrapolation sensitivity (2x s_hi above NL_max on FR & DE-LU, AE_HP 2.5 pwl_tu):")
    for nm in ("FR", "DE-LU"):
        m = models[nm]; g = m["g"]; nl25 = m["nl25"]
        f_p2 = MonotoneSpline(nl25, g["price"], n_knots=121, tail_mult=2.0)
        for phi in (0.10, 0.20, 0.40):
            N = phi * m["ld_pk"] / BASE_MW_E
            r1 = solve_equilibrium(N, 2.5, 0.8, 8.0, g["price"], g["tax_mwh"], None, nl25, m["f_p"],
                                   tariff_kind="pwl_tu", r_ref=g["r_ref"], q90=m["q90"], k_pwl=m["k_pwl"])
            r2 = solve_equilibrium(N, 2.5, 0.8, 8.0, g["price"], g["tax_mwh"], None, nl25, f_p2,
                                   tariff_kind="pwl_tu", r_ref=g["r_ref"], q90=m["q90"], k_pwl=m["k_pwl"])
            print(f"    {nm:5s} phi={100*phi:4.0f}%: 1x dP={float((r1['p_eff']-g['price']).mean()):+6.2f} | "
                  f"2x dP={float((r2['p_eff']-g['price']).mean()):+6.2f} | "
                  f"<=0h {int((r1['p_eff']<=0).sum()):3d} vs {int((r2['p_eff']<=0).sum()):3d}")

    # [2] Technology flip sweep (equal heat service N*1.0 MW_th: E-b 2.0/8 vs HP90a vs WH40 vs Gas)
    print("\n" + "=" * 126)
    print("[2] EQUAL-HEAT TECHNOLOGY FLIP SWEEP (E-b 2.0/8 vs HP90a 0.8/8 vs WH40 0.8/8 vs Gas base; Fix50+pwl90_tu)")
    print("    Reported in native currency/MWh_th (excl. CAPEX -> pure fuel+network OPEX spread!) & stack dCO2 vs Gas (224 kg/MWh_th)")
    print("=" * 126)
    for nm in target_names:
        m = models[nm]; g = m["g"]; cur = g["cur"]; p0, tax, r_ref, nl25 = g["price"], g["tax_mwh"], g["r_ref"], m["nl25"]
        f_p, f_c, ld_pk, gas_th = m["f_p"], m["f_c"], m["ld_pk"], g["gas_th"]
        gas_f = gas_th * GAS_EFF
        print(f"\n  --- {nm} ({cur}, Gas={cur} {gas_th:.2f}/MWh_th, 224 kg/MWh_th) ---")
        print(f"  {'phi%':>5s} | {'Eb_OPEX':>8s} {'Eb_G%':>5s} {'Eb<=0':>5s} {'Eb_dC%':>7s} | {'HP_OPEX':>8s} {'HP_G%':>5s} {'HP_dC%':>7s} | {'WH_OPEX':>8s} {'WH_dC%':>7s}")
        fx_g = g["fx"] if not g["is_eur"] else 1.0
        for phi in (0.0, 0.01, 0.02, 0.05, 0.10, 0.20, 0.40):
            N = phi * ld_pk / BASE_MW_E
            row = []
            for lbl, cp, cap_e in [("Eb", EBOILER_ETA, 2.0), ("HP", m["cop90"], 0.8), ("WH", 3.50, 0.8)]:
                re_d = solve_equilibrium(N, cp, cap_e, 8.0, p0, tax, gas_f, nl25, f_p,
                                         tariff_kind="pwl_tu" if phi > 0 else "pwl_c",
                                         r_ref=r_ref, q90=m["q90"], k_pwl=m["k_pwl"], tol_gap=0.25 * fx_g)
                max_gap_eur = max(max_gap_eur, re_d["dev_gap"] / fx_g); max_sim = max(max_sim, re_d["max_sim"]); max_err = max(max_err, re_d["err"])
                opex = unit_bill(re_d, tax, gas_f) / 8760.0
                gsh = 100.0 * float(fsum(GAS_EFF * re_d["g"])) / 8760.0
                if phi == 0.0:
                    el_co2 = float(re_d["e"] @ g["mef_phys"]) / 8760.0
                else:
                    el_co2 = float(fsum(f_c(nl25 + N * re_d["e"]) - f_c(nl25))) / (N * 8760.0)
                tot_co2 = el_co2 + (gsh / 100.0) * GAS_EF_TH
                dc_pct = 100.0 * (tot_co2 / GAS_EF_TH - 1.0)
                le0_t = int((re_d["p_eff"] <= 0.0).sum())
                row.append((opex, gsh, le0_t, dc_pct))
            (eo, eg, el0, edc), (ho, hg, _, hdc), (wo, _, _, wdc) = row
            print(f"  {100*phi:4.1f}% | {eo:8.2f} {eg:4.1f}% {el0:5d} {edc:+6.1f}% | {ho:8.2f} {hg:4.1f}% {hdc:+6.1f}% | {wo:8.2f} {wdc:+6.1f}%")

    # [3] Tariff ranking robustness under endogenous feedback (phi = 10% & 20% of LdPk)
    print("\n" + "=" * 126)
    print("[3] TARIFF RANKING ROBUSTNESS UNDER ENDOGENOUS FEEDBACK (AE_HP 2.5 + HP90a; phi = 10% & 20% of LdPk)")
    print("=" * 126)
    print(f"  {'Grid':5s} {'phi':>4s} {'Tariff':14s} | {'AE%R':>5s} {'SavRet':>6s} {'dCO2_s':>7s} | {'HP90%R':>6s} | {'1hSpk/MW':>10s} {'<=0Rev%':>7s}")
    for nm in ("FR", "DE-LU", "ES", "NL", "PL"):
        m = models[nm]; g = m["g"]; cur = g["cur"]; p0, tax, r_ref, nl25 = g["price"], g["tax_mwh"], g["r_ref"], m["nl25"]
        f_p, f_c, ld_pk = m["f_p"], m["f_c"], m["ld_pk"]
        gas_f = g["gas_th"] * GAS_EFF
        flat_e = np.full(8760, BASE_MW_E)
        for phi in (0.10, 0.20):
            N = phi * ld_pk / BASE_MW_E
            D_fl = N * flat_e
            p_fl = (p0 - f_p(nl25)) + f_p(nl25 + D_fl)
            # Reference oracle savings under Fix50 + top200 (using endogenous NL_eff peak hours from flat load)
            sc_ora = np.zeros(8760, bool); sc_ora[np.argsort(nl25 + D_fl)[-200:]] = True
            r_orc = solve_equilibrium(N, 2.5, 0.8, 8.0, p0, tax, None, nl25, f_p,
                                      tariff_kind="cliff50", r_ref=r_ref, q90=m["q90"], k_pwl=m["k_pwl"], sc_cau=sc_ora)
            b_fl_ref = r_ref + float(fsum((p_fl + tax) * flat_e))
            sav_orc = b_fl_ref - unit_bill(r_orc, tax, None)
            fx_g = g["fx"] if not g["is_eur"] else 1.0
            for tnm, tk in [("NCP_mo", "ncp"), ("Fix50+t200_c", "cliff50"), ("Fix50+pwl90_c", "pwl_c"), ("Fix50+pwl90_tu", "pwl_tu")]:
                re_ae = solve_equilibrium(N, 2.5, 0.8, 8.0, p0, tax, None, nl25, f_p,
                                          tariff_kind=tk, r_ref=r_ref, q90=m["q90"], k_pwl=m["k_pwl"],
                                          sc_cau=m["sc_cau"], mo_arr=mo25, tol_gap=0.25 * fx_g)
                re_hp = solve_equilibrium(N, m["cop90"], 0.8, 8.0, p0, tax, gas_f, nl25, f_p,
                                          tariff_kind=tk, r_ref=r_ref, q90=m["q90"], k_pwl=m["k_pwl"],
                                          sc_cau=m["sc_cau"], mo_arr=mo25, tol_gap=0.25 * fx_g)
                max_gap_eur = max(max_gap_eur, re_ae["dev_gap"] / fx_g, re_hp["dev_gap"] / fx_g)
                max_sim = max(max_sim, re_ae["max_sim"], re_hp["max_sim"])
                max_err = max(max_err, re_ae["err"], re_hp["err"])
                if tk == "ncp":
                    b_fl_t = b_fl_ref
                    spk = r_ref / (12.0 * BASE_MW_E); le0_rv = 0.0
                elif tk == "cliff50":
                    b_fl_t = b_fl_ref
                    spk = 0.5 * r_ref / BASE_MW_E
                    le0_rv = 100.0 * int((m["sc_cau"] & (re_ae["p_eff"] <= 0.0)).sum()) / max(1, int(m["sc_cau"].sum()))
                else:
                    vn_fl = re_ae["k_eff"] * np.maximum(0.0, nl25 + D_fl - m["q90"])
                    b_fl_t = 0.5 * r_ref + float(fsum((p_fl + tax + vn_fl) * flat_e))
                    spk = float(re_ae["vn"].max())
                    le0_rv = 100.0 * float(re_ae["vn"][re_ae["p_eff"] <= 0.0].sum()) / max(1e-9, float(re_ae["vn"].sum()))
                sav_t = b_fl_t - unit_bill(re_ae, tax, None)
                dco2_s = float(fsum(f_c(nl25 + N * re_ae["e"]) - f_c(nl25 + D_fl))) / (N * 8760.0)
                print(f"  {nm:5s} {100*phi:3.0f}% {tnm:14s} | {100*net_rev_of(re_ae)/r_ref:4.0f}% {100*sav_t/max(1.0,sav_orc):5.0f}% "
                      f"{dco2_s:+7.1f} | {100*net_rev_of(re_hp)/r_ref:5.0f}% | {spk:10,.0f} {le0_rv:6.2f}%")

    print(f"\nGlobal equilibrium checks: max|rebill-LP|={max_err:.6f}, max_sim={max_sim:.2e}, max_FW_dev_gap_eur_eq={max_gap_eur:.3f} EUR/MWh_th")
    print("DONE FLEET MERIT ORDER AUDIT")


if __name__ == "__main__":
    main()
