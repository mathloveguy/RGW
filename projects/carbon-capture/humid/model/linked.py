"""Water association stress. One cold mixed-mass datum cannot identify hot discharge."""
import csv
from dataclasses import dataclass
from math import exp, log, log1p
from paths import HERE
from front import R, WATER, Bed, equilibrium, coefficients, saturation
from release import interpolate, Release

COLD = 313.15
HOT = 413.15
C0, W0 = 1.63983935, 1.39989317  # rich charge from release.csv, 9 bar 600 s
MC, MW = 44.0095, 18.01528


def unary(p, t):
    """Water uptake and d(loading)/d(ln p) on the unassociated branch."""
    e = 1000*p*exp(47/R*(1/t-1/COLD))
    for (x,a),(y,b) in zip(WATER,WATER[1:]):
        if e <= y:
            slope = (b-a)/(y-x)
            return a+slope*(e-x), slope*e
    return WATER[-1][1], 0.


@dataclass(frozen=True)
class Link:
    m: float = 0.     # saturation mol water per mol associated CO2
    nu: float = 1.    # shape
    binding: float = 47.
    b: float = 0.     # 1/bar at 40 C

    def effect(self, pw, t):
        r = (pw*self.b*exp(self.binding/R*(1/t-1/COLD)))**self.nu
        return self.m/self.nu*log1p(r), self.m*r/(1+r)


def mixture(pc, pw, t, link, pars):
    """Grand potential shift on the first dry site only."""
    a,k,n,b,h,r = pars
    delta, slope = link.effect(pw,t)
    x, y = (k*pc*exp(delta))**n, (h*pc)**r
    f, g = a*x/(1+x), b*y/(1+y)
    water, dw = unary(pw,t)
    df = n*f/(1+x)
    d2 = slope*link.nu*(1-slope/link.m) if link.m else 0.
    # qC, qW, diagonal and cross log-pressure derivatives
    return f+g, water+slope*f, df+r*g/(1+y), dw+slope**2*df+f*d2, slope*df


def extra(link, pc=.15, t=COLD, pw=.013):
    qc,qw = mixture(pc,pw,t,link,coefficients(t))[:2]
    return MC*(qc-sum(equilibrium(pc,t)))+MW*qw


def calibrate(m, nu, binding, gain=99.8):
    lo,hi = 0.,1.e4
    assert extra(Link(m,nu,binding,hi)) > gain
    for _ in range(60):
        b = .5*(lo+hi)
        link = Link(m,nu,binding,b)
        if extra(link) < gain:
            lo = b
        else:
            hi = b
    assert abs(extra(link)-gain) < 1e-6
    return link


def step(link, pc, pw=.013):
    """50% chemical filling temperature in degC on the model, not TGA onset."""
    lo,hi = 273.15, 413.15
    for _ in range(45):
        t = .5*(lo+hi)
        if log(coefficients(t)[1]*pc)+link.effect(pw,t)[0] > 0:
            lo = t
        else:
            hi = t
    return t-273.15


def trial(m,nu,binding):
    a = calibrate(m,nu,binding)
    return dict(m=m,nu=nu,H=binding,b=a.b,
                shift15=step(a,.15)-step(Link(),.15),
                shift5=step(a,.05)-step(Link(),.05),
                delta5=extra(a,.05),mass15=extra(a),
                cold_gain=exp(a.effect(.013,COLD)[0]),
                hot_gain=exp(a.effect(1.3,HOT)[0]))


def closed(nc, nw, link, t=HOT, void=2.125):
    """Closed isothermal equilibrium. Solve first C, then W at fixed C inventory."""
    pars = interpolate(t, Bed(), Release())
    g = void/(10*R*t)
    def at(pw):
        delta = link.effect(pw,t)[0]
        a,k,n,b,h,r = pars
        k *= exp(delta)
        lo, hi = 0., nc/g
        for _ in range(48):
            pc = .5*(lo+hi)
            x, y = (k*pc)**n, (h*pc)**r
            if a*x/(1+x)+b*y/(1+y)+g*pc > nc:
                hi = pc
            else:
                lo = pc
        q,w = mixture(pc,pw,t,link,pars)[:2]
        assert abs(q+g*pc-nc)<1e-8
        return pc,w+g*pw
    if nw == 0.:
        return at(0.)[0],0.
    low, high = 0., min(nw/g,saturation(t))
    if at(high)[1] < nw-1e-12:
        return None
    for _ in range(48):
        pw = .5*(low+high)
        pc, amount = at(pw)
        if amount > nw:
            high = pw
        else:
            low = pw
    assert abs(amount-nw)<1e-8
    return pc,pw


