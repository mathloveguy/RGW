"""Commissioning buffers on BDG2 and real multi-building retrofit evaluation on NYC LL87/LL84.

Extends projects/building-energy/bdg2.py and projects/building-energy/controls.py to close
P4's two remaining empirical bottlenecks:

  Part 1 — Commissioning-Buffer Design on BDG2 (1,432 non-Lamb hourly/daily meters,
           Miller et al. 2020, CC BY-SA 4.0):
           Tests pre-project baseline exclusion buffers B in {0, 14, 28, 42} days on
           360d -> 56d windows across both:
             (1A) Full 11-date truncated-baseline sweep [s-360, s-B) under clean placebos
                  and early-commissioning step-cuts & linear ramp-ins (10%, 15%, 20% cuts
                  starting 14d or 28d before formal start s), reporting screen rejection,
                  paired attenuation, LOSO LBO-normalized conformal calibration, MDS, and
                  effective NET detection power P(passes screen & est > 1-sided 95% thr).
             (1B) Mechanistic decomposition on the 9 common shifted-capable dates (s >= 402),
                  comparing truncated [s-360, s-B) vs shifted full-360d [s-360-B, s-B)
                  baselines to separate blind drift-gap widening from length truncation.

  Part 2 — Independent Multi-Building Placebo Replication on NYC LL84 Monthly Utility Data
           (LL87-linked properties across all 5 boroughs, 2018-2021 & 2023-2025, paired with
           NOAA Central Park USW00094728 daily weather 2018-2025):
           Evaluates weather regression (1 + HDD60/day + CDD65/day), leave-one-out
           same-property-type peer medians, 4-quarter CV-Ridge synthetic controls (25 NYC
           peers), DOF-adjusted baseline stability screening, Leave-One-Property-Type-Out
           (LOPTO) exact split conformal calibration, multi-year horizon drift, and
           portfolio MDS (N = 1, 10, 30, 100) including utility reporting-unit-flip fragility.

  Part 3 — Real Documented Retrofits: NYC LL87 Strict Implemented ECMs (and separately
           Planned-to-be-Implemented-only filings) vs 5-Borough Stratified Pure
           Recommended-Only Audited Controls:
           Quantifies realized weather- and peer-adjusted savings (Electricity and
           Metered Dual-Fuel Elec+Gas, with fuel-matched engineering claims), 95%
           bootstrap CIs, one- and two-sided MWU p-values, single-building (N = 1)
           exact conformal detection, and non-extrapolated portfolio power (N <= min(n_i, n_c))
           on post-COVID cohorts (2021 -> 2024, 2021 -> 2025, 2023 -> 2025) plus the
           COVID-spanning 2018 -> 2021 cohort as an explicit occupancy-confounder check.

Public primary data sources (LL87 & NOAA accessed 17 December 2026; LL84 5-borough stratified
fetch 20 December 2026):
  - BDG2 (Miller et al. 2020, CC BY-SA 4.0): electricity_cleaned.csv, weather.csv, metadata.csv
  - NYC DOB Local Law 87 (au6c-jqvf, LL87_2019-2024.xlsx; NYC Open Data / NYC.gov Terms of Use):
    https://data.cityofnewyork.us/api/views/au6c-jqvf/files/e36e9138-0b7e-4e09-89fe-6a6c7c4e9e16?download=true
  - NYC DOB Local Law 84 Annual Benchmarking (5zyy-y8am, 2022-2025; NYC Open Data):
    https://data.cityofnewyork.us/resource/5zyy-y8am.json
  - NYC DOB Local Law 84 Monthly Energy Data (fvp3-gcb2, 2018-2021 & 2023-2025; NYC Open Data):
    https://data.cityofnewyork.us/resource/fvp3-gcb2.json
  - NOAA NCEI Daily Summaries (Central Park USW00094728, 2018-2025; U.S. Gov. public domain):
    https://www.ncei.noaa.gov/access/services/data/v1?dataset=daily-summaries&stations=USW00094728&startDate=2018-01-01&endDate=2025-12-31&dataTypes=TMAX,TMIN&units=standard&format=json

Privacy note: prints ONLY aggregate statistics; zero building names, addresses, BBLs, BINs,
or property IDs are printed.

Run from the repository root:
    python3 -B projects/building-energy/retrofits.py \\
        --bdg2-dir /path/to/bdg2 --data-dir /path/to/nyc_cache [--fetch]
"""
import argparse
import hashlib
import json
import math
import os
import re
import sys
import time
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bdg2
import controls

LL87_URL = (
    "https://data.cityofnewyork.us/api/views/au6c-jqvf/files/"
    "e36e9138-0b7e-4e09-89fe-6a6c7c4e9e16?download=true"
)
LL87_SHA256 = "f3885968363b786247fce08e7d77a54904d22ebbb6cfaa981ae02f18c533c9f2"
LL84_ANNUAL_URL = "https://data.cityofnewyork.us/resource/5zyy-y8am.json"
LL84_MONTHLY_URL = "https://data.cityofnewyork.us/resource/fvp3-gcb2.json"
NOAA_CPK_URL = (
    "https://www.ncei.noaa.gov/access/services/data/v1"
    "?dataset=daily-summaries&stations=USW00094728"
    "&startDate=2018-01-01&endDate=2025-12-31"
    "&dataTypes=TMAX,TMIN&units=standard&format=json"
)

MON_MAP = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}


# =============================================================================
# Data Fetching & Parsing (NYC DOB LL87/LL84 + NOAA Central Park)
# =============================================================================

def conformal_q(x, alpha):
    """Split-conformal threshold: the k-th smallest calibration score, k = ceil((1 - alpha)(n + 1)).

    Returns +inf when k > n (no finite threshold has the guaranteed coverage).
    """
    xs = np.sort(np.asarray(x, dtype=float))
    n = len(xs)
    k = math.ceil((1.0 - alpha) * (n + 1))
    return float(xs[k - 1]) if 1 <= k <= n else float("inf")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_excel_date(v):
    s = str(v or "").strip()
    if not s:
        return None
    if re.fullmatch(r"\d+(\.\d+)?", s):
        try:
            d = date(1899, 12, 30) + timedelta(days=int(float(s)))
            if 1990 <= d.year <= 2030:
                return d.isoformat()
        except Exception:
            pass
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", s)
    return m.group(0) if m else None


def safe_pos_float(v):
    if v is None:
        return 0.0
    s = str(v).replace(",", "").strip()
    if not s or s.lower() == "not available":
        return 0.0
    try:
        x = float(s)
        return x if math.isfinite(x) and x > 0.0 else 0.0
    except Exception:
        return 0.0


