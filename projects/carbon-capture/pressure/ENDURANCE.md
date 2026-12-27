# Can a sorbent deliver 210,000 cycles at 66 bar?

**No matched test identified.** The twelve modeled materials are specifications. None has demonstrated 2.42 mol/kg per cycle into a 66 bar header for 210,000 cycles.

## What the measurements establish

| Test | Observed result | Limit on transfer |
|---|---|---|
| [Svante, WO 2026/105065, Ex. 2](https://patentimages.storage.googleapis.com/cc/6e/4c/8b8d1885b82b50/WO2026105065A1.pdf#page=35), [§0064](https://eureka.patsnap.com/patent/WO2026105065A1) | CALF-20 composite in 15% CO₂ and moist air, steam near atmospheric pressure and dry-air conditioning. **600,000 accelerated cycles.** [Fig. 1](https://patentimages.storage.googleapis.com/cc/6e/4c/8b8d1885b82b50/WO2026105065A1.pdf#page=45) shows about 29% and 33% local sorption capacity loss nearest the steam inlet in two separators, roughly 0–7% elsewhere sampled. | Patent application. No whole-bed mean or value at cycle 210,000. Twenty seconds each implies 3,333 h versus about 3,500 h reported. [Table 2](https://patentimages.storage.googleapis.com/cc/6e/4c/8b8d1885b82b50/WO2026105065A1.pdf#page=38) lists damaged coupons from various beds at 13.5–27.6 cm³(STP)/g versus 38.6 fresh and 31.4–39.2 after repair. No second lifetime demonstrated. |
| [Lin et al., Fig. 5A](https://doi.org/10.1126/science.abi7281) and [GHGT-15, Fig. 11](https://www.osti.gov/servlets/purl/1907123#page=110) | CALF-20 saw over 450,000 steam treatments, with CO₂ uptake checked on the terminal sample. Simulated kiln gas tests reported stable performance for over 120,000 capture cycles. | The 30 tracked thermal cycles, steam exposure and demonstration are separate results. No 66 bar delivery. |
| [Svante DOE report, pp. 11 and 55–57](https://www.osti.gov/servlets/purl/1987758#page=55) | After 2,050 h on real cement gas, sampled MOF lost about 10% capacity on average in a 50 °C, 15% CO₂ assay. The S4+ amine section lost all measurable capacity. A segmented bed lost ~36% in a different breakthrough test. | The full MOF bed retained comparable 50% breakthrough time with a broader front. Early seal debris reduced permeability by 47% and 51% in the full and segmented beds. The seal was later upgraded. |
| [Siegelman et al., p. 11781](https://doi.org/10.1039/D2SC03570G), [SI S62–S66](https://pmc-oa-opendata.s3.amazonaws.com/PMC9580483.1/SC-013-D2SC03570G-s001.pdf#page=53) | Related ee-2–Mg₂(dobpdc) pellets saw 250 cycles at 40 °C, 50 bar **feed** to vacuum, about 100 dry then 150 humid. Authors infer binderless pellet collapse and fluidization within ten. The median 40→2 bar time read from Fig. S62 rose from ~7 min on descents 1–3 to ~21 min on 8–10, then shortened. | The dry uptake step survived after correcting for about 26% glass wool contamination. Crystallinity and retained amine alone miss bed failure. |
| [Milner et al., Fig. 8](https://www.osti.gov/servlets/purl/1464144#page=26), [SI Fig. S38](https://ndownloader.figshare.com/files/9320071#page=39) | dmpn–Mg₂(dobpdc) powder, 1,000 humid 40/100 °C cycles. A 140 °C variant retained 97% diamine loading after 100 cycles. | Diamine loading differs from CO₂ delivery. Four full humid SO₂ saturations cost 21% pure CO₂ uptake, while 20 short multigas cycles cost 3% [in a separate protocol](https://escholarship.org/content/qt6s587612/qt6s587612.pdf#page=65). |
| [LBNL, Tables 3-6 and 3-7](https://escholarship.org/content/qt6s587612/qt6s587612.pdf#page=31) and [Fig. 3-24](https://escholarship.org/content/qt6s587612/qt6s587612.pdf#page=34) | Gen1 C728S1139 laminate after 24 h accelerated steam. Uptake fell 29%, tensile strength 39–40%. IPACK167 using this formulation lost ~32% breakthrough capacity at 12% CO₂ over five test days. | Short steam regeneration, four dry feed days and one wet. The coating itself was only 250 kg/m³ before allowing for channels and binder dilution. |
| [Choe et al., attrition test and SI Figs. 27 and 35](https://doi.org/10.1038/s43246-020-00109-8) | Alumina-bound Mg₂(dobpdc) beads showed ~0.6% attrition index in five hours of dry air. After functionalization and coating, uptake held for 100 cycles without oxygen. With 5% O₂ it fell from 9.96 to 9.52 wt% over 50 cycles at 80/140 °C. | The 30–70 μm beads are much smaller than the 525 μm proxy. Water was tested separately. The 4.4% change cannot establish long-term drift. |

Oxidation is material-specific. [A separate e-2 variant, Fig. 2](https://doi.org/10.1021/jacs.5c07551) lost about 15% uptake over 60 days in dry ambient air. No such rate is assigned to the proposed materials.

## Compare the actual duty

The model gives 1.219% inlet water at 34 °C, about 23% RH. At 0.0352 mol H₂O/mol CO₂ the ideal 66 bar product averages 2.24 bar water and 63.76 bar CO₂. For the earlier dry proxy of 59.67 bar CO₂ fugacity, moving from 0.323 bar at 34 °C to 145 °C requires 50.2 kJ/mol at equal loading before driving margins. Extrapolating [CALF-20's 35.04 kJ/mol](https://www.sciencedirect.com/science/article/pii/S2949908926000142) unchanged gives only 12.3 bar fugacity. The measurements stop at 25 bar and 373 K in dry gas.

At 1,155.84 s, 210,000 cycles require **67,424 operating hours** including 17,553 h of hot contact and 22.37 tonnes of gross CO₂ per kg. The accelerated run lasted only one fifth of the required hot contact time, and would need 0.847 mol/kg per cycle to match cumulative uptake.

## Maintain throughput as the bed ages

Assume $300 per installed kW/K, $6/kg, 320 kg/m³ active solid, shared cooling and zero void reloading. Remove the $0.25/t placeholder. Size inventory for terminal contact times at fixed working swing and throughput. Keep other duties unchanged.

| Assumption | Seconds | Solid, t | Media, $/t | All additional costs allowed, $/t | Installed ceiling per m³ of bed |
|---|---:|---:|---:|---:|---:|
| Original 231,914 cycles | 1,156 | 387 | 0.340 | 0.303 | $1,998 |
| 210,000, no fading | 1,156 | 387 | 0.386 | 0.256 | $1,693 |
| 210,000, 5% terminal equilibrium loss | 1,249 | 418 | 0.401 | 0.241 | $1,472 |
| 210,000 aligned to ten years, up to 6.19% loss | 1,276 | 428 | 0.375 | 0.267 | $1,598 |
| Nine years or 210,000, whichever comes first, 10% loss | 1,387 | 464 | 0.464 | 0.178 | $980 |

At 210,000 cycles with no fade, $5.584/t before open items leaves **$2.05m installed for everything else** at benchmark upkeep. Buy whole lots at years 0, 9.055, 18.110 and 27.165. Separately replacing just 1% every 3,500 operating hours instead of every 210,000 cycles adds $0.050/t. This interval is hypothetical.

Slowing the cycle cannot recover much. With n lots and cycle time s, discounted media cost is proportional to s(1−exp(−nds))/(1−exp(−ds)), with d = 0.00049777/s. Both factors s/(1−exp(−ds)) and 1−exp(−nds) increase. At the four possible minima of 1,156, 1,276, 1,915 and 3,829 s the charges are $0.386, $0.375, $0.431 and $0.622/t. Ten-year lots save $0.011/t yet need 10.4% more pressure volume.

**Separate pressure shell and switching sensitivities.** For the fixed 1,156 s case [the SSLW barrel proxy](https://idaes-pse.readthedocs.io/en/latest/_modules/idaes/models/costing/SSLW.html#SSLWCostingData.cost_vessel) at 140 MPa stress index, $1.889/lb and full bed volume adds $0.461/t. Even **one fill for 30 years** gives $5.846/t before valves. This narrow miss depends on the price and packing assumptions.

The discounted [NREL 101D transfer](https://www.nrel.gov/docs/fy06osti/39943.pdf#page=44) assumes 2005 dollars and 52,000 lb per vessel. At eight modules with 210,000-cycle media, add $0.219/t shells and $0.586/t dated gas switching for **$6.389/t**. Undated switching at $0.301/t gives **$6.104/t** and would require media at **$1.89/kg or below** with no further spending. These use the switching study's 66 bar size rows with two transfer branches and valve life of one million cycles. No working transfer schedule has been established.

At 458.3 and 300.9 s, there is no kinetic margin. Use x = 1/(exp(t/τ) − 1) with the borrowed dry rate constants. Minimize total contact time with x₁ + x₂ = 3(1 − loss)/2.42 − 1. The 6.19% limit at 1,276 s corresponds to 0.0304% fade per 1,000 cycles under constant proportional loss. Track section CO₂ delivery, water, hot residual, pressure drop, attrition, contaminants, purge, purity and recovery over cycles and elapsed time. Charge repairs and downtime.

## What a short trial can resolve

Our [figure readings](results/trace_check.csv) of Milner Fig. 8 give about 10.13 then 9.99 g per 100 g combined CO₂ and water swing near cycles 820 and 980. The latter is 2.27 mol/kg if all CO₂. The apparent difference ranges from 0.13 to 0.17 g/100 g across pixel thresholds, the two axes and [Fig. S36](https://ndownloader.figshare.com/files/9320071#page=37) of the same run. The authors describe this as steady. These readings cannot separate irreversible loss from water or drift. At the 6.19% lifetime allowance a proportional 160-cycle shift would be just 0.00049 g/100 g, **0.037 pixel** on the blue axis.

At 32.28% CO₂ and 95.30% bed capture, 1 ppm inlet SO₂ supplies 1.65 mol/kg over 210,000 cycles. [Parker et al., Figs. 2–3](https://doi.org/10.1021/jacs.2c07498) measured **adsorbed** SO₂ of 1.4 ± 0.3 mol/kg at 30 ppm, 14% CO₂, ~2% water and 40 °C. Uptake fell to 0.2 mol/kg [by saturation four](https://ndownloader.figshare.com/files/37931926#page=7). CO₂ capacity losses slowed. [NETL §3.1.1.1](https://www.netl.doe.gov/projects/files/AnalysisofCarbonCaptureRetrofitsforCementPlants_033123.pdf#page=44) specifies below 1 ppm for its solvent process. The new bed inlet needs measurement.

As a stress test, the ten-year aligned case allows 0.186 mol/kg equilibrium loss if all degradation comes from contaminants. At one CO₂ site lost per irreversibly captured impurity, this means at most 112 ppb of effective irreversible dose averaged over the feed, or 16.6 ppb if confined to the first 14/95 of active solid. These are conditional dose limits. Measure impurity slip, reversible binding and spatial damage before specifying a guard bed.

Run `python3 -B model/endurance.py` for [the scenarios](results/endurance.csv) and `python3 -B model/diagnostics.py` for exposure, figure readings and pressure checks. Both use the earlier 66 bar row and its kinetic and financing assumptions. To repeat the optional digitization with Poppler, save the linked Milner manuscript and supplement as `paper.pdf` and `si.pdf`. The script compares paired windows near cycles 810/830 with 970/990. The calculations and public evidence review are AI work. No new physical test was performed.

```sh
pdfimages -f 26 -l 26 paper.pdf main
pdfimages -f 37 -l 37 si.pdf supp
python3 -B model/trace_check.py main-000.ppm supp-000.ppm
```

## Local repair and actual operating hours

The concentration of damage near the steam entrance motivates [a replaceable front section](results/segments.csv). Assume 10% of the solid is exposed. Replace that share every 210,000 cycles and the rest every ten years at the old period. The gain versus replacing everything at 210,000 is **$0.0416/t**. If the remaining 90% never needs replacement, the gain reaches $0.1785/t. A local 30% loss would require an extra 16.6 t at constant local capacity per unit of fresh mass. Neither the 10% exposed fraction nor that replacement response has been measured.

The [new nine-module calculation](PULSE.md) has a different period. At 1,780 s, 210,000 cycles require 103,833 operating hours. Reaching ten years costs 150,593 cycles. Requiring ten-year replacement despite longer cycle life misses the budget. For a targeted durability screen measure CO₂ delivered per kg, trace water, inert leakage, pressure drop, delamination, fines and local loss by layer. Use full exposure time, gas composition and pressure range alongside the cycle count. A test must establish usable working capacity and outlet quality at the required throughput. Remaining crystalline fraction or total weight swing alone cannot do so.
