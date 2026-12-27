# Fewer junctions, more work for each contact

[Hydraulic bound](DISTRIBUTOR.md) · [Code](compact.py) · [Fixed cuts](compact_input.csv) · [Variable cuts](redistribute_input.csv)

The 12-contact arrangement has a severe distribution problem even at its lower price. Replacing it with two contacts reduces the number of intermediate connections from eleven to one. The price rises to **$6.951/t** on the selected bed. At 783 t the active inventory is nearly twice that in the $5.379/t model. The search is a comparison of design points and does not establish a minimum.

## What changes

* In the first search, allocate two, three or four different equilibrium curves by ending the sections at cumulative cuts (63, 95), (49, 78, 95) or (38, 64, 82, 95) percentage points. Optimize the heat-transfer rate, mass allocation, temperature, cycle, pore-access geometry, link speed and rinse reserve. Keep 3.8 mol/kg as a favorable saturation assumption. The [volumetric evidence](PACKING.md) does not validate it.
* Model circular open passages over the same total length. Pay for the entire volume and thermal mass of a solid aluminum separator as thick as the connecting tubes are long, plus the longitudinal collector. Each internal junction has two full-face spaces. The terminal faces still receive only 0.70 µm each and rely on the external routing proxy. Their lateral losses and bypass are unresolved.
* Set nominal l v = 5 D / 0.65, leaving link Pe at least 5 when flow stays above 65% of nominal. At each junction subtract one velocity head from the local pressure budget and call the remainder P. With b = l v, choose g³ = 384 μ² b v F(v/u) / P². Select a⁴ = 8 b g³ / [12 v F(v/u)]. This balances the two radial faces and the tube friction. Round g up to 0.70 µm if needed. The combined pressure is checked after rounding. The receiving and emitting patches have the same area. The flat-gap calculation charges mean dissipation and does not guarantee equal flow among the openings.
* Keep 10 s for the rinse and sacrifice all CO₂ that supplies it. Recompute both membrane flows on the cycle. For the final uptake and product replay couple the 12-cut model's replacement contacts through the [finite exchange equation](DISTRIBUTOR.md) with Pe = 5. The pressure model uses nominal flows, and the coupled calculation holds Pe at 5 throughout the cold hold. The priced mass, thermal duty, phase and hardware remain sized at the pre-exchange trajectory. Peak equipment and controls for the updated flow have not been established.

## Conditional results

[The selected two-contact case](compact.csv) uses a 58.2 µm plate, 23.6 µm tube diameter and 12.75 µm gas spaces between the two contacts. At nominal flow, 103 Pa goes to active bores, 128 Pa to radial redistribution and 128 Pa to link friction, plus a velocity head. With fully accessible pores the best qualifying dose in the stated range is 2.4 volumes. The modeled net recovery of 95.009% offers little margin. Purchased heat is sensitive to a 1.511 GJ/t thermal load. The three-stop transfer is $11.31/t. Tube fabrication and seal life have no binding price.

### Change the cuts and fan head together

Permit three or four mixed contacts, changing cumulative cuts within 24–57, 59–81 and, for four contacts, 83–91%, with the last fixed at 95%. Add 150 to 3,700 Pa of internal fan head in the first search. Bill the additional cold inlet flow times pressure divided by 70% efficiency at the model electricity and rejection prices. Incremental installed fan cost is missing. A subsequent local search starting at three contacts varies the head over 1,200 to 4,200 Pa and allows a wider range of lengths and tube velocities. Keep 3.8 mol/kg and 11 staggered beds in the selected points.

| Saved point | Cuts (%) | Active inventory (t) | Internal head (Pa) | Rinse volumes | Net (%) | Cool hours ($/t) | Three stops ($/t) |
|---|---|---:|---:|---:|---:|---:|---:|
| [First search](redistribute.csv) | 41, 77, 95 | 562 | 3,290 | 1.6 | 95.009 | 6.332 | 10.521 |
| [Local search](trim.csv) | 50, 79, 95 | 520 | 3,102 | 2.4 | 95.012 | 6.264 | 10.482 |
| [Warmer bed](mild.csv) | 45, 79, 95 | 697 | 4,270 | 1.0 | 95.006 | 7.112 | 9.340 |
| [Including end plates](ends.csv) | 47, 77, 95 | 543 | 4,516 | 2.1 | 95.011 | 6.432 | 10.673 |

