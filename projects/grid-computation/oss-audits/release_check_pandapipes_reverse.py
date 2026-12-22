#!/usr/bin/env python3
"""PANDAPIPES-01 against the released package (pandapipes 0.18.0): reversed gas pipes.

Drawing a pipe from the delivery node to the supply node changes only its
label; the physics must mirror the forward drawing. This check separates two
effects without any density formula of its own:

  Solver.    Pressure at the delivery node and mass flow in a looped ring must
             not depend on which way a pipe is drawn.
  Endpoints. For the reversed drawing, the reported from-end values must equal
             the forward to-end values with the sign of velocity flipped, and
             vice versa (temperature, pressure, velocity).

Both computation backends (use_numba=False and True) are run. Cases follow the
earlier repro: a 20 km DN300 hydrogen pipe at 50 bar, 80 degC inlet, 10 degC
ambient, 2 kg/s, bidirectional mode; a three-node ring with 3 kg/s demand; and
the single pipe at inlet temperatures from 10 to 80 degC.
The earlier script's continuity helper needs Fluid.get_normal_compressibility,
which this release lacks.

Setup used on 21 December 2026 (Python 3.12):
    python3.12 -m venv venv && . venv/bin/activate && pip install pandapipes==0.18.0 numba

Exit status 0 when a solver effect and an endpoint effect both appear.
"""
import sys
import warnings

import numpy as np
import pandapipes as pp

warnings.filterwarnings("ignore")
TOL = dict(tol_p=1e-8, tol_m=1e-8, tol_T=1e-8, tol_res=1e-8, max_iter_bidirect=30)


def pipe(reverse, numba, t_in_k=353.15):
    net = pp.create_empty_network(fluid="hydrogen")
    pp.create_junction(net, pn_bar=50.0, tfluid_k=t_in_k)
    pp.create_junction(net, pn_bar=50.0, tfluid_k=283.15)
    pp.create_ext_grid(net, 0, p_bar=50.0, t_k=t_in_k, type="pt")
    pp.create_sink(net, 1, mdot_kg_per_s=2.0)
    f, t = (1, 0) if reverse else (0, 1)
    pp.create_pipe_from_parameters(net, f, t, length_km=20.0, inner_diameter_mm=300.0, k_mm=0.05,
                                   u_w_per_m2k=5.0, text_k=283.15)
    pp.pipeflow(net, mode="bidirectional", use_numba=numba, **TOL)
    return net


def ring(reverse, numba):
    net = pp.create_empty_network(fluid="hydrogen")
    j0 = pp.create_junction(net, pn_bar=50.0, tfluid_k=353.15)
    j1 = pp.create_junction(net, pn_bar=50.0, tfluid_k=283.15)
    j2 = pp.create_junction(net, pn_bar=50.0, tfluid_k=283.15)
    pp.create_ext_grid(net, j0, p_bar=50.0, t_k=353.15, type="pt")
    pp.create_sink(net, j2, mdot_kg_per_s=3.0)
    for a, b, L in ((j0, j1, 12.0), (j1, j2, 12.0)):
        pp.create_pipe_from_parameters(net, a, b, length_km=L, inner_diameter_mm=250.0, k_mm=0.05,
                                       u_w_per_m2k=5.0, text_k=283.15)
    a, b = (j2, j0) if reverse else (j0, j2)
    pp.create_pipe_from_parameters(net, a, b, length_km=24.0, inner_diameter_mm=250.0, k_mm=0.05,
                                   u_w_per_m2k=5.0, text_k=283.15)
    pp.pipeflow(net, mode="bidirectional", use_numba=numba, **TOL)
    return net


def main():
    print(f"pandapipes {pp.__version__}")
    solver_effect = endpoint_effect = False
    for numba in (False, True):
        fwd, rev = pipe(False, numba), pipe(True, numba)
        rf, rr = fwd.res_pipe.iloc[0], rev.res_pipe.iloc[0]
        p_f, p_r = fwd.res_junction.p_bar.at[1], rev.res_junction.p_bar.at[1]
        dp_f, dp_r = 50.0 - p_f, 50.0 - p_r
        print(f"\nuse_numba={numba}")
        print(f"  single pipe, delivery pressure: forward {p_f:.6f} bar, reversed {p_r:.6f} bar "
              f"(drop {dp_f:.6f} vs {dp_r:.6f} bar, {100 * (dp_r - dp_f) / dp_f:+.2f}%)")
        print(f"  delivery temperature: forward {fwd.res_junction.t_k.at[1] - 273.15:.4f} degC, "
              f"reversed {rev.res_junction.t_k.at[1] - 273.15:.4f} degC")
        pairs = [("t_k", rf.t_to_k, rr.t_from_k, rf.t_from_k, rr.t_to_k),
                 ("p_bar", rf.p_to_bar, rr.p_from_bar, rf.p_from_bar, rr.p_to_bar),
                 ("v_m_per_s", rf.v_to_m_per_s, -rr.v_from_m_per_s, rf.v_from_m_per_s, -rr.v_to_m_per_s)]
        for name, a1, b1, a2, b2 in pairs:
            print(f"  {name:<10} forward to-end {a1:10.4f} vs reversed from-end {b1:10.4f}; "
                  f"forward from-end {a2:10.4f} vs reversed to-end {b2:10.4f}")
        # Endpoint check uses temperature and velocity; pressures inherit the solver effect.
        mism = [abs(a1 - b1) / max(abs(a1), 1e-9) for n, a1, b1, a2, b2 in pairs if n != "p_bar"] + \
               [abs(a2 - b2) / max(abs(a2), 1e-9) for n, a1, b1, a2, b2 in pairs if n != "p_bar"]
        lf, lr = ring(False, numba), ring(True, numba)
        mf, mr = abs(lf.res_pipe.mdot_from_kg_per_s.at[2]), abs(lr.res_pipe.mdot_from_kg_per_s.at[2])
        print(f"  ring, lower pipe |mdot|: forward {mf:.6f}, reversed {mr:.6f} kg/s ({100 * (mr - mf) / mf:+.2f}%); "
              f"demand pressure {lf.res_junction.p_bar.at[2]:.6f} vs {lr.res_junction.p_bar.at[2]:.6f} bar")
        solver_effect |= abs(dp_r - dp_f) / dp_f > 1e-6 or abs(mr - mf) / mf > 1e-6
        endpoint_effect |= max(mism) > 1e-6

    print("\nsingle pipe, NumPy backend: pressure-drop change from reversing the drawing, by inlet temperature")
    for t_in_c in (10.0, 20.0, 40.0, 80.0):
        f, r = pipe(False, False, t_in_c + 273.15), pipe(True, False, t_in_c + 273.15)
        dpf, dpr = 50.0 - f.res_junction.p_bar.at[1], 50.0 - r.res_junction.p_bar.at[1]
        print(f"  inlet {t_in_c:4.0f} degC, outlet {f.res_junction.t_k.at[1] - 273.15:7.4f} degC: "
              f"drop {dpf:.6f} vs {dpr:.6f} bar ({100 * (dpr - dpf) / dpf:+.3f}%)")

    print(f"\nsolver effect present: {solver_effect}; endpoint reporting effect present: {endpoint_effect}")
    ok = solver_effect and endpoint_effect
    print("release behaviour as recorded" if ok else "release behaviour differs from the record")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
