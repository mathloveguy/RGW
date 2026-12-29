"""Remove carbon and water from pairs and reoptimize parent conformations."""
from pathlib import Path
import numpy as np
import sys,json,csv
from ase.io import read,write
from ase.constraints import FixAtoms
from packed import check,relax
HERE=Path(__file__).resolve().parent
def remove(a,n,wet,side):
    z=a.numbers
    r=a.get_all_distances()
    q=np.arange(len(a))
    heav=q[z!=1];h=q[z==1]
    owner=heav[r[np.ix_(h,heav)].argmin(axis=1)]
    b=a.copy()
    if side=='water':
        assert wet and z[-3]==8
        drop=[len(a)-3,*h[owner==len(a)-3]]
        assert len(drop)==3
    else:
        seg=(q<n) if side=='left' else (q>=n)
        if wet:seg[-3:]=False
        O=q[seg&(z==8)]
        assert len(O)==2
        c,=q[(z==6)&(np.max(r[:,O],axis=1)<1.65)]
        amin,=q[(z==7)&(r[c]<1.85)]
        proton,=h[np.isin(owner,O)]
        b.positions[proton]=a.positions[amin]+(a.positions[c]-a.positions[amin])*1.02/r[c,amin]
        drop=[*O,c]
    keep=[i for i in q if i not in drop]
    b=b[keep]; b.set_constraint()
    return b,keep.index(n)
def build(src,dst):
    dst.mkdir(exist_ok=True,parents=True)
    for row in csv.DictReader((src/'local.csv').open()):
        key=row['key']
        a=read(src/'xyz'/(key+'.xyz'),format='xyz')
        old=row['positions'];wet=int(row['wet'])
        opts=[('left',0),('right',1)]
        if wet:opts.append(('water',2))
        for side,index in opts:
            if index<2 and old[index]=='B':continue
            k=key+'_'+side
            path=dst/(k+'.json')
            if path.exists():continue
            at,n=remove(a,int(row['right']),wet,side)
            at.set_constraint(FixAtoms(indices=[0,n]))
            before=at.copy()
            pos=old if index==2 else ('B'+old[1] if index==0 else old[0]+'B')
            v=dict(key=k,pair=row['pair'],positions=pos,start=key,carbon=2-pos.count('B'),
                   seed=-1,gap=float(row['gap']),wet=wet-int(index==2),right=n)
            v.update(relax(at,'gas'))
            v.update(check(at,before,v['carbon'],v['wet']))
            write(dst/(k+'.xyz'),at,format='xyz')
            path.write_text(json.dumps(v))
            print(k,v['converged'],v['energy_eV'],flush=True)
if __name__=='__main__':build(HERE,Path(sys.argv[1]))
