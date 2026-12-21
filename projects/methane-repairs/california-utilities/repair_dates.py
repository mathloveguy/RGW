#!/usr/bin/env python3
"""SoCalGas calendar 2023–25. Print aggregates only. See README.md for scope."""
import argparse
from datetime import date, datetime
from hashlib import sha256
from math import fsum
from pathlib import Path
import re
from subprocess import check_output
from typing import NamedTuple, Optional


BASE = "https://docs.cpuc.ca.gov/PublishedDocs/SupDoc/R1501008"
DATE = re.compile(r"\d{1,2}/\d{1,2}/\d{4}")
# The calendar year appears inside the PDF. Do not infer it from a docket title.
FILES = {
    570436445: (8258, "f2b4d1e6aeb3cba7404a7a7022a9d849e289eb35a1cd0a63d632e61743b0e60f"),
    571129153: (8258, "94fdaf502078a3a6318d9dc2b5c600c960bf004cba7e1c2a4445eca4e11d0aea"),
    570267769: (8235, "f1538355288c5febd542ffbf53ef9aed47d46d43c792b0a467a53004e5cbe0a5"),
    570195867: (8235, "caeb079e456b56a08e119e1fb73aa3eb3ad2625e8f6a5b451faa2e8254eb9eca"),
    611114754: (9606, "98cdf56d1e567ee978c77cc3afb03e428d7814084196eb6af7d87623c2e91d7a"),
    610788714: (9606, "cad2664dc03c73bb57c949a507669c9bf822228acb6f7b65aa5dbb16809855d5"),
    608969693: (9443, "ed1c4c9951ba8021fd83e3a23e97275a6cd24d112641cbde8ad06943768ff1ba"),
    609053721: (9443, "e18060e40cb49384df348bf7128483f74ffd5efc60ed94fc7c7c895309a7b473"),
    608866982: (9443, "38e36a2b7ae8c05719d4a23d3970f51e2f6ed2b08b3fecb0aa3c896a569eb4b5"),
}

# W = storage wellhead table, S = storage compressors/components, T = transmission compressors.
# Each tuple contains document number, inclusive PDF page range, rows, printed Mscf total.
TABLES = {
    "2023r": [(570436445, 1, 6, 593, 286), (570436445, 10, 17, 1129, 21403),
              (571129153, 5, 10, 599, 8553)],
    "2024a": [(570267769, 1, 4, 492, 183), (570267769, 8, 12, 813, 14350),
              (570195867, 6, 10, 464, 5033)],
    "2024r": [(611114754, 1, 4, 492, 202), (611114754, 8, 12, 815, 14580),
              (610788714, 6, 11, 564, 5678)],
    "2025a": [(608969693, 1, 3, 423, 103), (608969693, 7, 9, 521, 7527),
              (609053721, 5, 10, 605, 4502)],
}


def pages(folder, fetch):
    for doc, (submission, digest) in FILES.items():
        path = folder / f"{doc}.pdf"
        if not path.exists() and fetch:
            folder.mkdir(parents=True, exist_ok=True)
            raw = check_output(["curl", "-fsSL", "--max-time", "90", "--max-filesize",
                                "3000000", f"{BASE}/{submission}/{doc}.pdf"])
            if sha256(raw).hexdigest() != digest:
                raise ValueError(f"Review new filing {doc} before use")
            with path.open("xb") as f:
                f.write(raw)
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Changed input {doc}")
        text = check_output(["pdftotext", "-layout", str(path), "-"]).decode()
        yield doc, text.split("\f")


class Entry(NamedTuple):
    start: date
    repair: Optional[date]
    prior: Optional[date]
    location: str
    kind: str
    days: int
    factor: float
    volume: float

    def lag(self):
        return None if self.repair is None else (self.repair - self.start).days

    def half_gap(self):
        return (self.start - self.prior).days / 2 if self.prior else 0

    def calendar_days(self, year):
        end = date(year, 12, 31)
        first = max(self.start, date(year, 1, 1))
        last = min(self.repair or end, end)
        return (last - first).days + 1


def parse_day(s):
    return datetime.strptime(s, "%m/%d/%Y").date()


def read_table(pdf, year, group, spec):
    doc, first, last, count, total = spec
    lines = [s.split() for p in pdf[doc][first-1:last] for s in p.splitlines() if s.strip()]
    header = " ".join(" ".join(a) for a in lines[:18])
    assert "Discovery Date" in header and "Repair Date" in header
    assert f"12/31/{str(year)[-2:] if group == 'T' else year}" in header
    assert lines[-1] == ["Sum", "Total", f"{total:,}"]
    result = {}
    for a in lines:
        if not re.match(r"^(?:[A-Z]+)?\d", a[0]) or not any(map(DATE.fullmatch, a)):
            continue
        j = next(i for i, s in enumerate(a) if DATE.fullmatch(s))
        # In the original transmission table only, a blank repair cell yields
        # adjacent discovery and prior dates, with days in the third position.
        if doc == 570195867 and a[j+2].isdigit():
            assert DATE.fullmatch(a[j+1])
            a.insert(j + 1, "-")
        d = parse_day(a[j])
        r = parse_day(a[j+1]) if a[j+1] != "-" else None
        p = parse_day(a[j+2]) if group != "W" else None
        assert d.year <= year and (not r or r >= d) and (not p or p <= d)
        kind = j - (4 if group == "S" else 2)
        if group == "W":
            assert a[j-1] == "1"
        if group == "S":
            assert a[j-3:j] == ["N/A"] * 3
        if group == "T":
            assert j == 4
        b = j + 2 + (group != "W")
        factor = float(a[3] if group == "T" else a[b+1])
        volume = float(a[b+1] if group == "T" else a[b+2])
        key = (a[0], d)
        assert key not in result
        result[key] = Entry(d, r, p, " ".join(a[1:kind]), a[kind], int(a[b]), factor, volume)
    assert len(result) == count
    return result


