# Independent review: one adverse independent-demand point

**Passed.** The frozen point packet proves a locally unique fixed-control AC root whose generator Q at bus92 strictly exceeds the original9 MVAr upper limit. A conservative outward statement is

\[
9.01934557<Q_{g,92}<9.01934889\quad\mathrm{MVAr}.
\]

The violation is therefore greater than **0.01934557 MVAr**. This is a local root certificate at one prescribed point. It does not establish that all roots fail, that alternative controls fail, or that this root is connected to a separately certified nominal branch. The older common-demand theorem remains unchanged.

## Exact physical point

The point uses the simple repaired standard PGLib118 outage7 source and its unchanged PG/VG policy. All99 nonzero original demand buses retain independent relative coordinates in `[-1/1000,1/1000]`. The frozen signs from the20 MW numerical assessment are used exactly:71 positive and28 negative. At each bus the same factor multiplies original P and Q.

The source derivation independently passes all **4,871 comparisons**. Relative to the original pinned case, precisely193 numeric tokens change:189 nonzero load entries, plus branch7 status, generator row34 Qmax23→33, branch20 RATE_A151→205.8 and branch21 RATE_A158→163.4. The nine zero Q entries stay zero. Shunts, impedances, taps, phase shifts, other ratings, all other generator limits, bus types and costs remain original.

All198 P/Q fields in the99 load pairs were checked against exact rational multiplication. All54 control records are identical to the simple-design and earlier v4 numeric controls. The control file's source hash is rebound to the new literal source. Source bus92 Qd is exactly10.01 MVAr and its Qmax remains9.

The added bus78 active injection is separately fixed at20 MW and supplies zero Q. It is not embedded into or scaled with the source load. The verification box has injection `[20,20]` and additional common-demand fraction `[0,0]`, preventing a second demand scaling. Both candidate predictor columns are zero.

## Independent outward output check and replay

I replayed the unchanged snapshot verifier at256-bit precision in this review directory. Every mathematical/result field agrees with the frozen point proof; elapsed runtime is the only excluded comparison. The equation contraction is below approximately `9.254e-8`, with a positive self-map margin. All voltage, branch thermal/angle and other-generator inequalities pass. Bus92 is the sole certified generator violation.

Separately, I constructed interval bus phasors directly from the candidate correction box and exact fixed controls, then evaluated bus92 incident pi-circuit currents, source shunts and actual local reactive demand with outward Arb/ACB arithmetic. This independent one-output calculation encloses Q92 between approximately9.01934580981138 and9.01934864429313 MVAr, independently confirming that its lower bound exceeds9.

The direct actual-demand term is included: bus92's original10 MVAr becomes10.01 MVAr. Although PV92 has no reduced reactive equation, generator recovery must add this term. Omitting it would change Q92 by exactly0.01 MVAr.

No optimizer, new power-flow proposal or source modification was performed during this review. The source/candidate/control/box bytes and complete frozen checker dependencies were verified before and after the replay. Existing immutable snapshot semantics are reused; this packet introduces no new proof kernel.

## Evidence and scope

The reviewed author manifest is `grid_baseline/independent_demand_point_v1/FROZEN_POINT_MANIFEST.json`, SHA256 `2dbed29094fe92ed9bb187e1523f1141e5291954a11ecdf45ce73ab3f2b1d0d1`. The adverse source hash is `d52e789ca3e28928a3656066663472bc3f2dd938b448b2c5c8e60db982fa20e8`; the original frozen point proof is `c4773425cf0844446f7570b0f30b464a5e7847bbb4d4a89e9a19b563f8b36e83`.

This review's `audit_results.json` records the source comparisons, separate Q92 interval and consumed-input pins. `verification_replay.json` contains the fresh full proof. The parent directory's `SOURCE_AND_ADDITIVE_THEOREM.md` separately reviews the frozen assessment and a possible additive-forcing theorem; it makes no full-cube certificate claim.

This remains a historical static benchmark result, without an operating-grid, dynamic-security or emissions claim.
