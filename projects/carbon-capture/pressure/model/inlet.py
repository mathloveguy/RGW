"""A split preheater to spend raw kiln sensible heat on reducing installed conductance."""
from math import log, log1p
from common import FLOW, OWN, ELEC, K
from utilities import KILN
from tandem import C, R_GAS, PRESS

CP = KILN*FLOW/.0036/120.  # average heat capacity (kW/K) over 160 -> 40 C
VOLUME = K/C * R_GAS*433.15/PRESS


def exchange(b,a,t,v,cap,hot,cold):
    span=v*(t-a)
    if not b.divert:
        return cap*(1/v-1),cap*(log1p(span/hot)+log1p(span/cold)),0.,0.,0.
    # Set split such that gas cools by at most b.divert K, at infinite recovery.
    share=CP*b.divert/(cap*(t-a))
    assert 0<share<1 and 0<v<=1
    diff=share*(1-v)*(t-a)
    duty=cap*diff
    hx=cap*(1-share)/share*log1p(diff/span)
    trim=cap*(log1p(span/hot)+log1p((span+diff)/cold))
    d1=160-t+span
    d2=160-duty/CP-a
    assert min(d1,d2)>0
    external=duty*log(d2/d1)/(d2-d1) if abs(d2-d1)>.0001 else duty/d1
    time_ua=external*b.multiplier
    fan=VOLUME*b.drop/(1000*.70*FLOW)*(ELEC+.0036*b.coolprice)
    return hx,trim,time_ua,external,fan
