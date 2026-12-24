#!/usr/bin/env python3
"""How often is the same material grade ordered again?  See REORDER.md.

  python3 reorder.py                 # download pinned open files, print the screening tables
  python3 reorder.py --selftest      # check the gap arithmetic on a hand-worked example
  python3 reorder.py --log FILE.csv --date COL[,COL,COL] --grade COL[,COL] [--weight COL]
                     [--date-format %Y-%m-%d] [--out per_grade.csv]

The --log mode is for a dated order log. None of the open files screened here has both
an order date and a material grade, so no published result comes from that mode.
Standard library only. Deterministic. Raw data are never written into the repository.
"""
import argparse, bisect, collections, csv, datetime as dt, hashlib, io, json
import math, os, subprocess, sys, tempfile, urllib.error, urllib.request, zipfile

ZEN = "https://zenodo.org/api/records/{}/files/{}/content"
INPUTS = {
    # name: (URL, SHA-256, licence)
    "sme_week.tsv": (ZEN.format(23229885, "portf_norm_clean.tsv"),
        "79d8e05ae962c08dedbae0189950c7c464d4ffe4779d9b5e5ab48897e86699ab", "CC BY 4.0"),
    "coil_thesis.zip": (ZEN.format(14601246, "Dataset.zip"),
        "2c8e56014e0f4bb5977553357caa0a44bc9fa720f29580535717bb98b7ac0fd4", "CC BY 4.0"),
    "coil_slitting.zip": (ZEN.format(13918318, "Dataset.zip"),
        "e700d1f5abbfc7766e0611e5243ce76f3f0d9c92057f495a78936d6b52ee254f", "CC BY 4.0"),
    "furniture.zip": ("https://www.kaggle.com/api/v1/datasets/download/engamohammed/production-timing",
        "faca129aee76f76afef509d1fe48282f403f6c471f127ca1c472543adf30fa22", "CC0"),
}
# Published by Mendeley's public metadata API for dataset wynv6kmz4b (CC BY 4.0).
# The file itself was not retrieved: the site answered the script with a bot check.
ALU_SHA = "75e3eab529c91052d9778550a3fe0aab6abeedc91b26530541543199414f8f40"

DAYS_GAP = (1, 7, 30, 90)
DAYS_KEEP = (7, 30, 90, 180)


