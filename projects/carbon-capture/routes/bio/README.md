# Biological removal as the comparator for $5/t air capture

31 Dec 2026. Desk research with AI checks only. No measurement and no expert review.
Numbers: `python3 bio.py` writes the CSVs. URLs and what was read: `sources.csv`.
Tags: [S] read in the source, [D] derived in the script, [A] assumed, [U] unverified.

## Findings

1. **No biological route has a documented all-in cost at or below $5 per net tonne with
   storage of 1,000 years or more.** The only lower figures for long storage are for ocean iron: a
   2001 developer claim ($2/t) and a best-case model before verification ($1.9/t, $5.7-6.5 with it).
2. **The one sizeable case at <= $5 is land-based and short-lived** (class C), and it comes
   from models that leave out MRV, transaction costs, buffers and (for some) leakage.
3. For natural regrowth with no wood revenue, the authors' data file for Busch et al. 2024 gives
   **2.6 GtCO2 over 30 years at <= $5 (2025$)**, about 0.09-0.17 Gt/yr [S, D]; their own
   sensitivity cases scale this to 0.6-7.1 Gt. An 8.7 % buffer, 10 % leakage and the lowest
   transaction cost cut it to 2.1 Gt; a 19.2 % buffer and average World Bank cost, to 1.2 Gt [D].
4. **The best-documented real project is near $11/t, not $5.** Humbo (Ethiopia) cost $10.7-11.8 per
   tonne delivered by 2017 in 2025$, without paying for community labour or lost grazing [D].
5. Making 30-year storage equal to permanent storage turns a $5 tonne into anything from
   $5.01 to $170, or into nothing of value, depending on the method and future carbon price.

These are not like-for-like with air capture plus geologic storage: they are reversible,
occupy land, accrue over decades and depend on a counterfactual baseline.

## Forests

**Busch et al. 2024** [S]. 138 low- and middle-income countries, 30 years, tonnes and costs
discounted at 5 %, 2020$. Includes implementation cost (355 reported observations) and land
opportunity cost; excludes offsite and transaction costs. No MRV, buffer payment or leakage
deduction was found. Median cost: natural regeneration $23.80/t
(interdecile range 3.60-79.70), plantations $23.00, better of the two $12.50.

Cumulative GtCO2 from the authors' data file (Zenodo 11372275), additional abatement only [S]:

| 2020$/t | natural regeneration | regrowth or unharvested plantation | same, with harvest and wood revenue |
|---:|---:|---:|---:|
| <= 0 | 0 | 0 | 13.0 |
| <= 5 | 3.26 | 4.90 | 16.5 |
| <= 10 | 5.86 | 11.8 | 19.3 |
| <= 20 | 12.0 | 24.3 | 24.2 |

At 2025$5 (2020$4.02) the first two columns give 2.6 and 3.9 Gt. The last column must not be
quoted against the $5 test: its cheap end is paid for by $3.29 trillion of wood sales. If regrown
forest is cleared again on a plantation cycle, natural regeneration at $10 falls from 5.86 to 1.37 Gt.

**Austin et al. 2020** [S], Global Timber Model. Afforestation/reforestation at a $5
starting carbon price averages **0.12-0.13 Gt/yr over 2015-2035 and 0.24-0.27 Gt/yr over
2015-2055** (price growth 1 % or 3 %). All forest activities: 0.6-0.9 Gt/yr, mostly not
removal. Two reasons this is not a clean $5 result: timber revenue is credited, and no dollar year
is stated ($5 in 2015$ would be $6.8 in 2025$ [A]). Carbon is paid for as yearly rent, so the
permanence factors below must not be applied on top. No transaction or MRV cost appears.

**Griscom et al. 2017** [S, SI Table S4]: reforestation maximum 10.1 Gt/yr, 3.0 Gt/yr
below about $100, and **zero in the low-cost (<= $10) tier**. The tiers are judged shares,
not a fitted supply curve.

