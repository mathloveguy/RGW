# How much can the owner pay for a humidity-swing medium?

[Overview](README.md) · [Steady recipes](pressures.csv) · [Replacement budgets](turnover.csv) · [Break-even RH](dry_limit.csv) · [Replayed hours](weather.csv) · [Natural variation](weather_swing.csv) · [Purchased liquid](evaporation.csv)

**Decision.** At 25 °C the media with very low water uptake sought for a thermal cycle would have little driving force available from a humidity cycle. Outdoor cycling without water purchase limits the affordable price even further. Paying for liquid water in an arid city can instead exhaust the budget through evaporation and compression alone. These are separate screens. A design with a separate water engine, thermal input or vapor store changes the control volume.

Use metric tonnes of dry, pure CO₂ at 15 MPa. The 2024 [weather table and provenance](../../sky/climate/README.md) supply five different RH traces. Replay **humidity only** at a common 25 °C for these comparisons. This is a diagnostic, not a prediction of production at the site. The weather examples use RH on the specified sampling grid and omit missing station hours. Hourly data can miss large short swings. The prices in [energy](../energy/README.md) are sensitivities, with $58.50/MWh a favorable 2025 US industrial state average and $85.10/MWh the national average. Scope and assumptions matter more than cent-level differences.

## 1. Joining a pressure measurement to a replacement bill

Consider a kilogram of dry complete medium, support included, in an isothermal sealed unloading step. Write

    p₀ = 420×10⁻⁶ (100000 − 0.80 × 3169.929339) = 40.935 Pa
    H = ln(0.80 / a_d)                      for dry activity a_d < 0.80
    Y = mol of CO₂ delivered per kg per cycle
    U = ∫ [(μ_out − μ₀)/(RT)] dn / Y        mol-weighted log fugacity lift.

Hold p₀ fixed across RH, for comparison to the [prior response targets](../../sky/materials/README.md). At low pressure U ≈ ln(p_geometric/p₀). Average the log **partial** pressure over moles actually delivered. The dry CO₂ mole fraction varies slightly with RH if total pressure is held fixed. Start at a stable dry equilibrium. Exchange water only with the wet reservoir during unloading. Fix mechanical boundaries, spectator potentials and material inventory. Return the same complete module to its starting state. Exclude other work, temperature swings, pressure credits from trapped gases, flushed CO₂, depletion and other streams. A unit relying on any exception needs its balance extended.

For a derivation, follow the [earlier support inequality](../../sky/physics/HUMIDITY.md). Let A be free energy per kg divided by RT after subtracting reference chemical potentials times inventories. Define Ψ(v) as the maximum of v w − A over all states, with v the log water activity relative to dry and w the absolute water loading. At the dry start Ψ(0) = −Aᵢ. At the end Ψ(H) ≥ H w_f − A_f. The unloading exergy balance gives A_f − Aᵢ ≤ H(w_f − w₀) − UY. Since w at fixed p₀ is a supporting slope of the convex Ψ,

    UY ≤ Ψ(H) − Ψ(0) − H w₀ = ∫₀ᴴ [w(v) − w₀] dv ≤ H W.

The final inequality assumes w(H) − w₀ ≤ W. Absolute w(H) ≤ W suffices. Include void and gas inventories with a common zero. Independently zeroed curves cannot establish this bound. Also, to provide RT U per mol delivered over a closed cycle by transferring water down a fixed activity difference H, net consumption must be at least U/H mol per mol CO₂. This grants the full reservoir gradient to every molecule. Finite outlet humidity and irreversibility generally make it worse.

Take W = 0.47990 or 1.61698 mol/kg, the water at 80% RH in [7269 and 218](../../sky/materials/joint.csv). Preserve only this ceiling. Allow new coupled chemistry. Exactly independent water and CO₂ adsorption would give no humidity-induced equilibrium release.

At 25 °C, K = RT/(3600 M_C) = 15.65 kWh/t per log unit, for M_C in kg/mol. Pure CO₂ compression from 1 atm to 15 MPa costs at least G = 61.991 kWh/t from the [real-fluid Gibbs difference](../../sky/physics/fluids.csv). Combine the dilute-gas approximation up to 1 atm with that dense-fluid increment,

    U* = ln(101325 / p₀) + G/K = 11.7761.

This benchmark neglects inlet depletion, and is intentionally easier than the 74.5% recovery case. Permit U up to L, with L set by a pressure ceiling or by U* itself. At L = U* allow all delivery work to come from the humidity source. This is a limiting work credit. There is no evidence of a solid discharging dry 15 MPa product by this method.

