# Medium-High Industrial Steam (`120–250 °C`): `MVR` vs `E-boiler` vs `Air + MVR` Cascade (2025)

> **Epistemic status:** AI-check modeled HiGHS LP simulations on synthetic flat `1.0 MW_th` industrial steam loads using public `2025` caches and literature-anchored illustrative `MVR` CAPEX (`0.5× / 1× / 2×` swept) — **not** site bills, vendor quotes, process steam-loop audits, independent human expert review, adoption forecasts, or realized emissions reductions. All monetary values stay in **strictly native currencies ex-tax/ex-VAT/ex-GST/ex-10% consumption tax (`EUR`, `GBP`, `AUD`, `USD`, `JPY`) — zero FX pooling**. **Zero PJM Data Miner data.**

## Executive Summary

Extending P5's temperature ladder (`<100 °C` `HTHP`, `100–180 °C` `E-boiler 2.0/8`) into **`120–250 °C` medium-high industrial steam** (paper/pulp drying, chemical distillation, food evaporation/spray-drying, pharma sterilization) across **`8` cached `2025` grids in `5` native currencies** reveals four decisive engineering results:

1. **Waste-vapor-fed Mechanical Vapor Recompression (`MVR`, `COP = 2.57–10.41`) flips coal-trapped steam electrification deeply CO₂-negative *and* cheaper than gas *today*:** On **`AU VIC1`** (`Curt1000 = 843.7 kg/MWh`), `E-b 2.0/8` causes a **`+141.5%` CO₂ trap**, whereas **`MVR_120` (`100→120 °C`, `COP = 10.41`)** cuts **`−66.9%` at `−AUD 34.3/MWh_th` (`−AUD 224/t`)** and **`MVR_150` (`100→150 °C`, `COP = 4.72`)** cuts **`−26.9%` at `−AUD 21.7/MWh_th` (`−AUD 352/t`)**. On **`DE-LU`** (`CurtPB = 667.1`), `E-b 2.0/8` is **`+33.1%`**, while `MVR_120` cuts **`−71.3%` (`−€270/t`)**, `MVR_150` **`−36.5%` (`−€359/t`)**, `MVR_220` *(from `150 °C` vapor)* **`−17.9%` (`−€612/t`)**, and `MVR_180` **`−3.6%` (`−€2,565/t`)**. On **`ES`**, **`AU SA1`**, **`JP Kyushu`**, and **`ERCOT HB_WEST`**, **all `5/5` `MVR` stages (`120–250 °C`) cut `PhysMEF` emissions (`−21.0%` to `−86.5%`)**, flipping every `E-b 2.0/8` trap negative!
2. **Closed-form break-even vapor-recovery share (`f_vap*`) proves `MVR` only works when latent waste/flash vapor exists on-site — air-source `HTHP + MVR` cascades lose `8/8`!** Feeding `MVR_180` from an ambient air-source `100 °C` bottoming `HTHP` (`Casc_Air_180`, exact First-Law `COP_avg = 1.35–1.40`) **loses to *both* `Gas` (`8/8` grids: `+€4.3` to `+€25.4`, `+£36.9`, `+AUD 28.3` to `+36.8`, `+$42.2`, `+¥3,881.7/MWh_th`) and `E-b 2.0/8` (`8/8`)**, while keeping `DE-LU` (`+42.8%`), `AU VIC1` (`+102.7%`), `ERCOT` (`+8.2%`), and `JP Kyushu` (`+7.4%`) trapped! With `E-boiler (η = 0.99)` make-up, `FR` needs **`0%`** vapor recovery (`all 5 stages`), `ES`/`GB`/`JP Kyushu` need **`34.9%–55.7%`**, `AU SA1`/`ERCOT` need **`52.7%–85.0%`**, `DE-LU` needs **`73.8%–98.0%`** (`120–220 °C`; `>100%` at `250 °C`), and `AU VIC1` needs **`80.8%` (`120 °C`) / `92.5%` (`150 °C`)** (`>100%` at `180–250 °C`).
3. **High-`COP` `MVR_150` (`0.42 MW_e` peak!) is naturally immune to monthly `NCP_mo` demand charges:** Under `NCP_mo` (`α = 0.50`), `E-b 2.0/8` (`1.01–2.00 MW_e` peak) is forced back onto **`33.5%–97.5%` gas** (`DE-LU 75.2%`, `ERCOT 95.0%`, `JP Kyushu 97.5%`), whereas **`MVR_150` stays at `0.0%–1.0%` gas (`0.39–0.42 MW_e` peak) on `5/5` tested grids!**
4. **`2×` compressor CAPEX sensitivity & cheap-gas floor:** Even doubling `2-stage` compressor CAPEX (`€1.0M/MW_th`), **`MVR_150` still beats gas in `FR` (`−€21.6`), `DE-LU` (`−€14.0`), `ES` (`−€4.7`), and `JP Kyushu` (`−¥2,632.0/MWh_th`)**, flipping above gas only in `GB` (`+£6.4`), `AU SA1` (`+AUD 16.7`), and `AU VIC1` (`+AUD 3.3`). Only ultra-cheap U.S. gas (**`ERCOT HB_WEST`, `$14.9/MWh_th`**) keeps `MVR` positive-cost across all CAPEX tiers (`+$32/t` at `MVR_120`, `+$102/t` at `MVR_150`, `+$195/t` at `MVR_180` at `1×`).

