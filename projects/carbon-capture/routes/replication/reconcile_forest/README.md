# Settling the cost of removal by forest regrowth

> **1 January 2027, later finding:** with measured survival the expected cost is about $77 (51-114) in Acre, $117 in Pará and $29 on modeled land, not $63, $96 and $24 ([standing note](../../standing_e20/README.md)). Details are in dated lines at the end of this note.

**This is class C storage: carbon in living forest, for decades. It is not durable removal and must not be added to 1,000-year supply.** 31 December 2026, checked and corrected by a second AI session on 1 January 2027 ([what changed](#independent-check-1-jan-2027-second-ai-session)). AI reconciliation of AI desk estimates: nothing measured, no expert review. 2025 US dollars per net tonne of CO2. Tags: [S] read in the source, [D] derived, [A] assumed, [N] from a sibling note, [U] unverified.

## Settled answer

1. **On priced pasture in the Brazilian Amazon the expected cost is about $63 in Acre and $96 in Pará.** Neither passes $20. Prices are official zone averages; no site is contracted.
2. **On the cheapest land of a global model it is about $24** (paper case). It straddles $20: $18-24 depending on accounting, and $28-30 in the two later estimates.
3. **No examined documented deployment has an expected cost of $20 or less.** A paper figure of 10-14 Mt a year rests on an earlier note's inputs, not the settled ones.
4. **Real programmes report $11-31 per tonne of partial cost.** Rough all-in versions are about $19-52. None shows $20 all-in unless land and community labor cost nothing.
5. **Renewing it for 1,000 years costs at least $41** at real returns up to 3% ($39 at 5%). No case is at or below $20.

| | Acre | Pará | Cheapest modeled land (paper) |
|---|---:|---:|---:|
| Documented-worst (modeled worst for paper) | 3,310 | 5,140 | 1,340 |
| Central | 41 | 59 | 14 |
| Best-defensible (a floor) | 5.0 | 9.9 | 2.3 |
| **Expected (E20)** | **63** | **96** | **24** |
| Median; 10th percentile | 70; 39 | 106; 59 | 27; 15 |
| 90th percentile | almost nothing stored | same | same |
| Draws with no net removal | 10% | 10% | 10% |
| Draws at or below $20 / 50 / 100 | 0.01 / 26 / 68% | 0 / 4 / 46% | 30 / 75 / 82% |
| Net tonnes per enrolled hectare per year | 2.7 | 2.0 | 2.9 |
| Enrolled area assumed; Mt a year | 0.1 Mha; 0.27 | 1 Mha; 2.0 | none |

Worst takes poor inputs, with loss near the unpaid rate. Central takes middle inputs with no refusal or collapse, so expected is higher. Best takes every input at its favorable end. Expected is total cost over total tonnes in 200,000 draws. All values are in [settled.csv](settled.csv).

## Where the three estimates differ

A is the renewal note, B the check on it, C the blind rebuild. Evidence for each line is in [differences.csv](differences.csv).

| Line | A | B | C | Settled |
|---|---|---|---|---|
| Regrowth, t C/ha/y above ground | model x0.9 | model x0.8 | 1.7 | Acre 2.1, Pará 1.6, paper 2.2 |
| Land, $/ha/y | modeled, about 16 | x1.0-2.2 | 50-140, frontier part assumed | Acre 55-91, Pará 50-145, paper as B |
| Establishment, $/ha | 140 | 140 | 190-1,024 | 500; paper 200 |
| Upkeep | years 1-5 | small, to year 30 | $10-45/ha/y, 30 years | C's; paper 3-30 |
| Monitoring | $1.5/t | same | $2-15/ha/y | C's |
| Overhead; owner premium | 15%; 15% | same | 20%; 20% | C's |
| Leakage | 5-40% | same | 5-55% | C's |
| Would regrow anyway | 0-30% beyond the model's | same | 5-35% | C's |
| Yearly loss on paid land | 1.2% | 2.0% | 1.5% | 1.5%, range 0.4-6% |
| Failure | none | 15% | 10% refused, 10% collapse | C's |
| Saturation | in the model | same | slower after year 20 | C's |
| Albedo | separate | left out | 0-15% inside | C's |
| Carbon lost before year 30 | not counted | not counted | partly credited | not counted |
| Time | 5% on both | 5% on both | 7.5% on both | 7.5% on both |

**What decided it**

- **Land.** Brazil's land agency [publishes pasture prices by zone](https://www.gov.br/incra/pt-br/centrais-de-conteudos/publicacoes/Atlas_do_Mercado_de_Terras_2025.pdf) [S, December 2024 prices, total property value; bare land is about 15% less]. Low-capacity pasture in Acre is R$3,000-9,800 a hectare, and [about 89% of the state's cattle](https://www.alice.cnptia.embrapa.br/alice/bitstream/doc/510989/1/20985.pdf) (2007) are in the R$9,800 zone [S, D]; pasture in Pará's south-west and Marabá zones is R$6,500 and R$18,200. The [national lease-to-price ratio](https://brazilstockguide.com/insights/brazilian-rural-land-prices-rise-11-as-lease-rates-fall-9/), 4.4% (2026), and R$5.53 a dollar give rents of $24-78 (Acre, weighted about $73) and $52-145 [D]. Prices are observed; rents are derived. Using a national ratio on frontier land is an assumption; charging 7.5% of the price instead would give $86, $135 and $31.
- **Regrowth.** [Measured rates](https://www.nature.com/articles/s41467-021-22050-1) differ by region. Eastern Acre, where the pasture is, falls in the **south-west** region, not the north-west: undisturbed about 2.7 and burnt about 1.2 t C/ha/y over 30 years [D from Fig. 3c]; 2.1 is a blend [A]. The east has 1.3 (north-east) and 1.8 (south-east) over 20 years, much less where burnt [S]. So 1.6 is favorable for eastern Pará and low for its south-west.
- **The cheapest modeled tier** implies rent of about $16 a hectare a year [D]. In the three Amazon states read, only remote western Amazonas is that cheap ($10).
- **Not decidable:** loss under a paid contract, leakage, and land that would regrow anyway. Nobody measured them on paid land, so their ranges are carried.

## Time convention

**Ruling: discount both costs and tonnes, at one rate.** The check agrees: land is charged once as a yearly rent and nothing is also charged a capital factor, so nothing is counted twice. A steady plant's yearly cost over yearly tonnes is the same number as discounted cost over discounted tonnes. [Richards and Stokes](https://www.uvm.edu/~cbfclass/Carbon-Dropbox/RachelsPapers/Lit%20review/Richards%202004.pdf) (eq. 6) call this levelization and show the two routes agree [S].

The rate is a separate choice. The study charges a **capital recovery factor** of 7.5%, which over 30 years equals a discount rate of 6.3%, not 7.5%. The headline keeps 7.5%; 6.3% is shown below and changes no verdict.

Example: spend $500 now, then $100 a year, for 10 tonnes a year over 30 years.

| Method | $/t |
|---|---:|
| Plant with the 30-year capital factor at 7.5% interest (8.5%) | 14.2 |
| Both discounted | 14.2 |
| Nothing discounted | 11.7 |
| Cost discounted, tonnes not | 5.6 |

| Expected cost | Acre | Pará | Paper |
|---|---:|---:|---:|
| **Both discounted at 7.5% (headline)** | **63** | **96** | **24** |
| Both at 6.3% (same as a 7.5% capital factor) | 60 | 92 | 23 |
| Nothing discounted | 48 | 75 | 18 |
| Cost discounted, tonnes not (inconsistent) | 25 | 38 | 9.5 |
| Headline, but losses booked when they happen | 52 | 79 | 19.8 |

- Not discounting lowers the answer by 22-27%.
- The last row matters almost as much. It credits carbon stored briefly and then lost. The study's net accounting does not, so I count only carbon standing at year 30.
- Supply is always given in physical tonnes.

## How much rests on assumed inputs

Loss on paid land, leakage and upkeep are judgments. Expected cost with them held at central values:

| $/t | Acre | Pará | Paper |
|---|---:|---:|---:|
| Expected | 63 | 96 | 24 |
| Loss 1.5%, leakage 25%, upkeep at mode | 56 | 86 | 21 |
| Also no refusal or collapse | 53 | 81 | 19.5 |
| Loss 3% a year | 88 | 134 | 34 |
| Loss 8% a year, about the [unpaid rate](https://iopscience.iop.org/article/10.1088/1748-9326/ab76db) | 346 | 518 | 136 |

- In Acre those three explain $7 of the $22 between central ($41) and expected. Most of the rest comes from other assumed inputs whose averages are worse than their modes.
- **Loss is the input that matters, and 1.5% is a hopeful guess:** unpaid secondary forest loses about 8% a year.
- The paper case would reach $20 only with rent near $13 a hectare, not about $24, or with these inputs at their modes and no failure.

## What counts as documented

**The cheapest land of a global model is not a documented site.** Its authors say it is ["less accurate for specific sites"](https://www.nature.com/articles/s41558-024-02068-1) than for regions.

**"Documented" here means an official price, and in Acre a state-wide area. It is not a site.** No Pará pasture area was sourced.

**Best-documented land found:** degraded pasture in Acre. Embrapa, as [reported by the trade press](https://www.revistacultivar.com.br/noticias/pesquisa-subsidia-o-zoneamento-ecologico-economico-do-acre), counts about 380,000 hectares [S]. No owner, contract, parcel or growth plot is documented.

**Reported cost of real programmes**

| Programme | Reported $/t CO2 (tonnes) | Left out | Rough all-in [D on A] |
|---|---:|---|---:|
| Humbo, Ethiopia [N] | 10.7-11.8 (credits, measured stock; costs partly planned) | community labor, lost grazing, leakage, later loss | 19 land free; 27 |
| [COOPEAGRI, Costa Rica](https://documents1.worldbank.org/curated/en/406571596605825755/pdf/Costa-Rica-Carbon-Sequestration-in-Small-Farms-in-the-Brunca-Region-COOPEAGRI-Project.pdf), 2006-2012 [D on S] | 31 (verified stock) | farmers' and Bank costs, leakage; only 43% natural regeneration | 52 |
| [Six Chinese national programmes](https://pmc.ncbi.nlm.nih.gov/articles/PMC5910802), read by the first session only | 21.2 (basis unknown) | unknown; includes planting | 36 |
| [Atlantic Forest plots](https://bv.fapesp.br/en/publicacao/189085/the-cost-of-restoring-carbon-stocks-in-brazils-atlantic-for) (a study) [S abstract] | 18 (plot carbon) | loss, leakage, monitoring, overhead | 37 |

- **These are partial, undiscounted costs.** The like-for-like settled figures are $48 and $75. The all-in column adds the settled leakage and would-regrow-anyway shares, no later loss; COOPEAGRI's payments partly buy tonnes after 2012, so its figure is high.
- A 2024 paper on Chinese programmes ($32) was seen only as a search extract [U] and is not counted.
- Most of COOPEAGRI's contracts ended after five years and few owners rejoined. Natural regeneration lost them about $70 a hectare.
- Humbo is the only lead near $20. With $0-60 a hectare a year for land and labor it averages $27 all-in; with them free, $19, before later losses [D on A]. A 30-year forecast at the same pace gives $12-18 before leakage and loss. It delivers 0.017 Mt a year.
- In Australia, [143 of 182 projects](https://www.nature.com/articles/s43247-024-01313-x) showed no real gain in woody cover [S]. Their auction prices are not costs.

## Supply (physical tonnes a year)

| Expected cost | Documented | Paper potential (earlier notes' inputs) |
|---|---:|---:|
| $20 or less | 0 | 10-14 Mt (61-86 on A's lighter loads) |
| $50 or less | none firmly | 43-60 Mt (160-230 on A's) |

Some zones with a published price come in under $50: Acre's two cheapest at $48 (about 43,000 ha, 0.12 Mt a year, if degraded pasture follows cattle [A]), and low-capacity pasture in western Amazonas at about $37 (7% of draws at or below $20), before any extra cost of remoteness. I found no pasture area for either, so I count no tonnes. All 380,000 hectares in Acre, at $63, would give about 1 Mt a year. Pará's south-west highway zone alone would be about $54, its Marabá zone $148. Paper figures are potentials, not uptake, and were not recomputed with the settled inputs.

## Renewal for 1,000 years

Expected fund per tonne if the steward never fails, using the renewal note's own model (all five rows of its table). The low end keeps its land cost; the high end scales land with the first cost.

| Case | Paper, $24: 0% | 2% | 3% | Acre, $63: 3% |
|---|---:|---:|---:|---:|
| Rent land; replace on new land | 791-1,200 | 69-90 | 56-70 | 126-187 |
| Buy land; replace on new land | 633-799 | 67-84 | 57-72 | 127-192 |
| Buy land; regrows in place | 160-170 | 43-53 | **41-51** | 89-132 |
| Losses replaced by stored fermentation CO2 | 95-103 | 52-60 | 47-54 | 86-119 |
| All moved to that in year 50 | 91-99 | 60-68 | 52-60 | 91-125 |

At 5% real the paper case in place is $39. If the steward can fail, the cost per tonne still stored is $63 or more ([full table](renewal_at_settled_cost.csv)). **No case is at or below $20.**

## Statements

1. *Forest regrowth "would pass" $5:* **does not hold.** Only the all-favorable floors reach $5 or less.
2. *It passes the $20 expected test as class C:* **does not hold.** Priced land is $63-96. The paper case is $24, and has no site.
3. *Supply at an expected $20 or less is 8-16 Mt a year:* **does not hold.** That was an assumed 20% uptake of discounted tonnes. No documented deployment examined is at $20.
4. *A 1,000-year renewal is at or below $20 only with at least 3% real return, a steward that never fails, self-regrowing bought land and a first cost of $9.5 or less:* **holds with a change.** 2% is also enough if the first cost is $8.5 or less. No settled first cost is that low.

## Limits

- Regional growth rates are read from a map and curves, not measured on these pastures.
- Upkeep, premium, loss and leakage shares are judgments. Brazilian law may already require some of this restoration, which would cut additional tonnes.
- The paper case rests on an implied rent and assumed growth.
- Three sources would not open ([sources.csv](sources.csv)).

`python3 -B reconcile.py` rebuilds every table in about 50 seconds.

## Sentence for the summary

Forest regrowth (class C, decades only) is expected to cost about $63 a net tonne on priced degraded pasture in Acre, Brazil, and $96 in Pará (about $24 only on unsited modeled land); real programmes report $11-31 of partial costs, roughly $19-52 all-in, so no examined documented deployment removes any tonnage at an expected $20 or less.

## Independent check (1 Jan 2027, second AI session)

Another AI model, not an expert review.

**Confirmed.** The script ran twice with exit 0 in about 20 seconds; all four CSVs matched each other and the files. Re-opened and matching: INCRA zone prices, the lease and price (BTG in the press), the regional growth paper, the COOPEAGRI report, the Humbo case study, the Atlantic Forest abstract, the BNDES-IDB establishment range, the 35%-in-5-years re-clearing figure. No double charge of land or capital in the script. The statements on $5, $20 and 8-16 Mt, and the renewal thresholds, hold.

**Corrected.**

| Item | Old | New | Why |
|---|---|---|---|
| Acre rent, mode $/ha/y | 45 | 73 | about 89% of cattle are in the dearest zone |
| Acre central; expected | 32; 53 | 41; 63 | same |
| Acre renewal at 3% | 75-160 | 86-192 | same |
| Acre growth basis | north-west | south-west (value kept) | Fig. 2a |
| Discount rate versus study charge | "the same" | 7.5% capital factor = 6.3% over 30 years | shown, headline kept |
| Real programmes | $11-32 | $11-31 partial; about $19-52 all-in | search extract dropped |
| "Documented supply is zero" | | no examined documented deployment at $20 | Humbo reports $11-12 on partial costs |
| Pará | "documented" | price documented, area not | no source |

**Not re-verified.** The Lu 2018 page showed a bot check; the Humbo World Bank cost chart, the Verra, albedo and Australian sources, and the earlier notes' models were not reopened.

**Weak points that remain.**
- Loss on paid land is a guess that decides the result, and probably leans favorable.
- Price (December 2024), lease ratio (2026) and exchange rate are from different dates; prices are zone averages.
- Pasture is placed by 2007 cattle numbers, not a map of degraded land.
- Pará pairs rent and growth independently, though its zones differ in both.
- Only Acre, Amazonas and Pará were searched. Cheaper land elsewhere is not excluded.

**Added 1 January 2027, after reading [forest_design](../../forest_design/README.md).** Humbo all-in is $33 (was $27: sourced land value, 11 years not 12, World Bank preparation cost) and COOPEAGRI $55 (was $52), both to the reporting date. That basis, and the "$19-52" above, omit later loss. On the basis used for Acre and Pará, counting only carbon standing at year 30, Humbo is $47, Khasi Hills $45 and COOPEAGRI $83; use these.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- (1 Jan 2027 session) **Source audit.** The R$770 per hectare pasture lease has no stated period in the press source; reading it as per year is an assumption ([source audit](../../evidence/verification_e20/README.md)).
- (1 Jan 2027 session) **Source audit.** Humbo's 181,650 t issued rests on a search extract only; the registry page was not read ([source audit](../../evidence/verification_e20/README.md)).

**Later finding (1 Jan 2027):** 'At least $41' for 1,000-year renewal rests on this note's $24 modeled case. The later [design](../../forest_design/README.md) gives $38-46 on modeled land, at least about $71 on documented Acre land and $56-77 on a zone with derived area, all at 3% real.
- (1 Jan 2027 session) **Survival of regrowth measured; forest design figures moved.** The best design on documented Acre land is now about $58 per net tonne (range $42-82), not $48, and the far-western zone about $45 ($31-63), not $37, with documented supply about 0.09 Mt a year ([standing note](../../standing_e20/README.md)). The ranked-actions note re-runs the case without the four design choices at about $77, not $63, on the new loss rate ([agenda](../../agenda_e20/README.md)).
- (1 Jan 2027 session) **Forest family re-priced with measured survival, checked.** Carry: ordinary programme on documented Acre land $77 a net tonne (51-114), Pará $117, modeled land $29, not $63, $96 and $24; real programmes about $77-92 if payment stops, not $45-83; renewal for 1,000 years at least $81 (documented Acre), $67-105 (far west) and $44-62 (modeled), not $71, $56-77 and $38-46. Class C; the loss on paid land is inferred ([standing note, family part](../../standing_e20/README.md)).
