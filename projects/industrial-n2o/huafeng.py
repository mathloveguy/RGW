"""N2O formed by Huafon Chemical's adipic acid, against its own published totals. See HUAFENG.md.

python3 -I huafeng.py   (standard library only; every input is cited in HUAFENG.md)
"""

# year: (design capacity t, utilisation), annual report capacity tables
OUTPUT = {2021: (755_000, 0.9953), 2022: (955_000, 0.9359), 2023: (1_355_000, 0.7716),
          2024: (1_355_000, 0.9496), 2025: (1_355_000, 1.0076)}
# "basic chemicals" line, t: (produced, sold, year-end stock)
BASIC = {2021: (978_401.50, 818_763.97, 58_590.22), 2022: (1_023_129.48, 861_059.18, 42_812.33),
         2023: (1_281_814.03, 1_062_704.04, 61_848.32), 2024: (1_680_954.14, 1_365_747.03, 101_721.10),
         2025: (1_628_710.10, 1_389_388.34, 149_725.65)}
CHINA_OUTPUT_2025 = 2_570_000         # t, annual report citing market data
FACTORS = (0.220, 0.300)              # t N2O formed per t adipic acid
GWPS = (265, 273)
UNIT_OUTPUT, UNIT_N2O, UNIT_CO2E = 180_000, 46_200, 13_760_000  # company and ministry figures
PHASE4 = 200_000                      # t acid a year, phase IV
DISTRICT_CO2E = 6_975_000             # t, phase IV unit, search only
RATIO = UNIT_N2O / UNIT_OUTPUT
STATED = {
    "none": 0,
    "one unit's appraised figure": UNIT_N2O,
    "two units": 2 * UNIT_N2O,
    "two units and a full phase IV unit": 2 * UNIT_N2O + PHASE4 * RATIO,
}
# Huafon Group Scope 1, t CO2e
HIGH = {2021: 66_743_689, 2022: 80_560_978.91, 2023: 88_433_793.74}  # 2023 and 2024 reports
LOW = {2023: 3_978_590.02, 2024: 4_523_671.13}                      # 2025 report
ENTITIES_2022 = {"Chongqing Huafeng Chemical": 2_426_326.49, "Chongqing Polyamide": 327_706.33,
                 "Chongqing Spandex": 419_478.81, "Huafon Chemical": 317_472.51,
                 "Huafon Thermal Power": 259_578.00}                # 2022 report
ENV_REPORT_CO2E = 257_900             # t, Huafon Chemical 2025 environment report, search only
WORLD = 58.4e9                        # t CO2e, 2025, UNEP Emissions Gap Report 2026 (search results only)
# 2022 group report, PDF p. 16: energy use by site, 10,000 t of standard coal
ENERGY_2022 = {"Huafon Group HQ": 1.47, "Huafon Microfibre": 3.70, "Jiangsu Microfibre": 15.32,
               "Synthetic Resin": 1.69, "Environmental Materials": 0.44, "Chongqing Huafeng Chemical": 96.42,
               "Chongqing Polyamide": 14.43, "Chongqing Spandex": 7.38, "Huafon Chemical": 15.89,
               "Thermal Power": 9.88, "TPU": 0.92, "Aluminium": 3.22}
GAS_SHARE_CHEMICAL = 0.2844           # natural gas and LNG share at the Chongqing plant, same table
# t CO2 per t standard coal (29.3 GJ): coal, natural gas (IPCC default factors, rounded)
COAL_CO2, GAS_CO2 = 2.77, 1.64


def acid(year):
    return OUTPUT[year][0] * OUTPUT[year][1]


def least_destroyed(total, year):
    """Lowest share destroyed if `total` t CO2e were all N2O, at the low formation factor."""
    return 100 * (1 - total / GWPS[0] / (acid(year) * FACTORS[0]))


