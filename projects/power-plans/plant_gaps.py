#!/usr/bin/env python3
"""Look for complete plant-month blanks in annual EIA generation with EPA CO2."""

import argparse
from collections import defaultdict
import csv
from calendar import monthrange
from pathlib import Path
import re
from zipfile import ZipFile

from dte_history import verify, GEN, FUEL
from michigan_cems import write
from tva_observed import rows


def flags(y, folder):
    groups = defaultdict(list)
    for r in rows(verify(folder / f"f923_{y}.zip"), set("ADGNO") | set(GEN + FUEL + ["CR", "CS"])):
        if r.get("A") == "Plant Id":
            assert r["CB"].endswith("January") and r["CM"].endswith("December")
        if r.get("A", "").isdigit() and "CR" in r and r.get("G") and r["A"] != "99999":
            assert r["CS"] == str(y)
            groups[r["A"]].append(r)

    n = 9 if y == 2026 else 12
    for plant, rs in groups.items():
        months = [i + 1 for i, k in enumerate(GEN[:n]) if all(r.get(k) == "." for r in rs)]
        if not months:
            continue
        mwh = sum(float(r["CR"]) for r in rs if r["CR"] != ".")
        if mwh < 100000:
            continue
        for m in months:
            yield dict(
                year=y,
                month=m,
                id=plant,
                name=rs[0]["D"],
                state=rs[0]["G"],
                eia_rows=len(rs),
                movers="/".join(sorted(set(r["N"] for r in rs))),
                fuels="/".join(sorted(set(r["O"] for r in rs))),
                blank_months=len(months),
                all_energy_input_blank=int(all(r.get(FUEL[m - 1]) == "." for r in rs)),
                eia_ytd_mwh=round(mwh, 3),
            )


def epa(y, folder, screen):
    # Only full-plant blanks. The state plus numeric facility ID joins are hypotheses.
    lookup = {(r["state"], r["id"], r["month"]): r for r in screen}
    states = tuple({f'"{r["state"]}",'.encode() for r in screen})
    line_re = re.compile(
        rb'^"([A-Z]{2})","(?:[^"]|"")*",('
        + b"|".join(set(r["id"].encode() for r in screen))
        + rb"),"
    )
    tot = defaultdict(float)
    with ZipFile(verify(folder / f"epacems-{y}.zip")) as z:
        for part in sorted(z.namelist()):
            with z.open(part) as f:
                header = next(csv.reader([next(f).decode()]))
                j = header.index("CO2 Mass (short tons)")
                k = header.index("Heat Input (mmBtu)")
                date, hour, op, gross = (
                    header.index(s) for s in ["Date", "Hour", "Operating Time", "Gross Load (MW)"]
                )
                assert header[:3] == ["State", "Facility Name", "Facility ID"]
                for r in csv.reader(
                    l.decode() for l in f if l.startswith(states) and line_re.match(l)
                ):
                    m = int(r[date][5:7])
                    tot[r[0], r[2]] += float(r[j] or 0)
                    obs = lookup.get((r[0], r[2], m))
                    if obs is None:
                        continue
                    if "epa_name" not in obs:
                        obs.update(
                            epa_name=r[1],
                            hours=set(),
                            no_op_value=0,
                            missing_co2_in_operation=0,
                            op_no_gross=0,
                            gross_mwh=0,
                            co2_short_t=0,
                            heat_mmbtu=0,
                        )
                    assert r[1] == obs["epa_name"] and int(r[date][:4]) == y
                    obs["no_op_value"] += int(not r[op])
                    if float(r[op] or 0) > 0:
                        obs["missing_co2_in_operation"] += int(not r[j])
                        obs["hours"].add((r[date], r[hour]))
                        obs["op_no_gross"] += int(not r[gross])
                        obs["gross_mwh"] += float(r[op]) * float(r[gross] or 0)
                    obs["co2_short_t"] += float(r[j] or 0)
                    obs["heat_mmbtu"] += float(r[k] or 0)
    for r in screen:
        if r.get("co2_short_t", 0) > 0:
            r["hours"] = len(r["hours"])
            assert r["hours"] <= monthrange(y, r["month"])[1] * 24
            for key in ("gross_mwh", "co2_short_t", "heat_mmbtu"):
                r[key] = round(r[key], 3)
            if r["op_no_gross"] or r["no_op_value"]:
                r["gross_mwh"] = ""
            r["epa_ytd_short_t"] = round(tot[r["state"], r["id"]], 3)
            yield r


def report(rows):
    from tva_observed import MT

    for y in sorted(set(int(r["year"]) for r in rows)):
        rr = [r for r in rows if int(r["year"]) == y]
        assert len({(r["id"], r["month"]) for r in rr}) == len(rr)
        clean = [
            r
            for r in rr
            if not any(
                int(r[k]) for k in ("no_op_value", "missing_co2_in_operation", "op_no_gross")
            )
            and int(r["blank_months"]) == 1
        ]
        for tag, g in [("all", rr), ("one gap, no flagged empty fields", clean)]:
            print(
                y,
                tag,
                len(g),
                len({r["id"] for r in g}),
                round(sum(float(r["co2_short_t"]) for r in g) * MT / 1e6, 5),
                flush=True,
            )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--sources", type=Path)
    ap.add_argument("--save", type=Path)
    args = ap.parse_args()
    if args.sources:
        if not args.save:
            ap.error("Use --save with --sources")
        args.save.mkdir(exist_ok=True, parents=True)
        result = []
        for y in (2025, 2023, 2024, 2026, 2022, 2021):
            series = list(epa(y, args.sources, list(flags(y, args.sources))))
            report(series)
            result.extend(series)
        write(
            args.save / "plant_gaps.csv",
            sorted(result, key=lambda r: (r["year"], int(r["id"]), r["month"])),
        )
    else:
        with Path(__file__).with_suffix(".csv").open() as f:
            report(list(csv.DictReader(f)))
