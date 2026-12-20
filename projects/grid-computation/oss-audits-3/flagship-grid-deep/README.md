# Flagship Grid Deep Audit (Wave 4 — `flagship-grid-deep`)

> **Epistemic Status**: AI-authored local code audit verified in local virtualenvs against pinned `--depth 1` clones. **Zero external GitHub actions** (no issues, PRs, comments, forks, or reactions) were performed; local PR drafts remain gitignored under `workspace/agy/oss_3/flagship-grid-deep/pr_drafts/` pending explicit owner authorization. None of these findings represent maintainer reproductions, independent expert review, merged fixes, or realized emissions reductions.

## Audited Repositories & Environment

| Repository | Branch & Pinned SHA | Pushed At (UTC) | License | Stars / Open Issues+PRs | Clone Size |
|---|---|---|---|---|---|
| `PyPSA/pypsa-eur` | `master @ 60e4bbcbe3c569391448b78fe240b9b297646497` | `2026-12-18T18:33:37Z` | MIT on scripts (GitHub SPDX `null`; `REUSE.toml` marks data/docs `CC-BY-4.0`/`CC0-1.0`/`CC-BY-SA-4.0`) | 654 / 198 | 88M |
| `PyPSA/PyPSA` | `master @ fe3ff3d7bc567b4c51e6bc747ed79d5b928a6492` | `2026-12-18T18:43:12Z` | MIT | 2,295 / 205 | 35M |
| `e2nIEE/pandapower` | `develop @ 9860f086ccfa9b3a578b78c5c6a536e832fa183` | `2026-12-18T13:18:33Z` | BSD-3-Clause (`LICENSE`; GitHub SPDX `NOASSERTION`) | 1,353 / 174 | 147M |

- **Scratch footprint**: `/tmp/rgw_oss_3/flagship-grid-deep/` = `823M` total (`venv` = `553M`; 3 clones = `270M`; all clones restored `dirty=0`).
- **Python / core packages**: Python `3.12.16`, `pandas==3.0.6`, `numpy==2.5.5`, `highspy==1.16.1`, `linopy==0.10.1`, `geopandas==1.2.1`, `shapely==2.2.0`, `pyogrio==0.13.0`, `matplotlib==3.11.2`, `pytest==9.2.0`, editable `--no-deps` `PyPSA` and `pandapower 4.0.0`.
- **Lean-venv stubs / flags**:
  - `PyPSA`: optional plotting/IO packages (`plotly`, `pydeck`, `folium`, `cartopy`, `seaborn`, `netCDF4`, `tables`, `pypsa_data`) were stubbed in-process; `tsam` is omitted for `pypsa-eur`.
  - `pandapower`: `pyproject.toml` passes `--timeout=60` and `test/conftest.py:32` reads `timeout` (not installed), so pytest runs with `--noconftest -o addopts=""`.
  - `pypsa-eur`: `test/conftest.py:12` imports `pypsa` (which requires `plotly`), so standalone script tests run with `--noconftest`.

## Upstream AI & Contribution Policies (Verbatim)

- **`PyPSA/pypsa-eur`** (`doc/contributing.md:65-87`) — **STRICT**:
  > *"Fully automated agentic submissions are not appropriate! Issues or pull requests generated end-to-end by automated tools, without meaningful human review or intent, are not appropriate and will be closed without review."*
  >
  > *"We will close AI-based contributions without further review and mark AI-generated comments as spam. Repeated violations may result in a temporary or permanent ban of accounts from contributing to the project."*
  - Also requires PR/issue text written by the human contributor, simple code, focused PRs, and a `doc/release_notes.md` bullet (`Bugfix: ... [rule_name][]`) before submission.
