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
LINOPY-02 (see ../oss-audits-2/REVIEW.md) and batch 1's PP-01 and PP-03
(see ../oss-audits/REVIEW.md). Then run the case's repro (see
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
        rel, reps = PORTS[case]
        f = work / rel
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
