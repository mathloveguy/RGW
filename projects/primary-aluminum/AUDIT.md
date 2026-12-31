# Independent Audit Log — `projects/primary-aluminum/`

**Auditor:** Independent read-only `research` subagent (`Aluminum Electrochemistry & Smelter Auditor`, `f0943b3e-818a-48c7-92dd-76c9691dc615`, 2026-12-30).  
**Initial Findings:** `2 CRITICAL, 4 HIGH, 6 MEDIUM, 5 LOW`.  
**Resolution Status:** **All `2 CRITICAL`, `4 HIGH`, `6 MEDIUM`, and `5 LOW` findings addressed and verified** (`verify_all.py`: **`148 / 148` passed, `0` failures**).

| ID | Severity | Finding | Action Taken | Status |
|---|---|---|---|---|
| **C1** | CRITICAL | `ACTIVE_ENPOT` scaled 100% of pot heat loss `[0.45, 1.45]`, impossible for sidewall-only heat exchangers (~40% of pot loss). | Split `UA_total = 0.60·UA_nom + alpha(t)·0.40·UA_nom` with `alpha ∈ [0.25, 2.50]` (`UA_total ∈ [0.70, 1.60]·UA_nom`); confirmed `I=0.85` stabilizes while `I=0.75` breaches in `2.35–3.80 h`; added `SIDEWALL_ONLY_85_115` LP sensitivity (`33` LPs). | **Fixed** |
| **C2** | CRITICAL | `GLOBAL_BAYER_CO2 = 1.05` understated Bayer (~`2.21 t/t Al`) and `GLOBAL_AVG_GRID_EF = 0.50` understated global smelter mix (~`0.58 t/MWh`). | Updated to `1.92 × 1.15 = 2.208 t CO₂e/t Al` and `0.58 t CO₂/MWh` → `HH_GLOBAL_AVG = 12.46 t CO₂e/t Al` (`0.907 Gt/yr`, `28.11 Gt` 2030–2060 core smelting+Bayer, explicitly reconciled to IAI `14.4 t/t` full cradle-to-gate). | **Fixed** |
| **H3** | HIGH | Zero-cost e-Bayer & optimistic inert-anode cost artificially depressed abatement cost (`$3.7/t CO₂e`). | Added explicit `E_BAYER_PREM_USD_T_AL = $57.6/t Al` (`$30/t Al₂O₃ × 1.92`) to `INERT_TIB2_WETTED` (`$2,428.7/t`, **`$7.7/t CO₂e`** vs avg) and `2035_OPT` (`$2,266.8/t`). Labeled `$185/$145` anode costs as target assumptions. | **Fixed** |
| **H4** | HIGH | Lumping Tafel overpotentials into linear ohmic `R_cell` distorted `Q_gen(I)`. | Split `V(I) = E_rev + eta_fixed + I·R_ohmic` in `potline_thermal_ode.py` (`Q_gen_frac` at `I=0.75` inert shifted `0.481 → 0.551`). | **Fixed** |
| **H5** | HIGH | Omitted cryolite side-ledge latent heat; mislabeled superheat loss as `"total freeze-out"`. | Renamed column to `hours_to_superheat_loss` and explicitly documented omitted ledge latent-heat cushion (`~1.5 GJ/m³`). | **Fixed** |
| **H6** | HIGH | LP `0.75/1.15` (`0.652`) vs ODE power ratio (`0.685/1.209`) with fixed SEC. | Documented constant-SEC simplification and added realistic `SIDEWALL_ONLY_85_115` LP (`+$197/t` Pilbara) alongside `MOD_ENPOT_75_115` and `HYP_50_125`. | **Fixed** |
| **M7–M12** | MEDIUM | Zero-lag oracle controller, `24–60%` vs `24–68%` curtailment range, missing EnPot/WC note, `0.258 → 2.58 S/cm` typo, `verify_all.py` blind spots, `14.0→14.18` & `13.873→13.869` drift. | Added `tau_act = 10 min` proportional feedback controller (`T_end = 958.0–964.1 °C`), fixed `24–68%` (curt + BESS loss), fixed `2.58 S/cm` comment, fixed `13.869` default, synced docs, expanded `verify_all.py` to `148 / 148`. | **Fixed** |
| **L13–L17** | LOW | Hardcoded `1.19/2.22 V`, unused `co2_coal`, matched-site NH₃ comparison wording. | Derived `e_rev_960C_V` dynamically from `rxn_thermo_bath()`, removed unused `co2_coal`, updated matched-site ratios (`2.0–4.8×`). | **Fixed** |
