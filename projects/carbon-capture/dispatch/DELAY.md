# Smoothing the first gas out of a bed

[Tracer calculation](MIXING.md) · [Matched costs](package.csv) · [Ideal delays](delay.csv) · [Hybrid designs](hybrid.csv)

**Four to six splits ahead of two mixed vessels can reduce the required gas volume.** These devices smooth the impurity concentration. They leave the gas flow pulse and the corresponding compressor charge in place.

Take the eight-bed `shift` cycle with a 0.1% feed reserve per kg, continuous heat allocation, 110 ppmv product water and $500 per kW of cooling capacity for the 7,446 coolest Alpena hours of 2024. The subtotal before blending is $5.4644/t. As a separate purity stress, allow all inerts through and require downstream CO₂ retention of at least 99% at each instant. This is an additional assumption. Net yield is calculated separately with the timed membrane model. Continuous dryer retention, control response and joint closure of both membranes need evidence.

| Device and sizing method | Branch volume, m³ | Mixed gas, m³ | Subtotal with shell proxies, $/t |
|---|---:|---:|---:|
| Two stirred stages, harmonic bound | 0 | 325.63 | 5.7013 |
| Two stirred stages, exact impulse maximum | 0 | 230.42 | 5.6473 |
| Four exact splits and two stirred stages, exact maximum | 31.74 | 14.40 | 5.5297 |
| Four splits, ±0.25 percentage points, ±1% delay, harmonic bound | 32.22 | 50.94 | 5.5643 |
| Six splits, same errors, harmonic bound | 33.83 | 37.48 | 5.5542 |
| Six splits, ±1 percentage point, ±3% delay, harmonic bound | 35.01 | 65.90 | 5.5782 |

Charge $0.00325/t extra compression work for a further assumed 0.25 bar drop with unchanged dryer performance. Check the 1 bar allowance including the product valve. Price two mixed shells at the [reference vessel curve](../pressure/VESSEL.md). Use a third equivalent shell for **only the extra branch volume**. This compares piping budgets. At three times that allowance the six-split, 1% delay-error case gives $5.6282/t. Common runs, fittings, isolation, mixing power, startup, leakage and controls have no separate quotes. The first two rows protect against any nonnegative periodic pulse of the given mean. [The separate two-tank calculation](MIXING.md) uses a specific waveform and a different dose and retention convention.

## Common clock and inventory

Use cumulative CO₂ moles through the header as the clock. One unit is the gas from one module per stagger interval. A fixed split and ideal plug flow at constant density give a constant displacement on this clock even when flow varies with time. Assume all branches are wet at 66 bar and 145 °C, with dilute inerts leaving the carrier unchanged, periodic operation and equal instantaneous inlet and outlet flows. Common transit volume produces a harmless phase shift.

Let I be the cold inert inventory per kg active, H the hot CO₂ void inventory and V the CO₂ delivered before drying. Under [ideal hot mixing](MIXING.md) the mean gross inert/CO₂ ratio is μ = I(1−exp(−V/H))/V. The 500 ppmv combined specification with water w ppmv and retention η allows a gross ratio B = η (500−w)/999500. If μ ≥ B, smoothing cannot give a positive margin. Adsorbed impurities and displacement still require measurements.

## A bound independent of arrival shape

Split the stream, delay one branch relative to the other, recombine and repeat. Stage j has nominal differential displacement 1/2ʲ periods. Allow the delayed fraction to differ from 1/2 by at most ε and the relative displacement by at most δ. Errors can differ across stages but stay constant on the throughput clock. The additional volume in slot units is at most (1/2+ε)(1+δ)(1−2⁻ᵏ) for k stages.

The squared magnitude of harmonic n through a split with fraction f and delay a is 1−4f(1−f)sin²(πna). Write t = n/2ʲ. The smallest distance of na from an integer is max(0, dist(t,ℤ)−δt). Substituting this distance and f = 1/2+ε gives an upper bound. Multiply the magnitude bounds over all stages to get Aₙ.

Follow the branches with two equal stirred receivers, each holding h slot units. The magnitude of the pair's response is 1/[1+(2πnh)²]. Every Fourier coefficient of any nonnegative periodic inlet ratio of mean μ has magnitude at most μ. The receiver response is absolutely summable. Even an arbitrarily narrow pulse therefore has peak at most

    μ [1 + 2 Σₙ₌₁ᴺ Aₙ / (1+(2πnh)²) + 2 / ((2πh)² N)].

The last term follows by integrating 1/x² from N to infinity. [The calculation](hybrid.py) uses 4,096 modes and bisects h to fit B. This is sufficient for static errors. The example allows a 1.437% ripple above the mean ratio. Loss of periodicity, changing splits or a larger I can invalidate it.

### Exact check for equal splits

With no errors the output before the receivers is an average over 2ᵏ equally spaced phases by binary expansion. The worst input of given mean concentrates at a maximum of the positive periodic impulse response. Set a = 1/(2ᵏh) and let u be time since the last impulse divided by h. Summing the repeated double-exponential kernel gives

    output/μ = a exp(−u) [u + a/(exp(a)−1)] / [1−exp(−a)].

Its maximum occurs at u = 1−a/(exp(a)−1). At fixed allowed peak each extra exact split halves the mixed inventory. The `exact` columns use this formula. All other estimates use the more conservative series bound. A separate AI derivation checked both approaches.

## Limit without receivers

In the hot tracer model the ratio is a weighted average of I/H times decaying exponentials. Between starts and stops, the weights are proportional to bed CO₂ rates. Their logarithmic slopes lie between −1/τ and 0, where τ is the hot time constant. Differentiating the average gives a nonpositive concentration term plus a covariance of concentrations and log slopes. By Cauchy–Schwarz and the variance bound for a bounded variable, the covariance is at most (I/H)/(4τ). At first delivery the upward jump is at most I/H. When the oldest bed stops, it has at most 1/d of total flow for d hot slots since every other rate is at least as large. For d ≥ 2 and fill shorter than one slot s, the positive variation in a period is bounded by J = (I/H)[1+1/d+s/(4τ)].

An equal grid of N phases differs from uniform measure by at most 1/N on any circular interval. Moving each phase by at most e periods increases this to at most 1/N + 2e. Integration against the signed measure gives an error at most J(1/N + 2e) since the positive and negative variations each have mass at most J. This needs equal weights. [The ideal design](delay.py) uses 13 stages, 33.85 m³ additional holdup and a smallest increment of 4.13 L. Its sufficient position tolerance corresponds to just 0.62 ms at mean flow.

Measure a tracer pulse through one physical splitter across the full flow range. Check both residence-time distributions in cumulative throughput coordinates, the split and every pressure loss before extrapolating the cascade. These calculations do not establish an operating device.
