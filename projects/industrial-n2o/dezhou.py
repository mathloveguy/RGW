"""Reconcile production, recovery, inventory factors and overpass rates. See DEZHOU.md."""

HOURS = 8760
DESIGN = 526_600  # t adipic acid/year
UTILIZATION = 0.8996
RECOVERY = 20_530  # approx t N2O, consolidated
RECOVERY_EQ = 5_440_700  # t CO2e
DIRECT, PURCHASED, TOTAL = 50_269_984, 1_857_995.52, 52_127_979.52
GUIDE = 310
EXAMPLE = round(RECOVERY_EQ / RECOVERY)
RATES = (0.220, 0.291, 0.300)  # peer endpoints, then the nitric oxidation default
PROXY = DESIGN * UTILIZATION
TANAGER = (19.6, 17.7, 21.2)  # central and reported endpoints, t N2O/h
EMIT = 19.2  # one rate from the averaged picture of four days; no range given


def main():
    if abs(DIRECT + PURCHASED - TOTAL) > 0.01 or abs(EXAMPLE * RECOVERY - RECOVERY_EQ) > 500:
        raise ValueError("ESG rounding")
    print(f"Implied adipic acid output {PROXY:,.2f} t. Approximate recovery factor {EXAMPLE}.")
    print("kg/t | formed t | recovered % | remaining t | Mt CO2e at 265, 310 | difference Mt")
    for factor in RATES:
        formed = PROXY * factor
        remaining = formed - RECOVERY
        print(round(factor * 1000), f"{formed:.1f}", f"{100 * RECOVERY / formed:.2f}",
              f"{remaining:.1f}", *(f"{remaining * g / 1e6:.3f}" for g in
                                    (EXAMPLE, GUIDE, GUIDE - EXAMPLE)))
    print("Maximum inlet at 90% recovery of routed gas (t)", round(RECOVERY / 0.90))
    print("Share of gas routed at 90% unit efficiency (%)",
          [round(100 * RECOVERY / (0.90 * f * PROXY), 2) for f in RATES])
    print("If held for 8760 hours, no claim that the passes represent 2025:")
    for q in (*TANAGER, EMIT):
        print(q, "t/h ->", round(q * HOURS), "t N2O. Mt CO2e",
              *(round(q * HOURS * g / 1e6, 3) for g in (EXAMPLE, GUIDE)))
    print("Full design, before recovery (t/h)", [round(DESIGN * f / HOURS, 2) for f in RATES])
    # Preserve the two-site, full-output comparison under the earlier peer assumption.
    print("Dezhou + Chongqing, Mt N2O, central / low / high peer at design",
          *[round(v / 1e6, 3) for v in ((19.6 + 55.6) * HOURS,
                                       (17.7 + 35.9) * HOURS, (DESIGN + 1_500_000) * RATES[1])])


# Carbon leaving in three large products (Mt CO2 equivalent): 2025 capacity x utilization x carbon fraction.
PRODUCTS = (3.07 * 1.1090 * 12 / 60      # urea
            + 1.50 * 1.0056 * 24 / 60    # acetic acid
            + 0.48 * 0.4196 * 36 / 73    # DMF
            ) * 44 / 12
CARBON = (0.50, 0.75)  # range for raw coal
# Purchased power and steam in tce: 0.1229 kgce/kWh; 29.3076 GJ/tce.
BOUGHT = (3_474_646_944 * 0.1229e-3 + 3_119_283 / 29.3076) / 1e6  # Mtce
BOUGHT_HIGH = (3_474_646_944 * 0.30e-3 + 3_119_283 / 29.3076) / 1e6  # Mtce, power at about its equivalent value
FUEL_SHARE = 1 / 3  # assumed share of fuel coal in all coal, if additional to raw coal


