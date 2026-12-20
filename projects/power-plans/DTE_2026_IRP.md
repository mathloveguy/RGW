# DTE Electric 2026 IRP, Clean Energy Plan & CON Filing — Quantitative Audit

*All figures below are AI checks of DTE Electric's public Michigan Public Service Commission (MPSC) filings; they do not represent independent expert engineering review, regulatory rulings, utility commitments, or avoided emissions.*

## Primary Sources & Active 2027 Regulatory Window

- **Filing:** DTE Electric Company, Application for approval of its **2026 Integrated Resource Plan** (`MCL 460.6t`), **Clean Energy Plan** (`MCL 460.1051`), and **Certificates of Necessity** (`MCL 460.6s`), filed **24 September 2026** (**MPSC Case No. U-22168**, consolidated with amended REP Case No. **U-22057**). Planning horizon: **2027–2046 (20 years)**.
- **Active 2027 Procedural Schedule** (MPSC E-Dockets, Case No. `U-22168`):
  - **Staff & Intervenor Direct Testimony:** **4 February 2027**
  - **150-Day Cost Update:** **21 February 2027** (`2026-09-24 + 150 days`, verified)
  - **Rebuttal Testimony:** **4 March 2027** | **Cross-Examination:** **19, 22–25 March 2027**
  - **Briefs / Reply Briefs:** **20 April / 7 May 2027** | **PFD Target:** **3 June 2027**
  - **Statutory 360-Day Final Order:** **~19 September 2027** (`2026-09-24 + 360 days`, verified)
- **Cached Official Public PDFs Verified — Core (`workspace/agy/power-plans/dte_2026/`):**

| Local File | Contents | Pages | SHA-256 |
|---|---|---:|---|
| `exec_summary.pdf` | DTE Electric 2026 IRP Executive Summary (filed Sep 2026) | 35 | `6527d998843e274e26d23c2b97861454bb4962ce468bdc3e41a085c753293336` |
| `dte_encompass.pdf` | CON Pre-Application Consultation Deck (`19 Aug 2026`) + Proof of Service (`24 Sep 2026`) | 20 | `9a0244f3af561938068af3437cd815b7b10bad3ffe855eec4b15dc5afd56b447` |
| `dte_pca.pdf` | MEIUC Joint Petition for Leave to Intervene (`16 Oct 2026`) | 14 | `a4daa8d6b0642e2773cc59c4c3ab351c7f26fa6b3d4a58e478613c11890fad06` |
| `hajj_manning_supp.pdf` | Supplemental Direct Testimony of C.J. Hajj & S.D. Manning + Ex. `IRP A-1.9 (S)` (`22 Oct 2026`, response to `U-22058` Oct 1 Order) | 22 | `c298f722a2deda403d75afeba605d8d037592d3b304bd5f8c1092c60cc5874c6` |

- **Cached Official Public PDFs Verified — Wave 3 `U-22168` Docket & Outreach (`workspace/agy/swarm_power_plans/dte_u22168/`):**

