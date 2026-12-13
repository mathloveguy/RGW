# RGW AC grid computation — 05:20 KST checkpoint

13 December 2026. **Session remains active until 10:00 KST.** This is a technical handoff, not a claim of deployed renewable capacity or measured climate benefit. Source models are historical public benchmarks. AI reviews are identified separately from external power-engineering review.

## Main changes since 04:20

1. **The intact-network result now has a checked outage boundary.** A single connected outage in PGLib118_API makes a ten-bus region short by at least 93.81 MW, even with arbitrary original-generator redispatch. The seven-region capacity-placement relaxation has exact optimum 482.29 MW over all 186 single-line outages plus the base case. Separate source/arithmetic and false-positive reviews passed.
2. **Fourteen interacting reactive-limit controllers can be checked without enumerating joint modes.** The frozen source-exact coordinate packet passed independent review. A separate supplement constructs all 16,384 PV/Qmax mode assignments within its original parameter rectangle; that supplement is awaiting its own review.
3. **The standard benchmark's first complete connected-outage experiment has 172 accepted cases out of 178.** The domain stays at 0–20 MW bus78 output and ±0.1% common demand. Three numerical optimization failures and three operating-limit-inconclusive certificates remain explicit. The whole panel is not yet accepted.
4. **Verification memory has been reduced through signed inverse-row streaming.** Matched 118-bus domains reproduce. A 1,354-bus nominal point now has an equation certificate, but 38 finite operating limits fail. A 300-bus interior-policy attempt failed in both declared numerical backends. These are not feasible large-grid operating results.
5. **Concurrent file changes are handled more carefully.** Review exposed a hash/read/hash race in a new policy-cut checker. Immutable captured-byte interfaces repair that class of mistake; mathematical fixture results reproduce. Earlier frozen files and failure witnesses are retained.

## 1. Exact outage and capacity results

Read [OUTAGE_CAPACITY_LOWER_BOUNDS_v1.md](OUTAGE_CAPACITY_LOWER_BOUNDS_v1.md) for the complete argument and replay instructions. Its source is PGLib118_API, SHA256 `8a2c3bc2f086181a67d786b93397477189563d3c5615fc47c7df063f5a64a7ef`.

Remove source zero-based row50, the 38–37 transformer. The remaining graph is connected. Region `{33,34,35,36,37,39,40,41,42,43}` has 652.81 MW demand and no original active generation capacity. Five remaining boundary branches have total original apparent rating 559 MVA, including two distinct parallel 42–49 branches. Nonnegative real losses and shunt consumption give the exact contradiction `652.81>559`. The added bus78 source lies outside the region; changing its output cannot overcome the boundary.

The result excludes every AC root meeting those demands, original generation capacities and remaining ratings, even if corrective dispatch, Q and voltage choices are arbitrary. It does not invalidate the intact 0–43 MW certificate. It identifies a limitation that an engineering user would need to know before interpreting that certificate more broadly.

For capacity-only additions, freely curtailable at any bus, a lossless active transport model has exact optimum **482.29 MW** across the base case and all 186 line removals. This is a transport relaxation, not even a DC angle-flow model. Seven disjoint regional inequalities prove the lower bound; exact rational flows prove the matching relaxed upper bound. The checker verifies 22,066 nodal equalities, 22,066 generation bounds, 34,782 flow bounds and 186 zero-outage flows.

The seven cuts separate into **144.99 MW** from three connected contingencies and **337.30 MW** from four islanding contingencies. All nine source islanding outages are nevertheless included in the primal replay. The relaxed upper witness gives no AC voltage/Q solution, storage duration, grid-forming capability or installation recommendation.

Separate review is in `grid_validation/capacity_cut_review/REVIEW.md` and `planning/REVIEW.md`, evidence manifest SHA256 `72eae7dff5d085dc83f6a30571a940f66ca7eb3c6374717db86d8a5594e117d6`. Twenty-three focused capacity checks and sixteen planning negative/binding checks pass. A new extension using unavoidable boundary Joule losses has an analytic review and an initial exact checker, but its source-specific total remains separate and is not folded into this reviewed result.

