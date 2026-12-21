# A 365-day observation window can be checked too early

**Retain the original observation window and refresh its contents.** Seven of the [34 cases](README.md) have another plume under the same MARS source ID in the 365 days after a reported action. Only **four** have a qualifying row whose database timestamp also falls by day 365. A later export can change the conclusion even if the observation dates being reviewed stay fixed.

This is a retrospective check of one 21 December 2026 archive. It cannot reconstruct what was published, what an operator knew or what a review actually found at an earlier time.

## Which cases change?

| Source | Action used | First observation in window | Days later | First database entry for any such observation | Days later |
|---|---|---|---:|---|---:|
| [LBY_S_101](https://wedocs.unep.org/bitstreams/8eebaf99-20fe-4f47-9b3b-66034408c1b9/download) | 6 Jun 2025 | 18 Jul 2025 | 42 | 13 May 2026 | 341 |
| [NGA_S_006](https://wedocs.unep.org/handle/20.500.11822/46568) | Jul 2024 | 20 Feb 2025 | 204–234 | 25 Mar 2025 | 237–267 |
| [USA_S_202](https://wedocs.unep.org/bitstreams/81eeb885-e721-4c6d-a862-5386033bcb1f/download) | 16 Jul 2024 | 23 Mar 2025 | 250 | 12 May 2025 | 300 |
| [TKM_S_053](https://wedocs.unep.org/bitstreams/748a9bcc-ec49-4323-9cc6-1fc9c120a5b2/download) | 14 Jul 2025 | 11 Apr 2026 | 271 | 13 May 2026 | 303 |
| [ARG_S_014](https://wedocs.unep.org/server/api/core/bitstreams/34a14570-331c-41cb-b481-df8ca44db472/content) | 16 Apr 2025 | 13 Mar 2026 | 331 | 5 Jun 2026 | **415** |
| [KAZ_S_127](https://wedocs.unep.org/bitstreams/b8cdd0ee-4994-48cf-b68a-3ab86eb75c96/download) | 1 Sep 2025 | 5 Aug 2026 | 338 | 5 Sep 2026 | **369** |
| [YEM_S_003](https://wedocs.unep.org/bitstreams/122cac7b-4892-48b2-ad10-2ea43a926301/download) | 8 May 2025 | 20 Apr 2026 | 347 | 2 Jun 2026 | **390** |

The two minima can come from different rows. For Yemen, a 2 May observation entered on 2 June, before the 20 April observation entered on 16 June. For Libya, the first later observation and its entry differ by 299 days. The case sheet footnotes for Libya, Turkmenistan and Yemen explicitly describe later observations. A location can contain several pieces of equipment.

The US sheet reports three plumes and contains a footnote about subsequent emissions as of 3 October 2025. The archive contains two under this ID, dated 27 June 2024 and 23 March 2025. The date in the footnote need not be an observation date. No additional row was imputed. [EMIT origins](ORIGINS.md) support the March association and leave June unresolved. The [Nigerian image history](overlap/) illustrates uncertain component linkage.

## What is robust to dates?

1. Fix the same 34 IDs with 12 completed months by 31 October 2026. For each possible action date in its listed month, count any plume with a UTC observation date strictly later and at most 183 or 365 days after that day. Calculate the minimum and maximum indicator for each case separately and sum across IDs. Calendar dates cannot resolve intraday ordering. There is no adjustment for local midnight.
2. With only months, the day-based counts could range from **1 to 16** and **7 to 20**, respectively. A plume used to identify the original leak might fall after a guessed first-of-month date.
3. [Twenty source records](actions.csv) constrain the action days that matter for this test. Use the reported mitigation field on the case sheets. Allow 11–13 April for [Yemen's conflicting dates](../README.md). For the other 14 IDs retain all days in the index month. Both extrema now give **1 by 183 days and 7 by 365**. This agrees with the original calendar-month result. The same-day rule matters for records including TKM_S_071, OMN_S_006 and YEM_S_004.

The bounds concern the specified archive, action intervals and endpoint. They say nothing about unobserved days or the number of successful interventions.

## Which clock is being tested?

| Fixed observation window | No database cutoff | Entry by end | Entry by end + 60 days |
|---|---:|---:|---:|
| Days 1–183 | 1 | 0 | 0 |
| Days 1–365 | 7 | 4 | 7 |

For the original **calendar months 1–12**, the corresponding counts by the end of month 12, 13 and 14 are **5, 6 and 7**. The cutoff for KAZ_S_127 moves from 1 September to 30 September. Its first later row has a 5 September stamp. This accounts for the difference between four and five. The 60-day comparison was chosen after inspecting the lag. It recovers the observed cases in the annual check but misses the sole shorter-window case. It provides no general completion guarantee.

The [web dictionary](https://methanedata.unep.org/dict-mars-plumes) describes `insert_date` as entry in the database. The bundled dictionary p. 5 repeats the modification description. Use the field as a timestamp sensitivity check. [Publication can follow notification](https://methanedata.unep.org/dict-mars-response-rates). None of these dates identifies a verified public release time.

## Check against a separate group of 1,036 locations

How far does the annual result carry? Exclude **all 45** published case IDs. Select oil and gas IDs with at least one plume both dated and entered by 31 December 2024. Hold the observation window fixed at calendar 2025. Recount the same rows with different `insert_date` cutoffs. This is a hypothetical list of previously observed locations. No notification, intervention or repair is assumed.

| Recording cutoff | IDs with a 2025 observation | Distinct source-days | Rows | IDs with a row currently marked notified |
|---|---:|---:|---:|---:|
| 31 Dec 2025 | 265 | 1,712 | 1,877 | 246 |
| +30 days | 270 | 1,881 | 2,067 | 250 |
| +60 days | 274 | 1,908 | 2,096 | 251 |
| +90 days | 274 | 1,914 | 2,103 | 251 |
| +180 days | 276 | 1,931 | 2,121 | 251 |
| December 2026 snapshot | 279 | 1,958 | 2,148 | 251 |

At +60 days **five IDs and 52 records** are missing relative to the snapshot. Each of those five locations already has an observation dated between February and June 2025. Three have their first associated entry stamped in October 2026. A separate SQL grouping reproduced the totals, missing IDs and the absence of any currently notified flag among the 52 later records.

By contrast all 1,747 records currently flagged notified in this comparison carry stamps by +60 days. Keep the two reporting purposes separate. The current flag and source assignment can change. The difference cannot establish the timeliness of notification, the cause of an insertion lag or the completeness of the December export. A fixed grace period would have worked for the seven annual case IDs here but still missed records elsewhere.

## A practical review procedure

* At each review, retain the action evidence, observation cutoff, export date, matching criteria and plume IDs. Act on credible new observations as they arrive.
* At later reviews, rerun the earlier window and list additions or revisions by plume ID. Keep previously published counts with their dates. Track insertion, first local sighting of the row, notification and response separately.
* Prioritise follow-up at the source when independent evidence can identify the component, its operating state and observation quality. Reconcile conflicting case sheets before changing a repair status.

## At the next export

Keep a private copy of both ZIPs. Run `python3 revisions.py /path/to/21-dec.zip /path/to/later.zip > changes.jsonl` outside any public output folder using the [comparison script](revisions.py). The first pass joins plume IDs across the entire archive, including moves into and out of the 45 cases, and reports changed field names and selected timestamps. The second validates the later source counts and compares the original 34 date windows against [the frozen results](timing.csv). If source validation fails, inspect any changes already printed before interpreting timing. A missing row can reflect a new ID, withdrawal or processing changes. Full text fields can change formatting.

Two copies of the same 21 December export produced zero differences. A four-row synthetic check exercised addition, disappearance, reassignment and flag revision. No distinct later release was available.

## Reproduce

With the [same archive](README.md#reproduce) run from this directory

```sh
out=$(mktemp -d)
python3 timing.py /path/to/mars.zip > "$out/timing.csv"
diff -u timing.csv "$out/timing.csv"
python3 refresh.py /path/to/mars.zip > "$out/refresh.csv"
diff -u refresh.csv "$out/refresh.csv"
```

[The annual comparison](refresh.py) writes the [full cutoff table](refresh.csv). [The panel script](timing.py) verifies the digest, reuses the ID checks and prints both conventions. In [the results](timing.csv) the columns with `d183` and `d365` are day-based, including a 60-day recording sensitivity. The last four columns describe the original full calendar months 1–12. Results adapt UNEP International Methane Emissions Observatory MARS records and case sheets by selecting, comparing and aggregating dates, under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). This is an AI-assisted check.