For power e in USD/MWh, net water s in USD/m³, replacement price m in USD/kg and N cycles to disposal, take one tonne of water per m³. Grant reversible handling of separate gas cuts, no other expenses and no time value of money. For 0 < U ≤ L ≤ U*,

    C ≥ e K (U* − U)/1000 + s (M_W/M_C) U/H + 1000 m/(M_C N Y)
      ≥ e K (U* − U)/1000 + [s M_W/M_C + 1000 m/(M_C N W)] U/H.

The second expression is linear in U. At U = 0 even power alone costs over $5/t at each price tested. Therefore a necessary condition for any cut to fit is that the expression at U = L fit. This allows variable-pressure collection without cherry-picking the highest pressure. A negative margin rules out even free media within the boundary. A positive one buys **all** remaining items.

### A very dry intake

[Computed values](pressures.csv) for 15% → 80% RH follow. The yield ceilings and water minima shown are conditional on the full listed lift.

| Maximum lift | Y for 7269, mol/kg | Y for 218, mol/kg | Water, m³/t | Residual power, kWh/t | Power at $58.50/MWh, $/t |
|---|---:|---:|---:|---:|---:|
| 0.6 kPa | 0.299 | 1.008 | 0.657 | 142.245 | 8.32 |
| 5.75 kPa | 0.162 | 0.547 | 1.209 | 106.883 | 6.25 |
| 1 atm | 0.103 | 0.346 | 1.911 | 61.991 | 3.63 |
| Full delivery work | 0.068 | 0.230 | 2.880 | 0 | 0 |

