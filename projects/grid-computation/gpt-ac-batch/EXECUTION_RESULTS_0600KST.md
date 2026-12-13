# RGW execution checkpoint — 13 December 2026, 06:00 KST

Prepared at approximately 06:06 KST. This checkpoint consolidates completed work; it preserves the distinction between independently reviewed results, proposals awaiting review, and outcomes that have not happened outside this workspace.

## What the project has established

The strongest current result is a complete, source-bound classification of one power-grid benchmark experiment. Across a declared renewable-output and demand rectangle, **175 scenarios have verified feasible operating policies, and three connected line outages admit no solution anywhere in that rectangle under the original constraints**. Separately, reviewed calculations establish a **519.791242969 MW necessary capacity-addition bound** for a more congested benchmark, and a feasible continuous interval for a **1,354-bus, 2,447-state** model. Controller studies also verify all 16,384 combinations of 14 binary voltage/reactive-limit regimes and two distinct physical roots under one separate 53-controller specification.

These are mathematical and software research outputs. No grid has been operated, no interconnection has been approved, no equipment has been installed, and no emissions reduction has been measured. The practical direction remains to make difficult grid decisions more reliably checkable: untrusted numerical methods propose a policy or an obstruction, and a smaller checker reconstructs the source model and verifies the claim. Classification review (working file `../grid_validation/classification_review/REVIEW.md`)

## 1. A complete connected-outage classification

The source is **standard PGLib118**, with 118 buses and 186 originally online branches. The declared experiment includes the intact case and every single-branch removal that preserves connectivity: 178 scenarios in total. Nine islanding removals are listed explicitly and excluded. The source and topology identities are pinned; source row numbers retain parallel branches as separate components.

Every scenario uses the same physical parameter domain: an additional **zero-Q active injection at original PQ bus 78 from 0 to 20 MW**, independently of **−0.1% to +0.1% common scaling of original P/Q demand**. Each successful scenario may have its own fixed non-slack PG and controlled-voltage policy. This is hypothetical static post-correction feasibility, with no claim that the policies can be reached safely or quickly after a fault.

| Classification | Scenarios | Meaning |
| --- | ---: | --- |
| Feasible throughout the full rectangle | 175 | Intact case plus 174 connected outages |
| Impossible at every point of the rectangle | 3 | Original branch rows 7, 50 and 184 |
| Unclassified within the declared panel | 0 | Both mathematical outcomes have checked evidence |
| Islanding outages outside this experiment | 9 | Retained as explicit exclusions |

The earlier 172-case success count was improved by three reviewed shared-control proposals for outages 103, 106 and 107. Their full rectangles now pass. Separate contained point proofs show why the old policies failed: they exceeded original thermal limits. Those failures did not imply that all other policies were impossible. The replacement controls demonstrate the difference. Positive v2 review (working file `../grid_baseline/connected_outage_review_v2/REVIEW.md`)

For the remaining three outages, exact weighted inequalities prove a stronger statement: **no allowable original-limit AC solution exists at any output/demand point in the rectangle, even with arbitrary original P/Q and voltage controls**. The independent review reconstructs 1,234 inequality rows and all 12 rectangle corners. The separation margins are certificate units, not MW shortages. Negative review (working file `../grid_theory/convex_cut_review/REVIEW.md`)

The integrated wrapper checks common source, domain, exact coverage and nested input hashes. Its bounded independent audit adds 32 targeted checks, three fresh exact negative replays, and 2,275 exact comparisons against the completed positive replay. It does not redundantly rerun 175 mathematical proofs. The correct conclusion is that the panel is **fully classified and infeasible**, not that the system has achieved operational N−1 security. Integrated report (working file `../results/connected_outage_classification_v1/replay/REPORT.json`)

## 2. A reviewed lower bound on required added capacity

The planning calculation uses **PGLib118 API**, a different, more congested source. Its requirement includes the base case and all 186 single-branch outages, including islanding cases: 187 scenarios. Added firm active resources may be placed at original buses and dispatched separately after each outage. Original demands, existing generator limits, branch parameters and ratings remain fixed.

The previously checked lossless transport relaxation has an exact optimum of **482.29 MW**. It supplies a necessary lower bound for AC planning, not an AC-feasible construction. Incorporating unavoidable resistive losses strengthens a seven-cut argument to

\[
\sum_i C_i\ge\frac{2920187203}{5618000}
=519.7912429690281\ldots\ \mathrm{MW}.
\]

The independently reviewed derivation uses sending voltage, transformer tap and series resistance to bound delivered boundary power below the apparent-power rating. Seven disjoint bus regions avoid counting installed capacity twice. The main ten-bus cut rises from 93.81 MW to 127.605776077 MW. Independent exact arithmetic reproduces the result and checks the tap convention. Loss-aware review (working file `../grid_theory/loss_aware_cut_review/REVIEW.md`)

