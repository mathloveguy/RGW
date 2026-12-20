"""Standalone reproducer for OSCM-01.

ScmUnitRegistry._add_metric_conversions_from_df skips NaN values for gas
mixtures (if math.isnan(val): continue) but not for individual species in
metric_conversion.items(). Built-in globalwarmingpotentials columns contain
268 NaN cells, causing 236 species-metric conversions (e.g. CFC13 under
SARGWP100, CH2Br2 under AR6GWP100) to silently return NaN instead of raising
DimensionalityError.

Exits 1 on unpatched HEAD, 0 when fixed.
"""

from __future__ import annotations

import math
import sys

import pint

from openscm_units import ScmUnitRegistry
from openscm_units._unit_registry import _load_globalwarmingpotentials_frame


def main() -> int:
    df = _load_globalwarmingpotentials_frame()
    ureg = ScmUnitRegistry()
    ureg.add_standards()

    nan_conversions: list[tuple[str, str]] = []
    for metric in df.columns:
        nan_species = df[metric][df[metric].isna()].index.tolist()
        with ureg.context(metric):
            for species in nan_species:
                try:
                    q = (1.0 * ureg(f"Mt {species} / yr")).to("Mt CO2 / yr")
                except (pint.DimensionalityError, pint.UndefinedUnitError):
                    continue
                if math.isnan(float(q.magnitude)):
                    nan_conversions.append((metric, species))

    print(
        f"Total NaN cells in globalwarmingpotentials: {int(df.isna().sum().sum())}; "
        f"silent NaN conversions: {len(nan_conversions)}"
    )
    if nan_conversions:
        print("Sample silent NaN conversions:", nan_conversions[:10])
        with ureg.context("SARGWP100"):
            print("  SARGWP100 1 Mt CFC13/yr ->", (1 * ureg("Mt CFC13 / yr")).to("Mt CO2 / yr"))
        with ureg.context("AR6GWP100"):
            print("  AR6GWP100 1 Mt CH2Br2/yr ->", (1 * ureg("Mt CH2Br2 / yr")).to("Mt CO2 / yr"))
        return 1
    print("OK: zero silent NaN GWP conversions.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
