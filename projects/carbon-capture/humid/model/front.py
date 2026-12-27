"""Conservative 1-D adsorption screen. Conditions, limits and sources in CYCLE.md."""
from dataclasses import dataclass
from math import exp, expm1, sqrt

R = .008314462618  # kJ / mol / K
# Rounded readings from 40 C red data, Milner Fig S29. p in mbar, q in mol/kg.
WATER = ((0., 0.), (4., .35), (8., .61), (12., .84), (14.8, 1.08),
         (19.4, 1.47), (23.5, 1.94), (26.9, 2.57), (31., 4.45), (37.9, 12.55),
         (46.4, 15.15), (49., 16.25))


def saturation(t):
    """Water vapor over liquid, IAPWS saturation pressure in bar."""
    x = 1 - t / 647.096
    return 220.64 * exp(647.096 / t * (-7.85951783*x + 1.84408259*x**1.5
        - 11.7866497*x**3 + 22.6807411*x**3.5 - 15.9618719*x**4 + 1.80122502*x**7.5))


def coefficients(t):
    """Hughes et al. Eqs 6-13 and SI Table S3. t Kelvin, p in bar."""
    shift = (1/t - 1/318) / R
    return (3.82 / (1 + exp(.92 - 324.86/t)), 28.56 * exp(72.56*shift),
            exp(-11.29*shift)/.21, 3.52 / (1 + exp(71.14 - 28400/t)),
            .62 * exp(43.83*shift), 1/1.46)


def equilibrium(p, t):
    a, b, n, c, d, m = coefficients(t)
    x, y = (p*b)**n, (p*d)**m
    return a*x/(1+x), c*y/(1+y)


def conditioned(q, t):
    """Split an assumed post-cooling residual at fixed total uptake."""
    lo, hi = 0., 1.
    if q == 0:
        return 0., 0.
    assert q < sum(equilibrium(hi, t))
    for _ in range(60):
        p = (lo+hi)/2
        if sum(equilibrium(p, t)) > q:
            hi = p
        else:
            lo = p
    return equilibrium(p, t)


def ldf(t, dt, porosity, diameter):
    # Eqs 15-22. Exact local linear step at frozen driving pressure.
    shift = (1/t - 1/318) / R
    tau = (diameter/2)**2 / (15 * porosity * 4.11e-12 * sqrt(t))
    return (-expm1(-dt / (tau + exp(23.21*shift)/.0136)),
            -expm1(-dt / (tau + exp(7.18*shift)/.0823)))


def moisture(y, inert, available, alpha, factor, sat):
    """Solve I z/(1-y-z) + alpha q*(z) = available at fixed CO2 fraction y.
    'available' includes alpha times the starting adsorbate. Return residual gas
    water per kg cell, fraction, adsorbed target, liquid drain and derivative.
    """
    if not available:
        return 0., 0., 0., 0., 0.
    dry = 1-y
    start, end = 0, len(WATER)
    limit = min(sat, dry)
    while end - start > 1:
        j = (start+end)//2
        p, q = WATER[j]
        z = p/factor
        if z >= limit or inert*z >= (available-alpha*q)*(dry-z):
            end = j
        else:
            start = j
    p0, q0 = WATER[start]
    if end == len(WATER):
        slope = 0.
    else:
        p1, q1 = WATER[end]
        slope = (q1-q0)/(p1-p0)
    intercept = q0 - slope*p0
    slope *= factor
    k, h = alpha*slope, available-alpha*intercept
    b = inert+h+k*dry
    # Smaller root of k z^2 - b z + h dry = 0.
    z = 2*h*dry / (b+sqrt(max(0., b*b-4*k*h*dry)))
    if z > sat:
        z = sat
        gas = inert*z/(dry-z)
        q = slope*z+intercept
        return gas, z, q, max(0., available-gas-alpha*q), 0.
    gas = inert*z/(dry-z)
    dz_dy = -inert*z / (inert*dry+k*(dry-z)**2)
    return gas, z, slope*z+intercept, 0., dz_dy


@dataclass
class Bed:
    tau: float = 10.         # empty volume / inlet volume rate, s, actual conditions
    dt: float = 1.
    cells: int = 48
    bulk: float = 320.       # kg/m3
    co2: float = .3075       # wet mole fractions at 1 bar
    water: float = .0595
    cold: float = 313.15
    initial: float = .49     # post-cooling CO2 residual, mol/kg
    retained: float = 0.     # initial water in the active phase, mol/kg
    wet_shift: float = 1.    # sensitivity, pressure multiplier on pure-water curve
    cold_shift: float = 1.   # CO2 affinity stress, both modes at adsorption
    kw: float = .01          # assumed s^-1
    porosity: float = .5     # assumed intrapellet
    diameter: float = .000525
    ua: float = 54 * 53      # W / m3 / K, negative denotes perfect cooling
    cp: float = 1.5          # kJ / kg / K
    hc: float = 71.5         # kJ/mol
    hw: float = 47.
    goal: float = .95        # integrated uptake / fresh input


