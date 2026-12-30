# Phosphorus, nitrogen and artificial upwelling against the $5 test

31 Dec 2026. Desk study by an AI with AI checks only: no measurement, no expert review.
`python3 macro.py` reproduces every calculated number and writes the CSVs. Links: `sources.csv` (keys in brackets).
Tags: [S] read in an opened source, [D] derived in the script, [A] assumed, [U] unverified.

## Findings

1. **No documented, central or best-defensible case reaches $5 per net tonne.** One stacked parameter set dips just below ($4.71, finding 6). The best variant is phosphate where nitrogen-fixing plankton supply the nitrogen: about **$100 central, $25 best defensible, $8.42 stacked best case** [D].
2. **The documented worst is no removal shown at all.** In the two short open-ocean phosphate trials found, chlorophyll fell or photosynthesis barely changed; neither source opened reports export or air uptake [S].
3. **The phosphate bill alone breaks the test.** Soluble phosphate cost $2,877 per tonne of phosphorus in 2025 [D from S]. In the stacked best case, at the cheapest price since 2014, phosphate alone is $7.47 per net tonne [D].
4. **Nitrogen fails on the price of urea:** $25-44 per tonne of CO2 even if every atom works [D].
5. **Artificial upwelling fails on yield.** A published model caps it at 0.66 t CO2/km2 a year with one pipe per km2 [S]. $5 per tonne then allows $23 of capital per pipe [D].
6. **One assumption changes finding 1:** an exported carbon-to-phosphorus ratio (C:P) above 333, with every other factor at its best [D]. One model puts the North Atlantic subtropical gyre at 355 [U, search excerpts of Teng 2014]. If added phosphate left that ratio unchanged, the stacked case would be $4.71. It is $5.92 with cumulative rather than peak uptake, $8.13 at the 2025 price, and $8-12 if particle C:P falls with added phosphate as observed at one Pacific station [D].

| Phosphate with nitrogen fixers | $/net t [D] | Net factor |
|---|---:|---:|
| Documented worst (field trials) | no net removal shown | |
| Calculated worst | 541 | 0.67 |
| **Central** | **100** | 0.81 |
| **Best defensible**, if nitrogen fixers respond fully | **25** | 0.93 |
| Stacked best case, not a result | 8.42 | 0.97 |
| Stacked best at the 2025 phosphate price | 14.7 | 0.97 |
| Stacked best with C:P 355 [U] held unchanged, not a result | 4.71 | 0.97 |

## Phosphate: the price

Phosphate rock is cheap, but minerals of this type are reported as poorly soluble in seawater [U, search excerpts]. I use triple superphosphate, a soluble fertilizer.

| Form | $/t P [D from S; grades A] | $/t CO2 at C:P 106, no losses | at C:P 300 |
|---|---:|---:|---:|
| Triple superphosphate, 2025 | 2,877 | 19.1 | 6.75 |
| Same, mean 2014-2025, 2025 dollars | 2,254 | 15.0 | 5.29 |
| Same, cheapest year (2020), 2025 dollars | 1,566 | 10.4 | 3.67 |
| Diammonium phosphate, less nitrogen value | 2,589 | 17.2 | 6.07 |
| Phosphoric acid, India, first quarter 2025 [argus2025] | 2,417 | 16.0 | 5.67 |
| Phosphate rock (hardly dissolves) | 1,165 | 7.73 | 2.73 |

The coverage note's $4-11 assumed $700 per tonne of P2O5 and no losses. Using phosphoric acid would lower the central case to $88.

At central yields, 1 Gt CO2 a year would need 25 Mt of phosphorus [D], against 28.8 Mt mined a year [S, harrison2017]. No price response is included.

## Phosphate: the carbon

**Carbon per phosphorus.** Each tonne of phosphorus fixes 151 t CO2 at C:P 106, 251 at 177 and 469 at 330 [D]. Published values differ by method:

- Particles average 195 in nutrient-poor gyres and 137 in warm upwelling zones [S, martiny2013].
- A Pacific budget gives exported maxima of 177 in the gyres [S, quay2021, abstract]; its text gives a range up to about 220.
- A trait-based inverse model has subtropical production ratios up to about 175 (zonal mean), and lower exported ratios below the gyres [S, sullivan2024].
- Teng et al. (2014) infer higher ratios in the gyres [S, abstract]; search excerpts give 63 to 355, the maximum in the North Atlantic gyre, about twice the North Pacific gyre [U]. The full text returned 403.
- Degradable dissolved organic matter averages about 317 [S, letscher2015], but it is only part of export and is mostly broken down shallow.

**Adding phosphate should lower the ratio.** Particle P:C rises with ambient phosphate [S, galbraith2015]. At Station ALOHA, sinking particles fit P:C (per mil) = 17.2 x PO4 (umol/kg) + 3.9 [S, kwon2022]: C:P 256 at zero phosphate, 210 at 0.05, 136 at 0.2 and 80 at 0.5 [D]. These are natural variations in particles, not an addition experiment or total export, and the errors are large. The stacked case doses up to 0.8 umol/L, which works against a high ratio. So 355 after fertilization has no support; a gentle dose might keep the ratio high, which nobody has shown.

