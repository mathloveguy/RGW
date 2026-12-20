"""Reproducer for PVLIB-04: _initial_iv_params() omits rs[j] inside
np.expm1(isc[j] / nnsvth[j]) (line 51), causing dimensional mismatch (A/V) and
overflow/NaN on valid single-cell IV curves while keeping u=True.

Exits 1 on unpatched HEAD (ebdc82bd1b5bf2d176cb3fc3b2b8e05030d01a5e), 0 when patched.
"""

import sys

import numpy as np

from pvlib.ivtools.sdm._fit_desoto_pvsyst_sandia import _initial_iv_params
from pvlib.pvsystem import i_from_v


def main() -> int:
    iph_t, io_t, rs_t, rsh_t, nns_t = 9.5, 1e-10, 0.015, 20.0, 0.035
    v = np.linspace(0.0, 0.85, 80)
    i_raw = i_from_v(v, iph_t, io_t, rs_t, rsh_t, nns_t)
    mask = i_raw >= 0.0
    v, i = v[mask], i_raw[mask]
    i[-1] = 0.0
    ivcurves = {
        "v_oc": np.array([v[-1]]),
        "i_sc": np.array([i[0]]),
        "v": [v],
        "i": [i],
    }
    iph, io, rs, u = _initial_iv_params(
        ivcurves,
        np.array([1000.0]),
        np.array([v[-1]]),
        np.array([i[0]]),
        np.array([rsh_t]),
        np.array([nns_t]),
    )
    print(f"PVLIB-04: iph={iph}, io={io}, rs={rs}, u={u} (true iph={iph_t}, io={io_t})")
    if not (np.all(np.isfinite(iph)) and np.all(np.isfinite(io))):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
