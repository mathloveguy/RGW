"""N2O from South Korea's one adipic acid plant (Onsan), by subtraction between two official tables. See KOREA_ADIPIC.md.

python3 -I korea_adipic.py    (standard library; reads korea_adipic.csv beside this file)

The 1996-guideline table's chemical N2O covers nitric + adipic acid (GWP 310). The 2006-guideline table gives nitric
acid alone (GWP 265). Adipic N2O = chem_1996/310 - nitric_2006/265. For 2021-2023 the 1996 table still carries the
2025 edition's nitric values, so those are used.
"""
import csv
import os

s = {}
for r in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "korea_adipic.csv"))):
    s.setdefault(r["series"], {})[int(r["year"])] = float(r["value"])
old, new = s["nitric_2006gl_2025ed"], s["nitric_2006gl"]
nitric = {y: old[y] if y in (2021, 2022, 2023) else new[y] for y in new}
co = {**s["company_total_solvay_korea"], **s["company_total_basf_pp_korea"]}
print("year  adipic t N2O  combined line kt CO2e (t N2O)  rest (caprolactam) t  chemical N2O kt CO2e  company t CO2e")
ad = {}
for y in sorted(nitric):
    ad[y] = 1000 * (s["chem_n2o_1996gl"][y] / 310 - nitric[y] / 265)
    c = s["combined_line_2006gl"][y]
    print(f"{y}  {ad[y]:9.1f}  {c:9.2f} ({c/.265:8.1f})  {c/.265-ad[y]:8.1f}  {s['chem_n2o_2006gl'][y]:9.2f}  {co.get(y, '')}")
print("rounding error of the subtraction: about", round(1000 * (.005 / 310 + .005 / 265), 2), "t")
for y in (2004, 2005):
    print(y, "implied output at 300 kg/t:", round(ad[y] / .3), "t acid; Mt CO2e", round(ad[y] * 265 / 1e6, 2))
print("mean 2004-05 t N2O", round((ad[2004] + ad[2005]) / 2), " Mt CO2e", round((ad[2004] + ad[2005]) * 265 / 2e6, 1))
print("range 2013-2024 t N2O:", round(min(ad[y] for y in range(2013, 2025)), 1), "to", round(max(ad[y] for y in range(2013, 2025)), 1))
ceil = co[2025] / 265
print("2025 company total if all N2O:", round(ceil), "t N2O = untreated output of", round(ceil / .27), "t acid at 270 kg/t")
for out in (50e3, 100e3):
    print(f"destroyed share at {out:.0f} t output, 270 kg/t: at least {100*(1-ceil/(out*.27)):.1f}% (company total 2025),"
          f" {100*(1-ad[2024]/(out*.27)):.2f}% (inventory 2024)")
print("allowances to buy if the unit stopped, 2004-05 formation, at 29,750 won: bn won", round((ad[2004] + ad[2005]) / 2 * 265 * 29750 / 1e9))
