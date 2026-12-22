# Owner Triage Pack — Top 25 Permissive-Repo Bugs (Batches 1–3)

> **Read [TRIAGE_REVIEW.md](TRIAGE_REVIEW.md) first (22 December 2026).** It rechecked all 37 entries, withdrew one, put seven on hold and changed the order. Entries marked "Corrected" or "Hold" below were edited to match. The benchmark figures elsewhere in this pack are the original ones and often describe worst cases.

> **Status & Safety Notice**
> - **Scope**: Top **25** highest-impact, lowest-friction, permissive-license bugs selected from Batches 1–3 (**205** unique bugs across **55** repos; `206` patch files minus duplicate `DEM-01 == DEMAND-01`).
> - **Verification & Attribution Boundary**: All bug findings, reproducers, patches, and benchmark numbers are **AI-authored local technical audits** verified in isolated local clones and synthetic/bundled benchmarks. They are **not** independent expert reviews, upstream maintainer endorsements, merged fixes, or realized emissions reductions.
> - **Zero External Actions**: Zero GitHub issues, PRs, comments, forks, pushes, or `git commit` operations have been performed. Every PR title and 2-sentence summary below is stripped clean for human review (`0` AI co-author trailers, `0` machine-local paths). Do not submit anything without owner review, fresh duplicate check, and upstream-policy compliance.
> - **Repro Command Prerequisite**: All one-line repro commands are relative to the repository root and assume the target library (at its pinned SHA) and its test dependencies are installed in the active `python3` environment. No machine-local absolute paths are embedded here.
> - **Source Records**: [`POLICY_COMPLIANCE.md`](POLICY_COMPLIANCE.md), [`FRESHNESS_AND_DEDUP.md`](FRESHNESS_AND_DEDUP.md), [`IMPACT_BENCHMARKS.md`](IMPACT_BENCHMARKS.md), [`IMPACT_BENCHMARKS_2.md`](IMPACT_BENCHMARKS_2.md), and [`IMPACT_BENCHMARKS_3.md`](IMPACT_BENCHMARKS_3.md).

---

## Quick Index (25 Permissive Bugs, 19 Repositories)

> **Release check, 21 December 2026.** 21 of the 22 cases not already checked reproduce on the current PyPI release; PP-08, FLORIS-01 and FLORIS-02 were checked earlier. PP-09 does not reproduce: pandapower 3.5.6 already ships the fix, so report it as a `develop` regression. The HOPP-01 script's first assertion ran on the wrong state; it was corrected on 21 December 2026. Applied to the releases (three by hand-ported equivalent edits), all 21 fixes make their repros pass. See [`TOP25_RELEASE_CHECK.md`](TOP25_RELEASE_CHECK.md).

| # | ID | Repo | Target Branch (Pinned SHA) | License | Policy / Template Gate | Benchmarked Impact Headline |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | `OSCM-01` | `openscm/openscm-units` | `main` (`c183647b`) | BSD-3-Clause | Changelog + `ruff`/`mypy` + 90% cov | `236 / 1,144` (`20.63%`) IPCC GWP cells silently convert to `NaN` CO₂e |
| 2 | `PVDEG-01` | `NatLabRockies/PVDegradationTools` | `main` (`3e77ab77`) | BSD-3-Clause | None noted | Arrhenius °C-vs-K: Munich `inf`, Phoenix `2.27e37×`, Singapore `3.79e51×`, positive-only `5.11e34×` |
| 3 | `HOPP-01` | `NatLabRockies/HOPP` | `main` (`7d1905ea`) | BSD-3-Clause | None noted | **Hold.** `7,015 / 8,760` (`80.08%`) infeasible battery steps; `13,996.94 MWh` drift; `2.94×`/`3.33×` ghost throughput |
| 4 | `DEMAND-02` | `oemof/oemof-demand` | `dev` (`fc05e6f2`) | MIT | Target `dev`, run `tox`, `CHANGELOG.rst`/`AUTHORS.rst` on merge | 15-min German `EFH`/`GHD` heat demand: max daily err `66.29%`/`55.45%`, winter MAE `4.49%`/`4.99%` → `0.11%`/`0.13%` |
| 5 | `OEMOF-03` | `oemof/oemof-solph` | `dev` (`cb22cd57`) | MIT (REUSE) | Target `dev` | TSAM inter-period loss: obj `+110.88%`, storage `-49.03%`, `2,431 tCO₂` proxy gas vs `0.0` |
| 6 | `OEMOF-07` | `oemof/oemof-solph` | `dev` (`cb22cd57`) | MIT (REUSE) | Target `dev` | TSAM `generic_integral_limit`/`emission_limit` omits `tsam_weighting`: `120.00` vs `40.00` cap (`3.00×` breach) |
| 7 | `OEMOF-08` | `oemof/oemof-solph` | `dev` (`cb22cd57`) | MIT (REUSE) | Target `dev` | 4 inter-period level rules index occurrence `i` vs cluster `k`: `IndexError` or wrong cluster (`0.98` vs `0.80`) |
| 8 | `RDTOOLS-04` | `NatLabRockies/rdtools` | `master` (`b5eb6e2d`) | MIT | None noted | **Hold.** `aggregation_insol` keeps `NaN`-row insolation: `-30.29%` at `30%` dropout; 5-yr trend `-3.417` vs `-0.500%/yr` |
| 9 | `RDTOOLS-05` | `NatLabRockies/rdtools` | `master` (`b5eb6e2d`) | MIT | None noted (experimental module) | `CODSAnalysis` `small_soiling_signal=True` omits `* 100`: `0.006987%` vs `0.698715%` (`100.0×` understated) |
| 10 | `TESPY-03` | `oemof/tespy` | `dev` (`3583c054`) | MIT | Target `dev`, `docs/whats_new/*` | `10 MW_fuel` CHP Second-Law err `+13,078.04 W/K` → `-1.82e-12 W/K`; `E_D +81.4%`; `η_ex 16.46%` vs `53.95%` |
| 11 | `CALLIOPE-05` | `calliope-project/calliope` | `main` (`79d9578b`) | Apache-2.0 | None noted | `total_curtailment` omits `timestep_weights`: `14.47%` vs `19.07%` (`-4.60 pp`, `-886.2 GWh/yr` hidden) |
| 12 | `FOXES-02` | `FraunhoferIWES/foxes` | `main` (`9ac3092d`) | MIT | AI-friendly `AGENTS.md`/`CLAUDE.md` | Missing `2` before `beta` in B&P 2016: `400 MW` AEP `-16.93 GWh/yr` (`-0.98%`) at `TI=0.06`, `-32.26` at `0.04` |
| 13 | `FINE-03` | `FZJ-IEK3-VSA/FINE` | `develop` (`a383de9c`) | MIT | Target `develop` | Cyclic `upTimeMin`/`downTimeMin` wrap: `+55.56%` cost (`N=24 h`), `+8.36%` (`168 h`), `+1.97%` (`720 h`) |
| 14 | `PP-05` | `e2nIEE/pandapower` | `develop` (`9860f086`) | BSD-3-Clause | Target `develop`, `CHANGELOG.rst`, Google docstrings | `DroopControl` double-negative positive feedback (`+2.00` vs `-2.00 Mvar`) + no-deadband `TypeError` |
| 15 | `PP-08` | `e2nIEE/pandapower` | `develop` (`9860f086`) | BSD-3-Clause | Target `develop`, `CHANGELOG.rst`, Google docstrings | `ward_generation.py` divides p.u. Schur admittance by `vm_pu**2` (`0.916778 MW / 3.615950 Mvar` error) |
| 16 | `PP-09` | `e2nIEE/pandapower` | `develop` (`9860f086`) | BSD-3-Clause | Target `develop`, `CHANGELOG.rst` (restores `#3175`) | Missing `baseMVA`: `rundcpp` `100.0×` power / `10,000.0×` current; `runpp` `100.1×` power / `10,000×` loss |
| 17 | `PANDAPIPES-03` | `e2nIEE/pandapipes` | `develop` (`d0804a3f`) | BSD-3-Clause | Target `develop` | `Pipe.get_internal_results` indexes `node_pit` with branch IDs (`8.20%` err; `IndexError` on 5-pipe mesh) |
| 18 | `OPENOA-03` | `NatLabRockies/OpenOA` | `develop` (`cf17ad9e`) | BSD-3-Clause | Target `develop` | Drops valid `1.0 m/s` wind readings: integer `1 m/s` SCADA `mean u_ref +2.920%` vs `+0.393%`, CF `+2.863 pp` |
| 19 | `CYDETS-01` | `oemof/cydets` | `master` (`60241a29`) | MIT | None noted | `soc_find_start`: `24 h` slice EFC `-42.59%`, fatigue `-72.80%` (full-year `8,760 h`: `-0.037%` / `-0.016%`) |
| 20 | `OCHRE-03` | `NatLabRockies/OCHRE` | `dev` (`92a78e41`) | BSD-3-Clause | Target `dev`, link issue | Writes thermal W into `EBM Baseline Power (kW)`: `2,000–8,000 kW` vs `0.60–3.84 kW` (`2,083.3×–3,333.3×`) |
| 21 | `FLORIS-01` | `NatLabRockies/floris` | `main` (`8bcbbb1f`) | BSD-3-Clause | None noted | **Hold.** Legacy `TurbOPark` `np.min(..., 3)` axis bug: at `Ct=0.99`, wake `delta` `0.228537 → 0.136868` (`-40.11%`) |
| 22 | `FLORIS-02` | `NatLabRockies/floris` | `main` (`8bcbbb1f`) | BSD-3-Clause | None noted | **Hold.** `SimpleDeratingTurbine.thrust_coefficient()`: `Ct=nan` below cut-in; `simple-mean` shear `-12.15%` |
| 23 | `egret_03` | `grid-parity-exchange/Egret` | `main` (`c2a3c638`) | BSD-3-Clause | PR-template BSD license checkbox | `pochet_wolsey_startup_costs` leaves lags unscaled at 30-min res: `$500` vs `$100` (`5×` startup cost) |
| 24 | `gridstatus_02` | `gridstatus/gridstatus` | `main` (`dd84c021`) | BSD-3-Clause | None noted | ERCOT fall-back DST shifts wrong duplicate row, silently swapping repeated 1–2 AM load |
| 25 | `FAIR-03` | `OMS-NetZero/FAIR` | `master` (`95c9051e`) | Apache-2.0 | None noted | **Withdrawn.** EBM `timestep != 1`: `add_forcing(0.5 after 1.0)` `+0.312 °C` (`+12.21%`); smooth ramps `+0.20–0.30%` |