def carbon_cases():
    """2025 only: CO2 from coal under different readings, and Scope 1 minus it."""
    s1, tce, coal = DIRECT / 1e6, 9.42617222, 9.1618
    raw = [coal * c * 44 / 12 for c in CARBON]
    cases = {"no carbon in products": (coal * RAW, tce * TCE),
             "less three products": (raw[0] - PRODUCTS, max(raw[1], tce * TCE) - PRODUCTS),
             "fuel coal extra, one third": tuple(r / (1 - FUEL_SHARE) - PRODUCTS for r in raw),
             "energy total is fuel only": (raw[0] + (tce - BOUGHT_HIGH) * TCE - PRODUCTS,
                                           raw[1] + (tce - BOUGHT) * TCE - PRODUCTS)}
    print(f"\nCarbon in urea, acetic acid and DMF {PRODUCTS:.2f} Mt CO2; bought power and steam {BOUGHT:.2f} Mtce")
    for name, (lo, hi) in cases.items():
        print(f"{name}: CO2 {lo:.1f}-{hi:.1f}; remainder {s1 - hi:.1f}-{s1 - lo:.1f}")
    print("Nitric acid N2O per 200 kt acid at an assumed 5-12 kg/t, Mt:",
          f"{200e3 * 5 * EXAMPLE / 1e9:.1f}-{200e3 * 12 * GUIDE / 1e9:.1f}")


# Company totals. [S] = read only in search results of reposted reports.
TCE = 0.0293076 * 94.6  # t CO2 per tce if all energy were bituminous coal (IPCC 94.6 kg/GJ)
RAW = 0.60 * 44 / 12  # t CO2 per t raw coal: assumed 60% carbon, all oxidized
SHARE1 = DIRECT / TOTAL  # 2025 Scope 1 share, used where the split was not found
FORMED = (0.270, 0.300)
#      adipic t, total Mt, Scope 1 Mt or None, energy Mtce, raw coal Mt, N2O recovered t
YEARS = {2023: (326_600 * 1.1109, 49.45650349, None, 6.57684505, 5.358, 0),  # all [S]
         2024: (DESIGN * 0.5233, 46.466728, None, 9.676089, 8.5695, 0),  # all [S]; recovery unknown
         2025: (PROXY, TOTAL / 1e6, DIRECT / 1e6, 9.42617222, 9.1618, RECOVERY)}


def company():
    print("\nCompany totals, Mt CO2e")
    out = {}
    for y, (acid, total, s1, tce, coal, rec) in YEARS.items():
        s1 = s1 or total * SHARE1
        co2 = coal * RAW, tce * TCE
        rest = s1 - co2[1], s1 - co2[0]
        gas = [[(acid * f - rec) * g / 1e6 for f in FORMED] for g in (EXAMPLE, GUIDE)]
        out[y] = acid, s1, co2
        print(y, f"acid {acid / 1e3:.1f} kt | Scope 1 {s1:.2f} | CO2 {co2[0]:.1f}-{co2[1]:.1f} |"
              f" remainder {rest[0]:.1f}-{rest[1]:.1f} | N2O at 265 {gas[0][0]:.1f}-{gas[0][1]:.1f},"
              f" at 310 {gas[1][0]:.1f}-{gas[1][1]:.1f} | coal needed for Scope 1 {s1 / RAW:.1f} Mt,"
              f" {s1 / RAW / coal:.1f} times use | raw coal at 75% plus energy {coal * max(CARBON) * 44 / 12 + co2[1]:.1f}")
    a, b = out[2024], out[2025]
    extra = [(b[0] - a[0]) * f * EXAMPLE / 1e6 for f in FORMED]
    print(f"2024-25: acid +{(b[0] - a[0]) / 1e3:.0f} kt; Scope 1 {b[1] - a[1]:+.1f};"
          f" added N2O at 265 {extra[0]:.1f}-{extra[1]:.1f}, less all 2025 recovery"
          f" {extra[0] - RECOVERY_EQ / 1e6:.1f}-{extra[1] - RECOVERY_EQ / 1e6:.1f};"
          f" CO2 change {b[2][1] - a[2][1]:+.1f} to {b[2][0] - a[2][0]:+.1f}")


