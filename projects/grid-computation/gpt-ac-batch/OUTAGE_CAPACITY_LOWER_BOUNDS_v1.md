# Exact outage obstructions and a firm-capacity planning lower bound

13 December 2026 KST. Original benchmark: PGLib `pglib_opf_case118_ieee__api.m`, commit `dc6be4b2f85ca0e776952ec22cbd4c22396ea5a3`, SHA256 `8a2c3bc2f086181a67d786b93397477189563d3c5615fc47c7df063f5a64a7ef`. These are historical benchmark calculations, not a design for an operating grid. Separate AI review passed for the 93.81 MW cut and 482.29 MW relaxation result. Reports: `grid_validation/capacity_cut_review/REVIEW.md` and its `planning/REVIEW.md`; evidence manifest SHA256 `72eae7dff5d085dc83f6a30571a940f66ca7eb3c6374717db86d8a5594e117d6`. Later loss-aware bounds are a separate extension.

## Findings

The earlier fixed-control **0–43 MW** renewable-output certificate applies to the intact network. It cannot be interpreted as a security certificate covering line outages. In fact, after removing source branch row 50 (zero based), connecting buses 38 and 37, **no AC solution can serve all original demand within the original remaining ratings and generation capacities**. This remains true with arbitrary corrective redispatch and with the added bus78 source anywhere in its 0–43 MW interval.

The obstruction has a short exact proof. The region

\[
S=\{33,34,35,36,37,39,40,41,42,43\}
\]

has original active demand **652.81 MW** and total original online generator Pmax **0 MW**. Its remaining boundary consists of five distinct branches:

| Source row, zero based | End buses | Original RATE_A, MVA |
|---:|---|---:|
| 43 | 15–33 | 150 |
| 44 | 19–34 | 114 |
| 58 | 43–44 | 117 |
| 65 | 42–49 | 89 |
| 66 | 42–49 | 89 |
| **Total** | | **559** |

The two 42–49 rows are separate parallel branches. Even granting the optimistic conversion of every MVA of boundary rating into a MW of active import, the region is short by **652.81−559=93.81 MW**, before real losses. Bus78 is outside this region. No amount of additional generation outside the region can repair this particular cut while its demand, boundary ratings and topology stay fixed. Local resources, line changes, load reduction or different emergency ratings define different problems.

We then asked a deliberately optimistic planning question: how much additional **firm active capacity**, freely curtailable and installable at any source bus, is necessary to survive the base case and every single originally online line outage? Voltage, reactive power, losses, angle limits, minimum generation, ramps, dynamics and energy duration are omitted from the planning relaxation.

The exact optimum of that lossless active-flow relaxation is

\[
\boxed{482.29\ \text{MW}}.
\]

This is a **lower bound on additions that could make every declared AC contingency feasible**, under fixed demand, topology choices and original remaining ratings. It is not an AC-feasible design or a construction-cost estimate. In particular, the source includes radial loads: some outages create islands. The scenario set intentionally includes them, and their requirements must not be concealed in an aggregate number.

## Why the cut inequality is valid for AC power

Let `d_i` be original active demand, `gbar_i` the sum of original online generator Pmax, and `x_i≥0` added firm capacity. In a given line-outage scenario, let `R_e` denote each remaining branch's original apparent rating.

For every bus subset S, sum its active-power balances. Internal branch real losses and bus-conductance consumption are nonnegative in the supported source. A transformer or phase shifter does not invalidate this: for series admittance `g+jb` and complex tap `t`, the branch's two terminal real powers sum to `g |V_f/t−V_t|²`, up to the common positive baseMVA factor. Nonnegative resistance gives `g≥0`; charging terms are purely reactive. A bus conductance contributes nonnegative `Gs |V|²`.

Every boundary branch imports at most `|S_terminal|≤R_e` MW at the terminal inside S. Therefore every feasible AC state necessarily satisfies

\[
\sum_{i\in S}x_i\ge
\sum_{i\in S}(d_i-\bar g_i)-\sum_{e\in\delta(S)}R_e.
\tag{1}
\]

The verifier checks the nonnegative resistance/shunt assumptions and finite positive ratings. It does not assume that the numerical power-flow algorithm found every root. A strictly positive unfilled deficit in (1) excludes **all** roots meeting the declared physical limits. Original Pmin is irrelevant to this necessary condition: allowing more dispatch freedom only weakens the obstruction.

MATPOWER's official documentation defines the source columns and the apparent-power interpretation used here. Its OPF branch-flow function imposes the apparent constraint at both ends. See [case format](https://matpower.org/documentation/ref-manual/legacy/functions/caseformat.html), [branch-flow function](https://matpower.org/docs/ref/matpower7.1/lib/opf_branch_flow_fcn.html), and [series losses](https://matpower.org/docs/ref/matpower5.0/get_losses.html). This report does not claim that emergency operational limits must equal RATE_A.

## Exact lower bound across all scenarios

Seven **disjoint** regions have the following necessary additions, each under its own declared outage. A shared installed vector x must work for all scenarios, so these seven inequalities can be added without charging any bus twice.

| Outage row | Removed branch | Region S | Remaining network connected? | Necessary local additions, MW |
|---:|---|---|---|---:|
| 50 | 38–37 | 33,34,35,36,37,39,40,41,42,43 | Yes | 93.81 |
| 112 | 71–73 | 73 | No | 6.00 |
| 117 | 76–77 | 76,118 | Yes | 18.06 |
| 124 | 79–80 | 78,79 | Yes | 33.12 |
| 176 | 110–112 | 112 | No | 113.82 |
| 182 | 68–116 | 116 | No | 184.00 |
| 183 | 12–117 | 117 | No | 33.48 |
| **Total** | | | | **482.29** |

