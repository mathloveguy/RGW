# Which first-batch findings warrant a report?

21 December 2026 · Review of [16 reproductions in seven libraries](README.md)

**Start with OCHRE-01 and PANDAPIPES-02.** Both have a short check that isolates a single implementation choice. Thirteen cases merit human review, including one possible comment on an existing issue. Two need more evidence. Withdraw one combined proposal. These dispositions supersede the earlier readiness and novelty claims. No first-batch report has been submitted.

## Two small checks

1. OCHRE's [constructor](https://github.com/NatLabRockies/OCHRE/blob/92a78e4161eeb26a0a35b96169a37f6f5229a3a0/ochre/Equipment/Equipment.py#L67-L72) sets the real and then the reactive ZIP vectors. Give 2 kW constant impedance and 1 kvar constant power. At 0.95 per unit the expected pair is (2 × 0.95², 1) = **(1.805 kW, 1 kvar)**. Executing the isolated [method](https://github.com/NatLabRockies/OCHRE/blob/92a78e4161eeb26a0a35b96169a37f6f5229a3a0/ochre/Equipment/Equipment.py#L198-L216) on a minimal object gave **(2 kW, 0.9025 kvar)**. The two scalings are reversed. The [release](https://github.com/NatLabRockies/OCHRE/blob/0bf050355048a92301ece3122f8e5043889ad81c/ochre/Equipment/Equipment.py#L203-L221) has the same implementation. Confirm against the imported package before proposing a change on dev.
2. Inspect [create_pipe](https://github.com/e2nIEE/pandapipes/blob/d0804a3f72a275a941aa5a079d0553dfabe374c3/src/pandapipes/create.py#L468-L489) and the three related constructors. Only this signature defaults to 0 K. Its siblings use None. [Pipe initialization](https://github.com/e2nIEE/pandapipes/blob/d0804a3f72a275a941aa5a079d0553dfabe374c3/src/pandapipes/component_models/pipe_component.py#L171-L172) substitutes ambient temperature only for missing values. Compare the omitted argument with an explicit ambient input. The older example's 140.24 versus 25.78 kW heat loss depends on that particular network.

## Follow-up checks, 22 December 2026

Both checks above are done. OCHRE-02, PP-02 and PANDAPIPES-01 move from hold to review. Each script runs in under a minute.

- **OCHRE-01 is two defects, and one hides the other.** The documented call `dwelling.update(schedule_inputs={"Voltage (-)": 0.95})` changes nothing: the voltage never reaches the equipment. Forwarding it exposes the reversed real and reactive factors. In a one-day January run of a bundled home, a 5% voltage cut then lowers electricity use by 21.3%. With both fixed the cut is 2.5%. In July the figures are 14.6% and 2.9%. Fix both together, or studies of energy savings from lower voltage would be badly overstated. [Script](check_ochre_01_split.py), OCHRE 0.9.2. The `dev` branch agrees within 0.2 percentage points.
- **PANDAPIPES-02 is confirmed on one pipe.** A 1 km `ISOPLUS_DRE100_STD` pipe with 85 °C supply and 10 °C ambient loses 88.35 kW when `text_k` is omitted and 18.51 kW when ambient is given explicitly. Omitting it gives the same result as 0 K. [Script](check_pandapipes_02_single_pipe.py), pandapipes 0.19.0. The bug was still on `develop` on 22 December.
- **OCHRE-02 does skip real heating demand.** With a −1.11 °C lockout, OCHRE's own ideal demand was positive in all 258 lockout steps where the unit was off, out of 669 in two weeks. Median demand was 4.24 kW. In the unmodified example home it was positive in 5 of 8 such steps. Demand not met in one step partly returns in the next, so do not add the steps up as lost energy. [Script](check_ochre_02_demand.py), OCHRE 0.9.2. The `dev` branch behaves the same way (270 steps).
- **PP-02 is separate from PR 3405.** On a feeder with no shunts and one line at the source bus, the external grid must supply exactly what the line draws in each phase. At 1,000 MVA pandapower reports 141.9, 29.0 and −58.1 kW against 93.3, 9.7 and 9.7 kW in the line. Running the [reproduction](repro_pandapower_02_3ph_zero_seq_ext_grid.py) on the head of [PR 3405](https://github.com/e2nIEE/pandapower/pull/3405) (`06a7c2c3`) gives the same numbers. That PR edits a neighbouring line, so mention it.
- **PANDAPIPES-01 is a solver error and a reporting error.** Drawing the same hydrogen pipe in the opposite direction changes its pressure drop by −10.63% with one section and −0.56% with 20, in both NumPy and Numba. Fixing only the solver code removes this. Reported end velocities are also wrong by up to 24%, differently in each backend, and fixing only the result code removes that. With gas and soil at the same temperature neither error appears. [Script](check_pandapipes_01_direction.py), pandapipes `develop` at `b9622a6d`. The open backend refactor, [PR 886](https://github.com/e2nIEE/pandapipes/pull/886), shows the same errors at `ea7fa7d`.

## Decisions by case

| ID | Decision | Scope or remaining check |
|---|---|---|
| PYPSA-01 | Review | Compare default Process operating expenses with [reference dispatch](https://github.com/PyPSA/PyPSA/blob/fe3ff3d7bc567b4c51e6bc747ed79d5b928a6492/pypsa/optimization/optimize.py#L327-L357). Exclude custom filtering and allocation. |
| PYPSA-02 | Hold | Establish how [lifetime cycle budgets](https://github.com/PyPSA/PyPSA/pull/2006) treat representative periods. The emissions contrast depends on that interpretation. |
| PYPSA-03 | Review | Compare transformer port sums to solved loss. [Post-processing](https://github.com/PyPSA/PyPSA/blob/fe3ff3d7bc567b4c51e6bc747ed79d5b928a6492/pypsa/optimization/optimize.py#L1371-L1375) updates lines alone. Keep rolling windows separate. |
| PP-01 | Review | Isolate [unequal voltage-limit masks](https://github.com/e2nIEE/pandapower/blob/9860f086ccfa9b3a578b5a7c5c6a536e832fa183/pandapower/build_gen.py#L157-L177) after editing individual bounds. |
| PP-02 | Review | Phase powers at the external grid, without shunts. Independent of [PR 3405](https://github.com/e2nIEE/pandapower/pull/3405/files). |
| PP-03 | Review | Demonstrate both a two-transformer exception and silent three-transformer [rating-axis mismatch](https://github.com/e2nIEE/pandapower/blob/9860f086ccfa9b3a578b5a7c5c6a536e832fa183/pandapower/results_branch.py#L404-L411). |
| PVLIB-01 | Review | Discuss the missing breakdown chain factor on [issue 1757](https://github.com/pvlib/pvlib-python/issues/1757). The centered derivative at −10 V in the recorded cell case was −0.031106 A/V versus −0.166017 from the [expression](https://github.com/pvlib/pvlib-python/blob/ebdc82bd1b5bf2d176cb3fc3b2b8e05030d01a5e/pvlib/singlediode.py#L165-L199). |
| PVLIB-02 | Review | [Unexpected AC return shape](https://github.com/pvlib/pvlib-python/blob/ebdc82bd1b5bf2d176cb3fc3b2b8e05030d01a5e/pvlib/modelchain.py#L729-L749) only. Summing outputs derived from voltage, current and power cannot quantify excess energy. |
| OEMOF-01 | Review | Use [the single-period case](https://github.com/oemof/oemof-solph/blob/cb22cd570f5d717f02c76d228b8bd07d70691f13/src/oemof/solph/flows/_invest_non_convex_flow_block.py#L225-L289) with convex investment and nonconvex operation. A 100 MW peak with 60 MW existing should require only 40 MW new. |
| OEMOF-02 | Review | Count constructed [motoric CHP constraints](https://github.com/oemof/oemof-solph/blob/cb22cd570f5d717f02c76d228b8bd07d70691f13/src/oemof/solph/components/_generic_chp.py#L500-L539) for custom properties, zero versus 24 expected in each family. |
| PANDAPIPES-01 | Review | Report the solver and result errors as two items. Both need a temperature drop along the pipe. |
| PANDAPIPES-02 | Review | The single-pipe check above confirms it. |
| ATLITE-01 | Hold | Verify the [correlation's input units](https://github.com/PyPSA/atlite/blob/f9b9e1814e4dc6dcf952f81a60dc81436f6e0308/atlite/pv/irradiation.py#L69-L109) and validity range before proposing a conversion. |
| ATLITE-02 | Withdraw bundle | [Issue 464](https://github.com/PyPSA/atlite/issues/464) and [PR 467](https://github.com/PyPSA/atlite/pull/467) overlap tracker geometry. Isolate exactly zero horizontal rotation for later investigation. |
| OCHRE-01 | Review | Report the dropped voltage and the reversed factors together. |
| OCHRE-02 | Review | [Lockout](https://github.com/NatLabRockies/OCHRE/blob/92a78e4161eeb26a0a35b96169a37f6f5229a3a0/ochre/Equipment/HVAC.py#L1235-L1268) turns off backup heat while demand is positive, in ideal-capacity mode. |

## Limits

This AI review compared earlier tests with public code, issues and contribution rules. It included the focused coefficient, constructor and derivative checks above. The full suites were not repeated. A bounded search can miss related work. None of these local results establishes maintainer acceptance, deployment or avoided emissions.

Use human-written descriptions for [PyPSA](https://github.com/PyPSA/PyPSA/blob/fe3ff3d7bc567b4c51e6bc747ed79d5b928a6492/.github/ISSUE_TEMPLATE/bug_report.yaml) and [atlite](https://github.com/PyPSA/atlite/pull/567). [pvlib](https://github.com/pvlib/pvlib-python/blob/ebdc82bd1b5bf2d176cb3fc3b2b8e05030d01a5e/AGENTS.md) requires human review and posting, discussion and an invitation before writing a fix. Set aside the earlier pvlib patches. Recheck the current project rules and open work before any report.
