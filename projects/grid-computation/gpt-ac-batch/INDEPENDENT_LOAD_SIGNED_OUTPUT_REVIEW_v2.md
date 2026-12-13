# Independent review: signed generator-output successor v2

## Verdict and reviewed contract

**PASS. No correctness blocker found in the new generator bound or its fixed-input wrapper.** The frozen root manifest is `results/independent_generator_bounds_v2/MANIFEST.json`, SHA256 `50d3e2dbe665d42e5d7e9536e44ad09bebe26233c125f4024ac6665684c3a0d4`.

The new bound file has SHA256 `9f8f241a04089009aec9af5338bda18463e62d34f1bca8908d73d84bad749438`; the wrapper has SHA256 `78612cb99bb3c4aed23716f280bbd3c655b96c2bf298f370181d7c6c0ae445fa`. The frozen proof hash is `8b9b0afd7f425ec6e3a04e47069a68c9285292545df0f5580922acb676086d70`. Author files were left unchanged.

This review covers the **new physical generator-output enclosure and its integration**, not a replacement audit of affine v1. The independent validator separately reviewed the unchanged state-tube/kernel packet, with evidence manifest `grid_validation/independent_demand_review/affine_review/REVIEW_MANIFEST.json`, SHA256 `45271a2bba9425f3e64637a55017295e4cf48de425f3c2e1bf6c16880bff5131`. The two reviews compose because the successor requires exactly the same source, controls, candidate and domain hashes and freshly recomputes the equations.

## Quantifiers and source model

The accepted domain contains every added zero-Q bus78 output u in [0,20] MW and every simultaneous choice of the 99 independent relative changes delta_j in [-1/1000,1/1000]. Actual demand factors are **1+delta_j in [0.999,1.001]**. At each bus, original P and Q share the same delta_j, including signed reactive demand. The separate injection is not demand-scaled.

The source is the simple repaired standard118 outage7 case: Q76max=33 MVAr and the two declared rating increases totaling60.2 MVA. Its source hash is `fc7c31bedefed1ffb62e0ab1bb09e6ba488f4e4daa0147784e4e5155af1c5e42`. The fixed policy hash is `9ac22fa900aba35d689112d726bf5562143974620210ddaf01d9be7ebdc027a6`, including only the previously declared bus92 VG reduction of0.0005 pu relative to the inherited policy. No new source, control, center, predictor, inverse, radius or domain endpoint is introduced by v2.

The state theorem supplies a root in each fixed affine tube, unique within that tube. The physical enclosures hold on the whole same tube and therefore at that root. Together they prove one physically feasible selected static root for every parameter in this one outage's full deterministic box. They do not establish global AC uniqueness, other contingencies, dynamics, ramping between policies, an actual equipment design or an emissions effect.

## Mathematical check of the new bound

For one source term d*exp(Ew), write z=EXt and y=Ee. Decompose it exactly as

\[
d e^{z+y}=d+d z+d y
+d(e^z-1-z)+d(e^{z+y}-e^z-y).
\]

The parameter term obeys the ordinary integral remainder bound |exp(z)-1-z|<=rho^2 exp(h)/2. For the correction term,

\[
e^{z+y}-e^z-y
=y\int_0^1(e^{z+s y}-1)\,ds.
\]

Throughout the declared supports, |y|<=c, |z+s*y|<=rho+c and Re(z+s*y)<=h+u. The identity exp(w)-1=w*integral_0^1 exp(t*w)dt therefore gives

\[
|e^{z+y}-e^z-y|\le c(\rho+c)\phi_1(h+u).
\]

This covers the parameter/correction cross term as well as the correction's nonlinear part. It requires neither small angles nor a real exponent. The bound's h and u are nonnegative outward real-part supports.

The implementation accumulates the complex gradient G_k=sum_m d_m E_mk before taking the support. Because the state corrections are real, reactive output uses sum_k |Im G_k|r_k and active output uses Re G_k. It would be more conservative to sum each incident term's modulus first; the new expression remains valid on the same box.

