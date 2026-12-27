"""Independent single-core check. Run with python3 -B replay.py [humid/results]."""
import csv
from functools import lru_cache
from math import ceil, exp, floor, log, log1p, pi, sqrt
from pathlib import Path
import sys

results = Path(sys.argv[1]) if len(sys.argv) > 1 else (
    Path(__file__).resolve().parents[2]/'humid/results')
with (results/'gas.csv').open() as file:
    work = {int(r['bar']): float(r['work_kWh_t_30C']) for r in csv.DictReader(file)}
assert all(work[p] > work[p+1] for p in range(1,70))
M, R = 44.0095, .008314462618
annual = 1181467*.95*.85
flow = annual/7446
K = flow*1e6/(M*3600)
OWN = (.0884+(11089624+3548680*1.25+5323019)/671212000)/annual
STAFF = 1066625*1.25/annual
MEDIA = 6*.0656/(1-1.0656**(-10))/annual
COOL = ((674328+581474)/annual+2000*.06728/flow)*flow/585
FUEL = 4.61/1.055056
STEAM = 327628*1162*1.055056e-6*3/7/flow
LIMIT = STEAM+(1-(1325543-213678)*.85/annual)*8760*133.472*3.6/213678
FEED = (.3075*4.8338043+.0595*4.0902706+.6052*3.5056079+.0278*3.5877943)/(.3075*.95*M)
DENSE = 11.4312874/M
PPI = (289.597,294.483,296.164,303.971,311.427,313.971,315.886,316.545,
       317.739,318.241,317.907,317.737)
W = log(920000.)
CHEAPEST_LB = exp(7.0132-.81745*W+.02297*W*W)*816/500*317.907*12/sum(PPI)
assert .18255+.04594*W < 1
G = 1000/143.1


def grid_mean(refine=1):
    """Forward dynamic program. Permit repeated cuts, which never improve the optimum."""
    n = 95*refine
    depth = [log(1+.633/(.3075*(1-i/(100*refine)))) for i in range(n+1)]
    prev = [i*d for i,d in enumerate(depth)]
    for _ in range(11):
        prev = [min(prev[k]+(j-k)*d for k in range(j+1)) for j,d in enumerate(depth)]
    return prev[n]/n, (depth[-1]-depth[0])/n


def switches(p):
    """Independently minimize installed cost. Stop after excluding every larger count."""
    price = (587,818,1655,2685,4436,6722,8936,13236) if p<=40 else (
             725,1051,2332,3478,5605,8472,11784,16804)
    cost = [x*558.306/453+7000*308.903/339.778 for x in price]
    area = [30*pi*(.0254*d/2)**2 for d in (3,4,6,8,10,12,14,16)]
    factor = OWN*1.18*1.48*1.10
    def line(v):
        return min(c*ceil(v/a) for c,a in zip(cost,area))
    best = (float('inf'),0)
    n = 4
    while n*3*cost[0]*factor <= best[0] or n <= 100:
        a = max(1,floor(n*458.319867/1155.843111))
        t = max(1,floor(n*300.914091/1155.843111))
        z = line(67.29417/a)+line(45.86530/a)+line(.3978625*66/(t*p))
        best = min(best,(z*n*factor,n))
        n += 1
    assert best[1] <= 100
    return best


SWITCH = {p:switches(p) for p in range(15,71)}


def tau(c):
    t = c+273.15
    return .000525**2/(30*4.11e-12*sqrt(t))+exp(23.21/R*(1/t-1/318))/.0136


@lru_cache(None)
def contact(a,t):
    """Unconstrained kinetic minimum from the positive stationary solution."""
    A,D = tau(a),tau(t)
    seconds = [0.]
    for i in range(1,30):
        b = 30/i-1
        w = 2*b*(1+b)
        c = A+D+sqrt((A+D)**2+4*A*D*b*(b+2))
        x,y = A*w/(c+2*A*b),D*w/(c+2*D*b)
        assert abs(x+y-b) <= 1e-12
        assert abs(A*y*(y+1)-D*x*(x+1)) < 1e-8
        seconds.append(A*log1p(1/x)+D*log1p(1/y))
    return seconds


