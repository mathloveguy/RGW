# Full independent-demand feasibility for one fixed outage policy

## Established calculation and review state

The source-exact replay passes AC equations and every source physical limit over the full declared **100-parameter domain** for **outage7**. Separate reviews of the affine equation kernel and this generator-output successor are pending at this edition. This is one contingency; the original178-scenario common-demand panel remains a different result.

The domain comprises output u in[0,20] MW at bus78, with zero reactive injection, and99 simultaneous independent demand multipliers. At every original nonzero-load bus j,

\[
(P_{d,j},Q_{d,j})=(P^0_{d,j},Q^0_{d,j})(1+\delta_j),\qquad
\delta_j\in[-1/1000,1/1000].
\]

Each bus's P and Q share a multiplier. Different buses vary independently. The separate bus78 injection is never demand-scaled. Signed source reactive demands are retained. These are deterministic ranges, without a probability or calibrated forecast interpretation.

The physical source is the previously declared simple repair: existing bus76 Qmax23→33 MVAr, branch20 (15–17) RATE_A151→205.8 MVA, and branch21 (16–17) RATE_A158→163.4 MVA. Every other rating and physical limit remains original. The per-outage policy differs from its prior common-demand policy only by lowering fixed bus92 voltage from1.04891388127078 to1.04841388127078 pu. All other numeric PG/VG controls remain fixed.

The existing affine candidate has181 state coordinates,100 predictor columns and296 sparse exponential terms. Its equation proof has weighted contraction below0.961547 and a strictly positive minimum self-map margin exceeding5.1184e-12. The successor replays that same equation proof from captured source/control/domain/candidate bytes. It changes no center, predictor, inverse, radius or parameter endpoint.

All118 voltage bounds,54 generator P/Q bounds and185 active branches' both-end apparent-power and angle bounds pass. Fixed-zero active generation is retained as an equality. Uniform contraction gives one continuous selected static root across the parameter cube, unique within the declared affine tube. It does not prove global AC uniqueness, transitions between operating policies, dynamic stability or other contingencies.

## What changed in the proof

The earlier physical-output calculation summed the magnitudes of incident circuit terms before accounting for their signed first derivatives. Five generator-Q upper enclosures overlapped their limits even though the equation proof passed. The new calculation combines those derivatives before taking correction-box supports. It then bounds the remaining nonlinear variation explicitly.

| Generator bus | Old Q upper enclosure, approximate MVAr | New Q upper enclosure, approximate MVAr | Source Qmax, MVAr |
|---:|---:|---:|---:|
|34|24.0431|23.9110110648|24|
|36|24.0046|23.8811228149|24|
|56|15.0635|14.9384555446|15|
|77|70.0105|69.8063010760|70|
|85|23.0649|22.9949906864|23|

The table displays rounded values; acceptance uses the outward Arb bounds in the machine-readable proof. The full Q92 enclosure under the changed policy is approximately[6.18805820,6.49669912] MVAr, below its9-MVAr upper limit. All54 generators pass the new bound by itself; the wrapper's permitted combination with the previous valid bound is not needed for this case.

The improvement is analytical. There was no new numerical root proposal, optimizer call, radius search, control change or physical-limit relaxation in this successor. The previous failed additive state-box attempt and the five inconclusive affine-v1 generator bounds remain preserved.

## Bound and proof

Let a source-exact complex generator network power be

\[
P(w)=\sum_m d_m e^{E_mw},\qquad w=Xt+e,
\quad t\in[-1,1]^p,\quad |e_k|\le r_k.
\]

For each term let z=E_mXt and y=E_me. Use the already computed supports |z|≤rho, Re z≤h, |y|≤c and Re y≤u. Form the complete complex correction gradient

\[
G_k=\sum_m d_m E_{mk}
\]

before taking any absolute value. The power decomposes exactly as

\[
P(Xt+e)=P(0)+DP(0)Xt+G e+R_t+R_e.
\]

The ordinary exponential Taylor remainder gives |R_t|≤sum_m |d_m|rho_m² exp(h_m)/2. For the correction part,

\[
e^{z+y}-e^z-y
=y\int_0^1(e^{z+s y}-1)\,ds,
\]

so

\[
|R_e|\le\sum_m |d_m|c_m(\rho_m+c_m)
\phi_1(h_m+u_m),
\qquad \phi_1(a)=\int_0^1e^{sa}\,ds.
\]

The imaginary component of the linear correction has support sum_k |Im G_k|r_k. The real component uses Re G_k. These supports preserve the cancellation lost by separately bounding each incident term. The stated remainder still covers every point in the same correction box.

Original local demand is added to the constant term. Its direct uncertainty slope is added to the same parameter's affine coefficient before the parameter support is taken. In particular, the PV-bus reactive demand term remains present even though it is absent from the reduced reactive mismatch. Slack P and all Q are recovered from balance. Other PG is exactly the fixed policy value, enforced by the retained active equation.

The contraction theorem supplies a root in the tube for every parameter. The physical bounds hold for every state in that tube and therefore for that root. No sampling or optimizer status enters this implication. Standard contraction and Taylor remainder arguments are used; no mathematical novelty is claimed.

## Reproduction and bindings

Run python -m rgw_execution.grid_security.independent_generator_bounds_v2.run --output A_NEW_PROOF_PATH.json from the restored workspace with the existing pinned dependencies. The program refuses to replace a proof file. It checks the four fixed input hashes and seven predecessor code hashes, parses all data from immutable captured bytes, recomputes equations and both physical enclosures, and checks byte equality again before reporting.

Core bound: bounds.py, SHA2569f8f241a04089009aec9af5338bda18463e62d34f1bca8908d73d84bad749438.

Wrapper: run.py, SHA25678612cb99bb3c4aed23716f280bbd3c655b96c2bf298f370181d7c6c0ae445fa.

Proof: results/independent_generator_bounds_v2/PROOF.json, SHA2568b9b0afd7f425ec6e3a04e47069a68c9285292545df0f5580922acb676086d70.

Frozen core manifest: results/independent_generator_bounds_v2/MANIFEST.json, SHA25650d3e2dbe665d42e5d7e9536e44ad09bebe26233c125f4024ac6665684c3a0d4. This later explanatory file is a separate edition and does not rewrite that core manifest.

The source is a historical benchmark with ideal static limits. This certificate does not establish actual equipment feasibility, complete operational N−1 security, investment cost, an optimum, an interconnection approval or an emissions effect. Its practical value must be tested through external reproduction and a decision that needs this particular model and uncertainty coverage.
