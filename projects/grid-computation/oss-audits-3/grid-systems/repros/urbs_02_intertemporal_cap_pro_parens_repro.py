"""Standalone reproducer for URBS-02: intertemporal def_process_capacity_rule misparenthesization.

Pinned repo: tum-ens/urbs @ master 37487e67e905af3a21360f72c75be20c533ad9
Location: urbs/model.py:625-630

In the `else` branch of `def_process_capacity_rule()` (intertemporal mode, non-constant
capacity), `- sum(m.cap_decommissioned[...])` is accidentally placed inside the
`if (sit, pro, stf_built, stf) in m.operational_pro_tuples` condition, causing Python
to compute `m.operational_pro_tuples - 0` and crash every intertemporal model with
`TypeError`.
"""
import os
import sys

URBS_REPO = os.environ.get("URBS_REPO", "/tmp/rgw_oss_3/grid-systems/urbs")
sys.path.insert(0, URBS_REPO)

import urbs


def main() -> int:
    data = urbs.read_input(os.path.join(URBS_REPO, "Input/Intertemporal_example"), year=2019)
    data = {k: v.copy() for k, v in data.items()}
    gp = data["global_prop"].copy()
    gp.loc[(2019, "CO2 budget"), "value"] = float("inf")
    gp.loc[(2019, "Cost budget"), "value"] = float("inf")
    for y in (2019, 2024, 2029):
        gp.loc[(y, "mode"), "value"] = "intertemporal"
        gp.loc[(y, "Weight"), "value"] = 5
        gp.loc[(y, "Cost limit"), "value"] = float("inf")
    data["global_prop"] = gp.sort_index()
    try:
        m = urbs.create_model(data, dt=1, timesteps=range(0, 5))
        print(f"PASS: intertemporal model created cleanly (cap_pro count={len(m.cap_pro)}).")
        return 0
    except TypeError as exc:
        print(f"FAIL: intertemporal create_model crashed with TypeError: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
