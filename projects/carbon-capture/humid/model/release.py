"""Isolated heating and regulated discharge of one mixed charge, not a pressure-vessel design."""
import csv
from math import exp, expm1
from dataclasses import dataclass, replace
from paths import HERE
from cycle import Bed, Release
from front import R, WATER, coefficients, equilibrium, saturation, ldf, uptake



@dataclass(frozen=True)
class Heating:
    ramp: int = 300
    hold: int = 600
    dt: float = 2.
    instant: bool = False
    rate: float = 1.


def interpolate(t, c, r):
    """Continue the dry branch to the selected anchor without a temperature jump."""
    a,b,n,d,e,m = coefficients(t)
    if r.anchor:
        ref = 273.15+r.anchor
        first, scale = equilibrium(1.,ref)
        gain = ({100:.49,120:.233}[r.anchor]-first)/scale
        if t > ref:
            _,_,_,d,e,m = coefficients(ref)
            e *= exp(-r.iso/R*(1/ref-1/t))
        d *= 1+(gain-1)*min(1.,max(0.,(t-c.cold)/(ref-c.cold)))
    strength = c.cold_shift*(r.co_shift/c.cold_shift)**((t-c.cold)/(r.temp+273.15-c.cold))
    return a,b*strength,n,d,e*strength,m


def state(t, dt, c, r, old, total_c, total_w, rate):
    """Implicit driving pressures, ideal headspace, one-way isobaric outlet.

    dt=0 initializes a closed charge at equilibrium or imposes instantaneous equilibrium.
    No sweep, liquid, inert, axial gradient or heat-transfer resistance is credited here.
    """
    assert r.void>0 and r.bar>saturation(t)
    g = r.void/(10*R*t)             # mol per bar per kg
    old_a, old_b, old_w = old
    if dt:
        aa, ab = ldf(t,dt*rate,c.porosity,c.diameter)
        aw = -expm1(-c.kw*dt*rate)
    else:
        aa = ab = aw = 1.
    s,k,n,u,h,m = interpolate(t,c,r)
    a0 = (1-aa)*old_a
    b0 = (1-ab)*old_b
    w0 = (1-aw)*old_w
    factor = 1000*c.wet_shift*exp(c.hw/R*(1/t-1/313.15))

    def co(pc):
        x,y = (pc*k)**n,(pc*h)**m
        a,b = a0+aa*s*x/(1+x), b0+ab*u*y/(1+y)
        return a+b+g*pc,a,b

    def water(p):
        for (i,vi),(j,vj) in zip(WATER,WATER[1:]):
            if p*factor <= j:
                return w0 + aw*(vi + (p*factor-i)*(vj-vi)/(j-i))
        return w0 + aw*WATER[-1][1]

    # Closed water pressure on the same piecewise linear isotherm.
    start = 0.
    for p,v in WATER[1:]:
        end = p/factor
        if w0+aw*v+g*end >= total_w:
            initial = water(start)+g*start
            frac = (total_w-initial)/(w0+aw*v+g*end-initial)
            pw0 = max(0.,start+frac*(end-start))
            break
        start = end
    else:
        pw0 = (total_w-w0-aw*WATER[-1][1])/g
    if pw0 > saturation(t)+1e-8:
        raise ValueError('liquid-water regime outside model')
    # A closed pressure over the header requires relief. At the implicit gas
    # composition, species withdrawals are proportional to the partial pressures.
    relief = co(r.bar-pw0)[0] < total_c
    if relief:
        lo,hi = 0.,pw0
        for _ in range(40):
            pw = (lo+hi)/2
            pc = r.bar-pw
            nc,a,b = co(pc)
            w = water(pw)
            nw = w+g*pw
            if (total_c-nc)*pw > (total_w-nw)*pc:
                hi = pw
            else:
                lo = pw
        assert nc <= total_c+1e-9 and nw <= total_w+1e-9
    else:
        pw = pw0
        w = water(pw)
        lo,hi = 0.,r.bar-pw
        for _ in range(40):
            pc = (lo+hi)/2
            nc,a,b = co(pc)
            if nc > total_c:
                hi = pc
            else:
                lo = pc
        assert abs(nc-total_c)<1e-8 and abs(w+g*pw-total_w)<1e-8
        nc,nw = total_c,total_w
    return (a,b,w),nc,nw,pc,pw


