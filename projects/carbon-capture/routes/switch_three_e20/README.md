# Three removal switches the sweep missed: kept regrowth, wild grazers, wolves (E20)

**AI model results from desk work. Nothing measured; nobody contacted; no expert review.** All are class C storage (decades only, **not durable removal**) and **paper cases**.

**Result.** None of the three beats early savanna burning (expected $46 per net tonne, [fire_evidence_e20](../fire_evidence_e20/README.md)). Keeping regrowth costs an expected **$74** in Queensland and **$66** in Acre; for Serengeti grazers and for wolves **no figure can be carried**, because there is nothing to buy.

Checked and corrected by a second AI session (end of page); the first version gave Queensland $41 and wolves $25.

2025 US dollars per net tonne of CO2. "Expected" is all discounted spending over all discounted tonnes in 200,000 draws, refusals and failures included; only carbon standing at year 30 counts. Floor: every input at its good end, no failure or refusal. Central: works and is allowed. Tags: [S] source opened, [D] derived, [A] judged, [U] search extract. Rebuild from this folder: `python3 -B switch_three.py`.

| Switch and place | List's floor | Floor | Central | Expected | 10th percentile | Draws at $20 or less | Additional? |
|---|---:|---:|---:|---:|---:|---:|---|
| (a) Keep young regrowth, Queensland grazing land | 1.20 | 2.83 | 62.9 | **74.4** | 39.5 | 0.5% | about a third [D/A] |
| (a) Keep secondary forest, Acre, Brazil | - | 6.76 | 44.3 | **66.3** | 42.7 | under 0.1% | about 60% [D/A] |
| (b) Wildebeest, Serengeti: illustration, not carried | 0.89 | 0.83 | 31.3 | (46.2) | 15.8 | 16% | nothing to buy |
| (c) Wolves, boreal forest: illustration, not carried | 0.26 | 0.12 | 4.34 | (24.8) | no removal | 9.3% | nothing to buy |

## (a) Stopping re-clearing

**What is paid for.** An owner is paid for 30 years not to clear regrowth that already stands. Only growth after signing counts. The standing stock is an avoided emission and earns nothing.

**Difference from [standing_e20](../standing_e20/README.md).** That note pays to turn pasture into forest: establishment first, then growth from zero. Here there is no planting, but more doubt whether the patch would have been cleared anyway.

