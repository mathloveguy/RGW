# Multi-Region Capacity-Expansion & Hourly Dispatch Results

**Status:** AI-modeled HiGHS 1.12 Dual-IPM linear program ([`dispatch_lcos.py`](dispatch_lcos.py)), driven by real 2021–2025 ERA5 solar/wind reanalysis data ([`weather_summary.csv`](data/weather_summary.csv)). All **267 solves** converged to `kOptimal` (`max dual_gap = $0.0022/t`, `9` solves used exact simplex fallback, conservation verified). Outputs: [`lp_resolution_validation.csv`](results/lp_resolution_validation.csv), [`regional_lcos.csv`](results/regional_lcos.csv), [`weather_years.csv`](results/weather_years.csv). *(Note: LP inputs used the pre-audit `Fe` Shomate segment before the `1100–1184 K` split in `thermochemistry.py`, a `<$0.4/t` difference with zero effect on rankings.)*

> **Important scope note:** `WACC = 7%`, `$0/t CO₂` carbon price, zero subsidies, zero O₂/slag byproduct credits. All costs per **1.000 t liquid crude steel at 1,600 °C**. `Sweden_SE1` uses islanded coastal ERA5 solar+wind (no hydro grid), so it represents a dark-calm stress test rather than regulated Swedish hydro prices.

## 1. Resolution Convergence & Full 5-Year (43,824-Hour) Joint Check (`Pilbara, 2026`)

| Route | `2023 dt=1h` | `2023 dt=2h` | `2023 dt=3h` | `2023 dt=4h` | `2023 dt=8/12h` | `5-yr dt=4/8/12h` | 5-yr vs 2023 Gap | Stockpile (2023 → 5-yr) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `H2_DRI_ESF_FB` | — | $615.6 | $613.9 | $604.0 | $584.8 (`12h`) | $588.5 (`12h`) | **+$3.7/t** | `15.4 → 25.5 d` |
| `ALK_EW_DIR_EAF` | $550.5 | $546.8 | $545.1 | $536.8 | $530.1 (`8h`) | $532.6 (`8h`) | **+$2.5/t** | `19.8 → 29.6 d` |
| `ACID_EW_DRAIN_EAF` | $562.5 | $559.1 | $557.0 | $546.8 | $539.7 (`8h`) | $542.5 (`8h`) | **+$2.8/t** | `20.5 → 30.5 d` |
| `MOE` | $1,625.0 | $1,588.5 | $1,572.1 | $1,552.3 | — | $1,604.5 (`4h`) | **+$52.2/t** | `0.0 → 0.0 d` |

- Moving from `dt=2h` to exact `dt=1h` shifts EW LCOS by only `+$3.4–$3.7/t` (`~0.6%`), confirming `dt=2h` preserves dispatch fidelity across the 267-solve matrix.
- Solving the **full 5-year (43,824-hour) joint LP** adds only `+$2.5–$3.7/t` to flexible routes (buffered by growing the solid-iron yard to `25–30 days`) but **`+$52.2/t`** to inflexible `MOE` — **14× larger** multi-year weather exposure.

## 2. Islanded Zero-Carbon LCOS Across Seven Global Regions (`$/t crude steel, $0/t CO₂`)

### 2026 Current-Technology Era

| Region (Ore / H₂ Store) | `BF_BOF` New (Reline) | `H2_DRI_EAF` (`DR_67`) | `H2_DRI_ESF_FB` | `ALK_EW_DIR` | `ACID_EW_DRAIN` | `MOE` | `MOE_PIG_FLEX` |
|---|---:|---:|---:|---:|---:|---:|---:|
| Pilbara (`61.5%` / tank) | $467 ($416) | $612 | $616 | **$547** | $559 | $1,625 | $1,551 |
| India: Gujarat RE + Odisha ore (`59.5%` / tank) | $502 ($450) | $605 | $611 | **$526** | $538 | $1,227 | $1,210 |
| India: Odisha co-located (`59.5%` / tank) | $463 ($411) | $660 | $648 | **$555** | $563 | $1,527 | — |
| Brazil: Bahia (`61.5%` / tank) | $473 ($422) | $609 | $610 | **$547** | $563 | $1,314 | — |
| Sweden SE1 (`DR_67` / LRC, no hydro) | $515 ($464) | $974 | $1,012 | **$886** | $950 | $3,712 | — |
| US West Texas (`61.5%` / salt) | $498 ($446) | $623 | $645 | **$556** | $567 | $1,721 | $1,643 |
| South Korea: Pohang (`61.5%` / tank) | $518 ($467) | $796 | $808 | **$752** | $777 | $1,863 | $1,778 |

### 2035 NOAK Technology Era

| Region (Ore / H₂ Store) | `BF_BOF` New (Reline) | `H2_DRI_EAF` (`DR_67`) | `H2_DRI_ESF_FB` | `ALK_EW_DIR` | `ACID_EW_DRAIN` | `MOE` | `MOE_PIG_FLEX` |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Pilbara** | $467 ($416) | $499 | $494 | **$448** | **$457** | $993 | $990 |
| **India (Gujarat RE)** | $502 ($450) | $508 | $502 | **$453** | **$464** | $791 | $812 |
| **India (Odisha co-located)** | $463 ($411) | $534 | $510 | **$446** | **$454** | $955 | — |
| **Brazil (Bahia)** | $473 ($422) | $501 | $490 | **$459** | **$467** | $818 | — |
| Sweden SE1 (no hydro) | $515 ($464) | $769 | $801 | **$734** | $808 | $2,230 | — |
| **US West Texas** | $498 ($446) | $532 | $537 | **$484** | $505 | $1,067 | $1,063 |
| South Korea (Pohang) | $518 ($467) | $643 | $643 | **$617** | $643 | $1,162 | $1,155 |

