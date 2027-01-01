# Steel slag on a tidal shore: reconciling two models

> **Later findings (1 January 2027):** a coarse expected cost now exists for slag in the Dangjin outfall, $604 a net tonne, possibly several times too low ([pruned_e20](../../pruned_e20/README.md)).

31 December 2026. **AI reconciliation of two AI models' desk estimates, then checked and revised by a second AI session. No field data, no expert review.** Tags: [S] source opened, [N] sibling note, [D] derived in [`reconcile.py`](reconcile.py), [A] assumed, [U] search excerpt or recalled. 2025 dollars per net tonne of CO2, storage class A; inherited fees and wages are not restated.

## Findings

1. **Replace "132 / 34 / 12"** ([`quote.csv`](quote.csv)) [D on A], 1 Mt CO2 a year:

| Case | Study | Rebuild | **Reconciled** | With 7.5 % time charge | Range | Setting |
|---|---:|---:|---:|---:|---|---|
| Documented (3.6 % reacts) | 132 | no removal | **no net removal shown** | same | $827 with favorable costs and no baseline | land-heap share |
| Central | 34 | 299 | **about 130** | 165 | 85 to no removal | unused slag at a coastal works, crushed to 5 mm, barged 150 km, 0.53 mm of each grain reacted in ten years |
| Favorable | 12 | 24 | **about 33** | 41 | 18 to 126 | unused 20 mm lumps, 200 km barge leg, half reacted |

2. **The study undercharged handling:** $1.31 per tonne of slag is an open-pit haul, with no placing.
3. **A short haul does not survive the tonnage.** At 0.1 m deep and 50 m wide, 1 Mt a year needs about 560 km of new shore yearly (favorable) or 740 km (central) [D on A]. A haul under 2 km gives $15, but only for a small site, whose monitoring per tonne would then be higher.
4. **$5 is not reached if the project pays for handling.** With everything reacting, the favorable case is $18.

## Bridge

Study to rebuild, undiscounted, central / favorable ([`bridge.csv`](bridge.csv), which also splits study to reconciled): study 34.4 / 11.8; slag price, baseline and lost use +188 / +0.4; crushing +66 / +15; haul and placing +225 / +13; reaction share and chemistry −248 / −15; emissions, monitoring and overhead +33 / −1.4; rebuild 298.6 / 24.3. The time charge adds a further +185 / +5.9 to the gap.

## Rulings

