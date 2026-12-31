# Coupled Electrochemical, Gangue-Chemistry & Thermal-Freeze Physics Limits

**Status:** AI-modeled first-principles calculations ([`electrochem_physics.py`](electrochem_physics.py)), outputting [`route_physics.csv`](results/route_physics.csv), [`moe_freeze.csv`](results/moe_freeze.csv), and [`moe_anode_sweep.csv`](results/moe_anode_sweep.csv). Cross-checked internally (2nd-law SEC floor, ESF enthalpy vs Metso/Hatch range, Radau vs independent RK4 within `0.067 K`). Not vendor quotes or experimental data.

## 1. Equal-Service Comparison on `PILBARA_62` (61.5% Fe, 4.8% SiO₂, 2.4% Al₂O₃, 4.2% LOI)

All values per **1.000 t liquid crude steel at 1,600 °C** (2026 technology era):

| Route | Total Elec (MWh/t) | Direct Fossil CO₂ (t/t) | Key Physical Bottleneck | `P_min` Floor |
|---|---:|---:|---|---:|
| `BF_BOF_NEW` (reference) | 0.17 (+634 kg coal) | **1.95** | Coking coal + blast-furnace reduction (`$457.7/t` FOB Pilbara ore, `$200/t` HCC) | — |
| `BF_BOF_RELINE` (brownfield) | 0.17 (+634 kg coal) | **1.95** | Lower CAPEX (`$400/t-yr` vs `$1,000/t-yr` → `$406.2/t`) | — |
| `H2_DRI_ESF_SHAFT` | **3.73** | 0.233 | Needs BF pellets (`+$20/t`), `567 kWh/t` ESF, fossil carburizer + lime | 0.50 |
| `H2_DRI_ESF_FB` (fossil C) | 3.80 | 0.233 | Zero pelletizing; `567 kWh/t` ESF; **residual fossil C + lime** | **0.35** |
| `H2_DRI_ESF_FB` (biocarbon + e-calc) | 3.79 | **0.074** | Biocarbon `$450/t` premium; `CaCO₃` process CO₂ remains unless captured | **0.35** |
| `ALK_EW_DIR_EAF` (direct ore) | 4.19 | 0.050 | **19.7 kg/t NaOH bleed**; FE drops `0.90→0.80`; `207,106 m²/Mt-yr` at CF=1 | **0.00** |
| `ALK_EW_BEN_EAF` (beneficiated) | 3.92 | 0.033 | Cuts NaOH to `6.5 kg/t` & restores FE `0.87`, **but discards 15% Fe to tailings** | **0.00** |
| `ACID_EW_DRAIN_EAF` | 4.65 | **0.025** | SiO₂ insoluble (`18.4 kg/t` acid makeup); **high `V_cell = 2.31 V`**, `155,935 m²/Mt-yr` | **0.00** |
| `ACID_EW_TRICKLE_EAF` | 4.63 | **0.025** | Avoids draining via 4% cathodic protection trickle current (charged hourly in LP) | 0.04 |
| `ACID_EW_HOR_EAF` (H₂-depolarized) | **5.88** | **0.025** | **System energy trap**: low cell V (`1.15 V`) masked by electrolytic H₂ (`3e⁻/η_F`) | **0.00** |
| `MOE` (1,600 °C, Cr-Fe anode) | 5.15 | 0.061 | **`P_min = 0.784`** (ledge bridging), **`0.211 wt% Cr`** at 3 mm/mo recession (`4.2×` flat limit) | **0.784** |

### 2035 NOAK Technology Era (`PILBARA_62`)

| Route | Total Elec (MWh/t) | Cell V / `j` / `η_F` | Direct Fossil CO₂ (t/t) | Key Physical Change vs 2026 |
|---|---:|---:|---:|---|
| `H2_DRI_ESF_FB` (fossil C) | 3.50 | — (`46.5 kWh/kg` H₂) | 0.233 | Electrolyzer SEC drops `52.0 → 46.5 kWh/kg`; ESF stays `579 kWh/t` |
| `ALK_EW_DIR_EAF` | 4.46 | `1.93 V` / `1,800 A/m²` / `0.79` | 0.050 | Higher `j` cuts cell-house area `~44%` at `+$0.27 MWh/t` ohmic rise |
| `ACID_EW_DRAIN_EAF` | **5.40** | **`2.72 V` / `2,200 A/m²` / `0.88`** | **0.025** | Higher `j` raises `V_cell` to `2.72 V` (why `V_cell` catalysts matter!) |
| `MOE` (`1,600 °C`) | 4.02 | `2.21 V` / `10,000 A/m²` / `0.85` | 0.061 | **`f_chem` rises `0.541 → 0.735`** (leaves only `352 kW` Joule heat!) |

> **Key check on `H2_DRI_ESF`:** Our first-principles NIST enthalpy balance (550 °C hot DRI, slag to 1,550 °C, residual FeO reduction, cold limestone calcination, 76% ESF thermal efficiency) gives **`579 kWh/t`** on `PILBARA_62` (after exact NIST `Fe` `1100–1184 K` Shomate split; `567 kWh/t` in the pre-audit `regional_lcos.csv` LP run, `<$0.4/t` difference), matching the lower-middle of the published Metso/Hatch `550–780 kWh/tHM` range.

## 2. Three Structural Physical Traps (Independent of Solar Cost)