## 2. Controllers: reviewed scaling and pending stronger supplements

The coordinate construction uses an exactly invertible triangular change of variables, row-separated controller preconditioning, and the complete PV/Qmin/Qmax clip graph. Each derivative output row sees at most one selector. Checking two endpoint rows per controller therefore bounds the full row norm without enumerating joint assignments. The residual transformation `qtilde=q−Wf` preserves the physical graph at roots.

The frozen fourteen-controller fixture on case118 has 195 state variables and fourteen independent 1-MVAr-wide withdrawal axes. Its contraction bound is below **0.822856059**, with positive self-map margin and all declared original source limits. It is a deliberately stressed synthetic parameter fixture with some large Q offsets, a pinned PG/VG policy and permissive `RATE_A=9900` source limits; it is not a real-grid uncertainty distribution.

The independent review reproduces four main certificates and 26 regime witnesses, checks 4,294 exact containment inequalities, 1,194 independently differentiated endpoint rows, 54 mixed-selector rows and 2,232 branch-end derivatives. Twenty-seven targeted interface checks pass in normal and optimized Python. It also confirms nonzero cross-controller responses, including bus66→bus49 above 0.19347627102 MVAr. The established response graph is not an all-pairs-coupling result.

Review: `grid_validation/coordinate_controller_review/REVIEW.md`; manifest SHA256 `dc317d50111da2613541831fd7366f66f359e370eaf7dd2ef84e85a8a5be1b00`.

The separate `control_switching/all_upper_modes/` supplement proves, without mode enumeration, that every one of the 2^14 assignments is realized at some admissible parameter vector within the same rectangle. It uses a smaller voltage cube, uniform smooth-equation solvability and recovered withdrawals. It also gives a positive common neighborhood around each existential center. This does not mean multiple roots at one fixed parameter. Independent review of this supplement remains pending.

A still separate all 53-controller calculation concerns an obstruction to a fixed common contraction argument near a simultaneous switch. Its precise theorem and input domain must be reviewed before use. The reviewed earlier Schur result only excludes the stated positive-diagonal comparison criterion; it does not prove physical infeasibility.

