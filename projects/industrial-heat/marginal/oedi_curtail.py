"""Audit Berkeley Lab OEDI 8783 hourly solar curtailment on CAISO, ERCOT & SPP for P5.

Berkeley Lab's Utility-Scale Solar 2026 Edition (DOE OEDI submission 8783) publishes
hourly project-level generation and estimated curtailment (`gen_curtailed`) through
2025 for 6,247 U.S. utility-scale solar projects in a 6.84 GB ZIP archive that supports
HTTP Range requests. This script reads the ZIP64 central directory, streams only the
2025 rows for projects in CISO (735 plants), ERCO (173 plants) and SWPP (113 plants),
caches the aggregated hourly CSVs locally, and runs two decisive tests:

  1. Ground-truth validation on CAISO (2025): compares OEDI 8783's aggregated CISO
     `gen_curtailed` hour by hour against CAISO's official 2025 curtailment workbook
     (System vs Local vs Total solar curtailment) and scores P5 Plant E on CA CEMS 2025.
     Result: OEDI 8783 reproduces CAISO's *Total* (Local + System) solar curtailment
     (r = 0.99965, 4,073 of 4,082 hours), NOT System-only oversupply (r = 0.583; 1,854
     Local-only hours carry 45.2% of its curtailed MWh). Counting it as zero-emission
     therefore yields -53% to -54% (>0 MW) or -45% (>=10 MW), matching CAISO's
     Local+System upper bound rather than CAISO's System-only -4.7% to -5.1%.

  2. ERCOT 2025 audit & P5 bounds (173 plants, 22.9 GW; plus SPP 113 plants, 0.85 GW):
     Every ERCOT plant uses raw 60-day SCED telemetry (HSL minus actual output), which
     contains both positive and negative values (including night noise, sunrise-ramp
     artifacts of 16-29% at 06-07 CST, and >=100 MW on 364/365 days in CST 08-15, even
     in East/Houston load centers during July-August peak afternoon heat). Even during
     >=2,000 MW of OEDI solar curtailment (543 hours), ERCOT EIA-930 median net load is
     still 17.5 GW and Gas+Coal is 13.9 GW. Moreover, OEDI 8783 omits wind curtailment
     (4.7% in Potomac Economics' 2025 ERCOT IMM report), whereas Cambium ERCOT 2025 puts
     46.9% of Plant E's added load in nighttime hours (22-05 CST). Consequently, scoring
     Cambium ERCOT 2025 with TX CEMS 2025 + OEDI solar curtailment gives +2.1% to +7.0%
     at >=10 MW (zeroing afternoon discharge while leaving nighttime charging fossil) and
     at most -4.3% to -2.4% at >=500 MW, against Cambium SRMER's -44.7%.

Run from the repository root (first run streams ~1.37 GB via HTTP Range and caches CSVs):
    python3 projects/industrial-heat/marginal/oedi_curtail.py --obs /tmp/obs --cache /tmp/cambium
"""
import argparse
import csv
import hashlib
import json
import struct
import sys
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
import zlib
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cambium_test import plants  # noqa: E402
from caiso_curtail import PST, curtailment, pst_hour  # noqa: E402
from cems_mef import level_table, read_campd  # noqa: E402
from fetch_cambium import context, load  # noqa: E402
from observed_mef import hourly, marginal_table  # noqa: E402
from storage import dispatch, replace  # noqa: E402

META_URL = "https://data.openei.org/files/8783/Project-level_Solar_Value_2025.xlsx"
META_SHA256 = "ccb3ce133ab4d3e00d963674b769d63839f460fc052b4d74c971809ea6a4374a"
ZIP_URL = "https://data.openei.org/files/8783/USS_plant_level_hourly_generation.zip"
CST = timezone(timedelta(hours=-6))


def http_range(url, start, end):
    req = urllib.request.Request(url, headers={"Range": f"bytes={start}-{end}"})
    with urllib.request.urlopen(req, timeout=60, context=context()) as r:
        return r.read()


def ensure_meta(oedi_dir):
    meta = oedi_dir / "project_level_2025.xlsx"
    if not meta.exists():
        oedi_dir.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(META_URL, timeout=60, context=context()) as r:
            meta.write_bytes(r.read())
    dig = hashlib.sha256(meta.read_bytes()).hexdigest()
    assert dig == META_SHA256, f"metadata sha256 mismatch: {dig}"
    return meta


