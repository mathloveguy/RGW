# Can direct solar heat replace enough purchased work?

[Overview](README.md) · [Heat supply](solar_heat.csv) · [Aperture](aperture.csv) · [Outlet pressure](hot.csv) · [Finite strokes](stroke.csv) · [Air hydraulics](compression.csv) · [New material targets](AFFINITY.md)

**Decision.** Purchased low-temperature solar heat fails an exergy screen at representative costs. A plate that is simultaneously collector and sorbent can avoid buying that service. At 95 °C the two prior response targets lose most of their deliverable quantity when asked to regenerate near atmospheric CO₂ pressure. Charging replacements closes the $5 opening at $85.10/MWh. A warmer cooperative response is worth testing only with a credible pressure vessel, cycle life and area budget.

## Heat at a delivered price

Use pure dry CO₂ at 15 MPa, a 25 °C sink and 420 ppm dry inlet with 74.5% per-pass capture. For ideal dilute mixing plus the [real-fluid compression step](../../sky/physics/README.md) the reversible work is 129.982 + 61.991 = 191.973 kWh/t. For heat Q supplied at no more than Tₕ and purchased work E, with no other exergy source, a cyclic machine needs

    E + η Q ≥ 191.973,    η = 1 − 298.15/Tₕ.

This includes direct thermochemical transformations and heat pumps. It assumes common ambient reference states and no unpriced sinks, humidity work or pressure difference. With USD/MWh prices e and s the utility bill is at least 191.973 × min(e,s/η)/1000. The bound is generous because it permits fully reversible conversion and freely chosen utility shares.

