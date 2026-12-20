# Cross-Sector Methane Abatement Engineering & Cost Curves

**P2 · Engineering Cost Comparison (`costs.py`).** Extending [`RECORDS.md`](RECORDS.md) and [`ABATEMENT.md`](ABATEMENT.md), this note evaluates **landfill GCCS expansion, greenfield collection/flaring, biocover/intermediate-cover oxidation upgrades, and energy recovery** side-by-side with **coal VAM RTO** and **midstream/repeat oil & gas leak repair**, using primary published EPA and IEA engineering models converted transparently to **IPCC AR6 Table 7.15** warming potentials (`fossil`: `GWP100 = 29.8`, `GWP20 = 82.5`; `non-fossil`: `GWP100 = 27.0`, `GWP20 = 79.7`).

*Key headline findings (no avoided emissions or operator adoption inferred):*
1. **Three high-persistence super-emitter levers cluster below `$10–$17/tCO₂e₁₀₀` (`$2–$6/tCO₂e₂₀`) in 2025 USD — even under private hurdle rates and cost escalation:**
   - **Landfill infill GCCS expansion** (adding `20–35` vertical wells without a new flare to an already-equipped large open landfill, `G_mod = 18.5 kt/yr`, `+5` to `+15 pp` capture gain) costs **`$4.05–$6.97/tCO₂e₁₀₀`** (`$1.37–$2.36/tCO₂e₂₀`; `$6.13–$10.74` at `+35%` above CPI and `12%` DR), while greenfield collection and flaring across `25–200 acre` sites costs **`$4.86–$7.26/tCO₂e₁₀₀`** in 2025$ CPI (`$6.57–$9.80` at `+35%`, `7%` DR).
   - **Coal VAM RTO** (`0.3%–0.9%` CH₄) costs **`$4.05–$12.31/tCO₂e₁₀₀`** nominal (`$5.47–$16.62` at `+35%`, `12%` DR; `$1.85–$5.57/tCO₂e₂₀`) per EPA CMOP v3.1 — matching IEA's Global Methane Tracker 2026 U.S. benchmark (**`$9.58/tCO₂e₁₀₀`** at `10 kt CH₄/yr`, `8%` DR, `2025 USD`, oxidation CO₂ deducted without blower electricity CO₂) within **3.3%** at `0.5%` CH₄ (`$9.90`). Smaller mines (`2.5 kt/yr`, `$38.32`) and dust-filtration mines in Russia/Kazakhstan (`2× CAPEX`, `$14.49–$57.96`) sit substantially higher.
   - **Targeted fixed-equipment O&G retrofits & midstream LDAR** cost **`$0.44–$13.71/tCO₂e₁₀₀` gross** (**`-$5.57` to `+$8.57` net** at `$3/MMBtu` wellhead gas) in IEA GMT 2026, and **`-$5.85` to `+$18.96/tCO₂e₁₀₀`** (`2015/2017 USD`) in EPA's 2022 State Non-CO₂ MACC — roughly `2–4×` cheaper than EPA's fleet-wide NSPS OOOOb/OOOOc RIA portfolio (**`$34.22–$41.21/tCO₂e₁₀₀` gross**, **`$23.77–$28.67` net** in 2025$ CPI), which averages routine compliance across hundreds of thousands of low-emitting upstream wellpads.
2. **Whole-site landfill biocovers are NOT a cheap substitute for infill GCCS on active super-emitters:** At EPA-430-R-19-012's installed capital (`$6.0M / 100 acres = $14.83/m²` in 2010$; `$21.89/m²` in 2025$ CPI), passive biocovers over low-to-moderate diffuse flux (`2–5 g CH₄/m²/d`, `44%` oxidation, `50-yr` life) cost **`$74–$185/tCO₂e₁₀₀`**, and `10-yr` intermediate-cover upgrades (`10 g/m²/d`, `44–70%` oxidation) cost **`$46–$72/tCO₂e₁₀₀`**. Biocovers become competitive (`$20–$34/tCO₂e₁₀₀`, `$6.74–$11.52/tCO₂e₂₀`) only on **localized high-flux biowindows/hotspots** (`20 g/m²/d`, `80%` oxidation, `5–10 yr` life) or low-gas closed sites where active GCCS is uneconomic.
3. **Why a single satellite snapshot (`kg/h`) cannot assign facility-level `$/tCO₂e` or avoided mass:** Holding a Tanager detection fixed at `1,000 kg/h`, unobserved site parameters swing unit abatement cost by **`3.0×`** for coal VAM (`0.3%` vs. `0.9%` CH₄), **`2.4×`** for landfill infill GCCS (`+5` vs. `+15 pp` capture gain, marginal blower flow scaled) and **`60.6×`** for biocovers (`2–20 g/m²/d`, `44–80%` oxidation, `5–50 yr` life), and **`365×`** in avoided mass for one-off O&G repairs (`1 d` vs. `17 d` vs. `365 d` duration).

