# Which measurements would change the answer?

31 December 2026. A work plan by an AI: **it reports no result**, and nobody named here has been contacted or has agreed to anything. Tags: [S] opened source, [N] sibling note, [D] derived in [`tests.py`](tests.py), [A] assumed, [U] unverified.

## Update after the reconciliation (31 Dec 2026)

**After second-model rebuilds, the only best-case figure at or below $10 (or $5) per net tonne that survives with the project paying its own handling is a hypothetical wastewater site (about 100,000 t CO2 a year for $10, 281,000 for $5), far larger than any documented, and no paid test is worth its price for the $5 question.** The $7.3 waste-lime stack has been [rerun](../replication/reconcile_lowest/README.md) and is withdrawn, so this holds at $10 as at $5 (paper cases that leave out costs or rest on unsupported rates are not counted). This section replaces everything below wherever they differ. The ranking is only for an owner who wants to close what is left cheaply; spending nothing is a sound choice.

Rebuilt cases, best or favorable, per net tonne (none shown in practice):

| Case | Best or favorable | Central |
|---|---|---|
| [Wastewater not neutralized with acid](../replication/effluent/README.md) | 31 / 10 / 3.6 at 20,000 / 100,000 / 500,000 t a year | 68 / 19 / 6.4 |
| [Thin lime](../replication/reconcile_lime/README.md) | 12.7-20 | 79-117 |
| [Lime slurry pools](../pools/README.md) | 13-35 humid, 22-44 dry, unlined; 77-86 with the cheapest liner; 138 at a published sheet price | 124-295 humid, 268-439 dry (unlined to lined) |
| [Recirculated leachate](../replication/leachate/README.md) | 13-17 (replaces 7.3) | about 232 (140-340) |
| [Shore slag](../replication/reconcile_slag/README.md) | about 33 ($41 with a time charge) | about 130 ($165) |
| [Farm microbes](../replication/microbial/README.md) | about 17 (13.8-30), effect unproven | none; 224 if 0.5 t/ha/y is real |
| [River fines](../replication/riverfines/README.md) | 25-43; 12 with every share at its limit | about 470-810 |
| [Tilled old lime yards](../replication/limeyards/README.md) | 21.5 humid, 25.6 dry | 236 |
| [Cooling-water slag](../replication/reconcile_slag/README.md) | 39 (44 with a time charge) | 168 (191); about 210 in Korea |
| [Mine tailings](../replication/tailings/README.md) | thinner lifts 33 (26-66); tilling 44; enzyme or microbes 33, paper only; documented supply at $20 or less is zero | 350 (220-865); 420; none shown |
| [Oil-shale ash](../replication/ash/README.md) (at most 30,000 t a year, hypothetical) | about 36 | about 370 |
| [Ocean iron](../replication/ocean/README.md) | 16, class B for the counted share; 25 counted for 1,000 years, not shown to be class A | 161; none for 1,000 years |
| [Ocean phosphate; urea](../replication/ocean/README.md) | 34, needs an unproven nitrogen-fixer response; 110 | 107; 270 |
| [Buried wood; field biochar](../replication/biomass/README.md) (not tests here; class B) | 25-32 free slash, 47 bought; 22 (26-39 with high soot or methane) | 72-91, about 180 with landfill-test decay; 112 |
| [Oxide looping](../replication/looping/README.md) (not a test here) | calcium 186, magnesia 222 | 421; 681 |
| [Waste-lime stack, every lever](../replication/reconcile_lowest/README.md) | 19.6 unlined lagoon, 32 lined (both untested); 53.8 with supported levers only | not a central case |
| [Rock on cropland](../replication/croprock/README.md) (not a test here) | 127 | about 417 |

The shore-slag paper cases ($15 for a small site with a 2 km haul, $4.2 with all handling paid by others) do not meet that condition at scale. The wastewater case also needs consent to discharge above the permitted pH. The thresholds of 61,000, 180,000 and 320,000 t are withdrawn. So are $11.6, $8.7-9.0 and $8.8 for tailings. Ocean figures of $1.13-4.80 are paper cases: even free monitoring leaves iron at $7.4, and only research is currently allowed.

**Rule applied.** A test whose pass cannot leave $10 or less ranks below every test whose pass can. Full list: [`after_reconciliation.csv`](after_reconciliation.csv).

| Rank | Test | Cost, time [A] | Stop mark | A pass leaves, $/net t (paper) |
|---:|---|---|---|---|
| 1 | E1 alkaline effluents (run: hold) | about $5k, 2 months | no site of about 100,000 t CO2/y or more (replaces 24,000) | about 10 at 100,000 t/y; 5 at 281,000; none documented above 50,000; the one works found, 15,000-24,000 t/y, is $27-87 |
| 2 | E2 a year of titration (only after an E1 site) | $150k, 14 months | no site of about 100,000 t CO2/y or more | as E1 |
| 3 | M1 reanalysis (below the line; zero cost) | $0, days, needs one approved download | U90 below 4.8 t/ha/y | about 12 at the 2.0 go mark |
| 4 | L1 idle-lime paper trail (below the line; partly done) | $9k, 1.5 months | none found above 0.4 Mt/y and 500 ha | thin lime 12.7-20; waste-lime stack about 20 (32 lined); pools about 13-35 |
| 5 | W1 river fines (below the line) | $25k, 4 months | below 50% dissolved | 25-43 |

