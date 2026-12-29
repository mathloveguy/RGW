# What could a perfect material afford?

Grant a separation process ideal independent control of every eligible hour, including the right to shut down, with zero regeneration time, zero footprint outside the open air face, no compressor after atmospheric delivery and free maintenance. Let it pick the best fraction of CO₂ to take from each parcel, however small. Charge for electricity, and optionally for heat at **up to 120 °C**. Assume streams returned at the feed temperature and pressure, no cross-hour energy or separation credit, no water or other chemical gradient to exploit, and no solar, wind, soil or other unmetered exergy. These conditions deliberately define a **particular** class of metered-energy devices. A passive solar system needs its own budget.

Use the [humid-air separation bound](../boundary/README.md) per dry product tonne without imposing extra drying. The vanishing-recovery limit gives a quick test. It also leaves essentially no gas over which to recover the equipment cost. This analysis prices the best **finite** recovery at each hour instead.

## A single-variable calculation

Let p be the required dry CO₂ fraction and q = 0.000420 the dry feed fraction. Grant the least demanding composition p. Use one mole of incoming CO₂ plus its carrier. If a fraction r of the carbon leaves in product, the two dry streams contain r/p and b = 1/q − r/p moles. The residue fraction is y = (1−r)/b. Write D for binary relative entropy. In units RT, separation per incoming mole of carbon costs at least

    F(r) = (r/p) D(p || q) + b D(y || q).

Differentiate at fixed p and q. Since b′=−1/p and b y′=−1+y/p, substitution gives

    F′(r) = D(p || y) / p.

This increases from D(p || q)/p to infinity. For feed temperature T, let B be the lesser of metered electricity price and heat price divided by 1−T/393.15, both in dollars per MWh. Heat price is per useful MWh after boiler loss. With electricity only, B is the electricity price. Set A = RT × 10⁶/(44.0095 × 3.6 × 10⁹) in MWh per inlet tonne. The most money left for everything else, in dollars per **inlet** tonne, is

    L = max over 0 ≤ r ≤ 1 of [5 r − B A F(r)].

If BA F′(0) ≥ 5, L = 0. Otherwise solve BA F′(r) = 5 by bisection. The code uses the tangent at the left endpoint as an upper estimate over the last bracket. This is a floating-point calculation. Multiple simultaneous intakes, streams with different recoveries and lower face utilization cannot improve this per-volume relaxation. The relaxed system need not achieve the project's 74.5% recovery. A positive L leaves feasibility unresolved.

For a separate electrically driven intake, let m be inlet tonnes CO₂ per actual m³ of humid air, η its fan efficiency, ΔP the pressure loss in Pa and e the electricity price in USD/MWh. Assume that the fan work dissipates independently and gives **no** heat, compression or separation credit. The most money left per cubic meter is

    max(0, m L − e ΔP / (η × 3.6 × 10⁹)).

Sum each hourly value times 3,600 u for a velocity ceiling u m/s per m² open face. Divide the resulting yearly budget by the capital recovery factor at 8% real over 25 years, with no salvage. This is the total up-front amount affordable if the weather and prices repeat and everything outside that capital bill and purchased energy is free. The 10 and 75 Pa tests assume at least that loss throughout operation. A variable-speed device shedding pressure drop needs its own calculation. The zero-loss column still applies with the same velocity ceiling. A zero budget means an unprofitable device can at best do nothing.
## A stringent check on the chemistry

For Cairo in 2025 and the [Egyptian 66–33 kV illustration](../worldpower/sources.md), let e = $35.3544/MWh with no thermal service. This is a retail sensitivity, distinct from the resource cost of supply. For 99.5% dry gas, u ≤ 0.10 m/s and η = 0.65, the maximum independent intake loss leaving a positive margin in **any** eligible hour approaches 29.53 Pa. With zero pressure loss the entire affordable installed plant is at most **$8.06 per m² open face**. Even 10 Pa reduces this to **$3.32/m²**. A 75 Pa minimum exhausts the budget. Relaxing to 95% dry gives $9.79/m² at zero loss.

For comparison, the old 218 target needs 476 × 0.00649823 = 3.093 kg/m² at about 0.094 m/s before plate blockage. At the [favorable modeled $12.44/kg](../factory/README.md), the opening charge alone costs about **$38.48/m²**. Grant all its performance targets, no downtime and a medium lasting the entire 25 years. The charge still exceeds the $8.06 ceiling. Even at the higher speed ceiling, zero pressure loss and zero cost for all other equipment, that loading could afford about **$2.61/kg**. A fast thin film with smaller loading changes the comparison. It must still deliver enough molecules per inlet hour.

A counterexample to using this result indiscriminately is the separate $16.32/MWh [Kuwaiti tariff sensitivity](../worldpower/README.md) transplanted to Cairo weather. The zero-loss budget rises to $65.44/m². No claim of entitlement, cost of supply, matched climate or viability follows. The bound leaves resource-driven and materially cheaper designs open.

[Hourly-optimization results by year](margin.csv) · [Reproduce](margin.py) · [Price and climate conventions](README.md). Product output columns refer to tonnes per open square meter in a hypothetical independently optimized dispatch. They ignore regeneration, aging, maintenance and obstructions. A zero output in this table means no profitable operating hour under the relaxation. It is distinct from process simulation failure.
