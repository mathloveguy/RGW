"""Permit bore, pore and connection volumes to trade against each other."""
import csv
from math import log,sqrt
from model import HERE,prepare,write
from reproduce import parse
from faces import D,MU,N
from lattice import PORE


def diameter_limit(x,pore,f):
    # Unit bore diameter. The equal-area annulus gives a lower response time.
    a2 = .25
    t = a2*(1+1/f)
    low = (t*t*log(t/a2)/4-t*(t-a2)/2+(t*t-a2*a2)/8)/(t-a2)
    return x.diameter*sqrt(pore/(30*low))*1.e-6


def interval(x,m,Q,space,head,b,n,boost):
    """Bound each rectangle by optimistic corners, including boundary boxes."""
    q = .65*Q
    best = float('inf')
    delta = space/n
    for i in range(n):
        for j in range(n-i):
            # Lower coordinates determine minimum occupied space and face factor.
            # Upper coordinates determine the largest allowed diameter and length.
            f = (i+1)*delta
            diameter = diameter_limit(x,(j+1)*delta,f)*sqrt(boost)
            length = diameter*sqrt(head*.001*m*f/(32*MU*q))
            face = .001*m*(1+i*delta)/length
            volume = .001*m*(n-i-j)*delta
            ratio = max(1.,sqrt(q*b/volume)*face/Q)
            F = .5*log(ratio)-.75+1/ratio-.25/ratio**2
            velocity = sqrt(7*N*q*b/volume)
            gap = (6/7)*volume/(2*N*face)
            loss = N*2*MU*sqrt(96*b*max(0.,F)*velocity/gap**3)
            best = min(best,loss)
    return best


def study():
    for tag in ('rich','faces'):
        with (HERE/(tag+'_input.csv')).open() as file:
            point = next(csv.DictReader(file))
        x = parse(point)
        Q = prepare(int(point['ppm']))[5]*(x.adsorb+273.15)/(307.15*x.cold_slots)
        with (HERE/(tag+'.csv')).open() as file:
            rows = list(csv.DictReader(file))
        if tag=='rich':
            r = rows[0]
            space = float(point['bore_L_kg'])+PORE+float(r['spare'])
            pressure = float(r['head_available'])
        else:
            r = min((r for r in rows if r['pass_model']=='1'),key=lambda z:float(z['total']))
            space = float(point['bore_L_kg'])+.015+sum(
                float(r[k]) for k in ('plenum_L_kg','link_L_kg','spare_L_kg'))
            pressure = float(r['head_Pa'])
        m = float(r['kg'])/x.beds
        n = 80
        for head,S in [(pressure,space),(1000.,float(point['void']))]:
            for pe,diff in [(log(1+N/.0001),D),(1.8841,D),(1.8841,D/10)]:
                def lower(boost):
                    return interval(x,m,Q,S,head,pe*diff,n,boost)
                base = lower(1.)
                multiplier = None
                if base>head:
                    lo,hi = 1.,1.e9
                    assert lower(hi)<=head
                    for _ in range(20):
                        mid = sqrt(lo*hi)
                        if lower(mid)>head:
                            lo = mid
                        else:
                            hi = mid
                    multiplier = lo
                yield dict(case=tag,space=S,pressure=head,Pe=pe,gas_D=diff,
                           divisions=n,lower_Pa=base,fails_at_reference=int(base>head),
                           excluded_solid_multiplier=multiplier)


if __name__=='__main__':
    write('envelope.csv',study())
