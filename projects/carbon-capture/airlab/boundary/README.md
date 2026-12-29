# Is it possible to buy enough energy for $5?

**The $5 plant-gate target fails even with a perfect sorbent in the following utility market.** Take outside air at 25 °C containing 420 ppm CO₂ on a dry basis. Deliver at least 95 mol% CO₂ on a dry basis at the same temperature and atmospheric pressure. Receive only metered electricity and heat at up to 120 °C. Grant zero capital and labor charges, zero degradation, reversible operation and vanishing recovery. Energy alone has the following lower bounds per gross tonne.

| Price case | Electric only | Heat only | Cheapest possible combination | Remaining budget |
|---|---:|---:|---:|---:|
| U.S. industrial average | $10.07 | $9.48 | **$9.48** | −$4.48 |
| New Mexico power, national U.S. gas | $6.93 | $9.48 | **$6.93** | −$1.93 |
| Daejeon power and gas scenario | $15.11 | $32.04 | **$15.11** | −$10.11 |

[Purchased utility evidence and dates](../energy/README.md) · [Utility cases](utility.csv) · [Relaxed purity](dilute.csv) · [Reproduction](dual.py).

The Daejeon case uses the flat high-utilization bill with recoverable VAT and an April gas price. The U.S. cases use 2025 industrial prices including a gas boiler at 85% HHV efficiency. These are scenarios. With 15–35 °C air, 400–450 ppm, the three price sets and these utilities, even the easiest corner costs $6.63/t. More dilute air, hotter ambient conditions, greater purity and positive recovery cannot reduce this bound.

## Including humidity

Assume ideal gases, an isothermal environment T at the feed pressure, steady cycles restoring all inventories, and no credits. No change to a consumable chemical, humidity reservoir or other resource supplies additional free energy. Let q be the feed dry CO₂ fraction, p the product dry CO₂ fraction and r the fraction of feed carbon recovered. Define

    d(p,q) = p ln(p/q) + (1−p) ln[(1−p)/(1−q)].

This is the ideal mixing free energy in units of RT per dry product mole relative to feed chemical potentials, grouping all other dry gases. Keeping their original proportions minimizes work. Splitting them further adds nonnegative relative entropy. Sum over both outlets by substituting μᵢ = μᵢ° + RT ln(xᵢP/P°) and using component conservation to cancel the incoming chemical potentials. Per mole carbon the dry-gas terms give

    W/(RT) ≥ d(p,q)/p + b d(y,q)
    b = 1/(qr) − 1/p                    dry reject moles
    y = (1/r − 1)/b                     reject CO₂ mole fraction.

A split reject stream costs at least as much by convexity. As r tends to zero the reject contribution vanishes. The derivative of d(p,q)/p is ln[(1−q)/(1−p)]/p², positive for p > q. Thus setting p at its minimum and dropping the reject term is favorable at every recovery. At p = 1 take the continuous limit.
If an outlet has water fraction s and the feed fraction is s₀, its relative entropy per wet mole equals d(s,s₀) + (1−s)d(p,q) when the other dry gases stay in their original proportions. Dividing by (1−s)p retains the dry bound for any product humidity. The same decomposition applies to the exhaust. An equilibrium condensate at T from an unsaturated feed carries nonnegative excess chemical potential relative to incoming vapor. Injecting water to evaporate in dry exhaust consumes a resource. Evaporation and other environmental gradients belong in a [different balance](../ambient/).

At 25 °C the most generous 95% limit requires **118.387 kWh of work equivalent per tonne**. One tonne has 10⁶/44.0095 mol CO₂. At 74.5% recovery and pure dry CO₂ the split takes 129.982 kWh/t. This agrees to rounding with the [prior calculation](../../sky/physics/minimum.csv) before real-fluid compression.

## Pricing any mixture

Let E be electricity and Q delivered heat, both in MWh/t. Heat supplied at or below U kelvin has at most φ = 1−T/U units of work value per unit heat, even with perfect recovery. The cyclic second law gives E + φQ ≥ W in common units. For positive electricity and heat prices e and h,

    eE + hQ ≥ min(e,h/φ) × (E + φQ) ≥ min(e,h/φ) × W.

Additional heat grades enter through the smallest work-equivalent price. A heat pump powered inside the plant counts only its external electricity and the work value of external heat. Internal latent heat recycle, exothermic adsorption and heat exchange can reduce irreversibility but cannot supply external work around a closed cycle. Thermal storage must end with the same inventory.

* To put **only energy** within $5 at this generous purity, power would have to cost at most $42.23/MWh or 120 °C heat at most $10.21/MWh thermal at reversible efficiency. With $2/t reserved and 50% exergy efficiency those limits are $12.67 and $3.06 respectively.
* Using U.S. average power and heat, the reversible upper limit on product dry concentration is **5.94%** for $5 and **1.20%** after a $2 reserve, allowing infinitesimal recovery. With only electricity the corresponding $5 purity is 4.72%, falling to 0.307% at 30% second-law efficiency. Further purification remains to be paid for.
* At the U.S. delivered heat price the heat source would have to be at least 277 °C even in a reversible heat-only plant. Heat that hot could drive a heat engine. Merely raising the steam temperature in a bill cannot deliver that conversion for free.
* If the plant buys raw natural gas instead of heat, **change the boundary**. At $4.57/GJ HHV a $5 budget buys 1.094 GJ. The 95% target requires at least 0.426 GJ of separation work per gross tonne, a work-to-HHV ratio of 39.0% before equipment. A $2 nonfuel reserve raises this requirement to 64.9%. For pure product at 74.5% recovery including [15 MPa compression](../energy/README.md), 0.691 GJ of work against $3 worth of fuel requires 105% of HHV. State the engine, recovered heat, auxiliary power, emissions and other resources before attributing savings to this path.

This argument does not exclude every DAC route. Wind, solar flux, daily humidity changes, thermal reservoirs, sacrificed reagents and mineral reactions have different resources and often different products. A low marginal price or a co-product credit changes the question. A counterexample must close the resource, product, capital, time and emissions ledgers together. Net permanent removal is a separate test.

Run `python3 dual.py` after the [energy tables](../energy/). In the output a recovery of zero denotes a limit, with no production at exactly zero. A blank required heat-source temperature means no finite temperature can meet $5 at that delivered heat price.
