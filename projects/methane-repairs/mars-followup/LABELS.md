# What the released image labels add

**A large change at one source is visible well beyond the first quiet scene.** At DZA_S_012 in Algeria, all 103 clear images up to 12 October 2024 carry a plume label. On 14 October the first clear image without that label appears. Through year end, 34 further clear images on 29 dates also have no plume label. Keep the observation interval separate from the operator's work date.

The [UNEP case sheet](https://wedocs.unep.org/server/api/core/bitstreams/81dc3a85-375f-4fdc-b405-540e1d985959/content) describes an unlit flare caused by a passing valve and a correction dated **15 October**. [Mateo-García et al., v3, Figure 5](https://arxiv.org/html/2511.21777v3) give **14 October** for cessation. Using the sheet's date, the earlier period includes the 14th, giving **103 of 104** positive clear images on **94 of 95** days. The released dataset does not establish the time of repair or exclude lower emissions.

## Check exposure in the same season

Use [released image labels](https://doi.org/10.57967/hf/5879), including `Not Used` records for the earlier comparison. The dates below cover 16 October through 31 December of each year.

| Year | Clear images | Distinct clear dates | Positive images |
|---|---:|---:|---:|
| 2021 | 30 | 28 | 30 |
| 2022 | 30 | 28 | 30 |
| 2023 | 30 | 28 | 30 |
| 2024 | 34 | 29 | 0 |

* Of the 90 earlier images, 49 occur in the training split and 41 are outside the modelling splits. All 165 released images for 2024 at this location are in the test split. In 2024, 129 fall by 12 October, one on the 14th and 35 after the 15th. Only the 138 marked clear enter the principal comparison. A missing or unusable image never counts as quiet.
* After the 15th, 26 clear Sentinel-2 and eight Landsat images cover the site. **Twelve products on eleven dates** also have a clear positive label at a different location 4.2–20.9 km away. A total loss of observability across each entire product cannot explain those dates. Terrain, wind and plume strength still differ locally.
* **22 of 34** images match an earlier positive in the same season on the same platform and orbit/tile or path/row, within 1 m/s and 45° in wind, both speeds over 0.5 m/s. Requiring the same wind model reduces this to **12 of 34**. An earlier match can be reused. The comparisons are descriptive and correlated.
* Our [optical screen](optical/) independently checks a narrower question using the same acquisitions. Of 124 linked Sentinel-2 products on the chosen tile in 2024, 118 pass. Those include **16** classified by MARS-S2L as problematic (nine bad retrievals, four cloudy and three shadows). The screen also misses four clear images including two positives. One other tile was outside the comparison. A bright surface and a favourable scene classification cannot substitute for a retrieval check.

## Scale and limits

[The published methods, p. S7](https://ndownloader.figshare.com/files/71865207#page=7) annualize the average estimated hourly flux across included 2024 images by multiplying by 24 and 365. They report 27,500 t CH₄ per year. In the pinned release, each of the 103 positive images has one validated plume, one matching portal product, and a research flux estimate. The average is 2,994.934 kg/h. The same multiplier gives **26,236 t/year**. Weighting each positive UTC day equally gives 25,557. Using the current portal's 103 corresponding rates gives 26,071. All 103 rates differ between the two products by more than 0.5 kg/h. The [public figure code](https://github.com/UNEP-IMEO-MARS/marss2l/tree/10ad005d933e7d77b0dd07051f687f11268bf735/notebooks/figures) did not identify the exact input list used for the annual figure. The image table stores zero in the other 62 rows including cloudy and unusable scenes. They are excluded from this pre-change rate.

These are conditional annualizations. Neither the duration of operation in the absence of intervention nor the flux between overpasses is observed here. Recover the precise sample and estimation version before comparing a public claim to a monitoring target. These calculations give no credit to this project for reducing methane.

## Which cases have direct image evidence?

[The release](https://huggingface.co/datasets/UNEP-IMEO/MARS-S2L) ends in December 2024. Eleven of the [45 cases](cases.csv) have an earlier case month. For each, require one image location within 500 m of the source and only one MARS source within 500 m of that location. This descriptive rule retains **seven**. Three have no such location and one has multiple possible sources. A location centre can be offset from a release.

[The restricted 2024 table](labels.csv) compares clear images before and after the full case month. Only Algeria, KAZ_S_007 and TKM_S_081 have both earlier positive images and later clear images under this rule. In Kazakhstan the [reported dates disagree](CASE_CHECK.md). Only the October date permits this comparison. A zero for an empty window gives no evidence. [Oman](OMAN.md) illustrates a positive research label **within** the omitted month.

For Algeria the image centre lies 8 m from the portal point. All 103 positive research plume origins in 2024 lie within a metre of that point and their complete product multiset matches the portal's Sentinel-2 and Landsat observations. None of the 5,964 released plume UUIDs occurs in the portal ZIP. A direct UUID join would discard the evidence. Shared assigned locations, source selection and common imagery prevent independent replication of the underlying measurements. This is an AI-assisted consistency check.

## Reproduce

Place the [21 December portal ZIP](README.md#reproduce) outside the checkout. From this directory run the following commands in one shell. Only two metadata files are needed, together about 100 MB. The [reader](labels.py) verifies all three file hashes. It reports comparisons to standard error and writes the complete matching table to standard output.

```sh
meta=$(mktemp -d)
release="https://huggingface.co/datasets/UNEP-IMEO/MARS-S2L/resolve/c26b1d7e31a0c5241fa37c9140802622c215eb32"
for name in validated_images_all validated_images_plumes
do
  curl -qfsSL --proto '=https' "$release/$name.csv" -o "$meta/$name.csv"
done
python3 labels.py /path/to/mars.zip "$meta" > "$meta/labels.csv"
diff -u labels.csv "$meta/labels.csv"
python3 reconcile.py /path/to/mars.zip "$meta"
```

The image and plume tables, processed Landsat observations, and modified Copernicus Sentinel data are credited to UNEP IMEO and Mateo-García et al. [MARS-S2L](https://doi.org/10.57967/hf/5879) and [Eye on Methane](https://methanedata.unep.org/dict-mars-plumes). Derived summaries use [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
