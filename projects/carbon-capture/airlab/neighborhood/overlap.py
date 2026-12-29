"""Re-select minima after stripping. Export a compact, reproducible challenge panel."""
import sys,shutil,json,csv
from pathlib import Path
from report import HERE,save,cycles,winners,rows
def select(raw,removed):
    full=list(rows(raw))
    follow=[json.loads(f.read_text()) for f in sorted(removed.glob('*.json'))]
    save('deleted.csv',follow)
    updated=winners(full+follow)
    initial=winners(full)
    save('revised.csv',cycles(updated))
    items=[]
    target=HERE/'panel'
    target.mkdir(exist_ok=True)
    for k,r in sorted(updated.items()):
        shift=(r['energy_eV']-initial[k]['energy_eV'])*96.48533
        items.append(dict(**r,shift=shift))
        source=removed if r['seed']==-1 else raw
        s=source/(r['key']+'.xyz')
        if r['seed']==-1:shutil.copyfile(s,target/s.name)
    save('selected.csv',items)
    print(len(follow),sum(t['converged'] for t in follow),sum(t['shift']<-.01 for t in items))
if __name__=='__main__':select(*map(Path,sys.argv[1:]))
