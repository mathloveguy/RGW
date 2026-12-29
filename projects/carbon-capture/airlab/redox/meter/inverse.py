"""N5-dGA worksheet reconciliation, transfer-function witnesses and test precision.
Needs only Python 3, the adjacent traces.py reader and the public source workbook.
No raw measurement arrays are exported.
"""
from pathlib import Path
from math import exp, log, sqrt
import csv
import hashlib
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent))
from traces import DIGEST, sheet, xy, clip, XC, VM, MASS, XW

V25 = 8.314462618 * 298.15 / 101.325
K = 1000 * XC / V25                    # mmol/min at 1 L/min actual
KW = 1000 * XW / V25
MC, MW = 44.0095, 18.01528
DRY, WET = 2.93, 6.57
WATER = .13 * WET * MC / MW

def save(name, rows):
    rows = list(rows)
    with (HERE / (name+'.csv')).open('w', newline='', encoding='utf8') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k:format(v,'.11g') if isinstance(v,float) else v
                             for k,v in row.items()})

def series(c,k,lo,n):
    return [float(c[k+str(i)]) for i in range(lo,lo+n)]

def match(a,aux):
    for label,ct,cz,st,sz,n in [('dry','A','B','A','B',16),('wet','A','C','F','G',16),
                                 ('3D clock','Y',None,'F',None,20)]:
        x=series(a,ct,5,n-1)
        t=series(aux,st,5,n-1)
        z=series(a,cz,5,n-1) if cz else []
        y=series(aux,sz,5,n-1) if sz else []
        # Interval assuming nearest .1 s and .01 min/g, not weighing uncertainty.
        low=max((u-.05)/(v+.005)/.06 for u,v in zip(t,x))
        high=min((u+.05)/(v-.005)/.06 for u,v in zip(t,x))
        yield dict(pair=label,nonzero_knots=n-1,
                   max_fraction_error=max((abs(p-q) for p,q in zip(z,y)),default=''),
                   inferred_mg=sum(v*u for u,v in zip(t,x))/sum(v*v for v in x)/.06,
                   low_mg=low,high_mg=high,
                   last_clock_s=t[-1],last_if_65mg_s=x[-1]*60*MASS)

def accumulate(t,z,delay,release):
    g=[0.]
    for i in range(1,len(t)):
        y=(z[max(0,i-1-delay)]+z[max(0,i-delay)])/2
        g.append(g[-1]+(t[i]-t[i-1])*(y if release else 1-y))
    return g

def replay(a,aux):
    for release in (False,True):
        n,first=(22,24) if release else (20,4)
        t=series(a,'Y',first,n)
        for wet in (False,True):
            z=series(a if release else aux, ('PR' if release else 'BG')[wet],4,n)
            q=series(a,'AA' if wet else 'Z',first,n)
            for vm in (V25,VM):
                gain=1000*XC/vm*(-.01 if release else 1)
                for delay in (0,1):
                    g=accumulate(t,z,delay,release)
                    errors=[q[0]+gain*u-r for u,r in zip(g[1:],q[1:])]
                    yield dict(stage='release' if release else 'uptake',humid=int(wet),
                        molar_L=vm,lag_rows=delay,n=len(errors),
                        match_to_half_last_digit=sum(abs(e)<.005 for e in errors),
                        max_abs_mol_kg=max(map(abs,errors)),
                        rms_mol_kg=sqrt(sum(e*e for e in errors)/len(errors)),
                        last_q_mol_kg=gain*g[-1]+q[0],displayed_last_q=q[-1])

def balance(a):
    def area(x):
        return sum((t-s)*(1-(y+z)/2) for (s,z),(t,y) in zip(x,x[1:]))
    for endpoint in ('cut95','last_plotted'):
        data=[xy(a,'A','B',16),xy(a,'A','C',16),xy(a,'AM','AN',151)]
        d,h,w=[area(clip(r,.95) if endpoint=='cut95' else r) for r in data]
        for D,H in [(DRY,WET),(3.09,6.27)]:
            W=.13*H*MC/MW
            ratio=W*XC/(D*XW)
            b0=d-D*(h-d)/(H-D)             # dry and wet constraints only
            b=(w-ratio*d)/(1-ratio)        # dry and water constraints
            k=D/(d-b)
            shift=H/k+b-h
            yield dict(endpoint=endpoint,D=D,H=H,W=W,area_dry=d,area_wet=h,area_water=w,
                       carbon_only_common_blank=b0,required_ratio=H/D,
                       max_ratio_common_blank=(h-w)/(d-w),fit_blank_if_wet_lags=b,
                       K_if_wet_lags=k,wet_additional_min_g=shift,
                       extra_s_65mg=shift*.065*60,extra_s_37p4mg=shift*.0374*60)

