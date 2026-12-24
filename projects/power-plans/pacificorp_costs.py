"""Which year's dollars are in PacifiCorp's draft 2027 supply-side costs?

Needs openpyxl. Inputs are two public files (links in PACIFICORP_COSTS.md):
  python pacificorp_costs.py 2027_IRP_Supply_Side_Resource_Table_Final.xlsx [ST_workbook.xlsb ...]
The .xlsb files are Phase III "ST Cost Summary" workbooks from the draft workpapers.
"""
import sys, warnings
import openpyxl
from pacificorp_audit import parse_xlsb

warnings.filterwarnings("ignore")
RATE = 1.0218            # Volume I, chapter 7: single annual inflation rate
ROWS = {"Wind": 20, "Solar PV with tracking": 22, "Battery storage": 14, "CC—multi-shaft": 6}

book = openpyxl.load_workbook(sys.argv[1], data_only=True)
infl, cost, table3 = book["Inflation"], book["Cost Breakdown"], book["AEO EMM Table 3"]
base = {table3.cell(r, 12).value: table3.cell(r, 9).value for r in range(2, 40)}  # fixed O&M, 2025 $/kW-yr

print("Inflation sheet: label, factor, power of 1.0218 from 2025")
for c in range(1, 7):
    y, f = infl.cell(1, c).value.year, infl.cell(2, c).value
    print(f"  {y}  {f:.6f}  {'1.0218^%d' % (y - 2025) if abs(f - RATE ** (y - 2025)) < 1e-9 else 'no match'}")

print("\n2030 column of 'Cost Breakdown', $/kW, and the same cost in 2030 dollars")
for name, r in ROWS.items():
    h, fom = cost.cell(r, 8).value, cost.cell(r, 44).value
    print(f"  {name:24s} build {h:8.1f} -> {h * RATE ** 3:8.1f}   fixed O&M {fom:6.2f} -> {fom * RATE ** 3:6.2f}")
print(f"  every entry is multiplied by {RATE ** 2:.4f}; 2030 dollars need {RATE ** 5:.4f} (+{RATE ** 3 - 1:.2%})")

wind = cost.cell(20, 8).value * 0.08218 + cost.cell(20, 44).value
print(f"  wind, annual: {wind:.2f} $/kW-yr (Table 7.4 prints 166.42)")

def rows_by_year(sheet, cat_col, cat, val, cap, year):
    """{year: (value, MW)} summed over one category of a workpaper sheet."""
    out = {}
    for i, r in sheet.items():
        if i and r.get(cat_col) == cat and isinstance(r.get(cap), float):
            y = year(r)
            v, m = out.get(y, (0, 0))
            out[y] = (v + r[val], m + r[cap])
    return out

# New wind added in Base SC, MW at Wyoming and Oregon sites, from its long-term workbook ("Portfolio Data").
# 2035 and 2038 are years in which wind is the only new plant.
SC_WIND = {2035: (94.572, 5.184), 2038: (94.394, 5.174)}
year_of = lambda serial: int((serial - 2) / 365.25) + 1900   # Excel date

for path in sys.argv[2:]:
    print("\nFixed O&M per kW in", path.rsplit("/", 1)[-1])
    wb = parse_xlsb(path)
    gen, bat, build = wb["Generator_by_Category"], wb["Battery_by_Category"], wb["Build Costs"]
    batteries = rows_by_year(bat, 2, "New Battery", 10, 17, lambda r: year_of(r[5]))
    for cat, tech in (("New Wind", "Wind"), ("New Solar", "Solar PV with tracking"), ("New Battery", "Battery storage"),
                      ("New Geothermal", "Geothermal NF EGS / Binary"), ("New Gas", "CC—multi-shaft")):
        data = batteries if cat == "New Battery" else rows_by_year(gen, 1, cat, 11, 28, lambda r: int(r[29]))
        for y in (2030, 2036, 2046):
            if data.get(y, (0, 0))[1] > 0.1 and (cat != "New Gas" or y == 2046):
                print(f"  {cat} {y}: model {data[y][0] / data[y][1]:6.2f}   right year {base[tech] * RATE ** (y - 2025):6.2f}"
                      f"   workbook's year {base[tech] * RATE ** (y - 2028):6.2f}")

    gas = rows_by_year(gen, 1, "New Gas", 11, 28, lambda r: int(r[29]))
    if gas.get(2046, (0, 0))[1] > 10:
        a, b, c = (gas[y][1] for y in (2040, 2045, 2046))
        print(f"New gas, MW: {a:.0f} in 2040, {b:.0f} in 2045, {c:.0f} in 2046; share added in 2046 {(c - b) / c:.0%}")

    # Construction: yearly change in annualized build cost over MW added.
    # Workbook side: build cost x levelized charge without tax credit x location factor ("Modifiers").
    print("Construction, $/kW-year added")
    years = {k: int(v) for k, v in build[3].items() if isinstance(v, float)}
    line = {n: {y: build[r].get(k, 0) for k, y in years.items()} for n, r in (("gen", 5), ("bat", 9))}
    for y in range(2040, 2046):
        mw = batteries[y][1] - batteries[y - 1][1]
        if mw > 1:
            table = cost.cell(14, y - 2022).value * 0.09119 * 1.06
            print(f"  battery {y}: model {(line['bat'][y] - line['bat'][y - 1]) / mw:7.2f}   right year {table * RATE ** 3:7.2f}"
                  f"   workbook's year {table:7.2f}")
    if "2606SC" in str(gen[1].get(0)):
        for y, (wy, oregon) in SC_WIND.items():
            table = cost.cell(20, y - 2022).value * 0.08218 * (0.98 * wy + 1.11 * oregon) / (wy + oregon)
            print(f"  wind {y}: model {(line['gen'][y] - line['gen'][y - 1]) / (wy + oregon):7.2f}   right year {table * RATE ** 3:7.2f}"
                  f"   workbook's year {table:7.2f}")
