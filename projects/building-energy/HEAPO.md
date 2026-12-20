# Do heat pump optimization visits save electricity? The portfolio M&V spec on 69 dated visits

**P4 · First end-to-end test of [`PORTFOLIO_MV_SPEC.md`](PORTFOLIO_MV_SPEC.md) on real interventions with exact dates.** On the open HEAPO panel (Zurich canton, EKZ smart meters, 2018–2024), 69 heat pump households visited once by an energy consultant use **5.3%** less electricity in the year after the visit than the year before. Same-utility controls on the same dates fall **2.7%** (the 2021–2024 energy-crisis years), leaving a date-matched net saving of **+2.1% [95% CI +0.9%, +5.2%]**. That is significant (Wilcoxon `p = 0.0038`) and above the spec's own `N = 69` one-sided threshold of `1.9%`. **The visit cannot be credited with it.** The same estimator run on the *year before the visit* gives **+2.8% [+0.4%, +5.3%]** (`p = 0.021`): the households who booked were already cutting heating use relative to controls. The paired post-minus-pre change is **+0.9% [−3.7%, +3.7%]** (`p = 0.79`, `n = 39`), and a monthly event study finds no break at the visit (+0.8% [−2.5%, +4.0%]). The spec's checks (controls, buffers, conformal calibration, portfolio size) did not flag this. A pre-period placebo on the treated group itself did. Weigert et al.'s (2022) two pre-selection rules fail out of sample: ground-source and high-consumption households save *less* than the others here, not 15–24% more.

*AI check with an independent second pipeline ([`heapo_verify_monthly.py`](heapo_verify_monthly.py)). Not independent expert review, a causal evaluation or a measured emissions change.*

## Data

