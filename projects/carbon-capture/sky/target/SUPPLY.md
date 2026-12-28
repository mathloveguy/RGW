# Is low-cost energy available when needed?

[Calendar](CALENDAR.md) · [Calculation](supply.py) · [All cases](PV.csv)

The illustrative $12/MWh and $0.40/GJ contract requires metered, delivered utilities at the hours the process runs. No identified contract supports those terms.

## A local price check

[Korea Power Exchange](https://kpx.or.kr/smpYearly.es?device=pc&mid=a10606080400) reports a 2024 average mainland system marginal price of KRW 128.33/kWh. At the [Federal Reserve annual conversion](https://www.federalreserve.gov/releases/G5A/20250106/) of 1,363.4381 KRW/USD, that is **$94.12/MWh**. The number serves as a wholesale sensitivity, with no time weighting, demand charges or claim about the tariff available to a plant. Combining this price with $1/GJ delivered heat yields **$19.02/t** on the Daejeon station scenario before missing services. The $5 subtotal would require electricity no higher than $15.54/MWh at $0.40/GJ heat with no provision for omissions.

## A fixed-schedule PV and storage calculation

Use hourly NASA POWER global horizontal irradiation g as the hourly kWh output per installed kWp under a lossless, horizontal, linear PV conversion. Apply the same site's grid series to the paired station. This ignores tilt, tracking, degradation, inverter limits and conversion losses. Use [IRENA, Renewable Power Generation Costs in 2024, summary](https://www.irena.org/-/media/Files/IRENA/Agency/Publication/2025/Jul/IRENA_TEC_RPGC_in_2024_Summary_2025.pdf#page=4) for scenario anchors of $691/kW utility solar PV and $192/kWh storage. Applying the latter per **usable output** kWh favors storage. Annualize both at 7.5% and charge zero maintenance and no separate power conversion or replacement. These are global cost anchors applied mechanically to a hypothetical system.

The [event file](pilot.cpp) records every exposure and turnaround. Spread fan work uniformly across exposure, and vacuum, dense product compression and heating across the following 30 min. Integrate the fractions that fall into each UTC hour. Scale all loads by a uniform 90% availability. Subhourly peaks and correlated downtime are unresolved. One scenario buys heat at $0.40/GJ. Another uses electricity for heating with a coefficient of performance of 0.5 times the Carnot value, a source 5 K below ambient and a sink 8 K above regeneration. The heat pump has no quoted performance or embodied cost.

**Minimum storage for one repeating load profile.** For installed PV rating k, demand d and round-trip fraction η, define the deliverable energy deficit in hour t as

    aₜ = max(dₜ − k gₜ, η(dₜ − k gₜ)).

Put all loss on charging. Permit curtailment and unlimited charging or discharging rate. A positive sum of a over the year makes repetition infeasible. Otherwise the minimum usable store is the greatest nonnegative sum over any cyclic interval. Necessity follows by drawing down over that interval. For sufficiency take the running drawdown in a repeating history. With surplus spilled when full, the drawdown is the current prefix sum less the smallest preceding prefix sum, bounded by this maximum. This satisfies the storage recurrence. Two copies of the year suffice because a whole extra year adds no positive deficit. This construction does not grant an unearned initial charge.

Every interval sum is convex in k, as is their maximum. The feasible ratings form a half-line. Binary search for its lower end, then minimize 691 k + 192 B(k) over feasible ratings. The cost at the lower end divided by 691 bounds the required search above. Comparing endpoint and interior costs handles the zero-storage corner. For all-year demand D and yield G on the same year, k ≥ D/G is a separate energy-only lower bound even with ideal free storage.

| Half-rate, 90% storage efficiency | Energy-only PV floor for electricity, $/t | PV kWp per t/y | Usable kWh per t/y | External heat, subtotal | Heat pump, subtotal |
|---|---:|---:|---:|---:|---:|
| Daejeon station | 5.64 | 0.248 | 0.749 | $26.24 | $97.15 |
| Phoenix station | 4.00 | 0.260 | 0.434 | $21.92 | $79.84 |
| Singapore grid | 4.84 | 0.175 | 0.530 | $18.88 | $66.75 |

Capacity columns apply to purchased heat. See [full table](PV.csv) for heat pump sizes and alternative weather, material and storage assumptions. At Phoenix station the electricity-only floor plus face, resin and external heat totals $6.18/t before any battery. To reach $5/t even with free storage would require PV at roughly $487/kW or less under this yield assumption. These are bounds only for that specified supply, yield and demand. Flexible operation can change demand, annual utilization and ownership costs. A site using a different resource must meter its own supply.
