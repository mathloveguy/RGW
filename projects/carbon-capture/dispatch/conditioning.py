"""Rebalance the dryer train when trading residual water for inert headroom."""
from functools import lru_cache
from unittest.mock import patch
from common import K, OWN
from qualified import P, Z, CO2, FACTOR, HENRY, henry, pressure, SPEC
from tandem import C, R_GAS, PRESS, INERT, Film, membranes
from burden import MEMBRANE, MODULE
from utilities import account


@lru_cache(None)
def prepare(ppm,t=20.):
    with patch('tandem.henry',lambda t:HENRY if t==30 else henry(t)):
        d = membranes.__wrapped__(P,Z,t=t,tail_ppm=2000,ppm=ppm,
                lo=Film(thickness=5),hi=Film(thickness=5),enhance=FACTOR,n=1024)
    f,w,g = d['feed_co2'],d['tail_water'],d['gross']
    args = Z,True,CO2-f,g,w
    feed = (INERT+f+w+C*g*Z)*K/C*R_GAS*307.15/PRESS
    fa,pa = d['feed_m2'],d['product_m2']
    dry = (fa+pa)*MEMBRANE+(MODULE*fa+200*pa)*OWN
    cooling = account(dict(d,partial=0.,power=pressure(P,SPEC)['power'],heat_GJ_t=0.),t=t)['shared']
    return f,w,g,C*g,args,feed,dry,cooling


def product_film(ppm,nodes=1024):
    from tandem import saturation,integrate
    ps = saturation(303.15)
    yw = FACTOR*ps/66
    wet = yw/(1-yw)
    h = .01801528*HENRY*66*(1-yw)
    liquid = h*(Z-wet)/(1-h*wet)
    film = Film(thickness=5)
    def dryer(v,xc,wc):
        """Prescribe dry CO2 flow v entering the film. Solve the crossed CO2 flow."""
        if v<1e-12:
            return 0.,0.
        lp = 0.
        for _ in range(15):
            sale = v-lp
            residue = sale*ppm/(1e6-ppm)
            def drop(s,leak):
                yh = (residue+s)/(sale+residue+s+leak)
                n = INERT+xc+wc+s+leak
                return 66*yh/FACTOR-(wc+s)/n,66*(1-yh)-(xc+leak)/n,66*yh/(FACTOR*ps)
            area,next_lp = integrate(drop,wet*v-residue,film,nodes)
            if abs(lp-next_lp)<1.e-12:
                return area,next_lp
            lp = next_lp
        raise ArithmeticError("product membrane did not converge")

    return dryer,liquid,wet
