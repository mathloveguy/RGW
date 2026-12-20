"""Reproducer for switch_03: spinning_reserves uses stale m.lz_demand_mw.

In switch_model/balancing/operating_reserves/spinning_reserves.py:349 and 378,
both hawaii_spinning_reserve_requirements and nrel_3_5_spinning_reserve_requirements
fall back to `m.lz_demand_mw`, which was renamed to `m.zone_demand_mw` in
switch_model/balancing/load_zones.py. Using either rule without local_td
crashes with AttributeError during model construction.

Exits 1 on unpatched HEAD, 0 on patched HEAD.
"""

import os
import shutil
import sys
import tempfile

import switch_model
from switch_model.utilities import create_model


def main() -> int:
    example_inputs = os.path.join(
        os.path.dirname(os.path.dirname(switch_model.__file__)),
        "examples",
        "3zone_toy",
        "inputs",
    )
    with tempfile.TemporaryDirectory() as tmp:
        inp = os.path.join(tmp, "inputs")
        shutil.copytree(example_inputs, inp)
        with open(os.path.join(inp, "modules.txt")) as fh:
            modules = [
                line.strip()
                for line in fh
                if line.strip() and not line.strip().startswith("#")
            ]
        # Replace no_commit with commit.operate and omit local_td
        modules = [
            "switch_model.generators.core.commit.operate"
            if m == "switch_model.generators.core.no_commit"
            else m
            for m in modules
            if m != "switch_model.transmission.local_td"
        ]
        modules.extend(
            [
                "switch_model.balancing.operating_reserves.areas",
                "switch_model.balancing.operating_reserves.spinning_reserves",
            ]
        )
        model = create_model(
            modules, args=["--spinning-requirement-rule", "3+5"]
        )
        model.options.input_aliases = []
        try:
            inst = model.load_inputs(inputs_dir=inp)
            key = next(iter(inst.NREL35VarGenSpinningReserveRequirement))
            b, t = key
            for v in inst.DispatchGen.values():
                v.set_value(0.0)
            val = inst.NREL35VarGenSpinningReserveRequirement[key]()
            expected = 0.03 * sum(
                inst.zone_demand_mw[z, t]
                for z in inst.LOAD_ZONES
                if b == inst.zone_balancing_area[z]
            )
        except AttributeError as exc:
            print(f"FAIL (unpatched): AttributeError: {exc}")
            return 1

        assert abs(val - expected) < 1e-9, (val, expected)
        print(f"PASS: NREL35VarGenSpinningReserveRequirement[{key}] = {val} == 0.03 * load")
        return 0


if __name__ == "__main__":
    sys.exit(main())
