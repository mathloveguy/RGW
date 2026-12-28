# Can direct sunlight regenerate a low-cost outdoor collector?

**The prototype collected CO₂ gas. Reloading the bed took up to ten times as long as releasing it.** The best projected annual yield among three prototypes in a Daejeon weather screen is **9.12 kg per effective solar m²**, including 90% availability. Even granting perfect product recovery and free operation, installed cost must stay below **$0.61/m² at $5/t** or **$2.31/m² at $19/t**. The published media prices alone fail both tests even if sunlight is available continuously.

The [project comparison](../physics/README.md) explains the two budget sensitivities. Neither is evidence of a 99% saving against a matched installation. All costs here are threshold calculations with no water sales, subsidies or storage credit.

## What the prototype measured

[Wang et al., Nature Communications (2024), Figs. 3, 5, 6 and Methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC11554789/) passed fresh air containing 410–450 ppm CO₂ through amine resin and silica gel. The method includes humidity control. In Tianjin in May 2022 a solar concentrator heated loaded columns, using adsorbed water as the purge. A condenser removed water and the researchers measured gas volumes and concentrations. This is evidence of gas recovery beyond chemical fixation. Free wind-driven flow and year-round unconditioned outdoor operation remain unverified. The **97.7% CO₂ and 0.5% O₂** gas analysis accompanied the different electrically heated Fig. 3 sequence. Require separate assays of whole solar batches, including the initial air displacement and final purge.

