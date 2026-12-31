# Primary Aluminum Electrochemistry, Potline Thermal Physics & Dispatch LP

> **Epistemic label:** NIST/JANAF 298.15 K thermochemistry shifted to the `960 °C` (`1233.15 K`) cryolite bath (`al_chem.py`), audit-hardened `400 kA` Tafel-split thermal superheat ODE with `40%` active sidewall fraction (`potline_thermal_ode.py`), and `33` optimal HiGHS capacity-expansion LPs on persistent SHA-256 Open-Meteo ERA5 profiles (`al_dispatch_lp.py`). Modeled greenfield economics (`2025 USD`, `8%` RE WACC, `9%` smelter WACC, `30 yr` life, AR6 WGI Table 7.15 PFC GWPs: `CF₄ = 7,380`, `C₂F₆ = 12,400`).

## 1. Fundamental Constants & `960 °C` Cryolite Bath Equilibrium ([`results/al_thermo.csv`](results/al_thermo.csv))

- **Faraday charge (`3 e⁻/Al`):** **`2,980.00 kAh/t Al`** (`2,979.98` exact).
- **Stoichiometric `Al₂O₃`:** `1.8895 t/t Al` (industrial `1.92 t/t`).
- **Carbon anode (`Al₂O₃ + 1.5 C → 2 Al + 1.5 CO₂`):** `E_rev(960 °C) = 1.1864 V`, `E_tn(960 °C) = 1.9120 V`; theoretical `1.223 t CO₂/t Al` (industrial incl. air/Boudouard burn & baking = **`1.58–1.62 t CO₂/t Al`**).
- **Inert `O₂` anode (`Al₂O₃ → 2 Al + 1.5 O₂`):** **`E_rev(960 °C) = 2.2152 V` (+1.0288 V penalty)**, **`E_tn(960 °C) = 2.9316 V`**.

## 2. Voltage Budget & Pathway Economics ([`results/al_voltage_budget.csv`](results/al_voltage_budget.csv), [`results/al_pathways.csv`](results/al_pathways.csv))

At uniform `$50/MWh` firm reference power (controlled comparison; base `Al₂O₃ = $691.2/t Al`, plus **`+$57.6/t Al` (`$30/t Al₂O₃`) e-Bayer target premium** on `INERT_TIB2` pathways; `$185/$145` inert-anode replacement costs are target assumptions):

| Pathway | `V_cell` (V) | `CE` | `AC MWh/t` | Total (`$/t Al`) | Direct `CO₂` | PFC `CO₂e` | Scope 2 | Bayer `CO₂` | Total `t CO₂e/t` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `HH_COAL_GLOBAL` *(0.85 EF)* | 4.20 | 0.940 | 14.35 | $2,347.4 | 1.621 | 0.404 | 12.196 | 2.208 | **16.43** |
| `HH_GLOBAL_AVG` *(0.58 EF)* | 4.18 | 0.945 | 14.18 | $2,334.0 | 1.621 | 0.404 | 8.224 | 2.208 | **12.46** |
| `HH_MODERN_ZERO_PWR` | 4.00 | 0.955 | 13.38 | $2,323.4 | 1.580 | 0.060 | 0.000 | 2.208 | **3.85** |
| `INERT_CONV_CATHODE` *(4.5 cm ACD)* | 4.95 | 0.945 | **16.66** | $2,465.9 | 0.000 | 0.000 | 0.000 | 2.208 | 2.21 |
| `INERT_TIB2_WETTED` *(2.0 cm ACD)* | 4.15 | 0.955 | **13.87** | **$2,428.7** | 0.000 | 0.000 | 0.000 | 0.150 | **0.15** |
| `INERT_TIB2_2035_OPT` *(1.6 cm ACD)* | 3.85 | 0.960 | **12.80** | **$2,266.8** | 0.000 | 0.000 | 0.000 | 0.080 | **0.08** |

*(Core smelting + Bayer boundary `12.46 t CO₂e/t Al`; full IAI 2024 cradle-to-gate incl. bauxite mining, petcoke calcination, casting & transport is `~14.4 t CO₂e/t`, a `~1.94 t/t` boundary difference.)*

- **Inert anode WITHOUT wetted `TiB₂` cathode** pays **`+3.28 MWh/t`** (`13.38 → 16.66 MWh/t`). Cutting ACD `4.5 → 2.0 cm` (`κ = 2.58 S/cm` LiF-tuned bath) recovers **`0.82 V` bath ohmic drop** (`−0.80 V` net cell voltage).

## 3. `400 kA` Potline Thermal Superheat ODE ([`results/potline_thermal_ode.csv`](results/potline_thermal_ode.csv))

