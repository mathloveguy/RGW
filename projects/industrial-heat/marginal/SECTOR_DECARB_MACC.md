# European Industrial Process-Heat MACC (`<100 °C` & `Steam`, 2025)

> **Epistemic status:** AI-check modeled LP/MILP simulation of **linearized, unit-marginal *technical* abatement potential** only — **not** realized emissions reductions, adoption forecasts, site bills, utility filings, vendor quotes, or independent human expert review. All cost curves stay in **strictly native currencies ex-tax/ex-VAT** (`EUR` for 6 Eurozone Member States; separate `DKK`, `PLN`, `SEK` blocks — **zero FX conversion or cross-currency pooling** in cost curves; ECB 2025 annual FX scales shared `DEA` EUR CAPEX into `DKK`/`PLN`/`SEK` only). Zero PJM data.

## Executive Summary

Linking P5's hourly industrial dispatch (`1.0 MW_th` mean, `8.0 MWh_th` `TES`, `95%` RTE, `DEA uc_p5` at `7%` WACC) to **`IndustryHeat-EU` v1.0.0** (`10.5281/zenodo.17414346`, `CC BY 4.0`, `JRC-IDEES 2021` useful energy) and **Eurostat `nrg_bal_c` (2021)** fossil-fuel shares across **9 EU Member States × 7 sectors** (`388.41 TWh/yr` useful heat = **`72.3%`** of EU27's `537.37 TWh/yr` `<100 °C + Steam` total) yields four headline findings:

1. **Biomass / black-liquor exclusion removes `88.77 TWh/yr` (`22.9%`) before modeling a single boiler:** Eurostat `nrg_bal_c` shows `Pulp & Paper` is only **`4.4%` fossil in `SE`** (`95.6%` black liquor/biomass), `35.0%` in `BE`, `43.5%` in `PL`, `54.9%` in `ES`, `59.2%` in `FR`, and `74.8%` in `DE`; `Wood` is only **`6.0%–39.9%` fossil**. Filtering to fossil-displaceable heat yields **`299.64 TWh/yr` (`73.10 MtCO₂/yr` baseline)** across 9 countries (**`271.80 TWh/yr`, `65.19 MtCO₂/yr`** in the 6 Eurozone `EUR` countries; `60.88 MtCO₂/yr` if pure gas at `224.0 kg/MWh_th`).
2. **Eurozone (`EUR`) MACC — tariff reform unlocks negative-cost abatement *and* expands `DE-LU`/`ES` short-run traps:** Under causal `2024→2025` **`Basis A Fix50 + pwl_90`** (`air-source LT_HP75` for `<100 °C`, `Steam_EB20` for `Steam`):
   - **Negative-cost (`<€0/t`) `PhysM` cuts surge from `7.04 → 11.17 MtCO₂/yr`** vs `Legacy` (`FR +6.51 Mt` / `−€893.2 M/yr`; `NL +2.23 Mt` / `−€408.3 M/yr`; `BE +2.00 Mt` / `−€190.3 M/yr`; `ES LT +0.43 Mt`).
   - **Yet `AvgCI` (`+10.97 Mt/yr` net, `1.70 Mt` `TRAP`) hides a `6.62 MtCO₂/yr` `PhysM` short-run fossil-increase `TRAP`** (`+5.54 Mt/yr` net; `+3.56 Mt/yr` on pure gas `224.0 kg/MWh_th`!), **because `DE-LU` accounts for `6.20 Mt` (`93.7%`) of all Eurozone `TRAP`** (`Legacy`: `1.36 Mt`, where `DE-LU Steam_EB20` stayed `100%` gas!). Under `Fix50 + pwl_90`, every `DE-LU` air-source `LT` and `Steam` row *saves money* (`−€483.5 M/yr` combined) **yet increases short-run `CurtPB` emissions**; `ES Steam` adds the remaining `0.42 Mt` (`−€230.5 M/yr`).
