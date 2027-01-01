# Cheap management switches in temperate and boreal land (E20)

AI model results from desk work; nothing measured by us; nobody contacted; no expert review. Storage for decades only (class C), **not durable removal**. All three are **paper cases**.

**Result.** None of three "switches" tried is cheap once the land payment, leakage and doubt are counted: expected cost is $139 a net tonne for a paid grazing ban on Chinese steppe, $579 for not cutting Finnish forest, and about $2,200 for deer culling to regrow Scottish woodland. None beats [earlier savanna burning](../fire_e20/README.md) (about $38 expected after its check) or meets $20. Checked by a second AI session (end of page).

## Designs (stated before the first run)

Each runs 30 years. Only extra carbon still there at year 30 counts, discounted by the year it is gained. All 30 years of costs, plus overhead, monitoring, a registry fee, a study, refusals and failures.

- **Deer:** cull harder on 60,000 ha, Cairngorms Connect type, so woodland seeds itself. No fence, no planting.
- **Graze:** pay Inner Mongolian herders to stop grazing land grazed now. Soil carbon only, 100,000 ha.
- **Defer:** pay Finnish owners, at the temporary-protection rate, not to cut. 20,000 ha.

## Results (2025 US$ per net tonne)

| | Deer | Graze | Defer |
|---|---:|---:|---:|
| Land cost, $/ha a year | 10 | 19 | 112 |
| Extra CO2, t/ha a year (30-year mean, after leakage) | 0.04 | 0.26 | 0.43 |
| Floor (every input at its best end) | 25 | 8.4 | 56 |
| Central inputs, works and allowed | 662 | 67 | 318 |
| Same, averaged over the input ranges | 477 | 68 | 311 |
| **Expected (E20)** | **2,180** | **139** | **579** |
| 10th percentile (median is "no removal") | 692 | 60 | 233 |
| Draws with no removal | 85% | 71% | 52% |
| Net t a year per project if it works (discounted) | 1,300 | 38,000 | 8,500 |

The graze floor is below $20. It needs a fast soil gain (0.9 t carbon/ha a year), little displaced grazing (20%), near-full compliance and cheap payment and monitoring all at once. It is not an estimate.

## What the evidence says

