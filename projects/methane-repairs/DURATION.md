# How long does a detected oil and gas emission last without a notice?

**As CARB computed its figure, the pass record allows it, but only if repaired leaks persist like the average detection rather than the average first detection.** CARB's [board presentation of 23 October 2025](https://ww2.arb.ca.gov/sites/default/files/barcu/board/books/2025/102325/25-7-4pres.pdf) footnotes its figure for repaired oil and gas leaks, about 18,000 cars, as estimated with 20-year warming values (slides 17 and 19). Its November 2025 release gives the same figure for 10 leaks it helped stop. Read that way, the 10 events reported repaired by then would otherwise have kept emitting at their detected rates for 12–15 days after repair. In the Permian Basin, where no operator received a federal notice, a clear satellite pass more than a week after a detection shows a plume again 15–19% of the time, depending on the gap (26% at the upper end of a 95% interval). A lemma in §1 turns that into a cap. Over an average 45-day window, as under a quarterly inspection cycle, a detected source spends on average at most 17 days at or above the satellite's 50% detection rate, or 24 days at that upper bound. CARB's 12–15 days fit. They do not fit two tighter readings. Counting only each source's first detection, as all 10 events were, the cap is 9.5 days, and 11.9 at the 95% upper bound, if that rate (published only pooled over all gaps beyond a week) holds across the window. And if the satellite sees a continuing leak as reliably as it sees coal mine vents, the cap from the largest gap-resolved rate is 10.9 days.

The Governor's [release of 27 October 2026](https://www.gov.ca.gov/2026/10/27/governor-newsom-doubles-down-on-methane-tracking-as-trump-moves-to-weaken-pollution-protections/) gives about 42,000 vehicles for 20 oil and gas leaks and states no method. It describes methane's warming as up to 80 times that of carbon dioxide, a 20-year value. With 20-year values it needs at least 11 days if the 20 leaks are among the 24 repaired events to October 2026, and the same comparison holds. With 100-year values, which neither source states, the figures would need 30–42 days, beyond every cap at a detection probability of one half. So neither figure is contradicted as published. Each rests on an unstated duration, which needs repaired leaks to persist at least like the average detection day in a basin without notices. If they persisted like the average first detection, CARB's figure would need a mean window of 57–69 days rather than 45.

The same cap bears on EPA's premise for rescinding its Super Emitter Program. At 8–21 days after a detection, at most 35% of Permian detections are still emitting at or above the 50% detection rate (52% at the 95% upper bound), and at most 21% of first detections. So at least 65% of notices sent 7–11 days after detection, or 48% at the upper bound, would reach an emission that has stopped or fallen below what the satellite reliably sees. Operators reported this for six of EPA's seven. A minority is still emitting detectably after a week: about 11% of first detections at 150 m grouping and 5% at 50 m. That minority carries all the detectable flux seen after a source's first detection.

AI-authored analysis (Claude, Anthropic) of counts already published in [REFLIGHT.md](REFLIGHT.md) and of the two statements above, read on 16 December 2026. Not independently reviewed. No avoided mass, adoption or effect of notices is inferred. Checker: [`duration.py`](duration.py), standard library only, no download.

## 1. A cap from the pass record

A source is detected at time 0. Without a notice it emits at rate $q(t)$. A later clear pass at gap $t$ has scene conditions $\theta$, including the rate $\mathrm{POD50}(\theta)$ that the scene detects with probability one half. Let $R(t)$ be the probability that the pass shows a plume within the grouping radius, the next-clear-pass recurrence rate that REFLIGHT reports by gap.

**Lemma 1.** Suppose (a) the pass time and $\theta$ are independent of the source's emission after time 0, and (b) whenever $q(t)\ge\mathrm{POD50}(\theta)$ the pass shows a plume with probability at least $d$. Then
$$P\bigl(q(t)\ge\mathrm{POD50}(\theta)\bigr)\le R(t)/d .$$

*Proof.* $R(t)\ge P\bigl(\text{plume and }q(t)\ge\mathrm{POD50}\bigr)=E\bigl[\mathbf 1\{q(t)\ge\mathrm{POD50}\}\,P(\text{plume}\mid q,\theta)\bigr]\ge d\,P\bigl(q(t)\ge\mathrm{POD50}\bigr)$. Assumption (a) lets the gap be conditioned on without selecting the emission state. $\square$

Plumes from neighbouring equipment inside the grouping radius only raise $R$, so they keep the cap valid. They do not keep the reverse bound valid: $R(t)$ is a lower bound on the share still emitting only to the extent that recurrences are the same source, which is why §3 quotes the 50 m rate beside the 150 m one.

