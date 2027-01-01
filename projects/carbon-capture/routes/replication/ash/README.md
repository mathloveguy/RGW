# Calcium-rich ash carbonated in place: blind rebuild, checked

> **Later findings (1 January 2027):** a coarse expected cost now exists for oil-shale ash at Narva, $623 a net tonne, possibly several times too low ([pruned_e20](../../pruned_e20/README.md)).

31 December 2026. **Rebuild by one AI session, corrected by a second; desk work only.** No measurement, no quote, no expert review. The model was frozen ([`frozen.csv`](frozen.csv)) before the study under `routes/` was opened. 2025 US dollars per net tonne of CO2 from air, capital at 7.5 %, class A storage (carbonate). Tags: [S] read, [D] derived, [A] assumed, [U] search excerpt only.

## Answer

- **The ash fields are not documented supply at $20 or less.** The extra uptake has never been measured in the field, and no corrected case tested is below $28.
- **Reconciled: no useful removal at worst, about $370 central (200-420), about $36 best (28-67)** [D on A], for about 6,000 and 30,000 t/y. Both are hypothetical.
- The study's $17.8 and $135 do not hold. Nothing credible reaches $5 or $10. Only a PAPER CASE (one farm-rate pass, no other cost) is below $5.

**Sentence for the summary:** Working Estonian oil-shale ash so that more of its lime carbonates has no measured field gain; on paper it costs about $36 per net tonne at best and about $370 in the middle, for at most about 30,000 tonnes a year, and documented supply at $20 or less is zero.

## Comparison

| Item | Study | Rebuild (frozen) | Reconciled |
|---|---:|---:|---:|
| Worst, $/t | no net removal | 7,630 | no useful removal |
| Central, $/t | 135 | 159 | about 370 (200-420) |
| Best, $/t | 17.8 | 19.1 | about 36 (28-67) |
| Best-case tonnes per year | 37,000 | 100,000 | up to 30,000, **0 documented** |
| Area open to working, ha | 2,000 | 1,212 | 860 or less |
| Ash flow holding free lime, Mt/y | about 5 (all ash) | 1.5 central | 0.45-0.65 |

Reasons are in [`comparison.csv`](comparison.csv); corrected inputs, cost lines and sensitivities in [`check.csv`](check.csv).

## The ash and its baseline

