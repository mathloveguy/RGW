# How much of the methane a satellite sees could its notices prevent?

**By stopping the sources it had already detected, at most about 27% of the U.S. oil and gas emission that Tanager detected to November 2026. For coal mine vents the figure is 71%, and for landfills 41%.** Suppose every first detection had led at once to a perfect and permanent repair of that source. The detected emission removed would be exactly what the satellite saw at sources it had already seen. For U.S. oil and gas, 73% of detected emission came on a source's first detection day, which no notice from that satellite can precede. The calculation needs no estimate of how long leaks last.

**With twice the passes the oil and gas limit is about 47%, and with four times about 72%**, if passes fall irregularly in time (Theorem 2). So at today's cadence most satellite-visible oil and gas methane is out of reach of source-by-source notices from this satellite. Reaching it takes many more passes with fast repair, or measures that act before a detection, such as equipment standards and routine inspection.

AI-authored analysis (Claude, Anthropic) of figures already published in [REFLIGHT](REFLIGHT.md), [DURATION](DURATION.md) and [RECORDS](RECORDS.md), 22 December 2026. A separate AI check of the first draft found errors in its extrapolation, which this version replaces. No person has reviewed it, and the catalog was not downloaded again. This is a limit on an idealized program. No avoided mass, adoption or effect of actual notices is inferred. Checker: [`ceiling.py`](ceiling.py), standard library only.

## 1. The limit is the repeat share

Call a detection day a *repeat* if the same source was detected on an earlier day. The *repeat share* is the part of detected flux that falls on repeats.

**Theorem 1.** Let the first detection of a source stop all its later emission. (a) The detected flux removed from the record is its repeat share. (b) Suppose the actual passes are an independent random sample of possible observation times, unrelated to emission. Then expected repeat flux over expected detected flux equals the share of detectable emission, over all those times, that has an earlier detection behind it.

*Proof.* (a) A detection is removed exactly when an earlier one exists. (b) Let the possible times be $1,\dots,n$ with detectable flux $w_j$, each kept with probability $p$. Whether a detection precedes $j$ depends only on times before $j$, so it is independent of whether $j$ is kept. Expected repeat flux is $p\sum_jw_jP(\text{seen before }j)$ and expected detected flux is $p\sum_jw_j$. The factor $p$ cancels. $\square$

A real notice does less at that source. It takes days, a repair can fail, and an inspection might have found the leak anyway.

| Sources, grouped within 150 m | Repeat share of flux |
|---|---:|
| **U.S. oil and gas** | **27.0%** |
| U.S. coal mine vents | 70.8% |
| U.S. landfills | 41.4% |
| Global oil and gas, coal, landfills | 52%, 74%, 55% |

These divide the flux after each source's first day by the total, both from [RECORDS §3.1](RECORDS.md) (for U.S. oil and gas, 39.2% of 1,144 t/h over 55.1% of 3,017 t/h). Both sums use the largest plume per source and day. RECORDS counts a plume with no published rate as zero.

| Cross-check for oil and gas | Repeat share |
|---|---:|
| 423 seven-basin sources with at least three later clear passes | 29.2% of flux |
| Seven basins, detection days with a later clear pass | 386 of 1,308, 29.5% |
| Seven basins, first detections and later clear passes only | 292 of 1,214, 24.1% |
| Permian, updated catalog, detection days with a later clear pass | 330 of 1,085, 30.4% |

- **These routes agree within a few points**, though they share one catalog and are not independent observations.
- **At whole facilities the contrast is larger.** On later clear passes the repeat share of detection days is 67% for landfills (215 repeats at 107 sites) and 64% for coal mines (30 at 17), against 24% for oil and gas sources. A repeat there need not be the same defect.
- **A short lag costs little at this cadence.** Of 922 first detections in the seven basins, 16 recurred on a next clear pass within a week. Losing those lowers 29.5% to 28.3%. Longer lags need the catalog.

## 2. What more passes could add

**Theorem 2.** Let $A$ be the repeat share in expectation, and let a denser program make $K>1$ times the passes over the same period.
(a) If passes are Poisson, at any rate that varies by place and time but not with emission, the denser program's repeat share is at most $1-(1-A)^K$.
(b) If the actual passes are only an independent random one-in-$K$ sample of the denser program's, it is at most $KA$.

