"""Reproducer for switch_02: hydro_system final/initial volume check bypassed.

In switch_model/generators/extensions/hydro_system.py:317-321:
    mod.Set_res_initial_vol_If_Setting_res_final_vol = BuildCheck(
        mod.TIMESERIES,
        rule=lambda m, ts: m.res_final_vol == float("inf")
        or m.res_initial_vol != float("inf"),
    )

Comparing indexed Pyomo Param objects directly to float("inf") evaluates
`m.res_initial_vol != float("inf")` as True without checking any (r, ts) entry,
allowing res_final_vol to be set without res_initial_vol.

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
        "hydro_system",
        "basic",
        "inputs",
    )
    with tempfile.TemporaryDirectory() as tmp:
        inp = os.path.join(tmp, "inputs")
        shutil.copytree(example_inputs, inp)
        # Inspect reservoir/timeseries IDs and write res_final_vol without res_initial_vol
        with open(os.path.join(inp, "reservoirs.csv")) as fh:
            first_res = fh.read().splitlines()[1].split(",")[0]
        with open(os.path.join(inp, "timeseries.csv")) as fh:
            first_ts = fh.read().splitlines()[1].split(",")[0]
        with open(os.path.join(inp, "reservoir_ts_data.csv"), "w") as fh:
            fh.write("RESERVOIRS,TIMESERIES,res_initial_vol,res_final_vol\n")
            fh.write(f"{first_res},{first_ts},.,0.072\n")

        with open(os.path.join(inp, "modules.txt")) as fh:
            modules = [
                line.strip()
                for line in fh
                if line.strip() and not line.strip().startswith("#")
            ]
        model = create_model(modules, args=[])
        model.options.input_aliases = []
        try:
            inst = model.load_inputs(inputs_dir=inp)
        except ValueError as exc:
            if "Set_res_initial_vol_If_Setting_res_final_vol" in str(exc):
                print("PASS: BuildCheck caught res_final_vol without res_initial_vol")
                return 0
            raise

    print(
        f"FAIL (unpatched): instance built with res_initial_vol={inst.res_initial_vol[first_res, first_ts]} "
        f"and res_final_vol={inst.res_final_vol[first_res, first_ts]}"
    )
    return 1


if __name__ == "__main__":
    sys.exit(main())
