# Water routes: ocean, river, wastewater and brine alkalinity

Session of 31 December 2026. AI calculation on published data, checked by a second AI session (end of note). No measurement, no expert review.
Tags: **[S]** read in an opened source, **[D]** derived in [`waters.py`](waters.py), **[A]** assumed, **[U]** unverified.

## Findings

1. **No water route is shown to cost $5 or less per net tonne.** One hypothetical case reaches it on paper: a site that already discards at least about 61 kt CO2/y worth of *dissolved* alkalinity, has low fixed costs and needs no extra pumping or treatment [D on A]. **We found no real site or published case that meets these conditions.**
2. **Air contact is nearly free here; alkalinity is not.** One tonne of CO2 needs 26.8 thousand equivalents of alkalinity [D]. Bought as quicklime at the 2025 US average price this costs $196 per gross tonne, and as caustic soda at a 2024 price assumed by an industry paper $295 [D from S], before any distribution or verification.
3. **Manufactured alkalinity cannot reach $5.** Ideal calcination heat alone is 2.39 GJ/t, or $9.6/t at $4/GJ [D]. Reversible electrochemical splitting into 1 M acid and base needs 581 kWh/t, or $17/t at $30/MWh [D].
4. **Free solid waste also misses, because of handling.** At $5/t CO2, everything done to a tonne of steel slag must cost under $2.00, and to a tonne of limestone fines or lime kiln dust about $1.50 [D]. A truck at $0.336/t-km uses that up in 4-6 km.
5. **The closest approaches are scenarios, not evidence:** about $6-25/t for a large alkaline effluent, $7-31/t for slag at a coastal mill and $10-67/t for free limestone fines beside a river. If only 80 % of the net uptake is realized, the first two become $8-31 and $9-40. Nearly every cost input is assumed, contact-water pumping is left out, and the lowest published contract price for any water route we found is $272/t.

## Cost law

`$/net t = [ alkalinity price / uptake + distribution + (CRF x capital + O&M + labor + MRV) / tonnes ] / net factor`

