# Existing-tool comparison for the fixed 100-coordinate contract

13 December 2026 KST. Read-only source/API assessment; no new optimizer call, installation, policy search or external action.

## Finding

**The already installed, pinned PowerFlowCVXRS implementation does not directly expose the exact requested uncertainty contract.** Its public robust margin routine uses a covariance-shaped ellipsoid in active-load coordinates and a prescribed reactive-load slope. Our requested domain is a full Cartesian product of 99 paired P/Q load intervals and an independent zero-Q output interval at bus78. The first obstruction is the uncertainty-set/map API, before any optimizer is called. Consequently this review records **zero matched 118-bus robust solves**, and makes no runtime, region-size or superiority claim.

This is a conclusion about the inspected implementation and available adapters. It is not a proof that established robust power-flow methods cannot handle the problem, nor an exhaustive claim about all open software. The paper's self-mapping approach already addresses robust AC solvability and physical operating limits. Extending the linear uncertainty support to a box is a standard mathematical step; it would be a new, separately audited adapter in this workspace.

The exact source/API check is reproducible with `audit_contract.py`; `contract_audit.json` records immutable hashes, original row changes, exact mismatch witnesses and the stopping decision. No frozen author artifact was changed.

## Contract to hold fixed

| Item | Required common meaning |
|---|---|
| Network | Pinned standard PGLib118, with the simple declared repair and zero-based outage7; 118 buses,54 online generators,186 source branch rows,185 online branches |
| Declared repair | Generator row34/bus76 Qmax23→33 MVAr; RATE_A row20→205.8 MVA and row21→163.4 MVA; total rating increase60.2 MVA |
| Source identity | `grid_baseline/capability_rating_simple_v5/outage_007/simple_outage_007.m`, SHA256 `fc7c31bedefed1ffb62e0ab1bb09e6ba488f4e4daa0147784e4e5155af1c5e42` |
| Policy | `grid_baseline/independent_demand_control_v1/controls.json`, SHA256 `9ac22fa900aba35d689112d726bf5562143974620210ddaf01d9be7ebdc027a6`; exact non-slack PG and all PV/slack VG, including the declared bus92 VG decrease0.0005 pu |
| Active recourse | Only slack bus69 balances load and losses. Its exported nominal PG is provenance, not a fixed physical output. All other original PG commands remain fixed, including exact source fixed-P zeros |
| Reactive recourse | Recover each original generator Q from full balance and its actual local Q demand. No Q-limit switching, redispatch or voltage-policy change |
| Original demands | At each of the99 source load buses, `(Pd,Qd)=(Pd0,Qd0)*(1+delta_i)`, with every simultaneous `delta_i∈[-1/1000,1/1000]`; retain signed Q and P-only loads |
| Additional injection | A separate zero-Q source at original PQ bus78 with output `u∈[0,20] MW`; it does not regulate voltage and is not multiplied by any demand factor |
| Physical inequalities | Every original individual P/Q capability, Vmin/Vmax, finite source angle-difference bound, and both-end apparent-power RATE_A constraint, with only the three declared repair edits |
| Circuit conventions | Full lossy pi circuit; exact source shunts, charging, real taps and branch status. All phases happen to be zero in this fixture. Preserve parallel branches and source-row mapping |
| Units | baseMVA100; source P/Q in MW/MVAr; RATE_A in MVA; input angles in degrees, converted consistently to radians; no current-limit substitution |
| Quantifier | Every real point in this deterministic100-dimensional product has a physically feasible static AC root under the fixed policy. No probability, dynamic-security, global-root uniqueness or actual-grid claim |

The source's original aggregate demand is4242 MW and1438 MVAr. Bus78 carries its original71 MW/26 MVAr pair in addition to the independent source. The domain file is `grid_theory/independent_load_affine/attempt_01/domain.json`, SHA256 `38750ccbeb28c7650e7394fdf7ba4c2178049b38a13835437f1bb3f120719fa7`.

## What the existing code can match

