# Direct air capture

[Project](README.md) · [Reproduce](materials.py)

A point source cannot supply the service of removing dispersed atmospheric CO₂. Use a separate cost and mass balance for air. Exclude process fuel CO₂ from the denominator even if it too must be compressed.

## Equal delivery

[Keith et al., Joule (2018), Tables 1–3](https://keith.seas.harvard.edu/files/tkg/files/keith_et_al._-_2018_-_a_process_for_capturing_co2_from_the_atmosphere.pdf#page=10) model a KOH and calcium cycle at approximately 1 Mt/year nameplate. Use case C at 15 MPa, 90% utilization, 7.5% capital recovery factor, gas at $3.50/GJ and the study's dollar basis. Table 1 uses 400 ppm and 74.5% single-pass recovery. C requires 5.25 GJ of gas and 366 kWh per tonne from air. The cheaper case D assumes free oxygen and a lower delivery pressure. Require the same impurity and water limits as C before accepting a replacement. The detailed stream diagram for A cannot certify C's purity.

| Electricity, $/MWh | Case C, $/t | Target, $/t | All-electric allowance, kWh/t | Fan and compressor, $/t | Cell alone at 2 V, $/t |
|---:|---:|---:|---:|---:|---:|
| 30 | 113 | 5.65 | 188.33 | 5.79 | 36.54 |
| 60 | 124 | 6.20 | 103.33 | 11.58 | 73.08 |

The last two columns are separate tests. Reprice **only** Table 1's fan (61 kWh per air tonne) and compressor (132 kWh per processed tonne) as purchased electricity, granting one processed tonne per air tonne. Case C also captures fuel carbon and uses some internal power. This test rules out retaining those two specific loads on purchased power with no offsets. It does not reconstruct C's net electric bill.

## What an electrochemical cell must do

[Zhai et al., Nature Communications (2025), Figs. 2 and 4d](https://www.nature.com/articles/s41467-025-65332-8) report more than 2,000 hours with ambient air near 2 V at 30 mA/cm². Grant one CO₂ per electron, perfect delivery and no losses. Carbonate formation can require two electrons per CO₂. At 2 V the lower estimate for this operating point is `2 × 96485.33 / (3.6 × 44.0095) = 1,218 kWh/t`. At $30/MWh the entire target allows only **0.309 V times one electron per CO₂**, before air handling, compression or capital. A laboratory cell with ambient air has not demonstrated the reference plant's feed, uptime or product.

As a cross-check, even relaxing purity to 95 mol%, reversible dry ideal-gas separation at 20 °C takes 125.34 kWh/t before compression. For one mole of CO₂ captured set feed F = 1/(0.0004 × 0.745), product P = 1/0.95 and reject CO₂ fraction y = (0.0004 F − 1)/(F − P). With m(x) = x ln x + (1 − x) ln(1 − x), the work in J/mol is RT times `P m(0.95) + (F − P) m(y) − F m(0.0004)`. This exceeds the $60/MWh allowance for electricity-only operation without other work inputs. Heat, wind or a humidity gradient can supply part of that work. Their collection, timing and opportunity costs still count.

## Outdoor comparison

The [passive contactor check](passive/) combines an outdoor trial with separate electricity and pressure calculations. Even the favorable published electricity endpoints for conveying and release to 15 MPa cost about $5.89/t at $30/MWh, above the $5.65 target. Early withdrawal at higher pressure reduces vapor losses in a separate model. A pond loading rate alone cannot establish net delivery.

## Next test

Measure the joint wind, exposure time, mass-transfer rate and downstream withdrawal on a single installation. Close the solution mass balance and reprice the extraction energy at measured conversion.

With passive air movement and the same 132 kWh/t compressor, $30/MWh leaves **$1.69/t**. Even if regeneration and operations were free, at 90% utilization and 7.5% capital recovery this allows $20.28 per tonne/year of nameplate capacity for **all** equipment. Divide installed cost by measured yield across seasonal conditions and include the cost of reaching 15 MPa. Reprice the reference too if tariffs change.
