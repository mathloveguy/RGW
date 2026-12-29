# Independent check of the DA3 cooling boundary

This review uses the original all-water refrigeration allowance in [refrigeration.py](refrigeration.py), [rank.py](../lift/rank.py) and the existing [annual observations from the solver](../lift/long.csv). No new process run is needed. The alternative below changes the grade at which heat is rejected. It assumes the upstream condenser can use the plant cooling utility at the simulated gas outlet temperature.

## Tighten the cold load

The [gas discharge calculation](../../sky/thermal/plate.hpp) integrates actual [post-knockout volume](../../sky/relay/unload.hpp) at each header. The [annual solver](../../sky/thermal/years.cpp) takes condenser temperature at least 298.15 K. For every cut, dry moles plus residual steam equal PV/(RT). Total dry moles are at least the released CO₂, `C`. Thus the existing outputs imply an **upper bound** on steam entering the pumps and a lower bound on prior condensation. Use the molar totals and m³ per kg of medium from the same annual row.

```python
R = .008314462618                       # kPa m3 / (mol K)
pv = high*high_volume + low*(wet_m3-high_volume)
vapor_max = min(W, max(0., pv/(R*298.15) - C))
prior_kg_t = (W-vapor_max)*.01801528*1000/(credit*.0440095*b.net_product)
shift = .00245*prior_kg_t               # GJ per tonne finished
```

Subtract `shift` from **both** `thermal` and `ring_refrigerated_GJ`. Recompute the chiller kWh, rated kW and installed allowance from the reduced duty. [Plant demand](../plant/annual.py) then restores exactly this duty to the tower. Retain the full water disposal cost, sensible allowance, bleed, Henry loss and pump work. Across the two utility systems, total duty before chiller power is unchanged. Grid savings per tonne equal `shift*(1/(.0036*cop)-a.cooling_kWh_GJ)/a.grid_eff`. Keep the original case for sites where condenser approach, cooling capacity or heat-exchanger cost rules out a warm knockout. The 2.45 MJ/kg factor is a common approximation, consistent with the [NIST steam tables](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=906704#page=5) near room temperature.

## Numerical check

These 2025 rows use material 218, cost-down plant, heat pump and design loop. I re-entered both assignments through `one()` in memory, including plant cooling, water, electrical and chiller capital. The unmodified calculation reproduced the original gate costs within $0.0001/t. The shifts below move only the minimum inferred condensate to plant cooling. Signed net is tonnes removed per delivered tonne under the same annual national grid factors.

| Site, °C and kPa | Evolved / prior minimum kg/t | Original → reduced refrigeration GJ/t | Grid saved kWh/t | Gate $/t before → after | Signed net before → after |
|---|---:|---:|---:|---:|---:|
| Cairo 98, 24/6 | 166.54 / 49.83 | 1.735 → 1.613 | 11.16 | 367.79 → 367.62 | −0.00138 → 0.00642 |
| Cairo 112, 60/18 | 153.48 / 79.64 | 0.883 → 0.688 | 17.84 | 337.90 → 337.61 | 0.10713 → 0.11959 |
| Jakarta 112, 60/18 | 382.84 / 267.06 | 1.476 → 0.822 | 59.82 | 382.01 → 379.23 | −0.02336 → 0.02158 |
| Daejeon 112, 60/18 | 263.41 / 185.08 | 1.157 → 0.704 | 41.45 | 566.93 → 562.69 | 0.42039 → 0.43824 |

Across ten 112 °C sites the median grid reduction is 29.95 kWh/t and median gate reduction $2.46/t. In Jakarta, tower and water capital rise $1.47M while the chiller allowance falls $0.88M. The two sign changes indicate fragile climate classifications. Neither constitutes a net-removal demonstration.

## Remaining checks

* `rank.py` correctly replaces the old vacuum power with DA3 electrical input plus a separately efficiency-adjusted cold purge. The service calculation accounts for loop and chiller electricity once. With a dry air-cooled skid and all-in electrical COP, outdoor rejection is `thermal*(1+1/cop)` GJ/t. Include condenser fans in that COP. No additional tower duty for chiller work is appropriate in this arrangement.
* The [manufacturer plots](../suction/SOURCES.md) report brake power. The model conservatively places even the assumed 9% motor loss on the chiller. Separate air-cooled motor losses if field data support it. Verify water inventory across the separator, bleed, entrained condensate and residual discharge vapour. Treat the [Henry estimate](https://webbook.nist.gov/cgi/cbook.cgi?ID=C124389&Mask=10#Solubility) as clean-water equilibrium exposure at full CO₂ pressure.
* If 74.5% recovery is required **after finishing**, also check `z['recovery'] * b.net_product`. Phoenix 2025, 218, 98 °C, difficult loop gives 74.466% in the cost-down case and 74.168% in engineering. Each is the sole failure among 36 previously passing annual rows for that loop and plant case. The design and lean loops retain all 36. Clearly distinguish the receiver and finished-product tests.