This does not prove that 519.79 MW is sufficient, optimally located, inexpensive, or deliverable by storage of any particular duration. Network reinforcement, demand response, different ratings or non-firm capacity credit would define different planning problems.

A newer rational bus-multiplier packet reports **529.000040973 MW**, using internal-transfer loss inequalities as well as boundary losses. Its exact checker and author tests are saved, but **independent review is pending at this checkpoint**. It must remain separate from the reviewed 519.79 MW statement. Pending packet (working file `../grid_theory/rational_potential/THEOREM_AND_RESULTS.md`)

## 3. Controller regimes and multiple physical roots

On a separate original PYPOWER118 fixture, a reviewed coordinate transformation and contraction argument handle every mixed generalized Jacobian for 14 reactive-limit controllers without enumerating all selectors. A further reviewed construction proves that **all 2¹⁴ = 16,384 PV/Qmax assignments actually occur**, at different admissible parameter vectors inside one rectangle with 1-MVAr-wide independent withdrawal axes. It also certifies a small neighborhood preserving each constructed assignment. This is stronger than checking a handful of sampled modes, but it does not put every mode at the same parameter vector. All-mode review (working file `../grid_validation/all_upper_modes_review/REVIEW.md`)

A separate 53-controller packet does prove multiplicity at one exact parameter vector: the same original source, active controls, voltage targets, reactive withdrawals and limit rules admit two certified physical roots, one all PV and another all Qmax. Every selected voltage differs by more than **6.41358125×10⁻⁵ pu**. A second implementation independently stamps currents, differentiates the balances and proves both small boxes and their original limits. The result establishes at least two roots; it does not establish stability, exactly two roots, or an operating-system hazard. Two-root review (working file `../grid_validation/two_root_review/REVIEW.md`)

That review also found a provenance gap in the original predecessor-report binding. A separate immutable-snapshot successor repairs it, and the mathematical results reproduce unchanged. The historical packet remains preserved. Established interval and complementarity literature already addresses reactive limits and recovery; no broad invention claim is made.

## 4. A feasible 1,354-bus continuous certificate

The signed inverse-row checker now certifies the pinned MATPOWER case1354pegase under one chosen fixed-control policy for every common demand increase from zero to **0.01%**, an additional **7.305967 MW** at the endpoint. The model has 2,447 states. An independent 256-bit replay reproduces every mathematical and finite-limit result, with contraction below 0.002719936116 and a strictly positive self-map margin. Independent review (working file `../grid_validation/feasible1354_review/REVIEW.md`)

The audit also matches 50,766 source values to a fresh official PowerModels parse, runs 18 source/boundary checks, reproduces 1,049 finite-limit regression results, and checks three independently solved source-stamped points. Earlier infeasible nominal policies remain recorded; the new policy does not erase their violations.

The source has **four absent Q-limit sides at two generators and 559 branches without a RATE_A constraint**. They remain absent explicitly; infinity is not replaced by a generous invented finite cap. Actual generator Q outputs remain finite and enclosed.

The source header is decisive for interpretation. These are fictitious research data. MATPOWER converted PEGASE current limits to different apparent-power limits and moved asymmetric branch shunts into nodal fields, changing line-flow constraints. **The certificate proves the pinned MATPOWER apparent-power model, not the upstream PEGASE current-limit model.** It is a small feasible interval, not a maximum capacity or present-day European grid finding.

## 5. Reproducibility, upstream status and the next external outcome

Input capture is now part of the reviewed contract. Source, controls, proposal arrays and manifests are parsed from immutable captured bytes; outer reports require nested consumed hashes to match. Targeted A→B→A tests distinguish this from merely hashing before and after a separate live parse. Previous files and failed attempts remain available. Independent checking here means another AI process and a separately written computation, not an external engineer's sign-off.

The read-only upstream refresh at **05:51 KST** found both narrowly tested revisions still at their default-branch heads: PowerFlowCVXRS `7f5bb658d6d648ec88e6d7fac1467c20fd86eb75` and RustPower `1abc0ba4177159491777776c28200a7eab54834b`. Their last head commits are respectively March 2021 and December 2026. The covariance and control-fixture repair packets remain local and unsent; limited issue searches establish no maintainer response or adoption. Refresh evidence and links (working file `UPSTREAM_REFRESH_20261213.json`)

The next useful work is to test which physical restrictions cause the three impossible standard-case outages, independently review the stronger rational capacity bound, and package the classifier for reproducible outside inspection. A maintainer accepting a narrowly demonstrated fix, or an engineer using a checked certificate in a real study, would be a concrete external milestone. Neither has occurred. No issue, PR, public commit, external message, purchase or grid action has been made, and no climate benefit is attributed to these benchmark calculations.
