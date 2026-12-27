"""Screen the 66 bar proposal against published fixed loadings. Run with Python 3.10+."""
import sys
from itertools import product
from math import exp, log
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'humid/model'))
from front import Bed, R, coefficients
from release import Release, interpolate
from linked import Link, calibrate, mixture
from staged import CO2, H2O, Q, split, tail
from temperatures import FUG, prepare

COLD, HOT, Z = 307.15, 418.15, .0352
DRY = FUG[145,66]
# Model sensitivity at z mol water per mol CO2 in CO2 + water gas.
WET, FW = 57.65985, 1.78390
LIFT = R/(1/COLD-1/HOT)
# Milner et al. SI Table S3. Magnitudes of differential enthalpy (kJ/mol)
# and entropy (J/mol/K) in table order at 1 mol CO2 per kg.
REFERENCE = [(100,228), (96,227), (84,186), (82,203), (79,187), (76,185),
             (74,204), (71,167), (63,161), (52,146), (49,141), (40,128)]


def sections():
    d = prepare(66,Z,12)[0]
    args = Z,True,CO2-d['feed_co2'],d['gross'],d['tail_water']
    return d,args,(0,)+split(12,95,*args)[1]


def conditions():
    _,args,cuts = sections()
    print('cumulative cut %, CO2 bar, minimum dry lift kJ/mol, paired entropy J/mol/K')
    heat = 0.
    for i,j in zip(cuts,cuts[1:]):
        p = tail(j,*args)[0]
        h = R*log(DRY/(.64*p))/(1/COLD-1/HOT)
        heat += h*(j-i)/95
        print(j, round(p,6), round(h,3), round(1000*(h/HOT + R*log(DRY/.8)),3))
    assert abs(heat-61.85530939)<1e-6
    return tail(0,*args),tail(95,*args)


def water_heat(margin=.64,index=1):
    """Constant z in each section. Index 0 or 1 selects cold inlet or outlet."""
    _,args,cuts = sections()
    return sum((b-a)*LIFT*log(FW/(margin*tail(cuts[i+index],*args)[1]))
               for i,(a,b) in enumerate(zip(cuts,cuts[1:])))/95


def variable_water(h,scale=45.):
    """Minimum exhaust water allowing a separate hot composition per section."""
    d,_,cuts = sections()
    w0 = w = d['tail_water']+Z*CO2*d['gross']*.95
    for i,j in zip(cuts,cuts[1:]):
        dry = 1-H2O-CO2+d['feed_co2']-CO2*d['gross']*j/100
        captured = CO2*d['gross']*(j-i)/100
        # Generous upper bound pW <= w / dry, all CO2 removed before water.
        # Require fW >= scale*z and fW <= pW*exp(h/LIFT) for release.
        # Thus w' >= w*max(0,1-captured*exp(h/LIFT)/(dry*scale)).
        w *= max(0.,1-captured*exp(h/LIFT)/(dry*scale))
    return w/(w+dry)*1.e6, (w0-w)/(.95*CO2*d['gross'])


def water():
    print('first / last equilibrium water heat, kJ/mol')
    _,args,_ = sections()
    print(*[LIFT*log(FW/tail(i,*args)[1]) for i in (0,95)])
    for margin in (1.,.64):
        print('margin, average H from section inlets or outlets',margin,
              water_heat(margin,0),water_heat(margin,1))
    print('fW/z lower bound, heel ppmv and max z at 47 kJ/mol, H needed at 2000 ppmv')
    for scale in (40.,45.,50.):
        lo,hi = 40.,60.
        assert variable_water(lo,scale)[0]>2000>variable_water(hi,scale)[0]
        for _ in range(60):
            mid = (lo+hi)/2
            if variable_water(mid,scale)[0]>2000:
                lo = mid
            else:
                hi = mid
        print(scale,*variable_water(47.,scale),hi)
    assert 5476 < variable_water(47.)[0] < 5477


def heos():
    """Optional property check. A forced gas branch cannot certify phase stability."""
    import CoolProp
    import CoolProp.CoolProp as CP
    state = CP.AbstractState('HEOS','CO2&Water')
    state.specify_phase(CP.iphase_gas)
    def gas(z):
        state.set_mole_fractions([1/(1+z), z/(1+z)])
        state.update(CP.PT_INPUTS,66e5,HOT)
        return state.fugacity(0)/1e5, state.fugacity(1)/1e5
    fc,fw = gas(Z)
    low = min(gas(i/10000)[1]/(i/10000) for i in range(1,1001))
    print('CoolProp version, fC, fW, sampled min fW/z (bar)',CoolProp.__version__,fc,fw,low)
    assert abs(fc-WET)<.001 and abs(fw-FW)<.001 and low>45


def pairs():
    print('index, H, S, 34 C, 40 C, 145 C (f bar), temperature for wet header (C)')
    fh = []
    for idx,(h,s) in enumerate(REFERENCE,1):
        f = [exp((s/1000-h/t)/R) for t in (COLD,313.15,HOT)]
        needed = h/(s/1000-R*log(WET))-273.15
        print(idx,h,s,*[f'{x:.6g}' for x in f],round(needed,2))
        fh.append(f[-1])
    assert max(fh) < WET and max(fh[:-1]) == fh[6]
    p40 = exp((.204-74/313.15)/R)
    print('dmpn, 40 C fixed, H=73..75 kJ/mol, projected 145 C fugacity bar',
          *[p40*exp(h/R*(1/313.15-1/HOT)) for h in (73,75)])
    for press in (WET,DRY):
        print('dmpn target f bar, needed constant H from 1 bar at 100 C, kJ/mol',
              press, R*log(press)/(1/373.15-1/HOT))


