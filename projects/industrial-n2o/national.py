"""N2O released by China's adipic acid plants in 2024 and 2025, by plant and reading. See NATIONAL.md.

python3 -I national.py   (standard library only)
Tonnages are filings, design figures or search results, never measurements of this total.
[S] = read only in search results. kt throughout unless stated.
"""
from datetime import date
from itertools import product

GWP = 265                       # value used in China's inventory; 273 is the newer one
F = (0.270, 0.300)              # t N2O formed per t acid; 0.300 is the IPCC default
WORLD = 58_400                  # Mt CO2e, 2025, UNEP 2026 [S]

# 1. National output, kt: (low, main, high).
# Huafon Chemical annual reports (AR), all read in the original on static.cninfo.com.cn/finalpage/...:
#   AR2021 p.10 (2022-04-30/1213261891): 1,907, up 22.48%, so 2020 = 1,557
#   AR2022 p.11 (2023-04-28/1216650728): 2,000;  AR2023 p.12 (2024-04-20/1219702302): 2,300
#   AR2024 p.12 (2025-03-29/1222945531): 2,560
#   AR2025 p.16 (2026-03-28/1225042070): 2,570, up 3.3%, so 2024 = 2,488
# Hualu Hengsheng AR2025 p.22 (2026-03-31/1225051474): 2,650 for 2025
# China's first transparency report, pp. 42-44: 1,554 (2020), 1,889 (2021)
# JLC, ccr.com.cn/c/2023-07-25/720543.shtml [S]: 1,510 (2020, up 5.94%), 1,870 (2021), 1,790 (2022)
# Qianzhan 220/211013-98cc33f3 [S]: 2019 capacity 2,655 at about 60% use
# PUdaily NewsDetails/44512 [S]: 1,740 (2023);  chinabgao.com/info/1287869 [S]: 2,528 (2023)
JLC_2019, CAP_USE_2019 = 1510 / 1.0594, 2655 * 0.60
OUTPUT = {2019: (JLC_2019, (JLC_2019 + CAP_USE_2019) / 2, CAP_USE_2019),
          2020: (1510, 1554, 1907 / 1.2248), 2021: (1870, 1889, 1907), 2022: (1790, 2000, 2000),
          2023: (1740, 2300, 2528), 2024: (2570 / 1.033, 2560, 2560), 2025: (2570, 2570, 2650)}

# 2. Chongqing Huafeng: capacity x utilisation, AR2024 p.18 and AR2025 p.12
CQ = {2024: 1355 * 0.9496, 2025: 1355 * 1.0076}
CQ_CAP, CQ_OLD = 1355, 480      # phases I-III in 2019 [S]; all later growth taken as phases V and VI
UNIT = 46.2                     # design cut of one unit a year: ministry catalogue p.56; company appraisal
DA118 = (6975 / 298, UNIT)      # phase V unit: district figure 6.975 Mt CO2e [S], or the appraised size
FURNACE = 0.985                 # city guideline default for heat (98-99%)

# 3. Credited lines (china_adipic.csv; verification reports; start of equipment from each project data
# report, section "Project Start Date", read in the original on thereserve2.apx.com, projects 2050, 2059, 2062)
# name: (formed in 2025 t, formed in all t, acid in all t, left after treatment t, days in period, start, line kt)
CREDIT = {"Zhonghao line 1": (19225, 27304, 93828, 1266, 234, date(2025, 1, 5), 203),
          "Shenma lines 3-4": (6966, 13207, 52004, 95.73, 159, date(2024, 5, 25), 162),
          "Haoyuan line 1": (9093, 15068, 68502, 126.72, 156, date(2025, 4, 3), 160)}
TAIYUAN = 140                   # line capacity [S]; destruction outlet DA053 named; size and start unknown
# Left out of B and C: Chongqing DA051 (idle), Liaoyang (all zeros, 140 [S]), Shandong Haili's flare (stopped, 225 [S])

# 4. Recovered for sale, not destroyed
DEZHOU_SOLD = {2024: (0, 20.53), 2025: (20.53, 20.53)}   # Hualu ESG 2025 pp.29-30; 2024 figure not found
CQ_SOLD_CAP = {2024: 20, 2025: 40}                       # capacity, partly [S]; actual sales unpublished
SHENMA_SOLD_CAP = 9                                      # 6 (Linggas) + 3 (Jinhong), insideclimatenews.org/?p=18206 [S]; see SILENT_PLANTS.md
HUALU_ACID_2025 = 526.6 * 0.8996                         # AR2025 p.26

