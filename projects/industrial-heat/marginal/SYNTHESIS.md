# Six-grid industrial heat-pump & thermal-storage synthesis (CAISO, Great Britain, ERCOT, `DE-LU`, `ES`, Australia NEM)

**P5 · Unified cross-archetype comparison of tariff design, fleet scaling, hybrid gas-boiler displacement, break-even COP, and process realism across six real 2025 grids (10 markets/zones) — every figure traced to its source script and verified by [`synthesis_check.py`](synthesis_check.py).**

Across **six real 2025 electricity markets (10 regions/zones across North America, Europe, and Australia)** — solar+BESS (`CAISO`), offshore wind (`GB`), wind+solar+BESS behind export constraints (`ERCOT`), coal+wind+solar (`DE-LU`), solar+wind+hydro+CCGT (`ES`), and Australia's NEM (`SA1` wind+solar+gas, `VIC1` brown coal, `NSW1`/`QLD1` black coal) — four empirical rules govern whether flexible industrial thermal storage (`1.0 MW_th`, `0.8 MW_e / 8–12 MWh_th`, `95%` RTE) cuts emissions and pays back:

1. **Expose sub-hourly/hourly wholesale energy prices and eliminate static TOU or full-load-hour cliffs.** Static TOU flips wind-rich `GB` (`Economy-7`: `+25.9 to +47.9 t/yr`) and ultra-renewable `SA1` (`100/220`: `+15.25%` const / `+4.40%` ERA5) strongly CO₂-positive, while Germany's `§19 Abs. 2 S. 2 StromNEV` cliff pins plants at `7,000 h` (`+€69k–€75k/yr` cliff penalty; `+€455,844/yr` behind a `10.0 GWh` host meter).
2. **Recover network capacity via narrow coincident-peak or top-200 residual-load/circuit scarcity adders — never all-hours monthly ratcheted NCP.** All-hours NCP flips `CAISO` positive (`+2.1% to +3.9%` on `PG&E B-20`/`SCE TOU-8-RTP`; `84–87%` of C&I feeders under whole-curve quadratic), erodes `ERCOT HB_WEST` savings `67%` and CO₂ cuts `62%`, and flips `VIC1` `CurtNL` positive (`−4.26% → +3.13%` under `CitiPower CLLV1`). By contrast, `top200_nl` (or `4CP` in Texas, `61td_solar_all` in Spain, `sapn_sponge` in `SA1`, and `AgNes Neg-Exempt LP` while coal remains marginal in `DE-LU`) delivers **`1.6–12.6 yr`** paybacks at **`0.8 MW`** without oversizing.
3. **Siting and curtailment depth determine whether cuts survive `1,000 MW` fleet scaling.** Tiny `CAISO` System curtailment (`0.62 TWh`) saturates before `1,000 MW` (`−0.6% to +0.8%`), whereas gigawatt-scale `ERCOT` West+Panhandle (`HB_WEST −4.50%`), `ES` (`CurtNL −17.15%`), and mainland Australian NEM (`SA1 −13.67%`, `QLD1 −7.19%`, `VIC1 −5.80%`, `NSW1 −4.33%` at `1,000 MW`) hold deep cuts. Import-side `HB_HOUSTON` stays positive (`+0.40% to +1.04%`) under every tariff.
4. **Hybrid gas-boiler electrification separates cleanly by the thermodynamic break-even `COP_be = MEF / EF_gas_th` — saving money in every market does *not* guarantee lower CO₂.** Against an industrial gas boiler (`η_LHV = 0.90`, `224.0 kg/MWh_th` EU / `229.0 kg/MWh_th` AU NGA Scope 1), a `90 °C` air-source heat pump (`COP = 2.10–2.33`) cuts emissions across *every* metric including uncurtailed fossil in **`ES` (`Foss −20.5%` to `−22.4%`)**, **`SA1` (`−1.1%` to `−1.8%`)**, and **`GB` (`−15 to −274 t/yr`)**, cuts `AvgCI`/`CurtNL`/`Post-Coal` in **`DE-LU`** (`−38.8%` / `−50.7%` / `−26.2%`, requiring `COP ≥ 3.46–3.63` to beat 2025 lignite+coal margins), yet **raises CO₂ across *every* metric in brown-coal `VIC1` (`+41.6% AvgCI`, `+115.8% Foss`, `+27.6% Curt10`)** despite a `3.8–8.8 yr` payback!

