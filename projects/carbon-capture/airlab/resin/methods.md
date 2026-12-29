# Derivation and sensitivity checks for the two beads

[Proposed builds](README.md) · [Source limits](evidence.md) · [Film and common model](resin.py) · [Graft and joint constraints](tether.py)

The calculations ask which requirements are mutually compatible under explicit assumptions. No model coefficient was fitted to a trial of either new formulation. Quantities called lower bounds apply to the stated models and input prices. Substantial spatial or chemical departures require a new calculation.

## 1. Sites and pressure

Let `w` be the final dry PEI mass fraction, expressed as starting free-base PEI. Nominal N inventory is `w / 0.043069` mol/kg from the PEI repeat unit, neglecting end groups. All N enters the efficiency denominator, including tertiary, insoluble and inaccessible N. At `w = 0.420` both beads have 9.752 mol N/kg. For a homogeneous reference, use

```text
P = (100000 − 0.8 × 3170) × 420 × 10⁻⁶ Pa
C = P / (R T) = 0.016513 mol/m³
Q = q × (1 + P_half / P)
P_half,hot = P_half × exp[(H/R) × (1/T − 1/T_hot)]
q_hot = Q × P_CO₂,hot / (P_CO₂,hot + P_half,hot)
```

Here H is a positive binding magnitude in J/mol. T is 298.15 K. [sites.csv](sites.csv) reports the reverse-loading reference and wet inventory thresholds. The cost screen grants full release of q, an optimistic relaxation even compared with these ideal residuals. Large changes in humidity, species, hysteresis or heat capacity invalidate a single-temperature extrapolation.

## 2. Why sparse tethers might retain enough polymer

Use a number distribution of chain masses with `X = chain mass / Mn` gamma-distributed with shape and rate `k = 1/(Mw/Mn − 1) = 2/3`. Its mean is one. This is one tractable distribution matching the assumed two moments. It gives no information about the actual low-mass tail. Selecting a random PEI N biases chain probability in proportion to X.

**Graft A.** Let r be dry PEI charged divided by the desired retained PEI. An effective fraction p of the incorporated benzyl links independently samples chains in proportion to N. Assume remaining links are redundant attachments and all sites substitute N–H. The mean number of effective attachments per chain of relative mass X is `z X / r` with `z = 0.026 p Mn / 43.069`, using Mn in g/mol. Under Poisson assignment, the free-chain mass fraction is

```text
E[X exp(−z X/r)] = (1 + z/(k r))^(−1−k).
```

If every unattached chain leaves and every attached chain remains, solve `r × [1 − (1 + z/(k r))^(−1−k)] = 1`. The left side increases towards `(1 + 1/k)z` because each term `r(1 − exp(−a/r))` is increasing to a for positive a. At Mn 600 even p = 1 gives a limit of 0.906. Simply adding more of that short polymer cannot reach the target in this model. At Mn 10,000 and p = 0.60 the solution is r = 1.0506. For ≥95% retention the minimum p is 0.585. If p = 0.30, retention is only 86.7%. [tethers.csv](tethers.csv) gives these thresholds. A measured molecular-weight histogram can replace the gamma expectation using its mass-weighted Laplace transform.

### Can a PEI chain reach the benzyl groups?

Even perfect intrinsic kinetics will not rescue buried handles. Approximate the area of smooth, long cylindrical pores of diameter d nm by 4000 V/d m²/g of precursor. If a reactive PEI segment reaches h nm into the wall, enlarging the cylinders by h gives the optimistic fraction of solid within reach

    f ≤ min(1, 1.05 V [(1 + 2 h/d)² − 1]).

Overlap reduces the accessible fraction in this model. For V = 1.90 and d = 29.5 the available area is 258 m²/g, requiring 1.006 substitutions per nm². At h = 1 only 28.0% of a uniform solid is reachable. Even full conversion there cannot provide the 58.5% independent attachment fraction required for 95% polymer retention. All-site accessibility would require h ≥ 3.32 nm. A larger 100 nm channel helps gas diffusion but raises this necessary reach to 11.26 nm.

A testable response is to concentrate VBC near the internal wall. Keep the same total VBC mass fraction, 6.57% of precursor. To put all of it in the reachable layer at h = 1 and d = 29.5 requires at least 23.48% VBC by mass locally, or 17.67 mol% at the same residual styrene/DVB ratio. For d = 100 nm this jumps to 75.47 mol%. [interface.csv](interface.csv) gives the calculation. These are reach sensitivities. Solvent swelling, connected micropores, uneven composition and reaction at the pore mouth can change them. Use size-dependent chemical accessibility and cross-sectional maps before relying on elemental chlorine.

### Network in the film