**Corollary 2 (window).** If the counterfactual window after a repair at $\tau$ is $[\tau,\tau+U]$, with $U$ independent of the emission, and $R(t)\le R^*$ on it, then the expected number of days in the window at or above POD50 is at most $R^*E[U]/d$. *Proof.* Integrate Lemma 1 over $t$ and average over $U$. $\square$

**Corollary 3 (the published figures).** Suppose a figure equals the methane that the repaired leaks would have emitted at their detected rates $q_{0,i}$ for a flux-weighted mean of $D$ days after repair. Suppose also that $q_{0,i}\ge\mathrm{POD50}$, that persistence does not depend on $q_0$, and that repaired leaks persist no more than the population on which $R$ was measured. Then $D\le R^*E[U]/d$, and the figure needs $E[U]\ge dD/R^*$. $\square$

**What $d$ is.** By the definition of POD50 and monotone detection in flux, $d\ge1/2$ for a source that is not under cloud. A clear scene is under 25% cloud, so if clouds fall independently of the source, $d\ge0.375$ in the worst case. Coal mine vents, which emit continuously, show a plume on 15 of 19 next clear passes under the same scenes and rules (79%; 95% lower bound 54%). Their median detected rate, 987 kg/h, is 1.1 times the median POD50 of their next scenes, against 483 and 267 kg/h, a ratio of 1.8, for oil and gas. An oil and gas source continuing at its detected rate should therefore be at least as visible. The note uses $d=1/2$ and reports the other values.

**What $R^*$ is.** REFLIGHT gives Permian next-pass rates by gap for every detection day, and for first detections only within and after a week. The cap uses the largest gap-resolved rate beyond a week, 30 of 157 (19.1%, 95% upper bound 26.2%) at 22–60 days, and assumes the rate at 61–98 days is no higher than that. Counting every detection day weights persistent sources more heavily, so this rate is above the first-detection rate (68 of 644, 10.6%). Where REFLIGHT gives only a rounded percentage, the script uses the largest count consistent with it.

## 2. The published figures against the cap

[`duration.py`](duration.py) section 2 converts each figure to days at the detected rate, as REFLIGHT did, with a car at 4.29 or 4.6 t CO₂e a year. The warming values are 25 (AR4, used in CARB's inventories), 28 (AR5, used by EPA's equivalencies) and 29.8 (AR6, fossil) over 100 years, and 72, 81 and 82.5 over 20 years. CARB publishes its methane inventory with both [100-year and 20-year AR4 values](https://ww2.arb.ca.gov/ghg-slcp-inventory).

| Figure | Stated warming horizon | Detected rate summed | Days needed, 100-year | Days needed, 20-year |
|---|---|---:|---:|---:|
| CARB, October–November 2025: 10 repaired leaks ≈ 18,000 cars | 20-year | 3,266 kg/h | 33.1–42.3 | **11.9–14.7** |
| Governor's release, October 2026: 20 leaks ≈ 42,000 vehicles, against the 24 repaired events to October 2026 | none (cites a 20-year factor) | 8,407 kg/h | at least 30.0–38.3 | at least 10.8–13.3 |

Cap on days at or above POD50 in a window averaging 45 days ([`duration.py`](duration.py) section 3):

| Detection probability $d$ | First-detection rate 10.6% | Largest bin 19.1% | Its 95% upper bound 26.2% |
|---|---:|---:|---:|
| 0.5, definition of POD50 | 9.5 | 17.2 | 23.6 |
| 0.544, coal control 95% lower bound | 8.7 | 15.8 | 21.7 |
| 0.789, coal control point estimate | 6.0 | 10.9 | 14.9 |
| 0.375, a quarter of every clear scene clouded over the source | 12.7 | 22.9 | 31.4 |

- **CARB's stated reading fits the gap-resolved caps** ([`duration.py`](duration.py) section 6). With 20-year values its figure needs 11.9–14.7 days (13.7–14.7 with 72, the AR4 value in CARB's inventory), within 17.2 at the largest bin and 23.6 at its 95% upper bound. At the bin rates it needs a mean window of at least 23–39 days. The 42,000-vehicle figure needs 10.8–13.3 days with 20-year values at the summed rate of all 24 repaired events, which fits the same caps, and more if the 20 leaks it counts emitted less.
- **It does not fit the tighter caps.** At the first-detection rate the cap is 9.5 days, and 11.9 at its 95% upper bound, just below the lowest reading. Repaired leaks would have to recur 1.25–1.55 times as often as the average first detection, or the window would have to average 57–69 days. At the coal control's detection probability the largest bin gives 10.9 days. All 10 events in CARB's figure were the first detection of their source in CARB's record. Confirmed leaks may still last longer than the average first detection, which includes venting and temporary activity, and the pooled first-detection rate includes long gaps, where recurrence is lower. So these readings question the figure without contradicting it.
- **The 100-year readings, which neither source states, exceed every cap at $d\ge1/2$.** The least of them, 30.0 days, is above the largest such cap, 23.6. Only the worst-case cloud assumption with the 95% upper rate and AR6's value gives a cap, 31.4 days, above the lowest reading. With $d=1/2$ they need a mean window of at least 57–63 days at the 95% upper rate, 78–87 days at the largest bin and 142–157 days at the first-detection rate. A quarterly inspection cycle averages 45 days, and REFLIGHT reads CARB's rule that way.
- **The first week matters little.** If repairs came after one day rather than after a week, the higher rate within a week (34.5%, upper bound 45.7%) would add at most about 2.4 days to the caps above.

