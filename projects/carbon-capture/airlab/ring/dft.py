"""Electronic comparison on shared-ring geometries. The same level as the separate tether test."""
from pathlib import Path
import sys,csv,json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'neighborhood'))
from result import save
def inputs():
    with (HERE/'selected.csv').open() as f:return list(csv.DictReader(f))
def batch(dst):
    from vertical import point
    dst.mkdir(exist_ok=True,parents=True)
    for x in inputs():
        if x['pair']=='G' and int(x['wet']):continue
        point(HERE/'xyz'/(x['key']+'.xyz'),dst)
def export(dst):
    save('points.csv',[json.loads(f.read_text()) for f in sorted(dst.glob('*.json'))])
def compare():
    with (HERE/'points.csv').open() as f:
        e={x['key']:2625.49963948*float(x['energy']) for x in csv.DictReader(f)}
    with (HERE.parent/'neighborhood'/'electronic.csv').open() as f:
        g={x['key']:2625.49963948*float(x['energy']) for x in csv.DictReader(f)}
    C=g['reference_CO2_0_gas_0'];H=g['reference_water_0_gas_0']
    for s in 'EG':
        v={(int(r['carbon']),int(r['wet'])):e[r['key']] for r in inputs() if r['pair']==s and r['key'] in e}
        b,l,r=(v[n,0] for n in range(3))
        row=dict(pair=s,first=l-b-C,second=r-l-C,mean=(r-b)/2-C,cooperation=r-2*l+b)
        if all((n,1) in v for n in range(3)):
            bw,lw,rw=(v[n,1] for n in range(3))
            row.update(wet_first=lw-bw-C,wet_second=rw-lw-C,wet_mean=(rw-bw)/2-C,
                       water_empty=bw-b-H,water_single=lw-l-H,water_both=rw-r-H)
        yield row
if __name__=='__main__':
    if len(sys.argv)>1:
        if "--export" not in sys.argv:batch(Path(sys.argv[1]))
        export(Path(sys.argv[1]))
    save('vertical.csv',compare())