*This is an AI-assisted engineering-cost synthesis of public EPA and IEA models without independent cost-engineering review, site quotes, or field measurements. Costs represent generic published U.S. benchmarks, not project bids or verified emission reductions.*

---

## 1. Accounting Framework & Primary Basis Verification

All models are evaluated side-by-side on consistent metric, warming-potential, and inflation bases:
- **GWP conversions:** `Coal (1B1a)` and `O&G (1B2)` use **IPCC AR6 Table 7.15 fossil CH₄** (`GWP100 = 29.8`, `GWP20 = 82.5`). `Landfills (6A)` use **IPCC AR6 non-fossil CH₄** (`GWP100 = 27.0`, `GWP20 = 79.7`). Legacy agency bases are decoded before re-conversion: EPA 2022 Non-CO₂ Annex (`AR4 GWP100 = 25`), EPA GHGRP RY2023 (`AR4 = 25`), EPA OOOOb Final Rule RIA (`AR5 GWP100 = 28`).
- **Co-emissions (oxidation/combustion & grid electricity):**
  - *Fossil VAM oxidation (CMOP v3.1 & EPA MACC `COL`):* stoichiometric oxidation CO₂ (`2.75 tCO₂/tCH₄`; exact molar ratio `44.0095/16.0425 = 2.7433`) **and** blower grid electricity (`0.37 tCO₂/MWh` recent U.S. average; `0.59` CMOP default) are **subtracted** (`net GWP100 = 27.05`, `net GWP20 = 79.75` before blower CO₂, which removes `0.57–1.70%` of gross GWP₁₀₀ benefit; deducting full `2.75` immediately is slightly conservative at the 20-year horizon relative to delayed atmospheric oxidation, while closely matching `29.8 − 27.0 = 2.8` at 100 years).
  - *Biogenic landfill flaring/oxidation:* under standard IPCC biogenic accounting, CH₄-to-CO₂ conversion is short-cycle carbon neutral (`bio` column, subtracting only grid blower CO₂, which is just `0.29%` of gross GWP₁₀₀ benefit at `0.002 kWh/ft³` and `0.37 tCO₂/MWh`). A conservative fossil-style oxidation-subtracted sensitivity (`ox`, subtracting `2.75 tCO₂/tCH₄`) is shown alongside (`~+11%` higher `$/tCO₂e₁₀₀`).
  - *O&G recovery/LDAR:* captured gas is routed back to sales/process streams rather than oxidized, so no oxidation CO₂ is deducted; **gross** (zero gas revenue — relevant to fee-for-service midstream operators who do not own the gas) and **net** (`$3.00/MMBtu` wellhead gas credit) are reported separately.
- **Inflation / escalation (BLS CPI-U, 1982–84 = 100):** `2010 = 218.056` (`→ 2025: 1.476×`), `2013 = 232.957` (`1.382×`), `2015 = 237.017` (`1.358×`), `2017 = 245.120` (`1.313×`; `2015–17` midpoint `1.335×`), `2019 = 255.657` (`1.259×`), `2025 = 321.943` (published 11-month average; Oct 2025 omitted during federal appropriations lapse). Industrial EPC inflation often exceeds CPI-U, so **`+35%` stress tests** are shown alongside CPI-adjusted `2025$` and discount-rate (`3% / 7% / 12%`) bands.

---

## 2. Coal Mine VAM RTO & Drained Gas Benchmarks

Direct workbook XML verification of EPA CMOP v3.1 (`Inputs` sheet) confirms CAPEX `$20–25/cfm` (`5%` contingency + `5%` soft costs), O&M `$1.00–$1.60/cfm-yr`, shaft relocation `$3–5/cfm` (every `10 yr`), blower power `0.05–0.10 kWh/mcf` at `$70/MWh`, `8,000 h/yr`, `10-yr` life, `95%` DRE, and `0.59 tCO₂/MWh` default grid EF (`0.37` applied below).

### Table 1. Coal VAM Oxidation (`$/tCH₄`, Net `$/tCO₂e` at AR6 Fossil `29.8 / 82.5`)

