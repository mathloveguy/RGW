# How far can tonight's source readings be trusted?

1 January 2027. AI audit, by an AI session that wrote none of the audited notes. Not expert review. It asks only whether a figure is in the source the note names, with the same meaning. It does not judge the source, the models or the assumptions.

## Findings

1. **36 of the 40 figures matched their source.** 33 in the primary source, 3 only in a secondary one (a news article, a press report of a bank report, a paper quoting another study). None was contradicted or missing.
2. **One differs in meaning.** The number is right but it is a time-limited fee that the slurry model charges for good.
3. **Three could not be checked.** Two were not attempted because the site had refused an earlier session tonight. One page opened without its calculation view.
4. **The sample is not random.** I picked 40 figures that carry headlines, at least two per note, and listed them in [sample.csv](sample.csv) before opening any source. It says little about lesser figures, or about assumed inputs, which drive most results.

## The three problems that matter most

**1. Los Angeles slurry cost includes a fee that stops after 47 months.** The [2010 contract](https://cityclerk.lacity.org/onlinedocs/2010/10-0070_rpt_cao_12-10-09.pdf) pays $128,100 a month for a fixed $6,020,710 over 47 months. It also buys a technology license and engineering for a third well. `slurry_e20.py` charges it in every year. I reran a copy of the script without it, which is a **lower bound**, not a correction: some monitoring and well upkeep would continue after the contract.

| Slurry, $ per net t | Note | Without the fee |
|---|---:|---:|
| Los Angeles today, expected (central) | 1,200 (708) | 802 (459) |
| Los Angeles enlarged, expected (central) | 739 (418) | 529 (292) |
| Kansas and paper case | unchanged | unchanged |

The route still does not come near $20. The sentence "expected to cost $739 to $1,200 where documented" would have a floor of about $529, and Kansas at $840 would sit above enlarged Los Angeles.

**2. Two slurry results rest on pages a second reader could not open.**
- The 2005-06 cavern and slurry-injection fees ([Argonne](https://publications.anl.gov/anlpubs/2006/09/57244.pdf)) are the only basis for replacing the sweep's $21.5-37 paper case with about $85-590. The first slurry session reports opening them; its checker got 403.
- The Kansas throughput of 77,000 wet t a year comes from an [AP article](https://ktar.com/national-news/from-oil-field-storage-to-climate-tool-the-salt-caverns-now-swallowing-sewage-sludge) that one session reports opening and another was refused. It sets $291 central and $840 expected.

**3. The Kansas carbon content is only partly checked.** The [registry entry](https://registry.isometric.com/ghg-entry/rmv_1KKVT4MV11S0BC9W) shows 8.69 t net, as noted. The wet and gross tonnes behind "carbon per wet tonne" did not load for me.

## By note

| Note | Sampled | Confirmed | Secondary | Differs | Could not open |
|---|---:|---:|---:|---:|---:|
| expected | 2 | 2 | 0 | 0 | 0 |
| effluent_sites | 3 | 3 | 0 | 0 | 0 |
| alkali_bound | 3 | 2 | 1 | 0 | 0 |
| biogenic_e20 | 4 | 4 | 0 | 0 | 0 |
| replication/fermentation | 3 | 3 | 0 | 0 | 0 |
| hub_e20 | 3 | 3 | 0 | 0 | 0 |
| replication/forest | 2 | 1 | 1 | 0 | 0 |
| replication/reconcile_forest | 3 | 3 | 0 | 0 | 0 |
| forest_design | 3 | 3 | 0 | 0 | 0 |
| renewal | 2 | 1 | 1 | 0 | 0 |
| slurry_e20 | 4 | 0 | 0 | 1 | 3 |
| sweep_e20 | 3 | 3 | 0 | 0 | 0 |
| claims_e20 | 3 | 3 | 0 | 0 | 0 |
| microbial/fieldcheck | 2 | 2 | 0 | 0 | 0 |
| **Total** | **40** | **33** | **3** | **1** | **3** |

## Corrections for the coordinator (notes were not edited)

1. `slurry_e20`: say the $128,100 fee runs 47 months, and show the case without it.
2. `alkali_bound`: 820,000 t a day at Keqiao is treatment capacity; the 170 Mt a year is the volume used.
3. `replication/forest` and `reconcile_forest`: the press report gives no period unit for the R$770 pasture lease. "Per year" is an assumption.
4. `claims_e20`: Planetary's 6,424 t delivered is for the supplier as a whole, not shown to be under the $31.3M contract.

## Headline inputs that nobody is recorded as opening

These come from the notes' own tags, not from this sample.
- `forest_design`: Humbo's 181,650 t issued was seen only in a search extract. The $19, $33 and $47 Humbo readings depend on it. This is the most exposed headline I noticed.
- `biogenic_e20`: the 800,000 t a year behind the Green Plains pipeline case is tagged unverified. Its check found it consistent with reported gallons.
- `sweep_e20`: the Lyons ethanol plant size and the distillery waste strength come from search summaries.

## Overall

Where a source could be opened, the sampled readings were accurate: all 37 matched in number and 36 in meaning. That supports the transcription of headline inputs, not the headlines themselves. The large uncertainties in these notes are assumed inputs, model choices and figures that no source gives.

## Method and limits

- One attempt per page on 1 January 2027; no retries, mirrors or contact. Pages and PDFs were read into temporary space.
- The two SEC filings were read through a page-reading tool that returns quotes picked by a small model.
- The field-trial figures were recounted from the copy already on this machine (checksum matches the note's).
- According to PubMed, the field article's abstract gives 2.02 t inorganic C a hectare a year, which is 7.4 t CO2 ([DOI](https://doi.org/10.1111/gcb.70216)).
- Full record: [audit.csv](audit.csv). `python3 summary.py` rebuilds [summary.csv](summary.csv). The slurry rerun copies are kept outside the repository.

**Later finding (1 Jan 2027):** The Los Angeles figures of $1,200 and $739 audited above have since been corrected to $1,120 and $699 ([slurry note](../../slurry_e20/README.md)).
