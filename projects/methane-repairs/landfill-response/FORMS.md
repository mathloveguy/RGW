# Keep the first successful check and the later result

**A repair date can give the wrong reporting date.** On the first sheet of the [Plume Notification Response](https://ww2.arb.ca.gov/sites/default/files/2026-12/Draft_Plume_Notification_Response.xlsx), C14 ties the five-day report to re-monitoring. On `Controlled_landfill_response`, M11 ties it to the repair. The [final order, §95470(b)(7)(B), p. 55](https://ww2.arb.ca.gov/sites/default/files/barcu/regact/2025/LMR/final%20reg%20ord%20att_a-1.pdf#page=55) starts the five calendar days with **the first recheck showing correction of each finding**. A later recurrence needs its own record. Overwriting the first successful result would erase the basis for the earlier report.

[CARB requests field-specific feedback](https://ww2.arb.ca.gov/resources/documents/draft-templates-2027-lmr-reports) on the two notification templates by **29 December 2026**. The general [feedback page](https://ww2.arb.ca.gov/public-comments/public-feedback-solicitation-draft-2027-landfill-methane-regulation-report) remains listed through 31 December. The earlier annual and quarterly review dates have passed. This technical review of the 15 December drafts was prepared on 21 December 2026. No comment was filed. A [short comment ready to submit](COMMENT.md) was drafted on 23 December, after checking that the workbooks and the deadline had not changed. Consult the agency for compliance guidance. [Approval and effective date](https://ww2.arb.ca.gov/rulemaking/2025/landfill-methane-regulation-0) place the change on 1 January 2027. Section 95470(b)(9) calls for standardized forms when provided.

## A worked example for the form designer

All entries below are fictitious. Dates use 2027 and simple calendar-day arithmetic. A controlled facility receives notice on March 2 and inspects on March 8. The initial results and mitigation plan are due **March 17**, 15 days after receipt. The two findings follow different calendars.

| Local reference | Initial reading | Repair | First successful recheck | Five-day report date |
|---|---|---|---|---|
| A, instantaneous surface reading | March 8, 920 ppmv | March 10 | March 11, 210 ppmv | **March 16** |
| B, component leak | March 8, 1,150 ppmv | March 16 | March 17, 190 ppmv | **March 22** |

M11 would suggest March 15 for A. Waiting to submit everything on March 17 would pass A's March 16 date. Show how to include the first correction early and update B later. Keep A's initial result, repair and first successful recheck unchanged. The first tab already anticipates multiple submissions in C15–C16.

Now suppose the one-month surface recheck for A on **April 8** reads 880 ppmv. After further work, an April 14 reading of 750 ppmv is the third exceedance. The [instantaneous monitoring provisions, pp. 24–25](https://ww2.arb.ca.gov/sites/default/files/barcu/regact/2025/LMR/final%20reg%20ord%20att_a-1.pdf#page=25), reached through [§95469(b)(2)(B), p. 31](https://ww2.arb.ca.gov/sites/default/files/barcu/regact/2025/LMR/final%20reg%20ord%20att_a-1.pdf#page=31), distinguish the subsequent one-month check from the first passing result. This path assumes the intervening corrective steps. The [component provisions, p. 32](https://ww2.arb.ca.gov/sites/default/files/barcu/regact/2025/LMR/final%20reg%20ord%20att_a-1.pdf#page=32) are separate.

On the [Third SEM Exceedance Notification](https://ww2.arb.ca.gov/sites/default/files/2026-12/Draft_Third_SEM_Exceedance_Notification.xlsx), F, G and H would hold March 8, April 8 and April 14. The 30-day notice date is **May 14**. Column I correctly calculates the default deadline for confirmation as **July 6**, 120 days from March 8. The [alternative-plan procedure, §95469(a)(3), p. 28](https://ww2.arb.ca.gov/sites/default/files/barcu/regact/2025/LMR/final%20reg%20ord%20att_a-1.pdf#page=28) distinguishes a request from approval. The proposed timeline governs after approval. Retain the default date in the record.

## Minimal changes

1. On `Controlled_landfill_response`, replace M11 with **“For each finding, report within five calendar days after the first recheck showing correction.”** Treat M–O as the repair date, first successful recheck date and concentration. Keep earlier failed rechecks in P–W. At K–L, explain how to mark a repair awaiting verification. At B3 on both response tabs, distinguish receipt from notification date where they differ.
2. Give an example for two findings. State which of Event ID (D25) and Message ID (D29) is the CARB notification identifier. The examples are identical. Under that identifier, preserve a stable local reference and the initial measurement time per finding. Give an example using Y for later results or a link to the follow-up record, including the one-month surface check. A comment on operating conditions at each check would help separate changes in gas collection from a durable repair. A checker can record “unknown.”
3. On `Third SEM Exceedance`, display the notice deadline separately as H + 30, label I as the default confirmation deadline and extend B12 and J12 list validation through row 20. The saved XML assigns these lists to the first input row only. I12 through I20 already carry the 120-day calculation. Use K to reference the related finding where applicable.

The [required source records, pp. 42–43](https://ww2.arb.ca.gov/sites/default/files/barcu/regact/2025/LMR/final%20reg%20ord%20att_a-1.pdf#page=43) include measurement times, follow-up readings and CARB's ID where applicable. The [annual GCCS draft](https://ww2.arb.ca.gov/sites/default/files/2026-12/Draft_20YY_ANNUAL_GCCS.xlsx) already has the ID and time at B12/G12 in `SEM_instantaneous` and B8/E8 in `component_leaks`. V and K are available for comments. A shared reference can link existing records without requesting another report. The suggested local reference, cross-links and operating note are design options. No new legal obligation is inferred.

## Check the draft this applies to

Save the three linked workbooks as `Plume.xlsx`, `Third.xlsx` and `GCCS.xlsx`. Run `python3 forms.py Plume.xlsx Third.xlsx GCCS.xlsx` from this directory. [The reader](forms.py) checks the SHA-256 digests, strings, validation ranges and shared formulas without rewriting the files. It adds the days used above independently. No spreadsheet application or submission system was tested. A changed template requires a fresh comparison.

The [marked final order](https://ww2.arb.ca.gov/sites/default/files/barcu/regact/2025/LMR/final%20reg%20ord%20att_a-1.pdf) used here has SHA-256 `68afbab5f2d0f0ec81f3a3850ab124b505e1a4e4b1c646d8b08fe71eecce155d`. Pages 25 and 55 were also read visually, since plain-text extraction keeps deleted words. Compare the [agency reading copy, pp. 22–25, 27–28, 37–38 and 48–49](https://ww2.arb.ca.gov/sites/default/files/2026-08/Unofficial%20Clean%20LMR%20Effective%201-1-2027.pdf) with the marked order.

[Why a single facility flag loses information](README.md)
