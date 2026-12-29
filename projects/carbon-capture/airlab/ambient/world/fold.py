"""Coupled dry hydraulics and wet gas counterdiffusion for a pleated contactor."""
from math import exp, log, sinh, sqrt, tanh
from fibre import (CUT, RATE, STRUCTURE, FILL, VOLUME, AREA_MASS, REF_SPEED,
                   POWER, WATER, gaswork, events)
from weather_io import R, P_ATM, MC, MW, CAPTURE, traces, output

MU=1.85e-5          # Pa s, fixed approximation
RHO=1.18            # kg/m3
D=.001              # m Fiban sheet
SHIFT=300.          # Pa water pressure head over 80% saturation
LIP=CUT-SHIFT       # Pa CO2 at channel mouth
MAX_VOLUME=.012     # m3/kg for the transport stress
HEADER=.00035       # m3/kg
AIR_END=250.        # Pa residual inert
SHEET=.15           # USD/m2 extra incremental internal support
RESIST=1000.        # Pa per m/s, to measure
PRICE_H=27.05       # USD/MWh heat, illustrative
GAPS=(.5,.75,1.,1.25,1.5,2.,2.5,3.)

def binary(k):
    # NIST TN 2279. CO2-H2O dilute gas. Return cD, mol/(m s).
    d0=1.e-4*exp(-10.298-180.060/k+1.597*log(k))
    return d0*P_ATM/(R*k)

def allowance(k, ps, q, w, multiplier=1.):
    """Permitted half-channel length squared / gap, in metres."""
    p=CUT+.8*ps
    j=multiplier*AREA_MASS/(2*3600.)
    jc=j*q
    jw=j*(w+MAX_VOLUME*(p-LIP)/(R*k))
    assert jw>jc
    shift=p*jc/(jw-jc)
    total=binary(k)/(jw-jc)*log((CUT+shift)/(LIP+shift))
    return total-D/(2*.20)  # add a worst-case 0.5-mm in-sheet path at 0.2 D_gas

def hydraulics(gap,length,resistance=RESIST):
    gamma=length*sqrt(12*MU/(gap**3*resistance))
    worst=gamma/sinh(gamma)
    peak=gamma/tanh(gamma)
    core=resistance*(peak+gamma*gamma)
    inertial=.5*RHO*2.*(2*length/gap)**2
    return worst, peak, core, inertial

def dew(p):
    from weather_io import sat
    lo,hi=273.15,330.
    for _ in range(23):
        mid=(lo+hi)*.5
        if sat(mid)<p: lo=mid
        else: hi=mid
    return hi

def prepare(a, displacement=None):
    out=[]
    for b in events(a,header_shift=SHIFT,displacement=displacement):
        h=a[b['stop']]
        d=a[b['start']]
        gross=b['released_C']+b['void_C']
        dw=b['charge_water']-b['void_C']*.80*h.ps/CUT
        v=b['face_m_s']
        s=AIR_END/d.p
        pw=.80*h.ps+SHIFT
        returned=45.*dw-60.*gross
        dt=h.k-dew(pw)
        qsrc=44.*(dw+gross*pw/LIP)
        # Wet duty attributable to free volume depends on total void. Keep its linear coefficient.
        qvol=44.*(pw-SHIFT-CUT*pw/LIP)/(R*h.k)
        out.append(dict(matches=returned, vap_src=qsrc, vap_correction=qvol,
                        UA=.8*returned/(3.6*dt), gross=gross,air_C=b['feed_C'],dp1=v*b['air_m3'],dp2=v*v*b['air_m3'],
                        c_m3=CUT/(R*h.k), w_m3=(pw-SHIFT)/(R*h.k), netwater=dw,
                        inert_m3=AIR_END/(R*d.k), vacuum_J_m3=d.p*(1-s+s*log(s))/.50,
                        cap=gaswork(h.k,LIP,pw), speed=v,
                        heat=b['extra_heat_kJ'],budget1=allowance(h.k,h.ps,gross,dw)))
    return out

def reduce(a, displacement=None):
    seq=prepare(a,displacement)
    if not seq:
        return
    def total(k):
        return sum(r[k] for r in seq)
    return dict(n=len(seq), in_C=total('air_C'), gross=total('gross'), c_m3=total('c_m3'),
                moves=total('w_m3'), water=total('netwater'),vacuum=total('vacuum_J_m3'),
                c_price=sum(r['cap']*r['gross'] for r in seq),
                v_price=sum(r['cap']*r['c_m3'] for r in seq),
                budget=min(r['budget1'] for r in seq),
                peak=max(r['speed'] for r in seq), dp1=total('dp1'),dp2=total('dp2'),
                dry_gap=total('heat'), evap=total('vap_src'),evap_corr=total('vap_correction'),
                returns=total('matches'),peak_UA=max(r['UA'] for r in seq),
                max_inert=max(r['inert_m3'] for r in seq), min_gross=min(r['gross'] for r in seq),
                max_c=max(r['c_m3'] for r in seq))

