# Independent review: current–voltage rating lower bound

**Passed.** The frozen v6 certificate proves an unconditional necessary total common RATE_A increase of approximately **40.718264433008486 MVA**. A conservative short statement is **at least 40.71826443 MVA**. The full rational value is recorded in `audit_results.json`. This improves the previously reviewed 33.35256149730284 MVA bound for the same physical contract; it does not establish the minimum or a feasible design.

The source is the pinned standard PGLib118 benchmark. The sole fixed non-rating change is generator row 34 at bus 76: Qmax 23→33 MVAr, with original Pmin=Pmax=0 and Qmin=−8 preserved. Original impedances, taps, phase shifts, voltage bounds, angle bounds, demands, and other generator bounds are unchanged. Rating increments are common across contingencies, nonnegative, and measured in MVA. Corrective controls are otherwise free at each scenario. The certificate is necessary for the original full bus-78 output/common-demand rectangle because it uses contained points.

All nonzero weighted contribution in this final certificate comes from **outage row 7 at zero added injection and common original P/Q demand fraction +0.001**. The entries for outages 50 and 184 contain zero rows and contribute zero. The result should not be described as three separate positive lower bounds.

## Why the new row is valid

Fix one physical branch terminal. Let `R` be its original apparent-power rating, `Δ ≥ 0` the common increase, `B` the source power base, `W = |V|²`, and `J = |I|²` in per-unit quantities. The original terminal convention gives

\[
B^2WJ=|S|^2\le(R+\Delta)^2.
\]

For the conditional case where total rating increase `T` is at most a positive split value `U`, nonnegativity gives `0 ≤ Δ ≤ U`. If the source voltage bounds give `0 < l ≤ W ≤ u`, then

\[
J\le K:=\frac{(R+U)^2}{B^2l}.
\]

Consequently `(u−W)(K−J) ≥ 0`. Combining this with `Δ² ≤ UΔ` yields the necessary linear row

\[
uJ+KW\le uK+\frac{R^2}{B^2}
                 +\frac{2R+U}{B^2}\Delta.
\]

Here `J` is itself an exact linear expression in the network's voltage-product coordinates. The row therefore retains voltage/current correlation without introducing an unproved equality or replacing the original MVA rating by a different current-rating convention. The current at the external transformer terminal includes its tap and charging contributions; the associated voltage bound is that same bus terminal's bound.

An equivalent nonnegative-gap identity is

\[
\begin{aligned}
\text{RHS}-(uJ+KW)
={}&\frac{(R+\Delta)^2}{B^2}-WJ\\
&+\frac{\Delta(U-\Delta)}{B^2}
+(u-W)(K-J).
\end{aligned}
\]

Every term is nonnegative for the stated physical case. No relaxation-exactness, numerical optimization status, or assumption about small approximation errors enters this argument.

## Weighted objective and global case split

Each positive selected row weight contributes a known nonnegative coefficient to its original source branch's shared `Δ`. The checker sums these coefficients across both ends and all scenarios and requires every aggregate coefficient `ρ_e ≤ 1`. Thus `Σ ρ_e Δ_e ≤ T`. Independently minimizing the weighted voltage-product expression over its source-valid coordinate box gives `L ≤ Σ ρ_e Δ_e`, hence `T ≥ L` whenever `T ≤ U`.

If instead `T > U`, it already exceeds `min(L,U)`. The unconditional result is therefore **`T ≥ min(L,U)`**. The frozen certificate chooses `U = 61 MVA` and obtains `L ≈ 40.718264433008486`, so the displayed bound is `L`. This split does not impose a physical global cap of 61 MVA or require a feasible upper-bound design as an input.

I also exercised the other code path using exactly the same weights and a split value of 1 MVA. The conditional expression remains above 40 MVA, but the checker correctly reports only the unconditional bound 1 MVA and marks that no design with total at most that split can exist. It does not accidentally publish the conditional number as an unconditional bound.

## Independent reconstruction

The independent audit reuses the previously reviewed separate literal-source and Gaussian-rational polarization helper. The new current coefficients are recovered from four exact complex-voltage probes of the π circuit, without copying the author's real/imaginary admittance coefficient formulas. All arithmetic determining the bound uses `Fraction`, including transformer tap, charging, terminal orientation, voltage endpoints, power-base conversion, and every selected weight.

The audit independently reconstructs all **567 selected rows**: 187 nodal rows, 351 principal PSD rows, nine thermal projections, four current rows, and **16 new current–voltage rows**. It checks 1,416 nodal/control boundaries, 1,914 source coordinate bounds, the 351 exact principal rank-one identities, every weighted RHS, every source-box minimum, and the shared objective coefficients. All 24 nonzero aggregate branch coefficients match; their maximum is exactly one.

For the selected current terminals, 180 exact circuit/product identities, 162 physically admissible local checks, and 180 algebraic boundary checks supplement the universal argument above. The complete author replay is identical to the frozen proof. These local checks are not asserted to be full-network feasible operating points.

Fourteen focused interface/case-split checks pass. They cover invalid budgets, a changed capability or parameter point, an outaged branch, an unknown terminal, a boolean branch index, an untrusted supplied product coefficient, aggregate cross-scenario weight exceeding one, absence of a positive bound, persistent input mutation, source pinning, immutable candidate parsing during an A→B→A change, and the explicit clipped-budget case. The candidate is parsed from its captured bytes; transient changes during parsing/row construction trigger no later live candidate read. No optimizer runs and author files remain unchanged.

## Pins and scope

- Frozen author review manifest: `9610c28b78d27a57602a69d0a7f14804aeffb661186c84af613e60b5fb8523f5`.
- New checker: `e4da8f529378a1a04c4cb1bce2b70da34bd8d27fd2176ab0f26687b8a8b2b58d`.
- Candidate 39: `64672990a8b03a57974f24fafaa4017a0e4539cad0f259b21fec7f8a3fe73392`.
- Frozen proof: `9b567580c9df43cc2df5e27345a67159e81ea8d0367c84f9ced79f4a936706cc`.
- Independent implementation and exact evidence: `audit.py`, `audit_results.json`, and `replay.json`.

The proposal searched a declared finite family for 40 rounds; the accepted result depends on the exact certificate, not that search's apparent success or optimality. It remains a necessary bound for an ideal historical benchmark, not a claim of physical equipment feasibility, least-cost planning, a current grid, operational N−1 security, or climate impact.
