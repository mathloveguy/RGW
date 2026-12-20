"""Reproducer for PANDAPIPES-04: extract_branch_results_with_internals()
assigns res_branch (t_outlet_k) using sorted-group cumulative section counts
without mapping back to branch_pit row order or slicing [f:t].

Exits 1 on unpatched HEAD (d0804a3f72a275a941aa5a079d0553dfabe374c3), 0 when patched.
"""

import sys

import numpy as np
import pandapipes as pp


def main() -> int:
    failed = False
    for use_numba in (False, True):
        net = pp.create_empty_network(fluid="water")
        ja = pp.create_junction(net, pn_bar=5.0, tfluid_k=350.0)
        jb = pp.create_junction(net, pn_bar=5.0, tfluid_k=330.0)
        jc = pp.create_junction(net, pn_bar=5.0, tfluid_k=310.0)
        pp.create_ext_grid(net, ja, p_bar=5.0, t_k=350.0)
        pp.create_sink(net, jc, mdot_kg_per_s=0.5)
        pp.create_pipe_from_parameters(
            net, ja, jb, length_km=1.0, inner_diameter_mm=100.0,
            u_w_per_m2k=5.0, text_k=280.0, sections=2, index=10,
        )
        pp.create_pipe_from_parameters(
            net, jb, jc, length_km=5.0, inner_diameter_mm=100.0,
            u_w_per_m2k=5.0, text_k=280.0, sections=2, index=2,
        )
        pp.pipeflow(net, mode="sequential", use_numba=use_numba)
        t_to = net.res_pipe["t_to_k"].to_numpy()
        t_out = net.res_pipe["t_outlet_k"].to_numpy()
        max_err = float(np.max(np.abs(t_out - t_to)))
        print(
            f"PANDAPIPES-04 (use_numba={use_numba}): "
            f"t_to={t_to.tolist()}, t_outlet={t_out.tolist()}, max_err={max_err:.4f} K"
        )
        if max_err > 1e-6:
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
