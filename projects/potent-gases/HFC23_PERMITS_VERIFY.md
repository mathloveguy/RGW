# Second check of HFC23_PERMITS.md

25 December 2026. AI check of the first AI's work; not independent expert review.

| Item | Verdict | Finding |
|---|---|---|
| Lanxi DA003 rows and remarks | CONFIRMED | Three reports reopened; text matches. 停产 refers to the incinerator. Non-zero in March and July–September |
| "Five idle months of nine" | OVERSTATED | Five is exact for the burner; "idle" could read as the plant. HCFC-22 operation is not shown either way |
| DA003 the only disposal outlet | CONFIRMED on the public air pages | Permit copy read only in part; storage or sale not ruled out |
| HFC-23 and HCFC-22 quotas; June change | CONFIRMED | 261, 338, 464, total 2,952 t; 146,063 t; Lanxi 6,708 to 13,118 t, with 6,410 t taken from Quhua. Adjustment date inferred from its web address |
| Sanmei, Chenguang, Dongyue, Arkema rows | CONFIRMED | Spot reports match |
| 70–210 t; coverage shares | CONFIRMED as arithmetic | Rests on 2.4% and assumed output |
| Nine provinces; 4,700 t | CONFIRMED | Matches Adam et al. 2024 (PubMed, [DOI](https://doi.org/10.1038/s43247-024-01946-y)); gap is for 2023 |
| 2021 notice | OVERSTATED (omission) | It also says production should stop if recovery, storage and destruction equipment cannot run |
| Tone | OVERSTATED in places | "Idle", "lead", and a question assuming gas was made |

## Changed

- Title, summary and Lanxi question: burner not plant; storage, sale or low output stated up front.
- Added the Quhua quota transfer, the full notice duty and the 2023 date of the gap.
- Cited Adam et al. for the provinces; noted unread monthly reports and permit pages.
- CSV: quota column renamed to `hcfc22_quota_2026_initial_t`. No values changed; `hfc23_quarterly.csv` untouched.

## Strongest objection

A marked burner stop is not a finding. HFC-23 may have been stored, sold or transferred, or the HCFC-22 line may have been off. Wastewater cannot separate these, and the pooled HCFC-22 outlets read zero even when the burner ran. Naming Lanxi is fair only with that stated beside it.

## How it was checked

Reopened eight quarterly reports (Lanxi three, Sanmei two, Chenguang, Dongyue, Arkema one each) with Playwright; all matched the saved text. Opened the three ministry quota PDFs and the 2021 notice, reread Lanxi's saved permit pages, and recomputed totals and monthly gaps from the CSV. Capacity figures remain search-result only.
