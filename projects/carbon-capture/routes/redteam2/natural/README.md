# Natural systems that already move the water: a last look

31 December 2026. AI desk work, corrected by a second AI session (last section): nothing measured, no expert review. It looked for a $5 route among natural systems the study had not costed. **Plain result: none reaches $5, $10 or $20 on evidence.** Restoring mangroves for the alkalinity their mud sends to the sea costs about $1,150 centrally and $49 at best; at the low end it removes nothing, because methane outweighs the uptake. Oxalate-carbonate trees cost at least about $19,000, because a hectare receives too little calcium.

Costs are 2025 US dollars per net tonne of CO2, capital charged at 7.5% a year. Tags: [S] read in an opened source, [D] derived in `attempt.py`, [A] assumed, [U] search summary only.

## Candidates

| Candidate | Why it might beat the limits | Kept or dropped |
|---|---|---|
| Mangrove restoration, alkalinity export | tides pump; no rock, no injection; bicarbonate in the ocean | **kept** |
| Salt marsh, same mechanism | same | not costed; see below |
| Oxalate-carbonate trees (iroko) | trees turn silicate calcium into soil carbonate | **kept**, then closed by calcium supply |
| Irrigated drylands flushing bicarbonate to deep aquifers | water is already applied | dropped: see below |
| Seagrass restoration | same as mangroves | dropped: about 0.07 t/ha/y modeled without carbonate dissolution (Fig. 4) [S] |
| Desert and playa soil uptake | huge idle area | dropped: where the carbon goes was not established [U] |
| Termites, earthworms, ants | animals do the grinding and turning | dropped: no field rate of extra weathering found [U] |
| Glacial flour, volcanic ash | ground and partly delivered for free | dropped: spreading it is the cropland-rock case already costed |
| Karst springs and water plants | large existing bicarbonate flow | dropped: the calcium is from carbonate rock |
| Shellfish, coralline algae | grow by themselves | dropped: making calcium carbonate releases CO2 |
| Recharge through reactive rock | water flows by itself | dropped: placing the rock is the crushed-rock cost again [A] |
| Peat, permafrost | large stores | dropped: organic carbon, not shown to last 1,000 years, mostly avoided loss [A] |

