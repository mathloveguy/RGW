"""Reproducer for otoole_03: WriteExcel._form_parameter_template mutates config.

In src/otoole/write_strategies.py:75-88, `indices = self.user_config[...]["indices"]`
is mutated in place by `remove("YEAR")` / `extend(...)`, corrupting the shared
user_config dictionary on repeated calls or downstream operations.

Exits 1 on unpatched HEAD, 0 on patched HEAD.
"""

import sys

import pandas as pd
from otoole.write_strategies import WriteExcel


def main() -> int:
    cfg = {
        "REGION": {"type": "set", "dtype": "str"},
        "TECHNOLOGY": {"type": "set", "dtype": "str"},
        "YEAR": {"type": "set", "dtype": "int"},
        "CapitalCost": {
            "type": "param",
            "indices": ["REGION", "TECHNOLOGY", "YEAR"],
            "dtype": "float",
        },
        "OperationalLife": {
            "type": "param",
            "indices": ["REGION", "TECHNOLOGY"],
            "dtype": "float",
        },
    }
    writer = WriteExcel(user_config=cfg)
    inp = {"YEAR": pd.DataFrame({"VALUE": [2020, 2021]})}
    writer._form_parameter_template("CapitalCost", input_data=inp)
    writer._form_parameter_template("OperationalLife", input_data=inp)

    cap_idx = cfg["CapitalCost"]["indices"]
    op_idx = cfg["OperationalLife"]["indices"]
    print(f"CapitalCost indices={cap_idx}, OperationalLife indices={op_idx}")
    if cap_idx != ["REGION", "TECHNOLOGY", "YEAR"] or op_idx != [
        "REGION",
        "TECHNOLOGY",
    ]:
        print("FAIL (unpatched): user_config indices mutated in place")
        return 1

    print("PASS: WriteExcel._form_parameter_template does not mutate user_config")
    return 0


if __name__ == "__main__":
    sys.exit(main())