def energy_split():
    """Session lead's cross-check, 2025: what the energy total says about coal outside the raw-coal line."""
    tce, coal, s1 = 9.42617222, 9.1618, DIRECT / 1e6
    power = [3_474_646_944 * k / 1e9 for k in (0.1229, 0.30)]  # Mtce at calorific value, then about the equivalent value
    steam = 3_119_283 / 29.3076 / 1e6
    lo, hi = tce - steam - power[1], tce - steam - power[0]    # coal energy inside the total
    print(f"\nEnergy total less bought power ({power[0]:.2f}-{power[1]:.2f}) and steam ({steam:.2f}):"
          f" {lo:.2f}-{hi:.2f} Mtce of coal")
    print(f"  the listed raw coal alone would need {lo / coal * 29.3076:.1f}-{hi / coal * 29.3076:.1f} GJ/t;"
          f" at 22-25 GJ/t it supplies {coal * 22 / 29.3076:.2f}-{coal * 25 / 29.3076:.2f} Mtce,"
          f" leaving {lo - coal * 25 / 29.3076:.2f}-{hi - coal * 22 / 29.3076:.2f} of other coal")
    gross = lo * TCE, hi * TCE
    rest = s1 - gross[1], s1 - gross[0]
    net = rest[0] + PRODUCTS, rest[1] + PRODUCTS
    print(f"  total includes feedstock: coal CO2 at most {gross[0]:.1f}-{gross[1]:.1f}; remainder at least"
          f" {rest[0]:.1f}-{rest[1]:.1f}; after carbon in three products {net[0]:.1f}-{net[1]:.1f}")
    for g in (EXAMPLE, GUIDE):
        gas = [(PROXY * f - RECOVERY) * g / 1e6 for f in FORMED]
        print(f"    untreated N2O after recovery at {g}: {gas[0]:.1f}-{gas[1]:.1f}; remainder is"
              f" {100 * rest[0] / gas[1]:.0f}-{100 * net[1] / gas[0]:.0f}% of it")
    print(f"  total is fuel only: {lo * 29.3076 / 25:.1f}-{hi * 29.3076 / 21:.1f} Mt of fuel coal at 21-25 GJ/t,"
          f" {lo * 29.3076 / 25 / coal:.1f}-{hi * 29.3076 / 21 / coal:.1f} times the raw coal")
    raw = [coal * c * 44 / 12 for c in CARBON]
    print(f"    remainder if fuel only, after carbon in three products:"
          f" {s1 - raw[1] - gross[1] + PRODUCTS:.1f}-{s1 - raw[0] - gross[0] + PRODUCTS:.1f}")
    for y, (acid, total, s1y, e, c, rec) in YEARS.items():
        print(f"  {y}: energy total per tonne of raw coal {e / c * 29.3076:.1f} GJ/t before taking out power and steam")