def design(x,gap_mm,length_mm,ends=2,peak=2.,resist=RESIST,sheet=SHEET,front=STRUCTURE):
    if x is None:
        return
    s,l=gap_mm/1000,length_mm/1000
    ratio=l/(s+D) if s else 1.
    vol=VOLUME+HEADER+s/(D*FILL)
    assert vol<=MAX_VOLUME
    low,high,linear,quad=hydraulics(s,l,resist) if s else (1.,1.,resist,0.)
    effective=x['budget']/peak - D/(2*.20)*(1.-1./peak)
    eta_length=(l/ends)**2/s if s else 0.
    v=x['peak']/low
    pure=1/(1+vol*x['max_inert']/(x['min_gross']-vol*x['max_c']))
    carbon=x['gross']-x['c_m3']*vol
    recovery=carbon*low/x['in_C']
    speed=high*v
    re=4*RHO*l*v/MU
    passes=eta_length<=effective and pure>=.995 and recovery>=CAPTURE and speed<=REF_SPEED and re<1000
    t=carbon*MC/1000
    k_comp=(x['c_price']-vol*x['v_price'])/carbon
    k_ev=vol*x['vacuum']/(3.6e6*t)
    k_fan=(linear*x['dp1']/low**2+quad*x['dp2']/low**3)/(.65*3.6e6*t)
    water=(x['water']+x['moves']*vol)*MW/(1000*t)
    media=.30/(5*t)
    p_face=RATE*front/(AREA_MASS*ratio*t)
    p_sheet=RATE*sheet/(AREA_MASS*t)
    utility=(k_comp+k_ev+k_fan)*POWER/1000+water*WATER
    heat=x['dry_gap']/(3600*t)*PRICE_H/1000
    wet0=(x['evap']+vol*x['evap_corr'])/(3600*t)*PRICE_H/1000
    wet8=wet0-.8*x['returns']/(3600*t)*PRICE_H/1000
    assert wet8>0
    return dict(n=x['n'], gap_mm=gap_mm, depth_mm=length_mm, ends=ends, peak_factor=peak,
                sheet_resistance=resist, area_ratio=ratio, gas_L_kg=vol*1000,
                mass_kg_face_m2=AREA_MASS*ratio, kg_kg_y=1000*t,kg_face_m2_y=1000*t*ratio*AREA_MASS,
                low_over_mean=low, peak_over_mean=high, max_local_m_s=speed,
                max_Pa=linear*v+quad*v*v, max_Re=re, recovery=recovery, purity_lower=pure,
                wet_allowed_m=effective, wet_requested_m=eta_length,
                wet_pass=int(eta_length<=effective), pass_all=int(passes),
                comp_kWh_t=k_comp, pump_kWh_t=k_ev, fan_kWh_t=k_fan,
                water_m3_t=water, utilities_USD_t=utility, fill_USD_t=media,
                face_USD_t=p_face, sheet_USD_t=p_sheet,
                dry_heat_stress_USD_t=heat, wet_unmatched_stress_USD_t=wet0,
                wet_matched_stress_USD_t=wet8, UA_matched_W_K_kg=x['peak_UA'],
                component_USD_t=utility+media+p_face+p_sheet)

def choose(train, ends=2, peak=2.):
    # Protect the worst relative change across every 2023 site passing the flat inventory gate.
    viable=[]
    for s in GAPS:
        for k in range(4,55):
            l=k*.5
            if l<=s+1:
                continue
            rows=[design(x,s,l,ends,peak) for x,base in train]
            if all(r['pass_all'] for r in rows):
                worst=max(r['component_USD_t']/base for r,(x,base) in zip(rows,train))
                viable.append((worst,s,l))
    return min(viable) if viable else None

def replay():
    import csv
    from weather_io import HERE
    with (HERE/'fibre.csv').open() as f:
        flat={r['series']:r for r in csv.DictReader(f) if r['passes_inventory']=='1'}
    data=[(meta,reduce(a)) for meta,a in traces() if meta['series'] in flat]
    train=[(x,float(flat[meta['series']]['component_USD_t'])) for meta,x in data if meta['year']==2023]
    selections=[]
    for ends,peak in ((2,2.),(1,2.),(2,4.)):
        choice=choose(train,ends,peak)
        if not choice:
            continue
        loss,s,l=choice
        selections.append(dict(ends=ends,peak=peak,relative_worst_2023=loss,gap_mm=s,depth_mm=l))
    base=selections[0]
    assert (base['ends'],base['peak'])==(2,2.)
    rows=[]
    for meta,x in data:
        old=flat[meta['series']]
        for name,s,l,ends,peak,resist in [
              ('matched flat',0.,0.,2,2.,RESIST),
              ('selected',base['gap_mm'],base['depth_mm'],2,2.,RESIST),
              ('one end',base['gap_mm'],base['depth_mm'],1,2.,RESIST),
              ('rapid vapor',base['gap_mm'],base['depth_mm'],2,4.,RESIST),
              ('easy flow',base['gap_mm'],base['depth_mm'],2,2.,500.),
              ('high resistance',base['gap_mm'],base['depth_mm'],2,2.,3000.),
              ('deep',1.,40.,2,2.,RESIST)]:
            d=design(x,s,l,ends,peak,resist,SHEET if s else 0.)
            cost=float(old['component_USD_t'])
            diff=cost-d['component_USD_t']
            room=(SHEET if s else 0.)+diff*d['kg_kg_y']*AREA_MASS/(1000*RATE)
            rows.append(dict(**meta, trial=name, flat_USD_t=cost,**d,
                             savings_USD_t=diff,max_sheet_USD_m2=room,
                             flat_dry_heat_stress_USD_t=float(old['dry_heat_gap_GJ_t'])*PRICE_H/3.6))
    output('pleat.csv',rows)
    output('choice.csv',selections)

if __name__=='__main__':
    replay()
