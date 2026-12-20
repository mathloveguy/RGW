# Commissioning Buffers and Real Multi-Building Retrofit M&V

**P4 · On the largest open multi-building documented-retrofit meter panel (`NYC DOB LL87` linked to `LL84` monthly bills across all 5 boroughs, `1,942` properties, `125,568` monthly rows), strict `Implemented` retrofits show null electricity savings (`−0.7%` to `−0.4%`, two-sided `p = 0.77–0.86`) and modest Multifamily dual-fuel (`Elec + Gas`) savings (`+3.0% [+0.7%, +5.0%]`, two-sided `p = 0.037`) that remain invisible at the single-building level (`3.8%` detected vs `32.5%` 95% conformal threshold) — overturning an earlier unverified headline (`+10.5%`, `p = 0.011`) that was inflated by mixing `Planned to be Implemented` ECMs with `Implemented` ECMs, non-metered oil/steam claims, and 100%-Manhattan controls. On BDG2 daily meters (`1,432` meters), matching a `14–28 d` pre-project commissioning buffer to early-start duration rescues `3.8–16.3×` of net detection power on truncated baselines (`4.0–20.3×` on shifted full-360-day baselines).**

This note extends [README.md](README.md) across two complementary public benchmarks, reproduced by [`retrofits.py`](retrofits.py):

1. **BDG2 commissioning-buffer design (`1,432` non-Lamb hourly/daily meters):** quantifies the accuracy-vs-rejection tradeoff of excluding `B ∈ {0, 14, 28, 42}` pre-project days before baseline stability screening and Leave-One-Site-Out (LOSO) LBO-normalized exact split-conformal intervals, decomposing the MDS penalty into blind drift-gap widening vs baseline truncation.
2. **Real multi-building documented retrofits (`NYC DOB LL87` linked to `LL84` monthly utility meters across all 5 boroughs, `1,942` properties: `427` strict `Implemented`, `74` `Planned to be Implemented`-only, `1,441` pure `Recommended`-only controls; `125,568` monthly rows across `2018–2021` & `2023–2025`, plus `NOAA` Central Park daily weather):** tests P4's annual drift floor, stability screens, synthetic controls, Leave-One-Property-Type-Out (LOPTO) exact conformal calibration, portfolio MDS, and real documented ECM outcomes against a proportional 5-borough × 6-year stratified control sample.

> **Open-data availability check (17 December 2026).** Public multi-building daily/hourly interval-meter datasets paired with documented whole-building 5–20% retrofits remain scarce: `LBNL-ETA/RMV2.0` provides M&V 2.0 modeling software without an open multi-building documented-retrofit interval-meter benchmark, public Zenodo/Figshare releases cover 1–2 buildings or unlabelled smart-meter panels, and NYC DCAS municipal retrofit records (`9cgq-8a58`, `876` rows across `42` BBLs, `FY24` submission only) lack project completion-year timestamps. Linking NYC DOB Local Law 87 energy audit filings (`au6c-jqvf`, `10,675` valid-BBL audits) to NYC LL84 monthly utility bills (`fvp3-gcb2`) and NOAA Central Park daily weather (`USW00094728`) provides an open multi-building monthly documented-retrofit panel with an audited control group.

> **Audit correction note (20 December 2026).** An independent AI audit uncovered and fixed three high-severity defects plus five medium/low defects in the initial 17 December draft: (1) substring matching `"impl" in status.lower()` misclassified `306` `"Planned to be Implemented"` ECMs (`80/516` LL87 BBLs, `74/501` matched properties) as `"Implemented"`; (2) lexicographical BBL slicing `[:200]` drew `100%` of controls (`1,171/1,171`) from Manhattan (borough `1`) rather than all 5 boroughs; (3) `2023` duplicate `(property_id, year, month)` rows were silently overwritten without coalescing/conflict exclusion; (4) `Elec + Gas` claims included oil/steam savings (`#4/#1` oil and diesel factors also refined to EPA/Portfolio Manager HHV standards); (5) Part 3 bootstrap previously extrapolated `N = 100` from `n = 29–34`; (6) `MWU p` was unlabeled one-sided, `2` cohorts were omitted, and `1A` truncated vs `1B` shifted labels were conflated; (7) split-conformal quantiles used `k` instead of `k − 1` (0-indexed) in Parts 1/2C/3; and (8) monthly `CV(RMSE)` lacked the `n − p = 9` DOF adjustment. All tables below reflect the corrected script and fresh 5-borough stratified fetch (`20 December 2026`).

---

## 1. Commissioning-Buffer Design on BDG2 (`1,432` daily meters, `360d → 56d`)

[`controls.py`](controls.py) showed that `bdg2`'s baseline stability screen creates a catch-22 when retrofits start ramping before the formal project date `s`: real projects are rejected at `40–100%` rates. Excluding `B` days immediately preceding `s` eliminates commissioning leakage into the stability screen, at the cost of a wider `(B + 10 d)` blind drift gap between baseline end `s − B` and report start `s + 10`. All conformal quantiles use the exact split-conformal order statistic `k = ceil((1 − α)(n + 1))` (`k − 1` 0-indexed).

### 1A. Full 11-date truncated-baseline sweep `[s − 360, s − B)`

| Buffer `B` | Baseline `L` | Screened `n` (`%` kept) | Med `\|err\|` | `p90 \|err\|` | `\|err\| ≥ 10%` | LOSO 90% cov (med HW) | 1-sided 95% false-save (med thr) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| `0 d` | `360 d` | `3,936` (`36.1%`) | `3.5%` | `11.7%` | `13.3%` | `90.0%` (`11.2%`) | `5.4%` (`12.7%`) |
| `14 d` | `346 d` | `4,027` (`37.1%`) | `3.8%` | `12.8%` | `15.6%` | `89.9%` (`12.5%`) | `5.1%` (`14.0%`) |
| `28 d` | `332 d` | `4,250` (`39.2%`) | `4.0%` | `13.7%` | `17.1%` | `89.9%` (`13.3%`) | `5.1%` (`15.4%`) |
| `42 d` | `318 d` | `4,327` (`40.2%`) | `4.2%` | `14.6%` | `19.5%` | `89.9%` (`14.5%`) | `5.1%` (`17.3%`) |

