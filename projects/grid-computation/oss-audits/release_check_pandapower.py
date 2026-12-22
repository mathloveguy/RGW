#!/usr/bin/env python3
"""PP-01 (mask case), PP-02 and PP-03 against the released package (pandapower 3.5.6 from PyPI; also 3.3.3).

PP-01. IEEE 14-bus OPF with individual generator bounds: min_vm_pu
[0.90, 1.05, 0.96, 0.96] and max_vm_pu [1.06, 1.10, 1.06, 1.06]. The upper
check flags generator 1 and the lower check flags generator 0. Report the
lower limits written to the internal bus table. Expected: generator 0's bus
keeps the bus limit 0.94 and generator 1's bus takes 1.05.

PP-02. A 0.4 kV feeder without any bus shunt: external grid (rx 0.1,
x0/x 3.0, r0/x0 0.5), 200 m line, 80/10/10 kW unbalanced load. The grid bus has
nothing else connected, so each phase's reported grid power must equal the
line's from-end power. The control uses equal sequence impedances (x0/x 1.0,
r0/x0 0.1). The earlier script uses a development-branch API and fails here.

PP-03. CIGRE LV with three transformers and unbalanced loads (the network of
repro_pandapower_03_3ph_trafo_loading_power.py), runpp_3ph(trafo_loading="power").
Compare reported loading with the same transformer run alone (the other two
removed), where the (3, 1) / (1, 1) broadcast is harmless. Also run CIGRE MV,
which has two transformers.

Setup used on 21 December 2026 (Python 3.12):
    python3.12 -m venv venv && . venv/bin/activate && pip install pandapipes==0.18.0 numba
(pandapipes 0.18.0 installs pandapower 3.3.3.) The current release was checked
the same way: pip install pandapower==3.5.6 numba. Run from this folder so the
repro module imports.

Exit status 0 when all three observations match the recorded release behaviour.
"""
import os
import sys
import warnings

import numpy as np
import pandapower as pp
import pandapower.networks as pn
from pandapower.pf.runpp_3ph import runpp_3ph
from pandapower.pypower.idx_bus import VMIN
try:
    from pandapower import drop_trafos
except ImportError:  # moved to the toolbox in later releases
    from pandapower.toolbox import drop_trafos

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from repro_pandapower_03_3ph_trafo_loading_power import prepare_cigre_lv, prepare_cigre_mv  # noqa: E402

warnings.filterwarnings("ignore")


def mask_case():
    net = pn.case14()
    net.gen["min_vm_pu"] = [0.90, 1.05, 0.96, 0.96]
    net.gen["max_vm_pu"] = [1.06, 1.10, 1.06, 1.06]
    pp.runopp(net)
    buses = net._pd2ppc_lookups["bus"][net.gen.bus.values]
    return net._ppc["bus"][buses, VMIN].round(4).tolist(), net.res_gen.vm_pu.round(5).tolist()


def feeder_case(s_sc, x0x, r0x0):
    net = pp.create_empty_network()
    b0, b1 = pp.create_bus(net, vn_kv=0.4), pp.create_bus(net, vn_kv=0.4)
    pp.create_ext_grid(net, b0, vm_pu=1.0, s_sc_max_mva=s_sc, rx_max=0.1, x0x_max=x0x, r0x0_max=r0x0)
    pp.create_line_from_parameters(net, b0, b1, 0.2, r_ohm_per_km=0.2, x_ohm_per_km=0.08, c_nf_per_km=200,
                                   max_i_ka=0.3, r0_ohm_per_km=0.8, x0_ohm_per_km=0.3, c0_nf_per_km=100)
    pp.create_asymmetric_load(net, b1, p_a_mw=0.08, p_b_mw=0.01, p_c_mw=0.01, q_a_mvar=0.02)
    runpp_3ph(net)
    grid = net.res_ext_grid_3ph[["p_a_mw", "p_b_mw", "p_c_mw"]].values[0] * 1e3
    line = net.res_line_3ph[["p_a_from_mw", "p_b_from_mw", "p_c_from_mw"]].values[0] * 1e3
    return grid, line


def loading_case():
    net = prepare_cigre_lv()
    runpp_3ph(net, trafo_loading="power")
    together = net.res_trafo_3ph.loading_percent.values.copy()
    names = net.trafo.name.tolist()
    alone = []
    for keep in net.trafo.index:
        n1 = prepare_cigre_lv()
        drop_trafos(n1, [t for t in n1.trafo.index if t != keep])
        runpp_3ph(n1, trafo_loading="power")
        alone.append(float(n1.res_trafo_3ph.loading_percent.values[0]))
    try:
        runpp_3ph(prepare_cigre_mv(), trafo_loading="power")
        mv = "no error"
    except ValueError as exc:
        mv = f"ValueError: {exc}"
    return names, together, np.array(alone), mv


def main():
    print(f"pandapower {pp.__version__}")
    ok = True

    vmin, vm = mask_case()
    print("\nPP-01: IEEE 14 with individual generator bounds")
    print(f"  internal VMIN at generator buses = {vmin} (expected [0.94, 1.05, 0.96, 0.96])")
    print(f"  solved generator voltages = {vm}")
    ok &= vmin == [1.05, 0.94, 0.96, 0.96]

    print("\nPP-02: feeder without shunts, runpp_3ph, per-phase grid power vs line from-end power (kW)")
    gaps = {}
    for x0x, r0x0, label in ((3.0, 0.5, "unequal"), (1.0, 0.1, "equal  ")):
        for s_sc in (10.0, 1000.0, 10000.0):
            grid, line = feeder_case(s_sc, x0x, r0x0)
            gaps[(label.strip(), s_sc)] = float(np.max(np.abs(grid - line)))
            print(f"  {label} sequences, s_sc {s_sc:7.0f} MVA: grid {np.round(grid, 3)}  line {np.round(line, 3)}  "
                  f"largest gap {gaps[(label.strip(), s_sc)]:.3f}")
    ok &= min(v for k, v in gaps.items() if k[0] == "unequal") > 60 and \
        max(v for k, v in gaps.items() if k[0] == "equal") < 1e-3

    names, together, alone, mv = loading_case()
    print("\nPP-03: CIGRE LV, runpp_3ph(trafo_loading='power')")
    for nm, a, b in zip(names, together, alone):
        print(f"  {nm:<12} three together {a:7.2f}%   run alone {b:7.2f}%")
    print(f"  CIGRE MV (two transformers): {mv}")
    ok &= (not np.allclose(together, alone, rtol=1e-3)) and mv.startswith("ValueError")

    print("\nrelease behaviour as recorded" if ok else "\nrelease behaviour differs from the record")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
