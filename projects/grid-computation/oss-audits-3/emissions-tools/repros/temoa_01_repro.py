"""Standalone reproducer for TEMOA-01.

unit_commitment/core/data_puller.py:poll_startup_cost_results computes
startup emission costs and appends CostType.EMISS / CostType.D_EMISS into
exchange_costs whenever '-' in r. Meanwhile table_data_puller.py:poll_emissions
already invokes uc.poll_emission_results(model, flows) and writes the same
startup emission costs into emission_entries (merged into regular_entries).
TableWriter._insert_cost_results inserts both regular_entries and
exchange_entries into output_cost, double-counting startup emission costs
(2.0x) for exchange technologies.

Exits 1 on unpatched HEAD, 0 when fixed.
"""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path
from types import SimpleNamespace

import pyomo.environ as pyo

from temoa._internal.exchange_tech_cost_ledger import CostType
from temoa._internal.table_data_puller import poll_cost_results, poll_emissions
from temoa._internal.table_writer import TableWriter

SCHEMA_PATH = (
    Path("/tmp/rgw_oss_3/emissions-tools/temoa/temoa/db_schema/temoa_schema_v4.sql")
)


def build_model() -> pyo.ConcreteModel:
    m = pyo.ConcreteModel()
    m.enabled_extensions = {"unit_commitment"}
    m.time_optimize = pyo.Set(initialize=[2020])
    m.time_future = pyo.Set(initialize=[2020])
    m.time_season = pyo.Set(initialize=["S1"])
    m.time_of_day = pyo.Set(initialize=["D1"])
    m.global_discount_rate = pyo.Param(initialize=0.0)
    m.period_length = pyo.Param(m.time_optimize, initialize={2020: 1})
    m.process_vintages = {("R1-R2", 2020, "tx"): [2020]}
    m.uc_unit_capacity = pyo.Param([("R1-R2", "tx")], initialize={("R1-R2", "tx"): 10.0})
    m.uc_startup_cost = pyo.Param([], initialize={})
    m.uc_startup_emissions = pyo.Param(
        [("R1-R2", "co2", "tx")], initialize={("R1-R2", "co2", "tx"): 2.0}
    )
    m.cost_emission = pyo.Param([("R1-R2", 2020, "co2")], initialize={("R1-R2", 2020, "co2"): 5.0})
    m.v_uc_started = pyo.Var([("R1-R2", 2020, "S1", "D1", "tx", 2020)], initialize=3.0)
    m.lifetime_process = pyo.Param([("R1-R2", "tx", 2020), ("R2-R1", "tx", 2020)], initialize=10)
    m.tech_annual = set()
    m.process_inputs = {
        ("R1-R2", 2020, "tx", 2020): ("el",),
        ("R2-R1", 2020, "tx", 2020): ("el",),
    }
    m.process_outputs_by_input = {
        ("R1-R2", 2020, "tx", 2020, "el"): ("el",),
        ("R2-R1", 2020, "tx", 2020, "el"): ("el",),
    }
    m.v_flow_out = pyo.Var(
        [
            ("R1-R2", 2020, "S1", "D1", "el", "tx", 2020, "el"),
            ("R2-R1", 2020, "S1", "D1", "el", "tx", 2020, "el"),
        ],
        initialize=1.0,
    )
    m.v_flow_out_annual = pyo.Var([], initialize=0.0)
    m.v_new_capacity = pyo.Var([], initialize=0.0)
    m.v_annual_retirement = pyo.Var([], initialize=0.0)
    m.cost_invest = pyo.Param([], initialize={})
    m.cost_fixed = pyo.Param([], initialize={})
    m.cost_variable = pyo.Param([], initialize={})
    m.emission_activity = pyo.Param([], initialize={})
    m.emission_embodied = pyo.Param([], initialize={})
    m.emission_end_of_life = pyo.Param([], initialize={})
    m.retirement_periods = {}
    m.active_capacity_rptv = []
    m.active_activity_rptv = []
    m.loan_lifetime_process = pyo.Param([], initialize={})
    m.loan_annualize = pyo.Param([], initialize={})
    m.is_survival_curve_process = {}
    m.myopic_discounting_year = pyo.Param(initialize=0)
    return m


def main() -> int:
    m = build_model()
    regular_entries, exchange_entries = poll_cost_results(m, p_0=2020, epsilon=1e-5)
    emission_entries, _ = poll_emissions(m, p_0=2020, epsilon=1e-5)

    # Write through TableWriter._insert_cost_results into an in-memory SQLite DB.
    con = sqlite3.connect(":memory:")
    con.execute("PRAGMA foreign_keys = OFF")
    con.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
    con.execute("PRAGMA foreign_keys = OFF")
    writer = object.__new__(TableWriter)
    writer.con = con
    writer.tech_sectors = {"tx": "electric"}
    writer._unit_propagator = None
    writer._table_columns_cache = {}
    writer.output_threshold_cost = 1e-5
    writer.config = SimpleNamespace(scenario="uc_exch", scenario_mode=None)
    writer._insert_cost_results(regular_entries, exchange_entries, emission_entries, iteration=None)

    rows = con.execute(
        "SELECT region, period, tech, d_emiss, emiss FROM output_cost ORDER BY region"
    ).fetchall()
    total_emiss, total_d_emiss = con.execute(
        "SELECT SUM(emiss), SUM(d_emiss) FROM output_cost"
    ).fetchone()
    writer.close()

    expected = 3.0 * 10.0 * 2.0 * 5.0 * 1.0  # 300.0
    print("output_cost rows:", rows)
    print(
        f"Expected startup emission cost: emiss={expected:.2f}, d_emiss={expected:.2f}; "
        f"got SUM(emiss)={total_emiss:.2f}, SUM(d_emiss)={total_d_emiss:.2f} "
        f"({total_emiss / expected:.2f}x)"
    )
    print(
        "exchange_entries EMISS:",
        {k: dict(v) for k, v in exchange_entries.items() if CostType.EMISS in v},
    )
    if abs(total_emiss - expected) > 1e-6 or abs(total_d_emiss - expected) > 1e-6:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
