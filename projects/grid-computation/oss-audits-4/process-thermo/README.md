# OSS Audit — Process Thermodynamics & Hydraulics (`process-thermo`)

> **Local Audit Notice**
> - **Status**: AI-authored local technical audit (Wave 2.5, Batch 4). Pending owner review and authorization.
> - **External Actions**: **Zero** GitHub issues, PRs, comments, forks, reactions, `git commit`, or `git push` operations performed. All `gh` commands were strictly read-only.
> - **Epistemic Boundary**: Results are local code checks, standalone reproducers, and upstream-style unit tests in shallow clones. They are **not** independent expert reviews, maintainer endorsements, upstream adoption, or realized emissions reductions.
> - **Local PR Drafts**: Gitignored drafts are stored in `workspace/agy/oss-audits-4-drafts/process-thermo/pr_drafts/` (`4` clean markdown files; zero absolute machine paths, zero AI co-author trailers).

---

## 1. Audited Repositories & Upstream Policy

| Repository | Default Branch & Pinned SHA | Latest Commit Date | License | Policy / AI Submission Check |
| --- | --- | --- | --- | --- |
| `CalebBell/thermo` | `master` @ `2bb466e98439c2395a004e7095d07f9b97a5a0f0` | `2026-07-12` | MIT (`LICENSE.txt`) | No `CONTRIBUTING.md`, `AGENTS.md`, or AI ban. |
| `CalebBell/fluids` | `master` @ `7737f7051109d4de62cfccfc38af37a9214c3103` | `2026-11-16` | MIT (`LICENSE.txt`) | `CONTRIBUTING.md` links to `docs/developers.rst` ("Contributors are welcome! ... no full time developers"); no AI ban. |

---

## 2. Verified Bugs (`4` Unreported, `0` Duplicates)