* [Solar Heat Europe, pp. 3–4](https://solarheateurope.eu/wp-content/uploads/2024/10/EESF-Solar-heat-factsheet-f.pdf#page=4) gives indicative Madrid 95 °C hot water at €25–32/MWh thermal before subsidy in a design covering 50% of a preheating load. At the [Federal Reserve's 2024 average](https://www.federalreserve.gov/releases/g5a/20250106/) of $1.0820 per euro this is **$27.05–34.62/MWh thermal**. This is an industry estimate. It does not assure round-the-clock supply.
* [Codelco's construction announcement](https://www.codelco.com/denmark-s-prince-frederik-visits-world-s-largest-thermosolar-plant) estimated $23–26 million for the 39,300 m² Pampa Elvira installation with a land loan. [The operator](https://www.innergex.com/en/sites/pampa-elvira) reports 54,000 MWh thermal average annual contribution. [Román et al., Table 3](https://proceedings.ises.org/conference/swc2015/papers/swc2015-0133-Roman.pdf#page=5) give delivery up to 90 °C. Applying a favorable 7.5% annual charge to the announced amount gives **$31.94–36.11/MWh thermal** before O&M, replacement or backup. These are historical project-scale figures, without escalation, and no claim about a tariff paid by the mine.

At 95 °C, η = 0.19014. Even the low Madrid rate costs $142.26 per MWh of reversible work. Heat only would cost **$27.31/t**. The cheapest mix with $58.50/MWh electricity still costs at least **$11.23/t**. Heat-only break-even before equipment is $4.95/MWh thermal, falling to $2.01 if heat handles only the separation and $58.50/MWh electricity covers reversible compression. See [all prices](solar_heat.csv). Negative allowances indicate the other utility already exceeds the target.

## A collector formed from the contactor

One horizontal aperture receives hourly mean global shortwave irradiance I, with solar absorptance one and no rear losses. Consider direct thermal uptake at a selected temperature t between max(T₀,Tₐ) and 368.15 K. T₀ = 298.15 K is the process sink, Tₐ the local ambient temperature used for front losses. Use [NASA POWER 2024 hourly data](../../sky/climate/README.md) unchanged. Grant a constant reference sink, even on hot days, and disregard any energy in the difference between outdoor and process conditions. Exclude thermal concentration, direct photochemistry and geothermal or evaporative sources.

    L(t) = ε σ (t⁴ − Tₐ⁴) + h (t − Tₐ)
    F(I) = max_t [(1 − T₀/t) × max(0, I − L(t))].

Treat long-wave surroundings as being at air temperature, with σ = 5.670374419×10⁻⁸ W m⁻² K⁻⁴. The four scenarios in [solar.py](solar.py) use (ε,h) = (0,0), (0.9,0), (0.9,5), (0.1,2), with h in W m⁻² K⁻¹. The last requires a selective, low-loss design. No weather-specific coating or convective measurement is implied.

For the positive branch, the derivative has the sign of T₀(I−L) − t(t−T₀)L′, whose derivative is −2tL′−t(t−T₀)L″ ≤ 0. Check endpoints and bisect for the single interior maximum. Annual useful work is the sum over one-hour intervals. A plant operating solely on that work could pay at most

    installed USD/m² = 5 × annual kWh/m² / (0.075 × 191.973)

before any operating expense. [Aperture results](aperture.csv) also provide the variant using $58.50/MWh electricity only for compression. Substitute $1.3735/t and 129.982 kWh/t in the expression above.

| 2024 grid | Incident kWh/m² | Black surface reversible work, kWh/m² | With all work solar, $/m² | Subhour sensitivity, $/m² |
|---|---:|---:|---:|---:|
| Daejeon | 1,423 | 42.72 | 14.84 | 37.92 |
| Phoenix | 2,130 | 114.45 | 39.74 | 66.18 |
| Singapore | 1,646 | 72.22 | 25.08 | 49.94 |

The “black” case uses ε = 0.9 and h = 5. The last column addresses a timing pitfall. F is convex in I because it is the maximum of affine functions and zero. At fixed Tₐ, F at hourly mean irradiance is a **lower** estimate of the ideal instantaneous controller's time average. If all subhour I ≤ Iₘ = 1,400 W/m², the chord I F(Iₘ)/Iₘ gives an upper bound for that controller at the same Tₐ. The irradiance cap is an assumed sensitivity. The lossless result I(1 − T₀/368.15) needs no such cap. All comparisons assume instantaneous direct coupling at the current temperature and no transfer of heat between times. The earlier [concentrator test based on a physical prototype](../../sky/solar/README.md) used beam irradiance, actual cycle durations and a different device.

## A pressure ceiling leaves little usable swing

Use the [two hypothetical media](../../sky/heatpump/admitted.csv) with a Langmuir equilibrium and constant positive binding magnitude H in J/mol. Continue using the [40.935 Pa reference](HUMIDITY.md), hence a slightly different inlet benchmark from the first section. The cold state q_c is saturated at the **inlet** partial pressure, ignoring depletion, so the calculation favors the medium. Assume no water interaction, no added mechanical work, no inert dilution, no reaction-heat recovery and no thermal work extracted from the hot product. Use one cold adsorption and one hot desorption stage. Cascades need additional inventories and duties.

    u(t) = H (1/T₀ − 1/t)/R
    P₅₀(t) = P₅₀(T₀) exp[u(t)]
    q(p,t) = Q p/[p + P₅₀(t)].

At fixed loading the largest initial pressure is p₀ exp[u(t)]. Pressure falls continuously with declining inventory. For a constant 1 atm outlet at 95 °C even the fully equilibrated yield is limited to q_c − q(101325,t).

| Response | H, kJ/mol | q_c, mol/kg | First release at 1 atm, °C | Initial pressure at 95 °C, kPa | Yield at 1 atm and 95 °C, mol/kg |
|---|---:|---:|---:|---:|---:|
| 7269 | 107.15 | 2.511 | 90.79 | 151.88 | 0.170 |
| 218 | 114.51 | 2.361 | 85.71 | 266.93 | 0.563 |

These are [ideal equilibrium calculations](hot.csv). Near a few bar we use ideal pressure ratios for the working gas, then the actual 1 atm to 15 MPa reference increment. Treat extrapolated higher pressures as screening values requiring a fugacity calculation. At the Korean tariff sensitivity of $127.60/MWh, even compression from the **initial** pressure alone costs $7.10 and $5.98/t at 95 °C. At $85.10/MWh those values fall to $4.74 and $3.99/t, but they describe the first infinitesimal amount.

### Optimal fraction to withdraw

Let a = p₀/P₅₀(T₀), f be the fraction of q_c discharged and Y = f q_c. If a fraction z of the inventory has left, the log lift available is u − d(z), with

    d(z) = ln(1+az) − ln(1−z)
    A(f) = ∫₀ᶠ z d′(z) dz = −ln(1−f) − ln(1+af)/a
    D(f) = (1/f) ∫₀ᶠ d(z) dz = d(f) − A(f)/f.

Grant an unlimited number of separate collection pressures, each compressed reversibly from its equilibrium pressure. For one backpressure only, replace D by d. Define c = e K/1000 and b = 1000 m/(N M_C q_c), with m in USD/kg, N full heating events to retirement, e in USD/MWh and K = 15.6466. In this model even perfect passive desorption costs at least

    c [U* − u + D(f)] + b/f,

including only compression and medium replacement. Here U* = 11.7761 as in [the pressure balance](HUMIDITY.md). For the pressure ladder the derivative has the sign of c A(f) − b. Because A′(f) = f d′(f) > 0, the optimum is unique. At this optimum the value simplifies to c [U* − u + d(f)]. For a single outlet the root is c f² d′(f) = b. Both optima are independent of hot temperature within this model. Lower initial loading cannot improve the cost for the same absolute withdrawal. These formulae presume positive remaining compression work, as in the 95 °C cases.

[Results for $0.30/kg and 25,000 thermal cycles](stroke.csv) assume the same cycle life for all stroke depths.

| Response | Electricity, $/MWh | Best ladder yield, mol/kg | Compression + replacement, $/t | Best single outlet, $/t | Largest affordable media $/kg with ladder |
|---|---:|---:|---:|---:|---:|
| 7269 | 58.50 | 0.586 | 4.288 | 4.699 | 0.972 |
| 218 | 58.50 | 0.616 | 3.695 | 4.079 | 1.910 |
| 7269 | 85.10 | 0.472 | **6.004** | 6.511 | 0.011 |
| 218 | 85.10 | 0.500 | **5.153** | 5.624 | 0.222 |
| 7269 | 127.60 | 0.375 | 8.680 | 9.315 | 0 |
| 218 | 127.60 | 0.400 | 7.423 | 8.011 | 0 |

A zero price allowance means even initial release cannot cover compression. The favorable $58.50 row for 218 requires a reversible-work efficiency of at least **71.10%** after reoptimizing f. Reserving $1/t for everything else raises it to **91.40%**. At 80%, $0.499/t remains, equivalent to at most 10.8 Pa for a 65% fan handling 1.847 million actual m³/t at this p₀ and 74.5% capture. This allocates the entire remainder to the fan. [Compression sensitivities](compression.csv).

### Price per aperture after paying for finite strokes

For the direct solar cycle, at each t deduct the optimal gas and replacement cost above from $5/t. The remaining margin is affine in 1/t. Its positive part can be written C max(0,1−Tᵦ/t) for suitable constants. Multiply by the available heat and divide by the reaction duty H/(3600 M_C) kWh/t. Thus the **same** optimization as F applies with T₀ in the objective replaced by Tᵦ. Allow uninterrupted heating, no sensible or water burden, no minimum stroke duration and a fully loaded cold charge whenever needed. The [initial-pressure comparison](passive_plate.csv) pays for no gas decline and shows a separate five-year media sensitivity. The [finite-stroke comparison](stroke_cost.csv) uses $0.30/kg every 25,000 strokes instead. These charges are alternatives.

At $58.50/MWh the Phoenix black-plate 218 case allows **$3.74/m²** installed after the ideal pressure ladder and media, using the hourly mean driver. The subhour chord allows $21.27/m². A low-emittance surface raises the hourly allowance to $33.85/m². At $85.10/MWh and the Korean tariff both previously modeled responses have zero available to equip a 95 °C plate even before any front losses. This is why the [new-response calculation](AFFINITY.md) asks what entropy, hotter pressure swing and area price would be needed together.