- **Free lime.** Fluidised-bed ash from the Auvere and Eesti plants holds about 8-19 % by collection point, pulverised-firing ash 12-20 %, shale-oil ash at most 3 % ([Ummik 2025](https://kirj.ee/wp-content/plugins/kirj/pub/OS-2-2025-129-166_20250410122630.pdf), tables) [S]. Samples from 2004-05 held only 4.5-7.5 % [S].
- **Flow.** The industry makes about 5 Mt of ash a year [S], much of it shale-oil ash. The state company made 0.9 TWh from oil shale in 2025, down from 1.2 ([annual report](https://public-docs.enefit.com/ettevottest/investorile/2025/EE-aruanne-2025-EN_FINAL.pdf), p. 58) [S]. At 0.5-0.7 t of ash per MWh that is **0.45-0.65 Mt/y** [D].
- **Outlook.** The company planned to end oil-shale power by 2030 [U]. Officials now expect to keep old units in reserve until new plants arrive around 2035 ([ERR](https://news.err.ee/1609956356/keeping-oil-shale-power-running-still-cheaper-than-building-gas-fired-plants)) [S].
- **Uptake that happens anyway.** Ash is pumped to the fields in about 20 parts of recirculated alkaline water, and most of the field area is under water ([Kuusik 2012](https://kirj.ee/public/oilshale_pdf/2012/issue_4/Oil-2012-4-376-403.pdf)) [S]. Transport water takes 6.5-10.3 kg/t from air and the static field 20-54 ([Kuusik 2001](https://kirj.ee/wp-content/plugins/kirj/pub/OS-2-2001-109-122_20230315151439.pdf), Table 3) [S]. Drill cores average 43 kg per dry tonne ([Leben 2021](https://kirj.ee/wp-content/plugins/kirj/pub/OS-1-2021-65-88_20210222125803.pdf)) [S]. None of this counts. Boiler and gas-duct uptake (16.5 kg/t) is not air CO2.
- **Depth.** Significant but incomplete carbonation reaches the top 0.5-1 m; portlandite survives below [S]. Fine ash sets into hard, nearly impermeable layers [S].

## The gain from working it

- **Measured, laboratory only:** weekly mixing raised uptake from 15.7 to 31.0 kg/t, a gain of 15. The paper's conclusion is a factor of 1.2-2 [S].
- **Extrapolated:** 108 kg/t for loosening the field is a footnoted doubling of the highest field value, 54.2 [S].
- **A second laboratory indicator:** after eight weeks the top centimetre held more than the whole 6 cm bed by 26 kg/t, for both ash types (Kuusik 2012, Table 6) [D].
- **Where:** the 2001 paper limits loosening to the water-free, older part, 6-12 cm deep. The review says 10-15 cm.

**Ruling.** Depth 0.15 m at most. Area: upper fields total 1,260 ha, less 400 ha closed and planted, leaving 860, of which 608 are the actual disposal area [S, D]. Extra uptake: central 15 kg/t, or 20 t/ha/y net; best 54 kg/t, or 83 t/ha/y net [D].

## Costs

The frozen model, with four inputs corrected:

| | Worst (frozen) | Central | Best |
|---|---:|---:|---:|
| Extra uptake, kg CO2/t ash | 5 | 25 -> 15 | 54 |
| Passes per year | 12 | 6 -> 9 | 3 -> 9 |
| $ per pass and ha [A] | 600 | 250 | 100 |
| Ash worked, Mt/y | 0.5 | 1.5 -> 0.5 | 2.0 -> 0.6 |
| Registry fee, EUR/t [S] | 8 | 5 -> 7.75 | 3.5 -> 7 |
| $ per net t | 7,630 | 159 -> 368 | 19.1 -> 36.4 |

- **Passes.** The measured gain came from mixing once a week for about nine weeks. Three passes cannot claim it. With the frozen passes: $322 and $28.
- **Pass price.** At a farm rate ($50): $265 and $30. A hired swamp dozer costs $185-230 ([tailings note](../tailings/README.md)); at $200 the best is $48.
- **Smaller gain.** With 26 kg/t the best is $67; with 25 kg/t the central is $222.
- **Monitoring and registry** are $17 per tonne in the best case at 30,000 t/y. The [ancillary note](../ancillary/README.md) gives $8-17 at 100,000.
- **Not priced:** machine wear in caustic, setting ash, work on wet ground, and any delay to the operator.
- **Moving ash to spread it thin** ($260 central, $50 best) and **ripping old cemented ash** ($720, $190) are frozen figures, not corrected.

## The study's own model

Rerun by the script with only these inputs changed [D]:

| | Central | Best | Best, t/y averaged over 10 years |
|---|---:|---:|---:|
| As published (0.30 m, 2,000 ha) | 135 | 17.8 | 36,800 |
| 0.15 m, 1,000 ha | 223 | 28.9 | 9,300 |
| 0.15 m, 1,000 ha, lower capacity | 307 | 36.5 | 6,000 |
| 0.15 m, 860 ha | 237 | 31 | 6,700 |
| Same, plus dust, water, access, dearer passes | 423 | 43 | 5,800 |

The rebuild's 223 and 29 are confirmed. Its "15,000-31,000 t/y" lasts only two or three years, because the worked layer is a one-off stock.

## Documented supply

**Zero at this site.** There is no field gain, no trial of machines on the ash and no price below $20 at a supported depth and area. The [tailings rebuild](../tailings/README.md) removed Mount Keith. **The frontier cell "documented supply at $20 or less" is therefore empty: none, on central or best values.** Other lime-rich ashes were not surveyed; the frozen worldwide 0.2-1 Mt/y should not be used.

**What would settle it:** paired worked and unworked plots on fresh power-station ash, cored for carbon at the start and after one season.

## Independent check (31 Dec 2026, second AI session)

- **Confirmed.** All CSVs reproduced byte for byte; frozen values match; ledger header correct; the one row below $5 ($0.6) is marked PAPER CASE and now lists all it leaves out. The 2001 doubling is an extrapolation.
- **Corrected (old to new).** Central 160-220 to about 370; best 29 (19-37) to 36 (28-67); ash flow 1.5 to about 0.5 Mt/y; area 1,000 to 860 ha; tonnage 15,000-31,000 to at most 30,000 (fresh ash) or 6,000-9,000 (old surface, ten-year mean); tonnes around 2030, 75,000 to at most 30,000.
- **Weak points.** Pass, dust, land and drainage prices remain assumed. The laboratory gain is for older pulverised-firing ash; present ash may differ either way. Ash per MWh is approximate.
- **Possible double count, unresolved.** The 2012 review says bound CO2 is already considered in the plants' reported emissions. The current national inventory would not open.

Rerun: `python3 -B replication.py`. Sources and how each was opened: [`sources.csv`](sources.csv).
