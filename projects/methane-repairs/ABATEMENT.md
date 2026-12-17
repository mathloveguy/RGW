# Coal VAM Intensity, Landfill GHGRP Engineering Audit, and Global Super-Emitter Concentration

**P2 · Multi-Sector Abatement Engineering & Regulatory Audit.** Extending [`RECORDS.md`](RECORDS.md), this note quantifies two operational abatement bottlenecks using public U.S. regulatory filings, EPA engineering cost models, and Carbon Mapper's global Tanager-1 catalog (`19,918` plumes; `4,271` U.S.; reproduced by [`abatement.py`](abatement.py)):

1. **U.S. Underground Coal Intensity vs. EU 2027/2031 Thresholds & VAM RTO Costs.** Across `53/58` state-verified MSHA-linked EPA GHGRP RY2023 Subpart FF mines (`89.8%` of Subpart FF CH₄; production-weighted **`7.34 t CH₄/kt`** metric coal), **`28/53` mines (`27` with zero VAM oxidation)** exceed Regulation (EU) 2024/1787's 2027 **`5 t/kt`** limit (`787 kt CH₄/yr` = **`23.46 MtCO₂e/yr`** at IPCC AR6 fossil GWP₁₀₀ = `29.8`, **`64.95 MtCO₂e/yr`** at GWP₂₀ = `82.5`), and **`39/53` (`38` zero-VAM)** exceed the 2031 **`3 t/kt`** limit (`27.73 MtCO₂e₁₀₀` / `76.78 MtCO₂e₂₀`). Satellite-observed 2024–2026 Tanager fluxes (`n = 22` producing Subpart FF mines) independently confirm **`15–16/22`** above `5 t/kt` and **`20/22`** above `3 t/kt` (`86.4%` agreement at `3 t/kt`; `93.8%` on `≥2`-pass mines). Per EPA CMOP's Financial Cash Flow Model v3.1, standalone VAM regenerative thermal oxidation (RTO) at `0.3%–0.7%` CH₄ costs **`$5.22–$12.31/tCO₂e`** net at AR6 GWP₁₀₀ (**`$1.76–$4.12/tCO₂e`** at GWP₂₀; 12% real discount rate), remaining **`$7.05–$16.62/tCO₂e`** (`$2.38–$5.57` GWP₂₀) even after a +35% 2025–2026 cost-inflation stress test.
2. **Why 89.7% LFG-Equipped Landfills Still Super-Emit (40 CFR Part 98 Subpart HH Audit).** Even after exact 1-to-1 matching on modeled CH₄ generation (`G_mod`, `±10%` caliper, `n = 139` clear-imaged pairs) so waste area (`p = 0.85` MWU / `0.65` Wilcoxon), gas-well density (`2.40` vs. `2.37` wells/ha, `p = 0.91 / 0.96`), and metered capture-to-generation (`53.2%` vs. `52.2%`, `p = 0.95 / 0.76`) are identical, satellite-detected LFG-equipped landfills remain overwhelmingly **open** (`99.3%` vs. `87.1%`, Fisher $p = 4.5\times 10^{-5}$, McNemar $p = 7.6\times 10^{-5}$) with lower cover-weighted collection efficiency (`76.1%` vs. `78.7%`, MWU $p = 0.021$, Wilcoxon $p = 0.0097$). Simultaneously, **`72.2%` (`610/845`)** of LFG-equipped Subpart HH landfills elect recovery-back-calculated **Equation HH-8** under 40 CFR § 98.346(i)(13); **`468`** voluntary (`R < G_mod`) reporters cut reported CH₄ **`3.95×`** below EPA's forward waste-decay **Equation HH-6** (`0.87` vs. `3.45 Mt CH₄/yr`, erasing `69.6 MtCO₂e₁₀₀` / `205.4 MtCO₂e₂₀` at AR6 non-fossil GWPs `27.0 / 79.7`). On `88` scored LFG-equipped landfills, Tanager satellite flux is **`1.31–1.58×` reported GHGRP** (`0.78–0.94×` of Equation HH-6; **`2.27–3.00×`** when assumed `CE ≥ 85%`), implying a **`−10.1` to `−15.4 pp`** median Table HH-3 `CE` shortfall across `OX = 0.0`, `0.10`, and exact facility-claimed `OX` (`50%` claim `0.25`). Simulating EPA's RY2025 10 pp Table HH-3 cut (89 FR 31941) closes only **`20.7%–22.4%`** of the national HH-6 gap and leaves satellite flux **`1.20×–2.02×`** above capped RY2025 across all three `CE` bins.
3. **Extreme Facility-Scale Concentration.** Aggregating all `19,918` global Tanager plumes hierarchically from `150 m` point sources to facility scale (`15 km` coal, `2 km` landfill, `500 m` O&G), just **`109–121` facilities worldwide** (`2.0–2.3%` of `5,314`) drive **50%** of all recurring post-`d0` flux (`75–87` coal mines and landfills vs. `34` O&G sites). In the U.S. (`4,271` plumes), just **`41–46` facilities** (`23–26` landfills, `12` coal mines, `6–8` O&G sites) drive **50%** of recurring flux, and **`10–11`** drive **25%**.

*This is an AI-assisted empirical analysis of public satellite and regulatory catalogs without independent remote-sensing re-retrieval, field inspection, or expert review. Calculations quantify reported inventories, observed fluxes, and engineering cost benchmarks; they do not establish operator adoption, verified repairs, or avoided methane emissions.*

---

## 1. U.S. Underground Coal Methane Intensity vs. Regulation (EU) 2024/1787

