# A checked lower bound for a conditional grid repair

## Result and model

For the pinned standard PGLib118 benchmark, increase the existing bus-76 generator's Qmax from 23 to 33 MVAr. Permit only nonnegative increases in branch RATE_A as further changes, shared across scenarios and both ends of each source branch. Any design satisfying outages 7, 50, 184 throughout the declared operating rectangle must have

\[
\boxed{\sum_e\Delta R_e\ge33.35256149730284\ldots\ \mathrm{MVA}.}
\]

The exact rational value is in `results/shared_thermal_uprate_with_Q76_v2/proof_41.json`. A separate reviewer reconstructed the source change, weighted inequalities and objective coefficients and reproduced it exactly: `grid_validation/shared_uprate_q76_review/REVIEW.md`.

The objective sums an ideal apparent-power rating increase once per physical source branch. It is not money, an achieved design, additional renewable output, or a global optimum. No feasible upper design is yet established under this changed model.

Input: standard `pglib_opf_case118_ieee.m`, PGLib commit `dc6be4b2f85ca0e776952ec22cbd4c22396ea5a3`, SHA256 `b1af0833849040c04babc3700631cff0d9afa66b79c5d3e13ae79bdf516cec78`.

Outage indices are zero-based source rows. The rectangle is bus-78 active injection 0..20 MW with zero added Q, and a common multiplier 0.999..1.001 on every original P/Q demand. The sole nonthermal source edit is generator row 34, column 3, Qmax 23→33 MVAr; Qmin −8 and both P limits 0 remain original. All other generation, voltage, angle, electrical and topology parameters are unchanged except each declared single outage. Upgrading a rating does not change impedance or establish physical equipment capability.

The lower bound allows arbitrary original controls in each scenario. It does not rely on failure of the fixed-policy proposal. It uses one contained point, injection 0 and demand multiplier 1.001, in each of the three outages. Every full-rectangle design must solve those points.

## Exact argument

Let \(x_s\) collect real voltage products in scenario \(s\). Every AC solution induces such products. Exact source current equations express terminal powers linearly in them. Source voltage and angle limits give a conservative rational box \(\ell_s\le x_s\le u_s\).

The certificate uses necessary nodal P/Q inequalities, thermal support inequalities and PSD supports of voltage-product principal matrices. The latter are valid for every phasor vector; no exactness claim about the convex relaxation is required. A thermal support uses a rational direction with squared norm at most 1 and has right side \((R_e+\Delta R_e)/100\), since the source base is 100 MVA.

Nonnegative exact row weights yield

\[
r_s^T x_s\le b_s+\sum_e\rho_{s,e}\Delta R_e.
\]

All coefficients are rebuilt from source tokens and semantic row tags. The exact box minimum is

\[
m_s=\sum_{j:r_{s,j}\ge0}r_{s,j}\ell_{s,j}
 +\sum_{j:r_{s,j}<0}r_{s,j}u_{s,j}.
\]

The checker proves that each shared coefficient \(\rho_e=\sum_s\rho_{s,e}\) is between 0 and 1. Therefore

\[
\sum_s(m_s-b_s)\le\sum_e\rho_e\Delta R_e\le\sum_e\Delta R_e.
\]

The exact left side is the displayed lower bound. A rounded numerical dual need not satisfy exact stationarity: the residual is retained and minimized over the exact box. Floating convergence or small residuals never constitute proof.

## What carries the bound

The candidate has 649 weighted rows. Outage 7 contributes approximately 33.35256149817304 MVA. Outage 50 contributes approximately −8.70×10⁻¹⁰ MVA. Outage 184 contributes 0 through an empty row list. The small negative contribution is retained; it is not favorably truncated. This proves a necessary total bound without proving sufficiency of the bus-76 change.

Eleven shared-rating coefficients are nonzero. The following are descriptive values; the proof retains exact fractions.

| Source row | End buses | Shared coefficient |
|---:|---|---:|
| 2 | 4–5 | 0.007339516 |
| 20 | 15–17 | 1 |
| 21 | 16–17 | 1 |
| 30 | 23–25 | 0.002535706 |
| 65 | 42–49 | 0.476352788 |
| 95 | 38–65 | 0.091514750 |
| 105 | 49–69 | 0.004126471 |
| 107 | 69–70 | 0.003141400 |
| 115 | 69–75 | 0.000673025 |
| 122 | 77–80 | 0.000861965 |
| 154 | 94–100 | 0.000200366 |

These are certificate weights, not recommended upgrade locations or economic values. In particular, the theorem does not say that changing only rows 20 and 21 is sufficient.

## Comparison and failed constructive attempt

The separate `results/zero_uprate_transport_comparison_v1/` packet gives exact active-transport witnesses with zero upgrades at all four corners of all three rectangles. Its checker verifies 1,416 nodal balances, 1,416 generator bounds and 2,232 branch bounds. Nonnegative bilinear interpolation proves transport feasibility throughout each rectangle: the bounds are convex and the demands/injection affine. Nonnegative upgrades make the relaxation optimum exactly zero.

This comparison drops Q, voltage, angle, losses and original Pmin. The Qmax change is irrelevant to it. It is not an AC certificate. Its usefulness is to exhibit the practical distinction: a transport-feasible plan can still omit a provably necessary electrical upgrade. The comparison has been submitted for independent review; that status is separate from the reviewed 33.35 MVA theorem.

The first constructive attempt used source Qmax 33 with extra inward proposal bands of 5% of each V/Q interval. It returned an infeasible point, maximum native residual 0.0239564691, and did not qualify for proof. Subsequent exact regional analysis shows those tightened proposal bands are inconsistent for outage 184 even with unlimited line ratings and relaxed angle limits. This diagnoses a proposal restriction, not impossibility of the underlying Qmax 33 model. A separately declared successor reduces the proposal-only V/Q margins while retaining the same physical source, parameter rectangle and upgrade objective. The first failed attempt remains intact.

## Evidence and reproduction

The lower-bound search retained 43 cutting rounds. Round 41 was the best checked result; round 42 reached its 60-second LP limit. No optimizer-optimality claim follows.

Independent review reconstructed 649 rows, 1,416 nodal/control comparisons, 1,914 hard-box coordinates, 451 exact principal identities and 556 rating-dependency checks. All eleven shared coefficients passed, with maximum exactly 1. Eighteen focused input/binding cases passed in ordinary and optimized Python.

| Artifact | SHA256 |
|---|---|
| Candidate 41 | `ba378531ad98ecf6099459d302064a333322204d95d5b474b163de716ce405f1` |
| Exact proof 41 | `7688ebfa907b76921cf373a0da37312a86d630ca303d89251d9e481fdeb57709` |
| Independent review manifest | `d56e86a43fce63369ef75d6ed41b66f9feac11e1a0a842bdbccc2fd4ad2dbf21` |

Replay requires no optimization:

```bash
python -m rgw_execution.grid_security.convex_cuts.verify_uprate_q76 \
  --certificate rgw_execution/results/shared_thermal_uprate_with_Q76_v2/candidate_41.json \
  --output /tmp/rgw_uprate_replay.json
python -m rgw_execution.grid_security.convex_cuts.transport_comparison \
  --certificate rgw_execution/results/zero_uprate_transport_comparison_v1/certificate.json \
  --output /tmp/rgw_transport_replay.json
```

The next meaningful result is an independently proved upper design under the same physical contract, or a stronger obstruction to that contract. These are historical static benchmark results. Expert engineering review, operating-grid adoption and measured climate effects remain unestablished.
