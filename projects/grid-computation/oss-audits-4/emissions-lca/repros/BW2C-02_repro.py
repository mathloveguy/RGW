"""Standalone reproducer for BW2C-02 (brightway-lca/brightway2-calc).

Pinned HEAD: 98c9293dd46c357fc21713078a2efa323fe03f94
Location: src/bw2calc/partitioned_lca.py:263-267
Bug: group_name.startswith(sn + "_") misclassifies a stochastic database named
"bg_extra" (group "bg_extra_technosphere_matrix") as static when
static_databases=["bg"], suppressing Monte Carlo sampling on "bg_extra".

Run:
    PYTHONPATH=/tmp/rgw_oss_4/emissions-lca/brightway2-calc/src \
      /tmp/rgw_oss_4/emissions-lca/venv_np2/bin/python -B \
      projects/grid-computation/oss-audits-4/emissions-lca/repros/BW2C-02_repro.py

Exit code: 1 if buggy (unpatched), 0 if fixed (patched).
"""

import sys

import bw_processing as bwp
import numpy as np
from bw2calc.partitioned_lca import PartitionedMonteCarloLCA


def main() -> int:
    dp_bg = bwp.create_datapackage(name="bg")
    dp_bg.metadata["database_dependencies"] = []
    dp_bg.add_persistent_vector(
        matrix="technosphere_matrix",
        name=bwp.clean_datapackage_name("bg technosphere_matrix"),
        indices_array=np.array([(0, 0)], dtype=bwp.INDICES_DTYPE),
        data_array=np.array([1.0]),
    )
    dp_fg = bwp.create_datapackage(name="bg_extra")
    dp_fg.metadata["database_dependencies"] = ["bg"]
    dp_fg.add_persistent_vector(
        matrix="technosphere_matrix",
        name=bwp.clean_datapackage_name("bg_extra technosphere_matrix"),
        indices_array=np.array([(1, 1), (0, 1)], dtype=bwp.INDICES_DTYPE),
        data_array=np.array([1.0, -1.0]),
    )
    pmc = PartitionedMonteCarloLCA(
        demand={1: 1.0}, static_databases=["bg"], data_objs=[dp_bg, dp_fg]
    )
    static_names = [p.metadata["name"] for p in pmc.static_packages]
    stoch_names = [p.metadata["name"] for p in pmc.stochastic_packages]
    print(f"static_packages={static_names} (expected ['bg'])")
    print(f"stochastic_packages={stoch_names} (expected ['bg_extra'])")
    return 0 if (static_names == ["bg"] and stoch_names == ["bg_extra"]) else 1


if __name__ == "__main__":
    sys.exit(main())
