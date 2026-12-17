#!/usr/bin/env python3
"""Abatement engineering & regulatory audit for P2 super-emitter methane priorities.

Extends records.py along two actionable policy/engineering axes:
  1. U.S. underground coal mine methane intensity (t CH4 / kt metric coal) against
     Regulation (EU) 2024/1787 2027 (5 t/kt) and 2031 (3 t/kt) VAM venting thresholds,
     combining EPA GHGRP RY2023 Subpart FF, MSHA quarterly production (CY2023-2026 Q3),
     EIA Coal Supply Regions & Table 8 metallurgical/thermal disposition, EPA CMOP,
     Carbon Mapper Tanager exact-STAC 2024-2026 flux, and EPA VAM RTO cost benchmarks
     (EPA CMOP U.S. CMM Financial Cash Flow Model v3.1 & EPA-430-R-19-012 / 2022 State
     Non-CO2 MACC Annex).
  2. Why 89.7% LFG-equipped super-emitting landfills still emit: EPA GHGRP RY2023
     Subpart HH engineering audit (40 CFR 98.346(i)(13) Eq. HH-8 vs HH-6 reporting,
     Table HH-3 assumed vs satellite-implied collection efficiency, exact 1-to-1
     G_mod-matched clear-imaged controls, and 89 FR 31941 RY2025 10 pp cut simulation),
     plus Global (19,918 plumes) & U.S. (4,271 plumes) persistent cluster/facility
     concentration across 150 m point clusters and facility-scale clusters.

Outputs aggregate statistics only (zero coordinates, operator names, or individual
facility names). Uses stdlib + numpy/scipy/requests only; invoke with `python3 -B`.
"""

import argparse
import csv
import io
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import numpy as np
import requests
from scipy import stats

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import records as recs  # noqa: E402

# Exact physical and IPCC AR6 Table 7.15 constants
SHORT_TO_METRIC = 0.90718474  # 1 U.S. short ton = 0.90718474 metric tonnes
MCF_TO_T_CH4 = 0.01926        # EPA CMOP standard tonnes CH4 / Mcf (68 F, 1 atm)
OX_CO2_PER_CH4 = 2.75         # Stoichiometric CO2 from CH4 oxidation (44/16)

GWP100_AR4 = 25.0             # EPA GHGRP RY2023 & EPA-430-R-19-012 basis
GWP100_FOSSIL = 29.8          # IPCC AR6 Table 7.15 fossil CH4 (coal)
GWP20_FOSSIL = 82.5           # IPCC AR6 Table 7.15 fossil CH4 (coal)
GWP100_NONFOSSIL = 27.0       # IPCC AR6 Table 7.15 non-fossil CH4 (landfills)
GWP20_NONFOSSIL = 79.7        # IPCC AR6 Table 7.15 non-fossil CH4 (landfills)

WAVE2_URLS = {
    "coalpublic2023.xlsx": "https://www.eia.gov/coal/data/public/xls/coalpublic2023.xlsx",
    "eia_table8.xlsx": "https://www.eia.gov/coal/annual/xls/table8.xlsx",
    "cmop_us_model_v31.xlsm": "https://www.epa.gov/sites/default/files/2019-02/cmm-financial-us-model-v3.1_.xlsm",
    "epa_nonco2_annex.zip": "https://www.epa.gov/system/files/other-files/2022-03/state_level_nonco2_report_data_annex-030822.zip",
    "ef_hh_cover_2023.json": "https://data.epa.gov/efservice/HH_COVER_TYPE_DETAILS/REPORTING_YEAR/2023/ROWS/0:5000/JSON",
}


def hav_km(la1: float, lo1: float, la2: float, lo2: float) -> float:
    r = 6371.0088
    p1, p2 = math.radians(la1), math.radians(la2)
    dp, dl = math.radians(la2 - la1), math.radians(lo2 - lo1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2.0 * r * math.asin(min(1.0, math.sqrt(a)))


def ffloat(val):
    if val is None:
        return None
    s = str(val).replace(",", "").strip()
    if not s or s.upper() in ("N/A", "NONE", "-"):
        return None
    try:
        return float(s)
    except ValueError:
        return None


def norm_msha_list(raw) -> list[str]:
    parts = re.split(r"[,&/;]+", str(raw or ""))
    out = []
    for p in parts:
        p = p.strip()
        if re.fullmatch(r"\d{1,2}-?\d{5}", p) or re.fullmatch(r"\d{6,7}", p):
            out.append(re.sub(r"\D", "", p).zfill(7))
    return out


def fetch_wave2(data_dir: Path):
    data_dir.mkdir(parents=True, exist_ok=True)
    recs.fetch_all(data_dir)
    for fn, url in WAVE2_URLS.items():
        dest = data_dir / fn
        if not dest.exists():
            print(f"Fetching {fn} ...")
            resp = requests.get(url, timeout=60)
            resp.raise_for_status()
            dest.write_bytes(resp.content)


def verify_cmop_v31_params(xlsm_path: Path) -> dict:
    """Verify StandaloneVAM default inputs directly from EPA CMOP v3.1 workbook XML."""
    ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(xlsm_path) as z:
        ss = [
            "".join(t.text or "" for t in si.findall(".//s:t", ns))
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("s:si", ns)
        ]
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        rmap = {rel.attrib["Id"]: rel.attrib["Target"] for rel in rels}
        rid = None
        for sh in wb.findall(".//s:sheet", ns):
            if sh.attrib["name"] == "Inputs":
                rid = sh.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]
                break
        target = ("xl/" + rmap[rid].lstrip("/")).replace("xl/xl/", "xl/")
        root = ET.fromstring(z.read(target))
        tags = {}
        for row in root.findall(".//s:sheetData/s:row", ns):
            cells = {}
            for c in row.findall("s:c", ns):
                col = re.sub(r"[0-9]+", "", c.attrib["r"])
                v = c.find("s:v", ns)
                if v is None:
                    continue
                cells[col] = ss[int(v.text)] if c.attrib.get("t") == "s" else (v.text or "")
            tag = cells.get("F", "").strip()
            if tag:
                tags[tag] = (cells.get("D", "").strip(), cells.get("G", "").strip())
    assert tags.get("user23", ("", ""))[1] == "[20-25]", f"Unexpected CAPEX range: {tags.get('user23')}"
    assert tags.get("user24", ("", ""))[1] == "[1.00-1.60]", f"Unexpected O&M range: {tags.get('user24')}"
    assert tags.get("user26", ("", ""))[1] == "[3-5]", f"Unexpected relocation range: {tags.get('user26')}"
    assert tags.get("user27", ("", ""))[1] == "[0.05-0.10]", f"Unexpected blower range: {tags.get('user27')}"
    assert float(tags["default33"][0]) == 8000.0
    assert float(tags["user16"][0]) == 10.0
    assert float(tags["default26"][0]) == 12.0
    assert float(tags["default9"][0]) == 0.59
    return tags


def vam_rto_unit_cost(
    conc_pct: float,
    capex_cfm: float = 22.5,
    om_cfm: float = 1.30,
    reloc_cfm: float = 4.0,
    reloc_yr: float = 10.0,
    blower_kwh_mcf: float = 0.075,
    elec_mwh: float = 70.0,
    hrs: float = 8000.0,
    life: int = 10,
    r: float = 0.12,
    dre: float = 0.95,
    grid_ef: float = 0.37,
    cost_mult: float = 1.0,
) -> dict:
    """Reproduce EPA CMOP v3.1 StandaloneVAM cost & net CO2e formulas per 1 Mcfm (1,000 cfm)."""
    capex_total = 1000.0 * capex_cfm * cost_mult * 1.05 * 1.05
    crf = r * (1.0 + r) ** life / ((1.0 + r) ** life - 1.0)
    ann_capex = capex_total * crf
    ann_om = 1000.0 * om_cfm * cost_mult
    mcf_yr = 60.0 * hrs  # 480,000 Mcf/yr ventilation air per 1,000 cfm
    ann_elec = (mcf_yr * blower_kwh_mcf / 1000.0) * elec_mwh * cost_mult
    ann_reloc = (1000.0 * reloc_cfm * cost_mult / reloc_yr) if reloc_yr else 0.0
    tot_ann = ann_capex + ann_om + ann_elec + ann_reloc
    ch4_destroyed = mcf_yr * (conc_pct / 100.0) * MCF_TO_T_CH4 * dre
    blower_co2 = (mcf_yr * blower_kwh_mcf / 1000.0) * grid_ef
    net_100 = ch4_destroyed * (GWP100_FOSSIL - OX_CO2_PER_CH4) - blower_co2
    net_20 = ch4_destroyed * (GWP20_FOSSIL - OX_CO2_PER_CH4) - blower_co2
    return {
        "tch4": tot_ann / ch4_destroyed,
        "gwp100_gross": tot_ann / (ch4_destroyed * GWP100_FOSSIL),
        "gwp100_net": tot_ann / net_100,
        "gwp20_gross": tot_ann / (ch4_destroyed * GWP20_FOSSIL),
        "gwp20_net": tot_ann / net_20,
    }


