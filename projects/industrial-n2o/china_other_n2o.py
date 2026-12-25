"""Arithmetic for CHINA_OTHER_N2O.md. Run: python3 -I china_other_n2o.py

Emissions are Mt CO2e, output is Mt of product, factors are kg N2O per tonne,
so emissions = output * factor * GWP / 1000. GWP is 265 (IPCC AR5), as in
China's inventory and reporting forms; 273 (AR6) would add 3%.
"""

GWP = 265


def mt(output, factor, gwp=GWP):
    return output * factor * gwp / 1000


def implied(emissions, output):
    return emissions / output / GWP * 1000


# China BTR1, Tables 1-20 and 1-21: (Mt CO2e, Mt product)
INVENTORY = {
    "nitric acid": {2005: (12.463, 5.185), 2020: (21.331, 13.100), 2021: (23.012, 14.270)},
    "adipic acid": {2005: (15.768, 0.203), 2020: (99.773, 1.554), 2021: (121.142, 1.889)},
    "caprolactam": {2005: (0.506, 0.212), 2020: (8.417, 3.529), 2021: (9.442, 3.959)},
}

if __name__ == "__main__":
    print("Inventory: implied kg N2O per t")
    for name, years in INVENTORY.items():
        for year, (e, out) in years.items():
            print(f"  {name:12} {year}: {e:7.1f} Mt CO2e, {e / GWP * 1000:5.1f} kt N2O, "
                  f"{implied(e, out):6.1f} kg/t")
    other_2021 = sum(INVENTORY[n][2021][0] for n in ("nitric acid", "caprolactam"))
    print(f"  nitric + caprolactam 2021: {other_2021:.1f}")

    # Nitric acid, 2024: output from the nitrogen fertiliser association (search only).
    nitric_out = 15.48
    f_nitric = implied(*INVENTORY["nitric acid"][2021])
    nitric = {"low": mt(nitric_out, 4.0), "central": mt(nitric_out, f_nitric),
              "high": mt(nitric_out, 9.0)}
    # Lower output figure also published for 2024 (search only).
    print(f"\nNitric 2024: {', '.join(f'{k} {v:.1f}' for k, v in nitric.items())}")
    print(f"  output 13.54 instead of 15.48, central: {mt(13.54, f_nitric):.1f}")
    # Residual with tertiary abatement: 0.6 kg/t (A6.4-AMM-002, median of abating plants).
    residual = mt(nitric_out, 0.6)
    print("  cut available down to 0.6 kg/t: "
          + ", ".join(f"{k} {v - residual:.1f}" for k, v in nitric.items()))

    # Caprolactam, 2024 output 6.54 Mt (search only).
    cpl_out, hpo = 6.54, 0.168  # HPO share of capacity, end 2022 (search only)
    f_cpl = {"low": hpo * 9 + (1 - hpo) * 0.0,      # ammoximation N2O all destroyed
             "central": hpo * 9 + (1 - hpo) * 3.9,  # ammoximation as at one Hangzhou line
             "high": 9.0}                           # inventory: IPCC default, all output
    print("Caprolactam 2024: "
          + ", ".join(f"{k} {mt(cpl_out, f):.1f} ({f:.1f} kg/t)" for k, f in f_cpl.items()))
    # One ammoximation line: 2,600 t N2O destroyed in 20 months, 400,000 t/a capacity.
    print(f"  Hangzhou line: {2600 / (20 / 12) / 400000 * 1000:.1f} kg/t at full capacity")

    total = {k: nitric[k] + mt(cpl_out, f_cpl[k]) for k in nitric}
    print("Both, 2024: " + ", ".join(f"{k} {v:.1f}" for k, v in total.items())
          + " (threshold 58)")

    # Share of nitric output left unabated, if the inventory average is right and
    # plants are either at F (unabated) or 0.6 kg/t (abated).
    print("Unabated share of nitric output:")
    for formation in (6.1, 8.0, 9.0):
        share = min(1.0, (f_nitric - 0.6) / (formation - 0.6))
        print(f"  formation {formation}: {share:.0%}")

    # Vendor claims for two catalyst installations: implied kg N2O removed per t.
    for name, t_co2, capacity in (("Hengli", 690_000, 300_000), ("Lutianhua", 275_000, 135_000)):
        print(f"{name}: {t_co2 / capacity / 298 * 1000:.1f}-"
              f"{t_co2 / capacity / 265 * 1000:.1f} kg/t (GWP 298 or 265)")
