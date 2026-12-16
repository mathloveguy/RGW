# How long does a detected oil and gas emission last without a notice?

**At its detected rate, not as long as the 100-year readings of the published avoided-methane figures need.** CARB's figure for 10 repaired leaks (about 18,000 cars) and Carbon Mapper's for 24 (about 42,000 cars) imply, with 100-year warming values, that each repaired leak would otherwise have kept emitting at its detected rate for 30–42 days after the repair. In the Permian Basin, where no operator received a federal notice, a clear satellite pass more than a week after a detection shows a plume again 15–19% of the time, depending on the gap (26% at the upper end of a 95% interval). A lemma in §1 turns that into a cap. Over an average 45-day window, as under a quarterly inspection cycle, a detected source spends on average at most 17 days at or above the satellite's 50% detection rate, or 24 days at that upper bound. That is short of every 100-year reading. If the rate for each source's first detection, as for most repaired events, holds across the window (it is published only pooled over all gaps beyond a week), the cap is 9.5 days. With 20-year warming values the figures need 11–15 days, which the cap allows.

So the 100-year figures need at least one of three things. Repaired leaks would have to be 1.3–2.5 times as persistent as the average detection in a basin without notices. Or the leak would have had to go unfound for 57–63 days on average after the repair, at the least, rather than a quarter's 45. Or a large part of the avoided mass would have to come from emission below the satellite's 50% detection rate. Neither publication states its method, so this is a test of the figures' arithmetic against the pass record, not a finding that they are wrong.

The same cap bears on EPA's premise for rescinding its Super Emitter Program. At 8–21 days after a detection, at most 35% of Permian detections are still emitting at or above the 50% detection rate (52% at the 95% upper bound), and at most 21% of first detections. So at least 65% of notices sent 7–11 days after detection, or 48% at the upper bound, would reach an emission that has stopped or fallen below what the satellite reliably sees. Operators reported this for six of EPA's seven. A minority is still emitting detectably after a week: about 11% of first detections at 150 m grouping and 5% at 50 m. That minority carries all the detectable flux seen after a source's first detection.

AI-authored analysis (Claude, Anthropic) of counts already published in [REFLIGHT.md](REFLIGHT.md). Not independently reviewed. No avoided mass, adoption or effect of notices is inferred. Checker: [`duration.py`](duration.py), standard library only, no download.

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

| Figure | Detected rate summed | Days needed, 100-year | Days needed, 20-year |
|---|---:|---:|---:|
| CARB, November 2025: 10 repaired leaks ≈ 18,000 cars | 3,266 kg/h | 33.1–42.3 | 11.9–14.7 |
| Carbon Mapper, December 2026: 24 repaired events ≈ 42,000 cars | 8,407 kg/h | 30.0–38.3 | 10.8–13.3 |

Cap on days at or above POD50 in a window averaging 45 days ([`duration.py`](duration.py) section 3):

| Detection probability $d$ | First-detection rate 10.6% | Largest bin 19.1% | Its 95% upper bound 26.2% |
|---|---:|---:|---:|
| 0.5, definition of POD50 | 9.5 | 17.2 | 23.6 |
| 0.544, coal control 95% lower bound | 8.7 | 15.8 | 21.7 |
| 0.789, coal control point estimate | 6.0 | 10.9 | 14.9 |
| 0.375, a quarter of every clear scene clouded over the source | 12.7 | 22.9 | 31.4 |

- **The 100-year readings exceed every cap at $d\ge1/2$.** The least of them, 30.0 days, is above the largest such cap, 23.6. Only by combining the worst-case cloud assumption with the 95% upper rate and AR6's value does the cap, 31.4 days, pass the lowest reading. Even then it stays below the other 100-year readings.
- **The window they need is longer than a quarter.** With $d=1/2$ the 100-year readings need a mean window of at least 57–63 days at the 95% upper rate, 78–87 days at the largest bin and 142–157 days at the first-detection rate. A quarterly inspection cycle averages 45 days, and REFLIGHT reads CARB's rule that way. A leak that one inspection misses and the next finds averages 135 days.
- **The 20-year readings fit, narrowly for first detections.** They need 21–31 days of window at the bin rates, and 51–57 days at the first-detection rate. With a 45-day window they need $R^*\ge0.12$–$0.16$. That is above the first-detection rate's 95% upper bound of 13.2% at the high end, and below the bin rates.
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
- **Methods unknown.** Neither CARB nor Carbon Mapper states how its figure was computed. A method that counts emission before the repair, or assumes a different counterfactual, would not be tested by Corollary 3 in this form.

## 5. What would sharpen it

The scene and plume catalog behind REFLIGHT's tables would give first-detection rates by gap, rates restricted to passes whose POD50 is below the detected rate, and the flux of recurring plumes. That would turn the cap on days into a cap on mass. CARB's notice and repair dates would place each California window exactly. This session could not download the catalog. The commands are in [REFLIGHT's Reproduce section](REFLIGHT.md#reproduce).

## Handoff

* **Project folder:** `projects/methane-repairs/` (this note and `duration.py`).
* **GLOBAL.md:** the Methane repairs row and evidence entry P2, updated in the same commit.
* **Next:** (1) rerun `recurrence.py` with first-detection gap bins and a POD50-restricted variant, and put the resulting rates into `duration.py`; (2) add a flux-weighted version of Lemma 1 using recurring plumes' rates; (3) when Colorado's and New Mexico's 2027 passes exist, compare the persistent minority's recurrence before and after notices began.
