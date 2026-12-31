# Biological Methane Destruction: Aqueous Biofilters, PDMS TPPBs, and High-Affinity Methanotrophs

> **Epistemic label:** First-principles 1D plug-flow mass-transfer + biofilm Thiele-modulus model (`bioreactor_tppb.py`, output [`results/bio_sweep.csv`](results/bio_sweep.csv)) anchored to published kinetic and partition parameters (He et al. 2023 *PNAS*; Rocha-Rios / Quijano / Muñoz). No vendor quotes, field-pilot performance, or adoption claims are inferred.

## Governing Physics

For a gas bubble/stream passing over a wetted biofilm in a structured-packing column, the local overall mass-transfer coefficient in gas-concentration units is the exact series sum of gas-film, liquid-film, and biofilm-reaction resistances:

$$\frac{1}{K_G(c_g)} = \frac{1}{k_g} + \frac{H_{\text{eff}}}{k_l} + \frac{H_w}{\eta_{\text{Th}} \, k_{1,\text{bio}} \, L_f}$$

where:
- **Water vs. silicone oil (PDMS) solubility at 25–30 °C:** dimensionless Henry's law constant $H_{cc} = C_g / C_l$ is **31.0** in water vs. **1.8** in PDMS silicone oil ($K_{\text{oil/w}} = 17.2\times$ solubility advantage).
- **Effective emulsion Henry's constant:** for a dispersed 15% v/v PDMS-in-water loop, volume-weighted equilibrium gives $H_{\text{eff}} = (0.85/31.0 + 0.15/1.8)^{-1} = 9.03$. An optimistic direct oil-wetting film upper bound (`TPPB_PDMS_OILFILM`) uses $H_{\text{eff}} = 2.2$.
- **Biofilm kinetics & Thiele modulus:** Michaelis–Menten uptake with planar biofilm effectiveness $\eta_{\text{Th}} = \tanh(\Phi)/\Phi$, $\Phi = L_f \sqrt{k_{1,\text{bio}} / D_{\text{bio}}}$, $D_{\text{bio}} = 1.2 \times 10^{-9}\,\text{m}^2/\text{s}$.
- **Organism anchors:**
  - `5GB1C` (*Methylotuvimicrobium buryatense*, He et al. 2023 *PNAS* whole-cell kinetics): $V_{\max} = 18.9\,\text{mmol gDCW}^{-1}\,\text{h}^{-1}$, $K_m = 8.8\,\mu\text{M}$, dense foam-supported active biofilm ($45\text{–}55\,\text{kg DCW m}^{-3}_{\text{biofilm}}$, $L_f = 200\,\mu\text{m}$, $a_v = 450\text{–}500\,\text{m}^2/\text{m}^3$).
  - `HIGH_AFF_UPLAND` (*Methylocapsa*/USC-$\alpha$ upland consortium): $K_s = 30\,\text{nM}$ ($293\times$ higher affinity) but $150\times$ lower $V_{\max}$ ($3.5 \times 10^{-5}\,\text{mol kg}^{-1}\,\text{s}^{-1}$).

## Modeled Performance (Max EBRT = 600 s, Target Removal = 80%, 2025 USD, Zero-EF Grid, Biogenic GWP Basis)

| Technology | 2 ppm | 100 ppm | 500 ppm | 1,500 ppm | 5,000 ppm |
|---|---:|---:|---:|---:|---:|
| **Passive biocover** (EC / removal) | 0.000 g/m³h (1.2%) | 0.004 (1.1%) | 0.021 (1.1%) | 0.058 (1.0%) | 0.151 (0.8%) |
| *$/tCO₂e₁₀₀* | $513,341 | $10,426 | $2,206 | $821.6 | $313.8 |
| **Aqueous `5GB1C` biofilter** (EC / rem) | 0.004 (46.5%) | 0.183 (46.5%) | 0.908 (46.2%) | 2.683 (45.5%) | 8.530 (43.4%) |
| *$/tCO₂e₁₀₀* | $74,361 | $1,491 | $301.5 | $103.1 | $33.58 |
| **PDMS TPPB 15% `5GB1C`** (EC / rem) | 0.006 (73.9%) | 0.290 (73.8%) | 1.444 (73.4%) | 4.268 (72.3%) | 13.545 (68.9%) |
| *$/tCO₂e₁₀₀* | $69,510 | $1,394 | $281.8 | $96.41 | $31.52 |
| **PDMS oil-film bound** (EC / rem) | 0.007 (80.0%) | 0.351 (80.0%) | 1.733 (80.0%) | 5.032 (80.0%) | 15.500 (78.8%) |
| *$/tCO₂e₁₀₀* | $69,765 | $1,402 | $285.5 | $99.40 | $33.39 |
| **High-affinity upland** (EC / rem) | 0.001 (12.3%) | 0.038 (9.6%) | 0.131 (6.7%) | 0.271 (4.6%) | 0.498 (2.5%) |
| *$/tCO₂e₁₀₀* | $223,151 | $5,734 | $1,650 | $795.8 | $433.7 |

*(Note: `PASSIVE_BIOCOVER` is modeled at `$55/m³`, `0 Pa` unforced diffusive flux, representing a compost bed screening floor — not an open landfill soil cover receiving high-concentration LFG >1–5%.)*

## Key Physical Findings

1. **PDMS oil boosts single-pass elimination capacity `1.59–1.91×` (NOT `17×`).** Although PDMS holds $17.2\times$ more $\text{CH}_4$ than water at equilibrium, overall gas-to-cell resistance includes the aqueous biofilm uptake term ($H_w / k_{\text{bio}}$) and emulsion dilution ($H_{\text{eff}} = 9.03$ for 15% oil). Once oil replacement and mixing power are included, PDMS TPPB reduces $/tCO₂e₁₀₀ by only ~6.5% at 500–1,500 ppm (`$301.5 → $281.8` at 500 ppm; `$103.1 → $96.4` at 1,500 ppm) relative to an aqueous `5GB1C` biofilter.
2. **The `500 ppm` reactor-volume wall.** At `500 ppm`, structured bioreactor volume spans **`63–134 m³` per tonne CH₄/yr** (`TPPB_PDMS_OILFILM` `~70 m³`, `TPPB_PDMS_5GB1C` `~84 m³`, `BIOFILTER_AQ_5GB1C` `~134 m³` at 8,234 h/yr). Reactor CAPEX dominates cost below ~5,000 ppm.
3. **Why `HIGH_AFF_UPLAND` loses on engineered beds despite lower $K_s$.** Lowering $K_s$ avoids substrate starvation at 2–20 ppm, yet the 150× lower $V_{\max}$ collapses elimination capacity ($0.001$–$0.038\,\text{g/m}^3\text{h}$), pushing engineered-bed costs above `$5,734/tCO₂e₁₀₀` at 100 ppm and `$223,151/tCO₂e₁₀₀` at 2 ppm. High-affinity methanotrophs belong in **zero-CAPEX natural/managed soils or passive covers**, not steel/FRP towers.
4. **Where biofilters actually win:** Only on zero-CAPEX soil/compost covers or ultra-dilute streams `<100 ppm` (where both bio and RCO exceed `$1,000/tCO₂e₁₀₀`). On steady, ducted industrial/coal-mine streams `≥800 ppm`, regenerative catalytic/thermal oxidation is **`6.1–10.7×` cheaper** than forced-flow bioreactors (`$28.8` vs `$187.5/t` at 800 ppm; `$3.71` vs `$31.52/t` at 5,000 ppm).
