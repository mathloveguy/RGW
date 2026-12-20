"""Standalone reproducer for BLAST-01 (NatLabRockies/BLAST-Lite).

In BatteryDegradationModel.simulate_battery_life() (degradation_model.py:325-327),
soc[prior_breakpoint:breakpoint + 1] = soc_ overwrites soc[breakpoint] before
computing soc_[-1] - soc[breakpoint], so the continuity shift added to
soc[breakpoint + 1:] is always 0.0 when is_conserve_energy_throughput=True.
"""
import numpy as np
from blast.models import Lfp_Gr_250AhPrismatic
from blast.utils.functions import rescale_soc


def main():
    # Minimal 5-sample trace with breakpoint at index 2 and q=0.80:
    orig_soc = np.array([0.5, 0.8, 0.6, 0.7, 0.5])
    bp = 2
    q = 0.80
    soc_ = rescale_soc(orig_soc[: bp + 1], 1.0 / q)
    intended_shift = float(soc_[-1] - orig_soc[bp])
    intended_next_start = float(orig_soc[bp + 1] + intended_shift)

    # Capture the exact soc arrays passed to update_battery_state()
    seen_segments = []
    cell = Lfp_Gr_250AhPrismatic()
    cell.outputs["q"] = np.array([q])
    orig_update = cell.update_battery_state

    def spy_update(t_secs, soc_seg, T_c):
        seen_segments.append(soc_seg.copy())
        return orig_update(t_secs, soc_seg, T_c)

    cell.update_battery_state = spy_update
    t = np.arange(len(orig_soc), dtype=float) * 3600.0
    T = np.full(len(orig_soc), 25.0)
    # Trigger breakpoint at index 2 via EFC > 0.3 using _find_breakpoints override
    cell._find_breakpoints = lambda *a, **kw: [bp, len(orig_soc) - 1]
    cell.simulate_battery_life(
        {"Time_s": t, "SOC": orig_soc, "Temperature_C": T},
        is_conserve_energy_throughput=True,
    )
    seg0_end = float(seen_segments[0][-1])
    seg1_start = float(seen_segments[1][0])
    # seg1 is itself rescaled by 1/q_new, so check shift relative to unscaled step:
    actual_shift = float(seg1_start - orig_soc[bp + 1])
    print(f"seg0_end={seg0_end:.6f} (orig_soc[bp]={orig_soc[bp]:.6f})")
    print(f"intended_shift={intended_shift:.6f}, seg1_start={seg1_start:.6f} (expected {intended_next_start:.6f})")
    print(f"actual_shift={actual_shift:.6f}")
    assert np.isclose(seg1_start, intended_next_start, atol=1e-6), (
        f"Breakpoint continuity shift dropped: seg1_start={seg1_start:.6f} != {intended_next_start:.6f}"
    )


if __name__ == "__main__":
    main()