**Queensland.** The state maps 92,311 ha and 97,090 ha of clearing in vegetation under 15 years old in [2022-23](https://www.qld.gov.au/environment/land/management/mapping/statewide-monitoring/slats/slats-reports/2022-23-slats-report/statewide-breakdown) and [2021-22](https://www.qld.gov.au/environment/land/management/mapping/statewide-monitoring/slats/slats-reports/2021-22-slats-report/statewide-breakdown) [S], against [3.9 million ha of such cover in 2018](https://www.qld.gov.au/environment/land/management/mapping/statewide-monitoring/slats/slats-reports/2018-baseline) (preliminary) [S]. That is about 2.5% a year, so 47% of a young patch is never cleared in 30 years. But cleared patches grow back: counting growth since the last clearing, unpaid land holds about **70%** of the growth that paid land does [D]. Land cleared every 10 years would hold 32%. Owners will first offer land they never meant to clear, so the range runs to 92% [A].

Brigalow regrowth gains [3.3-5.5 t CO2e a hectare a year](https://www.qld.gov.au/environment/plants-animals/habitats/regrowth/regrowth-guides/brigalow/brigalow-carbon) [S]; a 50-year model gives about 1.4 [U]; we use 2.5 (1.0 to 5.5). Cleared brigalow is good grazing, an animal on 3.6-5.9 ha [U], so income given up is set at US$4-25 a hectare a year (middle 11) [D on U]. A Queensland study found [A$2-4 per tonne offsets the loss](https://connectsci.au/rj/article/38/3/319/73076/Implications-of-retaining-woody-regrowth-for) [S, abstract] on a moderate weaner property, and more on finishing land.

**Law and the real scheme.** Most clearing (77%) is on land where the state does not regulate it, and the last official credit method for exactly this, [avoided clearing of native regrowth](https://cer.gov.au/schemes/australian-carbon-credit-unit-scheme/accu-scheme-methods/avoided-clearing-native-regrowth-method-closed), closed on 31 March 2025 [S]. It asked for two past clearings and a right to clear again. Regrowth over 15 years old can become regulated [U], which would make later years less additional.

**The published criticism.** A study of [182 Australian regeneration projects](https://phys.org/news/2024-03-forest-regeneration-offset-carbon-emissions.pdf) found almost 80% with negative or negligible change in tree cover, mirroring land outside them [S]. Those projects reduce grazing rather than stop clearing, so it does not transfer directly, but the fault, paying for what would happen anyway, is the one that decides this case.

At 85,000 enrolled hectares the expected supply is only 0.012 Mt a year.

**Acre.** The same model as standing_e20 without planting gives $66 against its $58: no planting to pay for, but an existing stand that is cut (8% a year) and regrows would hold about 38% of the growth anyway [D]. Dearer land rent and Amazon re-clearing outweigh faster growth.

## (b) Wild grazers

[Holdo and others](https://journals.plos.org/plosbiology/article?id=10.1371/journal.pbio.1000210) fitted a model to Serengeti records: after rinderpest ended, wildebeest grazed off fuel, fires shrank and trees spread, a sink of 0.4-0.7 t carbon a hectare a year [S]. The sink is **modelled, not measured**: tree carbon from tree density, soil carbon from a soil model.

Nobody can add animals: the recovery has happened, and the herd is reported limited by food [U]. One could only pay to guard it. The guarding cost (US$0.8-8 a hectare a year) has no opened source; the list's own cost page would not open. We judge 2-50% of the sink to depend on extra money, and a 40% chance that the effect is not there.

**Ruling: nothing can be bought, so no figure is carried.** The $46.2 multiplies an assumed share (2-50%) by an assumed cost; doubling the cost gives $86.6.

## (c) Wolves

**The published effect is an estimate for one island park.** [Wilmers and Schmitz](https://bpb-us-e1.wpmucdn.com/sites.ucsc.edu/dist/0/1412/files/2016/10/Wilmers_et_al-2016-Ecosphere.pdf) combine moose-exclosure plots on Isle Royale with a predator-prey curve (about 2 moose a square kilometre without wolves, 1.3 with). The result is a partial budget of 24-52 g of carbon a square metre a year, and a **loss** of 30-103 in Yellowstone's grassland [S]. Forest carbon with and without wolves was not compared. The authors call the figures approximations.

**It cannot be bought there or elsewhere.** Nineteen wolves were released on Isle Royale in 2018-2019 for other reasons, and moose have since fallen by about three quarters [U]. Most boreal forest already has wolves [A]. Where people hunt, the chain breaks: in [south-central Sweden](https://www.frontiersin.org/articles/10.3389/fevo.2020.577963/full) hunters cause most moose deaths, moose were more abundant inside wolf territories, and browsing was no lighter [S]. Norwegian clear-cuts add that [about two thirds of the warming avoided is offset by brighter ground](https://eos.org/research-spotlights/munching-moose-cool-forest-floors) [S].

**The $25 is arithmetic, not evidence.** The sum follows E20 (all cost over all tonnes), and with 90% of draws empty it is still low only because the cost per hectare was set at $0.05-3 without a source. The 40% chance of an effect and 25% of permission have none either. A 10% chance gives $99; a dear moose hunt $49. Compensation, opposition and decades of upkeep sit in one guessed line.

**Ruling: no figure is carried.**

## What carries the figures

| Input | Switch | What would settle it |
|---|---|---|
| Share that would be kept anyway | Queensland | clearing records by patch for enrolled against matched properties. None kept: $26; the first version's 10-80%: $51; three quarters: $105; 90%: $262 |
| Grazing income given up and growth | Queensland | property budgets and plots. Growth at the state guide's range: $51; income halved: $51 |
| Share of the growth that would exist anyway | Acre | same records. 5-35%: $50; half: $83 |

Expected cost here barely depends on refusal, because little is spent before it.

## Verdict

- **Regrowth:** a real activity with mapped clearing, but at $66-74 it is no improvement on [standing_e20](../standing_e20/README.md) or savanna burning.
- **One narrow lead:** land proven to be cleared about every 10 years, with no owner signing land they would have spared, gives $38.8. No area or owner behaviour of that kind was documented, so it is a sensitivity, not a design.
- **Grazers and wolves** cannot be bought.
- **"Lowest in the study" can be said of none of them.**

## Changed after a first result, and limits

In the first session no input behind a headline changed after the first run; the checker's changes are below. Added afterwards: the Queensland clearing-rate derivation (it agreed with the share of 0.5 already set), and two harsher sensitivity rows (lost hunt, doubled guarding). Probabilities of effect, permission and dependence are judgment ([inputs.csv](inputs.csv)). Several list sources would not open ([sources.csv](sources.csv)). Losses after year 30 are not priced. All figures are in [results.csv](results.csv).

## Independent check (1 January 2027, second AI session)

**Confirmed.** The first version re-ran byte-identical. Only growth after signing counts, as in standing_e20; the standing stock earns nothing. Cost over tonnes follows E20.

**Changed, after seeing the first results.**

| Item | Before | After | Why |
|---|---|---|---|
| Queensland, share kept anyway | 10 / 50 / 80% | 32 / 70 / 92% | regrowth after each clearing was left out; owners choose what to enrol |
| Queensland, grazing income, $/ha/year | 3 / 8 / 18 | 4 / 11 / 25 | the growth figure is for brigalow, which carries about twice the stock assumed |
| Acre, share kept anyway | 10 / 25 / 50% | 20 / 38 / 55% | same sum at 8% a year |
| Grazers and wolves | $46.2 and $24.8 | not carried | nothing to buy; costs and chances unsourced |

Queensland **41.0 -> 74.4** (central 31.4 -> 62.9, floor 1.94 -> 2.83); Acre **57.7 -> 66.3** (central 36.7 -> 44.3, floor 6.03 -> 6.76).

**For the summary page:** Paying owners to keep young regrowth is a paper case at an expected cost of about $74 per net tonne in Queensland and $66 in Acre, stored for decades only, mainly because much of it would stand anyway; wild grazers and wolves offer nothing that can be bought.
