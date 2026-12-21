"""Maules Creek. Check campaign support and value of the deepest gas band.

Usage: python3 maules.py coal.pdf response.pdf
Files are 7 April 2025 CoalBed Attachment 9 and the associated submissions report.
Python 3.11+ and pypdf (tested with 6.16.2). Aggregate output only.
"""
import argparse
import csv
import hashlib
from itertools import groupby
import logging
from collections import Counter
from decimal import Decimal
from pathlib import Path
from statistics import mean
from pypdf import PdfReader

COAL = "683ea9671c5589765743dddb5b2fda62a79fcbc861f6e17a7980c66a8b276aec"
RESPONSE = "d8f42087e542ecae6139eb017a21f834486210241651973e905d619cea53cff3"
MAP_IDS = {"MAC257", "MAC252R", "MAC268", "MAC3070C", "MAC3074C", "MAC3075C", "MAC3276C"}


def load(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected PDF, expected SHA-256 {digest}")
    return PdfReader(path)


def markers(page, y_zero, y_max):
    """Figures 8 and 9. Read each filled vector circle once, ignoring outlines and legend."""
    operations = page.get_contents().operations
    result = []
    series = {237: "GeoGAS", 68: "2020", 165: "2024"}  # red channel of the three series
    red = None
    for i, (coords, op) in enumerate(operations):
        if op == b"sc":
            red = round(255 * coords[0])
        if red not in series or op != b"m":
            continue
        shape = [operator for _, operator in operations[i+1:i+7]]
        if shape != [b"c"]*4 + [b"h", b"f"]:
            continue
        # A circle starts at its right edge, first Bezier curve ends at bottom.
        x, y = float(operations[i+1][0][-2]), float(coords[1])
        if x > 424:  # legend outside plot
            continue
        depth = (x - 128.6484) / (3745761 / 12700) * 400
        value = (y - y_zero) / (3530069 / 12700) * y_max
        result.append((series[red], depth, value))
    assert Counter(a for a, _, _ in result) == {"GeoGAS": 30, "2020": 123, "2024": 40}
    return result


def core_check(study):
    rows = [line.split() for page in study.pages[48:54] for line in page.extract_text().splitlines()
            if line.lstrip().startswith(("MTP", "231", "MAC"))]
    ids = {r[0] for r in rows}
    new = sorted(tuple(map(float, r[1:4])) for r in rows if r[0] == "MAC3276C")
    print("Appendix III rows, hole IDs, overlap with Fig 5:", len(rows), len(ids), ids & MAP_IDS)
    assert len(new) == 40 and len(rows) == 221 and len(ids) == 13
    gas = markers(study.pages[28], 284.8807, 5)
    composition = markers(study.pages[29], 447.1461, 1)
    assert Counter((a, d) for a, d, _ in gas) == Counter((a, d) for a, d, _ in composition)
    for label, points, index in [("gas m3/t", gas, 1), ("CH4 fraction", composition, 2)]:
        fresh = sorted((d, y) for a, d, y in points if a == "2024")
        dx = max(abs(v[0]-r[0]) for v, r in zip(fresh, new))
        dy = max(abs(v[1]-r[index]) for v, r in zip(fresh, new))
        print(label, "max 2024 plot discrepancy, depth m / value:", round(dx, 4), round(dy, 5))
        assert dx < .17 and dy < .009
        old = [(d, y) for a, d, y in points if a != "2024"]
        challengers = [(round(d, 2), round(y, 3)) for d, y in old if 340 <= d < 360]
        print("Earlier 340-360 m:", challengers, "mean", round(mean(y for d, y in old if 340 <= d < 360), 3))
        print("New at >=340 m:", [(r[0], r[index]) for r in new if r[0] >= 340])
        assert max(d for d, _ in old) < 353
    print("Earlier max depth:", round(max(d for a, d, _ in gas if a != "2024"), 2))
    print("Campaign markers:", Counter(a for a, _, _ in gas))
    published = depth_table(study.pages[41])
    assert sum(r[0] for r in published.values()) == 193
    print("Depth-band lower limit, Table 3 count, new hole count, older marker count, earlier and new mean gas")
    for b, row in published.items():
        older = [v for a, d, v in gas if a != "2024" and b <= d < b+20]
        newer = [v for d, v, _ in new if b <= d < b+20]
        if b >= 60:
            assert len(older) + len(newer) == row[0]
        print(b, int(row[0]), len(newer), len(older),
              *(round(mean(values),3) if values else "-" for values in (older, newer)))


def depth_table(page):
    rows = [r for line in page.extract_text().splitlines() if len(r := line.split()) > 3 and r[0].isdigit() and r[1] == "to"]
    assert [int(r[0]) for r in rows] == list(range(0, 380, 20))
    return {int(r[0]): list(map(Decimal, r[3:])) for r in rows}


def read_chart(report):
    """Measure the 18 continuation bars in Chart 6, independently of Table 10."""
    images = report.pages[108]["/Resources"]["/XObject"]
    image = images["/Image450"].get_object()
    w, h = image["/Width"], image["/Height"]
    assert (w, h, image["/ColorSpace"]) == (1255, 709, "/DeviceRGB")
    raw = image.get_data()
    assert len(raw) == w * h * 3

    def rgb(x, y):
        i = (y * w + x) * 3
        return raw[i:i+3]

    # Grid lines at rows 23-24 and 529-530 correspond to 35,000 and 0 t.
    grey = bytes((217, 217, 217))
    blue = bytes((21, 96, 130))
    for y in (23, 24, 529, 530):
        assert sum(rgb(x, y) == grey for x in range(w)) >= 950
    cols = [x for x in range(w) if rgb(x, 511) == rgb(x, 512) == blue]
    estimates = []
    for _, group in groupby(enumerate(cols), key=lambda col: col[1] - col[0]):
        xs = [x for i, x in group]
        assert 9 <= len(xs) <= 10
        centre = xs[len(xs)//2]
        # Last solid blue run ending at the baseline. The ROM line lies above it.
        row = next(y for y in range(528, -1, -1) if rgb(centre, y) != blue) + 1
        estimates.append(round((529 - row)*35000/506))
    assert len(estimates) == 18
    return estimates


def exposure(report, path):
    # Printed Tables 9/10. Light blue cell per column, by lower depth in m.
    highlights = {
        107: [280, 300, 300, 340, 300, 340, 300, 340, 360],
        108: [300, 300, 360, 340, 340, 260, 360, 300, 320,
              360, 300, 360, 260, 300, 360, 320, 320, 340]
    }
    factors = {b: r[-1] for b, r in depth_table(report.pages[105]).items()}
    chart = read_chart(report)
    records = []
    totals = []
    deviations = []
    for page, floor in highlights.items():
        label = "baseline" if page == 107 else "continuation"
        rom = depth_table(report.pages[page-1])
        assert all(len(row) == len(floor) for row in rom.values())
        assert floor == [max(b for b, row in rom.items() if row[i] > 0)
                         for i in range(len(floor))]
        annual = []
        for i, bottom in enumerate(floor):
            # Mt x (t CO2e / t) x 1e6, halved only in highlighted cells.
            mass = {b: row[i]*factors[b]*(500000 if b == bottom else 1000000)
                    for b, row in rom.items()}
            tonnes = sum(mass.values())
            measured = chart[i] if page == 108 else ""
            if measured:
                deviations.append(abs(measured - tonnes))
            total_rom = sum(row[i] for row in rom.values())
            records.append([label, 2027+i, total_rom, bottom, rom[360][i],
                            round(mass[360], 3), round(tonnes, 3), measured])
            annual.append((total_rom, rom[360][i], tonnes, mass[360]))
        total = [sum(values) for values in zip(*annual)]
        totals.append((total, annual[0][2]))
        print(label, "all/deep ROM Mt and all/deep t CO2e", *total)
    diff = [b-a for a, b in zip(totals[0][0], totals[1][0])]
    print("Continuation minus baseline", *diff)
    print("Deep share of increments", f"ROM {diff[1]/diff[0]:.2%}, CO2e {diff[3]/diff[2]:.2%}")
    print("Without FY2027", f"{diff[3]/(diff[2] - totals[1][1] + totals[0][1]):.2%}")
    print("Maximum Chart 6 deviation (t CO2e)", round(max(deviations)))
    if path:
        with path.open("x", newline="") as stream:
            out = csv.writer(stream, lineterminator="\n")
            out.writerow(["scenario", "fy", "rom_mt", "half_release_band_starts_m",
                          "rom_360_380_mt", "fugitive_360_380_t_co2e",
                          "fugitive_total_t_co2e", "chart6_approx_t_co2e"])
            out.writerows(records)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", type=Path)
    parser.add_argument("response", type=Path)
    parser.add_argument("--annual", type=Path, help="New output file for annual results")
    args = parser.parse_args()
    logging.getLogger("pypdf").setLevel(logging.ERROR)
    core_check(load(args.study, COAL))
    exposure(load(args.response, RESPONSE), args.annual)
