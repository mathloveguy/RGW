"""Reproducer for PGM-01: all_same_current_angle_measurement_type_on_terminal flags wrong terminal.

On unpatched PowerGridModel/power-grid-model @ 889ed216, _rules.py:1015 computes
`np.setdiff1d(measurement_sorted_indices, terminal_sorted_indices)` comparing indices
from two unrelated unique() calls and indexing back into `sorted_values`.
When terminal (obj=1, branch_from) has mixed angles (local + global) and terminal
(obj=2, branch_from) has a single sensor (local), it flags id=12 instead of [10, 11].

Exits 1 while buggy, 0 when fixed.
"""
import importlib.util
from pathlib import Path
import sys

from power_grid_model import (
    AngleMeasurementType,
    ComponentType,
    DatasetType,
    MeasuredTerminalType,
    initialize_array,
)
from power_grid_model._core.dataset_definitions import AttributeType as AT

REPO_RULES = Path("/tmp/rgw_oss_3/grid-flex-data/power-grid-model/src/power_grid_model/validation/_rules.py")


def load_repo_rules():
    spec = importlib.util.spec_from_file_location("pgm_repo_rules", REPO_RULES)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    rules = load_repo_rules()
    s = initialize_array(DatasetType.input, ComponentType.sym_current_sensor, 3)
    s["id"] = [10, 11, 12]
    s["measured_object"] = [1, 1, 2]
    s["measured_terminal_type"] = [MeasuredTerminalType.branch_from] * 3
    s["angle_measurement_type"] = [
        AngleMeasurementType.local_angle,
        AngleMeasurementType.global_angle,
        AngleMeasurementType.local_angle,
    ]
    errs = rules.all_same_current_angle_measurement_type_on_terminal(
        {ComponentType.sym_current_sensor: s},
        ComponentType.sym_current_sensor,
        AT.measured_object,
        AT.measured_terminal_type,
        AT.angle_measurement_type,
    )
    got_ids = sorted(errs[0].ids) if errs else []
    print(f"Got error ids={got_ids}, expected [10, 11]")
    if got_ids != [10, 11]:
        print("FAIL: wrong terminal flagged for mixed angle_measurement_type")
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
