# Which part of the process has to change?

[Annual breakdown](work.csv) · [Calculation](work.py) · [Primary comparison](README.md) · [Reversible reference](../physics/README.md)

**Changing the heat pump alone cannot reach $5/t at $12/MWh with the selected regeneration path and compression.** One representative 7269 history would require almost twice reversible heating COP. The implication is specific to this architecture. Change the heat duty, temperature lift, recovery scheme or energy price before paying for marginal gains in heat-pump efficiency.

## Hold the gas and heat duties fixed

Use the sixteen 420 ppm histories per response on the tracked 6/1.5 kPa schedule with G = 0.60 W/K and no store. Keep the favorable $0.30/kg, five-year and $5/m² terms. The receiver is at about one atmosphere with wet gas, with dry-basis purity calculated separately. Delivery adds a real-fluid reversible work proxy with 75% efficiency through 15 MPa. Neither case includes a complete conditioning train or verification.

| Median component in kWh/t | 7269 | 218 | 6532 |
|---|---:|---:|---:|
| Air contact fan | 38.83 | 39.10 | 54.96 |
| Wet evacuation, purge and return to 1 atm | 87.67 | 97.95 | 113.94 |
| Dense compression allowance | 82.65 | 82.65 | 82.65 |
| Tracked heat pump | 413.09 | 464.05 | 838.14 |
| Weather restart heat | 0.06 | 0.05 | 0.06 |

Medians are separate. At $12/MWh the final compression allowance costs $0.99/t. **Omitting it still leaves a median $7.28/t on 7269.** A receiver-only result is useful for an end user accepting that pressure, with its actual water and impurities specified. It is a different service from dry delivery.

| Highest subtotal at $12/MWh | 7269 | 218 | 6532 |
|---|---:|---:|---:|
| Receiver, original conversions | $7.81 | $8.57 | $17.30 |
| Delivery, original conversions | $8.80 | $9.57 | $18.29 |
| Receiver, reversible heat pump | $5.27 | $5.62 | $11.28 |
| Delivery, reversible heat pump | $6.27 | $6.62 | $12.27 |
| Receiver, ideal conversions | $4.80 | $5.11 | $9.54 |
| Delivery, ideal conversions | $5.55 | $5.85 | $10.28 |

With favorable ownership charge B and mechanical loads M, the available work for heating is (5−B)/0.012 − M − restart in kWh/t. Let H be the original heating work at half Carnot COP. Delivering the same heat across the same temperature differences would require a fraction of Carnot COP of at least 0.5 H divided by this allowance. A nonpositive allowance means that no finite COP suffices. In the slow 2025 Daejeon case, 319.44 kWh/t remains for **all electricity**. Fan, wet evacuation and compression require about 213.09. Hence 423.21 kWh/t of tracked heating must fall to roughly 106.2, a 74.9% reduction. Even perfect COP halves it only to 211.6. Across the 16 histories, the implied fractions of ideal COP for 7269 range from 1.25 to 1.99 with existing mechanics.

For the last two rows, also give the fan and all compressors unit efficiency, waive restart heat, retain existing flow losses, pressures and thermal paths, and use no extra recovered heat. Only five of the sixteen 7269 delivery cases now fit $5. No claim is made about different flowsheets using different reservoirs, heat recovery or material responses. These favorable conversions do not by themselves establish a physically realizable device.

Run `python3 -B work.py` here to regenerate the ledger. The first material selection used these same calendars. This is a counterfactual decomposition and supplies no independent performance validation.
