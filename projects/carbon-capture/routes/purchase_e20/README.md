# Buying cleared pasture and letting it regrow (class C)

AI model results from desk work; nothing measured; nobody contacted; no expert review. Regrowing forest is class C storage (decades only), **not durable removal**. Every case here is a **PAPER CASE**: no parcel, seller, owner or title was looked at.

**Result: buying does not beat paying.** On Acre's degraded pasture a buyer's expected cost is **$135 per net tonne** (10th-90th percentile $83 to almost nothing left), against **$58** for paying the owner at the same place; no place or variant examined reaches $20 in expected terms.

## Design, fixed before computing

Buy low-capacity or average pasture at the official 2025 price plus a premium. Record a conservation easement on title ([Law 6938](https://www.planalto.gov.br/ccivil_03/leis/l6938.htm), temporary 15 years or more, or perpetual), which also takes the area out of the rural land tax ([Law 9393](https://www.planalto.gov.br/ccivil_03/leis/l9393.htm)). Guard it, let it regrow, and at year 30 value it as forest land (official native-vegetation price). Capital and tonnes are discounted at 7.5 %, and only carbon standing at year 30 counts. Growth, establishment, upkeep, monitoring, leakage, the share that would regrow anyway, refusal, collapse and the yearly re-clearing draws are those of [standing_e20](../standing_e20/README.md), whose $58.4 and $44.9 the script returns.

Added for the buyer, all assumed: price premium 0-40 % (mode 10); transaction costs 4-12 % (7); management $5-30/ha a year (12); loss of title or possession 0.1-2 % a year (0.5); leakage 0-10 points above the payment design, because the seller has cash to clear elsewhere; forest-land value at year 30 of 0.5-2.5 times today's (1.0); a 10 % chance that the tax exclusion is disputed (2 % of land value a year for 10 years). One change after the first run: rows were added (free land, buyer costs removed, the rent that would equalise); no input or headline moved.

## By place

Expected 2025 dollars per net tonne. Prices are the [INCRA land atlas 2025](https://www.gov.br/incra/pt-br/centrais-de-conteudos/publicacoes/Atlas_do_Mercado_de_Terras_2025.pdf/@@download/file), formed pasture, total property value.

| Place | Pasture $/ha | **Buy** | Pay | Buy, land free | Buy, floor | Land price at which buying equals paying |
|---|---:|---:|---:|---:|---:|---|
| Acre, all (area read) | 1,660 | **135** | 58 | 45 | 14 | $275 |
| Far-western Acre (area derived) | 542 | **89** | 45 | 51 | 6.8 | none: dearer even free |
| Western Amazonas | 220 | **77** | 43 | 58 | 4.7 | none |
| Pará, south-west highways | 1,180 | **122** | 56 | 51 | 11 | $109 |
| Pará, Marabá zone | 3,290 | **393** | 155 | 79 | 39 | $854 |
| Rondônia, BR-429 zone | 2,360 | **193** | 80 | 51 | 18 | $549 |

- Floor: every input at its favorable end at once, cheapest bare-land price, resold as pasture. It is not an estimate. Below $20 there, as for payment designs.
- Free land still costs $45 or more, so no land price alone gives an expected $20. What remains is establishment, yearly care and lost or displaced carbon (see the check).
- **The pay figures for the far west ($45) and western Amazonas ($43) are not new low prices.** Both were already in the forest notes. They use Amazon-wide re-clearing and Acre's per-hectare costs, and have no documented area. See the check before quoting them.
- Only Acre has both a price and an area read. With 100,000 ha bought (assumed, about $210 million with premium and fees) it would store about 0.07 Mt a year. Western Amazonas is cheapest to buy but its area was not found.
- Marabá shows dear land with slow, disturbed regrowth.

## What carries it

Expected $ per net tonne; headline Acre $135, far-western $89.

| Change | Acre | Far west |
|---|---:|---:|
| Capital 4.4 % (the pasture lease yield) / 5 % / 12.5 % | 100 / 106 / 200 | 68 / 72 / 126 |
| No loss of title / 2 % a year | 106 / 190 | 70 / 124 |
| Leakage as in the payment design / none at all | 126 / 90 | 83 / 59 |
| No value left at 30 | 137 | 90 |
| Resold as pasture: same price / up 2 % a year | 131 / 126 | 87 / 85 |
| No easement: land tax on idle land, then resold | 171 | 104 |
| All regrowth additional | 112 | 67 |
| Clearing ratio 0.13 / 0.47 | 89 / 198 | 59 / 129 |
| No clearing on owned land | 66 | 45 |
| Every buyer-only cost removed, resold as pasture | 80 | 54 |
| The same at 5 % capital (paying at 5 %: 53 / 40) | 60 | 42 |
| Guarded to year 50, counted at year 50 (payment design stopping at 30) | 256 (156) | 169 (120) |

1. **Land price against rent.** Acre pasture costs $124 a hectare a year in capital at 7.5 %, while its rent is $73. Buying would match paying only if rent were about $258 (far west $121).
2. **The rent is not independent.** The payment design derives rent from the same official price through a national lease-to-price ratio of 4.4 %. So buying at 7.5 % capital starts behind by construction. A real lease quote well above that ratio would change the comparison; none was read.
3. **Re-clearing and title.** Owning does not stop invasion or fire. Nobody has measured loss on bought regrowth; the paid-land draws are reused. Registry claims overlap widely: half of Amazon registrations in 2021, and 16 % of Acre's registered area ([study](https://pmc.ncbi.nlm.nih.gov/articles/PMC11331109)). Overlap is not loss, so the 0.5 % a year is a judgment.
4. **Resale hardly matters.** At 7.5 %, a dollar in year 30 is worth 11 cents today.

## The hypothesis, point by point

- **"All regrowth on bought pasture is additional": no.** Without the purchase the land might still have been left to regrow. The same share as elsewhere is deducted. Even setting it to zero, Acre is $112.
- **"The land keeps its value": only partly.** Under an easement it is forest land, officially about a quarter of the pasture price in Acre's main zone. Clearing it again to sell as pasture would undo the storage, and may not be lawful by then (not checked).
- **Foreign money:** Brazil's Supreme Court upheld in 2026 the limits on rural land bought by foreign-controlled companies (Law 5709; [law-firm summary](https://www.mayerbrown.com/en/insights/publications/2026/11/brazilian-supreme-court-upholds-restrictions-on-foreign-investment-in-rural-land-but-leaves-corporate-control-questions-open), search extract only).

## Limits

- Brazil only. No survey of land-trust purchases or prices outside the Amazon was done.
- The official price is a zone average for formed pasture, not a quote for abandoned land. Abandoned land would be cheaper but more likely to regrow anyway.
- Pará forest-land price assumed at a quarter of pasture (not in the tables read). Rondônia growth is borrowed.
- The 90th percentile is "almost nothing left": one draw in ten is a failed sale.

## What would settle it

A real Acre lease quote and sale price for the same kind of parcel, and the loss rate of regrowth on owned, guarded Amazon land. Neither alone would bring buying to $20: with no re-clearing at all, Acre is $66 at the real price and $24 on free land.

## For the summary page

Buying cleared Amazon pasture to let it regrow (class C, decades; paper case) is expected to cost about $135 a net tonne in Acre against $58 for paying owners, because capital on the land costs more than its assumed rent and an owner carries extra costs; even free land gives $45.

Reproduce: `python3 purchase.py` (standard library, about four minutes). It writes `results.csv`, `sites.csv`, `check.csv` and `ledger.csv`.

## Independent check (1 January 2027, second AI session)

An AI check, not expert review. New rows are in `check.csv` (40,000 draws); no published cost moved.

**Confirmed.** The script reproduced its files byte for byte. Re-read in the land atlas: pasture and forest prices for Acre's main zone, Juruá and western Amazonas. INCRA's [Acre market report](https://www.gov.br/incra/pt-br/assuntos/governanca-fundiaria/relatorio-de-analise-de-mercados-de-terras/RAMT_SR14_AC_2025.pdf) gives the same Juruá price, from five samples after dropping a sixth, dearer sale; using all six leaves paying at $45. No lease price was found in it or in three searches.

**1. Are $45 (far west) and $43 (western Amazonas) real "pay" prices?** They come from standing_e20's own functions. Price is local, and the share that would regrow anyway is raised by assumption. Re-clearing (8 % a year), establishment and upkeep are *not* local.

| Paying, expected $ per net tonne | Acre | Far west | W. Amazonas |
|---|---:|---:|---:|
| As published | 58 | 45 | 43 |
| Baseline from the state's regrowth share, 8 % re-clearing | 56 | 39 (51 with Amazonas' share) | 41 |
| Re-clearing 3.5 %, half the enrolled land about to regrow | 48 | 33 | 26 |
| Re-clearing 2 %, all enrolled land about to regrow | 112 | 77 | 61 |
| Establishment, upkeep and monitoring doubled for remoteness [A] | - | 75 | 77 |

- *Little clearing pressure does not by itself raise the price.* Paid losses are modeled as a fraction of unpaid ones, so they fall too. It raises the price when the owners who enroll are those already letting land go.
- [Nunes](https://iopscience.iop.org/article/10.1088/1748-9326/ab76db) finds 43 % of Amazonas' cleared land under regrowth against 18 % in Acre, so that risk is larger there. It gives no state re-clearing rate.
- INCRA says access held Juruá back until some years ago and that demand for land is now rising: no support for a low re-clearing rate there.
- **Ruling:** no payment design below $58 can be carried at a place with a documented area. Juruá stays as already carried: $45, range $31-63, area derived. Western Amazonas ($43) is a price without an area, a local loss rate or local costs: do not carry it as a place.

**2. Does "buying never wins" survive?** For the design as specified, yes; as a general law, no.

| Acre, expected $ per net tonne | Pay | Buy | Buy, no buyer-only costs, resold as pasture |
|---|---:|---:|---:|
| Capital 7.5 % | 58 | 135 | 80 |
| Capital 7.5 %, pasture price up 5 % a year | 58 | 110 | 64 |
| Capital 4.4 % | 52 | 99.6 | 55 |
| Capital 4.4 %, price up 2 % a year | 52 | 84 | 49 |

- Buying wins only if the buyer's money costs less than the land earns (yield plus growth) *and* every buyer-only cost vanishes *and* the land is cleared again for sale, which undoes the storage. Not a design to carry.
- Paying would cost as much as buying at a rent of 16 % of the land price, or 7.6 % with no buyer-only costs. The assumed ratio is 4.4 %. A higher true rent makes paying dearer; it does not make buying cheaper.
- About $55 of Acre's $77 gap is buyer-only costs (assumed) and the easement's lower end value; the other $22 is the capital charge against rent.

**3. What is left when land is free ($45, Acre)?** Removing one line at a time: establishment $23; upkeep, monitoring and management $24; re-clearing $24; leakage $30; title loss $36; overhead $36; regrowth that would happen anyway $37; refusal and collapse $42. With no re-clearing, title loss, refusal or collapse it is $18. So free land fails on care and lost carbon, not on land.

**Corrected in the text:** the 5 % capital row now shows paying at the same rate (53 / 40; $60 had been set beside the 7.5 % figure); "neither would plausibly bring buying to $20" narrowed; warnings added on the two cheap "pay" figures.

**Carry (Acre):** floor $14; $116 if it works (no refusal or collapse, guarding has its usual effect; paying on the same footing $51); **$135 expected**; class C; paper case.

**Correction (1 January 2027, later the same day):** the "Confirmed" paragraph above misread which Juruá sample INCRA dropped. It was a R$4,500 offer, not the R$5,503 sale, which INCRA counts as medium-capacity pasture. All six low-capacity samples average R$3,247 (not R$3,414), and paying then costs $46 (not $45). The row in `check.csv` is corrected; no headline figure of this note changes. See [jurua_area_e20](../jurua_area_e20/README.md).
