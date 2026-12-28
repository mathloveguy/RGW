# Steam recovery on a continuous rotary air contactor

**Test feedwater preheating first.** The published rotor needs about 8.3 kg steam/kg CO₂ at its preferred steam setting. A paired test could save about $6.76/t gross if enough vapor survives the rotor. In a separate, much better simulated contactor, keeping the CO₂-rich and steam-rich outlets apart could save another $1.54/t relative to mixed compression **in that model only**. These savings cannot be added.

Run `python3 -B rotor.py` here to print the experimental reconstruction and thresholds and regenerate [recovery.csv](recovery.csv). The [air reference](../../AIR.md) is $113/t. Its 1% goal is $1.13/t at 15 MPa. Price delivered heat optimistically at $3.50/GJ, electricity at $30/MWh. All values below are partial utility bills. They omit cooling auxiliaries, full drying, final compression, equipment, sorbent replacement, maintenance and carbon penalties.

## What the rotor delivered

[Wu et al., Advanced Science (2026), Tables 1–2, §§2.2, 2.4 and 3.2](https://advanced.onlinelibrary.wiley.com/doi/full/10.1002/advs.202521499) tested a 42 kg PEI-coated honeycomb wheel. For their preferred steam rate use group 11 alone, 78 g/min at 106.6 °C, 1.67 revolutions/h, 844 m³/h air at 29.5 °C and 62% RH. [Supporting information, Figure S7 C–D](https://pmc-oa-opendata.s3.amazonaws.com/PMC13045267.1/ADVS-13-e21499-s001.docx) gives approximately

| Air concentration drop | Dried sample CO₂ | Product kg/kg/day | Heat MJ/kg CO₂ | Blower + motor MJ/kg CO₂ | $/t |
|---:|---:|---:|---:|---:|---:|
| 59.4% | 96.6% | 0.322 | 23.0 | 0.482 | 84.45 |

[Script](rotor.py) records bar coordinates in the original image54.png. Two pixels correspond to 0.55 percentage point, 0.002 kg/kg/day, 0.25 MJ/kg heat or 0.005 MJ/kg electricity. The 72 and 78 g/min heat bars are effectively tied. Multiplying productivity by 42/24 gives 0.564 kg/h. Heating 4.68 kg/h water from ambient yields about 21.3 MJ/kg CO₂ on that denominator. The discrepancy with the bar remains unresolved. The prototype used an electric steam generator. Pricing steam as inexpensive heat favors the concept.

Group 11 inlet ppm is unspecified. With 420 ppm dry at the same flow, humidity and temperature at 1.013 bar, only 0.612 kg/h enters, or 0.456 kg/h recovered at 74.5%. The reported concentration drop alone cannot close the carbon balance. In separate group 12, 450–600 ppm inlet, the authors report 22.03 kg product over eight 8-hour days. Daily concentration drop and dry purity fell from 59% and 94% to 53% and 88%. Neither test establishes outdoor seasonal yield.

## A test on the existing wheel

At unchanged group 11 output and steam flow, preheating boiler water from 29.5 to 85 °C needs **302 W**. Give credit only for vapor condensed down to 90 °C, allowing 5 K approach. At 1.013 bar the dry stream inferred from the dried product reading retains 0.539 kg/h saturated vapor at 90 °C, from `n_dry × MW × p_sat/(P − p_sat)`. Another 0.477 kg/h must condense at 2,282.5 kJ/kg. Require at least **1.016 kg/h inlet vapor** at the corresponding dew point, or 1.069 kg/h allowing 10% thermal loss. Exclude entrained liquid. Measure the dew point and actual preheater duty. To retain $5/t savings before capital, extra power must stay below **33 W**. Purge mass stays fixed.

## Can angular separation reduce compression work?

In the paper's **simulation**, Table S6 HRAE3 replaces the rotor with a substrate-free silica honeycomb at 25 °C, 50% RH, one rotation/h, 1/8 desorption area. Table S3 gives nominal 400 ppm. HRAE3 predicts 95.3% concentration drop, 98.7% dried purity and 0.800 kg/kg/day. Table S6 modeled wet outlet fractions imply 1.002 kg water/kg CO₂. Treat the averages as simultaneous flow fractions and separate 0.062 kg liquid at 90.1 °C. Inferred steam supply is 1.744 kg/kg. The 0.742 kg/kg gap needs measurement across air exhaust, seals, drains and rotor inventory. No recovery credit for it. Time-averaged purity need not match a ratio of flow totals.

Figure 5 motivates separating sectors **before mixing**. Hold post-separator gas mass and summed enthalpy fixed. Give the late sector 15% of dry gas and fraction b of vapor at its dew point. Infer early temperature by enthalpy balance. Cool early gas to 30 °C before compression to 3 bar. Compress late gas to 1.8 then 3 bar, removing condensate at 105 °C after each stage. Both paths finish at 3 bar, 30 °C.

| HRAE3 case | External heat MJ/kg | Total electric MJ/kg | Peak gas °C | $/t |
|---|---:|---:|---:|---:|
| Published recovery model | 2.120 | 0.536 | — | 11.89 |
| Our mixed single stage | 2.250 | 0.481 | 210 | 11.88 |
| Mixed two stages | 2.276 | 0.455 | 160 | 11.76 |
| Separated b = 80% | 2.322 | 0.347 | 161 | 11.02 |
| Separated b = 90% | 2.101 | 0.359 | 161 | 10.34 |

At 90%, water exits as 0.062 initial liquid, 0.805 hot condensate, 0.130 cold condensate and 0.006 residual vapor, rounded. Compressor work is 0.207 MJ/kg plus 0.152 auxiliaries. Any new equipment and losses must fit $1.54/t. At 70% RH HRAE4 gives $10.04/t under the same split. With ordinary HR3 at 50% RH the 80% split actually increases cost from $35.75 to $35.91/t.

Use ideal gases with aggregate heat capacity C, kmol n, inlet kelvin T and compressor work `C T [(Pout/Pin)^(nR/C) − 1]/η`. Assume η = 0.85, no motor loss. The CSV also tests 0.65. [NIST water properties](https://www.nist.gov/system/files/documents/srd/NISTIR5078-Tab1.pdf#page=2) anchor a constant-capacity approximation. Near 1 bar use 100 °C boiling plus 5 K superheat. Credit heat above 105 °C to boiling, checking sufficient heat above 110 °C for superheat. Match lower heat to feedwater intervals only with ≥5 K approach.

**Falsifier.** At 15% late dry gas the thermal crossover against mixed single-stage compression occurs near b = 83.1%. That requires early wet gas near **68.3 mol% CO₂ at 78 °C** and late gas near 7.3% at 98 °C. The ordinary rotor model in §3.3.2 instead reports 80–99 mol% water. Measure angle-resolved wet composition, flow, temperature, condensate, inlet and exhaust carbon, leakage and power in paired mixed and separated runs at 400 and 420 ppm, 25 °C and 50% and 70% RH. Reject the projected savings if the split is unavailable or changes delivered yield or purity enough to erase the benefit. Even the favorable simulated utility bill exceeds the goal.