---

## Detailed Triage Entries (1–25)

### 1. `OSCM-01` — `openscm/openscm-units`
- **Corrected 22 December 2026**: the earlier summary said the patch restored a missing factor. No factor exists for these pairs.
- **Target branch / pinned SHA**: `main` @ `c183647b146b06d99fb851a6f8a621dfaa27231f`
- **License**: BSD-3-Clause
- **Gate (DCO / issue-first / PR template)**: No DCO, issue-first, or AI ban. Requires changelog entry, `ruff` (numpy docstrings), strict `mypy`, and 90% test coverage.
- **Patch**: [`emissions-tools/patches/oscm_01.patch`](emissions-tools/patches/oscm_01.patch)
- **Patch `sha256sum`**: `76e4b25e1a57791b35172adf365cc1220a152eb7c530fc47a71fe6c487991d97`
- **Benchmarked impact**: `236 / 1,144` (`20.63%`) IPCC GWP matrix cells silently convert to `NaN` CO₂e (`SARGWP100` `61.5%`, `AR4GWP100` `40.4%`, `AR6GWP100` `13.5%`; `src/openscm_units/_unit_registry.py:403-406`).
- **One-line repro**: `python3 projects/grid-computation/oss-audits-3/emissions-tools/repros/oscm_01_repro.py`
- **Clean PR title**: `Raise an error when a GWP context has no factor for a species`
- **Clean PR summary**: In `src/openscm_units/_unit_registry.py`, 236 of 1,144 metric and species pairs have no published factor in the bundled tables, and converting them silently returns `NaN`. This patch raises a `DimensionalityError` for those pairs and adds a regression test.

### 2. `PVDEG-01` — `NatLabRockies/PVDegradationTools`
- **Target branch / pinned SHA**: `main` @ `3e77ab77ba804e592112380d713673b1f3880054`
- **License**: BSD-3-Clause (`LICENSE.md`)
- **Gate (DCO / issue-first / PR template)**: None noted.
- **Patch**: [`pv-wind-oa/patches/PVDEG-01.patch`](pv-wind-oa/patches/PVDEG-01.patch)
- **Patch `sha256sum`**: `d70bde0df410a3a4caa73c15386c682e8d155687e01c5a2834b55636b8660cab`
- **Benchmarked impact**: Arrhenius rate plugs `°C` directly into `exp(-Ea / (R*T))` (`pvdeg/degradation.py:895`): Munich (`1,174 h <= 0 °C`) `inf` vs `9.762e-11`, Phoenix `2.27e37×` underestimate, Singapore `3.79e51×`, positive-only `13.9–65.8 °C` `5.11e34×`.
- **One-line repro**: `python3 projects/grid-computation/oss-audits-3/pv-wind-oa/repros/PVDEG-01_repro.py`
- **Clean PR title**: `Convert temperature from Celsius to Kelvin in Arrhenius degradation`
- **Clean PR summary**: The Arrhenius spectral degradation equation in `pvdeg/degradation.py` substitutes Celsius temperatures directly into `exp(-Ea / (R * T))`, causing overflows at or below `0 °C` and errors exceeding `10^34×` even in strictly positive climates. This patch converts temperature to Kelvin prior to evaluating the exponential and adds a unit test checking physical scaling across climates.

### 3. `HOPP-01` — `NatLabRockies/HOPP`
- **Hold 22 December 2026**: HOPP always sets one-hour steps, so the `80.08%` figure cannot occur in HOPP itself.
- **Target branch / pinned SHA**: `main` @ `7d1905ea2b1db17600eeb04be02d7a59e365540a`
- **License**: BSD-3-Clause
- **Gate (DCO / issue-first / PR template)**: None noted.
- **Patch**: [`natlab-hybrids/patches/hopp_01_heuristic_soc_infeasible.patch`](natlab-hybrids/patches/hopp_01_heuristic_soc_infeasible.patch)
- **Patch `sha256sum`**: `23c9022221806baade001b3f3157aacc4ccdf58ce6776ed35a4b355227762b06`
- **Benchmarked impact**: On `8,760` variable-`dt` steps (`10 MWh / 5 MW` battery, `15 MW` grid limit), `7,015 / 8,760` (`80.08%`) steps are infeasible vs `0`, cumulative drift `13,996.94 MWh` vs `2.63e-13`, charge `2.94×` and discharge `3.33×` (`simple_battery_dispatch_heuristic.py:149,157,192-206`).
- **One-line repro**: `python3 projects/grid-computation/oss-audits-3/natlab-hybrids/repros/hopp_01_heuristic_soc_infeasible_repro.py`
- **Clean PR title**: `Fix variable-timestep SOC inventory feasibility in heuristic battery dispatch`
- **Clean PR summary**: In `simple_battery_dispatch_heuristic.py`, power-to-energy timestep scaling mismatches produce infeasible SOC trajectories on variable-`dt` schedules (`80.08%` infeasible steps and ~`3×` ghost throughput in an `8,760`-step benchmark). This patch corrects the timestep handling in the heuristic SOC update and adds a regression test enforcing SOC conservation and bounds.

### 4. `DEMAND-02` — `oemof/oemof-demand`
- **Target branch / pinned SHA**: `dev` @ `fc05e6f2bec091d098ce8438252de3ac888aa1bd`
- **License**: MIT
- **Gate (DCO / issue-first / PR template)**: Target **`dev`** (not default); run `tox` before PR; `CHANGELOG.rst`/`AUTHORS.rst` updated on merge. *(Skip duplicate `dem_01`; this entry is `DEMAND-02`.)*
- **Patch**: [`risk-iam-storage/patches/DEMAND-02.patch`](risk-iam-storage/patches/DEMAND-02.patch)
- **Patch `sha256sum`**: `2552750791d6ca004194ae1fb969b6cdf4609fb5e3087f5e9254973324e4c40e`
- **Benchmarked impact**: 15-min German `EFH`/`GHD` heat demand (`heat_building.py:116-137` rolls `24`/`48`/`72` rows after reindex instead of hours) — max daily error `66.29%`/`55.45%`, winter MAE `4.49%`/`4.99%` → `0.11%`/`0.13%`, peak `+4.15%`/`+3.74%`.
- **One-line repro**: `python3 projects/grid-computation/oss-audits-3/risk-iam-storage/repros/DEMAND-02_repro.py`
- **Clean PR title**: `Fix 15-minute row-shift lag in BDEW heat demand geometric temperature series`
- **Clean PR summary**: In `heat_building.py`, `np.roll` shifts by fixed offsets of `24`, `48`, and `72` rows after reindexing to sub-hourly resolution, turning 1–3 day lags into 6–18 hour lags for 15-minute heat-demand profiles. This patch scales the lag shift to the actual sub-hourly resolution and adds a regression test checking geometric-mean temperatures and heat profiles at 15-minute steps.

### 5. `OEMOF-03` — `oemof/oemof-solph`
- **Target branch / pinned SHA**: `dev` @ `cb22cd570f5d717f02c76d228b8bd07d70691f13`
- **License**: MIT (REUSE)
- **Gate (DCO / issue-first / PR template)**: Target **`dev`**.
- **Patch**: [`flagship-pv-thermal-deep/patches/OEMOF-03.patch`](flagship-pv-thermal-deep/patches/OEMOF-03.patch)
- **Patch `sha256sum`**: `a8e2987e523f1f067380e2dac7e4c361b34c474879afeaf50c78f4dd845bec5f`
- **Benchmarked impact**: TSAM `GenericInvestmentStorageBlock` inter-period loss (`_generic_storage.py:1662-1687`): at `0.2%→2.0%/h`, objective `+110.88%`, storage `-49.03%`, gas backup `6,571 MWh` (`2,431 tCO₂` proxy) vs `0.0`.
- **One-line repro**: `python3 projects/grid-computation/oss-audits-3/flagship-pv-thermal-deep/repros/OEMOF-03_repro.py`
- **Clean PR title**: `Fix inter-period loss coefficient in GenericInvestmentStorageBlock for TSAM`
- **Clean PR summary**: In `src/oemof/solph/components/_generic_storage.py`, the inter-period balance constraint in `GenericInvestmentStorageBlock` applies the wrong loss factor across representative periods, causing large distortions in optimal storage sizing and backup dispatch. This patch aligns the inter-period loss coefficient with the clustered time structure and adds a regression test verifying exact balance equivalence.

### 6. `OEMOF-07` — `oemof/oemof-solph`
- **Target branch / pinned SHA**: `dev` @ `cb22cd570f5d717f02c76d228b8bd07d70691f13`
- **License**: MIT (REUSE)
- **Gate (DCO / issue-first / PR template)**: Target **`dev`**.
- **Patch**: [`flagship-core-deep/patches/OEMOF-07.patch`](flagship-core-deep/patches/OEMOF-07.patch)
- **Patch `sha256sum`**: `70bfeb71fd0642e3f48a5f93c17a06e18bd5903322d3d6984fc9959bd9ea9ed2`
- **Benchmarked impact**: TSAM `generic_integral_limit`/`emission_limit` omits `* om.tsam_weighting[t]` (`integral_limit.py:149-155`), allowing `120.00` total emissions vs a `40.00` cap (`3.00×` breach in repro).
- **One-line repro**: `python3 projects/grid-computation/oss-audits-3/flagship-core-deep/repros/OEMOF-07_repro.py`
- **Clean PR title**: `Apply tsam_weighting in generic_integral_limit and emission_limit constraints`
- **Clean PR summary**: `generic_integral_limit` (used by `emission_limit`) sums flows over typical periods without multiplying by `om.tsam_weighting[t]`, permitting total weighted emissions to exceed the configured limit by the cluster-weight factor. This patch includes `om.tsam_weighting[t]` in the integral summation when TSAM weighting is active and adds a regression test enforcing the weighted cap.