---

## 1. Steam Thermodynamics, `MVR` Staging & Break-Even `f_vap*`

```bash
python3 -u projects/industrial-heat/marginal/mvr_high_temp.py > /tmp/rgw_heat/mvr_ht/run_out.txt 2>&1
```

- **Script / log:** [mvr_high_temp.py](mvr_high_temp.py), `/tmp/rgw_heat/mvr_ht/run_out.txt` (`131` lines, `EXIT=0`, `22s`).
- **Thermodynamic basis:** IAPWS-95 Wagner–Pruss `p_sat(T)` (exact to `0.01 bar` vs NIST across `100–250 °C`) + Watson `h_fg(T)` anchored at `100 °C = 2,256.4 kJ/kg` (`1.1%–2.7%` conservatively below NIST above `120 °C`) + multi-stage compression with inter-stage saturated spray desuperheating (`η_is = 0.72` [`0.65–0.80` sensitivity], `η_em = 0.95`, `ΔT_pinch = 3 K`, `cp_v = 2.08 kJ/kg·K`, `γ = 1.31`).

| Config | `T_evap → T_cond` (stages) | `p_sat` (`bar`, `PR`) | **`COP`** (`η_is = 0.65..0.80`) | `η_Carnot` | `cap_e` (`2.0 MW_th`) | Base CAPEX (`EUR/MW_th` eq.) |
|---|---|---|---:|---:|---:|---:|
| **`MVR_120`** | `100 → 120 °C` (`1s`) | `1.01 → 2.18` (`2.15`) | **`10.41`** (`9.49..11.46`) | `0.604` | `0.19 MW_e` | `€350,000` |
| **`MVR_150`** | `100 → 150 °C` (`2s`) | `1.01 → 5.16` (`5.08`) | **`4.72`** (`4.34..5.17`) | `0.588` | `0.42 MW_e` | `€500,000` |
| **`MVR_180`** | `100 → 180 °C` (`2s`) | `1.01 → 10.74` (`10.59`) | **`3.10`** (`2.87..3.37`) | `0.565` | `0.64 MW_e` | `€500,000` |
| **`MVR_220`** | `150 → 220 °C` (`2s`)* | `4.76 → 24.56` (`5.16`) | **`3.65`** (`3.36..3.97`) | `0.536` | `0.55 MW_e` | `€500,000` |
| **`MVR_250`** | `150 → 250 °C` (`3s`)* | `4.76 → 41.82` (`8.78`) | **`2.57`** (`2.38..2.78`) | `0.503` | `0.78 MW_e` | `€700,000` |

