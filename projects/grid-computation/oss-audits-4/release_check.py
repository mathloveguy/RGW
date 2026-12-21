#!/usr/bin/env python3
"""Helpers for the batch 4 release check of the twelve triage candidates.

See RELEASE_CHECK.md for the packages, the run commands and the results. Nine
repro scripts run unchanged against the installed release. Three need help:

    python release_check.py adapt-elz02 DIR
        Write DIR/ELZ-02_repro.py, which reads the modelling options from the
        path given as its first argument instead of the audit's /tmp clone.
        Pass the release sdist's tests/inputs/test_modeling_options.yaml.

    python release_check.py pudl01 PATH/TO/pudl/transform/eia923.py
        Run the release's _core_eia923__monthly_cooling_system_information on
        the PUDL-01 input. Only that function is taken from the file (by AST,
        decorator removed). The pudl helpers it calls are replaced: NA
        standardisation, deduplication, dtype application and encoding by the
        identity (one row, no NA codes, no duplicates), and convert_to_date by
        report_year/report_month -> report_date. Needs numpy and pandas only.

    python release_check.py silicone-pandas
        With silicone installed, derive a TimeDepRatio from a positive-only
        database for a target with no zero values. Under pandas 2 this works;
        under pandas 3 the release raises the "sign not seen" ValueError.
"""
import ast
import sys
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
CFS_IN_GPM = 448.8311688


def adapt_elz02(out_dir):
    src = (HERE / "heat-buildings-process/repros/ELZ-02_repro.py").read_text()
    old = 'Path("/tmp/rgw_oss_4/heat-buildings-process/electrolyzer/tests/inputs/test_modeling_options.yaml")'
    assert src.count(old) == 1, old
    out = Path(out_dir) / "ELZ-02_repro.py"
    out.write_text(src.replace(old, "Path(sys.argv[1])"))
    print(f"wrote {out}")


def pudl01(eia923_path):
    import numpy as np
    import pandas as pd

    tree = ast.parse(Path(eia923_path).read_text())
    name = "_core_eia923__monthly_cooling_system_information"
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name)
    fn.decorator_list = []
    helpers = types.SimpleNamespace(
        standardize_na_values=lambda df: df,
        dedupe_and_drop_nas=lambda df, primary_key_cols: df,
        convert_to_date=lambda df: df.assign(
            report_date=pd.to_datetime(dict(year=df.report_year, month=df.report_month, day=1))
        ).drop(columns=["report_year", "report_month"]),
    )
    ns = {
        "pd": pd,
        "np": np,
        "pudl": types.SimpleNamespace(helpers=helpers),
        "apply_pudl_dtypes": lambda df, **kw: df,
        "PUDL_PACKAGE": types.SimpleNamespace(encode=lambda df: df),
    }
    exec(compile(ast.Module(body=[fn], type_ignores=[]), str(eia923_path), "exec"), ns)
    raw = pd.DataFrame({
        "plant_id_eia": [1], "report_year": [2008], "report_month": [1],
        "cooling_id_eia": ["C1"], "cooling_type": ["rc"],
        "monthly_average_consumption_rate_gallons_per_minute": [10.0],
        "monthly_average_discharge_rate_gallons_per_minute": [20.0],
        "monthly_average_diversion_rate_gallons_per_minute": [30.0],
        "monthly_average_withdrawal_rate_gallons_per_minute": [40.0],
        "annual_average_consumption_rate_cubic_feet_per_second": [1.0],
        "annual_average_discharge_rate_cubic_feet_per_second": [2.0],
        "annual_average_withdrawal_rate_cubic_feet_per_second": [3.0],
    })
    out = ns[name](raw)
    ratios = []
    for col, cfs in [
        ("monthly_average_consumption_rate_gallons_per_minute", 10.0),
        ("annual_average_consumption_rate_gallons_per_minute", 1.0),
        ("annual_average_discharge_rate_gallons_per_minute", 2.0),
        ("annual_average_withdrawal_rate_gallons_per_minute", 3.0),
    ]:
        got = float(out[col].iloc[0])
        ratios.append(got / (cfs * CFS_IN_GPM))
        print(f"{col}: {got:.6f} = {ratios[-1]:.6f} x one conversion")
    return 0 if all(abs(r - 1.0) < 1e-9 for r in ratios) else 1


def silicone_pandas():
    import pandas as pd
    from pyam import IamDataFrame
    from silicone.database_crunchers.time_dep_ratio import TimeDepRatio

    cols = ["model", "scenario", "region", "variable", "unit", 2020, 2050]
    infiller = IamDataFrame(pd.DataFrame([
        ["M", "S1", "World", "Emissions|CO2", "Mt CO2/yr", 10.0, 10.0],
        ["M", "S1", "World", "Emissions|CH4", "Mt CH4/yr", 2.0, 2.0],
    ], columns=cols))
    target = IamDataFrame(pd.DataFrame([
        ["M2", "P", "World", "Emissions|CO2", "Mt CO2/yr", 5.0, 4.0],
    ], columns=cols))
    print("pandas", pd.__version__)
    try:
        res = TimeDepRatio(infiller).derive_relationship("Emissions|CH4", ["Emissions|CO2"])(target)
    except ValueError as exc:
        print("ValueError:", exc)
        return 1
    print(res.timeseries())
    return 0


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "adapt-elz02":
        return adapt_elz02(sys.argv[2]) or 0
    if len(sys.argv) == 3 and sys.argv[1] == "pudl01":
        return pudl01(sys.argv[2])
    if len(sys.argv) == 2 and sys.argv[1] == "silicone-pandas":
        return silicone_pandas()
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