We inspected upstream `dclee131/PowerFlowCVXRS` commit `7f5bb658d6d648ec88e6d7fac1467c20fd86eb75`, MIT licensed. `src/main.jl` SHA256 is `0fa20d9a8e5bef621b327c9ee99e515c38833da2d063e0139813681f72fd7f36`. The workspace's read-only upstream refresh at05:51 KST still found that default head; this review does not infer active maintenance from it.

The no-target `cvxrs(network,"margin")` branch fixes PG, both load centers and generator voltage magnitudes, then maximizes the uncertainty scale. Setting all participation factors to zero except slack69's one matches our active recourse. The code contains P/Q, voltage, angle and both-terminal apparent-power constraints. A fixed-policy comparison should **not** call `opf_initialization`, since that routine solves an OPF and changes the policy; `obj` and sequential redispatch modes are also outside this comparison.

The available modern adapter uses Julia1.10.10, JuMP1.32.1, PowerModels0.21.7 and Clarabel0.11.1 in the already locked environment. It replaces commercial backend/API calls and adds diagnostics. The separately disclosed two-line covariance-orientation correction is included. Use the corrected variant, not the known incorrect correlated-covariance coefficients. Hashes of all three variants are in `contract_audit.json`.

The earlier matched case9 adapter, SHA256 `eaa85af9c3acf64e984aac627e664a10910d8af4240ed1cca520d48228115183`, already changes the reactive slope to `ql0/pl0` inside the margin routine. That adapter is available and tested on case9. It still exposes an ellipsoid, not the requested box. All99 active demands in the present source are nonzero, so its exact-ratio formula has no zero-denominator obstacle here.

## Exact reasons a direct call would be unmatched

### 1. Ellipsoid and box supports are different

The upstream `xi` and `zeta` expressions are Euclidean row norms after multiplication by a Cholesky factor. No box-support or arbitrary affine injection-matrix argument is exposed. Normalize our domain as `t∈[-1,1]^100`, with `u=10+10t0` and `delta_i=ti/1000`. A linear uncertainty functional has exact support `sum(abs(a_j))`. An ellipsoid uses a Euclidean support after a linear transformation.

The unit Euclidean ball omits allowed box corners. The radius10 ball contains the box but includes additional points; failure on that larger set says nothing about whether a box certificate exists. No positive-definite ellipsoid equals a full-dimensional box. Thus silently choosing diagonal covariance, changing the radius, or sampling corners would not produce a matched run.

### 2. The extra zero-Q coordinate needs its own injection column

The unchanged parsed model has99 uncertain active-load records with Q tied to each record's slope. Our99 original paired-load columns have disjoint bus supports. At bus78, the load column and the zero-Q source column are linearly independent; in MW/MVAr normalized coordinates their two-by-two determinant is `-13/50`. Hence the complete physical injection map has rank100, compared with at most99 for the unchanged input map.

Adding a carefully defined synthetic negative-load record could supply the extra column, or an explicit P/Q direction matrix could do so more cleanly. Both require a declared semantic adapter and a source-map audit. Adding a generator at PQ78 with ordinary generator-bus treatment would silently change the voltage-control contract.

### 3. The base adapter's reactive regularizer changes the domain

The covariance-only corrected adapter retains `ql0/(pl0+0.001)` in per-unit inputs. At bus92 the required direct Q change at `delta92=0.001` is exactly `1/100 MVAr`; that code maps the corresponding P change to `13/1302 MVAr`, short by `1/65100 MVAr`. Ninety nonzero-Q source load pairs differ. This is a contract mismatch, not a demonstrated false certificate for this118-bus instance. The already tested case9 exact-ratio adapter removes this particular mismatch, but not the first two obstructions. The separate legacy `sample_pf` absolute-Q convention is unsuitable for this test and should remain uncalled.

### 4. Preprocessing must preserve actual source limits and topology

Use data-only MATPOWER parsing and explicit per-unit conversion, with a recorded source-to-internal index map. Check the full tables before solving; do not let default validation create new angle limits or alter controls. Remove the inactive row from the internal live-branch model and renumber without changing its source identity. The inspected stamping expression treats inactive charging asymmetrically in general, but this particular removed row8–5 has zero charging, so there is **no charging mismatch in this fixture**. Retaining an inactive row's angle constraint could still introduce an unnecessary restriction.