def main():
    print("Output, formation and basic chemicals line (kt)")
    for y in OUTPUT:
        a = acid(y)
        made, sold, stock = (x / 1e3 for x in BASIC[y])
        print(f"  {y}: acid {a / 1e3:.1f}; N2O formed {a * FACTORS[0] / 1e3:.0f}-{a * FACTORS[1] / 1e3:.0f}; "
              f"{a * FACTORS[0] * GWPS[0] / 1e6:.0f}-{a * FACTORS[1] * GWPS[1] / 1e6:.0f} Mt CO2e; "
              f"line made {made:.0f}, sold {sold:.0f}, stock {stock:.0f}")
    a25 = acid(2025)
    print(f"Share of China's 2025 output: {100 * a25 / CHINA_OUTPUT_2025:.0f}%")

    print("\n2025 residual if stated units run all year at their stated figure")
    for name, gone in STATED.items():
        low, high = (a25 * f - gone for f in FACTORS)
        lo, hi = low * GWPS[0] / 1e6, high * GWPS[1] / 1e6
        print(f"  {name} ({gone / 1e3:.1f} kt): {low / 1e3:.0f}-{high / 1e3:.0f} kt; {lo:.0f}-{hi:.0f} Mt; "
              f"{100 * lo * 1e6 / WORLD:.2f}-{100 * hi * 1e6 / WORLD:.2f}% of world")
    print(f"Two units serve {200 * UNIT_OUTPUT / a25:.0f}% of output and remove "
          f"{200 * UNIT_N2O / (a25 * FACTORS[1]):.0f}-{200 * UNIT_N2O / (a25 * FACTORS[0]):.0f}% of the N2O")
    print(f"With phase IV: {100 * (2 * UNIT_OUTPUT + PHASE4) / a25:.0f}% of output")
    print(f"46,200 t over 180,000 t: {1e3 * RATIO:.0f} kg/t; over 360,000 t: {500 * RATIO:.0f} kg/t; "
          f"company's CO2e factor {UNIT_CO2E / UNIT_N2O:.0f}")
    print(f"District's phase IV figure: {DISTRICT_CO2E / 273 / 1e3:.1f} kt N2O, "
          f"{100 * DISTRICT_CO2E / 273 / (PHASE4 * RATIO):.0f}% of a full phase IV at that ratio")
    for y in (2021, 2022):
        print(f"'Over 10,000 t' destroyed in {y}: {1e6 / (acid(y) * FACTORS[1]):.0f}-"
              f"{1e6 / (acid(y) * FACTORS[0]):.0f}% of N2O formed")

    other = sum(ENTITIES_2022.values())
    print(f"\nFive companies in the 2022 report: {other / 1e6:.2f} Mt")
    for y, total in HIGH.items():
        rest = LOW.get(y, other)      # 2021 borrows the 2022 table; approximate
        n = total - rest
        print(f"  {y}: group Scope 1 {total / 1e6:.2f} Mt ({100 * total / WORLD:.2f}% of world) less "
              f"{rest / 1e6:.2f} = {n / 1e6:.1f} Mt; {n / acid(y):.1f} t CO2e per t acid; "
              + "; ".join(f"{1e3 * n / g / acid(y):.0f} kg/t at {g}" for g in (265, 273, 298))
              + f"; city guideline, no treatment (300 kg/t, 265): {acid(y) * 0.3 * 265 / 1e6:.1f} Mt")
    gap = HIGH[2023] - LOW[2023]
    print(f"2023 fell by {gap:,.0f} t, {100 * gap / HIGH[2023]:.1f}%, {HIGH[2023] / LOW[2023]:.0f}-fold; "
          f"as N2O at 273: {gap / 273 / 1e3:.0f} kt, {gap / 273 / 8760:.0f} t an hour")
    rate = gap / acid(2023)
    print(f"Same rate on 2025 output: {rate * a25 / 1e6:.0f} Mt, {rate * a25 / 273 / 8760:.0f} t an hour, "
          f"{100 * rate * a25 / WORLD:.2f}% of world")

    energy = sum(ENERGY_2022.values()) * 1e4
    chem = ENERGY_2022["Chongqing Huafeng Chemical"] * 1e4
    chem_co2 = chem * (GAS_SHARE_CHEMICAL * GAS_CO2 + (1 - GAS_SHARE_CHEMICAL) * COAL_CO2)
    print(f"\nEnergy use 2022: {energy / 1e6:.2f} Mt standard coal; if all burned as coal, {energy * COAL_CO2 / 1e6:.1f} Mt CO2")
    print(f"  Chongqing plant at its gas share: {chem_co2 / 1e6:.2f} Mt CO2 (its published total: "
          f"{ENTITIES_2022['Chongqing Huafeng Chemical'] / 1e6:.2f} Mt)")
    print(f"  Coal needed to give the 2022 group Scope 1: {HIGH[2022] / COAL_CO2 / 1e6:.0f} Mt, "
          f"{HIGH[2022] / COAL_CO2 / energy:.0f} times the reported energy use")

    print("\nHigh totals less other sites, at the appraisal's factor of 298: N2O kt, and shortfall against 300 kg/t")
    for y in (2021, 2022, 2023):
        n2o = (HIGH[y] - LOW.get(y, other)) / 298
        print(f"  {y}: {n2o / 1e3:.0f} kt; {(acid(y) * 0.3 - n2o) / 1e3:.0f} kt short of {acid(y) * 0.3 / 1e3:.0f} kt")

    print("\nIf the low totals were all N2O, at least this share must be destroyed")
    print(f"  Chongqing plant 2022: {least_destroyed(ENTITIES_2022['Chongqing Huafeng Chemical'], 2022):.1f}%")
    for y, total in LOW.items():
        print(f"  group {y}: {least_destroyed(total, y):.1f}%")
    for y in (2022, 2023, 2024):
        print(f"  two units at most, {y}: {200 * UNIT_N2O / (acid(y) * FACTORS[0]):.0f}%")
    print(f"  2025, 257,900 t (parent company only, probably): {least_destroyed(ENV_REPORT_CO2E, 2025):.1f}%")

    # China's first biennial transparency report (December 2024), printed pp. 42-44:
    # adipic acid N2O 99.773 and 121.142 Mt CO2e at a warming value of 265; output 1.554 and 1.889 Mt.
    print("\nNational inventory against this plant, 2021")
    nat_co2e, nat_acid, unc = 121.142e6, 1.889e6, 0.141
    nat_n2o = nat_co2e / 265
    own = acid(2021)
    print(f"  national factor: {1e3 * nat_n2o / nat_acid:.0f} kg N2O per t of acid "
          f"({100 * nat_n2o / nat_acid / 0.3:.0f}% of 300); 2020: {1e3 * 99.773e6 / 265 / 1.554e6:.0f}")
    print(f"  plant share of national output: {100 * own / nat_acid:.0f}%")
    for label, n in (("central", nat_n2o), ("inventory 14.1% lower", nat_n2o * (1 - unc))):
        for other_factor in (0.300, 0.320, 0.330):
            least = n - (nat_acid - own) * other_factor
            print(f"  {label}, other plants venting {1e3 * other_factor:.0f} kg/t: plant at least "
                  f"{least / 1e3:.0f} kt N2O, {1e3 * least / own:.0f} kg/t, "
                  f"{100 * least / (own * 0.3):.0f}% of what forms at 300, {least * 265 / 1e6:.0f} Mt CO2e")
    print(f"  plant at the national factor: {nat_n2o / nat_acid * own * 265 / 1e6:.0f} Mt CO2e")


if __name__ == "__main__":
    main()
