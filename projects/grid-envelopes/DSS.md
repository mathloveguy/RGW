# R2 · Can phase rotation change a solver verdict?

**Yes, even with the nominal degree inputs 0, −120, +120.** In DSS C-API 0.14.5, moving the sole export from phase C to A changes a pass into a failure at 856.60045 W per phase. The discrepancy is about 22 nanovolts. Both the grounding test at 860 W and the unequal-resistance test at 850 W are stable.

| Powers A, B, C in W | Receiving neutral | Native N in V | Compensated N in V |
|---|---|---:|---:|
| −860, −860, +860 | Grounded | 0.997185795414 | 0.997185802846 |
| −860, −860, +860 | Free | 1.003997492185 | 1.003997499618 |
| −850, −850, +850 | Free | 0.992239269278 | 0.992239276711 |
| Same, phases 0.38, 0.40, 0.42 Ω | Free | 1.003695724530 | 1.003695731682 |
| −1300, −1300, +1300 | Free | 1.523470207258 | 1.523470214665 |
| +L, −L, −L | Free | **1.000000014583** | 0.999999999718 |
| −L, +L, −L | Free | 0.999999992285 | 0.999999999718 |
| −L, −L, +L | Free | 0.999999992285 | 0.999999999718 |

$L=856.60045$ W. We tested eight individual operating points using [DSS-Extensions](https://dss-extensions.org/). This is separate from the [PowerOptLab source review](COMPARISON.md). Only the [R1](THEOREM.md) and [R5](UNEQUAL.md) proofs address continuous ranges here.

## Isolate the difference at zero load

The pinned [source element](https://github.com/dss-extensions/dss_capi/blob/87d85c2622c8281b92255335bc7c09b11191b21d/src/PCElements/VSource.pas#L1009-L1017) adds 360° to each angle $a$. Its [phasor conversion](https://github.com/dss-extensions/dss_capi/blob/87d85c2622c8281b92255335bc7c09b11191b21d/src/Shared/DSSUcomplex.pas#L115-L124) uses $(360+a)/D$ radians with $D=57.29577951$. Each open-circuit voltage agrees with this formula within $10^{-10}$ V. The measured negative sequence at zero load is 14.96 nV. A common rotation leaves its magnitude invariant, so the relative spacing $120/D$ is what matters.

As a control, feed $(360+a)\pi D/180-360$ degrees into this revision. Open-circuit imbalance falls below $5\times10^{-14}$ V. The compensated sequence magnitudes agree with [neutral.py](neutral.py) to within $10^{-11}$ V. The [rational check](angle_check.py) independently puts the native conversion's ideal arithmetic at +14,582 to +14,583 pV relative to 1 V for the phase A export. The [exact 120° result](COMPARISON.md#r2--a-rounded-source-changes-the-verdict) lies 282–283 pV below. Compensation is a diagnostic for this revision only. Never assume that testing just one phase rotation covers the others without verifying the source symmetry.

## Reproduce

In a temporary Python environment at the repository root run

~~~sh
python3 -m pip install dss-python==0.15.7 dss-python-backend==0.14.5
python3 projects/grid-envelopes/dss_replay.py
python3 projects/grid-envelopes/angle_check.py
~~~

[The replay](dss_replay.py) prints the engine revision, neutral-to-ground voltage, phase-to-neutral phasors and residuals. Three single-phase [sources](https://dss-extensions.org/dss-format/Vsource.html) include the phase resistances (default 0.40 Ω, zero reactance). [Constant-power loads](https://dss-extensions.org/dss-format/Load.html) take −P with zero reactive power. Their second terminals use [node 0](https://opendss.epri.com/NeutralRules.html) or a shared fourth node with a [0.40 Ω return](https://dss-extensions.org/dss-format/Reactor.html). Controls are disabled. All phase magnitudes stayed within 200–260 V and the constant-power band.

We recomputed phase currents from conductor drops using the open-circuit voltages. Maximum complex power error was below $6\times10^{-11}$ VA and free-neutral mismatch below $2\times10^{-13}$ A. These numerical checks on a synthetic circuit do not imply a field effect or independent engineering review.