Busch et al. 2019 (abstract) and Roe et al. 2021 give nothing at or below $10.

## What real programmes cost

**Humbo, Ethiopia**: assisted natural regeneration on 2,728 ha from 2006.

- World Bank cash-flow chart (Fig. 6.6, read from bars; actual to 2011, planned after): $1.30M over
  2006-2017, $0.46M of it carbon-market transaction cost. The chart is unnamed; size,
  yield and World Vision's reported $653,303 start-up spending identify it [D].
- Delivered: the contracted 165,000 t [S]. The registry shows 181,650 t to December 2017, seen only
  in a search extract [U]. That is 54 % of the 338,000 t forecast. The credits are temporary and
  cumulative, so the first issue (73,339 t) must not be added.
- Result [D, 2025$]: **$10.7-11.8/t**; $5.4-5.9/t counting only start-up spending.
- If growth continued at the same pace for 30 years with no further cost: $3.9/t undiscounted,
  $6.8 at 5 %, **$8.4 at the 7.5 % used in this study**. So it passes $5 only as an undiscounted
  forecast that leaves out labour, grazing, later costs and reversal.

**Australia, human-induced regeneration** [S]: the government bought credits at about AU$10-17
(US$7-12 [A]). A study of 182 projects found 27.4 million credits issued while woody cover in
credited areas rose 0.8 %, mostly matching land outside the projects. A low credit price is therefore not a low cost per real tonne.

**Atlantic Forest, Brazil** [S, abstract]: measured carbon in second-growth forest with
implementation and land cost gives $18/t; plantations $29/t [D].

## Soil carbon, peat, blue carbon

- Griscom's <= $10 soil-carbon removals: conservation agriculture 248, grazing legumes 88,
  grazing intensity 45 Mt/yr, total **0.38 Gt/yr** [S, D]. Not a <= $5 figure.
- MRV alone can exceed $5/t. A European cost model gives EUR 4,472 per 65 ha farm over five
  years for soil sampling in a 20-farm project [S]; that is about $11/t at 1.4 t/ha/yr and
  $30/t at 0.5 t/ha/yr [D; exchange rate and low rate A].
- Coastal wetland restoration has zero low-cost potential in Griscom. Most cheap peat
  benefit is avoided oxidation, not removal.

## Biochar, wood burial, bio-oil

- **Biochar.** Suppliers' average 2025 breakeven was $143/t (lowest reply $50) in the
  CDR.fyi survey [S]. Griscom puts 0 in the <= $10 tier [S].
- **Wood vault** (Zeng & Hausmann 2022) [S]: engineering estimate $10-50/t; $13-22 for
  free waste wood; harvested wood adds about $20. Includes land, construction, operation
  and monitoring, excludes market transaction cost; no life-cycle deduction.
- **Zeng 2008** [S]: $14/t (7-27): $11 scaled from logging cost, raised to $14 as a round
  allowance for trenches and roads.
- Burial durability is not demonstrated for purpose-built vaults [A: class B].
- **Bio-oil injection.** Frontier's offtake with Charm averages $473/t ($53M for 112,000 t)
  [D from S], an actual contract price including MRV. Charm's own MRV
  testing costs $21.60 per tonne of bio-oil [S], about $12/t CO2 [U factor].

## Ocean

| Estimate | $/tCO2 | What it is |
|---|---|---|
| Markels & Barber 2001 | 2 | developer claim "to include verification", no commercial trial [S] |
| Boyd 2008 | 8-82 | the same cost rescaled to measured iron efficiency ($30-300/tC) [S, D] |
| Harrison 2013 | 457 | [U], publisher returned 403 |
| Emerson et al. 2024 | 1.9-409 before verification; 5.7-1,279 with it | model; news release and abstract extract ($7-1,500 and $21-4,691 per tonne of carbon) [S, U, D] |
| Ward et al. 2025 | 205 first plant, 180 at 10 Mt; range 25-53,000 | model, includes a research-vessel MRV fleet [S] |
| Seaweed sinking, DeAngelo et al. 2022 | 480-540 best locations, most optimistic assumptions | model [S] |
| Kelp CDR, Coleman et al. 2022 | 17,048 baseline; 1,257 optimised | model with cost inventory [S] |