[HEAPO](https://doi.org/10.5281/zenodo.15056919) (Brudermueller, Fleisch, González Vayá & Staake 2025, v1, **CC BY 4.0**; [data paper](https://arxiv.org/abs/2503.16993)) covers 1,408 households with heat pumps. Of these, **214 `treatment`** households have an on-site optimization visit protocol with a visit date, and **1,194 `control`** households have none. Smart meter data run from 2018-11-03 to 2024-03-21 in UTC. Each protocol records what the consultant found and changed: heating curve, heating limit, night setback, DHW temperature and circulation pump. The consultant may change settings but does not retrofit.

- **Daily panel.** Daily `kWh_received_Total` comes from the provider's daily files, which are counter differences. Missing treated days are filled from complete (96/96) 15-minute UTC days. That gives 1,336 households with data (208 treated, 1,128 controls) and fills 137,280 treated days. A development check on 33,675 overlapping days found the daily and summed 15-minute values agree on the same UTC day (median |Δ| `0.34 kWh`, `r = 0.983`, vs `3.1–3.3 kWh` at ±1 day).
- **Visit dates.** The dataset's own `AffectsTimePoint = after visit` label starts on `Visit_Date + 1` in 140 of 157 single-visit households. The rest have data gaps at the switch.
- **Exclusions.** PV households are dropped (48 treated, 467 controls), identified by flag, returned energy or protocol, because import-only meters hide self-consumption. Three households with repeat visits are dropped. Windows must have ≥ 300 valid days in both the 360-day baseline and the 360-day report.
- **Weather.** Daily `HeatingDegree_SIA_daily` (SIA 12/20 °C) from each household's assigned station (8 stations).
- **Usable sample.** 69 single-visit non-PV households (visits 2020: 2, 2021: 16, 2022: 34, 2023: 17), against **661** non-PV controls (median 158 with a valid window on each visit date).

Weigert et al. ([2022](https://doi.org/10.1016/j.enpol.2022.113156), *Energy Policy* 169, 113156) studied the same utility's inspection service. They used monthly data on 41 treated households booked 2015–2020 and 256 controls from a *different* utility 51.6 km away. Their two-way FE estimate is **−53.53 kWh/month (90% CI −130.83 to +23.78; 642 kWh/yr, 5.3%)**, not significant. Out of 12 candidate criteria, they derived in sample that above-median baseline consumption (−152 kWh/month, `p = 0.097`; "1,805 kWh, 15.2%") and ground-source heat pumps (−239 kWh/month, `p = 0.015`; "23.5%") select high savers. HEAPO's visits are mostly from 2021–2023, so 67 of the 69 usable visits fall after Weigert's booking window.

## Results

Saving `x = 1 − Σy_report / Σŷ_report`, where `ŷ = a + b·HDD` is fitted by OLS on the baseline days. *Net* subtracts the median `x` of non-PV controls evaluated on the identical dates. CIs come from 2,000-draw household bootstraps of the median, and the rank `p` tests each treated household's percentile among same-date controls.

| Spec step | Check on HEAPO | Result |
|---|---|---|
| 1 · Baseline | 360 d → 360 d on the visit date (`B = 0`); `B = 28 d` shifted; 180-d report | **+2.1%** net `[+0.9%, +5.2%]` (two-level bootstrap `[+0.4%, +5.4%]`); `B = 28`: **+2.3%** (`n = 66`); 180-d: **+2.2%** (`n = 71`) |
| 2 · Stability screen | `\|half shift\| ≤ 5%`, `\|last28\| ≤ 5%`, no day `< 0.1×` median | **Does not transfer.** Only **19.3%** of 5,095 control windows and **8/69** treated pass, mostly failing the last-28 (`65.4%`) and half-shift (`51.6%`) rules (low-day `2.4%`). Screened placebo `p90` is still **19.4%** (vs `28.0%` unscreened). Screened treated `n = 7` is uninformative |
| 3 · Conformal | Leave-one-weather-station-out split conformal | **Replicates:** 90% two-sided coverage **89.9%** raw / **90.1%** LBO-normalized (stations `75–100%` / `87–100%`; screened `90.7%` / `90.2%`). 606 treated *pre-visit* placebo windows: **92.7%** covered, **1.2%** false-saving rate at the 1-sided 95% threshold |
| 4 · Controls | Same-date same-utility controls; same weather station; matched on heating share and baseline use | Raw before/after **+5.3%** vs controls **+2.7%** (macro shock); same station **+1.7%** (`n = 53`, `p = 0.049`); 40 nearest controls by heating share and log use **+2.0%** (`p = 0.014`) |
| 5 · Estimator | Median; `3×` QA + 5% trimmed mean | Median **+2.1%**, QA-trimmed **+2.7%** (0 records dropped) |
| 6 · Portfolio size | `p90 \|median net placebo\|` / one-sided 95% threshold | `N = 1`: **24.9% / 20.5%**; `N = 10`: `5.2% / 5.8%`; `N = 30`: `2.8% / 3.1%`; `N = 69`: **1.8% / 1.9%**; `N = 100`: `1.5% / 1.6%`. No treated window clears the single-household threshold (22.4% raw; 0.0% raw / 1.4% LBO-normalized) |
| 7 · Reporting | Season split, sensitivity, two- and one-sided `p` | Heating days **+3.3%** (`p = 0.0005`), non-heating **−2.1%** (`p = 0.094`); rank `p(>0) = 0.0082`, `p(2s) = 0.016`; Wilcoxon `p(2s) = 0.0038` |
| **New** · Pre-trend placebo | Same estimator on the year *before* the visit, netted the same way | **+2.8% [+0.4%, +5.3%]** (`n = 57`, `p = 0.021`); matched controls **+2.3%** (`p = 0.048`); heating days **+2.5%** (`p = 0.0047`); non-heating `−1.8%` (n.s.) |

### The pre-trend explains the apparent saving

| Paired households (`n = 39` with both years) | Median `[95% CI]` | Wilcoxon `p(2s)` |
|---|---:|---:|
| Post − pre, all same-date controls | **+0.9% [−3.7%, +3.7%]** | 0.79 |
| Post − pre, matched controls | +0.6% [−4.2%, +2.7%] | 0.84 |
| Post − pre, heating days | +0.5% [−3.6%, +4.7%] | 0.78 |
| Skip-year baseline `[v−721, v−361)` → report `[v+1, v+361)` | +7.7% [+4.3%, +10.8%] | 0.012 |

- **A trend, not a transient anomaly.** A one-off bad year before booking would make pre and post changes *negatively* correlated. Instead they correlate positively across households (Pearson `+0.73`, Spearman `+0.32`, 69% share a sign), while consecutive-year changes of controls do not (`−0.04` / `−0.01` over 513 pairs). The skip-year comparison (+7.7%) is roughly two years of the same differential decline.
- **The heating signature does not help.** Both the post saving and the pre-trend sit in heating days. A heating-specific post effect therefore cannot separate a heating-curve fix from an earlier heating-specific decline.
- **What the consultant changed.** Where the heating curve was changed, post **+4.6%** (`n = 43`, `p = 0.0033`) follows a pre-trend of **+3.9%** (`n = 35`, `p = 0.0063`), and the paired change is `+1.2% [−2.5%, +4.6%]` (`n = 26`). Any recorded setting change: post `+2.3%` (`n = 55`) vs none `+1.3%` (`n = 14`). No recorded attribute isolates the pre-trend in a development check: HP age ≤ 3 / 4–10 / > 10 y gives `−2.2% / +3.9% / +1.2%`, renovated vs not `+2.8% / +2.3%`, built after 2010 `+7.1%` (`n = 9`).
- **The trend-robust design widens the MDS 1.7–2.7×.** On control portfolios, `p90 |median|` of the paired difference is **4.4%** at `N = 39` (vs `2.7%` for a single year), `3.1%` at `N = 100` and `2.2%` at `N = 300` (vs `0.8%`). That rests on 513 pairs from the only 129 controls with three years of data, so treat it as rough.
- **Monthly event study ([`heapo_event.py`](heapo_event.py), 43 households).** Each household is modeled on its reference year `[v−720, v−360)`, the 24 thirty-day bins around the visit are netted against same-date controls, and the pooled regression is winsorized at ±25%. There is **no detectable break at the visit**: the level shift is **+0.8% saving [−2.5%, +4.0%]**. Over the 12 pre-visit bins, the median household's use already falls 0.2% per 30 days `[0.0%, 0.6%]`, about 2.4%/yr, matching the annual pre-trend. The median deviation from each household's own extrapolated pre-trend is +1.7% saving `[−3.4%, +5.3%]`. For heating-curve-changed households (`n = 27`) the level shift is +1.9% `[−2.1%, +6.0%]`. The unwinsorized pooled fit is outlier-driven (shift +3.8% `[−2.8%, +12.7%]`).
- **Independent pipeline.** [`heapo_verify_monthly.py`](heapo_verify_monthly.py) shares no code. It uses calendar months, preferring the provider's monthly files and then partial months with ≥ 20 valid days, fits `kWh = a·days + b·HDD` on 11–12 monthly points and nets against same-month controls. It reproduces the post saving (**+2.7%**, `n = 66`, `p = 0.0012`), finds a weaker pre-trend (`+1.1%`, `n = 53`, `p = 0.17`) and a non-significant paired change (`+1.4%`, `n = 35`, `p = 0.47`).

### Weigert et al. (2022) out of sample

| Claim (in-sample, 41 households) | HEAPO (out of sample, date-matched) |
|---|---|
| Model 1a: −53.53 kWh/month `[−130.83, +23.78]` (5.3%), n.s. | Same model on 808 non-PV households (156 treated, 19,977 months): **−28.95 kWh/month `[−59.42, +1.52]`** (`p = 0.118`; **−347 kWh/yr, −3.0%** of the treated pre-visit mean 964.1 kWh/month, vs Weigert's 959.8). HDD slope `1.07` vs `0.96`. With a 12-month pre-visit lead: lead **−20.1** (`p = 0.26`), post **−42.0** (`p = 0.11`) relative to earlier months |
| Ground-source HPs save 239 kWh/month more (`p = 0.015`; 23.5%) | **Reversed:** ground-source **+1.6%** `[−0.2%, +6.2%]` (`n = 29`) vs air-source **+3.3%** `[+0.6%, +5.7%]` (`n = 40`); FE interaction **+24.5 kWh/month** `[−20.7, +69.7]` (`p = 0.37`) |
| Above-median baseline use saves 152 kWh/month more (15.2%; "1,805 kWh") | **Reversed** against same-class same-date controls (removing regression to the mean): above-median **+1.2%** `[−1.4%, +4.9%]` (`n = 38`) vs at/below **+3.8%** `[+2.0%, +7.5%]` (`n = 30`). Controls alone "save" `+3.5%` above vs `+2.0%` below median, which is the regression-to-the-mean component |

Weigert et al. found the overall effect not significant, and HEAPO agrees in direction and order of magnitude (2–3%, ≤ 5%). The trend-robust paired interval (`≤ +3.7%`) lies below their 5.3% point estimate. The 15.2% and 23.5% pre-selected savings do not replicate, consistent with criteria picked from 12 candidates on 41 households.

### A re-calibrated residential stability screen

[`heapo_screen.py`](heapo_screen.py) splits the 661 non-PV controls 50/50 at random (seed `20261220`). It chooses screen thresholds on half A only and judges them on held-out half B, by this rule: among screens keeping ≥ 40% of half-A windows, take the lowest half-A `p90 |err|`.

| Screen (low-day rule kept) | Half B keep | Half B `p90 \|err\|` | Half B `\|err\| ≥ 10%` | 90% band from half A covers half B |
|---|---:|---:|---:|---:|
| None (unscreened) | 100% | 24.1% | 32.5% | — |
| Low-day rule only | 98.4% | 23.8% | 32.3% | 92.5% |
| Spec: `\|half shift\|` ≤ 5%, `\|last28\|` ≤ 5% | 19.6% | 19.0% | 25.4% | 90.2% |
| **Chosen on half A: `\|half shift\|` ≤ 5%, `\|last28\|` ≤ 15%** | **42.4%** | **18.7%** | 27.7% | 91.8% |

- **Relax only the last-28 rule for residential meters.** Loosening it from 5% to 15% doubles the pass rate at the same tail error. Across the whole half-A grid, no screen keeping ≥ 40% gets `p90` below 21%. Screening cuts residential `p90` by about a fifth (24.1% → 18.7%), versus about 40% on commercial BDG2 (19.9% → 11.9%): a residential drift floor stays near 19% whatever the screen.
- **Screening does not replace step 4b.** The 18 treated households whose year-before-visit baseline passes the chosen screen show post **+3.0% [+0.4%, +6.8%]** (`p = 0.010`). Their own pre-year change is still **+6.5% [+2.6%, +7.8%]** (`n = 12`, `p = 0.012`), and the paired change is `−2.4% [−4.2%, +1.7%]` (`p = 0.23`).
- **The low-day rule falls on heating-heavy homes, not data errors.** A day below 10% of the baseline median occurs in 35% of treated pre windows and 19% of post windows, against 2.4% of control windows. The panel has no exact-zero days. Dropping those windows *raises* the pre-trend to +3.9% (`n = 37`, `p = 0.009`), with post `+1.9%` (`n = 56`, `p = 0.007`).

## What this changes in the portfolio M&V spec

1. **Add a treated-group pre-period placebo (new step 4b).** Run the identical estimator on the year before the intervention, netted against the same controls. Report it and the paired post-minus-pre change. If the pre-placebo is significant, do not attribute the single-difference estimate to the intervention. Controls on the same dates removed a 2.7% macro shock but not the treated households' own +2.3–2.8% trend. Neither conformal coverage nor portfolio size can detect selection bias: at `N = 69` the bias exceeds the spec's own 1.9% threshold.
2. **The step 2 stability thresholds are commercial-building values.** On residential heat pump daily data they keep only 11.6–19.6% of windows. A held-out re-calibration (`|last28| ≤ 15%`) keeps 42.4% at the same `p90` (18.7%), but no screen brings residential drift near commercial levels.
3. **Step 3 transfers.** Leave-one-station-out split conformal keeps honest 90% coverage (89.9–90.7%), including on treated households' own pre-visit windows (92.7%).
4. **Step 6 must budget for bias as well as noise.** A 2–5% residential settings effect is invisible for one household (20.5–22.4% threshold). Proving one against selection trends needs the paired design: `N ≈ 300` for a ~2% effect (2.2% MDS), versus `N ≈ 70` for the trend-naive single difference.

## Limits

- Observational; visits are self-selected (customers book and partly pay). No randomization or encouragement design exists in HEAPO.
- 69 of 214 treated households survive the coverage, PV and single-visit rules. The paired design has 39 households. Most 2023 visits lack a full post year (data end 2024-03-21).
- Import-only meters, with PV households excluded. Only 4 treated windows have a separate heat pump meter, so heat-pump-only effects are untested.
- Controls are other EKZ heat pump customers without a protocol. Some may have optimized settings themselves.
- The linear SIA-HDD model may leave weather residue. Matching on baseline heating share and use does not remove the pre-trend (+2.3%), so it is not an artifact of heating share.

## Reproduce

1. Download `heapo_data.zip` from [Zenodo 15056919](https://zenodo.org/records/15056919/files/heapo_data.zip?download=1) (458,317,017 bytes; md5 `2b92b0d52487e1a733c35ee59860450d`, sha256 `9979e1e30be84d249fabd81b3b64e20d1704e96bbe53d6ef22103cad458c4419`; only CSV files).
2. Extract into an empty directory: `meta_data/`, `reports/`, `weather_data/`, `smart_meter_data/daily/`, `smart_meter_data/monthly/`, and `smart_meter_data/15min/` for at least the 214 treatment households (1.0 GB). The scripts read 15-minute files for treatment households only, so extracting all of `15min/` (5.2 GB) changes nothing.
3. Run:

```bash
python3 -P projects/building-energy/heapo_mv.py --heapo-dir PATH/heapo_data
python3 -P projects/building-energy/heapo_verify_monthly.py --heapo-dir PATH/heapo_data
python3 -P projects/building-energy/heapo_screen.py --heapo-dir PATH/heapo_data
python3 -P projects/building-energy/heapo_event.py --heapo-dir PATH/heapo_data
```

`-P` keeps the data and working directories off Python's import path. Needs numpy and scipy. Seed `20261220`. Runtime is about 40, 20, 35 and 35 s. Two runs of `heapo_mv.py` were byte-identical apart from the elapsed-time line, and two runs each of `heapo_screen.py` and `heapo_event.py` were byte-identical.

## Next

- Test the re-calibrated residential screen (`|half shift|` ≤ 5%, `|last28|` ≤ 15%) on a second residential panel, since it was chosen on HEAPO half A only.
- Re-run the paired design if HEAPO publishes post-2024 data or a second release, since more households would have three years.
- Find a heat pump or controls-optimization dataset with randomized or encouragement-based assignment. That design removes the selection trend that this one cannot.
