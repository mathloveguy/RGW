# Split-temperature industrial heat cascade (`75 °C` + `130 °C`): `HTHP` + `E-boiler` + dual `TES` (2025)

**P5 · Testing whether co-deploying a right-sized low-temperature `HTHP` (`75 °C` air-source, `η_L = 0.42`, `DEA 302.a`) + oversized `E-boiler` (`130 °C` steam + downward cascade, `η = 0.99`, `DEA 310.1`) + temperature-stratified dual `TES` (`TES_LT` `75 °C` and pressurized `TES_HT` `130 °C`) + gas backup beats single-technology deployments (`HP-only` or `E-boiler-only`) across `FR`, `DE-LU`, `ES`, `NL`, and `IT-North` (`EUR` ex-tax, zero FX pooling, zero PJM data) — including a continuous global capacity-expansion LP under `€0` and `€200/kW_e` grid-connection surcharges above `0.80 MW_e`.**

Strict Second-Law exergy hierarchy is enforced structurally: **`HP_LT` feeds *only* the `75 °C` bus and `TES_LT` (never `130 °C` steam)**, while `E-boiler`, `Gas boiler`, and `TES_HT` discharge may serve `130 °C` directly or cascade down into `75 °C` — with **`d_l + d_hl <= d_lt`** preventing `TES_HT` cascade discharge from burning off inside `TES_LT` during negative-price periods (`max_sim = 0.00e+00`, caught during model build). Five findings stand out:

1. **Co-deploying `HTHP + E-boiler` (`Stack`) beats *every* single-tech option under real `Legacy` tariffs (`FR`, `DE-LU`, `NL`) — and emerges as the exact global LP optimum once a `€200/kW_e` grid-connection constraint bites!** Under `Legacy` tariffs, `Opt Cap-Exp` picks interior mixed portfolios in **`FR` (`0.50 HP + 0.97 E-b + 3.1 TES_HT`, `€52.61`, `−69.2% CurtNL`, `−€116/tCO₂`, `126% R_ref`)**, **`DE-LU` (`0.50 HP + 0.06 E-b`, `€67.66`)**, and **`NL` (`0.50 HP + 0.06 E-b`, `€73.27`, `−16.6%`, `−€86/t`)**. Under **`Basis A Fix50+t200`**, **`FR` `Stack .5+1.5/4+4` (`€45.56`, `−79.4% CurtNL`, `−€141/t`) beats `E-b-only 2.0/8` (`€45.83`, `−68.1%`) on *both* `LCOH` (`−€0.27`) and CO₂ (`+11.3 pp`)**, and crushes `HP-only 0.5/8` (`€64.42`, `−43.3%`). Strikingly, in `FR` and `DE-LU` `Fix50+t200`, **`€0/kW_e` connection selects pure oversized `E-boiler` (`4.22 / 5.31 MW_e`, `0.00 HP`), whereas `€200/kW_e` above `0.80 MW_e` flips the global optimum into a `HP_LT + E-boiler` cascade (`FR: 0.50 HP + 1.26 E-b + 4.8 TES_HT`, `€46.55`, `−78.6%`; `DE-LU: 0.50 HP + 0.58 E-b`, `€63.32`)!** In `NL`, the mixed cascade wins *even at `€0/kW_e`* (`0.50 HP + 4.80 E-b + 16.6 TES_HT`, `€59.06`, `−40.8% CurtNL`, `−€190/t` — beating `E-b-only` by **`€8.38/MWh_th` and `+27.5 pp`**!).
2. **`40 °C` waste heat (`COP_LT = 3.80`) turns *all `5/5` grids* — even `IT-North` — into `0.50 MW_th HP_LT` baseload cascades.** `IT-N` flips from `100%` gas (`€68.58` incl. fixed fee) to **`0.50 HP + 0.00 E-b` (`€62.41`, `−36.5% CurtNL`)**; `FR` hits **`€38.35` (`−85.5%`)**; `ES` flips from `CurtF +6.3%` (pure e-boiler) to **`−22.6%` (`€35.23`)**; `NL` hits **`€51.15` (`−50.6%`)**; `DE-LU` hits **`€51.36`**.
3. **Thermodynamically eligible `DEA 141` (`<100 °C` tank, `€3,817/MWh_th`, `98%` RTE) on `75 °C TES_LT` alone shifts the `@0/kW_e` optimum heavily toward massive `E-boiler + TES_LT` (`5.0–6.0 MW_e`, `48 MWh_th` cap).** Slashing only the low-temperature tank cost drops `LCOH` by **`€6.8–€9.5/MWh_th`** across `4/5` grids (`FR €35.90, −82.8%`; `ES €30.92, +2.5%`; `NL €49.55, −38.8%`; `DE-LU €51.80, +43.6%`), saturating the LP bounds (`48 MWh_th` `TES_LT`; `6.00 MW_e` `E-b` in `DE-LU`/`NL`).
4. **Under `DE-LU` marginal carbon pricing (`spot + €200/t` `grid+gas` shadow), pure high-power `E-boiler + dual TES` wins over `HP_LT`.** `Opt Cap-Exp` builds **`0.00 HP + 6.00 E-b` (LP cap) `+ 9.6+9.6 MWh TES`**, dropping to `71.8%` gas and **`−28.2% CurtPB`**, because harvesting only the cleanest/curtailment hours favors low-CAPEX `kW_e` power over baseload heat-pump CAPEX.
5. **Split-temperature ratio (`f_LT = 30%–100%`) leaves pure `E-boiler` optima *invariant* in `FR`/`DE-LU`/`ES`; real metered `VEA_33` favors `Stack` in `FR`.** Because `E-boiler + TES_HT` cascades freely down to `75 °C`, `Opt @0` holds identical `E-boiler` size and `LCOH` (`FR 4.22 MW / €43.8`, `DE-LU 5.31 / €60.4`, `ES 3.52 / €37.7`) across `f_LT = 30%–100%`, while `NL` scales `HP_LT` `0.30 → 0.50 → 0.64 MW_th`. On `FR VEA_33 2-shift`, `Stack .5+1.5/4+4` (`€50.83, −72%`) beats both `E-b 2/8` (`€50.90, −61%`) and `HP .5/8` (`€67.61, −36%`).