def discharge(c,r,heating,nc,nw):
    """Prescribe a temperature ramp then a hot hold. Integrate product leaving the bed."""
    start_c,start_w = nc,nw
    solids,_,_,pc,pw = state(c.cold,0,c,r,(0.,0.,0.),nc,nw,1)
    assert pc+pw<r.bar
    hot = 273.15+r.temp
    ramp,dt = heating.ramp,heating.dt
    on = first = offered = delivered = vapor = 0.
    low, high, above = r.bar, 0., 0.
    steps = int((ramp+heating.hold)/dt)
    assert steps*dt == ramp+heating.hold and ramp>0
    for i in range(1,steps+1):
        elapsed = i*dt
        t = c.cold+(hot-c.cold)*min(1,elapsed/ramp)
        result = state(t,0 if heating.instant else dt,c,r,solids,nc,nw,heating.rate)
        solids, cc, ww, pc, pw = result
        if not on and nc-cc>1e-9:
            on,first = elapsed,t-273.15
        if nc-cc>1e-9:
            low = min(low,pc)
            high = max(high,pc)
            if pc >= 9.:
                above += nc-cc
        delivered += nc-cc
        vapor += nw-ww
        nc,nw = cc,ww
        if elapsed <= ramp:
            offered = delivered
    assert abs(start_c-delivered-sum(solids[:2])-r.void*pc/(10*R*hot))<1e-7
    assert abs(start_w-vapor-solids[2]-r.void*pw/(10*R*hot))<1e-7
    return dict(on_s=on,on_C=first,by_ramp=offered,delivered=delivered,vapor=vapor,
                left=nc,water_left=nw,end_pc=pc,end_pw=pw,
                min_pc=low,max_pc=high,above=above)


def repeat(c,r,heating,limit=100,eps=.0002,trace=False):
    """Recycle the whole residual. Zero initial loading and free perfect inert rejection."""
    nc = nw = 0.
    row = {}
    for cycle in range(1,limit+1):
        contact = replace(c,initial=nc,retained=nw,cp=c.cp+.075*nw)
        cold = uptake(contact) if nc < sum(equilibrium(1.,c.cold)) else None
        if not cold:
            return 'no_cut',cycle,{}
        row = discharge(c,r,heating,nc+cold['q'],nw+cold['water'])
        row.update(q=cold['q'], water=cold['water'], ads_s=cold['seconds'],
                   err_C=row['left']-nc,err_W=row['water_left']-nw)
        if trace:
            print(cycle, *(f'{row[k]:.5f}' for k in ('q','water','delivered','vapor','left','water_left','err_C','err_W')),flush=True)
        if max(abs(row['err_C']),abs(row['err_W']))<eps:
            assert abs(row['q']-row['delivered'])<eps
            assert abs(row['water']-row['vapor'])<eps
            return 'closed',cycle,row
        nc,nw = row['left'],row['water_left']
    return 'unresolved',limit,row


def experiments():
    """Only compare like-for-like kiln rows. Other streams are controls."""
    base = Bed()
    hold = Heating()
    wet = Release(void=2.125)
    for p,t,ua in [(9,140,2862),(11,135,11448),(15,140,11448),(19,145,11448),(25,140,11448)]:
        for void in (2.125,.425):
            for duration in (60,180,300,600):
                yield 'kiln', Bed(ua=ua),Release(bar=p,temp=t,void=void),Heating(hold=duration)
    for duration in (90,120,240,420,900,1800):
        yield 'hold',base,wet,Heating(hold=duration)
    for ramp in (60,120,600,1200):
        yield 'ramp',base,wet,Heating(ramp=ramp)
    for w in (0.,.013,.02,.04):
        yield f'cooled_{w:g}',Bed(water=w,co2=.3075*(1-w)/.9405),wet,hold
    for w,co2 in ((.02,.18),(.04,.22),(.15,.18)):
        tail = min(w,saturation(313.15))
        yield f'other_{w:g}', Bed(water=tail,co2=co2*(1-tail)/(1-w)),wet,hold
    yield 'fast_limit',base,wet,Heating(instant=True)
    yield 'slow_release',base,wet,Heating(rate=.5)
    yield 'fast_release',base,wet,Heating(rate=2.)
    yield 'slow_water',Bed(kw=.001),wet,hold
    yield 'water_affinity',Bed(wet_shift=2.5),wet,hold
    yield 'wet_CO2',Bed(cold_shift=1.5),replace(wet,co_shift=1.5),hold
    yield 'strong_hot',base,replace(wet,co_shift=1.5),hold
    yield 'higher_lift',base,replace(wet,iso=85.),hold
    yield 'lower_lift',base,replace(wet,iso=50.),hold
    yield 'Sips',base,replace(wet,anchor=0),hold
    yield 'anchor_120',base,replace(wet,anchor=120),hold
    yield 'mesh_half',Bed(cells=24,dt=2.),wet,Heating(dt=4.)
    yield 'mesh_double',Bed(cells=96,dt=.5),wet,Heating(dt=1.)
    yield 'mesh_four',Bed(cells=192,dt=.25),wet,Heating(dt=.5)


def experiment_table():
    keys = 'on_s on_C by_ramp delivered vapor left water_left end_pc end_pw q water ads_s err_C err_W'.split()
    header = 'tag P_bar T_C V_L_kg ua ramp hold status cycle'.split()+keys
    with (HERE/'release.csv').open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(header)
        for tag,c,r,t in experiments():
            status,i,row = repeat(c,r,t,limit=130)
            writer.writerow([tag,r.bar,r.temp,r.void,c.ua,t.ramp,t.hold,status,i]+
                            [f'{row[k]:.8f}' if row else '' for k in keys])
            f.flush()


if __name__ == '__main__':
    experiment_table()