| Model & Case | CAPEX Share | Elec CO₂ (`%` of gross) | Nominal `$/tCH₄` | Nominal Net `$/tCO₂e₁₀₀` / `e₂₀` | Stress / Escalated `$/tCO₂e₁₀₀` (`e₂₀`) | DR Sensitivity `$/tCO₂e₁₀₀` (`3%` / `7%`) |
|---|---:|---:|---:|---:|---:|---:|
| **EPA CMOP v3.1 · `0.3%` CH₄** (`12%` DR) | 51.0% | 1.70% | $327 | **$12.31** / $4.12 | **+35%:** $16.62 ($5.57) | $13.76 / $14.96 *(+35%)* |
| **EPA CMOP v3.1 · `0.5%` CH₄** (`12%` DR) | 51.0% | 1.02% | $196 | **$7.33** / $2.47 | **+35%:** $9.90 ($3.33) | $8.19 / $8.91 *(+35%)* |
| **EPA CMOP v3.1 · `0.7%` CH₄** (`12%` DR) | 51.0% | 0.73% | $140 | **$5.22** / $1.76 | **+35%:** $7.05 ($2.38) | $5.83 / $6.34 *(+35%)* |
| **EPA CMOP v3.1 · `0.9%` CH₄** (`12%` DR) | 51.0% | 0.57% | $109 | **$4.05** / $1.37 | **+35%:** $5.47 ($1.85) | $4.53 / $4.93 *(+35%)* |
| **IEA GMT 2026 · `10.0 kt CH₄/yr`** (`2025$`, `8%` DR, `15 yr`) | 51.3% | — | $259 | **$9.58** / $3.25 | **2× CAPEX (RUS/KAZ):** $14.49 | — |
| **IEA GMT 2026 · `5.0 kt CH₄/yr`** (`2025$`, `8%` DR, `15 yr`) | 51.3% | — | $518 | **$19.16** / $6.50 | **2× CAPEX (RUS/KAZ):** $28.98 | — |
| **IEA GMT 2026 · `2.5 kt CH₄/yr`** (`2025$`, `8%` DR, `15 yr`) | 51.3% | — | $1,037 | **$38.32** / $13.00 | **2× CAPEX (RUS/KAZ):** $57.96 | — |

*Cross-check:* At typical large U.S. gassy mines (`10 kt/yr`, `~0.5%` VAM), EPA CMOP v3.1 (`$9.90/tCO₂e₁₀₀`, `+35%`, `12%` DR) and IEA GMT 2026 (`$9.58/tCO₂e₁₀₀`, `2025 USD`, `8%` DR, `$10.8M` CAPEX + `$1.2M/yr` O&M) agree within **3.3%**. EPA's 2022 State Non-CO₂ MACC (`COL`, `SAV`, `17.09 MtCO₂e_AR4`, `2015/2017 USD`, `5%` real DR) yields **`$3.06/tCO₂e₁₀₀` net** (`$4.08` in 2025$ CPI, `$4.13` at `+35%`; `$1.04/tCO₂e₂₀`). Note an empirical annex shift (now printed directly by `costs.py` §3B): EPA's July 2025 `macc_state_results_raw_ENERGY.csv` scales `COL` break-even prices relative to the 2022 annex across overlapping states as **`SAV` `1.781–1.786×`** (med `1.783×`, `n=11`; `$5.79` vs. `$3.31` wavg `1.751×`, `19.62` vs. `17.09 Mt_AR4`), **`OF` `1.758–1.763×`** (med `1.760×`, `n=11`), **`MB` `1.753–1.765×`** (med `1.760×`, `n=10`), **`SV` `1.781–1.786×`** (`n=2`), **`G` med `1.746×`** (`n=10`, range `−1.159` to `1.872`), **`P` med `1.859×`** (`n=6`), and **`CD` med `1.792×`** (`n=9`) — likely reflecting updated GWP/cost-year/DR assumptions; `GAS` 2025 switches to `13` aggregated tech codes (not 1-to-1 with 2022), and `LAN` resides in a separate workbook inside the 891 MB zip. Pending published methodology text for EPA-430-R-25-002, we report the shift without guessing its decomposition. Because VAM yields zero gas revenue, adoption requires emission standards (e.g., Regulation (EU) 2024/1787) or explicit methane pricing.

---

## 3. Landfill Engineering Abatement: Greenfield GCCS, Infill Expansion, Biocover & Energy Recovery

