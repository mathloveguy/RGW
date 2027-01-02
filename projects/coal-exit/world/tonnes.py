#!/usr/bin/env python3
"""Order-of-magnitude CO2 that passes through each coal decision.

Reads decisions.csv beside this file and prints Markdown tables.
  TWh/yr = GW x capacity factor x 8.76   (or the twh column when it is filled)
  Mt/yr  = TWh/yr x tonnes CO2 per MWh
  Gt     = Mt/yr x years to 2040 / 1000
These are gross stack emissions. They are not forecasts of avoided CO2.
Rows overlap (see the overlaps column), so they must not be added up.
Standard library only. Run: python3 tonnes.py
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OPEN = ("open_route", "open_window", "open_english", "open_precedent")


def num(row, key):
    return float(row[key]) if row[key].strip() else None


def twh(row, prefix=""):
    direct = num(row, prefix + "twh")
    if direct is not None:
        return direct
    gw = num(row, prefix + "gw")
    return None if gw is None else gw * num(row, "cf") * 8.76


def main():
    with open(os.path.join(HERE, "decisions.csv"), newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        t = num(r, "t_per_mwh")
        r["mt"] = twh(r) * t
        r["gt"] = r["mt"] * num(r, "years_to_2040") / 1000
        r["open"] = sum(int(r[k]) for k in OPEN)
        s = twh(r, "slice_")
        r["slice_mt"] = None if s is None else s * t * num(r, "slice_years")

    print("Tonnes that pass through each decision (gross; rows overlap)\n")
    print("| ID | Arithmetic | Mt/yr | Years | Gt to 2040 |\n|---|---|---:|---:|---:|")
    for r in sorted(rows, key=lambda r: -r["gt"]):
        how = (f'{r["twh"]} TWh x {r["t_per_mwh"]}' if r["twh"] else
               f'{r["gw"]} GW x {r["cf"]} x 8.76 x {r["t_per_mwh"]}')
        print(f'| {r["id"]} | {how} | {r["mt"]:.0f} | {r["years_to_2040"]} | {r["gt"]:.2f} |')

    print("\nOpenness, 0 to 4 (route, 2027 window, English, precedent; our judgement)\n")
    for r in sorted(rows, key=lambda r: (-r["open"], -r["gt"])):
        print(f'{r["open"]}  {r["id"]}  ' + "".join(r[k] for k in OPEN))

    print("\nSize of one case an outsider could address (assumed; not a forecast)\n")
    for r in rows:
        size = "none claimed" if r["slice_mt"] is None else f'{r["slice_mt"]:.0f} Mt in total'
        print(f'{r["id"]}  {size}  ({r["slice"]})')


if __name__ == "__main__":
    main()