def parse_ll87_xlsx(xlsx_path):
    """Stream-parse NYC LL87_2019-2024.xlsx via stdlib zipfile+ET (zero openpyxl/pandas).

    Strictly separates 'Implemented' from 'Planned to be Implemented' and 'Recommended',
    and keeps Electricity, Natural Gas, and Other Fuel (oil/diesel/steam) claims separate.
    """
    ns = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"

    def col_idx(ref):
        idx = 0
        for ch in ref:
            if ch.isalpha():
                idx = idx * 26 + (ord(ch.upper()) - 64)
            else:
                break
        return idx - 1

    with zipfile.ZipFile(xlsx_path) as z:
        ss = [
            "".join(t.text or "" for t in si.iter(f"{{{ns}}}t"))
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall(f"{{{ns}}}si")
        ]
        sheet_path = [n for n in z.namelist() if n.startswith("xl/worksheets/sheet")][0]
        hdr = None
        pkg_status = defaultdict(list)
        pkg_cat = defaultdict(list)
        pkg_fuel = defaultdict(dict)  # pkg -> {f_num: [type_col, sav_col, unit_col, unit_alt_col]}
        bbl_col = sub_col = l2_col = gfa_col = tfa_col = tot_use_col = None
        records = []
        status_counts = Counter()
        pkg_mix = {"impl_total": 0, "impl_mixed": 0, "plan_total": 0, "plan_mixed": 0}

        with z.open(sheet_path) as f:
            for _, elem in ET.iterparse(f, events=("end",)):
                if elem.tag.endswith("}row"):
                    row = {}
                    for c in elem:
                        ci = col_idx(c.attrib.get("r", "A1"))
                        t = c.attrib.get("t")
                        v = c.find(f"{{{ns}}}v")
                        val = v.text if v is not None else ""
                        if t == "s" and val.isdigit():
                            val = ss[int(val)]
                        elif t == "inlineStr":
                            val = "".join(x.text or "" for x in c.iter(f"{{{ns}}}t"))
                        row[ci] = val
                    if row:
                        if hdr is None:
                            hdr = [row.get(i, "").strip() for i in range(max(row) + 1)]
                            for i, h in enumerate(hdr):
                                if h == "Borough/Block/Lot (BBL)":
                                    bbl_col = i
                                elif h == "Submission Date":
                                    sub_col = i
                                elif h == "Total Floor Area":
                                    tfa_col = i
                                elif h == "Date of Completion for Level 2 Audit":
                                    l2_col = i
                                elif h == "Gross Floor Area":
                                    gfa_col = i
                                elif h in ("Total Site Energy Use (kBtu)", "Total Annual Energy Use (kBtu)"):
                                    tot_use_col = i
                                m = re.search(r"Measure Status\s*:\s*Package (\d+)-ECM (\d+)", h)
                                if m:
                                    pkg_status[int(m.group(1))].append(i)
                                m = re.search(r"Measure Category:\s*Package (\d+)-ECM (\d+)", h)
                                if m:
                                    pkg_cat[int(m.group(1))].append(i)
                                m = re.search(r"Annual Fuel (\d+) Energy Type:\s*Package (\d+)$", h)
                                if m:
                                    pkg_fuel[int(m.group(2))].setdefault(int(m.group(1)), [None]*4)[0] = i
                                m = re.search(r"Annual Fuel (\d+) Savings:\s*Package (\d+)$", h)
                                if m:
                                    pkg_fuel[int(m.group(2))].setdefault(int(m.group(1)), [None]*4)[1] = i
                                m = re.search(r"Annual Fuel (\d+) Energy Units:\s*Package (\d+)$", h)
                                if m:
                                    pkg_fuel[int(m.group(2))].setdefault(int(m.group(1)), [None]*4)[2] = i
                                m = re.search(
                                    r"Annual Fuel (\d+) Annual Energy and Cost Savings: Energy Units: Package (\d+)$",
                                    h,
                                )
                                if m:
                                    pkg_fuel[int(m.group(2))].setdefault(int(m.group(1)), [None]*4)[3] = i
                            if None in (bbl_col, sub_col, l2_col):
                                raise RuntimeError("Missing required LL87 header columns")
                        else:
                            bbl = "".join(ch for ch in row.get(bbl_col, "") if ch.isdigit())
                            if len(bbl) != 10:
                                elem.clear()
                                continue
                            sub_dt = parse_excel_date(row.get(sub_col, ""))
                            l2_dt = parse_excel_date(row.get(l2_col, ""))
                            tot_kbtu = safe_pos_float(row.get(tot_use_col, "")) if tot_use_col is not None else 0.0
                            gfa = (
                                (safe_pos_float(row.get(gfa_col, "")) if gfa_col is not None else 0.0)
                                or (safe_pos_float(row.get(tfa_col, "")) if tfa_col is not None else 0.0)
                            )
                            impl_elec = impl_gas = impl_other = 0.0
                            plan_elec = plan_gas = plan_other = 0.0
                            n_impl = n_plan = n_rec = 0
                            impl_cats = set()
                            plan_cats = set()
                            for pk, st_cols in pkg_status.items():
                                sts = [row.get(ci, "").strip() for ci in st_cols if row.get(ci, "").strip()]
                                if not sts:
                                    continue
                                for s in sts:
                                    status_counts[s] += 1
                                pk_impl = sum(s.lower() == "implemented" for s in sts)
                                pk_plan = sum(s.lower() == "planned to be implemented" for s in sts)
                                pk_rec = sum(s.lower() == "recommended" for s in sts)
                                n_impl += pk_impl
                                n_plan += pk_plan
                                n_rec += pk_rec
                                if pk_impl == 0 and pk_plan == 0:
                                    continue
                                if pk_impl > 0:
                                    pkg_mix["impl_total"] += 1
                                    if pk_impl < len(sts):
                                        pkg_mix["impl_mixed"] += 1
                                if pk_plan > 0:
                                    pkg_mix["plan_total"] += 1
                                    if pk_plan < len(sts):
                                        pkg_mix["plan_mixed"] += 1
                                e_kbtu = g_kbtu = o_kbtu = 0.0
                                for _, (tc, sc, uc, uac) in pkg_fuel.get(pk, {}).items():
                                    ftype = (row.get(tc, "") if tc is not None else "").lower()
                                    sav = safe_pos_float(row.get(sc, "")) if sc is not None else 0.0
                                    unit = (
                                        (row.get(uc, "") if uc is not None else "")
                                        or (row.get(uac, "") if uac is not None else "")
                                    ).lower()
                                    if sav <= 0:
                                        continue
                                    # EPA GHG Emission Factors Hub / ENERGY STAR Portfolio Manager HHV factors (kBtu/unit)
                                    if "elec" in ftype:
                                        fac = 3.412 if ("kwh" in unit or not unit) else (1000.0 if "mmbtu" in unit else 1.0)
                                        e_kbtu += sav * fac
                                    elif "gas" in ftype:
                                        fac = 100.0 if "therm" in unit else (1000.0 if "mmbtu" in unit else (103.8 if "ccf" in unit else 1.0))
                                        g_kbtu += sav * fac
                                    elif "oil" in ftype or "diesel" in ftype:
                                        if "#4" in ftype or "no. 4" in ftype:
                                            gal_fac = 146.0
                                        elif "#1" in ftype or "no. 1" in ftype:
                                            gal_fac = 139.0
                                        elif "#5" in ftype:
                                            gal_fac = 140.0
                                        elif "#6" in ftype:
                                            gal_fac = 150.0
                                        else:
                                            gal_fac = 138.0  # #2 fuel oil / diesel
                                        fac = gal_fac if "gal" in unit else (1000.0 if "mmbtu" in unit else 1.0)
                                        o_kbtu += sav * fac
                                    elif "steam" in ftype:
                                        fac = 1194.0 if "mlb" in unit else (1000.0 if "mmbtu" in unit else 1.0)
                                        o_kbtu += sav * fac
                                if pk_impl > 0:
                                    frac = pk_impl / len(sts)
                                    impl_elec += e_kbtu * frac
                                    impl_gas += g_kbtu * frac
                                    impl_other += o_kbtu * frac
                                    for ci in pkg_cat.get(pk, []):
                                        if row.get(ci, "").strip():
                                            impl_cats.add(row.get(ci, "").strip())
                                if pk_plan > 0:
                                    frac = pk_plan / len(sts)
                                    plan_elec += e_kbtu * frac
                                    plan_gas += g_kbtu * frac
                                    plan_other += o_kbtu * frac
                                    for ci in pkg_cat.get(pk, []):
                                        if row.get(ci, "").strip():
                                            plan_cats.add(row.get(ci, "").strip())
                            records.append({
                                "bbl": bbl,
                                "sub_dt": sub_dt,
                                "l2_dt": l2_dt,
                                "gfa": gfa,
                                "tot_kbtu": tot_kbtu,
                                "n_impl": n_impl,
                                "n_plan": n_plan,
                                "n_rec": n_rec,
                                "impl_elec_kbtu": impl_elec,
                                "impl_gas_kbtu": impl_gas,
                                "impl_other_kbtu": impl_other,
                                "impl_tot_kbtu": impl_elec + impl_gas + impl_other,
                                "plan_elec_kbtu": plan_elec,
                                "plan_gas_kbtu": plan_gas,
                                "plan_other_kbtu": plan_other,
                                "plan_tot_kbtu": plan_elec + plan_gas + plan_other,
                                "impl_cats": sorted(impl_cats),
                                "plan_cats": sorted(plan_cats),
                            })
                    elem.clear()
    return {"records": records, "status_counts": dict(status_counts), "pkg_mix": pkg_mix}


def select_stratified_controls(recs, per_year=250):
    """Deterministic proportional 5-borough x 6-year stratified sample of pure Recommended-only BBLs."""
    by_bbl_impl, by_bbl_plan, by_bbl_rec = {}, {}, {}
    for r in recs:
        b = r["bbl"]
        if r["n_impl"] > 0:
            if b not in by_bbl_impl or (r["sub_dt"] or "") > (by_bbl_impl[b]["sub_dt"] or ""):
                by_bbl_impl[b] = r
        elif r["n_plan"] > 0:
            if b not in by_bbl_plan or (r["sub_dt"] or "") > (by_bbl_plan[b]["sub_dt"] or ""):
                by_bbl_plan[b] = r
        else:
            if b not in by_bbl_rec or (r["sub_dt"] or "") > (by_bbl_rec[b]["sub_dt"] or ""):
                by_bbl_rec[b] = r
    plan_only = {b: r for b, r in by_bbl_plan.items() if b not in by_bbl_impl}
    rec_only = {b: r for b, r in by_bbl_rec.items() if b not in by_bbl_impl and b not in plan_only}

    by_yr_boro = defaultdict(lambda: defaultdict(list))
    for b, r in rec_only.items():
        yr = (r["sub_dt"] or "")[:4]
        if yr in ("2019", "2020", "2021", "2022", "2023", "2024"):
            by_yr_boro[yr][b[0]].append(b)

    ctrl_bbls = []
    for yr in sorted(by_yr_boro):
        bm = by_yr_boro[yr]
        tot = sum(len(v) for v in bm.values())
        exact = {bo: per_year * len(bm[bo]) / tot for bo in sorted(bm)}
        alloc = {bo: int(exact[bo]) for bo in sorted(bm)}
        rem = per_year - sum(alloc.values())
        for bo in sorted(bm, key=lambda x: (-(exact[x] - alloc[x]), x))[:rem]:
            alloc[bo] += 1
        for bo in sorted(bm):
            pool = sorted(bm[bo], key=lambda b: hashlib.sha256(f"rgw-ll87-ctrl-v2:{b}".encode()).hexdigest())
            ctrl_bbls.extend(pool[:alloc[bo]])
    return by_bbl_impl, plan_only, rec_only, ctrl_bbls


