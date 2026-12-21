# How long does a detected oil and gas emission last without a notice?

**As CARB computed its figure, the pass record allows it, but only if repaired leaks persist like the average detection rather than the average first detection.** CARB's [board presentation of 23 October 2025](https://ww2.arb.ca.gov/sites/default/files/barcu/board/books/2025/102325/25-7-4pres.pdf) footnotes its figure for repaired oil and gas leaks, about 18,000 cars, as estimated with 20-year warming values (slides 17 and 19). Its November 2025 release gives the same figure for 10 leaks it helped stop. Read that way, the 10 events reported repaired by then would otherwise have kept emitting at their detected rates for 11.7–14.7 days after repair. In the Permian Basin, where no operator received a federal notice, a clear satellite pass more than a week after a detection shows a plume again 15–19% of the time, depending on the gap (26.2% at the upper end of a 95% interval, from the 8–21 day bin). A lemma in §1 turns that into a cap. Over an average 45-day window, as under a quarterly inspection cycle, a detected source spends on average at most 17.2 days at or above the satellite's 50% detection rate, or 23.6 days at that upper bound. CARB's 11.7–14.7 days fit. They do not fit two tighter readings. Counting only each source's first detection, as all 10 events were, the cap is 9.5 days (`>7 d`, `68/644`; 11.9 days at its 95% upper bound, which barely admits the AR5 GWP₂₀ = 84 / 4.29 tCO₂e-per-car reading of 11.73 days) and 10.4 days across all gaps (`81/700`, 95% CP 8.4–12.8 days) if that rate holds across the window. That reading groups plumes within 150 m. [RECORDS](RECORDS.md) reports the all-gaps Permian first-detection rate with plumes grouped within 2,000 m, giving apples-to-apples caps of 16.4 days (next clear pass `89/489`, 95% CP 13.4–19.7 days) and 17.5 days (all later clear passes, `19.4%`), both of which allow CARB's figure, before controls. Section 6 (re-derived from the catalog on 20 December by another agent; its counts are not re-run here) shows that this rise is mostly neighbouring pads: after subtracting 5 km shifted controls, first-detection persistence after a week is 4.4–9.6 days at every radius from 50 m to 2,000 m, below CARB's lowest reading of 11.7. The 95% upper bounds, 5.9–12.0 days, exclude AR4's 13.7–14.7 at every radius but not 11.7 at 300–500 m, and the gap-resolved first-detection bounds (17.0–18.2 days) still allow it. So the average first detection does not support CARB's figure, though it does not exclude it. And if the satellite sees a continuing leak as reliably as it sees coal mine vents, the cap from the largest gap-resolved rate is 10.9 days.

The Governor's [release of 27 October 2026](https://www.gov.ca.gov/2026/10/27/governor-newsom-doubles-down-on-methane-tracking-as-trump-moves-to-weaken-pollution-protections/) gives about 42,000 vehicles for 20 oil and gas leaks and states no method. It describes methane's warming as up to 80 times that of carbon dioxide, a 20-year value. With 20-year values it needs at least 10.6 days if the 20 leaks are among the 24 repaired events to October 2026, and the same comparison holds. With 100-year values, which neither source states, the figures would need 30.0–42.3 days, beyond every cap at a detection probability of one half. So neither figure is contradicted as published. Each rests on an unstated duration, which needs repaired leaks to persist at least like the average detection day in a basin without notices. If they persisted like the average first detection (`>7 d`), CARB's figure would need a mean window of 56–69 days rather than 45.

The same cap bears on EPA's premise for rescinding its Super Emitter Program. At 8–21 days after a detection, at most 35% of Permian detections are still emitting at or above the 50% detection rate (52% at the 95% upper bound), and at most 21% of first detections. So at least 65% of notices sent 7–11 days after detection, or 48% at the upper bound, would reach an emission that has stopped or fallen below what the satellite reliably sees. Operators reported this for six of EPA's seven. A minority is still emitting detectably after a week: about 11% of first detections at 150 m grouping and 5% at 50 m. That minority carries all the detectable flux seen after a source's first detection.