def load_zip_cd(oedi_dir):
    cd_path = oedi_dir / "zip_cd.json"
    if cd_path.exists():
        return json.loads(cd_path.read_text())
    req = urllib.request.Request(ZIP_URL, method="HEAD")
    with urllib.request.urlopen(req, timeout=30, context=context()) as r:
        size = int(r.headers["Content-Length"])
    tail = http_range(ZIP_URL, size - 65557, size - 1)
    loc = tail.rfind(b"PK\x06\x07")
    _, z64_off, _ = struct.unpack("<IQI", tail[loc + 4 : loc + 20])
    z64 = http_range(ZIP_URL, z64_off, size - 1)
    _, _, _, _, _, _, _, _, cd_sz, cd_off = struct.unpack("<4sQHHIIQQQQ", z64[:56])
    cd = http_range(ZIP_URL, cd_off, cd_off + cd_sz - 1)
    entries, pos = {}, 0
    while pos < len(cd):
        assert cd[pos : pos + 4] == b"PK\x01\x02"
        method, _, _, _, csz, usz, fn_len, ex_len, cm_len, _, _, _, lfh_off = struct.unpack(
            "<HHHIIIHHHHHII", cd[pos + 10 : pos + 46]
        )
        fn = cd[pos + 46 : pos + 46 + fn_len].decode("utf-8")
        extra = cd[pos + 46 + fn_len : pos + 46 + fn_len + ex_len]
        if usz == 0xFFFFFFFF or csz == 0xFFFFFFFF or lfh_off == 0xFFFFFFFF:
            ep = 0
            while ep + 4 <= len(extra):
                hid, hsz = struct.unpack("<HH", extra[ep : ep + 4])
                if hid == 0x0001:
                    zp = ep + 4
                    if usz == 0xFFFFFFFF:
                        usz = struct.unpack("<Q", extra[zp : zp + 8])[0]
                        zp += 8
                    if csz == 0xFFFFFFFF:
                        csz = struct.unpack("<Q", extra[zp : zp + 8])[0]
                        zp += 8
                    if lfh_off == 0xFFFFFFFF:
                        lfh_off = struct.unpack("<Q", extra[zp : zp + 8])[0]
                    break
                ep += 4 + hsz
        entries[fn] = [method, csz, usz, lfh_off]
        pos += 46 + fn_len + ex_len + cm_len
    cd_path.write_text(json.dumps(entries))
    return entries


def read_ba_plants(meta_path):
    ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    out = {"ERCO": [], "CISO": [], "SWPP": []}
    with zipfile.ZipFile(meta_path) as z:
        ss = [
            "".join(t.text or "" for t in si.findall(".//s:t", ns))
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("s:si", ns)
        ]
        with z.open("xl/worksheets/sheet2.xml") as f:
            hdr = None
            for _, el in ET.iterparse(f, events=("end",)):
                if el.tag.endswith("}row"):
                    vals = {}
                    for c in el:
                        col = "".join(ch for ch in c.attrib.get("r", "") if ch.isalpha())
                        v = c.find("s:v", ns)
                        vals[col] = (
                            ss[int(v.text)]
                            if (v is not None and c.attrib.get("t") == "s")
                            else (v.text if v is not None else "")
                        )
                    if hdr is None:
                        hdr = vals
                    elif vals.get("H") == "2025" and vals.get("B") in out:
                        out[vals["B"]].append((vals["C"], float(vals["D"] or 0), float(vals["F"] or 0)))
                    el.clear()
    return out


