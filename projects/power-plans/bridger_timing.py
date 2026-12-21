#!/usr/bin/env python3
"""Separate the two transition dates in PacifiCorp's Bridger comparisons."""
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from pacificorp_dispatch import FUTURES, MT, SOURCE, YEARS, delta, load, pv, total, parse_xlsb


def phases(z):
    """Aggregate only the Bridger 3/4 rows, including the jurisdictional copies."""
    for id_ in ("342792", "343417", "342767"):
        name, = [n for n in z.namelist() if "/LT/" in n and "PhaseIII" in n
                 and " - "+id_+" " in n and n.endswith(".xlsb")]
        w = parse_xlsb(BytesIO(z.read(name)))["Portfolio Data"]
        print(name)
        prev = None
        for year in YEARS:
            mix = [sum(r[7] for i, r in w.items() if i and r[4] == group and r[5] == year
                       and ("JimBridger 3" in r[3] or "JimBridger 4" in r[3]))
                   for group in ("Coal", "Unallocated Coal", "Coal-Conversions")]
            if prev is None or max(abs(a-b) for a,b in zip(prev,mix)) > 1:
                print(year, "coal, unallocated coal, converted MW", *(round(x,3) for x in mix))
            prev = mix


def timing(data):
    for f in FUTURES:
        ret = data["BDG Retire", f]
        gas = data["BDG GCV", f]
        base = data["Base MN", f]
        print(f, "direct Mt (total, 27-30, 31-32, 33-46), purchase proxy Mt, ST $M,"
                 " ENS GWh, wind/coal/gas TWh")
        for label, row in [("retire-MN",delta(ret,base)), ("convert-MN",delta(gas,base)),
                           ("retire-convert",delta(ret,gas))]:
            metric = [total(part,"co2_short_t")*MT for part in
                      (row,row[:4],row[4:6],row[6:])]
            adjusted = metric[0] + .428*total(row,"purchase")/1000
            print(label, *(round(n,4) for n in [*metric,adjusted,pv(row,"st_musd"),
                                               total(row,"ens"),total(row,"wind")/1000,
                                               total(row,"coal")/1000,
                                               (total(row,"gas")+total(row,"conversions"))/1000]))


if __name__=="__main__":
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("--archive",type=Path)
    opts=ap.parse_args()
    if opts.archive:
        with ZipFile(opts.archive) as archive:
            phases(archive)
    timing(load(SOURCE))
