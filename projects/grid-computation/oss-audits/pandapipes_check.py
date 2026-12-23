"""Check PANDAPIPES-02 on a district-heating pipe with an analytic energy balance."""

from argparse import ArgumentParser
from math import exp, isclose, isnan, pi

import pandapipes as pp
from pandapipes.idx_branch import IdxBranch
from pandapipes.properties.fluids import create_constant_property

INLET, COLD, WARM = 353.15, 283.15, 303.15  # K
CP, FLOW, LENGTH = 4180.0, 2.0, 1000.0  # J/(kg K), kg/s, m
UA = 0.2543 * LENGTH  # W/K, from ISOPLUS_DRE100_STD in Pipe.csv
OMIT = object()


def network(kind, text=OMIT, sections=1, insulated=False):
    net = pp.create_empty_network(fluid="water")
    create_constant_property(net, "heat_capacity", CP, warn_on_duplicates=False)
    j0, j1 = [pp.create_junction(net, pn_bar=4, tfluid_k=INLET) for _ in range(2)]
    pp.create_ext_grid(net, j0, p_bar=4, t_k=INLET, type="pt")
    pp.create_sink(net, j1, mdot_kg_per_s=FLOW)
    args = {"length_km": LENGTH / 1000, "sections": sections}
    if text is not OMIT:
        args["text_k"] = text
    if kind.endswith("from_parameters"):
        args.update(
            inner_diameter_mm=107.1,
            outer_diameter_mm=114.3,
            k_mm=0.1,
            u_w_per_m2k=0.0 if insulated else 0.2543 / (pi * 0.1143),
        )
    else:
        args["std_type"] = "ISOPLUS_DRE100_STD"
    if kind.startswith("create_pipes"):
        j0, j1 = [j0], [j1]
    getattr(pp, kind)(net, j0, j1, **args)
    return net


def solve(net, ambient, effective, ua=UA):
    pp.pipeflow(net, mode="sequential", ambient_temperature=ambient, use_numba=False)
    assert net.converged
    assert (net._pit["branch"][:, IdxBranch.TEXT] == effective).all()
    result = net.res_pipe.loc[0]
    expected = effective + (INLET - effective) * exp(-ua / (FLOW * CP))
    assert isclose(result.mdot_from_kg_per_s, FLOW, rel_tol=0, abs_tol=1e-10)
    assert isclose(result.t_from_k, INLET, rel_tol=0, abs_tol=1e-8)
    assert isclose(result.t_outlet_k, expected, rel_tol=0, abs_tol=1e-8)
    return result.t_outlet_k, FLOW * CP * (INLET - result.t_outlet_k) / 1000


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument(
        "--stage", choices=["release", "default-only", "fixed"], default="fixed"
    )
    stage = parser.parse_args().stage
    print(f"pandapipes {pp.__version__}, stage={stage}")
    for kind in (
        "create_pipe",
        "create_pipes",
        "create_pipe_from_parameters",
        "create_pipes_from_parameters",
    ):
        for text in (OMIT, None, COLD, 0.0):
            net = network(kind, text)
            zero_default = stage == "release" and kind == "create_pipe" and text is OMIT
            missing = (text is OMIT or text is None) and not zero_default
            effective = COLD if missing else (0.0 if zero_default else text)
            stored = net.pipe.at[0, "text_k"]
            if missing:
                assert isnan(stored)
            else:
                assert stored == effective
            outlet, loss = solve(net, COLD, effective)
            print(
                kind,
                "omitted" if text is OMIT else str(text),
                f"{outlet:.6f} K {loss:.6f} kW",
            )

    # Check a second solve on the very same network; explicit overrides stay fixed.
    for sections in (1, 2):
        for text in (None, COLD, 0.0):
            net = network("create_pipe", text, sections)
            solve(net, COLD, COLD if text is None else text)
            retained = stage == "fixed" or sections > 1
            if text is None:
                assert isnan(net.pipe.at[0, "text_k"]) == retained
            target = (WARM if retained else COLD) if text is None else text
            outlet, loss = solve(net, WARM, target)
            if text is None:
                print(
                    f"reuse {sections=}: {target} K effective, {outlet:.6f} K {loss:.6f} kW"
                )
    for text in (None, 0.0):
        solve(
            network("create_pipe_from_parameters", text, insulated=True),
            COLD,
            COLD if text is None else text,
            ua=0.0,
        )


if __name__ == "__main__":
    main()
