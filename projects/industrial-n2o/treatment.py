"""Arithmetic behind TREATMENT.md. Standard library only. Run: python3 treatment.py

Every tonnage below is a design figure, a company claim or an assumption, never a measurement.
"""
GWP = 265                      # AR5, the city's accounting guideline
UNIT = 46.2                    # kt N2O a year, appraised cut of one unit serving 180 kt of acid
THERMAL = 0.985                # guideline default for thermal removal (98-99%)
OUT = {2021: 751, 2022: 894, 2023: 1046, 2024: 1287, 2025: 1365, 2026: 1355}  # kt acid; 2026 is assumed = capacity
CAP = {2021: 755, 2022: 955, 2023: 1355, 2024: 1355, 2025: 1355, 2026: 1355}
# N2O outlets on the permit: DA051 (old unit), DA110 (added March 2023), DA118 (monitored in 2024).
# 2026: DA051 is reported as not running in the quarterly permit reports, so two.
CATALYTIC = {2021: 1, 2022: 1, 2023: 2, 2024: 3, 2025: 3, 2026: 2}
OLD_UNITS = {2021: 1, 2022: 1, 2023: 2, 2024: 2, 2025: 2, 2026: 1}  # of those, the ones on phases I and III
# Inferred: 480 kt in 2019 (phases I-III); all later growth is phases V and VI
OLD = 480
# Lower reading: phase V as approved in 2019 (255 kt, search results) and phase VI as in the 2021 filing (400 kt)
V_VI_LOW = {2021: 255, 2022: 255, 2023: 655, 2024: 655, 2025: 655, 2026: 655}
# Recovery capacity for sale, kt N2O a year (search results; second plant accepted Dec 2024)
SOLD = {2021: 20, 2022: 20, 2023: 20, 2024: 20, 2025: 40, 2026: 40}

print("Year | formed at 270 / 300 | one unit | all catalytic outlets at 46.2 | plus furnaces on V, VI | + gas sold")
for y, q in OUT.items():
    cells = []
    for f in (270, 300):
        formed = q * f / 1000
        one, cat = UNIT, UNIT * CATALYTIC[y]
        furnace = formed * (CAP[y] - OLD) / CAP[y] * THERMAL
        # DA118 sits on phase V, so it is not added to a furnace that takes phase V gas
        line = formed * OLD / 3 / CAP[y]              # gas of one old line, taken as a third of 480 kt
        old = OLD_UNITS[y] * min(UNIT, 0.99 * line)
        route = furnace + old
        sold = min(formed, route + SOLD[y])
        cells.append((formed, one / formed, cat / formed, route, route / formed, sold / formed))
    a, b = cells
    print(f"{y} | {a[0]:.0f} / {b[0]:.0f} | {b[1]:.0%}-{a[1]:.0%} | {UNIT*CATALYTIC[y]:.0f} kt, {b[2]:.0%}-{a[2]:.0%} | "
          f"{a[3]:.0f}-{b[3]:.0f} kt, {b[4]:.0%}-{a[4]:.0%} | {b[5]:.0%}-{a[5]:.0%}")

print("\nClaim 'over 10,000 t a year', share of formed:")
for y in (2021, 2022):
    print(y, f"{10/(OUT[y]*.3):.1%} - {10/(OUT[y]*.27):.1%}")

print("\nNational inventory, 2021 (Mt CO2e, Mt acid):")
em, acid = 121.142, 1.889
rel = em / GWP * 1000
print(f"released {rel:.0f} kt = {rel/acid:.0f} kg/t; destroyed nationally at 300 kg/t formed: {acid*300-rel:.0f} kt")
print(f"if all of that was at this plant: {(acid*300-rel)/(OUT[2021]*.3):.0%} of its gas")

RHO = 44.013 / 22.414          # kg N2O per Nm3
print(f"\nGas flow. N2O density {RHO:.3f} kg/Nm3")
for eff in (0.95, 0.99):
    for h in (8000, 8760):
        nm3 = UNIT * 1e6 / eff / h / RHO
        print(f"one unit, {eff:.0%}, {h} h: {nm3:,.0f} Nm3/h N2O = {nm3/11000:.0%} of 11,000 Nm3/h")
for f in (270, 300):
    t = OUT[2025] * f / 1000
    print(f"2025 plant total at {f}: {t:.0f} kt; units of 46.2 kt needed: {t/UNIT:.1f}; flow at 11,000 per 46.2 kt: {t/UNIT*11000:,.0f} Nm3/h")

print("\nCould the nylon plant's 50 m stack (1.4 m wide, 140 C) carry the gas of phases V and VI?")
area = 3.14159 * 0.7 ** 2
for v in (15, 20):
    print(f"at {v} m/s: {area*v*3600*273.15/413.15:,.0f} Nm3/h")
for cap in (400, 875):
    n = cap * .27 / UNIT * 11000
    print(f"tail gas of {cap} kt of acid at 270 kg/t: about {n:,.0f} Nm3/h before furnace gas")

print("\nDistrict's phase IV unit, 6.975 Mt CO2e:", f"{6975/298:.1f} kt at 298, {6975/265:.1f} kt at 265")

print("\nAgainst the three records")
for y in (2023, 2024, 2025):
    print(y, "untreated at 300 kg:", f"{OUT[y]*.3*GWP/1000:.1f} Mt")
