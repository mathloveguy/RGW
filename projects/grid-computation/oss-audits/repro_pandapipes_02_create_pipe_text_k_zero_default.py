#!/usr/bin/env python3
"""Reproduction script for Bug 2: create_pipe() defaults text_k=0 (0 K) instead of None.

Root cause in e2nIEE/pandapipes (develop):
In src/pandapipes/create.py, create_pipe() has default parameter `text_k=0` instead
of `text_k=None`, contradicting:
  - its own docstring ("default None, will be set equal to the net ambient temperature"),
  - its batch sibling create_pipes(..., text_k=None),
  - create_pipe_from_parameters(..., text_k=None) and create_pipes_from_parameters(..., text_k=None).
Because Pipe.register_pit_branch_entries() only substitutes `ambient_temperature` where
`np.isnan(text_vals)`, `0.0` is kept literally as 0 K (-273.15 C, absolute zero).
Every district heating network built with create_pipe() and a standard DH pipe type
(e.g., ISOPLUS_DRE* from Pipe.csv, which sets u_w_per_m2k > 0) silently suffers ~5x-10x
overstated heat losses and ignores pipeflow(..., ambient_temperature=...). Even
pandapipes' own official tutorial
`tutorials/district_heating/time_series_in_a_circular_district_heating_grid.ipynb`
is directly affected.

Usage:
  python repro_pandapipes_02_create_pipe_text_k_zero_default.py              # confirms bug on unpatched HEAD (exits 0)
  python repro_pandapipes_02_create_pipe_text_k_zero_default.py --verify-fix # verifies fix after patching (exits 0)
"""

import argparse
import sys
import numpy as np
import pandapipes as pp


