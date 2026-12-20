# Why `Implemented` and `Planned-only` Diverged — and a Portfolio M&V Specification

**P4 Phase 2 · On NYC LL87/LL84, pre-2021 baseline attenuation is falsified for strict `Implemented` filings (`2018 → 2025` minus `2021 → 2025`: `−0.0%` elec, `p = 0.923`; `−0.7%` dual-fuel, `p = 0.594`), engineering claims show zero positive rank correlation with realized savings (`Spearman ρ = −0.148` elec, `+0.136` dual-fuel, both n.s.), and 1:1 exact `(ptype, borough)` + size/age/load matching trims Multifamily dual-fuel `Implemented` from `+3.0%` to `+1.0%` (`p = 0.369`) while strengthening `Planned-only` electricity to `+11.2%` (`p = 0.0056`). Section 2 translates P4's verified empirical findings into a compact, practitioner-ready Portfolio M&V Specification.**

Reproduced offline from the 5-borough × 6-year stratified cache (`workspace/agy/swarm_building_energy/nyc_cache_v2/`, zero external fetches) by [`retrofit_mechanisms.py`](retrofit_mechanisms.py). Privacy note: zero BBLs, BINs, building names, addresses, or property IDs are printed. All results are **observational AI checks**, not causal evaluations, human-reviewed standards, or verified avoided emissions.

---

## 1. Mechanism Tests: `Implemented` vs `Planned-only` (`NYC LL87/LL84`)

Using the same `427` strict `Implemented` (`400` pure-package), `74` `Planned-only` (`66` pure-package), and `1,441` pure `Recommended`-only control properties from [`RETROFITS.md`](RETROFITS.md) (`Sub 2022–2024` cohorts; `1` `Impl` property in `E+G 2021 → 2025` has `clm > 1000%`, explaining `n = 115` vs `114` in `retrofits.py`):

### 1A. Timing & pre-2021 baseline-attenuation test
- **Audit-to-submission lag is nearly identical across groups:** median `sub_yr − l2_yr` is `1.0 yr` for both strict `Implemented` (`p90 = 4.0`, `≥ 2 yr: 37.1%`) and `Planned-only` (`p90 = 3.9`, `≥ 2 yr: 31.9%`).
- **Multi-window trajectory falsifies pre-2021 attenuation for strict `Implemented`:**

| Window (mode) | `n_c` | Strict `Implemented` (`n`, med `[95% CI]`, `p(2s)`) | `Planned-only` (`n`, med `[95% CI]`, `p(2s)`) |
|---|---:|---|---|
| `Elec 2018→2021` (pre-sub) | `808` | `111`, `+0.6% [−2.3%, +3.1%]`, `0.87` | `22`, `+1.1% [−9.6%, +7.1%]`, `0.912` |
| `Elec 2021→2023` (post-21) | `784` | `101`, `+0.3% [−1.9%, +1.7%]`, `0.553` | `22`, `+1.9% [−3.1%, +4.7%]`, `0.637` |
| `Elec 2023→2024` (LL97 run) | `891` | `120`, `−1.0% [−1.9%, +0.8%]`, `0.595` | `27`, `+0.7% [−2.8%, +4.4%]`, `0.30` |
| `Elec 2024→2025` (LL97 yr1) | `1,225` | `169`, `−1.3% [−2.0%, −0.2%]`, **`0.0131`** | `37`, `+0.5% [−0.4%, +2.6%]`, `0.132` |
| `Elec 2021→2024` (main) | `976` | `135`, `−0.7% [−2.1%, +1.8%]`, `0.863` | `28`, `+3.8% [−0.0%, +9.9%]`, `0.132` |
| `Elec 2021→2025` (main) | `986` | `138`, `−0.4% [−2.8%, +1.0%]`, `0.767` | `29`, **`+6.0% [+0.4%, +13.7%]`**, **`0.0102`** |
| `Elec 2018→2024` (full) | `800` | `111`, `−1.0% [−3.5%, +2.0%]`, `0.883` | `25`, `−0.2% [−6.7%, +5.6%]`, `0.939` |
| `Elec 2018→2025` (full) | `815` | `112`, `−0.3% [−4.4%, +4.5%]`, `0.739` | `26`, `+1.6% [−5.9%, +11.5%]`, `0.428` |
| `Elec 2023→2025` (2-yr) | `895` | `121`, `−1.5% [−3.3%, −0.1%]`, `0.136` | `28`, `−0.4% [−2.4%, +6.5%]`, `0.215` |
| `E+G 2018→2021` (pre-sub) | `683` | `94`, `+0.2% [−3.6%, +2.4%]`, `0.971` | `17`, `−3.3% [−11.9%, +5.3%]`, `0.23` |
| `E+G 2021→2023` (post-21) | `615` | `77`, `+1.8% [−1.4%, +3.0%]`, `0.385` | `12`, **`+6.4% [−1.0%, +16.6%]`**, **`0.0477`** |
| `E+G 2023→2024` (LL97 run) | `704` | `91`, `−0.8% [−1.8%, +0.4%]`, `0.253` | `17`, `−0.6% [−11.7%, +3.4%]`, `0.392` |
| `E+G 2024→2025` (LL97 yr1) | `1,050` | `139`, `+0.3% [−0.5%, +1.5%]`, `0.652` | `29`, `−1.1% [−2.7%, +7.1%]`, `0.512` |
| `E+G 2021→2025` (main) | `830` | `115`, `+2.1% [−1.0%, +4.4%]`, `0.154` | `21`, **`+11.3% [+0.7%, +15.0%]`**, **`0.0201`** |
| `E+G 2018→2025` (full) | `681` | `91`, `−0.5% [−4.0%, +4.5%]`, `0.58` | `19`, **`+8.5% [−1.5%, +15.7%]`**, **`0.0436`** |
| `E+G 2023→2025` (2-yr) | `716` | `93`, `−0.3% [−2.0%, +2.3%]`, `0.698` | `17`, `+0.8% [−4.9%, +3.2%]`, `0.528` |