### 7. `OEMOF-08` — `oemof/oemof-solph`
- **Target branch / pinned SHA**: `dev` @ `cb22cd570f5d717f02c76d228b8bd07d70691f13`
- **License**: MIT (REUSE)
- **Gate (DCO / issue-first / PR template)**: Target **`dev`**.
- **Patch**: [`bonus-fixes/patches/OEMOF-08.patch`](bonus-fixes/patches/OEMOF-08.patch)
- **Patch `sha256sum`**: `796edea74f1e11bc9be6a1459bb94fc16b1c28db87634dcd36d30bf4629a6cae`
- **Benchmarked impact**: All 4 `_storage_inter_{min,max}_level_rule` methods index by occurrence `i` instead of cluster ID `k` (`_generic_storage.py:718,750,1852,1889`), raising `IndexError` when `len(order) > n_clusters` or silently reading the wrong cluster (`loss 0.98` vs `0.80`).
- **One-line repro**: `python3 projects/grid-computation/oss-audits-3/bonus-fixes/repros/OEMOF-08_repro.py`
- **Clean PR title**: `Index storage inter-period min/max level rules by cluster id instead of occurrence`
- **Clean PR summary**: All four `_storage_inter_{min,max}_level_rule` methods in `src/oemof/solph/components/_generic_storage.py` look up period-specific storage parameters using the sequence index `i` rather than the mapped cluster index `k`, triggering `IndexError` when `len(order) > n_clusters` and silently misapplying parameters otherwise. This patch switches the lookup to cluster index `k` and adds a regression test covering repeated cluster orderings.

### 8. `RDTOOLS-04` — `NatLabRockies/rdtools`
- **Hold 22 December 2026**: the default filter removes missing rows before aggregation, so the trend bias does not occur in the default workflow.
- **Target branch / pinned SHA**: `master` @ `b5eb6e2d`
- **License**: MIT
- **Gate (DCO / issue-first / PR template)**: None noted.
- **Patch**: [`flagship-opt-pv-deep/patches/RDTOOLS-04.patch`](flagship-opt-pv-deep/patches/RDTOOLS-04.patch)
- **Patch `sha256sum`**: `cce00540f996479958596c0f89a94089d6a40766babdcb5d8cb2048fee524796`
- **Benchmarked impact**: `aggregation_insol` (`rdtools/aggregation.py:25-26`) keeps insolation of `NaN` rows in the denominator: `-30.29%` at `30%` dropout; 5-yr trend with `2%→14%` dropout shifts `-0.500%/yr` to `-3.417%/yr` (`-2.917%/yr` spurious bias, `6.8×` too steep).
- **One-line repro**: `python3 projects/grid-computation/oss-audits-3/flagship-opt-pv-deep/repros/RDTOOLS-04_repro.py`
- **Clean PR title**: `Mask insolation weights where normalized PV values are NaN in aggregation_insol`
- **Clean PR summary**: In `rdtools/aggregation.py`, `aggregation_insol` retains insolation values for missing (`NaN`) normalized performance timestamps in its denominator, depressing aggregated values roughly in proportion to the dropout rate and biasing multi-year degradation trends when telemetry availability drifts. This patch excludes `NaN`-valued rows from the denominator weights and adds a regression test under partial data dropout.

### 9. `RDTOOLS-05` — `NatLabRockies/rdtools`
- **Target branch / pinned SHA**: `master` @ `b5eb6e2d`
- **License**: MIT
- **Gate (DCO / issue-first / PR template)**: None noted *(upstream marks `soiling` module experimental)*.
- **Patch**: [`flagship-opt-pv-deep/patches/RDTOOLS-05.patch`](flagship-opt-pv-deep/patches/RDTOOLS-05.patch)
- **Patch `sha256sum`**: `a01de0975b1afdc825d6ea4eaf3d1e7c18b7d551d93624798a348b690aa462b0`
- **Benchmarked impact**: `CODSAnalysis` `small_soiling_signal=True` (`rdtools/soiling.py:1773`) omits `* 100`: `soiling_loss[2]` is `0.006987%` vs `0.698715%` (`100.0×` understated; `0.013` vs `1.328 GWh/yr` on `100 MW` / `190 GWh/yr`).
- **One-line repro**: `python3 projects/grid-computation/oss-audits-3/flagship-opt-pv-deep/repros/RDTOOLS-05_repro.py`
- **Clean PR title**: `Multiply upper soiling loss bound by 100 when small_soiling_signal is True`
- **Clean PR summary**: In `rdtools/soiling.py`, the `small_soiling_signal=True` branch of `CODSAnalysis` reports `soiling_loss[2]` as a unitless fraction instead of a percentage, understating the upper soiling-loss bound by exactly `100×`. This patch applies the missing `* 100` scaling factor to match the documented percentage units and adds a regression test verifying consistent unit scaling.

### 10. `TESPY-03` — `oemof/tespy`
- **Target branch / pinned SHA**: `dev` @ `3583c054e15f3e77d05b161c40b455fcc954c16b`
- **License**: MIT
- **Gate (DCO / issue-first / PR template)**: Target **`dev`**; add `docs/whats_new/*` entry.
- **Patch**: [`flagship-buildings-thermal-deep/patches/TESPY-03.patch`](flagship-buildings-thermal-deep/patches/TESPY-03.patch)
- **Patch `sha256sum`**: `b87b3b4a07fd3294091ccef6f510375878e5c13641c85ece8efde10175478558`
- **Benchmarked impact**: `CombustionEngine.entropy_balance()` (`engine.py:1049,1074,1083-1084`) on `10 MW_fuel` CHP: balance error `+13,078.04 W/K` → `-1.82e-12 W/K`, `E_D` `+81.4%` (`8,688.2` vs `4,789.0 kW`), implied `η_ex` `16.46%` vs `53.95%` (`-37.49 pp`).
- **One-line repro**: `python3 projects/grid-computation/oss-audits-3/flagship-buildings-thermal-deep/repros/TESPY-03_repro.py`
- **Clean PR title**: `Fix entropy balance sign and ratio handling in CombustionEngine`
- **Clean PR summary**: `CombustionEngine.entropy_balance()` produces large Second-Law closure errors, flips the sign of internal irreversibility power, and corrupts percentage-mode entropy ratios during CHP exergy analysis. This patch fixes the entropy balance equations in `engine.py` and adds a regression test asserting near-zero closure error and consistent `ratio='%'` versus `ratio='-'` outputs.

### 11. `CALLIOPE-05` — `calliope-project/calliope`
- **Target branch / pinned SHA**: `main` @ `79d9578b5e7029944be61ef2c8f7d89836714d21` *(moved from `d871ceee`; patch re-verified clean)*
- **License**: Apache-2.0
- **Gate (DCO / issue-first / PR template)**: None noted.
- **Patch**: [`flagship-buildings-thermal-deep/patches/CALLIOPE-05.patch`](flagship-buildings-thermal-deep/patches/CALLIOPE-05.patch)
- **Patch `sha256sum`**: `158514df0f3dbe14e1469a232bbabdbf2e3f3244ad7781836bac3c2987984687`
- **Benchmarked impact**: `total_curtailment` omits `* timestep_weights` (`base.yaml:1431`) — 12 typical days summing to `8,760 h` report `14.47%` (`2,786.1 GWh/yr`) vs `19.07%` (`3,672.2 GWh/yr`), hiding `-4.60 pp` (`-886.2 GWh/yr`) curtailment.
- **One-line repro**: `python3 projects/grid-computation/oss-audits-3/flagship-buildings-thermal-deep/repros/CALLIOPE-05_repro.py`
- **Clean PR title**: `Weight total_curtailment by timestep_weights in base math definition`
- **Clean PR summary**: The `total_curtailment` expression in `base.yaml` omits `timestep_weights`, under- or over-reporting annual renewable curtailment whenever models use non-uniform timestep resolutions or representative-period clustering. This patch multiplies curtailment by `timestep_weights` in the aggregate expression and adds a regression test checking exact weighted equality.

### 12. `FOXES-02` — `FraunhoferIWES/foxes`
- **Target branch / pinned SHA**: `main` @ `9ac3092da7f37c318d4aa4f67f35c60428d52ecd`
- **License**: MIT
- **Gate (DCO / issue-first / PR template)**: None blocking (repo maintains AI-friendly `AGENTS.md`/`CLAUDE.md`).
- **Patch**: [`renewables-bat/patches/foxes_02_bastankhah16_beta_factor.patch`](renewables-bat/patches/foxes_02_bastankhah16_beta_factor.patch)
- **Patch `sha256sum`**: `d5d099861fbd583efc194fca759c3094f3432d01693ed79b0af968b234ac5d41`
- **Benchmarked impact**: Missing factor `2` before `beta` in Bastankhah & Porte-Agel (2016) (`bastankhah16.py:264`, `wake_deflections/bastankhah2016.py:39`): `400 MW` farm AEP `-16.93 GWh/yr` (`-0.98%`) at `TI=0.06`, `-32.26 GWh/yr` (`-1.88%`) at `TI=0.04`.
- **One-line repro**: `python3 projects/grid-computation/oss-audits-3/renewables-bat/repros/foxes_02_bastankhah16_beta_factor_repro.py`
- **Clean PR title**: `Restore missing factor of 2 before beta in Bastankhah (2016) wake models`
- **Clean PR summary**: Both `bastankhah16.py` and `wake_deflections/bastankhah2016.py` omit the factor of `2` multiplying `beta` in the Bastankhah & Porte-Agel (2016) wake-core formulation, distorting wake width, deflection, and wind-farm AEP at low-to-moderate turbulence intensity. This patch restores the `2 * beta` term in both modules and adds a regression test against the published analytical equation.

