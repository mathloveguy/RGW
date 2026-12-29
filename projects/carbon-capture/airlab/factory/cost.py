"""Factory screen in 2025 USD. Every path pays for solvent loss, labor and capital."""
from pathlib import Path
from dataclasses import dataclass,asdict,replace
import csv,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'sites'))
from design import bill,AMINE,DESIGN
def save(name,rows):
    rows=list(rows)
    keys=list(dict.fromkeys(k for row in rows for k in row))
    with open(HERE/name,'w',newline='') as f:
        w=csv.DictWriter(f,keys,lineterminator='\n')
        w.writeheader()
        for r in rows:w.writerow({k:format(v,'.11g') if isinstance(v,float) else v for k,v in r.items()})
def crf(r,n):return r/(1-(1+r)**(-n))
@dataclass(frozen=True)
class Factory:
    code:str='cast'
    carrier:float=0. # Positive means purchase finished precursor per kg dry.
    vbc:float=15.
    usable_vbc_fraction:float=.90
    precursor_yield:float=.85
    graft_scheme:str='proposal'
    E:float=2.32
    P:float=12.
    G:float=22.
    amine_charge:float=5. # eq per original Cl
    amine_recovery:float=.95 # fraction of excess, free-base equivalent
    acn:float=12. # kg circulated per dry kg precursor
    acetone:float=6.
    wash_water:float=35.
    acn_recovery:float=.98
    acetone_recovery:float=.96
    passed:float=.90
    packaging:float=.90
    power:float=85.1 # $/MWh
    heat:float=5.3764648472 # $/GJ purchased useful
    installed:float=16. # million, per million nominal kg/yr before QC
    positions:float=4.
    utilization:float=.85
    rate:float=.08
    life:int=20
    margin_on_cost:float=.15
    waste:float=1.40 # $/kg solvent and organic discard
    kWh:float=3.0 # local mixing, vacuum drying and handling
    fresh_water:float=1.80 # $/m3
    treatment:float=5.00 # $/m3
    solvent_MJ:float=3.5
    drying_MJ:float=18. # per kg pre-QC medium
BASE=Factory()
BUY=replace(BASE,code='buy_proxy',carrier=6.76,installed=10.,positions=3.,acetone=0.,kWh=2.,drying_MJ=12.)
LEAN=replace(BASE,code='cast_lean',vbc=4.97,E=1.78,P=6.,G=7.,precursor_yield=.89,
    amine_charge=3.,amine_recovery=.99,acn=6.,acetone=3.,wash_water=20.,acn_recovery=.995,
    acetone_recovery=.99,passed=.97,packaging=.40,installed=8.,positions=2.,utilization=.92,
    margin_on_cost=.08,waste=.70,kWh=1.5,solvent_MJ=1.75,drying_MJ=10.)
HIGH=replace(BASE,code='cast_stress',vbc=63.,usable_vbc_fraction=.99,precursor_yield=.79,
    E=5.17,P=45.,G=100.,amine_charge=10.,amine_recovery=.85,acn=40.,acetone=12.,
    acn_recovery=.94,acetone_recovery=.90,wash_water=65.,passed=.72,
    graft_scheme='difficult',installed=35.,positions=6.,utilization=.75,life=15,
    rate=.11,packaging=1.6,waste=2.5,solvent_MJ=6.,kWh=7.,drying_MJ=36.)
