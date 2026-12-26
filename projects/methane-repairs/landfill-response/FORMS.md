# One cell in California's draft plume form counts the five-day report from the repair; the rule counts from the first passing recheck

**A repair date can give the wrong reporting date.** On the first sheet of the [Plume Notification Response](https://ww2.arb.ca.gov/sites/default/files/2026-12/Draft_Plume_Notification_Response.xlsx), C14 ties the five-day report to re-monitoring. On `Controlled_landfill_response`, M11 ties it to the repair. The [final order, §95470(b)(7)(B), p. 55](https://ww2.arb.ca.gov/sites/default/files/barcu/regact/2025/LMR/final%20reg%20ord%20att_a-1.pdf#page=55) starts the five calendar days with **the first recheck showing correction of each finding**. M11's date is never later than the rule's for the repair that passes, so the label does not itself set a late date. But it can fall due before the passing result exists, and a report sent then would lack that result. The draft does not say how to report a later recurrence; we suggest a separate record. C16 already tells operators not to alter earlier entries.

[CARB requests field-specific feedback](https://ww2.arb.ca.gov/resources/documents/draft-templates-2027-lmr-reports) on the two notification templates by **29 December 2026**. The general [feedback page](https://ww2.arb.ca.gov/public-comments/public-feedback-solicitation-draft-2027-landfill-methane-regulation-report) remains listed through 31 December. The earlier annual and quarterly review dates have passed. This technical review of the 15 December drafts was prepared on 21 December 2026. No comment was filed. A [short comment ready to submit](COMMENT.md) was drafted on 23 December, after checking that the workbooks and the deadline had not changed. Consult the agency for compliance guidance. [Approval and effective date](https://ww2.arb.ca.gov/rulemaking/2025/landfill-methane-regulation-0) place the change on 1 January 2027. Section 95470(b)(9) calls for standardized forms when provided.

## A worked example for the form designer

All entries below are fictitious. Dates use 2027 and simple calendar-day arithmetic. A controlled facility receives notice on March 2 and inspects on March 8. The initial results and mitigation plan are due **March 17**, 15 days after receipt. The two findings follow different calendars.

| Local reference | Initial reading | Repair | First successful recheck | Five-day report date |
|---|---|---|---|---|
| A, instantaneous surface reading | March 8, 920 ppmv | March 10 | March 11, 210 ppmv | **March 16** |
| B, component leak | March 8, 1,150 ppmv | March 16 | March 17, 190 ppmv | **March 22** |

M11 would suggest March 15 for A. That one-day difference is harmless, because M11's date is the earlier one. Waiting to submit everything on March 17 would pass A's March 16 date. (This applies the two deadlines separately; the draft does not say whether the initial report can be the first place a correction is reported, so that should be confirmed with the board.) Show how to include the first correction early and update B later. Keep A's initial result, repair and first successful recheck unchanged. The first tab already anticipates multiple submissions in C15–C16.

**Added 26 December after a specialist-style AI read.** The larger defect shows when the recheck comes more than five days after the repair. A leak found on March 8, repaired on March 9 and first passing on March 18 has a regulatory date of March 23, while M11 gives March 14, before the result exists. The comment now uses this example. A second AI check found it within the ten-day re-monitoring limit, on a third party's transcription of the regulation and not the original.

Now suppose the one-month surface recheck for A on **April 8** reads 880 ppmv. After further work, an April 14 reading of 750 ppmv is the third exceedance. The [instantaneous monitoring provisions, pp. 24–25](https://ww2.arb.ca.gov/sites/default/files/barcu/regact/2025/LMR/final%20reg%20ord%20att_a-1.pdf#page=25), reached through [§95469(b)(2)(B), p. 31](https://ww2.arb.ca.gov/sites/default/files/barcu/regact/2025/LMR/final%20reg%20ord%20att_a-1.pdf#page=31), distinguish the subsequent one-month check from the first passing result. This path assumes the intervening corrective steps. The [component provisions, p. 32](https://ww2.arb.ca.gov/sites/default/files/barcu/regact/2025/LMR/final%20reg%20ord%20att_a-1.pdf#page=32) are separate.

On the [Third SEM Exceedance Notification](https://ww2.arb.ca.gov/sites/default/files/2026-12/Draft_Third_SEM_Exceedance_Notification.xlsx), F, G and H would hold March 8, April 8 and April 14. The 30-day notice date is **May 14**. Column I calculates **July 6** as the default deadline for confirmation, 120 days after the initial exceedance on March 8. We checked the formula, not the rule's starting event: before relying on the date, look for the starting event in §95469(a)(1)(B)3 and (a)(2)(B)3. (An AI reader on 26 December recalled, without a source, that an earlier version of the rule counted from the third exceedance; we could not reopen the order to check.) The [alternative-plan procedure, §95469(a)(3), p. 28](https://ww2.arb.ca.gov/sites/default/files/barcu/regact/2025/LMR/final%20reg%20ord%20att_a-1.pdf#page=28) distinguishes a request from approval. The proposed timeline governs after approval. Once the starting event is confirmed, retain the default date in the record.

## Minimal changes

1. On `Controlled_landfill_response`, replace M11 with **“Due within 5 calendar days after the re-monitoring that first shows each exceedance or component leak to be corrected (section 95470(b)(7)(B)).”** Treat M–O as the repair date, first successful recheck date and concentration. Keep earlier failed rechecks in P–W. At K–L, explain how to mark a repair awaiting verification. At B3 on both response tabs, distinguish receipt from notification date where they differ.
2. Give an example for two findings. State which of Event ID (D25) and Message ID (D29) is the CARB notification identifier. The examples are identical. Under that identifier, preserve a stable local reference and the initial measurement time per finding. Give an example using Y for later results or a link to the follow-up record, including the one-month surface check. A comment on operating conditions at each check would help separate changes in gas collection from a durable repair. A checker can record “unknown.”
3. On `Third SEM Exceedance`, display the notice deadline separately as H + 30, label I as the default confirmation deadline once its starting event is confirmed against the rule and extend B12 and J12 list validation through row 20. The saved XML assigns these lists to the first input row only. I12 through I20 already carry the 120-day calculation. Use K to reference the related finding where applicable.

The [required source records, pp. 42–43](https://ww2.arb.ca.gov/sites/default/files/barcu/regact/2025/LMR/final%20reg%20ord%20att_a-1.pdf#page=43) include measurement times, follow-up readings and CARB's ID where applicable. The [annual GCCS draft](https://ww2.arb.ca.gov/sites/default/files/2026-12/Draft_20YY_ANNUAL_GCCS.xlsx) already has the ID and time at B12/G12 in `SEM_instantaneous` and B8/E8 in `component_leaks`. V and K are available for comments. A shared reference can link existing records without requesting another report. The suggested local reference, cross-links and operating note are design options. No new legal obligation is inferred.

## Check the draft this applies to

Save the three linked workbooks as `Plume.xlsx`, `Third.xlsx` and `GCCS.xlsx`. Run `python3 forms.py Plume.xlsx Third.xlsx GCCS.xlsx` from this directory. [The reader](forms.py) checks the SHA-256 digests, strings, validation ranges and shared formulas without rewriting the files. It adds the days used above independently. No spreadsheet application or submission system was tested. A changed template requires a fresh comparison.

The [marked final order](https://ww2.arb.ca.gov/sites/default/files/barcu/regact/2025/LMR/final%20reg%20ord%20att_a-1.pdf) used here has SHA-256 `68afbab5f2d0f0ec81f3a3850ab124b505e1a4e4b1c646d8b08fe71eecce155d`. Pages 25 and 55 were also read visually, since plain-text extraction keeps deleted words. Compare the [agency reading copy, pp. 22–25, 27–28, 37–38 and 48–49](https://ww2.arb.ca.gov/sites/default/files/2026-08/Unofficial%20Clean%20LMR%20Effective%201-1-2027.pdf) with the marked order.

[Why a single facility flag loses information](README.md)

## Independent check, 24 December 2026

A second AI reviewer downloaded the pages, both workbooks and the regulation again and checked every statement in the version of [the comment](COMMENT.md) then current. The 26 December revision changed the example and the second request; the table below refers to the earlier text. The workbooks were read with openpyxl and directly from their XML. They were not opened in a spreadsheet program. Nothing was submitted. A cold read on 26 December, by an AI in the role of a landfill compliance manager, found the clock point right on this page's evidence (a wording conflict; M11's date is never the later one) and no sentence of the comment to strike. It changed this page's title, two statements that gave our reading as the rule, the claim that column I is correct (only its formula was checked), and two phrases of the comment. No workbook or order was reopened for it; a further AI check on 26 December compared these corrections with our notes only.

**Deadline shown today.** The [templates page](https://ww2.arb.ca.gov/resources/documents/draft-templates-2027-lmr-reports) and the [feedback page](https://ww2.arb.ca.gov/public-comments/public-feedback-solicitation-draft-2027-landfill-methane-regulation-reports) both request feedback on the notification templates by **29 December 2026**. The form itself is listed as open from 9 November to 31 December. The requested dates for the quarterly templates (7 December) and annual templates (18 December) have passed. The page address ending in "reports" redirects to the one ending in "report".

| Claim in the comment | Source read | Result |
|---|---|---|
| Form fields | Feedback page. Required: first name, last name, email, confirmation of email, subject, message. Optional: phone, affiliation, files | CONFIRMED, list made complete |
| Workbooks and final order unchanged | Digests below | CONFIRMED |
| M11 wording | `Controlled_landfill_response` M11: "Due within 5 calendar days after each repair" | CONFIRMED (the cell has no full stop) |
| C14 counts from re-monitoring | `CARB notification` C14: "due within 5 calendar days after re-monitoring that shows the leak is repaired" | CONFIRMED |
| Quoted five-day rule | Final order, §95470(b)(7)(B), p. 55, read as text and as an image. The phrase is exact and is underlined as adopted text | CONFIRMED |
| March 10 and 11 example | Same paragraph. March 11 + 5 = March 16. March 10 + 5 = March 15. §95475 defines neither "calendar day" nor "repair" | CONFIRMED |
| C16 asks for earlier entries to stay unaltered | C16: "do not delete or alter the previously-submitted information" | CONFIRMED |
| "Final" and "Intermediate" headings, M to W | M14: "Final Repair and Re-monitoring (at or below 500 ppmv)" over M to O. P14: "Intermediate Re-monitorings" over P to W | CONFIRMED |
| No stated place for a later exceedance | All visible cells and text boxes. C20 lets users insert rows and Y15 is a general "Comments" column. Neither mentions a later exceedance | CONFIRMED, but the request was weak. On one reading, (b)(7)(B) asks only for results up to the first passing one. The 24 December text asked whether the form should hold later readings; the current text asks whether a second exceedance needs its own five-day report |
| One-month check | §95469(a)(1)(B)2, applied to plume responses by §95469(b)(2)(B). Component leaks follow §95469(c) and have no such check | CONFIRMED for surface exceedances. The comment now says so |
| D25 and D29 identical | B25 "Event ID*", B29 "Message ID". D25 and D29 both "Example_123" | CONFIRMED. Only Event ID has the asterisk for a required field. The comment now says so |
| Identification number | §95470(b)(7)(A), p. 55: "identification number provided by CARB in the notification" | CONFIRMED |
| Lists in B and J cover row 12 only | `Third SEM Exceedance` list ranges: B12, J12. The remaining list is D6:E6, for the facility name | CONFIRMED |
| Due-date formula through row 20 | I12 to I20: date in F + 120 days | CONFIRMED |
| Column H and the 30-day notice | H10: "Third Exceedance Date *". §95469(a)(1)(B)3 and (2)(B)3: "within 30 calendar days after detecting the third exceedance" | CONFIRMED. B4 already states this rule in words but no cell calculates the date. The comment now says so |
| Final text and effective date | [Rulemaking page](https://ww2.arb.ca.gov/rulemaking/2025/landfill-methane-regulation-0): approved and filed 13 August 2026, effective 1 January 2027. The order is posted there as the Final Regulation Order | CONFIRMED |
| Within the scope of the request | The templates page invites comments on labels, missing information, terminology, instructions and data organization, by template and field | CONFIRMED |

**Limits.** March 16 uses ordinary counting, where the day of the re-monitoring is day zero. The regulation states no counting rule. In 2027 the two dates fall on a Monday and a Tuesday, so moving weekend deadlines would not merge them. The dates coincide when repair and first passing re-monitoring happen on the same day. How the lists behave after a user inserts a row was NOT CHECKABLE without a spreadsheet program. Which identifier CARB intends is also NOT CHECKABLE from the files.

| File fetched on 24 December 2026 | SHA-256 | Compared with the earlier record |
|---|---|---|
| Plume Notification Response | `558388eb2c870ac2b59086ed712dddf09c44932dd56d339a3a77b77af2af5854` | Same |
| Third SEM Exceedance Notification | `e23b0661124703d99a418c25f4940d1874dd481366f30b0153b0d47ec8573979` | Same |
| Annual GCCS draft | `d7277820ef4b08a5061518a0990d337adff34902f3ad2a679f0fb1d56d8bffaa` | Same |
| Final Regulation Order | `68afbab5f2d0f0ec81f3a3850ab124b505e1a4e4b1c646d8b08fe71eecce155d` | Same |
| Agency reading copy | `83f1ee67124a3f8a07462994761e2a33b529eb7287577ac87b338c0228c04e86` | No earlier digest |
