# Are the data findings still true?

24 December 2026. AI check, not a maintainer review. **Nothing was sent.**

**Of 25 items, 22 still stand and we found no upstream report of them. Two are fixed in upstream code but not yet in the published files, and one open question (ReEDS geothermal) stays undecided.** The hourly coal-label finding holds for January to September 2026; October to December cannot be tested yet.

This covers [pudl-units](pudl-units/), [hourly-fuel-labels](hourly-fuel-labels/), and PUDL-01 and PUDL-02 from the [triage review](oss-audits-3/TRIAGE_REVIEW.md).

## Versions checked today

| Source | Version |
|---|---|
| [PUDL code](https://github.com/catalyst-cooperative/pudl) | `1d23059`, 23 December |
| PUDL data | nightly of 22 December; latest release [v2026.12.0](https://github.com/catalyst-cooperative/pudl/releases/tag/v2026.12.0), 9 December |
| EIA-930 | [July–December 2026 file](https://www.eia.gov/electricity/gridmonitor/sixMonthFiles/EIA930_BALANCE_2026_Jul_Dec.csv), 23 December, data to 22 December, no key needed |
| [PowerGenome](https://github.com/PowerGenome/PowerGenome) and [its data](https://github.com/gschivley/PowerGenome-data) | `c143bdf`; `f8c25bd` (unchanged) |
| NREL ATB 2025 | v1.0.0 and v2.0.0 (13 November); [errata page](https://atb.nlr.gov/electricity/2025/errata) |
| [CodeCarbon](https://github.com/mlco2/codecarbon), [Google](https://github.com/GoogleCloudPlatform/region-carbon-info) | `214069c` (unchanged); `74d9bf8` |
| [ReEDS](https://github.com/ReEDS-Model/ReEDS) | `2caa2c2`, 23 December |
| [technology-data](https://github.com/PyPSA/technology-data), [PyPSA-USA](https://github.com/PyPSA/pypsa-usa) | `b888a8c`; `2293328` (unchanged) |
| [OWID CO₂ file](https://github.com/owid/co2-data) | file last committed 10 November |

## Findings

"Worth sending" means only that the problem is still there and unreported in our search. The owner decides.

| Finding | Checked today | Still present | Upstream report or fix | Verdict |
|---|---|---|---|---|
| PUDL-01 cooling-water rates about 449 times too high | `eia923.py` at `1d23059`; patch applies | yes (code) | none found | still worth sending |
| PUDL-02 false "mixed" fuel-cost labels | `helpers.py` at `1d23059`; patch applies | yes (code) | none found | still worth sending |
| PUDL-05 outage minutes in hours, 2006–2007 | `rus7.py`; data rerun | yes | none found | still worth sending |
| PUDL-06 depreciable base a million times too low | `ferc1.py` line 6139; data rerun | yes | none found | still worth sending |
| PUDL-07 dry-cooling fraction 100 times too low | `eia860.py` line 1448; data rerun | yes | none found | still worth sending |
| PUDL-08 oil heat input 100 times too low | `eia860.py` line 700; data rerun | yes | none found | still worth sending |
| PUDL-09 cooperative purchase price a million times too low | `rus7.py`; data rerun | yes | none found | still worth sending |
| PUDL-10 capacity factor in percent | `fields.py` line 939; data rerun | yes | none found (see notes) | still worth sending |
| PUDL-11 HCl rates in two units | sample of 4 row groups | yes | none found | still worth sending |
| PUDL-12 heat-input method change in 2022 | 22 December data | yes | none found | still worth sending |
| PUDL-13 real fuel price empty for 2025–2026 | `eiaaeo.py`; 22 December data | yes, 62,933 rows | none found | still worth sending |
| PUDL-14 wind and solar missing from 2025 FERC plant tables | 22 December data; metadata | yes: solar 1.2 GW, wind 8.4 GW | none found; no release-note warning | still worth sending |
| Gas counted as coal: PACE, PSCO, JEA | EIA file of 23 December | yes, January–September; later undecided | none found | still worth sending |
| PowerGenome coal at $0 | data `f8c25bd`; code `c143bdf` | yes | none found | still worth sending |
| PowerGenome carbon-capture retrofit capital cost $0 | data `f8c25bd` | yes (file unchanged) | none found | still worth sending |
| ATB residential solar O&M swapped | v1.0.0 and v2.0.0, rerun | yes, both | not on the errata page | still worth sending |
| ATB residential solar financing after the credit ends | v2.0.0, rerun | yes | not on the errata page | still worth sending (a question for NREL) |
| PUDL holds the first ATB 2025 release | code and release notes | fixed in code; 22 December data predate it | [PR 5898](https://github.com/catalyst-cooperative/pudl/pull/5898), merged 23 December | fixed: withdraw |
| PyPSA-USA uses the old large-nuclear costs | `2293328` | yes (repository unchanged) | none found | still worth sending, after checking again once PUDL releases |
| OWID land-use regional totals | public CO₂ file, rerun | in the public file, yes; fixed in code | [etl PR 7689](https://github.com/owid/etl/pull/7689), 18 December | already reported: do not send |
| CodeCarbon Google table old; Doha misspelled | `214069c`, rerun | yes | none found for this | still worth sending |
| technology-data straw boiler efficiency 3% | outputs and workbook at `b888a8c` | yes: cell is still 3 | none found | still worth sending (low priority) |
| EIA-861 Delaware incentives 1,000 times too high | EIA's 2024 file and PUDL data | yes: 13,059,429.67 thousand dollars | none found | still worth sending |
| ReEDS New England coal prices in the 2025 file | `2caa2c2` | yes: up to $1.43 | none found | still worth sending (low priority) |
| ReEDS geothermal dollar year | not rechecked | undecided | none found | needs a check; do not report as an error |

## What fixed means here

- **ATB in PUDL.** The release notes now say: "Updated NREL ATB with V2 of 2025 data, and rescue three columns that were added in 2025 but dropped on write-out." No report was planned. Until a release contains it, keep using NREL's v2.0.0.
- **OWID.** The [original note](pudl-units/OTHER_DATASETS.md#our-world-in-data) already records that OWID corrected this in [PR 7689](https://github.com/owid/etl/pull/7689). The public file has not been updated: Africa since 1850 is still 143,988 Mt against 167,578 Mt from its parts.

## Changes worth knowing

- **PUDL is adding range tests now.** Open PRs [5899](https://github.com/catalyst-cooperative/pudl/pull/5899) and [5902](https://github.com/catalyst-cooperative/pudl/pull/5902), under [epic 5866](https://github.com/catalyst-cooperative/pudl/issues/5866), are not reports of these errors. PR 5899 keeps `max_value: 100.0` for the cooperative `capacity_factor` (PUDL-10). This is a good time to send the PUDL findings.
- **Line numbers moved** in `eia860.py` (669 is now 700, 1417 is now 1448). `units.patch`, `aeo.patch`, `renewables_warning.patch`, `PUDL-01.patch` and `PUDL-02.patch` all pass `git apply --check`. We did not rerun their tests.
- **EIA has not restated July–September.** Hourly coal for the four areas in EIA's file equals PUDL's copy in every matched hour. So the earlier test still applies to those months.
- **Nevada stays corrected.** Its coal figure averaged 174–190 MW for most of November and December.
- **PACE and PSCO show no step down** from October to 22 December. This does not show how the units are labelled.
- **JEA changed level.** Coal averaged 616–637 MW in July–September, 69–230 MW from 11 October to 30 November, and 302–468 MW on 1–20 December. This could be an outage or a new label. EPA hourly data for these months are needed to tell. Check this before sending anything that says "ongoing".
- **Possible wording fix.** The draft [Electricity Maps issue](hourly-fuel-labels/REPORTS.md) says "Ongoing. Confirmed for January–September 2026". "Confirmed for January–September 2026" alone is safer.
- Electricity Maps [issue 6370](https://github.com/electricitymaps/electricitymaps-contrib/issues/6370) was closed as not planned on 20 November. It is a different problem. [PR 8919](https://github.com/electricitymaps/electricitymaps-contrib/issues/8919) concerns coal capacity, not these hourly labels.

## Scripts rerun

| Script | Result |
|---|---|
| `check.py`, `atb_check.py`, `owid_check.py`, `codecarbon_regions.py`, `reeds_check.py` | the figures we compared with the notes are unchanged |
| `check_large.py` | heat-input part rerun; HCl part on a sample only: 3,780 of 5,938 rows have a wrong rate, at 3 plants |
| `ferc_renewables_2025.py` | not rerun; the published-table totals were recomputed instead |
| `fuel_labels.py` | not rerun: too large |
| `scan.py`, `blank_scan.py` | not rerun: too large |
| `aeo_coal_check.py`, `coal_cost_effect.py`, `techdata_check.py` | not rerun; the inputs or the deciding values were checked |
| `check_patch.py`, `check_aeo_patch.py`, `check_sources.py` | not rerun |

The reruns used pandas 3.1.2 and pyarrow 27.0.0 from PyPI in a temporary environment.

## Not checked

- Fuel labels after 30 September; January–June restatements; Duke Energy Carolinas and Petersburg 3.
- The full EPA mercury and air toxics table.
- The list of 404 missing wind and solar plants, and the RUS, EIA and FERC source files.
- ReEDS geothermal dollar years and the green-pricing revenue question.
- Issue searches were by keyword and can miss a report worded differently. GitHub's rate limit stopped the last API searches for PyPSA-USA and CodeCarbon. Narrow web-page searches found nothing relevant. We did not search mailing lists, forums, or private reports to agencies.

## Second check, 24 December 2026

A second AI session compared this note's statements about upstream state with GitHub's public records the same day. This is an AI check, not review by the maintainers. It confirmed the state and dates of the cited pull requests and issues, the cited line numbers in PUDL, and that the 25 rows add up to 22 standing, 2 fixed and 1 undecided. It found nothing to correct. It did not rerun the data checks or recount rows.