def ensure_nyc_data(data_dir, force_fetch=False):
    """Load cached NYC LL87/LL84 + NOAA weather datasets, or fetch from official APIs."""
    d = Path(data_dir)
    d.mkdir(parents=True, exist_ok=True)
    xlsx_p = d / "LL87_2019-2024.xlsx"
    parsed_p = d / "ll87_parsed_v3.json"
    meta_p = d / "nyc_bbl_meta.json"
    monthly_p = d / "nyc_ll84_monthly.json"
    wx_p = d / "nyc_weather_2018_2025.json"

    need_net = force_fetch or not all(p.exists() for p in (xlsx_p, meta_p, monthly_p, wx_p))
    if need_net:
        import requests

        if force_fetch or not xlsx_p.exists():
            print("  Downloading NYC LL87_2019-2024.xlsx ...", flush=True)
            r = requests.get(LL87_URL, timeout=180)
            r.raise_for_status()
            xlsx_p.write_bytes(r.content)

        if force_fetch or not wx_p.exists():
            print("  Downloading NOAA Central Park USW00094728 (2018-2025) ...", flush=True)
            r = requests.get(NOAA_CPK_URL, timeout=60)
            r.raise_for_status()
            wx_p.write_text(r.text)

    got_sha = sha256_file(xlsx_p)
    if got_sha != LL87_SHA256:
        raise RuntimeError(f"LL87_2019-2024.xlsx SHA-256 mismatch: {got_sha} != {LL87_SHA256}")

    if force_fetch or not parsed_p.exists():
        parsed = parse_ll87_xlsx(xlsx_p)
        parsed_p.write_text(json.dumps(parsed))
    else:
        parsed = json.loads(parsed_p.read_text())
    recs = parsed["records"]

    if force_fetch or not meta_p.exists():
        import requests

        by_bbl_impl, plan_only, _, ctrl_bbls = select_stratified_controls(recs, per_year=250)
        target_bbls = sorted(set(by_bbl_impl) | set(plan_only) | set(ctrl_bbls))

        bbl_meta = {}
        for i in range(0, len(target_bbls), 100):
            chunk = target_bbls[i:i + 100]
            q = ",".join(f"'{b}'" for b in chunk)
            params = {
                "$select": "property_id,nyc_borough_block_and_lot,report_year,primary_property_type,property_gfa_calculated,year_built,occupancy",
                "$where": f"nyc_borough_block_and_lot in ({q})",
                "$order": "nyc_borough_block_and_lot,report_year",
                "$limit": 5000,
            }
            r = requests.get(LL84_ANNUAL_URL, params=params, timeout=60)
            r.raise_for_status()
            for row in r.json():
                b = str(row.get("nyc_borough_block_and_lot", ""))
                yr = str(row.get("report_year", ""))
                if b and (b not in bbl_meta or yr > str(bbl_meta[b].get("report_year", ""))):
                    bbl_meta[b] = row
        meta_p.write_text(json.dumps(bbl_meta))
    else:
        bbl_meta = json.loads(meta_p.read_text())

    if force_fetch or not monthly_p.exists():
        import requests

        pids = sorted({str(v["property_id"]) for v in bbl_meta.values() if v.get("property_id")})
        sel = (
            "calendar_year,month,property_id,electricity_use_kbtu,"
            "electricity_use_grid_kbtu_,electricity_use_onsite_renewables_kbtu_,"
            "natural_gas_use_kbtu,district_steam_use_kbtu_,"
            "fuel_oil_1_use_monthly_kbtu_,fuel_oil_2_use_monthly_kbtu_,"
            "fuel_oil_4_use_monthly_kbtu_,fuel_oil_5_6_use_monthly_kbtu_"
        )

        def fetch_chunk(chunk):
            q = ",".join(f"'{p}'" for p in chunk)
            out = []
            offset = 0
            while True:
                params = {
                    "$select": sel,
                    "$where": f"property_id in ({q})",
                    "$order": "property_id,calendar_year,month",
                    "$limit": 50000,
                    "$offset": offset,
                }
                r = requests.get(LL84_MONTHLY_URL, params=params, timeout=120)
                r.raise_for_status()
                batch = r.json()
                out.extend(batch)
                if len(batch) < 50000:
                    break
                offset += 50000
            return out

        chunks = [pids[i:i + 40] for i in range(0, len(pids), 40)]
        monthly_rows = []
        with ThreadPoolExecutor(max_workers=8) as ex:
            for batch in ex.map(fetch_chunk, chunks):
                monthly_rows.extend(batch)
        monthly_p.write_text(json.dumps(monthly_rows))
    else:
        monthly_rows = json.loads(monthly_p.read_text())

    wx_rows = json.loads(wx_p.read_text())
    return parsed, bbl_meta, monthly_rows, wx_rows


# =============================================================================
# PART 1: BDG2 Commissioning-Buffer Design (Truncated vs Shifted-360d)
# =============================================================================

def eval_bdg2_buffer_config(D, msite, sites, starts, B, mode="truncated", eval_early=False):
    """Evaluate BDG2 360d->56d M&V under pre-project commissioning buffer B days.

    mode == 'truncated': baseline is [s - 360, s - B)  (length L = 360 - B)
    mode == 'shifted'  : baseline is [s - 360 - B, s - B)  (length L = 360)
    Report window is always [s + GAP, s + GAP + 56) with GAP = 10 days.
    """
    kwh, tvalid, _, cdh, hdh, _ = D
    ms = np.array([m for m in range(len(msite)) if sites[msite[m]] not in bdg2.FAULTY])
    ms_site = msite[ms]
    M = len(ms)
    K = len(starts)
    L = (360 - B) if mode == "truncated" else 360

    if L == 360:
        blocks = controls.INT_BLOCKS
    else:
        starts_b = np.linspace(0, L - 56, 6).round().astype(int)
        blocks = tuple((int(lo), int(lo + 56)) for lo in starts_b)

    ERR = np.full((M, K), np.nan)
    STABLE = np.zeros((M, K), bool)
    LBO = np.full((M, K), np.nan)

    # Early-commissioning scenario matrices (only populated when eval_early=True)
    # Scenarios: (label, cut, early_days, shape)
    SCENS = []
    if eval_early:
        for cut in (0.10, 0.15, 0.20):
            SCENS.append((f"clean_{int(cut*100)}", cut, 0, "step"))
            SCENS.append((f"step14_{int(cut*100)}", cut, 14, "step"))
            SCENS.append((f"step28_{int(cut*100)}", cut, 28, "step"))
            SCENS.append((f"ramp14_{int(cut*100)}", cut, 14, "ramp"))
            SCENS.append((f"ramp28_{int(cut*100)}", cut, 28, "ramp"))
    S = len(SCENS)
    E_PASS = np.zeros((S, M, K), bool)
    E_EST = np.full((S, M, K), np.nan)

    for ki, s in enumerate(starts):
        b_lo = (s - 360) if mode == "truncated" else (s - 360 - B)
        b_hi = s - B
        p_lo = s + bdg2.GAP
        p_hi = p_lo + 56

        for mi, m in enumerate(ms):
            si = ms_site[mi]
            pre_y = kwh[b_lo:b_hi, m]
            pre_v = np.isfinite(pre_y) & tvalid[b_lo:b_hi, si]
            post_y = kwh[p_lo:p_hi, m]
            post_v = np.isfinite(post_y) & tvalid[p_lo:p_hi, si]
            if pre_v.mean() < bdg2.MIN_VALID or post_v.mean() < bdg2.MIN_VALID:
                continue

            Xpre_full = np.column_stack([np.ones(L), cdh[b_lo:b_hi, si], hdh[b_lo:b_hi, si]])
            Xpost_full = np.column_stack([np.ones(56), cdh[p_lo:p_hi, si], hdh[p_lo:p_hi, si]])
            keep = [0] + [j for j in (1, 2) if np.ptp(Xpre_full[pre_v, j]) > 0]
            Xpre = Xpre_full[:, keep]
            Xpost = Xpost_full[:, keep]
            X0, y0 = Xpre[pre_v], pre_y[pre_v]
            X1, y1 = Xpost[post_v], post_y[post_v]
            if np.linalg.matrix_rank(X0) < len(keep):
                continue

            beta, e0 = controls.fit_ols_resid(X0, y0)
            pred1 = X1 @ beta
            if np.any(pred1 <= 0) or pred1.sum() <= 0 or y0.mean() <= 0:
                continue

            ERR[mi, ki] = 1.0 - y1.sum() / pred1.sum()
            is_stab = not controls.stability_flags(y0, e0)
            STABLE[mi, ki] = is_stab

            # Internal 6-block LBO scale (baseline-only, matching controls.py)
            lbo_e = []
            for lo, hi in blocks:
                bv = pre_v[lo:hi]
                if bv.mean() < bdg2.MIN_VALID:
                    continue
                tr = pre_v.copy()
                tr[max(0, lo - bdg2.GAP):min(L, hi + bdg2.GAP)] = False
                if tr.sum() < 150:
                    continue
                k_in = [0] + [j for j in range(1, Xpre.shape[1]) if np.ptp(Xpre[tr, j]) > 0]
                if np.linalg.matrix_rank(Xpre[tr][:, k_in]) < len(k_in):
                    continue
                b_in = np.linalg.lstsq(Xpre[tr][:, k_in], pre_y[tr], rcond=None)[0]
                pr = Xpre[lo:hi][bv][:, k_in] @ b_in
                if np.any(pr <= 0) or pr.sum() <= 0:
                    continue
                lbo_e.append(abs(1.0 - pre_y[lo:hi][bv].sum() / pr.sum()))
            if len(lbo_e) >= 4:
                LBO[mi, ki] = float(np.median(lbo_e))

            # Early-commissioning perturbations (evaluated on clean-stable windows with valid LBO)
            if eval_early and is_stab and np.isfinite(LBO[mi, ki]):
                days_before_s = np.arange(s - b_lo, s - b_hi, -1)  # e.g. [360..B+1]
                for si_sc, (_, cut, ed, shape) in enumerate(SCENS):
                    # Perturb pre-window where days_before_s <= ed (i.e. inside [s-ed, s))
                    if ed > B:
                        mult_pre = np.ones(L)
                        mask_in = days_before_s <= ed
                        if shape == "step":
                            mult_pre[mask_in] = 1.0 - cut
                        else:
                            # Linear ramp from 0% at s-ed to 100% of cut at s
                            prog = (ed - days_before_s[mask_in] + 1.0) / float(ed)
                            mult_pre[mask_in] = 1.0 - cut * np.clip(prog, 0.0, 1.0)
                        y0_p = (pre_y * mult_pre)[pre_v]
                        beta_p, e0_p = controls.fit_ols_resid(X0, y0_p)
                        if controls.stability_flags(y0_p, e0_p):
                            continue
                        pr_p = X1 @ beta_p
                        if np.any(pr_p <= 0) or pr_p.sum() <= 0:
                            continue
                        E_PASS[si_sc, mi, ki] = True
                        E_EST[si_sc, mi, ki] = 1.0 - ((1.0 - cut) * y1.sum()) / pr_p.sum()
                    else:
                        # Commissioning completely excluded by buffer B!
                        E_PASS[si_sc, mi, ki] = True
                        E_EST[si_sc, mi, ki] = 1.0 - ((1.0 - cut) * y1.sum()) / pred1.sum()

    # Leave-One-Site-Out (LOSO) LBO-normalized split conformal on screened windows
    valid = STABLE & np.isfinite(ERR) & np.isfinite(LBO)
    site_grid = np.broadcast_to(ms_site[:, None], (M, K))
    THR95 = np.full((M, K), np.nan)
    HW90 = np.full((M, K), np.nan)
    for sid in np.unique(ms_site):
        tst = valid & (site_grid == sid)
        cal = valid & (site_grid != sid)
        n_cal = int(cal.sum())
        if not tst.any() or n_cal < 20:
            continue
        sc_cal = np.maximum(LBO[cal], 0.015)
        sc_tst = np.maximum(LBO[tst], 0.015)
        q90 = conformal_q(np.abs(ERR[cal]) / sc_cal, 0.10)
        q95 = conformal_q(ERR[cal] / sc_cal, 0.05)
        HW90[tst] = q90 * sc_tst
        THR95[tst] = q95 * sc_tst

    ok = valid & np.isfinite(THR95)
    n_all_valid = int(np.isfinite(ERR).sum())
    e_ok = ERR[ok]
    summary = {
        "B": B,
        "L": L,
        "n_all": n_all_valid,
        "n_scr": int(ok.sum()),
        "kept_pct": ok.sum() / max(n_all_valid, 1),
        "med_abs": float(np.median(np.abs(e_ok))),
        "p90_abs": float(np.quantile(np.abs(e_ok), 0.90)),
        "ge10": float(np.mean(np.abs(e_ok) >= 0.10)),
        "cov90": float(np.mean(np.abs(e_ok) <= HW90[ok])),
        "med_hw90": float(np.median(HW90[ok])),
        "fs95": float(np.mean(e_ok > THR95[ok])),
        "med_thr95": float(np.median(THR95[ok])),
    }

    scen_stats = {}
    if eval_early:
        n_ok = int(ok.sum())
        for si_sc, (lbl, cut, ed, shape) in enumerate(SCENS):
            passed = ok & E_PASS[si_sc]
            rej = 1.0 - passed.sum() / n_ok
            # Matched paired attenuation against same window's clean estimate
            clean_est = 1.0 - (1.0 - cut) * (1.0 - ERR[passed])
            atten = float(np.median(E_EST[si_sc][passed] - clean_est)) if passed.any() else float("nan")
            # Effective NET detection power = P(passes screen AND est > 1-sided 95% LOSO thr)
            net_pow = float(np.sum(passed & (E_EST[si_sc] > THR95)) / n_ok)
            cond_pow = float(np.mean(E_EST[si_sc][passed] > THR95[passed])) if passed.any() else 0.0
            scen_stats[lbl] = {"rej": rej, "atten": atten, "net_pow": net_pow, "cond_pow": cond_pow}

    return summary, scen_stats


