# Can ideal heat reuse from the bed and product compressor close the gap?

[Temperature-dependent follow-up](../pinch/README.md) · [Model](reuse.py) · [Every condition](reuse.csv) · [Extrema](reuse_summary.csv) · [Price basis](README.md) · [Light insert](../skin/README.md) · [Real-fluid states](../recovery/README.md)

**At $12/MWh, even perfect access to both sources leaves every light-insert case above $5/t. At $4/MWh, $5/t cannot be ruled out this way.** In the latter comparison two of sixteen 7269 cases still exceed $4/t before the other equipment and services. Setting $1/t aside for them is a sensitivity. It is not an estimate of their cost. A design reaching the lower bound is not known.

This result gives a procurement test and a reason to change the process if it fails. It applies to a fixed gas and heat duty, two defined donors, a COP limit, a thermal equipment price and no outside source of compressor work. It does not exclude different materials, electrochemical cycles, altered air recovery, a cheaper heat supplier or another source of useful heat.

## Conditional lower bound

Work per credited gross tonne. Keep the 400 ppm, 70% sites light-insert gas history, fixed ownership F, auxiliary electricity M (fan, wet vacuum, purge and weather reset), warm plus hold duty Q, and heat C removed from the bed during its cooling phase. Obtain these quantities from the [annual thermal histories](../skin/skin.csv) and [purchase ledger](allowance.csv). Units of work and heat are kWh/t. Let y be tonnes sent for final compression per credited tonne. The actual ledger uses an eight-stage power charge, which we **remove** before adding the terms below.

1. For pure dry CO₂ at 1 atm and 25 °C compressed to 15 MPa and returned to 25 °C, let w be electric input per tonne processed. With a 25 °C environment, electric work only, and no additional exergy input such as refrigeration, w ≥ g = 61.99103 from the [Gibbs energy difference](../physics/fluids.py). Allow converting all compressor and motor losses into recoverable heat. With no other heat input, the first law permits at most w + d of rejected heat, where d = (h_in − h_out) expressed in kWh/t. Interstage enthalpy differences telescope. From the eight-stage [state ledger](../recovery/best.csv), d = 156.76299 − 0.95 × 89.69648 = 71.55133. The code checks this against a single compression step.
2. Give all bed and compressor heat free use at any time, anywhere in the thermal cycle, regardless of temperature, with free equipment and no loss. Treat timing and temperature mismatches as waived. The remaining purchased heat is at least [Q − C − y(w + d)]₊. Only these two streams get this credit. Do not draw an additional heat credit for warming the air, vacuum condenser, other loads or product. No change in the gas path, thermal path, control or output is allowed.
3. Use an electricity price p ≥ 0 in USD/MWh. Allow a mix of direct electricity with unit efficiency and no capital, and heat pumps with delivered COP ≤ 5 and equipment cost at least b dollars per thermal kW. Allow 7,884 full-load hours. If H kWh/t is purchased from the pump, its capacity per t/y is at least H/7,884 kW. Thus a lower price per MWh of purchased heat, under the assumed 7.5% annual charge, is

       L = min(p, p/5 + 1,000 × 0.075 b / 7,884).

   Every split costs at least L times the residual heat in MWh. Real temperature lift can reduce attainable COP. Different pump equipment prices, higher efficiency or more usable hours change the assumptions.
4. The subtotal must therefore be at least

       F + [p(M + y w) + L [Q − C − y(w + d)]₊] / 1,000.

   Increasing w by Δ ≥ 0 can reduce the last heat term by at most L y Δ. Since L ≤ p, the expression is minimized by taking w = g. This grants simultaneous reversible power and completely useful rejected heat. It bounds even compressors deliberately operated less efficiently for heat, within this scope. It does not assume that the compressor can physically meet both favorable endpoints.

## The limiting calculation

Use the [low supplier sensitivity](README.md), b = $210.68/kW. At p = 4, L = $2.80419/MWh of useful heat. Consider the 7269 Daejeon 2025 record at 0.003/s. Here y = 1, F = $1.47374/t, M = 136.57181 kWh/t. The fixed contribution including reversible compression is $2.26799/t.

| Heat account | kWh thermal per gross tonne |
|---|---:|
| Warm and hold | 1,316.35 |
| Credit all controlled bed cooling | −531.10 |
| Credit all compressor heat at minimum work | −133.54 |
| Residual | **651.70** |
| Affordable with $4/t total | 617.65 |
| Further reduction or other free heat required | **34.05** |

The relaxed subtotal is **$4.09549/t**. Waiving both cold purge heat and weather reset as well gives $4.08230/t. The gap could change sign with a different quote. Even after giving away all the donor heat, the pump investment would have to be at most **$195.28/kW** for this $4/t screen with the other terms unchanged. At a $5/t screen without a reserve, the model requires useful recovery of at least **51.47%** of both donors at minimum compression work, or 64.41% of bed cooling if that is the only donor. These fractions use the specified reference power. They do not fix the actual heat-exchange temperatures.

| Response | Price per MWh | Neither donor | All bed cooling | Both donors | Records above $4 / $5 with both |
|---|---:|---:|---:|---:|---:|
| 7269 | $4 | $5.96 | $4.47 | $4.10 | 2 / 0 |
| 7269 | $12 | $9.65 | $7.31 | $6.73 | 16 / 16 |
| 7269 | $30 | $17.97 | $13.72 | $12.65 | 16 / 16 |
| 218 | $4 | $6.70 | $5.06 | $4.69 | 10 / 0 |
| 218 | $12 | $11.39 | $8.72 | $8.13 | 16 / 16 |
| 218 | $30 | $21.95 | $17.09 | $16.02 | 16 / 16 |

Figures are maxima of lower bounds across sixteen modeled years per response. Each case retains the favorable face, medium and metal pricing. In a new design, measure heat by temperature and time, prove paired sink demand, charge fan and lift power, price the heat exchangers, and rerun the material and outlet balance. Do not subtract this allowance from a model that already credits recuperation.

Reprice from the study root with `python3 -B purchase/allowance.py` followed by `python3 -B purchase/reuse.py`. Both use archived annual and thermodynamic outputs. The Daejeon arithmetic and the argument received a second internal AI check. Independent engineering review and empirical validation are open.