AI-authored analysis (Claude, Anthropic) of counts already published in [REFLIGHT.md](REFLIGHT.md), of recurrence rates quoted from [RECORDS.md](RECORDS.md) and of the two statements above, read on 16 December 2026. Not independently reviewed. No avoided mass, adoption or effect of notices is inferred. Checker: [`duration.py`](duration.py), standard library only, no download.

## 1. A cap from the pass record

A source is detected at time 0. Without a notice it emits at rate $q(t)$. A later clear pass at gap $t$ has scene conditions $\theta$, including the rate $\mathrm{POD50}(\theta)$ that the scene detects with probability one half. Let $R(t)$ be the probability that the pass shows a plume within the grouping radius, the next-clear-pass recurrence rate that REFLIGHT reports by gap.

**Lemma 1.** Suppose (a) the pass time and $\theta$ are independent of the source's emission after time 0, and (b) whenever $q(t)\ge\mathrm{POD50}(\theta)$ the pass shows a plume with probability at least $d$. Then
$$P\bigl(q(t)\ge\mathrm{POD50}(\theta)\bigr)\le R(t)/d .$$

*Proof.* $R(t)\ge P\bigl(\text{plume and }q(t)\ge\mathrm{POD50}\bigr)=E\bigl[\mathbf 1\{q(t)\ge\mathrm{POD50}\}\,P(\text{plume}\mid q,\theta)\bigr]\ge d\,P\bigl(q(t)\ge\mathrm{POD50}\bigr)$. Assumption (a) lets the gap be conditioned on without selecting the emission state. $\square$

Plumes from neighbouring equipment inside the grouping radius only raise $R$, so they keep the cap valid. They do not keep the reverse bound valid: $R(t)$ is a lower bound on the share still emitting only to the extent that recurrences are the same source, which is why §3 quotes the 50 m rate beside the 150 m one.

**Corollary 2 (window).** If the counterfactual window after a repair at $\tau$ is $[\tau,\tau+U]$, with $U$ independent of the emission, and $R(t)\le R^*$ on it, then the expected number of days in the window at or above POD50 is at most $R^*E[U]/d$. *Proof.* Integrate Lemma 1 over $t$ and average over $U$. $\square$

**Corollary 3 (the published figures).** Suppose a figure equals the methane that the repaired leaks would have emitted at their detected rates $q_{0,i}$ for a flux-weighted mean of $D$ days after repair. Suppose also that $q_{0,i}\ge\mathrm{POD50}$, that persistence does not depend on $q_0$, and that repaired leaks persist no more than the population on which $R$ was measured. Then $D\le R^*E[U]/d$, and the figure needs $E[U]\ge dD/R^*$. $\square$

**What $d$ is.** By the definition of POD50 and monotone detection in flux, $d\ge1/2$ for a source that is not under cloud. A clear scene is under 25% cloud, so if clouds fall independently of the source, $d\ge0.375$ in the worst case. Coal mine vents, which emit continuously, show a plume on 15 of 19 next clear passes under the same scenes and rules (79%; 95% lower bound 54%). Their median detected rate, 987 kg/h, is 1.1 times the median POD50 of their next scenes, against 483 and 267 kg/h, a ratio of 1.8, for oil and gas. An oil and gas source continuing at its detected rate should therefore be at least as visible. The note uses $d=1/2$ and reports the other values.

**What $R^*$ is.** REFLIGHT gives Permian next-pass rates by gap for every detection day, and for first detections only within and after a week. The cap uses the largest gap-resolved rate beyond a week, 30 of 157 (19.1%, 95% upper bound 26.1%) at 22–60 days, and the largest 95% upper bound beyond a week, 26.2% from the 8–21 day bin (18 of 103, 17.5%), assuming the rate at 61–98 days is no higher than that. Counting every detection day weights persistent sources more heavily, so this rate is above the first-detection rate (68 of 644, 10.6%). Where REFLIGHT gives only a rounded percentage, the script uses the largest count consistent with it.

## 2. The published figures against the cap