def load_eia_table8_met_shares(path: Path) -> dict:
    """Parse EIA Annual Coal Report Table 8 (2025 disposition: metallurgical vs non-metallurgical)."""
    ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    out = {}
    with zipfile.ZipFile(path) as z:
        ss = [
            "".join(t.text or "" for t in si.findall(".//s:t", ns))
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("s:si", ns)
        ]
        root = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
        for row in root.findall(".//s:sheetData/s:row", ns):
            vals = []
            for c in row.findall("s:c", ns):
                v = c.find("s:v", ns)
                vals.append(ss[int(v.text)] if (v is not None and c.attrib.get("t") == "s") else (v.text if v is not None else ""))
            if len(vals) >= 7 and vals[0] and not vals[0].startswith(("Table ", "(thousand", "Coal-Producing", "-", "Note:")):
                label = vals[0].strip()
                met = sum(ffloat(vals[i]) or 0.0 for i in (1, 3, 5))
                nonmet = sum(ffloat(vals[i]) or 0.0 for i in (2, 4, 6))
                if met + nonmet > 0:
                    out[label] = (met, nonmet, 100.0 * met / (met + nonmet))
    return out


def hier_cluster(rows: list[dict], fac_rad_map: dict, impute_map=None):
    """Two-stage hierarchical clustering: 150 m point sources (daily max) -> facility clusters (daily sum)."""
    by_sec = defaultdict(list)
    for r in rows:
        sec = r["ipcc_sector"]
        d = r["datetime"][:10]
        q_raw = float(r["emission_auto"]) if r["emission_auto"] else 0.0
        q = q_raw if q_raw > 0.0 else (impute_map.get(sec, 0.0) if impute_map else 0.0)
        by_sec[sec].append((d, float(r["plume_latitude"]), float(r["plume_longitude"]), q, r["country"]))

    pts150 = []
    for sec, pts in by_sec.items():
        pts.sort()
        srcs = []
        grid = defaultdict(list)
        cell = 0.05
        for d, lat, lon, q, cn in pts:
            gx, gy = int(math.floor(lon / cell)), int(math.floor(lat / cell))
            dxm = max(1, int(math.ceil(1.0 / max(0.2, math.cos(math.radians(lat))))))
            near = []
            for dx in range(-dxm, dxm + 1):
                for dy in (-1, 0, 1):
                    for idx in grid.get((gx + dx, gy + dy), ()):
                        dist_m = hav_km(lat, lon, srcs[idx]["lat"], srcs[idx]["lon"]) * 1000.0
                        if dist_m <= 150.0:
                            near.append((dist_m, idx))
            if not near:
                idx = len(srcs)
                srcs.append({"sec": sec, "country": cn, "lat": lat, "lon": lon, "em_by_day": defaultdict(float)})
                grid[(gx, gy)].append(idx)
            else:
                idx = min(near)[1]
            srcs[idx]["em_by_day"][d] = max(srcs[idx]["em_by_day"][d], q)
        pts150.extend(srcs)

    facs = []
    by_sec_p = defaultdict(list)
    for p in pts150:
        by_sec_p[p["sec"]].append(p)
    for sec, plist in by_sec_p.items():
        rad = fac_rad_map[sec]
        plist.sort(key=lambda x: min(x["em_by_day"].keys()))
        fsrcs = []
        grid = defaultdict(list)
        cell = max(0.05, (rad / 111000.0) * 1.5)
        for p in plist:
            lat, lon = p["lat"], p["lon"]
            gx, gy = int(math.floor(lon / cell)), int(math.floor(lat / cell))
            dxm = max(1, int(math.ceil(1.0 / max(0.2, math.cos(math.radians(lat))))))
            near = []
            for dx in range(-dxm, dxm + 1):
                for dy in (-1, 0, 1):
                    for idx in grid.get((gx + dx, gy + dy), ()):
                        dist_m = hav_km(lat, lon, fsrcs[idx]["lat"], fsrcs[idx]["lon"]) * 1000.0
                        if dist_m <= rad:
                            near.append((dist_m, idx))
            if not near:
                idx = len(fsrcs)
                fsrcs.append({"sec": sec, "country": p["country"], "lat": lat, "lon": lon, "em_by_day": defaultdict(float), "n_pts": 0})
                grid[(gx, gy)].append(idx)
            else:
                idx = min(near)[1]
            fsrcs[idx]["n_pts"] += 1
            for d, q in p["em_by_day"].items():
                fsrcs[idx]["em_by_day"][d] += q
        facs.extend(fsrcs)

    for cl in (pts150, facs):
        for s in cl:
            days = sorted(s["em_by_day"].keys())
            d0 = days[0]
            s["n_days"] = len(days)
            s["tot"] = sum(s["em_by_day"].values())
            s["post_d0"] = sum(v for dd, v in s["em_by_day"].items() if dd > d0)
            s["ge2d"] = s["tot"] if len(days) >= 2 else 0.0
    return pts150, facs