- **Paired within-building `2018→2025` minus `2021→2025`:**
  - `Electricity Impl` (`n = 110`): `−0.3%` vs `−0.8%`, paired diff **`−0.0%`** (Wilcoxon 2s `p = 0.923`).
  - `Elec+Gas Impl` (`n = 88`): `−1.3%` vs `−0.5%`, paired diff **`−0.7%`** (`p = 0.594`).
  - `Elec+Gas Plan` (`n = 16`): `+7.7%` vs `+14.1%`, paired diff **`−7.0%`** (`p = 0.0577`) — consistent with `Plan`'s `−3.3%` pre-2021 uptick followed by a `+6.4%` (`2021→2023`) / `+11.3%` (`2021→2025`) drop (partial mean-reversion plus post-2021 action).
  - Controls stay near zero (`−0.5%`, `p = 0.552` elec; `+0.6%`, `p = 0.976` E+G).
- **By submission year (`21→25`):** `Plan Sub=2024` drives `Elec` (`n = 9`, `+15.8%`, `p(2s) = 0.0194`, and `+5.5%` in `23→25`, `n = 11`, `p(2s) = 0.0549`); `Plan Sub=2022` drives `E+G` (`n = 14`, `+11.6%`, `p(2s) = 0.0138`). For `Impl`, `l2_yr ≤ 2021` (`n = 34`, `+5.1%`, `p(2s) = 0.0399`) beats `l2_yr 22–24` (`n = 74`, `+0.5%`, `p(2s) = 0.685`) on `E+G 21→25`, opposite to a simple pre-2021-cutoff attenuation story.

### 1B. Building attributes, ECM categories, claims calibration & direct `Plan − Impl` test
- **Attributes (`Sub 2022–2024`):** `Planned-only` (`n = 41`) skews slightly newer (`medYrBuilt = 1955` vs `1933` `Impl`, `1941` `Ctrl`), slightly larger (`medGFA = 107,096` vs `92,640` `Impl`, `95,958` `Ctrl`), and more Manhattan (`51.2%` vs `42.7%` `Impl`, `42.8%` `Ctrl`); Multifamily share is `56.1%` vs `57.3%` (`65.9%` `Ctrl`), K-12 `7.3%` vs `14.1%` (`11.2%` `Ctrl`), Office `12.2%` vs `12.4%` (`9.0%` `Ctrl`); median occupancy is `100%` in all three.
- **Exclusive ECM buckets (`2021→2025`):**
  - On `Elec`, strict `Implemented` is null in every bucket (`elec_only` `n = 36`: `−1.4%`, `p = 0.917`; `therm_only` `n = 69`: `+0.5%`, `p = 0.844`; `both` `n = 24`: `+2.5%`, `p = 0.368`; non-exclusive `Light/Ctrl*` `n = 40`: `+0.6%`, `p = 0.444`). By contrast, `Plan` shows `+15.8%` in `both` (`n = 7`, `p(2s) = 0.00754`) and `+13.7%` in `Light/Ctrl*` (`n = 11`, `p(2s) = 0.0142`), with `elec_only` (`n = 11`) `+6.0%` (`p(2s) = 0.127`).
  - On `E+G`, `Impl` `both` (`n = 18`: `+3.6%`, `p = 0.538`) and `elec_only` (`n = 27`: `+3.0%`, `p = 0.311`) exceed `therm_only` (`n = 63`: `+1.4%`, `p = 0.533`), though none is significant individually. Small `Plan` cells (`n = 3–7`) are noisy (`therm_only` `n = 4`: `−97.4%` from a `3.2×` outlier; `elec_only` `n = 7`: `+15.0%`, `p = 0.0226`; `other` `n = 7`: `+11.3%`, `p = 0.0384`).