### 13. `FINE-03` — `FZJ-IEK3-VSA/FINE`
- **Target branch / pinned SHA**: `develop` @ `a383de9c`
- **License**: MIT
- **Gate (DCO / issue-first / PR template)**: Target **`develop`**.
- **Patch**: [`grid-systems/patches/fine_03_conversion_dynamic_cyclic_wrap.patch`](grid-systems/patches/fine_03_conversion_dynamic_cyclic_wrap.patch)
- **Patch `sha256sum`**: `604d55102ee0bf73607d7ad978b93a9c7690064a6240d7fe2222fa67ba38b76e`
- **Benchmarked impact**: Cyclic `upTimeMin`/`downTimeMin` boundary wrap (`conversionDynamic.py:453`): when triggered, annualized cost inflates `+55.56%` (`N=24 h`), `+8.36%` (`N=168 h`), and `+1.97%` (`N=720 h`).
- **One-line repro**: `python3 projects/grid-computation/oss-audits-3/grid-systems/repros/fine_03_conversion_dynamic_cyclic_wrap_repro.py`
- **Clean PR title**: `Fix cyclic index wraparound for ConversionDynamic min up/down time constraints`
- **Clean PR summary**: In `conversionDynamic.py`, minimum uptime and downtime constraints mis-index cyclic wraparound timesteps at the horizon boundary, over-constraining start/stop operation and sharply inflating costs in short or typical-day horizons. This patch fixes the cyclic modulo indexing and adds a regression test verifying feasible boundary cycling.

### 14. `PP-05` — `e2nIEE/pandapower`
- **Corrected 22 December 2026**: the sign was changed together with its tests in #2856, so ask rather than assert. Open PR #3057 rewrites this controller.
- **Target branch / pinned SHA**: `develop` @ `9860f086ccfa9b3a578b5a7c5c6a536e832fa183`
- **License**: BSD-3-Clause
- **Gate (DCO / issue-first / PR template)**: Target **`develop`**; `[upcoming release]` `CHANGELOG.rst` entry; Google-style docstrings.
- **Patch**: [`flagship-grid-deep/patches/PP-05.patch`](flagship-grid-deep/patches/PP-05.patch)
- **Patch `sha256sum`**: `e02060b2335bbbc3f79542799c2c82c139d6754df2b89cbf94a0024dab3f9bee`
- **Benchmarked impact**: `DroopControl` double-negative positive feedback (`station_control.py:1100,1112`: `+2.00` vs `-2.00 Mvar`) plus `TypeError` when deadband is unset.
- **One-line repro**: `python3 projects/grid-computation/oss-audits-3/flagship-grid-deep/repros/PP-05_repro.py`
- **Clean PR title**: `Clarify undervoltage sign and fix missing-deadband TypeError in DroopControl`
- **Clean PR summary**: `DroopControl` in `station_control.py` raises `TypeError` when no deadband is configured. Its undervoltage branch, whose sign changed in #2856, also makes reactive power rise on both sides of the voltage setpoint in a closed-loop test. This patch guards the optional deadband and proposes one sign convention, which needs the maintainers' confirmation.

### 15. `PP-08` — `e2nIEE/pandapower`
- **Target branch / pinned SHA**: `develop` @ `9860f086ccfa9b3a578b5a7c5c6a536e832fa183`
- **License**: BSD-3-Clause
- **Gate (DCO / issue-first / PR template)**: Target **`develop`**; `[upcoming release]` `CHANGELOG.rst` entry; Google-style docstrings.
- **Patch**: [`flagship-core-deep/patches/PP-08.patch`](flagship-core-deep/patches/PP-08.patch)
- **Patch `sha256sum`**: `b7332c65598b442c60311a830e50983f9c471b32106cded23c450093f60e6885`
- **Benchmarked impact**: `ward_generation.py:184-185,293` divides per-unit Schur admittance by `vm_pu**2`, introducing `0.916778 MW / 3.615950 Mvar` error (reduced to `0.000000` patched).
- **One-line repro**: `python3 projects/grid-computation/oss-audits-3/flagship-core-deep/repros/PP-08_repro.py`
- **Clean PR title**: `Remove spurious vm_pu**2 division from per-unit Schur admittance in ward reduction`
- **Clean PR summary**: In `ward_generation.py`, the per-unit Schur-reduced admittance is divided by `vm_pu**2`, skewing equivalent ward active and reactive injections whenever boundary voltage deviates from `1.0 p.u.`. This patch removes the extraneous voltage-squared division and adds a regression test validating zero mismatch against the full network.

### 16. `PP-09` — `e2nIEE/pandapower`
- **Corrected 22 December 2026**: this is a missing forward-port, not a regression caused by #3175.
- **Target branch / pinned SHA**: `develop` @ `9860f086ccfa9b3a578b5a7c5c6a536e832fa183`
- **License**: BSD-3-Clause
- **Gate (DCO / issue-first / PR template)**: Target **`develop`**; `[upcoming release]` `CHANGELOG.rst` entry; Google-style docstrings *(restores merged PR `#3175` regression — note upstream reference)*.
- **Patch**: [`bonus-fixes/patches/PP-09.patch`](bonus-fixes/patches/PP-09.patch)
- **Patch `sha256sum`**: `bf3fe123d682eb258f9fdef6ad2f47d19c479fc48d2fd9527ff8d959b131a7aa`
- **Benchmarked impact**: `run_dc_pf.py:108,156-157` and `newtonpf.py:286,861` omit `baseMVA` scaling — `rundcpp` reports `100.0×` power / `10,000.0×` current; `runpp` reports `100.1×` power / `10,000×` loss.
- **One-line repro**: `python3 projects/grid-computation/oss-audits-3/bonus-fixes/repros/PP-09_repro.py`
- **Release check (21 Dec 2026)**: pandapower 3.5.6 (7 Oct 2026) contains all five conversions and passes the adapted repro; 3.3.3 fails. The regression is on `develop` only ([`TOP25_RELEASE_CHECK.md`](TOP25_RELEASE_CHECK.md)).
- **Clean PR title**: `Forward-port baseMVA scaling fix (#3175) to develop`
- **Clean PR summary**: PR #3175 fixed missing `baseMVA` scaling on the v3 line and is in `master` and 3.5.6, but `develop` and `release/v4.0.0` do not contain it. At `sn_mva = 100` they still report power about `100×` and losses or currents `10,000×` too high. This patch ports the fix and adds regression tests.

### 17. `PANDAPIPES-03` — `e2nIEE/pandapipes`
- **Corrected 22 December 2026**: open PR #894 rewrites this function and keeps the wrong index, so the patch will conflict. A note on that PR fits better.
- **Target branch / pinned SHA**: `develop` @ `d0804a3f72a275a941aa5a079d0553dfabe374c3`
- **License**: BSD-3-Clause
- **Gate (DCO / issue-first / PR template)**: Target **`develop`**.
- **Patch**: [`flagship-pv-thermal-deep/patches/PANDAPIPES-03.patch`](flagship-pv-thermal-deep/patches/PANDAPIPES-03.patch)
- **Patch `sha256sum`**: `fc55d6369a8618c5088b29cb2dfdd363cd2176e10c935cafd2f8065092ef47ca`
- **Benchmarked impact**: `Pipe.get_internal_results` (`pipe_component.py:345`) indexes `node_pit` with branch indices — `8.20%` error in small networks and `IndexError` on a 5-pipe mesh (distinct from `#894`).
- **One-line repro**: `python3 projects/grid-computation/oss-audits-3/flagship-pv-thermal-deep/repros/PANDAPIPES-03_repro.py`
- **Clean PR title**: `Use node indices when reading node_pit in Pipe.get_internal_results`
- **Clean PR summary**: `Pipe.get_internal_results` in `pipe_component.py` indexes the node result array `node_pit` with branch indices, silently returning wrong internal pipe values or raising `IndexError` when branch count exceeds node count in meshed networks. This patch indexes `node_pit` using the pipe's mapped node indices and adds a meshed-network regression test.

### 18. `OPENOA-03` — `NatLabRockies/OpenOA`
- **Target branch / pinned SHA**: `develop` @ `cf17ad9e197c4dce03553a5a617cb8e48529bfc3` *(audited `main` @ `525c9754`; target blobs byte-identical)*
- **License**: BSD-3-Clause
- **Gate (DCO / issue-first / PR template)**: Target **`develop`**.
- **Patch**: [`pv-wind-oa/patches/OPENOA-03.patch`](pv-wind-oa/patches/OPENOA-03.patch)
- **Patch `sha256sum`**: `b54225fd074319a4f145e74b9f4e431d9f83e9849829ba59fbf766b7b7a9f7da`
- **Benchmarked impact**: Drops valid `1.0 m/s` readings (`met_data_processing.py:331,351`): negligible on `0.1 m/s` SCADA (`+0.080%` CF proxy), material on integer `1 m/s` logs (`275` vs `33` NaN h, `242` valid h lost, `mean u_ref +2.920%` vs `+0.393%`, CF proxy `+2.863 pp`).
- **One-line repro**: `python3 projects/grid-computation/oss-audits-3/pv-wind-oa/repros/OPENOA-03_repro.py`
- **Clean PR title**: `Prevent valid 1.0 m/s wind speed readings from being masked as NaN`
- **Clean PR summary**: Filtering logic in `met_data_processing.py` erroneously treats valid `1.0 m/s` wind-speed observations as missing values, dropping hundreds of hours and introducing an upward `+2.86 pp` capacity-factor proxy bias on integer-quantized `1 m/s` met logs. This patch fixes the threshold/equality check so `1.0 m/s` readings are preserved and adds a regression test.

