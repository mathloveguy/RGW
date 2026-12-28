# Countercurrent lime coating model

[Decision and sources](README.md) · [Code](lime.py)

All rates use gross CO₂ from air. Let `R = 0.745`, `a = 1 − R`, `r = ln(1/a)`. The required air volume V per tonne is `(1000/44.0095) × 8314.462618 × 293.15 / (101325 × 0.0004 × R)` m³. Assume dilute gas, no bypass, 20 °C, 1 atm and no humidity correction to this volume.

## Area and time

Assume parallel moving surfaces on both sides of a channel. Each holds a layer of thickness d, with a clear gap h, negligible backing thickness and mean air velocity u. Coordinate z measures carbonated depth from zero at the solids inlet to d at the solids outlet. A sharp front leaves a constant molar conversion X behind it. The countercurrent carbon balance therefore gives bulk gas concentration `C(z) = C_in (a + R z/d)`. Flux in mol/m²/s is `C(z)/(1/k + z/De)` for C in mol/m³, with zero CO₂ at the reaction front.

Use [Criado & Abanades (2022), Eqs. 2–4 and Figs. 3–4](https://pmc.ncbi.nlm.nih.gov/articles/PMC9562275/pdf/#page=4) for the pore model. Their room tests were near 500 ppm, 52% relative humidity and 19 °C. Use (porosity e, tortuosity τ, X) of (0.71, 1.29, 0.60) for ordinary powder and (0.80, 1.15, 0.90) for high area powder, rounding the latter conversion to its favorable end.

    D  = 1.6 × 10⁻⁵ m²/s
    De = D [e − X(1 − e)(29.9/27.1 − 1)] / τ
    q  = 29.9 × 44.0095 × (1 − e) × X       kg CO₂/m³ coating
    k  = 7.54 D / (2h)

Use the [fully developed parallel plate approximation, Table 8.1](https://ocw.nthu.edu.tw/ocw/upload/77/896/HTchap8.pdf#page=16) with a heat to mass transfer analogy. Its constant wall condition is an approximation to a changing wall concentration. Integrate `dC/flux` in order of increasing z to find exposed wall area divided by volume flow S, counting both walls.

    S = r/k + d (1 − a r/R)/De = A h + B d        s/m
    A = 2 r/(7.54 D)        B = (1 − a r/R)/De
    length = S u h/2
    pressure loss = 12 μ u length/h²,    μ = 1.81 × 10⁻⁵ Pa s
    residence time = q d S V/1000        seconds

The time follows from dividing stored capacity by gross capture rate. The 72 h and 168 h sensitivities impose minimum residence times on the design. No kinetic curve is fitted to the independent powder tests. Entrance effects, headers, filters, dynamic deformation, swelling, fouling, aging and additional resistance at low humidity are omitted.

## Minimization

Let N be annual operating seconds. Denote support, face and renewal prices by W, F and J. The assumed fan efficiency is 70%, electricity price E in $/MWh, capital recovery f = 0.075. Set `x = d/h`, `M = A/x + B`, `Y = d² M = d S`. The cost per tonne for just these items and initial charge is

    sqrt(M) [α sqrt(Y) + γ / sqrt(Y)] + β u² (A + B x) + δ (1 + 2 x)/u + i Y
    α = f W V/N                 γ = 1000 J/q
    β = 6 μ V E/(0.70 × 3.6 × 10⁹)
    δ = f F V/N                 i = f V q × 141.80 × 74.092/(N × 1000 × 44.0095 × X)

The factor `1 + 2 x` charges for the area blocked by both layers. The last term treats the initial hydrated lime charge as capital without salvage. Rows with zero initial fill cost waive this charge. Replacing lost solids is separate.

For fixed x, `u³ = δ (1 + 2 x) / [2 β (A + B x)]`. For `z = sqrt(Y)` the derivative `sqrt(M) (α − γ/z²) + 2 i z` increases strictly. Use its zero or the imposed time floor, whichever makes Y larger. When the first fill is free and no floor binds, the optimum residence time is exactly **N J/(f W)**, independent of the material. Paying for the first charge favors faster renewal.

The objective is convex in the logs of x, u and Y. In particular, log M is a log-sum-exp, so each positive term is log-convex. The time constraint is linear in log Y. The code bisects the remaining derivative in x, holding the minimizing u and Y fixed when differentiating. Internal identities check the free-fill time and the inventory cost against dry solids throughput. Separate calculations for fuel and compression are outside this optimization.
