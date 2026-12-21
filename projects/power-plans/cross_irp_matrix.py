#!/usr/bin/env python3
"""Standardized cross-IRP comparison matrix across all 7 audited 2026-2027 U.S. utility IRPs.

Standardizes CO2 metrics to $/metric tCO2 (1 short ton = 0.90718474 metric tons) while
preserving native units, raw (undiscounted) vs PV tags, and real vs nominal price bases.
Do not infer utility adoption, commission orders, or avoided emissions from these checks.

Usage:
  python3 -B projects/power-plans/cross_irp_matrix.py
"""

SHORT_TO_METRIC = 0.90718474

# Each row draws directly from the corresponding verified audit script/report in this folder.
IRPS = [
    {
        "utility": "PacifiCorp",
        "docket": "2027 Draft IRP (PIMs Jan/Feb 2027)",
        "key_date": "2027-03-31 (final)",
        "native_co2": "short t",
        "gas_skew_b": None,  # Bundled LN/MN/MM/HH/SC futures; no isolated symmetric gas shock
        "gas_skew_ratio": None,
        "co2_price": "LN/MN $0; MM $18.6->$63.0; HH $64.6->$83.0; SC $99.7->$199.9 /short t (implied)",
        "co2_price_2046_metric": 199.9 / SHORT_TO_METRIC,  # SC implied, basis unstated in summary
        "ll_delta": "n/a (coal-retention focus; no DC-only case audited)",
        "abate_label": "Base SC vs MN (Total PVRR, 6.33%)",
        "abate_raw_short": 14.65,
        "abate_raw_metric": 16.15,
        "abate_pv_metric": 32.07,
        "discount": "6.33%",
    },
    {
        "utility": "Dominion Energy",
        "docket": "VA PUR-2026-00163 / NC Rule R8-60",
        "key_date": "2027 (VA/NC review)",
        "native_co2": "short t",
        "gas_skew_b": (20.5, 10.1),
        "gas_skew_ratio": 2.03,
        "co2_price": "VA RGGI only $34.42 (2029)->$85.27/short t (2046) nom.",
        "co2_price_2046_metric": 85.27 / SHORT_TO_METRIC,  # nominal $
        "ll_delta": "-44.8% new gas (8,965->4,949 MW); -$24.5B DC Restr. / -$28.0B Low Load",
        "abate_label": "n/a (no cumulative CO2 table)",
        "abate_raw_short": None,
        "abate_raw_metric": None,
        "abate_pv_metric": None,
        "discount": "n/a (App 4I)",
    },
    {
        "utility": "TVA",
        "docket": "FR Doc. 2026-25259 (EIS scoping)",
        "key_date": "2027-01-29 (scoping)",
        "native_co2": "short t",
        "gas_skew_b": (44.898155, 23.594163),
        "gas_skew_ratio": 1.90,
        "co2_price": "Scen 3 only $50.60->$96.18/short t (2032+)",
        "co2_price_2046_metric": 89.86 / SHORT_TO_METRIC,  # W1 Scenario 3, V15 (2046)
        "ll_delta": "-2.30 GW net 2040 gas (-$8.1B Low Growth); 26.23 GW w/ Supercharged",
        "abate_label": "1C vs 1A PVRR (2026-50), higher tail unserved ratio",
        "abate_raw_short": 57.80,
        "abate_raw_metric": 63.71,
        "abate_pv_metric": None,
        "discount": "7.00%",
    },
    {
        "utility": "APS",
        "docket": "ACC E-99999A-25-0058",
        "key_date": "2027-02-10 (comments)",
        "native_co2": "metric t",
        "gas_skew_b": None,  # High Fuel +$2.96B only; zero low-gas case
        "gas_skew_ratio": None,
        "co2_price": "$0 (zero carbon-price case)",
        "co2_price_2046_metric": 0.0,
        "ll_delta": "-54.8% future gas (4,978->2,251 MW, 0 MW CC); $2,530M pipeline sunk",
        "abate_label": "FC 2031 exit (#1 vs #3); #8 vs #9 = $22.40/t",
        "abate_raw_short": 29.70,
        "abate_raw_metric": 32.74,
        "abate_pv_metric": 63.83,
        "discount": "7.18%",
    },
    {
        "utility": "Ameren Missouri",
        "docket": "MoPSC EO-2027-0098",
        "key_date": "2027-02-25 (150-day)",
        "native_co2": "metric t",
        "gas_skew_b": (8.332, 5.666),
        "gas_skew_ratio": 1.47,
        "co2_price": "2046 Real 2025$: Low $5.91 / Mid $16.42 / High $63.90 /metric t",
        "co2_price_2046_metric": 16.42,  # Mid real 2025$ (High = $63.90)
        "ll_delta": "Base->Low LL -$10.95B (Y vs M); No LL -$43.08B (A vs M)",
        "abate_label": "Labadie 2036 (J vs M; rng $20.41-$61.23/t)",
        "abate_raw_short": 27.77,
        "abate_raw_metric": 30.62,
        "abate_pv_metric": None,
        "discount": "6.96%",
    },
    {
        "utility": "NV Energy",
        "docket": "PUCN 26-05007",
        "key_date": "2027 (order pending)",
        "native_co2": "mixed (short/metric)",
        "gas_skew_b": (12.124, 8.808),
        "gas_skew_ratio": 1.38,
        "co2_price": "IWG 3% Avg $71.16->$52.12/metric t PV; ECON-7",
        "co2_price_2046_metric": 55.49,  # 2046 IWG 3% Avg 2027$ discounted (Table G-1)
        "ll_delta": "Base Minus: -$39.90B (20-yr) / -$48.79B (24-yr); 64% of 2046 sales",
        "abate_label": "Low Carbon vs Obsidian (2027-50; 3% SCC = 91.1%)",
        "abate_raw_short": 63.08,
        "abate_raw_metric": 69.54,
        "abate_pv_metric": None,
        "discount": "7.48%/7.38%",
    },
    {
        "utility": "DTE Electric",
        "docket": "MPSC U-22168 (w/ U-22057)",
        "key_date": "2027-02-04 (testimony)",
        "native_co2": "tons (unspec.)",
        "gas_skew_b": None,  # No matched high/low fuel pair in this audit
        "gas_skew_ratio": None,
        "co2_price": "No CO2 adder (Manning A73). Capture assumed from 2035",
        "co2_price_2046_metric": None,
        "ll_delta": "-$10.190bn PV without OACS+Google and linked resources. Extension cuts H2 CTs 83.3%",
        "abate_label": "No common dispatch shown for A-2.3 and MIRPP A-15",
        "abate_raw_short": None,
        "abate_raw_metric": None,
        "abate_pv_metric": None,
        "discount": "7.00% pre-tax, t=0 in 2027",
    },
]


