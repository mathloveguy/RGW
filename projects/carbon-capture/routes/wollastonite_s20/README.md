# Wollastonite on Ontario farmland: does it meet 20 % of a machine's cost?

AI desk work, 2 January 2027. Nothing was measured by us, nobody was contacted, no expert has checked it.

**No. Resting on judged [A] and derived [D] inputs, an established practice is expected to cost $1,420 a net tonne (140 % of a machine's $1,010; limit $202), or $537 (53 %) if its central yield is what the seller's own contract plans.** Even if every field delivered that planned yield in full, and only prices varied, it would cost $277, or $221 with no charge for waiting: a best case that no measurement supports. Supply shown at or below 20 %: **0 t a year**.

2025 dollars per net tonne of CO2 from air; no credits, no crop benefit. Tags: [M] measured and reported, [S] stated in a page opened, [N] sibling note, [D] computed by [`wollastonite_s20.py`](wollastonite_s20.py), [A] judged. [Design and expected result](design_first.txt) were written first.

## Results

150,000 t of rock a year (the contract's rate), 6 t per hectare, farms within 150 km.

| Net t of CO2 per t of rock | (a) Floor | (b) If it works | **(c) Established, expected** (80 % range) | (d) Counting the road | (b) / (c), wait not charged | Net t a year in (c) |
|---|---:|---:|---:|---:|---:|---:|
| **0.145, from the rock and its losses (headline)** | 123 | 524 (52 %) | **1,420 (140 %)** (922-2,720) | 1,710 | 411 / 1,010 | 8,540 |
| 0.32, the seller's contract plan | 123 | 237 (23.5 %) | **537 (53 %)** (384-830) | 648 (64 %) | 189 / 404 | 21,600 |
| 0.036, first reporting year counted as if final (not an estimate) | 1,040 | 1,660 | 2,060 | 2,490 | same | 4,180 |

The floor takes every input at its best end. Waiting is charged at 7.5 % a year for three years on average. The headline (c) leans harsh, as many small losses multiply; it stays because it was the design stated first and no source moves it far. The one figure under 20 % is $189 (18.7 %): contract yield, no risk, no wait. That is not a pass.

**A machine in Ontario.** No Ontario row exists. We use Quebec's $1,010, a gas-fired model plant that needs little power. Ontario grid power moves it by less than 1 % [D on A]. Against its low case ($616) the limit would be $123. Neither province has a permitted store; the Quebec figure assumes $60 a tonne [A]. Even $277 would need a machine at $1,385.

## What the record says

- **Rock spread and CO2 reported.** The operator reports [34,000 t of wollastonite on 5,670 ha and 102 farms, and 1,209 net t](https://un-do.com/resources/blog/undo-named-one-of-four-global-winners-in-100m-xprize-carbon-removal-competition/) [S, said to be verified by two bodies]. That is **0.036 net t per t of rock in one year** (the [quarry](https://canadianwollastonite.com/?p=7421) gives the 1,209 t as removed during 2024 operations; the prize asked for removal in a one-year period). It is early, partial removal, not a final yield: 11 % of the plan's total below. Its pages put the spreading in [2023](https://un-do.com/resources/blog/from-field-to-finalist-the-story-behind-undos-xprize-carbon-removal-win/), the quarry's in [2024](https://canadianwollastonite.com/?p=7421). No gross figure, deduction or share weathered is given.
- **The registry page refused access**, so we have no credits issued and no deductions from a registry.
- **The plan.** The October 2025 contract is for [28,900 t of CO2 by 2036 from 90,000 t of wollastonite](https://www.esgtoday.com/microsoft-signs-new-deal-to-capture-carbon-in-rocks-and-soil/) [S, trade page]: 0.32 net t per t.
- **What the rock can hold.** An [X-ray analysis](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2020.01012/full) found 49 % wollastonite and 20 % slow diopside [M]. From four analyses the wollastonite can take up 0.26-0.37 t per t of rock, and everything together about 0.51 [D]. The quarry's 1 t per 1.6 t of rock (0.62) is above that. The plan's 0.32 needs slightly more than all the wollastonite at our middle value (0.31), before any loss.
- **Ontario fields.** At Woodstock, 5 t/ha gained [0.40 t of CO2 per hectare as soil carbonate in 20 weeks](https://www.remineralize.org/wp-content/uploads/2022/05/1-s2.0-S1750583619305079-main.pdf) [M]: 0.07 t per t of rock, or 0.41-0.51 of the wollastonite across three doses [D]. So it weathers fast. But carbonate holds half the CO2 that bicarbonate does, and the losses below assume that little stays as carbonate: if half did, (c) would be $1,540, if all did, $3,480. The Alliston field gained more carbonate than its dose could hold (lime had also been spread on it).
- **Field to stream.** In a [New Hampshire forest](https://bg.copernicus.org/articles/18/169/2021/), 3.44 t/ha gave only 0.025-0.13 t of CO2 per hectare in stream water over 15 years [S]. Acid rain makes it a harsh comparison.

## By line

| Line | Allowed | (b) | (c) | (b), contract yield | (c), contract yield |
|---|---:|---:|---:|---:|---:|
| Rock, quarried and ground | 60 | 219 | 521 | 98 | 195 |
| Haulage, 80 km | 25 | 79 | 218 | 35 | 82 |
| Spreading | 32 | 105 | 270 | 47 | 101 |
| Enrolment, staff, overhead | 20 | 61 | 205 | 27 | 77 |
| Monitoring, registry | 45 | 59 | 201 | 30 | 82 |
| **Total** (allowed includes reserve 20) | **202** | **524** | **1,420** | **237** | **537** |

Per tonne of rock it costs $59: rock 25, haulage 9, spreading 12, overhead 7, monitoring 6. The quarry's bulk price was [CAD 39, and about CAD 54 delivered to a sod farm near Toronto](https://www.canadianwollastonite.com/wp-content/uploads/2022/01/Aricle-Farming-with-rock-dust-could-boost-crops.pdf) in 2021 [S]. We found no Ontario spreading rate.

**What decides: net tonnes per tonne of rock.**

- **Pass mark for (b):** 0.30 with no wait charged, 0.38 with it. At the 2021 delivered price it is 0.32 with no wait.
- **Pass mark for (c):** the chain would need a central 0.81, more than the rock can hold.
- **Losses** [A, N]: 85 % of the wollastonite weathers; 0.80 is done by carbonic acid ([three studies](https://essd.copernicus.org/preprints/essd-2025-411/essd-2025-411-ATC2.pdf) give strong acids 14, 25 and 38 % of farm lime [S]); 0.85 leaves the soil; 0.90 stays in rivers, lakes and sea.
- **Single changes** ([changes.csv](changes.csv)): free rock gives $305 in (b) and $893 in (c). Complete weathering with no acid, soil, river or sea loss gives $253 and $427. Rock at the 2021 list price ($32) and haulage of $12 gives $612 and $1,520. None passes.
- **From (b) to (c)** ([gap.csv](gap.csv)): share weathered, losses and emissions +322, failed fields and withheld credit +355, prices and overheads +86, longer wait +42, less rock spread +86.

## Reconciliation ([reconcile.csv](reconcile.csv))

| From | Steps | To |
|---|---|---|
| This note's (b), $524 | no wait 411; contract yield 189 | Contract value $173 or more, a trade page's [estimate](https://carboncredits.com/microsoft-msft-buys-28900-tonnes-of-co%e2%82%82-removal-from-undo-in-landmark-multi-million-dollar-deal/), not a disclosed price |
| Sao Paulo basalt (b), $150 | rock $25 not $3: 352; distance 402; spreading 457; staff 459; monitoring 497; yield 0.145 not 0.12: 411; wait 524 | This note's (b), $524 |
| Rough sum (b), about $175; (c) $258 | rock costs 191; monitoring 184; yield 0.145 not 0.33: 411; wait 524; risks 1,420 | This note's (c), $1,420 |

- **Prices.** Such credits sell at [$362 on average](https://frontierclimate.com/pathway/enhanced-weathering) (basalt supplier Lithos: [$370](https://frontierclimate.com/portfolio/lithos) [D]). At $362, our costs break even at 0.165 net t per t, close to our chain.
- **The Brazilian row** is cheap ($232 in (c), 38 % of a machine in Bahia) because its rock is quarry waste at $3. Wollastonite is a mined product.

## Scale, storage, road

- **Tonnes.** About 21,800 net t a year in (b), 8,540 in (c). The [18 Mt deposit](https://www.investkingston.ca/canadian-wollastonite-and-undo-launch-one-of-the-worlds-largest-atmospheric-carbon-removal-initiatives/) lasts 120 years at this rate and holds about 1.3 Mt of removal at (c)'s yield. Land is no limit: 25,000 ha a year, against [2 million acres within two hours](https://carbonherald.com/undo-carbon-a-spotlight-on-enhanced-weathering/) [S].
- **Storage.** Class A only if the bicarbonate reaches the sea. Nobody has followed it there. The water passes hard-water lakes and rivers, where carbonate can drop out.
- **Before the stable state:** about three programmes with ten years of record [A]. One operates. The chance of never getting there, 0.5 [A], enters (d) only.

## Limits

- **Weakest inputs:** the share weathered over ten years, and the losses after it. No Ontario trial we could open measures either. The contract's rock tonnage comes from trade pages.
- **Changed after the first run:** the author narrowed three (c) spreads (wait, carbonic-acid share, failed fields), from $2,070 to $1,460; the check below kept two, restored one and moved the share weathered. With every first-run spread, (c) is $2,060; with every spread centred on (b)'s value, $1,210.
- **Not priced:** silica dust, taxes.
- **What would change the answer:** the registry's issuance file for these farms, with gross tonnes, deductions, rock spread and years since spreading. A verified 0.32 after all deductions within about five years would bring it near the limit, not clearly under it.

`python3 -I wollastonite_s20.py` (200,000 draws, seed 20261231; side rows 50,000) writes all tables; two reruns were identical. Also: [inputs.csv](inputs.csv), [results.csv](results.csv), [budget.csv](budget.csv), [checks.csv](checks.csv), [ratios.csv](ratios.csv), [ledger.csv](ledger.csv), [sources.csv](sources.csv) (with nine pages that would not open).

## Independent check (2 January 2027, second AI session)

AI check; no expert, nobody contacted. Script rerun twice before and after: identical.

**Carry $1,420 (140 %) as (c), range $537 (seller's plan) to $1,420.** It was the design stated first, and its yield is built from the rock: X-ray [49 % wollastonite, 20 % diopside](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2020.01012/full), confirmed. The plan's 0.32 is a seller's target that needs more than all the wollastonite. The yield itself could lie well either side of 0.145: the losses after weathering are assumed, not measured. The (c) 80 % range ($922-2,720) does not cover that doubt.

**The three narrowed spreads.**

- **Wait (2-4-12 to 1.5-3-6 years): upheld.** A 12-year mean cannot sit inside ten years, and 0.036 in the first year against 0.145 in all implies about 3 years.
- **Carbonic-acid share: upheld.** Both ends moved toward the [three cited shares](https://essd.copernicus.org/preprints/essd-2025-411/essd-2025-411-ATC2.pdf); the effect is small.
- **Failed fields (0-8-25 % to 0-5-15 %): not upheld.** No source supports it; the overlap with other losses is a judgment. Restored.

**Changed the other way:** the share weathered was 0.45-0.80-0.97 in (c) against 0.85 in (b). Now 0.55-0.85-0.97: the [Woodstock field](https://www.remineralize.org/wp-content/uploads/2022/05/1-s2.0-S1750583619305079-main.pdf) implies 0.41-0.51 in 20 weeks, counting carbonate only. Both changes together: $1,460 to $1,420, plan $547 to $537.

**(b) to (c), risk by risk.** Prices, sulphur, emissions, withheld credit, unspread rock and failed fields stay with an established practice and belong in (c); chance of never being established is in (d) only. Failed fields overlaps somewhat with the soil loss. The wait is not a second count of slow weathering (the share weathered says how much, the wait says when) and is already in (b). No one risk makes the factor. Centring every spread's mode on (b)'s value still gives $1,210, because the spreads reach further down than up.

**Kind side.** Rock at $25 assumes an unquoted discount on the [2021 list price](https://www.canadianwollastonite.com/wp-content/uploads/2022/01/Aricle-Farming-with-rock-dust-could-boost-crops.pdf) (CAD 39, about $32 today); haulage of $9 is a little under the CAD 15 gap to the CAD 54 delivered price. Soil carbonate, above, is the largest unpriced doubt.

**Also changed:** the 0.036 rows are relabelled and removed from [ratios.csv](ratios.csv) and [ledger.csv](ledger.csv), since one year's removal is not a yield.

**What would settle most of the rest:** the registry's verified issuance and monitoring report for these farms: rock by year, gross removal, each deduction, and the share weathered.
