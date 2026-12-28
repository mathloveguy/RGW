# How much heat equipment can the project afford?

[Two heat donors](REUSE.md) · [Temperature matching](../pinch/README.md) · [Annual envelope](envelope.csv) · [Every quotation limit](allowance.csv) · [Calculation](allowance.py) · [Foil](../foil/README.md) · [Light insert](../skin/README.md) · [Calculator](../output/air-cost.html)

**Request a price for delivered thermal capacity before ordering a contactor.** A small raw-metal allowance can hide a much larger heat-system bill. In the fresh 7269 foil case, the highest subtotal over sixteen annual scenarios goes from $3.82/t to $6.36/t at an electricity price of $4/MWh when adding an illustrative $210.68/kW of heat output. Even this optimistic calculation uses every operating hour at rated output and omits most of the plant. It does not prove an economic floor for other designs.

## A check that does not need a vendor-specific simulator

For each passing annual trajectory let Q be heat supplied during warm-up and hold in kWh of heat per credited gross tonne, E total electric load in kWh/t including heat pump work W, F the other priced charges in USD/t, p power price in USD/MWh, B the target, R an optional reserved cost per tonne, u the usable fraction of 7,884 hours at rated thermal output and a = 0.075 per year. Convert annual heat in kJ per dry kg to kWh per tonne by dividing by 3.6 times the annual credited kg of CO₂ per dry kg.

    K ≥ Q / (7,884 u)                         kW per t/y
    C = F + p E / 1,000 + a K b                USD per gross tonne
    b_max = (B − R − F − p E / 1,000) / (a K)  USD per thermal kW

Use the smallest K on the right to find the most generous equipment allowance. Here b is installed thermal capacity cost per kW, including equipment only to the extent the quote actually covers it. A common bid must clear the smallest b_max over all required scenarios. A negative value means that even a free heater of the modeled efficiency leaves a shortfall. At u = 0.5 the permitted price per kW halves. Heat storage and staggered beds could smooth peaks at an added cost. Treat the same thermal duty as delivered by the chosen system, with no free external source and no heat recovery. Recompute Q and W together if the duty changes.

The raw annual columns `warm`, `hold` and the tracked work are in kJ/kg of dry bed. `credit` is mol/kg. Multiplying by 0.0440095 yields kg CO₂/kg of bed. The ledger uses the same gas acceptance, inventory, 90% availability and material pricing as the underlying study. To avoid double charging, subtract tracked W before substituting direct electric heat, so E_direct = E − W + Q. The direct control assumes unit electric-to-heat efficiency and zero investment. For equal useful heat and zero direct capital, the operating tariff at equal annual cost is 1,000 a K b / (Q − W).

## Quote comparison

The [IEA HPT Annex 58 GEA CO₂ supplier sheet, page 2](https://heatpumpingtechnologies.org/content/uploads/sites/70/2022/07/hthpannex58suppliertechnologygea.pdf#page=2) indicates €200–300/kW for the system excluding integration. Its stated thermal capacity of 0.1–1.2 MW, supply 90–130 °C and return 10–45 °C describe a different use case. This supplier example does not establish performance or price at DAC conditions. The [Federal Reserve annual rate for 2022](https://www.federalreserve.gov/releases/g5a/20250106/) of $1.0534 per euro gives the illustrative range $210.68–316.02. These are nominal inputs without inflation matching. No quote, operating tariff, favorable medium cost or service guarantee has been secured.

| 7269 at 1.20 W/K per 10 g | 420 ppm, fresh foil | 400 ppm, foil with 70% of carbon sites |
|---|---:|---:|
| Thermal kWh/gross t | 1,195–1,302 | 1,405–1,543 |
| Annual heat divided by heat-pump work | 3.11–3.20 | 3.17–3.27 |
| Minimum thermal kW per t/y at u = 1 | 0.152–0.165 | 0.178–0.196 |
| Maximum common $/kW at B = 5, p = 4 | 97.89 | 55.54 |
| Same with $1/t reserved | 15.18 | −15.74 |
| Highest cost at p = 4, lower / upper supplier input | $6.36 / $7.64 | $7.18 / $8.65 |
| Highest cost at p = 12 / 30, lower input | $11.36 / $22.75 | $12.66 / $25.11 |
| Common tariff limit at B = 5, lower input | $1.81/MWh | $0.82/MWh |
| Common tariff limit at B = 5, direct control | $2.47/MWh | $2.08/MWh |
| Highest cost at p = 4, direct control | $7.27 | $8.26 |
| Equal-cost tariff for direct vs lower input | $2.915–2.952/MWh | $2.888–2.927/MWh |

Rows are extrema over eight hourly weather series at each of two release rates. They can bind in different records. The tariff limit is conditional on fixed annual operation. Low or negative prices for a few hours do not buy 7,884 hours of heat. No credit is given for discarded carbon or energy subsidies. The higher $19/t screen allows a positive remainder at $12/MWh. It still needs full installed costs and a current comparable reference.

## What a supplier or laboratory should return

1. Report gross thermal kW at measured source and sink inlet and outlet temperatures, humidity, flow, fouling state and design approach. Supply full-load and part-load power, turndown, starts, standby, cooling, pumps and defrost on the same meter boundary. Use the [Annex 58 testing guidance](https://heatpumpingtechnologies.org/annex58/wp-content/uploads/sites/70/2024/04/annex-58-task-4-report-definition-and-testing-of-hp-1.pdf#page=25) to define rating points.
2. Quote both installed systems on the measured time series, with peak connection, rails, manifolds, piping, controls, buffer losses and integration. Separate fixed capital, replacements and annual costs. State whether a delivered-heat price already includes equipment and electricity.
3. Return guaranteed hours, curtailment terms and the delivered tariff. Apply the full year to the measured source and load maps. Reject an energy-only quote as a basis for approving a demonstration. Reserve the other costs before comparing a bid.

From the study root, run `python3 -B purchase/allowance.py` after [the light-insert ledger](../skin/README.md) is available. The two tables retain all passing cases. Read their counts before using an envelope. The base, single stresses, heavier assembly and foil use the original final compression allowance. The four light-insert cases use the no-recovery real-fluid train. Restrict comparisons to the same gas boundary and response.