3. **Waste heat (`40 °C`, `COP = 3.80`) turns the `<100 °C` lever unambiguously positive:** Switching `<100 °C` from `air75` (`COP = 2.04–2.20`) to `WH40` lifts Eurozone `PhysM` net abatement **`+67.9%`** (`+5.54 → +9.30 MtCO₂/yr`), cuts `TRAP` **`6.62 → 5.52 Mt`** (eliminating all `DE-LU <100 °C` traps), and drops `IT-N <100 °C` from `+€216–€367/t` into **`€0–€100/t` (`+1.29 Mt/yr`)**.
4. **Poland (`PL`, `PLN`) exposes severe MEF & curtailment-saturation sensitivity:** `PL` holds `20.47 TWh/yr` fossil heat (`5.98 MtCO₂/yr`; coal/oil-heavy `Chemicals = 325 kg/MWh_th`). Naive `AvgCI` (`581.9 kg/MWh`) flags `PL` top-8 rows as a net **`TRAP` (`−1.16 Mt`)**, while unit-level `CurtNL_100` (`380.3 kg/MWh`, treating imports as `0` CO₂ and `100 MW` curtailment absorption) reports **`+1.22 Mt/yr`**. **Crucial scaling check:** `PL`'s `20.47 TWh` sector averages **`2.34 GW` (`23.4×` above `100 MW`!)** and exceeds Poland's entire **`1.377 TWh/yr`** `PSE poze-redoze` curtailment (`1.17 MtCO₂/yr` cap even at `100%` absorption with `846.1 kg/MWh` domestic fossil displaced). Under domestic `Foss` (`846.1 kg/MWh`), `air75` (`COP = 2.01`) and `EB20` (`η = 0.99`) sit below **`COP_be = 2.60` (`PL Chemicals`) to `3.78` (pure gas)**.

---

## Reproduction, Provenance & Solver Verification

```bash
python3 -u projects/industrial-heat/marginal/sector_decarb_macc.py > /tmp/rgw_heat/sector_macc/run_output.txt 2>&1
```

- **Script / log:** `projects/industrial-heat/marginal/sector_decarb_macc.py` (`EXIT=0`, `219` lines, `5m33s` in `/tmp/rgw_heat/sector_macc/run_output.txt`).
- **External open data (SHA-256 prefix):**
  - `IndustryHeat-EU v1.0.0` (`https://doi.org/10.5281/zenodo.17414346`, `CC BY 4.0`, `JRC-IDEES 2021` useful demand): `industry_heat_eu.zip` SHA-12 `7b3bc99f8178` (`MD5 = 9f6b40c0d0004c1039a6585758d564d0`; verified `sum(27 MS) == EU27 = 537.37 TWh` within `0.00 TWh`).
  - `Eurostat nrg_bal_c` (`2021`, zero-auth JSON API, `unit=TJ`): `eurostat_nrg_bal_2021.json` SHA-12 `ba85eec411f3` (balance `TOTAL` vs fuel sum within `≤0.5%` across all `63` cells). Fossil EF (`kg CO₂/MWh_LHV ÷ 0.90`): `G3000 = 201.6`, `O4000XBIO = 266.8`, `C0000X0350-0370 = 340.6`.
  - `VEA 2016` load shapes (`tsv` SHA-12 `0e4a6f0394eb`): `Flat = 1.000` (`Chemicals`, `Pulp & Paper`), `VEA_33 = 0.410` (`Food`, `Transport Eq.`, `Wood`), `VEA_62 = 0.233` (`Textiles`, `Machinery`).
  - Excluded EU27 `<100 °C + Steam` residual: `5` heavy-industry sectors (`Steel`, `Cement`, `Non-ferrous`, `Ceramics/Glass`: minor low-T/boiler slice) and `18` smaller Member States (`148.96 TWh/yr` combined).
