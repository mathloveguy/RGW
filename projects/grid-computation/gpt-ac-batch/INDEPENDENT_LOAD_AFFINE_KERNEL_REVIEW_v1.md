# Independent review: the100-coordinate affine equation certificate

**Passed for the frozen v1 claims.** The source-exact certificate establishes, for every simultaneous parameter vector in the declared100-coordinate box, an AC equation root unique within its affine tube. The selected root is continuous in those parameters. The v1 physical bounds remain inconclusive only at generator-Q upper limits for buses34,36,56,77 and85; they do not prove violations at those buses or full-domain physical feasibility.

This review covers the affine equation/domain/output kernel in the frozen theory packet. A later generator-output tightening is a separate packet and is not approved by this report.

## Exact source, controls and quantifiers

The source is the simple repaired standard PGLib118 outage7 case, SHA256 `fc7c31bedefed1ffb62e0ab1bb09e6ba488f4e4daa0147784e4e5155af1c5e42`. Relative to the original source it changes only branch7 status, Qmax at generator row34/bus76 to33 MVAr, and RATE_A rows20/21 to205.8/163.4 MVA. Original demand, shunts, all other limits and every AC circuit coefficient are retained.

The one new control change is exact: row42/bus92 VG decreases by `1/2000 pu`, from1.04891388127078 to1.04841388127078. All PG commands and other VG commands are unchanged. This does not relax bus92's9 MVAr capability limit. The control hash is `9ac22fa900aba35d689112d726bf5562143974620210ddaf01d9be7ebdc027a6`.

The first normalized parameter covers added zero-Q output at bus78 from0 to20 MW. The remaining99 independently cover every original nonzero demand pair with factors from0.999 to1.001. At each bus the same factor scales original P and Q. Added output is separate and unscaled. All45 PV load buses and54 PQ load buses are retained in source order. This is a deterministic Cartesian domain, not a probability model.

The root may depend on all100 parameters simultaneously. This is not a collection of separate one-coordinate tests. The conclusion covers outage7 and this fixed policy only; it does not extend the other177 panel scenarios to independent demand uncertainty.

## Why the scalar remainder bounds are valid

For a source exponential with predictor argument `z=E_m X t`, the kernel bounds its complex modulus by `rho_m=Σ|Z_mj|` and real part by `h_m=Σ|Re Z_mj|`. These supports contain every vector in the full parameter box. The integral remainder identity gives

\[
|e^z-1-z|\le\tfrac12\rho_m^2 e^{h_m}.
\]

The center residual includes both the actual preconditioned base residual and **every entry of `BJ0X+BC`**, combined with signs before taking row supports. No numerical inverse or tangent identity is assumed exact.

For correction vectors bounded componentwise by r, the kernel uses separate real and imaginary exponent supports u and v, hence `c=sqrt(u²+v²)`. This contains the true complex correction argument even when real and imaginary components are correlated. The integral first-derivative identity bounds

\[
|e^{Z_mt+E_mh}-1|
\le(\rho_m+c_m)\phi_1(h_m+u_m).
\]

Multiplying by the uniform action bound `|E_m d|≤c_m` for weighted-unit d gives the stated row derivative majorant. Adding the actual inverse defect `I−BJ0` yields a bound on the preconditioned map's full weighted operator norm. Positive radii, strict self-map margins and maximum contraction below1 imply a fixed point in every tube. The contraction bound implies B is nonsingular, so each fixed point is an equation zero. Uniform contraction and continuous parameter dependence give a continuous selected static root, with uniqueness confined to that tube.

This construction stores an181-by100 predictor and sparse exponential supports. It does not require a100-by100 family of quadratic parameter coefficients or enumeration of parameter corners. These are standard sufficient contraction and Taylor bounds; the review makes no novelty or optimality claim.

## Physical-output accounting

The v1 output bound retains signed affine network coefficients and adds actual local demand in the **same parameter coordinate before taking supports**. Bus92's direct Q coefficient is exactly0.01 MVAr in its normalized load coordinate. It is not omitted because PV92 has no reduced reactive equation, and it is not added a second time as an unrelated interval.

The output remainder separately covers predictor nonlinearity and correction-box variation. Its correction estimate `exp(h) c phi1(u)` follows from the difference of two exponentials. For complex branch power, the radial cross-term and squared linear-support bound enclose the affine magnitude; the remainder is then added. Both external branch terminals retain tap, charging and source RATE_A conventions. Angle supports combine the two buses' predictor coefficients before taking absolute values.

Non-slack PG remains its exact command at an equation root. Actual slack P and every generator Q are recovered using the physical load. Exact-zero PG commands remain exact, avoiding artificial failures from floating reconstruction.

## Independent verification

The256-bit replay matches the frozen proof's mathematical fields exactly. It retains maximum contraction below **0.961547** and minimum self-map margin above **5.1184e-12**. All voltage, branch thermal/angle and active-generation bounds pass. The five named Q enclosures overlap their upper limits; the certified-violation list is empty.

The review independently checked all154 reduced forcing entries and all5,400 recorded direct-Q affine entries against exact source fractions. It independently reconstructed circuit currents from literal pi parameters, without using the author's exponential representation. Five fixed parameter/correction probes checked905 center-residual rows,905 derivative-action rows,270 generator-Q ranges, five slack-P ranges,1,850 branch-terminal power ranges and925 angle ranges. These probes corroborate source/coefficient implementation; the uniform proof comes from the outward inequalities, not from sampling.

Twelve focused guard checks pass. They include missing/reordered load axes, an unmodeled separate Q axis, a wrong source hash, nonfinite/complex/missing-axis predictors, a zero correction radius, and two meaningful equation negatives. A zero preconditioner cannot certify equations. Perturbing one predictor entry retains a linear defect above0.009 and correctly fails the equation certificate.

An all-four-input A→B→A probe confirms source, control, domain and NPZ parsing uses captured immutable buffers: no transient live input read occurs, and the original result remains exactly bound to its original bytes. A persistent domain mutation rejects. The audit captures the frozen implementation dependencies and checks them unchanged before accepting the replay.

## Evidence and boundaries

The author manifest is `ac684c2f6f202ae131610ba305b58a68af835c2d7cfebd6e7afd79a5c015bdc4`. The kernel is `fd4229c1d4aa2e99a652412e8f0579ae66cde51709c0328765d9f8560817dfdc`; the verifier is `489f894d725896c764ce433c627c1b1ec1194103ead095a0744159176ef5f45d`.

This directory contains `audit_results.json` and the fresh `replay.json`; the parent directory contains `audit_affine.py` and the independent mathematical derivation `AFFINE_PREDICTOR_MATH.md`. No author file, source, control, predictor or radius was changed, and no optimizer or new power-flow solve was run.

The earlier adverse point used a different, unchanged VG92 policy and remains valid. The original common-demand theorem remains unchanged. Neither this v1 proof nor its failed additive-box predecessor establishes global AC infeasibility, global root uniqueness, switching behavior, dynamics, operating-grid applicability or emissions effects.
