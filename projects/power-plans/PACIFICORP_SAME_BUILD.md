# Two PacifiCorp cases share one build plan

25 December 2026. AI check of public files, without independent expert review. Nothing has been sent.

**PacifiCorp's draft 2027 plan tests what happens without its new nuclear plant, Kemmerer Unit 1, and separately what happens if the Hunter coal plant closes. The two cases add exactly the same new wind, solar, gas, geothermal, efficiency and batteries in every year. The losses being replaced are very different, so the new resources in one case were probably not chosen separately. The evidence leans towards the no-Kemmerer case.**

This matters because the plan offers that case as a guide to what to build [if Kemmerer never operates](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=258). Before risk and end-effect adjustments, it costs $3.17 billion more than the main plan, the second-highest of the 11 eligible cases in the [draft results](PACIFICORP_WORKPAPERS.md) (Table 9.1). With those adjustments it is the highest of the ten cases that have a figure; Hunter Retire has none.

## What the files show

- **The plan's text repeats itself.** Both the [no-Kemmerer page](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=236) and the [Hunter page](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=239) report 185 MW more solar in 2030, 595 MW more in 2031, 575 MW more eight-hour storage in 2031 and 286 MW more gas overall.
- **The build plans match.** Of 1,206 resources followed for 20 years, 11 differ: Hunter's six entries, Kemmerer's three, Jim Bridger 3 and one winter market purchase. Between the Hunter case and the main plan, 146 of 1,209 differ.
- **No other pair does this.** We compared new wind, solar, gas, geothermal, efficiency, demand response and batteries by year across 13 final-phase dispatch files. Among the 78 pairs, only this one matches. The next closest differs in 80 of 160 yearly totals.
- **The dispatch files agree.** Under medium and high gas prices, new-resource capacity is the same in both cases, apart from nuclear, the winter market purchase and a gap of up to 5 MW in the Longhorn group.
- **Not everything matches.** The two runs choose different transmission and grid-connection upgrades and have different power flows. They therefore appear to have been solved separately, even though the new resources are the same.

| Case | What is lost | Coal closed |
|---|---|---|
| Hunter Retire | 1,158 MW of coal from 2031 | Hunter 1–3 |
| No Kemmerer Unit 1 | 321 MW of nuclear and 179 MW of storage from 2032 | Jim Bridger 3, from 2033 |

## Why the no-Kemmerer case looks like the copy

- **The timing fits Hunter.** Hunter closes on 1 January 2031, the year the storage and much of the solar arrive. Kemmerer enters the model in 2032. This is weak evidence alone, because the contract expects Kemmerer in fall 2031.
- **Earlier runs differed.** In the first and last early Hunter runs, the model chose 1,502 and 949 MW of long-duration storage by 2031. In the first and last early no-Kemmerer runs, it chose 19 and 21 MW.
- **The no-Kemmerer final run came later,** judging by its run number (345582 against 343510).

**Evidence the other way:** Jim Bridger 3 also retires in 2033 in the first early no-Kemmerer run (though not the last), but not in the Hunter case. That choice seems to belong to the no-Kemmerer case.

This is inference. PacifiCorp may have reused the build on purpose, but the plan says the no-Kemmerer case ["optimizes resource selections"](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=236), and we found no note of any reuse.

**A smaller mismatch:** the same page says Jim Bridger unit 2 retires in 2033. The build plan retires unit 3.

## What we cannot say

We do not know what a separate run would choose or cost. A build made for the case should in principle cost no more than a borrowed one, so $3.17 billion may be too high. This does not show that Kemmerer is a bad choice, or that the main plan is wrong.

## Question to ask

> The final No Kemmerer Unit 1 and Hunter Retire portfolios (long-term runs 345582 and 343510) select the same new resources in every year. Was each optimized on its own? If not, will PacifiCorp rerun the affected case and correct its cost before the 31 March filing?

PacifiCorp's next [public meeting](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/PacifiCorp_2027_IRP_PIM_11.pdf#page=90) is on 6–7 January 2027.

## Independent check, 25 December 2026

This check was done by a separate AI session, not an expert.

- **Matched:** the 11 differing resources, the capacities and start years in the table, the early-run storage figures, and the repeated text in the plan. A search of Volume I found no statement that either case reuses the other's build. Chapter 8 does describe locking resource choices between modeling stages, for large new loads, but does not link this to these cases.
- **Changed:** the cost ranking (Base HH is higher, at $3.23 billion, before adjustments), the wording on dispatch files and timing, and the strength of the conclusion. The transmission differences and the Jim Bridger 3 evidence were added.
- **Added afterwards by the first session:** the comparison of 78 pairs, the run-number point, and a check of the ZIP's file list, which labels the early runs P0 to P12 (Hunter) and P0 to P3 (no Kemmerer). We opened the first and last of each.
- **Not checked:** the other volumes, the public meeting date, and PacifiCorp's reasons.

## Reproduce

The files are in the [draft workpapers ZIP](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/studies-support/2027%20IRP%20Draft%20Workpapers.zip), folder `LT`: `PhaseIII-HunterRetire.2606MN.MN.343462 - 343510 v45.8.xlsb`, `PhaseIII-NoKU1.2606MN.MN.343464 - 345582 v46.2.xlsb` and, for the main plan, `PhaseIII.2606MN.MN.340387_2 - 341163 v40.5.xlsb`. Run [pacificorp_same_build.py](pacificorp_same_build.py) on them in that order. It takes a few seconds.
