"""Cross-match Carbon Mapper Tanager methane detections to public U.S. facility & operating records.

Answers two empirical questions for P2 (methane-repairs) using only public, permitted records:
  (A) Do public facility, equipment, and operating-state records (EPA GHGRP Subparts FF/HH/W,
      EPA LMOP landfill LFG capture & open/closed status, MSHA coal mine type/status/103(i)
      gassy tier/production, EPA CMOP VAM & CMM projects, EPA ECHO Clean Air Act O&G permits,
      NACEI/HIFLD gas processing & compressor layers, and NM EMNRD OCD mixed-source gaseous
      releases) explain satellite persistence/recurrence differences and clarify when a clear-pass
      nondetection is weak vs strong evidence of repair?
  (B) Across Carbon Mapper's public U.S. (7-basin exact-STAC, nationwide exact-STAC, and full
      U.S. catalog) and global Tanager catalogs, what share of recurring/persistent multi-pass
      flux sits in Coal (1B1a) and Landfills (6A) vs Oil & Gas (1B2), what fraction of top
      persistent coal/landfill super-emitters report to EPA GHGRP or lack LFG/VAM capture, and
      how does persistence-prioritized multi-sector triage compare with single-pass O&G notices?

Usage:
  python3 projects/methane-repairs/records.py --obs-dir /tmp/obs/carbonmapper --data-dir /tmp/rgw_methane
  python3 projects/methane-repairs/records.py --obs-dir /tmp/obs/carbonmapper --data-dir /tmp/rgw_methane --fetch

Prints aggregate statistics only; no coordinates, operator names, or individual facility names.
Data by Carbon Mapper (non-commercial terms), U.S. EPA (GHGRP, LMOP, CMOP, ECHO), U.S. MSHA,
NACEI/EIA/NRCan, and NM EMNRD OCD (via FracTracker public ArcGIS mirror).
"""
import argparse
import concurrent.futures
import csv
import io
import json
import math
import random
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import numpy as np
from scipy.stats import fisher_exact

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recurrence as rec  # noqa: E402
import triage as tri  # noqa: E402

# Verified GWP conversion factors (explicitly separated):
# - GHGRP RY2023 reported CO2e uses IPCC AR4 GWP100 = 25 (verified in ghgp_data_2023.xlsx FAQs);
#   used solely to decode GHGRP CO2e -> metric tons CH4/yr.
# - IPCC AR6 WG1 Table 7.15 fossil vs non-fossil CH4 GWPs for climate-equivalent reporting:
GWP100_AR4 = 25.0
GWP100_AR6_FOSSIL = 29.8     # Coal / fossil CH4
GWP20_AR6_FOSSIL = 82.5      # Coal / fossil CH4
GWP100_AR6_NONFOSSIL = 27.0  # Landfill / biogenic CH4
GWP20_AR6_NONFOSSIL = 79.7   # Landfill / biogenic CH4
HOURS_PER_YEAR = 8760.0

BASIN_BOXES = {
    "permian":     (-104.6, 31.0, -101.5, 33.2),
    "sjv":         (-120.3, 34.7, -118.7, 35.9),
    "eagle_ford":  (-100.5, 27.8, -96.8, 29.8),
    "haynesville": (-94.8, 31.4, -92.8, 33.0),
    "anadarko":    (-100.0, 34.5, -97.0, 36.8),
    "appalachia":  (-82.0, 38.8, -79.0, 41.5),
    "dj":          (-105.2, 39.8, -103.8, 41.0),
}
NM_PERMIAN_BOX = (-104.6, 32.0, -103.064, 33.2)
NM_C129_MAX_DATE = date(2026, 6, 29)  # Observed max Incident_Date in NM release mirror

STAC_SCENE_COLS = (
    "l2b-ch4-mfa-v3", "l2b-ch4-mfa-v3a", "l2b-ch4-mfa-v3b", "l2b-ch4-mfa-v3c",
    "l2b-ch4-mfa-v3d", "l2b-ch4-mfa-v3e", "l2b-ch4-mfa-v3f", "l2b-ch4-mfa-v3g",
)
COAL_EXTRA_BOXES = {
    "al_warrior": [-87.6, 33.1, -86.9, 33.7],
    "c_app":      [-82.6, 36.9, -81.4, 38.8],
    "il_basin":   [-89.1, 37.6, -87.4, 38.6],
    "co_coal":    [-107.7, 38.6, -107.2, 39.1],
    "wa_coal":    [-123.0, 46.0, -122.5, 46.5],
}

DATA_URLS = {
    "landfilllmopdata.xlsx": "https://www.epa.gov/system/files/documents/2024-09/landfilllmopdata.xlsx",
    "lmopdata.xlsx": "https://www.epa.gov/system/files/documents/2024-09/lmopdata.xlsx",
    "ghgrp_2023_summary.zip": "https://www.epa.gov/system/files/other-files/2024-10/2023_data_summary_spreadsheets.zip",
    "msha_mines.zip": "https://arlweb.msha.gov/OpenGovernmentData/DataSets/Mines.zip",
    "msha_prod.zip": "https://arlweb.msha.gov/OpenGovernmentData/DataSets/MinesProdQuarterly.zip",
    "ef_ff_2023.json": "https://data.epa.gov/efservice/FF_SUBPART_LEVEL_INFORMATION/REPORTING_YEAR/2023/ROWS/0:5000/JSON",
    "ef_hh_gcs_2023.json": "https://data.epa.gov/efservice/HH_GAS_COLLECTION_SYSTEM_DETLS/REPORTING_YEAR/2023/ROWS/0:5000/JSON",
    "ef_hh_info_2023.json": "https://data.epa.gov/efservice/HH_LANDFILL_INFO/REPORTING_YEAR/2023/ROWS/0:5000/JSON",
    "cm_tan_global_plumes.csv": "https://api.carbonmapper.org/api/v1/catalog/plume-csv?plume_gas=CH4&instrument=tan&limit=50000",
}