### Statutory Benchmark & Exact Unit Conversion

[Regulation (EU) 2024/1787](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:L_202401787) (EU Methane Regulation) sets three progressive coal-mine mandates:
- **Article 22(1):** Prohibits venting from **drainage stations** and flaring below `99%` destruction efficiency from **1 January 2025**.
- **Article 22(2):** Prohibits venting through **ventilation shafts** in underground coal mines (other than coking coal mines) emitting **`> 5 t CH₄/kt`** coal mined from **1 January 2027**, tightening to **`> 3 t CH₄/kt`** from **1 January 2031**.
- **Article 22(3) & Article 29:** Directs a delegated act for **coking coal mines** by **5 August 2027**, and requires EU coal/oil/gas **importers** to report producer methane intensity from **5 August 2028** and comply with maximum intensity limits on new/renewed supply contracts after **5 August 2030**.

To evaluate U.S. mines on exact metric units (`t CH₄ / kt metric coal`), MSHA quarterly coal production (`MinesProdQuarterly.zip`, reported in U.S. short tons on Form 7000-2) is converted using `1 short ton = 0.90718474 metric tonnes` (`kt = short_tons × 0.90718474 / 1000`). Pure Subpart FF CH₄ (`ef_ff_2023.json`, `58` mines, **`1,154,765 t CH₄/yr`** = `34.41 MtCO₂e₁₀₀` / `95.27 MtCO₂e₂₀` at IPCC AR6 Table 7.15 fossil `GWP100 = 29.8`, `GWP20 = 82.5`) matches Envirofacts quarterly sums on `58/58` mines (`0` diffs `> 10 t`) and `ghgp_data_2023.xlsx` (`CH₄_CO₂e / 25`) on `57/58` mines (sole diff is a multi-subpart `C,D,FF` reporter).

Parsing multi-MSHA-ID strings (e.g., dual-portal permits separated by `,` or `&`) and enforcing exact state agreement between GHGRP and MSHA `Mines.txt` yields **`53/58` state-verified producing mines** (`1,037,105 t CH₄/yr`, **`89.8%`** of Subpart FF CH₄; `141,245.8 kt` metric coal = `155.70M` short tons; `52/53` match EIA `coalpublic2023.xlsx` within `≤ 5` short tons). Five mines (`117,660 t CH₄`, `10.2%`) are excluded cleanly for non-standard or erroneous IDs (`3` `M`-prefixed permit strings, `1` state-prefix typo, and `1` `2,039 km` cross-state KY→UT reporter mismatch).

### Table 1a. U.S. Underground Coal Intensity vs. EU 2027 (`5 t/kt`) & 2031 (`3 t/kt`) Thresholds

| Dataset & Scope | Mines (`n`) | Weighted / Median (`t/kt`) | `> 5 t/kt` Mines (0-VAM) | `> 5 t/kt` Zero-VAM `MtCO₂e/yr` (`GWP100` / `GWP20`) | `> 3 t/kt` Mines (0-VAM) | `> 3 t/kt` Zero-VAM `MtCO₂e/yr` (`GWP100` / `GWP20`) |
|---|---:|---:|---:|---:|---:|---:|
| **GHGRP RY2023 FF (state-verified MSHA)** | 53 | 7.34 / 5.82 | **28** (27) | **23.46 / 64.95** (`787 kt CH₄`) | **39** (38) | **27.73 / 76.78** (`931 kt CH₄`) |
| ↳ *100%-Thermal states (IL, IN, KY-W, CO, OH)* | 14 | 3.11 / — | 2 (2) | 0.99 / 2.75 | 9 (9) | 4.09 / 11.32 |
| ↳ *Thermal-dominant basins (N-App + IL + Uinta)* | 30 | 6.79 / — | **15** (14) | **16.19 / 44.83** | **23** (22) | **20.05 / 55.50** |
| ↳ *Coking-heavy basins (S-App AL + C-App)* | 23 | 9.67 / — | **13** (13) | **7.27 / 20.12** | **16** (16) | **7.69 / 21.28** |
| **EPA CMOP 2022 VAM-Only (`≤ 15` / `≤ 25 km`, CY2022 prod.)** | 14 / 20 | VAM/FF23 = 0.86 / 0.80 | 11 / **16** (`15` CY23) | 13.48–18.25 / 37.32–50.53\* | 13 / 18 | 14.45–19.22 / 40.02–53.22\* |
| **Tanager Satellite 2024–26 (zero-fill, all prod.)** | 22 | 6.78 / — | **15** (`12` union; `15` CY25) | 16.18 / 44.79\* | **20** (`16` union; `20` CY25) | 19.52 / 54.04\* |
| **Tanager Satellite 2024–26 (imputed, all prod.)** | 22 | 7.12 / — | **16** (`12` union; `16` CY25) | 17.82 / 49.33\* | **20** (`16` union; `20` CY25) | 20.52 / 56.82\* |
| **Tanager Satellite 2024–26 (`≥ 2` clear passes)** | 16 | 6.94–7.23 / — | **11–12** (`8/14` post-`d0`) | 14.88–16.25 / 41.19–44.98\* | **15** (`11/14` post-`d0`) | 17.65–18.38 / 48.86–50.90\* |

*\*CMOP VAM-only and Tanager satellite columns report total VAM or satellite-observed CH₄ across all exceeding mines (including the sole VAM-oxidizing mine in GHGRP/CMOP, whose reported net CH₄ still exceeds `5 t/kt`).*

