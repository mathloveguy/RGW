# Independent review: one continuous outage-7 static branch

**Passed.** The separate enlarged-parent certificate proves that all four previously certified outage-7 cell roots equal the original whole-rectangle parent root at every applicable parameter. Consequently one selected static AC branch satisfies the conditional design's source limits throughout the full rectangle. The same fixed controls, source coefficients, capability/rating changes and parameter domain are retained.

The earlier v4 union-only certificate and its failed sufficient containments remain unchanged. This new packet supplies the stronger root-identity and continuity result. It does not retroactively assert that the old containment test passed.

## Exact geometric check

The parent has affine center `p(ξ)` and correction box `[-r,r]`, with two normalized parameters. Each cell has its own affine center and correction box. I independently evaluated the four physical parameter corners and both correction endpoints for every child coordinate, then mapped those physical parameters into the parent's normalization. This gives **5,792 exact rational endpoint checks**, equivalent to 724 complete child-coordinate maxima.

All four child boxes and the old parent box fit into the enlarged parent box. The required radii agree exactly with the frozen proof. Each of the 181 exported radii is the smallest binary64 value at least as large as its independently computed rational requirement: the preceding representable value is smaller than the requirement. Every binary64 input is treated as its exact rational value.

Only state coordinate 121 changes. Independent source bus-type indexing identifies it as **log-voltage at bus 9**. Its correction radius is multiplied by exactly

\[
\frac{7737141375008641}{7737125245533627}
\approx1.0000020846857847<1.000003.
\]

This is an increase of about 2.085 parts per million in one proof radius. It changes no commanded voltage, source voltage bound, physical component, or operating range. Parent center, predictor, and preconditioner are identical. The source and controls retain their frozen hashes.

## Why containment establishes identity

For a fixed parameter, both the old parent root and every applicable child root lie in the same convex enlarged tube. The common AC function is identical because source, bus ordering, controls and physical parameter meanings are identical. With the unchanged parent preconditioner `B`, the outward interval kernel proves

\[
\sup_{x\text{ in the enlarged tube}}
\left\|D^{-1}(I-BF_x(x,\xi))D\right\|_\infty
\le\kappa<1,
\]

where `D` is the diagonal matrix of enlarged positive correction radii. The integral mean-value formula therefore makes `x ↦ x−BF(x,ξ)` contractive between any two points in this convex box. Any two AC zeros there are fixed points, so their weighted distance is at most `κ` times itself and must be zero.

This argument does not require the child preconditioners to equal the parent preconditioner. Each child proof establishes an AC zero; the common enlarged parent derivative bound supplies uniqueness. It also does not infer equality merely from overlap of boxes.

The original parent, enlarged parent, and four child equation proofs were freshly replayed at 256 bits in this review's own output directory. Their mathematical outputs match the frozen packet exactly. The parent and enlarged-parent contraction bounds are approximately 0.5086489597834827, strictly below one. All four child proofs also pass every modeled physical limit.

The broad parent/enlarged-tube physical enclosures remain inconclusive. This does not obstruct the argument: for any parameter, the exact closed cell cover supplies a child root with certified physical inequalities; identity transfers those inequalities to the common parent root. No claim is made that every off-root point of the enlarged box is physically feasible.

## Continuity and its scope

After subtracting the affine predictor, the enlarged fixed-point map acts on one fixed compact correction box. It is jointly continuous in state and parameters, maps that box into itself, and has a uniform contraction factor below one. The usual fixed-point comparison inequality bounds the distance between roots at two parameter values by the change in the map divided by `1−κ`. Joint continuity on the compact domain therefore gives continuity of the selected root.

This holds within the same outage-7 model over bus-78 zero-reactive output 0–20 MW and common original P/Q demand fraction −0.001–+0.001, with one fixed PG/VG policy. It establishes neither global uniqueness of all AC roots nor dynamical stability, response time, ramp feasibility, or a transition between contingencies. The conditional engineering contract still includes bus-76 Qmax 33 MVAr and the previously reviewed common rating increases.

## Input binding and regression checks

The checker captures each source, control, parent/cell box and NPZ before nested replay. It compares every nested proof's reported input hashes with those captured bytes and checks the captured implementation dependencies and final input bytes. I verified this closure against the frozen packet and independently ran a real nested ABA probe: the expanded inner proof successfully consumed a byte-different NPZ and returned to the original bytes, but the outer identity checker rejected the mismatched consumed hash. The mathematical arrays were identical, so this specifically exercises provenance binding rather than numerical failure.

I also replayed the old insufficient-radius inclusion test, which still rejects. The author’s separate ten finite/type/geometry regressions remain frozen. No source limit is loosened as a fallback, no optimizer runs, and no author artifact is changed.

- Frozen author manifest: `b288002c4cc7a1378273d6285796c9a1c8940b4d7b91ed5301d4244ccc421562`.
- Checker: `663fae96dedad3b4ccacf63b2c75ee3713e72a5fa937be38031fd67f045b5955`.
- Independent arithmetic, replay and binding evidence: `audit_results.json`.
- Full matched replay: `matched_replay/PROOF.json`.

The proof uses standard exact affine containment and uniform contraction arguments. No novelty, equipment, current-grid, or emissions outcome is asserted.
