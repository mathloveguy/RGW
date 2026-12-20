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
- **Cached Official Public PDFs Verified (`workspace/agy/power-plans/dte_2026/`):**

| Local File | Contents | Pages | SHA-256 |
|---|---|---:|---|
| `exec_summary.pdf` | DTE Electric 2026 IRP Executive Summary (filed Sep 2026) | 35 | `6527d998843e274e26d23c2b97861454bb4962ce468bdc3e41a085c753293336` |
| `dte_encompass.pdf` | CON Pre-Application Consultation Deck (`19 Aug 2026`) + Proof of Service (`24 Sep 2026`) | 20 | `9a0244f3af561938068af3437cd815b7b10bad3ffe855eec4b15dc5afd56b447` |
| `dte_pca.pdf` | MEIUC Joint Petition for Leave to Intervene (`16 Oct 2026`) | 14 | `a4daa8d6b0642e2773cc59c4c3ab351c7f26fa6b3d4a58e478613c11890fad06` |
| `hajj_manning_supp.pdf` | Supplemental Direct Testimony of C.J. Hajj & S.D. Manning + Ex. `IRP A-1.9 (S)` (`22 Oct 2026`, response to `U-22058` Oct 1 Order) | 22 | `c298f722a2deda403d75afeba605d8d037592d3b304bd5f8c1092c60cc5874c6` |

- **Disclosure / Data Scope:** These four public filings do **not** publish DTE's total 20-year NPVRR dollar amount, discount rate, natural-gas price deck, carbon-price assumptions, or numeric PVRR/MW deltas for removing Google and OACS loads (cross-referenced only to `Exhibit IRP A-2.4` and NDA workpapers `WP SDM 113 / 132 / 135`). All `U-22168` emissions figures below retain DTE's printed label (`tons`, unspecified short vs. metric).
- **Reproduce:** Run `python3 -B projects/power-plans/dte_audit.py` (stdlib only), or add `--verify-pdf-dir workspace/agy/power-plans/dte_2026` to verify SHA-256 hashes, page counts, and exact source strings.

---

## 1. Proposed Course of Action (`PCA`) & Requested Approvals (`Exec Summary` pp. 5, 22–24; `CON Deck` pp. 6–9)

DTE completes its **coal exit in 2032** by retiring Monroe Power Plant Units 3 & 4 (`1,535 MW`, 2028) and Units 1 & 2 (`1,531 MW`, 2032; **`3,066 MW` total**), plus Superior Peaking Station (`76 MW`, 2032) and Belle River peaking resource (`1,034 MW`, end-2039 / `2040` bar in `Fig 7`). Headline additions include `15 GW` renewables (solar & wind), `4.5 GW` energy storage (incl. `1,713 MW` long-duration: `1,663 MW` compressed air + `50 MW` iron-air), `177 MW` Fermi 2 uprate (`2036`), `73 MW` VPP, `640 MW` DR, `1,398 MW` H₂-fueled CTs (`2043–2046`, omitted from `Fig 1`), and **`2,238 MW` of natural gas** (`2.2 GW`).

| Requested Near-Term Capital Pre-Approval (`Exec Summary` p. 22; `CON Deck` p. 9) | Nameplate (`MW`) | Est. Capex (`$M`) | Share of Itemized Capex | Implied `$/kW` |
|---|---:|---:|---:|---:|
| **Livingston County CCGT** (`2× 1×1` GE 7HA.03, `140 MW/min`, COD 2031; Rover/Vector/DTE Gas) | ~1,400 | $3,900 | 59.5% | **`$2,786/kW`** |
| **Monroe County CCGT** (`1× 1×1` GE 7HA.03, `70 MW/min`, COD 2032; ANR/NEXUS/DTE Gas) | ~700 | $2,500 | 38.2% | **`$3,571/kW`** |
| **Michigan Power Cogeneration** acquisition (COD 2030) | 138 | $130 | 2.0% | `$942/kW` |
| **CoolCurrents DR program** (2028–2030) | *n/a* | $21 | 0.3% | *n/a* |
| **Total itemized capital requests** *(excl. `125 MW` 2030 Solar PPA — no price printed)* | **2,238** | **$6,551** | **100.0%** | *gas = `99.7%`* |

- **Gas-heavy pre-approval & unpriced 2035 CCS:** Natural-gas assets represent **`$6,530M` (`99.7%`)** of itemized near-term capital pre-approvals. `Monroe County` (`1`-train) is **`+28.2%` costlier per kW** than `Livingston County` (`2`-train) for the same GE Vernova `7HA.03` turbine. Crucially, both CONs are **`CCS-ready` only** (Glossary p. 34: *"subject to future development and regulatory review"*); **`$6.4B` excludes the 2035 CCS capture, pipeline, and sequestration capital costs** needed to qualify for Michigan's `2035 80% / 2040 100%` Clean Energy Standard (`PA 235 of 2023`).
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

## 3. Verified Filing Defects & Internal Inconsistencies (`exec_summary.pdf`)

