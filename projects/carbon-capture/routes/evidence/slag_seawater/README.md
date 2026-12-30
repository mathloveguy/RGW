# Slag and lime in seawater: what has been measured

31 December 2026. AI desk reading and AI calculation; nothing was measured and no expert has reviewed it. Question: how much of test [S1](../../tests/README.md) is already published? Rows: [`measurements.csv`](measurements.csv). Sources: [`sources.csv`](sources.csv). Numbers: `python3 -B slag_seawater.py`. Tags: [S] read in an opened source, [D] derived in the script, [A] assumed, [U] unverified, [N] sibling note.

Yardstick: the study's "100 % reaction" is 0.4 t CO2/t slag, or 10.7 eq/kg at 0.85 mol CO2/eq [D]. S1's kill mark of 1.75 eq/kg is 16 % of that; the shore case's 30 % is 3.2 eq/kg [D].

## Findings

1. **S1's exact quantity was not found, but a 44-day test of lump slag exists** (corrected by the check). [Matsuda 2019](https://www.jstage.jst.go.jp/article/tetsutohagane/105/4/105_TETSU-2018-092/_pdf) kept 1-3 cm converter slag under flowing natural seawater. Release faded within a day, a magnesium hydroxide and carbonate crust spread through the bed, and the used slag released alkali at 0.03-0.38 of the fresh rate [S]. It reports rates, not cumulative yield, so the kill mark is still untested.
2. **What bears on it points below 1.75 eq/kg.** This is an extrapolation, not a result [D on A]; tumbled 1 cm slag could come close.
3. **Milled slag is largely answered.** 8-13 eq/kg at trace doses, within 2 days to a week [S, D]. S1's milled positive control is mostly done.
4. **Trace-dose slag tolerated more than lime did** before carbonate precipitated (lab, filtered or natural seawater) [S].
5. **Nothing was found for ladle slag in seawater**, on which the favorable no-grinding outfall case rests.

## Dissolution