Boyd took the developer's price as $2 per ton of *carbon*; the poster says CO2. Rescaled from
the poster's unit, Boyd's range would be about 3.7 times higher. The cheap iron numbers rest on
favourable export efficiency that field work has not established. Durability is decades to centuries and site-dependent [A].

## Permanence: what a $5 temporary tonne costs as a permanent one

| Method (source) | Case | Cost of the $5 tonne |
|---|---|---:|
| Buffer pool, 8.7-19.2 % (Badgley 2022, California) | covers 100 years only | $5.48-6.19 |
| Permanence discount (Kim, McCarl & Murray 2008, forest, 4 %) | kept; cut in year 85; 50; 20 | $5.01; $5.54; $7.22; $17.54 |
| same, soil | maintenance; buy-back | $7.85; $9.82 |
| same, rising carbon price | buy-back | no value (100 % discount) |
| Perpetual renewal to 1,000 years (framework after Kim; formula mine) | 30-year, flat price, 7.5 % to 2.5 % | $5.64-9.56 |
| same | 30-year, price rises at discount rate | $170 |
| Permanent removal at $100 [A] bought in year 30 | 7.5 %; 5 %; 2.5 % | $16.42; $28.14; $52.67 |
| Damage-value equivalence (Groom & Venmans, RCP2.6, authors' poster) | 100 / 50 / 25 years, no failure risk | $7.14 / $11.36 / $20.83 |
| same, 1 % annual failure risk | 100 / 50 / 25 years | $10.64 / $14.71 / $23.81 |
| Linear tonne-year over 1,000 years [A] | 30-year | $167 |

Under flat prices and a high discount rate the correction is small, because replacement far
in the future is nearly free on paper; someone still has to stay liable for centuries. In California, wildfire had
used at least 95 % of the fire share meant for 100 years by 2022 (Badgley). By November 2023
reported losses were nearly 11 million credits against 6.6 million set aside for fire, and by
September 2025 almost 40 % of the whole pool was gone (CarbonPlan) [S].

## Costs the cheap estimates leave out

| Item | Documented size |
|---|---|
| Transaction cost, four tropical forest projects | 2010$0.09-7.71/t, or **$0.13-11.38 in 2025$**; without insurance $0.13-6.73. The lowest case has no insurance (Pearson 2014, Table 3) [S, D] |
| World Bank BioCarbon Fund, its own costs only | average above $1.00/t, range 0.40-3.70 (to 2011) [S] |
| Buffer pool | 8.7-19.2 % of credits (Badgley) [S] |
| Leakage | small to more than 90 % in US forest programmes (Murray 2004, abstract); the 10 % used above is illustrative [U/A] |
| Ocean verification | x3-4 on cost (Emerson, news release) [S]; 5-300 % of total in studies cited by Ward [S] |

At the top of the Pearson range nothing passes $5, even without insurance.

## Largest uncertainties and gaps

- Humbo costs after 2011 are plans, and the registry total was not opened directly.
- Albedo and climate-driven reversal are not priced here.
- Not opened: IPCC AR6 WGIII ch. 12, Smith et al. 2016, Emerson et al. 2024, Harrison 2013,
  NASEM 2022.
- The supply estimates overlap and must not be added. A search of this size cannot show that no
  cheaper programme exists.

## Next useful checks

1. Completion reports and registry files for Humbo and the other BioCarbon Fund projects: actual
   cost after 2011, tonnes at each verification, any reversal.
2. A burial pilot with measured decay and full life-cycle and monitoring cost.

## Independent check (31 Dec 2026, second AI session)

**Held:** script and CSVs matched the README; Griscom's tiers; Austin's tonnages; Busch's natural
regeneration curve (eye reading within 2 %); renewal and tonne-year arithmetic, recomputed separately;
Groom & Venmans, Badgley, wood vault, biochar, Charm, Ward and kelp figures. Findings 1-2 stand.

**Corrected:**

- Regrowth at 2025$5: 2.7 Gt by eye -> 2.62 Gt from the authors' data; sensitivity range added.
- Transaction cost: $0.09-7.71 used as 2025$ -> $0.13-11.38 (source is in 2010$).
- Supply after left-out costs: 1.4 -> 1.2 Gt (documented average cost replaces an assumed $1).
- Austin: "in 2035 / in 2055" -> averages from 2015; timber revenue and rental payment noted.
- Permanence range: $5.64-170 -> $5.01-170 or no value (forest cases had been left out).
- Busch cost spread: "interquartile" -> interdecile.
- Emerson with verification: $6-8 -> $5.7-6.5 at the low end.
- Zeng 2008: "trenches and roads not included" -> included as an allowance.
- "No measured programme" -> Humbo cost and delivery, Australian and Brazilian evidence added.

**Not checked:** Emerson and Harrison papers (403), the UN registry page (blocked), the World Bank
evaluation of Humbo, Murray 2004 beyond its abstract, the Nature paper by Groom & Venmans. The
10 % leakage value remains illustrative.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Biochar.** The $143 here is an average breakeven from a survey of suppliers. The [biochar note](../biochar/README.md) models artisan field kilns: $1,071 documented-worst, $100 central and $23 best, before soot, with free residue. The two price different products and do not conflict. Both are class B and neither reaches $5.
- **Burial.** The $55 typical and $39 best for purchased residue ($67 and $51 with monitoring) are withdrawn. Rebuilt and checked, buried wood is $72-91 central, or about $180 if branches decay as in landfill tests; $47 best with bought residue and $25-32 with free slash; $200-254 or no removal on cautious inputs ([biomass rebuild](../replication/biomass/README.md)). Straw needs a dry, lined cell and is $158 central. The $10-50 and $13-22 here are engineering estimates with no deduction for decay methane.
- (1 Jan 2027 session) 'The best-documented real project is near $11/t' is a partial cost: Humbo is roughly $19 with land free and $27 with land and labor all-in, before or without later loss.
- (1 Jan 2027 session) **Forest, settled.** Class C (decades): expected $63 a net tonne on priced pasture in Acre, $96 in Pará and $24 on unsited modeled land; no examined documented deployment is at an expected $20 or less, and renewal for 1,000 years costs at least $41 ([forest reconciliation](../replication/reconcile_forest/README.md)).

**Later finding (1 Jan 2027):** The 1,000-year renewal figure of at least $41 is for the reconciled modeled case; the [design note](../forest_design/README.md) gives $38-46 on modeled land and at least about $71 on documented land.
- (1 Jan 2027 session) **Other land routes, class C.** Regeneration on cropland, trees in pasture or among crops, soil carbon, mangroves and grazing are now costed with failures counted: none reaches $20, the lowest documented at scale is about $90, and no documented programme has a measured gain on its own land ([class C note](../classc_e20/README.md)).
- (1 Jan 2027 session) **Another biomass candidate.** *Corrected, 1 January 2027:* char kept from boilers that already burn surplus residue (class B, not durable removal from ordinary air) is expected to cost about $134 a net tonne with a pyrolyser added beside the boiler; retuning the boiler's own grate gives no net removal in expectation ([boiler char note](../boiler_char_e20/README.md)).
- (1 Jan 2027 session) **Forest family re-priced with measured survival, checked.** Carry: ordinary programme on documented Acre land $77 a net tonne (51-114), Pará $117, modeled land $29, not $63, $96 and $24; real programmes about $77-92 if payment stops, not $45-83; renewal for 1,000 years at least $81 (documented Acre), $67-105 (far west) and $44-62 (modeled), not $71, $56-77 and $38-46. Class C; the loss on paid land is inferred ([standing note, family part](../standing_e20/README.md)).
