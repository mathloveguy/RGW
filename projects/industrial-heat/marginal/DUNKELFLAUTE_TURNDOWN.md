# Worst-Week (`168 h`) Dunkelflaute & Real Boiler/HP Turndown MILP Stress Test (`8` Grids)

> **Epistemic status:** **AI-check modeled HiGHS MILP/LP simulation only**, built from already-cached public `2024–2025` datasets and illustrative industrial operational parameters (`25%` boiler minimum turndown, `0.50 MWh_th` warm-start purge fuel, `±0.50 MW/h` ramps, `0.90×/0.95×` cold-ambient defrost COP penalty). No metered site bills, vendor quotes, boiler OEM warranties, human expert review, adoption, or realized emissions reductions are claimed. Strictly native ex-tax/ex-VAT currencies (`EUR`, `DKK`, `PLN`, `GBP`, `CAD`) — **zero FX pooling, zero new downloads, zero PJM Data Miner data**.

## 1. Executive Summary

P5's annual-average operational law (`±4 h shift > TES > Li-ion` in [`PROCESS_SHIFT_VS_TES.md`](PROCESS_SHIFT_VS_TES.md)) shifts importantly during each grid's **worst 168-hour (7-day) residual-load week** (`max rolling 168 h mean NL`; `SOC_init = SOC_end = 0.50 × E_store`, no free tank drain):

1. **Standing-loss reversal during idle Dunkelflaute weeks (`TES_8 ≤ LiIon_8` in `4/16` cells — *only* when electricity actually cycles):**
   - In **`12/16` `(grid × tariff)` cells** (**`11/16` cold weeks** with defrost `COP_rl = 1.64–1.73`, `AB_Edm 1.42`, **plus summer `ON_IESO_24 NCP_wk`** where `COP_rl = 2.43` is forced to gas by `NCP_wk`), the hybrid runs **`95.3%–100.0%` gas**. Holding `8 MWh_th` hot (`SOC = 4.0 MWh_th`) under `0.1%/h` standing loss makes `TES_8` **lose `+€37 to +€68`**, `+DKK 13 to +463`, `+PLN 263`, `+£46 to +£65`, and `+CAD 26 to +32` vs `LiIon_8` (`0.005%/h` self-discharge; note CAPEX excluded — `Li-ion` remains far more expensive per `kWh`).
   - On **all `4/4` actively cycling `pwl90_wk` weeks** (`NL 81.4%` gas, `PL 49.2%`, `ON_IESO_24 43.4%`, `AB_Edm 84.8%`), `TES_8` (`95%` RTE) **beats `LiIon_8` (`88%` RTE)**: `NL −€30`, `PL −PLN 381`, `ON −CAD 55`, `AB −CAD 6`.
   - **`Shift4h` (`100%` RTE, `0` standing loss) beats `TES_8` on `15/16` cells** (`−€23 to −€72`, `−DKK 104 to −488`, `−PLN 174 to −278`, `−£49 to −£69`, `−CAD 18 to −34`). The sole exception is **`ON_IESO_24 pwl90_wk` (`+CAD 117`, `7` boiler starts vs `2` on `TES_8`)** — note `ON`'s peak `NL` week is a **summer cooling heatwave (`2024-07-28..08-04` EST, `24.3 °C`, `COP 2.43`)**, not winter.
2. **Real operational constraints hit `AllEl_168` (`+7.4% to +19.6%`) and cycling hybrids (`+1.0% to +7.7%`), not steady gas backup (`+0.3% to +0.8%`):**
   - Cold-ambient defrost (`0.90×` for `−5..+5 °C`, `0.95×` for `< −5 °C`) drives **`+7.4% to +19.6%`** higher operating cost on `AllEl_168` across all `7` cold-weather grids (`0.0%–1.6%` on summer `ON_IESO_24`).
   - On `PL pwl90_wk`, cycling between cheap wind/night hours and gas lifts `Real − Ideal` to **`+7.7%` (`TES_8`) / `+7.0%` (`Shift4h`, `2` starts)**; `NL pwl90_wk` sees **`+2.4% to +2.9%`**.
