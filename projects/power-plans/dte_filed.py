#!/usr/bin/env python3
"""Audit DTE's 2026 filing and November 6 revisions. See DTE_CAPTURE.md."""
import argparse
import calendar
import csv
import hashlib
from pathlib import Path
import re
from subprocess import check_output

YEARS = range(2027, 2047)
HERE = Path(__file__).resolve().parent
HASHES = {
    8: 'e397f77cf4c5a0f8105472bbcd24ddaa4273a6f7b855b907fd4dfe0f5b601273',
    13: '86d97349ca143366bb31edad3c79d475c8a0d8d5840a832f9101bcf2454d4c5c',
    15: 'af13c1783aeb737dc9b0a75f762e3ba48f036b7525cf677a8ee19849053eecc7',
    96: 'bbe2dfff9237752843e1266e388e8ba488752f0eee1cd1fb09f52755aa869984',
}


def number(text):
    return int(text.replace(",", "").replace("(", "-").replace(")", ""))


def source(folder):
    """Pin the exact files, including the scanned Stansell tables read visually."""
    documents = {}
    for filing, hashcode in HASHES.items():
        pdf = folder / f"U-22168-{filing:04d}.pdf"
        if hashlib.sha256(pdf.read_bytes()).hexdigest() != hashcode:
            raise ValueError(f"Review changed source {pdf}")
        if filing in (13, 96):
            documents[filing] = check_output(
                ["pdftotext", "-layout", str(pdf), "-"], text=True
            ).split("\f")
    return documents


def extract(folder):
    docs = source(folder)

    def cost(page, width):
        text = docs[13][page - 1]
        assert "7.00%" in text
        rows = [[number(x) for x in row.split()] for row in text.splitlines()
                if re.match(r"^\s*\d+\s+20\d\d\s+", row)]
        assert [row[1] for row in rows] == list(YEARS)
        assert all(len(row) == width for row in rows)
        return rows

    plans, loads = cost(126, 6), cost(127, 9)
    assert [r[3] for r in plans] == [r[2] for r in loads]
    head = ("year prior proposed proposed_d proposed_pv no_google ng_d ng_pv "
            "neither neither_minus_ng_d neither_minus_ng_pv").split()
    data = dict(zip(head, zip(*(r[1:] + s[3:] for r, s in zip(plans, loads))), strict=True))

    # A-2.5. Lines 12, 13 and 20 wrap onto a continuation row.
    clean = docs[13][127]
    assert "A-2.5" in clean
    for key, prefix in (
        ("sales", "5 Current Year Weather Normalized Sales"),
        ("renew_owned", "Green Pricing Energy"),
        ("renew_ppa", "Voluntary Green Pricing 2,397,150"),
        ("voluntary", "15 Voluntary Green Pricing"),
        ("nuclear","19 Company Owned Nuclear"),
        ("other", "0 0 0 1,096,660"),
        ("total_clean", "22 Total Clean Energy"),
    ):
        line, = [r for r in clean.splitlines() if " ".join(r.split()).startswith(prefix)]
        data[key] = [number(x) for x in line.split()[-20:]]

    # A-15 revised. Preserve blanks before operation for new units.
    summary = docs[96][107].split("Nitrogen Oxides")[0]
    for idx, p in enumerate([80, 87, 94, 101], 1):
        block = docs[96][p-1].split("Nitrogen Oxides")[0]
        row, = [r for r in summary.splitlines() if r.split()[:2] == ["Portfolio",str(idx)]]
        total, = [r for r in block.splitlines() if r.split()[:1] == ["Total"]]
        assert row.split()[2:] == total.split()[1:]
        data[f"p{idx}"] = [number(x) for x in row.split()[2:]]
        if idx > 2:
            continue
        header, = [r for r in block.splitlines() if r.split()[:2] == ["2027","2028"]]
        ends = [m.end() for m in re.finditer(r"20\d\d", header)]
        assert len(ends) == 20
        for key, label in (
            ("blue_water","Blue_Water_Energy_Center"),
            ("cc1", ("2022 IRP " if idx == 1 else "")+"Combined Cycle - 1 1x1"),
            ("cc2","Combined Cycle - 2 1x1"),
        ):
            row, = [r for r in block.splitlines() if r.lstrip().startswith(label)]
            cells = [""] * 20
            for m in re.finditer(r"[\d,]+", row):
                if m.end() < 32:
                    continue
                col = min(range(20), key=lambda i: abs(ends[i]-m.end()))
                assert abs(ends[col]-m.end()) < 5 and cells[col] == ""
                cells[col] = number(m.group())
            data[f"p{idx}_{key}"] = cells
    assert all(len(xs) == 20 for xs in data.values())
    return [dict(zip(data, xs)) for xs in zip(*data.values())]