def fetch(name, cache):
    url, sha, _ = INPUTS[name]
    path = os.path.join(cache, name)
    if not os.path.exists(path):
        req = urllib.request.Request(url, headers={"User-Agent": "reorder-check/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                data = r.read()
        except urllib.error.URLError:     # some Python installs have no CA bundle
            data = subprocess.run(["curl", "-sSfL", "-m", "90", url], check=True,
                                  capture_output=True).stdout
        with open(path, "wb") as f:
            f.write(data)
    with open(path, "rb") as f:
        data = f.read()
    got = hashlib.sha256(data).hexdigest()
    if got != sha:
        sys.exit(f"{name}: SHA-256 {got} does not match the pinned value")
    return data


def percentile(sorted_values, q):
    """Nearest-rank percentile."""
    return sorted_values[max(0, math.ceil(q * len(sorted_values)) - 1)]


def analyse(events):
    """events: list of (date, grade, weight). 'Later order' means a later calendar day."""
    end = max(d for d, _, _ in events)
    days = collections.defaultdict(set)
    for d, g, _ in events:
        days[g].add(d.toordinal())
    days = {g: sorted(v) for g, v in days.items()}
    total = sum(w for _, _, w in events)
    rows = []
    for g in sorted(days):
        mine = [w for _, h, w in events if h == g]
        gaps = sorted(b - a for a, b in zip(days[g], days[g][1:]))
        row = {"grade": g, "orders": len(mine), "order_days": len(days[g]),
               "weight_share": sum(mine) / total}
        for label, q in (("gap_median", .5), ("gap_p75", .75), ("gap_p90", .9)):
            row[label] = percentile(gaps, q) if gaps else None
        rows.append(row)
    by_median = {d: sum(r["weight_share"] for r in rows
                        if r["gap_median"] is not None and r["gap_median"] <= d)
                 for d in DAYS_GAP}
    keep = {}
    for keep_days in DAYS_KEEP:
        hit = seen = 0.0
        for d, g, w in events:
            t = d.toordinal()
            if t + keep_days > end.toordinal():
                continue          # not enough follow-up to know the answer
            seen += w
            i = bisect.bisect_right(days[g], t)
            if i < len(days[g]) and days[g][i] - t <= keep_days:
                hit += w
        keep[keep_days] = (hit / seen if seen else None, seen / total)
    return rows, by_median, keep


def report(events, out=None):
    rows, by_median, keep = analyse(events)
    print(f"orders={len(events)} grades={len(rows)} "
          f"from={min(e[0] for e in events)} to={max(e[0] for e in events)}")
    print("grade,orders,order_days,weight_share,gap_median,gap_p75,gap_p90")
    for r in sorted(rows, key=lambda r: -r["weight_share"])[:40]:
        print(",".join("" if v is None else f"{v:.4f}" if isinstance(v, float) else str(v)
                       for v in r.values()))
    for d, s in by_median.items():
        print(f"share of weight in grades with median gap <= {d} d: {s:.1%}")
    for d, (s, cover) in keep.items():
        text = "no order has that much follow-up" if s is None else f"{s:.1%}"
        print(f"kept {d} d, same grade ordered again on a later day: {text} "
              f"(uses {cover:.0%} of weight)")
    print("A later order of the same grade is necessary for reuse, not sufficient: "
          "the piece must also fit.")
    if out:
        with open(out, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)


def read_log(args):
    with open(args.log, "rb") as f:
        data = f.read()
    sha = hashlib.sha256(data).hexdigest()
    print(f"SHA-256 {sha}" + ("  (matches Mendeley salesDataset.csv)" if sha == ALU_SHA else ""))
    events, skipped = [], 0
    reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig", "replace")))
    print("columns:", reader.fieldnames)
    date_cols, grade_cols = args.date.split(","), args.grade.split(",")
    for r in reader:
        try:
            if len(date_cols) == 3:       # year, month number, day
                day = dt.date(*(int(float(r[c])) for c in date_cols))
            else:
                day = dt.datetime.strptime(r[date_cols[0]].strip(), args.date_format).date()
            weight = float(r[args.weight]) if args.weight else 1.0
            if not (weight > 0 and math.isfinite(weight)):
                raise ValueError
        except (ValueError, TypeError, AttributeError):
            skipped += 1
            continue
        events.append((day, "|".join(r[c].strip().lower() for c in grade_cols), weight))
    print(f"skipped rows (bad date or non-positive weight): {skipped}")
    if not events:
        sys.exit("no usable rows")
    report(events, args.out)


def screen(cache):
    os.makedirs(cache, exist_ok=True)
    print("== One-week sheet-metal portfolio (Zenodo 23229885, CC BY 4.0)")
    lines = fetch("sme_week.tsv", cache).decode("utf-8-sig").splitlines()
    head = lines[0].lstrip("# ").split("\t")
    rows = [dict(zip(head, x.split("\t"))) for x in lines[1:] if x]
    cats = collections.Counter(r["SheetThicknessCategory"] for r in rows
                               if r["SheetThicknessCategory"] != "0")
    print("columns:", head)
    print(f"job lines={len(rows)} with a sheet thickness category={sum(cats.values())} "
          f"by category={dict(sorted(cats.items()))}")

    for name, label in (("coil_thesis.zip", "14601246"), ("coil_slitting.zip", "13918318")):
        with zipfile.ZipFile(io.BytesIO(fetch(name, cache))) as z:
            keys, files = set(), 0
            for n in z.namelist():
                if n.endswith(".json") and "solution" not in n:
                    files += 1
                    doc = json.loads(z.read(n))
                    for part in ("sOrders", "sCoils"):
                        for item in doc.get(part, []):
                            keys.update(item)
        dated = sorted(k for k in keys if "date" in k.lower() or "due" in k.lower())
        print(f"== Coil slitting (Zenodo {label}, CC BY 4.0): instances={files} "
              f"date-like fields={dated or 'none'}")

    print("== Furniture factory postings (Kaggle engamohammed/production-timing, CC0)")
    with zipfile.ZipFile(io.BytesIO(fetch("furniture.zip", cache))) as z:
        for n in sorted(z.namelist()):
            rows = list(csv.DictReader(io.StringIO(z.read(n).decode("utf-8-sig", "replace"))))
            days = [dt.datetime.strptime(r["Posting Date"], "%m/%d/%Y").date() for r in rows]
            print(f"{n}: rows={len(rows)} production orders="
                  f"{len({r['Order No.'] for r in rows})} from={min(days)} to={max(days)} "
                  f"item names={len({r['Item'].strip().lower() for r in rows})}")
            print("  columns:", [c.replace("\n", "") for c in rows[0]])


def selftest():
    d = lambda n: dt.date(2025, 1, 1) + dt.timedelta(days=n)
    # Grade a on days 0, 0, 3, 13; grade b on days 0 and 40. Log ends on day 40.
    ev = [(d(0), "a", 1), (d(0), "a", 1), (d(3), "a", 2), (d(13), "a", 1), (d(0), "b", 5)]
    ev.append((d(40), "b", 1))
    rows, _, keep = analyse(ev)
    assert [rows[0][k] for k in ("gap_median", "gap_p75", "gap_p90")] == [3, 10, 10]
    assert rows[1]["gap_median"] == 40
    # D=7: eligible weight 10 (all but day 40); hits are the two day-0 'a' orders.
    assert keep[7][0] == 2 / 10
    # D=30: only days 0..10 have follow-up (weight 9, not day 13); hits weigh 4.
    assert keep[30][0] == 4 / 9
    assert keep[90][0] is None
    print("selftest passed")


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--cache", default=os.path.join(tempfile.gettempdir(), "reorder-inputs"))
    p.add_argument("--selftest", action="store_true")
    p.add_argument("--log")
    p.add_argument("--date")
    p.add_argument("--date-format", default="%Y-%m-%d")
    p.add_argument("--grade")
    p.add_argument("--weight")
    p.add_argument("--out")
    a = p.parse_args()
    if a.selftest:
        selftest()
    elif a.log:
        if not (a.date and a.grade):
            p.error("--log needs --date and --grade")
        read_log(a)
    else:
        screen(a.cache)


if __name__ == "__main__":
    main()