I use 137 as central. With 600 (a phosphorus-starved *Trichodesmium* culture [S, nuester2012]) and all else at its best the cost would be $2.87 [D].

**Are nitrogen fixers limited by phosphorus?** In places, but iron matters more. In a model supplement (unreviewed preprint), iron limits them over 92% of the ocean and phosphorus over 8% [S, nutgenie]. Raising phosphorus input by 125% lifts total production 8%; raising phosphorus and iron together lifts it 41% [D from S]. That is a 200,000-year whole-ocean result, not a targeted patch.

**Field and tank results:**

| Test | Result [S] |
|---|---|
| CYCLOPS, eastern Mediterranean, 2002 | Chlorophyll declined; bacteria and copepod eggs increased; nitrogen also limited growth |
| FeeP, subtropical Atlantic, 2004: 20 t phosphate salt on 25 km2, without and with iron | Nitrogen fixation up to 4.5 times higher; primary production "only small deviations" |
| VAHINE, enclosed lagoon water, New Caledonia | Against the pre-addition period: nitrogen fixation +124%, production +141%, carbon export +261%; 5-10 days to respond; nitrogen fixation supplied only 9-13% of production [berthelot2015] |

None measured net CO2 taken from the air.

**Uptake from the air.** Matear and Elliott (2004) simulated phosphate addition directly. Uptake peaked at 48-78% of the carbon the phosphate could fix once at C:P 106 [S]. The 78% is the highest annual ratio in one run, so using it in the best case is generous. Cumulative values are 51%, or 61% if carbonate shells do not increase [D]. The run behind 78% also held shells fixed. The model fertilized 18-50 S, not the North Atlantic. The model assumes phosphorus is the only limiting nutrient, so I multiply by a separate nitrogen-fixer share: 1.0 best, 0.5 central [A], 0.33 worst [D].

## Which iron factors carry over

| Iron-note factor | Here |
|---|---|
| Export and share passing 1,000 m | Not used directly. Added phosphate stays in the ocean and is reused; modeled export is five times uptake [D]. Counting only one pass below 1,000 m gives $592 [D] |
| Replacement from the air | Included in the Matear model |
| Nutrient robbing | Zero for phosphorus, which is new. Applied to nitrogen fertilization, which uses up existing phosphorus |
| N2O | 2% and 5% reused; 14% central [D] and 20% worst from Matear [S] |
| Ship and MRV per km2 | Reused; ship 55-203, MRV 2-113 |
| Fertilizer emissions | Added: 2.45 t CO2e per t P [D from S] |
| Iron | Added at the iron note's C:Fe ratio. Nitrogen fixers likely need more [A]; ten times as much raises central to $107. The North Atlantic gyre may need none [U] |

The central $100 is phosphate $72, ship $16, freight $6, registry $3, MRV $2.5 and iron $1 [D]. Overhead is not charged on the phosphate, which favors the route. The dose is FeeP's, 207 kg P/km2 [D]. The best-case dose is six times larger, from a tank experiment.

## Nitrogen

- **Claim:** about $20 per tonne where only nitrogen is needed (Jones 2014, quoted in harrison2017) [S, second-hand; paper not opened]. Harrison consulted for the Ocean Nourishment Foundation [S].
- **Test:** at the 75% efficiency from the same literature, $20 allows urea at $144 per tonne with nothing spent on ships or MRV. The cheapest year since 2014 was $240 in 2025 dollars [D]. An ammonia plant with very cheap gas was not costed.
- **All-in:** $37 best, $226 central, about $2,200 worst [D].
- **Fertilizer emissions:** making the nitrogen loses 10-23% [S, harrison2017].
- **Phosphorus:** the growth uses 6.6 kg P per tonne of CO2, worth $19 if it had to be bought [D]. Relying on excess phosphate caps the method near 0.7 ± 0.4 Gt carbon a year [S].

## Artificial upwelling and downwelling

- Deep water brings up dissolved CO2 as well as nutrients. Removal needs organic matter richer in carbon per nutrient than that water [S, koweek2022].
- Koweek's maximum is 0.66 t CO2/km2 a year for microalgae (0.85 for seaweed) and under 50 Mt a year worldwide. One stoichiometry gave negative removal in 34% of cells even with unlimited pipe depth. Export losses and air-sea delay are left out [S].
- Oschlies et al. (2010) found about 3 Gt CO2 a year under very optimistic assumptions, but mostly on land, through cooling. When pumping stops, CO2 rises above the no-pump case [S, press release].
- **Cost:** no published cost per tonne found. A $1,000 pipe lasting ten years costs $221 per tonne, and a $100,000 pipe about $22,000 [D on A]. One developer quotes $100,000-1,000,000 per pipe [U]. A trial pump off Hawaii was destroyed within a day [S, white2008].
- **Downwelling:** an excerpt of Zhou and Flynn (2005) says it is unlikely to compete for carbon storage [U]. No cost opened.

