#!/usr/bin/env python3
"""Reproduction script for Bug 1: reversed-flow compressible gas temperature bugs.

Root causes in e2nIEE/pandapipes (develop):
1. pf/derivative_toolbox.py (derivatives_hydraulic_comp_np) and
   pf/derivative_toolbox_numba.py (derivatives_hydraulic_comp_numba) compute
   branch mean gas temperature using the uncorrected FROM_NODE instead of
   get_from_nodes_corrected(branch_pit). Under reversed flow (mdot < 0,
   FROM_NODE_T_SWITCHED == 1), FROM_NODE is the outlet node, so
   tm = (T_out + T_out) / 2 = T_out instead of (T_in + T_out) / 2. This
   corrupts the compressible Darcy-Weisbach pressure drop and breaks
   topological orientation invariance in coupled hydraulic-thermal gas/H2
   simulations.
2. pf/result_extraction.py (get_branch_results_gas, get_branch_results_gas_numba,
   get_gas_vel_numba) mis-assigns endpoint temperatures when FROM_NODE_T_SWITCHED
   is set: NumPy swaps t_from and t_to (pairing from-pressure with to-temperature
   and vice versa), while Numba ignores FROM_NODE_T_SWITCHED altogether. This
   violates mass continuity rho(p, T) * A * v = mdot at pipe ends and causes a
   large discrepancy between use_numba=True and use_numba=False.

Usage:
  python repro_pandapipes_01_gas_reverse_flow_temperature.py              # confirms bug on unpatched HEAD (exits 0)
  python repro_pandapipes_01_gas_reverse_flow_temperature.py --verify-fix # verifies fix after patching (exits 0)
"""

import argparse
import sys
import numpy as np
import pandapipes as pp
from pandapipes.constants import NORMAL_PRESSURE, NORMAL_TEMPERATURE


def run_h2_pipeline(from_j, to_j, use_numba, sections=1, mode="bidirectional"):
    net = pp.create_empty_network(fluid="hydrogen")
    pp.create_junction(net, pn_bar=50.0, tfluid_k=353.15, name="Electrolyzer/Compressor Outlet")
    pp.create_junction(net, pn_bar=50.0, tfluid_k=283.15, name="Transmission Delivery")
    pp.create_ext_grid(net, 0, p_bar=50.0, t_k=353.15, type="pt")
    pp.create_sink(net, 1, mdot_kg_per_s=2.0)
    pp.create_pipe_from_parameters(
        net, from_j, to_j,
        length_km=20.0, inner_diameter_mm=300.0, k_mm=0.05,
        sections=sections, u_w_per_m2k=5.0, text_k=283.15,
    )
    pp.pipeflow(
        net, mode=mode, use_numba=use_numba,
        tol_p=1e-8, tol_m=1e-8, tol_T=1e-8, tol_res=1e-8, max_iter_bidirect=30,
    )
    return net


def run_h2_loop(reverse_lower_branch, use_numba):
    net = pp.create_empty_network(fluid="hydrogen")
    j0 = pp.create_junction(net, pn_bar=50.0, tfluid_k=353.15, name="Feed-in")
    j1 = pp.create_junction(net, pn_bar=50.0, tfluid_k=283.15, name="North Hub")
    j2 = pp.create_junction(net, pn_bar=50.0, tfluid_k=283.15, name="Demand Hub")
    pp.create_ext_grid(net, j0, p_bar=50.0, t_k=353.15, type="pt")
    pp.create_sink(net, j2, mdot_kg_per_s=3.0)
    # Upper path j0 -> j1 -> j2
    pp.create_pipe_from_parameters(net, j0, j1, length_km=12.0, inner_diameter_mm=250.0,
                                   k_mm=0.05, sections=1, u_w_per_m2k=5.0, text_k=283.15)
    pp.create_pipe_from_parameters(net, j1, j2, length_km=12.0, inner_diameter_mm=250.0,
                                   k_mm=0.05, sections=1, u_w_per_m2k=5.0, text_k=283.15)
    # Lower parallel path between j0 and j2 (oriented j0->j2 or reversed j2->j0)
    f_j, t_j = (j2, j0) if reverse_lower_branch else (j0, j2)
    pp.create_pipe_from_parameters(net, f_j, t_j, length_km=24.0, inner_diameter_mm=250.0,
                                   k_mm=0.05, sections=1, u_w_per_m2k=5.0, text_k=283.15)
    pp.pipeflow(
        net, mode="bidirectional", use_numba=use_numba,
        tol_p=1e-8, tol_m=1e-8, tol_T=1e-8, tol_res=1e-8, max_iter_bidirect=30,
    )
    return net