The 5.75 kPa point approximates the last wet **adsorption** datum in [Guzzo, Wade and Schulze](https://doi.org/10.1016/j.cej.2025.163024), [supplement S5–S6](https://ars.els-cdn.com/content/image/1-s2.0-S1385894725038586-mmc1.docx). Neither it nor the hypothetical 0.6 kPa case establishes an integrated desorption pressure. [Prior Fiban assessment](../../sky/moisture/README.md).

At 1 atm the largest water price before all other costs is **$0.719/m³**. At $1/m³ the two utilities cost at least $5.54/t. At an illustrative $0.50/m³ and an optimistic 25,000 complete swings, maximum media prices are **$0.047/kg** for 7269 and **$0.159/kg** for 218. Even a hypothetical $0.30/kg purchase would require a dry sink no wetter than 0.985% or 9.57% RH respectively. All costs here exclude supports bought separately, financing, replacement labor, pressure vessels and maintenance. Include support mass in the loading denominator even in this favorable case. The comparison at $1/m³ and full passive delivery would still cap the two media near $0.159/kg and $0.536/kg.

### Which hours would one buy?

With a constant 80% source and the same price of water at every hour, set H_t = ln(0.80 / a_t). For H_t > 0 the maximum available to pay for one kg in one complete cycle is the positive part of

    W [ M_C H_t (5 − e K (U* − L)/1000) / L − s M_W ] / 1000.

To see why, fix U. A positive variable margin favors the largest permitted Y. Substituting Y = W H_t / U leaves a negative constant times 1/U plus a constant, so the best slot is at L. Permit the operator to pick the most valuable slots with perfect foresight, limited to 25,000 cycles across five identical years and one or six complete cycles per observed hour. No capital recovery or sorbent degradation is charged. The [schedule](weather.csv) is a ceiling for those assumptions, even if a real bed cannot complete a swing that fast.

For 218 at 1 atm and $1/m³, only 505 of the 8,694 Phoenix station samples have any room. At one cycle per hour these slots could pay at most **$0.00925/kg** in five years, or $0.0555/kg at six cycles per hour. Neither Daejeon series has a paying slot. At $0.50/m³ Phoenix station could theoretically afford $0.174/kg or $0.411/kg. This sensitivity motivates testing the actual source price and availability.

## 2. A passive device exploiting naturally changing humidity

Suppose instead that no water is bought. The **only** water reservoir at any time has the local humidity. All stores including auxiliary desiccants, vapor tanks and trapped water must fit a total swing W per kg. Take an annual closed cycle, constant temperature and fixed CO₂ reference potential. Let v_t = ln(a_t) for each observed hour. No outside work or additional reservoir is admitted during passive concentration. Assign all downstream work to electricity. Write w_t for water inventory after exchanges with hour t and choose its common minimum as zero. Summation by parts bounds the annual CO₂ work E in mol × RT per kg,

    E ≤ Σ_t v_t (w_t − w_{t−1}) = Σ_t w_t (v_t − v_{t+1})
      ≤ W Σ_t max(v_t − v_{t+1}, 0) = W V.

This allows perfect foresight, instantaneous switching and arbitrarily many mechanical cycles with a given reservoir. Repeating a cycle against **unchanged** humidity cannot increase V. Count year-end wrapping, and model changes between retained samples as single jumps. Here W is an explicit bound on **all dynamic water storage**, stronger than the single equilibrium test above. Clipping v at ln(0.80) defines an idealized operating trace. The [unclipped alternative](weather_swing.csv) requires that W still hold at higher RH. Measured subhour variation, other temperature histories and a larger storage inventory require recalculation.

Annual CO₂ throughput at lift L is at most W V M_C / L kg/kg. The same endpoint argument gives the cap on purchase price. With 218, clipping at 80%, five years without discounting and $58.50/MWh,

| Trace | Annual log fall V | kg CO₂/kg/year at 1 atm | Affordable $/kg at 1 atm | Affordable $/kg with all delivery work passive |
|---|---:|---:|---:|---:|
| Daejeon grid | 107.56 | 0.980 | 0.00673 | 0.01625 |
| Daejeon station | 238.90 | 2.176 | 0.01494 | 0.03609 |
| Phoenix grid | 419.36 | 3.819 | 0.02623 | 0.06335 |
| Phoenix station | 476.36 | 4.338 | **0.02979** | **0.07197** |
| Singapore grid | 25.11 | 0.229 | 0.00157 | 0.00379 |

The Phoenix station case with $0.30/kg material would require at least 16.28 mol/kg of active water swing at 1 atm, over ten times the 218 ceiling. Even with all delivery work passive it needs 6.74 mol/kg. A separate hygroscopic machine with a large water inventory could change the comparison, but it would require a separate bill of materials.

## 3. Buying water at an arid site

Now allow a pure liquid source at activity **1** and impose **no** limit on uptake, cycle speed or water storage. Set dry x = 420 ppm, recovery r = 0.745, y = xr, P = 101325 Pa, pₛ = 3169.929 Pa and w = a pₛ/(P − a pₛ). Add b mol water per mol dry air into the single atmospheric reject stream. The [finite-air mixing balance](../../sky/climate/README.md) extended to pure 1 atm product gives the reversible work to that point in kWh/t,

    g(d,w) = (1−x) ln(1−x) + (d−1+x) ln(d−1+x) + w ln w − (d+w) ln(d+w)
    F(b) = K [g(1−y,w+b) − g(1,w) − b ln(pₛ/P)] / y.

For compression supplied only by electricity use G + max(0,F). With ideal conversion of surplus evaporative work into compression, use max(0,G + F). For either choice add the cost s b M_W/(y M_C). Differentiate the cost on its power-consuming branch. The unconstrained optimum outlet water pressure is pₛ exp[−1000 s M_W/(e K M_C)]. Clamp b at zero from below and stop earlier if the power-consuming branch ends. This shadow price accounts for the loss in drying potential as the exhaust becomes wetter.

Use **$1.960/m³**, the low-season inside-city marginal rate of [$4.93 plus $0.62 per 100 cubic feet](https://www.phoenix.gov/content/dam/phoenix/waterservicessite/documents/rates_effective_march_2025.pdf#page=1) for incremental large-volume use. Apply it generously every hour, omitting fixed fees, taxes, treatment and delivery upgrades. Arizona industrial power averaged [$80.50/MWh in 2025](https://www.eia.gov/electricity/annual/html/epa_02_10.html). Include New Mexico's $58.50 comparison separately. No Phoenix industrial contract, physical supply or water right is established.

[At the driest Phoenix station hour](evaporation.csv), 2% RH in this replay, giving the compressor only electricity costs at least **$6.91/t** with the Arizona price or **$5.55/t** with the lower power price. Either requires 0.981 m³/t even in that best hour. No observed hour passes. Granting full conversion into compression changes the best cost to $2.99/t and leaves 1,171 of 8,694 hours below $5/t. The gridded sample gives $3.45/t and 788 of 8,784 hours. Those openings require actual high-pressure work transfer and very low fixed cost per online hour. No result here demonstrates that mechanism or prices its hardware. The finite-air result assumes no separate dilution stream and no thermal or pressure resource from the environment.

### Decisive measurement

Meter water exchange, outlet partial pressures, delivered moles, dry residuals, parasitic work and the complete water inventory on the **same** sample. Integrate the humidity ramp at p₀ and log partial pressure over the recovered cut, including the tail. If delivered E appears larger than the measured area, audit the gas blank, spectator flows, dry equilibrium, loading origins, purge and thermal history first. To test an unpowered weather cycle, log local RH at the fastest resolvable response of the bed and repeat the variation calculation. Comparing data at two sampling intervals quantifies the sensitivity to missed excursions. A process using extra air or evaporating into an external sink must report that sink and its hardware explicitly.
