"""Minimal reproducer for calliope-project/calliope CALLIOPE-02.

Pinned commit: d871ceeeed7a724ee26b9b1fd45cac3a7e91c3e2 (0.7.0)

Root cause:
    In src/calliope/math/storage_inter_cluster.yaml:
      1. Lines 102-103 (`balance_storage_inter`): initializes
         `storage_inter_cluster[datestep=0]` to `storage_initial` (dimensionless
         fraction in [0, 1]) instead of `storage_initial * storage_cap` (energy).
      2. Lines 28-29 (`balance_storage` / `balance_supply_with_storage`): still
         adds `storage_initial * storage_cap` to the intra-cluster `storage`
         delta variable at `timesteps=0`, causing the initial energy offset to
         be stamped onto every datestep that reuses cluster 0.

    With `storage_cap=100`, `storage_initial=0.5` (50 kWh), `storage_loss=0`,
    `cyclic_storage=False`, `flow_out_eff=1`, `source_eff=1`, and demand 0 on
    cluster 0 (days 0, 3, 4) and 50 on cluster 1 (days 1, 2):
      - True: supply = 50 kWh, final storage = 0 kWh, sic = [50, 50, 25, 0, 0].
      - Unpatched: sic = [0.5, 50.5, 25.25, 0.0, 50.0] (phantom +50 kWh jump on
        day 4 and +0.5 kWh created on day 0 -> supply drops to 49.5 kWh and final
        battery holds 50.0 kWh from nowhere).

Usage:
    python -B repro_calliope_02_storage_inter_cluster_init.py
    python -B repro_calliope_02_storage_inter_cluster_init.py --verify-fix
"""

from __future__ import annotations

import argparse
import sys

import numpy as np

import calliope


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-fix", action="store_true")
    args = parser.parse_args()

    m = calliope.read_yaml(
        "/tmp/rgw_oss_2/calliope/tests/common/test_model/model.yaml",
        scenario="simple_storage,inter_cluster_storage",
        override_dict={
            "config.init.extra_math": ["storage_inter_cluster"],
            "config.build.backend": "highs",
            "config.solve.solver": "highs",
            "nodes.a.techs.test_storage.storage_initial": 0.5,
            "nodes.a.techs.test_storage.cyclic_storage": False,
            "nodes.a.techs.test_storage.storage_loss": 0.0,
            "nodes.a.techs.test_storage.storage_cap_min": 100,
            "nodes.a.techs.test_storage.storage_cap_max": 100,
            "nodes.a.techs.test_storage.flow_out_eff": 1.0,
            "nodes.a.techs.test_storage.flow_cap_max": 200,
            "nodes.a.techs.test_storage.flow_cap_per_storage_cap_max": 2.0,
            "nodes.b.techs.test_storage.storage_initial": 0.0,
            "nodes.b.techs.test_storage.cyclic_storage": False,
            "nodes.b.techs.test_storage.storage_loss": 0.0,
            "nodes.b.techs.test_storage.storage_cap_min": 0,
            "nodes.b.techs.test_storage.storage_cap_max": 0,
            "nodes.a.techs.test_supply_elec.flow_out_eff": 1.0,
            "nodes.a.techs.test_supply_elec.cost_source_use": {
                "data": 10,
                "index": ["monetary"],
                "dims": ["costs"],
            },
            "nodes.b.techs.test_supply_elec.cost_source_use": {
                "data": 10,
                "index": ["monetary"],
                "dims": ["costs"],
            },
            "techs.test_link_a_b_elec.active": False,
            "techs.test_link_a_b_heat.active": False,
        },
    )
    m.inputs["sink_use_equals"].loc[{"nodes": "a", "techs": "test_demand_elec"}] = [0.0, 50.0]
    m.inputs["sink_use_equals"].loc[{"nodes": "b", "techs": "test_demand_elec"}] = [0.0, 0.0]
    m.build()
    m.solve()

    sic = m.results.storage_inter_cluster.sel(nodes="a", techs="test_storage").values
    s = m.results.storage.sel(nodes="a", techs="test_storage").values
    gen_a = m.results.source_use.sel(nodes="a", techs="test_supply_elec").values
    weighted_gen = float(3.0 * gen_a[0] + 2.0 * gen_a[1])
    print(f"gen_a={gen_a}, weighted_gen={weighted_gen:.4f} (true=50.0)")
    print(f"storage={s}")
    print(f"storage_inter_cluster={sic}")

    if args.verify_fix:
        np.testing.assert_allclose(sic, [50.0, 50.0, 25.0, 0.0, 0.0], atol=1e-6)
        np.testing.assert_allclose(s, [0.0, -25.0], atol=1e-6)
        assert np.isclose(weighted_gen, 50.0, atol=1e-6)
        print("RESULT: FIX VERIFIED")
    else:
        assert np.isclose(sic[0], 0.5, atol=1e-6)
        assert np.isclose(sic[1], 50.5, atol=1e-6)
        assert np.isclose(sic[4], 50.0, atol=1e-6)
        assert np.isclose(weighted_gen, 49.5, atol=1e-6)
        print("RESULT: BUG CONFIRMED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