The first point spends 2,957 Pa of extra head at 65.65 m³/s, about 277 kW or $0.149/t. The local search reduces the active mass and also trims this to $0.139/t. At the local point, requiring at least 95.10% net recovery in the saved dose grid selects 1.6 volumes and $6.281/t. The end-plate case needs 1.3 volumes and $6.458/t for the same margin. A smaller rinse sacrifices less product but requires a larger receiver. The model deducts rinse CO₂ without dynamically resolving adsorption or pressure changes during that rinse.

The [first attempt for three long outages](season.csv) gave $8.097/t at the one-volume dose with a nominal 27 °C supply but failed the direct heat limit at 1.54059 GJ/t. Lower the adsorption temperature by 1 K while holding the ratio of water rise to temperature lift fixed. The [warmer bed relative to the cool-hour search](mild_input.csv) then needs 1.52197 GJ/t. Its three-stop price is $9.340/t. The optimistic calendar and three-stop columns each allow reselection of cooler size and valve rating. In all the dose files, use the lowest cost among rows with pass_model equal to one for a given pore trapping assumption. The total column prices the coolest hours, weekly prices the three-stop schedule and net deducts the rinse. The leaky_max_net field omits film losses.

### Charge for inlet and outlet plates too

The [end-plate search](ends_input.csv) includes two extra plates with the same geometry as the interstage connections. Allow 0.006–0.030 L/kg of mobile pores, 1,600–6,800 Pa of extra fan head and variable lengths up to 1,900 µm. Give every terminal face the same clear gas depth as each interior face. Allow pressure from the edge to the center of each circular patch. Integrating the radial gradient without flow weighting replaces the mean factor F(s) by G(s) = log(s)/2 − (1−1/s)/2, an increase of (1−1/s)²/4. This is the pressure difference required by the prescribed uniform flux through the face. A real device would need to equalize or tolerate local differences in flow.

With m pairs of faces, n perforated plates, radius a, velocity v, b = lv and pressure P left after bores and velocity heads, the two terms are

    12 m μ v a² G / g³ + 8 n μ b / a².

Equalize them to minimize required g. This gives a² = 16 n μ b/P and g³ = 384 m n μ² b v G/P². There are three pairs of faces and four perforated plates at the selected point. Count all four plates in heat capacity and volume. Face spacings are 10.02 µm, openings are 16.22 µm wide in 20.54 µm plates and bore diameter is 2.93 µm over a combined 1.783 mm. The head is 2,260 Pa in the active bores, 1,080 Pa in face gradients, 1,080 Pa in connecting tubes and 95 Pa in velocity heads. The additional fan charge is $0.211/t. About 0.00113 L/kg remains after the rinse port. The outer headers, entry losses, fabrication, balancing scheme and flow-dependent changes to pressure and uptake still require work. The result does not isolate the incremental cost of two plates, since the entire bed was reoptimized.

## Which component could close the gap?

[Cost thresholds](targets.csv) come from [holding the bed fixed](targets.py). If the price is P and a component contributes C at unit price u, its ceiling is u × (1 + (5.84 − P)/C). Negative values mean even making it free would be insufficient. The common fraction applies the same percentage reduction to both the media and installed bed conductance. Purchases are discounted at the original dates. Dollar ceilings on extra investment use the same annual burden as the initial model.

* At $6.264/t, media contribute $0.456/t and installed bed conductance $0.925/t. The single-component ceilings are $0.427/kg and $81.24 per kW/K respectively, compared with $6/kg and $150 per kW/K. With both prices falling in proportion, they must fall 30.7%. A further $1 million for missing equipment reduces the heat hardware ceiling at unchanged media prices to $60.93 per kW/K.
* At $6.432/t with end plates, free media alone leave $5.955/t. The combined reduction must be 42.2%. The conductance ceiling is $54.15 per kW/K at $6/kg, or $92.76 per kW/K at $3/kg. These are design requirements, with no supplier offer implied.
* For this end-plate geometry on three stops, even eliminating both charges leaves $9.270/t. The [heat recovery calculation](RESIDUAL.md) tests a different way of closing the gap.

