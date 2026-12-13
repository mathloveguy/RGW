# One fixed-voltage headroom diagnostic

All nine predeclared official PYPOWER checks pass their numerical gate after changing exactly one fixed control:

**Bus92, generator row42: VG1.04891388127078→1.04841388127078 pu**, an exact reduction of **1/2000 pu = 0.0005 pu**.

Every other numeric PG/VG control is unchanged. The simple repaired physical source is unchanged: outage7, Q76max33 MVAr, RATE_A20=205.8 MVA and RATE_A21=163.4 MVA; all other source data and limits remain original. No optimizer runs, capability increase, extra tuning or sign search occurred.

| Added source output (MW) | Nominal Q92 (MVAr) | Frozen adverse corner Q92 (MVAr) | Opposite corner Q92 (MVAr) |
| ---: | ---: | ---: | ---: |
| 0 | 6.3346147071 | 6.4409869872 | 6.2282748440 |
| 10 | 6.3423786558 | 6.4487545509 | 6.2360351791 |
| 20 | 6.3501642866 | 6.4565437893 | 6.2438172037 |

The smallest Q92 upper margin is approximately **2.54345621 MVAr**. Across all nine samples, the smallest generator-Q margin is approximately **0.05015578 MVAr**, smallest branch thermal margin **0.89866846 MVA**, smallest voltage margin **0.00059995254 pu**, and smallest angle margin **13.53786330 degrees**. The smallest generator-P margin is zero because original fixed-zero P equalities are retained. The largest full nodal residual is below **7.76e-11 MVA**. All individual P/Q, voltage, both-end thermal and angle margins are recorded in the nine per-case JSON files; solved complex voltages and branch powers are retained in companion NPZ files.

## Exact input and numerical protocol

`PLAN.json` was saved before any of the nine power-flow calls. It predeclares output0/10/20 MW, the nominal demand vector, all99 frozen adverse signs, and their exact opposite. At each bus, original Pd and Qd share the exact multiplier1+sigma*delta_i; the separate zero-Q bus78 source is not scaled. The positive and negative patterns are copied from the prior frozen point packet. No new derivative-based selection is performed.

The literal source bytes remain SHA256 `fc7c31bedefed1ffb62e0ab1bb09e6ba488f4e4daa0147784e4e5155af1c5e42`. The candidate control file is SHA256 `9ac22fa900aba35d689112d726bf5562143974620210ddaf01d9be7ebdc027a6`. The preparer verifies that the only numeric control difference is the exact bus92 voltage decrement. Each diagnostic records exact rational demand values before conversion to the floating official model.

PYPOWER `runpf` uses fixed PV types, `ENFORCE_Q_LIMS=False`, tolerance1e-11 and at most30 Newton iterations. Q limits are measured, not enforced by changing the controller model. Each of the three demand variants uses the same frozen old predictor hint at its output. Full nodal residuals and direct local Q92 recovery are checked against official admittance stamps, including the actual local reactive load.

## What this result supports

The prescribed control change addresses the concrete sampled Q92 failure without any new physical limit enlargement. The resulting control file is a reasonable untrusted candidate for the separate full independent-demand proof attempt.

Nine numerical samples do **not** prove the100-parameter cube, exact feasibility, a continuous selected branch, operational security or robustness to every independent demand vector. Other generator-Q margins remain much smaller than the new Q92 margin and may become a sufficient-certificate bottleneck. The existing common-demand and adverse-point packets are unchanged; this is a separate new policy diagnostic.