**Film B.** Suppose a fraction h of EGDE molecules form productive two-chain bridges. Unproductive loops and pendant ends are counted in the mass and excluded from bridge count. Under random independent end selection the mean degree is `z = 2 × 0.015 h Mn / 43.069`. To lie outside the connected macroscopic network a chain must have no link into its mass fraction g. Poisson thinning gives the largest solution

```text
g = 1 − E[X exp(−z g X)] = 1 − (1 + z g/k)^(−1−k).
```

The slope at zero is `z Mw/Mn`. A nonzero solution requires slope above one. The conditional connected mass is 96.1% at Mn 10,000 and h = 0.60, versus 55.6% at Mn 1,800 with the same assumed dispersity. [links.csv](links.csv) also inverts the equation at g = 0.95. A connected film can detach as a whole. Location, swelling, gel formation before pore entry, spatial correlations and extractable fractions must be measured. The network estimate is separate from the assumed manufacturing yield.

## 3. How much PEI fits?

Use 1.05 g/mL for dry support and deposited solids, fixed particle exterior, and connected cylindrical pores as a geometry test. The original support mass per final dry mass is `s = 1 − K w`. Graft A releases HCl equivalent, giving `K = 1 − 0.026 × 36.46/43.069 = 0.9780`. Film B adds both epoxides, giving `K = 1 + (0.035 × 134.18 + 0.015 × 174.20)/43.069 = 1.1697`.

For bare pore volume V in mL/g precursor, set `Vt = V + 1/1.05`. The occupied sorbate mass per dry kg is `A = 0.0440095 q + 0.018015 W`, where W is water in mol/kg. Test two *fixed* geometries with displacement α of 0 or 1 mL/g sorbate. The latter holds a severe constriction throughout uptake. It is not a time-resolved swelling law.

```text
Vopen = V − (1 − s)/(1.05 s) − α A/s
φ = Vopen / Vt
ρparticle = 1000/(s Vt) kg dry medium/m³
ρbed = (1 − ε) ρparticle
dopen = dbare × sqrt(Vopen/V)
```

For a chosen open void floor φ₀, let `B = V − φ₀ Vt`. Rearrangement gives `w ≤ (B − α A) / [K (B + 1/1.05)]`. Here φ₀ = 0.20 is an engineering screen. It is not a percolation threshold. [window.csv](window.csv) compares this cap with the minimum `w = 0.043069 q / η_N` for a given CO₂ efficiency η_N.

At α = 1, target 218, and the 25% RH scenario efficiency 0.2544, both need at least 39.97% dry PEI. At V = 1.22 the pore caps are 38.39% (A) and 32.10% (B). At V = 1.90 the caps rise to 53.61% and 44.83%. This explains the choice of 42% and the interest in a high-volume support. The same 42% would miss the CO₂ requirement for 7269 even before a humidity penalty if this efficiency held.

## 4. A rate test that permits arbitrarily fast chemistry

Consider a spherical bead of radius R initially free of CO₂, with uniform upper sorbed inventory `u* = ρparticle q` in mol/m³. Let u be total local CO₂, including gas, and c be gas concentration. Assume passive gas-only transport, `∂u/∂t = Dₑ ∇²c`, uniform constant effective Dₑ, and `0 ≤ c ≤ C`. Surface diffusion, mobile amines, intrabead convection, variable radii or preferential supply channels require a different model.

Integrating radially with weight `r²(1/r − 1/R)` and then over time gives

```text
∫₀ᴿ (r − r²/R) u(r,t) dr = Dₑ ∫₀ᵗ [c(R,s) − c(0,s)] ds ≤ Dₑ C t.
```

Dropping the nonnegative gas inventory on the left can only weaken the bound. For any fraction f of the total sorbed capacity, the least possible weighted inventory puts it into a fully loaded outer shell. Moving inventory outward lowers the weight per unit volume `1/r − 1/R`. The shell's inner radius is `xR` with `x = (1 − f)^(1/3)`. Integrating the shell gives the necessary time

```text
t ≥ a F(f)
a = ρparticle q R² / (C Dₑ)
F(f) = (1 − x)² (1 + 2x) / 6
```

The bound holds even for instantaneous irreversible capture under the stated uniform cap. It weakens if local storage exceeds q. The sensitivity column `max_mm_if_local_cap_N_over_2` uses a larger homogeneous cap N/2 and `f = q/N` to test the same absolute half-loading. An outer functionalized skin can change the cap profile entirely.