## 3. EPA's premise

EPA's October 2026 proposal expects many notices to arrive after an event has ended. The gap-resolved rates bound that share ([`duration.py`](duration.py) section 5).

- **At the notice.** EPA's notices came 7–11 days after detection. At 8–21 days, 18 of 103 Permian detection days showed a plume (17.5%, 95% interval 10.7–26.2%). By Lemma 1, at most 35% of detections were still at or above POD50 then, 52% at the upper bound. Counting first detections, whose rate is published only for all gaps beyond a week, at most 21% were. Operators reported one of EPA's seven emissions still going at the notice, 14% (95% interval 0.4–58%), inside these bounds.
- **What remains.** The same rates are lower bounds on the share still emitting at a level the satellite can see, up to plumes from neighbouring equipment: 10.6% of first detections beyond a week at 150 m grouping, and 5% at 50 m. REFLIGHT's triage puts all detectable flux after the first detection in these repeat sources, 47.5% of it in the 8.7% that recur on half or more of their passes.
- **Taken together.** The premise holds for most detections: they fall below the satellite's reliable range before a 7–11 day notice arrives. A notice program's possible effect therefore rests on the persistent minority. For that minority, a cap on how long the average detection lasts says little.

## 4. How far this goes

- **Proxy.** The cap is measured on the average Permian detection, which includes maintenance venting and temporary activity. CARB's repaired events are confirmed leaks, and REFLIGHT notes that these may persist longer. Corollary 3 says by how much longer the 100-year readings need them to be. The San Joaquin Valley and five other basins show the same next-pass rates, 12% and 14%.
- **Counterfactual window.** The 45-day window is REFLIGHT's reading of CARB's quarterly inspection rule. Large emissions from equipment outside leak inspection, such as tank venting, may wait longer or be caught sooner. The required windows in §2 make this explicit rather than assuming it.
- **Below the detection rate.** A source can keep emitting below POD50, about 120 kg/h in California scenes and 250 kg/h in the Permian, without being seen. The cap says nothing about that mass. For a source detected at 4 times POD50, emission below POD50 is below a quarter of its detected rate.
- **Independence.** The lemma needs pass timing to be independent of the emission. Tanager points at predetermined areas, and clouds are not caused by the source. Targeted revisits triggered by a detection would not break the lemma, because they are scheduled before the later emission state is known.
- **Rounded inputs.** Three Permian bins are published only as percentages. Using the largest consistent count makes the cap larger, not smaller.
- **Duration unstated.** CARB states its warming horizon but not its duration or counterfactual, and the Governor's release states neither. Which 20 leaks the release counts is not stated; if they are among the 24 repaired events, the days needed are at least those in §2. CARB's figure appears on 23 October 2025, before the tenth of its November leaks was detected on 8 November; if the October figure covered nine leaks, it needs more days than §2 gives. A method that counts emission before the repair, or assumes a different counterfactual, would not be tested by Corollary 3 in this form.

## 5. What would sharpen it

The scene and plume catalog behind REFLIGHT's tables would give first-detection rates by gap, rates restricted to passes whose POD50 is below the detected rate, and the flux of recurring plumes. That would turn the cap on days into a cap on mass. CARB's notice and repair dates would place each California window exactly. This session could not download the catalog. The commands are in [REFLIGHT's Reproduce section](REFLIGHT.md#reproduce).

## Handoff

* **Project folder:** `projects/methane-repairs/` (this note and `duration.py`).
* **GLOBAL.md:** the Methane repairs row and evidence entry P2, updated in the same commit.
* **Next:** (1) rerun `recurrence.py` with first-detection gap bins and a POD50-restricted variant, and put the resulting rates into `duration.py`; this decides whether CARB's 20-year figure fits the first-detection cap; (2) add a flux-weighted version of Lemma 1 using recurring plumes' rates; (3) when Colorado's and New Mexico's 2027 passes exist, compare the persistent minority's recurrence before and after notices began; (4) if CARB publishes the duration behind its figure, compare it with the windows in §2.