The three connected-contingency cuts alone require **at least 144.99 MW**. The other four regions add 337.30 MW. This decomposition prevents the islanding requirements from being mistaken for ordinary connected-network congestion. There are 186 online source branches: 177 removals preserve connectivity and 9 create islands. The full certificate covers all 186 removals plus the base case.

More generally, nonnegative multipliers `y_(scenario,S)` produce a valid lower bound if every bus's total multiplier coverage is at most one:

\[
\sum_{(s,S):i\in S}y_{s,S}\le1,
\qquad
\sum_i x_i\ge\sum_{s,S}y_{s,S}\left[d(S)-\bar g(S)-R_s(\delta S)\right].
\]

The final checker recomputes every right-hand side from exact source rationals and verifies these coverage inequalities. In this result all seven nonzero multipliers are exactly one.

## Matching primal certificate for the relaxation

An illustrative optimal vector places the following additional capacities at source buses:

| Bus | Added firm MW |
|---:|---:|
| 33 | 33.52 |
| 39 | 45.19 |
| 40 | 15.10 |
| 73 | 6.00 |
| 76 | 18.06 |
| 78 | 33.12 |
| 112 | 113.82 |
| 116 | 184.00 |
| 117 | 33.48 |
| **Total** | **482.29** |

For every one of the 187 scenarios, the certificate supplies one signed rational active flow per original branch and one rational generation amount per bus. The independent checker verifies:

1. An outaged branch has zero flow; every remaining branch obeys `|f_e|≤RATE_A`.
2. Every bus has `0≤g_i≤gbar_i+x_i`.
3. Exact nodal balance holds: `g_i−d_i=sum(outward signed flows)`.
4. The same installed vector x is used in every scenario.
5. All predeclared scenarios occur exactly once, in source order.

That amounts to **22,066 exact nodal equalities** and **34,782 branch-flow bounds**, plus generation bounds. Matching the exact dual lower bound proves the relaxation optimum without trusting the LP solver's success flag or its floating objective.

This primal witness does **not** prove that these locations are sufficient for AC operation. In particular it supplies no reactive support, physical voltage solution, island frequency reference, storage MWh, construction feasibility or contingency transition. The vector is a certificate for an optimistic lower-bound problem, not an installation recommendation.

## Discovery and independent checking

The protocol was saved before the optimization. It declares the complete scenario set, objective, relaxation and a 40-round maximum. An untrusted integer max-flow algorithm finds violated cuts; an untrusted SciPy/HiGHS LP proposes additions. At zero additions, 17 scenarios yield violations. One LP round gives the exact rational vector above; all 187 subsequent max-flow instances admit a feasible lossless flow. The final exact verifier imports neither max-flow code nor SciPy.

This is an application of established flow/cut and linear-programming duality. [Ford and Fulkerson, *Maximal Flow Through a Network* (1956)](https://doi.org/10.4153/CJM-1956-045-5) proves the classical flow/cut theorem. No novelty claim is made for the inequality, relaxation or algorithm. The contribution of this packet is a source-bound, replayable and explicitly scoped result that constrains interpretation of this project's positive intact-network certificate.

## Files and reproduction

From the workspace root:

```bash
python -m rgw_execution.grid_planning.verify \
  --certificate rgw_execution/results/firm_capacity_relaxation_v1/certificate.json \
  --output /absolute/writable/path/planning_replay.json
```

The checker needs Python and NumPy only because the shared literal source parser imports NumPy; it uses exact `Fraction` arithmetic for the proof. The proposer additionally needs SciPy. The complete artifact set is:

- `grid_planning/network.py`: untrusted exact max-flow discovery.
- `grid_planning/propose.py`: predeclared cutting-plane experiment.
- `grid_planning/verify.py`: independent exact primal/dual checker.
- `results/firm_capacity_relaxation_v1/PROTOCOL.json`, `HISTORY.json`, `lp_round_00.json`: discovery record.
- `results/firm_capacity_relaxation_v1/certificate.json`, `proof.json`: exact witnesses and checked result.
- `results/firm_capacity_relaxation_v1/TOPOLOGY_DECOMPOSITION.json`: connected/islanding classification.
- `grid_exact/verify_capacity_cut.py` and `results/policy_outage_cuts_v1/dispatch_independent_cut_*`: the short dispatch-independent 93.81 MW obstruction.
- `grid_exact/check_api_cut_stdlib.py`: a second, standard-library-only reading/arithmetic path for that specific cut.
- `grid_validation/capacity_cut_review/`: independent review and interface findings as they become complete.

The earlier fixed-policy cut checker had a hash/read/hash input race: a file changing A→B→A could bind arithmetic to B while reporting A's hash. Its successor now parses immutable captured candidate/control bytes. All 24 original fixed-policy witnesses replayed in `results/policy_outage_cuts_v2/`; the earlier reports and the private-copy reproducer remain preserved. The dispatch-independent capacity-cut and planning checkers already parse captured candidate bytes and use source-byte-pinned tables. This software issue does not alter the exact source arithmetic above, but it matters for a tool used in a concurrent multi-agent workspace.

## Decision consequence for RGW

The useful outcome is a more reliable engineering work product: a successful nominal certificate is accompanied by a simple, independently checkable reason that a stronger outage claim would be false. The cut witnesses also identify where extra active supply or transfer capability would have to act. A future real partner can use the same pattern with authorized source data, declared contingency and rating conventions, and engineering review. Until a real study changes an actual deployment decision, this remains software/mathematical progress with **no attributed emissions reduction**.
