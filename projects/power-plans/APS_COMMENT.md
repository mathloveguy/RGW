# Draft public comment on the APS 2026 resource plan

[APS filed plan](https://www.aps.com/-/media/APS/APSCOM-PDFs/About/Our-Company/Doing-business-with-us/Resource-Planning-and-Management/2026_IRP_PUBLIC_FINAL.pdf) · [Audit](APS_2026_IRP.md) · [Forecast record](LOAD_FORECASTS.md) · [2026 demand so far](LOAD_2026.md)

**Unsent. Written 25 December 2026 from repository notes; AI check, no expert review.** Docket E-99999A-25-0058. [APS slide 37](https://www.aps.com/-/media/APS/APSCOM-PDFs/About/Our-Company/Doing-business-with-us/Resource-Planning-and-Management/IRP-Second-Public-Stakeholder-Meeting-Presentation_11122026.pdf#page=37) gave 10 February 2027 for stakeholder comments when last checked on 24 December. **The way to send it is not settled:** APS's planning page listed no comment form, and the commission's website refused our connection, so its filing route, required fields and publication rules are unknown. Confirm the route first and assume the text will be public. Use the text below without the preparation notes.

---

**Subject**  E-99999A-25-0058 — Three tests for the APS 2026 Integrated Resource Plan

To the Arizona Corporation Commission and APS resource planning,

I am a member of the public. I read the public filings with the help of AI tools and may have missed something in them. No engineer, lawyer or other specialist has reviewed this comment.

I ask APS for three things, and ask the Commission to require them. Plan figures are modeled.

1. **Test a 2031 Four Corners exit with the regional market benefit.** The preferred plan keeps Four Corners to 2038. Its present cost is $991 million below the 2031 exit case (Table 6-2, p. 92). Over 2026–2041 it also burns 45.3 billion cubic feet more gas (mostly in 2031 and after 2038; in 2032–38 the net difference is small), uses 82,584 more acre-feet of water and emits 30.27 million more metric tonnes of CO2 (Attachments F.1(B)(3)–(5), pp. A-138–A-140). Scenario 12, which APS calls illustrative, adds a 600 MW regional capacity benefit to the extension and costs $1,219 million less than the preferred plan (Table 6-2, p. 92; p. 118). Please model that benefit with a 2031 exit, including the new coal agreement's minimum purchase (pp. 36 and 85) and the risk of late replacements (p. 100). If a new run is not possible, please explain why the regional benefit was applied only to the extension.

2. **Show the plan at lower load growth.** APS's 2025 FERC Form 714 filing forecasts 49% more energy use from 2026 to 2030. Its earlier four-year forecasts averaged 6.0% growth, while actual energy use fell 0.6% on average. In January–November 2026 APS's balancing area used 8.0% more energy than a year earlier, ahead of the filing's first-year figure (0.7%), though the two cover slightly different areas. So the question concerns the later years. How much of the new forecast is under signed commitment, and which resources would still be needed by 2030 at half that growth? In APS's low-load case, new combined-cycle capacity in 2041 falls from 1,127 MW (accredited) to zero (Attachment F.1(A), pp. A-97–A-122), but gas transport cost remains $377 million a year from 2030 (Attachment F.1(B)(1), pp. A-124–A-136). APS says direct-pricing contracts protect other customers (pp. 97, 114). Please show how they cover this transport cost if the large loads do not arrive.

3. **Correct the nuclear cost and rerun.** Footnote 6-3 (p. 86) says advanced nuclear costs were left in 2022 dollars, without affecting conclusions because the Base and Preferred cases did not select advanced nuclear. Seven of the 13 scenarios did (Attachment F.1(A)). Please rerun those seven and publish the changes in cost, capacity and emissions.

I did not rerun APS's model or check the commission docket. Thank you.

---

## Where the figures come from

| Figure | Source in this repository |
|---|---|
| $991M; 45.3 BCF, 82,584 acre-feet, 30.27 Mt; $1,219M, 600 MW, "illustrative"; pp. 36, 85, 100, 118 | [Audit](APS_2026_IRP.md), sections 1 and 2 and the 24 December check |
| 49%, 6.0%, −0.6% | [Forecast record](LOAD_FORECASTS.md), FERC Form 714, not the resource plan |
| 1,127 MW to 0; $377M a year | [Audit](APS_2026_IRP.md), sections 1 and 3 |
| Footnote 6-3, seven of 13 | [Audit](APS_2026_IRP.md), section 4 |

`python3 -B aps_audit.py` passed on 25 December and reprints the cost, gas, water, CO2, combined-cycle, transport and nuclear-selection figures from values typed into the script. The filed PDF was not reachable that day. It was checked against the script on 24 December, which did not include the page-by-page reading of sections 3 to 5.

## Limits and what was left out

- **Savings cannot be added.** That scenario 12 saves more than the extension does not show that an exit with the benefit would be cheaper than the preferred plan. Only a model run can.
- **The load forecast may hold up.** APS's balancing area used 8.0% more energy in January–November 2026 than a year earlier, above the filing's first-year figure, though the two boundaries differ by about 7% ([2026 demand](LOAD_2026.md)). A secondary account says APS leaves uncommitted customers out of its base forecast ([forecast record](LOAD_FORECASTS.md#limits)). Past misses do not show this forecast is wrong.
- **We did not check** that the plan's own load forecast equals the Form 714 one.
- **Solar cost was left out.** [The cost comparison](RENEWABLE_COSTS.md#plan-prices-against-built-costs) finds APS's solar price 23% below four built plants, but the two sides may not include the same items.

**Cold read, 26 December 2026 (comment still on hold).** An AI in the role of an APS resource planner found that the page's headline gas finding hid its timing: the extension's extra gas burn falls mostly in 2031 and 2039–41, and in 2032–38 the net is +5.4 BCF in the Base pair and negative in the other three (the lead recomputed this split from the script's table). The comment's first request now says so, and its question on who pays now gives APS's own answer first. Open, not applied: the comment still does not say that APS intends to join the regional program (p. 118) or that the extension defers up to about 700 MW of gas capacity in some years (p. 99), and it mixes Form 714 growth with the plan's scenarios without saying the two were never matched. The filed PDF was not reopened, the filing route is still unconfirmed, A short second AI check then found that the lead's first correction over-conceded (it said gas burn was not higher in the years the extension runs, although in the Base pair it is higher in each year 2032–37 and lower only in 2038); that is corrected on the page. The corrections made after the second check were not checked again.
