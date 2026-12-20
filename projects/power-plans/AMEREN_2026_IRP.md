# Ameren Missouri 2026 Integrated Resource Plan — Quantitative Audit

*All figures below are AI checks of Ameren Missouri's public regulatory filings; they do not represent independent expert engineering review, utility decisions, regulatory outcomes, or avoided emissions.*

## Primary Sources & Active 2027 Regulatory Window

- **Filing:** Union Electric Company d/b/a Ameren Missouri, **2026 Utility Resource Filing** pursuant to `20 CSR 4240-Chapter 22`, filed **28 September 2026** with the Missouri Public Service Commission (**MoPSC Case No. EO-2027-0098**).
- **Procedural Window:** Under Missouri rule `20 CSR 4240-22.080(7)–(8)`, MoPSC Staff, the Office of the Public Counsel, and intervenors have **150 days** from the scheduled filing date (**25 February 2027**, absent a Commission-ordered modification) to file review reports identifying deficiencies or concerns.
- **Direct Public PDFs Verified (MoPSC EFIS, HTTP 200):**

| File (EFIS Doc ID) | Title | Pages | SHA-256 |
|---|---|---:|---|
| [ch1_exec_summary.pdf](https://efis.psc.mo.gov/Document/Display/891848) (`891848`) | Chapter 1 – Executive Summary | 11 | `0089d0107a97c1c429d8c13b1ee1eae4598d96bc9f503814c09cbaf85d1eed7e` |
| [ch2_env_public.pdf](https://efis.psc.mo.gov/Document/Display/891851) (`891851`) | Chapter 2 – Planning Environment (Public) | 25 | `fcd3f1593b239c8d79552381f7bba4b8483dc43b028c1f91878da09546849af2` |
| [ch5_env.pdf](https://efis.psc.mo.gov/Document/Display/891858) (`891858`) | Chapter 5 – Environmental Compliance | 23 | `811af0b19a81af5a451624f7c291d156386c58f9461c057f28a24f155f5767a0` |
| [ch9_irp_risk_public.pdf](https://efis.psc.mo.gov/Document/Display/891875) (`891875`) | Chapter 9 – IRP and Risk Analysis (Public) | 34 | `f1804fa909c8adeb3dc68ec54f460221cdfa18c7c3d68239c4f66d6d0e45a104` |
| [ch9_appA_public.pdf](https://efis.psc.mo.gov/Document/Display/891877) (`891877`) | Chapter 9 – Appendix A (Public) | 76 | `9cacd9550a7a7736deb72dcc69d061430c23257724604c4bb7cf1b32a0b8b759` |
| [ch10_strategy_public.pdf](https://efis.psc.mo.gov/Document/Display/891884) (`891884`) | Chapter 10 – Strategy Selection (Public) | 26 | `2d4db8d860b5fef17815b1d0e9516492ebffe14452a452ebc0ecbc173cde3663` |
| [ch10_appA.pdf](https://efis.psc.mo.gov/Document/Display/891878) (`891878`) | Chapter 10 – Appendix A Scorecard | 2 | `725dac91e1379cea76482d5bb98ddcaeef28e192442a2db65a976193f7953b2a` |

- **Accounting Basis:** Planning/PVRR horizon **2027–2056 (30 years)** (`Figure 9A.16`, `Ch 9 App A`, p. 54); discount rate **`6.96%`** WACC (`48.03%` debt, `51.97%` equity, `9.5%` allowed ROE; `Ch 2`, p. 3). Ameren prints CO₂ prices and emissions in **metric tons** (`Table 2.10`, `Ch 2`, p. 19; `Figure 9A.18`, `Ch 9 App A`, p. 59; `Table 9A.8`, p. 67); short-ton equivalents use `1 short ton = 0.907185 metric tons`. All `Table 9A.8` numbers are risk-adjusted expected values across 135 probability-tree branches (`15 scenarios × 3 Ameren non-LL load × 3 Project Cost`).
- **Reproduce:** Run `python3 -B projects/power-plans/ameren_audit.py` (stdlib only), or add `--verify-pdf-dir <dir>` to verify SHA-256 digests and key text strings directly against the EFIS PDFs.

---

## 1. Preferred Plan (`Plan M`) & Key Alternative Portfolios (`Ch 9 App A Table 9A.8`, p. 67; `Ch 10 Table 10.4`, p. 20)

Ameren's **2026 Preferred Resource Plan (`Plan M`)** responds to surging large-load/data-center demand (`2.8 GW` signed/expected by 2030 on `Ch 1`, p. 1 [`~2.9 GW` on p. 3], `5 GW` by 2035, **`6 GW` Base / `9 GW` High by 2046**; `20.5%` sales CAGR, `14.0%` peak CAGR 2027–46; `Ch 2`, p. 5) by sharply expanding natural gas while keeping coal exit dates unchanged from the 2025 PRP:
- **New fossil/gas additions (`Table 10.4`, p. 20):** **`6,300 MW` CCGT** (`2,100 MW` West Alton by end-2031, `2,800 MW` more by end-2035, `1,400 MW` in 2042 — up from `3,300 MW` total in the 2025 PRP), **`4,300 MW` dispatchable peaking (gas/oil)** (`1,900 MW` through 2030, `2,400 MW` 2036–2045 — up from `2,800 MW`; described as `"simple cycle gas-fired combustion turbine generators"` in `Ch 1`, p. 4), and **`500 MW` natural-gas fuel cells** through 2030 (**`10,600 MW` CC+peaking + `500 MW` fuel cells = `11,100 MW` gas-fired additions**).
- **Coal, clean & nuclear (`Table 10.4`):** Sioux (`1,000 MW`) retires end-2035; Labadie (`2,400 MW`) retires end-2042; **Solar** `2,200 MW` through 2030 (incl. 900 MW in service) `+ 1,050 MW` (2031–35) `+ 1,250 MW` (2036–45) = `4,500 MW`; **Wind** `1,500 MW` (2031–40); **BESS** `2,400 MW` through 2030; **New Nuclear** `1,200 MW` in 2040 (plus Callaway license extension past 2044, which beats `New CC` by `$1,364M`, `New CC w/CCS` by `$3,056M`, and `New Nuclear` by `$7,580M` in `Table 9.1`, `Ch 9`, p. 2).

| Plan (2027–2056 Expected Value) | PVRR (`$M`) | `Δ` vs `M` (`$M`) | Levelized Rate (`c/kWh`) | Max 1-Yr Rate Inc. | PV Env. Cost (`$M`) | Avg CO₂ (`MM t/yr` metric) | PV FCF (`$M`) | ROE | Jobs (FTE-yr) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **A** — No LL, Sx31, Lb36-42, LTR/RAP | $99,107 | −$43,075 | 23.67 | 31% | $1,674 | 10 | $10,323 | 11.2% | 24,955 |
| **N** — Low LL (4 GW), Sx35, Lb42-42 | $126,872 | −$15,310 | 19.05 | 26% | $2,818 | 14 | $8,115 | 10.8% | 37,288 |
| **Y** — Base→Low LL, Sx35, Lb42-42 | $131,232 | −$10,950 | 18.31 | 24% | $3,449 | 17 | $7,979 | 10.9% | 38,521 |
| **Q** — Base LL, **No New Nuke** | **$135,477** | **−$6,705** | **16.98** | **11%** | $3,733 | 18 | **$8,903** | **10.8%** | 21,879 |
| **CC** — Base LL, No Repl. for CC\* | $139,825 | −$2,357 | 17.53 | 24% | $2,895 | 15\* | $7,719 | 10.8% | 37,966 |
| **S** — Base LL, **EE MAP–DR MAP** | $140,357 | −$1,825 | 18.03 | 23% | $3,508 | 17 | $7,132 | 10.8% | **57,009** |
| **R** — Base LL, **EE RAP–DR RAP** | $140,411 | −$1,771 | 17.83 | 23% | $3,511 | 17 | $7,132 | 10.8% | 44,320 |
| **M** — **Preferred** (Base LL, Sx35, Lb42-42) | **$142,182** | — | **17.82** | **23%** | **$3,545** | **17** | **$6,817** | **10.7%** | **40,612** |
| **I** — Base LL, Sioux 2031 | $142,581 | +$399 | 17.87 | 23% | $3,476 | 17 | $6,828 | 10.7% | 40,072 |
| **H** — Base LL, Labadie 2u 2036 | $143,123 | +$941 | 17.94 | 21% | $3,395 | 17 | $6,867 | 10.7% | 39,928 |
| **AA** — Base LL, SC instead of CC\* | $143,143 | +$961 | 17.94 | 23% | $2,975 | 15\* | $6,923 | 10.7% | 39,066 |
| **G** — Base LL, Sx31 + Lb36-42 | $143,522 | +$1,340 | 17.99 | 21% | $3,325 | 16 | $6,878 | 10.8% | 39,388 |
| **J** — Base LL, **Labadie All 2036** | $144,019 | +$1,837 | 18.05 | **20%** | $3,054 | **15** | $6,950 | 10.8% | 38,508 |
| **O** — High LL (9 GW), Sx35, Lb42-42 | $160,699 | +$18,517 | 17.28 | 19% | $4,023 | 19 | $4,695 | 10.6% | 46,063 |

*\*Boundary caveat: `Table 9A.8` reports **on-system** emissions only (`Ch 9 App A`, p. 67). In `AA` and `CC`, replacing baseload CC capacity shifts generation onto MISO market purchases whose external CO₂ is excluded from `Avg CO₂` and `PV Env. Cost`.*

---

## 2. Four Decisive Quantitative Findings

1. **Free 2045 CCS capital cost manufactures a ~77–80% single-year cliff (~90% from 2033–42 peak) (`Ch 9`, p. 14 & `Fig 9A.18`, p. 59):**
   - `Ch 9` (p. 14) explicitly assumes *"All CCs are assumed to have 95% of their CO₂ emissions eliminated beginning in 2045... the higher variable and fixed operating and maintenance (O&M) costs for CC with CCS are included with **no major capital expenditures for CCS.**"*
   - In `Figure 9A.18`, Preferred `Plan M`'s emissions cluster **climbs from ~19.5 MtCO₂ (2027) to ~30–32 MtCO₂ (2033–2042)** (exceeding Ameren's `35% Reduction` ~25 Mt line for a decade), steps down to **~13–15 MtCO₂ (2043–2044)** after Labadie's end-2042 retirement, and then plunges vertically **`~77–80%` in a single year** to **~3 MtCO₂ in 2045** (`~90%` below the 2033–2042 peak) solely via that zero-capex 95%-reduction assumption—even though `Ch 5` notes EPA finalized repealing the Phase II CCS rule on **14 September 2026**, two weeks before filing.
   - As a benchmark from Ameren's own `Table 9.1` (`Ch 9`, p. 2), adding CCS to a **single 1,200 MW CC** in 2045 raises PVRR by **`+$1,692M`** (`$2,089M` vs `$397M`), whereas `Plan M` builds **`6,300 MW` of new CCs** (`5.25×` the capacity). *(Because `Table 9.1` bundles O&M, fuel, and capex together, `$1,692M` is an order-of-magnitude indicator rather than a unit CCS capex quote.)*

2. **Earlier coal retirement (`Labadie 2036`) costs `$30.62/metric tCO₂` raw — while `New Nuclear` costs `~$223.50/metric tCO₂` raw:**
   - **Labadie full 2036 exit (`J` vs `M`):** **`+$1,837M` PVRR (`+1.29%`)**, `+0.23 c/kWh`, **`−3 pp` lower max single-year rate jump (`20%` vs `23%`)**, **`−$491M` lower Environmental Costs**, and **`−2 MM metric tons/yr` avg CO₂** (`~60 Mt` over 30 yrs → **`$30.62/metric tCO₂`** raw, or **`$27.77/short ton`**; allowing integer-rounding of `15` vs `17` MM t/yr gives `Δ = 1–3 Mt/yr`, or **`$20.41–$61.23/metric tCO₂`**; `Table 9A.9` ranks `J` #6 vs `M` #17).
   - **Sioux 2031 exit (`I` vs `M`):** **`+$399M` PVRR (`+0.28%`)**, `−$69M` lower Environmental Costs (annual avg CO₂ rounds to `17` in both, though `Table 9A.9` ranks `I` #11 vs `M` #17).
   - **Excluding new 2040 nuclear (`Q` vs `M`):** **`Plan Q` (`No New Nuke`) strictly dominates ALL 21 other Base-LL plans in ALL 13 of 13 columns of `Table 10.5`** (`PWA`, `Carbon Low/Base/High`, `Gas Low/Base/High`, `Load Low/Base/High`, `Project Cost Low/Base/High`). `Plan M` adds **`+$6,705M` PVRR** (`+$4,718M` to `+$9,234M` across the 12 sensitivity columns), `+0.84 c/kWh`, **`+12 pp` higher max single-year rate jump (`23%` vs `11%`)**, **`−$2,086M` lower Free Cash Flow**, and **`$1,024M` higher PVRR standard deviation** (`$8,978M` vs `$7,954M`, per `Table 9A.10`), while saving only **`$188M` in PV Environmental Costs** and `1 MM metric ton/yr` rounded avg CO₂ (**`~$223.50/metric tCO₂` raw**; integer-rounding `17` vs `18` gives `Δ = 0–2 Mt/yr`, i.e. lower bound **`$111.75/metric tCO₂`**, unbounded above as `Δ → 0`; `Table 9A.9` confirms `M` #17 < `Q` #25).
   - **Higher EE/DR beats `M` on PVRR (`S` & `R` vs `M`):** `Plan S` (`EE MAP–DR MAP`) saves **`−$1,825M`** and adds **`+16,397` FTE-yr jobs** (`57,009` vs `40,612`); `Plan R` (`EE RAP–DR RAP`) saves **`−$1,771M`** at virtually identical levelized rate (`17.83` vs `17.82 c/kWh`).

3. **Asymmetric fuel, carbon, and project-cost risk vs. low baseline carbon prices (`Ch 2 Tables 2.9–2.10` & `Ch 10 Table 10.5`):**
   - **2046 real gas-price inputs (`Table 2.9`, `2025$`):** Low `$3.06` / Base `$4.94` / High `$8.77/MMBtu` (`+$3.83` vs `−$1.88`, **`2.04:1` upside skew**).
   - **Plan M sensitivity asymmetry (`Table 10.5`, `$M PVRR`):** Carbon `+$3,830M / −$1,661M` (**`2.31:1`**), Project Cost `+$10,631M / −$6,075M` (**`1.75:1`**), Gas `+$8,332M / −$5,666M` (**`1.47:1`**), Load `+$3,567M / −$4,231M` (`0.84:1`). All four weighted averages reproduce `PWA = $142,182M` to `$0M` using exact `Fig 2.5` marginals (Gas `5.7% / 88.6% / 5.7%`, printed rounded `6% / 89% / 6%` summing to `101%`).
   - **Low real carbon prices (`Table 2.10`, `Real 2025 $/metric ton`):** Low `$0.75→$5.91`, Mid **`$0.96→$16.42`** (`$14.90/short t` in 2046), High `$1.28→$63.90` (`$57.97/short t` in 2046) — well below TVA's Carbon Legislation case (`$50.60→$96.18/short t`) or PacifiCorp's `SC` (`$99.7→$199.9/short t`).

4. **Large-load / data-center economics & RES-only penalty:**
   - Going from `Plan A` (`0 GW` LL) to `Plan M` (`6 GW` LL) raises PVRR by **`+$43,075M` (`+43.5%`)**, Environmental Costs by **`+$1,871M`**, and avg CO₂ by **`+7 MM metric tons/yr` (`+70%`)**, while lowering levelized rates from `23.67` to `17.82 c/kWh` (`−5.85 c/kWh`)—though `Plan A` still retains higher `ROE` (`11.2%` vs `10.7%`) and `+$3,506M` more `PV of FCF`. Dropping from Base LL to Low LL (`Y` vs `M`) cuts PVRR by `−$10,950M` (`−7.7%`).
   - Restricting renewables to Missouri `RES Compliance Only` (`Plan B` vs `Plan V`) **adds `+$2,715M` PVRR** (`+1.89%`) and `+0.34 c/kWh`, showing voluntary `RES Plus` renewables materially reduce customer cost even under Ameren's modest carbon prices.

---

## 3. Verified Filing Defects & Internal Inconsistencies

1. **`Table 10.1` vs `Chapter 10 Appendix A` scorecard weights are swapped — creating a 4-way tie for #1:** `Table 10.1` (`Ch 10`, p. 3) states **Portfolio Balance `20%`**, Financial/Regulatory `20%`, **Customer Satisfaction `15%`**, Economic Development `15%`, Cost `30%`. `Ch 10 Appendix A` instead applies **Portfolio Balance `15%`** and **Customer Satisfaction `20%`** (reproducing all `21/21` printed composite scores in `Table 10.2`, p. 6, to `0.00`). Recomputing scores with `Table 10.1`'s published weights turns `M`/`U`'s solo lead (`3.85`) into a **four-way tie at `3.75` among `M`, `U`, `R` (`EE RAP`), and `G` (`Sioux 2031 + Labadie 2u 2036`)**, while `Q` (`No New Nuke`) drops from `3.75` to `3.60` (tied with `S`, `EE MAP`). Additionally, `Plan B` receives a **`0`** on Customer Satisfaction on a 1–5 scale (`0.95` total).
2. **`Table 10.5` `Expected Value of Better Info` (`EVBI`) computes `Plan C − Plan A`, not Preferred `Plan M` vs. same-load alternatives (`Ch 10`, p. 22):** All 12 printed EVBI cells (`$38,689M–$50,721M`) equal **`Plan C` (`Base LL, RES Compliance Only`) minus `Plan A` (`No LL`, 0 GW data centers)** within `$1M` rounding — both referencing the wrong plan (`C` rather than Preferred `M`) and subtracting an incomparable `0 GW` large-load plan. Within Base-LL plans alone, **`Plan Q` wins every column, so true Base-LL EVBI is `$0M`**.
3. **`Table 9A.8` hardcodes `PV of Participant Cost = $76M` for all 29 plans (`Ch 9 App A`, p. 67):** Discounting `Table 9A.7` (`p. 11`, 2027–2046 at `6.96%` year-end) yields **`LTR_EE + RAP_DR = $76.44M`**, whereas `RAP_EE + RAP_DR = $367.03M` (**`4.80×`**), `LTR25_EE + RAP_DR = $157.21M` (**`2.06×`**), and `MAP_EE + MAP_DR = $42.68M` (**`0.56×`**) — yet all 29 rows (including `EE MEEIA 4` plans) print `$76M` (all tied Rank `1` in `Table 9A.9`).
4. **`Figure 9.8` probability-tree defect (`Ch 9`, p. 26 vs `Ch 2 Fig 2.5`, p. 20):** Scenario 11 (`High Load 20% × Low Carbon 24% × Base Gas 100%`) prints **`0.0%`** instead of **`4.8%`**, making printed endpoint probabilities sum to **`95.0%`** rather than `100%` (`Fig 2.5` sums to `99.8%` from rounding; exact sum = `100.00%`).
5. **Labeling, cross-reference, and numbering defects:** Duplicate **`Table 9.12`** headings (`Ch 9`, p. 25 vs p. 27; Plan `CC` mislabeled **`ZZ`** on p. 27); `Table 9A.10` (`Ch 9 App A`, p. 73) permutes the **`PVRR w/ Incentives`** standard-deviation cells across rows `V–Y` (`V: 9,206 | 8,158`, `W: 9,054 | 9,206`, `X: 9,056 | 9,054`, `Y: 8,158 | 9,056`); `Ch 9` p. 14 calls `Plan P` (`Pumped Storage`) a varying large-load plan; `Ch 10` p. 20 cites **`Figure 10.8`** twice for Contingency Options (actually `Figure 10.12`); `Ch 10` p. 13 says *"`Figure 10.7` shows the same energy capability ... as that shown in `Figure 10.7`"* (self-reference instead of `Figure 10.6`); `Ch 9 App A` p. 74 cites `Figures 9A.23/9A.24` for `9A.25/9A.26`, and p. 69 cites `9A.18–22` for `9A.20a–24`; typos `"coal regualtion"` / `"Probability Wegithed Average"` in `Ch 10 App A` (p. 1).

---

## 4. Open Questions & Discovery Targets (`EO-2027-0098`, Statutory 150-Day Window: 25 Feb 2027)

- **Confidential filings withheld from public view:** Unit-level heat rates, exact coal prices (`Fig 2.3`), nuclear fuel (`Fig 2.4`), `Table 9.10` uncertain-factor ranges, `Ch 10 App D` (2027–2035 reliability analysis), and executable Excel financial/PowerSIMM models are marked Confidential/Highly Confidential.
- **Priority re-runs needed:** (1) All Base-LL plans **removing free 2045 CCS capex** (comparing `Plan M` vs `Plan Q` vs `Plan J` with realistic post-2045 CCS or unabated gas CO₂ costs); (2) **combining `Plan Q` (`No New Nuke`) with `Plan S`/`R` (`EE MAP/RAP`) and `Plan G`/`J` (`Sioux 2031` / `Labadie 2036`)** — unmodeled combinations that could cut both cost and CO₂; (3) **higher carbon-price sensitivity** (`>$64/metric t` real in 2046) and **explicit MISO market-purchase emissions accounting** for `AA` and `CC`; and (4) corrected errata for `Table 10.1`/`App A`, `Table 10.5` EVBI, `Table 9A.8` Participant Cost, `Figure 9.8`, and duplicate `Table 9.12`.
