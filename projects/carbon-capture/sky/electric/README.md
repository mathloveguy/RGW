# Can low cell voltage deliver atmospheric CO₂?

**Reject the tested electrical routes for the 1% target.** Even ideal timing of the richest parts of one published outlet gives only **737 ppm** at 74.5% recovery of its measured CO₂. The strongest new test is to separate the release stream physically and demonstrate the joint resistance, throughput and cost limits below.

Use [the atmospheric comparator](../../AIR.md) and [Keith et al., Tables 1–3](https://davidkeith.earth/wp-content/uploads/2023/10/Keith-et-al.-2018-A-Process-for-Capturing-CO2-from-the-Atmosphere.pdf#page=10). At $30/MWh, 1% of case C is **$1.13/t** of atmospheric CO₂ delivered at 15 MPa, or 37.67 kWh/t if everything else is free. At $60/MWh, reprice C to $124/t and allow 20.67 kWh/t. Hold 74.5% recovery for this comparison. At 420 ppm, 20 °C, 1 atm and a relaxed 95 mol% product, dry reversible separation at equal pressure alone requires **124.59 kWh/t** ($3.74/t), versus 125.34 at 400 ppm. Electricity alone at these tariffs fails before compression. Other gradients can supply work but their equipment, availability and opportunity cost count.

## What shifts in air

| Primary evidence | Feed and reported result | Electricity at $30/MWh |
|---|---|---:|
| [Seo & Hatton, Fig. 6 and Methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC9852473/) | Neutral red. Best CO₂/e fell from 0.71 at 15% CO₂ to 0.38 on ~410 ppm in-house air. The authors estimate 65 kJ/mol from a 0.26 V voltammetric gap on the air case. | $12.31/t estimated minimum |
| [Hou et al., Figs. 1, 4 and Methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC13096194/) | Thiadiazole (BPT). 170 mV peak spacing under CO₂ implies 16.4 kJ/mol on their convention. The flow test at ~400 ppm, 21% O₂, balance N₂ reports 106.9 kJ/mol and 79.6% Faradaic efficiency. | $3.11/t peak-based estimate, $20.24/t reported flow-cell basis |

Seo & Hatton measured ~880 mL CO₂ in 96 h at ~1 L/min of air. Assuming comparable volume bases gives 37.3% of incoming CO₂, or 33.1% including the 12 h preloading feed. Inventory, needle clogging and water addition matter. Neither experiment establishes year-round outdoor delivery.

## Reanalysis of the BPT outlet

[Source workbook, Fig. 4b–c](https://pmc-oa-opendata.s3.amazonaws.com/PMC13096194.1/41467_2026_70444_MOESM5_ESM.xlsx) and [supplement, Table S2 and Note 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC13096194.1/41467_2026_70444_MOESM1_ESM.pdf#page=20) support three checks.

1. **Time switching.** Treat 275,047 sensor samples over 76 h as a dry constant-flow outlet. Sort timestamps to handle one small reversal and assign each endpoint half its adjacent intervals. Mean 424.87 ppm, peak 1,265 ppm. Even an ideal valve taking the richest samples first needs 42.95% of the gas to retain 74.5% of measured outlet carbon, giving 736.94 ppm. This conditional test uses the measured mean because the nominal feed and time-average outlet differ. Sensor response, varying flow and unrecorded ports require direct verification.
2. **Residual work.** For mole fractions x and binary mixing function m from AIR.md, replace the mixed-feed term m(mean x) with mean m(x) at identical total carbon. Allow the remaining gas to mix reversibly. Preserving every concentration fluctuation saves at most 6.05 kWh/t, leaving **118.36 kWh/t** for separation of that outlet to 95% at 20 °C before compression. This independent check gives the cell free power. A sweep-free release would need a new trace.
3. **Normalization.** Fig. 4 gives 1 mg BPT/cm² over 4 cm². Interpreting 3.3 mmol/g as net once-per-cycle capture would give 13.2 µmol. The entire 95 min cycle at 4 mL/min and 400 ppm supplies only 6.21 µmol at 25 °C or 6.78 µmol at 0 °C, both at 1 atm. Reconcile active mass, flow reference, inventory and whether uptake and release are both counted before using the specific capacity. Note 1 counts both directions in its efficiency. Methods give 0.2 mA/cm² and Table S2 lists 0.15.

The voltage trace suggests reduction at minutes 0–15 and oxidation at 50–65 of each 95 min. Assuming equal opposite constant currents, zero current elsewhere and ideal energy recovery, the signed means are −0.860 and +0.444 V. Their difference gives 158 kJ/mol if 0.796 mol is recovered per mole of reduction electrons. Shifting the inferred clock ±10 s gives 156–160. The workbook lacks synchronized current in Fig. 4b. Reconcile this inferred value with the reported 106.9 using the original signed current log. The decision holds even at the lower value.

## A joint feasibility test

For equal charge and discharge pulses each occupying fraction d of the cycle, let j be A/m² during a pulse, ε delivered mol CO₂ per mol of reduction electrons, and S area-specific series resistance in Ω m². Use one paired cell's projected area, with installed cost C in $/m². Grant free reversible work, air movement, drying, compression, replacement and every other duty. Pay only for ohmic heating on **both** pulses and capital. With 7,884 h/y, F in C/mol, M = 44.0095 g/mol and electricity p in $/kWh,

- Annual delivery in t/m² is limited by K j, where K = ε d × 7884 × 3600 M / (10⁶ F), and by CO₂ recovered from fresh air.
- Minimum modeled cost is a S j + b C / j, where a = 2 p F / (3.6 M ε), b = 0.075 / K. For residual budget B, the largest admissible C occurs at j = min[B/(2 a S), air-limited annual yield / K]. Thus C ≤ (B − a S j) j / b. These are optimistic design screens conditional on the assumed efficiency and resistance.

Fig. 4's 14.4 Ω and 4 cm² give S = 57.6 Ω cm². At j = 2 A/m² and ε = 0.796 the resistive bill alone is $0.53/t. Grant d = 15/95 for each direction, the published volumetric flow per face at 420 ppm and 20 °C, and B = $1.13/t. At 0.60 m³/h/m² the optimum is 1.66 A/m² and **$0.0249/m²** maximum installed cost. Unlimited airflow only raises this to $0.0262/m². These ceilings apply to that geometry and scaling assumption.

For a redesign costing **$1/m²** (a challenge value), grant ε = 0.90 and d = 0.45. Even with unlimited air, S must be **≤5.50 Ω cm²**. At that limiting resistance, simultaneously sustain **25.32 A/m²** and **≥29.41 m³/h/m²** fresh outdoor air at 74.5% recovery. This exhausts the budget. A smaller available B cuts tolerable resistance as B². Verify on the same area and run, including humid periods, resistance drift, off-gas loss and electrode replacement.

For actual acceptance close the carbon and electrolyte inventories, measure delivered purity and water against case C, log both signed terminal power and net grid draw including power conversion and standby, and count only energy actually returned. At $30/MWh the ratio of total purchased joules to (F × delivered moles) must be ≤61.85 mV equivalent even before paying capital. Include air handling, pumps, purge, polishing, drying, cooling and pressurization exactly once. Keeping the reference 61 kWh/t fan and 132 kWh/t compressor on purchased electricity already costs $5.79/t even at one processed tonne per atmospheric tonne. Use measured substitutes if fully integrated. Include installation, balance of plant, labor and consumables under the same annualization and uptime assumptions. Never add a reversible separation bound or ohmic subset to a full measured bill.

Run `python3 -B screen.py` for the design calculations or `python3 -B screen.py source.xlsx` with the linked workbook to reproduce [all results](results.txt). The latter checks the file digest. All findings are analytical screens.
