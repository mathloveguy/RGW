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
              f" {s1 / RAW / coal:.1f} times use | coal counted twice {2 * co2[1]:.1f}")
    a, b = out[2024], out[2025]
    extra = [(b[0] - a[0]) * f * EXAMPLE / 1e6 for f in FORMED]
    print(f"2024-25: acid +{(b[0] - a[0]) / 1e3:.0f} kt; Scope 1 {b[1] - a[1]:+.1f};"
          f" added N2O at 265 {extra[0]:.1f}-{extra[1]:.1f}, less all 2025 recovery"
          f" {extra[0] - RECOVERY_EQ / 1e6:.1f}-{extra[1] - RECOVERY_EQ / 1e6:.1f};"
          f" CO2 change {b[2][1] - a[2][1]:+.1f} to {b[2][0] - a[2][0]:+.1f}")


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
    for y, s1, coal, gas in ((2024, 47.20, 9.9564, 365_498_900), (2025, 38.434129, 11.1895, 440_099_300)):
        co2 = coal * RAW + gas * gas_co2 / 1e6
        print(f"Hengli {y}: Scope 1 {s1:.1f}, coal and gas CO2 {co2:.1f}, rest {s1 - co2:.1f}")
    print(f"Hengli 300 kt untreated: {300_000 * .27 * EXAMPLE / 1e6:.1f}-{300_000 * .3 * EXAMPLE / 1e6:.1f} Mt;"
          f" catalyst 0.275 t/h x 8000 h x 310 = {0.275 * 8000 * GUIDE / 1e6:.3f} Mt")


if __name__ == "__main__":
    main()
    company()
    others()
