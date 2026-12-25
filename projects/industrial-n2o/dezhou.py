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


if __name__ == "__main__":
    main()
