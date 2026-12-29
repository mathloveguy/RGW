"""Recheck valence-basis effects after relaxing the constrained pair."""
from pathlib import Path
import json,sys,time
from report import HERE
from points import point
from ase.io import read
def evaluate(src,dst,key):
    z=json.loads((src/(key+'.json')).read_text())
    if not (z.get('converged') and z['intact'] and z['bound']):return
    parts=['full']
    if z['wet']:
        a=read(src/(key+'.xyz'),format='xyz')
        if a.get_chemical_symbols()[-3:]==['O','H','H'] and all(a.get_distance(i,-3)<1.24 for i in (-2,-1)):
            parts+=['core','guest']
    for part in parts:
        output=dst/(key+'_'+part+'.json')
        if output.exists():continue
        begin=time.time()
        try:
            data=point(src,key,part)
        except Exception as err:
            print('failed',key,part,repr(err),flush=True)
            continue
        output.write_text(json.dumps(data))
        print(key,part,data,round(time.time()-begin),flush=True)
if __name__=='__main__':
    src,dst=map(Path,sys.argv[1:3])
    dst.mkdir(exist_ok=True,parents=True)
    for f in sorted(src.glob('*.json'),key=lambda x:int(json.loads(x.read_text())['wet'])):
        if '--dry' in sys.argv and json.loads(f.read_text())['wet']:continue
        evaluate(src,dst,f.stem)