LOSO LBO-normalized exact split-conformal calibration remains honest across every buffer (`89.9–90.0%` two-sided coverage; `5.1–5.4%` one-sided false-saving rate), while the median one-sided 95% threshold widens from `12.7%` (`B = 0 d`) to `17.3%` (`B = 42 d`).

**Effective NET detection power `P(passes screen ∧ est > 1-sided 95% LOSO thr)`** — *conditioned on clean-stable windows with a valid LBO scale (`36.1–40.2%` of valid windows); `LBO` is held at its clean baseline value on surviving perturbed windows* (parentheses show screen rejection rate / matched paired attenuation on survivors):

| Cut | Early-start shape | `B = 0 d` | `B = 14 d` | `B = 28 d` | `B = 42 d` |
|---:|---|---:|---:|---:|---:|
| **10%** | Clean (no early start) | `40.4%` (`0.0% / +0.0%`) | `37.6%` (`0.0% / +0.0%`) | `32.6%` (`0.0% / +0.0%`) | `28.5%` (`0.0% / +0.0%`) |
| | Step cut, 14 d early | `20.9%` (`40.4% / −0.5%`) | **`37.6%`** (`0.0% / +0.0%`) | `32.6%` (`0.0% / +0.0%`) | `28.5%` (`0.0% / +0.0%`) |
| | Step cut, 28 d early | `1.3%` (`90.6% / −1.0%`) | `20.1%` (`40.1% / −0.4%`) | **`32.6%`** (`0.0% / +0.0%`) | `28.5%` (`0.0% / +0.0%`) |
| | Linear ramp, 14 d early | `32.5%` (`18.0% / −0.2%`) | **`37.6%`** (`0.0% / +0.0%`) | `32.6%` (`0.0% / +0.0%`) | `28.5%` (`0.0% / +0.0%`) |
| | Linear ramp, 28 d early | `20.5%` (`41.5% / −0.5%`) | **`34.4%`** (`7.8% / −0.1%`) | `32.6%` (`0.0% / +0.0%`) | `28.5%` (`0.0% / +0.0%`) |
| **15%** | Clean (no early start) | `61.1%` (`0.0% / +0.0%`) | `56.8%` (`0.0% / +0.0%`) | `51.9%` (`0.0% / +0.0%`) | `46.5%` (`0.0% / +0.0%`) |
| | Step cut, 14 d early | `14.8%` (`68.6% / −0.7%`) | **`56.8%`** (`0.0% / +0.0%`) | `51.9%` (`0.0% / +0.0%`) | `46.5%` (`0.0% / +0.0%`) |
| | Step cut, 28 d early | `0.0%` (`99.8% / −1.1%`) | `14.7%` (`67.9% / −0.6%`) | **`51.9%`** (`0.0% / +0.0%`) | `46.5%` (`0.0% / +0.0%`) |
| | Linear ramp, 14 d early | `41.5%` (`29.4% / −0.3%`) | **`56.8%`** (`0.0% / +0.0%`) | `51.9%` (`0.0% / +0.0%`) | `46.5%` (`0.0% / +0.0%`) |
| | Linear ramp, 28 d early | `13.5%` (`70.9% / −0.7%`) | `49.1%` (`12.6% / −0.2%`) | **`51.9%`** (`0.0% / +0.0%`) | `46.5%` (`0.0% / +0.0%`) |
| **20%** | Clean (no early start) | `74.8%` (`0.0% / +0.0%`) | `71.4%` (`0.0% / +0.0%`) | `66.7%` (`0.0% / +0.0%`) | `61.6%` (`0.0% / +0.0%`) |
| | Step cut, 14 d early | `5.5%` (`90.6% / −0.9%`) | **`71.4%`** (`0.0% / +0.0%`) | `66.7%` (`0.0% / +0.0%`) | `61.6%` (`0.0% / +0.0%`) |
| | Step cut, 28 d early | `0.0%` (`99.9% / −2.0%`) | `5.7%` (`89.8% / −0.8%`) | **`66.7%`** (`0.0% / +0.0%`) | `61.6%` (`0.0% / +0.0%`) |
| | Linear ramp, 14 d early | `40.9%` (`43.5% / −0.4%`) | **`71.4%`** (`0.0% / +0.0%`) | `66.7%` (`0.0% / +0.0%`) | `61.6%` (`0.0% / +0.0%`) |
| | Linear ramp, 28 d early | `4.1%` (`92.6% / −0.9%`) | `58.5%` (`17.6% / −0.2%`) | **`66.7%`** (`0.0% / +0.0%`) | `61.6%` (`0.0% / +0.0%`) |

- On truncated baselines (`1A`), matching `B` to commissioning duration rescues **3.8×** net detection power on `15%` early retrofits (`step14`: `14.8% → 56.8%`; `ramp28`: `13.5% → 51.9%`) and **13.0–16.3×** on `20%` retrofits (`step14`: `5.5% → 71.4%`; `ramp28`: `4.1% → 66.7%`), while lifting `step28` from `0.0% → 51.9% / 66.7%`.
- Over-padding to `B = 42 d` when commissioning is `≤ 28 d` strictly reduces net power (`−4.1` to `−5.4 pp` vs `B = 28 d`) with zero further rejection benefit.

### 1B. Mechanistic decomposition: shifted full-360d vs truncated baselines (`9` common dates, `s ≥ 402`)

