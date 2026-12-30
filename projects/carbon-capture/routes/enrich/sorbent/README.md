# Moisture-swing sorbent: "$1/kg for five years" is not documented

31 December 2026. AI reading of published sources plus arithmetic, checked and corrected by a second AI session the same day. No measurement, quote or expert review.

## Answer

- **No source found supports $1/kg together with a five-year life.** The cheapest evidence is about $4.6/kg dry (Chinese export value for all ion exchangers) to $5.2/kg dry (one asking price for strong-base anion resin) [D]. A moisture-swing cost study uses [$7–100/kg](https://arxiv.org/pdf/2508.02650) [S]. Five years is an assumption there and a water-treatment lifetime elsewhere, never a demonstrated air-capture life.
- **Sorbent alone, per gross tonne: about $9 to $440, central about $40** [D from A inputs]. The $9 combines best values never shown together, assumes no fading, and uses 0.70 mol/kg, which exceeds this note's isotherm reading (0.47-0.52). At 0.50 mol/kg the same case is $12.4, so the bracket is about $9-440 as first stated and about $12-440 within the isotherm.
- **This is a far miss as documented.** Even the $9 case exceeds the whole $5 budget.
- **Biggest unknown:** how fast the sorbent fades in air. The one long outdoor record fell to [about 10% of capacity after 302 days](https://arxiv.org/pdf/2508.04547), 35% after cleaning. It was dipped in an algae pond, so it does not represent an air-only installation.
- **Water depends on the design.** Dipping the sorbent takes about [100 t per tonne](https://arxiv.org/pdf/2508.02650), a cost-model figure. Vapor-only release needs far less: 1.4–3.5 t in a model.

Tags: [S] read in an opened source, [D] derived in [sorbent.py](sorbent.py), [A] assumed, [U] snippet, unopened or not reconfirmed. Files: [properties](sorbent.csv), [ledger](ledger.csv), [sources](sources.csv).

## Sorbent cost

Inventory = 1 / (working capacity × 44 g/mol × cycles per year), with 90% uptime [A]. Cost = price × inventory × capital recovery factor over the sorbent's life. That factor covers interest and replacement together, at 5.56% real, the rate that gives 7.5% over 25 years.

| Case | $/kg | mol/kg/day | life, y | kg per t/yr | $/gross t |
|---|---:|---:|---:|---:|---:|
| Measured outdoor rate, mean price | 54 | 4.6 | 2 | 15.1 | 443 |
| Same, floor price | 7 | 4.6 | 2 | 15.1 | 57 |
| **Central** | 7 | 4.6 | 3 | 15.1 | **39** |
| Same, the study's assumed life | 7 | 4.6 | 5 | 15.1 | 25 |
| Same, mesh packets failing in 6 months | 7 | 4.6 | 0.5 | 15.1 | 221 |
| Study's aspirational rates | 54 | 10.2 | 10 | 6.8 | 49 |
| Optimistic, 3 years | 7 | 6.2 | 3 | 11.1 | 29 |
| Optimistic, 5 years, no fading (0.70 mol/kg: **exceeds the isotherm reading**) | 4.6 | 8.4 | 5 | 8.2 | 8.9 |
| Same at 0.50 mol/kg | 4.6 | 6.0 | 5 | 11.5 | 12.4 |

- **Outdoor rate [D]:** the [Arizona pond trial](https://arxiv.org/pdf/2508.02650) delivered 782 g of CO2 in seven days from 278 two-gram packets, at 24 °C and 17% humidity. That is 4.6 mol/kg/day into alkaline water, not into gas.
- **Lives of 2 and 3 years are assumptions.** The study assumes 5 years, or 10 in its aspirational case (Table S1, "Assumption").
- **Fading:** the optimistic case means about 19,700 cycles. With the accelerated-aging figure below [U], $8.9 becomes $12.5.
- **What could get below $5:** the modeled vacuum-swing rate (0.50 kg/kg/day) at $4.6/kg gives $6.6 at 5 years and $3.7 at 10. That needs a vacuum plant and an undemonstrated life [D].

The cycle note's $1.80/t implies 9 kg per t/yr, or 7.7 mol/kg/day. That is 1.7 times the outdoor rate, but inside the 6.8–9.2 that wind-tunnel data imply at 5 m/s and 15% humidity [D]. With financing it is $2.11 at $1/kg. **At its own speed it becomes $9.7 at $4.6/kg and $14.8 at $7/kg** [D].

### Price that makes the sorbent line $1, $2 or $5 ($/kg dry) [D]

| Performance, life | $1/t | $2/t | $5/t |
|---|---:|---:|---:|
| Outdoor rate, 2 y | 0.12 | 0.24 | 0.61 |
| Outdoor rate, 5 y | 0.28 | 0.56 | 1.41 |
| 0.70 mol/kg, 12/day, 5 y | 0.52 | 1.04 | 2.59 |
| 0.70 mol/kg, 12/day, 10 y | 0.91 | 1.83 | 4.57 |
| Aspirational rates, 10 y | 1.11 | 2.21 | 5.53 |

At $4.6/kg with 0.70 mol/kg and 12 cycles, $5/t needs 10 years, and $2/t is unreachable at any life because of interest. At $1/kg with those values, $1, $2 and $5 need 11.3, 4.8 and 1.8 years.

### What sets the bracket

Three inputs dominate: price ($4.6–54/kg), life (2–5 years) and daily uptake (4.6–8.4 mol/kg). A supplier quote for bulk bicarbonate-form resin or fiber would shrink the price range without any experiment.

**The most useful measurement is capacity fade per cycle** in clean, algae-free air, with vapor release. At 12 cycles a day, 4,000 cycles take about 11 months. Six months would already separate a 2-year from a 5-year sorbent if fade is steady [A].

## What is documented

**Capacity and isotherm.** Theoretical CO2 capacity is half the ion-exchange capacity: 0.85 mol/kg for [Lackner's 2009 membrane](https://www.columbia.edu/cu/alliance/documents/EDF/Wednesday/Lackner_Euro%20Physics%20Special%20Topics,%20clean.pdf) and 0.96 for IRA900 at [1.91 mol/kg](https://arxiv.org/pdf/2606.26438). The best isotherm set opened is measured on a commercial fiber, Fiban A1 ([Guzzo et al. 2025](https://par.nsf.gov/servlets/purl/10600043), Figs 6–9):

- At 15% relative humidity: "maximum loads of 0.82 mmol/g at 25 °C and 0.64 mmol/g at 45 °C", saturating near 200 ppm [S].
- At 80%: about 0.2 mol/kg at 400 ppm, 0.30 at 1% and 0.35 at 6% CO2 (read from figures; the published fit gives 0.21, 0.32 and 0.36) [S].

Loading at 15% and releasing at 80% therefore allows about 0.52 mol/kg at a 1% product and 0.47 at 6% [D]. Enriched product is thermodynamically plausible. These are equilibrium feeds, not a demonstrated gas product. If the loading air is itself at 80%, a release at 80% has almost no swing left.

**Gas actually delivered.** Lackner reports that CO2 in the collector "rises dramatically to several thousand ppm during every wash cycle", and that release "could be maintained" against 5–10 kPa (section 4) [S]. Neither has a data table. I found no measured vapor-to-gas run at 1–10% CO2 with stated yield.

**Speed.**

- A 50 µm membrane: half-times of [28.6 min release and 31.1 min uptake](https://www.osti.gov/pages/servlets/purl/1881281) (Table 2) [S].
- Bead packets at 5 m/s and 15% humidity: 80 minutes to load 90%, including 30 of drying, and about 15 minutes to release 90% into alkaline liquid. Capacity was about [0.50 mol/kg](https://arxiv.org/pdf/2508.02650) (Figs 5, 6, S5B); the cost model uses 0.675 [S].
- Field cycles were 2 h by day and 4 h at night [S].
- The [vacuum moisture-swing model](https://arxiv.org/pdf/2606.26438) gives 0.55 kg/kg/day at 20% humidity, 0.50 at 50% and 0.28 at 80% (6–12 mol/kg/day). It needs a vacuum and pure water vapor [S].

**Water.**

- The 3:1 molar limit is 1.2 t/t. A vapor swing losing all water sorbed between 15% and 80% humidity costs about 8.3 t/t [D, figure reading].
- The 100 t/t is a life-cycle model value. It follows from 3 g of water per gram of resin in a dipped wet packet and 0.675 mol/kg. **It is not an outdoor measurement and not intrinsic to the swing.** The uptake itself was measured on a load cell indoors.
- At the study's assumed $0.22–0.36/m³, 100 t costs $22–36 and 8.3 t costs $1.8–3.0.
- Liquid contact also needs clean water: chloride accumulation cut capacity until a bicarbonate wash. Vapor release could use brine [S, Lackner].

**Operating window.** Lackner gives a kinetic floor near −5 °C and notes hot humid air limits loading [S]. I found no test of rain, dew or freeze–thaw. **The MechanicalTree project team itself [changed](https://netl.doe.gov/sites/default/files/netl-file/23CM_CDR31_Austell.pdf) its proposed plant from moisture-assisted to purely thermal vacuum swing** "due to winter weather conditions, lack of water availability, and required further development" [S].

**Durability.**

- Outdoors, dipped in a pond at pH near 10 ([Flory et al.](https://arxiv.org/pdf/2508.04547)): CO2 delivered fell to 25% after 35 days (70% after cleaning) and 10% after 302 days (35%). The packets had 33 and 78 days in algae culture and about 143 and 1,380 wet-dry cycles. Fouling explains much of the raw loss. Infrared and thermogravimetry also showed loss of quaternary ammonium sites, for which the authors list wet-dry cycling, alkaline liquid, microbes, UV and oxygen as possible causes [S].
- About 90% of spring/summer packets were damaged, mostly torn mesh seams. That is a packaging failure, not a resin life [S].
- The same paper cites oxidative degradation of a styrenic quaternary ammonium polymer after four weeks of wet-dry cycles, faster in bicarbonate than chloride form [S, second-hand, no rate].
- In favor of long life: Lackner saw no measurable degradation "even after prolonged use" (no cycle count). Guzzo cites no significant change in Fiban A1 after 1,000 cycles, about three months at 12 a day [S, second-hand].
- Accelerated aging of Excellion: about 85% retained after 4,300 cycles and 70% after 9,700 [U].
- Water service: anion resins last [3–8 years](https://www.dupont.com/content/dam/water/amer/us/en/water/public/documents/en/IER-Resin-wear-out-Guidelines-TechFact-45-D01119-en.pdf), gel type 1 losing 3% capacity and 5% by attrition a year [S].
- Submerged in groundwater, a quaternary ammonium resin would lose [0.08% of its carbon in 10,000 years](https://www.osti.gov/servlets/purl/799356) at 18 °C [S, extrapolated]. This does not cover air, bicarbonate form or loss of active sites.
- Ozone, SO2, NOx and dust: **no data found.** Rate constants for bicarbonate-form resin in air: none found.

**Price.** UN Comtrade 2024, [HS 391400](https://comtradeapi.un.org/public/v1/preview/C/A/HS?reporterCode=156&period=2024&cmdCode=391400&flowCode=X,M&partnerCode=0&motCode=0&customsCode=C00&partner2Code=0), $/kg as shipped [S]: China export 2.30, India export 3.61, US import 6.69, US export 16.10. **The code covers all polymer ion exchangers, not strong-base anion resin alone**, and beads ship wet, so I doubled China's value [A]. A listing for 201x7 strong-base anion resin asks [$2,900/t FOB](https://extrepureresin.en.made-in-china.com/product/aNcmGgYdaWVp/China-201-7-Strong-Alkaline-Anion-Resin-Ion-Exchange-Resin.html), or $5.2/kg dry from its own capacity and density figures [D]. Forming, bicarbonate exchange and freight are extra. No Excellion or Fiban price was found.

**Newer materials.** One 2023 resin is cited at 3.4 mol/kg, only about 1 within an hour [S, second-hand]. New [polysulfone polymers](https://par.nsf.gov/servlets/purl/10486089) took up about 0.03 mol/kg in 2.4 h; that paper cites 0.13–0.49 for porous and cellulose types [S]. Princeton reports that [phosphate and carbonate in 6 nm pores](https://international.princeton.edu/news/engineers-use-moisture-pull-carbon-dioxide-out-air) do best [S, press]. None comes with a demonstrated life and price.

**Pilots (developer claims).** [MechanicalTree](https://news.asu.edu/20220415-solutions-first-mechanicaltree-installed-asu-carbon-collect-tempe), 2022: "expected to remove up to 200 pounds (90 kg) of carbon per day" [S, not reopened]. Avnos claims 30 t/yr, 5 t water produced per tonne and under $250/t by 2030 [U]. I found no measured output for either.

## What would change the answer

A 6–12 month algae-free cycling test of a sub-$5/kg fiber or sheet, reporting capacity, cycle time, water and gas-phase CO2. Without it, $1–2/t for sorbent is not defensible.

## Independent check (31 Dec 2026, second AI session)

**Checked:** script and CSVs rerun; costs and break-even prices recomputed from the README formula before reading the script; arXiv papers with supplementary pages, Guzzo, Kaneko, Lackner, DuPont and Comtrade reopened.

**Held:** the arithmetic (within 0.3%; 3% for the old aspirational row, whose cycle count was rounded), the $8.9 case, the cycle-note comparison, isotherm readings, half-times, the 10% and 35% figures, trade values, and the main conclusion.

**Corrected (old → new):**

- Headline range $78–602 → central $39, range $9–443. The old rows used 0.56 mol/kg, 6 cycles and 2 years from a supplement that now returns 403. The arXiv version says 0.675 mol/kg and 5 years, assumed. The $78 row stays in the ledger, tagged [U].
- Aspirational 1.6 mol/kg, 5 years, $41 → preprint rates, 10 years, $49.
- "Faster than the documented 3.4 mol/kg/day" → 1.7 times the outdoor 4.6, within wind-tunnel 6.8–9.2.
- "An outdoor system used about 100 t" → model value for dipped packets. The old "consistent with the measured 100" was circular.
- Vapor-swing water 7.5 → 8.3 t/t (water loading at 80% humidity read as 14, not 13 mmol/g).
- "Algae contact was part of the cause" → exposure stated; the test is not representative of dry-air service.
- Six-month life relabeled as mesh failure.

**Added:** fade case, anion-resin price, gas-phase observation, Fiban cycling, bicarbonate oxidation, MechanicalTree process change.

**Not checked:** the supplement (403) and everything taken only from it, including the Excellion aging. Whether it is a later version than the preprint is unknown. Also unopened: Klaschka's resin-stability thesis, an NREL kinetics paper, the greenhouse patents, Wang 2011 and 2013, Shi 2020, NASEM 2019. See [sources.csv](sources.csv). Run `python3 -B sorbent.py`.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Settled figures.** Resin sorbent and forming is $123 per net tonne central ($20/kg, 3 years) and $17 best ($4.6/kg, 5 years), against $39 central here. The complete plant is $365 central and $56 best, or $100 best with delivered desalinated water ([resin and waste-lime film](../../replication/reconcile_lowest/README.md)). At $7/kg the central plant is $280.
- **The $8.9 case.** It uses 0.70 mol/kg per cycle. That exceeds the 0.47-0.52 this note's own isotherm reading allows for release into 1-6 % CO2, as the [plant note](../plant/README.md) found. At 0.47 the same case costs $13.2 per gross tonne, and at 0.52 it costs $11.9 (scratch copy of `sorbent.py`) [D]. The range is then about $12-443. The central $39 is unaffected.
- **Break-even prices.** The table rows at 0.70 mol/kg are too generous by the same ratio (about 1.35-1.5) for vapor release into enriched gas.