| ID | Repo | File & Line | Root Cause | Measured Distortion (Unpatched → Patched) | Patch & `sha256sum` | Repro |
| --- | --- | --- | --- | --- | --- | --- |
| **`THERMO-01`** | `CalebBell/thermo` | `thermo/utils/t_dependent_property.py:4351-4355` | `stable_polynomial` (`HEOS_FIT` default `HeatCapacityLiquid`) evaluates shifted `int_T_coeffs` with `max\|c\|` up to `6.76e+17` in float64 via `horner_stable_log`, causing catastrophic cancellation in `calculate_integral_over_T` (`∫ Cp/T dT`). Fix guards `max_coeff <= 1e7` and falls through to existing `scipy.integrate.quad`. | **Liquid argon** `[89.0, 109.7] K`: `128.0` vs `9.644593538` (**`+1,227%` / `13.27×`**); `[90.0, 105.0] K`: `0.0` vs `7.050346312` (**`-100%`**). **Liquid CO** `[73.3, 93.9] K`: `8.0` vs `14.9872844` (**`-46.62%`**). **Liquid benzene** `[300.0, 380.0] K`: `32.0` vs `34.32072889` (**`-6.76%`**); `[300.0, 301.0] K`: `0.0` vs `0.4523236806` (**`-100%`**, `Chemical("benzene").Sm` flat at `2.000115` → `0.839008 → 1.291333`, `dS=0.452324`). **CH₄** `-2.68%`, **N₂** `+4.02%`, **NH₃** `+1.53%`, **H₂O** `rel=5.18e-6`. Patched: **`rel <= 1.12e-16`** across all 9 cases. | [`THERMO-01.patch`](patches/THERMO-01.patch)<br>`83afc50b53c82a69b48df1f1c276be00e044e08f7d3a2b995e72b90c60b488a5` | [`THERMO-01_repro.py`](repros/THERMO-01_repro.py) |
| **`THERMO-02`** | `CalebBell/thermo` | `thermo/flash/flash_utils.py:2812` | Duplicate `if max_bound is not None and max_bound is not None and not bracketed_low and not bracketed_high:` instead of `min_bound is not None and max_bound is not None` in `TPV_solve_HSGUA_1P`. | One-sided `min_bound=None, max_bound=2.0` (`iter_var="V"`) raises spurious **`NotBoundedError("Between phases")`** even though the lower side is unbounded and the root lies at `V=0.25`. Patched solves `V=0.25000000`. | [`THERMO-02.patch`](patches/THERMO-02.patch)<br>`0d43c7ba0e72f11707c5c2a84629d62ade79758be3b328e673f0ed2563bd03d6` | [`THERMO-02_repro.py`](repros/THERMO-02_repro.py) |
| **`FLUIDS-01`** | `CalebBell/fluids` | `fluids/open_flow.py:375-376` | `Q_weir_rectangular_full_SIA` uses `h1` instead of `h1**1.5` (dimensionally `m^2.5/s` instead of `m^3/s`) and adds `+ 0.5*(h1/(h1+h2))**2 * ...` instead of multiplying by `(1.0 + 0.5*(h1/(h1 + h2))**2)`. | Doctest `(h1=0.3, h2=0.4, b=2.0)`: **`1.187583` vs `0.653682 m³/s` (`+81.68%`)** vs `Rehbock=0.648686` / `Ackers=0.648962`. `(0.2, 1.0, 2.0)`: **`0.737688` vs `0.330958` (`+122.89%`)**. `(0.1, 0.5, 1.0)`: **`0.184739` vs `0.058790` (`+214.24%`)**. Patched matches `Rehbock`/`Ackers` to `<1%`. | [`FLUIDS-01.patch`](patches/FLUIDS-01.patch)<br>`c200f3289008b87f8b0eccc7a787a9a34de55e770d821b4c39e9476a7f0d506e` | [`FLUIDS-01_repro.py`](repros/FLUIDS-01_repro.py) |
| **`FLUIDS-02`** | `CalebBell/fluids` | `fluids/design_climate.py:188-295` | `heating_degree_days` and `cooling_degree_days` formulas, docstrings, doctests, and unit tests are completely swapped (`HDD` computes `max(T - T_base, 0)`, `CDD` computes `max(T_base - T, 0)`). Default `T_base` args (`291.4833 K`, `283.15 K`) left unchanged for minimal API diff. | At `T_base=18 °C`: **`CDD(-10 °C)` returns `28.0` vs `0.0`**; **`CDD(+35 °C)` returns `0.0` vs `17.0`**; **`HDD(-10 °C)` returns `0.0` vs `28.0`**; **`HDD(+35 °C)` returns `17.0` vs `0.0`**. Directly inverts building HVAC degree-day loads. | [`FLUIDS-02.patch`](patches/FLUIDS-02.patch)<br>`a50c203eccdd9b5782aff558703627547efc57eb414880ac1f70ec880a1fbc59` | [`FLUIDS-02_repro.py`](repros/FLUIDS-02_repro.py) |

*Note on `THERMO-01` upstream root cause & test updates*: `fluids.numerics.polynomial_utils.polyint_over_x_stable` produces the ill-conditioned shifted series when `|offset|` is large (`argon` degree-24 fit on `[83.81, 135.62] K` gives `offset=-4.235`, `max|terms_s|=6.76e+17`, `recomp=4,966,784.0` vs `9.6445935`). Because even exact rational coefficients cannot avoid `1.78e+17 * log(T)` cancellation in IEEE-754 float64 `horner_stable_log`, the clean minimal fix belongs in `thermo`'s `calculate_integral_over_T` via the existing `quad` fallback. Three upstream test expectations in `tests/test_heat_capacity.py` had locked in `2^-k`-quantized cancelled values (`25.966064453125 → 25.966069811638512`, `25.92645263671875 → 25.926445715110987`, `47.9072265625 → 47.906978386771044`) and are updated inside `THERMO-01.patch`. Well-conditioned `HeatCapacityGas` `HEOS_FIT` fits (`max|c| <= 429`) remain on the fast analytical path (`rel <= 1.27e-15`).

*Note on `FLUIDS-01` citation check*: `Q_weir_rectangular_full_SIA`'s own docstring flagged `"Example compares terribly with the Ackers expression - probable error in [2]_. DO NOT USE."` Fixing the exponent (`h1 → h1**1.5`) and multiplying by `(1.0 + 0.5*(h1/(h1 + h2))**2)` removes the dimensional error and aligns with `Ackers`/`Rehbock` within `<1%`.