- **In 2035 at `$0/t CO₂`, `ALK_EW_DIR` beats unsubsidized greenfield `BF-BOF` in 5 of 7 regions** (`Pilbara`, `India-Gujarat`, `India-Odisha`, `Brazil-Bahia`, `West Texas`), and **`ACID_EW_DRAIN` beats `BF-BOF` in 4 of 7 regions** (`West Texas` is `$505.1` vs `$497.7/t`, `+$7.4/t`). Against brownfield `BF-BOF` relines in Pilbara/Odisha/Bahia, EW remains `$32–$43/t` higher (`~$17–$23/t CO₂` implied breakeven carbon price).
- **In South Korea (`Pohang`), domestic green ironmaking stays `$99–$125/t` above `BF-BOF`** even in 2035 — driving the clean-iron trade case analyzed in [`TRADE_CORRIDORS.md`](TRADE_CORRIDORS.md).
- **`MOE_PIG_FLEX` (`P_min = 0.784`) fails to rescue islanded MOE**: flexing inside a `21.6%` thermal window (assuming 100% cold pig casting + EAF remelt; flat `MOE` forces `p_red = 1.0` and ignores `P_min`) saves at most `$74–$85/t` in 2026 (`$3–$7/t` in 2035), and costs `+$21/t` in Gujarat 2035.

## 3. "Iron-as-Seasonal-Battery" Ablation (`Pilbara, 2035`)

Removing only the solid intermediate iron stockpile (`allow_iron_stockpile=False`) while keeping weather, ore, and CAPEX identical:

| Route | With Solid Iron Stockpile | Without Stockpile | Value of Solid-Iron Buffer |
|---|---:|---:|---:|
| `H2_DRI_ESF_FB` | $493.9/t (`13.3 d` HBI) | $522.1/t | **+$28.2/t** |
| `ALK_EW_BEN_EAF` | $458.2/t (`25.7 d` Fe plate) | $893.6/t | **+$435.5/t** |
| `ACID_EW_DRAIN_EAF` | $457.1/t (`26.3 d` Fe plate) | $1,040.6/t | **+$583.5/t** |

Solid cold iron plate yard storage (`$10/t` slab CAPEX across `~4,500 kWh_el/t` displaced electricity ≈ **`$0.0022/kWh_eq`**, `~79,000×` cheaper in CAPEX than `$175/kWh` Li-ion BESS; even counting iron inventory working capital at `$450/t` gives `~$0.10/kWh_eq`, `~1,750×` cheaper) transforms flexible aqueous electrowinning from a `$1,041/t` curiosity into a `$457/t` BF-BOF competitor. *(Note: working-capital financing on a 26-day iron yard is `~$2.2/t` at 7% WACC, omitted from LP CAPEX.)*

## 4. Firm Clean PPA Sensitivity (`2035 Era`, `$/t crude steel`)

| Region | Route | Islanded | `$75/MWh` Firm PPA (Firm %) | `$100/MWh` Firm PPA (Firm %) |
|---|---|---:|---:|---:|
| Pilbara | `MOE` | $992.8 | $605.3 (`36.4%`) | $638.8 (`27.7%`) |
| Pilbara | `H2_DRI_ESF_FB` | $493.9 | $467.2 (`6.2%`) | $472.3 (`5.0%`) |
| Pilbara | `ACID_EW_DRAIN_EAF` | $457.1 | $448.0 (`2.8%`) | $451.3 (`2.1%`) |
| India | `MOE` | $790.6 | $610.4 (`30.7%`) | $637.6 (`23.9%`) |
| West Texas | `MOE` | $1,067.3 | $616.3 (`24.7%`) | $639.4 (`20.9%`) |
| Korea Pohang | `MOE` | $1,162.4 | $714.5 (`71.8%`) | $773.9 (`46.2%`) |

Even with unlimited `$75/MWh` firm clean baseload, `MOE` remains `$138–$157/t` above flexible `ACID_EW_DRAIN_EAF` in Pilbara and India.

## 5. Inter-Annual Weather Variance (`2021–2025`, 2026 CAPEX, Islanded)

| Region | `H2_DRI_ESF_FB` Spread | `ACID_EW_DRAIN_EAF` Spread | `MOE` Spread |
|---|---:|---:|---:|
| Pilbara | `$601.7–$615.6` (**$14.0/t**) | `$555.6–$563.3` (**$7.7/t**) | `$1,360.6–$1,625.0` (**$264.4/t**) |
| India (Gujarat) | `$610.7–$627.7` (**$16.9/t**) | `$537.9–$556.6` (**$18.8/t**) | `$1,226.6–$1,442.9` (**$216.4/t**) |
| West Texas | `$614.1–$644.8` (**$30.7/t**) | `$567.5–$583.0` (**$15.5/t**) | `$1,328.4–$1,720.8` (**$392.4/t**) |
| Sweden SE1 (no hydro) | `$864.0–$1,088.8` (**$224.9/t**) | `$838.6–$991.1` (**$152.5/t**) | `$2,704.0–$4,739.7` (**$2,035.7/t**) |

## 6. Reproduction

```bash
python3 projects/primary-iron/dispatch_lcos.py
```
