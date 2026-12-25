#!/usr/bin/env python3
"""Every calculated number in KOREA_HFC23.md. Run: python3 -I korea_hfc23.py"""
G5, G6 = 12400, 14600          # HFC-23 100-year warming factor, AR5 / AR6

# Air estimates for South Korea, t/yr. Park et al. 2023, Table 1 (2008-2019); SAP 2025 (2023).
AIR = {2008: 60, 2009: 40, 2010: 190, 2011: 70, 2012: 30, 2013: 100, 2014: 190,
       2015: 410, 2016: 160, 2017: 160, 2018: 430, 2019: 340, 2023: 230}
AIR_SD_2023 = 20
# National inventory, sector totals for all HFCs, kt CO2e AR5 (workbook of 30 Oct 2026).
ELEC = {2015: 214.36, 2018: 514.64, 2019: 561.9, 2022: 796.77, 2023: 277.5, 2024: 149.1}
FIRE = {2015: 624.28, 2018: 1104.03, 2019: 1261.84, 2022: 1846.93, 2023: 2125.56, 2024: 2270.55}
# Korea's 2022 HFC-23 as reported to UNFCCC, t (TEAP, Sept 2026, Table 2.3).
USE22 = {"fire": 263.92, "refrigeration": 32.72}
EM22 = {"refrigeration": 33.71, "fire": 87.9, "electronics": 62.82}
# HCFC-22 production, t (national inventory report 2025, Table 4-68).
HCFC22 = {2018: 7800, 2021: 7300, 2022: 7400, 2023: 6700}
RATES = (0.015, 0.03, 0.04)    # HFC-23 per HCFC-22: typical range, and the IPCC old-plant default


def head(t):
    print("\n" + t + "\n" + "-" * len(t))


head("Air estimate as CO2e, 2023")
print("%d +/- %d t = %.1f Mt (AR5), %.1f Mt (AR6)" % (AIR[2023], AIR_SD_2023, AIR[2023]*G5/1e6, AIR[2023]*G6/1e6))
cdm = [AIR[y] for y in range(2008, 2013)]
post = [AIR[y] for y in range(2013, 2020)]
print("mean 2008-2012 %.0f t ; mean 2013-2019 %.0f t (range %d-%d)" % (sum(cdm)/5, sum(post)/7, min(post), max(post)))

head("Inventory against air")
inv22 = sum(EM22.values())
print("reported 2022 HFC-23 emissions: %.0f t = %.1f Mt AR5 = %.0f%% of the 2023 air estimate" % (inv22, inv22*G5/1e6, 100*inv22/AIR[2023]))
share = EM22["fire"] * G5 / 1000 / FIRE[2022]
print("HFC-23 share of fire-sector CO2e in 2022: %.0f%%" % (100*share))
for y in (2015, 2018, 2019, 2022, 2023):
    elec_max = ELEC[y] * 1000 / G5                 # upper bound: all electronics HFC as HFC-23
    if y == 2022:
        tot = inv22
    else:  # assumption: 2022 fire share and 2022 refrigeration emissions
        tot = elec_max + share * FIRE[y] * 1000 / G5 + EM22["refrigeration"]
    air = AIR.get(y)
    s = "%d: electronics <= %.0f t; all uses about %.0f t" % (y, elec_max, tot)
    if air:
        s += "; air %d t; left over %.0f t = %.1f Mt; electronics <= %.0f%% of air" % (air, air-tot, (air-tot)*G5/1e6, 100*elec_max/air)
    print(s)
tot23 = ELEC[2023]*1000/G5 + share*FIRE[2023]*1000/G5 + EM22["refrigeration"]
for a in (AIR[2023]-2*AIR_SD_2023, AIR[2023], AIR[2023]+2*AIR_SD_2023):
    print("2023 left over if air = %d t: %.0f t (%.1f Mt AR5)" % (a, a-tot23, (a-tot23)*G5/1e6))

head("HFC-23 formed in the plant")
for y, p in HCFC22.items():
    print(y, "HCFC-22 %d t ->" % p, " / ".join("%.0f t" % (p*r) for r in RATES))
print("HCFC-22 needed for %d t if all vented: %.1f-%.1f kt" % (AIR[2023], AIR[2023]/RATES[1]/1000, AIR[2023]/RATES[0]/1000))
print("by-product rate needed at 2023 output: %.1f%%" % (100*AIR[2023]/HCFC22[2023]))
sold = sum(USE22.values())
print("2022 use in fire and refrigeration: %.0f t = %.1f%% of 2022 HCFC-22 output" % (sold, 100*sold/HCFC22[2022]))
lo, hi = HCFC22[2023]*RATES[0], HCFC22[2023]*RATES[2]
print("2023 generation %.0f-%.0f t = %.1f-%.1f Mt AR5 (%.1f-%.1f AR6)" % (lo, hi, lo*G5/1e6, hi*G5/1e6, lo*G6/1e6, hi*G6/1e6))
print("upper end as share of world emissions (55-60 Gt): %.4f-%.4f%%" % (hi*G6/60e9*100, hi*G6/55e9*100))

head("Fire-protection bank implied by the 2% a year leak rate")
bank = EM22["fire"] / 0.02
print("at most %.0f t = %.0f Mt AR5 (less if the 87.9 t includes recovery losses)" % (bank, bank*G5/1e6))
print("feedstock/export share of 2022 output if controlled production was %.0f t [S]: %.0f%%" % (24.79/0.055, 100*(1-24.79/0.055/HCFC22[2022])))