def endpoint_continuity_ratios(net):
    fl = net.fluid
    rho_n = fl.get_density(NORMAL_TEMPERATURE)
    z_n = fl.get_normal_compressibility()
    area = np.pi * (0.300 / 2.0) ** 2
    r = net.res_pipe.iloc[0]
    p_f_abs = r.p_from_bar + NORMAL_PRESSURE
    p_t_abs = r.p_to_bar + NORMAL_PRESSURE
    rho_f = (rho_n * NORMAL_TEMPERATURE * p_f_abs * z_n
             / (r.t_from_k * NORMAL_PRESSURE * fl.get_compressibility(p_f_abs, r.t_from_k)))
    rho_t = (rho_n * NORMAL_TEMPERATURE * p_t_abs * z_n
             / (r.t_to_k * NORMAL_PRESSURE * fl.get_compressibility(p_t_abs, r.t_to_k)))
    ratio_from = (rho_f * area * r.v_from_m_per_s) / r.mdot_from_kg_per_s
    ratio_to = (rho_t * area * r.v_to_m_per_s) / r.mdot_from_kg_per_s
    return ratio_from, ratio_to


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-fix", action="store_true",
                        help="Exit 0 only if the bug is fixed.")
    args = parser.parse_args()

    print("=== Scenario A: 20 km DN300 H2 Transmission Pipeline (50 bar, 80 C -> 10 C soil, 2 kg/s) ===")
    fwd_np = run_h2_pipeline(0, 1, use_numba=False)
    rev_np = run_h2_pipeline(1, 0, use_numba=False)
    fwd_nb = run_h2_pipeline(0, 1, use_numba=True)
    rev_nb = run_h2_pipeline(1, 0, use_numba=True)

    dp_fwd = 50.0 - fwd_nb.res_junction.p_bar.at[1]
    dp_rev = 50.0 - rev_nb.res_junction.p_bar.at[1]
    dp_rel_err = (dp_rev - dp_fwd) / dp_fwd

    r_fwd = fwd_nb.res_pipe.iloc[0]
    r_rev_np = rev_np.res_pipe.iloc[0]
    r_rev_nb = rev_nb.res_pipe.iloc[0]

    cf_np, ct_np = endpoint_continuity_ratios(rev_np)
    cf_nb, ct_nb = endpoint_continuity_ratios(rev_nb)
    numba_numpy_vfrom_diff = abs(r_rev_nb.v_from_m_per_s - r_rev_np.v_from_m_per_s) / abs(r_fwd.v_to_m_per_s)

    print(f"  Forward (j0->j1):            dp = {dp_fwd:.6f} bar, "
          f"v_from = {r_fwd.v_from_m_per_s:+.4f} m/s, v_to = {r_fwd.v_to_m_per_s:+.4f} m/s, "
          f"v_mean = {r_fwd.v_mean_m_per_s:+.4f} m/s")
    print(f"  Reverse (j1->j0, numpy):     dp = {50.0 - rev_np.res_junction.p_bar.at[1]:.6f} bar "
          f"({dp_rel_err*100:+.2f}%), v_from = {r_rev_np.v_from_m_per_s:+.4f} m/s, "
          f"v_to = {r_rev_np.v_to_m_per_s:+.4f} m/s, v_mean = {r_rev_np.v_mean_m_per_s:+.4f} m/s")
    print(f"  Reverse (j1->j0, numba):     dp = {dp_rev:.6f} bar "
          f"({dp_rel_err*100:+.2f}%), v_from = {r_rev_nb.v_from_m_per_s:+.4f} m/s, "
          f"v_to = {r_rev_nb.v_to_m_per_s:+.4f} m/s, v_mean = {r_rev_nb.v_mean_m_per_s:+.4f} m/s")
    print(f"  Continuity (rho*A*v/mdot) reverse numpy: from={cf_np:.4f}, to={ct_np:.4f} (exact = 1.0000)")
    print(f"  Continuity (rho*A*v/mdot) reverse numba: from={cf_nb:.4f}, to={ct_nb:.4f} (exact = 1.0000)")
    print(f"  Numba vs NumPy v_from discrepancy:       {numba_numpy_vfrom_diff*100:.2f}%")

    print("\n=== Scenario B: Looped 3-Node H2 Transmission Ring (3.0 kg/s demand) ===")
    loop_fwd = run_h2_loop(reverse_lower_branch=False, use_numba=True)
    loop_rev = run_h2_loop(reverse_lower_branch=True, use_numba=True)
    m_low_fwd = abs(loop_fwd.res_pipe.mdot_from_kg_per_s.at[2])
    m_low_rev = abs(loop_rev.res_pipe.mdot_from_kg_per_s.at[2])
    p_dem_fwd = loop_fwd.res_junction.p_bar.at[2]
    p_dem_rev = loop_rev.res_junction.p_bar.at[2]
    loop_m_rel_err = (m_low_rev - m_low_fwd) / m_low_fwd
    print(f"  Lower pipe forward (j0->j2): |mdot_lower| = {m_low_fwd:.6f} kg/s, p_demand = {p_dem_fwd:.6f} bar")
    print(f"  Lower pipe reverse (j2->j0): |mdot_lower| = {m_low_rev:.6f} kg/s "
          f"({loop_m_rel_err*100:+.2f}%), p_demand = {p_dem_rev:.6f} bar")

    if args.verify_fix:
        assert abs(dp_rel_err) < 1e-7, f"Pressure drop still orientation-dependent: {dp_rel_err}"
        assert np.isclose(r_fwd.v_from_m_per_s, -r_rev_nb.v_to_m_per_s, rtol=1e-7)
        assert np.isclose(r_fwd.v_to_m_per_s, -r_rev_nb.v_from_m_per_s, rtol=1e-7)
        assert np.isclose(r_fwd.v_mean_m_per_s, -r_rev_nb.v_mean_m_per_s, rtol=1e-7)
        assert np.isclose(cf_np, 1.0, rtol=1e-7) and np.isclose(ct_np, 1.0, rtol=1e-7)
        assert np.isclose(cf_nb, 1.0, rtol=1e-7) and np.isclose(ct_nb, 1.0, rtol=1e-7)
        assert numba_numpy_vfrom_diff < 1e-9, f"Numba/NumPy mismatch: {numba_numpy_vfrom_diff}"
        assert abs(loop_m_rel_err) < 1e-7, f"Loop mass flow split still distorted: {loop_m_rel_err}"
        assert np.isclose(p_dem_fwd, p_dem_rev, rtol=1e-7)
        print("\n[PASS] Fix verified: orientation invariance, mass continuity, loop split, and Numba/NumPy parity hold.")
        sys.exit(0)
    else:
        bug_present = (
            abs(dp_rel_err) > 0.05
            and abs(cf_np - 1.0) > 0.10
            and abs(ct_nb - 1.0) > 0.10
            and numba_numpy_vfrom_diff > 0.10
            and abs(loop_m_rel_err) > 0.02
        )
        if not bug_present:
            print("\n[FAIL] Expected unpatched bug signatures were NOT observed!")
            sys.exit(1)
        print("\n[CONFIRMED] Bug reproduced on unpatched HEAD.")
        sys.exit(0)


if __name__ == "__main__":
    main()
