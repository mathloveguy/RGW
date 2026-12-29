"""Reprice local minima at a larger basis. Optional hydration counterpoise excludes D4."""
from pathlib import Path
import json,sys,time
from ase.io import read
from pyscf import gto
from relax import d4,scf

def electronic(symbols,coords,dispersion):
    mol=gto.M(atom=list(zip(symbols,coords)),basis='def2-tzvp',charge=0,spin=0,
              unit='Angstrom',verbose=0,max_memory=1300)
    mf=scf(mol,2,tol=1.e-8)
    E=float(mf.e_tot)
    term=float(d4(mol,False)['energy']) if dispersion else 0.
    return dict(ks=E,d4=term,energy=E+term,nao=mol.nao)
def point(folder,key,which):
    s=read(folder/(key+'.xyz'),format='xyz')
    symbols=s.get_chemical_symbols()
    if which=='full':
        return electronic(symbols,s.positions,True)
    # Last three atoms are the initially added water. Check proton ownership explicitly.
    assert which in ('core','guest') and symbols[-3:]==['O','H','H']
    keep=[(i<len(s)-3)==(which=='core') for i in range(len(s))]
    g=['ghost-'+z if not k else z for z,k in zip(symbols,keep)]
    part=[s for s,k in zip(symbols,keep) if k]
    one=electronic(part,s.positions[keep],False)
    both=electronic(g,s.positions,False)
    return dict(own=one['ks'],ghost=both['ks'],correction=one['ks']-both['ks'])
def process(src,dst,key,modes):
    z=json.loads((src/(key+'.json')).read_text())
    if not (z.get('converged') and z.get('stable') and z['water'] in ('none','bound')):return
    for part in modes:
        path=dst/(key+'_'+part+'.json')
        if path.exists():continue
        if part!='full':
            if not z['wet']:continue
            a=read(src/(key+'.xyz'),format='xyz')
            if any(a.get_distance(i,-3) >1.24 for i in [-2,-1]):continue
        t=time.time()
        try:
            data=point(src,key,part)
        except Exception as e:
            print('error',key,part,repr(e),flush=True)
            continue
        data.update(key=key,part=part,wall_s=round(time.time()-t,1))
        print(data,flush=True)
        path.write_text(json.dumps(data))
if __name__=='__main__':
    src,dst=map(Path,sys.argv[1:3])
    dst.mkdir(exist_ok=True,parents=True)
    modes=sys.argv[3].split(',')
    for pattern in sys.argv[4:]:
        for path in sorted(src.glob(pattern+'_*.json')):
            process(src,dst,path.stem,modes)