- **Unit sizing & `DEA uc_p5` (`WACC = 7%`, `EUR`):** `LT_HP75` (`75 °C` air-source `η_L = 0.42`, `cap_hp_th = 1.00 MW_th`, `cap_e = max(0.80, 1.0/COP_min)`, `8.0 MWh_th` TES, `€1,044,562/MW_th` [`€99,569/yr`] + `€50,000/MWh` [`€4,791/yr`]); `LT_HP75_WH40` (`COP = 3.80`); `Steam_EB20` (`2.00 MW_e`, `η = 0.99`, `8.0 MWh_th` TES, `€94,011/MW_e` [`€9,126/yr`] + TES); `Gas base` (`η = 0.90 LHV`, `fixed_yr = 0`, existing boiler covers peak spikes). `PL` legacy dynamically applies art. 70a `K1 (0.17×)` to `Flat` and `K4 (1.00×)` to `VEA_33`/`VEA_62`.
- **Exact anti-cycling verification:** Lazy-cut HiGHS MILP (`c_t · d_t = 0` on all `8,760` h, eliminating positive-price dissipative cycling on low-LF factories): **`6,250` total lazy binary cuts**, **`max_sim = 0.00e+00`**, **`max_hb_err = 2.04e-13`**, **`max|rebill−opt| = 0.0000`** across **all 4 currencies** (`DKK`, `EUR`, `PLN`, `SEK`).

---

## 1. Eurostat 2021 Fossil Share / `EF_fos_th` (`kg CO₂/MWh_th`) & Grid Inputs

| Sector (Eurostat code, shift proxy) | `DE` | `FR` | `ES` | `NL` | `IT` | `BE` | `DK` | `PL` | `SE` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `Chemicals` (`CPC`, `Flat`) | 95.6%/235 | 96.2%/241 | 99.7%/231 | 99.9%/265 | 94.7%/234 | 99.7%/256 | 90.6%/231 | 99.3%/325 | 76.3%/244 |
| `Pulp and Paper` (`PPP`, `Flat`) | 74.8%/240 | 59.2%/228 | 54.9%/231 | 99.7%/224 | 99.5%/231 | 35.0%/247 | 68.5%/236 | 43.5%/290 | **4.4%/287** |
| `Food, Bev. & Tobacco` (`FBT`, `VEA_33`) | 98.2%/236 | 94.1%/244 | 67.5%/240 | 97.0%/226 | 96.9%/231 | 91.2%/228 | 95.6%/247 | 98.5%/282 | 62.1%/251 |
| `Textiles & Leather` (`TL`, `VEA_62`) | 99.3%/231 | 99.8%/236 | 96.5%/233 | 100.0%/224 | 99.8%/230 | 100.0%/227 | 95.1%/227 | 99.6%/250 | 99.9%/273 |
| `Machinery & Eq.` (`MAC`, `VEA_62`) | 97.2%/233 | 99.5%/238 | 99.8%/237 | 100.0%/224 | 99.8%/234 | 98.3%/233 | 80.5%/249 | 99.2%/243 | 72.9%/278 |
| `Transport Eq.` (`TE`, `VEA_33`) | 99.3%/249 | 96.4%/228 | 99.8%/230 | 100.0%/224 | 100.0%/224 | 97.2%/228 | 83.9%/254 | 99.4%/240 | 91.9%/305 |
| `Wood & Wood Prod.` (`WP`, `VEA_33`) | 9.4%/232 | 22.6%/252 | 15.5%/241 | 39.9%/224 | 28.9%/224 | 19.7%/259 | 16.9%/265 | 10.8%/286 | 6.0%/296 |

