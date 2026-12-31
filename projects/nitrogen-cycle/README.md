# Planetary Nitrogen Cycle Recovery (`nitrogen-cycle`)

> **Status:** Complete, independently AI-audited ([`AUDIT.md`](AUDIT.md), all `4 HIGH`, `7 MEDIUM`, and `7 LOW` findings resolved), and verified (**`335 / 335` checks passed, `0` failures**). All figures are **model results and thermodynamic bounds**, not measured field emissions cuts or commercial vendor quotes.

## Why This Matters

Reactive nitrogen couples climate forcing, ocean eutrophication, `PM₂.₅` air quality, and food security. Global cropland uses **`110 Tg N/yr` of synthetic fertilizer** (`220 Tg N/yr` total N input for `103 Tg N/yr` harvested N, `NUE = 46.82%`), driving **`1.288 Gt CO₂e₁₀₀/yr`** in upstream Haber–Bosch `CO₂` plus IPCC 2019 direct and indirect cropland `N₂O`, while pushing the Richardson et al. (2023) industrial + intentional BNF planetary boundary to **`2.74×` (`170 / 62 Tg N/yr`)**.

## Headline Findings

1. **Green Haber–Bosch alone misses 72% of cropland GHG and 100% of soil/ocean pollution** ([`SOIL_NUE_RECOVERY.md`](SOIL_NUE_RECOVERY.md)): Decarbonizing all `110 Tg N/yr` at the modeled 2035 West Texas LP gap (`+$286.92/t NH₃`) costs **`$38.37B/yr` (`$107.8/t CO₂e`)**, cuts only **`27.6%`** (`0.356 Gt/yr`), and leaves `NH₃` (`18.62 Tg`), `NO₃⁻` (`37.79 Tg`), and the `2.74×` boundary untouched.
2. **Paired soil recovery cuts cropland GHG `65.5%` at `+$6.0/t CO₂e` (`−$1.7` to `+$10.5/t` across green-HB premiums)** ([`SOIL_NUE_RECOVERY.md`](SOIL_NUE_RECOVERY.md)): Avoiding the single-inhibitor `NH₃` swap trap (`+16.5% NH₃` under `NI_ONLY`) with dual inhibitors (`DMPP/DCD + NBPT`), 4R precision (`110 → 61.5 Tg` synth N), `10 Tg` BNF shift, and green `NH₃` cuts GHG **`65.5%` (`75.4%` nonlinear sensitivity; `17.28 Gt CO₂e` cumulative 2030–2060)**, `NH₃` **`48.4%`**, and `NO₃⁻` **`46.8%`** at constant `103.0 Tg N/yr` harvest. Even the full stack leaves the planetary boundary at `2.12×` (`131.5 / 62 Tg N/yr`).
3. **Flexible HB + liquid `NH₃` tanks capture `84.4–91.7%` of cavern-enabled savings** ([`NH3_DISPATCH.md`](NH3_DISPATCH.md)): On 2023 ERA5 weather (`34` optimal HiGHS LPs), `2035 FLEX_HB_TANK` hits **`$580.9/t` (West Texas)**, **`$590.6/t` (Pilbara)**, and **`$596.7/t` (Bahia)** (`$54.9–$58.8/t CO₂` coal parity, `$151.0–$159.3/t CO₂` SMR parity) — within `$10.0–$35.3/t` of `RIGID_HB_CAVERN` where salt caverns are unavailable. Matched `dt_h = 12` 5-yr `2021–2025` drought checks grow `NH₃` tanks (`24.4 → 30.7 d` Pilbara, `+$7.3/t`; `21.4 → 47.5 d` Sweden SE1, `−$23.2/t` on higher 5-yr wind CF) while keeping `H₂` steel tanks small (`13.3–36.8 h`).
4. **Li-mediated NRR cannot beat Green HB on bulk fertilizer** ([`NH3_PHYSICS.md`](NH3_PHYSICS.md)): With an OER anode, `Li-NRR` hits an unbreakable **`4.28 V` (`20.20 MWh/t NH₃`, `25.6%` max LHV efficiency)** thermodynamic floor — `2.16×` worse than `GREEN_HB_2035` (`9.35 MWh/t`, `55.3%` eff). Only **`3 / 28`** non-Li direct NRR grid points (`V_cell ≤ 1.80 V`, `FE ≥ 95%`, `8.95 MWh/t`) beat `GREEN_HB_2035`.

## Directory & Reproduction

| File | Role |
|---|---|
| [`fetch_weather.py`](fetch_weather.py) | Fetches & SHA-256 manifests Open-Meteo ERA5 hourly PV/wind (`data/weather_manifest.csv`, `9/9` verified) |
| [`nh3_synthesis.py`](nh3_synthesis.py) | Gillespie–Beattie equilibrium (Smith–Van Ness `T⁻²` `Cp`), pathway TEA, direct-NRR frontier |
| [`nh3_dispatch_lp.py`](nh3_dispatch_lp.py) | 34 HiGHS capacity-expansion LPs (7 sites × 2026/2035, ablations, matched `12h` 5-yr drought checks) |
| [`soil_nue_model.py`](soil_nue_model.py) | IPCC 2019 exact-closure cropland N cycle, LP-linked green-HB premium, 2030–2060 ledger |
| [`verify_all.py`](verify_all.py) | Automated verification suite (**`335 / 335` passed, `0` failures**) |
| [`AUDIT.md`](AUDIT.md) | Independent adversarial audit log & resolution record |
| [`NH3_PHYSICS.md`](NH3_PHYSICS.md) | Thermochemistry, `Li-NRR` floor, plasma & direct-NRR frontier |
| [`NH3_DISPATCH.md`](NH3_DISPATCH.md) | Regional ERA5 LP dispatch, flexibility vs. cavern ablation, matched 5-year droughts |
| [`SOIL_NUE_RECOVERY.md`](SOIL_NUE_RECOVERY.md) | Cropland N budget, swap trap, coupled stack, premium sensitivity, 2030–2060 ledger |
| [`LAB_ROADMAP.md`](LAB_ROADMAP.md) | Three falsifiable field/loop/catalyst screening gates |

```bash
python3 projects/nitrogen-cycle/verify_all.py
```