Key empirical findings:
- **Near-total exceedance without VAM oxidation:** Over half (`28/53`, `52.8%`) of producing Subpart FF mines exceed `5 t/kt`, carrying **`83.8%`** of matched Subpart FF CH₄ (`75.2%` of all 58 mines) on `56.8%` of coal output; **`39/53` (`73.6%`)** exceed `3 t/kt`, carrying **`97.6%`** of matched CH₄ (`87.6%` of all FF). Only **1** active mine operates VAM oxidation.
- **Ventilation air (not just drainage) drives exceedance:** Across the `14` (`≤ 15 km`) to `20` (`≤ 25 km`) producing FF mines matched 1-to-1 to EPA CMOP active mines (all `28` active CMOP records carry `Year = 2022`), 2022 VAM alone equals **`80–86%`** of RY2023 Subpart FF CH₄; against matched **CY2022** MSHA production, **`11/14` (`16/20`)** exceed `5 t/kt` on VAM alone (`13.48–18.25 MtCO₂e₁₀₀`; `11/14` and `15/20` under CY2023 sensitivity) and **`13/14` (`18/20`)** exceed `3 t/kt` (`14.45–19.22 MtCO₂e₁₀₀`).
- **Thermal vs. coking coal distinction (EIA Annual Coal Report Table 8, 2025 disposition):** Because mine-level Form EIA-7A end-use disposition is confidential, mines are grouped by EIA `Coal Supply Region` and EIA Table 8 state metallurgical shares: `IL`, `IN`, `KY-West`, `CO`, and `OH` are **`100.0%` thermal** (`0` metallurgical sales/exports); Northern WV is **`87.9%` thermal** (`12.1%` met) and PA Bituminous is **`78.2%` thermal** (`21.8%` met); whereas `VA` (`90.2%` met), `AL` (`83.7%` met), and Southern `WV` (`66.4%` met) are coking-heavy (`KY-East` is `32.7%` met). Thus **thermal-dominant basins alone** account for **`14` zero-VAM mines `> 5 t/kt` (`16.19 MtCO₂e₁₀₀` / `44.83 MtCO₂e₂₀`)** and **`22` `> 3 t/kt` (`20.05 MtCO₂e₁₀₀` / `55.50 MtCO₂e₂₀`)**, with the 2031 `3 t/kt` tightening hitting 100%-thermal Illinois Basin and Colorado mines hardest (`2 → 9` exceeding mines).
- **Independent 2024–2026 satellite confirmation:** Pairing exact-STAC pass-normalized Tanager flux against annualized `2024 Q4–2026 Q3` (8 quarters = `2.0 yr`) MSHA production across `22` observed producing Subpart FF mines yields **`6.78–7.12 t/kt`** (`0.79–0.83×` GHGRP RY2023), agreeing with GHGRP's `> 5 t/kt` classification on **`16–17/22`** mines and `> 3 t/kt` on **`19/22`** (`15/16 = 93.8%` on `≥ 2`-clear-pass mines). Threshold counts are identical using CY2025 full-year production (`15–16/22` `> 5`, `20/22` `> 3`), and remain `10/17` (`> 5`) and `14/17` (`> 3`) on strictly unbiased post-`d0` passes.

---

## 2. VAM RTO Abatement Cost Benchmark

Two independent primary EPA engineering sources are evaluated and converted transparently to **IPCC AR6 Table 7.15 fossil CH₄** (`GWP100 = 29.8`, `GWP20 = 82.5`):

1. **EPA CMOP U.S. CMM Financial Cash Flow Model v3.1** (`cmm-financial-us-model-v3.1_.xlsm`, `Inputs` & `StandaloneVAM` sheets verified directly from workbook XML): installed CAPEX `$20–25/cfm` (`$22.5` mid) plus `5%` contingency and `5%` soft costs, O&M `$1.00–1.60/cfm-yr` (`$1.30` mid), shaft relocation `$3–5/cfm` (`$4` mid every `10 yr`; low `$0`, high `$5` every `5 yr`), blower power `0.05–0.10 kWh/mcf` (`0.075` mid) at `$70/MWh` (`$50–90/MWh`), `8,000 h/yr`, `10-yr` life, `95%` CH₄ destruction efficiency (`DRE`), net of stoichiometric oxidation CO₂ (`2.75 tCO₂/tCH₄`, leaving `27.05` net GWP₁₀₀ and `79.75` net GWP₂₀) and blower grid electricity CO₂. Table 2 updates CMOP v3.1's `0.59 tCO₂/MWh` default grid factor (`default9`, `[0.40–1.20]`) to recent U.S. grid intensity (`0.37 tCO₂/MWh`); keeping `0.59 tCO₂/MWh` shifts `0.3%–0.7%` GWP₁₀₀ net costs by only `+$0.02–$0.19` (`$5.24–$12.45` nominal; `$7.08–$16.81` at `+35%`). Because CMOP v3.1 inputs reflect ~2015–2019 USD, Table 2 reports both nominal inputs and a **+35% 2025–2026 cost-inflation stress test**.
2. **EPA 2022 State-Level Non-CO₂ Mitigation Report MACC Annex** (`state_level_nonco2_maccs-030822.csv`, methodology in `EPA-430-R-19-012` pp. 2-1, 4-5, 5-8: IPCC AR4 `GWP100 = 25`, `5%` real discount rate, `0%` tax, constant 2015/2017 USD): U.S. 2025 Stand-Alone VAM (`SAV`) technical potential is **`17.09 MtCO₂e_AR4`** (`20.37 MtCO₂e₁₀₀` / `56.38 MtCO₂e₂₀` AR6; `15.77 MtCO₂e_AR4` in 2030) at a volume-weighted average of **`$3.31/tCO₂e_AR4`** (`$1.77` median; `96.4% ≤ $10`, `99.7% ≤ $20`), equal to **`$83/tCH₄`**. Converted to AR6 on a **gross** (`29.8 / 82.5`) basis this equals **`$2.77/tCO₂e`** GWP₁₀₀ (`$3.75` at `+35%`) and **`$1.00/tCO₂e`** GWP₂₀ (`$1.35` at `+35%`); on an apples-to-apples **net-of-oxidation** (`27.05 / 79.75`) basis matching Table 2 it equals **`$3.06/tCO₂e`** GWP₁₀₀ (**`$4.13`** at `+35%`) and **`$1.04/tCO₂e`** GWP₂₀ (**`$1.40`** at `+35%`).

