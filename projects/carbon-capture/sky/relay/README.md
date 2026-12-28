# Test pressure timing before buying another compressor

[One-second control](release0.csv) · [One-second split](release3.csv) · [Comparison](central.csv) · [Nine conditions](primary.csv) · [Weather transfer](RESULTS.md) · [Experiment](../proposal/README.md)

**Question.** Can the early, water-rich release be cooled at higher pressure and the late gas collected under deeper vacuum, without losing the working capacity that pays for the bed? The [equilibrium calculation](../amine/MODEL.md) held the upstream path fixed. This study lets that path change with the valve setting. It restores the final carbon and water inventories to the next adsorption and repeats until the simulated cycle closes. No experimental rate is inferred.

## The central comparison

Reference A uses 420 ppm dry outdoor-equivalent air, 25 °C, 50% RH, 100 kPa, a 12 mm bed and a face velocity of 0.072 m/s. Close the intake at an integrated 75% air endpoint. Model 1 is a hypothesis about humidity. Allocate 15 minutes each to preheat including cold air withdrawal, hot withdrawal, and cooling. Assume **instantaneous equilibration by the end of preheat**, a uniform 110 °C during withdrawal and an available hot-side swept volume up to 3 L/s per dry kg. Use 5% chamber pressure margin over the active line, a 30 °C condenser and a common hot release coefficient 0.010 s⁻¹. Timed discharge is the only rate limit on the hot side. Check cooling and heat transfer separately.

| Outcome at cyclic convergence | 3 kPa for 900 s | 18 kPa for 540 s, then 3 kPa for 360 s |
|---|---:|---:|
| Air contact, h | 2.039 | 2.020 |
| CO₂ delivered before conditioning loss, mol/kg | 1.157 | 1.146 |
| H₂O released, mol/kg | 3.933 | 3.914 |
| CO₂ per 10 g charge | 0.509 g | 0.505 g |
| Dry purity after blending | 99.900% | 99.899% |
| CO₂ left, mol/kg | 0.0565 | 0.0654 |
| Hot outlet suction volume per 10 g after cooling | 42.77 L | 8.66 L |
| Reversible vacuum work including the same purge convention | 112.43 kWh/t | 45.94 kWh/t |
| Modeled electricity including dense product | 327.40 kWh/t | 216.59 kWh/t |
| Engineering subtotal at the same 45 min turnaround | $64.52/t | $61.39/t |

**The paired saving is $3.13/t before the extra hardware.** About 81% of the carbon leaves through the early path in the split run. The last 6 min of deeper vacuum restore capacity. Sending every cut from that *same* trajectory to the 3 kPa line instead would use 112.56 reversible kWh/t. That downstream-only comparison differs from the cyclic 112.43 kWh/t single-line reference above. Work here is integrated separately at every second, with immediate condensation. The [earlier equilibrium pump test](../compression/README.md) mixes within pressure groups.

## What determines the sign?

[10,368 simulations](plan.py) cover A, B and two synthetic 7258 sensitivities in nine air conditions. Hold each line against a common hot displacement limit of 0.5, 1.5 or 3 L/s per dry kg. Apply early fractions 0, 20, 40, 60, 80 and 90%. Use a 5% pressure margin or a 20% sensitivity. At 5% margin additionally halve or double the withdrawal time without changing heating and cooling time. Each run must close inventory within 0.0003 mol/kg in 24 cycles. Exclude a contact shorter than 15 min, a failed model screen, dry gas below 99.5%, or less than 74.5% booked CO₂ after closure allowance. [Exclusions](exclusions.csv) include unresolved contact, short contact and dry purity. The synthetic medium has a second water restriction in the separate calendar model. It has no direct water association here.

Holding all central apparatus settings fixed, each row compares the 60% switch to a single line across the nine conditions of 15/25/35 °C and 20/50/80% RH. Each matched case has its own cyclic steady state.

| Assumed common hot rate, s⁻¹ | Relaxation half-time | Eligible pairs | Positive improvements | Median gain per matched tonne | Worst gain |
|---|---:|---:|---:|---:|---:|
| 0.030 | 23 s | 9 | 9 | $3.19 | $1.92 |
| 0.010 | 69 s | 9 | 9 | $3.07 | $1.78 |
| 0.003 | 231 s | 9 | 6 | $1.73 | −$2.62 |
| 0.001 | 693 s | 6 | 2 | −$1.78 | −$7.88 |

At 0.001 s⁻¹ the switch also loses **three** formerly eligible conditions. The half-times are ln(2)/k for a fixed forcing. They differ from the observed cartridge release half-time under changing pressure. At 0.003 s⁻¹ a 20% switch still improves all nine, with a median $1.36/t. At 0.010 s⁻¹ staying at high pressure for 90% of the time loses up to 11.36% productivity. The [full response surface](paired.csv) motivated a [single adaptive rule](HOLDOUT.md). It is a prospective field hypothesis.