def run_part1_bdg2_buffers(bdg2_dir):
    print("=" * 88)
    print("PART 1: BDG2 COMMISSIONING-BUFFER DESIGN (1,432 NON-LAMB METERS, 360d -> 56d)")
    print("=" * 88)
    E, T, msite, sites = bdg2.load(Path(bdg2_dir))
    D = bdg2.daily(E, T)
    n_days = D[0].shape[0]
    starts_all = list(range(360, n_days - bdg2.GAP - 56 + 1, 28))
    starts_shift = [s for s in starts_all if s >= 360 + 42]

    print(f"\n[1A] Full {len(starts_all)}-date Truncated-Baseline Sweep [s-360, s-B), B in (0, 14, 28, 42)d:")
    print(f"  {'B':>3s} {'L':>4s} {'n_scr':>6s} {'kept':>6s} {'med|e|':>7s} {'p90|e|':>7s} "
          f"{'|e|>=10':>7s} {'cov90':>6s} {'medHW':>6s} {'fs95':>6s} {'medThr':>7s}")
    res_1a = {}
    for B in (0, 14, 28, 42):
        summ, scens = eval_bdg2_buffer_config(D, msite, sites, starts_all, B, "truncated", eval_early=True)
        res_1a[B] = (summ, scens)
        print(f"  {B:2d}d {summ['L']:3d}d {summ['n_scr']:6,d} {summ['kept_pct']:6.1%} "
              f"{summ['med_abs']:7.1%} {summ['p90_abs']:7.1%} {summ['ge10']:7.1%} "
              f"{summ['cov90']:6.1%} {summ['med_hw90']:6.1%} {summ['fs95']:6.1%} {summ['med_thr95']:7.1%}")

    print("\n  Effective NET Detection Power P(passes screen & est > 1-sided 95% LOSO thr) [rej% / atten]:")
    for cut in (10, 15, 20):
        print(f"  --- Uniform {cut}% retrofit ---")
        print(f"  {'Scenario':14s} | {'B = 0d':>21s} | {'B = 14d':>21s} | {'B = 28d':>21s} | {'B = 42d':>21s}")
        for pref in ("clean", "step14", "step28", "ramp14", "ramp28"):
            key = f"{pref}_{cut}"
            cells = []
            for B in (0, 14, 28, 42):
                st = res_1a[B][1][key]
                att_s = f"{st['atten']:+5.1%}" if np.isfinite(st["atten"]) else "   NA"
                cells.append(f"{st['net_pow']:5.1%} ({st['rej']:4.1%}/{att_s})")
            print(f"  {pref:14s} | " + " | ".join(cells))

    print(f"\n[1B] Mechanistic Decomposition on {len(starts_shift)} Common Shifted-Capable Dates (s >= 402):")
    print("     Comparing Truncated [s-360, s-B) vs Shifted Full-360d [s-360-B, s-B):")
    print(f"  {'B':>3s} | {'Trunc L':>7s} {'cov90':>6s} {'fs95':>6s} {'medThr':>7s} {'|e|>=10':>7s} | "
          f"{'Shift L':>7s} {'cov90':>6s} {'fs95':>6s} {'medThr':>7s} {'|e|>=10':>7s}")
    t_thrs, s_thrs = {}, {}
    t_sc, s_sc = {}, {}
    for B in (0, 14, 28, 42):
        st, t_sc[B] = eval_bdg2_buffer_config(D, msite, sites, starts_shift, B, "truncated", eval_early=True)
        ss, s_sc[B] = eval_bdg2_buffer_config(D, msite, sites, starts_shift, B, "shifted", eval_early=True)
        t_thrs[B] = st["med_thr95"]
        s_thrs[B] = ss["med_thr95"]
        print(f"  {B:2d}d | {st['L']:6d}d {st['cov90']:6.1%} {st['fs95']:6.1%} {st['med_thr95']:7.1%} {st['ge10']:7.1%} | "
              f"{ss['L']:6d}d {ss['cov90']:6.1%} {ss['fs95']:6.1%} {ss['med_thr95']:7.1%} {ss['ge10']:7.1%}"
              f"   (n_scr trunc={st['n_scr']:,d} [{st['kept_pct']:.1%}], shift={ss['n_scr']:,d} [{ss['kept_pct']:.1%}])")
    d_tot = t_thrs[42] - t_thrs[0]
    d_gap = s_thrs[42] - s_thrs[0]
    d_len = d_tot - d_gap
    print(f"  MDS widening (0d -> 42d): total={d_tot:+.2%}; blind-gap share={d_gap:+.2%} ({d_gap/d_tot:.0%}), "
          f"length-truncation share={d_len:+.2%} ({d_len/d_tot:.0%}).")
    print("\n  [1B-power] NET power on the 9 common dates, truncated vs shifted (same screens & LOSO thresholds;")
    print("             denominators are clean windows that pass the stability screen with a valid LBO scale):")
    print(f"  {'Scenario':12s} | " + " | ".join(f"{'B=' + str(B) + 'd trunc/shift':>21s}" for B in (0, 14, 28, 42)))
    for cut in (10, 15, 20):
        for pref in ("clean", "step14", "step28", "ramp14", "ramp28"):
            key = f"{pref}_{cut}"
            cells = [f"{t_sc[B][key]['net_pow']:9.1%}/{s_sc[B][key]['net_pow']:<9.1%}" for B in (0, 14, 28, 42)]
            print(f"  {key:12s} | " + " | ".join(f"{c:>21s}" for c in cells))


# =============================================================================
# PART 2 & PART 3: NYC LL87 Real Retrofits + LL84 Monthly Meters (2018-2025)
# =============================================================================

def parse_mo(m):
    s = str(m).strip().lower()
    if s.isdigit():
        return int(s)
    for k, v in MON_MAP.items():
        if k in s:
            return v
    raise ValueError(f"Unrecognized month: {m}")


