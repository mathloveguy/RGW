"""Staged latent heat recovery from a rotary steam purge, kg-CO2 basis."""
import csv
from math import exp
from pathlib import Path

HERE = Path(__file__).resolve().parent
R, MC, MW = 8.314462618, 44.0095, 18.01528  # kJ/kmol/K, kg/kmol
P = 1.013  # bar
CD, CA, CV = 40., 29., 35.    # CO2, inert gas, water vapour, kJ/(kmol K)
CL = (419.17-104.83)/75      # liquid water, kJ/(kg K)
LAT = 2243.1                 # kJ/kg at 105 C
HIGH = 2256.4+5*CV/MW        # vaporize at 100 C, then superheat 5 K
FULL = HIGH+75*CL
HEAT, POWER = 3.5, 30.
# Supplement Table S6, same row only. CO2, N2+O2, total H2O in %, T, thermal,
# blower+motor, vapor compressor, recovered-case thermal in MJ/kg CO2.
ROWS = {
    'HR1': (8.39,.23,91.39,91.4,11.68,.331,.228,8.86),
    'HR3': (9.52,.28,90.20,93.7,12.96,.389,.544,8.71),
    'HRAE2': (36.78,.34,62.88,96.7,3.76,.128,.312,2.06),
    'HRAE3': (28.94,.19,70.87,90.1,4.50,.152,.384,2.12),
    'HRAE4': (23.40,.11,76.49,89.8,4.36,.147,.373,2.14),
}


def sat(c):
    t = c+273.15
    a = 1-t/647.096
    return 220.64*exp(647.096/t*(-7.85951783*a+1.84408259*a**1.5-11.7866497*a**3
                                +22.6807411*a**3.5-15.9618719*a**4+1.80122502*a**7.5))


def dew(p):
    lo,hi = 0.,110.
    for _ in range(40):
        t = (lo+hi)/2.
        if sat(t)>p:
            hi = t
        else:
            lo = t
    return hi


def unit_cost(thermal,electric):
    return thermal*HEAT+electric*POWER/3.6


def cycle(case, stages, sorting=None, efficiency=.85):
    co, inert, water, temp, base, aux, ref_w, ref_q = ROWS[case]
    d = (1+inert/co)/MC
    cd = (CD+CA*inert/co)/MC
    wet = water/co/MC
    steam = base*1000/FULL
    w = min(wet,d*sat(temp)/(P-sat(temp)))
    drop = (wet-w)*MW
    loads = [(temp,drop)]
    # Tuple: initial dry kmol, dry heat capacity, vapor kmol, T, wet compressor.
    streams = [(d,cd,w,temp,True)]
    if sorting:
        a,b = sorting  # late fraction of dry gas and vapor respectively
        late = dew(P*b*w/(b*w+a*d))
        early = temp-(late-temp)*(a*cd+b*w*CV)/((1-a)*cd+(1-b)*w*CV)
        if early<dew(P*(1-b)*w/((1-b)*w+(1-a)*d)) or early<30:
            return None
        streams = [(d*a,cd*a,w*b,late,True),
                   (d*(1-a),cd*(1-a),w*(1-b),early,False)]
    work = hot = peak = found = left = superheat = 0.
    low = []
    # Feedwater steps 25 -> 30 -> 40 ... -> 100 C, minimum approach 5 K.
    levels = [105.,95.,85.,75.,65.,55.,45.,35.,30.]
    def cool(d,cd,w,temp,p):
        nonlocal found
        for end in levels:
            if temp<=end:
                continue
            v = min(w, d*sat(end)/(p-sat(end))) if p>sat(end) else w
            # At each boundary separate all newly condensed liquid.
            hv = LAT+(CV/MW-CL)*(end-105)
            low.append((end,(cd+w*CV)*(temp-end)+hv*MW*(w-v)))
            loads.append((end,(w-v)*MW))
            found += (w-v)*MW
            temp,w = end,v
        return w
    def compress(t,d,c,p,q):
        nonlocal work,peak
        rise = (t+273.15)*((q/p)**(R*d/c)-1)/efficiency
        work += c*rise
        peak = max(peak,t+rise)
        return t+rise
    hot_mass = 0.
    for dry, cp, v, t, wet_path in streams:
        p = P
        if wet_path:
            for end in stages:
                c = cp+v*CV
                t = compress(t,dry+v,c,p,end)
                if t<110 or end<=sat(105):
                    return None
                v2 = min(v,dry*sat(105)/(end-sat(105)))
                m = MW*(v-v2)
                superheat += c*(t-110)
                hot += LAT*m+c*(t-105)
                loads.append((105.,m))
                hot_mass += m
                v,t,p = v2,105.,end
        v = cool(dry,cp,v,t,p)
        if p<3.:
            t = compress(30.,dry+v,cp+CV*v,p,3.)
            v = cool(dry,cp,v,t,3.)
        left += v*MW
    for t,m in loads:
        for end in levels:
            if t>end:
                low.append((end,m*CL*(t-end)))
                t = end
    assert abs(drop+hot_mass+found+left-wet*MW)<1e-9
    # Highest cold interval first. Allow external heat for any shortfall.
    unused = 0.
    preheat = 0.
    for high,lower in zip(levels,levels[1:]):
        unused += sum(amount for t,amount in low if t==high)
        credit = min(steam*CL*(high-lower),unused)
        preheat += credit
        unused -= credit
    assert superheat >= min(hot/HIGH,steam)*5*CV/MW
    useful = min(hot,steam*HIGH)+preheat
    heat = base-useful*.001
    power = aux+work*.001
    co_fraction = co/(co+inert)
    x = [co_fraction*ni/(ni+vi) for ni,_,vi,_,_ in streams]
    return dict(case=case,stages=' '.join(str(s) for s in stages),
                late_dry=sorting[0] if sorting else 1.,late_steam=sorting[1] if sorting else 1.,
                late_yCO2=x[0],early_yCO2=x[-1],
                late_C=streams[0][3],early_C=streams[-1][3],eta=efficiency,
                supply_kg=steam,total_water_kg=wet*MW,drops_kg=drop,
                vapor_kg=w*MW,hot_condensate_kg=hot_mass,cold_condensate_kg=found,
                residual_vapor_kg=left,peak_C=peak,
                compressed_MJ=work*.001,high_MJ=hot*.001,preheat_MJ=preheat*.001,
                external_MJ=heat,power_MJ=power,USD_t=unit_cost(heat,power),
                paper_USD_t=unit_cost(ref_q,aux+ref_w),
                before_USD_t=unit_cost(base,aux))