def grid_test(data):
    # Candidate denominator in 0.1 %RH steps, through the 100% scale.
    for name,points in data.items():
        def score(n):
            return max(abs(y-round(y*n)/n) for t,y in points)
        best=min(range(1,1001),key=score)
        for n in (best,800):
            yield dict(stage=name,n=len(points),denominator=n,
                       match_within_000055=sum(abs(y-round(y*n)/n)<=.000055 for t,y in points),
                       worst_fraction_error=score(n),implied_peak_RH_pct=n*max(y for t,y in points)/10)

def water_trials(data):
    pts=data['uptake']
    # High inventory. Piecewise linear breakthrough with instrument treated as instant.
    rt=[(t,min(y,1.)) for t,y in pts]
    assert all(y<=z for (_,y),(_,z) in zip(rt,rt[1:]))
    area=sum((t-s)*(1-(y+z)/2) for (s,z),(t,y) in zip(rt,rt[1:]))
    yield dict(case='instant',tau_min_g=0,first_level='',second_level='',
               water_mol_kg=area*KW,max_error=max(abs(j-k) for (_,j),(_,k) in zip(pts,rt)),
               tau_s_65mg=0,tau_s_37p4mg=0)
    # Same humidity signal, low inventory. Three parallel sharp fronts feed a common lag.
    early=.438
    t1,t2=3.06,39.48
    middle=1-(WATER/KW-(1-early)*t1)/(t2-t1)
    for tau in (5.,6.25,6.5,6.75,8.):
        def g(t):
            return 1-exp(-max(t,0)/tau)
        def pred(t):
            return early*g(t)+(middle-early)*g(t-t1)+(1-middle)*g(t-t2)
        yield dict(case='three_fronts',tau_min_g=tau,first_level=early,second_level=middle,
                   water_mol_kg=KW*((1-early)*t1+(1-middle)*(t2-t1)),
                   max_error=max(abs(y-pred(t)) for t,y in pts),
                   tau_s_65mg=tau*.065*60,tau_s_37p4mg=tau*.0374*60)

def release_bound(points):
    # Ignore the zero marker at switching. Give the blank full pre-switch saturation.
    d=[(0.,1.)]+points[1:]
    for rh in (.80,.74):
        for err_RH in (0.,.025,.05):
            err=err_RH/rh
            # Zero input is the fastest possible fall of a first-order detector.
            upper_tau=min((t-s)/log((x-err)/(y+err)) for (s,x),(t,y) in zip(d,d[1:])
                          if x>y+2*err)
            upper_delay=min(t for t,y in d if y>1+err)
            low_area=sum((t-s)*max(0.,min(x,y)-err) for (s,x),(t,y) in zip(d,d[1:]))
            for vm in (V25,VM):
                k=10*XW*rh/.8/vm
                # Integrate u = y + tau dy/dt. Ignore late release after the trace ends.
                W=k*max(0.,low_area-upper_delay-upper_tau)
                yield dict(reference_RH=rh,assumed_abs_RH_error=err_RH,
                       molar_L=vm,tau_ceiling_min_g=upper_tau,delay_ceiling_min_g=upper_delay,
                       area_floor_min_g=low_area,release_W_floor=W,
                       excess_vs_claim_W=W-WATER,
                       excess_if_extraneous_mg_65mg=(W-WATER)*MASS*MW,
                       max_mL_min_if_W_claim=10*WATER/W)

def measurement():
    for m in (65.,37.4):
        # m and bounds in mg, molar carbon uncertainty in micromol.
        dm,dweigh,dn=(.10,.10,5.5) if m==65. else (.05,.05,3.)
        low=m-dm
        eC=(dn+7*dm)/low
        eW=(dweigh*1000+MC*dn+10*MW*dm)/(MW*low)
        t=m*1273.9/1000
        yield dict(dry_mass_mg=m,mass_error_mg=dm,net_gain_error_mg=dweigh,
                   carbon_error_umol=dn,qC_error=eC,qW_error=eW,
                   minimum_mass_for_C01_W035_mg=dm+max((dn+7*dm)/.1,
                     (dweigh*1000+MC*dn+10*MW*dm)/(MW*.35)),
                   duration_min=t,ppm_offset_if_no_other_carbon_error=dn*V25/t,
                   clock_s_if_no_other_carbon_error=dn*.06/K,
                   clock_s_for_W01=.1*m*.06/KW,water_target_mg=WATER*m*MW/1000)

if __name__=='__main__':
    path=Path(sys.argv[1])
    if hashlib.sha256(path.read_bytes()).hexdigest()!=DIGEST:
        raise ValueError('Unexpected workbook. Confirm release and columns.')
    with ZipFile(path) as f:
        a,s10=sheet(f,2),sheet(f,13)
    assert a['A1']=='Figure 3A' and s10['A1']=='Figure S10A'
    d={'uptake':xy(a,'AM','AN',151),'release':xy(a,'AT','AU',113)}
    save('clock',match(a,s10))
    save('carbon',replay(a,s10))
    save('common',balance(a))
    save('grid',grid_test(d))
    save('water',water_trials(d))
    save('release',release_bound(d['release']))
    save('precision',measurement())