*\*`MVR_220` (`ΔT = 70 K`) achieves higher `COP` than `MVR_180` (`ΔT = 80 K`) **strictly because it assumes pressurized `150 °C` waste steam** rather than `100 °C` atmospheric vapor — it is not easier from the same source. `Casc_Air_180` applies exact First Law: `COP_casc = 1 / (1/COP_mvr + (1 − 1/COP_mvr)/COP_air100)` (`η_L = 0.42` air-source `HP` + `MVR_180`).*

### Closed-Form `COP_be` & Minimum Waste-Vapor Share `f_vap*` (vs `E-b 0.99` Make-Up)

`f_vap* = (1/0.99 − 1/COP_be) / (1/0.99 − 1/COP_mvr)` (analytical break-even vs gas using `PhysMEF`):

| Grid (`Cur`) | `AvgCI` / `PhysM` (`kg/MWh`) | `COP_be` (`Avg` / `Phys`) | `MVR_120` `f*` | `MVR_150` `f*` | `MVR_180` `f*` | `MVR_220` `f*` | `MVR_250` `f*` |
|---|---:|---:|---:|---:|---:|---:|---:|
| `FR` (`EUR`) | `15.5 / 29.4` | `0.07 / 0.13` | `0% (now)` | `0% (now)` | `0% (now)` | `0% (now)` | `0% (now)` |
| `DE-LU` (`EUR`) | `297.6 / 667.1` | `1.33 / 2.98` | `73.8%` | `84.5%` | `98.0%` | `91.6%` | `>100%` |
| `ES` (`EUR`) | `84.8 / 337.1` | `0.38 / 1.50` | `37.8%` | `43.3%` | `50.2%` | `47.0%` | `55.7%` |
| `GB` (`GBP`) | `126.8 / 298.2` | `0.63 / 1.49` | `37.1%` | `42.5%` | `49.3%` | `46.1%` | `54.7%` |
| `AU SA1` (`AUD`) | `135.2 / 433.7` | `0.59 / 1.89` | `52.7%` | `60.4%` | `70.1%` | `65.5%` | `77.7%` |
| `AU VIC1` (`AUD`) | `716.1 / 843.7` | `3.13 / 3.68` | **`80.8%`** | **`92.5%`** | `>100%` | `>100%` | `>100%` |
| `ERCOT HB_WEST` (`USD`) | `286.7 / 463.2` | `1.28 / 2.07` | `57.7%` | `66.1%` | `76.7%` | `71.7%` | `85.0%` |
| `JP Kyushu` (`JPY`) | `301.2 / 316.4` | `1.38 / 1.45` | `34.9%` | `40.0%` | `46.4%` | `43.4%` | `51.5%` |

---

## 2. Full `8,760 h` Dispatch Results (`Basis A Fix50 + pwl_90`, Native Currencies / `MWh_th`)