All figures below are AI-checked modeled LP/MILP dispatches on public historical 2025 market/weather data (no metered site bills, vendor quotes, human expert review, or realized emissions reductions; **zero PJM restricted data used**).

---

## 1. All-electric tariff-design matrix (2025, `1.0 MW_th`, `0.8 MW_e` / `8–12 MWh_th`, `95%` RTE)

*Native currencies preserved (`$`: USD, `£`: GBP, `€`: EUR, `AUD`: ex-GST Australian dollars) — no cross-currency pooling. Every column traces directly to the cited script and report.*

| Grid / Zone (`source script`, report) | Grid archetype & `≤ 0` price freq. | `AvgCI` (`kg/MWh`) | Standard tariff failure mode (`0.8 MW`) | Reformed / dynamic tariff (`0.8 MW`, const / ERA5) | `1,000 MW` fleet cut (const) | Incremental payback (yr, native) |
|---|---|---:|---|---|---:|---:|
| **CAISO** (`caiso_economics.py`, [`README.md`](README.md)) | Solar + 13 GW BESS; `0.62 TWh` Sys + `3.14` Local | — (gas CEMS `348–388`) | `PG&E B-20` / `SCE TOU-8-RTP` NCP: **`+2.0% to +3.9%`** (`84–87%` C&I feeders flip) | `SCE top200_nl` (`12 MWh`): **`−4.77%` / `−6.10%`** (`$350k/yr`; `0/265` feeders flip) | `−0.6% to +0.8%` (saturates; solar-ahead `−5.5% to −25.4%`) | `2.7–4.9` const / `2.1–3.4` air (`$`) |
| **Great Britain** (`uk_dispatch.py`, [`../README.md`](../README.md)) | Offshore wind, coal-free; `APXMIDP ≤ £0`: `2.85%` | `~127` (`gb2025`: `129.9/123.7`) | Static `Economy-7` (`£60/£140`): **`+25.9 to +47.9 t/yr`** | `APXMIDP` + RAG DUoS (`2.5 MW`, `12 MWh`): **`−2.3 to −63.7 t/yr`** (`£157k/yr`) | not scaled | no CAPEX modeled (`£`) |
| **ERCOT `HB_WEST`** (`ercot_dispatch.py`, [`ERCOT.md`](ERCOT.md)) | Wind + solar + 17 GW BESS (export side); `7.77% ≤ $0` | — (TX CEMS `514.0`) | SB 6 `4CP→NCP r80`: **`−1.66%`** (`$25k/yr`, `−67%` sav) | `Oncor 4CP` (`80h`): **`−4.37%` / `−4.35%`** (`$75k/$74k`); `top200_nl`: **`−4.50%` / `−4.56%`** | **`−4.50%`** (`f_1000 = 0.993`) | `10.0–20.3` const / `7.5–12.6` air (`$`) |
| **ERCOT `HB_HOUSTON`** (`ercot_dispatch.py`, [`ERCOT.md`](ERCOT.md)) | Import side; `1.88% ≤ $0` | — (TX CEMS `514.0`) | Every tariff positive (**`+0.38% to +1.04%`**) | `Oncor 4CP` / `top200_nl`: **`+0.40% to +1.04%`** (`$60k–$65k/yr`) | `+0.78%` (`+1.01%` air) | `9.3–23.9` (`$`, raises CO₂) |
| **Germany `DE-LU`** (`de_dispatch.py`, [`DE_STROMNEV.md`](DE_STROMNEV.md)) | Coal + wind + solar; `655 ≤ €0` (`7.48%`), `573 < €0` | `297.6` | `§19 S. 2` cliff (`7,000 h`): **`+2.49%` `CurtPB`**, `+€69k–€75k/yr` (`+€456k` host) | `AgNes Neg-Exempt LP`: **`−3.62%` / `−1.90%` `CurtPB`**; `top200_nl`: **`−4.90%` post-coal** (`€170k/€193k`) | not scaled (`DE` `CurtNL`: `−1.73%` NE-LP) | `9.7–16.0` NE-LP / `2.9–4.9` `top200` Ruhr (`€`) |
| **Spain `ES`** (`es_dispatch.py`, [`SPAIN_61TD.md`](SPAIN_61TD.md)) | Solar + wind + hydro + nuc + CCGT (`0.5%` coal); `797 ≤ €0` (`9.10%`) | `84.8` | `6.1TD` hits `48.2%` of `≤ €0` hrs (`61td_flat` loses `€21.5k/yr`) | `61td_solar_all` (`1.389×`): **`€127k/€142k`**, `CurtNL −16.29%`; `top200_nl`: **`−6.93%` / `−17.15%`** | not scaled | `5.9–13.1` const / `4.1–7.6` Madrid (`€`) |
| **Australia `SA1`** (`au_dispatch.py`, [`AU_NEM.md`](AU_NEM.md)) | Wind + solar + gas; `29.90% ≤ $0` (hr) / `31.45%` (5-min) | `135.2` | Static TOU (`100/220`): **`+15.25%` / `+4.40%`** `Curt10` | `sapn_sponge`: `AUD 336k/360k`; `top200_nl`: **`AUD 533k/595k`**, `Curt10 −27.20%` | **`−13.67%` to `−14.45%`** (`C1000`) | `2.2–4.3` const / `1.6–2.8` Adelaide (`AUD`) |
| **Australia `VIC1`** (`au_dispatch.py`, [`AU_NEM.md`](AU_NEM.md)) | Brown coal (`61%`) + wind/solar; `23.71% ≤ $0` (hr) | `716.1` | `CitiPower CLLV1` (`13–16` sum. dem.): flips `CurtNL` **`−4.26% → +3.13%`** | `rrp+env` / `top200_nl`: **`AUD 172k / 243k`**, `Curt10 −15.05%`, `CurtNL −4.27%` | **`−5.80%` to `−6.36%`** (`C1000`) | not separately sized (`AUD`) |
| **Australia `NSW1` / `QLD1`** (`au_dispatch.py`, [`AU_NEM.md`](AU_NEM.md)) | Black coal + solar; `12.34%` / `18.55% ≤ $0` (hr) | `596.8` / `658.3` | `Ausgrid EA305` shaves `NSW1` `Curt10` `−8.08% → −6.61%` | Wholesale `rrp`: `NSW1 −8.04%`, `QLD1 −16.48%` (`Curt10`); `NSW1 top200_nl`: `AUD 359k` | **`−4.33%` / `−7.19%`** (`C1000`) | not separately sized (`AUD`) |

