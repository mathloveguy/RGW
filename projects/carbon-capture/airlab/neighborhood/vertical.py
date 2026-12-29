"""Density-functional check at GFN2 pair geometries. No DFT population or stationarity claim."""
import sys,csv,time,json
from pathlib import Path
from ase.io import read
from report import HERE,save,ev,minima,load
from relax import mats,d4,scf
def point(file,out):
    key=file.stem
    savefile=out/(key+'.json')
    if savefile.exists():return
    t=time.time()
    atom=read(file,format='xyz')
    m=mats(atom,'def2-svp')
    z=scf(m,1,tol=5.e-8)
    disp=float(d4(m,False)['energy'])
    item=dict(key=key,natoms=len(atom),nao=m.nao,ks=float(z.e_tot),d4=disp,energy=float(z.e_tot)+disp)
    savefile.write_text(json.dumps(item))
    print(key,len(atom),m.nao,item['energy'],round(time.time()-t),flush=True)
def xyz(r):
    return HERE/('panel' if r['seed']=='-1' else 'xyz')/(r['key']+'.xyz')
def run(out,labels):
    out.mkdir(exist_ok=True,parents=True)
    M=HERE.parent/'molecular'/'xyz'/'initial'
    sel=list(csv.DictReader((HERE/'selected.csv').open()))
    for x in sorted(M.glob('reference*.xyz')):point(x,out)
    for lab in labels:
        s=lab[0]; d=float(lab[1:])
        for y in sorted(M.glob(s+'_*.xyz')):
            if y.stem.split('_')[2]=='0':point(y,out)
        full=[r for r in sel if r['pair']==s and float(r['gap'])==d]
        assert len(full)==6
        for r in sorted(full,key=lambda r:(r['wet'],r['carbon'])):
            point(xyz(r),out)
if __name__=='__main__':run(Path(sys.argv[1]),sys.argv[2:])
