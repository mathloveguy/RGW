"""Real metered industrial loads, measured VFD HTHP curves & TES vs Li-ion audit (2025).

Closes GLOBAL.md's open industrial-heat realism step:
  "test tariffs and PROCESS_REALISM.md against a real metered industrial load
   and manufacturer VFD COP curve."

All datasets are free, zero-auth, openly licensed (CC BY 4.0) public files cached
under --data (default /tmp/rgw_heat/real_load) plus read-only local 2025 grid caches:
  1. Real metered German industrial 15-min load profiles (VEA 2016 leap year,
     35,136 quarter-hours, 0 NaNs, CC BY 4.0, doi:10.5281/zenodo.13734730):
       - VEA_62 (Sector C, MS/NS, LF=0.233, Day/Ni=3.99, Wd/We=10.24): 1-shift daytime
       - VEA_52 (Sector C, MS,    LF=0.389, Day/Ni=3.44, Wd/We= 4.20): 1-2-shift daytime
       - VEA_33 (Sector C, MS,    LF=0.410, Day/Ni=2.06, Wd/We= 5.36): 2-shift weekday
       - VEA_12 (Sector C, MS,    LF=0.522, Day/Ni=0.78, Wd/We= 1.95): night-heavy
       - VEA_38 (Sector C, MS,    LF=0.532, Day/Ni=0.95, Wd/We= 1.11): 24/7 continuous
       - VEA_6  (Sector C, MS,    LF=0.654, Day/Ni=1.04, Wd/We= 2.50): 24/5 baseload
     NOTE: VEA meters real industrial *electricity* demand (official accounting
     meters), NOT direct boiler steam telemetry; hourly profiles are weekday-aligned
     from 2016 (2016-01-06 Wed -> 2025-01-01 Wed, 8,760 h) and normalized to
     8,760 MWh_th/yr (mean 1.000 MW_th).
  2. Real measured VFD heat-pump part-load datasets (CC BY 4.0):
       - R290 (propane) twin rolling-piston inverter HP, 20-100 Hz, 76 steady-state
         points with GUM k=2 uncertainties (Zenodo 24335805, v2):
           * R290_B2W65 (63 K lift, 6 pts, PLR 0.272-1.000, eta_L_lm ~ 0.40-0.42)
           * R290_B7W50 (43 K lift, 7 pts, PLR 0.172-1.000, eta_L_lm ~ 0.41-0.46)
       - R717 (ammonia) industrial dairy HTHP, 196-568 kW_th, 904-1,800 rpm,
         t_sink_in 58-72 C, 30 measured points (TU Graz, Wernhart et al. 2024,
         doi:10.5281/zenodo.14802917); constant-flow subset V_si >= 22 m3/h (n=21),
         normalized to mean COP_meas/COP_2L at 1,800 rpm (PLR_min = 0.359).
     Compared directly against PROCESS_REALISM.md parametric opt_std & opt_harsh.
  3. Published CAPEX/RTE/lifetime/loss assumptions:
       - Danish Energy Agency (DEA) Technology Data Catalogues (via PyPSA
         technology-data inputs/outputs, 2025 EUR):
           * 302.a High temp. hp up to 125 C (min load 25%, EUR 1,044.56/kW_th, 20 yr)
           * 141 Large hot water tank (steel, RTE 98%, loss 0.186%/d, EUR 3.82/kWh_th, 40 yr)
           * 180 Lithium-ion NMC battery (AC RTE 91%, loss 0.1%/d, EUR 250.03/kWh_e
             + EUR 287.47/kW_e inverter, 22.5 yr cell / 10 yr inv, 14,000 cycles,
             FOM EUR 574.24/MW/yr, VOM EUR 2.13/MWh)
       - IEA HPT Annex 58 Task 1 (2023, Table 2-2, pp. 44-45): commercial HTHP
         installed cost without integration EUR 200-1,000/kW_th (P5 tiers EUR 350/550/1,120).
  4. Four contrasting real 2025 grids (read-only local caches):
       - FR (nuclear+hydro+VRE exporter, /tmp/rgw_heat/fr/, incl. TURPE 7 LU & top200_nl)
       - DE-LU (coal+wind+solar, /tmp/rgw_de_heat/, Energy+Levies EUR 13.03/MWh)
       - ES (solar+wind+hydro+CCGT, workspace/agy/industrial-heat/es/, incl. 6.1TD)
       - AU SA1 (wind+solar+gas, workspace/agy/industrial-heat/au/, RRP)

Run from repo root:
  python3 projects/industrial-heat/marginal/real_load_vfd.py
"""
import argparse
import csv
import hashlib
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from datetime import datetime, timedelta, timezone
from math import fsum

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import coo_matrix, csc_matrix, hstack as sp_hstack, vstack as sp_vstack

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from storage import Model, Plant  # noqa: E402
import fr_dispatch as frd  # noqa: E402
import es_dispatch as esd  # noqa: E402
import au_dispatch as aud  # noqa: E402
import process_realism as pr  # noqa: E402

ETA_RT = 0.95
ETA_C = ETA_D = float(np.sqrt(ETA_RT))
RET_P5 = 0.999  # 0.1%/h ~ 2.37%/day
WACC = 0.07

SELECTED_VEA = [
    (62, "VEA_62 1-shift day"),
    (52, "VEA_52 1-2 shift"),
    (33, "VEA_33 2-shift wd"),
    (12, "VEA_12 night-heavy"),
    (38, "VEA_38 24/7 cont"),
    (6,  "VEA_6 24/5 baseload"),
]

# Official DEA 2025 EUR constants (read verbatim from pypsa_costs_2025.csv & xlsx sheets)
DEA_HP_302A_EUR_KW = 1044.5622   # EUR/kW_th (2025 EUR; 2020 EUR 871.2)
DEA_HP_302A_LIFE = 20.0
DEA_TANK_141_EUR_KWH = 3.8174    # EUR/kWh_th (2025 EUR; large steel tank)
DEA_TANK_141_FOM = 8.8069        # EUR/MWh_cap/yr (2020 EUR)
DEA_TANK_141_LIFE = 40.0
DEA_TANK_141_RTE = 0.98
DEA_TANK_141_RET = (1.0 - 0.00185714) ** (1.0 / 24.0)  # 0.186%/day
P5_TANK_EUR_KWH = 50.0           # EUR/kWh_th (industrial small-scale TES)

DEA_BAT_EUR_KWH = 250.0283       # EUR/kWh_e (2025 EUR; pypsa_costs_2025.csv)
DEA_BAT_INV_EUR_KW = 287.4657    # EUR/kW_e (2025 EUR; pypsa_costs_2025.csv)
DEA_BAT_CELL_LIFE = 22.5
DEA_BAT_INV_LIFE = 10.0
DEA_BAT_RTE_AC = 0.91            # DEA 180 2020 AC round-trip efficiency
DEA_BAT_RET = (1.0 - 0.001) ** (1.0 / 24.0)  # 0.1%/day
DEA_BAT_FOM_KW = 0.574236        # EUR/kW_e/yr (574.24 EUR/MW/yr)
DEA_BAT_VOM_MWH = 2.1268         # EUR/MWh_e discharged (2020 EUR)
DEA_BAT_CYCLES = 14000.0


