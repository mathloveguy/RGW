"""Read-only cell and range checks for the 15 December 2026 notification drafts.

Run with the original Plume Notification Response, Third SEM Exceedance
Notification, and Annual GCCS .xlsx files, in that order. Requires Python 3 only.
No formulas or third-party code are executed.
"""
from datetime import date, timedelta
from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import sys

EXPECTED = (
    "558388eb2c870ac2b59086ed712dddf09c44932dd56d339a3a77b77af2af5854",
    "e23b0661124703d99a418c25f4940d1874dd481366f30b0153b0d47ec8573979",
    "d7277820ef4b08a5061518a0990d337adff34902f3ad2a679f0fb1d56d8bffaa",
)


def read(path, digest):
    if sha256(Path(path).read_bytes()).hexdigest() != digest:
        raise ValueError(f"{path} differs from the draft. Inspect the revision before applying this note.")
    with ZipFile(path) as z:
        def xml(name):
            return ET.fromstring(z.read("xl/" + name))
        shared = ["".join(t.text or "" for t in s.findall(".//{*}t"))
                  for s in xml("sharedStrings.xml")]
        result = {}
        for i, sheet in enumerate(xml("workbook.xml").findall(".//{*}sheet"), 1):
            name = sheet.get("name")
            if name not in ("CARB notification", "Controlled_landfill_response",
                            "Third SEM Exceedance", "SEM_instantaneous", "component_leaks"):
                continue
            doc = xml(f"worksheets/sheet{i}.xml")
            values, formulas = {}, {}
            for cell in doc.findall(".//{*}c"):
                address = cell.get("r")
                val = cell.findtext("{*}v")
                if val is not None and cell.get("t") == "s":
                    values[address] = " ".join(shared[int(val)].lower().split())
                fx = cell.find("{*}f")
                if fx is not None:
                    formulas[address] = fx
            ranges = [x.get("sqref") or x.findtext("{*}sqref")
                      for x in doc.findall(".//{*}dataValidation") if x.get("type") == "list"]
            result[name] = values, formulas, ranges
    return result


def check(plume, third, annual):
    n, _, _ = plume["CARB notification"]
    c, _, _ = plume["Controlled_landfill_response"]
    assert "re-monitoring" in n["C14"] and "after each repair" in c["M11"]
    assert "previously-submitted" in n["C16"]
    assert "final" in c["M14"] and "intermediate" in c["P14"] and "comments" in c["Y15"]
    assert "event id" in n["B25"] and "message id" in n["B29"] and n["D25"] == n["D29"]
    print("C14 and M11 name different events. D25 and D29 have identical examples.")
    for tab, notice, clock in (("SEM_instantaneous", "B12", "G12"),
                               ("component_leaks", "B8", "E8")):
        v, _, _ = annual[tab]
        assert "notification id" in v[notice] and "monitoring time" in v[clock]
        print(tab, "ID in", notice, "and time in", clock)
    v, fx, lists = third["Third SEM Exceedance"]
    assert "third" in v["H10"] and "due" in v["I10"]
    assert sorted(lists) == ["B12", "D6:E6", "J12"]
    assert fx["I12"].text == 'IF($F12="","",$F12+120)'
    master = fx["I13"]
    assert master.text == 'IF($F13="","",$F13+120)' and master.get("ref") == "I13:I20"
    assert all(fx[f"I{i}"].get("si") == master.get("si") for i in range(14, 21))
    print("Third notice, I12:I20 from initial + 120. List ranges", lists)


def example():
    def show(label, base, offset):
        print(label, date.fromisoformat("2027-" + base) + timedelta(days=offset))
    show("Plan", "03-02", 15)
    show("A, repair-date label", "03-10", 5)
    show("A, first clear recheck", "03-11", 5)
    show("B, first clear recheck", "03-17", 5)
    show("Third notice", "04-14", 30)
    show("Default confirmation", "03-08", 120)


if __name__ == "__main__":
    if len(sys.argv) != 4 or not __debug__:
        raise SystemExit("Use python3 forms.py Plume.xlsx Third.xlsx GCCS.xlsx without -O")
    check(*(read(p, h) for p, h in zip(sys.argv[1:], EXPECTED)))
    example()