*Oversizing `0.8 → 1.6 MW_e` note:* Identical dispatch and zero incremental savings in `ES` and `SA1`; `77–499+ yr` marginal payback in `ERCOT HB_WEST`; `7.6–24.2 yr` marginal payback in `CAISO SCE ex 9–14` (beaten by `top200_nl 0.8 MW` on bills, CAPEX, and CO₂); useful only in `DE-LU` `AgNes Neg-Exempt LP` where it deepens `CurtPB` (`−3.62% → −7.71%` const).

---

## 2. Hybrid gas-boiler displacement & thermodynamic break-even `COP` (`90 °C` air-source, `0.8 MW / 8 MWh` unless noted)

| Market (`script`, report) | Gas baseline (cost, EF `kg/MWh_th`) | Mean `90 °C` `COP` | `AvgCI` `COP_be` | Fossil-margin `COP_be` | Reformed tariff bill saving (`payback yr`) | `AvgCI` Δ | Uncurtailed `Foss` Δ | Curt-aware Δ |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **Great Britain** (`uk_dispatch.py`, [`../README.md`](../README.md)) | `£45/MWh_f` (`η=0.90`), `200.0` | `2.06–2.11` | `0.63` | `1.97` (`CCGT 394`) | `APX+DUoS`: `£43.8k` (`48 MWh` 75 °C: `£76.4k`) | `−418.5 t` | `−15.8 t` (`CCGT`) | `−143.9 t` (`Emp`) |
| **Germany `DE-LU`** (`de_dispatch.py`, [`DE_STROMNEV.md`](DE_STROMNEV.md)) | `€68.16/MWh_th`, `224.0` | `2.100` (Ruhr) | `1.33` | **`3.46–3.63`** (coal) | `AgNes top200_nl`: **`€252,232` (`3.9–9.0`)** | **`−38.8%`** | `+42.1%` (`CurtFoss`) | `−50.7%` (`CurtNL`); `−26.2%` post-coal |
| **DE-LU Waste-Heat / `60 °C ΔT20`** ([`DE_STROMNEV.md`](DE_STROMNEV.md), [`PROCESS_REALISM.md`](PROCESS_REALISM.md)) | `€68.16/MWh_th`, `224.0` | `3.50` / `3.49` | `1.33` | **`3.46–3.63`** | `€408,559` (`3.4–8.7`) / `€387,651` | **`−64.6%` / `−60.5%`** | **`−16.4%` (`CurtFoss`) / `−12.1%` (`CurtPB`)** | `−72.5%` / `−55.1%` post-coal |
| **Spain `ES`** (`es_dispatch.py`, [`SPAIN_61TD.md`](SPAIN_61TD.md)) | `€51.78/MWh_th`, `224.0` | `2.222` (Madrid) | `0.38` | `1.65` (`CCGT 370`) | `61td`: `€214,313` (`4.8–11.2`); `top200_nl`: **`€266,771` (`3.8–9.0`)** | **`−67.8%` / `−74.3%`** | **`−20.5%` / `−22.4%`** | **`−71.2%` / `−77.9%`** (`CurtNL`) |
| **Australia `SA1`** (`au_dispatch.py`, [`AU_NEM.md`](AU_NEM.md)) | `AUD 66.67/MWh_th`, `229.0` | `2.230` (Adelaide) | `0.59` | `2.16–2.52` (gas) | `sapn_lbad`: `AUD 169k`; `top200_nl`: **`AUD 432,523` (`3.7–8.4`)** | **`−49.2%` / `−65.5%`** | **`−1.8%` / `−1.1%`** | **`−45.7%` / `−46.8%`** (`Curt10`) |
| **Australia `VIC1`** (`au_dispatch.py`, [`AU_NEM.md`](AU_NEM.md)) | `AUD 66.67/MWh_th`, `229.0` | `2.187` (Melbourne) | **`3.13`** | **`5.00`** (brown coal) | `rrp+env`/`top200_nl`: `AUD 407,426` (`3.8–8.8`) | **`+41.6%`** | **`+115.8%`** | **`+27.6%`** (`Curt10`) |