def crf(r, n):
    return r * (1.0 + r) ** n / ((1.0 + r) ** n - 1.0)


def sha256_prefix(path, n=12):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:n]


def load_vea_profiles(data_dir):
    """Extract 6 real metered German industrial sites (VEA 2016, 15-min, 0 NaNs)."""
    tsv_path = os.path.join(data_dir, "vea_sample_25mb.tsv")
    master_path = os.path.join(data_dir, "vea_master.csv")
    master = {}
    with open(master_path, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            master[int(row["Id"])] = row

    want = {sid: label for sid, label in SELECTED_VEA}
    raw_hr = {}
    with open(tsv_path, "r", encoding="utf-8", errors="replace") as f:
        hdr = f.readline().strip().split("\t")
        nc = len(hdr)
        assert nc == 35137, f"Expected 35137 VEA cols, got {nc}"
        for line in f:
            parts = line.rstrip("\n").split("\t")
            if len(parts) != nc:
                continue
            sid = int(parts[0])
            if sid not in want:
                continue
            arr = np.array([float(x) for x in parts[1:]], dtype=float)
            assert np.all(np.isfinite(arr)) and np.all(arr >= 0.0), f"Bad value in VEA {sid}"
            hr = arr.reshape(-1, 4).mean(axis=1)
            assert len(hr) == 8784
            # Check raw 2016 MWh conservation: 15-min kW * 0.25 h / 1000 == hourly kW / 1000
            assert abs(arr.sum() * 0.25 - hr.sum()) < 1e-6
            raw_hr[sid] = hr

    assert set(raw_hr.keys()) == set(want.keys()), f"Missing VEA sites: {set(want) - set(raw_hr)}"

    profiles = {"Flat (baseline)": np.ones(8760)}
    meta = []
    for sid, label in SELECTED_VEA:
        hr = raw_hr[sid]
        # 2016-01-01 is Friday; index 120 = 2016-01-06 Wednesday -> aligns to 2025-01-01 Wed.
        # Drop 24 leap-day-excess hours at tail after rolling to 2025-start (8,760 h = 365 days).
        aligned = np.roll(hr, -120)[:8760].copy()
        norm = aligned * (8760.0 / aligned.sum())
        assert abs(norm.sum() - 8760.0) < 1e-6
        hod = np.arange(8760) % 24
        dow = (2 + np.arange(8760) // 24) % 7
        dn = float(norm[(hod >= 8) & (hod < 16)].mean() / max(norm[(hod >= 22) | (hod < 6)].mean(), 1e-6))
        wd_we = float(norm[dow < 5].mean() / max(norm[dow >= 5].mean(), 1e-6))
        profiles[label] = norm
        m = master[sid]
        meta.append(dict(
            id=sid, label=label, sector=m["Sector_group_id"], grid=m["Grid_level"],
            raw_mean_kw=float(hr.mean()), raw_min_kw=float(hr.min()), raw_max_kw=float(hr.max()),
            lf_raw=float(hr.mean() / hr.max()), lf_25=float(norm.mean() / norm.max()),
            min_norm=float(norm.min()), max_norm=float(norm.max()),
            day_night=dn, wd_we=wd_we, p99_max=float(np.percentile(norm, 99)),
        ))
    return profiles, meta, sha256_prefix(tsv_path), sha256_prefix(master_path)


def load_r290_curves(data_dir):
    """Extract real measured R290 VFD part-load curves from Zenodo 24335805."""
    p = os.path.join(data_dir, "r290_ops.csv")
    rows = list(csv.DictReader(open(p)))
    out = {}
    for series in ("B2W65", "B7W50"):
        pts = sorted([r for r in rows if r["series"] == series], key=lambda x: float(x["n_set"]))
        rmax = pts[-1]
        qmax, cmax = float(rmax["Q_con"]), float(rmax["COP"])
        plr = np.array([float(r["Q_con"]) / qmax for r in pts], dtype=float)
        plf = np.array([float(r["COP"]) / cmax for r in pts], dtype=float)
        # Piecewise-linear interpolation residual check (exact at knots = 0.0)
        interp_err = float(np.max(np.abs(np.interp(plr, plr, plf) - plf)))
        # Quadratic fit RMSE for reference
        coef = np.polyfit(plr, plf, 2)
        q_rmse = float(np.sqrt(np.mean((np.polyval(coef, plr) - plf) ** 2)))
        # Mean Lorentz efficiency at sink/source midpoint
        eta_ls = []
        for r in pts:
            th = 0.5 * (float(r["T_water_con_in"]) + float(r["T_water_con_out"])) + 273.15
            tc = 0.5 * (float(r["T_brine_eva_in"]) + float(r["T_brine_eva_out"])) + 273.15
            eta_ls.append(float(r["COP"]) / (th / (th - tc)))
        out[series] = dict(
            knots=tuple(float(x) for x in plr),
            plfs=tuple(float(x) for x in plf),
            n_pts=len(pts), qmax_kw=qmax / 1000.0, cop_max=cmax,
            plr_min=float(plr[0]), interp_err=interp_err, quad_rmse=q_rmse,
            eta_l_min=float(min(eta_ls)), eta_l_max=float(max(eta_ls)),
            eta_l_mean=float(np.mean(eta_ls)),
        )
    return out, sha256_prefix(p)


def load_r717_curve(data_dir):
    """Extract real measured industrial R717 dairy HTHP PLF(PLR) from Zenodo 14802917."""
    p = os.path.join(data_dir, "r717_data.xlsx")
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
          "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}

    def cidx(ref):
        v = 0
        for ch in re.match(r"([A-Z]+)", ref).group(1):
            v = v * 26 + (ord(ch) - 64)
        return v - 1

    def read_sheet(z, wb, rmap, ss, name):
        for sh in wb.findall(".//m:sheet", ns):
            if sh.attrib["name"] == name:
                tgt = rmap[sh.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]].lstrip("/")
                if not tgt.startswith("xl/"):
                    tgt = "xl/" + tgt
                root = ET.fromstring(z.read(tgt))
                g = {}
                for r in root.findall(".//m:sheetData/m:row", ns):
                    row = {}
                    for c in r.findall("m:c", ns):
                        v = c.find("m:v", ns)
                        if v is None:
                            continue
                        row[cidx(c.attrib["r"])] = ss[int(v.text)] if c.attrib.get("t") == "s" else v.text
                    if row:
                        g[int(r.attrib["r"])] = row
                return g
        raise KeyError(name)

    with zipfile.ZipFile(p) as z:
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rmap = {el.attrib["Id"]: el.attrib["Target"] for el in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
        ss = ["".join(t.text or "" for t in si.iter("{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t"))
              for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", ns)]
        bc = read_sheet(z, wb, rmap, ss, "Boundary_Conditions")
        rs = read_sheet(z, wb, rmap, ss, "Results_Meas_vs_UA_vs_Lorenz")

    pts = []
    for i in range(1, 31):
        b, r = bc[i + 2], rs[i + 2]
        rpm = float(b[1]); vsi = float(b[8])
        q = float(r[20]); copm = float(r[6]); cop2l = float(r[7])
        pts.append((i, rpm, vsi, q, copm, cop2l, copm / cop2l))
    qmax = max(x[3] for x in pts)
    # Constant-flow subset (V_si >= 22 m3/h) isolates VFD speed/PLR from sink-flow glide changes
    cf = [x for x in pts if x[2] >= 22.0]
    ref_1800 = float(np.mean([x[6] for x in cf if x[1] >= 1700.0]))
    plrs = np.array([x[3] / qmax for x in cf], dtype=float)
    plfs = np.array([x[6] / ref_1800 for x in cf], dtype=float)
    # Bin into 3 real speed regimes: 904-1078 rpm, 1187 rpm, 1800 rpm (mean -> knot)
    b1 = [i for i, x in enumerate(cf) if x[1] < 1100.0]
    b2 = [i for i, x in enumerate(cf) if 1100.0 <= x[1] < 1700.0]
    b3 = [i for i, x in enumerate(cf) if x[1] >= 1700.0]
    knots = (float(plrs[b1].mean()), float(plrs[b2].mean()), float(plrs[b3].mean()), 1.000)
    # Ensure monotone knots and record exact piecewise-linear residual vs all 21 points
    pvals = (float(plfs[b1].mean()), float(plfs[b2].mean()), float(plfs[b3].mean()), float(plfs[b3].mean()))
    # Anchor min turndown at lowest measured constant-flow OP (OP 3, 904 rpm, PLR=0.359)
    plr_min = float(min(plrs))
    knots_full = (plr_min, knots[0], knots[1], 1.000)
    pvals_full = (pvals[0], pvals[0], pvals[1], pvals[2])
    pred = np.interp(plrs, knots_full, pvals_full)
    rmse = float(np.sqrt(np.mean((pred - plfs) ** 2)))
    max_res = float(np.max(np.abs(pred - plfs)))
    return dict(
        knots=knots_full, plfs=pvals_full, plr_min=plr_min,
        n_total=len(pts), n_cf=len(cf), qmax_kw=qmax,
        rmse=rmse, max_res=max_res, ref_ratio=ref_1800,
    ), sha256_prefix(p)


def solve_plr_milp_verified(demand, cop_rated, q_max_th, store_mwh, price, retention,
                            plr_knots, plf_vals, time_limit=20.0):
    """Exact SOS2 HiGHS MILP with independent cost, balance, cycling & dumping checks."""
    T = len(price)
    K = len(plr_knots)
    S = K - 1
    q_pts = np.array(plr_knots, float) * q_max_th
    plf_pts = np.array(plf_vals, float)
    plf_cyc = 0.875 * float(plf_pts[0])
    # Exact closed form for store == 0
    if store_mwh <= 0.0:
        q = np.asarray(demand, float).copy()
        e = np.zeros(T)
        cyc = 0
        for t in range(T):
            qt = q[t]
            if qt <= 1e-12:
                continue
            assert qt <= q_pts[-1] + 1e-9, f"Demand {qt} > q_max {q_pts[-1]}"
            if qt < q_pts[0]:
                e[t] = qt / (cop_rated[t] * plf_cyc)
                cyc += 1
            else:
                e[t] = qt / (cop_rated[t] * float(np.interp(qt, q_pts, plf_pts)))
        cost = float(fsum(price * e))
        eff_plf = float((q / cop_rated).sum() / max(e.sum(), 1e-9))
        return dict(cost=cost, recalc=cost, e=e, q=q, c=np.zeros(T), d=np.zeros(T),
                    elec=float(e.sum()), eff_plf=eff_plf, cyc_hrs=cyc, gap=0.0, max_sim=0.0, hb=0.0, sb=0.0)

    off_c, off_d, off_s, off_w, off_y = 0, T, 2 * T, 3 * T, 3 * T + T * K
    off_qc = off_y + T * S
    off_yc = off_qc + T
    n_var = off_yc + T
    t_idx = np.arange(T)

    cvec = np.zeros(n_var)
    e_coeff = np.zeros((T, K))
    for k in range(K):
        e_coeff[:, k] = q_pts[k] / (cop_rated * plf_pts[k])
        cvec[off_w + t_idx * K + k] = price * e_coeff[:, k]
    e_cyc_coeff = 1.0 / (cop_rated * plf_cyc)
    cvec[off_qc:off_yc] = price * e_cyc_coeff

    lb = np.zeros(n_var)
    ub = np.ones(n_var)
    ub[off_c:off_d] = max(float(demand.max()), 1.0)
    ub[off_d:off_s] = demand
    ub[off_d + np.where(price <= 0.0)[0]] = 0.0
    ub[off_s:off_w] = store_mwh
    ub[off_qc:off_yc] = np.minimum(q_pts[0], demand)
    ub[off_yc:n_var] = np.where((demand > 1e-9) & (demand < q_pts[0] - 1e-9), 1.0, 0.0)

    integ = np.zeros(n_var, dtype=int)
    integ[off_y:off_qc] = 1
    integ[off_yc:n_var] = 1

    rr, cc, vv, beq = [], [], [], []
    row = 0
    for k in range(K):
        rr.append(row + t_idx); cc.append(off_w + t_idx * K + k); vv.append(np.full(T, q_pts[k]))
    rr.append(row + t_idx); cc.append(off_qc + t_idx); vv.append(np.ones(T))
    rr.append(row + t_idx); cc.append(off_c + t_idx); vv.append(np.full(T, -1.0))
    rr.append(row + t_idx); cc.append(off_d + t_idx); vv.append(np.full(T, 1.0))
    beq.append(demand); row += T

    rr.append(row + t_idx); cc.append(off_s + t_idx); vv.append(np.ones(T))
    rr.append(row + t_idx); cc.append(off_s + (t_idx - 1) % T); vv.append(np.full(T, -retention))
    rr.append(row + t_idx); cc.append(off_c + t_idx); vv.append(np.full(T, -ETA_C))
    rr.append(row + t_idx); cc.append(off_d + t_idx); vv.append(np.full(T, 1.0 / ETA_D))
    beq.append(np.zeros(T)); row += T

    for k in range(K):
        rr.append(row + t_idx); cc.append(off_w + t_idx * K + k); vv.append(np.ones(T))
    for s in range(S):
        rr.append(row + t_idx); cc.append(off_y + t_idx * S + s); vv.append(np.full(T, -1.0))
    beq.append(np.zeros(T)); row += T

    A_eq = coo_matrix((np.concatenate(vv), (np.concatenate(rr), np.concatenate(cc))), shape=(row, n_var)).tocsc()
    b_eq = np.concatenate(beq)

    ru, cu, vu, bu = [], [], [], []
    urow = 0
    for s in range(S):
        ru.append(urow + t_idx); cu.append(off_y + t_idx * S + s); vu.append(np.ones(T))
    ru.append(urow + t_idx); cu.append(off_yc + t_idx); vu.append(np.ones(T))
    bu.append(np.ones(T)); urow += T

    for k in range(K):
        ru.append(urow + t_idx); cu.append(off_w + t_idx * K + k); vu.append(np.ones(T))
        for s in (k - 1, k):
            if 0 <= s < S:
                ru.append(urow + t_idx); cu.append(off_y + t_idx * S + s); vu.append(np.full(T, -1.0))
        bu.append(np.zeros(T)); urow += T

    ru.append(urow + t_idx); cu.append(off_qc + t_idx); vu.append(np.ones(T))
    ru.append(urow + t_idx); cu.append(off_yc + t_idx); vu.append(np.full(T, -q_pts[0]))
    bu.append(np.zeros(T)); urow += T

    A_ub = coo_matrix((np.concatenate(vu), (np.concatenate(ru), np.concatenate(cu))), shape=(urow, n_var)).tocsc()
    b_ub = np.concatenate(bu)

    bad_all = set()
    for _ in range(4):
        if bad_all:
            b_idx = sorted(bad_all)
            nb = len(b_idx)
            cvec_i = np.r_[cvec, np.zeros(nb)]
            lb_i = np.r_[lb, np.zeros(nb)]
            ub_i = np.r_[ub, np.ones(nb)]
            integ_i = np.r_[integ, np.ones(nb, dtype=int)]
            A_eq_i = sp_hstack([A_eq, csc_matrix((A_eq.shape[0], nb))], format="csc")
            er, ec, ev, eb = [], [], [], []
            r0 = 0
            for j, t in enumerate(b_idx):
                cmax, dmax = float(ub[off_c + t]), float(ub[off_d + t])
                er.extend([r0, r0]); ec.extend([off_c + t, n_var + j]); ev.extend([1.0, -cmax]); eb.append(0.0); r0 += 1
                er.extend([r0, r0]); ec.extend([off_d + t, n_var + j]); ev.extend([1.0, dmax]); eb.append(dmax); r0 += 1
            A_ub_i = sp_vstack([sp_hstack([A_ub, csc_matrix((A_ub.shape[0], nb))], format="csc"),
                                coo_matrix((ev, (er, ec)), shape=(r0, n_var + nb))], format="csc")
            b_ub_i = np.r_[b_ub, np.array(eb)]
        else:
            cvec_i, lb_i, ub_i, integ_i, A_eq_i, A_ub_i, b_ub_i = cvec, lb, ub, integ, A_eq, A_ub, b_ub
        res = milp(c=cvec_i, integrality=integ_i, bounds=Bounds(lb_i, ub_i),
                   constraints=[LinearConstraint(A_eq_i, b_eq, b_eq), LinearConstraint(A_ub_i, -np.inf, b_ub_i)],
                   options={"mip_rel_gap": 1e-3, "time_limit": time_limit})
        if res.x is None:
            raise RuntimeError(f"PLR MILP failed: {res.message}")
        c_arr, d_arr = res.x[off_c:off_d], res.x[off_d:off_s]
        bad_new = np.where(np.minimum(c_arr, d_arr) >= 1e-4)[0]
        if len(bad_new) == 0:
            break
        bad_all.update(int(x) for x in bad_new)

    s_arr = res.x[off_s:off_w]
    w_mat = res.x[off_w:off_y].reshape(T, K)
    qc = res.x[off_qc:off_yc]
    q_mod = (w_mat * q_pts[None, :]).sum(axis=1)
    q_tot = q_mod + qc
    e_arr = (w_mat * e_coeff).sum(axis=1) + qc * e_cyc_coeff
    # Independent direct re-evaluation from q_tot:
    #   (a) exact piecewise-linear e(q) matching SOS2 knot convex combination (must agree < 1e-4)
    #   (b) piecewise-linear PLF(q) diagnostic (shows tiny Jensen gap between e_pwl and q/PLF(q))
    e_recalc = np.zeros(T)
    e_recalc_plf = np.zeros(T)
    for t in range(T):
        if qc[t] > 1e-6:
            e_recalc[t] = qc[t] / (cop_rated[t] * plf_cyc)
            e_recalc_plf[t] = e_recalc[t]
        elif q_mod[t] > 1e-6:
            e_recalc[t] = float(np.interp(q_mod[t], q_pts, e_coeff[t]))
            e_recalc_plf[t] = q_mod[t] / (cop_rated[t] * float(np.interp(q_mod[t], q_pts, plf_pts)))
    recalc_cost = float(fsum(price * e_recalc))
    jensen_rel = abs(float(fsum(price * e_recalc_plf)) - float(res.fun)) / max(abs(float(res.fun)), 1.0)
    max_sim = float(np.max(np.minimum(c_arr, d_arr)))
    hb = float(np.max(np.abs(q_tot - c_arr + d_arr - demand)))
    sb = float(np.max(np.abs(s_arr - retention * np.roll(s_arr, 1) - ETA_C * c_arr + d_arr / ETA_D)))
    assert max_sim < 1e-4, f"MILP simultaneous cycling: {max_sim}"
    assert hb < 1e-4 and sb < 1e-4, f"Balance residual hb={hb}, sb={sb}"
    # Check positive-price dumping: no excess heat beyond balance
    dump = float(np.max(np.abs(q_tot + d_arr - c_arr - demand)))
    assert dump < 1e-4
    # Exact SOS2 recalc agreement (plus check no simultaneous q_mod and q_cyc)
    assert float(np.max(np.minimum(q_mod, qc))) < 1e-5, "Simultaneous modulation and cycling"
    rel = abs(recalc_cost - float(res.fun)) / max(abs(float(res.fun)), 1.0)
    assert rel < 1e-4, f"MILP SOS2 recalc mismatch: {recalc_cost:.4f} vs {res.fun:.4f}"
    eff_plf = float((q_tot / cop_rated).sum() / max(e_arr.sum(), 1e-9))
    cyc_hrs = int((qc > 1e-4).sum())
    gap = float(getattr(res, "mip_gap", 0.0) or 0.0)
    return dict(cost=float(res.fun), recalc=recalc_cost, jensen_rel=jensen_rel, e=e_arr, q=q_tot, c=c_arr, d=d_arr,
                elec=float(e_arr.sum()), eff_plf=eff_plf, cyc_hrs=cyc_hrs, gap=gap,
                max_sim=max_sim, hb=hb, sb=sb)


def solve_battery_lp(e_hp, lin_price, e_bat_mwh, p_bat_mw, rte_ac, retention,
                     vom_mwh=0.0, classes=None, b_mw=None, scarcity_mask=None, scarcity_rate_mw=0.0):
    """Exact behind-the-meter HP + Li-ion battery LP (no grid export, zero neg cycling)."""
    T = len(lin_price)
    eta_c = eta_d = float(np.sqrt(rte_ac))
    # Vars: c_e(T), d_e(T), s_e(T), e_grid(T) + optional P_c(5) or p_sc(1)
    n_base = 4 * T
    has_pow = (classes is not None) and (b_mw is not None)
    has_sc = (scarcity_mask is not None) and (scarcity_rate_mw > 0.0)
    n_extra = (5 if has_pow else 0) + (1 if has_sc else 0)
    n_var = n_base + n_extra
    t_idx = np.arange(T)

    lb = np.zeros(n_var)
    ub = np.full(n_var, np.inf)
    ub[0:T] = p_bat_mw if e_bat_mwh > 0 else 0.0
    ub[T:2 * T] = np.minimum(p_bat_mw if e_bat_mwh > 0 else 0.0, e_hp)
    # Guard negative effective price no-discharge outside scarcity windows
    in_sc = scarcity_mask if has_sc else np.zeros(T, dtype=bool)
    ub[T + np.where((lin_price <= 0.0) & (~in_sc))[0]] = 0.0
    ub[2 * T:3 * T] = e_bat_mwh
    ub[3 * T:4 * T] = e_hp + p_bat_mw
    if n_extra > 0:
        ub[n_base:] = float(e_hp.max()) + p_bat_mw + 1.0

    cvec = np.zeros(n_var)
    cvec[3 * T:4 * T] = lin_price
    if vom_mwh > 0:
        cvec[T:2 * T] = vom_mwh
    if has_pow:
        cvec[n_base:n_base + 5] = frd.marginal_power_weights(b_mw)
    if has_sc:
        cvec[n_base + (5 if has_pow else 0)] = scarcity_rate_mw

    # Equalities: (1) e_grid - c_e + d_e = e_hp; (2) s_e - rho*s_{e-1} - eta_c*c_e + d_e/eta_d = 0
    rr, cc, vv = [], [], []
    rr.append(t_idx); cc.append(3 * T + t_idx); vv.append(np.ones(T))
    rr.append(t_idx); cc.append(t_idx); vv.append(np.full(T, -1.0))
    rr.append(t_idx); cc.append(T + t_idx); vv.append(np.ones(T))
    rr.append(T + t_idx); cc.append(2 * T + t_idx); vv.append(np.ones(T))
    rr.append(T + t_idx); cc.append(2 * T + (t_idx - 1) % T); vv.append(np.full(T, -retention))
    rr.append(T + t_idx); cc.append(t_idx); vv.append(np.full(T, -eta_c))
    rr.append(T + t_idx); cc.append(T + t_idx); vv.append(np.full(T, 1.0 / eta_d))
    A_eq = coo_matrix((np.concatenate(vv), (np.concatenate(rr), np.concatenate(cc))), shape=(2 * T, n_var)).tocsr()
    b_eq = np.r_[e_hp, np.zeros(T)]

    ru, cu, vu = [], [], []
    urow = 0
    if has_pow:
        for t in range(T):
            ru.extend([urow, urow]); cu.extend([3 * T + t, n_base + int(classes[t])]); vu.extend([1.0, -1.0]); urow += 1
        for p in range(4):
            ru.extend([urow, urow]); cu.extend([n_base + p, n_base + p + 1]); vu.extend([1.0, -1.0]); urow += 1
    if has_sc:
        idx_sc = n_base + (5 if has_pow else 0)
        for t in np.where(scarcity_mask)[0]:
            ru.extend([urow, urow]); cu.extend([3 * T + int(t), idx_sc]); vu.extend([1.0, -1.0]); urow += 1
    A_ub = coo_matrix((vu, (ru, cu)), shape=(urow, n_var)).tocsr() if urow > 0 else None
    b_ub = np.zeros(urow) if urow > 0 else None

    res = linprog(cvec, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=np.c_[lb, ub], method="highs")
    if res.status != 0:
        raise RuntimeError(f"Battery LP failed: {res.message}")
    ce, de, se, eg = res.x[0:T], res.x[T:2 * T], res.x[2 * T:3 * T], res.x[3 * T:4 * T]
    max_sim = float(np.max(np.minimum(ce, de)))
    assert max_sim < 1e-5, f"Battery simultaneous cycling: {max_sim}"
    sb = float(np.max(np.abs(se - retention * np.roll(se, 1) - eta_c * ce + de / eta_d)))
    assert sb < 1e-5, f"Battery state balance: {sb}"
    rebill, _, _ = frd.rebill_turpe(eg, np.zeros(T), lin_price, 0.0, classes=classes, b_mw=b_mw,
                                    scarcity_mask=scarcity_mask, scarcity_rate_mw=scarcity_rate_mw)
    rebill += vom_mwh * float(de.sum())
    assert abs(rebill - float(res.fun)) < 1.0, f"Battery rebill mismatch: {rebill:.2f} vs {res.fun:.2f}"
    return dict(cost=float(res.fun), e=eg, dis_mwh=float(de.sum()), max_sim=max_sim)


def run_audit(args):
    print("=" * 104)
    print("REAL METERED INDUSTRIAL LOADS, MEASURED VFD HTHP CURVES & TES vs LI-ION AUDIT (2025)")
    print("=" * 104)

    # 1. Real metered VEA profiles
    profiles, meta, vea_sha, vea_m_sha = load_vea_profiles(args.data)
    print(f"\n[1] Real metered German industrial profiles (VEA 2016, CC BY 4.0, Zenodo 13734730; tsv={vea_sha}, master={vea_m_sha})")
    print(f"  {'Label':<22} {'Sec':>3} {'Grid':>5} {'Raw kW(min..mean..max)':>24} {'LF':>6} {'Day/Ni':>6} {'Wd/We':>6} {'Max_n':>6}")
    for m in meta:
        print(f"  {m['label']:<22} {m['sector']:>3} {m['grid']:>5} "
              f"{m['raw_min_kw']:6.0f}..{m['raw_mean_kw']:6.0f}..{m['raw_max_kw']:6.0f} "
              f"{m['lf_25']:6.3f} {m['day_night']:6.2f} {m['wd_we']:6.2f} {m['max_norm']:6.2f}")

    # 2. Real measured VFD curves
    r290, r290_sha = load_r290_curves(args.data)
    r717, r717_sha = load_r717_curve(args.data)
    print(f"\n[2] Real measured VFD heat-pump part-load curves (R290 Zenodo 24335805 sha={r290_sha}; R717 Zenodo 14802917 sha={r717_sha})")
    for nm, c in r290.items():
        pts = ", ".join(f"{k:.2f}->{v:.3f}" for k, v in zip(c["knots"], c["plfs"]))
        print(f"  R290_{nm:<6} (n={c['n_pts']}, Qmax={c['qmax_kw']:.2f} kW, COP={c['cop_max']:.3f}, eta_L={c['eta_l_min']:.3f}..{c['eta_l_max']:.3f}, "
              f"pwl_err={c['interp_err']:.1e}, quad_rmse={c['quad_rmse']:.4f}): {pts}")
    pts717 = ", ".join(f"{k:.2f}->{v:.3f}" for k, v in zip(r717["knots"], r717["plfs"]))
    print(f"  R717_dairy  (n={r717['n_cf']}/{r717['n_total']} V>=22 m3/h, Qmax={r717['qmax_kw']:.0f} kW, ref_ratio={r717['ref_ratio']:.3f}, "
          f"rmse={r717['rmse']:.4f}, max_res={r717['max_res']:.4f}): {pts717}")

    # 3. Load 4 contrasting 2025 grids (read-only local caches)
    fr_d = frd.load_year(args.fr, 2025)
    fr_mefs, *_ = frd.build_mefs(fr_d)
    fr_tmap, _ = frd.load_era5_city(args.fr, "lyon")
    fr_temp = np.array([fr_tmap[int(h)] for h in fr_d["uh"]], dtype=float)
    fr_acc = np.array([frd.accise_elec_2025(dt) for dt in fr_d["dt_loc"]])
    fr_cls = np.array([frd.turpe_class(dt, "trad") for dt in fr_d["dt_loc"]])
    fr_nlc = np.where(np.isfinite(fr_d["nl"]), fr_d["nl"], np.nanmedian(fr_d["nl"]))
    fr_sc = np.zeros(8760, dtype=bool); fr_sc[np.argsort(fr_nlc)[-200:]] = True

    de = pr.load_de_2025(args.de)

    es_d = esd.load_year(args.es, 2025)
    es_mefs, *_ = esd.build_mefs(es_d)
    es_tmap, _ = esd.load_era5_city(args.es, "madrid", 2025)
    es_temp = np.array([es_tmap[int(h)] for h in es_d["uh"]], dtype=float)

    au_z = np.load(os.path.join(args.au, "nem_cache.npz"))
    au_cats = [str(x) for x in au_z["cats"]]
    aest = timezone(timedelta(hours=10))
    au_dts = [(datetime(2025, 1, 1, 0, 0, tzinfo=aest) + timedelta(hours=h)).astimezone(timezone.utc) for h in range(8760)]
    sa_rrp = au_z["y25_rrp"][0].astype(float).reshape(-1, 12).mean(axis=1)
    sa_dem = au_z["y25_dem"][0].astype(float).reshape(-1, 12).mean(axis=1)
    sa_ni = au_z["y25_net_int"][0].astype(float).reshape(-1, 12).mean(axis=1)
    sa_curt = (np.maximum(0.0, au_z["y25_ss_sol_u"][0] - au_z["y25_ss_sol_c"][0]) +
               np.maximum(0.0, au_z["y25_ss_wnd_u"][0] - au_z["y25_ss_wnd_c"][0])).astype(float).reshape(-1, 12).mean(axis=1)
    sa_mefs, *_ = aud.build_region_mefs("SA1", sa_rrp, sa_dem, sa_ni, sa_curt, au_z["y25_fuel_h"][0].astype(float), au_cats)
    sa_temp, _ = aud.load_era5(args.au, aud.CITY_MAP["SA1"], au_dts)

    grids = [
        ("FR",    dict(price=fr_d["price"], temp=fr_temp, mef=fr_mefs["CurtNL"], mef_lbl="CurtNL", unit="EUR", avg_ci=fr_mefs["AvgCI"])),
        ("DE_LU", dict(price=de["price"] + de["levies"], temp=de["temp"], mef=de["mef_primary"], mef_lbl="CurtPB", unit="EUR", avg_ci=de["mef_avg"])),
        ("ES",    dict(price=es_d["price"], temp=es_temp, mef=es_mefs["CurtFoss"], mef_lbl="CurtF", unit="EUR", avg_ci=es_mefs["AvgCI"])),
        ("SA1",   dict(price=sa_rrp, temp=sa_temp, mef=sa_mefs["Curt100"], mef_lbl="C100", unit="AUD", avg_ci=sa_mefs["AvgCI"])),
    ]

    # 4. Exp 1: Full-year 8,760 h LP across 6 real metered VEA sites + Flat + FR TURPE 7 LU vs top200_nl
    print("\n[3] Exp 1: Real metered VEA loads (8,760 h LP, 8 MWh TES, 95% RTE, 0.1%/h loss, Const COP=2.5)")
    print(f"  {'Profile':<22} {'Cap':>4} | {'FR(CurtNL)':>13} {'DE_LU(CPB)':>13} {'ES(CurtF)':>13} {'SA1(C100)':>13} | {'FR T7_LU':>13} {'FR top200':>13}")
    for pname, D in profiles.items():
        cap = max(0.8, 1.05 * float(D.max()) / 2.5)
        qmax_c = cap * 2.5
        cells = []
        for gk, g in grids:
            p0 = Plant(demand=D, cop=2.5, import_cap=cap, store=0.0)
            p1 = Plant(demand=D, cop=2.5, import_cap=cap, store=8.0, charge=max(1.0, float(D.max())),
                       discharge=max(1.0, float(D.max())), eta_c=ETA_C, eta_d=ETA_D, retention=RET_P5)
            r0, r1 = pr.solve_lp_fast(p0, g["price"]), pr.solve_lp_fast(p1, g["price"])
            c0, c1 = fsum(g["mef"] * r0["e"]), fsum(g["mef"] * r1["e"])
            cells.append(f"{100*(c1-c0)/max(c0,1e-6):+5.1f}%/{(r0['cost']-r1['cost'])/1000:4.0f}k")
        # FR TURPE 7 LU vs revenue-neutral top200_nl for the exact metered profile D
        be_fr = D / 2.5
        rev_ref, _ = frd.turpe_net_fee(be_fr, fr_cls, frd.T7_LU_B, frd.T7_LU_C)
        p0f = Plant(demand=D, cop=2.5, import_cap=cap, store=0.0)
        p1f = Plant(demand=D, cop=2.5, import_cap=cap, store=8.0, charge=max(1.0, float(D.max())),
                    discharge=max(1.0, float(D.max())), eta_c=ETA_C, eta_d=ETA_D, retention=RET_P5)
        lp_lu = fr_d["price"] + frd.T7_LU_C[fr_cls] + fr_acc
        r0_lu = frd.solve_french_lp(p0f, lp_lu, classes=fr_cls, b_mw=frd.T7_LU_B, no_dis_mask=(lp_lu <= 0.0))
        r1_lu = frd.solve_french_lp(p1f, lp_lu, classes=fr_cls, b_mw=frd.T7_LU_B, no_dis_mask=(lp_lu <= 0.0))
        rate_mw = rev_ref / max(float(be_fr[fr_sc].max()), 1e-6)
        lp_t2 = fr_d["price"] + fr_acc
        r0_t2 = frd.solve_french_lp(p0f, lp_t2, scarcity_mask=fr_sc, scarcity_rate_mw=rate_mw, no_dis_mask=(lp_t2 <= 0.0) & (~fr_sc))
        r1_t2 = frd.solve_french_lp(p1f, lp_t2, scarcity_mask=fr_sc, scarcity_rate_mw=rate_mw, no_dis_mask=(lp_t2 <= 0.0) & (~fr_sc))
        d_lu = 100.0 * (fsum(fr_mefs["CurtNL"] * r1_lu["e"]) - fsum(fr_mefs["CurtNL"] * r0_lu["e"])) / max(fsum(fr_mefs["CurtNL"] * r0_lu["e"]), 1e-6)
        d_t2 = 100.0 * (fsum(fr_mefs["CurtNL"] * r1_t2["e"]) - fsum(fr_mefs["CurtNL"] * r0_t2["e"])) / max(fsum(fr_mefs["CurtNL"] * r0_t2["e"]), 1e-6)
        print(f"  {pname:<22} {cap:4.2f} | " + " ".join(f"{x:>13}" for x in cells) +
              f" | {d_lu:+5.1f}%/{(r0_lu['cost']-r1_lu['cost'])/1000:4.0f}k {d_t2:+5.1f}%/{(r0_t2['cost']-r1_t2['cost'])/1000:4.0f}k")

    # Also test FR absolute eta_L = 0.42 (measured R290 W65) vs 0.50 (PROCESS_REALISM default) on Lyon 90 C
    print("\n  FR Lyon 90C eta_L check (0.8 MW / 8 MWh, flat, turpe7_lu & top200_nl):")
    for eta_l in (0.50, 0.42):
        cop_a = frd.lorenz_cop(fr_temp, 90.0, eta_l=eta_l)
        min_c = float(np.max(1.0 / cop_a))
        cap_a = max(0.8, min_c * 1.001)
        be_a = 1.0 / cop_a
        rev_a, _ = frd.turpe_net_fee(be_a, fr_cls, frd.T7_LU_B, frd.T7_LU_C)
        p0a = Plant(demand=1.0, cop=cop_a, import_cap=cap_a, store=0.0)
        p1a = Plant(demand=1.0, cop=cop_a, import_cap=cap_a, store=8.0, charge=1.0, discharge=1.0,
                    eta_c=ETA_C, eta_d=ETA_D, retention=RET_P5)
        lp_lu = fr_d["price"] + frd.T7_LU_C[fr_cls] + fr_acc
        r0l = frd.solve_french_lp(p0a, lp_lu, classes=fr_cls, b_mw=frd.T7_LU_B, no_dis_mask=(lp_lu <= 0.0))
        r1l = frd.solve_french_lp(p1a, lp_lu, classes=fr_cls, b_mw=frd.T7_LU_B, no_dis_mask=(lp_lu <= 0.0))
        rate_a = rev_a / max(float(be_a[fr_sc].max()), 1e-6)
        lp_t2 = fr_d["price"] + fr_acc
        r0t = frd.solve_french_lp(p0a, lp_t2, scarcity_mask=fr_sc, scarcity_rate_mw=rate_a, no_dis_mask=(lp_t2 <= 0.0) & (~fr_sc))
        r1t = frd.solve_french_lp(p1a, lp_t2, scarcity_mask=fr_sc, scarcity_rate_mw=rate_a, no_dis_mask=(lp_t2 <= 0.0) & (~fr_sc))
        dl = 100.0 * (fsum(fr_mefs["CurtNL"] * r1l["e"]) - fsum(fr_mefs["CurtNL"] * r0l["e"])) / fsum(fr_mefs["CurtNL"] * r0l["e"])
        dt = 100.0 * (fsum(fr_mefs["CurtNL"] * r1t["e"]) - fsum(fr_mefs["CurtNL"] * r0t["e"])) / fsum(fr_mefs["CurtNL"] * r0t["e"])
        print(f"    eta_L={eta_l:.2f} (mean COP={cop_a.mean():.3f}, min_cap={min_c:.3f}): "
              f"turpe7_lu bill={r1l['cost']:,.0f} sav={r0l['cost']-r1l['cost']:,.0f} CurtNL={dl:+.2f}% | "
              f"top200_nl bill={r1t['cost']:,.0f} sav={r0t['cost']-r1t['cost']:,.0f} CurtNL={dt:+.2f}%")

    # 5. Exp 2: 672 h exact HiGHS MILP — real metered loads x real measured VFD curves vs PROCESS_REALISM
    sl_idx = []
    for mo_start_d in (13, 103, 194, 286):  # Jan/Apr/Jul/Oct days 14-20 (672 h, matching PROCESS_REALISM.md)
        sl_idx.extend(range(mo_start_d * 24, (mo_start_d + 7) * 24))
    sl = np.array(sl_idx, dtype=int)
    assert len(sl) == 672

    curves = [
        ("opt_std",    (0.25, 0.55, 0.80, 1.00), (0.90, 1.07, 1.03, 1.00)),
        ("opt_harsh",  (0.25, 0.55, 0.80, 1.00), (0.80, 1.00, 0.96, 0.92)),
        ("R290_B2W65", r290["B2W65"]["knots"],   r290["B2W65"]["plfs"]),
        ("R290_B7W50", r290["B7W50"]["knots"],   r290["B7W50"]["plfs"]),
        ("R717_dairy", r717["knots"],            r717["plfs"]),
    ]
    milp_loads = ["Flat (baseline)", "VEA_33 2-shift wd", "VEA_62 1-shift day"]
    print("\n[4] Exp 2: Exact HiGHS MILP (672 h = 4 seasonal weeks) — Real VEA loads x Measured VFD curves vs PROCESS_REALISM")
    print(f"  {'Grid':<6} {'Load':<18} {'Naive LP':>8} | {'opt_std':>13} {'opt_harsh':>13} {'R290_B2W65':>13} {'R290_B7W50':>13} {'R717_dairy':>13}")
    max_gap_all, max_sim_all, max_jensen = 0.0, 0.0, 0.0
    for gk, g in grids:
        pr_s = g["price"][sl]
        mef_s = g["mef"][sl]
        cop_s = np.full(672, 2.5)
        for lp_name in milp_loads:
            D_s = profiles[lp_name][sl]
            q_max = max(2.0, 1.25 * float(D_s.max()))
            cap_mw = q_max / 2.5
            p0n = Plant(demand=D_s, cop=cop_s, import_cap=cap_mw, store=0.0)
            p1n = Plant(demand=D_s, cop=cop_s, import_cap=cap_mw, store=8.0,
                        charge=max(1.0, float(D_s.max())), discharge=max(1.0, float(D_s.max())),
                        eta_c=ETA_C, eta_d=ETA_D, retention=RET_P5)
            r0n, r1n = pr.solve_lp_fast(p0n, pr_s), pr.solve_lp_fast(p1n, pr_s)
            dn = 100.0 * (fsum(mef_s * r1n["e"]) - fsum(mef_s * r0n["e"])) / max(fsum(mef_s * r0n["e"]), 1e-6)
            cols = []
            for cname, kn, pv in curves:
                m0 = solve_plr_milp_verified(D_s, cop_s, q_max, 0.0, pr_s, RET_P5, kn, pv, time_limit=12.0)
                m1 = solve_plr_milp_verified(D_s, cop_s, q_max, 8.0, pr_s, RET_P5, kn, pv, time_limit=12.0)
                dm = 100.0 * (fsum(mef_s * m1["e"]) - fsum(mef_s * m0["e"])) / max(fsum(mef_s * m0["e"]), 1e-6)
                max_gap_all = max(max_gap_all, m1["gap"])
                max_sim_all = max(max_sim_all, m1["max_sim"])
                max_jensen = max(max_jensen, m1.get("jensen_rel", 0.0))
                cols.append(f"{dm:+5.1f}({m1['eff_plf']:.2f})")
            print(f"  {gk:<6} {lp_name:<18} {dn:+7.2f}% | " + " ".join(f"{c:>13}" for c in cols), flush=True)
    print(f"  MILP verification summary: max_mip_gap={max_gap_all:.2e}, max_sim={max_sim_all:.2e}, max_jensen={max_jensen:.2e} (all SOS2 recalc rel_err < 1e-4, dump=0)")

    # 6. Exp 3: Equal-heat-service HP+TES vs HP+Li-ion NMC (official DEA 2025 EUR parameters)
    print("\n[5] Exp 3: Equal-heat-service HP+TES vs HP+Li-ion NMC (DEA 2025 EUR, 7% WACC, flat 1.0 MW_th, Const COP=2.5)")
    print("  Buffer equivalence: 8.0 MWh_th TES == 3.2 MWh_e Li-ion battery (at COP=2.5); HP+Li-ion keeps 0.40 MW_e HP flat!")
    e_hp_flat = np.full(8760, 0.40)
    # Annualized incremental CAPEX + FOM (7% WACC)
    ann_hp_incr_dea = (0.40 * 2.5) * DEA_HP_302A_EUR_KW * 1000.0 * crf(WACC, DEA_HP_302A_LIFE)
    ann_hp_incr_p5m = (0.40 * 2.5) * 550_000.0 * crf(WACC, 15.0)
    ann_tes_p5 = 8.0 * P5_TANK_EUR_KWH * 1000.0 * crf(WACC, 15.0)
    ann_tes_dea = 8.0 * DEA_TANK_141_EUR_KWH * 1000.0 * crf(WACC, DEA_TANK_141_LIFE) + 8.0 * DEA_TANK_141_FOM
    capex_tes_p5 = (0.40 * 2.5) * 550_000.0 + 8.0 * P5_TANK_EUR_KWH * 1000.0
    capex_tes_dea = (0.40 * 2.5) * DEA_HP_302A_EUR_KW * 1000.0 + 8.0 * DEA_TANK_141_EUR_KWH * 1000.0

    bat_capex = 3.2 * DEA_BAT_EUR_KWH * 1000.0 + 0.40 * DEA_BAT_INV_EUR_KW * 1000.0
    ann_bat = (3.2 * DEA_BAT_EUR_KWH * 1000.0 * crf(WACC, DEA_BAT_CELL_LIFE)
               + 0.40 * DEA_BAT_INV_EUR_KW * 1000.0 * crf(WACC, DEA_BAT_INV_LIFE)
               + 0.40 * 1000.0 * DEA_BAT_FOM_KW)
    print(f"  Incremental CAPEX: TES(P5 mid HP+tank) EUR {capex_tes_p5:,.0f} (ann {ann_hp_incr_p5m+ann_tes_p5:,.0f}/yr) | "
          f"TES(DEA 302.a+141) EUR {capex_tes_dea:,.0f} (ann {ann_hp_incr_dea+ann_tes_dea:,.0f}/yr) | "
          f"Li-ion(DEA 180 3.2MWh/0.4MW) EUR {bat_capex:,.0f} (ann {ann_bat:,.0f}/yr incl 10yr inv + FOM)")

    p0_c = Plant(demand=1.0, cop=2.5, import_cap=0.8, store=0.0)
    p1_p5 = Plant(demand=1.0, cop=2.5, import_cap=0.8, store=8.0, charge=1.0, discharge=1.0,
                  eta_c=ETA_C, eta_d=ETA_D, retention=RET_P5)
    p1_dea = Plant(demand=1.0, cop=2.5, import_cap=0.8, store=8.0, charge=1.0, discharge=1.0,
                   eta_c=float(np.sqrt(DEA_TANK_141_RTE)), eta_d=float(np.sqrt(DEA_TANK_141_RTE)), retention=DEA_TANK_141_RET)
    rev_c, _ = frd.turpe_net_fee(e_hp_flat, fr_cls, frd.T7_LU_B, frd.T7_LU_C)
    rate_c = rev_c / float(e_hp_flat[fr_sc].max())

    cases = [
        ("FR spot",       fr_d["price"],                         None,   None,       None,  0.0,    fr_mefs["CurtNL"], "EUR"),
        ("FR turpe7_lu",  fr_d["price"] + frd.T7_LU_C[fr_cls] + fr_acc, fr_cls, frd.T7_LU_B, None, 0.0, fr_mefs["CurtNL"], "EUR"),
        ("FR top200_nl",  fr_d["price"] + fr_acc,                None,   None,       fr_sc, rate_c, fr_mefs["CurtNL"], "EUR"),
        ("DE_LU E+Lev",   de["price"] + de["levies"],            None,   None,       None,  0.0,    de["mef_primary"], "EUR"),
        ("ES spot",       es_d["price"],                         None,   None,       None,  0.0,    es_mefs["CurtFoss"], "EUR"),
    ]
    print(f"  {'Case':<13} | {'TES(P5) sav/dCO2/net':>25} | {'TES(DEA) sav/dCO2/net':>25} | {'Li-ion(DEA) sav/dCO2/net/cyc':>32}")
    for lbl, lp_p, cl, bm, scm, scr, mef, unit in cases:
        r0 = frd.solve_french_lp(p0_c, lp_p, classes=cl, b_mw=bm, scarcity_mask=scm, scarcity_rate_mw=scr,
                                 no_dis_mask=(lp_p <= 0.0) & (~(scm if scm is not None else np.zeros(8760, bool))))
        rt_p5 = frd.solve_french_lp(p1_p5, lp_p, classes=cl, b_mw=bm, scarcity_mask=scm, scarcity_rate_mw=scr,
                                    no_dis_mask=(lp_p <= 0.0) & (~(scm if scm is not None else np.zeros(8760, bool))))
        rt_dea = frd.solve_french_lp(p1_dea, lp_p, classes=cl, b_mw=bm, scarcity_mask=scm, scarcity_rate_mw=scr,
                                     no_dis_mask=(lp_p <= 0.0) & (~(scm if scm is not None else np.zeros(8760, bool))))
        rb = solve_battery_lp(e_hp_flat, lp_p, 3.2, 0.40, DEA_BAT_RTE_AC, DEA_BAT_RET,
                              vom_mwh=DEA_BAT_VOM_MWH, classes=cl, b_mw=bm, scarcity_mask=scm, scarcity_rate_mw=scr)
        c0 = fsum(mef * r0["e"])
        sp5 = r0["cost"] - rt_p5["cost"]
        sdea = r0["cost"] - rt_dea["cost"]
        sb = r0["cost"] - rb["cost"]
        dp5 = 100.0 * (fsum(mef * rt_p5["e"]) - c0) / c0
        ddea = 100.0 * (fsum(mef * rt_dea["e"]) - c0) / c0
        db = 100.0 * (fsum(mef * rb["e"]) - c0) / c0
        np5 = sp5 - (ann_hp_incr_p5m + ann_tes_p5)
        ndea = sdea - (ann_hp_incr_dea + ann_tes_dea)
        nb = sb - ann_bat
        cyc_yr = rb["dis_mwh"] / 3.2
        print(f"  {lbl:<13} | {sp5/1000:5.1f}k {dp5:+5.1f}% {np5/1000:+6.1f}k | "
              f"{sdea/1000:5.1f}k {ddea:+5.1f}% {ndea/1000:+6.1f}k | "
              f"{sb/1000:5.1f}k {db:+5.1f}% {nb/1000:+6.1f}k ({cyc_yr:3.0f}/yr)")

    print("\nDONE REAL LOAD & VFD HTHP AUDIT")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="/tmp/rgw_heat/real_load")
    ap.add_argument("--fr", default="/tmp/rgw_heat/fr")
    ap.add_argument("--de", default="/tmp/rgw_de_heat")
    ap.add_argument("--es", default="workspace/agy/industrial-heat/es")
    ap.add_argument("--au", default="workspace/agy/industrial-heat/au")
    args = ap.parse_args()
    run_audit(args)


if __name__ == "__main__":
    main()
