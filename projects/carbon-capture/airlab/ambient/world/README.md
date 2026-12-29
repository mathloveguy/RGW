# Moisture-swing capture in 42 climates

[All points and both years](comparison.csv) · [First experiment](BENCH.md) · [Passive work limit](BOUND.md) · [Material](METHOD.md) · [Pressure cuts](CUTS.md) · [Cassette](PLEAT.md) · [Indirect heating](PREHEAT.md) · [Water recovery](WATER.md)

**A compact wet-release geometry deserves a small transport test if lower component cost is valuable. It cannot substantiate $5/t.** For the 2025 Riyadh trace, replacing a flat sheet with a short two-ended stack lowers an illustrative subtotal from $115.75 to $55.65 per tonne delivered at 15 MPa. Charging separately for isothermal heating raises the latter to $396.14/t. Neither is an installed plant cost. The immediate decision is whether one dry fibre coupon really expels enough water when exposed to ordinary CO₂.

## Three distinct questions

| Question | Result | Practical implication |
|---|---|---|
| Could naturally changing humidity and temperature power the entire capture process? | [A closed-inventory inequality](BOUND.md) gives an upper budget for five-year media purchase. With the stated storage ranges and 1 atm release, 10 of 42 points in 2025 could leave $0.30/kg in the Fiban-scale case. None could in the 218-scale case. | Measure the whole apparatus' calorimetric and mass swings. The favourable cases are open questions. |
| Could a wet swing against backpressure exploit several different release pressures? | [A pressure-integral limit](CUTS.md) gives at least $6.06/t at 25 °C or $5.75/t at 45 °C for the proposed responses using only replacement and reversible compression. | Check one [composition step](BENCH.md), then nine equilibria only if needed. These bounds depend on the response, cycle life and pressure credit. |
| Could the same fibre run in different climates with purchased water and pumps? | [Folding the mat](PLEAT.md) reduces the area allowance. A 2023 choice of ambient or [preheated air](PREHEAT.md) passes the stated model checks in 34 points in both years. | The water cycle requires 13.24–15.41 m³/t in the 2025 selections. [Three attempts to improve the water or vacuum bill](WATER.md) provide little relief. |

