"""How much does one follow-up overflight without a plume confirm a repair?

Reanalyzes two public CARB documents from the June 2023 California airborne campaign:
  * Carbon Mapper's contractor report for CARB agreement 22RD001, Appendix B plume list
  * the appendix to CARB's 2020, 2021 and 2023 airborne summary report, Tables A1 and A2

Usage: python3 projects/methane-repairs/reflight.py CONTRACTOR_REPORT_PDF CARB_APPENDIX_PDF
Requires Poppler's pdftotext. No source coordinates are printed.
"""
import hashlib
import math
import re
import statistics
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from datetime import date
from html import unescape
from pathlib import Path

SHA = {"contractor": "a5a443920eb429eb5c71464a5661870072bc403813b954bffcb207fe093ab189",
       "appendix": "e41f92acf519915cf84ca44a6d340348414dd5d331edc958ff0d715641ef80be"}
PLUME = re.compile(
    r"^\s*GAO(\d{8})t\d{6}p\d{4}-[A-Z]\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+(.+?(?:\(\w+\))?)\s+Cat\s+(\d)\s+"
    r"(N/A|\d+\.\d\s+±\s+\d+\.\d)\s+\d+\.\d+\s+±\s+\d+\.\d+\s+\d+\s+±\s+\d+\s*$")
WORD = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="[\d.]+" yMax="[\d.]+">([^<]*)</word>')
DATE = re.compile(r"^(\d{1,2})/(\d{1,2})/(\d{4})$")
FIELDS = ("earliest", "notified", "inspected", "mitigated", "replied")
COLUMNS = {2021: (120, 320, 370, 430, 490), 2023: (110, 335, 390, 445, 495)}
ELK_HILLS = dict(lat=(35.05, 35.37), lon=(-119.70, -119.29))  # Elk Hills AOI plumes, Table 5
ELK_DAYS = ("20230612", "20230614", "20230627")


def pdftotext(pdf, *args):
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "out.txt"
        subprocess.run(["pdftotext", *args, str(pdf), str(out)], check=True, capture_output=True)
        return out.read_text(encoding="utf-8")


def check_sha(pdf, key):
    h = hashlib.sha256(Path(pdf).read_bytes()).hexdigest()
    print(f"{key}: sha256 {h}" + ("" if h == SHA[key] else "  (differs from the 13 Dec 2026 copy)"))


def dist_m(a, b):
    dy = (a["lat"] - b["lat"]) * 111_320
    dx = (a["lon"] - b["lon"]) * 111_320 * math.cos(math.radians((a["lat"] + b["lat"]) / 2))
    return math.hypot(dx, dy)


