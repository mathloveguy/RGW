# Reopening diked salt marsh to the tide

31 December 2026. AI desk work, unchecked: nothing measured, no expert review. This note prices letting the tide back into diked or drained salt marsh, whose mud then sends alkalinity to the sea. **Plain result: it does not reach $5, $10 or $20 a net tonne.** Counting only alkalinity assumed to be backed by buried sulfide, the best case costs about $690 and the central one about $135,000, which means next to no removal. Counting all the export gives $245. In the worst case building emissions exceed 30 years of uptake.

Costs are 2025 US dollars per net tonne of CO2, capital charged at 7.5% a year over 30 years. Tags: [S] read in an opened source, [D] derived in `attempt.py`, [A] assumed.

## What counts as removal

- **Alkalinity export: counted.** It lasts only if the sulfide formed with it stays buried.
- **Soil organic carbon: shown separately, class C.** At restored sites burial rose from 96 to 197 g C/m2/y ([Eagle 2022](https://par.nsf.gov/servlets/purl/10360796)) [S], or 3.7 t CO2/ha/y [D]. Part may be old carbon washed in.
- **Less methane: not counted.** Published factors fall from 8.4-41.6 to 0.46 g C/m2/y when a freshened marsh turns salty, and from 0.64 to 0.46 for a drained one ([Kroeger 2017](https://www.nature.com/articles/s41598-017-12138-4)) [S]. That is avoided emission. Neither case adds methane to charge.

## Gain per hectare

No measured export from a restored marsh against its diked state was found.

Standing marshes export a median of 25 ± 11 mmol/m2/day (6 sites, -2 to 69) ([Reithmaier 2023](https://www.nature.com/articles/s41467-023-44037-w)) [S], 3.2 t CO2/ha/y [D]. A [2026 preprint](https://egusphere.copernicus.org/preprints/2026/egusphere-2026-5782/egusphere-2026-5782.pdf) measured 3.9 [S], 0.5 t [D], from sulfate reduction and aerobic respiration.

**Sulfide-backed share.** None was measured for marsh. The strict cases borrow the mangrove model without carbonate dissolution over the measured mangrove export: 2.3/10.4 (central) and 3.8/10.4 (best) [A]. **Diked baseline.** Not measured: the central case subtracts half the median, the best and worst subtract nothing [A]. Strict gains are 0.36 t/ha/y central and 1.7 best [D]; all export at the upper spread (36 mmol) would be 4.6.

## Cost per hectare

- **Central:** seven British tidal-exchange schemes since 2000 averaged £24,000/ha including land, in 2010 prices ([Environment Agency](https://assets.publishing.service.gov.uk/media/6034ee49d3bf7f265dbbe305/Cost_estimation_for_managed_realignment.pdf)) [S], about $46,800 [D, exchange and inflation A].
- **Best:** a class average, not a culvert or dike project: restorations of all types above 4,238 ha averaged about $6,350-6,925/ha in 2020 dollars ([review](https://www.frontiersin.org/articles/10.3389/fevo.2022.865516/pdf)) [S], about $8,200 now [D].
- **Worst:** Herring River, about $70 million for an estuary of nearly 900 acres ([Fish and Wildlife Service](https://www.fws.gov/story/partners-break-ground-largest-salt-marsh-restoration-east-coast)) [S], $192,000/ha [D].
- **Building emissions:** 2,762 t CO2e at the 250 ha [Steart site](https://doi.org/10.1371/journal.pone.0259033) [S], 11 t/ha [D].

Upkeep is $50-116/ha/y, the upper figure from British marsh management (£51) [S].

## Result

| Case | $/ha | Gain, t/ha/y | $/t | Mt CO2/y |
|---|---:|---:|---:|---:|
| worst | 192,000 | 0.11 | no net removal | 0 |
| central | 46,800 | 0.36 | 135,000 | 0.02 |
| best defensible (strict) | 8,200 | 1.7 | 690 | 0.49 |
| all export counted, carbonate dissolution included | 8,200 | 4.6 | 245 | 1.4 |
| strict plus organic carbon (class C) | 8,200 | 5.4 | 210 | 1.6 |
| PAPER CASE: Nigg Bay breach (£1,500/ha, 2004-05 prices, no land), all export, nothing else charged | 2,900 | 4.6 | 57 | 1.8 |

Thirty years at 7.5%, as in the mangrove note. Working share (50/80/90%), start-up lag (10/5/3 years), building emissions (11/5.9/2 t/ha) and monitoring ($1,000/200/25 per ha a year) are [A]. The central figure is extreme because assumed building emissions use up over four fifths of the small gain.

Tonnages assume all of about 380,000 ha above restrictions on the US Atlantic coast ([Kroeger 2017](https://www.nature.com/articles/s41598-017-12138-4): "~3,800 km2", opened, extrapolated from 55% of the coast) [S]. Not all of it is diked salt marsh that can be reopened, and the share at each cost is unknown.

**Ceilings.** At the strict best gain, all costs per hectare in present value may total $27 at $5, $93 at $10 and $227 at $20 [D]. Best-case upkeep and monitoring alone take $886.

**Class: unproven.** Bicarbonate in the sea lasts over 1,000 years, but later drainage or erosion of the mud would oxidize the sulfide and cancel it.

**Verification.** At an assumed tide of 1 m3/m2/day, the median export raises alkalinity about 1% above seawater's [D]; a paired diked control is needed.

## What decides it

Cost per hectare against a small gain. A paired budget before and after one reopening, splitting sulfide from carbonate alkalinity, would settle the gain.

## Independent check (31 Dec 2026, second AI session)

- The script reproduced the three CSVs byte for byte before editing; the ledger header matches.
- **Corrected:** the strict cases had counted all export, giving marsh a larger strict gain than mangroves, though marshes export about a third as much. With a borrowed sulfide share: central $6,200 to $135,000; best $245 to $690; organic-carbon $136 to $210; $245 kept as not strict. Ceilings $75/$264/$640 to $27/$93/$227.
- Reopened and confirmed: marsh export, preprint, Herring River, the £24,000 average, Nigg Bay, the review's size class, area. Methane is neither credited nor charged. Other sources not reopened.
- The share is assumed, so strict figures show order of magnitude only.

**For the summary:** Reopening diked salt marsh reaches neither $5 nor $20 a tonne: about $690 at best on sulfide-backed alkalinity (class unproven), $245 counting all export, with no gain measured against a diked marsh.
