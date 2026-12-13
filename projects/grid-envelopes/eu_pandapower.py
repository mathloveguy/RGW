"""Optional comparison on fresh copies of pandapower's own three-phase network."""
from math import sqrt
from pathlib import Path
import sys

from pandapower import __version__, runpp_3ph
from pandapower.networks import ieee_european_lv_asymmetric

from eu_case import EPS, SLOPES, TIMES, loads, require, source


def fresh(base, minute, restore_pf):
    """Build an in-memory sensitivity case. Never modify a saved network."""
    require(__version__ == "3.5.6", "Review the installed version before reusing this comparison")
    net = ieee_european_lv_asymmetric(TIMES[minute][0].lower())
    data = net.asymmetric_load
    require(len(data) == len(base) and set(data.name) == set(base), "unexpected customer IDs")
    for row in data.itertuples():
        bus, ph, profile = base[row.name]
        active = [getattr(row, f"p_{p}_mw") for p in "abc"]
        reactive = [getattr(row, f"q_{p}_mvar") for p in "abc"]
        require(row.bus == bus and row.in_service and row.type == "wye" and row.scaling == 1
                and all(active[j] == reactive[j] == 0 for j in range(3) if j != ph), "load model")
        require(abs(1000*active[ph]/float(profile[minute])-1) <= float(EPS), "changed load")
        q = reactive[ph] / active[ph] * (1 if ph == 0 else 1000)
        require(float(SLOPES[0]) <= q <= float(SLOPES[1]), "packaged Q has changed")
    if restore_pf:
        for p in "abc":
            data[f"q_{p}_mvar"] = data[f"p_{p}_mw"] * (sqrt(39)/19)
    return net


def run(base):
    for t in TIMES:
        net = fresh(base, t, False)
        q = net.asymmetric_load[[f"q_{p}_mvar" for p in "abc"]].sum().sum()
        print("loaded", t, "kvar", round(1000*q, 6))
    for m, active in ((1.6, "b"), (2.0, "ab")):
        for restore in (False, True):
            net = fresh(base, 566, restore)
            data = net.asymmetric_load
            data["scaling"] = m * (data[[f"p_{p}_mw" for p in active]].sum(axis=1) > 0)
            runpp_3ph(net, numba=False, max_iteration=60, tolerance_mva=1e-9)
            v = net.res_bus_3ph.loc[1:, ["vm_a_pu", "vm_b_pu", "vm_c_pu"]]
            require(net.converged and v.shape == (906, 3) and not v.isna().any().any(), "missing voltage")
            print(m, active, "PF 0.95" if restore else "packaged",
                  "LV min/max pu", round(v.min().min(), 9), round(v.max().max(), 9))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 eu_pandapower.py European_LV_Test_Feeder_v2.zip")
    with source(Path(sys.argv[1])) as z:
        run(loads(z))
