# Can a product rinse pay for a larger gap?

[Input](rinse.csv) · [Dose scan](wash.csv) · [Model](wash.py) · [Volume constraint](PORES.md)

Enlarge the cold gas space, then use a small amount of sale-grade CO₂ to push out the trapped inerts. This buys room for 0.7 µm slits over 0.20 mm with the reference diffusion law. It also costs product and leaves more hot CO₂ to rebind. In the eight-bed transfer at 0.080 L/kg, even a perfectly accessible rinse costs **$6.193/t** at the best qualifying dose. It misses the $5.84 target before charging for the whole installation.

Reoptimizing the bed and gas volume lowers this to **$6.156/t** at 0.07719 L/kg and 2.4 cold volumes, the upper end of the scan. The nominal net fraction is 95.085%. If all assigned pore volume remains unwashed, the best qualifying price on this same bed is $6.186/t. The [wider bore alternative](FACES.md) also changes saturation capacity and the hardware.

## Rinse balance

Add 10 s after cold uptake and before heat-up, in addition to the 30 s transfer allowance. Delay the dryer phase accordingly. Charge the full gas inventory at 66 bar to hot release. Keep the front dryer at its steady design, calculate staggered product membrane demand, and resize the bed with a feed reserve. Allow no benefit for returning purge gas to the feed. Assume neither additional solid uptake nor desorption during the rinse. Both need measurement.

At 1 bar define N = 100 V/[8.314462618 (273.15 + T)] mol/kg for mobile volume V in L/kg. Use d from 0 to 2.4 total cold volumes in steps of 0.1. Deduct dN from product. For a pre-rinse net fraction Y, nominal gross requirement q per kg and gross-to-sale ratio G, the remaining fraction is

    Y − 0.95 G dN/q.

Let a be the fraction of all mobile volume trapped during the rinse, released on heating. Take zero, half or all of the assigned pore space as trapped. The rest is one perfectly mixed volume. For initial inert inventory I and a 500 ppm rinse impurity ceiling, retain

    r = a + (1−a) exp[−d/(1−a)]
    inert moles per kg = I r + 0.0005 N (1−r).

For 0.020 L/kg of pores in 0.080 L/kg total and 1.5 volumes, r goes from 0.223 to 0.352 if those pores are inaccessible. The maximum dose is a search limit. A best row there does not establish an interior optimum.

## Costs and limits

* Start with the same eight-bed and 16-depth design coordinates as `shift` and `bundle`, but impose [16 shared diffusion depths](STACK.md), charged metal heat capacity and 5% driving-force loss in both. Vary mobile volume from 0.080 to 0.095 L/kg at fixed 0.020 L/kg porosity and a 1.4% feed-per-kg reserve. Separately reoptimize the bed, gas volume, pore volume, water target and reserve with no stagnant pores. Replay all three accessibility assumptions on that point without changing its solid.
* Size a 35 m/s inlet bank with 0.25 m of additional cold stub volume, debit valve cost and apply the [two equal mixed receivers](DELAY.md) with their exact impulse bound, 99% downstream retention and 0.25 bar extra compression loss. Use a shell price proxy. The pressure reduction train, operation of the return line, thermal consequences and controls have no installation quote. The allowance on the high side does not prove low-side flow.
* Require at least 95% net recovery, adequate geometric space, the heat and pressure screens, and a priced receiver meeting the assumed impurity limit. A positive `pass_model` marks those checks only. The thermal columns give the required through-stack conductivity and maximum lateral collector run. These are targets, not measured properties. A 0.7 µm gap still requires a rarefaction check. The [axial mixing issue](AXIAL.md) and timing of solid uptake during purge are unresolved. No improvement in gas access can be purchased by counting the same CO₂ twice.
