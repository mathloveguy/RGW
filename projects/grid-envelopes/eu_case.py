"""Read the original IEEE European LV feeder and audit packaged loads without installation."""
import csv
from fractions import Fraction as F
from hashlib import sha256
from io import BytesIO
import json
from math import acos, degrees, sqrt
from pathlib import Path
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

IEEE = "47fcb8188d958426cdeae225e3b82591c55a97e70e0e65dc6b7ce8e560446ddc"
WHEELS = {
    "b6d15d0d506136fd0b8d58a18c2e05ad4947fe1c8d5db2b74c9615cbb473c877": "3.5.6",
    "eee09e3f5cac3c13bb10da656e5e096ee24a057feb8bee153ae2612dfdbc1999": "3.3.2",
}
# Enclosures include profile rounding and the nominal tan(acos(0.95)) = sqrt(39)/19.
EPS = F(1, 10**7)
SLOPES = (F("0.3286840"), F("0.3286842"))
TIMES = {1: ("Off_Peak_1", "1min_Initialization_Off Peak"),
         566: ("On_Peak_566", "566min_On Peak"), 1440: ("Off_Peak_1440", "1440min_End")}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def source(path):
    require(sha256(path.read_bytes()).hexdigest() == IEEE, "Expected IEEE v2 archive")
    return ZipFile(path)


def rows(z, name, skip=0):
    text = z.read("European_LV_CSV/" + name + ".csv").decode("utf-8-sig")
    return list(csv.DictReader(text.splitlines()[skip:]))


def loads(z):
    shapes = {r["Name"]: r for r in rows(z, "LoadShapes", 1)}
    result = {}
    for r in rows(z, "Loads", 2):
        s = shapes[r["Yearly"]]
        require((r["numPhases"], r["Model"], r["Connection"], r["PF"], s["minterval"])
                == ("1", "1", "wye", "0.95", "1"), "Review load definition")
        values = rows(z, "Load Profiles/" + s["File"][:-4])
        require(len(values) == 1440 and values[565]["time"] == "09:26:00", "Review profile")
        kw = {t: F(r["kW"]) * F(values[t-1]["mult"]) for t in TIMES}
        result[r["Name"]] = (int(r["Bus"]), "ABC".index(r["phases"]), kw)
    require(list(result) == [f"LOAD{j}" for j in range(1, 56)], "Expected 55 ordered customers")
    return result


def network(z):
    # Each tuple stores parent, length-weighted Z1 and mutual (Z0-Z1)/3 in ohms.
    codes = {r["Name"]: r for r in rows(z, "LineCodes", 1)}
    edges = {}
    for line in rows(z, "Lines", 1):
        i, j = int(line["Bus1"]), int(line["Bus2"])
        code = codes[line["LineCode"]]
        require(i < j and j not in edges and line["Units"] == "m" and line["Phases"] == "ABC"
                and code["Units"] == "km" and code["C0"] == code["C1"] == "0",
                "Review radial line data")
        km = F(line["Length"])/1000
        pos = tuple(km * F(code[k+"1"]) for k in "RX")
        mutual = tuple((km * F(code[k+"0"]) - v)/3 for k, v in zip("RX", pos))
        edges[j] = i, pos, mutual
    require(list(edges) == list(range(2, 907)), "Expected 905 ordered edges")
    return edges


def sheet(book, number):
    # The IEEE workbooks store Voltages first, Currents second and Powers third.
    strings = ["".join(t.itertext()) for t in ET.fromstring(book.read("xl/sharedStrings.xml"))]
    root = ET.fromstring(book.read(f"xl/worksheets/sheet{number}.xml"))
    entries = {}
    for row in root.findall(".//{*}row"):
        cells = {}
        for c in row.findall("./{*}c"):
            value = c.findtext("./{*}v")
            if value is not None:
                col = c.get("r").rstrip("0123456789")
                cells[col] = strings[int(value)] if c.get("t") == "s" else value
        if "A" in cells:
            entries[cells["A"].strip()] = cells
    return entries


def snapshot(z, t):
    name = "Solutions/OpenDSS/Snapshots/Snapshot_" + TIMES[t][1] + ".xlsx"
    with ZipFile(BytesIO(z.read(name))) as book:
        return sheet(book, 1), sheet(book, 2), sheet(book, 3)


def packaged(wheel, t):
    name = "pandapower/networks/IEEE_European_LV_" + TIMES[t][0] + ".json"
    table = json.loads(wheel.read(name))["_object"]["asymmetric_load"]["_object"]
    raw = json.loads(table, parse_float=F)
    result = {}
    for vals in raw["data"]:
        r = dict(zip(raw["columns"], vals, strict=True))
        k, = [p for p in "abc" if r[f"p_{p}_mw"] or r[f"q_{p}_mvar"]]
        require(r["type"] == "wye" and r["scaling"] == 1 and r["in_service"], "Review scaling")
        result[r["name"]] = (r["bus"], "abc".index(k), 1000*r[f"p_{k}_mw"], 1000*r[f"q_{k}_mvar"])
    return result


def audit(z, wheel):
    base = loads(z)
    require(SLOPES[0]**2 < F(39, 361) < SLOPES[1]**2, "PF enclosure")
    for t in TIMES:
        pp = packaged(wheel, t)
        require(pp.keys() == base.keys(), "Load ID mismatch")
        v, currents, powers = snapshot(z, t)
        errors = []
        for name, (bus, ph, kw) in base.items():
            b, p, active, reactive = pp[name]
            require((b, p) == (bus, ph) and abs(active/kw[t]-1) <= EPS, "Bus, phase or P mismatch")
            ratio = reactive/active * (1 if ph == 0 else 1000)
            require(SLOPES[0] <= ratio <= SLOPES[1], "Q scaling changed")
            # Small values in the rounded Powers sheet can appear as zero.
            # Cross-check all rows with phase voltage and load current instead.
            vr, ir = v[str(bus)], currents["Load." + name]
            va = float(vr["DHL"[ph]]) * float(ir["B"])
            angle = (float(vr["EIM"[ph]]) - float(ir["C"])) % 360
            errors.append((abs(0.95 * va / (1000 * float(kw[t])) - 1),
                           abs(angle - degrees(acos(0.95)))))
        rel, angle = map(max, zip(*errors))
        require(rel < 0.00005 and angle < 0.05, "Review snapshot consistency")
        print("minute", t, "IEEE kW, IEEE kvar, packaged kvar, max relative V*I error, angle error deg")
        total = float(sum(row[2][t] for row in base.values()))
        print(f"{total:.6f} {total*sqrt(39)/19:.6f} {float(sum(r[3] for r in pp.values())):.6f}",
              f"{rel:.7f} {angle:.6f}")
        if t == 566:
            for ph in range(3):
                group = [v for v in pp.values() if v[1] == ph]
                print("ABC"[ph], len(group), "loads, packaged kW / kvar",
                      *(round(float(sum(row[k] for row in group)), 8) for k in (2, 3)))
            r = powers["Load.LOAD26"]
            print("LOAD26 IEEE printed kW / kvar", float(r["C"]), float(r["D"]),
                  "packaged kW / kvar", *(float(x) for x in pp["LOAD26"][2:]))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python3 eu_case.py European_LV_Test_Feeder_v2.zip pandapower.whl")
    wheel = Path(sys.argv[2])
    print("pandapower", WHEELS[sha256(wheel.read_bytes()).hexdigest()])
    with source(Path(sys.argv[1])) as z, ZipFile(wheel) as w:
        audit(z, w)
