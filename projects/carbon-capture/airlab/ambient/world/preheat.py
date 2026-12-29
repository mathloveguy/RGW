"""Indirect sensible preheating and fixed-temperature water swing. Heat availability is a sensitivity."""
import csv
from math import log
from weather_io import HERE, traces, output, Hour, sat, R, X, MW, MC
from fibre import events, AREA_MASS, POWER, RATE, WATER
from fold import reduce, design, SHIFT, dew, PRICE_H

# Indicative incremental allowances. No supply agreement implied.
RECUP=.80
PINCH=2.        # K at either end and relative to dew
HX_DROP=30.     # Pa, two streams together
HX_PRICE=5.     # USD per square metre of frontal area, installed
CP_BED=3.       # kJ/(K kg resin), including an illustrative frame
BAD=Hour(-999.,0.,0.,0.)

def state(h,c,ps):
    if not (5.<=h.c<=c):
        return BAD
    return Hour(c,h.rh*h.ps/ps,h.p,ps)

def sensible(h,d,ev,low):
    dry=ev['feed_C']/(X*low)
    pw=d.rh*d.ps
    wi=dry*pw/(h.p-pw)
    water=max(0.,ev['evaporated_water'])
    wo=wi+water
    exit_dry=dry-ev['capture_C']
    dew_p=h.p*wo/(wo+exit_dry)
    cold=.0291*dry+.0336*wi
    hot=.0291*exit_dry+.0336*wo
    dt=d.k-h.k
    assert dt>=0 and dew_p<d.ps
    if dt<=PINCH:
        return cold*dt,0.,0.,0.
    q=min(RECUP*min(cold,hot)*dt,cold*(dt-PINCH),hot*(dt-PINCH),
          hot*(d.k-dew(dew_p)-PINCH))
    if q<=0:
        return cold*dt,0.,0.,0.
    a,b=dt-q/cold,dt-q/hot
    mean=a if abs(a-b)<1.e-7 else (a-b)/log(a/b)
    area=q/(3.6*mean)
    # Charge both pressure drops at the larger warm gas volume.
    volume=(exit_dry+wo)*R*d.k/h.p
    fan=volume*HX_DROP/.65
    return cold*dt-q,q,area,fan