def build_nyc_panel(ll87_recs, bbl_meta, monthly_rows, wx_rows):
    wx_mo = defaultdict(lambda: [0.0, 0.0, 0])
    for r in wx_rows:
        dt = r["DATE"]
        yr, mo = int(dt[:4]), int(dt[5:7])
        t = 0.5 * (float(r["TMAX"]) + float(r["TMIN"]))
        wx_mo[(yr, mo)][0] += max(0.0, 60.0 - t)
        wx_mo[(yr, mo)][1] += max(0.0, t - 65.0)
        wx_mo[(yr, mo)][2] += 1

    wx_cache = {}
    for yr in range(2018, 2026):
        X = np.zeros((12, 3))
        days = np.zeros(12)
        for m in range(1, 13):
            hdd, cdd, nd = wx_mo[(yr, m)]
            X[m - 1] = [1.0, hdd / nd, cdd / nd]
            days[m - 1] = nd
        wx_cache[yr] = (X, days)

    grouped = defaultdict(list)
    both_elec_rows = onsite_ren_rows = 0
    for r in monthly_rows:
        pid = str(r["property_id"])
        yr = int(r["calendar_year"])
        mo = parse_mo(r["month"])
        e_old = safe_pos_float(r.get("electricity_use_kbtu"))
        e_grid = safe_pos_float(r.get("electricity_use_grid_kbtu_"))
        e_ren = safe_pos_float(r.get("electricity_use_onsite_renewables_kbtu_"))
        if e_old > 0 and (e_grid + e_ren) > 0:
            both_elec_rows += 1
        if e_ren > 0:
            onsite_ren_rows += 1
        e = e_old if e_old > 0 else (e_grid + e_ren)
        ng = safe_pos_float(r.get("natural_gas_use_kbtu"))
        fo = sum(
            safe_pos_float(r.get(k))
            for k in (
                "fuel_oil_1_use_monthly_kbtu_",
                "fuel_oil_2_use_monthly_kbtu_",
                "fuel_oil_4_use_monthly_kbtu_",
                "fuel_oil_5_6_use_monthly_kbtu_",
            )
        )
        st = safe_pos_float(r.get("district_steam_use_kbtu_"))
        grouped[(pid, yr, mo)].append((e, ng, fo, st))

    panel = defaultdict(dict)
    schema_counts = defaultdict(Counter)
    bad_yr_e, bad_yr_ng = set(), set()
    n_dup_keys = n_dup_extra = n_coalesced_e = n_coalesced_ng = 0
    n_conflict_e = n_conflict_ng = 0
    for (pid, yr, mo), vals in grouped.items():
        if len(vals) > 1:
            n_dup_keys += 1
            n_dup_extra += len(vals) - 1
        es = sorted({round(v[0], 6) for v in vals if v[0] > 0})
        ngs = sorted({round(v[1], 6) for v in vals if v[1] > 0})
        if len(vals) > 1 and es and any(v[0] == 0.0 for v in vals):
            n_coalesced_e += 1
        if len(vals) > 1 and ngs and any(v[1] == 0.0 for v in vals):
            n_coalesced_ng += 1
        e = es[0] if len(es) == 1 else (0.0 if not es else float(np.median(es)))
        ng = ngs[0] if len(ngs) == 1 else (0.0 if not ngs else float(np.median(ngs)))
        if len(es) > 1 and es[-1] / es[0] > 1.01:
            n_conflict_e += 1
            bad_yr_e.add((pid, yr))
        if len(ngs) > 1 and ngs[-1] / ngs[0] > 1.01:
            n_conflict_ng += 1
            bad_yr_ng.add((pid, yr))
        fo = max(v[2] for v in vals)
        st = max(v[3] for v in vals)
        panel[(pid, yr)][mo] = (e, ng)
        schema_counts[yr]["rows"] += 1
        if e > 0:
            schema_counts[yr]["elec"] += 1
        if ng > 0:
            schema_counts[yr]["ng"] += 1
        if fo > 0:
            schema_counts[yr]["fo"] += 1
        if st > 0:
            schema_counts[yr]["steam"] += 1

    ll87_by_bbl = defaultdict(list)
    for r in ll87_recs:
        ll87_by_bbl[str(r["bbl"])].append(r)

    pid_bbls = defaultdict(set)
    pid_info = {}
    for bbl, m in bbl_meta.items():
        pid = str(m["property_id"])
        pid_bbls[pid].add(str(bbl))
        filings = ll87_by_bbl.get(str(bbl), [])
        if not filings:
            continue
        impl_filings = [f for f in filings if f["n_impl"] > 0]
        plan_filings = [f for f in filings if f["n_plan"] > 0]
        if impl_filings:
            sub_yrs = sorted({
                int(str(f["sub_dt"])[:4])
                for f in impl_filings
                if f.get("sub_dt") and str(f["sub_dt"])[:4].isdigit()
            })
            max_sy = max(sub_yrs) if sub_yrs else None
            cur = [
                f for f in impl_filings
                if (int(str(f["sub_dt"])[:4]) if f.get("sub_dt") and str(f["sub_dt"])[:4].isdigit() else None) == max_sy
            ]
            pid_info[pid] = {
                "group": "impl",
                "boro": str(bbl)[0],
                "ptype": m.get("primary_property_type") or "Other",
                "sub_yr": max_sy,
                "elec_kbtu": sum(float(f.get("impl_elec_kbtu") or 0.0) for f in cur),
                "gas_kbtu": sum(float(f.get("impl_gas_kbtu") or 0.0) for f in cur),
                "other_kbtu": sum(float(f.get("impl_other_kbtu") or 0.0) for f in cur),
                "tot_kbtu": sum(float(f.get("impl_tot_kbtu") or 0.0) for f in cur),
                "cats": sorted({c for f in cur for c in (f.get("impl_cats") or [])}),
            }
        elif plan_filings:
            sub_yrs = sorted({
                int(str(f["sub_dt"])[:4])
                for f in plan_filings
                if f.get("sub_dt") and str(f["sub_dt"])[:4].isdigit()
            })
            max_sy = max(sub_yrs) if sub_yrs else None
            cur = [
                f for f in plan_filings
                if (int(str(f["sub_dt"])[:4]) if f.get("sub_dt") and str(f["sub_dt"])[:4].isdigit() else None) == max_sy
            ]
            pid_info[pid] = {
                "group": "plan",
                "boro": str(bbl)[0],
                "ptype": m.get("primary_property_type") or "Other",
                "sub_yr": max_sy,
                "elec_kbtu": sum(float(f.get("plan_elec_kbtu") or 0.0) for f in cur),
                "gas_kbtu": sum(float(f.get("plan_gas_kbtu") or 0.0) for f in cur),
                "other_kbtu": sum(float(f.get("plan_other_kbtu") or 0.0) for f in cur),
                "tot_kbtu": sum(float(f.get("plan_tot_kbtu") or 0.0) for f in cur),
                "cats": sorted({c for f in cur for c in (f.get("plan_cats") or [])}),
            }
        else:
            sub_yrs = sorted({
                int(str(f["sub_dt"])[:4])
                for f in filings
                if f.get("sub_dt") and str(f["sub_dt"])[:4].isdigit()
            })
            pid_info[pid] = {
                "group": "ctrl",
                "boro": str(bbl)[0],
                "ptype": m.get("primary_property_type") or "Other",
                "sub_yr": max(sub_yrs) if sub_yrs else None,
                "elec_kbtu": 0.0,
                "gas_kbtu": 0.0,
                "other_kbtu": 0.0,
                "tot_kbtu": 0.0,
                "cats": [],
            }
    dup_pids = sum(len(bs) > 1 for bs in pid_bbls.values())
    hygiene = {
        "n_dup_keys": n_dup_keys,
        "n_dup_extra": n_dup_extra,
        "n_coalesced_e": n_coalesced_e,
        "n_coalesced_ng": n_coalesced_ng,
        "n_conflict_e": n_conflict_e,
        "n_conflict_ng": n_conflict_ng,
        "bad_yr_e": bad_yr_e,
        "bad_yr_ng": bad_yr_ng,
        "both_elec_rows": both_elec_rows,
        "onsite_ren_rows": onsite_ren_rows,
        "dup_pids": dup_pids,
    }
    return wx_cache, panel, pid_info, schema_counts, hygiene


def get_nyc_series(panel, pid, yr, mode="elec", hygiene=None):
    if hygiene is not None:
        if (pid, yr) in hygiene["bad_yr_e"]:
            return None
        if mode == "eg" and (pid, yr) in hygiene["bad_yr_ng"]:
            return None
    d = panel.get((pid, yr))
    if not d or len(d) < 12:
        return None
    arr = np.zeros(12)
    for m in range(1, 13):
        if m not in d:
            return None
        e, ng = d[m]
        if mode == "elec":
            if e <= 0:
                return None
            arr[m - 1] = e
        elif mode == "eg":
            if e <= 0 or ng <= 0:
                return None
            arr[m - 1] = e + ng
    return arr


def fit_nyc_monthly(y0, yr0, y1, yr1, wx_cache):
    X0, d0 = wx_cache[yr0]
    X1, d1 = wx_cache[yr1]
    r0 = y0 / d0
    r1 = y1 / d1
    beta = np.linalg.lstsq(X0, r0, rcond=None)[0]
    raw0 = X0 @ beta
    raw1 = X1 @ beta
    yh0 = np.maximum(raw0, 1e-6) * d0
    yh1 = np.maximum(raw1, 1e-6) * d1
    sav = float((yh1.sum() - y1.sum()) / yh1.sum())
    # DOF-adjusted CV(RMSE) with n=12 months, p=3 parameters (matches bdg2.py / ASHRAE G14)
    cv = float(np.sqrt(np.sum((y0 - yh0) ** 2) / (len(y0) - X0.shape[1])) / np.mean(y0))
    l2 = float(abs((y0[10:].sum() - yh0[10:].sum()) / yh0[10:].sum()))
    q_errs = []
    floor_hit = bool(np.any(raw0 <= 1e-6) or np.any(raw1 <= 1e-6))
    for q in range(4):
        idx = slice(3 * q, 3 * q + 3)
        mask = np.ones(12, dtype=bool)
        mask[idx] = False
        bq = np.linalg.lstsq(X0[mask], r0[mask], rcond=None)[0]
        raw_q = X0[idx] @ bq
        if np.any(raw_q <= 1e-6):
            floor_hit = True
        yp_q = np.maximum(raw_q, 1e-6) * d0[idx]
        q_errs.append(abs(yp_q.sum() - y0[idx].sum()) / yp_q.sum())
    lbo = float(np.sqrt(np.mean(np.square(q_errs))))
    return sav, cv, l2, lbo, float(yh1.sum()), float(y1.sum()), float(y0.sum()), r0 / np.mean(r0), r1 / np.mean(r0), floor_hit


def loo_peer_adjust(values, ptypes, min_group=5):
    """Strict leave-one-out same-property-type peer median subtraction."""
    by_pt = defaultdict(list)
    for i, pt in enumerate(ptypes):
        by_pt[pt].append(i)
    n = len(values)
    out = np.zeros(n)
    for i in range(n):
        peers = [values[j] for j in by_pt[ptypes[i]] if j != i]
        if len(peers) < min_group:
            peers = [values[j] for j in range(n) if j != i]
        out[i] = values[i] - float(np.median(peers))
    return out


