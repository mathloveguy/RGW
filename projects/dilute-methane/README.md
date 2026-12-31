# Ultra-Dilute Methane Destruction Physics (`2 ppm – 10,000 ppm CH₄`)

> **Status:** Complete, independently audited first-principles modeling pillar (`82 / 82` automated checks passing in [`verify_all.py`](verify_all.py), all 20/20 `rco_autothermal.csv` rows converged with `<2 × 10⁻¹²` PDE cycle energy conservation; see [`AUDIT.md`](AUDIT.md)). **Model results only** — not vendor quotes, field deployment, or verified emissions cuts.

## Research Question

Conventional Regenerative Thermal Oxidizers (RTOs) stall below `~0.25–0.40% CH₄`, stranding the bulk of underground coal-mine ventilation air methane (VAM — directly illuminating the `8.70 Mt/yr` China VAM gap flagged in [`../global-methane/CHINA.md`](../global-methane/CHINA.md)), diffuse landfill/manure vents, and livestock barn exhaust. Across **4 orders of magnitude (`2 ppm → 10,000 ppm`)**, where do thermal, catalytic, biological, adsorptive pre-concentration, and photonic pathways actually hit physical walls?

## Headline Findings

1. **Coarse-channel monolithic RCO unlocks sub-0.25% VAM at `$15–$29/tCO₂e₁₀₀`.** Exact energy-conserving 1D unsteady PDE solves show `RTO_3BED_MONO` bottoms at `0.194% CH₄` (`$9.13/tCO₂e₁₀₀`, `1,851 Pa`). Switching to `Pd/Al₂O₃` `40–100 cpsi` monoliths drops the autothermal floor to **`0.095–0.098% CH₄`** (`$24.03–$25.11/tCO₂e₁₀₀`), unlocking **`24.76 Mt CH₄/yr` (`0.670 Gt CO₂e₁₀₀ / 1.975 Gt CO₂e₂₀/yr`, `8.21 Mt/yr` China VAM)** below `$35/tCO₂e₁₀₀` (`0.0354 °C` avoided by 2060, `~35,403` ozone deaths & `3.59 Mt` staple crops/yr in idealized UNEP GMA scaling).
2. **Narrowing `cat_frac` defeats the Matros shoulder-ignition penalty.** On `RCO_40CPSI_ULD`, wide `cat_frac=0.50` lets dry catalyst ignite at the outer shoulder, pushing exit temp *up* (`44.5 → 48.8 °C`); narrowing to `cat_frac=0.20` cuts Pd cost `2.5×` (`$109.6 → $43.8/t CH₄`) and lowers the autothermal floor to **`0.0887% CH₄` wet / `0.0897% CH₄` dry** (`$13.75/tCO₂e₁₀₀` at `1,500 ppm`).
3. **Three decisive negative results save wasted R&D:**
   - **Hydrophobic zeolite (Silicalite-1) thermal swing fails by `>100×` at 500 ppm.** Exact 4-component IAST gives `q_CH4 = 0.105 mmol/kg` (`1.68 mg/kg`), demanding **`30.5 GWh_th/t CH₄`** unrecovered (**`$3,651/tCO₂e₁₀₀` even with 95% heat recovery**). A sorbent needs `≥250–500×` higher $K_H$ while rejecting $\text{H}_2\text{O}$ and $\text{CO}_2$.
   - **PDMS silicone oil (`17.2×` CH₄ solubility) delivers only `1.59–1.91×` bioreactor EC gain.** Aqueous biofilm resistance dilutes the vector boost; engineered columns still need **`63–134 m³`** per `t CH₄/yr` at `500 ppm` (`$282–$301/tCO₂e₁₀₀`), losing `4.2–10.7×` to RCO/RTO across `200–10,000 ppm`.
   - **Direct photocatalysis hits a brutal photon-flux wall** (`23,798 km²` per `Mt CH₄/yr` at 1% AQY). `Cl•` photolysis shrinks area `~100×` (`249 km²/Mt` at `1.93 ppm`, photon-only LED **`$118.6/tCO₂e₁₀₀`**; `$117.02` log-interpolated at `2.0 ppm`), but **76–84%** of `Cl•` atoms are scavenged by background $\text{O}_3$/VOCs at ambient `1.93 ppm`.

## Files & Reproduction

| File | Description |
|---|---|
| [`common.py`](common.py) | Shared physical constants, ideal-gas properties, AR6 Table 7.15 metrics, UNEP GMA factors |
| [`rco_pde.py`](rco_pde.py) | Exact energy-conserving 1D unsteady counter-flow RCO/RTO PDE solver → `rco_autothermal.csv`, `rco_sweep.csv`, `rco_sensitivity.csv` |
| [`bioreactor_tppb.py`](bioreactor_tppb.py) | Plug-flow gas-liquid-biofilm model (`5GB1C`, PDMS TPPB, upland, passive) → `bio_sweep.csv` |
| [`preconc_photonic.py`](preconc_photonic.py) | `1/y` fan law, 4-component IAST Silicalite-1/ZSM-5, solar UV & `Cl•` competition → `thermo_fan_bounds.csv`, `zeolite_iast.csv`, `photonic_cl_bounds.csv` |
| [`global_ch4_ladder.py`](global_ch4_ladder.py) | Unified real-tech ladder, global bins, MACC & 2-box warming ODE → `concentration_ladder.csv`, `global_source_bins.csv`, `global_macc_climate.csv` |
| [`verify_all.py`](verify_all.py) | `82 / 82` conservation, kinetics, IAST, monotonicity & CSV checks |
| [`RCO_AUTOTHERMAL.md`](RCO_AUTOTHERMAL.md) | Detailed PDE, `40 vs 200 cpsi` ΔP, Matros shoulder effect & catalyst sensitivity report |
| [`BIOREACTORS.md`](BIOREACTORS.md) | Detailed bioreactor / PDMS TPPB resistance decomposition report |
| [`PRECONC_AND_PHOTONIC.md`](PRECONC_AND_PHOTONIC.md) | Detailed fan law, zeolite IAST negative result & photonic/`Cl•` report |
| [`CONCENTRATION_LADDER.md`](CONCENTRATION_LADDER.md) | Unified `2–10,000 ppm` ladder, China VAM gap & MACC climate/ozone ledger |
| [`LAB_ROADMAP.md`](LAB_ROADMAP.md) | 3 falsifiable bench-to-pilot decision gates |

```bash
cd projects/dilute-methane
python3 bioreactor_tppb.py
python3 preconc_photonic.py
python3 rco_pde.py
python3 global_ch4_ladder.py
python3 verify_all.py
```

## Next Independent Action
Run [Gate 1](LAB_ROADMAP.md#gate-1--ultra-low-Δp-hydrophobic-pdpdo-monolith-40100-cpsi-under-wet-coal-mine-vam): 1,000-hour cyclic reversal bench test on `40–100 cpsi` hydrophobic `Pd/PdO` monoliths with `2.5% H₂O`, `20 mg/m³` coal dust, and `1 ppm SO₂/H₂S`, measuring true paired 1-second conversion, bypass slip, ΔP drift, and catalyst lifetime.