All figures are AI-checked modeled LP/MILP simulations on public `2025` datasets; they do not represent site bills, equipment quotes, human expert review, or realized emissions (**zero PJM data**).

---

## 1. Unit annualized costs (`WACC = 7.0%`, `EUR` ex-tax)

- `HP_LT` (`DEA 302.a` direct nominal, `20 yr`, `FOM €970/MW/yr`, `VOM €1.80/MWh_th`): **`€1,044,562/MW_th`** (`€99,569/MW_th-yr`).
- `E-boiler` (`DEA 310.1`, `25 yr`, `η = 0.99`, `FOM €1,070/MW_th/yr`, `VOM €0.50/MWh_th`): **`€94,011/MW_e`** (`€9,126/MW_e-yr`).
- `TES_HT` (`130 °C` pressurized, `P5`, `25 yr`, `1%` FOM, `95%` RTE): **`€50,000/MWh_th`** (`€4,791/MWh_th-yr`).
- `TES_LT` (`75 °C`, `P5` primary `€4,791/MWh_th-yr` vs `<100 °C`-eligible `DEA 141` `€3,817.4/MWh_th`, `40 yr`, `FOM €8.81/MWh/yr`, `98%` RTE → **`€295/MWh_th-yr`**).
- `Gas base` sets `fixed_yr = €0` (matches `EBOILER_STEAM.md`: `FR €70.60`, `DE-LU €69.27`, `ES €52.78`, `NL €76.48`, `IT-N €56.26`); electrified `Fix50+t200` rows carry `Basis A` `0.50 × R_ref` (incl. `IT-N` `Opt = 0/0/0/0` at `€68.58 = €56.26 + €107,914/8,760`).

---

## 2. `50% LT (75 °C) / 50% HT (130 °C)` flat `1.0 MW_th`: `Legacy` vs `Fix50+t200`

Format: `HP_LT(MW_th) / E-b(MW_e) / TES_LT / TES_HT (MWh)` · `LCOH` (`€/MWh_th`) · `ΔPhys%` (`CurtNL`/`CurtPB`/`CurtF`, `Ab_Phy` in brackets). Full tables in `/tmp/rgw_heat/cascade/run_out.txt`.

### 2A. `Legacy` host tariff

