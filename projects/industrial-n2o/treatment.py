"""Arithmetic behind TREATMENT.md. Standard library only. Run: python3 treatment.py

Every tonnage below is a design figure, a company claim or an assumption, never a measurement.
"""
GWP = 265                      # AR5, the city's accounting guideline
UNIT = 46.2                    # kt N2O a year, appraised cut of one unit serving 180 kt of acid
THERMAL = 0.985                # guideline default for thermal removal (98-99%)
OUT = {2021: 751, 2022: 894, 2023: 1046, 2024: 1287, 2025: 1365, 2026: 1355}  # kt acid; 2026 is assumed = capacity
CAP = {2021: 755, 2022: 955, 2023: 1355, 2024: 1355, 2025: 1355, 2026: 1355}
# N2O outlets on the permit: DA051 (old unit), DA110 (added March 2023), DA118 (monitored in 2024)
CATALYTIC = {2021: 1, 2022: 1, 2023: 2, 2024: 3, 2025: 3, 2026: 3}
# Inferred: 480 kt in 2019 (phases I-III); all later growth is phases V and VI
OLD = 480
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
        old = min(CATALYTIC[y], 2) * min(UNIT, 0.99 * line)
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
for name, cen, q in (("1 Sep 2026", 27, 1365), ("28 Apr 2024", 20, 1287)):
    for f in (270, 300):
        h = q * f / 8760
        print(name, f"slowest-wind central rate {cen} t/h = {cen/h:.0%} of {h:.0f} t/h formed at {f}")
