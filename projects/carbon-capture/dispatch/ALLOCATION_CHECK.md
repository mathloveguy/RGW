# Independent check of the raw-heat allocation

Consider one fixed column, steam trim s > 0 and specified gas drop. Let D be the total bed temperature swing, L = D − s, r the ratio of gas to solid heat-capacity rates, and b = r times the gas drop. Assume 0 < r < 1, b ≤ L and gas outlet approach ≥ 5 K. Normalize conductances by the solid heat-capacity rate C. The gas contribution z(x) increases from 0 to b, with 0 ≤ z′ ≤ 1. The two gaps are p = s + z and q = 15 + s + x − z/r.

Integration removes the derivative terms from both conductance requirements.

    R = ∫ dx / p − log((s+b)/s)
    G = r ∫ dx / q − r log((15+D−b/r)/(15+s))

For R + k²G the derivative of the integrand with respect to z is −1/p² + k²/q² and its second derivative is positive. The unconstrained minimizer satisfies q = kp. Clip this unique value at each x to

    max(0, b−L+x) ≤ z ≤ min(b, x, r(10+s+x)).

Every candidate line including the stationary solution has slope in [0,1]. Taking finite maxima and minima preserves monotonicity and the unit Lipschitz bound. Thus the clipped solution satisfies the differential constraint and is globally optimal for this weighted objective. This uses the idealization that heat can be assigned independently at every temperature.

Let T = aR + 3G + trim be normalized time, with a = 2 or 4. The least-time solution uses k² = 3/a. As k increases, the pointwise solution decreases, so G cannot increase. Weighted optimality at each of two k values then implies T cannot decrease on this branch. The solution varies continuously and eventually attains the lower envelope, the absolute minimum of G. If the time constraint binds and the budget is B, any feasible alternative satisfies

    G_alt ≥ G(k) − (B − T(k))/(ak² − 3),     k² > 3/a.

This follows by comparing T + (ak² − 3)G at the two solutions. It also gives an a posteriori gap estimate for the feasible bisection result. The calculation uses rounded floats, with no interval certificate.

## Where feasibility bisection in s is justified

An increase δ in s shortens the length available for recuperation. Parametrize the monotone path by cumulative recuperation h = x − z and gas heat z. Its available recovery length is H = D − s − b. For 0 < δ ≤ H replace h with max(0,h−δ), keeping z fixed. The gas gap 15 + s + h + z − z/r never falls, so G cannot increase. For R, deleting the first δ of dh saves at least δ/(s+b). On the remaining H−δ of dh, the gap increases by δ, saving at least (H−δ)δ/((s+b)(s+b+δ)). The two terms sum to

    R_old − R_new ≥ Dδ / ((s+b)(s+b+δ)).

The trim time increases by at most δ(1/6.04 + 1/c), where c is the cold log mean temperature difference. A sufficient condition for decreasing minimum time over s ≤ S and gas drops ≤ 60 K is

    aD/(S+60r)² > 1/6.04 + 1/c.

Use S equal to the unassisted trim plus 10⁻⁶ K. This criterion holds for the two duties checked. A negative margin is inconclusive. It does not imply convexity of the outer price problem. The outer grid selects the minimum steady subtotal and reports the corresponding seasonal result. Optimizing the annual weather-weighted price would require including that objective in the selection.

## Numerical witness

Run `python3 -B allocation_check.py duties.csv allocation.csv` or use corresponding updated files. The script integrates both reciprocal gaps by Simpson quadrature, independently of the model's piecewise LMTD routine. With 1,295.136 s and 1,365.024 s cycle times, the two margins are 0.1356 and 0.1426 per kelvin. At $2,062 per kW/K the gas conductances are 332.04356 and 325.53240 kW/K, and the estimated gaps to minimum gas conductance at those trims and drops are below 0.000005 kW/K. This is a numerical AI check of the heat-allocation model. It gives no evidence for heat availability, materials or assembled-plant performance.
