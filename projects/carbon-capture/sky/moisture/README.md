# How much CO₂ survives a moisture swing at useful pressure?

[Outdoor-air comparison](../../AIR.md) · [CO₂ data](fiban.csv) · [Water data](water.csv) · [Withdrawals](withdrawal.csv) · [Calculation](release.py)

**Take the first gas at the highest supported pressure.** In an optimistic model using Fiban A1 fibers, five decreasing pressures reduce wet compression from **185 to 61 kWh/t** at the same recovered amount. That still costs $1.83/t just to reach 100 kPa CO₂ partial pressure. Even the best single high-pressure cut, with no water pumping charge, requires 44.7 kWh/t. One percent of the $113/t case allows **37.67 kWh/t** at $30/MWh for the entire 15 MPa service. No air handling, pressure vessel, final drying, media, work above 100 kPa or delivery credit is included here.

## Which results are actual release measurements?

* **Wet desorption.** [Tao Wang, ECS 2011, Fig. 2](https://iopscience.iop.org/article/10.1149/MA2011-02/18/1498/pdf#page=2) plots wet ion-exchange material at 25 °C. Reading the red squares against the axes, about 67%, 80% and 96% of saturation remain at 0.35, 0.88 and 4.38 kPa CO₂ respectively. Starting even at full saturation gives only about 4% release at 4.38 kPa. Use these approximate fractions for this material only. The abstract reports about 60% remaining at 1 kPa on heating to 45 °C.
* **Vacuum and humid purge.** [Wang et al., ACS 2025, Figs. 3, 6 and 7](https://doi.org/10.1021/acssuschemeng.5c00227) observed IRA-900-C releasing CO₂ in an evacuated loop after water vapor reached 1.85 kPa. N₂ and O₂ signals rose earlier. [Fig. S11](https://ndownloader.figshare.com/files/54092596#page=16) shows additional CO₂ during a subsequent humid N₂ sweep. The 1.27 mol/kg release through 50% RH relied on continuing inert purge. The experiment does not establish sustained dry purity at that yield. At 25 °C the authors report 1.92 mol/kg uptake at 400 ppm and 20% RH versus **2.17** at 1% CO₂ and 83% RH. The latter exceeds the dry loading. Our approximate Fig. 3b interpolation at 420 ppm gives 1.89 mol/kg and about 0.37 mol/kg swing to the 1,000 ppm wet point.
* **Uptake in humid carrier gas.** [Guzzo, Wade and Schulze (2025), Tables 1–2 and §4.4](https://pure.mpg.de/rest/items/item_3654004_3/component/file_3654631/content#page=6) ran CO₂ steps in humidified N₂ through Fiban A1. The final purge used zero feed CO₂ and higher temperature and humidity. Their 57,527 ppm point measures uptake against supplied CO₂. Treating this as the endpoint of a wet release reverses the experimental path. A flowing release test must check that assumption.

## Pressure and water

Use ordinary 420 ppm outdoor air as the design feed at 100 kPa, 25 °C and 15% RH. Give every fiber the inlet equilibrium loading, 0.817 mol/kg by linear interpolation. The 74.5% removal comparison would leave about 107 ppm in the exhaust, below the 123 ppm first dry data point. This favorable calculation does not establish that removal rate, outdoor productivity or a full year of dry air.

At 80% RH, let wet loading equal each measured Fiban value at CO₂ partial pressure p. At every withdrawal subtract that loading from the preceding one. Optimize two outlets by enumerating measured pressures above the final cut. Give the collector zero trapped gas, no air, negligible gas inventory, perfect humidity control and no kinetic losses.

| Fiban withdrawal pressures, kPa CO₂ | Released mol/kg | Wet CO₂, mol% | Overhead water t/t | Selective work kWh/t | Wet work kWh/t |
|---|---:|---:|---:|---:|---:|
| 5.753 | 0.453 | 69.4 | 0.18 | 44.7 | 46.2 |
| 0.112 | 0.566 | 4.2 | 9.27 | 106.3 | 185.4 |
| 5.753 → 0.112 | 0.566 | 17.0 | 1.99 | 57.0 | 74.0 |
| 5.753 → 0.918 → 0.505 → 0.182 → 0.112 | 0.566 | 31.0 | 0.91 | 53.1 | 60.9 |

The first row represents 5.75 kPa CO₂ plus 2.53 kPa water under vacuum. At 100 kPa total with air present, the same CO₂ pressure means just 5.75 mol% CO₂. Overhead water counts co-withdrawn vapor before condensation. Net makeup also depends on recovery and water held by the media.

For water activity a, the vapor ratio is r = a pₛ/p, with pₛ = 3.167 kPa from [NIST's 273–303 K Antoine fit](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=4). For selective reversible CO₂ transfer to 100 kPa the ideal-gas work per mole is RT ln(100/p). Compressing the wet mixture isothermally to dew point first costs (1+r)RT ln(1/a). Thereafter liquid drains continuously. Total pressure P equals CO₂ pressure plus pₛ, so (1+r) d ln P = d ln p with r now varying. Adding both intervals gives

    wet work per mol CO₂ = RT [ln(100/p) + r_initial ln(1/a)].

Weight by released moles. Ignore dissolution and pump losses. To fit $1.13/t with purchased power alone, even selective transfer to just 100 kPa needs a starting CO₂ pressure of **9.01 kPa** or higher. None of these measurements tests that pressure. Higher-pressure release, external work or direct use of another gradient changes the test.

## What supplies the chemical work?

Humidity changes the hydration of carbonate and bicarbonate around fixed ammonium groups. For reversible chemical pumping from 42 Pa to 5,753 Pa, moving water from activity 0.80 to 0.15 at fixed temperature requires at least ln(5753/42)/ln(0.80/0.15) = **2.94 mol water per mol CO₂** if this is the sole work source. Air depletion and finite humidity gradients increase the requirement. Water mass moved in a breakthrough test alone cannot prove work delivery.

The [Guzzo supplement, Tables S5–S6](https://ars.els-cdn.com/content/image/1-s2.0-S1385894725038586-mmc1.docx) supplies the selected zero-CO₂ water points and ascending CO₂ steps with reported errors. Values in mmol/g equal mol/kg. The 45 °C high-humidity series is labeled 80% in S6 but 76% in Table 2. The last column in [fiban.csv](fiban.csv) is a separate approximate reading of [Fig. 13](https://pure.mpg.de/rest/items/item_3654004_3/component/file_3654631/content#page=14), each circle relative to zero with negative sign for release. Resolve only about 0.05 mol/kg. The first 25 °C step to 148 ppm displaced about 3.1 mol/kg water. The subsequent regeneration diamond is about +3.4. In Fig. 14, adding water with 150 ppm CO₂ present gives about 15.9 mol/kg water at 76% RH, while adding CO₂ to pre-wet media gives about 11.2 at 80%. These differ in sequence and humidity. A unique reversible working path remains unverified.

Run `python3 -B release.py` to regenerate the CSV using the standard library. The decisive next measurement is a descending-pressure sweep after loading from 420 ppm air, with simultaneous CO₂, H₂O, N₂ and O₂ balances through repeated cycles. Require dry composition and net recovered mass at each pressure.