| Grid (Cur, FX/EUR) | `R_ref/yr` | `Gas_th` | Tax | `p_avg` | `n≤0` | `COP_75` | `AvgCI` | `PhysM` (`mef_lbl`) | `q90_24` (MW) | `k_24` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `DE-LU` (`EUR`, 1.0000) | 40,000 | 68.27 | 13.03 | 89.3 | 655 | 2.05 | 297.6 | 667.1 (`CurtPB`) | 47,166 | 0.00926 |
| `FR` (`EUR`, 1.0000) | 58,122 | 69.60 | 0.50 | 61.1 | 732 | 2.11 | 15.5 | 29.4 (`CurtNL`) | 54,759 | 0.01142 |
| `ES` (`EUR`, 1.0000) | 44,916 | 51.78 | 0.00 | 65.3 | 797 | 2.20 | 84.8 | 337.1 (`CurtF`) | 22,952 | 0.02000 |
| `NL` (`EUR`, 1.0000) | 107,318 | 75.48 | 3.21 | 86.8 | 650 | 2.04 | 245.7 | 270.3 (`CurtNL`) | 12,171 | 0.08808 |
| `IT-N` (`EUR`, 1.0000) | 215,828 | 55.27 | 0.00 | 115.9 | 10 | 2.13 | 227.3 | 214.2 (`CurtNL`) | 35,729 | 0.10896 |
| `BE` (`EUR`, 1.0000) | 52,705 | 67.50 | 2.73 | 82.6 | 575 | 2.06 | 110.5 | 96.8 (`dNL`) | 9,295 | 0.08273 |
| `DK1` (`DKK`, 7.4634) | 293,629 | 494.41 | 139.00 | 605.3 | 521 | 1.99 | 86.0 | 85.3 (`CurtConsNL`) | 3,482 | 0.62564 |
| `PL` (`PLN`, 4.2397) | 281,126 | 342.29 | 43.62 | 441.9 | 356 | 2.01 | 581.9 | 380.3 (`CurtNL_100`) | 19,276 | 0.20557 |
| `SE3` (`SEK`, 11.0671) | 525,200 | 879.46 | 6.00 | 511.7 | 365 | 1.95 | 10.8 | 8.3 (`dNL`) | 15,328 | 0.34936 |