---

## 3. Verification Matrix

- **Standalone reproducers**:
  - Unpatched: `THERMO-01` `EXIT=1`, `THERMO-02` `EXIT=1`, `FLUIDS-01` `EXIT=1`, `FLUIDS-02` `EXIT=1`.
  - Patched (stacked): `THERMO-01` `EXIT=0`, `THERMO-02` `EXIT=0`, `FLUIDS-01` `EXIT=0`, `FLUIDS-02` `EXIT=0`.
- **Patch hygiene**:
  - All `4` patches pass `git apply --check --whitespace=error` solo and in forward/reverse stack order (`thermo`: `THERMO-01` → `THERMO-02` and reverse; `fluids`: `FLUIDS-01` → `FLUIDS-02` and reverse); both shallow clones restored cleanly (`dirty=0`).
- **New/updated regression tests fail unpatched (`PYTHONDONTWRITEBYTECODE=1`)**:
  - `THERMO-01` (`test_HeatCapacityLiquid_HEOS_FIT_integral_over_T_conditioning`): `exit=1` (`128.0` vs `9.644594` on argon)
  - `THERMO-02` (`test_flash_utils_bounds.py`): `exit=1` (`NotBoundedError: Between phases`)
  - `FLUIDS-01` (`test_open_flow.py`): `exit=1`
  - `FLUIDS-02` (`test_design_climate.py`): `exit=1` (`2 failed, 3 passed, 4 deselected`)
- **Relevant upstream pytest suites on patched HEAD** (Python `3.14.3`, `numpy 2.4.4`, `scipy 1.17.1`, `chemicals 1.5.2`):
  - `thermo`: `pytest tests/test_heat_capacity.py tests/test_flash_utils_bounds.py tests/test_flashes.py -m "not slow and not online and not fuzz"` → **`62 passed, 4 skipped, 2 deselected, 5 warnings in 1.23s`**
  - `thermo`: `pytest tests/test_flash_pure.py -m "not slow and not online and not fuzz"` → **`47 passed, 1 failed, 4171 deselected, 1 warning in 1.14s`** (sole failure `test_flash_pure_json_creation` confirmed pre-existing on unpatched HEAD: `sqlite3.OperationalError: no such table: DDBST`)
  - `fluids`: `pytest tests/test_open_flow.py tests/test_design_climate.py -m "not slow and not online and not fuzz"` → **`6 passed, 4 deselected, 1 warning in 0.30s`**

---

## 4. Duplicate Search Log & Excluded / Already-Reported Leads

Read-only `gh issue list --state all` / `gh pr list --state all` searches executed against `CalebBell/thermo` and `CalebBell/fluids`:

- **`CalebBell/thermo` queries (`0` duplicates for `THERMO-01`, `THERMO-02`)**:
  - `HEOS_FIT` (issues: `#148`, `#159` unrelated; PRs: `[]`)
  - `int_T_coeffs`, `polyint_over_x_stable`, `horner_stable_log`, `integral_over_T`, `bracketed_low`, `max_bound`, `TPV_solve_HSGUA_1P` (all `[]` issues and `[]` PRs)
- **`CalebBell/fluids` queries (`0` duplicates for `FLUIDS-01`, `FLUIDS-02`)**:
  - `Q_weir_rectangular`, `Q_weir_rectangular_full_SIA`, `degree_days`, `cooling_degree_days`, `heating_degree_days`, `Rao_Kumar`, `Alshul`, `Wood_1966`, `bend_rounded` (all `[]` issues and `[]` PRs)
  - `size_tee`, `agitator_time_homogeneous`, `SIA weir`, `1/33`, `Np` → returned **open PR `#116`** (*"Fix VDI noise units, SIA weir, mixing, circle segment, control valve, Mandhane, Oliphant, and ASTM E11"*).