3. **Multi-day `168 MWh_th` TES cannot replace dual-fuel gas backup during a Dunkelflaute:**
   - Even **excluding CAPEX**, `AllEl_168` (`168 MWh_th` tank + cold-sized `cap_e`) costs **`1.3×–5.7×` more** to operate than `Hyb_Shift4h`/`TES_8` (`FR pwl90_wk`: **`€31,936 vs €12,287`**, `2.60×`; `GB pwl90_wk`: **`£22,671 vs £8,944`**, `2.53×`; `DE-LU pwl90_wk`: **`€21,977 vs €11,882`**, `1.85×`; `AB_Edm pwl90_wk`: **`CAD 30,213 vs 5,316`**, `5.68×`).
   - Even *with* gas backup, holding `168 MWh_th` warm adds **`+€964 to +€1,532/wk`** (`+DKK 6,632–9,767`, `+PLN 3,767–5,548`, `+£1,024–1,377`, `+CAD 400–685`) of pure standing-loss fuel above `TES_8`.
   - Worse, forcing `AllEl_168` during coal/gas Dunkelflautes **spikes CO₂ above `100%` gas (`37.6 t/wk`)**: `DE-LU` **`69.2 t Phys (+84%)`**, `PL` **`63.5 t Avg (+69%) / 49.3 t Phys (+31%)`**, `AB_Edm` **`50.6 t Avg (+35%) / 47.3 t Phys (+26%)`**.

## 2. Method, Constraints & Reproduction

```bash
python3 -u projects/industrial-heat/marginal/dunkelflaute_turndown.py \
    > /tmp/rgw_heat/dunkelflaute/run_output.txt 2>&1
```

- **Script / log:** [`dunkelflaute_turndown.py`](dunkelflaute_turndown.py), `/tmp/rgw_heat/dunkelflaute/run_output.txt` (`145` lines, `EXIT=0`, `2m25s`).
- **Model:** `1.0 MW_th` mean (`168 MWh_th/wk`), `gas_eff_LHV = 0.90`, `GAS_EF_TH = 224.0 kg/MWh_th` (`37.6 t/wk` gas baseline); `TES` `95%` RTE (`0.1%/h` loss); `Li-ion` `88%` RTE (`0.005%/h` loss); `Shift4h` daily `24 MWh_th` balance within `±0.50 MW_th/h` and `±2.0 MWh_th` cumulative envelope (`100%` RTE).
- **Real MILP constraints:** `u_t ∈ {0, 1}`, `0.25·u_t ≤ g_th,t ≤ 1.50·u_t`, `0.50 MWh_th-eq` fuel purge per `0 → 1` start (`u_{−1} = 0`), boiler ramp `±0.50 MW_th/h` while running, HP electric ramp `±0.50 MW_e/h`, defrost COP multiplier `0.90×` (`−5..+5 °C`) / `0.95×` (`< −5 °C`), valid causality cuts `c_t ≤ COP_t·e_t` & `d_t ≤ d_sh,t` + binary exclusivity `b_t`.
- **Tariffs:** Weekly-prorated `NCP_wk` (`R_ref / (52 × 0.40)` per peak `MW`) vs `Basis A Fix50 + pwl_90_wk` (`0.50 × R_ref / 52` fixed + causal `t−1 → t` `pwl_90` adder; `ON_IESO_24` within-year).
- **Solver audit (`192` MILP/LP solves):** `max_rebill_err = {'EUR': 0.0, 'DKK': 0.0, 'PLN': 0.0, 'GBP': 0.0, 'CAD': 0.0}`, `max_sim = 0.0e+00`, `max_hb = 2.4e-15`, `max_sb = 7.1e-13`.

## 3. Worst-Week (`168 h`) Results Across `8` Grids (Native Ex-Tax Currencies)