def others():
    """Shenma and Hengli, for PRODUCER_REPORTS.md."""
    gas_co2 = 21.6e-4  # t CO2 per m3 of natural gas (rounded factor)
    s1, quota, gas = 1.202020, 0.992735, 49_604_683 * gas_co2 / 1e6
    print("\nShenma 2024, Mt: Scope 1", s1, "| allowances", quota, f"| gas {gas:.2f} |"
          f" left without allowances' CO2 {s1 - quota:.2f} = {(s1 - quota) * 1e6 / EXAMPLE:.0f} t N2O")
    for acid in (171_227, 290_000):
        print(f"  acid {acid}: N2O formed {acid * .27 / 1e3:.0f}-{acid * .3 / 1e3:.0f} kt ="
              f" {acid * .27 * EXAMPLE / 1e6:.1f}-{acid * .3 * EXAMPLE / 1e6:.1f} Mt;"
              f" all of Scope 1 is {100 * s1 * 1e6 / (acid * .27 * EXAMPLE):.0f}% of the lower")
    # Shenma 2025: sustainability report p.96 (Scope 1), pp.3-4 and 49-50 (43 kt a year); annual report p.32
    s25, stated, use, lines = 0.11632617, 43.0, 0.95, {"all": 290, "3-4": 162, "1-2": 128}
    lo, hi = (lines["all"] * use * f for f in (.27, .30))
    share = [100 * s25 * 1e3 / (x * EXAMPLE) for x in (hi, lo)]
    print(f"Shenma 2025: acid {lines['all'] * use:.1f} kt forms {lo:.1f}-{hi:.1f} kt ="
          f" {lo * EXAMPLE / 1e3:.1f}-{hi * EXAMPLE / 1e3:.1f} Mt; Scope 1 {s25:.3f} Mt is"
          f" {share[0]:.2f}-{share[1]:.2f}% of it (treatment needed {100 - share[1]:.1f}-{100 - share[0]:.1f}%)")
    print(f"  stated {stated:.0f} kt a year = {100 * stated / hi:.0f}-{100 * stated / lo:.0f}% of formation;"
          f" lines 3-4 at full output and 254-300 kg/t {lines['3-4'] * .254:.1f}-{lines['3-4'] * .3:.1f} kt;"
          f" verified rate {13_207 * 365 / 159 / 1e3:.1f} kt a year, {100 * (1 - 95.73 / 13_207):.1f}% destroyed")
    a12 = [lines["1-2"] * use * f for f in (.27, .30)]
    print(f"  lines 1-2 form {a12[0]:.1f}-{a12[1]:.1f} kt; less 9 kt recovery {a12[0] - 9:.1f}-{a12[1] - 9:.1f} kt"
          f" = {(a12[0] - 9) * EXAMPLE / 1e3:.1f}-{(a12[1] - 9) * EXAMPLE / 1e3:.1f} Mt; less 21 kt"
          f" {a12[0] - 21:.1f}-{a12[1] - 21:.1f} kt")
    assert 0.5 < share[0] < share[1] < 0.6 and 52 <= 100 * stated / hi < 100 * stated / lo < 58
    assert lines["3-4"] * .254 < stated < lines["3-4"] * .3 and 23.5 < a12[0] - 9 < a12[1] - 9 < 27.6
    # Fuel rows on the same page (p.96): coal t, gas m3, direct energy in 10^4 t of coal equivalent, Scope 1 Mt.
    # Petrol and diesel add under 0.001 Mt. Factors from memory of the national guidelines, as ranges.
    for y, (coal, gas_m3, tce, s1y) in {2024: (594_885, 46.22e6, 47.61, s1), 2025: (1_288_022, 50_186_425.81, 86.10, s25)}.items():
        gas_mt = gas_m3 * gas_co2 / 1e6
        cases = [(tce * 1e4 - gas_m3 * kgce / 1e3) * 29.3076 / 1e6 * c * 44 / 12 * ox / 1e3
                 for kgce in (1.2143, 1.33) for c in (25.8, 27.5) for ox in (.93, .99)]
        c_lo, c_hi = min(cases), max(cases)
        print(f"  {y} fuel: coal {coal:,} t -> {c_lo:.2f}-{c_hi:.2f} Mt CO2 ({c_lo / s1y:.1f}-{c_hi / s1y:.1f} x Scope 1);"
              f" gas {gas_mt:.3f} Mt = {100 * gas_mt / s1y:.0f}% of Scope 1; left after coal and gas"
              f" {s1y - c_hi - gas_mt:.2f} to {s1y - c_lo - gas_mt:.2f} Mt")
        if y == 2024:
            assert c_lo + gas_mt < s1y < c_hi + gas_mt and (s1y - c_lo - gas_mt) * 1e6 / EXAMPLE < 130
        else:
            assert 0.9 < gas_mt / s1y < 0.95 and 17 < c_lo / s1y < c_hi / s1y < 21
    scope2 = 1_178_851.7 * 0.5306 + 4_130_313.64 * 0.11
    print(f"  2025 Scope 2 from power x 0.5306 + steam x 0.11: {scope2:,.2f} t (reported 1,079,833.21)")
    assert abs(scope2 - 1_079_833.21) < 0.01
    for y, s1, coal, gas in ((2024, 47.20, 9.9564, 365_498_900), (2025, 38.434129, 11.1895, 440_099_300)):
        co2 = coal * RAW + gas * gas_co2 / 1e6
        print(f"Hengli {y}: Scope 1 {s1:.1f}, coal and gas CO2 {co2:.1f}, rest {s1 - co2:.1f}")
    print(f"Hengli 300 kt untreated: {300_000 * .27 * EXAMPLE / 1e6:.1f}-{300_000 * .3 * EXAMPLE / 1e6:.1f} Mt;"
          f" catalyst 0.275 t/h x 8000 h x 310 = {0.275 * 8000 * GUIDE / 1e6:.3f} Mt")


if __name__ == "__main__":
    main()
    company()
    carbon_cases()
    energy_split()
    others()