INV = {2020: (99.773, 1554), 2021: (121.142, 1889)}      # Mt CO2e, kt acid
BUDGET, BUDGET_U = 234.5, 28.4                           # nwag658
FAN_2020 = 468.0                                         # nwad285, Table 1


def run_days(start, year):
    first = max(start, date(year, 1, 1))
    return max(0, (date(year, 12, 31) - first).days + 1)


def credited(year):
    """name: (verified inside the year, verified pace x running days, line capacity x running days)"""
    out = {}
    for name, (f25, f, acid, left, days, start, cap) in CREDIT.items():
        rate, d = 1 - left / f, run_days(start, year)
        ylen = (date(year, 12, 31) - date(year, 1, 1)).days + 1
        out[name] = (f25 * rate / 1e3 if year == 2025 else 0, f * rate / 1e3 / days * d,
                     cap * f / acid * rate * d / ylen)
    return out


def treated(reading, year, f):
    """((Chongqing low, high), (other plants low, high)) destroyed"""
    c = credited(year)
    if reading == "A":
        # low: verified inside the year (nothing was verified for 2024); high: the verified pace from the day
        # the equipment started, the same rule in both years (for 2024 that is Shenma's seven months)
        return (UNIT, UNIT), (sum(v[0] for v in c.values()), sum(v[1] for v in c.values()))
    others = (sum(v[1] for v in c.values()), sum(v[2] for v in c.values()) + TAIYUAN * f)
    if reading == "B":
        return (UNIT + DA118[0], UNIT + DA118[1]), others
    formed = CQ[year] * f
    line = formed * CQ_OLD / 3 / CQ_CAP                                  # gas of one old line
    # most favorable: both older units (phases I and III) ran too, as in the top of TREATMENT.md's furnace case
    furnace = formed * (CQ_CAP - CQ_OLD) / CQ_CAP * FURNACE + 2 * min(UNIT, 0.99 * line)
    return (furnace, furnace), others


def result(reading, year):
    rows = []
    for q, f in product((OUTPUT[year][0], OUTPUT[year][2]), F):
        cq, oth = treated(reading, year, f)
        for a, b in product(cq, oth):
            formed, rel = q * f, q * f - a - b
            rows.append((a + b, rel, 100 * (a + b) / formed, 100 * (CQ[year] * f - a) / rel, CQ[year] * f - a))
    return [(min(r[i] for r in rows), max(r[i] for r in rows)) for i in range(5)]


def s(p, d=0):
    return f"{p[0]:,.{d}f}-{p[1]:,.{d}f}"


print("1. Output, kt (low, main, high), and N2O formed at 270-300 kg/t")
for y, (a, m, b) in OUTPUT.items():
    print(f"  {y}: {a:,.0f}, {m:,.0f}, {b:,.0f}; formed {a*F[0]:.0f}-{b*F[1]:.0f}")

print("\n2. Does the budget's rise equal untreated growth?")
mean = [sum(OUTPUT[y][i] for y in range(2019, 2024)) / 5 for i in range(3)]
g = OUTPUT[2024][1] - mean[1]
lo, hi = OUTPUT[2024][0] - mean[2], OUTPUT[2024][2] - mean[0]
print(f"  2019-23 mean output {mean[1]:,.0f} ({mean[0]:,.0f}-{mean[2]:,.0f}); growth to 2024 {g:.0f} ({lo:.0f}-{hi:.0f})")
print(f"  x 300 kg/t: {g*.3:.0f} ({lo*.3:.0f}-{hi*.3:.0f}); x inventory factor {1e3*INV[2021][0]*1e3/GWP/1889:.0f}: "
      f"{g*INV[2021][0]*1e3/GWP/1889:.0f}")
print(f"  implied factor {1e3*BUDGET/g:.0f} kg/t ({1e3*(BUDGET-BUDGET_U)/g:.0f}-{1e3*(BUDGET+BUDGET_U)/g:.0f}); "
      f"growth needed at 300: {BUDGET/.3:.0f}")
print(f"  2020 inventory paper: {FAN_2020} / 1,554 = {1e3*FAN_2020/1554:.0f} kg/t")

