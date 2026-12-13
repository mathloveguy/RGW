# Strengthening the repair bound with terminal currents

## Reviewed result

For the conditional standard-PGLib118 repair model, the necessary total line-rating increase is now

\[
\boxed{\sum_e\Delta R_e\ge38.96140608357708\ldots\ \mathrm{MVA}.}
\]

The existing bus-76 generator's Qmax is fixed at 33 MVAr, exactly 10 MVAr above its source value. Only nonnegative shared RATE_A increases are otherwise permitted. Every other P/Q, voltage, angle and electrical parameter stays original. The number is an exact-rational necessary bound displayed approximately, not a feasible design, optimizer optimum or equipment recommendation.

This result already follows from outage 7 at zero additional bus-78 active injection and common demand multiplier 1.001. It is therefore necessary for the full rectangle and complete conditional panel. The certificate retains empty weighted-row lists for outages 50 and 184. Its 557 nonzero rows comprise 184 nodal bounds, 21 current bounds, 342 principal-PSD supports and 10 thermal supports. Separate review reconstructs every selected row and reproduces the exact result: `grid_theory/current_budget_review/REVIEW.md`.

## Why the additional rows are valid

Every physical AC state obeys

\[
|S_{e,k}|^2=B^2|V_k|^2|I_{e,k}|^2,
\]

where apparent power is in MVA, voltage/current are per unit, and the source base is \(B=100\) MVA. The voltage is at the actual bus terminal, not a transformer-internal terminal. With source-exact coefficients, \(I_{e,k}=aV_f+bV_t\), and

\[
|I_{e,k}|^2=|a|^2W_{ff}+|b|^2W_{tt}
+2\operatorname{Re}(a\overline b W_{ft}),
\qquad W_{ft}=V_f\overline{V_t}.
\]

Thus squared current is linear in voltage products. Resistance, reactance, charging, taps and source orientation are retained.

Let \(T=\sum_e\Delta R_e\) and choose the exact split \(U=61\) MVA. If \(T\le U\), nonnegative upgrades give \(0\le\Delta R_e\le U\), so

\[
(R_e+\Delta R_e)^2\le R_e^2+(2R_e+U)\Delta R_e.
\]

The positive original voltage minimum then implies the linear necessary row

\[
|I_{e,k}|^2\le
\frac{R_e^2+(2R_e+U)\Delta R_e}{B^2V_{k,\min}^2}.
\]

Rows at both ends accumulate against one shared branch variable. The checker combines these with source nodal, thermal and PSD inequalities using nonnegative exact weights. Exact minimization of the residual over the source voltage-product box yields a conditional bound \(T\ge L\). The summed coefficient on every shared upgrade is checked to be at most one.

If instead \(T>U\), the design already exceeds \(\min(L,U)\). Therefore the two cases prove the unconditional statement

\[
T\ge\min(L,U).
\]

Here \(L\approx38.96140608357708<61\). No global restriction to a 61-MVA budget is assumed. More generally, \(L>U\) proves the strict conclusion \(T>U\).

These current rows help because a PSD relaxation permits higher-rank voltage-product matrices, while a physical phasor produces a rank-one matrix. Apparent-power constraints in the relaxation need not enforce every current consequence as tightly as the original physics. The additional rows recover a valid implication without claiming relaxation exactness or a new physical law.

## Source and review

The source is standard `pglib_opf_case118_ieee.m`, PGLib commit `dc6be4b2f85ca0e776952ec22cbd4c22396ea5a3`, SHA256 `b1af0833849040c04babc3700631cff0d9afa66b79c5d3e13ae79bdf516cec78`. It is distinct from the PGLib118_API source used for the separate 529-MW added-capacity bound.

All controls may vary within the declared limits. Generator row 34 Qmax changes 23→33 MVAr; Qmin and both zero P limits remain original. The target rectangle is 0–20 MW of zero-Q injection at bus 78 and ±0.1% common original P/Q demand. Branch indices are zero-based. Ratings are ideal apparent-power limits at unchanged impedances.

The author audit checks 1,480 exact circuit identities, 1,480 power/current identities and 5,920 secant comparisons. Independent source parsing and circuit polarization reconstruct 1,110 terminal rows and 4,390 coefficients across all three outages, plus 2,220 power/current identities and 4,440 secant comparisons. Tapped branches and reversed orientations are covered. The weighted certificate and focused invalid-input checks pass separately, including optimized Python.

The untrusted search retained all 40 declared rounds; round 39 is the best accepted result. No optimality follows from that stopping rule.

## Reproduction and scope

```bash
python -m rgw_execution.grid_security.convex_cuts.current_uprate \
  --certificate rgw_execution/results/shared_thermal_uprate_current_v4/candidate_39.json \
  --output /tmp/rgw_current_budget_replay.json
```

| Artifact | SHA256 |
|---|---|
| Trusted extension | `b5ac5f46048e2568e663574a794ffbfa841fad2295748dbe98bb3f12d3d3f661` |
| Candidate 39 | `c3bea13f6fdae867be9d779a62bdfd32db426c023fb03147edca88de852cb4d0` |
| Exact proof 39 | `0d7f526bbdfaee7df9ebc79afea645bd51c15fa55b8b97b770ffdd30b0923636` |
| Independent review manifest | `d3b089be2870fe452d01b037a9c4f53c37d3750485e88c395ba46ad030c802e6` |

Two bounded follow-up diagnostics gave no immediate improvement: parent-derived individual upgrade caps and attempts to strengthen terminal-voltage minima at buses 15, 16 and 17. Their records remain under `results/derived_current_cap_pilot_v5/` and `results/current_voltage_bound_pilot_v5/`. These negative searches are not impossibility theorems about future methods.

A separately verified feasible design under the identical contract would provide the upper side of a model-optimum bracket. Neither side establishes real equipment, operational security, implementation or avoided emissions. The source/model techniques are established tools; this contribution is a specific exact certificate with independent AI review, not a methodological novelty claim or external expert approval.
