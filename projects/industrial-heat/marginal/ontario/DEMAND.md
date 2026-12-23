# Set the monthly peak before scheduling the tank

The [Ontario energy-only controller](README.md) saved CAD 3,216 on hourly prices in October 2026. It increased the modeled cost by **CAD 319** after one monthly distribution charge and the Class B Global Adjustment. Limiting pump imports to **500 kW** saved CAD 780 on the same components, 91% of the CAD 857 available with full price knowledge. Charging the entire remaining peak fee in each short optimization left the tank idle.

Use the site's coincident meter trace to choose the limit. These are modeled components of a bill. No metered savings, adoption or emissions reduction was verified.

## Two calendar months

The steady 1 MW thermal process, COP 2.5, 800 kW pump and 8 MWh tank are unchanged. Use a flat background, unity power factor and constant demand within each hourly step. Direct heating takes 400 kW. Empty the tank at each month's start and end. Bill each month separately. **October** has all 744 hourly adjustments final. **November** is a sensitivity with its last 144 hours preliminary, including when the two IESO series were checked again on 23 December.

| Control | October peak kW | October saved CAD | November peak kW | November saved CAD |
|---|---:|---:|---:|---:|
| Original day-ahead energy only | 800 | −318.82 | 800 | −251.00 |
| Short horizon pays peak increment | 400 | 0 | 400 | 0 |
| Cap 450 kW | 450 | 605.80 | 450 | 635.44 |
| Cap 500 kW | 500 | 780.45 | 500 | 804.64 |
| Cap 600 kW | 600 | 648.23 | 600 | 676.20 |
| Cap 700 kW | 700 | 248.18 | 700 | 291.34 |
| Cap 800 kW | 800 | −299.86 | 800 | −231.83 |
| October prices set November cap | — | — | 516.15 | 824.26 |
| Full-month hindsight | 514.20 | 857.00 | 513.36 | 880.15 |

Every rolling plan uses the same 16:00 EST decision times. The original sees day-ahead zonal prices alone. All other rolling plans add a fixed CAD 60/MWh planning assumption for the cost of losses. The caps are a sensitivity grid. For a forward comparison, solve October once using **only its day-ahead prices plus 60**, then use the resulting peak as November's cap. This requires no October settlement data and retains 93.65% of November hindsight savings. This is one retrospective transfer.

Reprice each fixed schedule at day-ahead plus LFDA plus the [IESO Class B actual monthly rate](https://ieso.ca/power-data) of CAD 64.55/MWh for October and 55.08 for November. The [IESO explanation](https://www.ieso.ca/sector-participants/settlements/global-adjustment-for-class-b) distinguishes estimates from monthly cost allocation. Charge CAD 7.6543/kW on the maximum, the distribution line in [Hydro Ottawa's approved GS 50–1,499 kW tariff, pp. 3–4](https://www.rds.oeb.ca/CMWebDrawer/Record/943758/File/document#page=10), implemented June 1. With unity power factor, kW exceeds 90% of kVA. Assume a calendar billing period and no minimum demand adjustment. Exclude other charges, riders, line losses, taxes, capital and equipment cycling costs.

- The October energy-only schedule adds 7.335 MWh. Its difference is 3,216.34 − 473.44 − 400 × 7.6543 = **−318.82**. The 500 kW cap adds 3.182 MWh. Its difference is 1,751.30 − 205.41 − 100 × 7.6543 ≈ **780.45** using unrounded terms.
- If the tariff's network and connection rates of 4.5787 and 2.5918 also charged the **same peak**, the combined sensitivity would be 14.8248/kW. The October 500 kW cap then saves only 63.40, versus 247.28 at 450 kW and 293.24 at the 452.41 kW hindsight optimum. Check the actual billing determinants before combining these rates.
- A uniform bound B on the absolute revision to each provisional LFDA changes savings on the November transferred schedule by at most 20.473 B CAD. This is the sum of the absolute import changes in those hours times B in CAD/MWh. The sign stays positive for B up to 40 CAD/MWh. The bound does not fix the hindsight optimum.

## When does background load change the decision?

Let d be the hourly change from 400 kW and b the other load, with range W kW. The change to the meter peak is max(b + d) − max(b). Its sharp range is

    max(min d, max d − W)  through  max d.

For the lower bounds, inspect the hour of maximum b and the hour of maximum d. Placing the background maximum at the smallest d and the background minimum everywhere else attains the lower end. Align both peaks for the upper end.

The October energy-only plan breaks even at a **358.35 kW** peak increase. It raises pump demand by up to 400 kW. If the other load varies by less than **41.65 kW** over the month, no alignment can save this schedule. With a larger swing, timing decides. The 500 kW cap has positive savings even at the worst alignment under the selected rate, assuming the same tariff class and no site constraint.

## Why the short horizon never starts

With positive hourly prices p, retention ρ = 0.999 and round-trip efficiency η = 0.95, the value of the first extra kW of peak in an empty-to-empty window is

    sum over t of max(0, η max over s > t of [ρ^(s−t) p_s] − p_t) / 1000.

The last hour contributes zero. Every extra purchase eventually displaces demand at a later hour. Valuing each at its best future hour bounds savings for any cap increase by that increase times the expression. For a sufficiently small increase, charge in every profitable hour and discharge each purchase at its maximizing hour. No such sale hour is itself a profitable charging hour, since a more valuable later sale would contradict the first maximum. The finite horizon permits a positive increment small enough to respect tank and discharge limits even with coincident sales. This attains the bound.

The largest value in any 24- or 32-hour plan is 1.42 in October and 2.18 in November, both below 7.6543. Starting empty, the controller therefore stays idle at each replanning time. The entire months at settled prices are worth **28.33 and 39.39 CAD per first kW**. This short-horizon rule misses later reuse of the paid peak. A controller anticipating a larger peak later in the month could value the current increment differently.

## Reproduce

Run `python3 -B demand.py | cmp - demand.csv` here with NumPy and SciPy. [Code](demand.py) uses the [pinned hourly data](hourly.csv) and [original operating constraints](settlement.py). [Results](demand.csv) include both rate cases. Each primary LP checks feasibility and a dual bound. The four hindsight bills also agree within CAD 0.000001 with a second formulation using only discharge-ready stock, imports and peak. The entry formula is checked against an extra 0.1 kW of cap and a rate just above its threshold.

AI check, 23 December 2026. The public daily price directory no longer lists January–February 2026. A monthly average cannot recover arbitrage. Next repeat on a full winter month with final adjustments and measured site load, including the meter interval and billing boundary.
