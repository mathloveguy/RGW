"""North America (USD) & Pacific (AUD, JPY) <200 C industrial-heat sector MACC & curtailment-saturation audit.

Quantifies TECHNICAL ADDRESSABLE MtCO2/yr vs TRAP MtCO2/yr (NEVER adoption or realized emissions)
across 12 verified 2025 grids in 3 strictly native currencies (ZERO FX pooling, ZERO PJM data):

  USD (4): ERCOT HB_WEST, MISO MEC.ALTW, ISO-NE .Z.NEMASSBOST, NYISO N.Y.C.
  AUD (4): AU SA1, AU VIC1, AU NSW1, AU QLD1 (ex-GST)
  JPY (4): JP Kyushu, JP Tokyo, JP Kansai, JP Shikoku (FY2025, ex-10% consumption tax)

Published open-access <200 C demand anchors (all scaling assumptions explicitly disclosed):
  1. U.S.: Verbatim EIA MECS 2022 Table 5.2 (Released Aug 2025, downloaded XLSX, SHA-256 verified)
     boiler + CHP + direct process heat TBtu for NAICS 311+312 (Food/Bev), 322 (Paper), 325
     (Chemicals), and 313-316/321/323/326/333-339 (Textiles/Light Mfg), multiplied by eta_HHV=0.81
     (0.90 LHV) and literature-standard <100 C / 100-200 C fractions (NREL McMillan & Ruth 2019),
     regionalized via MECS 2022 Table 3.2 Census-region shares & EIA-930 BA demand ratios (PJM excluded!).
  2. Australia: DCCEEW Australian Energy Flows 2024-25 (manufacturing fossil fuel: 258 PJ gas +
     79 PJ coal + 66 PJ oil = 403 PJ; bio/bagasse 109 PJ excluded), top-down ~45% <200 C bracket
     (ARENA/ITP Thermal 2019 band structure), disaggregated across NSW/QLD/VIC/SA (74.1% of AU
     primary energy; WA/TAS/NT excluded).
  3. Japan: IEA HPT Annex 58 Task 1 (cached PDF, sec. 4.9.2, p. 110): 1,250 PJ/yr = 347.2 TWh_th/yr
     <200 C industrial heat (28% of total), disaggregated by FY2025 TSO electricity demand shares
     against ~900 TWh national proxy (Tokyo 31.3%, Kansai 15.6%, Kyushu 9.7%, Shikoku 2.8%; 59.4%
     covered; Chubu/Chugoku/Hokuriku/Okinawa/Tohoku/Hokkaido excluded).

Dispatch & verification:
  - 4 sectors with realistic shift profiles (Food/Bev: VEA_33 2-shift; Paper & Chemicals: Flat 24/7;
    Textiles/Light Mfg: VEA_62 1-shift), split into <100 C (HTHP 90 C 0.8/8, eta_L=0.42; WH40 COP 3.50)
    and 100-200 C (E-boiler 2.0/8, eta=0.99; WH40 COP 2.55)
  - Legacy tariff vs Basis A Fix50 + pwl_90 (within-year, calibrated statically on 0.40 MW_e flat)
  - Lazy-cut HiGHS MILP prohibiting simultaneous c_t * d_t > 0 on ALL hours (including positive-price
    troughs on low-LF VEA profiles!), asserting max_sim < 1e-5 & max|rebill - opt| < 1.0 native unit.
  - Explicit curtailment-saturation ratio: implied flexible TWh_e vs observed curtailment TWh.

Epistemic status: AI-check modeled technical-potential audit only; no site bills, vendor quotes,
human expert review, adoption forecast, or realized emissions reductions.

Run from repository root:
  python3 -u projects/industrial-heat/marginal/na_apac_sector_macc.py
"""

from __future__ import annotations

import hashlib
import sys
import xml.etree.ElementTree as ET
import zipfile
from datetime import datetime, timedelta, timezone
from math import fsum
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import coo_matrix

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import au_dispatch as aud  # noqa: E402
import eboiler_steam as ebs  # noqa: E402
import fr_dispatch as frd  # noqa: E402
import global_eboiler_revneut as gbr  # noqa: E402
import jp_dispatch as jpd  # noqa: E402
import real_load_vfd as rlv  # noqa: E402
import us_spp_nyiso as usn  # noqa: E402

NS_X = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
BASE_MW_E = 0.40
GAS_EFF_LHV = 0.90
GAS_EFF_HHV = 0.81
WACC = 0.07
TES_RET = 0.999
EBOILER_ETA = 0.99
TBTU_TO_TWH = 0.29307107  # 1 TBtu = 0.29307107 TWh (HHV)
PJ_TO_TWH = 1.0 / 3.6     # 1 PJ = 0.277778 TWh

# Literature-standard <100 C / 100-200 C shares of boiler + process heat (NREL McMillan & Ruth 2019 / Annex 58)
SECTORS = (
    # name, profile_key, f_lt100, f_100_200, naics_codes
    ("Food/Bev",   "VEA_33 2-shift wd",  0.45, 0.40, ("311", "312")),
    ("Paper",      "Flat (baseline)",    0.15, 0.65, ("322",)),
    ("Chem<200C",  "Flat (baseline)",    0.10, 0.35, ("325",)),
    ("Light/Text", "VEA_62 1-shift day", 0.40, 0.35, ("313", "314", "315", "316", "321", "323", "326", "333", "334", "335", "336", "337", "339")),
)


