# Challenge: can any cross-family route reach $5 per net tonne?

31 December 2026. AI calculation and desk reading. No measurement and no expert review.
Checked by a second AI session (end of note). Tags: [S] read in an opened source, [D] derived in [`challenge.py`](challenge.py), [A] assumed, [U] seen only in a search excerpt, [N] from a sibling note.

## Findings

1. **No pass.** Twelve attempts were built, six of them absent from the sibling notes. None meets the $5 test at a named site with documented values.
2. **Both slag-to-sea attempts are far from $5 on the published seawater evidence** ([evidence](#seawater-evidence-cases-attempts-3-and-4)). With the haul charged, slag in cooling water is **$32 favorable and $86 central**, with no documented outfall yield; gravel slag on a tidal shore is **$12 favorable, $34 central and $132 at the documented share** (a land analog) (Puro fee, tonnes not discounted, the basis to use when comparing notes) [D on A]. Discounting delayed tonnes at 7.5% gives $36 / $97 and $14 / $42 / $163. No evidence case with the haul charged is at or below $10. The earlier $7.1 and $7.5 rest on shares that no published seawater result supports.
3. **Only two constructions fall below $5, both on paper only:**
   - Acetylene-lime slurry in unlined shallow pools: $2.7/t, or $3.8-6.0 with a registry's published fee. It rests on a film-theory uptake rate [A] and on rain replacing evaporation. No site found.
   - A tunnel draining Lake Van to the Tigris: $3.9/t at 300 m³/s if damage to the river counts as zero. That is more than twice the water the lake receives (about 133 m³/s [U]), and it would salt about 31,000 m³ of river water per tonne. It fails.
   - Tilling acetylene-lime yards, previously $4.9, is $5.7/t once the spent layer has to be stripped. It fails.
   - Added by the haul audit: slag on a tidal shore with the haul taken as already paid is $3.7/t (Puro fee) at 1 Mt/y. It is a **paper case**, because that haul credit and additional removal mostly exclude each other ([addendum](#haul-credit-audit-31-dec-2026)). With the haul charged it is $7.5 at that assumed 100% share, and $12 at the 50% share of the evidence cases ($14 discounted).
4. **The general argument is a set of cost estimates, not a proof.** Physics does not forbid $5. None of the seven "floors" is a physical floor; only the stoichiometry inside F4 and F5 is fixed.

## Attempts

$/net t, storage class A, 7.5% capital charge. "Favorable" stacks the best inputs and uses a $0.05 registry fee that no registry offers. Single numbers mean only the breaking lines were priced, so they are too low. Land, water, monitoring of discharges and closure are mostly not priced as separate lines (see `items_missing` in [`ledger.csv`](ledger.csv); closure sits in a 10-15% overhead). Dollar years are mixed, not restated to 2025. Line items are in [`lines.csv`](lines.csv), the full table in [`attempts.csv`](attempts.csv).

| # | Attempt (* = not in any note) | Central | Favorable | What breaks it | Rank |
|---|---|---:|---:|---|---:|
| 1 | Till acetylene-lime yards* [rate U] | 43 | 5.7 | yard area; natural carbonation; lime is cement feed | 3 |
| 2 | Acetylene-lime slurry in shallow pools* [yield U] | 58 | 2.7 | liner, crust, water, no site | 1 |
| 3 | Slag into cooling water | 86 | 32 | dose cap, grinding, haul; no outfall yield | 7 |
| 4 | Unground slag on a tidal shore | 34 | 12 (documented share: 132) | reaction share over ten years, haul | 4 |
| 5 | Lake Van tunnel* | 310 | 3.9 | river damage; unsustainable flow | 2 |
| 6 | Reflood acid soil, East Trinity* | >100 | >100 | avoided release, 2,300 t/y | 11 |
| 7 | Coal-seam-gas brine to sea, Queensland* | 146 | 146 | pipeline for 19 kt/y | 12 |
| 8 | Faster spigot rotation, Mount Keith | 60 | 60 | $82,000/y total budget; mine idle | 8 |
| 9 | Chrysotile tailings into seawater, Baie Verte | 16 | 16 | haul; asbestos | 5 |
| 10 | Sluice basaltic silt to fields, Blue Nile* | 19 | 19 | 56 t silt per tonne; not measurable | 6 |
| 11 | Softening sludge to river, Des Moines | 79 | 79 | 10 kt/y; hard water | 9 |
| 12 | Basalt fines at a canal head, Deccan | 86 | 86 | 6% reacts in ten years | 10 |

Rows 3 and 4 are the evidence cases (haul charged, Puro fee, tonnes not discounted, like every other row). Rank is by the favorable figure: 1 to 3 are paper cases that fail or are conditional, and the [in-place note](../inplace/README.md) puts attempt 1 at $16. Ranks are not like for like: only rows 3 and 4 were rebuilt on checked evidence.

At 5% / 12.5% capital charge the favorable pool is $2.1 / $3.7 and the superseded no-grinding outfall case $6.5 / $8.3 [D].

**1. Tilling acetylene-lime yards.** This by-product is 70-80% Ca(OH)₂; pressed wet slag holds 30-40% water [S, [ZKG](https://www.zkg.de/en/artikel/zkg_Application_technology_of_calcium_carbide_slag_a_case_study_concerning-3535204.html)]. A turned surface might take up 40-97 t CO₂/ha in its first year [D on **U**: two search excerpts on mortar and brick, not on this material, not opened]. All yard costs below depend on that. One field pass costs $47/ha [N]. Four things break it:
- *Area.* With central inputs no yard area reaches $5; the limit is $31/t.
- *Depth.* A 0.2 m tilled layer [A] holds about 620 t CO₂/ha, under four years at the favorable rate. Then the carbonated layer must be stripped [A, D].
- *Natural carbonation.* A preprint (not peer reviewed) reports that stockpiled carbide slag carbonates 69% (50-92%) a year [S, [table](https://assets-eu.researchsquare.com/files/rs-5763182/v1/8de3a2256eb3bdff734d52bf.docx)]; see [wastelime](../evidence/wastelime/README.md). The cases here assume only 15% [A]. If the preprint is right, little is additional.
- *Other uses.* Several Chinese cement lines run on this lime [S]. Each mole replacing limestone avoids one mole of CO₂, exactly what carbonation stores, so diverting it gains nothing [D].

The CO₂ it takes back was released when limestone was burnt to make the carbide. Counted against the chain that made it, this is not net removal; it counts only against a baseline where the waste sits unreacted.

**2. Slurry pools.** [Morales-Flórez et al. 2011](https://core.ac.uk/download/187420844.pdf) report up to 88% conversion in open pools and estimate 476 kg CO₂ per dry tonne [**U**, access refused; slag tonnage here depends on it]. A clean, mixed surface takes up at most about 159 t/ha/y by film theory [D on A]; air-side resistance would lower that to roughly 135 [D on A], and settled solids must be stirred to keep the water saturated. A minimally lined pond at $7.91/m² [N] then costs $37/t before baseline, and film alone $2.4/t. The $2.7 case needs earth dikes at $0.25/m² [A], no surface crust, no liner under a pH 12 liquid, 2.1 Mt/y of unused lime, rain equal to evaporation and only 15% natural carbonation. In a dry climate make-up water (about 75 m³/t, $0.05/m³ [A]) raises it to $7.7. With 69% natural carbonation it is $7.3. **Conditional on all of these.**

**3. Slag into cooling water.** *The yields, grinding and dose in this paragraph are superseded by the [evidence cases](#seawater-evidence-cases-attempts-3-and-4).* Contact water is free because it already flows. Korean plants discharge 58.5 km³/y, and coastal plants worldwide 300-1,066 km³/y [S, [Ko & Kim 2024](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2024.1338832/pdf)].
- *pH.* Korean effluent standards are pH 5.8-8.6 [S, [Table 13](https://www.law.go.kr/LSW/flDownload.do?flSeq=156733297)]; whether they bind once-through cooling water was not checked. Adding +500 µmol/kg gives about pH 8.7 before uptake [D on A], so the central case uses +400. US federal pH limits exempt once-through cooling water [S, [40 CFR 423.12](https://www.law.cornell.edu/cfr/text/40/423.12)]; state limits were not checked.
- *Flow.* At +500 µmol/kg each m³ carries 19 g of CO₂, 52,000 m³ per tonne [D]. That caps CO₂ at 95 kt/y at the Dangjin coal plant (6 GW [**U**], 60% load [A]; 76 kt at +400) and 158 kt/y at Hanul nuclear ([5.6 billion t in eight months](https://www.asiae.co.kr/en/article/2020102211090875281) [S]).
- *Dissolution.* Steel slag ground to 50-200 µm released its alkalinity over days, not hours [S, [Moras 2024](https://www.frontiersin.org/journals/climate/articles/10.3389/fclim.2024.1396487/full), BOF and arc-furnace slag, not ladle slag]. Grains would settle near the outfall long before [A]. Uptake there is unmeasured.
- *Central* adds grinding ($6/t; the yield was measured on milled slag), realized uptake 0.70 instead of 0.85 [A, within 0.6-0.8 in the [water note](../waters/README.md)] and the +400 cap: $40/t, $61 for one plant alone.
- *Favorable* grants equilibrium uptake, +500, a free haul, no grinding, $2M of equipment and one operator per plant: $7.1. Free monitoring would make it $3.7. Charging the $1.31 haul, as attempt 4 does, gives $10.9, or $12.0 with Puro's fee; see the addendum. Each 10 km of truck haul adds about $8/t [D on N], so it needs a steel mill next door. No mill near Hanul was identified.

Ladle slag that crumbles by itself could avoid grinding, but ten such plants would need the ladle slag of roughly 160 Mt/y of steel [D on **U**].

**4. Tidal shore.** *The 30% and 100% shares here are assumed and not supported by published seawater evidence.* The tide removes the flow cap and the equipment. Loading and hauling at $1.31/t of slag [N] still costs $11 per tonne of CO₂ at 30% reaction. Consett shows 3.6% [N]. With no haul or loading charge the extent no longer changes the modeled cost ($3.7 at any extent), only the slag needed for 1 Mt CO₂: 2.5 Mt/y at 100%, 8.3 at 30%, 69 at 3.6% (gross; 2.6, 8.8, 73 net) [D]. Korea made 29.6 Mt of all slags in 2024 [N].

**5. Lake Van.** Its alkalinity is about 151-156 meq/L [U], worth 1.6 kg CO₂ per tonne of water on reaching the sea [N]. The lake receives about 4.2 km³/y of rain and runoff, 133 m³/s [**U**, search summary of a [2023 study](https://link.springer.com/article/10.1007/s13201-023-02095-x)]. The $3.9 case draws 300 m³/s, so it mines the lake (half of it in about 30 years) and needs a deep intake; at 133 m³/s it is $6.7 and at 100 m³/s $8.3. I assumed a 10 km tunnel at [€25-30M/km](https://ec.europa.eu/regional_policy/sources/studies/assess_unit_cost_rail/annex_13_case_study_tunneling.pdf) [S for rail tunnels]. Diluting its 22 g/kg of salt [U] to an irrigation limit of about 0.45 g/L [U] uses 31,000 m³ of fresh water per tonne. If that water is worth more than $0.00016/m³, the damage alone exceeds $5.

**6-9.** East Trinity's drained soil leaked [about 3,000 t of sulfuric acid a year](https://www.qld.gov.au/environment/land/management/soil/acid-sulfate/east-trinity) [S]. Stopping it keeps 2,300 t CO₂/y dissolved. That is an avoided emission, not removal. Queensland gas wells will leave [about 5 Mt of salt](https://gisera.csiro.au/wp-content/uploads/2024/12/24-00478_GISERA_FACTSHEET_W37-QldBrineReuse_WEB_241218.pdf) [S]. With 40% soda [A], ocean disposal gains 19 kt/y over burial. At Mount Keith, doubling fresh-surface frequency would add about 16 kt/y [D]. One round-the-clock post costs seven times the whole $5 budget. Operations have been suspended since October 2024 [N]. The Baie Verte $16 assumes 10% brucite [A]. At the 8 kg/t useful capacity in the [sink note](../enrich/sink/README.md) it is $193.

**10-12.** Free water movement does not help when stone barely reacts. Lime softening exists because the water is hard, so nearby rivers are often close to calcite saturation [A]. Avoided sludge disposal ([$54 per dry ton](https://fwrj.com/techarticles/1112%20tech%203.pdf) in one case [S]) is a separate co-benefit.

## Seawater evidence cases (attempts 3 and 4)

Inputs from the checked [seawater note](../evidence/slag_seawater/README.md). Haul $1.31/t slag charged; yardstick 10.7 eq/kg; uptake 0.7 mol CO₂ per eq (favorable 0.8), applied once. Other inputs are each attempt's own, so cooling water favorable keeps the lean programme and the shore does not.

| $/net t, Puro / Isometric | Documented | Central | Favorable |
|---|---:|---:|---:|
| Shore, share reacting in ten years | 3.6% (land analog) | 15% [A] | 50% [A] |
| **Shore, undiscounted (in the tables; use across notes)** | **132 / 134** | **34 / 37** | **12 / 14** |
| Shore, tonnes discounted at 7.5% | 163 / 166 | 42 / 44 | 14 / 16 |
| Cooling water, share of fine slag | none exists for an outfall | 65% (bottle tests) | 100% (bottle tests) |
| **Cooling water, undiscounted (in the tables; use across notes)** | none | **86 / 88** | **32 / 34** |
| Cooling water, tonnes discounted at 7.5% | none | 97 / 100 | 36 / 38 |

**Time.** A steady programme places one cohort a year. Placement costs are paid at once; monitoring is paid each year and shared by the cohorts then reacting, so it follows the tonnes. Tonnes count when taken up, discounted at 7.5% over ten years. Dividing discounted cost by discounted tonnes is a valid levelized cost, but the study's conventions set 7.5% only as a charge on capital. The [in-place](../inplace/README.md) and [minerals](../minerals/README.md) notes, and rows 10 and 12 here, count multi-year uptake without discounting. The undiscounted figure is therefore in the tables; the discounted one shows what the delay costs. Within the ten years, a third of the share (40% favorable) is assumed to react in year one, then evenly in log time [A]. For the outfall, CO₂ uptake of the dissolved alkalinity is spread over years 1-3 [A]. Two harsher discounted readings for the shore, documented / central / favorable, Puro: a further three-year uptake lag gives $202 / 51 / 16; a single cohort carrying ten flat years of monitoring alone gives $179 / 58 / 29.

**Cooling water.** Grinding to about 40 µm costs 45 kWh/t plus $2/t mill [A], $5.6/t slag, now in both cases. The central case rises from $40 to $97 in these steps (undiscounted until the last): share 65%, $49; 45 kWh/t, $58; mill, $70; +250 cap, which cuts the tonnes per outfall by 38%, $86; discounting, $97 [D]. One central plant alone is $117. Grinding is charged once as cost and once as its own CO₂; share, uptake and dose cap are each applied once. At the dose caps a Dangjin-size outfall (157 m³/s) carries 39 kt CO₂/y at +250 and 89 kt/y at +500, needing 182 and 237 kt/y of slag, and 127,000 and 55,000 m³ of seawater per tonne of CO₂. One Mt/y at +250 needs 4,000 m³/s. All Korean cooling water (58.5 km³/y) would carry 0.46-1.06 Mt/y gross [D].

**Shore.** 1 Mt CO₂/y gross needs 84, 20 and 5 Mt of slag a year. One dozer pass would add $12, $3.0 and $0.8 (undiscounted). The checker's rough $109, $29 and $11 reproduce with its inputs (0.4 t/t, no delay); 0.7-0.8 uptake raises them to $132, $34 and $12.

**Test S1.** Its kill mark (1.75 eq/kg at 30 days, 16% of the yardstick) is no longer the right decision mark. With the haul charged, the shore cannot reach $5 even at full reaction, and $10 needs 64% (6.9 eq/kg) undiscounted or 79% (8.4) discounted within ten years, at favorable inputs. A 30-day result below 1.75 does not bound the ten-year share, and a result just above it changes nothing. For cooling water the gravel mark does not apply, and even 100% yield leaves $32, so no yield result brings it to $10. S1 remains useful science and matters if a haul is ever truly free; it no longer separates a pass from a fail here.

## Why no such route has been found

Outside biology, a route needs a base to hold the CO₂. The base is **regenerated**, **bought**, or **found as waste**. These seven limits describe today's costs. They are not proofs.

| Limit | Applies to | Number | Counterexample or weakness | Status |
|---|---|---|---|---|
| F1 Gas handling | Regenerated base with geologic storage | Best US storage site $6.3; lowest storage estimate plus a bare compressor $9.9 [N, D] | One country's estimates; cheaper storage is not excluded | Rule of thumb |
| F2 Surface | Purpose-built contactor | $5 allows $0.16/m² at tailings rates, $2.1/m² for a hydroxide film [D] | Film alone is $0.51/m² [N]; the assumed $0.25/m² pool (attempt 2) would beat it | Rule of thumb |
| F3 Handling | Hauled solids | $1.31/t load and haul [N], so 262 kg/t for that line, about 480 with monitoring and overhead [D] | Waste already being hauled has no extra haul; slurry pipes and conveyors differ; in-place treatment escapes | Arithmetic on one price |
| F4 Base | Bought or remade base | 26.7 keq/t [D]. Quicklime $196; 1 M acid-base splitting $17 at $30/MWh [N] | A smaller pH swing (0.3 V [A]) needs 215 kWh/t, $5 at $23/MWh with free equipment [D]. No such device shown | Stoichiometry firm; $8.6/MWh is not a floor |
| F5 Water | Dissolved base | 52,000 m³ per tonne at +500 [D]; $0.0001/m³ is the budget; 2 m of pumping costs $27 | A ship's wake or a tidal flow dilutes for free; the figure scales with the permitted dose | Holds for pumped water only |
| F6 Fixed cost | Everything | Programme staff $0.25-0.49M/y [N, assumed hours]; $4.9/t at 100 kt/y | Pooled programmes, metered streams ([verification note](../evidence/verification/README.md)) | Assumption |
| F7 Additionality | Waste base | Fine reactive waste already absorbs CO₂ or replaces limestone [S, D] | An accounting rule, not a cost; an unused, unreacting stock could exist | Depends on a limited search |

**Where an exception could still sit.** A very large, flat, alkaline deposit that is unused and demonstrably not carbonating; or a free alkaline discharge into enough existing water. Neither was found. Biological routes need no base, but the [bio note](../bio/README.md) finds no documented class A route at $5 or less.

## What would settle the gap

1. Measure inorganic carbon by depth in an old acetylene-lime pile. If most of the surface carbonate formed by itself, drop both lime attempts.
2. Map unused acetylene-lime and kiln-dust yards by area, depth, moisture and present use.
3. Till paired plots for 12 months and measure additional uptake against the untouched plot.

## Limits

- Most equipment, staffing and yard-area inputs are assumptions, and dollar years are mixed. Favorable totals are scenarios, not lower bounds.
- The uptake range for lime comes from two search excerpts (mortar and brick studies), not opened papers. Tilling gains follow an untested square-root law, capped at four passes a year.
- Not opened: the 2011 pool paper, the Chinese slag reviews, a 2026 study of natural slag uptake, Lake Van chemistry and water-budget pages and the Chinese liner rules.
- The first author read sibling notes at 01:38 on 31 December, some only in part.

Reproduce with `python3 -B challenge.py`, run in this folder; it rewrites all CSV files.

## Independent check (31 Dec 2026, second AI session)

Script rerun (it reproduced all CSVs as received), decisive numbers recomputed, then the changes above.

**Held.**
- No documented pass.
- 52,000 m³ per tonne and caps of 95 kt/y (Dangjin) and 158 kt/y (Hanul) at +500 µmol/kg; $7.1 as a stacked favorable case; 262 kg/t; Lake Van $3.9 and the pool film arithmetic (159 t/ha/y) as arithmetic.
- 40-97 t/ha/y (4-9.7 kg/m²) is below the 31 kg/m² of a hydroxide film, so not impossible. The favorable tilled rate (about 190 t/ha/y) exceeds the 159 computed for a clean liquid surface and is doubtful.

**Corrected** (old -> new).
- Cooling water central $21 -> $40: added grinding, realized uptake 0.70, pH-limited +400 dose.
- Yards: favorable $4.9 -> $5.7, central $41 -> $43: added stripping the spent layer. Three sub-$5 constructions -> two.
- Pools: $49 -> $58 and $2.3 -> $2.7: no natural-carbonation baseline had been subtracted.
- Lake Van: labeled as mining the lake; added the sustained-flow cases.
- "Floors" -> limits with counterexamples. "F3-F5 are the firmest" withdrawn except for the stoichiometry.
- Added missing-line statements, 5% and 12.5% cases, and the 69% natural-carbonation preprint.

**Not checked.** Morales-Flórez 2011, the mortar and plate uptake sources and the RSC paper (refused earlier; not retried or mirrored); Dangjin capacity; the ZKG page; the Lake Van water budget (login redirect); whether the Korean pH standard applies to cooling water; ladle-slag dissolution rate; sibling price inputs; attempts 6-12.

**Did a conclusion change?** The headline (no pass) did not. Tilled yards no longer fall below $5, the best water-flow route is twice as far from $5 in the central case, and the general argument is weaker than stated.

**Addendum, 31 December 2026 (seawater evidence).** The checked [seawater note](../evidence/slag_seawater/README.md) was applied to attempts 3 and 4. Central / favorable moved from $40 / $7.1 to $86 / $32 (cooling water) and from $16 / $7.5 to $34 / $12 (shore, documented $132), haul charged, Puro fee, undiscounted; $97 / $36 and $42 / $14 / $163 with tonnes discounted. The causes are lower reacting shares, the 250-500 µmol/kg dose caps, uptake 0.7-0.8 and grinding in both outfall cases. The older 30% and 100% figures, including the haul-free paper cases below, are assumed shares without published seawater support; they stay in [`ledger.csv`](ledger.csv) with that label. On law, the 2023 statement of the London Convention and Protocol parties defers activity other than research; it is not itself a permit rule, and shore or outfall placement would need national permits (not legal advice). This is AI calculation on AI-checked reading, not a new independent check of these cases.

**Second check, 31 December 2026 (independent AI session, slag-to-sea changes and haul audit).** The script reproduced all five CSVs before editing. AI check only.
- *Held.* The shore figures of my own earlier reruns ($3.71, $4.35, and $7.5 / 16 / 109 with haul). The levelized arithmetic. Grinding and dilution are counted once. The haul ruling, as a rule.
- *Lead figure changed, discounted -> undiscounted* (Puro, documented / central / favorable): shore $163 / 42 / 14 -> $132 / 34 / 12; cooling water none / $97 / 36 -> none / $86 / 32. The study has no stated rule for delayed tonnes. In-place, minerals and rows 10 and 12 here do not discount them; the [bio note](../bio/README.md) shows both for up-front planting costs and applies its $5 test at 7.5%, so compare its 7.5% figures with the discounted ones here. The discounted figures stay alongside. Ranks do not change.
- *Haul ruling, not applied uniformly.* Attempt 1's favorable case only loads the spent layer ($0.22/t). Hauling it at $1.31 gives $9.8 instead of $5.7, now in [`haul_audit.csv`](haul_audit.csv). Transport stays unpriced in attempts 2 and 11 and the mill haul in attempt 3; the $2.7 pool is therefore conditional.
- *Ledger.* The low ends of the pool ($2.7) and Lake Van ($3.9) were at or below $5 without a label; both now read "PAPER CASE at the low end", with fuller missing lines, as do the dozer-pass rows. Every row at or below $5 is now labeled.
- *Not checked.* The reaction shares and time profile, which are judgments, beyond their match to the seawater note.

### Haul credit audit (31 Dec 2026)

*Its 30% and 100% shore figures and its cooling-water figures use assumed shares that published seawater evidence does not support.*

A referee found the cooling-water favorable case took the slag haul as already paid while the shore case paid $1.31/t. All twelve attempts, with material cost and transport in each case, are in [`haul_audit.csv`](haul_audit.csv). The note has no documented-worst case, so the first column is the worst case built.

| Attempts | Material | Transport: worst built / central / favorable |
|---|---|---|
| 1 yards | free, in place (30% lost to cement use, central) | none; spent layer $1.31 / $1.31 / $0.22 per t (favorable $9.8, not $5.7, if hauled) |
| 2 pools | free waste | slurry delivery never priced |
| 3 cooling water | free, purchase unpriced | +$1.31 / +$1.31 / **0, "already paid"**; mill truck haul never priced |
| 4 shore | free, purchase unpriced | $1.31 / $1.31 / $1.31 |
| 5, 7 Van, gas brine | free natural or waste water | tunnel or pipe charged in every case |
| 6 East Trinity | tide | works not priced |
| 8 Mount Keith | already placed by the mine | none |
| 9, 12 Baie Verte, canal | free | $1.31 charged |
| 10 silt | free | flushing water charged |
| 11 sludge | free | river transport never priced |

**Cases added** ($/net t, 1 Mt/y at four shore sites; cooling water is ten outfalls pooled) [D]. The referee's $3.7 and $4.4 reproduce (3.71, 4.35).

| Case | note's $0.05 | Puro | Isometric |
|---|---:|---:|---:|
| Shore, haul paid, no loading (any extent) | n/a | 3.7 | 6.0 |
| Shore, haul paid, loading charged, 100 / 30% | n/a | 4.4 / 5.8 | 6.6 / 8.1 |
| Shore, haul charged, 100 / 30 / 3.6% | n/a | 7.5 / 16 / 109 | 9.8 / 19 / 111 |
| Cooling water, haul paid, no loading | 7.1 | 8.2 | 10.5 |
| Cooling water, haul paid, loading charged | 7.7 | 8.9 | 11.1 |
| Cooling water, haul charged | 10.9 | 12.0 | 14.3 |

The two favorable cases also differ in monitoring: cooling water uses a lean programme no registry offers. The shore with that lean programme would be $1.7 haul paid and $5.5 charged. The $1.31 is a large mine's cost; its $1.09 hauling part buys only about 3 km by truck. With 10 km by truck the shore is $14 at 100%.

**When is "already paid" admissible?** Only as a difference between two placements: cost and uptake with the activity, minus cost and uptake without it. A free haul therefore needs a named trip, at least as long, that is cancelled rather than repeated, and a new place where the slag takes up more. Then the removal is that difference. If the slag would go to the same water or air anyway, the added removal is zero. The two are not strictly exclusive: redirecting a disposal trip from a place with little uptake (deep landfill) to a shore of equal distance keeps both. But slag now sold as fill or aggregate fails the test, because its old use must be supplied by another haul. Korea landfilled 0.11 Mt of all slags in 2024 and recycled 98.7% [N, [korea](../korea/README.md)]. Redirecting all of it gives about 42 kt CO₂/y, where monitoring puts the free-haul shore near $37 [D]. So the honest favorable cases **charge the haul and set baseline uptake to zero**: at the assumed 100% share, shore $7.5 (Puro; $9.8 Isometric) and cooling water without grinding $12.0 (Puro; $10.9 lean, $14.3 Isometric); on the seawater evidence, shore **$12** and cooling water **$32**. All fail. The same rule leaves the $2.7 pool standing only if pools sit on the existing slurry disposal route.

**What a free haul could bear.** $3.7 stays at or below $5 only if baseline uptake is at most 26% of the activity's uptake (13% with loading). Slag left outdoors took up about 9-107 kg/t ([evidence](../evidence/slag/README.md); ages and sizes differ) [N]. Against 400 kg/t at full reaction that gives $3.8-5.1; at 30% reaction $4.0-34; at 3.6% from $9.9 to nothing additional [D on A].

**Unpriced lines of the shore case.**

| Line | Bound | Effect on $3.7 |
|---|---|---|
| Spreading and grading | one dozer pass, $185-230/ha [N, tailings], 0.1 m layer [A]; no tidal-flat rate found | +0.3-0.4 at 100% (4.1); 5.0 at 30%; 4.7 with loading |
| Same, if it needs a farm spreader | $7/t [N, minerals; lime on fields] | to $24; not a shore rate |
| Slag's present sale or use | US slags average $38/t, mostly cement-grade; the rest at most about $7.7 ([USGS 2025](https://pubs.usgs.gov/periodicals/mcs2025/mcs2025-iron-steel-slag.pdf)) [S, D] | above $0.44/t of slag breaks $5 ($0.22 with loading); at $7.7, $26 |
| V and Cr control and monitoring | unpriced | raises |
| Permit and marine-dumping law | unpriced, law unresolved | raises or forbids |
| Land or seabed | unpriced; 2.5 Mt at 0.1 m covers about 14 km² of new flat a year [D on A] | raises |
| Settling, armoring, burial | not measured | lowers extent; raises |

Also unmeasured: 100% reaction of unground slag. The 0.4 t/t is a milled-slag laboratory yield. Every [`ledger.csv`](ledger.csv) row at or below $5 is labeled "PAPER CASE", in its name or its evidence class, and lists its missing lines.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged. Totals marked [D] come from a scratch copy of `challenge.py` with one input changed.

- **Lime pools, restated in 2025 dollars.** These replace the pool costs quoted in this note, whose pond prices mixed dollar years. Favorable unlined: $13-41 humid, $22-49 dry (was 13-35, 22-44). Favorable lined, humid: $113-166 (was 77-138). Central, unlined to lined: $124-398 humid, $268-542 dry (was 124-295, 268-439). The uptake needed for $10 and $5 stays at 163 and 511 t CO2/ha/y ([pools, later finding](../pools/README.md#later-finding-dollar-basis-31-dec-2026)).
- **Tilled lime yards (attempt 1).** Rebuilt and checked: about $236 central per net tonne, $21.5 humid and $25.6 dry at best, $5,610 worst ([lime-yard rebuild](../replication/limeyards/README.md)). This withdraws the $43, the $5.7 and the $9.8 with the spent layer hauled. $5 would need about 620 t CO2 per hectare a year gross and $10 about 227; the best case models 92. At the 0.01-0.1 Mt a year within reach, the registry fee alone is about $8.
- **Lime slurry pools (attempt 2; checked).** The $2.7, the $3.8-6.0 with a published fee and the $58 central are replaced. Favorable is $13-35 humid and $22-44 dry with no liner, and $77-86 with the cheapest one. Central is $124 humid and $268 dry unlined, $295 and $439 lined ([pools note](../pools/README.md)). The earlier figures left out most of the earthworks, pipes, upkeep, land, cover and staff. Free pumping is worth only cents. This also replaces the $7.2 pool case below.
- **Shore slag is settled at much higher figures.** Two models were reconciled ([slag reconciliation](../replication/reconcile_slag/README.md)): documented, no net removal shown; central about $130 per net tonne ($165 with the time charge), from 85 to no removal; favorable about $33 ($41), range 18-126. That replaces $132 / 34 / 12 and $163 / 42 / 14 (attempt 4). Placing, a long haul and crushing had been left out: 1 Mt a year needs hundreds of kilometers of new shore. Two paper cases remain: $15 at a small site with a 2 km haul, and $4.2 if others pay all handling, which replaces "$3.7 if hauling is free and all of it reacts".
- **Cooling water (attempt 3).** Ground slag in a power-station or steelworks outfall is now rebuilt at about $168 central (range 122-332; $191 with the time charge) and $39 favorable (33-83; $44), not $86 and $32 ([cooling-water variant](../replication/reconcile_slag/README.md#the-cooling-water-variant)). The $97 and $36 with the time charge are replaced too. The old figures left out baseline uptake, a real haul in the central case, carbonate loss and permit sampling, and pooled ten outfalls for monitoring. One outfall removes 0.03-0.08 Mt a year.
- **Waste lime.** The same lime spread in thin layers was reconciled between two models at $79-82 central and $12.7-14.5 favorable in a humid climate, $116-117 and $17.5-19.9 in an arid one ([thin-lime reconciliation](../replication/reconcile_lime/README.md)), once moving the cake is charged and less of the mixing gain is kept. It is no longer the closest case. The yards and pools here (attempts 1 and 2) have since been rebuilt too; see their own bullets.
- **Natural carbonation.** Attempt 1 says that if the preprint is right, "little is additional". The preprint does not establish that for deep piles. Its 68.7 % a year is a model parameter with no stated pile height, and air can supply at most about 0.3-0.7 m of slag a year ([wastelime](../evidence/wastelime/README.md)). Thin or exposed slag does carbonate by itself. The baseline for a deep pile is unmeasured, so neither 15 % nor 69 % is supported. At 68.7 %, the favorable yard goes from $5.7 to $7.6 and the favorable pool from $2.7 to $7.2 [D].
- **Field pass.** The $47 per hectare is a farm rate. A low-ground-pressure dozer costs about $185-230, with width and speed assumed ([tailings](../evidence/tailings/README.md)). If yards need that machine, favorable tilling goes from $5.7 to $9.2-10.2 and central from $43 to $52-56, with no extra site multiplier [D].
- **Tilled yards recomputed.** The checked [in-place note](../inplace/README.md) gives $15 favorable and $77 central for attempt 1, against $43 central and $5.7 here, or $9.8 favorable with the spent layer hauled. These are two models of one route. Setting full mixing on a fresh surface there gives $43, so mixing explains nearly the whole central gap. It assumes half the ideal mixing gain, an aged surface, paid access and a published registry fee. It credits no cement diversion, which would raise its costs. Both notes' figures are now replaced by the lime-yard bullet above.
- **Site.** A search of named deposits found none that is large, unused, open to tilling and unwanted for cement ([carbide_sites](../evidence/carbide_sites/README.md)). The share of this lime that is unused is unsettled. This strengthens "no site found" for attempts 1 and 2.
- **Lake Van.** Water entering the lake is not a sustainable draw, because evaporation already balances it. The [soda-lake screen](../evidence/soda_lakes/README.md) puts the sustainable flow at 2-6 m³/s, or 0.05-0.19 Mt CO2/y. Both the $3.9 and the $6.7 case therefore mine the lake.