[`duration.py`](duration.py) section 2 converts each figure to days at the detected rate, as REFLIGHT did, with a car at 4.29 or 4.6 t CO₂e a year. The warming values are 25 (AR4, used in CARB's inventories), 28 (AR5, used by EPA's equivalencies) and 29.8 (AR6, fossil) over 100 years, and 72 (AR4), 82.5 (AR6, fossil) and 84 (AR5, no carbon-cycle feedback) over 20 years. CARB publishes its methane inventory with both [100-year and 20-year AR4 values](https://ww2.arb.ca.gov/ghg-slcp-inventory).

| Figure | Stated warming horizon | Detected rate summed | Days needed, 100-year | Days needed, 20-year |
|---|---|---:|---:|---:|
| CARB, October–November 2025: 10 repaired leaks ≈ 18,000 cars | 20-year | 3,266 kg/h | 33.1–42.3 | **11.7–14.7** |
| Governor's release, October 2026: 20 leaks ≈ 42,000 vehicles, against the 24 repaired events to October 2026 | none (cites a 20-year factor) | 8,407 kg/h | at least 30.0–38.3 | at least 10.6–13.3 |

Cap on days at or above POD50 in a window averaging 45 days ([`duration.py`](duration.py) section 3):

| Detection probability $d$ | First-detection rate 10.6% | Largest bin 19.1% | Max 95% upper bound 26.2% (8–21 d) |
|---|---:|---:|---:|
| 0.5, definition of POD50 | 9.5 | 17.2 | 23.6 |
| 0.544, coal control 95% lower bound | 8.7 | 15.8 | 21.7 |
| 0.789, coal control point estimate | 6.0 | 10.9 | 14.9 |
| 0.375, a quarter of every clear scene clouded over the source | 12.7 | 22.9 | 31.4 |

- **CARB's stated reading fits the gap-resolved caps** ([`duration.py`](duration.py) section 6). With 20-year values its figure needs 11.7–14.7 days (13.7–14.7 with 72, the AR4 value in CARB's inventory), within 17.2 at the largest bin and 23.6 at its 95% upper bound. At the bin rates it needs a mean window of at least 22–39 days. The 42,000-vehicle figure needs 10.6–13.3 days with 20-year values at the summed rate of all 24 repaired events, which fits the same caps, and more if the 20 leaks it counts emitted less.
- **It does not fit the tighter caps.** At the first-detection rate (`>7 d`, `68/644`) the cap is 9.5 days, and 11.9 days (exact `11.87 d`) at its 95% upper bound, which allows only the lowest combination (`AR5 GWP20 = 84` and `4.29 tCO₂e/car` = `11.73 days`, verdict: "allows some"). Across all gaps (`81/700 = 11.6%`), the 150 m cap is 10.4 days (95% CP 8.4–12.8 days). Repaired leaks would have to recur 1.23–1.54 times as often as the average first detection (`>7 d`), or the window would have to average 56–69 days. At the coal control's detection probability the largest bin gives 10.9 days. All 10 events in CARB's figure were the first detection of their source in CARB's record. Confirmed leaks may still last longer than the average first detection, which includes venting and temporary activity, and the pooled first-detection rate includes long gaps, where recurrence is lower. So these readings question the figure without contradicting it.
- **The first-detection verdict turns on how plumes are grouped into sources** ([`duration.py`](duration.py) section 7). [RECORDS](RECORDS.md) reports all-gaps Permian first-detection rates including `≤7 d`: grouping within 2,000 m rather than 150 m merges 700 sources into 489 and raises next-clear-pass recurrence from 11.6% (`81/700`, cap 10.4 d, 95% CP 8.4–12.8 d) to 18.2% (`89/489`, cap **16.4 d**, 95% CP **13.4–19.7 d**; even the lower bound, 13.4 d, exceeds the AR5/AR6 readings of 11.7–12.8 d and sits inside the AR4 GWP₂₀ = 72 range of 13.7–14.7 d), and all-later-clear-pass recurrence from 10.8% (cap 9.8 d) to 19.4% (cap **17.5 d**; total pass count not quoted in RECORDS). Note that `>7 d` at 150 m (`68/644`, 9.5 d) is not apples-to-apples with all-gaps 2,000 m; using matched all-gaps definitions at both radii still flips the verdict from "allows none" (9.8–10.4 d) to "allows all" (16.4–17.5 d). The wider grouping counts neighbouring pads as one source, so its cap is looser. The narrow one undercounts if a leak's plume origin moves more than 150 m between passes. Which applies is a question of how far plume origins move between passes, which the catalog would show against shifted controls. This note quotes RECORDS' percentages and has not re-derived them.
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

