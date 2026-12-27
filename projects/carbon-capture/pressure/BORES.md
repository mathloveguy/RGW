# Seven-module mixed-bore audit

**The $5.81463/t arithmetic reproduces. The stated frozen-endpoint uptake trajectory and the priced feed bores cannot both hold at 30 m/s.** This is a test of the assumed kinetic law and operating point. The actual front, pressure history, variable equilibrium and any gas storage remain unknown.

Run `python3 -B model/bores_check.py .`. The [independent calculation](model/bores_check.py) takes the two membrane areas and losses as inputs and verifies the selected recovery and contact times. It imports no project modules. [Output](results/bore_diag.txt) includes the species, heat, mass, branch and cost checks.

## Rate limit omitted by average flow sizing

The priced inlet contains four 303 mm and four 385 mm bores per module, 0.754089 m². Even granting every bore 30 m/s, perfect CO₂ removal and no heat limit, inlet transfer to one 63,661 kg bed at 1 bar and 34 °C cannot exceed B = 0.00449150 mol CO₂/kg/s. Credit its entire hot free gas F = 0.020 × 2.04739 = 0.040948 mol/kg immediately, including the cold heel.

Let y be progress from the lean loading. Grant initial access to the whole modeled equilibrium swing S = 2.755997 mol/kg. The model requires D = 2.460191. Under its fixed-endpoint first-order law with τ = 227.811 s, y(t) ≤ F + Bt by supply and dy/dt ≤ (S − y)/τ by kinetics. Apply the supply bound through s = (S − F − Bτ)/B and the kinetic bound thereafter. The earliest finish is at least

    s + τ ln[Bτ/(S − D)] = 659.39 s.

The model allocates 597.69 s. The extra 61.70 s exceeds the reported 25.1 s dwell sensitivity. The dwell sensitivity alone cannot price a changed contact schedule. To retain 597.69 s one would need at least 0.91315 m² per module. Even at the lowest quoted cost per area over the six priced bore sizes, with fractional bores and free drive energy, their charge would rise from $0.29949 to at least $0.35759/t. Holding everything else fixed gives **$5.87273/t or more**. A faster sorbent, extra pressure, distributed feed, gas buffers or a different equilibrium trajectory requires a new calculation.

## Arithmetic and reporting

* Enumerating all lower-price multisets confirmed 4×12 + 4×16 inlet and 1×12 + 5×14 outlet. The mixed gas switching charge is $0.519290/t. Directly billing every line gives $5.81463153/t. Headroom is $202,597 installed. Whole-bed heat is 1.512270 GJ/t, required conductance 33,096 kW/K, inventory 445,630 kg.
* The local `access.csv` and `edges.csv` files use nominal ports. For the 30 m/s mixed ports the 456.43 Pa equivalent valve drop leaves 582.22 Pa across the bed. Full channel allocation gives 2.032 mm ideal path length, half gives 0.718 mm. The aggregate laminate allowance is $2.722/m² including thermal hardware and $0.107/m² incremental. Use `mixed_edges.csv` for the mixed thresholds. A 0.20 m mean isolated stub already reaches $5.84080/t.
* Seven evenly spaced beds give 2.0000023 simultaneous hot holds. At fixed hot time the cycle could lengthen only 0.0015 s before the minimum count falls to one. The nominal four-inch product valve flow uses the average over two hot beds. A transient pressure and withdrawal profile is needed.