- **Only E1 and E2 can still leave $10 or less,** and E2 only after E1. L1 and C2 (a pass leaves thin lime at 12.7-20 or the stack at about 20), C4, D1, D2, O1 and O2 now go below the line: a pass leaves about $33 (C4, D1, D2), $16 (O1) and $18 (O2).
- **Below the line the order means little:** it rests on chances judged before the rebuilds [A].
- **Pools** get to $10 or $5 only as paper cases ($9.5 if a warm-pond rate is taken as the annual rate; $4.96 if others pay for ponds and pipes). Flat lime water takes up about 110-170 t CO2/ha/y; $10 needs 163 and $5 about 511. The earlier $2.7-6 is withdrawn, and **L3** goes below the line.
- **H1 and W1 go below the line.** For H1, a column showing 20 mmol/L is necessary, not sufficient: it should also show at least 40 meq/L of hydroxide, and no water strength reaches $5.
- **M1** stays below the line but is still worth running at zero cost once the download is approved, because it could close the microbe case (*hold* is likeliest). A *go* at its 2.0 mark would be about $12 on the rebuild's prices [D]. M2 and M3 are below the line with it.
- **L2** and **L4** are below the line. **B1** is set aside, **S1** retired, and the [red team](../redteam/README.md) added no testable route.

## Before the reconciliation

**Desk work comes first: M1, then L1, then what is left of E1, about $14,000 together, a rough planning figure [A].** M1 waits for one approved download, L1 is partly done, E1 has been run and is on hold. B1 has been run and its route set aside. Do them before buying any field work. No test here can show $5 per net tonne by itself. Most can only remove a route or set it aside.

**This ranking is for reaching $10 or less per net tonne, not $5.** What a pass would leave for the top five (favorable inputs, not forecasts):

| Test | Cost a pass leaves, $/net t | What else must also improve for $5 |
|---|---|---|
| M1 (*go*) | about 10 or less, only with best inputs and if later confirmed | a gain of at least 4.8 t/ha/y, shown to come from silicate, cheap inoculant and lower farmer payment (M2, M3) |
| L1 (0.8 Mt/y and 2,000 ha) | thin lime 12.7-20 (reconciled); nothing at or below 10 (pools and the 7.3 stack withdrawn) | thin lime does not reach $5 if the project moves the cake |
| E1 (a site above 180 kt/y; none found) | about 5 with Puro's fee, on paper | every condition must hold: existing dilution water, no extra pumping, the spared acid needs no limestone, a year of titration (E2). The one site found is $12-64 (17-69 with a fee) |
| W1 (90% of fines dissolve) | about 10, only with free fines and assumed capital | not reachable on these figures; bought fines add about $71 |
| H1 (20 mmol/L throughout) | about 7.3, only with every other input favorable; 0.1-0.4 Mt/y | not reachable at any published registry fee ([leachate note](../minerals/leachate/README.md)) |

## Ranked list (before the reconciliation; matches `tests.csv`)

Selected rows; all 25 tests, with pass marks, methods and needs, are in [`tests.csv`](tests.csv). Costs are rough planning assumptions, not quotes, and include labor at $600 a day [A].

| Rank | Test | Kill mark | Cost, time [A] | Best-route cost it moves, $/net t | Score |
|---:|---|---|---|---|---:|
| 1 | **M1** Weathering microbes: open field data (**ready, not run**) | upper bound (U90) below 4.8, or starting carbonate explains the gain: stops the $5 question only | about $0, seconds after approval | 3.7 → 16 or no removal | 100 |
| 2 | **L1** Carbide-lime paper trail (**partly done**) | none found above 0.4 Mt/y and 500 ha (**still open**) | $9k left, 1.5 months | humid 5.1, arid 7.6-18 → 16.9 or no route | 10.5 |
| 3 | **E1** Large alkaline effluents (**run: hold**, [note](../evidence/effluents/README.md)) | no site above 24 kt CO2/y (neither met nor cleared) | about $5k left, 2 months | Rosignano 12-64 → 5 or no route | 10 |
| 4 | W1 Dissolution of quarry fines in river water | below 50% dissolved | $25k, 4 months | 10 → 67 | 1.0 |
| 5 | H1 Recirculated leachate column | below 10 mmol/L | $15k, 3 months | 7.3 → 13.4 | 0.9 |
| 6 | L2 Core one old carbide-lime yard | pile average shown above 23% (needs a measured mean near 50%) | $24k, 4 months | humid only: 7.1 → 9.3-16 | 0.6 |
| 7 | L3 Outdoor boxes of fresh lime, and slurry tanks | below 40 t/ha/y | $35k, 8 months | 7.3 → 14 (humid) | 0.6 |
| 8 | M2 Blinded, traced soil columns | below 0.9 t/ha | $400k, 12 months | 3.7 → 16 | 0.4 |
| 9 | S1 Slag in seawater (**retired** as a deciding test) | none: a 30-day result decides nothing | $18k, 3 months | shore 12, cooling water 32 at best | 0.4 |
| 18 | L4 The 24-plot lime trial | below 55 t/ha/y | $225k, 15 months | 7.3 → 11 (humid) | 0.01 |
| 23 | B1 Soda lakes (**run: kill, set aside**, [note](../evidence/soda_lakes/README.md)) | met: no low-arsenic lake near the sea | done | Magadi $30 ($49 treated); 0.065 Mt/y | 0 |

