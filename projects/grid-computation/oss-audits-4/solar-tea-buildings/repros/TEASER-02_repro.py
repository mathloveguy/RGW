"""Standalone reproducer for TEASER-02 (RWTH-EBC/TEASER).

Pinned HEAD: 92ec587c7cb25837879db52e2cd0cd46763ceaf4
Location: teaser/logic/buildingobjects/buildingphysics/window.py:187-194
Bug: Window.calc_equivalent_res() omits * 1000 (kJ -> J, commented out as
`# *1000`) and * self.area when computing self.c1, understating heat capacity
by 1,000 * area on custom/real glass layers (bundled MaterialTemplates.json
sets density=0, heat_capac=0 for glass, and win.c1 is not read by RC models).

Run:
    PYTHONPATH=/tmp/rgw_oss_4/solar-tea-buildings/TEASER \
      /tmp/rgw_oss_4/solar-tea-buildings/venv/bin/python -B \
      projects/grid-computation/oss-audits-4/solar-tea-buildings/repros/TEASER-02_repro.py

Exit code: 1 if buggy (unpatched), 0 if fixed (patched).
"""

import sys

from teaser.logic.buildingobjects.buildingphysics.layer import Layer
from teaser.logic.buildingobjects.buildingphysics.material import Material
from teaser.logic.buildingobjects.buildingphysics.window import Window


def main() -> int:
    win = Window()
    win.area = 4.0
    layer = Layer(parent=win)
    layer.thickness = 0.01
    mat = Material(parent=layer)
    mat.density = 2500.0
    mat.heat_capac = 0.84  # kJ/(kg*K), matching Wall.calc_equivalent_res
    mat.thermal_conduc = 1.0
    win.calc_equivalent_res()
    expected = 0.84 * 1000.0 * 2500.0 * 0.01 * 4.0
    print(f"win.c1={win.c1:.4f} J/K (expected {expected:.1f} J/K, factor={expected / win.c1:.1f}x low)")
    return 0 if abs(win.c1 - expected) < 1e-6 else 1


if __name__ == "__main__":
    sys.exit(main())