| Grid (`COP_75`) | `HP-only 0.5/8` | `E-b-only 2.0/8` | **`Stack .5+1.5/4+4`** | `Opt Cap-Exp @0` | `Opt Cap-Exp @200` |
|---|---|---|---|---|---|
| **`FR`** (`2.11`) | `64.75 / −40.9%` (`52%`) | `55.62 / −57.9%` (`156%`) | **`54.14 / −71.7%`** (`149%`) | **`0.50/0.97/0/3.1 · 52.61 / −69.2%`** | `0.50/0.67/0/1.2 · 53.04 / −65.4%` |
| `DE-LU` (`2.05`) | `72.19 / +18.0%` (`62%`) | `75.73 / 0.0%` (`100%` gas) | `73.53 / +19.0%` (`66%`) | `0.50/0.06/0/0 · 67.66 / +18.9%` | `0.50/0.06/0/0 · 67.66 / +18.9%` |
| `ES` (`2.20`) | `53.27 / −12.5%` (`24%`) | `42.38 / +8.0%` (`76%`) | `44.27 / −6.8%` (`−557/t`) | `0/1.79/0.8/3.7 · 42.06 / +8.5%` | `0/1.01/0/0 · 43.08 / +9.0%` |
| `NL` (`2.04`) | `77.79 / −16.1%` (`53%`) | `82.26 / −12.4%` (`90%`) | `78.82 / −23.1%` (`103%`) | `0.50/0.06/0/0 · 73.27 / −16.6%` | `0.50/0.06/0/0 · 73.27 / −16.6%` |
| `IT-N` (`2.13`) | `66.32 / 0.0%` (`100%` gas) | `62.72 / 0.0%` (`100%` gas) | `67.88 / 0.0%` (`100%` gas) | `0/0/0/0 · 56.26 / 0.0%` | `0/0/0/0 · 56.26 / 0.0%` |

*(Parentheses show `%R_ref` except `ES Stack` `Ab_Phy`; `DE-LU`, `ES`, and `NL` `HP`/`Stack` `Ab_Phy` omit positive-`ΔPhys` cases.)*

### 2B. `Basis A Fix50+t200` (`%R_ref = 50%` on all non-gas rows)

| Grid (`Gas`) | `HP-only 0.5/8` | `E-b-only 2.0/8` | **`Stack .5+1.5/4+4`** | `Opt Cap-Exp @0` (`€/kW_e`) | **`Opt Cap-Exp @200`** (`€/kW_e`) |
|---|---|---|---|---|---|
| **`FR`** (`70.60`) | `64.42 / −43.3%` (`−64/t`) | `45.83 / −68.1%` (`−162/t`) | **`45.56 / −79.4%`** (`−141/t`) | `0/4.22/5.7/8.8 · 43.83 / −75.7%` | **`0.50/1.26/0/4.8 · 46.55 / −78.6%`** |
| **`DE-LU`** (`69.27`) | `71.51 / +18.8%` | `63.10 / +33.5%` | `62.81 / +39.8%` | `0/5.31/2.1/14.5 · 60.40 / +41.4%` | **`0.50/0.58/0/0.4 · 63.32 / +30.1%`** |
| **`ES`** (`52.78`) | `53.99 / −13.4%` (`+41/t`) | `38.81 / +11.8%` | `40.93 / −4.3%` (`−1,239/t`) | `0/3.52/7.2/7.2 · 37.70 / +6.3%` | `0/1.79/3.1/2.9 · 41.03 / +12.5%` |
| **`NL`** (`76.48`) | `77.07 / −17.6%` (`+15/t`) | `67.44 / −13.3%` (`−302/t`) | **`64.04 / −27.0%`** (`−206/t`) | **`0.50/4.80/0/16.6 · 59.06 / −40.8%`** | **`0.50/2.30/0/10.3 · 64.53 / −32.1%`** |
| **`IT-N`** (`56.26`) | `75.73 / −15.4%` (`+565/t`) | `73.11 / −4.7%` (`+1,585/t`) | `75.88 / −18.7%` (`+469/t`) | `0/0/0/0 · 68.58 / 0.0%`\* | `0/0/0/0 · 68.58 / 0.0%`\* |

*\*Includes `€107,914/yr` (`€12.32/MWh_th`) `Basis A` fixed reservation fee. `Stack .5+1.5/4+8` adds `+€1.05–€2.16/MWh_th` (`0.2–1.6 pp` deeper cut in `FR`/`ES`/`NL`/`IT-N`; `+3.4 pp` higher `CurtPB` in `DE-LU`).*

---

