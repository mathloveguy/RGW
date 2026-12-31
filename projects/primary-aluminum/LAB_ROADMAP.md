# Falsifiable Lab & Pilot Roadmap: Zero-Carbon Primary Aluminum

Three decisive experimental gates determine whether primary aluminum reaches near-zero emissions without massive stranded-battery costs.

## Gate 1 — Wetted `TiB₂` Cathode + Inert `O₂` Anode Long-Life Demonstration (`≥10,000 h`)
- **Hypothesis tested (`al_chem.py` / `al_voltage_budget.csv`):** An inert anode on a conventional `4.5 cm` ACD carbon cathode pays a **`+1.03 V` reversible-potential penalty** (`1.186 → 2.215 V` at `960 °C`), pushing AC energy to **`16.66 MWh/t Al`** (`+3.28 MWh/t` vs. modern Hall–Héroult). Pairing it with a wetted `TiB₂` cathode (`ACD = 1.6–2.0 cm`) recovers **`0.82–0.96 V` bath ohmic drop** (`−0.80` to `−0.94 V` net cell voltage), bringing AC energy down to **`12.80–13.87 MWh/t Al`**.
- **Experiment:** Full-scale pilot cell (`≥100 kA`) running continuously for `10,000 h` at `j ≥ 0.85 A/cm²`, `ACD ≤ 2.0 cm`, measuring anode corrosion rate (`mm/yr`), metal purity (`Fe/Ni/Cu/Sn` ppm), `V_cell`, `CE`, and `O₂` off-gas purity.
- **Pass / pivot threshold:** Pass if `V_cell ≤ 4.20 V`, `CE ≥ 95%`, inert-anode wear `≤ 10 mm/yr` (amortized cost target `≤ $185/t Al`), and metal purity `≥ 99.7%` (LME P1020 grade).

## Gate 2 — Active Sidewall Thermal Damper (`EnPot`-Class, `40%` Sidewall Fraction) on Inert-Anode Cells
- **Hypothesis tested (`potline_thermal_ode.py`):** Inert-anode cells operating at `4.15 V` generate **`38%` less internal Joule waste heat** than `4.00 V` carbon-anode cells (`540.1 kW` vs. `869.6 kW` at `400 kA`). Because **sidewalls carry only ~40% of total pot heat loss** (`60%` passive top+bottom), active sidewalls (`α ∈ [0.25, 2.50]`, `10 min` lag) stabilize **`I ∈ [0.85, 1.25]` indefinitely**, whereas **`I = 0.75`** breaches `948 °C` superheat in `3.80 h` (inert) unless paired with adjustable ACD or top-crust insulation.
- **Experiment:** Retrofit 10–20 cells with variable-resistance heat-exchanger shells executing 200 diurnal wind/solar `I = 0.85 ↔ 1.15` ramps (and extended `0.75` tests with ACD trim) while tracking bath temperature, frozen ledge thickness, and `Al₂O₃` crust stability.
- **Kill / pivot threshold:** Fails if bath drifts outside `[948, 975] °C`, sidewall ledge collapses below `4 cm`, or anode-effect frequency increases (`>0.1` AE/cell-day).

## Gate 3 — Electric Bayer Calcination & Digestion (`2.21 → 0.08–0.15 t CO₂/t Al`)
- **Hypothesis tested (`al_global_ledger.csv`):** Even a perfect inert-anode smelter still carries **`2.21 t CO₂e/t Al`** (`1.92 t Al₂O₃/t Al × 1.15 t CO₂e/t Al₂O₃`, **`~161 Mt CO₂e/yr` globally!**) from fossil-fired Bayer digestion and alumina calcination.
- **Experiment:** Industrial electric/MVR steam digestion + electric fluid-bed calciner trial (`100–500 tpd Al₂O₃`) verifying heat-integration COP, calcination LOI/SSA specs for smelter feed, and delivered steam cost `≤ $8/GJ` (`~1.0–1.3 MWh/t Al₂O₃`).
- **Pass threshold:** Pass if `≥ 85%` of Bayer thermal `CO₂` is removed while keeping alumina cost premium `≤ $30/t Al₂O₃` (**`≤ $57.6/t Al`**, explicitly charged in `al_pathways.csv`!).
