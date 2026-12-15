"""Test circuit-load dynamic scarcity adders on real PG&E California distribution feeders.

Extends sce_design.py's system-net-load scarcity-adder tests to actual distribution circuit
load profiles from PG&E's public Grid Resource Integration Portal (GRIP) ArcGIS FeatureServer
(DRPComplianceRelProd, Tables 35 FeederDetail_lica and 23 FeederLoadProfile, 2,179 complete
unredacted feeders, each with 12-month x 24-hour High and Low kW profiles).

Tests three revenue-neutral allocations of PG&E B-20's annual demand-charge revenue
($257,360/yr on a constant 0.4 MW baseline, as in pge_tariff.py) layered on top of CAISO
2025 NP15 day-ahead energy prices:
  1. Top-200 circuit load hours (top 7 of 288 MonthHour slots, ~211-217 hrs/yr, matching
     PG&E Advice Letter 6495-E-A for Valley Clean Energy's AgFIT dynamic rate pilot);
  2. Broad-threshold quadratic (proportional to max(0, load - 0.80 * peak)^2);
  3. Whole-curve quadratic (proportional to max(0, load)^2 across all 8,760 hours, matching
     SCE's whole-curve capacity allocation applied to circuit load instead of system net load).

Key finding across all 2,179 PG&E feeders:
  * Dedicated Commercial/Industrial feeders (63 feeders, <50% residential, >=20 C&I customers)
    peak predominantly at midday (58.7% peak in hours 09-15; 59.0% of top-7 MonthHours in
    09-15), whereas 96.4% of Residential (94.8% evening + 1.6% overnight), 94.8% of Agricultural
    (86.7% with reverse solar flow) and 97.4% of Yolo County (VCE pilot area) feeders peak in
    the evening or night.
  * The Top-200 scarcity adder preserves the curtailment-aware CO2 decrease on EVERY tested
    Yolo/VCE (38/38), Agricultural (173/173) and C&I (63/63) feeder (0/265 unique feeders;
    -3.3% to -5.4% on CEMS changes), because ~211-271 scarcity hours leave ~97% of the year
    governed by NP15 midday wholesale prices.
  * By contrast, whole-curve or broad-threshold (>80% peak) circuit-load pricing flips
    daytime-peaking C&I feeders to CO2 increases (up to +7.1% under Quad>80% and +11.1%
    under FullQuad on C&I feeders, and +12.5% on a spring-midday-peaking Ag feeder), while
    deepening reductions on solar-heavy agricultural feeders (-6.5% to -8.1%).

Run from the repository root (uses local cache if present, or queries PG&E's public ArcGIS API):
    python3 projects/industrial-heat/marginal/pge_circuits.py --obs /tmp/obs
"""
import argparse
import csv
import json
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cambium_test import plants  # noqa: E402
from caiso_curtail import PST, shares  # noqa: E402
from cems_mef import level_table, read_campd  # noqa: E402
from fetch_cambium import context  # noqa: E402
from observed_dispatch import prices as hub_prices  # noqa: E402
from observed_mef import hourly, marginal_table  # noqa: E402
from storage import Model, dispatch, replace  # noqa: E402

PGE_API = "https://services2.arcgis.com/mJaJSax0KPHoCNB6/arcgis/rest/services/DRPComplianceRelProd/FeatureServer"
DEM_REV = 257360.0  # PG&E B-20 annual demand charges on flat 0.4 MW (pge_tariff.py)
BASE_MW = 0.4
PT = ZoneInfo("America/Los_Angeles")
YOLO_SUBS = ("WOODLAND", "DAVIS", "CAPAY", "KNIGHTS LANDING", "PLAINFIELD", "WINTERS", "ESPARTO", "ZAMORA", "MADISON", "DEEPWATER")


def arcgis_get(url, params):
    full = url + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(full, timeout=45, context=context()) as r:
        return json.loads(r.read().decode("utf-8"))


