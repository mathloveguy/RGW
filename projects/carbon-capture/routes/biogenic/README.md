# Storing near-pure biogenic CO2: the cheap durable benchmark

> **1 January 2027, later finding:** ethanol CO2 figures here are out of date. $48 for Red Trail, the $65 typical case and the $17.5 floor left out costs; the expected cost is about $75 (67-85) at the best documented plant, none at $20 ([hub study](../hub_e20/README.md); [plant note](../biogenic_e20/README.md)). Details are in dated lines at the end of this note.

AI desk study, 31 December 2026. Costs are 2025 USD (US GDP deflator, World Bank, as in [../ancillary](../ancillary/README.md)). `python3 biogenic.py` rebuilds the stack, `ledger.csv` and `sources.csv`. No expert review, no measurement. This is **not direct air capture**: plants do the contacting. Tags: [S] read in an opened source, [D] derived, [A] assumed, [U] unverified or search snippet only.

## Findings

| Case | $ per gross t | Net factor | $ per net t | times $5 | Tag |
|---|---|---|---|---|---|
| Composite floor: 1 Mt/y, $0.03/kWh, storage on site, lowest current storage | 16.2 | 0.93 | **17.5** | 3.5 | D |
| Single 150,000 t/y plant and well, 2018 design estimate | 29.1 | 0.93 | **31** | 6.2 | D |
| NPC low capture cost, storage priced at a 4.3 Mt/y hub | 37.4 | 0.93 | **40** | 8.0 | D |
| Typical ethanol plant, own 100 km line | 56.6 | 0.87 | **65** | 13 | D |
| Red Trail rebuilt from reported spend (central; range) | 41.6 (29-75) | 0.87 | **48 (33-86)** | 7-17 | D, A |
| Summit network, 2022 developer filing (12 Mt/y; 8.8 Mt/y) | 51 / 70 | 0.93 | **55 / 75** | 11-15 | D |
| Danish biogas plant, 50,000 t/y, government model (onshore; offshore storage) | 113 / 137 | 0.90 [U] | **126 / 153** | 25-31 | D |

**Nothing here reaches $5.** No audited all-in cost per tonne from an operating project was found. All rows are models, developer estimates or reconstructions; $17.5 is a composite that no plant has built. Use $17.5 as an optimistic bound and about $45-75 as the working benchmark for real US projects.

The lines behind the table, per gross tonne:

| Line | Low | Typical | Source |
|---|---|---|---|
| Dehydration and compression | 13.9 (1 Mt/y, complete plant) | 30-43 (ethanol-plant scale) | NETL via ../ancillary [D]; NPC, Sanchez [S] |
| Transport | 0 (well on site) | 8.9 (100 km at 0.34 Mt/y); 4.4 at 1 Mt/y | ../ancillary, scaled [D] |
| Storage and monitoring | 2.1 | 6.3-10.3 | ../ancillary (GCCSI, NETL) [S] |
| Registry | 0.23 | 0.85 | ../ancillary [S] |

Not priced: land, decommissioning, remediation.

## Cost evidence