Direct XML verification of EPA LMOP `LFGcost-Web v3.6` (`C&F` sheet, Sept 2023 manual p. 27; raw `2013 USD`) confirms: mobilization `$20,000/system`, vertical wells `(depth_ft − 10) × $85` (`$4,675/well` at `65 ft` default), wellheads & gathering `$17,000/well`, knockout/blower/flare `cfm^0.61 × $4,600`, engineering/permitting `$700/well`, annual well O&M `$2,600/well`, flare O&M `$5,100/flare`, and blower electricity `0.002 kWh/ft³` (`$0.103/kWh` default). Modeled at `50%` CH₄, `98%` DRE, `15-yr` equipment life (`EPA-430-R-19-012` p. 214).

### Table 2a. Greenfield GCCS + Flare vs. Infill GCCS Expansion on Already-Equipped Sites (AR6 Non-Fossil `27.0 / 79.7`)

| Scenario (`15-yr` life, `98%` DRE) | CH₄ Abated (`t/yr`) | CAPEX Share | `2013$` `7%` (`$/tCH₄` / `$/tCO₂e₁₀₀` bio) | `2025$` CPI `7%` (`bio` / `ox`) | `2025$` CPI `7%` `$/tCO₂e₂₀` | `2025$+35%` `7%` / `12%` (`$/tCO₂e₁₀₀`) |
|---|---:|---:|---:|---:|---:|---:|
| **Greenfield · Small** (`25 ac, 250 cfm`) | 1,240 | 44.6% | $141 / **$5.26** | **$7.26** / $8.09 | $2.46 | $9.80 / $11.28 |
| **Greenfield · Medium** (`50 ac, 500 cfm`) | 2,480 | 43.8% | $136 / **$5.04** | **$6.97** / $7.76 | $2.36 | $9.41 / $10.80 |
| **Greenfield · Large** (`100 ac, 1,200 cfm`) | 5,952 | 42.0% | $114 / **$4.25** | **$5.87** / $6.54 | $1.99 | $7.93 / $9.05 |
| **Greenfield · Super** (`200 ac, 3,000 cfm`) | 14,881 | 39.7% | $95 / **$3.52** | **$4.86** / $5.42 | $1.64 | $6.57 / $7.45 |
| **Infill · Large open** (`G=18.5 kt`, `+20` wells, `+5 pp CE`) | 906 | 41.7% | — | **$6.97** / $7.77 | $2.36 | — / $10.74 |
| **Infill · Large open** (`G=18.5 kt`, `+20` wells, `+10 pp CE`) | 1,813 | 35.9% | — | **$4.05** / $4.51 | $1.37 | — / $6.13 |
| **Infill · Large open** (`G=18.5 kt`, `+35` wells, `+10 pp CE`) | 1,813 | 40.3% | — | **$6.19** / $6.90 | $2.09 | — / $9.50 |
| **Infill · Large open** (`G=18.5 kt`, `+35` wells, `+15 pp CE`) | 2,719 | 37.0% | — | **$4.50** / $5.02 | $1.52 | — / $6.84 |
| **Infill · Med open** (`G=5.0 kt`, `+15` wells, `+5 pp CE`) | 245 | 46.8% | — | **$17.47** / $19.46 | $5.91 | — / $27.31 |
| **Infill · Med open** (`G=5.0 kt`, `+15` wells, `+10 pp CE`) | 490 | 44.0% | — | **$9.30** / $10.35 | $3.14 | — / $14.41 |

*At `3%` DR (`2025$ CPI`), greenfield drops to `$4.41–$6.49/tCO₂e₁₀₀`. Note that blower electricity is only `0.29%` of gross GWP₁₀₀ benefit (`0.37 tCO₂/MWh`).*

**Cross-check with EPA 2022 State Non-CO₂ MACC (`LAN`, `2015/2017 USD`, `5%` real DR):** Flaring (`F`, `2.57 MtCO₂e_AR4`) averages **`$5.23/tCO₂e₁₀₀`** (`$6.98` in 2025$ CPI, `$7.06` at `+35%`, `$1.77/tCO₂e₂₀`) — matching `LFGcost-Web v3.6` Medium greenfield (`$6.97` 2025$ CPI) within **0.2%**. Energy recovery options that **net power/fuel revenues** range from **`-$69.87/tCO₂e₁₀₀`** for Direct Use (`D`, `1.47 Mt_AR4`, `93% ≤ $0`) to **`$5.85`** (microturbine `R`), **`$8.25`** (turbine `T`), **`$15.23`** (IC engine `E`, `3.59 Mt_AR4`), and **`$21.30`** (CHP `CE`).