def fetch_ba_hourly(oedi_dir, entries, ba, plant_list):
    """Stream 2025 hourly totals for one BA (recording both positive-only and net gen_curtailed)."""
    cache_csv = oedi_dir / f"{ba.lower()}_2025_audit.csv"
    if cache_csv.exists():
        ts, cl, cu_pos, cu_neg, n_pos, n_neg = [], [], [], [], [], []
        with open(cache_csv, newline="") as f:
            for r in csv.DictReader(f):
                ts.append(r["utc_hour_beginning"])
                cl.append(float(r["clean_mwh"]))
                cu_pos.append(float(r["curt_pos_mwh"]))
                cu_neg.append(float(r["curt_neg_mwh"]))
                n_pos.append(int(r["n_pos_plants"]))
                n_neg.append(int(r["n_neg_plants"]))
        return (
            ts,
            np.array(cl),
            np.array(cu_pos),
            np.array(cu_neg),
            np.array(n_pos),
            np.array(n_neg),
        )

    dt0 = datetime(2025, 1, 1, 0, 0, tzinfo=timezone.utc)
    ts_list = [(dt0 + timedelta(hours=h)).strftime("%Y-%m-%d %H:%M:%S+00:00") for h in range(8760)]
    ts_idx = {ts: i for i, ts in enumerate(ts_list)}

    def one(pid):
        name = f"{pid}.csv"
        method, csz, _, off = entries[name]
        chunk = http_range(ZIP_URL, off, off + 30 + len(name) + 256 + csz)
        assert chunk[:4] == b"PK\x03\x04"
        fn_len, ex_len = struct.unpack("<HH", chunk[26:30])
        comp = chunk[30 + fn_len + ex_len : 30 + fn_len + ex_len + csz]
        raw = zlib.decompress(comp, -15) if method == 8 else comp
        cl = np.zeros(8760)
        cp = np.zeros(8760)
        cn = np.zeros(8760)
        for line in raw.splitlines()[1:]:
            if not line.startswith(b"2025-"):
                continue
            parts = line.split(b",")
            i = ts_idx.get(parts[0].decode("ascii"))
            if i is None:
                continue
            if parts[4]:
                cl[i] = float(parts[4])
            if len(parts) > 5 and parts[5]:
                v = float(parts[5])
                if v > 0.0:
                    cp[i] = v
                elif v < 0.0:
                    cn[i] = v
        return cl, cp, cn

    tot_cl = np.zeros(8760)
    tot_cp = np.zeros(8760)
    tot_cn = np.zeros(8760)
    n_pos = np.zeros(8760, dtype=int)
    n_neg = np.zeros(8760, dtype=int)
    with ThreadPoolExecutor(max_workers=12) as ex:
        for cl, cp, cn in ex.map(one, [p[0] for p in plant_list]):
            tot_cl += cl
            tot_cp += cp
            tot_cn += cn
            n_pos += (cp > 0.0)
            n_neg += (cn < 0.0)

    with open(cache_csv, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["utc_hour_beginning", "clean_mwh", "curt_pos_mwh", "curt_neg_mwh", "n_pos_plants", "n_neg_plants"])
        for i, ts in enumerate(ts_list):
            w.writerow([ts, f"{tot_cl[i]:.4f}", f"{tot_cp[i]:.4f}", f"{tot_cn[i]:.4f}", int(n_pos[i]), int(n_neg[i])])
    return ts_list, tot_cl, tot_cp, tot_cn, n_pos, n_neg