def horizon(rows, end, days):
    eligible = [r for r in rows if (end - r.start).days >= days]
    hit = sum(r.repair is not None and r.lag() <= days for r in eligible)
    missing = sum(r.repair is None for r in eligible)
    return f"{hit}/{len(eligible)} ({missing})"


def timing(data):
    print("Edition, table, all, new, same day, Dec 31, by 7d (unknown), by 30d (unknown)")
    for (version, group), batch in data.items():
        year = int(version[:4])
        end = date(year, 12, 31)
        new = [r for r in batch.values() if r.start.year == year]
        print(version, group, len(batch), len(new), sum(r.lag() == 0 for r in new),
              sum(r.repair == end for r in new), horizon(new, end, 7), horizon(new, end, 30))


def revisions(data, group, pdf):
    a, b, c = (data[v, group] for v in ("2024a", "2024r", "2025a"))
    shared = a.keys() & b.keys()
    changes = [k for k in shared if a[k].repair != b[k].repair]
    filled = [k for k in changes if not a[k].repair]
    moved = [k for k in changes if a[k].repair]
    print(group, "2024 added keys, dropped keys, label changes, filled dates, revised dates",
          len(b.keys() - a.keys()), len(a.keys() - b.keys()),
          sum(a[k].location != b[k].location for k in shared), len(filled), len(moved))
    assert all(b[k].repair for k in changes)
    assert all(a[k].prior == b[k].prior and a[k].location == b[k].location
               and c[k].repair == b[k].repair for k in moved)
    print("  elapsed days before/after", sorted((a[k].lag(), b[k].lag()) for k in moved),
          "same device type", sum(a[k].kind == b[k].kind for k in moved))
    if group == "S":
        print("  early dates among all 2024 discoveries in initial storage table",
              sum(r.start.year == 2024 and r.repair is not None and r.lag() <= 7
                  for r in a.values()))
    if group == "T":
        # For this pair only, the ID alone is also unique. The revision ledger
        # lists 100 added IDs. Two retained IDs have different discovery dates.
        early, late = ({key[0]: r for key, r in block.items()} for block in (a, b))
        assert len(early) == len(a) and len(late) == len(b) and early.keys() <= late.keys()
        added = late.keys() - early.keys()
        ledger = " ".join(pdf[610788714][12:15]).split()
        assert set(ledger) & late.keys() == added
        shifted = [i for i in early if early[i].start != late[i].start]
        assert all(early[i].location == late[i].location and early[i].prior == late[i].prior
                   for i in shifted)
        print("  ledger additions, shifted discovery dates, newly filled by ID",
              len(added), len(shifted),
              sum(early[i].repair is None and late[i].repair is not None for i in early))
    carry = {k for k in c if c[k].start.year < 2025}
    assert carry == {k for k in b if b[k].repair is None or b[k].repair.year > 2024}
    assert all(b[k][:5] == c[k][:5] and b[k].factor == c[k].factor for k in carry)
    print("  matched 2025 carryovers", len(carry), "2025 rows with no date",
          sum(r.repair is None for r in c.values()))
    return {k: c[k] for k in carry}


def allocation(data, group, carry):
    matched = set(carry)
    for year, block in [(2024, data["2024r", group]), (2025, data["2025a", group])]:
        rows = [block[k] for k in carry]
        durations = [(r, r.calendar_days(year) + r.half_gap()) for r in rows]
        assert all(abs(r.days - d) <= 0.5 for r, d in durations)
        matched &= {k for k, (r, d) in zip(carry, durations)
                    if abs(r.volume - r.factor*d) <= .005001}
        print(group, year, "carryover subset, half-gap days, days > year length,",
              "volume matches to 0.005 Mscf, factor-times-half-gap Mscf",
              len(rows), fsum(r.half_gap() for r in rows),
              sum(r.days > (366 if year == 2024 else 365) for r in rows),
              sum(abs(r.volume - r.factor*d) <= .005001 for r, d in durations),
              round(fsum(r.half_gap()*r.factor for r in rows), 4))
        if group == "S":
            r = max(rows, key=lambda r: r.half_gap())
            print("  longest half-gap row: year, clipped, half-gap, days, Mscf/day, Mscf",
                  year, r.calendar_days(year), r.half_gap(), r.days, r.factor, r.volume)

    print("  volume check passed both years, half-gap volume for this subset (Mscf)",
          len(matched), round(fsum(carry[k].factor*carry[k].half_gap() for k in matched), 4))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path, help="Public CPUC PDF cache outside the repository")
    ap.add_argument("--fetch", action="store_true", help="Download absent files from CPUC")
    args = ap.parse_args()
    pdf = dict(pages(args.folder, args.fetch))
    data = {(v, g): read_table(pdf, int(v[:4]), g, t)
            for v, specs in TABLES.items() for g, t in zip("WST", specs)}
    # Independent table in Appendix 8, p. 1. Match counts and printed subtotals.
    summary = " ".join(pdf[608866982][0].split())
    for a, b in zip(TABLES["2024r"], TABLES["2025a"]):
        assert (f"{a[4]:,} Number of leaks: {a[3]} {b[4]:,} Number of leaks: {b[3]}" in summary)
    timing(data)
    for group in "WST":
        carry = revisions(data, group, pdf)
        if group != "W":
            allocation(data, group, carry)


if __name__ == "__main__":
    main()
