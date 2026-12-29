# What if the fibre really displaces several waters at high RH?

[Material assumptions](METHOD.md) · [Coupled model](wetpath.py) · [Support checks](coupling.csv) · [Replayed duties](displacement.csv) · [Geometry](resize.csv)

The primary completion keeps wet water at the zero-CO₂ GAB value. There is evidence both for and against that approximation. [Guzzo et al., §4.4 and Figs. 13–14](https://pure.mpg.de/rest/items/item_3654004_3/component/file_3654631/content#page=15) describe large water losses on introducing CO₂ to a humidified fibre, while adding humidity to an already carbonated fibre gave a different response. At 25 °C and 15% RH the water comparison near 150 ppm also suggested little change. These observations put both the assumed dry displacement and the reversible wet response in question. A measured path-dependent effect cannot be taken as a unique equilibrium.

## A second joint potential

Use the [supporting-data transcription](../../../sky/moisture/fiban.csv) for an alternative conditional construction. Approximate partial pressure in Pa by 0.1 times the reported ppm for 100 kPa carrier. Let g(q) be water displaced in mol/kg at wet loading q. Interpolate linearly in q from (0,0) through the following pairs and hold g constant above the last knot.

* At 25 °C take (qw(14.8 Pa), 3.10).
* At 45 °C take (qw(8.5 Pa), 0.38) and (qw(19.9 Pa), 3.26). The second cumulative value sums the first two reported losses. The table and discussion differ on the exact step with the largest change. Use this as a scenario on the measured scale. Later points need not follow a constant plateau.

Keep the [dry branch, carbon functions and log coordinates](METHOD.md). Write B(v) here for the GAB potential at a = 0.15 exp(v). Let B̃(v) be the tangent to B at H for v ≤ H and B itself above H. Define a convex extension of the wet surface, with z the log of a trial CO₂ pressure in Pa,

    W(u,v) = B̃(v) + sup over z ≤ ln(5000) of
             [ Fw(exp z) + qw(exp z)(u − z) − g(qw(exp z))(v − H) ].
    Ψ(u,v) = max{ B(v), B(0) + wᵈ v + Fd(exp u), W(u,v) }.

Each wet tangent is affine in (u,v) before adding B̃. Convexity is preserved by both maxima. At v = H the wet branch recovers the original Fw and its water slope becomes B′(H) − g(qw). At zero CO₂, g(0) = 0 and B dominates. At v = 0 the wet surface cannot displace the dry branch because Fw ≤ Fd and

    max g ≤ B′(H) − [B(H) − B(0)]/H.

The right side is 7.509 at 25 °C and 3.391 at 45 °C. The latter has only 0.131 mol/kg margin. This sufficient test may reject functions that another proof could admit.

For 4,700–5,000 Pa and RH between 80% and 89.5%, the maximizing wet tangent remains on the plateau. To verify, compare the unpenalized Fw at 4,700 Pa with its tangent from the last knot. The gaps are 0.657 and 0.667 mol/kg. Earlier tangents fall farther below Fw and the gap increases with pressure. Even granting full relief of the g term earns at most 0.348 and 0.366 mol/kg. The dry surface stays below because B′(H) − max g > wᵈ and the wet surface wins at H. Thus the original pressure model can be used on the established wet gas with the water inventory reduced exactly by the plateau. Interpolate the potentials linearly at intermediate temperatures. This construction preserves the pressure-cut integral A at fixed temperature because the wet potential value at 80% RH and the dry tangent plane are unchanged.

## Operational consequences

Keep the same weather, α, inlet flow rules, commercial reference, costs, geometry and 2023 treatment choices. Apply the plateau reduction only to wet water inventory. This assumes the equilibrium is accessible on the release path and the working gas traverses the endpoint pressure band quickly. A prolonged low-pressure wet transient could invalidate it. A separate 2023 minimax geometry search checks whether less inward water flux permits more area.

| 2025, original geometry and treatment | Original heat-inclusive subtotal | Alternative water (m³/t) | Alternative heat (MWh/t) | Alternative heat-inclusive subtotal |
|---|---:|---:|---:|---:|
| Riyadh | $396.14 | 9.92 | 8.42 | $278.28 |
| Phoenix | $430.14 | 10.58 | 8.91 | $318.59 |
| Delhi | $466.23 | 6.57 | 8.91 | $302.75 |
| Calama | $468.04 | 10.42 | 11.33 | $350.27 |
| Daejeon | $581.33 | 6.57 | 10.57 | $390.00 |

Two separate changes illustrate the effect on design. The [alternate layout flags](displacement.csv) compare the existing 2023 temperature choice with the unheated inlet, holding geometry fixed and using the revised water model. The 2023 decision flips for Riyadh, Phoenix and Newman. In Riyadh, 45 °C beats ambient in both years ($268.05 versus $277.63 in 2023, $266.70 versus $278.28 in 2025). Across the 34 transferred choices the lowest subtotal is then **$266.70/t**, requiring 6.62 m³/t water and 8.25 MWh/t heat.

Alternatively, keep the ambient inlet and [resize](resize.csv) against the revised water flux. The minimax selection changes from a 1 mm gap and 9.5 mm depth to a 0.75 mm gap and 9 mm depth. It retains thirteen model passes in 2025. Riyadh's unheated-inlet component subtotal goes from $55.65 to $50.55 with only the revised water response, then $48.74 with resized channels. Its heat-inclusive sensitivity becomes $275.31/t. Do not combine this saving with the prior temperature comparison without replaying the combined system.

The spread in these results is a design decision that a small experiment could resolve. At 45 °C, 80% RH and 5 kPa CO₂ the two proposed water loadings are 7.05 and 3.79 mol/kg. Their difference corresponds to **587 mg of water per 10 g**. Measure both orders of approach and compare the actual gas-release path. Persistent hysteresis would require a state-dependent model. The two equilibrium constructions then cease to be sufficient.
