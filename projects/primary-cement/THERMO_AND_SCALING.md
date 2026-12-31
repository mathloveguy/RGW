# Thermochemistry, Co-Product Mass Balance, and Global Scaling Limits of Zero-Carbon Primary Cement

> **Epistemic label:** First-principles NIST/Robie-Hemingway stoichiometry, Faraday charge closure, USGS/GCP-CEM 2025 production anchors, and modeled greenfield TEA (`cement_chem.py`, `cement_frontier.py`). All base-case costs carry **$0/t CO₂ and zero byproduct credits**. Co-product revenues appear only in clearly labeled sensitivities. No commercial vendor quotes, plant trials, or realized emissions reductions are inferred.

## 1. 2025 Global Baseline & Exact Thermodynamic Benchmarks

Per **USGS / Global Carbon Project (GCP-CEM, 2024–2025)**:
- Global cement production: **`3.9 Gt/yr` (2024) / `3.8 Gt/yr` (2025)** (down from prior >4.1 Gt peaks due to China's contraction).
- Direct Scope 1 CO₂: **`~2.4 Gt CO₂/yr`** (`~1.5 Gt/yr` carbonate calcination process CO₂ + `~0.9 Gt/yr` kiln fuel CO₂; grinding electricity adds ~0.1–0.2 Gt indirectly).

Exact 298.15 K molar benchmarks harmonized to **USGS Bulletin 2131 (Robie & Hemingway, 1995)** for minerals and CODATA/NIST for gases/water ([`results/cement_thermochemistry.csv`](results/cement_thermochemistry.csv)):

| Reaction | $\Delta H^\circ_{298}$ (kJ/mol) | $\Delta G^\circ_{298}$ (kJ/mol) | Key stoichiometric ratio |
|---|---:|---:|---|
| $\text{CaCO}_3 \to \text{CaO} + \text{CO}_2$ | +178.79 | +131.04 | `0.7848 t CO₂ / t CaO` (`510.1 kg / t clinker`) |
| $\text{H}_2\text{O}_{(l)} \to \text{H}_2 + \tfrac{1}{2}\text{O}_2$ ($2e^-$) | +285.83 | +237.13 | $E_{\text{rev}} = 1.2288\,\text{V}$, $E_{\text{tn}} = 1.4812\,\text{V}$ |
| $\text{CaSiO}_3 + \text{H}_2\text{O} \to \text{Ca(OH)}_2 + \text{SiO}_2$ | +23.93 | +32.03 | `1.5678 t wollastonite / t Ca(OH)₂` |
| $\text{CaAl}_2\text{Si}_2\text{O}_8 + \text{H}_2\text{O} \to \text{Ca(OH)}_2 + \text{Al}_2\text{O}_3 + 2\,\text{SiO}_2$ | +36.63 | +51.63 | **`1.8182 t Al₂O₃ / t CaO`** (`1.027 t net exported / t cement`) |
| $\text{Mg}_2\text{SiO}_4 + 2\,\text{CO}_2 \to 2\,\text{MgCO}_3 + \text{SiO}_2$ | −177.28 | −72.98 | `0.5220 t CO₂ / t MgCO₃` (exothermic curing) |

## 2. Pathway Comparison (`$50/MWh` Zero-EF Power, `$3.5/GJ` Coal, 9% WACC, 25 yr, Zero Credits)

From [`results/cement_pathways.csv`](results/cement_pathways.csv):

| Pathway | Clinker | Elec (kWh/t) | Fuel (MJ/t) | Net CO₂ (kg/t) | Cost ($/t) | Effective global cap | $\text{Al}_2\text{O}_3$ flood @ 3.8 Gt |
|---|---:|---:|---:|---:|---:|---:|---:|
| `OPC_REF_91` | 0.91 | 105 | 3,003 | **746.5** | **$71.19** | 100.0% | 0.0× |
| `OPC_GLOBAL_AVG_74` | 0.74 | 102 | 2,442 | **607.0** | **$69.04** | 100.0% | 0.0× |
| `E_KILN_OPC` | 0.91 | 1,032 | 0 | **464.2** | $119.18 | 100.0% | 0.0× |
| `LC3_50_E_CALC` | 0.50 | 326 | 1,650 | **410.2** | **$71.96** | 100.0% | 0.0× |
| `E_SILICATE_WOLL` | 0.00 | 1,422 | 0 | **0.0** | $212.14 | **0.0%** (`1.1 Mt/yr`) | 0.0× |
| `E_SILICATE_BASALT_SLAG` | 0.00 | 1,732 | 0 | **0.0** | $224.85 | **4.3%** (`163.6 Mt/yr` BF slag @ 2.2 t/t; 6.5% @ 1.45) | 3.14× |
| `ANORTHITE_REFINERY` | 0.91 | 1,150 | 0 | **0.0** | $206.84 | **3.7%** (`141.1 Mt/yr`, net of clinker $\text{Al}_2\text{O}_3$) | **26.93×** |
| `MG_SILICATE_CARBONATE` | 0.00 | 1,876 | 0 | **−245.7** | $221.97 | **31.6%** (`1,200 Mt/yr` precast) | 0.0× |

### Decisive Structural Conclusions
1. **Kiln electrification alone is a dead end without chemistry change.** `E_KILN_OPC` costs `$119.18/t` (`+67%` vs. `OPC_REF_91`) yet still emits **`464.2 kg CO₂/t` (`62%` of OPC)** strictly from $\text{CaCO}_3$ calcination.
2. **`LC³-50` is at immediate parity at `$0/t CO₂`, but stops halfway.** At `$50/MWh`, `LC3_50_E_CALC` lands at `$71.96/t` (within `$0.77/t` of `OPC_REF_91`; and `$67.07/t` vs. `$69.62/t` at `$35/MWh`!), cutting CO₂ **45% vs. pure OPC (`32%` vs. global avg 0.74)**. Electrifying its remaining 50% clinker kiln would drop emissions to `255.1 kg/t`, leaving 34% residual process CO₂.
3. **Niche non-carbonate feedstocks cannot decarbonize global cement.**
   - **Wollastonite (`CaSiO₃`)** commercial production is only **`1.2 Mt/yr`** (USGS reserves ~`100 Mt`, ~`0.025 yr` of global cement demand!), capping Sublime-class wollastonite routes at **`1.05 Mt/yr` (`0.03%`)** today. Note also that `0.55 t CaO-eq` yields `0.727 t Ca(OH)₂ + 0.589 t SiO₂ + 0.050 t gypsum = 1.366 t` solid (`~0.366 t/t` excess $\text{SiO}_2$ exported SCM, consuming `0.353 t/t` $\text{H}_2\text{O}$).
   - **Anorthite (`CaAl₂Si₂O₈`)** yields **`1.075 t Al₂O₃ / t cement` gross** (**`1.027 t/t` net exported** after reserving `0.048 t/t` internal OPC clinker $\text{Al}_2\text{O}_3$; clinker also uses `0.19 t/t` $\text{SiO}_2$ plus minor $\text{Fe}_2\text{O}_3$, limestone, and gypsum inputs). Scaling to `3.8 Gt/yr` cement would dump **`~3,900 Mt/yr` net exported alumina** onto a **`145 Mt/yr` global market (`26.93×` oversupply!)**, capping standalone alumina-matched output at **`141.1 Mt/yr` (`3.7%`)**.
   - **BF slag** caps at **`163.6 Mt/yr` (`4.3%`)** at `2.2 t/t` feedstock (**`248 Mt/yr`, `6.5%`** if pure 38%-CaO slag at `1.45 t/t`) and declines as blast-furnace steel retires.
   - **Only abundant mafic rock (basalt/gabbro/anorthosite), ultramafic silicates (olivine/serpentinite for precast), or recycled concrete fines** can address the remaining >85% of planetary cement without CCS. *(All electrochemical cases assume theoretical ideal `FE_Ca = 1.00`; at Gate 1's `0.75` pass floor, electricity rises `+33.3%`, adding `~$15–$25/t` at `$35–$50/MWh`.)*

## 3. Co-Product Credit Sensitivity (Clearly Separated from Zero-Credit Base!)

At **`$35/MWh`** zero-EF electricity compared against **matched `$35/MWh` `OPC_REF_91` (`$69.62/t`)** ([`results/cement_coproduct_sensitivity.csv`](results/cement_coproduct_sensitivity.csv)):

| Pathway | Zero-credit ($/t) | +`$2/kg H₂` ($/t) | +All niche credits ($/t) | Global-capped credits ($/t) | Abate $/tCO₂ (zero-credit) | Abate $/tCO₂ (+H₂) |
|---|---:|---:|---:|---:|---:|---:|
| `OPC_REF_91` | $69.62 | $69.62 | $69.62 | $69.62 | — | — |
| `LC3_50_E_CALC` | **$67.07** | $67.07 | $67.07 | $67.07 | **−$7.6** | **−$7.6** |
| `E_SILICATE_WOLL` | $190.81 | $151.27 | $144.99 | $144.99 | $162.3 | $109.4 |
| `E_SILICATE_BASALT_SLAG` | $198.87 | $159.32 | $111.05 | $139.69 | $173.1 | $120.2 |
| `ANORTHITE_REFINERY` | $189.59 | $189.59 | **−$170.03** *(≤3.7%!)* | $176.23 | $160.7 | $160.7 |
| `MG_SILICATE_CARBONATE` | $193.82 | $148.81 | $141.66 | $141.66 | $125.2 | $79.8 |

*(Note: `ANORTHITE_REFINERY`'s `−$170.03/t` applies strictly inside the `3.7%` alumina-matched slice where `$350/t` smelter-grade $\text{Al}_2\text{O}_3$ absorbs all net exported output; across the full 3.8 Gt market, capped credits leave it at `$176.23/t`.)*

## 4. Inverse-Design Breakeven Frontier (`E_SILICATE_BASALT_SLAG` vs. Matched-Electricity OPC, `$0/t CO₂`)

Across a 60-point sweep ([`results/cement_frontier.csv`](results/cement_frontier.csv)) covering electricity `$15–$75/MWh`, CAPEX `$250–$690/(t/yr)`, cell voltage `1.90–2.80 V` (`+260 kWh/t` aux power), and smooth OPEX (`$53–$68/t`), compared against **matched-electricity `OPC_REF_91` (`$67.52/t` @ `$15/MWh` to `$73.82/t` @ `$75/MWh`)**:
- **Zero-credit parity combos:** **`0 / 60`**. Even at `$15/MWh`, `$250/(t/yr)` CAPEX, and `1.90 V` (`1,259 kWh/t`), minimum zero-credit cost is `$97.3/t`.
- **With `$2/kg H₂` co-product credit:** **`3 / 60`** reach `$0/t CO₂` parity (all at `$15/MWh` and `$250/(t/yr)` CAPEX across `1.90 V`, `2.30 V`, and `2.80 V` -> `$64.89/t` net at `2.80 V` vs. `$67.52/t` matched OPC!). At `$25/MWh` and `1.90 V`, net cost is `$68.88+` vs. `$68.57/t` matched OPC (narrowly misses parity).

## 5. Global 2030–2060 Cement CO₂ Ledger (Constant 3.8 Gt/yr, 31 Years Inclusive, No CCS)

From [`results/cement_global_ledger.csv`](results/cement_global_ledger.csv):

| Scenario | 2030 (Gt/yr) | 2050 (Gt/yr) | 2060 (Gt/yr) | Cum. 2030–2060 (Gt) | Avoided vs. BAU (Gt) | Avoided (%) | TCRE (°C) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `BAU_AVG_074` | 2.307 | 2.307 | 2.307 | 71.50 | 0.00 | 0.0% | 0.0000 |
| `NICHE_ONLY_WOLL_ANORTH_SLAG` | 2.307 | 2.075 | 2.075 | 66.76 | **4.74** | 6.6% | 0.0021 |
| `LC3_ONLY_COAL_KILN` | 2.307 | 1.708 | 1.708 | 59.23 | **12.28** | 17.2% | 0.0055 |
| `LC3_PLUS_EKILN` | 2.307 | 1.237 | 1.237 | 49.57 | **21.94** | 30.7% | 0.0099 |
| `FULL_NON_CCS_STACK` | 2.307 | 0.431 | **−0.038** | 29.30 | **42.21** | **59.0%** | **0.0190** |

Unlocking abundant mafic/basalt electrochemical cement + precast Mg-carbonate multiplies 2030–2060 non-CCS abatement **`8.9×`** over niche feedstocks alone (`4.74 → 42.21 Gt CO₂`).
