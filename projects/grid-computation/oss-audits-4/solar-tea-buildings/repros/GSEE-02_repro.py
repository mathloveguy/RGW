"""Standalone reproducer for GSEE-02 (renewables-ninja/gsee).

Pinned HEAD: b2988a12fa5c85195e4fe723dc3eaadf77eee75e
Location: src/gsee/pv.py:160-161
Bug: SingleDiodePanel.panel_relative_efficiency calls efficiency.clip(upper=1.0)
for temperature_correction_method="clip_high_efficiency", crashing with
AttributeError on scalar float inputs (docstring states float or Series).

Run:
    PYTHONPATH=/tmp/rgw_oss_4/solar-tea-buildings/gsee/src \
      /tmp/rgw_oss_4/solar-tea-buildings/venv/bin/python -B \
      projects/grid-computation/oss-audits-4/solar-tea-buildings/repros/GSEE-02_repro.py

Exit code: 1 if buggy (unpatched), 0 if fixed (patched).
"""

import sys

from gsee.pv import SingleDiodePanelCecCsiMedian


def main() -> int:
    panel = SingleDiodePanelCecCsiMedian()
    eff_raw = panel.panel_relative_efficiency(1000.0, -30.0)
    try:
        eff_clip = panel.panel_relative_efficiency(
            1000.0, -30.0, temperature_correction_method="clip_high_efficiency"
        )
        eff_zero = panel.panel_relative_efficiency(
            0.0, 0.0, temperature_correction_method="clip_high_efficiency"
        )
        print(f"raw={eff_raw:.4f}, clipped={eff_clip:.4f} (expected 1.0), zero={eff_zero:.4f} (expected 0.0)")
        return 0 if (eff_raw > 1.0 and eff_clip == 1.0 and eff_zero == 0.0) else 1
    except Exception as exc:
        print(f"raw={eff_raw:.4f}, clipped FAILED: {type(exc).__name__}: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
