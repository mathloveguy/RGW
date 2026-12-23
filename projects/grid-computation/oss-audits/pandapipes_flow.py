"""Separate pressure and endpoint discrepancies, and check the thermal outlet of a pipe."""

from argparse import ArgumentParser
from math import exp, isclose, pi

import numpy as np
import pandapipes as pp
from pandapipes.constants import NORMAL_PRESSURE, NORMAL_TEMPERATURE
from pandapipes.idx_branch import IdxBranch
from pandapipes.pf.result_extraction import get_gas_vel_numba
from pandapipes.properties.fluids import create_constant_property

from repro_pandapipes_01_gas_reverse_flow_temperature import run_h2_pipeline


def check_backend(net, compiled):
    if "use_numba" in net._options:
        assert net._options["use_numba"] == compiled
    else:  # PR 886 exposes the selected backend directly.
        from pandapipes import _backend

        assert _backend.backend_name == ("numba" if compiled else "numpy")


def mass_ratios(net):
    # This pipe discharges alone into the delivery junction, so its outlet and
    # junction temperatures coincide. All flow signs here are in stored orientation.
    r = net.res_pipe.loc[0]
    p = np.array([r.p_from_bar, r.p_to_bar]) + NORMAL_PRESSURE
    t = np.array([r.t_from_k, r.t_to_k])
    v = np.array([r.v_from_m_per_s, r.v_to_m_per_s])
    fl = net.fluid
    z_ref = fl.get_normal_compressibility() if hasattr(fl, "get_normal_compressibility") else 1
    rho = (
        fl.get_density(NORMAL_TEMPERATURE)
        * NORMAL_TEMPERATURE
        * p
        * z_ref
        / (t * NORMAL_PRESSURE * fl.get_compressibility(p, t))
    )
    return rho * (pi * 0.15**2) * v / r.mdot_from_kg_per_s


def gas(compiled, fix):
    for mode in ("hydraulics", "sequential", "bidirectional"):
        forward = run_h2_pipeline(0, 1, compiled, mode=mode)
        reverse = run_h2_pipeline(1, 0, compiled, mode=mode)
        assert forward.converged and reverse.converged
        check_backend(reverse, compiled)
        assert np.allclose(forward.res_junction.t_k, reverse.res_junction.t_k)
        drop_f = 50 - forward.res_junction.p_bar.at[1]
        drop_r = 50 - reverse.res_junction.p_bar.at[1]
        equal_pressure = mode != "bidirectional" or fix in {"solver", "both"}
        assert isclose(drop_f, drop_r, rel_tol=1e-7) == equal_pressure
        np.testing.assert_allclose(mass_ratios(forward), 1, rtol=1e-7)
        ratios = mass_ratios(reverse)
        if mode == "hydraulics" or fix in {"endpoints", "both"}:
            np.testing.assert_allclose(ratios, 1, rtol=1e-7)
        else:
            # Built-in H2 compressibility depends on pressure alone.
            factor = reverse.res_junction.t_k.at[0] / reverse.res_junction.t_k.at[1]
            np.testing.assert_allclose(ratios, [1 if compiled else factor, 1 / factor], rtol=1e-7)
        print(
            mode,
            compiled,
            f"drop={drop_f:.6f}/{drop_r:.6f} bar",
            "reverse ratios",
            ratios,
        )


def water(compiled, fixed):
    for reverse in (False, True):
        net = pp.create_empty_network(fluid="water")
        create_constant_property(net, "heat_capacity", 4180, warn_on_duplicates=False)
        source = pp.create_junction(net, 4, 353.15)
        sink = pp.create_junction(net, 4, 283.15)
        pp.create_ext_grid(net, source, 4, 353.15, type="pt")
        pp.create_sink(net, sink, 0.5)
        ends = (sink, source) if reverse else (source, sink)
        pp.create_pipe_from_parameters(
            net,
            *ends,
            length_km=2,
            inner_diameter_mm=100,
            u_w_per_m2k=1,
            text_k=283.15,
            sections=2,
        )
        pp.pipeflow(net, mode="sequential", use_numba=compiled)
        check_backend(net, compiled)
        assert net.converged

        def temperature(distance_m):
            return 283.15 + 70 * exp(-pi * 0.1 * distance_m / (0.5 * 4180))

        half, full = temperature(1000), temperature(2000)
        section_outlets = net._pit["branch"][:, IdxBranch.TOUTINIT]
        np.testing.assert_allclose(
            section_outlets,
            [full, half] if reverse else [half, full],
            atol=1e-8,
            rtol=0,
        )
        assert isclose(net.res_junction.t_k.at[sink], full, abs_tol=1e-8, rel_tol=0)
        reported = net.res_pipe.t_outlet_k.at[0]
        assert isclose(reported, half if reverse and not fixed else full, abs_tol=1e-8, rel_tol=0)
        print(
            "water",
            compiled,
            "reverse" if reverse else "forward",
            f"reported={reported:.6f} K, delivery={full:.6f} K",
        )


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument(
        "--gas-fix", choices=["none", "solver", "endpoints", "both"], default="none"
    )
    parser.add_argument("--water-fixed", action="store_true")
    args = parser.parse_args()
    print(pp.__version__, pp.__file__)
    for numba in (False, True):
        gas(numba, args.gas_fix)
        water(numba, args.water_fixed)
    assert get_gas_vel_numba.nopython_signatures  # verify actual JIT execution
