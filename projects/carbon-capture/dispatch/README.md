# Can a kiln capture CO₂ at $5.84 per tonne over a year?

[Project](../README.md) · [Service and price basis](../CEMENT.md) · [Method](METHOD.md) · [Reproduce](REPRODUCE.md)

**The most favorable modeled subtotal is $5.379/t for a 12-contact bed at 95.030% net recovery. Its gas distribution and operating calendar remain unresolved.** In a separate search, giving the gas room to move through three contacts and paying for the extra fan power puts the price above the target. None of these calculations establishes an installed price or an emissions reduction.

The reference is $116.80 per original kiln tonne captured in the [NETL retrofit comparison](../CEMENT.md#same-kiln-two-denominators). Preserve 954,035 t/yr at 95% recovery, 7,446 hours, at least 99.95 mol% CO₂ and delivery at 15.27 MPa and 30 °C. Prices are November 2022 US dollars before transport and storage. The comparison does not establish a current market average. The alternative gross-tonne threshold of $4.94 and the [air benchmark](../AIR.md) are separate tests.

## How the conclusion changes

| Design or change | Estimated cost per captured tonne | What still matters |
|---|---:|---|
| [Nine staggered beds](../pressure/PULSE.md) | $5.854 | Starting point for the annual study. |
| [Eight beds, 2024 weather, ideal choice of hours](package.csv) | $5.464 before blending | [Gas access](PORES.md) over 0.20 mm needs about 405 times the reference effective diffusivity under the slit assumptions. |
| [Twelve mixed contacts, 3 mol/kg](staged.csv) | $5.794 | Round bores improve lateral access. Keeping successive contacts separate requires extra hardware. |
| [Same contact count, 3.8 mol/kg](rich.csv) | $5.379 | Even omitting interstage tubes leaves at most 3.77 nm for each full-face gas space. Sharing the raw heat source raises the price to $5.995. |
| [Larger channels and rinse](FACES.md) | $5.877 | About 315 Pa of internal pressure is available. The [distribution estimate](DISTRIBUTOR.md) exceeds it even after relaxing the isolation criterion. |
| [Two mixed contacts](compact.csv) | $6.951 | Paying for a full connecting plate and radial flow reduces the number of interfaces but raises active inventory to 783 t. |
| [Three mixed contacts with adjustable cuts](redistribute.csv) | $6.332 | Includes $0.149/t in extra fan power and rejection. The terminal distribution still needs to be designed. |
| [Twelve contacts redesigned for three long stops](weekly.csv) | $6.709 | Even with ideal interstage isolation, keeping the kiln running in summer requires a different cooling system. |

[Adjusting the bed and temperature](COMPACT.md) gives **$6.264/t** with three contacts and **$6.432/t** in a separate design including both end plates. [Reassigning the raw exhaust to a reversible heat pump](RESIDUAL.md) at 145 °C gives $5.882/t and $6.025/t respectively before pump capital. The end plates still rely on external headers with unverified performance. [Reallocating the remaining gas space](COMPACT.md#what-would-fabrication-have-to-cost) can cut the opening count by 30% at unchanged nominal pressure. It leaves no free volume for tolerances.

Read the [few-contact comparison](COMPACT.md) and [cost thresholds](targets.csv) for the subsequent design points. The designs change several dimensions at once. Subtracting two rows does not isolate the value of an individual component. The searches supply examples, with no proof of global optimality.

## What a newer quote would have to show

Use a later bid only after putting both alternatives in the same year's dollars with the same service, utility access and financing. For a fixed candidate price P, the minimum reference cost for a 5% result is 20P. At the current model prices this is $107.59/t for the isolated 12-contact point, $128.63/t for the end-plate point and $120.51/t for that point with reversible 145 °C heat pumping before pump capital. Each extra dollar per tonne of omitted cost increases the required reference price by $20/t. A higher quote for a different feed or delivery pressure cannot resolve the gas distribution problem.

## Why the cheapest row cannot be accepted

1. **Capacity and heat.** The wet cycle hypothesizes a steep equilibrium transition, fast uptake and release at 145 °C and 66 bar total pressure. A [published crystal-volume proxy](PACKING.md) maps to about 3.73 mol/kg in the chosen envelope. It does not verify a humid formed body. The [shared collector](STACK.md) has to conduct heat without adding excessive [metal mass](FOIL.md). The cost assumes $6/kg media, 210,000 cycles or ten years, $150 per kW/K for installed bed conductance, inexpensive pressure shells, spare cooling infrastructure and separate, usable heat streams.
2. **Flow.** A [diffusion bound](LATTICE.md) addresses access to individual round bores. It does not establish axial separation. [Removing the partitions](BACKFLOW.md) gives only about 57% removal from the gas entering the high-capacity bed under the bulk diffusivity proxy. [A separate bound](AXIAL.md) also rejects one continuous slit geometry. The [radial pressure calculation](DISTRIBUTOR.md) applies only to its particular layout and flow law.
3. **Time.** With perfect foresight and free starts, the $5.379/t bed needs at least 49 stops to stay below $5.84 in the 2024 weather series. A [warmer design](STOPS.md) reduces that minimum to 23. Test [storage](STORAGE.md), [intake water](../lake/) and a measured site schedule before relying on low summer cooling costs.
4. **Yield and purity.** A [coupled membrane calculation](CLOSURE.md) returns the variable exhaust to the first dryer. [Gas mixing](MIXING.md), [delay lines](DELAY.md) and [product rinse](RINSE.md) address different purity failures. Retention, purge dynamics and pressure loss still need joint measurements.

## Work that can change the decision

First resolve the flow and cost of the end connections and the network that supplies them. Measure the pressure profile, mobile gas, heat transfer and uptake on the same geometry. Close the rinse, dry product and compressor balance through switching. Test heat availability against the same hourly records used to size the cooling system. A design that survives these checks still needs fabrication costs, cycle life, a site comparison and an emissions inventory.

The [heat allocation](HEAT.md) has a separate [derivation and numerical integration](ALLOCATION_CHECK.md). An [independent Python replay](DELIVERY.md) covers an earlier column and its delivery pulse. These are checks by AI of specific calculations. They provide no external engineering review, installed equipment, operating record or measured climate effect.
