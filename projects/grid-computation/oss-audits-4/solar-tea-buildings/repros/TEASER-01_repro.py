"""Standalone reproducer for TEASER-01 (RWTH-EBC/TEASER).

Pinned HEAD: 92ec587c7cb25837879db52e2cd0cd46763ceaf4
Location: teaser/logic/buildingobjects/building.py:427-436
Bug: Building.calc_building_parameter() resets area_rt and area_gf to 0, but
never resets sum_heat_load to 0 (PR #522 only reset it in retrofit_building()).
Because add_residential() calls calc_building_parameter() during construction,
the first user call doubles sum_heat_load (2.00x); the second triples it (3.00x).

Run:
    PYTHONPATH=/tmp/rgw_oss_4/solar-tea-buildings/TEASER \
      /tmp/rgw_oss_4/solar-tea-buildings/venv/bin/python -B \
      projects/grid-computation/oss-audits-4/solar-tea-buildings/repros/TEASER-01_repro.py

Exit code: 1 if buggy (unpatched), 0 if fixed (patched).
"""

import sys

from teaser.project import Project


def main() -> int:
    prj = Project()
    prj.add_residential(
        construction_data="iwu_heavy",
        geometry_data="iwu_single_family_dwelling",
        name="HeatLoadResetRepro",
        year_of_construction=1990,
        number_of_floors=2,
        height_of_floors=2.5,
        net_leased_area=150,
    )
    b = prj.buildings[0]
    true_load = sum(z.model_attr.heat_load for z in b.thermal_zones)
    h0 = b.sum_heat_load
    b.calc_building_parameter()
    h1 = b.sum_heat_load
    b.calc_building_parameter()
    h2 = b.sum_heat_load
    print(f"true zone sum={true_load:.2f} W")
    print(f"after add_residential: {h0:.2f} W ({h0 / true_load:.2f}x)")
    print(f"after 1st calc_building_parameter: {h1:.2f} W ({h1 / true_load:.2f}x)")
    print(f"after 2nd calc_building_parameter: {h2:.2f} W ({h2 / true_load:.2f}x)")
    ok = abs(h1 - true_load) < 1e-6 and abs(h2 - true_load) < 1e-6
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
