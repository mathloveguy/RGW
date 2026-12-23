# R2 · A passed corner can violate the 1 V limit

On PowerOptLab’s unchanged [three-phase example](https://github.com/frederikgeth/PowerOptLab.jl/blob/4dc76ca9eb72edafc4afdbf51f582837c34097bd/scripts/cases/doe_range_benchmark.jl#L12-L74), the default verifier passed a supplied **1,800 W per phase** export box. Six of the eight corners require about **1.029650 V** of negative sequence. The allocation routine returned **1,747.500007 W** per phase, within 8 µW of the [analytic 1,747.5 W limit](https://github.com/frederikgeth/PowerOptLab.jl/blob/4dc76ca9eb72edafc4afdbf51f582837c34097bd/docs/src/tutorials/doe_analytic_reference.md#L58-L75).

## Unmodified fixture

Call `verify_operating_envelope` with three equal capacities and `utilizations=:corners`. Both the joint solve and built-in individual replays passed at 1,800 W with defaults. The maximum reported primal violation was $5.18\times10^{-5}$ in model units.

| Capacity per phase | Settings | Passed | Candidate violations | Physically over 1 V |
|---|---|---:|---:|---:|
| 1,747 W | Defaults, tighter constraint tolerance or SI, each | 8 | 0 | 0 |
| 1,800 W | Defaults | 8 | 0 | 6 |
| 1,800 W | Only `constr_viol_tol=1e-11` | 2 | 6 | 6 |
| 1,800 W | Only `per_unit=false` | 2 | 6 | 6 |

**Independent calculation.** Both neutrals are grounded. Each phase is resistive and injects real power $P$. The 200 V floor selects the aligned root $v=(230+\sqrt{230^2+1.6P})/2$. With exact 120° spacing every corner with one or two active phases gives $N=(v-230)/3$. This is 1.029649842 V at 1,800 W. Each source angle differs from its ideal value by less than $7\times10^{-12}$ rad. The two rounded angles perturb $N$ by less than $2\times260\times7\times10^{-12}/3$ V. This also separates 1,747 and 1,748 W from the threshold.

For a C-only export of 1,800 W the returned voltages gave $N=1.000000004$ V. Reconstructing the currents from the voltage drops, $I=(V_{\rm phase}-V_{\rm source})/0.4$, gave a maximum error of **51.16 VA** in $V_{\rm phase}\overline I$ relative to the requested dispatch. At **1,748 W** the single C-only test also passed. Its power error was 0.487 VA and its physical $N$ was 1.000282484 V. The package counted **zero** primal violations above $10^{-6}$ there.

The [status test](https://github.com/frederikgeth/PowerOptLab.jl/blob/4dc76ca9eb72edafc4afdbf51f582837c34097bd/src/contracts.jl#L24-L37) accepts a feasible primal point with a local solve. The [residual report](https://github.com/frederikgeth/PowerOptLab.jl/blob/4dc76ca9eb72edafc4afdbf51f582837c34097bd/src/problems/operating_envelope.jl#L3826-L3845) records a separate diagnostic. The [default base](https://github.com/frederikgeth/PowerOptLab.jl/blob/4dc76ca9eb72edafc4afdbf51f582837c34097bd/src/problems/operating_envelope.jl#L4370-L4400) is 1 MVA. [Ipopt distinguishes](https://coin-or.github.io/Ipopt/OPTIONS.html#OPT_constr_viol_tol) the overall convergence tolerance from absolute constraint violation in the submitted model. A small model residual can matter in physical units. The explicit root decides compliance here. A local infeasibility status alone cannot.

## Signed circuit

The [R1 adaptation](COMPARISON.md) adds demand $L$ and an export port rated $2L$ on each phase, uses 200–260 V limits relative to neutral and keeps the source grounded. First omit the sequence constraint. Measure $N$ directly on the returned phasors. These runs used a 10 kVA base, both tolerances at $10^{-13}$ and no bound relaxation.

| Dispatch (W) | Receiving neutral | Negative sequence (V) |
|---|---|---:|
| −860, −860, +860 | Grounded | 0.997185802846 |
| −860, −860, +860 | Free | 1.003997499617 |
| −850, −850, +850 | Free | 0.992239276711 |
| Same with 0.38, 0.40, 0.42 Ω phases | Free | 1.003695731682 |
| −1300, −1300, +1300 | Free | 1.523470214665 |

At ±856.60045 W with one export and a free neutral, using Julia’s $2\pi/3$ gives 0.999999999718 V for each rotation. The fixture’s decimal radians give **1.000000000615 V** on A and **0.999999999269 V** on B or C. Open-circuit imbalance rises from below 0.1 pV to 904 pV. This agrees with the [rational angle check](COMPARISON.md#r2--a-rounded-source-changes-the-verdict). The [DSS replay](DSS.md) has a different angle conversion.

Restore the 1 V constraint at −860, −860, +860 W with a free neutral. The default verifier passes with a 6.83 VA power mismatch and a 0.0120 V residual in the neutral equation. Changing only the base to 10 kVA or only `tol` to $10^{-11}$ still passes. Changing only `constr_viol_tol` to $10^{-11}$ or switching to SI gives a candidate violation.

## Reproduce

Use Julia 1.13.5, [the saved project](julia/Project.toml) and [manifest](julia/Manifest.toml). The [runner](julia/replay.jl) compares signed phasor solutions without the sequence constraint to a separate calculation. [Stored results](julia/results.csv) include all 77 contexts. Read ABC as a three-character utilization code. In signed runs, 0 means import and 1 means export. Empty measurement cells indicate no returned phasors. Joint residual diagnostics can repeat across corners.

Start at the repository root. Use a temporary directory and network access for dependencies.

~~~sh
set -e
work=$(mktemp -d)
cp -R projects/grid-envelopes/julia "$work/run"
cd "$work"
mkdir pol bm
curl -fL https://codeload.github.com/frederikgeth/PowerOptLab.jl/tar.gz/4dc76ca9eb72edafc4afdbf51f582837c34097bd -o pol.tar.gz
curl -fL https://codeload.github.com/frederikgeth/BMOPFTools.jl/tar.gz/d621aad06337355e0d216eb4fc52cef593d7503c -o bm.tar.gz
echo "5c6f6549acd3bd3ab0e4deeb4d0bee71f06ccd425b9ff5f68dbed71ffc281392  pol.tar.gz" | shasum -a 256 -c -
echo "56f6009a24cc830855e2f671280b1e2aa1eb599a36b0504faa25a7dc104aa521  bm.tar.gz" | shasum -a 256 -c -
tar -xzf pol.tar.gz -C pol --strip-components=1
tar -xzf bm.tar.gz -C bm --strip-components=1
julia --startup-file=no --project=run -e 'using Pkg; Pkg.instantiate()'
julia --startup-file=no --project=run run/replay.jl observed.csv
~~~

The local test used Apple Silicon, JuMP 1.33.0 and Ipopt.jl 1.17.3. Numerical statuses can vary with solver builds. These are AI checks of synthetic operating points. They establish no field impact, upstream adoption or independent engineering review.
