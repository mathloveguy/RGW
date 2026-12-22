"""How much fuel would four southeastern utilities save by calling all their demand response in the 50 costliest hours of the year?

python demand_response_value.py ferc714_xbrl.duckdb
Get the file (60 MB) from https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/nightly/ferc714_xbrl.duckdb

Uses each utility's own hourly marginal cost ("system lambda") from FERC Form 714 and the enrolled MW and cost in demand_response.csv.
"Most" assumes every enrolled MW responds in each hour and none of the energy is used later. "Shifted" allows at most four hours a day
and has customers use the same energy later at that day's median cost. Needs duckdb and pandas.
"""
import sys
from pathlib import Path

import duckdb
import pandas as pd

LAMBDA = "balancing_authority_area_system_lambda_data_and_description_of_economic_dispatch_02_6_instant"
DEMAND = "planning_area_hourly_demand_and_forecast_summer_and_winter_peak_demand_and_annual_net_energy_for_load_03_2_instant"
UTILITIES = {"C001030": 6452, "C000136": 6455, "C000116": 18454, "C000290": 5416}  # FERC respondent: EIA utility
db = duckdb.connect(sys.argv[1], read_only=True)
enrolled = pd.read_csv(Path(__file__).with_name("demand_response.csv")).set_index("utility_id_eia")


def hourly(table, column, entity):
    """Latest filing for each hour. Some filings write midnight as 24:00."""
    q = db.execute(f'select publication_time, date, {column} v from "{table}" where entity_id = ? and {column} is not null', [entity]).df()
    late = q.date.str.contains("T24:00")
    q["t"] = pd.to_datetime(q.date.str.replace("T24:00", "T00:00"), format="ISO8601") + pd.to_timedelta(late.astype(int), unit="D")
    return q.sort_values("publication_time").drop_duplicates("t", keep="last").set_index("t").v.sort_index()


for entity, eia in UTILITIES.items():
    cost, demand, row = hourly(LAMBDA, "system_lambda", entity), hourly(DEMAND, "planning_area_hourly_demand_megawatts", entity), enrolled.loc[eia]
    print(f"\n{row.utility}: {row.potential_mw_2025:,.0f} MW, ${row.cost_musd_2025:.1f} million in 2025")
    for year in range(2021, 2026):
        window = slice(f"{year}-01-01 01:00", f"{year + 1}-01-01 00:00")
        c, d = cost[window], demand[window]
        if len(c) < 8700 or len(d) < 8700:
            print(year, "incomplete", len(c), len(d))
            continue
        day = c.index.floor("D")
        most = c.nlargest(50).sum() * row.potential_mw_2025 / 1e6
        gain = c - c.groupby(day).transform("median")
        shifted = gain[c.groupby(day).rank(ascending=False, method="first") <= 4].nlargest(50).sum() * row.potential_mw_2025 / 1e6
        print(f"{year}: median ${c.median():.0f}/MWh, at the peak hour ({d.idxmax():%d %b %H:%M}) ${c.get(d.idxmax(), float('nan')):.0f}, "
              f"50 costliest hours ${c.nlargest(50).mean():.0f}; fuel saved at most ${most:.1f} million ({most / row.cost_musd_2025:.0%} of cost), shifted ${shifted:.1f} million")