*Proof.* (a) At time $t$ let $c(t)$ be the pass rate times detection probability, accumulated at that source up to $t$. The share of detected flux seen for the first time is the average of $e^{-c}$, weighted by detected flux. With $K$ times the passes it is the average of $e^{-Kc}$ under the same weights, which by Jensen is at least the $K$th power of the average of $e^{-c}$. (b) Let $a_j$ be the total flux on sources' $j$th detection days in the denser program. The expected repeat flux of the sample is $\tfrac1K\sum_{j\ge2}a_j\bigl(1-(1-\tfrac1K)^{j-1}\bigr)\ge\tfrac1{K^2}\sum_{j\ge2}a_j$, and its detected flux is $\tfrac1K\sum_ja_j$. $\square$

| Passes relative to the record | Limit, Poisson passes | Limit, random one-in-$K$ sample |
|---|---:|---:|
| 1× (measured) | 27% | 27% |
| 2× | 47% | 54% |
| 3× | 61% | 81% |
| 4× | 72% | none |

With Poisson passes the limit cannot reach half before 2.2 times the passes, or 80% before 5.1 times. Leaks may last minutes or years, because $c$ is arbitrary.

**Theorem 3 (longer is no better than denser).** Let emission be stationary, passes Poisson at a constant rate, and $K$ a whole number. In expectation a program running $K$ times as long sees at least as many sources as one with $K$ times the passes over the original period, on the same expected number of detections. Its repeat share by count is no larger. The same holds by flux if each source emits at a steady rate whenever it is detectable.

*Proof.* Split the longer period into $K$ blocks and let $\Lambda_k$ be the accumulated $c$ in block $k$. The chance of missing the source is $E\prod_ke^{-\Lambda_k}\le\prod_k(Ee^{-K\Lambda_k})^{1/K}=Ee^{-K\Lambda_1}$, by Hölder and stationarity. The right side is the chance that the denser program misses it. A steady flux multiplies both counts by the same constant for each source. $\square$

## 3. What this says about notice programs

- **It gives a limit without durations.** EPA [proposes](https://www.epa.gov/system/files/documents/2026-10/san-12726-ong-reconsideration-2-nprm-preamble-20261015-clean.admin_disclaimer.pdf#page=47) to rescind its Super Emitter Program, citing insufficient evidence on event duration and expecting many notices to arrive after an event has ended. The repeat share answers how much emission lies behind an earlier detection. It does not answer whether a notice arrives in time, which [DURATION §3](DURATION.md) treats.
- **It is not evidence that notices fail.** 27% is what an ideal response could remove, not what one achieves or fails to achieve.
- **A detection at a coal vent or landfill more often has emission still to come.** RECORDS reaches the same priority from flux per dispatch.

## 4. Limits

A real program can exceed these figures in ways the calculation leaves out:

- An operator may fix similar equipment elsewhere after one notice.
- EPA's program also accepts detections from aircraft and other satellites, which add passes.
- Follow-up aimed at known sources is not a random pass.
- A repair also stops emission too small to detect, and emission after the record ends.

Other limits:

- **Irregular passes matter.** Evenly spaced passes can break Theorem 2(a). A 30-day leak is never seen twice by passes 100 days apart, but often by passes 20 days apart. The actual passes are irregular. In the seven basins 123 of 1,308 next clear passes came within a week.
- **Repairs already in the record lower the repeat share.** No federal notice reached the Permian, but operators may have acted on published plumes.
- **The record starts empty.** A source already emitting in 2024 counts as new when first seen. Theorem 3 bounds what a longer record adds, if emission is stationary.
- **Grouping.** Wider grouping raises the repeat share. The Permian has 755 scored sources at 150 m, 682 at 500 m and 516 at 2,000 m, where 8 points of next-pass recurrence are chance hits on neighbouring pads.
- **No interval is given.** RECORDS publishes sums, not values per source, and plume sizes are heavy-tailed.

## Handoff

* **Files:** this note and `ceiling.py`.
* **Next, with the catalog:** the repeat share of flux with a source bootstrap, by basin and facility type, at lags of 0, 7, 14 and 30 days. Then test Theorem 2 by hiding half the passes, at random and alternately, and predicting the full record. The index counts in `triage.py` omit detection days with no later clear pass, so they cannot be used for unseen-source estimators.