### Table 2b. Engineered Biocover / Intermediate-Cover Oxidation (`EPA-430-R-19-012` p. 266; `100 acres = 404,686 m²`)

Raw material and earthmoving in EPA-430-R-19-012 p. 266 (`3 ft` depth, `$3/yd³` earthmoving + `$5/t` compost at `0.32 t/yd³`) total `$2.23M` (`$5.50/m²` in 2010$); EPA's installed capital is **`$6.0M / 100 acres` (`$14.83/m²` in 2010$, `$21.89/m²` in 2025$ CPI)** (Table 5-68 prints `$5.4M` for 100 acres, `10%` lower). Annual O&M is `<0.1%` of capital; working/intermediate-cover cells are buried or replaced far sooner than EPA's `50-yr` final-cap lifetime, so `5–10 yr` lifetimes are shown explicitly.

| Cover Regime (`100 acres`, `7%` DR) | CH₄ Oxidized (`t/yr`) | `2010$` `$/tCO₂e₁₀₀` (`bio` / `ox`) | `2025$` CPI `$21.9/m²` (`bio` / `e₂₀`) | `$30/m²` High-Haul (`$/tCO₂e₁₀₀`) |
|---|---:|---:|---:|---:|
| Low diffuse (`2 g/m²/d`, `44%` ox, `50 yr` final) | 130 | $125.59 / $139.83 | **$185.42** / $62.81 | $254.12 |
| Moderate diffuse (`5 g/m²/d`, `44%` ox, `50 yr` final) | 325 | $50.23 / $55.93 | **$74.17** / $25.13 | $101.65 |
| Intermediate cover (`10 g/m²/d`, `44%` ox, `10 yr`) | 650 | $49.02 / $54.58 | **$72.38** / $24.52 | $99.20 |
| Intermediate compost (`10 g/m²/d`, `70%` ox, `10 yr`) | 1,034 | $30.81 / $34.31 | **$45.50** / $15.41 | $62.35 |
| Hotspot biowindow (`20 g/m²/d`, `80%` ox, `10 yr`) | 2,363 | $13.48 / $15.01 | **$19.90** / $6.74 | $27.28 |
| Hotspot biowindow (`20 g/m²/d`, `80%` ox, `5 yr`) | 2,363 | $23.03 / $25.64 | **$34.00** / $11.52 | $46.59 |

**Engineering takeaway for the `89.7%` LFG-equipped U.S. landfills in [`RECORDS.md`](RECORDS.md) / [`ABATEMENT.md`](ABATEMENT.md):** Because open active landfills already have flares/headers and exhibit a **`−10.1` to `−15.4 pp` median `CE` shortfall**, **infill GCCS wells and intermediate/working-face gas capture (`$4.05–$9.30/tCO₂e₁₀₀` across large-open scenarios and medium-open `+10 pp` `CE`; medium-open `+5 pp` `CE` is `$17.47`)** beat full-area biocovers (`$45.50–$185.42/tCO₂e₁₀₀`) by **`5–46×`** per tonne. Biocovers are best targeted at **localized high-flux hotspots/biowindows** or **aging closed landfills** below the active-GCCS flow threshold.

---

## 4. Midstream & Repeat Oil & Gas Leak Repair (IEA GMT 2026 & EPA Benchmarks)

IEA unit costs are reproduced directly from the public **IEA Methane Abatement Model** (`CC BY-SA 4.0`, `redtechGuide.csv` & `LDARGuide.csv`, U.S. base `countryGuide=1.0`, `8%` DR, `ch4_at_well=0.83`, `ch4_in_pipe=0.98`, `50,061 MMBtu/kt` from `35.9 MJ/m³ / 0.6797 kg/m³` LHV-like formula in IEA `constants.py`; note `gmt2026_docs.pdf` p. 29 instead prints `55 MJ/kg` = `52,130 MMBtu/kt` HHV-like, which shifts net `$3/MMBtu` gas credits by `~4.1%` or `~$0.25/tCO₂e₁₀₀`). *Upstream data-quality note:* rows 49–50 (`Incomplete-flare`) in IEA's `redtechGuide.csv` swap the capital/O&M/volume values of standard vs. challenging VRUs relative to rows 13–14 (`Vented`); `costs.py` excludes duplicate `redtech` names after first occurrence so `Vented` rows are preserved cleanly.

### Table 3. O&G Equipment Retrofits, LDAR & Portfolio Rules (AR6 Fossil `29.8 / 82.5`)

