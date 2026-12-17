# Dominion Energy 2026 IRP Audit (Virginia & North Carolina)

**Primary source checked (17 December 2026 UTC):**
- [Dominion Energy 2026 Integrated Resource Plan (400 pp., filed 15 October 2026)](https://cdn-dominionenergy-prd-001.azureedge.net/-/media/content/about/our-company/irp/pdfs/2026-integrated-resource-plan-update.pdf) (`SHA-256 18bceec10f41683e72ef8d08cbfd770b5d173948719e1bcf29722674e0eb433a`)
- **Active regulatory dockets:** Filed 15 October 2026 as an interim IRP Update before the Virginia State Corporation Commission (**VA SCC Case No. PUR-2026-00163**, ahead of Virginia's statutory 2027 full IRP under HB 429 / SB 249 with SCC-selected facilitation and stakeholder PLEXOS access) and as a **full comprehensive IRP** before the North Carolina Utilities Commission (**NCUC Rule R8-60**, with Public Staff/intervenor review and comment proceeding into early–mid 2027).

**Why this filing matters:** Serving ~2.8 million customers in Virginia and North Carolina — the largest U.S. data-center load hub — Dominion's Company Preferred Plan (`$183.4B` 20-year NPV, `$91.5B` CAPEX) proposes **8,965 MW of new natural gas** and **0 MW of fossil retirements** (invoking the Virginia Clean Economy Act reliability exception to operate all existing coal and gas units through 2046), leaving **47.0 million short tons of CO₂ in 2046** and incurring Virginia RPS REC deficiency payments starting in 2038.

**Reproduce:** Run `python3 projects/power-plans/dominion_audit.py` (stdlib only), or `python3 projects/power-plans/dominion_audit.py --verify-pdf <pdf_path>` (with `pypdf`) to verify SHA-256 and primary tables directly against the 400-page filing.

---

## 1. Portfolio comparison & the build-limit straitjacket (`Tables 5-2, 5-3, 5-4`, `Appendix 1`)

| Portfolio (2027–2046, 2026$ NPV) | System Cost ($B) | Transmission ($B) | Total Cost ($B) | Δ vs Pref ($B) | CAPEX ($B) | 2046 CO₂ (Mt) | Solar (MW) | Storage (MW) | Nuclear (MW) | New Gas (MW) | Retire (MW) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Company Preferred Plan** | 155.7 | 29.4 | 183.4 | — | 91.5 | 47.0 | 21,229 | 3,525 | 2,046 | **8,965** | 0 |
| **NC Public Staff: Selected Build Limits** | 155.8 | 29.4 | 183.5 | **+0.1** | 91.7 | 46.3 | **23,629** | **5,325** | 2,046 | 8,965 | 0 |
| **Forced Full Storage** | 162.1 | 29.4 | 189.8 | +6.3* | 112.5 | **48.2** | 21,550 | 14,525 | 1,364 | 7,099 | 0 |
| **Forced Retirements by 2045** | 168.4 | **40.1** | 206.9 | +23.4* | 224.0 | **14.1** | 41,329 | 12,750 | 10,566 | 3,083 | −11,590 |
| **VA Staff: DC Load Restriction** | 131.2 | 29.4 | 159.0 | **−24.5*** | 66.6 | **25.9** | 21,229 | 3,675 | 0 | **4,949** | 0 |
| **VA Staff: Selected Model Inputs** | 156.3 | 29.4 | 184.0 | +0.5* | 92.6 | 51.4 | 14,509 | 3,325 | 2,046 | 10,793 | 0 |
| **VA Staff: Without Targets** | 116.7 | 29.4 | 144.5 | −39.0* | 61.3 | 56.7 | 20,400 | 2,100 | 1,364 | 8,965 | 0 |

*(\*Table 5-2 displays deltas from unrounded totals; Grid Plan `−$2.2B` and Strategic Underground `$0.6B` are identical across all 7 cases. Per Table 5-3 Footnote 20, 2046 CO₂ reflects approximate **Company-only** emissions in short tons, excluding external PJM market purchases.)*

Auditing [Table 5-4 (PDF p. 58)](https://cdn-dominionenergy-prd-001.azureedge.net/-/media/content/about/our-company/irp/pdfs/2026-integrated-resource-plan-update.pdf#page=58) and [Appendix 1 (PDF pp. 102–109)](https://cdn-dominionenergy-prd-001.azureedge.net/-/media/content/about/our-company/irp/pdfs/2026-integrated-resource-plan-update.pdf#page=102) reveals how binding clean-energy caps shape Dominion's preferred gas plan and storage test:
1. **Binding caps on both gas and clean energy:** `Company Preferred Plan` builds `6,166 MW` CC (`2 × 3,083 MW`) + `2,799 MW` advanced CT (`3 × 933 MW`) = **8,965 MW = 100.0% of its gas CC + advanced CT build cap**, while capping onshore wind at **79 MW total over 20 years** (1 unit, available 2042) and **hitting the 1,200 MW/yr utility-scale solar cap in all 7 post-VCEA years (2040–2046)** (`20,240 MW` utility solar + `989 MW` small solar).
2. **The "Forced Full Storage" CO₂ boomerang (`47.0 -> 48.2 Mt`):** When modeling Virginia's 2026 storage mandate (HB 895 / SB 448; `+11,000 MW` storage to `14,525 MW`), Dominion kept the **1,200 MW/yr utility-scale solar cap unchanged**. Consequently, `Forced Full Storage` builds the **exact same `20,240 MW` of utility-scale solar** (adding only `+321 MW` small solar), drops `682 MW` of nuclear and `1,866 MW` of CT gas, eliminates `1,800 MW` of 2046 PJM capacity imports, yet raises 2046 net PJM energy imports (`16,392 -> 17,851 GWh`, `+1,459 GWh`), adds `+$6.3B` NPV (`+3.44%`), and **increases Company-only 2046 CO₂ by `+1.2 Mt` (`+2.55%`) on top of those extra PJM imports**. Dominion then cites this case (PDF p. 71) to argue 11 GW of storage *"does not meaningfully reduce other resource additions."*
3. **Near-zero-cost clean expansion when caps are relaxed (`NC Public Staff`):** Raising the annual utility-scale solar cap from `1,200` to `1,500 MW/yr` and 4-hour storage from `700` to `950 MW/yr` (even while delaying nuclear 2 years) causes PLEXOS to **immediately saturate the 1,500 MW/yr solar cap in all 7 years 2040–2046**, adding **`+2,400 MW` solar and `+1,800 MW` storage**, cutting 2046 net energy imports (`16,392 -> 13,180 GWh`) and 2046 CO₂ (`47.0 -> 46.3 Mt`) for **`+$0.1B` (`+0.05%`)** total NPV (`$183.5B` vs `$183.4B`) — a portfolio Dominion itself acknowledges as *"a feasible path forward"* (PDF p. 82).

---

## 2. Data-center load dominance, 2:1 asymmetric fuel risk, and the transmission cliff

- **Almost half of Dominion's new gas depends on upper-tier data-center demand:** Under both Dominion's own `Low Load` sensitivity (5th-percentile data-center forecast + 50% higher EE; PDF pp. 63–64) and `VA Staff: DC Load Restriction`, optimal new gas falls **44.8%** from **`8,965 MW` to `4,949 MW` (`−4,016 MW`)**, total NPV drops **`−$28.0B`** (Low Load) / **`−$24.5B`** (DC Restriction), and DC Restriction cuts 2046 CO₂ by **44.9%** (`47.0 -> 25.9 Mt`) with **0 MW nuclear**.
- **2.03:1 asymmetric fuel-price exposure (`Figure 5-6`, PDF p. 64):** On the Company Preferred Plan, `High Fuel Prices` add **`+$20.5B`** (`$203.9B`) versus `Low Fuel Prices` saving **`−$10.1B`** (`$173.3B`). That **`+$20.5B` fuel-price risk alone equals 87.6% of the entire `$23.4B` NPV gap** (`$206.9B` vs `$183.4B`) of `Forced Retirements by 2045` (which retires `11,590 MW` of fossil capacity and cuts 2046 CO₂ by **70.0%**).
- **Unitemized `+$10.7B` transmission step-up in `Table 5-2`:** Transmission NPV is held flat at **`$29.4B`** across six distinct portfolios spanning `33.3–48.0 GW` of new capacity (including `Forced Full Storage` and `DC Load Restriction`), then jumps **`+$10.7B` to `$40.1B`** solely for `Forced Retirements by 2045` — accounting for **45.7%** of its `$23.4B` NPV premium (its System Cost gap is `+$12.7B`). Chapter 5 provides no itemized breakdown of that `$10.7B` increment.

---

## 3. Cross-border coal surge at Mount Storm (WV) under Virginia RGGI (`App. 4K-1, 4K-3, 4I-17`, `Fig. 5-4`)

Virginia resumed RGGI participation on 1 July 2026, and Dominion models Virginia RGGI CO₂ allowance prices in **nominal dollars** (`$47.62/ton` in 2026, dipping to **`$34.42/ton` in 2029**, and rising to **`$85.27/ton` in 2046**; 2027–2046 range `$34–$85/ton` nominal; `Appendix 4I-17`, PDF p. 335). Meanwhile, Dominion's largest coal station — **Mount Storm Units 1–3** (`1,408 MW` summer / `1,662.4 MW` nameplate, built **1965–1973**, plus a `+14 MW` Unit 3 CIR uprate in 2030) — sits in **West Virginia**, outside both RGGI and Virginia's VCEA (explicitly kept running through 2046 even in `Forced Retirements by 2045`, PDF p. 65).

Comparing historical 2023–2025 actuals against Dominion's 2027–2046 Preferred Plan dispatch in [Appendix 4K-3 (PDF p. 348)](https://cdn-dominionenergy-prd-001.azureedge.net/-/media/content/about/our-company/irp/pdfs/2026-integrated-resource-plan-update.pdf#page=348) and [Figure 5-4 (PDF p. 62)](https://cdn-dominionenergy-prd-001.azureedge.net/-/media/content/about/our-company/irp/pdfs/2026-integrated-resource-plan-update.pdf#page=62) (all multi-unit averages summer-MW weighted):

| Coal fleet subset | Summer MW | COD (age in 2046) | 2023–25 actual avg NCF | 2027–46 projected avg NCF | 2027–46 NCF range | 2027–46 implied gen (summer-MW basis) | Fig. 5-4 cash-flow NPV ($M / summer MW) |
|---|---:|---|---:|---:|---|---:|---:|
| **Clover 1–2 (VA)** | 374 | 1995–96 (50–51 yr) | 12.2% | **14.7%** | 1%–30% (`1–2%` in 2036–37) | 9.7 TWh | $783M (`$2.09M/MW`) |
| **Virginia City (VA)** | 508 | 2012 (34 yr) | 24.0% | 21.4% | 8%–34% (`8%` in 2034, 36–37) | 19.0 TWh | $579M (`$1.14M/MW`) |
| **Mount Storm 1–3 (WV)** | **1,408** *(1,662.4 NP)* | **1965–73 (73–81 yr)** | **28.4%** | **65.7% (`2.31×`)** | **47%–84%** (`61–67%` in 2046) | **162.1 TWh** *(163.5 w/ uprate; 191.3 NP)* | **$6,708M (`$4.76M/MW`)** |

In Dominion's Preferred Plan, Virginia coal dispatch falls near single-digit utilization in the mid-2030s while 60-to-81-year-old West Virginia coal units **more than double** their recent capacity factor (`28.4% -> 65.7%`, peaking at `79–84%` in 2034–35) and earn `$4.76M/summer MW` — `2.3×` Clover and `4.2×` Virginia City per MW. Note: `Figure 5-4` does not publish unit-level RGGI/revenue components, so attributing Mount Storm's dispatch surge to RGGI/VCEA border asymmetry is an analytical inference grounded in Dominion's RGGI and VCEA assumptions; additionally, `162.1 TWh` is a summer-MW lower bound (`191.3 TWh` on `1,662.4 MW` nameplate if Appendix 4K-3 NCF uses nameplate ratings).

---

## 4. Primary filing defect: `Appendix 4I-3` Zone 5 Natural Gas Low Fuel table (nominal $)

In [Appendix 4I-3 (PDF p. 321, nominal $)](https://cdn-dominionenergy-prd-001.azureedge.net/-/media/content/about/our-company/irp/pdfs/2026-integrated-resource-plan-update.pdf#page=321), Dominion's **"Low Fuel Price Case"** for Zone 5 Delivered Natural Gas is:
- **Higher than the Company Preferred base case in all 5 years 2026–2030** (`$4.89–$5.26/MMBtu` vs `$3.85–$4.71/MMBtu` nominal), and
- **Identical to the High Fuel Price Case to the exact cent in all 16 consecutive years 2031–2046** (`$8.23/MMBtu` rising to `$18.77/MMBtu` nominal), whereas Henry Hub (`Appendix 4I-2`, PDF p. 320, nominal $) shows Low Fuel at `$3.49–$4.27/MMBtu` vs High Fuel `$8.21–$18.95/MMBtu` (a `+$14.50/MMBtu` divergence by 2046).

Because `Figure 5-6` still reports a `−$10.1B` NPV drop in the `Low Fuel Prices` sensitivity, the public PDF alone cannot distinguish whether `Appendix 4I-3` is a publication/copy-paste error or partially entered the PLEXOS sensitivity. NCUC and VA SCC regulators should require Dominion to clarify and file a corrected `Appendix 4I-3` along with the underlying PLEXOS fuel inputs.

## Limits & uncertainties

All results above are **AI checks of Dominion's published 2026 IRP tables**; no avoided emissions or regulatory decisions are inferred. Key open items that only workpapers or commission discovery can resolve: (1) cumulative 2027–2046 CO₂ across all portfolios (Dominion prints only final-year 2046 CO₂ in Table 5-3 and graphical CO₂-intensity curves), (2) itemized justification for the `+$10.7B` Transmission add-on in `Forced Retirements by 2045`, (3) an uncapped solar + storage portfolio (combining Virginia's storage mandate with relaxed solar/wind build limits), and (4) verification of the `Appendix 4I-3` Zone 5 Low Fuel input.
