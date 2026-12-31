# Zero-Subsidy Breakthrough Frontiers & Global 2030–2060 Planetary CO₂ Ledger

**Status:** AI-modeled inverse-design frontiers ([`breakthrough_frontier.py`](breakthrough_frontier.py)) outputting [`frontier_contours.csv`](results/frontier_contours.csv) (`182` rows) and [`global_impact.csv`](results/global_impact.csv) (`12` rows). **All global CO₂ and warming values represent conditional technical addressable potential only — NOT adoption forecasts, policy commitments, or RGW-attributable reductions.**

## 1. Inverse-Design Zero-Subsidy Frontiers (`Pilbara 2035, $0/t CO₂`)

Reference unsubsidized Blast Furnace benchmarks on `PILBARA_62`: **greenfield `BF_BOF_NEW = $467.5/t`**, **brownfield reline `BF_BOF_RELINE = $416.0/t`**. (Korea seaborne `BF_BOF_NEW = $518.2/t`.)

### A. Acidic Iron Electrowinning (`ACID_EW_DRAIN_EAF`, LP-anchored fixed `CF = 0.35`, `$26.4/MWh`)

| Cell Voltage `V_cell` | Current Density `j` | Cell-House `$400/m²` | `$1,050/m²` | `$1,600/m²` | `$2,400/m²` |
|---:|---:|---:|---:|---:|---:|
| `1.90 V` | `500 A/m²` | **$441.0** | $531.0 | $607.1 | $717.8¹ |
| `1.90 V` | `2,000 A/m²` | **$400.2**\* | **$422.8** | **$442.0** | $469.8 |
| `2.10 V` | `2,000 A/m²` | **$409.3**\* | **$431.9** | **$451.1** | $478.9 |
| `2.31 V` (2026 @ `1.2 kA/m²`) | `2,000 A/m²` | **$418.8** | **$441.4** | **$460.6** | $488.5 |
| **`2.72 V` (2035 @ `2.2 kA/m²`)** | `2,000 A/m²` | **$437.4** | **$460.1** | $479.2 | — |
| **`2.72 V` (2035 @ `2.2 kA/m²`)** | `4,000 A/m²` | **$434.1** | **$445.7** | **$455.6** | — |

*\*Bold = beats greenfield `BF_BOF_NEW` (`$467.5/t`). Star (`*`) = **beats even brownfield `BF_BOF_RELINE` (`$416.0/t`) at `$0/t CO₂`!** ¹Fixed-`CF = 0.35` analytical grid overstates low-`j`/high-CAPEX corners because a real LP raises `CF` (e.g., an independent HiGHS spot check at `V = 1.90 V, j = 500 A/m², $2,400/m²` gives **`$603.3/t`** at optimal `CF = 0.69`, vs `$717.8/t` fixed-CF); at the high-`j`/low-CAPEX corner (`V = 1.90 V, j = 4,000 A/m², $400/m²`), the live LP gives **`$402.6/t`** (vs `$395.8/t` fixed-CF).*

- **Key law:** Below `j = 1,000 A/m²`, active electrode area explodes (`>300,000 m²/Mt-yr` at `CF = 0.35`), trapping cell-house CAPEX above BF-BOF unless cell-houses fall to `$400/m²`. At the actual 2035 model voltage (`2.72 V`, `j = 2,200 A/m²`), clearing `BF_BOF_RELINE` (`$416/t`) requires lowering `V_cell` toward `1.9–2.1 V`.

### B. Alkaline Iron Electrowinning (`ALK_EW_DIR_EAF`, LP-anchored `CF = 0.36`, `$28.0/MWh`, `$850/m²`)

| `j` (`A/m²`) | `f_diss_SiO₂ = 0.0` | `0.10` | `0.25` | `0.50` | `0.80` |
|---:|---:|---:|---:|---:|---:|
| `1,000` | **$417.7** | **$439.6** | **$449.9** | $467.9 | $490.9 |
| `1,800` | **$399.9**\* | **$421.5** | **$431.2** | **$448.2** | $469.9 |
| `3,000` | **$397.7**\* | **$419.2** | **$429.0** | **$446.0** | $467.8 |

- **Best frontier point (`$400/m²`):** **`$383.2/t`** (`f_diss = 0.0`, `j = 1,800 A/m²`).
- **Gangue-dissolution cliff:** Moving `f_diss_SiO₂` from `0.0 → 0.80` adds **`+$70/t`** (unrecoverable NaOH bleed + silicate polymerization FE loss), pushing every current density back **above** greenfield `BF-BOF` (`$467.5/t`).

### C. Molten Oxide Electrolysis (`MOE`, exact HiGHS Dual-IPM LP, `dt = 1 h`)

| `V_cell` | `P_min = 0.35` | `P_min = 0.55` | `P_min = 0.784` (ODE) | `P_min = 0.90` |
|---:|---:|---:|---:|---:|
| `2.20 V` | $775.7 | $870.4 | $987.7 | $1,052.8 |
| `2.50 V` | $808.5 | $915.7 | $1,048.9 | $1,122.8 |
| `2.85 V` | $846.6 | $968.5 | $1,120.3 | $1,204.4 |
| `3.30 V` | $895.8 | $1,036.4 | $1,212.1 | $1,309.3 |

