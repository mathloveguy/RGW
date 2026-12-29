# What the air plant itself costs

**A better sorbent alone cannot close the gap to $5/t in this plant.** In our 2025 repricing of the US Department of Energy's direct steam and vacuum design, buying, replacing and disposing of the sorbent accounts for **$40.08/t** of **$868.81/t**. Granting all three for free at unchanged performance leaves **$828.73/t**. The larger opportunities are changing how air reaches the bed, how heat is delivered and how CO₂ is collected. Even the product compressor's electricity bill is $9.79/t at the specified delivery pressure.

These are estimates for the equipment and duty in a public engineering study. The calculation supplies an auditable reference for evaluating a redesign. It establishes neither a minimum for all air capture nor the performance of an operating plant.

## Scope of one tonne

The base design is [NETL, *Direct Air Capture Case Studies, Sorbent System*, Revision 1, case 1-EB](https://www.osti.gov/servlets/purl/2520078#page=48). It treats outdoor air at 420 ppm, 15 °C and 60% relative humidity. At 85% availability the beds collect 100,026 t CO₂/y, the dryer vents 26 t/y and the plant supplies **100,000 metric tonnes per year** at about 15.27 MPa absolute and 30 °C. Steam heats the sorbent under vacuum. Purchased electricity drives all equipment including the boiler. Cases 2-EB and 3-EB use temperature swings without vacuum. The [site and gas assumptions](https://www.osti.gov/servlets/purl/2520078#page=28) and [streams](https://www.osti.gov/servlets/purl/2520078#page=94) define the comparison.

The gate cost ends at the dried and compressed product. Lifecycle emissions reduce the denominator for durable climate removal. Transport, storage and verification add money and emissions. The source treats electricity generation as external. An industrial tariff alone says nothing about the emissions of that electricity or whether low-carbon power is firm.

## Reconciliation and 2025 repricing

| Process | NETL 2023 $/t | Reconstructed 2023 $/t | Mixed 2025 $/t | Higher financing and replacement stress 2025 $/t |
|---|---:|---:|---:|---:|
| 1-EB direct steam and vacuum | 773.3 | 773.16 | 868.81 | 997.27 |
| 2-EB direct steam | 801.7 | 801.64 | 904.79 | 1,032.44 |
| 3-EB indirect steam | 796.2 | 796.14 | 903.94 | 1,025.41 |

Targets use [NETL Exhibit 5-34](https://www.osti.gov/servlets/purl/2520078#page=60). The 3-EB appendix disagrees with that table. [Reconciliation details](methods.md#reconciliation) preserve both readings. These conceptual capital estimates carry a stated ±50% range. The cost ranking is sensitive to assumptions, especially water and heat duties. Cents are shown to make arithmetic traceable.

The mixed case replaces the original $66.93/MWh with the [2025 US industrial retail mean of $85.10/MWh](https://www.eia.gov/electricity/Annual/table.php?t=epa_02_04.html). It adjusts equipment, construction, labor and consumables separately. The stress case also assumes 8% real financing over 25 years, one full annual sorbent change even in downtime and a 10% of installed cost closure reserve accumulated over 25 years. These stress choices are ours. No subsidy, credit, coproduct or negative energy price enters the estimates.

For 1-EB, the mixed case has **$347.57M installed**, **$430.80M overnight** and **$470.86M as spent**. Annualized capital is $332.90/t, fixed operations and maintenance $152.68/t and variable cost $383.23/t, of which $302.95/t is electricity. Alternative single indices for installed capital give $847.11–875.94/t at the same utility price. Halving or increasing installed cost by 50% and recomputing dependent costs gives $635.53–1,102.10/t. These intervals are sensitivity tests.

## Which costs follow a design change

The 2025 allocation below charges each item for its equipment, capital-related overhead, annual upkeep and any directly metered power. It assigns salaries, utility systems and purchased material separately. A change to a fan affects ducts and electrical infrastructure as well as the fan itself. The table shows accounting shares at this duty. Savings require a new flowsheet.

| 1-EB scope | TPC, $M | kWh/t | Contribution, $/t |
|---|---:|---:|---:|
| Air headers, isolation dampers and fans | 174.82 | 1,307.52 | 346.79 |
| Steam generation and distribution | 11.75 | 2,067.75 | 193.07 |
| Sorbent vessels | 20.94 | 0 | 28.11 |
| Off-gas collection and one-hour gas storage | 23.06 | 0 | 30.95 |
| Vacuum | 16.57 | 28.67 | 24.70 |
| Drying and final compression | 10.43 | 115.04 | 23.87 |
| Sorbent receipt, feed and spent handling | 1.89 | 0 | 2.53 |
| Water and cooling infrastructure plus auxiliary loads | 35.34 | 40.95 | 50.95 |
| Electrical, controls, construction and buildings | 52.78 | 0 | 70.85 |
| Operators and their support staff | — | 0 | 52.09 |
| Sorbent, including first charge, stock and disposal | — | 0 | 40.08 |
| Water, chemicals and land purchase | — | 0 | 4.83 |

The [additive allocation](rev_allocation.csv) closes to each gate total before rounding. For an adapted design use the [installed accounts](rev_installed.csv) and [per-unit calibrations](rev_units.csv). Multiple normalizations of one account are alternatives. Keep the [independent thin-plate comparison](checks.md#another-contactor-design) separate.

## What $5/t permits

At 100,000 t/y the full budget is $500,000/y. Give that entire budget to **one item at a time** and set everything else free. Each ceiling is already generous.

| Item | Ceiling | Reference |
|---|---:|---:|
| Installed plant under the same capital, maintenance and insurance rules | $3.72M | $347.57M |
| Continuous staffing positions, including burden and overhead | 0.768 | 8 |
| Purchased electricity alone | 58.75 kWh/t | 3,559.93 kWh/t |
| Air path pressure loss at the same flow and inferred fan efficiency | 40.2 Pa | 895 Pa |
| Packed sorbent with one full operating year of life | $1.145/kg | $9.708/kg |
| Purchased natural gas alone, before boiler losses | 1.094 GJ/t HHV | No gas used in 1-EB |

The [dimension checks](checks.md) give the assumptions and equations. The [replacement table](media.csv) shows what extra lifetime buys. Even with zero replacement the original inventory costs $3.25/t in annual capital charges. A proposed media price must include the active phase, support, binder, shaping, yield loss, quality control and delivery to the plant.

## Beyond the gate

The revised [dedicated pipeline and storage sensitivity](https://www.osti.gov/servlets/purl/2520078#page=75) gives about $115/t at 100 miles and 100 kt/y in 2023 dollars, versus about $25/t at 1 Mt/y. After general escalation the 100 kt/y example adds roughly $122/t, bringing gate plus transport and storage to about **$990/t** or **$1,119/t** under the stress assumptions. [Alternative distances and a shared-infrastructure proxy](transport.csv) are mutually exclusive scenarios. The original $10/t allowance assumed large streams. A site-specific design still needs actual injection, monitoring, liability and closure terms.

At 3.560 MWh/t the plant loses all electricity-only net removal at about **281 kg CO₂e/MWh**. Other emissions lower that threshold. For a complete removal assessment, add upstream power, replacement media, equipment, disposal, downstream transport and storage emissions and any leakage. Divide full cash cost by verified additional permanent tonnes after those deductions. When that denominator is zero or negative there is no positive net-removal cost to report.

## Reproduction

Run these commands from this directory with Python 3 and its standard library. They use the checked-in inputs and regenerate the derived CSV files offline.

~~~sh
python3 -B accounts.py
python3 -B revised.py
python3 -B screen.py
python3 -B module.py
~~~

[Methods and sources](methods.md) map the numbers to public exhibits. [Engineering checks](checks.md) explain where copying these values would be unsafe. [Case-level cash flows](rev_costs.csv) keep the full numerical output. The files without a `rev_` prefix that start with `costs`, `installed` or `units` refer to the **older** 2019-cost study.