- **Fuel-matched claim calibration (`0% < clm ≤ 50%`):** **no positive rank correlation for strict `Implemented`** — `Elec 21→25` (`n = 58`): `Spearman ρ = −0.148 [−0.425, +0.138]` (`p = 0.267`); `E+G 21→25` (`n = 97`): `ρ = +0.136 [−0.092, +0.356]` (`p = 0.184`); `Elec 18→25` (`n = 51`): `ρ = −0.200` (`p = 0.159`). Raw Pearson/OLS slopes are catastrophically distorted by `1–3` `>3×` unit-flip outliers (`slope = −12.69` elec, `−11.71` E+G); after `QA(3×)` filtering they collapse to noise (`+0.10`, `p = 0.827` elec; `+0.40`, `p = 0.231` E+G). Only `E+G 21→25 Plan` (`n = 15` QA-filtered) shows positive Pearson (`r = +0.619, p = 0.014, slope = +0.82`; `Spearman ρ = +0.447, p = 0.0825`, whereas `Elec 18→25 Plan` is negative `ρ = −0.515, p = 0.0345`). Claim bins for `Impl` confirm zero gradient (`Elec`: `0%` `+0.5%`, `0–5%` `−1.2%`, `5–50%` `−4.0%`; `E+G`: `0%` `+6.0%`, `0–5%` `+1.9%`, `5–50%` `−1.8%`).
- **Direct `Planned-only − Implemented` test (`Sub 2022–2024`):** statistically significant on `Elec 21→25` (**`+6.4% [+0.2%, +14.4%]`, `MWU 2s p = 0.0282`**) and borderline on `E+G 21→25` (`+9.2% [−2.6%, +14.2%]`, `p = 0.0547`); null on `Elec 18→21` (`+0.5%`, `p = 0.858`), `Elec 21→24` (`+4.5%`, `p = 0.212`), `Elec 18→25` (`+2.0%`, `p = 0.362`), and `E+G 18→25` (`+9.0%`, `p = 0.117`).

### 1C. Sensitivity: `2023→2025` E+G screened, pure packages, 1:1 covariate matching & estimator fragility
- **`2023→2025` E+G screened (`n_c = 468`):** null across all four sub-cohorts (`Impl Sub 2024`: `n = 12, +0.9%, p(2s) = 0.845`; `Impl Sub 2022–23`: `n = 51, −1.0%, p = 0.957`; `Plan Sub 2024`: `n = 5, −3.1%, p = 0.787`; `Plan Sub 2022–23`: `n = 5, +2.1%, p = 0.85`).
- **Pure-package sensitivity (dropping mixed-status prorated packages):** `Elec 21→25 Pure Impl` `−1.0%` (`p = 0.986`); `Pure Plan` `+4.3%` (`p = 0.0381`); `E+G 21→25 Pure Impl` `+1.9%` (`p = 0.132`); `Pure Plan` `+8.7%` (`p = 0.0908`); `MF E+G 21→25 Pure` (`n = 73`) softens slightly from `+3.0% (p = 0.037)` to **`+2.1% [+0.2%, +5.3%]` (`p(>0) = 0.0269`, `p(2s) = 0.0538`)**.
- **1:1 nearest-neighbor matching** (exact `ptype + boro` [fallback `ptype`], standardized `log GFA`, `year_built`, `log pre_use`; post SMDs `≤ 0.14`):

