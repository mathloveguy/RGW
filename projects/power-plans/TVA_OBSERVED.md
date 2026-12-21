# TVA coal timing and winter service

20 December 2026. Public records and a separate AI calculation. No change to dispatch, investment, emissions or permits has been observed as a result of this work.

**Request three coal dispatch cases for each Todd County option.** Compare continuation on ordinary economic dispatch, constrained use with the same winter readiness where feasible, and dated exits with replacement energy and capacity. Hold served demand and reliability criteria fixed. Report annual plant and system CO₂, scheduled and emergency generation, cost and dates of the next irrevocable commitments, including any additional environmental controls. Show the startup lead times, minimum loads, ramping, labor, fuel and fixed costs needed to keep capacity available without routine operation. A calendar cap alone cannot establish feasible readiness.

## Historical scale

**Coverage correction, 20 December.** February 2025 has a dot in every EIA Page 1 net generation row for Kingston and Southaven (55269). EPA recorded positive operation in all 672 hours at each site. Drop only those two site-months from the EPA side of the rates. The [plant-month screen](PLANT_GAPS.md) gives the underlying observations. The complete Kingston EPA annual totals are 4.207 gross TWh and 4.217 Mt CO₂. Pairing them with eleven months of net generation previously gave 1.247 t/MWh. The table below supersedes that rate and the affected group diagnostics. Annual model results and the Cumberland-only analysis are unchanged.

| 2025, matched months | EPA gross TWh | EIA net TWh | EPA direct CO₂, million metric tonnes | EPA t CO₂ per EIA net MWh |
|---|---:|---:|---:|---:|
| Cumberland coal, 3399 | 9.795 | 9.096 | 9.327 | 1.025 |
| Kingston coal, 3407 | 3.793 | 3.382 | 3.815 | 1.128 |
| Both coal sites | 13.588 | 12.478 | 13.143 | 1.053 |
| Allen, 3393 | 6.019 | 5.845 | 2.073 | 0.355 |
| John Sevier, 3405 | 4.889 | 4.750 | 1.888 | 0.397 |
| Six gas combined-cycle sites including the two above | 32.416 | 31.558 | 12.173 | 0.386 |
| Six gas turbine sites | 3.858 | 3.235 | 2.010 | 0.621 |

