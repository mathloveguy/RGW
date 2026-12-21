# Methane after a reported intervention

**Recheck at a year, even after a six-month review.** Among 34 published MARS cases with a year of elapsed calendar time, six first showed another plume in months 7–11. Keep dated actions and later detections separate. These selected cases cannot establish repair failure, alert effectiveness or avoided emissions.

## What was counted

On 21 December 2026 we matched all 45 oil and gas IDs in [UNEP's mitigation index](https://www.unep.org/en/what-we-do/energy/methane/mars-case-studies) to the [MARS archive](https://methanedata.unep.org/download-dataset) by exact `source_id`. We checked the [frozen IDs and months](cases.csv) against all 45 links in order. We exclude the listed month and count later UTC observation dates, including retrospective additions. Publication, notification, response and repair dates can differ from the index month.

| Scope | IDs with later plumes | Plume rows | Distinct source-days |
| --- | ---: | ---: | ---: |
| Same 34 cases, months 1–6 | 1 | 2 | 2 |
| Same 34 cases, months 1–12 | 7 | 20 | 19 |
| All 45, full archive | 8 | 33 | 32 |

The ZIP contains 32,685 plumes across 4,445 sources, including 843 plumes for these IDs. Its latest observation was 20 November 2026. Both fixed windows include cases through October 2025 to allow 12 months by 31 October 2026. The other eleven have blank window fields in [the table](followup.csv). Full-archive follow-up varies.

Of the seven one-year positives, **five** had a later plume flagged notified, **six** matched a satellite label used in or before the listed month, and **five** had a later plume with `insert_date` by month 12. These separate checks cannot establish comparable observing conditions.

## What the eight later detections mean

Multiple satellites can observe one event. We count distinct UTC days at each ground location. No join identifies which component emitted again.

| Source | Listed month | First later / days | What the records support |
| --- | --- | --- | --- |
| KAZ_S_136 | 2025-11 | 2026-05-21 / 1 | [UNEP's sheet](https://wedocs.unep.org/server/api/core/bitstreams/54598be9-f057-4efc-ba66-79e5b9b4f112/content#page=1) reports rerouting gas on 26 November. Its footnote explicitly records renewed emissions on 21 May, matching EnMAP in the ZIP. The header still says 15 April 2026 and the caption describes earlier cessation. |
| USA_S_202 | 2024-07 | 2025-03-23 / 1 | [IMEO 2024, Fig. 10](https://www.ogmpartnership.org/sites/default/files/resources/2025-04/eye_on_methane_2024_invisible_but_not_unseen.pdf#page=31) describes a unit shutdown and safety valve repair following the 27 June EMIT detection. The 1 August image showed no plume. The March observation came from EMIT. |
| NGA_S_006 | 2024-07 | 2025-02-20 / 2 | [UNEP, pp. 1–2](https://wedocs.unep.org/bitstreams/4a721488-ccfd-4578-a0a2-65aee46d5f61/download) gives 26–27 June alerts, acknowledgement within 12 days, a compressor shutdown, ring joint replacement and a quiet 22 August image. The ZIP lacks the 22 June trigger under this ID and labels it a flare. Treat the linkage cautiously. |
| LBY_S_101 | 2025-06 | 2025-07-18 / 13 | [IMEO 2025, p. 22](https://www.uniper.energy/sites/default/files/2025-12/an-eye-on-methane-2025_1.pdf#page=33) describes relighting a wind-extinguished flare after a roughly four-hour episode on 6 June. The later observations extend to 14 September 2026. |
| ARG_S_014 | 2025-04 | 2026-03-13 / 2 | [IMEO 2025, p. 22](https://wedocs.unep.org/handle/20.500.11822/48664) describes burner changes in April. The 21 March detection fits this ID, but multiple cases share the area and month. The report's June separator repair is a separate case. |
| YEM_S_003 | 2025-05 | 2026-04-20 / 2 | [IEA, p. 26](https://www.iea.org/files/d65617f6-0c50-4fab-b255-afd86e3fea5a/AdvancingMethaneEmissionsReductionsbyNationalOilCompanies.pdf#page=26) reports pilot gas adjustments and a quiet May check. A line extension was planned. |
| TKM_S_053 | 2025-07 | 2026-04-11 / 8 | [UNEP](https://wedocs.unep.org/handle/20.500.11822/49462) confirms the month. Nine later rows include two satellites on 12 May 2026. The exact work and day remain unverified here. |
| KAZ_S_127 | 2025-09 | 2026-08-05 / 3 | [UNEP](https://wedocs.unep.org/handle/20.500.11822/49445) confirms the month. The action and day remain unverified here. |

Seven carry the six-month status `Potentially ceased`, including LBY_S_101 despite September detections. Five have `feedback_operator=No`. For comparison, [TKM_S_406](https://wedocs.unep.org/server/api/core/bitstreams/c844f45e-7bcb-4efc-a636-800724751ba5/content) reports a 7 March 2026 flowline repair and [YEM_S_004](../README.md) an indefinite shutdown. Neither has a later-month row. Silence cannot prove sustained performance.

## Coverage beyond the case label

[Catalogue polygon checks](overlap/) find another plume in an overlapping image at least once in 33 of the 34 cases on days with no reported case plume. Only 25 have such images in both half-years. Counting different IDs within 150 m changes the one-year total from seven to nine, including another published case. The MARS coordinates repeat assigned source points, so label changes and separate equipment cannot be distinguished by distance alone.

## Limits and next check

Check dated component work and restart records against repeat surveys and later archive revisions. The export lacks a complete record of clear passes, detection limits for quiet observations, operating state and dated notices. [Publication lags notification by at least 30 days](https://methanedata.unep.org/dict-mars-response-rates). The [online dictionary](https://methanedata.unep.org/dict-mars-plumes) defines `insert_date` as database entry, while the bundled dictionary p. 5 repeats the modification definition. Neither dates a notice. See pp. 10–11 for status definitions.

## Reproduce

Download the [rolling ZIP](https://unepazeconomyadlsstorage.blob.core.windows.net/public/unep_methanedata_detected_plumes_csv.zip). In this folder run `python3 followup.py PATH_TO_ZIP > new.csv` and `diff -u followup.csv new.csv`. The [standard-library reader](followup.py) validates case months, unique IDs, observation timestamps and matched counts, latest timestamps and plume IDs. Missing or invalid dates stop the run. The three final columns are binary checks for at least one qualifying observation. Snapshot flags and observations can change.

| Input or result | SHA-256 |
| --- | --- |
| 21 December ZIP | `79df38b1481c02ba03f438fd6974ce09a3df4a3b2598747a2f49a29f76b9883a` |
| cases.csv | `f2054af2e9ce4b92dab9144527c94c5cece50ddb47ec192fe4e2e5b1dbe513b2` |
| followup.csv | `8ad676f2dc80b8e7f4d00f82ac283e415379c54a21f550bf83bcb8ea748febc4` |

The tables adapt UNEP International Methane Emissions Observatory MARS data by selecting IDs and months, joining, filtering and aggregating observations. The data and derived tables are [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). No raw archive or case sheets are redistributed. This is an AI-assisted check using shared source material. There has been no independent field verification.
