# How often is the same grade ordered again?

**We could not answer this from open data. No file we retrieved has both an order date and a material grade, so we cannot bound how long a remnant can usefully wait.** One promising file, a dated aluminium sales extract under CC BY 4.0, was not retrieved because its host answered our script with a bot check.

24 December 2026. AI analysis of public data, without independent review. The datasets come from specific firms and industries. They may not represent a small shop. No material saving was measured.

## Files found

"Real" is the publisher's statement. We did not verify it with the firms.

| Data and authors | Licence | Industry | Size, dates, grades | Real? | Verdict |
|---|---|---|---|---|---|
| [Sales extract, aluminium rolling mill](https://data.mendeley.com/datasets/wynv6kmz4b/1), Ayanlowo, Bolu and Oyawale, 2020 | CC BY 4.0 | Aluminium coil and sheet | 77,896 records. A [later preprint](https://www.preprints.org/frontend/manuscript/66b38eafb55c8207bd6e5ddd8223e9c9/download_pub) reports August 2010 to December 2015, with thickness and width. Number of grades unknown | Yes | **Not retrieved** (bot check). Best lead |
| [One-week job portfolio](https://zenodo.org/records/23229885), Jurczyk-Bunkowska, 2026 | CC BY 4.0 | Sheet metal, one small or medium firm | 69 job lines, one week, no dates. 3 thickness classes. No material, size or quantity | Yes, anonymised | Too little |
| Coil slitting instances, Soto-Sánchez and others, [2025](https://zenodo.org/records/14601246) and [2024](https://zenodo.org/records/13918318) | CC BY 4.0 | Steel, one Spanish firm | 20 instances in each. Thickness, width and weight. No date field. Orders drawn at random from about 300 past orders | Real orders, assembled instances | No time order |
| [Coil cutting instances](https://zenodo.org/records/10123916), Sierra-Paradinas and others, 2023 | CC BY 4.0 | Same setting | 12 instances. No date field in the readme | Real subset | No time order |
| Honeycomb cardboard, Terán-Viadero and others, [2023](https://zenodo.org/records/10185247) and [2024](https://zenodo.org/records/10555354) | CC BY 4.0 | Cardboard, one firm | 6 and 8 orders. Item sizes and demand. No dates or grades in the readme | Yes | No time order |
| [Production postings](https://www.kaggle.com/datasets/engamohammed/production-timing), Kaggle user `engamohammed` | CC0 | Furniture factory | 2023. Two files with 4,668 and 3,990 production orders. 64 and 114 item names | Uploader says yes | Dated, but items are product types such as "Sofa". No board grade or size |
| [Building-supply sales](https://www.kaggle.com/datasets/atylaaalharits/building-supply-store-sales-2020-2025) | CC0 | Retail store | 30,000 rows, 2020 to 2024, 71 product names | Unclear | Rejected. Retail sales, not cut orders. No steel grade, board thickness or cut length. Some names carry a size, such as rebar diameter |
| [Brightline](https://www.kaggle.com/datasets/omarkoryakin/brightline-manufacturing-sales-and-quality-data) and a [hardware retail set](https://www.kaggle.com/datasets/datatalesbyagos/retail-hardware-salesventas-ferreteria) | CC BY 4.0 | Bike parts, retail | Not measured | No, both say invented | Rejected |
| [Usable-leftover instances](https://data.mendeley.com/datasets/ddc79swng4), do Nascimento, Cherri and Oliveira, 2021 | CC BY 4.0 | Benchmark | Not opened | No, generated | Rejected |
| ROADEF/EURO 2018 batches, already used in [GLASS.md](GLASS.md) | Project's existing input | Flat glass | Batches of one glass type, no order dates | Challenge data | No time order |
| IEEE DataPort [steel rule set](https://ieee-dataport.org/documents/feature-set-and-rule-set-steel) | Unknown | Steel | Unknown | Unknown | Not opened. Needs an account |

We searched Zenodo, Mendeley Data, figshare, 4TU, DataCite, Kaggle, Hugging Face, GitHub and the general web. Harvard Dataverse did not answer our queries. This was a keyword search, not an exhaustive one. A suitable file that we did not find may still exist.

## Results per dataset

No dataset qualified, so there are no gap distributions and no shares for D = 7, 30, 90 or 180 days. There is no `reorder.csv`.

The one observation we can report is narrow. In the one-week portfolio, 28 of 69 job lines carry a sheet thickness class. The counts are 10, 11 and 7. So each class appears several times within that week. A class is thickness only. It does not separate steel from aluminium or one coating from another. It says nothing about rare grades.

We did not use the furniture file as a stand-in. Repeats of "Sofa" or of a department do not show that the same board was ordered again.

## Comparison with shelf life and our simulations

[PRACTICE.md](PRACTICE.md) reports coated-glass supplier limits from one day (opened packs of cut sizes) to 6 months, no limit for some products, and 24 hours once processing starts. Our simulations measure waiting in orders: `E = 0, 2, 5, 10` or no limit in [online_horizon.py](online_horizon.py). [rack_robustness.py](rack_robustness.py) also uses calendar expiry with a mean of 2, 5 or 10 days, with orders about one day apart. Neither choice comes from an observed order stream. That is still true.

For scale only, suppose orders of one grade arrived at random (a Poisson process) with mean gap `g` days. The chance of another within `D` days is `1 − exp(−D/g)`. This is an assumption, not data. Real orders often come in bursts.

| Wait `D` | 7 days | 30 days | 90 days | 180 days |
|---|---:|---:|---:|---:|
| Longest mean gap for a 50% chance | 10 | 43 | 130 | 260 |
| Longest mean gap for a 90% chance | 3 | 13 | 39 | 78 |

A later order of the same grade is necessary for reuse, not sufficient. The piece must also fit, survive storage and be found.

## What a shop log needs

One row per order line, including orders served from the rack:

1. Order date, and cutting date if different.
2. Grade: material, thickness, and colour or coating.
3. Width, length and quantity of each piece.
4. For each remnant: date made, size, grade, and date reused or discarded.

Items 1 to 3 answer the reorder question. Item 4 shows what really happens to remnants. Twelve months or more would help, because a gap longer than the log cannot be seen.

## The aluminium file

A person can download `salesDataset.csv` from the dataset page in a browser. Keep it outside the repository. It is 7 MB. Then run the `--log` mode below. It prints the columns. Choose the date and grade columns from them. We have not seen those columns ourselves. The preprint reports 77,895 rows and 13 variables, while the dataset page says 18 features.

Even then, a rolling mill serves many customers. Its grades may well repeat more often than in a small cutting shop. Read any result as that mill's, not a shop's.

## Reproduce

```
python3 projects/material-yield/reorder.py --selftest
python3 projects/material-yield/reorder.py
python3 projects/material-yield/reorder.py --log PATH.csv --date COLUMN --grade COL1,COL2 --weight COLUMN --out reorder.csv
```

The second command downloads four small files, checks each SHA-256 and prints the screening counts for the one-week, coil-slitting and furniture files. Counts for the other rows are not produced by the script. Downloads go to a temporary directory. The script uses only the standard library. `--date` also accepts three columns for year, month number and day.

In `--log` mode, a later order means a later calendar day. Orders too close to the end of the log to be followed for `D` days are left out. Weights are the chosen column, or one per row. The self-test checks this arithmetic on a six-row example worked by hand. We have run the mode on no qualifying data.

## Second check, 24 December 2026

A second AI session ran the script and compared the note with it. This is an AI check, not expert review. The self-test passes, and the full screen on the cached, hash-matching files reproduces the counts in the table for the one-week, coil-slitting and furniture sources. It recomputed the order counts, thickness counts and the Poisson table with its own code. It corrected four statements: the building-supply file does carry some sizes; the script does not print counts for every row; and two sentences were reworded. Not checked: the preprint's date range and its 77,895 and 13 figures, the uploader's description of the building-supply file, the rows marked not opened, and whether the search was complete. The `--log` mode has still not been run on real data.

[Back to the project](README.md)
