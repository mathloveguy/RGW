# Second sweep: thirteen routes the other notes missed or barely covered

31 December 2026. AI desk work and **first-pass screening, not a cost estimate**. No measurement and no expert review; a second AI session checked it (last section). `python3 -B sweep.py` reproduces every number and writes `candidates.csv`, `ledger.csv` and `sources.csv`.

Tags: [S] read in an opened source, [D] derived in the script, [A] assumed, [U] search excerpt only, [N] from a sibling note.

**No candidate passes $5 per net tonne, and after the check none is open as a deployable route.** One paper corner remains (lime swap, $1.4), which needs price parity and a crediting method that does not exist.

## Verdicts

Dollars per net tonne of **air removal** [D on A]. The low end stacks favorable inputs. Limits F1-F7 are those of the [challenge note](../challenge/README.md). "Covered" means another note already treated it.

| # | Candidate | First pass | What binds | Verdict | Elsewhere |
|---|---|---:|---|---|---|
| 1 | Slag or other silicate instead of farm lime | 6.7-249 | monitoring per hectare, slag strength, price | Cannot reach $5 with field monitoring | one line only |
| 4 | Red mud into sulfidic sea mud | 9.7-113 by barge; 3.9-5.9 by pipeline on paper | dumping law; no solids outfall found; unmeasured pyrite | Cannot reach $5 on current evidence | red mud yes, this mechanism barely |
| 2 | Cooling towers, building ventilation | 24-76 | F4 base, F3 handling | Cannot reach $5 | covered |
| 3 | Bought brucite, soda ash, trona | 14-521, base alone | F4 base | Cannot reach $5 | covered |
| 3 | Free lime mud | 4.4 for one haul alone (not a total) | no free supply or sink | Cannot reach $5 | covered |
| 5 | More slag fertilizer on rice paddies | 24-89 | F3 handling | Cannot reach $5 | new |
| 6 | Reactive aggregate on unpaved roads | 30 | F3; F7 additionality | Cannot reach $5 | new |
| 7 | Less acid-forming nitrogen fertilizer | 16-32 at a $0.10/kg N premium | F4 | Cannot reach $5; avoided release | new |
| 8 | Scale inhibitor in hard water | 33-103 | F5 water | Cannot reach $5; avoided release | new |
| 9 | Olivine as beach-nourishment sand | 16-186 | F4, slow dissolution | Cannot reach $5 | covered ([waters](../waters/README.md)) |
| 10 | Carbonate fines into sea mud | 7.9-122 | F3 handling, monitoring, F4 | Cannot reach $5 | partly covered |
| 11 | Leaching natural soda from alkali soils | 113-555 | F5 | Cannot reach $5 | new |
| 12 | Silicate in livestock bedding or manure | 407 | F3 | Cannot reach $5 | new |
| 13 | Rock powder instead of potash | 407 if rock is bought | F3, F7 | Cannot reach $5 | new |

Storage would be dissolved bicarbonate or carbonate (class A). Row 4 also needs the pyrite to stay buried. Rows 7 and 8 are class A only once the bicarbonate is in the sea.

## 1. Silicate instead of farm lime

