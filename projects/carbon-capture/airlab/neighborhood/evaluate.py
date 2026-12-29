"""Read vertical points, export and evaluate the two incremental association energies."""
from report import HERE,save
from pathlib import Path
import csv,json,sys
def load(name):
    with open(HERE/name) as f:return list(csv.DictReader(f))
def tabulate(folder):
    save('electronic.csv',[json.loads(f.read_text()) for f in sorted(folder.glob('*.json'))])
def run():
    D={r['key']:float(r['energy'])*2625.49963948 for r in load('electronic.csv')}
    CO2=D['reference_CO2_0_gas_0'];H=D['reference_water_0_gas_0']
    pairs={}
    for x in load('selected.csv'):
        if x['key'] in D:
            k=x['pair'],float(x['gap'])
            pairs.setdefault(k,{})[int(x['carbon']),int(x['wet'])]=D[x['key']]
    for (s,d),a in pairs.items():
        if len(a)!=6:continue
        single={key.split('_')[1]:x for key,x in D.items() if key.startswith(s+'_') and '_gas_' in key}
        peak=min(v for k,v in single.items() if k!='B')-single['B']-CO2
        b,l,r,bw,lw,rw=[a[n,w] for w in range(2) for n in range(3)]
        yield dict(pair=s,gap=d,single=peak,first=l-b-CO2,second=r-l-CO2,
            mean=(r-b)/2-CO2,change_per_C=(r-b)/2-CO2-peak,cooperative=r-2*l+b,
            water_empty=bw-b-H,water_single=lw-l-H,water_both=rw-r-H,
            wet_first=lw-bw-CO2,wet_second=rw-lw-CO2,wet_mean=(rw-bw)/2-CO2)
if __name__=='__main__':
    if len(sys.argv)>1:tabulate(Path(sys.argv[1]))
    save('vertical.csv',run())
