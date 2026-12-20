"""Independent check of heapo_mv.py's decisive step on HEAPO's own monthly files.

Shares no code with heapo_mv.py. Uses calendar-month kWh taken, in order of preference, from the
provider-computed monthly files, from complete months of daily files, or from complete months of
complete (96/96) 15-minute UTC days; calendar months (partial months with >= 20 valid days enter with their own day count and HDD sum;
11 of 12 months required per year), and a monthly regression kWh_m = a * days_m + b * HDD_m fitted on
a reference year and used to predict a comparison year. For each single-visit non-PV treated household
with visit month m: PRE change = year [m-24, m-12) -> year [m-12, m); POST change = year [m-12, m) ->
year [m+1, m+13) (visit month dropped). Each change is netted against the median change of non-PV
controls with complete data in the same calendar months.
Run: python3 -P projects/building-energy/heapo_verify_monthly.py --heapo-dir PATH/heapo_data
"""
import argparse
import calendar
import csv
import os

import numpy as np
from scipy import stats


def rd(p):
    with open(p, newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


MIN_DAYS = 20  # a partial month enters with its own valid-day count and HDD sum


def mi(y, m):
    return (y - 2018) * 12 + (m - 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--heapo-dir", required=True)
    root = ap.parse_args().heapo_dir
    hh = {r["Household_ID"]: r for r in rd(os.path.join(root, "meta_data/households.csv"))}
    visits = {}
    for r in rd(os.path.join(root, "reports/protocols.csv")):
        if r["Household_ID"]:
            visits.setdefault(r["Household_ID"], []).append(r)
    hdd = {}
    days = {}
    dhdd = {}
    for fn in os.listdir(os.path.join(root, "weather_data/daily")):
        if fn.endswith(".csv"):
            for r in rd(os.path.join(root, "weather_data/daily", fn)):
                y, m = int(r["Timestamp"][:4]), int(r["Timestamp"][5:7])
                k = (r["Weather_ID"], mi(y, m))
                if r["HeatingDegree_SIA_daily"] != "":
                    dhdd[(r["Weather_ID"], r["Timestamp"][:10])] = float(r["HeatingDegree_SIA_daily"])
                    hdd[k] = hdd.get(k, 0.0) + float(r["HeatingDegree_SIA_daily"])
                    days[k] = days.get(k, 0) + 1
    kwh = {}
    pv = {h: hh[h]["Installation_HasPVSystem"] == "True" or any(v.get("Building_PVSystem_Available") == "True"
                                                                for v in visits.get(h, [])) for h in hh}
    for fn in os.listdir(os.path.join(root, "smart_meter_data/monthly")):
        hid = fn[:-4]
        ret = 0.0
        for r in rd(os.path.join(root, "smart_meter_data/monthly", fn)):
            y, m = int(r["Timestamp"][:4]), int(r["Timestamp"][5:7])
            k = mi(y, m)
            st = hh[hid]["Weather_ID"]
            nd = calendar.monthrange(y, m)[1]
            if r["kWh_received_Total"] != "" and days.get((st, k), 0) == nd:
                kwh[(hid, k)] = (float(r["kWh_received_Total"]), nd, hdd[(st, k)])
            if r["kWh_returned_Total"] not in ("", "0", "0.0"):
                ret += float(r["kWh_returned_Total"])
        pv[hid] = pv[hid] or ret > 0

    # fill months missing from the monthly files with complete months of daily, then 15-minute, data
    nfill = {"daily": 0, "15min": 0}
    for sub in ("daily", "15min"):
        base = os.path.join(root, "smart_meter_data", sub)
        if not os.path.isdir(base):
            continue
        for fn in os.listdir(base):
            hid = fn[:-4]
            if sub == "15min" and hh.get(hid, {}).get("Group") != "treatment":
                continue  # fill treated months only, whatever is extracted
            per_day = {}
            cnt = {}
            for r in rd(os.path.join(base, fn)):
                if r["kWh_received_Total"] == "":
                    continue
                d = r["Timestamp"][:10]
                per_day[d] = per_day.get(d, 0.0) + float(r["kWh_received_Total"])
                cnt[d] = cnt.get(d, 0) + 1
                if sub == "daily" and r.get("kWh_returned_Total", "") not in ("", "0", "0.0"):
                    pv[hid] = True
            need = 1 if sub == "daily" else 96
            months = {}
            st = hh[hid]["Weather_ID"]
            for d, v in per_day.items():
                if cnt[d] == need and (st, d) in dhdd:
                    k = mi(int(d[:4]), int(d[5:7]))
                    months.setdefault(k, []).append((v, dhdd[(st, d)]))
            for k, vals in months.items():
                if (hid, k) not in kwh and len(vals) >= MIN_DAYS:
                    kwh[(hid, k)] = (sum(v[0] for v in vals), len(vals), sum(v[1] for v in vals))
                    nfill[sub] += 1
    print(f"household-months from monthly files {len(kwh) - sum(nfill.values()):,}, filled from daily {nfill['daily']:,},"
          f" from 15-min {nfill['15min']:,}")

    def change(hid, ref, cmp_):
        """1 - actual/predicted for months cmp_, model fitted on months ref; None if any month missing."""
        rows = []
        for ms in (ref, cmp_):
            r = [kwh[(hid, k)] for k in ms if (hid, k) in kwh]
            if len(r) < 11:
                return None
            rows.append(np.array(r))
        A = rows[0][:, 1:]
        beta = np.linalg.lstsq(A, rows[0][:, 0], rcond=None)[0]
        pred = (rows[1][:, 1:] @ beta).sum()
        return 1 - rows[1][:, 0].sum() / pred if pred > 0 and rows[0][:, 0].sum() > 0 else None

    ctrl = [h for h in hh if hh[h]["Group"] == "control" and not pv.get(h, True)]
    out = {"pre": {}, "post": {}}
    for hid, vs in visits.items():
        if len(vs) != 1 or not vs[0]["Visit_Date"] or pv.get(hid, True):
            continue
        vd = vs[0]["Visit_Date"]
        m = mi(int(vd[:4]), int(vd[5:7]))
        spans = {"pre": (range(m - 24, m - 12), range(m - 12, m)), "post": (range(m - 12, m), range(m + 1, m + 13))}
        for lab, (ref, cmp_) in spans.items():
            x = change(hid, ref, cmp_)
            if x is None:
                continue
            cx = [c for c in (change(h, ref, cmp_) for h in ctrl) if c is not None]
            if len(cx) >= 30:
                out[lab][hid] = (x, x - np.median(cx), len(cx), np.median(cx))
    for lab in ("pre", "post"):
        v = np.array([o[1] for o in out[lab].values()])
        raw = np.array([o[0] for o in out[lab].values()])
        cm = np.array([o[3] for o in out[lab].values()])
        print(f"{lab.upper():5s} n={len(v):3d}  raw median {np.median(raw):+.1%}  control median {np.median(cm):+.1%}"
              f"  net median {np.median(v):+.1%}  mean {v.mean():+.1%}  Wilcoxon p(2s) {stats.wilcoxon(v).pvalue:.4f}"
              f"  controls per household median {int(np.median([o[2] for o in out[lab].values()]))}")
    common = sorted(set(out["pre"]) & set(out["post"]))
    d = np.array([out["post"][k][1] - out["pre"][k][1] for k in common])
    a = np.array([out["pre"][k][1] for k in common])
    b = np.array([out["post"][k][1] for k in common])
    print(f"PAIRED n={len(d)}  post - pre net median {np.median(d):+.1%}  mean {d.mean():+.1%}  Wilcoxon p(2s) "
          f"{stats.wilcoxon(d).pvalue:.4f}; pre net median {np.median(a):+.1%}, post net median {np.median(b):+.1%};"
          f" Spearman(pre, post) {stats.spearmanr(a, b)[0]:+.2f}")


if __name__ == "__main__":
    main()
