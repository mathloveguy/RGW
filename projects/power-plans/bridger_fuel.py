#!/usr/bin/env python3
"""Check simultaneous fuel requirements with existing MWOP 7360 service only.

Run alongside pacificorp_dispatch.py with the December 15 workpaper archive.
The FT term and tariff inputs come from BRIDGER_FUEL.md.
"""

from argparse import ArgumentParser
from io import BytesIO
from zipfile import ZipFile

from pacificorp_dispatch import parse_xlsb
from bridger_cost import read

PAC = 178_000
IDAHO = 89_000
MONTHLY = 1.62


def proposed(z, design):
    (name,) = [
        n
        for n in z.namelist()
        if "/LT/" in n and "PhaseIII" in n and f" - {design} " in n and n.endswith(".xlsb")
    ]
    table = parse_xlsb(BytesIO(z.read(name)))["Portfolio Data"]
    for year in [2031, 2032, 2033, 2034]:
        # Match Oregon and other allocations once. Ignore residuals below 1 MW.
        fleet = [
            sum(
                r[7]
                for i, r in table.items()
                if i
                and r[5] == year
                and r[4] == "Coal-Conversions"
                and f"JimBridger {unit}" in r[3]
                and r[7] > 1
            )
            for unit in (1, 2, 3, 4)
        ]
        mw = sum(fleet)
        print(
            design,
            year,
            "unit MW",
            *(round(m, 3) for m in fleet),
            "24h maximum net MMBtu/MWh",
            round(PAC / (24 * mw), 3),
            "short at 10 MMBtu/MWh, Dth/day",
            round(max(0, 240 * mw - PAC)),
        )


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("archive")
    args = ap.parse_args()
    print(
        "Annualized gross reservations before usage and offsets, dollars",
        *(round(q * MONTHLY * 12) for q in (PAC, IDAHO)),
    )
    print("Company NPC change per lost MWh", round(17_800_000 / 528_000, 2))
    print(
        "Full reservation volume relative to permit analogues",
        round((PAC + IDAHO) * 365 / (2 * 21_900_000), 3),
    )
    with ZipFile(args.archive) as z:
        for design in ("342767", "342792", "343417"):
            proposed(z, design)
        data = read(z, "Base SC", "MN")["Generator_by_Category"]
        (row,) = [
            row for i, row in data.items() if i and row[1] == "Coal-Conversions" and row[29] == 2031
        ]
        unit_cost = row[18] / row[5]  # Thousand dollars over GWh
        print(
            "Base SC 2031 in MN, Coal-Conversions, total cost ($000), GWh and $/MWh",
            row[18],
            row[5],
            unit_cost,
        )
        assert round(unit_cost, 3) == 68.604
