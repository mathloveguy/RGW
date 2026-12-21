"""Audit DTE U-22168 A-2.4, A-7.2 and A-19 plus U-22057 A-21 and A-26 from pdftotext -layout files.

Run python3 dte_rates.py INPUT_DIR [--annual] for the PV reconciliation or CSV.
"""
import csv
import sys
from pathlib import Path
from statistics import mean

YEARS = range(2027, 2047)


def number(s):
    value = s.replace(",", "").replace("(", "-").rstrip(")%")
    return float(value) / (100 if s.endswith("%") else 1)


def pv(series):
    return sum(x / 1.07**i for i, x in enumerate(series))


def table(page, lines, cols):
    data = {}
    for line in page.splitlines():
        cells = line.split()
        if cells and cells[0].isdigit() and int(cells[0]) in lines:
            data[int(cells[0])] = [number(x) for x in cells[-cols:]]
    assert set(data) == set(lines)
    return data


def compare_rep(folder, rate, bundled):
    """Compare only the common 19 years. REP totals cover a different period."""
    p = (folder / "U-22057-0001.txt").read_text().split("\f")
    keep = (12,13,14,16,17,18,20,21)
    d = {k: [] for k in keep}
    for page, width in [(p[80],10),(p[81],11)]:
        rows = table(page.replace("$",""), keep, width)
        for k in keep:
            d[k].extend(rows[k])
    assert d[12] == d[13]
    print("REP totals, all years 2026-45, $million", {k: v[-1] for k,v in d.items()})
    sales = table(p[195],range(14,33),12)
    mismatches = []
    for j,year in enumerate(range(2027,2046)):
        yr,homes,_,_,large,_,_,_,all_sales,*_ = sales[j+14]
        assert (yr,homes,large,all_sales) == tuple(bundled[j+26][i] for i in (0,1,4,6))
        assert year == yr
        k = j+1
        with_dg = sales[j+14][-1]
        assert abs(d[16][k]-d[12][k]*(1-large/with_dg)) <= 1
        if abs(d[16][k]-d[12][k]*(1-large/all_sales)) > 1:
            mismatches.append(year)
        assert abs(d[16][k]-d[17][k]-d[20][k]) <= 1
        assert abs(d[17][k]-d[18][k]-d[21][k]) <= 1
    print("Years outside $1m tolerance without DG outflows",mismatches)
    for rep,irp in [(20,33),(21,8)]:
        r = d[rep][1:20]
        m = rate[irp][:19]
        diff = [a-b for a,b in zip(m,r)]
        print("REP A-26",rep,"vs IRP A-19",irp,"2027-45 PV",
              round(pv(r),2),round(pv(m),2),"annual difference, $million",diff)


def main(folder, annual):
    files = [folder / f"U-22168-{n:04d}.txt" for n in (13, 15)]
    costs, exhibits = [p.read_text().split("\f") for p in files]
    assert "7.00%" in costs[126]
    a24 = table(costs[126], range(3, 23), 8)
    bundled = table(exhibits[228], range(26, 46), 10)
    lines = [3, 5, 6, 8, 10, 11, 13, 18, 20, 21, 23, 26, 30, 31, 33, 35, 36, 38,
             43, 46, 51, 61]
    classes = [table(p, lines, 20) for p in exhibits[402:406]]
    r = classes[0]
    assert r[20] == r[21] == r[46] and r[6] == r[30] and r[11] == r[35]
    rows = []
    for j, year in enumerate(YEARS):
        yr, both, oacs, _, _, neither, _, _ = a24[j + 3]
        yr2, homes, _, _, large, _, sales, *_ = bundled[j + 26]
        assert yr == yr2 == year and homes == r[46][j]
        assert (neither, oacs, both) == (r[5][j], r[6][j], r[31][j])
        assert abs(homes / sales - r[38][j]) < 0.0001
        production = both * r[36][j] - oacs * r[35][j]
        compliance = r[33][j] * r[38][j]
        class_sum = sum(t[43][j] - t[3][j] for t in classes)
        assert abs(class_sum - (both - neither + r[8][j] + r[33][j])) <= 5
        rows.append(dict(
            year=year,
            joint_portfolio_m=both - neither,
            joint_compliance_m=r[8][j] + r[33][j],
            joint_class_sum_m=class_sum,
            joint_residential_m=r[43][j] - r[3][j],
            google_residential_m=r[43][j] - r[18][j],
            google_production_residential_m=production,
            google_compliance_residential_m=compliance,
            google_compliance_excl_large_residential_m=r[33][j] * homes / (sales - large),
            joint_residential_cents_kwh=r[51][j] - r[23][j],
        ))
    if annual:
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow(rows[0])
        writer.writerows([round(x, 5) for x in row.values()] for row in rows)
        return

    compare_rep(folder, r, bundled)
    print("PV by field, $million from rounded annual tables, additions positive")
    totals = {k: pv(row[k] for row in rows) for k in rows[0] if k.endswith("_m")}
    for name, total in totals.items():
        print(name, round(total, 2))
    print("PV published portfolio, Google then OACS removal signs reversed",
          -a24[22][4], -a24[22][7])
    print("PV residential, 2027–31", round(pv(row["joint_residential_m"] for row in rows[:5]), 2))
    print("PV by class, joint", [round(pv(t[43]) - pv(t[3]), 2) for t in classes])
    print("Mean cents/kWh, neither, OACS, both, updated 2022",
          [round(mean(r[k]), 4) for k in (23, 26, 51, 61)])
    production = totals["google_production_residential_m"]
    adjustment = totals["google_compliance_residential_m"]
    print("Line 33 magnitude to break even", f"{-production / adjustment:.2%}")
    shift = -(production + adjustment) / pv([0, 0] + r[31][2:])
    print("Alternative increase to line 36 from 2029, percentage points", round(100 * shift, 3))


if __name__ == "__main__":
    main(Path(sys.argv[1]), "--annual" in sys.argv[2:])