def uptake(c, trace=None):
    """Follow the front until integrated capture falls below the goal."""
    dt, n = c.dt, c.cells
    start_a, start_b = conditioned(c.initial, c.cold)
    bed = [(start_a, start_b, c.retained, c.cold, .01)]*n
    feed = 100*dt*n / (R*c.cold*c.bulk*c.tau)
    x, w = feed*c.co2, feed*c.water
    inert = feed-x-w
    assert inert > 0 and min(x, c.porosity, dt, n) > 0 and w >= 0
    aw = -expm1(-dt*c.kw)
    ua = max(0., c.ua)*dt/1000/c.bulk
    keep = slipped = wet_exit = drain = cool = convection = 0.
    peak = c.cold
    best = None
    for step in range(1, int(8*n/x)+2):
        fc, fw, tin = x, w, c.cold
        for j, (a, b, v, t, y) in enumerate(bed):
            aa, ab = ldf(t, dt, c.porosity, c.diameter)
            s, k, ne, r, h, m = coefficients(t)
            k *= c.cold_shift
            h *= c.cold_shift
            # Gas holdup neglected during flow. Inert flux closes total flow.
            available = fw + aw*v
            factor = 1000*c.wet_shift*exp(c.hw/R*(1/t-1/313.15))
            sat = saturation(t) if available else 1.
            rhs = fc+aa*a+ab*b
            lo, hi = 0., rhs/(inert+rhs)
            y = min(y, hi)
            for _ in range(64):
                gout, z, vstar, liquid, deriv = moisture(y, inert, available, aw, factor, sat)
                total = inert/(1-y-z)
                p, q = (k*y)**ne, (h*y)**m
                astar, bstar = s*p/(1+p), r*q/(1+q)
                error = total*y + aa*astar + ab*bstar - rhs
                if abs(error) < 1e-13:
                    break
                if error > 0:
                    hi = y
                else:
                    lo = y
                slope = total * (1+y*(1+deriv)/(1-y-z))
                slope += (aa*astar*ne/(1+p)+ab*bstar*m/(1+q))/max(1e-30,y)
                guess = y - error/slope
                y = guess if lo < guess < hi else (lo+hi)/2
            else:
                raise ArithmeticError("gas composition failed to converge")
            da, db, dv = aa*(astar-a), ab*(bstar-b), aw*(vstar-v)
            heat = c.hc*(da+db) + c.hw*dv + 43.*liquid
            # Gas sensible heat at constant Cp. Temperature lagged one step in equilibria.
            cg = .032*(inert+fc+fw)
            new_t = c.cold if c.ua < 0 else t+(heat+cg*(tin-t)+ua*(c.cold-t))/(c.cp+ua+cg)
            sensible = cg*(new_t-tin)
            convection += sensible
            if c.ua < 0:
                cool += heat - sensible - c.cp*(new_t-t)
            else:
                cool += ua*(new_t-c.cold)
            # Peak through the full step containing the fractional cutoff.
            peak = max(peak, new_t)
            bed[j] = (a+da, b+db, v+dv, new_t, y)
            drain += liquid
            fc, fw, tin = total*y, gout, new_t
        slipped += fc
        wet_exit += fw
        keep += x-fc
        capture = keep/(step*x)
        if trace is not None:
            trace.append((step*dt, fc/x, capture))
        if capture >= c.goal:
            best = step, keep, slipped, wet_exit, drain, cool, convection, peak, bed.copy()
        elif best or step*dt > c.tau*4:
            break
    if not best:
        return None
    # Interpolate the final step to the cumulative capture target.
    s0, k0, f0, w0, d0, c0, h0, p0, state = best
    delta = k0-s0*x*c.goal
    fraction = delta/(delta+step*x*c.goal-keep) if capture < c.goal else 0.
    assert 0 <= fraction <= 1.
    def blend(a, b):
        return a + fraction*(b-a)
    keep, slipped, wet_exit = blend(k0, keep), blend(f0, slipped), blend(w0, wet_exit)
    drain, cool, convection = blend(d0, drain), blend(c0, cool), blend(h0, convection)
    step = s0+fraction
    state = [tuple(blend(j,k) for j,k in zip(a,b)) for a,b in zip(state, bed)]
    uptake_c = sum(row[0]+row[1]-c.initial for row in state)/n
    uptake_w = sum(row[2]-c.retained for row in state)/n
    heat_held = c.cp * sum(row[3]-c.cold for row in state)
    assert abs(step*x-slipped-n*uptake_c)/n < 1e-7
    assert abs(step*w-wet_exit-drain-n*uptake_w)/n < 1e-7
    assert abs((cool+convection+heat_held-43*drain)/n-c.hc*uptake_c-c.hw*uptake_w) < 1e-7
    return dict(seconds=step*dt, capture=keep/(step*x), q=uptake_c, water=uptake_w,
                drain=drain/n, z=uptake_w/uptake_c, peak=peak-273.15,
                average=c.cold-273.15+heat_held/n/c.cp, cooled=cool/n)
