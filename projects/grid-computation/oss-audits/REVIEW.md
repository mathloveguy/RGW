# Which first-batch findings warrant a report?

21 December 2026 · Review of [16 reproductions in seven libraries](README.md)

**All ten review cases persist in the current PyPI releases.** Each was rerun against the installed package ([checks below](#checks-on-released-packages)). Ten cases merit human review, including one possible comment on an existing issue. Five need more evidence. Withdraw one combined proposal. These dispositions supersede the earlier readiness and novelty claims. No first-batch report has been submitted.

## Checks on released packages

21 December 2026 · Each script imports the current PyPI release in a clean Python 3.12 environment and exits 0 when the release behaves as recorded. All six do. The setup commands are in each script's header.

| ID | Release | Script | Result |
|---|---|---|---|
| OCHRE-01 | ochre-nrel 0.9.2 | [`release_check_ochre.py`](release_check_ochre.py) | `run_zip` returns (2.0000 kW, 0.9025 kvar) at 0.95 pu for 2 kW constant impedance and 1 kvar constant power, against (1.8050, 1.0000). The documented call `dwelling.update(schedule_inputs={"Voltage (-)": 0.95})` never reaches the 10 ZIP objects of the bundled house. Over six hours its real and reactive power equal the 1.00 pu run, while the results report 0.95. |
| PANDAPIPES-02 | pandapipes 0.18.0 | [`release_check_pandapipes.py`](release_check_pandapipes.py) | 1 km of `ISOPLUS_DRE100_STD` at 85 °C, 1 kg/s, ambient 283.15 K. With `text_k` omitted, `create_pipe` stores 0 K and the outlet is 63.93 °C, about 88.07 kW lost. An explicit 283.15 K, or `create_pipe_from_parameters` with it omitted, gives 80.59 °C and about 18.42 kW. No warning is raised. |
| PP-01 | pandapower 3.3.3 | [`release_check_pandapower.py`](release_check_pandapower.py) | IEEE 14 with individual bounds writes lower limits [1.05, 0.94, 0.96, 0.96] at the generator buses instead of [0.94, 1.05, 0.96, 0.96]. Generator 1 solves at 1.02877 pu, below its 1.05 minimum. The NaN case of the [earlier script](repro_pandapower_01_opf_gen_vm_limits.py) also reproduces unchanged. |
| PP-03 | pandapower 3.3.3 | same | On CIGRE LV the three transformers report 321.80%, 79.65% and 241.29%. Run alone, each reports 117.87%, 105.47% and 120.64%. CIGRE MV with two transformers raises a broadcast `ValueError`. |
| OEMOF-01 | oemof.solph 0.6.7 | [`release_check_oemof.py`](release_check_oemof.py) | A fixed 100 MW demand with 60 MW existing invests 40 MW under convex operation and 100 MW under `NonConvex` operation. The package documents and rejects `existing` only with `Investment(nonconvex=True)`. |
| OEMOF-02 | oemof.solph 0.6.7 | same | Configured with `custom_properties` as in the class docstring, a motoric `GenericCHP` builds 24 upper and 0 lower flue-gas and heat constraints over 24 steps. |
| PYPSA-01 | pypsa 1.4.0 | [`release_check_pypsa.py`](release_check_pypsa.py) | For a 55% Process, the default `statistics.opex()` gives 3,272.727. The objective's Process term is 1,800.000, which is the objective minus fuel cost. The ratio is 1/0.55. |
| PYPSA-03 | pypsa 1.4.0 | same | With `transmission_losses=3`, a transformer keeps p0 + p1 = 0 against a solved loss of 2.293. The line matches its loss, 14.515. Generation minus load equals both losses together. |
| PVLIB-01 | pvlib 0.16.2 | [`release_check_pvlib.py`](release_check_pvlib.py) | For an illustrative reverse-biased cell, `bishop88` returns −0.830086 A/V. A centered difference gives −0.155407, as does the same expression with −1/Vbr restored. |
| PVLIB-02 | pvlib 0.16.2 | same | With a CEC DC model and the PVWatts inverter, `results.ac` is a seven-column DataFrame. `ModelChainResult` declares a Series. |

**What the OCHRE check adds.** The dropped voltage hides the reversed scaling. A released dwelling in co-simulation therefore responds to no voltage at all. Restoring the voltage path alone would expose the reversal. With the package's default ZIP parameters, real power at 0.95 pu would be 0.744 of nominal rather than 0.979 for heat pump heaters and pool, spa and well pumps, and 0.731 rather than 0.934 for refrigerators and freezers. Across the 32 rows used by OCHRE the error is −23.9% to +10.8% at 0.95 pu and −9.3% to +29.7% at 1.05 pu. A fix should change both together. The shipped `test_run_zip` encodes the intended scaling, but all seven tests in that module fail during setup under the current API, so none guards it.

**What the pandapipes check adds.** In this release, 62 of the 66 `ISOPLUS_DRE` types have a heat transfer coefficient. The four `DRE700–1000_2x` types have none and are unaffected. The [earlier record](README.md) said all 66.

**Limits.** Only PyPI releases were checked. This session could not read the upstream repositories, so development branches and issues opened since the earlier audit remain unchecked. A release check shows that installed versions behave this way, not that maintainers regard it as a defect. Search existing issues before any report.

## Original small checks

1. OCHRE's [constructor](https://github.com/NatLabRockies/OCHRE/blob/92a78e4161eeb26a0a35b96169a37f6f5229a3a0/ochre/Equipment/Equipment.py#L67-L72) sets the real and then the reactive ZIP vectors. Give 2 kW constant impedance and 1 kvar constant power. At 0.95 per unit the expected pair is (2 × 0.95², 1) = **(1.805 kW, 1 kvar)**. Executing the isolated [method](https://github.com/NatLabRockies/OCHRE/blob/92a78e4161eeb26a0a35b96169a37f6f5229a3a0/ochre/Equipment/Equipment.py#L198-L216) on a minimal object gave **(2 kW, 0.9025 kvar)**. The two scalings are reversed. The [release](https://github.com/NatLabRockies/OCHRE/blob/0bf050355048a92301ece3122f8e5043889ad81c/ochre/Equipment/Equipment.py#L203-L221) has the same implementation. Confirm against the imported package before proposing a change on dev.
2. Inspect [create_pipe](https://github.com/e2nIEE/pandapipes/blob/d0804a3f72a275a941aa5a079d0553dfabe374c3/src/pandapipes/create.py#L468-L489) and the three related constructors. Only this signature defaults to 0 K. Its siblings use None. [Pipe initialization](https://github.com/e2nIEE/pandapipes/blob/d0804a3f72a275a941aa5a079d0553dfabe374c3/src/pandapipes/component_models/pipe_component.py#L171-L172) substitutes ambient temperature only for missing values. Compare the omitted argument with an explicit ambient input. The older example's 140.24 versus 25.78 kW heat loss depends on that particular network.

## Decisions by case

| ID | Decision | Scope or remaining check |
|---|---|---|
| PYPSA-01 | Review | Compare default Process operating expenses with [reference dispatch](https://github.com/PyPSA/PyPSA/blob/fe3ff3d7bc567b4c51e6bc747ed79d5b928a6492/pypsa/optimization/optimize.py#L327-L357). Exclude custom filtering and allocation. |
| PYPSA-02 | Hold | Establish how [lifetime cycle budgets](https://github.com/PyPSA/PyPSA/pull/2006) treat representative periods. The emissions contrast depends on that interpretation. |
| PYPSA-03 | Review | Compare transformer port sums to solved loss. [Post-processing](https://github.com/PyPSA/PyPSA/blob/fe3ff3d7bc567b4c51e6bc747ed79d5b928a6492/pypsa/optimization/optimize.py#L1371-L1375) updates lines alone. Keep rolling windows separate. |
| PP-01 | Review | Isolate [unequal voltage-limit masks](https://github.com/e2nIEE/pandapower/blob/9860f086ccfa9b3a578b5a7c5c6a536e832fa183/pandapower/build_gen.py#L157-L177) after editing individual bounds. |
| PP-02 | Hold | Check the unequal-sequence case without shunts against [PR 3405](https://github.com/e2nIEE/pandapower/pull/3405/files). |
| PP-03 | Review | Demonstrate both a two-transformer exception and silent three-transformer [rating-axis mismatch](https://github.com/e2nIEE/pandapower/blob/9860f086ccfa9b3a578b5a7c5c6a536e832fa183/pandapower/results_branch.py#L404-L411). |
| PVLIB-01 | Review | Discuss the missing breakdown chain factor on [issue 1757](https://github.com/pvlib/pvlib-python/issues/1757). The centered derivative at −10 V in the recorded cell case was −0.031106 A/V versus −0.166017 from the [expression](https://github.com/pvlib/pvlib-python/blob/ebdc82bd1b5bf2d176cb3fc3b2b8e05030d01a5e/pvlib/singlediode.py#L165-L199). |
| PVLIB-02 | Review | [Unexpected AC return shape](https://github.com/pvlib/pvlib-python/blob/ebdc82bd1b5bf2d176cb3fc3b2b8e05030d01a5e/pvlib/modelchain.py#L729-L749) only. Summing outputs derived from voltage, current and power cannot quantify excess energy. |
| OEMOF-01 | Review | Use [the single-period case](https://github.com/oemof/oemof-solph/blob/cb22cd570f5d717f02c76d228b8bd07d70691f13/src/oemof/solph/flows/_invest_non_convex_flow_block.py#L225-L289) with convex investment and nonconvex operation. A 100 MW peak with 60 MW existing should require only 40 MW new. |
| OEMOF-02 | Review | Count constructed [motoric CHP constraints](https://github.com/oemof/oemof-solph/blob/cb22cd570f5d717f02c76d228b8bd07d70691f13/src/oemof/solph/components/_generic_chp.py#L500-L539) for custom properties, zero versus 24 expected in each family. |
| PANDAPIPES-01 | Hold | Separate solver and endpoint effects. Check both backends after [dispatch changes](https://github.com/e2nIEE/pandapipes/pull/886). |
| PANDAPIPES-02 | Review | Single-pipe ambient default confirmed on 0.18.0. Search existing issues before reporting. |
| ATLITE-01 | Hold | Verify the [correlation's input units](https://github.com/PyPSA/atlite/blob/f9b9e1814e4dc6dcf952f81a60dc81436f6e0308/atlite/pv/irradiation.py#L69-L109) and validity range before proposing a conversion. |
| ATLITE-02 | Withdraw bundle | [Issue 464](https://github.com/PyPSA/atlite/issues/464) and [PR 467](https://github.com/PyPSA/atlite/pull/467) overlap tracker geometry. Isolate exactly zero horizontal rotation for later investigation. |
| OCHRE-01 | Review | ZIP reversal and dropped voltage input confirmed on 0.9.2. Report them together. |
| OCHRE-02 | Hold | At [lockout](https://github.com/NatLabRockies/OCHRE/blob/92a78e4161eeb26a0a35b96169a37f6f5229a3a0/ochre/Equipment/HVAC.py#L1235-L1268), record actual positive heating demand before counting missed calls. An off step may be normal. |

## Limits

This AI review compared earlier tests with public code, issues and contribution rules. It included the focused coefficient, constructor and derivative checks above. The full suites were not repeated. A bounded search can miss related work. None of these local results establishes maintainer acceptance, deployment or avoided emissions.

Use human-written descriptions for [PyPSA](https://github.com/PyPSA/PyPSA/blob/fe3ff3d7bc567b4c51e6bc747ed79d5b928a6492/.github/ISSUE_TEMPLATE/bug_report.yaml) and [atlite](https://github.com/PyPSA/atlite/pull/567). [pvlib](https://github.com/pvlib/pvlib-python/blob/ebdc82bd1b5bf2d176cb3fc3b2b8e05030d01a5e/AGENTS.md) requires human review and posting, discussion and an invitation before writing a fix. Set aside the earlier pvlib patches. Recheck the current project rules and open work before any report.
