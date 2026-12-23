"""Check public dairy milestones against Tanager coverage. See DAIRY_TIMING.md."""

import argparse
import csv
import hashlib
import re
import subprocess
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

from dairy_digesters import load_passes, read_xlsx

HERE = Path(__file__).resolve().parent
PASSES = HERE / "dairy_passes.csv"
HASHES = {
    "CADD.xlsx": "2ae991356205c7b5795f2982af3349bde1781e706fbd3c7abb728a01ca2bf09e",
    "pathways.xlsx": "d8eb25772d7873cc4d1bab57919536f2056fa5786a1875ba39caf0034042fe95",
    "projects.pdf": "fe7db24465b9f53c10208e53835e431823f85eb65fb4a2e8911536e01c4636b9",
}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def cohort():
    require(
        hashlib.sha256(PASSES.read_bytes()).hexdigest()
        == "2a9a97fcad5813c812741c6b87fabf8446b5991880e2c53baa980634d77d226d",
        "pass snapshot",
    )
    with PASSES.open(newline="") as f:
        raw = {(r["caddid"], r["date"]): r for r in csv.DictReader(f)}
    out = load_passes(PASSES, 1000, 25)
    for r in out:
        s = raw[r["cid"], str(r["day"])]
        r.update(
            county=s["county"],
            cloud=s["cloud_pct"],
            cert=s["lcfs_first_cert"],
            path=s["lcfs_pathway"],
            op=s["digester_op_year"],
            source=s["digester_source"],
        )
    require(len(raw) == 3223 and len(out) == 1240 and sum(r["hit"] for r in out) == 44, "cohort")
    return out


def lcfs(path):
    # Sheet 2 has a last-updated line above its actual header.
    with zipfile.ZipFile(path) as z:
        ss = [
            "".join(v.text or "" for v in cell.findall(".//{*}t"))
            for cell in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("{*}si")
        ]
        sheet = ET.fromstring(z.read("xl/worksheets/sheet2.xml"))
    paths = {}
    for row in sheet.findall(".//{*}row"):
        values = {}
        for c in row.findall("{*}c"):
            v = c.findtext("{*}v")
            if v:
                values[c.get("r").rstrip("0123456789")] = ss[int(v)] if c.get("t") == "s" else v
        if not values.get("F", "").startswith("Dairy") or values.get("E") != "California":
            continue
        stamp = date(1899, 12, 30) + timedelta(days=int(values["L"]))
        paths[values["A"]] = (str(stamp), values["Q"])
    return paths


def originals(folder, passes, milestones, candidates):
    for name, digest in HASHES.items():
        require(
            hashlib.sha256((folder / name).read_bytes()).hexdigest() == digest, f"version of {name}"
        )
    book = read_xlsx(folder / "CADD.xlsx")
    sites = {r["CADDID"]: r for r in book["Facility General Information"]}
    grant = {
        r["CADDID"]: int(float(r["OperationalYear"]))
        for r in book["Anaerobic Digesters"]
        if r["DataSource"] == "DDRDP" and r["OperationalYear"]
    }
    certs = lcfs(folder / "pathways.xlsx")
    pdf = subprocess.check_output(
        ["pdftotext", "-layout", str(folder / "projects.pdf"), "-"], text=True
    )
    pages = [[" ".join(line.split()) for line in page.splitlines()] for page in pdf.split("\f")]
    require("Updated 10/15/2026" in pages[0], "report date")
    disagree = set()
    for cid, visits in candidates.items():
        v = visits[0]
        d, desc = certs[v["path"]]
        require(d == v["cert"], cid)
        city = sites[cid]["City"].lower()
        if f"in {city}, ca" not in desc.lower():
            disagree.add(cid)
    require(disagree == {"11474", "11686"}, "city mismatch")
    for r in milestones:
        cid = r["caddid"]
        site = sites[cid]
        require(all(grant[cid] == int(v["op"]) for v in passes[cid]), "CADD year")
        if not r["row"]:
            continue
        page = pages[int(r["page"]) - 1]
        # Count project lines beginning with an award year, starting at one.
        projects = [line for line in page if re.match(r"^20[12][0-9] ", line)]
        row = projects[int(r["row"]) - 1]
        d = date.fromisoformat(r["cdfa_completion"])
        require(row.endswith(f" {d.month}/{d.day}/{d.year}"), f"CDFA date {cid}")
        if r["comparison"] == "include":
            place = site["City"] + " " + site["County"]
            require("100%" in row and place.lower() in row.lower(), f"county and city {cid}")
        if r["pathway"]:
            stamp, desc = certs[r["pathway"]]
            require(
                stamp == r["certified"] and f"in {site['City']}, ca".lower() in desc.lower(), cid
            )
    print("Matched original reports. Two candidate cities differ.", sorted(disagree))


