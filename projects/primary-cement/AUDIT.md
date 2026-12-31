# Independent Read-Only Adversarial Audit Log: `projects/primary-cement/`

- **Auditor:** `Cement Chemistry & LP Auditor` (independent read-only `research` subagent, `faa7eaf6-c50e-47b3-b386-af4ddbcc1bbd`)
- **Audit result before fixes:** `1 CRITICAL`, `5 HIGH`, `7 MEDIUM`, `6 LOW`. Five re-solved HiGHS LPs reproduced `cement_dispatch_lp.csv` identically (`diffs={}`).
- **Verification after fixes:** `python3 verify_all.py` → **`63 / 63` checks passed, `0` failures** (including independent LP component re-sum check `max_resum <= $0.02/t`).

## Disposition of Findings

| Severity | Finding | Resolution |
|---|---|---|
| **CRITICAL C1** | Stale docstring/doc claimed silo storage is `>25,000×` cheaper than BESS (from `$3–6/t` draft vs actual `$120/t_cap` = `$0.0844/kWh_eq`) | **Fixed** — updated to **`~1,400–2,500×` overnight / `~1,900–3,200×` annualized** in `cement_dispatch_lp.py` and `REGIONAL_DISPATCH.md` |
| **HIGH H1** | `THERMO_AND_SCALING.md` `ΔG°_298` typos (`+130.40` vs `+131.14`; `+29.40` vs `+46.74`, 37% error) | **Fixed** — updated directly from harmonized USGS Bull. 2131 CSV (`+131.04`, `+51.63 kJ/mol`) |
| **HIGH H2** | Mixed NBS 1982 vs USGS Bull. 2131 (Robie & Hemingway 1995) shifted `forsterite_carbonation` by `35 kJ/mol` | **Fixed** — harmonized ALL minerals in `cement_chem.py` to USGS Bull. 2131 (`MgCO3: -1113.3/-1029.5`, `anorthite: -4234.0/-4007.9`, etc.) and updated `verify_all.py` |
| **HIGH H3** | Hardcoded `$71.2/t` OPC baseline mixed into `$35/MWh` sensitivity (`LC³` `−$12.3` vs `−$7.6/tCO₂`) and `$15–$75/MWh` frontier (`4/60` vs `3/60` `+H₂` hits) | **Fixed** — computed matched-electricity `_opc_ref_cost(elec_mwh)` dynamically in `cement_frontier.py`; updated CSVs and docs (`−$7.6/tCO₂`, `3 / 60` hits) |
| **HIGH H4** | Truncated summary ranges in `REGIONAL_DISPATCH.md` (`$61–$87/t`, `$44–$65/MWh`, `$55–$78/t`, `$63–$118/t`) | **Fixed** — aligned to exact 2035 `SILO_FLEX` CSV ranges (`$61–$79/t`, `$43.71–$83.14/MWh`, `$46.75–$77.72/t`, `$62.54–$155.52/t`) |
| **HIGH H5** | `E_SILICATE_WOLL` `1.366 t` solid (`+0.353 t H₂O`) vs `1.000 t` binder basis | **Fixed** — separated internal binder SiO₂ from `0.366 t/t` excess exported SiO₂ in `cement_chem.py` and documented water demand |
| **MEDIUM M1** | Inaccurate wording of `+H₂` parity region | **Fixed** — `$15/MWh`, `$250/(t/yr)` CAPEX across `1.90–2.80 V` (`3 / 60`) |
| **MEDIUM M2** | `E_SILICATE_BASALT_SLAG` `1.45` vs `2.20` feedstock & `Al₂O₃` cap mismatch | **Fixed** — reconciled `163.6 Mt/yr (4.3%)` at `2.20 t/t` (noting `248 Mt/yr, 6.5%` for pure 38%-CaO slag @ `1.45 t/t`) and set `coprod_market_cap_mt_yr = 1,208.3 Mt/yr` |
| **MEDIUM M3** | Implicit `FE_Ca = 1.00` vs Gate 1 `≥0.75` | **Fixed/Disclosed** — parameterized `faradaic_eff` in `cement_frontier.py` and documented `+$15–$25/t` at `FE_Ca = 0.75` |
| **MEDIUM M4** | `ANORTHITE_REFINERY` exported internal clinker `Al₂O₃`/`SiO₂` | **Fixed** — netted out `0.048 t Al₂O₃` & `0.190 t SiO₂/t` (`1.027 t/t` net exported, `141.1 Mt/yr = 3.7%`, `26.93×` flood) and noted `Fe₂O₃`/gypsum/limestone |
| **MEDIUM M5** | `cement_frontier.py` `$15/t` OPEX step & `+200` vs `+260 kWh/t` aux power | **Fixed** — aligned to `+260 kWh/t` and smooth linear OPEX interpolation |
| **MEDIUM M6** | Stale docstring & `/tmp` weather note in `cement_dispatch_lp.py` | **Fixed** — rewritten accurately to reflect `scipy.optimize.linprog` (`highs-ipm`) and 2023 Open-Meteo JSONs |
| **MEDIUM M7** | `verify_all.py` trusted solver's self-reported `identity_err_usd_t` | **Fixed** — added independent component re-sum assertion (`<= $0.02/t`) |
| **LOW L1–L6** | Double-sided BESS wear, curtailment definition, rounding (`11.165` exact `MG_KMOL`, Gujarat `36.9–41.7 d`), `dt_h=6` BESS understatement (`~30%`), `NO_SILO_FLEX` rigid baseload, `31 yr inclusive` ledger | **Fixed/Disclosed** in code and `REGIONAL_DISPATCH.md` / `THERMO_AND_SCALING.md` |
