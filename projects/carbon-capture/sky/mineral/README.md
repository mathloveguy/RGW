# Can a thin lime layer cut the cost of outdoor capture?

[Air benchmark](../../AIR.md) · [Calculation](lime.py) · [Model](MODEL.md)

**Keep the thin coating as a test of air contact only.** Under aggressive assumptions it costs **$0.861/t** to bind outdoor CO₂ in a solid, leaving $0.269/t. The reference compressor alone needs $3.96/t of purchased electricity. This loop misses the **$1.13/t delivered** goal even with free regeneration.

Use [Keith et al., Tables 1–2](https://davidkeith.earth/wp-content/uploads/2023/10/Keith-et-al.-2018-A-Process-for-Capturing-CO2-from-the-Atmosphere.pdf#page=10) case C, $113 per gross atmospheric tonne at $30/MWh and $3.50/GJ, 2016 dollars. The 1% target becomes $1.24 at $60/MWh. Require 400 ppm air, 74.5% removal per pass, 90% utilization, 7.5% annual capital recovery and 15 MPa delivery with equivalent water and impurity limits. Exclude fuel and original geological carbon from credited tonnes. No candidate here has shown this full service.

## What a roofed tray actually captured

[Erans et al., Sections 2–3 and Fig. 3](https://dspace.lib.cranfield.ac.uk/bitstream/1826/14618/1/Carbonation_of_lime-based_materials_under_ambient_conditions-2019.pdf#page=3) report roughly 50% carbonation at 264 h for a 1 kg charge outdoors under cover, averaging 14 °C and 70% relative humidity. Their separate 168 h result used prehydrated material **indoors**. Grant pure CaO over their reported 45 × 35 cm tray. The outdoor point implies 2.49 kg CO₂/m² per pass. Repeating it immediately over 7,884 operating hours gives 74.4 kg/m²/year and **13.44 km² of exposed trays per actual Mt/year**. Stacking can save land. Air recovery, annual yield and unchanged flux through a stack remain unmeasured in this comparison.

The entire budget buys $1.12/m² installed if operation is free. At [USGS 2016, Table 5, high-calcium material sold](https://d9-wret.s3.us-west-2.amazonaws.com/assets/palladium/production/atoms/files/myb1-2016-lime.pdf#page=11), quicklime at $117.70/t takes $0.747/m² as the initial fill, leaving **$0.374/m² for everything else**. Buying a fresh charge each pass costs about $300 per tonne bound. On-site manufacture would need a separate balance.

## Move the lime against the air

A fresh coating first sees the depleted end of a channel. The most carbonated coating sees fresh air where the concentration difference can drive diffusion through its growing carbonate layer. [Criado et al. (2025)](https://doi.org/10.1016/j.cej.2025.166077) achieved 48–61% capture in an 8–10 m laboratory channel during a 35-day semi-continuous experiment. Our shorter moving layers are a design hypothesis.

Optimize gap, coating depth and air speed. Assume an installed support price per exposed m², a second price per m² of projected face including solids, and **$0.0001/m² per pass** for stripping and recoating. These are price tests without supplier evidence. Annualize the initial hydrated lime at $141.80/t from USGS, even for the high surface area grade. The rows include fan electricity and this first charge.

| Support and face, $/m² | Material | Residence, h | Contact and fill, $/t | Left for all other costs, $/t |
|---|---|---:|---:|---:|
| 1 and 100 | High surface area | 9.54 | 1.744 | −0.614 |
| 0.25 and 25 | Ordinary | 22.18 | 0.940 | 0.190 |
| 0.25 and 25 | High surface area | 24.87 | 0.861 | 0.269 |
| 0.25 and 25 | High surface area, 72 h minimum | 72 | 0.981 | 0.149 |
| 0.25 and 25 | High surface area, 168 h minimum | 168 | 1.322 | −0.192 |

The last two rows test slow chemistry. [Dostie et al., Sections 2.4 and 3, Fig. 3](https://doi.org/10.1016/j.jclepro.2025.146635) observed plateaus by 72 h at their ambient concentration averaging 452 ppm and by 168 h at 100 ppm in humidified, separate powder tests. The proposed outlet is 102 ppm. Those data do not fix the residence time of moving solids under changing concentrations.

## Close the loop before scaling

For each tonne of new atmospheric carbon dioxide, 90% molar conversion needs 1.871 t dry Ca(OH)₂. The outlet contains 2.274 t new CaCO₃ and 0.187 t residual hydroxide, with 0.409 t water liberated. Selling or burying the carbonate leaves **zero** of this tonne in a concentrated gas product. If making fresh lime from limestone, the CO₂ released upstream is geological. A removal claim would separately require a net emissions balance and durable storage.

Releasing the atmospheric tonne by recycling the solids changes the price. Transfer the mature 5.5 GJ/t fuel assumption from [Abanades et al., Table 3](https://www.sciencedirect.com/science/article/pii/S2666386423001042) and case C's fuel carbon ratio of 0.30 t per 5.25 GJ. With all combustion CO₂ retained, 1.314 t must be compressed per tonne credited. Gas plus the reference 132 kWh per processed tonne now cost **$24.45/t** before air contact, oxygen, cleanup, capital or any penalty for unconverted solids. At $60/MWh this becomes $29.66/t. The study's own mature estimate is $130.8/t in 2020 dollars including transport and storage, at different air conditions and financial assumptions. Neither transfer is a plant quote.

**Decision.** Defer a full loop pilot at this target. The cheaper contact model leaves just **8.96 kWh/t** for all remaining purchases if everything else is free. An alternative release and delivery process first needs evidence inside that budget. For a separate contact test, check 1.374 mm of high surface area hydrate on each wall of a 3.652 mm clear gap over 0.282 m at 1.03 m/s. Require 0.325 kg of new CO₂/m² within 24.9 h, outlet at most 102 ppm and pressure loss at most 4.73 Pa simultaneously. Check by inlet and outlet dry gas balances and carbon assay corrected for initial carbonate, over repeated outdoor cycles with logged weather. Matched throughput would renew **108 m²/s per actual Mt/year**. Losing even 0.102% of the circulating hydrate per pass at the assumed purchase price exhausts the $0.269/t before release. Report dust containment, support durability, downtime and losses before extrapolation.

Run `python3 -B lime.py` here to rebuild [outdoor](outdoor.csv), [channel](channels.csv) and [release](release.csv) tables. These are calculations against published experiments. No new field measurement, independent engineering review or measured climate benefit.