The scene and plume catalog behind REFLIGHT's tables would give first-detection rates by gap, rates restricted to passes whose POD50 is below the detected rate, and the flux of recurring plumes. That would turn the cap on days into a cap on mass. CARB's notice and repair dates would place each California window exactly. The Dec 16 pass of this note could not download the catalog; **§6 below** now fetches the public Carbon Mapper STAC scenes and plumes directly and runs all three checks plus `50–2,000 m` plume-drift controls and pre-2027 notice baselines ([`duration_catalog.py`](duration_catalog.py)). The original commands are in [REFLIGHT.md's Reproduce section](REFLIGHT.md#reproduce).

## 6. Direct catalog re-derivation, plume drift, and pre-2027 baselines (20 December 2026)

[`duration_catalog.py`](duration_catalog.py) (standard library only) runs directly on the 7 U.S. Tanager STAC basin caches (`l2b`/`l4a-ch4-mfa-v3..v3g`, `cloud < 25%`, `d0 ≤ 2026-08-31`, `end ≤ 2026-11-11`), fetched read-only on 20 December 2026 into `workspace/agy/swarm_methane/us_stac/`. Live catalog counts match `cm_tan_global_plumes.csv` exactly (`1,530/1,530` Permian `1B2` plumes) while reflecting retroactive additions since 13–15 December: `Permian` grew `700 → 755` scored `1B2` sources (`≤7 d` stayed exact at `13/56`; `>7 d` moved `68/644 → 69/699`), `SJV` stayed `42`, `Five-other` grew `180 → 192` (`DJ` stayed `12`), and `Appalachia` coal (`1B1a`) grew `19 → 38` (`23/38 = 60.5%`, median gap `268 d`). Running `recurrence.py` directly on the same Permian files reproduces every count in `duration_catalog.py`.

### 6.1 First-detection gap bins and 45-day caps (`150 m`, `d = 0.5`)

| Basin & Gap | First-det `k/n` (`%`, 95% CP) | Cap `d = 0.5` (`hi`) | Cap `d = 0.605` | All-det `k/n` (`%`, 95% CP) | Cap `d = 0.5` (`hi`) |
|---|---:|---:|---:|---:|---:|
| **Permian `≤7 d`** | `13/56` (`23.2%`, `13.0–36.4%`) | `20.9` (`32.8`) d | `17.3` d | `29/84` (`34.5%`, `24.5–45.7%`) | `31.1` (`41.1`) d |
| **Permian `8–21 d`** | `8/74` (`10.8%`, `4.8–20.2%`) | `9.7` (`18.2`) d | `8.0` d | `17/103` (`16.5%`, `9.9–25.1%`) | `14.9` (`22.6`) d |
| **Permian `22–60 d`** | `13/113` (`11.5%`, `6.3–18.9%`) | `10.4` (`17.0`) d | `8.6` d | `34/181` (`18.8%`, `13.4–25.2%`) | `16.9` (`22.7`) d |
| **Permian `>60 d`** | `48/512` (`9.4%`, `7.0–12.2%`) | `8.4` (`11.0`) d | `7.0` d | `99/717` (`13.8%`, `11.4–16.6%`) | `12.4` (`14.9`) d |
| **Permian `>7 d` pooled** | `69/699` (`9.9%`, `7.8–12.3%`) | **`8.9` (`11.1`) d** | — | `150/1,001` (`15.0%`, `12.8–17.3%`) | `13.5` (`15.6`) d |
| **7 basins `>7 d` pooled** | `96/912` (`10.5%`, `8.6–12.7%`) | **`9.5` (`11.4`) d** | — | `209/1,308` (`16.0%`, `14.0–18.1%`) | `14.4` (`16.3`) d |

*Piecewise 45-day integral cap* (weighting `1–7 d` by `7`, `8–21 d` by `14`, `22–60 d` by `24`): `11.8 d` (`95% hi 19.8 d`) for Permian first detections (`>7 d` bins only: `10.2 d`, `hi 17.4 d`), `12.8 d` (`hi 19.4 d`) for 7-basin first detections (`>7 d` bins: `11.6 d`, `hi 17.6 d`), and `18.5–19.2 d` (`hi 25.2–25.5 d`) for all detection days. Thus **pooled `>7 d` first-detection 95% upper bounds (`11.1–11.4 d`) now exclude CARB's entire `11.73–14.67 d` 20-year range**, while gap-resolved upper bounds (`17.0–19.8 d`) and all-detection days still allow it. Every 100-year reading (`33.1–42.3 d`) remains well beyond every cap.

### 6.2 `POD50`-restricted and flux-weighted Lemma 1 (`150 m`, `>7 d`)

| Subset (`150 m`, `>7 d`) | Unweighted `k/n` (`%`, cap) | `q₀`-weighted hit (`%`, 95% boot, cap) | Flux ratio `Σq_next/Σq₀` (`%`, 95% boot, cap) |
|---|---:|---:|---:|
| **Permian `q₀ > 0`** (`n = 699`) | `69/699` (`9.9%`, `8.9 d`) | `10.7%` (`7.3–14.4%`, `9.6 d`) | **`9.3%`** (`6.6–12.2%`, **`8.4 d`**) |
| **Permian `q₀ ≥ 1×POD50_next`** (`n = 488`) | `49/488` (`10.0%`, `9.0 d`) | `10.8%` (`7.1–15.2%`, `9.8 d`) | **`7.6%`** (`5.0–10.7%`, **`6.8 d`**) |
| **Permian `q₀ ≥ 2×POD50_next`** (`n = 290`) | `34/290` (`11.7%`, `10.6 d`) | `11.9%` (`7.4–17.0%`, `10.7 d`) | **`7.2%`** (`4.6–10.3%`, **`6.4 d`**) |
| **Permian `q₀ ≥ 4×POD50_next`** (`n = 119`) | `21/119` (`17.6%`, `15.9 d`) | `14.8%` (`8.1–23.2%`, `13.4 d`) | **`7.8%`** (`4.0–12.4%`, **`7.0 d`**) |
| **7 basins `q₀ ≥ 1×POD50_next`** (`n = 662`) | `73/662` (`11.0%`, `9.9 d`) | `10.7%` (`7.6–14.0%`, `9.6 d`) | **`7.8%`** (`5.8–10.2%`, **`7.1 d`**) |
| **Permian all-det `>7 d`** (`n = 1,001`) | `150/1,001` (`15.0%`, `13.5 d`) | `15.1%` (`12.0–18.5%`, `13.6 d`) | `14.9%` (`11.8–18.5%`, `13.4 d`) |

When Corollary 3's precondition (`q₀ ≥ POD50_next`) is enforced directly, **binary recurrence stays `10.0–11.0%` (`9.0–9.9 d`)** and **flux-weighted persistence `Σq_next/Σq₀` falls to `7.6–7.8%` (`6.8–7.1 d`, 95% bootstrap upper `9.2–9.6 d`)**. Even for `≥4×POD50_next` plumes (`17.6%` binary, `14.8%` `q₀`-weighted hit), `Σq_next/Σq₀ = 7.8%` (`7.0 d`) — `44%` of the unweighted hit rate and `53%` of the `q₀`-weighted hit rate. This is a diagnostic of average first detections; confirmed leaks may persist longer.

### 6.3 Plume-drift / grouping-radius curve (`50–2,000 m`) with shifted controls

Re-clustering Permian `1B2` plumes identically to `recurrence.py` at each radius `r`, and subtracting a 20-trial `5 km` random-azimuth shifted negative control evaluated on **each radius's own anchors** and exact next-clear-pass dates (`2 km` control also shown for `r ≤ 1,000 m`):

| Radius `r` | Scored `n` | All-gaps raw (`c5k` / `c2k`) | All-gaps excess (cap) | `>7 d` raw (`k/n`, `c5k`) | `>7 d` excess (cap, `95% hi`) | `Σq_next/Σq₀` (`>7 d`) |
|---:|---:|---:|---:|---:|---:|---:|
| `50 m` | 889 | `5.6%` (`0.0%` / `0.0%`) | `5.6%` (`5.1 d`) | `4.9%` (`40/824`, `0.0%`) | `4.9%` (`4.4 d`, `hi 5.9 d`) | `3.9%` |
| `100 m` | 795 | `9.4%` (`0.0%` / `0.0%`) | `9.4%` (`8.5 d`) | `9.0%` (`66/736`, `0.0%`) | `8.9%` (`8.1 d`, `hi 10.1 d`) | `8.3%` |
| `150 m` | 755 | `10.9%` (`0.0%` / `0.0%`) | `10.8%` (`9.8 d`) | `9.9%` (`69/699`, `0.0%`) | `9.8%` (`8.9 d`, `hi 11.1 d`) | `9.3%` |
| `300 m` | 709 | `12.1%` (`0.3%` / `0.2%`) | `11.8%` (`10.7 d`) | `11.0%` (`72/655`, `0.3%`) | `10.7%` (`9.6 d`, `hi 12.0 d`) | `10.4%` |
| `500 m` | 682 | `12.6%` (`0.6%` / `0.5%`) | **`12.0%` (`10.8 d`)** | `11.3%` (`71/630`, `0.6%`) | **`10.7%` (`9.6 d`, `hi 12.0 d`)** | `11.2%` |
| `1,000 m` | 628 | `13.4%` (`2.0%` / `2.6%`) | `11.3%` (`10.2 d`) | `12.2%` (`71/580`, `2.1%`) | `10.1%` (`9.1 d`, `hi 11.7 d`) | `12.3%` |
| `2,000 m` | 516 | `17.2%` (`8.3%` / —) | **`9.0%` (`8.1 d`)** | `16.0%` (`76/474`, `8.5%`) | **`7.5%` (`6.8 d`, `hi 10.0 d`)** | `17.2%` |

**Result:** Raw `2,000 m` re-clustering raises recurrence to `17.2%` (all-gaps) / `16.0%` (`>7 d`), **but `8.3–8.5%` is random neighboring-pad coincidence**. After subtracting the `5 km` shifted control, **excess recurrence peaks at `500 m` (`10.8 d` all-gaps, `9.6 d` `>7 d`) and falls to `8.1 d` / `6.8 d` at `2,000 m`** — never reaching CARB's `11.73–14.67 d` 20-year reading at any radius (even the `>7 d` excess `95% hi`, `10.0–12.0 d`, excludes AR4 `GWP₂₀ = 72`'s `13.7–14.7 d` everywhere). *Caveat:* on un-reclustered **fixed `150 m` anchors** (`≥1` plume within `r`, allowing adjacent anchors to double-claim dense pads), `2,000 m` hits `25.6%` raw / `17.2%` excess (`15.5 d`), and annular density (`2,569` later clear pass pairs) falls sharply from `636×` background (`0–50 m`) and `102×` (`50–150 m`) to `14.8×` (`150–300 m`), `7.1×` (`300–500 m`), `2.7×` (`500–1,000 m`), and `1.6×` (`1,000–2,000 m`) relative to `2–5 km` (`0.00904 plumes/pass·km²`). That confirms real local plume drift plus dense Permian pad clustering at `150–500 m`, while `5 km` shifts occasionally step off dense pad clusters (making `c5k` conservative).

