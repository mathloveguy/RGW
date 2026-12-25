"""Numbers in CAP.md. Run: python3 -I cap.py (standard library only). Mt = million tonnes."""

GWP, EF = 265, 0.3            # city guideline: N2O warming value; t N2O per t adipic acid (default)
OUT = {2018: 0.53, 2020: 0.735 * 0.9208,      # Mt acid; 2018 and 2020 from search results only
       2021: 0.751, 2022: 0.894, 2023: 1.046, 2024: 1.287, 2025: 1.365}   # HUAFENG.md
COVERED = 148.64              # environment ministry 2026 report, Chongqing, 299 firms
GRID = 0.5227                 # t CO2/MWh, set by the city for 2024 reports


def untreated(y):
    return OUT[y] * EF * GWP


def sets(n, removal=0.90):    # n treatment sets for 180 kt of acid each, running all year
    return n * 0.180 * EF * GWP * removal


print("1. Plant N2O counted the city's way, Mt CO2e")
for y in OUT:
    print(f" {y}: untreated {untreated(y):.1f}, one set {untreated(y) - sets(1):.1f}, "
          f"two sets {untreated(y) - sets(2):.1f}, all lines at 90% {0.1 * untreated(y):.1f}")
low_plant = untreated(2024) - sets(2, 0.99) - 0.020 * GWP     # 99% removal and 20 kt N2O sold
print(f" 2024 range: {low_plant:.0f} (two sets at 99%, 20 kt N2O sold) to "
      f"{OUT[2024] * 0.306 * GWP:.0f} (0.306 t/t, ministry's provincial default)")

print("\n2a. Bottom-up CO2 of the 299 firms by group (our judgement from capacity), Mt")
GROUPS = {   # low, central, high; direct + electricity + heat, the city's way
    "Sichuan Vinylon (methanol, acetylene, ammonia, vinyl acetate)": (2.5, 3.5, 5),
    "Other gas and coal chemicals (Jianfeng, Kabeile, Wansheng, Fuyuan, Ziguang)": (4, 6, 9),
    "Salt, soda ash (Xiangyu, Suote, Hechuan, Yunyang)": (3, 5, 8),
    "Huafeng firms, CO2 only": (4, 6, 9),
    "MDI, acetic acid, chlor-alkali, industrial gases, other chemicals": (4, 7, 11),
    "Petrochemicals, PTA, PET": (0.8, 1.5, 3),
    "Alumina (Jiulong Wanbo, 3.6 Mt a year)": (2.5, 3.5, 5),
    "Aluminium, copper and magnesium processing": (1, 2, 3.5),
    "Paper": (2, 3.2, 5),
    "Glass, glass fibre, ceramics": (3, 5, 7.5),
    "Electric-arc and rolled steel, silicon, foundries": (2, 3.5, 6),
    "Electronics, vehicles, machinery, tyres, drugs, food": (4, 6, 9),
    "Waste incineration (fossil carbon)": (0.8, 1.8, 3),
    "Shale gas and gas treatment, CO2 only": (0.5, 1, 2),
    "Titanium dioxide, strontium, carbon black, gypsum, others": (1.5, 2.5, 4),
}
bu = [sum(v[i] for v in GROUPS.values()) for i in range(3)]
for k, v in GROUPS.items():
    print(f" {k}: {v[0]} / {v[1]} / {v[2]}")
print(f" Sum: {bu[0]:.0f} / {bu[1]:.0f} / {bu[2]:.0f}")

print("\n2b. Top-down, Mt")
# Chongqing CO2 in 2025 (arXiv 2611.29938, Table 1), industry without construction
industry = 12.85 + 57.75 + 3.91 + 0.87
cement = 46.49 * 0.67 * 0.86         # Mt cement 2024 (search only) x clinker ratio x t CO2/t
steel = 10.0                         # big steelworks, assumed; 6.77 Mt iron in 2024 suggests more
print(f" Industry {industry:.1f} less cement {cement:.1f} and steel {steel:.0f} leaves {industry - cement - steel:.1f}")
gas = 10e9 / 1e4 * 389.31 * 0.0153 * 0.99 * 44 / 12 / 1e6     # 10 bcm of industrial gas (search only)
print(f" All industrial gas burnt (city factors): {gas:.1f}")
td_low = dict(direct=15, process=2, power=25 * GRID, bought_heat=4, waste=0)
td_high = dict(direct=40, process=10, power=60 * GRID, bought_heat=15, waste=3)
lo, hi = sum(td_low.values()), sum(td_high.values())
print(f" Range {lo:.0f} to {hi:.0f}")
central = bu[1]

