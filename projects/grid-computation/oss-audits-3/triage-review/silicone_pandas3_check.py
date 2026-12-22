"""SIL-03: TimeDepRatio on an ordinary positive input. Expected result: [[1. 1.]]

    pip install silicone && python3 silicone_pandas3_check.py
"""
import pandas as pd
from pyam import IamDataFrame
from silicone.database_crunchers import TimeDepRatio

COLS = ["model", "scenario", "region", "variable", "unit", 2020, 2050]
CO2, CH4 = "Emissions|CO2", "Emissions|CH4"
db = IamDataFrame(pd.DataFrame(
    [["M", "S1", "World", CO2, "Mt CO2/yr", 10.0, 10.0],
     ["M", "S1", "World", CH4, "Mt CH4/yr", 2.0, 2.0]], columns=COLS))
target = IamDataFrame(pd.DataFrame([["M2", "S2", "World", CO2, "Mt CO2/yr", 5.0, 5.0]], columns=COLS))
print("pandas", pd.__version__)
try:
    print(TimeDepRatio(db).derive_relationship(CH4, [CO2])(target).timeseries().values)
except ValueError as exc:
    print("ValueError:", exc)
