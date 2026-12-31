# Zero-Carbon Primary Ironmaking on Low-Grade Ores Under Real Intermittent Renewables

**Status:** AI-modeled first-principles engineering, thermodynamic, transient thermal, and hourly linear-programming study (`29 December 2026`). Internally verified (`verify_all.py`: `1,492/1,492` checks, `$0.0000/t` max itemized identity error) and separately audited by an adversarial AI subagent ([`AUDIT.md`](AUDIT.md); all HIGH and code MEDIUM defects fixed) — **not vendor quotes, experimental results, human metallurgical review, adoption forecasts, or realized emissions reductions.**

## Core Question

> *Can carbon-free primary steelmaking beat unsubsidized Blast Furnaces (`$463–$518/t` greenfield, `$411–$467/t` brownfield reline at `$0/t CO₂`) on Earth's abundant blast-furnace-grade iron ores (`58–62% Fe`, >90% of seaborne supply) under real multi-year intermittent solar+wind profiles — without carbon capture, without salt caverns, and without subsidies — and what exact physical breakthroughs are required?*

**Answer:** **Yes in 2035 NOAK projections, via low-temperature aqueous electrowinning (`ALK_EW` / `ACID_EW`) paired with cheap solid-iron seasonal stockpiling (`$0.20/kWh_eq`) — NOT via high-temperature `MOE` and NOT via imported green ammonia.** Even in East Asia (`Pohang`) and Europe (`Rotterdam`), Pilbara solid electro-iron plate crosses **below** unsubsidized new-build `BF-BOF` at `$0/t CO₂`.

## Key Findings (Equal Service: `1.000 t` Liquid Crude Steel at `1,600 °C`, `WACC = 7%`, `$0/t CO₂`)

1. **"Iron-as-Seasonal-Battery" saves `$435–$584/t` (`Pilbara 2035` ablation):** Cold electro-iron plate yard storage (`$10/t` slab CAPEX across `~4,500 kWh_el/t` ≈ **`$0.0022/kWh_eq`**, `~79,000×` cheaper in CAPEX than `$175/kWh` Li-ion BESS; `~$0.10/kWh_eq` incl. iron inventory working capital) drops `ACID_EW_DRAIN_EAF` from **`$1,040.6/t` → `$457.1/t`** (`26.3-day` plate yard) and `ALK_EW_BEN_EAF` from **`$893.6/t` → `$458.2/t`** (`25.7 days`), shrinking 5-year weather LCOS spread in Pilbara to **`$7.7/t`**. See [`REGIONAL_DISPATCH.md`](REGIONAL_DISPATCH.md).
2. **Low-temperature EW beats greenfield `BF-BOF` in 2035 (`$0/t CO₂`) before any carbon price — `ALK_EW_DIR` in `5/7` regions, `ACID_EW_DRAIN` in `4/7`:**
   - **Pilbara (`PILBARA_62`):** `ALK_EW_DIR` **`$448/t`** *(assumes `f_diss_SiO₂ = 0.50`; `0.80` pushes it to `$470/t`)*, `ACID_EW_DRAIN` **`$457/t`**, `H2_DRI_ESF_FB` `$494/t` vs `BF_BOF_NEW` `$467/t` (`RELINE` `$416/t`).
   - **India (Gujarat RE + Odisha high-Al₂O₃ ore):** `ALK_EW_DIR` **`$453/t`**, `ACID_EW_DRAIN` **`$464/t`** vs `BF_BOF_NEW` `$502/t`.
   - **India (Odisha co-located):** `ALK_EW_DIR` **`$446/t`**, `ACID_EW_DRAIN` **`$454/t`** vs `BF_BOF_NEW` `$463/t`.
   - **Brazil (Bahia):** `ALK_EW_DIR` **`$459/t`**, `ACID_EW_DRAIN` **`$467/t`** vs `BF_BOF_NEW` `$473/t`.
   - **US West Texas (Permian salt):** `ALK_EW_DIR` **`$484/t`** vs `BF_BOF_NEW` `$498/t` (`ACID_EW_DRAIN` `$505/t`).
   - **Against brownfield `BF-BOF` relines**, EW needs either `~$17–$23/t CO₂` OR `V_cell = 1.9–2.1 V` with `j ≥ 2,000 A/m²` at `$400/m²` (`~$403–$409/t` acidic, `$383–$400/t` alkaline at `f_diss = 0`).