def sources(plumes, radius):
    """Single-linkage groups of plume origins within radius metres."""
    parent = list(range(len(plumes)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for i in range(len(plumes)):
        for j in range(i):
            if dist_m(plumes[i], plumes[j]) <= radius:
                parent[root(i)] = root(j)
    groups = defaultdict(list)
    for i, p in enumerate(plumes):
        groups[root(i)].append(p)
    return list(groups.values())


def plumes(text):
    out = []
    for line in text.splitlines():
        if "GAO2023" in line:
            m = PLUME.match(line)
            assert m, line
            day, lat, lon, sector, cat, q = m.groups()
            out.append(dict(day=day, lat=float(lat), lon=float(lon), sector=" ".join(sector.split()),
                            cat=int(cat), rate=None if q == "N/A" else float(q.split("±")[0])))
    return out


def incidents(html):
    rows = []
    for page in html.split("<page ")[1:]:
        words = [(float(x), float(y), unescape(t)) for x, y, t in WORD.findall(page)]
        dates = [w for w in words if DATE.match(w[2])]
        if not dates:
            continue
        year = int(DATE.match(dates[0][2]).group(3))
        lines = {}
        for x, y, t in words:
            lines.setdefault(next((k for k in lines if abs(k - y) < 2.5), y), []).append((x, t))
        row = None
        for y in sorted(lines):
            ws = sorted(lines[y])
            if ws[0][0] < 80 and ws[0][1].isdigit() and any(DATE.match(t) for _, t in ws):
                row = dict(year=year, id=int(ws[0][1]), text=[])
                rows.append(row)
                for x, t in ws[1:]:
                    if DATE.match(t):
                        m, d, yy = map(int, DATE.match(t).groups())
                        row[FIELDS[min(range(5), key=lambda i: abs(COLUMNS[year][i] - x))]] = date(yy, m, d)
                    else:
                        row["text"].append(t)
            elif row is not None and len(ws) <= 2 and not any(DATE.match(t) for _, t in ws):
                row["text"] += [t for _, t in ws]
    for r in rows:
        words = r.pop("text")
        r["plumes"] = int(words[0])
        rest = " ".join(words[1:])
        r["sector"] = "Oil & Gas" if rest.startswith("Oil & Gas") else "Landfills"
        r["type"] = {"type a": "A", "type b": "B", "type c": "C", "not found": "not found",
                     "did not respond": "no response"}[rest.split(r["sector"], 1)[1].strip().lower()]
    return rows


def median_range(v):
    return f"{statistics.median(v):g} ({min(v)} to {max(v)}), n={len(v)}"


def main(contractor_pdf, appendix_pdf):
    check_sha(contractor_pdf, "contractor")
    check_sha(appendix_pdf, "appendix")

    # 1. Plume list: totals as printed in the contractor report
    ps = plumes(pdftotext(contractor_pdf, "-layout"))
    print("\nplumes", len(ps), dict(Counter(p["sector"] for p in ps)))
    assert len(ps) == 325
    elk = [p for p in ps if ELK_HILLS["lat"][0] < p["lat"] < ELK_HILLS["lat"][1]
           and ELK_HILLS["lon"][0] < p["lon"] < ELK_HILLS["lon"][1] and p["sector"].startswith(("Oil", "Elec"))]
    print("Elk Hills plumes", len(elk), "by day", dict(sorted(Counter(p["day"] for p in elk).items())))
    assert len(elk) == 82 and {p["day"] for p in elk} == set(ELK_DAYS)

    # 2. Redetection before any notification: 12 and 14 June surveys
    print("\nElk Hills sources by clustering radius (Carbon Mapper reports 55)")
    for radius in (50, 100, 150, 200):
        ss = sources(elk, radius)
        seen = lambda s, d: any(p["day"] == d for p in s)
        a = [s for s in ss if seen(s, ELK_DAYS[0])]
        b = [s for s in ss if seen(s, ELK_DAYS[1])]
        both = [s for s in a if seen(s, ELK_DAYS[1])]
        pattern = Counter("".join("1" if seen(s, d) else "0" for d in ELK_DAYS) for s in ss)
        r = len(both) / len(a)
        print(f"  {radius:3d} m: {len(ss)} sources; seen 12 Jun {len(a)}, of these seen 14 Jun {len(both)} ({r:.0%}),"
              f" odds factor of one nondetection 1/(1-r) = {1 / (1 - r):.2f}; seen 14 Jun {len(b)};"
              f" seen both days {len(both)}, of these seen 27 Jun {sum(seen(s, ELK_DAYS[2]) for s in both)};"
              f" patterns {dict(sorted(pattern.items(), reverse=True))};"
              f" mean persistence {sum(k.count('1') * v for k, v in pattern.items()) / (3 * len(ss)):.2f}")
    a = [p for p in elk if p["day"] == ELK_DAYS[0]]
    b = [p for p in elk if p["day"] == ELK_DAYS[1]]
    print("  nearest 14 Jun plume to each 12 Jun plume, m:", sorted(round(min(dist_m(x, y) for y in b)) for x in a))
    ss = sources(elk, 150)
    for near in (2000, 1000):
        a = [s for s in ss if any(p["day"] == ELK_DAYS[0] for p in s)
             and any(dist_m(p, q) <= near for p in s for q in b if q not in s)]
        k = sum(any(p["day"] == ELK_DAYS[1] for p in s) for s in a)
        print(f"  150 m, only 12 Jun sources with another source's 14 Jun plume within {near} m: {k} of {len(a)} seen,"
              f" odds factor {1 / (1 - k / len(a)):.2f}")
    rate = lambda s: max([p["rate"] for p in s if p["day"] == ELK_DAYS[0] and p["rate"]] or [0]) or None
    redet = [rate(s) for s in ss if rate(s) and any(p["day"] == ELK_DAYS[1] for p in s)]
    lost = [rate(s) for s in ss if rate(s) and not any(p["day"] == ELK_DAYS[1] for p in s)]
    print(f"  12 Jun rate, kg/h: redetected median {statistics.median(redet):.0f} ({min(redet):.0f}-{max(redet):.0f}),"
          f" not redetected median {statistics.median(lost):.0f} ({min(lost):.0f}-{max(lost):.0f})")

    # 3. Incident tables
    rows = incidents(pdftotext(appendix_pdf, "-bbox"))
    print("\nincidences", dict(Counter(r["year"] for r in rows)))
    for y in (2021, 2023):
        for s in ("Oil & Gas", "Landfills"):
            c = Counter(r["type"] for r in rows if r["year"] == y and r["sector"] == s)
            print(f"  {y} {s:9s} {sum(c.values()):3d} {dict(sorted(c.items()))}")
    og23 = [r for r in rows if r["year"] == 2023 and r["sector"] == "Oil & Gas"]
    print("  first 2023 oil and gas notification", min(r["notified"] for r in og23))
    days = lambda rs, x, y, nonneg=False: [d for d in ((r[y] - r[x]).days for r in rs if x in r and y in r) if d >= 0 or not nonneg]
    for s in ("Oil & Gas", "Landfills"):
        g = [r for r in rows if r["sector"] == s]
        a_ = [r for r in g if r["type"] == "A"]
        print(f"  {s}: plume to notice {median_range(days(g, 'earliest', 'notified'))};"
              f" notice to inspection {median_range(days(g, 'notified', 'inspected', True))};"
              f" notice to reply {median_range(days(g, 'notified', 'replied'))};"
              f" Type A plume to mitigation {median_range(days(a_, 'earliest', 'mitigated'))}")
    for label, x, y in (("notified before earliest plume", "notified", "earliest"),
                        ("mitigated before notification", "mitigated", "notified"),
                        ("inspected before notification", "inspected", "notified"),
                        ("replied before mitigation", "replied", "mitigated")):
        bad = [(r["year"], r["id"], r["type"]) for r in rows if x in r and y in r and r[x] < r[y]]
        print(f"  {label}: {len(bad)} {bad}")
    a_ = [r for r in rows if r["type"] == "A"]
    dated = [r for r in a_ if "mitigated" in r]
    after = [r for r in dated if r["mitigated"] >= r["notified"]]
    last = {2021: date(2021, 11, 13), 2023: date(2023, 6, 28)}
    early = [r for r in after if r["mitigated"] < last[r["year"]]]
    print(f"  Type A {len(a_)}; dated mitigation {len(dated)}; on or after notification {len(after)};"
          f" before the campaign's last flight day {len(early)} ({dict(Counter(r['year'] for r in early))})")
    fig4 = [r["id"] for r in og23 if r["type"] == "A" and r["plumes"] == 2 and r["earliest"] == date(2023, 6, 12)
            and r["notified"] == date(2023, 6, 16) and r.get("inspected") == r.get("mitigated") == date(2023, 6, 20)]
    print("  rows matching the summary report's Figure 4 dates:", fig4)


if __name__ == "__main__":
    main(*sys.argv[1:3])