| Grid (`Cur`) | Worst `168 h` Window (`T_mean / min`) | `P_mean / max` | `COP id→rl` | Tariff | `Shift4h` (`Gas%`, `dRl%`, `St`) | `TES_8` (`Gas%`, `dRl%`) | `LiIon_8` (`Gas%`) | `TES_168` (`Gas%`) | `AllEl_168` (`dRl%`, `Avg/Phys t`) | `TES8 − LiIon8` |
|---|---|---:|---:|---|---|---|---|---|---|---:|
| **`DE-LU`** (`EUR`) | `2025-01-15..22` (`0.3 / −3.6°C`) | `182.2 / 596.4` | `1.85→1.66` | `NCP_wk` | `11,504` (`100%`, `+0.3%`, `1`) | `11,570` (`100%`, `+0.4%`) | `11,507` (`100%`) | `12,890` (`100%`) | `18,495` (`+13.3%`, `32.8/69.2`) | `+63` |
| **`DE-LU`** (`EUR`) | *(Gas `68.27/MWh_th`, `wk 11,470`)* | | | `pwl90_wk` | `11,882` (`99.4%`, `+0.4%`, `1`) | `11,924` (`98.8%`, `+0.5%`) | `11,887` (`99.5%`) | `12,939` (`100%`) | `21,977` (`+19.6%`, `32.8/69.1`) | `+37` |
| **`FR`** (`EUR`) | `2025-01-13..20` (`−0.6 / −5.4°C`) | `148.3 / 473.8` | `1.83→1.65` | `NCP_wk` | `11,728` (`100%`, `+0.3%`, `1`) | `11,791` (`100%`, `+0.3%`) | `11,731` (`100%`) | `13,054` (`100%`) | `17,103` (`+12.0%`, `1.7/6.6`) | `+60` |
| **`FR`** (`EUR`) | *(Gas `69.60/MWh_th`, `wk 11,693`)* | | | `pwl90_wk` | `12,287` (`100%`, `+0.3%`, `1`) | `12,351` (`100%`, `+0.3%`) | `12,290` (`100%`) | `13,883` (`100%`) | `31,936` (`+14.6%`, `1.7/6.6`) | `+61` |
| **`NL`** (`EUR`) | `2025-01-15..22` (`1.6 / −1.5°C`) | `167.6 / 526.7` | `1.87→1.72` | `NCP_wk` | `12,719` (`100%`, `+0.3%`, `1`) | `12,791` (`100%`, `+0.3%`) | `12,723` (`100%`) | `14,230` (`100%`) | `19,326` (`+10.0%`, `26.5/27.0`) | `+68` |
| **`NL`** (`EUR`) | *(Gas `75.48/MWh_th`, `wk 12,681`)* | | | `pwl90_wk` | `13,498` (`80.7%`, `+2.9%`, `1`) | `13,521` (`81.4%`, `+2.6%`) | `13,552` (`83.2%`) | `14,485` (`83.9%`) | `35,372` (`+17.5%`, `26.4/26.7`) | **`−30`** |
| **`DK1`** (`DKK`) | `2025-02-12..19` (`−1.8 / −7.6°C`) | `1,216.8 / 2,368.6` | `1.81→1.64` | `NCP_wk` | `83,308` (`100%`, `+0.3%`, `1`) | `83,796` (`100%`, `+0.4%`) | `83,333` (`100%`) | `93,563` (`100%`) | `135,983` (`+11.9%`, `9.6/10.9`) | `+463` |
| **`DK1`** (`DKK`) | *(Gas `494.41/MWh_th`, `wk 83,060`)* | | | `pwl90_wk` | `85,913` (`95.6%`, `+1.0%`, `1`) | `86,017` (`95.3%`, `+1.0%`) | `86,004` (`96.0%`) | `92,650` (`96.9%`) | `127,513` (`+12.8%`, `9.6/10.9`) | `+13` |
| **`PL`** (`PLN`) | `2025-11-29..12-06` (`1.0 / −3.9°C`) | `691.9 / 1,474.1` | `1.86→1.68` | `NCP_wk` | `57,676` (`100%`, `+0.3%`, `1`) | `57,954` (`100%`, `+0.3%`) | `57,691` (`100%`) | `63,502` (`100%`) | `76,890` (`+12.5%`, `63.4/49.2`) | `+263` |
| **`PL`** (`PLN`) | *(Gas `342.29/MWh_th`, `wk 57,505`)* | | | `pwl90_wk` | `57,636` (`50.5%`, `+7.0%`, `2`) | `57,810` (`49.2%`, `+7.7%`) | `58,191` (`56.3%`) | `61,577` (`54.6%`) | `83,242` (`+18.9%`, `63.5/49.3`) | **`−381`** |
| **`GB`** (`GBP`) | `2025-01-16..23` (`2.8 / −0.6°C`) | `169.8 / 293.8` | `1.89→1.73` | `NCP_wk` | `8,425` (`100%`, `+0.3%`, `1`) | `8,494` (`100%`, `+0.4%`) | `8,429` (`100%`) | `9,871` (`100%`) | `18,628` (`+9.8%`, `25.4/32.3`) | `+65` |
| **`GB`** (`GBP`) | *(Gas `50.00/MWh_th`, `wk 8,400`)* | | | `pwl90_wk` | `8,944` (`100%`, `+0.3%`, `1`) | `8,993` (`100%`, `+0.3%`) | `8,947` (`100%`) | `10,016` (`100%`) | `22,671` (`+15.3%`, `25.4/32.4`) | `+46` |
| **`ON_IESO_24`** (`CAD`) | `2024-07-28..08-04` (`24.3 / 18.1°C`)* | `52.2 / 291.2` | `2.43→2.43` | `NCP_wk` | `3,370` (`100%`, `+0.3%`, `1`) | `3,404` (`100%`, `+0.3%`) | `3,372` (`100%`) | `4,089` (`100%`) | `9,099` (`+0.0%`, `4.8/14.5`) | `+32` |
| **`ON_IESO_24`** (`CAD`) | *(Gas `20.00/MWh_th`, `wk 3,360`)* | | | `pwl90_wk` | `5,256` (`50.7%`, `+1.7%`, `7`) | `5,139` (`43.4%`, `+1.5%`) | `5,194` (`44.9%`) | `5,322` (`47.0%`) | `13,615` (`+1.6%`, `4.9/14.9`) | **`−55`** |
| **`AB_Edm`** (`CAD`) | `2025-12-17..24` (`−23.6 / −33.2°C`) | `64.7 / 1,048.0` | `1.49→1.42` | `NCP_wk` | `5,044` (`100%`, `+0.3%`, `1`) | `5,071` (`100%`, `+0.3%`) | `5,045` (`100%`) | `5,625` (`100%`) | `7,577` (`+7.4%`, `50.5/47.3`) | `+26` |
| **`AB_Edm`** (`CAD`) | *(Gas `29.93/MWh_th`, `wk 5,029`)* | | | `pwl90_wk` | `5,316` (`84.8%`, `+1.7%`, `1`) | `5,335` (`84.8%`, `+1.8%`) | `5,340` (`85.3%`) | `5,734` (`90.5%`) | `30,213` (`+10.3%`, `50.6/47.3`) | **`−6`** |

