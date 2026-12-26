# Arizona Public Service (APS) 2026 Integrated Resource Plan — Quantitative Audit

*All figures below are AI checks of APS's own published modeling outputs and tables; they do not establish real-world resource decisions, rate impacts, or avoided emissions.*

## Primary Sources & Active Regulatory Window

- **Filing:** [APS 2026 Integrated Resource Plan (Public Final)](https://www.aps.com/-/media/APS/APSCOM-PDFs/About/Our-Company/Doing-business-with-us/Resource-Planning-and-Management/2026_IRP_PUBLIC_FINAL.pdf) (708 pp., filed **30 October 2026** with the Arizona Corporation Commission under Master IRP Docket **E-99999A-25-0058**, SHA-256 `559968d437122c7dc662720398f2627761d3c353d8f11a37c83bcdcd3d13a28d`).
- **Procedural Schedule:** [APS Second Public Stakeholder Meeting Presentation (12 November 2026, slide 37)](https://www.aps.com/-/media/APS/APSCOM-PDFs/About/Our-Company/Doing-business-with-us/Resource-Planning-and-Management/IRP-Second-Public-Stakeholder-Meeting-Presentation_11122026.pdf) (SHA-256 `ee8dff29428b4294ee436cd24aeeb473dc6d511cc383679cfa730b57c21892d7`):
  - **10 February 2027:** Stakeholder comments and stakeholder deliverables due.
  - **12 April 2027:** ACC Staff determination and proposed order on stakeholder license-fee reimbursement.
  - **10 June 2027:** APS response to stakeholder comments.
  - **13 September 2027:** ACC Staff assessment and proposed order (`Q4 2027` ACC open meeting).
- **Accounting Basis:** Planning horizon **2026–2041** (16 calendar years). All `CPW@7.18%` revenue-requirement present values in `Attachment F.1(B)(1)` match exact **year-end discounting (`t = 1..16`) at APS's 7.18% after-tax WACC** (`Table D-7`, Response to Rules, p. 145: `47.70%` debt at `6.10%`, contributing `2.19` points after tax; `52.30%` equity at `9.55%`) across all 13 quantified scenarios within **`$1.39M` maximum rounding difference** (`0.0025%`). APS prints CO₂ in **`Metric Tons`** (`Attachment F.1(B)(4)`, p. A-139); U.S. short-ton equivalents (`1 metric ton = 1.102311 short tons`) are shown alongside where helpful for cross-utility comparison. `Attachment F.1(A)` capacities are **ELCC-accredited MW at peak** ("MW Energy Contribution at Peak"), not nameplate MW.
- **Reproducible Checker:** Run `python3 -B projects/power-plans/aps_audit.py` (standalone) or `python3 -B projects/power-plans/aps_audit.py --verify-pdf <local-copy-of-2026_IRP_PUBLIC_FINAL.pdf>` to compare the scenario tables and selected cost figures with the PDF. Prose citations, tax-credit dates, ELCC values and load history are not covered.

---

## 1. All 13 Quantified Scenarios (2026–2041)

From `Table 6-2` (p. 92), `Attachment F.1(A)(1)–(13)` (pp. A-97–A-122), and `Attachment F.1(B)(1)–(5)` (pp. A-123–A-140):

| ID & Scenario | PVRR (`CPW@7.18%`, $M) | 2041 Avg Cost (`$/MWh`) | 2041 Future Gas (`MW` accred.: CC / CT) | 2041 Future SMR (`MW` accred.) | 2026–41 Gas Burn (`BCF`) | 2026–41 CO₂ (`Mt` metric) | 2041 CO₂ (`Mt` metric) | 2026–41 Water (`kAF`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **#1 Base (FC 2031 Exit)** | $56,132 | $109.4 | 4,978 (1,127 / 3,852) | 0 | 2,938.5 | 186.50 | 14.25 | 838.4 |
| **#2 No New Gas Pipeline\*** | $82,340 | $211.6 | 1,503 (0 / 1,503) | 1,261 | 963.5 | 76.55 | 2.14 | 759.6 |
| **#3 Preferred (FC 2038 Ext.)** | **$55,141** | **$107.9** | **4,978 (1,127 / 3,852)** | **0** | **2,983.8** | **216.77** | **14.64** | **920.9** |
| **#4 High Fuel (Base)** | $59,054 | $121.7 | 4,649 (1,127 / 3,523) | 291 | 2,230.1 | 148.11 | 10.71 | 882.8 |
| **#5 High Fuel (FC 2038)** | $58,099 | $124.8 | 4,978 (1,127 / 3,852) | 97 | 2,279.2 | 179.27 | 11.48 | 908.4 |
| **#6 High Gas Capex (Base)** | $59,221 | $124.3 | 4,365 (1,127 / 3,238) | 582 | 2,830.7 | 180.54 | 12.40 | 891.0 |
| **#7 High Gas Capex (FC 2038)** | $57,316 | $120.1 | 4,649 (1,127 / 3,523) | 291 | 2,857.0 | 209.86 | 13.76 | 935.7 |
| **#8 Low Clean Capex (Base)** | $55,278 | $106.4 | 4,978 (1,127 / 3,852) | 0 | 2,927.7 | 185.94 | 14.21 | 838.0 |
| **#9 Low Clean Capex (FC 2038)** | $54,652 | $106.1 | 4,978 (1,127 / 3,852) | 0 | 2,933.3 | 213.89 | 14.60 | 911.3 |
| **#10 High Load (FC 2038)\*** | $63,070 | $107.5 | 6,763 (2,253 / 4,510) | 485 | 3,664.0 | 252.97 | 19.72 | 1,073.4 |
| **#11 Low Load (FC 2038)\*** | $46,855 | $108.9 | 2,251 (0 / 2,251) | 0 | 2,031.4 | 165.03 | 8.46 | 817.8 |
| **#12 Greater Reg. Mkt (WRAP)** | $53,922 | $104.7 | 4,320 (1,127 / 3,193) | 0 | 3,025.1 | 218.80 | 14.28 | 943.7 |
| **#13 Constrained Trans. (FC 2038)** | $55,537 | $112.8 | 3,991 (1,127 / 2,864) | 1,254 | 2,750.8 | 204.30 | 12.01 | 997.9 |

*\*Load forecasts differ in `#2` (`-1,104 MW` 2041 peak vs Base), `#10` (`+2,356 MW`), and `#11` (`-2,833 MW`), so their absolute PVRR is not directly comparable to Base-load portfolios.*

---

## 2. Four Corners 7-Year Coal Extension (`2031 -> 2038`): Small PVRR Savings, Heavy CO₂ & Water Penalty, and Higher Gas Burn Outside 2032–38

APS's Preferred Plan (`#3`) reverses its 2023 IRP 2031 retirement plan and extends **Four Corners Units 4 & 5** (`970 MW` nameplate / `827 MW` accredited in 2031, `29,269 GWh` coal generation during 2032–2038) through 2038. Comparing every matched 2031-Exit vs. 2038-Extension pair in `Attachment F.1(B)` reveals four striking patterns:

| Sensitivity Pair (2031 Exit vs 2038 Ext.) | Cost of 2031 Exit (`dPVRR`, $M & %) | CO₂ Avoided by 2031 Exit (`Mt` metric / `M` short) | Implied Abatement: Raw (`$/metric t` / `$/short t`) | Implied Abatement: PV@7.18% (`$/metric t` / `$/short t`) | Gas Burn Change (`Ext - Exit`, `BCF`) | Water Change (`Ext - Exit`, `AF`) | 2041 Avg Cost (`Exit` vs `Ext`, `$/MWh`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Base (`#1` vs `#3`)** | +$991M (+1.77%) | 30.273 / 33.370 | **$32.74 / $29.70** | $63.83 / $57.90 | **+45.3 BCF** | **+82,584 AF** | $109.4 vs $107.9 |
| **High Fuel (`#4` vs `#5`)** | +$955M (+1.62%) | 31.159 / 34.347 | **$30.65 / $27.80** | $60.21 / $54.63 | **+49.1 BCF** | +25,642 AF | **$121.7 vs $124.8** |
| **High Gas Capex (`#6` vs `#7`)** | +$1,905M (+3.22%) | 29.319 / 32.319 | $64.97 / $58.94 | $129.69 / $117.65 | **+26.3 BCF** | +44,688 AF | $124.3 vs $120.1 |
| **Low Clean Capex (`#8` vs `#9`)** | **+$626M (+1.13%)** | 27.948 / 30.807 | **$22.40 / $20.32** | $42.85 / $38.87 | **+5.6 BCF** | +73,246 AF | **$106.4 vs $106.1** |

Key findings from the matched pairs and `Attachment F.1(A)` / `F.1(B)(1)`:

1. **Extending Four Corners mainly defers solar and storage; cumulative natural gas burn is higher in all four pairs, but not in the years the extension runs.** It also defers short-term purchases and, for some years, up to about 700 MW of gas capacity (p. 99). By 2041, `#1 Base` and `#3 Preferred` build the **exact same `4,978 MW` of accredited future natural gas** (`1,127 MW` CC + `3,852 MW` CT). Extending Four Corners defers `~2,100 MW` nameplate solar and `500 MW` storage in 2032 (p. 99), leaving `#3` with `-64 MW` accredited solar and `-105 MW` accredited storage in 2041. Cumulative 2026–41 gas burn is higher with the extension in all four pairs (`+45.3 BCF` Base, `+49.1 BCF` High Fuel, `+26.3 BCF` High Gas Capex, `+5.6 BCF` Low Clean Capex), but the excess falls in 2031 and in 2039–41. During 2032–38, the years the extension runs, it changes gas burn by `+5.4 BCF` in Base and by `−15.8`, `−66.7` and `−38.8 BCF` in the other three pairs (split by period from the script's table on 26 December 2026; we have not established why 2031 differs). CO₂ is **`+28.87 MtCO₂`** higher during 2031–2038 and **`+1.36 MtCO₂` higher during 2039–2041**, *after* Four Corners has retired.
2. **Component bridge (`#3` minus `#1`):** Extending Four Corners saves `$1,331M` Capital and `$583M` New Transmission (and `$17M` Fixed Fuel + O&M), offset by `+$711M` higher Fuel, `+$110M` Variable O&M, and `+$119M` Purchases = `-$991M` net (`1.77%` of Base PVRR). Under `High Fuel Prices` (`#4` vs `#5`), the 2031 exit portfolio is actually **`$3.1/MWh` (`$237M/yr`) cheaper by 2041** (`$121.7` vs `$124.8/MWh`; `$9,256M` vs `$9,493M`) with `#4` building `291 MW` vs `97 MW` of SMRs and less gas CT capacity. This is one year: over 2026–41, `#4` costs `$955M` more. It also rests on SMR costs that section 4 says are understated, which favors `#4`. Under `Low Clean Tech Capex` (`#8` vs `#9`), 2031 exit narrows to `+$626M` (`1.13%`), `$22.40/metric tCO₂` raw (`$20.32/short ton`), and `$106.4` vs `$106.1/MWh` in 2041.
3. **Desert water penalty:** Extending Four Corners adds **`+82,584 acre-feet`** (`~26.9 billion gallons`) of cumulative water consumption in Base (`#3` vs `#1`) and `+73,246 AF` under Low Clean Capex (`#9` vs `#8`).
4. **Absolute CO₂ surges while prose highlights flat intensity:** Chapter 6 (p. 124) frames emissions via flat intensity (`400–500 lbs/MWh`) and Executive Summary (p. 9) cites an *"aspirational goal to serve customers with carbon-neutral energy by 2050"* (relying on offsets). In `Attachment F.1(B)(4)`, however, Preferred `#3` absolute CO₂ rises **`+91.9%`** from `8.68 MtCO₂` (2026) to `16.65 MtCO₂` (2037 peak) and finishes **`+68.7%` higher in 2041 (`14.64 MtCO₂`)**; High Load `#10` rises **`+121.7%`** (`8.89 -> 19.72 MtCO₂`).

---

## 3. Structural Modeling Asymmetries & Missing Combinations

1. **Regional Market Benefit (`#12 WRAP`) saves *more* than extending Four Corners (`-$1,219M` vs `-$991M`)—but was never paired with a 2031 exit:** Adding a `600 MW` Western Resource Adequacy Program (WRAP) capacity benefit starting in 2031 reduces APS's 2041 reserve requirement by `-659 MW`, cuts **`-658 MW` accredited gas CTs** (`~700 MW` nameplate, p. 118), and saves **`-$1,219M` PVRR** (`-$717M` Capital, `-$486M` New Transmission, `-$200M` Fixed Fuel + O&M; `2041` avg cost `$104.7/MWh`). Those savings exceed the entire `$991M` PVRR benefit of extending Four Corners by `$228M`. Because APS only ran `#12` on top of the 2038 coal extension (`+2.03 MtCO₂` vs `#3` due to slightly lower renewable build), the filing omits a **`WRAP + 2031 Four Corners Exit`** portfolio. The two savings cannot be added, so its cost and emissions are unknown without a run.
2. **Unchanged Transwestern pipeline cost under `Low Load Growth` (`#11`):** Removing embedded large-customer subscription load (`-2,833 MW` 2041 peak) cuts PVRR by `-$8,286M` (`-15.0%`), slashes New Transmission `-81.3%` (`$1,493M -> $279M`), eliminates **`100%` of future combined cycles (`1,127 -> 0 MW`)**, cuts total future gas **`-54.8%`** (`4,978 -> 2,251 MW`), and drops 2041 gas burn `-42.4%` (`269.6 -> 155.2 BCF`) and 2041 CO₂ `-42.2%` (`14.64 -> 8.46 MtCO₂`). APS says direct-pricing contracts shield existing ratepayers from large-load risk (pp. 97, 114); the tables do not show how. **`Gas Transport` in `#11` stays locked at `$85M/yr` (2026–29) -> `$377M/yr` (2030–41; `+$292M/yr` 2029->2030 step-up, `$2,530M` total CPW—identical to Preferred `#3`)**. Compared against `#2 No Pipeline`'s existing transport (`$85M/yr` in 2026–29 escalating to `$89M–$105M/yr` in 2030–41, `$880M` CPW), the incremental new-pipeline reservation delta is **`+$272M–$288M/yr` (`+$1,650M` CPW)**—unchanged even when subscription load disappears, helping push `#11`'s 2041 average cost (`$108.9/MWh`) `$1.0/MWh` *above* `#3` (`$107.9/MWh`).
3. **Why `#2 No New Gas Pipeline` explodes by `+$26,208M`:** Beyond removing `-1,104 MW` of Desert Sun subscription peak load (making `#2` non-comparable on load), APS combines (a) federal OBBB tax-credit phase-downs (`Table D-9`, Response to Rules, p. 146: eliminating solar and wind PTCs for projects starting after 4 July 2026 not in service by 31 December 2027, while retaining a 30% ITC for energy storage and new nuclear starting before 1 January 2034, stepping down to 75%/50% in 2034–35), (b) marginal ELCCs **`<20%`** for incremental solar and 8-hr BESS (`Figure 6-9`, pp. 90, 111) versus constant non-saturating `93%` CT / `98%` nuclear ELCCs, and (c) relaxing transmission build-time limits to force `>20,000 MW` of solar and 8-hr storage in 2031–2034 (p. 96). In `F.1(B)(1)`, **`+$17,042M` Capital** (`$34,067M` vs `$17,025M`), **`+$10,676M` New Transmission** (`$12,752M` vs `$2,076M`, a **6.14× jump**), and **`+$3,833M` Fixed Fuel + O&M** swamp `-$2,859M` fuel and `-$1,650M` gas-transport savings.
4. **Zero carbon-price sensitivity, zero low-gas sensitivity, and zero combined sensitivities:** Despite ACC Decision No. `79589` ordering APS to monitor federal carbon-tax developments and discuss gas-price assumptions (Response to Rules, p. 194), APS ran **no carbon-price scenario** (unlike PacifiCorp, Dominion, and TVA), **no low-gas-price scenario**, and **no multi-factor stress test** (e.g., `High Gas Fuel + Low Clean Capex` or `High Gas Fuel + High Gas Capex`), even though p. 107 explicitly notes that *"a cost reduction paired with some other change in assumptions, e.g. gas prices — would be necessary to more materially alter the composition of APS's least-cost portfolio."* Single-factor gas risk on `#3` is already **`+$2,958M` (`High Fuel`, `#5`, cutting `-704.6 BCF` gas and `-37.50 MtCO₂`)** and **`+$2,175M` (`High Gas Capex`, `#7`)**—each 2–3× larger than the Four Corners extension savings.
5. **First-ever Transwestern pipeline contingency risk (`Scenario #14`, p. 122):** Modeling a `10%` forced-outage rate on the Transwestern pipeline in 2035 produces **`20.45 GWh`** average unserved energy under a 1-day repair assumption and **`135.24 GWh`** under a 4-day repair assumption (vs `0.0 GWh` without a pipeline outage). APS tested natural-gas storage as an illustrative hedge (`0` / `13.98 GWh` unserved energy) but did not test non-gas resilience alternatives (multi-day storage, demand response, regional transmission) on the same benchmark.

---

## 4. Filing Defects & Internal Inconsistencies Found by This AI Check

1. **Unescalated 2022$ advanced nuclear capital costs across 7 of 13 modeled scenarios (`Footnote 6-3`, p. 86 & `Scenario #15`, p. 122):** In `Footnote 6-3`, APS discloses that PLEXOS runs failed to escalate advanced nuclear overnight capital costs from 2022$ to the 2030 ATB reference year, asserting this *"did not affect resource selections or portfolio analysis conclusions, as advanced nuclear was not selected in the Base Case or Preferred Plan."* However, `Attachment F.1(A)` proves **SMRs were selected in 7 of the 13 modeled scenarios**: `#2` (`1,261 MW`), `#4` (`291 MW`), `#5` (`97 MW`), `#6` (`582 MW`), `#7` (`291 MW`), `#10` (`485 MW`), and `#13` (`1,254 MW`). `Scenario #15` (p. 122) further confirms that a `60%` OCC reduction reached `$3,198/kW`—implying an unescalated modeled OCC of **`$7,995/kW`** versus the corrected `Table 3-7` SMR OCC of **`$8,873/kW`** (`-$878/kW`, or **`-9.9%`** below `Table 3-7`, meaning `Table 3-7` is `+11.0%` higher). Because `#4` and `#6` (2031 exit) built *more* SMRs than `#5` and `#7` (2038 extension), and `#13 Constrained Transmission` replaced `-988 MW` of gas CTs with `+1,254 MW` of SMRs for only `+$396M` (`-12.47 MtCO₂`, `$31.75/metric tCO₂` raw), the reported PVRRs and relative spreads of all seven SMR-selecting scenarios depend on understated nuclear costs.
2. **Systemic mislabeling of Scenario `#13` as `"Transmission Benefit"` across Attachments:** While Chapter 6 (`Table 6-2` p. 92, `Table 6-3` p. 120) identifies Scenario `#13` as **Transmission Development / Constrained Transmission Buildout** (a constraint costing `+$396M`), the filing mislabels it **`#13 Transmission Benefit (FC 2038)`** in the Table of Attachments (p. A-1), all four headers/titles of `Attachment F.1(A)(13)` (pp. A-121–A-122), the individual `F.1(B)(1)` revenue-requirement table (p. A-136), and Column 13 of all five `Attachment F.1(B)(1)–(5)` summary tables (pp. A-123, A-137–A-140)—an apparent copy-paste carryover from Column 12 (`#12 Greater Regional Market Benefit`). Minor formatting defects also appear in `Table 6-2`'s title (`"RELIABILILTY"`, p. 92) and `$1M` rounding in `Table 6-3` (`$54,139 + $1,397 = $55,536` printed as `$55,537`; `$1,397 - $1,493 = -$96` printed as `-$95`).

---

## 5. Remaining Uncertainties & Priority Discovery Questions (Due 10 February 2027)

- **Load growth:** APS's 2025 FERC filing forecasts 49% more energy use from 2026 to 2030. Its earlier four-year forecasts averaged 6.0% and demand fell 0.6%. Ask how much of the growth is under signed commitment, and for the preferred portfolio at [half the forecast growth](LOAD_FORECASTS.md).
- **Public PLEXOS input files:** APS's 12 Nov 2026 deck (slide 37) notes that APS provided Preferred Portfolio modeling inputs on 30 Oct 2026 under ACC procedures; independent re-runs are needed to test (a) **`#12 WRAP + 2031 Four Corners Exit`**, (b) **`High Gas Fuel + Low Clean Capex`** (and a carbon-price case), (c) corrected 2026$ nuclear OCC across `#2, #4–#7, #10, #13`, and (d) the exact marginal ELCC curve (`Figure 6-9`) and transmission cost structure driving `#2 No Pipeline`'s `$12.75B` transmission jump.
- **Four Corners CSA & CCRMU liability:** APS says it has executed a new coal supply agreement (`p. 36`), with a minimum annual purchase (`p. 85`). The extension also faces pending EPA Coal Combustion Residuals Management Unit (CCRMU) compliance obligations (`Response to Rules`, p. 180); itemized post-2031 Four Corners capital, CSA take-or-pay, and CCR remediation costs are not publicly broken out in `F.1(B)(1)`.
- **Pipeline contract allocation:** Clarify what share of the **`+$1,650M` CPW (`+$272M–$288M/yr` in 2030–41)** incremental Transwestern Desert Southwest pipeline cost (above `#2`'s `$880M` CPW existing transport, within `$2,530M` total Gas Transport CPW / `$377M/yr` from 2030–41) is legally assignable to direct-pricing large-load subscribers versus general ratepayers if large-load demand tracks `#11 Low Load Growth`.

## Independent check, 24 December 2026

This is an AI check, not expert review. Nothing was sent or submitted. The [filed plan](https://www.aps.com/-/media/APS/APSCOM-PDFs/About/Our-Company/Doing-business-with-us/Resource-Planning-and-Management/2026_IRP_PUBLIC_FINAL.pdf) was downloaded again and has the same hash as above. `aps_audit.py --verify-pdf` passed on it.

| Claim in the unsent short comment | Source location | Finding |
|---|---|---|
| Scenario 3 is $991 million below scenario 1 | Table 6-2, p. 92 | Confirmed ($55,141M and $56,132M) |
| Over 2026–41, scenario 3 uses 45.3 billion cubic feet more gas, 82,584 acre-feet more water and emits 30.27 million t more CO2 | Attachments F.1(B)(3)–(5), pp. A-138–A-140 | Confirmed. These are modeled values |
| Scenario 12 keeps the extension, adds a 600 MW regional capacity benefit from 2031 and is $1.219 billion below scenario 3 | p. 118, Tables 6-1 and 6-2 | Confirmed. APS calls it illustrative |
| No 2031 exit case includes the benefit | Table 6-1; [12 November minutes](https://www.aps.com/-/media/APS/APSCOM-PDFs/About/Our-Company/Doing-business-with-us/Resource-Planning-and-Management/IRP-Second-Public-Stakeholder-Meeting-Minutes_11-12-2026.pdf) | Confirmed. The minutes do not answer the question |
| Docket E-99999A-25-0058, plan filed 30 October 2026 | [Parent company's SEC slides](https://www.sec.gov/Archives/edgar/data/764622/000076462226000051/q3_2026xearningsxfinal.htm) | Confirmed. The commission docket itself was not opened |

**What the short comment had left out.** APS says it has executed a new coal supply agreement (p. 36), with a minimum annual purchase (p. 85). It says it intends to join the Western Resource Adequacy Program (p. 118). It cites the risk of late replacement resources as a benefit of the extension (p. 100). A corrected private copy acknowledges all three.

**Corrections to this file.** Section 2 said the extension displaces solar and storage "not gas". Page 99 says it also defers up to about 700 MW of gas capacity in some years. Section 5 said the extension "assumes" a new coal agreement. APS says it has executed one. Both sentences are corrected above.

**Route and timing today.** [Slide 37](https://www.aps.com/-/media/APS/APSCOM-PDFs/About/Our-Company/Doing-business-with-us/Resource-Planning-and-Management/IRP-Second-Public-Stakeholder-Meeting-Presentation_11122026.pdf#page=37) still shows stakeholder comments due 10 February 2027 and APS responses on 10 June. APS's planning page lists no comment form. The commission website and its comment form refused connections, so required fields, publication rules and any later procedural order were not checked. Assume that anything filed will be public.

**Not checked.** Sections 3 to 5 beyond the script's figure checks, the load-forecast figures, comparisons with other utilities' plans, and whether the commission treats a public comment as a stakeholder deliverable.
