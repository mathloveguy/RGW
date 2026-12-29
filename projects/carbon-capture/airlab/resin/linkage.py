"""Finite-pressure CO2-water equilibrium consistency test for resin targets."""
import math
from resin import T218, T7269, P, write


def lower_area(pressure, wet_lower, dry_upper):
    """Guaranteed lower area from monotone absolute inventories on a common grid."""
    assert len(pressure) == len(wet_lower) == len(dry_upper) >= 2
    assert pressure[0] > 0 and all(a<b for a,b in zip(pressure,pressure[1:]))
    return sum((wet_lower[i]-dry_upper[i+1])*math.log(b/a)
               for i,(a,b) in enumerate(zip(pressure,pressure[1:])))


def interval(t, rh_low, baseline_fraction, p_low=1.):
    Q = t.q*(1+t.half_pa/P)
    span = math.log(.80/rh_low)
    delta = 1 - p_low/P
    base = t.water*baseline_fraction
    allowed = (t.water-base)*span
    q_lo = Q/delta*(1-(1-delta*t.q/Q)*math.exp(allowed/Q))
    test = t.q*.93/1.21  # example 60/80 response ratio used only for RH_low=0.60
    water_floor = Q*math.log((1-delta*test/Q)/(1-delta*t.q/Q))/span
    out = dict(target=t.name, RH_low=rh_low, RH_high=.80, p_low_Pa=p_low,
               p_high_Pa=P, W_low_p_low_RH=base, allowed_area=allowed,
               min_q_at_low_RH=max(0.,q_lo), max_gain=t.q-max(0.,q_lo))
    if rh_low == .60:
        # Numerical check of the finite-pressure identity for a Langmuir example.
        h = P*(Q/test-1)
        nodes = [p_low*(P/p_low)**(i/32) for i in range(33)]
        wet = [Q*p/(p+t.half_pa) for p in nodes]
        dry = [Q*p/(p+h) for p in nodes]
        bound = lower_area(nodes,wet,dry)
        assert bound <= water_floor*span
        return dict(**out, example_q60=test, example_W80_min_exact=base+water_floor,
                    example_W80_min_32_intervals=base+bound/span)
    return dict(**out, example_q60=None, example_W80_min_exact=None,
                example_W80_min_32_intervals=None)


if __name__ == '__main__':
    write('linkage.csv',(interval(t,rh,base) for t in (T218,T7269)
                         for rh in (.25,.60) for base in (0.,.5)))
