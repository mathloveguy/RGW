# What happens to the previous designs with plant costs included?

The [previous annual experiments](../../sky/assembled/README.md) were useful for selecting material responses and valve schedules. A 1% comparison of **subtotals** could not determine the cost of a plant. We preserve their physical outputs and replace their purchase assumptions.

**Even the most favorable gate estimate in this screen is about $374/t.** It transfers a hypothetical material response, uses the most favorable equipment scenario, the 2023 Delhi weather series and U.S. utility prices. It is a sensitivity, not a Delhi procurement. Among all rows even the smallest energy charge after subtracting the final dense-product compressor's direct power is $42.06/t. The full bill remains far above $5 with no need to rely on the scale-up accuracy of a single equipment item.

[Physical histories](histories.csv) · [Inputs](assumptions.csv) · [Results](prices.csv) · [Summary](tally.csv) · [Engineering sizes](sizes.csv) · [Installed accounts](plant.csv) · [Cash flow](accounts.csv) · [Substitute a price](media.csv) · [Method](METHOD.md)

## Same histories, common boundary

We price 100,000 gross tonnes of dried CO₂ delivered at 15 MPa per year, 25 years at 8% real, 85% availability, 0.5% downstream product loss, nonzero downtime and replacement, fan and heat delivery losses, controls, utilities, cleaning and maintenance, installed equipment, land, labor, contingencies, closure and financing. The medium price for the two target responses uses [cast E](../factory/README.md) only as a **price assumption**. Neither this calculation nor the year model demonstrates that any material attains the assumed uptake, releases it, resists humidity and survives the stated life. The calibrated comparator uses the previous [Lewatit model](../../sky/amine/MODEL.md) with an industrial analogue price. Column k is the rate at the hot setting. The two rates and eight histories provide sixteen rows for each design.

| 2025 USD per gross t, U.S. price assumptions, medians over the 16 rows | Gas heat, gate | Heat pump, gate | Heat pump, operating energy | Heat pump, net t per gross t |
|---|---:|---:|---:|---:|
| Calibrated resin, split | 1,360 | 1,532 | 207 | −0.039 |
| 7269 | 1,032 | 1,085 | 90 | 0.532 |
| 218 | 1,024 | 1,084 | 98 | 0.495 |

The price scenarios are common comparisons across climates. The k = 0.010/s 2025 examples below match the power and gas price regions more closely. The U.S. price is a national average. For Daejeon the electricity bill includes a demand adjustment. Installed prices and labor remain U.S. proxies in both regions. All four capture costs still contain the operating energy charge.

| 218 case | Installed plant, $M | Energy $/t | Gate $/t | Net t per gross t | $/net t including 100-mile transport and storage |
|---|---:|---:|---:|---:|---:|
| Phoenix, gas | 473 | 66 | 982 | 0.38 | 2,928 |
| Phoenix, heat pump | 488 | 93 | 1,036 | 0.52 | 2,236 |
| Daejeon, gas | 541 | 161 | 1,206 | 0.35 | 3,824 |
| Daejeon, heat pump | 557 | 146 | 1,217 | 0.45 | 2,995 |

Gas heat can cut a gross price and increase the net-removal price. For the calibrated split comparator in Daejeon in the same year at this k, both heat supplies give nonpositive modeled net removal. In these cases leave the cost per net tonne blank. A low-carbon power contract would require a corresponding new price, availability and additionality assessment.

## Which measurement should change the design?

* **Volume and air handling.** A large fraction of the initial spend is in air headers, vacuum and contactor vessels. The physical duties greatly exceed a benchtop valve or single cartridge. The calculation grants staggered operation and multiple thin beds per shell. Get pressure-flow curves, measured suction and thermal timing, header and valve volumes, peak coincident loads, and an installed quote for a representative bank. A prior year's chronological production cannot establish that the plant can meet its instantaneous demands.
* **Medium.** In the engineering cases the lowest gate estimate with a zero medium price is $934/t. This counterfactual retains change-out labor and disposal. Raising the allowed price by one dollar per kg changes the gate bill by the [tabulated slope](media.csv). A negative affordable price signals that an external subsidy would be necessary even before buying the medium.
* **Investment.** The [published engineering plant](../costbase/README.md) gives a separate reference without the novel geometry. Do not add its total to this bill. Replacing its contactors and splitting the pressure levels can reduce power and increase the installed inventory. No measured cost reduction follows from either estimate.
* **Transfer to the new wall.** The annual model assumes 476 kg/m³ packed dry mass. A channelled wall of 220 kg/m³ local sheet density has much less effective medium per volume. The price substitution in this folder deliberately holds geometry fixed. Recheck voids, kinetics, gas purity and packing before transferring the result to a sheet.

Run `python3 annual.py` with the standard library. The script reads the previous study at `../../sky` by default. Set `AIR_STUDY` to that folder if keeping the studies in separate working trees. The 64 input energy and mass transfers are checked against both [raw hardware records](../../sky/assembled/hardware.csv) and [original summaries](../../sky/assembled/quotes.csv).
