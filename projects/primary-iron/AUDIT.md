# Independent Verification & Adversarial AI Audit Record

**Date:** 29 December 2026  
**Scope:** All 8 Python scripts, 2 data CSVs, 9 results CSVs, and 7 Markdown docs in `projects/primary-iron/`.  
**Reviewers:** Automated internal suite ([`verify_all.py`](verify_all.py)) + separate read-only adversarial `research` subagent (`Metallurgical & TEA Auditor`). **Not human metallurgical expert review.**

## 1. Automated Verification (`verify_all.py`)

- **`1,492 / 1,492` checks passed, `0` failures.**
- Verified CODATA Faraday constant (`1,439.78 Ah/kg Fe`), NIST `Fe₂O₃` standard states (`ΔH° = 824.20 kJ/mol`, `ΔG° = 742.24 kJ/mol`, `E_rev = 1.2821 V`, `E_tn = 1.4237 V`), Baur–Glässner wüstite equilibrium, zero Fe closure error across all 4 ores, 2nd-law SEC bounds across all 84 `route_physics.csv` rows, Radau vs RK4 MOE freeze ODE agreement (`≤ 0.22 K`), 7 × `43,824`-hour ERA5 profiles, **`$0.0000/t` max itemized LCOS identity error across 199 rows**, trade-corridor sums, and TCRE arithmetic.
- Across all **267 Dual-IPM HiGHS LP solves** (`185` regional + `22` validation + `60` weather years): `267/267` reached `kOptimal`, max dual–primal gap **`$0.0022/t`**, `9` solves used exact simplex fallback.

## 2. Adversarial AI Subagent Findings & Fixes Applied

The independent auditor found **0 CRITICAL**, **4 HIGH**, **8 MEDIUM**, and **6 LOW** items, confirming that all core qualitative laws, Dual-IPM LP math, `BF-BOF` balance, `ALK_EW` NaOH stoichiometry, and `global_impact.csv` TCRE math are sound.

| ID | Severity | Finding | Resolution |
|---|---|---|---|
| **H1** | HIGH | `$0.20/kWh_eq` typo in docs (`$10/t / 4,500 kWh_el` = **`$0.0022/kWh_eq`**, `~79,000×` cheaper than BESS in yard CAPEX) | Fixed in `README.md` and `REGIONAL_DISPATCH.md` (also notes `~$0.10/kWh_eq` incl. iron inventory value). |
| **H2** | HIGH | `ACID_EW` frontier omitted actual 2035 voltage (`2.72 V`) and fixed `CF = 0.35` (overstated `j=500, $2,400/m²` by `+$114.5/t` vs live LP `$603.3/t`) | Added `V = 2.72 V` to `frontier_contours.csv`, added 2035 physics table to `PHYSICS_LIMITS.md`, and documented live LP checks (`$603.3/t` and `$402.6/t`) in `GLOBAL_IMPACT.md`. |
| **H3** | HIGH | `PHYSICS_LIMITS.md` wrote `$35+/t` for MOE Cr-Fe anode cost instead of actual `$155.0/t` (`2026, 3.0 mm/mo`) / `$61.0/t` (`2035, 1.0 mm/mo`) | Fixed to exact CSV values in `PHYSICS_LIMITS.md` and `README.md`. |
| **H4** | HIGH | `breakthrough_frontier.py` hardcoded stale Pilbara→Pohang adders (incl. Rotterdam `$34` freight on MOE) | Rebuilt `beats_bf_korea_landed` using exact `iron_trade.py` formulas (`1.015×` loss + exact Pohang freight/remelt) in `breakthrough_frontier.py` and `frontier_contours.csv` (`212` rows). |
| **M1** | MEDIUM | `ACID_EW_HOR_EAF` omitted `η_F` on H₂, conflated `3e⁻` vs `2e⁻`, and double-counted pH shift | Fixed `E_rev` and `1.5/η_F` in `electrochem_physics.py` (`5.88 MWh/t` Pathway A); documented Pathway B (`~5.02 MWh/t`) in `PHYSICS_LIMITS.md`. |
| **M2** | MEDIUM | `thermochemistry.py` stretched NIST `Fe` `1042–1100 K` fit to `1184 K` (`Cp` dipped to `2.24 J/mol·K`; `0.008 MWh/t Fe` effect) | Split at `1100.0 K` with exact NIST `1100–1809 K` coefficients; re-ran `thermochemistry.py` & `electrochem_physics.py`. Documented `<$0.4/t` difference relative to pre-audit `regional_lcos.csv`. |
| **M3** | MEDIUM | `simulate_moe_freeze()` hardcoded `f_chem = 0.541` (`3.00 V`), understating freeze risk at 2035 `2.21 V` | Parameterized dynamically (`f_chem = 0.735`, `352 kW` Joule heat at `2.21 V`, `P_min = 0.548` only if shell redesigned with `2.3×` thicker insulation). |
| **M4** | MEDIUM | `iron_trade.py` omitted ore/coal ocean bunker CO₂ on `BF_BOF_NEW`, `DOM_*`, and `IMPORT_GREEN_NH3_ESF` | Added equal-boundary VLSFO ore/coal shipping CO₂; re-ran `iron_trade.py` (`BF_BOF_NEW`: `2.027 t/t` Pohang, `2.180 t/t` Rotterdam). |
| **M5** | MEDIUM | `ACID_EW_DRAIN` beats `BF_BOF_NEW` in `4/7` regions (not `5/7`); `India_Odisha_Coloc` omitted from `README.md` bullets | Fixed in `REGIONAL_DISPATCH.md` and `README.md`. |
| **M6** | MEDIUM | Broken link to `AUDIT.md` in `README.md` | Resolved by creating this `AUDIT.md`. |
| **M7** | MEDIUM | `IMPORT_GREEN_NH3_ESF` had `10%` vs `12%` H₂/NH₃ loss mismatch and reused Pilbara oversized flexible `proc_capex` | Fixed both in `iron_trade.py` and re-ran (`$675.9/t` Pohang, `$696.8/t` Rotterdam). |
| **M8** | MEDIUM | Clarify `MOE` (flat) ignores `P_min` and `MOE_PIG_FLEX` charges 100% cold pig casting + remelt | Disclosed explicitly in `REGIONAL_DISPATCH.md`. |
| **L1–L6** | LOW | Stale BF-BOF baselines in `LAB_ROADMAP.md`, `max dual_gap` / `9` simplex fallbacks, working-capital omission (`~$2.2/t`), `1.015×` freight loss, NH₃ overhead range (`$100–$114/t`), dead vars, `f_diss_SiO₂ = 0.50` caveat, upstream coal-mine CH₄ disclaimer | All fixed across scripts and docs. *(Note: external electric calciner CAPEX for `use_biocarbon=True` and `~$2.2/t` iron-yard working capital remain small disclosed omissions.)* |
