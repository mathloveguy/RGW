# NV Energy 2026 Joint Triennial IRP (2027–2046) — Quantitative Audit

*All figures below are AI checks of NV Energy's public PUCN filing; they do not represent independent expert engineering review, regulatory orders, utility commitments, or avoided emissions.*

## Primary Sources & Regulatory Status

- **Filing:** Nevada Power Company d/b/a NV Energy & Sierra Pacific Power Company d/b/a NV Energy, **2026 Joint Triennial Integrated Resource Plan (2027–2046)**, 2027–2029 Action Plan, and 2027–2029 Energy Supply Plan (41 volumes, filed **6 May 2026**; **PUCN Docket No. 26-05007**).
- **Procedural Status:** Public interventions (incl. Google, Microsoft, Novva, WRA) and evidentiary hearings occurred **26–29 October** and **16–17 November 2026** (post-hearing briefing / final PUCN order stage; not an open scoping-comment deadline).
- **Direct Public PDFs Verified (`nvenergy.com`, HTTP 200):**

| Volume & File | Key Contents | Pages | SHA-256 |
|---|---|---:|---|
| [NPC-SPPC-Volume-1.pdf](https://www.nvenergy.com/publish/content/dam/nvenergy/brochures_arch/about-nvenergy/rates-regulatory/recent-regulatory-filings/2026-irp/NPC-SPPC-Volume-1.pdf) | Transmittal Letter & 41-Vol. Index | 21 | `0bb42aba62b1408233de1f8b67e7a0353593fa8112a7900c2ce3043b00551c24` |
| [NPC-SPPC-Volume-6.pdf](https://www.nvenergy.com/publish/content/dam/nvenergy/brochures_arch/about-nvenergy/rates-regulatory/recent-regulatory-filings/2026-irp/NPC-SPPC-Volume-6.pdf) | Executive Summary | 47 | `aae1edccd87fe3cd5db1651061ebeac66862708717b49de2c6911f960c307a34` |
| [NPC-SPPC-Volume-8.pdf](https://www.nvenergy.com/publish/content/dam/nvenergy/brochures_arch/about-nvenergy/rates-regulatory/recent-regulatory-filings/2026-irp/NPC-SPPC-Volume-8.pdf) | Narrative – Supply Plan Pt 1 (Valmy, Fort Churchill) | 245 | `6b915a71d43e3588596f731ce0149b7bb1a4d952f1976c0f7003d0f887847433` |
| [NPC-SPPC-Volume-9.pdf](https://www.nvenergy.com/publish/content/dam/nvenergy/brochures_arch/about-nvenergy/rates-regulatory/recent-regulatory-filings/2026-irp/NPC-SPPC-Volume-9.pdf) | Narrative – Supply Plan Pt 2 (Econ. Analysis, EA-25 to EA-58) | 248 | `674f4a973742a716f721cb36c67c3e9dd84caa969250a907cd3ba144c7f1b72f` |
| [NPC-SPPC-Volume-30.pdf](https://www.nvenergy.com/publish/content/dam/nvenergy/brochures_arch/about-nvenergy/rates-regulatory/recent-regulatory-filings/2026-irp/NPC-SPPC-Volume-30.pdf) | `ECON-1` to `ECON-6` (Production Costs, L&R Tables) | 303 | `96eb7bb50595149b75a3cacaab0bf64e44f06cd171cc49b781e6050dd71da552` |
| [NPC-SPPC-Volume-31.pdf](https://www.nvenergy.com/publish/content/dam/nvenergy/brochures_arch/about-nvenergy/rates-regulatory/recent-regulatory-filings/2026-irp/NPC-SPPC-Volume-31.pdf) | `ECON-7` (43 PWRR Tables) & `ECON-9` (NERA Report, SCC) | 203 | `83daa721b9582b174e2a2e422695836cd4c2721279a6f2ffeedc1430d451e17b` |
| [NPC-SPPC-Volume-32.pdf](https://www.nvenergy.com/publish/content/dam/nvenergy/brochures_arch/about-nvenergy/rates-regulatory/recent-regulatory-filings/2026-irp/NPC-SPPC-Volume-32.pdf) | `ECON-10` to `FIN-1` (ELCC, Rate Impact) | 247 | `e0b553b1a92b3768e796444646c80ec32e5d2e98f0591092bf70065f8890ea4b` |

- **Accounting Basis:** Dual-company discounting in `2027$` (`t = 0` at 2027) using **Nevada Power `7.48%` WACC** (`9.50%` ROE) and **Sierra Pacific Power `7.38%` WACC** (`9.65%` ROE; `Vol 9`, p. 455 / PDF p. 216). Reproducing `Obsidian` row-by-row across all 24 years (2027–2050) matches `ECON-7` (`Vol 31`, PDF p. 4) within **`0.053%`** (exact fit at `7.479% / 7.385%`, `< $82k` max diff). Note unit split: `Vol 9 Fig EA-40` and the 2005 baseline (`20.0 million short tons`) use **U.S. short tons**, while `NERA Table B-8` and `Table G-1` IWG SCC use **metric tons** (`1 short ton = 0.907185 metric tons`).
- **Reproduce:** Run `python3 -B projects/power-plans/nvenergy_audit.py` (stdlib only), or add `--verify-pdf-dir <dir>` to verify SHA-256 hashes, dual-WACC NPV discounting, and defect strings directly against all 7 volumes.

---

## 1. Preferred Plan (`Obsidian`) Ranks Last of Initial Cases and Loses to `Wildhorse` in 7 of 8 Scenarios

NV Energy completed converting North Valmy Unit 1 from coal to natural gas in fall 2025, and as of the 6 May 2026 filing scheduled Unit 2's conversion outage (started Jan 2026) for completion in May 2026 (`Vol 8`, pp. 6 & 10 / PDF pp. 10 & 14; `Vol 6`, p. 6 / PDF p. 8). Its **Preferred `Obsidian` Plan** adds **`4,370 MW` solar PV**, **`5,405 MW` BESS**, **`180 MW` geothermal**, and **`1,223 MW` simple-cycle gas peaking turbines** at Fort Churchill (`802 MW` aeroderivative CTs in 2030–31 + `421 MW` frame CTs in 2032), paired with a proposed Large Load Electric Service Agreement (`LLESA`) framework (`Vol 6`, pp. 3, 7, 44 / PDF pp. 5, 9, 46).

Comparing **all 5 alternative plans across all 8 `ECON-7` scenarios** (`Vol 31`, PDF pp. 4–46; `Vol 9 Fig EA-48` & `EA-49`, pp. 404–405) — **20-year (`2027–2046`)** and **24-year (`2027–2050`) Total PWRR (`$M`, 2027$)**:

| Plan (`2027–2046` / `2027–2050` `$M`) | Base (`BLBFMC`) | High CO₂ (`BLBFHC`) | Low CO₂ (`BLBFLC`) | High Fuel (`BLHFMC`) | Low Fuel (`BLLFMC`) | High Load (`HLBFMC`) | Low Load (`LLBFMC`) | No GHG Rule | Off-System Sales |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Obsidian (Pref.)** — 20-yr | $66,775 | $66,577 | $67,003 | $78,074 | $58,568 | **$82,908** | $52,288 | $66,318 | **$63,002** |
| **Ward (Alt.)** — 20-yr | $66,395 | $66,200 | $66,622 | $77,669 | $58,214 | $83,334 | $52,192 | $65,643 | *n/a* |
| **Wildhorse** — 20-yr | **$65,565** | **$65,364** | **$65,797** | **$76,991** | **$57,277** | $83,463 | **$51,262** | **$65,076** | *n/a* |
| **No Open Pos.** — 20-yr | $70,337 | $70,135 | $70,562 | $78,585 | $62,048 | $87,180 | $56,335 | $69,878 | *n/a* |
| **Low Carbon** — 20-yr | $81,685 | $81,637 | $81,739 | $84,651 | $79,573 | $88,718 | $78,043 | $81,675 | *n/a* |
| **Obsidian (Pref.)** — 24-yr | $81,488 | $81,291 | $81,715 | $93,613 | $72,680 | **$98,551** | $66,039 | $81,021 | **$76,894** |
| **Ward (Alt.)** — 24-yr | $81,008 | $80,814 | $81,235 | $93,071 | $72,261 | $98,876 | $65,916 | $80,177 | *n/a* |
| **Wildhorse** — 24-yr | **$80,228** | **$80,028** | **$80,460** | **$92,424** | **$71,383** | $99,073 | **$65,028** | **$79,739** | *n/a* |
| **No Open Pos.** — 24-yr | $86,669 | $86,467 | $86,892 | $95,748 | $77,775 | $104,442 | $71,758 | $86,206 | *n/a* |
| **Low Carbon** — 24-yr | $96,577 | $96,529 | $96,631 | $100,121 | $94,047 | $104,328 | $92,262 | $96,552 | *n/a* |

*(Table cells round exact `ECON-7` `$000s` to the nearest `$M`, matching `EA-48`/`EA-49` — e.g. `No Open Pos.` 20-yr `Low Load` `$56,335,453k → $56,335M`, `Wildhorse` 24-yr `Base` `$80,227,518k → $80,228M`, `Low Carbon` 24-yr `Base` `$96,577,481k → $96,577M`. Initial 5 cases in `Vol 9 Fig EA-25/EA-26`, pp. 372–373: `Obsidian` ranks **#4/5** on 5-yr Total PWRR and **#5/5 (last)** on 10-, 20-, and 24-yr Total PWRR — `+$1,210M` 20-yr and `+$1,260M` 24-yr vs `Wildhorse` [`$1,261M` rounded in EA-26]. Across the 5 alternative plans, `Obsidian` beats `Wildhorse` and `Ward` **only in `High Load`**, where its 720 MW 10-hr BESS placeholder trims unserved energy.)*

---

## 2. Four Decisive Quantitative Findings

1. **Data centers drive `64%` of 2046 sales and `+148%` of total PWRR (`Vol 6`, p. 9; `Vol 9 Fig EA-57`, p. 438):**
   - NV Energy reports **`~22 GW` of data-center inquiries** and **`~6 GW` of signed Rule 9 agreements** (`~84%` large-load), pushing data-center share from **`5%` of total sales today** (`3%` NPC, `10%` SPPC) to **`64%` by 2046** (`42%` NPC, **`82%` SPPC**). Peak-load CAGRs (2027–46) drop from `2.6%` NPC / `5.6%` SPPC to `1.7%` NPC / `1.3%` SPPC without these loads (`Base Minus`).
   - Removing data-center loads (`Base Minus` vs `Obsidian`, `Fig EA-57`):
     - **10-yr (2027–36):** `$14,811M` vs `$31,761M` → data centers add **`+$16,950M` (`+114.4%`, `2.14×`)**, Capital **`38.7×`** (`$99M → $3,832M`).
     - **20-yr (2027–46):** `$26,879M` vs `$66,775M` → data centers add **`+$39,896M` (`+148.4%`, `2.48×`)**, Capital **`7.63×`** (`$1,516M → $11,563M`).
     - **24-yr (2027–50):** `$32,696M` vs `$81,488M` → data centers add **`+$48,792M` (`+149.2%`, `2.49×`)**, Capital **`4.77×`** (`$3,118M → $14,874M`).
   - **Post-coal CO₂ surge (`Vol 9 Fig EA-40`, p. 392 / PDF p. 153):** Despite transitioning Valmy off coal, `Obsidian` emissions **rise past Nevada's 2025 goal (`14.4 M short tons`, `−28%` vs 2005's `20.0 M short tons`) in 2029**, peak near **`~19.5 M short tons` (~`17.7 Mt` metric) in 2040**, stay above the 2025 target for **14 years (2030–2043)**, and miss the 2030 `−45%` line (`11.0 M short tons`) until **2046**.

2. **Social Cost of Carbon covers `91.1%` of `Low Carbon`'s net premium at `3% Avg` — and flips the ranking at `2.5%`, `3% 95th`, or `High Fuel` (`Vol 31 ECON-9`, Tables 9, 15–16, B-8, G-1–G-3):**
   - `Table B-8` integer-rounded 2027–2050 CO₂ sums (metric tons): `Obsidian` **`306 Mt`** (`284 Mt` 2027–46), `Ward` `305 Mt`, `Wildhorse` `306 Mt`, `No Open` `308 Mt`, **`Low Carbon` `89 Mt` (`74 Mt` 2027–46)** — cutting **`~217 Mt` metric (`~239.2 M short tons`)** at **`$69.54/metric tCO₂`** (`$63.08/short t`) raw vs `Obsidian` (`$75.35/metric t` vs `Wildhorse`).
   - Reconciling `Table G-2` against `sum(Table B-8 × Table G-1)` matches within `−1.45%` to `−0.28%` uniformly across all four IWG series (consistent with NERA computing `Table G-2` from unrounded annual CO₂ before rounding `Table B-8` to integers; `Table G-1`'s note mentions only inflation conversion to `2027$`, though its declining trajectory `$71.16→$52.12` at `3% Avg` confirms discounting to 2027 at each IWG rate).
   - **2027–2050 full private + external comparison (`Low Carbon` vs `Obsidian`, `2027$M`):** private PWRR `+$15,089.1M`, less conventional/toxic air damages (`−$167.32M`, `Table 9`), less external water (`−$17.46M` from `Table 15` [`−$17.47M` printed in `Table 16` due to independent rounding]) = **`+$14,904.3M` net pre-SCC**.
     - **IWG `5% Avg`:** `dSCC = −$3,617M` (`24.3%`) → Net `+$11,287.3M`.
     - **IWG `3% Avg` (PUCN headline):** `dSCC = −$13,577M` (**`91.1%`**) → Net `+$1,327.3M` *(note NERA's caveat that IWG 3% global damages use a lower discount rate than NV Energy's private 7.48%/7.38% WACC)*.
     - **IWG `2.5% Avg`:** `dSCC = −$20,447M` (`137.2%`) → Net **`−$5,542.7M`**.
     - **IWG `3% 95th`:** `dSCC = −$41,464M` (`278.2%`) → Net **`−$26,559.7M`**.
   - **Under `High Fuel` (`BLHFMC`, 24-yr):** `Low Carbon − Obsidian` private PWRR shrinks **56.9%** to **`+$6,508.2M`**, yielding net **`−$7,068.8M`** even at `3% Avg` SCC. *(Caveat: NV Energy models `Low Carbon` as "nonviable" using unbounded third-party renewable PPA placeholders starting in 2027, pushing capital into PLEXOS production costs rather than rate base.)*

3. **Unhedged fuel exposure (`1.38:1`) and zero-carbon-price paradox:**
   - NV Energy requests approval to ***"acquire no natural gas hedges"*** (`Vol 6`, p. 37 / PDF p. 39), leaving `Obsidian` exposed to **`+$11,299.3M` (20-yr) / `+$12,124.4M` (24-yr)** upside `High Fuel` risk vs `−$8,206.9M / −$8,808.3M` downside (**`1.38:1` skew**; `Wildhorse`: `+$11,426.7M / +$12,196.3M`, `1.38:1`). By contrast, `Low Carbon` cuts upside fuel risk **74% (20-yr: `+$2,965.9M`) / 71% (24-yr: `+$3,543.5M`)** and narrows load-growth swing **63%** (`$12.07B` vs `$32.51B`).
   - **Non-internalized CO₂ policy (`Vol 9`, p. 414):** Because NERA's carbon-policy cases *"do not result in internalization of any environmental costs related to CO₂ emissions as private costs,"* **`High CO₂` (`BLBFHC`) is actually `−$195M` to `−$202M` (20-yr) / `−$194M` to `−$202M` (24-yr) *cheaper* than `Base`** for all four fossil-active plans (`−$48M` / `−$49M` for `Low Carbon`) — the opposite of a carbon-price stress test.

4. **Asymmetric post-modeling cost updates & off-system sales:**
   - **Post-modeling Aeroderivative vs. Frame CT divergence (`Vol 9`, p. 433 / PDF p. 194):** NV Energy discloses that **Aeroderivative CT** costs (heavily favored in `Obsidian`: `802 MW` vs `401 MW` in `Wildhorse`) **increased in two steps *after* economic modeling** (exact unit prices redacted), whereas **Frame CT** costs at Fort Churchill **decreased** relative to the remote Valmy EPC basis used in modeling — meaning the true cost gap favoring `Wildhorse` over `Obsidian` is **larger** than the modeled `+$1,210M` (20-yr) / `+$1,260M` (24-yr).
   - **One-sided off-system sales (`Fig EA-48/49`):** Off-system sales (`BLBFMC Sales`) were modeled **only for `Obsidian`**, cutting PWRR by **`−$3,772.7M` (20-yr)** and **`−$4,594.3M` (24-yr)**; `Ward`, `Wildhorse`, `No Open Position`, and `Low Carbon` (which has large surplus solar) show `n/a`.
   - **Removing GHG emissions standards (`Fig EA-50/51`, pp. 407–408):** Saves `−$457M` (`Obsidian`), `−$488M` (`Wildhorse`), and **`−$752M` / `−$831M` (`Ward`, 20-yr/24-yr — nearly twice `Obsidian`'s savings)** while visually lifting `Wildhorse` CO₂ by roughly `+0.9 M short tons` (`~+4.6%`) at the 2040 peak in `Fig EA-50` (`p. 407 / PDF p. 168`; no numeric CO₂ table is published for the no-GHG sensitivity).

---

## 3. Verified Filing Defects & Self-Disclosed Errors

1. **Inaccurate capital-cost ranking claim in `Vol 8` (pp. 3–4 / PDF pp. 7–8):** States *"(excluding the nonviable Low Carbon Plan), Obsidian has the lowest capital cost PWRR."* That holds only for 5-yr (`$513M`) and 10-yr (`$3,832M`); at **20-yr (`$11,563M` vs `Wildhorse $11,552M`, #2)** and **24-yr (`$14,874M` vs `Wildhorse $14,684M`, #3)**, `Wildhorse` has **lower capital PWRR** as well as lower production and total PWRR (`Fig EA-25/EA-26`).
2. **Self-disclosed `MINOR L&R TABLE ERROR` (`Vol 9`, p. 442 / PDF p. 203):** `90 MW` of OATT reserves were inadvertently swapped between NPC and SPPC (`$1.2–$1.8M/yr` misallocation across companies in `Base Minus`/select years; `$0` system-level impact).
3. **Labeling & text defects:** `Vol 31 ECON-9` PDF p. 81 (`Table 12` prose) refers to *"the other **three** plans"* when **four** other plans are shown; `Vol 9 Fig NERA-6` (p. 415 / PDF p. 176) misspells **`"OBISDIAN PLAN"`**; `Vol 6` p. 44 / PDF p. 46 prints **`"Fourt Churchill"`**; `Vol 1` PDF p. 1 cover prints **`"NV ENERY"`** and PDF p. 14 prints **`"VOLUME 23 OF 29"`** (of 41).

---

## 4. Remaining Uncertainties & Key Questions for PUCN Final Order

- **Confidential unit costs & re-runs:** Updated OEM Aeroderivative CT vs Fort Churchill Frame CT costs, gas pipeline expansion costs, and `ECON-6` capital tables are redacted in the public volumes; PUCN evaluation of `Wildhorse` vs `Obsidian` with **updated thermal prices** and **symmetric off-system sales modeling** (including `Low Carbon`) is needed to verify least-cost ranking.
- **LLESA / Rule 9 stranded-asset protection:** Although `Vol 6` promises data centers will pay incremental costs, **data centers drive `64%` of 2046 sales and `+$39.9B`–`+$48.8B` PWRR** (`Base Minus`). Binding exit fees, collateral, and minimum-bill durability remain central to `Docket No. 26-05007`.
- **Internalized CO₂ price & gas-hedging sensitivity:** Evaluating `Obsidian`, `Wildhorse`, and a *feasible* (2031+ build-constrained) lower-carbon portfolio with an **explicit internalized CO₂ price** and **unrounded annual CO₂ tables** (replacing integer-rounded `Table B-8`) would remove the current non-internalized policy paradox and rounding error.
