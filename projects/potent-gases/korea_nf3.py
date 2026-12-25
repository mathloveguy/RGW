#!/usr/bin/env python3
"""Every calculated number in KOREA_NF3.md. Run: python3 -I korea_nf3.py"""
G5, G6 = 16100, 17400                      # NF3 100-year warming factor, AR5 / AR6

# National inventory, 2006-guideline workbook of 30 Oct 2026, kt CO2e (AR5). Read at source.
INV = {2018: (965.77, 88.15), 2019: (1038.89, 80.29), 2020: (1732.51, 90.90),
       2021: (1729.99, 96.04), 2022: (1543.16, 94.51), 2023: (1211.92, 55.04),
       2024: (849.21, 40.86)}              # (all NF3, of which NF3 production)
TOTAL = {2021: 737878.24, 2022: 721354.63, 2024: 691592.66}   # national total, kt CO2e
AIR = (0.55, 0.65, 0.75)                   # kt NF3 in 2021, Liu et al. 2024 (0.65 +/- 0.10)
GLOBAL_AIR = 3.38                          # kt in 2021, same paper
SKH = {2022: 1161.003, 2023: 848.248, 2024: 881.732, 2025: 973.051}   # kt CO2e, search result
SAM6 = {2024: 1245, 2025: 1541}            # kt CO2e with AR6 factors as reported, search result
SAM = {y: v * G5 / G6 for y, v in SAM6.items()}   # restated with AR5


def head(t):
    print("\n" + t + "\n" + "-" * len(t))


head("1. Atmosphere against inventory, 2021")
air = [a * G5 / 1000 for a in AIR]
print("air, Mt CO2e AR5: %.1f / %.1f / %.1f ; central with AR6 %.1f" % (*air, AIR[1] * G6 / 1000))
inv21 = INV[2021][0] / 1000
print("inventory 2021: %.2f Mt = %.3f kt NF3" % (inv21, INV[2021][0] / G5))
print("ratio air/inventory: %.1f (%.1f-%.1f)" % (air[1] / inv21, air[0] / inv21, air[2] / inv21))
print("gap: %.1f Mt (%.1f-%.1f)" % (air[1] - inv21, air[0] - inv21, air[2] - inv21))
print("air as share of national total: %.2f%%" % (air[1] * 1e5 / TOTAL[2021]))
print("Korean share of global NF3 emissions in the paper: %.0f%%" % (100 * AIR[1] / GLOBAL_AIR))
print("share of world greenhouse gases (55-60 Gt): %.3f-%.3f%%" % (air[1] / 600, air[1] / 550))

head("2. Inventory trend")
for y, (t, p) in INV.items():
    print(y, "total %.2f Mt, electronics %.2f, production %.3f; %.1f t of gas"
          % (t / 1000, (t - p) / 1000, p / 1000, t / G5 * 1000))
print("2021 to 2024: %.0f%%" % (100 * (INV[2024][0] / INV[2021][0] - 1)))
for y in TOTAL:
    print("share of national total %d: %.2f%%" % (y, 100 * INV[y][0] / TOTAL[y]))

head("3. Company reports against the inventory")
for y in (2022, 2023, 2024, 2025):
    c = SKH[y] + SAM.get(y, 0)
    line = "%d companies %.2f Mt" % (y, c / 1000)
    if y in INV:
        e = INV[y][0] - INV[y][1]
        line += "; inventory electronics %.2f; ratio %.2f" % (e / 1000, c / e)
    print(line)
e24 = INV[2024][0] - INV[2024][1]
print("Korean-site share at which the two alone fill the 2024 inventory: %.0f%%"
      % (100 * e24 / (SKH[2024] + SAM[2024])))
print("Samsung restated in AR5:", {y: round(v) for y, v in SAM.items()})
print("2024 sum if Samsung's figure were not AR6 (basis unconfirmed): %.2f Mt" % ((SKH[2024] + SAM6[2024]) / 1000))
print("SK hynix 2023-2025 %+.0f%%; Samsung 2024-2025 %+.0f%%; inventory 2023-2024 %+.0f%%"
      % (100 * (SKH[2025] / SKH[2023] - 1), 100 * (SAM[2025] / SAM[2024] - 1),
         100 * (INV[2024][0] / INV[2023][0] - 1)))

head("4. Korean use of NF3 (estimate)")
# 24% = display capacity 2018, 26% = chip capacity 2015 (search result); assumed = gas share
glob = GLOBAL_AIR / 0.07                   # Liu et al.: emissions = 0.07 of production in 2020
print("global production implied: %.0f kt; 24-26%% share: %.1f-%.1f kt" % (glob, .24 * glob, .26 * glob))
USE = 12000.0                              # t, round value used below
HEEL = 0.9                                 # 10% stays in the cylinder

head("5. Emission = 0.9 x use x (1-U) x (1 - abated fraction), use 12,000 t")
for name, f in (("remote plasma, chips, 1-U 0.02", .02), ("remote plasma, displays, 0.03", .03),
                ("mix 0.025", .025), ("US EPA remote, 300 mm, 0.018", .018),
                ("in-chamber, chips, 0.20", .2), ("in-chamber, displays, 0.30", .3)):
    print(name, " ".join("abated %d%%: %.0f t = %.1f Mt;" %
          (a * 100, HEEL * USE * f * (1 - a), HEEL * USE * f * (1 - a) * G5 / 1e6) for a in (0, .6, .9)))
print("use needed to give 650 t with all-remote cleaning and no abatement: %.0f kt" % (.65 / (HEEL * .025)))
for a in (0, .5, .8):
    f = 650 / (HEEL * USE * (1 - a))
    print("average 1-U needed at %d%% abated: %.3f; in-chamber share of use (0.20 v 0.02): %.0f%%"
          % (a * 100, f, 100 * (f - .02) / .18))
for y, u in ((2021, 12000), (2024, 12000)):
    e = (INV[y][0] - INV[y][1]) / G5 * 1000
    print("abated fraction implied by inventory %d at %d t, all remote (0.025): %.0f%%"
          % (y, u, 100 * (1 - e / (HEEL * u * .025))))

head("6. NF3 production")
for y, prod in ((2021, 1.19), (2022, 1.17), (2023, .68)):
    print(y, "inventory output %.2f kt x 0.005 x 16,100 = %.0f kt CO2e (table: %.0f)"
          % (prod, prod * .005 * G5, INV[y][1]))
cap = 13.5 + 8.0
print("reported capacity %.1f kt; inventory 2022 output is %.0f%% of it" % (cap, 100 * 1.17 / cap))
print("at 80%% running and the same 0.5%% factor: %.0f t = %.1f Mt" % (cap * .8 * 5, cap * .8 * .005 * G5 / 1000))
print("loss rate needed for production alone to supply the 2021 gap: %.1f%%"
      % (100 * (AIR[1] - INV[2021][0] / G5) / (cap * .8)))

head("7. Range for today")
low = .6 * (SKH[2025] + SAM[2025]) / 1000
print("low: 60%% of the two companies' 2025 figures in Korea: %.1f Mt" % low)
print("high: 2021 air estimate plus one standard deviation: %.1f Mt" % air[2])