| Slag, grain size | Dose, time | Alkalinity, eq/kg | Share of 10.7 | Source |
|---|---|---:|---:|---|
| Converter, 50-200 um | under 45 mg/kg, about 7 d | 12.7 [S] | 119 % [D] | [Moras 2024](https://www.frontiersin.org/journals/climate/articles/10.3389/fclim.2024.1396487/pdf) sec. 4.1 |
| Electric arc, 50-200 um | same | 11.2 [S] | 105 % [D] | same |
| Blast furnace, 50-200 um | 607 mg/kg, 28 d | 0.38 [D on S] | 4 % | same, Fig. 2 |
| Converter, 150-250 um | 38 mg/L, 6 d / 22 d | 6.9 / 9.5 [D on S] | 65 / 89 % | [Guo 2024](https://bg.copernicus.org/articles/21/2335/2024/bg-21-2335-2024.pdf) |
| Converter, under 44 um | 2 mg/L, 48 h, natural seawater | 8 [S] | 75 % | [Guo 2025](https://www.nature.com/articles/s43247-025-02248-7) |
| Converter, 13-26 mm | stirred flow reactor, 1 h run extrapolated to 6 h | about 0.05 [D on S, A] | 0.5 % | [Takeuchi 2015](https://www.jstage.jst.go.jp/article/isijinternational/55/10/55_ISIJINT-2015-137/_pdf) |

Cautions:
- Moras writes that the steel-slag alkalinity "can be attributed to fully dissolving" Ca and Mg taken as CaO and MgO. Its mean contents (Ca 387 +/-144 mg/g) give 23-26 eq/kg for converter slag, so 12.7 is about half [D]; at one standard deviation lower it is about 80 % [D]. The sentence may mean only that the contents suffice. This is a loose statement within a wide composition error, not a demonstrated error, and the measured alkalinity is unaffected. Read "100 %" as the milled-slag laboratory yield, not as complete reaction.
- **The lump-slag seawater data opened** are Japanese flow and channel experiments on transfer rates, not cumulative yield. In Takeuchi's reactor, 1 kg of 2 cm slag in 5 L, seawater replaced every 10 minutes and stirred, held pH near 8.57 from about 8.25 [S, Figs. 5-6]. With assumed carbonate constants that is about 9 meq/kg/h, or 0.2 eq/kg/day [D on A; 0.18-0.24 for inlet pH 8.2-8.3]. It cannot be carried to 30 days: free lime (3.65 %) supplies at most 1.3 eq/kg [D], and the run lasted an hour. The paper's printed transfer coefficients disagree between figures, so they were not used.
- Only part of a slag layer takes part in release ([Kato group, 2016](https://link.springer.com/article/10.1007/s40831-016-0107-z), abstract only) [S].
- Scaling the milled result (about 7 days at 0.125 mm) to 20 mm gives 0.2-0.8 eq/kg at 30 days: 8 % if surface-controlled, 2 % if diffusion through a reaction rind controls [D on A]. Porosity, cracking, disintegration or wave abrasion could raise it.
- Field analogs agree in direction but are not seawater tests: 3.6 % of capacity used at a capped heap, and 9-29 kg CO2/t in lumps after 30 years [N, [slag](../slag/README.md)].
- A UK leaching test (under 4 mm, mostly blast-furnace slag, 24 h) reached about pH 9 [S, [MacDonald 2024](https://link.springer.com/content/pdf/10.1007/s11356-024-33897-4.pdf)]. Its calcium figures are not usable as release, because removal of seawater's own calcium is not stated.

## Secondary precipitation

- Lime powder in filtered seawater: +250 umol/kg was stable; +500 ran away. CaO ended at -540 and Ca(OH)2 near -420 umol/kg [S, [Moras 2022](https://bg.copernicus.org/articles/19/3537/2022/bg-19-3537-2022.pdf)]. No precipitation at aragonite saturation about 5, runaway above 7; CO2 uptake can fall from about 0.8 to 0.1 mol per mol [S, abstract].
- Diluting a +500 dose 1:1 within a week held it at +205 to +230 umol/kg. A +2,000 dose diluted 1:7 held (+240) only if diluted within 1 hour; after a day it had fallen to -160 to -190 [S, sec. 3.5]. The authors call only the 10-minute and 1-hour dilutions suitable.
- Solids in general: net loss above +600 umol/kg added (magnesium hydroxide example). CO2-equilibrated solutions held up to +2,400 [S, [Hartmann 2023](https://bg.copernicus.org/articles/20/781/2023/bg-20-781-2023.pdf), abstract]. Without mineral particles the cited threshold is near saturation 12.3 [S, Moras 2022].
- Steel slag: no alkalinity drop in 28 days up to the +500 target, despite saturation above 7 [S, Moras 2024]. This was tumbled bottles at 21 C, not a particle-laden outfall or a slag bed.
- Brucite: water around dumped slag may turn cloudy with magnesium hydroxide [S, Takeuchi introduction]. No threshold was extracted.

The study's +400 to +500 umol/kg cap is thus supported for dispersed slag in clean lab water only. In the lime paper, adding quartz grains to stable carbonate-enriched water (saturation 9.2) set off the loss [S, sec. 3.4], so silty coastal water may not tolerate it. Use +250 as the safe value.

## CO2 uptake and time

Near-coast modelling gives 0.6-0.8 mol CO2 per mol alkalinity after 3-4 years; some sites take 8-10 years, and strong downwelling can lose half [S, [He & Tyka 2023](https://bg.copernicus.org/articles/20/27/2023/bg-20-27-2023.pdf), model]. The study's 0.6-0.85 is within or slightly above this; treat 0.85 as an upper case. Uptake is not immediate, and none of it was measured here.

## Metals

- Milled slag under 45 mg/kg: the nine elements screened stayed below Australian and New Zealand guideline levels. Manganese binds first for converter slag, at 149 mg/kg, about +1,900 umol/kg [S, Moras 2024, Table 1]. Vanadium was not among the nine.
- Crushed coastal slag, 10 L/kg, 24 h: seawater Mn up to 3.25 mg/L; Cr and V means under 0.006 mg/L [S, MacDonald 2024].
- V and Cr from fresh converter lumps over 30 days in seawater: not found.

## What already happens (baseline)

- UK: over 49 million m3 of iron and steel slag lie in coastal deposits [S, MacDonald 2024].
- Japan: converter slag is used in port and marine works; a steelmaker reports its studies found no significant seawater pH rise [S, [Nippon Steel](https://www.nipponsteel.com/en/tech/report/nssmc/pdf/109-03.pdf), developer claim]. No national sea-use tonnage was obtained (statistics booklet: 401).
- Korea: POSCO reports about 7,654 slag reef blocks [U, search excerpt]. No pH or alkalinity monitoring was found.
- No measurement of cumulative alkalinity release from any placed slag was found. Slag that would be placed in the sea anyway already releases whatever it releases: only the extra counts. New placement chosen for climate could claim more, but that rate is the unmeasured one.

## Law

- London Protocol Article 1.4.2.2: "Dumping" excludes "placement of matter for a purpose other than the mere disposal thereof", if not contrary to the Protocol's aims [S, [text](https://www.epa.gov/sites/default/files/2015-10/documents/lpamended2006.pdf)].
- The 2023 parties' statement names ocean alkalinity enhancement and says activities other than legitimate research "should be deferred" [S, [statement](https://wwwcdn.imo.org/localresources/en/OurWork/Environment/Documents/LC_LP/2023%20STATEMENT%20ON%20MARINE%20GEOENGINEERING.pdf)]. In October 2026 they adopted a research assessment framework for it [S, fetch summary of [IMO release](https://www.imo.org/en/mediacentre/pressbriefings/pages/imo-adopts-marine-geoengineering-frameworks-for-research-activities.aspx)].
- Granted: a US research permit (April 2025) to release sodium hydroxide in the Gulf of Maine [S, [EPA](https://epa.gov/ocean-dumping/loc-ness-project-overview-and-permitting-status)]. Refused: **no refusal was found**; a UK trial's status page returned 403.

Commercial placement of slag to remove CO2 therefore runs against the statement. The statement is not itself a permit rule; see the check for what is and is not covered.

## Inputs for the study's cases

Not recomputed here. These are judgments for the coordinator.

| Case | Central | Favorable | Class | Effect on the current assumption |
|---|---:|---:|---|---|
| Gravel slag on a shore, share of 10.7 eq/kg within a year | 5 % | 20 % | assumed, informed by extrapolation | 100 % favorable has **no evidence**; **no support** for 30 % central |
| Same, cumulative over ten years (added by the check) | 15 % | 50 % | assumed | land analog 3.6 %; monitoring must run ten years |
| Slag milled to about 40 um, dispersed in cooling water, share within days | 65 % | 100 % | lab for dissolution; assumed for an outfall | **Supports** the milled yield only if grains stay suspended for days; 100 um grains probably do not |
| Same, within plant residence (under 6 h) | unmeasured | unmeasured | none | S1's outfall question stays open |

5 % sits between the two 30-day scaling estimates; a year is longer, and abrasion is unmeasured.

## What still needs a laboratory

1. Converter and ladle slag at 5-30 mm, 30 days or longer, seawater renewed, with and without tumbling: alkalinity, DIC, Ca, crust on grains, V, Cr, Mn.
2. Fine slag at 10 minutes to 6 hours, and how fast it settles.
3. Any ladle slag at any size.
4. Bed or particle-rich precipitation thresholds.

S1 can shrink: keep the unground arms, cut the milled arm to one control, add abrasion and a longer endpoint.

## Limits

Searches were short and mostly in English; Japanese civil-engineering work on lump slag is the likeliest gap. Most numbers come from PDF text extraction. Could not open (first session): Tamaki 2013 (server error), the Japanese slag statistics booklet (401), the UK trial page (403). Kato 2016 was abstract only.

## Independent check (31 Dec 2026, second AI session)

AI check only; no measurement and no expert review. The script reran and all three CSVs reproduced before editing. I opened Moras 2024 and 2022, both Guo papers, Takeuchi, the He and Hartmann abstracts, the Protocol and the 2023 statement.

**Confirmed.** 10.7 eq/kg and 16 %; 12.72 and 11.18 eq/kg; 6.9 and 9.5 (the paper prints 9.6); 8 eq/kg in 48 h; the lime results at +250 and +500; slag stable for 28 days; uptake 0.6-0.8 after 3-4 years.

**Corrected above.** The missed 44-day lump test; Guo 2025's alkalinity was measured in natural, not artificial, seawater; the +2,000 dilution result was wrong for late dilution; the Moras criticism was too strong; the 6-hour gravel figure is a 1-hour run extrapolated.

**Gravel, rebuilt.** All [D on A] unless marked.
- *Fresh rate.* Matsuda's coefficients give 0.25-0.33 eq/kg/day in a stirred thin bed, close to the note's 0.18-0.24 from Takeuchi. After 44 days the rate is 0.007-0.13.
- *30 days from those rates.* One fresh day, then the aged rate: 0.5-1.6 eq/kg (12-30 mm) and 1.4-4.0 (9.5-12 mm). The top is not credible, because the free lime driving the early rate holds only 1.5-1.6. Handling also knocked crust off before the retest, which raises it [S, authors].
- *In an undisturbed 0.5 m bed* only about 0.03 eq/kg left in the first day. After 20 hours no pH rise was seen [S], but this is a weak limit: a steady 0.01 pH rise would hide about 0.7 eq/kg over 44 days.
- *Size scaling, 20 mm, diffusion to surface control:* 2-8 % at 30 days, 8-69 % at a year, 23-100 % at ten years. For 5 mm: 9-29 % at 30 days. Crust and mineral locking push down; abrasion pushes toward surface control. No abrasion measurement was found.
- *Slag type.* Release is quick only up to the free lime (3.7-6.1 % CaO in these converter slags, 1.3-2.2 eq/kg). No value for electric-arc or ladle slag was found.
- *Crust.* The hydroxide part can redissolve in open seawater; the carbonate part is lost alkalinity [A].

| Gravel, share of 10.7 | Low | Best guess | High |
|---|---:|---:|---:|
| 30 days | 1 % (0.1 eq/kg) | 5 % (0.5) | 15 % (1.6) |
| 1 year | 3 % | 8 % | 25 % |
| 10 years | 4 % | 15 % | 60 % |

Class: judgment on laboratory rates; nothing was measured beyond 44 days. The low ten-year value rests on land analogs (3.6 % at Consett; 9-29 kg/t, or 2-7 %, after 30 years). So 5 % and 20 % are **fair for the first year** and somewhat low as lifetime shares. The whole 30-day range for 1-3 cm slag lies below 1.75 eq/kg, but the high end nearly reaches it and 5 mm slag could pass it: S1 is still worth running.

**Grinding.** `challenge` prices 30 kWh/t ($6/t CO2) in the central case, without mill capital and at 100 % yield; its favorable case has none. Bond's equation with index 29.75 kWh/t (a basalt fit [S, [Li 2024](https://www.frontiersin.org/journals/climate/articles/10.3389/fclim.2024.1380651/pdf)]; no slag index could be opened), from 20 mm at $0.08/kWh:

| 80 % passing | kWh/t | $/t slag | $/t CO2 at 100 % | at 65 % |
|---|---:|---:|---:|---:|
| 100 um | 28 | 2.2 | 5.5 | 8.5 |
| 40 um | 45 | 3.6 | 9.0 | 13.8 |

A mill vendor states 37-100 kWh/t for finer blast-furnace slag [S, developer claim, [Tongli](https://cementl.com/solution/ground-granulated-blast-furnace-steel-slag-grinding-mill)]. Mill capital and wear are extra: I suggest $2/t slag [A]. **At 100 um or finer, grinding electricity alone exceeds $5/t CO2, even at full yield.**

**Settling.** In still water a 100 um grain falls 10 m in about 0.3 h and a 40 um grain in 1.5 h, against days to dissolve. At a shear velocity of 1 cm/s [A], 100 um grains stay near the bed and 40 um grains can remain suspended. The yield therefore needs about 40 um.

**Dilution.** Full reaction needs about 21,000 t of seawater per tonne of slag at +500 umol/kg, 43,000 at +250 (53,000 and 107,000 t per tonne of CO2). On a shore, a 0.1 m layer needs 0.5 m of new water per tide at 5 % a year, 2.1 m at 20 % and 10.7 m at 100 %. Water inside a bed exceeds the thresholds first.

**Uptake.** 0.4 t/t means 0.85 mol/eq on 10.7 eq/kg. Moras's own figure is 0.42 t/t from 12.0 eq/kg at 0.8. Use 0.7 central and 0.8 favorable; 0.85 lies above the modeled range. Apply it once.

**Law** (a reading, not legal advice).
- The 2023 statement says activities "other than legitimate scientific research should be deferred", citing limited knowledge of effectiveness. It covers alkalinity enhancement by name, points research to the existing assessment frameworks, and does not itself create a ban or a permit.
- The Protocol's "dumping" covers disposal from vessels, aircraft, platforms or structures **at sea**. Placement for another purpose is outside it only if not contrary to the Protocol's aims. So there is no automatic dumping permit, and no automatic exemption. Tipping from land or feeding a land outfall appears to fall to national discharge, coastal and waste law instead, which would normally need permits [A; not checked by country].
- The [2013 amendment](https://wwwcdn.imo.org/localresources/en/KnowledgeCentre/IndexofIMOResolutions/LCLPDocuments/LP.4(8).pdf) would allow placement from vessels or structures at sea for listed activities only under permit. Its annex lists only ocean fertilization [S], and it is not in force [S, fetch summary, [November 2026](https://opiniojuris.org/2026/11/19/what-the-london-convention-and-protocols-new-assessment-frameworks-mean-for-marine-geoengineering-governance/)].

**For the `challenge` note.** Shares of 10.7 eq/kg.

| Case | Documented | Central | Favorable | Extra lines |
|---|---|---|---|---|
| (a) Gravel on a shore, ten years | 3.6 % (field, on land; none in the sea) | 15 % [A] | 50 % [A] | ten years of monitoring; spreading; slag's present value; V, Cr and Mn sampling; permits; baseline |
| (a) First year only | none | 5 % [A] | 20 % [A] | same |
| (b) Slag at about 40 um in cooling water | none in an outfall; 65-100 % in bottles over 2-7 days (lab) | 65 % [lab, A] | 100 % [lab, A] | grinding $3.6/t slag plus $2/t mill [A], in **both** cases; settling loss; dose cap +250 central, +500 favorable |

With only the haul ($1.31/t slag) and that note's monitoring, the shore costs about $109 per net tonne at 3.6 %, $80 at 5 %, $29 at 15 %, $23 at 20 % and $11 at 50 % [D], undiscounted for delay. The no-grinding cooling-water case has no yield evidence, because no ladle slag data in seawater were found.

**Could not open:** a steel-slag work-index study (403), a 2020 packed-bed seawater study (403). Matsuda was read in Japanese from extracted text and figures. **Not rechecked:** MacDonald 2024, the Nippon Steel, POSCO and EPA pages, and Kato 2016.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Costs settled.** Shore slag, from two reconciled models ([slag reconciliation](../../replication/reconcile_slag/README.md)): documented, no net removal shown; central about $130 per net tonne ($165 with the time charge), from 85 to no removal; favorable about $33 ($41), range 18-126. This note's 15% central share is kept, read as 0.53 mm of each grain reacting; no test runs past 44 days, so every ten-year share remains judgment. Ground slag in a power-station or steelworks outfall is now rebuilt at about $168 central (range 122-332; $191 with the time charge) and $39 favorable (33-83; $44), not $86 and $32 ([cooling-water variant](../../replication/reconcile_slag/README.md#the-cooling-water-variant)). It keeps this note's 65 % and full dissolution, which no outfall has shown.
- **Test S1.** This note calls S1 "still worth running". The [test plan](../../tests/README.md) has since retired it as a deciding test: a 30-day yield cannot bound the ten-year share, and with the haul charged even full reaction on a shore does not reach $5. It remains useful science. The [roadmap](../../roadmap/README.md) proposes shore beds sampled over five years instead.
