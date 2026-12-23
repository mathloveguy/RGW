# R21 · Which homes need smaller heat-pump allowances?

**Four of the 1,485 pairs work.** Start with a separate 1,000 W allowance at each of the 55 homes. At 09:28, switching off the pumps at LOAD35 and LOAD37 suffices even if every other pump varies independently. The other successful pairs are 23 and 35, 35 and 36, and 36 and 37. No single home suffices. All four pairs are on phase B.

A third adjustable home lets the feeder retain more independent capacity. At the critical minute give **LOAD35 zero, LOAD37 488 W and LOAD53 823 W**. Leave all other caps at 1,000 W. The sum is **53,311 W**, within 5 W of the largest achievable sum. For the other 1,439 minutes no reductions are required.

| Rule at 09:28 | Reduction that cannot suffice | Verified reduction | Sum of verified caps |
|---|---:|---:|---:|
| Same cap for all homes | 9,509.5 W | 9,515 W | 45,485 W |
| At most two homes restricted | 1,922 W | 1,928 W | 53,072 W |
| Any number restricted | 1,684 W | 1,689 W | 53,311 W |

The equal-cap row follows from [827.0 W passing and 827.1 W failing](OCHRE_ADDITIONAL.md). The two-home example sets LOAD35 to zero and LOAD37 to 72 W. Using three homes restores 7,826 W relative to the verified equal-cap choice. That concentrates restrictions on particular customers. The comparison assigns no cost to doing so. An [aggregate limit alone](OCHRE_COINCIDENCE.md) needs to protect against concentrated dispatch and gives a much smaller guarantee.

## What the guarantee covers

Keep the original IEEE one-minute background loads, labeled pump curves, 0.84 rated pump power factor, 1.05 pu source and 0.95–1.10 pu band. A cap is an electrical draw at rated voltage. Each pump may draw **any fraction** of its cap, including zero. The sum of caps measures how much independent choice remains. It is neither a required simultaneous dispatch nor an estimate of energy served.

For each successful set the [checker](ochre_relief.py) encloses the high-voltage solution from zero load and checks all 2,718 bus phases. It uses the [continuous voltage bounds](OCHRE_SINGLE.md#how-the-continuous-check-works), screening the full box first and testing the remaining rows in two groups. Numerical multipliers guide the search. Integer bounds decide whether each group passes.

## Why no allocation can retain another 5 W

Two voltage constraints matter. LOAD35 connects at 639B and LOAD53 at 899B. The reductions most helpful to one can leave the other below its floor. The following argument checks every possible allocation without assuming a worst corner.

1. Let the cap at home i be 1,000(1 − rᵢ) W, with 0 ≤ rᵢ ≤ 1. The cost in kW is the sum of the rᵢ. Pick a trial vector p with entries in [0, 1,000]. Whatever the caps, the dispatch pᵢ(1 − rᵢ) is allowed. The checker uses one trial per bus. Both start with A and B at 1,000 W and C off. The 639B trial changes homes 49, 52, 54 and 55 to 886, 422, 977 and 502 W. The 899B trial changes 25, 29, 30 and 31 to 670, 493, 929 and 617 W.
2. At fixed voltage the injected current is affine in the pump draw. Hold the voltage box and the network equality multipliers fixed. Each local support at an intermediate draw is at most the weighted average of supports at pᵢ and zero. Thus an upper bound for a voltage coordinate is the full-trial support plus a sum of single-site changes times rᵢ. The [integer kernel](voltvar_support.cpp) adds the same rounding allowance at both endpoints and rounds the final sum up. The existing per-vertex padding covers coordinate rounding at each endpoint separately. Interpolate these padded bounds at the **same true voltage**, so their convex combination still contains the exact intermediate current. No rounded intermediate vertex is used. Each change includes one extra output unit (8 × 10⁻¹³ pu) to cover subtracting the rounded baseline.
3. Maximize any such bound under the budget by taking the largest positive changes first, with a fraction of the last one. Apply this to both signs of every port coordinate. Intersect with the preceding box and repeat. Each pass keeps every solution for the allowed reductions.
4. If the imaginary magnitude is at most Y and the real part is positive, reaching 0.95 pu requires a real part of at least √(0.95² − Y²). Round this requirement down. Subtract it from the affine upper bound for the real part. Both resulting margins must be nonnegative, even though the two dispatches differ. Weight them by 0.5904 and 0.4096. At a 1,684 W budget the weighted upper bound is below −0.00000095 pu, so at least one trial fails.
5. For the pair test, use the unmodified A and B pattern with a 2,000 W budget. Evaluate the 639B bound with each proposed pair completely off. Only four pairs survive. Any partial restriction on the same two homes still allows that off state. For the survivors, the 899B trial alone rules out all allocations with at most 1,922 W removed. Direct continuous checks establish sufficiency at the settings in the table.

## Reproduce

Use the [IEEE v2 archive and dependencies](VOLTVAR_GLOBAL.md#reproduce). From the repository root run

~~~sh
python3 projects/grid-envelopes/ochre_relief.py "$IEEE" --day
~~~

Omit `--day` to check only the critical minute. The contraction bound there is 0.142001. The unresolved gaps are 6 W with two adjustable homes and 5 W without a count limit. AI calculations on 23 December 2026. A second AI reviewed the affine bound and budget argument. No human engineering review. This synthetic day does not establish acceptable comfort, fairness, equipment cycling, actual response, or emissions reductions. Test measured coincidence, dispatch duration and rebound before using the result for control.