| Buffer `B` | Truncated `[s−360, s−B)`: `L` / cov90 / fs95 / **medThr95** / `\|e\| ≥ 10%` (`n_scr`) | Shifted `[s−360−B, s−B)`: `L` / cov90 / fs95 / **medThr95** / `\|e\| ≥ 10%` (`n_scr`) |
|---:|---|---|
| `0 d` | `360 d` / `90.1%` / `5.5%` / **`13.1%`** / `13.9%` (`3,391`, `36.9%`) | `360 d` / `90.1%` / `5.5%` / **`13.1%`** / `13.9%` (`3,391`, `36.9%`) |
| `14 d` | `346 d` / `89.9%` / `5.2%` / **`14.4%`** / `16.5%` (`3,499`, `38.3%`) | `360 d` / `90.0%` / `5.3%` / **`14.1%`** / `15.8%` (`3,320`, `36.8%`) |
| `28 d` | `332 d` / `89.9%` / `5.1%` / **`15.9%`** / `18.0%` (`3,559`, `39.0%`) | `360 d` / `89.9%` / `5.0%` / **`15.4%`** / `17.4%` (`3,173`, `35.2%`) |
| `42 d` | `318 d` / `90.0%` / `5.1%` / **`17.5%`** / `20.3%` (`3,645`, `40.3%`) | `360 d` / `89.9%` / `4.9%` / **`16.4%`** / `18.8%` (`3,148`, `35.5%`) |

- Across `B = 0 → 42 d`, total MDS widening is **`+4.48 pp`** truncated vs **`+3.33 pp`** shifted: **`74%`** of the penalty comes from the wider `(B + 10 d)` blind drift gap where pre-project operational breaks escape the `last28` screen, and **`26%`** (`+1.15 pp`) comes from truncating the baseline below a full year.