low = {2023: 3.98, 2024: 4.52}
for y, t in low.items():
    print(y, "group total needs at least", f"{1 - t/(OUT[y]*.27*GWP/1000):.1%}", "to", f"{1 - t/(OUT[y]*.3*GWP/1000):.1%}", "not emitted")
for name, cen, q in (("1 Sep 2026", 27, 1365), ("28 Apr 2024", 20.5, 1287)):
    for f in (270, 300):
        h = q * f / 8760
        print(name, f"slowest-wind central rate {cen} t/h = {cen/h:.0%} of {h:.0f} t/h formed at {f}")

print("\nFurnace case if phases V and VI are only 255 + 400 kt (lower reading)")
for y, q in OUT.items():
    for n in sorted({1, OLD_UNITS[y]}):
        out = []
        for f in (270, 300):
            formed = q * f / 1000
            line = formed * OLD / 3 / CAP[y]
            out.append((formed * V_VI_LOW[y] / CAP[y] * THERMAL + n * min(UNIT, 0.99 * line)) / formed)
        print(y, f"with {n} old unit(s): {min(out):.0%}-{max(out):.0%}")

print("\nN2O left at 2025 output, Mt CO2e (formation 300-410 kt, warming 265-273), share of 58.4 Gt")
def left(name, lo, hi):
    a, b = lo * .265, hi * .273
    print(f"{name}: {a:.1f}-{b:.1f} Mt, {a/58400:.3%}-{b/58400:.3%}")
for k in (1, 2, 3):
    left(f"{k} unit(s)", 300 - k * UNIT, 410 - k * UNIT)
def furnace(formed, vvi, n):
    return formed - formed * vvi / 1355 * THERMAL - n * min(UNIT, .99 * formed * OLD / 3 / 1355)
left("furnaces on 875 kt, units on I and III", furnace(300, 875, 2), furnace(410, 875, 2))
left("furnaces on 655 kt, units on I and III", furnace(300, 655, 2), furnace(410, 655, 2))
left("furnaces on 655 kt, unit on III only", furnace(300, 655, 1), furnace(410, 655, 1))
left("furnaces on phase VI only (400 kt), units on III and V", *[x - x * 400 / 1355 * THERMAL - 2 * UNIT for x in (300, 410)])
left("furnaces on phase VI only, units on I, III and V", *[x - x * 400 / 1355 * THERMAL - 3 * UNIT for x in (300, 410)])
# The same if DA118 is the district's unit of about 23.4 kt [S] (6.975 Mt CO2e a year at 298), half the appraised size
D118 = 6975 / 298
left("2 units, one of them at the district's size", 300 - UNIT - D118, 410 - UNIT - D118)
left("3 units, one of them at the district's size", 300 - 2 * UNIT - D118, 410 - 2 * UNIT - D118)
left("furnaces on phase VI only, 2 units, one at the district's size",
     *[x - x * 400 / 1355 * THERMAL - UNIT - D118 for x in (300, 410)])
for f in (270, 300):
    formed = OUT[2025] * f / 1000
    print(f"2025 share destroyed at {f} kg/t: 2 units {(UNIT + D118) / formed:.0%}, 3 units {(2 * UNIT + D118) / formed:.0%}, "
          f"2 units and phase VI in furnaces {((UNIT + D118) + formed * 400 / 1355 * THERMAL) / formed:.0%}; "
          f"1 unit and phase VI {(UNIT + formed * 400 / 1355 * THERMAL) / formed:.0%}, "
          f"3 units and phase VI {(3 * UNIT + formed * 400 / 1355 * THERMAL) / formed:.0%}")

print("\nFlue flow implied by the permitted tonnes: t / (limit x 8,000 h), Nm3/h")
for name, t, mg in (("DA015 NOx", 64, 300), ("DA015 SO2", 32, 100), ("DA015 dust", 9.6, 30),
                    ("DA030 NOx", 48, 300), ("DA030 SO2", 19.2, 100), ("DA030 dust", 6.4, 30),
                    ("DA051 NOx", 19.2, 240), ("DA110 NOx", 19.2, 240), ("DA118 NOx", 22.8, 240)):
    print(f"{name}: {t*1e9/mg/8000:,.0f}")
print("Least flow that keeps reported NOx within 300 mg/Nm3, January-March 2026 (2,160 h):",
      f"DA015 {13.51e9/300/2160:,.0f}, DA030 {5.808e9/300/2160:,.0f}")

print("\nAbsorber gas over 8,000 h, at 22-28% N2O by volume")
for acid in (255, 400, 655, 875):
    a, b = (acid * f * 1e3 / 8000 / RHO for f in (270, 300))
    print(f"{acid} kt acid: N2O {a:,.0f}-{b:,.0f} Nm3/h, gas {a/.28:,.0f}-{b/.22:,.0f}; "
          f"decomposition gives {a/22.414*.082:.0f}-{b/22.414*.082:.0f} GJ/h, "
          f"heating the gas by 1,100 K takes about {a/.25*1.45*1.1/1000:.0f}-{b/.25*1.45*1.1/1000:.0f} GJ/h")
for lhv in (25, 35):
    print(f"2,047 kg/h of waste at {lhv} MJ/kg: {2.047*lhv:.0f} GJ/h, own flue gas about {2047*.26*lhv*2.1:,.0f} Nm3/h dry at 11% O2")
