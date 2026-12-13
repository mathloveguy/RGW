# Certified adverse independent-demand point

At the exact prescribed 99-coordinate demand corner, output **20 MW** at original PQ bus 78, and the unchanged simple-design outage-7 PG/VG policy, the frozen source-exact checker proves a locally unique AC root whose generator output at bus 92 satisfies the conservative outward enclosure

\[
9.01934557 < Q_{g,92} < 9.01934889\quad\text{MVAr}.
\]

The original Qmax is **9 MVAr**. The selected local root therefore exceeds this limit by **more than 0.01934557 MVAr**. All voltage, branch thermal/angle, and other generator bounds pass in the same point proof. This is a certified violation at one local fixed-control root. It does not prove that every AC root or every possible control policy violates the limit, and it does not establish a connection to the nominal operating branch.

## Exact point and unchanged policy

`POINT_DEMAND.json` contains all 99 nonzero original demand coordinates. Each original pair `(Pd,Qd)` is multiplied by exactly `1+delta`, with `delta=+1/1000` at 71 buses and `delta=-1/1000` at 28 buses. P and Q at each bus share the same factor. The signs are copied from the frozen final 20 MW record of the independent-demand assessment; no signs are searched or changed. The zero-Q bus-78 injection is a separate 20 MW term and is not scaled by demand uncertainty.

Relative to the original pinned PGLib source, the derived source changes exactly 189 nonzero load tokens and the four previously declared repaired-outage entries: branch 7 status, generator row 34/bus76 Qmax23→33, branch20 RATE_A151→205.8 and branch21 RATE_A158→163.4. The other nine entries in the 99 P/Q pairs are zero and retain their original literal tokens. All other source tokens remain original. `SOURCE_DERIVATION.json` records 4,871 exact numeric-token comparisons and every changed entry.

Every numeric PG/VG control is identical to the frozen simple-design outage-7 control list. Only the control JSON's source hash and provenance description change. In particular, generator row42 at bus92 keeps PG=0 and its original proposed controlled voltage; its physical Qmax remains 9 MVAr.

At bus92, original Qd=10 MVAr becomes exactly 10.01 MVAr. The PV reduced equations omit that bus's reactive balance, but the physical generator-output recovery includes this actual local demand. The direct +0.01 MVAr contribution is therefore included in the certified Q92 enclosure.

## Proof and provenance

The existing floating proposer makes one Newton/radius proposal at the declared point. No optimizer runs. The predictor rectangle has injection `[20,20]` and additional common-demand fraction `[0,0]`; its two predictor columns are zero. The candidate's state radius is 1e-10 per coordinate. A separate 256-bit Arb/ACB replay through the unchanged `grid_external/verify_snapshot.py` proves the equation contraction and the strict generator-limit violation.

The formal result is `verified_rectangle_solution_with_violated_limits`, with the sole certified violation at generator bus92. `point/verification.json` contains all outward bounds and immutable consumed-input hashes. `RESULT.json` records the selected-root conclusion. `FROZEN_POINT_MANIFEST.json` binds the complete point packet and checker dependencies.

The frozen assessment manifest is SHA256 `36af4bfb272ea76f51ee4e48bf34dc2ba084ab8af571c193a0891b46aa40f3b7`. The original source is SHA256 `b1af0833849040c04babc3700631cff0d9afa66b79c5d3e13ae79bdf516cec78`. The derived adverse source is SHA256 `d52e789ca3e28928a3656066663472bc3f2dd938b448b2c5c8e60db982fa20e8`.

## Interpretation

The earlier common-demand rectangle is unchanged and remains certified. This separate point demonstrates that independently varying the 99 bus demands is a materially different uncertainty model: a constraint violation exists on the selected fixed-control solution at a point inside the proposed independent-demand cube. Claiming full independent-demand robustness for that operating branch requires additional work. A separate parameter-path or containment proof would be needed to identify this root with the previously certified nominal branch. No such branch-identification or all-roots infeasibility conclusion is included here.

PGLib source attribution and CC BY 4.0 data notices are retained in the derived source. This remains a historical static benchmark, not an operating-grid or emissions claim.