## Durability, monitoring and law

- **Class B in a model, not demonstrated.** In Matear's run, cumulative uptake was higher 120 years after an 80-year programme ended than at its end [S]. Oxygen-free water expanded by 17.5% [S]. No case is class A.
- **MRV:** the added phosphorus mixes into a natural cycle and acts for decades, so most of the credit would be modeled. The $16.5/km2 in the central case is one ship survey, not proof of a tonne. Isometric's $3 registry fee alone is 60% of the budget.
- **Law:** Annex 4 of the 2013 London Protocol amendment covers any activity mainly intended to stimulate ocean productivity, so it includes phosphate and nitrogen, and allows only legitimate research [S, lp4_2013]. It is not in force. What applies now are the non-binding 2008 and 2010 resolutions with the same research-only rule; see the [iron note](../README.md). The October 2026 frameworks cover research [S, imo_2026]. Whether pipes count as fertilization was not checked.

## The deciding measurement

**Net carbon removed from the air per atom of phosphorus added**, in an iron-rich, phosphorus-poor patch against a control, followed for months. For phosphate alone to cost $5, net removal in mol C per mol P must reach about 405 at 2025 prices, or 220 at the cheapest price since 2014. The cases here deliver 147 (stacked best), 101 (best defensible) and 28 (central) [D]. A first test is cheaper: measure export C:P in a phosphorus-starved, iron-rich gyre before and after a gentle phosphate addition. If it stays below about 333 afterwards, $5 is ruled out even with the best modeled uptake and the cheapest price since 2014.

No single factor moved to its best brings the central case below about $50 (`sensitivity.csv`).

## Gaps

- Not opened: Jones 2014, Lawrence 2014, the National Academies 2022 report, the full text of Teng 2014, its 2022 successor (Kwon, Global Biogeochemical Cycles, 403), the CYCLOPS overview, Zhou and Flynn 2005.
- The nitrogen-fixer share of 0.5, freight, fertilizer grades and overhead are assumptions.
- No model opened tests phosphate with nitrogen fixers, flexible C:P and air-sea exchange together.
- Permits, liability, fisheries and oxygen loss are not costed, so these figures are more likely too low than too high.

## Independent check (31 Dec 2026, second AI session)

**Held.** `macro.py` regenerated all five CSVs byte for byte. World Bank annual prices (TSP $577.6 in 2025, urea, DAP, rock) match; TSP at 46% P2O5 (the grade is assumed, not stated there) gives 20.1% P and $2,877/t P. Phosphate is $19.1, $11.4 and $6.1 per t CO2 at C:P 106, 177 and 330 with no losses. Urea $25-44, the $144 test and $23 per pipe reproduce. Koweek's 0.66 and 0.85, the Matear figures, the CYCLOPS abstract, both FeeP abstracts and the London Protocol definition match. The central $100 and defensible $25 are unchanged.

**Corrected.**

- "Highest exported C:P opened is 177" -> values up to 355 exist [U]; 177 is one budget's gyre maximum, whose text reaches about 220.
- "Nothing reaches $5" -> no documented, central or defensible case does; a stacked case at C:P 355 gives $4.71. New results and ledger rows.
- Added what phosphate does to C:P (Kwon 2022): $8-12 for the stacked case.
- 78% uptake now identified as a peak annual ratio; with 61% the 355 case is $5.92.
- Iron demand of nitrogen fixers flagged (central $100 -> $107 at ten times).
- Trials: "carbon fixation barely changed" -> photosynthesis; no export reported. VAHINE changes are against the pre-addition period.
- Law: the currently applicable 2008/2010 resolutions added.

**Double counting and omissions.** The nitrogen-fixer share is separate from Matear's uptake (which assumes nitrogen is supplied), so nothing is counted twice; applying one model's ratio to another's C:P assumes they scale independently. Refilling and transport of phosphate out of limited water are inside Matear's uptake; N2O is separate. Durability rests on that run alone.

**Not checked.** Teng's full text and regional table (403); Kwon's 2022 global estimate (403); CYCLOPS export data; sea-going cost inputs beyond consistency with the iron and MRV notes; the freight, dose and overhead assumptions.

**Does any conclusion change?** The practical one does not: no case that can be defended passes. The absolute one does: a stacked set resting on one unread regional value now passes by 6%.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Rebuilt and checked.** Phosphate: none shown at worst, $107 central and $34 best, not $100 and $25. The $34 still assumes nitrogen fixers use 90 % of the phosphate, which no trial has shown. Urea: none, $270 and $110, not $226 and $37 ([ocean rebuild](../../replication/ocean/README.md)). The $8.42 and $4.71 stacks stay paper cases, and a passed test at a carbon-to-phosphorus ratio of 333 would still leave $18-23.