others = [OUTPUT[y][1] for y in range(2019, 2023)]
for label, x in (("2023 low", OUTPUT[2023][0]), ("2023 high", OUTPUT[2023][2])):
    gx = OUTPUT[2024][1] - (sum(others) + x) / 5
    print(f"  {label} {x:,.0f} alone: growth {gx:.0f}, x 300 = {gx*.3:.0f}")
print(f"  2019 at its ends alone moves x 300 by up to {max(abs(OUTPUT[2019][i]-OUTPUT[2019][1]) for i in (0,2))/5*.3:.0f}; "
      f"budget range {BUDGET-BUDGET_U:.0f}-{BUDGET+BUDGET_U:.0f}")

print("\n3. Plant by plant, destroyed")
for y in (2024, 2025):
    for n, v in credited(y).items():
        print(f"  {y} {n}: verified {v[0]:.1f}; pace x days since start {v[1]:.1f}; line capacity {v[2]:.1f}")
    print(f"  {y} Taiyuan at line capacity: 0-{TAIYUAN*F[1]:.0f}; Chongqing A {UNIT}, B {UNIT+DA118[0]:.1f}-{2*UNIT:.1f}, "
          f"C {treated('C', y, F[0])[0][0]:.0f}-{treated('C', y, F[1])[0][0]:.0f}; formed there {CQ[y]*F[0]:.0f}-{CQ[y]*F[1]:.0f}")

print("\n4. Released (destruction only; sold gas counted as released)")
allr = {}
for y in (2024, 2025):
    print(f"  {y}: formed {s((OUTPUT[y][0]*F[0], OUTPUT[y][2]*F[1]))}")
    for r in "ABC":
        t, rel, share, cs, cq = result(r, y)
        allr[r, y] = rel
        co2 = tuple(x * GWP / 1e3 for x in rel)
        print(f"  {y} {r}: destroyed {s(t)}; released {s(rel)} kt = {s(co2)} Mt (at 273: {s(tuple(x*.273 for x in rel))}); "
              f"kept out {s(share)}%; Chongqing {s(cq)} kt, {s(cs)}% of release; {s(tuple(100*x/WORLD for x in co2), 2)}% of world")
    d = DEZHOU_SOLD[y]
    print(f"  {y} sold: documented {d[0]}-{d[1]}; with recovery capacity at Chongqing and Shenma up to "
          f"{d[1]+CQ_SOLD_CAP[y]+SHENMA_SOLD_CAP:.1f}")

print("\n5. Against the inventory and the budget")
for y, (mt, q) in INV.items():
    n = mt * 1e3 / GWP
    print(f"  inventory {y}: {n:.0f} kt, {1e3*n/q:.0f} kg/t; kept out {100-100*n/q/F[0]:.0f}-{100-100*n/q/F[1]:.0f}%")
base = INV[2021][0] * 1e3 / GWP / 1889 * mean[1]
print(f"  2019-23 mean release at the inventory factor: {base:.0f}")
for r in "ABC":
    print(f"  {r}: 2024 less that mean {allr[r,2024][0]-base:+.0f} to {allr[r,2024][1]-base:+.0f}; "
          f"2024 less 2021 {allr[r,2024][0]-457.1:+.0f} to {allr[r,2024][1]-457.1:+.0f}")

# The same comparison against a mean at the 301 kg/t implied by the 2020 inventory paper (468 kt on 1,554 kt of
# acid), and the part of the first comparison that is only the change of factor (242 to 270-300, no growth)
base301 = FAN_2020 / 1554 * mean[1]
print(f"  2019-23 mean release at 301 kg/t: {base301:.0f}; budget rise {BUDGET-BUDGET_U:.0f}-{BUDGET+BUDGET_U:.0f}")
for r in "ABC":
    print(f"  {r}: 2024 less that mean {allr[r,2024][0]-base301:+.0f} to {allr[r,2024][1]-base301:+.0f}")