**Mechanism.** Both neutralize soil acid, but limestone brings its own rock carbon. Per unit of neutralizing power, the swap improves the balance by 0.44 t CO2 per t of limestone equivalent. If a share *f* of the acid is carbonic acid, only *f* of the 0.44 t is extra uptake from air; the rest is rock carbon not released [D]. [West and McBride](https://www.canadianwollastonite.com/wp-content/uploads/2021/11/The-contribution-of-agricultural-lime-to-carbon-dioxide-emissions-in-the-United-States.pdf) estimate that about 38% of US farm lime is dissolved by nitric acid [S], so *f* near 0.6 is the documented value.

**Air removal alone**, per net tonne [D on A, N]:

| Case | Inputs | $ |
|---|---|---:|
| Documented | *f* = 0.62; slag worth 22/77 of lime; same price per tonne; [monitoring note's](../mrv/README.md) field model; $3 fee | 249 |
| Central | *f* = 0.5, 80% reaction, grinding $6, slag 0.7 of lime, $3 fee | 113 |
| Favorable | price parity per unit of effect, *f* = 0.7, full reaction, $0.23 fee | 6.7 |
| Favorable, no per-hectare records | as above | 2.9 |
| Paper corner | as favorable, credited from tonnage alone with no field sampling | 1.4 |

**Why the earlier $4.2 was wrong.** It rescaled only the sampling term. The model also charges $1 per hectare a year for area records [A]. The swap removes only about 0.3 t CO2 per hectare a year, so that line alone is more than $3 per tonne. Thin spreading over many farms does not get under $5 with the [minerals](../minerals/README.md) or [monitoring](../mrv/README.md) notes' methods.

**The corner.** Tonnage of slag replacing lime is easy to meter, and the total benefit (removal plus avoided release) barely depends on *f*. A registry could apply a published share without sampling fields. No method found here allows this, and the corner keeps a 20% error discount [A]. It allows a premium of only $0.93 per t of limestone equivalent, omits a verifier, and with a $3 fee reaches about $4.5.

**Slag strength matters.** In [one study](https://archive.lib.msu.edu/tic/golfd/article/2003nov47.pdf), steel furnace slag had an effective value of 22 against 77 for farm lime [S, one coarse sample]. Then 3.5 t of slag replace 1 t of lime. At central chemistry, the slag's own natural carbonation then cancels the whole removal [D on A].

**Price.** USGS says steel and air-cooled slags are [generally cheaper than aggregates](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-iron-steel-slag.pdf) per tonne [S]. I opened no farm price for agricultural slag. Where it is cheaper per unit of effect, farmers can switch unaided, and slag already sold for liming is baseline.

**Scale.** US lime use was [10-25 Mt/y](https://essd.copernicus.org/articles/18/8801/2026/) [S], so at most 2.2-5.5 Mt CO2/y at *f* = 0.5 [D], before slag supply.

**Not checked.** Legal metals limits (chromium, vanadium) for farm slag. A model [preprint abstract](https://groups.google.com/g/carbondioxideremoval/c/j-SjCa3sD-k) says liming itself can remove carbon in less acid soil, leaving less rock-carbon release to avoid [S].

## 4. Red mud into sulfidic sea mud

**Chemistry.** Sulfate reduction makes bicarbonate, but it is lost when the sulfide reoxidizes. Burying it as pyrite keeps 4 equivalents per iron atom, about 2.7 t CO2 per tonne of iron [D]; FeS keeps half. This is extra only where sulfide would otherwise escape for lack of iron, and only while the pyrite stays unoxidized. Air uptake happens when that water reaches the surface, which is delayed for deep sites.

**Field evidence.** The best-studied case is Gardanne, France. A [2026 paper](https://comptes-rendus.academie-sciences.fr/geoscience/articles/10.5802/crgeos.341/) says solid discharge ended in January 2016 and only residual liquid effluent has left the pipe since [S]. It reports no sulfide or pyrite data. A search excerpt on porewater reports stronger iron and manganese reduction under the deposit, not sulfide burial [U; page returned 403]. I found **no published measurement of pyrite or alkalinity gain from red mud at sea**.

**Is any pipeline left?** Alteo's effluent went from [75,000 to 35 mg/L suspended solids](https://icsoba.org/assets/files/publications/2021/Shorts/BR16S%20-%20Improvement%20of%20Discharged%20Water%20Quality%20by%20Alteo%20Gardanne.pdf), and the company was moving off bauxite [S, 2021]. I found no refinery sending solids to sea today; the search was not exhaustive.

**Law.** Under the [London Protocol](https://www.epa.gov/sites/default/files/2015-10/documents/lpamended2006.pdf), disposal from vessels is allowed only for listed materials, and industrial waste is not listed [S]. So the barge variant is barred for parties. A pipe from land falls outside that definition and depends on national and regional law.

**Cost.** By barge, $5 needs more than all the iron to react. By an existing pipeline at $0.50 per wet tonne [A], it needs 42% of the iron as lasting pyrite ($3.9 at 80%, $5.9 at 30%). Those figures borrow a metered outfall's monitoring and a $0.23 fee; with a $3 fee they are $7.2-9.1 [D on A]. A short laboratory test took up [5.2 mg sulfur per gram](https://eprints.whiterose.ac.uk/99779/) [S], about 12 kg CO2/t. A Baltic model calls iron [the ultimate limiting factor](https://bg.copernicus.org/articles/16/437/2019/) [S], which supports the mechanism, not the cost. A million tonnes a year would need 100,000-500,000 ha at [fish-farm model rates](https://www.globalseafood.org/advocate/can-burying-sulfide-with-reactive-iron-capture-millions-of-tons-of-carbon/) [D on S].

## 2-13. The rest

- **2. Towers.** The [waste-lime machine](../levers/README.md) without contactor and fan, with half the upkeep [A]. Blowdown loses a further $28 of alkali. Noya's [under $100/t](https://techcrunch.com/2021/02/24/noya-labs-turns-cooling-towers-into-direct-air-capture-devices-for-co2-emissions/amp) was a projection [S].
- **3. Bought bases.** $5 allows $6.4 per tonne of brucite. No natural brucite price was found; crushed-stone price ($18.50 [S]) already gives $14. Magnesium hydroxide lists at [$490-796/t](https://www.imarcgroup.com/news/magnesium-hydroxide-price-index) [S, vendor index], or $382-620 per tonne of CO2.
- **5-6. Paddies and roads.** Haul alone, for the extra tonnes, is too dear; on roads one $1.31 haul at 60 kg CO2/t [A] is $22.
- **7. Nitrogen.** A kilogram of N acidifies away at most 3.1 kg CO2 as urea or ammonia, 6.3 kg as ammonium salts, so $5 allows $0.016-0.031/kg extra.
- **8. Inhibitors.** Phosphate at [0.2 mg/L](https://agris.fao.org/search/ru/records/65df05b40f3e94b9e5d42dd1) stopped calcite in simple solutions [S]; the CO2 kept cannot pay for the dose.
- **9-13.** Olivine's extra price, handling plus monitoring of fines, drainage (about 5 t/ha once, so $26/ha), and rock for bedding or potash each exceed $5.

## General lesson

When someone else already pays to move a material, the project can afford very little on top, and per-hectare or per-site monitoring can use it all. If the substitute is already cheaper, the switch may happen anyway.

## Limits

- Most yields, handling costs and premiums are assumed. Permits, land, toxicity control and closure are unpriced, dollar years are mixed, and capital charge was not varied.
- Coverage by other notes was checked by keyword search.
- Several pages were read through a summarizing tool. [sources.csv](sources.csv) lists what would not open.

## Independent check (31 Dec 2026, second AI session)

An AI check, not expert review.

**Confirmed.** The first version's CSVs reproduced byte for byte. The stoichiometry of the lime swap and of pyrite burial holds, and removal was kept apart from avoided release. The eleven rejections stand.

**Corrected.**
- Lime swap $4.2-104, "open" -> $6.7-249, cannot reach $5 with field monitoring; $1.4 corner added. Premium limit $0.22 -> none with field monitoring.
- Red mud "open for pipeline only" -> not open on current evidence.
- Nitrogen "at most 3.1 kg, $32" -> up to 6.3 kg, $16-32.
- Rows 2, 3 and 9 marked as covered elsewhere.
- Magnesium hydroxide price added.

**Could not check or open.** Parc national des Calanques page, two ScienceDirect papers on Gardanne (403, not retried); a farm price for agricultural slag; natural brucite price; metals limits; whether any refinery elsewhere still pipes solids to sea. The monitoring rescaling reuses the monitoring note's assumed records, staff and error values; those decide the favorable case.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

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
- **Waste-lime machine.** Row 2 (cooling towers) borrows lines from the waste-lime machine in the levers note. That machine is now $219 central and $77 best, all-in ([resin and waste-lime film](../replication/reconcile_lowest/README.md)), against $104 and $39 when this row was built. The $24-76 was not recomputed and is probably low. No verdict changes.
