"""Periodic coadsorption stress with isothermal equilibrium blowdown at 140 C."""
import csv
from math import exp, expm1, log1p
from paths import HERE
from dataclasses import replace
from front import R, WATER, Bed, coefficients, saturation, uptake, ldf
from linked import Link, calibrate, COLD, release, unary



def initial(nc,nw,link):
    """Equilibrate the recycled gas and sorbate as one solid inventory after cooling."""
    if not nc and not nw:
        return 0.,0.,0.,0.
    def at(z):
        delta, slope = link.effect(z,COLD)
        a,k,n,b,h,r = coefficients(COLD)
        k *= exp(delta)
        lo,hi = 0.,1.
        for _ in range(45):
            pc=(lo+hi)/2
            x,y = (k*pc)**n,(h*pc)**r
            qa,qb = a*x/(1+x), b*y/(1+y)
            if qa+qb > nc:
                hi=pc
            else:
                lo=pc
        w = unary(z,COLD)[0]
        return qa,qb,w,qa*slope
    lo, hi = 0.,saturation(COLD)
    for _ in range(45):
        z=(lo+hi)/2
        state = at(z)
        if sum(state[2:])>nw:
            hi=z
        else:
            lo=z
    assert abs(sum(state[:2])-nc)<1.e-7
    assert abs(sum(state[2:])-nw)<1.e-7
    return state


def transfer(old,fc,fw,inert,tin,bed,link,ua):
    """Implicit gas composition using a 2D Newton iteration on pressure fractions."""
    a,b,u,l,t,pc,pw = old
    aa,ab = ldf(t,bed.dt,bed.porosity,bed.diameter)
    aw = -expm1(-bed.dt*bed.kw)
    nc,nw = fc+aa*a+ab*b, fw+aw*u+aa*l
    A,k,n,B,h,r = coefficients(t)
    d = link.b*exp(link.binding/R*(1/t-1/COLD))
    sf = 1000*exp(47/R*(1/t-1/COLD))
    sat = saturation(t)
    pc,pw = max(1.e-18,min(pc,nc/(inert+nc))),max(1.e-18,min(pw,nw/(inert+nw),sat))
    for count in range(144):
        xi = (d*pw)**link.nu
        factor = exp(link.m/link.nu*log1p(xi))
        slope = link.m*xi/(1+xi)
        x,y = (pc*k*factor)**n,(pc*h)**r
        qa,qb = A*x/(1+x),B*y/(1+y)
        ql = slope*qa
        z = pw*sf
        w,dw = WATER[-1][1],0.
        for (p0,w0),(p1,w1) in zip(WATER,WATER[1:]):
            if z<=p1:
                dw = (w1-w0)/(p1-p0)
                w = w0+(z-p0)*dw
                break
        den = 1-pc-pw
        flow = inert/den
        c_error = flow*pc + aa*qa+ab*qb-nc
        w_error = flow*pw + aa*ql+aw*w-nw
        liquid = -w_error if pw>=sat and w_error<=0 else 0.
        if max(abs(c_error),abs(w_error+liquid)) < 2.e-12:
            break
        # Diagonal gas terms and symmetric sorbate block in log pressures.
        da = aa*n*qa/(1+x)
        cc = flow*(1+pc/den)+(da+ab*r*qb/(1+y))/pc
        cross = flow*pc*pw/den+slope*da
        ww = flow*(1+pw/den)+aw*dw*sf+(da*slope*slope+aa*ql*link.nu/(1+xi))/pw
        if liquid:
            dc, ds = c_error/cc,0.
        else:
            det = cc*ww-cross*cross/(pc*pw)
            assert det>0
            dc = (ww*c_error-cross/pw*w_error)/det
            ds = (cc*w_error-cross/pc*c_error)/det
        scale = max(1.,dc/(.96*pc),ds/(.96*pw),(-dc-ds)/(.96*den))
        if count>5 and max(abs(c_error),abs(w_error+liquid))>1.e-6:
            scale = max(scale,2.0,abs(dc)/(pc*.22),abs(ds)/(pw*.22))
        pc -= dc/scale
        pw = min(sat,pw-ds/scale)
    else:
        raise ArithmeticError((pc,pw,c_error,w_error,old,nc,nw,inert))
    da,db,du,dl = aa*(qa-a),ab*(qb-b),aw*(w-u),aa*(ql-l)
    heat = bed.hc*(da+db)+47*du+link.binding*dl+43*liquid
    cg = .032*(inert+fc+fw)
    new = t+(heat+cg*(tin-t)+ua*(COLD-t))/(bed.cp+ua+cg)
    return ((a+da,b+db,u+du,l+dl,new,pc,pw),flow*pc,flow*pw,new,liquid)


