# Which first-batch findings warrant a report?

21 December 2026, updated 22 December · Review of [16 reproductions in seven libraries](README.md)

**All ten review cases persist in the current PyPI releases, and three holds move to review.** Each was rerun against the installed package ([checks below](#checks-on-released-packages)). In OCHRE-02, every lockout step counted as off had positive heating demand. In PANDAPIPES-01, drawing a heated gas pipe the other way changes the solved pressure drop and the reported velocities on both backends. In PP-02, a feeder without any shunt reports per-phase grid power that breaks the power balance at the grid bus. Thirteen cases now merit human review, including one possible comment on an existing issue. Two need more evidence. Withdraw one combined proposal. A [separate session](#separate-check-22-december-2026) reached the same thirteen, two and one. These dispositions supersede the earlier readiness and novelty claims. No first-batch report has been submitted.

## Checks on released packages

21 December 2026 · Each script imports the current PyPI release in a clean Python 3.12 environment and exits 0 when the release behaves as recorded. All nine do. The pandapower cases were first run on 3.3.3, the version pandapipes 0.18.0 installs, and then on the current 3.5.6, published 7 October 2026. Results are the same on both. The setup commands are in each script's header.

| ID | Release | Script | Result |
|---|---|---|---|
| OCHRE-01 | Review | Reversed scaling and dropped voltage input confirmed on 0.9.2 and `dev`. Report them together. |
| PANDAPIPES-02 | Review | Confirmed on 0.18.0, 0.19.0 and `develop`. Search existing issues before reporting. |
| PP-01 | pandapower 3.5.6 and 3.3.3 | [`release_check_pandapower.py`](release_check_pandapower.py) | IEEE 14 with individual bounds writes lower limits [1.05, 0.94, 0.96, 0.96] at the generator buses instead of [0.94, 1.05, 0.96, 0.96]. Generator 1 solves at 1.02877 pu, below its 1.05 minimum. The NaN case of the [earlier script](repro_pandapower_01_opf_gen_vm_limits.py) also reproduces unchanged. |
| PP-02 | Review | Confirmed on 3.5.6 and 3.3.3 without shunts: per-phase grid power breaks the balance at the grid bus whenever sequence impedances differ. Independent of open [PR 3405](https://github.com/e2nIEE/pandapower/pull/3405/files), which edits a neighbouring line, so mention it. |
| PP-03 | pandapower 3.5.6 and 3.3.3 | same | On CIGRE LV under 3.5.6 the three transformers report 322.00%, 79.72% and 241.28%. Run alone, each reports 117.86%, 105.47% and 120.63%. Under 3.3.3 the values differ by at most 0.2 percentage points. CIGRE MV with two transformers raises a broadcast `ValueError`. |
| OEMOF-01 | oemof.solph 0.6.7 | [`release_check_oemof.py`](release_check_oemof.py) | A fixed 100 MW demand with 60 MW existing invests 40 MW under convex operation and 100 MW under `NonConvex` operation. The package documents and rejects `existing` only with `Investment(nonconvex=True)`. |
| OEMOF-02 | oemof.solph 0.6.7 | same | Configured with `custom_properties` as in the class docstring, a motoric `GenericCHP` builds 24 upper and 0 lower flue-gas and heat constraints over 24 steps. |
| PYPSA-01 | pypsa 1.4.0 | [`release_check_pypsa.py`](release_check_pypsa.py) | For a 55% Process, the default `statistics.opex()` gives 3,272.727. The objective's Process term is 1,800.000, which is the objective minus fuel cost. The ratio is 1/0.55. |
| PYPSA-03 | pypsa 1.4.0 | same | With `transmission_losses=3`, a transformer keeps p0 + p1 = 0 against a solved loss of 2.293. The line matches its loss, 14.515. Generation minus load equals both losses together. |
| PYPSA-02 (context) | pypsa 1.4.0 | same | The release, published 9 October 2026, has no `Store.cycles_max`. The finding concerns later development code. Its comparable budget, `e_sum_max`, ignores investment-period years. With two 10-year periods and a 60 MWh budget, the generator produces 60 MWh over the modelled snapshots, which is 600 MWh if each period's snapshots stand for 10 years. |
| PVLIB-01 | pvlib 0.16.2 | [`release_check_pvlib.py`](release_check_pvlib.py) | For an illustrative reverse-biased cell, `bishop88` returns −0.830086 A/V. A centered difference gives −0.155407, as does the same expression with −1/Vbr restored. |
| PVLIB-02 | pvlib 0.16.2 | same | With a CEC DC model and the PVWatts inverter, `results.ac` is a seven-column DataFrame. `ModelChainResult` declares a Series. |
| ATLITE-01 (context) | atlite 0.8.0 | [`release_check_atlite.py`](release_check_atlite.py) | None of the five registered datasets provides total irradiance (`influx`) or `humidity`. ERA5 and SARAH supply direct and diffuse parts, so the Reindl decomposition runs only on custom cutouts. On a grid of clearness, altitude and typical weather, the enhanced model stays within 0.037 on average of Reindl's simple model when temperature is in °C and humidity a fraction. With temperature in kelvin, atlite's stored unit, the mean gap is 0.460. Then 47.4% of points sit at the 0.1 floor and 21.1% exceed 1. Humidity in percent gives 1.132. |
| OCHRE-02 | Review | Confirmed on 0.9.2 and `dev`: every lockout step counted as off had positive demand within heat pump capacity. Report with the counterfactual, not the earlier peaks alone. |
| PANDAPIPES-01 | Review | Report the solver and result errors as two items. Both are confirmed on 0.18.0, 0.19.0 and `develop` with both backends, and in open [PR 886](https://github.com/e2nIEE/pandapipes/pull/886). The stored source fix removes both without bundled test failures. |

**What the OCHRE check adds.** The dropped voltage hides the reversed scaling. A released dwelling in co-simulation therefore responds to no voltage at all. Restoring the voltage path alone would expose the reversal. With the package's default ZIP parameters, real power at 0.95 pu would be 0.744 of nominal rather than 0.979 for heat pump heaters and pool, spa and well pumps, and 0.731 rather than 0.934 for refrigerators and freezers. Across the 32 rows used by OCHRE the error is −23.9% to +10.8% at 0.95 pu and −9.3% to +29.7% at 1.05 pu. A fix should change both together. The shipped `test_run_zip` encodes the intended scaling, but all seven tests in that module fail during setup under the current API, so none guards it.

**What the OCHRE lockout check adds.** A counterfactual in the harness changes one line: a locked-out heat pump counts as zero capacity when the backup is sized. The stored patch also applies to the 0.9.2 wheel once `HVAC.py` is converted from CRLF to LF line endings. It gives the same results ([below](#fixes-on-the-releases)). In the 14-day case, unmet heating falls from 3.034 to 0.000 °C-h and the lowest indoor margin from −0.76 to −0.04 °C. The heating peak falls from 10.645 to 8.508 kW, the whole-home peak from 12.716 to 8.894 kW and heating electricity rises from 788.15 to 800.24 kWh. These are outputs for one simulated house in Denver weather. The −1.11 °C lockout is the user setting from the earlier case, not the package default.

**What the pandapipes reverse-flow check adds.** The [earlier script](repro_pandapipes_01_gas_reverse_flow_temperature.py) calls `Fluid.get_normal_compressibility`, which 0.18.0 lacks, so this check compares the two drawings directly. The pressure-drop ratio, 0.8937, is close to the ratio of the outlet temperature to the mean of the end temperatures, 0.8945. That is the expected result if the solver takes the outlet temperature as the mean. The effect vanishes for an isothermal pipe and grows with the temperature change: −1.7%, −4.9% and −10.6% at 20, 40 and 80 °C supply. The source changes of the [stored patch](patches/pandapipes_01_gas_reverse_flow_temperature.patch) apply to the release; its test change does not. With them, both drawings agree to the printed precision on both backends. The 479 bundled tests in `pipeflow_internals`, `openmodelica_comparison` and `api` pass as they do on the unpatched release, with the same three expected failures. [PR 886](https://github.com/e2nIEE/pandapipes/pull/886) shows the same errors ([below](#separate-check-22-december-2026)).

**What the pandapower three-phase check adds.** The [earlier script](repro_pandapower_02_3ph_zero_seq_ext_grid.py) uses development-branch constructors and fails on both releases, so the release check rebuilds its feeder. The feeder has no bus shunt, so the shunt overwrite that [PR 3405](https://github.com/e2nIEE/pandapower/pull/3405) addresses, according to the earlier audit, cannot change the result. The release still overwrites the bus admittance at the grid bus. Solved voltages are unaffected. Only the per-phase powers at the grid bus, in `res_ext_grid_3ph` and `res_bus_3ph`, change. A scratch copy that subtracts the zero-sequence admittance already in the zero-sequence matrix, instead of the negative-sequence one, closes every gap to 0.000 kW. It relies on that overwrite, so it is a diagnostic, not a proposed fix. The stored patch does not apply to 3.3.3. Neither the wheel nor the source distribution includes tests, so no regression suite was run.

**What the atlite check adds.** The units were inferred, not read. The paper and secondary sources were not reachable from this session. Reindl's two correlations were fitted to the same data, so at ordinary weather they should agree. Only °C with a humidity fraction makes them agree. Humidity as a fraction is a second requirement the earlier record did not state. The CORDEX module, which would supply humidity in percent, is not registered in 0.8.0. The [earlier record](README.md) described automatic selection for any cutout with total irradiance, temperature and humidity. That holds in code, but no registered dataset provides these variables. The defect therefore reaches only users who build cutouts with total irradiance and humidity. They would likely store temperature in kelvin, following atlite's convention.

**What the pandapipes default check adds.** In this release, 62 of the 66 `ISOPLUS_DRE` types have a heat transfer coefficient. The four `DRE700–1000_2x` types have none and are unaffected. The [earlier record](README.md) said all 66.

**Limits.** The checks in this section cover PyPI releases only. Development branches were read later for the cases [below](#separate-check-22-december-2026). Issues opened since the earlier audit remain unchecked for the others. A release check shows that installed versions behave this way, not that maintainers regard it as a defect. Search existing issues before any report.

## Separate check, 22 December 2026

Another AI session worked without seeing the checks above and wrote its own scripts. It agrees on all five cases it tested. Its OCHRE lockout run gives the same 258 of 669 steps and the same 4.24 kW median demand. It also read the development branches and open pull requests, which the first session could not.

- **OCHRE-01 is two defects, and one hides the other.** The documented call `dwelling.update(schedule_inputs={"Voltage (-)": 0.95})` changes nothing: the voltage never reaches the equipment. Forwarding it exposes the reversed real and reactive factors. In a one-day January run of a bundled home, a 5% voltage cut then lowers electricity use by 21.3%. With both fixed the cut is 2.5%. In July the figures are 14.6% and 2.9%. Fix both together, or studies of energy savings from lower voltage would be badly overstated. [Script](check_ochre_01_split.py), OCHRE 0.9.2. The `dev` branch agrees within 0.2 percentage points.
- **PANDAPIPES-02 is confirmed on one pipe.** A 1 km `ISOPLUS_DRE100_STD` pipe with 85 °C supply and 10 °C ambient loses 88.35 kW when `text_k` is omitted and 18.51 kW when ambient is given explicitly. Omitting it gives the same result as 0 K. [Script](check_pandapipes_02_single_pipe.py), pandapipes 0.19.0. The bug was still on `develop` on 22 December.
- **OCHRE-02 does skip real heating demand.** With a −1.11 °C lockout, OCHRE's own ideal demand was positive in all 258 lockout steps where the unit was off, out of 669 in two weeks. Median demand was 4.24 kW. In the unmodified example home it was positive in 5 of 8 such steps. Demand not met in one step partly returns in the next, so do not add the steps up as lost energy. [Script](check_ochre_02_demand.py), OCHRE 0.9.2. The `dev` branch behaves the same way (270 steps).
- **PP-02 is separate from PR 3405.** On a feeder with no shunts and one line at the source bus, the external grid must supply exactly what the line draws in each phase. At 1,000 MVA pandapower reports 141.9, 29.0 and −58.1 kW against 93.3, 9.7 and 9.7 kW in the line. Running the [reproduction](repro_pandapower_02_3ph_zero_seq_ext_grid.py) on the head of [PR 3405](https://github.com/e2nIEE/pandapower/pull/3405) (`06a7c2c3`) gives the same numbers. That PR edits a neighbouring line, so mention it.
- **PANDAPIPES-01 is a solver error and a reporting error.** Drawing the same hydrogen pipe in the opposite direction changes its pressure drop by −10.63% with one section and −0.56% with 20, in both NumPy and Numba. Fixing only the solver code removes this. Reported end velocities are also wrong by up to 24%, differently in each backend, and fixing only the result code removes that. With gas and soil at the same temperature neither error appears. [Script](check_pandapipes_01_direction.py), pandapipes `develop` at `b9622a6d`. The open backend refactor, [PR 886](https://github.com/e2nIEE/pandapipes/pull/886), shows the same errors at `ea7fa7d`.

pandapipes 0.19.0 appeared on 21 December, after the first session's checks. Both pandapipes release scripts give the recorded result on it as well.

## Fixes on the releases

21 December 2026 · The 16 stored patches were applied to copies of the installed releases with [`../oss-audits-3/top25_patch_check.py`](../oss-audits-3/top25_patch_check.py). The helper skips test hunks and converts CRLF files to LF first. Each release-check script was then run twice, on the release and with `PYTHONPATH` set to the copy. The scripts exit 0 when the release behaves as recorded, so a fix shows as exit 1 with the expected values.

**The fixes for all thirteen review cases remove the recorded behaviour on the releases:**

| Case | How the patch applied | Release → patched copy |
|---|---|---|
| OCHRE-01 | After CRLF → LF | (P, Q) at 0.95 pu: (2.0000, 0.9025) → (1.8050, 1.0000), the expected values; also at 1.05 pu |
| OCHRE-02 | After CRLF → LF | 14-day case: 258 missed steps below lockout → 0; unmet heating 3.034 → 0.000 °C-h; heating peak 10.645 → 8.508 kW. These match the harness counterfactual exactly. |
| OEMOF-01 | Unchanged | New capacity under `NonConvex` operation: 100 → 40 MW, as under convex operation |
| OEMOF-02 | Unchanged | `H_L_FG_min_def` and `Q_min_res` constraints built: 0 → 24 each |
| PANDAPIPES-01 | Fuzz 2 in `derivative_toolbox_numba.py`, offset in `result_extraction.py` | Reversed single pipe: pressure drop 0.863759 → 0.966540 bar, equal to forward; ring flow difference +2.88% → 0 |
| PANDAPIPES-02 | Unchanged | Stored `text_k` with it omitted: 0 → 283.15 K; outlet 63.93 → 80.59 °C; loss ratio 4.781 → 1.000 |
| PVLIB-01 | Unchanged | Returned gradient −0.830086 → −0.155528 A/V against a centered difference of −0.155407 |
| PVLIB-02 | Unchanged | `results.ac`: DataFrame of single-diode columns → Series |
| PYPSA-03 | Offset | Transformer `sum(p0 + p1)`: 0 → 2.292947, equal to the solved loss |
| PP-01 | Hand-ported to 3.5.6: the hunk's context differs only in the warning's formatting | IEEE 14 internal VMIN at generator buses: [1.05, 0.94, 0.96, 0.96] → [0.94, 1.05, 0.96, 0.96]; generator 1 solves at 1.05 pu instead of 1.02877 |
| PP-03 | Hand-ported to 3.5.6: `3.` and `100.` in place of `3.0` and `100.0` | Three transformers solved together: 322.00%, 79.72% and 241.28% → 117.86%, 105.47% and 120.64%, matching separate runs (120.63% for the last); CIGRE MV `ValueError` → no error |
| PP-02 | Hand-ported to 3.5.6 in `pd2ppc_zero.py` and `pf/runpp_3ph.py`: the release lacks type hints and uses %-formatting | Rebuilt feeder with unequal sequences: per-phase grid power at 10 MVA [143.639, 33.014, −62.479] kW → [94.469, 9.679, 9.681] kW, equal to the line's from-end power (largest gap 72.160 → 0.000 kW); likewise at 1,000 and 10,000 MVA |
| PYPSA-01 | Hand-ported to 1.4.0, which takes one cost variable from `lookup` rather than `cost_variables`: the port suffix is dropped and the Link `p0` fallback kept | Process opex 3,272.727 → 1,800.000, equal to `marginal_cost × p`. The script's other outputs are unchanged. |

**Not tested.**
- **PYPSA-02.** It targets `Store.cycles_max`, which the release lacks.

**Atlite.** Both atlite patches apply unchanged to atlite 0.8.0. The earlier repro scripts import the installed package. With `--verify-fix` they exit 1 on the release and 0 on the patched copies: the enhanced Reindl model converts kelvin to °C, and all three tracking modes match the 3D solar geometry. ATLITE-01 stays on hold, because no registered dataset reaches the path.

The four hand-ports (PP-01, PP-02, PP-03, PYPSA-01) are kept in the helper's `PORTS`. The pandapower ports were tested on 3.5.6 only, not on 3.3.3. A fix that makes its check pass is not shown to be complete or free of side effects. The bundled test suites were not run.

## Additional checks on dwelling and pipe models

- **OCHRE-01.** [Release and dev tests](OCHRE_CHECK.md) reproduced the real/reactive ZIP reversal and a separate dropped voltage input. In a [full dwelling day](OCHRE_VOLTAGE.md), forwarding alone increased the electrical error. The two corrections together matched the independent device sums.
- **OCHRE-02.** [Measured model demand at lockout](OCHRE_LOCKOUT.md) distinguishes an idle heater from missed backup allocation. Five of six eligible steps missed demand in the bundled default case. Reallocating backup at the same simulated state restored heating.
- **PANDAPIPES-02.** The [0.19.0 release](PANDAPIPES_CHECK.md) gave 88.454 kW of heat loss with the omitted single-pipe default and 17.533 kW with explicit ambient. A separate correction prevents reuse of the first ambient after an input change.
- **PANDAPIPES-01.** [Both solver backends](PANDAPIPES_FLOW.md) separate the pressure and reporting effects. The strongest case within documented scope is a reversed hot-water pipe reporting the midpoint as its outlet. The actual simulated delivery temperature is correct.

## Original small checks

1. OCHRE's [constructor](https://github.com/NatLabRockies/OCHRE/blob/92a78e4161eeb26a0a35b96169a37f6f5229a3a0/ochre/Equipment/Equipment.py#L67-L72) sets the real and then the reactive ZIP vectors. Give 2 kW constant impedance and 1 kvar constant power. At 0.95 per unit the expected pair is (2 × 0.95², 1) = **(1.805 kW, 1 kvar)**. Executing the isolated [method](https://github.com/NatLabRockies/OCHRE/blob/92a78e4161eeb26a0a35b96169a37f6f5229a3a0/ochre/Equipment/Equipment.py#L198-L216) on a minimal object gave **(2 kW, 0.9025 kvar)**. The two scalings are reversed. The [release](https://github.com/NatLabRockies/OCHRE/blob/0bf050355048a92301ece3122f8e5043889ad81c/ochre/Equipment/Equipment.py#L203-L221) has the same implementation. Confirm against the imported package before proposing a change on dev.
2. Inspect [create_pipe](https://github.com/e2nIEE/pandapipes/blob/d0804a3f72a275a941aa5a079d0553dfabe374c3/src/pandapipes/create.py#L468-L489) and the three related constructors. Only this signature defaults to 0 K. Its siblings use None. [Pipe initialization](https://github.com/e2nIEE/pandapipes/blob/d0804a3f72a275a941aa5a079d0553dfabe374c3/src/pandapipes/component_models/pipe_component.py#L171-L172) substitutes ambient temperature only for missing values. Compare the omitted argument with an explicit ambient input. The older example's 140.24 versus 25.78 kW heat loss depends on that particular network.

## Decisions by case

| ID | Decision | Scope or remaining check |
|---|---|---|
| PYPSA-01 | Review | Compare default Process operating expenses with [reference dispatch](https://github.com/PyPSA/PyPSA/blob/fe3ff3d7bc567b4c51e6bc747ed79d5b928a6492/pypsa/optimization/optimize.py#L327-L357). Exclude custom filtering and allocation. |
| PYPSA-02 | Hold | Not in any release. In 1.4.0, `e_sum_max` counts modelled snapshots without period years, as the audited `cycles_max` does. The earlier audit reported year weighting for `e_sum_max` on master. Confirm that change and how [lifetime cycle budgets](https://github.com/PyPSA/PyPSA/pull/2006) treat representative periods before the next release. The emissions contrast depends on that interpretation. |
| PYPSA-03 | Review | Compare transformer port sums to solved loss. [Post-processing](https://github.com/PyPSA/PyPSA/blob/fe3ff3d7bc567b4c51e6bc747ed79d5b928a6492/pypsa/optimization/optimize.py#L1371-L1375) updates lines alone. Keep rolling windows separate. |
| PP-01 | Review | Isolate [unequal voltage-limit masks](https://github.com/e2nIEE/pandapower/blob/9860f086ccfa9b3a578b5a7c5c6a536e832fa183/pandapower/build_gen.py#L157-L177) after editing individual bounds. |
| PP-02 | Review | Confirmed on 3.5.6 and 3.3.3 without shunts: per-phase grid power breaks the balance at the grid bus whenever sequence impedances differ, independent of short-circuit power. Check whether [PR 3405](https://github.com/e2nIEE/pandapower/pull/3405/files) or later work changed the subtraction before reporting. |
| PP-03 | Already reported upstream | Another account reported this on 23 December 2026 as [pandapower issue 3426](https://github.com/e2nIEE/pandapower/issues/3426), covering both the two-transformer exception and the silent three-transformer [rating-axis mismatch](https://github.com/e2nIEE/pandapower/blob/9860f086ccfa9b3a578b5a7c5c6a536e832fa183/pandapower/results_branch.py#L404-L411). Do not post it as new ([24 December check](HEAD_CHECK.md)). |
| PVLIB-01 | Review | Discuss the missing breakdown chain factor on [issue 1757](https://github.com/pvlib/pvlib-python/issues/1757). The centered derivative at −10 V in the recorded cell case was −0.031106 A/V versus −0.166017 from the [expression](https://github.com/pvlib/pvlib-python/blob/ebdc82bd1b5bf2d176cb3fc3b2b8e05030d01a5e/pvlib/singlediode.py#L165-L199). |
| PVLIB-02 | Review | [Unexpected AC return shape](https://github.com/pvlib/pvlib-python/blob/ebdc82bd1b5bf2d176cb3fc3b2b8e05030d01a5e/pvlib/modelchain.py#L729-L749) only. Summing outputs derived from voltage, current and power cannot quantify excess energy. |
| OEMOF-01 | Review | Use [the single-period case](https://github.com/oemof/oemof-solph/blob/cb22cd570f5d717f02c76d228b8bd07d70691f13/src/oemof/solph/flows/_invest_non_convex_flow_block.py#L225-L289) with convex investment and nonconvex operation. A 100 MW peak with 60 MW existing should require only 40 MW new. |
| OEMOF-02 | Review | Count constructed [motoric CHP constraints](https://github.com/oemof/oemof-solph/blob/cb22cd570f5d717f02c76d228b8bd07d70691f13/src/oemof/solph/components/_generic_chp.py#L500-L539) for custom properties, zero versus 24 expected in each family. |
| PANDAPIPES-01 | Review | [Two-section hot-water outlet](PANDAPIPES_FLOW.md) only. Keep the gas thermal tests separate because they fall outside the manual’s intended scope. |
| PANDAPIPES-02 | Review | [Ambient handling](PANDAPIPES_CHECK.md) in the constructor and when resolving a reused network. Preserve explicit numeric overrides. |
| ATLITE-01 | Hold, low priority | An internal consistency check on 0.8.0 points to °C and a humidity fraction for the [correlation's inputs](https://github.com/PyPSA/atlite/blob/f9b9e1814e4dc6dcf952f81a60dc81436f6e0308/atlite/pv/irradiation.py#L69-L109). Only custom cutouts reach the code. Read the paper's units and validity range before proposing a conversion. |
| ATLITE-02 | Withdraw bundle | [Issue 464](https://github.com/PyPSA/atlite/issues/464) and [PR 467](https://github.com/PyPSA/atlite/pull/467) overlap tracker geometry. Isolate exactly zero horizontal rotation for later investigation. |
| OCHRE-01 | Review | [Coefficient choice and voltage forwarding](OCHRE_VOLTAGE.md) are independently testable. Check islanding before generalizing. |
| OCHRE-02 | Review | [Positive-demand backup misses](OCHRE_LOCKOUT.md) under ideal control without external overrides. Separate thermostatic control and timing restrictions. |

## Limits

This AI review compared earlier tests with public code, issues and contribution rules. It included the focused coefficient, constructor and derivative checks above. The full suites were not repeated, except three pandapipes test folders for PANDAPIPES-01. A bounded search can miss related work. None of these local results establishes maintainer acceptance, deployment or avoided emissions.

Use human-written descriptions for [PyPSA](https://github.com/PyPSA/PyPSA/blob/fe3ff3d7bc567b4c51e6bc747ed79d5b928a6492/.github/ISSUE_TEMPLATE/bug_report.yaml) and [atlite](https://github.com/PyPSA/atlite/pull/567). [pvlib](https://github.com/pvlib/pvlib-python/blob/ebdc82bd1b5bf2d176cb3fc3b2b8e05030d01a5e/AGENTS.md) requires human review and posting, discussion and an invitation before writing a fix. Set aside the earlier pvlib patches. Recheck the current project rules and open work before any report.

## Independent check, 24 December 2026

An AI session rechecked two items before any report. This is not maintainer or expert review. Nothing was posted.

**OCHRE-01: post a corrected copy.**

- **Upstream.** The default branch `main` is at `0bf05035` (30 November 2025). `dev` is at `92a78e41` (4 June 2026). Neither has changed since 21 December.
- **Defect.** Present on both. `run_zip` uses the real coefficients for reactive power and the reactive ones for real power, at `ochre/Equipment/Equipment.py` lines 220–221 on `main` and 215–216 on `dev`.
- **Bug, not convention.** The constructor labels the vectors real and reactive. Until July 2023 the method used `Zp`, `Ip`, `Pp` for real power. Commit [e12880d](https://github.com/NatLabRockies/OCHRE/commit/e12880ddc5648b9276c7dca9a20bbd9003fd221d) introduced the vectors and the swap.
- **Arithmetic.** The upstream method, extracted and run alone, gives 2.0 kW and 0.9025 kvar. The correct pair is 1.805 kW and 1 kvar.
- **Duplicates.** None found. [Issue 11](https://github.com/NatLabRockies/OCHRE/issues/11) is about parameter values. [Issue 107](https://github.com/NatLabRockies/OCHRE/issues/107) is about updating voltage within a time step.
- **Corrections.** The copy adds the commit history. It also says that the voltage input does not appear to reach equipment in a dwelling run, so users may see no effect today.

**PANDAPIPES-02: post a corrected copy, after one run of its example.**

- **Upstream.** The default branch `develop` is at `722f4961` (22 December 2026). `create.py` is unchanged since 21 December. `pipe_component.py` changed, but the fallback did not. It moved to lines 172–173.
- **Defect.** Present. `create_pipe` sets `text_k=0` at `src/pandapipes/create.py` line 469. The three sibling constructors use `None`.
- **Bug, not convention.** The docstring gives `None` as the default. The [parameter table](https://github.com/e2nIEE/pandapipes/blob/722f4961d5e81c0258774815d385aafdc7597fc8/doc/source/components/pipe/pipe_par.csv#L12) requires a value above 0. A June 2024 commit set `None`, and merge [a1df0a7](https://github.com/e2nIEE/pandapipes/commit/a1df0a7ca680bf9394a7ae54d8813dd2210c7fb4) replaced it with 0. The default was 293 in 0.10.0 and 0 in 0.11.0.
- **Arithmetic.** A hand calculation with constant heat capacity gives 88.37 kW at 0 K and 18.51 kW at 10 °C for the one-pipe case above. The recorded solver results are 88.35 and 18.51 kW.
- **Duplicates.** None found. [PR 895](https://github.com/e2nIEE/pandapipes/pull/895) adds a heat loss output and does not change the default.
- **Corrections.** The copy updates the links and line numbers, adds the history and a runnable pipe example, and follows the bug template.

**Not checked.** Neither package was installed or run in this session. The search covered GitHub issues and pull requests by keyword, so a report in other words could be missed. The pandapipes bug template asks for a dependency list, which must come from the person who runs the example. Neither project's contribution files that were read state a rule on AI assistance. Both copies disclose it.
