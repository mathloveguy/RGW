# A verified two-line rating design

The full conditional static panel passes a fresh 256-bit replay under an explicit design with only three changes to the original engineering limits:

| Original source location | Original limit | Conditional limit | Increase |
| --- | ---: | ---: | ---: |
| Generator row 34, bus 76, Qmax | 23 MVAr | 33 MVAr | 10 MVAr |
| Branch row 20, buses 15–17, RATE_A | 151 MVA | 205.8 MVA | 54.8 MVA |
| Branch row 21, buses 16–17, RATE_A | 158 MVA | 163.4 MVA | 5.4 MVA |

Rows are zero-based. The rating increases sum to exactly **301/5 = 60.2 MVA**. Every other RATE_A entry is restored to its original source token. All impedances, transformer data, shunts, P bounds, Qmin bounds, other Qmax bounds, voltage bounds, angle bounds and original source load values remain unchanged. Each outage source additionally sets only its declared branch-status entry to zero.

## What the proof establishes

There are 178 declared scenarios: the base network and every one of the 177 connected single-branch removals. The nine removals that create islands remain explicitly excluded. In every declared scenario, for every pair of independent parameter values in the same closed rectangle,

- a zero-Q source at original PQ bus 78 supplies between 0 and 20 MW; and
- every original P and Q demand is multiplied by a common factor between 0.999 and 1.001,

at least one static AC solution satisfies the fixed contingency-specific PG/VG policy and all conditional source limits. The exact source equations and the full original finite engineering limits are used, with only the three changes listed above.

The unchanged full-panel checker freshly replays the 175 original positive cases. Those original roots remain feasible after the nonnegative rating increases and the Qmax enlargement. For the three originally impossible outages, it freshly proves six regions: four closed cells whose union is exactly the full rectangle for outage 7, and one whole-rectangle proof each for outages 50 and 184. All six proofs pass. This is a full-domain existence statement, not a statement that all cells select one continuous root branch. The earlier failed parent-tube containments remain preserved in v4.

## Comparison with the tighter v4 design

The independently reviewed v4 design has a smaller exact rating sum of 60.112019827 MVA, including 184 very small positive rating increments. That result remains intact. This new design increases the two main increments to simple decimal values and removes all other increments. It is therefore not a componentwise enlargement of v4. The six fresh proofs are necessary to recheck the restored original ratings.

The new total exceeds the v4 total by exactly **87980173/1000000000 = 0.087980173 MVA**. No optimization or numerical proposal is rerun. All six candidate NPZ files are byte-identical to v4, and every numeric PG/VG control is identical. Only source-bound hashes and descriptive provenance fields are updated.

An additional exact comparison checks 14,613 original-versus-conditional numeric tokens and confirms exactly four changed entries per outage source: its branch status and the three engineering-limit changes. The equation-proof fields, voltage and generator enclosures, and every branch flow and angle enclosure are identical to the corresponding v4 reports. Only the thermal margins change. All remaining original branch ratings pass the fresh proof.

## Files and reproduction

- `PLAN.json` records the design and verification protocol before replay.
- `UPGRADES.json` lists all 186 rating rows, with exactly two nonzero increments.
- `CONDITIONAL_PANEL_MANIFEST.json` binds the original inputs, conditional sources, exact fixed controls, candidate arrays and closed-region coverage.
- `fresh_panel_replay/REPORT.json` records `conditional_static_panel_verified`, 175 preserved positive scenarios, three new contingencies and six new proof regions.
- `SOURCE_AND_PROOF_COMPARISON.json` records the exact source/control/candidate comparison and unchanged rigorous enclosures.
- `FROZEN_SIMPLE_DESIGN_MANIFEST.json` binds this completed successor packet. Its parent v4 packet remains immutable.

From the workspace root, the replay command is:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m rgw_execution.grid_baseline.capability_rating_v4.verify_conditional_panel --manifest rgw_execution/grid_baseline/capability_rating_simple_v5/CONDITIONAL_PANEL_MANIFEST.json --output /tmp/rgw_simple_panel_replay
```

This workspace command requires the frozen original positive inputs and checker dependencies referenced in the manifest. A separate portable packaging step must repair and bind those paths before claiming extraction independence.

## Scope and retained failures

This is a conditional historical benchmark with ideal rating and existing-generator reactive-capability changes. It is not equipment selection, a cost estimate, an optimal investment design, a claim about the current physical grid or a measured climate benefit. Different contingencies may use different fixed post-correction policies. Transition feasibility, response time, ramps, dynamics, generator outages and islanded operation are not covered, so comprehensive operational N−1 security is not claimed.

The underlying v2 optimizer still failed its declared 1e-7 residual gate with a residual of 7.159598681139023e-7. Its status is not upgraded. v3 and later successors use that iterate only as an untrusted proposal; acceptance comes from the fresh source-exact interval certificates. The original unmodified panel remains subject to its separately reviewed infeasibility classification. This positive conditional wrapper does not re-prove those negative certificates.
