# Land-based once-through alkalinity: can it reach $5 per net tonne?

Session of 31 December 2026. AI literature review and calculation, no measurement and no expert review.
Tags: [S] read in an opened source, [D] derived in `minerals.py`, [A] assumed, [U] unverified.

## Findings

1. **No variant is shown to pass $5 per net tonne.** Demonstrated additional supply at or below $5, $10, $20 and $50 is 0 Mt/y. I found no field result with a full cost account at any of these prices.
2. **Hauling the material fails for tailings, and for slag at any observed reaction extent.** Loading and hauling in a very large mine (excluding drilling and blasting) costs $1.64/t mined [S, [Baptiste study](https://minedocs.com/25/Baptiste-PFS-10182023.pdf), Table 21-17: 0.22 + 1.09 + 0.19 + 0.14]. At $5/t the rock must then take up at least 328 kg CO2/t [D]. Brucite in tailings offers about 19-57 kg/t. Slag reaches 296-337 kg/t as carbonate, or 513-584 as dissolved bicarbonate, only at complete reaction; Consett shows 3.6%.
3. **The closest approach is to till material where it lies.** One or two shallow passes a year, on wide, flat, fine, reactive tailings or slag. My model gives $19/t (range $5-56) for tailings and $10/t (range $3-121) for ten slag heaps run as one programme [D/A]. It falls below $5 only when every input is favourable: 0.0% of tailings draws and 0.8% of slag draws.
4. **Surface area is the limit, not tonnage.** Passive beds absorb about 2-24 t CO2/ha/y. At 15 t/ha/y of additional uptake, 1 Mt/y needs about 670 km2 [D]. Tilled beds are worth roughly 0.1-1.2 Mt/y in total, even if the idea works.
5. **Cropland rock dust cannot reach $5.** With free, already ground basalt at the farm, spreading alone ($7/t of rock) costs $23/t CO2 at 100% reaction counted as bicarbonate, or $45 counted as solid carbonate. For olivine as bicarbonate it costs $7.4 [D].

**No measured or contracted cost below $50/t was found** for tailings, slag or rock-spreading removal in a second search. The contracted figure is $492 (Arca, Quebec); Frontier's own projection for surficial mineralisation is $80-120/t eventually [S, claim].

**Coal ash and kiln dust** (measured carbonation from [Renforth 2019](https://www.nature.com/articles/s41467-019-09475-5.pdf), Table 1; one cost line only [D]):

| Material | kg CO2/t | Haul at $1.64/t | Farm spread at $7/t |
|---|---|---|---|
| Lignite ash | 230-264 | $6-7 | $27-30 |
| Cement kiln dust | 82-260 | $6-20 | $27-85 |
| Hard coal ash | 20-30 | $55-82 | $233-350 |

None reaches $5 even on that line alone; much kiln dust is recycled, and exposed ash carbonates anyway.

## Cost law

$/net t = (handling + grinding + transport per t of rock) / (net t CO2 reacted per t of rock in the crediting period) + MRV + overhead.

For beds treated in place, area replaces tonnage:

`cost = [n x p + MRV/ha + fixed/area] x (1 + overhead) / [(U x sqrt(n) - B) x net factor]`

- `p`: cost per pass, $46.5/ha at farm rates [S, [Wisconsin 2025](https://farms.extension.wisc.edu/files/2026/08/Custom-Rates-for-2025-Wisconsin-Farm-Operations.pdf), field cultivating $18.82/acre].
- `n`: passes per year.
- `U`: uptake in the first year after fresh material is exposed.
- `B`: uptake that happens anyway.

Uptake follows the square root of `n` because each pass restarts a diffusion front that slows as it deepens. This is a derivation, not a measurement. It gives 10-31 t CO2/ha in the first year [D], against 24 measured at Mount Keith and 10.3-12.6 at King City [S]. How much the result depends on this law is tested below. Field work alone has a minimum of 4Bp/U^2, about $4/t, near one pass a year [D].

**Conditions for $5 or less, all needed together:**

- fine, reactive material already spread flat, uncapped, and safe for farm-type machinery;
- first-year uptake of at least about 35 t/ha for tailings, with a baseline near 4 t/ha;
- farm-rate tillage, without the usual mine-site premium;
- roughly 1,600 ha sharing one monitoring team costing about $100,000/y;
- no paid water, dust control, asbestos control, cover removal or access work.

A known site meeting them was not found. Mount Keith has the area (about 16 km2) but low brucite (2.5% [U]) and already absorbs 24 t/ha/y, so tilling gives $31-73/t. King City has 7-8% brucite but only 14 ha, which gives $158/t. Half the brucite in the top 40 cm would be used in about 1-4 years [D], so these are short projects. At King City brucite is abundant mainly below about 40 cm and the near surface already holds carbonates [S, LLNL], so the fresh 7.5% grade assumed at tillage depth is optimistic.

## Does the evidence support the tilling law?

Weakly. No published test of low-frequency tilling of tailings or slag was found.

| Evidence | Result | Bearing on the law |
|---|---|---|
| Baptiste, churned daily 24 days | about 2 g/kg against 1 g/kg unchurned [U, search excerpt] | Weakens: gain 2x, law gives 4.9x (implied exponent 0.22) |
| Kimberlite, 2-week lab, tilled or flat | no clear difference [U] | Weakens, but very short |
| Mount Keith churning, 2023-2025 | 10-20x baseline [S, [company claim as reported](https://carboncredits.com/frontier-signs-84m-carbon-removal-deal-with-canadian-climate-tech-company-arca/)]; Arca estimates +60 t/acre/y, about 150 t/ha/y [S, [Trellis](https://trellis.net/article/mining-waste-carbon-removal/)] | Compatible with weekly passes (model 145); frequency, area basis and data not published |
| Lab flux, 10% brucite in sand | 29 t CO2/ha/y equivalent [S, [Stubbs 2021](https://goldschmidtabstracts.info/2021/4858.pdf)] | The first-year 25 t/ha at 7.5% is at the favourable end |

The central figures depend less on the exponent than on the inputs. With at least one pass a year, exponents 0.5, 0.35, 0.22 and 0 give $19, $24, $26 and $26 for tailings and about $10 throughout for slag [D].

Every input in the two central figures is assumed or borrowed:

| Input (tailings / slag) | Basis | Change, giving tailings / slag $/t [D] |
|---|---|---|
| First-year uptake 25 / 35 t/ha | diffusivity and reactive share [A] | 14.7: 41 / 23. 35 or 50: 12 / 7 |
| Baseline 10.3 / 0.1 | King City [S] / [A] | 24 (as Mount Keith) / 2: 29 / 10 |
| Twice the farm rate | [A]; farm rate $46.5/ha [S] | farm rate: 12 / 7 |
| $120 per sample, every 2 y | [A]; lab analysis alone $27.50 [S] | $60: 18 / 9 |
| Fixed costs $200k/y, 15% overhead | [A] | $100k: 17 / 8 |
| Area 1,660 / 1,600 ha | Mount Keith scale / ten heaps [A] | 14 ha gives $158 (tailings) |

Uptake, baseline and the mine-site premium move the result most.

## What the evidence says

| Variant | Measured | Cost ($/net t) | Verdict |
|---|---|---|---|
| Passive ultramafic tailings | Mount Keith 2.3-2.4 kg/m2/y [S, LLNL; [Gazzetti](https://papers.acg.uwa.edu.au/d/2315_094_Gazzetti/094_Gazzetti.pdf)], 39,800-79,800 t/y or 11-22% of mine emissions [S, [roadmap](https://www.osti.gov/servlets/purl/1829577)]; Woodsreef 0.4, Diavik 0.4 [S]; King City 1.03-1.26 [S, [LLNL](https://netl.doe.gov/sites/default/files/netl-file/24CM/24CM_CTS2_8_Schmidt.pdf)] | 0 | Not additional |
| Tilled tailings | Baptiste: 5.8 g/kg in 83 days [S]; daily churning about doubled uptake over 24 days [U] | 5-56 | Untested at low frequency |
| Weekly churning | Arca claims 10-25 times faster [S, claim] | 41 (model) | Too many passes |
| Reactor-activated asbestos tailings | Design 24,000 t/y. [Contract](https://betakit.com/arca-secures-84-million-usd-carbon-removal-deal-for-its-first-quebec-project/): US$84M for about 171,000 t, or $490/t, including MRV [D] | undisclosed | Price, not cost |
| Steel slag heaps | Consett: 3.6% of capacity used [S, [Pullin 2019](https://eprints.whiterose.ac.uk/id/eprint/148854/16/acs.est.9b01265.pdf)]; one stream carries 2.7-3.5 t C/y [S, [2023 study, via PubMed](https://doi.org/10.1021/acs.est.3c03757)] | 3-121 tilled | Untested |
| Red mud | About 12 kg/t; ambient rate "probably close to being negligible" [S, [ICSOBA 2025](https://icsoba.org/assets/files/publications/2025/Papers/BR01%20-%20Bauxite%20Residue%20CO2%20Mineral%20Sequestration%20Assessment.pdf)] | 137+ | Fails |
| Returned concrete on fields | 0 to 69 kg/t in 10 months [S, abstract] | 115+ | Fails |
| Basalt on cropland | See below | 73-450 before MRV | Fails |
| MgO looping | Model: 46-159 [S, [McQueen 2020](https://www.nature.com/articles/s41467-020-16510-3.pdf)] | 46-159 | Kiln fuel alone is $21-28/t |

**Cropland field results are mostly low.** Swiss vineyards gave 100 ± 30 kg CO2/ha/y [S, [2025](https://doi.org/10.1021/acs.est.5c09820)], UK soil cores were 5-25 times slower than models [S], Scotland about 2 kg CO2 per t rock per year [S], a mesocosm study found no significant removal [S, [SOIL 2026](https://soil.copernicus.org/articles/12/421/2026/)], and Minnesota saw a signal for slag on acid soil but none for basalt [S]. The US Corn Belt is the high case: 15.4 ± 4.1 t/ha over four years in the preprint [S]; about 10.5 potential in the published paper [U]. National models give $55-190/t [S, [Beerling 2020](https://eprints.whiterose.ac.uk/id/eprint/163140/8/Beerling)]; [Strefler 2018](https://iopscience.iop.org/article/10.1088/1748-9326/aaa9c4/pdf) gives $60 for dunite and $200 for basalt [S].

**Kinetics.** At Strefler's rates, 100 µm olivine reacts 1%, 11% and 76% in 1, 10 and 100 years; basalt 0.6%, 6% and 46% [D]. These assume ideal wetting. For olivine at 75 µm I get 73% in 70 years, against 55% in [Bullock 2022](https://ora.ox.ac.uk/objects/uuid:eab60094-29ff-41f9-8002-048496b646ce/files/rdb78tc58f). Grinding basalt to 20 µm takes about 40 kWh/t, or $2.8/t [D].

**Forced air fails.** One tonne of CO2 needs about 2.6 million m3 of air at 50% capture. A pressure drop of 82 Pa already costs $5 [D]. Blowing through a metre of wet tailings (10 kPa assumed) costs about $600/t.

**Purpose-built area fails.** At Mount Keith's rate, $5/t allows only $0.16 of capital per m2 [D].

**Baselines matter.** Cement materials already absorbed about 0.83 Gt CO2 in 2023, including demolition waste and kiln dust [S, [Niu 2025](https://essd.copernicus.org/articles/17/2231/2025/essd-17-2231-2025.pdf)]. That is not new removal.

## Supply

Files: `supply_curve.csv` and `tranches.csv`. All conditional figures are hypotheses resting on assumed areas.

| Price ceiling | Demonstrated (Mt/y) | Conditional (Mt/y) |
|---|---|---|
| $5 | 0 | 0-0.1 |
| $10 | 0 | 0-0.33 |
| $20 | 0 | 0-0.8 |
| $50 | 0 | 0-1.2 |

Material is plentiful by comparison: over 2 Gt of chrysotile waste in Canada (over 800 Mt in two Quebec regions) [S]; 190-290 Mt/y of steel slag [S, [USGS](https://pubs.usgs.gov/periodicals/mcs2025/mcs2025-iron-steel-slag.pdf)]; about 107 Mt/y of nickel sulphide and 231 Mt/y of kimberlite tailings forecast for 2030 [S, Bullock 2022]. Mine tailings have a nominal potential of 1.1-4.5 Gt CO2/y, but the kinetic estimate without treatment is about 93 Mt/y averaged over 70 years [S].

## Top three candidates

| Candidate | Decisive unknown | Measurement that settles it |
|---|---|---|
| 1. Rip and till steel-slag heap tops | Share of near-surface slag that reacts within a year | Paired tilled and untilled plots of 0.1 ha or more: flux chambers plus total inorganic carbon and radiocarbon at 0-40 cm after 12 months. Below 15 t/ha/y additional, drop it |
| 2. Till large flat brucite-bearing tailings | Extra CO2 per pass at low frequency | Plots tilled 0, 1, 4 and 12 times a year for 12 months. Pass mark at farm rates: 15 t CO2/ha per pass |
| 3. Deposit new tailings in thinner, longer-exposed layers | Extra operating and dam cost | A costed deposition plan at one operating mine plus brucite left in buried layers. Not costed here |

The King City team planned weekly tilling [S]; no result is published. Weekly costs $41/t in the model even if it works, so annual and quarterly plots matter more.

## Limits

- The square-root law, effective diffusivity (0.8-2.4 x 10^-6 m2/s), reactive share of slag, dumped share of slag (10-30%), pile heights and site overheads are assumptions.
- Draw percentages describe assumed ranges, not probabilities.
- Mount Keith's original paper (Wilson 2014), Kelemen 2020, Xi 2016 and Riley 2020 could not be opened. No legitimate full copy of Power 2020 or Stubbs 2022 was opened; numbers that rest only on them are tagged [U].
- Metal leaching, asbestos exposure and alkaline runoff could stop any of these sites.

Reproduce with `python3 minerals.py`. It rewrites `results.csv`, `ledger.csv`, `sources.csv`, `supply_curve.csv` and `tranches.csv`.

## Independent check (31 Dec 2026, second AI session)

AI review by a different model, not expert review.

**Held.** The script reproduced the original CSVs; stoichiometry matched within 1%; reopened figures matched for Baptiste $1.64/t (Table 21-17), Consett slag, King City, Mount Keith rate, Wisconsin $18.82/acre, Bullock potentials, Beerling range, the Arca contract and USGS slag output. The no-pass verdict holds.

**Corrected.**

- Power 2020 DOI: ...2020.102895 (does not exist) to 10.1016/j.ijggc.2019.102895.
- Mount Keith tilling: $29 (baseline 4) to $31-73 (baseline 24); depletion 2.7 to 1.1 years.
- "Any variant that hauls fails" narrowed to tailings, and slag at observed extents.
- Added $45/t carbonate-only basalt spreading; the 0.3 t/t behind $23 includes bicarbonate.
- Baptiste brucite 0.6% is the low end of 0.6-12.6% [U].
- Power 2020 and Stubbs 2022 marked could-not-open.
- Added the tilling-evidence, sensitivity and ash/dust sections.

**Could not check.** Wilson 2014 (access refused), Kelemen 2020, Xi 2016, Riley 2020, publisher pages for Power and Stubbs, the 2.5% Mount Keith brucite grade, Woodsreef 0.23, the MRV sampling density (Stubbs 2022 [U]), and the other cropland field results.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged. Totals marked [D] come from a scratch copy of `minerals.py`. The dozer cases use $185-230 per pass in place of the farm rate **and** its 1-3 times site premium.

- **Oxide looping.** The published $46-159 for magnesia leaves out compression, storage, monitoring and owner's costs, and assumes a carbonation rate 13 or more times the best measured. Rebuilt all-in, documented / central / best: magnesia 8,840 (in effect fails) / 681 / 222; calcium with a gas kiln 1,018 / 421 / 186; calcium with an electric kiln no removal / 740 / 197 ([looping rebuild](../replication/looping/README.md)).
- **Rock on cropland.** Rebuilt and checked: no net removal shown on documented results; about $417 central ($837 with the wait charged), a planning value only; about $127 best ($180) ([cropland-rock rebuild](../replication/croprock/README.md)). These replace the $73-450 before monitoring here, and the $455 / 187 / 130 the study later carried from it. The conclusion that it cannot reach $5 stands. It is left out of the study's plain reading of about $250 (165-390), which covers machines only.
- **Slag on a tidal shore.** Now about $130 central and $33 favorable, with no net removal shown on the documented share ([slag reconciliation](../replication/reconcile_slag/README.md)). Ground slag in a power-station or steelworks outfall is now rebuilt at about $168 central (range 122-332; $191 with the time charge) and $39 favorable (33-83; $44), not $86 and $32 ([cooling-water variant](../replication/reconcile_slag/README.md#the-cooling-water-variant)).

| Case, $/net t | As printed | Dozer pass | Dozer pass plus Puro fee at 100 kt/y |
|---|---:|---:|---:|
| Tailings, favorable | 4.8 | 10.7-12.2 | 15-17 |
| Tailings, central | 19 | 31-36 | 36-41 |
| Mount Keith | 31-73 | 56-171 | 61-176 |
| Slag, favorable | 3.1 | 6.2-6.9 | 11-12 |
| Slag, central | 9.6 | 13.6-15.2 | 18-20 |

- **Field pass.** $46.5 per hectare is a farm rate; a low-ground-pressure dozer on tailings is about $185-230, with width and speed assumed ([tailings](../evidence/tailings/README.md)). No draw falls below $5 for tailings or slag. Applying it to slag is an assumption, since a drained heap may carry a tractor.
- **Newer tilling model.** The checked [in-place note](../inplace/README.md) costs the same idea at $40 favorable and $273 central for steel slag, and $51 and $322 for brucite tailings. The two models are now **reconciled**: about $24 best and $220 central for slag, $41 and $400 for tailings (next section). Do not quote this note's $9.6 and $19.
- **Registry fee.** None is included in the first two columns. A programme here yields 30-90 kt/y, where fees are about $4.5 (Puro, 100 kt/y) or $6 and more (Isometric) ([verification](../evidence/verification/README.md)). **Even at the farm rate, the favorable slag case rises from $3.1 to about $7.7** [D]. It needs pooling to 1 Mt/y to get back to about $4.1.
- **Conditional supply at $5** of 0-0.1 Mt/y therefore falls to zero at dozer rates.
- **Churning claims.** Arca's figures conflict: 25 t/ha/y equals Mount Keith's untouched rate, while +60 tons per acre is about 134. Do not calibrate on them. The Baptiste result of 2 against 1 g/kg is now confirmed as a company release, not [U] ([tailings](../evidence/tailings/README.md)).
- **Lime wastes.** No large, unused, tillable carbide-lime deposit was verified ([carbide_sites](../evidence/carbide_sites/README.md)), and exposed lime carbonates by itself ([wastelime](../evidence/wastelime/README.md)).
- **Woodsreef.** The primary abstract gives 0.10 and 4.9 kg CO2/m2/y. Use neither the 0.4 above nor the 12 in a review table ([in-place note](../inplace/README.md)).

## Reconciliation with the minerals note (31 Dec 2026)

The full comparison is in the [in-place note](../inplace/README.md#reconciliation-with-the-minerals-note-31-dec-2026). Do not quote this note's $9.6 (slag) or $19 (tailings), their dozer versions ($13.6-15.2 and $31-36), or the favorable $3.1 and $4.8 without the reconciled ranges: slag about $24 best-defensible, $220 central and $2,000 worst; tailings about $41, $400 and $6,000 or no gain. The in-place note now gives $273 and $322 after a double count of the verifier was removed; the reconciled ranges are unchanged. About nine-fold of the remaining gap (28 for slag, 17 for tailings) is uptake: the 30-40 t/ha/y used here rests on an untested square-root law with full mixing, and for tailings on 7.5 % brucite over 1,660 ha, which no known site has. The rest is mostly costs omitted here: site costs, registry fee, access, hazard control, capital and closure. The conditional supply at $5, $10 and $20 also rests on these figures and should be read as zero.