---

## 3. Process-realism robustness check (`process_realism.py`, [`PROCESS_REALISM.md`](PROCESS_REALISM.md))

Across 6 grids (`HB_WEST`, `HB_HOU`, `DE-LU`, `ES`, `SA1`, `VIC1`):
- **Dim C (`0–10%/day` TES standing loss) & Dim E (combined realism stack):** **zero sign reversals** on `HB_WEST` (`−1.5% to −6.7%`), `ES` (`−3.1% to −9.5%`), `SA1` (`−14.7% to −25.0%`), `VIC1` (`−5.3% to −14.7%`), or `HB_HOUSTON` (`+0.5% to +1.8%`). Only knife-edge **`DE-LU`** swings across zero (`−3.2%` `Laundry` to `+1.9%` `HiTemp Steam`).
- **Dim B (illustrative VFD part-load COP + `25%` min turndown, exact HiGHS MILP, `672 h`):** Flat-load constant-COP LP *overstates* cuts by `2.2–3.3 pp` (`HB_WEST −6.90% → −3.60%`, `ES −10.46% → −7.76%`, `SA1 −27.96% → −25.81%`), whereas 1-shift `Beverage 3121` *deepens* cuts by `2.8–5.0 pp` (lifting overnight idling out of low-PLR cycling) and **flips `DE-LU Beverage` from `+1.58%` to `−3.37%` (`opt_std`) / `−4.90%` (`opt_harsh`)**.

---

## 4. Reproduce & limits

```bash
python3 projects/industrial-heat/marginal/synthesis_check.py
```

Key limits: (1) Native currencies are never converted or summed; (2) `AvgCI` and marginal metrics differ in boundary (cross-border flows in `DE-LU`/`ES`/`AU`, statewide TX CEMS in `ERCOT`, semi-scheduled-only curtailment in `AU`, gross-vs-net conventions); (3) EU power-sector emissions sit under the EU ETS cap (not short-run stack regressions); (4) `process_realism.py` uses derived QPC/MECS schedule shapes and illustrative parametric VFD curves rather than metered steam telemetry or vendor datasheets; (5) PJM Data Miner data are excluded per PJM's non-member terms.

[Back to marginal-rate test](README.md) · [Industrial heat](../README.md)
