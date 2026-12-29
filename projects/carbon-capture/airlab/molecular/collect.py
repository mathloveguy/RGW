"""Condense local jobs into portable results and a bounded set of coordinates."""
from pathlib import Path
import json,csv,shutil,sys
from collections import Counter
HERE=Path(__file__).resolve().parent
def get(f):
    return json.loads(f.read_text())
def save(name,rows):
    rows=list(rows)
    if not rows:return
    keys=list(dict.fromkeys(k for row in rows for k in row))
    with open(HERE/name,'w',newline='') as f:
        w=csv.DictWriter(f,keys,lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({k:format(x,'.14g') if isinstance(x,float) else x for k,x in r.items()})
def clean(d):
    return {k:v if k!='error' else 'failed' for k,v in d.items() if k not in ('wall_s','elapsed')}
def portable(src,suffix,key):
    dst=HERE/'xyz'/suffix
    dst.mkdir(exist_ok=True,parents=True)
    f=src/(key+'.xyz')
    if f.exists():shutil.copyfile(f,dst/f.name)
def readpoints(root,source='density'):
    for f in sorted((root/source).glob('*.json')):
        z=clean(get(f));key=z['key']
        portable(root/source,'dft' if source=='density' else source,key)
        for part in ['full','core','guest']:
            x=root/'points'/(key+'_'+part+'.json')
            if not x.exists():continue
            data=clean(get(x))
            for k,val in data.items():
                if k not in ['part','key']:z[part+'_'+k]=val
        yield z
def modes(root):
    for f in sorted((root/'modes').glob('*.json')):
        z=get(f)
        w=z['inverse_cm']
        yield dict(key=z['key'],level=z['level'],n=len(w),minimum=min(w),
                   negative=sum(i<0 for i in w),soft=sum(abs(i)<100 for i in w),
                   **{k:v for k,v in z.items() if k.startswith('max_')},
                   cm_inv=' '.join(format(i,'.9g') for i in w))
def collect(root):
    allrows=[clean(get(f)) for f in sorted((root/'molecules').glob('*.json'))]
    for r in allrows:
        k=r['key']
        r['selected']=int((root/'picked'/(k+'.xyz')).exists())
        if r['selected']:portable(root/'picked','initial',k)
    higher=list(readpoints(root));vib=list(modes(root))
    save('search.csv',allrows)
    save('levels.csv',higher)
    save('modes.csv',vib)
    save('branches.csv',readpoints(root,'follow'))
    save('refined.csv',readpoints(root,'refined'))
    print('search / picked / DFT / modes',len(allrows),sum(r['selected'] for r in allrows),len(higher),Counter(r['level'] for r in vib))
if __name__=='__main__':collect(Path(sys.argv[1]))
