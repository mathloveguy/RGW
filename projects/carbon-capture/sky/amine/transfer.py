"""Generate hourly predictions with control settings locked on the independent grid."""
import csv, sys
from pathlib import Path
from collections import Counter, defaultdict
from dataclasses import replace
from score import YR, MW, DENS, CRF, BASE, RESEARCH, DENSE, gate, save

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'climate'))
from window import weather

CAL=8784
DEPTH={'A':.012,'B':.010}
KEYS=['one','two','three','var']


def core(t,rh):
    return 15<=t<=35 and .2<=rh<=.8


def inputs(out,small=False):
    with open(out,'w') as f:
        panel=[row for row in weather() if 5<=row[2]<=45 and .05<=row[3]<=.95]
        # Split the file into four mechanism blocks and put the main one first.
        for v in [1,2,0,3]:
            for inside in [True,False]:
                for site,h,t,r,p in panel:
                    if core(t,r)!=inside:continue
                    if small and h%367:continue
                    for fixed in [0,1]:
                        print(site,h,v,fixed,t,round(r,7),round(p/1000,6),
                              28,10,.05,.0003,1.,file=f)
        print(len(panel),'hours including station alternatives')


if __name__=='__main__' and sys.argv[1]=='inputs':
    inputs(sys.argv[2],'--small' in sys.argv)

def solved(path,count=289912):
    rows=0
    with open(path) as f:
        for r in csv.DictReader(f):
            meta=(r.pop('site'),r.pop('design'),int(r.pop('v')))
            x={k:float(v) for k,v in r.items() if v is not None}
            rows+=1
            yield meta,x
    if count is not None: assert rows==count,(rows,count)


def add_annual(z,x,price):
    scale=(YR/CAL)/(x['hours']+price.turnaround)
    mass=scale*x['Y']*MW
    z['accepted_h']+=1
    z['cycles']+=scale
    z['mass']+=mass
    z['in']+=scale*x['feed']*MW
    z['closure']+=scale*x['error']*MW
    z['guard']=max(z['guard'],1.-(x['Y']-x['error'])/x['feed'])
    z['wettest']=max(z['wettest'],x['wAds'])
    z['vapor_kg']+=scale*x['water']*.01801528
    z['ambient_m3']+=scale*x['face_m3']
    z['Q']+=scale*x['Q_kJ']
    z['sens']+=scale*x['sensible_kJ']
    z['fan']+=scale*x['fan_kJ']
    z['peak']=max(z['peak'],x['peak_C'])
    z['dewP']=max(z['dewP'],x['closed_kPa'])
    z['purity']=max(z['purity'],1-x['purity'])
    z['minRecovery']=max(z['minRecovery'],1-x['recovery'])
    for key in KEYS:
        z[key]+=scale*x[key+'_kJ']


def annual_row(k,z,price):
    meta,window=k
    site,d,v=meta
    tpa=z['mass']/1000.
    if tpa<=0:raise RuntimeError((k,'no product'))
    lf=1/(tpa*3600.)
    heat=(z['Q']-price.fraction*z['sens'])/(tpa*1e6)
    thermal=heat*price.heat
    fan=z['fan']*lf
    area=1/(tpa*DENS*DEPTH[d])
    contactor=area*CRF*price.installed
    stock=price.resin/price.years/tpa
    delivery=DENSE/price.dense
    cuts={key:z[key]*lf/price.pump for key in KEYS}
    def elec(x):return price.elec*x*.001
    electricity=elec(fan+delivery+cuts['three'])
    out=dict(site=site,design=d,model=v,basis=window,case=price.name,
             accepted_h=z['accepted_h'],cycles_y=z['cycles'],kg_kg_y=z['mass'],
             onstream_recovery=z['mass']/z['in'],min_recovery=1-z['minRecovery'],
             closure_adjusted=(z['mass']-z['closure'])/z['in'],min_adjusted=1-z['guard'],
             max_loss_pct=100*(1-.745/(1-z['guard'])),wettest_mol_kg=z['wettest'],
             worst_dry=1-z['purity'],peak_C=z['peak'],max_closed_kPa=z['dewP'],
             air_m3_t=z['ambient_m3']/tpa,evaporated_t_t=z['vapor_kg']/z['mass'],
             face_m2_per_tpy=area,fan_kWh_t=fan,dense_kWh_t=delivery,net_GJ_t=heat,
             **{k+'_kWh_t':x for k,x in cuts.items()})
    out.update(electric_USD_t=electricity,heat_USD_t=thermal,media_USD_t=stock,
               face_USD_t=contactor,subtotal=electricity+thermal+stock+contactor,
               before_dense=electricity-elec(delivery)+thermal+stock+contactor,
               gain_1to2=elec(cuts['one']-cuts['two']),
               gain_2to3=elec(cuts['two']-cuts['three']),
               gain_1to3=elec(cuts['one']-cuts['three']),
               max_extra_USD_m2=elec(cuts['one']-cuts['three'])/(CRF*area),
               max_two_to_three_USD_m2=elec(cuts['two']-cuts['three'])/(CRF*area))
    return out


def report(path,folder,expected=289912):
    # Rows represent a local steady state, weighted by equal calendar time.
    counts=defaultdict(Counter)
    panels={p:defaultdict(Counter) for p in (BASE,RESEARCH)}
    for meta,x in solved(path,expected):
        reason=gate(x)
        for scope in (['expanded','core'] if core(x['T'],x['a']) else ['expanded']):
            key=(meta,scope)
            counts[key][reason]+=1
            if reason=='accepted':
                for p,totals in panels.items():add_annual(totals[key],x,p)
    observed=Counter(r[0] for r in weather())
    reasons=sorted(set().union(*counts.values()))
    def gate_row(k,c):
        (site,d,v),scope=k
        return dict(site=site,design=d,model=v,basis=scope,
                    missing_weather=CAL-observed[site],outside_window=observed[site]-sum(c.values()),**{r:c[r] for r in reasons})
    exclusions=[gate_row(k,c) for k,c in sorted(counts.items())]
    if any(c['accepted']==0 for c in counts.values()):
        raise ValueError('No eligible output. Report as zero before pricing.')
    annual=[annual_row(k,z,p) for p,group in panels.items() for k,z in sorted(group.items())]
    save(folder/'annual.csv',annual)
    save(folder/'exclusions.csv',exclusions)
    budgets=[]
    for r in annual:
        for target in [1.13,5.,19.]:
            rest=target-r['electric_USD_t']-r['media_USD_t']-r['face_USD_t']
            rate=r['kg_kg_y']/1000
            dollars=target-r['electric_USD_t']-r['heat_USD_t']-r['face_USD_t']
            p=BASE if r['case']==BASE.name else RESEARCH
            budgets.append(dict(site=r['site'],design=r['design'],model=r['model'],basis=r['basis'],
                            case=r['case'],target=target,
                            remaining_USD_t=target-r['subtotal'],
                            heat_ceiling_USD_GJ=rest/r['net_GJ_t'],
                            media_ceiling_USD_kg=dollars*rate*p.years,
                            additional_installed_USD_per_tpy=(target-r['subtotal'])/CRF))
    save(folder/'allowances.csv',budgets)


if __name__=='__main__' and sys.argv[1]=='score':
    report(sys.argv[2],HERE)