### Table 2. Standalone VAM RTO Levelized Abatement Cost (EPA CMOP v3.1 Formulas, Net of Oxidation & Blower CO₂)

| VAM Concentration (`% CH₄`) | Nominal 12% DR (`$/tCH₄`) | Nominal 12% DR Net `$/tCO₂e` (`GWP100` / `GWP20`) | +35% Inflated 12% DR (`$/tCH₄`) | +35% Inflated 12% DR Net `$/tCO₂e` (`GWP100` / `GWP20`) | +35% Inflated 7% DR Net `$/tCO₂e` (`GWP100` / `GWP20`) |
|---:|---:|---:|---:|---:|---:|
| **0.3%** (lean feasible) | $327 | **$12.31** (8.67–16.98) / **$4.12** (2.92–5.66) | $441 | **$16.62** (11.71–22.92) / **$5.57** (3.94–7.64) | **$14.96** (10.24–21.07) / **$5.01** (3.45–7.03) |
| **0.5%** (typical gassy) | $196 | **$7.33** (5.18–10.08) / **$2.47** (1.75–3.39) | $265 | **$9.90** (6.99–13.61) / **$3.33** (2.36–4.57) | **$8.91** (6.11–12.51) / **$3.00** (2.06–4.20) |
| **0.7%** (high-gassy) | $140 | **$5.22** (3.69–7.17) / **$1.76** (1.25–2.42) | $189 | **$7.05** (4.98–9.68) / **$2.38** (1.68–3.26) | **$6.34** (4.36–8.90) / **$2.14** (1.47–3.00) |
| **0.9%** (very high) | $109 | **$4.05** (2.87–5.56) / **$1.37** (0.97–1.88) | $147 | **$5.47** (3.87–7.51) / **$1.85** (1.31–2.53) | **$4.93** (3.39–6.90) / **$1.66** (1.15–2.33) |

Even under private `12%` hurdle rates and `+35%` capital/operating escalation, VAM RTO at typical `0.5%–0.7%` shafts (`$189–$265/tCH₄`; `$7.05–$9.90/tCO₂e₁₀₀`, `$2.38–$3.33/tCO₂e₂₀`) sits far below the IRA § 60113 Waste Emissions Charge (`$900–$1,500/tCH₄`, which applies only to O&G Subpart W and exempts coal Subpart FF). Because VAM oxidation generates no pipeline-grade gas revenue, deployment requires either direct emission standards (as in EU 2024/1787) or explicit methane pricing/credits.

---

## 3. Why 89.7% LFG-Equipped Landfills Still Super-Emit: EPA GHGRP Subpart HH Audit

### Fleet-Wide 40 CFR § 98.346(i)(13) Equation HH-8 Reporting Gap

