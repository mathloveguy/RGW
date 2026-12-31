# Microbial weathering of minerals already in farm soil

AI desk study, 31 December 2026, 2025 USD. No measurement, no expert review. `python3 microbial.py` rebuilds every calculated number and all CSVs. Tags: [S] read in an opened source, [D] derived, [A] assumed, [U] unverified.

## What is established, plausible, unsupported

- **Established (in the seller's own studies):** the strain colonizes roots; in columns, carbonate alkalinity or some soil cation pools rose in some tests and not in others. No independent group has tested this strain.
- **Plausible, not shown:** a small gain, of order 0.5 t CO2/ha/y or less, from faster mineral weathering.
- **Unsupported:** 7.5 t CO2/ha/y; that the cations come from silicates in the field; any cost at or below $5 per net tonne.
- **Not evidence:** the "stacked" column below.

## Findings

1. **The effect is plausible at small size and not established at any size that matters for cost.** All evidence found for this product comes from studies funded by its seller, Andes Ag, which also wrote the Gold Standard method used to credit it. I found no independent replication and no published critique beyond open peer review.
2. **The headline field rate of 7.5 t CO2/ha/y is probably not silicate weathering.** In a soil from the trial county, all calcium held in silicates would be used up in about 2 years [D]. The rate also implies about 44 t/ha of new clay each year [D].
3. **The field statistics are weak.** The 95% interval is 0.3-14.6 t CO2/ha if every sampling point counts as independent. Counting fields instead, it includes zero [D].
4. **An ordinary artefact is large enough to explain it.** Carbonate-rich subsoil lies close under the sampled layer in that county. A systematic difference of about 1 cm in effective sampling depth between treated and control fields (spring against autumn) would create the whole effect [D on A]. Random depth errors add scatter, not bias, and there is no evidence that such a difference occurred.
5. **Cost per net tonne:** documented-worst **$197** (0.5 t CO2/ha/y), central **$62** (1.14), best-defensible **$8.3** (2.47). All three assume the effect is real at that rate; if it is zero, cost is unbounded. The stacked best case is $1.9 and is not evidence.
6. **No supported case reaches $5.** The best-case prices reach $3.7 only if the disputed 7.5 t/ha/y is real. They need 4.8 t/ha/y or more, and they rest on an assumed $2/acre inoculant and a lower farmer payment than the company makes.
7. **The study's negative result stands, with this route marked unproven rather than disproven.** A blinded closed-column test of roughly $0.4 million [A] could settle the mechanism.

## What is claimed

| Study | Status and funder | Design | Result |
|---|---|---|---|
| [Timmermann 2025](https://doi.org/10.1111/gcb.70216), field | Peer-reviewed; seller-funded, mostly seller-authored | Soybean, one county in North Dakota, one season; 8 treated and 6 control fields; 47 points; top 30.5 cm; carbonate by acid and pressure | Carbonate +0.57 ± 0.17% treated, +0.15 ± 0.10% control [S] |
| Same paper, columns | Same | Corn, 63 days, 6 columns per arm | Inorganic carbon about +20%; net 0.39 ± 0.06 t C/ha, or 1.4 t CO2 [S, D] |
| [Yang 2026](https://doi.org/10.1111/gcb.70705), columns | Peer-reviewed; seller-funded | Soybean, 91 days, pH 6.6 | Soil alkalinity up. **No significant change** in available cations, dissolved carbon flux or leachate. Soil carbonate near the detection limit [S] |
| [Lawrence 2026](https://doi.org/10.70212/cdrxiv.2026464.v3), columns | Preprint; seller-funded | Soybean, 63 days, soil from the trial county | 0.20-0.36 g CO2/kg, or 0.8-1.5 t/ha. **Bulk carbonate change not significant** [S, D] |
| [Company page](https://gonzalo-fuenzalida-tr49.squarespace.com/scientific-conferences) | Statement | Over 300 fields, 2023-2024 | "Significant" gain at starting pH 7 or above; no data shown [S] |

The product is *Bacillus subtilis* strain MP1, put on seed or in the furrow. The first two papers were located through PubMed. A related university-led column study, [Niron 2024](https://doi.org/10.1111/gcb.17511), tested *B. subtilis* with added basalt, not native minerals. It reported 3.7 against 2.3 t CO2/ha and mostly retained cations [S, abstract].

The field authors call their figure "an upper limit" because the cations may have come from "non-silicate sources" [S].

**Statistics.**
- The field difference is 0.42 ± 0.20% (t = 2.1) with 47 points as replicates [D]. Treatment was applied by field, so there are 14 units (8 treated, 6 control; the paper reports no random assignment of fields and tests the 23 and 24 points as replicates). Field means were not read. Using the reported means and standard errors and assuming within-field correlation of 0 or more, t is 2.13 at most against 2.18 needed with 12 degrees of freedom; at an assumed 0.3 it is 1.7 [D on A].
- Untreated fields also "gained" 2.7 t CO2/ha in one season [D]. That shows how much this measurement moves without treatment.
- In the preprint, the summed calcium and magnesium gain is 53 ± 24 meq per column (t = 2.2, borderline). Calcium alone is t = 1.7 [D].
- [Referees](https://egusphere.copernicus.org/preprints/2026/egusphere-2026-4145/) noted conflicting mineral data, missing baseline extractions and no measured precision. One asked for an audit of the data [S]. The authors conceded some reporting errors and revised their statistics.

## Is the rate possible?

**Mass balance** (`budget.csv`). Making 7.5 t CO2/ha/y as solid carbonate takes 170 kmol of calcium plus magnesium [D].

| Source mineral | Tonnes per t CO2, solid carbonate | As dissolved bicarbonate |
|---|---|---|
| Anorthite | 6.3 | 3.2 |
| Labradorite | 10.3 | 3.9 |
| Oligoclase | 30 | 5.0 |
| Albite, potassium feldspar | cannot form it | 6.0-6.3 |
| Amphibole | 2.6 | 1.3 |

- Regional soil holds 17.7-27.5% feldspar [S], or 720-1,120 t/ha in the layer [D]. Most of it is probably calcium-poor: the preprint lists albite, oligoclase/andesine and orthoclase [S], though its authors are withdrawing that table as unrepresentative.
- Subtracting extractable calcium from total calcium in the preprint soil leaves about 0.47% CaO in silicates. That equals 15 t CO2/ha, or 2 years at the claimed rate. Magnesium adds 52 t, mostly in clay; both together last 9 years [D].
- The preprint's own calcium gain would mean about 11% of all silicate calcium dissolved in 63 days [D]. This is hard to reconcile with a slow mineral reaction. The subtraction mixes two methods, so treat it as approximate.

Cross-check from mineralogy: Ca-bearing plagioclase (oligoclase/andesine) is 9% of that soil [S, preprint Table S1]. Its calcium equals 6-30 t CO2/ha as carbonate, under 4 years at 7.5 t/ha/y [D on A]. If all carbon left as bicarbonate, each cation would carry two CO2 and these lifetimes would double.

**Kinetics.** I used [USGS rate constants](https://pubs.usgs.gov/of/2004/1068/pdf/OFR_2004_1068.pdf) at pH 7 and 15 °C for a 160-day season.

| Surface area | If all feldspar were labradorite | If all were oligoclase |
|---|---|---|
| 1.13 m²/g (authors' value) | 2.6 t CO2/ha; claim needs x2.9 | 0.08; claim needs x99 |
| 0.1 m²/g [A] | 0.23; needs x33 | 0.007; needs x1,100 |

These are fresh-mineral laboratory rates in dilute solution. Field rates are reported one to several orders of magnitude slower [U]. Fully wetted surfaces are also assumed, so the table favors the claim. Using only the 9% oligoclase/andesine (all taken as andesine, 1.13 m²/g) the ceiling is 0.14 t CO2/ha and the claim needs x53 [D]. Anorthite dissolves fast enough to need no help, but none is reported in this soil. Volcanic glass, pyroxene and micas were not modeled.

**How much can microbes speed it up?** A [review](https://www.nature.com/articles/s41529-022-00312-7) lists about 1.5-5 for single bacterial strains (1.5 for *B. subtilis* on biotite), about 8 for some communities, about 100 for a fungus on biotite, and below 1 in some cases [S]. The company reports 6-10 times in columns and models [S]. Applied to a global background near 0.07 t CO2/ha/y [U], that gives 0.4-0.7 t/ha/y [D]. The field claim is about 100 times background. I use 0.5 t/ha/y as a physically plausible rate, not a measured one.

**Where else could the carbonate come from?**

| Source | Net removal? |
|---|---|
| Native carbonate moved up, or sampled slightly deeper | No |
| Dissolved and re-precipitated soil carbonate or old lime | No |
| Exchangeable calcium converted to carbonate | Little or none; may reverse |
| Calcium in fertilizer, dust or gypsum | Not silicate removal; needs its own account |
| Bulk-density change between spring and autumn | No |
| Irrigation water | Not relevant: fields were rain-fed [S] |

[Soil descriptions from the same county](https://data.neonscience.org/api/v0/documents/WOOD_PedonDescription) show slight or stronger effervescence (free carbonate) starting within 35 cm in 10 of 15 pits; 8 of 15 if only strong or violent counts, 12 of 15 with "very slight" [S, count D]. These are grassland and wetland sites, not the trial fields. If the subsoil holds 15% carbonate and the topsoil 2% [A], 1.0 cm of extra depth yields the full 0.42% [D]. The authors acknowledge that vertical redistribution was not resolved [S]. A careful study would compare equal soil mass, not equal depth, take incremental cores with carbonate profiles to 1 m at both times, randomize treatment within fields, and trace new carbonate with carbon and strontium isotopes.

## Durability and net factor

- Silicate-sourced carbonate or bicarbonate is class A. Carbonate in dry soils can last millennia [S, cited in the preprint]; where it dissolves, bicarbonate can reach the sea. An Earth-system study finds [ocean leakage is small](https://doi.org/10.1093/pnasnexus/pgad059) [S, abstract]. I found no measured river loss for this product.
- Acid from 150 kg N/ha on corn could release 0.24-0.47 t CO2/ha/y [D on A]. That is 47-94% of a 0.5 t signal but 3-6% of 7.5 t. Soybean normally receives little nitrogen.
- This acid acts on treated and control soil alike, and mostly on native carbonate, so it is a durability risk rather than a loss that follows from the treatment.
- Net factors of 0.60, 0.85 and 0.95 are assumed. The sibling [minerals note](../minerals/README.md) uses 0.89 for basalt before acid and ocean losses.
- If cations are not from silicates, the net factor is about zero.

## Monitoring

**Protocols.**
- [Gold Standard](https://globalgoals.goldstandard.org/standards/458_v1.0_PAA-M400-04_Microbial-Carbon-di-oxide-Mineralisation.pdf) published a method in January 2026; it states that Andes Ag developed it [S]. It requires soil carbonate before and after in at least the top 30 cm, four or more points per stratum, untreated controls of at least 5% of area (§7.4.5 says "shall"; the introduction says "recommended"), pH 6.3 or above and a 20% buffer [S].
- **It does not require proof that cations came from silicates.** Exchangeable-cation tests are suggested only and "would not be used as a part of the emissions removal calculations" (§15.2.2) [S]. It also credits organic carbon gains, applies a downward adjustment factor, and deducts the 90% half-width when precision is worse than 20% [S]. The credited quantity therefore cannot exclude the artefacts above.
- Verra's version was listed as under development [U]. I found no approved Isometric or Puro.earth method.

**Cost**, using the field trial's own scatter and the [MRV note's](../mrv/README.md) unit prices with a $0.25 levy:

| True uptake, t CO2/ha/y | $/t at 100 kt/y | $/t at 1 Mt/y | Points per arm for ±20% |
|---|---|---|---|
| 0.1 | 10.2 | 5.7 | 1.2 million |
| 0.5 | 10.1 | 3.1 | 47,000 |
| 2 | 7.2 | 1.8 | 3,000 |
| 7.5 | 6.2 | 1.4 | 210 |

[D] Dollar figures use cost-optimal sampling and value forfeited tonnes at $5. At 0.1 t/ha the whole tonne is forfeited, so it is effectively unmeasurable. No source tracing is included. This prices forfeited tonnes with a 30th-percentile rule. Under Gold Standard's stricter 90% half-width deduction, monitoring at 1 Mt/y is higher: $4.0 at 0.5 t/ha, $3.1 at 1.14, $2.4 at 2.47, $1.7 at 7.5 [D; rough, the script keeps its 20% systematic term].

## Cost per net tonne

Program of 1 Mt/y [D]. Bold cells are the headline numbers.

| True uptake, t CO2/ha/y | Documented-worst | Central | Best-defensible | Stacked, not evidence |
|---|---|---|---|---|
| 0.5 (plausible) | **197** | 139 | 34 | 7.2 |
| 1.14 (column preprint) | 89 | **62** | 16 | 4.1 |
| 2.47 (low end of [company range](https://newatlas.com/environment/andes-microbes-farmers-fields-carbon-sequestration/)) | 42 | 30 | **8.3** | 2.7 |
| 7.5 (field upper limit) | 15 | 11 | 3.7 | **1.9** |
| Uptake needed for $5 | 38 | 21 | 4.8 | 0.8 |

- **Inoculant.** No price for this product was found. Documented and central cases use a comparable biological blend at [$9.10/acre](https://cropwatch.unl.edu/cutting-seed-treatment-costs-midwest-soybean/) [S], best uses $2 [A], near a [$2.20 legume inoculant](https://cropwatch.unl.edu/using-rhizobium-inoculant-dry-edible-beans/) [S], stacked $0.50 [A]. The company gives enrolled farmers its inoculant free [S]; its cost to make is unknown.
- **Farmer.** The company pays [$10 per treated acre and $3 per untreated acre](https://gonzalo-fuenzalida-tr49.squarespace.com/signup) [S]. Best assumes $3 suffices, stacked assumes nothing [A].
- **The documented farmer payment alone costs $10/t at 2.47 t/ha/y** [D].
- **Other lines.** Staff is $0.3-2/ha and overhead 10-15% [A]. Application adds nothing because the seed is already treated. A yield gain is excluded as a co-benefit.
- With Isometric's $3 fee, the best case at 7.5 t/ha/y becomes $6.8 [D].

## Scale

- **Tonnes:** the company [states](https://gonzalo-fuenzalida-tr49.squarespace.com/california-ab1305-disclosures) 23,807, 95,466 and 131,624 t for 2022-2024 on its own registry, with one outside verifier (Earthood); the page names no price or buyer [S]. At reported acreages [U], that is 2.3-4.7 t/ha.
- **Area:** "more than 75,000 acres" [S].
- **Not found:** prices, named buyers, or credits issued under Gold Standard.
- **Potential:** the claimed niche is rain-fed soil near or above neutral pH with silicates present. I found no map of it. An illustrative 100 Mha [A] gives 50-250 Mt/y at 0.5-2.47 t/ha, until reactive minerals run out.

## What would settle it

1. **From a desk:** the company's data for 300 fields, analyzed by field, with carbonate by depth, bulk density, pH and exchangeable cations. The preprint's [Zenodo dataset](https://doi.org/10.5281/zenodo.18420180) refused access here. US soil laboratory records for the county pits would test the depth artefact.
2. **Stage A, about $0.4 million [A]:** an independent, blinded test in closed columns.
   - Arms: live spores, killed spores and none, in a carbonate-free silicate soil and a calcareous one, 12 or more columns each.
   - Measure all cation pools at start and end, leachate, silica and clay.
   - Use strontium isotopes and a calcium tracer for source, and carbon isotopes for new carbonate.
   - Kill the claim if silicate-derived calcium plus magnesium shows no gain, or a gain too small to support about 1 t CO2/ha/y.
3. **Stage B, about $0.75 million [A], only if A succeeds:** 8 split fields over two seasons, randomized strips, cores to 1 m on an equal-soil-mass basis, and drainage samplers.
   - Detecting 7.5 t/ha needs about 40 points per arm; 2 t/ha needs 565; 0.5 t/ha needs 9,000 (80% power, independent points) [D].
   - Eight fields can therefore test the headline claim but not a small effect.

At 7.5 t/ha/y, four years would add about 4% new clay by mass [D]. Archived samples might show that cheaply.

## Limits

- The field paper's supplement could not be opened, so baseline carbonate and mineral data by field are missing here. The main text does not say how fields were assigned.
- The county soil in the mass balance is one field, not the trial fields.
- Field dissolution rates, the global background and early acreage come from search results only [U].
- Net factors, staff, overhead, subsoil carbonate and test budgets are assumptions.

## Independent check (31 Dec 2026, second AI session)

An AI check, not expert review. **No conclusion changed.**

**Held.**
- The script reproduced the three CSVs before edits; all cost-table cells and the $5 thresholds follow from the stated inputs.
- Seller funding of both journal papers and the preprint; author employment (GCB 2025: ten employees, four paid advisers; GCB 2026: six employees, one adviser; preprint: six of seven authors). The preprint page lists "Funders: None" while stating Andes funded it.
- One web search and two PubMed searches found no independent replication or published critique. Absence from a short search is not proof.
- Yang 2026: no significant change in available or exchangeable cations. Referee reports say the preprint's bulk carbonate difference was not significant (one referee reads it as significant); Table S3 carbonate-step Ca gives t = 1.45.
- Field numbers (0.57 ± 0.17 against 0.15 ± 0.10 %CCE, 47 points, 30.5 cm, 1.33 g/cm3, pressure calcimeter), the 0.3-14.6 interval, inclusion of zero by field, the mass balance, the 1 cm artefact arithmetic, the pit count, Gold Standard's lack of a cation-source test.

**Corrected (old -> new).**
- Gold Standard method, author not stated -> written by Andes Ag (its acknowledgements).
- Microbial factors "1 to 8 ... up to about 100 in some cultures" -> single strains 1.5-5; the 100 was a fungus.
- Field feldspar "three to four orders" slower -> "one to several", still [U].
- "1 cm of difference" -> a systematic treated-control difference; random error does not bias.
- $2 inoculant [U] -> [A] beside a sourced $2.20 price; value unchanged.
- Added: front summary; plagioclase-only mass balance and kinetics; pit-count definition; Gold Standard deduction sensitivity; note that fertilizer acid affects both arms.

**Could not check.**
- The field supplement (download gate) and so baseline carbonate by field; field-by-field values, so the field-level test rests on an assumed correlation.
- The preprint's main text (only its page, referee reports and supplement were read), including that its soil came from the trial county; its author replies.
- Niron 2024, the company conference page, USGS rate constants (compared from memory only), field-versus-laboratory rates.
- Credit prices, named buyers or issued Gold Standard credits: none found in two searches.

**Judgment, not a result:** the chance that a real, silicate-sourced net effect of 0.5 t CO2/ha/y or more holds up in an independent field test is about 10%. Reasons: the needed acceleration of the soil's sodium-rich plagioclase is large, the column carbonate signals are weak, and all data come from the seller. It is not zero, because columns do show some cation shifts and soil mineralogy varies.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Costs replaced.** A blind rebuild, checked by another session ([microbe rebuild](../replication/microbial/README.md)), finds no honest central cost, because no independent test has shown the effect. If an assumed gain of 0.5 t CO2/ha/y were real it would cost about $224. The documented worst case shows no removal. The best paper case is about $17 (13.8-30). These replace $197 / 62 / 8.3.
- **Gain.** The 1.14 t/ha/y applies a per-kilogram result to a denser field layer; per area of column it is about 0.78 (0.56-1.00). The best case now uses the measured 1.43, not the company's 2.47. A $5 cost needs about 5.1 t/ha/y at best prices and 23 at central ones, not 4.8 and 21. Soil samples are priced at $55, not $19.
- **Storage class: unproven.** Class A holds only if the calcium comes from silicate, which no field test has shown.
- (1 Jan 2027 session) **Test M1 has been run, with no registered verdict.** The script stopped on its own design check because one field, QT-PV, holds both treatments ([re-analysis](reanalysis/README.md)).
- (1 Jan 2027 session) **The data do not decide.** Exploratory field-level analyses of the same file give a gain of 1.46 t CO2/ha (95% -12.4 to 15.3), against the article's point-level 7.4, and the route does not pass the $20 expected test ([field check](fieldcheck/README.md): about $1,030 per net tonne, a paper case resting on priors).
- (1 Jan 2027 session) The field-level values this note lacked are now read: the within-field correlation is 0.65, not the assumed 0.3, and the 8 treated and 6 control fields are only 13 distinct Field IDs. The inclusion of zero by field holds ([re-analysis](reanalysis/README.md)).