def verify_and_print() -> None:
    print("=== CROSS-IRP STANDARDIZED MATRIX (7 U.S. UTILITIES, 2026-2027) ===")
    print("Note: Dollar bases (real vs nominal, discounted IWG vs undiscounted) are NOT equated across rows.\n")

    for r in IRPS:
        # Assert gas-price skew ratio consistency
        if r["gas_skew_b"] is not None:
            up, dn = r["gas_skew_b"]
            calc = up / dn
            assert abs(calc - r["gas_skew_ratio"]) < 0.01, f"{r['utility']}: {calc:.3f} vs {r['gas_skew_ratio']}"
        # Assert short-ton to metric-ton conversion consistency
        if r["abate_raw_short"] is not None and r["abate_raw_metric"] is not None:
            conv = r["abate_raw_short"] / SHORT_TO_METRIC
            assert abs(conv - r["abate_raw_metric"]) <= 0.10, f"{r['utility']}: conv={conv:.2f} vs {r['abate_raw_metric']}"

    header = "| Utility | Key Date & Docket | Gas Skew (`+Hi / −Lo`) | Ref. Peak/2046 CO₂ (`$/metric t`) | Large-Load Impact | Raw Abatement (`$/metric t` [native]) | PV Abatement (`$/metric t`) |"
    sep = "|---|---|---|---|---|---|---|"
    print(header)
    print(sep)
    for r in IRPS:
        if r["gas_skew_b"] is not None:
            up, dn = r["gas_skew_b"]
            g_str = f"{r['gas_skew_ratio']:.2f}:1 (`+${up:.1f}B / −${dn:.1f}B`)"
        elif r["utility"] == "APS":
            g_str = "n/a (`+$2.96B` High only; no Low)"
        elif r["utility"] == "PacifiCorp":
            g_str = "n/a (bundled futures)"
        else:
            g_str = "n/d (not in cache)"

        c_str = r["co2_price"]
        if r["co2_price_2046_metric"] is not None and r["co2_price_2046_metric"] > 0:
            if r["utility"] == "NV Energy":
                c_str = f"non-internalized (IWG 3% 2046 PV ~`${r['co2_price_2046_metric']:.1f}/t`; {c_str})"
            else:
                c_str = f"~`${r['co2_price_2046_metric']:.1f}/t` ({c_str})"

        if r["abate_raw_metric"] is not None:
            ab_str = f"`${r['abate_raw_metric']:.2f}` (`${r['abate_raw_short']:.2f}/short t`; {r['abate_label']})"
        else:
            ab_str = r["abate_label"]

        pv_str = f"`${r['abate_pv_metric']:.2f}` (@{r['discount']})" if r["abate_pv_metric"] is not None else "n/a"
        print(f"| **{r['utility']}** | {r['key_date']} (`{r['docket']}`) | {g_str} | {c_str} | {r['ll_delta']} | {ab_str} | {pv_str} |")

    # Summary checks
    ratios = [r["gas_skew_ratio"] for r in IRPS if r["gas_skew_ratio"] is not None]
    raw_sel = [r["abate_raw_metric"] for r in IRPS if r["utility"] in ("PacifiCorp", "TVA", "APS", "Ameren Missouri")]
    print(f"\nChecks PASS ({len(IRPS)} IRPs). Gas-skew range {min(ratios):.2f}:1 to {max(ratios):.2f}:1 (n={len(ratios)}). Selected modeled portfolio ratios ${min(raw_sel):.2f}-${max(raw_sel):.2f}/metric tCO2 (n={len(raw_sel)}, different cost bases, reliability and rounding).")


if __name__ == "__main__":
    verify_and_print()