[Elfving et al., Chemical Engineering Journal 404, Fig. 6 and discussion](https://cris.vtt.fi/ws/portalfiles/portal/54208709/1_s2.0_S1385894720324657_main.pdf#page=8) report a closed hot-vacuum experiment with direct heating to 100 °C reaching 0.39 mmol/g in about five minutes. Their setup, material history and endpoint differ. Its time scale motivates a fast transient measurement and supplies no fitted rate for this hypothetical cycle.

## Finite release model

Let q denote the two sorbed amounts, n total inventory including the gas void, g = void volume/(RT), and λ the hot volume swept over the next time interval divided by RT. Amounts are mol per dry kg, pressure in kPa, heat in kJ per dry kg. Let q*(p) be the [equilibrium law](../amine/MODEL.md) **without** the gas void. Apply the *same* relaxation coefficient k to the whole site population. For a backward step of duration Δt, write α = kΔt/(1+kΔt). Then

    q′ = (1−α)q + α q*(p′)
    n  = q′ + (g+λ)p′
    n′ = n − λp′.

Consequently the nonlinear step is one equilibrium flash with right side [n − (1−α)q]/α and effective gas coefficient (g+λ)/α. Handle the inert carrier separately at instantaneous Henry equilibrium with coefficient b, so p′ᵢ = nᵢ/(g+b+λ). Update bound energy by the same convex combination of old and equilibrium site energy. Uniform relaxation keeps the site populations nonnegative and preserves their shared capacity. It is a modeling restriction. Distinct water and carbon diffusion, hysteresis or a distribution of kinetic rates could change the result.

For J the symmetric derivative of the flash amount with respect to log pressure on the two adsorbing components, J is positive definite because the void adds strictly positive diagonal terms. At positive pressure

    dP′/dλ = −p′ᵀ J⁻¹ p′/α − p′ᵢ/(g+b+λ) < 0.

Thus a pressure floor gives a unique maximal valve draw in each interval. Use full displacement while above the floor, close if the zero-draw endpoint falls below it, and solve the equality otherwise. Charge wet compression only at the active line. The [implementation](unload.hpp) checks pressure, water saturation and carbon, water and inert closure. A warm saturated state or a nonlinear failure remains unresolved. At fixed temperature the sensible enthalpy of departing moles cancels the corresponding inventory term, leaving the decrease in binding energy plus void volume times the pressure decrease as heat input. Disallow credit for negative heat. The sorbent is reinitialized from the total residual after cooling. No guarantee of equilibrium during heat-up, heat flux capacity, local temperature uniformity or successful gas drying is available.

## Where the instrument must be fast

The [0.25 s recalculation](refinement.csv) changes the split yield by 0.008% and the total inlet volume by less than 0.01%. **Peak estimates do not converge that fast.** Maximum suction on the split changes from 4.48 to 6.20 L/min per 10 g. For a newly opened, full-speed valve, the initial volumetric upper demand before condensation is

    volume rate at cooler = hot rate × (bed pressure/line pressure) × (303.15/383.15).

At 3 kPa and 30 °C the water saturation pressure exceeds the line pressure, so the entire flow stays gaseous. From the 93.3 kPa starting state at 3 L/s per kg, the direct 3 kPa path initially requests about **44 L/min per 10 g**. At the split's 18.9 to 3 kPa switching point it requests about **9.0 L/min**. These are ideal unbuffered full-speed edge demands. Never size from the one-second average or use it as a safety rating. The split's quarter-second heat peak is about 16 W per 10 g. An 8 K driving difference would require about 2 W/K per 10 g before heat losses. Actual pressure control, line volume and sensor bandwidth need tests.

## Rebuild

Use C++17 from this directory with an absolute temporary path R and the [target parameters](../target/CALENDAR.md) in "$R/card".

```sh
c++ -std=c++17 -O3 reactor.cpp -o "$R/reactor"
python3 -B plan.py "$R/card" > "$R/heat.in"
"$R/reactor" < "$R/heat.in" > "$R/dynamics.csv"
python3 -B score_relay.py "$R/dynamics.csv"
awk 'NR==1 || NR==2 || NR==5' "$R/heat.in" | "$R/reactor" . > "$R/examples.csv"
awk 'NR==1 || NR==2 || NR==5 {if(NR>1) $9=0.25; print}' "$R/heat.in" | "$R/reactor" > refinement.csv
```

The [calendar extension](RESULTS.md) uses a different endpoint, 76.5% measured on charging, and counts discarded discharges. Keep its results separate.
