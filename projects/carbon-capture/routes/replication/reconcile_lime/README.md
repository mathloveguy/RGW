# Thin-lift carbide lime: reconciling two models

31 December 2026. **AI reconciliation of two AI desk models. No field data, no expert review.** A second AI session checked it (end). Tags: [S] source opened, [N] sibling note, [D] derived in [`reconcile.py`](reconcile.py), [A] assumed. Dollars are per net tonne of CO2; storage class A.

## Findings

1. **Quote these, not $52 / $68 and $5.1** ([`quote.csv`](quote.csv)) [D on A]:

| Case, 5,000 / 25,000 ha | Humid | Arid, unirrigated | Range |
|---|---:|---:|---|
| Documented (surveyed farm pass and cake rates) | 257 / 248 | 322 / 310 | not estimated |
| **Central** | **79 / 82** | **117 / 116** | 35-200 humid, 45-300 arid |
| **Favorable, project moves cake** | **14.5 / 12.7** | **19.9 / 17.5** | 7-34 humid, 9-52 arid |
| Favorable, plant drops cake at field edge | 12.3 / 9.6 | 17.7 / 13.5 | sensitivity |
| Central, lift at least 10 cm instead of 3 | 105 / 108 | 161 / 167 | sensitivity |

2. **The humid central near-agreement hides opposite errors.** The study keeps too much mixing gain and undercharges haulage; the replication starves the unworked layer, then recovers with 52 passes at an unsourced $20.
3. **$5 is not reached if the project pays to move the cake**, even at 40 times the uptake: at least 3.6 t of wet cake per tonne of CO2, at $1.1-1.4 a tonne plus overhead and a $0.75 fee. It would take movement under about $1 a tonne. With delivery and spreading both free, the favorable 25,000 ha humid case is $4.98, but the study's ruling on free hauling does not admit it.
4. **Uncertainty is about 2.5 times either way**, led by uptake per fresh surface, then cake movement. Every headline uses the thinnest lift the model allows, 3 cm, which no one has shown can be re-worked.

## Physics