| Cohort (`21→25`) | Group | Pairs (`exactBoro`) | Paired med `[95% CI]` | Wilcoxon `p(>0)` / `p(2s)` | SMDs `(GFA, yr, pre)` pre → post |
|---|---|---:|---:|---:|---|
| `ALL Elec` | `Impl` | `138 (132)` | `−1.1% [−4.9%, +2.0%]` | `0.625` / `0.751` | `[0.09, −0.15, 0.12]` → `[0.00, −0.02, 0.01]` |
| `ALL Elec` | `Plan` | `29 (28)` | **`+11.2% [+3.5%, +18.1%]`** | **`0.00278`** / **`0.00557`** | `[0.25, 0.10, 0.35]` → `[0.08, 0.10, −0.04]` |
| `ALL E+G` | `Impl` | `115 (111)` | `+1.0% [−4.0%, +7.1%]` | `0.200` / `0.399` | `[0.06, −0.20, 0.11]` → `[0.02, 0.00, −0.05]` |
| `ALL E+G` | `Plan` | `21 (20)` | `+5.7% [−8.1%, +18.6%]` | `0.281` / `0.562` | `[0.04, 0.29, 0.20]` → `[−0.02, 0.14, 0.01]` |
| `MF E+G` | `Impl` | `79 (79)` | `+1.0% [−3.3%, +9.9%]` | `0.184` / `0.369` | `[−0.00, −0.14, 0.06]` → `[0.02, −0.01, −0.02]` |
| `MF E+G` | `Plan` | `15 (15)` | `+5.7% [−3.5%, +20.1%]` | `0.126` / `0.252` | `[−0.46, 0.28, −0.09]` → `[−0.06, −0.05, −0.09]` |

  - Matching **reverses** the interpretation of borderline `MF E+G Impl` (`+3.0%` pool-adjusted → `+1.0%`, `p = 0.369` matched) while **strengthening** `ALL Elec Plan` (`+6.0%` → **`+11.2%`**, `p = 0.00557`), confirming that `Plan`'s `Elec` gap is not explained by borough, property type, building size, age, or baseline load — though unobserved renovations/capital self-selection remain unmeasured (and `21→25` `Plan` `E+G` weakens from `+11.3%` to `+5.7%`, `p = 0.562`).
- **Real-cohort unit-flip fragility (`[4D]`, unadjusted raw saving `1 − y₁/ŷ₁`):** **5 of 6** `2021→2025` cohorts contain `1–43` extreme (`>3×` or `<1/3×`) buildings (`0.7–5.2%`; `max 23.1–49.0×` in the 4 `n ≥ 115` cohorts, `3.2×` in `E+G Plan`, `0` extremes / `max 1.4×` in `Elec Plan`), inverting every raw equal-weighted ratio mean in those 5 cohorts (`ALL Elec Impl`: `−14.2%` raw vs `+1.9%` `QA3x` / `+2.3%` `trim5%` / `+3.6%` median; `ALL E+G Impl`: `−28.1%` raw vs `+2.5%` / `+3.6%` / `+5.8%`; `ALL E+G Plan`: `−7.0%` raw vs `+3.4%` / `+1.2%` / `+13.4%`; `ALL Elec Ctrl`: `−7.1%` raw vs `+0.8%` / `+2.7%` / `+4.3%`; `ALL E+G Ctrl`: `−16.6%` raw vs `−1.3%` / `+0.1%` / `+3.8%`; whereas `ALL Elec Plan` with `ext = 0` is `+11.9%` raw `==` `+11.9%` `QA3x` / `+12.3%` `trim5%` / `+11.1%` median).

### 1D. Wave 3: Regression-to-mean check & out-of-sample `Sub 2019–2021` replication

Reproduced offline (`~8 s`, deterministic, byte-identical on repeat) by [`retrofit_replication.py`](retrofit_replication.py) on the same `nyc_cache_v2/` cache:

- **Elevated `2021` baseline / RTM does *not* explain `Sub 2022–2024` `Planned-only`:**
  - Pre-2021 peer-adjusted electricity drops for `Plan Sub 22–24` are flat across every pre-period window (`18→19`: `+1.7%`, `19→20`: `−2.2%`, `20→21`: `+0.5%`, `19→21`: `+1.0%`, `18→21`: `+1.1%`; all `p(2s) = 0.486–0.912`). On balanced buildings (`n = 15` `Plan`, `71` `Impl`, `554` `Ctrl`), median electricity indexed to `2018 = 100.0` shows `Plan` was *lower* in `2021` (`89.6` vs `Ctrl 94.2`, `Impl 93.1`), rebounded in `2023` (`93.8`), and dropped in `2025` (`82.2`).
  - Controls exhibit strong genuine RTM (`QA 3×`-cleaned `Elec 18→21` vs `21→25`: `n = 778`, `ρ = −0.264, p = 6.76e−14`, OLS slope `−0.276`; `20→21`: `−0.139`; `19→21`: `−0.375`; `E+G 18→21`: `−0.204`). Subtracting the Control RTM slope keeps `Plan` positive on **`Elec 20→21` (`+10.4%, p(2s) = 0.00753`)**, **`Elec 19→21` (`+6.4%, p(2s) = 0.0242`)**, and **`E+G 18→21` (`+17.7%, p(2s) = 0.0078`)** (`Elec 18→21`: `+3.7%, p(2s) = 0.164`). Replacing the `2021` baseline with pre-COVID `2019` keeps pool-adjusted `Plan` at `+5.8%` (`Elec 19→25, p(2s) = 0.0271`) and `+8.3%` (`E+G 19→25, p(2s) = 0.0255`; `18→25`: `+8.5%, p(2s) = 0.0436`), though `1:1` matched `Plan` softens on `Elec` (`18→25`: `+1.0%, p = 0.92`; `19→25`: `+2.5%, p = 0.289`; `E+G`: `+15.0% / +10.3%, p = 0.156 / 0.176`).
- **Out-of-sample replication on disjoint `Sub 2019–2021` (`242` strict `Impl`, `33` `Plan`) — `Impl` null replicates, `Plan` surge does *not*:**

| Disjoint cohort (`21→25` unless noted) | `Impl` (`n`, med `[95% CI]`, `p(2s)`) | `Plan` (`n`, med `[95% CI]`, `p(2s)`) | `Plan − Impl` (`MWU 2s p`) |
|---|---|---|---|
| `Sub 19–21 ALL Elec 21→25` (pool-adj) | `200`, `+1.1% [−1.5%, +2.7%]`, `0.485` | `26`, `+0.5% [−5.3%, +8.0%]`, `0.692` | `−0.0%` (`0.725`, `Plan n = 27`*) |
| `Sub 19–21 ALL Elec 21→25` (`1:1` match) | `200 (194)`, `−1.7% [−5.6%, +0.6%]`, `0.127` | `27 (24)`, `−0.4% [−9.2%, +11.2%]`, `0.915` | — |
| `Sub 19–21 ALL E+G 21→25` (pool-adj) | `154`, `+1.2% [−2.8%, +4.1%]`, `0.53` | `19`, `+2.1% [−23.7%, +15.3%]`, `0.804` | `+0.9%` (`0.971`) |
| `Sub 19–21 ALL E+G 21→25` (`1:1` match) | `154 (148)`, `+1.2% [−4.1%, +6.4%]`, `0.54` | `19 (17)`, `−0.5% [−30.4%, +37.0%]`, `0.829` | — |
| `Sub 19–21 MF E+G 21→25` (pool-adj) | `69`, `+1.4% [−3.5%, +4.8%]`, `0.317` | `11`, `+10.2% [−23.7%, +19.3%]`, `0.316` | — |
| `Sub 19–21 ALL Elec 18→25` (`1:1` match) | `158 (153)`, `−1.5% [−4.9%, +1.0%]`, `0.661` | `21 (20)`, `+1.6% [−11.7%, +8.8%]`, `0.733` | `−0.1%` (`0.574`, pool) |
| `Sub 19–21 ALL Elec 18→21` (pool-adj) | `158`, `+0.8% [−1.9%, +2.7%]`, `0.535` | `21`, `−0.5% [−4.2%, +3.9%]`, `0.79` | `−1.3%` (`0.695`) |
| `Sub 19–24 ALL Elec 21→25` (pooled, `1:1`) | `338 (319)`, `−0.4% [−3.2%, +1.4%]`, `0.623` | `56 (52)`, `+5.7% [−0.5%, +13.1%]`, **`0.039`** | `+2.9%` (`0.0744`, pool) |
| `Sub 19–24 ALL E+G 21→25` (pooled, `1:1`) | `269 (256)`, `+1.1% [−2.9%, +4.5%]`, `0.403` | `40 (37)`, `+1.1% [−9.3%, +10.6%]`, `0.91` | `+8.2%` (`0.17`, pool) |

