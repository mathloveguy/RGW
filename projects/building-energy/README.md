# Did a change in building operations save energy?

**P4 · A false date produces 30.8% apparent savings after weather and weekday matching.** Only seven days of effective overlap remain on each side. A regression on the same windows estimates a 24.1% increase. Both estimates come from before the simulated project. A short comparison like this is inconclusive.

## What changed when we moved the date?

The two [EEmeter simulated electricity samples](https://eemeter.readthedocs.io/basics.html) have the same nominal annual change from 10,000 to 9,000 kWh. We excluded the metadata's project window of 26 December 2016 through 4 January 2017 inclusive. The annual target is approximate. It need not hold in a particular season or weather year.

| Meter and start of excluded window | Days each side | Simple change | Matched weight per side | Matched saving | Weather regression |
|---|---:|---:|---:|---:|---:|
| Cooling only, 17 Oct placebo | 56 | +78.9% | 7 | +30.8% | −24.1% |
| Cooling only, 26 Dec project | 56 | +13.5% | 22 | +7.0% | +4.4% |
| Cooling only, 26 Dec project | 364 | +11.0% | 272 | +4.0% | +6.2% |
| Heating and cooling, 19 Sep placebo | 56 | +45.9% | 9 | +1.9% | +42.4% |
| Heating and cooling, 26 Dec project | 56 | +10.0% | 22 | +17.9% | +11.0% |
| Heating and cooling, 26 Dec project | 364 | +12.8% | 272 | +10.0% | +9.9% |

Positive means less electricity. Each placebo shown is the largest false saving for one of the two adjusted methods across the ten dates per sample. The script prints every date, including negative and unidentifiable estimates. Adjacent windows overlap. These are stress tests, so the counts cannot estimate a false-positive rate.

- **Boundary.** Treat each series as one whole-facility electricity meter. [FEMP M&V Guidelines 5.0, §§4.4.1–2](https://www.energy.gov/sites/default/files/2024-10/mv_guide_5_0.pdf#page=37) explain why weather, occupancy and unrelated changes matter. Weekday and hours per local day proxy for service here. No occupancy, comfort or other fuel measurements are available.
- **Dates.** Compare complete windows immediately before and after each ten-day exclusion. The first placebo is 70 days before the project. Step back four weeks at a time while both windows fit inside the pre-project data.
- **Matching.** Group by weekday, 23/24/25-hour day and mean temperature in 5 °F bands starting at multiples of five. Weight each side's group mean kWh by the smaller group count. Savings equal one minus the ratio of weighted post to pre totals. The October placebo still has 84.2 versus 65.0 cooling degree-hours per matched day. Equal daily temperature bands can hide different cooling loads.
- **Regression.** Fit daily kWh on an intercept, hourly degrees above 65 °F summed by day and, for the mixed meter, degrees below 60 °F. Balance points come from sample metadata. Use all pre-window days, then compare actual post use with its prediction. Missing rank or nonpositive predictions give no estimate. The script flags days exceeding either pre-window degree-hour maximum. In the September placebo, 39 of 56 post days exceed the previous heating maximum. The 42.4% estimate relies heavily on extrapolation.

## Reproduce

Download the [EEmeter 3.1.1 wheel](https://pypi.org/project/eemeter/3.1.1/#files) and run [`python3 projects/building-energy/placebo.py PATH_TO_WHEEL`](placebo.py). The script validates the published SHA-256 and reads the daily meters, hourly temperatures and metadata as data files. No package installation is needed. These estimators are local implementations. This exercise does not evaluate EEmeter's own savings algorithm.

## Can a weather coverage rule catch a false saving?

**A false 11.1% gas saving survived even 100% coverage.** Before reading the two daily gas series we chose a minimum of 90% of post days and 90% of post heating degree-hours within the pre-period daily range. A zero heat total passes the second condition. Fit daily therms on an intercept and degree-hours below 60 °F for the heating meter, or an intercept alone for the weather-independent control. Keep all days in the estimate. Require full rank and positive predictions.

| Simulated gas meter | Placebos passing out of 10 | Largest absolute error among passes | Project, 56 days | Project, 364 days |
|---|---:|---:|---:|---:|
| Heating plus base load | 3 | 11.1% | +11.5% | +9.2% |
| Base load alone | 10 | 5.3% | +14.6% | +10.4% |

Both have nominal annual savings of 10%. At the 30 May 2016 heating placebo, days with zero heating degree-hours rose from 8 of 56 to 52 of 56. The fitted intercept dominated the 41.99 therm prediction. Actual use was 37.31 therm. All post-period degree-hour values were inside the training range but clustered at one end. Raising the coverage threshold to 100% would still accept this estimate.

Run [`python3 projects/building-energy/gas.py PATH_TO_WHEEL`](gas.py) with the same wheel and dates. The two gas series were held out. They share the electricity samples’ weather. The screen uses an analyst-selected threshold and the simulated control needs no weather screen. These tests cannot establish service levels in a real building.

## How large are placebo changes in real buildings?

**Across 1,395 real electricity meters, a 10% change is common with no known project.** The [Building Data Genome 2](https://github.com/buds-lab/building-data-genome-project-2) set ([Miller et al. 2020](https://doi.org/10.1038/s41597-020-00712-x), CC BY-SA 4.0) has hourly electricity for 1,578 meters at 19 sites in North America and Europe for 2016–2017, with site weather. Education is the commonest primary use (604 meters), then offices (296). No project dates are known, so every comparison is a placebo. [`bdg2.py`](bdg2.py) applies this page's estimators to 56-day windows before and after a 10-day exclusion, starting every 28 days, and to 360-day windows around 27 December 2016. Each side needs 90% valid days. The regression uses degree-hours above 65 °F and below 60 °F for every meter. The screen is the gas test's 90% coverage rule applied to both terms. A peer check compares each meter with the other meters at its site.

| Windows | Estimator | Median absolute change | Saving of 10% or more | Change of 10% or more either way |
|---|---|---:|---:|---:|
| 56 days, 23,174 on 1,395 meters | Simple | 8.8% | 22.7% | 46.1% |
| | Weather and weekday matched | 5.8% | 14.5% | 32.4% |
| | Regression | 7.9% | 20.7% | 42.4% |
| | Regression, passing the screen (13%) | 5.3% | 8.6% | 29.3% |
| | Regression relative to same-site peers | 6.9% | 17.8% | 37.4% |
| 360 days, 893 meters | Regression | 5.1% | 15.6% | 24.9% |
| | Regression relative to same-site peers | 5.1% | 13.7% | 26.4% |

- **A short window rarely settles a 10% claim.** With eight weeks each side, four in ten weather-adjusted comparisons move by 10% or more. The screen rejects 87% of windows and still leaves three in ten of the rest beyond 10%. Across the 18 sites with 20 or more windows the regression share ranges from 26% to 58%.
- **A full year narrows it, but not to zero.** One in four meters changes by 10% or more between 2016 and 2017. The changes lean toward savings, 15.6% at +10% or more against 9.3% at −10% or less, with a median of +1.9%. Efficiency work, occupancy and metering cannot be separated here. Across ten sites the share ranges from 9% to 52%.
- **Same-site peers barely help.** Dividing each meter's ratio of actual to predicted use by the median ratio of at least five other meters at its site, over the same windows, lowers the short-window share only from 42% to 37% and leaves the one-year share at 26%. Most of the variation belongs to individual buildings, not to weather or calendars shared across a site.
- **A year of baseline helps most, and still leaves one in four.** Fitting the regression on 360 days before an 8-week report lowers the share beyond 10% from 42% to 31%. Comparing with the ten meters, at any site, whose baseline daily use correlates best with the meter's own lowers it to 27%. A weekend term changes little. An hourly model with 168 hour-of-week terms and a piecewise-linear temperature response, run with `--hourly`, gives 39% on 56-day baselines and 31% on 360-day ones. None of these brings it below one in four.
- **The regression's own uncertainty misses most of this.** A nominal 90% prediction interval for the 8-week report total, from least squares with an inflation for the baseline residuals' day-to-day autocorrelation, contains the actual use in 73% of windows with 56-day baselines and 64.5% with 360-day ones. A saving falls outside it in 12% and 20% of windows, against 5% nominal. Without the inflation, coverage is 52% and 34.5%. A year of baseline narrows the interval faster than it reduces the drift. On data simulated from each window's fitted model, the same code covers 89–91% with the matching error model, so the shortfall comes from the buildings.
- **A close baseline fit does not make the interval honest.** Windows whose baseline CV(RMSE) is under 5% have the fewest 10% changes, 20% and 3%, but the lowest coverage, 57% and 51%.
- **Checking the baseline's own stability helps a one-year baseline most.** Three screens use only data before the project date. One drops a window when the mean residual shifts by more than 5% of mean use between the baseline's two halves. One drops it when the last 28 baseline days sit more than 5% off the model, and one when any baseline day falls below a tenth of the median. Together they drop 64% of one-year windows. The kept ones change by 10% or more in 13.2% of cases, against 31.4% before, and show a 10% saving in 8.2%, against 17.9%. On 56-day baselines the same screens drop 37% and only lower 42.4% to 35.5%. Shifting the prediction by the last four weeks' mean residual, instead of dropping the window, lowers the one-year share only from 31.4% to 30.5% and raises the 56-day one from 42.4% to 42.8%. Scoring the kept windows against the ten best-correlated meters cuts 10% savings to 5.2% but leaves 12.2% beyond 10% either way. On that spread, a real 10% saving that scaled report-period use uniformly would read below 5% in 18% of windows and above 15% in 14%. The hourly model does no better under the same screens, applied to its daily residuals: 13.4% of one-year and 31.3% of 56-day windows stay beyond 10%.
- **Portfolios shrink the noise but keep the shared drift.** Programs often claim savings for many buildings at once. Summing actual and predicted use over random meters reported at the same dates, with one-year baselines, the change across all valid meters ranged from −0.8% to +6.0% between the 11 report dates. A random comparison portfolio of the same size removes most of that shared drift but adds its own noise, so it helps only from about 100 meters. Real comparison groups are not random, so the right-hand columns are a best case.
- **Weather screens cannot catch metering faults.** At the Lamb site, the median meter used under 2% of its typical 2016 daily electricity in eight months of 2017. All 76 of its one-year windows pass the screen, and 97% show a "saving" above 20%. The results above exclude its 135 meters; the script reports them separately.

The portfolio test in detail:

| Meters per portfolio | Alone: change of 2% or more | Alone: 5% or more | Minus a random comparison portfolio: 2% or more | 5% or more |
|---:|---:|---:|---:|---:|
| 1 | 80.2% | 55.0% | 87.2% | 70.3% |
| 10 | 65.7% | 32.9% | 77.5% | 49.1% |
| 30 | 61.9% | 25.2% | 70.2% | 32.9% |
| 100 | 52.5% | 15.9% | 50.8% | 10.1% |
| 300 | 41.1% | 13.8% | 27.0% | 1.1% |

Each row has 500 draws at each of the 11 dates, weighted by kWh. Short baselines are unsafe for portfolio sums. A summer-only 56-day baseline sees little heating weather, and its heating slope can explode in autumn: one office was predicted at 7.6 million kWh for eight weeks and used 0.8 million. A few such meters dominate kWh-weighted totals, so at two dates every valid meter together showed 27% and 35% apparent savings. The script prints this 56-day series too.

Placebo here means no known project, not no change. These buildings may have had retrofits, vacancies or schedule changes that any single-building claim would also need to rule out. The comparison assumes the meter and weather files share a local clock. The shares describe this sample, in which education buildings are the largest group, not the error rate of any commercial method. The intervals are textbook least-squares prediction intervals with an effective-sample-size correction, not the exact formula of any protocol. Download `electricity_cleaned.csv`, `weather.csv` and `metadata.csv` from the project's `data` folders (Git LFS) and run `python3 projects/building-energy/bdg2.py DIR`, adding `--hourly` for the hourly model. The script checks each file's SHA-256.

### Do synthetic controls, conformal intervals, or screened portfolios fix single-building M&V?

[`controls.py`](controls.py) extends the BDG2 check across the same 1,432 non-Lamb meters (`10,913` one-year-baseline 56-day reports, `3,970` stability-screened; and `883` finite one-year-to-one-year comparisons, `340` stability-screened):

| Horizon & subset | Estimator | n | Median \|err\| | p90 \|err\| | Saving ≥ 10% | \|err\| ≥ 10% | ≥ 20% |
|---|---|---:|---:|---:|---:|---:|---:|
| 360d → 56d, unscreened | Weather regression alone | 10,913 | 5.7% | 22.4% | 17.9% | 31.4% | 12.0% |
| | `bdg2` 10-peer median ratio (any site) | 10,913 | 5.2% | 20.6% | 13.6% | 27.1% | 10.5% |
| | Simplex synthetic control (25 peers) | 10,913 | 4.8% | 19.1% | 12.3% | 24.8% | 9.4% |
| | 4-fold CV-Ridge synthetic control (25 peers) | 10,910 | 4.7% | 19.3% | 12.5% | 24.9% | 9.4% |
| | Same-site CV-Ridge synthetic control (≤25 peers) | 10,831 | 4.6% | 19.6% | 12.4% | 25.0% | 9.8% |
| 360d → 56d, stability-screened (36.4%) | Weather regression alone | 3,970 | 3.5% | 11.7% | 8.2% | 13.2% | 2.5% |
| | `bdg2` 10-peer median ratio | 3,970 | 3.6% | 11.2% | 5.2% | 12.2% | 2.6% |
| | Simplex synthetic control (25 peers) | 3,970 | 3.3% | 10.7% | 4.9% | 11.4% | 2.4% |
| | 4-fold CV-Ridge synthetic control (25 peers) | 3,970 | 3.0% | 10.8% | 5.2% | 11.2% | 2.5% |
| | Same-site CV-Ridge synthetic control (≤25 peers) | 3,942 | 3.0% | 10.5% | 5.2% | 11.2% | 2.7% |
| 360d → 360d, unscreened | Weather regression alone | 883 | 5.1% | 19.9% | 15.6% | 24.9% | 10.0% |
| | 10-peer / Simplex / CV-Ridge / Same-site SC | 881–883 | 4.9–5.4% | 18.9–20.2% | 12.5–14.0% | 24.8–29.5% | 8.8–10.4% |
| 360d → 360d, stability-screened (38.5%) | Weather regression alone | 340 | 3.7% | 11.9% | 8.8% | 13.8% | 3.5% |
| | 10-peer / Simplex / CV-Ridge / Same-site SC | 340 | 3.7–4.0% | 12.3–14.9% | 6.5–8.5% | 14.7–18.2% | 4.1–5.6% |

- **The single-building drift floor is structural, not a weighting artifact.** Nonnegative Simplex synthetic controls and temporal-CV Ridge synthetic controls (fitted on daily weather-regression residuals across 25 correlated peers, any site or same site) cut 56-day errors only modestly past `bdg2`'s 10-peer median — leaving **24.8–25.0%** of unscreened windows and **11.2–11.4%** of stability-screened windows beyond 10%. Restricting the donor pool to baseline-stable peers hurts unscreened CV-Ridge SC (`24.9%` → `28.5%`) and slightly hurts screened SC (`11.2%` → `11.9%`) by discarding closer calendar matches. Over a **full year (`360d → 360d`)**, stability screening alone cuts `|err| ≥ 10%` nearly in half (`24.9%` → `13.8%`, `p90` `19.9%` → `11.9%`), whereas peer synthetic controls **add** year-2 peer drift and slightly worsen the error (`14.7–18.2%` screened).
- **Honest 90% intervals require cross-building conformal calibration, and expose the true single-building MDS.** On `10,779` windows across **16 sites** with ≥4 internal 56-day leave-block-out (LBO) folds inside the baseline (`3,936` screened across **15 sites**), textbook AR(1)-inflated 90% intervals cover only **64.4%** unscreened and **65.7%** screened (**49.7% / 50.6%** on `CV(RMSE) < 5%`). Using each building's own within-baseline LBO `p90` lifts coverage to **77.6% / 74.1%** (`67.8% / 67.7%` on `CV < 5%`) — showing that roughly half the shortfall is intra-year non-stationarity and the rest is cross-year structural drift invisible in a single-year baseline. Leave-One-Site-Out (LOSO) split conformal calibration normalized by the building's median LBO error (`max(LBO_med, 1.5%)`, calibrated strictly on the remaining sites) restores honest coverage at **89.8%** unscreened (`CV < 5%`: **91.9%**, `15/16` sites with ≥20 windows: `85–100%`, all 16 sites: `50–100%`) and **90.0%** screened (`CV < 5%`: **92.6%**, `12/15` sites with ≥20 windows: **`84–94%`**, all 15 sites: `84–100%`), fixing the `CV < 5%` undercoverage that still afflicts AR(1)-normalized conformal (`77.8–80.2%`). Once calibrated, the honest two-sided 90% half-width is **19.4%** median (`22.2%` raw) unscreened and **11.2%** median (`11.7%` raw; `10.7%` with screened CV-Ridge SC) screened.
- **Detection power under honest intervals, seasonal bias, and the early-commissioning catch-22.** Calibrating a one-sided 95% saving threshold via LOSO LBO-normalized conformal (actual placebo false-saving rate **5.3–5.4%**, median threshold **21.1%** unscreened / **12.7%** screened, vs textbook AR(1)'s broken **19.2–19.8%** false-saving rate):
  - **Uniform retrofits:** A real **10% cut** is detected on only **25.2%** of unscreened meters (`11.9%` raw conformal) and **40.5%** of stability-screened meters (`31.7%` raw). Reliable single-building detection (≥75% power) requires roughly a **20%** cut on a screened meter (`74.9%` LBO-norm / `93.8%` raw) or **≥30%** unscreened (`67.9%` / `86.0%`).
  - **Seasonal cooling-only retrofit:** Injecting a 30% chiller efficiency cut on cooling-sensitive stable meters (`cool_share ≥ 10%`, `n = 851`, true annual saving median **5.3%**) yields a median 56-day estimate of **+0.3%** in winter (`45.7%` read ≤ 0%), **+6.1%** in spring, **+11.0%** in summer (**+5.4%** upward bias above the true annual cut), and **+4.9%** in autumn.
  - **Early step-cut commissioning catch-22:** If a real uniform step-cut begins inside the last **14 days** of the baseline, `bdg2`'s baseline stability screen rejects **40.4%** of real 10% projects (`68.6%` of 15% projects); if it starts **28 days** early, the screen rejects **90.6%** of 10% projects (`99.8%` of 15% projects), with matched paired attenuation of **−0.5% to −1.1%** on surviving projects (measured against each surviving window's own clean estimate rather than the full-sample median; a linear ramp-in tested in a separate AI audit still triggers `18.0% / 41.5% / 70.9%` rejection over `14 / 21 / 28 d`). Baseline-end stability screens therefore require excluding the entire commissioning window *before* evaluating the screen.
- **Stability screening cuts required portfolio size by ~3–10×.** Across 500 draws × 11 dates, honest 90% portfolio MDS (`p90 |err|`) for unscreened portfolios is **11.2%** (`N = 10`), **7.7%** (`N = 30`), **5.9%** (`N = 100`, `5.0%` net of 100 controls), and **5.6%** (`N = 300`, `3.0%` net). Restricting to stability-screened meters (`212–479` valid meters per date) drops `p90 |err|` to **5.2%** at **`N = 10`** alone (beating an unscreened `N = 100` portfolio), **4.1%** at `N = 30`, and **3.9%** at `N = 100` (`3.0%` net of 100 screened controls).
- **Real field-study cross-check (short baseline, large submeter cut).** Passing `--mmv dailyEnergy.csv` from the CC-0 2024 Singapore office Mixed-Mode Ventilation field study ([Lei, Zhan & Chong 2025](https://doi.org/10.1016/j.buildenv.2025.113339), 92 weekdays: 9 pre-MMV AC days + 5 August reversal AC days → 78 MMV days) gives **+51.4%** cooling savings (`CDH65`, `100%` outdoor temperature coverage, `pre_CV = 6.2%`) against the 9 pre-MMV days and **+49.1%** (`CDH65`, `pre_CV = 13.4%`) or **+50.4%** (`Temp + Solar`, `pre_CV = 9.0%`) including the August reversal week, close to the published 48% GP estimate. That single-building intervention succeeds because a ~50% cooling-submeter cut exceeds even the unscreened BDG2 90% MDS (~22%) by >2×; with only 14 baseline AC days it cannot test long-baseline stability screens.

Run `python3 projects/building-energy/controls.py BDG2_DIR` (optionally adding `--mmv PATH_TO_DAILY_ENERGY_CSV`; both datasets are SHA-256 verified).

**Next test.** Test the stability screens, LOSO conformal thresholds, and commissioning exclusion buffers on a multi-building interval-meter dataset with documented project dates and whole-building retrofits in the 5–20% range. A web search on 14–15 December 2026 found no open multi-building daily/hourly interval-meter dataset with documented retrofit dates (the NUS MMV study is a single-site 20-week cooling trial, and Korea's Green Remodeling Mendeley release is a regional retrofit catalog without verified open interval-meter weather pairs).

## Can a measured change be traced to equipment?

**P6 · [NIST solar water heating](SOLAR.md).** On a monitored test house, pump power alone missed a valve closure on all 14 assessable days inside the incident. Adding exchanger temperatures flagged all 14 and all eight assessable days during a separate pump failure. No persistent warning occurred outside those incidents. The readings come from one site with simulated occupants.

Electricity per gallon fell 38.4% across restoration. Adjusting for measured draw temperatures gives about 35.4%. A strict distribution screen rejected the restoration and all 20 sham dates. The repair's causal savings remain unknown.

**Next test.** Evaluate the unchanged warning rule on a second site with labeled faults, measured flow and normal pump cycling. Report unassessed days, delay and warnings outside incidents. Compare delivered heat and storage state before attributing an energy change.

**Public candidates that do not fit.** [PaSTS](https://zenodo.org/records/11093493) (CC BY 4.0, 2024) holds one-minute data from 83 domestic solar thermal systems from one manufacturer. Its system files have the columns TSA1, TSE, TW, TSV, TAM, VF, TE, GE, pwm, ctr, fst, Stat, diag, sto and Merk. The later paper calls TSA1, TSE, TW, TSV and TAM temperatures and VF a volume flow, and describes pwm as the pump command. No column is irradiance, and a water-side pair across the exchanger is not evident, so the unchanged rule cannot run. Its fault and anomaly flags come from each controller's own expert system. A [later paper](https://arxiv.org/abs/2511.10296) by the same group relabelled 2,170 days after engineers found faults the expert system had missed. Those labels are not in the 2024 release. An adapted rule on pump command, flow and the yield counter could be scored against the flags, but it would be a different rule judged by labels that are not independent. The 1.5 GB archive arrived at about 50 kB/s on 13 December 2026. HTTP range requests can extract single system files.

The IEA SHC [monitoring handbook](https://zenodo.org/records/12523699) (2024) lists three other open plant datasets, and none fits. [Graz ArconSouth 2017](https://doi.org/10.5281/zenodo.7741083) has collector-plane irradiance, flow and collector inlet and outlet temperatures, but no pump power, no water side of an exchanger and no incident record. [Dronninglund](https://github.com/PitStorages/DronninglundData) gives collector inlet and outlet temperatures and energy for a pit storage plant, according to the handbook; erroneous data were removed rather than labeled. The [thermal solar plant dataset](https://github.com/stritti/thermal-solar-plant-dataset) has unnamed sensors, no irradiance and only the controller's error mask. A second test of the rule therefore still needs a non-public site record or a new monitoring campaign.

[Back to RGW projects](../GLOBAL.md)
