# pycontrails: the soot fallback for many older aircraft is about 2 times too high in particle number, and GFS radiation is read up to 3 hours out of place

25 December 2026. This is an AI check of open-source code. No independent expert has reviewed it, and nothing has been sent to the pycontrails authors.

**A second AI check reran everything in a separate clone and confirmed all five defects.** It corrected the size of two effects on warming (PYC-02 was too low, PYC-01 was left open), and it found that the PYC-01 fix does not help every engine family. Changes are marked *(25 December 2026, second AI check)*. Details are in [VERIFY.md](VERIFY.md).

**Five defects reproduce in the released behaviour of [pycontrails](https://github.com/contrailcirrus/pycontrails).** They concern the data that goes into the contrail model, not the contrail physics, which was a separate task. The code checked is commit `33e42429a2713fd8dd4bd5544e568f19e1e95943` (23 December 2026, between releases 0.67.0 and 0.67.1). It was still the head of the default branch when this check ended.

| ID | Defect | Size | Who is affected | Confidence |
|---|---|---|---|---|
| PYC-01 | Soot estimate dilutes the exhaust of unmixed engines with bypass air | Particle number 2.0–2.5 times too high, mass 4.8–7.9 times too high | 41 of the 236 default aircraft types, including B733/B734, B764, B772, A333 | High on the defect; medium on the effect on warming *(25 December 2026, second AI check)*: in a sample of flights with four affected types, total warming was about 1.5 times too high. For the CF34 engines (E190, E195, CRJ1) the fix may not improve accuracy |
| PYC-02 | GFS radiation averages are treated as instantaneous | Mean error in reflected sunlight 15–69 W/m² by hour; shortwave forcing 22–25% too strong and net forcing 18–22% too low in the global mean *(25 December 2026, second AI check)*; the earlier 11% came from a script error | Contrail runs on GFS weather data | High |
| PYC-03 | `clean_and_resample` never uses its large-gap method | Altitude in the gap wrong by about 940 ft for a 2,000 ft level change | Densely sampled tracks (10 s or less) with a gap over 5 minutes and a level change | High |
| PYC-04 | Model-level ERA5 cache mixes up products and ensemble members | Wrong dataset returned without a warning | Model-level ensemble users, and users who restrict model levels | High |
| PYC-05 | `HumidityScalingByLevel` fails on gridded data | Usually a crash; up to 20% humidity error when it does not crash | Gridded use of this older scaling option | High |

**These are errors in model inputs. They do not show that any emission or warming was caused or avoided**, and we do not know which published studies or operational systems used the affected paths.

## PYC-01: SCOPE11 soot fallback applies the bypass ratio to unmixed engines

**What is wrong.** If an engine has no measured soot (nvPM) data, pycontrails estimates soot from its smoke number with the SCOPE11 method. The code multiplies the exhaust volume by (1 + bypass ratio) for every engine, but bypass air dilutes the sampled exhaust only in mixed-flow turbofans. The databank file shipped with the package marks these engines `MTF` and unmixed ones `TF`, and the code never reads that column.

**Where.** `pycontrails/models/emissions/emissions.py`, lines 593, 607, 761 and 775. The column is absent from the mapping near line 1013. The formulas are in `nvpm.py` (`mass_ei_scope11`, `number_ei_scope11`).

**Evidence.** Many engines have both smoke numbers and measured soot. We ran `Emissions` twice at one cruise point: with the measurements, and with them hidden so that the fallback was used. Values are the median ratio of fallback to measurement. Lean-burn TAPS engines are left out because their smoke numbers are near zero.

| Engine type | Engines | Mass, released | Number, released | Mass, patched | Number, patched |
|---|---|---|---|---|---|
| Unmixed (`TF`) | 134 | 9.58 | 2.32 | 1.13 | 1.02 |
| Mixed (`MTF`) | 40 | 0.84 | 0.73 | 0.84 | 0.73 |

**The error appears only in unmixed engines, is close to 1 + bypass ratio in mass, and disappears when the bypass term is removed.** **A published description of the method says the bypass term must be zero for unmixed engines** *(25 December 2026, second AI check)*. An EASA project report on SCOPE11 ([report, sections 4.3 and 5.1](https://www.easa.europa.eu/en/downloads/140470/en)) says of the mixed-flow bypass ratio: "This parameter is set to 0 for unmixed exhaust samples." The ICAO databank defines its engine type column as "TF = turbofan, MTF = mixed turbofan" ([databank file](https://www.easa.europa.eu/en/downloads/131424/en)). The same report finds SCOPE11 accurate for unmixed nozzles and too high for mixed ones; the released code shows the reverse.

**Consequence.** For the 41 default aircraft types that use this path with an unmixed engine, the cruise number index is 2.0–2.5 times too high (median 2.17) and the mass index is 4.8–7.9 times too high (median 5.8). Examples for number, in units of 10¹⁵ per kg of fuel: B734 2.30 instead of 1.08; B772 2.08 instead of 0.93; A333 2.44 instead of 1.13. SCOPE11 has been the default fallback since version 0.60.3 (6 February 2026).

Particle number sets the initial number of ice crystals in CoCiP. We ran four of these aircraft through CoCiP in a made-up uniform humid layer. The released code gave contrails 18–27% thicker in mean optical depth, lasting the same time or up to about 40% longer. In that made-up layer, energy forcing did not move in one direction: for night-time starts with relative humidity over ice of 1.15 or 1.3, released values were 0.66 to 1.71 times the patched ones.

**With real weather the direction is clear** *(25 December 2026, second AI check)*. In 1,277 contrail-forming synthetic flights (B734, B764, B772 and A333, three GFS days, 30–60°N), the released code gave 1.5 times the total energy forcing of the corrected code (1.47 to 1.65 by type). The size of the forcing was larger for about 84% of flights, and the sign changed for about 3%. This is a model result on synthetic flights, not a fleet figure.

**Strongest reason this could be wrong.** **The fix does not improve every engine family** *(25 December 2026, second AI check)*. Cruise particle number, as a ratio to the value from measured soot:

| Engine family | Released | Fixed | Affected default types it speaks for |
|---|---|---|---|
| CF6-80C2 | 2.11 | 1.01 | B764, A310, A3ST, C5M |
| CFM56-5 and -7 | 2.2–2.4 | 1.02–1.04 | B733, B734, B735 (older CFM56-3) |
| Rolls-Royce Trent 900, 1000, 7000, XWB | 3.5–7.0 | 1.3–2.6 | B772, B773, A345, A346 (older Trents) |
| CF34 | 0.8–1.3 | 0.3–0.6 | E190, E195, A178, CRJ1, Q25 |

For the CF34 family, two errors roughly cancel in the released code. Over all 134 engines the typical error falls from a factor of 3.3 to 2.0, and the fix is closer for 77% of them.

The EASA report answers the question of method, but one comparison stays open. The upstream test `test_scope11_nvpm_emissions_profile` uses an unmixed engine (PW4168A, `7PW082`) with its bypass ratio of 5.1, and a comment says that the result (428 mg/kg at climb) is consistent with Lobo et al. (2015). Without the bypass term the value is 73 mg/kg. We could not read that paper or the full SCOPE11 paper. The databank has no nvPM measurement for that engine. A test on one engine would still have to be set against 134 engines in the package's own measured data. The patch leaves the low-level functions and that test unchanged.

[Reproduction](repros/PYC-01.py), [patch](patches/PYC-01.patch)

## PYC-02: GFS radiation is an average since the last 6-hour reset, but is used as a value at the stated time

**What is wrong.** GFS outgoing shortwave and longwave radiation at the top of the atmosphere are averages from the last 6-hour reset to the stated hour. pycontrails stores them at the stated hour, and CoCiP interpolates them as instantaneous values.

**Where.** `pycontrails/datalib/gfs/gfs.py`, `_process_dataset` (line 651), has no conversion. `pycontrails/models/cocip/cocip.py`, line 1761, returns non-ECMWF radiation unchanged.

**Evidence.** NOAA's own index files label the fields. In the [20 December 2026 00Z run](https://noaa-gfs-bdp-pds.s3.amazonaws.com/gfs.20261220/00/atmos/gfs.t00z.pgrb2.0p25.f006.idx), hour 1 is "0-1 hour ave fcst", hour 6 is "0-6", hour 7 is "6-7" and hour 12 is "6-12". A value at hour 6 is therefore centred 3 hours earlier. pycontrails handles the same issue for other sources: it shifts ERA5, HRES and DWD ICON radiation to the middle of its averaging period (`datalib/dwd/icon.py`, line 779).

**Consequence.** We downloaded forecast hours 1–19 of that run, recovered hourly means, and compared hours 1–18.

| Forecast hour | Global mean absolute error, reflected shortwave | Same, outgoing longwave |
|---|---|---|
| 1, 7, 13 | 15 W/m² | 4 W/m² |
| 3, 9, 15 | 37–39 W/m² | 7–8 W/m² |
| 6, 12, 18 | 63–69 W/m² | 10–11 W/m² |

We then applied CoCiP's forcing formulas to a test contrail of optical depth 0.2 placed everywhere:

**The first version of these figures was wrong** *(25 December 2026, second AI check)*. The first script (`pyc02_compare.py`, since removed) passed the cosine of the sun angle where CoCiP's function expects the solar constant, so it treated the sun as overhead everywhere. Its result was 11% on shortwave, 2.3% on net forcing and 1.4% sign changes. The second check calculated the forcing with CoCiP's own routine:

| Global mean, hours 1–18 | Shortwave, released | Shortwave, corrected | Net, released | Net, corrected | Net sign wrong |
|---|---|---|---|---|---|
| 20 December 2026 | −8.96 | −7.17 | 6.36 | 8.15 | 11.5% of area |
| 20 June 2026 | −8.68 | −7.09 | 7.25 | 8.82 | 11.6% |
| 22 September 2026 | −9.04 | −7.21 | 7.07 | 8.90 | 12.1% |

- **North Atlantic and Europe (30–60°N, 80°W–20°E), 20 December, 12 UTC:** shortwave is −26.1 instead of −9.6 W/m², and net is −14.5 instead of +2.2 W/m².
- **Full CoCiP runs on real GFS weather:** in 600 synthetic flights per day, total warming was 19% to 82% too low, and the sign was wrong for 9–22% of contrail-forming flights.

The error follows a 6-hour sawtooth, so whether a forecast hour is good or bad depends on its place in the cycle.

**Strongest reason this could be wrong.** The averaging itself is not in doubt. The size comes from three days, one optical depth and synthetic flights. Errors partly cancel over a contrail that lasts many hours, and GFS humidity error is probably larger for contrail forecasts.

**Limits of the patch.** It converts and shifts radiation only when radiation variables are requested on their own, as the upstream GFS notebook does; otherwise it warns. The last radiation time then falls half a step before the last requested time, as with ECMWF data. *(25 December 2026, second AI check)* If the first requested hour is in the middle of a 6-hour block, its value is still the average since the block began, stamped at the middle of that period. Requesting one hour more at the start avoids this. A second, separate implementation gave the same total forcing as the patch.

[Reproduction](repros/PYC-02.py), [patch](patches/PYC-02.patch)

## PYC-03: `Flight.clean_and_resample` never takes its large-gap branch

**What is wrong.** The method should fill gaps longer than 300 s before it filters altitude. It tests `np.max(seg_duration) > 300`, but the last segment duration is always NaN, so the test is always false.

**Where.** `pycontrails/core/flight.py`, line 1128. Commit `a60861163` (January 2024) introduced it; the earlier code used Python's `max`, which was not affected in the same way.

**Evidence.** The reproduction prints the NaN. A flight at 34,000 ft, with a 90-minute gap and then 36,000 ft, is filled at 35,059 ft for the whole gap, a level the aircraft never used. With `np.nanmax`, the gap is filled with a normal step climb.

**Consequence.** *(25 December 2026, second AI check)* The skipped step also damages recorded points: near the gap, altitudes that were actually measured move by up to about 1,060 ft (1,905 ft for a 4,000 ft change). The mean altitude difference inside the gap was about 930–940 ft for gaps of 10, 90 and 180 minutes. That is a large part of the depth of a typical ice-supersaturated layer, so contrail results in the gap can change completely. There is no effect if the altitude is the same on both sides, if there is no gap over 5 minutes, or if the track is sampled more coarsely than about 10 s. Oceanic gaps in ground-based ADS-B data are the realistic case.

**Strongest reason this could be wrong.** The altitude inside a gap is unknown in any case, so the intended step climb is also only a guess. *(25 December 2026, second AI check)* If the climb could happen at any moment, the released mid-level fill is no further from the truth on average; it is simply a level that was never flown. The damage to recorded points does not depend on this argument.

[Reproduction](repros/PYC-03.py), [patch](patches/PYC-03.patch)

## PYC-04: model-level ERA5 data from different products share one cache file

**What is wrong.** `ERA5ModelLevel` names its cache file from the time, pressure levels, variables and grid only. The product type, ensemble members and model levels are missing, so a later request for a different product silently gets the first file.

**Where.** `pycontrails/datalib/ecmwf/era5_model_level.py`, line 265; `hres_model_level.py`, line 307, omits the model levels. The docstring says the path "uniquely defines a cached data file with class parameters".

**Evidence.** Reanalysis, member 1, member 2 and a restricted-level request on the same grid give the same file name. In the reproduction, an ensemble request returns a synthetic reanalysis file, labelled `product: ensemble`, with no download and no error.

**Consequence.** **A user who fetches ensemble members one at a time gets the first member every time**, so the ensemble spread is zero. Reanalysis and ensemble requests collide only when the grids match; the defaults differ (0.25° and 0.5°). Default deterministic use is not affected.

**Strongest reason this could be wrong.** We had no access to the ECMWF data service, so the files are synthetic. Users who fetch all members in one call, or who use a separate cache folder for each product, are safe.

The patch keeps the present file names for default reanalysis requests, so existing caches stay valid.

[Reproduction](repros/PYC-04.py), [patch](patches/PYC-04.patch)

## PYC-05: `HumidityScalingByLevel` applies its pressure factor along time on gridded data

**What is wrong.** On gridded data, `np.interp` returns a plain array without dimension names. The division then lines this pressure-dependent factor up with the last dimension, which is time.

**Where.** `pycontrails/models/humidity_scaling/humidity_scaling.py`, line 630.

**Evidence.** With three pressure levels, one or two time steps raise a `ValueError`. With three time steps the call succeeds, but the result at the first time is 1.00, 0.95 and 0.84 times the correct humidity at 200, 250 and 300 hPa.

**Consequence.** Most users see a crash. A silent error needs equal numbers of levels and times, and is limited to 20% by the default factors (0.8 to 1.0). Flight-based use is correct, and so is `Cocip` with a flight, which scales along the flight. *(25 December 2026, second AI check)* Gridded models that scale the whole grid fail: `ISSR` on a grid with this scaling crashes. This is not the scaling recommended for current ERA5 work, so the practical effect is small.

**Strongest reason this could be wrong.** None on the defect; it may simply be that nobody uses this combination.

[Reproduction](repros/PYC-05.py), [patch](patches/PYC-05.patch)

## Examined and not counted

- **`Flight.length_met` and `proportion_met`:** the first and last waypoints get a full segment instead of half. A flight entirely inside a region returns a proportion slightly above 1 (2.0 for a two-point flight). Real but negligible for normal tracks.
- **`vector_to_lon_lat_grid`:** points exactly on a cell edge go to the lower cell, and longitude −180 goes to the +180 column. Matters only for data already on the grid lines.
- **Fleet totals:** `Fleet.segment_duration` counts the time between two different flights, but fuel flow from the performance model is NaN there, so totals match separate runs.
- **`HRES` opened from files without a forecast time, and `HRESModelLevel` without model level 1:** from reading, both fail loudly.
- **PS aircraft performance model:** formulas and limits read against their descriptions; no defect found.
- **Humidity quantile tables:** complete and increasing in every column; clipping behaves sensibly.
- **ECMWF unit, sign and time-shift handling; model-level pressure and interpolation; ARCO ERA5; gaseous emissions; fuel constants; dry advection:** no defect found.

**Not reached:** UK Met Office, GRUAN, SPIRE, Google forecast and satellite loaders; most of the DWD loader; the gridded PS model; flight-plan and polygon code. No check used live ECMWF data.

## If someone decides to report these

- **AI rule.** A text search of `CONTRIBUTING.md` and the repository's `.github` notes found no rule on AI-assisted contributions. The licence is Apache-2.0.
- **Duplicates.** None of the five is fixed at the checked commit or mentioned in `CHANGELOG.md`. Web searches of the project's GitHub pages found no matching report. *(25 December 2026, second AI check)* We also fetched the code of 317 upstream pull requests and all branches: none contains any of these fixes. **This duplicate check is limited**, because the search engine returned almost no issue pages and the GitHub interface for issues was not available.
- **Order.** PYC-01 and PYC-02 matter most. *(25 December 2026, second AI check)* The question about Lobo et al. belongs inside the PYC-01 report; it need not delay it.

## How it was checked

- **Run.** Each reproduction exits 1 on the unpatched commit and 0 with its patch. They take a few seconds and need no external data. The upstream unit tests give 1,365 passed and 220 skipped both without patches and with all five applied together. The skipped tests were not run.
- **Read in full.** The code paths named above, and the NOAA index lines for the forecast hours used.
- **Calculated.** All ratios for PYC-01 from the databank tables in the package; the radiation errors for PYC-02 from 33 MB of public GFS fields sampled at 1°; the gap altitudes and the CoCiP runs from synthetic inputs. The scripts for the aircraft table, the CoCiP runs and the GFS comparison are in [support](support/); the GFS ones need a download from NOAA's public bucket.
- **Second AI check, 25 December 2026.** Separate clone and environment; see [VERIFY.md](VERIFY.md). The EASA statement on SCOPE11, first seen only in search results, has now been read in the report.
- **Unknown.** The exact wording of the SCOPE11 paper on unmixed engines; how much flying uses each affected aircraft type or data source (in the GAIA inventory for 2019–2021, all engines without soot measurements but with other databank data, mixed ones included, made up 11.2% of flight distance, which is an upper bound); and any effect on published results.

To rerun, install pycontrails from the commit above and run, for example, `python repros/PYC-01.py`. Apply a patch from the pycontrails root with `git apply`.