*(\*`1` `Sub 19–21` `Plan` property in `Elec 21→25` has `clm > 1000%`, explaining `n = 26` in the `clm ≤ 10.0` filter vs `n = 27` unfiltered in the direct comparison and `1:1` matching. `Sub 19–21` `clm 5–50%` `Impl` is also negative/null: `−3.3%`, `p = 0.487` elec [`n = 32`]; `−3.4%`, `p = 0.353` E+G [`n = 37`].)*

  - **Bottom line:** across **both** disjoint filing eras (`Sub 2019–2021` and `Sub 2022–2024`, pooled `n = 269–338`), strict `Implemented` LL87 filings yield **null whole-building savings** (`−1.7%` to `+1.4%`, `p(2s) = 0.127–0.661`) and **zero positive claim calibration** (`Sub 19–21` `Impl` `Spearman ρ = −0.165` to `+0.068`, all n.s.). The `Sub 2022–2024` `Planned-only` surge (`+11.2%` matched `Elec`) fails to replicate in `Sub 2019–2021` (`−0.4%`, `p = 0.915`; `Plan Sub=2020`, `n = 7`, went `−11.0%`), confirming it is cohort-specific / small-sample variance (possibly `2022–2024` LL97-era capital projects bundled with planned filings) rather than a stable program-wide `Planned` effect. *(One isolated secondary hit in `Sub 19–21`: `Elec 21→25 Plan` `n = 14` had `Spearman ρ = +0.723, p = 0.00348` despite `medObs = −1.2%`; 1 of 10 correlated claim tests, treat as exploratory.)*

---

## 2. Practitioner Portfolio M&V Specification (Grounded in P4 Empirical Checks)

This compact specification packages P4's verified rules from [`bdg2.py`](bdg2.py), [`controls.py`](controls.py), [`retrofits.py`](retrofits.py), and [`retrofit_mechanisms.py`](retrofit_mechanisms.py) for utility Pay-for-Performance (P4P), CalTRACK/OpenDSM-style, or municipal building-decarbonization programs. *AI synthesis of empirical checks — not an adopted or peer-reviewed standard.*