"Best-route cost" is a stack of favorable assumptions, not a forecast.

**Rule.** Score = p × gate × reach ÷ (cost × months), in t CO2/y per dollar-month.

- *p*: chance that the result moves the route's favorable cost across $10. *Gate*: chance that an earlier test leaves this one worth doing. Both are my judgment [A].
- *Reach*: Mt/y at the favorable price, mostly [A]. Cost and time have floors of $10,000 and two months.

| Input | M1 | L1 | E1 | W1 | H1 |
|---|---:|---:|---:|---:|---:|
| p / gate | 0.2 / 1 | 0.35 / 1 | 0.2 / 1 | 0.1 / 1 | 0.4 / 1 |
| Reach, Mt/y | 10 | 0.6 | 1 | 1 | 0.1 |
| Share of draws in the top five | 100% | 100% | 100% | 51% | 46% |

The draws vary p and cost by up to 2× and reach by up to 3×. **L1 and E1 are a near tie. Fourth and fifth are weak**: W1, H1, L2 and L3 score about 1 or less.

**Arid sites lowered the lime tests.** The main carbide-lime region is dry (161 mm of rain against 3,025 mm of evaporation). There [no area reaches $5](../inplace/README.md): thin lifts cost $7.6-18 unirrigated and $68-122 irrigated with every other input favorable. So p and reach were cut for L1-L4 [A]. They stay listed because a large unused lime source in a humid climate would revive them; none has been verified. With its earlier inputs, L2 would be fourth.

**The 24-plot trial should wait.** The [in-place model](../inplace/README.md) itself expects a net gain of about 42 t/ha/y centrally, below that trial's kill mark of 55 [D]. Boxes (L3) test the same step for about a sixth of the cost.

**Existing laboratory plan.** The [bench test](../../airlab/bench/README.md) screens one proposed amine graft for a cyclic sorbent plant. It is a quick, carefully bounded test of one material's capacity, water uptake and early rate, and it makes no cost claim: it says itself that a pass cannot establish working capacity, lifetime or cost. It ranks zero here only for the $5 question. For a sorbent plant delivering CO2 at 15 MPa on purchased power and heat up to 120 C, reversible separation and part of the compression already cost at least [$5.37](../../airlab/globe/DELIVERY.md) at the best of 42 climates, before equipment. That bound does not cover chemical storage, other energy sources or a product left at atmospheric pressure ([boundary](../../airlab/boundary/README.md)); other uses were not costed. The work keeps its scientific value.

## Protocols

### 1. M1: do weathering microbes show a real gain? (no laboratory; ready, not run)