def load(bed,link):
    """As in front.uptake, with the linked water flux relaxing with chemical CO2."""
    start = initial(bed.initial,bed.retained,link)
    cells = [(*start,COLD,.01,.003)]*bed.cells
    dt,n = bed.dt,bed.cells
    feed = 100*dt*n/(R*COLD*bed.bulk*bed.tau)
    x,y = feed*bed.co2, feed*bed.water
    inert = feed-x-y
    ua = bed.ua*dt/1000/bed.bulk
    loss = water = drain = 0.
    peak = COLD
    last = None
    for i in range(1,int(8*n/x)+2):
        a,b,t = x,y,COLD
        for j,cell in enumerate(cells):
            cells[j],a,b,t,liquid = transfer(cell,a,b,inert,t,bed,link,ua)
            drain += liquid
            peak = max(peak,t)
        loss += a
        water += b
        err = i*x*(1-bed.goal)-loss
        if err>=0:
            last = i,err,water,drain
        elif last:
            amount = sum(row[0]+row[1] for row in cells)/n-bed.initial
            uptake_w = sum(row[2]+row[3] for row in cells)/n-bed.retained
            assert abs((i*x-loss)/n-amount)<1.e-7
            assert abs((i*y-water-drain)/n-uptake_w)<1.e-7
            j,de,w,l = last
            f = de/(de-err)
            return dict(q=(j+f)*x*bed.goal/n,water=((j+f)*y-w-l-f*(b+drain-l))/n,
                        seconds=(j+f)*dt,peak=peak-273.15)
        elif i*dt>4*bed.tau:
            return None
    raise ArithmeticError('missing breakthrough')


def loop(bed,link,bar,limit=420,eps=.00005,verbose=False,start=(0.,0.)):
    c,w = start
    row = {}
    for it in range(1,limit+1):
        b = replace(bed,initial=c,retained=w,cp=bed.cp+.075*w)
        q = load(b,link)
        if not q:
            return 'no_cut',it,row
        start_c,start_w = q['q']+c,q['water']+w
        out = release(start_c,start_w,link,bar)
        if out.get('err',0)>1.e-6:
            out = release(start_c,start_w,link,bar,step_bar=.001)
            if out.get('err',0)>1.e-6:
                out = release(start_c,start_w,link,bar,step_bar=.0001)
            assert out.get('err',0)<1.e-5, out
        if out['status']=='liquid':
            return 'liquid',it,row
        dc = q['q']-out['delivered']
        dw = q['water']-out['vapor']
        c,w = c+dc,w+dw
        row = dict(left=c,retained=w,err_C=dc,err_W=dw,**q,**out)
        if verbose:
            print(it,*(round(row[k],5) for k in ('q','water','left','retained','initial_bar','delivered','err_C','err_W')),flush=True)
        if (abs(dc)<min(eps,.0005*out['delivered']) and out['delivered']>.001
                and abs(dw)<min(eps,.002*out['vapor'])):
            assert out['err']<1.e-5
            return 'closed',it,row
    return 'unresolved',limit,row


def cases():
    # Feed moisture control at constant dry CO2/inert ratio. Non-kiln rows use
    # measured endpoints as separate comparators, with condensation at 40 C.
    for n in (24,48):
        base = Bed(dt=48/n,cells=n)
        for p in (9.,10.5):
            for nu,h in ((0,47),(2,35),(2,47),(2,60),(3,47),(3,60)):
                yield 'raw',base,p,nu,h
    base = Bed()
    for bar in (9.,10.5):
        for h in (47.,60.):
            for water in (.002,.006,.00925,.013,.02,.04):
                yield 'limited',replace(base,water=water,co2=.3075*(1-water)/.9405),bar,2,h
            for water,c in ((.02,.18),(.04,.22),(.15,.18)):
                z = min(saturation(COLD),water)
                yield 'field',replace(base,water=z,co2=c*(1-z)/(1-water)),bar,2,h
            for ua in (11448,45792):
                yield 'transfer', replace(base,ua=ua),bar,2,h
    for bar in (9.,10.5):
        for h in (47.,60.):
            for water in (.0595,.00925):
                yield 'fine',Bed(cells=96,dt=.5,water=water,co2=.3075*(1-water)/.9405),bar,2,h


def main():
    reference = Bed(initial=.9153,retained=1.28219)
    first,second = load(reference,Link()),uptake(reference)
    for k in ('q','water','seconds','peak'):
        assert abs(first[k]-second[k])<1.e-7
    keys = ('tag n water_in co2_in ua bar nu H result cycles q water seconds peak '
            'initial_bar initial_pc delivered vapor final_pc min_pc left retained err_C err_W').split()
    with (HERE/'coupled.csv').open('w',newline='') as out:
        writer = csv.DictWriter(out,keys,lineterminator='\n',extrasaction='ignore')
        writer.writeheader()
        for tag,b,bar,nu,h in cases():
            link = calibrate(3,nu,h) if nu else Link()
            result,it,row = loop(b,link,bar)
            # Only converged deliveries are eligible for comparison.
            x = dict(tag=tag,n=b.cells,water_in=b.water,co2_in=b.co2,ua=b.ua,bar=bar,
                     nu=nu,H=h,result=result,cycles=it,**(row if result=='closed' else {}))
            writer.writerow({k:round(v,9) if isinstance(v,float) else v for k,v in x.items()})
            out.flush()


if __name__=='__main__':
    main()
