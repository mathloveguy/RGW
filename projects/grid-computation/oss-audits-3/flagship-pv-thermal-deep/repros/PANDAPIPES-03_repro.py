"""Reproducer for PANDAPIPES-03: Pipe.get_internal_results() indexes
node_pit[m_nodes, IdxNode.TINIT] using internal branch indices instead of
node indices (wrong gas velocity with varying junction T; IndexError on mesh).

Exits 1 on unpatched HEAD (d0804a3f72a275a941aa5a079d0553dfabe374c3), 0 when patched.
"""

import sys

import numpy as np
import pandapipes as pp
from pandapipes.component_models.pipe_component import Pipe
from pandapipes.constants import NORMAL_PRESSURE, NORMAL_TEMPERATURE
from pandapipes.idx_branch import IdxBranch
from pandapipes.idx_node import IdxNode


def main() -> int:
    failed = False

    # Case 1: silent wrong temperature / velocity on 2-pipe gas line
    net = pp.create_empty_network(fluid="hgas")
    j0 = pp.create_junction(net, pn_bar=10.0, tfluid_k=280.0)
    j1 = pp.create_junction(net, pn_bar=10.0, tfluid_k=380.0)
    j2 = pp.create_junction(net, pn_bar=10.0, tfluid_k=380.0)
    pp.create_ext_grid(net, j0, p_bar=10.0, t_k=280.0)
    pp.create_sink(net, j2, mdot_kg_per_s=0.5)
    pp.create_pipe_from_parameters(net, j0, j1, length_km=1.0, inner_diameter_mm=200.0, k_mm=0.1, sections=2)
    pp.create_pipe_from_parameters(net, j1, j2, length_km=1.0, inner_diameter_mm=200.0, k_mm=0.1, sections=2)
    pp.pipeflow(net, mode="hydraulics")

    res = Pipe.get_internal_results(net, np.array([0]))
    p_pit = net._pit["branch"]
    n_pit = net._pit["node"]
    m_nodes = np.array([0, 1])
    fn = p_pit[m_nodes, IdxBranch.FROM_NODE].astype(int)
    tn = p_pit[m_nodes, IdxBranch.TO_NODE].astype(int)
    p_from = n_pit[fn, IdxNode.PAMB] + n_pit[fn, IdxNode.PINIT]
    p_to = n_pit[tn, IdxNode.PAMB] + n_pit[tn, IdxNode.PINIT]
    p_mean = np.where(p_from == p_to, p_from, 2 / 3 * (p_from**3 - p_to**3) / (p_from**2 - p_to**2))
    t_mean = 0.5 * (n_pit[fn, IdxNode.TINIT] + n_pit[tn, IdxNode.TINIT])
    fluid = net.fluid
    area = (0.2**2) * np.pi / 4
    v_n = p_pit[m_nodes, IdxBranch.MDOTINIT] / fluid.get_density(NORMAL_TEMPERATURE) / area
    z_m = fluid.get_compressibility(p_mean, t_mean)
    expected_v_mean = v_n * (NORMAL_PRESSURE * t_mean / (NORMAL_TEMPERATURE * fluid.get_normal_compressibility())) * z_m / p_mean
    got_v_mean = res["VINIT_MEAN"][:, 1]
    max_rel_err = float(np.max(np.abs(got_v_mean - expected_v_mean) / expected_v_mean))
    print(f"PANDAPIPES-03 case 1: got={got_v_mean}, expected={expected_v_mean}, max_rel_err={max_rel_err:.4%}")
    if max_rel_err > 1e-6:
        failed = True

    # Case 2: IndexError on 5-pipe, 4-junction gas mesh with sections=2 (10 branches > 9 nodes)
    net2 = pp.create_empty_network(fluid="hgas")
    js = [pp.create_junction(net2, pn_bar=10.0, tfluid_k=300.0) for _ in range(4)]
    pp.create_ext_grid(net2, js[0], p_bar=10.0, t_k=300.0)
    pp.create_sink(net2, js[3], mdot_kg_per_s=0.5)
    for a, b in [(0, 1), (1, 2), (2, 3), (0, 2), (1, 3)]:
        pp.create_pipe_from_parameters(net2, js[a], js[b], length_km=1.0, inner_diameter_mm=200.0, k_mm=0.1, sections=2)
    pp.pipeflow(net2, mode="hydraulics")
    try:
        Pipe.get_internal_results(net2, np.array([4]))
        print("PANDAPIPES-03 case 2: OK (no IndexError)")
    except IndexError as exc:
        print(f"PANDAPIPES-03 case 2 FAIL: {type(exc).__name__}: {exc}")
        failed = True

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
