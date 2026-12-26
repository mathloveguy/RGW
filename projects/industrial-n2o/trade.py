"""Foreign leverage over N2O from China's adipic acid (AA): trade, border carbon price, footprints. See TRADE.md.

python3 -I trade.py    (standard library; reads trade_eu_imports.csv beside this file)

trade_eu_imports.csv: Eurostat Comext, dataset DS-045409, updated 16 December 2026, fetched 25 December 2026 from
https://ec.europa.eu/eurostat/api/comext/dissemination/statistics/1.0/data/DS-045409
  ?format=JSON&lang=EN&freq=M&reporter=EU27_2020&partner=CN&product=29171200&flow=1
  &indicators=QUANTITY_IN_100KG&indicators=VALUE_IN_EUROS&sinceTimePeriod=2022-01
(annual rows: freq=A, partner also EXT_EU27_2020 = all non-EU, product also 39081000 = polyamides 6, 11, 12, 6,6 and others).
CN 2917 12 00 is adipic acid with its salts and esters. Quantities were divided by 10 to give tonnes.
"""
import csv
import os

GWP, GWP_EU = 273, 265                 # footprints; EU ETS and CBAM (Reg. 2025/2547, point G)
OWN, IPCC = 0.257, 0.300               # t N2O formed per t AA: Huafon's own ratio; IPCC default
HUAFON_OUT, HUAFON_TREATED = 1_365_000, 92_400   # t AA in 2025; t N2O, two units at the appraised amount (HUAFENG.md)
CHINA_OUT = {2023: 2.30e6, 2024: 2.56e6, 2025: 2.57e6}              # Huafon annual reports
CHINA_EXP = {2022: 402e3, 2023: 448e3, 2024: 490.1e3, 2025: 532.9e3}  # customs via trade press, search only
FX = 7.1768                            # yuan per euro (ROUTES.md)
PRICE = 82.32                          # EUR/t CO2e, CBAM certificate, Q3 2026 (search only)
BENCH = 1.40                           # allowances per t AA, 2026-2030 (Reg. 2026/1412)
FIRST = 0.979                          # share of free allocation kept in year 1 for newly added sectors (July 2026 proposal)

rows = list(csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "trade_eu_imports.csv"))))
for r in rows:
    r["t"], r["eur"] = float(r["tonnes"]), float(r["eur"])
aa = [r for r in rows if r["cn8"] == "29171200"]
month = {r["period"]: r for r in aa if "-" in r["period"]}
year = {(r["period"], r["partner"]): r for r in aa if "-" not in r["period"]}
mt = lambda t, ef=OWN, g=GWP: t * ef * g / 1e6

print("1. EU imports of AA from China")
for y in range(2022, 2026):
    c, e = year[str(y), "CN"], year[str(y), "EXT_EU27_2020"]
    print(f"  {y}: {c['t']:,.0f} t, EUR {c['eur'] / c['t']:,.0f}/t, {100 * c['t'] / e['t']:.0f}% of non-EU imports")
def total(a, b):
    m = [r for p, r in month.items() if a <= p <= b]
    return len(m), sum(r["t"] for r in m), sum(r["eur"] for r in m)
for a, b in (("2024-01", "2024-10"), ("2025-01", "2025-10"), ("2026-01", "2026-10"), ("2024-11", "2025-10"),
             ("2025-11", "2026-10"), ("2026-06", "2026-10")):
    n, t, e = total(a, b)
    print(f"  {a} to {b} ({n} months): {t:,.0f} t, EUR {e / t:,.0f}/t, {t / n * 12:,.0f} t a year at that rate")
_, now, now_eur = total("2025-11", "2026-10")
eu_price = month["2026-10"]["eur"] / month["2026-10"]["t"]
print(f"  October 2026 price before duty: EUR {eu_price:,.0f}/t; with 29.1% duty adds EUR {0.291 * eu_price:,.0f}")
pa = {r["period"]: r["t"] for r in rows if r["cn8"] == "39081000"}
print("  EU imports of polyamides (CN 3908 10 00, mixed) from China, t:", {k: round(v) for k, v in pa.items()})

print("\n2. China's exports and embedded N2O, Mt CO2e a year, if nothing is treated (257 / 300 kg per t)")
for y, t in CHINA_EXP.items():
    share = f"{100 * t / CHINA_OUT[y]:.0f}% of output" if y in CHINA_OUT else ""
    eu = year[str(y), "CN"]["t"]
    print(f"  {y}: {t / 1e3:.0f} kt, {share}; {mt(t):.0f}-{mt(t, IPCC):.0f} Mt; EU share {100 * eu / t:.0f}%"
          f" ({mt(eu):.1f}-{mt(eu, IPCC):.1f} Mt)")
dec, rise = 46085.82, 1.305            # t in December 2025 and its rise on November; Jan-Sep 417,957.9; Jan-Oct 451,000
print(f"  Check on 2025: Jan-Oct 451,000 + Nov {dec / rise:,.0f} + Dec {dec:,.0f} = {451000 + dec / rise + dec:,.0f} t")
print(f"  January-August 2026: Turkey 48,000 t is 16.7%, so total about {48000 / 0.167:,.0f} t")
print(f"  EU in 2025 as share of China's output: {100 * year['2025', 'CN']['t'] / CHINA_OUT[2025]:.1f}%; "
      f"last 12 months: {now:,.0f} t, {100 * now / CHINA_OUT[2025]:.1f}%, {mt(now):.1f}-{mt(now, IPCC):.1f} Mt")
