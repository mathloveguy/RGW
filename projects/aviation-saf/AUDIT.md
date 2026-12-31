# Independent Audit Log — `projects/aviation-saf/`

**Auditor:** Independent read-only `research` subagent (`Aviation & Contrail Physics Auditor`, `ffda3bf7-42cd-43a2-9563-2d9002686067`, 2026-12-30).  
**Initial Findings:** `2 CRITICAL, 4 HIGH, 4 MEDIUM, 6 LOW`.  
**Resolution Status:** **All `2 CRITICAL`, `4 HIGH`, `4 MEDIUM`, and `6 LOW` findings addressed and verified** (`verify_all.py`: **`48 / 48` passed, `0` failures**).

| ID | Severity | Finding | Action Taken | Status |
|---|---|---|---|---|
| **C1** | CRITICAL | Contrail GWP₁₀₀ baseline conflated `ERF_contrail/ERF_CO2` (`1.67×`) with pulse `GWP₁₀₀` (`0.63` in Lee et al. 2021 Table 5). | Re-anchored `CENTRAL_2PCT_ISSR` to `0.63 × 1.011 = 0.637 Gt CO₂e₁₀₀/yr` (`$3.95/proxy t CO₂e₁₀₀`), with monotonic cuts (`60%/55%/45%`). | **Fixed** |
| **C2** | CRITICAL | `LH2_NARROWBODY_TANK_PEN` gave unphysical `10,402 km` (`> A320 8,212 km`); Jet-A1 omitted `15%` reserve fuel. | Added `reserve_frac = 0.15`, fuselage drag `L/D`, and cryo `GI = 0.35` (`LH₂` narrowbody **`4,279 km`**, `A320` **`5,789 km`**, `B777` **`12,911 km`**). | **Fixed** |
| **H1** | HIGH | Residual `−8.3 mW/m²` labeled `"Aerosol (net)"` vs Lee et al. Table 2. | Replaced with explicit Table 2 terms (`soot +0.9, sulfate −7.4, H₂O +2.0, SWV −3.2, residual −0.6` → `100.9 mW/m²`). | **Fixed** |
| **H2** | HIGH | FT e-SAF `25.09 MWh_e/t` omitted DAC energy (`+1.85 MWh_e + 5.54 MWh_th/t`). | Split CSV columns into `h2_ft_elec_mwh_t`, `dac_elec_mwh_t`, `dac_heat_mwh_th_t`; added `ESAF_FT_DAC_HIGH_FT` (`$850/t FT`) sensitivity. | **Fixed** |
| **H3** | HIGH | `README.md` `"60–200×"` mismatch vs actual ratio. | Synced exact ratio to updated Lee-2021 `GWP₁₀₀` range (`34–430×`, central **`~123×`** vs `$485.4/t`). | **Fixed** |
| **H4** | HIGH | Misattributed `+0.25–1.0%` fuel penalty to Teoh et al. (2020) ideal `+0.014%`; non-monotonic cuts. | Distinguished Teoh et al. ideal `+0.014%` from conservative operational allowances; ordered cuts `60/55/45%`. | **Fixed** |
| **M1–M4** | MEDIUM | `verify_all.py` blind spots, flat-only BAU, contrail stacking ambiguity, magic `LH₂` liquefaction `12.2 kWh/kg`. | Rebuilt `verify_all.py` with independent CSV formula & range checks; added `BAU_2PCT_GROWTH_SENS` (`>50 Gt`); parameterized `LH2_LIQ_KWH_KG = 12.2` & H₂O contrail caveat. | **Fixed** |
| **L1–L6** | LOW | `25.09` rounding, Gate 3 carbon eff vs jet cut, Gate 1 `GWP₁₀₀` cost, WTW CI & 2018 ERF year notes. | Synced all docs, exact rounding, and `LAB_ROADMAP.md`. | **Fixed** |