def main(mean, split_at_class=False, phi=.87, drain=False, ratio=.0352):
    # Price in $/t. Optimize over sensible heat e = s*v by derivative bisection.
    ceiling = float('inf')
    boxes = bisected = 0
    chosen = {}
    for p in (40,39,*[x for x in range(15,70) if x not in (39,40)]):
        power = work[p+1]/work[2]*12490/162.862
        valve,n = SWITCH[p+1] if split_at_class else min(SWITCH[p],SWITCH[p+1])
        compressor = power*(.06728+.0036*COOL+flow*550*347.150/254.8*2.2*OWN)
        fixed = STAFF+COOL*(FEED+DENSE)+compressor+valve
        if drain:
            # At most 0.0226 mol vapor per mol kiln gas at the 20 C precooler.
            # Charge only the first drain and 1 kPa base fan, no membrane or dryer.
            fixed += COOL*44.1373*(.0595-.0226)/(.3075*.95*M)
            fixed += 72.0792/.70/flow*(.06728+.0036*COOL)
        iron = 2*(p-1)*.1/140/320*.284/.0254**3*CHEAPEST_LB*OWN
        kg = MEDIA+iron
        for j in range(72):
            a = 32+j/4
            for k in range(100):
                t = 125+k/4
                h = R*(log(phi*p/.64)+mean)*(a+273.15)*(t+273.40)/(t+.25-a)+47*ratio
                duty = h/M
                if duty >= LIMIT:
                    continue
                boxes += 30
                span = t-a-.25
                cold,hot = a+.25-30,151.04-t
                ua0 = K*h*(1/hot+1/cold)
                min_trim = log((hot+span)*(cold+span)/(hot*cold))
                base = fixed+COOL*duty+300*OWN*ua0
                if base+kg*G*ua0+max(0.,duty-STEAM)*FUEL >= ceiling:
                    continue
                for i,sec in enumerate(contact(a+.25,t+.25)):
                    mass = 10*K/(i+1)
                    cap = 1.5*mass
                    s = span*cap*.0036/flow
                    m = max(mass*sec,G*ua0)
                    constant = base+kg*m
                    # Cost = constant - x + x*s/e + y*e/s + fuel penalty.
                    x = cap*(300*OWN+2*G*kg)
                    y = COOL*s + cap*min_trim*(300*OWN+G*kg)
                    # Lower bound both branches of max(0, fuel*(duty+e-steam)).
                    dual = max(2*sqrt(x*y),2*sqrt(x*(y+FUEL*s))+FUEL*(duty-STEAM))
                    if constant-x+dual >= ceiling:
                        continue
                    bisected += 1
                    lo,hi = 0.,min(s,LIMIT-duty)
                    for _ in range(50):
                        e = (lo+hi)/2
                        if (y/s+(FUEL if e+duty>STEAM else 0))*e*e < x*s:
                            lo = e
                        else:
                            hi = e
                    value = constant-x+x*s/hi+y*lo/s+FUEL*max(0.,duty+lo-STEAM)
                    if value < ceiling:
                        ceiling = value
                        chosen = dict(p=p, a=a, t=t, q=i/10, v=hi/s, duty=duty,
                                      valve=valve, n=n, core_mass_cost=m*kg, sec=sec,
                                      contact_kg=m, thermal_kg=G*ua0)
    print(dict(boxes=boxes,bisected=bisected,cost=ceiling,**chosen),flush=True)


if __name__=='__main__':
    with (results/'states.csv').open() as file:
        rows = list(csv.DictReader(file))
    print('Lowest f/P, highest Z', min(float(r['fugacity'])/int(r['bar']) for r in rows),
          max(int(r['bar'])/(10*R*(273.15+int(r['temp']))*float(r['mol_L'])) for r in rows))
    print('Per lb, kg media, tariff',CHEAPEST_LB,MEDIA,COOL)
    print('Switch classes',SWITCH[40],SWITCH[41])
    discrete = grid_mean()[0]
    fine,loss = grid_mean(10)
    print('1% optimum, 0.1% optimum, lower for arbitrary 12 cuts',discrete,fine,fine-loss,flush=True)
    main(discrete)
    main(fine-loss)
    main(fine-loss,True)

    for ratio in (.0352, .028):
        print('f/P >= .80, feed cooling and fan included, z',ratio,flush=True)
        main(fine-loss,True,.80,True,ratio)
