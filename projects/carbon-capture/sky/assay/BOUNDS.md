# A third measurement from two reported uptake times

[Experimental context](COF.md) · [Exact formulas evaluated numerically](response.py) · [Bounds](response.csv)

**Include measurements around 35 minutes and 120 minutes.** At 400 ppm and 50% RH the [reported COF-999 transient, Figure 3f](https://yaghi.berkeley.edu/pdfPublications/24CO2COF.pdf#page=4) reached half uptake at 18.8 minutes and 80% at 61.7 minutes. Under the mixture model below those two constraints allow **64.75–68.67%** uptake at 35.16 minutes. A single exponential fitted only to the half-time predicts 72.65%. A second, later measurement probes slow material, for which the uncertainty grows again.

This is an analytic constraint on a proposed class of response curves, calculated from two rounded literature summaries. It does not reconstruct the raw curve. The authors' full curve and apparatus measurements contain more information. Use these times to compare a new shaped specimen under equivalent conditions. No transfer to 80% RH or hot regeneration is assumed.

## Model and sharp bounds

Assume constant temperature and inlet activity, normalized ultimate uptake 1, no induction delay and a nonnegative weighted sum or mixture of independent first-order uptakes with rates K. The residual fraction is E[exp(−Kt)]. Heterogeneous sites can give this form. Transport, temperature drift, cooperative uptake, thresholds and inaccurate final loading can violate it. Treat the reported fractions as exact for the first calculation.

Let T = 18.8 min, a = 61.7/T and X = exp(−KT). Then 0 ≤ X ≤ 1, E[X] = m = 0.50 and E[Xᵃ] = n = 0.20. For t > 0 put p = t/T. The desired normalized uptake is 1 − E[Xᵖ]. Necessarily mᵃ ≤ n ≤ m. Strict inequalities hold here.

Define two moment-matched distributions.

* The first has weight w = m/u on u = (n/m) raised to 1/(a−1), with the remaining mass at 0. Here u = 0.669285 and w = 0.747065.
* The second has weight b = (1−m)/(1−v) on v, with remaining mass at 1. Choose v by (1−vᵃ)/(1−v) = (1−n)/(1−m). The increasing secant slope of xᵃ gives a unique solution in (0,m). Here v = 0.407957 and b = 0.844534.

The sharp uptake interval has endpoints **1 − w uᵖ** and **b(1 − vᵖ)**, ordered by size. Point masses at 0 and 1 correspond to infinite and zero rate respectively. For strictly positive finite rates these extrema are limits at each fixed positive time. Moving the endpoint slightly into (0,1) and adjusting the other node and weight preserves both moments by continuity and strict convexity. Never interpret the limiting zero-rate mass as a measured inert fraction.

### Proof

Weight the distribution by X/m and set Y = X raised to (a−1) under that probability measure. Then E[Y] = n/m and E[Xᵖ]/m equals the weighted mean of Y raised to (p−1)/(a−1). Jensen's inequality bounds the latter by the value at n/m, with direction determined by the exponent. This bound is attained by the first distribution, since the endpoint mass at zero has zero tilted weight.

For the second bound choose A, B, C so that f(x) = xᵖ − A − Bx − Cxᵃ has a double zero at v and a simple zero at 1. The tangent gap of xᵃ at v evaluated at 1 is strictly positive, so the system is nonsingular. Unless p = 1 or a, the second derivative has at most one positive zero. Rolle's theorem therefore excludes any additional zero in (0,1), or an odd multiplicity at v. Hence f has constant sign on the whole interval by continuity. Taking expectations gives a one-sided bound with equality for the second distribution. The first distribution has a strictly signed gap at u > v and the second has a strict Jensen gap. Thus the two bounds are opposite and exact. At p = 1 or a the observed moment already fixes uptake.

For the illustrative sensitivity in the final columns, allow both uptake fractions to shift independently by ±0.02 without timing error. All four vertices have mᵃ < n < m, and so does the rectangle. The first moment-bound expression w uᵖ is proportional to powers of m and n with signs of exponents a−p and p−1. For the second, the derivatives of its residual expectation with respect to m and n are B and C. This follows by differentiating the matched expectation, using tangency at v and equality at the fixed endpoint. C is the ratio of the tangent gaps of xᵖ and xᵃ at 1, so has the sign of p−1. B has the sign of

    p v^(p−1) (1−vᵃ) − a v^(a−1) (1−vᵖ).

The function z / (exp(z log(1/v)) − 1) decreases for positive z. Hence B has the sign of a−p. Both endpoint expressions are monotone in each coordinate over the allowed rectangle. Enumerating the four corners suffices. This interval is a sensitivity choice, not a confidence interval from the experiment.

## Measurement design

Between T and aT, the second uptake exceeds the first. Their difference vanishes at the two measured times. Its only stationary point in between is

    t* = T log[b log(v)/(w log(u))] / log(u/v) = 35.16 min.

This maximizes the pointwise separation of the extremal curves within that interval with equal absolute measurement error. It is not optimal for every identification or noise criterion. Record a complete trace and designate these readings for model assessment.

| Time | Two moments fixed | Both fractions allowed ±2 points | Single half-time estimate |
|---|---:|---:|---:|
| 5 min | 17.92–32.86% | 16.58–38.31% | 16.84% |
| 35.16 min | 64.75–68.67% | 62.54–70.88% | 72.65% |
| 61.7 min | 80.00% | 78–82% | 89.72% |
| 120 min | 84.18–94.24% | 80.61–95.74% | 98.80% |

For a new response with those two moments, two-hour uptake as a fraction of final loading can be overstated by 4.56–14.62 percentage points if the half-time alone is used. The bounds are pointwise. The two upper values at 35.16 and 120 minutes require different limiting mixtures and cannot be attained together. A reading outside the interval, after accounting for time, blank and terminal-loading uncertainty, puts the model assumptions in question. It does not prove that the sample or instrument is faulty. Repeat near 5 minutes only if gas line delay and the supply constraint in [the assay budget](README.md) are resolved. Refit with the actual endpoints of the new lot.

Run `python3 -B response.py` here. The calculation checks moment reproduction on both limiting curves. The derivation and its numerical evaluation have not received independent expert review.