| Local File | Contents & Public Download URL | Size (B) | Pages | SHA-256 |
|---|---|---:|---:|---|
| `irp_application_public.pdf` | Redacted `U-22168` Application, Attachments A–C (Verification, Transmittal, Proposed Protective Order) & POS (`24 Sep 2026`) — [MPSC Shepherd](https://mi-psc.my.site.com/sfc/servlet.shepherd/version/download/068cs00002WPf6CAAT) | 579,337 | 49 | `7a7441a39606f0d2385bb97f6938cf84c73545579e42ab56b9acf3fd411ebe10` |
| `exhibit_list.pdf` | Consolidated `U-22168`/`U-22057` Direct & Supplemental Exhibit List (`22 Oct 2026`) + ALJ Service List — [MPSC Shepherd](https://mi-psc.my.site.com/sfc/servlet.shepherd/version/download/068cs00002dqPvkAAE) | 358,842 | 7 | `161b741fbe64a3bb10896ec243bbe1da6e23c11cb8b8d9f9998cf00bc76870e2` |
| `notice_of_hearing.pdf` | MPSC Notice of Hearing (`25 Sep 2026`, prehearing `23 Oct 2026`) & Service List — [MPSC Shepherd](https://mi-psc.my.site.com/sfc/servlet.shepherd/version/download/068cs00002WbwzFAAR) | 419,651 | 9 | `6bee287f753b9589cbf0f17150fa9f9e8418702eff0f1af9b799620586cd2b0a` |
| `irp_handout.pdf` | DTE 2026 IRP 2-page Public Outreach Handout — [DTE PDF](https://www.dteenergy.com/content/dam/dteenergy/deg/website/common/about-us/company-information/integrated-resource-plan/IRPExecutiveSummaryHandout.pdf) | 294,656 | 2 | `f0d677188027b7de7e5955bbe6668149522d54a74b6b6cb606784ba0329f0841` |

  *(Also inspected `session3_deck.pdf`, 19 pp., `998,294 B`, `505e061e6acf0cfbc80622492ac2f2e778b005b9018a547ca1f7265af14eee97` — [DTE Session 3 Deck](https://www.dteenergy.com/content/dam/dteenergy/deg/website/common/about-us/company-information/integrated-resource-plan/Final-Session-3-Presenta-1.pdf), `3 Nov 2025`: outreach background & technical workshop dates only; no NPVRR/fuel/carbon data.)*

- **Disclosure / Data Scope:** None of the eight retrieved public PDFs prints DTE's total 20-year NPVRR dollar amount, discount rate, natural-gas price deck, carbon-price assumptions, or numeric PVRR/MW deltas for removing Google and OACS loads. Per `exhibit_list.pdf` (`22 Oct 2026`), those exhibits (`IRP A-2.3, A-2.4, A-3, A-10..10.2, A-15, A-18.1, REP A-26`) are **publicly listed** but not indexed by public web search engines, and MPSC E-Dockets (`https://mi-psc.my.site.com/s/`) is a dynamic Salesforce LWC single-page app without static HTML filing links (undocumented RPC endpoints were **not** queried or bypassed); a browser session on MPSC E-Dockets is required to retrieve them. Separately, **15 `IRP` exhibit rows** (incl. `A-16.2/A-16.3` Carbon Capture pre-FEED & BoP costs and `A-4.14..4.17/A-4.20`) are filed **under seal (`NDA`)**. All `U-22168` emissions figures below retain DTE's printed label (`tons`, unspecified short vs. metric).
- **Reproduce:** Run `python3 -B projects/power-plans/dte_audit.py` (stdlib only), or add `--verify-pdf-dir workspace/agy/power-plans/dte_2026 --verify-u22168-dir workspace/agy/swarm_power_plans/dte_u22168` to verify SHA-256 hashes, page counts, exact exhibit counts, and source strings across all eight cited PDFs.

---

## 1. Proposed Course of Action (`PCA`) & Requested Approvals (`Exec Summary` pp. 5, 22–24; `CON Deck` pp. 6–9)

DTE completes its **coal exit in 2032** by retiring Monroe Power Plant Units 3 & 4 (`1,535 MW`, 2028) and Units 1 & 2 (`1,531 MW`, 2032; **`3,066 MW` total**), plus Superior Peaking Station (`76 MW`, 2032) and Belle River peaking resource (`1,034 MW`, end-2039 / `2040` bar in `Fig 7`). Headline additions include `15 GW` renewables (solar & wind), `4.5 GW` energy storage (incl. `1,713 MW` long-duration: `1,663 MW` compressed air + `50 MW` iron-air), `177 MW` Fermi 2 uprate (`2036`), `73 MW` VPP, `640 MW` DR, `1,398 MW` H₂-fueled CTs (`2043–2046`, omitted from `Fig 1`), and **`2,238 MW` of natural gas** (`2.2 GW`).

| Requested Near-Term Capital Pre-Approval (`Exec Summary` p. 22; `CON Deck` p. 9) | Nameplate (`MW`) | Est. Capex (`$M`) | Share of Itemized Capex | Implied `$/kW` |
|---|---:|---:|---:|---:|
| **Livingston County CCGT** (`2× 1×1` GE 7HA.03, `140 MW/min`, COD 2031; Rover/Vector/DTE Gas) | ~1,400 | $3,900 | 59.5% | **`$2,786/kW`** |
| **Monroe County CCGT** (`1× 1×1` GE 7HA.03, `70 MW/min`, COD 2032; ANR/NEXUS/DTE Gas) | ~700 | $2,500 | 38.2% | **`$3,571/kW`** |
| **Michigan Power Cogeneration** acquisition (COD 2030) | 138 | $130 | 2.0% | `$942/kW` |
| **CoolCurrents DR program** (`2028–2030`, `Application ¶42` exact; Exec Summary rounds `$21M`) | *n/a* | $21.3 | 0.3% | *n/a* |
| **Total itemized capital requests** *(excl. confidential 20-yr Solar PPA — price & counterparty redacted)* | **2,238** | **$6,551.3** | **100.0%** | *gas = `99.7%`* |

- **Gas-heavy pre-approval & unpriced 2035 CCS:** Natural-gas assets represent **`$6,530.0M` (`99.67%`, rounded `99.7%`)** of itemized near-term capital pre-approvals. `Monroe County` (`1`-train) is **`+28.2%` costlier per kW** than `Livingston County` (`2`-train) for the same GE Vernova `7HA.03` turbine. Crucially, both CONs are **`CCS-ready` only** (Glossary p. 34: *"subject to future development and regulatory review"*); **`$6.4B` excludes the 2035 CCS capture, pipeline, and sequestration capital costs** needed to qualify for Michigan's `2035 80% / 2040 100%` Clean Energy Standard (`PA 235 of 2023`).
- **2025 All-Source RFP scope (`CON Deck`, p. 6):** Solicited `1,500–3,000 MW` firm accredited capacity (COD `2030–2032`), **excluded batteries `<4 hr`**, scored `50%` pricing / `50%` non-pricing (Independent Monitor: Charles River Associates; MPSC audit `25 Mar 2026`).

---

## 2. Three Decisive Quantitative Findings

1. **Google ZRC + Rider 12 extension eliminates `83.3%` of H₂ CTs (`hajj_manning_supp.pdf`, Tables 1–2, pp. 5–6 / PDF pp. 16–17):**
   - Responding to `MPSC Case No. U-22058` (`1 Oct 2026` Order, Ordering Paragraph G), DTE modeled extending the Google LLC zonal resource credit (`ZRC`) transfer and Rider 12 demand-response agreement beyond their `31 May 2033` expiration through `2046` (while locking the PCA through May 2033).
   - **Accredited capacity (`Table 1`):** Boosts summer surplus **`+566` to `+591 MW`** in `2033–2040` (and flips `2043` deficit `−45 MW → +340 MW` surplus); by `2046`, the extension ends **`−64 MW` tighter** (`−93` vs `−29 MW`) only because the optimizer cuts **`1,187 MW`** of nameplate additions (`−38.2%`!).
   - **Nameplate additions `May 31, 2033–2046` (`Table 2`):**
     - `H₂-fueled CTs`: **`1,398 MW → 233 MW`** (**`−1,165 MW`, `−83.3%`**)
     - `Compressed air storage (2037)`: `1,663 → 1,591 MW` (`−72 MW`, `−4.3%`)
     - `Iron-air storage (2044)`: `50 → 0 MW` (`−50 MW`, `−100%`)
     - `4-Hr Li-ion storage (2037)`: `0 → 100 MW` (`+100 MW`, new)
     - **Total `2033–2046` additions:** **`3,111 → 1,924 MW`** (**`−1,187 MW`, `−38.2%`**).
   - Yet DTE concludes (`Q13`, p. 7) the extension *"did not materially alter the planning insights"* and leaves the PCA unchanged. *(Note: Comparisons removing Google alone and Google + Green Chile Ventures / OACS load in aggregate are deferred to `Exhibit IRP A-2.4` and NDA workpapers `WP SDM 113 / 132 / 135`, not reproduced in the supplemental PDF.)*

2. **Persistent post-2035 gas generation under Michigan's `100% CES` (`Exec Summary`, Figs. 9 & 13, pp. 21, 30):**
   - `Figure 9` shows forecast energy demand leaping from **`~47 TWh` (2027) → `~61 TWh` (2029)** (`~+30%` in two years, consistent with `2.4 GW` of new large-customer load arriving ahead of the CCGTs and driving `~7 TWh/yr` of net market purchases in `2028–2029`).
   - Total **natural-gas generation (`Fig 9`) rises to `~20–21 TWh/yr` across `2033–2046`**. Comparing `Fig 13` (`~13.5–14.0 TWh/yr` of CCS-equipped CCGT + Michigan Power Cogen — **`~23–24%` of `~57–59 TWh` electric sales** under the `100% CES` in `2040–2046`) implies **`~6–7 TWh/yr` of unabated gas** continues operating alongside CCS-equipped units, consistent with residual `CO₂` ticking up toward `~3M tons/yr` and `NOx`/`SO₂` rising from `2033` lows by `2046` (`Fig 15`).

3. **`2026 PCA` claims `$3.5B` savings vs. `2022 PCA` without printing baseline NPVRR or gas/carbon decks (`Exec Summary`, p. 17):**
   - DTE states the `2026 PCA` costs **`$3.5 billion less`** than the `2022 PCA` (`2027–2046`) with residential rates **`~4% lower`**, but omits total NPVRR, discount rate, fuel-price curves, carbon-price assumptions, and `2022 → 2026` cost-bridge tables from the Executive Summary.

---

## 3. Primary `U-22168` Application Terms & Public-vs-`NDA` Exhibit Map

Reading the sworn redacted Application (`irp_application_public.pdf`, printed pp. 1–26 = PDF pp. 2–27; verified by Angela P. Wojtowicz, PDF pp. 28–29) and consolidated Exhibit List (`exhibit_list.pdf`, filed `22 Oct 2026`) clarifies six binding terms not shown in the Executive Summary:

1. **Unrequested 2035 CCS approval & portfolio-wide `"functional equivalence"` (`¶24, ¶30–31`, pp. 11, 14 / PDF pp. 12, 15):** DTE explicitly states *"The Company does **not** request approval in this proceeding of the future CCS systems, implementation scope or plans, or associated costs."* Rather than demonstrating standalone unit compliance, its CEP relies on **`MCL 460.1003(i)(iii)` portfolio-wide `"functional equivalence"`** across the entire resource portfolio.
2. **`CWIP`-in-rate-base without `AFUDC` offset (`¶39`, p. 17 / PDF p. 18; `Prayer ¶L`, p. 24):** Requests financing-plan authorization to put Livingston and Monroe CCGT **CWIP balances directly into rate base** during construction without an AFUDC offset (citing `Case No. U-18419`, 27 Apr 2018); costs not in rate base continue accruing AFUDC.
3. **Affiliate acquisition, exact DR capex & Solar PPA incentive (`¶42–45`, pp. 18–19 / PDF pp. 19–20):** Exact **`$21.3M`** CoolCurrents DR (`2028–2030`); `$130M` `138 MW` Michigan Power Cogeneration (`2030`) is an **affiliate purchase *"from DTE Sustainable Generation"*** (`DTESG`, PSA `IRP A-4.16/A-4.17` under seal); 20-year Solar PPA counterparty and price are `[BEGIN CONFIDENTIAL]`; DTE also requests the **`MCL 460.6t(15)` financial incentive** (pretax WACC × annual PPA payments).
4. **`PURPA` `"no material capacity need"` vs. `2030–2031` gas builds (`¶54`, p. 22 / PDF p. 23; `Prayer ¶Q`, p. 26):** Asserts DTE *"does **not** have a material long-term capacity need in the next five years"* (`2027–2031`) for PURPA avoided-cost purposes—in the same Application requesting CONs for **`~1,400 MW` Livingston County CCGT (COD `2031`)** and `$130M` **`138 MW` Michigan Power Cogen (COD `2030`)**.
5. **Exact `OACS` + `Google` large-load modeling structure (`¶5, ¶47–50`, pp. 3, 19–21 / PDF pp. 4, 20–22):** Contracted large load totals **`~2.4 GW` combined** (`Application` does not print the individual customer MW split) for **Oracle America Cloud Services LLC (`OACS`, f/k/a Green Chile Ventures LLC; `Case No. U-21990`, 18 Dec 2025 Order)** and **Google LLC (`Case No. U-22058`, consolidated with `U-22168`/`U-22057` via 1 Oct 2026 Order per `exhibit_list.pdf` p. 1)**. Three modeled cases isolate load effects: `"2026 PCA"` (both), `"2026 PCA (No Google)"` (OACS only), and `"2026 PCA (No OACS/Google)"` (neither, also removing OACS Amended-REP renewables and storage agreement).
6. **Public-vs-`NDA` Exhibit Map (`exhibit_list.pdf`, 87 `IRP` rows = `72` public / `15` `NDA` + `43` `REP` rows = `0` `NDA`):** The `15` `NDA` rows match the `15` items filed under seal in `Application` cover letter (PDF p. 1). Key modeling/cost exhibits and their retrieval status:

| Category | Exhibit Nos. (Witness) | Contents | Public / Access Status |
|---|---|---|---|
| **Core NPVRR & load deltas** | `IRP A-2.3`, `A-2.4` (Manning); `REP A-26` (Bilyeu) | PCA & Large-Load Projected Revenue Requirement; OACS/Google Benefit Comparison | **Public** — MPSC Salesforce SPA (not retrieved without browser) |
| **Inputs, gas, emissions & CCGT comps** | `IRP A-3` (Busse); `A-10..10.2` (Swiech); `A-15` (Marietta); `A-18.1` (Lind) | Model Data Assumptions; Henry Hub forecast accuracy (2009–24); Emissions summary; CCGT cost comparison | **Public** — MPSC Salesforce SPA (not retrieved without browser) |
| **CCS & CCGT capital costs** | `IRP A-16`, `A-16.1`, **`A-16.2`**, **`A-16.3`** (Stansell) | Livingston/Monroe EPC capex; **Carbon Capture pre-FEED Study & BoP Cost Estimate** | **`NDA` under seal** (Proposed Protective Order, Att. C) |
| **Pre-approvals, RFP, affiliate PSA & risks** | `IRP A-1.7` (Hajj); `A-4`, `A-4.13..4.17`, `A-4.20` (Pratt); `A-5(a)-(d)` (Burgdorf); `A-17.2`, `A-17.6` (Banks) | Cost pre-approvals; Monroe gas study; RFP/Solar PPA/DTESG PSA/CCGT proposals; seasonal capacity; risk registers | **`NDA` under seal** (Proposed Protective Order, Att. C) |

*(Per `exhibit_list.pdf` ALJ Service List, pp. 5–7, intervening parties include MPSC Staff, Michigan Attorney General, Google LLC, ABATE, CUB/MEC/NRDC/Sierra Club, CEO [ELPC/Ecology Center/UCS/Vote Solar], City of Ann Arbor, Energy Michigan, GLREA, ITC, MI-EIBC/IEI/AEU/CGA, MI-MAUI/PROTEC, Soulardarity/WWGT/NWF, and Wolverine Power.)*

---

## 4. Verified Filing Defects & Internal Inconsistencies (`exec_summary.pdf`, `Application` & `Handout`)

1. **`"698 million tons of CO₂ emissions avoided"` baseline mismatch (`p. 29`, fn. 1 vs. `Fig 14`, p. 31):**
   - `p. 29` prints **`90% lower`** CO₂ by `2035` (`2.0M tons`) and **`698 million tons` avoided**, with **footnote 1** defining avoided emissions as *"projected PCA emissions through 2046 [compared] to **projected 2026 emissions.**"*
   - Yet `p. 29`'s own `2027–2035` table sums to `114.9M tons` (adding 11 post-CCS years at `2.0–3.2M/yr` gives **`~137–150M tons` total for `2027–2046`**). Against a `~22.8M/yr` `2026`-like baseline (`20 × 22.8 − 137 = 319M tons`), `698M` is **`~2.2×` too large**.
   - Reconstructing DTE's **`2005` baseline** from `Fig 14`'s milestone labels (`15.5M = −63%` in 2029 → `41.9M`; `6.6M = −84%` in 2033 → `41.3M`; `2.0M = −95%` in 2035 → `40.0M`) yields **`~41.9M × 20 − 140 ≈ 698M tons`** — strongly indicating **fn. 1 misstated `2026` instead of `2005`** (verify in `U-22168` `IRP A-15`). Additionally, `p. 29`, `Application ¶27/29`, and `irp_handout.pdf` p. 2 say **`90%`** lower by `2035`, while `Fig 14` (`p. 31`) prints **`−95% in 2035`**, and `Fig 14`'s own fn. 1 says *"65% in 2028, 85% in 2032, and 90% by 2040."*
2. **Chart-axis & `1,000×` unit errors (`pp. 21, 31`):**
   - `Figure 9` (`p. 21`) labels energy generation **`(Gigawatt hours)`** (`0–70`) instead of `TWh` (`thousands of GWh`; compare `Fig 13`, which correctly writes `Gigawatt hours, thousands`), and its intro sentence describes *MISO required capacity* instead of energy.
   - `Figure 14` (`p. 31`) **inverts the y-axis** (`0%` reduction at top, `100%` at bottom), filling remaining emissions beneath the line.
   - `Figure 15` (`p. 31`) labels **`NOx` (`0–8`)** and **`SO₂` (`0–3`)** as **`(In tons)`** rather than `(In thousand tons)` (off by **`1,000×`** for a `3+ GW` coal fleet).
3. **`2005` coal share discrepancy (`exec_summary.pdf` p. 2 vs. pp. 18, 25; resolved clue in `irp_handout.pdf` p. 1):** CEO letter (`p. 2`) states **`62%`** *"of our electricity in 2005"*, while `pp. 18 & 25` state **`77%`** (**`15 pp`** unlabeled gap). `irp_handout.pdf` (`p. 1`) labels `2005` coal **`62%` of `11 GW` `"Total nameplate capacity"`** (`19%` gas/oil, `8%` nuclear, `10%` other, `1%` renewables)—consistent with `p. 2` borrowing the **capacity** share into a sentence describing **electricity** generation.
4. **Renewable-addition, capacity, and timeline mismatches — including inside the sworn Application (`Application ¶23–25`, `exec_summary.pdf` pp. 5, 19, 22–24, `irp_handout.pdf` p. 1):**
   - `Exec Summary` prose on `p. 22` says **`8.7 GW`** renewables in `2027–2031` vs `Fig 10` **`1,200 MW` incremental** (`1,050` solar + `150` wind; `7.25×` gap; `Application ¶23`, p. 9 correctly states **`1.2 GW`** incremental). However, **`Application ¶24` (p. 11 / PDF p. 12) repeats `"approximately 6.4 GW of incremental renewable energy"`** for `2032–2036`, contradicting `Fig 11`'s **`5,150 MW` incremental** (`1.25 GW` gap) inside the sworn filing.
   - `Fig 1` (`p. 5`) and `irp_handout.pdf` (`p. 1`) both print **`200 MW` Nuclear upgrade** vs `Application ¶24`/`Fig 11` **`177 MW` Fermi 2 EPU** (`+13.0%`), **`75 MW` VPP** vs `Application ¶23–25` period sum **`74 MW`** (`23 + ~15 + ~36 MW`) / `Fig 7, 12` **`73 MW`**, omit **`1,398 MW` H₂ CTs** (`2043–2046`), and date Belle River retirement **`2039`** (`Application ¶25`, `Fig 1, 12`, `irp_handout.pdf`) vs `Fig 7`'s negative bar at **`2040`**.
   - `Fig 7` (`p. 19`) `2031` natural-gas bar visually plots `~0.8 GW`, not `1,400 MW` nameplate for Livingston County CCGT (likely unlabeled accredited/partial basis vs `Fig 10` nameplate). Typo: `"CoolCurrent"` (`p. 22` bullet) vs `"CoolCurrents"` (`pp. 22, 32`).
5. **Formal Application cross-reference error (`Application Prayer ¶N`, p. 25 / PDF p. 26):** Requests an `MCL 460.6t(11)` reasonableness/prudence determination for *"the investments and resources identified in **paragraph L**"*—wrong paragraph! **`¶L`** (`p. 24`) is the Livingston/Monroe CCGT financing/CWIP plan; **`¶M`** (`p. 25`) is the `MCL 460.6t(11)` preapproval list (`$21.3M` CoolCurrents, `$130M` MI Power Cogen, confidential Solar PPA). `notice_of_hearing.pdf` (`25 Sep 2026`, item `12`, PDF p. 3) omitted the letter `"L"` and substituted `"identified, as proposed"`.

---

## 5. Priority Discovery Targets (`U-22168`, Testimony Due 4 Feb 2027)

- **Retrieve publicly listed SPA exhibits before `4 Feb 2027`:** Use a browser session on MPSC E-Dockets (`U-22168`) to fetch `IRP A-2.3` / `A-2.4` (NPVRR & OACS/Google load-removal deltas), `A-3` (discount rate, gas/carbon decks), `A-10..10.2` (Swiech Henry Hub accuracy), `A-15` (emissions summary), `A-18.1` (CCGT cost comps), and `REP A-26`.
- **Unpriced 2035 CCS capital, `CWIP` & affiliate terms:** Scrutinize `NDA` exhibits `A-16.2/A-16.3` (CCS pre-FEED & BoP costs) and `A-4.16/A-4.17` (`DTESG` affiliate PSA) under protective order; test non-CCS clean-firm alternatives alongside `$6.4B` CCGT CONs (`Monroe` `$3,571/kW` vs `Livingston` `$2,786/kW`) and `CWIP`-in-rate-base (`¶39`).
- **RFP `<4 hr` battery exclusion, `PURPA` tension & errata:** Test removing the `<4 hr` storage exclusion and retaining contested review vs. ex parte approvals (`¶52`); reconcile `¶54`/`Prayer ¶Q` (no `2027–2031` PURPA capacity need) against `2030/2031` gas additions; issue errata for `Prayer ¶N` (`¶L` → `¶M`), `Application ¶24` (`6.4 GW` vs `5,150 MW`), `exec_summary.pdf` `p. 29` fn. 1 (`698M tons`), `p. 2` (`62%` capacity vs `77%` electricity), `Fig 7/9/14/15` units/axes, and `Fig 1`/Handout `200 MW` / `75 MW` / `2039` mismatches.