## Fair future matched run and acceptance rule

A minimal new adapter would preserve the existing convex envelopes and use an explicit affine uncertain injection map with100 columns. For each self-map and direct-Q row, replace only the ellipsoid support by the exact box support of that same physical direction matrix. Retain the proper shifted center `u=10 MW`, all paired signed loads, and slack-only participation. This is a standard support-function adaptation; it is not evidence of a new robust-feasibility theorem.

Before one solve, independently compare the prepared nominal injections, full circuit stamps, actual-load recovery, all limits, and every uncertainty column against exact source tokens. Verify especially that bus78's original Q is unchanged by its additional output, PV-load Q enters generator recovery, and exact fixed-P zeros remain fixed. Freeze that adapter, its explicit diff and the prepared input. Then run one no-target fixed-policy margin solve, with scale1 representing exactly the requested full box. Do not add restarts, tune the policy or widen engineering limits to get a pass.

Record preparation, compilation and optimization separately; report status, original constraint residuals, fixed-control residuals, full coefficients and returned state bounds. A solver's infeasible status for this sufficient restriction does not prove AC infeasibility. A positive numerical margin is a candidate. For an exact-source comparison, validate it with independent outward or exact arithmetic, including nominal inverse and coefficient errors, rather than accepting a tolerance as a proof. Each method may choose its own internal proof enclosure, but both must prove the same external physical contract.

A fair outcome table would distinguish: input match; numerical proposal found; source-exact universal feasibility accepted; covered domain; method setup/solve/check time; and failure reason. Do not compare one method's optimizer-only status with another's exact certificate as though they were identical acceptance gates.

## Practical value established so far

The combined reviewed affine-v1 and generator-v2 results give a replayable exact-source static certificate for this one outage's full100-coordinate domain. The additional demonstrated value is a strict source/domain/control contract, immutable input binding, independent replay, and useful distinctions between proposed, inconclusive and certified physical limits. Standard support, Taylor, self-map and contraction arguments underlie it.

This does not establish that its uncertainty region or runtime is better than an established robust method. Indeed, the earlier matched case9 run returned a CVXRS candidate radius about0.2872878935, above the initial RGW certificate0.2; a separate outward calculation subsequently certified that baseline radius. Those frozen results remain in `grid_baseline/case9_matched_comparison/` and `grid_baseline/ellipsoid_extension/accepted_baseline_radius/`. They are evidence against casually claiming superior region size.

## Primary references and search boundary

The robust-convex-restriction paper models an ellipsoidal injection set, includes the single-slack case of its distributed policy, and proves existence plus operating-limit feasibility by self-mapping. Its Lemma3 gives interval linear support, Lemma4 ellipsoid support, and Theorems1–2 the sufficient feasibility conditions. It already establishes the central robust-feasibility idea. [Lee, Turitsyn, Molzahn and Roald, arXiv2005.04835v4, SectionsII-C/D andIV-B/C](https://arxiv.org/html/2005.04835v4).

Code evidence: [pinned official source](https://github.com/dclee131/PowerFlowCVXRS/blob/7f5bb658d6d648ec88e6d7fac1467c20fd86eb75/src/main.jl), especially `cvxrs` uncertainty/slopes and margin branch. Local exact code lines are recorded in `contract_audit.json`. Package source and adapters are already installed; no environment modification was made.

A limited primary-source discovery search also found interval-bound work such as [Ding et al.,2015](https://scholarsmine.mst.edu/ele_comeng_facwork/2670/) and [Duan et al.,2017](https://livrepository.liverpool.ac.uk/3005659/). Their stated interval bounding objectives warrant separate study; their abstracts alone do not establish the requested universal-existence contract or a runnable matching API. No search absence is treated as evidence that no other suitable tool exists. The bounded finding here is that the available, tested CVXRS adapter needs an explicit domain/map extension before a fair100-coordinate run.