**Net detection power on the `9` common dates, truncated / shifted** (same screen and exact LOSO rules; denominators are each configuration's own clean-stable windows with a valid LBO scale):

| Scenario | `B = 0 d` (trunc / shift) | `B = 14 d` (trunc / shift) | `B = 28 d` (trunc / shift) | `B = 42 d` (trunc / shift) |
|---|---:|---:|---:|---:|
| `clean_10` / `step14_10` / `step28_10` | `40.2%` / `20.8%` / `1.3%` | `37.1%/37.4%` · `37.1%/37.4%` · `20.0%/19.6%` | `31.3%/32.3%` (all 3) | `28.0%/30.3%` (all 3) |
| `ramp14_10` / `ramp28_10` | `32.4%` / `20.3%` | `37.1%/37.4%` · `34.0%/34.2%` | `31.3%/32.3%` (both) | `28.0%/30.3%` (both) |
| `clean_15` / `step14_15` / `step28_15` | `60.1%` / `14.3%` / `0.0%` | `55.9%/57.1%` · `55.9%/57.1%` · `14.4%/14.6%` | `50.5%/51.9%` (all 3) | `45.9%/49.9%` (all 3) |
| `ramp14_15` / `ramp28_15` | `41.2%` / `13.1%` | `55.9%/57.1%` · `48.6%/49.7%` | `50.5%/51.9%` (both) | `45.9%/49.9%` (both) |
| `clean_20` / `step14_20` / `step28_20` | `73.9%` / `4.5%` / `0.0%` | `70.3%/70.8%` · `70.3%/70.8%` · `5.1%/4.6%` | `65.6%/67.1%` (all 3) | `60.8%/64.7%` (all 3) |
| `ramp14_20` / `ramp28_20` | `40.6%` / `3.3%` | `70.3%/70.8%` · `58.0%/58.3%` | `65.6%/67.1%` (both) | `60.8%/64.7%` (both) |

- On shifted full-360-day baselines (`1B`), matching `B` to `14–28 d` rescues **`4.0×`** (`15%`: `step14` `14.3% → 57.1%`, `ramp28` `13.1% → 51.9%`) and **`15.7–20.3×`** (`20%`: `step14` `4.5% → 70.8%`, `ramp28` `3.3% → 67.1%`), and trims over-padding loss at `B = 42 d` by `+2.3` to `+4.0 pp` relative to truncating.
- **Design rule:** keep a **shifted full-360-day baseline `[s − 360 − B, s − B)`** rather than truncating, and match `B` to documented commissioning duration (`14–28 d`) rather than over-padding to `42 d`.

---

## 2. Independent Replication on NYC LL84 Monthly Utility Meters (`2018–2025`, 5 Boroughs)

From `10,675` valid-BBL NYC LL87 filings (`7,401` unique BBLs; exact `Measure Status` counts: `Recommended=32,683`, `Further Study Recommended=2,974`, `Implemented=981`, `Not Recommended=624`, `Planned to be Implemented=306`), we take **all `436` strict `Implemented` BBLs**, **all `80` `Planned to be Implemented`-only BBLs** (no `Implemented` filing), and a **deterministic proportional 5-borough × 6-year stratified sample of `1,500` pure `Recommended`-only controls** (`250` per filing year `2019–2024`, largest-remainder borough allocation, SHA-256 BBL ordering, strictly excluding any `Implemented` or `Planned` BBL).

Linking via `5zyy-y8am` (LL84 Annual, `$order` deterministic) to `fvp3-gcb2` (LL84 Monthly, `$order` deterministic) yields **`1,942 / 2,016` matched properties** (`427` strict `Implemented`, `74` `Planned-only`, `1,441` pure `Recommended`-only controls; `0` duplicate `property_id`s across BBLs) and **`125,568` monthly rows** across `2018–2021` & `2023–2025` paired with `2,922` complete daily `TMAX/TMIN` observations from NOAA Central Park (`USW00094728`, `0` missing days):

- **Borough distribution (`1=MN, 2=BX, 3=BK, 4=QN, 5=SI`):** `Implemented` `{1: 133, 2: 76, 3: 110, 4: 99, 5: 9}` (`31.1%` MN), `Planned-only` `{1: 37, 2: 12, 3: 13, 4: 12}` (`50.0%` MN), `Controls` `{1: 617, 2: 239, 3: 296, 4: 257, 5: 32}` (`42.8%` MN).
- **Mixed-package proration:** `42/816 (5.1%)` of `Implemented` packages and `26/266 (9.8%)` of `Planned` packages contain non-matching ECM statuses; package savings are prorated uniformly by `pk_match / len(statuses)`.

### Data-hygiene audit of public NYC LL84 monthly filings
1. **Electricity schema shift (`2020 → 2021`):** `electricity_use_kbtu` is populated in `2018–2020` and blank thereafter; `2021–2025` uses `electricity_use_grid_kbtu_ + electricity_use_onsite_renewables_kbtu_` (`0` rows populate both schemas; `192` rows have positive onsite renewables). Deduplicated monthly electricity coverage is `95.8–99.2%` in all years except `2023` (`82.1%`, gas `75.1%`).
2. **2023 duplicate `(property_id, year, month)` rows:** `420` duplicate keys (`420` extra rows, all in `2023`) are resolved by coalescing `Not Available` against populated values (`204` elec, `180` gas), taking the median when positive values agree within `≤ 1%`, and excluding conflicting `(property_id, year)` pairs (`> 1%` disagreement: `17` elec keys across `2` `(pid, yr)` pairs; `0` gas keys).
3. **Non-comparable fuel-oil & steam columns:** `fuel_oil_*_use_monthly_kbtu_` appears only in `2023–2025` (`2,081–2,439` rows/yr) and `district_steam_use_kbtu_` only in `2021` (`1,022` rows); calendar year `2022` is absent from `fvp3-gcb2`. Restricting to **Electricity Only** and **Metered Dual-Fuel (`Elec + Gas`, 12/12 positive months for each fuel in both years)** ensures apples-to-apples comparisons.
4. **Asymmetric pandemic occupancy shock (`2019 → 2020`):** Weather-adjusted control electricity dropped `+19.0%` in Offices (`n = 75`) and `+20.0%` in K-12 Schools (`n = 134`, followed by a `−17.8%` reopening rebound in `2020 → 2021`), whereas Multifamily was `+0.7%` citywide (`n = 564`) — hiding a sharp geographic split: **Manhattan `+7.6%` (`n = 242`) vs Outer boroughs `−3.1%` (`n = 322`)** — explaining why single-borough controls fail during asymmetric shocks. Post-COVID `2023 → 2024` and `2024 → 2025` control medians sit at `−0.1%` to `+2.8%`.
5. **Reporting-unit glitches (`0.14–0.68%` of screened controls):** Up to `7/1,034` (`0.68%`, `min = 0.043×`, `max = 84.4×`, `>3×: 2`, `<1/3×: 5`) screened control buildings exhibit extreme year-over-year jumps consistent with reporting-unit flips.

### 2A. Placebo drift floor, estimator comparison, and multi-year horizon decay (`Recommended`-only controls)

Monthly weather OLS fits `kBtu/day` on `[1, HDD60/day, CDD65/day]`; the monthly baseline stability screen uses **DOF-adjusted `CV(RMSE)` (`n = 12, p = 3`, matching `bdg2.py` / ASHRAE G14) `≤ 15%`** and `|Nov–Dec resid| ≤ 10%`. Across all `[2B]` control fits, `280` unscreened/LBO fits hit the `1e−6` positivity floor (`0/4,591` screened electricity fits; `0/3,036` screened `Elec+Gas` annual fits, `34` inside LBO folds).

| Fuel & Pair | Subset | Estimator | `n` | Med `\|err\|` | `p90 \|err\|` | `\|err\| ≥ 10%` |
|---|---|---|---:|---:|---:|---:|
| **Elec `2018→2019`** (1-yr) | Unscreened | Weather OLS / Same-pt peer | `815` | `3.2%` / `3.2%` | `12.2%` / `12.2%` | `14.6%` / `13.7%` |
| | Screened (`84.7%`) | Weather OLS / Same-pt peer / CV-Ridge SC | `690` | `2.8%` / `2.9%` / `3.1%` | **`10.1%`** / `9.6%` / `10.2%` | `10.1%` / `9.4%` / `10.4%` |
| **Elec `2023→2024`** (1-yr) | Unscreened | Weather OLS / Same-pt peer | `891` | `3.8%` / `3.8%` | `15.4%` / `14.7%` | `18.2%` / `18.2%` |
| | Screened (`80.1%`) | Weather OLS / Same-pt peer / CV-Ridge SC | `714` | `3.3%` / `3.2%` / `3.4%` | **`11.0%`** / `10.7%` / `12.2%` | `12.3%` / `11.8%` / `13.9%` |
| **Elec `2024→2025`** (1-yr) | Unscreened | Weather OLS / Same-pt peer | `1,225` | `3.7%` / `3.6%` | `15.1%` / `15.3%` | `17.8%` / `18.4%` |
| | Screened (`84.4%`) | Weather OLS / Same-pt peer / CV-Ridge SC | `1,034` | `3.2%` / `3.2%` / `3.6%` | **`11.2%`** / `11.3%` / `13.4%` | `11.7%` / `12.7%` / `16.3%` |
| **Elec `2023→2025`** (2-yr) | Unscreened | Weather OLS / Same-pt peer | `895` | `5.8%` / `5.5%` | `22.0%` / `22.6%` | `30.6%` / `29.7%` |
| | Screened (`80.0%`) | Weather OLS / Same-pt peer / CV-Ridge SC | `716` | `4.9%` / `4.8%` / `5.5%` | **`17.5%`** / `17.3%` / `20.5%` | `24.3%` / `23.2%` / `27.9%` |
| **Elec `2021→2024`** (3-yr) | Unscreened | Weather OLS / Same-pt peer | `976` | `8.6%` / `7.5%` | `34.1%` / `33.1%` | `44.2%` / `40.7%` |
| | Screened (`73.3%`) | Weather OLS / Same-pt peer | `715` | `7.3%` / `5.9%` | **`24.8%`** / `25.0%` | `37.6%` / `31.9%` |
| **Elec `2021→2025`** (4-yr) | Unscreened | Weather OLS / Same-pt peer | `986` | `9.8%` / `8.4%` | `36.2%` / `34.6%` | `48.9%` / `44.4%` |
| | Screened (`73.2%`) | Weather OLS / Same-pt peer | `722` | `8.6%` / `7.1%` | **`29.2%`** / `27.3%` | `43.2%` / `36.6%` |
| **Elec+Gas `2018→2019`** (1-yr) | Screened (`63.1%`) | Weather OLS / Same-pt peer | `444` | `3.9%` / `3.4%` | **`15.3%`** / `14.4%` | `16.2%` / `16.0%` |
| **Elec+Gas `2023→2024`** (1-yr) | Screened (`64.9%`) | Weather OLS / Same-pt peer | `457` | `3.7%` / `3.8%` | **`12.6%`** / `13.5%` | `15.8%` / `14.9%` |
| **Elec+Gas `2024→2025`** (1-yr) | Screened (`66.8%`) | Weather OLS / Same-pt peer | `701` | `4.6%` / `3.9%` | **`18.0%`** / `17.7%` | `19.3%` / `18.7%` |
| **Elec+Gas `2023→2025`** (2-yr) | Screened (`65.4%`) | Weather OLS / Same-pt peer | `468` | `7.2%` / `6.2%` | **`24.0%`** / `23.3%` | `37.8%` / `33.5%` |
| **Elec+Gas `2021→2024`** (3-yr) | Screened (`58.8%`) | Weather OLS / Same-pt peer | `477` | `7.6%` / `6.7%` | **`41.3%`** / `40.2%` | `38.8%` / `36.1%` |
| **Elec+Gas `2021→2025`** (4-yr) | Screened (`58.9%`) | Weather OLS / Same-pt peer | `489` | `10.0%` / `8.7%` | **`48.3%`** / `45.2%` | `49.5%` / `44.0%` |

*(Unscreened dual-fuel rows printed by `retrofits.py`: `p90 |err|` `22.8%` [`2018→2019`], `27.0%` [`2023→2024`], `26.1%` [`2024→2025`], `36.4%` [`2023→2025`], `43.7%` [`2021→2024`], `53.6%` [`2021→2025`].)*

- **Cross-dataset replication of P4's `~10–12%` annual drift floor:** 5-borough screened 1-year electricity controls land at `p90 |err|` **`10.1–11.2%`** (`10.1–12.3%` beyond `10%`), closely matching BDG2 `360d → 360d` (`controls.py`: `11.9%`, `13.8%` beyond `10%`). Again, monthly `CV-Ridge` synthetic controls add peer drift (`10.2–13.4%` at 1-yr; `20.5%` at 2-yr) and fail to beat Weather OLS or same-type peer medians.
- **Multi-year drift grows steeply:** screened electricity `p90 |err|` rises from `10.1–11.2%` (1-yr) to **`17.5%`** (2-yr), **`24.8%`** (3-yr), and **`29.2%`** (4-yr); dual-fuel rises to **`48.3%`** at 4 years.

### 2B. LOPTO Exact Conformal Calibration & Portfolio MDS (`N = 1, 10, 30, 100`)

| Pair | `n` | Method | Two-sided 90% cov | Med HW90 | One-sided 95% fs | Med Thr95 |
|---|---:|---|---:|---:|---:|---:|
| `2018→2019` | `690` | LBO-norm / Unnorm | `90.3%` / `91.6%` | `10.5%` / `14.1%` | `6.7%` / `3.9%` | `9.9%` / `13.9%` |
| `2023→2024` | `714` | LBO-norm / Unnorm | `91.3%` / `90.9%` | `15.6%` / `14.4%` | `3.2%` / `4.8%` | `17.8%` / `14.5%` |
| `2024→2025` | `1,034` | LBO-norm / Unnorm | `92.6%` / `92.0%` | `17.2%` / `17.0%` | `3.5%` / `4.1%` | `16.5%` / `19.5%` |
| `2023→2025` | `716` | LBO-norm / Unnorm | `91.5%` / `91.8%` | `26.5%` / `28.2%` | `4.9%` / `4.3%` | `26.7%` / `29.9%` |

- **Portfolio scaling & heavy-tail unit-flip fragility (`2024→2025`, `n = 1,034` screened controls, `4,000` draws):**
  - **Raw equal-weighted mean of ratios (`1 − mean(y₁/ŷ₁)`):** a single `84.4×` outlier (`0.10%` of properties, appearing in `1 − (1 − 1/1034)^100 ≈ 9.2%` of `N = 100` draws) leaves `p90 |err| = 4.9%` just below the 10% tail cutoff, yet blows up **`p95 |err|` to `82.9%`** (while `1s95 = 2.3%`). *(In the smaller Manhattan-only cache, `1/885` crossed the 10% cutoff and blew up `p90` to `81.5%`.)*
  - **`3×` QA-cleaned equal-weighted mean of ratios (`7` outliers dropped):** restores clean scaling — `N = 100`: `p90 = 2.1%`, `p95 = 2.6%`, `1s95 = 1.9%` (`N = 1/10/30` `1s95`: `11.6% / 4.8% / 2.9%`).
  - **Raw robust portfolio median (zero post-filtering):** immune to unit flips — `N = 100`: `p90 = 1.5%`, `p95 = 1.7%`, `1s95 = 1.7%` (`1.7–2.0%` across all three 1-year pairs; `N = 1/10/30` `1s95` on `2024→2025`: `12.7% / 3.7% / 2.5%`).
- **Synthetic 1-year uniform retrofit power on `2024→2025` screened controls (`n = 1,034`, robust median, 1-sided 95%):**
  - `5%` cut: `11.8%` (`N = 1`, thr `10.7%`) → `91.2%` (`N = 10`, `2.9%`) → `100.0%` (`N = 30`, `1.8%`) → `100.0%` (`N = 100`, `0.8%`).
  - `10%` cut: `39.4%` (`N = 1`) → `100.0%` (`N = 10`) → `100.0%` (`N = 30`).
  - `15%` cut: `81.8%` (`N = 1`) → `100.0%` (`N = 10`).

---

## 3. Real Documented NYC LL87 ECMs vs 5-Borough Pure `Recommended`-Only Controls

We strictly separate **427 `Implemented` properties** (`elec_claim > 0`: `192`, `gas_claim > 0`: `202`, `other_fuel > 0`: `101`, `any_claim > 0`: `388`; top categories: Boiler Plant `139`, Chilled/Hot Water & Steam Distribution `95`, Lighting `76`, HVAC `68`, Control Systems `63`, Service Hot Water `51`) from **74 `Planned to be Implemented`-only properties** (`elec_claim > 0`: `47`, `gas_claim > 0`: `22`, `other_fuel > 0`: `18`, `any_claim > 0`: `65`; top categories: Lighting `20`, HVAC `19`, Boiler Plant `14`, Control Systems `14`, Other `12`, Service Hot Water `8`). Engineering claims are matched strictly to the metered fuel (`elec` only for `elec`; `elec + gas` only for `eg`, excluding oil and district steam). Bootstrap portfolio power (`4,000` draws) is shown **only where `N ≤ min(n_i, n_c)`** (`—` otherwise; zero extrapolation past `n_i`).

### 3A. Strict `Implemented` ECMs (all 14 cohorts)

| Cohort (mode, window, filter) | `n_i / n_c` | Med clm | Med DiD `[95% CI]` | `p(>0)` | `p(2s)` | `N=1 (thr95)` / LBO | `P10` (`1s/DiD`) | `P30` (`1s/DiD`) | `P100` (`1s/DiD`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ALL Elec 21→24 Sub22–24` | `135 / 976` | any | `−0.7% [−2.1%, +1.8%]` | `0.43` | `0.86` | `7.4% (27.4%)` / `5.9%` | `6% / 6%` | `5% / 4%` | `4% / 4%` |
| `ALL Elec 21→24 Sub22–24 clm 5–50%` | `24 / 976` | `15.3%` | `−2.2% [−8.0%, +3.3%]` | `0.77` | `0.46` | `4.2% (27.4%)` / `0.0%` | `5% / 5%` | `— / —` | `— / —` |
| `ALL Elec 21→25 Sub22–24` | `138 / 986` | any | `−0.4% [−2.8%, +1.0%]` | `0.38` | `0.77` | `5.8% (29.7%)` / `4.3%` | `8% / 6%` | `3% / 4%` | `1% / 2%` |
| `ALL Elec 21→25 Sub22–24 clm 5–50%` | `25 / 986` | `15.4%` | `−4.0% [−12.3%, +7.6%]` | `0.69` | `0.63` | `4.0% (29.7%)` / `0.0%` | `12% / 7%` | `— / —` | `— / —` |
| `ALL Elec 23→25 Sub24` | `20 / 895` | any | `−1.2% [−6.4%, +7.2%]` | `0.52` | `0.96` | `15.0% (21.8%)` / `15.0%` | `16% / 11%` | `— / —` | `— / —` |
| `ALL Elec 23→25 Sub24 SCR` | `17 / 716` | any | `+1.0% [−5.4%, +8.0%]` | `0.20` | `0.40` | `17.6% (17.4%)` / `11.8%` | `29% / 19%` | `— / —` | `— / —` |
| `ALL E+G 21→25 Sub22–24` | `114 / 830` | `2.0%` | `+2.5% [−0.9%, +4.5%]` | `0.075` | `0.15` | `4.4% (33.5%)` / `6.1%` | `7% / 7%` | `16% / 12%` | `45% / 25%` |
| `ALL E+G 21→25 Sub22–24 clm 5–50%` | `23 / 830` | `11.1%` | `−1.8% [−7.4%, +11.7%]` | `0.32` | `0.64` | `0.0% (33.5%)` / `13.0%` | `25% / 12%` | `— / —` | `— / —` |
| `MF Elec 21→24 Sub22–24` | `80 / 630` | any | `−1.1% [−2.4%, +1.1%]` | `0.82` | `0.36` | `3.8% (22.3%)` / `5.0%` | `1% / 2%` | `1% / 2%` | `— / —` |
| `MF Elec 21→24 Sub22–24 SCR` | `74 / 558` | any | `−1.4% [−3.1%, +0.8%]` | `0.90` | `0.20` | `1.4% (21.7%)` / `4.1%` | `1% / 2%` | `1% / 1%` | `— / —` |
| `MF Elec 21→25 Sub22–24` | `80 / 637` | any | `−1.1% [−4.0%, +0.6%]` | `0.83` | `0.34` | `3.8% (24.0%)` / `3.8%` | `3% / 3%` | `0% / 0%` | `— / —` |
| **`MF E+G 21→25 Sub22–24`** | `78 / 599` | `2.0%` | **`+3.0% [+0.7%, +5.0%]`** | **`0.018`** | **`0.037`** | **`3.8% (32.5%)`** / `7.7%` | `8% / 9%` | `26% / 13%` | `— / —` |
| `MF E+G 21→25 Sub22–24 SCR` | `61 / 412` | `2.4%` | `+2.5% [+0.3%, +4.3%]` | `0.10` | `0.20` | `3.3% (28.1%)` / `4.9%` | `4% / 7%` | `22% / 13%` | `— / —` |
| *`ALL Elec 18→21 Sub19–21 (COVID!)`* | `158 / 808` | `0.2%` | `+0.8% [−1.9%, +2.7%]` | `0.27` | `0.54` | `5.7% (26.1%)` / `3.2%` | `9% / 8%` | `8% / 7%` | `11% / 8%` |

### 3B. Separate Group: `Planned to be Implemented`-Only (no `Implemented` filing; timing check)

| Cohort (mode, window, filter) | `n_i / n_c` | Med clm | Med DiD `[95% CI]` | `p(>0)` | `p(2s)` | `N=1 (thr95)` / LBO | `P10` (`1s/DiD`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `ALL Elec 21→24 Sub22–24 (plan)` | `28 / 976` | `1.9%` | `+3.8% [−0.0%, +9.9%]` | `0.066` | `0.13` | `7.1% (27.4%)` / `14.3%` | `31% / 20%` |
| `ALL Elec 21→25 Sub22–24 (plan)` | `29 / 986` | `1.4%` | **`+6.0% [+0.4%, +13.7%]`** | **`0.0051`** | **`0.010`** | `17.2% (29.7%)` / `10.3%` | `47% / 26%` |
| `ALL E+G 21→25 Sub22–24 (plan)` | `21 / 830` | `2.9%` | **`+11.3% [+0.7%, +15.0%]`** | **`0.010`** | **`0.020`** | `9.5% (33.5%)` / `9.5%` | `72% / 32%` |
| `MF E+G 21→25 Sub22–24 (plan)` | `15 / 599` | `2.5%` | `+11.3% [−2.5%, +15.0%]` | `0.012` | `0.024` | `6.7% (32.5%)` / `13.3%` | `74% / 40%` |
| *`ALL Elec 18→21 Sub19–21 (COVID)`* | `21 / 808` | `0.3%` | `−0.5% [−4.2%, +3.9%]` | `0.61` | `0.79` | `9.5% (26.1%)` / `4.8%` | `3% / 3%` |

*(Note: `P30` and `P100` are `— / —` for all `3B` rows since `n_i = 15–29 < 30`.)*

### 3C. Borough-and-Property-Type Peer Sensitivity (Strict `Implemented`; fallback to `ptype` if `< 5`)

| Cohort (mode, window, filter) | `n_i / n_c` | Med clm | Med DiD `[95% CI]` | `p(>0)` | `p(2s)` | `N=1 (thr95)` / LBO | `P10` / `P30` / `P100` (`1s/DiD`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `ALL Elec 21→24 Sub22–24` | `135 / 976` | any | `−0.5% [−2.2%, +1.8%]` | `0.39` | `0.78` | `8.9% (29.3%)` / `6.7%` | `7%/6%` · `5%/5%` · `3%/4%` |
| `ALL Elec 21→25 Sub22–24` | `138 / 986` | any | `−0.5% [−3.6%, +1.3%]` | `0.49` | `0.98` | `5.8% (30.0%)` / `4.3%` | `6%/5%` · `2%/3%` · `1%/2%` |
| `ALL E+G 21→25 Sub22–24` | `114 / 830` | `2.0%` | `+2.6% [−0.1%, +4.9%]` | `0.083` | `0.17` | `4.4% (34.4%)` / `6.1%` | `8%/6%` · `14%/12%` · `52%/30%` |
| `ALL E+G 21→25 clm 5–50%` | `23 / 830` | `11.1%` | `+0.0% [−7.6%, +10.7%]` | `0.32` | `0.63` | `0.0% (34.4%)` / `13.0%` | `23%/10%` · `—` · `—` |
| **`MF E+G 21→25 Sub22–24`** | `78 / 599` | `2.0%` | **`+3.1% [+0.5%, +5.4%]`** | **`0.021`** | **`0.043`** | `3.8% (31.1%)` / `7.7%` | `8%/9%` · `30%/16%` · `—` |
| `MF E+G 21→25 Sub22–24 (MN)` | `31 / 261` | `0.6%` | `+4.8% [+2.5%, +7.1%]` | `0.013` | `0.025` | `9.7% (35.5%)` / `9.7%` | `15%/12%` · `54%/26%` · `—` |
| *`ALL Elec 18→21 Sub19–21 (COVID)`* | `158 / 808` | `0.2%` | `+1.7% [−1.0%, +3.5%]` | `0.027` | `0.054` | `7.6% (25.6%)` / `4.4%` | `19%/13%` · `24%/20%` · `56%/26%` |

### Key findings on real retrofits (post-audit)
1. **Strict `Implemented` LL87 ECMs yield zero detectable electricity savings and modest Multifamily dual-fuel savings — which single-building M&V completely misses.** Across all post-COVID strict `Implemented` electricity cohorts (`n = 17–138`), peer-adjusted median savings are statistically indistinguishable from zero (`−4.0%` to `+1.0%`, `p(2s) = 0.20–0.96`), including the `5–50%` electricity-claiming subset (`n = 24–25`, median claim `15.3–15.4%`, realized `−2.2%` to `−4.0%`). On dual-fuel `Elec + Gas`, `ALL E+G 21→25 clm 5–50%` (`n = 23`, median claim `11.1%`) drops to **`−1.8% [−7.4%, +11.7%]` (`p(2s) = 0.64`)**, overturning the pre-audit `+10.5%` headline. Only **Multifamily dual-fuel (`MF E+G 21→25`, `n = 78`, median claim `2.0%`)** shows a consistent positive shift: **`+3.0% [+0.7%, +5.0%]`** (`p(>0) = 0.018`, `p(2s) = 0.037`; confirmed by `(boro, ptype)` `+3.1%, p(2s) = 0.043` and Manhattan-only `n = 31, +4.8%, p(2s) = 0.025`), consistent with boiler/distribution ECMs dominating strict `Implemented` filings (`139` boiler, `95` distribution vs `76` lighting) — yet single-building conformal detection is only **`3.8%`** (`thr = 32.5%`; `7.7%` LBO), at/below the `5%` false-saving rate.
2. **Why `Planned to be Implemented` (`3B`) shows far larger drops (`+6.0%` to `+11.3%`) — timing attenuation *and* self-selection:** Separating the `74` `Planned-only` properties reveals large peer-adjusted drops across all post-COVID `21→25` cohorts (`ALL Elec`: `+6.0%`, `p(2s) = 0.010`; `ALL E+G`: `+11.3%`, `p(2s) = 0.020`; `MF E+G`: `+11.3%`, `p(2s) = 0.024`). Two non-mutually-exclusive mechanisms fit this: (a) ECMs already marked `Implemented` on `2022–2024` submissions may have been installed *before* end-2021 (baking savings into the `2021` baseline), whereas `Planned` ECMs had not yet been installed at audit time; and (b) observed `+11.3%` drops exceed the LL87 engineering claim (`2.5–2.9%`) by `~4×`, indicating likely co-occurring capital/operational changes or self-selection in this small (`n = 15–29`) cohort rather than pure isolated ECM effects.
3. **Removing 100%-Manhattan control bias reverses the COVID artifact:** The pre-audit `−5.6%` (`p(2s) = 1.9e−5`) `18→21` COVID penalty disappears under 5-borough stratified controls (`+0.8% [−1.9%, +2.7%]`, `p(2s) = 0.54` in `3A`; `+1.7% [−1.0%, +3.5%]`, `p(2s) = 0.054` in `3C`), reflecting the `+7.6%` Manhattan vs `−3.1%` outer-borough Multifamily divergence in `2019→2020`.
4. **Honest portfolio-scale implications:** Combining Part 2's synthetic power (`2024→2025` `n = 1,034` screened controls: `91.2%` power at `N = 10`, `100.0%` at `N = 30` for a clean 1-year `5%` uniform cut) with Part 3's noisy 4-year real cohorts (`MF E+G 21→25`, `n = 78`, `+3.0%` realized → `26%` `1s` / `13%` `DiD` power at `N = 30`) confirms that **a `+3%` 4-year retrofit signal needs `N ≳ 100–300` buildings**, whereas **single-building verification (`N = 1`) fails even on genuine `5–15%` retrofits** (`11.8–81.8%` on clean 1-yr synthetic cuts; `0.0–17.6%` on real 2–4-yr LL87 cohorts).

---

## Limitations & Epistemic Scope

- **AI empirical check, not causal program evaluation or verified avoided emissions:** LL87 `Implemented` and `Planned` vs `Recommended`-only status is observational (self-selected compliance, capital budgets, and unrecorded renovations), not randomized. Realized meter drops reflect weather- and peer-adjusted changes on public utility records, not independently verified causal savings, expert review, or avoided GHG emissions.
- **Timing blur and missing fuels in LL87/LL84:** LL87 records audit `Submission Date` and `Level 2 Audit Completion Date`, not exact ECM commissioning month. Heating-oil and district-steam columns cannot be compared consistently across `2018–2025`, so `mode="eg"` covers only metered `Elec + Gas` (matching claims strictly to `Elec + Gas`).
- **Monthly vs daily cadence:** NYC LL84 bills are monthly (`12` observations/yr), so commissioning buffers `B = 14–42 d` are evaluated on BDG2's daily meters (`1,432` meters), while real documented retrofits are evaluated on NYC's multi-year monthly panel (`1,942` properties). A public multi-building daily/hourly interval-meter panel with exact ECM completion dates remains an open data gap.
- **Multiple comparisons:** Table `3A/3B/3C` evaluates several correlated windows and subsets without family-wise correction; interpret borderline `p ≈ 0.02–0.08` values conservatively.

---

## Sources, Licenses & Reproduction

- **BDG2 (`1,432` non-Lamb meters, CC BY-SA 4.0):** [Building Data Genome Project 2](https://github.com/buds-lab/building-data-genome-project-2) ([Miller et al. 2020](https://doi.org/10.1038/s41597-020-00712-x)); SHA-256 verified by [`bdg2.py`](bdg2.py).
- **NYC DOB Local Law 87 Energy Audit Data (`au6c-jqvf`, `LL87_2019-2024.xlsx`, SHA-256 `f3885968…533c9f2`, accessed 17 December 2026; NYC Open Data / NYC.gov Terms of Use, provided as-is):** [NYC Open Data LL87 Download](https://data.cityofnewyork.us/api/views/au6c-jqvf/files/e36e9138-0b7e-4e09-89fe-6a6c7c4e9e16?download=true).
- **NYC DOB Local Law 84 Annual Benchmarking (`5zyy-y8am`, 5-borough stratified fetch 20 December 2026; NYC Open Data):** [NYC Open Data `5zyy-y8am`](https://data.cityofnewyork.us/resource/5zyy-y8am.json).
- **NYC DOB Local Law 84 Monthly Energy Data (`fvp3-gcb2`, 5-borough stratified fetch 20 December 2026; NYC Open Data):** [NYC Open Data `fvp3-gcb2`](https://data.cityofnewyork.us/resource/fvp3-gcb2.json).
- **NOAA NCEI GHCN-D Daily Summaries — Central Park `USW00094728` (`2018–2025`, SHA-256 `7f4d606d…72981f4`, accessed 17 December 2026; U.S. Government public domain / CC0-aligned):** [NOAA NCEI Data Service](https://www.ncei.noaa.gov/access/services/data/v1?dataset=daily-summaries&stations=USW00094728&startDate=2018-01-01&endDate=2025-12-31&dataTypes=TMAX,TMIN&units=standard&format=json).
- **Fuel heat-content factors (HHV, kBtu/gal or kBtu/Mlb):** U.S. EPA GHG Emission Factors Hub (`#1 = 139`, `#2/diesel = 138`, `#4 = 146`, `#5 = 140`, `#6 = 150` kBtu/gal) and ENERGY STAR Portfolio Manager Thermal Energy Conversions (`district steam = 1,194` kBtu/Mlb, `natural gas = 100` kBtu/therm, `electricity = 3.412` kBtu/kWh).

Reproduce all tables (add `--fetch` on first run to download public NYC and NOAA files into `NYC_CACHE_DIR`; `--bdg2-dir` and `--data-dir` may also be passed independently; prints aggregate statistics only, zero building IDs/names/addresses/BBLs):

```bash
python3 -B projects/building-energy/retrofits.py --bdg2-dir BDG2_DIR --data-dir NYC_CACHE_DIR [--fetch]
```
