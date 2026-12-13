# Independent review: current-strengthened common rating bound

**Passed, with no correctness blocker found.** The frozen v4 candidate proves a necessary total common RATE_A increase of **38.96140608357708… MVA** under the declared fixed bus-76 Qmax increase from 23 to 33 MVAr. The exact fraction is in `WEIGHTED_AUDIT.json`; the decimal is only a display value. This is a lower bound on an ideal mathematical rating modification, not a physical construction, investment cost, or an AC optimum.

Reviewed candidate: `results/shared_thermal_uprate_current_v4/candidate_39.json`, SHA256 `c3bea13f6fdae867be9d779a62bdfd32db426c023fb03147edca88de852cb4d0`. Frozen checker: `grid_security/convex_cuts/current_uprate.py`, SHA256 `b5ac5f46048e2568e663574a794ffbfa841fad2295748dbe98bb3f12d3d3f661`. No author files were changed.

## Why the added inequality is valid

Let a branch terminal current be I=aVf+bVt in per-unit coordinates. Its exact squared magnitude is linear in the voltage outer product W:

\[
|I|^2=|a|^2W_{ff}+|b|^2W_{tt}
 +2\operatorname{Re}(a\overline b\,W_{ft}).
\]

The coefficient construction uses the pi circuit, including charging and the actual transformer tap. The physical bus terminal voltage appears in S=B V conjugate(I), where B is the source base MVA. Consequently, with a positive terminal minimum vmin and a finite positive original RATE_A R,

\[
|I|^2\le\frac{(R+\Delta_e)^2}{B^2v_{\min}^2}.
\]

Under the case assumption T=ΣΔe≤U and nonnegative increments, every Δe lies in [0,U]. Thus Δe²≤UΔe and

\[
|I|^2\le\frac{R^2+(2R+U)\Delta_e}{B^2v_{\min}^2}.
\]

The denominator uses the original bus voltage minimum at the chosen terminal, including on the from side of a transformer. Substituting an internal tap-scaled voltage into this denominator would be incorrect for the modeled terminal current; the frozen implementation does not do so. Source parsing rejects nonpositive/unbounded ratings, and the new row rejects nonpositive terminal voltage minima.

Each valid source inequality contributes a nonnegative weight. Summing across scenarios gives an exact weighted inequality with one coefficient ρe for each **shared** branch increment, counting all uses of that increment across both ends and all scenarios. Every ρe is checked to lie in [0,1]. The minimum of the remaining voltage-product linear form over its source box yields L≤ΣρeΔe≤T.

This implication was derived only when T≤U. If T>U, then T already exceeds min(L,U); if T≤U, the weighted argument gives T≥L. Therefore the unconditional bound is T≥min(L,U). When L>U, no T≤U is possible, so T>U follows. Here U=61 MVA and L≈38.9614 MVA, so the unconditional and conditional displayed lower bounds coincide.

## Independent checks

The review uses a separate exact source reader and Gaussian-rational current polarization. It does not copy the author's terminal-current coefficient formulas.

- Across all three declared outages, 1,110 current rows and 4,390 nonzero coefficient equalities match independently reconstructed circuits. This includes 50 tapped and 38 reversed-orientation terminal instances.
- 2,220 exact terminal power/current identities and 4,440 secant-gap identities pass. The exact secant gap is Δe(U−Δe)/(B²vmin²), making its sign explicit.
- Twelve malformed terminal tags reject under `python -O`.
- Every selected weighted row is rebuilt from the independently parsed source. Exact voltage-box minima, weighted right sides, shared coefficients and the final rational lower bound reproduce the frozen proof.
- Eight corrupted certificates reject: negative weight, zero/negative/noncanonical budget, changed Q capability, changed parameter point, scenario reordering, and objective coefficients exceeding one. The checker's normal input guards remain active under `python -O`.
- Candidate, proof, source and implementation bytes are captured and compared again at completion. The authored checker replay matches the saved proof exactly.

The best selected candidate has 557 nonzero weighted rows, all in outage 7: 184 nodal, 21 current, 342 principal-PSD and 10 thermal support rows. The other two scenario records are empty. Thus **outage 7 alone supplies this particular lower bound**; including the full three-scenario contract does not imply each scenario contributes positively.

## Scope

The source is the pinned historical standard PGLib118 benchmark. Impedances, taps, charging, demand, topology, voltage bounds and angle bounds are unchanged except for the separately declared source outage. The only generator-limit enlargement is Q76max=33 MVAr. All original controls are free in each necessary feasibility problem. The three tested points have zero new active output and demand fraction +0.001; serving the full original rectangle necessarily serves those points.

The principal-PSD rows are valid for every physical voltage outer product; no chordal-completion or relaxation-exactness theorem is used. The numerical search selects candidate weights but supplies no trusted coefficient or correctness assumption. The method and secant/weighted inequalities are standard ingredients, and this packet makes no novelty claim.

Reproduce the code audit with `python rgw_execution/grid_theory/current_budget_review/audit.py` and the final weighted reconstruction with `python rgw_execution/grid_theory/current_budget_review/weighted.py`. Both write only this review directory. They do not run an optimizer or modify the frozen author packet.
