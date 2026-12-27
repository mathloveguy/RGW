"""Ideal mixed regenerator coupled to the adsorption-front calculation."""
from dataclasses import dataclass, replace
from math import exp
from front import R, WATER, Bed, equilibrium, saturation, uptake


@dataclass
class Release:
    bar: float = 9.          # total absolute pressure
    temp: float = 140.       # degC
    void: float = 0.         # litres of hot gas re-adsorbed per kg, after pressure recovery
    anchor: int = 100        # dry reference temperature, 0 for literal Sips extrapolation
    iso: float = 71.5        # physical branch isostere stress, kJ/mol
    co_shift: float = 1.     # additional hot CO2 affinity multiplier


def qhot(c, r, z):
    """Assumed sorbate and gas retained per kg before cooling."""
    t = r.temp+273.15
    p = r.bar/(1+z)
    w = z*p
    eff = p*r.co_shift
    chem, phys = equilibrium(eff, t)
    if r.anchor:
        # Shift the physical branch without extrapolating its collapsing amplitude.
        ref = r.anchor+273.15
        eqp = eff*exp(-r.iso/R*(1/ref-1/t))
        at1, scale = equilibrium(1., ref)
        target = {100: .49, 120: .233}[r.anchor]
        phys = equilibrium(eqp, ref)[1] * (target-at1)/scale
    h = 1000*w*c.wet_shift*exp(c.hw/R*(1/t-1/313.15))
    moisture = WATER[-1][1]
    for (p0,v0), (p1,v1) in zip(WATER, WATER[1:]):
        if h <= p1:
            moisture = v0+(h-p0)*(v1-v0)/(p1-p0)
            break
    gas = r.void*p/(10*R*t)    # R*10 in litre bar per mol K
    return chem+phys+gas, moisture+z*gas


def run(c, r, tol=2e-4):
    """Bracket z in a steady outlet. No purge, additional water or separate hot drain."""
    sat = saturation(r.temp+273.15)
    available = c.water/(c.co2*c.goal)
    hi = min(available, sat/(r.bar-sat)) if r.bar > sat else available
    lo = 0.
    best = None
    # qhot decreases with z for CO2 and increases for H2O. Check endpoint first.
    for iteration in range(22):
        z = hi if iteration == 0 else (lo+hi)/2
        qc, qw = qhot(c, r, z)
        case = replace(c, initial=qc, retained=qw, cp=c.cp+.075*qw)
        cold = uptake(case) if qc < sum(equilibrium(1., c.cold)) else None
        if cold is None:
            if iteration == 0:
                return 'no_cut', {}
            lo = z
            continue
        diff = cold['z']-z
        if best is None or abs(diff) < abs(best['error']):
            best = dict(cold, residual=qc, retained=qw, pc=r.bar/(1+z),
                        pw=r.bar*z/(1+z), error=diff)
        if abs(diff) <= tol:
            return 'closed', best
        if diff > 0:
            if iteration == 0:
                return 'excess_water', {}
            lo = z
        else:
            hi = z
    return 'unresolved', best or {}