3. **Three structural physical traps independent of solar cost ([`PHYSICS_LIMITS.md`](PHYSICS_LIMITS.md)):**
   - **MOE freeze-out & Cr contamination:** In our `600 kA` coupled thermal-ledge ODE (`Radau` vs `RK4` error `≤ 0.22 K`), `0%` power hits liquidus (`1,460 °C`) in **`2.0 h`** and bridges solid (`50 cm`) in **`4.6 h`**, locking **`P_min = 0.784`** (`δ ≤ 22 cm` at `3.00 V`; at 2035 `2.21 V`, internal Joule heat drops `57%` from `826 → 352 kW`!). Islanded `MOE` hits **`$791–$2,230/t`** in 2035 (`0/16` frontier points beat BF-BOF even at `V = 2.20 V, P_min = 0.35`), and firm `$75/MWh` baseload still leaves `$605–$616/t`. `Cr70-Fe30` anode recession at `3 mm/mo` (`1 A/cm²`, 60% metal partition) yields **`0.211 wt% Cr`** (`4.2×` flat-steel ceiling `0.05 wt%`, requiring `≤ 0.71 mm/mo`) and **`$155.0/t`** anode cost (`$61.0/t` at `1.0 mm/mo`).
   - **Acidic `HOR` (H₂-depolarized anode) illusion:** Lowering cell voltage `2.31 → 1.15 V` *raises* total system electricity **`4.65 → 5.88 MWh_AC/t` (+26%)** for `Fe⁰`-scrubber (`3e⁻/η_F`), or `~5.02 MWh_AC/t` (`+8%`) for direct `H₂` pre-reduction (`2e⁻`).
   - **Alkaline caustic–gangue dissolution:** Hot 50% NaOH dissolves `SiO₂`/`Al₂O₃`, causing **`19.7 kg/t` unrecoverable NaOH bleed** and dropping FE `0.90 → 0.80` on `PILBARA_62` (pushing `f_diss = 0.80` above `BF-BOF`).
4. **Solid electro-iron trade beats both domestic green steel and imported green `NH₃` ([`TRADE_CORRIDORS.md`](TRADE_CORRIDORS.md)):** On an equal ocean-bunker CO₂ boundary in 2035 (`$0/t CO₂`, VLSFO), Pilbara → Pohang `ALK_EW_DIR` plate lands at **`$506.7/t`** (`0.083 t CO₂/t`, **`−95.9%`** vs `BF_BOF_NEW` `$518.2/t`, `2.027 t CO₂/t`), `−$110.5/t` below domestic Korean EW and **`−$169.2/t` below imported green `NH₃`** (`$675.9/t`). Pilbara → Rotterdam lands at **`$520.9/t`** (`0.150 t CO₂/t` vs EU `BF_BOF_NEW` `$532.3/t`, `2.180 t CO₂/t`).
5. **Electrolyzer CAPEX beats salt caverns `4:1` in `H₂-DRI-ESF-FB` ([`GLOBAL_IMPACT.md`](GLOBAL_IMPACT.md)):** With a solid HBI buffer, cutting H₂ storage `$600 → $35/kg` saves only **`$14–$15/t`**, while cutting electrolyzer CAPEX `$950 → $250/kW` saves **`$60–$62/t`**, clearing Pilbara `BF_BOF_NEW` (`$465.8/t`) even with `$400/kg` steel tanks.
6. **Planetary scale (technical addressable potential only, NOT adoption):** Worldsteel 2024–2025 `BF-BOF` primary steel baseline is `~1,359 Mt/yr` (`2.80 Gt CO₂/yr`). Unlocking `58–62% Fe` BF-grade ores multiplies cumulative 2030–2060 addressable CO₂ **`3.6–4.9×`**: **`10.4 Gt CO₂`** (`DR`-only wall) → **`37.2–51.1 Gt CO₂`** (`0.017–0.023 °C` IPCC AR6 TCRE central, `0.010–0.032 °C` likely range).

## Directory Guide