def build_and_run_dh_grid(use_plural_create_pipes=False, ambient_temp_k=283.15):
    """District heating network matching pandapipes' official DH tutorial."""
    net = pp.create_empty_network(fluid="water")
    qext_w = np.array([100_000.0, 80_000.0, 120_000.0])  # 300 kW total heat demand
    return_t_k = np.array([60.0, 55.0, 65.0]) + 273.15
    supply_t_k = 85.0 + 273.15
    pipetype = "ISOPLUS_DRE100_STD"

    j1 = pp.create_junction(net, pn_bar=1.05, tfluid_k=supply_t_k, name="Pump Supply")
    j2 = pp.create_junction(net, pn_bar=1.05, tfluid_k=supply_t_k, name="Main Split Supply")
    j12 = pp.create_junction(net, pn_bar=1.05, tfluid_k=supply_t_k, name="Main Split Return")
    j13 = pp.create_junction(net, pn_bar=1.05, tfluid_k=supply_t_k, name="Pump Return")
    j3 = pp.create_junction(net, pn_bar=1.05, tfluid_k=supply_t_k, name="Consumer B Supply")
    j4 = pp.create_junction(net, pn_bar=1.05, tfluid_k=supply_t_k, name="Consumer B Return")
    j5 = pp.create_junction(net, pn_bar=1.05, tfluid_k=supply_t_k, name="Consumer C Supply")
    j6 = pp.create_junction(net, pn_bar=1.05, tfluid_k=supply_t_k, name="Consumer C Return")

    pp.create_circ_pump_const_pressure(
        net, j13, j1, p_flow_bar=4.0, plift_bar=1.5, t_flow_k=supply_t_k, name="Main Pump"
    )

    pipes_spec = [
        (j1, j2, 0.2, "Main Pipe Supply"),
        (j2, j3, 0.3, "Branch B Pipe Supply"),
        (j3, j5, 0.3, "Branch C Pipe Supply"),
        (j12, j13, 0.2, "Main Pipe Return"),
        (j4, j12, 0.3, "Branch B Pipe Return"),
        (j6, j4, 0.3, "Branch C Pipe Return"),
    ]
    if use_plural_create_pipes:
        pp.create_pipes(
            net,
            from_junctions=[p[0] for p in pipes_spec],
            to_junctions=[p[1] for p in pipes_spec],
            std_type=pipetype,
            length_km=[p[2] for p in pipes_spec],
            name=[p[3] for p in pipes_spec],
        )
    else:
        for fj, tj, length_km, name in pipes_spec:
            pp.create_pipe(net, fj, tj, std_type=pipetype, length_km=length_km, name=name)

    pp.create_heat_consumer(net, from_junction=j2, to_junction=j12, qext_w=qext_w[0], treturn_k=return_t_k[0])
    pp.create_heat_consumer(net, from_junction=j3, to_junction=j4, qext_w=qext_w[1], treturn_k=return_t_k[1])
    pp.create_heat_consumer(net, from_junction=j5, to_junction=j6, qext_w=qext_w[2], treturn_k=return_t_k[2])

    initial_text_k = net.pipe.text_k.copy()
    pp.pipeflow(net, mode="bidirectional", iter=100, alpha=0.5, ambient_temperature=ambient_temp_k)
    return net, initial_text_k


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-fix", action="store_true",
                        help="Exit 0 only if the bug is fixed.")
    args = parser.parse_args()

    net_single, init_text_single = build_and_run_dh_grid(use_plural_create_pipes=False, ambient_temp_k=283.15)
    net_plural, init_text_plural = build_and_run_dh_grid(use_plural_create_pipes=True, ambient_temp_k=283.15)

    q_plant_single = net_single.res_circ_pump_pressure.qext_w.sum() / 1e3
    q_plant_plural = net_plural.res_circ_pump_pressure.qext_w.sum() / 1e3
    q_demand = net_single.res_heat_consumer.qext_w.sum() / 1e3
    q_loss_single = q_plant_single - q_demand
    q_loss_plural = q_plant_plural - q_demand
    m_single = net_single.res_circ_pump_pressure.mdot_from_kg_per_s.sum()
    m_plural = net_plural.res_circ_pump_pressure.mdot_from_kg_per_s.sum()
    t_c_single = net_single.res_junction.t_k.at[6] - 273.15
    t_c_plural = net_plural.res_junction.t_k.at[6] - 273.15
    t_ret_single = net_single.res_junction.t_k.at[3] - 273.15
    t_ret_plural = net_plural.res_junction.t_k.at[3] - 273.15

    loss_ratio = q_loss_single / q_loss_plural
    plant_rel_err = (q_plant_single - q_plant_plural) / q_plant_plural
    mdot_rel_err = (m_single - m_plural) / m_plural

    print("=== District Heating Network (ISOPLUS_DRE100_STD, 300 kW demand, 10 C soil) ===")
    print(f"  create_pipe()  initial text_k = {init_text_single.iloc[0]} (effective = {net_single.pipe.text_k.iloc[0]} K):")
    print(f"    Plant heat supply:   {q_plant_single:.2f} kW (loss: {q_loss_single:.2f} kW = {100*q_loss_single/q_plant_single:.1f}%)")
    print(f"    Pump mass flow:      {m_single:.4f} kg/s | Consumer C supply: {t_c_single:.2f} C | Plant return: {t_ret_single:.2f} C")
    print(f"  create_pipes() initial text_k = {init_text_plural.iloc[0]} (effective = {net_plural.pipe.text_k.iloc[0]} K):")
    print(f"    Plant heat supply:   {q_plant_plural:.2f} kW (loss: {q_loss_plural:.2f} kW = {100*q_loss_plural/q_plant_plural:.1f}%)")
    print(f"    Pump mass flow:      {m_plural:.4f} kg/s | Consumer C supply: {t_c_plural:.2f} C | Plant return: {t_ret_plural:.2f} C")
    print(f"  Distortion (create_pipe vs create_pipes):")
    print(f"    Network heat loss:   {loss_ratio:.2f}x ({(loss_ratio - 1)*100:+.1f}%, {q_loss_single - q_loss_plural:+.2f} kW)")
    print(f"    Plant heat supply:   {plant_rel_err*100:+.1f}% ({q_plant_single - q_plant_plural:+.2f} kW)")
    print(f"    Pump mass flow:      {mdot_rel_err*100:+.1f}%")
    print(f"    Consumer C supply T: {t_c_single - t_c_plural:+.2f} K")

    if args.verify_fix:
        assert init_text_single.isna().all(), f"Expected NaN initial text_k, got {init_text_single.tolist()}"
        assert np.isclose(q_plant_single, q_plant_plural, rtol=1e-9)
        assert np.isclose(q_loss_single, q_loss_plural, rtol=1e-9)
        assert np.isclose(m_single, m_plural, rtol=1e-9)
        assert np.allclose(net_single.res_junction.t_k.values, net_plural.res_junction.t_k.values, rtol=1e-9)
        print("\n[PASS] Fix verified: create_pipe() defaults text_k=None and matches create_pipes() identically.")
        sys.exit(0)
    else:
        bug_present = (
            np.all(init_text_single.values == 0.0)
            and loss_ratio > 4.0
            and plant_rel_err > 0.25
        )
        if not bug_present:
            print("\n[FAIL] Expected unpatched bug signatures were NOT observed!")
            sys.exit(1)
        print("\n[CONFIRMED] Bug reproduced on unpatched HEAD.")
        sys.exit(0)


if __name__ == "__main__":
    main()
