"""Interaction energies at fixed tether separation. A first-water screen only."""
from pathlib import Path
from collections import Counter
import math,csv,json,sys,shutil
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'molecular'))
from analysis import ev,load,minima
def save(name,rows):
    rows=list(rows)
    if not rows:return
    keys=list(dict.fromkeys(k for row in rows for k in row))
    with open(HERE/name,'w',newline='') as f:
        wr=csv.DictWriter(f,keys,lineterminator='\n')
        wr.writeheader()
        for r in rows:wr.writerow({k:format(v,'.13g') if isinstance(v,float) else v for k,v in r.items()})
def rows(folder):
    for path in sorted(folder.glob('*.json')):
        r=json.loads(path.read_text())
        r.pop('elapsed')
        if 'error' in r:r['error']='failed'
        yield r
def winners(data):
    bins={}
    for r in data:
        if r.get('converged') and r['intact'] and r['bound']:
            bins.setdefault((r['pair'],r['gap'],r['carbon'],r['wet']),[]).append(r)
    def low(z):return min(z,key=lambda t:t['energy_eV'])
    return {k:dict(**low(v),valid=len(v),ions_seen=sum(t['ion_count']>0 for t in v),
              span_kJ=(max(x['energy_eV'] for x in v)-low(v)['energy_eV'])*ev) for k,v in bins.items()}
def cycles(bins):
    g=minima(load('search.csv'),'gas')
    co2=g['reference','CO2',0][1];h2o=g['reference','water',0][1]
    for p,d in sorted(set((x[0],x[1]) for x in bins)):
        s=min(g[p,t,0][1] for t in ['A','I'])-g[p,'B',0][1]-co2
        keys=[(p,d,n,w) for w in range(2) for n in range(3)]
        if any(k not in bins for k in keys):continue
        m=[bins[k] for k in keys]
        B,L,R,BW,LW,RW=[x['energy_eV']*ev for x in m]
        yield dict(pair=p,anchor_A=d,isolated=s,first=L-B-co2,second=R-L-co2,
            mean=(R-B)/2-co2,change_per_C=(R-B)/2-co2-s,cooperative=R-2*L+B,
            first_wet=LW-BW-co2,second_wet=RW-LW-co2,mean_wet=(RW-BW)/2-co2,
            water_empty=BW-B-h2o,water_single=LW-L-h2o,water_loaded=RW-R-h2o,
            n_ion_dry_full=m[2]['ion_count'],n_ion_wet_full=m[5]['ion_count'])
if __name__=='__main__':
    src=Path(sys.argv[1])
    data=list(rows(src));v=winners(data)
    print(len(data),sum(x['valid'] for x in v.values()),len(v))
    dst=HERE/'xyz';dst.mkdir(exist_ok=True)
    for r in v.values():shutil.copyfile(src/(r['key']+'.xyz'),dst/(r['key']+'.xyz'))
    save('attempts.csv',data)
    save('local.csv',[v[k] for k in sorted(v)])
    save('cooperation.csv',cycles(v))