| Step | Rule / Specification | Empirical Basis (P4 Verified) |
|---|---|---|
| **1. Baseline & Commissioning Window** | Use **≥ 360 d** (full seasonal cycle) shifted before the commissioning start `B`: **`[s − 360 − B, s − B)`**, matching `B` (`14–28 d`) to documented commissioning rather than over-padding (`42 d`). Avoid 56-day baselines. | `bdg2.py`: 56-day baselines leave `42.4%` `≥ 10%` error and blow up portfolio heating slopes. `retrofits.py`: matching `B = 14–28 d` rescues **`4.0–20.3×`** net power on shifted `15–20%` early-start retrofits; `74%` of `0→42 d` MDS widening is blind drift gap vs `26%` truncation. |
| **2. Pre-Period Stability Screen (Pre-Registered Only)** | Apply **strictly before `s − B`** (never post-period): daily `|Δhalf| ≤ 5%`, `|last28| ≤ 5%`, zero days `< 0.1 × median`; monthly DOF-adjusted **`CV(RMSE) ≤ 15%`** (`n − p = 9`) and `|Nov–Dec resid| ≤ 10%`. Report both screened and unscreened counts. | Cuts 1-yr `p90 |err|` from `22.4% → 11.7%` (BDG2 `56d` report), `19.9% → 11.9%` (BDG2 `1-yr`), and `12.2–15.4% → 10.1–11.2%` (NYC `1-yr`). Cuts required portfolio size `~3–10×` (`N = 10` screened beats `N = 100` unscreened on BDG2). |
| **3. Uncertainty & Detection Threshold** | **Reject textbook OLS/AR(1) prediction intervals.** Calibrate via **Leave-One-Site/Type-Out (LOSO/LOPTO) exact split conformal**, `k = ceil((1 − α)(n + 1))` (`k − 1` 0-indexed), normalized by within-baseline leave-block-out error (`max(LBO_med, 1.5%)` daily; `max(LBO_q, 1.0%)` monthly). | Textbook AR(1) covers only `64.4–65.7%` (`49.7–50.6%` at `CV < 5%`) with `19.2–19.8%` false-saving rate vs `5%` nominal. Exact LOSO/LOPTO conformal restores `89.8–90.0%` (BDG2) and `90.3–92.6%` `LBO-norm` / `90.9–92.0%` `Unnorm` (NYC 1-yr), setting honest 1-sided 95% MDS at **`12.7%`** (BDG2 screened `56d`) and **`9.9–17.8%`** `LBO-norm` / **`13.9–19.5%`** `Unnorm` (NYC 1-yr). |
| **4. Comparison Group & Data Hygiene** | Match controls on **geography** (all jurisdictions/boroughs, proportional), **property type**, **building status** (exclude `Planned` & `Implemented` from controls), **exact fuel schema** (exclude oil/steam if non-comparable across years), **deduplicate `(id, yr, mo)`** (`>1%` conflicts excluded), and **match claimed savings strictly to metered fuels**. Always run a contemporaneous macro-shock check. | Fixing 100%-Manhattan controls reversed NYC's COVID `18→21` artifact (`−5.6% → +0.8%`; `2019→2020` MF was `+7.6%` MN vs `−3.1%` outer). Separating `Planned` ECMs (`306`) and oil/steam claims overturned a false `+10.5%` headline (`→ −1.8%`). |
| **4b. Treated-Group Pre-Period Placebo** *(added 20 Dec 2026 from [HEAPO](HEAPO.md))* | Run the identical estimator on the **year before the intervention** (`[s−721, s−361) → [s−360, s)`), netted against the same controls, and report it with the **paired post − pre** change. If the pre-placebo is significant, do not attribute the single-difference estimate to the intervention; plan `N` on the paired design (its MDS is `1.7–2.7×` larger). | HEAPO (69 dated heat pump optimization visits): date-matched post **+2.1%** (`p = 0.0038`, above the `N = 69` one-sided threshold `1.9%`), but pre-year **+2.8%** (`p = 0.021`; `+2.3%` vs controls matched on heating share and use); paired **+0.9% [−3.7%, +3.7%]** (`p = 0.79`). Conformal coverage, buffers and controls all passed and did not flag the self-selection trend. |
| **5. Outlier QA & Portfolio Estimator** | Never use a raw equal-weighted ratio mean (`1 − mean(y₁/ŷ₁)`). Default to **robust portfolio median** (zero post-filtering), or **paired with a pre-registered `3×` (or `10×`) unit-flip QA screen** + `5%` trimmed mean, always disclosing every excluded record and direction (`>3×` vs `<1/3×`). | In `NYC 2024→2025` (`N = 100`), a single `84.4×` outlier blows up raw ratio-mean **`p95` to `82.9%`** vs `1.7%` median; across 5 of 6 `2021→2025` cohorts, `0.7–5.2%` unit flips pull every raw mean negative (`−7.0%` to `−28.1%` vs `−1.3%` to `+3.4%` `QA3x` / `+3.6%` to `+13.4%` median). |
| **6. Minimum Portfolio Size `N` (Power Planning)** | **Do not claim single-building (`N = 1`) verification for `< 20%` cuts.** Plan `N` on **1-year horizons** whenever possible (drift doubles at 2 yr, triples at 3–4 yr): **`N ≈ 10–30`** screened for clean 1-yr `5–10%` cuts; **`N ≈ 100–300`** for real multi-year `~3%` cuts. Never extrapolate bootstrap `N > n_obs`. | Clean 1-yr NYC screened (`24→25`): `5%` cut hits `91.2%` at `N = 10`, `100.0%` at `N = 30`. BDG2 screened `56d`: `p90 |err| = 5.2%` (`N = 10`), `4.1%` (`N = 30`), `3.9%` (`N = 100`). Real `MF E+G 21→25` (`+3.0%` pool-adj): `3.8%` at `N = 1`, `26%` (`1s`) / `13%` (`DiD`) at `N = 30`. |
| **7. Mandatory Epistemic Reporting** | Always report: (a) screened vs unscreened `n` and drop reasons, (b) `95%` bootstrap CI + **both** one-sided and two-sided `p`-values, (c) `≥ 2` sensitivity checks (geographic/covariate match & pure-package/unprorated check), (d) distinction between observational meter changes, causal savings, and avoided GHG emissions, and (e) notice that seasonal short windows bias chiller/heating ECMs (`+5.4%` summer upward bias on BDG2). | Prevents false claims from one-sided `p = 1.0`, unscreened outliers, self-selection, and hidden `5.3%`-annual vs `+11.0%`-summer chiller bias (`controls.py`). |

### Single-building vs portfolio decision matrix