def cv_ridge_monthly_sc(R0, R1, n_donors=25):
    """4-quarter blocked-time CV-Ridge synthetic control on normalized monthly load."""
    N = R0.shape[0]
    R0c = R0 - R0.mean(axis=1, keepdims=True)
    norms = np.linalg.norm(R0c, axis=1, keepdims=True) + 1e-12
    Cmat = (R0c / norms) @ (R0c / norms).T
    np.fill_diagonal(Cmat, -2.0)
    sc_sav = np.zeros(N)
    lambdas = (0.01, 0.1, 1.0, 10.0, 100.0)
    k = min(n_donors, N - 1)
    I_k = np.eye(k)
    for i in range(N):
        donors = np.argsort(Cmat[i])[-k:]
        D0 = R0[donors].T
        D1 = R1[donors].T
        y_pre = R0[i]
        best_l, best_err = 1.0, np.inf
        for lam in lambdas:
            sse = 0.0
            for q in range(4):
                idx = slice(3 * q, 3 * q + 3)
                m = np.ones(12, dtype=bool)
                m[idx] = False
                Xm, ym = D0[m], y_pre[m]
                mx, my = Xm.mean(0), ym.mean()
                Xc, yc = Xm - mx, ym - my
                w = np.linalg.solve(Xc.T @ Xc + lam * I_k, Xc.T @ yc)
                pred = my + (D0[idx] - mx) @ w
                sse += float((pred.sum() - y_pre[idx].sum()) ** 2)
            if sse < best_err:
                best_err, best_l = sse, lam
        mx, my = D0.mean(0), y_pre.mean()
        Xc, yc = D0 - mx, y_pre - my
        w = np.linalg.solve(Xc.T @ Xc + best_l * I_k, Xc.T @ yc)
        pred1 = np.maximum(my + (D1 - mx) @ w, 1e-6)
        sc_sav[i] = float((pred1.sum() - R1[i].sum()) / pred1.sum())
    return sc_sav


def run_part3_table(title, grp, cohorts, pid_info, panel, wx_cache, hygiene, rng, peer_by_boro=False):
    print(f"\n{title}")
    print(f"  {'Cohort (mode, window, filter)':34s} {'n_i':>4s} {'n_c':>4s} {'medClm':>6s} {'medDiD [95% CI]':>19s} "
          f"{'p(>0)':>7s} {'p(2s)':>7s} {'N=1(t95)':>12s} {'LBO1':>6s} {'P10(1s/DiD)':>11s} {'P30(1s/DiD)':>11s} {'P100(1s/DiD)':>12s}")

    def pkey(info):
        return (info["boro"], info["ptype"]) if peer_by_boro else info["ptype"]

    for lbl, y0, y1, mode, syrs, pt_filt, min_c, max_c, scr, boro_filt in cohorts:
        ctrls, trts = [], []
        for pid, info in pid_info.items():
            if pt_filt and info["ptype"] != pt_filt:
                continue
            if boro_filt and info["boro"] != boro_filt:
                continue
            s0 = get_nyc_series(panel, pid, y0, mode, hygiene)
            s1 = get_nyc_series(panel, pid, y1, mode, hygiene)
            if s0 is None or s1 is None:
                continue
            sav, cv, l2, lbo, _, _, pre_sum, _, _, _ = fit_nyc_monthly(s0, y0, s1, y1, wx_cache)
            if scr and not (cv <= 0.15 and l2 <= 0.10):
                continue
            if info["group"] == "ctrl":
                ctrls.append((pkey(info), info["ptype"], sav, max(lbo, 0.01)))
            elif info["group"] == grp and info["sub_yr"] in syrs:
                clm_k = info["elec_kbtu"] if mode == "elec" else (info["elec_kbtu"] + info["gas_kbtu"])
                clm = clm_k / pre_sum if pre_sum > 0 else 0.0
                if min_c <= clm <= max_c:
                    trts.append((pkey(info), info["ptype"], sav, max(lbo, 0.01), clm))

        if not trts or len(ctrls) < 20:
            print(f"  {lbl:34s} {len(trts):4d} {len(ctrls):4d}  (insufficient sample)")
            continue

        c_sav = np.array([c[2] for c in ctrls])
        c_lbo = np.array([c[3] for c in ctrls])
        c_by_pk = defaultdict(list)
        c_by_pt = defaultdict(list)
        for pk, pt, s, _ in ctrls:
            c_by_pk[pk].append(s)
            c_by_pt[pt].append(s)
        c_med_all = float(np.median(c_sav))

        # Leave-one-out peer adjustment on controls (falling back to ptype, then overall if < 5 peers)
        c_adj = np.zeros(len(ctrls))
        for idx_c, (pk, pt, s, _) in enumerate(ctrls):
            peers = [ctrls[j][2] for j in range(len(ctrls)) if j != idx_c and ctrls[j][0] == pk]
            if peer_by_boro and len(peers) < 5:
                peers = [ctrls[j][2] for j in range(len(ctrls)) if j != idx_c and ctrls[j][1] == pt]
            if len(peers) < 5:
                peers = [ctrls[j][2] for j in range(len(ctrls)) if j != idx_c]
            c_adj[idx_c] = s - float(np.median(peers))

        def ctrl_peer_med(pk, pt):
            if len(c_by_pk[pk]) >= 5:
                return float(np.median(c_by_pk[pk]))
            if peer_by_boro and len(c_by_pt[pt]) >= 5:
                return float(np.median(c_by_pt[pt]))
            return c_med_all

        i_adj = np.array([x[2] - ctrl_peer_med(x[0], x[1]) for x in trts])
        i_lbo = np.array([x[3] for x in trts])
        claims = np.array([x[4] for x in trts])

        n_i, n_c = len(i_adj), len(c_adj)
        thr_u = conformal_q(c_adj, 0.05)
        q_lbo = conformal_q(c_adj / c_lbo, 0.05)
        det_u = float(np.mean(i_adj > thr_u))
        det_lbo = float(np.mean(i_adj > q_lbo * i_lbo))
        p_gt = float(stats.mannwhitneyu(i_adj, c_adj, alternative="greater").pvalue)
        p_2s = float(stats.mannwhitneyu(i_adj, c_adj, alternative="two-sided").pvalue)

        # 95% bootstrap CI for treated median peer-adjusted saving (resampling at exact n_i)
        B_boot = 4000
        med_boot = np.median(rng.choice(i_adj, (B_boot, n_i), replace=True), axis=1)
        ci_lo, ci_hi = np.quantile(med_boot, [0.025, 0.975])
        med_s = f"{np.median(i_adj):+5.1%} [{ci_lo:+.1%},{ci_hi:+.1%}]"

        # Portfolio median bootstrap power ONLY when N <= min(n_i, n_c) (zero extrapolation past n_i)
        p_cells = []
        for N in (10, 30, 100):
            if N > min(n_i, n_c):
                p_cells.append("    — / —  ")
                continue
            cm1 = np.median(rng.choice(c_adj, (B_boot, N), replace=True), axis=1)
            cm2 = np.median(rng.choice(c_adj, (B_boot, N), replace=True), axis=1)
            im = np.median(rng.choice(i_adj, (B_boot, N), replace=True), axis=1)
            t1 = float(np.quantile(cm1, 0.95))
            td = float(np.quantile(cm1 - cm2, 0.95))
            p_cells.append(f"{np.mean(im > t1):4.0%}/{np.mean((im - cm2) > td):4.0%}  ")

        clm_s = f"{np.median(claims):5.1%}" if min_c > 0 or np.median(claims) > 0.001 else "  any"
        print(
            f"  {lbl:34s} {n_i:4d} {n_c:4d} {clm_s:>6s} {med_s:>19s} {p_gt:7.2g} {p_2s:7.2g} "
            f"{det_u:4.1%}({thr_u:5.1%}) {det_lbo:6.1%} {p_cells[0]:>11s} {p_cells[1]:>11s} {p_cells[2]:>12s}"
        )


