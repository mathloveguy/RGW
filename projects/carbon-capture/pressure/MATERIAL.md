# Can a loaded bed deliver CO₂ at 66 bar?

**No matched release test was located.** The strongest comparable supported-amine test found here reached roughly 10 bar. Heating a closed carbonate charge can exceed 66 bar under different conditions. The candidate dmpn–Mg₂(dobpdc) retains too much CO₂ in every extrapolation tested. The alternative ee-2 warrants a direct hot desorption measurement because two extrapolations give incompatible answers.

## What flowed

* [Veneman et al., pp. 2101–2103 and Fig. 2](https://ris.utwente.nl/ws/portalfiles/portal/519019935/1-s2.0-S1876610213003329-main.pdf#page=3) loaded TEPA supported on PMMA with 6.7% CO₂ in nitrogen at 1 bar and 40 °C. A regulator held backpressure during release. The authors report tests up to 10 bar and about **0.6 mol/kg at 5 bar and 140 °C**. They recovered the balance after lowering pressure to 1 bar. This is direct evidence of partial pressurized recovery. It lacks a wet 66 bar balance.
* [Alstom, p. 8](https://www.mcilvainecompany.com/Decision_Tree/subscriber/CO2DescriptionTextLinks/AlstomMountaineer.pdf#page=8) reported about 21.7 bar absolute upstream of compression at 88.6% average capture with pumped chilled ammonia. [Siegelman et al., Fig. 6](https://doi.org/10.1039/D2SC03570G) used up to 70 bar on the **feed** side of a methane purification test.
* [Srinivasan and Dutta](https://doi.org/10.1007/s10450-019-00163-w) studied two-stage thermal compression with activated carbon up to 80 bar in a Brayton power cycle. CO₂ circulates as the working fluid. That calculation provides no discharge balance from wet flue gas.
* [Bourcier et al., Figs. 3–5, pp. 2547–2550](https://doi.org/10.1016/j.egypro.2017.03.1412) measured closed autoclave pressure over sodium bicarbonate and water. They subtracted water vapor pressure and report crossing 74 bar CO₂ near 185 °C at a water to bicarbonate mole ratio of 3.2. The [earlier measured red curve, slide 21](https://www.netl.doe.gov/sites/default/files/2018-12/J-Stolaroff-LLNL-Advanced-Manufacturing-for-New-Solvents-2016.pdf#page=21) reads about **17 bar at 145 °C** and 66 bar near 185 °C. The much higher gray curve is a calculation that suppresses conversion and liquid water.
* The same [paper, §2](https://www.researchgate.net/publication/319194320_Achieving_Supercritical_Fluid_CO_2_Pressures_Directly_from_Thermal_Decomposition_of_Solid_Sodium_Bicarbonate) modeled a 25 wt% carbonate solution exposed to saturated 12% CO₂ at 40 °C. It predicted 65 bar CO₂ plus 3 bar steam at 140 °C **before withdrawal**. Its 2.4 mol/kg solvent required depressurization to 4 bar total, including just 1 bar CO₂. The separate 210 °C model gave 2 wt% CO₂ at 80 bar, about 0.45 mol/kg solvent. The assumed 151 °C steam source cannot supply 210 °C directly.

## What must leave the solid

Use the 12 sections of the 34/145 °C budget. The conditioned bed inlet and exhaust CO₂ partial pressures are 0.32279 and 0.02227 bar. At 66 bar absolute the pure CO₂ fugacity is 59.669 bar. With 0.0352 mol water per mol CO₂, a forced gas calculation gives 57.660 bar CO₂ and 1.784 bar water. These are chemical-potential inputs. They do not establish phase stability or a flowing composition.

For 3.00 mol/kg rich loading and 2.42 mol/kg delivered, at most **0.58 mol/kg** may remain before charging any hot gas space or losses. A monotone equilibrium must therefore permit unloading through 1 mol/kg. For a fixed loading put H = −Δh and S = −Δs, both positive. With consistent energy units use

    ln(f / 1 bar) = (S − H/T) / R.

This extends a low-pressure adsorption fit by substituting fugacity for pressure. It assumes constant H and no hysteresis or hydration shift. The 12 ideal steps in the budget instead require individually chosen pairs from **55.50 kJ/mol and 168.6 J/mol/K** through **80.23 and 227.7**, putting each transition at 0.8 times section outlet pressure when cold and 1.25 times pure product fugacity when hot. Mean H is 61.86 kJ/mol. A heat value alone does not locate a step.

[Milner et al., SI Table S3](https://ndownloader.figshare.com/files/9320071#page=29) give 12 paired values at 1 mol/kg. Applying the equation to the rounded central values yields the following pressures. All 12 projections fall below 57.66 bar. New measurements can change those projections.

| Diamine | H, kJ/mol | S, J/mol/K | 34 °C, bar | 145 °C, bar |
|---|---:|---:|---:|---:|
| ii-2 | 40 | 128 | 0.765 | 48.89 |
| dmpn | 74 | 204 | 0.0118 | 25.82 |
| ee-2, earlier fit | 49 | 141 | 0.108 | 17.54 |

The first also requires more CO₂ pressure than exists at the cold inlet. [Siegelman et al., Eq. 1](https://static1.squarespace.com/static/593835b1e4fcb5dcf29e4a66/t/5a09c3914192029150accb2c/1510589333989/39.pdf#page=4) used only two isotherms for ii-2. For dmpn, holding the central 40 °C reference of 0.02053 bar fixed while varying H from 73 to 75 gives 23.44–28.43 bar at 145 °C. This sensitivity avoids treating correlated slope and intercept errors as independent. No statistical coverage is implied.

## dmpn residual

Reading [Milner SI Fig. S7](https://ndownloader.figshare.com/files/9320071#page=11) independently at 1 mol/kg and fitting ln p against 1/T at 40, 50 and 60 °C gives H = 74.36 kJ/mol and f₁₄₅ = 26.20 bar. At 0.58 mol/kg the corresponding f₁₄₅ is 20.79 bar. Including the 75 °C point gives 18.80 bar, or 15.58–22.69 under independent plot-reading shifts of ±2 pixels for the fitted lines and ±4 at 75 °C. Reaching 57.66 bar from the 75 °C reading at that loading would take a 92.2 kJ/mol mean slope. At 0.49 mol/kg the [reported 1 bar at 100 °C, SI §6](https://ndownloader.figshare.com/files/9320071#page=30) would require 116.9 kJ/mol up to 145 °C. The cited 71.5 kJ/mol averages over a different loading interval.

Use the [Hughes et al. model, Eqs. 6–13](https://escholarship.org/content/qt7349t41m/qt7349t41m_noSplash_c459b923821961b1df3eddbd57e5f112.pdf) and [SI Table S3](https://ndownloader.figshare.com/files/27140806#page=7) as a separate stress test. Grant the entire bed the inlet equilibrium uptake of **3.209 mol/kg**, exceeding the 3.00 design basis. Keep its first term and vary the second using the project's existing continuations.

| Second term at 145 °C | Dry residual | Wet residual | Wet swing | Dry f at 0.58 mol/kg |
|---|---:|---:|---:|---:|
| Literal fit, saturation term collapses | 1.833 | 1.832 | 1.377 | 23.54 bar |
| Anchor at 100 °C, shift by 71.5 kJ/mol | 2.956 | 2.936 | 0.272 | 15.84 |
| Anchor at 120 °C, same shift | 2.865 | 2.848 | 0.360 | 16.56 |

All loadings and swings are mol CO₂/kg. Varying the 100 °C shift to 50–85 kJ/mol gives −0.195 to 0.520 mol/kg. A negative result means the assumed hot state favors uptake. With independent water sites the hot solid would hold 1.451 mol H₂O/kg versus 1.296 cold, already inconsistent with net water export. The project's associated-water examples with m = 3, ν = 2 and 47 or 60 kJ/mol give 6.10 or 3.37 mol H₂O/kg hot and change the CO₂ residual by less than 0.001. Their single calibration point cannot validate a wet high-pressure cycle. The table gives conditional equilibrium differences before void filling, transient losses or water balance closure.

## ee-2 branch conflict

Use [Siegelman et al., Fig. 5a](https://doi.org/10.1039/D2SC03570G) for open desorption markers and the [SI Fig. S22 spline](https://pmc-oa-opendata.s3.amazonaws.com/PMC9580483.1/SC-013-D2SC03570G-s001.pdf#page=17) for dry adsorption. At 0.58 mol/kg the respective pressures are about 0.0136, 0.0574 and 0.139 bar on release at 25, 40 and 50 °C and 0.0472, 0.114, 0.232 and 1.126 bar on uptake at 30, 40, 50 and 75 °C.

| Fixed loading, mol/kg | Uptake fit at 145 °C | Release fit at 145 °C | Branch crossing |
|---|---:|---:|---:|
| 0.58 | 40.2 bar | 74.8 bar | 85.5 °C |
| 1.00 | 53.8 bar | 81.9 bar | 89.1 °C |

The release fit at 0.58 predicts 59.2 °C at 0.30 bar, close to the dry heating trace in [SI Fig. S42](https://pmc-oa-opendata.s3.amazonaws.com/PMC9580483.1/SC-013-D2SC03570G-s001.pdf#page=36). The humid trace continues gaining mass as heating begins. The uptake fit at 1 mol/kg gives 64.84 kJ/mol, consistent with the newer paper's 65 ± 1. At 0.58 the ±2 pixel ranges at 145 °C are 36.1–44.7 bar on uptake and 64.9–86.2 on release. Both projections together reverse the observed branch order. A spline near a steep step and different experiments can distort the fit. To maintain conventional branch order at 57.66 bar, the 75–145 °C uptake slope must average at least 68.1 kJ/mol at 0.58, rising to 71.9 with the specified release margin. A single extrapolated release branch cannot validate 66 bar.

**Decisive measurement.** Measure both directions on the same shaped sample at 145 °C and the specified CO₂ and water fugacities. Resolve CO₂ and water independently. Report absolute uptake with blank, buoyancy and gas-volume corrections, uncertainty bounds, conditioning history, inlet loading and the residual after a finite hold. A candidate surviving that test still needs net withdrawal across a 66 bar regulator with inlet, recycle, residual inventory, purity, time and heat accounted for together.

Run `python3 -B model/sorbate.py` in this directory for inputs, projections and residuals. The script stores the plot coordinates and axis scales. The optional `--heos` flag checks the assumed hot gas with CoolProp 7.2.0. [Water and finite step widths](SLOPE.md) test the idealized series separately.
