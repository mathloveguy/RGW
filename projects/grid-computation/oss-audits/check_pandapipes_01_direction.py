"""PANDAPIPES-01: the same hydrogen pipe drawn in both directions, NumPy and Numba.

    python3 check_pandapipes_01_direction.py     (needs pandapipes and numba)
"""
import numpy as np
import pandapipes as pp
from pandapipes.constants import NORMAL_PRESSURE, NORMAL_TEMPERATURE


def run(reverse, numba, t_in=353.15, sections=1):
    net = pp.create_empty_network(fluid="hydrogen")
    pp.create_junction(net, pn_bar=50, tfluid_k=t_in)
    pp.create_junction(net, pn_bar=50, tfluid_k=283.15)
    pp.create_ext_grid(net, 0, p_bar=50, t_k=t_in, type="pt")
    pp.create_sink(net, 1, mdot_kg_per_s=2)
    a, b = (1, 0) if reverse else (0, 1)
    pp.create_pipe_from_parameters(net, a, b, length_km=20, inner_diameter_mm=300, k_mm=0.05,
                                   sections=sections, u_w_per_m2k=5, text_k=283.15)
    pp.pipeflow(net, mode="bidirectional", use_numba=numba, tol_p=1e-8, tol_m=1e-8, tol_T=1e-8,
                tol_res=1e-8, max_iter_bidirect=60)
    r, j = net.res_pipe.iloc[0], net.res_junction
    # end velocities implied by mass flow, pressure and temperature at each junction
    area, rho_n = np.pi * 0.15 ** 2, net.fluid.get_density(NORMAL_TEMPERATURE)
    v = []
    for node in (a, b):
        p = j.p_bar[node] + NORMAL_PRESSURE
        k = net.fluid.get_compressibility(p)
        v.append(2 / (rho_n * p / NORMAL_PRESSURE * NORMAL_TEMPERATURE / j.t_k[node] / k * area))
    return j.p_bar[0] - j.p_bar[1], abs(r.v_from_m_per_s) / float(v[0]), abs(r.v_to_m_per_s) / float(v[1])


for label, kw in (("80 C inlet, 1 section", {}), ("80 C inlet, 20 sections", {"sections": 20}),
                  ("10 C inlet, 1 section", {"t_in": 283.15})):
    base = run(False, False, **kw)[0]
    for numba in (False, True):
        for reverse in (False, True):
            dp, f, t = run(reverse, numba, **kw)
            print(f"{label:24s} {'numba' if numba else 'numpy'} {'reversed' if reverse else 'forward ':8s}"
                  f" dp {dp:.4f} bar ({dp / base - 1:+.2%})  reported/implied end velocity {f:.3f}, {t:.3f}")
