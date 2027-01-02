# Cold from a Korean LNG terminal to load cheap zeolite: does the published $70 hold?

> **Later finding (2 January 2027, source audit F):** the drying-wheel table is a hospital retrofit in 2003 dollars, not escalated; in 2025 dollars the $867 side test would be about $1,000 (assuming prices up 1.7 times). (c) is unaffected ([audit findings](../evidence/verification_s20/findings_f.md)).

AI model results from desk work, 2 January 2027; nothing measured; nobody contacted; no expert review. A **paper case**.

**It does not meet the target. The stable-state expected cost is $651 a net tonne, 67 % of today's $969, against a target of $194. This rests on assumed [A] prices for the zeolite contactor, pebble beds and drying wheel, and on an assumed air pressure drop.** With all plant and upkeep free it is still $284. Plant capital decides: it is $195 of the $457 miss.

**The published $68.2 does not contradict this.** It is a modeled US cost of capture with power at $30 a MWh, and it has no compression, storage or listed upkeep. Its own cost lines, with its fan power repriced to Korea and compression, upkeep and land added, give $241 if all works and $373 expected ($310 with only korea_s20's risks). (An independent check read the paper; see the end.)

Tags: [S] page opened, [U] search excerpt, [D] computed by [`lngcold_s20.py`](lngcold_s20.py), [N] sibling note, [A] judged. 2025 US dollars per net tonne of air CO2, capital at 7.5 %, no credits.

## What the $68.2 covers

Kim et al. 2025, read in the [copy in the US Energy Department's public repository](https://www.osti.gov/servlets/purl/2587496) [S]. The supplement, which holds the cost method, was not read.

| Line (Fig. 5D, share of $68.2) | $ per t | This design, mature, per gross t |
|---|---:|---:|
| Heat exchanger capital, 59 % ($100 a m2, 0.9 of cold recovered) | 40 | pebble beds and LNG loop 37 |
| Fan capital, 13 % | 9 | in the contactor line |
| Sorbent bed capital, 7 % ($25 a kg contactor, $0.85 a kg zeolite, no wear) | 5 | contactor and vacuum 56, zeolite 4 |
| Fan power, 11 % (0.25 MWh at $30) | 8 | all power, 0.67 MWh at $128: 86 |
| Heat to release the CO2, about 10 % ($3.5 a GJ) | 7 | none bought |
| Upkeep, labor, land, compression, drying hardware, storage, monitoring | not listed | upkeep 53, land 16, wheel 14 |

Water condenses or freezes in its exchanger, and the 0.9 cold recovery is an assumption for 2050. Its 13X is released by CO2 sweep at 200 C, not by vacuum and sea water as here, so **this design's release step is unshown**. Its LNG use with cold recovery, 30 t per t of CO2, is close to the 36 t here. Discount rate, plant life, cycle time and plant size were not read.

## Design

[Stated before computing](design_first.txt). Outside air passes a drying wheel, then pebble beds that hand over the cold of the leaving air, then zeolite 13X at -78 C. LNG tops up the cold. Vacuum and sea-water warmth release the CO2. Storage, power price, grid carbon, monitoring, land and plant risks are those of [korea_s20](../korea_s20/README.md), including its store that does not exist.

**Cold is the limit, not a free gift** ([physics.csv](physics.csv)):
- One tonne needs 2,050 t of air; cooling it takes 187 GJ. LNG holds 0.84 GJ a tonne [D on [S](https://www.koreascience.or.kr/article/JAKO201509957115404.pdf)]. Without recovery that is about 300 t of LNG.
- With 96 % recovered and the air dried first, it is **36 t of LNG per tonne of CO2** (the paper: 328 t with no recovery, 30 t at 90 %).
- Without the drying wheel it is 87 t on average and 167 t in August.
- The paper's 103-142 Mt a year in 2050 also counts better sorbents and cold from hydrogen and ammonia [S].

**The terminals.** Incheon sent out 12.8 Mt in 2025 and Pyeongtaek 11.1 Mt. Incheon ran at 33 % of its rating in January and 16 % in September [D on [S](https://content.forourclimate.org/files/research/qTeiocf.pdf)]. The plant is sized to half of September's cold, so it runs all year. A plant twice that size costs $782, because it idles in the warm months ([sizing.csv](sizing.csv)).

**Is the cold spare?** In 2013, 92 % was unused [S, same article as above]. Pyeongtaek now supplies a cold store, and a data centre is planned at Incheon. KOGAS's own estimate of savings ([S](https://www.metroseoul.co.kr/article/20261105500192)) makes the cold worth about $3.9 a tonne of LNG [D]. The cold is free in (b); in (c) the host takes up to half that value [A]. At the full value (c) is $815.

## Results

| | $ per net t | Share of $969 |
|---|---:|---:|
| (a) Every line at its best | 105 | 11 % |
| (b) Mature, if it works | 403 | 42 % |
| **(c) Stable-state expected, the target figure** | **651** | **67 %** |
| (c) with only korea_s20's risks, this note's own inputs at central values | 529 | 55 % |
| (d) Counting the road there | 1,200 | 124 % |
| First plant, if it works / expected | 1,030 / 2,260 | |

No simulated draw reached $194. The chance that this state is never reached is 0.78 [A].

**Tonnes:** about 67,000 net a year at Incheon, 56,000 at Pyeongtaek, 200,000 at all five KOGAS terminals. Using all spare cold, they could support about 1 Mt gross.

**Plants before the stable state:** about 14 doublings, as for korea_s20's amine modules. From one 5,000 t plant that is 82 Mt a year. All LNG traded in 2025 could cool about 11 Mt. **The niche is too small to pay for its own learning**, unless the equipment also matures elsewhere.

| Line | Allowed at 20 % [A split] | (b) | (c) |
|---|---:|---:|---:|
| Plant capital | 60 | 143 | 255 |
| Upkeep, labor, land | 25 | 81 | 141 |
| Cold | 20 | 0 | 33 |
| Electricity, 0.67 MWh a gross t | 45 | 102 | 127 |
| Zeolite | 15 | 5 | 9 |
| Storage and transport | 25 | 71 | 83 |
| Monitoring | 4 | 3 | 3 |
| **Total** | **194** | **403** | **651** |

## Reconciliation ([walk.csv](walk.csv))

| From the published $68 | Change | Total |
|---|---:|---:|
| Modeled capture | | 68 |
| Its own fan energy at $128, not $30 | +25 | 93 |
| Compression [A], and upkeep at korea_t3's rate (neither listed) | +34 | 127 |
| Per net tonne: losses, carbon of the power | +22 | 149 |
| Korean storage, monitoring and land | +92 | 241 |
| This design above the paper's lines: capital 79, power 52, upkeep 35, zeolite 5, less its heat 8 | +162 | **403 (b)** |
| Spread of plant cost | +73 | 476 |
| Output, energy, prices, cold, zeolite, storage price | +113 | 589 |
| Outages, credit withheld, early closure | +62 | **651 (c)** |

**Against the study's rough triage** ($286 with a free exchanger): the same plant here with beds, wheel and loop free is $489; paying for them makes $651. The triage was right on the verdict but too low: cheaper contactor and power, flat 30 % risk, and no limit on cold.

## What would change the answer

[tests.csv](tests.csv), figure (c): beds, wheel and loop free, $489; storage also free, $406; power at nuclear generation cost, $478; contactor and vacuum at half, $566. Grouped with storage at $30 and 85 % capture: $340. Capture would have to cost $53 a gross tonne to pass. On today's more carbon-heavy power, taken as 0.42 t a MWh [A], (c) is $826. Plates at the paper's $100 a m2 give $1,900 with this note's plate area; a drying wheel at a packaged dehumidifier's installed price ($5 per m3/h [D on [S](https://www.energy.gov/sites/prod/files/2013/11/f4/thermally_activated_dessicantstatus.pdf)]) gives $867.

**Show first:** the paper's supplement (exchanger area and heat transfer, cycle time, discount rate); then a month of August air through one pebble bed and zeolite bed, recording ice, pressure drop and cold used; then a supplier's price for the beds and contactor.

## Limits

- No price was found for pebble beds or a cold contactor. The wheel price is assumed too; the only sourced price found is for a fuller, dearer system.
- (c) is far above (b) partly because ranges for untried equipment are wide: ignorance, not only lasting risk.
- Day and night swings in send-out are not modeled.
- **Changed after the first result** ($446 / $714): shallower, slower pebble beds chosen by a scan, with the LNG loop's cost tied to LNG use. No input value was changed. Both changes have reasons of their own (a shallow bed uses more LNG; bed size is a free design choice) and are kept.

Run `python3 -I lngcold_s20.py` (about 1 minute).

## Independent check (2 January 2027, second AI session)

**Reran** twice from the author's files: identical, and equal to the published tables.

**Changed**
- The paper was read. The publisher's page had refused the author; the US Energy Department's repository copy opens normally.
- Rows that read $68.2 as covering every capture line at Korean prices ($223, $193, $186, two marked as passing) are withdrawn: the paper prices power at $30 and lists no compression or upkeep. Rows built on its own lines replace them ([tests.csv](tests.csv)): (b) $241, (c) $310-373 (32-38 % of $969), none passes. The walk from $68.2 is rebuilt.
- The "5-7 t of LNG" inferred from the published potential was wrong (the paper says 30 t) and is removed.
- The plate test used an assumed $20 a m2; it now uses the paper's $100 ($838 became $1,900). A test with a sourced drying-system price was added.
- A later second review found that two of those rows ((b) $201, (c) $256-304) left out compression energy and upkeep, which the storage price does not carry; they are removed. The rows kept still charge no compressor capital, so they are if anything low.
- No input of the main case changed, so (a) to (d) are unchanged. Storage, monitoring, outages, closure and the chance of a Korean store match korea_s20.

**Still assumed or unread**
- Contactor, pebble beds, wheel, compression energy, air pressure drop. The paper's $25 a kg contactor cannot be converted without its cycle time.
- The supplement. On a guessed annual charge, the paper's $40 of exchanger at $100 a m2 buys only a few m2 per yearly tonne against 55 m2 for plates here. Its heat transfer and area would show whether that is sound.
- Zeolite release under vacuum at sea-water temperature; ice handling; daily swings in send-out; how much LNG cold is spare today (the 92 % is from 2013).
- The wide ranges on untried equipment put (c) well above (b); with only korea_s20's risks it is $529.

**Verdict: a clear miss.** On the published model's own lines, moved to Korea with storage, the expected cost is $310-373 against $194 (if all works, $241). Only a supplier's price and a measured run of this design on humid air could bring it down, and they would have to remove more than $450 of (c).