### 6.4 Pre-2027 notice-program baselines (no facility names or coordinates)

| Basin (Status) | `150 m` Next Pass (`%`, 95% CP) | All Later (`%`) | `500 m` Next Pass | Med Gap / `POD50` | `E[q_next]` | `n`/arm (`-50%`, 80% pwr) |
|---|---:|---:|---:|---:|---:|---:|
| **Permian NM** (proposed rule, Dec 2026) | `25/212` (`11.8%`, `7.8–16.9%`) | `66/856` (`7.7%`) | `25/197` (`12.7%`) | `105 d` / `240 kg/h` | `75.6 kg/h` | `363` |
| **Permian TX** (comparison) | `57/543` (`10.5%`, `8.0–13.4%`) | `178/1,713` (`10.4%`) | `61/485` (`12.6%`) | `101 d` / `292 kg/h` | `76.3 kg/h` | `413` |
| **Permian total** | `82/755` (`10.9%`, `8.7–13.3%`) | `244/2,569` (`9.5%`) | `86/682` (`12.6%`) | `101 d` / `262 kg/h` | `76.1 kg/h` | `398` |
| **Denver–Julesburg CO** (notice Dec 2026) | `0/12` (`0.0%`, `0.0–26.5%`) | `2/42` (`4.8%`) | `0/12` (`0.0%`) | `42 d` / `333 kg/h` | `0.0 kg/h` | — |
| **San Joaquin CA** (active CARB) | `5/42` (`11.9%`, `4.0–25.6%`) | `22/347` (`6.3%`) | `3/36` (`8.3%`) | `35 d` / `122 kg/h` | `57.0 kg/h` | `360` |
| **Eagle Ford TX** | `15/88` (`17.0%`, `9.9–26.6%`) | `32/183` (`17.5%`) | `17/84` (`20.2%`) | `90 d` / `276 kg/h` | `196.9 kg/h` | `240` |
| **Haynesville LA/TX** | `3/26` (`11.5%`, `2.4–30.2%`) | `9/56` (`16.1%`) | `3/23` (`13.0%`) | `122 d` / `568 kg/h` | `65.8 kg/h` | `372` |
| **Anadarko OK/TX** | `6/45` (`13.3%`, `5.1–26.8%`) | `10/169` (`5.9%`) | `6/45` (`13.3%`) | `35 d` / `504 kg/h` | `83.4 kg/h` | `317` |
| **Appalachia PA/WV/OH** | `1/21` (`4.8%`, `0.1–23.8%`) | `1/28` (`3.6%`) | `2/21` (`9.5%`) | `116 d` / `501 kg/h` | `14.0 kg/h` | `953` |