### Trap A — Alkaline Caustic–Gangue Dissolution (Siderwin/Volteron)
In hot 50 wt% NaOH (110 °C), dissolved `SiO₂` consumes `1.331 kg NaOH/kg SiO₂` and `Al₂O₃` consumes `0.785 kg NaOH/kg Al₂O₃`. Even assuming 70% recovery via Bayer lime causticization (30% lost in desilication mud bleed), dissolved silicates polymerize and depress Faradaic efficiency (`0.90 → 0.80` on `PILBARA_62`, worse on `LEAN_55`). Beneficiating to 67.5% Fe rescues NaOH and FE but adds grinding (`35 kWh/t ore`), reagents (`$12/t ore`), and **15–22% iron loss to tailings**.

### Trap B — Acidic H₂-Depolarized Anode (HOR) Energy Illusion
Depolarizing an acidic iron-electrowinning anode with H₂ drops cell voltage from `2.31 V` to `1.15 V` (correcting `pH_cat = 2.0` vs `pH_an = 0.5`). However, supplying stoichiometric H₂ from water electrolysis *raises* total system electricity:
- **Pathway A (`Fe⁰` ferric scrubber, `3e⁻/net Fe`, `1.5 H₂ / η_F`):** **`5.88 MWh_AC/t`** (vs `4.65 MWh_AC/t` OER, **`+26%`**).
- **Pathway B (direct `H₂` chemical pre-reduction of `Fe₂O₃ → Fe²⁺`, `2e⁻/net Fe`):** still **`~5.02 MWh_AC/t`** (`+8%` worse than OER).
HOR only improves system energy if low-cost waste/byproduct H₂ is available — which cannot scale to `1.3 Gt/yr` steel.

### Trap C — MOE Freeze-Out & Inert Cr-Fe Anode Contamination
Two-state coupled bath-temperature (`T_b`) and freeze-lining ledge (`δ`) ODE for a `600 kA` industrial MOE cell (`V = 3.00 V`, `η_F = 0.85`, `T_nom = 1,600 °C`, `T_liq = 1,460 °C`, `δ_nom = 12 cm`, `A_side = 16 m²`, `C_th = 32.25 MJ/K`):

| Power Fraction | `T_b` 6 h (°C) | `T_b` 24 h (°C) | Ledge 6 h (cm) | Ledge 24 h (cm) | Time to Liquidus | Time to 22 cm Ledge | Time to 50 cm Bridge | Radau vs RK4 Error |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1.00 | 1,600.0 | 1,600.0 | 12.0 | 12.0 | — | — | — | `0.00e+00 K` |
| 0.90 | 1,575.0 | 1,570.5 | 14.0 | 15.2 | — | — | — | `2.49e-03 K` |
| 0.85 | 1,562.5 | 1,555.7 | 15.2 | 17.5 | — | — | — | `3.26e-03 K` |
| 0.80 | 1,550.0 | 1,541.0 | 16.5 | 20.6 | — | — | — | `3.99e-03 K` |
| 0.75 | 1,537.5 | 1,526.2 | 17.8 | 24.8 | — | **12.0 h** | — | `4.48e-03 K` |
| 0.70 | 1,525.0 | 1,511.5 | 19.3 | 30.4 | — | **8.4 h** | — | `5.50e-03 K` |
| 0.60 | 1,500.0 | 1,482.0 | 22.4 | 46.3 | — | **5.8 h** | **29.0 h** | `7.17e-03 K` |
| 0.50 | 1,475.0 | 1,460.0 | 25.9 | 65.0 | **9.2 h** | **4.7 h** | **14.8 h** | `8.37e-03 K` |
| 0.25 | 1,460.0 | 1,460.0 | 44.5 | 65.0 | **3.2 h** | **3.3 h** | **6.8 h** | `6.71e-02 K` |
| 0.00 | 1,460.0 | 1,460.0 | 65.0 | 65.0 | **2.0 h** | **2.3 h** | **4.5 h** | `2.62e-02 K` |

- Unconstrained steady-state `T_b ≥ T_liq + 20 K` alone would suggest `P_min = 0.593`, which hides runaway ledge growth. Enforcing `δ ≤ 22 cm` (before frozen slag bridges into the active electrode channel) yields **`P_min = 0.784`** (`T_b = 1,536 °C`).
- **2035 lower-voltage `MOE` freeze coupling (`V = 2.21 V`):** Dynamic `f_chem(V_nom)` jumps from `0.541 → 0.735`, cutting internal Joule self-heating from **`826 kW → 352 kW` (−57%)**. A 2035 pot would freeze inside a 2026 shell unless redesigned with `~2.3×` thicker insulation (which then yields `P_min = 0.548` at `δ ≤ 22 cm`).
- At `0%` power (2026 `3.00 V` cell blackout), the cell hits liquidus in **`2.0 h`**, exceeds `22 cm` ledge in **`2.3 h`**, and bridges solid (`50 cm`) in **`4.6 h`**.
- **Anode Cr contamination (`Cr70-Fe30`, 60% partition to metal, `j_a = 1.0 A/cm²`)**: keeping flat-steel Cr below **`0.05 wt%`** requires anode recession **`≤ 0.71 mm/month`**. At `2026` `3.0 mm/mo` → **`0.211 wt% Cr`** and **`$155.0/t` anode cost** (`5.034 kg/t × $28/kg + $14/t swap`); at `2035` `1.0 mm/mo` → **`0.070 wt% Cr`** and **`$61.0/t`** (still above flat-steel spec!). See [`moe_anode_sweep.csv`](results/moe_anode_sweep.csv).

## 3. Reproduction

```bash
python3 projects/primary-iron/electrochem_physics.py
```
