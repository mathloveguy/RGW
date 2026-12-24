# A coverage flag for eGRID plant rates

**Unsent technical note · [EPA feedback form](https://www.epa.gov/egrid/forms/contact-us-about-egrid) · [Methods and reproduction](PLANT_GAPS.md)**

The form requests an email address for a reply. Any submission and choice of contact address require separate authorization. No attachments or identifying details are needed in the technical text.

---

Could the eGRID team flag plant years where net generation and emissions cover different months, and advise users on how to compare rates in those cases? The eGRID2023 Technical Guide, p. 18, explains why state and fuel estimates are difficult to assign to individual generators.

Two examples from PLNT23, revision 2, may help. I reproduced both published CO₂ output rates from annual EPA mass and the reported net MWh.

* Martin Lake, TX (6146). EIA-923 Page 4 has blank January generation at units 1–3. February–December sum to 11,322,156 MWh, the published denominator. January CAMD records include 703,479 short tons of CO₂. EIA’s 2023 nonutility Schedules 6–7 show 13,061,939 gross MWh less 1,175,118 used at the plant, equal to the 11,886,821 MWh sold for resale. Using that net figure with the same annual mass would give 2,355 instead of 2,472 lb/MWh.
* Woodsdale, OH (7158). May generation is blank on EIA-923 Page 1, while EPA records include 27,226 short tons that month. Duke Energy Kentucky’s 2023 Form 1 schedule 402 lists 192,403 net MWh versus 166,823 in eGRID. At fixed mass the corresponding rates are 2,087 and 2,407 lb/MWh.

Could you confirm the reporting boundaries and whether these examples warrant a coverage indicator, a data note or a source reconciliation? Guidance on annual subregion aggregation would also help. Thank you.

## Independent check, 24 December 2026

This is an AI check, not expert review. Nothing was sent, filled in or submitted. All figures were checked against public sources opened today. No error was found, so no sentence above was changed. The alternate rates are arithmetic with other annual records. They are not verified site conditions.

| Claim | Where checked | Finding |
|---|---|---|
| Martin Lake is plant 6146 in TX. Net 11,322,156 MWh, 13,996,318.363 short tons CO₂, 2,472.377 lb/MWh | [eGRID2023 rev. 2](https://www.epa.gov/system/files/documents/2025-06/egrid2023_data_rev2.xlsx), PLNT23 row 11250 | Confirmed |
| Woodsdale is plant 7158 in OH. Net 166,823.004 MWh, 200,793.481 short tons, 2,407.264 lb/MWh | Same sheet, row 9706 | Confirmed |
| Martin Lake January is a dot at units 1–3. February–December sum to 11,322,156 MWh | [EIA-923 2023](https://www.eia.gov/electricity/data/eia923/archive/xls/f923_2023.zip), Page 4 rows 1071–1073; Page 1 rows 3178–3180 are also dots | Confirmed |
| Gross 13,061,939 less station use 1,175,118 is 11,886,821 MWh, all sold for resale | Same archive, Schedules 6–7, row 347 | Confirmed |
| Woodsdale May is a dot on all three Page 1 rows | Same archive, Page 1 rows 3580–3582 | Confirmed |
| January CO₂ 703,479 short tons at Martin Lake; May 27,226 at Woodsdale | [EPA CAMPD](https://campd.epa.gov/) daily unit records for 2023, summed by facility ID. Annual sums equal eGRID | Confirmed |
| Duke Energy Kentucky reports 192,403 net MWh for Woodsdale CT | [Kentucky PSC annual report](https://psc.ky.gov/UFR_PDF/%5CElectric%5C2023%5C1001200_Duke_Energy_Kentucky%20_Inc.pdf#page=112), schedule 402, PDF pp. 112–113, column d | Confirmed |
| Fixed-mass rates 2,355 and 2,087 lb/MWh | Recalculated: 2,354.930 and 2,087.218 | Confirmed |
| Guide p. 18 says missing generator values are aggregated by state and fuel and cannot be assigned back accurately | [Technical Guide](https://www.epa.gov/system/files/documents/2025-01/egrid2023_technical_guide.pdf#page=29) | Confirmed |

**Revisions.** None found. The eGRID workbook and EIA-923 archive are byte-identical to the versions this project pinned earlier. [EPA's notes page](https://www.epa.gov/egrid/known-issues-data-notes-and-revisions) lists revision 2 of 12 June 2025 as the latest for 2023, with no known issues. The guide explains the general limitation. The guide, notes page and FAQ pages read today showed no plant-month coverage flag and no answer for these two plants.

**Route.** The form has optional name and email fields, a required comment field with no length limit in the HTML, a required "Are you human?" question and a field to leave blank. A person must answer the human check. The page shows no public list of messages.

**Not checked.** Whether the annual records share meter boundaries. Monthly net output in the two gap months. EPA hourly files (daily records were used). Whether the form accepts a submission or EPA replies.
