# One post-action observation appears in only one of two UNEP products

**Request an image disposition before treating OMN_S_002 as resolved in a follow-up register.** The [case sheet](https://wedocs.unep.org/bitstreams/a727fbb1-060e-42bd-a30a-1ab1fe93e1d3/download) records pilot gas adjustment and flare relighting on 16 January 2024. It reports no further detection. A [released research dataset](https://doi.org/10.57967/hf/5879) labels a 31 January Landsat 8 image positive at that source, 15 days later. The operational [MARS archive](README.md#reproduce) checked on 21 December 2026 ends its six records for this source on 8 January 2024.

The discrepancy matters even with full agreement on dates. Excluding the entire action month leaves 66 clear dates with no positive label through December. Starting the next day gives **one positive among 72 clear dates**. Keep the research label separate from the [portal counts](TIMING.md). Its retention, review status in the operational system and component attribution are unresolved.

## Is this just a similar name or a different product version?

* The [image metadata](https://huggingface.co/datasets/UNEP-IMEO/MARS-S2L/tree/c26b1d7e31a0c5241fa37c9140802622c215eb32) record `a6de085b-4aae-4c74-9da3-39b90463ecb1` gives 06:40 UTC, a clear mask and no notification flag. The plume table contains one validated label for it, `4ee7f000-6832-4ecd-b030-b7281f65c419`. The image centre is 379 m from the case source. The **plume origin** lies within 1 m of the assigned portal point. Such close agreement can reflect shared source assignments.
* All five positive rows under the same research source identifier use the same origin. The other four match OMN_S_002 by exact product and date on 24 November, 5 December and 9 December 2023 and 8 January 2024. A separate AI check linked these without needing the January 31 row.
* The portal has no `LC08_L1TP_159044_20240131_20240131_02_RT` even under another source. Removing the processing date and tier from this [USGS product ID](https://www.usgs.gov/landsat-missions/landsat-collection-2-level-1-data) also gives no match. No portal observation by any sensor that day is within 500 m.
* Across all **1,827** validated 2024 oil and gas plume rows in the released test split, **1,823** link to distinct portal rows by exact product, UTC day and a unique location within 10 m. Bahrain has one matching product with the closest point 128 m away. Three products are absent, in Oman, Algeria (30 December) and Russia (9 April). Russia has a nearby same-day EMIT observation. One controlled release outside the test split is excluded. These counts describe cross-dataset agreement. Both products draw from the same programme, and neither constitutes independent truth.

Two simple explanations look unlikely. The [USGS Tier 1 version](https://landsatlook.usgs.gov/stac-server/collections/landsat-c2l1/items/LC08_L1TP_159044_20240131_20240208_02_T1) is also absent. The [UNEP publication FAQ](https://www.unep.org/en/what-we-do/energy/methane/international-methane-emissions-observatory/mars-frequently-asked) includes unnotified observations. Of 122 research plumes in this test split on unnotified Landsat 8 real-time images, **121** link under the same rule. Oman is the exception. The [operational review](https://wedocs.unep.org/server/api/core/bitstreams/5b3a6bcb-6572-4230-89f3-470b5b849d56/content#page=25) could lead to a different decision. No case-specific reason was found.

## Does the research label have corresponding data?

Yes. The four released files reproduce a nonempty label on a cloud mask coded clear throughout. The nearest labelled cell centre lies 23 m from the portal source. The bearing to the label centroid is 303° clockwise from grid north, compared with 333° for the research table's wind vector adjusted for grid convergence. [Landsat SWIR bands have 30 m resolution](https://www.usgs.gov/landsat-missions/landsat-8). The grid is resampled to 10 m, so adjacent cells are dependent.

| Location on the released grid | Cells with all four SWIR inputs positive | Median supplied enhancement, ppb | Median change in log(B06/B07) |
|---|---:|---:|---:|
| Inside label | 1,458 | 344.3 | 0.019780 |
| Outside | 38,143 | 182.5 | 0.016086 |

The ratio change subtracts the 30 December background in the same product. The B07 maximum lies outside the label, 192 m from the assigned source. [A 74-image Sentinel-2 check](SEPARATION.md) shows bright signals at that second location on both sides of the January 16 action. These are checks on a shared retrieval and its selected pixels. The comparison cannot resolve warm equipment, surface differences, background selection, a plume from another component or a later rejection. No new gas detection, emission rate or repair failure is inferred.

## Resolve and reproduce

Ask the [MARS data team](https://methanedata.unep.org/contact) whether this row was superseded, excluded, assigned elsewhere or retained, and which disposition should inform post-action review. Keep the sheet and both dated datasets until the answer is documented.

Use the [pinned metadata and archive](LABELS.md#reproduce). Run `python3 reconcile.py /path/to/mars.zip "$meta"` for the linkage. For the optional pixel check use the [optical environment](optical/) and imagecodecs 2026.11.11. Within the same shell run

```sh
mkdir -p "$meta/oman"
base="https://huggingface.co/datasets/UNEP-IMEO/MARS-S2L/resolve/c26b1d7e31a0c5241fa37c9140802622c215eb32"
stem="data/test_2023/45/dda266f2-0dfb-432e-8052-8084206e6df4_a6de085b-4aae-4c74-9da3-39b90463ecb1_"
for k in label cloudmask ch4 s2
do
  curl -qfsSL --proto '=https' "$base/$stem$k.tif" -o "$meta/oman/$k.tif"
done
python3 oman_mask.py /path/to/mars.zip "$meta"
```

[Metadata check](reconcile.py) · [Image check with file hashes](oman_mask.py). These calculations select, join and summarize UNEP IMEO MARS and Mateo-García et al. MARS-S2L records and processed Landsat data. The derived comparisons are shared under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). No raw files or source coordinates are republished.

## Independent check, 24 December 2026

This is an AI check, not expert review. Nothing was sent. No error was found in the text that could be checked, so no sentence above was changed. A satellite label and a modelled rate are not verified site conditions.

| Claim | Where checked | Finding |
|---|---|---|
| Image `a6de085b-4aae-4c74-9da3-39b90463ecb1`: Landsat 8, 31 January 2024 06:40 UTC, clear, positive, not notified | [MARS-S2L](https://huggingface.co/datasets/UNEP-IMEO/MARS-S2L/tree/c26b1d7e31a0c5241fa37c9140802622c215eb32), `validated_images_all.csv` | Confirmed |
| Plume `4ee7f000-6832-4ecd-b030-b7281f65c419`, validated, product `LC08_L1TP_159044_20240131_20240131_02_RT` | Same release, `validated_images_plumes.csv` | Confirmed |
| Five positive rows share one research source and origin. Four match OMN_S_002 by product and date | Release joined to [today's portal export](https://methanedata.unep.org/download-dataset), by `id_source` and `tile` | Confirmed |
| The 31 January product is absent from the portal. No observation that day within 500 m | Portal export, `tile` and UTC date | Confirmed |
| Six portal records for OMN_S_002, the last on 8 January 2024 | Portal export; last plume `f70d5fd9-b1d7-48ab-a4a9-9a4a422f2ae6` | Confirmed |
| Image centre 379 m and plume origin within 1 m of the portal source | Recalculated (origin 0.6 m) | Confirmed |
| 66 clear dates with no positive after January; one among 72 from 17 January | [`reconcile.py`](reconcile.py) functions on today's export | Confirmed |
| 1,823 of 1,827 rows link; 121 of 122 unnotified Landsat 8 real-time rows | Same run | Confirmed |
| Case sheet: pilot gas adjustment, flare relighting on 16 January, no further detection | UNEP document site returned a bot check | Not checkable today |
| Publication FAQ includes unnotified observations; operational review page | UNEP sites refused automated access | Not checkable today |

**Revisions.** The portal export was reissued on 24 December. The results above did not change from the 21 December check. The research release is still at commit `c26b1d7`. Its dataset card does not explain differences from the portal. The [release paper](https://arxiv.org/html/2511.21777v3) says validated detections are published on the portal. It does not answer why this one is absent.

**Route.** A web search result from UNEP's MARS FAQ gives unep-mars@un.org for data questions. The portal contact page returned a bot check, so its fields and any human check were not inspected. Email has no public posting step that was found.

**Not checked.** The case sheet and FAQ text today. The image pixel table and the Sentinel-2 comparison. Whether the address delivers or the team replies.