The exponent construction correctly coalesces repeated indices. At a diagonal i=j term, angle contributions cancel and log-magnitude contributions add. Reference angles and controlled voltage magnitudes have no retained state coordinate. Removing only proved exact-zero coefficients avoids dropping uncertain nonzero terms.

Original local load and its direct parameter slope enter the network power constant and the same affine coefficient before supports are taken. Thus the PV reactive load contribution remains present even when its reduced reactive equation is absent. It does not enter the state correction gradient. Actual slack P and every Q are recovered from balance; non-slack PG is the exact fixed policy value, justified by its retained active equation.

## Independent source/current proof

`source_audit.py` independently reads all4493 exact base/bus/gen/branch source literals and the exact policy. It constructs pi-circuit terminal currents from series current, charging and the source real tap. The pinned source has185 online branches and8 nonunity taps; its phase shifts are zero, which is explicitly checked in this independent audit. It then differentiates

\[
S=V\,\overline I,\qquad
dS=dV\,\overline I+V\,\overline{dI}
\]

directly in physical voltage coordinates. This computes21,358 complex nodal derivative entries without the author's exponential gradient accumulation. The resulting54 generators' active/reactive affine supports and signed correction supports give216 comparisons, all agreeing with the reported bounds to the precision of their35-digit serialization.

The independent calculation additionally rebuilds the generator enclosures using a **looser** cross majorant, phi1(h+u)<=exp(h+u), instead of calling the author's phi helper. All54 generators still pass their exact source P/Q limits. Selected independently computed Q upper enclosures are:

| Bus | Independent looser Q upper, MVAr | Original source Qmax, MVAr |
|---:|---:|---:|
|34|<23.911011065|24|
|36|<23.881122815|24|
|56|<14.938455545|15|
|77|<69.806301107|70|
|85|<22.994990687|23|

The bus85 upper margin remains greater than0.0050093 MVAr in this independent looser proof. These numbers are enclosure bounds, not extrema or new optimization results. Complete outward records are in `SOURCE_AUDIT.json`.

## Wrapper, input binding and acceptance gates

The wrapper captures source, controls, candidate, domain and dependency bytes before arithmetic. All four data hashes and seven predecessor code hashes must match the frozen contract. Every data object is parsed from its captured bytes. It verifies the exact full parameter dimensions/endpoints, freshly rebuilds the state proof and both physical-output calculations, and checks final byte equality before returning a result.

For each generator, it permits either complete old or complete new P/Q bound to pass. This disjunction is sound because each bound encloses the same root on the same tube, with identical source, control and parameter inputs. Generator coverage/order is checked. In this fixture all54 new bounds pass by themselves, so the disjunction is unnecessary for acceptance. Voltage, angle and branch bounds are freshly computed by the reviewed v1 routines and must all pass. Equation failure cannot be hidden by physical-bound success.

`wrapper_audit.py` passes15 focused checks both normally and under `python -O`. A private copied fixture creates actual A-to-B-to-A windows for all four data files: their live backing files contain invalid bytes while their parsing functions run, yet each parser receives the captured original A bytes and the accepted mathematical result remains identical. This is the intended immutable-snapshot behavior. Separate corrupt-capture and persistent-after-proof changes to each data file are rejected. Changed predecessor code, missing generator coverage, fresh equation failure and an unchanged-network physical-limit failure are also handled correctly. No author files are altered by these tests.

## Evidence and limitations

`SOURCE_AUDIT.json` contains the independent physical-current calculation and all54 looser generator proofs. `WRAPPER_AUDIT_normal.json` and `WRAPPER_AUDIT_optimized.json` record the binding/gate tests. Both fresh wrapper replays match the frozen mathematical result. `REVIEW_MANIFEST.json` binds this review's evidence.

No additional model assumption, tuning decision or physical constraint relaxation is needed for this successor. The result remains a local static certificate for one pinned benchmark contingency and policy. Standard Taylor, support-function and contraction arguments are used; this review makes no novelty claim.
