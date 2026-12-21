#!/usr/bin/env python3
"""PP-01 (mask case) and PP-03 against the released package (pandapower 3.3.3 from PyPI).

PP-01. IEEE 14-bus OPF with individual generator bounds: min_vm_pu
[0.90, 1.05, 0.96, 0.96] and max_vm_pu [1.06, 1.10, 1.06, 1.06]. The upper
check flags generator 1 and the lower check flags generator 0. Report the
lower limits written to the internal bus table. Expected: generator 0's bus
keeps the bus limit 0.94 and generator 1's bus takes 1.05.

PP-03. CIGRE LV with three transformers and unbalanced loads (the network of
repro_pandapower_03_3ph_trafo_loading_power.py), runpp_3ph(trafo_loading="power").
Compare reported loading with the same transformer run alone (the other two
removed), where the (3, 1) / (1, 1) broadcast is harmless. Also run CIGRE MV,
which has two transformers.

Setup used on 21 December 2026 (Python 3.12):
    python3.12 -m venv venv && . venv/bin/activate && pip install pandapipes==0.18.0 numba
(pandapipes 0.18.0 installs pandapower 3.3.3.) Run from this folder so the
repro module imports.

Exit status 0 when both observations match the recorded release behaviour.
"""
import os
import sys
import warnings

import numpy as np
import pandapower as pp
import pandapower.networks as pn
from pandapower.pf.runpp_3ph import runpp_3ph
from pandapower.pypower.idx_bus import VMIN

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


def loading_case():
    net = prepare_cigre_lv()
    runpp_3ph(net, trafo_loading="power")
    together = net.res_trafo_3ph.loading_percent.values.copy()
    names = net.trafo.name.tolist()
    alone = []
    for keep in net.trafo.index:
        n1 = prepare_cigre_lv()
        pp.drop_trafos(n1, [t for t in n1.trafo.index if t != keep])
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