treated = HUAFON_TREATED / (HUAFON_OUT * OWN)
treated_ipcc = HUAFON_TREATED / (HUAFON_OUT * IPCC)
h = 0.40 * CHINA_EXP[2024]
print(f"  Huafon exports, over 40% of China's in 2024: at least {h / 1e3:.0f} kt, "
      f"{100 * h / (1_355_000 * 0.9496):.0f}% of its output; untreated {mt(h):.0f}-{mt(h, IPCC):.0f} Mt; "
      f"with two units working fully ({100 * treated_ipcc:.0f}-{100 * treated:.0f}% destroyed) "
      f"{mt(h) * (1 - treated):.0f}-{mt(h, IPCC) * (1 - treated_ipcc):.0f} Mt")

print("\n3. CBAM charge on AA, EUR per t, N2O only, at EUR %.2f; price before duty EUR %.0f" % (PRICE, eu_price))
def charge(e, keep):
    return max(e - BENCH * keep, 0) * PRICE
for name, ef, cut in (("untreated, 300 kg", IPCC, 0), ("untreated, 257 kg", OWN, 0),
                      ("Huafon site, two units full", OWN, treated), ("90%", IPCC, .9), ("95%", IPCC, .95),
                      ("98%", IPCC, .98), ("99%", IPCC, .99)):
    e = ef * (1 - cut) * GWP_EU
    print(f"  {name}: {e:.2f} t CO2e/t; first year {charge(e, FIRST):,.0f}; no free allocation {charge(e, 0):,.0f}"
          f" ({charge(e, FIRST) / eu_price:.2f}x and {charge(e, 0) / eu_price:.2f}x the price)")
print(f"  Break-even: no charge in year one below {1000 * BENCH * FIRST / GWP_EU:.1f} kg N2O per t"
      f" ({100 * (1 - BENCH * FIRST / GWP_EU / IPCC):.1f}% destroyed)")
print(f"  Nitric acid, China default 3.02 +1%: EUR {3.02 * 1.01 * PRICE:.0f}/t before free allocation")
usd = 60
print(f"  US bill S. 3523, $60/t, untreated, if the baseline were 10 kg per t: ${(IPCC - 0.010) * GWP * usd:,.0f} per t")

print("\n4. Would losing the EU market pay for treatment at Huafon?")
yuan = eu_price * FX
for name, m in (("overseas margin, all products 17.23%", .1723), ("basic chemicals margin 3.92%", .0392)):
    g = yuan * m
    print(f"  {name}: {g:,.0f} yuan/t; all of China's EU sales in the last 12 months {now * g / 1e6:.0f} M yuan; "
          f"treatment at 152 / 1,045 M yuan a year equals {152e6 / g / 1e3:.0f} / {1045e6 / g / 1e3:,.0f} kt of sales")
print("  Credited, treated lines, annual rate, kt:", end=" ")
lines = {"Zhonghao 1": (66066 + 27762, 234), "Shenma 3-4": (27428 + 24576, 159), "Haoyuan 1": (41339 + 27163, 156)}
s = 0
for n, (t, d) in lines.items():
    s += t / d * 365
    print(f"{n} {t / d * .365:.0f};", end=" ")
print(f"sum {s / 1e3:.0f}, or {s / now:.0f}x EU imports from China in the last 12 months")

print("\n5. N2O in products, kg CO2e per kg (GWP 273), at 257 (300) kg per t formed")
AA, HMDA, W = 146.14, 116.21, 18.015
diol = (2 * 62.07 + 90.12) / 3         # ethylene glycol and butanediol 2:1 (patent US20070179208A1)
unit = AA + diol - 2 * W
n = (2000 - diol) / unit               # polyol of molar mass 2,000
polyol = n * AA / 2000
use = {"adipic acid": 1, "nylon 6,6 salt": AA / (AA + HMDA), "nylon 6,6 polymer": AA / (AA + HMDA - 2 * W),
       "polyester polyol": polyol, "PU sole, 60% polyol": .6 * polyol, "spandex on PTMG": 0}
for k, u in use.items():
    f = lambda cut, ef: u * ef * (1 - cut) * GWP
    print(f"  {k}: {u:.3f} kg AA; none {f(0, OWN):.1f} ({f(0, IPCC):.1f}); 80% {f(.8, IPCC):.1f}; 90% {f(.9, IPCC):.1f}; "
          f"95% {f(.95, IPCC):.1f}; 98% {f(.98, IPCC):.1f}; gap to a 95% dataset {f(0, OWN) - f(.95, IPCC):.0f}-"
          f"{f(0, IPCC) - f(.95, IPCC):.0f}; to 80% {f(0, OWN) - f(.8, IPCC):.0f}-{f(0, IPCC) - f(.8, IPCC):.0f}")
print(f"  PU sole at 50-65% polyol: {.5 * polyol:.2f}-{.65 * polyol:.2f} kg AA per kg")
for w in (.25, .30, .35):
    a = w * .6 * polyol
    print(f"  Pair of soles {w * 1000:.0f} g: {a * 1000:.0f} g AA; none {a * OWN * GWP:.1f}-{a * IPCC * GWP:.1f} kg CO2e; "
          f"95% {a * IPCC * .05 * GWP:.1f}")
print(f"  Huafon average with two units working fully: {OWN * (1 - treated) * GWP:.0f} kg CO2e per kg AA")
print(f"  Older European nylon 6,6 profile, 740 mg N2O per kg: {.00074 * GWP:.2f} kg CO2e per kg, "
      f"i.e. {100 * (1 - .00074 / (use['nylon 6,6 polymer'] * IPCC)):.1f}% destroyed")
feed = OWN * (1 - treated) * GWP
print(f"  A feedstock change alone can cut 60% only if N2O is at most 40% of the oil-based footprint: "
      f"with {feed:.0f}-{OWN * GWP:.0f} kg from N2O, everything else would have to be {feed * 1.5:.0f}-{OWN * GWP * 1.5:.0f} kg")
