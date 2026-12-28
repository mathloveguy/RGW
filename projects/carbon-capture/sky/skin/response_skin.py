"""Quantify a reduced swept wall with actual instantaneous COP caps in the heater model."""
from pathlib import Path
import csv,sys
from statistics import median
from collections import defaultdict
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'foil'))
from window import ledger,save,read,MW
def plain(name):
    with (HERE/name).open() as f:yield from csv.DictReader(f)
def scores():
    prior={(d['arm'],d['site'],float(d['k'])):d for d in plain('../foil/joint_quotes.csv') if d['installed']=='1.2'}
    comp=min(float(d['power']) for d in plain('../recovery/best.csv') if d['mode']=='none')
    proxy=61.99102695/.75
    raw=read(HERE/'skin.csv')
    old=(x for x in ledger(HERE/'skin.csv') if x['installed']==1.2)
    for d,r in zip(raw,old,strict=True):
        base=prior[str(r['arm']),r['site'],r['k']]
        for meter in ('track12','cap55','cap64','cap65'):
            z={k:r[k] for k in ('arm','site','k','status','fault','cycles','rejected','dry')}
            z['meter']=meter
            if r['status']=='pass':
                kg=d['credit']*MW
                fixed=r['media']+r['face']+r['foil']
                hp=d[meter]/(3.6*kg)
                delta=(comp-proxy)*d['delivered']/d['credit']
                E=r['total']+(d[meter]-d['track12'])/(3.6*kg)
                p=E*.004+fixed
                p2=p+delta*.004
                allowance=4-p2
                # One W/(m² K) at the outside face, over positive degree-seconds.
                area_per_kg=r['kg_kg_y']/r['kg_m2_y']
                eleak=area_per_kg*d['degreeSeconds']/(3600*kg)
                coef=(d['warm']+d['hold'])/d[meter]
                assert d['cap55']>=d['cap65']-.0001 and d['cap64']>=d['cap65']-.0001
                z.update(kg_kg_y=r['kg_kg_y'],kg_m2_y=r['kg_m2_y'],recovery=r['recovery'],
                         total=E,HP=hp,weighted_COP=coef,face=r['face'],medium=r['media'],foil=r['foil'],
                         fixed=fixed,price4=p,price12=fixed+.012*E,comp_adjust=delta,adjusted4=p2,
                         adjusted4_5y=p2+r['foil_5y']-r['foil'],adjusted12=fixed+.012*(E+delta),
                         proxy_change=p-float(base['lower']),output_change_pct=100*(r['kg_kg_y']/float(base['kg_kg_y'])-1),
                         spare=allowance,leak_energy_per_U=eleak,max_U=allowance/(.004*eleak),
                         max_mW10=allowance/.004*r['kg_kg_y']*10/8760,
                         max_USD_tpy=allowance/.075,tariff4=(4-fixed)*1000/(E+delta),
                         tariff5=(5-fixed)*1000/(E+delta),tariff113=(1.13-fixed)*1000/(E+delta),
                         more_realistic12=3820/r['kg_kg_y']+2250/r['kg_m2_y']+r['foil']+.012*(E+delta))
            yield z
def collect(data):
    groups=defaultdict(list)
    for d in data:groups[d['arm'],d['meter']].append(d)
    for (i,m),r in groups.items():
        ok=[t for t in r if t['status']=='pass']
        row=dict(arm=i,meter=m,passed=len(ok),rejected=sum(t['rejected'] for t in r))
        if len(ok)==16:
            row['within4']=sum(d['adjusted4']<=4 for d in r)
            for k in ['price4','price12','adjusted4','adjusted4_5y','adjusted12','total','weighted_COP',
                       'proxy_change','output_change_pct','spare','max_U','max_mW10','max_USD_tpy',
                       'tariff4','tariff5','tariff113','more_realistic12']:
                a=[d[k] for d in r]
                row[k+'_min']=min(a);row[k+'_median']=median(a);row[k+'_max']=max(a)
        yield row
if __name__=='__main__':
    data=list(scores())
    save(HERE/'ledger.csv',data);save(HERE/'bounds.csv',list(collect(data)))