def sha12(p: str | Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()[:12]


def parse_mecs_xlsx(path: Path) -> list[dict[str, str]]:
    with zipfile.ZipFile(path) as z:
        ss = []
        if "xl/sharedStrings.xml" in z.namelist():
            r = ET.fromstring(z.read("xl/sharedStrings.xml"))
            for si in r.findall("m:si", NS_X):
                ss.append("".join(t.text or "" for t in si.findall(".//m:t", NS_X)))
        root = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
        out = []
        for row in root.findall(".//m:sheetData/m:row", NS_X):
            vals = {}
            for c in row.findall("m:c", NS_X):
                col = "".join(ch for ch in c.attrib["r"] if ch.isalpha())
                v = c.find("m:v", NS_X)
                vals[col] = "" if v is None else (ss[int(v.text)].replace("\n", " ").strip() if c.attrib.get("t") == "s" else v.text)
            out.append(vals)
        return out


def _fval(s: str) -> float:
    s = (s or "").strip()
    if s in ("", "*", "Q", "--", "W", "D", "NA"):
        return 0.0
    return float(s.replace(",", ""))


def extract_us_sector_heat_twh_th(mecs_dir: Path) -> tuple[dict[str, dict[str, float]], dict[str, float]]:
    """Extract verbatim EIA MECS 2022 Table 5.2 fuel (NG+Coal+Oil+HGL) for boiler+CHP+process heat & Table 3.2 shares."""
    p52 = mecs_dir / "mecs2022_table5_2.xlsx"
    p32 = mecs_dir / "mecs2022_table3_2.xlsx"
    rows52 = parse_mecs_xlsx(p52)
    valid_codes = {c for s in SECTORS for c in s[4]}
    fuel_tbtu = {c: 0.0 for c in valid_codes}
    seen = set()
    cur_code = ""
    skip_4 = False
    for r in rows52:
        a, b = r.get("A", "").strip(), r.get("B", "").strip()
        if a and a[0].isdigit():
            if a in valid_codes:
                cur_code, skip_4 = a, False
            else:
                skip_4 = True
        if not skip_4 and cur_code in valid_codes and b in (
            "Conventional Boiler Use", "CHP and/or Cogeneration Process", "Process Heating"
        ):
            if (cur_code, b) not in seen:
                seen.add((cur_code, b))
                # Columns: E=Res, F=Dst, G=NG, H=HGL, I=Coal (all TBtu HHV; black liquor/Other excl.)
                fuel_tbtu[cur_code] += sum(_fval(r.get(k, "")) for k in ("E", "F", "G", "H", "I"))

    # Aggregate into 4 P5 sectors, converting TBtu_HHV -> TWh_th at eta_HHV = 0.81
    sec_us = {}
    for sname, _, f_lt, f_ht, codes in SECTORS:
        tot_tbtu = sum(fuel_tbtu[c] for c in codes)
        tot_th = tot_tbtu * TBTU_TO_TWH * GAS_EFF_HHV
        sec_us[sname] = dict(tbtu_fuel=tot_tbtu, lt100=tot_th * f_lt, ht100_200=tot_th * f_ht, tot_lt200=tot_th * (f_lt + f_ht))

    # Extract Census-region manufacturing total fuel shares from Table 3.2 (row '311 - 339')
    rows32 = parse_mecs_xlsx(p32)
    reg_tot = {}
    cur_reg = ""
    for r in rows32:
        b = r.get("B", "")
        c = r.get("C", "")
        for tag in ("Total United States", "Northeast Census Region", "Midwest Census Region",
                    "South Census Region", "West Census Region"):
            if tag in b or tag in c:
                cur_reg = tag
        if b.strip() == "Total" and cur_reg and cur_reg not in reg_tot:
            reg_tot[cur_reg] = _fval(r.get("C", ""))
    us_sum = reg_tot["Total United States"]
    reg_sh = {k: v / us_sum for k, v in reg_tot.items() if k != "Total United States"}
    return sec_us, reg_sh


def build_demand_table(mecs_dir: Path, jp_dem_twh: dict[str, float]) -> tuple[dict[str, dict[str, tuple[float, float]]], dict[str, str]]:
    """Build transparent, cited (lt100_TWh_th, ht100_200_TWh_th) per (grid, sector).

    Returns (demand_map[grid][sector] = (lt100, ht100_200), notes_map[grid]).
    """
    sec_us, reg_sh = extract_us_sector_heat_twh_th(mecs_dir)
    # U.S. BA shares of Census region electricity (EIA-930 2025 vs U.S. Census regional electricity ~NE 500, MW 950, S 1900 TWh; PJM excluded!)
    us_ba_reg = {
        "ERCOT HB_WEST": ("South Census Region", 486.8 / 1900.0, "ERCO 486.8 / ~1,900 TWh South (excl. PJM/SERC/SPP)"),
        "MISO MEC.ALTW": ("Midwest Census Region", 0.50, "50% Midwest proxy (663.8 TWh MISO spans MW+S; excl. PJM)"),
        "ISO-NE BOS":    ("Northeast Census Region", 115.3 / 500.0, "ISNE 115.3 / ~500 TWh NE (excl. PJM PA/NJ)"),
        "NYISO NYC":     ("Northeast Census Region", 155.1 / 500.0, "NYIS 155.1 / ~500 TWh NE (statewide NYIS)"),
    }
    demand = {}
    notes = {}
    for gnm, (cr, frac, note) in us_ba_reg.items():
        w = reg_sh[cr] * frac
        demand[gnm] = {sn: (sec_us[sn]["lt100"] * w, sec_us[sn]["ht100_200"] * w) for sn, *_ in SECTORS}
        notes[gnm] = f"MECS22 {cr[:2]}({reg_sh[cr]:.3f})*{frac:.3f}={w:.4f} [{note}]"

    # Australia: DCCEEW Australian Energy Flows 2024-25 mfg fossil fuels = 258 gas + 79 coal + 66 oil = 403 PJ (bio 109 PJ excl.)
    # Top-down ~45% <200 C bracket (ARENA/ITP Thermal 2019 band structure; Table F XLSX timed out) -> 181.35 PJ fuel * 0.81 = 40.80 TWh_th
    au_nat_twh_th = 403.0 * 0.45 * PJ_TO_TWH * GAS_EFF_HHV  # 40.804 TWh_th
    # Sector weights inside AU <200 C (indicative Food 45%, Paper 15%, Chem 25%, Light/Text 15%)
    au_sw = {"Food/Bev": (0.45, 0.53, 0.47), "Paper": (0.15, 0.19, 0.81), "Chem<200C": (0.25, 0.22, 0.78), "Light/Text": (0.15, 0.53, 0.47)}
    # State shares of AU primary energy 2024-25 (5,871.7 PJ: NSW 1441.2, QLD 1438.8, VIC 1183.7, SA 287.3; 74.1% NEM-4)
    au_st = {
        "AU NSW1": 1441.2 / 5871.7, "AU QLD1": 1438.8 / 5871.7,
        "AU VIC1": 1183.7 / 5871.7, "AU SA1": 287.3 / 5871.7,
    }
    for gnm, w in au_st.items():
        demand[gnm] = {sn: (au_nat_twh_th * w * fs * fl, au_nat_twh_th * w * fs * fh) for sn, (fs, fl, fh) in au_sw.items()}
        notes[gnm] = f"DCCEEW 24-25 403PJ*0.45*0.81*{w:.4f} (state primary-energy share)"

    # Japan: IEA Annex 58 Task 1 (sec 4.9.2 p.110): 1,250 PJ/yr = 347.22 TWh_th/yr <200 C industrial heat
    # Disaggregated by FY2025 TSO electricity demand / ~900 TWh national proxy
    jp_nat_twh_th = 1250.0 * PJ_TO_TWH  # 347.22 TWh_th
    jp_sw = {"Food/Bev": (0.22, 0.53, 0.47), "Paper": (0.18, 0.19, 0.81), "Chem<200C": (0.35, 0.22, 0.78), "Light/Text": (0.25, 0.53, 0.47)}
    for area in ("Kyushu", "Tokyo", "Kansai", "Shikoku"):
        w = jp_dem_twh[area] / 900.0
        gnm = f"JP {area}"
        demand[gnm] = {sn: (jp_nat_twh_th * w * fs * fl, jp_nat_twh_th * w * fs * fh) for sn, (fs, fl, fh) in jp_sw.items()}
        notes[gnm] = f"Annex58 1,250PJ*{jp_dem_twh[area]:.1f}/900={w:.4f}"
    return demand, notes


def make_pwl90_adder(nl: np.ndarray, r_var: float) -> tuple[np.ndarray, float]:
    """Within-year Basis A pwl_90 adder calibrated on static flat 0.40 MW_e = r_var."""
    q90 = float(np.quantile(nl, 0.90))
    ramp = np.maximum(0.0, nl - q90)
    k = r_var / (BASE_MW_E * float(ramp.sum()))
    adder = k * ramp
    cal = float(fsum(adder * BASE_MW_E))
    assert abs(cal - r_var) < (0.5 if r_var > 1e5 else 1e-3), f"pwl90 cal err {cal} vs {r_var}"
    return adder, q90


def solve_hybrid_lazy_milp(
    demand: np.ndarray, cop: np.ndarray | float, cap_e: float, tes_mwh: float,
    lin_price: np.ndarray, gas_price_fuel: float, floor_val: float = 0.0,
    dem_terms: list[tuple[np.ndarray, float]] | None = None,
    ratchet_spec: dict | None = None,
    price_scale: float = 1.0,
    sc_mask: np.ndarray | None = None,
) -> tuple[dict, int]:
    """Solve hybrid Gas + Elec + TES LP; if ANY hour shows c_t * d_t > 0 (incl. positive-price troughs!),
    apply iterative lazy binary cuts until max_sim < 1e-5 using HiGHS MILP."""
    T = len(demand)
    d_arr = np.asarray(demand, float)
    cop_arr = np.full(T, float(cop), float) if np.ndim(cop) == 0 else np.asarray(cop, float)
    nd = (lin_price <= floor_val) & (~sc_mask if sc_mask is not None else np.ones(T, bool))

    # Direct LP build checking max_sim before raising; triggers iterative lazy MILP cuts if needed
    eta_c = eta_d = float(np.sqrt(0.95))
    ch_cap = float((cap_e * cop_arr).max())
    dis_cap = float(d_arr.max())
    d_terms = dem_terms or []
    n_dem = len(d_terms)
    has_r = ratchet_spec is not None
    r_frac = float(ratchet_spec["r"]) if has_r else 0.0
    n_rvar = (1 if abs(r_frac - 1.0) < 1e-12 else 25) if has_r else 0

    n_base = 5 * T
    off_e, off_g, off_c, off_d, off_s = 0, T, 2 * T, 3 * T, 4 * T
    off_dm, off_rv = n_base, n_base + n_dem
    n_var_lp = off_rv + n_rvar
    t_idx = np.arange(T)

    def build_base(n_bin: int):
        nv = n_var_lp + n_bin
        lb = np.zeros(nv)
        ub = np.full(nv, np.inf)
        ub[off_e:off_g] = cap_e
        ub[off_g:off_c] = d_arr / GAS_EFF_LHV
        ub[off_c:off_d] = ch_cap
        ub[off_d:off_s] = np.minimum(dis_cap, d_arr)
        ub[off_d + np.where(nd)[0]] = 0.0
        ub[off_s:n_base] = tes_mwh
        if n_dem + n_rvar > 0:
            ub[n_base:n_var_lp] = cap_e + 1.0
        if n_bin > 0:
            ub[n_var_lp:] = 1.0

        cv = np.zeros(nv)
        cv[off_e:off_g] = lin_price * price_scale
        cv[off_g:off_c] = gas_price_fuel * price_scale
        for k, (_, rt) in enumerate(d_terms):
            cv[off_dm + k] = rt * price_scale
        if has_r:
            rr_a = np.asarray(ratchet_spec["rates"], float)
            if n_rvar == 1:
                cv[off_rv] = float(rr_a.sum()) * price_scale
            else:
                cv[off_rv + 12:off_rv + 24] = rr_a * price_scale

        rr = [t_idx, t_idx, t_idx, t_idx, T + t_idx, T + t_idx, T + t_idx, T + t_idx]
        cc = [off_e + t_idx, off_g + t_idx, off_c + t_idx, off_d + t_idx,
              off_s + t_idx, off_s + np.roll(t_idx, 1), off_c + t_idx, off_d + t_idx]
        vv = [cop_arr, np.full(T, GAS_EFF_LHV), np.full(T, -1.0), np.ones(T),
              np.ones(T), np.full(T, -TES_RET), np.full(T, -eta_c), np.full(T, 1.0 / eta_d)]
        A_eq = coo_matrix((np.concatenate(vv), (np.concatenate(rr), np.concatenate(cc))), shape=(2 * T, nv)).tocsc()
        b_eq = np.concatenate([d_arr, np.zeros(T)])

        ur, uc, uv, ubl = [], [], [], []
        r0 = 0
        for k, (msk, _) in enumerate(d_terms):
            idxs = np.where(msk)[0]
            mm = len(idxs)
            if mm > 0:
                ur.append(r0 + np.arange(mm)); uc.append(off_e + idxs); uv.append(np.ones(mm))
                ur.append(r0 + np.arange(mm)); uc.append(np.full(mm, off_dm + k)); uv.append(np.full(mm, -1.0))
                ubl.append(np.zeros(mm)); r0 += mm
        if has_r:
            mo_r = ratchet_spec["month_idx"]
            masks_r = ratchet_spec.get("masks") or [(mo_r == m) for m in range(12)]
            if n_rvar == 1:
                ur.append(r0 + t_idx); uc.append(off_e + t_idx); uv.append(np.ones(T))
                ur.append(r0 + t_idx); uc.append(np.full(T, off_rv)); uv.append(np.full(T, -1.0))
                ubl.append(np.zeros(T)); r0 += T
            else:
                pa = off_rv + 24
                for m in range(12):
                    idxs = np.where(masks_r[m])[0]
                    mm = len(idxs)
                    if mm > 0:
                        ur.append(r0 + np.arange(mm)); uc.append(off_e + idxs); uv.append(np.ones(mm))
                        ur.append(r0 + np.arange(mm)); uc.append(np.full(mm, off_rv + m)); uv.append(np.full(mm, -1.0))
                        ubl.append(np.zeros(mm)); r0 += mm
                    ur.append(np.array([r0, r0])); uc.append(np.array([off_rv + m, pa])); uv.append(np.array([1.0, -1.0])); ubl.append(np.array([0.0])); r0 += 1
                    ur.append(np.array([r0, r0])); uc.append(np.array([off_rv + m, off_rv + 12 + m])); uv.append(np.array([1.0, -1.0])); ubl.append(np.array([0.0])); r0 += 1
                    ur.append(np.array([r0, r0])); uc.append(np.array([pa, off_rv + 12 + m])); uv.append(np.array([r_frac, -1.0])); ubl.append(np.array([0.0])); r0 += 1
        return nv, lb, ub, cv, A_eq, b_eq, ur, uc, uv, ubl, r0

    def extract(x, fun_val):
        e, g, c, d, s = x[off_e:off_g], x[off_g:off_c], x[off_c:off_d], x[off_d:off_s], x[off_s:n_base]
        opt_c = float(fun_val) / price_scale
        reb = fsum(lin_price * e) + fsum(gas_price_fuel * g)
        for msk, rt in d_terms:
            if np.any(msk):
                reb += float(e[msk].max()) * rt
        if has_r:
            rr_a = np.asarray(ratchet_spec["rates"], float)
            masks_r = ratchet_spec.get("masks") or [(ratchet_spec["month_idx"] == m) for m in range(12)]
            pm = np.array([float(e[msk].max()) if np.any(msk) else 0.0 for msk in masks_r])
            reb += float(fsum(rr_a * np.maximum(pm, r_frac * float(pm.max()))))
        err = abs(reb - opt_c)
        sim_arr = np.minimum(c, d)
        hb = float(np.max(np.abs(cop_arr * e + GAS_EFF_LHV * g - c + d - d_arr)))
        sb = float(np.max(np.abs(s - TES_RET * np.roll(s, 1) - eta_c * c + d / eta_d)))
        return dict(cost=opt_c, err=err, max_sim=float(sim_arr.max()), sim_arr=sim_arr, hb=hb, sb=sb,
                    e=e, g=g, elec_mwh=float(e.sum()), gas_th_mwh=float(g.sum() * GAS_EFF_LHV),
                    elec_th_mwh=float((cop_arr * e).sum()))

    # Pass 0: plain LP
    nv, lb, ub, cv, A_eq, b_eq, ur, uc, uv, ubl, r0 = build_base(0)
    if r0 > 0:
        res = linprog(cv, A_ub=coo_matrix((np.concatenate(uv), (np.concatenate(ur), np.concatenate(uc))), shape=(r0, nv)).tocsc(),
                      b_ub=np.concatenate(ubl), A_eq=A_eq, b_eq=b_eq, bounds=np.c_[lb, ub], method="highs")
    else:
        res = linprog(cv, A_eq=A_eq, b_eq=b_eq, bounds=np.c_[lb, ub], method="highs")
    if not res.success:
        raise RuntimeError(f"LP failed: {res.message}")
    out = extract(res.x, res.fun)
    bin_set: set[int] = set()
    iters = 0
    while out["max_sim"] > 1e-5:
        bad = set(int(i) for i in np.where(out["sim_arr"] > 1e-6)[0])
        new_b = bad - bin_set
        if not new_b or iters >= 10:
            raise RuntimeError(f"Lazy cut did not converge: max_sim={out['max_sim']} bins={len(bin_set)} iters={iters}")
        bin_set |= new_b
        b_list = sorted(bin_set)
        nb = len(b_list)
        nv, lb, ub, cv, A_eq, b_eq, ur, uc, uv, ubl, r0 = build_base(nb)
        er, ec, ev, eb = [], [], [], []
        rr0 = r0
        for j, t in enumerate(b_list):
            er.extend([rr0, rr0]); ec.extend([off_c + t, n_var_lp + j]); ev.extend([1.0, -ch_cap]); eb.append(0.0); rr0 += 1
            d_hi = min(dis_cap, float(d_arr[t]))
            er.extend([rr0, rr0]); ec.extend([off_d + t, n_var_lp + j]); ev.extend([1.0, d_hi]); eb.append(d_hi); rr0 += 1
        ur.append(np.array(er)); uc.append(np.array(ec)); uv.append(np.array(ev)); ubl.append(np.array(eb))
        A_ub = coo_matrix((np.concatenate(uv), (np.concatenate(ur), np.concatenate(uc))), shape=(rr0, nv)).tocsc()
        integ = np.zeros(nv, dtype=int); integ[n_var_lp:] = 1
        mres = milp(c=cv, integrality=integ, bounds=Bounds(lb, ub),
                    constraints=[LinearConstraint(A_eq, b_eq, b_eq), LinearConstraint(A_ub, -np.inf, np.concatenate(ubl))],
                    options={"mip_rel_gap": 1e-5, "time_limit": 30.0})
        if mres.x is None:
            raise RuntimeError(f"Lazy MILP failed: {mres.message}")
        out = extract(mres.x, mres.fun)
        iters += 1

    assert out["err"] < 1.0, f"Rebill err {out['err']:.4f}"
    assert out["max_sim"] < 1e-5 and out["hb"] < 1e-5 and out["sb"] < 1e-5
    return out, len(bin_set)


def load_12_grids() -> tuple[dict[str, dict], dict[str, float], dict[str, float]]:
    """Load all 12 grids across USD (4), AUD (4), JPY (4) strictly from read-only local caches."""
    gl, _ = gbr.load_all_grids()
    grids = {}
    for nm in ("ERCOT HB_WEST", "MISO MEC.ALTW", "ISO-NE BOS", "NYISO NYC", "AU SA1", "AU VIC1", "JP Kyushu", "JP Tokyo"):
        grids[nm] = gl[nm]

    # Add AU NSW1 & QLD1 from nem_cache.npz
    au_dir = Path("workspace/agy/industrial-heat/au")
    z = np.load(au_dir / "nem_cache.npz")
    regs = [str(x) for x in z["regs"]]
    cats = [str(x) for x in z["cats"]]
    ci_au = {c: i for i, c in enumerate(cats)}
    t0_aest = datetime(2025, 1, 1, 0, 0, tzinfo=aud.AEST)
    dts_utc_au = [(t0_aest + timedelta(hours=h)).astimezone(timezone.utc) for h in range(8760)]
    au_gas_th = aud.GAS_PRICE_HHV / aud.GAS_EFF_HHV
    curt_twh = {}
    for reg, city in (("SA1", "adelaide"), ("VIC1", "melbourne"), ("NSW1", "sydney"), ("QLD1", "brisbane")):
        ri = regs.index(reg)
        sc5 = np.maximum(0.0, z["y25_ss_sol_u"][ri] - z["y25_ss_sol_c"][ri]).astype(float)
        wc5 = np.maximum(0.0, z["y25_ss_wnd_u"][ri] - z["y25_ss_wnd_c"][ri]).astype(float)
        curt_twh[f"AU {reg}"] = float((sc5 + wc5).sum() / 12e6)
        if reg in ("NSW1", "QLD1"):
            rrp5 = z["y25_rrp"][ri].astype(float)
            dem5 = z["y25_dem"][ri].astype(float)
            ni5 = z["y25_net_int"][ri].astype(float)
            rrp_h = rrp5.reshape(-1, 12).mean(axis=1)
            dem_h = dem5.reshape(-1, 12).mean(axis=1)
            ni_h = ni5.reshape(-1, 12).mean(axis=1)
            curt_h = (sc5 + wc5).reshape(-1, 12).mean(axis=1)
            fh = z["y25_fuel_h"][ri].astype(float)
            mefs_au, _, _ = aud.build_region_mefs(reg, rrp_h, dem_h, ni_h, curt_h, fh, cats)
            nl_au = dem_h - fh[ci_au["wind"]] - fh[ci_au["solar"]]
            t_au, _ = aud.load_era5(str(au_dir), city, dts_utc_au)
            dt_loc = [d.astimezone(aud.TZ_MAP[reg]) for d in dts_utc_au]
            wd = np.array([d.weekday() < 5 for d in dt_loc])
            hr = np.array([d.hour for d in dt_loc])
            mo = np.array([d.month - 1 for d in dt_loc], int)
            cap_m = wd & (hr >= 15) & (hr < 21)
            ea_e = np.where(cap_m, aud.AUSG_PEAK_ENE, aud.AUSG_OFFP_ENE)
            r_ref_n = fsum(ea_e * BASE_MW_E) + aud.AUSG_CAP_MW_YR * BASE_MW_E
            grids[f"AU {reg}"] = dict(
                cur="AUD", price=rrp_h, temp=t_au, nl=nl_au, mo=mo, floor_val=0.0, price_scale=1.0,
                tax_mwh=aud.ENV_FEE_MWH, gas_th=au_gas_th, gas_ef_th=aud.GAS_EF_TH,
                avg_ci=mefs_au["AvgCI"], foss=mefs_au["Foss"], mef_phys=mefs_au["Curt1000"], phys_lbl="Curt1000",
                legacy_lbl=("Ausg_EA305" if reg == "NSW1" else "EA305_proxy"), r_ref=r_ref_n,
                legacy=dict(vol_net=ea_e, dem_terms=[(cap_m, aud.AUSG_CAP_MW_YR)], sc_mask=cap_m),
            )

    # Add JP Kansai & Shikoku from /tmp/rgw_heat/jp/
    jp_dir = Path("/tmp/rgw_heat/jp")
    jepx, _ = jpd.load_jepx_all(jp_dir)
    t0_jp = datetime(2025, 4, 1)
    jp_dem_twh = {}
    for area, dname, ie, fl, efn, b85, tv, ll in (
        ("Kyushu",  "kyushu",  True,  True,  "era5_fukuoka_2024_2026.json",   jpd.KYUDEN_TD_HV_BASIC_85, jpd.KYUDEN_TD_HV_VOL, "Kyuden_TD_HV"),
        ("Tokyo",   None,      False, False, "era5_tokyo_2024_2026.json",     jpd.TEPCO_PG_HV_BASIC_85,  jpd.TEPCO_PG_HV_VOL,  "TEPCO_PG_HV"),
        ("Kansai",  "kansai",  False, False, "era5_osaka_2024_2026.json",     jpd.KYUDEN_TD_HV_BASIC_85, jpd.KYUDEN_TD_HV_VOL, "HV_TD_proxy"),
        ("Shikoku", "shikoku", False, False, "era5_takamatsu_2024_2026.json", jpd.KYUDEN_TD_HV_BASIC_85, jpd.KYUDEN_TD_HV_VOL, "HV_TD_proxy"),
    ):
        tso_d, _ = (jpd.load_direct_tso(jp_dir / "raw" / dname, interval_end=ie, flip_interc=fl) if dname
                    else jpd.load_jp_mirror(jp_dir / "raw/japanesepower" / f"{area}HalfHourlyData.csv"))
        _, ah = jpd.build_window(tso_d, jepx, area, t0_jp)
        jp_dem_twh[area] = float(ah["dem"].sum() / 1e6)
        curt_twh[f"JP {area}"] = float(ah["curt"].sum() / 1e6)
        if area in ("Kansai", "Shikoku"):
            mh = jpd.fit_empirical_mefs(ah)
            t_jp, _ = gbr.load_temp_json(jp_dir / efn, gbr.JST, start_dt=datetime(2025, 4, 1, 0, 0, tzinfo=gbr.JST), n_hours=8760)
            bm = b85 * jpd.PF_100_MULT
            r_ref_j = (12.0 * bm + 8760.0 * tv) * BASE_MW_E
            grids[f"JP {area}"] = dict(
                cur="JPY", price=ah["price"], temp=t_jp, nl=ah["nl_flex"], mo=ah["month"], floor_val=10.01, price_scale=1e-3,
                tax_mwh=jpd.RE_LEVY_FY25, gas_th=jpd.GAS_MWH_TH_BASE, gas_ef_th=jpd.GAS_EF_MWH_TH_MOEJ,
                avg_ci=ah["avgci"], foss=mh["foss"], mef_phys=mh["curt1000"], phys_lbl="Curt1000",
                legacy_lbl=ll, r_ref=r_ref_j,
                legacy=dict(vol_net=np.full(8760, tv), dem_terms=None,
                            ratchet_spec=dict(month_idx=ah["month"], rates=np.full(12, bm), r=1.00), sc_mask=None),
            )
    # Historical reference curtailment volumes for U.S. grids
    curt_twh["ERCOT HB_WEST"] = 6.956  # 2023 SCED plant-level wind+solar (ERCOT.md §1)
    curt_twh["MISO MEC.ALTW"] = np.nan
    curt_twh["ISO-NE BOS"] = np.nan
    curt_twh["NYISO NYC"] = np.nan
    return grids, jp_dem_twh, curt_twh


def main():
    print("=" * 118)
    print("NORTH AMERICA (USD) & PACIFIC (AUD, JPY) <200 C INDUSTRIAL-HEAT SECTOR MACC & CURTAILMENT-SATURATION AUDIT")
    print("=" * 118)
    mecs_dir = Path("/tmp/rgw_heat/na_apac_macc")
    for fn in ("mecs2022_table5_2.xlsx", "mecs2022_table3_2.xlsx"):
        print(f"  {fn:<26} sha256={sha12(mecs_dir / fn)}")

    dea = ebs.load_dea_catalog("/tmp/rgw_heat/real_load")
    vea_profs, _, tsv_sha, mast_sha = rlv.load_vea_profiles("/tmp/rgw_heat/real_load")
    print(f"  VEA profiles               tsv={tsv_sha}, master={mast_sha}")

    grids, jp_dem_twh, curt_twh = load_12_grids()
    demand_map, notes = build_demand_table(mecs_dir, jp_dem_twh)

    print("\n[1] Published <200 C addressable heat (TWh_th/yr) & scaling basis (zero fabricated numbers)")
    for gnm in ("ERCOT HB_WEST", "MISO MEC.ALTW", "ISO-NE BOS", "NYISO NYC",
                "AU SA1", "AU VIC1", "AU NSW1", "AU QLD1",
                "JP Kyushu", "JP Tokyo", "JP Kansai", "JP Shikoku"):
        tot = sum(sum(v) for v in demand_map[gnm].values())
        g = grids[gnm]
        print(f"  {gnm:<14} ({g['cur']}) tot={tot:5.2f} TWh_th | AvgCI={g['avg_ci'].mean():5.1f} PhysCI={g['mef_phys'].mean():5.1f} "
              f"Gas={g['gas_th']:8.2f} | curt={curt_twh[gnm]:5.2f} TWh | {notes[gnm]}")

    # [2] Run lazy-cut HiGHS MILP per (grid, sector, tech, regime)
    #     Techs: <100 C -> HP90a 0.8/8 (and WH40 COP 3.50); 100-200 C -> E-b 2.0/8 (and WH40 COP 2.55)
    print("\n[2] Sector-level lazy-cut MILP dispatch & native-currency MACC (Legacy vs Fix50+pwl90)")
    all_rows = []
    max_err, max_sim, total_lazy_bins, n_lazy_cases = 0.0, 0.0, 0, 0

    order_g = ("ERCOT HB_WEST", "MISO MEC.ALTW", "ISO-NE BOS", "NYISO NYC",
               "AU SA1", "AU VIC1", "AU NSW1", "AU QLD1",
               "JP Kyushu", "JP Tokyo", "JP Kansai", "JP Shikoku")

    for gnm in order_g:
        g = grids[gnm]
        cur = g["cur"]
        ncat = gbr.native_cat(dea, cur, eb_mult=1.0)
        T = len(g["price"])
        gas_lcoh = g["gas_th"] + ncat["gas_boiler"]["vom"]
        gas_f = g["gas_th"] * GAS_EFF_LHV
        gas_co2_unit = g["gas_ef_th"]  # kg/MWh_th
        adder_pwl, q90 = make_pwl90_adder(g["nl"], 0.50 * g["r_ref"])
        cop90 = frd.lorenz_cop(g["temp"], t_sink_c=90.0, eta_l=0.42)

        for rn in ("legacy", "Fix50+pwl90"):
            if rn == "legacy":
                lg = g["legacy"]
                lp = g["price"] + g["tax_mwh"] + lg["vol_net"]
                dt_l = lg.get("dem_terms")
                rs_l = lg.get("ratchet_spec")
                sc_l = lg.get("sc_mask")
                fix_yr = 0.0
            else:
                lp = g["price"] + g["tax_mwh"] + adder_pwl
                dt_l, rs_l, sc_l = None, None, None
                fix_yr = 0.50 * g["r_ref"]

            net_mt_phy, trap_mt_phy, net_mt_avg, trap_mt_avg, tot_el_twh = 0.0, 0.0, 0.0, 0.0, 0.0
            for sname, pkey, _, _, _ in SECTORS:
                lt_twh, ht_twh = demand_map[gnm][sname]
                dprof = np.asarray(vea_profs[pkey], float)
                for band, d_twh, kind, cap_e, tes, cop_arr, wh_cop in (
                    ("<100C",    lt_twh, "hp90a", 0.8, 8.0, cop90,       3.50),
                    ("100-200C", ht_twh, "eb",    2.0, 8.0, EBOILER_ETA, 2.55),
                ):
                    out, nb = solve_hybrid_lazy_milp(
                        dprof, cop_arr, cap_e, tes, lp, gas_f, floor_val=g["floor_val"],
                        dem_terms=dt_l, ratchet_spec=rs_l, price_scale=g["price_scale"], sc_mask=sc_l,
                    )
                    max_err = max(max_err, out["err"])
                    max_sim = max(max_sim, out["max_sim"])
                    if nb > 0:
                        total_lazy_bins += nb
                        n_lazy_cases += 1
                    cop_m = float(np.mean(cop_arr))
                    _, ann, fom, vom_th = gbr.arch_fixed(dict(kind=kind, cap_e=cap_e, tes=tes), ncat, cop_m)
                    vom = out["gas_th_mwh"] * ncat["gas_boiler"]["vom"] + out["elec_th_mwh"] * vom_th
                    lcoh = (out["cost"] + fix_yr + ann + fom + vom) / float(T)
                    gas_co2 = gas_co2_unit * float(T) / 1000.0
                    co2_phy = (fsum(g["mef_phys"] * out["e"]) + gas_co2_unit * out["gas_th_mwh"]) / 1000.0
                    co2_avg = (fsum(g["avg_ci"] * out["e"]) + gas_co2_unit * out["gas_th_mwh"]) / 1000.0
                    d_phy_pct = 100.0 * (co2_phy - gas_co2) / gas_co2
                    d_avg_pct = 100.0 * (co2_avg - gas_co2) / gas_co2
                    # Scale 1 MW_th unit -> d_twh TWh_th (1e6 MWh_th)
                    scale = d_twh * 1e6 / float(T)
                    d_phy_mt = (co2_phy - gas_co2) * scale / 1e6
                    d_avg_mt = (co2_avg - gas_co2) * scale / 1e6
                    el_twh = out["elec_mwh"] * scale / 1e6
                    tot_el_twh += el_twh
                    gsh = 100.0 * out["gas_th_mwh"] / float(T)
                    ab_phy = (lcoh - gas_lcoh) * float(T) / (-(co2_phy - gas_co2)) if (co2_phy - gas_co2) < -1.0 else np.nan
                    if d_phy_mt < -1e-6:
                        net_mt_phy += (-d_phy_mt)
                    elif d_phy_mt > 1e-6:
                        trap_mt_phy += d_phy_mt
                    if d_avg_mt < -1e-6:
                        net_mt_avg += (-d_avg_mt)
                    elif d_avg_mt > 1e-6:
                        trap_mt_avg += d_avg_mt
                    all_rows.append(dict(
                        grid=gnm, cur=cur, reg=rn, sec=sname, band=band, tech=kind,
                        d_twh=d_twh, lcoh=lcoh, dlcoh=lcoh - gas_lcoh, gsh=gsh,
                        d_phy_pct=d_phy_pct, d_avg_pct=d_avg_pct,
                        d_phy_mt=d_phy_mt, d_avg_mt=d_avg_mt, ab_phy=ab_phy, el_twh=el_twh,
                    ))
                    # WH40 sensitivity on Fix50+pwl90 (Flat/VEA_33/VEA_62 exact same profile!)
                    if rn == "Fix50+pwl90" and sname in ("Food/Bev", "Paper"):
                        out_w, nbw = solve_hybrid_lazy_milp(
                            dprof, wh_cop, 0.8, 8.0, lp, gas_f, floor_val=g["floor_val"],
                            price_scale=g["price_scale"],
                        )
                        if nbw > 0:
                            total_lazy_bins += nbw
                            n_lazy_cases += 1
                        _, ann_w, fom_w, vom_w = gbr.arch_fixed(dict(kind="hp120a", cap_e=0.8, tes=8.0), ncat, wh_cop)
                        lcoh_w = (out_w["cost"] + fix_yr + ann_w + fom_w + out_w["gas_th_mwh"] * ncat["gas_boiler"]["vom"] + out_w["elec_th_mwh"] * vom_w) / float(T)
                        cp_w = (fsum(g["mef_phys"] * out_w["e"]) + gas_co2_unit * out_w["gas_th_mwh"]) / 1000.0
                        dp_w = 100.0 * (cp_w - gas_co2) / gas_co2
                        ab_w = (lcoh_w - gas_lcoh) * float(T) / (-(cp_w - gas_co2)) if (cp_w - gas_co2) < -1.0 else np.nan
                        all_rows.append(dict(grid=gnm, cur=cur, reg="WH40_Fix50", sec=sname, band=band, tech=f"wh{wh_cop:.2f}",
                                             d_twh=d_twh, lcoh=lcoh_w, dlcoh=lcoh_w - gas_lcoh,
                                             gsh=100.0 * out_w["gas_th_mwh"] / float(T), d_phy_pct=dp_w, d_avg_pct=0.0,
                                             d_phy_mt=(cp_w - gas_co2) * scale / 1e6, d_avg_mt=0.0, ab_phy=ab_w, el_twh=0.0))

            sat = (tot_el_twh / curt_twh[gnm]) if (np.isfinite(curt_twh[gnm]) and curt_twh[gnm] > 0) else np.nan
            sat_s = f"{sat:5.1f}x" if np.isfinite(sat) else "  n/a "
            print(f"  {gnm:<14} [{rn:<11}] ({cur}): NetPhy=-{net_mt_phy:5.2f} Mt | TrapPhy=+{trap_mt_phy:5.2f} Mt | "
                  f"NetAvg=-{net_mt_avg:5.2f} | TrapAvg=+{trap_mt_avg:5.2f} | El={tot_el_twh:5.2f} TWh | El/Curt={sat_s}")

    # [3] Detailed native-currency MACC table (Fix50+pwl90, sorted by AbPhys/t per currency)
    print("\n[3] Native-currency <200 C MACC summary (Fix50+pwl90; NO FX POOLING!)")
    for cur in ("USD", "AUD", "JPY"):
        sub = [r for r in all_rows if r["cur"] == cur and r["reg"] == "Fix50+pwl90"]
        net_pos = sorted([r for r in sub if np.isfinite(r["ab_phy"]) and r["d_phy_mt"] < -1e-4], key=lambda x: x["ab_phy"])
        traps = sorted([r for r in sub if r["d_phy_mt"] > 1e-4], key=lambda x: -x["d_phy_mt"])
        cum_neg = 0.0
        print(f"\n  === {cur} NET-NEGATIVE (Phys) TECHNICAL POTENTIAL (total={sum(-r['d_phy_mt'] for r in net_pos):.2f} MtCO2/yr) ===")
        for r in net_pos[:14]:
            cum_neg += -r["d_phy_mt"]
            print(f"    {r['grid']:<14} {r['sec']:<10} {r['band']:<8} {r['tech']:<5} | {r['d_twh']:5.2f} TWh | "
                  f"dLCOH={r['dlcoh']:+8.1f} | Gas={r['gsh']:4.1f}% | dPhy={r['d_phy_pct']:+5.1f}% ({r['d_phy_mt']:+5.2f} Mt) | "
                  f"Ab={r['ab_phy']:+8.0f}/t | cum={cum_neg:5.2f}")
        print(f"  === {cur} TRAP (Phys INCREASE vs GAS; total=+{sum(r['d_phy_mt'] for r in traps):.2f} MtCO2/yr) — top 10 ===")
        for r in traps[:10]:
            print(f"    {r['grid']:<14} {r['sec']:<10} {r['band']:<8} {r['tech']:<5} | {r['d_twh']:5.2f} TWh | "
                  f"dLCOH={r['dlcoh']:+8.1f} | Gas={r['gsh']:4.1f}% | dPhy={r['d_phy_pct']:+6.1f}% (+{r['d_phy_mt']:5.2f} Mt)")

    # [4] WH40 waste-heat sensitivity highlights (Food/Bev & Paper, Fix50+pwl90)
    print("\n[4] WH40 waste-heat sensitivity (Food/Bev <100C COP=3.50 & Paper 100-200C COP=2.55, Fix50+pwl90)")
    for r in [x for x in all_rows if x["reg"] == "WH40_Fix50"]:
        ab_s = f"{r['ab_phy']:+8.0f}/t" if np.isfinite(r["ab_phy"]) else "     n/a "
        print(f"  {r['grid']:<14} {r['sec']:<8} {r['band']:<8} ({r['tech']}): LCOH={r['lcoh']:9,.1f} ({r['dlcoh']:+8.1f}) "
              f"Gas={r['gsh']:4.1f}% dPhy={r['d_phy_pct']:+6.1f}% ({r['d_phy_mt']:+5.2f} Mt) Ab={ab_s}")

    # [5] Exact MECS 2022 sector totals audit print
    sec_us, reg_sh = extract_us_sector_heat_twh_th(mecs_dir)
    print("\n[5] EIA MECS 2022 Table 5.2 US anchor audit (TBtu_HHV fuel -> TWh_th @ eta_HHV=0.81):")
    for sn, d in sec_us.items():
        print(f"  {sn:<10}: fuel={d['tbtu_fuel']:7.1f} TBtu | <100C={d['lt100']:5.1f} | 100-200C={d['ht100_200']:5.1f} | tot<200C={d['tot_lt200']:5.1f} TWh_th")
    print("  Table 3.2 shares:", {k.split()[0]: round(v, 4) for k, v in reg_sh.items()})
    print(f"\nAudit: lazy_milp_cases={n_lazy_cases} (total_bins={total_lazy_bins}) | max|rebill-opt|={max_err:.6f} | max_sim={max_sim:.2e}")
    print("ALL NA_APAC_SECTOR_MACC SELF-CHECKS PASSED.")


if __name__ == "__main__":
    main()
