# Blind rebuild: steel slag on a shore

31 December 2026. **Blind rebuild by a second AI session; desk work only.** No measurement and no expert review. The model and [`frozen.csv`](frozen.csv) were finished at 04:17 KST, before anything under `routes/` outside this folder was opened. Run `python3 -B replication.py`; it writes [`results.csv`](results.csv) and [`comparison.csv`](comparison.csv). Sources: [`sources.csv`](sources.csv). Tags: [S] read, [D] derived, [A] assumed, [U] search excerpt. Storage class A. 2025 USD, but mine-haul and fee inputs inherited from the study are not restated.

## Answer

No case reaches $5 per net tonne, at about 1 Mt CO2 a year, on either model.

| $/net t | Worst | Central | Favorable |
|---|---:|---:|---:|
| Blind, ten years, not discounted | no net removal | 299 | 24 |
| Blind, ten years, 7.5% time charge | no net removal | 491 | 32 |
| Study, not discounted | 132 | 34 | 12 |
| Study, discounted | 163 | 42 | 14 |
| Reconciled, not discounted | no net removal | 796 | 50 |
| Reconciled, discounted | no net removal | 1,213 | 61 |

Blind cases: worst is 20 mm gravel (3% dissolves in ten years), central 5 mm crushed slag (32%), favorable 2 mm sand (88%). The reconciled column keeps my cost lines and takes the study's gravel shares (3.6 / 15 / 50%), uptake (0.7 / 0.7 / 0.8), alkalinity (10.7 eq/kg) and time profile.

**Deciding input.** How much of the slag dissolves in ten years, which is grain size times an unmeasured surface rate. In the blind central case, rate or size alone moves the result from thousands of dollars or no removal down to about $190-270. Second is the cost of getting a tonne onto the shore, which sets the gap with the study.

**What a favorable case needs.** Even if all the slag dissolved at once, $5 needs the whole handling cost at or below $0.93 per tonne of slag [D]. With free haul and loading but my other favorable lines it is still $15. So it needs slag already at the water's edge, free, unused, needing no crushing or placing, nearly fully dissolving, and not otherwise reacting.

## Blind model in brief

- **Slag.** US sales 16 Mt a year, all-slag mean $40/t, some steel slag worth cents [S, USGS]. World steel slag 190-290 Mt [S]. Price charged $20 / 5 / 0.
- **Chemistry.** 8 / 10 / 12.7 mol alkalinity per kg; Moras 2024 measured 12 with 50-200 um grains [S]. Uptake 0.7 / 0.8 / 0.85. Carbonate crust keeps 75 / 90 / 100% [A].
- **Kinetics.** Shrinking sphere, surface retreat 10 / 30 / 50 um a year [A]. I found no multi-year seawater measurement on coarse slag.
- **Operations.** Truck $0.18/t-km [D from ATRI], barge or rail $0.03 [A]; haul 100 / 150 / 30 km; processing, placing and re-working $12 / 7 / 5 per t [A].
- **Baseline.** 30 / 12 / 5 kg CO2/t taken up anyway, plus 30 / 5 / 0 for the lost present use [A, informed by a heap at about 3%].
- **Overhead, monitoring, registry.** 25 / 15 / 10% on operations; $20 / 7 / 3 per net tonne [A, U].
- **Site.** A 0.1 m layer 50 m wide: central needs 13 Mt of slag a year, about 1,300 km of new shore each year; favorable 2.5 Mt and 250 km [D on A]. That exceeds US slag sales in the central case.
- **Ecology.** GB coastal deposits (mostly blast-furnace slag) leached little Cr and V in seawater [S]. Fresh fine steel slag on a shore is not covered by that.
- **Law.** The draft research framework says no financial gain should arise directly from an experiment [S]. Sale of removal credits does not fit a research permit. National waste and coastal permits were not checked.
- **Grinding.** At central prices, 0.1 mm slag gives about $155 (time-charged), if it stayed in place and in contact with water.

## Where we differ by more than a quarter

| Input or result | Blind | Study | Better supported |
|---|---|---|---|
| Load and haul, $/t slag | 17.2 / 7.5 / 2.9 | 1.31 | **Mine.** The $1.31 is the Baptiste in-pit haul: Table 21-17, with cycle times of about 6-10 minutes [S, reopened]. At the study's own $0.336/t-km, $1.09 buys about 3 km. It is not a haul from a steel mill to a shore. A site next to the water could approach it. |
| Processing, placing, re-working | 12 / 7 / 5 | 0 | Mine, though the levels are assumed. Gravel does not place itself. |
| Slag price | 20 / 5 / 0 | 0 | Zero holds only for unused slag. My levels are assumed. |
| Baseline and lost use | 60 / 17 / 5 kg/t | 0 | Study's haul audit is right that additionality must be argued case by case; zero is the generous end. |
| Gravel share in ten years | 3 / 32 (crushed) / 88% (sand) | 3.6 / 15 / 50% | **Study.** It used a 44-day lump-slag seawater test showing crusting (Matsuda 2019), which I did not find. I did not reopen it. My crushed and sand cases are a different design with less support. |
| Uptake | 0.7 / 0.8 / 0.85 | 0.7 / 0.7 / 0.8 | Study (modeled range 0.6-0.8). Under a quarter. |
| Monitoring and registry, $/net t | 20 / 7 / 3 | 3.21 | Neither is measured. No protocol price for shore placement was found. |

Bridge for the study's central case [D]: $34 as published; $179 with a 150 km coast haul and loading; $343 adding crushing, placing and re-working; $460 adding $5 slag; $796 with my overhead, monitoring, emissions and baseline. It grows so fast because 15% reaction leaves only 49 kg CO2 per tonne of slag, so each $1 per tonne of slag costs about $23 per tonne of CO2.

The reconciled worst case has no net removal because a 100 km truck haul and the baseline exceed the 12 kg CO2 that 3.6% reaction yields.

## The study's statements

1. **"Shore slag does not reach $5 on documented, central or favorable values": holds**, with more margin than stated.
2. **"The ten-year reaction share of gravel slag in seawater is a judgment, not a measurement": holds.** I found nothing that measures it.
3. **"$12 is the favorable case": does not hold as an all-cost figure.** It omits processing and placing and uses a few-kilometre mine haul. With the study's 50% share and my favorable lines it is $50 ($61 discounted). With processing and placing set back to zero it is $20. My own $24 comes from a finer grain (sand, 88%), not from gravel. $12 is best read as a lower bound for a site with slag already beside the shore.

The same $1.31 haul enters the study's $132 and $34, which are therefore also low. The $3.7 free-haul figure was not rebuilt line by line.

## Limits

Short searches. Most cost levels are my assumptions, so the reconciled central figure of $796 shows sensitivity and should not be quoted as an estimate. The defensible statement is "tens of dollars at the very best, hundreds likely". The London Protocol text, Matsuda and He & Tyka were not reopened.