| Input | Value | Tag |
|---|---|---|
| Equilibrium uptake, 18 C seawater | 0.85 mol CO2 per eq (0.90 at 5 C, 0.81 at 28 C) | D |
| Realized uptake in a global model | plateau 0.6-0.8 after 3-4 years; just over 0.4 off Iceland after 20 | S, [He & Tyka 2023](https://bg.copernicus.org/articles/20/27/2023/) |
| Loss to runaway CaCO3 precipitation | efficiency can fall from ~0.8 to 0.1; stay below aragonite saturation of 5 | S, [Moras 2022](https://bg.copernicus.org/articles/19/3537/2022/bg-19-3537-2022.pdf) |
| Mesocosm check | +1,080 umol/L dose ended at about -330; +120 dose kept +110 | S, abstract via PubMed, [Varliero 2026](https://doi.org/10.1021/acsestwater.6c00342) |
| Additionality | added alkalinity can suppress natural alkalinity release from beach sand | S, [Bach 2024](https://bg.copernicus.org/articles/21/261/2024/bg-21-261-2024.pdf) |

Costs below use 0.85, so they are optimistic. At 0.65 gross costs rise by 30 % for every material, and the 61 kt threshold becomes about 80 kt. (The efficiency multiplies the net air-sea exchange, *after* subtracting carbon the material carries; see [`carbonate/`](carbonate/README.md).) We found no measured uptake efficiency from a 2024-2026 field trial; the [Gulf of Maine trial's preliminary release](https://www.whoi.edu/press-room/news-release/oae-prelim) gives none [S].
Storage as dissolved bicarbonate is durability class A.

### The ocean as contactor

A 50 m mixed layer approaches equilibrium with an e-folding time of about 180 days, and removing 1 Mt/y at a 1 uatm pCO2 deficit spreads the uptake over about 490,000 km² (transfer coefficient [U], wind [A]; [D]). So verification must measure the *dose* and model the *uptake*; He and Tyka say "by measurement alone" will not separate projects. Verification is then mostly a fixed cost per site, which penalizes small sites.

## Routes

| Route | $ per net t | Evidence | Why it stops there |
|---|---|---|---|
| Ocean liming, new kilns with capture | 72-159 (2013 USD; ~99-219 today, A) | S, model, [Renforth 2013](https://ora.ox.ac.uk/objects/uuid:ffe2032e-0339-473c-9949-1254a31f005a/files/m447d4a9a18ac8a293168ccd65043dd70) | energy 37 % and fixed cost 33 % of operating cost; ship hire only $3-4 |
| Bought quicklime, no kiln capture | 800-2,480 | D | net factor 0.08-0.24 |
| Bought caustic soda, average power | none: net emitter | D | 1.25 t CO2 emitted per t NaOH [S] against 0.93 taken up |
| Planetary, existing cooling-water outfall | 272 | S, contract price, [Frontier](https://frontierclimate.com/writing/planetary) | true cost undisclosed; buyer quotes $50-160 for ocean alkalinity as a whole field |
| CarbonRun, river limestone | 458 | S, contract price, [Frontier](https://frontierclimate.com/portfolio/carbonrun) | company long-run aim: below US$69 |
| CREW, limestone into wastewater tanks | 448 | S, contract price, [Frontier](https://frontierclimate.com/portfolio/crew) | CO2 comes from treatment microbes, not ambient air; buyer sees a path below $100 |
| Mine waste in seawater, then captured CO2 | 266 | S, model abstract, [ORNL](https://www.ornl.gov/publications/mining-waste-driven-carbon-capture-via-ocean-alkalinity-enhancement/) | needs separately captured CO2 |
| River dosing, 149 large rivers | 123-208 mean; 72 for one Swedish river | S, model preprint, [Vienne et al.](https://janeway.cdrxiv.org/repository/object/539/download/642/) | haulage; labor excluded |
| Electrochemical ocean capture | aims below 100 | developer claim | 660 kWh/t in simulated seawater, lab [S]; at $5/t that needs free equipment and power under $7.6/MWh |
| Coastal olivine | above 20 | D, floor | $20 is quarry-gate stone at the average crushed-stone price; grinding and shipping are extra |
| Natural soda ash | 720-890; 995-1,354 at 80 % realized | D, assumed production emissions | the mineral already carries carbon |
| Steel slag, coastal mill, free | 7-31 | D on A | grinding and handling |
| Limestone fines, free, riverside | 10-67 | D on A | 3.6-4.7 t handled per t CO2 |
| Alkaline effluent, 48 kt/y | 6-25 | D on A | fixed cost and site size |

**Olivine.** Grains of 10 um emit about 51 kg CO2/t over their life cycle, but 1,000 um grains need 5 years just to become carbon negative ([Foteinis 2023](https://doi.org/10.1021/acs.est.2c08633), abstract). An increase of alkalinity in the water column in the field has [not yet been shown](https://bg.copernicus.org/articles/23/8421/2026/bg-23-8421-2026.pdf) [S].

**Accelerated limestone weathering is not air removal.** Its $3-4/t ([Rau 2006](https://groups.google.com/group/CarbonDioxideRemoval/attach/917545cf41f48/Rau_et%20al%202006%20copy.pdf?part=0.1)) is for flue gas, because surface seawater is already saturated with calcite.

**Soda lakes and trona.** Water in balance with air already holds 0.57-0.72 mol carbon per equivalent, so draining it to the sea gains only 1.6 kg CO2 per tonne of brine at 155 meq/kg [D, approximate]. For trona we derive 0.11 t/t. [Campbell 2026](https://eartharxiv.org/repository/view/12053/) gives 0.156, but its own soda and bicarbonate values sum to 0.119 [S, D].

## Top three candidates

**1. Large alkaline effluents now neutralized with mineral acid.** The alkalinity is already dissolved, so there is nothing to mine, grind or haul. Acid destroys it; letting air, river or seawater CO2 neutralize it keeps it. A recent paper puts the global potential at [11-32 Mt CO2/y](https://groups.google.com/g/CarbonDioxideRemoval/c/aVs5Ig1jMe0) (abstract only [S]). It counts as air removal only if the CO2 comes from air or biomass.

- Cost is nearly all fixed: $0.29-1.13 million/y in our two cases [A]. Hence $307-1,187/t at 1 kt/y, $15-59 at 20 kt/y and $5 only at 61-237 kt/y.
- **No real site found.** A [Hereon press release](https://renewable-carbon.eu/news/neutralizing-co2-at-a-grand-scale/) says steel and cement wastewaters are acid-neutralized today but names no plant [S]. Alumina-refinery residue liquor, listed here earlier, does not qualify: the [12.2 kg CO2 per tonne of residue](https://icsoba.org/assets/files/publications/2025/Papers/BR01%20-%20Bauxite%20Residue%20CO2%20Mineral%20Sequestration%20Assessment.pdf) is the dissolved part of *flue-gas* carbonation, not a stream neutralized with mineral acid; the liquor must be re-causticized or disposed of, and the authors find that whole process needs at least $700/t CO2 to break even [S].
- **Assumed, with no source (low case):** $1.0 million capital, 4 % O&M, $50k labor, $100k verification, 10 % overhead, net factor 0.95, a free tie-in with no metals treatment or pumping. The site must also use about 81 kt/y of sulfuric acid, or equivalent, only for this neutralization [D]. A [river preprint](https://janeway.cdrxiv.org/repository/object/539/download/642/) assumes $800/y for sensor hardware alone [S]; that would lower the threshold to 38 kt but is not a full verification budget.
- Limits: US treatment-plant effluent must normally stay within pH 6-9 [S], and other permits are often similar. Diluting 50 kt/y safely takes about 138 m³/s of seawater [D]. A purpose-built air pond costs $51/t or more [D on A], so existing water must do the contacting, and dilution downstream does not satisfy a limit that applies at the outfall. If the dilution water has to be pumped 2-5 m, to a rise of 300-500 umol/kg, electricity alone is $24-99/t [D on A], so the flow must already exist.
- **Decisive unknown:** what happens to the acid no longer used. If it is a by-product that must then be neutralized with limestone, the net factor falls from about 1 to 0.41 [D].
- **Settling measurement:** one year of flow, titrated alkalinity and acid purchases at the ten largest coastal dischargers.
- *Avoided-cost column, not in the headline:* acid savings of about $132/t CO2 at $100/t acid [A]. If real, the change pays for itself, which weakens any additionality claim.

**2. Steel slag at coastal mills.** Steel slags could take up about 0.4 t CO2/t, or 100 Mt/y if all were used ([Moras 2024](https://www.frontiersin.org/journals/climate/articles/10.3389/fclim.2024.1396487/pdf), lab, full equilibration assumed [S]). Some slag sells for "a few cents" per ton [S, [USGS](https://pubs.usgs.gov/periodicals/mcs2025/mcs2025-iron-steel-slag.pdf)], but the US average across all slag types is $40 (2025).

The 0.4 t/t was measured on **ring-milled** slag (mostly 50-200 um) dosed below 45 mg per kg of seawater. At that dose a tonne of CO2 needs about 63,000 m3 of contact water, $29/t to pump 2 m [D]. The $7-31 leaves this out, along with mill capital; its grinding, handling and fixed-cost inputs are assumed.

- **Decisive unknown:** alkalinity released by *unground* fines in flowing seawater, net of the carbonation that would happen in the heap anyway.
- **Settling measurement:** a flow-through column test on as-produced fines below 1 mm, with paired aged-heap samples and trace metals.

**3. Limestone fines beside an undersaturated river.** This is the only solid route with no kiln and little or no grinding. The $10 end assumes the fines are free, 90 % dissolve and capital is $1 million, none sourced; buying them at $18.5/t adds about $71/t [D].

- **Decisive unknown:** the fraction that dissolves before settling, and how much later re-precipitates.
- **Settling measurement:** paired upstream and downstream alkalinity and calcium flux during metered dosing of real quarry fines.
- A 50 kt/y site needs about 70 m³/s of river [D from S].

**Kiln dust** ranks lower: [at most 8.7 Mt/y (lime) and 25 Mt/y (cement)](https://bg.copernicus.org/articles/23/399/2026/bg-23-399-2026.pdf) [S], and a 20 km truck trip costs about $24 per net tonne. **Wastewater plants** could host limestone dosing, but all treated effluent worldwide would support only about 29 Mt/y [S, Vienne], and quarry-gate limestone alone costs $61 per gross tonne [D].

## Law

The London Protocol defines dumping as disposal "from vessels, aircraft, platforms or other man-made structures at sea" ([Article 1](https://www.epa.gov/sites/default/files/2015-10/documents/lpamended2006.pdf)) [S]. It excludes "placement of matter for a purpose other than the mere disposal thereof", if not contrary to the Protocol's aims. On our reading, shore outfalls and rivers fall under national discharge permits, while ship spreading and barged slag or dust raise a Protocol question. Its 2013 geoengineering amendment is [not in force](https://opiniojuris.org/2026/11/19/what-the-london-convention-and-protocols-new-assessment-frameworks-mean-for-marine-geoengineering-governance/) and does not list alkalinity addition; a non-binding research framework was adopted in 2026 [S]. Not legal advice.

## Check on the coordinator's numbers

Confirmed: about 1.0 t Ca(OH)2 per tonne CO2 (0.99), and olivine near 1 t/t as a ceiling. Quicklime is not $100-150/t: the US average is [$260/t in 2025](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-lime.pdf) (2024 revised to $261) [S].

## Largest uncertainties

- Capital, labor and verification costs are assumptions.
- The size distribution of alkaline discharges is unknown, and it decides candidate 1.
- Could not open: NASEM 2022 cost tables, Kowalczyk 2024, Tyka 2022, Wanninkhof 2014, Renforth & Henderson 2017 and the full effluent paper. Ebb Carbon and Equatic costs were not found. Hartmann 2023 gives no cost estimate.

Files: [`waters.py`](waters.py) prints every derived number and writes [`ledger.csv`](ledger.csv) and [`sources.csv`](sources.csv).

## Carbonate accounting reconciled (31 Dec 2026)

A check found that this note and the [hybrids note](../hybrids/README.md) treated realized uptake differently. The hybrids rule is right, and "more for carbonates" is withdrawn. No row had used the wrong rule. Derivation and script: [`carbonate/`](carbonate/README.md).

## Independent check (31 Dec 2026, second AI session)

**Checked.** Script rerun; tonnages, calcination CO2 and heat, and the acid/base floor recomputed before reading it (within 3 %). Re-opened: He & Tyka, four USGS price sheets, both Frontier contracts, Scotiabank, the alumina paper, Moras 2024, the London Protocol and commentary, Renforth 2013, the river preprint.

**Held.** No demonstrated pass; the 0.6-0.8 plateau; contract prices $458 and $272; the 0.4 t/t slag yield (milled, lab); the fixed-cost arithmetic; Renforth's US$72-159.

**Corrected** (USGS values were superseded or revised).

- Quicklime $190 to $260/t: $143 to $196 per gross t; $585-1,810 to $800-2,480 per net t.
- Stone $17.5 to $18.5/t: limestone $57 to $61, olivine floor $19 to $20.
- Soda ash $220 to $150/t: "above 1,000" to $720-890, with its previously uncomputed emissions (0.08-0.12 t/t) now marked assumed.
- Slag $38 to $40/t.
- "$50-160 at scale": from Planetary-specific to the buyer's field-wide figure.
- Alumina liquor removed as the near-threshold example (the script still prints its 51 kt/y).
- Added pumping, the realized-efficiency threshold, CREW and the ORNL model.

**Below $50/t.** We found no contracted or delivered ocean, river or outfall alkalinity price below $50. Lower figures we saw are point-source processes or forecasts; a search summary attributes $20-100/t to Renforth & Henderson 2017, whose text returned 403 [U].

**Not checked.** NASEM 2022 (bot check), the effluent paper and other table sources.

**Conclusion unchanged, but weaker for the conditional pass:** it now also requires existing dilution flow and has no named candidate.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Alkaline wastewater is rebuilt at higher figures (these replace the $6-25 and $8-31 above, and the three effluent bullets below).** Worst / central / best per net tonne: 290 / 68 / 31 at 20,000 t CO2 a year, 189 / 19 / 10 at 100,000 and 163 / 6.4 / 3.6 at 500,000 ([effluent rebuild](../replication/effluent/README.md)). Monitoring, a usable registry fee and closure had been too low or left out.
- **What $5 now needs.** A single site of about 281,000 t a year on best values with Puro's fee (117,000 with no fee; 500,000 with Isometric's), or 701,000 on central values (424,000 with no fee), and consent to discharge un-neutralized water. That replaces 61,000 / 180,000 / 320,000. No documented stream exceeds 50,000 t. The one real works found, Rosignano, is 15,000-24,000 t a year at $27-87, not 19,000-26,000 at $17-69, and may be far smaller.
- **Limestone fines in a river.** The $10-67 with free fines is not all-in: it omits milling, the registry fee, ecology, permits, stone purity, strong acid and river losses. Rebuilt: a net source on unfavorable inputs, no honest central figure (about $470-810), and $25-43 on favorable ones ([river-fines rebuild](../replication/riverfines/README.md)). Most of the effect is CO2 kept from leaving the river. "Little or no grinding" is not supported for screenings in large rivers. The counting rule stands.
- **Shore slag.** It is now about $130 central and $33 favorable, with no net removal shown on the documented share ([slag reconciliation](../replication/reconcile_slag/README.md)). That replaces the $132, $34 and $12 below. Ground slag in a power-station or steelworks outfall is now rebuilt at about $168 central (range 122-332; $191 with the time charge) and $39 favorable (33-83; $44), not $86 and $32 ([cooling-water variant](../replication/reconcile_slag/README.md#the-cooling-water-variant)).
- **Registry fee.** The alkaline-effluent cases include $100,000-300,000 a year for verification and no registry fee. Published fees are about $4.5 (Puro) or $6 (Isometric) per tonne at 100 kt/y, falling to $1.0 or $3.0 at 1 Mt/y ([verification](../evidence/verification/README.md)). At 48 kt/y the cost goes from $6-25 to at least $11-30 [D].
- **The conditional pass.** The $5 threshold in the low case rises from 61 kt/y to about 180 kt/y with Puro and 320 kt/y with Isometric, or 220 and 400 at 80 % realized uptake [D; fees between published tiers interpolated, A]. Isometric's fee includes the verifier, so its figures may double count part of the $100,000. No site of even 61 kt/y was found.
- **A real effluent site.** The [effluent screen](../evidence/effluents/README.md) names one: the soda ash works at Rosignano, Italy, which neutralizes excess lime with acid. It is worth about 19-26 kt CO2/y (at most 41) at $17-69 with a registry fee. That is too small for $5. Gardanne (8-10.6 kt/y) already chose CO2 injection. No full records screen was possible, so larger sites are not excluded.
- **Slag at a coastal mill.** The $7-31 (or $9-40) case is superseded. With published seawater evidence, grinding and the haul charged, the figures are now those in the shore-slag bullet above.
- (1 Jan 2027 session) **Expected cost at real sites.** Rosignano is expected to cost $497 per net tonne ($27 only at best with consent), for about 760 expected net t a year; no documented site passes $20 ([site note](../effluent_sites/README.md)).
- (1 Jan 2027 session) A $20 expected cost needs about 374,000 net t a year at one works at the judged consent odds; the largest documented stream is worth 32,200 net t ([site note](../effluent_sites/README.md)).
- (1 Jan 2027 session) **Size of a passing wastewater works, one conversion.** The sizes quoted for $20 are on three bases: 905,000 t CO2-eq a year of alkali destroyed, about 602,000 net-equivalent, and about 356,000 net at full grant (374,000 in the site note). The search for such a works has been done: the largest documented is 48,400 t CO2-eq and no sector reaches it, which makes it very unlikely, not proven absent ([size of the alkali resource](../alkali_bound/README.md)). *Corrected, 1 January 2027:* 905,000 t is at the earlier consent odds; at the settled odds an expected $20 needs about 1.06 million t CO2-eq a year (0.90-1.8 million; [consent note](../consent_e20/README.md)).
- (1 Jan 2027 session) **Consent odds settled; wastewater figures moved.** Rosignano is now about $605 per expected net tonne (500-1,130), about 400-410 t a year, not $497 and 760. An expected $20 needs about 1.06 million t CO2-eq a year of alkali at one works (0.90-1.8 million), not 905,000; paper works of 100,000 and 200,000 t a year come to $101 and $56 ([consent note](../consent_e20/README.md)).
