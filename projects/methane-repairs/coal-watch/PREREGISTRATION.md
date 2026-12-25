# Test fixed in advance: does high-rate venting at Chinese coal mines fall after 1 April 2027?

25 December 2026. Written by an AI session before any data after 25 November 2026 were public. No independent review. Not lodged with any registry; the date rests on this repository's history.

**Everything below is fixed. Later sessions may add analyses, but must label them "not planned" and report the planned ones first.**

**A second AI session [amended the test](#amendments-before-the-event) on 25 December 2026, before any look in an unfinished window was public. Where the two differ, the amendments govern.** The original wording is left as written.

## Hypothesis

If [GB 21522-2024](../../potent-gases/COAL_GAS.md) is enforced at existing mines from 1 April 2027, plumes of 430 kg/h or more become rarer at sources seen before that date. The limit covers vents of drained gas. It does not cover ventilation shafts, so those should not change. **We cannot tell the two apart for almost any source, so the test is on all baseline sources together.** The effect it looks for is therefore diluted: even full compliance would silence only the drainage vents among them.

## Baseline sources, frozen

[`baseline_sources.csv`](baseline_sources.csv), SHA-256 `f4dde33cc64e441db89cc9845d72652a713b343b0474f81b509630d706be8e92`. The code refuses to run if the file changes.

- **Rule.** A source is a group of coal-tagged methane plumes whose centre lies within 300 m. It enters a list if plumes of 430 kg/h or more were published on three or more dates before that list's cut-off. The number in each list column is its median rate before the cut-off.
- **Four lists**, because picking sources for being active makes a later fall certain: some stop for ordinary reasons. Each comparison year has a list chosen before that year began.

| List | Cut-off | Sources in China | Outside China |
|---|---|---:|---:|
| `interim_placebo_list` | 1 April 2025 | 69 | 55 |
| `interim_list` | 1 April 2026 | 187 | 150 |
| `final_placebo_list` | 26 November 2025 | 144 | 136 |
| `final_list` | 26 November 2026 | 249 | 205 |

## Primary statistic

- **Look.** One satellite on one UTC day; frames of the same pass are merged. It counts if it is a Tanager look, a frame has scene cloud of 25% or less, and Carbon Mapper's own detection model for that scene gives at least an even chance of seeing the source at its frozen median rate.
- **Outcome.** 1 if a methane plume of 430 kg/h or more, whatever its sector tag, was published within 300 m on that pass (nearest source wins); 0 if none was. A look whose plume has no rate is left out.
- **Change at a source.** Share of 1s after, minus share before, for sources with looks on both sides. Weight: n₁n₂/(n₁+n₂).
- **Main arm and placebo arm.** The same seasons one year apart, across the start date and a year earlier.

| Plan | Main arm | Placebo arm | Run on or after |
|---|---|---|---|
| Interim | Apr–Aug 2026 against Apr–Aug 2027 | Apr–Aug 2025 against Apr–Aug 2026 | 15 October 2027 |
| **Final** | 26 Nov 2026–31 Mar 2027 against 26 Nov 2027–31 Mar 2028 | the same dates one year earlier | 15 May 2028 |

**The primary statistic is the weighted mean change in the main arm minus that in the placebo arm.** The final plan decides. The interim is an early reading and is reported whatever it shows.

**Test.** Sources are summed in cells of 0.25°, since neighbours share scenes and weather. Cells are dealt at random to the two arms 20,000 times, keeping each arm's number of cells. The statistic is the difference divided by its standard error. The p-value is one-sided. The test assumes that without the standard, cells in the two year-pairs would be interchangeable and independent. It is a randomisation test, exact only if both hold. In simulation with no effect it gave p below 0.05 in 4% to 5% of runs.

## What each result will mean

- **Visible fall:** p below 0.05 in the final plan. Report the difference with its 90% interval. Call it "consistent with the standard", not caused by it.
- **No visible effect:** p of 0.05 or more. Report the 90% interval and state the largest fall it leaves possible. This is **not** evidence that mines ignore the standard, because most plumes may come from exempt shafts.
- **Undecided:** fewer than 15 cells in either arm of the final plan.
- **Doubtful:** the control outside China shows a fall as large as China's with p below 0.05. Then a change in sensors or processing is the likelier cause.

## Secondary statistics, all printed by the code

1. Looks with a 90% chance or better at the source's usual rate.
2. Looks with an even chance at 430 kg/h, the same for all sources.
3. All clear Tanager looks.
4. Any published plume, whatever its rate.
5. Plumes without a rate counted as below, then as above, 430 kg/h.
6. Tanager 1 only.
7. **Control:** the same two arms at coal sources outside China, chosen by the same rule. These include open-cut mines, so they check sensors and processing, not mining.
8. Median rate among plumes of 430 kg/h or more.
9. Sources "switched off": at least half of three or more looks before, none of three or more after.
10. **By type, if a map can be had.** Match each source to the nearest feature within 300 m in Global Energy Monitor's "Coal Mine Boundaries and Methane Sources", using the newest release dated before 1 April 2027. Drainage stations should fall and ventilation shafts should not. Fix the matches before reading any plume after that date. If at least 20 sources of each type match, report this beside the primary result.

No correction for many tests is made; secondary results cannot replace the primary one.

## Known threats and how they are handled

| Threat | Handling |
|---|---|
| New satellites | Count if Carbon Mapper publishes a detection model for the scene; Tanager only. Repeat with Tanager 1 alone |
| Changed sensitivity or reprocessing | Pull all years afresh on one day; the per-scene model screens looks; control outside China |
| Cloud | Scene cloud 25% or less. This is per scene, so some sources will sit under cloud in a "clear" scene |
| Season, wind | Same calendar months on both sides; wind enters the detection model |
| Coal output | Not adjusted. Report Shanxi's raw coal output for the four windows beside the result |
| Publication delay | Half of 2026 plumes appeared within 30 days and 95% within 41, but one took 246. Hence the waiting time. Repeat three months later and report both |
| Early compliance | Falls before April 2027 shrink the final contrast. Report the shares for every season since 2025 |
| Sources that stop for ordinary reasons | Placebo arm |
| Fan and pump station side by side | They merge into one source, and stopping one may leave the other above 430 kg/h. This hides compliance |

## Power

Simulated with `coal_watch.py power`: cells are redrawn from real changes between April–August 2025 and 2026 (19 cells), and in the main arm each source stops entirely with chance f. Entries are the chance of p below 0.05.

| Share of sources that stop | Fall in share of looks | Interim, Oct 2027 (27 and 10 cells) | **Final, May 2028 (26 and 26)** | Final with twice the cells |
|---:|---:|---:|---:|---:|
| 0 | 0 | 4% | 4% | 5% |
| 10% | about 8 points | 17% | 27% | 36% |
| 17% | 12–14 | 31% | **49%** | 71% |
| 25% | 19–20 | 49% | 73% | 94% |
| 36% | 26–29 | 68% | **93%** | 99% |
| 50% | 38–40 | 86% | 99% | 100% |

**So the interim can reliably see only a stop at nearly half of all sources, and the final at more than a quarter.** The 17% and 36% rows matter: they are the two published hints of how much could be drained gas ([README](README.md)). Partial compliance would be harder to see. The simulation has only 19 real cells to draw on, 300 runs a row, and assumes the look rate of 2026 continues.

## Dry run

The code was run on data from before the standard. From April–August 2025 to the same months of 2026, the share fell by 9 points at the 69 placebo sources (p = 0.19). At the 187 sources of the interim list, chosen partly *because* they were active in between, it fell by 11 points with p = 0.04. **Without a placebo, ordinary turnover would have been read as an effect.** Outside China the same comparison fell by 30 points or more.

## Command

`python3 coal_watch.py pull --cache DIR`, then `python3 coal_watch.py test --cache DIR --plan final` (or `interim`).

## Amendments before the event

25 December 2026. AI check by a second session, without independent review. The newest scene and plume in a fresh pull (12:12 UTC) are dated 25 November 2026. The baseline file and its hash are unchanged. The amender had seen the dry run.

**The main correction: the test as first written would report a fall that is not there more often than one time in twenty.** The placebo arm's "after" window and the main arm's "before" window are the same looks (final: winter 2026-27; interim: April to August 2026). Luck in that window moves the two changes in opposite directions, but dealing cells to arms treats them as independent. The "4% to 5%" above came from a simulation that drew the arms independently, so it could not show this.

| Simulated with no effect, final plan, share of p below 0.05 | First written | Amended |
|---|---:|---:|
| Weather noise and ordinary stops (`coal_watch.py power`) | 6.7% | 4.4% |
| Ordinary stops, no weather noise | 5.9% | 3.9% |
| Neither | 8.5% | 5.9% |

1. **Primary p-value.** Each cell keeps both arms. Its contribution to the difference, measured against the pooled mean change of both arms, gets a random sign, 20,000 times, seed 20261225; one-sided. The statistic (main change minus placebo change) is unchanged. The first test's p is printed beside it and decides nothing.
2. **90% interval.** Cells are resampled with both arms together. "The largest fall it leaves possible" is the interval's lower end.
3. **Verdict order** for the final plan: (a) *undecided* if either arm has fewer than 15 cells with looks on both sides; (b) else *no visible effect* if p is 0.05 or more; (c) else *doubtful* if either guard below trips; (d) else *visible fall*.
4. **Guards.** Control: the same difference at sources outside China is at least as negative as China's, with p below 0.05 by the same test. Sensitivity (new): the same difference, computed on Carbon Mapper's modelled chance of detecting each source at its frozen rate over the primary's looks, is a fall of 0.05 or more. This catches a change of sensors or viewing conditions that the screen lets through. Between April to August 2025 and 2026 that chance rose from 0.95 to 0.98 at the China placebo sources.
5. **Deciding run.** The first complete pull started on or after 15 May 2028 (interim: 15 October 2027) decides. The repeat three months later is reported and cannot change the verdict. Use `coal_watch.py` with SHA-256 `140c7f92167d2bdac090fc3d20c1b1d59e900d215ea48197b7d16563db88cc4e`. Change it only to keep the download working, and list each change. Runs with `--windows` are not planned analyses.
6. **If detection models vanish.** If fewer than 90% of clear Tanager looks at listed China sources have one in any of the four windows, the primary and the control use all clear Tanager looks (secondary 3).
7. **Definitions, unchanged but spelled out.** Looks come from scenes the catalogue lists as intersecting the frozen source point. A listed pass with no plume record within 300 m counts as no detection. A plume from any frame of a counted pass counts. A pass's rate is its largest plume. Plumes go to the nearest of all frozen sources, listed in that column or not. A cell is the floor of longitude and latitude divided by 0.25.

**Power is lower than stated above.** With the shared window, the amended test, and the simulation's own assumptions (per-source high share drawn from Beta(6, 1), 8% of sources stopping each year for ordinary reasons, weather noise):

| Share of sources that stop | Interim (27 and 10 cells) | Final (26 and 26) | Final with twice the cells |
|---:|---:|---:|---:|
| 0 | 4% | 4% | 4% |
| 10% | 13% | 17% | 24% |
| 17% | 22% | **32%** | 49% |
| 25% | 36% | 50% | 77% |
| 36% | 60% | **77%** | 96% |
| 50% | 82% | 94% | 100% |

**Not handled by any rule above.** A mine that moves its venting more than 300 m away looks like a stop. So does Carbon Mapper ceasing to publish Chinese plumes while still listing scenes; the control outside China would not show it. A fall much larger than the drained share of what satellites see (0% to 36% on borrowed figures) should be taken as a sign of some other cause: coal output, publication or sensors.