### 19. `CYDETS-01` — `oemof/cydets`
- **Target branch / pinned SHA**: `master` @ `60241a29dc709d3194dae419cb44f8579192f1e0`
- **License**: MIT
- **Gate (DCO / issue-first / PR template)**: None noted.
- **Patch**: [`risk-iam-storage/patches/CYDETS-01.patch`](risk-iam-storage/patches/CYDETS-01.patch)
- **Patch `sha256sum`**: `0aafdba15af299254bada66dad445652a6fc539306fb2494c5994307d45d4ebe`
- **Benchmarked impact**: `soc_find_start` (`algorithm.py:332-334`) breaks time-reversal symmetry (`30.2%` of random series vs `0/20,000` patched); severe on `24 h` diurnal slices (EFC `-42.59%`, fatigue `ΣDoD² -72.80%`), negligible on full-year `8,760 h` (`-0.037%` / `-0.016%`).
- **One-line repro**: `python3 projects/grid-computation/oss-audits-3/risk-iam-storage/repros/CYDETS-01_repro.py`
- **Clean PR title**: `Fix start-point selection symmetry in soc_find_start`
- **Clean PR summary**: `soc_find_start` in `algorithm.py` selects an inconsistent starting extremum, breaking time-reversal symmetry on roughly `30%` of random SOC series and undercounting cycle depth and fatigue on short diurnal slices (`-42.6%` EFC, `-72.8%` `ΣDoD²` over `24 h`). This patch corrects the starting-index logic and adds regression tests verifying reversal symmetry and cycle accounting.

### 20. `OCHRE-03` — `NatLabRockies/OCHRE`
- **Target branch / pinned SHA**: `dev` @ `92a78e4161eeb26a0a35b96169a37f6f5229a3a0` *(default `main @ 0bf05035` is 115 commits behind `dev`)*
- **License**: BSD-3-Clause
- **Gate (DCO / issue-first / PR template)**: Target **`dev`**; link a GitHub issue in the PR.
- **Patch**: [`flagship-buildings-thermal-deep/patches/OCHRE-03.patch`](flagship-buildings-thermal-deep/patches/OCHRE-03.patch)
- **Patch `sha256sum`**: `1a6d86e898c3c7fc273b78a6affb13b522674cd5582b2706dd5862da8d515a1f`
- **Benchmarked impact**: `make_equivalent_battery_model()` (`HVAC.py:598`) writes thermal `W` directly into `EBM Baseline Power (kW)` — `2,000–8,000 kW` vs `0.60–3.84 kW` (`2,083.3×–3,333.3×`) next to `EBM Max Power = 3.00–4.80 kW`.
- **One-line repro**: `python3 projects/grid-computation/oss-audits-3/flagship-buildings-thermal-deep/repros/OCHRE-03_repro.py`
- **Clean PR title**: `Convert thermal Watts to electric kW for EBM Baseline Power in HVAC`
- **Clean PR summary**: `make_equivalent_battery_model()` in `HVAC.py` writes raw thermal load in Watts directly into `EBM Baseline Power (kW)` without multiplying by EIR or converting units to kW, inflating exported baseline power by `2,083×–3,333×`. This patch applies the electric-power conversion (`W → kW` and EIR scaling) and adds a unit test checking consistency with `EBM Max Power`.

### 21. `FLORIS-01` — `NatLabRockies/floris`
- **Hold 22 December 2026**: matters only above a thrust coefficient of 0.96, which one bundled turbine exceeds, at 3 and 4 m/s.
- **Target branch / pinned SHA**: `main` @ `8bcbbb1f`
- **License**: BSD-3-Clause
- **Gate (DCO / issue-first / PR template)**: None noted.
- **Patch**: [`../oss-audits-2/patches/floris_01_turbopark_clamp.patch`](../oss-audits-2/patches/floris_01_turbopark_clamp.patch)
- **Patch `sha256sum`**: `4befb3dd1bdccb692a94c3b183e355cfaa5f601ea4ac7e65856ffa9c93759bde`
- **Benchmarked impact**: Legacy `TurbOPark` `np.min(..., 3)` axis bug (`turbopark.py:107`): at `Ct=0.99`, wake deficit `delta` drops `0.228537 → 0.136868` (`-40.11%`).
- **One-line repro**: `python3 projects/grid-computation/oss-audits-2/repro_floris_01_turbopark_clamp.py`
- **Clean PR title**: `Clamp thrust coefficient elementwise instead of reducing axis 3 in TurbOPark`
- **Clean PR summary**: The legacy `TurbOPark` wake model calls `np.min(..., 3)` where an elementwise upper clamp was intended, silently reducing across array axis 3 and understating wake deficit by `40.1%` at `Ct = 0.99`. This patch replaces the axis reduction with an elementwise clamp and adds a regression test preserving array shape and deficit magnitude.

### 22. `FLORIS-02` — `NatLabRockies/floris`
- **Hold 22 December 2026**: two unrelated defects. The earlier summary wrongly linked the `NaN` to the `-12.15%` shear case.
- **Target branch / pinned SHA**: `main` @ `8bcbbb1f`
- **License**: BSD-3-Clause
- **Gate (DCO / issue-first / PR template)**: None noted.
- **Patch**: [`../oss-audits-2/patches/floris_02_simple_derating_ct.patch`](../oss-audits-2/patches/floris_02_simple_derating_ct.patch)
- **Patch `sha256sum`**: `139ccb2f36858b648afaa7c8b1d168391a6d12bc4a99112a138ff87ebd10834a`
- **Benchmarked impact**: `SimpleDeratingTurbine.thrust_coefficient()` (`operation_models.py:353-360`) produces `Ct=nan` below cut-in; `simple-mean` shear `Ct=0.409948` vs `0.466667` (`-12.15%`).
- **One-line repro**: `python3 projects/grid-computation/oss-audits-2/repro_floris_02_simple_derating_ct.py`
- **Clean PR title**: `Fix NaN thrust at zero setpoint and forward average_method in SimpleDeratingTurbine`
- **Clean PR summary**: `SimpleDeratingTurbine.thrust_coefficient()` in `operation_models.py` returns `NaN` when the power setpoint is exactly 0 and base power is zero. Separately, it does not forward `average_method`, which changes results only for non-default averaging. This patch fixes both and adds regression tests.

### 23. `egret_03` — `grid-parity-exchange/Egret`
- **Target branch / pinned SHA**: `main` @ `c2a3c638c441cd3b1b5c49be37f00130ed1661dd`
- **License**: BSD-3-Clause (`LICENSE.txt`)
- **Gate (DCO / issue-first / PR template)**: Must check the **BSD license agreement checkbox** in `.github/PULL_REQUEST_TEMPLATE.md`.
- **Patch**: [`grid-data-ops/patches/egret_03.patch`](grid-data-ops/patches/egret_03.patch)
- **Patch `sha256sum`**: `79c4a0b57396d7584881d753e41cebc6973a5525135a817a399f2e1acfba6158`
- **Benchmarked impact**: `pochet_wolsey_startup_costs` (`startup_costs.py:742,757,831`) leaves lag offsets unscaled at sub-hourly resolution — `$500` vs `$100` (`5×` startup cost distortion at 30-min steps).
- **One-line repro**: `python3 projects/grid-computation/oss-audits-3/grid-data-ops/repros/egret_03_repro.py`
- **Clean PR title**: `Scale startup-cost lag windows by timestep duration in pochet_wolsey_startup_costs`
- **Clean PR summary**: `pochet_wolsey_startup_costs` in `startup_costs.py` indexes startup cooling lags using raw hour counts instead of timestep-scaled offsets, mispricing startups by `5×` on 30-minute unit-commitment schedules. This patch scales lag indices by the period duration and adds a sub-hourly regression test verifying correct startup cost tiers.

### 24. `gridstatus_02` — `gridstatus/gridstatus`
- **Target branch / pinned SHA**: `main` @ `dd84c02186b03dadf8473e879cb347badc663a6a`
- **License**: BSD-3-Clause
- **Gate (DCO / issue-first / PR template)**: None noted.
- **Patch**: [`grid-data-ops/patches/gridstatus_02.patch`](grid-data-ops/patches/gridstatus_02.patch)
- **Patch `sha256sum`**: `a42c56103c44108e7df843486661faad7ba675a455d4e6751064c73ba29a359b`
- **Benchmarked impact**: ERCOT fall-back DST handling (`ercot.py:1208-1246`) shifts the wrong duplicate timestamp row, silently swapping repeated 1–2 AM load (`[800, 2400, 1600, 3200]` vs `[800, 1600, 2400, 3200]`).
- **One-line repro**: `python3 projects/grid-computation/oss-audits-3/grid-data-ops/repros/gridstatus_02_repro.py`
- **Clean PR title**: `Fix duplicate-hour ordering during ERCOT fall-back DST transition`
- **Clean PR summary**: ERCOT fall-back DST disambiguation in `ercot.py` selects the wrong duplicate row when shifting local timestamps, silently swapping the first and second occurrences of the repeated 1–2 AM hour. This patch assigns the DST offset in chronological order and adds a regression test preserving load ordering across the transition.

### 25. `FAIR-03` — `OMS-NetZero/FAIR`
- **Withdrawn 22 December 2026**: reported and fixed upstream in issue #199 and open PR #200 (21 December). Do not submit.
- **Target branch / pinned SHA**: `master` @ `95c9051eed6a3d423689a81b9db171b8064005a6`
- **License**: Apache-2.0
- **Gate (DCO / issue-first / PR template)**: None noted.
- **Patch**: [`climate-iam/patches/fair_03_ebm_timestep.patch`](climate-iam/patches/fair_03_ebm_timestep.patch)
- **Patch `sha256sum`**: `a9f2c7b1b343df2b577d24ac613ee13cc9eabecf9aae5e9b5338ed6bb2be14dd`
- **Benchmarked impact**: EBM `timestep != 1` (`energy_balance_model.py:170,183,205-206,287-289`): `add_forcing(0.5 after init 1.0)` gives `+0.312 °C` (`+12.21%`, `2.868` vs `2.556 °C`); toy step forcing `+36.8%`/`+58.2%`; smooth SSP ramps `+0.005..+0.014 °C` (`+0.20–0.30%`).
- **One-line repro**: `python3 projects/grid-computation/oss-audits-3/climate-iam/repros/fair_03_ebm_timestep_repro.py`
- **Clean PR title**: `Propagate EBM timestep consistently when initializing and updating forcing`
- **Clean PR summary**: In `energy_balance_model.py`, changing or initializing `timestep != 1` leaves forcing-response coefficients out of sync, yielding a `+0.312 °C` (`+12.21%`) bias when `add_forcing` follows an initial `dt = 1.0` step and `+36.8%`/`+58.2%` on step forcing. This patch recomputes and applies `timestep`-dependent matrix terms consistently and adds a regression test across sub-annual timesteps.