The site totals use [EPA Clean Air Markets Program Data](https://campd.epa.gov/) annual apportioned facility emissions and [EIA-923](https://www.eia.gov/electricity/data/eia923/index.php) 2025 final generation, Page 1, operator 18642. Match by facility ID. EPA's [annual reporting units](https://www.epa.gov/system/files/documents/2024-10/tues_plenary_birnbaum.pdf#page=13) are gross MWh and short tons of CO₂. Multiply short tons by 0.90718474. The direct emissions are regulatory reports that may include calculated values. EIA net generation includes auxiliary fuels and refined coal at the two coal stations. The gas groups include sites producing electricity from gas with or without distillate, with only CA and CT nonzero rows (3393, 3405, 55197, 55269, 55451, 55694) or only GT (47, 3406, 7960, 55081, 55232, 55251). Mixed sites are omitted. Group rates use summed emissions divided by summed net output. EPA and EIA use different reporting systems. EPA heat input exceeds EIA electric fuel heat input by 2.84% at the coal pair and 3.57% at the combined-cycle group. Treat rates as descriptive, with no attribution of specific emissions to the marginal MWh.

A single-source cross-check using [EIA 2024 plant emissions](https://www.eia.gov/electricity/data/emissions/) gives 12.972 TWh and 13.027 Mt CO₂ for the two coal stations. For October 2025–September 2026, EIA-923 gives 9.456 TWh and 3.285 TWh net respectively, with January–September provisional. [TVA's FY26 10-K](https://www.sec.gov/Archives/edgar/data/1376986/000137698626000041/tve-20260930.htm), Item 7 “Total Power Supply by Generating Source”, reports 25.280 TWh operated coal, 4.773 TWh purchased coal, 41.949 TWh operated gas/oil and 15.110 TWh purchased gas/oil for that fiscal year. Footnote 3 allocates net pumped-storage generation across categories. Keep those categories, the plant data and the calendar-year model distinct.

## Evidence on peak versus routine use

Using the date with the largest hourly adjusted January demand in [EIA-930](https://www.eia.gov/electricity/930-content/about.html) for TVA, each station generated electricity on that date in each year. EPA gross MWh by local reporting day are aggregated, so they cannot prove output at the peak hour, additional available capacity or future availability.

| Date | EIA-930 January peak, MW | Cumberland gross GWh that day | Kingston gross GWh that day | Both, including previous and next days, GWh |
|---|---:|---:|---:|---:|
| 2024-01-17 | 34,351 | 44.55 | 22.28 | 212.95 |
| 2025-01-22 | 35,086 | 45.01 | 28.40 | 224.33 |
| 2026-01-27 | 32,685 | 34.49 | 19.45 | 157.06 |

The EPA daily series for Cumberland has 319 non-null CO₂ entries in 2025. Their sum agrees with the annual 10,281,710.852 short tons. Even selecting the 30 dates with the highest reported CO₂, **7.892 Mt (84.61%)** remains outside that selection. Outside any 90 dates the minimum is 5.331 Mt (57.16%). Rank by date's maximum EIA-930 adjusted demand instead. Outside the 30 highest-demand dates, 8.233 Mt (88.27%) remains. Expanding these dates by a day on both sides to capture neighboring operation yields 48 distinct dates and leaves 7.688 Mt (82.43%) outside. Thirty and ninety days are illustrative. This tells us that a few high-load days cannot account for annual emissions. It does not establish which operating hours could be removed. Planned outages elsewhere, transmission needs, fuel constraints and commitment rules can affect dispatch even on low-demand days.

## What happened in hours when both coal units produced electricity?

The [December 2026 DOE order](https://www.energy.gov/documents/202-26-55-order), pp. 2–3 and 5–6, describes up to 24–36 hours to start, delays after failed starts reaching 168 hours, a winter reserve deficit estimated near 1,000 MW and daily compliance notices. That motivates testing broader windows around peak days. The calculation below concerns **calendar 2025**, before that order or the new gas plant’s planned operation. It cannot evaluate compliance or predict which hours will be needed.

In the highest-demand hour, January 22 at 07:00–08:00 Central standard time, TVA demand was 35,086 MW. Cumberland units 1 and 2 reported 655 and 1,224 gross MWh. Across the year both reported positive generation in 3,767 common hours. Partial hours count. This does not establish simultaneous generation throughout each hour.

Rank days once by highest hourly demand and once by highest day-ahead forecast, using fixed Central standard time. Keep the union of the top 30 in each ranking, 33 distinct dates. Set aside those dates, the stated days before and after each one, and the first and last seven days to handle year boundaries. Winter means all of January, February and December.

| Time left after exclusions | Hours left | Both units positive, hours | Both units’ output in those common hours, gross TWh | Both units’ direct CO₂ in common hours, Mt |
|---|---:|---:|---:|---:|
| Whole year without exclusions | 8,760 | 3,767 | 6.524 | 6.286 |
| Outside two days before through one day after | 7,080 | 2,693 | 4.585 | 4.413 |
| Outside seven before through one after | 6,360 | 2,317 | 3.937 | 3.791 |
| Also excluding winter | 5,376 | 2,160 | 3.724 | 3.579 |
| Outside winter and seven days on both sides | 4,944 | 1,896 | 3.289 | 3.157 |

In the last row, taking only the lower of the two reported unit emissions in each common hour sums to 1.420 Mt. The lower unit can change by hour. None of these figures is an estimate of avoidable emissions. Even a wide window omits unplanned supply and transmission constraints. Ask for the dates, starts, minimum operation and alternative generation supporting winter reserve requirements separately from regular economic dispatch.

[Offline data](tva_concurrent.csv) · [Reproducer](tva_concurrent.py) · [2025 raw EPA archive preserved by PUDL](https://zenodo.org/records/24649313) · [EPA time convention, section 13](https://www.epa.gov/system/files/documents/2025-09/part_75_emissions_monitoring_technical_questions_and_answers.pdf#page=217) · [EIA-930 TVA workbook](https://www.eia.gov/electricity/gridmonitor/knownissues/xls/TVA.xlsx). Subtract seven hours from UTC hour ending for Cumberland hour beginning in CST. EPA unit records for station 3399 contain 17,520 coal rows. Multiplying gross MW by operating time gives 9,794,971.41 gross MWh. Directly summing hourly mass gives 10,281,710.852 short tons. Both match the separate EPA facility totals. The primary archive SHA-256 is 74f437d9f77da6a9941442cb817e427c9a884856397d7797b3ab1d8393a829f9.

```sh
python3 -B tva_concurrent.py
python3 -B tva_concurrent.py --build /path/to/epacems-2025.zip /path/to/TVA.xlsx --data /tmp/paired.csv
```

### Performance in different winters

At the highest adjusted TVA hour in December 2022, December 23 from 19:00 to 20:00 CST (33,225 MW), both Cumberland units reported zero gross production. During the January 2024 peak (34,351 MW), they reported 1,095 and 997 gross MWh. In the 100 highest demand hours of each calendar year 2022–25, both units had positive output in 61, 91, 93 and 75 hours respectively. These are observations, with no inference about forced outages or reserve accreditation. The [FERC and NERC winter investigation](https://www.ferc.gov/sites/default/files/2024-02/24_Winter-Storm_Elliot_0207_UPDATE.pdf#page=47) documents the broader outage context. Ask for coincident unit and fuel availability under a repeat of winter 2022. The [shared source script](coal_history.py) reports these checks during the [four-year reconstruction](BRIDGER_HOURLY.md#dispatch-and-reproduction).

## The comparison TVA can resolve

[TVA's February 2026 action](https://www.tva.com/about-tva/our-leadership/board-of-directors-/meetings-archive/2026/02/11/default-calendar/tva-board-meeting---february-11--2026) authorized steps to continue both coal stations alongside gas. The earlier [Cumberland](https://www.tva.com/Energy/Our-Power-System/Coal/Cumberland-Fossil-Plant) and [Kingston](https://www.tva.com/energy/our-power-system/coal/kingston-fossil-plant) decisions contemplated retiring one Cumberland unit by end-2026, the second by end-2028 and Kingston by end-2027. The FY26 10-K, Item 7 pp. 70–72, reports 1,450 MW of gas at Cumberland and 1,500 MW at Kingston under construction, targeting end-2026 and end-2028, respectively. The filing describes the permits required for simultaneous operation and TVA’s applications. These dates are targets. They do not verify commercial service. The [DOE order](https://www.energy.gov/documents/202-26-55-order) pp. 5–6 provides specific emergency terms for Cumberland for 15 December 2026 through 14 March 2027. Treat it as evidence of current concern. It does not supply the 2032 decision.

[Kingston's February 2026 supplemental EIS](https://tva-azr-eastus-cdn-ep-tvawcm-prd.azureedge.net/cdn-tvawcma/docs/default-source/environment/environmental-stewardship/nepa-environmental-reviews/kif-supplement-environmental-impact-statement-%28february-2026%29-signed.pdf) pp. ii–iii, 43–46 is a concrete precedent. The reported 1,668,738.5 short tons (1.514 Mt) of added annual CO₂ for Alternative C represents gas output with ongoing coal already in the baseline. The same section recognizes foregone coal retirement reductions. Compare the same gas and storage with and without continued coal, then account for changes in dispatch elsewhere. Do not add 2025 measured coal emissions to projected gas emissions to claim a net increase. Page iii flags potential controls for operation beyond 2034. Ask for their assumptions, costs and avoidability by decision date.

[Final IRP](https://www.tva.com/environment/final-2026-integrated-resource-plan), Vol. 1 Table 2-2 and pp. E-8–9, Vol. 2 Appendix H responses 32–33 p. H-12 distinguish expected end of life from site-specific approvals. TVA's 440 MW Red Hills coal purchase in Mississippi expires in 2032. Table 2-2's 434 MW summer reduction that year is consistent with that expiry. The row alone does not identify a specific retirement. Request the annual contract and plant bridge including replacement sales elsewhere. The coal sensitivity cases assume exit by 2034 versus continued fleet operation through 2039. Ask for plant-specific output and whether Red Hills was assumed extended.

A diagnostic for the annual dispatch request uses Workbook 5. During 2032–34 the 1C versus 1A comparison has +6.515 TWh coal, −17.401 TWh gas and +2.873 Mt direct CO₂. Holding other sources fixed and using 1.05327 t/MWh for extra coal makes the algebraic break-even displaced gas intensity 0.3944 t/MWh. The two observed gas groups straddle this. The same crude calculation gives +0.150 Mt if combined cycles are displaced or −3.951 Mt with simple-cycle turbines. These use group averages. Neither reproduces the model. Require generation, heat input, starts, net sales and imported emissions by resource for each alternative. The calculation cannot recover marginal emissions, the responsible plants or a project benefit.

## Reproduction

The Python 3 standard-library script [tva_observed.py](tva_observed.py) uses the annual source URLs and SHA-256 pins in the script and the two February entries in [plant_gaps.csv](plant_gaps.csv). Each facility’s hourly CO₂ sum agrees with its annual EPA total to 0.001 short ton. Rebuild that file with [plant_gaps.py](plant_gaps.py). Run from this folder.

```sh
python3 -B tva_observed.py --folder /tmp/tva-observed --fetch --demand /path/to/TVA.xlsx --annual tva_annual.csv
```

Remove `--fetch` for a cached run. Omit `--demand` to skip the optional load cross-check. Dynamic releases may change and will stop the pin check. EPA's public demo access has hourly limits. The optional `--demand` input is [EIA-930 TVA.xlsx](https://www.eia.gov/electricity/gridmonitor/knownissues/xls/TVA.xlsx), snapshot SHA-256 `6fb8cf5c7f05e0159a8b01e5e0ae510bd8b78f75d1ae4c543a51374ab8064563`. It uses local Central dates and adjusted demand across 8,760 hours in 2025 and checks January peak dates. The optional `--annual` input comes from the companion TVA IRP audit. The Kingston supplemental PDF in the local source cache has SHA-256 `a4cab974d7310c1e90cd6b0717e28854f9a33b5cb6db709f765f7192199118d3`.