print("\n3. Other non-CO2 sources, Mt CO2e: low, central, high")
OTHER = {
    "Nitric acid N2O": (1, 3, 2.0 * 0.01177 * GWP),        # high: 2 Mt acid at 11.77 kg/t
    "Methane from shale gas and gas treatment": (0.2, 0.5, 1),
    "Fluorinated gases, SF6, NF3": (0.3, 1.5, 10),
    "Waste-water methane": (0, 0.3, 1),
}
ot = [sum(v[i] for v in OTHER.values()) for i in range(3)]
for k, v in OTHER.items():
    print(f" {k}: " + " / ".join(f"{x:.1f}" for x in v))
print(" Sum: " + " / ".join(f"{x:.1f}" for x in ot))
# shale gas with city default factors: 1,000 wellheads, 150 stations, 9 bcm treated
ch4 = 1000 * 2.5 + 150 * (27.9 + 23.6) + 90 * (40.34 + 13.83)
print(f" Methane with the city's default factors: {ch4 * 28 / 1e6:.2f}")

print("\n4. What is left, Mt CO2e (covered emissions less CO2; then less other non-CO2)")
DOUBLE, WASTE_HEAT = 10, 5    # own boilers outside the national market counted twice; waste heat at 0.11
cases = {"central": (central, ot[1]), "generous": (hi, ot[2]),
         "everything at its limit": (hi + DOUBLE + WASTE_HEAT, ot[2]),
         "every tonne of direct CO2 doubled": (hi + td_high["direct"], ot[2])}
for k, (c, o) in cases.items():
    left = COVERED - c - o
    print(f" {k}: CO2 {c:.0f}; non-CO2 {COVERED - c:.0f}; adipic at least {left:.0f}; "
          f"treated share at most {100 * (1 - left / untreated(2024)):.0f}%")
full = 0.1 * untreated(2024)
print(f" If all lines were treated at 90% ({full:.0f}): limit case explains {hi + 15 + ot[2] + full:.0f} of {COVERED}")

print("\n5. The 2023 statement: 308 firms, about 150 Mt a year, 60% of the city total (search only)")
print(f" City total implied {150 / 0.6:.0f}; the older 152 firms at 33%: {150 / 0.6 * 0.33:.0f}")
print(f" 182 firms of 13,000 to 20,000 t each add at most {182 * 0.02:.1f}")
leavers = (43, 58)            # cement 27-40 + its power 2, steel 11-12, aluminium 3-4; our estimate
print(f" Leavers {leavers}: stayers then {150 - leavers[1]} to {150 - leavers[0]}, "
      f"so rise to 2024 {COVERED - 150 + leavers[0]:.0f} to {COVERED - 150 + leavers[1]:.0f}")
print(f" Plant's untreated N2O: +{untreated(2024) - untreated(2018):.0f} since 2018, "
      f"+{untreated(2024) - untreated(2020):.0f} since 2020; two sets lower the first to "
      f"{untreated(2024) - sets(2) - untreated(2018):.0f}")

print("\n6. Local markets in the ministry's annex: firms, covered emissions, Mt per firm")
for name, (firms, mt) in {"Beijing": (858, 40), "Tianjin": (254, 42), "Shanghai": (419, 80),
                          "Chongqing": (299, 148.64), "Hubei": (499, 76.41), "Guangdong": (258, 97.81),
                          "Shenzhen": (672, 26.24)}.items():
    print(f" {name}: {firms}, {mt}, {mt / firms:.2f}")