def ensure_pge_data(pge_dir):
    pge_dir.mkdir(parents=True, exist_ok=True)
    detail_path = pge_dir / "feeder_detail.json"
    prof_path = pge_dir / "feeder_profiles.csv"
    if not detail_path.exists():
        meta, off = [], 0
        while True:
            r = arcgis_get(
                f"{PGE_API}/35/query",
                {
                    "where": "1=1",
                    "outFields": "FeederID,Feeder_Name,Substation,Division,peak_load_mw,Load_Profile_Redaction,ResCust,ComCust,IndCust,AgrCust,OthCust,Existing_DG,Nominal_Voltage",
                    "resultOffset": off,
                    "resultRecordCount": 2000,
                    "f": "json",
                },
            )
            feats = r.get("features", [])
            meta.extend(f["attributes"] for f in feats)
            if not r.get("exceededTransferLimit") or not feats:
                break
            off += len(feats)
        detail_path.write_text(json.dumps(meta))

    if not prof_path.exists():
        st = arcgis_get(
            f"{PGE_API}/23/query",
            {
                "where": "1=1",
                "outStatistics": '[{"statisticType":"min","onStatisticField":"OBJECTID","outStatisticFieldName":"mn"},{"statisticType":"max","onStatisticField":"OBJECTID","outStatisticFieldName":"mx"}]',
                "f": "json",
            },
        )["features"][0]["attributes"]
        mn, mx = int(st["mn"]), int(st["mx"])
        ranges = [(s, min(s + 1999, mx)) for s in range(mn, mx + 1, 2000)]

        def chunk(ab):
            a, b = ab
            out, off = [], 0
            while True:
                r = arcgis_get(
                    f"{PGE_API}/23/query",
                    {
                        "where": f"OBJECTID >= {a} AND OBJECTID <= {b}",
                        "outFields": "FeederID,MonthHour,Low,High",
                        "resultOffset": off,
                        "resultRecordCount": 2000,
                        "f": "json",
                    },
                )
                feats = r.get("features", [])
                for f in feats:
                    x = f["attributes"]
                    out.append((x["FeederID"], x["MonthHour"], x["Low"], x["High"]))
                if not r.get("exceededTransferLimit") or not feats:
                    break
                off += len(feats)
            return out

        rows = []
        with ThreadPoolExecutor(max_workers=12) as ex:
            for ch in ex.map(chunk, ranges):
                rows.extend(ch)
        with open(prof_path, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["FeederID", "MonthHour", "Low", "High"])
            w.writerows(rows)
    return detail_path, prof_path


def load_feeders(detail_path, prof_path):
    meta = {(str(m["FeederID"]).lstrip("0") or "0"): m for m in json.loads(detail_path.read_text())}
    high, low = {}, {}
    with open(prof_path, newline="") as f:
        for r in csv.DictReader(f):
            fid = str(r["FeederID"]).lstrip("0") or "0"
            mh = r["MonthHour"]
            mo, hr = int(mh[:2]) - 1, int(mh[3:])
            if fid not in high:
                high[fid] = np.full((12, 24), np.nan)
                low[fid] = np.full((12, 24), np.nan)
            if r["High"]:
                high[fid][mo, hr] = float(r["High"])
            if r["Low"]:
                low[fid][mo, hr] = float(r["Low"])
    valid = [fid for fid, arr in high.items() if np.isfinite(arr).all() and arr.max() > 0]
    return meta, high, low, valid


def classify(fid, m):
    res = m.get("ResCust") or 0
    com = m.get("ComCust") or 0
    ind = m.get("IndCust") or 0
    agr = m.get("AgrCust") or 0
    tot = max(1, res + com + ind + agr + (m.get("OthCust") or 0))
    if agr >= 50 and agr / tot >= 0.15:
        return "Agricultural"
    if (ind + com) >= 20 and res / tot < 0.50:
        return "Commercial/Industrial"
    if res / tot >= 0.80:
        return "Residential"
    return "Mixed"


