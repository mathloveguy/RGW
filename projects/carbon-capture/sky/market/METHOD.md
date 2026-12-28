# Can a flexible plant live on cheap hours?

The [result](README.md) concerns a dispatch model. It does not grant a wholesale connection or treat payments for using electricity as a reduction in equipment cost.

## Timed episodes

Pair the German/Luxembourg day-ahead price for each local 2024 trading hour with its UTC record of weather near Berlin. The air concentration stays at 420 ppm dry. [pair.py](pair.py) aligns all 8,784 physical one-hour periods, including daylight-saving transitions. Hour zero starts 23:00 UTC on 31 December 2023. The mean is €78.512/MWh. Of these hours, 457 have negative prices and 62 have zero. Use $1.0820 per euro and floor prices at zero except where explicitly showing the effect of payment to consume energy. Omit fees, network, delivery, hedging and exchange charges.

For each specified material and hardware case, replay [the current-reading controller](../heatpump/live.cpp) to obtain a catalog of completed or partial cycles. Every 10 s feed step charges fan work at that instant. Spread the ramp heat-pump duty, air purge and temperature reset after gaps uniformly over 10 min. Use the next 10 min for hot withdrawal and its heat pump and the last 10 min for dense compression of accepted product. This time allocation models an equipment bank. Pulses are integrated over each hour. Apply 90% availability and 8760/8784 uniformly to mass and energy. Verify that total work and inventory-adjusted mass agree with their annual ledger before scheduling. Unfinished final feed remains in that ledger.

## Flexible selection without a spurious carbon credit

For each catalog event j, take air feed fⱼ, delivered dry CO₂ sⱼ and carbon drawn from air rⱼ (uptake less purge and off-spec venting), in kg per dry kg. Use Aₕⱼ for metered electricity in kWh per dry kg in hour h of event j. Let xⱼ denote the kg of installed medium assigned to that event per annual tonne and S the total installed kg per annual tonne. Nonnegative xⱼ ≤ S can reduce any event independently. This relieves inter-cycle state continuity and grants perfect price foresight. The resulting schedules are optimistic within that event catalog. They do not prove an optimum over other equipment, locations or retimed cycles.

Normalize the output requirement to one tonne by scaling both capacity and assignments together. This is the linear-fractional change of variables. To debit extra initial inventory without crediting retained carbon require

    Σ sⱼ xⱼ ≥ 1000,     Σ rⱼ xⱼ ≥ 1000,     Σ fⱼ xⱼ ≤ 1000/0.745.

At an optimum the smaller of the first two sums equals 1,000 because installed medium has a strictly positive cost. In addition to purchased electricity, charge S times [0.30/5 + 0.075 × 5/(476 L)] dollars per year for face and active medium at thickness L in metres. Every event has its own dry quality screen. A rejected event carries no accepted output.

With no storage, the only load is Ax. In the paid storage case choose nonnegative grid-to-process g, grid-to-store c, discharge d, deliverable stored energy b and capacity B. All energy units are kWh per annual tonne.

    g + d = Ax
    bₕ₊₁ = bₕ + 0.90 cₕ − dₕ,    0 ≤ bₕ ≤ B,    b_end = b_start.

Pay Σ priceₕ (gₕ + cₕ) plus 0.075 × 192 B, using the [storage cost assumption](../target/SUPPLY.md). The optimizer receives no export revenue, free initial energy or negative tariff. It has unlimited charging and discharging power. Concurrent flows can be redundant at zero prices. A separate favorable case grants the battery for free and limits imports in any hour to four times the full-profile mean per installed kg. The capacity returned by a zero-price storage solution need not be minimal. Use its cost only. [Code](optimize.py) checks cycle and year balances, activation bounds, recovery, objective reconstruction and the cyclic storage constraint.

## Closed-form cross-check on a different service

Imagine constant specific electricity e in kWh/t and ownership cost F in $/t at all-year output. Grant free lossless storage, no time restrictions and charging capacity equal to R times the mean full load. Sort the nonnegative price series p from least to greatest. With q = N/R and H equivalent cheapest hours used, 0 < H ≤ q, the cost is

    C(H) = [F q + e Σⱼ≤H pⱼ]/H,

where the last hour contributes its fractional share. To see optimality, move any purchase made in a higher-priced hour to a cheaper hour with unused capacity. On each interval between integer H the objective is constant plus a constant divided by H. Check only integer endpoints and q. This simplified sensitivity in [hours.csv](hours.csv) uses e and F from each full calendar even if that calendar fails the recovery test. It illustrates loss of utilization in isolation. It is distinct from the timed, variable-yield, 90%-efficient storage program.
