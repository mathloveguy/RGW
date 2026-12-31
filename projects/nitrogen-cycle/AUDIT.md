# Independent Audit Log — `projects/nitrogen-cycle/`

**Auditor:** Independent read-only `research` subagent (`Nitrogen Chemistry & Biogeochem Auditor`, `520a5996-2dcc-4f8e-b4df-7174048e9ef6`, 2026-12-30).  
**Initial Findings:** `0 CRITICAL, 4 HIGH, 7 MEDIUM, 7 LOW`.  
**Resolution Status:** **All `4 HIGH`, `7 MEDIUM`, and `7 LOW` findings addressed and verified** (`verify_all.py`: **`335 / 335` passed, `0` failures**, including `9/9` SHA-256 weather JSON checks and direct disk checks across all 7 CSVs).

## Resolution Summary

| ID | Severity | Finding | Action Taken | Status |
|---|---|---|---|---|
| **H1** | HIGH | Headline `"beat salt caverns by 2.8–6.8×"` inverted head-to-head comparison (`RIGID_CAVERN` is `$10.0–$35.3/t` cheaper than `FLEX_TANK`). | Reframed `README.md`, `NH3_DISPATCH.md`, `LAB_ROADMAP.md`: flexible HB + liquid `NH₃` tank captures **`84.4–91.7%`** of `NO_NH3_TANK → FLEX_HB_CAVERN` savings and lands within `$10.0–$35.3/t` of `RIGID_HB_CAVERN`. | **Fixed** |
| **H2** | HIGH | Hardcoded `+$200/t NH₃` green-HB premium in `soil_nue_model.py` was 30–62% below modeled LP gaps and flipped `FULL_COUPLED_STACK` cost sign. | Added `load_lp_green_hb_premium()` reading `2035 West Texas FLEX_HB_TANK − SMR_HB = +$286.92/t NH₃` dynamically (`+$6.0/t CO₂e`, `+$5.03B/yr`); added `FULL_COUPLED_OPT_200` (`−$1.7/t`) and `FULL_COUPLED_FIRM_338` (`+$10.5/t`) sensitivities. | **Fixed** |
| **H3** | HIGH | 5-yr drought comparison confounded by `dt_h = 6 → 12` smoothing and inverted `"Lower"` vs. higher wind CF wording. | Added 2 matched `dt_h = 12` `1yr_2023` reference rows (`FLEX_HB_TANK_12H`, 34 LPs total); Pilbara `5yr − 1yr = +$7.3/t` (`24.4 → 30.7 d`), Sweden SE1 `−$23.2/t` (`21.4 → 47.5 d`, wind CF `0.3320 → 0.3617` **higher**). | **Fixed** |
| **H4** | HIGH | Atmospheric deposition double-counted in direct `N₂O` (`EF1`) & frozen; inhibitor multipliers applied to untreated manure; `+40%` `n2_and_soil` jump. | Removed `dep` from direct `N₂O` (IPCC 2019 Ch. 11 Eq. 11.1); applied inhibitor/4R multipliers strictly to synthetic N; coupled `50%` of deposition dynamically to cropland `NH₃` vol; renamed residual `n2_and_soil_pool_tg` and documented buildup caveat. | **Fixed** |
| **M1** | MEDIUM | `Cp(NH₃)` typo (`−1.55e-6 T²` instead of `−1.55e5 T⁻²`). | Fixed `_cp_params()` (`c = 0.0`, `d = -2.05e5`); regenerated `nh3_thermo.csv` (`450 °C, 200 bar`: `43.8%`, `y_NH₃ = 28.1%`). | **Fixed** |
| **M2** | MEDIUM | `NH₃` tank annualized cost `$89.9` documented vs. `$85.87` coded. | Updated docstring and `NH3_DISPATCH.md` to exact `$85.9/(t_cap·yr)`. | **Fixed** |
| **M3** | MEDIUM | `LAB_ROADMAP.md` Gate 3 (`FE ≥ 90%, V_cell ≤ 1.80 V`) gave `9.44 MWh/t`, failing to beat `GREEN_HB_2035` (`9.35 MWh/t`). | Tightened Gate 3 to `FE ≥ 95%, V_cell ≤ 1.80 V` (`8.95 MWh/t`; exact tie `FE ≥ 90.9%`). | **Fixed** |
| **M4** | MEDIUM | Undocumented `0.5×` factor on `CO2_PER_T_SYNTH_N_UREA_PWR`. | Split explicitly into `0.30 t CO₂/t N` decarbonizable power (zeroed under green HB) + `0.15 t CO₂/t N` residual logistics/packaging. | **Fixed** |
| **M5** | MEDIUM | `verify_all.py` tautologies & missing SHA-256 / CSV / `BE` / cross-script checks. | Rewrote `verify_all.py` (`134 → 335` checks): SHA-256 `9/9`, all 7 CSVs directly from disk, `n2_and_soil_pool_tg ≥ 0`, `BE_SMR`/`BE_COAL`, `curt`/`LCOE`, cross-script green-HB gap. | **Fixed** |
| **M6** | MEDIUM | `NO_NH3_TANK` conflates storage + loop flexibility. | Stated explicitly in `NH3_DISPATCH.md` prose and table header. | **Fixed** |
| **M7** | MEDIUM | Omitted BOP loads & `20 yr` vs `25 yr` `CRF_EL` mismatch. | Documented explicitly in `NH3_DISPATCH.md` (and `n2o_dir`-only Shcherbak scope in `SOIL_NUE_RECOVERY.md`). | **Fixed** |
| **L1–L7** | LOW | Stale `SMR`/`COAL` comments, minor rounding (`4,721.20 kAh/t`, `1.1720 V`, `1.3225 V`, `8.95 MWh/t`), `recycle_ratio` comment, unused `Intervention` fields, `6*N`/`kg H2` comments, unused `brentq` import, `FULL_COUPLED_STACK` PB ratio note. | All cleaned in code and docs; exact banker's rounding matched to CSVs. | **Fixed** |
