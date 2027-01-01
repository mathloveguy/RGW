# One-off deep ploughing: the cheapest real deployment (class C)

**AI model results from desk work. Nothing measured; nobody contacted; no expert review.**

**Result.** The cheapest design priced here, one deep pass on sandy arable land in northern Germany, is expected at $91 per net tonne (floor $5.6; $63 if it is allowed and works), and this is a paper case. No design reaches $20, and what is removed is a one-off gain lasting decades (class C), not repeated or durable removal.

1 January 2027. 2025 US dollars per net tonne of CO2. Tags: [S] read, [D] derived, [A] assumed, [U] unverified.

## Findings

1. **The floors of 5.6 and 7.8 are not what anyone would pay.** [coverage_e20](../coverage_e20/README.md) expected $82 for ploughing, but that case joined a New Zealand pasture site, a carbon gain from old German cropland and a British price for ploughing "over 30 cm". Priced place by place, the figures are higher.
2. **A long field experiment found no gain from shallow inversion of grass.** In northern Germany, [ploughing to 30 cm at renewal did not raise soil carbon](https://doi.org/10.1016/j.still.2024.106076) over permanent grass, even after 18 years [S]. The main positive trial is New Zealand: [13.9 t C/ha after 4 years](https://publish.csiro.au/SR/SR17039) on one silt loam, and its authors say the gain may be temporary [S, second-hand page].
3. **The German gain is measured, but two papers from one team disagree.** Deep-ploughed cropland held [105 against 92 t C/ha to 1 m after 25-48 years](https://doi.org/10.1038/s41598-017-05501-y) on eight fields, only three of them sandy; forest sites gained nothing [S]. An earlier paper on ten fields, five sandy, reports [42% more](https://doi.org/10.1111/gcb.13289) [S], about 39 t C/ha on the same base [D].
4. **Cheap monitoring is possible but saves little.** Surveying 63 paired sites four times costs about $244,000 in present value [D on A]. It moves the expected cost by only $1-10.

## The design, stated before computing

Invert once, on mineral soil, promise 30 years without another inversion, and prove the gain by sampled survey.

- **New Zealand pasture:** at a renewal the farmer would do by direct drilling, plough to 30 cm instead and pay the difference. Flat, stone-free, high-producing grassland. About [2.0-2.6 million ha](https://doi.org/10.1111/gcb.15561) are judged suitable [S].
- **German sand:** one contractor pass to 55-90 cm on arable land; no grassland, no peat.
- **West Coast flipping:** [coverage_e20](../coverage_e20/README.md)'s inputs, with sampled monitoring and a smaller gain (below).

| | NZ pasture | German sand | NZ flipping |
|---|---:|---:|---:|
| Worst / central / best | 1,460 / 66 / 7.6 | 1,490 / 60 / 5.6 | none / 140 / 16 |
| **Expected** | **217** | **91** | **432** |
| If allowed and it works | 120 | 63 | 289 |
| 10th percentile | 91 | 42 | 152 |
| Draws at or below $100 | 15% | 49% | 4% |
| Draws with no removal | 48% | 37% | 63% |
| Net t CO2 a year | 59,000 | 21,800 | 6,200 |

"None" means no net removal. Practically no draw reaches $20.

## Why the gap from 5.6 to 82

Inputs of the old case changed in order from best to middle, then spread, then failure ([gap.csv](gap.csv)).

| Step | Adds, $ | Can a design remove it? |
|---|---:|---|
| Floor | 5.6 | |
| Ploughing, lime and nutrients | 9.2 | Partly: timing with renewal; nutrients stay |
| Yearly loss of the gain | 6.6 | Partly: a promise, not a certainty |
| Soil sampling, programme, overhead | 4.7 | Sampling mostly; the rest no |
| Gain size, nitrous oxide, baseline | 5.7 | No: nature and farmers decide |
| = all inputs central: 31.8 | | |
| Spread of prices and gains | 26 | Only by measuring them on the land |
| Chance of no gain (30%) | 24 | Only by a test of the gain |
| Refusal | 0.2 | Already small |
| **Expected** | **82** | |

For flipping (7.8 to 122): yearly loss 20, no gain 20, would flip anyway 16, spread 14, price 14, cattle gases 13.

## What decides the answer

| One change to the design | Expected, $ |
|---|---:|
| German sand: gain as first published (4, 10, 18 t C/ha) | 158 |
| German sand: gain as the [institute's fact sheet](https://humus-klima-netz.de/wp-content/uploads/2023/06/HumusKlimaNetz_Massnahmen-Steckbriefe_komplett.pdf) for sand (20-60 t C/ha) | 43 |
| ... and the low price below | 27 |
| German sand: price as coverage_e20 ($60-400, mode 130) | 56 |
| ... and the gain known to exist | 39 |
| ... and no yield loss, payment or nutrient cost | 23 |
| German sand: chance of no gain 15% / 45% | 75 / 115 |
| NZ pasture: gain known to exist | 120 |
| NZ pasture: no yield loss, payment or nutrients | 90 |
| Flipping: gain range as coverage_e20 (40, 80, 179) | 121 |

- **Gain.** $20 would need about 40 t C/ha on German sand with central costs. That is the top of what is published: about 13 in the later paper, about 39 in the earlier one [D]. We use 4, 13, 39.
- **Price.** The central $565 rests on a Dutch figure of about EUR 500 seen only in a search summary [U]; the page refused. The British [GBP 103.72](https://www.fwi.co.uk/machinery/naac-contractor-price-guide-2026-27) [S] is for ploughing over 30 cm, not 90 cm. The German fact sheet calls the measure expensive and leaves the price to individual quotations [S]. **A written quote for 55-90 cm is the most useful single document.**
- **Chance of no gain.** Judged: 45% for New Zealand pasture (one short trial for, one long experiment against), 30% for German sand.
- **Test.** One round of paired sampling on old deep-ploughed fields costs about $113,000 [D on A]. A positive result would still leave $64 on German sand ($39 at the low price). Only the fact-sheet gain, the low price and certainty together give $19.
- **Flipping gain.** A [study](https://doi.org/10.1111/gcb.14588) reports 179 t C/ha more after 20 years. New topsoil holds only 97 t, 72 above its start [S, D]. Burial moves carbon and adds none, so removal from air cannot be 179. We used 30, 60, 90 [A]. With the study's difference taken at face value the figure would be $50, which we do not accept. A 2021 correction would not open.

## The buried carbon: is any of it class B?

None is counted as class B. Buried topsoil was already out of the air; burying it removes nothing. The gain at any time is what survives below plus what new roots rebuild above, minus what stood there before.

- Deep-ploughed loamy soils kept [56% of the buried carbon after about 45 years](https://doi.org/10.1111/gcb.13289); sandy ones decomposed it more slowly [S].
- If new topsoil refills fully, the gain at year 100 would be the buried remainder: 18 to 50 t C/ha, depending on the decay assumed ([buried.csv](buried.csv)) [D]. The upper end exceeds the 13 measured in the later paper.
- Nobody has measured beyond about 50 years, the refill needs continued cropping or grass, and one later deep inversion undoes it. This is a possible upside, not a result.

So this is **a one-off gain**: roughly 9 to 13 t C (33 to 48 t CO2) a hectare in the central cases, built over decades, then finished. It lasts while nobody turns the soil back.

## Farmers, permits, yields, re-ploughing

- **Adoption.** New Zealand farmers renew about [8% of paddocks a year](https://www.nzagrc.org.nz/assets/Publications/NZAGRC-Report-Soil-inversion-for-enhanced-C-storage.pdf) (2008 survey) [S]. Our 15,000 ha a year is about a tenth of renewal on suitable land [A]. Deep ploughing has been less common since the 1970s, so the remaining suitable land may be limited.
- **Permits.** No New Zealand consent for pasture ploughing was found, which is not proof. Lower Saxony restricts breaking up grassland in defined areas [U, search summary]; the design uses arable land. How much suitable, not-yet-ploughed sand remains was not found.
- **Yields.** Only losses count. A review of deep tillage found +6% on average but losses in about 40% of comparisons, more on silt [U, summary]. Irish lysimeters gave [about half the first cut](https://teagasc.ie/wp-content/uploads/media/website/publications/2021/SOW14-GPLER-SP23-PFR-MB---Accelerated-soil-C-sequestration-through-targeted-use-of-full-inversion-tillage-when-renewing-permanent-pastures-and-grasslands.pdf) after deep ploughing [S].
- **Re-ploughing.** Assumed: on average 14% (New Zealand) or 9% (Germany) of land is inverted again within 30 years and loses four fifths of the gain, besides about 1% yearly loss.

## Limits

- By the author, no input or design changed after the first run (the check changed one, below); four one-change rows (old ploughing price, old flipping gain) were added then.
- No Danish cropland study was found. No registry has accepted the survey design, and its site-to-site spread is assumed.
- Carbon is counted as in coverage_e20: spread over 20 years, discounted at 7.5%, held at year 30. For German sand this is generous.
- Reflectance and nitrate loss are not priced.

Reproduce: `python3 -B plough.py` (standard library, seed 20261231). It writes every CSV except `sources.csv`.

## Independent check (1 January 2027, second AI session)

AI check, not expert review. The figures above are the corrected ones.

**Confirmed.** Two reruns as received were byte-identical. Re-read at source: 105 against 92 t C/ha; no gain from 30 cm ploughing in the 18-year grass experiment (topsoil only); the New Zealand costs of NZD 145, 395 and 135; the British price of GBP 103.72, for "over 30 cm" only. New Zealand and flipping figures are unchanged.

**Changed.** German sand: gain 4, 10, 18 -> 4, 13, 39 t C/ha. The note had listed the 42% result in its sources but not said that it conflicts with the 13 t it used, nor that five of the eight fields behind the 13 t are loess, not sand. The team's own fact sheet takes 20-60 t C/ha in 20 years on sand, by a conversion it does not show. Floor 10.8 -> 5.6; central 77 -> 60; if it works 110 -> 63; **expected 158 -> 91**; 10th percentile 78 -> 42. Two lever rows were relabeled: they fix the gain at a multiple of its middle value.

**Not settled.** The $565 price. Three searches found no price for 55-90 cm, so it stays [U]; the low price is not supported for this depth either.

**Ruling.** "No design has an expected cost of $20" holds. "The best is about $100-160" was too high: the best is about $91, and $43 to $158 depending on which published gain is right. Settling the two papers' difference, from the full text of the 2016 paper, is worth more than a quotation.
