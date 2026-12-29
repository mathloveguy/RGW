"""One cost boundary applied to the previous 64 annual process records."""
from pathlib import Path
from dataclasses import dataclass,asdict,replace
import os,csv,sys,math
HERE=Path(__file__).resolve().parent
LAB=HERE.parent
SKY=Path(os.getenv('AIR_STUDY',LAB.parent/'sky'))
sys.path.insert(0,str(LAB/'costbase'))
from accounts import charge
MW=.0440095
DENSE=61.99102695
TARGET=100000.
def read(path):
    with open(path) as f:return list(csv.DictReader(f))
def save(name,rows):
    rows=list(rows)
    fields=list(dict.fromkeys(k for r in rows for k in r))
    with open(HERE/name,'w',newline='') as f:
        w=csv.DictWriter(f,fields,lineterminator='\n')
        w.writeheader()
        for r in rows:w.writerow({k:format(v,'.11g') if isinstance(v,float) else v for k,v in r.items()})
def val(x):return {k:(v if k in ('site','arm','status') else (float(v) if v else None)) for k,v in x.items()}
def records():
    hardware=read(SKY/'assembled'/'hardware.csv')
    quotes=read(SKY/'assembled'/'quotes.csv')
    assert len(hardware)==len(quotes)==64
    for i,(a,b) in enumerate(zip(hardware,quotes)):
        h=val(a);q=val(b)
        typ=q['arm'];ref=typ in ('single','split')
        assert q['site']==h['site'] and q['status']=='pass' and q['k']==h['rate']
        assert ref==(h['type']<0) and int(h['n'])==int(q['cycles'])
        assert abs(h['residual'])<1.e-4
        kg=MW*h['credit']
        kwh=1./(3.6*kg)
        duty=sum(h[s] for s in ['warm','hold','gap_heat','cold_duty'])/(1000*kg)
        shaft=h['vacuum']*kwh
        fan=h['fan']*kwh
        dense=DENSE*h['delivered']/h['credit']
        hp=(h['track06']+h['gap_heat']+h['cold_duty'])*kwh
        power=fan+shaft/(.60 if ref else .70)+dense/(.70 if ref else .75)
        assert max(abs(q['power']-power),abs(q['heat']-duty),abs(q['track']-hp-power),
                   abs(q['kg_kg_y']-.9*kg))<2.e-5
        yield dict(id=i,arm=typ,site=q['site'],rate=q['k'],eligible_kg_kg=kg,ref=ref,
            hours_air=h['exposure'],cycles=h['n'],air_m3_t=1000*h['volume']/kg,
            recovery=q['recovery'],purity=q['dry'],water_kg_t=h['W']*.01801528*1000/kg,
            heater_peak_W_10g=h['peak_W'],vac_peak_L_min_10g=h['peak_Lmin'],
            inlet_high_kPa={'single':4.5,'split':12.}.get(typ,6.),
            start_t=h['start_min'],min_t=h['dip_min'],
            panel_kg_m2=q['kg_m2_y']/q['kg_kg_y'],fan_original=fan,ideal_vac=shaft,
            ideal_dense=dense,track_kWh=hp,heat_GJ=duty,power_original=power)
ACC={r['account']:float(r['installed_2025']) for r in read(LAB/'costbase'/'rev_installed.csv') if r['case']=='1-EB'}
TS={int(r['pipeline_miles']):float(r['TS_2025_USD_t']) for r in read(LAB/'costbase'/'transport.csv')
       if r['route']=='dedicated' and r['CO2_t_y']=='100000'}
FACT={(x['scenario'],x['pair']):float(x['USD_kg']) for x in read(LAB/'factory'/'factory.csv')}
KP=next(r for r in read(LAB/'energy'/'korea_bills.csv') if r['case']=='flat90' and r['plan']=='III')
KBASE=float(KP['net_USD_MWh'])
KDEMAND=KBASE*float(KP['demand_KRW'])/float(KP['supply_KRW'])
def crf(r,n):return r/(1-(1+r)**(-n))
@dataclass(frozen=True)
class Plant:
    case:str='engineering'
    availability:float=.85
    net_product:float=.995
    years:int=25
    wacc:float=.08
    fan_eff:float=.65
    extra_Pa:float=65.
    vacuum_eff:float=.55
    compression_eff:float=.60
    hp_ratio:float=1.22
    heat_delivery:float=.90
    cooling_kWh_GJ:float=5.5
    cooling_m3_GJ:float=.49
    effluent:float=2.4
    drying_kWh:float=12.
    heat_extra:float=.13
    grid_eff:float=.965
    load_factor:float=.62
    headroom:float=1.35
    spare:float=.05
    tray_fill:float=.25
    manifold:float=1.
    contact:float=1.
    fan_cost:float=1.
    vacuum_cost:float=1.
    pump_USD_kW:float=620.
    tube_USD_m2:float=28.
    filter_USD_air:float=380.
    post:float=8
    media_USD:float=9.7080889693
    scenario:str='cast'
    cycle_life:int=16000
    shelf_y:float=5.
    levy:float=1.0
    labor_multiplier:float=1.07406
    extra_monitoring:float=3.
    embodied_kg_t:float=15.
    media_kg_kg:float=12.
BASE=Plant()
STRESS=replace(BASE,case='adverse',availability=.78,net_product=.98,wacc=.11,
    extra_Pa=180.,fan_eff=.60,vacuum_eff=.45,compression_eff=.54,hp_ratio=1.5,
    heat_delivery=.83,cooling_kWh_GJ=8.,cooling_m3_GJ=.65,drying_kWh=18.,
    grid_eff=.94,load_factor=.48,headroom=1.7,spare=.10,tray_fill=.10,
    pump_USD_kW=1050.,tube_USD_m2=50.,filter_USD_air=650.,post=12,
    cycle_life=6000,shelf_y=2.,media_USD=18.,levy=1.50,embodied_kg_t=45.,media_kg_kg=30.)
LEAN=replace(BASE,case='cost_down',availability=.90,net_product=.999,wacc=.05,
    fan_eff=.72,extra_Pa=25.,vacuum_eff=.68,compression_eff=.70,hp_ratio=1.05,
    heat_delivery=.95,cooling_kWh_GJ=3.,cooling_m3_GJ=.38,drying_kWh=6.,
    grid_eff=.98,load_factor=.78,headroom=1.20,spare=.03,tray_fill=.50,
    manifold=.5,contact=.7,fan_cost=.7,vacuum_cost=.5,pump_USD_kW=365.,
    tube_USD_m2=12.,filter_USD_air=240.,post=6,scenario='cast_lean',media_USD=7.64,
    cycle_life=30000,shelf_y=7.,levy=.75,extra_monitoring=1.,embodied_kg_t=10.,media_kg_kg=8.)
RUNS=(BASE,LEAN,STRESS)
MARKETS={'US':(85.10,5.3764648472,365.004549095),
         'Daejeon':(KBASE,18.1635811623,417.30)}
