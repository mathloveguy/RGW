# Falsifiable Lab & Pilot Roadmap: Ultra-Dilute Methane Destruction

These three gates test the decisive physical assumptions from our models before spending on full-scale mine, agricultural, or atmospheric pilots. **No gate assumes commercial adoption or vendor pricing.**

## Gate 1 — Ultra-Low-ΔP Hydrophobic `Pd/PdO` Monolith (`40–100 cpsi`) Under Wet Coal-Mine VAM
- **Hypothesis tested:** Lowering honeycomb density from `200 cpsi` to `40–100 cpsi` ($d_h = 2.2\text{–}3.25\,\text{mm}$) at $u_0 \approx 0.9\,\text{m/s}$ slashes fan ΔP by ~4–8× while a hydrophobic washcoat (cutting $K_{\text{H}_2\text{O}}$ by 5×) keeps wet 2–3 vol% $\text{H}_2\text{O}$ autothermal operation alive down to **0.08–0.12% CH₄** (`800–1,200 ppm`).
- **Experiment:** 1,000-hour cyclic flow-reversal bench rig (`~100 Nm³/h` slipstream or synthetic humid air with 2.5 vol% $\text{H}_2\text{O}$, 20 mg/m³ coal dust, 1 ppm $\text{SO}_2$/$\text{H}_2\text{S}$, $\tau_{\text{sw}} = 60\,\text{s}$). Measure:
  1. True single-pass $\text{CH}_4$ conversion + valve bypass slip (paired 1-second inlet/outlet analyzers — avoiding the hourly-product covariance bias flagged in [`../global-methane/CHINA.md`](../global-methane/CHINA.md)).
  2. Pressure drop drift $\Delta P(t)$ across 1,000 h of dust loading.
  3. Catalyst light-off drift $\Delta T_{50}$ and Pd sintering/sulfur poisoning rate (extrapolating catalyst lifetime vs. our 5–6 yr baseline vs. 2 yr stress case).
- **Kill / pivot threshold:** Fails if dry-to-wet $\Delta T_{50} > 130\,\text{K}$ at 2.5% $\text{H}_2\text{O}$, or dust fouling doubles $\Delta P$ in <1,000 h, or extrapolated catalyst life <2.5 yr.

## Gate 2 — Structured-Packing `5GB1C` PDMS TPPB vs. Aqueous Control at `500 ppm CH₄`
- **Hypothesis tested:** Dispersed 15% v/v PDMS emulsion or immobilized PDMS film delivers $\ge 1.6\times$ higher elimination capacity (EC) than an identical aqueous `5GB1C` column without oil emulsification loss, foaming, or clogging over 90 days.
- **Experiment:** Two side-by-side 50 L structured-packing columns (`500 ppm` humid $\text{CH}_4$/air, EBRT 60–300 s, $28\text{–}30\,^\circ\text{C}$).
- **Measurements:** Real-time $K_G a_v$, steady-state EC ($\text{g CH}_4/\text{m}^3/\text{h}$), oil carryover/degradation rate (mg/m³), pump + fan $\text{kWh/kg CH}_4$, and biomass density ($\text{kg DCW/m}^3_{\text{bed}}$).
- **Kill / pivot threshold:** Fails to justify TPPB complexity if EC gain vs. aqueous control is `<1.3×`, or oil loss exceeds `$200/t CH₄`, or steady EC remains `<1.5 g/m³/h` at 500 ppm.

## Gate 3 — High-Affinity $\text{CH}_4$ Sorbent Screening & Cl-Radical Containment Check
- **Hypothesis tested (from IAST negative result):** Commercial hydrophobic zeolites (Silicalite-1, $K_H \approx 0.21\,\text{mol/kg/bar}$) cannot beat direct catalytic oxidation at 500 ppm because bed sensible heat exceeds $30\,\text{GWh}_{\text{th}}/\text{t CH}_4$ unrecovered (`>$3,650/tCO₂e₁₀₀` even at 95% heat recovery).
- **Screening bar for any candidate pre-concentrator sorbent:** Must demonstrate **dynamic wet breakthrough working capacity $\ge 5\,\text{mmol CH}_4/\text{kg}$ at 500 ppm and 70% RH** (~50× Silicalite-1) with $\text{CH}_4/\text{H}_2\text{O}$ selectivity suppressing co-adsorbed water below $50\,\text{mmol/kg}$ and <2% capacity loss over 1,000 thermal cycles.
- **Separate Cl-radical check (enclosed reactor only):** Measure net $\text{CH}_4$ destruction, apparent quantum yield, $\text{HCl}/\text{Cl}_2$ slip, and **chlorinated organic byproducts** ($\text{CH}_3\text{Cl}$, $\text{CH}_2\text{Cl}_2$, $\text{CHCl}_3$) by GC-MS in realistic air containing `1–10 ppb` VOCs and `60% RH`. Kill if chloromethane byproduct yield exceeds `0.5%` of destroyed $\text{CH}_4$ (net GWP/ozone/toxicity penalty) or $\text{Cl}_2$ slip exceeds occupational safety limits after scrubbing.
