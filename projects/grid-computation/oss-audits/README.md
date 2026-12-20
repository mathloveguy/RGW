# Open-Source Climate & Grid Software Audits

Targeted code audits, self-contained reproductions, minimal fixes, and upstream regression tests for high-impact correctness bugs in widely used open-source power-system, solar, renewable-weather, district-heating, hydrogen-network, residential-electrification, and decarbonization planning tools.

> **Upstream submission policy**: No GitHub issues, comments, or pull requests have been opened on any external repository. All `.patch` files and reproductions below are local, verified, ready-to-submit proposals pending explicit owner authorization.

---

## 1. Live Status of Existing Open Upstream PRs

Checked read-only via `gh pr view` on `2026-12-17` (updated `2026-12-20T02:19Z` / `11:19 KST`; no comments posted):

| Repository & PR | Status | Maintainer Response / Action Needed |
| --- | --- | --- |
| [`chengts95/rustpower#18`](https://github.com/chengts95/rustpower/pull/18) — *Fix prepare_qlim rejection when plant condensation empties host active set* | **MERGED** (`mergedAt: 2026-12-19T17:08:48Z` / `2026-12-20 02:08 KST`, merge commit `662024ff`) | Maintainer `chengts95` had commented (`2026-12-16T03:19:56Z`) calling it a corner case outside intended Kron-reduction use as PV/PQ node types are being removed in an unreleased solver, then merged the PR on `2026-12-19T17:08:48Z`. Complete; no further action needed. |
| [`dclee131/PowerFlowCVXRS#4`](https://github.com/dclee131/PowerFlowCVXRS/pull/4) — *Use lower Cholesky factor (.L) in zeta and xi ellipsoid support terms* | **OPEN** (`MERGEABLE`, no review decision, `updatedAt: 2026-12-15T07:04:15Z`) | Zero maintainer comments or review requests to date. |

---

## 2. Audit Summary (16 Verified, Unreported Bugs Across 7 Flagship Libraries)

Eight production repositories were cloned cleanly under `/tmp/rgw_oss/` and audited at pinned upstream `HEAD`:

1. **`PyPSA/PyPSA`** (`master` @ `fe3ff3d7bc567b4c51e6bc747ed79d5b928a6492`) — **3 verified, unreported correctness bugs**.
2. **`e2nIEE/pandapower`** (`develop` @ `9860f086ccfa9b3a578b5a7c5c6a536e832fa183`) — **3 verified, unreported correctness bugs**.
3. **`pvlib/pvlib-python`** (`main` @ `dc8ff6c47911b01d9653ba18e86fdc908c5e3c7c`) — **2 verified, unreported correctness bugs**.
4. **`oemof/oemof-solph`** (`dev` @ `cb22cd570f5d717f02c76d228b8bd07d70691f13`, `v0.6.8a2`) — **2 verified, unreported correctness bugs**.
5. **`e2nIEE/pandapipes`** (`develop` @ `8f845229efd957842e3c524f53a95a59861dd903`, `v0.18.0`) — **2 verified, unreported correctness bugs**.
6. **`PyPSA/atlite`** (`master` @ `def60c45627642836add7736c2592efb211c4e67`, post-`v0.8.0` dev) — **2 verified, unreported correctness bugs**.
7. **`NatLabRockies/OCHRE`** (`main` @ `0bf050355048a92301ece3122f8e5043889ad81c`, `v0.9.2`; both confirmed still present on `dev` @ `92a78e4161eeb26a0a35b96169a37f6f5229a3a0`) — **2 verified, unreported correctness bugs**.
8. **`opendsm/opendsm`** (formerly `openeemeter/eemeter`, `master` @ `55c4da5f5f8ce664c0d365d5834017b53cd68574`) — audited core savings, hourly/daily model, and metric modules; no substantive correctness defect found superior to the 16 findings below.

| ID | Repo & Pinned SHA | Location | Root Cause | Quantified Modeled Distortion | Patch & Upstream Tests |
| --- | --- | --- | --- | --- | --- |
| **PYPSA-01** | `PyPSA/PyPSA` `fe3ff3d7` | `pypsa/statistics/expressions.py:1738` | `statistics.opex()` / `system_cost()` reads port-specific `dynamic[attr + port]` (`p0`/`p1`) instead of reference operational variable `p` (or `p0` for `Link`) used in the LP objective. | On a 24h sector-coupled model: CCGT `Process` default OPEX **+81.8%** (`25,687` vs `14,128 EUR`) and `opex(bus_carrier="AC")` = **`-14,128 EUR`**; heat pump `Link` `opex(bus_carrier="heat")` = **`-5,760 EUR`** (**-420.0%**) distorting `system_cost(bus_carrier="heat")` by **-77.1%**; PEM electrolyzer `opex(bus_carrier="H2")` = **`-4,080 EUR`** (**-168.0%**). | [`pypsa_01_opex_reference_var.patch`](patches/pypsa_01_opex_reference_var.patch) — 163 passed (`test_statistics.py`, `test_collection_statistics.py`) + 28 passed (`test_optimization_expressions_equivalence.py -k opex`) |
| **PYPSA-02** | `PyPSA/PyPSA` `fe3ff3d7` | `pypsa/optimization/constraints.py:2761`, `pypsa/optimization/abstract.py:205,733,774` | `define_store_cycle_constraints` and rolling-horizon `cycles_max` tracking omit `investment_period_weightings.years` in multi-investment-period models, silently relaxing lifetime cycle budgets by period length (e.g. 5–10×). | On a 20-year (`years=[10, 10]`, 8,760 h/yr) solar + gas + 4,000-cycle LFP battery model: battery cycles **6,588.2** times (**1.65×** warranty); fixed-capacity model understates 20-year CO2 and gas OPEX by **1,129.4 ktCO2 (-78.4%)** (`310.6` vs `1,440.0 ktCO2`); capacity-expansion model under-sizes battery capacity (`1,329.6` vs `2,190.0 MWh`) and 20-year cost (`$319.1M` vs `$525.6M`) by **-39.3%**. | [`pypsa_02_cycles_max_multi_invest.patch`](patches/pypsa_02_cycles_max_multi_invest.patch) — 131 passed (`test_lopf_storage.py`, `test_lopf_rolling_horizon.py`) |
| **PYPSA-03** | `PyPSA/PyPSA` `fe3ff3d7` | `pypsa/optimization/optimize.py:1371-1375` | `post_processing()` for `transmission_losses=True` hardcodes `"Line-loss"` (omitting `"Transformer-loss"`) and uses raw `+= losses / 2` across full DataFrames instead of `_set_dynamic_data` on `sns`, wiping earlier rolling-horizon windows and inactive branches to `NaN`. | On a 24h 380/110 kV substation (`82.92 MWh` true losses): **100%** of transformer losses (`44.965 MWh`) dropped (`p0+p1 = 0`), breaking `statistics.energy_balance()` conservation by `+44.965 MWh`; inactive line gets **24/24 NaNs**. On 12h rolling horizon (`horizon=6, overlap=2`): **8/12 (67%)** line flow snapshots become `NaN`, under-reporting grid losses by **-80.3%** (`7.928` vs `40.308 MWh`). | [`pypsa_03_transmission_losses_postproc.patch`](patches/pypsa_03_transmission_losses_postproc.patch) — 12 passed (`test_transmission_losses.py`, `test_lopf_losses.py`) |
| **PP-01** | `e2nIEE/pandapower` `9860f086` | `pandapower/build_gen.py:155-178` | `_check_gen_vm_limits()` (a) writes `NaN` from `net.gen.max_vm_pu`/`min_vm_pu` into `ppc["bus"]`, which `_replace_nans_with_default_limits()` replaces with `2.0 / 0.0 pu` (disabling `net.bus` limits on all other gen buses), and (b) indexes LHS by `~v_max_bound` and RHS by `~v_min_bound` on line 174. | IEEE 14-bus hits **`1.08438 pu`** (`+0.02438 pu` over `1.06` bus limit); IEEE 39-bus hits **`1.09086 pu`** (`+0.03086 pu`); IEEE 118-bus resets **52/53** gen buses to `2.0 pu` and diverges (`OPFNotConverged`). Line 174 silently swaps Gen 1's `min_vm_pu=1.05` onto Gen 0's bus on IEEE 14-bus (Gen 1 drops to `1.02877 pu`) and crashes IEEE 30-bus with `ValueError`. | [`pandapower_01_opf_gen_vm_limits.patch`](patches/pandapower_01_opf_gen_vm_limits.patch) — 122 passed (`test/opf/`, 57 skipped for optional Julia/PowerModels) |
| **PP-02** | `e2nIEE/pandapower` `9860f086` | `pandapower/pf/runpp_3ph.py:340-342,463-473`, `pandapower/pd2ppc_zero.py:490-532` | Before extracting `res_ext_grid_3ph` / `res_bus_3ph`, `runpp_3ph` subtracts negative-sequence `(gs_eg, bs_eg)` from **both** `ppci2` and `ppci0` instead of zero-sequence `(gs_eg0, bs_eg0)` from `ppci0`. Residual shunt multiplies reported `I0` by `Z0_eg / Z2_eg`, independent of `s_sc_max_mva`. | On a 0.4 kV LV feeder (`x0x_max=3.0, r0x0_max=0.5`, 80/10/10 kW unbalanced load), even at `s_sc=10,000 MVA`: `res_ext_grid_3ph` reports `[+141.8, +28.9, -58.1] kW` vs true `[+93.3, +9.7, +9.7] kW` (**+52% / +199% / -696%**, fabricating `-58.1 kW` reverse flow). On CIGRE LV (`YNyn`, five 15 kW 1-ph EV/HP loads): `[+23.7, +2.3, -26.0] kW` (**+7.6% to -10.2%**). | [`pandapower_02_3ph_zero_seq_ext_grid.patch`](patches/pandapower_02_3ph_zero_seq_ext_grid.patch) — 201 passed (`test/loadflow/test_runpp_3ph.py`, `test/shortcircuit/`) |
| **PP-03** | `e2nIEE/pandapower` `9860f086` | `pandapower/results_branch.py:411` | `_get_trafo_results_3ph(..., trafo_loading="power")` divides `(3, n_trafos)` by `sn_mva.values[:, np.newaxis]` of shape `(n_trafos, 1)` instead of 1D `(n_trafos,)`. | Crashes with `ValueError` for any `n_trafos not in {1, 3}` (e.g. CIGRE MV). For `n_trafos == 3` (**CIGRE LV**: `0.50 / 0.15 / 0.30 MVA`), silently broadcasts `(3,3)/(3,1)`: reports Trafo R0-R1 at **`322.00%`** (true `117.86%`, `+204.14 pp`) and **hides an actual thermal overload** on Trafo I0-I1 (true **`105.47%`** reported as **`79.72%`**, Phase A `31.64%`). | [`pandapower_03_3ph_trafo_loading_power.patch`](patches/pandapower_03_3ph_trafo_loading_power.patch) — 38 passed (`test/loadflow/test_runpp_3ph.py`) |
| **PVLIB-01** | `pvlib/pvlib-python` `dc8ff6c4` | `pvlib/singlediode.py:186-190` | `bishop88(..., gradients=True)` omits the chain-rule factor `d(1 - Vd/Vbr)/dVd = -1/Vbr` in both `grad_i_brk` and `grad2i_brk` (dimensionally inconsistent: adds Volts to dimensionless ratios). | Cell reverse bias (`Vd=-10 V`, `Vbr=-15 V`, `a=2e-3`): `dI/dVd` off **5.34×** (`-0.166017` vs `-0.031106`), `d2P/dV/dVd` off **116.98×** (`-19.227162` vs `-0.164357`), Newton reverse-bias solve degrades **3 → 13 iterations**. 60-cell module forward bias (`Vbr=-900 V`, `a=0.1`, `IL=1.0 A`): flips `dI/dV` sign (`+0.025233` vs `-0.005471 A/V`) and shifts `bishop88_mpp` across **all 3 solvers (`newton`, `brentq`, `chandrupatla`)** by **`+2.060 V`** and **`-5.144%`** `P_mp` (`23.391` vs `24.660 W`). | [`pvlib_01_bishop88_breakdown_gradients.patch`](patches/pvlib_01_bishop88_breakdown_gradients.patch) — 569 passed (`test_singlediode.py`, `test_pvsystem.py`, `test_modelchain.py`) |
| **PVLIB-02** | `pvlib/pvlib-python` `dc8ff6c4` | `pvlib/modelchain.py:746-749` | `ModelChain.pvwatts_inverter()` passes `self.results.dc` directly to `self.system.get_ac('pvwatts', ...)` without extracting `'p_mp'` when `dc_model` (`'cec'`, `'desoto'`, `'sapm'`, `'pvsyst'`) returns a `DataFrame` (or tuple of `DataFrame`s), contradicting `ModelChainResult.ac: Optional[pd.Series]`. | Clear-sky Phoenix 3.1 kW CEC system (`pdc0=3500 W`): returns 7-column `DataFrame` feeding `v_oc`/`v_mp`/`i_sc`/`i_mp` Volts & Amps into `inverter.pvwatts` as Watts — single-array creates `4.493 kWh` fake AC in `v_oc` + `3.511 kWh` in `v_mp` (**`+43.8%`** vs true `18.282 kWh` if summed); E/W multi-array creates `9.271 kWh` in `v_oc` + `7.300 kWh` in `v_mp` (**`+88.5%`** vs true `18.727 kWh`). | [`pvlib_02_modelchain_pvwatts_inverter.patch`](patches/pvlib_02_modelchain_pvwatts_inverter.patch) — 569 passed (`test_singlediode.py`, `test_pvsystem.py`, `test_modelchain.py`) |
| **OEMOF-01** | `oemof/oemof-solph` `cb22cd57` | `src/oemof/solph/flows/_invest_non_convex_flow_block.py:225-289`, `src/oemof/solph/flows/_shared.py:364-372` | `InvestNonConvexFlowBlock` McCormick linearization (`status_nominal`) and `_factors_for_gradient_terms()` use only `self.invest[i, o, p]` and `investment.maximum[p]`, omitting `Investment.existing[p]` and active prior-period `investment.relevant_periods(p)`. | 24h brownfield grid (HiGHS): Case A (60 MW existing CCGT vs 100 MW coal) abandons existing CCGT (`0` vs `1,380 MWh`), inflating emissions by **`+717.60 tCO2/day` (+104.5%)** (`1,404.0` vs `686.4 tCO2/day`) and cost by **`+33,000 EUR/day` (+43.3%)**; Case B (100 MW peak, 60 MW existing) forces **`100.0 MW`** new build vs **`40.0 MW`** (**`+60.0 MW` / `+150.0%`** phantom CAPEX). | [`oemof_01_invest_nonconvex_existing.patch`](patches/oemof_01_invest_nonconvex_existing.patch) — 159 passed (`test_flows/`, `test_components/`, `test_constraints/`, `test_models.py`, `test_scripts/test_solph/{test_generic_chp,test_status_variable,test_non_convex_investment_offset}`) |
| **OEMOF-02** | `oemof/oemof-solph` `cb22cd57` | `src/oemof/solph/components/_generic_chp.py:500-536` | Incomplete v0.6 `custom_properties` migration: `_H_L_FG_min_rule` (Eq. 9, `H_L_FG_min_def`) and `_Q_min_res_rule` (Eq. 11, `Q_min_res`) still check `getattr(..., "H_L_FG_share_min", None)` and read `.Q_CW_min[t]` as attributes instead of `custom_properties[...]`, silently skipping all motoric CHP minimum-heat constraints (`0/T`). | 24h district heating (20 MWₑ motoric ICE CHP + COP 3.5 heat pump, HiGHS): builds **`0/24`** Eq. 9/11 constraints, silently vanishing **`146.29 MWh_th/day`** waste heat during 12 low-heat hours → **`+240.00 MWh/day` (+100%)** phantom CHP electricity, **`+571.43 MWh/day` (+100%)** excess natural gas, **`-48.00 MWh_th/day` (-79.2%)** heat-pump crowding-out, **`+113.37 tCO2/day` (+96.1%)** (`231.40` vs `118.02 tCO2/day`). | [`oemof_02_generic_chp_motoric_constraints.patch`](patches/oemof_02_generic_chp_motoric_constraints.patch) — 159 passed (same suite as OEMOF-01) |
| **PANDAPIPES-01** | `e2nIEE/pandapipes` `8f845229` | `src/pandapipes/pf/derivative_toolbox.py:77-78`, `derivative_toolbox_numba.py:100,113`, `result_extraction.py:96-100,125-132,168-172` | Under reversed gas flow (`mdot < 0`, `FROM_NODE_T_SWITCHED == 1`), `derivatives_hydraulic_comp_{np,numba}` uses uncorrected `FROM_NODE` so `tm = T_out`; `get_branch_results_gas*` swaps endpoint `t_from`/`t_to`; `get_gas_vel_numba` ignores `FROM_NODE_T_SWITCHED`. | 20 km DN300 H₂ pipeline (50 bar, 80 °C inlet, 10 °C soil, 2 kg/s, `mode="bidirectional"`): reversing pipe orientation distorts pressure drop **`0.965948 → 0.863230 bar` (-10.63%)**, breaks mass continuity `rho*A*v/mdot` (`1.2358`/`0.8092` NumPy; `1.0000`/`0.8092` Numba), and creates **`23.53%`** Numba vs NumPy `v_from` mismatch. Looped 3-node H₂ ring shifts branch mass flow **`+2.88%`** (`1.483448 → 1.526221 kg/s`). | [`pandapipes_01_gas_reverse_flow_temperature.patch`](patches/pandapipes_01_gas_reverse_flow_temperature.patch) — full upstream suite **651 passed, 0 failed** (2 skipped, 4 xfailed, 1 xpassed) |
| **PANDAPIPES-02** | `e2nIEE/pandapipes` `8f845229` | `src/pandapipes/create.py:469` | `create_pipe()` defaults `text_k=0` (0 K / -273.15 °C) instead of `text_k=None`, contradicting its own docstring (line 489) and all 3 sibling constructors (`create_pipes`, `create_pipe_from_parameters`, `create_pipes_from_parameters`), silently ignoring `pipeflow(..., ambient_temperature=...)` for all 66 `ISOPLUS_DRE*` district heating standard types. | Pandapipes' own circular DH tutorial (`ISOPLUS_DRE100_STD`, 85 °C supply, 300 kW demand, 10 °C soil): network heat loss **`140.24 kW` (`31.9%`)** vs true **`25.78 kW` (`7.9%`)** → **`5.44×` (`+443.9%`, `+114.46 kW`)**; plant heat supply **`+35.1%`** (`440.24` vs `325.78 kW`); pump mass flow **`+20.1%`** (`3.8303` vs `3.1881 kg/s`); Consumer C supply **`-4.71 K`** (`78.55` vs `83.25 °C`). | [`pandapipes_02_create_pipe_text_k_zero_default.patch`](patches/pandapipes_02_create_pipe_text_k_zero_default.patch) — full upstream suite **651 passed, 0 failed** (2 skipped, 4 xfailed, 1 xpassed) |
| **ATLITE-01** | `PyPSA/atlite` `def60c45` | `atlite/pv/irradiation.py:84-105` | `DiffuseHorizontalIrrad(..., clearsky_model="enhanced")` feeds `ds["temperature"]` in **Kelvin** (`~293 K`) directly into Reindl et al. (1990) Eq. (2) (parameterized in **°C**) and omits `fmin(1.0, ...)` on `k >= 0.78`; auto-selected by default when `clearsky_model=None` on GHI datasets with `temperature` and `humidity`. | At `40°N`, `alt=35°`, `T=20°C (293.15 K)`, `rh=0.50`, `CSi` `latitude_optimal`: clear sky (`k=0.80`) hits **`125.4%` diffuse** (vs `30.0%`), **`-203.0 W/m²` negative direct sunlight** (vs `+559.6`), slashing POA **`-47.1%`** (`603.7` vs `1,141.5 W/m²`) and PV CF **`-41.9%`** (`0.5015` vs `0.8626`); partly cloudy (`k=0.50`) hits `10.0%` floor (vs `60.6%`), inflating direct **`+128.3%`** and PV CF **`+26.0%`**. | [`atlite_01_reindl_enhanced_kelvin.patch`](patches/atlite_01_reindl_enhanced_kelvin.patch) — full upstream suite **167 passed, 38 skipped, 0 failed** |
| **ATLITE-02** | `PyPSA/atlite` `def60c45` | `atlite/pv/orientation.py:273-330` | `SurfaceOrientation` has 3 tracking bugs: (1) `tracking="horizontal"` computes `arcsin(sin(R)/sin(|R|))` → `0/0 = NaN` at `R=0` (solar noon); (2) `tracking="tilted_horizontal"` computes `surface_slope` *before* the `±pi` quadrant shift; (3) `tracking="dual"` leaves `surface_slope`/`surface_azimuth` unupdated (`0°`) and scalar `cosincidence=1.0`. | (1) Horizontal N-S tracker at noon: `cosincidence=NaN`, POA **`-88.9%`** (`100.0` vs `900.0 W/m²`), PV CF **`-89.5%`**, `SAM_parabolic_trough` CSP (SH noon) **`-100.0%`** (`0.0000` vs `0.5848`). (2) Tilted-horizontal (`30°` tilt, `alt=5°`, `az=0°`): `slope=30.0°` vs **`150.0°`** (`-120.0°` err, sky view **`13.93×`**). (3) Dual (`alt=20°`, Hay-Davies): ground albedo **`-100.0%`** (`0.00` vs `34.54 W/m²`). | [`atlite_02_tracking_orientation.patch`](patches/atlite_02_tracking_orientation.patch) — full upstream suite **167 passed, 38 skipped, 0 failed** |
| **OCHRE-01** | `NatLabRockies/OCHRE` `0bf05035` (`main` `v0.9.2`; also `dev` `92a78e41`) | `ochre/Equipment/Equipment.py:203-221` | `Equipment.run_zip()` swaps `zip_p` and `zip_q` (`reactive_kvar` uses `zip_p`, `electric_kw` uses `zip_q`), AND `Equipment.update_inputs()` silently drops external `schedule_inputs={"Voltage (-)": v}` documented in `ControllerIntegration.rst:221`. | Direct `run_zip()` on ASHP Heater (`P0=3.0 kW`, `pf=0.84`): at `0.95 / 1.05 p.u.`, P changes **`-25.56% / +32.94%`** vs true **`-2.12% / +2.48%`** (**`12.1×–13.3×`** error). Whole dwelling (`bldg0112631-up11`, Denver Jan 15): unpatched gives **`0.00%`** change (`40.585 kWh`, `24.591 kVARh`) vs patched **`-2.49% / +2.86%`** kWh (`CVR_P=0.50`) and **`-22.35% / +29.05%`** kVARh (`CVR_Q=4.47`). | [`ochre_01_zip_voltage_model.patch`](patches/ochre_01_zip_voltage_model.patch) — **15 passed, 0 failed** on `main` (`test_zip_voltage.py`, `test_ashp_lockout.py`); **274 passed, 1 skipped, 0 failed** on `dev` (`-m "not golden"`) |
| **OCHRE-02** | `NatLabRockies/OCHRE` `0bf05035` (`main` `v0.9.2`; also `dev` `92a78e41`) | `ochre/Equipment/HVAC.py:1192-1227` | In ideal-capacity mode (`time_res >= 5 min` or 4-speed variable-speed HP), `ASHPHeater.update_internal_control()` computes `hp_capacity` and `er_capacity = capacity_ideal - hp_capacity` *before* enforcing `hp_lockout_temp`, shutting off **both** HP and ER backup (`'Off'`) whenever `0 < capacity_ideal <= hp_capacity_max` below lockout. | Unmodified `BEopt_example.xml` (Denver Dec 30–31, `0°F` lockout): `4/9` lockout steps turn `'Off'` (`20.804°C` sag, `8.605` vs `4.681 kW` ER spike, `0.1256` vs `0.0000 C-h` unmet). `bldg0112631-up11` (Jan 1–14, `30°F` switchover): **`258/669` (`38.6%`)** lockout steps turn `'Off'`, inflating whole-home peak **`+43.0%`** (`12.716` vs `8.894 kW`), HVAC peak **`+25.1%`** (`10.645` vs `8.508 kW`), and unmet heating **`3.034`** vs **`0.000 C-h`**. | [`ochre_02_ashp_lockout_ideal_capacity.patch`](patches/ochre_02_ashp_lockout_ideal_capacity.patch) — **15 passed, 0 failed** on `main`; **274 passed, 1 skipped, 0 failed** on `dev` (`-m "not golden"`) |

---

## 3. Detailed Technical Notes & Deduplication

### PYPSA-01 — `statistics.opex()` / `system_cost()` port-variable corruption
- **Mechanism**: In `pypsa/statistics/expressions.py:1738`, `opex()` loops over `ports` and reads `c.dynamic[attr + port]` (e.g., `p0` or `p1`). However, `define_objective()` applies `marginal_cost` strictly to the component's reference operational variable `p` (`Process-p` and `Link-p`, both populated into `c.dynamic["p"]` by `n.optimize()`). On any `Process` with `rate0 != -1` (e.g., a 55%-efficient gas CCGT where `p0 = -p / 0.55`), even a default `n.statistics.opex()` multiplies `marginal_cost` by `p0` instead of `p`. When filtering by output `bus_carrier` (e.g., `bus_carrier="heat"` for a COP 3.2 heat pump or `bus_carrier="H2"` for an electrolyzer), `at_port` selects `p1 = -eff * p0`, returning a **negative** OPEX scaled by `-eff`.
- **Fix**: For `Process` and `Link` when `attr == "p"`, read `c.dynamic[attr]` (`dynamic["p"]`) regardless of which port matched `bus_carrier`, falling back to `c.dynamic["p0"]` only when `c.dynamic["p"]` is empty (e.g., legacy or non-optimized power-flow `Link` networks). This restores exact parity with `n.optimize.expressions.opex()` and the LP objective.
- **Deduplication**: Checked open & closed `PyPSA/PyPSA` issues/PRs (`opex bus_carrier`, `opex at_port`, `opex Link`, `opex Process`, latest 15 issues/PRs). `#1380` (closed) addressed bidirectional DC links canceling signed `p0`, and `#1935` is an unrelated feature request. Unreported.

### PYPSA-02 — `Store.cycles_max` omits `investment_period_weightings.years`
- **Mechanism**: `define_store_cycle_constraints()` (`pypsa/optimization/constraints.py:2761`) computes cumulative discharge using `eh = n.optimize._window.subset(sns).snapshot_weightings("stores")` without multiplying by `n.investment_period_weightings.years` when `n._multi_invest` is True (unlike `define_total_supply_constraints` at `constraints.py:3035` for `e_sum_max`/`e_sum_min` and CO2 `primary_energy` constraints). Rolling-horizon tracking in `pypsa/optimization/abstract.py:774` (`n.snapshot_weightings.stores.loc[done]`) similarly omits period year weightings for `cycles_max`. Note that `StorageUnit` is deprecated for PyPSA 2.0 in favor of `Store`.
- **Fix**: Apply `apply_period_weighting(eh, n.investment_period_weightings.years)` when `n._multi_invest` in `define_store_cycle_constraints()`, and extend `_energy_weightings(n, col="stores")` in `abstract.py` to weight rolling-horizon `cycles_max` deductions consistently.
- **Deduplication**: Checked open & closed `PyPSA/PyPSA` issues/PRs for `cycles_max` (including PRs `#2006` and `#2061`, and latest PR `#2284` which addresses `primary_energy` rolling horizon). PR `#2006` explicitly specified that `cycles_max` applies once across all investment periods like `e_sum_max`, confirming the missing `years` weighting is an oversight. Unreported.

### PYPSA-03 — `post_processing()` transmission-loss accounting & `NaN` corruption
- **Mechanism**: `pypsa/optimization/optimize.py:1371-1375` checks only `if "Line-loss" in n.model.variables:` (ignoring `"Transformer-loss"`, even though `define_loss_variables()` creates loss variables for every component in `n.passive_branch_components = {"Line", "Transformer"}`) and executes `n.c.lines.dynamic.p0 += losses / 2`. Because pandas `+=` aligns on the union of indices/columns and introduces `NaN` for missing entries, (1) any earlier window in `optimize_with_rolling_horizon` is overwritten with `NaN`, and (2) any inactive branch (`active=False` or not built in an investment period) gets `NaN` flows.
- **Fix**: Iterate over `n.passive_branch_components`, read `f"{c_name}-loss"` if present in `n.model.variables`, and update `p0`/`p1` on `sns` via `_set_dynamic_data(n, c_name, attr, c.dynamic[attr].loc[sns].add(losses / 2, fill_value=0.0))`. Verified across single-horizon, rolling horizon (`overlap > 0`), inactive branches, stochastic scenarios, and multi-investment periods (`model_snapshot_index="multiindex"` and `"flat"`).
- **Deduplication**: Checked open & closed `PyPSA/PyPSA` issues/PRs (`Transformer-loss`, `transmission_losses post_processing`, `rolling_horizon transmission_losses`, `#1819` stochastic crash, `#2258` secant flow bound). Unreported.

### PP-01 — `_check_gen_vm_limits()` `NaN` wipeout & `~v_max_bound` mask bug
- **Mechanism**: In `pandapower/build_gen.py:155-178`, whenever `net.gen` has a `max_vm_pu` or `min_vm_pu` column (created automatically when setting a limit on a single generator), `NaN` values on all other generators are written directly into `ppc["bus"][gen_buses, VMAX/VMIN]`, where `_replace_nans_with_default_limits()` replaces them with `2.0 / 0.0 pu`. Separately, line 174 writes `ppc["bus"][gen_buses[~v_max_bound], VMIN] = ...[~v_min_bound]` — using `~v_max_bound` instead of `~v_min_bound` on the LHS.
- **Fix**: Convert `gen_max_vm`/`gen_min_vm` cleanly with `to_numpy(dtype=float, na_value=np.nan)[gen_is]`, filter `valid_max = ~np.isnan(gen_max_vm) & ~v_max_bound` (and `valid_min` analogously using `~v_min_bound`), and enforce tighter limits via `np.fmin.at` / `np.fmax.at` (correctly handling `NaN` bus limits and multiple generators sharing one bus).
- **Deduplication**: Checked open & closed `e2nIEE/pandapower` issues/PRs (`_check_gen_vm_limits`, `gen max_vm_pu nan`, `v_max_bound`, `#1178`, latest 15 issues/PRs). Unreported.

### PP-02 — `runpp_3ph()` zero-sequence external-grid admittance mismatch
- **Mechanism**: In `pandapower/pf/runpp_3ph.py:463-473`, post-convergence external-grid power extraction removes the source shunt from `ppci0` and `ppci2` by subtracting `(gs_eg, bs_eg)` (from `_add_ext_grid_sc_impedance(net, ppci2)`) from **both** matrices. Because `ppci0` actually contains the zero-sequence admittance `(gs_eg0, bs_eg0)` built from `x0x_max` and `r0x0_max` in `pd2ppc_zero.py`, a residual shunt `Y0_eg - Y2_eg` remains in `y_0_pu`. Since `V0_slack = -Z0_eg * I0_eg`, the error scales by `Z0_eg / Z2_eg` independent of `s_sc_max_mva`.
- **Fix**: Factor `_get_ext_grid_sc_admittance_zero(net, ppc)` out of `_add_ext_grid_sc_impedance_zero` in `pandapower/pd2ppc_zero.py`, retrieve `(eg_buses_0, gs_eg0, bs_eg0)` in `runpp_3ph.py`, and subtract/restore `(gs_eg0, bs_eg0)` on `ppci0["bus"][eg_buses_0, :]` and `(gs_eg, bs_eg)` on `ppci2["bus"][eg_buses_0, :]`.
- **Deduplication & nearby PR note**: Checked open & closed issues/PRs (`runpp_3ph ext_grid`, `x0x_max`, `gs_eg`, latest 15 issues/PRs). Nearby open PR `e2nIEE/pandapower#3405` (closing `#3402`) fixes bus shunt overwrite at the `ext_grid` bus by reading `_get_ext_grid_sc_admittance(net, ppci2)`, but does **not** touch `pd2ppc_zero.py` or lines 463–473 of `runpp_3ph.py` and leaves the `ppci0 -= gs_eg` sequence mismatch unfixed. Unreported.

### PP-03 — `_get_trafo_results_3ph(..., trafo_loading="power")` shape broadcast bug
- **Mechanism**: In `pandapower/results_branch.py:411`, `ld_trafo` has shape `(3, n_trafos)` (matching line 408 `"current"` and line 419 `parallel`/`df`), but line 411 divides by `net["trafo"]["sn_mva"].values[:, np.newaxis]` of shape `(n_trafos, 1)`.
- **Fix**: Remove `[:, np.newaxis]` so `net["trafo"]["sn_mva"].values` broadcasts along axis 1 across transformers.
- **Deduplication**: Checked open & closed `e2nIEE/pandapower` issues/PRs (`trafo_loading power 3ph`, `_get_trafo_results_3ph`, latest 15 issues/PRs). Unreported.

### PVLIB-01 — `bishop88(..., gradients=True)` missing `-1 / breakdown_voltage` chain-rule factor
- **Mechanism**: In `pvlib/singlediode.py:186-190`, `bishop88()` evaluates the Bishop (1988) avalanche breakdown term `i_brk = -(Vd / R_sh) * a * (1 - Vd / V_br)^(-m)`. When differentiating `u(Vd) = 1 - Vd / V_br` with respect to `Vd`, the chain rule yields `du/dVd = -1 / V_br`. However, `grad_i_brk` computes `u^(-m) + (-m) * Vd * u^(-m-1)` (omitting `du/dVd`, adding Volts to a dimensionless ratio) and `grad2i_brk` likewise omits `du/dVd` on the first term and `(du/dVd)^2` on the second term. Because `bishop88_mpp()` solves `dP/dVd = 0` using `bishop88(..., gradients=True)`, the bug corrupts not only reverse-bias Newton convergence (`bishop88_i_from_v`) but also **all three** `bishop88_mpp` solvers (`newton`, `brentq`, `chandrupatla`) whenever `breakdown_factor > 0`.
- **Fix**: Introduce `brk_dterm = -1.0 / breakdown_voltage`, multiply the derivative terms by `brk_dterm` in `grad_i_brk` and by `2 * brk_dterm` and `brk_dterm ** 2` in `grad2i_brk`. Add finite-difference gradient and module-level MPP regression tests in `tests/test_singlediode.py`.
- **Deduplication**: Checked open & closed `pvlib/pvlib-python` issues/PRs (`bishop88 breakdown`, `grad_i_brk`, `bishop88 gradients`, `#1757`, `#1820`, `#1821`, `#2718`, `#3024`, latest 15 issues/PRs). Open issue `#1757` noted Newton convergence issues near breakdown without identifying the missing `-1/Vbr` chain rule; open PR `#3024` only touches `resistance_shunt=np.inf` bracketing. Unreported.

### PVLIB-02 — `ModelChain.pvwatts_inverter()` returns multi-column `DataFrame` on non-PVWatts DC models
- **Mechanism**: In `pvlib/modelchain.py:746-749`, `pvwatts_inverter()` passes `self.results.dc` directly to `self.system.get_ac('pvwatts', self.results.dc)`. When paired with a single-diode or SAPM DC model (`dc_model='cec'`, `'desoto'`, `'sapm'`, `'pvsyst'`), `self.results.dc` is a 7-column `pd.DataFrame` (`i_sc`, `v_oc`, `i_mp`, `v_mp`, `p_mp`, `i_x`, `i_xx`) — or a tuple of `DataFrame`s for multi-array systems — rather than a `pd.Series` of DC power. `inverter.pvwatts()` applies its efficiency curve element-wise to every column, returning a `DataFrame` (contradicting `ModelChainResult.ac: Optional[pd.Series]` and `_check_dc_voltage()`) whose `v_oc`/`v_mp`/`i_sc`/`i_mp` columns silently feed Volts and Amperes into the inverter model as Watts.
- **Fix**: Inside `ModelChain.pvwatts_inverter()`, extract `p_dc` via an inline `isinstance` check (`tuple(dc['p_mp'] if isinstance(dc, pd.DataFrame) else dc for dc in self.results.dc)` for tuples, `self.results.dc['p_mp']` for single `pd.DataFrame`, else `self.results.dc`) before calling `self.system.get_ac('pvwatts', p_dc)`, preserving `Series` inputs unchanged. Add single-array and multi-array regression tests in `tests/test_modelchain.py`.
- **Deduplication**: Checked open & closed `pvlib/pvlib-python` issues/PRs (`pvwatts_inverter`, `pvwatts DataFrame`, `#998`, `#1150`, `#1761`, `#2981`, latest 15 issues/PRs). Closed PR `#987` concerned `pvwatts_losses()` (a separate method), not `pvwatts_inverter()`. Unreported.

### OEMOF-01 — `InvestNonConvexFlowBlock` omits `Investment.existing` and prior-period investments
- **Mechanism**: In `src/oemof/solph/flows/_invest_non_convex_flow_block.py:225-289`, the McCormick linearization constraints (`_linearised_investment_constraint_{1,2,3}`) for `status_nominal = status * total_capacity` use only `self.invest[i, o, p]` and `investment.maximum[p]`, and `src/oemof/solph/flows/_shared.py:364-372` (`_factors_for_gradient_terms`) likewise uses only `block.invest[i, o, period_of_step]`. Unlike `InvestmentFlowBlock._total_capacity_rule` (`_investment_flow_block.py:385-398`), both omit `investment.existing[p]` and active investments from `investment.relevant_periods(p)`. Because `minimum_flow_constraint` and `maximum_flow_constraint` bound `m.flow` by `status_nominal`, `existing` capacity on any flow combining `Investment` and `NonConvex` is silently locked to zero output unless new capacity is purchased.
- **Fix**: Add `_total_capacity(self, i, o, p)` and `_max_total_capacity(self, i, o, p)` on `InvestNonConvexFlowBlock` (summing over `investment.relevant_periods(p)` plus `investment.existing[p]`), use them in `_linearised_investment_constraint_{1,2,3}` and `_factors_for_gradient_terms`, and add regression tests in `tests/test_flows/test_non_convex_flow.py`. Verified across brownfield dispatch, partial expansion, gradient limits, multi-period `investment_times` with `lifetime`, and `Investment(nonconvex=True, offset=...)`.
- **Deduplication**: Checked open & closed `oemof/oemof-solph` issues/PRs (`InvestNonConvexFlowBlock`, `existing nonconvex`, `status_nominal`, latest 20 issues/PRs including `#1365`, `#1366`, `#1370`). Unreported.

### OEMOF-02 — `GenericCHPBlock` silently drops motoric CHP Eq. 9 & Eq. 11 under `custom_properties`
- **Mechanism**: During the v0.6 migration from `custom_attributes` to `custom_properties` (PR `#1231`), `src/oemof/solph/components/_generic_chp.py:500-536` was left unmigrated in `_H_L_FG_min_rule` (Eq. 9, `H_L_FG_min_def`) and `_Q_min_res_rule` (Eq. 11, `Q_min_res`): both check `getattr(list(n.fuel_input.values())[0], "H_L_FG_share_min", None)` and read `.H_L_FG_share_min[t]` / `.Q_CW_min[t]` as object attributes rather than keys in `.custom_properties`. Under the documented v0.6 `custom_properties` API, `getattr(...)` returns `None`, so both rules return `Constraint.Skip` at every timestep (`0/T` constraints built), removing the thermodynamic lower bound on coupled heat output (`Q >= H_F - P - H_L_FG_min - Q_CW_min`) for motoric CHP plants.
- **Fix**: Read `fuel_flow.custom_properties.get("H_L_FG_share_min")` and `heat_flow.custom_properties["Q_CW_min"][t]` in `_H_L_FG_min_rule` and `_Q_min_res_rule` (which remains backward-compatible with deprecated `custom_attributes` because `Flow.__init__` copies `custom_attributes` into `custom_properties`). Add a motoric CHP regression test in `tests/test_scripts/test_solph/test_generic_chp/test_generic_chp.py`.
- **Deduplication**: Checked open & closed `oemof/oemof-solph` issues/PRs (`GenericCHP`, `H_L_FG_share_min`, `Q_CW_min`, `custom_properties`, `#1231`, latest 20 issues/PRs). Unreported.

### PANDAPIPES-01 — Reversed-flow compressible gas/H₂ temperature bugs in solver & result extraction
- **Mechanism**: When compressible gas flows opposite to a pipe's topological orientation (`mdot < 0`, `IdxBranch.FROM_NODE_T_SWITCHED == 1`), `FROM_NODE` is the outlet node (at temperature `TOUTINIT`) and `TO_NODE` is the inlet node (at `node_pit[to_node, TINIT]`):
  1. `derivatives_hydraulic_comp_np` (`src/pandapipes/pf/derivative_toolbox.py:77-78`) and `derivatives_hydraulic_comp_numba` (`src/pandapipes/pf/derivative_toolbox_numba.py:100,113`) compute mean temperature `tm = (node_pit[from_nodes, TINIT] + TOUTINIT) / 2` using the uncorrected `FROM_NODE`, yielding `(T_out + T_out) / 2 = T_out` instead of `(T_in + T_out) / 2` and breaking topological orientation invariance in `mode="bidirectional"`.
  2. In `src/pandapipes/pf/result_extraction.py`, `get_branch_results_gas` (lines 96–100) and `get_branch_results_gas_numba` (lines 125–132, `allow_2d` branch, which also used `hasattr` instead of `getattr(..., False)`) assign `t_from = node_pit[to_nodes, TINIT]` while keeping `t_to = TOUTINIT` (swapping endpoint temperatures), while `get_gas_vel_numba` (lines 168–172, default backend) ignores `FROM_NODE_T_SWITCHED` completely — violating mass continuity `rho(p, T) * A * v = mdot` and causing Numba vs NumPy divergence.
- **Fix**: Use `get_from_nodes_corrected(branch_pit)` / `BRANCH_FROM_NODE_T_SWITCHED` in `derivatives_hydraulic_comp_{np,numba}`, assign `t_from = TOUTINIT` and `t_to = node_pit[to_nodes, TINIT]` when `FROM_NODE_T_SWITCHED != 0` in `get_branch_results_gas`, `get_branch_results_gas_numba`, and `get_gas_vel_numba`, and add 6 parametrized regression tests in `src/pandapipes/test/pipeflow_internals/test_pipeflow_modes.py`.
- **Deduplication**: Checked latest 20 open issues/PRs and all-state searches (`FROM_NODE_T_SWITCHED`, `derivatives_hydraulic_comp`, `get_branch_results_gas`, `get_gas_vel`, `reverse`, `orientation`, `bidirectional`). Merged PR `#647` introduced `FROM_NODE_T_SWITCHED` without updating these sites; merged PR `#880` only added `normal_z`; open PR `#886` only refactors backend dispatch. Unreported.

### PANDAPIPES-02 — `create_pipe()` defaults `text_k=0` (0 K) instead of `None`
- **Mechanism**: In `src/pandapipes/create.py:469`, `create_pipe()` defines `text_k=0` instead of `text_k=None`, contradicting both its own docstring (line 489: `default None, will be set equal to the net ambient temperature`) and all three sibling functions (`create_pipes`, `create_pipe_from_parameters`, `create_pipes_from_parameters`). Because `Pipe.register_pit_branch_entries()` (`pipe_component.py:172`) substitutes `ambient_temperature` only where `np.isnan(text_vals)`, `0.0` is kept literally as **0 K (-273.15 °C)** for every pipe created with `create_pipe()` using any of the 66 `ISOPLUS_DRE*` district heating standard types (`u_w_per_m2k > 0`) — including pandapipes' own official circular district heating tutorial (`tutorials/district_heating/time_series_in_a_circular_district_heating_grid.ipynb`).
- **Fix**: Change `text_k=0` to `text_k=None` in `src/pandapipes/create.py:469` and add regression assertions plus `test_create_pipe_default_text_k_uses_ambient_temperature` in `src/pandapipes/test/api/test_create.py`.
- **Deduplication**: Checked latest 20 open issues/PRs and all-state searches (`text_k`, `text_k=0`, `create_pipe`, `ambient_temperature`, `zero kelvin`). Merged PR `#749` introduced `text_k=0` in `create_pipe()`; open PR `#895` only adds heat-loss result extraction in `pipe_component.py`. Unreported.

### ATLITE-01 — `DiffuseHorizontalIrrad(clearsky_model="enhanced")` feeds Kelvin into Celsius Reindl (1990) formula
- **Mechanism**: In `atlite/pv/irradiation.py:84-105`, Reindl et al. (1990) Eq. (2) (`Solar Energy 45(1):1-7`) uses ambient temperature $T$ in **degrees Celsius (°C)** (`-0.000682*T`, `-0.00357*T`, `+0.00349*T`), whereas `atlite` stores `ds["temperature"]` in **Kelvin** across all datasets (`era5`, `era5_edh`, `ncep`, `cordex`). `DiffuseHorizontalIrrad` uses `T = ds["temperature"]` directly without subtracting `273.15` and omits `fmin(1.0, ...)` on the clear-sky (`k >= 0.78`) branch. When `clearsky_model=None` (default in `Cutout.pv()` and `Cutout.irradiation()`), `"enhanced"` is auto-selected whenever a GHI (`influx`) cutout has `temperature` and `humidity`, yielding `>100%` diffuse and negative direct sunlight on clear-sky hours and slamming partly-cloudy hours onto the `0.10` floor.
- **Fix**: Subtract `273.15` (`T = ds["temperature"] - 273.15`) and cap `k >= 0.78` with `fmin(1.0, fmax(0.1, ...))` in `atlite/pv/irradiation.py`; add dask-chunked regression test `test_diffuse_horizontal_irrad_enhanced_converts_kelvin_to_celsius` in `test/test_irradiation.py`.
- **Deduplication**: Checked open & closed `PyPSA/atlite` issues/PRs (`DiffuseHorizontalIrrad`, `enhanced clearsky`, `Reindl`, `kelvin`, latest 15 open issues/PRs). Unreported.

### ATLITE-02 — `SurfaceOrientation` solar-tracking geometry bugs (`horizontal`, `tilted_horizontal`, `dual`)
- **Mechanism**: In `atlite/pv/orientation.py:273-330`: (1) `tracking="horizontal"` computes `surface_azimuth = axis_azimuth + arcsin(sin(rotation) / sin(surface_slope))`, which evaluates `0.0 / 0.0 -> NaN` whenever `rotation == 0` (solar noon for N-S horizontal trackers and Southern Hemisphere noon for `convert_csp(..., technology="parabolic trough")`), propagating `NaN` into `cosincidence` and zeroing out peak-noon direct irradiation/CSP output; (2) `tracking="tilted_horizontal"` evaluates `surface_slope = arccos(cos(rotation) * cos(axis_tilt))` on line 298 *before* the Marion & Dobos (2013) `±pi` quadrant shift on lines 307–316, causing up to `120°` panel-slope error when the sun is behind the tilted axis plane; (3) `tracking="dual"` sets scalar `cosincidence = np.float64(1.0)` and leaves `surface_slope`/`surface_azimuth` at the initial fixed orientation, breaking Hay-Davies (`trigon_model != "simple"`) diffuse and ground-reflected transposition.
- **Fix**: In `atlite/pv/orientation.py`, replace `arcsin(sin(rotation)/sin(surface_slope))` with `xr.where(rotation < 0, axis_azimuth - pi / 2, axis_azimuth + pi / 2)` (removing unused `arcsin`), move `surface_slope = arccos((cos(rotation) * cos(axis_tilt)).clip(min=-1.0, max=1.0))` *after* the `±pi` shift, and set `surface_slope = (pi / 2 - sun_altitude).clip(min=0, max=pi / 2)`, `surface_azimuth = sun_azimuth`, and `cosincidence = xr.where(sun_altitude.notnull(), 1.0, np.nan)` for `tracking="dual"`. Add 4 dask-laziness-checked regression tests in `test/test_orientation.py`.
- **Deduplication**: Checked open & closed `PyPSA/atlite` issues/PRs (`SurfaceOrientation`, `tracking horizontal`, `tilted_horizontal`, `cosincidence`, `#464`, merged PR `#467`, latest 15 open issues/PRs). PR `#467` fixed an `arcsin` bracketing typo and Southern Hemisphere `azimuth_difference` wrapping, but left all three bugs above unresolved. Unreported.

### OCHRE-01 — `Equipment.run_zip()` swaps `zip_p`/`zip_q` and `Equipment.update_inputs()` drops `"Voltage (-)"`
- **Mechanism**: In `ochre/Equipment/Equipment.py:220-221` (lines 215–216 on `dev`), `Equipment.run_zip()` multiplies `reactive_kvar` by `zip_p.dot(v_quadratic)` and `electric_kw` by `zip_q.dot(v_quadratic)` (real and reactive ZIP vectors transposed; existing `dev` tests used `zip_p == zip_q`). Separately, `Simulator.update_inputs()` filters `schedule_inputs` against `all_schedule_inputs`, which excludes `"Voltage (-)"` on all `Equipment` subclasses, so the documented co-simulation call `dwelling.update(schedule_inputs={"Voltage (-)": v})` (`docs/source/ControllerIntegration.rst:221`) logs `"Grid Voltage (-)"` while silently leaving equipment voltage at `1.0 p.u.`.
- **Fix**: Override `Equipment.update_inputs()` to forward `"Voltage (-)"` into `self.current_schedule` for electric equipment (`self.is_electric`; verified all subclasses `EventBasedLoad`, `Battery`, `WaterHeater`, `HeatPumpWaterHeater` call `super().update_inputs()`), swap `zip_p`/`zip_q` back to their proper terms in `Equipment.run_zip()`, and add 8 regression tests in `test/test_equipment/test_zip_voltage.py`.
- **Deduplication**: Checked all-state `NatLabRockies/OCHRE` issues (`--limit 150`) and open PRs (`--limit 50`), plus keyword searches (`run_zip`, `zip_p`, `zip_q`, Issues `#11`, `#107`, open PRs `#159`, `#186`, `#194`, `#221`). Zero matches. Unreported.

### OCHRE-02 — `ASHPHeater.update_internal_control()` shuts off both HP and ER backup below `hp_lockout_temp`
- **Mechanism**: In `ochre/Equipment/HVAC.py:1192-1226` (lines 1235–1268 on `dev`), `ASHPHeater.update_internal_control()` in ideal-capacity mode (default for `time_res >= 5 min` and all 4-speed variable-speed HPs at any timestep) evaluates `hp_capacity = HeatPumpHeater.update_capacity(self)` and `er_capacity = self.update_er_capacity(hp_capacity)` (`capacity_ideal - hp_capacity`) *before* checking `t_ext_db < self.hp_lockout_temp` and forcing `hp_on = False`. Whenever `0 < capacity_ideal <= hp_capacity_max` below `hp_lockout_temp`, `er_capacity == 0` (`er_on = False`), then `hp_on` becomes `False`, returning `'Off'` and causing sawtooth 0-to-full-ER spikes, inflated winter peak electric demand, and artificial unmet heating load.
- **Fix**: Compute `hp_locked_out = self.hp_lockout_temp is not None and t_ext_db < self.hp_lockout_temp` before branching, set `hp_capacity = 0` when `hp_locked_out` in ideal-capacity mode before computing `er_capacity`, and add 7 unit and dwelling regression tests in `test/test_equipment/test_ashp_lockout.py`.
- **Deduplication**: Checked all-state `NatLabRockies/OCHRE` issues/PRs (`hp_lockout_temp`, `lockout`, Issues `#14`, `#82`, `#90`, `#155`, `#176`, `#213`, open PRs `#159`, `#202`, `#212`, `#221`). Zero overlap. Unreported.

---

## 4. Files Created & Exact Reproduction Commands

All public audit deliverables live inside `projects/grid-computation/oss-audits/`:

- **16 self-contained reproduction scripts** (all exit `0` on unpatched HEAD to confirm bug reproduction; pass `--verify-fix` after applying the corresponding `.patch` to confirm fix and exit `0`; run with `python -B` to avoid `.pyc` files):
  - `repro_pypsa_01_opex_reference_var.py`
  - `repro_pypsa_02_cycles_max_multi_invest.py`
  - `repro_pypsa_03_transmission_losses_postproc.py`
  - `repro_pandapower_01_opf_gen_vm_limits.py`
  - `repro_pandapower_02_3ph_zero_seq_ext_grid.py`
  - `repro_pandapower_03_3ph_trafo_loading_power.py`
  - `repro_pvlib_01_bishop88_breakdown_gradients.py`
  - `repro_pvlib_02_modelchain_pvwatts_inverter.py`
  - `repro_oemof_01_invest_nonconvex_existing.py`
  - `repro_oemof_02_generic_chp_motoric_constraints.py`
  - `repro_pandapipes_01_gas_reverse_flow_temperature.py`
  - `repro_pandapipes_02_create_pipe_text_k_zero_default.py`
  - `repro_atlite_01_reindl_enhanced_kelvin.py`
  - `repro_atlite_02_tracking_orientation.py`
  - `repro_ochre_01_zip_voltage_model.py`
  - `repro_ochre_02_ashp_lockout_ideal_capacity.py`
- **16 minimal patches** (each includes upstream pytest regression tests; all patches per repo apply cleanly both individually and together):
  - `patches/pypsa_01_opex_reference_var.patch`
  - `patches/pypsa_02_cycles_max_multi_invest.patch`
  - `patches/pypsa_03_transmission_losses_postproc.patch`
  - `patches/pandapower_01_opf_gen_vm_limits.patch`
  - `patches/pandapower_02_3ph_zero_seq_ext_grid.patch`
  - `patches/pandapower_03_3ph_trafo_loading_power.patch`
  - `patches/pvlib_01_bishop88_breakdown_gradients.patch`
  - `patches/pvlib_02_modelchain_pvwatts_inverter.patch`
  - `patches/oemof_01_invest_nonconvex_existing.patch`
  - `patches/oemof_02_generic_chp_motoric_constraints.patch`
  - `patches/pandapipes_01_gas_reverse_flow_temperature.patch`
  - `patches/pandapipes_02_create_pipe_text_k_zero_default.patch`
  - `patches/atlite_01_reindl_enhanced_kelvin.patch`
  - `patches/atlite_02_tracking_orientation.patch`
  - `patches/ochre_01_zip_voltage_model.patch`
  - `patches/ochre_02_ashp_lockout_ideal_capacity.patch`

### Environment Setup (in `/tmp/rgw_oss/`)

```bash
mkdir -p /tmp/rgw_oss

# 1. PyPSA/PyPSA @ fe3ff3d7bc567b4c51e6bc747ed79d5b928a6492
git clone https://github.com/PyPSA/PyPSA.git /tmp/rgw_oss/PyPSA
git -C /tmp/rgw_oss/PyPSA checkout fe3ff3d7bc567b4c51e6bc747ed79d5b928a6492
uv venv /tmp/rgw_oss/venv-pypsa --python 3.12
uv pip install --python /tmp/rgw_oss/venv-pypsa/bin/python -e /tmp/rgw_oss/PyPSA pytest highspy

# 2. e2nIEE/pandapower @ 9860f086ccfa9b3a578b5a7c5c6a536e832fa183
git clone https://github.com/e2nIEE/pandapower.git /tmp/rgw_oss/pandapower
git -C /tmp/rgw_oss/pandapower checkout 9860f086ccfa9b3a578b5a7c5c6a536e832fa183
uv venv /tmp/rgw_oss/venv-pandapower --python 3.12
uv pip install --python /tmp/rgw_oss/venv-pandapower/bin/python -e /tmp/rgw_oss/pandapower pytest

# 3. pvlib/pvlib-python @ dc8ff6c47911b01d9653ba18e86fdc908c5e3c7c
git clone https://github.com/pvlib/pvlib-python.git /tmp/rgw_oss/pvlib-python
git -C /tmp/rgw_oss/pvlib-python checkout dc8ff6c47911b01d9653ba18e86fdc908c5e3c7c
uv venv /tmp/rgw_oss/venv-pvlib --python 3.12
uv pip install --python /tmp/rgw_oss/venv-pvlib/bin/python -e /tmp/rgw_oss/pvlib-python pytest pytest-mock

# 4. oemof/oemof-solph @ cb22cd570f5d717f02c76d228b8bd07d70691f13
git clone https://github.com/oemof/oemof-solph.git /tmp/rgw_oss/oemof-solph
git -C /tmp/rgw_oss/oemof-solph checkout cb22cd570f5d717f02c76d228b8bd07d70691f13
uv venv /tmp/rgw_oss/venv-oemof --python 3.12
uv pip install --python /tmp/rgw_oss/venv-oemof/bin/python -e /tmp/rgw_oss/oemof-solph pytest highspy cbcbox

# 5. e2nIEE/pandapipes @ 8f845229efd957842e3c524f53a95a59861dd903
git clone https://github.com/e2nIEE/pandapipes.git /tmp/rgw_oss/pandapipes
git -C /tmp/rgw_oss/pandapipes checkout 8f845229efd957842e3c524f53a95a59861dd903
uv venv /tmp/rgw_oss/venv-pandapipes --python 3.12
uv pip install --python /tmp/rgw_oss/venv-pandapipes/bin/python -e /tmp/rgw_oss/pandapipes pytest numba

# 6. PyPSA/atlite @ def60c45627642836add7736c2592efb211c4e67
git clone https://github.com/PyPSA/atlite.git /tmp/rgw_oss/atlite
git -C /tmp/rgw_oss/atlite checkout def60c45627642836add7736c2592efb211c4e67
uv venv /tmp/rgw_oss/venv-atlite --python 3.12
uv pip install --python /tmp/rgw_oss/venv-atlite/bin/python -e /tmp/rgw_oss/atlite pytest matplotlib

# 7. NatLabRockies/OCHRE @ 0bf050355048a92301ece3122f8e5043889ad81c (main v0.9.2)
git clone https://github.com/NatLabRockies/OCHRE.git /tmp/rgw_oss/OCHRE
git -C /tmp/rgw_oss/OCHRE checkout 0bf050355048a92301ece3122f8e5043889ad81c
uv venv /tmp/rgw_oss/venv-ochre --python 3.12
uv pip install --python /tmp/rgw_oss/venv-ochre/bin/python -e /tmp/rgw_oss/OCHRE "pyarrow<20" pytest
```

### Verify All 16 Bugs on Unpatched Upstream HEAD

```bash
ROOT="projects/grid-computation/oss-audits"
/tmp/rgw_oss/venv-pypsa/bin/python -B "$ROOT/repro_pypsa_01_opex_reference_var.py"
/tmp/rgw_oss/venv-pypsa/bin/python -B "$ROOT/repro_pypsa_02_cycles_max_multi_invest.py"
/tmp/rgw_oss/venv-pypsa/bin/python -B "$ROOT/repro_pypsa_03_transmission_losses_postproc.py"
/tmp/rgw_oss/venv-pandapower/bin/python -B "$ROOT/repro_pandapower_01_opf_gen_vm_limits.py"
/tmp/rgw_oss/venv-pandapower/bin/python -B "$ROOT/repro_pandapower_02_3ph_zero_seq_ext_grid.py"
/tmp/rgw_oss/venv-pandapower/bin/python -B "$ROOT/repro_pandapower_03_3ph_trafo_loading_power.py"
/tmp/rgw_oss/venv-pvlib/bin/python -B "$ROOT/repro_pvlib_01_bishop88_breakdown_gradients.py"
/tmp/rgw_oss/venv-pvlib/bin/python -B "$ROOT/repro_pvlib_02_modelchain_pvwatts_inverter.py"
/tmp/rgw_oss/venv-oemof/bin/python -B "$ROOT/repro_oemof_01_invest_nonconvex_existing.py"
/tmp/rgw_oss/venv-oemof/bin/python -B "$ROOT/repro_oemof_02_generic_chp_motoric_constraints.py"
/tmp/rgw_oss/venv-pandapipes/bin/python -B "$ROOT/repro_pandapipes_01_gas_reverse_flow_temperature.py"
/tmp/rgw_oss/venv-pandapipes/bin/python -B "$ROOT/repro_pandapipes_02_create_pipe_text_k_zero_default.py"
/tmp/rgw_oss/venv-atlite/bin/python -B "$ROOT/repro_atlite_01_reindl_enhanced_kelvin.py"
/tmp/rgw_oss/venv-atlite/bin/python -B "$ROOT/repro_atlite_02_tracking_orientation.py"
/tmp/rgw_oss/venv-ochre/bin/python -B "$ROOT/repro_ochre_01_zip_voltage_model.py"
/tmp/rgw_oss/venv-ochre/bin/python -B "$ROOT/repro_ochre_02_ashp_lockout_ideal_capacity.py"
```

### Apply Patches, Verify Fixes & Upstream Test Suites

```bash
ROOT="$PWD/projects/grid-computation/oss-audits"

# 1. PyPSA
git -C /tmp/rgw_oss/PyPSA apply \
  "$ROOT/patches/pypsa_01_opex_reference_var.patch" \
  "$ROOT/patches/pypsa_02_cycles_max_multi_invest.patch" \
  "$ROOT/patches/pypsa_03_transmission_losses_postproc.patch"
/tmp/rgw_oss/venv-pypsa/bin/python -B "$ROOT/repro_pypsa_01_opex_reference_var.py" --verify-fix
/tmp/rgw_oss/venv-pypsa/bin/python -B "$ROOT/repro_pypsa_02_cycles_max_multi_invest.py" --verify-fix
/tmp/rgw_oss/venv-pypsa/bin/python -B "$ROOT/repro_pypsa_03_transmission_losses_postproc.py" --verify-fix
/tmp/rgw_oss/venv-pypsa/bin/pytest -q \
  /tmp/rgw_oss/PyPSA/test/test_statistics.py \
  /tmp/rgw_oss/PyPSA/test/test_collection_statistics.py \
  /tmp/rgw_oss/PyPSA/test/test_lopf_storage.py \
  /tmp/rgw_oss/PyPSA/test/test_lopf_rolling_horizon.py \
  /tmp/rgw_oss/PyPSA/test/test_transmission_losses.py \
  /tmp/rgw_oss/PyPSA/test/test_lopf_losses.py
/tmp/rgw_oss/venv-pypsa/bin/pytest -q \
  /tmp/rgw_oss/PyPSA/test/test_optimization_expressions_equivalence.py -k opex
git -C /tmp/rgw_oss/PyPSA checkout -- .

# 2. pandapower
git -C /tmp/rgw_oss/pandapower apply \
  "$ROOT/patches/pandapower_01_opf_gen_vm_limits.patch" \
  "$ROOT/patches/pandapower_02_3ph_zero_seq_ext_grid.patch" \
  "$ROOT/patches/pandapower_03_3ph_trafo_loading_power.patch"
/tmp/rgw_oss/venv-pandapower/bin/python -B "$ROOT/repro_pandapower_01_opf_gen_vm_limits.py" --verify-fix
/tmp/rgw_oss/venv-pandapower/bin/python -B "$ROOT/repro_pandapower_02_3ph_zero_seq_ext_grid.py" --verify-fix
/tmp/rgw_oss/venv-pandapower/bin/python -B "$ROOT/repro_pandapower_03_3ph_trafo_loading_power.py" --verify-fix
/tmp/rgw_oss/venv-pandapower/bin/pytest -q -o addopts="" --noconftest \
  /tmp/rgw_oss/pandapower/test/opf/ \
  /tmp/rgw_oss/pandapower/test/loadflow/test_runpp_3ph.py \
  /tmp/rgw_oss/pandapower/test/shortcircuit/
git -C /tmp/rgw_oss/pandapower checkout -- .

# 3. pvlib-python
git -C /tmp/rgw_oss/pvlib-python apply \
  "$ROOT/patches/pvlib_01_bishop88_breakdown_gradients.patch" \
  "$ROOT/patches/pvlib_02_modelchain_pvwatts_inverter.patch"
/tmp/rgw_oss/venv-pvlib/bin/python -B "$ROOT/repro_pvlib_01_bishop88_breakdown_gradients.py" --verify-fix
/tmp/rgw_oss/venv-pvlib/bin/python -B "$ROOT/repro_pvlib_02_modelchain_pvwatts_inverter.py" --verify-fix
/tmp/rgw_oss/venv-pvlib/bin/pytest -q \
  /tmp/rgw_oss/pvlib-python/tests/test_singlediode.py \
  /tmp/rgw_oss/pvlib-python/tests/test_pvsystem.py \
  /tmp/rgw_oss/pvlib-python/tests/test_modelchain.py
git -C /tmp/rgw_oss/pvlib-python checkout -- .

# 4. oemof-solph (PATH includes venv-oemof/bin so Pyomo locates cbcbox's cbc solver)
git -C /tmp/rgw_oss/oemof-solph apply \
  "$ROOT/patches/oemof_01_invest_nonconvex_existing.patch" \
  "$ROOT/patches/oemof_02_generic_chp_motoric_constraints.patch"
/tmp/rgw_oss/venv-oemof/bin/python -B "$ROOT/repro_oemof_01_invest_nonconvex_existing.py" --verify-fix
/tmp/rgw_oss/venv-oemof/bin/python -B "$ROOT/repro_oemof_02_generic_chp_motoric_constraints.py" --verify-fix
PATH="/tmp/rgw_oss/venv-oemof/bin:$PATH" /tmp/rgw_oss/venv-oemof/bin/pytest -q \
  /tmp/rgw_oss/oemof-solph/tests/test_flows/ \
  /tmp/rgw_oss/oemof-solph/tests/test_components/ \
  /tmp/rgw_oss/oemof-solph/tests/test_components.py \
  /tmp/rgw_oss/oemof-solph/tests/test_constraints/ \
  /tmp/rgw_oss/oemof-solph/tests/test_models.py \
  /tmp/rgw_oss/oemof-solph/tests/test_options.py \
  /tmp/rgw_oss/oemof-solph/tests/test_energy_system.py \
  /tmp/rgw_oss/oemof-solph/tests/test_tsam_processing.py \
  /tmp/rgw_oss/oemof-solph/tests/test_scripts/test_solph/test_generic_chp/ \
  /tmp/rgw_oss/oemof-solph/tests/test_scripts/test_solph/test_status_variable/ \
  /tmp/rgw_oss/oemof-solph/tests/test_scripts/test_solph/test_non_convex_investment_offset/
git -C /tmp/rgw_oss/oemof-solph checkout -- .

# 5. pandapipes
git -C /tmp/rgw_oss/pandapipes apply \
  "$ROOT/patches/pandapipes_01_gas_reverse_flow_temperature.patch" \
  "$ROOT/patches/pandapipes_02_create_pipe_text_k_zero_default.patch"
/tmp/rgw_oss/venv-pandapipes/bin/python -B "$ROOT/repro_pandapipes_01_gas_reverse_flow_temperature.py" --verify-fix
/tmp/rgw_oss/venv-pandapipes/bin/python -B "$ROOT/repro_pandapipes_02_create_pipe_text_k_zero_default.py" --verify-fix
/tmp/rgw_oss/venv-pandapipes/bin/pytest -q /tmp/rgw_oss/pandapipes/src/pandapipes/test/
git -C /tmp/rgw_oss/pandapipes checkout -- .

# 6. atlite
git -C /tmp/rgw_oss/atlite apply \
  "$ROOT/patches/atlite_01_reindl_enhanced_kelvin.patch" \
  "$ROOT/patches/atlite_02_tracking_orientation.patch"
/tmp/rgw_oss/venv-atlite/bin/python -B "$ROOT/repro_atlite_01_reindl_enhanced_kelvin.py" --verify-fix
/tmp/rgw_oss/venv-atlite/bin/python -B "$ROOT/repro_atlite_02_tracking_orientation.py" --verify-fix
/tmp/rgw_oss/venv-atlite/bin/pytest -q /tmp/rgw_oss/atlite/test/
git -C /tmp/rgw_oss/atlite checkout -- .

# 7. OCHRE
git -C /tmp/rgw_oss/OCHRE apply \
  "$ROOT/patches/ochre_01_zip_voltage_model.patch" \
  "$ROOT/patches/ochre_02_ashp_lockout_ideal_capacity.patch"
/tmp/rgw_oss/venv-ochre/bin/python -B "$ROOT/repro_ochre_01_zip_voltage_model.py" --verify-fix
/tmp/rgw_oss/venv-ochre/bin/python -B "$ROOT/repro_ochre_02_ashp_lockout_ideal_capacity.py" --verify-fix
/tmp/rgw_oss/venv-ochre/bin/pytest -q \
  /tmp/rgw_oss/OCHRE/test/test_equipment/test_zip_voltage.py \
  /tmp/rgw_oss/OCHRE/test/test_equipment/test_ashp_lockout.py
git -C /tmp/rgw_oss/OCHRE checkout -- .
rm -f /tmp/rgw_oss/OCHRE/test/test_equipment/test_zip_voltage.py \
      /tmp/rgw_oss/OCHRE/test/test_equipment/test_ashp_lockout.py
rmdir /tmp/rgw_oss/OCHRE/test/test_equipment 2>/dev/null || true
```

---

## 5. Uncertainties & Scope Limits

- **Modeled vs. realized impact**: All quantified distortions (cost, storage sizing, modeled CO2, voltage overshoots, apparent power balance, transformer loading, PV MPP/AC yield, CHP waste heat, H₂ pipeline pressure drop, district-heating heat loss, tilted irradiance/CSP noon output, residential CVR, and winter ASHP peak demand) are measured on standard IEEE/CIGRE/tutorial/ResStock benchmarks and representative planning networks. Real-world climate and grid reliability impact depends on upstream merge, release adoption, and whether downstream utility/planning workflows trigger the affected API paths.
- **Test environment scope**: `pandapower` optional Julia/PowerModels (`test/opf/`) tests (57 skipped) and Numba-only tests were skipped in the Python-only virtualenv; all Python OPF, 3-phase power-flow, and short-circuit tests ran and passed. For `oemof-solph`, Pyomo's default `cbc` solver binary is provided by `cbcbox` via `PATH="/tmp/rgw_oss/venv-oemof/bin:$PATH"`. For `atlite`, 38 CDS/SARAH-credential tests skip automatically without API keys; all 167 offline unit/conversion/GIS/performance tests ran and passed. For `OCHRE`, `pyarrow<20` is pinned for compatibility with OCHRE's `numpy~=1.26` pin, and legacy `main` test collection precedes PR `#206` (the 15 new regression tests pass on `main`, and the full CI suite `pytest test/ -m "not golden"` passes 274/0 on `dev` @ `92a78e41`).
- **Rebase & branch notes**:
  - **PP-02**: If `e2nIEE/pandapower#3405` merges onto `develop` before PP-02 is submitted, PP-02's hunk in `runpp_3ph.py` around line 340 will need a trivial rebase onto `_get_ext_grid_sc_admittance`.
  - **PANDAPIPES-01**: If `e2nIEE/pandapipes#886` (backend refactor) merges before PANDAPIPES-01 is submitted, the `result_extraction.py` / `derivative_toolbox.py` hunks may need a minor rebase onto the centralized backend helpers.
  - **OCHRE-01 / OCHRE-02**: Upstream `NatLabRockies/OCHRE` PRs target `dev` (where `ochre_01` applies cleanly and `ochre_02` differs only by ruff double quotes) and follow `.github/pull_request_template.md` (reference an issue, assign ≥1 reviewer, update docs/changelog).
- **Out-of-scope secondary findings noted**: During the `pandapipes` audit, secondary multi-section pipe issues were observed (e.g., `loss_coefficient` repeated across sections in `BranchWInternalsComponent.register_pit_branch_entries`, `dp_friction_loss_bar` averaged instead of summed in `Pipe.extract_results`, and `extract_branch_results_with_internals` reading `t_outlet_k` from the last section on reverse flow). During the `OCHRE` audit, `DynamicHVAC.run_two_speed_control` (`ochre/Equipment/HVAC.py:773-830`) was observed calling `super().run_thermostat_control()` (which mutates `self.speed_idx = 2`) before reading `prev_speed_idx`, making Stage 1 unreachable at 1-min resolution. All were left out of scope to keep patches minimal and focused.
- **Upstream submission policies & owner authorization**: Submitting issues or PRs upstream requires explicit owner authorization (no external submissions have been made). Specifically:
  - `pvlib/pvlib-python` (`AGENTS.md` at `dc8ff6c4`) requires opening a concise **GitHub issue first** and awaiting a maintainer invitation before opening any pull request (uninvited PRs are closed without review; invited PRs must use `.github/PULL_REQUEST_TEMPLATE.md` and keep descriptions to ≤5 bullets).
  - `PyPSA/atlite` (**PR `#567`, merged `2026-12-18`**, `docs/contributing/ai.md`): mandates that PR and issue descriptions be **human-written** (no unedited/verbose AI-generated content), reviewed, understood, and tested by the human submitter; warns that fully automated end-to-end agentic submissions will be closed without review and AI-generated comments marked as spam.
  - `PyPSA/PyPSA` (**open PR `#2287`, `2026-12-18`**): proposes adopting the same stricter AI contribution rules alongside a vouching system (`#2186`).
- **Live freshness & duplicate re-check (`2026-12-20T02:19Z` / `11:19 KST`, read-only via `gh`)**: Checked all 7 default branches via `compare/<pinned_sha>...<branch>` plus recent issues/PRs (`updatedAt >= 2026-12-15`) and keyword searches (`state=all, limit=25`). **All 16 Batch 1 bugs remain unreported and untouched in upstream code** (note: repro scripts were *not* re-run against the 3 moved HEADs below; checked via file-level `compare` diff only):
  - `PyPSA/PyPSA` `master`: unchanged (`fe3ff3d7`).
  - `e2nIEE/pandapower` `develop`: unchanged (`9860f086`). Open PR `#3409` (`build_branch.py:1307-1312`, `net.impedance` 3ph shunt admittances) is distinct from `PP-02` (`ext_grid` `gs_eg0`).
  - `pvlib/pvlib-python` `main`: moved 3 commits (`dc8ff6c4` → `ebdc82bd`; `docs/sphinx/source/whatsnew*`, `pvlib/iotools/epw.py`, `pvlib/spa.py`, `pvlib/tracking.py`, `0` audited files touched); open PR `#3024` (`resistance_shunt=np.inf`) remains unrelated.
  - `oemof/oemof-solph` `dev`: unchanged (`cb22cd57`); open `#1376`/`#1379` (TSAM start-up costs) remain unrelated.
  - `e2nIEE/pandapipes` `develop`: moved 8 commits (`8f845229` → `d0804a3f`, PR `#893` `from_to_node_col_tuples`, `0` audited files touched).
  - `PyPSA/atlite` `master`: moved 3 commits (`def60c45` → `f9b9e181`, PRs `#567/#568/#569`, `0` audited files touched).
  - `NatLabRockies/OCHRE`: `main` unchanged (`0bf05035`) and `dev` unchanged (`92a78e41`, `0` commits ahead).
