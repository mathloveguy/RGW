# Six defects in the aCCF and OpenAP climate tools: one overstates NOx 3.3 times in every GWP and GTP objective, three silently switch contrail areas or daylight

25 December 2026. AI check, followed the same day by a second AI check ([VERIFY.md](VERIFY.md)); no domain expert has reviewed either. Nothing has been sent to anyone or posted upstream.

**Second AI check, 25 December 2026: all six reproduce. OPENAP-01 had already been reported upstream ([openap issue 73](https://github.com/junzis/openap/issues/73), 14 December 2026, open), so it is not a new finding.** ACCF-02, ACCF-03 and OPENAP-02 are restated below.

**The largest defect is in opentop, the OpenAP trajectory optimiser: its climate objectives weight NOx 3.3 times too heavily, because the metrics are per kilogram of nitrogen and the emission is in NO2.** Three defects in CLIMaCCF and its pycontrails wrapper make whole regions persistently contrail-forming, contrail-free or night-time without a message, for particular but ordinary inputs. **None of the six changes a result of the EU tool NEATS in its default configuration; see [USE.md](USE.md).**

| ID | Code | Defect | Size | Confidence |
| --- | --- | --- | --- | --- |
| [OPENAP-02](#openap-02) | opentop | NOx metrics per kg N applied to NO2 | NOx term × 3.28 in all `gwp*`/`gtp*` objectives, always | High |
| [ACCF-01](#accf-01) | CLIMaCCF | Humidity in % read as a fraction if no cell exceeds 100 % | Dry region becomes 99 % persistent-contrail area; merged aCCF × 13 in the example | High |
| [ACCF-02](#accf-02) | CLIMaCCF | Solar radiation with other time steps is silently set to 0 or mis-paired | With extra surface steps, all day-time flights treated as night; contrail aCCF × 1.9 on the sample | High |
| [ACCF-04](#accf-04) | pycontrails | Wrapper divides the caller's humidity by 100 in place | Second model built from the same data finds no contrails | High |
| [OPENAP-01](#openap-01) | OpenAP | Longwave contrail forcing ignores optical depth (already reported upstream) | Night forcing × 11 at optical depth 0.1, × 3.3 at 0.4 | High |
| [ACCF-03](#accf-03) | CLIMaCCF | PV from winds: north-south derivatives have the wrong sign; no cos(latitude) | Water vapour aCCF × 0.4 to 1.9; merged aCCF −4 % to +2 % | High on the defect, small effect |

## Code examined

| Repository | Pinned commit (= default branch on 25 December 2026) | Licence | Rule on AI assistance |
| --- | --- | --- | --- |
| [dlr-pa/climaccf](https://github.com/dlr-pa/climaccf) | `018471922764b649ef23285f64919243b68a19b6` | LGPL-3.0 | None found; no contribution guide |
| [contrailcirrus/pycontrails](https://github.com/contrailcirrus/pycontrails) | `33e42429a2713fd8dd4bd5544e568f19e1e95943` | Apache-2.0 | None found in `CONTRIBUTING.md` |
| [junzis/openap](https://github.com/junzis/openap) | `a19a1cd559aa51c2ff385a71ee1884a53d866a33` | LGPL-3.0 | None found; no contribution guide |
| [junzis/openap-top](https://github.com/junzis/openap-top) (package `opentop`) | `b1d306c8f33eb44710e4dfb7155946464b978e4f`, tag v2.11 | LGPL-3.0 | None found; ships an `AGENTS.md` for coding agents |

`junzis/openap` is the repository named by the PyPI package. `TUDelft-CNS-ATM/openap` is an older copy; its contrail and emission modules differ only in one import line.

**All six repros exit 1 on the pinned commit and 0 with the matching patch.** Every patch applies with `git apply`. Duplicates (second AI check, 25 December 2026): default branches had not moved; the issue and pull-request lists were read as web pages, partly by title only. One duplicate was found (OPENAP-01).

---

<a id="openap-02"></a>
## OPENAP-02: opentop multiplies NOx, given as NO2, by climate metrics that are per kilogram of nitrogen

**Defect.** `obj_climate` adds `c_nox * nox` to the CO2-equivalent cost (`opentop/_objectives.py:162`). The coefficients (lines 129–134) are those of Lee et al. (2021), which are per mass of nitrogen, while `openap.Emission.nox` returns NOx as mass of NO2.

**Evidence.**
- The six coefficients for each of NOx, water, SO2 and soot equal Table 5 of [Lee et al. 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC7468346) digit for digit. The code comment credits other papers.
- The same paper's Table 1 gives 15.14 g of NOx per kg of fuel, and Table 5 gives the CO2-equivalent of 2018 NOx: 887, 293 and 163 Tg at 20, 50 and 100 years. Divided by 619, 205 and 114, each gives 1.43 Tg of NOx. With the paper's 1034 Tg of CO2 that is 4.4 g per kg of fuel: 14.4 g as NO2 if the unit is nitrogen, but a third of any plausible fleet value if it were NO2. The paper's NOx forcing sensitivities are also stated per Tg (N).
- The ICAO databank, which OpenAP interpolates, defines NOx as ["calculated as if the nitric oxide were in the form of nitrogen dioxide"](https://www.easa.europa.eu/en/downloads/45576/en) (second AI check, 25 December 2026). OpenAP gives 13 to 24 g/kg in cruise.

**Consequence.** The NOx term is 46.0/14.0 = 3.28 times too large in all six climate objectives. Cost of burning one more kilogram of fuel in cruise, in g CO2-equivalent:

| | GWP20 now | GWP20 corrected | GWP100 now | GWP100 corrected | GTP20 now | GTP20 corrected |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A320 | 10,562 | 4,997 | 4,471 | 3,446 | 125 | 2,121 |
| Boeing 777-300ER | 17,418 | 7,084 | 5,734 | 3,831 | **−2,334** | 1,372 |

**With GTP20 the NOx credit nearly or wholly cancels the cost of fuel.** Second AI check, 25 December 2026: for the A320 cruise below, the released code with `gtp20` descends to FL150-274 and burns 10,271 kg; the corrected code stays at FL401-408 and burns 4,571 kg (both solves report success). The Boeing 777 value is cost arithmetic at one cruise point; its optimisation did not finish within the time limit. The test file excludes GTP20 as "not a reliable optimization regression metric"; this may be why. For an A320 cruise from Amsterdam to Madrid the optimum moves modestly: with GWP20, FL372 at Mach 0.770 instead of FL380 at 0.778, and 42 kg (0.9 %) more fuel; with GWP100, FL386 instead of FL396 and 19 kg (0.4 %) more. The reported CO2-equivalent totals change much more than the route.

**Affected.** Anyone using `gwp20/50/100` or `gtp20/50/100` in opentop. The coefficients are in the history since at least April 2022, so results from the older `openap-top` package are affected too. Users of `fuel`, `time`, `ci:` or `grid_cost` are not.

**Tests.** With the patch the full suite gives 523 passed, 58 skipped (second AI check, 25 December 2026).

**Strongest reason we might be wrong.** Table 5 does not print "per kg N" beside the NOx row; the unit is inferred from the paper's own arithmetic. That arithmetic gives 14.4 g NO2/kg against 15.14 in Table 1, a 5 % gap we cannot explain; read as NO2 the gap would be a factor of 3.4. We see no other consistent reading.

[repros/OPENAP-02.py](repros/OPENAP-02.py) · [patches/OPENAP-02.patch](patches/OPENAP-02.patch)

---

<a id="accf-01"></a>
## ACCF-01: a region without ice supersaturation is flagged as contrail-forming almost everywhere

**Defect.** `WeatherStore` converts relative humidity from percent to a fraction only if the maximum of the whole input exceeds 100 (`climaccf/weather_store.py:278`). If every cell is at or below 100 %, a value such as 30 stays 30 and passes the threshold of 0.9.

**Evidence.** The unit is known and unused: the ERA5 file declares `%`. In the repro, a marker cell of 101 % flags 1 of 363 cells; at 80 % it flags all 363.

**Consequence.** On the ERA5 sample shipped with the library, the box 35–45° N, 0–10° E on 12 June 2018 has no cell at or above 90 %. **CLIMaCCF flags 99.4 % of it, and the mean merged aCCF is 13 times too large.** How often this happens depends on the size of the input. Among random boxes at one time step and three levels, the maximum is at or below 100 % in 51 % of 5° boxes, 18 % of 10° boxes and 1 % of 20° boxes. Several time steps in one file make it rarer.

**Affected.** Users of CLIMaCCF with small regional or single-time files. Users through pycontrails are not affected when humidity carries the unit `%`, because the wrapper converts first.

**Tests.** The one upstream test passes and its output file is identical with patches ACCF-01 to ACCF-03 applied.

**Strongest reason we might be wrong.** Typical files cover a continent and many hours, where the maximum always exceeds 100 %. The defect is then never triggered.

[repros/ACCF-01.py](repros/ACCF-01.py) · [patches/ACCF-01.patch](patches/ACCF-01.patch)

---

<a id="accf-02"></a>
## ACCF-02: if the surface file has more time steps than the pressure-level file, every hour becomes night

**Defect.** Solar radiation, used only to choose between the day and night contrail functions, is copied by array position inside `try: ... except: pass` (`climaccf/processing_surf_vars.py:39–46` and `54–60`). When the shapes differ the copy fails, the array stays zero, and zero means night.

**Evidence.** Outgoing longwave radiation from the same file is matched by time stamp a few lines below and stays correct, so nothing else signals the problem. In the repro, hourly surface data with 3-hourly pressure levels give 0 % day-time cells at noon in full sun. Second AI check, 25 December 2026, run: files of equal length but shifted times are paired by position, a single surface step is copied to all times, and a surface file with fewer (but more than one) steps can stop with an `IndexError`, which is not silent. Through pycontrails, 3-hourly levels with hourly radiation give 0 % day-time cells, on a grid and along a flight. pycontrails [issue 289](https://github.com/contrailcirrus/pycontrails/issues/289) reports day flights treated like night; whether this is the cause is not established.

**Consequence.** **On the shipped sample, one extra day in the surface file lowers the day-time share from 95 % to 0 %, raises the mean contrail aCCF 1.9 times and the merged aCCF 1.5 times.** Cells where a day-time contrail cools are turned into warming ones, which reverses the advice for those cells.

**Affected.** CLIMaCCF users who download surface data at a different time resolution or range, and pycontrails users who pass such a pair to `ACCF`.

**Fix.** The patch selects by time stamp and stops with an error when a time is missing. The error is a change of behaviour for inputs that now run silently.

**Tests.** As for ACCF-01.

**Strongest reason we might be wrong.** The documentation may intend both files to share one time axis. Even so, a silent switch to night is not a reasonable response, and the sibling function handles the mismatch.

[repros/ACCF-02.py](repros/ACCF-02.py) · [patches/ACCF-02.patch](patches/ACCF-02.patch)

---

<a id="accf-03"></a>
## ACCF-03: potential vorticity derived from winds has the wrong sign of every north-south derivative and no cos(latitude)

**Defect.** When the input has no potential vorticity, CLIMaCCF derives it from wind and temperature. It passes `dy = lat[0] − lat[1]`, negative for the ascending latitudes that `WeatherStore` always produces, and a `dx` without cos(latitude) (`climaccf/calc_altrv_vars.py:53–54` and `118–119`).

**Evidence.** For a uniform shear of 5e-5 per second at 50° N the exact answer is 1.51 PVU on one side of a jet and 3.96 on the other. The code returns them swapped (3.97 and 1.51). **On the shipped ERA5 sample at 250 hPa, the error against ERA5's own potential vorticity falls from 2.12 to 0.41 PVU with the patch, and the correlation rises from 0.72 to 0.99.**

Second AI check, 25 December 2026: the negative `dy` flips d(theta)/dy in the tilting term as well as du/dy. On a separate ERA5 field (15 January 2020, 12 UTC, 24-72° N, 0.5°), RMSE falls from 2.17 to 0.57 PVU and correlation rises from 0.61 to 0.98. The patch still omits the curvature term u·tan(latitude)/a, because MetPy applies no map factors to explicit `dx`, `dy`.

**Consequence.** The water vapour aCCF is 0.38 to 1.88 times the value from ERA5's own field (1st to 99th percentile), with nearly no bias in the mean. Water vapour is a small term: the merged aCCF changes by −4.1 % to +2.2 %. The wrong cells lie along the jet stream, where routes are chosen.

**Affected.** Only CLIMaCCF users without `pv` in the input. pycontrails requires it.

**Tests.** As for ACCF-01. The ensemble and single-forecast versions agree with each other after the patch.

**Strongest reason we might be wrong.** None for the sign. The practical effect is small and could be called negligible for the merged function.

[repros/ACCF-03.py](repros/ACCF-03.py) · [patches/ACCF-03.patch](patches/ACCF-03.patch)

---

<a id="accf-04"></a>
## ACCF-04: building a second pycontrails `ACCF` from the same weather data removes all contrails

**Defect.** `ACCF.__init__` converts humidity with `/= 100.0` (`pycontrails/models/accf.py:177`). The array is shared with the caller's dataset, whose unit label stays `%`, so each new model divides again.

**Evidence.** In the repro a humidity of 120 % is 1.2 in the first model and 0.012 in the second. The caller's data change to "1.2 %" and then "0.012 %".

**Consequence.** **On a sample flight across Europe, 32 % of the waypoints lie in persistent contrail areas with the first model and none with the second or third.** The contrail aCCF is then zero and the merged aCCF loses its largest variable part. Comparing settings, aCCF versions or flights in a loop triggers it. The flight behind the 32 % is not in a script; the second AI check, 25 December 2026, found 64 % to 0 % on another flight, and confirmed that dask-backed data are unaffected.

**Affected.** Users whose weather is loaded in memory and labelled `%`, as ERA5 humidity is. Lazily opened (dask) data are not affected; we checked that.

**Already noticed elsewhere.** pyNEATS commit `47f4b4e` (4 November 2026) describes the same in-place division and works around it. We found no report to pycontrails and no fix there.

**Tests.** `tests/unit/test_accf.py`: 6 passed with the patch.

**Strongest reason we might be wrong.** pycontrails opens weather files lazily by default, so many users never see this.

[repros/ACCF-04.py](repros/ACCF-04.py) · [patches/ACCF-04.patch](patches/ACCF-04.patch)

---

<a id="openap-01"></a>
## OPENAP-01: OpenAP's net contrail forcing is more than 100 W/m² even when there is no contrail

**Defect.** `rf_longwave(olr, temperature)` returns the forcing of an opaque contrail and takes no optical depth (`openap/contrail.py:354`). `rf_net` adds it to a shortwave term that does depend on optical depth (line 374).

**Evidence.** The shortwave constants are those of Schumann et al. (2012) for spherical particles, and the longwave line is the first factor of that paper's Eq. 2. The pycontrails implementation of the same equation multiplies by `1 − exp(−δ·F·τ)` and by a cirrus term. The limiting case settles it: with optical depth 0, `rf_net` returns 108 W/m² instead of 0.

**Consequence**, for outgoing radiation of 240 W/m² and 220 K:

| Optical depth | Night, OpenAP | Night, full equation | Sun at 45°, OpenAP | Sun at 45°, full equation |
| ---: | ---: | ---: | ---: | ---: |
| 0.1 | 108 | 9.5 | 104 | 5.4 |
| 0.4 | 108 | 33 | 92 | 17 |
| 0.71 | 108 | 52 | 80 | 23 |

**Warming is overstated 2 to 20 times.** The day-time balance of cooling and warming is shifted towards warming, so a cost built on it would avoid contrails that are nearly neutral.

**Already reported** (second AI check, 25 December 2026): [openap issue 73](https://github.com/junzis/openap/issues/73), opened 14 December 2026, open, with the same diagnosis and a two-comment discussion of the same kind of fix. Do not file it again. The code cites no source for either forcing function; the comparison is with the pycontrails implementation.

**Affected.** Users of `openap.contrail.rf_net` or `rf_longwave`. The search of OpenAP and opentop found no internal use, so opentop's optimisation is not affected by this.

**Tests.** The patch updates one test that repeats the old sum. The suite then gives 199 passed and 2 failed; the same 2 plotting tests fail without the patch.

**Strongest reason we might be wrong.** `rf_longwave` alone could be meant as an upper bound for an opaque layer, although its text does not say so. `rf_net` cannot be read that way.

[repros/OPENAP-01.py](repros/OPENAP-01.py) · [patches/OPENAP-01.patch](patches/OPENAP-01.patch)

---

## Confirmed but left out of the six

Reproduced with [quantify_climaccf.py](quantify_climaccf.py), [quantify_opentop.py](quantify_opentop.py) or, for the last three rows, a scratch run that was not kept.

| Where | Observation |
| --- | --- |
| `climaccf/accf.py:408, 422` | The regional setting for hotspots changes only the index, not the cells used. "95th percentile over 40–60° N, 10° W–20° E" flags 91 % of that region instead of 5 % |
| `climaccf/accf.py:284` | Without solar radiation, `ac_dependent` with `unit_K/kg(fuel)` multiplies the day-time contrail term twice by km per kg of fuel; mean merged aCCF 1.70e-14 instead of 2.68e-14 |
| `openap/emission.py:51–56` | The Mach correction of fuel flow method 2 is applied to temperature and pressure as well; NOx index 4.5 % too low at Mach 0.78 |
| `pycontrails/models/accf.py:267` | For flights the resolution is set to 0.5° whatever the data. 1° weather is smoothed to 2° (contrail sum −23 % on a sample flight); the last waypoints can become NaN |
| `climaccf/weather_store.py`, `reduce_domain` | `lat_bound` with `lon_bound` always stops with an error |
| `pycontrails/models/accf.py`, `path_lib` | `nox_ei="ac_dependent"` stops with a missing-file error unless run from a CLIMaCCF checkout; the list of wide-body types also lacks B77W, B78X, A35K and B744 (read in the code) |

## Examined and rejected

- Ozone, methane and water vapour regressions, and V1.0 and V1.0A scaling: identical to the pyNEATS copy. The published papers were not reachable.
- Night function: reaches zero at 201 K as expected. Day function: sign correct for ECMWF's negative outgoing radiation.
- Factor 0.8 in the Schmidt–Appleman humidity threshold (`climaccf/contrail.py:108, 112`): undocumented in the code and manual, raises the contrail aCCF 12 % on the sample, but may be intended. **Open question** for the 2023 paper.
- Day of year from 30-day months (an open [pull request 4](https://github.com/dlr-pa/climaccf/pull/4) addresses the year length), and negative noon radiation in polar night: well under 1 % to about 2 % of the methane term, by estimate.
- Primary mode ozone factor 1.29, efficacies, pulse-to-future factors: internally consistent; values not checked against the paper.
- Saturation formulas, critical temperature and their units in CLIMaCCF and OpenAP: consistent.
- `GH` (geopotential height) accepted as geopotential: wrong by 9.8 if used, but no data source with that name was identified.
- Automatic accumulation period for outgoing radiation: fails with an error on warm small regions, not silently.
- pycontrails radiation units (W/m² against J/m²): handled correctly since a recent fix.
- opentop grid costs: per second by default and switchable, as documented.

## Not reached

Ensemble input end to end; the values in the aircraft-class table; CLIMaCCF's emission-index coefficients beyond a comparison of formulas; OpenAP's fuel module; opentop's interpolation of 4-D cost grids, replay and contrail examples; pyNEATS beyond its aCCF step; any check of the aCCFs themselves against climate models.

## How it was checked

**Read in full:** all modules of CLIMaCCF except the documentation, `pycontrails/models/accf.py`, `openap/contrail.py`, `openap/emission.py`, `opentop/_objectives.py`. **Read in the source document:** Table 5 of Lee et al. 2021, through PubMed Central. **Calculated:** all numbers above except those noted. **Read only through another implementation:** Schumann et al. 2012, from the pycontrails code. **Not reachable:** the CLIMaCCF, Yin and Matthes papers in Geoscientific Model Development. **Unknown:** how many users or publications relied on the affected paths. No avoided emissions follow from these findings.

To repeat: install the pinned commits in virtual environments (CLIMaCCF with pycontrails; OpenAP with opentop), run `python repros/<ID>.py`, apply the patch and run again.
