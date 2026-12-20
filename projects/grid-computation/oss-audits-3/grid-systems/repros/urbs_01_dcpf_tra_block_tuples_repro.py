"""Standalone reproducer for URBS-01: add_transmission_dc references undeclared m.tra_block_tuples.

Pinned repo: tum-ens/urbs @ master 37487e67e905af3a21360f72c75be20c533ad9
Location: urbs/features/transmission.py:197-200

`add_transmission_dc()` declares `m.tra_cap_unit = pyomo.Var(m.tra_block_tuples, ...)`
without declaring `m.tra_block_tuples` (unlike `add_transmission()` at line 46).
Every DCPF model on `master` crashes with `AttributeError`.
"""
import os
import sys

URBS_REPO = os.environ.get("URBS_REPO", "/tmp/rgw_oss_3/grid-systems/urbs")
sys.path.insert(0, URBS_REPO)

import urbs


def main() -> int:
    data = urbs.read_input(os.path.join(URBS_REPO, "Input/single_year_example.xlsx"), year=2019)
    data = {k: v.copy() for k, v in data.items()}
    data["transmission"] = data["transmission"].copy()
    data["transmission"]["reactance"] = 0.1
    data["transmission"]["base_voltage"] = 380.0
    data["transmission"]["difflimit"] = 30.0
    try:
        m = urbs.create_model(data, dt=1, timesteps=range(0, 5))
        print(f"PASS: DCPF model created cleanly (dpf={m.mode['dpf']}, tra_block_tuples={len(m.tra_block_tuples)}).")
        return 0
    except AttributeError as exc:
        print(f"FAIL: DCPF create_model crashed with AttributeError: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