### Excluded Already-Reported / Secondary Observations (Do Not Duplicate)
- **Covered by `CalebBell/fluids` open PR `#116`** (inspected & skipped): `open_flow.py:Q_weir_rectangular_SIA` (`h = h1 + h2` instead of `h1`), `mixing.py:size_tee` (`1/33.` instead of `1.33`), `mixing.py:agitator_time_homogeneous` (spurious `* g` in dimensionless `Np`), `safety_valve.py` VDI flare noise units, `two_phase.py:Mandhane_Gregory_Aziz_regime`, `geometry.py:circle_segment_h_from_A`, `control_valve.py`, `packed_bed.py:Guo_Sun`, `jet_pump.py:nozzle_retracted`, `compressible.py:Oliphant`, `drag.py`, `ASTM_E11_sieves`.
- **Covered by `CalebBell/fluids` open issue `#111` (PRs `#112`, `#113`)**: `diffuser_conical_staged`, `contraction_round`, and question on `diffuser_pipe_reducer (1 - beta)` vs `(1 - beta**4)`. Also open: `#100`/`#109` (`SA_guppy_head`), `#101`/`#102` (`Beggs_Brill`).
- **Covered by `CalebBell/thermo` open issues/PRs**: `#194`/`#195` (`VDWMIX` `kij`), `#190`/`#191` (non-finite `Chemical`), `#196` (Mod. UNIFAC Dortmund `a(42,18)`), `#200` (heat-capacity extrapolation bounds).
- **Secondary unpatched observations recorded for completeness**:
  - `thermo/flash/flash_utils.py:2762`: outer guard `fixed_var in ("T",)` makes the inner `(fixed_var == "P" and iter_var == "T")` clause unreachable; line `2825` compares `transitions[0]` (`Pa`) against `max_bound` (`m^3/mol`) when `iter_var == "V"`. Left out of `THERMO-02.patch` to keep it strictly minimal.
  - `CO2` (`124-38-9`) `ZABRANSKY_SPLINE_C_4`: returns negative `CpL` (`-878.58 J/(mol·K)` at `301 K`) inside its stated `(300.0, 303.4) K` range due to upstream `chemicals` polynomial coefficients (`a1=-30691700, a2=30699800, a3=-10236100, a4=1137670`).
  - `fluids/friction.py:Rao_Kumar_2007`: returns `0.011978` vs Colebrook `0.018514` (`-35.3%`) at `(1e5, 1e-4)` and raises `ZeroDivisionError` at `eD=0.0`; docstring explicitly notes it is an experimental fit and `test_friction.py:137` locks `0.01197759334600925` — left unchanged.

### Clean Checks (No Bugs Found)
- `thermo`: `NRTL`, `UNIQUAC`, `Wilson`, `RegularSolution` (Gibbs-Duhem, partial molar `d(n GE)/dn_i`, `SE`, `HE`, `CpE`, `dgammas_dT`, `d2GE_dT2`, `dgammas_dns`); core `GCEOS` subclasses (`da_alpha_dT`, `d2a_alpha_dT2`, `G=H-TS`, `Cp_dep`, `dS/dT`); `10` `EOS_MIX` classes (excluding `#194` `VDWMIX`); `IdealGas` (`Cp`, `dH/dT`, `T dS/dT`); `HeatCapacityGas` `HEOS_FIT` (`max|c| <= 429`).
- `fluids`: `geometry.TANK` (`dV/dh == A`, `h_from_V` roundtrip, `SA_max`, excluding `#100`); `compressible` (`Panhandle_A/B`, `Weymouth`, `Spitzglass_high/low`, `Oliphant`, `Fritzsche`, `IGT`, `Muller`, `isentropic_work_compression`, `polytropic_exponent`); `flow_meter.differential_pressure_meter_solver` (9 meter types, `P2`/`D2` roundtrip errors `<= 2.5e-9`); `core.py` (`K_from_f`/`f_from_K`/`K_from_L_equiv`); `open_flow` (`V_Manning`, `V_Chezy`, `C_Chezy_to_n_Manning`); `safety_valve` (`API520_A_g` continuity, `API520_A_steam`, `API520_SH`, `API520_Kv`); `packed_tower.Stichlmair_dry`/`Stichlmair_wet`.