k242 = INV[2021][0] * 1e3 / GWP / 1889
print(f"  change of factor alone, on the 2019-23 mean output: {(F[0]-k242)*mean[1]:.0f}-{(F[1]-k242)*mean[1]:.0f}")
print(f"  growth x 270-300 kg/t on main outputs (reading A, same unit in both periods): {g*F[0]:.0f}-{g*F[1]:.0f}")
sh24 = sum(v[1] for v in credited(2024).values())
print(f"  the same less the {sh24:.0f} kt reading A allows at Shenma's unit in 2024 (low end only): {g*F[0]-sh24:.0f}-{g*F[1]:.0f}")
print(f"  change of factor alone against the 301 kg/t baseline: {(F[0]-FAN_2020/1554)*mean[1]:.0f} to {(F[1]-FAN_2020/1554)*mean[1]:.0f}")
print(f"  Zhonghao at 150 kt instead of 203: {credited(2025)['Zhonghao line 1'][2]*150/203:.0f} kt, not {credited(2025)['Zhonghao line 1'][2]:.0f}")
print(f"  inventory factor {1e3*k242:.0f} kg/t on 2024 and 2025 main output: {k242*OUTPUT[2024][1]:.0f}, {k242*OUTPUT[2025][1]:.0f}")
print(f"  inventory 2020 against GAINS 288: {INV[2020][0]*1e3/GWP/288:.2f} times")
print(f"  Chongqing share of national output: 2024 {100*CQ[2024]/OUTPUT[2024][2]:.0f}-{100*CQ[2024]/OUTPUT[2024][0]:.0f}%, "
      f"2025 {100*CQ[2025]/OUTPUT[2025][2]:.0f}-{100*CQ[2025]/OUTPUT[2025][0]:.0f}%")

print("\n6. What moves the 2025 release, kt")
print(f"  Chongqing tonnes destroyed, one unit to the furnace case: {treated('C',2025,F[1])[0][0]-UNIT:.0f}")
print(f"  formation factor 270 to 300: {.03*OUTPUT[2025][1]:.0f}; output 2,570 to 2,650: {80*.3:.0f}")
a, b = treated("B", 2025, F[1])[1]
print(f"  credited lines and Taiyuan, low to high of B: {b-a:.0f}")
rest = tuple(q - CQ[2025] - HUALU_ACID_2025 for q in (2570, 2650))
full = sum(v[6] for v in CREDIT.values()) + TAIYUAN
print(f"  acid left for all plants but Chongqing and Hualu: {s(rest)}; the four lines at capacity need {full}")
print(f"  left out of B: Shandong Haili's flare, up to {225*.3:.0f}; Liaoyang, up to {140*.3:.0f}; DA051, up to {UNIT}")

print("\n6b. If less N2O forms per tonne. Factors of the three credited lines (formed / acid, china_adipic.csv):")
for name, (f25, f, acid, left, days, start, cap) in CREDIT.items():
    print(f"  {name}: {1e3*f/acid:.0f} kg/t")
print(f"  the three together: {1e3*sum(v[1] for v in CREDIT.values())/sum(v[2] for v in CREDIT.values()):.0f} kg/t; "
      f"Chongqing's appraised unit: {1e3*UNIT/180:.0f} kg/t of the 180 kt it is sized for")
F_MAIN = F
for low in (0.250, 0.220):
    F = (low, 0.300)
    print(f"  formation {1e3*low:.0f}-300 kg/t, 2025: " + "; ".join(
        f"{r} released {s(result(r, 2025)[1])} kt = {s(tuple(x*GWP/1e3 for x in result(r, 2025)[1]))} Mt"
        for r in "ABC"))
    print(f"    2024: " + "; ".join(f"{r} {s(result(r, 2024)[1])}" for r in "ABC")
          + f"; formation factor {1e3*low:.0f} to 300 moves 2025 by {(0.3-low)*OUTPUT[2025][1]:.0f}")
F = F_MAIN

print("\n7. Hualu in Dezhou, t of N2O an hour, 2025 output, after the 20.53 kt recovered")
# Six satellite passes over nearly 14 months: mean 13.6 t/h, uncertainty 14-23% (doi 10.2139/ssrn.7605304,
# abstract only; it names neither the plant nor the dates)
for hours in (8760, 8000):
    formed = tuple(HUALU_ACID_2025 * f for f in F)
    print(f"  {hours} h: formed {s(tuple(1e3*x/hours for x in formed), 1)}; "
          f"left {s(tuple(1e3*(x-20.53)/hours for x in formed), 1)}; 13.6 t/h would be {13.6*hours/1e3:.0f} kt; "
          f"formed {s(formed)} kt = {s(tuple(x*GWP/1e3 for x in formed))} Mt, "
          f"left {s(tuple(x-20.53 for x in formed))} kt = {s(tuple((x-20.53)*GWP/1e3 for x in formed))} Mt "
          f"({s(tuple((x-20.53)*.310 for x in formed))} at 310)")
