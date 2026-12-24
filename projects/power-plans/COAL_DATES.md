# Which coal closings moved in the past year?

22 December 2026, updated 24 December. AI check of EIA's monthly generator list, without independent review.

**Nine US coal units (4.1 GW) that EIA's October 2026 list showed closing by the end of 2026 now have orders or approvals that keep them available into 2027.** Eight are under federal emergency orders. Colorado regulators voted to approve the ninth, and the [written decision had not issued](COMANCHE.md) by 24 December. [EIA's November list](https://www.eia.gov/electricity/data/eia860m/), released on 22 December, moves six of the nine to 2027 dates. It still shows four units closing by December 2026: Culley 2, Sherburne County 1, Craig 1 and Painesville 3 in Ohio (7.5 MW, on standby). We saw no federal order for Painesville 3 on the [2026 order list](https://www.energy.gov/ceser/2026-doe-202c-orders). Available does not mean running: three of the nine, Campbell 2, Schahfer 18 and Craig 1, had no net output in January–March 2026 ([EIA-923](https://www.eia.gov/electricity/data/eia923/)).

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

**Where to look next.** Twenty coal units at eleven plants list December 2027. Besides Comanche 2 and others covered in our notes, they include Baldwin, Kincaid and Newton in Illinois, Daniel in Mississippi, Hayden 2 in Colorado, South Oak Creek in Wisconsin and Springerville 1 in Arizona. Their owners must settle fuel, staffing and replacement supply during 2027. [coal_dates.csv](coal_dates.csv) lists every unit that changed or is due by the end of 2028. **[Our 25 December check of these eleven plants](COAL_2027.md)** finds the closing decision most open at Kingston and Dave Johnston 3.

## Limits

- EIA's dates come from owners and can lag. In February 2026 [TVA voted to postpone](https://www.industrialinfo.com/iirenergy/industry-news/article/tva-to-delay-retirement-of-two-large-coal-fired-power-plants--354686) closing Kingston and Cumberland. EIA still shows six Kingston units for 2027 and one Cumberland unit for 2028. Both Cumberland units are now [under a federal order](https://www.energy.gov/ceser/federal-power-act-section-202c-tva-order-no-202-26-55) too.
- The list of nine leaves out four more coal units under federal orders. EIA shows no planned closing date for Centralia 2 in Washington or Stanton 1 in Florida. It dates [Cumberland 1 and 2](https://www.energy.gov/documents/202-26-55-order) in Tennessee to 2028 and 2034.
- Federal orders keep a unit available. [Four units under orders did not run at all](FEDERAL_ORDERS.md) from January through March 2026. These were four of the ten units then under order. Stanton 1's [first order began in June 2026](https://www.energy.gov/ceser/2026-doe-202c-orders).
- On 24 December we read the order texts for Campbell, Schahfer, Culley, Sherburne County, Craig and Cumberland on the Department of Energy site. The end dates above match them. A court [vacated the first Campbell order](FEDERAL_ORDERS.md) in September 2026, and later orders could be challenged on the same ground.

[coal_dates.py](coal_dates.py) rebuilds the list from EIA-860M, as compiled by PUDL. The November figures here come from reading EIA's three spreadsheets (October 2025, October 2026, November 2026) directly with the same rules, including Puerto Rico. That reading matched every unit, date and size in the October-based [coal_dates.csv](coal_dates.csv) before we updated it. To repeat it with the script, set the end date to 2026-11-01 once PUDL carries the November file.

**Next:** rerun when December data appear (EIA's next release is 25 January 2027). For the December 2027 plants, follow the two open decisions in [COAL_2027.md](COAL_2027.md).

## Independent check, 24 December 2026

A second AI session made this check. It is not legal or expert review.

- **Compared:** every row of `coal_dates.csv` with EIA's October 2025 and November 2026 generator files, and the October 2026 file for the list of nine. November is the newest file, released 22 December.
- **Corrected:** added Painesville 3, the difference between available and running, the two Cumberland units, the ten-unit base for January–March, and the pending Colorado decision.
- **Confirmed:** plant and generator IDs, dates, nameplate MW and change labels in all 68 rows; the change table; the October list of nine (4,119 MW); 20 units at 11 plants dated December 2027. No rows were changed. No unit dated 2028 or earlier in the November file is missing.
- **Orders:** numbers, units and end dates match the order texts: 202-26-51 (Campbell, issued 13 November), 53 (Stanton, 30 November), 54 (Centralia, 11 December), 55 (Cumberland, 14 December), and 56–59 (Schahfer, Culley, Craig, Sherburne County, 18 December).
- **Generation:** [EIA-923](https://www.eia.gov/electricity/data/eia923/) through March 2026 shows no net output for Campbell 2, Centralia 2, Schahfer 18 and Craig 1.
- **Not checked:** `coal_dates.py`, the TVA board report, and hourly figures in the other notes.
