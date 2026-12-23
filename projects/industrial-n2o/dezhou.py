"""Compare satellite N2O at Dezhou and Chongqing with capacity and with Hualu Hengsheng's reported emissions.

python3 -I dezhou.py        Sources for every input are in DEZHOU.md.
"""
HOURS = 8760
PER_TONNE = (0.220, 0.291)            # t N2O formed per t adipic acid, three credited Chinese plants
CAP = {"Dezhou": (526_600, 526_600), "Chongqing": (1_355_000, 1_500_000)}   # t adipic acid a year
SAT = {"Dezhou": (19.6, 17.7, 21.2), "Chongqing": (55.6, 35.9, 75.0)}       # t N2O an hour, Tanager-1
EMIT_DEZHOU = 19.2                    # mean of four EMIT days, June 2025 to May 2026
SCOPE1, TOTAL = 50_269_984, 52_127_980   # t CO2e, 2025 company report
RECOVERED = 20_530                    # t N2O recovered in 2025, company report
GWP = 5_440_700 / RECOVERED           # the factor the company used
print("Company's CO2 factor for N2O: %.0f" % GWP)

q, lo, hi = SAT["Dezhou"]
print("Dezhou, if constant all year: %.0f (%.0f-%.0f) kt N2O = %.0f (%.0f-%.0f) Mt CO2e = %.0f%% (%.0f-%.0f%%) of reported Scope 1" % (
    *(x * HOURS / 1e3 for x in (q, lo, hi)), *(x * HOURS * GWP / 1e6 for x in (q, lo, hi)),
    *(100 * x * HOURS * GWP / SCOPE1 for x in (q, lo, hi))))
print("At the four-day EMIT mean: %.0f Mt CO2e" % (EMIT_DEZHOU * HOURS * GWP / 1e6))
formed = [c * e for c, e in zip(CAP["Dezhou"], PER_TONNE)]
print("N2O formed at full output: %.0f-%.0f kt a year; recovered %.0f-%.0f%% of it" % (
    formed[0] / 1e3, formed[1] / 1e3, 100 * RECOVERED / formed[1], 100 * RECOVERED / formed[0]))
rest = [f - RECOVERED for f in formed]
print("Released at full output after recovery: %.0f-%.0f kt = %.0f-%.0f Mt CO2e = %.0f-%.0f%% of the reported total" % (
    rest[0] / 1e3, rest[1] / 1e3, rest[0] * GWP / 1e6, rest[1] * GWP / 1e6, 100 * rest[0] * GWP / TOTAL, 100 * rest[1] * GWP / TOTAL))

for site in CAP:
    a, b = (c * e / HOURS for c, e in zip(CAP[site], PER_TONNE))
    print("%s: formed at full output %.1f-%.1f t an hour; satellite %.1f (%.1f-%.1f), %.0f%% above the top" % (
        site, a, b, *SAT[site], 100 * (SAT[site][0] / b - 1)))
both = sum(SAT[s][0] for s in SAT) * HOURS / 1e6
ceiling = sum(CAP[s][1] * PER_TONNE[1] for s in CAP) / 1e6
floor = sum(SAT[s][1] for s in SAT) * HOURS / 1e6
print("Both sites, satellite rate all year: %.2f Mt N2O (low ends %.2f); most they could form: %.2f" % (both, floor, ceiling))