*(In `make_pwl90_cal`, `2024` `s0.sum()` is normalized by `8760 / len(nl24)` to handle leap year `8,784` h and `NL`'s `8,783` h.)*

---

## 2. Eurozone 6-Country `EUR` MACC Ladder (`271.80 TWh/yr`, `65.19 MtCO₂/yr` Base)

| Scenario & Accounting | Net `Mt/yr` | `<€0/t` | `€0–100` | `€100–200` | `€200–400` | `>€400` | **`TRAP` (`Mt/yr`)** |
|---|---:|---:|---:|---:|---:|---:|---:|
| `Legacy` (`air75 + EB20`) `AvgCI` | +10.36 | 9.26 | 0.52 | 0.48 | 0.00 | 0.13 | 0.03 |
| `Legacy` (`air75 + EB20`) `PhysM` | +7.71 | 7.04 | 0.03 | 1.74 | 0.16 | 0.09 | 1.36 |
| **`Fix50+pwl90` (`air75 + EB20`) `AvgCI`** | **+10.97** | **12.11** | 0.00 | 0.00 | 0.56 | 0.00 | **1.70** |
| **`Fix50+pwl90` (`air75 + EB20`) `PhysM`** | **+5.54** | **11.17** | 0.00 | 0.00 | 0.60 | 0.38 | **6.62** |
| `Fix50+pwl90` (`WH40 + EB20`) `AvgCI` | +13.72 | 14.16 | 1.25 | 0.00 | 0.00 | 0.00 | 1.70 |
| `Fix50+pwl90` (`WH40 + EB20`) `PhysM` | +9.30 | 13.15 | 1.29 | 0.00 | 0.00 | 0.38 | 5.52 |

*(Pure gas `224.0 kg/MWh_th` check on `Fix50+pwl90 air75 PhysM`: `Base = 60.88 Mt`, `Net = +3.56 Mt`.)*

**Country-level Eurozone roll-up (`Fix50 + pwl_90`, `air75 + EB20`, exact sums of all 14 rows per country):**

| Grid | `Q_fos` (`TWh`) | `GW_th` mean | `Steam EB2.0` peak (`GW_e`) | `ΔAvg` (`Mt`) | `ΔPhysM` (`Mt`) | `TRAP_Phys` (`Mt`) | `ΔCost` (`M€/yr`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `FR` | 40.24 | 4.59 | 7.38 | +6.38 | **+6.51** | 0.00 | **−893.2** |
| `NL` | 45.66 | 5.21 | 9.33 | +0.59 | **+2.23** | 0.00 | **−408.3** |
| `BE` | 20.94 | 2.39 | 4.10 | +1.47 | **+2.00** | 0.00 | **−190.3** |
| `ES` | 24.44 | 2.79 | 4.32 | +2.41 | **+0.01** | 0.42 | **−283.7** |
| `IT-N` | 47.05 | 5.37 | 9.03 | +0.55 | **+0.99** | 0.00 | **+830.3** |
| `DE-LU` | 93.47 | 10.67 | 17.94 | −0.43 | **−6.20** | **6.20** | **−483.5** |
| **6-EUR total** | **271.80** | **31.03** | **52.10** | **+10.97** | **+5.54** | **6.62** | **−1,428.7** |

**Key individual Eurozone segments (`Fix50 + pwl_90`, `air75 + EB20`, sorted by `PhysM €/tCO₂`):**

| Grid | Sector | Band (`Shf`) | `Q_fos` | Base `Mt` | Gas% | `dAvg` `Mt` | `dPhy` `Mt` | `€/tA` | `€/tP` | `M€/yr` | Flag |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `NL` | `Pulp and Paper` | `Steam` (`Flat`) | 2.73 | 0.61 | 55.9% | −0.037 | +0.082 | `TRAP` | −302 | −24.7 | `NEG_COST` |
| `NL` | `Chemicals` | `Steam` (`Flat`) | 31.65 | 8.38 | 55.9% | +0.143 | +1.515 | −1,999 | −189 | −286.1 | `NEG_COST` |
| `NL` | `Food, Bev. & Tob.` | `Steam` (`VEA_33`) | 5.41 | 1.22 | 64.8% | −0.052 | +0.115 | `TRAP` | −187 | −21.5 | `NEG_COST` |
| `FR` | `Pulp and Paper` | `Steam` (`Flat`) | 5.93 | 1.35 | 29.2% | +0.889 | +0.921 | −165 | −159 | −146.8 | `NEG_COST` |
| `FR` | `Chemicals` | `Steam` (`Flat`) | 9.68 | 2.33 | 29.2% | +1.541 | +1.593 | −156 | −151 | −239.8 | `NEG_COST` |
| `FR` | `Food, Bev. & Tob.` | `Steam` (`VEA_33`) | 12.55 | 3.06 | 36.9% | +1.808 | +1.862 | −137 | −133 | −247.2 | `NEG_COST` |
| `FR` | `Pulp and Paper` | `LT` (`Flat`) | 2.46 | 0.56 | 8.7% | +0.494 | +0.491 | −132 | −133 | −65.1 | `NEG_COST` |
| `FR` | `Food, Bev. & Tob.` | `LT` (`VEA_33`) | 3.31 | 0.81 | 11.0% | +0.698 | +0.688 | −107 | −109 | −74.8 | `NEG_COST` |
| `BE` | `Chemicals` | `Steam` (`Flat`) | 11.84 | 3.03 | 56.4% | +0.728 | +1.072 | −161 | −109 | −117.3 | `NEG_COST` |
| `ES` | `Food, Bev. & Tob.` | `LT` (`VEA_33`) | 1.46 | 0.35 | 16.7% | +0.245 | +0.117 | −49 | −103 | −12.0 | `NEG_COST` |
| `IT-N` | `Pulp and Paper` | `LT` (`Flat`) | 3.06 | 0.71 | 36.3% | +0.252 | +0.273 | +238 | +220 | +60.0 | |
| `IT-N` | `Food, Bev. & Tob.` | `LT` (`VEA_33`) | 2.14 | 0.49 | 43.9% | +0.156 | +0.168 | +290 | +270 | +45.3 | |
| `IT-N` | `Pulp and Paper` | `Steam` (`Flat`) | 16.65 | 3.85 | 93.3% | −0.005 | +0.185 | `TRAP` | +1,518 | +280.4 | |
| `DE-LU` | `Chemicals` | `LT` (`Flat`) | 3.01 | 0.71 | 12.2% | +0.235 | −0.244 | −122 | `TRAP` | −28.6 | `TRAP_PHY` |
| `DE-LU` | `Chemicals` | `Steam` (`Flat`) | 30.98 | 7.28 | 68.8% | −0.709 | −2.218 | `TRAP` | `TRAP` | −191.0 | `TRAP_PHY` |
| `DE-LU` | `Pulp and Paper` | `Steam` (`Flat`) | 20.88 | 5.02 | 68.8% | −0.444 | −1.461 | `TRAP` | `TRAP` | −128.8 | `TRAP_PHY` |
| `DE-LU` | `Food, Bev. & Tob.` | `Steam` (`VEA_33`) | 14.09 | 3.32 | 76.1% | −0.240 | −0.785 | `TRAP` | `TRAP` | −35.6 | `TRAP_PHY` |
| `ES` | `Chemicals` | `Steam` (`Flat`) | 7.32 | 1.69 | 41.9% | +0.608 | −0.166 | −168 | `TRAP` | −102.3 | `TRAP_PHY` |
| `ES` | `Pulp and Paper` | `Steam` (`Flat`) | 4.18 | 0.96 | 41.9% | +0.347 | −0.095 | −168 | `TRAP` | −58.4 | `TRAP_PHY` |
| `ES` | `Food, Bev. & Tob.` | `Steam` (`VEA_33`) | 4.64 | 1.11 | 49.1% | +0.361 | −0.099 | −131 | `TRAP` | −47.3 | `TRAP_PHY` |

*(Full 83-row table excluding `q_fos < 1e-4 TWh` is in `/tmp/rgw_heat/sector_macc/run_output.txt`, lines 87–169.)*

---

## 3. Non-`EUR` Native-Currency Extensions (`DK1`, `PL`, `SE3`) & 9-Country Physical Summary

| Grid (`Cur`, `Q_fos`, `Base Mt`) | Tariff | Net `Mt/yr` | `<0` | `0–100` | `100–200` | `200–400` | `>400` | `TRAP` | Top-sector native range (`PhysM`) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| `DK1` (`DKK`, 2.86 TWh, 0.70 Mt) | `Legacy` | +0.19 | 0.17 | 0.00 | 0.01 | 0.01 | 0.00 | 0.00 | |
| `DK1` (`DKK`) | `Fix50+pwl90` | **+0.21** | 0.20 | 0.01 | 0.00 | 0.00 | 0.00 | 0.00 | −669 to +31 `DKK/t` |
| `PL` (`PLN`, 20.47 TWh, 5.98 Mt) | `Legacy` | +0.36 | 0.20 | 0.13 | 0.01 | 0.00 | 0.01 | 0.00 | |
| `PL` (`PLN`) | `Fix50+pwl90` | **+1.22\*** | 1.17 | 0.04 | 0.00 | 0.00 | 0.00 | 0.00 | −484 to +63 `PLN/t` (`CurtNL_100`!\*) |
| `SE3` (`SEK`, 4.51 TWh, 1.23 Mt) | `Legacy` | +0.98 | 0.98 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | |
| `SE3` (`SEK`) | `Fix50+pwl90` | **+1.05** (`85.4%`) | 1.05 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | −2,111 to −1,509 `SEK/t` |

*\*`PL` saturation & fossil-margin warning:* `PL` `AvgCI` (`581.9 kg/MWh`) flags the top-8 `PL` rows as net `TRAP` (`−1.16 Mt`), while `CurtNL_100` (`380.3 kg/MWh`) treats cross-border imports (`dImp = +0.38..+0.45`) as `0` CO₂ and scales a `100 MW` curtailment factor to `2.34 GW_mean` (`23.4×` larger!). Total 2025 `PSE poze-redoze` curtailment is **`1.377 TWh/yr`** (`1.17 MtCO₂/yr` cap even at `100%` absorption at `846.1 kg/MWh` domestic `Foss`). Under domestic `Foss` (`846.1 kg/MWh`, `821–859` in every price bin), `COP_be = 2.60` (`PL Chemicals`) to `3.78` (pure gas).

**9-country combined currency-free physical-only summary (`Fix50 + pwl_90`, `air75 + EB20`):**
- `Q_fos = 299.64 TWh/yr`, `Base = 73.10 MtCO₂/yr`, `AvgCI` cut = **`+10.99 Mt/yr`**, `PhysM` net = **`+8.02 Mt/yr`** (`14.64 Mt` positive, **`6.62 Mt` `TRAP`** — unadjusted for `PL`/Eurozone fleet saturation below!).

---

## Limitations & Caveats

1. **Fleet-scale saturation & fixed 2025 prices:** Full `Steam_EB20` deployment across the 6 Eurozone countries implies **`52.10 GW_e`** peak draw (`DE-LU 17.94`, `NL 9.33`, `IT-N 9.03`, `FR 7.38`, `ES 4.32`, `BE 4.10 GW_e`; `NL Chemicals Steam` alone is `7.23 GW_e`, `PL` is `3.82 GW_e`). Holding 2025 hourly prices and MEFs fixed does **not** capture wholesale price rebound, negative-price cannibalization, curtailment exhaustion, or grid reinforcement CAPEX above `0.8 MW_e` (`€200/kW_e` would shift `E-boiler` costs upward — see `CASCADE_HP_EB.md`).
2. **`EU ETS` cap caveat:** Most `Chemicals`, `Pulp & Paper`, and large `Food` plants sit inside the `EU ETS` (allowance cap + MSR). Short-run smokestack `MtCO₂/yr` shifts shown here do not translate 1-to-1 into net EU emissions reductions unless allowances are cancelled or retired.
3. **Fuel-price vs emission-factor mismatch for coal/oil boilers:** Fuel-cost savings use P5's verified industrial natural gas price, whereas `Base Mt` and `g_mt` apply Eurostat's fossil-mix `EF_fos_th` (reflecting oil/coal in `PL Chemicals = 325` and `NL Chemicals = 265 kg/MWh_th`). Pure-gas sensitivity (`224.0 kg/MWh_th`) lowers Eurozone `Fix50+pwl90 PhysM` net cut from `+5.54` to **`+3.56 Mt/yr`**.
4. **Cross-border `dNL` vs domestic `Foss`:** `CurtNL` / `dNL` / `CurtNL_100` treat marginal imports as zero-CO₂ at the home border (relevant in `NL`, `BE`, `PL`, `DK1`); `DE-LU` uses `CurtPB` (`667.1 kg/MWh`) and `ES` uses `CurtF` (`337.1 kg/MWh`). `SE3` avoids the `dFoss` OLS artifact documented in `NORDIC_CL.md`.
5. **Regional proxies & data years:** `IndustryHeat-EU` & Eurostat use `2021` baselines paired with `2024–2025` power data; `IT-North` tariff/price/weather proxies national `IT`, `DK1` proxies national `DK`, and `SE3` proxies national `SE`. `VEA 2016` electricity profiles approximate shift thermal shapes; `GCV` fuel shares are applied to `LHV` IPCC emission factors (`~5%` GCV/LHV ratio difference between gas and coal). `BE` uses `ETS(EBO)` gas (`€67.50/MWh_th`; non-ETS is `€51.87/MWh_th`).
6. **Separable `<100 °C` & `Steam` buses:** Unlike `CASCADE_HP_EB.md`, mixed plants do not share an oversized `E-boiler` across both temperature bands here; `Cascade` reduces LCOH slightly further on mixed sites where `HP` and `E-boiler` coexist.