| Target saving & horizon | `N = 1` (single building) | `N = 10` (screened) | `N = 30` (screened) | `N ≥ 100` (screened) |
|---|---|---|---|---|
| **~50% submeter cut** (e.g., NUS MMV) | **Feasible** if clean baseline + `100%` temp coverage (`+49–51%` vs `~22%` unscreened MDS) | Feasible | Feasible | Feasible |
| **15–20% whole-bldg, 1 yr / 56 d** | Marginal (`57–75%` power *if* clean-stable & `B` matched; ~`35–40%` pass screen) | Strong | Strong | Strong |
| **5–10% whole-bldg, 1 yr** | **Inconclusive** (`12–39%` power on clean NYC 1-yr; `25–41%` BDG2 `56d`) | **Feasible** (`91–100%` clean NYC 1-yr; `p90 ≈ 3–5%`) | Strong | Strong |
| **~3% whole-bldg, 3–4 yr** | **Invisible** (`3.8%` vs `32.5%` thr, below `5%` fs rate) | Underpowered (`8–9%`) | Underpowered (`13–26%`) | **Required (`N ≳ 100–300`)**, still needs matched controls & macro-shock check |
| **~2–5% residential heat pump settings visit, 1 yr** ([HEAPO](HEAPO.md), self-selected) | **Invisible** (`20.5–22.4%` one-sided threshold; 0/69 treated above it) | Underpowered (`5.8%` thr) | Single difference `3.1%` thr; paired `>4.4%` | Single difference `1.6–1.9%` thr at `N = 69–100` **but biased by a `+2.3–2.8%` pre-trend**; paired design `2.2%` MDS at `N ≈ 300` |

## 3. First test on real dated interventions (HEAPO, 20 Dec 2026)

[`HEAPO.md`](HEAPO.md) and [`heapo_mv.py`](heapo_mv.py) apply §2 end-to-end to the open HEAPO panel (Zenodo `15056919`, CC BY 4.0): 69 single-visit non-PV Zurich heat pump households with exact consultant-visit dates, against 661 non-PV same-utility controls evaluated on the identical dates. The test produced these step-by-step results:

- **Step 1 (shifted baseline) and step 4 (same-date controls) work as specified.** The raw before/after **+5.3%** includes a **+2.7%** macro shock that controls also show (2021–2024 energy-crisis years). The net **+2.1% [+0.9%, +5.2%]** is stable to `B = 28 d` (`+2.3%`), a 180-d report (`+2.2%`), same-station controls (`+1.7%`) and heating-share/use matching (`+2.0%`).
- **Step 2's commercial thresholds do not transfer.** Only `19.3%` of control and `11.6%` of treated residential windows pass, and the screened `p90` stays `19.4%`. A held-out re-calibration ([`heapo_screen.py`](heapo_screen.py)) chose **`|last28|` ≤ 15%** (half shift ≤ 5%, low-day rule kept). It keeps `42.4%` of held-out windows at `p90 18.7%` (vs `19.6%` / `19.0%`), but residential drift stays near 19% under any screen, and screened households still need step 4b.
- **Step 3 transfers.** Leave-one-weather-station-out split conformal covers `89.9–90.7%`, and treated pre-visit windows `92.7%`.
- **Step 6 understated what is needed.** The noise-only MDS at `N = 69` (`1.9%`) is smaller than the treated group's own pre-visit trend (`+2.8%`, `p = 0.021`). The paired post − pre change is `+0.9% [−3.7%, +3.7%]`, so the new step **4b** is required.
- **The 2022 study's pre-selection does not replicate.** Weigert et al. (2022) chose two rules in sample on 41 households: ground-source and above-median consumption. Out of sample both reverse sign: ground-source `+1.6%` vs air-source `+3.3%`, above-median `+1.2%` vs at/below `+3.8%` against same-class controls.

---

## Reproduction

```bash
python3 -B projects/building-energy/retrofit_mechanisms.py \
    --data-dir workspace/agy/swarm_building_energy/nyc_cache_v2
python3 -B projects/building-energy/retrofit_replication.py \
    --data-dir workspace/agy/swarm_building_energy/nyc_cache_v2
python3 -P projects/building-energy/heapo_mv.py --heapo-dir PATH/heapo_data   # §3, see HEAPO.md
```

Both run offline (deterministic seed `20261220`; verified byte-identical across repeat runs excluding elapsed time): `retrofit_mechanisms.py` in `~20 s`, `retrofit_replication.py` in `~8 s`.
