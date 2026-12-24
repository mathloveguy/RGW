# Which coal closings moved in the past year?

22 December 2026, updated 24 December. AI check of EIA's monthly generator list, without independent review.

**Nine US coal units (4.1 GW) that EIA's October 2026 list showed closing by the end of 2026 now have orders or approvals that keep them available into 2027.** Eight are under federal emergency orders. Colorado approved the ninth. [EIA's November list](https://www.eia.gov/electricity/data/eia860m/), released on 22 December, moves six of the nine to 2027 dates.

| Unit | State | MW | What keeps it open | EIA date, Oct → Nov file |
|---|---|---:|---|---|
| J.H. Campbell 1–3 | Michigan | 1,561 | [Federal order](https://www.energy.gov/documents/doe-order-no-202-26-51) to 12 February 2027 ([our note](CAMPBELL.md)) | Nov 2026 → Feb 2027 |
| Schahfer 17–18 | Indiana | 847 | [Federal order](https://www.energy.gov/ceser/federal-power-act-section-202c-schahfer-order-no-202-26-56) to 18 March 2027 ([our note](NIPSCO.md)) | Dec 2026 → Mar 2027 |
| Culley 2 | Indiana | 104 | [Federal order](https://www.energy.gov/ceser/federal-power-act-section-202c-culley-order-no-202-26-57) to 18 March 2027 | Dec 2026, unchanged |
| Sherburne County 1 | Minnesota | 765 | [Federal order](https://www.energy.gov/ceser/federal-power-act-section-202c-sherburne-county-order-no-202-26-59) from 31 December 2026 to 31 March 2027 | Dec 2026, unchanged |
| Comanche 2 | Colorado | 396 | [State approval](COMANCHE.md) to 31 December 2027 | Dec 2026 → Dec 2027 |
| Craig 1 | Colorado | 446 | [Federal order](https://www.energy.gov/ceser/federal-power-act-section-202c-craig-order-no-202-26-58) from 26 December 2026 to 24 March 2027 | Dec 2026, unchanged |

Between October 2025 and November 2026, EIA's planned dates moved as follows. The other 421 operating coal units did not change.

| Change | Units | GW |
|---|---:|---:|
| Moved later | 17 | 7.9 |
| Date removed | 4 | 2.1 |
| Moved earlier | 2 | 1.3 |
| Date added | 6 | 3.8 |
| Closed | 4 | 0.9 |

**What changed from the October to the November 2026 file.** Seven coal units got a new date. Campbell 1–3 moved from November 2026 to February 2027, Schahfer 17–18 from December 2026 to March 2027, and Comanche 2 from December 2026 to December 2027. Painesville 3 in Ohio (7.5 MW, on standby) gained a December 2026 date. No other coal unit's planned date or status sheet changed.

**Where to look next.** Twenty coal units at eleven plants list December 2027. Besides Comanche 2 and others covered in our notes, they include Baldwin, Kincaid and Newton in Illinois, Daniel in Mississippi, Hayden 2 in Colorado, South Oak Creek in Wisconsin and Springerville 1 in Arizona. Their owners must settle fuel, staffing and replacement supply during 2027. [coal_dates.csv](coal_dates.csv) lists every unit that changed or is due by the end of 2028.

## Limits

- EIA's dates come from owners and can lag. In February 2026 [TVA voted to postpone](https://www.industrialinfo.com/iirenergy/industry-news/article/tva-to-delay-retirement-of-two-large-coal-fired-power-plants--354686) closing Kingston and Cumberland. EIA still shows six Kingston units for 2027 and one Cumberland unit for 2028. Both Cumberland units are now [under a federal order](https://www.energy.gov/ceser/federal-power-act-section-202c-tva-order-no-202-26-55) too.
- The list of nine leaves out two more coal units under federal orders, Centralia 2 in Washington and Stanton 1 in Florida. EIA shows no planned closing date for them.
- Federal orders keep a unit available. [Four units under orders did not run at all](FEDERAL_ORDERS.md) from January through March 2026.
- On 24 December we read the order texts for Campbell, Schahfer, Culley, Sherburne County, Craig and Cumberland on the Department of Energy site. The end dates above match them. A court [vacated the first Campbell order](FEDERAL_ORDERS.md) in September 2026, and later orders could be challenged on the same ground.

[coal_dates.py](coal_dates.py) rebuilds the list from EIA-860M, as compiled by PUDL. The November figures here come from reading EIA's three spreadsheets (October 2025, October 2026, November 2026) directly with the same rules, including Puerto Rico. That reading matched every unit, date and size in the October-based [coal_dates.csv](coal_dates.csv) before we updated it. To repeat it with the script, set the end date to 2026-11-01 once PUDL carries the November file.

**Next:** rerun when December data appear (EIA's next release is 25 January 2027). Pick one December 2027 plant with an open state decision.
