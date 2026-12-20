# Industrial process realism audit across six real 2025 grids

**P5 · Testing flat, constant-COP, lossless-tank idealizations against NREL GDR 1832 manufacturing schedules, VFD part-load COP + minimum turndown (exact HiGHS MILP), TES standing thermal losses (`0–10%/day`), temperature lift/return-temp glide (`60–120 °C`, `ΔT = 0–40 K`), and waste-heat sources across `ERCOT HB_WEST`, `ERCOT HB_HOUSTON`, `DE-LU`, `ES`, `AU SA1`, and `AU VIC1`.**

All core P5 sign splits survive simultaneous relaxation of idealized process assumptions — while two real-world dimensions (**part-load inverter COP** and **temperature lift / glide**) shift magnitudes substantially and **flip knife-edge `DE-LU`** across zero:

1. **Zero sign reversals across every core positive- vs negative-CO₂ archetype in the combined realism stack (Dim E) and `0–10%/day` standing-loss sweep (Dim C).** Across `Dairy 3115 (75 °C, ΔT=20 K, 2%/d)`, `Brewery 3121 (90 °C, ΔT=10 K, 2%/d)`, `Laundry M–F 08–16 (60 °C, ΔT=20 K, 2%/d)`, `HiTemp Steam (120 °C, 3%/d)`, and `WasteHeat Dairy (90 °C wh25, 1%/d)`, **`HB_WEST` (`−1.5%` to `−6.7%`), `ES` (`−3.1%` to `−9.5%`), `SA1` (`−14.7%` to `−25.0%`), and `VIC1` (`−5.3%` to `−14.7%`) remain negative in every scenario**, while **`HB_HOUSTON` (`+0.5%` to `+1.8%`) remains positive in every scenario**. Even at extreme **`10%/day`** tank losses (`ρ = 0.99562/h`), every negative grid stays strongly negative (`HB_WEST −2.4%`, `ES −5.8%`, `SA1 −23.7%`, `VIC1 −12.8%`). Only knife-edge **`DE-LU`** (`−0.0%` lossless → `+1.4%` at `10%/d`; `−3.2%` to `+1.9%` in Dim E) swings across zero.
2. **Process load shape (Dim A) shifts savings and magnitude — and amplifies Spain `6.1TD` reform value for 1-shift daytime loads.** Replacing flat `1.0 MW_th` (`LF = 1.000`) with derived 1- or 2-shift manufacturing schedules shrinks wholesale storage cuts roughly `30–75%` when daytime load already coincides with cheap solar hours (`ES`: `−6.9%` Flat → `−1.7%` `Machinery 333`; `SA1`: `−25.0%` → `−12.3%` `Laundry`), while raising `DE-LU` from `+0.3%` to `+4.3%` (`Machinery 333`, shifting midday peaks into evening/night coal). Conversely, **`Night M–F 22–06`** (anti-solar control) deepens cuts (`HB_WEST −6.0%`, `DE-LU −4.6%`, `ES −7.2%`, `VIC1 −14.8%`) and flips `HB_HOUSTON` marginally negative (`−0.3%`). Under Spain's `6.1TD` tariff (`Dim 1b`), `SolarAll` (`09–18 → P6`, revenue-neutral per profile) boosts bill savings for **`Laundry M–F 08–16`** by **`+248%` (`€53,049 → €184,587/yr`)** and **`Beverage 3121`** by **`+86%` (`€69,745 → €129,359/yr`)**.
3. **Inverter part-load COP & 25% minimum turndown (Dim B, exact HiGHS MILP, 4 seasonal weeks = `672 h`) changes CO₂ deltas by `2–5 pp` in *opposite* directions depending on load factor.** On **flat `1.0 MW_th`** (`q_max = 2.0 MW_th`), constant-COP LP *overstates* storage benefits by **`2.2–3.3 pp`** (`HB_WEST −6.90% → −3.60%` `opt_std`, `ES −10.46% → −7.76%`, `SA1 −27.96% → −25.81%`, `DE-LU +3.09% → +4.17%`) because flat operation sits near the `55%` VFD efficiency hump (`PLF = 1.04`) while TES pushes the compressor to `100%` load / off (`PLF = 1.02`). On **1-shift `Beverage 3121`**, the effect **reverses**: TES lifts overnight idling out of low-PLR cycling (`PLF 0.96–0.97 → 1.01–1.03`), *deepening* CO₂ cuts by **`2.8–5.0 pp`** (`HB_WEST −8.27% → −11.82%`, `ES −12.54% → −15.33%`, `SA1 −27.77% → −31.19%`) and **flipping `DE-LU Beverage` from `+1.58%` (naive) to `−3.37%` (`opt_std`) / `−4.90%` (`opt_harsh`)**.
4. **High-lift `120 °C` steam compresses cuts and erodes German hybrid CO₂ gains; return-temp glide (`ΔT = 20–40 K`) recovers `0.2–2.9 pp` and cuts `60 °C/ΔT20` German coal-margin emissions negative (`−12.1%`).** Raising air-source supply from `60 °C` (`COP 2.95–3.59`) to `120 °C` (`COP 1.69–1.85`) cuts wholesale CO₂ reductions by `~40–67%` on `HB_WEST` (`−4.9% → −1.6%`), `ES` (`−8.1% → −3.2%`), `SA1` (`−25.5% → −14.8%`), and `VIC1` (`−14.7% → −5.4%`). In Germany's gas-boiler hybrid (`EUR 68.16/MWh_th`, `224.0 kg/MWh_th`), **`60 °C/ΔT20/air` (`COP = 3.49`)** saves `€387,651/yr` (`0.3%` gas) and cuts **`CurtPB` by `−12.1%`** (`AvgCI −60.5%`, `PostCoal −55.1%`), whereas `120 °C/dT0/air` (`COP = 1.69`) raises `CurtPB` `+58.6%` (`AvgCI −16.3%`).

