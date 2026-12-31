# Catalytic, near-zero-mass removal: can any of it reach $5 per net tonne?

31 December 2026. AI desk study with AI arithmetic. No measurement, no expert review; a second AI session checked it (last section). `python3 catalytic.py` writes [candidates.csv](candidates.csv), [ledger.csv](ledger.csv) and [sources.csv](sources.csv). Tags: [S] read in an opened source (abstract or tool-rendered page counts, and is named), [D] derived, [A] assumed, [U] search excerpt or unopened, [N] from a sibling note. Microbial seed coatings are priced in their own note, [microbial](../microbial/README.md).

## Findings

1. **No catalytic route has a validated removal at or below $5 per net tonne.** Two field tests do report more carbonate after a small biological input. Neither shows durable net removal at that cost:
   - *Seed-applied bacteria on North Dakota soybean:* +7.5 t CO2/ha in one season ([Timmermann 2025](https://doi.org/10.1111/gcb.70216), found through PubMed) [S, D]. The seller funded it and employs most of its authors. They call the rate an "upper limit", and do not show that the calcium came from silicates. The [microbial note](../microbial/README.md) puts supported cases at $8.3-197 and only the disputed rate at $3.7 [N].
   - *Biofilm mixed into kimberlite residue, open to air, 15 months:* carbonate +1.17 against +0.57 wt% in the control ([Jones 2024](https://www.frontiersin.org/articles/10.3389/fclim.2024.1345085/pdf)) [S]. There was one container each. The biofilm needed 3,000 L of culture medium for about 1.8 kg of extra CO2 [D], so the input is not near zero.

   Ocean iron is covered in [iron](../iron/README.md), at about $310 central [N].
2. **A catalyst changes a rate and does not supply what holds the carbon. That limits scale and speed, but it is not a proof of impossibility.** Durable storage needs one of three things:
   - *Cations from non-carbonate minerals.* These are often plentiful: one trial-county soil holds about 67 t CO2/ha of silicate calcium and magnesium [N], a century's supply at 0.63 t/ha/y [D]. The obstacle is showing a large enough gain, not stock.
   - *CO2 reaching an already exposed base* (alkaline wastes). The slow step can be truly kinetic here. The base is finite, partly carbonates by itself, and is already counted as a waste route.
   - *Organic carbon sent somewhere it cannot return from* (deep ocean). Export fraction, air-sea uptake and monitoring are poor.

   Crop, grazing, fire and wetland practices mostly end in soil carbon or biomass, which is class C.
3. **On average land the signal is too small to pay for monitoring.** Silicate weathering consumes about 11.7×10¹² mol of atmospheric CO2 a year ([model value, Fig. 2](https://comptes-rendus.academie-sciences.fr/geoscience/articles/en/10.1016/j.crte.2003.09.015/) [S]), or 0.040 t/ha/y over 1.3×10¹⁰ ha [D, land area A]. Monitoring at $3/ha/y plus a $0.23 fee needs 0.63 t/ha/y of added uptake, **16 times the natural rate** [D]. Doubling native weathering would still cost $76/t in monitoring alone. These are favorable inputs: $3 is a soil-carbon optimum, and the [mrv](../mrv/README.md) cropland model implies about $5 [N, D].

   | Uptake needed for $5, t/ha/y (times natural) | Levy $0.23 | Puro $1.02 | Isometric $3 |
   |---|---:|---:|---:|
   | Monitoring $3/ha | 0.63 (16) | 0.75 (19) | 1.50 (38) |
   | Monitoring $5/ha | 1.05 (26) | 1.26 (32) | 2.50 (63) |

4. **Hot spots pass on paper only.** Réunion rivers consume 1-4×10⁶ mol CO2/km²/y, 0.44-1.76 t/ha/y ([1996 abstract](https://goldschmidt.info/1996/372.html), [S]). A free catalyst adding 50% to the top value, with $3 monitoring, would be $3.6/t. On Java's mean (2.82 t/ha/y) it would be $2.4, but on Réunion's own mean (0.99) $6.3 ([Dessert 2003, Table 1](https://home.uevora.pt/~cribeiro/CO2Seq/Dessert%20et%20al%202003%20Basalt%20weathering%20and%20C%20Sequestration.pdf) [S, D]). The $3.6 becomes $4.4 with Puro's fee and $6.4 with Isometric's. No catalyst effect has been measured on such land.
5. **The scale is capped.** All basalt weathering on Earth consumes about 180 Mt/y [D on S], so +50% on every basalt surface would add 90 Mt/y.
6. **The saline-desert case is a baseline, and a disputed one.** An unirrigated saline desert took up 25 ± 12.7 g C/m²/y, 0.92 t CO2/ha/y ([10-year eddy covariance](https://bg.copernicus.org/articles/11/6251/2014/) [S]). With $3 monitoring that would be $3.5/t. It happens with no intervention, and export of dissolved carbon was not measured. [Schlesinger 2017](https://doi.org/10.1111/gcb.13336) finds no adequate mechanism and says such readings "must now be questioned" [S, PubMed abstract].

**Confidence (judgment, not calculation).** Author: about 90% that no catalytic route is *documented* at $5 today, and about 75% that none would get there above about 100 Mt/y after field work. Checker: about 95% and 85%. The first is higher because the two field tests above were read and neither qualifies; the second because of the scale cap and because the seed-coating case needs about 4.8 t/ha/y [N]. The search was partial; it is not a proof.

## Screen

$2.5 of input cost per tonne needs uptake of (input $/ha)/2.5: a $10/ha inoculant needs 4 t/ha/y, 100 times the average native weathering. Input prices are [A]. All 25 rows are in [candidates.csv](candidates.csv).

| Candidate | Published rate, t CO2/ha/y | Pool, class | What breaks it |
|---|---|---|---|
| Bacterial seed coating | 7.5, "upper limit" [S, D] | soil carbonate, A only if silicate-sourced | cation source, sampling depth, no replication |
| Enzyme, mycorrhiza, nitrogen-fixing trees | no removal rate found | bicarbonate, A | native flux; monitoring |
| Carbonic anhydrase or microbes on alkaline tailings | passive 2.3-8.6 [N]; enzyme in lab only; one air-exposed microbe plot, inconclusive [S] | carbonate, A | no field increment |
| Oxalate-carbonate trees (iroko) | 0.021 per tree [U] | soil CaCO3, B | calcium supply |
| Drainage change, irrigated saline land | 0.92 natural, unirrigated, disputed [S] | groundwater DIC, B | not an intervention result |
| Liming practice | 0.035 [U] | bicarbonate, A | tiny; lime emissions |
| Cyanobacterial crusts, microbial carbonate | no field inorganic rate found | unclear | CaCO3 made from existing bicarbonate releases CO2 |
| Deep roots, suberin, phytoliths, grazing, peat, fire | about 0.1-1 [A/U] | mostly C | class C; conversion priced in [bio](../bio/README.md) |
| Iron, silicon, phosphorus, molybdenum at sea | see [iron](../iron/README.md) | deep ocean, B | export, air-sea uptake, monitoring |
| Whales and fish | about 0.6 Mt/y total [U] | deep ocean, B/C | scale; unmeasurable |
| Cable bacteria, bioturbators in sediments | none without added rock | bicarbonate, A | [lugworm test](https://egusphere.copernicus.org/preprints/2026/egusphere-2026-5968/) used pure olivine sand [S] |
| Iron added to fish-farm sediment | 2-10, model only [S, trade article] | bicarbonate, A/B | about 0.4 t iron per t CO2 [D on A]; $110-300 claimed |
| Alkaline lakes; calcifying to silicifying plankton | no treatment rate found | - | cation inflow; bulk silicate |

## The closest candidates

$/net t; capital recovery, land, life-cycle emissions, liability and audit staff are **not** priced, so these are too low. "Documented-worst" is blank where no removal has been shown: cost is then undefined, not high.

| Candidate | Documented-worst | Central | Best-defensible | Mt/y, central | Deciding measurement |
|---|---|---:|---:|---|---|
| Enzyme or microbes on tailings (A) | none shown | 288 | 8.8 | 0.003 at one site; few worldwide | Paired dosed and undosed plots, 12 months: carbon by depth, ¹⁴C |
| Catalyst on fast-weathering volcanic soil (A) | none shown | 103 | 12 | 2 | Alkalinity export, paired catchments, 2+ years |
| Drainage change, saline land (B) | none shown | 203 | 18 | 2-20 | Alkalinity flux, cation source and ¹⁴C in drainage |
| Oxalogenic tree choice (B), extra row | 1,424 | 153 | 15 | about 0.2 | Calcium budget and dated carbonate under planted stands |

All inputs other than the cited rates are [A]; see `cases` in [catalytic.py](catalytic.py). "Best-defensible" still assumes an effect nobody has measured, so read it as a best stack, not a supported estimate. Scale figures are guesses. The tailings $8.8 also needs about 35 sites like Mount Keith to reach the $3 fee tier, and holds a ten-day reworked-tailings rate all year.

**Tailings.** [Power, Harrison and Dipple 2016](https://doi.org/10.1021/acs.est.5b04779) (PubMed abstract [S]): bovine carbonic anhydrase sped brucite carbonation by up to 240% in slurries fed **10% CO2**, for hours to days, still limited by CO2 supply. It does not show the gain in air on a tailings surface, and I found no such test of the enzyme.

The one air-exposed microbial plot found is at [Woodsreef](https://eprints.whiterose.ac.uk/137279/1/minerals-07-00191-v2.pdf) [S]. Tailings were first leached with sulfuric acid, then one plot received cyanobacteria in growth medium. After 11 weeks hydromagnesite was 1.9 against 1.1 wt% at 2-4 cm, but slightly lower at 4-17 cm (1.2 against 1.4). The authors say such low abundances are hard to compare, and that water and carbon supply were limiting.

A microbial bioreactor extrapolates to [238 t CO2/ha/y](https://eprints.whiterose.ac.uk/145175/1/McCutcheon_2018_ES%26T_Biogenic_Magnesite_Just_Accepted.pdf) [S]. It drew CO2 from the air, but it is fed a nutrient and magnesium solution: that is bought base and a built reactor, not a catalyst; the same text notes water limitation in the field. Central takes +2 t/ha, $500/ha/y for dosing and spraying, $25,000 site monitoring over 1,661 ha [U area] and a $30/t small-project fee. Best takes a doubling to 17 t/ha total and $50/ha.

**Volcanic soil.** Central: 20% on 1 t/ha, $10 inoculant and $10 monitoring. Best: 50% on the top Réunion value, $5 input. Half of exported bicarbonate alkalinity can return as CO2 on very long timescales if it precipitates as marine carbonate, which is not deducted.

**Drainage.** Dissolved CO2 alone degasses when water resurfaces; only alkalinity, balanced by cations, stays. A [press release on Tarim Basin work](https://news.agu.org/press-release/carbon-sink-detected-underneath-worlds-deserts) [S, release only] reports irrigation multiplying carbon entry into saline aquifers, with no per-hectare flux and no statement that pumped-out water keeps it. Best assumes 1,000 m³/ha of extra spare water carrying 10 mmol/L, all additional [A].

**Iroko.** The per-tree figure comes from a 2005 thesis seen only in a search excerpt [U]. Soil carbonate counts only where the calcium is not already carbonate ([Cailleau et al. 2011](https://bg.copernicus.org/articles/8/1755/2011/bg-8-1755-2011.pdf) [S, searched text]). At 100 trees/ha the per-tree figure would need about 1.9 t Ca/ha/y [D on U], far beyond ordinary weathering supply, so central and best cap the rate at 0.2 t/ha [A]. Living wood is class C and excluded.

## Limits and what would change the answer

- Built quickly, mostly from abstracts, rendered pages and search excerpts. Not opened: the carbonic anhydrase full paper, the Tarim paper, liming papers (403, not retried), a 2015 enzyme abstract, the whale, phytolith, nitrogen-fixer and nutrient sources.
- The weathering flux is a model value; only its order of magnitude matters.
- Not searched in depth: lake burial (Azolla), rhizosphere breeding for weathering, wetland alkalinity export.
- **Worth doing:** (1) an independent, blinded, closed-column test of the seed bacteria, as the microbial note proposes; (2) an air-exposed enzyme test on brucite tailings with undosed plots; (3) paired alkalinity export on a tropical volcanic soil.

## Independent check (31 Dec 2026, second AI session)

An AI check, not expert review. **The main conclusion is unchanged: no catalytic route is shown at or below $5. The claim that no field increment existed, and the "cannot help" reasoning, were too strong and are corrected.**

**Held**
- The script reproduced all three CSVs byte for byte. 0.040 t/ha/y, 0.63 t/ha/y, 16 times and $76/t recompute. The source gives 11.7×10¹² mol as CO2 consumed, not cations released.
- The volcanic and saline paper cases are rightly labeled as not passing. The closest-candidate costs ($288/8.8, $103/12, $203/18, $153/15) recompute from their inputs, which are mostly assumed.
- Durability classes: no soil organic carbon or biomass is counted as durable.
- The verdict on inoculants agrees with the microbial note: unproven, no supported case at $5. That note reports rates and costs where this one had said none existed.

**Corrected**
- "No field measurement of additional removal" -> two field tests reported and discounted, because both exist and the note had missed them.
- "A catalyst cannot supply cations" as the reason -> a limit on speed and scale, because silicate stock in one soil would last about a century at the needed rate.
- Réunion rate [U] -> [S]; Réunion mean, Java and the basalt scale cap added.
- $0.23 fee only -> Puro and Isometric fees and $5/ha monitoring added. No verdict changes, but with Isometric's fee both paper cases also exceed $5.
- Saline desert -> marked as disputed and unirrigated.
- Sediments "not screened" -> screened; iron addition is a bulk input, not a catalyst. Screen grows from 19 to 25 rows.
- Drainage scale 1-10 -> 2-20 Mt/y, to match its own 10-100 Mha at 0.2 t/ha.
- Tailings best case: scale 0.003 -> 0.5 Mt/y in the ledger, because the $3 fee applies only at that size.

**Could not check**
- Any alkalinity-export measurement with an inoculant or enzyme on volcanic or ultramafic soil: a few searches found none.
- The iron-addition cost: the trade article gives $110-300 without a unit, and I read it as per tonne of CO2. The paper itself was not opened, only its abstract.
- The iroko thesis, the Tarim paper, liming, whale and phytolith sources, and the supplements of the two field tests.
- Unpriced lines for the closest candidates (land, capital recovery, life-cycle emissions, liability, audit staff) stay unpriced; all would raise the costs.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Enzyme or microbes on tailings.** The $8.8 is withdrawn: $33 at best, on paper only, and no central figure, because no gain has been shown ($290-990 if the assumed gain is real) ([tailings rebuild](../replication/tailings/README.md)). The $288 central has no measured support either.
- **Seed bacteria.** The microbial note this screen agrees with now carries different costs ([microbe rebuild](../replication/microbial/README.md)): no central figure ($224 only if a gain of 0.5 t CO2/ha/y is real) and about $17 at best (13.8-30), not $62 and $8.3. Storage class is unproven. The verdict here, unproven and no supported case at $5, stands.
- (1 Jan 2027 session) **Test M1 has been run, with no registered verdict.** The script stopped on its own design check because one field, QT-PV, holds both treatments ([re-analysis](../microbial/reanalysis/README.md)).
- (1 Jan 2027 session) **The data do not decide.** Exploratory field-level analyses of the same file give a gain of 1.46 t CO2/ha (95% -12.4 to 15.3), against the article's point-level 7.4, and the route does not pass the $20 expected test ([field check](../microbial/fieldcheck/README.md): about $1,030 per net tonne, a paper case resting on priors).
- (1 Jan 2027 session) The "+7.5 t CO2/ha in one season" for seed bacteria is the article's point-level figure; weighting fields equally gives 1.46 with an interval that includes zero. The verdict here, unproven, stands.