def run(meta,a,c,params,displacement=None):
    if c:
        ps=sat(273.15+c)
        seq=[state(h,c,ps) for h in a]
    else:
        seq=a
    data=reduce(seq,displacement)
    info={**meta,'treatment':str(c) if c else 'ambient','slots':0,'valid':0}
    if not data:
        return info
    spec=design(data,*params)
    low=spec['low_over_mean']
    v=spec['gas_L_kg']/1000
    t=spec['kg_kg_y']/1000
    face=AREA_MASS*spec['area_ratio']
    metrics=dict(preheat=0.,heat_saved=0.,bed=0.,liquid=0.,dry=0.)
    peak_ua=exhaust_fan=tail_w=prime=product=0.
    previous=-5
    last=None
    for ev in events(seq,header_shift=SHIFT,displacement=displacement):
        i,j=ev['start'],ev['stop']
        d,r=seq[i],seq[j]
        air_reheat,recovered,ua,fan=sensible(a[i],d,ev,low)
        peak_ua=max(peak_ua,ua)
        exhaust_fan+=fan
        metrics['preheat']+=air_reheat
        metrics['heat_saved']+=recovered
        # After an idle period, reset to the dry hour's ambient. Pay positive heat only.
        start=last if previous+1==i else a[i].k
        dry_w=tail_w-ev['evaporated_water']
        metrics['bed']+=(CP_BED+.0753*tail_w)*max(d.k-start,0.)
        metrics['bed']+=(CP_BED+.0753*dry_w)*max(r.k-d.k,0.)
        metrics['dry']+=max(0.,45.*ev['evaporated_water']-60.*ev['capture_C'])
        if last is None:
            # Prime once with liquid for this sensitivity instead of ambient water.
            prime=dry_w
            metrics['liquid']+=prime*(44.+.0753*(d.k-a[i].k))
        dw=ev['wet_inventory']-dry_w
        dose=dw+.80*r.ps*v/(R*r.k)
        metrics['liquid']+=.0753*dose*(r.k-a[j].k)
        product+=ev['released_C']+ev['void_C']-5000.*v/(R*r.k)
        last,previous,tail_w=r.k,j,ev['wet_inventory']
    assert abs(product*MC/1000-t)<1.e-9
    components={key+'_MWh_t':value/(3.6e6*t) for key,value in metrics.items()}
    wet=spec['wet_matched_stress_USD_t']/PRICE_H
    total=wet+sum(value for key,value in components.items() if key!='heat_saved_MWh_t')
    kwh=exhaust_fan/(3.6e6*t)
    frame=HX_PRICE*RATE/(t*face) if c else 0.
    ancillary=kwh*POWER/1000+prime*MW*WATER/(1000*t)
    subtotal=spec['component_USD_t']+ancillary
    return dict(**{**info,'slots':spec['n'],'valid':spec['pass_all']}, recovery=spec['recovery'],
                purity_lower=spec['purity_lower'], kg_kg_y=spec['kg_kg_y'], kg_face_m2_y=t*1000*face,
                water_m3_t=spec['water_m3_t']+prime*MW/(1000*t),
                **components, wet_MWh_t=wet, heat_MWh_t=total, HX_fan_kWh_t=kwh,
                max_UA_HX_W_K_kg=peak_ua, max_UA_wet_W_K_kg=spec['UA_matched_W_K_kg'],
                basic_USD_t=subtotal, trial_HX_USD_t=frame,
                trial_heat_USD_t=total*PRICE_H, trial_total_USD_t=subtotal+frame+total*PRICE_H,
                trial_without_recup_USD_t=subtotal-kwh*POWER/1000+(total+components['heat_saved_MWh_t'])*PRICE_H)

def choose(rows):
    # Compare direct incoming-air heating with recuperation. Prices and choices fixed in 2023.
    choices={}
    for r in rows:
        if r['year']!=2023 or not r['valid'] or r['treatment']=='ambient':
            continue
        site=r['station']
        candidate=min((r['trial_total_USD_t'],r['treatment'],'recuperator'),
                      (r['trial_without_recup_USD_t'],r['treatment'],'bypass'))
        if site not in choices or candidate<choices[site]:
            choices[site]=candidate
    plain={r['series']:r for r in rows if r['treatment']=='ambient' and r['valid']}
    for r in rows:
        design=choices.get(r['station'],(None,'none','none'))
        if design[1]!=r['treatment']:
            continue
        r['plan']=design[2]
        if not r['valid']:
            continue
        recup=r['plan']=='recuperator'
        val=r['trial_total_USD_t'] if recup else r['trial_without_recup_USD_t']
        r['plan_USD_t']=val
        r['plan_MWh_t']=r['heat_MWh_t']+(0. if recup else r['heat_saved_MWh_t'])
        if r['series'] in plain:
            ref=plain[r['series']]
            saving=ref['trial_total_USD_t']-val
            extra=r['plan_MWh_t']-ref['heat_MWh_t']
            r['vs_ambient_USD_t']=saving
            r['extra_heat_MWh_t']=extra
            r['room_per_face_USD_m2']=r['kg_face_m2_y']*saving/(1000*RATE)
            if extra:
                r['heat_price_at_parity_USD_MWh']=PRICE_H+saving/extra
    return rows

if __name__=='__main__':
    with (HERE/'choice.csv').open() as f:
        pick=next(csv.DictReader(f))
    params=float(pick['gap_mm']),float(pick['depth_mm'])
    rows=[run(meta,a,c,params) for meta,a in traces() for c in (None,25,35,45)]
    output('preheat.csv',choose(rows))