- **Question.** Does a seed-applied microbe add inorganic carbon when the field, not the soil core, is the unit?
- **Prediction.** The company-funded trial reports +0.57 ± 0.17% carbonate against +0.15 ± 0.10%, from 23 points in eight fields and 24 points in six ([Timmermann 2025](https://doi.org/10.1111/gcb.70216), via PubMed) [S]. That is 7.5 t CO2/ha. We predict it will not be significant by field: t = 2.13 with independent points and 1.66 at a within-field correlation of 0.3 [A], against 2.18 needed [D].
- **Status.** The analysis was written and fixed before seeing the data ([reanalysis](../microbial/reanalysis/README.md)) and tested on synthetic workbooks. It has **not** been run on the real file.
- **What only a person can arrange.** The owner's explicit approval to download one file, `Field trial dataset.xlsx` (36.5 kB, CC BY 4.0, [Zenodo record](https://zenodo.org/records/15215207)). Then a run of a few seconds.
- **Material.** The record's own summary lists a field identifier, carbonate by sample including the starting value, and the change at each point [N, S there]. Fields can therefore be the unit of analysis. Bulk density is only an average, and no coordinates or dates are listed.
- **Design.** Compare unweighted field means of the change in carbonate (Welch test), permute whole fields, bootstrap them, leave out each in turn and adjust for starting carbonate. This replaces the mixed model planned earlier.
- **Can show.** A field-level estimate with its bounds, how much of it goes with starting carbonate, and the real within-field correlation.
- **Cannot show or do.** These data cannot kill the route, cannot show that the cations came from silicates, and are the seller's own, so this is not an independent replication. A correction to equal soil mass or a check that treated and control fields are interleaved is not possible, so a depth or location artifact is not ruled out.
- **Power.** Field-to-field spread is about 8.7 t/ha at an assumed correlation of 0.3. A new trial would need 2 × (2.8 × 8.7 ÷ 4.8)² = 52 fields per arm to detect 4.8 t/ha, and 297 to detect 2 [D].
- **Decision.** With L90 and U90 the one-sided 90% lower and upper bounds of the field-level difference: *go to M2* if L90 is at least 2.0 t CO2/ha/y; *stop for the $5 question* if U90 is below 4.8, or if starting carbonate explains the gain (adjustment at least halves the estimate and takes its lower bound to zero or below, as in the [reanalysis note](../microbial/reanalysis/README.md)); otherwise *hold*. Report separately whether L90 is at or below zero: then the claim is not established by its own data, which is not evidence of no effect. After *hold*, ask for the 300 later fields only with the owner's approval.
- **Expected outcome: hold.** With a standard error near 4.5 and the published 7.5, L90 is about 1.4 and U90 about 13.6 [D on A]. By true gain, at a standard error of 4.5 and before the carbonate test [D on A]:

| True gain, t/ha/y | go | stop | hold |
|---:|---:|---:|---:|
| 0 | 4% | 40% | 56% |
| 2 | 10% | 25% | 65% |
| 4.8 | 25% | 10% | 65% |
| 7.5 | 46% | 3% | 51% |

These are the [reanalysis note](../microbial/reanalysis/README.md)'s figures; a shifted-t check in `tests.py` agrees within one point. If *go* and *stop* both applied, *stop* wins for the $5 question: the effect would be real but too small for $5 at best-case prices, and would still matter for a $10 target. The script writes `verdict.csv` once data are present.

The earlier rule (stop if L90 is at or below zero) would have stopped a true 4.8 about 61% of the time [D]. For the score, p is now the chance of *go* or *stop* at all, taken as 0.2 [A]; M1 stays first unless p is below 0.04.
- **Back to the desk.** A bound above 4.8 t/ha/y: the note's silicate supply limit would then need rework.

### 2. L1: is there any idle carbide lime? (no laboratory)

- **After the reconciliation:** the thin-lime costs in this protocol ($5.1 to $16.9) are superseded; see the update above.
- **Status: partly done.** The [site search and its extension](../evidence/carbide_sites/README.md) read official figures. The most located is 0.56 Mt a year landfilled in Wuhai in 2025, in a category that also holds desulfurization ash. At least 1.08 Mt more of that city's "used" material went to reclamation fill with an unknown slag share. National unused slag is unknown (about 0 to over 20 Mt a year).
- **Kill mark: still open.** The evidence neither triggers it nor rules it out: the 0.56 Mt may exceed 0.4 if mostly slag, but no area is known. The go mark (0.8 Mt/y and 2,000 ha) is not met.
- **What is left.** Slag-only landfill and fill tonnage in Wuhai, and where it lies; bulletins for the other carbide cities (Ordos, Alxa, Yulin, Ulanqab, Bayannur, Ningdong, Xinjiang); any large unused source in a humid region. An arid find would no longer give $5.
- **Question.** How much lime is unused, on flat ground, and unwanted by cement kilns? Does the 68.7% a year natural carbonation figure describe deep piles?
- **Prediction.** No large idle site; the 68.7% comes from thin or shallow samples. Even 6 Mt/y of wet lime on 25,000 ha gives $5.1; $5 needs about 36,000 ha and 8.7 Mt/y [N]. The favorable cost is $9.4 at 2,000 ha and 0.8 Mt/y, and $16.9 at 500 ha and 0.4 Mt/y [D]. A [first short search](../evidence/carbide_sites/README.md) verified no large idle deposit; its lead is about 3 Mt moved from a Wuhai yard into two landfills.
- **Materials.** Start from that search's list. City solid-waste bulletins, environmental-impact reports, plant lists, free satellite images. Letters, sent only if the owner approves: to the authors of [two slag inventories](../evidence/wastelime/README.md) (sample depth, age, count) and to two registries (eligibility, deduction for lost cement use, price at 1 Mt/y).
- **Design.** List all carbide-lime producers. Take the largest and a random 30 of the rest. For each: pile area in three dated images, cover, and any stated outlet. A second reader repeats ten blind.
- **Measurements.** Area from images; tonnage only where height or an official figure exists. Images cannot identify lime, so require a document too.
- **Statistics.** If none of 30 random plants has idle lime, the 95% upper bound on the share is 9.5% [D].
- **Schedule and budget.** Remaining: about 1.5 months and $9,000 [A] (labor $7,000, images $2,000).
- **Decision.** *Go to L2* if one cluster has at least 0.8 Mt/y and 2,000 ha with no outlet. *Set aside* lime tilling, pools and the waste-lime capture stack if none above 0.4 Mt/y and 500 ha is found; a desk search cannot prove that none exists. *Hold* in between.
- **Back to the desk.** Documented 68.7% carbonation in samples deeper than 1 m.

### 3. E1: does one large alkaline effluent exist? (no laboratory)

- **Status: run, verdict hold** ([effluents note](../evidence/effluents/README.md)). The record screen could not be completed: the US query service throttled or refused large queries and the European register has no alkalinity field. One site was found that neutralizes excess lime with purchased acid before the sea, the Solvay soda ash works at Rosignano, Italy: about 19-26 kt CO2/y, inferred from permit acid tonnages, not measured. That straddles 24 kt and is far below the 61 kt (no fee) or about 180 kt that $5 needs; cost there is about $12-64, or $17-69 with a registry fee.
- **Left, needing a person.** That site's acid dosed to the outfall alone with a year of flow and alkalinity; acid use at other large soda ash plants; a hand-run regulator query. No contact has been made.
- **Question.** Does any coastal or large-river plant neutralize enough alkalinity with acid?
- **Prediction.** Probably none in US data. The [waters note](../waters/README.md) needs 61 kt CO2/y with no registry fee, about 180 kt/y with Puro's and 320 with Isometric's. On the same basis $20 needs about 24 kt/y [D].
- **Material.** The US [discharge loading tool](https://echo.epa.gov/trends/loading-tool/resources/about-the-data), which includes flow but holds only what permits require plants to report [S]; sulfate will be missing for any plant whose permit does not require it. Then European and Korean registers (not checked for these fields [U]).
- **Design.** Neutralized effluent no longer looks alkaline, so search for the acid's trace. If the acid is sulfuric, 24, 61 and 180 kt CO2/y leave about 31, 79 and 232 kt/y of sulfate [D]. Rank plants by sulfate, then chloride; remove mines, flue-gas scrubbers and seawater users; read the permits of the top 30.
- **Measurements.** Load, flow, pH, receiving-water flow, and any stated acid use. Non-reporters count as unknown, not zero.
- **Statistics.** A census, so no sample size. Test the filter on known alkali neutralizers and report the share found.
- **Schedule and budget.** Two months, $9,000.
- **Decision.** *Go to E2* (a year of titration on site) if one plant may exceed 180 kt/y. *Set aside* for the area searched if no reporting plant exceeds 24. *Hold* in between.
- **Back to the desk.** A plant above 180 kt/y whose acid is waste that would otherwise need limestone: the net gain falls to 0.41 [N].

### 4. S1: retired as a deciding test

- **What is already known.** Fine slag (under about 200 µm) releases 6.9-12.7 eq/kg within days in the laboratory. No 30-day yield for gravel slag in seawater was found; a 44-day test of 1-3 cm slag saw a crust form and release fall to 0.03-0.38 of the fresh rate. The checker judges gravel at 1-15% of 10.7 eq/kg at 30 days and 4-60% at ten years ([seawater note](../evidence/slag_seawater/README.md)).
- **Why it no longer decides.** With the haul charged, slag on a shore costs $132 documented, $34 central and $12 favorable ($163 / $42 / $14 with tonnes discounted), and fine slag in cooling water $86 central and $32 favorable ([challenge note](../challenge/README.md)). The shore cannot reach $5 at any share. $10 needs 6.9-8.4 eq/kg within ten years, which no 30-day result can bound. The earlier 1.75 eq/kg mark decides nothing.
- **If revived** (a haul that is truly free, or for science): unground converter and ladle slag, renewed seawater, abrasion, an endpoint far beyond 30 days, crust and metals measured. Nothing was found for ladle slag in seawater. No contact has been made.

### 5. L2: how much of an old lime yard has already carbonated?

- **Question.** What does a dumped pile take up by itself?
- **Prediction.** The model gives 0.4% of capacity in ten years for a 10 m pile, with a carbonated crust of about 4 cm. If it errs as it did for three real heaps, 4-10% [N]. The 68.7% a year figure implies nearly all. That figure is a model input with no stated depth ([wastelime](../evidence/wastelime/README.md)).
- **After the reconciliation:** below the $10 line; no core result brings thin lime to $10.
- **Priority.** Lowered earlier to rank 8: at an arid yard no result gives $5. A humid-climate yard would restore it.
- **Materials.** One yard found by L1 with dated placement. Needs the owner's agreement, a digging permit and a caustic-dust safety plan.
- **Design.** Eight holes to 5 m, two at random in each of four placement ages. Samples at 0-5, 5-10, 10-25 and 25-50 cm, then every 0.5 m: about 110 with duplicates and field blanks. Five fresh filter-cake samples give the starting carbonate. Seal cores at once.
- **Measurements.** Inorganic carbon by coulometry on all, working range [below 1 to 10,000 µg carbon](https://gcr.tamu.edu/instruments/coulometer.html) [S]; 1% conversion puts about 49 µg in 50 mg [D]. Thermogravimetry for portlandite on 40, X-ray diffraction on 10 (blind to amorphous phases and to roughly the last 1% [U]). Dry density and moisture on all, for mass per area. No flux chambers: one visit gives no yearly rate.
- **Statistics.** Hole-to-hole spread 0.8 of the mean [A, from the Consett heap]. With eight holes the one-sided 95% error is 1.895 × 0.8 ÷ √8 = 54% of the mean. A measured 15% or less therefore excludes 23%; proving more than 23% needs about 50% [D].
- **Schedule and budget.** Four months, $24,000: rig $4,800 (two days at [$1,800 plus $1,200](https://www.in.gov/idem/legal/files/rules_ustfab_20240425_scs_comments.pdf) [S, one US contractor]); assays $7,900 ([thermogravimetry $60](https://sse.tulane.edu/sites/default/files/2025-08/Tulane%20CBE%20Thermal%20Analysis%20Rates.pdf) [S], others [A]); travel, safety and contingency $5,500; labor $6,000.
- **Decision.** *Go to L3* at 10% or less. *Set aside* thin lifts on piles like this one when the pile is shown to exceed 23%, where the favorable 5,000 ha case passes $10 [D]. *Core a second yard* in between.
- **Back to the desk.** Carbonate well below 1 m in a dry, undisturbed pile: the diffusion model would be wrong.

## Low priority for the $5 question

One standard for both lists: **a test result alone does not bring its route to $5.** That is true of almost everything here, including L1's go mark, L2, W1 and H1 above; E1 is the conditional exception, and L1 could be one only by finding about 36,000 ha in a humid climate. The ranked tests differ only in that their routes can still reach about $10. The routes below stay above $10 on the notes' figures, so their tests score zero or little.

- **Humidity-swing chain** (chamber, sink column, ageing, rig; about $480,000 [N]): with free sorbent it still costs [$17](../enrich/plant/README.md). Ranked zero.
- **The amine graft test:** the $5.37 bound applies to a plant delivering CO2 at 15 MPa on purchased power and heat up to 120 C. Other uses were not costed. The test claims no cost result and keeps its scientific value. Ranked zero for this question only.
- **Tilling old slag or tailings:** [$40 and $51](../inplace/README.md) with every input favorable; the reconciled best-defensible figures are $24 and $41. A 12-month slag-ageing plot is useful as a baseline for any claim about placing slag.
- **Soda-lake brine (B1), run and set aside:** $5 needs a brine of at least 4.9 eq/L within 10 km of the sea; the strong ones are far inland, Magadi is $30 on paper ($49 with arsenic treatment), documented low-arsenic lakes cost $420-680, and the $9.7-11.8 case has no known site ([note](../evidence/soda_lakes/README.md)).
- **Slag in seawater (S1):** $12 (shore) and $32 (cooling water) at best with the haul charged; p 0.02.
- **Deposition plots at Mount Keith:** [$11.6](../minerals/deposition/README.md) at best; the mine is idle.
- **Ocean iron:** [$78](../iron/README.md) with every unmeasured factor at its best and the others at values measured more than once; storage is class B at best.

Three entries are within $10 but above $5, so they keep a small score. **Enzymes on tailings (C4):** [$8.8](../catalytic/README.md) at best, on an assumed effect. **Contactor sheets and lime lagoon (C2):** the [waste-lime stack](../levers/README.md) is about $39 now and $7.3 only if both work and every other lever does too; unused lime is also needed. **Phosphate (O2):** a stacked case passes $5 ($4.71) if the exported carbon-to-phosphorus ratio is [355](../iron/macronutrient/README.md), a value seen only in search excerpts [U]; it needs above about 333, and one opened budget reaches 177 (text about 220). Adding phosphate should lower the ratio, and storage is class B.

## What each kind of evidence proves

| Evidence | Establishes | Does not establish |
|---|---|---|
| Desk (M1, L1, E1) | whether data, tonnes or a site exist on paper | access, present condition, any removal |
| Bench (H1, M2) | a rate or yield under set conditions | field rate, cost, additionality |
| Cores (L2) | what one site did unaided | other sites, or the effect of treatment |
| Boxes and plots (L3, L4, M3) | net gain at one place in one or two years | cost at 5,000 ha, durability, credit |
| Monitored project | tonnes under one protocol | $5, unless every cost is audited |

A pass buys only the next stage. No test here counts as a tonne removed.

## Limits

The p, gate and reach values are one AI's judgment, with no expert review; change them in `tests.py` and rerun. Both the catalytic and microbial notes have now been checked. The microbial checker puts the chance of a real effect of 0.5 t/ha/y or more at about 10%, so M1's p of 0.4 may be generous; even at 0.1 it would score 50 and stay first [D]. Prices will differ by country. All budgets and durations are rough assumptions, and no laboratory, site owner, company, registry or author has been approached.

## Independent check (31 Dec 2026, second AI session)

An AI check by a different model, not expert review.

**Held**
- `tests.py` reproduced `tests.csv` as received. It imports no other note; a before-and-after listing of modification times showed nothing outside this folder changed.
- The sample-size and detection arithmetic in all five protocols: M1 t values, 52 and 297 fields; L1 9.5%; E1 24 kt and sulfate loads; S1 ±32%, 9.2 and 1.4 eq/kg; L2 54%, 15%, 50%, 49 µg carbon and $24,200. The stated methods can resolve these differences in principle (titration error and hole spread are assumptions).
- Test 1's dataset exists, is open (CC BY 4.0) and is named by the paper; file sizes match.
- The ranking rule, probabilities and reach values were left as the author's judgment, except as below.

**Corrected (old -> new)**
- Thin-lift lime, after the in-place note's verifier fix: $5.2 -> $5.1 (25,000 ha); $7.4 -> $7.3; 500 ha $17.7 -> $16.9; "$10 near 2,000 ha" -> $9.4 there; L2 values 7.2/9.5/16.3 -> 7.1/9.3/16.0.
- L2 "need for $5: pile below 5%" -> not reachable at 5,000 ha at any baseline.
- L1 and E1 "stop" -> "set aside": a desk search or permit data cannot show absence. L1 now builds on the existing site search.
- Old slag and tailings $42 and $54 -> $40 and $51 (reconciled $24 and $41).
- "Best stack stays above $20" for sheets and lagoon -> $7.3 with every lever; C2 score 0 -> 0.36.
- "Highest C:P seen is 177" -> 355 unverified, stacked case $4.71; phosphate removed from the zero list.
- S2 5 -> 12 months, $40k -> $55k; S3 6 -> 12 months (the Korea note says 1-3 months is too short; applying a year to these is our extension).
- C4: catalytic note now checked; scale 0.003 -> 0.5 Mt/y.
- M1: table kill mark "no gain with the field as the unit" -> lower bound at or below 0, matching the protocol; expected verdict is *hold*. The microbial note's check arrived during this one and changes no number used here.
- M1: a download needs the owner's approval, not "nobody". Amine-test paragraph made precise about what the $5.37 bound covers.

**Could not check**
- Whether the field file labels fields: no file was downloaded or opened.
- L1 sources beyond the bulletins already opened by sibling notes (impact reports, plant lists, imagery, registry answers); European and Korean discharge registers; E1's US page was opened but not the data itself.
- The coring, assay and thermal-analysis price pages; labor rate and other budgets.

**Did the top five change?** No: M1, L1, E1, S1, L2, with the same draw shares (100, 100, 98, 88, 40%).

**Update, 31 December 2026 (same checker, later).** M1 marked ready but not run; L1 partly done, kill mark open; L1-L4 lowered for the arid-site result (p: L1 0.55 -> 0.35, L2 0.3 -> 0.2, L3 0.6 -> 0.45, L4 0.5 -> 0.35; reach 1.8 -> 0.6, L3 2.8 -> 1 [A]). **The top five changed:** M1, E1, L1, S1, B1; L2 fell from fifth to eighth. This replaces the "did the top five change" answer above, and the field-label item under "could not check": the reanalysis note read the record's summary, which lists a field identifier.

**Referee points, 31 December 2026 (same checker).** (1) Accepted: the 61% arithmetic holds; M1 now uses the L90/U90 rule, p 0.4 -> 0.2, score 200 -> 100, rank unchanged. (2) Accepted, with one addition: S1's $7.1 also assumes the haul is free. The ranking is stated as a $10 ranking, a pass table was added and one standard applies to both lists. (3) Accepted. Top five unchanged: M1, E1, L1, S1, B1.

**Seawater update, 31 December 2026 (same checker).** S1 retired as a deciding test after the checked seawater and challenge notes (p 0.5 -> 0.02, rank 4 -> 10). New top five: M1, E1, L1, B1, W1. E1 and B1 are in progress elsewhere and no result of theirs is used. The sweep and biochar notes add no test here. The [roadmap](../roadmap/README.md) reuses these tests with marks reset for its own targets, which it states, but it still lets a 30-day S1 result decide (0.9 and 2.5 eq/kg), which conflicts with the retirement above; that folder was not edited.

**Desk-test outcomes, 31 December 2026 (same checker).** E1 run: hold; p 0.4 -> 0.2 [A], remaining $9k -> $5k, E2 gate 0.2 -> 0.1. B1 run: kill, set aside; score 0. New top five: M1, L1, E1, W1, H1.

**Reconciliation update, 31 December 2026 (same checker).** Added the update section and `after_reconciliation.csv`; `tests.csv` is unchanged. Top five: M1, E1, L1, W1, H1.

**Microbial rebuild, 31 December 2026 (same checker).** M1, M2 and M3 moved below the $10 line in `after_reconciliation.csv`; `tests.csv` unchanged. New top five: E1, L1, W1, H1, C2.

**Three more rebuilds, 31 December 2026 (same checker).** E1, H1 and W1 restated from the effluent, leachate and river-fines rebuilds; H1 and W1 moved below the line; `tests.csv` unchanged. New top five: L1, E1, C2, C4, L3.

- Pool figures replaced from the checked [pools note](../pools/README.md); $2.7-6 withdrawn, L1 p 0.1 -> 0.05 [A], L3 below the line.

- Tailings, ocean, biomass, lime-yard, looping, ash and cooling-water rebuilds applied to the update at the top; C4, D1, D2, O1 and O2 moved below the line.

- All-levers waste-lime stack rerun ($19.6; $7.3 withdrawn); L1 and C2 moved below the line.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- **Lime pools, restated in 2025 dollars.** These replace the pool costs quoted in this note, whose pond prices mixed dollar years. Favorable unlined: $13-41 humid, $22-49 dry (was 13-35, 22-44). Favorable lined, humid: $113-166 (was 77-138). Central, unlined to lined: $124-398 humid, $268-542 dry (was 124-295, 268-439). The uptake needed for $10 and $5 stays at 163 and 511 t CO2/ha/y ([pools, later finding](../pools/README.md#later-finding-dollar-basis-31-dec-2026)).
- **Tailings tests.** Enzymes on tailings (C4) are $33 at best on paper, not $8.8, and deposition plots at Mount Keith are $33, not $11.6 ([tailings rebuild](../replication/tailings/README.md)). Neither can open a route at $10.
- **Slag in seawater (S1).** Ground slag in a power-station or steelworks outfall is now rebuilt at about $168 central (range 122-332; $191 with the time charge) and $39 favorable (33-83; $44), not $86 and $32 ([cooling-water variant](../replication/reconcile_slag/README.md#the-cooling-water-variant)).
- **Lime slurry pools.** The checked figures ([pools](../pools/README.md)) are now quoted in the update at the top; L3 moved below the line.
- **E1, H1 and W1 in the older tables.** Their costs and thresholds are replaced by the [effluent rebuild](../replication/effluent/README.md), the [leachate rebuild](../replication/leachate/README.md) and the [river-fines rebuild](../replication/riverfines/README.md): about 281,000 t a year at one site for $5, not 61 / 180 / 320 kt/y, and $27-87 at the one works found; $13-17 for leachate, not 7.3; $25-43 for river fines, not 10. The update at the top already says so.
- **Waste-lime stack (test C2).** The $39 quoted for it is now $77 at best, all-in ([resin and film](../replication/reconcile_lowest/README.md)). The $7.3 case with every untested step was not rebuilt.
- **Shore slag.** The final figures are about $33 favorable (18-126) and $130 central ([slag reconciliation](../replication/reconcile_slag/README.md)), and the update at the top now quotes them. No ranking changed.
- (1 Jan 2027 session) **Test M1 has been run, with no registered verdict.** The script stopped on its own design check because one field, QT-PV, holds both treatments ([re-analysis](../microbial/reanalysis/README.md)).
- (1 Jan 2027 session) **The data do not decide.** Exploratory field-level analyses of the same file give a gain of 1.46 t CO2/ha (95% -12.4 to 15.3), against the article's point-level 7.4, and the route does not pass the $20 expected test ([field check](../microbial/fieldcheck/README.md): about $1,030 per net tonne, a paper case resting on priors).
- (1 Jan 2027 session) M1's "ready, not run", "needs one approved download" and "still worth running" are out of date. No mark was met even in the exploratory runs (lower bound -7.05, far below the 2.0 go mark that gates M2; upper bound 9.97, above 4.8 and 0.9).
- (1 Jan 2027 session) **For the $20 target this list is superseded** by [tests_e20](../tests_e20/README.md): no listed check has more than about a 1% chance of leaving a durable $20. This list stands for the $5 question.
- (1 Jan 2027 session) **Expected cost at real sites.** Rosignano is expected to cost $497 per net tonne ($27 only at best with consent), for about 760 expected net t a year; no documented site passes $20 ([site note](../effluent_sites/README.md)). A $20 expected cost needs about 374,000 net t a year at one works at the judged consent odds; the largest documented stream is worth 32,200 net t ([site note](../effluent_sites/README.md)).
- (1 Jan 2027 session) **Size of a passing wastewater works, one conversion.** The sizes quoted for $20 are on three bases: 905,000 t CO2-eq a year of alkali destroyed, about 602,000 net-equivalent, and about 356,000 net at full grant (374,000 in the site note). The search for such a works has been done: the largest documented is 48,400 t CO2-eq and no sector reaches it, which makes it very unlikely, not proven absent ([size of the alkali resource](../alkali_bound/README.md)). *Corrected, 1 January 2027:* 905,000 t is at the earlier consent odds; at the settled odds an expected $20 needs about 1.06 million t CO2-eq a year (0.90-1.8 million; [consent note](../consent_e20/README.md)).
- (1 Jan 2027 session) **Consent odds settled; wastewater figures moved.** Rosignano is now about $605 per expected net tonne (500-1,130), about 400-410 t a year, not $497 and 760. An expected $20 needs about 1.06 million t CO2-eq a year of alkali at one works (0.90-1.8 million), not 905,000; paper works of 100,000 and 200,000 t a year come to $101 and $56 ([consent note](../consent_e20/README.md)).
