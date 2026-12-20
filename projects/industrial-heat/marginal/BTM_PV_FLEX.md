# Behind-the-meter industrial solar PV (`0–2.0 MW_dc`) + HTHP / E-boiler + TES audit (2025)

**P5 · Co-optimizing commercial rooftop PV (`DEA 2025 EUR`, `€904.10/kW_e` AC applied conservatively per `MW_dc` — see §1/§5, `FOM 1.3559%/yr`, `37.5 yr`) with `HP90a 0.8/8` (`η_L = 0.42`), `E-b 2.0/8` (`η = 0.99`), `8 MWh_th` TES, and gas backup across 5 European hubs (`ES` Madrid, `IT-N` Milan, `FR` Lyon, `NL` Rotterdam, `DE-LU` Ruhr; strictly `EUR` ex-tax, zero FX pooling, zero PJM data), testing `zero_export` vs `spot_export` (`max(0, spot)`) plus real metered `VEA_62`/`VEA_33` loads and off-grid-import pure PV in `ES` & `IT-N`.**

Five findings govern whether behind-the-meter (`BTM`) industrial PV actually cuts costs, utility shortfalls, and marginal emissions:

1. **At commercial rooftop CAPEX (`€80,981/MW_dc-yr` → `€53.7–€70.9/MWh` LCOE), BTM PV *raises* `LCOH` in 4 of 5 grids — lowering `LCOH` *only* in high-price `IT-North` (`€115.86/MWh` mean) — while utility ground-mount PV (`€595/kW_dc` → `€38.7–€51.1/MWh`) turns `NL` and `DE-LU` NPV-positive.** Adding `1.0 MW_dc` rooftop PV (`Fix50+t200`, `spot_export`) drops `IT-N` `HP90a` `€85.33 → €80.39` (`E-b 2/8`: `€73.11 → €68.17`), yet raises `LCOH` in `ES` (`+€3.61`), `FR` (`+€3.92`), `NL` (`+€1.77`), and `DE-LU` (`+€1.36`) on `E-b 2/8`. At `utility` PV CAPEX (`€58,293/MW_dc-yr`), `1.0 MW_dc` beats `0 PV` in `NL` (`€67.44 → €66.62`) and `DE-LU` (`€63.10 → €61.87`). Under `PVGIS` typical-year scaling (`×0.838 NL`, `×0.850 DE-LU`, correcting for 2025's record `KNMI`/`DWD` sunshine), `1.0 MW_dc` rooftop `LCOH` rises `+€1.21` (`NL`) and `+€1.18/MWh_th` (`DE-LU`).
2. **BTM PV cannibalizes `spot ≤ 0` grid surplus heavily in sunny/windy `EU` (`9.8%–21.5%` self-consumed under `zero_export`; `29.8%–42.4%` under `spot_export` in `FR`/`DE-LU`) — and *net-negative delivered import prices (`spot + tax < 0`) force `6.1%–21.0%` PV curtailment even with `spot_export`!* ** On `E-b 2.0/8 + 2.0 MW_dc` (`zero_export`), the share of self-consumed PV occurring during `spot ≤ 0` hours is **`21.5%` (`DE-LU`, `462/2,145 MWh`; `464/972 = 47.7%` of displaced grid import!)**, **`20.5%` (`FR`)**, **`16.4%` (`NL`)**, **`9.8%` (`ES`)**, and **`0.5%` (`IT-N`)**. With `spot_export` (`exp = 0` at `spot ≤ 0`), net-negative delivered import hours (`spot + tax < 0`) force **`21.0%` (`ES`), `12.1%` (`NL`), `9.3%` (`FR`), `6.1%` (`DE-LU`), and `0.0%` (`IT-N`)** of PV output to be curtailed behind the meter whenever TES is full (raw `spot < 0` PV shares are `20.98% ES, 24.07% NL, 20.72% FR, 23.35% DE-LU, 0.00% IT-N`, filtered by `€0.50/€3.21/€13.03` taxes).
3. **`zero_export` delivers *far* deeper onsite CO₂ cuts than `spot_export` — flipping `ES` and `DE-LU` `E-b 2.0/8` negative on `CurtF`/`CurtPB`!** Because `spot_export` sells PV into the grid instead of displacing gas whenever `spot > P_g_th`, `Gas%` barely moves (`ES E-b 2/8`: `42.1% → 42.1%`; `IT-N HP90a`: `62.9% → 62.9%`). By contrast, `zero_export` (`2.0 MW_dc`) cuts **`ES E-b 2.0/8` `CurtF` from `+11.7% → −22.0%` (`−€61/tCO₂`, `LCOH €49.75`)**, **`NL` `CurtNL −13.6% → −32.7%` (`AvgCI +5.9% → −19.0%`, `−€31/tCO₂`)**, and **`DE-LU` `CurtPB +33.1% → −1.1%` (`+€285/tCO₂`)**, while `spot_export` shifts the benefit into external grid export credits (`netPhy%`: `DE-LU −27.6%`, `IT-N −30.4%`, `NL −36.9%`, reported strictly separately).
4. **Under `Basis A Fix50+t200`, adding PV preserves *exact* `50.0%` utility revenue recovery (`%R_ref`), whereas legacy/NCP tariffs fluctuate wildly (`0%–185%`); daytime `VEA_62` 1-shift actually *increases* `zero_export` PV curtailment due to idle weekends.** At `1.0 MW_dc` (`spot_export`), `Fix50+t200` locks `%R_ref = 50.0%` on every grid, while `Legacy` ranges `0%` (`IT-N`, `DE-LU E-b`) to `133%` (`DE-LU HP90a`) and `NCP_monthly` hits `0%–185%`. On real metered `VEA_62` (`Wd/We = 10.24`), `zero_export` `2.0 MW_dc` curtailment jumps to **`34%–51%`** on `HP90a` (vs `17.3%–36.5%` flat) because weekend solar hits idle plant demand once `8 MWh_th` TES fills; `E-b 2.0/8` (`2×` power) halves it (`12%–34%`).
5. **Off-grid-import pure `PV + TES + Gas` (`grid_cap = 0`) beats grid-only electrification on `€/tCO₂` in gas-heavy `IT-N`, but loses to grid-connected `Fix50+t200` in `ES`.** In **`IT-N`**, `E-b 2/8 + 4 MW PV` (`8 MWh` TES) abates **`−52.1%` CO₂ at `+€123/tCO₂`** (`LCOH €70.63`) and `HP90a + 2 MW PV` **`−45.9%` at `+€141/tCO₂`** — far cheaper than grid-connected `spot` `HP90a` (`+€630/t`) or `E-b 2/8` (`+€1,608/t`). In **`ES`**, pure `PV + E-b 2/8` (`2–4 MW PV`) costs **`+€96/tCO₂`** (`€60.03–€65.42`), whereas grid-connected `Fix50+t200` `HP90a` (`−€52/t`) and `E-b 2/8 + 2 MW PV` `zero_export` (`−€61/t`) are cash-positive.

All figures are AI-checked modeled LP/MILP simulations on public `2025` ERA5/JRC/Energy-Charts/SMARD datasets; they do not represent site bills, interconnection quotes, human expert review, or realized emissions (**zero PJM data**).

---

## 1. ERA5 2025 PV yields vs EU JRC PVGIS v5.3 & DEA 2025 costs (`WACC = 7%`)

Hourly Open-Meteo ERA5 radiation (`UTC`, preceding-hour midpoint `t − 30 min`, `tilt = 20° S`, albedo `0.20`, `NOCT = 45 °C`, `γ = −0.38%/°C`, `14%` system loss, `DC/AC = 1.20`), aligned by exact UTC timestamp (`8,759/8,760` hrs matched; `2024-12-31 23:00Z` CET-start boundary verified nighttime `0.0`). `DEA 2025 EUR` (`pypsa_costs_2025.csv`, sha `081ce61a92e2`, quoted in **`EUR/kW_e` AC inverter capacity** embedding DEA's DC/AC ratio — applied conservatively here per `MW_dc`): commercial rooftop `€904.10/kW_e`, `FOM 1.3559%/yr`, `37.5 yr` (`€80,981/MW-yr`); utility ground-mount `€594.86/kW_e`, `FOM 2.1982%/yr`, `37.5 yr` (`€58,293/MW-yr`).

| Hub (`Grid`) | `ERA5` / `PVGIS` SHA-256 | `POA` (`kWh/m²`) | `ERA5 2025` (`kWh/kWp`) | `PVGIS v5.3` (`kWh/kWp`) | Diff (`%`) | `CF` (`%`) |
|---|---|---:|---:|---:|---:|---:|
| Madrid (`ES`) | `3d332fcff939` / `7670e3f5ba28` | `1,880.1` | `1,506.9` | `1,570.5` | `−4.0%` | `17.20%` |
| Milan (`IT-N`) | `f00178ef793d` / `881ea916d497` | `1,561.3` | `1,274.0` | `1,309.5` | `−2.7%` | `14.54%` |
| Lyon (`FR`) | `191f6ebfb7fb` / `1c56c2047195` | `1,591.2` | `1,301.9` | `1,242.3` | `+4.8%` | `14.86%` |
| Rotterdam (`NL`) | `7cda28a07923` / `0e8d9c669a02` | `1,424.4` | `1,184.6` | `992.8` | `+19.3%`\* | `13.52%` |
| Ruhr (`DE-LU`) | `c4266b11fa0e` / `c6413da747f8` | `1,374.3` | `1,141.7` | `970.8` | `+17.6%`\* | `13.03%` |

*\*Consistent with official `KNMI` (NL: `2,124 h` vs `1,774 h` norm, 2nd-sunniest year on record; `+14%` irradiance) and `DWD` (DE: top-5 sunniest since 1951; spring blocking highs).*

---

## 2. Flat `1.0 MW_th` (`Fix50+t200`, `Basis A`): `zero_export` vs `spot_export`

Selected `0` vs `1.0` vs `2.0 MW_dc` commercial rooftop PV rows (`%R_ref = 50.0%` for all rows; `dPhy%` = onsite heat CO₂ vs `1,962.2 t/yr` gas baseline; `netPhy%` subtracts positive-price export credit `pv_exp × MEF_t` separately). Full `0/0.5/1.0/2.0 MW_dc` tables in `/tmp/rgw_heat/btm_pv/run_out.txt`.

| Grid (`Gas LCOH`, `MEF`) | Arch + PV | Mode | `LCOH` | `Gas%` | `PVu_neg` / `pos` (`MWh`) | `PVexp` | `Curt%` | `dAvg%` | `dPhy%` | `netPhy%` | `Ab_Phy` |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`ES`** (`52.78`, `CurtF`) | `HP90a + 0 / 2 MW` | `zero` | `50.31 → 59.99` | `18.8→14.2` | `169 / 1,745` | `0` | `36.5%` | `−76.6%` | `−54.4%` | `−54.4%` | `+59/t` |
| `ES` | `E-b 2/8 + 0 / 2 MW` | `zero` | `38.81 → 49.75` | `42.1→32.2` | `234 / 2,147` | `0` | `21.0%` | `−51.6%` | **`−22.0%`** | `−22.0%` | **`−61/t`** |
| `ES` | `E-b 2/8 + 2 MW` | `spot` | `46.02` | `42.1%` | `234 / 1,214` | `933` | `21.0%` | `−41.5%` | `−11.1%` | `−28.7%` | `−272/t` |
| **`IT-N`** (`56.26`, `CurtNL`) | `HP90a + 0 / 1 / 2 MW` | `zero` | `85.33 / 81.92 / 82.52` | `62.9→42.7` | `8 / 2,099` | `0` | `17.3%` | `−51.0%` | `−51.4%` | `−51.4%` | `+228/t` |
| `IT-N` | `HP90a + 2 MW` | `spot` | **`75.46`** | `62.9%` | `8 / 1,074` | `1,461` | `0.2%` | `−30.3%` | `−30.7%` | `−46.3%` | `+279/t` |
| `IT-N` | `E-b 2/8 + 0 / 2 MW` | `spot` | `73.11 →` **`63.24`** | `93.4%` | `13 / 314` | `2,221` | `0.0%` | `−3.4%` | `−5.7%` | `−30.4%` | `+544/t` |
| `IT-N` | `E-b 2/8 + 2 MW` | `zero` | `76.72` | `68.4%` | `13 / 2,535` | `0` | `0.0%` | `−28.4%` | **`−30.7%`** | `−30.7%` | `+297/t` |
| **`FR`** (`70.60`, `CurtNL`) | `HP90a + 0 / 2 MW` | `zero` | `52.75 → 62.30` | `8.8→6.6` | `341 / 1,625` | `0` | `24.5%` | `−91.3%` | `−90.4%` | `−90.4%` | `−41/t` |
| `FR` | `E-b 2/8 + 0 / 2 MW` | `zero` | `45.83 → 56.08` | `29.5→23.4` | `483 / 1,878` | `0` | `9.3%` | `−73.0%` | `−74.7%` | `−74.7%` | `−87/t` |
| `FR` | `E-b 2/8 + 2 MW` | `spot` | `53.66` | `29.4%` | `483 / 1,139` | `739` | `9.3%` | `−66.8%` | `−68.5%` | `−70.1%` | `−110/t` |
| **`NL`** (`76.48`, `CurtNL`) | `HP90a + 0 / 2 MW` | `zero` | `70.23 → 75.60` | `8.7→6.9` | `258 / 1,533` | `0` | `24.4%` | `−57.2%` | `−50.8%` | `−50.8%` | `−8/t` |
| `NL` | `E-b 2/8 + 0 / 2 MW` | `zero` | `67.44 → 74.20` | `56.4→45.8` | `341 / 1,743` | `0` | `12.1%` | `−19.0%` | **`−32.7%`** | `−32.7%` | `−31/t` |
| `NL` | `E-b 2/8 + 2 MW` | `spot` | `70.98` | `55.7%` | `341 / 825` | `918` | `12.1%` | `−8.6%` | `−22.2%` | `−36.9%` | `−110/t` |
| **`DE-LU`** (`69.27`, `CurtPB`) | `HP90a + 0 / 2 MW` | `zero` | `70.97 → 74.90` | `20.1→15.4` | `343 / 1,491` | `0` | `19.7%` | `−48.9%` | `+1.5%` | `+1.5%` | `n/a` |
| `DE-LU` | `E-b 2/8 + 0 / 2 MW` | `zero` | `63.10 → 69.99` | `69.0→55.8` | `462 / 1,683` | `0` | `6.1%` | `−16.3%` | **`−1.1%`** | `−1.1%` | `+285/t` |
| `DE-LU` | `E-b 2/8 + 2 MW` | `spot` | `65.81` | `67.6%` | `462 / 627` | `1,056` | `6.1%` | `−4.3%` | `+11.1%` | `−27.6%` | `n/a` |

**Grid-import displacement (`E-b 2/8`, `0 → 2 MW_dc` `zero_export`):** `DE-LU` `dImp_neg = −464` vs `dImp_pos = −508 MWh` (`47.7%` of displaced imports at `spot ≤ 0`!), `dGas = −1,159 MWh_th`; `FR` `−485 / −1,335`; `NL` `−343 / −801`; `ES` `−234 / −1,271`; `IT-N` `−13 / −315` (`dGas = −2,190 MWh_th`).

**Tariff interaction at `1.0 MW_dc` PV (`spot_export`, `E-b 2/8` `LCOH / %R_ref / onsite ΔPhys%`):** `ES` `Leg 44.52/55%/−2.6%`, `F50 42.42/50%/+0.3%`, `NCP 53.89/110%/−9.2%`; `FR` `Leg 58.04/128%/−58.3%`, `F50 49.75/50%/−68.2%`, `NCP 66.14/185%/−54.0%`; `NL` `Leg 80.00/76%/−18.5%`, `F50 69.21/50%/−18.0%`, `NCP 80.44/0%/−8.3%`; `DE-LU` `Leg 74.03/0%/−7.0%`, `F50 64.46/50%/+22.0%`, `NCP 72.59/69%/−2.8%`; `IT-N` `Leg/NCP 57.22/0%/−1.9%`, `F50 68.17/50%/−5.2%`.

---

## 3. Real metered `VEA_62` 1-shift & `VEA_33` 2-shift (`Fix50+t200`, `2.0 MW_dc` PV)

`LCOH / Curt% / onsite ΔPhys%` comparing `0 PV`, `2.0 MW zero_export`, and `2.0 MW spot_export`:

| Grid | Load | `HP90a`: `0PV` / `2z` / `2s` | `E-b 2/8`: `0PV` / `2z` / `2s` |
|---|---|---|---|
| `ES` | `VEA_62` 1-sh | `59.07/0%/−14%` \| `70.71/51%/−40%` \| `66.29/25%/−35%` | `45.77/0%/+10%` \| `57.95/34%/−18%` \| `52.98/23%/−7%` |
| `ES` | `VEA_33` 2-sh | `54.91/0%/−18%` \| `65.40/45%/−47%` \| `62.12/24%/−42%` | `42.58/0%/+13%` \| `54.00/27%/−18%` \| `49.80/22%/−7%` |
| `IT-N` | `VEA_62` 1-sh | `86.68/0%/−13%` \| `88.37/34%/−38%` \| `76.82/0%/−20%` | `73.77/0%/−3%` \| `79.63/12%/−25%` \| `63.90/0%/−4%` |
| `FR` | `VEA_62` 1-sh | `66.10/0%/−61%` \| `77.14/40%/−64%` \| `73.95/18%/−62%` | `55.59/0%/−50%` \| `67.06/24%/−56%` \| `63.44/13%/−51%` |
| `DE-LU` | `VEA_62` 1-sh | `78.02/0%/+34%` \| `84.92/36%/−9%` \| `80.52/15%/−1%` | `67.96/0%/+22%` \| `76.70/18%/−6%` \| `70.93/9%/+5%` |

---

## 4. Pure PV + TES + gas (`grid_cap = 0`, zero-export) & sensitivities

| Hub (`Gas LCOH`) | Config (`TES = 8 MWh_th`) | `1 MW_dc` `LCOH / dCO₂ / Ab` | `2 MW_dc` `LCOH / dCO₂ / Ab` | `4 MW_dc` `LCOH / dCO₂ / Ab` |
|---|---|---|---|---|
| `ES` (`52.78`) | `HP90a` (`0.8/8`) | `65.96 / −34.2% / +172/t` | `66.10 / −52.0% / +114/t` | `80.10 / −60.9% / +200/t` |
| `ES` (`52.78`) | `E-b 2/8` | `59.58 / −17.0% / +178/t` | **`60.03 / −33.9% / +96/t`** | **`65.42 / −58.9% / +96/t`** |
| `IT-N` (`56.26`) | `HP90a` (`0.8/8`) | `71.09 / −28.3% / +234/t` | **`70.73 / −45.9% / +141/t`** | `83.66 / −56.1% / +218/t` |
| `IT-N` (`56.26`) | `E-b 2/8` | `63.94 / −14.4% / +238/t` | `65.22 / −28.7% / +139/t` | **`70.63 / −52.1% / +123/t`** |

*Note:* Tripling TES `8 → 24 MWh_th` (`grid_cap = 0`) adds `+€8.7/MWh_th` while lifting CO₂ cut by only `0.0–0.6 pp`.

**`E-b 2/8 + 1.0 MW_dc` (`spot_export`) CAPEX, lifetime & `PVGIS` sensitivities (`LCOH`):**
- `ES`: `0PV 38.81` | `roof37.5 42.42` | `roof25 43.43` | `util37.5 39.83` | `PVGIS_sc(1.042) 42.18`.
- `FR`: `0PV 45.83` | `roof37.5 49.75` | `roof25 50.76` | `util37.5 47.16` | `PVGIS_sc(0.954) 49.99`.
- `NL`: `0PV 67.44` | `roof37.5 69.21` | `roof25 70.22` | **`util37.5 66.62`** | `PVGIS_sc(0.838) 70.42`.
- `DE-LU`: `0PV 63.10` | `roof37.5 64.46` | `roof25 65.47` | **`util37.5 61.87`** | `PVGIS_sc(0.850) 65.64`.

---

## 5. Verification, reproduce & limits

- **Global LP checks:** `max|rebill − LP| = €0.000000/yr`, `max_sim = 0.00e+00`, PV/heat/cyclic-TES balance `< 1e-5`, `e_grid + pv_use <= cap_e`, `neg_exp = 0.0`.
- **Exact HiGHS MILP checks (`E-b 2.0/8 + 1.0 MW_dc PV`, `spot_export`, `spot_only` `lin_imp = spot ≤ 0` bins, `mip_gap ≤ 1.1e-09`):** `FR 732` bins (`diff +€0.10`), `DE-LU 655` bins (`+€7.94`), `ES 797` bins (`€0.00`), `NL 650` bins (`+€16.47`, `0.004%` of bill), all `sim = 0.0e+00`.

```bash
python3 projects/industrial-heat/marginal/btm_pv_flex.py
```

**Limits and remaining uncertainties:**
- **Cost-unit basis, roof reinforcement & degradation:** `pypsa_costs_2025.csv` quotes `solar-rooftop commercial` (`€904.10`) and `solar-utility` (`€594.86`) in **`EUR/kW_e` AC inverter capacity** (embedding DEA's DC/AC sizing ratio), so applying them per `MW_dc` (`dc_ac = 1.20`) is conservative vs `EUR/kW_dc` by `~1.05–1.25×`. Flat roof availability, zero structural reinforcement/export interconnection CAPEX, and zero `PV` `DC` degradation (`~0.4–0.5%/yr`) are assumed; inverter export limits equal `P_dc / 1.20`.
- **Single historic weather year (`2025`):** Benelux/Western Germany saw unusually sunny spring weather (`+17.6%..+19.3%` vs `PVGIS` typical year; typical-year scaled `LCOH` shown above).
- **Wholesale `spot_export` vs retail feed-in tariffs & carbon credit accounting:** Real industrial PPA/FiT/grid-injection charges differ from pure wholesale `max(0, spot)`; `netPhy%` export credits are kept strictly separate from onsite heat CO₂ (`dPhy%`). Epistemic status: **AI-check modeled simulation only** (no site bills, interconnection quotes, human expert review, or realized emissions).

[Back to marginal-rate test](README.md) · [Tariff revenue-neutrality](TARIFF_REVENUE_NEUTRAL.md) · [Industrial heat](../README.md)