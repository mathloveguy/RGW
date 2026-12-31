# Zero-Carbon Primary Aluminum (`primary-aluminum`)

> **Status:** Complete, independently AI-audited ([`AUDIT.md`](AUDIT.md), all `2 CRITICAL`, `4 HIGH`, `6 MEDIUM`, and `5 LOW` findings resolved), and verified (**`148 / 148` checks passed, `0` failures** in [`verify_all.py`](verify_all.py)). All figures are **model results and thermodynamic bounds**, not commercial smelter quotes or realized emissions cuts.

## Why This Matters

Global primary aluminum produces **`72.8 Mt Al/yr`** (IAI 2023/2024 baseline) consuming **`~1,032 TWh/yr`** (`14.18 MWh AC/t`) and emitting **`12.46 t CO₂e/t Al`** across core smelting + Bayer alumina refining (**`0.907 Gt CO₂e/yr`**, **`28.11 Gt CO₂e`** cumulative 2030–2060; **`16.43 t/t`** on coal grids). Including bauxite mining, petcoke calcination, casting, and transport brings IAI's full cradle-to-gate benchmark to `~14.4 t CO₂e/t` (`~1.05 Gt/yr`).

## Headline Findings

1. **Zero-carbon electricity alone leaves `3.85 t CO₂e/t Al` (`30.9%` of core avg)** from carbon anodes (`1.58`), residual PFC (`0.06`), and fossil Bayer refining (`2.21 = 1.92 × 1.15`). Full decarbonization (`INERT_TIB2_WETTED` + e-Bayer, incl. `+$57.6/t Al` e-Bayer premium) cuts `2030–2060` cumulative emissions by **`18.37 Gt CO₂e` (`65.3%`, `$7.7/t CO₂e` vs avg)** — **`+5.52 Gt`** beyond coal exit alone (`12.85 Gt`).
2. **Inert `O₂` anodes require wetted `TiB₂` cathodes to break even on voltage:** Without `TiB₂`, `+1.03 V` higher `E_rev(960 °C)` pushes energy to **`16.66 MWh/t`** (`+3.28 MWh/t`). Cutting ACD `4.5 → 2.0 cm` recovers `0.82 V` bath ohmic drop (net `−0.80 V` cell voltage) → **`13.87 MWh/t` (`$2,428.7/t`)**; `2035_OPT` reaches **`12.80 MWh/t`, `$2,266.8/t`** (cheaper than `HH_GLOBAL_AVG` `$2,334.0/t`!).
3. **Sidewall heat-loss physics tighten potline flexibility:** On a `400 kA` cell where **sidewalls carry only `40%` of total heat loss** (`60%` passive top+bottom), active variable-conductance sidewalls (`alpha ∈ [0.25, 2.50]`, `10 min` actuator lag, Tafel-split `R_ohmic`) stabilize **`I ∈ [0.85, 1.25]` indefinitely**, **NOT `I = 0.75`** (breaches `948 °C` liquidus in `2.35 h` carbon / `3.80 h` inert). On 7 ERA5 sites (`33` optimal LPs), `SIDEWALL_ONLY_85_115` hits **`$79.5–$279.8/MWh`**, and `MOD_ENPOT_75_115` hits **`$66.2–$265.8/MWh` (`24–68%` curt+loss, `11–66 h` BESS — `2.0–4.8×` matched-site green `NH₃` LCOE!)** — proving smelters need **firm zero-carbon power or co-located flexible industrial hubs** ([`../industrial-flex-synthesis/`](../industrial-flex-synthesis/)).

## Directory & Reproduction

| File | Role |
|---|---|
| [`al_chem.py`](al_chem.py) | `960 °C` bath equilibrium, voltage budget, `2.21 t/t` Bayer + `0.58 EF` grid baseline, e-Bayer premium |
| [`potline_thermal_ode.py`](potline_thermal_ode.py) | `400 kA` Tafel-split ODE w/ realistic `40%` active sidewall + `10 min` actuator lag |
| [`al_dispatch_lp.py`](al_dispatch_lp.py) | `33` HiGHS LPs on persistent ERA5 weather (`7` sites + `SIDEWALL_ONLY_85_115` + matched `12h` droughts) |
| [`verify_all.py`](verify_all.py) | Automated verification suite (**`148 / 148` passed, `0` failures**) |
| [`AUDIT.md`](AUDIT.md) | Independent adversarial audit log (`2 CRIT, 4 HIGH, 6 MED, 5 LOW` all fixed) |
| [`SMELTER_PHYSICS_AND_DISPATCH.md`](SMELTER_PHYSICS_AND_DISPATCH.md) | Detailed thermodynamic, ODE, LP & ledger report |
| [`LAB_ROADMAP.md`](LAB_ROADMAP.md) | Three falsifiable pilot gates (`TiB₂`+inert, `EnPot`, e-Bayer) |

```bash
python3 projects/primary-aluminum/verify_all.py
```
