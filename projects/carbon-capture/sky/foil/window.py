"""Feasible spacing and budget under a 30±3 micrometre edge-fed foil hypothesis."""
from pathlib import Path
from collections import defaultdict
from statistics import median
import csv,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'robust'))
from series import panel,cards
from summary import read,save,MW
from budget import evaluate
DENS=2710.
KP=222.
USD=2.63062308
V=.010/476.
S=.002
TH=.000033
TL=.000027
INDEX=USD*DENS*TH/2
def geometry():
    co=cards()
    for i in (7269,218):
        L=float(co[i]['depth_mm'])*.001
        for k in (.060,.120):
            for thick in (TL,TH,.0001):
                foil=S*L*L/(12*KP*thick*V)
                bed=S*S/(12*k*V)
                film=S/(2*100*V)
                # This additional resistance is in series with both rails together.
                left=1/1.2-foil-bed-film
                yield dict(arm=i,k=k,microns=thick*1e6,sheet=foil,packed=bed,film=film,
                           net_G=1/(foil+bed+film),film_min=S/(2*V*(1/1.2-bed-foil)),
                           max_joint_K_W=left,rail_min_W_K=1/left if left>0 else None,
                           max_sheet_delta_K=1.5*foil*7,peak_bed_span_K=1.5*bed*7,
                           metal_USD_m2=DENS*thick*USD/2,
                           area_m2_kg=2/(S*476),heat_J_K=DENS*899*V*thick/S)
def ledger(name="foil.csv"):
    co=cards()
    schedule=(r for r in panel() if r[1]==1)
    for t,d in zip(schedule,read(HERE/name),strict=True):
        assert tuple(t[:5])==(d['site'],d['type'],d['rate'],d['U'],d['valve'])
        e=evaluate(d);i=int(t[8])
        for code in ('06','12'):
            z=dict(arm=i,site=t[0],k=t[2],installed=int(code)/10,status=e['status'],
                fault=d['fault'],cycles=d['n'],rejected=d['reject'],dry=d['worst_dry'])
            if e['status']=='pass':
                kg=d['credit']*MW
                m=e['kg_kg_y']
                L=float(co[i]['depth_mm'])*.001
                face=476*L*m/(1+TH/S)
                surface=2/(476*S)
                heat=(d['track'+code]+d['cold_duty']+d['gap_heat'])/(3.6*kg)
                energy=heat+e['power_kWh']
                material=60/m
                housing=375/face
                metal=surface*INDEX
                foil=75*metal/m
                subtotal=material+housing+foil
                y5=200*metal/m
                z.update(recovery=e['recovery'],kg_kg_y=m,kg_m2_y=face,heat_electric=heat,
                         mechanical=e['power_kWh'],total=energy,metal_USD_kg_bed=metal,
                         face=housing,media=material,foil=foil,foil_5y=y5,
                         primary=subtotal+.012*energy,lower=subtotal+.004*energy,
                         with_5y=subtotal+.004*energy+y5-foil,
                         annual=subtotal+.03*energy,
                         tariff5=(5-subtotal)*1000/energy,tariff4=(4-subtotal)*1000/energy,
                         tariff113=(1.13-subtotal)*1000/energy,tariff19=(19-subtotal)*1000/energy,
                         remaining_USD_tpy=(4-subtotal-.004*energy)/.075,
                         installed_USD_m2=(4-housing-material-.004*energy)*m/(75*surface),
                         max_metal_multiple=(4-housing-material-.004*energy)/foil,
                         metal_premium_USD_m2=(4-subtotal-.004*energy)*m/(75*surface),
                         media_max_price=(4-housing-foil-.004*energy)*m*.005,
                         face_max_price=(4-material-foil-.004*energy)*face/75,
                         spare_mW=(4-subtotal-.004*energy)/.004*m*10/8760,
                         expensive_12=3820/m+2250/face+foil+.012*energy)
            yield z
def summarize(rows):
    groups=defaultdict(list)
    for x in rows:groups[x['arm'],x['installed']].append(x)
    for (i,g),r in groups.items():
        ok=[x for x in r if x['status']=='pass']
        z=dict(arm=i,G=g,completed=len(ok),rejected=sum(x['rejected'] for x in r))
        if len(ok)==16:
            for k in ['primary','lower','with_5y','annual','total','foil','kg_kg_y',
                      'media','face','expensive_12','recovery','dry','spare_mW',
                      'tariff5','tariff4','tariff19','tariff113','remaining_USD_tpy',
                      'installed_USD_m2','max_metal_multiple','metal_premium_USD_m2',
                      'media_max_price','face_max_price']:
                a=[x[k] for x in ok]
                z[k+'_min']=min(a);z[k+'_median']=median(a);z[k+'_max']=max(a)
        yield z
if __name__=='__main__':
    save(HERE/'geometry.csv',list(geometry()))
    tag='joint_' if sys.argv[1:]==['joint'] else ''
    data=list(ledger('jointfoil.csv' if tag else 'foil.csv'))
    save(HERE/(tag+'quotes.csv'),data);save(HERE/(tag+'bounds.csv'),list(summarize(data)))