**Irrigation.** Even if every bit of 10 mmol/L extra bicarbonate counted [A], a tonne needs about 2,270 m3 of extra water, so $5 buys it only at $0.0022/m3 [D]. [Li 2015](https://agupubs.onlinelibrary.wiley.com/doi/10.1002/2015GL064222) could not be opened.

## Mangroves

**Gain per hectare.** Measured alkalinity export has a median of 81 mmol/m2/day (17 sites, range -1 to 951) ([Reithmaier 2023](https://www.nature.com/articles/s41467-023-44037-w)) [S], about 10 t CO2/ha/y [D]. That is a total from standing forests, not a gain. No paired restored-and-unrestored measurement was found. The gain exists only in a [2023 model](https://www.nature.com/articles/s41893-023-01128-2) (Fig. 4, read by eye) [S]:

- **Strict, no carbonate dissolution:** 2.3 (0.9-3.8) t/ha/y against 0.1 bare. It relies on sulfide staying buried; a search summary puts pyrite-linked alkalinity near 3 mol/m2/y, only about 1 t CO2/ha/y [U].
- **With carbonate dissolution:** the figure shows 12. It credits all the alkalinity, although half the carbon in it came from the mineral. Corrected, it is about 5.8 [D].
- **Methane:** a field compilation gives 2.53 Tg C-equivalent a year (100-year basis) over 13.8 Mha ([Rosentreter 2018](https://doi.org/10.1126/sciadv.aao4985)) [S], or 0.67 t CO2e/ha/y [D]. The model's own methane, about 1.5-3 t (its axis is drawn unevenly), would cancel most of the strict gain.

**Cost per hectare.** In the project database behind Goto 2025 ([data](https://zenodo.org/records/15786388)) [S], 256 projects have a median of $8,064 and a mean of $42,700 (2022 international dollars). The 31 projects of 1,000 ha or more have a median of $1,356. Its modeled supply curve, with lost income, puts half of the restorable 0.96 Mha at or below $4,800/ha and 98,000 ha at or below $500. Mean survival of planted trees is 51% ([review summary](https://conservationevidencejournal.com/individual-study/6979)) [S].

| Case | Inputs | $/t | Mt CO2/y |
|---|---|---:|---:|
| worst | low model gain, model methane | no net removal | 0 |
| central | $4,800/ha; net gain 1.5; 51% survive; 5-year lag | 1,150 | 0.37 |
| best defensible, strict | $500/ha; net gain 3.0; 80% survive; 3-year lag | 49 | 0.24 |
| best, carbonate dissolution counted | $500/ha; net gain 5.0 | 31 | 0.39 |
| PAPER CASE, strict | $100/ha; no upkeep, no lost income | 16 | 0.13 |
| PAPER CASE, carbonate counted | $100/ha; also no methane, losses or lag | 6.2 | 0.31 |

Costs run over 30 years; upkeep ($25-100/ha/y), monitoring ($10-40/ha/y), lags and the 80% are [A]. The $100 tranche is 53,900 ha, 95% of it in Myanmar, and shrinks to about 200 ha once lost income is counted [S]. The cheapest real project of 100 ha or more cost $178/ha [S].

At the best strict gain, all costs per hectare, in present value over 30 years, may total $45 at $5, $156 at $10 and $379 at $20 [D]. Monitoring at $15/ha/y alone takes $177.

**Class: unproven.** Bicarbonate in the ocean lasts more than 1,000 years (class A), but the alkalinity is cancelled if the sulfide in the mud is later exposed to oxygen by erosion, storms or conversion. No source shows that restored coastal mud stays put that long.

**Verification.** The signal is a small difference between large tidal flows and needs a paired control.

## Oxalate-carbonate trees

The mechanism is sound: the calcium comes from granite, dust and rain, not carbonate rock ([Cailleau 2011](https://bg.copernicus.org/articles/8/1755/2011/bg-8-1755-2011.pdf)) [S]. The [2005 thesis](https://libra.unine.ch/bitstreams/de9c4f2e-864c-4c38-8efa-a0734d049b22/download) behind it gives the numbers [S]:

- **One tree:** 980 kg of mineral carbon in the soil around one iroko, dated from a similar trunk to 170 years, not 80. That is 5.76 kg of carbon, or 21 kg of CO2, a year [D].
- **Calcium supply:** rock 0.03-1.43, dust 3.5 and rain 4.8-5.4 kg/ha/y. Even if all were captured, the limit is **0.011 t CO2/ha/y** [D]. One such tree needs the supply of about 1.9 ha.
- **Natural density:** 0.14-2 trees/ha, which fits that limit. Denser stands would only draw down stored soil calcium, once.

| Case | Inputs | t/ha/y | $/t | Mt/y on 1 Mha [A] |
|---|---|---:|---:|---:|
| worst | rock calcium only, half captured | 0.0008 | 15 million | under 0.001 |
| central | half of all supply; 80% kept | 0.006 | 220,000 | 0.005 |
| best | all supply captured and kept | 0.011 | 19,000 | 0.011 |

Planting and upkeep costs are [A]. **Class: unproven**; the thesis quotes 100 to 1,000,000 years for such carbonate, and it dissolves if the soil turns acid again after the tree dies.

## What would settle it

**One year of paired measurements at a cheap hydrological restoration and its unrestored neighbor**: tidal alkalinity export, split into kept pyrite and carbonate dissolution, plus methane. A net gain above 10 t/ha/y at under $300/ha would put $10 in reach; the model gives 1-3.

## Independent check (31 Dec 2026, second AI session)

The original CSVs reproduced byte for byte. Changes:

- **Methane** was charged to the carbonate row but not to the strict rows. Now charged to every non-paper row.
- **Carbonate dissolution** was over-credited: 12 -> 5.8 t/ha/y before methane.
- **Costs** now use the opened project data and supply curve instead of a news account and a secondhand "$1,000" median; survival is 51%, not 70%.
- **Mangrove, worst / central / best:** 19,000 / 890 / 75 -> no net removal / 1,150 / 49; carbonate counted 33 -> 31; paper case 4.5 -> 6.2. Class A -> unproven.
- **Ceilings for $5 / $10 / $20:** 131 / 459 / 1,115 -> 45 / 156 / 379 dollars per hectare.
- **Iroko:** 127,000 / 2,000 / 45 -> 15 million / 220,000 / 19,000. The old best needed about 460 times the calcium a hectare receives; 45 is withdrawn.

**Dropped too quickly: salt marsh.** Its measured median export, 25 mmol/m2/day [S], is about 3 t/ha/y [D], as large as the strict mangrove gain. A [2026 preprint](https://egusphere.copernicus.org/preprints/2026/egusphere-2026-5782/egusphere-2026-5782.pdf) measured only 3.9 [S], about 0.5 t/ha/y [D], and found more alkalinity released from vegetated than bare mud. Reopening diked marshes to tides deserves a line; methane it stops is avoided emission, not removal.

**For the summary:** Letting tides or trees do the work does not break the answer: mangrove alkalinity costs about $49 a net tonne at best and $1,150 centrally on a modeled gain nobody has measured, with permanence unproven, and iroko trees are capped by calcium supply at about 0.01 t per hectare a year.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Salt marsh, now priced.** The candidate table lists it as not costed. Its alkalinity export is now costed: central $135,000, best $690, with no net removal in the documented case ([salt marsh](../saltmarsh/README.md)). It is dearer than mangroves ($49 best). It borrows the sulfide share of the mangrove model used here.