def sides(visits, stamp):
    earlier = [v for v in visits if str(v["day"]) < stamp]
    later = [v for v in visits if str(v["day"]) > stamp]
    require(len(visits) == len(earlier) + len(later), "same-day comparison")
    return earlier, later


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--originals", type=Path)
    args = parser.parse_args()
    data = cohort()
    both_fields = [r for r in data if r["hit"] and r["q"] > 0 and r["pod50"] is not None]
    below = sum(r["q"] < r["pod50"] for r in both_fields)
    missing = sum(r["group"] == "digester" and r["pod50"] is None for r in data)
    require((below, len(both_fields), missing) == (11, 24, 137), "reported detection rates")
    print(
        "Quantified pass rates below POD50",
        below,
        "of",
        len(both_fields),
        "and missing POD50 in the digester group",
        missing,
    )
    by_site = defaultdict(list)
    for v in data:
        by_site[v["cid"]].append(v)

    def some(predicate):
        return {cid: vs for cid, vs in by_site.items() if predicate(vs[0])}

    candidates = some(lambda v: v["group"] == "none" and v["cert"] >= "2026-07-01")
    paths = {vs[0]["path"] for vs in candidates.values()}
    pre, post = [], []
    both = []
    for cid, vs in candidates.items():
        a, b = sides(vs, vs[0]["cert"])
        pre.extend(a)
        post.extend(b)
        if a and b:
            both.append(cid)
    require(
        (len(candidates), len(paths), len(pre), len(post)) == (13, 12, 20, 6), "candidate count"
    )
    require(
        sorted(both) == ["10519", "10666", "10726", "10772"]
        and not any(v["hit"] for v in pre + post),
        "cert passes",
    )
    print(
        "LCFS candidates, pathways, before, after, both",
        len(candidates),
        len(paths),
        len(pre),
        len(post),
        both,
    )
    print(
        "Passes both sides",
        sum(len(candidates[k]) for k in both),
        "after dates",
        sorted(Counter(str(v["day"]) for v in post).items()),
    )

    with (HERE / "dairy_milestones.csv").open() as f:
        milestones = list(csv.DictReader(f))
    recent = some(lambda v: v["group"] == "later")
    multi = {cid for cid, vs in recent.items() if len(vs) >= 2}
    require(
        len(recent) == 36
        and len(multi) == len(milestones) == 14
        and multi == {m["caddid"] for m in milestones},
        "coverage",
    )
    if args.originals:
        originals(args.originals, by_site, milestones, candidates)
    delays = []
    between = 0
    paired = []
    replaced = 0
    for r in milestones:
        if r["comparison"] != "include":
            continue
        cid, stamp = r["caddid"], r["cdfa_completion"]
        vs = recent[cid]
        a, b = sides(vs, stamp)
        replaced += int(stamp[:4] != vs[0]["op"])
        if a and b:
            paired.append(cid)
            require(vs[0]["county"] == "Kings" and len(a) == len(b) == 1, "county")
        if r["certified"]:
            days = (date.fromisoformat(r["certified"]) - date.fromisoformat(stamp)).days
            delays.append(days)
            between += sum(str(t["day"]) < r["certified"] for t in b)
        print(cid, stamp, len(a), len(b), sum(v["hit"] for v in vs))
    print("Changed years", replaced, "delays (days)", sorted(delays), "passes in gap", between)
    require(
        (replaced, len(delays), min(delays), max(delays), between) == (6, 7, 652, 743, 7),
        "milestone mismatch",
    )
    require(sorted(paired) == ["10080", "10267", "10608", "11675"], "paired sites")
    days = {"2024-10-15", "2026-11-06"}
    balanced = defaultdict(list)
    for cid, visits in by_site.items():
        common = [v for v in visits if str(v["day"]) in days and v["county"] == "Kings"]
        if len(common) == 2:
            for v in common:
                expected = (None, "0.0") if str(v["day"]) == min(days) else (120.0, "3.0")
                require((v["pod50"], v["cloud"]) == expected, "scene fields")
            balanced[visits[0]["group"]].append(cid)
            require(not any(v["hit"] for v in common), "detected")
    counts = {g: len(cids) for g, cids in balanced.items()}
    require(
        counts == {"none": 13, "digester": 3, "later": 4} and sorted(balanced["later"]) == paired,
        "Kings balance",
    )
    print("Kings County on both dates", counts, "no detections")


if __name__ == "__main__":
    main()