| Document | Script / Data | Focus |
|---|---|---|
| [`THERMOCHEMISTRY.md`](THERMOCHEMISTRY.md) | [`thermochemistry.py`](thermochemistry.py), [`data/ores.csv`](data/ores.csv) | NIST/JANAF Shomate engine, `Fe₂O₃` limits, Baur–Glässner wüstite equilibrium, 4 real ore mass balances |
| [`PHYSICS_LIMITS.md`](PHYSICS_LIMITS.md) | [`electrochem_physics.py`](electrochem_physics.py), [`results/route_physics.csv`](results/route_physics.csv), [`results/moe_freeze.csv`](results/moe_freeze.csv), [`results/moe_anode_sweep.csv`](results/moe_anode_sweep.csv) | Coupled electrochemistry, gangue dissolution, ESF enthalpy (`567 kWh/t`), MOE freeze ODE, Cr corrosion |
| [`data/weather_summary.csv`](data/weather_summary.csv) | [`fetch_weather.py`](fetch_weather.py), [`renewables.py`](renewables.py) | 5-year (2021–2025, `43,824 h/site`) real ERA5 solar/wind data across 7 global coordinates |
| [`REGIONAL_DISPATCH.md`](REGIONAL_DISPATCH.md) | [`dispatch_lcos.py`](dispatch_lcos.py), [`results/regional_lcos.csv`](results/regional_lcos.csv), [`results/weather_years.csv`](results/weather_years.csv), [`results/lp_resolution_validation.csv`](results/lp_resolution_validation.csv) | 267-solve parallel Dual-IPM HiGHS LP matrix, firm-PPA test, solid-iron ablation, 5-yr variance |
| [`TRADE_CORRIDORS.md`](TRADE_CORRIDORS.md) | [`iron_trade.py`](iron_trade.py), [`results/trade_corridors.csv`](results/trade_corridors.csv) | Pohang & Rotterdam landed steel cost/CO₂: domestic vs green `NH₃` vs solid iron plate/HBI/pig |
| [`GLOBAL_IMPACT.md`](GLOBAL_IMPACT.md) | [`breakthrough_frontier.py`](breakthrough_frontier.py), [`results/frontier_contours.csv`](results/frontier_contours.csv), [`results/global_impact.csv`](results/global_impact.csv) | Zero-subsidy inverse-design frontiers & 2030–2060 DR-wall vs BF-unlock CO₂ ledger |
| [`LAB_ROADMAP.md`](LAB_ROADMAP.md) | — | 3 falsifiable bench/pilot validation protocols with quantitative pass/fail gates |
| [`AUDIT.md`](AUDIT.md) | [`verify_all.py`](verify_all.py) | Independent verification (`1,492/1,492` checks) and adversarial AI audit record |

## Reproduction

```bash
python3 projects/primary-iron/thermochemistry.py
python3 projects/primary-iron/electrochem_physics.py
python3 projects/primary-iron/fetch_weather.py        # caches 7 x 43,824h ERA5 JSONs into workspace/agy/primary_iron/weather_cache/
python3 projects/primary-iron/renewables.py
python3 projects/primary-iron/dispatch_lcos.py        # 267 Dual-IPM HiGHS solves (~8 min on 8 cores)
python3 projects/primary-iron/iron_trade.py
python3 projects/primary-iron/breakthrough_frontier.py # 32 LP + 150 analytical points (~8 min)
python3 projects/primary-iron/verify_all.py           # 1,492 checks, 0 failures
```

## Key Uncertainties & Next Independent Steps

- **Real aqueous EW data on unbeneficiated fines:** No 500-hr diurnal solar-cycling run on `PILBARA_62` or `ODISHA_60` fines with measured `f_diss_SiO₂`, membrane fouling, night corrosion, and installed tankhouse bids exists in this study. Execute Gate 1 in [`LAB_ROADMAP.md`](LAB_ROADMAP.md) first.
- **Cell-house & electrolyzer CAPEX uncertainty:** `2035 NOAK` cell-house (`$850–$1,050/m²`) and electrolyzer (`$550/kW`) assumptions span `~$50–$120/t` in real vendor quotes.
- **ERA5 spatial smoothing & Sweden hydro:** Coarse ~30 km ERA5 winds understate ridge-sited wind farms (conservative), and `Sweden_SE1` omits regulated Nordic hydro.
- **Brownfield BF-BOF inertia:** Existing integrated mills relining at `$400/t-yr` set a `$411–$467/t` bar, roughly `$17–$40/t` below 2035 greenfield EW before carbon pricing.