- **Heat-generation paradox (Tafel-split `V(I) = E_rev + η_fixed + I·R_ohmic`):** `INERT_TIB2_WETTED` (`4.15 V`, `E_tn = 2.932 V`) generates **`38%` less Joule waste heat** than `HH_MODERN_CARBON` (`4.00 V`, `E_tn = 1.912 V`): **`540.1 kW` vs. `869.6 kW`** (sensible `τ = 49.2 h` vs. `30.6 h`; **excludes cryolite side-ledge latent heat `~1.5 GJ/m³`**, so breach times measure *superheat loss / ledge growth onset*, NOT total pot freeze-out).
- **Fixed shell:** Blackout (`I = 0`) depletes superheat (`948 °C`) in **`0.40 h` (carbon)** / **`0.65 h` (inert+`TiB₂`)**.
- **Realistic `40%` active sidewall damper (`UA = 0.60·UA_nom + α·0.40·UA_nom`, `α ∈ [0.25, 2.50]`, `10 min` actuator lag):** Stabilizes **`I ∈ [0.85, 1.25]` indefinitely** (`T_end = 958.0–964.1 °C`, `P ∈ [0.806, 1.358]` inert). **Cannot hold steady-state at `I = 0.75`** (breaches in `2.35 h` carbon / `3.80 h` inert) or `I = 0.80` (`5.35 h` / `8.30 h`) without raising ACD or top-crust insulation.

## 4. Islanded Solar+Wind Dispatch LP (`INERT_TIB2_WETTED`, `2035`, incl. `+$57.6/t` e-Bayer)

From [`results/al_dispatch_lp.csv`](results/al_dispatch_lp.csv) (`33` optimal solves, `identity_err = 0.0`, constant-SEC simplification; note `RIGID_GRID_MIX` firm `$50/MWh` ref = **`$2,428.7/t`**):

| Site | `RIGID_95_100` (`$/t`, `LCOE`, `curt+loss`) | `SIDEWALL_ONLY_85_115` (`$/t`, `LCOE`) | `MOD_ENPOT_75_115` (`$/t`, `LCOE`, `BESS h`, `curt+loss`) | `HYP_50_125` (`$/t`, `LCOE`) |
|---|---|---|---|---|
| **Bahia** | $3,031.3 (`$93.4`, `46.3%`) | — | **$2,665.2** (`$66.2`, `12.8 h`, `24.4%`) | — |
| **Gujarat** | $3,112.5 (`$99.3`, `46.3%`) | **$2,849.7** (`$79.5`) | **$2,761.9** (`$72.7`, `11.3 h`, `26.6%`) | $2,659.3 (`$59.7`) |
| **Pohang** | $3,659.1 (`$138.6`, `44.7%`) | — | **$3,156.2** (`$100.5`, `18.7 h`, `23.7%`) | — |
| **West Texas** | $3,818.2 (`$150.1`, `66.6%`) | **$3,376.3** (`$118.0`) | **$3,195.6** (`$104.8`, `17.6 h`, `51.9%`) | $2,746.2 (`$70.4`) |
| **Pilbara** | $3,925.8 (`$157.9`, `67.9%`) | **$3,450.3** (`$123.5`) | **$3,253.6** (`$109.3`, `18.0 h`, `52.5%`) | $2,720.5 (`$69.8`) |
| **Odisha** | $3,941.0 (`$159.0`, `61.3%`) | — | **$3,271.3** (`$110.5`, `22.0 h`, `44.1%`) | — |
| **Sweden SE1** | $6,620.8 (`$352.1`, `71.8%`) | **$5,627.5** (`$279.8`) | **$5,231.6** (`$250.7`, `65.3 h`, `60.3%`) | $4,150.9 (`$170.4`) |

**Matched `dt_h = 12` 5-year droughts (`2021–2025` vs `2023`, `MOD_ENPOT_75_115`):**
- **Pilbara:** `1YR_12H $3,253.2/t` → **`5YR $3,249.8/t`** (`LCOE $109.1/MWh`, `ingot 2.2 d`).
- **Sweden SE1:** `1YR_12H $5,166.1/t` → **`5YR $5,432.2/t`** (`+$266.1/t`, `LCOE $265.8/MWh`, **`curt+loss = 67.5%`**, `BESS 66.3 h`, `ingot 9.4 d`).

**Structural takeaway:** Standalone islanded solar+wind aluminum hits **`$66.2–$265.8/MWh` (`24–68%` curtailment + BESS loss, `11–66 h` BESS)** — **`2.0–4.8×` matched-site flexible green ammonia** (`Bahia $66.2` vs `$32.7`; `Sweden SE1 $265.8` vs `$54.9/MWh`). Smelters require **firm zero-carbon power** or **co-located flexible industrial hubs** ([`../industrial-flex-synthesis/`](../industrial-flex-synthesis/)).

## 5. Cumulative `2030–2060` Core Global Ledger (`72.8 Mt Al/yr`, [`results/al_global_ledger.csv`](results/al_global_ledger.csv))

| Scenario | 2030 (`Gt/yr`) | 2050–2060 (`Gt/yr`) | Cum `2030–2060` (`Gt CO₂e`) | Avoided (`Gt CO₂e`) | Avoided (`%`) | TCRE cooling (`°C`) |
|---|---:|---:|---:|---:|---:|---:|
| `BAU_GLOBAL_AVG` | 0.907 | 0.907 | 28.113 | 0.000 | 0.0% | 0.0000 |
| `COAL_EXIT_ONLY_ZERO_PWR` | 0.907 | 0.280 | 15.265 | **12.848** | 45.7% | 0.0058 |
| `INERT_TIB2_ZERO_PWR_EBAYER` | 0.907 | 0.011 | 9.746 | **18.367** | **65.3%** | 0.0083 |
| `INERT_TIB2_2035_OPT` | 0.907 | 0.006 | 9.642 | **18.471** | **65.7%** | 0.0083 |
