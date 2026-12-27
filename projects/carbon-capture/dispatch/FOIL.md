# How light can the heat carrier be?

A 6 µm aluminum layer adds **9.43–10.08%** to active sensible heat capacity across the first three designs. Its raw metal consumes only 1.91–2.20% of the assumed thermal equipment budget. The harder question is how to collect heat from millions of square metres at the installed conductance.

Run `python3 foil.py` beside `package.csv` or supply its path as the sole argument. [foil.csv](foil.csv) holds the first three designs at 6, 12 and 20 µm. These are fixed-geometry sensitivities. Recompute thermal recovery, timing and equipment size before assigning a capture cost.

| Case | Kinetic diameter (µm) | Area (million m²) | Al (m³) | Al (t) | Added capacity | Raw metal ($k) | Max run (mm) | Run at 10% (mm) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| year | 239.54 | 4.083 | 24.50 | 66.15 | 9.43% | 155.5 | 14.36 | 4.54 |
| shift | 234.69 | 4.447 | 26.68 | 72.04 | 9.62% | 169.4 | 15.44 | 4.88 |
| fluid | 224.01 | 4.863 | 29.18 | 78.78 | 10.08% | 185.2 | 15.18 | 4.80 |

## Basis for 6 µm

- [UACJ](https://www.uacj.co.jp/english/products/sheeting/foil.html) gives 6–200 µm as the foil range and [describes stock for 12–20 µm](https://www.uacj.co.jp/english/products/foil/index.html). The low endpoint is deliberately favorable.
- [Hydro EN AW-1050A, physical properties](https://www.hydro.com/Document/Index?id=7826&name=Hydro+EN+AW+1050A.pdf) gives 2,700 kg/m³ and 229 W/(m K) at 20°C. Hold those bulk extrusion values constant. [Ho, Powell and Liley, aluminum table](https://srd.nist.gov/JPCRD/jpcrd7.pdf#page=27) gives 237–240 W/(m K) at 298.2–423 K for high-purity annealed Al. Rolled, bonded foil needs its own data.
- Integrating [NIST's solid Al Shomate fit](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7429905&Mask=3FBF&Units=SI) gives 934.4 J/(kg K) from 27 to 145°C and 936.5 from 34 to 145°C. Use 935 for both.
- [IMF via FRED, November 2022](https://fred.stlouisfed.org/data/PALUMUSDM) gives $2,350.7164 per metric ton. This historical raw benchmark excludes rolling, losses, bonding, support, installation and replacement.

## Accounting and transport limit

For active mass M in kg and coating thickness d = diameter/(2√5) in metres, [reproduce.py](reproduce.py) uses area A = M/(2 × 1000 × d). Both coated faces share one foil. Thickness t adds solid volume At (0.0560–0.0599 L/kg at 6 µm), separate from mobile gas. Multiply the active heat capacity by 1 + 2700 At × 935/(1500 M). At 12 µm the increase reaches 18.85–20.16% while conduction distance grows by only √2.

For an ideal strip between parallel isothermal sink lines spaced 2L apart, assume steady, uniform heat input from both faces totaling q = u ΔT per projected m². Here u = 1000 × installed_UA/A = 11.53–13.32 W/(m² K) and ΔT is the allowed temperature difference. Integrating k t T'' = −q from the sink to an insulated midpoint gives peak and mean rises qL²/(2kt) and qL²/(3kt). Thus L ≤ √(2fkt/u) to keep every point within fraction f of ΔT. The table uses f = 1 and 0.1. A mean-only criterion permits √1.5 times these distances. This bound depends on the strip geometry and the assumed loading.

At f = 1 the ideal shared line length A/(2L) totals 142,000–160,000 km. Subtracting only raw metal from [model.py](model.py)'s $150 per kW/K installed allocation leaves **$0.052–0.056 per metre** for all remaining thermal work, dropping to $0.017–0.018 at f = 0.1. Shared lines across stacked layers could change the cost per contact metre. The CSV's equivalent $0.019–0.023/t applies the thermal line's annualization to the raw metal once. Avoid adding it again if included in that allocation.

Next compare measured conductance and cost per projected area for a complete coated laminate, including collection, contact resistance and extra thermal mass. This screen establishes neither mechanical suitability nor pressure containment.
