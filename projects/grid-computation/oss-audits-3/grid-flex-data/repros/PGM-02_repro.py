"""Reproducer for PGM-02: KeyError in any_voltage_angle_measurement_if_global_current_measurement.

On unpatched PowerGridModel/power-grid-model @ 889ed216, _rules.py:1173 and 1177 index
`data[voltage_sensor_type]` without checking presence in `data`, crashing
`validate_input_data(..., CalculationType.state_estimation)` with KeyError when a
global_angle current sensor is validated with no voltage sensor or only asym_voltage_sensor.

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
from power_grid_model.validation.errors import MissingVoltageAngleMeasurementError

REPO_RULES = Path("/tmp/rgw_oss_3/grid-flex-data/power-grid-model/src/power_grid_model/validation/_rules.py")


def load_repo_rules():
    spec = importlib.util.spec_from_file_location("pgm_repo_rules", REPO_RULES)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    rules = load_repo_rules()
    cs = initialize_array(DatasetType.input, ComponentType.sym_current_sensor, 1)
    cs["id"] = [4]
    cs["measured_object"] = [3]
    cs["measured_terminal_type"] = [MeasuredTerminalType.branch_from]
    cs["angle_measurement_type"] = [AngleMeasurementType.global_angle]
    cs["i_sigma"] = [1.0]
    cs["i_angle_sigma"] = [0.1]
    cs["i_measured"] = [10.0]
    cs["i_angle_measured"] = [0.0]

    voltage_map = {
        ComponentType.sym_voltage_sensor: AT.u_angle_measured,
        ComponentType.asym_voltage_sensor: AT.u_angle_measured,
    }
    failures = []

    try:
        errs = rules.any_voltage_angle_measurement_if_global_current_measurement(
            {ComponentType.sym_current_sensor: cs},
            ComponentType.sym_current_sensor,
            (AT.angle_measurement_type, AngleMeasurementType.global_angle),
            voltage_map,
        )
        print(f"Case 1 (no voltage sensors): got {errs}")
        if len(errs) != 1 or not isinstance(errs[0], MissingVoltageAngleMeasurementError):
            failures.append("case1_wrong_error")
    except KeyError as exc:
        print(f"Case 1 (no voltage sensors): raised KeyError: {exc}")
        failures.append("case1_keyerror")

    avs = initialize_array(DatasetType.input, ComponentType.asym_voltage_sensor, 1)
    avs["id"] = [5]
    avs["measured_object"] = [1]
    avs["u_sigma"] = [1.0]
    avs["u_measured"] = [10500.0]
    avs["u_angle_measured"] = [0.0, -2.094, 2.094]
    try:
        errs2 = rules.any_voltage_angle_measurement_if_global_current_measurement(
            {ComponentType.sym_current_sensor: cs, ComponentType.asym_voltage_sensor: avs},
            ComponentType.sym_current_sensor,
            (AT.angle_measurement_type, AngleMeasurementType.global_angle),
            voltage_map,
        )
        print(f"Case 2 (only asym_voltage_sensor): got {errs2}, expected []")
        if errs2:
            failures.append("case2_unexpected_error")
    except KeyError as exc:
        print(f"Case 2 (only asym_voltage_sensor): raised KeyError: {exc}")
        failures.append("case2_keyerror")

    if failures:
        print(f"FAIL: {failures}")
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
