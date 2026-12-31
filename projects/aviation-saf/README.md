# Sustainable Aviation Fuels & Contrail Physics (`aviation-saf`)

> **Status:** Complete, independently AI-audited ([`AUDIT.md`](AUDIT.md), all `2 CRITICAL`, `4 HIGH`, `4 MEDIUM`, and `6 LOW` findings resolved), and verified (**`48 / 48` checks passed, `0` failures** in [`verify_all.py`](verify_all.py)). Model results and thermodynamic bounds only — not airline contracts, certified contrail metrics, or realized emissions cuts.

## Why This Matters

Global aviation burns **`~320 Mt/yr` Jet-A1** (`1.011 Gt CO₂/yr` combustion, **`1.219 Gt CO₂e/yr` WTW**, **`37.80 Gt CO₂e`** flat 2030–2060 BAU; **`51.67 Gt CO₂e`** at `+2%/yr` growth). In **Lee et al. (2021)** Table 2 (`2018` ERF), **contrail cirrus (`+57.4 mW/m²`, `56.9%` of `+100.9 mW/m²` total)** exceeds cumulative `CO₂` (`+34.3 mW/m²`). Contrail ERF is kept **strictly separate** from cumulative `CO₂` `TCRE` throughout this folder.

## Headline Findings

1. **ISSR contrail rerouting is `34–430×` cheaper (central `~123×`) per proxy tonne `CO₂e₁₀₀` than DAC e-SAF** ([`results/contrail_avoidance.csv`](results/contrail_avoidance.csv)):
   - Anchored to **Lee et al. (2021) Table 5 (`GWP₁₀₀ = 0.63 × 1.011 = 0.637 Gt CO₂e₁₀₀/yr`)** with conservative operational fuel penalties (`+0.25–1.00%`, above Teoh et al. 2020's ideal Japan `+0.014%`), rerouting `1.7–4.0%` of flights cuts contrail cirrus ERF **`45–60%` (`−25.8` to `−34.4 mW/m²`)** at **`$1.13–$14.29/proxy t CO₂e₁₀₀`** (central **`$3.95/t`** vs. **`$485.4/t`** for `ESAF_FT_DAC_CO2_2035`!).
2. **Waste-lipid `HEFA` caps at `11.9%` (`38 Mt/yr`, `6.4%` cumulative = `2.41 Gt CO₂e`)** ([`results/saf_pathways.csv`](results/saf_pathways.csv)). Scaling to 100% requires **`ESAF_FT_DAC_CO2_2035`**: **`$2,607.1/t` (`3.07×` `$850/t` Jet-A1, `$485.4/t CO₂e`; `$2,907.1/t` / `$568.3/t` at upper-range `$850/t` FT)**, needing **`25.09 MWh_e` (H₂+FT) + `1.85 MWh_e` (DAC) + `5.54 MWh_th` (DAC) per t jet** (`~8,620 TWh_e/yr` + `1,770 TWh_th/yr` globally before waste-heat integration!). Avoids **`23.75 Gt CO₂e`** (`62.8%`) of flat BAU `2030–2060`.
3. **Realistic Breguet range wall (`15%` reserve fuel, drag & cryo-tank GI)** ([`results/aircraft_range_wall.csv`](results/aircraft_range_wall.csv)):
   - Even future **`500 Wh/kg` solid-state battery aircraft** reach only **`819 km` (`442 nm`)**.
   - **Cryo `LH₂` narrowbody (`GI = 0.35`, `7%` usable `H₂`, `L/D = 15.0`)** reaches **`4,279 km` (`2,310 nm`, `transatl = False`)** — short of `5,500 km` transatlantic routes.
   - **Jet-A1 reference:** `A320-class` **`5,789 km`** (`3,126 nm`), `B777-class` **`12,911 km`** (`6,971 nm`).

## Directory & Reproduction

| File | Role |
|---|---|
| [`aviation_saf.py`](aviation_saf.py) | Jet-A1/e-SAF stoichiometry, Lee et al. Table 2 & 5 ERF/GWP₁₀₀, DAC energy split, Breguet range wall, 2030–2060 ledger |
| [`verify_all.py`](verify_all.py) | Automated verification suite (**`48 / 48` passed, `0` failures**) |
| [`AUDIT.md`](AUDIT.md) | Independent adversarial audit log (`2 CRIT, 4 HIGH, 4 MED, 6 LOW` all fixed) |
| [`LAB_ROADMAP.md`](LAB_ROADMAP.md) | 3 falsifiable field gates (ISSR satellite trial, zero-aromatic `nvPM`, FT yield) |

```bash
python3 projects/aviation-saf/aviation_saf.py && python3 projects/aviation-saf/verify_all.py
```
