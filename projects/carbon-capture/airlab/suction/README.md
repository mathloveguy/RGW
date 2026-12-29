# What the vacuum train would have to do

**Obtain a joint flow, power and purity guarantee.** A bank of catalogue pumps can look cheaper than the volume allowance in the low-cost plant case. The corresponding electrical load can be several times higher, and a dry screw pump can dilute the collected product with its own seal gas. No manufacturer curve here qualifies a complete wet CO₂ system.

For example, the [short synthetic weather experiment](../lift/PLAN.md) at 112 °C, drawing first at 60 kPa and then at 18 kPa, gives the most favorable of the examined 218 schedules for this vacuum comparison. Even its least expensive pump account below is about **$14.6/t**, before the rest of the plant. Electricity alone for that pump selection exceeds $8.9/t at $85.10/MWh. The partial comparison omits a separate cold evacuation train. These results test specific off-the-shelf families, with no universal lower bound on future vacuum technology.

## A decision for the next design

1. Keep the higher release pressure as the lead engineering option **conditional on measured sorbent life and recovery**. It reduces the duty even when the pump model changes. A liquid ring package warrants a quotation if 15.6 °C seal water and corrosion control are practical. A dry claw package deserves a parallel wet-service quotation where water is scarce. Busch [reports using MINK claw pumps in Climeworks DAC](https://www.buschvacuum.com/us/en/news-media/climeworks-receives-innovation-in-vacuum-busch-award-2021.html). That establishes a family precedent. The exact machine, seals, vapour handling, cost and power in that installation remain unknown.
2. For deep vacuum, request a Roots booster with a matched backing pump at **each steady pressure**. Retain 1.5 kPa only if there is a measured gain in usable capture. A 5 °C knockout can leave the entire water load in the gas at this pressure. A liquid ring pump with a 3.33 kPa ultimate pressure cannot cover this cut alone.
3. Verify dry CO₂ **after** seals, gas ballast, interstage drains and drying. Do this before trusting recovery or booking pipeline delivery. Condensing steam removes none of the admitted nitrogen. Ask for simultaneous guaranteed inlet m³/s at each absolute pressure, package kW and dry product quality, including bleed, purge and leakage.

### What changed in the estimate

These paired results use the same simulated wet collection volume, cost-down finance and $85.10/MWh US electricity price. The two allocations in [lift_check.csv](lift_check.csv) put the unassigned gas volume on opposite pressure headers. Values describe the endpoints of this sensitivity. Extra purge, water treatment, separators and most utilities still need pricing.

| 218 pressure program, kPa | Equipment | Installed units including spares | Purchased, $M | Installed allowance, $M | Grid kWh/t | Pump account $/t |
|---|---|---:|---:|---:|---:|---:|
| 6 / 1.5 | Dry screw DV800 | 828–842 | 40.0–40.7 | 81.8–83.2 | 499–588 | 156–166 |
| 24 / 6 | DV800 | 216–219 | 10.43–10.58 | 21.35–21.64 | 201–232 | 46.8–49.8 |
| 24 / 6 | Liquid ring DA3 | 781–794 | 6.86–6.97 | 14.03–14.26 | 322–333 | 47.4–48.0 |
| 60 / 18 | DV800 | 67–68 | 3.24–3.28 | 6.62–6.72 | 87–89 | 16.7–17.0 |
| 60 / 18 | DA3 | 222–226 | 1.95–1.98 | 3.99–4.06 | 106–109 | 14.6–15.0 |
| 60 / 18 | Dry claw MM1142, motor proxy | 300–306 | 3.69–3.77 | 7.56–7.71 | 104–105 | 19.3–19.7 |

The [original wet-volume cost model](../lift/assess.py) budgets $13.36M and 34.91 grid kWh/t for the last pressure program. Its comparable vacuum account is $21.51/t. The DA3 alternative saves only $6.51–6.92/t before a seal-water loop of 143–144 m³/h, discharge separation, higher electric-service capacity and any required upgrades. These figures are **circulation**, distinct from withdrawals. Replacing the $7,839 DA3 pump-head price by the $22,538 DB4 material sensitivity with the same motor multiplies the purchased and installed figures by 2.55. With the original curve held fixed this more than uses up the apparent saving. Require a matched materials and duty quotation.

The DV800 case allows only about **10 standard L/min per operating unit** of added non-CO₂ at a 99.5% dry acceptance threshold, even granting pure feed. If the nominal 22 standard L/min exhaust seal flow enters the product, its dry CO₂ fraction is about **98.91%**, before any air ballast or feed impurities. Even granting continuously divisible units and the faster of the two pump speeds gives at most 98.94% under that mixing assumption. The original 6 / 1.5 case gives only about 89% by this latter test. Actual routing and dilution require measurement. These are conditional failure tests. No authorization to turn off the purge or change its gas is implicit.

## Single-pressure comparisons

The wet cases below use [continuous.csv](continuous.csv). Incoming steam is 0.50 kg per kg CO₂. Cool to 25 °C and knock out liquid, discharge near atmospheric pressure. At 100,000 t/y and 90% availability the CO₂ rate is 12,684 kg/h. The screw-pump screen includes 20% capacity margin and 3% spares rounded up separately. Pilot and commercial estimates use identical equipment for a transparent scale check.

| CO₂ kg/h | Inlet kPa | Actual suction m³/s | Running equivalents | Units installed | Purchased, $M | Installed allowance, $M | Pump kWh/t at fractional load |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | 1.5 | 0.232 | 1.11 | 3 | 0.145 | 0.296 | 1,067 |
| 10 | 6 | 0.055 | 0.28 | 2 | 0.097 | 0.198 | 397 |
| 12,684 | 1.5 | 293.9 | 1,410 | 1,743 | 84.17 | 172.26 | 1,067 |
| 12,684 | 6 | 70.05 | 352.5 | 437 | 21.10 | 43.19 | 397 |

The 10 kg/h, 6 kPa example needs one live pump and one spare. The idealized load fraction gives 3.97 kW. A full-speed 14.3 kW machine with bypass would instead charge 1,430 kWh/t. Price a smaller machine and get a turndown curve. For large banks, the fractional and integer running estimates almost coincide.

The [pre-cooling comparison](precooling.csv) makes the trade visible. At 6 kPa a 5 °C second knockout followed by warming to the same 25 °C suction temperature reduces actual volume from 5.52 to 3.05 m³/s per t/h CO₂. The apparent screw-pump saving is 178 kWh/t. Condensing the additional 388 kg/t costs roughly 268 kWh of heat rejection per tonne just for phase change. The implied refrigeration COP for operating-electricity parity is 1.51 before sensible cooling and auxiliaries. That figure rises to 3.93 at 24 kPa and 9.19 at 60 kPa. At 1.5 kPa this mixture's water partial pressure is 0.825 kPa, below even the 5 °C saturation pressure. No water condenses there. Charge only incremental refrigeration and a new condenser against a plant already carrying a heat rejection allowance.

### What the comparison tests

* [plant_check.csv](plant_check.csv) takes the lowest US heat-pump gate cost under `cost_down` for each of four [legacy process arms](../plant/prices.csv). It gives the entire collection to the highest pressure, averages the steam and takes the reported minimum receiver purity as a single gas composition. This is a deliberately simplified stress case. The 218 Delhi 2023 calculation at 6 kPa gives 50.7 m³/s wet versus 33.1 m³/s dry. A DV800 bank needs about $31.2M versus $34.8M budgeted, but 3.65 MW during average operation versus 1.23 MW budgeted. The wetter single-pressure Phoenix case instead exceeds even the capital allowance by 96%. The single arm's minimum recorded purity of 0.99487 already falls below the 0.995 cut. The negative remaining dilution allowance is intentional.
* [netl_flow.csv](netl_flow.csv) reprices the 5.919 m³/s **inferred** cooled suction at 40 kPa as a single bank, with no spare or peak uplift. A DV800 bank gives 32 units, $1.55M purchased, $3.16M installed and about 680 kW at fractional loading. DA3 gives 110 units, $0.97M purchased, $1.98M installed and 854 kW. The reference large centrifugal train carries $16.57M and 385 kW. The comparison illustrates scope and efficiency differences. It cannot validate replacing an integrated vacuum compressor by bare modules.
* [rates.csv](rates.csv) supplies actual gas pumping speeds, duty, utility flow and cost per m³/s, excluding spare and rounding. At 6 kPa the DV800 allowance is $0.497M/(m³/s) and 72.0 kW/(m³/s). The DA3 allowance is $0.338M/(m³/s) and 120.7 kW/(m³/s). The existing cost-down volume term is $1.050M/(m³/s). The apparent room in the vacuum account is also the budget for missing package scope.
* [roots.csv](roots.csv) rejects the shortcut of counting a booster's peak speed as continuous capacity. At 12 kPa even the optimistic 50 Hz matched-pair capacities miss the purchase-price break-even for both evaluated boosters. At 1.5 kPa the WH2500 might improve purchased cost per actual m³/s by up to about 27% under the screen. Require a wet pressure curve and combined kW before awarding any saving.

## Use the calculation

Run `python3 -B examples.py` here to reproduce the CSV files from the adjoining plant and lift tables. Python's standard library suffices. [pumps.py](pumps.py) also works alone.

```python
from pumps import bank, size_train

# Flow already simulated at the inlet after the knockout
one_header = bank(6., mean_m3_s=33., design_m3_s=41., tech='DV800', spare=.03)

# Alternatively specify CO2 and total desorbed water in kg/h before condensation
pilot = size_train(10., 5., p_kpa=6., cond_c=25., tech='DA3',
                   dry_y=.999, headroom=1.2, spare=.03)
```

Use separate calls for parallel pressure headers. Apply the actual condenser once. Use `installed_USD` in place of the vacuum account and `mean_kW` or a measured motor curve in place of its load. Recompute the electrical, cooling, storage, purification and emissions accounts. The bank estimates already use public retail prices, the installation allowance and any requested reserve. Applying the legacy 0.375 multiplier again would duplicate the assumed discount.

[Sources, calculations and limitations](SOURCES.md) · [Run script](examples.py) · [Pump functions](pumps.py)