For equal straight gas pores the [Knudsen relation](https://catalogimages.wiley.com/images/db/pdf/9781119785248.excerpt.pdf#page=53) gives `Dₖ = dopen sqrt(8RT/(π M))/3`, with M = 0.0440095 kg/mol. Use optimistic `Dₑ = φ Dₖ`, ignoring molecular-collision resistance and tortuosity. The nominal 29.5 nm pore size is uncertain. The equal-cylinder estimate `4V/S` from 1.22 mL/g and 550 m²/g gives 8.87 nm. Evaluate that separately and include a hypothetical 100 nm case. No assumption that the entire surface conducts gas equally well has been verified.

| 218, 29.5 nm bare, 1 mm bead | 1.22 mL/g, α = 0 | 1.90 mL/g, α = 0 | 1.90 mL/g, α = 1 |
|---|---:|---:|---:|
| A lower time to 50%, min | 13.27 | 5.00 | 6.76 |
| B lower time to 50%, min | 38.75 | 8.20 | 13.06 |
| A largest diameter for 9.45 min, mm | 0.844 | 1.375 | 1.182 |
| B largest diameter for 9.45 min, mm | 0.494 | 1.074 | 0.851 |

The diameter test asks whether a whole bead can match the intrinsic timescale. It cannot identify the intrinsic rate. [A transport](tether_transport.csv) and [B transport](transport.csv) give the geometry, gas diffusivity and pressure sensitivity. Diameters extrapolated outside 0.30–1.25 mm serve as diagnostics only.

## 5. Cost and diameter cannot be separated

All prices are USD. Production scenarios below divide charged ingredients and a conversion allowance by the accepted dry yield. Prices for the precursor include fabrication of bare support, with no separate charge for its monomers. B uses a common coating retention factor. A uses the tether balance at p = 0.60. [A costs](tether_costs.csv) and [B costs](materials.csv) state all numerical assumptions.

| Scenario | Purchases and losses | A, $/kg dry | B, $/kg dry |
|---|---|---:|---:|
| PEI plus support | $22/kg PEI treated as pure, $3/kg dry precursor, free other inputs, no rejects, full B retention | 11.48 | 10.77 |
| Illustration | $22/kg at 95% solids, $5.25/kg precursor, $1/kg base, $20/kg monoepoxide, $4/kg EGDE, 95% B retention, $1.50/kg conversion before 90% acceptance | 16.47 | 17.20 |
| Price break | Hypothetical $4/kg pure PEI, $1/kg support and base, $3 and $4/kg epoxides, 95% B retention, $0.50/kg conversion before 95% acceptance | 3.02 | 3.19 |

The conversion allowances are placeholders for conditioning, reaction, solvent and wash recovery, analysis, labor and waste. Actual yields and costs are unknown. Applying $5.25/kg to wet B support at 39% solids raises its illustrative price to $21.84/kg finished. Price and solids anchors are in the [evidence record](evidence.md).

Use external void ε = 0.36, gas viscosity 1.85 × 10⁻⁵ Pa s, density 1.17 kg/m³ and fan efficiency 65%. The nominal superficial speeds v and depths L are 0.09423 m/s and 6.498 mm for 218, 0.07798 m/s and 7.857 mm for 7269. For diameter d, [Ergun pressure drop](https://neutrium.net/articles/fluid-flow/pressure-drop-through-a-packed-bed/) and fan cost at complete recovery are

```text
Z = (1 − ε)/d
ΔP = L v (150 μ Z² + 1.75 ρgas v Z) / ε³
F₀ = ΔP × 1000 × 70 / (M C × 0.65 × 3.6 × 10⁹)   USD/t
```

This correlation has uncertain accuracy with only a few bead diameters in depth. No filter, inlet, exit or manifold pressure has been added. Use measured pressure versus flow when available.

Grant five years of unchanged production at 90% availability (Y operating seconds), I = 1,800 s for all non-adsorption steps per cycle and perfect release and product recovery. The feed needs `b = ρbed L q/(v C)` seconds to fill the bed completely. For any fractional cutoff f one must spend `t ≥ max(b f, a F(f))` on adsorption. With dry price Pₘ,

```text
m = 1000 Pₘ/(Y q M)
medium + fan ≥ [m I + (m + F₀/b) × max(b f, a F(f))] / f
```

The fan term increases if exposure exceeds `b f`, because excess gas is admitted. The right side decreases while feed controls. Once diffusion controls, the derivative sign is that of `(m + F₀/b) a [f F′(f) − F(f)] − m I`. Here `F′ = (1 − x)/(3x)` increases. One bisection finds the minimizing f including a possible corner. For each 0.005 mm diameter interval between 0.30 and 1.25 mm, the smaller diameter minimizes diffusion time and the larger minimizes fan cost. Combining those favorable endpoints gives a lower bound over that interval. The minimum over intervals is `model_lower`. The best grid value `total` brackets the optimum of the relaxation. Neither is an achievable cost guarantee.

| 218, 29.5 nm, α = 0 | A model optimum, $/t | B model optimum, $/t |
|---|---:|---:|
| 1.22 mL/g, PEI plus support | 6.005–6.010 | 6.928–6.940 |
| 1.90 mL/g, PEI plus support | 4.783–4.785 | 5.068–5.071 |
| 1.90 mL/g, illustration | 6.670–6.673 | 7.793–7.797 |
| 1.90 mL/g, price break | 1.586 | 1.816–1.817 |

Values are rounded. [A tradeoff](tether_trade.csv) and [B tradeoff](trade.csv) give both bounds, dry annual output per dry kg, and the required full cycles for a medium-only $5/t budget. At 1.90 mL/g and 100 nm, B under PEI plus support reaches $4.936/t in this relaxation. That leaves about six cents for every other cost. The model cannot exclude all bead architectures or prices.

## 6. A joint procurement and chemistry test

Even discarding diffusion, choosing d = 1.25 mm and taking f = 1 gives a necessary price condition. Vary loading at fixed modifier or anchor moles per N and fixed assumed precursor price and pore volume. For A this implies making a new VBC fraction at each loading. With `s = 1 − K w`, write the charged cost as `Pₘ = P₀ + P₁ w`. Under fixed yield and input prices the slope P₁ is positive for the cases tested. Let `b₀ = 1000 (1 − ε) L q / (Vt v C)`. Then

```text
(P₀ + P₁ w) [I + b₀/(1 − K w)] ≤ (5 − F₀) Y q M / 1000.
```

The left side increases, so there is a unique upper loading when the zero-PEI intercept fits. Intersect it with the pore-volume cap from section 3. [cost_window.csv](cost_window.csv) reports the required minimum CO₂/N and the maximum purchased PEI price if the reference 25% RH efficiency held. [limits.csv](limits.csv) solves for the A support price at the fixed 42% recipe.

For V = 1.90 mL/g under illustrative pricing, the 218 price cap permits **29.13 wt% PEI on A or 25.95 wt% on B**. This would demand CO₂/N of at least 0.349 or 0.392 respectively at 80% RH. At 0.2544 instead, PEI must cost at most **$14.52/kg for A or $10.91/kg for B** before any plant cost or regeneration energy is charged. For 7269 the corresponding required efficiencies are 0.540 and 0.604, outside a purely paired carbamate model. These procurement thresholds assume constant amine efficiency only to expose the trade. Every change in loading, molecular distribution or support requires a new measurement.

## 7. Would a better uptake alone close the cost gap?

Apply a second stress with [EIA industrial power at $85.10/MWh](evidence.md), a fixed 76.5% air capture fraction, a 16,000-cycle replacement limit and five calendar years, whichever comes first. The recovery and cycle cap are comparison choices from the earlier project screens. Neither is an observed warranty. Hold velocity, thickness, dry bulk density and replacement price fixed. Relax the rate constraint completely, use the lowest pressure over the tested bead sizes and grant perfect release. Let λ = ρbed L/(v C × 0.765) and F be the adjusted fan bill. A kilogram of medium can deliver at most

    M q × min[16000, Y/(I + λ q)] kg CO₂ per replacement.

Even if q becomes arbitrarily large or the turn takes no time, the air feed limits output to M Y/λ. The maximum purchase price for this limiting case is (5 − F) M Y/(1000 λ). For any positive turn time a strictly higher or equal price rules out all finite q in this fixed design. [supply.csv](supply.csv) also solves the two lifetime inequalities for the minimum q when possible.

| 218, 1.90 mL/g precursor | A graft | B film |
|---|---:|---:|
| Fan at 1.25 mm, $/t | 0.709 | 0.709 |
| Maximum media price at the 218 loading, $/kg | 7.13 | 7.13 |
| Maximum price in continuous adsorption limit, $/kg | 12.89 | 11.13 |
| Illustrative finished medium, $/kg | 16.47 | 17.20 |
| Maximum purchased PEI price with all other illustrative terms, $/kg at 95% solids | 3.91 | 2.53 |
| Media and fan alone at 218, illustration, $/t | 10.61 | 11.05 |
| Media and fan alone at 218, hypothetical price break, $/t | 2.52 | 2.63 |

Thus the illustrative price cannot be rescued by site capacity alone under this geometry and recovery. Even granting the cheaper PEI-plus-support case requires ≥7.02 mol/kg for A and ≥22.16 for B. A exceeds the two-N-per-CO₂ cap of 4.88. B exceeds even one CO₂ per nominal N. Additional physical storage or a different stoichiometry would require direct evidence. Changing geometry or airflow requires revisiting pressure, mass transfer, recovery and capital together. The two cost tests in sections 5 and 7 use alternative assumptions. Do not add their bills.
