# Porbandar: how much acid?

AI model results from desk work; nothing measured by us; nobody was contacted; no expert review. [Checked](#independent-check-1-jan-2027-second-ai-session) by a second AI session.

1 January 2027. **[S]** read in an opened document, **[D]** derived, **[A]** assumed, **[U]** search summary. Rows: [`acid.csv`](acid.csv); sources: [`sources.csv`](sources.csv).

## Findings

1. **No acid tonnage was found** for Porbandar, in t a year or in any form from which it can be computed. The alkali destroyed by acid is therefore unknown, and **no expected cost can be given for a measured or reported load.**
2. The dosing itself is confirmed by a second document: the company's pre-feasibility report says pH is controlled by passing 40 % CO2 gas and HCl solution into the effluent channel [S, [report](https://environmentclearance.nic.in/writereaddata/Online/TOR/15_Apr_2019_151023353PL3SC84MPFR.pdf)].
3. The company's compliance statement in the committee file says ammonia is the only hazardous chemical used in the plant, which sits oddly with HCl dosing [S, [file](https://www.greentribunal.gov.in/sites/default/files/news_updates/Oversight%20Committee%20Report%20in%20Appeal%20No.%2045-2020%20(page%20nos.%20324-419).pdf)]. It may refer only to stored chemicals that need a licence, and says nothing about quantity.
4. **The lead is not closed.** It stays a question of fact that published pages did not answer. The [checked note's](../README.md) bounds stand: $2,480 per net tonne for the typical case at current output (5,120 t CO2-eq a year) and $319 at the dissolved-only ceiling (41,900 t). Both are paper cases, far above $20: they assume HCl destroys all of it, though the CO2 gas does part of the work and that part earns nothing [D on S, A].

## The other works

| Works | What was found | Reading |
|---|---|---|
| Mithapur (Tata) | Makes 33 % HCl, capacity 64,800 t a year; its soda-ash raw-material table lists salt, limestone, fuel and ammonia, no acid. Cement-kiln exhaust gas is used "for carbonation of soda ash effluent" [S, [report](https://environmentclearance.nic.in/writereaddata/Online/TOR/04_May_2016_172107557VLKD0QLPAnnexure-PreFeasibilityReport(PFR).pdf)] | No acid use documented; alkali carbonated with kiln gas earns nothing. Hypothetical only: the whole acid capacity sent to the effluent would be 25,800 t and $504 [D on S, A] |
| Kalatalav (Nirma) | HCl is a product of its caustic plant: 280 t a day existing [S, [form](https://environmentclearance.nic.in/writereaddata/modification/Amendment/Attach_file/01062018KRQ7LPK1Annexure-RevisedForm1.pdf)] | Not a neutralization figure. |
| Sutrapada (GHCL) | Nothing | Unknown |
| Bada (GHCL, not built) | A public-hearing reply says effluent will be mixed with HCl; no quantity [S, [minutes](https://environmentclearance.nic.in/writereaddata/Form-1A/Minutes/1305202441773775ApprovedMinutesPariveshPortal1-30-4-2024.pdf)] | Plan only |

Costs use the study's consent odds on a hypothetical works; none is a site cost.

## What was opened, and what would settle it

Opened for Porbandar: the tribunal committee report with the 2020 clearance letter (scanned pages viewed), the pre-feasibility report, a risk and environmental file, and a one-page summary. None gives an acid quantity. The committee report says the 2020-21 environment statement (Form V) was attached as an annexure and filed with the state pollution board; that annexure is not in the 96 pages posted, and search found no copy.

The 2020-21 environment statement or the board's consent records would settle it.

Reproduce: `python3 -B porbandar.py` (imports the consent note's scripts).

## Independent check (1 Jan 2027, second AI session)

**Confirmed.** Two runs gave identical files before and after the edits. Reopened: the Porbandar pre-feasibility report (April 2019), which states the CO2 gas and HCl dosing twice and gives no quantity; the Mithapur report; and the committee report, which says the 2020-21 Form V was filed on 14 April 2021. By hand, 64,800 t of 33 % HCl is 25,800 t CO2-eq. The tonnages and costs match the parent note (5,116 t, shown there and here as 5,120 to three figures).

**Changed.** Paper cases are now labelled as hypothetical in `acid.csv` and the table. Added from the Mithapur report: cement-kiln exhaust gas carbonates soda ash effluent, so that alkali earns nothing; the share is not given. The "only hazardous chemical" statement is no longer read as a hint of a small quantity. The manual's address was corrected; it opens.

**Could not confirm.** Any acid quantity at Porbandar. The Kalatalav, risk-file and summary documents were not reopened. Nothing here is at or near $20.
