# NIST/JANAF Thermochemistry & Multi-Ore Mass Balances

**Status:** AI-modeled first-principles calculation (`thermochemistry.py`), verified by internal assertions (zero elemental closure error, exact NIST-JANAF reference states). No external expert review.

## 1. Equal-Service Product Boundary

Every primary ironmaking route studied in `projects/primary-iron/` is normalized to **1.000 metric tonne of liquid crude steel at 1,873.15 K (1,600 °C)**:

- Composition: `99.3 wt% Fe`, `0.06 wt% C`, `<0.02 wt% P`, `<0.015 wt% S`, `<0.05 wt% Cr`.
- Electrochemical AC/DC rectifier efficiency: `96%` (`RECTIFIER_EFF = 0.96`).
- All enthalpies and Gibbs free energies use NIST Chemistry WebBook / JANAF Shomate polynomials (with transition-chained continuity enforcing `dH/dT = Cp`, `dS/dT = Cp/T`, and `dS_tr = dH_tr / T_tr` across iron allotropic transitions and melting at 1,809 K, hematite transitions, and FeO fusion at 1,650 K).

## 2. Fundamental Reduction Limits (`Fe₂O₃ → 2 Fe + 1.5 O₂`)

| Condition | ΔH° (kJ/mol) | ΔG° (kJ/mol) | `E_rev` (V) | `E_tn` (V) | Min Gibbs (MWh/t Fe) | Thermoneutral (MWh/t Fe) |
|---|---:|---:|---:|---:|---:|---:|
| 298.15 K (solid Fe) | 824.20 | 742.24 | 1.2821 | 1.4237 | 1.846 | 2.050 |
| 333.15 K (60 °C Acid EW) | 823.78 | 732.65 | 1.2656 | 1.4230 | 1.822 | 2.049 |
| 383.15 K (110 °C Alk EW) | 822.95 | 719.02 | 1.2420 | 1.4215 | 1.788 | 2.047 |
| 1,873.15 K (1,600 °C MOE, isothermal) | 829.00 | 346.55 | 0.5986 | 1.4320 | 0.862 | 2.062 |

- **Faradaic charge (`Fe³⁺ → Fe⁰`)**: `1,439.78 Ah/kg Fe` (`3F / M_Fe`). Any cell feeding hematite (`Fe₂O₃`) and evolving `O₂` requires 3 mol `e⁻` per mol Fe regardless of intermediate speciation.
- **Total enthalpy from 298 K ore to 1,600 °C liquid Fe**:
  - Sensible + phase-change heating of Fe (`25 → 1,600 °C`): `1.3310 MJ/kg Fe` (`0.370 MWh/t Fe`).
  - With O₂ cooled to 25 °C (perfect recuperation): **`2.4195 MWh/t Fe`**.
  - With O₂ exiting hot at 1,600 °C (unrecuperated MOE gas): **`2.6225 MWh/t Fe`** (`+0.203 MWh/t Fe`).
- **Implication for MOE**: To reach `4.0 MWh_AC/t Fe` from hematite at `96%` rectifier efficiency (`3.84 MWh_DC/t Fe`), a cell must satisfy `V_cell / η_F ≤ 2.667 V` (e.g., `V_cell ≤ 2.40 V` at `η_F = 0.90`). At `V_cell = 3.1 V` and `η_F = 0.85`, hematite MOE requires `5.47 MWh_AC/t Fe`.

## 3. Wüstite H₂ Reduction Equilibrium (`Fe₀.₉₄₇O + H₂ ⇌ 0.947 Fe + H₂O`)

Computed from NIST-JANAF wüstite (`ΔfH°₂₉₈ = −266.27 kJ/mol`, `S°₂₉₈ = 57.59 J/(mol·K)`):

| T (°C) | ΔG° (kJ/mol) | `K_eq = p_H₂O/p_H₂` | `λ_min = 1 + 1/K_eq` | Unrecuperated H₂ Reheat (kWh_th/t Fe) | H₂O Condenser Duty (kWh_th/t Fe) |
|---:|---:|---:|---:|---:|---:|
| 600 | 8.38 | 0.3151 | 4.174× | 392.8 | 324.6 |
| 700 | 7.54 | 0.3936 | 3.541× | 371.2 | 324.6 |
| 800 | 6.63 | 0.4755 | 3.103× | 354.8 | 324.6 |
| 900 | 5.60 | 0.5634 | 2.775× | 340.0 | 324.6 |
| 950 | 5.10 | 0.6054 | 2.652× | 335.5 | 324.6 |

Lower-temperature fluidized-bed H₂ reduction (`~800 °C`, avoiding sticking/agglomeration of goethitic fines) enforces a higher minimum recycle ratio (`3.10×` vs `2.78×` at 900 °C), slightly raising recycle gas compression and heat-exchange duty.

## 4. Four Benchmark Iron Ores (`data/ores.csv`)

At `96%` Fe recovery and `CaO/SiO₂ = 1.1` basicity (plus MgO flux to cap base-slag `Al₂O₃` at `22 wt%` for fluidity), producing `1.000 t` crude steel (`993 kg Fe`) yields:

| Ore ID | Fe (wt%) | SiO₂ / Al₂O₃ (wt%) | LOI (wt%) | Ore Charge (kg/t) | CaO / MgO Flux (kg/t) | Slag (kg/t) | Slag Al₂O₃ (%) | Goethite Dehyd. (kWh/t) | FOB Price ($/t) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `DR_67` | 67.5 | 1.8 / 0.7 | 0.5 | 1,532.4 | 27.3 / 0.0 | 124.2 | 8.6% | 6.3 | $145 (pellet) |
| `PILBARA_62` | 61.5 | 4.8 / 2.4 | 4.2 | 1,681.9 | 85.4 / 0.0 | 266.5 | 15.1% | 57.7 | $70 (fines) |
| `ODISHA_60` | 59.5 | 4.2 / 4.0 | 5.8 | 1,738.4 | 77.7 / 90.6 | 369.3 | 18.8% | 82.4 | $60 (fines) |
| `LEAN_55` | 55.0 | 11.5 / 3.5 | 5.5 | 1,880.7 | 232.3 / 0.0 | 578.9 | 11.4% | 84.5 | $40 (fines) |

Limestone calcination (`CaCO₃ → CaO + CO₂`) requires `0.888 kWh/kg CaO` at 298 K (`0.876` at 950 °C) and releases `0.7848 kg CO₂/kg CaO` as process emissions unless captured or substituted.

## 5. Reproduction

```bash
python3 projects/primary-iron/thermochemistry.py
```

All NIST assertions, Shomate piece checks, and elemental Fe mass closures (`0.00e+00 kg` error) pass.