def conc_metrics(clusters: list[dict], key: str = "post_d0") -> dict:
    pos = sorted([c for c in clusters if c[key] > 0.0], key=lambda x: -x[key])
    tot = sum(c[key] for c in pos)
    if tot <= 0.0:
        return {}
    ns = {}
    cum = 0.0
    for i, c in enumerate(pos, 1):
        cum += c[key]
        for pct in (25, 50, 75, 90):
            if pct not in ns and cum >= (pct / 100.0) * tot:
                ns[pct] = i
    top50 = pos[: ns[50]]
    sec_tot = defaultdict(float)
    for c in pos:
        sec_tot[c["sec"]] += c[key]
    return {
        "n_all": len(clusters),
        "n_rec": len(pos),
        "tot_kgh": tot,
        "ns": ns,
        "sec_pct": {k: 100.0 * v / tot for k, v in sorted(sec_tot.items(), key=lambda x: -x[1])},
        "top50_sec": dict(Counter(c["sec"] for c in top50).most_common()),
        "top50_cn": Counter(c["country"] for c in top50),
        "pos": pos,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--obs-dir", default="/tmp/obs/carbonmapper", help="Read-only 7-basin STAC JSON directory")
    ap.add_argument("--data-dir", default="/tmp/rgw_methane", help="Cached public regulatory & Carbon Mapper data")
    ap.add_argument("--fetch", action="store_true", help="Download any missing datasets into --data-dir")
    args = ap.parse_args()

    obs_dir, data_dir = Path(args.obs_dir), Path(args.data_dir)
    if args.fetch:
        fetch_wave2(data_dir)

    # Load shared EPA GHGRP RY2023 Direct Point Emitters (verified AR4 GWP100=25)
    with zipfile.ZipFile(data_dir / "ghgrp_2023_summary.zip") as z:
        ghgp_bytes = z.read("ghgp_data_2023.xlsx")
    with zipfile.ZipFile(io.BytesIO(ghgp_bytes)) as z2:
        assert b"IPCC's AR4" in z2.read("xl/sharedStrings.xml"), "AR4 check failed"
    ghg_direct = recs.read_xlsx_sheet(ghgp_bytes, "Direct Point Emitters", header_row=3)
    ghg_by_fid = {int(float(r["Facility Id"])): r for r in ghg_direct if r.get("Facility Id")}
    m_col = [k for k in ghg_direct[0].keys() if "Methane" in k][0]

    # Load global Carbon Mapper Tanager CH4 plume catalog
    all_csv = list(csv.DictReader(open(data_dir / "cm_tan_global_plumes.csv")))
    assert len({r["plume_id"] for r in all_csv}) == len(all_csv), "Duplicate plume_ids"

    # =========================================================================
    # SECTION 1: U.S. UNDERGROUND COAL METHANE INTENSITY vs EU 2024/1787
    # =========================================================================
    print("=== 1. U.S. Underground Coal Methane Intensity vs Regulation (EU) 2024/1787 ===")
    ef_ff = json.loads((data_dir / "ef_ff_2023.json").read_text())
    ef_ff_sum = {int(r["facility_id"]): r for r in json.loads((data_dir / "ef_ff_summary_2023.json").read_text())}

    msha_meta = {}
    with zipfile.ZipFile(data_dir / "msha_mines.zip") as z:
        with z.open("Mines.txt") as f:
            for r in csv.DictReader(io.TextIOWrapper(f, encoding="latin-1"), delimiter="|"):
                msha_meta[re.sub(r"\D", "", r["MINE_ID"]).zfill(7)] = r

    msha_prod_yr = defaultdict(lambda: defaultdict(float))
    msha_prod_q = defaultdict(lambda: defaultdict(float))
    with zipfile.ZipFile(data_dir / "msha_prod.zip") as z:
        with z.open("MinesProdQuarterly.txt") as f:
            for r in csv.DictReader(io.TextIOWrapper(f, encoding="latin-1"), delimiter="|"):
                mid = re.sub(r"\D", "", r["MINE_ID"]).zfill(7)
                yr, qtr = int(r["CAL_YR"]), int(r["CAL_QTR"])
                st = float(r["COAL_PRODUCTION"] or 0.0)
                msha_prod_yr[mid][yr] += st
                msha_prod_q[mid][(yr, qtr)] += st

    eia23 = {}
    for r in recs.read_xlsx_sheet(data_dir / "coalpublic2023.xlsx", "Hist_Coal_Prod", header_row=2):
        mid = re.sub(r"\D", "", str(r.get("MSHA ID", ""))).zfill(7) if r.get("MSHA ID") else ""
        if mid:
            eia23[mid] = r
    eia_t8 = load_eia_table8_met_shares(data_dir / "eia_table8.xlsx")

    # Build 58 Subpart FF facility records with strict state-verified MSHA-ID audit
    ff = {}
    for r in ef_ff:
        fid = int(r["facility_id"])
        if fid not in ff:
            xl = ghg_by_fid.get(fid, {})
            st = xl.get("State", "")
            raw_mids = norm_msha_list(r["msha_identification_number"])
            in_msha = [m for m in raw_mids if m in msha_meta]
            st_ok = [m for m in in_msha if msha_meta[m]["STATE"] == st]
            excl_reason = None
            if not raw_mids:
                excl_reason = "non_msha_permit_id"
            elif not in_msha:
                excl_reason = "msha_id_not_found"
            elif not st_ok:
                excl_reason = "cross_state_reporter_mismatch"
            ff[fid] = {
                "fid": fid,
                "mids": st_ok,
                "excl_reason": excl_reason,
                "ch4_t": 0.0,
                "state": st,
                "lat": ffloat(xl.get("Latitude")),
                "lon": ffloat(xl.get("Longitude")),
                "xl_ch4_t": (ffloat(xl.get(m_col)) or 0.0) / GWP100_AR4,
            }
        if r["ghg_name"] == "METHANE":
            ff[fid]["ch4_t"] += float(r["ghg_quantity"] or 0.0)

    # Reconcile Envirofacts FF CH4 vs quarterly summary & Direct Point Emitters Excel
    q_diffs = sum(
        abs(m["ch4_t"] - sum(float(ef_ff_sum[fid].get(f"quarter_{q}_methane_emissions") or 0) for q in (1, 2, 3, 4))) > 10.0
        for fid, m in ff.items()
    )
    xl_diffs = sum(abs(m["ch4_t"] - m["xl_ch4_t"]) > 10.0 for m in ff.values())
    assert q_diffs == 0, f"FF quarterly mismatch: {q_diffs}"

    # 1-to-1 same-state CMOP Active Mine spatial matching (<=15 km primary, <=25 km sensitivity)
    cmop_feats = json.loads((data_dir / "cmop_mines.geojson").read_text())["features"]
    cmop_act = [
        (float(f["properties"].get("Latitude") or f["properties"].get("Lat")),
         -abs(float(f["properties"].get("Longitude") or f["properties"].get("Long"))),
         f["properties"])
        for f in cmop_feats
        if f["properties"].get("Mine_Type") == "Active Mine"
    ]
    for rad_km, key in ((15.0, "cmop15"), (25.0, "cmop25")):
        pairs = []
        for fid, m in ff.items():
            if m["lat"] is None:
                continue
            for ci, (cla, clo, cp) in enumerate(cmop_act):
                if cp.get("State") == m["state"]:
                    d = hav_km(m["lat"], m["lon"], cla, clo)
                    if d <= rad_km:
                        pairs.append((d, fid, ci))
        pairs.sort()
        uf, uc = set(), set()
        for _, fid, ci in pairs:
            if fid not in uf and ci not in uc:
                uf.add(fid)
                uc.add(ci)
                ff[fid][key] = cmop_act[ci][2]

    win_quarters = [(2024, 4), (2025, 1), (2025, 2), (2025, 3), (2025, 4), (2026, 1), (2026, 2), (2026, 3)]
    for m in ff.values():
        m["prod22_kt"] = sum(msha_prod_yr[mid].get(2022, 0.0) for mid in m["mids"]) * SHORT_TO_METRIC / 1000.0
        m["prod23_st"] = sum(msha_prod_yr[mid].get(2023, 0.0) for mid in m["mids"])
        m["eia23_st"] = sum(ffloat(eia23.get(mid, {}).get("Production (short tons)")) or 0.0 for mid in m["mids"])
        m["prod23_kt"] = m["prod23_st"] * SHORT_TO_METRIC / 1000.0
        m["prod25_kt"] = sum(msha_prod_yr[mid].get(2025, 0.0) for mid in m["mids"]) * SHORT_TO_METRIC / 1000.0
        p_win_st = sum(msha_prod_q[mid].get(yq, 0.0) for mid in m["mids"] for yq in win_quarters)
        m["prod_win_kt_yr"] = (p_win_st / 2.0) * SHORT_TO_METRIC / 1000.0
        regs = {eia23[mid].get("Coal Supply Region", "") for mid in m["mids"] if mid in eia23 and eia23[mid].get("Coal Supply Region")}
        m["eia_region"] = next(iter(regs), "")
        cm = m.get("cmop25")
        m["has_vam_ox"] = bool(
            cm and ("VAM oxidation" in str(cm.get("End_Use", "")) or cm.get("Mine_Status") == "VAM and Drained Gas Project")
        )

    tot_ff_all = sum(m["ch4_t"] for m in ff.values())
    clean = [m for m in ff.values() if m["mids"] and m["prod23_kt"] > 0.0]
    excl = [m for m in ff.values() if not m["mids"]]
    eia_exact = sum(abs(m["prod23_st"] - m["eia23_st"]) <= 5.0 for m in clean)
    for m in clean:
        m["int23"] = m["ch4_t"] / m["prod23_kt"]

    tot_clean = sum(m["ch4_t"] for m in clean)
    tot_kt = sum(m["prod23_kt"] for m in clean)
    ints_sorted = sorted(m["int23"] for m in clean)
    print(f"  All EPA GHGRP RY2023 Subpart FF mines: n={len(ff)}, CH4={tot_ff_all:,.0f} t/yr "
          f"(AR6 fossil GWP100={tot_ff_all*GWP100_FOSSIL/1e6:.2f} MtCO2e, GWP20={tot_ff_all*GWP20_FOSSIL/1e6:.2f} MtCO2e)")
    print(f"  Reconciliation: FF vs quarterly sum diffs={q_diffs}/58; FF vs Excel Direct Emitters diffs={xl_diffs}/58 (multi-subpart C,D,FF)")
    print(f"  State-verified deterministic MSHA-ID match: n={len(clean)}/58 ({100*tot_clean/tot_ff_all:.1f}% of FF CH4, 100% producing CY2023)")
    print(f"    Excluded non-standard/mismatched IDs: n={len(excl)} ({dict(Counter(m['excl_reason'] for m in excl))}), CH4={sum(m['ch4_t'] for m in excl):,.0f} t ({100*sum(m['ch4_t'] for m in excl)/tot_ff_all:.1f}%)")
    print(f"    MSHA CY2023 vs EIA coalpublic2023 exact match (<=5 st): {eia_exact}/{len(clean)}; CY2023 output={tot_kt:,.1f} kt ({sum(m['prod23_st'] for m in clean)/1e6:.2f} M short tons)")
    print(f"    Intensity (t CH4/kt metric coal): prod-weighted={tot_clean/tot_kt:.2f}, median={np.median(ints_sorted):.2f}, IQR={np.percentile(ints_sorted,25):.2f}-{np.percentile(ints_sorted,75):.2f}, p90={np.percentile(ints_sorted,90):.2f}")

    for thresh, yr_lbl in ((5.0, "EU 2027"), (3.0, "EU 2031")):
        sub = [m for m in clean if m["int23"] > thresh]
        nv = [m for m in sub if not m["has_vam_ox"]]
        c_all = sum(m["ch4_t"] for m in sub)
        c_nv = sum(m["ch4_t"] for m in nv)
        kt_s = sum(m["prod23_kt"] for m in sub)
        print(f"  >{thresh:.0f} t/kt ({yr_lbl}): {len(sub)}/{len(clean)} mines ({100*len(sub)/len(clean):.1f}%), {len(nv)} with ZERO VAM oxidation")
        print(f"    All >{thresh:.0f}: {c_all:,.0f} t CH4 ({100*c_all/tot_clean:.1f}% matched / {100*c_all/tot_ff_all:.1f}% all FF; {100*kt_s/tot_kt:.1f}% coal output)")
        print(f"    Zero-VAM >{thresh:.0f}: {c_nv:,.0f} t CH4 = {c_nv*GWP100_FOSSIL/1e6:.2f} MtCO2e/yr (AR6 GWP100=29.8) | {c_nv*GWP20_FOSSIL/1e6:.2f} MtCO2e/yr (AR6 GWP20=82.5)")

    # CMOP VAM-only intensity sub-audit (all 28 active CMOP mines carry Year=2022 -> align to CY2022 MSHA prod, plus CY2023 sensitivity)
    cmop_years = Counter(int(cp.get("Year")) for _, _, cp in cmop_act if cp.get("Year"))
    print(f"  CMOP Active Mine vintage years: {dict(cmop_years)}")
    for key, rad in (("cmop15", 15), ("cmop25", 25)):
        cm_m = [m for m in clean if m.get(key) is not None]
        for prod_lbl, pkey in (("CY2022 matched", "prod22_kt"), ("CY2023 sens.", "prod23_kt")):
            tv = tf = vc5 = vc3 = 0.0
            n5 = n3 = n_valid = 0
            for m in cm_m:
                if m[pkey] <= 0.0:
                    continue
                n_valid += 1
                v_mmcfd = ffloat(m[key].get("VAM_Emissions__million_cf_d_")) or 0.0
                v_t = v_mmcfd * 365.0 * 1000.0 * MCF_TO_T_CH4
                v_int = v_t / m[pkey]
                tv += v_t
                tf += m["ch4_t"]
                if v_int > 5.0:
                    n5 += 1
                    vc5 += v_t
                if v_int > 3.0:
                    n3 += 1
                    vc3 += v_t
            print(f"  CMOP 2022 VAM-only (1-to-1 <= {rad} km, {prod_lbl}, n={n_valid}): VAM/FF23={tv/tf:.2f} | "
                  f">5 t/kt={n5}/{n_valid} ({vc5:,.0f} t = {vc5*GWP100_FOSSIL/1e6:.2f} Mt100 / {vc5*GWP20_FOSSIL/1e6:.2f} Mt20) | "
                  f">3 t/kt={n3}/{n_valid} ({vc3:,.0f} t = {vc3*GWP100_FOSSIL/1e6:.2f} Mt100 / {vc3*GWP20_FOSSIL/1e6:.2f} Mt20)")

    # EIA Table 8 Metallurgical vs Thermal Basin Breakdown
    print("\n  EIA Annual Coal Report Table 8 (2025 Disposition: Metallurgical % of State Total):")
    for lbl in ("Illinois", "Indiana", "Kentucky (West)", "Colorado", "Ohio", "West Virginia (Northern)",
                "Pennsylvania (Bituminous)", "Kentucky (East)", "West Virginia (Southern)", "Alabama", "Virginia"):
        if lbl in eia_t8:
            met, nonmet, mpct = eia_t8[lbl]
            print(f"    {lbl:28s}: Met={met:7,.0f} | Non-Met={nonmet:7,.0f} kst | Met share={mpct:5.1f}% (Thermal={100-mpct:5.1f}%)")

    pure_therm = [m for m in clean if m["eia_region"] in ("Illinois Basin", "Uinta Region") or m["state"] == "OH"]
    therm_dom = [m for m in clean if m["eia_region"] in ("Appalachia Northern", "Illinois Basin", "Uinta Region")]
    coking_hvy = [m for m in clean if m["eia_region"] in ("Appalachia Southern", "Appalachia Central")]
    print("\n  Basin Thermal vs Coking Cohort Breakdown (53 state-verified FF mines, zero-VAM counts/MtCO2e):")
    for name, grp in (
        ("100%-Thermal states (IL, IN, KY-W, CO, OH)", pure_therm),
        ("Thermal-dominant basins (N-App + IL Basin + Uinta)", therm_dom),
        ("Coking-heavy basins (S-App AL + C-App VA/S-WV/E-KY)", coking_hvy),
    ):
        g5 = [m for m in grp if m["int23"] > 5.0 and not m["has_vam_ox"]]
        g3 = [m for m in grp if m["int23"] > 3.0 and not m["has_vam_ox"]]
        c5, c3 = sum(m["ch4_t"] for m in g5), sum(m["ch4_t"] for m in g3)
        tot_g, kt_g = sum(m["ch4_t"] for m in grp), sum(m["prod23_kt"] for m in grp)
        print(f"    {name:52s}: n={len(grp):2d}, CH4={tot_g:7,.0f} t (wavg={tot_g/kt_g:5.2f} t/kt) | "
              f">5 0-VAM={len(g5):2d} ({c5*GWP100_FOSSIL/1e6:5.2f} Mt100 / {c5*GWP20_FOSSIL/1e6:5.2f} Mt20) | "
              f">3 0-VAM={len(g3):2d} ({c3*GWP100_FOSSIL/1e6:5.2f} Mt100 / {c3*GWP20_FOSSIL/1e6:5.2f} Mt20)")

    # Satellite-Observed 2024-2026 Coal Mine Intensities (Exact STAC)
    print("\n  Satellite-Observed 2024-2026 Coal Mine Intensity (Exact STAC vs MSHA 2024 Q4-2026 Q3 & CY2025):")
    us_coal = [r for r in all_csv if r["country"] == "United States" and r["ipcc_sector"] == "Coal Mining (1B1a)"]
    coal_med_q = float(np.median([float(r["emission_auto"]) for r in us_coal if r["emission_auto"] and float(r["emission_auto"]) > 0]))
    coal_scene_files = [obs_dir / "appalachia_scenes.json"] + [
        data_dir / f"coal_scenes_{k}.json" for k in ("al_warrior", "c_app", "il_basin", "co_coal", "wa_coal")
    ]
    coal_scenes = recs.parse_scenes_stac(coal_scene_files, date(2026, 11, 11))
    ff_pts = [(m["lat"], m["lon"], fid) for fid, m in ff.items() if m["lat"] is not None]

    for imp_lbl, imp_val in (("Zero-fill", None), (f"Imputed ({coal_med_q:.1f} kg/h)", coal_med_q)):
        srcs = recs.cluster_csv_plumes(us_coal, radius=150.0, end_dt=date(2026, 11, 11), impute_val=imp_val)
        by_fid = defaultdict(list)
        for s in srcs:
            la, lo = s["pos"]
            best = min((hav_km(la, lo, fla, flo), fid) for fla, flo, fid in ff_pts)
            if best[0] <= 15.0:
                by_fid[best[1]].append(s)
        rows = []
        for fid, vs in by_fid.items():
            m = ff[fid]
            if not m["mids"]:
                continue
            union_cl = set()
            det_by_day = defaultdict(float)
            vent_rate = post_rate = 0.0
            n_cl_v = n_post_v = 0
            for v in vs:
                _, cl, _ = recs.score_point_passes(v["pos"][0], v["pos"][1], coal_scenes, 25.0)
                union_cl.update(cl)
                for d, q in v["em"].items():
                    det_by_day[d] += q
                if cl:
                    n_cl_v += 1
                    vent_rate += sum(v["em"].get(d, 0.0) for d in cl) / len(cl)
                    d0 = min(v["det"])
                    later = [d for d in cl if d > d0]
                    if later:
                        n_post_v += 1
                        post_rate += sum(v["em"].get(d, 0.0) for d in later) / len(later)
            if n_cl_v == 0:
                continue
            union_rate = sum(det_by_day.get(d, 0.0) for d in union_cl) / len(union_cl)
            rows.append({
                "m": m,
                "n_cl_days": len(union_cl),
                "n_post_v": n_post_v,
                "sat_v": vent_rate * 8.76,
                "sat_u": union_rate * 8.76,
                "sat_p": post_rate * 8.76,
            })
        prod_r = [r for r in rows if r["m"]["prod_win_kt_yr"] > 0.0]
        sc2_r = [r for r in prod_r if r["n_cl_days"] >= 2]
        for tag, sub in (("All producing matched", prod_r), (">=2 clear passes", sc2_r)):
            sv = sum(r["sat_v"] for r in sub)
            su = sum(r["sat_u"] for r in sub)
            sff = sum(r["m"]["ch4_t"] for r in sub)
            skt = sum(r["m"]["prod_win_kt_yr"] for r in sub)
            g5 = [r for r in sub if r["sat_v"] / r["m"]["prod_win_kt_yr"] > 5.0]
            g3 = [r for r in sub if r["sat_v"] / r["m"]["prod_win_kt_yr"] > 3.0]
            g5_u = sum(r["sat_u"] / r["m"]["prod_win_kt_yr"] > 5.0 for r in sub)
            g3_u = sum(r["sat_u"] / r["m"]["prod_win_kt_yr"] > 3.0 for r in sub)
            g5_25 = sum(r["m"]["prod25_kt"] > 0 and r["sat_v"] / r["m"]["prod25_kt"] > 5.0 for r in sub)
            g3_25 = sum(r["m"]["prod25_kt"] > 0 and r["sat_v"] / r["m"]["prod25_kt"] > 3.0 for r in sub)
            ag5 = sum((r["sat_v"] / r["m"]["prod_win_kt_yr"] > 5.0) == (r["m"]["int23"] > 5.0) for r in sub)
            ag3 = sum((r["sat_v"] / r["m"]["prod_win_kt_yr"] > 3.0) == (r["m"]["int23"] > 3.0) for r in sub)
            post_sub = [r for r in sub if r["n_post_v"] > 0]
            p5 = sum(r["sat_p"] / r["m"]["prod_win_kt_yr"] > 5.0 for r in post_sub)
            p3 = sum(r["sat_p"] / r["m"]["prod_win_kt_yr"] > 3.0 for r in post_sub)
            print(f"    [{imp_lbl} | {tag}] n={len(sub)}: Sat={sv:,.0f} t/yr ({sv/sff:.2f}x GHGRP; union {su/sff:.2f}x), wavg={sv/skt:.2f} t/kt")
            print(f"      >5 t/kt: {len(g5)}/{len(sub)} ({sum(r['sat_v'] for r in g5)*GWP100_FOSSIL/1e6:.2f} Mt100 / {sum(r['sat_v'] for r in g5)*GWP20_FOSSIL/1e6:.2f} Mt20) | union={g5_u} | CY25={g5_25} | post-d0={p5}/{len(post_sub)} | GHGRP agree={ag5}/{len(sub)}")
            print(f"      >3 t/kt: {len(g3)}/{len(sub)} ({sum(r['sat_v'] for r in g3)*GWP100_FOSSIL/1e6:.2f} Mt100 / {sum(r['sat_v'] for r in g3)*GWP20_FOSSIL/1e6:.2f} Mt20) | union={g3_u} | CY25={g3_25} | post-d0={p3}/{len(post_sub)} | GHGRP agree={ag3}/{len(sub)}")

    # =========================================================================
    # SECTION 2: VAM RTO ABATEMENT COST BENCHMARK (EPA CMOP v3.1 + EPA MACC)
    # =========================================================================
    print("\n=== 2. VAM RTO Abatement Cost Benchmark (EPA CMOP v3.1 & EPA Non-CO2 MACC) ===")
    verify_cmop_v31_params(data_dir / "cmop_us_model_v31.xlsm")
    print("  Verified EPA CMOP v3.1 StandaloneVAM parameters directly from .xlsm XML: "
          "CAPEX=$20-25/cfm (+5% cont, +5% soft), O&M=$1.00-1.60/cfm-yr, reloc=$3-5/cfm, "
          "blower=0.05-0.10 kWh/mcf @ $70/MWh, 8000 h/yr, 10-yr life, 95% DRE, CMOP default grid EF=0.59 tCO2/MWh [0.40-1.20]; "
          "base case updates grid EF to 0.37 tCO2/MWh (recent U.S. grid avg; 0.59 sensitivity printed below).")
    for r_rate, mult, lbl in (
        (0.12, 1.00, "CMOP v3.1 nominal (12% real DR, ~2015-2019 USD, grid EF=0.37)"),
        (0.07, 1.00, "Social discount rate (7% real DR, ~2015-2019 USD, grid EF=0.37)"),
        (0.12, 1.35, "2025-2026 cost-inflated (+35% CAPEX/O&M/elec, 12% real DR, grid EF=0.37)"),
        (0.07, 1.35, "2025-2026 cost-inflated (+35% CAPEX/O&M/elec, 7% real DR, grid EF=0.37)"),
    ):
        print(f"  {lbl}:")
        for c in (0.3, 0.5, 0.7, 0.9):
            mid = vam_rto_unit_cost(c, r=r_rate, cost_mult=mult, grid_ef=0.37)
            lo = vam_rto_unit_cost(c, capex_cfm=20.0, om_cfm=1.00, reloc_cfm=0.0, reloc_yr=0, blower_kwh_mcf=0.05, elec_mwh=50.0, r=r_rate, cost_mult=mult, grid_ef=0.37)
            hi = vam_rto_unit_cost(c, capex_cfm=25.0, om_cfm=1.60, reloc_cfm=5.0, reloc_yr=5.0, blower_kwh_mcf=0.10, elec_mwh=90.0, r=r_rate, cost_mult=mult, grid_ef=0.37)
            print(f"    VAM {c:.1f}% CH4: ${mid['tch4']:4.0f}/tCH4 | AR6 GWP100 net=${mid['gwp100_net']:5.2f} ({lo['gwp100_net']:.2f}-{hi['gwp100_net']:.2f}) | "
                  f"AR6 GWP20 net=${mid['gwp20_net']:4.2f} ({lo['gwp20_net']:.2f}-{hi['gwp20_net']:.2f})")
    # Print exact CMOP v3.1 default grid EF=0.59 sensitivity for 0.3%-0.7% CH4
    s059_nom = [vam_rto_unit_cost(c, r=0.12, cost_mult=1.00, grid_ef=0.59)["gwp100_net"] for c in (0.7, 0.5, 0.3)]
    s059_inf = [vam_rto_unit_cost(c, r=0.12, cost_mult=1.35, grid_ef=0.59)["gwp100_net"] for c in (0.7, 0.5, 0.3)]
    print(f"  CMOP default grid EF=0.59 sensitivity (0.7/0.5/0.3% CH4, 12% DR, AR6 GWP100 net): "
          f"nominal=${s059_nom[0]:.2f}/${s059_nom[1]:.2f}/${s059_nom[2]:.2f} | +35%=${s059_inf[0]:.2f}/${s059_inf[1]:.2f}/${s059_inf[2]:.2f}")

    # Cross-check against EPA 2022 State-Level Non-CO2 Mitigation Report MACC (AR4 GWP100=25, 5% DR, 0% tax, ~2015/2017 USD)
    with zipfile.ZipFile(data_dir / "epa_nonco2_annex.zip") as z:
        with z.open("state_level_nonco2_maccs-030822.csv") as f:
            sav = defaultdict(list)
            for row in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig")):
                if row["Source"] == "COL" and row["Tech"] == "SAV" and row["Year"] in ("2025", "2030"):
                    q, p = float(row["Q_ch4"] or 0), float(row["P"] or 0)
                    if q > 0:
                        sav[row["Year"]].append((p, q))
    for yr in ("2025", "2030"):
        pts = sorted(sav[yr])
        tq = sum(q for _, q in pts)
        wavg_ar4 = sum(p * q for p, q in pts) / tq
        q10 = sum(q for p, q in pts if p <= 10.0)
        q20 = sum(q for p, q in pts if p <= 20.0)
        cum = 0.0
        med_ar4 = pts[0][0]
        for p, q in pts:
            cum += q
            if cum >= 0.5 * tq:
                med_ar4 = p
                break
        # Convert EPA AR4 (GWP=25) -> $/tCH4 -> AR6 fossil gross (29.8 / 82.5) AND apples-to-apples net-of-oxidation (27.05 / 79.75)
        tch4_wavg = wavg_ar4 * GWP100_AR4
        net100 = GWP100_FOSSIL - OX_CO2_PER_CH4
        net20 = GWP20_FOSSIL - OX_CO2_PER_CH4
        print(f"  EPA State Non-CO2 MACC (COL SAV {yr}, AR4=25, 5% DR): Q={tq:.2f} MtCO2e_AR4 ({tq/25*GWP100_FOSSIL:.2f} Mt100 / {tq/25*GWP20_FOSSIL:.2f} Mt20)")
        print(f"    wavg=${wavg_ar4:.2f}/tCO2e_AR4 (med=${med_ar4:.2f}, {100*q10/tq:.1f}% <=$10, {100*q20/tq:.1f}% <=$20) -> ${tch4_wavg:.0f}/tCH4")
        print(f"      AR6 gross (29.8/82.5): GWP100=${tch4_wavg/GWP100_FOSSIL:.2f} (+35%: ${1.35*tch4_wavg/GWP100_FOSSIL:.2f}) | GWP20=${tch4_wavg/GWP20_FOSSIL:.2f} (+35%: ${1.35*tch4_wavg/GWP20_FOSSIL:.2f})")
        print(f"      AR6 net-of-ox (27.05/79.75): GWP100=${tch4_wavg/net100:.2f} (+35%: ${1.35*tch4_wavg/net100:.2f}) | GWP20=${tch4_wavg/net20:.2f} (+35%: ${1.35*tch4_wavg/net20:.2f})")

    # =========================================================================
    # SECTION 3: EPA GHGRP SUBPART HH LANDFILL ENGINEERING & EQUATION HH-8 AUDIT
    # =========================================================================
    print("\n=== 3. EPA GHGRP Subpart HH Landfill Engineering & Eq. HH-8 Audit ===")
    ef_hh_info = {str(r["facility_id"]): r for r in json.loads((data_dir / "ef_hh_info_2023.json").read_text())}
    ef_hh_gcs = {str(r["facility_id"]): r for r in json.loads((data_dir / "ef_hh_gcs_2023.json").read_text())}
    ef_hh_cov = defaultdict(set)
    for r in json.loads((data_dir / "ef_hh_cover_2023.json").read_text()):
        if r.get("cover_type_name"):
            ef_hh_cov[str(r["facility_id"])].add(r["cover_type_name"].strip())

    lmop_rows = recs.read_xlsx_sheet(data_dir / "landfilllmopdata.xlsx", "LMOP Database", 0)
    lmop_by_ghgrp = {str(r.get("GHGRP ID", "")).strip(): r for r in lmop_rows if str(r.get("GHGRP ID", "")).strip().isdigit()}
    lmop_pts = []
    for r in lmop_rows:
        la, lo = ffloat(r.get("Latitude")), ffloat(r.get("Longitude"))
        if la and lo:
            if r.get("State") not in ("GU", "MP", "AS") and 60.0 <= lo <= 130.0:
                lo = -lo
            lmop_pts.append((la, lo, r))
    lmop_proj = recs.read_xlsx_sheet(data_dir / "lmopdata.xlsx", "LMOP Database", 0)
    op_proj_lfids = {r["Landfill ID"] for r in lmop_proj if r.get("Current Project Status") == "Operational"}

    # Clear Tanager CONUS scene bounding boxes (<25% cloud, <=2026-11-11) for non-detected imaging control
    conus_sc = json.loads((data_dir / "cm_conus_scenes_annotated.json").read_text())
    clear_tan_boxes = [
        (str(s["timestamp"])[:10], *s["bounds"])
        for s in conus_sc
        if str(s.get("platform", "")).startswith("tan")
        and str(s.get("timestamp", ""))[:10] <= "2026-11-11"
        and s.get("cloud_cover_pct") is not None
        and float(s["cloud_cover_pct"]) < 25.0
        and s.get("bounds")
        and len(s["bounds"]) == 4
    ]

    # Build master table of all 1,125 RY2023 Subpart HH landfills
    hh = {}
    for fid_s, info in ef_hh_info.items():
        xl = ghg_by_fid.get(int(fid_s), {})
        lat, lon = ffloat(xl.get("Latitude")), ffloat(xl.get("Longitude"))
        ch4_rep = (ffloat(xl.get(m_col)) or 0.0) / GWP100_AR4
        gcs = ef_hh_gcs.get(fid_s)
        lm = lmop_by_ghgrp.get(fid_s)
        if lm is None and lat is not None:
            best = None
            for lla, llo, lr in lmop_pts:
                if abs(lla - lat) <= 0.05 and abs(llo - lon) <= 0.05:
                    d = hav_km(lat, lon, lla, llo)
                    if d <= 2.0 and (best is None or d < best[0]):
                        best = (d, lr)
            if best:
                lm = best[1]
        cl_days = 0
        if lat is not None:
            cl_days = len({dt for dt, x0, y0, x1, y1 in clear_tan_boxes if x0 <= lon <= x1 and y0 <= lat <= y1})
        hh5 = ffloat(gcs.get("equation_hh5_result")) if gcs else None
        hh6 = ffloat(gcs.get("equation_hh6_result")) if gcs else None
        hh7 = ffloat(gcs.get("equation_hh7_result")) if gcs else None
        hh8 = ffloat(gcs.get("equation_hh8_result")) if gcs else None
        ce = ffloat(gcs.get("est_gas_collection_efficiency")) if gcs else None
        r_hh4 = ffloat(gcs.get("annual_qty_recoverd_ch4_eq_hh4")) if gcs else None
        g_mod = ffloat(info.get("annual_modeled_ch4_generation"))
        area_m2 = ffloat(info.get("lndfil_surface_containing_wste"))
        wells = ffloat(gcs.get("number_of_wells")) if gcs else None
        inp_hh6 = str(gcs.get("ch4_gen_input_to_equation_hh6", "")) if gcs else ""
        tol = max(10.0, 0.03 * ch4_rep)
        rep_eq = "none"
        if gcs and hh6 is not None and hh8 is not None:
            d6, d8 = abs(ch4_rep - hh6), abs(ch4_rep - hh8)
            if d6 <= tol and d8 <= tol:
                rep_eq = "both"
            elif d8 <= tol:
                rep_eq = "HH-8"
            elif d6 <= tol:
                rep_eq = "HH-6"
            else:
                rep_eq = "other"
        hh[fid_s] = {
            "fid": fid_s,
            "lat": lat,
            "lon": lon,
            "ch4_rep": ch4_rep,
            "has_gcs": gcs is not None,
            "is_open": info.get("is_landfill_open") == "Y",
            "leachate": info.get("leachate_recirculation_used") == "Y",
            "g_mod": g_mod,
            "area_ha": (area_m2 / 1e4) if (area_m2 and area_m2 > 0) else None,
            "ce": ce,
            "r_hh4": r_hh4,
            "hh5": hh5,
            "hh6": hh6,
            "hh7": hh7,
            "hh8": hh8,
            "inp_hh6": inp_hh6,
            "rep_eq": rep_eq,
            "wells": wells,
            "wells_ha": (wells / (area_m2 / 1e4)) if (wells is not None and area_m2 and area_m2 > 0) else None,
            "covers": ef_hh_cov.get(fid_s, set()),
            "wip": ffloat(lm.get("Waste in Place (tons)")) if lm else None,
            "has_lfg_energy": bool(lm and lm.get("Landfill ID") in op_proj_lfids),
            "cl_conus_days": cl_days,
            "detected": False,
            "sat_0": None,
            "sat_imp": None,
            "sat_post_0": None,
            "sat_post_imp": None,
            "n_later": 0,
            "persistent": None,
        }

    # 3A. Fleet-wide 40 CFR 98.346(i)(13) Eq. HH-8 vs Eq. HH-6 reporting audit
    gcs_all = [h for h in hh.values() if h["has_gcs"] and h["ce"] is not None]
    eq_cnt = Counter(h["rep_eq"] for h in gcs_all)
    hh8_rep = [h for h in gcs_all if h["rep_eq"] == "HH-8"]
    tot_hh6_on_hh8 = sum(h["hh6"] for h in hh8_rep)
    tot_hh8_on_hh8 = sum(h["hh8"] for h in hh8_rep)
    vol_hh8_lt = []
    mand_hh8 = disc_tot = disc_small = 0
    for h in gcs_all:
        tol = max(10.0, 0.03 * h["ch4_rep"])
        is_mand = ("HH-4" in h["inp_hh6"]) or ((h["r_hh4"] or 0.0) >= (h["g_mod"] or 0.0))
        if not is_mand and abs(h["hh6"] - h["hh8"]) > tol:
            disc_tot += 1
            if (h["rep_eq"] == "HH-8" and h["hh8"] < h["hh6"]) or (h["rep_eq"] == "HH-6" and h["hh6"] < h["hh8"]):
                disc_small += 1
        if h["rep_eq"] == "HH-8":
            if is_mand:
                mand_hh8 += 1
            elif h["hh8"] < h["hh6"]:
                vol_hh8_lt.append(h)

    v6_sum = sum(h["hh6"] for h in vol_hh8_lt)
    v8_sum = sum(h["hh8"] for h in vol_hh8_lt)
    # Simulate 89 FR 31941 (April 25, 2024; effective RY2025) 10 pp Table HH-3 cut (60/75/95% -> 50/65/85%)
    # Exact algebraic identity from 40 CFR 98.343(c)(3)(ii): HH-7 = [R/(CE*f_rec)]*(1-OX),
    # HH-8 = HH-7 - R*(1-OX) + R*(1-DE*f_dest) => Delta_HH8 = HH-7 * (CE_old/CE_new - 1)
    # (OX, f_rec, DE, f_dest cancel identically; exact when A2=0, upper bound when A2>0).
    def sim_hh8_ry25(h):
        if not h["ce"] or h["ce"] <= 0.10 or h["hh8"] is None or h["hh7"] is None or h["hh7"] <= 0.0:
            return h["hh8"] or 0.0
        ce_old = h["ce"]
        ce_new = max(0.05, ce_old - 0.10)
        return h["hh8"] + h["hh7"] * ((ce_old / ce_new) - 1.0)

    v8_ry25_uncapped = sum(sim_hh8_ry25(h) for h in vol_hh8_lt)
    v8_ry25_capped = sum(min(h["hh6"], sim_hh8_ry25(h)) for h in vol_hh8_lt)
    print(f"  RY2023 Subpart HH fleet: n={len(hh)} total, n={len(gcs_all)} LFG-equipped with GCS details")
    print(f"  40 CFR 98.346(i)(13) reported equation (n={len(gcs_all)}): {dict(eq_cnt)} (HH-8={100*eq_cnt['HH-8']/len(gcs_all):.1f}%)")
    print(f"    All HH-8 reporters (n={len(hh8_rep)}): sum(HH-6)={tot_hh6_on_hh8:,.0f} t/yr vs sum(HH-8)={tot_hh8_on_hh8:,.0f} t/yr ({tot_hh6_on_hh8/tot_hh8_on_hh8:.2f}x)")
    print(f"    Discretionary reporters (R < G_mod, |HH6-HH8|>tol): {disc_small}/{disc_tot} ({100*disc_small/disc_tot:.1f}%) selected the SMALLER equation")
    print(f"    Voluntary HH-8 where HH-8 < HH-6 (n={len(vol_hh8_lt)}; mandatory HH-8 n={mand_hh8}): "
          f"HH-6={v6_sum:,.0f} vs HH-8={v8_sum:,.0f} t/yr ({v6_sum/v8_sum:.2f}x; gap={v6_sum-v8_sum:,.0f} t = "
          f"{(v6_sum-v8_sum)*GWP100_NONFOSSIL/1e6:.1f} MtCO2e100 / {(v6_sum-v8_sum)*GWP20_NONFOSSIL/1e6:.1f} MtCO2e20)")
    print(f"    89 FR 31941 RY2025 10 pp CE-cut sim [exact Delta=HH7*(CE_old/CE_new-1)] on voluntary HH-8 (n={len(vol_hh8_lt)}):")
    print(f"      Uncapped HH-8 rises {v8_sum:,.0f} -> {v8_ry25_uncapped:,.0f} t/yr ({v8_ry25_uncapped/v8_sum:.2f}x, closing {100*(v8_ry25_uncapped-v8_sum)/(v6_sum-v8_sum):.1f}% of HH-6 gap)")
    print(f"      Capped at min(HH-6, HH-8_new) (discretionary switch): {v8_sum:,.0f} -> {v8_ry25_capped:,.0f} t/yr ({v8_ry25_capped/v8_sum:.2f}x, closing {100*(v8_ry25_capped-v8_sum)/(v6_sum-v8_sum):.1f}% of HH-6 gap)")

    # 3B. Unique nearest-landfill (<=2 km) match of Tanager 6A hotspots & exact STAC scoring
    us_lf = [r for r in all_csv if r["country"] == "United States" and r["ipcc_sector"] == "Solid Waste (6A)"]
    lf_med_q = float(np.median([float(r["emission_auto"]) for r in us_lf if r["emission_auto"] and float(r["emission_auto"]) > 0]))
    lf_scenes = recs.parse_scenes_stac([data_dir / "us_landfill_stac_scenes.json"], date(2026, 11, 11))
    hh_pts = [(h["lat"], h["lon"], fid_s) for fid_s, h in hh.items() if h["lat"] is not None]

    for imp_val, k_all, k_post in ((None, "sat_0", "sat_post_0"), (lf_med_q, "sat_imp", "sat_post_imp")):
        srcs = recs.cluster_csv_plumes(us_lf, radius=150.0, end_dt=date(2026, 11, 11), impute_val=imp_val)
        by_fid = defaultdict(list)
        for s in srcs:
            la, lo = s["pos"]
            best = None
            for hla, hlo, fid_s in hh_pts:
                if abs(hla - la) <= 0.05 and abs(hlo - lo) <= 0.05:
                    d = hav_km(la, lo, hla, hlo)
                    if d <= 2.0 and (best is None or d < best[0]):
                        best = (d, fid_s)
            if best:
                by_fid[best[1]].append(s)
        for fid_s, hs in by_fid.items():
            hh[fid_s]["detected"] = True
            union_cl = set()
            det_by_day = defaultdict(float)
            all_det = set()
            for s in hs:
                _, cl, _ = recs.score_point_passes(s["pos"][0], s["pos"][1], lf_scenes, 25.0)
                union_cl.update(cl)
                all_det.update(s["det"])
                for d, q in s["em"].items():
                    det_by_day[d] += q
            _, cent_cl, _ = recs.score_point_passes(hh[fid_s]["lat"], hh[fid_s]["lon"], lf_scenes, 25.0)
            cl_use = sorted(union_cl | set(cent_cl))
            d0 = min(all_det)
            later = [d for d in cl_use if d > d0]
            hh[fid_s]["n_later"] = len(later)
            if later:
                hh[fid_s]["persistent"] = any(d in all_det for d in later)
                hh[fid_s][k_all] = (sum(det_by_day.get(d, 0.0) for d in cl_use) / len(cl_use)) * 8.76
                hh[fid_s][k_post] = (sum(det_by_day.get(d, 0.0) for d in later) / len(later)) * 8.76

    det_gcs = [h for h in gcs_all if h["detected"]]
    nd_gcs = [h for h in gcs_all if not h["detected"]]
    nd_clr = [h for h in nd_gcs if h["cl_conus_days"] >= 1]
    pers_n = sum(h["persistent"] is True for h in det_gcs)
    pers_d = sum(h["persistent"] is not None for h in det_gcs)
    print(f"\n  Nearest-matched (<=2 km) LFG-equipped HH landfills: detected={len(det_gcs)}/{len(gcs_all)} ({100*len(det_gcs)/len(gcs_all):.1f}%), "
          f"facility persistence={pers_n}/{pers_d} ({100*pers_n/pers_d:.1f}%)")
    print(f"  Clear-imaged (<25% cloud, {len(clear_tan_boxes)} CONUS Tanager scenes) non-detected LFG-equipped controls: {len(nd_clr)}/{len(nd_gcs)} ({100*len(nd_clr)/len(nd_gcs):.1f}%)")

    # 3C. Progressive control comparisons (All clear-imaged, Large G_mod>=15kt, and Exact 1-to-1 +-10% G_mod matched!)
    pool = list(h for h in nd_clr if h["g_mod"] and h["g_mod"] > 0)
    pairs10 = []
    for h in sorted((x for x in det_gcs if x["g_mod"] and x["g_mod"] > 0), key=lambda x: -x["g_mod"]):
        best_i, best_d = None, 1e9
        for i, c in enumerate(pool):
            d = abs(math.log(h["g_mod"]) - math.log(c["g_mod"]))
            if d < best_d and d <= math.log(1.10):
                best_d, best_i = d, i
        if best_i is not None:
            pairs10.append((h, pool.pop(best_i)))

    comparisons = [
        ("All clear-imaged LFG HH", det_gcs, nd_clr),
        ("Large (WIP >= 10M t) clear-imaged", [h for h in det_gcs if h["wip"] and h["wip"] >= 10e6], [h for h in nd_clr if h["wip"] and h["wip"] >= 10e6]),
        ("Large (G_mod >= 15 kt/yr) clear-imaged", [h for h in det_gcs if h["g_mod"] and h["g_mod"] >= 15000], [h for h in nd_clr if h["g_mod"] and h["g_mod"] >= 15000]),
        ("1-to-1 G_mod-matched (+-10%) clear-imaged", [p[0] for p in pairs10], [p[1] for p in pairs10]),
    ]
    for lbl, a, b in comparisons:
        is_paired = lbl.startswith("1-to-1")
        print(f"\n  Control Audit [{lbl}: det n={len(a)} vs ctrl n={len(b)}]:")
        for fn_lbl, fn in (
            ("is_open", lambda h: h["is_open"]),
            ("leachate_recirc", lambda h: h["leachate"]),
            ("has_lfg_energy", lambda h: h["has_lfg_energy"]),
            ("reports_HH8", lambda h: h["rep_eq"] == "HH-8"),
            ("has_clay_cover", lambda h: "CLAY COVER" in h["covers"]),
        ):
            a1, b1 = sum(fn(h) for h in a), sum(fn(h) for h in b)
            _, p = stats.fisher_exact([[a1, len(a) - a1], [b1, len(b) - b1]])
            extra = ""
            if is_paired:
                n10 = sum(fn(x) and not fn(y) for x, y in zip(a, b))
                n01 = sum((not fn(x)) and fn(y) for x, y in zip(a, b))
                p_mc = stats.binomtest(min(n10, n01), n10 + n01, 0.5).pvalue if (n10 + n01) > 0 else 1.0
                extra = f" | McNemar p={p_mc:.4g}"
            print(f"    {fn_lbl:16s}: det={100*a1/len(a):5.1f}% vs ctrl={100*b1/len(b):5.1f}% | Fisher p={p:.4g}{extra}")
        for cn_lbl, fn in (
            ("g_mod (t/yr)", lambda h: h["g_mod"]),
            ("ch4_rep (t/yr)", lambda h: h["ch4_rep"]),
            ("est_CE (%)", lambda h: h["ce"] * 100.0 if h["ce"] is not None else None),
            ("R/G_mod (%)", lambda h: 100.0 * h["r_hh4"] / h["g_mod"] if (h["r_hh4"] is not None and h["g_mod"]) else None),
            ("area_ha", lambda h: h["area_ha"]),
            ("wells_per_ha", lambda h: h["wells_ha"]),
        ):
            va = [fn(h) for h in a if fn(h) is not None]
            vb = [fn(h) for h in b if fn(h) is not None]
            _, p = stats.mannwhitneyu(va, vb, alternative="two-sided")
            extra = ""
            if is_paired:
                diffs = [fn(x) - fn(y) for x, y in zip(a, b) if fn(x) is not None and fn(y) is not None]
                diffs_nz = [d for d in diffs if d != 0]
                p_w = stats.wilcoxon(diffs_nz).pvalue if diffs_nz else 1.0
                extra = f" | Wilcoxon p={p_w:.4g}"
            print(f"    {cn_lbl:16s}: det med={np.median(va):8.2f} vs ctrl med={np.median(vb):8.2f} | MWU p={p:.4g}{extra}")

    # 3D. Satellite vs GHGRP & Table HH-3 CE Shortfall on Scored LFG-Equipped HH Landfills
    def rep_ry25_capped(h):
        if h["rep_eq"] != "HH-8":
            return h["ch4_rep"]
        is_disc = ((h["r_hh4"] or 0.0) < (h["g_mod"] or 0.0)) and ("HH-4" not in h["inp_hh6"])
        val = sim_hh8_ry25(h)
        return min(h["hh6"], val) if is_disc else val

    def rep_ry25_uncapped(h):
        return sim_hh8_ry25(h) if h["rep_eq"] == "HH-8" else h["ch4_rep"]

    def exact_facility_ox(h):
        """Exact Table HH-4 OX from Eq. HH-5 = G_mod * (1 - OX) (0 f_rec distortion)."""
        if h["g_mod"] and h["g_mod"] > 0 and h["hh5"] is not None:
            return min(0.35, max(0.0, 1.0 - (h["hh5"] / h["g_mod"])))
        return 0.10

    scored = [h for h in det_gcs if h["sat_0"] is not None and h["ch4_rep"] > 0.0 and h["r_hh4"] is not None]
    s_rep = sum(h["ch4_rep"] for h in scored)
    s_hh6 = sum(h["hh6"] for h in scored)
    s_hh8 = sum(h["hh8"] for h in scored)
    s_0 = sum(h["sat_0"] for h in scored)
    s_i = sum(h["sat_imp"] for h in scored)
    s_p0 = sum(h["sat_post_0"] for h in scored)
    s_pi = sum(h["sat_post_imp"] for h in scored)
    s_rep_ry25 = sum(rep_ry25_capped(h) for h in scored)
    s_rep_ry25_unc = sum(rep_ry25_uncapped(h) for h in scored)
    print(f"\n  Scored LFG-Equipped HH Landfills (>=1 later clear pass, n={len(scored)}; HH-8={sum(h['rep_eq']=='HH-8' for h in scored)}):")
    print(f"    Reported GHGRP={s_rep:,.0f} t/yr (Eq HH-8={s_hh8:,.0f}) | Unreported Eq HH-6={s_hh6:,.0f} t/yr | Sim RY2025 (89 FR 31941): capped={s_rep_ry25:,.0f}, uncapped={s_rep_ry25_unc:,.0f} t/yr")
    print(f"    Sat all-clear: 0-fill={s_0:,.0f} ({s_0/s_rep:.2f}x rep, {s_0/s_hh6:.2f}x HH-6, {s_0/s_rep_ry25:.2f}x RY25-cap / {s_0/s_rep_ry25_unc:.2f}x uncap) | "
          f"imputed={s_i:,.0f} ({s_i/s_rep:.2f}x rep, {s_i/s_hh6:.2f}x HH-6, {s_i/s_rep_ry25:.2f}x RY25-cap / {s_i/s_rep_ry25_unc:.2f}x uncap)")
    print(f"    Sat post-d0:   0-fill={s_p0:,.0f} ({s_p0/s_rep:.2f}x rep, {s_p0/s_hh6:.2f}x HH-6) | "
          f"imputed={s_pi:,.0f} ({s_pi/s_rep:.2f}x rep, {s_pi/s_hh6:.2f}x HH-6)")

    r0_arr = [h["sat_0"] / h["ch4_rep"] for h in scored]
    ri_arr = [h["sat_imp"] / h["ch4_rep"] for h in scored]
    ce_arr = [h["ce"] for h in scored]
    ox_claimed = [exact_facility_ox(h) for h in scored]
    ox_dist = Counter(round(x, 2) for x in ox_claimed)
    ce_sat0_preox = [h["r_hh4"] / (h["r_hh4"] + h["sat_0"] / 0.90) for h in scored]
    ce_sati_ox0 = [h["r_hh4"] / (h["r_hh4"] + h["sat_imp"]) for h in scored]
    ce_sati_ox10 = [h["r_hh4"] / (h["r_hh4"] + h["sat_imp"] / 0.90) for h in scored]
    ce_sati_oxcl = [h["r_hh4"] / (h["r_hh4"] + h["sat_imp"] / (1.0 - exact_facility_ox(h))) for h in scored]
    ce_satpi_ox10 = [h["r_hh4"] / (h["r_hh4"] + h["sat_post_imp"] / 0.90) for h in scored]
    rho0, p0 = stats.spearmanr(ce_arr, r0_arr)
    rhoi, pi = stats.spearmanr(ce_arr, ri_arr)
    print(f"    Exact facility-claimed OX (1 - HH-5/G_mod, n={len(ox_claimed)}): dist={dict(sorted(ox_dist.items()))}, med={np.median(ox_claimed):.2f}")
    print(f"    Overall median CE: Table HH-3 assumed={100*np.median(ce_arr):.1f}% vs sat-implied (imputed): "
          f"OX=0.0 -> {100*np.median(ce_sati_ox0):.1f}%, OX=0.10 -> {100*np.median(ce_sati_ox10):.1f}% (post-d0 {100*np.median(ce_satpi_ox10):.1f}%; 0-fill {100*np.median(ce_sat0_preox):.1f}%), "
          f"claimed OX -> {100*np.median(ce_sati_oxcl):.1f}%")
    print(f"    Spearman(assumed CE, Sat/GHGRP): 0-fill rho={rho0:+.3f} (p={p0:.4g}) | imputed rho={rhoi:+.3f} (p={pi:.4g})")

    print("    By Assumed Table HH-3 CE Bin:")
    for blbl, cond in (("CE < 75%", lambda h: h["ce"] < 0.75), ("75% <= CE < 85%", lambda h: 0.75 <= h["ce"] < 0.85), ("CE >= 85%", lambda h: h["ce"] >= 0.85)):
        sub = [h for h in scored if cond(h)]
        t0 = sum(h["sat_0"] for h in sub) / sum(h["ch4_rep"] for h in sub)
        ti = sum(h["sat_imp"] for h in sub) / sum(h["ch4_rep"] for h in sub)
        tpi = sum(h["sat_post_imp"] for h in sub) / sum(h["ch4_rep"] for h in sub)
        t_ry25_cap = sum(h["sat_imp"] for h in sub) / sum(rep_ry25_capped(h) for h in sub)
        t_ry25_unc = sum(h["sat_imp"] for h in sub) / sum(rep_ry25_uncapped(h) for h in sub)
        med_i = float(np.median([h["sat_imp"] / h["ch4_rep"] for h in sub]))
        ce_a = 100.0 * float(np.median([h["ce"] for h in sub]))
        ce_ox0 = 100.0 * float(np.median([h["r_hh4"] / (h["r_hh4"] + h["sat_imp"]) for h in sub]))
        ce_ox10 = 100.0 * float(np.median([h["r_hh4"] / (h["r_hh4"] + h["sat_imp"] / 0.90) for h in sub]))
        ce_oxcl = 100.0 * float(np.median([h["r_hh4"] / (h["r_hh4"] + h["sat_imp"] / (1.0 - exact_facility_ox(h))) for h in sub]))
        ce_spi = 100.0 * float(np.median([h["r_hh4"] / (h["r_hh4"] + h["sat_post_imp"] / 0.90) for h in sub]))
        gt2_i = sum(h["sat_imp"] / h["ch4_rep"] > 2.0 for h in sub)
        print(f"      {blbl:16s} (n={len(sub):2d}): Sat/Rep={t0:.2f}x (imp {ti:.2f}x, post-d0 imp {tpi:.2f}x) | vs RY25={t_ry25_cap:.2f}x cap / {t_ry25_unc:.2f}x uncap | "
              f"med imp={med_i:.2f}x (>2x: {gt2_i}/{len(sub)}) | CE assumed={ce_a:.1f}% vs sat OX=0/0.10/claimed={ce_ox0:.1f}%/{ce_ox10:.1f}%/{ce_oxcl:.1f}% (post-d0 OX=0.10: {ce_spi:.1f}%)")

    # =========================================================================
    # SECTION 4: GLOBAL & U.S. PERSISTENT FACILITY/CLUSTER CONCENTRATION
    # =========================================================================
    print("\n=== 4. Global & U.S. Persistent Facility/Cluster Concentration (19,918 Plumes; cumulative plume-day t/h) ===")
    fac_rad = defaultdict(lambda: 500.0, {"Coal Mining (1B1a)": 15000.0, "Solid Waste (6A)": 2000.0, "Oil & Gas (1B2)": 500.0})
    us_csv = [r for r in all_csv if r["country"] == "United States"]

    def sec_meds(rows):
        out = {}
        for sec in {r["ipcc_sector"] for r in rows}:
            vals = [float(r["emission_auto"]) for r in rows if r["ipcc_sector"] == sec and r["emission_auto"] and float(r["emission_auto"]) > 0]
            out[sec] = float(np.median(vals)) if vals else 0.0
        return out

    for scope, rows in (("GLOBAL", all_csv), ("U.S.", us_csv)):
        imap = sec_meds(rows)
        print(f"\n  --- {scope} ({len(rows):,} Tanager CH4 plumes) ---")
        for imp_lbl, im in (("Zero-fill", None), ("Imputed", imap)):
            p150, facs = hier_cluster(rows, fac_rad, im)
            for scale_lbl, cl in (("150m point", p150), ("Facility (15km/2km/500m)", facs)):
                m_post = conc_metrics(cl, "post_d0")
                m_ge2 = conc_metrics(cl, "ge2d")
                coal_lf = m_post["sec_pct"].get("Coal Mining (1B1a)", 0.0) + m_post["sec_pct"].get("Solid Waste (6A)", 0.0)
                print(f"    [{scale_lbl:24s} | {imp_lbl:9s}] all={m_post['n_all']:5,}, rec={m_post['n_rec']:4,} | "
                      f"post-d0 ({m_post['tot_kgh']/1e3:7.1f} t/h): 25%={m_post['ns'][25]:3d}, 50%={m_post['ns'][50]:3d}, 75%={m_post['ns'][75]:4d}, 90%={m_post['ns'][90]:4d} | "
                      f">=2d: 25%={m_ge2['ns'][25]:3d}, 50%={m_ge2['ns'][50]:3d}, 75%={m_ge2['ns'][75]:4d}")
                print(f"      Sector post-d0: 1B2={m_post['sec_pct'].get('Oil & Gas (1B2)',0):.1f}%, 1B1a={m_post['sec_pct'].get('Coal Mining (1B1a)',0):.1f}%, "
                      f"6A={m_post['sec_pct'].get('Solid Waste (6A)',0):.1f}% (Coal+LF={coal_lf:.1f}%) | top-50% mix={m_post['top50_sec']}")
                if imp_lbl == "Zero-fill":
                    for sec in ("Coal Mining (1B1a)", "Solid Waste (6A)", "Oil & Gas (1B2)"):
                        sm = conc_metrics([c for c in cl if c["sec"] == sec], "post_d0")
                        print(f"        {sec:20s}: all={sm['n_all']:5,}, rec={sm['n_rec']:4,} -> 25%={sm['ns'][25]:3d}, 50%={sm['ns'][50]:3d}, 75%={sm['ns'][75]:4d}")
                if scope == "GLOBAL" and imp_lbl == "Zero-fill" and scale_lbl.startswith("Facility"):
                    by_c = defaultdict(lambda: defaultdict(float))
                    for c in m_post["pos"]:
                        by_c[c["country"]][c["sec"]] += c["post_d0"]
                    print("      Top 10 Countries (Global Facility-Scale post-d0 zero-fill):")
                    for cn, sd in sorted(by_c.items(), key=lambda x: -sum(x[1].values()))[:10]:
                        ct = sum(sd.values())
                        dom = ", ".join(f"{k.split('(')[-1].rstrip(')')}:{100*v/ct:.0f}%" for k, v in sorted(sd.items(), key=lambda x: -x[1])[:3])
                        print(f"        {cn:26s}: {100*ct/m_post['tot_kgh']:5.1f}% (top-50% n={m_post['top50_cn'][cn]:2d}; {dom})")


if __name__ == "__main__":
    main()
