# From a fitted response to a physical cassette

**The 500 µm gap creates a purity problem.** A passing compact bed can fail with the same chemistry and the same active mass spread across a porous sheet. A 250 µm slit and 0.35 kPa final cold inert partial pressure give the most passes here. Even there only the harder water target (7269) passes every trial. It reaches a median 99.1% of the corresponding compact bed's annual output. There is no demonstrated material with that response.

[Design before evaluation](PLAN.md) · [Annual records](raw.csv) · [Operating checks](quality.csv) · [Fleet summary](transfer.csv) · [Price records](prices.csv) · [Cost summary](costs.csv)

## Why the carrier matters

Keep the dry medium loading per open frontal area B = 476 L₀ and the old superficial velocity u. L₀ is the compact packing depth in meters. The proposed wall has density ρ = 220 kg/m³, thickness w = 200 µm and clear gap g. For plate thickness s = 33 µm, equivalent circulating fluid thickness h = 50 µm and n = 6 pitches between heat planes, the geometry per kg is

    packed density    ρₚ = ρw/(w+g)
    active path       L = B/ρₚ
    velocity in slit  v = u(w+g)/g
    pressure loss     12 μ L v / g²
    gas void          1/ρₚ − 1/1123.1 + 0.002/B
    shared plate      1/(ρwn)
    face multiplier   1+(s+h)/(n(w+g)).

The gas void includes a 2 mm equivalent communicating header. All pore space is assumed to communicate. The skeletal density and the weak air Henry slope transfer from the [prior bed](../../sky/amine/bed.hpp). Use 1.8448 × 10⁻⁵ Pa s for air viscosity at 25 °C here. Fully developed laminar slit pressure loss excludes entries, water films, screens and external air distribution. The [plant estimate](../plant/METHOD.md) adds those allowances separately. At 218 and 500 µm this gives 49.21 mm path, 5.75 Pa, 3.79 m² plate per kg, and 15.67 L/kg total void against 1.86 previously. A 20 mm specimen at the same velocity would change the available mass and test a different response.

The plate and water add 1.096 kJ/kg/K using densities 2,710 and 1,000 kg/m³ and heat capacities 0.899 and 4.18 kJ/kg/K. Include their heat capacity in the exposure, gap reset and regeneration calculations. The [static resistance check](slits.csv) approximates the maximum rise between parallel thermal planes by q″ × [1/H + n(w/kₛ + g/kₐ)/4], from a uniform source in a symmetric half slab plus a contact resistance. At 1,000 W/kg the one-face heat flux q″ is 1,000 ρwn/2. H is the surface conductance. The [uncertain contact and gas conductivity](stress.csv) are stress cases. The calculation cannot establish heat spreading, mechanical survival, seal integrity or simultaneous fluid distribution. Retain the earlier system conductance and actuator limits in the annual solver.

At 25 °C the residual air is approximately pᵢ [V/(RT) + 0.00009] mol/kg with V in m³/kg, pressure in kPa and R in kPa m³/(mol K). Releasing 1.50 mol CO₂/kg after a 1 kPa inert cut leaves only **0.280 mL per 10 g** of additional dry air at 100 kPa, 25 °C before the 99.5% limit. Below 1.275 mol CO₂/kg it would fail even with zero leakage at complete inert release. This [one-cut calculation](purge.csv) is a warning, independent of the dynamic sequence. The annual solver tracks the actual discharge and retained inventory.
## Full-year transfer

[Replay](replay.py) uses a temporary copy of the [chronological finite-volume model](../../sky/thermal/years.cpp). A row passes when there is no clock or numerical fault, positive annual delivery, every release meets the dry purity threshold and credited carbon divided by incoming carbon is at least 0.745. The product plane is upstream of the final dryer. Each cell below is the pass count out of 16 runs (eight site-years × two hot release rates).

| Response | 250 µm, 1 kPa | 250 µm, 0.35 kPa | 500 µm, 1 kPa | 500 µm, 0.35 kPa | 1 mm, 1 kPa | 1 mm, 0.35 kPa |
|---|---:|---:|---:|---:|---:|---:|
| Resin response, split | 9 | 12 | 0 | 10 | 0 | 10 |
| 218 | 10 | 10 | 3 | 10 | 0 | 10 |
| 7269 | 9 | **16** | 6 | 15 | 0 | 8 |

Six runs stop on the gas saturation check in the Daejeon 2025 input. The model omits local condensation there. Those rows cannot certify performance. The successful 7269 setting has 48,119 discharges, worst dry purity 0.99674, minimum annual recovery 0.76016 and median thermal duty 5.41 GJ/t before plant losses. With U.S. utility prices and a heat pump its median 15 MPa cost is $1,349/t at engineering costs or $576/t in the cost-down case. Gas gives $1,289/t and $548/t. Use these as paired comparisons on those climates.

The [price transfer](price.py) sets shared panel area and vessel volume explicitly, allows 65% usable rack fill, and still uses the optimistic vacuum sizing proxy of the [first plant study](../plant/README.md). The 2023/25 geographical panel, [wet suction calculation](../lift/README.md) and [denser sheet](../compact/README.md) separately challenge those assumptions. Even the split row borrows only the fitted equilibrium response. Commercial resin beads cannot simply be put between 200 µm walls and treated as a continuous film.

Run `python3 shape.py`, `python3 replay.py` (C++17 compiler, many hours) and `python3 price.py` here. Repricing alone uses the saved records. The optional AIR_STUDY variable selects an alternate checkout of the previous sky directory.
