# How cheap can MRV get for in-place CO2 storage?

AI desk study, 31 December 2026, 2025 USD. No measurement, no expert review. `python3 mrv.py` rebuilds the model numbers and every CSV except `sources.csv`. Tags: [S] read in an opened source, [D] derived, [A] assumed, [U] unverified.

## Findings

0. **At published durable-registry prices, MRV takes most or all of the $5.** Isometric charges [$3 per tonne at 500 kt/y and above, $6 at 100 kt/y and up to $30 below 5 kt/y, including the verification body](https://isometric.com/pricing) [S]. With it, the base cases are $4.2-5.7 per tonne at 1 Mt/y [D]. [Puro](https://puro.earth/fees) charges EUR 0.90 at about 1 Mt/y and EUR 4.00 at 100 kt/y, before the auditor [S]; base cases become $2.4-3.9 at 1 Mt/y [D]. Results below that use $0.23 (Verra's levy, auditor extra) assume a fee that neither of these two registries offers.
1. **Sampling theory does not forbid sub-$1 monitoring, reporting and verification (MRV), but existing methods do not get there at 1 Mt/y in the base cases.** With a $0.23 registry levy and an own-costed audit, the model gives $1.5-3.0 per tonne stored [D]. The one borderline exception is a single 1 Mt/y metered reactor site, at $0.98 [D]. Favorable assumptions at 10 Mt/y give $0.26-0.91 [D]. Nobody has shown that floor in practice.
2. **MRV cost is mostly fixed cost divided by tonnes.** Auditor and data staff of about $0.49M a year [A hours; S engineer wage; the $173/h used for auditors is a CARB recordkeeping rate, so A] are $494/t at 1 kt/y, $4.9/t at 100 kt/y and $0.49/t at 1 Mt/y [D].
3. **Random soil or tailings noise averages out across a large project; bias does not.** If an estimate has a 20% systematic error, crediting at the 5th percentile costs $1.64 of the $5 regardless of sample count [D].
4. **The most robust route is a metered stream**, a closed reactor. One 1 Mt/y site gives $0.98; four 250 kt/y sites give $1.51 [D].
5. **MRV below $1 is structurally out of reach for small sites, for thin signals measured yearly, and where a tight confidence interval is required in every field.**

## What is counted

At a $5 all-in target an uncredited tonne also costs $5, so per tonne truly stored:

`claim = (program + sites + area records + samples)/tonnes + registry fee + $5 x z x sqrt(u² + s²/N) + delay`

`delay` is the value lost at 7.5%/y when tonnes are credited only every T years: zero for yearly, $0.65 for T = 5 [D].

- `s`: relative error contributed by one sample. `N`: samples in the pooled project.
- `u`: error that does not average out (bulk density, baseline, downstream loss, ocean model).
- `z`: the crediting rule. Isometric issues weathering credits at the [30th percentile, or the 40th if an optional validation passes](https://registry.isometric.com/protocol/enhanced-weathering-agriculture) [S], so z = 0.52 or 0.25.

Without `u`, the best sample number gives a sampling claim of `3 (c/Q)^(1/3) (5zs/2)^(2/3)`, where c is dollars per sample and Q is tonnes. It falls only with the cube root of project size. Divide by the route's net factor to get net tonnes.

## Results ($ per tonne stored)

| Setting | Today, documented | Existing methods, 1 Mt/y | Floor, 10 Mt/y | Floor drops below $1 at | Below $0.50 at |
|---|---|---|---|---|---|
| Tailings surface | 21-42 (mineralisation survey) | 3.01 | 0.55 [U inputs] | 0.63 Mt/y | not reached |
| Slag or waste heap | no figure found | 1.77 | 0.27 | 0.45 | 1.5 |
| Cropland rock | 55-270 | 2.71 | 0.91 | 2.5 | not reached |
| Closed reactor, metered | no figure found | 1.51 | 0.26 | 0.46 | 0.98 |
| Ocean outfall, metered dose | no usable figure | 2.42 | 0.36 | 0.74 | 2.8 |
| Geologic, reference | 2.6-83 | | | | |

"Today" comes from the [ancillary note](../ancillary/README.md) [S, survey]; the rest is [D]. With the base site sizes (250 kt/y per metered site), the "existing methods" case stays above $1 at every scale up to 100 Mt/y. The floor case assumes lean staff, a $0.05 fee instead of $0.23, cheap assays, small bias and the 40th percentile [A]. The cropland floor remeasures every 5 years and carries the delay cost. All scales are for one program under one audit.

### What each setting is limited by

- **Tailings.** Undisturbed Cassiar tailings took up 0.17 g C/m²/day, reworked tailings 0.64 over ten days ([abstract](https://goldschmidtabstracts.info/2022/9647.pdf)) [S]. Held all year that is 8.6 t CO2/ha [D]. A 16.6 km² facility [U] then yields 14 kt/y, so 1 Mt/y needs 71 sites, and $25,000 a site [A] is already $1.8/t. X-ray diffraction alone is unsafe: at [Woodsreef](https://openresearch-repository.anu.edu.au/items/6d157fe6-0f7d-4cef-80c3-c0787ba05f0a) it missed amorphous carbonate and understated CO2 nearly fourfold [S].
- **Slag.** Consett averages [0.42% carbon](https://eprints.whiterose.ac.uk/id/eprint/148854/16/acs.est.9b01265.pdf), with capacity used ranging 0-12.1% [S]. That implies a coefficient of variation of about 0.8 and at most 1.5 for accumulated uptake [D]. The model's per-sample error for a yearly *change* (1.2, doubled for the control) is an assumption [A]. Drilling at $150 a sample is [A].
- **Cropland.** Soil calcium varies with a log standard deviation of [0.36-0.58 within fields](https://reinhard.gatech.edu/uploads/5/4/1/0/54106417/suhrhoff_es_t_2025.pdf) [S]. With 0.3 mol/kg of Ca+Mg [A], that is about 31 t CO2/ha of background noise against a yearly signal of 0.5-5 t [D]. Repeat sampling at the same points is assumed to cut the noise in the change to half that one-sample value [A, the favorable of two scenarios in the source]. With independent resampling the cropland case is $3.98, not $2.71 [D]. Tailings are modeled without pairing; pairing would lower $3.01 only to $2.91 [D].
- **Reactor.** Isometric's closed-system module wants balances to agree within [3 standard deviations or 5%](https://registry.isometric.com/module/enhanced-weathering-closed-engineered-systems/1.0) [S]. I assume 3% bias and $176,000 a site per year [A].
- **Ocean outfall.** The dose is easy to meter. The uptake is not: two ocean models differ by about [10-20%, up to 50% in the first seven years](https://egusphere.copernicus.org/preprints/2025/egusphere-2025-3713/egusphere-2025-3713.pdf), then converge [S].

## Two crediting rules

For cropland at 2 t/ha/y and 1 Mt/y, measured yearly:

| Rule | Samples | $ per tonne |
|---|---|---|
| ±10% at 95% confidence, once for the whole project | 93,000 | 20 |
| Pay for the lower bound, best N, 30th percentile | about 1,900 | 1.35 including forfeited tonnes |

(Sampling cost and discount only.) The second is cheap because it accepts a poor estimate: about ±36% at one standard error. Crediting at the 30th percentile also over-credits in roughly 30% of projects by design (26% in my simulation). Cheap MRV here means honest averages across many projects, not certainty about one. At the 5th percentile the cropland total rises from $2.71 to $4.70.

## Where $20-270 comes from

- **Fixed cost over few tonnes:** see finding 2. This is immaturity.
- **Dense sampling:** Isometric's recommended three-plot density is about 1,000 samples per round on 1,000 ha [S]. Two rounds cost $109/t at 2 t/ha/y, and $66/t at 10,000 ha [D]. The densities are recommendations; the number needed is project-specific. This is mostly protocol caution.
- **Small signal over noisy ground:** physics, but it eases with time and pooling.
- **Registry certification fees:** $8 at 50-75 kt/y for weathering, mineralization and marine pathways [S]. This is a price, not a measurement cost.
- **Research-grade methods:** eddy covariance across every km² of tailings costs about $26/t [D].

Check: my cost structure rebuilds a published 250-field soil-carbon project at $398,000 against the authors' ["about $400 000"](https://iopscience.iop.org/article/10.1088/1748-9326/ada16c). That project is $15.6 per credited tonne; their large-project optimum of $3/ha/y is about $2.7/t [D].

## Measure the input, not the output

| Protocol | Position |
|---|---|
| Isometric ocean | [Continuous dose metering](https://registry.isometric.com/protocol/ocean-alkalinity-enhancement/1.0) plus an ocean model; [total uncertainty subtracted from the mean](https://isometric.com/writing-articles/quantifying-the-worlds-first-oae-credits) [S] |
| Isometric weathering | Control and treatment plots, one set per 2,000 ha, each 1-2.5% of area [S] |
| Isometric tailings | [Solid carbon and gas flux both required](https://registry.isometric.com/protocol/open-system-ex-situ-mineralization/1.0) [S] |
| Puro 2025 | [Uncertainty discount](https://puro.earth/our-blog/353-puro-earth-launches-enhanced-rock-weathering-methodology-update) exists; size not found |
| Cascade Climate | Control plot and statistical uncertainty; only the announcement was read |
| CarbonPlan confidence (1-5) | [Weathering 3](https://carbonplan.org/research/cdr-verification/enhanced-weathering/1.2), [electrochemical ocean 3](https://carbonplan.org/research/cdr-verification/ocean-alkalinity-enhancement-electrochemical), [mineral ocean 1-3](https://carbonplan.org/research/cdr-verification/ocean-alkalinity-enhancement-mineral) [S] |

## Mature analogs

| Analog | $ or GBP per tonne |
|---|---|
| UK emissions trading, all compliance administration, 2009 ([report](https://assets.publishing.service.gov.uk/media/5a79c11fed915d042206ac92/895-cost-euets-uk-operators-compliance.PDF)) | GBP 0.07 average, 0.04 large emitters, over 1 small emitters [S] |
| Geologic storage monitoring (IPCC 2005) | 0.1-0.3 per tonne injected [U, search result only; page returned 403] |
| Geologic storage MRV, survey | 2.6-83 [S] |
| Soil carbon measurement (project above) | 2.7-15.6 [D] |
| Forest carbon verification | no per-tonne figure found |

The model's $1.1-2.4 at 1 Mt/y for everything except fee and forfeited tonnes is plausible beside these, since emissions reporting meters fuel, a much easier quantity. No analog shows removal MRV below $0.5.

Metering removes `s` but leaves `u`. The forfeited value is:

| Systematic error | 40th pct | 30th | 16th | 5th |
|---|---|---|---|---|
| 5% | $0.06 | 0.13 | 0.25 | 0.41 |
| 10% | 0.13 | 0.26 | 0.50 | 0.82 |
| 20% | 0.25 | 0.52 | 1.00 | 1.64 |
| 50% | 0.63 | 1.31 | 2.50 | 4.11 |

For sub-$1 MRV, protocols would have to accept: one pooled estimate per program; a shared, publicly validated efficiency factor in place of project-specific modeling; multi-year measurement intervals; automated records with one audit a year; and fees well below $0.23, more than ten times below Isometric's $3.

## Conditions

- **Below $1:** only with a registry fee near $0.05, which is not a published price. Then roughly 0.45-0.75 Mt/y in one program (cropland 2.5 Mt/y), lean staff, bias of 10% or less, 30th-40th percentile crediting, and either a metered site near 1 Mt/y or a multi-year signal of 10 t/ha or more.
- **Below $0.50:** about 1-3 Mt/y with all of that and a near-zero registry fee. The Verra levy alone takes $0.23. Up to 10 Mt/y, Isometric's fee rules out both; Puro's rules out $0.50 and allows $1 only near 10 Mt/y under floor assumptions (about $0.7-1.0, cropland $1.4) [D].
- **Not reachable:** any site or program below about 100 kt/y (at least $2.8 even in the floor case, given its assumed $247k lean staff; published fees there are higher still); ±10% proven in each 2,000 ha unit (250 times the pooled sampling cost); cropland at 0.5 t/ha/y measured yearly ($3.4 for sampling alone at 1 Mt/y); passive tailings on many small sites.

## Most valuable levers

| Lever | Effect, $ per tonne |
|---|---|
| Pool the project and pay for the lower bound instead of a fixed plot density | cropland sampling 66 to 1.35 |
| Put more tonnes behind each meter and audit | reactor site 100 kt/y to 1 Mt/y: 2.57 to 0.98; tailings site 14 to 40 kt/y: 3.01 to 1.78 |
| Remeasure every 5 years instead of yearly | cropland total 2.71 to 2.52 after $0.65 of delay cost |

Cutting ocean-model error from 15% to 3% saves $0.31.

## Limits

- The largest unknowns are the fee and the assumed audit hours, site cost and systematic error. Doubling program staff adds $0.5-0.9/t at 1 Mt/y; doubling tailings site cost adds $1.8 (`sensitivity.csv`).
- Some assay prices are university internal rates; the Saskatchewan currency is probably Canadian and is not converted.
- The tailings floor uses Mount Keith's area and 39,800 t/y, neither read in an opened source.
- Tailings, slag and cropland include an equal control arm, which doubles the error per sample. Samples are treated as independent. Delay within a yearly cycle is not counted (6-12 months would add $0.18-0.35).
- Quantitative XRD ($240 a sample) and hyperspectral scenes ($2,000 per 25 km²) were seen only in search excerpts [U] and are not used.
- Not opened: Wilson 2014 full text, Reershemius 2023, Clarkson 2024, Kantola 2023, Derry, Ho 2023, Fennel 2023.

## Independent check (31 Dec 2026, second AI session)

An AI check, not expert review.

**Held.** The script reproduces the CSVs. N = (zs/e)^2, the optimum (5zsT/2c)^(2/3), its cost and pooling (cube-root gain) were derived separately; the script's optimum equals the derivative root in two cases (2065.4 and 1887.0 samples). Reopened and matching: Suhrhoff's sigmas and paired scenario; Isometric percentiles, sampling example and 0% weathering buffer; Cassiar; Consett; ocean-model spread; Potash project cost; Verra levy; Colorado State, Montana and CARB figures.

**Corrected.**

- Registry fee $0.23 or $0.05 only -> Isometric and Puro schedules added (`registry_fees.csv`, new ledger rows). Base cases at 1 Mt/y $1.5-3.0 -> $4.2-5.7 with Isometric.
- Delay cost omitted -> included. Cropland floor $0.26 -> 0.91; below $1 from 0.35 -> 2.5 Mt/y; below $0.50 from 1.1 Mt/y -> not reached; 5-year saving $0.84 -> 0.19.
- Discount could exceed the whole tonne -> capped (cropland at 1 kt/y $508 -> 506).
- $173/h "audit wage" [S] -> recordkeeping rate, assumed.

**Assumed, no source.** Auditor hours (600; lean 300) and data staff (2; 1 engineers); site costs ($25,000; $15,000; reactor $100,000 sensors, one technician, 700 analyses; ocean +$50,000 a site, +$400,000 a program); area records; drilling $150; systematic errors u (1-20%); tailings CV, depth, density; slag per-sample error; 20 cores a field.

**Possibly too pessimistic.** Each yearly round pays a fresh before-and-after pair though one round can serve two years; multi-year totals have smaller relative error; large suppliers may negotiate below list fees.

**Not costed or checked.** Laboratory duplicates and blanks (perhaps +10% on the small sampling line); buffer pool outside weathering (2% would be $0.10); liability; other Isometric protocol clauses; a forest-carbon per-tonne cost; the monitoring share of [NETL's $4-10 (2011) storage cost](https://netl.doe.gov/sites/default/files/event-proceedings/2013/carbon%20storage/1-25-Grant_CO2-Cost-Model-Results_MVA-v1.pdf).

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged. The [verification note](../evidence/verification/README.md) confirms the fee schedules and does not change the base cases.

- **Rebuilt by a second model.** In-place monitoring with registry fees comes to $2.4-6.0 per tonne at 1 Mt/y and $8.3-17 at 100,000 t/y ([after-capture rebuild](../replication/ancillary/README.md)), close to this note's $2.4-5.7 and $11-17. The agreement is partly built in, because both use the same fee schedules. At 100,000 t/y it takes monitoring and the registry fee together to exceed $5; monitoring alone can be $3.5.
- **Geologic monitoring.** The $0.1-0.3 per tonne [U] analog is low. Commercial projects of about 1 Mt/y report $1-4 per tonne for monitoring alone.
- **Audit cost.** The assumed 600 auditor hours are about $0.10 per tonne at 1 Mt/y, roughly ten times the average EU verifier fee for metered combustion. The audit line is unlikely to be too low.
- **"Below $0.50 needs a near-zero fee"** holds for today's durable registries. It is too strong as a general limit for metered streams: the largest EU emitters pay EUR 0.1-0.4 for all monitoring, reporting and verification.