def run_part2_and_part3_nyc(data_dir, force_fetch=False):
    parsed, bbl_meta, monthly_rows, wx_rows = ensure_nyc_data(data_dir, force_fetch=force_fetch)
    ll87_recs = parsed["records"]
    wx_cache, panel, pid_info, schema_counts, hygiene = build_nyc_panel(ll87_recs, bbl_meta, monthly_rows, wx_rows)

    n_impl_all = sum(1 for v in pid_info.values() if v["group"] == "impl")
    n_plan_all = sum(1 for v in pid_info.values() if v["group"] == "plan")
    n_ctrl_all = sum(1 for v in pid_info.values() if v["group"] == "ctrl")

    print("\n" + "=" * 88)
    print("PART 2: NYC LL84 MONTHLY PLACEBO BENCHMARK (PURE RECOMMENDED-ONLY CONTROLS, 2018-2025)")
    print("=" * 88)
    print(f"Dataset summary: {len(ll87_recs):,} valid-BBL LL87 filings -> {len(pid_info):,} LL84-linked properties "
          f"({n_impl_all} strict Implemented, {n_plan_all} Planned-only, {n_ctrl_all} Recommended-only controls), "
          f"{len(monthly_rows):,} monthly rows, {len(wx_rows):,} NOAA daily weather days.")
    print("LL87 Measure Status counts:", ", ".join(f"{k}={v:,d}" for k, v in sorted(parsed["status_counts"].items(), key=lambda kv: -kv[1])))
    pm = parsed["pkg_mix"]
    print(f"Mixed-package proration: Implemented {pm['impl_mixed']}/{pm['impl_total']} ({pm['impl_mixed']/max(pm['impl_total'],1):.1%}), "
          f"Planned {pm['plan_mixed']}/{pm['plan_total']} ({pm['plan_mixed']/max(pm['plan_total'],1):.1%}).")
    print("Borough distribution (1=MN, 2=BX, 3=BK, 4=QN, 5=SI):")
    for g, lbl in [("impl", "Implemented"), ("plan", "Planned-only"), ("ctrl", "Controls")]:
        bd = dict(sorted(Counter(v["boro"] for v in pid_info.values() if v["group"] == g).items()))
        print(f"  {lbl:13s}: {bd}")
    print(f"Data hygiene: dup (pid,yr,mo) keys={hygiene['n_dup_keys']} (extra rows={hygiene['n_dup_extra']}), "
          f"coalesced_elec={hygiene['n_coalesced_e']}, coalesced_gas={hygiene['n_coalesced_ng']}, "
          f"conflicting(>1%) elec_keys={hygiene['n_conflict_e']} (excl pid-yrs={len(hygiene['bad_yr_e'])}), "
          f"gas_keys={hygiene['n_conflict_ng']} (excl pid-yrs={len(hygiene['bad_yr_ng'])}), "
          f"both_old_new_elec={hygiene['both_elec_rows']}, onsite_ren_pos={hygiene['onsite_ren_rows']}, "
          f"dup_pids_across_bbls={hygiene['dup_pids']}.")
    print("Schema audit (deduplicated non-zero monthly rows by year — 2022 absent; FO only 2023-25; Steam only 2021):")
    for yr in sorted(schema_counts):
        c = schema_counts[yr]
        print(f"  {yr}: rows={c['rows']:5,d}  elec={c['elec']:5,d} ({c['elec']/c['rows']:5.1%})  "
              f"gas={c['ng']:5,d} ({c['ng']/c['rows']:5.1%})  steam={c['steam']:4,d}  fuel_oil={c['fo']:4,d}")

    # YoY structural / COVID check on controls
    print("\n[2A] Year-over-Year Control Median Weather-Adjusted Drop (Electricity) by Property Type:")
    for y0, y1 in [(2018, 2019), (2019, 2020), (2020, 2021), (2021, 2023), (2023, 2024), (2024, 2025)]:
        parts = []
        for pt, short in [("Multifamily Housing", "Multifamily"), ("Office", "Office"), ("K-12 School", "K-12")]:
            vals = []
            for pid, info in pid_info.items():
                if info["group"] != "ctrl" or info["ptype"] != pt:
                    continue
                s0 = get_nyc_series(panel, pid, y0, "elec", hygiene)
                s1 = get_nyc_series(panel, pid, y1, "elec", hygiene)
                if s0 is None or s1 is None:
                    continue
                vals.append(fit_nyc_monthly(s0, y0, s1, y1, wx_cache)[0])
            parts.append(f"{short}(n={len(vals):3d})={np.median(vals):+6.1%}" if vals else f"{short}=NA")
        print(f"  {y0} -> {y1}:  " + "  |  ".join(parts))
    mn_cov, out_cov = [], []
    for pid, info in pid_info.items():
        if info["group"] != "ctrl" or info["ptype"] != "Multifamily Housing":
            continue
        s0 = get_nyc_series(panel, pid, 2019, "elec", hygiene)
        s1 = get_nyc_series(panel, pid, 2020, "elec", hygiene)
        if s0 is None or s1 is None:
            continue
        (mn_cov if info["boro"] == "1" else out_cov).append(fit_nyc_monthly(s0, 2019, s1, 2020, wx_cache)[0])
    print(f"  (2019 -> 2020 Multifamily split: Manhattan n={len(mn_cov)} med={np.median(mn_cov):+.1%}, "
          f"Outer boroughs n={len(out_cov)} med={np.median(out_cov):+.1%})")

    # Placebo drift floor & estimator comparison (Unscreened vs Screened)
    print("\n[2B] Placebo Drift Floor on Recommended-Only Controls (Weather OLS vs Peer Median vs CV-Ridge SC):")
    print("     Monthly baseline stability screen: DOF-adjusted CV(RMSE) (n=12, p=3) <= 15% AND |Nov-Dec resid| <= 10%.")
    floor_hits_tot = 0
    for mode, mlabel in [("elec", "Electricity Only"), ("eg", "Metered Dual-Fuel (Elec+Gas)")]:
        print(f"\n  --- {mlabel} ---")
        print(f"  {'Pair':9s} {'Subset':18s} {'Estimator':14s} {'n':>5s} {'med|e|':>7s} {'p90|e|':>7s} {'|e|>=10':>8s}")
        for y0, y1 in [(2018, 2019), (2023, 2024), (2024, 2025), (2023, 2025), (2021, 2024), (2021, 2025)]:
            recs = []
            for pid, info in pid_info.items():
                if info["group"] != "ctrl":
                    continue
                s0 = get_nyc_series(panel, pid, y0, mode, hygiene)
                s1 = get_nyc_series(panel, pid, y1, mode, hygiene)
                if s0 is None or s1 is None:
                    continue
                sav, cv, l2, lbo, yh1, y1s, y0s, rn0, rn1, fhit = fit_nyc_monthly(s0, y0, s1, y1, wx_cache)
                if fhit:
                    floor_hits_tot += 1
                recs.append((info["ptype"], sav, cv, l2, lbo, yh1, y1s, y0s, rn0, rn1))
            if not recs:
                continue
            sav_u = np.array([r[1] for r in recs])
            pt_u = [r[0] for r in recs]
            peer_u = loo_peer_adjust(sav_u, pt_u)
            scr_recs = [r for r in recs if r[2] <= 0.15 and r[3] <= 0.10]
            kept = len(scr_recs) / len(recs)
            sav_s = np.array([r[1] for r in scr_recs])
            pt_s = [r[0] for r in scr_recs]
            peer_s = loo_peer_adjust(sav_s, pt_s)

            def pr_row(pair_s, sub_s, est_s, arr):
                ax = np.abs(arr)
                print(f"  {pair_s:9s} {sub_s:18s} {est_s:14s} {len(arr):5,d} "
                      f"{np.median(ax):7.1%} {np.quantile(ax, 0.90):7.1%} {np.mean(ax >= 0.10):8.1%}")

            pair_lbl = f"{y0}->{y1}"
            pr_row(pair_lbl, "Unscreened", "Weather OLS", sav_u)
            pr_row("", "Unscreened", "Same-pt peer", peer_u)
            pr_row("", f"Screened ({kept:4.1%})", "Weather OLS", sav_s)
            pr_row("", f"Screened ({kept:4.1%})", "Same-pt peer", peer_s)
            if mode == "elec" and (y0, y1) in ((2018, 2019), (2023, 2024), (2024, 2025), (2023, 2025)):
                sc_s = cv_ridge_monthly_sc(np.array([r[8] for r in scr_recs]), np.array([r[9] for r in scr_recs]))
                pr_row("", f"Screened ({kept:4.1%})", "CV-Ridge SC", sc_s)
    print(f"  (Control fits hitting 1e-6 positivity floor in OLS/LBO across 2B: {floor_hits_tot})")

    # LOPTO Conformal & Portfolio MDS + Synthetic 1-yr power
    print("\n[2C] Leave-One-Property-Type-Out (LOPTO) Exact Split Conformal Calibration (Screened Elec Controls):")
    print(f"  {'Pair':9s} {'n':>5s} {'Method':10s} {'cov90':>7s} {'medHW90':>8s} {'fs95':>7s} {'medThr95':>9s}")
    scr_2425_for_pow = None
    for y0, y1 in [(2018, 2019), (2023, 2024), (2024, 2025), (2023, 2025)]:
        recs = []
        for pid, info in pid_info.items():
            if info["group"] != "ctrl":
                continue
            s0 = get_nyc_series(panel, pid, y0, "elec", hygiene)
            s1 = get_nyc_series(panel, pid, y1, "elec", hygiene)
            if s0 is None or s1 is None:
                continue
            sav, cv, l2, lbo, yh1, y1s, y0s, _, _, _ = fit_nyc_monthly(s0, y0, s1, y1, wx_cache)
            if cv <= 0.15 and l2 <= 0.10:
                recs.append((info["ptype"], sav, max(lbo, 0.01), y1s / yh1))
        pt_cnt = Counter(r[0] for r in recs)
        grps = [r[0] if pt_cnt[r[0]] >= 15 else "Other" for r in recs]
        savs = np.array([r[1] for r in recs])
        lbos = np.array([r[2] for r in recs])
        peer = loo_peer_adjust(savs, grps)
        if (y0, y1) == (2024, 2025):
            scr_2425_for_pow = (peer, np.array([r[3] for r in recs]))
        for meth in ("LBO-norm", "Unnorm"):
            c90, f95, hws, thrs = [], [], [], []
            for hg in sorted(set(grps)):
                cal = np.array([g != hg for g in grps])
                tst = ~cal
                n_cal = int(cal.sum())
                if n_cal < 20 or tst.sum() < 5:
                    continue
                if meth == "LBO-norm":
                    q90 = conformal_q(np.abs(peer[cal]) / lbos[cal], 0.10)
                    q95 = conformal_q(peer[cal] / lbos[cal], 0.05)
                    hw, thr = q90 * lbos[tst], q95 * lbos[tst]
                else:
                    q90 = conformal_q(np.abs(peer[cal]), 0.10)
                    q95 = conformal_q(peer[cal], 0.05)
                    hw = np.full(tst.sum(), q90)
                    thr = np.full(tst.sum(), q95)
                c90.extend((np.abs(peer[tst]) <= hw).tolist())
                f95.extend((peer[tst] > thr).tolist())
                hws.extend(hw.tolist())
                thrs.extend(thr.tolist())
            print(f"  {y0}->{y1} {len(recs):5,d} {meth:10s} {np.mean(c90):7.1%} {np.median(hws):8.1%} "
                  f"{np.mean(f95):7.1%} {np.median(thrs):9.1%}")

    print("\n[2D] Portfolio MDS (N = 1, 10, 30, 100) & Reporting-Unit-Flip Fragility (Screened Elec Controls):")
    rng = np.random.default_rng(42)
    for y0, y1 in [(2018, 2019), (2023, 2024), (2024, 2025)]:
        ratios, savs = [], []
        for pid, info in pid_info.items():
            if info["group"] != "ctrl":
                continue
            s0 = get_nyc_series(panel, pid, y0, "elec", hygiene)
            s1 = get_nyc_series(panel, pid, y1, "elec", hygiene)
            if s0 is None or s1 is None:
                continue
            sav, cv, l2, _, yh1, y1s, _, _, _, _ = fit_nyc_monthly(s0, y0, s1, y1, wx_cache)
            if cv <= 0.15 and l2 <= 0.10:
                ratios.append(y1s / yh1)
                savs.append(sav)
        r_arr = np.array(ratios)
        s_arr = np.array(savs)
        n_hi = int((r_arr > 3.0).sum())
        n_lo = int((r_arr < 1.0 / 3.0).sum())
        qa = (r_arr <= 3.0) & (r_arr >= 1.0 / 3.0)
        n_ext = int((~qa).sum())
        print(f"  {y0}->{y1} (n={len(r_arr):3d}, min={r_arr.min():.3f}x, max={r_arr.max():.1f}x, "
              f">3x: {n_hi}, <1/3x: {n_lo}, total ext: {n_ext} [{n_ext/len(r_arr):.2%}]):")
        for tag, mode_agg, arr in [("Raw sum", "sum", r_arr), ("QA(3x) sum", "sum", r_arr[qa]), ("Raw median", "med", s_arr)]:
            parts = []
            for K in (1, 10, 30, 100):
                idx = rng.integers(0, len(arr), size=(4000, K))
                ps = (1.0 - arr[idx].mean(axis=1)) if mode_agg == "sum" else np.median(arr[idx], axis=1)
                parts.append(f"N={K:3d}: p90={np.quantile(np.abs(ps), 0.90):4.1%} p95={np.quantile(np.abs(ps), 0.95):4.1%} 1s95={np.quantile(ps, 0.95):4.1%}")
            print(f"    {tag:11s} | " + " | ".join(parts))

    # Synthetic 1-yr uniform 5/10/15% cut detection power on 2024->2025 screened controls
    peer_2425, _ = scr_2425_for_pow
    print(f"\n[2E] Synthetic 1-Year Uniform Retrofit Power on NYC 2024->2025 Screened Controls (n={len(peer_2425)}, Robust Median):")
    print(f"  {'True cut':>8s} | {'N=1 (thr)':>15s} | {'N=10 (thr)':>15s} | {'N=30 (thr)':>15s} | {'N=100 (thr)':>15s}")
    for cut in (0.05, 0.10, 0.15):
        cells = []
        for K in (1, 10, 30, 100):
            idx = rng.integers(0, len(peer_2425), size=(4000, K))
            null_m = np.median(peer_2425[idx], axis=1)
            thr = float(np.quantile(null_m, 0.95))
            # Uniform multiplicative cut: y1_new = (1-cut)*y1 => sav_new = 1 - (1-cut)*(1-sav) = cut + (1-cut)*sav
            alt_m = np.median(cut + (1.0 - cut) * peer_2425[idx], axis=1)
            pw = float(np.mean(alt_m > thr))
            cells.append(f"{pw:5.1%} ({thr:5.1%})")
        print(f"  {cut:8.0%} | " + " | ".join(f"{c:>15s}" for c in cells))

    # =========================================================================
    # PART 3: Real Documented NYC LL87 Retrofits vs 5-Borough Stratified Controls
    # =========================================================================
    print("\n" + "=" * 88)
    print("PART 3: REAL DOCUMENTED NYC LL87 ECMs vs 5-BOROUGH PURE RECOMMENDED-ONLY CONTROLS")
    print("=" * 88)
    for grp, gtitle in [("impl", "Strict Implemented"), ("plan", "Planned-to-be-Implemented (only)")]:
        glist = [v for v in pid_info.values() if v["group"] == grp]
        print(f"{gtitle} LL84-linked properties: {len(glist)} "
              f"(elec_claim>0: {sum(v['elec_kbtu']>0 for v in glist)}, "
              f"gas_claim>0: {sum(v['gas_kbtu']>0 for v in glist)}, "
              f"other_fuel>0: {sum(v['other_kbtu']>0 for v in glist)}, "
              f"any_claim>0: {sum(v['tot_kbtu']>0 for v in glist)}).")
        print("  Top categories:",
              ", ".join(f"{k} ({v})" for k, v in Counter(c for v in glist for c in v["cats"]).most_common(6)))

    cohorts_main = [
        ("ALL Elec 21->24 Sub22-24", 2021, 2024, "elec", {2022, 2023, 2024}, None, 0.0, 10.0, False, None),
        ("ALL Elec 21->24 Sub22-24 clm5-50%", 2021, 2024, "elec", {2022, 2023, 2024}, None, 0.05, 0.50, False, None),
        ("ALL Elec 21->25 Sub22-24", 2021, 2025, "elec", {2022, 2023, 2024}, None, 0.0, 10.0, False, None),
        ("ALL Elec 21->25 Sub22-24 clm5-50%", 2021, 2025, "elec", {2022, 2023, 2024}, None, 0.05, 0.50, False, None),
        ("ALL Elec 23->25 Sub24", 2023, 2025, "elec", {2024}, None, 0.0, 10.0, False, None),
        ("ALL Elec 23->25 Sub24 SCR", 2023, 2025, "elec", {2024}, None, 0.0, 10.0, True, None),
        ("ALL E+G  21->25 Sub22-24", 2021, 2025, "eg", {2022, 2023, 2024}, None, 0.0, 10.0, False, None),
        ("ALL E+G  21->25 Sub22-24 clm5-50%", 2021, 2025, "eg", {2022, 2023, 2024}, None, 0.05, 0.50, False, None),
        ("MF  Elec 21->24 Sub22-24", 2021, 2024, "elec", {2022, 2023, 2024}, "Multifamily Housing", 0.0, 10.0, False, None),
        ("MF  Elec 21->24 Sub22-24 SCR", 2021, 2024, "elec", {2022, 2023, 2024}, "Multifamily Housing", 0.0, 10.0, True, None),
        ("MF  Elec 21->25 Sub22-24", 2021, 2025, "elec", {2022, 2023, 2024}, "Multifamily Housing", 0.0, 10.0, False, None),
        ("MF  E+G  21->25 Sub22-24", 2021, 2025, "eg", {2022, 2023, 2024}, "Multifamily Housing", 0.0, 10.0, False, None),
        ("MF  E+G  21->25 Sub22-24 SCR", 2021, 2025, "eg", {2022, 2023, 2024}, "Multifamily Housing", 0.0, 10.0, True, None),
        ("ALL Elec 18->21 Sub19-21 (COVID!)", 2018, 2021, "elec", {2019, 2020, 2021}, None, 0.0, 10.0, False, None),
    ]
    run_part3_table(
        "[3A] Strict Implemented ECMs (fuel-matched claims; power only where N <= min(n_i, n_c)):",
        "impl", cohorts_main, pid_info, panel, wx_cache, hygiene, rng, peer_by_boro=False,
    )

    cohorts_plan = [
        ("ALL Elec 21->24 Sub22-24 (plan)", 2021, 2024, "elec", {2022, 2023, 2024}, None, 0.0, 10.0, False, None),
        ("ALL Elec 21->25 Sub22-24 (plan)", 2021, 2025, "elec", {2022, 2023, 2024}, None, 0.0, 10.0, False, None),
        ("ALL E+G  21->25 Sub22-24 (plan)", 2021, 2025, "eg", {2022, 2023, 2024}, None, 0.0, 10.0, False, None),
        ("MF  E+G  21->25 Sub22-24 (plan)", 2021, 2025, "eg", {2022, 2023, 2024}, "Multifamily Housing", 0.0, 10.0, False, None),
        ("ALL Elec 18->21 Sub19-21 (COVID)", 2018, 2021, "elec", {2019, 2020, 2021}, None, 0.0, 10.0, False, None),
    ]
    run_part3_table(
        "[3B] Separate Group: Planned-to-be-Implemented-Only (no Implemented filing; timing check):",
        "plan", cohorts_plan, pid_info, panel, wx_cache, hygiene, rng, peer_by_boro=False,
    )

    cohorts_boro = [
        ("ALL Elec 21->24 Sub22-24", 2021, 2024, "elec", {2022, 2023, 2024}, None, 0.0, 10.0, False, None),
        ("ALL Elec 21->25 Sub22-24", 2021, 2025, "elec", {2022, 2023, 2024}, None, 0.0, 10.0, False, None),
        ("ALL E+G  21->25 Sub22-24", 2021, 2025, "eg", {2022, 2023, 2024}, None, 0.0, 10.0, False, None),
        ("ALL E+G  21->25 clm5-50%", 2021, 2025, "eg", {2022, 2023, 2024}, None, 0.05, 0.50, False, None),
        ("MF  E+G  21->25 Sub22-24", 2021, 2025, "eg", {2022, 2023, 2024}, "Multifamily Housing", 0.0, 10.0, False, None),
        ("MF  E+G  21->25 Sub22-24 (MN)", 2021, 2025, "eg", {2022, 2023, 2024}, "Multifamily Housing", 0.0, 10.0, False, "1"),
        ("ALL Elec 18->21 Sub19-21 (COVID)", 2018, 2021, "elec", {2019, 2020, 2021}, None, 0.0, 10.0, False, None),
    ]
    run_part3_table(
        "[3C] Borough-and-Property-Type Peer Adjustment Sensitivity (Strict Implemented; fallback ptype if <5):",
        "impl", cohorts_boro, pid_info, panel, wx_cache, hygiene, rng, peer_by_boro=True,
    )


def main():
    t0 = time.time()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bdg2-dir", help="Directory with BDG2 electricity_cleaned.csv, weather.csv, metadata.csv (Part 1)")
    ap.add_argument("--data-dir", help="Cache directory for NYC LL87/LL84 & NOAA Central Park datasets (Parts 2-3)")
    ap.add_argument("--fetch", action="store_true", help="Force download/re-parse NYC and NOAA public datasets")
    args = ap.parse_args()
    if not args.bdg2_dir and not args.data_dir:
        ap.error("give --bdg2-dir (Part 1), --data-dir (Parts 2-3), or both")

    if args.bdg2_dir:
        run_part1_bdg2_buffers(args.bdg2_dir)
    if args.data_dir:
        run_part2_and_part3_nyc(args.data_dir, force_fetch=args.fetch)
    print(f"\nCompleted in {time.time() - t0:.1f}s.")


if __name__ == "__main__":
    main()
