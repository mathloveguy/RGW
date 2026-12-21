"""Aggregate comparisons for the Red Deer trial. Use only the two pinned workbooks."""

import argparse
import hashlib
import math
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from xml.etree import ElementTree as ET
from zipfile import ZipFile


ORIGINAL = "43e030b1445c6326ca01ad300bb028468354a235ce53fddb37560aa03a395680"
EXPANDED = "e00cbccfe614a83de1bb7ee88b784a53f3dbdc739dbfc03a1012a370f36b6f70"
WAVES = ("Survey 1", "Survey 5")


def read_sheets(path, expected_hash, wanted):
    """Column-letter lookup for these exact XLSX files. No workbook code is run."""
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected_hash:
        raise ValueError(f"Expected Harvard Dataverse V1 file with SHA-256 {expected_hash}")
    result = {}
    with ZipFile(path) as book:
        sheets = ET.fromstring(book.read("xl/workbook.xml")).find("{*}sheets")
        strings = ["".join(s.itertext()) for s in ET.fromstring(book.read("xl/sharedStrings.xml"))]
        for i, sheet in enumerate(sheets, 1):
            name = sheet.get("name")
            if name not in wanted:
                continue
            data = ET.fromstring(book.read(f"xl/worksheets/sheet{i}.xml")).find("{*}sheetData")
            rows = []
            for row in data:
                fields = {}
                for cell in row:
                    value = cell.findtext("{*}v")
                    if value is not None:
                        col = cell.get("r").rstrip("0123456789")
                        fields[col] = strings[int(value)] if cell.get("t") == "s" else value
                if fields:
                    rows.append(fields)
            result[name] = rows[1:]  # Drop header.
    return result


def tag_pairs(rows):
    print("Tag pairs: sample | pairs | distinct tags | Yes/zero | Yes/positive | No/zero | No/positive")
    positive = [r for r in rows if float(r["B"]) > 0]
    for sample, group in [("all", rows), ("initially positive", positive),
                          ("initially positive annual", [r for r in positive if r["E"] == "Annual"])]:
        cells = Counter((r["D"], float(r["C"]) > 0) for r in group)
        print(sample, len(group), len({r["A"] for r in group}),
              *(cells[status, detected] for status in ("Yes", "No") for detected in (False, True)),
              sep=" | ")


def endpoints(original, expanded):
    """Link only within the site panel. Never infer repair dates or order the tag pairs."""
    site = {(r["C"], r["A"]): r for r in expanded["Site_Emissions"] if r["A"] in WAVES}
    start = {key: r for (key, wave), r in site.items() if wave == WAVES[0]}
    assert len(site) == 2 * len(start) == 314
    assert all(site[key, WAVES[1]]["E"] == r["E"] for key, r in start.items())
    old = {(r["C"], r["A"]): float(r["F"]) for r in original["Site_Emissions"] if r["A"] in WAVES}
    assert old == {k: float(r["G"]) for k, r in site.items() if r["F"] == "Yes"}
    repair_controls = {r["A"] for r in original["Repaired_Analysis"] if r["D"] == "Control"}
    assert repair_controls < {k for k, r in start.items() if r["F"] == "Yes" and r["E"] == "Control"}

    emissions = defaultdict(float)
    for r in expanded["Component_Emissions"]:
        if r["A"] not in WAVES:
            continue
        label = site[r["C"], r["A"]]["E"]
        assert label == r["E"] or (label, r["E"]) == ("Wrong Schedule", "Tri-Annual")
        emissions[r["C"], r["A"], r["H"]] += float(r["K"])
    panel = []
    for key, r in start.items():
        leaks = [emissions[key, wave, "Leak"] for wave in WAVES]
        totals = [float(site[key, wave]["G"]) for wave in WAVES]
        for i, wave in enumerate(WAVES):
            assert math.isclose(leaks[i] + emissions[key, wave, "Vent"], totals[i], abs_tol=1e-8)
        panel.append(dict(operator=r["B"], arm=r["E"], treated=r["E"] != "Control",
                          original=r["F"] == "Yes", repair_control=key in repair_controls,
                          leaks=leaks, total=totals, any_leak=[int(v > 0) for v in leaks]))
    return panel


def compare(label, rows, outcome):
    """Unadjusted means and baseline-operator cluster-robust SE for the endline gap."""
    arms = [[r for r in rows if r["treated"] == t] for t in (True, False)]
    before, after = [[mean(r[outcome][i] for r in arm) for arm in arms] for i in (0, 1)]
    score = defaultdict(float)
    for arm, average, sign in zip(arms, after, (1, -1)):
        for r in arm:
            score[r["operator"]] += sign * (r[outcome][1] - average) / len(arm)
    n, g = len(rows), len(score)
    se = math.sqrt(sum(s*s for s in score.values()) * g/(g-1) * (n-1)/(n-2))
    gap = after[0] - after[1]
    diff_change = gap - (before[0] - before[1])
    print(label, outcome, *(len(arm) for arm in arms), g,
          *(f"{x:.5f}" for x in (*before, *after, gap, se, diff_change)), sep=" | ")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path, help="Wang_2024_original_data.xlsx")
    parser.add_argument("expanded", type=Path, help="Wang_expanded_sample.xlsx")
    args = parser.parse_args()
    original = read_sheets(args.original, ORIGINAL, {"Tagged_Emissions", "Site_Emissions", "Repaired_Analysis"})
    expanded = read_sheets(args.expanded, EXPANDED, {"Site_Emissions", "Component_Emissions"})
    tag_pairs(original["Tagged_Emissions"])
    rows = endpoints(original, expanded)
    print("Sites: sample | outcome | nT | nC | operators | preT | preC | postT | postC | postT-postC | SE | changeT-changeC")
    compare("paired", rows, "leaks")
    compare("paired", rows, "total")
    positive = [r for r in rows if r["leaks"][0] > 0]
    compare("positive baseline", positive, "leaks")
    compare("positive baseline", positive, "any_leak")
    print("Positive again at site, treatment and control:",
          *(sum(r["any_leak"][1] for r in positive if r["treated"] == t) for t in (True, False)))
    compare("annual vs control", [r for r in rows if r["arm"] in {"Annual", "Control"}], "leaks")
    compare("exclude ambiguous cadence", [r for r in rows if r["arm"] != "Wrong Schedule"], "leaks")
    compare("on schedule", [r for r in rows if r["original"]], "leaks")
    for name, keep in [("on schedule", lambda r: r["original"] and not r["treated"]),
                       ("repair analysis", lambda r: r["repair_control"])]:
        controls = [r for r in rows if keep(r)]
        first, last = [mean(r["leaks"][i] for r in controls) for i in (0, 1)]
        print(f"Controls ({name}), n={len(controls)}: {first:.3f} to {last:.3f}, {last/first-1:.2%}")


if __name__ == "__main__":
    main()