def release(nc,nw,link,bar=10.5,step_bar=.01,void=2.125):
    """Equilibrium blowdown via the implicit species inventory Jacobian, with RK4."""
    start = closed(nc,nw,link,void=void)
    if start is None:
        return dict(status='liquid')
    pc,pw = start
    total = pc+pw
    if total <= bar:
        return dict(status='shut',initial_bar=total,initial_pc=pc,
                    delivered=0.,vapor=0.,final_pc=pc)
    pars = interpolate(HOT, Bed(), Release())
    g = void/(10*R*HOT)
    if not nw:
        q = mixture(bar,0.,HOT,link,pars)[0]
        return dict(status='open',initial_bar=pc,initial_pc=pc,
                    delivered=nc-q-g*bar,vapor=0.,final_pc=bar,min_pc=bar,max_pc=pc,err=0.)
    def derivative(p,c):
        w = p-c
        _,_,a,d,b = mixture(c,w,HOT,link,pars)
        a += g*c
        d += g*w
        # dc/dP along dNc:dNw = c:w, using dNi = Jij dln(pj).
        z = d*c*c+a*w*w-2*b*c*w
        assert z>0.
        u = (a*d-b*b)/z
        return c*(d*c-b*w)/z, c*u, w*u
    p, c, dc, dw = total, pc, 0., 0.
    # Split pressure steps crossing the corners of the water interpolation.
    corners = [x/1000*exp(-47/R*(1/HOT-1/COLD)) for x,_ in WATER[1:]]
    next_h = step_bar
    first = low = high = c
    while p>bar+1.e-12:
        h = min(next_h,p-bar)
        k1 = derivative(p,c)
        k2 = derivative(p-h/2,c-k1[0]*h/2)
        k3 = derivative(p-h/2,c-k2[0]*h/2)
        k4 = derivative(p-h,c-k3[0]*h)
        change = [h*(i+2*j+2*k+l)/6 for i,j,k,l in zip(k1,k2,k3,k4)]
        if h>1.e-7 and any((p-c-a)*(p-h-c+change[0]-a)<0 for a in corners):
            next_h = h/2
            continue
        next_h = min(step_bar,2*h)
        p,c,dc,dw = p-h,c-change[0],dc+change[1],dw+change[2]
        low, high = min(low,c), max(high,c)
        assert c>0 and 0<=p-c<saturation(HOT)
    q,w = mixture(c,p-c,HOT,link,pars)[:2]
    dc0, dw0 = nc-q-g*c, nw-w-g*(p-c)
    err = max(abs(dc-dc0),abs(dw-dw0))
    return dict(status='open',initial_bar=total,initial_pc=first,
                delivered=dc0,vapor=dw0,final_pc=c,min_pc=low,max_pc=high,err=err)


def verify():
    pars = interpolate(HOT,Bed(),Release())
    for link in (Link(),calibrate(3,2,47),calibrate(2.4,3,35)):
        for pc,pw in ((9.,1.3),(3.,.35),(.1,.05)):
            z = mixture(pc,pw,HOT,link,pars)
            h = 1e-6
            for i in (0,1):
                def value(a):
                    return mixture(pc*exp(a*i),pw*exp(a*(1-i)),HOT,link,pars)[i]
                assert abs((value(h)-value(-h))/(2*h)-z[4])<1e-6
    dry = release(C0,0.,Link(),bar=10.5)
    assert dry['delivered']>0 and dry['final_pc']==10.5
    assert dry==release(C0,0.,calibrate(3,2,47),bar=10.5)
    print('PC, PW at reference charge, 40 and 140 C')
    for link in [Link(), *(calibrate(3,2,v) for v in (35,47,60))]:
        print(link,closed(C0,W0,link,COLD),closed(C0,W0,link))
        for bar in (9.,10.5):
            case = release(C0,W0,link,bar)
            print(bar,case)
            if case['status']=='open':
                check = release(C0,W0,link,bar,step_bar=.001)
                assert abs(case['delivered']-check['delivered'])<1e-4


def table():
    keys = ('m nu H b shift15 shift5 delta5 mass15 cold_gain hot_gain water bar status '
            'initial_bar initial_pc delivered vapor final_pc min_pc max_pc err').split()
    curves = [dict(m=0.,nu=1.,H=47.,b=0.,mass15=extra(Link()),delta5=extra(Link(),.05))]
    curves.extend(trial(m,nu,h) for m in (2.4,3.,5.) for nu in (1.,2.,3.,4.)
                  for h in (35.,47.,60.))
    with (HERE/'linked.csv').open('w',newline='') as out:
        writer = csv.DictWriter(out,keys,lineterminator='\n')
        writer.writeheader()
        for row in curves:
            link = Link(*(row[k] for k in ('m','nu','H','b')))
            for water in (.25,.7,W0,2.5,4.,6.,8.):
                for bar in (9.,10.5):
                    x = release(C0,water,link,bar)
                    if x.get('err',0)>1e-5:
                        x = release(C0,water,link,bar,step_bar=.0005)
                    assert x.get('err',0)<1e-5, (link,water,x)
                    values = dict(row,water=water,bar=bar,**x)
                    writer.writerow({k: round(v,9) if isinstance(v,float) else v
                                     for k,v in values.items()})
            out.flush()


if __name__=='__main__':
    verify()
    table()