The prior-art boundary remains explicit. Interval power flow with reactive limits and voltage recovery already appears in [Vaccaro, Cañizares and Bhattacharya (2013)](https://dspacemainprd01.lib.uwaterloo.ca/server/api/core/bitstreams/74884042-7539-4a6c-ace9-09f8f0a578d0/content). This track does not claim invention of that problem or of nonsmooth complementarity analysis.

## 3. Connected-outage panel: useful progress, six unresolved cases

`results/connected_outage_rectangle_v1/PROTOCOL.json` was saved before computation. It includes the intact standard PGLib118 case and all 177 line removals preserving connectivity, and lists the nine islanding removals excluded by this source contract. Every case gets one interior OPF at the rectangle center, one proposed full rectangle, and one source-exact check. All original physical limits are restored for verification. Proposal tightenings are not silently treated as source limits.

The target is unchanged from the reviewed standard-case rectangle: **0–20 MW zero-Q output at bus78 and independent common original P/Q demand fraction −0.001 to +0.001**. Each contingency can have its own fixed PG/VG policy. This describes hypothetical post-correction feasibility; it does not establish a response time or a safe transition from the intact policy.

| First experiment outcome | Cases |
|---|---:|
| Continuous rectangle and all source limits verified | 172 |
| Numerical OPF failed | 3 |
| Rectangle equations verified, some physical limits inconclusive | 3 |
| **Declared total** | **178** |

The numerical failures occur after removing rows 7, 50 and 184. The inconclusive cases are rows 103, 106 and 107; their interval thermal bounds overlap original limits. An inconclusive enclosure is not a proved overload. Numerical failure is not a proof of infeasibility. The next work is to distinguish actual policy violations, conservative bounds and solver failures while retaining the entire target domain and complete scenario list.

`grid_security/verify_panel.py` independently reconstructs the declared source derivations and replays the available certificates. It requires every numeric original source token to remain unchanged except the declared single branch status, and binds each inner proof to captured input hashes. The first full replay is active at this checkpoint. No whole-panel or general N−1-security claim is made.

## 4. Signed inverse-row streaming and larger cases

The new checker defines one exact preconditioner as the inverse of recorded sparse binary64 LU factors and permutations. Outward transpose triangular solves enclose one signed inverse row at a time. Signed physical coefficients are combined before absolute-value bounds, retaining cancellations lost by the earlier rejected positive-majorant approach.

The existing 181-state case118 load interval and standard PGLib118 rectangle pass unchanged. The successful arithmetic stores no dense interval inverse, admittance or coefficient matrix. Its resident arithmetic storage is proportional to state count, sparse factors and physical terms for fixed parameter dimension; computation can remain quadratic and factor fill can grow. No speed advantage is claimed. [Ogita, Rump and Oishi (2005)](https://www.tuhh.de/ti3/paper/rump/OgRuOi05a.pdf) already develops verified sparse LU and inverse-row techniques.

The matched packet and its immutable-snapshot successor are ready for separate review. The original 300-bus tube has a contraction proof but violates original V and slack-Q limits. A declared interior PIPS attempt failed numerically; one matched PowerModels/Ipopt attempt also stopped at its iteration limit with unresolved physical mismatch. No repaired controls or feasible 300-bus claim were exported.

The 1354-bus source contains exactly four absent Q-limit sides at two generators. A new explicit contract represents those as absent bounds without importing infinity into interval arithmetic or inventing large finite limits. Its source parse agrees with native PowerModels on 50,766 values. At a nominal point, the 2447-state equation certificate passes with contraction below 0.000401822. **Thirty-eight finite source limits fail**: 19 QMAX bounds and 19 branch ends across 10 branches. Width is exactly zero. A separate attempt to find a feasible policy is starting; its outcome is not assumed.

Files: `grid_baseline/signed_row_stream/`, `SNAPSHOT_V2_MANIFEST.json`, `feasible300_ipopt_v1/`, `unbounded1354_v1/`.

## 5. Source interfaces, joins and input integrity

The fixed two-cell rectangle strip passed independent review, including 543 exact whole-face/nominal containment inequalities and 53 targeted checks. The explicit MATPOWER source interface passed 53 independent checks, including a second parser on 1,611 values, transformed IDs/row order, a phase shifter, inactive records and source/boundary failures.

Review of the new fixed-policy cut checker then exposed a distinct concurrent-input issue: hashing a file, reopening it for parsing and hashing it again can consume transient B while reporting unchanged A after an A→B→A swap. A concrete private-copy witness reproduced a false binding. The fixed-policy checker now parses the captured bytes; all 24 original cut results still reproduce, and the specific race rejects or proves the captured input correctly.

Successor interfaces in `grid_external/snapshot.py`, `verify_snapshot.py`, and streaming `snapshot_v2.py` apply that pattern to source, control, box, candidate and factor files. Three external matched replays are mathematically identical, and four-type transient-change tests pass. Separate successor reviews are queued. Earlier files and their historical review scopes remain intact; no old proof is silently replaced.

## Saved artifacts and next decisions

The local Checkpoint 05 restoration guide covers three archive parts with 3,089 snapshot files. Later results remain in the active workspace until the next checkpoint. The portable four-task bundle (local file `rgw_portable_certificates_v1.zip`) remains the compact finished reproduction of earlier results.

The two narrow upstream repair packets remain ready and unsent. No public submission, external communication, purchase or grid operation occurred. The earlier Python speed comparison remains closed with a negative result.

The next useful work is explicit: finish the six outage cases or establish their actual obstruction; complete independent reviews of new controller and snapshot packets; seek a feasible 1354-bus policy under the disclosed contract; and convert completed work into compact reviewable artifacts. Maintainer adoption or a real engineering study would be the next external outcome. Actual changed deployment decisions are still needed before attributing climate benefit.
