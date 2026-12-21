#!/usr/bin/env python3
"""Apply a Top 25 case's fix to a copy of the installed release.

See TOP25_RELEASE_CHECK.md, "Fixes on the releases". Usage:

    python top25_patch_check.py CASE SITE_PACKAGES OUTDIR

copies the case's package from SITE_PACKAGES into OUTDIR/CASE and changes it.
CASE is a Top 25 ID below or a path to any audit .patch file (the output
directory is then named after the file, e.g. for batch 4's patches).
The case's .patch hunks for non-test files are applied with `patch -p1/-p2`.
Hunks for test files are skipped, because the wheels ship no test suites.
CRLF target files are converted to LF first. Three cases whose patches do not
apply to the release (OCHRE-03, PP-05, PANDAPIPES-03) get the same edit as
exact string replacements, listed in PORTS, as do batch 2's LINOPY-01 and
LINOPY-02 (see ../oss-audits-2/REVIEW.md) and batch 1's PP-01, PP-02,
PP-03 and PYPSA-01 (see ../oss-audits/REVIEW.md), and the
sampled PP-08 and OCHRE-04 (see RELEASE_SAMPLE.md). Port targets are converted to LF too. A port may edit several files. Then run the case's repro (see
top25_release_check.py for adapted copies) with PYTHONPATH=OUTDIR/CASE and
expect exit 0.
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

PATCHES = {
    "OEMOF-03": "flagship-pv-thermal-deep/patches/OEMOF-03.patch",
    "OEMOF-07": "flagship-core-deep/patches/OEMOF-07.patch",
    "OEMOF-08": "bonus-fixes/patches/OEMOF-08.patch",
    "RDTOOLS-04": "flagship-opt-pv-deep/patches/RDTOOLS-04.patch",
    "RDTOOLS-05": "flagship-opt-pv-deep/patches/RDTOOLS-05.patch",
    "TESPY-03": "flagship-buildings-thermal-deep/patches/TESPY-03.patch",
    "CALLIOPE-05": "flagship-buildings-thermal-deep/patches/CALLIOPE-05.patch",
    "FINE-03": "grid-systems/patches/fine_03_conversion_dynamic_cyclic_wrap.patch",
    "PANDAPIPES-03": "flagship-pv-thermal-deep/patches/PANDAPIPES-03.patch",
    "OPENOA-03": "pv-wind-oa/patches/OPENOA-03.patch",
    "OCHRE-03": "flagship-buildings-thermal-deep/patches/OCHRE-03.patch",
    "DEMAND-02": "risk-iam-storage/patches/DEMAND-02.patch",
    "OSCM-01": "emissions-tools/patches/oscm_01.patch",
    "PVDEG-01": "pv-wind-oa/patches/PVDEG-01.patch",
    "HOPP-01": "natlab-hybrids/patches/hopp_01_heuristic_soc_infeasible.patch",
    "CYDETS-01": "risk-iam-storage/patches/CYDETS-01.patch",
    "egret_03": "grid-data-ops/patches/egret_03.patch",
    "gridstatus_02": "grid-data-ops/patches/gridstatus_02.patch",
    "FAIR-03": "climate-iam/patches/fair_03_ebm_timestep.patch",
    "FOXES-02": "renewables-bat/patches/foxes_02_bastankhah16_beta_factor.patch",
    "PP-05": "flagship-grid-deep/patches/PP-05.patch",
}
# Installed directory name when it differs from the patch's (fine 2.7.1 installs FINE).
INSTALLED = {"fine": "FINE"}

# The same edits as the patches, for releases whose text differs from the development branch.
PORTS = {
    "OCHRE-03": ("ochre/Equipment/HVAC.py", [
        ("'{self.end_use} EBM Baseline Power (kW)': self.capacity_ideal if self.use_ideal_capacity else None,",
         "'{self.end_use} EBM Baseline Power (kW)': self.capacity_ideal * self.eir / 1000 if self.use_ideal_capacity else None,")]),
    "PP-05": ("pandapower/control/controller/station_control.py", [
        ("self.q_set_mvar_bsc - (self.ub_voltage - self.vm_pu) * self.q_droop_mvar)",
         "self.q_set_mvar_bsc + (self.ub_voltage - self.vm_pu) * self.q_droop_mvar)"),
        ("self.q_set_mvar, self.q_set_mvar + (\n                                self.q_set_mvar_bsc - self.vm_pu) * self.q_droop_mvar)",
         "self.q_set_mvar, self.q_set_mvar_bsc + (self.vm_set_pu_bsc - self.vm_pu) * self.q_droop_mvar)")]),
    # pandapipes 0.18.0 has no normal compressibility; its normalisation is NORMAL_TEMPERATURE alone.
    "PANDAPIPES-03": ("pandapipes/component_models/pipe_component.py", [
        ("                factor = NORMAL_PRESSURE * node_pit[m_nodes, IdxNode.TINIT] / NORMAL_TEMPERATURE\n",
         "                t_from = node_pit[from_nodes, IdxNode.TINIT]\n                t_to = node_pit[to_nodes, IdxNode.TINIT]\n"
         "                t_mean = (t_from + t_to) / 2\n                base_factor = NORMAL_PRESSURE / NORMAL_TEMPERATURE\n"),
        ("                    t_from = node_pit[from_nodes, IdxNode.TINIT]\n                    t_to = node_pit[to_nodes, IdxNode.TINIT]\n"
         "                    args_from.append(t_from)",
         "                    args_from.append(t_from)"),
        ("args_mean.append((t_from + t_to) / 2)", "args_mean.append(t_mean)"),
        ("normfactor_mean = factor * fluid.get_compressibility(*args_mean) / p_mean",
         "normfactor_mean = base_factor * t_mean * fluid.get_compressibility(*args_mean) / p_mean"),
        ("normfactor_from = factor * fluid.get_compressibility(*args_from) / p_from",
         "normfactor_from = base_factor * t_from * fluid.get_compressibility(*args_from) / p_from"),
        ("normfactor_to = factor * fluid.get_compressibility(*args_to) / p_to",
         "normfactor_to = base_factor * t_to * fluid.get_compressibility(*args_to) / p_to")]),
    # Batch 3 sample (RELEASE_SAMPLE.md), pandapower 3.5.6: the same three expressions, other indentation.
    "PP-08": ("pandapower/grid_equivalents/ward_generation.py", [
        ("ward_parameter_no_power.shunt[i].real * sn / (net_external.res_bus.vm_pu[target_bus] ** 2),",
         "ward_parameter_no_power.shunt[i].real * sn,"),
        ("-ward_parameter_no_power.shunt[i].imag * sn / (net_external.res_bus.vm_pu[target_bus] ** 2),",
         "-ward_parameter_no_power.shunt[i].imag * sn,"),
        ("xward_parameter_no_power.shunt[i].real * sn / xward_parameter_no_power.vm_pu[i] ** 2,",
         "xward_parameter_no_power.shunt[i].real * sn,")]),
    # OCHRE-04, ochre-nrel 0.9.2: the same three edits; the release uses single quotes.
    "OCHRE-04": ("ochre/Equipment/HVAC.py", [
        ("    def run_two_speed_control(self):\n        mode = super().run_thermostat_control()",
         "    def run_two_speed_control(self):\n        prev_speed_idx = self.speed_idx\n"
         "        mode = super().run_thermostat_control()"),
        ("\n\n        # mode = mode if mode is not None else self.mode\n        prev_speed_idx = self.speed_idx\n", "\n"),
        ("            elif high_mode == 'Off':\n                speed = 1\n            else:\n                speed = self.speed_idx\n",
         "            elif high_mode == 'Off':\n                speed = 1\n            else:\n"
         "                speed = 1 if self.mode == 'Off' else self.speed_idx\n"),
        ("        # Enforce minimum on times for speed\n"
         "        if self.time_in_speed < self.min_time_in_speed[prev_speed_idx - 1]:",
         "        # Enforce minimum on times for speed (only when already running)\n"
         "        if prev_speed_idx > 0 and self.time_in_speed < self.min_time_in_speed[prev_speed_idx - 1]:")]),
    # Batch 1 (oss-audits/patches), pandapower 3.5.6: the same edits; the release differs only in formatting.
    "pandapower_01_opf_gen_vm_limits": ("pandapower/build_gen.py", [
        ('        v_max_bound = ppc["bus"][gen_buses, VMAX] < net["gen"]["max_vm_pu"].values[gen_is]\n',
         '        gen_max_vm = net["gen"]["max_vm_pu"].to_numpy(dtype=float, na_value=np.nan)[gen_is]\n'
         '        v_max_bound = ppc["bus"][gen_buses, VMAX] < gen_max_vm\n'),
        ('            # set only vm of gens which do not violate the limits\n'
         '            ppc["bus"][gen_buses[~v_max_bound], VMAX] = net["gen"]["max_vm_pu"].values[gen_is][~v_max_bound]\n'
         '        else:\n            # set vm of all gens\n'
         '            ppc["bus"][gen_buses, VMAX] = net["gen"]["max_vm_pu"].values[gen_is]\n',
         '        valid_max = ~np.isnan(gen_max_vm) & ~v_max_bound\n        if np.any(valid_max):\n'
         '            np.fmin.at(ppc["bus"][:, VMAX], gen_buses[valid_max], gen_max_vm[valid_max])\n'),
        ('        v_min_bound = net["gen"]["min_vm_pu"].values[gen_is] < ppc["bus"][gen_buses, VMIN]\n',
         '        gen_min_vm = net["gen"]["min_vm_pu"].to_numpy(dtype=float, na_value=np.nan)[gen_is]\n'
         '        v_min_bound = gen_min_vm < ppc["bus"][gen_buses, VMIN]\n'),
        ('            # set only vm of gens which do not violate the limits\n'
         '            ppc["bus"][gen_buses[~v_max_bound], VMIN] = net["gen"]["min_vm_pu"].values[gen_is][~v_min_bound]\n'
         '        else:\n            # set vm of all gens\n'
         '            ppc["bus"][gen_buses, VMIN] = net["gen"]["min_vm_pu"].values[gen_is]\n',
         '        valid_min = ~np.isnan(gen_min_vm) & ~v_min_bound\n        if np.any(valid_min):\n'
         '            np.fmax.at(ppc["bus"][:, VMIN], gen_buses[valid_min], gen_min_vm[valid_min])\n')]),
    "pandapower_03_3ph_trafo_loading_power": ("pandapower/results_branch.py", [
        ('        ld_trafo = ld_trafo / net["trafo"]["sn_mva"].values[:, np.newaxis] * 3. * 100.\n',
         '        ld_trafo = ld_trafo / net["trafo"]["sn_mva"].values * 3. * 100.\n')]),
    # PP-02 changes two files; the release lacks type hints and uses %-formatting.
    "pandapower_02_3ph_zero_seq_ext_grid": [
        ("pandapower/pd2ppc_zero.py", [
            ('def _add_ext_grid_sc_impedance_zero(net, ppc):\n    mode = net["_options"]["mode"]\n',
             'def _get_ext_grid_sc_admittance_zero(net, ppc):\n    mode = net["_options"]["mode"]\n'),
            ("    eg = net[\"ext_grid\"][is_egs]\n    if len(eg) == 0:\n        return\n",
             "    eg = net[\"ext_grid\"][is_egs]\n    if len(eg) == 0:\n"
             "        return np.array([], dtype=np.int64), np.array([], dtype=float), np.array([], dtype=float)\n"),
            ('    r_grid = rx * x_grid\n    eg["r"] = r_grid\n    eg["x"] = x_grid\n\n    # ext_grid zero sequence impedance\n',
             "\n    # ext_grid zero sequence impedance\n"),
            ("    buses, gs, bs = _sum_by_group(eg_buses_ppc, y0_grid.real, y0_grid.imag)\n"
             '    ppc["bus"][buses, GS] = gs\n',
             "    return _sum_by_group(eg_buses_ppc, y0_grid.real, y0_grid.imag)\n\n\n"
             "def _add_ext_grid_sc_impedance_zero(net, ppc):\n"
             "    buses, gs, bs = _get_ext_grid_sc_admittance_zero(net, ppc)\n"
             "    if len(buses) == 0:\n        return\n"
             '    ppc["bus"][buses, GS] = gs\n')]),
        ("pandapower/pf/runpp_3ph.py", [
            ("from pandapower.pd2ppc import _pd2ppc_recycle\n",
             "from pandapower.pd2ppc import _pd2ppc_recycle\n"
             "from pandapower.pd2ppc_zero import _get_ext_grid_sc_admittance_zero\n"),
            ("    _, ppci0 = _pd2ppc_recycle(net, 0, recycle=recycle)\n",
             "    _, ppci0 = _pd2ppc_recycle(net, 0, recycle=recycle)\n"
             "    eg_buses_0, gs_eg0, bs_eg0 = _get_ext_grid_sc_admittance_zero(net, ppci0)\n"),
            ('    ppci0["bus"][ref, GS] -= gs_eg\n    ppci0["bus"][ref, BS] -= bs_eg\n'
             '    ppci2["bus"][ref, GS] -= gs_eg\n    ppci2["bus"][ref, BS] -= bs_eg\n',
             '    ppci0["bus"][eg_buses_0, GS] -= gs_eg0\n    ppci0["bus"][eg_buses_0, BS] -= bs_eg0\n'
             '    ppci2["bus"][eg_buses_0, GS] -= gs_eg\n    ppci2["bus"][eg_buses_0, BS] -= bs_eg\n'),
            ('    ppci0["bus"][ref, GS] += gs_eg\n    ppci0["bus"][ref, BS] += bs_eg\n'
             '    ppci2["bus"][ref, GS] += gs_eg\n    ppci2["bus"][ref, BS] += bs_eg\n',
             '    ppci0["bus"][eg_buses_0, GS] += gs_eg0\n    ppci0["bus"][eg_buses_0, BS] += bs_eg0\n'
             '    ppci2["bus"][eg_buses_0, GS] += gs_eg\n    ppci2["bus"][eg_buses_0, BS] += bs_eg\n')]),
    ],
    # PYPSA-01, pypsa 1.4.0: the release takes one cost variable from `lookup` instead of
    # `cost_variables`; the same edit drops the port suffix and keeps the Link p0 fallback.
    "pypsa_01_opex_reference_var": ("pypsa/statistics/expressions.py", [
        ("                    attr = lookup.query(cost_type).loc[c].index.item() + port\n",
         "                    attr = lookup.query(cost_type).loc[c].index.item()\n"),
        ("                    p = n.c[c].dynamic[attr]\n                    var = p * p if",
         "                    p = (\n                        n.c[c].dynamic.p0\n"
         "                        if n.c[c].dynamic[attr].empty and attr == \"p\" and c == \"Link\"\n"
         "                        else n.c[c].dynamic[attr]\n                    )\n"
         "                    var = p * p if")]),
    # Batch 2 (oss-audits-2/patches). linopy 0.10.1 has no sparse CSRStore, so LINOPY-02
    # gets only the dense-mode edits.
    "linopy_01_dualize_scaling": ("linopy/dualization.py", [
        ("    m1 = m.copy()\n",
         "    m1 = m.copy()\n    m1.objective.scaling = 1.0\n    for var in m1.variables.data.values():\n"
         "        var.scaling = 1.0\n    for con in m1.constraints.data.values():\n        con.scaling = 1.0\n")]),
    "linopy_02_rolling_min_periods": ("linopy/expressions.py", [
        ("    rolling: DatasetRolling\n    model: Any\n\n",
         "    rolling: DatasetRolling\n    model: Any\n    min_periods: int | None = None\n\n"),
        ('        ds = assign_multiindex_safe(ds, const=data.const.sum("_rolling_term"))\n'
         "        return LinearExpression(ds, self.model)\n",
         '        ds = assign_multiindex_safe(ds, const=data.const.sum("_rolling_term"))\n'
         "        expr = LinearExpression(ds, self.model)\n        if self.min_periods is not None:\n"
         '            valid = (data["vars"] >= 0).any(TERM_DIM) | data["const"].notnull()\n'
         '            enough = valid.sum("_rolling_term") >= self.min_periods\n'
         "            expr = expr.where(enough)\n        return expr\n"),
        ("        return LinearExpressionRolling(rolling, model=self.model)\n",
         "        return LinearExpressionRolling(\n            rolling, model=self.model, min_periods=min_periods\n        )\n")]),
}


def is_test(path):
    parts = path.split("/")
    return any(p in ("test", "tests") for p in parts) or parts[-1].startswith("test_")


def source_blocks(patch_text):
    for block in re.split(r"(?m)^(?=diff --git )", patch_text):
        m = re.search(r"(?m)^\+\+\+ b/(\S+)", block)
        if m and not is_test(m.group(1)):
            path = m.group(1)
            yield (path[4:] if path.startswith("src/") else path), block, (2 if path.startswith("src/") else 1)


def main(case, site_packages, outdir):
    sp = Path(site_packages)
    patch_file = HERE / PATCHES[case] if case in PATCHES else Path(case)
    case = case if case in PATCHES else patch_file.stem
    work = Path(outdir).resolve() / case
    if work.exists():
        sys.exit(f"{work} exists; remove it first")
    blocks = list(source_blocks(patch_file.read_text()))
    work.mkdir(parents=True)
    for root in sorted({rel.split("/")[0] for rel, _, _ in blocks}):
        shutil.copytree(sp / INSTALLED.get(root, root), work / root)
    if case in PORTS:
        ports = PORTS[case] if isinstance(PORTS[case], list) else [PORTS[case]]
        for rel, reps in ports:
            f = work / rel
            raw = f.read_bytes()
            if b"\r\n" in raw:
                f.write_bytes(raw.replace(b"\r\n", b"\n"))
                print(f"{case}: converted {rel} from CRLF to LF")
            text = f.read_text()
            for old, new in reps:
                assert text.count(old) == 1, (case, old[:60])
                text = text.replace(old, new)
            f.write_text(text)
            print(f"{case}: ported {len(reps)} replacement(s) into {rel}")
    else:
        for rel, block, strip in blocks:
            target = work / rel
            raw = target.read_bytes()
            if b"\r\n" in raw:
                target.write_bytes(raw.replace(b"\r\n", b"\n"))
                print(f"{case}: converted {rel} from CRLF to LF")
            res = subprocess.run(["patch", f"-p{strip}", "-d", str(work), "--forward", "--no-backup-if-mismatch"],
                                 input=block, capture_output=True, text=True)
            print(f"{case}: {res.stdout.strip()}")
            if res.returncode:
                sys.exit(f"{case}: patch failed")
    print(f"PYTHONPATH={work}")


if __name__ == "__main__":
    if len(sys.argv) != 4 or not (sys.argv[1] in PATCHES or sys.argv[1].endswith(".patch")):
        sys.exit(__doc__ + "\nCases: " + ", ".join(PATCHES))
    main(*sys.argv[1:])