- **[NPC 2019, ch. 2](https://www.energy.gov/sites/default/files/2022-10/CCUS-Chap_2-030521.pdf), Table 2-7** [S]: reference ethanol plant, 150 million gal/y, 342,000 t/y, 85% utilization: capital $6-10, non-energy operating $8-13, energy $11, **total $24-34/t** (20 years, 12% return). Table 2-4: capital $21-36 million. Converted as 2018 dollars [A]: **$30-43**. Transport and storage are extra.
- **[Sanchez et al. 2018, PNAS](https://pure.iiasa.ac.at/id/eprint/15245/1/4875.full.pdf)** [S, model]: 45 Mt/y fermentation CO2 at 216 US refineries; 60% can be compressed and dried "for under $25/tCO2", 90% for less than $32, excluding transport and injection (10% cost of capital, 20 years). Credits of $30, 60, 90, 120 per t would store 6, 30, 39, 43 Mt/y. Treated as 2014 dollars [A]: $33 and $43.
- **Red Trail Energy (North Dakota, injecting since June 2022, now Gevo)**: [Payne Institute](https://payneinstitute.mines.edu/largest-ccs-vcm-credit-issuance-to-date/) [S, secondary]: $39 million for "buildings, equipment, contractor work and research" and 180,000 t captured. The [audit statement](https://my.puro.earth/website/listing/audit_pdf/54) verifies 157,592 credits for 1 June 2022 to 31 July 2023, 14 months [S]. Company filings give $37.1 million incurred by June 2022 [U, search snippet; SEC returned HTTP 403], so $39 million is plausible.
  - *Assumed:* operation and maintenance 3%, tax and insurance 2%, power at $0.06/kWh, and the 7.5% capital charge. Payne's "33.4 MWh" is read as a slip for 33.4 GWh, or 186 kWh/t [A].
  - *Result:* $48 per net tonne at the 180,000 t/y design rate, $53 at the 14-month average. The range $33-86 combines capital charge 5-12.5%, O&M 2-7%, tax 1-2%, power $0.05-0.08 and both tonnages. Only the $17.8 capital line (43% of the gross total) rests on reported spending, and even that needs an assumed charge rate.
- **Single-plant design**: [Dubois and McFarlane 2018](https://www.kgs.ku.edu/PRS/ICKan/2018/Aug/Dubois_Economics_for_Capture_Transport_0726-2018.pdf), case 2: 150,000 t/y with its own permitted well, $19.75 million capital and $1.48 million a year [S]. Red Trail, their real-world example, reported about 40% more capital per annual tonne [D]. No monitoring line is shown, so $31 is a pre-construction estimate, not a demonstrated floor.
- **[Energy Futures Initiative 2023](https://efifoundation.org/wp-content/uploads/sites/3/2023/02/20230212-CCS-Final_Full-copy.pdf)**, Table 1: ethanol $36.20-41.19/t first of a kind, $32.78-36.52 later, at 500,000 t/y, including an assumed $15 for transport and storage [S].
- **ADM Decatur (Illinois)**: pilot 2011-2014 (1 Mt), then a second well from 2017 with **3.8 Mt**, almost 5 Mt in all; paused September 2024 to August 2025 after fluid migration at monitoring wells ([ADM deck](https://www.rite.or.jp/news/events/pdf/1-2_Greenberg.pdf), [statement](https://www.adm.com/globalassets/standalone-pages/carbon-capture-and-storage/adm-statement---8.29.25.pdf)) [S]. Project value $208 million for up to 1 Mt/y ([DOE slides](https://www.netl.doe.gov/sites/default/files/netl-file/Gollakota_Wed12June_Track3_FEW2013.pdf)) [S]. The money bought 2,000 t/day of new capacity tied to an existing 1,000 t/day plant. Capital charge alone at 7.5%: $21/t over the full 1 Mt/y, $29/t over the new capacity, about $41/t at the roughly 0.5 Mt/y delivered [D; 7.4 operating years assumed]. Research spending is included, so this is not a clean cost.
- **Pipelines**: Tallgrass Trailblazer carries ethanol CO2 from Nebraska to Wyoming storage since late 2025, capacity above 10 million tons/y; a May 2026 [open season](https://pgjonline.com/news/2026/may/tallgrass-launches-open-season-for-trailblazer-co2-pipeline) offered tariffs only under confidentiality [S]. No public tariff; the published 10 cents per tonne is a [community royalty](https://www.wri.org/snapshots/community-benefits-snapshot-tallgrass-bold-alliance-co2-pipeline-community-benefits), not a shipping rate [S].
- **Summit** (not built as of 2026 reports [U]): its [2022 filing](https://puc.sd.gov/commission/dockets/HydrocarbonPipeline/2022/HP22-001/SCSIMPACTREPORT.pdf) with South Dakota's regulator covers capture, pipeline and storage: $4.0 billion capital and $262 million a year, including $84 million tax [S]. That is $51/t at 12 Mt/y capacity [U], or $70/t at the 8.8 Mt/y implied by its $414 million of expected 2025 credits [D; statutory rate of $46.96/t U]. Later reports put the cost at $8.9 billion for 18 Mt/y [U].
- **Biogas upgrading**: the [Danish Energy Agency](https://ens.dk/media/386/download) (2024, Table 2) gives DKK 760/t with onshore and 920/t with offshore storage for a 50,000 t/y plant, 7% real, 15 years, 600 km transport by truck and ship offshore [S]. In 2025 dollars: liquefaction and buffer storage $57, transport $30, onshore storage $27 [D; 2024 prices A]. A [Chalmers thesis](https://odr.chalmers.se/bitstreams/6c4f2408-f3e6-4204-b0fa-10c73da722a0/download) models liquefaction alone at EUR 34/t for about 8,000 t/y and EUR 10.50 near 1 Mt/y [S]. Small scale makes this the dearest row.

## Net factor and the accounting dispute

- Sanchez: CO2 abated is 0.93 of CO2 stored across facilities, counting capture and compression energy [S]. Red Trail: 157/180 = 0.87 [D from S]. Both count only the CCS chain.
- Fermentation gives about 2.85 kg CO2 per gallon ([Sanchez Methods](https://pure.iiasa.ac.at/id/eprint/15245/1/4875.full.pdf)), about 35 g/MJ of ethanol [D]. Corn ethanol's intensity before capture is 45 g/MJ without land-use change ([Argonne](https://www.energy.gov/sites/default/files/2022-03/02-beto-gen-1-wksp-wang.pdf)) [S], and about 75 g/MJ from Sanchez's "over 30 g/MJ, a 40% cut" [D].

**Convention 1: storage is the removal.** The boundary starts at the CO2 stream. [Puro's 2024 rule 5.2.8](https://7518557.fs1.hubspotusercontent-na1.net/hubfs/7518557/Geologically_Stored_Carbon_2024_6.pdf) says biomass production and supply emissions are "in the general case fully attributed" to products such as ethanol [S]. Dollars per net tonne then use the 0.87-0.93 factor, as in the table.

**Convention 2: storage lowers the fuel's carbon intensity.** The boundary is the whole fuel chain and the unit is g/MJ. Sanchez counts the tonnes as abatement under fuel standards [S]. The cost per tonne *abated* is the same number, but there is no separate removal: the chain still emits a net 12-42 g/MJ [D].

If all farm and plant emissions are charged to the stored CO2 instead, **the corn chain is not net negative and "$ per net tonne removed" has no finite value** [D]. [Gold Standard's 2025 method](https://globalgoals.goldstandard.org/standards/440_V2.0_CCS_Biomass-Fermentation-with-Carbon-Capture-and-Geologic-Storage.pdf), section 5.2.3, applies this full charge by default to new plants, unless emissions are allocated between products [S]. So the table's figures are valid only under Convention 1.

- The same tonne cannot honestly be both a removal credit and a lower fuel carbon intensity (which earns 45Z and fuel-standard value).

## Scale

- World fuel ethanol was 32,000 million gallons in 2025 ([RFA](https://ethanolrfa.org/markets-and-statistics/annual-ethanol-production)) [S], US 16,494 [S]: about **91 Mt/y** fermentation CO2 worldwide and **47 Mt/y** in the US [D].
- Biogas upgrading adds about **13 Mt/y** [D from an IEA 2025 production figure seen only in search, U; 60:40 methane to CO2].
- About 100 Mt/y in total, well under 1% of global emissions. Only plants near suitable rock or a pipeline can use it.
- Much of this is scattered in plants of 0.1-0.5 Mt/y or less, so the 1 Mt/y floor applies to a small share or needs a gathering network.

## Prices (not costs)

- BECCS removal purchases: mean **$330/t**, range $130-500 ([LSE Grantham, June 2026](https://www.lse.ac.uk/granthaminstitute/wp-content/uploads/2026/06/CDR-prices-and-the-challenge-of-emissions-trading-system-integration.pdf), 21 deals and 1.65 Mt with disclosed prices, of 29 Mt contracted) [S].
- Denmark's 2024 [award](https://ens.dk/en/press/three-new-ccs-projects-have-been-pledged-support-capture-and-store-biogenic-co2) to BioCirc (biogas CO2, 130,700 t/y, 2026-2032): DKK 968.5/t subsidy for capture, transport and storage, about $144 [S; ECB 2024 rates].
- [Stockholm Exergi](https://www.stockholmexergi.se/nyheter/stockholm-exergi-to-build-one-of-the-worlds-largest-facilities-for-removing-carbon-dioxide-from-the-atmosphere/) (flue gas, not pure; operation due 2028): SEK 13 billion for 800,000 t/y [S], a capital charge of about $124/t at 7.5% [D; ECB 2025 rates].

## Why almost-free capture still misses $5

Separation is already done, and what is left still costs $17-75 per net tonne from ethanol and more from small biogas plants. The gas must be dried and compressed to pipeline pressure: $14/t at 1 Mt/y with cheap power, $30-43/t at the size of a real ethanol plant. It must then be injected into a permitted and monitored well ($2-10/t) and registered ($0.2-0.9/t). Without compression the other lines total about $2.5 per net tonne [D]. Air capture that injects pure gas inherits these lines on top of its capture cost.

## Limits

The NPC and Sanchez dollar years are assumed. The floor mixes sources with different scales and finance, and its $0.03 power and 1 Mt/y scale are favorable. The NETL plant cost behind the floor starts at 0.16 MPa; starting from 1 bar adds $0.3 of power and up to about $2 per net tonne with equipment [D]. Red Trail's $39 million is a secondary report of unclear scope. Storage figures assume US onshore geology.

## Independent check (31 Dec 2026, second AI session)

**Checked:** script, README and CSVs agreed at the start. My own stack, built from NETL scaling rather than NPC, gave $18-19 per net tonne at 1 Mt/y on site and capture of about $25 per gross tonne at 0.34 Mt/y with 7.5% finance, against NPC's $30-43 at a 12% return. It used other inputs but was finished after I had seen the script.

**Held:** the $17.5 floor and $40 row as arithmetic; NPC total, scale and return (dollar year is unstated, so 2018 remains assumed); Sanchez $25 and $32 excluding transport and injection, credit volumes and 0.93 (its other scenarios are 7-17% below stored); ADM pause and $208 million; BECCS $330; Danish subsidy; US 47 Mt/y.

**Corrected (old to new):** typical case 60 to 65, because a 1 Mt/y pipeline cost had been applied to 0.34 Mt/y; Red Trail central 42 to 48 and range 36-56 to 33-86, because power was 110 kWh/t and only the capital charge was varied; NPC energy and non-energy labels swapped; world ethanol 31,360 (the 2024 figure) to 32,000; ADM capital charge now also shown per tonne of new capacity ($29); "lowest with a published capture cost" relabelled, since a 2018 design gives $31; biogas "no usable cost study" to $126-153; exchange rates now sourced.

**Conclusion unchanged:** no case comes within a factor of three of $5.

**Not checked:** SEC and Gevo filings (HTTP 403), North Dakota agency files, Psarras 2020, IEAGHG and Drax costs, biogas CO2 tonnage (IEA blocked), Northern Lights tariffs (none public).

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Compression and storage rebuilt.** At 1 Mt/y compression is now $15-19 per tonne stored (floor 12) and storage about $9 (5-12), or $17-33 for the whole chain before registry fees ([after-capture rebuild](../replication/ancillary/README.md)). The $17.5 floor here pairs $13.9 compression with the lowest storage estimate, a very large site, so it is at the optimistic end. It was not recomputed. Nothing here reaches $5 either way.
- **Registry fee.** The floor uses Verra's $0.23. The durable registries charge about $1.0 (Puro, auditor extra) or $3.0 (Isometric) at 1 Mt/y ([verification](../evidence/verification/README.md)). The $17.5 floor becomes about $18.3 or $20.4 per net tonne [D]. The typical case ($65) rises by $1-4, interpolating between fee tiers [D on A]. The conclusion does not change.
- (1 Jan 2027 session) **Ethanol CO2 (not air capture), rebuilt.** Expected about $75 at the best documented plant and $64-81 across deployments, with no documented supply at $50 or less ([plant note](../biogenic_e20/README.md); [blind rebuild](../replication/fermentation/README.md)).
- (1 Jan 2027 session) Out of date here: Red Trail '$48 (33-86)', typical '$65', the '$45-75' working range and the $17.5 composite floor. Added monitoring, post-injection care, assurance, land, decommissioning and remediation and 139,000 net t achieved explain most of the rise; the lowest judged plausible by 2035 is $30-37, with no site.
