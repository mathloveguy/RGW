# Spending the same gas heat more effectively

[Designs](joint.csv) · [Allocation](allocation.csv) · [Derivation and numerical check](ALLOCATION_CHECK.md) · [Original split preheater](../pressure/COST.md#could-inlet-heat-buy-a-smaller-exchanger)

**The location of the heat input matters.** In the eight-bed `shift` case a continuous allocation cuts the original two-zone subtotal from $5.35585 to $5.33042/t. For `year` it cuts $5.79093 to $5.76337/t. These comparisons leave the chiller investment out and hold the installed bed, calendar and feed dose fixed. Charging the diverted gas heat against the existing host heat allowance instead raises these continuous results to $6.00185 and $6.43479/t. No heat source at those prices has been established.

## From an inlet split to a temperature profile

Take a heat-capacity rate C of active material and carrier, in kW/K. The raw gas at 160 °C has estimated rate 91.15 kW/K. Write r = 91.15/C, D for the solid temperature swing to 145 °C, s for the final steam trim, and b for raw heat divided by C. Ignore latent recovery. Starting at the hot end of the sensible exchange, x is the cooling distance along the rich-solid temperature profile before steam. A cumulative gas contribution z(x) replaces the corresponding part of the hot solid's heat. The gaps to the lean solid and the raw gas become

    p = s + z,       q = 15 + s + x − z/r.

Require z(0) = 0, z(D−s) = b, slopes from 0 to 1 and at least 5 K gas approach. The normalized conductances are R = ∫(1−z′)/p dx and G = ∫z′/q dx. The time requirement, with specific heat c, hot difference 6.04 K and cold log mean difference L, is

    1000 c/γ × [kR + 3G + log(1+s/6.04) + log(1+(s+b)/L)].

Allow k = 2 for direct exchange and 4 through an intervening fluid. Charge three normalized intervals per unit gas conductance as a transfer assumption. The larger cold trim includes the heat left behind in the lean solid. The extra gas exchanger costs C G times the unit charge. The bed already pays for all installed conductance. The sum of trim and recovery times must fit after the cold and hot holds and any reserved switching time.

* [Fixed split](assist_heat.py) assigns two constant gas slopes on either side of one cut. [Joint search](integrated.py) tries nine such profiles for each proposed bed, including no assist.
* [Continuous allocation](allocate_heat.py) fixes s and the gas drop. After integrating by parts, minimizing R + λ²G is a pointwise strictly convex problem. Follow q = λp wherever possible, clipping to the end, slope and approach limits as proved in [the check](ALLOCATION_CHECK.md). Increase λ until the required time fills the available window or the least-gas-area profile fits. This solves the continuous allocation at fixed trim and drop within the ideal profiles.
* The outer search scans 0–60 K gas drops in 5 K increments and a finite set of trims including the steam price kink when feasible. Select by steady cost, then calculate annual dispatch. There is no claim of a global minimum across duty, cycle, weather or hardware. The `knots` column records x/z in kelvin. Read `steam_span`, `drop` and `knots` together.

## Accounting

The original rejection estimate already includes the kiln stream's sensible heat. Diverting 60 K changes where 5.47 MW is used. Do not charge that heat twice as external heat or remove it twice from rejection. Use the [two earlier price stresses](../pressure/COST.md) of $2,062/kW/K and 250 Pa, or $6,000/kW/K and 500 Pa, plus fan electricity and rejection. The former is especially favorable for a dusty gas. No allowance is proven for gas cleaning, pressure isolation, material movement, corrosion, cleaning shutdowns or replacement.

Let A be heat through steam trim and reaction, B the diverted raw heat and F the original 1.34352 GJ/t host allowance. For a shared fraction f in [0,1], buy max(0,A+fB−F) at the project heat price and check A+fB ≤ 1.52831 GJ/t. This describes lost host heat. It does not turn B into a second free utility. A simultaneous enthalpy and temperature survey is decisive, including actual steam demand, competing power production, minimum stack temperature and temperature losses to the bed.

## Reselect the exchanger when heat is already committed

The [opportunity table](opportunity.csv) asks whether it is worth reducing the raw duty if it displaces valuable steam. For each eligible cool-hour design, [rescan the heat profiles](opportunity.py) at fixed bed size, including zero assist. Filter on direct heat at each overlap before selecting the lowest cost. Remove the original exchanger, gas fan and steam-dependent charges before adding the new ones. All selected water temperatures are at most 22.1 °C. The auxiliary cooling fraction is therefore zero and a change in total rejection does not resize the chiller under the specified rule. Keep timed film and six-split allowance fixed as a sensitivity. A new trim can shift the clock and needs rechecking before implementation.

For a profile costing P at zero overlap, the allowed heat is the smaller of 1.52831 and max(A,F) + (5.84−P)/4.3694 GJ/t, using unrounded model constants. Reject P above $5.84/t or A above the direct limit. Subtract A and divide by B to get the permissible common fraction, capped at one. If B is zero the original price and direct limits apply unchanged. Maximize this fraction over the profiles to get `max_shared`.

| Overlap | Keep 60 K, $/t | Reselect, $/t | Chosen drop, K |
|---:|---:|---:|---:|
| 0% | 5.5584 | 5.5584 | 60 |
| 25% | 5.7263 | 5.7181 | 50 |
| 50% | 5.8941 | 5.8346 | 35 |
| 75% | 6.0620 | 5.9113 | 20 |
| 100% | 6.2298 | 5.9201 | 0 |

The `shift` subtotal clears the price screen up to about 41.9% shared heat with the original equipment, or 51.4% if redesigned for the source. The $0.0054/t margin at 50% leaves roughly $43,200 installed. This illustration still has the [transport conflict](PORES.md). It cannot establish a workable low-cost laminate.