*\*`ON_IESO_24`'s peak 168 h `NL` window occurs in summer (AC load), not winter (`EST`, `T_mean = 24.3 °C`, zero defrost). `Gas` base CO₂ = `37.6 t/wk`. Note `Shift4h − TES_8` = `−€42..−€72` (`DE-LU/FR/NL`), `−DKK 104..−488` (`DK1`), `−PLN 174..−278` (`PL`), `−£49..−£69` (`GB`), `−CAD 18..−34` (`AB`/`ON NCP_wk`), and `+CAD 117` (`ON pwl90_wk`).*

## 4. Operational Implications & Caveats

- **Implication for `PROCESS_SHIFT_VS_TES.md`:** Annual TES savings dwarf a single idle week's `€37–€68` standing-loss differential, so **`TES` remains strictly better than `Li-ion` on total annual cost+CAPEX** — *however*, controllers should **drain/cool idle `TES` during prolonged gas-only Dunkelflautes** (rather than holding `50%` hot standby) to avoid burning `+€60–€1,532/wk` of standby boiler fuel.
- **Caveats:** (1) `ON_IESO_24` `CAD 20/MWh_th` gas is indicative; (2) `SOC_init = SOC_end = 0.50·E` prevents free draining yet imposes standby loss on an idle tank (if allowed to empty to `0%`, `TES_8` matches `Shift4h` on gas-only weeks); (3) `u_{−1} = 0` imposes 1 cold-start purge (`0.50 MWh_th-eq`, accounting for the entire `+0.3%` on steady `100%`-gas weeks); (4) `LiIon_8` is modeled as an `8 MWh_th`-eq thermal-storage surrogate (`88%` RTE, `0.005%/h` loss), not an upstream `MWh_e` battery feeding a variable-`COP_t` HP; (5) `pwl90_wk AllEl_168` spikes steeply vs `NCP_wk` (`FR €31,936 vs €17,103`; `AB CAD 30,213 vs 7,577`) because this single worst `168 h` week concentrates a large share of the *entire year's* top-10% `NL` scarcity charges; (6) `ncp_rate` divides annual `R_ref` by `52.0` vs `52.14` wk/yr (`0.27%`); (7) illustrative boiler turndown/startup/defrost parameters replace OEM-specific curves (no vendor quotes or human review); (8) `pwl90_wk` pro-rated fixed fee (`1/52` annual) raises gas-only weekly cost above `NCP_wk` (`NCP_wk` pays `0` demand fee when drawing `0.0 MW_e` — illustrating why **`Fix50`** protects utility revenue during Dunkelflautes!).