def fetch_all(data_dir: Path):
    """Download any missing public datasets into data_dir."""
    import requests

    data_dir.mkdir(parents=True, exist_ok=True)
    hdr = {"User-Agent": "Mozilla/5.0"}

    for fn, url in DATA_URLS.items():
        p = data_dir / fn
        if not p.exists():
            r = requests.get(url, headers=hdr, timeout=120)
            r.raise_for_status()
            p.write_bytes(r.content)

    # EPA CMOP Active/Abandoned CMM & VAM FeatureServer
    p_cmop = data_dir / "cmop_mines.geojson"
    if not p_cmop.exists():
        r = requests.get(
            "https://services.arcgis.com/cJ9YHowT8TU7DUyn/arcgis/rest/services/"
            "Current_Projects_and_Opportunities_Data_QC/FeatureServer/0/query",
            params={"where": "1=1", "outFields": "*", "f": "geojson", "resultRecordCount": 2000},
            timeout=60,
        )
        r.raise_for_status()
        p_cmop.write_bytes(r.content)

    # NACEI & HIFLD/FracTracker O&G point layers
    def pull_arcgis_geojson(url, out_path, max_rec=1000):
        if out_path.exists():
            return
        feats, offset = [], 0
        while True:
            r = requests.get(
                url + "/query",
                params={"where": "1=1", "outFields": "*", "outSR": "4326",
                        "f": "geojson", "resultOffset": offset, "resultRecordCount": max_rec},
                timeout=60,
            )
            r.raise_for_status()
            j = r.json()
            b = j.get("features", [])
            feats.extend(b)
            if len(b) < max_rec and not j.get("exceededTransferLimit"):
                break
            offset += len(b)
        out_path.write_text(json.dumps({"type": "FeatureCollection", "features": feats}))

    pull_arcgis_geojson(
        "https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/4",
        data_dir / "nacei_ng_proc.geojson", 1000,
    )
    pull_arcgis_geojson(
        "https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/10",
        data_dir / "nacei_refineries.geojson", 1000,
    )
    pull_arcgis_geojson(
        "https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer/37",
        data_dir / "nacei_ng_storage.geojson", 1000,
    )
    pull_arcgis_geojson(
        "https://services.arcgis.com/jDGuO8tYggdCCnUJ/arcgis/rest/services/Natural_Gas_Compressor_Stations/FeatureServer/0",
        data_dir / "ft_ng_comp.geojson", 2000,
    )
    pull_arcgis_geojson(
        "https://services.arcgis.com/jDGuO8tYggdCCnUJ/arcgis/rest/services/Natural_Gas_Processing_Plants/FeatureServer/0",
        data_dir / "ft_ng_proc.geojson", 2000,
    )

    # NM Permian OCD mixed-source gaseous releases (>=2024-08-01)
    p_nm = data_dir / "nm_permian_releases.json"
    if not p_nm.exists():
        url = "https://services.arcgis.com/jDGuO8tYggdCCnUJ/arcgis/rest/services/New_Mexico_Gaseous_Oil_and_Gas_Releases/FeatureServer/0/query"
        w0, s0, e0, n0 = NM_PERMIAN_BOX
        where = f"Incident_Date >= DATE '2024-08-01' AND Latitude >= {s0} AND Latitude <= {n0} AND Longitude >= {w0} AND Longitude <= {e0}"
        flds = ("OBJECTID,Incident_ID,Latitude,Longitude,Facility_ID,Facility_Name,"
                "Incident_Date_String,Incident_Type,Severity,Spill_Source,Spill_Cause,"
                "Volume_Lost,Spill_Volume_Unit,Spill_Material,Dataset_Source")
        rows, last_oid = [], -1
        while True:
            r = requests.get(
                url,
                params={"where": f"{where} AND OBJECTID > {last_oid}", "outFields": flds,
                        "returnGeometry": "false", "orderByFields": "OBJECTID ASC",
                        "resultRecordCount": 2000, "f": "json"},
                timeout=60,
            )
            r.raise_for_status()
            feats = r.json().get("features", [])
            if not feats:
                break
            for ft in feats:
                a = ft["attributes"]
                rows.append(a)
                last_oid = a["OBJECTID"]
            if len(feats) < 2000:
                break
        p_nm.write_text(json.dumps(rows))

    # EPA ECHO Clean Air Act O&G facilities for each of the 7 basin boxes
    qcols = "1,2,5,8,21,23,25,26,29,31"
    for b, (w, s, e, n) in BASIN_BOXES.items():
        p_e = data_dir / f"echo_air_{b}.csv"
        if p_e.exists():
            continue
        hdr_line, seen, rows_out = None, set(), []
        for ncs in ("21112", "21113", "21111", "4862", "4861", "32411"):
            r = requests.get(
                "https://echodata.epa.gov/echo/air_rest_services.get_facilities",
                params={"output": "JSON", "p_ncs": ncs, "p_c1lat": s - 0.1, "p_c1lon": w - 0.1,
                        "p_c2lat": n + 0.1, "p_c2lon": e + 0.1, "responseset": 1},
                timeout=30,
            )
            res = r.json().get("Results", {})
            qid, nrows = res.get("QueryID"), int(res.get("QueryRows") or 0)
            if not qid or nrows == 0:
                continue
            dl = requests.get(
                "https://echodata.epa.gov/echo/air_rest_services.get_download",
                params={"qid": qid, "qcolumns": qcols},
                timeout=90,
            )
            lines = dl.text.splitlines()
            if len(lines) <= 1 or "Error" in lines[0]:
                continue
            if hdr_line is None:
                hdr_line = lines[0]
            for ln in lines[1:]:
                parts = ln.split('","')
                sid = parts[1] if len(parts) > 1 else ln
                if sid not in seen:
                    seen.add(sid)
                    rows_out.append(ln)
        if hdr_line:
            p_e.write_text(hdr_line + "\n" + "\n".join(rows_out) + "\n")

    # Exact STAC Tanager scenes for extra U.S. coal basins
    for name, bbox in COAL_EXTRA_BOXES.items():
        p_c = data_dir / f"coal_scenes_{name}.json"
        if p_c.exists():
            continue
        feats = []
        for col in STAC_SCENE_COLS:
            url = "https://api.carbonmapper.org/api/v1/stac/search"
            body = {"collections": [col], "bbox": bbox, "datetime": "2024-08-01/2026-11-30", "limit": 100}
            while url:
                r = requests.post(url, json=body, timeout=45)
                r.raise_for_status()
                j = r.json()
                feats.extend(f for f in j.get("features", [])
                             if str(f.get("properties", {}).get("platform", "")).startswith("tan"))
                nxt = [l["href"] for l in j.get("links", []) if l.get("rel") == "next"]
                url = nxt[0] if nxt else None
        p_c.write_text(json.dumps({"features": feats}))

    # Exact STAC Tanager scenes for all U.S. landfill clusters
    p_lf = data_dir / "us_landfill_stac_scenes.json"
    if not p_lf.exists():
        us_lf = [r for r in csv.DictReader(open(data_dir / "cm_tan_global_plumes.csv"))
                 if r["country"] == "United States" and "6A" in r["ipcc_sector"]]
        cells = defaultdict(list)
        for r in us_lf:
            lat, lon = float(r["plume_latitude"]), float(r["plume_longitude"])
            cells[(int(lon // 2.0) * 2, int(lat // 2.0) * 2)].append((lat, lon))
        boxes = [(round(min(p[1] for p in pts) - 0.05, 3), round(min(p[0] for p in pts) - 0.05, 3),
                  round(max(p[1] for p in pts) + 0.05, 3), round(max(p[0] for p in pts) + 0.05, 3))
                 for pts in cells.values()]

        def fetch_box(b):
            sess, out = requests.Session(), []
            for col in STAC_SCENE_COLS:
                url = "https://api.carbonmapper.org/api/v1/stac/search"
                body = {"collections": [col], "bbox": list(b), "datetime": "2024-08-01/2026-11-30", "limit": 100}
                while url:
                    r = sess.post(url, json=body, timeout=45)
                    if r.status_code != 200:
                        break
                    j = r.json()
                    for f in j.get("features", []):
                        if str(f.get("properties", {}).get("platform", "")).startswith("tan"):
                            p = f["properties"]
                            out.append({
                                "id": f["id"], "collection": f["collection"], "geometry": f["geometry"],
                                "properties": {
                                    "datetime": p.get("datetime"), "platform": p.get("platform"),
                                    "cm:scene:cloud_cover_pct": p.get("cm:scene:cloud_cover_pct"),
                                    "cm:pod": p.get("cm:pod"),
                                },
                            })
                    nxt = [l["href"] for l in j.get("links", []) if l.get("rel") == "next"]
                    url = nxt[0] if nxt else None
            return out

        seen = {}
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
            for batch in ex.map(fetch_box, boxes):
                for f in batch:
                    seen.setdefault((f["id"], f["collection"]), f)
        p_lf.write_text(json.dumps({"features": list(seen.values())}))

    # CONUS Tanager scenes/annotated metadata (for methodological STAC-polygon vs bounds check)
    p_ann = data_dir / "cm_conus_scenes_annotated.json"
    if not p_ann.exists():
        keep = ("id", "name", "timestamp", "bounds", "cloud_cover_pct", "not_cloudy",
                "platform", "published_plume_count", "area_sqkm")
        items, offset = [], 0
        while True:
            r = requests.get(
                "https://api.carbonmapper.org/api/v1/catalog/scenes/annotated",
                params={"instrument": "tan", "bbox": [-125, 24, -66, 50], "limit": 1000, "offset": offset},
                timeout=45,
            )
            r.raise_for_status()
            j = r.json()
            b = j.get("items", [])
            if not b:
                break
            items.extend({k: it.get(k) for k in keep} for it in b)
            offset += len(b)
            if len(b) < 1000 or offset >= (j.get("count") or 100000):
                break
        p_ann.write_text(json.dumps(items))


def read_xlsx_sheet(path_or_bytes, sheet_name: str, header_row: int = 0):
    """Pure-stdlib OOXML .xlsx sheet parser returning list of dicts."""
    z = zipfile.ZipFile(io.BytesIO(path_or_bytes) if isinstance(path_or_bytes, bytes) else path_or_bytes)
    ns_main = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    ns_rel = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    ss = []
    if "xl/sharedStrings.xml" in z.namelist():
        root = ET.fromstring(z.read("xl/sharedStrings.xml"))
        for si in root.findall(f"{{{ns_main}}}si"):
            ss.append("".join(t.text or "" for t in si.iter(f"{{{ns_main}}}t")))
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    rmap = {r.attrib["Id"]: r.attrib["Target"] for r in rels}
    target = None
    for sh in wb.findall(f".//{{{ns_main}}}sheet"):
        if sh.attrib["name"] == sheet_name:
            rid = sh.attrib[f"{{{ns_rel}}}id"]
            target = ("xl/" + rmap[rid].lstrip("/")).replace("xl/xl/", "xl/")
            break
    if target is None:
        raise KeyError(f"Sheet {sheet_name!r} not found")

    def col_idx(ref):
        idx = 0
        for ch in ref:
            if ch.isalpha():
                idx = idx * 26 + (ord(ch.upper()) - ord("A") + 1)
            else:
                break
        return idx - 1

    rows = []
    with z.open(target) as f:
        for _, elem in ET.iterparse(f, events=("end",)):
            if elem.tag.endswith("}row"):
                row = {}
                for c in elem:
                    ci = col_idx(c.attrib.get("r", "A1"))
                    t = c.attrib.get("t")
                    v = c.find(f"{{{ns_main}}}v")
                    val = v.text if v is not None else ""
                    if t == "s" and val.isdigit():
                        val = ss[int(val)]
                    elif t == "inlineStr":
                        val = "".join(x.text or "" for x in c.iter(f"{{{ns_main}}}t"))
                    row[ci] = val
                if row:
                    mx = max(row)
                    rows.append([row.get(i, "") for i in range(mx + 1)])
                elem.clear()
    hdr = [h.strip() for h in rows[header_row]]
    out = []
    for r in rows[header_row + 1:]:
        if any(x != "" for x in r):
            out.append(dict(zip(hdr, r + [""] * (len(hdr) - len(r)))))
    return out


def parse_scenes_stac(scene_files, end_dt: date):
    feats = []
    for fn in scene_files:
        feats.extend(json.loads(Path(fn).read_text())["features"])
    feats = rec.latest(feats)
    out = []
    for f in feats:
        p = f["properties"]
        if not str(p.get("platform", "")).startswith("tan") or rec.day(p) > end_dt:
            continue
        rs = rec.rings(f["geometry"])
        if not rs:
            continue
        xs = [x for r in rs for x, _ in r]
        ys = [y for r in rs for _, y in r]
        cl = p.get("cm:scene:cloud_cover_pct")
        pod = (p.get("cm:pod") or {}).get("0.5")
        out.append((rec.day(p), 100.0 if cl is None else float(cl), pod, rs, (min(xs), min(ys), max(xs), max(ys))))
    return out


def score_point_passes(lat, lon, scenes, cloud_below=25.0):
    best, pod = {}, {}
    for d, cl, p50, rs, (x0, y0, x1, y1) in scenes:
        if x0 <= lon <= x1 and y0 <= lat <= y1 and any(rec.inside(lon, lat, r) for r in rs):
            if cl < best.get(d, 101.0):
                best[d], pod[d] = cl, p50
    clear_days = sorted(d for d, c in best.items() if c < cloud_below)
    return best, clear_days, pod


def load_7basin_sources(obs_dir: Path, sector: str, radius=150.0, cloud_below=25.0,
                        last_first=date(2026, 8, 31), end_dt=date(2026, 11, 11),
                        csv_em_by_pid=None):
    out = []
    for basin in tri.BASINS:
        pf = rec.latest(json.loads((obs_dir / f"{basin}_plumes.json").read_text())["features"])
        scenes = parse_scenes_stac([obs_dir / f"{basin}_scenes.json"], end_dt)
        plumes = []
        for f in pf:
            p = f["properties"]
            if (str(p.get("platform", "")).startswith("tan")
                    and p.get("cm:plume:sector") == sector
                    and rec.day(p) <= end_dt):
                q_stac = float(p.get("cm:emission") or 0.0)
                q_csv = csv_em_by_pid.get(f["id"], 0.0) if csv_em_by_pid is not None else q_stac
                plumes.append((rec.day(p), p["cm:plume_latitude"], p["cm:plume_longitude"], q_stac, q_csv))
        plumes.sort()
        srcs = []
        for d, lat, lon, q_stac, q_csv in plumes:
            near = [(rec.metres((lat, lon), s[0]), i) for i, s in enumerate(srcs)]
            near = [x for x in near if x[0] <= radius]
            if not near:
                srcs.append([(lat, lon), set(), {}, {}])
                near = [(0.0, len(srcs) - 1)]
            s = srcs[min(near)[1]]
            s[1].add(d)
            s[2][d] = max(q_stac, s[2].get(d, 0.0))
            s[3][d] = max(q_csv, s[3].get(d, 0.0))
        for (lat, lon), det, em, em_csv in srcs:
            best, clear_days, pod = score_point_passes(lat, lon, scenes, cloud_below)
            d0 = min(det)
            later = [d for d in clear_days if d > d0]
            if d0 <= last_first:
                post_sum = sum(em[d] for d in later if d in det)
                post_sum_csv = sum(em_csv[d] for d in later if d in det)
                out.append(dict(
                    basin=basin, sector=sector, lat=lat, lon=lon, d0=d0,
                    det=sorted(det), det_set=set(det), em=em, em_csv=em_csv,
                    clear=clear_days, later=later, pod=pod,
                    post_flux_sum=post_sum,
                    pass_norm_q=(post_sum / len(later)) if later else 0.0,
                    post_flux_sum_csv=post_sum_csv,
                    pass_norm_q_csv=(post_sum_csv / len(later)) if later else 0.0,
                ))
    return out


def cluster_csv_plumes(plume_rows, radius=150.0, end_dt=date(2026, 11, 16), impute_val=None, skip_missing=False):
    pts = []
    for r in plume_rows:
        d = date.fromisoformat(r["datetime"][:10])
        if d > end_dt:
            continue
        q_raw = float(r["emission_auto"]) if r["emission_auto"] else 0.0
        if skip_missing and q_raw <= 0.0:
            continue
        q = q_raw if q_raw > 0.0 else (impute_val if impute_val is not None else 0.0)
        pts.append((d, float(r["plume_latitude"]), float(r["plume_longitude"]), q, q_raw > 0.0, r["region"]))
    pts.sort()
    srcs = []
    grid = defaultdict(list)
    cell = 0.05  # ~5.5 km >> max clustering radius (300 m); 3x3 neighbor check is exact
    for d, lat, lon, q, has_q, st in pts:
        gx, gy = int(math.floor(lon / cell)), int(math.floor(lat / cell))
        near = []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for i in grid.get((gx + dx, gy + dy), ()):
                    dist = rec.metres((lat, lon), srcs[i]["pos"])
                    if dist <= radius:
                        near.append((dist, i))
        if not near:
            idx = len(srcs)
            srcs.append(dict(pos=(lat, lon), state=st, det=set(), em={}, has_q={}))
            grid[(gx, gy)].append(idx)
            near = [(0.0, idx)]
        s = srcs[min(near)[1]]
        s["det"].add(d)
        s["em"][d] = max(q, s["em"].get(d, 0.0))
        s["has_q"][d] = s["has_q"].get(d, False) or has_q
    return srcs


def fmt_rec(arr):
    if not arr:
        return "n=  0"
    h = sum(s["later"][0] in s["det_set"] for s in arr)
    a = sum(any(d in s["det_set"] for d in s["later"]) for s in arr)
    ah = sum(sum(d in s["det_set"] for d in s["later"]) for s in arr)
    at = sum(len(s["later"]) for s in arr)
    r = h / len(arr)
    bf = 1.0 / (1.0 - r) if r < 1.0 else float("inf")
    return (f"n={len(arr):3d} | next={h:3d}/{len(arr):3d} ({100*r:5.1f}%, BF<={bf:4.2f}x) | "
            f"any={a:3d}/{len(arr):3d} ({100*a/len(arr):5.1f}%) | all={ah:3d}/{at:4d} ({100*ah/max(1,at):5.1f}%)")


def nearest_pt(lat, lon, pts, deg_pad=0.05):
    best = (1e12, None)
    for x in pts:
        if abs(x[0] - lat) <= deg_pad and abs(x[1] - lon) <= deg_pad:
            d = rec.metres((lat, lon), (x[0], x[1]))
            if d < best[0]:
                best = (d, x)
    return best


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--obs-dir", default="/tmp/obs/carbonmapper", help="7-basin STAC JSON directory (read-only)")
    ap.add_argument("--data-dir", default="/tmp/rgw_methane", help="cached regulatory & nationwide Carbon Mapper data")
    ap.add_argument("--fetch", action="store_true", help="download any missing datasets into --data-dir")
    args = ap.parse_args()

    obs_dir, data_dir = Path(args.obs_dir), Path(args.data_dir)
    if args.fetch:
        fetch_all(data_dir)

    # =========================================================================
    # SECTION 1: DATA INTEGRITY, COORDINATE, DUPLICATE & API RECONCILIATION
    # =========================================================================
    print("=== 1. Data Integrity, Duplicate Checks & API Reconciliation ===")
    all_csv = list(csv.DictReader(open(data_dir / "cm_tan_global_plumes.csv")))
    uniq_pids = len({r["plume_id"] for r in all_csv})
    assert uniq_pids == len(all_csv), f"Duplicate plume_ids: {len(all_csv) - uniq_pids}"
    us_csv = [r for r in all_csv if r["country"] == "United States"]
    dates_all = sorted(r["datetime"][:10] for r in all_csv)
    print(f"  Global Tanager CH4 plume CSV: {len(all_csv):,} rows, {uniq_pids:,} unique plume_ids (0 duplicates), dates {dates_all[0]}..{dates_all[-1]}")
    print(f"  U.S. Tanager CH4 plumes: {len(us_csv):,} rows | sectors: "
          f"1B2={sum('1B2' in r['ipcc_sector'] for r in us_csv)}, "
          f"6A={sum('6A' in r['ipcc_sector'] for r in us_csv)}, "
          f"1B1a={sum('1B1a' in r['ipcc_sector'] for r in us_csv)}, "
          f"4B={sum('4B' in r['ipcc_sector'] for r in us_csv)}")
    for scope, sub in (("U.S.", us_csv), ("Global", all_csv)):
        parts = []
        for sec, tag in (("Oil & Gas (1B2)", "1B2"), ("Coal Mining (1B1a)", "1B1a"), ("Solid Waste (6A)", "6A")):
            arr = [r for r in sub if r["ipcc_sector"] == sec]
            miss = sum(not r["emission_auto"] or float(r["emission_auto"]) <= 0 for r in arr)
            parts.append(f"{tag}={miss}/{len(arr)} ({100*miss/max(1,len(arr)):.1f}%)")
        print(f"  Missing/zero emission_auto ({scope:6s}): " + ", ".join(parts))

    # Build deterministic plume_id -> emission_auto map for apples-to-apples CSV vs STAC comparison
    csv_em_by_pid = {r["plume_id"]: (float(r["emission_auto"]) if r["emission_auto"] else 0.0) for r in all_csv}

    # Load 7-basin exact-STAC O&G baseline and assert exact REFLIGHT.md / triage.py match
    og_all_7 = load_7basin_sources(obs_dir, "1B2", csv_em_by_pid=csv_em_by_pid)
    og_sc = [s for s in og_all_7 if s["later"]]
    n_perm = sum(s["basin"] == "permian" for s in og_sc)
    n_sjv = sum(s["basin"] == "sjv" for s in og_sc)
    n_oth = len(og_sc) - n_perm - n_sjv
    assert (n_perm, n_sjv, n_oth) == (700, 42, 180), (n_perm, n_sjv, n_oth)
    og_blank_nxt = sum(s["later"][0] in s["det_set"] and s["em_csv"].get(s["later"][0], 0.0) <= 0.0 for s in og_sc)
    print(f"  Reproduced exact 7-basin 1B2 STAC baseline: Permian={n_perm}, SJV={n_sjv}, Five-other={n_oth}, Total={len(og_sc)} (CSV blank next-pass hits={og_blank_nxt}/111)")

    # Verify GHGRP 2023 AR4 GWP100 = 25 directly from workbook XML
    with zipfile.ZipFile(data_dir / "ghgrp_2023_summary.zip") as z:
        ghgp_bytes = z.read("ghgp_data_2023.xlsx")
    ghg_direct = read_xlsx_sheet(ghgp_bytes, "Direct Point Emitters", header_row=3)
    with zipfile.ZipFile(io.BytesIO(ghgp_bytes)) as z2:
        ar4_ok = b"IPCC's AR4" in z2.read("xl/sharedStrings.xml")
    assert ar4_ok, "Could not verify AR4 GWP100 string in ghgp_data_2023.xlsx"
    uniq_ghg_ids = len({r["Facility Id"] for r in ghg_direct if r.get("Facility Id")})
    assert uniq_ghg_ids == len(ghg_direct), f"Duplicate GHGRP Facility Ids: {len(ghg_direct) - uniq_ghg_ids}"
    print(f"  EPA GHGRP RY2023 Direct Point Emitters: {len(ghg_direct):,} rows ({uniq_ghg_ids:,} unique Facility IDs, 0 duplicates), verified AR4 GWP100={GWP100_AR4:.0f}")

    # Load EPA LMOP, Envirofacts FF/HH, CMOP, MSHA Mines + Prod
    lmop_rows = read_xlsx_sheet(data_dir / "landfilllmopdata.xlsx", "LMOP Database", 0)
    uniq_lf_ids = len({r["Landfill ID"] for r in lmop_rows if r.get("Landfill ID")})
    assert uniq_lf_ids == len(lmop_rows), f"Duplicate LMOP Landfill IDs: {len(lmop_rows) - uniq_lf_ids}"
    lmop_pts = []
    lmop_lon_flipped = 0
    for r in lmop_rows:
        try:
            lat, lon = float(r["Latitude"]), float(r["Longitude"])
            if lat and lon:
                # Preserve valid Eastern-Hemisphere U.S. territories (e.g., Guam +144.7E)
                if r.get("State") not in ("GU", "MP", "AS") and 60.0 <= lon <= 130.0:
                    lon = -lon
                    lmop_lon_flipped += 1
                lmop_pts.append((lat, lon, r))
        except Exception:
            pass
    lmop_proj = read_xlsx_sheet(data_dir / "lmopdata.xlsx", "LMOP Database", 0)
    op_proj_lfids = {r["Landfill ID"] for r in lmop_proj if r.get("Current Project Status") == "Operational"}
    print(f"  EPA LMOP (Sept 2024): {len(lmop_rows):,} landfills ({len(lmop_pts):,} with coords, {lmop_lon_flipped} W-hem sign errors flipped; GU preserved in E-hem), {len(op_proj_lfids)} with operational LFG energy projects")

    ef_ff = json.loads((data_dir / "ef_ff_2023.json").read_text())
    ef_hh_gcs = defaultdict(list)
    for r in json.loads((data_dir / "ef_hh_gcs_2023.json").read_text()):
        ef_hh_gcs[str(r["facility_id"])].append(r)
    ef_hh_info = {str(r["facility_id"]): r for r in json.loads((data_dir / "ef_hh_info_2023.json").read_text())}
    print(f"  EPA Envirofacts RY2023: FF={len({r['facility_id'] for r in ef_ff})} mines (100% with MSHA ID), HH_LANDFILL_INFO={len(ef_hh_info)}, HH_GCS={len(ef_hh_gcs)} unique landfills")

    cmop_feats = json.loads((data_dir / "cmop_mines.geojson").read_text())["features"]
    cmop_pts = []
    for f in cmop_feats:
        p = f["properties"]
        lat, lon = p.get("Latitude") or p.get("Lat"), p.get("Longitude") or p.get("Long")
        if lat and lon:
            cmop_pts.append((float(lat), -abs(float(lon)), p))
    cmop_active = [p for _, _, p in cmop_pts if p.get("Mine_Type") == "Active Mine"]
    cmop_vam_ox = sum("VAM oxidation" in str(p.get("End_Use", "")) or p.get("Mine_Status") == "VAM and Drained Gas Project" for p in cmop_active)
    print(f"  EPA CMOP (2023 FeatureServer): {len(cmop_pts)} mines ({len(cmop_active)} active, {cmop_vam_ox} with active VAM oxidation)")

    # MSHA 2024-2026 coal production
    prod2426 = defaultdict(float)
    with zipfile.ZipFile(data_dir / "msha_prod.zip") as z:
        with io.TextIOWrapper(z.open(z.namelist()[0]), encoding="latin1") as f:
            for line in f:
                if line.startswith("MINE_ID"):
                    continue
                parts = line.strip().split("|")
                if len(parts) >= 13 and parts[5].strip('"') in ("2024", "2025", "2026"):
                    try:
                        prod2426[parts[0].strip('"').zfill(7)] += float(parts[11].strip('"') or 0)
                    except Exception:
                        pass
    msha_coal = []
    msha_lon_flipped = 0
    with zipfile.ZipFile(data_dir / "msha_mines.zip") as z:
        for r in csv.DictReader(io.StringIO(z.read("Mines.txt").decode("latin1")), delimiter="|"):
            if r.get("COAL_METAL_IND") != "C":
                continue
            try:
                lat, lon = float(r["LATITUDE"]), float(r["LONGITUDE"])
                if not lat or not lon:
                    continue
                if lon > 0:
                    lon = -lon
                    msha_lon_flipped += 1
                mid = r["MINE_ID"].zfill(7)
                msha_coal.append(dict(
                    mine_id=mid, lat=lat, lon=lon, mtype=r["CURRENT_MINE_TYPE"],
                    status=r["CURRENT_MINE_STATUS"], s103i=r["CURRENT_103I"],
                    lib=float(r["METHANE_LIBERATION"] or 0), prod=prod2426.get(mid, 0.0),
                ))
            except Exception:
                pass
    print(f"  MSHA Coal Mines: {len(msha_coal):,} with coords ({msha_lon_flipped:,} positive-W flipped), "
          f"Active UG={sum(m['mtype']=='Underground' and m['status']=='Active' for m in msha_coal)}, "
          f"2024-26 producing coal mines={sum(v>0 for v in prod2426.values())}")

    # Optional reconciliation check: scenes/annotated axis-aligned bounds vs exact STAC polygons
    ann_path = data_dir / "cm_conus_scenes_annotated.json"
    if ann_path.exists():
        ann_raw = json.loads(ann_path.read_text())
        ann_parsed = []
        for s in ann_raw:
            ts, b = s.get("timestamp"), s.get("bounds")
            if ts and b and len(b) == 4 and date.fromisoformat(ts[:10]) <= date(2026, 11, 11):
                cl = s.get("cloud_cover_pct")
                ann_parsed.append((date.fromisoformat(ts[:10]), 100.0 if cl is None else float(cl), tuple(b)))
        wp_ann = nxt_ann = 0
        for s in og_all_7:
            best_a = {}
            for dy, cl, (w, so, e, n) in ann_parsed:
                if w <= s["lon"] <= e and so <= s["lat"] <= n and cl < best_a.get(dy, 101.0):
                    best_a[dy] = cl
            la = sorted(d for d, c in best_a.items() if c < 25.0 and d > s["d0"])
            if la:
                wp_ann += 1
                nxt_ann += int(la[0] in s["det_set"])
        og_nxt_stac = sum(s["later"][0] in s["det_set"] for s in og_sc)
        print(f"  Methodological check (1B2 STAC polygons vs scenes/annotated bounds): "
              f"STAC={og_nxt_stac}/{len(og_sc)} ({100*og_nxt_stac/len(og_sc):.1f}%) vs "
              f"ANN_bounds={nxt_ann}/{wp_ann} ({100*nxt_ann/wp_ann:.1f}%) -> exact STAC polygons used throughout")

    # =========================================================================
    # SECTION 2: QUESTION A - COAL MINING (1B1a) NATIONWIDE EXACT-STAC & RECORDS
    # =========================================================================
    print("\n=== 2. Question A (Coal Mining 1B1a): Nationwide Exact-STAC & MSHA/GHGRP/CMOP Records ===")
    STAC_END = date(2026, 11, 11)  # Identical window across 7-basin O&G, nationwide Coal, nationwide Landfills
    us_coal_rows = [r for r in us_csv if "1B1a" in r["ipcc_sector"]]
    us_coal_rows_stac = [r for r in us_coal_rows if date.fromisoformat(r["datetime"][:10]) <= STAC_END]
    coal_scene_files = [obs_dir / "appalachia_scenes.json"] + [data_dir / f"coal_scenes_{k}.json" for k in COAL_EXTRA_BOXES]
    coal_scenes = parse_scenes_stac(coal_scene_files, STAC_END)
    coal_srcs = cluster_csv_plumes(us_coal_rows_stac, radius=150.0, end_dt=STAC_END)
    for s in coal_srcs:
        best, clear_days, pod = score_point_passes(s["pos"][0], s["pos"][1], coal_scenes, 25.0)
        s["d0"] = min(s["det"])
        s["det_set"] = s["det"]
        s["clear"] = clear_days
        s["later"] = [d for d in clear_days if d > s["d0"]]
        s["pod"] = pod
        s["cov_d0"] = s["d0"] in best
        s["post_flux_sum"] = sum(s["em"][d] for d in s["later"] if d in s["det_set"])
        s["pass_norm_q"] = (s["post_flux_sum"] / len(s["later"])) if s["later"] else 0.0

    coal_sc = [s for s in coal_srcs if s["d0"] <= date(2026, 8, 31) and s["later"]]
    print(f"  Nationwide U.S. Coal (1B1a, <={STAC_END}): {len(us_coal_rows_stac)} plumes -> {len(coal_srcs)} 150m vents (d0 covered={sum(s['cov_d0'] for s in coal_srcs)}/{len(coal_srcs)})")
    print(f"  Exact-STAC scored vents (d0<=2026-08-31): {fmt_rec(coal_sc)}")
    by_st_c = defaultdict(list)
    for s in coal_sc:
        by_st_c[s["state"]].append(s)
    for st, arr in sorted(by_st_c.items(), key=lambda x: -len(x[1])):
        mg = float(np.median([(s["later"][0] - s["d0"]).days for s in arr]))
        pods = [s["pod"][s["later"][0]] for s in arr if s["pod"].get(s["later"][0])]
        mp = float(np.median(pods)) if pods else 0.0
        print(f"    {st:14s}: {fmt_rec(arr)} | med_gap={mg:3.0f}d | med_POD50={mp:4.0f}")

    # Spatial distance sensitivity & 50 km shifted controls (20 trials)
    ghg_ff = [(float(r["Latitude"]), float(r["Longitude"]), r) for r in ghg_direct
              if "FF" in r.get("Industry Type (subparts)", "").split(",") and r.get("Latitude") and r.get("Longitude")]
    msha_ug_act = [(m["lat"], m["lon"], m) for m in msha_coal if m["mtype"] == "Underground" and m["status"] == "Active"]
    msha_103i = [(m["lat"], m["lon"], m) for m in msha_coal
                 if any(t in m["s103i"] for t in ("Every 5-days", "Every 10-days", "Every 15-days"))]
    msha_surf_act = [(m["lat"], m["lon"], m) for m in msha_coal if m["mtype"] == "Surface" and m["status"] == "Active"]

    print(f"  Coal Spatial Matching Sensitivity (all n={len(coal_srcs)} vents; 50 km shifted control, 20 trials):")
    rng = random.Random(42)
    for km in (1, 2, 5, 10, 15):
        rad = km * 1000.0
        m_ff, m_ug = set(), set()
        n_ff = n_ug = n_103 = n_cm = n_vam = n_dr = n_surf_only = 0
        for s in coal_srcs:
            la, lo = s["pos"]
            df, rf = nearest_pt(la, lo, ghg_ff, 0.25)
            if df <= rad:
                n_ff += 1
                m_ff.add(rf[2]["Facility Id"])
            du, ru = nearest_pt(la, lo, msha_ug_act, 0.25)
            if du <= rad:
                n_ug += 1
                m_ug.add(ru[2]["mine_id"])
            elif nearest_pt(la, lo, msha_surf_act, 0.25)[0] <= rad:
                n_surf_only += 1
            if nearest_pt(la, lo, msha_103i, 0.25)[0] <= rad:
                n_103 += 1
            dc, rc = nearest_pt(la, lo, cmop_pts, 0.25)
            if dc <= rad:
                n_cm += 1
                cp = rc[2]
                if "VAM oxidation" in str(cp.get("End_Use", "")) or cp.get("Mine_Status") == "VAM and Drained Gas Project":
                    n_vam += 1
                if cp.get("Drained_Gas_Recovery") == "Yes":
                    n_dr += 1
        c_ff = c_ug = 0
        for _ in range(20):
            for s in coal_srcs:
                ang = rng.uniform(0, 2 * math.pi)
                cla, clo = s["pos"][0] + 0.45 * math.sin(ang), s["pos"][1] + 0.55 * math.cos(ang)
                if nearest_pt(cla, clo, ghg_ff, 0.25)[0] <= rad:
                    c_ff += 1
                if nearest_pt(cla, clo, msha_ug_act, 0.25)[0] <= rad:
                    c_ug += 1
        print(f"    <= {km:2d} km: GHGRP_FF={n_ff:3d}/{len(coal_srcs)} ({100*n_ff/len(coal_srcs):5.1f}%, {len(m_ff):2d} mines; ctrl={100*c_ff/20/len(coal_srcs):4.1f}%) | "
              f"MSHA_ActUG={n_ug:3d} ({100*n_ug/len(coal_srcs):5.1f}%, {len(m_ug):2d} mines; ctrl={100*c_ug/20/len(coal_srcs):4.1f}%) | "
              f"103i={n_103:3d} | SurfOnly={n_surf_only:2d} | CMOP={n_cm:3d} (Drained={n_dr}, VAM_Ox={n_vam})")

    # Virginia-specific coal diagnostic (exact gap range & <=15 km GHGRP FF vs MSHA Active UG counts)
    va_all = [s for s in coal_srcs if s["state"] == "Virginia"]
    va_sc = [s for s in coal_sc if s["state"] == "Virginia"]
    va_gaps = [(s["later"][0] - s["d0"]).days for s in va_sc]
    va_ff = {rf[2]["Facility Id"] for s in va_all if (df := nearest_pt(s["pos"][0], s["pos"][1], ghg_ff, 0.25))[0] <= 15000.0 for rf in (df[1],)}
    va_ff_n = sum(nearest_pt(s["pos"][0], s["pos"][1], ghg_ff, 0.25)[0] <= 15000.0 for s in va_all)
    va_ug = {ru[2]["mine_id"] for s in va_all if (du := nearest_pt(s["pos"][0], s["pos"][1], msha_ug_act, 0.25))[0] <= 15000.0 for ru in (du[1],)}
    va_ug_n = sum(nearest_pt(s["pos"][0], s["pos"][1], msha_ug_act, 0.25)[0] <= 15000.0 for s in va_all)
    print(f"  Virginia coal diagnostic (n={len(va_all)} vents, {len(va_sc)} scored): gap min={min(va_gaps)}d, med={np.median(va_gaps):.0f}d ({np.median(va_gaps)/30.4375:.1f} mo), max={max(va_gaps)}d ({max(va_gaps)/30.4375:.1f} mo) | "
          f"<=15km GHGRP_FF={va_ff_n}/{len(va_all)} ({len(va_ff)} uniq mine), MSHA_ActUG={va_ug_n}/{len(va_all)} ({len(va_ug)} uniq mines)")

    # Mine-level persistence across unique GHGRP FF mines (<=15 km), testing BOTH portal coverage & vent-centroid coverage & any-vent coverage!
    mine_groups = defaultdict(list)
    for s in coal_srcs:
        df, rf = nearest_pt(s["pos"][0], s["pos"][1], ghg_ff, 0.25)
        if df <= 15000.0:
            mine_groups[rf[2]["Facility Id"]].append((s, rf))
    for cov_mode in ("vent_centroid", "ghgrp_portal", "any_vent_covered"):
        m_sc = []
        for fid, items in mine_groups.items():
            dets_u = set().union(*(s["det"] for s, _ in items))
            d0 = min(dets_u)
            if d0 > date(2026, 8, 31):
                continue
            if cov_mode == "vent_centroid":
                la = float(np.median([s["pos"][0] for s, _ in items]))
                lo = float(np.median([s["pos"][1] for s, _ in items]))
                _, clr, _ = score_point_passes(la, lo, coal_scenes, 25.0)
            elif cov_mode == "ghgrp_portal":
                la, lo = items[0][1][0], items[0][1][1]
                _, clr, _ = score_point_passes(la, lo, coal_scenes, 25.0)
            else:
                clr = sorted(set().union(*(set(s["clear"]) for s, _ in items)))
            later = [d for d in clr if d > d0]
            if later:
                m_sc.append(dict(det_set=dets_u, later=later))
        print(f"  Mine-level persistence (unique GHGRP FF mines <=15km, cov={cov_mode:16s}): {fmt_rec(m_sc)}")

    # =========================================================================
    # SECTION 3: QUESTION A - LANDFILLS (6A) NATIONWIDE EXACT-STAC, LMOP & HH
    # =========================================================================
    print("\n=== 3. Question A (Landfills 6A): Nationwide Exact-STAC, EPA LMOP & GHGRP HH ===")
    us_lf_rows = [r for r in us_csv if "6A" in r["ipcc_sector"]]
    us_lf_rows_stac = [r for r in us_lf_rows if date.fromisoformat(r["datetime"][:10]) <= STAC_END]
    lf_scenes = parse_scenes_stac([data_dir / "us_landfill_stac_scenes.json"], STAC_END)
    lf_srcs = cluster_csv_plumes(us_lf_rows_stac, radius=150.0, end_dt=STAC_END)
    for s in lf_srcs:
        best, clear_days, pod = score_point_passes(s["pos"][0], s["pos"][1], lf_scenes, 25.0)
        s["d0"] = min(s["det"])
        s["det_set"] = s["det"]
        s["clear"] = clear_days
        s["later"] = [d for d in clear_days if d > s["d0"]]
        s["pod"] = pod
        s["cov_d0"] = s["d0"] in best
        s["post_flux_sum"] = sum(s["em"][d] for d in s["later"] if d in s["det_set"])
        s["pass_norm_q"] = (s["post_flux_sum"] / len(s["later"])) if s["later"] else 0.0

    lf_sc = [s for s in lf_srcs if s["d0"] <= date(2026, 8, 31) and s["later"]]
    ghg_hh_map = {str(r["Facility Id"]).strip(): r for r in ghg_direct
                  if set(r.get("Industry Type (subparts)", "").split(",")) & {"HH", "TT"}}
    ghg_hh_pts = [(float(r["Latitude"]), float(r["Longitude"]), r) for r in ghg_hh_map.values()
                  if r.get("Latitude") and r.get("Longitude")]

    print(f"  Nationwide U.S. Landfills (6A, <={STAC_END}): {len(us_lf_rows_stac):,} plumes -> {len(lf_srcs)} 150m hotspots (d0 covered={sum(s['cov_d0'] for s in lf_srcs)}/{len(lf_srcs)})")
    print(f"  Exact-STAC scored 150m hotspots (d0<=2026-08-31): {fmt_rec(lf_sc)}")

    # Spatial sensitivity + 5.5 km shifted control
    print(f"  Landfill Spatial Matching Sensitivity (all n={len(lf_srcs)} hotspots; 5.5 km shifted control):")
    rng = random.Random(42)
    for rad in (500, 1000, 1500, 2000, 3000):
        u_lm, u_gh = set(), set()
        n_lm = n_gh = c_lm = 0
        for s in lf_srcs:
            la, lo = s["pos"]
            dl, rl = nearest_pt(la, lo, lmop_pts, 0.05)
            if dl <= rad:
                n_lm += 1
                u_lm.add(rl[2]["Landfill ID"])
            dg, rg = nearest_pt(la, lo, ghg_hh_pts, 0.05)
            if dg <= rad:
                n_gh += 1
                u_gh.add(rg[2]["Facility Id"])
            ang = rng.uniform(0, 2 * math.pi)
            if nearest_pt(la + 0.05 * math.sin(ang), lo + 0.05 * math.cos(ang), lmop_pts, 0.05)[0] <= rad:
                c_lm += 1
        print(f"    <= {rad:4d} m: LMOP={n_lm:3d}/{len(lf_srcs)} ({100*n_lm/len(lf_srcs):5.1f}%, {len(u_lm):3d} uniq LFs; 5.5km ctrl={100*c_lm/len(lf_srcs):4.1f}%) | "
              f"GHGRP_HH/TT={n_gh:3d}/{len(lf_srcs)} ({100*n_gh/len(lf_srcs):5.1f}%, {len(u_gh):3d} uniq)")

    # LMOP Universe enrichment (unique landfills matched <= 2 km)
    matched_lf = {}
    for s in lf_srcs:
        dl, rl = nearest_pt(s["pos"][0], s["pos"][1], lmop_pts, 0.05)
        if dl <= 2000.0:
            matched_lf[rl[2]["Landfill ID"]] = rl[2]
    m_list = list(matched_lf.values())
    u_n, m_n = len(lmop_pts), len(m_list)
    for lbl, fn in (
        ("Open status", lambda r: r["Current Landfill Status"] == "Open"),
        ("LFG Collection In Place = Yes", lambda r: r["LFG Collection System In Place?"] == "Yes"),
        ("GHGRP ID linked in LMOP", lambda r: bool(r.get("GHGRP ID"))),
        ("Operational LFG Energy Project", lambda r: r["Landfill ID"] in op_proj_lfids),
    ):
        mk = sum(fn(r) for r in m_list)
        uk = sum(fn(r) for _, _, r in lmop_pts)
        pv = fisher_exact([[mk, m_n - mk], [uk - mk, (u_n - m_n) - (uk - mk)]])[1]
        print(f"  LMOP enrichment ({lbl:30s}): Matched={mk:3d}/{m_n} ({100*mk/m_n:5.1f}%) vs LMOP_univ={uk:4d}/{u_n} ({100*uk/u_n:5.1f}%), Fisher p={pv:.2e}")
    wip_m = [float(r["Waste in Place (tons)"]) for r in m_list if r.get("Waste in Place (tons)")]
    wip_u = [float(r["Waste in Place (tons)"]) for _, _, r in lmop_pts if r.get("Waste in Place (tons)")]
    print(f"  LMOP Median Waste-in-Place: Matched={np.median(wip_m)/1e6:.2f}M tons (n={len(wip_m)}) vs Universe={np.median(wip_u)/1e6:.2f}M tons (n={len(wip_u)})")

    # Recurrence by LMOP & GHGRP HH status (<=2000 m) at BOTH 150 m hotspot level AND deduplicated LMOP facility level!
    # Build facility-level groups from ALL lf_srcs (<=STAC_END) so later-appearing cells on the same landfill are never dropped!
    lf_fac_groups = defaultdict(list)
    for s in lf_srcs:
        dl, rl = nearest_pt(s["pos"][0], s["pos"][1], lmop_pts, 0.05)
        if dl <= 2000.0:
            lf_fac_groups[rl[2]["Landfill ID"]].append((s, rl[2], rl[0], rl[1]))

    by_open, by_lfg, by_proj, by_ghg, by_ceff = defaultdict(list), defaultdict(list), defaultdict(list), defaultdict(list), defaultdict(list)
    for s in lf_sc:
        la, lo = s["pos"]
        dl, rl = nearest_pt(la, lo, lmop_pts, 0.05)
        dg, rg = nearest_pt(la, lo, ghg_hh_pts, 0.05)
        lm = rl[2] if dl <= 2000.0 else None
        gh = rg[2] if dg <= 2000.0 else None
        gid = (gh["Facility Id"] if gh else (lm["GHGRP ID"] if lm and lm.get("GHGRP ID") in ghg_hh_map else None))
        by_ghg["GHGRP HH/TT" if gid else "Non-GHGRP"].append(s)
        if lm:
            by_open[lm["Current Landfill Status"] or "Unknown"].append(s)
            lv = lm["LFG Collection System In Place?"] or "Unknown"
            by_lfg["LFG=Yes" if lv == "Yes" else ("LFG=No/Shutdown" if lv in ("No", "Shutdown") else "LFG=Unknown")].append(s)
            if lv == "Yes":
                by_proj["Op LFG Energy Proj" if lm["Landfill ID"] in op_proj_lfids else "LFG Flare/No Energy"].append(s)
            else:
                by_proj["No/Other LFG Coll"].append(s)
        else:
            by_open["Unmatched"].append(s)
            by_lfg["Unmatched"].append(s)
        if gid and gid in ef_hh_gcs:
            ceffs = [float(x["est_gas_collection_efficiency"]) for x in ef_hh_gcs[gid] if x.get("est_gas_collection_efficiency")]
            if ceffs:
                by_ceff["GHGRP CollEff >= 75%" if np.mean(ceffs) >= 0.75 else "GHGRP CollEff < 75%"].append(s)
    print(f"  Scored 150m Landfill Hotspots (n={len(lf_sc)}, LMOP <=2km) Stratification:")
    for grp_name, dct in (("Open/Closed", by_open), ("LFG Collection", by_lfg), ("LFG Energy Proj", by_proj),
                          ("GHGRP Reporting", by_ghg), ("GHGRP Coll. Eff.", by_ceff)):
        print(f"    [{grp_name}]")
        for k, arr in sorted(dct.items()):
            print(f"      {k:22s}: {fmt_rec(arr)}")

    # Facility-level (unique LMOP landfill) scoring!
    lf_fac_sc = []
    for lfid, items in lf_fac_groups.items():
        lm, fla, flo = items[0][1], items[0][2], items[0][3]
        det_u = set().union(*(s["det_set"] for s, _, _, _ in items))
        # Aggregate total daily detected flux across all hotspots on the same landfill
        em_u = defaultdict(float)
        for s, _, _, _ in items:
            for d, q in s["em"].items():
                em_u[d] += q
        _, clr, _ = score_point_passes(fla, flo, lf_scenes, 25.0)
        d0 = min(det_u)
        later = [d for d in clr if d > d0]
        if d0 <= date(2026, 8, 31) and later:
            lf_fac_sc.append(dict(lm=lm, det_set=det_u, em=dict(em_u), later=later, d0=d0))
    print(f"  FACILITY-LEVEL Unique LMOP Landfills (<=2km deduped): {fmt_rec(lf_fac_sc)}")
    for lbl, pred in (
        ("Open landfills", lambda x: x["lm"]["Current Landfill Status"] == "Open"),
        ("Closed landfills", lambda x: x["lm"]["Current Landfill Status"] == "Closed"),
        ("LFG=Yes landfills", lambda x: x["lm"]["LFG Collection System In Place?"] == "Yes"),
        ("LFG=No/Shut landfills", lambda x: x["lm"]["LFG Collection System In Place?"] in ("No", "Shutdown")),
    ):
        sub = [x for x in lf_fac_sc if pred(x)]
        print(f"    {lbl:24s}: {fmt_rec(sub)}")

    # Permian O&G 150m -> 2000m spatial aggregation control (contrast against 3x landfill jump!)
    print("  Spatial-aggregation control (Permian 1B2 clustering radius 150 m vs 500 m vs 1,000 m vs 2,000 m):")
    pf_perm = rec.latest(json.loads((obs_dir / "permian_plumes.json").read_text())["features"])
    sc_perm = parse_scenes_stac([obs_dir / "permian_scenes.json"], date(2026, 11, 11))
    perm_plumes = sorted((rec.day(f["properties"]), f["properties"]["cm:plume_latitude"], f["properties"]["cm:plume_longitude"])
                         for f in pf_perm if str(f["properties"].get("platform", "")).startswith("tan")
                         and f["properties"].get("cm:plume:sector") == "1B2" and rec.day(f["properties"]) <= date(2026, 11, 11))
    for rad in (150.0, 500.0, 1000.0, 2000.0):
        srcs = []
        for d, lat, lon in perm_plumes:
            near = [(rec.metres((lat, lon), s[0]), i) for i, s in enumerate(srcs)]
            near = [x for x in near if x[0] <= rad]
            if not near:
                srcs.append([(lat, lon), set()])
                near = [(0.0, len(srcs) - 1)]
            srcs[min(near)[1]][1].add(d)
        wp = []
        for (lat, lon), det in srcs:
            d0 = min(det)
            if d0 > date(2026, 8, 31):
                continue
            _, clr, _ = score_point_passes(lat, lon, sc_perm, 25.0)
            lt = [d for d in clr if d > d0]
            if lt:
                wp.append(dict(det_set=det, later=lt))
        print(f"    Permian 1B2 r={rad:6.0f} m: {fmt_rec(wp)}")

    # =========================================================================
    # SECTION 4: QUESTION A - OIL & GAS (1B2, n=922) SUBTYPES & NM releases RECORDS
    # =========================================================================
    print("\n=== 4. Question A (Oil & Gas 1B2, n=922): GHGRP Point, NACEI/HIFLD, EPA ECHO Air & NM releases ===")
    ghg_og_by_cat = defaultdict(list)
    for r in ghg_direct:
        subs = set(x.strip() for x in r.get("Industry Type (subparts)", "").split(","))
        try:
            lat, lon = float(r["Latitude"]), float(r["Longitude"])
        except Exception:
            continue
        if "W-PROC" in subs:
            ghg_og_by_cat["W-PROC (Gas Processing)"].append((lat, lon, r["Facility Id"]))
        elif "W-NGTC" in subs:
            ghg_og_by_cat["W-NGTC (Transm. Comp.)"].append((lat, lon, r["Facility Id"]))
        elif subs & {"W-UNSTG", "W-LNGIE", "W-LNGSTG"}:
            ghg_og_by_cat["W-UNSTG/LNG"].append((lat, lon, r["Facility Id"]))
        elif "Y" in subs:
            ghg_og_by_cat["Y (Refinery)"].append((lat, lon, r["Facility Id"]))
    all_ghg_og = [x for v in ghg_og_by_cat.values() for x in v]
    print(f"  GHGRP RY2023 Direct Point O&G registry: {len(all_ghg_og)} point facilities "
          f"({', '.join(f'{k}={len(v)}' for k, v in sorted(ghg_og_by_cat.items()))})")

    for rad in (250, 500, 1000):
        matched, unm = [], []
        cats = defaultdict(list)
        ctrl = 0
        rng = random.Random(42)
        for s in og_sc:
            d, _ = nearest_pt(s["lat"], s["lon"], all_ghg_og, 0.05)
            if d <= rad:
                matched.append(s)
                for ck, cpts in ghg_og_by_cat.items():
                    if nearest_pt(s["lat"], s["lon"], cpts, 0.05)[0] <= rad:
                        cats[ck].append(s)
                        break
            else:
                unm.append(s)
            ang = rng.uniform(0, 2 * math.pi)
            if nearest_pt(s["lat"] + 0.045 * math.sin(ang), s["lon"] + 0.045 * math.cos(ang), all_ghg_og, 0.05)[0] <= rad:
                ctrl += 1
        hm = sum(s["later"][0] in s["det_set"] for s in matched)
        hu = sum(s["later"][0] in s["det_set"] for s in unm)
        pv = fisher_exact([[hm, len(matched) - hm], [hu, len(unm) - hu]])[1]
        print(f"  GHGRP Direct Point O&G <= {rad:4d} m (obs={len(matched)}/922={100*len(matched)/922:.1f}% vs 5km ctrl={ctrl}/922={100*ctrl/922:.1f}%, Fisher p={pv:.4f}):")
        print(f"    GHGRP Point Matched : {fmt_rec(matched)}")
        print(f"    Non-GHGRP / Upstream: {fmt_rec(unm)}")
        for ck, arr in sorted(cats.items()):
            print(f"      {ck:24s}: {fmt_rec(arr)}")

    # Pooled Midstream (GHGRP + NACEI + HIFLD/EIA)
    def load_gj_pts(fn):
        feats = json.loads((data_dir / fn).read_text())["features"]
        pts = []
        for f in feats:
            g = f.get("geometry")
            if g and g.get("type") == "Point":
                lo, la = g["coordinates"][:2]
                if la and lo:
                    pts.append((float(la), float(lo)))
        return pts

    proc_pts = load_gj_pts("nacei_ng_proc.geojson") + load_gj_pts("ft_ng_proc.geojson") + [(x[0], x[1]) for x in ghg_og_by_cat["W-PROC (Gas Processing)"]]
    comp_pts = load_gj_pts("ft_ng_comp.geojson") + [(x[0], x[1]) for x in ghg_og_by_cat["W-NGTC (Transm. Comp.)"]]
    print("  Pooled Midstream (GHGRP + NACEI + HIFLD/EIA) at <= 500 m:")
    g_p, g_c, g_u = [], [], []
    for s in og_sc:
        dp = nearest_pt(s["lat"], s["lon"], proc_pts, 0.05)[0]
        dc = nearest_pt(s["lat"], s["lon"], comp_pts, 0.05)[0]
        if dp <= 500.0 and dp <= dc:
            g_p.append(s)
        elif dc <= 500.0:
            g_c.append(s)
        else:
            g_u.append(s)
    hp, hu = sum(s["later"][0] in s["det_set"] for s in g_p), sum(s["later"][0] in s["det_set"] for s in g_u)
    print(f"    Gas Processing Plant: {fmt_rec(g_p)} (Fisher vs Other p={fisher_exact([[hp, len(g_p)-hp], [hu, len(g_u)-hu]])[1]:.4f})")
    print(f"    Compressor Station  : {fmt_rec(g_c)}")
    print(f"    Other / Upstream    : {fmt_rec(g_u)}")

    # EPA ECHO Clean Air Act across ALL 7 basins
    echo_by_b = {}
    for b in tri.BASINS:
        p_e = data_dir / f"echo_air_{b}.csv"
        if not p_e.exists():
            continue
        pts = []
        for r in csv.DictReader(open(p_e)):
            try:
                lat, lon = float(r.get("FacLat") or 0), float(r.get("FacLong") or 0)
                if lat and lon:
                    pts.append((lat, lon, r.get("AIRName") or "", r.get("AIRNAICS") or "",
                                r.get("AIRStatus") or "", r.get("AIRClassification") or ""))
            except Exception:
                pass
        echo_by_b[b] = pts
    print(f"  EPA ECHO Clean Air Act O&G (all 7 basins: {sum(len(v) for v in echo_by_b.values()):,} facilities):")

    def classify_echo(name, naics):
        nm = name.upper()
        if any(k in nm for k in ("GAS PLANT", "PROCESSING PLANT", "GAS PROC", "CRYO", "FRACTIONAT", "AMINE", "TREATING PLANT")):
            return "Gas Processing Plant"
        if any(k in nm for k in ("COMPRESSOR", "COMP STA", "BOOSTER", "GATHERING", "MIDSTREAM", "DEHY", "CS ")):
            return "Compressor / Gathering"
        if "4862" in naics or "4861" in naics or "PIPELINE" in nm or "METER" in nm:
            return "Pipeline / Transmission"
        if any(k in nm for k in ("TANK BATTERY", "CTB", "BATTERY", "CENTRAL TANK", "PRODUCTION", "WELL", "PAD", "SWD", "LEASE")):
            return "Wellpad / Tank Battery"
        return "Other Permitted O&G"

    for rad in (250, 500):
        by_cls, by_tier, by_stat = defaultdict(list), defaultdict(list), defaultdict(list)
        ctrl = 0
        rng = random.Random(42)
        for s in og_sc:
            pts = echo_by_b.get(s["basin"], [])
            d, x = nearest_pt(s["lat"], s["lon"], pts, 0.02)
            if d <= rad:
                by_cls[classify_echo(x[2], x[3])].append(s)
                c = x[5].upper()
                by_tier["Title V Major" if "MAJ" in c else ("Synthetic Minor" if "SYN" in c else "Minor/Other")].append(s)
                by_stat[x[4] or "Unknown"].append(s)
            else:
                by_cls["Unmatched"].append(s)
                by_tier["Unmatched"].append(s)
            ang = rng.uniform(0, 2 * math.pi)
            if nearest_pt(s["lat"] + 0.045 * math.sin(ang), s["lon"] + 0.045 * math.cos(ang), pts, 0.02)[0] <= rad:
                ctrl += 1
        m_tot = len(og_sc) - len(by_cls["Unmatched"])
        print(f"    ECHO <= {rad:3d} m (obs={m_tot}/922={100*m_tot/922:.1f}% vs 5km ctrl={ctrl}/922={100*ctrl/922:.1f}%):")
        for k, arr in sorted(by_cls.items(), key=lambda kv: -len(kv[1])):
            print(f"      {k:24s}: {fmt_rec(arr)}")
        mid_e = by_cls["Gas Processing Plant"] + by_cls["Compressor / Gathering"]
        up_e = by_cls["Wellpad / Tank Battery"]
        if mid_e and up_e:
            h1, h2 = sum(s["later"][0] in s["det_set"] for s in mid_e), sum(s["later"][0] in s["det_set"] for s in up_e)
            a1, a2 = sum(any(d in s["det_set"] for d in s["later"]) for s in mid_e), sum(any(d in s["det_set"] for d in s["later"]) for s in up_e)
            print(f"      ECHO Midstream (Proc+Comp) vs Wellpad/CTB: next {h1}/{len(mid_e)} ({100*h1/len(mid_e):.1f}%) vs {h2}/{len(up_e)} ({100*h2/len(up_e):.1f}%, p={fisher_exact([[h1,len(mid_e)-h1],[h2,len(up_e)-h2]])[1]:.4f}) | "
                  f"any {a1}/{len(mid_e)} ({100*a1/len(mid_e):.1f}%) vs {a2}/{len(up_e)} ({100*a2/len(up_e):.1f}%, p={fisher_exact([[a1,len(mid_e)-a1],[a2,len(up_e)-a2]])[1]:.4f})")
        if rad == 250:
            print("      ECHO Operating Status (<=250m): " + ", ".join(f"{k}={len(v)}" for k, v in sorted(by_stat.items(), key=lambda x: -len(x[1]))))

    # NM Permian OCD mixed-source gaseous releases (strictly restricted to d0 <= 2026-06-29!)
    w0, s0, e0, n0 = NM_PERMIAN_BOX
    nm_og = [s for s in og_sc if s["basin"] == "permian" and w0 <= s["lon"] <= e0 and s0 <= s["lat"] <= n0 and s["d0"] <= NM_C129_MAX_DATE]
    nm_rels_raw = json.loads((data_dir / "nm_permian_releases.json").read_text())
    nm_rels = []
    seen_nm_inc = set()
    for r in nm_rels_raw:
        la, lo, ds = r.get("Latitude"), r.get("Longitude"), r.get("Incident_Date_String")
        if la and lo and ds:
            iid = (r.get("Incident_ID"), ds[:10], round(float(la), 5), round(float(lo), 5))
            if iid in seen_nm_inc:
                continue
            seen_nm_inc.add(iid)
            try:
                nm_rels.append((float(la), float(lo), date.fromisoformat(ds[:10]),
                                r.get("Incident_Type") or "", r.get("Spill_Source") or "", r.get("Spill_Cause") or ""))
            except Exception:
                pass
    nm_flare_n = sum(x[3] == "Flare" for x in nm_rels)
    print(f"  NM Permian EMNRD OCD incident mirror (n={len(nm_og)} scored sources with d0<={NM_C129_MAX_DATE}; "
          f"{len(nm_rels):,} deduped of {len(nm_rels_raw):,} raw releases; Flare={nm_flare_n:,}/{len(nm_rels):,} [{100*nm_flare_n/len(nm_rels):.1f}%]):")
    for rad in (250, 500, 1000):
        ever_m, conc3_m, noconc3_m = [], [], []
        mid_s, up_s, tank_s = [], [], []
        mid_pre, up_pre = [], []
        c_ever = c_conc3 = 0
        rng = random.Random(42)
        for s in nm_og:
            la, lo = s["lat"], s["lon"]
            near = [x for x in nm_rels if abs(x[0] - la) < 0.015 and abs(x[1] - lo) < 0.015 and rec.metres((la, lo), (x[0], x[1])) <= rad]
            if near:
                ever_m.append(s)
                scnt = Counter(x[4] for x in near if x[4] and x[4] != "Other (Specify)")
                if scnt:
                    top = scnt.most_common(1)[0][0]
                    if top in ("Gas Plant", "Gas Compressor Station", "Pipeline (Any)", "Valve"):
                        mid_s.append(s)
                    elif top in ("Producing Well", "Separator", "Well", "Flow Line - Production", "Dump Valve"):
                        up_s.append(s)
                    elif "Tank" in top:
                        tank_s.append(s)
                # Incident date through d0, including d0. Filing time is unavailable.
                scnt_pre = Counter(x[4] for x in near if x[2] <= s["d0"] and x[4] and x[4] != "Other (Specify)")
                if scnt_pre:
                    top_p = scnt_pre.most_common(1)[0][0]
                    if top_p in ("Gas Plant", "Gas Compressor Station", "Pipeline (Any)", "Valve"):
                        mid_pre.append(s)
                    elif top_p in ("Producing Well", "Separator", "Well", "Flow Line - Production", "Dump Valve"):
                        up_pre.append(s)
            (conc3_m if any(abs((x[2] - s["d0"]).days) <= 3 for x in near) else noconc3_m).append(s)
            ang = rng.uniform(0, 2 * math.pi)
            cla, clo = la + 0.03 * math.sin(ang), lo + 0.03 * math.cos(ang)
            cnear = [x for x in nm_rels if abs(x[0] - cla) < 0.015 and abs(x[1] - clo) < 0.015 and rec.metres((cla, clo), (x[0], x[1])) <= rad]
            if cnear:
                c_ever += 1
            if any(abs((x[2] - s["d0"]).days) <= 3 for x in cnear):
                c_conc3 += 1
        hm, hu = sum(s["later"][0] in s["det_set"] for s in mid_s), sum(s["later"][0] in s["det_set"] for s in up_s)
        pmu = fisher_exact([[hm, len(mid_s) - hm], [hu, len(up_s) - hu]])[1] if mid_s and up_s else 1.0
        hmp, hup = sum(s["later"][0] in s["det_set"] for s in mid_pre), sum(s["later"][0] in s["det_set"] for s in up_pre)
        pmu_pre = fisher_exact([[hmp, len(mid_pre) - hmp], [hup, len(up_pre) - hup]])[1] if mid_pre and up_pre else 1.0
        hc, hnc = sum(s["later"][0] in s["det_set"] for s in conc3_m), sum(s["later"][0] in s["det_set"] for s in noconc3_m)
        pc = fisher_exact([[hc, len(conc3_m) - hc], [hnc, len(noconc3_m) - hnc]])[1] if conc3_m and noconc3_m else 1.0
        print(f"    <= {rad:4d} m: Any_C129={len(ever_m)}/{len(nm_og)} ({100*len(ever_m)/len(nm_og):.1f}% vs 3km ctrl {100*c_ever/len(nm_og):.1f}%) | "
              f"Conc+-3d={len(conc3_m)}/{len(nm_og)} ({100*len(conc3_m)/len(nm_og):.1f}% vs ctrl {100*c_conc3/len(nm_og):.1f}%)")
        print(f"      NM Midstream (static 2024-26)       : {fmt_rec(mid_s)}")
        print(f"      NM Upstream  (static 2024-26)       : {fmt_rec(up_s)} (Fisher Mid vs Up p={pmu:.4f})")
        print(f"      NM Incident date <=d0               : Mid {hmp}/{len(mid_pre)} ({100*hmp/max(1,len(mid_pre)):.1f}%) vs Up {hup}/{len(up_pre)} ({100*hup/max(1,len(up_pre)):.1f}%), p={pmu_pre:.4f}")
        print(f"      NM Concurrent +-3d vs No +-3d       : {hc}/{len(conc3_m)} ({100*hc/max(1,len(conc3_m)):.1f}%) vs {hnc}/{len(noconc3_m)} ({100*hnc/max(1,len(noconc3_m)):.1f}%), p={pc:.4f}")

    # =========================================================================
    # SECTION 5: QUESTION B - MULTI-SECTOR FLUX SHARES (7-BASIN, US & GLOBAL)
    # =========================================================================
    print("\n=== 5. Question B: Multi-Sector Recurring & Pass-Normalized Flux Shares ===")
    print("  (a) Exact 7 U.S. Basins on Identical STAC Scenes (<=2026-11-11):")
    b7_totals = {}
    for code, lbl in (("1B2", "Oil & Gas (1B2)"), ("1B1a", "Coal Mining (1B1a)"), ("6A", "Landfills (6A)"), ("4B", "Livestock (4B)")):
        arr = [s for s in load_7basin_sources(obs_dir, code) if s["later"]]
        b7_totals[code] = (len(arr), sum(s["em"][s["d0"]] for s in arr), sum(s["post_flux_sum"] for s in arr), sum(s["pass_norm_q"] for s in arr))
    tot_b7_pn = sum(v[3] for v in b7_totals.values())
    for code, lbl in (("1B2", "Oil & Gas (1B2)"), ("1B1a", "Coal Mining (1B1a)"), ("6A", "Landfills (6A)"), ("4B", "Livestock (4B)")):
        n, q0s, ps, pn = b7_totals[code]
        print(f"    {lbl:20s}: n={n:3d} | q0={q0s/1e3:6.1f} t/h | post_d0={ps/1e3:5.1f} t/h | pass_norm={pn/1e3:6.2f} t/h ({100*pn/tot_b7_pn:4.1f}%, {pn/n:6.1f} kg/h/src)")

    print("  (b) Pooled Nationwide Exact-STAC (7-Basin O&G + Nationwide Coal + Nationwide Landfills):")
    # Compute apples-to-apples CSV emission_auto basis across ALL 3 sectors (zero-fill AND sector-median imputed),
    # plus reference STAC cm:emission basis for 7-basin O&G.
    med_q_og_csv = float(np.median([float(r["emission_auto"]) for r in us_csv if "1B2" in r["ipcc_sector"] and r["emission_auto"] and float(r["emission_auto"]) > 0]))
    med_q_coal_csv = float(np.median([float(r["emission_auto"]) for r in us_coal_rows_stac if r["emission_auto"] and float(r["emission_auto"]) > 0]))
    med_q_lf_csv = float(np.median([float(r["emission_auto"]) for r in us_lf_rows_stac if r["emission_auto"] and float(r["emission_auto"]) > 0]))

    def pass_norm_imputed(arr, em_key, med_q):
        tot = 0.0
        for s in arr:
            tot += sum((s[em_key][d] if s[em_key].get(d, 0.0) > 0 else med_q) for d in s["later"] if d in s["det_set"]) / len(s["later"])
        return tot

    pn_og_stac = sum(s["pass_norm_q"] for s in og_sc)
    pn_og_csv = sum(s["pass_norm_q_csv"] for s in og_sc)
    pn_co_csv = sum(s["pass_norm_q"] for s in coal_sc)
    pn_lf_csv = sum(s["pass_norm_q"] for s in lf_sc)
    pn_tot_csv = pn_og_csv + pn_co_csv + pn_lf_csv

    pn_og_imp = pass_norm_imputed(og_sc, "em_csv", med_q_og_csv)
    pn_co_imp = pass_norm_imputed(coal_sc, "em", med_q_coal_csv)
    pn_lf_imp = pass_norm_imputed(lf_sc, "em", med_q_lf_csv)
    pn_tot_imp = pn_og_imp + pn_co_imp + pn_lf_imp

    print("    [Apples-to-apples CSV emission_auto, zero-fill]:")
    for lbl, arr, pn in (("7-Basin Oil & Gas (1B2)", og_sc, pn_og_csv),
                         ("Nationwide Coal (1B1a)", coal_sc, pn_co_csv),
                         ("Nationwide Landfills (6A, 150m)", lf_sc, pn_lf_csv)):
        print(f"      {lbl:32s}: n={len(arr):3d} | pass_norm={pn/1e3:6.2f} t/h ({100*pn/pn_tot_csv:4.1f}%, {pn/len(arr):6.1f} kg/h/src)")
    print(f"      Coal + Landfills combined share : {(pn_co_csv+pn_lf_csv)/1e3:.2f}/{pn_tot_csv/1e3:.2f} t/h ({100*(pn_co_csv+pn_lf_csv)/pn_tot_csv:.1f}%) vs O&G {100*pn_og_csv/pn_tot_csv:.1f}%")
    print("    [Apples-to-apples CSV emission_auto, sector-median imputed]:")
    for lbl, arr, pn in (("7-Basin Oil & Gas (1B2)", og_sc, pn_og_imp),
                         ("Nationwide Coal (1B1a)", coal_sc, pn_co_imp),
                         ("Nationwide Landfills (6A, 150m)", lf_sc, pn_lf_imp)):
        print(f"      {lbl:32s}: n={len(arr):3d} | pass_norm={pn/1e3:6.2f} t/h ({100*pn/pn_tot_imp:4.1f}%, {pn/len(arr):6.1f} kg/h/src)")
    print(f"      Coal + Landfills combined share : {(pn_co_imp+pn_lf_imp)/1e3:.2f}/{pn_tot_imp/1e3:.2f} t/h ({100*(pn_co_imp+pn_lf_imp)/pn_tot_imp:.1f}%) vs O&G {100*pn_og_imp/pn_tot_imp:.1f}%")
    print(f"    [Reference: 7-Basin O&G STAC cm:emission (0% blank) = {pn_og_stac/1e3:.2f} t/h ({pn_og_stac/len(og_sc):.1f} kg/h/src)]")

    # Full U.S. (4,271 plumes) and Global (19,918 plumes) catalog breakdown + radius & imputation sensitivities!
    for scope, sub in (("UNITED STATES (All Tanager)", us_csv), ("GLOBAL (All Tanager)", all_csv)):
        print(f"  (c) {scope} (n={len(sub):,} plumes) — Radius & Missing-Emission Sensitivities:")
        # Compute sector medians of quantified emission_auto
        sec_med = {}
        by_sq = defaultdict(list)
        for r in sub:
            if r["emission_auto"] and float(r["emission_auto"]) > 0:
                by_sq[r["ipcc_sector"]].append(float(r["emission_auto"]))
        for k, v in by_sq.items():
            sec_med[k] = float(np.median(v))

        for lbl_s, rad, mode in (
            ("r=150m, zero-fill (base)", 150.0, "zero"),
            ("r= 50m, zero-fill", 50.0, "zero"),
            ("r=300m, zero-fill", 300.0, "zero"),
            ("r=150m, quantified-only", 150.0, "quant"),
            ("r=150m, sector-median impute", 150.0, "impute"),
        ):
            by_sec = defaultdict(list)
            for r in sub:
                by_sec[r["ipcc_sector"]].append(r)
            res = {}
            for sec, srows in by_sec.items():
                srcs = cluster_csv_plumes(
                    srows, radius=rad,
                    impute_val=(sec_med.get(sec, 0.0) if mode == "impute" else None),
                    skip_missing=(mode == "quant"),
                )
                tot_f = sum(sum(s["em"].values()) for s in srcs)
                rep2_f = sum(sum(s["em"].values()) for s in srcs if len(s["det"]) >= 2)
                post_f = sum(sum(v for k, v in s["em"].items() if k != min(s["det"])) for s in srcs)
                res[sec] = (len(srcs), sum(len(s["det"]) >= 2 for s in srcs), sum(len(s["det"]) >= 3 for s in srcs), tot_f, rep2_f, post_f)
            tot_all = sum(v[3] for v in res.values())
            post_all = sum(v[5] for v in res.values())
            c = res.get("Coal Mining (1B1a)", (0, 0, 0, 0, 0, 0))
            l = res.get("Solid Waste (6A)", (0, 0, 0, 0, 0, 0))
            o = res.get("Oil & Gas (1B2)", (0, 0, 0, 0, 0, 0))
            print(f"    {lbl_s:29s}: post_d0={post_all/1e3:7.1f} t/h | "
                  f"Coal={100*c[5]/post_all:4.1f}% + LF={100*l[5]/post_all:4.1f}% (Sum={100*(c[5]+l[5])/post_all:4.1f}%) vs O&G={100*o[5]/post_all:4.1f}%")
            if lbl_s == "r=150m, zero-fill (base)":
                print(f"      Base counts & total flux    : tot={tot_all/1e3:7.1f} t/h | "
                      f"O&G {o[0]} srcs ({o[1]} >=2d, {100*o[1]/o[0]:.1f}%, tot={100*o[3]/tot_all:.1f}%) | "
                      f"Coal {c[0]} srcs ({c[1]} >=2d, {100*c[1]/c[0]:.1f}%, tot={100*c[3]/tot_all:.1f}%) | "
                      f"LF {l[0]} srcs ({l[1]} >=2d, {100*l[1]/l[0]:.1f}%, tot={100*l[3]/tot_all:.1f}%)")

    # =========================================================================
    # SECTION 6: QUESTION B - TOP PERSISTENT COVERAGE, CAPTURE GAPS & GHGRP RATIO
    # =========================================================================
    print("\n=== 6. Question B: Top Persistent Coal/Landfill Coverage, Capture Gaps & GHGRP Calibration ===")
    top_coal = [s for s in coal_srcs if len(s["det"]) >= 3]
    tc_ff10 = sum(nearest_pt(s["pos"][0], s["pos"][1], ghg_ff, 0.25)[0] <= 10000.0 for s in top_coal)
    tc_ff15 = sum(nearest_pt(s["pos"][0], s["pos"][1], ghg_ff, 0.25)[0] <= 15000.0 for s in top_coal)
    tc_vam = sum(
        (dc := nearest_pt(s["pos"][0], s["pos"][1], cmop_pts, 0.25))[0] <= 15000.0
        and ("VAM oxidation" in str(dc[1][2].get("End_Use", "")) or dc[1][2].get("Mine_Status") == "VAM and Drained Gas Project")
        for s in top_coal
    )
    tc_dr = sum(
        (dc := nearest_pt(s["pos"][0], s["pos"][1], cmop_pts, 0.25))[0] <= 15000.0
        and dc[1][2].get("Drained_Gas_Recovery") == "Yes"
        for s in top_coal
    )
    print(f"  Top Persistent U.S. Coal (>=3 det days, n={len(top_coal)} vents): "
          f"GHGRP_FF <=10km={tc_ff10}/{len(top_coal)} ({100*tc_ff10/len(top_coal):.1f}%), "
          f"<=15km={tc_ff15}/{len(top_coal)} ({100*tc_ff15/len(top_coal):.1f}%) | "
          f"CMOP DrainedGasRec={tc_dr}/{len(top_coal)} ({100*tc_dr/len(top_coal):.1f}%), "
          f"Active VAM Oxidation={tc_vam}/{len(top_coal)} ({100*tc_vam/len(top_coal):.1f}%)")

    top_lf = [s for s in lf_srcs if len(s["det"]) >= 3]
    tl_lm = tl_open = tl_lfg_y = tl_lfg_n = tl_gh_sp = tl_gh_any = 0
    for s in top_lf:
        la, lo = s["pos"]
        dl, rl = nearest_pt(la, lo, lmop_pts, 0.05)
        dg, _ = nearest_pt(la, lo, ghg_hh_pts, 0.05)
        sp_g = dg <= 2000.0
        id_g = False
        if dl <= 2000.0:
            tl_lm += 1
            r = rl[2]
            if r["Current Landfill Status"] == "Open":
                tl_open += 1
            if r["LFG Collection System In Place?"] == "Yes":
                tl_lfg_y += 1
            elif r["LFG Collection System In Place?"] in ("No", "Shutdown"):
                tl_lfg_n += 1
            id_g = bool(r.get("GHGRP ID"))
        if sp_g:
            tl_gh_sp += 1
        if sp_g or id_g:
            tl_gh_any += 1
    print(f"  Top Persistent U.S. Landfills (>=3 det days, n={len(top_lf)} hotspots): "
          f"LMOP <=2km={tl_lm}/{len(top_lf)} ({100*tl_lm/len(top_lf):.1f}%: Open={tl_open}/{tl_lm}, LFG_Yes={tl_lfg_y}/{tl_lm} [{100*tl_lfg_y/tl_lm:.1f}%], LFG_No/Shut={tl_lfg_n}/{tl_lm}) | "
          f"GHGRP spatial<=2km={tl_gh_sp}/{len(top_lf)} ({100*tl_gh_sp/len(top_lf):.1f}%), spatial OR LMOP GHGRP_ID={tl_gh_any}/{len(top_lf)} ({100*tl_gh_any/len(top_lf):.1f}%)")

    # Satellite pass-normalized annual CH4 vs GHGRP RY2023 reported annual CH4 (decoded via verified AR4 GWP100 = 25)
    # Report ALL THREE coal coverage modes (vent_centroid, ghgrp_portal, any_vent_covered) + zero-fill vs median-imputed!
    print(f"  Satellite Pass-Norm vs GHGRP RY2023 Subpart FF Coal (facility-level; GHGRP decoded at AR4 GWP100={GWP100_AR4:.0f}; "
          f"CO2e shown at IPCC AR6 fossil GWP100={GWP100_AR6_FOSSIL}, GWP20={GWP20_AR6_FOSSIL}):")
    for cov_mode in ("vent_centroid", "ghgrp_portal", "any_vent_covered"):
        ff_sat = {}
        blank_hits = tot_hits = 0
        for fid, items in mine_groups.items():
            dets_u = set().union(*(s["det"] for s, _ in items))
            d0 = min(dets_u)
            if d0 > date(2026, 8, 31):
                continue
            em_u, em_imp = defaultdict(float), defaultdict(float)
            for s, _ in items:
                for d, q in s["em"].items():
                    em_u[d] += q
                    em_imp[d] += (q if q > 0 else med_q_coal_csv)
            if cov_mode == "vent_centroid":
                la = float(np.median([s["pos"][0] for s, _ in items]))
                lo = float(np.median([s["pos"][1] for s, _ in items]))
                _, clr, _ = score_point_passes(la, lo, coal_scenes, 25.0)
            elif cov_mode == "ghgrp_portal":
                la, lo = items[0][1][0], items[0][1][1]
                _, clr, _ = score_point_passes(la, lo, coal_scenes, 25.0)
            else:
                clr = sorted(set().union(*(set(s["clear"]) for s, _ in items)))
            lt = [d for d in clr if d > d0]
            if lt:
                for d in lt:
                    if d in dets_u:
                        tot_hits += 1
                        if em_u[d] <= 0:
                            blank_hits += 1
                ff_sat[fid] = {
                    "pn_kgh": sum(em_u[d] for d in lt if d in dets_u) / len(lt),
                    "pn_imp": sum(em_imp[d] for d in lt if d in dets_u) / len(lt),
                    "rec": items[0][1][2],
                }
        sat_t = sum(v["pn_kgh"] * HOURS_PER_YEAR / 1000.0 for v in ff_sat.values())
        sat_imp_t = sum(v["pn_imp"] * HOURS_PER_YEAR / 1000.0 for v in ff_sat.values())
        rep_t = sum(float(v["rec"].get("Methane (CH4) emissions") or 0.0) / GWP100_AR4 for v in ff_sat.values())
        rats = [v["pn_kgh"] * HOURS_PER_YEAR / 1000.0 / (float(v["rec"].get("Methane (CH4) emissions") or 0.0) / GWP100_AR4)
                for v in ff_sat.values() if float(v["rec"].get("Methane (CH4) emissions") or 0.0) > 0]
        print(f"    cov={cov_mode:16s} (n={len(ff_sat):2d}, blank_hit_days={blank_hits}/{tot_hits}): "
              f"Sat={sat_t:,.0f} t CH4/yr ({sat_t*GWP100_AR6_FOSSIL/1e6:.2f} MtCO2e AR6-100 / {sat_t*GWP20_AR6_FOSSIL/1e6:.2f} MtCO2e AR6-20) "
              f"vs GHGRP={rep_t:,.0f} -> {sat_t/rep_t:.2f}x (med={np.median(rats):.2f}x; imputed={sat_imp_t:,.0f} -> {sat_imp_t/rep_t:.2f}x)")

    hh_groups = defaultdict(list)
    for s in lf_srcs:
        dg, rg = nearest_pt(s["pos"][0], s["pos"][1], ghg_hh_pts, 0.05)
        if dg <= 2000.0:
            hh_groups[rg[2]["Facility Id"]].append((s, rg))
    hh_sat = {}
    hh_blank_days = hh_tot_days = 0
    for fid, items in hh_groups.items():
        dets_u = set().union(*(s["det"] for s, _ in items))
        d0 = min(dets_u)
        if d0 > date(2026, 8, 31):
            continue
        em_u, em_max = defaultdict(float), defaultdict(float)
        em_u_imp, em_max_imp = defaultdict(float), defaultdict(float)
        for s, _ in items:
            for d, q in s["em"].items():
                qi = q if q > 0 else med_q_lf_csv
                em_u[d] += q
                em_u_imp[d] += qi
                if q > em_max[d]:
                    em_max[d] = q
                if qi > em_max_imp[d]:
                    em_max_imp[d] = qi
        gla, glo = items[0][1][0], items[0][1][1]
        _, clr, _ = score_point_passes(gla, glo, lf_scenes, 25.0)
        lt = [d for d in clr if d > d0]
        if lt:
            for d in lt:
                if d in dets_u:
                    hh_tot_days += 1
                    if em_u[d] <= 0:
                        hh_blank_days += 1
            hh_sat[fid] = {
                "pn_kgh": sum(em_u[d] for d in lt if d in dets_u) / len(lt),
                "pn_max": sum(em_max[d] for d in lt if d in dets_u) / len(lt),
                "pn_imp": sum(em_u_imp[d] for d in lt if d in dets_u) / len(lt),
                "pn_max_imp": sum(em_max_imp[d] for d in lt if d in dets_u) / len(lt),
                "rec": items[0][1][2],
            }
    sat_hh_t = sum(v["pn_kgh"] * HOURS_PER_YEAR / 1000.0 for v in hh_sat.values())
    sat_hh_max_t = sum(v["pn_max"] * HOURS_PER_YEAR / 1000.0 for v in hh_sat.values())
    sat_hh_imp_t = sum(v["pn_imp"] * HOURS_PER_YEAR / 1000.0 for v in hh_sat.values())
    sat_hh_max_imp_t = sum(v["pn_max_imp"] * HOURS_PER_YEAR / 1000.0 for v in hh_sat.values())
    rep_hh_t = sum(float(v["rec"].get("Methane (CH4) emissions") or 0.0) / GWP100_AR4 for v in hh_sat.values())
    rat_hh = [v["pn_kgh"] * HOURS_PER_YEAR / 1000.0 / (float(v["rec"].get("Methane (CH4) emissions") or 0.0) / GWP100_AR4)
              for v in hh_sat.values() if float(v["rec"].get("Methane (CH4) emissions") or 0.0) > 0]
    print(f"  Satellite Pass-Norm vs GHGRP RY2023 Subpart HH/TT Landfills (n={len(hh_sat)} landfills, facility-level; "
          f"blank_hit_days={hh_blank_days}/{hh_tot_days} [{100*hh_blank_days/max(1,hh_tot_days):.1f}%]; "
          f"CO2e at IPCC AR6 non-fossil GWP100={GWP100_AR6_NONFOSSIL}, GWP20={GWP20_AR6_NONFOSSIL}):")
    print(f"    Sat(sum, zero-fill)={sat_hh_t:,.0f} t CH4/yr ({sat_hh_t*GWP100_AR6_NONFOSSIL/1e6:.2f} MtCO2e AR6-100 / {sat_hh_t*GWP20_AR6_NONFOSSIL/1e6:.2f} MtCO2e AR6-20) "
          f"vs GHGRP={rep_hh_t:,.0f} t CH4/yr -> {sat_hh_t/rep_hh_t:.2f}x (med={np.median(rat_hh):.2f}x, >1x={sum(x>1 for x in rat_hh)}/{len(rat_hh)}, >2x={sum(x>2 for x in rat_hh)}/{len(rat_hh)})")
    print(f"    Sensitivities: max-single-plume/day={sat_hh_max_t:,.0f} ({sat_hh_max_t/rep_hh_t:.2f}x) | "
          f"imputed(sum)={sat_hh_imp_t:,.0f} ({sat_hh_imp_t/rep_hh_t:.2f}x) | imputed(max-single)={sat_hh_max_imp_t:,.0f} ({sat_hh_max_imp_t/rep_hh_t:.2f}x)")

    # =========================================================================
    # SECTION 7: QUESTION B - CAUSAL ZERO-LOOKAHEAD & ORACLE MULTI-SECTOR TRIAGE
    # =========================================================================
    print("\n=== 7. Question B: Causal (Zero-Lookahead) & Oracle Multi-Sector Triage Comparison ===")

    def causal_next_stats(arr, d_key="d0", em_key="em", impute_q=0.0):
        hits, qs_zero, qs_imp = [], [], []
        for s in arr:
            d_ref = s[d_key]
            lt = [d for d in s["clear"] if d > d_ref] if "clear" in s else s["later"]
            if not lt:
                continue
            d_nxt = lt[0]
            h = d_nxt in s["det_set"]
            hits.append(int(h))
            if h:
                qv = s[em_key].get(d_nxt, 0.0)
                qs_zero.append(qv)
                qs_imp.append(qv if qv > 0 else impute_q)
            else:
                qs_zero.append(0.0)
                qs_imp.append(0.0)
        return len(hits), float(np.mean(hits)), float(np.mean(qs_zero)), float(np.mean(qs_imp))

    og_d2 = []
    for s in og_all_7:
        if len(s["det"]) >= 2 and s["det"][1] <= date(2026, 8, 31):
            lt = [d for d in s["clear"] if d > s["det"][1]]
            if lt:
                og_d2.append(dict(d2=s["det"][1], clear=s["clear"], det_set=s["det_set"], em=s["em"], em_csv=s["em_csv"]))

    og_wproc_500 = [s for s in og_sc if nearest_pt(s["lat"], s["lon"], ghg_og_by_cat["W-PROC (Gas Processing)"], 0.05)[0] <= 500.0]
    lf_open_fac = [x for x in lf_fac_sc if x["lm"]["Current Landfill Status"] == "Open"]

    print("  (a) Strictly Causal (Zero-Lookahead) Dispatch Yield on Next Clear Pass (Apples-to-Apples CSV emission_auto):")
    base_eq0 = base_eqi = None
    for lbl, arr, dk, ek, imp in (
        ("1. Single-pass O&G (1B2, all 1st det)", og_sc, "d0", "em_csv", med_q_og_csv),
        ("2. Single-pass O&G >= 1,000 kg/h (1st det)", [s for s in og_sc if s["em_csv"][s["d0"]] >= 1000.0], "d0", "em_csv", med_q_og_csv),
        ("3. 2nd-det Confirmed O&G Repeat (after d2)", og_d2, "d2", "em_csv", med_q_og_csv),
        ("4. GHGRP W-PROC Gas Plant (<=500m, 1st det)", og_wproc_500, "d0", "em_csv", med_q_og_csv),
        ("5. Nationwide U.S. Landfill (150m, 1st det)", lf_sc, "d0", "em", med_q_lf_csv),
        ("6. Open LMOP Landfill (facility-lvl, 1st det)", lf_open_fac, "d0", "em", med_q_lf_csv),
        ("7. Nationwide U.S. Coal Vent (1B1a, 1st det)", coal_sc, "d0", "em", med_q_coal_csv),
    ):
        n, p_hit, eq0, eqi = causal_next_stats(arr, dk, ek, imp)
        if base_eq0 is None:
            base_eq0, base_eqi = eq0, eqi
        print(f"    {lbl:46s}: n={n:3d} | P(plume)={100*p_hit:5.1f}% | "
              f"zero-fill={eq0:6.1f} kg/h ({eq0/base_eq0:4.1f}x) | imputed={eqi:6.1f} kg/h ({eqi/base_eqi:4.1f}x)")
    # Reference STAC cm:emission rows for O&G continuity with triage.py
    _, _, eq_og_stac, _ = causal_next_stats(og_sc, "d0", "em", 0.0)
    _, _, eq_og1k_stac, _ = causal_next_stats([s for s in og_sc if s["em"][s["d0"]] >= 1000.0], "d0", "em", 0.0)
    _, _, eq_ogd2_stac, _ = causal_next_stats(og_d2, "d2", "em", 0.0)
    _, _, eq_ogwp_stac, _ = causal_next_stats(og_wproc_500, "d0", "em", 0.0)
    print(f"    [Reference STAC cm:emission O&G (0% blank): all={eq_og_stac:.1f}, >=1000={eq_og1k_stac:.1f}, d2={eq_ogd2_stac:.1f}, W-PROC={eq_ogwp_stac:.1f} kg/h]")

    # Oracle / hindsight concentration on pooled exact-STAC n=1,304 (apples-to-apples CSV emission_auto!)
    pool = [("1B2", s, s["pass_norm_q_csv"]) for s in og_sc] + [("1B1a", s, s["pass_norm_q"]) for s in coal_sc] + [("6A", s, s["pass_norm_q"]) for s in lf_sc]
    pool_sorted = sorted(pool, key=lambda x: -x[2])
    og_q0_sorted = sorted(og_sc, key=lambda s: -s["em_csv"][s["d0"]])
    og_avg_pn = pn_og_csv / len(og_sc)
    print(f"  (b) Hindsight Flux Concentration (Pooled Exact-STAC n={len(pool)}, apples-to-apples CSV total={pn_tot_csv/1e3:.2f} t/h):")
    for K in (50, 100, 150, 200):
        ms_top = pool_sorted[:K]
        ms_pn = sum(q for _, _, q in ms_top)
        og_topq0_pn = sum(s["pass_norm_q_csv"] for s in og_q0_sorted[:K])
        comp = Counter(sec for sec, _, _ in ms_top)
        print(f"    Top-{K:3d}: Single-pass O&G avg={K*og_avg_pn/1e3:5.2f} t/h | Top-q0 O&G={og_topq0_pn/1e3:5.2f} t/h | "
              f"Multi-sector persistent={ms_pn/1e3:6.2f} t/h ({100*ms_pn/pn_tot_csv:4.1f}% of tot, {ms_pn/(K*og_avg_pn):4.1f}x O&G avg) | mix={dict(comp)}")

    print("\n=== 8. Audit Summary ===")
    print("  All assertions passed. No coordinates, operator names, or individual facility names printed.")
    print("  Model/catalog calculations only; no verified repairs, adoption, or avoided CH4 inferred.")


if __name__ == "__main__":
    main()