*(All runs: `1.0 MW_th` flat steam demand, `8 MWh_th` `TES` `95%` RTE, `0.1%/h` loss, `7%` WACC / `15 yr`, `FOM = 2.5%/yr` `MVR` / `1.0%` `TES`; `MVR` CAPEX scaled natively via each currency's `P5` `DEA` ratio — zero FX pooling. `dGas` = `LCOH − Gas_LCOH`.)*

| Grid (`Cur`, `Gas_LCOH`) | `E-b 2.0/8`: `dGas`, `dPhy%`, `Ab/t` | `MVR_120`: `dGas`, `dPhy%`, `Ab/t` | `MVR_150`: `dGas`, `dPhy%`, `Ab/t` | `MVR_180`: `dGas`, `dPhy%`, `Ab/t` | `MVR_220`*: `dGas`, `dPhy%`, `Ab/t` | `MVR_250`*: `dGas`, `dPhy%`, `Ab/t` | `Casc_Air_180`: `dGas`, `dPhy%`, `Ab/t` |
|---|---|---|---|---|---|---|---|
| **`FR`** (`EUR`, `70.6`) | `−24.8`, `−67.9%`, `−163` | **`−46.6`, `−99.1%`, `−210`** | `−37.0`, `−97.3%`, `−170` | `−32.3`, `−96.3%`, `−150` | `−34.3`, `−96.7%`, `−158` | `−23.3`, `−95.7%`, `−109` | `+4.3`, `−82.9%`, `+23` |
| **`DE-LU`** (`EUR`, `69.3`) | `−6.2`, **`+33.1%`**, `n/a` | **`−43.1`, `−71.3%`, `−270`** | **`−29.3`, `−36.5%`, `−359`** | `−20.8`, `−3.6%`, `−2,565` | `−24.5`, `−17.9%`, `−612` | `−9.4`, **`+16.4%`**, `n/a` | `+25.4`, `+42.8%`, `n/a` |
| **`ES`** (`EUR`, `52.8`) | `−14.0`, **`+11.7%`**, `n/a` | `−29.7`, `−86.5%`, `−153` | `−20.1`, `−70.3%`, `−127` | `−15.2`, `−54.8%`, `−124` | `−17.3`, `−61.5%`, `−126` | `−6.1`, `−45.2%`, `−61` | `+18.3`, `−7.3%`, `+1,122` |
| **`GB`** (`GBP`, `50.9`) | `+7.4`, `−3.1%`, `+1,180` | `−23.3`, `−85.8%`, `−136` | `−6.8`, `−68.2%`, `−50` | `+4.9`, `−50.3%`, `+49` | `−0.1`, `−58.4%`, `−1` | `+16.5`, `−34.5%`, `+239` | `+36.9`, `−7.5%`, `+2,469` |
| **`AU SA1`** (`AUD`, `68.3`) | `−20.1`, **`+19.4%`**, `n/a` | `−20.4`, `−84.3%`, `−106` | `−8.4`, `−65.1%`, `−56` | `−4.5`, `−47.2%`, `−42` | `−6.1`, `−54.8%`, `−49` | `+7.6`, `−36.6%`, `+91` | `+36.8`, `−1.7%`, `+9,344` |
| **`AU VIC1`** (`AUD`, `68.3`) | `−26.0`, **`+141.5%`**, `n/a` | **`−34.3`, `−66.9%`, `−224`** | **`−21.7`, `−26.9%`, `−352`** | `−17.1`, **`+11.0%`**, `n/a` | `−19.0`, `−5.3%`, `−1,561` | `−4.5`, **`+33.0%`**, `n/a` | `+28.3`, `+102.7%`, `n/a` |
| **`ERCOT HB_WEST`** (`USD`, `14.9`) | `+4.3`, **`+14.2%`**, `n/a` | `+5.8`, `−80.7%`, `+32` | `+13.0`, `−56.9%`, `+102` | `+14.9`, `−34.2%`, `+195` | `+14.1`, `−44.1%`, `+143` | `+22.6`, `−21.0%`, `+483` | `+42.2`, `+8.2%`, `n/a` |
| **`JP Kyushu`** (`JPY`, `11,381.4`) | `+434.8`, **`+1.8%`**, `n/a` | **`−7,153.0`, `−85.3%`, `−38,346`** | `−5,106.8`, `−67.7%`, `−34,502` | `−3,859.3`, `−50.9%`, `−34,719` | `−4,400.0`, `−58.2%`, `−34,609` | `−2,111.2`, `−40.6%`, `−23,799` | `+3,881.7`, `+7.4%`, `n/a` |

*(Absolute `LCOH`, `Gas%`, `dAvg%`, and `R_ref`/`tax` per grid are recorded verbatim in `/tmp/rgw_heat/mvr_ht/run_out.txt`, lines 24–106. Note `MVR` `Gas%` is `0.0%–12.1%` across all `40` `MVR` cells, except `GB MVR_250 = 21.2%` due to `£40/MWh` levies.)*

---

## 3. CAPEX Sensitivity (`0.5× / 1× / 2×`) & Monthly `NCP_mo` Resilience

| Grid (`Cur`) | `MVR_150` `ΔLCOH` (`0.5× / 1.0× / 2.0×`) | `MVR_180` `ΔLCOH` (`0.5× / 1.0× / 2.0×`) | `NCP_mo`: `E-b` `Gas%` (`pk MW_e`) vs `MVR_150` `Gas%` (`pk MW_e`) |
|---|---|---|---:|
| `FR` (`EUR`) | `−44.7 / −37.0 / −21.6` | `−40.0 / −32.3 / −16.9` | `33.5% (2.00)` vs **`0.0% (0.42)`** |
| `DE-LU` (`EUR`) | `−37.0 / −29.3 / −14.0` | `−28.5 / −20.8 / −5.4` | **`75.2% (2.00)`** vs **`0.0% (0.42)`** |
| `ES` (`EUR`) | `−27.8 / −20.1 / −4.7` | `−22.9 / −15.2 / +0.2` | — |
| `GB` (`GBP`) | `−13.4 / −6.8 / +6.4` | `−1.7 / +4.9 / +18.1` | — |
| `AU SA1` (`AUD`) | `−20.9 / −8.4 / +16.7` | `−17.0 / −4.5 / +20.5` | — |
| `AU VIC1` (`AUD`) | `−34.2 / −21.7 / +3.3` | `−29.6 / −17.1 / +8.0` | `36.4% (1.95)` vs **`0.0% (0.42)`** |
| `ERCOT HB_WEST` (`USD`) | `+4.7 / +13.0 / +29.5` | `+6.7 / +14.9 / +31.4` | **`95.0% (1.37)`** vs **`1.0% (0.39)`** |
| `JP Kyushu` (`JPY`) | `−6,344.2 / −5,106.8 / −2,632.0` | `−5,096.7 / −3,859.3 / −1,384.5` | **`97.5% (1.01)`** vs **`0.0% (0.42)`** |

---

## 4. Solver Verification & Honest Limitations

- **Self-checks (`run_out.txt:130-131`):** All LP dispatches enforce the valid hardware causality bound `c_t ≤ cop_t · e_t` and `d_t = 0` on `lp ≤ floor`, asserting direct re-billing `|rebill − opt| < 1.0`, `max_sim < 1e-5`, `hb < 1e-5`, `sb < 1e-5`. Result: **`max|rebill−opt| = 0.000010`**, **`max_sim = 0.00e+00`** (`ALL MVR_HIGH_TEMP SELF-CHECKS PASSED.`).
- **Key limitations (do not overclaim):**
  1. **Latent vapor availability & purity:** `MVR` assumes clean, non-corrosive `100–150 °C` saturated steam/flash vapor is already available (no non-condensable gases, entrainment fouling, vapor scrubbing, or compressor piping CAPEX). Real plants with partial vapor recovery shift proportionally toward `E-b` (`f_vap*` table above).
  2. **Thermodynamic approximations:** Ideal-gas `cp_v = 2.08, γ = 1.31` compression at `24–42 bar` (`220–250 °C`) omits real-steam compressibility (`Z < 1`), shaft seal leakage, and bearing losses; Watson `h_fg` is `1.1%–2.7%` conservatively below NIST above `120 °C`.
  3. **Literature CAPEX & fixed proxies:** `€350k / €500k / €700k / MW_th` are illustrative midpoints (`0.5×–2×` swept); `ERCOT HB_WEST` uses a constant `18 °C` ambient proxy (affecting only `Casc_Air_180`) and `CurtProxy = 500 kg/MWh` when `p > 0`; `GB` uses `£40/MWh` policy levies and `EmpMEF` (`298.2` mean); `AU VIC1`/`DE-LU` `Fix50 + pwl_90` is calibrated within-year.
  4. **Epistemic status:** AI-check unit-marginal `2025` simulations only — no vendor quotes, site steam audits, human expert review, adoption forecasts, or realized emissions reductions.
