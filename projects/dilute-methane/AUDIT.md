# Independent Read-Only Adversarial Audit Log: `projects/dilute-methane/`

- **Auditor:** `Methane Physics & TEA Auditor` (independent read-only `research` subagent, `a991a5b2-2a3a-4346-bfe1-ff082546ee5c`)
- **Audit result before fixes:** `0 CRITICAL`, `3 HIGH`, `6 MEDIUM`, `12 LOW`. All core physical conclusions survived adversarial testing.
- **Verification after fixes:** `python3 verify_all.py` → **`82 / 82` checks passed, `0` failures**. All `20/20` rows in `results/rco_autothermal.csv` and `7/7` rows in `results/rco_sensitivity.csv` converged (`converged=True`, `energy_closure_err` between `1.48e-14` and `1.63e-12`).

## Disposition of Findings

| Severity | Finding | Resolution |
|---|---|---|
| **HIGH 1** | Stale separation/fan table in `PRECONC_AND_PHOTONIC.md` vs. `thermo_fan_bounds.csv` | **Fixed** — regenerated entire table directly from CSV |
| **HIGH 2** | `rco_pde.py` accepted `converged=False` rows at `max_cycles=100` (`RCO_200CPSI_PD` drifted to `qrat=0.9938`) | **Fixed** — raised `max_cycles=400`, required `converged=True` in `is_autothermal`, parallelized across 6 cores; all 20/20 autothermal rows now converge (`converged=True`) |
| **HIGH 3** | `bioreactor_tppb.py` mis-anchored `5GB1C` kinetics (`Vmax=2.0`, `Ks=0.6 μM`) vs. He et al. (2023) *PNAS* (`Vmax=18.9`, `Km=8.8 μM`) | **Fixed** — re-anchored directly to `Vmax=18.9 mmol/gDCW/h` (`5.25e-3 mol/kg/s`) and `Km=8.8 μM` (`8.8e-3 mol/m³`) and updated `BIOREACTORS.md`, `CONCENTRATION_LADDER.md`, `README.md` |
| **MEDIUM 4** | Dead regression guard in `verify_all.py` (`"CL_RADICAL_LED_BOUND"` vs actual `"CL_RADICAL_CHAIN1_AQY50"`) | **Fixed** — changed check to `r["best_tech"].startswith("CL_RADICAL")` |
| **MEDIUM 5** | Hardcoded `0.96` destruction efficiency in `global_ch4_ladder.py` overstated `TPPB` bins (`0.80`) by +20% | **Fixed** — dynamically pulls actual `eta_net`/`removal` of each winning technology from CSV |
| **MEDIUM 6** | Explicit `h_ext` cooling mask in `rco_pde.py` allowed peak overshoot above `t_core_max_k` | **Fixed** — added 2-step Picard implicit check with `25,000` gain |
| **MEDIUM 7** | Fixed `cp_const_chk` evaluated at cool midpoint biases hot-core `ΔT_ad` slightly high (~6–13%) | **Disclosed** — kept for exact machine-precision conservation; documented in `RCO_AUTOTHERMAL.md` |
| **MEDIUM 8** | `NARROW_CAT_020_DRY` confounded `cat_frac` with `y_h2o` | **Fixed** — added unconfounded `NARROW_CAT_020_WET` (`0.20, 2% H₂O`), confirming `0.0887% < 0.0954%` (`verify_all.py` asserted) |
| **MEDIUM 9** | `PASSIVE_BIOCOVER` docstring vs dilute flux & `"forced EBRT"` label in `BIOREACTORS.md` | **Fixed** — clarified unforced diffusive screening floor (`0 Pa`) |
| **LOW 10–21** | Rounding/doc polish: `energy_closure_err` formatted as `%.2e`, biogenic `fossil=False` (`27.0`) for biofilters, `56.48 Mt/yr` comment, `4.03×` bed ΔP/L vs `2.53×` total ΔP, `63–134 m³` biofilter range, `1.59–1.91×` PDMS EC gain, `6.1–10.7×` RCO advantage | **Fixed** across code and docs |

## Remaining Explicit Limitations
- `RCO_100CPSI_PD` converges near `t_guard` (`728.5 °C`, `391–399` cycles) due to its narrow gap between kinetic light-off and `t_core_max_k`; `RCO_40CPSI_ULD` converges rapidly (`42–94` cycles, `433.8–499.2 °C`, `944 Pa`).
- `global_source_bins.csv` remains modeled regional/shaft distributions anchored to public literature (incl. Gong et al. 2026), not measured shaft-by-shaft inventories.
- Fixed `pump_w_m3_bed` (`8–22 W/m³`) dominates bioreactor electricity below 500 ppm; field pilot testing (Gate 2) is required to measure real packing hydraulics.