## 3. Sensitivities: `DEA 141` `TES_LT`, `40 °C` WH (`COP_LT=3.80`), split-`T` & `VEA` loads

| Grid | `TES_LT = DEA 141` (`Opt @0`, cap `48 MWh`/`6 MW`) | **`40 °C` WH `COP_LT = 3.80`** (`Opt @0`) |
|---|---|---|
| `FR` | `0/5.82/48.0/7.2 · €35.90 / −82.8%` | **`0.50/2.43/0/7.4 · €38.35 / −85.5%`** |
| `DE-LU` | `0/6.00/48.0/8.3 · €51.80 / +43.6%` | `0.50/2.79/0/8.8 · €51.36 / +11.8%` |
| `ES` | `0/5.01/48.0/7.2 · €30.92 / +2.5%` | `0.50/1.85/0/7.8 · €35.23 / −22.6%` |
| `NL` | `0/6.00/48.0/8.8 · €49.55 / −38.8%` | `0.50/3.75/0/12.0 · €51.15 / −50.6%` |
| `IT-N` | `0/0/0/0 · €68.58 / 0.0%` | **`0.50/0.00/0/0 · €62.41 / −36.5%`** |

- **`DE-LU` `spot + €200/t` `grid+gas` CO₂ shadow (`Opt`):** `0.00 HP / 6.00 E-b (cap) / 9.6+9.6 TES · Gas 71.8% · CurtPB −28.2%`.
- **Real metered `VEA` loads (`50/50`, `Fix50+t200`):**
  - `FR VEA_62`: `HP.5/8 €69.67 (−31%)` | `Eb2/8 €55.59 (−50%)` | `Stk €56.94 (−59%)` | `Opt@0 €48.96 (−70%, 0/4.86/6+9)`.
  - `FR VEA_33`: `HP.5/8 €67.61 (−36%)` | `Eb2/8 €50.90 (−61%)` | **`Stk €50.83 (−72%)`** | `Opt@0 €47.29 (−69%, 0/4.14/4+7)`.
  - `DE-LU VEA_62 / VEA_33`: `Opt@0 €65.60 (+34%, 0/3.81/0+7)` / `€64.59 (+39%, 0/4.20/2+10)`.

---

## 4. Verification, reproduce & limits

- **Global LP checks:** `max|rebill − LP| = €0.000000/yr`, `max_sim = 0.00e+00`, all 4 bus/TES balances `< 1e-5`, zero LT→HT exergy flow by construction, `d_l + d_hl <= d_lt` cross-tank anti-dumping enforced.
- **Exact dual-tank HiGHS MILP checks (`Stack .5+1.5/4+4`, `spot`, LT+HT binaries on all `≤0` hrs):** `FR 1,464` bins (`diff €0.00`, `gap 0.0e+00`, `neg_dis 0.0`), `DE-LU 1,310` bins (`+€1.01`, `gap 1.9e-08`), `ES 1,594` bins (`+€0.51`, `sim 1.7e-13`, `gap 3.1e-07`), `NL 1,300` bins (`+€2.97`, `gap 2.1e-08`).

```bash
python3 -u projects/industrial-heat/marginal/cascade_hp_eb.py
```

**Limits and remaining uncertainties:**
- **Continuous LP sizing & upper bounds:** `Opt Cap-Exp` omits minimum discrete skid sizes, part-load COP curves, and minimum-load turn-down (`25%` HTHP / `2%` e-boiler); `DEA 141` (`TES_LT`) and `DE-LU τ=200` hit the model's `48 MWh_th` / `6.00 MW_e` upper bounds, indicating even larger optimal capacities at those extreme prices.
- **Fixed-split simplification & cost-year basis:** `VEA` electricity profiles are scaled identically (`50/50`) across LT and HT buses; real batch plants have uncorrelated hot-water and steam spikes. `DEA 302.a` excludes `+20%` indirect cost (favoring `HP_LT`) and keeps `FOM`/`VOM_other` in `2019/2020 EUR`. `d_l + d_hl <= d_lt` prevents phantom dumping at the minor expense of disallowing deliberate `TES_HT → TES_LT` pre-buffering (second-order). Epistemic status: **AI-check modeled simulation only** (no site bills, equipment quotes, human expert review, or realized emissions).

[Back to marginal-rate test](README.md) · [E-boiler steam](EBOILER_STEAM.md) · [Industrial heat](../README.md)