Across all `1,125` RY2023 EPA GHGRP Subpart HH landfills, **`845`** report active gas collection systems (`HH_GAS_COLLECTION_SYSTEM_DETLS`). Under [40 CFR § 98.343(c)(3)](https://www.ecfr.gov/current/title-40/chapter-I/subchapter-C/part-98/subpart-HH/section-98.343) and [§ 98.346(i)(13)](https://www.ecfr.gov/current/title-40/chapter-I/subchapter-C/part-98/subpart-HH/section-98.346), every LFG-equipped landfill computes both:
- **Equation HH-6:** Forward first-order waste-decay generation minus metered CH₄ recovery (`G_mod − R`, adjusted for cover oxidation `OX` and destruction efficiency `DE`); and
- **Equation HH-8:** Recovery-back-calculated emissions using Table HH-3's area-weighted assumed collection efficiency `CE` (`HH-7 = [R/(CE·f_rec)]·(1−OX)`; `HH-8 = HH-7 − R(1−OX) + R(1−DE·f_dest)`).

Crucially, § 98.346(i)(13) instructs reporters with `R < G_mod` to *"choose the methane emissions from either Equation HH-6 or Equation HH-8... that best represents the emissions"* (Equation HH-8 is mandatory only when `R ≥ G_mod`). Across RY2023:
- **`610/845` (`72.2%`)** report Equation HH-8 (`217` report HH-6; `15` match both within `max(10 t, 3%)`; `3` multi-subpart). Among `781` discretionary reporters (`R < G_mod`, `|HH-6 − HH-8| > tol`), **`494/781` (`63.3%`)** select the **smaller** equation.
- Exactly **`468`** voluntary HH-8 reporters (`R < G_mod`, `HH-8 < HH-6`; only `44` are mandatory) report **`872,467 t CH₄/yr`** under HH-8 instead of **`3,449,994 t CH₄/yr`** under EPA's own Equation HH-6 — a **`3.95×` paper reduction (`2,577,526 t CH₄/yr` = `69.6 MtCO₂e₁₀₀` / `205.4 MtCO₂e₂₀` at AR6 non-fossil GWPs `27.0 / 79.7`)**.
- **Simulating EPA's April 25, 2024 Subpart HH Final Rule ([89 FR 31941](https://www.ecfr.gov/current/title-40/chapter-I/subchapter-C/part-98/subpart-HH), effective RY2025):** EPA reduced Table HH-3 defaults by `10 pp` (`60%/75%/95%` → `50%/65%/85%` for daily/intermediate/final cover). By exact algebraic cancellation of `OX`, `f_rec`, `DE`, and `f_dest` in Equations HH-7 and HH-8, `ΔHH-8 = HH-7 × (CE_old/CE_new − 1)` (exact when uncollected area `A2 = 0`; upper bound when `A2 > 0`). Even at this upper bound, voluntary HH-8 rises from `872 kt` to `1,451 kt/yr` uncapped (`1.66×`, closing **`22.4%`** of the HH-6 gap) and `1,405 kt/yr` if discretionary reporters cap at `min(HH-6, HH-8_new)` (`1.61×`, closing **`20.7%`**).

### Size-Matched & Clear-Sky Imaging-Controlled Comparison

Using nearest-landfill matching (`≤ 2 km`), `197/845` (`23.3%`) LFG-equipped Subpart HH landfills are detected by Tanager (`≤ 2026-11-11`), with **`85.2%` (`75/88`)** unique facility-level persistence across scored later passes. To avoid conflating unimaged sites with imaged quiet sites, non-detected LFG-equipped landfills (`n = 648`) are filtered to those covered by at least one clear CONUS Tanager scene (`< 25%` cloud, `1,185` scenes in `cm_conus_scenes_annotated.json`, yielding `270/648` clear-imaged controls; noting axis-aligned scene-bbox approximation).

### Table 3a. Engineering Covariates: Detected vs. Clear-Imaged Non-Detected LFG-Equipped Landfills

| Cohort Comparison (`n_det` vs. `n_ctrl`) | Open (`%`) | Assumed `CE` (`%`) | Modeled `G_mod` (`t/yr`) | Reported GHGRP (`t/yr`) | Waste Area (`ha`) | Well Density (`wells/ha`) | Realized `R/G_mod` (`%`) | Leachate Recirc. (`%`) | Reports HH-8 (`%`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **All clear-imaged** (`197` vs. `270`) | **99.5** vs. 70.0 ($p=1.1\times 10^{-20}$) | **76.4** vs. 79.2 ($p=0.0020$) | 18,496 vs. 9,033 ($p=2.4\times 10^{-23}$) | 3,296 vs. 1,585 ($p=4.3\times 10^{-16}$) | 65.8 vs. 44.2 ($p=1.2\times 10^{-11}$) | 2.45 vs. 2.10 ($p=0.0007$) | 53.4 vs. 48.3 ($p=0.022$) | 18.3 vs. 16.7 ($p=0.71$) | 79.7 vs. 71.9 ($p=0.065$) |
| **Large `WIP ≥ 10M t`** (`135` vs. `123`) | **100.0** vs. 75.6 ($p=2.7\times 10^{-11}$) | **76.8** vs. 80.3 ($p=0.0016$) | 26,052 vs. 16,204 ($p=2.5\times 10^{-9}$) | 4,079 vs. 2,132 ($p=8.0\times 10^{-11}$) | 76.1 vs. 64.2 ($p=0.0008$) | 2.68 vs. 2.38 ($p=0.038$) | 56.4 vs. 52.2 ($p=0.37$) | 19.3 vs. 17.9 ($p=0.87$) | 83.0 vs. 85.4 ($p=0.61$) |
| **Large `G_mod ≥ 15 kt`** (`127` vs. `73`) | **100.0** vs. 89.0 ($p=0.00024$) | **76.6** vs. 80.2 ($p=0.0078$) | 27,066 vs. 22,382 ($p=0.042$) | 4,172 vs. 2,514 ($p=5.8\times 10^{-5}$) | 77.5 vs. 76.5 ($p=0.56$) | 2.70 vs. 2.77 ($p=0.55$) | 52.8 vs. 52.1 ($p=0.85$) | 19.7 vs. 19.2 ($p=1.00$) | 85.0 vs. 86.3 ($p=1.00$) |
| **Exact 1-to-1 `G_mod` (`±10%`)** (`139` vs. `139`)\* | **99.3** vs. 87.1 ($p=4.5\times 10^{-5}$) | **76.1** vs. 78.7 ($p=0.021$) | 16,673 vs. 15,206 ($p=0.45$) | **2,873** vs. 2,222 ($p=0.013$) | 58.0 vs. 56.1 ($p=0.85$) | 2.40 vs. 2.37 ($p=0.91$) | 53.2 vs. 52.2 ($p=0.95$) | 18.0 vs. 17.3 ($p=1.00$) | 77.7 vs. 79.1 ($p=0.88$) |

*\*Paired tests on the `n = 139` 1-to-1 matched pairs confirm and tighten the unpaired Fisher/MWU results: exact **McNemar** `is_open` $p = 7.6\times 10^{-5}$ (`leachate` $p = 1.00$, `reports_HH8` $p = 0.88$, `has_lfg_energy` $p = 0.54$, `has_clay_cover` $p = 0.060$); **Wilcoxon signed-rank** `est_CE` $p = 0.0097$, `ch4_rep` $p = 0.0049$ (vs. `area_ha` $p = 0.65$, `wells/ha` $p = 0.96$, `R/G_mod` $p = 0.76$; within the `±10%` caliper, detected sites still sit slightly above controls in paired `G_mod` rank). Cover-soil records (`HH_COVER_TYPE_DETAILS`, `1,584` RY2023 rows; `surface_area` is 100% null in public Envirofacts) show slightly higher clay-cover presence (`66.9%` vs. `55.4%`, Fisher $p = 0.065$) and no deficit in operational LFG energy plants (`66.2%` vs. `61.9%`, $p = 0.53$).*

**Physical diagnosis:** Super-emitting LFG-equipped landfills do **not** lack gas wells (`2.40` vs. `2.37` wells/ha), LFG energy projects (`66.2%` vs. `61.9%`), or leachate controls (`18.0%` vs. `17.3%`). Even with identical modeled gas generation and footprint, they are almost universally **open** (`99.3–100.0%` vs. `75.6–87.1%`) with **lower cover-weighted `CE`** (`76.1%` vs. `78.7%`): closed final-capped landfills rarely emit satellite-detectable plumes, whereas open working faces and intermediate-cover cells vent continuously around active LFG wellfields.

### Table 3b. Satellite vs. GHGRP Exceedance & Table HH-3 `CE` Shortfall (`n = 88` Scored LFG-Equipped Landfills)

| Assumed Table HH-3 `CE` Bin | `n` | Sat / Reported GHGRP (0-fill / imp.) | Sat Post-`d0` / Rep (imp.) | Sat (imp.) / RY2025 Sim (`cap` / `uncap`)\* | Median Imp. Sat/Rep (`> 2×`) | Assumed `CE` (med) | Sat-Implied `CE` (`OX=0.0` / `0.10` / claimed `OX`)\*\* |
|---|---:|---:|---:|---:|---:|---:|---|
| **`CE < 75%`** | 32 | 1.34× / **1.52×** | 1.51× | **1.20×** / 1.09× | 1.54× (`13/32`) | 68.0% | 57.5% / **54.9%** / 53.4% (`57.5%` post-`d0`) |
| **`75% ≤ CE < 85%`** | 48 | 1.14× / **1.40×** | 1.39× | **1.29×** / 0.98× | 1.75× (`23/48`) | 79.5% | 71.2% / **69.0%** / 66.0% (`74.3%` post-`d0`) |
| **`CE ≥ 85%`** | 8 | **2.27×** / **3.00×** | **2.95×** | **2.02×** / 1.81× | **2.71×** (`5/8`) | 86.2% | 73.8% / **71.7%** / 69.3% (`71.4%` post-`d0`) |
| **All Scored LFG HH** (`69` HH-8) | **88** | **1.31×** / **1.58×** | **1.56×** | **1.33×** / 1.10× | — | **76.9%** | 66.8% / **64.5%** / **61.5%** (`66.9%` post-`d0`; `73.5%` 0-fill) |

*\*Across all 88 scored landfills: Reported GHGRP = `481,731 t/yr` (Eq. HH-8 sum = `386,940`), unreported Eq. HH-6 = `809,088 t/yr`, simulated RY2025 = `571,101 t/yr` capped (`min(HH-6, HH-8_new)` for discretionary reporters) and `692,790 t/yr` uncapped. Sat all-clear = `631,406 t/yr` zero-fill (`0.78×` HH-6; `1.11×` RY25-cap / `0.91×` uncap) and `759,538 t/yr` imputed (`0.94×` HH-6; `1.33×` cap / `1.10×` uncap); unbiased post-`d0` = `608,600` (`1.26×` rep) and `751,245 t/yr` (`1.56×` rep, `0.93×` HH-6).*
*\*\*Exact facility-claimed `OX = 1 − HH-5 / G_mod` splits exactly `44/88` (`50.0%`) at `OX = 0.10` and `44/88` (`50.0%`) at `OX = 0.25` (median `0.18`). `OX = 0.0` bounds active working-face plumes (`−10.1 pp` overall shortfall); `OX = 0.10` gives `−12.4 pp`; facility-claimed `OX` gives `−15.4 pp`.*

Because the shortfall spans **all three** `CE` bins (`−10.1` to `−15.4 pp` across `OX` assumptions, with Tanager's ~100–200 kg/h detection threshold making satellite flux a lower bound on total fugitive CH₄), the overall rank correlation across all `88` sites is weak ($\rho = +0.111$, $p = 0.30$ imputed; $\rho = +0.007$ zero-fill), while the ratio surges non-linearly to **`2.27–3.00×`** at `CE ≥ 85%` as `(1/CE − 1)` compresses Equation HH-8 hyperbolically. Critically, Tanager's plume-only observations already recover **`93–94%` of EPA's own un-reported Equation HH-6** (imputed; `75–78%` zero-fill), and exceed **capped** RY2025 simulated GHGRP in **every single `CE` bin** (`1.20×`, `1.29×`, and **`2.02×`**; **`1.33×`** overall, `1.11×` zero-fill) because discretionary reporters under § 98.346(i)(13) can switch back to Equation HH-6 once `HH-8_new` surpasses `HH-6`.

---

## 4. Global & U.S. Persistent Facility/Cluster Concentration (`19,918` Plumes)

To prevent multi-shaft coal mines and multi-cell landfills from fragmenting across individual hotspots while avoiding same-day duplicate plume double-counting, all `19,918` global Tanager CH₄ plumes (`4,271` U.S.) are clustered in two stages: (1) `150 m` point sources taking daily `max` rate, and (2) facility-scale clusters (`15 km` Coal `1B1a`, `2 km` Landfills `6A`, `500 m` O&G `1B2`) summing distinct `150 m` point sources per day.

### Table 4a. Concentration of Recurring (`post-d0` & `≥ 2 d`) Super-Emitter CH₄ Flux

| Scope & Scale (Imputation) | All / Recurring Clusters | Cumulative `post-d0` Plume-Day Flux (`t/h`)\* | `N` for `25%` / `50%` / `75%` / `90%` (`post-d0`) | `N` for `25%` / `50%` / `75%` (`≥ 2 d`) | `Coal + LF` Share (`post-d0`) | Top-`50%` Cluster Mix (`Coal` / `LF` / `O&G`) |
|---|---:|---:|---:|---:|---:|---|
| **Global · `150 m` (zero-fill)** | 8,962 / 3,142 | 10,956.1 | 79 / **314** / 845 / 1,564 | 111 / 430 / 1,101 | 57.3% (`32.3%` + `25.0%`) | 140 / 63 / 110 (+1 Other) |
| **Global · `150 m` (imputed)** | 8,962 / 3,595 | 12,934.8 | 100 / **379** / 1,008 / 1,857 | 137 / 510 / 1,297 | 59.5% (`32.1%` + `27.4%`) | 171 / 79 / 128 (+1 Other) |
| **Global · Facility (zero-fill)** | 5,314 / 2,054 | 13,705.6 | **29** / **109** / **359** / 782 | 34 / 139 / 463 | **61.5%** (`31.3%` + `30.2%`) | **45** / **30** / 34 (`68.8%` Coal+LF) |
| **Global · Facility (imputed)** | 5,314 / 2,220 | 16,362.3 | **31** / **121** / **396** / 859 | 37 / 152 / 505 | **63.7%** (`31.0%` + `32.6%`) | **47** / **40** / 34 (`71.9%` Coal+LF) |
| **U.S. · `150 m` (zero-fill)** | 2,631 / 634 | 1,144.4 | 24 / **82** / 199 / 350 | 34 / 111 / 259 | 58.3% (`29.7%` + `28.6%`) | 29 / 19 / 31 (+3 Other/1A1) |
| **U.S. · `150 m` (imputed)** | 2,631 / 738 | 1,384.9 | 29 / **98** / 240 / 428 | 40 / 132 / 310 | 58.5% (`28.4%` + `30.1%`) | 33 / 31 / 32 (+2 Other/1A1) |
| **U.S. · Facility (zero-fill)** | 1,907 / 534 | 1,570.7 | **10** / **41** / **126** / 250 | 14 / 60 / 170 | **62.9%** (`26.5%` + `36.4%`) | **12** / **23** / 6 (`85.4%` Coal+LF) |
| **U.S. · Facility (imputed)** | 1,907 / 593 | 1,927.0 | **11** / **46** / **138** / 278 | 15 / 65 / 185 | **63.6%** (`24.8%` + `38.8%`) | **12** / **26** / 8 (`82.6%` Coal+LF) |

* \*Cumulative `post-d0` plume-day flux sums daily plume rates (`t/h`) across all detection days strictly after each cluster's first detection `d0` (not an instantaneous emission rate). Facility-scale totals (`13,705.6 t/h` global) exceed `150 m` totals (`10,956.1 t/h`) because merging multi-vent/multi-cell `150 m` point sources into one facility converts later-discovered vents/cells (`d > d0_facility`) from excluded `d0` events into recurring `post-d0` detections.*

Per-sector facility-scale concentration (zero-fill `post-d0`):
- **Global Coal (`1B1a`, `204` complexes, `144` recurring):** `6` drive `25%`, **`17`** drive `50%`, `36` drive `75%`. **U.S. Coal (`28` complexes, `19` recurring):** **`2`** drive `25%`, **`4`** drive `50%`, **`7`** drive `75%`.
- **Global Landfills (`6A`, `936` facilities, `631` recurring):** `19` drive `25%`, **`66`** drive `50%`, `168` drive `75%`. **U.S. Landfills (`262` facilities, `149` recurring):** **`8`** drive `25%`, **`22`** drive `50%`, **`49`** drive `75%`.
- **Global O&G (`1B2`, `3,854` clusters, `1,213` recurring):** `14` drive `25%`, **`65`** drive `50%`, `228` drive `75%`. **U.S. O&G (`1,525` clusters, `343` recurring):** `12` drive `25%`, `44` drive `50%`, `110` drive `75%`.

### Table 4b. Top 10 Countries in Global Facility-Scale Recurring Flux (`post-d0`, Zero-Fill)

| Country | Global Share (`%`) | Count in Global Top-50% (`n = 109`) | Dominant Sector Mix (`post-d0`) |
|---|---:|---:|---|
| Turkmenistan | **21.1%** | 25 | `1B2` O&G (`100%`) |
| China | **20.3%** | 24 | `1B1a` Coal (`95%`), `1B2` (`3%`), `6A` (`2%`) |
| United States | **11.5%** | 8 | `6A` Landfills (`36%`), `1B2` O&G (`35%`), `1B1a` Coal (`26%`) |
| Russia | **5.8%** | 10 | `1B1a` Coal (`78%`), `1B2` O&G (`18%`), `6A` (`3%`) |
| India | **4.4%** | 4 | `6A` Landfills (`72%`), `1B2` O&G (`26%`) |
| Brazil | **3.4%** | 2 | `6A` Landfills (`95%`) |
| Mexico | **3.2%** | 4 | `6A` Landfills (`67%`), `1B2` O&G (`32%`) |
| Venezuela | **2.5%** | 1 | `1B2` O&G (`96%`), `6A` (`4%`) |
| Australia | **2.3%** | 4 | `1B1a` Coal (`84%`), `1B2` (`8%`), `6A` (`6%`) |
| Argentina | **2.2%** | 2 | `6A` Landfills (`88%`), `1B2` (`12%`) |

*Note: Global and country shares reflect Tanager-1's opportunistic tasking footprint (`2024-09-19` to `2026-11-16`), not an unbiased global pass-normalized inventory; countries with denser Tanager revisit cadence accumulate more post-`d0` detections.*

---

## 5. Sources, Reproduction & Limitations

### Public Sources (Accessed 17 December 2026)
- **Regulation (EU) 2024/1787** (Arts. 22 & 29): [EUR-Lex OJ L 2024/1787](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:L_202401787)
- **U.S. EPA GHGRP RY2023 & Envirofacts:** [Direct Point Emitters ZIP](https://www.epa.gov/system/files/other-files/2024-10/2023_data_summary_spreadsheets.zip); Envirofacts REST API (`FF_SUBPART_LEVEL_INFORMATION`, `FF_EMISSIONS_SUMMARY`, `HH_LANDFILL_INFO`, `HH_GAS_COLLECTION_SYSTEM_DETLS`, `HH_COVER_TYPE_DETAILS` via `https://data.epa.gov/efservice/`)
- **40 CFR Part 98 Subpart HH (incl. 89 FR 31941, Apr. 25, 2024):** [eCFR Title 40 Part 98 Subpart HH](https://www.ecfr.gov/current/title-40/chapter-I/subchapter-C/part-98/subpart-HH)
- **MSHA Mines & Quarterly Coal Production (through 2026 Q3):** [Mines.zip](https://arlweb.msha.gov/OpenGovernmentData/DataSets/Mines.zip), [MinesProdQuarterly.zip](https://arlweb.msha.gov/OpenGovernmentData/DataSets/MinesProdQuarterly.zip)
- **U.S. EIA Coal Production & Metallurgical Disposition:** [`coalpublic2023.xlsx`](https://www.eia.gov/coal/data/public/xls/coalpublic2023.xlsx), [Annual Coal Report Table 8](https://www.eia.gov/coal/annual/xls/table8.xlsx)
- **U.S. EPA CMOP Active Mines & Financial Cash Flow Model v3.1:** [CMOP ArcGIS FeatureServer](https://services.arcgis.com/cJ9YHowT8TU7DUyn/arcgis/rest/services/EPA_CMOP_Coal_Mine_Methane_Projects_and_Opportunities/FeatureServer/0/query), [CMOP U.S. Model v3.1 `.xlsm`](https://www.epa.gov/sites/default/files/2019-02/cmm-financial-us-model-v3.1_.xlsm)
- **U.S. EPA Non-CO₂ Mitigation Report & MACC Annex:** [EPA-430-R-19-012](https://www.epa.gov/sites/default/files/2019-09/documents/nonco2_methodology_report.pdf), [2022 State-Level Data Annex ZIP](https://www.epa.gov/system/files/other-files/2022-03/state_level_nonco2_report_data_annex-030822.zip)
- **U.S. EPA LMOP (Sept. 2024):** [`landfilllmopdata.xlsx`](https://www.epa.gov/system/files/documents/2024-09/landfilllmopdata.xlsx), [`lmopdata.xlsx`](https://www.epa.gov/system/files/documents/2024-09/lmopdata.xlsx)
- **Carbon Mapper Tanager-1 Public Catalog:** Global CH₄ plumes CSV, CONUS annotated scenes, and exact STAC v3 swath polygons (`https://api.carbonmapper.org/api/v1/catalog/` & `/stac/search`)

### Reproduction
```bash
python3 -B projects/methane-repairs/abatement.py --obs-dir <STAC_OBS_DIR> --data-dir <CACHE_DIR> --fetch
```
Outputs aggregate statistics only (zero coordinates, operator names, or individual facility names) and exits `0` in ~10 s from cache.

### Key Limitations & Uncertainties
1. **Unmatched Subpart FF IDs (`5/58`, `10.2%` of FF CH₄):** Excluded from mine-level intensity due to non-MSHA permit strings or reporter typos; their inclusion would raise total exceeding MtCO₂e further.
2. **Confidential EIA-7A mine-level disposition:** Basin-level metallurgical shares from EIA Table 8 separate thermal-dominant from coking-heavy regions cleanly, but individual dual-market mines in Northern Appalachia (e.g., `21.8%` PA met) cannot be split without non-public EIA-7A records.
3. **VAM cost inflation & site-specific ductwork:** Both CMOP v3.1 and EPA's MACC use pre-2020 capital/O&M bases; `+35%` stress-tested figures bound recent industrial cost inflation, but mines with low `< 0.25%` VAM concentrations or rapid longwall shaft moves face higher site-specific costs.
4. **Landfill detection floor & imaging control:** Tanager's ~100–200 kg/h detection limit misses diffuse area emissions, making satellite landfill fluxes a lower bound on total fugitive CH₄. Non-detected control imaging exposure uses CONUS annotated scene bounding boxes (`< 25%` cloud), whereas all scored flux and persistence estimates use exact STAC swath polygons.
5. **89 FR 31941 counterfactual upper bound:** `ΔHH-8 = HH-7 × (CE_old/CE_new − 1)` is exact when uncollected waste area `A2 = 0`; for landfills with `A2 > 0`, actual RY2025 increases in Equation HH-8 will be smaller than simulated.
6. **Non-uniform global Tanager tasking:** Global concentration rankings reflect observed Tanager tasking rather than pass-normalized global inventories; regions with low tasking cadence are underrepresented.