Permian NM and TX are statistically indistinguishable pre-notice (Fisher $p = 0.6043$), providing a clean quasi-experimental baseline for 2027. Detecting a `50%` drop in NM recurrence (`11.8% → 5.9%`, two-sided `α = 0.05`, `80%` power) requires `~363` scored sources per arm, whereas Denver–Julesburg currently has only `12`.

*AI-assisted analysis of public Carbon Mapper STAC scenes and plumes (`duration_catalog.py`, `20 December 2026`); not independently human-reviewed. No avoided mass, adoption, or notice effect is inferred.*

## Handoff

* **Project folder:** `projects/methane-repairs/` (this note and `duration.py`).
* **GLOBAL.md:** the Methane repairs row and evidence entry P2, updated in the same commit.
* **Next:** (1) ~~rerun `recurrence.py` with first-detection gap bins, a POD50-restricted variant and grouping radii between 150 m and 2,000 m with shifted controls~~ — **done in §6** ([`duration_catalog.py`](duration_catalog.py)); next, re-score `2027` Permian NM vs TX and CO DJ passes as they accumulate against §6.4's pre-2027 baselines (note `~363` sources/arm needed for `-50%` at `80%` power); (2) pair post-notice passes with dated operator operating state and confirmed-leak repair logs (to test whether confirmed leaks persist longer than average first detections); (3) if CARB publishes the duration behind its 20-year figure, compare it with §2 and §6.1–6.2.
