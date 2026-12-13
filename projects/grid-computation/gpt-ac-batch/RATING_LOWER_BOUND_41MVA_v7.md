# A complete voltage-case split raises the necessary rating bound

The complete three-case aggregate proves a necessary common rating increase of **41.19294172755583… MVA** for the declared fixed Q76max=33 MVAr experiment. The exact fraction is in `GLOBAL_PROOF.json`. This is a necessary bound, not a feasible construction, an optimizer optimum, an equipment rating recommendation or a cost.

| Outage-7 bus-17 voltage magnitude case (pu) | Conditional rating lower bound, approximate MVA |
|---|---:|
| [47/50,1] | 41.386141247737164 |
| [1,103/100] | 41.19294172755583 |
| [103/100,53/50] | 44.080580545503594 |
| Complete-cover global bound: minimum of the three | **41.19294172755583** |

The largest individual number is not a global bound. The minimum improves the frozen v6 seed's40.718264433008486 MVA by about0.4746773 MVA. The single predeclared search per case stopped after30 cutting rounds each,156.94 seconds total. Every attempt, exact rejection if any, candidate, proof and untrusted LP primal is retained. No further search is planned for this refinement.

## Unchanged physical contract

The source is the pinned standard PGLib118 benchmark, with only existing generator row34/bus76 Qmax raised from23 to33 MVAr and common nonnegative RATE_A increments Δe. All other original P/Q, voltage, angle, impedance, tap, charging and shunt data remain. Controls in each scenario are arbitrary within these limits. The three source contingency records are7,50,184 at active injection0 MW at bus78 and common original P/Q demand fraction+0.001. Serving the full original parameter rectangle necessarily serves these points.

Only outage7's bus17 voltage is partitioned, using its complete original magnitude range[0.94,1.06]. This is a proof case split, not a changed physical limit. Outages50/184 have no added voltage restriction. This search's nonzero weighted rows belong to outage7.

## Conditional rows

The old source bus table and every old row-kind meaning remain unchanged. Only W17=|V17|² has a narrower diagonal box within a case; old cross-product boxes stay conservatively wide. Two new semantic row kinds, `case_current_upper` and `case_current_voltage_upper`, apply only at an outage7 branch terminal located at bus17.

Let a≤|V17|≤b in one case, l=a²,u=b², J=|I17|², and B the base MVA. Under the split T=ΣΔe≤U=61, each increment lies in[0,U]. The source terminal identity gives W17 J=|S17/B|² and

\[
J\le K=\frac{(R+U)^2}{B^2l},\qquad
W_{17}J\le\frac{R^2+(2R+U)\Delta_e}{B^2}.
\]

Because(u−W17)(K−J)≥0,

\[
uJ+KW_{17}-uK
\le\frac{R^2+(2R+U)\Delta_e}{B^2}.
\]

J is an exact linear expression in voltage products obtained from the source pi circuit, retaining tap and charging effects. The other new row uses J≤[R²+(2R+U)Δe]/(B²l). Positive weighted source inequalities, exact voltage-box minimization and shared-increment coefficients at most one yield a conditional T≥L whenever T≤61. Hence T≥min(L,61) within that voltage case.

## Why the aggregate is global

Every feasible design has an outage7 state whose bus17 magnitude belongs to at least one of the three closed intervals. Their endpoints meet exactly and their union equals the source range. The applicable case gives T≥min(Lcase,61); taking the minimum across all three cases is therefore a valid global necessary bound. Voltage may differ freely in the other contingencies.

`verify_case.py` labels every standalone result **CONDITIONAL**. `aggregate.py` freshly verifies all three candidates, checks nested consumed hashes against captured candidate bytes before using arithmetic, enforces identical source/point/Q-capability/budget contracts, proves exact gap-free coverage, then takes the minimum. One successful case cannot produce a global result.

## Checks and reproduction

Independent Gaussian-rational circuit polarization checks36 conditional rows and486 product/secant gap identities. Exact comparisons confirm1,701 selected predecessor-row meanings are unchanged and1,902 voltage-box entries differ only at the declared diagonal. Six invalid conditional domains/terminals reject. Ten aggregate corruptions reject, including missing, duplicated or reordered cases, changed contracts, excessive shared weights and a different valid nested snapshot. Normal Python and `python -O` agree.

Run `python -m rgw_execution.grid_theory.voltage_case_split.aggregate` to rebuild the complete-cover proof from frozen selected candidates. The two audit modules reproduce the focused checks. The search module is untrusted and should not be rerun into the already populated results folders. All prior root checkers and certificates remain unchanged. This packet is frozen for independent review; it makes no novelty, dynamic-security or emissions claim.
