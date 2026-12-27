# What separates two mixed zones?

[Round passages](LATTICE.md) · [Gap calculation](junction.py) · [Limits](junction.csv) · [Expanded geometry](faces.py) · [Results](faces.csv)

**A small volume of connecting tubes by itself is insufficient.** For the $5.379/t high-capacity design, even ignoring the tubes and using all the available flow head for the bores, full-face gas spaces could each be at most **3.77 nm** deep. Charging a volume for the links reduces the optimum to **2.34 nm**. This is about 300 times smaller than the chosen 0.70 µm screen. A gas path directly through all the zones instead fails the [dispersion test](BACKFLOW.md). Neither conclusion excludes a fundamentally different way of distributing gas.

## An upper limit independent of lateral plenum loss

Keep the selected bed mass per vessel M in kg, channel volume ratio f, bore diameter and available pressure P. In z zones of equal face area and lengths proportional to active volume, take two empty gas spaces of depth g per zone, covering the whole face. If the combined bore length is L and the material envelope is 1 L/kg, the gas spaces cost 2z(1+f)g/L L/kg. The intermediate layers must distribute gas laterally between the many small bores and the connecting passages. Count no pressure loss in either empty space. For residual gas allowance S and largest length L₀ permitted by bore pressure drop alone,

    g ≤ S L₀ / [2z(1+f)].

This check already assumes negligible plate thickness and no adhesive. The [nominal tube test](LATTICE.md) prices a space requirement at the original length. Tighten that test here by requiring isolation at 65% of nominal flow and charging wall friction as well as one velocity head. With N = z−1 links, let b = D log(1+N/0.0001)/0.65. Require link length l times nominal velocity v to equal b. Take circular links with diameter l. At gas density 1.25 kg/m³ and viscosity μ = 17.5 µPa s, the modeled loss per link is (1.25/2 + 32 μ/b)v². These short tubes need an entrance model. Fully developed flow is a sensitivity. The selected 65% is an assumed design point.

At total inlet volume rate Q **per vessel**, allocate pressure P(1−x) to the connecting passages, where x = (L/L₀)². Equal velocities minimize their combined volume under this loss law. In L/kg this costs c/(1−x), with

    c = 1000 N² Q b (1.25/2 + 32 μ/b) / (M P).

For S ≤ c there is no positive gap. Otherwise maximize √x [S − c/(1−x)] for x between zero and one. Its unique stationary point solves S(1−x)² = c(1+x). The code checks the residual and reports the resulting gap. It also divides the entire installed thermal budget by the plate area at that length. The quoted ceiling per square metre has to cover the other thermal hardware too. Changing material volume, flow arrangement, transport or geometry changes the result.

## Give the flow more room

[The expanded design](faces_input.csv) uses 12 separate mixed stages, 3.8 mol/kg, 0.015 L/kg pores, 24 gas spaces at 0.70 µm and a variable bore diameter and length. Reserve the calculated link volume and charge for 11 additional 6 µm aluminum partitions in both vessel volume and thermal mass. Keep one longitudinal 6 µm collector for every two 176 µm solid depths. The metal must fit within the installed thermal price. The larger gas inventory raises hot gas retention and inert carryover. Apply the [product rinse](RINSE.md) over 10 s, deduct its CO₂ from sales, use two stirred receivers, and recompute the film flows together. Test the fraction of pore volume that cannot be rinsed without reoptimizing.

A thin flat partition cannot by itself house the specified connecting length. The required nominal speed in a straight 6 µm perforation would be b/(6 × 10⁻⁶). Even the sum of the velocity heads would then be about 16 kPa for 11 links. The table gives the exact value for the assumed density. Separate longer connectors, folded channels or a different isolation strategy would be required. Extra structure and lateral distribution losses are unpriced. `pass_model` covers only the listed numerical volume, duty, flow and product screens. It does not validate a manufacturable assembly.

### Repriced point

The selected geometry has 3.29 µm bores over a combined 815 µm, with 0.08912 L/kg of total mobile gas. The two gas spaces per zone use 0.02122 L/kg. With the highest scanned dose, 2.4 volumes, the estimated net recovery is 95.114%. The assigned metal adds 16.9% to the material heat capacity. The subtotal of **$5.877/t** misses the target even with complete rinse access. Trapping all pore gas raises that to $5.897/t. Keeping the cleanest idealization but paying proportionally for added saturation gives $5.993/t. The three-stop transfer costs $9.927/t. These figures leave no budget for the remaining problems.

Only 13.3 Pa of the 314.6 Pa internal allowance remains after the straight active bores. That results in a 426 µm required interstage length under the isolation rule. The [lateral pressure calculation](DISTRIBUTOR.md) shows why merely adding volume for the gas spaces fails. Even giving up the separating layers altogether and reallocating the gas volume in a [continuous bore](BACKFLOW.md) misses the target.