All figures are AI-checked modeled LP/MILP dispatches using public historical grid/weather data, derived (not metered) operating-schedule shapes, and illustrative parametric VFD curves; they do not represent site measurements, manufacturer performance warranties, human expert review, or realized emissions reductions.

---

## 1. Inputs, method & solver fixes audited

| Input | Source & license | Cache / SHA-256 | Notes |
|---|---|---|---|
| Manufacturing load schedules | [NREL GDR 1832](https://gdr.openei.org/submissions/1832) (*Hourly Thermal Load Profiles for U.S. Manufacturing Subsectors*, Oh et al. 2024, [`doi:10.1016/j.rser.2024.114875`](https://doi.org/10.1016/j.rser.2024.114875), Creative Commons) | `1_hourly_schedule.xlsx` (`2,950,119 B`, sha256 `39a1e76a`) | Derived hourly allocation fractions from 2022 U.S. Census QPC + 2022 EIA MECS (not metered factory steam telemetry). Verified `8,760` data rows × `65` dense columns (`2022-01-01 Sat` start); rolled `−96 h` to align Wed `2022-01-05` with `2025-01-01 Wed`. Normalized to `8,760 MWh_th/yr` (mean `1.0 MW_th`). |
| Synthetic shift controls | `Laundry M–F 08–16`, `Night M–F 22–06` | generated in-script | True on/off `LF = 0.238`, peak `4.20 MW_th` (stress test for extreme batch operation). |
| Six 2025 power grids | Cached outputs of [`ercot_dispatch.py`](ercot_dispatch.py) (`HB_WEST`, `HB_HOUSTON`), [`de_dispatch.py`](de_dispatch.py) (`DE-LU`), [`es_dispatch.py`](es_dispatch.py) (`ES`), and [`au_dispatch.py`](au_dispatch.py) (`SA1`, `VIC1`) | `/tmp/rgw_ercot`, `/tmp/rgw_de_heat`, `workspace/agy/industrial-heat/{es,au}` | All cross-grid constants verified against [`ERCOT.md`](ERCOT.md) (`514.0 kg/MWh`, `f_1000 = 0.993 / 0.766`), [`DE_STROMNEV.md`](DE_STROMNEV.md) (`297.6`, `€61.34`, `€13.03`, `€68.16/MWh_th`), [`SPAIN_61TD.md`](SPAIN_61TD.md), and [`AU_NEM.md`](AU_NEM.md). |
| VFD PLR curves (Dim B) | Illustrative EN 14825 / literature-style parametric curves (not vendor datasheets) | `process_realism.py:283,456,603-604` | **Standard:** `(PLR 0.25/0.55/0.80/1.00) → (PLF 0.90/1.07/1.03/1.00)`. **Harsh:** `(0.80/1.00/0.96/0.92)`. Below `PLR = 0.25`, `eval_naive_on_plr` applies continuous EN 14825 cycling penalty `1 − 0.25(1 − frac)`; MILP uses midpoint `0.875 × PLF_min` for `0 < q < q_min` (`q_cyc <= min(q_min, D_t)`). |
| Lorenz glide COP (Dim D) | Log-mean sink temperature `T_lm = (T_h − T_l) / ln(T_h / T_l)` | `η_L = 0.50`, `5 K` pinches | `T_sup ∈ {60, 75, 90, 120} °C`, glide `ΔT ∈ {0, 20, 40} K`, ambient ERA5 air vs constant `25 °C` / `40 °C` waste heat. |

**Three bugs caught & fixed during Phase 1 execution audit (all assertions now pass, `exit 0`):**
1. **Simultaneous radiator-dumping on variable loads:** When `discharge_max > D_t`, negative-price neighbors caused the LP to set `c_t = d_t - D_t` at *positive* prices (`max_sim = 4.20 MW_th` on `SA1 Laundry` at `+$135.73/MWh`) to burn off surplus tank heat. Enforcing the exact necessary non-simultaneous condition **`d_t <= D_t`** (`q_t - c_t + d_t = D_t, q_t >= 0, c_t·d_t = 0 ⇒ d_t <= D_t`) in `solve_lp_fast`, `solve_plr_milp`, and `es_dispatch.py` (no-op for flat `D = discharge = 1`) eliminated all `48/48` LP violations (`max_sim < 1e-5`, heat & storage balance `< 1e-5`), and an exact lazy binary guard (`sp_hstack`/`sp_vstack`, `u_t ∈ {0,1}` on offending hours) eliminated remaining `SA1` Dim B MILP cases (`max_sim < 1e-4`).
2. **Dim B `eval_naive_on_plr` machine-size mismatch:** Originally divided `q_out` by `q_out.max()` instead of the shared machine capacity `q_max = max(2.0, 1.25·max(D_s))`, misplacing flat no-TES at `PLR = 1.0` instead of `0.50`. Fixed to pass `q_max` identically to naive and MILP evaluations.
3. **Dim B `store_mwh = 0` infeasibility below `25%` min turndown:** `Dairy`/`Beverage` overnight lows (`0.29–0.34 MW_th`) fell below `0.25·q_max` (`0.50–0.58 MW_th`), rendering no-TES MILP infeasible. Added exact closed-form `store_mwh = 0` evaluation and physical ON/OFF short-cycling mode (`q_cyc ≤ min(q_min, D_t)`) in both `m0` and `m1` (`SA1` MILPs finished with `mip_gap ≤ 5.0e-3` at `time_limit = 15 s`; all other grids `≤ 1.0e-3`).

---

## 2. Dim A & Dim A tariff interaction (NREL GDR 1832 load shapes, `8 MWh` TES, Const `COP = 2.5`)

**Wholesale storage `ΔCO₂% / annual bill savings (k native)`** (`HB_WEST/HB_HOU`: `$`; `DE_LU/ES`: `€`; `SA1/VIC1`: `AUD`; `cap_mw = max(0.8, 1.05·max(D)/2.5)`):

| Profile (`LF`, `min–max MW_th`) | Cap (`MW_e`) | `HB_WEST` | `HB_HOU` | `DE_LU` | `ES (CurtF)` | `SA1 (C100)` | `VIC1 (C100)` |
|---|---:|---:|---:|---:|---:|---:|---:|
| Flat (`1.000`, `1.00–1.00`) | `0.80` | `−3.7% / 48k` | `+1.3% / 37k` | `+0.3% / 83k` | `−6.9% / 75k` | `−25.0% / 217k` | `−14.2% / 173k` |
| `Paper 322120` (`0.992`, `0.99–1.01`) | `0.80` | `−3.7% / 48k` | `+1.3% / 37k` | `+0.3% / 83k` | `−7.0% / 75k` | `−25.0% / 217k` | `−14.2% / 173k` |
| `Dairy 3115` (`0.602`, `0.29–1.66`) | `0.80` | `−2.5% / 45k` | `+1.4% / 38k` | `+2.0% / 77k` | `−4.6% / 65k` | `−18.7% / 212k` | `−9.4% / 171k` |
| `Food 3114` (`0.584`, `0.30–1.71`) | `0.80` | `−2.6% / 44k` | `+1.2% / 37k` | `+2.0% / 74k` | `−4.2% / 61k` | `−17.5% / 205k` | `−9.2% / 169k` |
| `Beverage 3121` (`0.435`, `0.34–2.30`) | `0.97` | `−3.1% / 30k` | `+1.4% / 27k` | `+4.1% / 48k` | `−2.6% / 46k` | `−19.7% / 124k` | `−10.8% / 102k` |
| `Machinery 333` (`0.478`, `0.37–2.09`) | `0.88` | `−1.7% / 28k` | `+1.6% / 25k` | `+4.3% / 44k` | `−1.7% / 40k` | `−16.0% / 111k` | `−7.3% / 92k` |
| `Laundry M–F 08–16` (`0.238`, `0–4.20`) | `1.76` | `−4.0% / 16k` | `+0.3% / 19k` | `−0.4% / 39k` | `−4.6% / 30k` | `−12.3% / 54k` | `−8.1% / 46k` |
| `Night M–F 22–06` (`0.238`, `0–4.20`) | `1.76` | `−6.0% / 32k` | `−0.3% / 20k` | `−4.6% / 56k` | `−7.2% / 58k` | `−18.7% / 158k` | `−14.8% / 103k` |

**Spain `6.1TD` Actual vs `SolarAll` tariff interaction (`8 MWh` TES, Const `COP = 2.5`):**

| Profile | `6.1TD` no-TES (`€`) | `6.1TD` saved (`€`) | `CurtF / CurtNL` | `SolarAll` saved (`€`) | `CurtF / CurtNL` |
|---|---:|---:|---:|---:|---:|
| Flat | `300,212` | `81,474` | `−6.6% / −14.8%` | `126,956` | `−6.6% / −16.3%` |
| `Dairy 3115` | `335,925` | `82,610` | `−4.4% / −11.6%` | `128,092` | `−4.1% / −11.6%` |
| `Beverage 3121` | `280,218` | `69,745` | `−2.2% / −8.9%` | `129,359` | `−2.0% / −9.9%` |
| `Laundry M–F 08–16` | `342,849` | `53,049` | `−3.9% / −6.8%` | **`184,587`** | `−4.4% / −8.6%` |
| `Night M–F 22–06` | `345,407` | `92,141` | `−6.2% / −10.7%` | `114,441` | `−7.1% / −13.5%` |

---

## 3. Dim C: TES standing thermal loss sweep (`0%–10%/day`, flat `1 MW_th`, `0.8/8 MWh`)

| Loss/day (`ρ/h`) | `HB_WEST` | `HB_HOU` | `DE_LU` | `ES (CurtF)` | `SA1 (C100)` | `VIC1 (C100)` |
|---|---:|---:|---:|---:|---:|---:|
| `0.00%` (`1.00000`) | `−4.1% / 48k` | `+0.9% / 38k` | `−0.0% / 84k` | `−7.3% / 76k` | `−25.4% / 218k` | `−14.6% / 174k` |
| `1.00%` (`0.99958`) | `−3.9% / 48k` | `+1.1% / 38k` | `+0.1% / 84k` | `−7.1% / 76k` | `−25.3% / 217k` | `−14.4% / 173k` |
| `2.37%` (`0.99900`, P5 default) | `−3.7% / 48k` | `+1.3% / 37k` | `+0.3% / 83k` | `−6.9% / 75k` | `−25.0% / 217k` | `−14.2% / 173k` |
| `5.00%` (`0.99787`) | `−3.3% / 47k` | `+1.7% / 37k` | `+0.7% / 82k` | `−6.5% / 74k` | `−24.6% / 216k` | `−13.7% / 172k` |
| `10.00%` (`0.99562`) | `−2.4% / 46k` | `+2.5% / 36k` | `+1.4% / 79k` | `−5.8% / 73k` | `−23.7% / 214k` | `−12.8% / 170k` |

*(Intermediate steps `0.50%`, `2.00%`, and `3.00%/day` interpolate monotonically; all 8 printed by `process_realism.py`.)*

---

## 4. Dim B: Inverter part-load COP & `25%` min turndown (`672 h` = 4 seasonal weeks, exact HiGHS MILP)

| Grid | Profile | Naive LP | Eval on Std PLR | Opt Std MILP (`PLF`, bill sav) | Opt Harsh MILP (`PLF`) | Max gap |
|---|---|---:|---:|---:|---:|---:|
| `HB_WEST` | Flat | `−6.90%` | `−3.71%` | `−3.60%` (`1.04→1.02`, `+50.6%`) | `−3.52%` (`0.97→0.95`) | `≤1e-3` |
| `HB_WEST` | `Dairy 3115` | `−6.93%` | `−7.17%` | `−4.67%` (`1.00→1.02`, `+48.7%`) | `−4.94%` (`0.92→0.94`) | `≤1e-3` |
| `HB_WEST` | `Beverage 3121` | `−8.27%` | `−12.20%` | **`−11.82%`** (`0.97→1.02`, `+57.6%`) | `−12.94%` (`0.89→0.94`) | `≤1e-3` |
| `DE_LU` | Flat | `+3.09%` | `+6.31%` | `+4.17%` (`1.04→1.03`, `+18.6%`) | `+3.57%` (`0.97→0.96`) | `≤1e-3` |
| `DE_LU` | `Dairy 3115` | `+3.48%` | `+3.94%` | `+1.20%` (`1.00→1.03`, `+20.1%`) | `+0.36%` (`0.93→0.96`) | `≤1e-3` |
| `DE_LU` | `Beverage 3121` | **`+1.58%`** | `−0.64%` | **`−3.37%`** (`0.97→1.03`, `+23.3%`) | **`−4.90%`** (`0.89→0.96`) | `≤1e-3` |
| `ES` | Flat | `−10.46%` | `−7.95%` | `−7.76%` (`1.04→1.02`, `+23.5%`) | `−7.93%` (`0.97→0.95`) | `≤1e-3` |
| `ES` | `Dairy 3115` | `−9.48%` | `−9.10%` | `−8.84%` (`1.00→1.02`, `+22.8%`) | `−9.17%` (`0.93→0.94`) | `≤1e-3` |
| `ES` | `Beverage 3121` | `−12.54%` | `−15.79%` | **`−15.33%`** (`0.97→1.02`, `+29.7%`) | `−16.53%` (`0.89→0.94`) | `≤1e-3` |
| `SA1` | Flat | `−27.96%` | `−25.72%` | `−25.81%` (`1.04→1.02`, `+63.6%`) | `−25.77%` (`0.97→0.94`) | `5.0e-3` |
| `SA1` | `Dairy 3115` | `−25.64%` | `−25.36%` | `−22.37%` (`1.00→1.01`, `+57.6%`) | `−22.62%` (`0.93→0.93`) | `1.7e-3` |
| `SA1` | `Beverage 3121` | `−27.77%` | `−31.93%` | **`−31.19%`** (`0.96→1.01`, `+80.3%`) | `−32.30%` (`0.89→0.93`) | `3.5e-3` |

---

## 5. Dim D (temperature lift, glide & waste heat) & Dim E (combined realism stack)

**Dim D `[4a]` all-electric (`ΔCO₂% / mean COP`, flat `1 MW_th`, `8 MWh` TES, `0.1%/h` loss):**

| `T_sup / ΔT / source` | `HB_WEST` | `HB_HOU` | `DE_LU` | `ES (CurtF)` | `SA1 (C100)` | `VIC1 (C100)` |
|---|---:|---:|---:|---:|---:|---:|
| `60 °C / 0 K / air` | `−4.9% / 3.48` | `+1.4% / 3.59` | `−0.1% / 2.95` | `−8.1% / 3.24` | `−25.5% / 3.24` | `−14.7% / 3.14` |
| `60 °C / 20 K / air` | `−5.5% / 4.31` | `+1.2% / 4.47` | `−0.3% / 3.49` | `−8.5% / 3.96` | `−25.7% / 3.92` | `−14.9% / 3.77` |
| `75 °C / 0 K / air` | `−4.3% / 2.76` | `+1.6% / 2.83` | `−0.1% / 2.44` | `−7.7% / 2.61` | `−25.3% / 2.62` | `−14.4% / 2.56` |
| `90 °C / 0 K / air` | `−3.5% / 2.32` | `+1.6% / 2.38` | `+0.5% / 2.10` | `−6.6% / 2.22` | `−23.2% / 2.23` | `−11.9% / 2.19` |
| `90 °C / 40 K / air` | `−4.5% / 2.97` | `+1.5% / 3.06` | `−0.1% / 2.59` | `−7.8% / 2.80` | `−25.4% / 2.81` | `−14.5% / 2.73` |
| `120 °C / 0 K / air` | `−1.6% / 1.82` | `+1.5% / 1.85` | `+1.8% / 1.69` | `−3.2% / 1.76` | `−14.8% / 1.77` | `−5.4% / 1.74` |
| `90 °C / 0 K / wh25` | `−3.6% / 2.45` | `+1.3% / 2.45` | `+0.5% / 2.45` | `−6.7% / 2.45` | `−24.7% / 2.45` | `−13.8% / 2.45` |
| `120 °C / 0 K / wh40` | `−2.9% / 2.21` | `+1.4% / 2.21` | `+1.5% / 2.21` | `−5.4% / 2.21` | `−22.2% / 2.21` | `−11.4% / 2.21` |

*(Also checked `90 °C/ΔT20/air` and `120 °C/ΔT20/air` in script stdout.)*

**Dim D `[4b]` Germany `DE-LU` gas-boiler hybrid vs `100%` gas (`€68.16/MWh_th`, `224.0 kg/MWh_th`, Energy+Levies):**

| Config (`mean COP`) | Saved (`€/yr`) | Gas share | `AvgCI` | `CurtPB` | `PostCoal` |
|---|---:|---:|---:|---:|---:|
| `60 °C / 0 K / air` (`2.95`) | `352,903` | `0.6%` | `−53.3%` | `+3.2%` | `−47.3%` |
| **`60 °C / 20 K / air` (`3.49`)** | **`387,651`** | `0.3%` | **`−60.5%`** | **`−12.1%`** | **`−55.1%`** |
| `75 °C / 0 K / air` (`2.44`) | `304,645` | `3.8%` | `−42.7%` | `+22.7%` | `−36.2%` |
| `90 °C / 0 K / air` (`2.10`) | `257,152` | `8.9%` | `−32.8%` | `+39.1%` | `−25.9%` |
| `90 °C / 40 K / air` (`2.59`) | `321,550` | `2.0%` | `−46.6%` | `+16.3%` | `−40.1%` |
| `120 °C / 0 K / air` (`1.69`) | `169,684` | `24.5%` | `−16.3%` | `+58.6%` | `−9.2%` |
| `90 °C / 0 K / wh25` (`2.45`) | `316,091` | `0.7%` | `−44.3%` | `+22.0%` | `−38.0%` |
| `120 °C / 0 K / wh40` (`2.21`) | `277,738` | `2.2%` | `−37.8%` | `+36.0%` | `−30.2%` |

**Dim E combined realism stack vs idealized (`ΔCO₂% / annual bill savings`, `8 MWh` TES):**

| Scenario | `HB_WEST` | `HB_HOU` | `DE_LU` | `ES (CurtF)` | `SA1 (C100)` | `VIC1 (C100)` |
|---|---:|---:|---:|---:|---:|---:|
| Ideal (`Flat, COP 2.5, 0%/d`) | `−4.1% / 48k` | `+0.9% / 38k` | `−0.0% / 84k` | `−7.3% / 76k` | `−25.4% / 218k` | `−14.6% / 174k` |
| `Dairy` (`3115, 75 °C ΔT20, 2%/d`) | `−4.3% / 38k` | `+1.6% / 30k` | `−0.1% / 79k` | `−7.6% / 64k` | `−25.0% / 201k` | `−13.7% / 165k` |
| `Brewery` (`3121, 90 °C ΔT10, 2%/d`) | `−5.5% / 36k` | `+1.8% / 28k` | `+0.8% / 69k` | `−8.1% / 65k` | `−24.5% / 155k` | `−14.7% / 128k` |
| `Laundry` (`M–F 08–16, 60 °C ΔT20, 2%/d`) | `−6.7% / 11k` | `+0.5% / 11k` | `−3.2% / 41k` | `−9.5% / 29k` | `−17.3% / 45k` | `−11.9% / 39k` |
| `HiTemp Steam` (`Flat, 120 °C, 3%/d`) | `−1.5% / 54k` | `+1.6% / 41k` | `+1.9% / 76k` | `−3.1% / 71k` | `−14.7% / 240k` | `−5.3% / 188k` |
| `WasteHeat` (`Dairy, 90 °C wh25, 1%/d`) | `−2.6% / 46k` | `+1.2% / 39k` | `+1.9% / 78k` | `−4.6% / 66k` | `−18.4% / 214k` | `−9.2% / 173k` |

---

## 6. Reproduce & limits

```bash
python3 projects/industrial-heat/marginal/process_realism.py \
    --ercot /tmp/rgw_ercot --de /tmp/rgw_de_heat \
    --es workspace/agy/industrial-heat/es \
    --au workspace/agy/industrial-heat/au \
    --nrel workspace/agy/industrial-heat/nrel_1832/1_hourly_schedule.xlsx
```

Runtime: ~4.5 min (dominated by `24` Dim B MILPs at `time_limit = 15 s`, `mip_rel_gap = 1e-3`).

**Limits and remaining uncertainties:**
- **Derived vs metered loads:** NREL GDR 1832 profiles are QPC/MECS-derived industry allocation weights (not metered boiler steam flow); `Laundry` and `Night` are synthetic on/off schedules. Real sites can exhibit batch spikes, weekend maintenance shut-downs, and minimum-temperature storage cutoffs (thermocline degradation not modeled).
- **Illustrative VFD PLR curves & 4-week slice:** Dim B uses qualitative EN 14825-style humped/harsh curves on a 672-hour seasonal slice (`Jan/Apr/Jul/Oct` days 14–20) without demand charges or compressor ramp/start-stop wear costs. `SA1` MILPs stopped at `mip_gap = 1.7–5.0e-3`.
- **No CAPEX or gas backup in Dim A/B/C/E:** Variable-load profiles require larger heat-pump ratings (`0.80 → 1.76 MW_e`), shifting capital cost materially (not amortized in this script).

[Back to marginal-rate test](README.md) · [Industrial heat](../README.md)
