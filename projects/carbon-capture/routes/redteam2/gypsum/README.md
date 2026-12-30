# Gypsum on bauxite residue: does adding calcium bring air removal to $5?

**No. It does not reach $5, $10 or $20 per net tonne: documented-worst is no net removal, central about $3,000, best-defensible $44, and no documented site offers additional tonnes.** An earlier note dropped this candidate on the price of bought gypsum; this one prices it. It is AI desk work from 31 December 2026, checked by a second AI session (last section): no measurement, quotes or expert review.

Costs are 2025 US dollars per net tonne of CO2 from ambient air (input price years are mixed). Tags: [S] read in an opened source, [D] derived in [`attempt.py`](attempt.py), [N] sibling note, [A] assumed.

## The route

Gypsum is worked into bauxite residue where it lies. It brings calcium only; the alkalinity is the residue's own soda and the CO2 comes from open air. Calcite forms and sodium sulfate drains away.

**The catch is the baseline** [D]:

- **Caustic soda** left in air takes up CO2 by itself, as sodium carbonate. Gypsum then turns that into calcite and takes **no extra CO2**. The gain is durability only.
- **Bicarbonate** loses half its carbon: 2 NaHCO3 + CaSO4 gives CaCO3 + Na2SO4 + CO2 + H2O.
- New removal comes only from soda that would otherwise never carbonate (buried, capped or returned to the refinery), or from extra alkalinity drawn out of the solids.
- The ceiling is one CO2 per calcium: 256 kg per tonne of gypsum, or **3.9 t of gypsum per tonne**.

## What has been measured

- In an outdoor pilot without added calcium, air CO2 [neutralized the pore-water alkalinity alone](https://doi.org/10.1016/j.jhazmat.2016.12.020); added calcium produced further carbonation to calcite [S, abstract]. So the pore-water soda did carbonate without gypsum. The abstract gives no tonnage for the further gain.
- Sixteen years after 3% gypsum, sand and compost were worked into one plot, inorganic carbon was [1.5% in the top 10 cm, against under 0.5% untreated, with no difference below](https://eprints.whiterose.ac.uk/id/eprint/124757/8/acs.est.pdf) [S]. That is 12-18 kg of CO2 per tonne averaged over 30 cm; the gypsum can account for at most 7.7 [D].

## Cost

| Input | Worst | Central | Best |
|---|---:|---:|---:|
| Soda that would carbonate without gypsum | 100% [S, abstract] | 50% [A] | 0% [A] |
| Gypsum calcium becoming calcite [A] | 25% | 50% | 100% |
| Gypsum delivered, $/t | 40 [S] | 30 [S] | 1.31, load and short haul [N] |
| Field work, $/ha per 0.6 m layer [N, A] | 5,000 | 2,000 | 500 |
| Emissions, kg CO2e/t gypsum [S, A] | 45 | 42 | 12 |
| **Net factor** [D] | none | 0.34 | 0.95 |
| Gypsum and work, $ per net tonne [D] | - | 1,940 | 21 |
| Overhead [D] | - | 291 | 2 |
| Monitoring and registry [D on N] | - | 745 | 21 |
| **Total** [D] | **no net removal** | **2,980** | **44** |
| Tonnes of CO2 a year at one site [D] | 0 | 800 | 19,600 |
| Durability | - | A | A |

The $30-40 price and 40 kg of emissions are from an [industry assessment](https://international-aluminium.org/wp-content/uploads/2026/01/Bauxite-White-Paper-FINAL.pdf) [S]. Field work is charged because it replaces no existing operation. Water (rain) and land are taken as free.

| Change [D] | $ per net tonne |
|---|---:|
| Central, but no soda would carbonate anyway | 765 |
| Best, but half would carbonate anyway | 86 |
| Best, with gypsum at the [$13 US mine-gate price](https://pubs.usgs.gov/periodicals/mcs2025/mcs2025-gypsum.pdf) [S], no haul | 108 |
| Best, with gypsum at $30 delivered | 195 |
| **PAPER CASE:** gypsum and all field work free | 19.9 |

Monitoring uses the [ancillary note](../../replication/ancillary/README.md) [N]. Only its fixed share was rescaled below 100,000 t, so small cases are probably too cheap.

## Sites

Tonnage rests on the [industrial note](../industrial/README.md) [N]: 1.4-3.6 Mt of residue a year at one refinery and 3.5-5.7 kg of liquor uptake per tonne. The measured plot was closure rehabilitation done anyway, so it is baseline. **Documented additional supply is zero.**

## Limits

The deciding input is **how much soda would carbonate without gypsum**; the 50% is a guess. Not priced: soda lost to the refinery, sulfate drainage and impurities in waste gypsum. Extra uptake from solid phases could raise the ceiling; the full pilot paper may hold that rate.

Run `python3 -B attempt.py`; it writes [`results.csv`](results.csv) and [`ledger.csv`](ledger.csv).

## Independent check (31 Dec 2026, second AI session)

- **Confirmed:** both generated CSVs matched byte for byte before edits; the ledger has the 15 standard columns and no row at or below $5; 3.9 t of gypsum per tonne; the monitoring formula. Sources were not reopened, except that I had read the pilot abstract and industry paper for the industrial note.
- **Counting.** The chemistry was right, but the headline did not apply it. Crediting all calcite as new is now the best case only. Central takes 50%. Worst is no net removal, since the pilot's pore water carbonated without calcium. The bicarbonate loss was missing.
- **Tonnage error.** The old "half would carbonate" test ($2,216) did not halve the tonnes a year, so its monitoring was too low.
- **Field work** was $3-10 per tonne of gypsum, less per hectare than the industrial note charges for the same passes. It now uses that note's rates.
- **Waste gypsum** at $1 was below the study's $1.31 load-and-haul rate.
- **Old to new:** 5,650 / 670 / 39 becomes no net removal / 2,980 / 44; 400 / 3,200 / 19,600 t a year becomes 0 / 800 / 19,600. With the old counting and the new work rates, worst and central are 8,470 and 765.

**For the study's summary.** Adding gypsum to bauxite residue costs about $44 per net tonne at best and about $3,000 centrally, and removes nothing extra where the soda would carbonate anyway; no documented site offers additional tonnes.
