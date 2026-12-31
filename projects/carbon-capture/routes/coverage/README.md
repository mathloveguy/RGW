# Was any family of carbon removal left out? A completeness audit

> **1 January 2027, later finding:** cost cells below are the 31 December first pass against $5, and many are superseded (forest, ethanol CO2, slurry, microbes). Current figures are on the [$20 page](../target20/README.md) and in the dated lines at the end. Details are in dated lines at the end of this note.

31 December 2026. AI desk check, corrected by a second AI session (end of note). No expert review and no measurement. `python3 coverage.py` writes `coverage.csv`, `gaps.csv`, `ledger.csv` and `sources.csv`. Tags: [S] read in an opened source, [D] derived in the script, [A] assumed, [U] unverified or search summary only. Published cost ranges are claims, not results.

## Findings

1. **One durable family was missed and cannot be closed: seed-applied microbes that speed the weathering of silicates already in farm soil.** It needs no rock, so the usual cost lines disappear. My first pass gives $29 per tonne on laboratory uptake and $8 at best. It gives $4.9 only if a field trial's own "upper limit" is taken as the true rate [D on A].
2. **No other durable family (class A or B) approaches $5 per net tonne** on opened evidence.
3. **Published costs below $5 for land methods do not survive the test.** Soil carbon at -$10 to 3 counts "revenues and cost savings". Wood in buildings at $0 means the switch is "considered negligible" in cost, with the building paying for the wood ([Royal Society](https://raeng.org.uk/media/j1sg4p5w/greenhouse-gas-removal.pdf), Table 2 and sections 2.3, 2.7) [S].
4. **Natural forest management is not a removal at $5 on documented values.** The 441 Mt/y at or below $10 is a judged share, not a supply curve, and the cheap practice behind it avoids logging damage.
5. **Fertilising with soluble phosphate fails** once a real price is used: $5.6-16 per tonne even if every atom works [D].

## What was compared

Opened: [State of CDR, 3rd edition, chapter 10](https://www.stateofcdr.org/asset/SoCDR-Ed3_Chapter-10_Final.pdf); Royal Society 2018; method lists of [Puro](https://puro.earth/carbon-removal-methods), [Isometric](https://www.icao.int/sites/default/files/environmental-protection/CORSIA/TAB/2026/Isometric_MCA-form_April2026.pdf) (its April 2026 filing names 16 removal protocols), [Frontier](https://frontierclimate.com/portfolio) and [XPRIZE](https://www.xprize.org/prizes/carbonremoval); [Griscom 2017](https://bpb-us-e1.wpmucdn.com/blogs.cornell.edu/dist/2/7553/files/2017/11/Griscom2017_Natural-climate-solutions_and_supplement-1be1idj.pdf).

Could not open, in either session: IPCC AR6 WGIII chapter 12 (403) and the National Academies 2022 ocean report (403, bot page). The 2019 National Academies page also returned a bot page.

## Coverage by family

Costs are $ per net tonne from the sibling notes, as they stood at 02:00 on 31 December. Years, boundaries and evidence differ. "-" means none. Small variants are only in `coverage.csv`.

| Family | Note | Status | Central / favorable | Published range | Class |
|---|---|---|---|---|---|
| Air capture, cyclic sorbent | cycle, enrich, levers | covered | 191 whole plant / 35; 10.3-14.9 with gear not costed | 400-2500 (SoCDR, all DACCS, gross) | A |
| Air capture, liquid or looping | claims, levers | covered | 94-232 published / 43 | same | A |
| Electrochemical, membrane, electro-swing air capture | levers/sorbent, levers/regeneration | **partly** | 23-310 / 20, regeneration only | same | A |
| Direct ocean capture | waters, claims | **partly** | - / 17, ideal energy only | 500-2000 | A |
| Electrolytic seawater mineralization (added) | waters | **partly** | - / 30, ideal energy only | - | A |
| Ocean and river alkalinity | waters, challenge, hybrids | covered | 99-219 / 6-25 | 100-150, first plants over 600 | A |
| Natural soda brine to the sea (added) | hybrids | covered | 34 / 8, no site | - | A |
| Enhanced weathering | minerals | covered | 55-190 / 29-70 | 50 to >300 | A |
| **Microbial weathering (added)** | - | **not covered** | 29 / 8; 4.9 on an upper limit | - | A if from silicate |
| Tailings, slag, lime wastes, in situ | minerals, challenge, ancillary | covered | 10-170 / 2.7 (paper only) | tens to >500 | A |
| Carbonated materials, concrete | minerals, levers | **partly** | 115-500 / 9 | 100 to >500 | A |
| Biogenic capture with storage | biogenic | covered for ethanol, biogas; **partly** for power, pulp, waste | 48-65 / 17.5 | 15-400 | A |
| Biochar, bio-oil | bio | covered | 143 / 50; bio-oil 473 | 70-360 | B; A |
| Biomass burial, vaults, injection | bio, claims | covered | 10-50 / 7 | 10-200 | B |
| Biomass sinking (anoxic sea) | - | **not covered** | - | none exists | B |
| Macroalgae | bio | covered | 1257 and up / 480-540 | likely >1000 | B |
| Microalgae | - | **not covered** | - | - | B |
| Wood in construction | - | **not covered** | - | 0 (RS) | C |
| Reforestation | bio | covered | 10.7-11.8 / <=5 before omitted costs | 5-53 | C |
| Forest management, agroforestry | - | **not covered** | - | see below | C |
| Soil carbon; peat and coastal wetland | bio | **partly** | <=10 or none | -45 to 105; 11-300 | C |
| Iron fertilisation | iron | covered | 314 / 2.35 (stacked) | <10 to >10000 | B-C |
| N, P or silica fertilisation; upwelling and downwelling | iron/macronutrient, in progress | **not covered** when checked | - | 100-150 for up/downwelling [U] | B-C |
| Methane and other non-CO2 removal | - | out of scope | | | |

## First-pass tests of the gaps

**Microbial weathering (open).** A *Bacillus subtilis* seed coating on eight North Dakota soybean fields, against six untreated, was followed by 2.02 t/ha/y more inorganic carbon, or 7.4 t CO2 ([Timmermann 2025](https://doi.org/10.1111/gcb.70216), read through PubMed Central) [S, D].

- *Why it could be cheap:* a [seed treatment](https://cropwatch.unl.edu/cutting-seed-treatment-costs-midwest-soybean/) costs about $22/ha [S, similar product, D]; plain inoculant perhaps $5/ha [U]. Monitoring at $3.6-5.4 per tonne comes from the [mrv note](../mrv/README.md).
- *Result:* $4.9-9.7 at the field rate. Reaching $5 needs about 6.8 t/ha/y with the cheapest inoculant [D].
- *Why I doubt it:* the authors call the figure "an upper limit", since cations may come "from non-silicate sources", which would remove little or nothing. If calcium silicate supplied it all, 9.4 t of CaO per hectare would dissolve each year. At 5% CaO [A], all feldspar in the sampled layer would be gone in 4-6 years [D].
- *Lower evidence:* a [63-day soil-column preprint](https://egusphere.copernicus.org/preprints/2026/egusphere-2026-4145/) gives 0.20-0.36 g CO2/kg soil, or 0.8-1.5 t/ha if spread over 30 cm [S, D]. Referees disagree on significance. That gives $29, or $8 at best.
- The company selling the product funded the field study and employs most of its authors [S].

**Biomass sinking.** Fails when residue must be collected: US stover logistics cost [$34.86 per dry tonne](https://inl.gov/content/uploads/2023/07/Tech-Memo-Model-Analysis.pdf) (2007 dollars, grower unpaid) [S], or $20 per tonne CO2 at zero loss [D, 47% carbon A]. Sinking and monitoring are extra. State of CDR says no cost estimate exists for sinking land biomass [S].

**Microalgae burial.** Fails. A [model](https://bura.brunel.ac.uk/bitstream/2438/33733/2/FullText.pdf) gives $661 per net tonne realistic and $181 optimistic, 95% of the realistic cost being growth [S]. The version fed by CO2 straight from air is not net negative in the realistic case.

**Wood in construction.** Fails: wood at $150/m3 and 0.9 t CO2/m3 [both A] costs about $170 per tonne [D]. Class C.

**Agroforestry.** Griscom's supply at or below $10 is zero [S]. Class C.

**Forest management.** Griscom assigns 30% of a 1,470 Mt/y maximum to the low-cost tier. It cites studies showing that reduced-impact logging has "low or negative costs" [S]. The maximum assumes harvests stop, so it is net regrowth. At its growth rates $5 per tonne pays only $2.6-7.1 per hectare a year [D]. Published prices that replace logging income are [$7.90 in the Amazon, $2.43-4.27 in Cambodia and $22-28 in Borneo](https://ueaeprints.uea.ac.uk/84808/1/1_s2.0_S0301479722006673_main.pdf) [S]. With the bio note's leakage, buffer and lowest transaction cost they become $9.7, $3.1-5.3 and more [D]. The cheap slice is avoided loss, not removal from air.

**Soil carbon.** Fails. Sampling alone is about $11-30 per tonne in the [bio note](../bio/README.md) [D there]. A practice that already saves money would happen anyway. The sink fills in 10-20 years [S]. Class C.

**Nitrogen or phosphorus.** Ammonia at the [2025 US price](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-nitrogen.pdf) is $29 per tonne CO2 if every atom works. [Soluble phosphate](https://www.intratec.us/solutions/primary-commodity-prices/commodity/triple-superphosphate-prices) is $16 at a carbon-to-phosphorus ratio of 106 and $5.6 at 300 [D]. Raw [phosphate rock](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-phosphate.pdf) at $100/t is $5.1 and $1.8, but it barely dissolves in surface seawater [A]. At ratio 300 with freight and a registry fee it would need 59% overall efficiency; at 50%, the top of the models in the [iron note](../iron/README.md), it costs $5.7 before iron [D].

**Artificial upwelling.** [One model](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2022.841894/full) finds the uptake "largely offset" by CO2 raised from depth [S]. With no offset at all, a tonne needs about 170,000 m3 of deep water, so $5 buys $0.00003 per m3 [D].

## Would a fuller note on a partly covered family change the answer?

- **Electrochemical and membrane air capture: no.** The [regeneration note](../levers/regeneration/README.md) finds $20 per tonne for a favorable membrane stack before any contactor or storage.
- **Direct ocean capture: no.** Ideal acid-base splitting alone is $17 at $30/MWh ([waters](../waters/README.md)). State of CDR gives $500-700 co-located [S].
- **Power, pulp and waste plants: no.** Pure ethanol CO2 already costs $17.5 at best. At Stockholm Exergi's flue-gas plant the capital charge alone is about $124 ([biogenic](../biogenic/README.md)).
- **Concrete: no for products**, because CO2 from air carries the capture cost. Crushed concrete in open air is $115 up on field data ([hybrids](../hybrids/README.md)).
- **Soil, peat and coast: not for durable removal.** All are class C. State of CDR says rewetted peat "mostly" remains a potential source [S], and Griscom finds no coastal restoration at or below $10.

## Is a family missing that could approach $5?

**One candidate, microbial weathering, is unresolved.** I think it unlikely, because the only rate that passes is an upper limit that seems too fast to last. The test that would settle it is a multi-year field trial that traces the cations to silicate and measures the whole soil profile. Until then the study should say "no examined durable route reaches $5", not "none can".

## Limits

Three major taxonomies were not opened, so a method listed only there could be absent. Clay-assisted sinking, deep-rooted crops and similar ideas were added from general knowledge [U] without a cost. Sibling notes were read at their openings, ledgers and check sections, not in full. "Covered" means a note addresses the family, not every variant.

## Independent check (31 Dec 2026, second AI session)

**Held**

- The script regenerated all four CSVs unchanged before edits.
- Reopened and matching: Griscom Table S4 (441, 0 and 0 Mt/y), Royal Society Table 2, the $34.86 logistics cost, $661 and $181 for microalgae, State of CDR on direct ocean capture and wood.
- Fail verdicts for biomass sinking, microalgae, wood, agroforestry, nitrogen, soil carbon and direct ocean capture.

**Corrected (old -> new)**

- Conclusion: "no missing durable family" -> one, microbial weathering, is open.
- Families added: microbial weathering, seawater mineralization, soda brine, air capture with ocean storage, alkaline minerals in sea sediment, clay-assisted sinking, lasting CO2 products, minor plant and animal routes. Silica joined the nutrient row.
- Phosphorus: $4-11, unresolved -> $5.6-16, fails. The assumed $700/t P2O5 was below market; raw rock is now shown separately.
- Ammonia: $400/t assumed, $23 -> $496/t published, $29.
- Forest management: "the one point I would not close" -> fails as removal; the 441 Mt/y is a default share.
- Cyclic sorbent: 82-135 / 7.0 -> 191 / 35, because the 7.0 assumed a sink of 100 kg/t and tailings hold 8-19.
- Wastes: 5-102 / 2.3 -> 10-170 / 2.7. The challenge note added a natural baseline, and the old 5 was a range end.
- Ocean alkalinity central: 20 -> 99-219. The 20 was a stone-price floor, not a central case.
- Macroalgae: 480-540 moved from central to favorable, as it assumes the best sites.
- Royal Society reading of $0 for wood and the soil-carbon profit: assumed -> confirmed in its text.

**Could not check**

- IPCC chapter 12 and both National Academies reports; Jones 2014; the logging-cost study (timed out).
- The microbe's real price, any company cost, and the field paper's supplement. Inoculant prices are for similar products.
- Phosphate prices are from a page that calls its data illustrative; how fast rock dissolves at sea.
- Frontier and XPRIZE lists were not reopened. Notes edited after 02:00 are not reflected.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Lime pools, restated in 2025 dollars.** These replace the pool costs quoted in this note, whose pond prices mixed dollar years. Favorable unlined: $13-41 humid, $22-49 dry (was 13-35, 22-44). Favorable lined, humid: $113-166 (was 77-138). Central, unlined to lined: $124-398 humid, $268-542 dry (was 124-295, 268-439). The uptake needed for $10 and $5 stays at 163 and 511 t CO2/ha/y ([pools, later finding](../pools/README.md#later-finding-dollar-basis-31-dec-2026)).
- **Adversarial rounds after this note.** Three rounds priced thirteen more cases, and none reaches $5. Best figure per net tonne, on favorable inputs:
  - Mine-clearing debris buried: $8.5, but not removal ([round one](../redteam/README.md)).
  - Forest slash piles buried: $11 ([round one](../redteam/README.md)).
  - Floating Sargassum sunk: $25 ([round one](../redteam/README.md)).
  - Red mud farmed: $20 ([industrial](../redteam2/industrial/README.md)).
  - Attarat oil-shale ash worked in lifts: $27 ([industrial](../redteam2/industrial/README.md)).
  - Crushed concrete held longer: $59 ([industrial](../redteam2/industrial/README.md)).
  - Gypsum on red mud: $44 ([gypsum](../redteam2/gypsum/README.md)).
  - Mangroves, alkalinity export: $49 ([natural](../redteam2/natural/README.md)).
  - Iroko trees: about $19,000 ([natural](../redteam2/natural/README.md)).
  - Salt marsh, alkalinity export: $690 ([salt marsh](../redteam2/saltmarsh/README.md)).
  - Base from desalination brine: $185 ([engineered](../redteam3/engineered/README.md)).
  - CO2 stripped from seawater already pumped: $544 ([engineered](../redteam3/engineered/README.md)).
  - Retired cooling tower as contactor: $220 ([engineered](../redteam3/engineered/README.md)).
- **Screened in those rounds but not priced.** Reasons are the rounds' own; this audit did not judge them again. Round one lists no further candidates.
  - From [industrial](../redteam2/industrial/README.md):
    - Lime-softening plants, lime sludge, pulp-mill lime mud, soda-ash beds: by-product CO2 would otherwise be vented, or the solid is already carbonate.
    - Greek and Turkish high-lime lignite ash: no dump uptake data found.
    - Cooling towers, ventilation, dust control, de-icing: the base must be bought.
    - Kiln dust, lime-treated mine water: small or reused flows; bought lime's kiln CO2 offsets the uptake.
  - From [natural](../redteam2/natural/README.md):
    - Irrigated drylands flushing bicarbonate: about 2,270 m3 of extra water per tonne.
    - Seagrass: about 0.07 t/ha/y modeled without carbonate dissolution.
    - Desert and playa soil uptake: where the carbon goes was not established.
    - Termites, earthworms, ants: no field rate of extra weathering found.
    - Glacial flour, volcanic ash: spreading it is the cropland-rock case already costed.
    - Karst springs and water plants: the calcium is from carbonate rock.
    - Shellfish, coralline algae: making calcium carbonate releases CO2.
    - Recharge through reactive rock: placing the rock is the crushed-rock cost again.
    - Peat, permafrost: organic carbon, not shown to last 1,000 years, mostly avoided loss.
  - From [engineered](../redteam3/engineered/README.md), dropped after a rough figure at most:
    - Seawater electrolysis with rock for the acid: $110 of power alone, and the same acid problem.
    - Existing chlor-alkali caustic: already sold, so more must be made; power about $127.
    - Mine shafts or large buildings instead of fans: only 2,400-12,000 t of CO2 a year each.
    - Solar updraft tower: about $120 for draft alone.
    - Polar freezing: heat exchangers alone about $300.
    - Desert day-night swing: $25-411 left after removing energy.
    - Solar regeneration of carbonated rock: the lime and magnesia loop, already rebuilt.
- **Biomass rows.** Burial at 10-50 / 7 is replaced for purchased or free wood by $72-91 central (about $180 if branches decay as in landfill tests) and $25-32 best with free slash, $47 bought; straw is $158 central ([biomass rebuild](../replication/biomass/README.md)). Field biochar is $112 central and $22 best, or $26-39 with soot or methane at published high factors. Both are class B.
- **Ocean rows.** Iron on a 100-year count is $161 central and $16 best, and the 2.35 is a paper case. Phosphate is $107 and $34, not $100 and $25; urea is $270 and $110 ([ocean rebuild](../replication/ocean/README.md)). No defensible case is below $5 in any storage class.
- **Rows rebuilt since.** Central / best per net tonne. Enhanced weathering on cropland: $417 / 127, documented no net removal shown, not 55-190 / 29-70 ([cropland-rock rebuild](../replication/croprock/README.md)). The 6-25 in the ocean and river row was alkaline wastewater, now $19 / 10 at 100,000 t a year and $68 / 31 at 20,000 ([effluent rebuild](../replication/effluent/README.md)). River limestone fines are $25-43 at best with no honest central ([river-fines rebuild](../replication/riverfines/README.md)).
- **Lime pools (checked).** The 2.7 in the wastes row is withdrawn: $13-35 humid and $22-44 dry on favorable inputs with no liner, $77-86 with the cheapest one, $124-439 central ([pools note](../pools/README.md)).
- **Microbial weathering.** A blind rebuild ([microbe rebuild](../replication/microbial/README.md)) finds no honest central cost ($224 only if a gain of 0.5 t CO2/ha/y is real) and about $17 at best (13.8-30). These replace the $29 / 8 / 4.9 here and the microbial note's $197 / 62 / 8.3. A $5 cost needs about 5.1 t/ha/y at best prices. The field re-analysis is prepared, not run.
- **Slag to the sea.** Shore slag is about $130 central and $33 favorable ([slag reconciliation](../replication/reconcile_slag/README.md)), so slag does not lower the wastes row.
- **Settled figures.** Central / best, all-in in 2025 dollars: resin air capture $365 / 56, calcium loop $249 / 184, solid amine $371 / 165, waste-lime film $219 / 77 ([resin and waste-lime film](../replication/reconcile_lowest/README.md); [calcium loop](../replication/reconcile_machine/README.md); [amine](../replication/reconcile_amine/README.md)). Fresh waste lime in thin layers is $79-82 / 12.7-14.5 in a humid climate and $116-117 / 17.5-19.9 in an arid one ([thin-lime reconciliation](../replication/reconcile_lime/README.md)). These replace the 94-232 / 43, 191 / 35 and 192 / 37 values. The finding that no other durable family approaches $5 stands; a last attempt with three new routes also failed ([red team](../redteam/README.md)).
- **Other rows that moved.** Tilled slag is about $220 / 24 and tailings $400 / 41, so the "10" in the wastes row is withdrawn ([inplace](../inplace/README.md)). Soda brine has no known site and was set aside at $30 or more ([soda_lakes](../evidence/soda_lakes/README.md)). Phosphate is $100 central and $25 best in full ([macronutrient](../iron/macronutrient/README.md)). Field-kiln biochar is $100 / 23 ([biochar](../biochar/README.md)).
- **Second sweep.** Thirteen further candidates were screened and none reaches $5 ([sweep](../sweep/README.md)). The finding that no other durable family approaches $5 stands.
- (1 Jan 2027 session) **Test M1 has been run, with no registered verdict.** The script stopped on its own design check because one field, QT-PV, holds both treatments ([re-analysis](../microbial/reanalysis/README.md)).
- (1 Jan 2027 session) **The data do not decide.** Exploratory field-level analyses of the same file give a gain of 1.46 t CO2/ha (95% -12.4 to 15.3), against the article's point-level 7.4, and the route does not pass the $20 expected test ([field check](../microbial/fieldcheck/README.md): about $1,030 per net tonne, a paper case resting on priors).
- (1 Jan 2027 session) "The field re-analysis is prepared, not run" is out of date. Microbial weathering remains unresolved.
- (1 Jan 2027 session) **Ethanol CO2 (not air capture), rebuilt.** Expected about $75 at the best documented plant and $64-81 across deployments, with no documented supply at $50 or less ([plant note](../biogenic_e20/README.md); [blind rebuild](../replication/fermentation/README.md)). The '48-65 / 17.5' for biogenic capture is out of date for ethanol.
- (1 Jan 2027 session) **Forest, settled.** Class C (decades): expected $63 a net tonne on priced pasture in Acre, $96 in Pará and $24 on unsited modeled land; no examined documented deployment is at an expected $20 or less, and renewal for 1,000 years costs at least $41 ([forest reconciliation](../replication/reconcile_forest/README.md)). The reforestation row's '10.7-11.8 / <=5 before omitted costs' is out of date.
- (1 Jan 2027 session) **Slurry injection was never priced.** [coverage.csv](coverage.csv) marks 'Biomass burial / injection' as covered at class B, $10-50, but those are wood-burial estimates ([second $20 search](../sweep_e20/README.md)).
- (1 Jan 2027 session) **Slurry injection has now been priced.** The 'never priced' line above is out of date: $1,120 at Los Angeles and $840 in Kansas expected, storage class unproven, no supply at $50 ([slurry note](../slurry_e20/README.md)). The coverage table's 'covered, 10-50' still refers to wood burial.

**Later finding (1 Jan 2027):** The 1,000-year renewal figure of at least $41 is for the reconciled modeled case; the [design note](../forest_design/README.md) gives $38-46 on modeled land and at least about $71 on documented land.
- (1 Jan 2027 session) **Capture machines now have an expected cost.** With failures counted, a first large plant today is about $916 per net tonne (checker's variants $750-1,070), a mature plant on paper about $289, and by 2035 about $820 ($600-910). Earlier machine figures here are modeled costs without failures, or coarse ([machine note](../machines_e20/README.md)).
- (1 Jan 2027 session) **Other land routes, class C.** Regeneration on cropland, trees in pasture or among crops, soil carbon, mangroves and grazing are now costed with failures counted: none reaches $20, the lowest documented at scale is about $90, and no documented programme has a measured gain on its own land ([class C note](../classc_e20/README.md)).
- (1 Jan 2027 session) **Survival of regrowth measured; forest design figures moved.** The best design on documented Acre land is now about $58 per net tonne (range $42-82), not $48, and the far-western zone about $45 ($31-63), not $37, with documented supply about 0.09 Mt a year ([standing note](../standing_e20/README.md)).
- (1 Jan 2027 session) **Forest family re-priced with measured survival, checked.** Carry: ordinary programme on documented Acre land $77 a net tonne (51-114), Pará $117, modeled land $29, not $63, $96 and $24; real programmes about $77-92 if payment stops, not $45-83; renewal for 1,000 years at least $81 (documented Acre), $67-105 (far west) and $44-62 (modeled), not $71, $56-77 and $38-46. Class C; the loss on paid land is inferred ([standing note, family part](../standing_e20/README.md)).
- (1 Jan 2027 session) **A third sweep, by matrix.** [coverage_e20](../coverage_e20/README.md) crosses mechanisms with end points and inputs and compares a second list; it shows no mechanism meeting an expected $20 at a documented site and does not claim completeness.
- (1 Jan 2027 session) **Sinking biomass in oxygen-free basins, later note.** [anoxic_e20](../anoxic_e20/README.md) prices bagasse sunk in the Orca Basin: expected $256 a net tonne on a 100-year reading, floor $34; storage class unproven and only a research trial is permitted. The table's "not covered" line for it is superseded.
