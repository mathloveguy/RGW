# High-temperature industrial steam (`100–180 °C`): electric boiler + TES vs HTHP + TES audit (2025)

**P5 · Testing low-CAPEX resistance steam boilers (`DEA 310.1`, `η = 0.99`, `€95/kW_th`) + thermal energy storage (`TES`) against existing gas boilers (`η_LHV = 0.90`, `224.0 kg CO₂/MWh_th`) and industrial high-temperature heat pumps (`DEA 302.a/b`, air-source vs waste-heat-assisted) across 5 `EUR` industrial grids (`FR`, `DE-LU`, `ES`, `NL`, `IT-North`) plus 5 native-currency global contrast grids (`DK1`, `PL`, `AU SA1`, `AU VIC1`, `JP Kyushu`; zero FX pooling, zero PJM data).**

Roughly half of industrial heat demand sits above `90–100 °C`, where air-source HTHPs fall to `COP ≈ 1.42–1.48` at `120 °C` (`η_L = 0.42`) while still costing **`11×` more CAPEX per `kW_th` than a `10 kV` electric steam boiler (`€1,045` vs `€95/kW_th`)**. Five findings govern technology and tariff choice:

1. **In clean low-price grids (`FR`), oversized hybrid `E-boiler + TES` achieves the *lowest `LCOH` of any architecture* — beating even waste-heat-assisted `HP120w` (`COP = 2.55`) on `spot` and `top200_nl_ei`.** On `FR top200_nl_ei` (flat `1.0 MW_th`, `Gas = €69.60/MWh_th`, `LCOH = €70.60`), **`E-b 2.0/8` (`€588k` CAPEX — `2.7×` cheaper than `HP120a`, `4.3×` cheaper than `HP120w`) hits `€42.52/MWh_th` (`−€28.08`, `−67.9%` `CurtNL`, `−€185/tCO₂`)**, beating `HP120w` (`€46.34`), `HP90a` (`€49.44`), and `HP120a` (`€54.16`). **`E-b 4.0/24` (`€1.58M`, still below `HP120a`'s `€1.61M`) matches `HP120a`'s CO₂ cut (`−77.9%` vs `−78.1%`) at `€10.72/MWh_th` lower `LCOH` (`€43.44` vs `€54.16`).** Only under a real 5-band static tariff (`TURPE 7 LU EI`) with free `40 °C` waste heat does `HP120w` (`€53.85`, `−96.1%`) edge out `E-b 2.0/8` (`€55.62`, `−57.7%`). On real metered `1-shift VEA_62` (`FR top200`), `E-b 2.0/24` (`€54.66`) beats *both* `HP120w` (`€56.75`) and `HP120a` (`€68.61`).
2. **Sizing > `1.01 MW_e` unlocks TES; TES efficiency (`95%` vs `98%`) is second-order; static annual peak demand charges *kill* electric boilers.** Because `1.0 MW_e × 0.99 = 0.99 MW_th < 1.00 MW_th` flat demand, a `1.0 MW_e` e-boiler has **zero surplus to charge TES** (oversizing to `1.5–4.0 MW_e` is mandatory). Raising TES RTE from `95% → 98%` (`E-b 1.5/8`) shifts `LCOH` by only **`€0.03–€0.31/MWh_th`** (`0.0–0.7 pp` CO₂ across the 5 `EUR` grids; max `0.7 pp` on `DE-LU spot`: `+43.3% → +44.0%`), whereas **`DE-LU`'s `€100/kW-yr` annual peak charge (`std100`) forces ALL e-boiler sizes to `0.00 MW / 100% gas`** (since `E+Lev` energy savings `€73.1k/yr < €100k/yr` demand charge), and **`IT-N MTA3_host` forces ALL 9 non-gas architectures to `100%` gas**. Peak-coincident `top200_nl` lets the gas boiler cover the 200 scarcity hours at `€0` demand charge, unlocking `DE-LU E-b 2.0/8` (`−€8.45/MWh_th`) and `FR E-b 2.0/8` (`−€28.08/MWh_th`).
3. **Price competitiveness ≠ emissions reduction outside `FR` (`CI_be = 221.8 kg CO₂/MWh_el`).** Across 10 global grids (`P_e / P_g_LHV ≤ 1.100`, i.e., `P_e ≤ 0.99 × P_g_th`), wholesale hours below break-even span **`3.5%` (`IT-N`) to `68.1%` (`JP Kyushu FY25`)**, while `FR` (`55.5%`), `DK1` (`28.6%`), and `SA1` (`50.6%`) stay clean on `AvgCI` (`15.5 / 41.4 / 135.2 ≤ 221.8`). Yet on **fossil-dominated or gas-marginal grids**:
   - **`DE-LU` (`AvgCI 297.6`, `CurtPB 7.5% ≤ 222`):** e-boilers cut `LCOH` (`−€7.4` to `−€15.4/MWh_th` on `spot`/`host`) while **raising `AvgCI` (`+6.2%` to `+23.3%`) and `CurtPB` (`+21.0%` to `+61.8%`)** — even `HP120w` raises `CurtPB` `+17.0%`!
   - **`NL` (`AvgCI 245.7`, `CurtNL 23.4% ≤ 222`):** e-boilers *raise* `AvgCI` (`+1.7%` to `+11.0%`) yet **cut `CurtNL` (`−5.5%` to `−34.3%`)** by concentrating runs into low-price/curtailment hours.
   - **`ES` (`AvgCI 84.8`, `CurtF 9.1% ≤ 222`):** `E-b 2.0/8` cuts `AvgCI` `−31.0%` to `−35.2%` (`LCOH −€10.20` to `−€16.53/MWh_th`) yet **raises `CurtF` `+7.9%` to `+11.7%`**, whereas `HP120a`/`HP120w` cut `CurtF` (`−5.1%` to `−45.0%`).
   - **`IT-N` (`AvgCI 227.3`, `Foss 0.0% ≤ 222`):** `CurtNL` reads `98.5% ≤ 222` only because hydro/imports absorb residual-load slopes (disclosed explicitly; `AvgCI` rises `+0.1%..+0.9%`).
4. **TES CAPEX dominates `24 MWh_th` economics (`€3.82` to `€100/kWh_th`).** On `FR top200_nl_ei`, `E-b 2.0/24` swings from **`€36.72/MWh_th` (`−€211/tCO₂`)** at `DEA 141` (`€3.82/kWh_th`, `<100 °C` district-tank lower bound) to **`€49.04` (`−€134/t`)** at `P5` pressurized mid (`€50/kWh_th`, `25 yr`), **`€52.32` (`−€114/t`)** at `15 yr`, and **`€62.16` (`−€53/t`)** at `Ruths €100/kWh_th` upper bound (`E-b 1.5/8` stays **`€41.41–€49.89/MWh_th`**, `−€144` to `−€203/tCO₂`, across *every* TES cost tier).
5. **Dispatch-time carbon-shadow sweep (`€0–€300/tCO₂`) exposes a stark `gas-only` backfire in fossil-marginal grids — and a clean `grid+gas` crossover favoring `E-boiler + TES`.** Taxing *gas only* at `€300/tCO₂` drives **`DE-LU E-b 2.0/24` from `+55.7%` to `+202.9%` `CurtPB` emissions** (`+€7.9/MWh_th` above gas baseline; `+€13.4/MWh_th` vs `τ = 0` ex-tax `LCOH`). Pricing *both* grid `MEF` and gas at `€200–€300/tCO₂` flips **`DE-LU E-b 1.5/8` negative (`−10.8%`, `−€107/tCO₂`, `LCOH €66.7`)**, beating **`HP120a` (`€80.0`, `−8.9%`, `+€536/tCO₂`)** by **`€13.3/MWh_th` and `1.9 pp` CO₂ cut**.

All figures are AI-checked modeled LP/MILP dispatches on public `CC BY 4.0` / open 2025 datasets; they are not site bills, vendor quotes, human expert review, or realized emissions reductions (**zero PJM data**).

---

## 1. DEA Technology Catalogue parameters & cost-year basis (`WACC = 7.0%`)

Extracted verbatim from cached `dea_ind_heat.xlsx` (`Index!D2`: **`2019 EUR`**, sha `f6130519da17`), `dea_storage.xlsx` (`Index!D3`: **`2020 EUR`**, sha `5eaff3f3f242`), and PyPSA's `2025 EUR` mirror `pypsa_costs_2025.csv` (sha `081ce61a92e2`). Capital costs use `pypsa_25` (`2025 EUR`); `FOM` and `VOM_other` keep raw DEA `2019/2020 EUR` verbatim (`<€0.4/MWh_th` difference vs escalating `~1.19×`).

| Technology (`DEA` sheet) | `η` / `COP` | Min load | Life (yr) | Raw `CAPEX` (`2019/20 €`) | `pypsa_25` (`2025 €`) | `FOM` | `VOM_oth` |
|---|---|---:|---:|---:|---:|---:|---:|
| Electric steam boiler `10 kV` (`310.1`, `15 MW`) | `0.99` | `2%` | `25` | `€80,000/MW_th` | **`€94,960/MW_th`** | `€1,070/MW/yr` | `€0.50/MWh_th` |
| Gas steam boiler (`311.1c`, `20 MW`, existing) | `0.92` (`0.90` P5) | `15%` | `25` | `€54,545/MW_th` | `€63,307/MW_th` (`€0` inc.) | `€2,000/MW/yr` | `€1.00/MWh_th` |
| HTHP `≤125 °C` (`302.a`, `40 °C` WH, `1.5 MW`) | `2.55` WH (`1.42–1.48` air) | `25%` | `20` | `€871,200` (+`20%` ind.) | **`€1,044,562/MW_th`** dir. | `€970/MW/yr` | `€1.80/MWh_th` |
| HTHP `≤150 °C` (`302.b`, `80 °C` WH, `1.5 MW`) | `2.95` WH | `25%` | `20` | `€1,045,440` (+`20%` ind.) | `€1,253,475/MW_th` dir. | `€970/MW/yr` | `€1.80/MWh_th` |
| TES pressurized mid (`P5` primary `100–180 °C`) | `95%` (`98%` sens.) | — | `25` (`15`) | — | **`€50,000/MWh_th`** | `1.0%/yr` | `€0` |
| TES steel tank (`141`, `<100 °C`, `175 MWh`) | `98%` (`0.186%/d`) | — | `40` | `€3,036/MWh_th` | `€3,817/MWh_th` | `€8.81/MWh/yr` | `€0` |
| TES Ruths upper bound (`100–180 °C` steam) | `95%` | — | `25` | — | `€100,000/MWh_th` | `1.0%/yr` | `€0` |

*Context:* `DEA 143a` rock-bed (`2025`, `225 K`, `300 MWh_th`) = `€13,048/MWh_th`; `143b` molten salt (`2020 EUR`, `250 °C`, `200 MWh_th`) = `€92,220/MWh_th`. HTHP capacity is sized at `cap_e × mean(COP)` (generous to HTHP vs peak-demand sizing); e-boiler capacity at `cap_e × 0.99`. Existing gas boiler `FOM` cancels across all architectures and is omitted uniformly; gas `VOM_oth` (`€1.00/MWh_th`) applies to gas MWh served.

---

## 2. Electricity-to-gas ratio threshold & break-even grid CO₂ across 10 global grids

An e-boiler (`η_e = 0.99`) beats a gas boiler (`η_g = 0.90`, `201.6 kg/MWh_Hi` → `224.0 kg/MWh_th`) on fuel cost when **`P_e / P_g_LHV ≤ 1.100` (`P_e ≤ 0.99 × P_g_th`)** and on CO₂ when **`CI ≤ 221.8 kg CO₂/MWh_el`** (`210.7` with `95%` TES; `217.3` with `98%` TES). All currencies strictly native (zero FX pooling).

| Grid | Cur | `P_g_th` | `P_e_thr` | `P_e_mean` | `≤0 h` | `≤thr h` (`%`) | `host ≤thr h` | `AvgCI` | `Avg ≤222` | `MEF ≤222` | `Foss ≤222` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`FR`** | `EUR` | `69.60` | `68.91` | `61.07` | `732` | `4,858` (`55.5%`) | `4,237` | `15.5` | `100.0%` | `100.0%` | `0.0%` |
| `DE-LU` | `EUR` | `68.27` | `67.59` | `89.32` | `655` | `1,985` (`22.7%`) | `1,602` | `297.6` | `0.0%` | `7.5%` | `0.0%` |
| `ES` | `EUR` | `51.78` | `51.26` | `65.29` | `797` | `3,599` (`41.1%`) | `3,354` | `84.8` | `100.0%` | `9.1%` | `0.0%` |
| `NL` | `EUR` | `75.48` | `74.73` | `86.81` | `650` | `2,500` (`28.5%`) | `1,487` | `245.7` | `0.0%` | `23.4%` | `0.0%` |
| `IT-N` | `EUR` | `55.27` | `54.71` | `115.86` | `10` | `309` (`3.5%`) | `0` | `227.3` | `0.0%` | `98.5%`\* | `0.0%` |
| `DK1` | `DKK` | `462.34` | `457.72` | `605.30` | `521` | `2,503` (`28.6%`) | n/a | `41.4` | `100.0%` | `100.0%` | — |
| `PL` | `PLN` | `272.56` | `269.83` | `441.87` | `356` | `1,170` (`13.4%`) | n/a | `581.9` | `0.0%` | `4.1%` | — |
| `SA1` | `AUD` | `66.67` | `66.00` | `86.73` | `2,619` | `4,434` (`50.6%`) | n/a | `135.2` | `100.0%` | `27.0%` | — |
| `VIC1` | `AUD` | `66.67` | `66.00` | `77.89` | `2,077` | `4,563` (`52.1%`) | n/a | `716.1` | `0.0%` | `22.8%` | — |
| `Kyushu`† | `JPY` | `11,221` | `11,109` | `9,814` | `437` | `5,962` (`68.1%`) | n/a | `297.8` | `0.0%` | `19.3%` | — |

*\*`IT-N` `CurtNL` reflects hydro/import absorption in `d(CI·GEN)/d(NL)` (`Foss` is `0.0% ≤ 222`). †`Kyushu` uses FY2025 (Apr 2025–Mar 2026), JEPX floor `≤0.01 JPY/kWh`, MOEJ gas `218.6 kg/MWh_th` (`CI_be = 216.4`), `Curt100`.*

---

## 3. Equal-heat-service (`1.0 MW_th` flat, `8,760 h`) across 5 `EUR` grids

`LCOH` (`€/MWh_th`, `P5` pressurized TES `€50/kWh_th`, `25 yr`), `ΔCO₂%` vs gas baseline (`1,962.2 t/yr`), and physical abatement cost **`Ab_Phy`** (`€/tCO₂`; negative = saves money, `n/a` = increases emissions). `HP90a`/`HP120a` use real `R290`-calibrated `η_L = 0.42` (`COP_90 = 1.76–1.87`, `COP_120 = 1.42–1.48`); `HP120w` assumes `40 °C` free waste heat (`COP = 2.55`).

### 3A. Wholesale `spot` vs 2025 `host` tariff vs reformed `top200_nl` (key architectures)

| Grid (`Gas LCOH`, `MEF`) | Regime | `E-b 1.0/0` (`€94k`) | **`E-b 2.0/8`** (`€588k`) | `E-b 2.0/24` (`€1.39M`) | `E-b 4.0/24` (`€1.58M`) | `HP120a 0.8/8` (`~€1.6M`) | `HP120w 0.8/8` (`€2.53M`) |
|---|---|---:|---:|---:|---:|---:|---:|
| **`FR`** (`€70.60`, `CurtNL`) | `spot` | `47.85` / `−52.3%` | **`42.15` / `−68.1%`** | `48.65` / `−71.8%` | `43.01` / `−78.1%` | `53.87` / `−78.3%` | `45.99` / `−96.4%` |
| `FR` (`TURPE7_LU_EI`) | `host` | `56.76` / `−42.3%` | `55.62` / `−57.7%` | `62.79` / `−61.2%` | `62.31` / `−68.0%` | `62.99` / `−70.4%` | **`53.85` / `−96.1%`** |
| `FR` (`top200_nl_ei`) | `top200` | `48.13` / `−52.1%` | **`42.52` / `−67.9%`** | `49.04` / `−71.6%` | `43.44` / `−77.9%` | `54.16` / `−78.1%` | `46.34` / `−95.7%` |
| **`DE-LU`** (`€69.27`, `CurtPB`) | `spot` | `59.24` / `+31.8%` | `56.25` / `+49.2%` | `63.77` / `+55.7%` | **`53.89` / `+61.8%`** | `69.34` / `+67.7%` | `54.81` / `+17.0%` |
| `DE-LU` (`E+Lev 13.03`) | `host` | `61.88` / `+21.0%` | `60.82` / `+33.1%` | `68.70` / `+38.1%` | `61.26` / `+41.9%` | `73.85` / `+38.7%` | **`60.02` / `+17.0%`** |
| `DE-LU` (`top200_nl`) | `top200` | `61.88` / `+21.0%` | `60.82` / `+33.1%` | `68.70` / `+38.1%` | `61.26` / `+41.9%` | `73.85` / `+38.7%` | **`60.03` / `+17.0%`** |
| **`ES`** (`€52.78`, `CurtF`) | `spot` | `39.22` / `+12.0%` | **`36.24` / `+11.7%`** | `43.58` / `+14.5%` | `38.27` / `+3.8%` | `50.44` / `−5.1%` | `46.47` / `−45.0%` |
| `ES` (`6.1TD_seg4`) | `host` | `42.88` / `+8.8%` | **`42.58` / `+7.9%`** | `50.08` / `+10.0%` | `47.23` / `+1.0%` | `54.54` / `−5.7%` | `51.42` / `−43.7%` |
| `ES` (`top200_nl`) | `top200` | `39.22` / `+12.0%` | **`36.24` / `+11.7%`** | `43.58` / `+14.5%` | `38.27` / `+3.8%` | `50.44` / `−5.1%` | `46.47` / `−45.0%` |
| **`NL`** (`€76.48`, `CurtNL`) | `spot` | `64.49` / `−5.5%` | `59.80` / `−11.5%` | `67.33` / `−11.5%` | `55.15` / `−25.6%` | `71.02` / `−11.0%` | **`53.89` / `−54.6%`** |
| `NL` (`ATR85_S5`) | `host` | `72.72` / `−11.5%` | `74.74` / `−20.3%` | `82.95` / `−21.2%` | `80.78` / `−34.3%` | `83.81` / `−14.2%` | **`67.22` / `−52.4%`** |
| `NL` (`top200_nl_s5`) | `top200` | `65.39` / `−6.6%` | `61.32` / `−13.6%` | `68.96` / `−13.8%` | `57.43` / `−27.9%` | `72.72` / `−11.0%` | **`55.22` / `−54.5%`** |
| **`IT-N`** (`€56.26`, `CurtNL`) | `spot` | **`56.28` / `−2.5%`** | `60.79` / `−4.7%` | `69.52` / `−4.7%` | `69.91` / `−8.6%` | `71.93` / `−5.5%` | `69.61` / `−59.2%` |
| `IT-N` (`MTA3_host`) | `host` | `57.31` / `0.0%` | `62.72` / `0.0%` | `71.47` / `0.0%` | `73.56` / `0.0%` | `73.87` / `0.0%` | `83.83` / `0.0%` |

*(Selected `AvgCI` deltas on `spot`: `FR E-b 2.0/8 −65.7%`, `DE-LU E-b 2.0/8 +14.0%`, `ES E-b 2.0/8 −35.2%`, `NL E-b 2.0/8 +6.4%`, `IT-N E-b 2.0/8 +0.3%`. `E-b 1.5/8` `95% → 98%` RTE moves `LCOH` by `€0.03–€0.31/MWh_th` across all 5 grids, e.g. `FR spot 45.17 → 44.86`, `−64.4% → −65.0%`.)*

### 3B. Key sensitivities (`DE-LU std100`, `TES` CAPEX tiers, `HP90a η_L=0.50`, `HP150w`)

- **`DE-LU std100` (`E+Lev 13.03 + €100/kW-yr` annual peak demand charge):** `E-b 1.0/0`, `1.5/8`, and `2.0/24` all dispatch **`0.00 MW / 100.0% gas`** (`LCOH €70.31 / €75.21 / €84.48`, deadweight CAPEX loss); `HP120a` drops to `57.9%` gas (`peak 0.80 MW`, `€82.98`); `HP120w` hits `€69.02` (`−€0.25`, `0.7%` gas, `CurtPB +18.2%`).
- **`TES` CAPEX & life (`FR top200_nl_ei`, `LCOH / Ab_Phy`):**
  - `E-b 1.5/8 (95%)`: `DEA 141 €41.41 (−€203/t)` | `P5 25 yr €45.52 (−€175/t)` | `P5 15 yr €46.61 (−€167/t)` | `Ruths €49.89 (−€144/t)`.
  - `E-b 2.0/24 (95%)`: `DEA 141 €36.72 (−€211/t)` | `P5 25 yr €49.04 (−€134/t)` | `P5 15 yr €52.32 (−€114/t)` | `Ruths €62.16 (−€53/t)`.
- **`HP90a (η_L=0.50)` & `HP150w (80 °C WH, DEA 302.b)` on `FR top200_nl_ei`:** `HP90a50` (`COP 2.15`, `€2.20M`) = `€47.62 (−92.4%, −€111/t)`; `HP150w` (`COP 2.95`, `€3.36M`) = `€52.57 (−96.4%, −€83/t)`. On `DE-LU`, both remain `CurtPB ≥ 0` (`+39.1%` and `−0.0%`).

---

## 4. Real metered industrial loads (`VEA 2016`, `CC BY 4.0`, `tsv=0e4a6f0394eb`)

Under variable factory loads (`mean 1.000 MW_th`), `HP120a` must double capacity (`1.6 MW_e` ≈ **`€2.77M–€2.81M`**), whereas `E-b 2.0/0` (`€188k`) and `E-b 2.0/24` (`€1.39M`) stay **`2×–15×` cheaper**.

| Grid / Load / Tariff | `E-b 2.0/0` (`€188k`) | **`E-b 2.0/24`** (`€1.39M`) | `HP120a 1.6/8` (`€2.8M`) | `HP120w 0.8/8` (`€2.53M`) |
|---|---:|---:|---:|---:|
| `FR` `VEA_33 2-shift` `host` | `61.24` / `−37.2%` (`−112/t`) | `65.53` / `−55.5%` (`−41/t`) | `75.54` / `−71.3%` (`+31/t`) | **`57.17` / `−94.7%` (`−63/t`)** |
| `FR` `VEA_33 2-shift` `top200` | `50.81` / `−49.0%` (`−180/t`) | `52.32` / `−66.2%` (`−123/t`) | `63.61` / `−81.0%` (`−39/t`) | **`49.39` / `−94.5%` (`−100/t`)** |
| `FR` `VEA_62 1-shift` `host` | `65.77` / `−25.0%` (`−86/t`) | `67.37` / `−52.0%` (`−28/t`) | `79.83` / `−58.2%` (`+71/t`) | **`64.17` / `−81.6%` (`−35/t`)** |
| `FR` `VEA_62 1-shift` `top200` | `57.42` / `−33.4%` (`−176/t`) | **`54.66` / `−62.3%` (`−114/t`)** | `68.61` / `−71.2%` (`−12/t`) | `56.75` / `−81.5%` (`−76/t`) |
| `DE-LU` `VEA_33` `top200` | `64.16` / `+21.6%` | `70.34` / `+29.6%` | `83.48` / `+45.0%` | **`64.12` / `+18.6%`** |
| `DE-LU` `VEA_62` `top200` | **`65.90` / `+17.2%`** | `71.26` / `+26.1%` | `85.46` / `+37.4%` | `69.34` / `+14.5%` |

---

## 5. Dispatch-time CO₂ shadow-price sweep (`spot`, ex-shadow `LCOH / ΔPhys% / Ab_Phy`)

| Grid (`MEF`) | Mode | `τ` (`€/t`) | `E-b 1.5/8` | `E-b 2.0/24` | `HP120a` | `HP120w` |
|---|---|---:|---:|---:|---:|---:|
| **`FR`** (`CurtNL`) | `gas_only` | `0 → 300` | `45.2 (−64.4%) → 52.6 (−88.1%, −91/t)` | `48.6 (−71.8%) → 54.8 (−90.8%, −78/t)` | `53.9 (−78.3%) → 57.5 (−91.4%, −64/t)` | `46.0 (−96.4%, −114/t)` |
| **`DE-LU`** (`CurtPB`) | `gas_only` | `0 → 300` | `59.4 (+43.3%) → 76.2 (+201.5%)` | `63.8 (+55.7%) → 77.2 (+202.9%)` | `69.3 (+67.7%) → 75.9 (+112.7%)` | `54.8 (+17.0%) → 54.9 (+17.0%)` |
| **`DE-LU`** (`CurtPB`) | `grid+gas` | `200 / 300` | **`66.7 (−10.8%, −107/t)`** | `73.2 (−14.3%, +123/t)` | `78.5 (−5.9%) / 80.0 (−8.9%)` | `55.7 (+13.3%) / 57.1 (+10.9%)` |
| **`ES`** (`CurtF`) | `gas_only` | `0 → 300` | `38.8 (+14.0%) → 53.1 (+43.7%)` | `43.6 (+14.5%) → 53.8 (+40.1%)` | `50.4 (−5.1%) → 58.4 (+1.4%)` | `46.5 (−45.0%, −62/t)` |
| **`ES`** (`CurtF`) | `grid+gas` | `300` | **`46.4 (−6.2%, −461/t)`** | `53.2 (−10.2%, +17/t)` | `50.8 (−6.5%, −134/t)` | `46.5 (−45.3%, −61/t)` |
| **`NL`** (`CurtNL`) | `gas_only` | `0 → 300` | `63.7 (−8.3%) → 75.8 (+23.4%)` | `67.3 (−11.5%) → 76.2 (+17.0%)` | `71.0 (−11.0%) → 75.0 (−12.8%, −51/t)` | `53.9 (−54.6%, −184/t)` |
| **`NL`** (`CurtNL`) | `grid+gas` | `200` | `65.2 (−17.4%, −289/t)` | `69.1 (−22.7%, −145/t)` | `71.4 (−12.8%, −176/t)` | `54.2 (−55.6%, −179/t)` |
| **`IT-N`** (`CurtNL`) | `grid+gas` | `300` | `60.7 (−4.1%, +482/t)` | `69.6 (−5.4%, +1,090/t)` | `78.2 (−20.5%, +478/t)` | `69.9 (−62.8%, +97/t)` |

---

## 6. Verification, reproduce & limits

**Global LP & HiGHS MILP checks (`E-b 2.0/24`, `95%` RTE, `spot`, `≤0 €/MWh` binaries):**
- `max|rebill − LP| = €0.000000/yr`, `max_sim = 0.00e+00`, heat/cyclic TES balance residuals `< 1e-5`.
- Exact MILP vs guard LP (`mip_gap = 0.0e+00` on all 4 grids): **`FR`** `732` bins, `€287,330.17` vs `€287,330.17` (`diff €0.00`, `neg_dis=0.0`); **`DE-LU`** `655` bins, `diff +€0.07` (`neg_dis=3.0`); **`ES`** `797` bins, `diff €0.00` (`neg_dis=0.0`); **`NL`** `650` bins, `diff +€0.10` (`sim=2.4e-14`, `neg_dis=2.0`).

```bash
python3 projects/industrial-heat/marginal/eboiler_steam.py
```

**Limits and remaining uncertainties:**
- **Dual-fuel `top200_nl` network-fee free-riding:** Because the backup gas boiler covers all `200` net-load scarcity hours at `0.00 MW_e`, every `EUR` hybrid under pure `top200_nl` pays **`€0` network capacity/volumetric charge** (e.g., `FR E-b 2.0/8`: `€310,123` vs `spot €306,915`, diff `€3,208` = `€0.50/MWh` `accise EI` only; `NL` diff = `EB S5` only). Real utilities applying `top200_nl` to dual-fuel hybrids would need a fixed connection/reservation fee to preserve network revenue recovery.
- **No grid-connection CAPEX & conservative HTHP CAPEX:** `2–4 MW_e` e-boilers on a `1 MW_th` site assume existing HV/MV substation headroom; dedicated switchgear/transformer upgrades (`~€50–€150/kW_e` site-specific) can narrow the gap versus `0.8 MW_e` HTHPs. Conversely, omitting `DEA 302.a/b`'s `+20%` indirect investment (`€208.9k/MW_th` on `302.a`) favors HTHPs, making the e-boiler CAPEX/`LCOH` advantage conservative.
- **Scale & cost-year basis:** `DEA 310.1` references a `15 MW` `10 kV` boiler (`€95/kW_th`); smaller `1–4 MW` skid units carry higher specific cost (`+30–80%`). `DEA 141` (`€3.82/kWh_th`) applies only `<100 °C` at district scale (`175 MWh_th`), shown strictly as a lower bound alongside `P5 €50` and `Ruths €100/kWh_th`. `FOM`/`VOM_other` remain in `2019/2020 EUR` verbatim.
- **Foresight & emissions:** Perfect annual foresight (`no` DA/RT forecast errors); `gas_only` omits power-sector EU ETS pass-through beyond observed 2025 prices; `IT-N CurtNL` reflects hydro/import slopes rather than zero-carbon surplus. Epistemic status: **AI-check modeled simulation only** (no site bills, vendor quotes, human expert review, or realized emissions).

[Back to marginal-rate test](README.md) · [Real load & VFD](REAL_LOAD_VFD.md) · [Industrial heat](../README.md)