| Measure & Source | Abated (`t CH₄/yr`) | CAPEX Share | Gross `$/tCH₄` | Gross `$/tCO₂e₁₀₀` / `e₂₀` | Net `$/tCO₂e₁₀₀` *(w/ gas rev.)* |
|---|---:|---:|---:|---:|---:|
| **IEA · Improve flaring (portable)** | 1,403.4 | 56% | $13 | **$0.44** / $0.16 | $0.44 *(not salable)* |
| **IEA · Electric chemical-injection pump** | 79.9 | 66% | $15 | **$0.50** / $0.18 | **-$5.57** *(@$3/MMBtu)* |
| **IEA · Blowdown capture (per compressor)** | 87.1 | 100% | $37 | **$1.23** / $0.45 | **-$4.84** |
| **IEA · Electric Kimray pump** | 79.9 | 49% | $67 | **$2.26** / $0.81 | **-$3.82** |
| **IEA · VRU (standard)** | 559.3 | 40% | $75 | **$2.53** / $0.91 | **-$3.55** |
| **IEA · Blowdown capture (per plant)** | 108.5 | 96% | $77 | **$2.58** / $0.93 | **-$3.49** |
| **IEA · Instrument air system** | 399.5 | 29% | $84 | **$2.82** / $1.02 | **-$3.25** |
| **IEA · Wet-to-dry centrifugal seal retrofit** | 569.3 | 100% | $127 | **$4.25** / $1.53 | **-$1.83** |
| **IEA · Flare monitoring device** | 155.7 | 100% | $217 | **$7.29** / $2.63 | $7.29 *(not salable)* |
| **IEA · VRU (challenging settings)** | 279.7 | 66% | $382 | **$12.82** / $4.63 | $6.75 |
| **IEA · Annual / Quarterly LDAR (Conv.)** | 9.6 / 18.0 | — | $57 / $144 | **$1.93 / $4.82** ($0.70 / $1.74) | **-$4.15 / -$1.25** |
| **IEA · Annual / Quarterly LDAR (Downstream)** | 11.6 / 21.8 | — | $133 / $238 | **$4.47 / $7.98** ($1.62 / $2.88) | **-$0.67 / $2.83** |
| **IEA · Continuous LDAR (Conv. / Downstream)** | 21.6 / 24.7 | — | $169 / $409 | **$5.67 / $13.71** ($2.05 / $4.95) | **-$0.40 / $8.57** |
| **EPA 2022 MACC · `IMTS` (comp. DI&M)** | `9.02 Mt_AR4` | — | -$118 | — | **-$3.97** *(2015/17$)* |
| **EPA 2022 MACC · `DSCC` (wet→dry seals)** | `4.06 Mt_AR4` | — | -$174 | — | **-$5.85** *(2015/17$)* |
| **EPA 2022 MACC · `RCSP` / `RCSR` (rod packing)** | `3.51 / 0.91 Mt` | — | $2 / $115 | — | **$0.08 / $3.85** |
| **EPA 2022 MACC · `IMDS` / `IMTC` (gate/comp.)** | `10.5 / 4.3 Mt` | — | $294 / $565 | — | **$9.86 / $18.96** |
| **EPA 2022 MACC · `IMPP` (prod. well DI&M)** | `8.46 Mt_AR4` | — | $3,136 | — | **$105.24** *(2015/17$)* |
| **EPA OOOOb/c RIA (2028–38, `4.45–4.72 Mt CH₄/yr`)** | portfolio | — | $810–$975 *(2019$)* | **$27.18–$32.72** (`2025$`: **$34.22–$41.21**) | **$18.87–$22.76** (`2025$`: **$23.77–$28.67**) |

**Midstream ownership wedge:** Because midstream operators often provide fee-for-service transport rather than owning the gas (`EPA-452/R-23-013` p. 2-61), their private decision sees the **gross** column (`$0.44–$13.71/tCO₂e₁₀₀`), not the negative **net** societal column (`-$5.57` to `+$8.57`). And the gap between EPA's fleet-wide OOOOb/c RIA (`$24–$29/tCO₂e₁₀₀` net in 2025$) and targeted fixed-equipment retrofits (`$0–$10`) reflects the cost of inspecting hundreds of thousands of low-emitting upstream pads (`IMPP = $105.24/tCO₂e₁₀₀`).

### Table 3b. IEA O&G Gas-Price (`$0–$6/MMBtu` Wellhead) & Discount-Rate (`3/7/12%`) Sensitivity (`costs.py` §4B)