- **0 of 16 islanded frontier points beat `BF-BOF`**, even at aspirational `V = 2.20 V` and `P_min = 0.35`. Islanded renewables cannot rescue high-temperature molten cells; even firm `$75/MWh` baseload only lowers `MOE` to `$605–$616/t` (`REGIONAL_DISPATCH.md`). *(Note: for `P_min < 0.95`, the model uses `MOE_PIG_FLEX`, which adds cold pig-iron casting + EAF remelt to deliver the same steady liquid steel; removing that `~$85/t` remelt still leaves `MOE` at `~$690/t` at `2.20 V, P_min = 0.35`.)*

### D. Fluidized-Bed `H₂-DRI-ESF` (`H2_DRI_ESF_FB`, exact HiGHS Dual-IPM LP, `dt = 2 h`)

| Electrolyzer CAPEX | H₂ Store `$35/kg` (salt) | `$150/kg` (LRC) | `$400/kg` (tank) | `$600/kg` (tank) |
|---:|---:|---:|---:|---:|
| `$250/kW` | **$455.7** | **$458.8** | **$465.8** | $471.0 |
| `$450/kW` | $475.4 | $478.3 | $484.9 | $489.9 |
| `$550/kW` | $484.7 | $487.4 | $493.9 | $498.7 |
| `$950/kW` | $517.7 | $520.5 | $526.7 | $531.4 |

- **Key surprise — electrolyzer CAPEX beats salt caverns `4:1`:** Dropping H₂ storage from `$600/kg` steel tanks to `$35/kg` salt caverns saves only **`$14–$15/t`** (once paired with a `13–20 day` solid HBI buffer), whereas cutting electrolyzer CAPEX from `$950/kW → $250/kW` saves **`$60–$62/t`**, crossing below `BF_BOF_NEW` (`$467.5/t`) even with `$400/kg` steel tanks (`$465.8/t`)!

## 2. The DR-Grade Resource Wall vs BF-Grade Unlock (`2030–2060`)

Worldsteel 2024–2025 approximate primary `BF-BOF` crude steel baseline: **`1,359 Mt/yr`**, emitting **`2.80 Gt CO₂/yr`** (primary BF-BOF only; total iron & steel sector including scrap EAF, gas DRI, indirect power, and downstream processing is ~`3.6–3.9 Gt CO₂/yr`).

| Region | 2025 BF-BOF (Mt/yr) | CO₂ Intensity (t/t) | Annual Gt CO₂ | DR-Accessible Share |
|---|---:|---:|---:|---:|
| China | 880 | 2.05 | 1.80 | 8% |
| India | 110 | 2.25 | 0.25 | 5% |
| Japan & South Korea | 105 | 1.98 | 0.21 | 12% |
| EU-27 & UK | 78 | 1.92 | 0.15 | 28% |
| Russia & CIS | 68 | 2.15 | 0.15 | 15% |
| ASEAN & Rest of Asia | 55 | 2.20 | 0.12 | 5% |
| Americas | 48 | 1.95 | 0.09 | 35% |
| MENA & Africa | 15 | 2.00 | 0.03 | 65% |
| **Total** | **1,359** | **2.06 avg** | **2.80** | — |

### Cumulative 2030–2060 Technically Addressable CO₂ & Warming Equivalent

Using IPCC AR6 TCRE central sensitivity `0.45 °C / 1,000 Gt CO₂` (`0.27–0.63 °C` likely range) against a declining primary-demand trajectory (`1,380 Mt/yr` in 2030 → `1,240 Mt/yr` in 2050 → `1,100 Mt/yr` in 2060 as scrap rises):

| Scenario (Technical Potential Only) | 2050 Deployed (Mt/yr) | ΔCO₂ Intensity (t/t) | Cumulative 2030–2060 (Gt CO₂) | TCRE Central [Range] (°C) |
|---|---:|---:|---:|---:|
| `DR_Grade_Only_Wall` (`220 Mt/yr` cap) | 220 | 1.97 | **10.4** | `0.0047 °C` [`0.0028–0.0066`] |
| `Moderate_BF_Unlock` (65% of demand) | 806 | 1.97 | **37.2** | `0.0167 °C` [`0.0100–0.0234`] |
| `Rapid_BF_Unlock_2050` (100% by 2050) | 1,240 | 1.97 | **51.1** | `0.0230 °C` [`0.0138–0.0322`] |
| `Rapid_BF_Residual_0.23` (fossil C/lime kept) | 1,240 | 1.82 | **47.1** | `0.0212 °C` [`0.0127–0.0297`] |

- **Unlocking BF-grade ore (`58–62% Fe`) multiplies technically addressable 2030–2060 CO₂ by `3.6–4.9×`** (`10.4 → 37.2–51.1 Gt CO₂`).
- **Residual fossil carburizer + limestone CO₂ (`0.233 t/t` in `H2_DRI_ESF_FB`) leaks `4.0 Gt CO₂`** over 2030–2060 unless biocarbon, electric calcination, or zero-carbon process routes replace it.
- These are **permanent cumulative CO₂ reductions** (unlike short-lived methane, avoided CO₂ lowers peak warming irreversibly over centuries) — conditional on real industrial deployment that has not yet occurred.

## 3. Reproduction

```bash
python3 projects/primary-iron/breakthrough_frontier.py
```
