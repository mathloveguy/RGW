# PANDAPIPES-01 · Separate the pressure calculation from the endpoint report

Reversing the stored orientation of a single hydrogen pipe on pandapipes 0.19.0 leaves its physical source, sink and demand unchanged. In hydraulic-only mode both pressure and endpoint velocity pass the orientation check. In sequential mode pressure still passes but reported endpoint velocities fail. In bidirectional mode the delivery pressure also changes. NumPy and compiled Numba reproduce the two effects independently.

| Released mode | Pressure drop, forward / reverse (bar) | Reverse endpoint mass ratios, NumPy (from / to) | Same ratios, Numba |
|---|---:|---:|---:|
| Hydraulics | 0.961933 / 0.961933 | 1 / 1 | 1 / 1 |
| Sequential | 0.961933 / 0.961933 | 1.23578 / 0.80921 | 1 / 0.80921 |
| Bidirectional | 0.965948 / 0.863230 | 1.23578 / 0.80921 | 1 / 0.80921 |

Each ratio is `ρ A v / signed pipe mass flow` at the corresponding end, using absolute pressure, local temperature and the fluid's compressibility convention. It should equal one. Every forward case passed. This 20 km, 300 mm, level pipe carries 2 kg/s from a 50 bar, 353.15 K source with 283.15 K surroundings. Its sole outlet feeds the delivery junction, so outlet and junction temperatures coincide. Both thermal modes delivered 285.771277 K in either orientation. The manual specifies incompressible fluids as the intended use of temperature calculations. The gas runs establish code behavior. Field accuracy and effects on gas operations remain open. [Model scope](https://github.com/e2nIEE/pandapipes/blob/722f4961d5e81c0258774815d385aafdc7597fc8/doc/source/pipeflow/calculation_modes.rst#L17-L23)

**Causal check.** Applied separately on clean release copies, only the two hydraulic derivative files of the [earlier gas patch](patches/pandapipes_01_gas_reverse_flow_temperature.patch) restore the reversed bidirectional pressure drop to 0.965948 bar while leaving the endpoint ratios unchanged. Only its result-extraction changes restore all ratios to one while leaving the reversed bidirectional drop at 0.863230 bar. In reversed thermal flow, the hydraulic residual averages the named from-node temperature with the branch outlet, counting the outlet twice in this example. NumPy pairs reversed temperatures with the original topology's pressures. Numba also uses the outlet temperature for the upstream velocity factor. [Hydraulic residual](https://github.com/e2nIEE/pandapipes/blob/8886d90566e7346590a7c466a7be4008f81b0af0/src/pandapipes/pf/derivative_toolbox.py#L68-L81) · [Endpoint extraction](https://github.com/e2nIEE/pandapipes/blob/8886d90566e7346590a7c466a7be4008f81b0af0/src/pandapipes/pf/result_extraction.py#L86-L183)

**Upstream comparison.** PR 740 revised temperature-dependent properties. The release already uses flow-corrected node selection for branch density and viscosity. The pressure-residual and endpoint paths above still have their own temperature selection. We ran both backends from current develop `722f4961` and the open dispatch PR 886 head `ea7fa7d3`. Develop matched the release. PR 886 gave 0.966540 / 0.863759 bar bidirectionally with the same reverse endpoint ratios as the release. The checker confirmed the selected backend and a compiled Numba signature. [PR 740](https://github.com/e2nIEE/pandapipes/pull/740) · [Release property helpers](https://github.com/e2nIEE/pandapipes/blob/8886d90566e7346590a7c466a7be4008f81b0af0/src/pandapipes/properties/properties_toolbox.py#L171-L200) · [PR 886](https://github.com/e2nIEE/pandapipes/pull/886) · [Tested PR snapshot](https://github.com/e2nIEE/pandapipes/tree/ea7fa7d3c1c6aeefd5967705fdb02d1ee90142f0)

## A reporting error in the documented water mode

In a 2 km, two-section hot-water pipe, reversing the stored orientation makes `res_pipe.t_outlet_k` report **343.380556 K**, the halfway temperature. The solved delivery junction and physical outlet remain **334.974570 K**. Both backends on all three snapshots reproduce it. The extractor takes the last section in storage order; under reverse flow that section is upstream. This field was introduced to expose the branch's own outlet when multiple streams mix at a junction. [Original request](https://github.com/e2nIEE/pandapipes/issues/495) · [PR 648](https://github.com/e2nIEE/pandapipes/pull/648) · [Last-section selection](https://github.com/e2nIEE/pandapipes/blob/8886d90566e7346590a7c466a7be4008f81b0af0/src/pandapipes/pf/result_extraction.py#L246-L256)

The water control uses 353.15 K inlet, 283.15 K surroundings, 0.5 kg/s, constant heat capacity 4,180 J/(kg K), 100 mm diameter and heat-transfer coefficient 1 W/(m² K). For distance `x` in metres the independent solution is `283.15 + 70 exp(−π × 0.1 × x / (0.5 × 4180))`. Both internal section temperatures agree to 1e−8 K. The [outlet-reporting patch](pandapipes_flow_outlet.patch) selects the connected section whose flow-corrected downstream node is external and assigns its own outlet temperature to the pipe ID. Both orientations pass. A two-pipe mixing check retained separate outlets of 335.549709 and 305.097545 K at the shared 320.903905 K junction. The same patch passed the [earlier unsorted pipe-ID check](../oss-audits-3/flagship-pv-thermal-deep/repros/PANDAPIPES-04_repro.py). The reversal here also occurs with a single pipe numbered zero.

## Reproduce

Run from the repository root in a fresh Python 3.12 environment.

```sh
python3.12 -m venv /tmp/pandapipes-flow
. /tmp/pandapipes-flow/bin/activate
python -m pip install pandapipes==0.19.0 numba==0.68.1 numpy==2.5.5 pandas==2.3.3 scipy==1.16.3
audit=projects/grid-computation/oss-audits
python "$audit/pandapipes_flow.py"
site=$(python -c 'import sysconfig; print(sysconfig.get_path("purelib"))')
patch -p1 -d "$site" < "$audit/pandapipes_flow_outlet.patch"
python "$audit/pandapipes_flow.py" --water-fixed
```

For the gas intervention comparison, apply the `pf/derivative_toolbox*.py` or `pf/result_extraction.py` file changes from the earlier gas patch to separate unmodified copies of the release. Point `PYTHONPATH` at each copy's package parent and run the same script with `--gas-fix solver` or `--gas-fix endpoints`. For either upstream snapshot use its `src` directory as `PYTHONPATH` with no patch flags. These are local software checks. No upstream submission or measured climate effect.
