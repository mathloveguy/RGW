# Two alkalinity projects that really operate: do they meet 20 % of a machine's cost?

> **Later finding (2 January 2027, source audit F):** the cited [tender notice](https://ted.europa.eu/en/notice/198554-2016/pdf) for Norwegian river stone gives the contract as 29 August 2016 to 30 June 2018, so with stone at $55 (35-90) instead of $80 (45-130) a scratch rerun gives (c) $3,000 instead of $3,330, still a wide miss; the three Halifax batch yields (1.08, 1.15, 1.05) were not on the registry page, so the central 1.05 is not verified; the carrier tariff's basic rate excludes "waste and cargo classified as waste" ([audit findings](../evidence/verification_s20/findings_f.md)).

AI desk work, 2 January 2027. Nothing was measured by us, nobody was contacted, no expert has checked it. A second AI session checked and corrected it the same day ([end](#independent-check-2-january-2027-second-ai-session)).

**No. Resting partly on judged [A] and derived [D] inputs, an established operation is expected to cost $532 a net tonne at the Halifax outfall (53 % of a machine's $1,010; limit $202), $1,450 in Nova Scotia's rivers (143 %) and $3,330 in Norway's (416 % of $799; limit $160) (about $3,000 on a stone price of $55; see the line above).** If everything works as central values say, Halifax costs $293 (29 %), close to its $272 contract price. It still misses. Supply shown at or below 20 %: **0 t a year**.

2025 dollars per net tonne of CO2 from air, storage class A; capital at 7.5 %; no credits. Tags: [M] measured and reported, [S] stated in a page opened, [N] sibling note, [D] computed by [`operating_s20.py`](operating_s20.py), [A] judged. Design and expected result were [written first](design_first.txt).

## Results

| | Limit | (a) Floor | (b) If it works | **(c) Established, expected** (80 % range) | (d) Counting the road | Net t a year in (c) |
|---|---:|---:|---:|---:|---:|---:|
| Halifax, contract size (26,000 t of feed a year) | 202 | 154 | 293 (29 %) | **532 (53 %)** (430-662) | 595 (59 %) | 17,400 |
| Halifax, present size (7,500 t) | 202 | 235 | 428 (42 %) | 803 (80 %) | 1,020 | 5,030 |
| Nova Scotia rivers, contract size | 202 | 248 | 1,040 (103 %) | **1,450 (143 %)** (893-2,920) | 1,550 | 9,560 |
| Norwegian rivers, measured yield | 160 | 521 | 2,470 (309 %) | **3,330 (416 %)** (1,980-6,780) | 4,070 | 1,350 |

The floor takes every input at its best end. In Norway (b) uses 0.084 net t per t, the mean of the spread that (c) averages; the one measured season gave 0.052 ($3,970). The chance of never being established, 0.5 [A], enters (d) only.

**The machine's cost in Nova Scotia.** The $1,010 is Quebec's. That plant is gas-fired and needs little power: contracted wind power moves it only to $1,020, plain grid power to $1,160 (limit $233) [D on A]. It is a fair stand-in.

## What the Halifax records say

- **The magnesia is probably almost free at the works.** The operator's [December 2026 statement](https://storage.googleapis.com/isometric--production--eu--public-documents/spl_1H4RJ0NBR1S0JKNR/prj_1H502CZZH1S0VMYW/pjd_1MACYT0N51S068N6/ghg_statement_report.pdf) says its waste status was shown by purchase records and an affidavit of no compensation in kind, and that a "tipping fee" changed (figure redacted) [S]. The [registry's rule](https://registry.isometric.com/module/ghg-accounting/1.1) asks for that evidence where "no payment was made for the material, or only a 'tipping fee' is paid", and defines the fee as what the project pays the producer for collection [S]. That this rule was the one used is our inference [D]; another would allow a price. [calib_e20](../calib_e20/README.md) assumed about $190.
- **What it is.** Semi-calcined magnesium oxide made from magnesite in Navarra; the project document names Magnesitas de Navarra's Zubiri works as the processing site and reports about 57.5 % MgO in a sample [S]. A [2023 paper](http://www.elsevier.es/en-revista-boletin-sociedad-espanola-ceramica-vidrio-26-articulo-sustainable-magnesium-phosphate-micromortars-formulated-S0366317523000110) says the company collects 40-50 kt a year of low-grade MgO by-product [S]; that this is the project's material is our inference [D]. That is 1.5-1.9 times the contract-size feed. The project document's counterfactual speaks of material "with limited use for up to 40,000 metric tonnes" [S] and states no period.
- **Whether it is waste is the weak point.** The December 2026 statement also says the supply partner re-confirmed the material as a co-product of magnesia production, and still classes it as waste [S]. A [company presentation](https://catedraacerinox.uca.es/wp-content/uploads/2023/03/7.-I.-X.-Garcia-A.-Alfocea-rr.pdf) lists about 5,500 t of by-product powders among its average sales [S], so some of it has buyers. If the registry or a buyer of credits treated it as a product, its kiln CO2 would be charged.
- **Magnesia charged as a product removes nothing.** With its kiln's CO2 (0.67 t per t from the stone [D], 0.25 from fuel [A]), the net is slightly negative.
- **Tonnes.** 9,005 credits [S] for [10,200 t dosed](https://www.planetarytech.com/projects/nova-scotia/) [S]: 0.88 per tonne so far, dates not matched. Dosing is measured; uptake is modeled.
- **Dose limit.** In [2025](https://storage.googleapis.com/isometric--production--eu--public-documents/spl_1H4RJ0NBR1S0JKNR/prj_1H502CZZH1S0VMYW/pjd_1KCPS2BK11S0T23J/monitoring_and_operations_report.pdf) dosing was cut to 24 kg a minute after vanadium readings above a guideline; no link to dosing was shown [M, S]. That rate gives about 10,000 t of feed a year per outfall [D], so contract size needs about three of the station's four outfalls [D].
- **Host.** In September-October 2026 the cooling pumps ran at the project's request [S]. No closing date was found.
- **Permit.** The approval in the project document ran to September 2025 and caps suspended solids at 40 mg a litre [S]. Its present status was not found.

## Halifax by line

| Line | Allowed | (b) | (c) | calib_e20 | Brucite ore (b) | Brucite ore (c) |
|---|---:|---:|---:|---:|---:|---:|
| Alkali, freight, grinding | 110 | 152 | 244 | 347 | 324 | 630 |
| Crew and overhead | 30 | 62 | 129 | 52 | 54 | 99 |
| Plant with upkeep | 12 | 15 | 36 | 26 | 35 | 73 |
| Monitoring, registry, host, permits | 45 | 64 | 122 | 60 | 70 | 137 |
| **Total** (allowed includes reserve 5) | **202** | **293** | **532** | **484** | **484** | **938** |
| Net t per t dosed, after the wait | | 0.89 | 0.70 | 0.88 | 0.52 | 0.35 |

**What decides: freight, then many small risks.** Freight alone takes $135 in (b) and $180 in (c). A [carrier's tariff](https://cms-resources-eua.one-line.com/sites/eua/files/tariff/2026-01/TAWB%20Canada%20%26%20Mexico%20Tariff%20rates%20.pdf) is $1,750-2,300 a box from Valencia, $81-91 a tonne before surcharges [S, D]; we use $120 door to door [A]. From (b) to (c) ([gap.csv](gap.csv)): staff, monitoring and host +60, credit withheld +47, uptake, wait and emissions +39, outages +38, a price asked for the waste +34, other +21.

**Contract price against (b): $272 and $293.** (b) equals the price if the feed arrives for $116 a tonne, about the freight alone. Near-free magnesia therefore explains most of the gap calib_e20 left: its own rebuild falls from $484 to about $286 at $15 a tonne. The price suggests costs near (b), without the risks in (c). It is not proof: no account is published.

**Brucite's $938 against $532.** Brucite must be bought and ground, and nets half as much per tonne. With magnesia's net tonnes it would be $469; with the waste's delivered cost as well, $399 ([reconcile.csv](reconcile.csv)).

## Could Halifax pass?

- No single change passes. Feed delivered free still gives $287 in (c).
- **A kinder reading still misses.** With cost lines as in (b) (their spreads lean upward), outages of 0.75-0.95 (most likely 0.90, not the first-operation 0.82), tonnes as credited so far and no early closure, (c) is **$420 (42 %)**; with free feed at the works $358; with free feed and $30 freight $226.
- With net tonnes as in the record so far, (c) is $464.
- With free feed from the region (freight $30), (b) is $175, but (c) is $330.
- **One combination passes: $188 in (c)**, with 100,000 t a year (the operator's figure for all four outfalls), free, at $30 freight. No such source was found, so this is not a pass. It is a what-if: 100,000 t is twice what the supplier is reported to collect, and Spain is not a $30 haul.

**Search for a second free alkaline waste near an outfall:** the author's notes record no targeted search. The checker ran one web search (Nova Scotia, New Brunswick, Quebec residues): no volumes and no ready feed; one lead, asbestos-mine waste in Thetford Mines, Quebec, which would need processing. This is not a survey.

Before the stable state: about five sites with five years of record [A]; one operates. To show first: a lasting waste classification, a source near the coast, an operating permit, and a price paid.

## Rivers

- **Yield decides.** Kvina gave [76.69 credits for 1,480 t](https://isometric.com/writing-articles/how-the-worlds-first-river-alkalinity-enhancement-credits-were-quantified) of extra limestone, 0.052 t per t [D on S]. No Nova Scotia yield is published, and [its project](https://registry.isometric.com/project/prj_1K09XZV1B1S023XT) expects first credits in 2027 [S]. We use 0.13 [A]. A [preprint model](https://janeway.cdrxiv.org/repository/object/539/download/642/) of large rivers gives 0.27-0.35 [D on S]; chemistry allows 0.44.
- **A yield of 0.30 no longer reverses the verdict.** In Nova Scotia it gives $458 in (b), equal to the contract price, and $684 in (c); 0.44 gives $469. At 0.30 even free stone misses, in both countries.
- **Cost of dosing.** Our lines come to $135 per tonne of stone in Nova Scotia and $206 in Norway; Agder's programme works out at about $195 [N]. The preprint's implied $34 takes stone at $4 and leaves out labor. A [Norwegian tender](https://ted.europa.eu/en/notice/198554-2016/pdf) with [stated values](https://ted.europa.eu/en/notice/303275-2016/pdf) gives NOK 690-980 a tonne delivered in 2016, or half that, depending on the years covered [D on S].
- **Dosers that already run** (a tenth of plant and crew charged): Norway $2,190 in (b), or $403 at a yield of 0.30.
- **Tonnes.** The contract would need 85,000 t of stone a year at 0.13; all of Agder uses [about 20,000](https://www.statsforvalteren.no/nb/agder/nyheter/2026/08/vi-ma-sikre-friske-vassdrag-ogsa-i-fremtiden/) [S].
- The $458 price implies a yield near 0.30, a lower cost than we could document, or a loss.

## Limits

- **Weakest inputs:** the magnesia's price (inferred, redacted) and its waste status; freight [A on S]; for rivers, the Nova Scotia yield [A].
- (c) assumes the supplier keeps selling it as waste, about half or more of its yearly flow; nothing shows this.
- Many spreads are judged ([inputs.csv](inputs.csv)). Taxes, land and harm to sea life are not priced.
- The author changed no input after the first run; side rows were added. The checker changed one (below).

`python3 -I operating_s20.py` (200,000 draws, seed 20261231; side rows 40,000) also writes [results.csv](results.csv), [budget.csv](budget.csv), [changes.csv](changes.csv), [checks.csv](checks.csv), [ratios.csv](ratios.csv) and [ledger.csv](ledger.csv). [sources.csv](sources.csv) lists pages opened and refused.

## Independent check (2 January 2027, second AI session)

**Reruns:** identical twice. **Still no case meets 20 % on (c).**

**Changed.**
- Norway (b): $3,970 -> $2,470 (a change that lowers a cost). It stood above (c) because (b) took the single first season (0.052) while (c) averaged a spread with mean 0.084. Both now rest on the same spread; (c) is unchanged.
- The supply was read as 40,000 t, once, lasting 1.5 years. The supplier is reported to collect 40-50 kt **a year** (kinder). The registry statement calls the material a co-product and the supplier sells some by-product powder (harsher).
- Added rows in changes.csv: the kinder reading, $190 feed ($738), 45,000 t a year ($462).

**Is (c) too harsh?** The path from $293 to $532 is mostly fewer net tonnes (22,000 to 14,100 a year, wait charged). No risk of never becoming established is in it, and early closure adds only $13. Three things lean harsh: cost spreads that mostly run upward from (b); outages drawn from first operations; and net t per t of 0.70 against 0.88 credited so far (dates and waiting differ). The uncertainty discount and the particle-sinking low end may overlap slightly. The headline keeps $532; $420 is the kinder bound.

**Against calib_e20.** Its $484 (working) and $548 (with uptake failure and early stops, contract size) use magnesia at a mean $190 at the works and no outage or withheld credit. At the same price this note's (c) would be $738: it is much harsher per unit, and lower only because it takes the feed as nearly free.

**Not checked:** river dose costs, the tender, the C0 variants beyond their arithmetic (the $1,010 used gives the lower, stricter limit), Nova Scotia Power's plans for the station, and the permit after September 2025. Opened: project document, December 2026 statement, waste rules, presentation, Kvina article, project page, the 2023 paper. One copy of a thesis-type paper refused access (403) and was not sought elsewhere.

**What would settle most of the rest:** the project's LCA inventory sheet on feedstock sourcing, with the supplier's July 2026 inventory document and the fee paid: price, tonnage a year, other uses.