---

## Requires Human Rewrite (10 Strict-AI Repos — Excluded from Top 25)

Per [`POLICY_COMPLIANCE.md`](POLICY_COMPLIANCE.md), these **10** repositories (`32` drafts across Batches 1–3) impose strict AI-authorship, human-written PR, vouching, issue-first, or live-test rules and **must not** receive unedited AI prose or automated PRs:

1. `PyPSA/PyPSA` (`master`) — Open PR `#2287` proposes strict human-written AI rules + vouching (`#2186`).
2. `PyPSA/pypsa-eur` (`master`) — `doc/contributing.md:65-87` bans end-to-end automated PRs; human-written description + release-notes bullet required.
3. `PyPSA/atlite` (`master`) — `docs/contributing/ai.md` (`#567`) bans end-to-end automated PRs; human-written description required.
4. `PyPSA/powerplantmatching` (`master`) — `docs/ai.md` bans automated PRs; human-written description, MIT consent, release notes required.
5. `PyPSA/linopy` (`master`) — `AGENTS.md` requires `> [!NOTE]` AI banner, collapsed `<details>` logs, and human-written replies.
6. `FZJ-IEK3-VSA/tsam` (`develop`) — `AGENTS.md` requires AI banner, human-written intent/motivation, no agent review replies, plus 7 golden CSV diffs.
7. `Ouranosinc/xclim` (`main`) — `AI_POLICY.md`/`AGENTS.md` require human-drafted PR text, `Assisted-by:` trailer, disclosure section, and `CHANGELOG.rst`.
8. `CLIMADA-project/climada_python` (`develop`, GPL-3.0) — `AI_POLICY.md` (`#1342`) auto-closes PRs with LLM co-author tags; human owns every line; full GIS CI pending.
9. `fboerman/entsoe-py` (`master`) — `CONTRIBUTING.md` rejects AI walls of text and prohibits offline tests (fold into live `tests/test_pandas.py` with API key).
10. `pvlib/pvlib-python` (`main`) — `AGENTS.md` enforces strict issue-first (`<= 5` lines, zero headings; do not open an uninvited PR).

*(Other Batch 1–3 exclusions from this Top 25: `T3` inactive/latent drafts [`17`], copyleft `AGPL-3.0`/`GPL-3.0` repos outside the list above, conditional issue-first/DCO/pending-CI repos [`SanPen/VeraGrid`, `TemoaProject/temoa`, `IAMconsortium/nomenclature`, `PowerGridModel/power-grid-model`, `citylearn-project/CityLearn`, `iiasa/ixmp4`], duplicate `DEM-01`, and pure reporting-only defects [`PP-04`, `FINE-09`, `OCHRE-09`].)*

---

## Batch 4 (`oss-audits-4`) Top 12 Permissive Winners

All `6` Batch 4 sub-audits (`48` verified unreported bugs across `18` repos) passed independent verification (`0` rejected/downgraded). Below are the **Top 12 highest-impact permissive-license winners** (all links relative to `oss-audits-3/`; zero external GitHub mutations, zero AI co-author tags, zero machine-local paths; AI-authored local audit results only, pending owner review):

> **Release check, 21 December 2026.** Eleven of these twelve reproduce on current PyPI releases; OGE-01 has no release. FLUIDS-02's formula matches its own docstring, doctests and tests, so raise it as a question about the convention rather than submit the swap. TEASER-01 changes `sum_heat_load` and the model report, not the exported Modelica models. See [`../oss-audits-4/RELEASE_CHECK.md`](../oss-audits-4/RELEASE_CHECK.md).

| # | ID | Repo | Target Branch (Pinned SHA) | License | Policy / Template Gate | Benchmarked Impact Headline |
| ---: | --- | --- | --- | --- | --- | --- |
| B4-1 | `BIOSTEAM-01` | `BioSTEAMDevelopmentGroup/biosteam` | `master` (`435f506e`) | UIUC/NCSA (`setup.py`: MIT) | `AGENTS.md` present, no AI ban; `if __name__ == '__main__':` in tests | `Compressor._set_power()` passes kW to `add_heat_utility()` (kJ/hr): exact `3,600.00×` undercount (`$0.012544` vs `$45.158109/hr`) |
| B4-2 | `BIOSTEAM-02` | `BioSTEAMDevelopmentGroup/biosteam` | `master` (`435f506e`) | UIUC/NCSA (`setup.py`: MIT) | `AGENTS.md` present, no AI ban | `PolytropicCompressor._schultz()` scales work as `F_mol²`: `10 kmol/hr` H₂ `T_out = 6,159.38 K` vs `986.18 K` (`10×` work inflation) |
| B4-3 | `ELZ-02` | `NatLabRockies/electrolyzer` | `main` (`e91e9198`) | Apache-2.0 | No AI ban | `Stack.calc_end_of_life_voltage()` divides by `dt`: `~305×` high (`dt=60 s`), `~65×` low (`dt=3600 s`), alkaline `AttributeError` |
| B4-4 | `ELZ-03` | `NatLabRockies/electrolyzer` | `main` (`e91e9198`) | Apache-2.0 | No AI ban | `calc_stack_replacement_schedule()`: 10-yr stack over 25-yr life schedules `10` replacements vs `2` (`5×` overcount) |
| B4-5 | `THERMO-01` | `CalebBell/thermo` | `master` (`2bb466e9`) | MIT | No `CONTRIBUTING.md`/AI ban | `HEOS_FIT` `CpL` `∫ Cp/T dT` float64 cancellation: argon `128.0` vs `9.6446` (`13.27×`), CO `-46.62%`, benzene `0.0` on 1 K step |
| B4-6 | `FLUIDS-02` | `CalebBell/fluids` | `master` (`7737f705`) | MIT | Welcoming; outside open `PR#116` | `heating_degree_days` and `cooling_degree_days` swapped: `CDD(-10°C)=28` vs `0`, `HDD(+35°C)=17` vs `0` (`T_base=18°C`) |
| B4-7 | `FLUIDS-01` | `CalebBell/fluids` | `master` (`7737f705`) | MIT | Welcoming; outside open `PR#116` | **Hold.** `Q_weir_rectangular_full_SIA` `h1` vs `h1**1.5` & `+` vs `*(1+...)`: `+81.68%` doctest, `+122.89%` at `(0.2, 1.0, 2.0)` |
| B4-8 | `OGE-01` | `singularity-energy/open-grid-emissions` | `main` (`ed4d7a08`) | MIT | No AI ban | **Hold.** Drops `NaN` emission hours while keeping `net_consumed_mwh`: `750.00` vs `1000.00 lb/MWh` (`-25.00%`); all-`NaN` `0.0` vs `nan` |
| B4-9 | `SIL-01` | `GranthamImperial/silicone` | `master` (`bdf982f5`) | BSD-3-Clause | No AI ban | `time_dep_ratio` maps `x == 0` to `"pos"` vs `"neg"`: silently drops net-zero 2050 row or raises `ValueError` |
| B4-10 | `PUDL-01` | `catalyst-cooperative/pudl` | `main` (`42715c27`) | MIT | **`CONTRIBUTING.rst:26-58` LLM disclosure policy** | EIA-923 cooling-water rates multiplied by `448.8311688` twice: **`448.831169×`** inflation across consumption/discharge/withdrawal |
| B4-11 | `GRIDPATH-02` | `sylvan-energy/gridpath` | `develop` (`6107e220`) | Apache-2.0 | Target `develop`; no AI ban | `gen_hydro_water` multiplies MW ramp by `hrs_in_tmp`: `130.0` (`infeasible`) vs `70.0` (`feasible`) against `100 MW` limit |
| B4-12 | `TEASER-01` | `RWTH-EBC/TEASER` | `main` (`92ec587c`) | MIT | No AI ban | **Hold.** `calc_building_parameter()` omits `self.sum_heat_load = 0`: `19,523.86 W` (`2.00×`) / `29,285.79 W` (`3.00×`) vs `9,761.93 W` |

### B4-1. `BIOSTEAM-01` — `BioSTEAMDevelopmentGroup/biosteam`
- **Corrected 22 December 2026**: the patch now also updates the two compressor doctests that contained the old duty.
- **Target branch / pinned SHA**: `master` @ `435f506e5265aefcd1dbdf7620ea38f1168f21c7`
- **License / gate**: UIUC/NCSA (`LICENSE.txt`; `setup.py` lists MIT); no AI ban (`AGENTS.md` present; `tests/test_*.py` uses `if __name__ == '__main__':`).
- **Patch**: [`../oss-audits-4/heat-buildings-process/patches/BIOSTEAM-01.patch`](../oss-audits-4/heat-buildings-process/patches/BIOSTEAM-01.patch)
- **Patch `sha256sum`**: `440574656c65f8bb7522834c4c3ce1c2bd9950658236a7f652dfd693ec8bfac2`
- **Impact**: Default centrifugal compressor (`Steam turbine`, `H2=100 kmol/hr`, `1→50 bar`, `eta=0.7`): HPS duty `1,272.38` → `4,580,571.17 kJ/hr` (exact `3,600.00×` undercount); HPS cost `$0.012544/hr` → `$45.158109/hr`.
- **One-line repro**: `python3 projects/grid-computation/oss-audits-4/heat-buildings-process/repros/BIOSTEAM-01_repro.py`
- **Clean PR title**: `Convert compressor power from kW to kJ/hr when calling add_heat_utility`
- **Clean PR summary**: `Compressor._set_power()` in `biosteam/units/compressor.py` passes `self.power_utility.consumption` in kW directly to `add_heat_utility()`, which expects duty in kJ/hr, undercounting steam-turbine heat utility and cost by exactly `3,600×`. This patch multiplies by `3600.` before passing the duty and adds a regression test checking utility duty and cost.

