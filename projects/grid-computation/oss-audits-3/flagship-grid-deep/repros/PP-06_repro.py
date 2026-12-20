#!/usr/bin/env python3
"""Standalone reproducer for PP-06.

Bug: e2nIEE/pandapower pandapower/control/controller/pq_control.py:227 computes
`q_mvar = np.min((q_mvar * self.sign, max_q_mvar * self.sign))`, which collapses
arrays/Series to a single scalar, flips the sign and selects the larger
magnitude for sgen (`self.sign = -1`), and fails to clamp negative reactive
power for loads (`self.sign = +1`).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--repo",
        type=Path,
        default=Path("/tmp/rgw_oss_3/flagship-grid-deep/pandapower"),
    )
    args = parser.parse_args()
    sys.path.insert(0, str(args.repo))

    from pandapower.control.controller.pq_control import PQController
    from pandapower.create import create_buses, create_load, create_sgen
    from pandapower.network import pandapowerNet

    failures = []

    # Case 1: sgen (self.sign = -1), 2 elements
    net_s = pandapowerNet(name="pp06_sgen")
    (b,) = create_buses(net_s, 1, vn_kv=20.0)
    s0 = create_sgen(net_s, b, p_mw=8.0, q_mvar=8.0, sn_mva=10.0)
    s1 = create_sgen(net_s, b, p_mw=6.0, q_mvar=9.0, sn_mva=10.0)
    ctrl_s = PQController(net_s, element_index=[s0, s1], element="sgen")
    p_s, q_s = ctrl_s.limit_to_inverter_sizing(ctrl_s.p_mw.copy(), ctrl_s.q_mvar.copy())
    exp_s = np.array([6.0, 8.0])
    print(f"sgen: got q={q_s!r} (type={type(q_s).__name__}), expected={exp_s.tolist()}")
    if np.ndim(q_s) != 1 or not np.allclose(np.asarray(q_s), exp_s, atol=1e-9):
        failures.append("sgen")

    # Case 2: load (self.sign = +1), negative & positive Q exceeding limit
    net_l = pandapowerNet(name="pp06_load")
    (bl,) = create_buses(net_l, 1, vn_kv=20.0)
    l0 = create_load(net_l, bl, p_mw=8.0, q_mvar=8.0, sn_mva=10.0)
    l1 = create_load(net_l, bl, p_mw=6.0, q_mvar=-9.0, sn_mva=10.0)
    ctrl_l = PQController(net_l, element_index=[l0, l1], element="load")
    p_l, q_l = ctrl_l.limit_to_inverter_sizing(ctrl_l.p_mw.copy(), ctrl_l.q_mvar.copy())
    exp_l = np.array([6.0, -8.0])
    print(f"load: got q={q_l!r} (type={type(q_l).__name__}), expected={exp_l.tolist()}")
    if np.ndim(q_l) != 1 or not np.allclose(np.asarray(q_l), exp_l, atol=1e-9):
        failures.append("load")

    if failures:
        print(f"FAIL: PQController.limit_to_inverter_sizing failed for: {failures}")
        return 1
    print("PASS: PQController.limit_to_inverter_sizing clamps elementwise preserving sign.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
