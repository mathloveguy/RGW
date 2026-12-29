"""Read the public QEP source spreadsheets without external dependencies."""
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import re

ROOT = Path(__file__).resolve().parent


def workbook(path, indices):
    with ZipFile(path) as z:
        strings = ["".join(x.itertext()) for x in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        out = {}
        for i in indices:
            rows = {}
            tab = ET.fromstring(z.read(f"xl/worksheets/sheet{i}.xml"))
            for row in tab.findall(".//{*}row"):
                values = {}
                for c in row.findall("{*}c"):
                    value = c.findtext("{*}v")
                    if value:
                        col = re.sub("[0-9]", "", c.get("r"))
                        values[col] = strings[int(value)] if c.get("t") == "s" else value
                if values:
                    rows[int(row.get("r"))] = values
            out[i] = rows
        return out


def cell(r, geo, nrg_cons, unit, time):
    keys = dict(geo=geo, nrg_cons=nrg_cons, unit=unit, time=time)
    index = 0
    for key, size in zip(r["id"], r["size"]):
        pos = 0 if key not in keys else r["dimension"][key]["category"]["index"].get(keys[key])
        if pos is None:
            return None, ""
        index = index * size + pos
    return r["value"].get(str(index)), r.get("status", {}).get(str(index), "")


CODES = dict(p.split(":") for p in (
    "BE:BEL BG:BGR CZ:CZE DK:DNK DE:DEU EE:EST IE:IRL EL:GRC ES:ESP FR:FRA HR:HRV "
    "IT:ITA CY:CYP LV:LVA LT:LTU LU:LUX HU:HUN MT:MLT NL:NLD AT:AUT PL:POL PT:PRT "
    "RO:ROU SI:SVN SK:SVK FI:FIN SE:SWE NO:NOR BA:BIH ME:MNE MK:MKD GE:GEO AL:ALB "
    "RS:SRB TR:TUR").split())


def pair(source, code, group, units):
    raw = [cell(source, code, group, units, "2025-S" + n) for n in "12"]
    if all(v is not None and v > 0 and "C" not in s for v, s in raw):
        return [raw[0][0], raw[1][0], "|".join(s or "-" for v, s in raw)]
    return ["", "", ""]


def main():
    import csv
    import json
    import sys

    source = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT
    power, gas = [json.loads((source / f"euro_{k}.json").read_text()) for k in ("power", "gas")]
    for d in power, gas:
        for k in d["id"]:
            if k not in ("geo", "time", "nrg_cons", "unit"):
                assert len(d["dimension"][k]["category"]["index"]) == 1
        for k, v in [("tax", "X_VAT"), ("currency", "EUR")]:
            assert v in d["dimension"][k]["category"]["index"]
        print(d["label"], d["updated"])
    with (ROOT / "europe.csv").open("w", newline="", encoding="utf-8") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["geo", "ISO3", "country", "band", "first_EUR_kWh", "second_EUR_kWh",
                      "flags", "IG_first_EUR_kWh", "IG_second_EUR_kWh", "IG_flags",
                      "I4_first_EUR_GJ", "I4_second_EUR_GJ", "I4_flags"])
        for code, iso in CODES.items():
            band = "IF"
            p = pair(power, code, "MWH70000-149999", "KWH")
            if not p[0]:
                band = "IE"
                p = pair(power, code, "MWH20000-69999", "KWH")
            if not p[0]:
                continue
            large = pair(power, code, "MWH_GE150000", "KWH")
            g = pair(gas, code, "GJ100000-999999", "GJ_GCV")
            label = power["dimension"]["geo"]["category"]["label"][code]
            out.writerow([code, iso, label, band, *p, *large, *g])
    for number, row, size in [(541, 84, "Very Large"), (581, 65, "Large")]:
        sheet = workbook(source / f"table_{number}.xlsx", [4])[4]
        assert sheet[row]["A"] == size
        print("UK", number, "Q" + str(row), sheet[row]["Q"], sheet[row].get("B"))


if __name__ == "__main__":
    main()