1. **`"698 million tons of CO₂ emissions avoided"` baseline mismatch (`p. 29`, fn. 1 vs. `Fig 14`, p. 31):**
   - `p. 29` prints **`90% lower`** CO₂ by `2035` (`2.0M tons`) and **`698 million tons` avoided**, with **footnote 1** defining avoided emissions as *"projected PCA emissions through 2046 [compared] to **projected 2026 emissions.**"*
   - Yet `p. 29`'s own `2027–2035` table sums to `114.9M tons` (adding 11 post-CCS years at `2.0–3.2M/yr` gives **`~137–150M tons` total for `2027–2046`**). Against a `~22.8M/yr` `2026`-like baseline (`20 × 22.8 − 137 = 319M tons`), `698M` is **`~2.2×` too large**.
   - Reconstructing DTE's **`2005` baseline** from `Fig 14`'s milestone labels (`15.5M = −63%` in 2029 → `41.9M`; `6.6M = −84%` in 2033 → `41.3M`; `2.0M = −95%` in 2035 → `40.0M`) yields **`~41.9M × 20 − 140 ≈ 698M tons`** — strongly indicating **fn. 1 misstated `2026` instead of `2005`** (verify in `U-22168` emissions workpaper). Additionally, `p. 29` says **`90%`** lower by `2035`, while `Fig 14` (`p. 31`) prints **`−95% in 2035`**, and `Fig 14`'s own fn. 1 says *"65% in 2028, 85% in 2032, and 90% by 2040."*
2. **Chart-axis & `1,000×` unit errors (`pp. 21, 31`):**
   - `Figure 9` (`p. 21`) labels energy generation **`(Gigawatt hours)`** (`0–70`) instead of `TWh` (`thousands of GWh`; compare `Fig 13`, which correctly writes `Gigawatt hours, thousands`), and its intro sentence describes *MISO required capacity* instead of energy.
   - `Figure 14` (`p. 31`) **inverts the y-axis** (`0%` reduction at top, `100%` at bottom), filling remaining emissions beneath the line.
   - `Figure 15` (`p. 31`) labels **`NOx` (`0–8`)** and **`SO₂` (`0–3`)** as **`(In tons)`** rather than `(In thousand tons)` (off by **`1,000×`** for a `3+ GW` coal fleet).
3. **`2005` coal share discrepancy (`p. 2` vs. `pp. 18, 25`):** CEO letter states **`62%`** coal in 2005 (`p. 2`), while `pp. 18 & 25` state **`77%`** (**`15 pp`** unlabeled gap).
4. **Renewable-addition, capacity, and timeline mismatches (`pp. 5, 19, 22–24`):**
   - Prose on `p. 22` says **`8.7 GW`** renewables in `2027–2031` vs `Fig 10` **`1,200 MW` incremental** (`1,050` solar + `150` wind; `7.25×` gap — `Fig 7` bars sum to `~8.8 GW`, suggesting prose mixes previously approved REP builds with incremental IRP builds without labeling). Prose on `p. 23` says **`6.4 GW`** (`2032–2036`) vs `Fig 11` **`5,150 MW` incremental** (`1.25 GW` gap). Total `1,200 + 5,150 = 6,350 MW` vs `8.7 + 6.4 = 15.1 GW`.
   - `Fig 1` (`p. 5`) prints **`200 MW` Nuclear upgrade** vs `Fig 11` (`p. 23`) **`177 MW` Fermi 2 EPU** (`+13.0%`), **`75 MW` VPP** vs `Fig 7` fn. 1 / `Fig 12` **`73 MW`**, omits **`1,398 MW` H₂ CTs** (`2043–2046`), and dates Belle River retirement **`2039`** (`Fig 1, 12`) vs `Fig 7`'s negative bar at **`2040`**.
   - `Fig 7` (`p. 19`) `2031` natural-gas bar visually plots `~0.8 GW`, not `1,400 MW` nameplate for Livingston County CCGT (likely unlabeled accredited/partial basis vs `Fig 10` nameplate). Typo: `"CoolCurrent"` (`p. 22` bullet) vs `"CoolCurrents"` (`pp. 22, 32`).

---

## 4. Priority Discovery Targets (`U-22168`, Testimony Due 4 Feb 2027)

- **Public access to core modeling inputs:** Full `20-yr NPVRR`, discount rate, gas/carbon price tables, and unredacted `Exhibit IRP A-2.4` (`PCA` vs. without Google and without Google + OACS) should be checked in the `U-22168` e-docket before the `4 February 2027` Staff/Intervenor testimony deadline.
- **Unpriced 2035 CCS capital & pipeline costs:** Quantify total `2035` CCS retrofit, CO₂ transport/storage, and **non-CCS** clean-firm alternatives (e.g., expanded LDES, wind/solar, DR/EWR) alongside the `$6.4B` CCS-ready CON requests (`Monroe` `$3,571/kW` vs `Livingston` `$2,786/kW`).
- **RFP `<4 hr` battery exclusion & ex parte proposal:** Test whether removing the `<4 hr` storage exclusion and retaining contested review (rather than `MEIUC`-flagged ex parte approvals) lowers customer cost; issue errata for `p. 29` fn. 1 (`698M tons`), `p. 2` vs `pp. 18/25` (`62%` vs `77%`), `Fig 7/9/14/15` units/axes, and `Fig 1` vs `Fig 10–12` capacities.