[Source workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC11554789.1/41467_2024_53961_MOESM6_ESM.xlsx) · [Supplementary Fig. 15](https://pmc-oa-opendata.s3.amazonaws.com/PMC11554789.1/41467_2024_53961_MOESM1_ESM.pdf#page=21) · [Reconstructed cycles](cycles.csv)

| Resin + silica, mL | First loading / solar heating / next loading, min | CO₂ collected / credited, g | Incident Wh/m² per release | Incident GJ/t collected |
|---|---:|---:|---:|---:|
| 320 + 80 | 471 / 44.75 / 463 | 5.11 / 5.03 | 480 | 32.1 |
| 200 + 200 | 289 / 52 / 230 | 2.89 / 2.87 | 468 | 55.4 |
| 420 + 80 | 508 / 53 / 526 | 7.24 / 7.24 | 587 | 27.7 |

Use the longer loading time plus the entire heating interval. Cooling is inside the post-release record. To limit reliance on starting inventory, multiply collected CO₂ by the next loading gain divided by the preceding unloading drop, capped at one. Only one refill is visible per solar case. Repeated equal cycles are an assumption.

The [supplement, equations 3–7](https://pmc-oa-opendata.s3.amazonaws.com/PMC11554789.1/41467_2024_53961_MOESM1_ESM.pdf#page=4) gives 0.05 m² of projected black receiver and 1.9 optical gain. Use **0.095 effective m²** per bed. This is a normalization for incident energy. Survey the actual mirror, receiver, supports, spacing and access footprint separately. Integrate the solar flux by linear interpolation over the whole release, holding endpoint readings for missing edges up to one minute. In the largest case, 27.74 GJ/t incident × 63.1% conversion gives 17.50 GJ/t. Subtracting the 1.07 kg tube's heating at 500 J/kg/K over roughly 96 K leaves about 10.4 GJ/t, explaining why the published sorbent heat alone would undersize the collector.

## Annual exposure and land

Use [NASA POWER hourly direct normal irradiance](https://power.larc.nasa.gov/api/temporal/hourly/point?parameters=ALLSKY_SFC_SW_DNI&community=RE&longitude=127.38&latitude=36.35&start=20240101&end=20241231&format=JSON&time-standard=UTC) at 36.35° N, 127.38° E for 2024, plus the [same grid's hourly air data](../climate/year.csv). Full tracking and the prototype's optical gain on direct light are assumed. The source flux sensor geometry and diffuse contribution are uncertain. The 1,216 kWh/m² annual direct resource is a gridded estimate. An hourly average can hide clouds during heating.

Schedule one bed per effective aperture. At each hour boundary require the entire preceding loading interval to be free and that hour's mean beam power to match or exceed the test's mean irradiance, 665 W/m² for the largest case. Surplus is discarded. No preloaded bed starts the year. Equal-duration intervals allow earliest finish first. Check that the prior air contains enough CO₂ assuming 420 ppm dry, gridded temperature, humidity and pressure, and hourly space velocity based on both packed layers. In the largest case this gives 1.5 m³/h and 13.15 m³ per cycle. This inventory check cannot establish transfer efficiency or matched 74.5% single-pass capture.

| 420 mL case | Candidate slots before availability | kg/m²/y | km² per Mt/y at 50% effective coverage | Max installed $/m² at $5 / $19 |
|---|---:|---:|---:|---:|
| Continuous heat and full clock | 910 | 62.42 | 32 | 4.16 / 15.81 |
| Daejeon beam schedule | 133 | 9.12 | 219 | 0.61 / 2.31 |
| Same, near trial air conditions | 15 | 1.03 | 1,944 | 0.07 / 0.26 |
| Global horizontal flux substituted | 136 | 9.33 | 214 | 0.62 / 2.36 |

Only **70.3 kWh/m²/y** reaches scheduled beam cycles after the 90% factor. The near-trial sensitivity requires average loading air within 7 °C of 27 °C and 10 RH percentage points of the experiment. These are analyst filters. The horizontal substitution tests sensitivity to the light proxy and credits diffuse radiation optimistically. Actual land cover is unknown. For annual saleable yield Y in t/m² and remaining budget B in $/t, the entire installed plant may cost at most **B Y / 0.075** per effective m² with 7.5% annual recovery. Charge land rent separately or include purchased land in that cap. A 10% loss in product conditioning cuts the gross ceilings another 10%.

## The first lab decision

[Supplementary Table 4](https://pmc-oa-opendata.s3.amazonaws.com/PMC11554789.1/41467_2024_53961_MOESM1_ESM.pdf#page=26) assumes $20,000/m³ resin and $1,500/m³ silica. Grant the longest 12-year life and zero financing on media. A 420 + 80 mL charge costs $8.52. At the beam schedule, media alone cost **$819/t**. Even with continuous heat available, this bed consumes **$120/t** in media. The cheapest of the three on continuous heat still costs $90/t. These are separate component tests. Do not also include the same initial media in installed cost.

**Could faster reloading rescue the design?** For every measured solar release cutoff t, derive m(t) in tonnes by scaling collected mass by the fraction of the observed loading drop. With media cost C per bed, allowable minutes for cooling and reloading are at most

    60 × 8784 × 0.90 × 12 × B × m(t) / C − t.

Even with free sun around the clock, $5/t leaves negative time for every positive-output cutoff in all three traces. At $19/t the best 420 mL cutoff leaves **38.9 minutes**, versus 526 observed. Reserving $3.96/t for the [reference compressor](../../AIR.md) and $4.17/t for Table 4's assumed 0.5 MJ/kg blower at $30/MWh leaves **0.27 minutes** at a 49.48-minute cutoff. Even the best other bed leaves only 4.07 minutes. A partial cycle would also have to restore capacity and purity.

A public lab should first test a cheaper, repeatedly regenerable medium with simultaneous whole-batch CO₂, O₂, dew point, inlet/outlet carbon, pressure drop and aperture irradiation. For the beam schedule even the **silica alone** needs 142 slots at $19/t after both power reserves, versus 133 modeled. That narrow gap depends on weather. Replacing the blower assumption with a measurement at 70% fan efficiency permits at most **162 Pa** across the full air path after silica and compression, even granting free resin and equipment. At $5/t after compression alone the limit is 48 Pa. Meter the actual gas mass reaching specification before pricing 15 MPa delivery. No compressed, stored or net removed tonne has been demonstrated here.

Run `python3 -B solar.py` to rebuild [all limits](limits.csv) using [cycles](cycles.csv), [direct irradiance](dni.csv) and the shared air data. For the workbook extraction, cutoff search and irradiance series, save the linked workbook and NASA response locally and run `python3 -B solar.py data.xlsx beam.json`. Negative limits indicate a deficit with a free component.