**Shared law.** A diffusion front makes uptake grow as the square root of moist time. [Criado and Abanades](https://digital.csic.es/bitstream/10261/281328/1/Carbonation%20Rates_Criado.pdf) see this for Ca(OH)2 in room air over 500 hours at 50 % humidity or more [S, lab]. Both models have nearly the same diffusivity.

**Measurements** [S, mass D]:
- [Covered outdoor trays](https://vbn.aau.dk/ws/files/814641115/1-s2.0-S2212982025002392-main.pdf), 5-20 mm loose powder, 81 % humidity: 5-10 t/ha in a week.
- [Lab columns](https://static1.squarespace.com/static/5806b872ff7c50adea9acb25/t/68d3e228d56e836a99b90fd9/1758716456486/Dostie+et+al%2C+2025+-+Journal+of+Cleaner+Production.pdf), 85-95 % humidity: 21-23 t/ha in 24 days, about 82-89 a year if extrapolated.
- [Lime paste fronts](https://zenodo.org/records/11125639/files/CementAndConcreteResearch_Carlos%20and%20Teodora.pdf): 36-50 t/ha a year at cake capacity.

In an unworked humid year the replication, after derating, allows 10 t/ha and the study 34. The study is closer, though powder is not wet cake.

**Moisture form.** Only moist hours move the front. With moist share *f* and passes spread over moist intervals, uptake goes as √*f*. Proportional scaling arises only if passes continue blindly through a dry season, which an operator would skip.

**Moist share.** Both assume 0.6 humid. The [site note](../../evidence/carbide_sites/README.md) has climate data only for dry north China (161 mm rain, 3,025 mm evaporation), from which the study derives 0.12. **No data there support the humid 0.6.**

**Re-working.** The study keeps 0.5 or 1.0 of the ideal mixing gain. Churned brucite tailings kept about 0.3 [D from N]. A lab 10 cm [MgO powder bed tilled daily](https://goldschmidtabstracts.info/2022/11408.pdf) for 5 months gave 39 t/ha/y wet, 125 at best and 22 dry, limited by CO2 supply [S, abstract]. At daily tilling the replication predicts 154 central and 527 favorable; the study 136 and 341. The favorable figures are far above the bed; the study's central is only just above its best. MgO reacts more slowly than Ca(OH)2, so this limits lime only loosely.

## Bridge

$ per net tonne. Each row is its average over every order of swapping the 11 input groups; rows sum to the gap. Other orders flip the sign of the uptake-law and passes rows only. All eight cases are in [`bridge.csv`](bridge.csv).

| Study to replication | Central humid 5,000 | Central arid 5,000 | Fav. humid 25,000 | Ruling |
|---|---:|---:|---:|---|
| **Study** | **51.6** | **68.0** | **5.1** | |
| Uptake law | +16.4 | +22.8 | −2.0 | Study, but keep 0.3 of mixing gain (judgment) |
| Moisture form | +21.2 | +67.1 | +0.9 | Study |
| Moist share | 0 | +15.1 | +0.7 | Neither; 0.12-0.35, middle 0.20 |
| Passes per year | −3.4 | −5.6 | −0.1 | Study: few |
| Cost per pass | −39.1 | −69.2 | −3.9 | Study nearer |
| Cake moving and spreading | −3.0 | −17.1 | +6.6 | Replication: charge the haul |
| Land, pad, closure, dust | +10.5 | +17.5 | +0.9 | Rent from replication, capital rate from study |
| Staff, sites, sampling | +9.6 | +15.8 | +0.3 | Geometric mean |
| Overhead, deductions, fee | −2.4 | −3.5 | −1.1 | Study kept |
| **Replication** | **61.5** | **110.9** | **7.2** | |

**Cost per pass.** Surveyed disking is $38-66/ha [N, S]; the study's $93 assumes twice that for soft ground; $20 and $8 have no source. No rate for working wet cake was found.

## Reconciled inputs

- **Central:** study diffusivity, 0.3 of the mixing gain, $93 a pass, cake moved at the replication's distance-based rate, rent $400/ha humid and $50 arid [A].
- **Favorable:** 0.6 of the mixing gain, $38 a pass, moist share 0.8 humid and 0.35 arid [A], the replication's favorable cake rate.
- **Documented:** $66 a pass and $32.6 per wet tonne of cake [N]; farm rates, not large contracts.

Ranges combine five swings as if independent; they are not confidence limits and exclude lift depth. No liner or runoff control is priced; a $5,000/ha pad raises the favorable humid case to $18 at 25,000 ha.

## What the study should say

> "Two AI desk models, reconciled, put fresh carbide lime in thin lifts at about $80 per net tonne in a humid climate (35-200) and $115 in a dry one (45-300), if it can be laid and re-worked 3 cm deep. With every main input favorable it is about $13-20, or $9.6-18 if the plant drops the cake at the field edge. It does not reach $5; even with cake movement free, at the favorable inputs only a large humid site just does."

**Free handling and the $10 line.** Cases in [`quote.csv`](quote.csv) with cake movement free and at or below $5 run $2.5-4.98, and the study's ruling on free hauling admits none of them as they stand. With the project paying to spread and work the cake, humid sensitivities do reach $10 or less: $9.6 (field edge, 25,000 ha), $8.5 (field edge and full mixing) and $8.7-9.1 (twice the uptake, haul charged). The ruling could admit a different case, where a plant that already pumps lime slurry to its own settling pond only reshapes the pond, because the existing pumping appears in both placements; only the extra uptake would count. That pool variant is outside this note (a separate note, `routes/pools/`, is being written on it).

**Closest paper cases** (favorable). Thin lime ($12.7-20; about $80 central humid) is level with unlined [lime slurry pools](../../pools/README.md) ($13 humid, $22 dry; $77-86 lined) and [recirculated leachate](../leachate/README.md) ($13-17; about $232 central). Farm microbes are about [$17 (13.8-30)](../microbial/README.md), [quarry fines in rivers $25-43](../riverfines/README.md) and tidal-shore slag [about $33 (18-126; $130 central)](../reconcile_slag/README.md). [Alkaline wastewater](../effluent/README.md): the one real works found, 15,000-24,000 t a year, is $27-87; $5 or less survives only for a hypothetical site of about 281,000 t a year or more (117,000 with no registry fee), while no documented stream exceeds 50,000 t. These are not like for like.

## The measurement that would help most

Net CO2 gained per hectare on delivered cake, laid 3 and 10 cm deep and worked 0, 4, 12 or 52 times a year, by inorganic carbon and dry mass, with moisture and machine hours logged: 12 months, 24 plots, about $150,000-300,000 [A]. No plot above 75 t/ha/y net ends it as a $5 route: that is the need if only loading is paid, and with spreading it is about 160 [D].

Neither model can settle gain per pass on real paste, drying and crusting, workability, haul price, regulators, or how much lime is unused.

## Independent check (31 Dec 2026, second AI session)

- **Held.** All three CSVs reproduced byte for byte; all eight bridge columns sum to their gaps within $0.01. Attribution is the Shapley average over 2,048 swap subsets. Documented, central and favorable figures are unchanged; I adopt them.
- **Sources reopened.** MgO abstract (22-125 confirmed), trays, Criado humidity limit, and [Wisconsin custom rates](https://farms.extension.wisc.edu/files/2026/08/Custom-Rates-for-2025-Wisconsin-Farm-Operations.pdf): disking $19-25 an acre ($46-62/ha), manure spreading $147 ($364/ha) [S]. My guess for a pass over wet cake is $50-190/ha [A].
- **Corrected: "plant delivers", $7-14 -> $9.6-18 (humid 12.3 / 9.6, arid 17.7 / 13.5); uptake needed for $5, 1.4 -> 2.9 times.** Spreading had been free. The study treats a haul as free only if it cancels an equal trip and the new placement takes up more. 25,000 ha takes about 9 Mt of wet cake a year (6 Mt dry) over a 9 km radius, most of the study's assumed 8 Mt/y of unused lime; no existing trip ends like that.
- **Added: minimum-lift sensitivity**, and the missing humid climate data.
- **Study's range.** Reconciled favorable $12.7 humid and $17.5 arid lie above its one-at-a-time $3-11 and $5-16 because several inputs move together, mainly charged cake movement ($6.6 / $9.6 with loading only).

Files: [`reconcile.py`](reconcile.py), [`bridge.csv`](bridge.csv), [`quote.csv`](quote.csv), [`ledger.csv`](ledger.csv) (rows for the study's merged ledger), [`sources.csv`](sources.csv). Reproduce with `python3 -B reconcile.py`.

## Later finding: dollar basis (31 Dec 2026)

AI check; no expert review. The script and ledger are unchanged.

| Priced input of the headline cases | Dollar year | Restated? |
|---|---|---|
| Surveyed pass ($66, $38) and cake ($32.6/t) rates | 2025 | not needed |
| Programme staff $386k and $195k (wage rates) | 2025 | not needed |
| $93 pass, cake-moving rates, rent, pad, dust, access, sites, cores, other staff terms | none: assumed [A], read as 2025 | no source year to restate from |
| Registry fees, auditor hours, EUR at 1.13 | fee pages opened in 2026 | kept, as [`routes/basis`](../../basis/README.md) does for current fees |
| Load-and-haul $1.31 and loading $0.22 per t (study's side of the bridge only) | 2023 mine study | yes, ×1.053 to $1.38 and $0.23 in a scratch copy [D] |

| Figure, humid and arid | Present | Restated [D] | If every cost were 2023 dollars [A, stress test] |
|---|---:|---:|---:|
| Documented | 248-322 | unchanged | 261-339 |
| Central | 79-117 | unchanged | 83-123 |
| Favorable | 12.7-19.9 | unchanged | 13.4-21.0 |
| Field edge, all four settings | 9.6-17.7 | unchanged | 10.1-18.6 |
| Paper case, free moving, 25,000 ha humid | 4.98 | unchanged | 5.24 |

The study's $5.1, $52 and $68 also do not move. **For $5, $10 and $20:** no dated input changes any threshold statement, so the basis can be called 2025 dollars with undated assumptions read as such (and current fee pages), but 4.98, 9.6 and 19.9 each sit within about 5% of a line and would cross it if the assumptions were really 2023 prices.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Lined lime pools, restated in 2025 dollars.** The $77-86 quoted above for lined pools becomes $113-166 humid and $122-175 dry on favorable inputs. The unlined low ends, $13 humid and $22 dry, are unchanged ([pools, later finding](../../pools/README.md#later-finding-dollar-basis-31-dec-2026)).
- (1 Jan 2027 session) **Idle waste lime searched.** Three desk searches (68 candidates, 21 countries; corrected 1 January 2027 from two searches, 50 candidates, 17 countries) found no documented stock that is both idle and reactive, and no site at or below an expected $100; waste-lime heaps remain a paper case. This does not prove none exists ([idle-lime search](../../idle_lime_e20/README.md)).