Cached `regionGasPricesFactors.csv` applies `factor = −0.35` across all `26` regions (`eff_wellhead = max(0, 0.65 × hub + fixed_red)`). Without assuming proprietary regional hub prices, the hub price needed to yield a `$3.00/MMBtu` wellhead credit is **`$4.62`** (`fixed_red = $0`: `13` regions, incl. U.S., Mexico, China, India, EU, South Africa, Japan, Korea), **`$5.38`** (`−$0.5`: Brazil, Other Europe C), **`$6.92`** (`−$1.5`: `10` regions, incl. Caspian, North Africa, Middle East, Australia/NZ), and **`$9.23/MMBtu`** (`−$3.0`: Russia).

| Measure (`8%` DR, AR6 Fossil `29.8`) | Net `$/tCO₂e₁₀₀` at `$0 / $1 / $2 / $3 / $4 / $6` wellhead | Break-even `$/MMBtu` | Gross `3% / 7% / 12%` DR |
|---|---:|---:|---:|
| Improve flaring (portable) | `0.44` (flat) | *not salable* | `0.41 / 0.44 / 0.47` |
| Electric chem-injection pump | `0.50 / −1.52 / −3.54 / −5.57 / −7.59 / −11.64` | **`$0.25`** | `0.45 / 0.49 / 0.55` |
| Blowdown capture (per compressor) | `1.23 / −0.79 / −2.81 / −4.84 / −6.86 / −10.91` | **`$0.61`** | `0.88 / 1.16 / 1.55` |
| VRU (standard) | `2.53 / 0.50 / −1.52 / −3.55 / −5.57 / −9.62` | **`$1.25`** | `2.31 / 2.48 / 2.71` |
| Instrument air system | `2.82 / 0.80 / −1.23 / −3.25 / −5.28 / −9.32` | **`$1.39`** | `2.59 / 2.77 / 3.03` |
| Wet-to-dry centrifugal seal | `4.25 / 2.22 / 0.20 / −1.83 / −3.85 / −7.90` | **`$2.10`** | `3.04 / 3.99 / 5.34` |
| Flare monitoring device | `7.29` (flat) | *not salable* | `5.23 / 6.85 / 9.16` |
| VRU (challenging settings) | `12.82 / 10.79 / 8.77 / 6.75 / 4.72 / 0.67` | **`$6.33`** | `11.00 / 12.44 / 14.41` |
| Quarterly LDAR (Conv.) | `4.82 / 2.80 / 0.77 / −1.25 / −3.28 / −7.32` | **`$2.38`** | `4.69 / 4.79 / 4.92` |
| Quarterly LDAR (Downstream) | `7.98 / 6.26 / 4.55 / 2.83 / 1.12 / −2.31` | **`$4.65`** | `7.77 / 7.93 / 8.15` |
| Continuous LDAR (Conv.) | `5.67 / 3.65 / 1.63 / −0.40 / −2.42 / −6.47` | **`$2.80`** | `5.65 / 5.67 / 5.70` |
| Continuous LDAR (Downstream) | `13.71 / 11.99 / 10.28 / 8.57 / 6.85 / 3.42` | **`$8.00`** | `13.33 / 13.63 / 14.04` |

Even at `$1/MMBtu` wellhead gas (stranded/low-price domestic markets), **seven of the twelve measures** (six salable plus portable flaring) stay `≤ $2.80/tCO₂e₁₀₀` net (`≤ $2.22` excluding quarterly conventional LDAR), and moving the discount rate from `3%` to `12%` adds `+$0.05` to `+$3.93/tCO₂e₁₀₀` to gross cost.

---

## 5. Why Satellite Snapshots Cannot Assign Per-Facility Cost or Avoided Mass

Consider a single **`1,000 kg/h`** Tanager CH₄ plume (`8,760 t CH₄/yr` only if uninterrupted 24/7). Without site-level operating-state, flow/concentration, cover-area, and gas-ownership logs, unit cost and avoided mass remain unidentified across orders of magnitude:
- **Coal VAM (`1,000 kg/h`):** Unobserved shaft CH₄ concentration (`0.3%` vs. `0.9%`) triples unit cost (**`$16.62` vs. `$5.47/tCO₂e₁₀₀`**, `3.04×`, `+35%`, `12%` DR); adding mine scale (`2.5` vs. `10 kt/yr`) and dust-filtration CAPEX (`2×`) pushes the spread past `10×`.
- **Landfill (`1,000 kg/h`):** Unobserved incremental capture gain (`+5 pp` vs. `+15 pp` `CE` on `+25` infill wells, marginal blower flow scaled `182.7` vs. `548.1 cfm`) swings cost **`$8.41` vs. `$3.55/tCO₂e₁₀₀` (`2.37×`)**; across biocover loading (`2–20 g/m²/d`), oxidation (`44–80%`), and active-cell life (`5–50 yr`), cost spans **`$10.20–$618.13/tCO₂e₁₀₀` (`60.6×`)**.
- **O&G (`1,000 kg/h` one-off repair):** As shown in [`DURATION.md`](DURATION.md) and [`REFLIGHT.md`](REFLIGHT.md), most single-pass upstream detections cease rapidly without notices. A `$10,000` one-off fix spans **`$416.67/tCH₄` (`1 d` duration)**, **`$24.51/tCH₄` (`17 d`)**, or **`$1.14/tCH₄` (`365 d`)** — a **`365×` spread** solely from unobserved leak duration.

