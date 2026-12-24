# Mixed export and import on published cable matrices

**When one phase may export while others import, the safe power per phase falls to about half.** On eight four-core cable cases the limit is 45–48% below the all-export limit and 43–47% below the all-import limit.

**Averaging the cable matrix is still unsafe, but its error is smaller here:** 2–20% too generous, against 7–34% when all phases go the same way. For three cores inside a concentric neutral, averaging costs nothing.

The worst case is always one core exporting and two importing. In seven of the eight four-core cases the exporter is core b, the one opposite the neutral. In the plain 95 mm² cable it is a core next to the neutral.

**Model.** As in [CABLE_MATRICES](CABLE_MATRICES.md): one cable segment, 230 V source, 1 V imbalance limit, power without a reactive part. Limits are power times length, so they hold for any length. Each phase may now take any power between importing and exporting the limit.

| Cable | Export only | Import only | Either way | Exporting core | Averaged matrix, either way | Too generous |
|---|---:|---:|---:|---|---:|---:|
| Al 4×150, measured | 2.617 | 2.505 | 1.369 | b | 1.454 | 6.3% |
| Four-core 95 | 1.939 | 1.851 | 1.000 | a | 1.042 | 4.2% |
| Four-core 185 | 3.313 | 3.156 | 1.719 | b | 1.896 | 10.3% |
| Four-core 300 | 4.214 | 4.066 | 2.297 | b | 2.756 | 20.0% |
| BS 5467 4×95 Cu | 2.838 | 2.723 | 1.480 | b | 1.619 | 9.4% |
| Four-core 95, bonded | 1.975 | 1.907 | 1.020 | b | 1.045 | 2.4% |
| Four-core 185, bonded | 3.398 | 3.268 | 1.765 | b | 1.898 | 7.5% |
| Four-core 300, bonded | 4.360 | 4.220 | 2.376 | b | 2.755 | 16.0% |
| Three-core 95 | 2.163 | 2.032 | 1.047 | any | 1.047 | 0.0% |
| Three-core 185 | 3.985 | 3.755 | 1.933 | any | 1.933 | 0.0% |
| Three-core 300 | 5.939 | 5.516 | 2.858 | any | 2.858 | 0.0% |

Limits in kW·km per phase, cores a, b, c, neutral in ring order. "Bonded": neutral joined to the outer conductor.

## Checks

- All 44 published limits are reproduced within 0.0006 kW·km.
- A second power flow with explicit conductors gives 1.0000 V at each limit.
- None of 1.98 million random points inside the range exceeded 1 V.
- Reversing the phase sequence changes the limit by at most 0.6%. In the plain 95 mm² cable, core c then replaces core a.

## Limits

- This is numerical evidence, not a proof.
- The worst core is a close call in the smaller cables: another core is only 0.8–1.2% behind in the 95 mm² cases and the measured cable.
- One import with two exports is nearly as bad, within 2%.
- Most matrices are computed, not measured. Rounding in the BS 5467 table moves 9.4% to between 9.0% and 9.8%.
- One segment with no other load. These are not hosting capacities.

AI check without independent review. **Second check, 25 December 2026:** another AI session wrote its own Newton solver and formed the phase matrix itself. For the three plain four-core cables it gave the same limits (1.000, 1.719 and 2.297), the same worst patterns and the same errors (4.2%, 10.3% and 20.0%). It did not repeat the bonded, measured, BS 5467 or three-core rows.

**Next step:** certify the four-core 185 and 300 mm² rows with the interval arithmetic in [geis_limits.py](geis_limits.py), after checking that its corner argument covers mixed directions.

Run `OMP_NUM_THREADS=1 python3 projects/grid-envelopes/cable_mixed.py` (needs numpy, about 12 seconds).
