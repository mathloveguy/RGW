# DTE's carbon capture decision

**Michigan U-22168 · 20 December 2026 · [Hearing draft](DTE_COMMENT.md) · [Reliability](DTE_FLEX.md) · [Rates](DTE_RATES.md) · [Original application](DTE_2026_IRP.md)**

DTE asks for the gas plants now and plans to seek carbon capture approval later. Before authorizing irreversible expenditure, ask what would happen to coal retirement, annual clean energy, actual stack emissions and customer cost if carbon capture were late, expensive or unavailable. Keep the 2032 coal exit fixed in the comparison. The clean energy percentages alone give little warning of a near-term capture delay.

## Two investment decisions

[Stansell Q52–60, PDF pp. 917–925](https://openmpsc.com/files/e3/a00cs00002Jut14AAB.pdf#page=917) distinguishes the initial $6.4 billion combined-cycle generation projects from a later investment. Tables 3 and 4 are scanned and omit cost components in the public version. The totals are visible.

| County | Approximate nominal MW | Initial generation estimate | Separate preliminary capture, transport, storage and owner costs |
|---|---:|---:|---:|
| Livingston | 1,400 | $3,900m | [$4,553m](https://openmpsc.com/files/e3/a00cs00002Jut14AAB.pdf#page=923) |
| Monroe | 700 | $2,500m | [$2,532m](https://openmpsc.com/files/e3/a00cs00002Jut14AAB.pdf#page=924) |
| Total | 2,100 | $6,400m | **$7,085m** |

These are separate planning estimates. Their dollar years, escalation and cost recovery need a common basis. Stansell A54 puts the expected effect on net heat rate at +1,920 Btu/kWh and net output at roughly −4%. [Burgdorf A41](https://openmpsc.com/files/e3/a00cs00002Jut14AAB.pdf#page=475) and [revised A-3, rows 1–2](https://openmpsc.com/files/bb/a00cs00002UqezzAAB.pdf#page=26) give 1,374 and 687 MW. Those rows labeled “with CCS” list $2,895.46/kW and $3,615.20/kW. Their products sum to about $6.46bn. Trace where the later investment, transport and storage service, output and heat-rate effects enter the model. The labels and arithmetic cannot establish whether the model includes the full cost. Avoid adding $7,085m to any reported present value.

[Busse, revised testimony pp. 13–14](https://openmpsc.com/files/bb/a00cs00002UqezzAAB.pdf#page=13) models a 12-year credit at $85 per metric tonne of qualified CO₂, inflation adjusted, with start and in-service cutoffs. [Manning, p. 193](https://openmpsc.com/files/e3/a00cs00002Jut14AAB.pdf#page=193) also restricts the selection years for units with and without that credit. Require a 2037 delay case with the credit switched off under these assumptions. Actual eligibility is outside this analysis. [Banks, pp. 965–966 and 970–971](https://openmpsc.com/files/e3/a00cs00002Jut14AAB.pdf#page=965) describes limited engineering notices before construction. Ask which milestones next change cancellation liability and how long the Monroe option can be held.

## Which clean energy must be replaced?

[Manning Q60–61](https://openmpsc.com/files/e3/a00cs00002Jut14AAB.pdf#page=198) describes an economic optimization followed by a clean energy check. The [Michigan commission](https://www.michigan.gov/mpsc/commission/workgroups/2023-energy-legislation/clean-energy-standard) gives targets of 80% in 2035–39 and 100% from 2040. For each year in [Clean Energy Plan A-2.5, PDF p. 128](https://openmpsc.com/files/86/a00cs00002JuLXIAA3.pdf#page=128), hold every other entry fixed. Write S for weather-normalized sales (line 5), T for clean energy (22), O for other owned clean energy (20) and q for the target. The minimum qualifying generation needed from line 20 or a substitute is

    R = max(0, q × S − (T − O)).

| Year | O, TWh | R, TWh | Minimum share of O | R beyond a continuously operating 138 MW unit, TWh |
|---|---:|---:|---:|---:|
| 2035 | 13.362 | 0.180 | 1.35% | 0 |
| 2036 | 13.297 | 0.520 | 3.91% | 0 |
| 2037–39 | 13.796–14.017 | 0 each | 0% | 0 |
| 2040 | 14.135 | 10.498 | 74.27% | 9.286 |
| 2044 | 14.166 | 11.981 | 84.58% | 10.769 |
| 2046 | 14.297 | 12.753 | 89.20% | 11.544 |

The [full series](dte_clean.csv) needs **76.855 TWh** across 2040–46. Crediting Michigan Power Cogeneration with 138 MW of qualifying output every hour, including leap days, leaves **68.386 TWh** to come from other sources. This is a deliberately generous upper limit on its contribution. Qualification and dispatch need checking ([Hajj pp. 36–38](https://openmpsc.com/files/e3/a00cs00002Jut14AAB.pdf#page=36), [Pratt p. 408](https://openmpsc.com/files/e3/a00cs00002Jut14AAB.pdf#page=408)). DTE includes the two combined-cycle categories in its clean calculation. Line 20 aggregates generation. Obtain the resource split before assigning missing MWh to any one plant.

**If only Livingston supplied that residual**, in 2046 it would need 11,543,622 MWh / (1,374 MW × 8,760 h) = **95.91%** net capacity factor. That is a corner case: with both plants running (2,061 MW including Monroe's 687 MW), the same residual needs a 63.9% average net capacity factor. For Livingston alone at an illustrative 90%, the gap is **711,006 MWh**; both plants at 90% would leave no gap. No extra derating is applied. Other qualifying generation, changing sales, storage losses, outages or revised accounting can change the requirement. An annual energy balance gives no assurance of power in a scarce hour. The [2033 summer capacity decision](DTE_FLEX.md) deserves a separate test.


## Emissions can move before the energy test binds

[Marietta, revised Q44–48](https://openmpsc.com/files/bb/a00cs00002UqezzAAB.pdf#page=59) assumes capture above 90% from 2035. In [revised A-15, proposed portfolio p. 87](https://openmpsc.com/files/bb/a00cs00002UqezzAAB.pdf#page=87), the two new combined-cycle rows emit 95,298 + 189,037 = 284,335 tons of CO₂ in 2035. The 2035–36 pair totals 563,955 tons across both plants. If these are residuals E after capturing fraction c of the same combustion stream, the implied mass removed is E × c/(1 − c). At 90%, the two-year scale is **5.076 million tons**, and at an illustrative 95% it is **10.715 million**.

That identity holds fuel input fixed. Capture parasitics change fuel use, a delay could change dispatch, and both old and new portfolios assume capture. These quantities are neither a forecast of added emissions nor a difference between portfolios. Ask for gross, captured, transported, permanently stored, vented and backup emissions, fuel input and net delivered power for each year. Keep the filed CO₂ unit “tons” until its basis is confirmed. Do not apply a metric-tonne credit directly.

[Revised A-15, pp. 80, 87 and 108](https://openmpsc.com/files/bb/a00cs00002UqezzAAB.pdf#page=108) allows a different test using the two portfolios under the MIRPP business-as-usual scenario.

| Period | Updated prior portfolio 1 | Proposed portfolio 2 | Change in tons CO₂ | Of which Blue Water |
|---|---:|---:|---:|---:|
| 2027–35 | 124,539,572 | 121,063,819 | −3,475,753 | −1,004,927 |
| 2036–46 | 23,436,643 | 33,662,126 | +10,225,483 | +6,563,221 |
| All years | 147,976,215 | 154,725,945 | **+6,749,730** | **+5,558,294** |

The cumulative difference turns positive again in 2042. Across all 20 years the combined change for the two new combined-cycle row groups is **−90,708** tons, including the prior plan's separately named first unit. The existing Blue Water plant is the first place to investigate. Ask for dispatch, purchases and sales for both portfolios on the same load. [Manning A73](https://openmpsc.com/files/e3/a00cs00002Jut14AAB.pdf#page=210) says both fleet and net-short emissions were calculated and there is no CO₂ price adder. The site sums here bound neither regional nor life-cycle effects.

**How much can better removal accomplish?** [The revised pollutant rows](DTE_DELIVERY.md) fit a 95% modeled change in the CO₂ factor. Even setting both proposed plants' residual stack CO₂ to zero from 2035 leaves **3.613 million tons more** cumulative fleet CO₂, all other entries held fixed. [Blue Water's historical rate](DTE_BLUE_WATER.md) needs coverage-matched generation. Seek the two plants' [transport and storage schedule](DTE_STORAGE.md) and a [Fermi 2 license sensitivity](DTE_NUCLEAR.md) before taking credit for future clean energy.

## Dollar comparison

[A-2.3 and A-2.4, pp. 126–127](https://openmpsc.com/files/86/a00cs00002JuLXIAA3.pdf#page=126) discount annual differences at 7% with 2027 as year zero, consistent with [revised Busse pp. 7–8](https://openmpsc.com/files/bb/a00cs00002UqezzAAB.pdf#page=7). Discounting the rounded annual levels gives $43.405bn prior and $39.945bn proposed. The filed cumulative difference uses the underlying amounts. It reaches **+$567m in 2036**, turns negative in 2039 and ends at **−$3,459m**. [Manning Q145–149](https://openmpsc.com/files/e3/a00cs00002Jut14AAB.pdf#page=274) explains updates to the 2022 plan and the different MIRPP demand. Do not divide these dollars by the A-15 emissions difference or presume matching dispatch.

The two successive load removals reduce reported present cost by $6,159m and another $4,031m. [Class allocations and the linked renewable plan](DTE_RATES.md) answer a different question. A-15 has no matched customer-removal emissions cases. [A-10 series](https://openmpsc.com/files/af/a00cs00002JvQppAAF.pdf#page=242) covers historical forecast accuracy. [Swiech pp. 636–639](https://openmpsc.com/files/e3/a00cs00002Jut14AAB.pdf#page=636) describes the futures and Siemens blend. Exact annual delivered gas prices, per-unit net-short results and commitment liabilities remain unresolved.

## Reproduction and scope

Use the [commission docket](https://mi-psc.my.site.com/s/case/500cs000027cncBAAQ/in-the-matter-of-the-application-of-dte-electric-company-for-approval-of-its-integrated-resource-plan-pursuant-to-mcl-4606t-clean-energy-plan-pursuant-to-mcl-4601051-certificates-of-necessity-pursuant-to-mcl-4606s-related-accounting-authorizations) for updates. The linked public filings come from the unofficial [Open MPSC archive](https://openmpsc.com/cases/U-22168). The [0067 exhibit index](https://openmpsc.com/filings/U-22168-0067) matched the [commission copy](https://mi-psc.my.site.com/sfc/servlet.shepherd/version/download/068cs00002dqPvkAAE) byte-for-byte. That check covers only the index. Use the November 6 revision 0096 for A-3 and A-15.

Run `python3 dte_filed.py` here to read [the annual values](dte_filed.csv). The first ten numeric fields after year are A-2.3/4 in millions of dollars. Suffixes `_d` and `_pv` denote annual and cumulative discounted differences. The next seven fields are A-2.5 MWh, followed by A-15 CO₂ in tons. Blank site cells before operation remain blank. To rebuild, save the four linked PDFs as `U-22168-NNNN.pdf` for [0008](https://openmpsc.com/files/e3/a00cs00002Jut14AAB.pdf), [0013](https://openmpsc.com/files/86/a00cs00002JuLXIAA3.pdf), [0015](https://openmpsc.com/files/af/a00cs00002JvQppAAF.pdf) and [0096](https://openmpsc.com/files/bb/a00cs00002UqezzAAB.pdf). Run `python3 dte_filed.py --pdf INPUT_DIR --save OUTPUT_DIR` with Poppler on PATH and existing directories. The script checks hashes, annual costs against the cumulative series within rounding, clean totals and all 80 portfolio-year CO₂ totals against the site-table totals. For scanned cost totals inspect pp. 923–924 of 0008 visually. The public redactions remain intact.

These are AI source checks and conditional arithmetic. No engineering review, commission finding, project commitment or climate outcome is established.