**Unused slag is the central setting.**
- Europe did not recover 28 % of 16.3 Mt of steelworks slag in 2018: 15 % went to interim storage, 12 % to dumps [S, [trade report of EUROSLAG](https://www.recovery-worldwide.com/en/artikel/slag-recycling-3528047.html)].
- China made 160 Mt of steel slag in 2024, and a [review](https://www.mdpi.com/2075-4701/15/5/537) puts use at 29.5 % [S; the rate is an older, repeated figure, and a search excerpt reports about 99 % [U]].
- India holds over 15 Mt in slag yards [S, [Down To Earth](https://www.downtoearth.org.in/energy/inner-steel)]. Japan uses 98 %.

How much lies at coastal works was not established. A project would take such slag, so central charges no price and no lost use. With a $5 price, a lost use and 0.40 mm of reaction, the earlier central is $233.

**Baseline.** Lumps on land take up 8.7-29 kg/t in 30 years [N]; central subtracts 9 kg/t.

**Crushing.** Works already crush steel slag to recover iron [S, [Nippon Steel](https://www.nipponsteel.com/en/tech/report/nssmc/pdf/109-03.pdf)]. Energy to reach 5 mm is about 2 kWh/t [D]. A whole open-pit mine, mining through fine grinding, costs about $30 per tonne of rock in capital and operation [S, [Strefler 2018](https://publications.pik-potsdam.de/rest/items/item_22335_3/component/file_22336/content), section 4]. So $3 for crushing broken slag is plausible but assumed; $1 gives $113 and $10 gives $190. Screened 20 mm lumps without crushing give $439.

**Placing and haul.** Seaford moved 360,000 m³ of shingle up to 2 km for £451,000 in 2002-03 [S, [Environment Agency](https://assets.publishing.service.gov.uk/media/6034ee168fa8f5432c277c23/Cost_estimation_for_coastal_protection.pdf), Table 1.3]: about $1.70 a tonne, placing included [D on U inflation]. That is the bottom of published rates, for material already on the beach: favorable only. Recharge with material brought in ran £8-32 per m³ [S, same report], about $9-37 a tonne. Central pays $11.50 for loading, 150 km of barge, placing and re-working, inside that range [A]. Its barge rate, $0.03 per tonne-kilometre, is assumed; a long-distance [grain barge rate](https://www.ams.usda.gov/sites/default/files/media/GTR01112024.pdf) is near $0.008 [D on S, U distance]. Favorable uses the latter for 200 km, plus loading and the beach rate, $4.60 in all.

**Share reacting.** Measured in seawater: milled slag gives up its alkali within days to weeks; 1-3 cm lumps crusted and after 44 days released at 0.03-0.38 of the fresh rate; an undisturbed 0.5 m bed released very little [N, [seawater note](../../evidence/slag_seawater/README.md)]. Nothing runs past 44 days, so **every ten-year share is judgment**. That note's best guess (15 %, range 4-60 %) is 0.53 mm on 20 mm lumps. The rebuild conceded it is better supported, so central uses it (51 % of 5 mm grains), not a 0.40 mm middle value ($166). At the rebuild's 0.30 mm it is $219. Free lime, which drives the fast release, supplies far less than 51 % [N], so this may be generous.

**Secondary precipitation.** Carbonate that precipitates removes alkalinity. In lab seawater +250 µmol/kg was stable and +500 ran away [N]; water inside a bed will exceed that unless well flushed. Central assumes 10 % lost [A]; 50 % gives $253. The favorable case assumes none.

**Monitoring, registry, metals.** $6.2 central and $4.2 favorable per tonne: published fees, the study's programme and $1M a year for metals, pH and shore sampling [A]. These sit at or just above the checked $2-6 for in-place routes at 1 Mt a year ([ancillary rebuild](../ancillary/README.md)). At 100,000 t a year that note gives $8-17. A shore cannot be metered like an outfall ([MRV note](../../mrv/README.md)), so these are probably low.

**Law** (a reading, not legal advice). The 2023 statement of the London Convention and Protocol parties says alkalinity enhancement other than legitimate research should be deferred; it is not itself a permit rule. Placement for a purpose other than disposal is not "dumping" only if not contrary to the Protocol's aims. Shore placement would also need national waste and coastal permits, not checked by country [N, seawater note]. Chromium and vanadium from fresh converter lumps over weeks in seawater were not found measured.

## Free handling and existing works

The study's rule: a placement is free only if it cancels an equal operation and the new one takes up more. Slag already reinforces Dutch dikes [S, [field study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8457184)] and Japanese port works [N]. **There the baseline is the same uptake, so nothing is additional.** Only a proven switch from rock to otherwise unused slag counts. EU and British water engineering took about 0.7 Mt in 2018 [S, [EUROSLAG report](https://www.recovery-worldwide.com/en/artikel/slag-recycling-3528047.html)]; no world total was found. With all of it enrolled and handling free:

| Piece size | Central depth (0.40 mm) | Favorable depth |
|---|---:|---:|
| 200 mm armour | no net removal | $135 |
| 100 mm stone | $838 | $63 |
| Loose 20 mm fill | $76 (23 kt/y) | **$17 (128 kt/y)** |

**PAPER CASE:** the study's "$3.7 if hauling is free and all of it reacts" becomes $4.2 with half reacting ($6.2 at Isometric's fee): monitoring alone at 1 Mt a year, with no free stream of that size found.

## The cooling-water variant

**Added later; checked and corrected below.** Slag ground to 40 µm and dosed into a coastal power station's or steelworks' outfall [D on A]:

| Case | Study | Reconciled | Time-charged | Range |
|---|---:|---:|---:|---|
| Documented | none | **none for an outfall**; $151 if 75 % dissolves, as in a 48-hour bottle test [N] | 171 | |
| Central | 86 | **about 168** | 191 | 122-332 |
| Favorable | 32 | **about 39** | 44 | 33-83 |

**Lines.** Both cases use unused slag, the checked baseline and $5.6 a tonne for grinding (45 kWh plus an assumed $2 mill). Central adds the checked $7.50 loading and barge haul, a $5M feeder with $0.5M a year of crew, 65 % dissolving and 10 % lost to carbonate. Favorable uses the works' own outfall within 2 km, a $2M feeder and full dissolution without loss. At $5 slag with a present use, central is $210. That is the Korean case: it landfilled only 0.11 Mt of all slags in 2024, less than one outfall needs [N, [korea](../../korea/README.md)].

**Dose limits output.** At the safe +250 µmol/kg, one Dangjin-size outfall removes about 29 kt net a year from 182 kt of slag; at +500, which ran away with lime but held with slag in clean bottles [N], 83 kt. Computed pH before CO2 uptake is about 8.5 and 8.7 [D on A]. The second exceeds Korea's 8.6 effluent limit, if that applies. Metals sampling is charged; a permit is not assured.

**Monitoring.** The checked in-place programme and fees for 100,000 t a year, with the fixed part divided by the outfall's own 29 or 83 kt, plus metals and pH sampling. With the study's own programme on one outfall, central is $182.

**What the old figures left out.** The $86 and $32 omitted baseline uptake, a real haul (central), carbonate loss, permit sampling, and monitoring at true scale: they pooled ten outfalls. Korea's $7.1 also omitted grinding, all haulage and a published registry fee, and took uptake at 0.85.

**Against the shore.** Above it in both cases ($130 and $33), but within the uncertainty. It reacts in days, not years, and needs no new shore; grinding, crew and small scale cancel that. Whether grains dissolve before settling is unmeasured.

### Independent check of the cooling-water variant (31 Dec 2026, second AI session)

AI check only. CSVs reproduced byte for byte; ledger header matches; no row is at or below $5.

**Corrected** (old -> new). Monitoring had been divided by 100 kt, not the outfall's tonnes: central $153 -> $168, range 108-312 -> 122-332, favorable $38 -> $39 (33-83), bottle case $137 -> $151.

**Held, with conditions.**
- Grinding: 45 kWh/t follows Bond's law with a basalt index; no slag index. The $2 mill is low for this scale: $8 gives $211.
- Flow: 157 m³/s and 35 kt gross check. It is a large station; smaller outfalls cost more.
- Dissolved share: 65 % is a bottle result and assumes 40 µm grains stay suspended for days; half gives $332.
- Dose: +500 (favorable) would exceed Korea's pH limit and risks precipitation in silty water; +250 gives $50.
- Haul and baseline: as for the shore.

## What the study should say

> "Steel slag on a tidal shore costs about $130 per net tonne (85 to no net removal), or about $33 (18-126) if half of 20 mm lumps reacts in ten years and placing is cheap. The reaction share is a judgment. It does not reach $5 unless others pay all handling. Ground slag in a power-station outfall is no better: about $168 (122-332), or $39 favorable, with dissolution there unmeasured."

**Ranking.** Shore slag **no longer belongs among the closest paper cases**: about $33 favorable against $8.3 for farm microbes (if real) and $12.7-20 for thin lime [N]. It remains as two paper cases: $15 (small site) and $4.2 (free handling).

## Uncertainty and what would settle it

Favorable: about 1.8 times down, 4 times up. Central: 1.5 times down, no upper limit. Reaction depth leads, then handling.

**Best measurement:** depth of slag consumed, with net alkalinity released, for weighed 5 mm and 20 mm slag in cages on a real tidal shore, sampled for at least 24 months. With favorable handling, $40 needs 40 % of 20 mm lumps in ten years (1.6 mm) and $20 needs 88 % [D].

**Limits.** One beach contract carries the favorable placing rate. No cost of crushing slag or short-barge rate was opened. Layer depth and width, which set the haul, are assumed. Seabed rent, extra permits and clean-up are not priced.

Files: [`bridge.csv`](bridge.csv), [`quote.csv`](quote.csv), [`ledger.csv`](ledger.csv), [`sources.csv`](sources.csv). Reproduce with `python3 -B reconcile.py`.

## Independent check (31 Dec 2026, second AI session)

AI check only. The three script-written CSVs reproduced byte for byte before editing (`sources.csv` is hand-written); the script asserts that bridge columns sum to their gaps.

**Held.** Bridge, Seaford figures, $4.2 / $6.2, dike rows.

**Corrected** (old -> new). Central about $230 (305) -> $130 (165): unused slag, depth 0.40 -> 0.53 mm. Favorable about $15 (17), 9-48 -> $33 (41), 18-126: 1 Mt a year cannot be placed within 2 km. "$108 at a coastal works" dropped; "$9.3 with everything reacting" -> $18; shore slag removed from the closest paper cases; legal position and sensitivities added.

**Not checked.** USGS prices (access had been refused); the Dutch, Nippon Steel, work-index, barge-rate and seawater sources. No newer coarse-slag experiment turned up in a short search.

## Later finding: dollar basis (31 Dec 2026)

AI check; no expert review. The script and ledger are unchanged; restated figures come from a scratch copy.

| Priced input | Dollar year | Restated to 2025? |
|---|---|---|
| Loading, $1.31 per t (favorable shore; study's side of the bridge) | 2023 mine study [N] | no; ×1.053 gives $1.38 [D] |
| Grain barge rate, $0.008 per t-km (favorable shore) | January 2024 [S] | no; ×1.026 [D] |
| Seaford beach contract (favorable shore and outfall) | 2002-03 pounds [S] | already, ×1.85; UK consumer prices give 1.845 [D on S, [ONS](https://www.ons.gov.uk/economy/inflationandpriceindices/timeseries/d7bt/mm23)] |
| Beach recycling range (central's low end) | 2008 pounds [S] | already, ×1.60; the same index gives 1.634 [D] |
| Monitoring staff wages | 2025 [N, thin-lime note] | not needed |
| Registry fees; laboratory prices | current pages [N] | kept |
| Crushing, mill, power, central loading, barge and placing, feeder, crew, fixed monitoring programme, ecology and permit sampling, $5 slag | none: assumed [A], read as 2025 | no source year |

Mine and barge factors are the US deflator in [`routes/basis`](../../basis/README.md).

| Figure (time-charged) | Present | Restated [D] | If every cost were 2023 dollars [A, stress test] |
|---|---:|---:|---:|
| Shore, documented | no net removal | unchanged | unchanged |
| Shore, central | 130 (165); from 85 | 130 (165); from 87 | 137 (174); from 91 |
| Shore, favorable | 33 (41); 18-126 | 33 (42); 18-129 | 35 (44); 19-135 |
| Paper case, free handling | 4.2 | unchanged | 4.4 |
| Outfall, central | 168 (191); 122-332 | unchanged | 176 (201); 129-350 |
| Outfall, favorable | 39 (44); 33-83 | unchanged | 41 (46); 35-87 |
| Outfall, central, Korea | 210 | unchanged | 221 |

**For $5, $20 and $100:** no figure crosses any of the three, even in the stress test, so the headline costs can be called 2025 dollars if undated assumptions are read as such.

Checked by a second AI session (31 Dec 2026): dollar years, both factors, favorable 33 (42), 18-129 and the unchanged rows confirmed. One correction of attribution: the two factors alone leave central's low end at 85; 87 comes from also re-indexing the 2008 beach prices at 1.634 instead of 1.60. The 2023-dollar stress column was not rechecked.
