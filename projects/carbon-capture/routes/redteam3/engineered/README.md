# Red team 3: engineered routes that borrow an existing operation

**Letting an existing plant pump the water or move the air does not break the study's "no".** Two seawater routes at desalination plants and one reused cooling tower cost $185, $544 and $220 per net tonne on their best defensible inputs. No case reaches $5, $20, $50 or $100, and no defensible case beats the study's best machine, $165. One stack of untested inputs gives $128; we do not count it. This is AI desk work from 31 December 2026. Nothing was measured; a second AI session checked it (end of note).

Costs are 2025 US dollars per net tonne of CO2 taken from ambient air and stored, before credits or product sales, with capital charged at 7.5% a year. Tags: [S] read in an opened source, [U] seen only in a search excerpt, [N] sibling note, [A] assumed, [D] derived in [`attempt.py`](attempt.py).

## Result

| Route kept | Documented | Central | Best defensible | Scale at one site, central / best | Class |
|---|---:|---:|---:|---|---|
| 1. Electrochemical base from desalination brine, released to the sea | 2,150 | 576 | 185 | 50,000 / 200,000 t/y, if the sea can dilute it | A |
| 2. CO2 stripped from seawater already pumped, then buried | none citable | 994 | 544 | 28,000 / 97,000 t/y | A |
| 3. Retired cooling tower as contactor for the hydroxide plant | 471 | 288 | 220 | 115,000 / 328,000 t/y | A |

"Documented": least favorable citable values, plus assumptions.

**Why borrowing is not enough.** Splitting salt or firing a kiln, membranes, acid and storage still cost too much.

## Candidates considered

Three were kept: the three above. Dropped:

- **Seawater electrolysis with rock for the acid:** [2.2 MWh/t](https://spectrum.ieee.org/direct-ocean-carbon-capture) [S], $110 of power at $50/MWh, and the same acid problem.
- **Existing chlor-alkali caustic:** already sold, so more must be made; power about $127 [D on U].
- **Mine shafts or large buildings instead of fans:** only 2,400-12,000 t of CO2 a year each [D on A].
- **Solar updraft tower:** about [$120/t for draft alone](../../hybrids/README.md) [N].
- **Polar freezing:** heat exchangers alone about $300/t [D on A].
- **Desert day-night swing:** [$25-411](../../hybrids/README.md) left after removing energy [N].
- **Solar regeneration of carbonated rock:** the lime and magnesia loop, already rebuilt.

## 1. Base from desalination brine

Bipolar electrodialysis splits brine into caustic and hydrochloric acid. The caustic goes to sea and draws CO2 from the air. The acid must stay out of the sea unless neutralized.

| $ per tonne taken up [D] | Documented | Central | Best |
|---|---:|---:|---:|
| Electricity | 336 | 114 | 51 |
| Plant capital and upkeep | 280 | 76 | 52 |
| Membrane replacement | 236 | 64 | 32 |
| Brine treatment | 60 | 25 | 6 |
| Staff and overhead | 100 | 40 | 8 |
| Acid | 141 | 63 | 15 |
| Monitoring, registry, permit | 31 | 20 | 8 |
| Net tonnes per tonne taken up | 0.55 | 0.70 | 0.93 |

- **Uptake.** Models give [0.6-0.8 mol of CO2 per mol of base](https://bg.copernicus.org/articles/20/27/2023/) after 3-4 years [S], so a tonne needs 1.1-1.5 t of caustic.
- **Energy.** Central uses [1.72 kWh per kg of caustic](https://www.nature.com/articles/s41598-024-61699-8.pdf) at 401 A/m² [S], from a model its authors say matches experiments. Best uses 1.42, interpolated between [two lab points](https://edepot.wur.nl/702989) [D on S]. Those tests used carbonate liquor, not brine: generous. With power prices of $100, $50 and $30/MWh [S, A, A], use is 3.4, 2.3 and 1.7 MWh/t. Reversible: [0.58](../../waters/README.md) [N].
- **Grid power defeats it.** At an assumed 0.37 t of CO2 per MWh, the documented case emits more than it removes and central keeps 8% [D]. The table assumes cleaner power: 0.10, 0.10 and 0.03.
- **Membranes decide the low cases.** Documented prices are [$1,300/m² for bipolar and $145 for the others, lasting three years](https://www.nature.com/articles/s41598-024-61699-8.pdf) [S]. Central and best use $600 per set [U]. At the documented price and life, central becomes $908 and best $396 [D].
- **Acid.** Each tonne of CO2 leaves [1.04-1.18 t of hydrogen chloride](https://www.frontiersin.org/journals/climate/articles/10.3389/fclim.2024.1349604/full) [S]. Central neutralizes it with about 1.8 t of ground olivine rock. Best sends 2 M acid down a deep well at about $1/m³, from an [old Illinois estimate](https://www.netl.doe.gov/projects/files/UICClassIInjectionWellsAnalogStudiestoGeologicStorageofCO2_013019.pdf) tripled for inflation [D on S, A]. Real wells there cost 1.5-2 times more [S]. Limestone would release CO2.
- **Dilution limits the site.** Keeping the added alkalinity under an assumed 500 µmol/kg takes about 1,800 m³/s of seawater at 1 Mt/y [D]. An outfall of 300,000 m³ a day could carry only about 1,900 t of CO2 a year within that limit. Larger sites need a mixing zone; none found.
- **Real host.** The [Port Angeles pilot](https://portofpa.com/wp-content/uploads/2024/02/2.-SEPA-Checklist-Project-Macoma.pdf) was designed for 500 net t/y [S], with a temporary permit [U].

**World total.** All desalination brine, [142 million m³ a day](https://collections.unu.edu/view/UNU:6695) [U], could carry about 0.9 Mt a year inside that limit [D].

**The $128 corner is not evidence:** lab energy from 100 A/m² is granted at four times that current, with half-price membranes [U]. For $5, all else would have to be free and power cost under $4/MWh even at the lowest lab energy [D].

**Outside check.** A plant study we could not open reportedly finds [$848-1,076, perhaps $394 with improvements](https://experts.mcmaster.ca/scholarly-works/3566770) [U].

## 2. Stripping CO2 from water already pumped

Acid turns seawater's bicarbonate into CO2 gas, which is buried. The base then restores the water, which refills from the air. No acid is left over.

- **Best and central** start from the only published co-located estimate we could read, in abstract: [$373 best, $604 likely](https://experts.mcmaster.ca/scholarly-works/1608603) per tonne avoided [S]. We add inflation, storage, ocean monitoring, and incomplete refilling from the air [N, A].
- **Documented:** no citable documented figure was found.
- **Scale.** Seawater holds about 0.0025 mol of dissolved carbon per litre, [9,089 m³ per tonne of CO2 if all of it is removed](https://www.frontiersin.org/journals/climate/articles/10.3389/fclim.2024.1349604/full) [S]; at an assumed 70% removal, about 13,000 m³. A plant taking in 1 million m³ a day yields 28,000 t a year; a power station passing 40 m³/s, about 97,000 t [D]. All desalination intake would give about 7 Mt [D on U].

Whether the published figures include compression is unknown.

## 3. Retired cooling tower

A 2026 German study prices this for 20 coal stations: [€174/t on average, €151-301 by region, 2.3 Mt a year in total](https://www.tugraz.at/fileadmin/user_upload/Events/Eninnov/EnInnov2026/files/lf/165_LF_Sager.pdf) [S]. The tower saves only 9-12% against a new plant of the same size. Making the tower withstand caustic mist is not costed. We add storage, registry and owner's costs [N]. The study's 7% over 25 years is about 8.6% a year; at our 7.5% each figure would fall by roughly $10 [A].

**Test at full scale.** Giving the study's own 1 Mt/y hydroxide plant a free contactor lowers it from $249 to about $212 central, and from $202 to about $168 with fans at best [D on N, A]. So even a free contactor does no better than about $165, and this rests on an assumed 30% of capital-linked extras. No world estimate was made.

## What would change the answer

- **Worth getting:** a year of metered records from an electrochemical ocean pilot: kWh per kg of caustic at its running current, membrane life on real brine, and where the acid went. Even 1.1 kWh/kg at 400 A/m² with five-year, $300/m² membranes gives about $128, not $100.
- **Law.** Discharge needs a permit; [non-binding resolutions](../../evidence/slag_seawater/README.md) limit this to research [N].

## Limits

Brine treatment, staffing, installation, power carbon and rock are assumed; price years are mixed. Papers that would not open are in [`sources.csv`](sources.csv).

`python3 -B attempt.py` writes [`results.csv`](results.csv) and [`ledger.csv`](ledger.csv).

## Independent check (31 Dec 2026, second AI session)

- **Removed:** every figure from a preliminary poster whose authors asked that it not be cited, with its link and quotation. Route 2 loses its documented case; its water volume now comes from a published paper. A brief search found no other documented source. $994 and $544 are unchanged; both rest on one abstract and assumed adjustments.
- **Reproduced:** CSVs matched byte for byte before the edits; regenerated after.
- **Energy:** the reversible 0.83 V is 0.56 kWh/kg of caustic; 1.9-2.5 V at 90-72% current efficiency gives 1.4-2.3 [D on A], covering the note's 1.42-2.02. Precipitation at the outfall is not charged.
- **Confirmed in opened sources:** membrane prices and life, 1.72 kWh/kg, the laboratory energies, the acid quantity, $604 / $373, and the tower study's main figures.
- **Weak:** $600 membranes (unverified), five-year life (assumed), plant capital (about $460 per yearly tonne of caustic, central; no built plant to compare), olivine at $35/t with no dissolution equipment, and a tower best case pairing the cheapest region with the largest site.
- **Ruling:** documented / central / best are 2,150 / 576 / 185 (base to sea), none / 994 / 544 (stripping) and 471 / 288 / 220 (tower). Nothing reaches $100 or beats $165.
- **For the summary:** borrowing a desalination plant's water or a retired cooling tower leaves every defensible case at $185 per net tonne or more, and the lowest one depends on an unverified membrane price.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- (1 Jan 2027 session) **Capture machines now have an expected cost.** With failures counted, a first large plant today is about $916 per net tonne (checker's variants $750-1,070), a mature plant on paper about $289, and by 2035 about $820 ($600-910). Earlier machine figures here are modeled costs without failures, or coarse ([machine note](../../machines_e20/README.md)).