def sorbate(rich,lean):
    print('dmpn inlet and tail (bar)',rich,lean)
    for link in (Link(), calibrate(3,2,47), calibrate(3,2,60)):
        print('link m,H',link.m,link.binding)
        qc,qw = mixture(*rich,COLD,link,coefficients(COLD))[:2]
        qt = mixture(*lean,COLD,link,coefficients(COLD))[0]
        print('rich qC, qW, lean-end qC (mol/kg)',qc,qw,qt)
        print('anchor, shift H, residual qC dry, qC wet, qW wet, wet CO2 swing, dry f at qC=.58')
        for anchor,iso in ((0,0.),(100,71.5),(120,71.5),(100,50.),(100,85.)):
            cfg = Release(bar=66,temp=145,anchor=anchor,iso=iso)
            pars = interpolate(HOT,Bed(),cfg)
            def dry(f):
                return mixture(f,0.,HOT,link,pars)[0]
            qh,wh = mixture(WET,FW,HOT,link,pars)[:2]
            lo,hi = 0.,DRY
            for _ in range(65):
                mid = (lo+hi)/2
                if dry(mid) <= 3.-Q:
                    lo = mid
                else:
                    hi = mid
            assert abs(dry(lo)-(3.-Q)) < 1e-8 and qc-qh < 1.38
            print(anchor,iso,*[round(v,5) for v in (dry(DRY),qh,wh,qc-qh,lo)])


def fit(t,p):
    """Fit apparent log-pressure against inverse temperature, anchor in bar."""
    x = [1/(v+273.15) for v in t]
    y = [log(v) for v in p]
    xm,ym = sum(x)/len(x),sum(y)/len(y)
    m = sum((a-xm)*(b-ym) for a,b in zip(x,y))/sum((a-xm)**2 for a in x)
    return -R*m,exp(ym+m*(1/HOT-xm)),ym-m*xm,m


def milner():
    """Read Fig. S7 independently at prescribed loadings. No error model implied."""
    # Native 1280 x 621 image. q=(523.7-y)/121.1. At 40,50,60 C
    # read center of black interpolation. At 75 C read center of point train.
    for q,x in ((.49,[662,724,788,869]),(.58,[667,731,793.5,875]),(1.,[680,744.5,807.5,891.5])):
        p = [10**((u-970)/171.2) for u in x]
        print('dmpn q, f40,50,60,75 bar',q,*[round(v,6) for v in p])
        t = [40,50,60,75]
        if q == .49:
            t.append(100)
            p.append(1.)  # Section 6 at 100 C.
        for i in range(3,len(t)+1):
            h,f,*_ = fit(t[:i],p[:i])
            points = [fit(t[:i],[v*10**(e/171.2) for v,e in zip(p,errors)])[1]
                      for errors in product(*[(-2,2),(-2,2),(-2,2),(-4,4),(0,)][:i])]
            print('last C, H, f145, pixel-only range',
                  *[round(v,3) for v in (t[i-1],h,f,min(points),max(points))])
            if q == 1 and i == 3:
                assert abs(h-74)<1 and abs(f-25.815)<1
        print('75-145 C isostere H for wet header',R*log(WET/p[3])/(1/348.15-1/HOT))


def branches():
    # Siegelman et al. 2022. Native pixel coordinates in Fig. 5a and Fig. S22,
    # first pixel (0,0). Open circles bracket the queried loadings.
    des = [[(465,559),(473,524),(480,483)], [(610,551),(615,520),(619,491)],
           [(695,564),(699,545),(705,509),(712,482)]]
    def interp(line,q):
        y = 621.5-q*129.8
        for (x0,y0),(x1,y1) in zip(line,line[1:]):
            if y0 >= y >= y1:
                return x0+(x1-x0)*(y-y0)/(y1-y0)
        raise ValueError('Unbracketed point')

    def results(label,t,x,zero,step):
        p = [10**((u-zero)/step) for u in x]
        h,f,b,m = fit(t,p)
        stress = [fit(t,[v*10**(eps/step) for v,eps in zip(p,dx)])[1]
                  for dx in product((-2,2),repeat=len(x))]
        print(label, 'readings bar', *[round(v,6) for v in p],
              'H, hot f, ±2 px sensitivity min/max', *[round(v,3) for v in (h,f,min(stress),max(stress))])
        return b,m
    for q,x in ((.58,[283.5,347,398,511.5]), (1.,[278.5,343,396,519])):
        print('ee-2 fixed loading (mol/kg)',q)
        a,s = results('uptake',[30,40,50,75],x,503,165.5)
        b,t = results('release',[25,40,50],[interp(line,q) for line in des],895,229)
        cross = (s-t)/(b-a)-273.15
        assert 50 < cross < 145
        last = 10**((x[-1]-503)/165.5)
        print('apparent branch inversion (C), projected release T at .30 bar',cross,t/(log(.3)-b)-273.15)
        print('uptake 75-145 C H needed to avoid inversion at wet f, then with margin',
              *[R*log(f/last)/(1/348.15-1/HOT) for f in (WET,WET/.8)])


if __name__ == '__main__':
    rich,lean = conditions()
    water()
    if '--heos' in sys.argv:
        heos()
    pairs()
    milner()
    sorbate(rich,lean)
    branches()