---

## 6. Sources, Reproduction & Caveats

### Primary Sources (Accessed 19–20 December 2026)
- **EPA CMOP U.S. CMM Financial Cash Flow Model v3.1:** [`cmm-financial-us-model-v3.1_.xlsm`](https://www.epa.gov/sites/default/files/2019-02/cmm-financial-us-model-v3.1_.xlsm) (SHA-256 prefix `e6ed2617997b5f8b`)
- **EPA LMOP `LFGcost-Web` v3.6 (Sept 2023):** [Manual PDF](https://www.epa.gov/system/files/documents/2023-09/lfgcost_web_v3.6_usersmanual_sep2023.pdf) (`e6daf27c6f28cb27`), [Model ZIP](https://www.epa.gov/system/files/other-files/2023-09/lfgcost_web_v3.6.zip) (`834a2aa6fd3bccca`)
- **EPA Global Non-CO₂ Methodology Report (`EPA-430-R-19-012`):** [PDF](https://www.epa.gov/sites/default/files/2019-09/documents/nonco2_methodology_report.pdf) (`9857d1160035fb1b`), pp. 4-4–4-5, 5-214–5-220
- **EPA 2022 State-Level Non-CO₂ Data Annex:** [ZIP](https://www.epa.gov/system/files/other-files/2022-03/state_level_nonco2_report_data_annex-030822.zip) (`29989b69fae3c75f`); **July 2025 Global & Domestic Annex (`EPA-430-R-25-002`):** [ZIP](https://www.epa.gov/system/files/other-files/2025-07/non-co2-report-data-annex-gloabl-domestic-072025.zip) (`f74507356229dcc8`)
- **EPA NSPS OOOOb / EG OOOOc Final Rule RIA (`EPA-452/R-23-013`, Dec 2023):** [PDF](https://www.epa.gov/system/files/documents/2023-12/eo12866_oil-and-gas-nsps-eg-climate-review-2060-av16-ria-20231130.pdf) (`fb4836668380ec8a`), Tables 2-9 & 2-11
- **IEA Global Methane Tracker 2026 & Methane Abatement Model (CC BY-SA 4.0 datasets, GPLv3 code):** [Documentation PDF](https://iea.blob.core.windows.net/assets/4df819b2-8b8c-44e3-af34-1e0db92db7d6/GlobalMethaneTracker2026-Documentation.pdf) (`b8170a5dc5092a73`), [GitLab repository](https://gitlab.com/iea-public/methane/abatement-model/cost-calculation)
- **BLS CPI-U Annual Averages (1982–84 = 100):** 2010–2025 series (`2025 = 321.943`, 11-month average due to Oct 2025 omission).

### Reproduction
```bash
python3 -B projects/methane-repairs/costs.py --data-dir <CACHE_DIR>
```
Standard library only; exits `0` (`~40 s` observed on cloud-mounted storage; `< 2 s` on local SSD).

### Limitations
1. Pre-2020 cost bases (`LFGcost-Web` `2013$`, `EPA-430-R-19-012` `2010$`, `2022` MACC `2015/2017$`, `OOOOb RIA` `2019$`) are scaled via CPI-U plus `+35%` stress tests; EPC/steel/drilling indices may differ from CPI-U.
2. Infill GCCS captures assume `+5` to `+15 pp` `CE` gains without new flare/header trunklines; sites requiring new blowers, leachate pumps, or liner tie-ins will sit higher.
3. IEA `redtechGuide.csv` does not explicitly stamp a single dollar year on every legacy line item; U.S. base values are reproduced verbatim (`countryGuide = 1.0`) without applying regional markups, and duplicate rows 49–50 are excluded as documented.
4. No avoided emissions, operator savings, or climate impacts are inferred from modeled engineering costs.

[Back to methane repairs](README.md)
