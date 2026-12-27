# The gas must spread out again after each connection

[Geometry](FACES.md) · [Calculation](distributor.py) · [Pressure bounds](distributor.csv) · [Leakage sensitivity](leakage.csv)

**The expanded design fails a hydraulic test even after buying the extra gas space.** With the [specified isolation rule](LATTICE.md) the modeled distributor alone needs at least 44.9 kPa in a pressure budget of 315 Pa. With a tenfold smaller effective gas diffusivity and the whole 1,000 Pa fan allowance made available internally, the pressure bound is still 2,416 Pa. These are contradictions with the low-head design. The incompressible calculation is unsuitable for actually pricing operation at the predicted high pressures.

This test assumes 11 junctions, all covering the same face area of the selected straight channel array, paired flat gas spaces and identical round connecting tubes **within** each junction. The design variables may differ between junctions. Assume uniform face flux in circular collection patches, plane Poiseuille flow, no slip, and nominal volume rates between 65% and 100% of the cold inlet per vessel. A different distributor, flow range, pressure law or isolation requirement needs its own analysis. No test here certifies hydraulic performance in the slip regime.

## Account for the way gas reaches each tube

Let Q range from q to Q₀ through a face of area A, with average speed u = Q/A. For a circular patch of radius R feeding a central tube of radius a and velocity v, R²/a² = v/u. Send the gas directly above the tube through it without lateral resistance. Between a and R the radial flow through a gap g is πu(R²−r²). The magnitude of the radial pressure gradient is 6μu(R²−r²)/(rg³).

For one face integrate the gradient times the fraction 1−r²/R² of the supply that crosses each radius. This gives dissipated power divided by volume rate. Count collection and redistribution on the two faces. Their sum is

    12 μ v a² F(v/u)/g³
    F(s) = log(s)/2 − 3/4 + 1/s − 1/(4s²).

Let each junction separately require tube length l times v at least b = Pe × D. Tube friction is at least 8 μ b/a². Minimizing the sum over any a by the arithmetic-geometric mean inequality gives at least 2 μ √(96 b v F(v/u)/g³). Omit fittings, contraction, feed-hole losses, terminal gas spaces and manufacturing tolerances. A pair of unequal gaps at a given sum cannot improve the result by convexity of the inverse cube.

## Allocate both volume and pressure favorably

Give the active bores the entire head at the lowest flow q to get an upper limit on length. At that length their combined footprint per vessel is smallest, A₀ = material envelope volume × (1+f) / length. Use the entire head again for the distributors. If V is the residual gas volume, each junction has v ≥ √(qb/V), even if it alone gets the whole volume for tubes. Also u ≤ Q₀/A₀. Since F is increasing above 1, evaluate it at this common lower ratio or 1, whichever is larger.

For the remaining factor allocate Vᵢ to the ith junction. Then Vᵢ ≥ 2 A₀ g + qb/v². For tube volume fraction δ the pressure bound scales as

    Vᵢ^(−7/4) δ^(−1/4) (1−δ)^(−3/2).

Its minimum in δ is at 1/7. Convexity in Vᵢ then gives the smallest sum at Vᵢ = V/11. The calculation evaluates the lower bound there. It even tests granting every litre of mobile gas to this task while retaining the original bore volume and other services for free. In that double allowance, 1,000 Pa and one tenth of the bulk gas diffusivity **do not** give a contradiction. Enlarging V changes both the power term and F.

## Relax the isolation rule itself

The choice Pe = 11.61 came from assigning the links a summed reverse coefficient of 0.0001. It is deliberately stringent. [A second calculation](leakage.py) lets the 12 mixed regions exchange CO₂. For a steady uniform link with upstream and downstream fractions y₁ and y₂, the transported fraction is

    ξ = y₁ + (y₁−y₂)/(exp(Pe)−1).

This follows by integrating the one-dimensional advection-diffusion equation at constant net flux. Use J = Bξ / [1−(1+Z)ξ] in the [gas balance](BACKFLOW.md). The gas solver takes a negative argument to select this separate interface model. Prescribe the same positive Pe magnitude in every link throughout the cold hold, allowing perfect flow control. Keep the feed dose and rinse. For an optimistic upper estimate on product, grant the entire cold uptake minus the rinse with no downstream loss.

At Pe = 1 this upper estimate is **92.90%** net recovery. A 960-step numerical bracket crosses 95% between 1.8834 and 1.8842. At 1.8841 the radial model still needs about **9.89 kPa** under the original gas and volume assumptions. At the same isolation with a tenfold smaller D and all 1,000 Pa available it needs only about 462 Pa on this lower-bound test. Passing the latter test does not establish a solution. This is a sensitivity for a uniform link policy, with no proof that the crossing is unique. The next useful candidate changes the topology of the distribution network or demonstrates lower dispersion and pressure loss together.

## Can moving gas space from the pores into larger bores rescue this layout?

[The envelope calculation](envelope.py) permits **all splits** of a fixed gas volume between pore space p, bore space f and distributor space. Keep the effective kinetic diameter, inlet per vessel, total active mass, gas properties and 11-link layout fixed. Give the bore the favorable [equal-area annulus response time](LATTICE.md). For the unit-diameter bore write this lower response factor as H(f). Then the maximum diameter allowed at fixed uptake time is

    d ≤ d_equivalent √(p × solid multiplier / (30 H(f))).

H decreases with f. Indeed, for inner radius a the radial solution at r is (a²−r²)/4 + R² log(r/a)/2. Expanding the outer radius R increases this solution throughout the old ring and adds values at least as large as the old mean. Increasing f instead shrinks R. Larger p and larger f can thus both increase the allowed diameter. The maximum bore length at the lowest admitted flow q is at most d √(P × bore volume / (32 μ q)).

Divide each axis into 80 equal intervals from zero to the volume allowance. Cover the triangle of legal splits by rectangles, including those crossing its diagonal. Per rectangle use the **upper** endpoints for diameter and length, the **lower** f endpoint for face area at that length and both lower endpoints to maximize remaining gas space. All move the pressure estimate downward. Take the minimum across boxes. This gives an analytical relaxation evaluated in floating point. No interval arithmetic or global optimum for an actual apparatus is implied. Increasing the assumed effective solid diffusion coefficient further relaxes every box. The table reports the last excluded multiplier from bisection.

| Expanded bed, same 0.06867 L/kg after ports | Gas D | Pressure bound | Solid coefficient multiplier still excluded |
|---|---:|---:|---:|
| Pe 11.608 | Bulk proxy | 38,021 Pa | 245 |
| Pe 1.8841 | Bulk proxy | 8,389 Pa | 39.8 |
| Pe 1.8841 | One tenth | 1,137 Pa | 3.98 |

The assigned head is 314.6 Pa. Even optimizing the split at the same uptake time fails these tests within the radial model. [The table](envelope.csv) also gives a deliberately inconsistent relaxation making every litre, including ports, available to the passages and granting all 1,000 Pa. At the relaxed isolation value the pressure bound then falls below the fan allowance. The model supplies no sufficiency result. The large numbers for the smaller high-capacity envelope only reject low-head operation within this geometry. They have no interpretation as pressures to try.

A [separate redesign](COMPACT.md) changes the number of contacts and includes the radial pressure cost during search.