### B4-2. `BIOSTEAM-02` — `BioSTEAMDevelopmentGroup/biosteam`
- **Target branch / pinned SHA**: `master` @ `435f506e5265aefcd1dbdf7620ea38f1168f21c7`
- **License / gate**: UIUC/NCSA (`LICENSE.txt`; `setup.py` lists MIT); no AI ban (`AGENTS.md` present).
- **Patch**: [`../oss-audits-4/heat-buildings-process/patches/BIOSTEAM-02.patch`](../oss-audits-4/heat-buildings-process/patches/BIOSTEAM-02.patch)
- **Patch `sha256sum`**: `51e67ba1bb164573a800479858d809094e8bdedb6ea2d5d24b09e95a4a73790b`
- **Impact**: `H2` `20→350 bar` (`eta=0.7`), `10 kmol/hr`: `W = 2,069,259.60 kJ/hr` (`100×` vs `1 kmol/hr`, quadratic `F_mol²` scaling) and `T_out = 6,159.38 K` → `206,925.96 kJ/hr` (`10.0000×`) and `T_out = 986.18 K`.
- **One-line repro**: `python3 projects/grid-computation/oss-audits-4/heat-buildings-process/repros/BIOSTEAM-02_repro.py`
- **Clean PR title**: `Divide isentropic enthalpy change by molar flow in PolytropicCompressor._schultz`
- **Clean PR summary**: `PolytropicCompressor._schultz()` in `biosteam/units/compressor.py` computes total enthalpy change `out.H - feed.H` (kJ/hr) rather than molar enthalpy change before multiplying by `out.F_mol` again, producing quadratic `F_mol²` power scaling and unphysical outlet temperatures. This patch divides by `out.F_mol` to restore linear molar scaling and adds a regression test.

### B4-3. `ELZ-02` — `NatLabRockies/electrolyzer`
- **Target branch / pinned SHA**: `main` @ `e91e9198215ac3ee75cd9997159491d55073a17d`
- **License / gate**: Apache-2.0 (`LICENSE`); no AI ban.
- **Patch**: [`../oss-audits-4/heat-buildings-process/patches/ELZ-02.patch`](../oss-audits-4/heat-buildings-process/patches/ELZ-02.patch)
- **Patch `sha256sum`**: `2cf9ba2114a1f2eb5f49dbd381dd5bb31d12878494be1093fa222e7a0b99ad26`
- **Impact**: PEM `d_eol`: `0.203017 V` (`dt=1 s`), `61.879974 V` (`dt=60 s`, `~305×` high), `0.003113 V` (`dt=3600 s`, `~65×` low); alkaline `Stack` crashes with `AttributeError` (`n`). Patched: `0.203017 V` invariant across `dt`; alkaline `0.239416 V`.
- **One-line repro**: `python3 projects/grid-computation/oss-audits-4/heat-buildings-process/repros/ELZ-02_repro.py`
- **Clean PR title**: `Remove timestep division and PEM-only attributes in Stack.calc_end_of_life_voltage`
- **Clean PR summary**: `Stack.calc_end_of_life_voltage()` in `electrolyzer/simulation/stack.py` erroneously divides mass flow rate `H2_mfr_eol` (kg/s) by `self.dt` and assumes PEM-only `self.cell.n`/`self.cell.M`, distorting end-of-life voltage by orders of magnitude whenever `dt != 1 s` and crashing alkaline stacks. This patch fixes the unit scaling and supports both PEM and alkaline cell attributes, with regression tests covering multiple timesteps.

### B4-4. `ELZ-03` — `NatLabRockies/electrolyzer`
- **Target branch / pinned SHA**: `main` @ `e91e9198215ac3ee75cd9997159491d55073a17d`
- **License / gate**: Apache-2.0 (`LICENSE`); no AI ban.
- **Patch**: [`../oss-audits-4/heat-buildings-process/patches/ELZ-03.patch`](../oss-audits-4/heat-buildings-process/patches/ELZ-03.patch)
- **Patch `sha256sum`**: `d1cecb406a6712122af276becb7b3e07dfb848752dffd38ba25b014378cd5a1a`
- **Impact**: 10-year stack over 25-year plant life schedules `10` replacements (years `5, 8, 10, 12, 14, 16, 18, 20, 22, 24`, **`5×` overcount**) instead of `2` (years `10, 20`).
- **One-line repro**: `python3 projects/grid-computation/oss-audits-4/heat-buildings-process/repros/ELZ-03_repro.py`
- **Clean PR title**: `Fix cumulative-hour subtraction in calc_stack_replacement_schedule`
- **Clean PR summary**: `calc_stack_replacement_schedule()` in `electrolyzer/tools/analysis/lcoh.py` subtracts cumulative `8760 * y` instead of annual operating hours and resets replaced stacks incorrectly, causing a `5×` overcount of stack replacements in a 25-year LCOH schedule. This patch fixes the remaining-hours update and adds a regression test for a 10-year stack lifetime.

### B4-5. `THERMO-01` — `CalebBell/thermo`
- **Target branch / pinned SHA**: `master` @ `2bb466e98439c2395a004e7095d07f9b97a5a0f0`
- **License / gate**: MIT (`LICENSE.txt`); no `CONTRIBUTING.md` or AI ban.
- **Patch**: [`../oss-audits-4/process-thermo/patches/THERMO-01.patch`](../oss-audits-4/process-thermo/patches/THERMO-01.patch)
- **Patch `sha256sum`**: `83afc50b53c82a69b48df1f1c276be00e044e08f7d3a2b995e72b90c60b488a5`
- **Impact**: Liquid `HEOS_FIT` `∫ Cp/T dT`: argon `[89.0, 109.7] K` `128.0` vs `9.644593538` (`13.27×`), `[90.0, 105.0] K` `0.0` vs `7.050346312` (`-100%`), CO `-46.62%`, benzene `[300, 301] K` `0.0` vs `0.4523236806` (`Chemical("benzene").Sm` flat at `2.000115`), CH₄ `-2.68%`, N₂ `+4.02%`, NH₃ `+1.53%`, H₂O `rel=5.18e-6`. Patched: `rel <= 1.12e-16`.
- **One-line repro**: `python3 projects/grid-computation/oss-audits-4/process-thermo/repros/THERMO-01_repro.py`
- **Clean PR title**: `Fall back to quad when stable_polynomial int_T_coeffs are ill-conditioned`
- **Clean PR summary**: Precomputed shifted `int_T_coeffs` for `stable_polynomial` (`HEOS_FIT` default `HeatCapacityLiquid`) reach `6.76e+17` for cryogenic and organic fluids, causing catastrophic float64 cancellation in `horner_stable_log` inside `thermo/utils/t_dependent_property.py`. This patch guards the analytical branch with `max_coeff <= 1e7` (keeping gas fits on the fast path while falling back to `scipy.integrate.quad` for ill-conditioned fits), updates 3 `2^-k`-quantized assertions in `tests/test_heat_capacity.py`, and adds a multi-fluid regression test.

### B4-6. `FLUIDS-02` — `CalebBell/fluids`
- **Target branch / pinned SHA**: `master` @ `7737f7051109d4de62cfccfc38af37a9214c3103`
- **License / gate**: MIT (`LICENSE.txt`); welcoming `docs/developers.rst`, no AI ban; **outside open `PR#116`**.
- **Patch**: [`../oss-audits-4/process-thermo/patches/FLUIDS-02.patch`](../oss-audits-4/process-thermo/patches/FLUIDS-02.patch)
- **Patch `sha256sum`**: `a50c203eccdd9b5782aff558703627547efc57eb414880ac1f70ec880a1fbc59`
- **Impact**: At `T_base=18 °C`, `cooling_degree_days(-10 °C)` returns `28.0` vs `0.0`, `cooling_degree_days(+35 °C)` returns `0.0` vs `17.0`, `heating_degree_days(-10 °C)` returns `0.0` vs `28.0`, and `heating_degree_days(+35 °C)` returns `17.0` vs `0.0`.
- **One-line repro**: `python3 projects/grid-computation/oss-audits-4/process-thermo/repros/FLUIDS-02_repro.py`
- **Clean PR title**: `Fix swapped signs in heating_degree_days and cooling_degree_days`
- **Clean PR summary**: In `fluids/design_climate.py`, `heating_degree_days` computes `max(T - T_base, 0)` and `cooling_degree_days` computes `max(T_base - T, 0)`, inverting both formulas, docstrings, doctests, and unit tests. This patch restores `HDD = max(T_base - T, 0)` and `CDD = max(T - T_base, 0)` while leaving default `T_base` parameters unchanged, and updates `tests/test_design_climate.py`.

### B4-7. `FLUIDS-01` — `CalebBell/fluids`
- **Hold 22 December 2026**: the upstream docstring already says "DO NOT USE". Open PR #116 fixes the sibling function.
- **Target branch / pinned SHA**: `master` @ `7737f7051109d4de62cfccfc38af37a9214c3103`
- **License / gate**: MIT (`LICENSE.txt`); welcoming `docs/developers.rst`, no AI ban; **outside open `PR#116`** (which patches `Q_weir_rectangular_SIA` only).
- **Patch**: [`../oss-audits-4/process-thermo/patches/FLUIDS-01.patch`](../oss-audits-4/process-thermo/patches/FLUIDS-01.patch)
- **Patch `sha256sum`**: `c200f3289008b87f8b0eccc7a787a9a34de55e770d821b4c39e9476a7f0d506e`
- **Impact**: `Q_weir_rectangular_full_SIA`: doctest `(0.3, 0.4, 2.0)` `1.187583` vs `0.653682 m³/s` (`+81.68%`), `(0.2, 1.0, 2.0)` `+122.89%`, `(0.1, 0.5, 1.0)` `+214.24%`; agrees with `Rehbock`/`Ackers` within `<1%` patched.
- **One-line repro**: `python3 projects/grid-computation/oss-audits-4/process-thermo/repros/FLUIDS-01_repro.py`
- **Clean PR title**: `Fix exponent and approach-velocity factor in Q_weir_rectangular_full_SIA`
- **Clean PR summary**: `Q_weir_rectangular_full_SIA` in `fluids/open_flow.py` multiplies the primary discharge term by `h1` rather than `h1**1.5` (dimensionally invalid) and adds `0.5*(h1/(h1+h2))**2` instead of multiplying by `(1.0 + 0.5*(h1/(h1+h2))**2)`. This patch fixes both terms, updates the doctest, and verifies `<1%` agreement against `Q_weir_rectangular_full_Rehbock` in `tests/test_open_flow.py`.

