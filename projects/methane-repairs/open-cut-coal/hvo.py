"""Read the two target zones separately in the August 2025 HVO amendment.

python3 hvo.py assessment.pdf > zones.csv
Requires Poppler (pdftotext) and pypdf. No output file is modified in place.
"""
import csv
import hashlib
import subprocess
import sys
from pathlib import Path

from pypdf import PdfReader

SHA = "086f32e8ae74c4ac91c9094094cba2aa92c6ab95a93fda23b2609b018f42156f"
DRAIN = 0.30
GWP = 28  # Table 2.1 in this assessment
OXIDE = 44 / 16  # t fossil CO2 per t CH4 fully oxidised
RHO = 0.6784  # kg CH4 per standard m3, NGER Measurement Determination s 3.21
RATE = DRAIN * (1 - OXIDE / GWP)


def page(path, number):
    return subprocess.check_output(["pdftotext", "-layout", "-f", str(number),
                                    "-l", str(number), str(path), "-"], text=True)


def read_tables(path):
    # Table D.1. First three columns after year are diesel construction,
    # diesel operation and extraction fugitives. Retain the published total.
    series = {}
    for line in page(path, 98).splitlines():
        cells = line.replace(",", "").split()
        if len(cells) == 9 and cells[0].isdigit():
            series[int(cells[0])] = float(cells[3])
        if cells and cells[0] == "Total":
            fugitive, scope1 = float(cells[3]), float(cells[7])
    if sorted(series) != list(range(2027, 2046)) or (fugitive, scope1) != (6019.5, 15104.2):
        raise ValueError("Check Table D.1 layout and units")
    if abs(sum(series.values()) - fugitive) > 1:
        raise ValueError("Annual series inconsistent with life of mine")
    # Table 3.10, excluding two below-floor rows with no printed tonnage.
    zones = {}
    for line in page(path, 51).splitlines():
        fields = line.replace("%", "").split()
        if not fields or fields[0] not in {"LGZ/Z0**", "Z1", "Z2", "Z3", "Z4"}:
            continue
        label = "Z0" if fields[0].startswith("LGZ") else fields[0]
        vals = list(map(float, fields[1:]))
        if len(vals) == 8:
            zones["D2-" + label] = vals[:4]
        zones["D3-" + label] = vals[-4:]
    if len(zones) != 7 or abs(sum(z[0] for z in zones.values()) - 429.1) > 1e-6:
        raise ValueError("Check Table 3.10 rows and columns")
    return series, fugitive, scope1, zones


def read_bars(path):
    # Figure 3.12. The seven stroke paths, in legend order, match their
    # hatch fills. Do not count both the fill and stroke or the old EIS area.
    ops = PdfReader(path).pages[52].get_contents().operations
    segments = []
    for i, (v, op) in enumerate(ops):
        if op != b"re" or ops[i-1][1] != b"j" or not 16.99 <= v[2] <= 18.01:
            continue
        series = {}
        for rect, k in ops[i:]:
            if k != b"re":
                break
            x, y, width, height = map(float, rect)
            if round(x) in series or not 16.99 <= width <= 18.01:
                raise ValueError("Recheck bar layout")
            series[round(x)] = (round(-y - height), round(-y))
        segments.append(series)
    if len(segments) != 7 or len(segments[0]) != 19 or not all(
            set(s).issubset(segments[0]) for s in segments):
        raise ValueError("Recheck legend and year alignment")
    for year, x in enumerate(sorted(segments[0]), 2027):
        # Printed slivers can overlap by one unit. Use spans, not sums.
        base = min(s[x][0] for s in segments if x in s)
        top = max(s[x][1] for s in segments if x in s)
        boundary = min((s[x][0] for s in segments[-2:] if x in s), default=top)
        if any(s[x][1] > boundary + 1 for s in segments[:-2] if x in s):
            raise ValueError("Overlapping zones")
        z4 = segments[-1][x][1] - segments[-1][x][0] if x in segments[-1] else 0
        if not 0 <= z4 <= top - boundary:
            raise ValueError("Inconsistent Zone 4 height")
        yield year, top - boundary, top - base, z4


def run(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Recheck version and table and figure locations")
    series, fugitive, scope1, zones = read_tables(path)
    chart = list(read_bars(path))
    def methane_share(zone):
        # Convert the published gas composition to a CO2e share. Assume
        # the reported mix also describes the gas released from this zone.
        _, _, m, c = zones[zone]
        return m * RHO * GWP / (m * RHO * GWP + c * 1.861)

    z3share, z4share = (methane_share(k) for k in ("D3-Z3", "D3-Z4"))
    mixed = start_2030 = 0.0
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["year", "zones_3_4_height", "full_height", "fugitive_kt_co2e",
                  "inferred_target_kt_co2e", "stress_upper_kt_co2e",
                  "zone_4_height", "mix_illustration_net_saving_kt_co2e"])
    target = upper = early = 0.0
    for y, h, total, z4 in chart:
        # Independent of annual scaling, 213 chart units correspond to
        # 1.2 Mt on the axis. Compare the full height with the table.
        if abs(total * 1200 / 213 - series[y]) >= 10:
            raise ValueError(f"Annual mismatch in {y}")
        part = series[y] * h / total
        stress = series[y] * (1 if total <= 4 else min(1, (h + 4) / (total - 4)))
        change = series[y] * ((h - z4) * z3share + z4 * z4share) / total * RATE
        mixed += change
        if y >= 2030:
            start_2030 += change
        target += part
        upper += stress
        if y <= 2029:
            early += part
        out.writerow([y, h, total, series[y], round(part, 3), round(stress, 3),
                      z4, round(change, 3)])

    def msg(*args):
        print(*args, file=sys.stderr)

    def effect(label, benefit):
        msg(f"{label}: {benefit:,.2f} kt CO2e, "
            f"{benefit/fugitive:.2%} of fugitives, {benefit/scope1:.2%} of Scope 1")

    msg(f"Target pool {target:,.2f} kt CO2e, {early:,.2f} through 2029 ({early/target:.2%})")
    effect("All target CO2e treated as methane", target * RATE)
    effect("Same, stress bar heights", upper * RATE)
    effect("Same, no drainage before 2030", (target - early) * RATE)
    effect("Chart with Table 3.10 gas mix", mixed)
    effect("Same mix, no drainage before 2030", start_2030)
    for mode in ("target", "all"):
        rows = [r for k, r in zones.items() if mode == "all" or k in ("D3-Z3", "D3-Z4")]
        raw = sum(t * g for t, g, _, _ in rows)
        methane = sum(t * g * m / 100 for t, g, m, _ in rows)
        co2 = sum(t * g * c / 100 for t, g, _, c in rows)
        msg(f"{mode} ROM proxy: CH4 {methane:.4f} million m3, "
            f"CH4 + native CO2 {methane * RHO * GWP + co2 * 1.861:.2f} kt CO2e")
        effect(mode + " ROM proxy", methane * RHO * DRAIN * (GWP - OXIDE))
        if mode == "target":
            need = 0.27 * fugitive / (GWP - OXIDE)
            msg(f"For 27%: {need:.2f} kt CH4 destruction or {need/(methane*RHO):.2%} "
                f"of proxy, equivalent to {need/(raw*RHO*DRAIN):.2%} CH4 in a 30% gas cut")
            minimum = max(.265 * fugitive, .105 * scope1)
            msg(f"For both rounded percentages need >= {minimum:.2f} kt CO2e. "
                f"Target recovery >= {DRAIN*minimum/(target*RATE):.2%} "
                f"even if all target emissions were methane.")


if __name__ == "__main__":
    run(Path(sys.argv[1]))
