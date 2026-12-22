# Which coal closings moved in the past year?

22 December 2026. AI check of EIA's monthly generator list, without independent review.

**EIA lists nine US coal units (4.1 GW) as closing by the end of 2026. All nine now have orders or approvals that keep them available into 2027.** Eight are under federal emergency orders. Colorado approved the ninth.

| Unit | State | MW | What keeps it open |
|---|---|---:|---|
| J.H. Campbell 1–3 | Michigan | 1,561 | [Federal order](CAMPBELL.md) to 12 February 2027 |
| Schahfer 17–18 | Indiana | 847 | [Federal order](https://www.energy.gov/ceser/federal-power-act-section-202c-schahfer-order-no-202-26-56) to 18 March 2027 ([our note](NIPSCO.md)) |
| Culley 2 | Indiana | 104 | [Federal order](https://www.energy.gov/ceser/federal-power-act-section-202c-culley-order-no-202-26-57) to 18 March 2027 |
| Sherburne County 1 | Minnesota | 765 | [Federal order](https://www.hometownsource.com/monticello_times/federal-order-delays-retirement-of-sherco-coal-fired-unit/article_c7a0b7fa-3eb6-42d7-ab5d-62a2ec74258a.html) from 31 December 2026 to 31 March 2027 |
| Comanche 2 | Colorado | 396 | [State approval](COMANCHE.md) to 31 December 2027 |
| Craig 1 | Colorado | 446 | [Federal order](https://www.energy.gov/ceser/federal-power-act-section-202c-craig-order-no-202-26-58) from 26 December 2026 to 24 March 2027 |

Between October 2025 and October 2026, EIA's planned dates moved as follows. The other 422 operating coal units did not change.

| Change | Units | GW |
|---|---:|---:|
| Moved later | 17 | 7.9 |
| Date removed | 4 | 2.1 |
| Moved earlier | 2 | 1.3 |
| Date added | 5 | 3.8 |
| Closed | 4 | 0.9 |

**Where to look next.** Nineteen coal units at ten plants list December 2027. Besides those covered in our notes, they include Baldwin, Kincaid and Newton in Illinois, Daniel in Mississippi, Hayden 2 in Colorado, South Oak Creek in Wisconsin and Springerville 1 in Arizona. Their owners must settle fuel, staffing and replacement supply during 2027. [coal_dates.csv](coal_dates.csv) lists every unit that changed or is due by the end of 2028.

## Limits

- EIA's dates come from owners and can lag. In February 2026 [TVA voted to postpone](https://www.industrialinfo.com/iirenergy/industry-news/article/tva-to-delay-retirement-of-two-large-coal-fired-power-plants--354686) closing Kingston and Cumberland. EIA still shows six Kingston units for 2027 and one Cumberland unit for 2028. Both Cumberland units are now [under a federal order](https://www.energy.gov/ceser/federal-power-act-section-202c-tva-order-no-202-26-55) too.
- The list of nine leaves out two more coal units under federal orders, Centralia 2 in Washington and Stanton 1 in Florida. EIA shows no planned closing date for them.
- Federal orders keep a unit available. [Four units under orders did not run at all](FEDERAL_ORDERS.md) from January through March 2026.
- Order dates come from search results and news reports, except Campbell's. Check them before use.

[coal_dates.py](coal_dates.py) rebuilds the list from EIA-860M, as compiled by PUDL.

**Next:** rerun it when the next monthly file appears. Pick one December 2027 plant with an open state decision.