- **`PyPSA/PyPSA`** (Open PR [`#2287`](https://github.com/PyPSA/PyPSA/pull/2287) — *"stricter AI contribution rules"*, author `fneum`) — **STRICT**:
  > *"Agentic automated submissions and comments are getting out of hand. They are often of low quality. We need stricter AI contribution rules alongside the vouching system proposed in #2186"*
- **`e2nIEE/pandapower`** (`CONTRIBUTING.md`) — no explicit AI-submission ban (`grep` found zero mentions of AI/LLM/agentic/copilot/claude/chatgpt/generative). Requires PRs targeting `develop`, changelog entry under `[upcoming release]`, Google-style docstrings, and pytest coverage.

## Confirmed Unreported Bugs (6/6)

| ID | Repo & Location | Root Cause | Quantified Impact (Unpatched -> Patched) | Patch & Repro |
|---|---|---|---|---|
| `PYPSAEUR-01` | `PyPSA/pypsa-eur` `scripts/time_aggregation.py:87` | In `averaging` mode with `drop_leap_day=True`, assigns `snapshot_weightings.loc[march_first] = leap_weights` instead of `+=` (cf. `PyPSA/pypsa/clustering/temporal.py:226`). | Leap year 2020 total (expected `8784.0 h`): `1h` `8783.0` (`-1.0 h`), `3h` `8781.0` (`-3.0 h`), `6h` `8778.0` (`-6.0 h`), `24h` `8760.0` (`-24.0 h`); March 1 stuck at `24.0` -> patched `8784.0` across all 4 (`25, 27, 30, 48`). | [PYPSAEUR-01.patch](patches/PYPSAEUR-01.patch), [PYPSAEUR-01_repro.py](repros/PYPSAEUR-01_repro.py) |
| `PYPSAEUR-02` | `PyPSA/pypsa-eur` `scripts/build_co2_sequestration_potentials.py:108,117,127` | `create_capacity_map_storage` calls `.add(df["STORE_CAP_HCDAUGHTER"])` without `fill_value=0`; any `NaN` in `STORE_CAP_HCDAUGHTER` turns valid aquifer capacities into `NaN`, then `.fillna(0)` / lower tier silently wipes them. | 4-row fixture (`U1..U4`): conservative `[0.0, 0.0, 60.0, 0.0]` vs `[100.0, 120.0, 60.0, 0.0]` (`-220.0 Mt`); neutral `-310.0 Mt`; optimistic `-420.0 Mt` -> patched `0.0 Mt` error across all 3 tiers. | [PYPSAEUR-02.patch](patches/PYPSAEUR-02.patch), [PYPSAEUR-02_repro.py](repros/PYPSAEUR-02_repro.py) |
| `PYPSA-04` | `PyPSA/PyPSA` `pypsa/optimization/constraints.py:1255-1289` | Introduced by merged PR [`#1553`](https://github.com/PyPSA/PyPSA/pull/1553). `define_ramp_limit_constraints` applies `SU * (u - u_prev)` in `ramp_limit_up` and `-SD * (u_prev - u)` in `ramp_limit_down`, creating spurious output floors `(SU - RU) * p_nom` on start-up and `(SD - RD) * p_nom` before shut-down for fixed and modular committables (`Generator`, `Link`, `Process`). | `fixed_startup_floor`: `50,000.0` vs `500.0` (`100.00x`); `modular_startup_floor`: `50,000.0` vs `500.0` (`100.00x`); `fixed_shutdown_penalty` (`load=[20, 10, 0]`): `30,000.0` vs `300.0` (`100.00x`) -> patched exact `1.00x` optima (`500.0`, `500.0`, `300.0`). | [PYPSA-04.patch](patches/PYPSA-04.patch), [PYPSA-04_repro.py](repros/PYPSA-04_repro.py) |
| `PP-04` | `e2nIEE/pandapower` `pandapower/pf/run_dc_pf.py:148-150` | P-mode VSC assignment writes `(-vsc)[..., VSC_VALUE_DC]` (in p.u. on `baseMVA`) into `vsc[:, VSC_P]` without `* baseMVA` (unlike line 146). | Setpoint `10.0 MW` (`dc_line=+10.00 MW`): `sn_mva=1.0 -> -10.00` (`0.0%`), `sn_mva=10.0 -> -1.00` (`-90.0%`), `sn_mva=100.0 -> -0.10` (`-99.0%`) -> patched `-10.00 MW` (`+10.00 MW` DC) across all `sn_mva`. | [PP-04.patch](patches/PP-04.patch), [PP-04_repro.py](repros/PP-04_repro.py) |
| `PP-05` | `e2nIEE/pandapower` `pandapower/control/controller/station_control.py:1100,1112` | `DroopControl._droop_control_step`: line 1100 has double negative `q_set_mvar_bsc - (ub_voltage - vm_pu) * q_droop_mvar` (positive feedback during overvoltage); line 1112 uses `self.q_set_mvar` (`None`) + `(self.q_set_mvar_bsc - self.vm_pu) * q_droop_mvar` (`TypeError` + Mvar minus p.u.). | Deadband `vm=1.04` (`ub=1.02, q_droop=100`): `+2.00 Mvar` vs expected `-2.00 Mvar`; no-deadband `vm=1.04`: `TypeError: unsupported operand type(s) for +: 'NoneType' and 'float'` -> patched `-2.00 Mvar` and `-4.00 Mvar`. | [PP-05.patch](patches/PP-05.patch), [PP-05_repro.py](repros/PP-05_repro.py) |
| `PP-06` | `e2nIEE/pandapower` `pandapower/control/controller/pq_control.py:227` | `PQController.limit_to_inverter_sizing` uses `np.min((q_mvar * self.sign, max_q_mvar * self.sign))`, collapsing arrays/Series to a scalar, flipping sign and choosing max magnitude for `sgen` (`sign=-1`), and failing to clamp negative `q_mvar` for `load` (`sign=+1`). | `sgen` (`p=[8,6], q=[8,9], sn=[10,10]`): `np.float64(-9.0)` vs `[6.0, 8.0]`; `load` (`p=[8,6], q=[8,-9], sn=[10,10]`): `np.float64(-9.0)` vs `[6.0, -8.0]` -> patched elementwise `Series` `[6.0, 8.0]` and `[6.0, -8.0]`. | [PP-06.patch](patches/PP-06.patch), [PP-06_repro.py](repros/PP-06_repro.py) |

### Batch 1 Non-Overlap Check

None of the 6 findings overlap Batch 1:
- `PyPSA`: Batch 1 covered `PYPSA-01` (`opex()`), `PYPSA-02` (`cycles_max`), `PYPSA-03` (`transmission_losses` post-processing). Wave 4 covers `PYPSA-04` (`define_ramp_limit_constraints`).
- `pandapower`: Batch 1 covered `PP-01` (`_check_gen_vm_limits`), `PP-02` (`runpp_3ph` `ext_grid`), `PP-03` (`_get_trafo_results_3ph`). Wave 4 covers `PP-04` (`run_dc_pf.py`), `PP-05` (`station_control.py`), `PP-06` (`pq_control.py`).
- `pypsa-eur`: newly audited in Wave 4.

## Patch Design & Verification Summary

All 6 `.patch` files are strictly disjoint per repository (zero overlapping files) and passed `git apply --check --whitespace=error` both individually and sequentially on clean clones.

| Bug / Repo | Standalone Repro (unpatched -> patched) | Regression Test (unpatched -> patched) | Upstream Suite Check (patched) |
|---|---|---|---|
| `PYPSAEUR-01`, `PYPSAEUR-02` (`pypsa-eur`) | `EXIT=1 -> EXIT=0` (both) | `5 failed in 0.40s -> 5 passed in 0.46s` (`--noconftest`) | `test/test_time_aggregation.py` + `test/test_build_co2_sequestration_potentials.py`: `5 passed in 0.46s` (note: `conftest.py` requires `plotly`) |
| `PYPSA-04` (`PyPSA`) | `EXIT=1 -> EXIT=0` (`100.00x -> 1.00x` all 3 cases) | `3 failed, 77 deselected in 1.07s -> 43 passed, 123 deselected in 27.02s` | Baseline `test_lopf_unit_commitment.py` + `test_lopf_modularity.py`: `77 passed in 26.72s`. Patched 7-file run (`unit_commitment`, `modularity`, `rolling_horizon`, `committable_extendable`, `modular_cost`, `process`, `consistency_check`): `441 passed` (only 6 `netCDF4`-stubbed `scigrid_de`/`ac_dc_meshed` example tests failed/errored on missing `netCDF4`, plus 2 test-authoring fixes subsequently passed in `43 passed, 123 deselected in 27.02s`). |
| `PP-04`, `PP-05`, `PP-06` (`pandapower`) | `EXIT=1 -> EXIT=0` (all 3) | `PP-04`: `2 failed, 1 passed`; `PP-05`: `1 failed`; `PP-06`: `1 failed` -> all pass | Baseline `test_rundcpp.py` + `test_stactrl.py`: `79 passed, 38 warnings in 7.45s`. Patched `test_rundcpp.py` + `test_stactrl.py` + `test_pq_control.py`: `84 passed, 53 warnings in 10.85s` (zero regressions). |

**`PYPSA-04` implementation details**:
- Fixed non-modular committable units (`is_com_bin = is_com_fix & ~is_com_mod`) use Carrión & Arroyo (2006) with `m_dn = (-min_pu).clip(min=0)` (and `m_dn_init` guarding negative `p_init`) so bidirectional `Link`s (`p_min_pu < 0`) stay feasible on shut-down.
- Modular committable units (`is_com_mod`, `not n._linearized_uc`, when `SU > RU` or `SD > RD`) introduce exact net-transition variables (`s_up - s_dn == u - u_prev`) bounded with binary `s_dir` (`<= M * s_dir` and `<= M * (1 - s_dir)`) to prevent simultaneous inflation when `start_up_cost = shut_down_cost = 0`.
- Preserves existing constraint names `f"{c.name}-{attr}-ramp_limit_up"` and `f"{c.name}-{attr}-ramp_limit_down"`.
- In `test_lopf_rolling_horizon.py`, switching to Carrión & Arroyo (2006) exposes a `5.00e-8 MW` HiGHS integer-feasibility leakage on `coal` (`SU=1.0, RU=0.1`) against `assert_ramp_limits_respected(n)` (`tol=0.0`). Setting `solver_options={"mip_feasibility_tolerance": 1e-9}` scales that leakage down `1000x` to `5.00e-11 MW`. `PYPSA-04.patch` updates `assert_ramp_limits_respected(n, tol=1e-6)` on lines 61, 77, and 95 (still tighter than `test_lopf_unit_commitment.py:1240`'s `1e-5`).

## Read-Only GitHub Deduplication Log

All queries executed read-only via `gh issue list --repo <r> --state all --limit 50 --search "<q>"` and `gh pr list ...`:

| Bug ID | Repo | Query | Issues | PRs | Inspected Matches |
|---|---|---|---|---|---|
| `PYPSAEUR-01` | `PyPSA/pypsa-eur` | `time_aggregation` | 4 | 1 | `#78` [OPEN], `#1138`/`#1277`/`#1824` [CLOSED], PR `#1307` [MERGED] — unrelated |
| `PYPSAEUR-01` | `PyPSA/pypsa-eur` | `leap_day` | 0 | 0 | Clean |
| `PYPSAEUR-01` | `PyPSA/pypsa-eur` | `march_first` | 0 | 0 | Clean |
| `PYPSAEUR-01` | `PyPSA/pypsa-eur` | `drop_leap_day` | 4 | 2 | `#1761`/`#1907`/`#1928`/`#2187` [CLOSED], PR `#1875` [MERGED] (`Temporal industry load`), PR `#2168` [CLOSED] (`Avoid network loads`) — unrelated |
| `PYPSAEUR-02` | `PyPSA/pypsa-eur` | `STORE_CAP_HCDAUGHTER` | 0 | 0 | Clean |
| `PYPSAEUR-02` | `PyPSA/pypsa-eur` | `HCDAUGHTER` | 0 | 0 | Clean |
| `PYPSAEUR-02` | `PyPSA/pypsa-eur` | `create_capacity_map_storage` | 2 | 1 | `#2117` [OPEN] (domain question on whether daughter units double-count traps — **distinct** from pandas `NaN`-propagation bug, though both affect lines 108/117/127), `#1799` [CLOSED], PR `#1814` [CLOSED] |
| `PYPSAEUR-02` | `PyPSA/pypsa-eur` | `build_co2_sequestration_potentials` | 1 | 1 | `#1799` [CLOSED], PR `#1606` [MERGED] (`Add rule to process raw CO2Stop data`) |
| `PYPSA-04` | `PyPSA/PyPSA` | `ramp_limit_start_up` | 15 | 13 | None report `SU > RU` / `SD > RD` output-floor defect |
| `PYPSA-04` | `PyPSA/PyPSA` | `ramp_limit_shut_down` | 11 | 13 | Same set; checked `#2086`/`#2251`, `#1985`/`#2010`/`#2018`, `#2182` |
| `PYPSA-04` | `PyPSA/PyPSA` | `define_ramp_limit_constraints` | 10 | 13 | Inspected `#1995` [OPEN], `#2086`/`#2251`, `#2078`/`#2079`, `#1943`/`#1972`, `#1985`/`#2010`/`#2018`, `#2182` [OPEN], `#1681`, `#1689`/`#1746`, `#1677`, `#1494`, `#1428`, `#1517`, `#1541`, `#1137`/`#1157`, `#360`/`#314` — distinct |
| `PYPSA-04` | `PyPSA/PyPSA` | `1553` | 1 | 4 | PR `#1553` [MERGED] (`2026-02-12`) introduced the bug |
| `PP-04` | `e2nIEE/pandapower` | `VSC_VALUE_DC` | 0 | 1 | PR `#3241` [MERGED] (`2026-11-11`, bipolar VSC upgrade) |
| `PP-04` | `e2nIEE/pandapower` | `rundcpp vsc` | 1 | 1 | `#3105` [CLOSED], PR `#3175` [MERGED] (`2026-10-05`, `load_dc` unit conversions — see regression note below) |
| `PP-04` | `e2nIEE/pandapower` | `run_dc_pf baseMVA` | 0 | 1 | PR `#3175` [MERGED] |
| `PP-04` | `e2nIEE/pandapower` | `res_vsc rundcpp` | 0 | 0 | Clean |
| `PP-05` | `e2nIEE/pandapower` | `DroopControl` | 0 | 1 | PR `#3074` [OPEN] (unrelated OpenDSS RegControl) |
| `PP-05` | `e2nIEE/pandapower` | `q_set_mvar_bsc` / `ub_voltage` / `_droop_control_step` | 0 | 0 | Clean |
| `PP-06` | `e2nIEE/pandapower` | `limit_to_inverter_sizing` / `pq_control` | 0 | 0 | Clean |
| `PP-06` | `e2nIEE/pandapower` | `PQController` | 0 | 1 | PR `#3275` [MERGED] (unrelated `ConstControl` missing indices) |

## Rejected, Duplicate & False Leads

- **`pandapower/shortcircuit/currents.py:266`** (`f = 50` hardcoded on 60 Hz): **DUPLICATE** of open issue [`#3337`](https://github.com/e2nIEE/pandapower/issues/3337) and open PR [`#3389`](https://github.com/e2nIEE/pandapower/pull/3389). Dropped.
- **`pandapower/shortcircuit/ppc_conversion.py:128-129, 148-149`** (`async_doubly_fed`/`async` overwriting `GS`/`BS`): **DUPLICATE** of `#3337` and PR `#3244`. Dropped.
- **`pandapower/shortcircuit/currents.py:372, 539`** (`ITH_T` using `baseI[fb]`): **DUPLICATE** of open issue [`#3369`](https://github.com/e2nIEE/pandapower/issues/3369). Dropped.
- **`pandapower/estimation/results.py:52-73`** (`in_service` ignored & duplicate bus `+=` drop): **DUPLICATE** of open PR [`#3392`](https://github.com/e2nIEE/pandapower/pull/3392). Dropped.
- **`PyPSA/PyPSA` `pypsa/network/power_flow.py:1764`** (`if all(bus_generators_p_nom) == 0:` raises `AttributeError`): **ALREADY DISCLOSED** in merged PR [`#2249`](https://github.com/PyPSA/PyPSA/pull/2249) (`2026-12-11`). Excluded from main roster.
- **`PyPSA/PyPSA` `pypsa/optimization/global_constraints.py:239`** (`NaN` bus): **FALSE LEAD** (default `bus` is `""`, falsy). Dropped.
- **`PyPSA/PyPSA` `pypsa/optimization/global_constraints.py:684`** (`operational_limit` multi-invest): **FALSE LEAD** (`multi_investment_periods=True` properly filters `g_new`). Dropped.
- **`pandapower` `case14` SE `0.032 pu` error**: **TEST-INPUT ARTIFACT** (`pandapower/estimation/util.py:210` documents subtracting shunt from bus `q` measurement prior to SE). Dropped.

## Additional Observations (Not Claimed as New Patches)

1. **`e2nIEE/pandapower` PR `#3175` regression on `develop @ 9860f08`**: Merged PR [`#3175`](https://github.com/e2nIEE/pandapower/pull/3175) (`2026-10-05`, fixing `#3105`) is missing on `develop`: `pandapower/pf/run_dc_pf.py:108` still has `-bus_dc[:, DC_PD]` (omits `/ baseMVA`) and lines `156-157` still copy `DC_PF`/`DC_PT` without `/ baseMVA` (likely overwritten by PR [`#3241`](https://github.com/e2nIEE/pandapower/pull/3241), merged `2026-11-11`). Kept out of `PP-04.patch` to keep `PP-04` minimal and distinct.
2. **`e2nIEE/pandapower` `pandapower/control/controller/pq_control.py:230-233`**: When any single element has `p_mw > sn_mva` (`np.isnan(max_q_mvar).any()`), lines 231-232 overwrite `q_mvar = 0` and `p_mw = converter_sizing_pu * sn_mva` across *all* controlled elements. Kept out of `PP-06.patch`.
3. **`e2nIEE/pandapower` `pandapower/control/controller/station_control.py:436-438`**: `input_sign * np.asarray(input_values)` shape mismatch when an input element is out of service (not patched).
4. **`PyPSA/pypsa-eur` `scripts/build_co2_sequestration_potentials.py`**: Domain methodology question on adding vs subtracting `STORE_CAP_HCDAUGHTER` is tracked in open issue `#2117`.
5. **`PyPSA/pypsa-eur` `scripts/build_biomass_potentials.py:66-71`** & **`scripts/build_retro_cost.py:931`**: Noted during audit (allocation column scope and `gamma == 1.0` removable singularity); unpatched/outside scope.
6. **`PyPSA/pypsa-eur` `scripts/build_cop_profiles/central_heating_cop_approximator.py`**: Jensen (2018) sign checked clean.

## Local Reproduction Commands

```bash
PY=/tmp/rgw_oss_3/flagship-grid-deep/venv/bin/python
REPROS="projects/grid-computation/oss-audits-3/flagship-grid-deep/repros"
PATCHES="projects/grid-computation/oss-audits-3/flagship-grid-deep/patches"

# Unpatched repros (all exit 1):
for id in PYPSAEUR-01 PYPSAEUR-02 PYPSA-04 PP-04 PP-05 PP-06; do
  "$PY" "$REPROS/${id}_repro.py"
done

# Apply checks on clean clones:
git -C /tmp/rgw_oss_3/flagship-grid-deep/pypsa-eur apply --check --whitespace=error "$PATCHES/PYPSAEUR-01.patch" "$PATCHES/PYPSAEUR-02.patch"
git -C /tmp/rgw_oss_3/flagship-grid-deep/PyPSA apply --check --whitespace=error "$PATCHES/PYPSA-04.patch"
git -C /tmp/rgw_oss_3/flagship-grid-deep/pandapower apply --check --whitespace=error "$PATCHES/PP-04.patch" "$PATCHES/PP-05.patch" "$PATCHES/PP-06.patch"
```