def measured():
    # Figure S7 C,D, group 11. Axis endpoints in pixels of SI image54.png.
    pgc = (938-587)/(938-574.5)
    recovery = (938-722)/(938-574.5)
    pr = .4*(937-618)/(937-541)
    motor = (937-746)/(937-541)
    heat = 50*(937-755)/(937-541)
    rate = 42*pr/24
    supply = 78*60/1000
    print('Fig S7',recovery, pgc,pr,motor,heat,rate,supply/rate,unit_cost(heat,motor))
    feed420 = 844*(101.3-.62*100*sat(29.5))/R/(273.15+29.5)*420e-6*MC
    print('420 ppm kg/h inlet, target output at 74.5%',feed420,feed420*.745)
    print('steam ledger MJ/kg at ambient feedwater',
          supply*(FULL+(25-29.5)*CL+1.6*CV/MW)/rate*.001)
    # Condense enough vapor at or above 90 C to preheat all fresh water.
    duty = supply*CL*(85-29.5)
    need = duty/2282.5
    residual = rate/MC/pgc*MW*sat(90)/(P-sat(90))
    gain = duty/1000/rate*HEAT
    print('duty W, condensate, residual, threshold kg/h, fraction of steam, saved USD/t,'
          ' extra W ceiling to save $5/t before capital',
          duty/3.6,need,residual,need+residual,(need+residual)/supply,
          gain,1000*(gain-5)/POWER*rate)
    print("90% effective heat transfer threshold kg/h",need/.9+residual)


if __name__=='__main__':
    measured()
    reference = cycle("HRAE3",(3.,))["external_MJ"]
    lo, hi = .8, .9
    for _ in range(30):
        mid = (lo+hi)/2
        crossing = cycle("HRAE3",(1.8,3.),(.15,mid))
        if crossing['external_MJ'] < reference:
            hi = mid
        else:
            lo = mid
    print('HRAE3 thermal crossover in [.8,.9], 15% dry gases late',
          {k:crossing[k] for k in ('late_steam','early_yCO2','late_yCO2','early_C','late_C')})
    rows = []
    for case in ROWS:
        for stages in [(3.,),(1.8,3.)]:
            rows.append(cycle(case,stages))
        for beta in (.8,.9):
            for efficiency in (.85,.65):
                rows.append(cycle(case,(1.8,3.),(.15,beta),efficiency))
        for beta in (.8,.9):
            rows.append(cycle(case,(3.,),(.15,beta)))
    with (HERE/'recovery.csv').open('w',newline='') as stream:
        out = csv.DictWriter(stream,rows[0],lineterminator='\n')
        out.writeheader()
        for r in rows:
            out.writerow({k:round(v,6) if isinstance(v,float) else v for k,v in r.items()})