def align_local(ts_list, arr, tz):
    start = datetime(2025, 1, 1, tzinfo=tz)
    out = np.zeros(8760)
    for ts, v in zip(ts_list, arr):
        i = int((datetime.fromisoformat(ts) - start).total_seconds() // 3600)
        if 0 <= i < 8760:
            out[i] = v
    return out


def binned(x, keys, hod):
    out = np.zeros(8760)
    for kv in np.unique(keys):
        for h in range(24):
            m = (keys == kv) & (hod == h)
            out[m] = x[m].mean()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--obs", required=True, help="directory with CAISO/EIA/CAMPD files and oedi8783/ cache")
    ap.add_argument("--cache", required=True, help="Cambium cache directory")
    args = ap.parse_args()
    obs = Path(args.obs)
    oedi_dir = obs / "oedi8783"

    meta = ensure_meta(oedi_dir)
    entries = load_zip_cd(oedi_dir)
    ba_plants = read_ba_plants(meta)

    ba_data = {}
    print("=== 1. Berkeley Lab OEDI 8783 (2025) Hourly Aggregation Summary ===")
    for ba in ("CISO", "ERCO", "SWPP"):
        ts, cl, cp, cn, npos, nneg = fetch_ba_hourly(oedi_dir, entries, ba, ba_plants[ba])
        ba_data[ba] = (ts, cl, cp, cn, npos, nneg)
        net = cp + cn
        mw_cap = sum(p[1] for p in ba_plants[ba])
        print(
            f"  {ba} ({len(ba_plants[ba]):3d} plants, {mw_cap:7.1f} MW): clean={cl.sum()/1e6:.4f} TWh | "
            f"curt>0={cp.sum()/1e6:.4f} TWh ({100*cp.sum()/(cl.sum()+cp.sum()):.2f}%) | "
            f"curt<0={cn.sum()/1e6:+.4f} TWh ({int(nneg.sum()):,} plant-hrs) | "
            f"net={net.sum()/1e6:.4f} TWh ({100*net.sum()/(cl.sum()+net.sum()):.2f}%)"
        )
        print(
            f"       hours with curt>0: {int((cp>0).sum())}/8760 (>=10 MW: {int((cp>=10).sum())}, "
            f">=100 MW: {int((cp>=100).sum())}, >=1000 MW: {int((cp>=1000).sum())})"
        )

    # 2. Ground-truth validation on CAISO 2025
    print("\n=== 2. CAISO 2025 Ground-Truth Validation (OEDI 8783 vs CAISO Workbook) ===")
    start_pst = datetime(2025, 1, 1, tzinfo=PST)
    sol_sys, sol_loc = np.zeros(8760), np.zeros(8760)
    for d, he, k, _, s, reason in curtailment(obs / "production-and-curtailments-data-june-december-2025.xlsx"):
        _, t = pst_hour(d, he, k)
        i = int((t - start_pst).total_seconds() // 3600)
        if 0 <= i < 8760:
            if reason == "System":
                sol_sys[i] += s / 12.0
            elif reason == "Local":
                sol_loc[i] += s / 12.0
    sol_tot = sol_sys + sol_loc
    oedi_ciso = align_local(ba_data["CISO"][0], ba_data["CISO"][2], PST)
    print(f"  CAISO Solar System: {sol_sys.sum()/1e6:.4f} TWh ({int((sol_sys>0).sum())} h) | Local: {sol_loc.sum()/1e6:.4f} TWh | Total: {sol_tot.sum()/1e6:.4f} TWh ({int((sol_tot>0).sum())} h)")
    print(f"  OEDI 8783 CISO    : {oedi_ciso.sum()/1e6:.4f} TWh ({int((oedi_ciso>0).sum())} h)")
    print(
        f"  Correlations (lag 0): r(Total)={np.corrcoef(oedi_ciso, sol_tot)[0,1]:.5f}, "
        f"r(Local)={np.corrcoef(oedi_ciso, sol_loc)[0,1]:.5f}, r(System)={np.corrcoef(oedi_ciso, sol_sys)[0,1]:.5f}"
    )
    loc_only_hrs = int(((oedi_ciso > 0) & (sol_sys == 0)).sum())
    loc_only_mwh = oedi_ciso[(oedi_ciso > 0) & (sol_sys == 0)].sum() / oedi_ciso.sum()
    print(f"  Local-only hours marked curtailed by OEDI: {loc_only_hrs}/{int((oedi_ciso>0).sum())} ({loc_only_mwh:.1%} of OEDI MWh)")

    tot_ca, n_ca, _ = read_campd([obs / "emissions-hourly-2025-ca.csv"], {})
    series_ca = {t + timedelta(hours=1): (v[0], None, v[1]) for t, v in tot_ca.items()}
    cems_ca = hourly(marginal_table(series_ca, 0, 0))
    lvls_ca = hourly(level_table(tot_ca))
    p_ciso = np.array(load(args.cache, "CAISO", 2025, "energy_cost_enduse"))
    hod = np.arange(8760) % 24
    month_pst = np.array([(start_pst + timedelta(hours=i)).month for i in range(8760)])
    warm_pst = (month_pst >= 5) & (month_pst <= 9)

    plant_e = plants(2025, 5.0)["E"]
    base_p = replace(plant_e, store=0.0)
    rates_ca = {
        "CA CEMS changes (fossil only)": cems_ca,
        "CA CEMS changes | OEDI CISO > 0 MW (seas)": cems_ca * (1.0 - binned((oedi_ciso > 0).astype(float), warm_pst, hod)),
        "CA CEMS levels  | OEDI CISO > 0 MW (seas)": lvls_ca * (1.0 - binned((oedi_ciso > 0).astype(float), warm_pst, hod)),
        "CA CEMS changes | OEDI CISO >= 10 MW (seas)": cems_ca * (1.0 - binned((oedi_ciso >= 10).astype(float), warm_pst, hod)),
        "CA CEMS changes | OEDI CISO wtd 100 MW (seas)": cems_ca * (1.0 - binned(np.minimum(1.0, oedi_ciso / 100.0), warm_pst, hod)),
        "CA CEMS changes | OEDI CISO wtd 1000 MW (seas)": cems_ca * (1.0 - binned(np.minimum(1.0, oedi_ciso / 1000.0), warm_pst, hod)),
    }
    o0 = dispatch(base_p, p_ciso, rates_ca)
    o1 = dispatch(plant_e, p_ciso, rates_ca)
    print(f"  Plant E on Cambium CAISO 2025 ({n_ca} CA units; cf. CAISO System-only -5.1%/-4.7%, Local+System -46%/-45%):")
    for k in rates_ca:
        ref = sum(o0["ranges"][k]) / 2.0
        lo, hi = o1["ranges"][k]
        print(f"    {k:48s}: {(lo-ref)/ref*100:+6.2f}% to {(hi-ref)/ref*100:+6.2f}%")

    # 3. ERCOT 2025 SCED diagnostics + EIA-930 net-load check + P5 scoring
    print("\n=== 3. ERCOT 2025 SCED Audit, EIA-930 Net Load & P5 Scoring ===")
    start_cst = datetime(2025, 1, 1, tzinfo=CST)
    erco_pos = align_local(ba_data["ERCO"][0], ba_data["ERCO"][2], CST)
    erco_net = align_local(ba_data["ERCO"][0], ba_data["ERCO"][2] + ba_data["ERCO"][3], CST)
    erco_cln = align_local(ba_data["ERCO"][0], ba_data["ERCO"][1], CST)

    # Load EIA-930 ERCOT 2025
    dem = np.full(8760, np.nan)
    sol_eia = np.full(8760, np.nan)
    wnd_eia = np.full(8760, np.nan)
    fossil_eia = np.full(8760, np.nan)
    for fn in ("EIA930_BALANCE_2025_Jan_Jun.csv", "EIA930_BALANCE_2025_Jul_Dec.csv"):
        with open(obs / fn, newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                if r["Balancing Authority"] != "ERCO":
                    continue
                end = datetime.strptime(r["UTC Time at End of Hour"], "%m/%d/%Y %I:%M:%S %p").replace(tzinfo=timezone.utc)
                i = int((end - timedelta(hours=1) - start_cst).total_seconds() // 3600)
                if 0 <= i < 8760:
                    def g(col):
                        v = (r.get(col) or "").replace(",", "").strip()
                        return float(v) if v else np.nan
                    dem[i] = g("Demand (MW)")
                    s1, s2 = g("Net Generation (MW) from Solar without Integrated Battery Storage"), g("Net Generation (MW) from Solar with Integrated Battery Storage")
                    w1, w2 = g("Net Generation (MW) from Wind without Integrated Battery Storage"), g("Net Generation (MW) from Wind with Integrated Battery Storage")
                    sol_eia[i] = (0 if np.isnan(s1) else s1) + (0 if np.isnan(s2) else s2) if not (np.isnan(s1) and np.isnan(s2)) else np.nan
                    wnd_eia[i] = (0 if np.isnan(w1) else w1) + (0 if np.isnan(w2) else w2) if not (np.isnan(w1) and np.isnan(w2)) else np.nan
                    ng, co = g("Net Generation (MW) from Natural Gas"), g("Net Generation (MW) from Coal")
                    fossil_eia[i] = (0 if np.isnan(ng) else ng) + (0 if np.isnan(co) else co) if not (np.isnan(ng) and np.isnan(co)) else np.nan
    net_load = dem - sol_eia - wnd_eia
    ok = np.isfinite(net_load) & np.isfinite(fossil_eia)
    print(f"  EIA-930 ERCO Solar={np.nansum(sol_eia)/1e6:.2f} TWh vs OEDI clean={erco_cln.sum()/1e6:.2f} TWh (r={np.corrcoef(sol_eia[ok], erco_cln[ok])[0,1]:.5f})")
    print(f"  ERCOT Net Load min={np.nanmin(net_load):.0f} MW; during OEDI curt>=2000 MW ({int(((erco_pos>=2000)&ok).sum())} h): "
          f"median NetLoad={np.nanmedian(net_load[(erco_pos>=2000)&ok]):.0f} MW, Gas+Coal={np.nanmedian(fossil_eia[(erco_pos>=2000)&ok]):.0f} MW")
    print(f"  Sunrise ramp artifact (curt>0 rate): CST 06={100*erco_pos[hod==6].sum()/(erco_cln[hod==6].sum()+erco_pos[hod==6].sum()):.1f}%, "
          f"CST 07={100*erco_pos[hod==7].sum()/(erco_cln[hod==7].sum()+erco_pos[hod==7].sum()):.1f}%, "
          f"CST 12={100*erco_pos[hod==12].sum()/(erco_cln[hod==12].sum()+erco_pos[hod==12].sum()):.1f}% | "
          f"CST 08-15 days>=100 MW: {min(int((erco_pos[hod==h]>=100).sum()) for h in range(8,16))}-{max(int((erco_pos[hod==h]>=100).sum()) for h in range(8,16))}/365")

    tot_tx, n_tx, _ = read_campd([obs / "emissions-hourly-2025-tx.csv"], {})
    series_tx = {t + timedelta(hours=1): (v[0], None, v[1]) for t, v in tot_tx.items()}
    cems_tx = hourly(marginal_table(series_tx, 0, 0))
    lvls_tx = hourly(level_table(tot_tx))
    p_erco = np.array(load(args.cache, "ERCOT", 2025, "energy_cost_enduse"))
    srmer_erco = np.array(load(args.cache, "ERCOT", 2025, "srmer_co2e"))
    month_cst = np.array([(start_cst + timedelta(hours=i)).month for i in range(8760)])
    warm_cst = (month_cst >= 5) & (month_cst <= 9)

    rates_erco = {
        "Cambium SRMER": srmer_erco,
        "TX CEMS changes (fossil only)": cems_tx,
        "TX CEMS levels (fossil only)": lvls_tx,
    }
    for lbl, w in (
        ("OEDI solar curt>0 >= 10 MW (seas)", (erco_pos >= 10.0).astype(float)),
        ("OEDI solar curt>0 >= 100 MW (seas)", (erco_pos >= 100.0).astype(float)),
        ("OEDI solar curt>0 >= 500 MW (seas)", (erco_pos >= 500.0).astype(float)),
        ("OEDI solar curt>0 >= 1000 MW (seas)", (erco_pos >= 1000.0).astype(float)),
        ("OEDI solar curt>0 >= 2000 MW (seas)", (erco_pos >= 2000.0).astype(float)),
        ("OEDI solar net >= 500 MW (seas)", (erco_net >= 500.0).astype(float)),
        ("OEDI solar curt>0 wtd 100 MW (seas)", np.minimum(1.0, erco_pos / 100.0)),
        ("OEDI solar curt>0 wtd 1000 MW (seas)", np.minimum(1.0, erco_pos / 1000.0)),
    ):
        p = binned(w, warm_cst, hod)
        rates_erco[f"TX CEMS chg | {lbl}"] = cems_tx * (1.0 - p)
        rates_erco[f"TX CEMS lvl | {lbl}"] = lvls_tx * (1.0 - p)

    e0 = dispatch(base_p, p_erco, rates_erco)
    e1 = dispatch(plant_e, p_erco, rates_erco)
    eb = e0["model"].blocks["e"]
    add = np.clip(e1["x"][eb] - e0["x"][eb], 0.0, None)
    print(
        f"  Plant E on Cambium ERCOT 2025 ({n_tx} TX units; extra elec "
        f"{(e1['x'][eb].sum()/e0['x'][eb].sum()-1)*100:+.2f}%; added load CST 07-16 "
        f"{100*add[(hod>=7)&(hod<=16)].sum()/add.sum():.1f}%, CST 22-05 "
        f"{100*add[(hod>=22)|(hod<=5)].sum()/add.sum():.1f}%):"
    )
    for k in rates_erco:
        ref = sum(e0["ranges"][k]) / 2.0
        lo, hi = e1["ranges"][k]
        print(f"    {k:54s}: {(lo-ref)/ref*100:+6.2f}% to {(hi-ref)/ref*100:+6.2f}%")


if __name__ == "__main__":
    main()