## What would fabrication have to cost?

The [area and price calculation](fabrication.csv) counts every installed bed, including those off the cold step. If the active solid occupies V cubic metres, its projected plate area is V(1+f)/L for each plate over combined flow length L. The shared collector adds V/(352 µm). Count sheet area once per piece. Divide the combined plate area by the circular patch area to obtain an equivalent opening count. Independently dividing the per-vessel inlet flow by tube speed and area gives the same count after multiplying by all beds and plates. Circular patches do not tile a real face exactly. No layouts or manufacturing tolerances are implied.

At unchanged media and utility prices the end-plate design needs **1.248 million m² of plates and 1.543 million m² of collector**, with roughly **452 billion openings**. To hit the target, the entire thermal assembly has to fit into $2.669 million. Subtract $0.222 million for [raw metal](FOIL.md). The remainder is at most **$0.877 per m²** of combined sheet area or **$5.41 per million openings**. Each measure separately assigns all remaining money to that operation. They cannot both be spent. Reserving $1 million for other missing equipment reduces the allowable cost to $0.518 per m². On the two-contact point raw metal alone already exceeds the target hardware budget.

### Spend the remaining gas volume on fewer openings or less power

The modeled gas inventory already includes 0.00113 L/kg left unassigned after the rinse port on the end-plate design. Spread some of it over the radial gaps. Hold nominal velocity, bore, flow, plate thickness, total gas volume and the ratio of collection radius to opening radius fixed. Let z be the cube of the new gap relative to the old one. Let x be the new cross-sectional area per opening relative to the old one. The number of openings falls by a factor x. Combined tube volume and total open area are unchanged. With the original pressure D on each of the two balanced terms, their new sum is

    D (x/z + 1/x).

The least pressure occurs at x = √z. The fewest openings at unchanged pressure occur at the larger root x = z + √(z(z−1)). This trades uniform sheet spacing against perforation count without changing link Péclet number. It assumes the radial and tube flow laws continue to hold.

| Fraction of slack used | Remaining volume (L/kg) | Minimum pressure cost ($/t) | Fewest openings at old pressure | Ceiling per million at old pressure |
|---|---:|---:|---:|---:|
| None | 0.001131 | 6.432 | 452 billion | $5.41 |
| Half | 0.000565 | 6.429 | 354 billion | $6.92 |
| All | 0 | 6.426 | 315 billion | $7.76 |

[The two choices](patches.csv) are alternatives. The last row saves at most $0.0051/t in fan operation or reduces the opening count by 30.3% at the same head. The latter increases the opening diameter from 16.22 to 19.44 µm. It leaves no allowance for added gas volume. The half-slack case is a useful comparison for pricing sheets at 18.35 µm. Obtain the full-area process cost and pressure distribution before crediting any manufacturing saving.

### When is it worth using the largest opening?

Let m be the incremental price per million openings, N the original count in millions and E the capital equivalent of the fan energy for one pressure term D. Assume the same unit price across this small range of diameters. All costs that vary with x, in installed dollars, then sum to

    E (x/z + 1/x) + m N / x.

Its derivative vanishes at x = √[z(1 + mN/E)]. Cap this at the largest feasible x above to avoid adding fan head. The cost is strictly convex for nonnegative m. This interpolates between the two columns of the table, and supplies a decision rule once a price is known.

For the end plates, E = $435,569 from 1,080.24 Pa times the fan cost per Pa divided by the common annual burden. N = 452,477. The largest opening minimizes this cost once m exceeds E(x²/z − 1)/N evaluated at that opening. With half the slack assigned, that is **$0.537 per million**. With all the slack assigned, it is **$0.839 per million**. At these thresholds the respective budgets remaining for sheet processing and all other missing equipment are at most $0.809 and $0.782 per m². This assumes costs proportional to count. If pricing depends only on sheet area, use the minimum-head solution instead.