def is_yolo(m):
    sub = (m.get("Substation") or "").upper()
    return any(w in sub for w in YOLO_SUBS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--obs", required=True, help="directory with CA CEMS, CAISO curtailment, caiso_hubs_2025.csv, pge_feeders/")
    args = ap.parse_args()
    obs = Path(args.obs)

    detail_path, prof_path = ensure_pge_data(obs / "pge_feeders")
    meta, high, low, valid = load_feeders(detail_path, prof_path)

    # 1. Census of all complete PG&E feeders
    recs = []
    for fid in valid:
        h = high[fid]
        lo = low[fid]
        m = meta.get(fid, {})
        flat = h.ravel()
        top7 = np.argsort(-flat)[:7]
        top_hrs = [int(idx % 24) for idx in top7]
        top_mos = [int(idx // 24) + 1 for idx in top7]
        pk_mo, pk_hr = divmod(int(np.argmax(flat)), 24)
        recs.append(
            dict(
                fid=fid,
                name=m.get("Feeder_Name", ""),
                cat=classify(fid, m),
                yolo=is_yolo(m),
                pk_mo=pk_mo + 1,
                pk_hr=pk_hr,
                mid_sh=sum(1 for x in top_hrs if 9 <= x <= 15) / 7.0,
                eve_sh=sum(1 for x in top_hrs if 16 <= x <= 22) / 7.0,
                ngt_sh=sum(1 for x in top_hrs if x <= 8 or x == 23) / 7.0,
                spr_mid=sum(1 for mo, x in zip(top_mos, top_hrs) if mo in (3, 4, 5) and 9 <= x <= 15) / 7.0,
                rev=bool(np.isfinite(lo).any() and np.nanmin(lo) < 0.0),
            )
        )

    print(f"=== 1. PG&E GRIP Feeder Peak-Hour Census ({len(recs)} unredacted complete feeders) ===")
    print(f"  {'Category':24s} | {'N':4s} | {'Pk 9-15':7s} | {'Pk 16-22':8s} | {'Pk 23-8':7s} | {'top7 mid':8s} | {'top7 eve':8s} | {'RevFlow':7s}")
    for lbl, sub in (
        ("All feeders", recs),
        ("Residential", [r for r in recs if r["cat"] == "Residential"]),
        ("Commercial/Industrial", [r for r in recs if r["cat"] == "Commercial/Industrial"]),
        ("Agricultural", [r for r in recs if r["cat"] == "Agricultural"]),
        ("Mixed", [r for r in recs if r["cat"] == "Mixed"]),
        ("Yolo County (VCE area)", [r for r in recs if r["yolo"]]),
    ):
        n = len(sub)
        p_m = 100 * sum(9 <= r["pk_hr"] <= 15 for r in sub) / n
        p_e = 100 * sum(16 <= r["pk_hr"] <= 22 for r in sub) / n
        p_n = 100 * sum(r["pk_hr"] <= 8 or r["pk_hr"] == 23 for r in sub) / n
        t_m = 100 * np.mean([r["mid_sh"] for r in sub])
        t_e = 100 * np.mean([r["eve_sh"] for r in sub])
        rev = 100 * sum(r["rev"] for r in sub) / n
        print(f"  {lbl:24s} | {n:4d} | {p_m:6.1f}% | {p_e:7.1f}% | {p_n:6.1f}% | {t_m:7.1f}% | {t_e:7.1f}% | {rev:6.1f}%")

    # 2. Load CA CEMS 2025, CAISO 2025 System curtailment, and NP15 2025 DA prices
    tot_ca, n_ca, _ = read_campd([obs / "emissions-hourly-2025-ca.csv"], {})
    series_ca = {t + timedelta(hours=1): (v[0], None, v[1]) for t, v in tot_ca.items()}
    cems_ca = hourly(marginal_table(series_ca, 0, 0))
    lvls_ca = hourly(level_table(tot_ca))
    sh, _ = shares(obs / "production-and-curtailments-data-june-december-2025.xlsx")
    sys_sh = sh["System"]
    np15 = hub_prices(obs / "caiso_hubs_2025.csv", "TH_NP15_GEN-APND", 2025, 0)
    rates = {"chg": cems_ca * (1.0 - sys_sh), "lvl": lvls_ca * (1.0 - sys_sh)}

    start = datetime(2025, 1, 1, tzinfo=PST)
    cal_mo = np.array([(start + timedelta(hours=i)).month - 1 for i in range(8760)])
    cal_hr = np.arange(8760) % 24
    pt_dt = [(start + timedelta(hours=i)).astimezone(PT) for i in range(8760)]
    pt_mo = np.array([dt.month - 1 for dt in pt_dt])
    pt_hr = np.array([dt.hour for dt in pt_dt])

    def adder(prof, mode="top200", use_pt=True):
        mo, hr = (pt_mo, pt_hr) if use_pt else (cal_mo, cal_hr)
        ld = prof[mo, hr]
        if mode == "top200":
            thr = np.sort(prof.ravel())[-7]
            w = (ld >= thr).astype(float)
        elif mode == "quad80":
            w = np.maximum(0.0, ld - 0.80 * prof.max()) ** 2
            if w.sum() == 0:
                w = np.maximum(0.0, ld) ** 2
        elif mode == "fullquad":
            w = np.maximum(0.0, ld) ** 2
        else:
            raise ValueError(mode)
        add = w * (DEM_REV / (BASE_MW * w.sum()))
        assert abs(add.sum() * BASE_MW - DEM_REV) < 1e-6
        return add

    plant_e = plants(2025, 5.0)["E"]
    plant_16 = replace(plant_e, import_cap=1.6, charge=3.0)
    base_p = replace(plant_e, store=0.0)
    off = dispatch(base_p, np15, rates)
    ref_c = sum(off["ranges"]["chg"]) / 2.0
    ref_l = sum(off["ranges"]["lvl"]) / 2.0
    on_eonly = dispatch(plant_e, np15, rates)
    on_eonly16 = dispatch(plant_16, np15, rates)

    def fmt_rng(res):
        lc, hc = res["ranges"]["chg"]
        ll, hl = res["ranges"]["lvl"]
        return f"{(lc-ref_c)/ref_c*100:+5.2f}..{(hc-ref_c)/ref_c*100:+5.2f}% / {(ll-ref_l)/ref_l*100:+5.2f}..{(hl-ref_l)/ref_l*100:+5.2f}%"

    print(f"\n=== 2. Certified-Range Benchmark on 12 Representative PG&E Feeders ({n_ca} CA units) ===")
    print(f"  NP15 energy-only 0.8 MW: {fmt_rng(on_eonly)} | 1.6 MW: {fmt_rng(on_eonly16)}")
    named = [
        ("62721102", "KNIGHTS LANDING 1102 (Yolo Ag, eve pk)"),
        ("102111101", "CAPAY 1101 (Yolo Ag, eve/ngt pk)"),
        ("63191107", "ZAMORA 1107 (Yolo Ag, 7am pk)"),
        ("63172101", "MADISON 2101 (Yolo Ag, eve pk)"),
        ("252421102", "DAIRYLAND 1102 (Yosemite Ag, ngt pk)"),
        ("12232105", "NEWARK 21KV 2105 (Bay Area Ind, 12-16 pk)"),
        ("24031106", "BELMONT 1106 (Peninsula C&I, spr mid pk)"),
        ("22571110", "EAST GRAND 1110 (Peninsula C&I, spr mid pk)"),
        ("22571107", "EAST GRAND 1107 (Peninsula C&I, Sep mid pk)"),
        ("63621105", "DEEPWATER 1105 (West Sac C&I, Oct 15 pk)"),
        ("83801107", "TRIMBLE 1107 (San Jose C&I, Sep 13 pk)"),
        ("182811104", "SISQUOC 1104 (Central Coast Ag, May 12 pk)"),
    ]
    print(f"  {'Feeder':44s} | {'Top-200 (0.8 MW chg/lvl)':25s} | {'Top-200 PST':12s} | {'Quad>80%':14s} | {'FullQuad':14s} | {'Top-200 1.6MW':14s}")
    for fid, lbl in named:
        prof = high[fid]
        r_top = dispatch(plant_e, np15 + adder(prof, "top200", True), rates)
        r_pst = dispatch(plant_e, np15 + adder(prof, "top200", False), rates)
        r_q80 = dispatch(plant_e, np15 + adder(prof, "quad80", True), rates)
        r_fq = dispatch(plant_e, np15 + adder(prof, "fullquad", True), rates)
        r_16 = dispatch(plant_16, np15 + adder(prof, "top200", True), rates)
        def mid2(r):
            c = (sum(r["ranges"]["chg"]) / 2.0 / ref_c - 1.0) * 100.0
            l = (sum(r["ranges"]["lvl"]) / 2.0 / ref_l - 1.0) * 100.0
            return f"{c:+5.2f}/{l:+5.2f}%"
        print(f"  {lbl:44s} | {mid2(r_top):25s} | {mid2(r_pst):12s} | {mid2(r_q80):14s} | {mid2(r_fq):14s} | {mid2(r_16):14s}")

    # 3. Full-category sweeps reusing one LP Model instance (fast & certified via Model.solve!)
    print("\n=== 3. Full-Category Sweeps (0.8 MW Plant E, NP15 + $257,360/yr Circuit Scarcity Adder) ===")
    mdl = Model(plant_e, 8760)
    eb = mdl.blocks["e"]
    r_chg, r_lvl = rates["chg"], rates["lvl"]

    def solve_one(prof, mode):
        x, cert = mdl.solve(mdl.cost_vector(np15 + adder(prof, mode, True)))
        assert cert["resid_eq"] < 1e-7 and cert["resid_box"] < 1e-7
        ev = x[eb]
        return (ev @ r_chg / ref_c - 1.0) * 100.0, (ev @ r_lvl / ref_l - 1.0) * 100.0

    groups = [
        ("Yolo County (VCE area)", [r["fid"] for r in recs if r["yolo"]]),
        ("Commercial/Industrial (dedicated)", [r["fid"] for r in recs if r["cat"] == "Commercial/Industrial"]),
        ("Agricultural", [r["fid"] for r in recs if r["cat"] == "Agricultural"]),
    ]
    for gname, fids in groups:
        print(f"  {gname} (n={len(fids)}):")
        for mode, mlbl in (("top200", "Top-200 "), ("quad80", "Quad>80%"), ("fullquad", "FullQuad")):
            res_list = [solve_one(high[fid], mode) for fid in fids]
            ct = np.array([v[0] for v in res_list])
            lt = np.array([v[1] for v in res_list])
            print(
                f"    {mlbl}: CEMS chg med={np.median(ct):+6.2f}% [min={ct.min():+6.2f}%, p10={np.percentile(ct,10):+6.2f}%, "
                f"p90={np.percentile(ct,90):+6.2f}%, max={ct.max():+6.2f}%] | >0%: {int((ct>0).sum()):2d}/{len(ct)} "
                f"(lvl >0%: {int((lt>0).sum()):2d}/{len(lt)})"
            )
    uniq_fids = sorted({fid for _, fids in groups for fid in fids})
    print(f"  Unique tested feeders across Yolo + C&I + Ag: {len(uniq_fids)}")


if __name__ == "__main__":
    main()
