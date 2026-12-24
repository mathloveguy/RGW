"""Do base-year and later-year costs in three utility files agree with one inflation series?

Needs openpyxl, and pdftotext for the Hoosier file. Links are in COST_YEARS.md:
  pdftotext -layout Hoosier-Energy-IRP-Appendix-F-...pdf hoosier.txt
  python cost_years.py tva.xlsx avista.xlsm hoosier.txt
"""
import re, sys, warnings
import openpyxl

warnings.filterwarnings("ignore")
tva, avista, hoosier = sys.argv[1:4]

print("TVA: later-year cost / 2026$ cost, against the hydro uprate series")
ws = openpyxl.load_workbook(tva, data_only=True)["Resource Cost Estimates"]
ratio = {}
for c in range(2, 20):  # columns B to S; row 14 is 2026$, rows 15-39 are 2026-2050
    base = ws.cell(14, c).value
    ratio[ws.cell(13, c).value.replace("\n", " ")] = {
        ws.cell(r, 1).value: ws.cell(r, c).value / base for r in range(15, 40) if ws.cell(r, c).value}
common = ratio["Hydro Uprate"]
for name, d in ratio.items():
    y = min(d)
    same = [t for t in d if abs(d[t] / common[t] - 1) < 1e-6]
    print(f"  {name:32s} first year {y} factor {d[y]:.4f} common {common[y]:.4f} "
          f"gap {d[y] / common[y] - 1:+.2%}  years on series {len(same)}/{len(d)}")

print("\nAvista: 'DATA (Nominal)' = 'DATA (Real)' x CPI factor(year) / CPI factor(base year in column G)")
book = openpyxl.load_workbook(avista, data_only=True)
real, nominal = book["DATA (Real)"], book["DATA (Nominal)"]
year = {c: nominal.cell(1, c).value for c in range(13, 94)}
cpi = {y: nominal.cell(3, c).value for c, y in year.items()}
for start, name in ((98, "capital cost"), (144, "capital cost 2"), (190, "variable O&M"),
                    (328, "fixed O&M"), (374, "fixed O&M 2"), (558, "production tax credit")):
    rows, cells, fails, bases = 0, 0, 0, set()
    for r in range(start, start + 44):
        base = real.cell(r, 7).value
        used = [(c, y) for c, y in year.items() if real.cell(r, c).value]
        for c, y in used:
            cells += 1
            fails += abs(nominal.cell(r, c).value / (real.cell(r, c).value * cpi[y] / cpi[base]) - 1) > 1e-6
        rows += bool(used)
        bases |= {base} if used else set()
    print(f"  {name:22s} rows {rows:3d} cells {cells:5d} fails {fails}  base years {sorted(bases)}")

print("\nHoosier: nominal row / 2021$ row, against the page's own 'Nominal Escalator' row")
number = lambda s: [float(x.strip(" $%").replace(",", "")) for x in re.findall(r"\$?\s*[\d,]*\.?\d+%?", s)]
pairs = worst = 0
for page, text in enumerate(open(hoosier).read().split("\f"), 1):
    escalator, base = [], {}
    for line in text.split("\n"):
        if m := re.match(r"\s*Nominal Escalator[^)]*\)\s+0\.00\s+-\s+(.*)", line):
            escalator, base = number(m[1]), {}
        elif m := re.match(r"\s*(.+?)\s{2,}\$/\S+\s+(Real 2021\$|Nominal)\s+(.*)", line):
            if m[2] != "Nominal":
                base[m[1]] = number(m[3])
            elif m[1] in base:
                a, b = base[m[1]], number(m[3])
                n = min(len(a), len(b))
                gap = [q / (p * e) - 1 for p, q, e in zip(a[-n:], b[-n:], escalator[-n:]) if p]
                pairs += 1
                if max(map(abs, gap)) > 0.012:  # half of one year's 2.5%
                    first = 2021 + len(escalator) - 1 - n
                    print(f"  FAIL PDF p. {page} {m[1]}: 2028 real {a[2028 - first]} nominal {b[2028 - first]} "
                          f"expected {a[2028 - first] * escalator[-n:][2028 - first]:.2f}; "
                          f"2050 real {a[-1]} nominal {b[-1]} expected {a[-1] * escalator[-1]:.2f}")
                else:
                    worst = max(worst, max(map(abs, gap)))
print(f"  {pairs} pairs compared; largest gap in the passing pairs {worst:.2%} (printed values are rounded)")