def annual(data):
    """A-2.5 accounting only. This computation never uses A-15 dispatch."""
    for r in data:
        y = r["year"]
        assert r["total_clean"] == sum(r[k] for k in
                ("renew_owned", "renew_ppa", "voluntary", "nuclear", "other"))
        if y < 2035:
            continue
        ratio = 0.8 if y < 2040 else 1
        rest = r["total_clean"] - r["other"]
        required = max(0, ratio*r["sales"] - rest)
        hours = 24 * (365 + calendar.isleap(y))
        beyond_cogen = max(0, required - hours * 138)
        yield dict(year=y, target_pct=int(100*ratio), other_mwh=r["other"],
                   other_min_mwh=round(required, 1),
                   other_min_pct=round(100*required/r["other"], 3),
                   min_beyond_cogen_mwh=round(beyond_cogen, 1),
                   livingston_only_min_cf_pct=round(100*beyond_cogen/(hours*1374), 3),
                   gap_at_90pct_mwh=round(max(0, beyond_cogen-0.9*1374*hours), 1))


def report(data):
    assert [r["year"] for r in data] == list(YEARS)
    for name in ["proposed","ng","neither_minus_ng"]:
        pv = err = 0
        for i,r in enumerate(data):
            pv += r[name+"_d"] / 1.07**i
            err += .5 / 1.07**i
            assert abs(pv-r[name+"_pv"]) <= err + 0.5
        print(name,"$million PV from rounded annual deltas",round(pv,3))
    for key in ("no_google","proposed","neither","prior"):
        print(key, round(sum(r[key]/1.07**i for i,r in enumerate(data)),3), "$million PV")
    for period in (data[:9], data[9:], data, data[-7:]):
        print("years",period[0]["year"],period[-1]["year"])
        for key in ("","_blue_water","_cc1","_cc2"):
            a,b = [sum((r[f"p{i}{key}"] or 0) for r in period) for i in (1,2)]
            print(" ",key or "portfolio",a,b,b-a,"CO2 tons")
    for end in [2035,2036,2039,2046]:
        residue = sum(r["p2_cc1"]+r["p2_cc2"] for r in data if 2035<=r["year"]<=end)
        print("2035 through",end, "new CC tons", residue, "9x", 9*residue, "19x", 19*residue)
    risk = list(annual(data))
    print("minimum line 20 in 2040-46 (TWh)", sum(x["other_min_mwh"] for x in risk[-7:])/1e6)
    print("lower bound beyond 138 MW (TWh)", sum(x["min_beyond_cogen_mwh"] for x in risk[-7:])/1e6)


def write(folder, file, rows):
    with (folder/file).open("w", newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", type=Path, help="folder with four public DTE PDFs")
    parser.add_argument("--save", type=Path, help="write derived CSVs to this folder")
    args = parser.parse_args()
    if args.pdf:
        records = extract(args.pdf)
    else:
        with (HERE/"dte_filed.csv").open() as f:
            records = [{k: int(v) if v else "" for k,v in row.items()}
                       for row in csv.DictReader(f)]
    report(records)
    if args.save:
        write(args.save,"dte_filed.csv",records)
        write(args.save,"dte_clean.csv",list(annual(records)))