Only the first question excludes imported water, power and heat. The other two deliberately relax that restriction and account for the stated components. A [published meteorological study](https://doi.org/10.1007/s10450-026-00671-6) also separates outdoor exposure from active regeneration. Its [preprint](https://assets-eu.researchsquare.com/files/rs-7782108/v1/ffb41b14-b5dd-4b21-9c46-31eb8a2a4c2b.pdf?c=1780336194#page=3) uses 50 °C, 95% RH and 600 Pa CO₂ for regeneration. Here wet pressure comes from a proposed reconstruction of [Fiban A1 data](https://doi.org/10.1016/j.cej.2025.163024), with trapped gas, wet diffusion and hourly air pressure included.

The primary model retains a large water inventory during wet release. A [second equilibrium construction](WETPATH.md) incorporates the large water loss seen in certain published CO₂ steps. The measured effect depends on the order of wetting and carbonation. Under that alternative, keeping the same stack and 2023 selections reduces the 2025 make-up water to 6.54–10.58 m³/t and the lowest heat-inclusive subtotal to $278.28/t. Reconsidering inlet heating with that alternative changes the 2023 choice in Riyadh, Phoenix and Newman. The lowest replay subtotal then becomes **$266.70/t**. This spread is a reason to measure water on the actual operating path.

## Where to test which option

Use the [global panel](../../globe/PLAN.md), [coordinates](../../globe/points.csv) and [weather provenance](../../globe/manifest.csv). The 42 points on six continents are examples, with no population or land weighting. The NASA POWER grid is not a certified site measurement. Use 420 ppm dry for every hour and require at least 74.5% annual gross recovery of incoming carbon and 99.5% dry CO₂ in each collected batch. The reference delivery step uses pure CO₂ properties. Trace contaminants, drying, storage, local water rights, grid emissions and net removal need separate assessment.

The table covers every point that met the 2023 **ambient inlet** operating and inventory criteria. These use 25–45 °C in both hours and ≤13% RH in the first hour. The second hour uses purchased water. Cycles count complete dry/wet pairs. All prices are USD/t at the common electricity comparison of $85.10/MWh. The first two price columns exclude thermal service. The next two charge the illustrative full isothermal duty at $27.05/MWh. Both of those use the stack. The last column fixes a layout in 2023 using the latter comparison, then replays it in 2025. “Ambient” still requires maintaining the material temperature against latent cooling.

| Point | Cycles 2023 | Cycles 2025 | Flat 2025 | Stack 2025 | With heat, ambient inlet | With heat, warm inlet | 2023 selection |
|---|---:|---:|---:|---:|---:|---:|---|
| Riyadh | 902 | 1,315 | 115.75 | 55.65 | 396.14 | 428.52 | Ambient |
| Phoenix | 556 | 605 | 209.91 | 82.32 | 430.14 | 443.34 | Ambient |
| Newman | 710 | 440 | 286.75 | 103.72 | 444.62 | 439.98 | Ambient |
| Calama | 229 | 138 | 695.15 | 219.33 | 610.76 | 468.04 | 35 °C |
| Santiago | 322 | 353 | 300.07 | 108.00 | 476.04 | 462.10 | 35 °C |
| Windhoek | 364 | 236 | 444.77 | 148.53 | 516.70 | 473.10 | 45 °C |
| Delhi | 45 | 192 | 606.98 | 193.71 | 538.33 | 466.23 | 45 °C |
| Urumqi | 145 | 95 | 1,196.09 | 359.06 | 701.66 | 469.97 | 45 °C |
| Cairo | 93 | 93 | 1,274.86 | 381.19 | 712.59 | 461.95 | 45 °C |
| Madrid | 72 | 59 | 1,932.37 | 565.90 | 904.99 | 493.05 | 45 °C |
| Mumbai | 67 | 57 | 2,182.75 | 636.48 | 952.45 | 566.83 | 45 °C |
| Johannesburg | 86 | 50 | 1,932.78 | 565.19 | 934.95 | 493.30 | 45 °C |
| Mexico City | 50 | 44 | 2,160.01 | 629.30 | 1,015.32 | 501.84 | 45 °C |

* **Hot dry exposure.** For Riyadh and Phoenix test distributed water delivery through short channels first. For Newman the warmer choice overtakes ambient in the replay by only $4.64/t. No transfer guarantee follows from the classification “desert”. Cairo has just 93 ambient pairs in each year.
* **Cool dry or highly seasonal exposure.** Compare indirect preheat against an unheated cartridge. Calama has the strongest passive resource ceiling but limited hours in the measured material temperature band. Delhi changes from 45 to 192 cycles between years. Using a single representative day would obscure both effects.
* **Twenty-one further points** have only the heated-inlet option in the 2023 selection. These are Daejeon, London, Edmonton, Seattle, Houston, São Paulo, Buenos Aires, Reykjavik, Oslo, Hamburg, Warsaw, Helsinki, Marseille, Casablanca, Nairobi, Cape Town, Istanbul, Tokyo, Perth, Brisbane and Auckland. In 2025 São Paulo has three ambient pairs and fails annual recovery. All others here have zero ambient pairs. For Daejeon the 45 °C case gives 928 pairs and $581/t including the heat sensitivity. Compare a different regeneration chemistry before developing dedicated air heaters.
* **Eight points have no qualifying layout in 2023.** Singapore, Manaus, Lagos and Jakarta have zero pairs even with indirect heating to 45 °C in either year. Miami, Bogota, Bangkok and Abu Dhabi have some 45 °C opportunities but fail annual recovery in the selection year. Abu Dhabi passes with 85 pairs in 2025. Do not use the second year to change that choice. Consider media with wet-air uptake data or a separately priced dehumidification stage. These are limits of this fibre and operating window.

Prior development included Daejeon, Delhi, London, Phoenix and Singapore. Among the other 37 points, **11** pass with ambient inlet and **30** with either layout in each year using the 2023 selection. Geometry and control choices were exploratory, with exposure to some 2025 outcomes. The two-year comparison is a transfer exercise, not blind validation. No local price, deployment, tested device, full project cost or removal credit follows.

## Reproduce offline

Run from this directory with Python 3 and the standard library. [Weather reader](weather_io.py) streams one site-year at a time from the [shared snapshot](../../globe/weather.csv.gz). [Summary code](summary.py) retains invalid trials as blanks with their counts and flags in the source tables. The certificate demo writes explicitly synthetic data only.

    python3 -B reservoirs.py
    python3 -B contact.py
    python3 -B cuts.py
    python3 -B certificate.py
    python3 -B replay.py
    python3 -B fold.py
    python3 -B bench.py
    python3 -B preheat.py
    python3 -B summary.py
    python3 -B wetpath.py

Use [the parent comparison](../README.md) for solar and other ambient routes and [electricity assumptions](../../energy/README.md) for tariff context. The common prices here isolate weather effects. Do not substitute a local tariff without repricing all services.