**Deer.** Culling does let trees spread. Cairngorms Connect [recorded 888 ha of newly regenerated forest](https://cairngormsconnect.org.uk/news/cairngorms-connect-and-the-capercaillie-action-plan) from January 2019 to March 2024, and a [LiDAR survey](https://www.cam.ac.uk/research/news/successful-woodland-expansion-in-scotlands-cairngorms-revealed-in-aerial-maps) found over 5,235 ha of young woodland on open land. But 888 ha in about five years is 0.28% of 60,000 ha a year: the whole range is paid for and a few percent of it turns into young trees. Estates spend about [£12/ha a year on deer and earn about £5](https://sefari.scot/sites/default/files/documents/Part%201%20-%20Case%20studies%20of%20moorland%20uses.pdf). Carbon may not rise at all: preliminary [paired plots at five Scottish sites](https://futurewoodlands.org.uk/wp-content/uploads/2026/02/RIG-2023-2-Project-report.pdf), 10-30 years after fencing or culling, found no significant change in total ecosystem carbon. Estimates for native woodland are about [1.9 t CO2/ha a year to 2050](https://www.forestpolicygroup.org/wp-content/uploads/2023/10/Future-Woodlands_Native-woodlands-and-carbon_-1.pdf). Even with no land cost, monitoring alone is about $131 a tonne at central values.

**Graze.** The state ban pays [7.5 yuan per mu (112.5 yuan/ha) a year](http://nm.people.com.cn/n2/2021/0919/c196667-34921830.html), and Inner Mongolia reports about 41 Mha that is grazed under a stocking limit. Estimates of herders' lost income are [6-11 yuan per mu](https://spj.science.org/doi/10.1080/20964129.2022.2052762). Soil carbon [stops rising after about 15 years](https://agris.fao.org/search/en/records/65df458f63b8185d9cabe265). No source opened gives a rate per hectare for this steppe; 0.4 t carbon/ha a year is a judgment. Fenced-versus-grazed pairs likely overstate, and a [synthesis for Tibetan grassland](https://www.frontiersin.org/articles/10.3389/fpls.2022.1042953/full) found no significant soil gain in alpine steppe. If a fifth of the grazed land joined and all worked, about 3 Mt CO2 a year.

**Defer.** A [preprint](https://arxiv.org/pdf/2503.23955) gives 102 euros/ha a year for Finland's 20-year temporary agreements in 2023. A forest-sector model gives [57-89% of forgone Finnish harvest cut elsewhere](https://doi.org/10.3390/f15020254) (the share falls as the cut grows, so a small project sits near the top; 80% is used). Even with no leakage the expected cost is $145.

## What carries the result

| Switch | Inputs | What would settle them |
|---|---|---|
| Deer | share of range that regrows; whether total carbon rises | the LiDAR maps repeated, with soil cores in paired plots |
| Graze | true soil gain; displaced grazing; compliance | a randomised ban with soil sampling over 10 years, and herders' stock and feed records |
| Defer | leakage; payment per hectare | harvest data for enrolled and matched owners; a market study |

To reach $20 at central values, land cost would have to be under about $3/ha a year for the ban and $2 for set-aside, against $19 and $112. For deer no land cost is low enough.

## Additionality, stopping, monitoring

- **Deer:** public and charity estates already cull for woodland, and Scotland wants it (chance of being additional judged 40%). If culling stops, grown trees mostly stay but new ones stop. Least monitoring: repeat LiDAR or drone survey, plus soil plots.
- **Graze:** additional only on land the state would not ban anyway (70%). If payment stops, grazing returns and the gain is lost. Needs soil sampling against unfenced controls. No route for an outside payer was read.
- **Defer:** many owners would not have cut within the term (60% additional). When the agreement ends the stand can be cut and all is lost; the design assumes renewal to year 30. Satellites show cutting cheaply.

Losses after payments end are not priced in any of the three.

## How sure

Low. The chances of consent, additionality and a real gain, the grazing rate, leakage in the ban, and monitoring costs are judgments. Several sources were read only as search-result text; [sources.csv](sources.csv) says which.

## Screened, not priced

- **Deer or possum control in New Zealand:** a government review, read in search text, judges the direct browsing effect on carbon likely small.
- **Keeping abandoned farmland from being cleared again:** additional only where clearing is coming, and no source for that rate was read here.
- **Pest control, other fire regimes:** not examined. Nitrogen on conifer forest is in [coverage_e20](../coverage_e20/README.md).

## Files

`python3 switch_north.py` writes `inputs.csv`, `results.csv`, `sensitivity.csv` and `ledger.csv` (seed 20261231, 200,000 draws). One change after the first run: a "monitoring at a third" sensitivity row was added; no input or design changed.

## Independent check (1 January 2027, second AI session)

**Confirmed.** The first version re-ran byte-identical. Re-read: 888 ha regenerated, the 15-year steady state, and the 57-89% Finnish leakage range. Deer and grazing-ban figures are unchanged.

**Changed.**
- Finnish leakage, middle value 0.70 -> 0.80: the model's rate falls from 89% to 57% as the harvest cut grows from 10% to 50%, and this project is far smaller than 10%. Expected 510 -> 579, central 212 -> 318; floor unchanged at 56.
- Grazing soil gain, tag only: the source cited for 0.5-1.16 t carbon/ha a year covers Tibetan alpine grassland and holds no such rate. The central 0.4 is a pure judgment.

**Not opened.** The Chinese payment page and the herders' opportunity-cost paper would not open; both stay search text.

**Worth more work?** No. Even with a real and additional gain the ban costs $68, and its land payment would have to fall from $19 to about $3 a hectare to reach $20. Losses after payments stop, still not priced, would only raise all three.

**For the summary page:** Paid grazing bans, harvest set-aside and deer culling in the temperate and boreal zones are paper cases at expected costs of about $140, $580 and $2,200 per net tonne, stored for decades only.