### B4-8. `OGE-01` — `singularity-energy/open-grid-emissions`
- **Hold 22 December 2026**: only hours the solver cannot handle are affected. The `-25%` case assumed a quarter of hours unsolved.
- **Target branch / pinned SHA**: `main` @ `ed4d7a0820752c70d5c62fb7af74696e6157c4fa`
- **License / gate**: MIT; `AGENTS.md` present, no AI ban.
- **Patch**: [`../oss-audits-4/emissions-lca/patches/OGE-01.patch`](../oss-audits-4/emissions-lca/patches/OGE-01.patch)
- **Patch `sha256sum`**: `1c3c86b08cf27b16ed80c2bc88c3b5554054297d770df4058f145e28f907787d`
- **Impact**: With 1/4 equal-demand hours unsolved (`1000 lb/MWh` solved hours): monthly & annual CO₂ rate `750.00` vs `1000.00 lb/MWh` (`-25.00%`); all-`NaN` NOx period `0.0` vs `nan`.
- **One-line repro**: `python3 projects/grid-computation/oss-audits-4/emissions-lca/repros/OGE-01_repro.py`
- **Clean PR title**: `Exclude unsolved NaN hours from consumed-MWh denominator in HourlyConsumed`
- **Clean PR summary**: `HourlyConsumed.output_results()` in `src/oge/consumed.py` skips `NaN` emission hours in the numerator while retaining all hours in the `net_consumed_mwh` denominator (and uses `min_count=0`), biasing reported monthly and annual emission rates downward and turning all-`NaN` periods into `0.0`. This patch aligns numerator/denominator masks and preserves `NaN` for completely unsolved periods, with a unit test.

### B4-9. `SIL-01` — `GranthamImperial/silicone`
- **Target branch / pinned SHA**: `master` @ `bdf982f527373558dc8f91a38dd1b7cee023b957`
- **License / gate**: BSD-3-Clause; no AI ban.
- **Patch**: [`../oss-audits-4/emissions-lca/patches/SIL-01.patch`](../oss-audits-4/emissions-lca/patches/SIL-01.patch)
- **Patch `sha256sum`**: `bd223d9a844e116034c95fca041fc284dadc4f58b4439825c646b9932b0c9abd`
- **Impact**: At `x == 0` (e.g., net-zero CO₂ in 2050), positive-only infiller DB yields `0.0 * NaN` and silently drops the `2050` row (`columns=[2020]` → `2050=0.0`); negative-only DB raises `ValueError` → `2050=0.0`.
- **One-line repro**: `python3 projects/grid-computation/oss-audits-4/emissions-lca/repros/SIL-01_repro.py`
- **Clean PR title**: `Handle zero values consistently in time_dep_ratio sign classification`
- **Clean PR summary**: In `src/silicone/database_crunchers/time_dep_ratio.py`, sign validation classifies `x == 0` as `"pos"` while ratio multiplication classifies it as `"neg"`, silently dropping net-zero target years via `0.0 * NaN` or raising `ValueError` on single-signed infiller databases. This patch aligns zero handling across both code paths and adds a regression test.

### B4-10. `PUDL-01` — `catalyst-cooperative/pudl`
- **Target branch / pinned SHA**: `main` @ `42715c27a4c5de3fe215e48a7ed96d6e5a08f696`
- **License / gate**: MIT; **`CONTRIBUTING.rst:26-58` LLM policy** (include brief LLM-use disclosure; keep PR small and focused; target `main`).
- **Patch**: [`../oss-audits-4/grid-uc-expansion/patches/PUDL-01.patch`](../oss-audits-4/grid-uc-expansion/patches/PUDL-01.patch)
- **Patch `sha256sum`**: `21d2386f32699acc41b11cff8fd2083a6e2fee3d9065f1b66d984ed46acbd1fd`
- **Impact**: `_core_eia923__monthly_cooling_system_information` multiplies `annual_average_{consumption,discharge,withdrawal}_rate_cubic_feet_per_second` by `cfs_in_gpm = 448.8311688` twice (`201,449.42×` instead of `448.83×`, **`448.831169×`** too large).
- **One-line repro**: `python3 projects/grid-computation/oss-audits-4/grid-uc-expansion/repros/PUDL-01_repro.py`
- **Clean PR title**: `Avoid double-multiplying annual EIA-923 cooling water CFS columns by cfs_in_gpm`
- **Clean PR summary**: `src/pudl/transform/eia923.py` converts `cooling_water_rate_cols` from CFS to GPM once and then multiplies every column ending in `_cubic_feet_per_second` by `cfs_in_gpm` a second time, inflating annual cooling-water consumption, discharge, and withdrawal rates by `448.83×`. This patch removes the duplicate multiplication and adds a unit test checking single-pass conversion.

### B4-11. `GRIDPATH-02` — `sylvan-energy/gridpath`
- **Target branch / pinned SHA**: `develop` @ `6107e220975f0c63240da7ff55969f77850e7032` *(redirect from `blue-marble/gridpath`)*
- **License / gate**: Apache-2.0; target **`develop`**; no root `CONTRIBUTING*` or AI ban.
- **Patch**: [`../oss-audits-4/grid-uc-expansion/patches/GRIDPATH-02.patch`](../oss-audits-4/grid-uc-expansion/patches/GRIDPATH-02.patch)
- **Patch `sha256sum`**: `a7251739a68d4c0b3e35d8f077dcb3e9b1f80b6e4c8d49ed5b06120600ac8487`
- **Impact**: With `hrs_in_tmp={1:4.0, 2:0.25}` and ramps `30, 40 MW` (`70 MW` total vs `100 MW` limit), LHS evaluates to `130.0` (`feasible=False`) instead of `70.0` (`feasible=True`).
- **One-line repro**: `python3 projects/grid-computation/oss-audits-4/grid-uc-expansion/repros/GRIDPATH-02_repro.py`
- **Clean PR title**: `Remove hrs_in_tmp factor from gen_hydro_water MW ramp constraints`
- **Clean PR summary**: `total_ramp_up_constraint_rule` and `total_ramp_down_constraint_rule` in `gridpath/project/operations/operational_types/gen_hydro_water.py` multiply MW ramp variables by `mod.hrs_in_tmp[tmp]` when comparing against MW-denominated limits, falsely flagging feasible ramps whenever `hrs_in_tmp != 1`. This patch removes the `hrs_in_tmp` factor and adds a non-unit-duration regression test.

### B4-12. `TEASER-01` — `RWTH-EBC/TEASER`
- **Hold 22 December 2026**: the inflated value appears only in the model report, not in exported simulations.
- **Target branch / pinned SHA**: `main` @ `92ec587c7cb25837879db52e2cd0cd46763ceaf4`
- **License / gate**: MIT (`License.md` + `setup.py`); no AI ban.
- **Patch**: [`../oss-audits-4/solar-tea-buildings/patches/TEASER-01.patch`](../oss-audits-4/solar-tea-buildings/patches/TEASER-01.patch)
- **Patch `sha256sum`**: `972ada6bf95e16e3c054d128f06f6944472ede2ff55b61f3819198749fd949ee`
- **Impact**: Because `add_residential()` runs `calc_building_parameter()` on construction, true zone sum `9,761.93 W` doubles to `19,523.86 W` (`2.00×`) on the first user call and triples to `29,285.79 W` (`3.00×`) on the second.
- **One-line repro**: `python3 projects/grid-computation/oss-audits-4/solar-tea-buildings/repros/TEASER-01_repro.py`
- **Clean PR title**: `Reset self.sum_heat_load in Building.calc_building_parameter`
- **Clean PR summary**: `Building.calc_building_parameter()` in `teaser/logic/buildingobjects/building.py` resets `area_rt` and `area_gf` to `0` before accumulating zone values but omits `self.sum_heat_load = 0`, compounding building heat load on every repeated call (`PR#522` only reset it in `retrofit_building()`). This patch initializes `self.sum_heat_load = 0` at the start of the method and adds a regression test verifying idempotence.

> **Excluded / Conditional Batch 4 Repos & Strong Runners-Up**
> - **Copyleft / Issue-First / Inactive / Pending-Policy Exclusions from Top 12**: `IndEcol/pymrio` (`PYMRIO-01..02`, **LGPL-3.0**, **issue-first**); `CURENT/andes` (`ANDES-01..04`, **GPL-3.0-or-later**); `energy-modelling-toolkit/Dispa-SET` (`DISPASET-01..04`, **EUPL-1.2**); `jdechalendar/gridemissions` (`GRIDEM-01..03`, MIT, **inactive >2.4 yr**, last pushed `2024-07-25`); `opendsm/eeweather` (`EEW-01..02`, Apache-2.0, **check open `PR#116`** proposing an AI tool policy + DCO `Signed-off-by` before submitting).
> - **Other Verified Permissive Batch 4 Runners-Up** (`oss-audits-4/`): `BW2C-01/02`, `OGE-02`, `SIL-02`, `BIOSTEAM-03/04`, `ELZ-01/04`, `HT-01/02`, `HPLIB-01/02`, `THERMO-02`, `GSEE-01/02`, `GRIDPATH-01/03`, `PUDL-02..04`, and `TEASER-02` (`win.c1` unused caveat). See [`../oss-audits-4/README.md`](../oss-audits-4/README.md) once consolidated.
