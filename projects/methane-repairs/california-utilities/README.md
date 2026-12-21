# How often does a reported repair date change?

**SoCalGas · 21 December 2026 · [Reproduce](repair_dates.py)**

Keep both the first report and each correction. Six of 587 storage compressor or component records initially showing repair within seven days of discovery in 2024 were later revised to **73–343 days**. The same operator’s 2025 inventory agrees with all six revised dates. No follow-up test establishes durability in service.

## What changed in the public record

Match within a table by ID and discovery date. This uniquely identifies each filing row. All six retain the same location label and prior survey date, five the same device type. Elapsed days changed from 0 to 329, 3 to 302, 4 to 343, and 5 to 73, 131 and 181. A separate storage wellhead entry changed from 0 to 212 days with a change in type. A changed date alone cannot distinguish a correction from a failed repair.

* In the storage component table, 16 previously undated repairs gained dates and two older incidents were added.
* Transmission compressor rows grew from 464 to 564. The [revision list, pp. 13–15](https://docs.cpuc.ca.gov/PublishedDocs/SupDoc/R1501008/9606/610788714.pdf#page=13) accounts for 100 added IDs. In this pair alone ID suffices for matching. Among retained IDs, 29 blank repair fields gained dates, two discovery dates changed and 25 geographic labels changed.
* The revised 2024 records with later or missing repair dates match **all 62** carryovers in 2025, including 7 wellhead, 29 storage component and 26 transmission component entries. The reported dates, type and geographic labels agree. Count these episodes once.

## Delay to a recorded repair

Count elapsed days from discovery (day zero). Exclude carryovers. For each horizon require that much time before year-end. Undated repairs (in parentheses) remain in the denominator. Add them to the numerator to test the upper extreme where all unknowns were timely.

| Year and table | Discoveries | Within 7 days | Within 30 days |
|---|---:|---:|---:|
| 2024 revised, storage wellhead | 486 | 442/479 (0) | 465/468 (0) |
| 2025, storage wellhead | 416 | 410/416 (0) | 409/410 (0) |
| 2024 revised, storage components | 735 | 575/728 (0) | 615/690 (0) |
| 2025, storage components | 492 | 444/492 (11) | 446/478 (10) |
| 2024 revised, transmission components | 538 | 425/538 (0) | 429/518 (0) |
| 2025, transmission components | 579 | 489/579 (4) | 554/572 (4) |

The initial 587 include late December discoveries. Applying the seven-day cutoff gives 581/728. Use actual dates beyond year-end for elapsed time. A blank or dash leaves timing unresolved. Check whether December 31 reflects accounting practice for 32 new transmission entries in 2023 and five in 2025. Survey timing, coverage and reporting lag limit performance comparisons.

## Is the pre-discovery allowance counted twice?

[Storage guidance, p. 13](https://docs.cpuc.ca.gov/PublishedDocs/SupDoc/R1501008/9443/608969693.pdf#page=13) and [transmission guidance, p. 14](https://docs.cpuc.ca.gov/PublishedDocs/SupDoc/R1501008/9443/609053721.pdf#page=14) estimate a pre-discovery interval as half the time since a prior survey. That survey can cover the facility. Instructions say to account for days reported in previous years and start a carryover on January 1. The table headers explicitly allow more than 365 days.

For each of the 55 component carryovers, **both** years' reported leak-days match the following calculation within half a day.

    Inclusive days from discovery through repair clipped to that calendar year
    + (discovery date − prior survey date) / 2

Use December 31 for an undated repair in this inventory calculation only. One storage entry has 74 calendar days plus 100.5 estimated days in [2024, p. 12](https://docs.cpuc.ca.gov/PublishedDocs/SupDoc/R1501008/9606/611114754.pdf#page=12), then 365 plus the same 100.5 in [2025, p. 9](https://docs.cpuc.ca.gov/PublishedDocs/SupDoc/R1501008/9443/608969693.pdf#page=9). The two printed volumes match at 0.9518 Mscf/day.

Applying that allowance once per episode removes 1,927.5 estimated component-days from 2025. At printed factors this is a **443 Mscf sensitivity** (335.7 storage and 107.6 transmission), 3.7% of the corresponding [7,527 and 4,502 Mscf totals, Appendix 8 p. 1](https://docs.cpuc.ca.gov/PublishedDocs/SupDoc/R1501008/9443/608866982.pdf#page=1). For the 52 of 55 pairs whose volumes reproduce to 0.005 Mscf in both years, the sensitivity is 428 Mscf. Three storage pairs need reconciliation. Mscf denotes thousand standard cubic feet of natural gas. Ask how prior survey days enter successive annual formulas. This accounting sensitivity carries no claim of an official correction or physical savings.

## Sources and reproduction

[CPUC proceeding R.15-01-008](https://docs.cpuc.ca.gov/SearchRes.aspx?ProcNum=R1501008) publishes text-based operator PDFs. Read the year inside the table. The July 2026 revisions concern 2024. The June 2026 annual filings concern 2025.

| Emission year and filing date | Appendix 7, wellhead and storage component pages | Appendix 3, transmission component pages |
|---|---|---|
| 2023 revised, June 25 2025 | [1–6, 10–17](https://docs.cpuc.ca.gov/PublishedDocs/SupDoc/R1501008/8258/570436445.pdf) | [5–10](https://docs.cpuc.ca.gov/PublishedDocs/SupDoc/R1501008/8258/571129153.pdf#page=5) |
| 2024 initial, June 18 2025 | [1–4, 8–12](https://docs.cpuc.ca.gov/PublishedDocs/SupDoc/R1501008/8235/570267769.pdf) | [6–10](https://docs.cpuc.ca.gov/PublishedDocs/SupDoc/R1501008/8235/570195867.pdf#page=6) |
| 2024 revised, July 15 2026 | [1–4, 8–12](https://docs.cpuc.ca.gov/PublishedDocs/SupDoc/R1501008/9606/611114754.pdf) | [6–11](https://docs.cpuc.ca.gov/PublishedDocs/SupDoc/R1501008/9606/610788714.pdf#page=6) |
| 2025 initial, June 17 2026 | [1–3, 7–9](https://docs.cpuc.ca.gov/PublishedDocs/SupDoc/R1501008/9443/608969693.pdf) | [5–10](https://docs.cpuc.ca.gov/PublishedDocs/SupDoc/R1501008/9443/609053721.pdf#page=5) |

Run `python3 -B repair_dates.py /tmp/rgw-cpuc --fetch` from this directory with Python 3, curl and Poppler's `pdftotext` (26.07.0 here). Omit `--fetch` for cached PDFs. SHA-256 checks cover all nine files. The script checks table counts and subtotals against Appendix 8 and prints aggregates only. [CPUC conditions of use](https://www.cpuc.ca.gov/about-cpuc/conditions-of-use) flag exceptions for third-party materials.

Storage site names and transmission area labels do not identify a [satellite event](../REFLIGHT.md). A durable repair estimate needs stable component IDs, retests under comparable operation and subsequent recurrence checks.
