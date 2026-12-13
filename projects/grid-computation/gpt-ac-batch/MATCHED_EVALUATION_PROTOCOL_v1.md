# One predeclared matched evaluation

Status: protocol only. This assessment made zero new optimizer calls and did not modify any environment or frozen artifact. The proposed adapter and outward validation of its own sufficient conditions remain work to do.

## Question and single fixture

Can corrected PowerFlowCVXRS and the reviewed RGW affine-box approach each certify the same complete 100-coordinate fixed-policy physical contract, and what work is required for an accepted result?

Use exactly:

| Artifact | Required SHA256 |
|---|---|
| Simple repaired standard118 outage7 source | `fc7c31bedefed1ffb62e0ab1bb09e6ba488f4e4daa0147784e4e5155af1c5e42` |
| Fixed controls, including VG92 decrease 0.0005 pu | `9ac22fa900aba35d689112d726bf5562143974620210ddaf01d9be7ebdc027a6` |
| Original affine-v1 domain | `38750ccbeb28c7650e7394fdf7ba4c2178049b38a13835437f1bb3f120719fa7` |
| Original affine-v1 candidate | `97f1013f4aff6870bf7940cc183eef0087a0648b213d22d02a40915ee9771b31` |

The domain is u=10+10t0 MW at original PQ78, zero added Q, and `(Pd_i,Qd_i)=(Pd_i0,Qd_i0)*(1+ti/1000)` for 99 independently varying source load buses, with every t coordinate in[-1,1]. Only slack 69 balances active power. All original non-slack PG and controlled voltage magnitudes remain exact fixed commands. The three declared repair changes are Q76max 33 MVAr and RATE_A rows 20/21 equal 205.8/163.4 MVA. No limit or policy search is permitted.

## Comparator preparation and matching gate

Start from official CVXRS commit `7f5bb658d6d648ec88e6d7fac1467c20fd86eb75` and the already reviewed open-solver and covariance-corrected adapter. Preserve its nonlinear envelopes. Use an explicit physical P/Q forcing matrix with 100 columns; replace ellipsoid support by `sum(abs(a_j))` for each affected linear uncertainty functional. Include actual local demand in generator recovery with the same columns. This is a declared mathematical adapter, not an unchanged upstream run.

The existing exact-ratio case9 adapter is a useful starting point, but adding the independent zero-Q column and box support remains necessary. Do not call OPF initialization, redispatch objectives or sequential policy optimization. Remove the inactive source branch from the internal live model with an explicit index map; do not keep its angle constraint. Match finite source angles, both-end MVA ratings, signed Q loads, tap/charging/shunt conventions, all individual P/Q limits and exact fixed-P zeros.

Before optimizing, independently compare every prepared source/control entry, every forcing column, the nominal injections and physical recovery rules. Freeze the complete diff and prepared data. Mathematical support for this adaptation comes from ordinary affine support functions and the cited input-affine/self-mapping theory; the adapter still needs independent code review.

## Run and acceptance

Use one deterministic, predeclared margin proposal at the frozen policy, with target scale 1 representing precisely the full declared box. Record the returned scale; do not compare optimum-radius claims. Use one CPU core and the existing locked environment. Set a concrete budget before launch: one process, at most 10 minutes and 8 GiB; no restarts or post-result tightening changes. If ordinary compilation exceeds the budget, report that fact rather than silently dropping compilation from the complete workload. This budget is an experimental choice, not a guarantee of adequate optimization.

For a positive numerical proposal, replay **the comparator's own** self-mapping and operational-limit inequalities with outward or exact arithmetic on the pinned decimal source. Include base residual, inverse/coefficient errors, all rounded optimization variables and uncertainty supports. The present workspace has not yet supplied this full CVXRS outward checker. If that implementation cannot be completed within the bounded follow-up, report a comparison blocked at validation, not a loss for CVXRS.

Do not require the comparator to satisfy RGW's contraction norm: Brouwer existence on a valid enclosure is sufficient for the common physical-feasibility question. Local uniqueness may be reported as an additional RGW property. Conversely, a floating solver status or tolerance is not the acceptance gate for either method. Failure of either sufficient certificate is inconclusive about physical feasibility.

## What to report

Use separate rows for each method: exact input match; numerical proposal status; source-exact universal acceptance; covered domain; all physical limits; optional local uniqueness; setup, compilation, proposal and verification times; peak memory; certificate size; and a precise blocking reason. Measure complete fresh-process replay as well as optional warm replay. Disclose different preparation algorithms and all prior tuning.

The existing RGW proposal was developed with feedback. Replaying it against a newly adapted baseline is therefore a **feasibility and implementation-cost comparison**, not an unbiased discovery-time race. A genuinely fair discovery-time study requires frozen algorithms and held-out cases after this single experiment. A plain interval/Krawczyk implementation could be an ablation, but should not replace the stronger available comparator.

If the same contract is accepted by both at comparable cost, prioritize interoperable proof checking and stop speculative kernel expansion. If a practical gap remains after matched acceptance, document the exact mechanism and predeclare a small held-out study. No outcome from this single benchmark implies actual grid improvement or emissions reduction.