CASES=(BASE,BUY,LEAN,HIGH)
def make(a,pair,*,handles=.213,monomers=(4.579,.257,.173),reactive_mass=.15262):
    # The optional input supplies feed masses and kg of reactive monomer per mol of C-Cl.
    b=bill(handles,pair,a.graft_scheme)
    unit=b['finished_kg']*a.passed
    # Mass per kg of accepted product
    m=dict(precursor=1/unit,diam=b['diamine_kg']/unit,frame=b['added_frame_kg']/unit,
           base=b['NaOH_kg']/unit,salt=b['NaCl_kg']/unit,formed_water=b['formed_water_kg']/unit,
           discard=1/a.passed-1,acn=a.acn/unit,acetone=a.acetone/unit,water=a.wash_water/unit)
    m['used_diamine']=a.amine_charge*b['mol_Cl']*AMINE[pair]/unit
    m['lost_diamine']=(m['used_diamine']-m['diam'])*(1-a.amine_recovery)
    m['lost_acn']=m['acn']*(1-a.acn_recovery)
    m['lost_acetone']=m['acetone']*(1-a.acetone_recovery)
    m['makeup_diamine']=m['diam']+m['lost_diamine']
    # Casting feed. Avoid paying for monomers twice when buying dry precursor.
    n=0. if a.carrier else m['precursor']/5.009/a.precursor_yield
    assert abs(sum(monomers)-5.009)<1.e-6
    m.update(vbc=monomers[0]*n,dvb=monomers[1]*n,styrene=monomers[2]*n,span=1.339*n,initiator=.05009*n,
             brine=18.6*n,off_spec_feed=5.009*n*(1-a.precursor_yield))
    if not a.carrier:
        assert m['vbc']*a.usable_vbc_fraction*.03545/reactive_mass>=handles*m['precursor']
    assert abs(m['precursor']+m['diam']+m['base']+m['frame']-
                (1+m['discard']+m['salt']+m['formed_water']))<.0003
    kg_org=m['lost_acn']+m['lost_acetone']+m['lost_diamine']+m['discard']+m['off_spec_feed']+m['span']+m['initiator']
    water=m['water']+m['brine']*.9824
    heat=(a.solvent_MJ*m['acn']+1.8*m['acetone']+3.5*(m['used_diamine']-m['diam'])+
          a.drying_MJ/a.passed+.12*water)/1000.
    el=a.kWh/a.passed
    flow=1e6*a.utilization*a.passed
    cost=dict(wall=a.carrier*m['precursor'],vbc=m['vbc']*a.vbc,
        other_wall=m['dvb']*2.139+m['styrene']*.927+m['span']*5.15+
                   m['initiator']*12.+m['brine']*.0176*.45,
        graft=m['makeup_diamine']*getattr(a,pair),alkali=m['base']*.86,frame=m['frame']*7.,
        solvent=m['lost_acn']*1.93+m['lost_acetone']*1.12,
        disposal=kg_org*a.waste+.25*(m['salt']+.0176*m['brine'])+
                 (water*a.fresh_water+(water+m['formed_water'])*a.treatment)*.001,
        heat=heat*a.heat,power=el*a.power/1000,shipping_and_QA=a.packaging)
    cash=sum(cost.values())
    plant=a.installed*1e6
    direct=a.positions*8760.*41*1.07406*1.30
    cost.update(labor_admin=1.25*direct/flow,
                maintenance_tax_insurance=(.0076*1.25+.0114+.02)*plant/flow,
                capital=plant*1.20*crf(a.rate,a.life)/flow)
    cost.update(working_capital=(cash+(direct/flow))*60/365*a.rate,
                closure=.05*plant/(1+a.rate)**a.life*crf(a.rate,a.life)/flow)
    cost.update(supplier_markup=sum(cost.values())*a.margin_on_cost)
    m.update(organic_waste=kg_org,useful_GJ=heat,electric_kWh=el,
            direct_utility_kgCO2e=heat*59.2268534171+el*.365,
            kg_y=flow,processing_kg_h=flow/(8760*a.utilization))
    m['ACN_m3_h']=m['acn']*m['processing_kg_h']/786.
    m['bath_m3_min']=m['ACN_m3_h']*12/.75
    m['wall_volume_m3_h']=m['processing_kg_h']/a.passed/220
    m['wall_m2_h']=m['wall_volume_m3_h']/.0002
    m['dry_basis_kg_per_m2']=.0002*220
    label=dict(scenario=a.code,pair=pair)
    return dict(**label,**m),dict(**label,USD_kg=sum(cost.values()),sites=b['accessible'],**cost)
def life():
    for a in CASES:
        for pair in 'EPG':
            m,k=make(a,pair)
            for t,(C,*_) in DESIGN.items():
                for f in [1.,.75,.50]:
                    g=C*.0440095*f
                    for life in [5000,16000,50000]:
                        yield dict(scenario=a.code,pair=pair,target=t,site_count_enough=int(k['sites']>=C),
                            delivered_fraction=f,cycles=life,kg_CO2_per_kg_cycle=g,price=k['USD_kg'],
                            duty_t_per_kg=g*life/1000,media_USD_t=1000*k['USD_kg']/g/life,
                            utility_only_media_kgCO2e_t=1000*m['direct_utility_kgCO2e']/g/life,
                            max_price_if_5_budget=g*life*5/1000,cycles_if_5_budget=1000*k['USD_kg']/g/5,
                            cycles_if_1_budget=1000*k['USD_kg']/g)
if __name__=='__main__':
    pairs=[make(a,pair) for a in CASES for pair in 'EPG']
    save('recipe.csv',map(asdict,CASES))
    save('inventory.csv',(x for x,y in pairs))
    save('factory.csv',(y for x,y in pairs))
    save('lifetime.csv',life())
    save('tornado.csv',(dict(input=k,setting=v,pair=p,price=make(replace(BASE,**{k:v}),p)[1]['USD_kg'])
        for p in 'EPG' for k in asdict(BASE) if k not in ('code','graft_scheme','carrier','usable_vbc_fraction')
        for v in sorted({getattr(s,k) for s in [BASE,LEAN,HIGH]})))
