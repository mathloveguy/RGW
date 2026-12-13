# What does it cost to get a checked grid result?

The [separate AC grid studies](gpt-ac-batch/) include the [178-scenario review](gpt-ac-batch/INDEPENDENT_LOAD_PANEL_178_REVIEW_v2.md), benchmark results and software comparisons.

**R3 · Extra prediction steps can reduce total time.** On the [R1 synthetic workload](../grid-envelopes/cases.csv), six floating-point iterations require 24 precise retries across 53 distinct corners. Ten iterations require one. The full-output methods reproduce all 14 verdicts, displayed voltage bounds and violating witnesses, including the unresolved equality. Applying the [one-corner theorem](../grid-envelopes/FRONTIER.md) cuts median time from 7.54 to 3.34 ms on this machine.

## Why include retries?

[Hunkemöller et al., §§VII-B–C, Table I, v1](https://arxiv.org/html/2611.03012v1#S7) report a fast GPU method with about 90% convergence on case2869pegase at their chosen setting. Its 0.155 ms per contingency already exceeds the optimized 80-core CPU baseline's 0.126 ms. Adding retries to that GPU time cannot by itself reverse the ordering. A direct full-coverage comparison would require the failed cases and recovery costs for both methods.

On case1354pegase the GPU time is 0.092 versus 0.203 ms. That leaves only (0.203 − 0.092) × 1,430 = **158.73 ms** for extra non-overlapping work across the batch before the two times tie. This is a budget derived from rounded solve times. The paper excludes one-time setup, and the 90% figure belongs to the other grid. [LightSim2Grid](https://lightsim2grid.readthedocs.io/en/latest/solvers.html) also documents fallback to full factorization when refactorization fails.

## Local comparison

We used the repository's own verifier to measure this trade-off without a GPU. This is a different task from the paper's contingency analysis.

- **Original** runs [verify.py](../grid-envelopes/verify.py) on every distinct vertex of each input box, with 14 rational steps from no load.
- **0** runs the same method once per rotation class. With three identical phases and balanced source, cyclic relabeling and rotation by a unit phasor preserve voltage magnitudes and absolute negative sequence. For a common interval only the count of high endpoints matters. Thirteen boxes have four classes each and the equal-endpoint case has one. Unequal phases or a rounded source could break this shortcut.
- **6 and 10** produce a candidate from no load using the stated number of binary64 steps. Convert each component exactly to a rational. Recompute the nonlinear residual, domain test and [contraction bound](../grid-envelopes/THEOREM.md#5-mixed-signs-and-machine-checkable-enclosures) in rational arithmetic. Retry with the original method when the outward interval spans more than one last-place cell at ten decimal places or straddles the limit. A tiny floating-point residual alone never establishes a verdict.

From the repository root run `python3 projects/grid-computation/benchmark.py`. [The script](benchmark.py) measures wall time in nanoseconds from opening the case file to preparing result strings, including input validation, arithmetic and retries. Python startup, imports, reading the expected output for the final cross-check and writing to the terminal are outside timing. The verification column includes the precision test. Zero component times for the two rational modes mean the steps were timed together. Use `--order 0` through `--order 23` to vary run order.

A separate [current-balance replay](../grid-envelopes/neutral.py) checks the 1,300 W witness. All timing modes share a mathematical certificate, so agreement cannot validate that proof independently. No effect on external study capacity or grid operation has been measured.

## How often does the decision itself require a retry?

The [separate test](precision.py) uses five sources (220 to 240 V in steps of 5) and four neutral ratios (0, 1/3, 2/3, 1). For each pair, bracket the [signed cap](../grid-envelopes/SIGNED.md) outward to a picowatt, then test one box on either side at each margin. Resistance stays at 0.4 Ω and the limit at 1 V. Each margin has 40 boxes and four distinct corner classes per box.

| Distance from cap | Prediction steps | Undecided corners out of 160 | Additional retries for ten decimals |
|---|---:|---:|---:|
| 10% | 6 | 0 | 35 |
| 1 nW | 6 | 30 | 21 |
| Either, per margin | 10 | 0 | 0 |

Run `python3 projects/grid-computation/precision.py`. It compares every interval with the rational reference and checks the decisive corner against the signed-cap polynomial. Near a threshold, asking for fewer digits still leaves genuinely undecided cases. Farther away, all the observed retries at six steps came from the display requirement. These are constructed cases on the same model family. The [DSS replay](../grid-envelopes/DSS.md) shows how a small source asymmetry can invalidate the rotation shortcut.

## Measured wall time for all 14 boxes

Each comparison ran in all 24 orders on 13 December 2026 KST. The middle half uses inclusive quartiles. Each row gives the time for the entire workload, in milliseconds.

| Experiment | Method | Corners checked | Retries | Median | Middle half |
|---|---|---:|---:|---:|---:|
| Rotation classes | Original rational checker | 105 | — | 63.950 | 63.407–65.872 |
| Rotation classes | Rational, one per class | 53 | — | 30.629 | 29.998–31.479 |
| Rotation classes | 6 steps | 53 | 24 | 22.205 | 21.515–22.990 |
| Rotation classes | 10 steps | 53 | 1 | 7.540 | 7.177–8.112 |
| Single corner | Rotation classes, 10 steps | 53 | 1 | 7.537 | 7.429–7.785 |
| Single corner | One per box, 10 steps | 14 | 1 | 3.341 | 3.245–3.602 |
| Single corner | Verdict and witness only, 10 steps | 14 | 1 | 3.225 | 3.128–3.379 |
| Single corner | Verdict and witness only, 6 steps | 14 | 3 | 4.636 | 4.500–4.916 |

**Retry cost.** At six steps the median share of time spent retrying was 68.1%. At ten steps it fell to 6.9% and the exact verification step took 69.5%. Ten steps were faster than six in all 24 orders. The median paired time ratio was 2.98. The rational rotation baseline took 4.07 times as long as the ten-step method by the same measure.

**One corner per box.** [R10](../grid-envelopes/FRONTIER.md) proves that one high and two low endpoints maximize imbalance on every common interval in the stated domain. [The second experiment](single.py) retests the ten-step rotation method alongside three versions that check just this point. Keeping the full output, the single-point method was faster in 24 of 24 orders, with a median paired time ratio of 2.27. Dropping the ten-decimal bounds improved time in 17 of 24 orders, with a ratio of 1.05. The two verdict versions retain the violating witness and retry only when the interval straddles the limit. All four keep the reference's unresolved equality.

**Reproduction.** Run `python3 projects/grid-computation/summarize.py` to check the [measurements](timings.csv) and compute quartiles, component shares and paired time ratios. To [repeat](summarize.py) both studies, add `--measure > /tmp/rgw-new.csv` and pass that new file as the positional argument on a second run. Use `--pause` with seconds to space the trials.

The local test used Python 3.14.0 on macOS arm64. Each order ran in a fresh process. To spread the load, the first experiment ran every 450 seconds and the second every 150 seconds at a different offset. We shuffled the order indices with Python's `random.Random` using seeds 20261213 and 20261214 respectively. The replay runs the two studies sequentially. A second run with a 12-second pause reproduced all verdicts and retry counts. The single-point method again beat the rotation method with full output in all 24 orders. Each ratio compares timings within a single order. The rotation code includes component timers that the single-point code omits. Timing overhead and background activity can affect these short runs.

**Next test.** Compare the analytical threshold formulas with the numerical fallback when a decision at exact equality is required. Before using a single corner for different customer ranges, establish which corners are needed.
