"""Bound-mode diagnostics and independent electronic Hessians. H in Eh / Bohr^2."""
from pathlib import Path
import sys,json,time
from ase.io import read
from ase.units import Bohr,Hartree
from tblite.ase import TBLite
import numpy as np
from scipy.constants import physical_constants as const,atomic_mass,c
from relax import d4,mats,scf,hessian
def d4curvature(at,x=.004):
    a=at.copy()
    H=[]
    for i in range(at.positions.size):
        v=np.zeros(at.positions.size)
        v[i]=x
        a.positions=at.positions-v.reshape(-1,3)
        first=d4(mats(a,'def2-svp'))['gradient']
        a.positions=at.positions+v.reshape(-1,3)
        last=d4(mats(a,'def2-svp'))['gradient']
        H.append((last-first).ravel()*Bohr/(2*x))
    h=np.array(H)
    return (h+h.T)/2
def calc(at,level):
    if level==0:
        at.calc=TBLite(method='GFN2-xTB',accuracy=.02,verbosity=0,max_iterations=420)
        return hessian(at)*Bohr**2/Hartree
    mol=mats(at,'def2-svp')
    z=scf(mol,level,tol=5e-10)
    e=z.Hessian()
    e.auxbasis_response=2
    e.grid_response=False
    h=e.kernel()
    return h.transpose(0,2,1,3).reshape(3*len(at),-1)+d4curvature(at)
def modes(s,h):
    n=len(s)
    root=np.sqrt(s.get_masses()).reshape(-1,1)
    rel=s.positions-s.get_center_of_mass()
    # In mass-weighted coordinates, translations and infinitesimal rotations span an
    # external subspace of dimension five (linear) or six (nonlinear).
    motion=np.array([(root*np.broadcast_to(e,rel.shape)).ravel() for e in np.eye(3)]+
                    [(root*np.cross(e,rel)).ravel() for e in np.eye(3)])
    u,a,v=np.linalg.svd(motion,full_matrices=True)
    k=5 if s.get_chemical_formula()=='CO2' else 6
    Q=v[k:]
    masses=np.repeat(root.ravel(),3)
    H=(h+h.T)*.5/np.outer(masses,masses)
    w=np.linalg.eigvalsh(Q@H@Q.T)
    scale=(const['Hartree energy'][0]/(const['Bohr radius'][0]**2*atomic_mass))**.5/(2*np.pi*c*100)
    return np.sign(w)*np.sqrt(abs(w))*scale
def process(src,dst,level,stem):
    key=stem.stem
    out=dst/(key+f'_L{level}.json')
    if out.exists():return
    info=json.loads(stem.read_text())
    if not (info['converged'] and info['stable'] and info['water'] in ('bound','none')):return
    at=read(src/(key+'.xyz'),format='xyz')
    t=time.time()
    h=calc(at,level)
    w=modes(at,h)
    assert len(w)==len(at)*3-(5 if info['form']=='CO2' else 6)
    val=dict(key=key,level=level,inverse_cm=list(map(float,w)),wall_s=round(time.time()-t,1))
    print(key,level,len(w),w[:4],w[-2:],val['wall_s'],flush=True)
    out.write_text(json.dumps(val))
if __name__=='__main__':
    src,dst=map(Path,sys.argv[1:3])
    dst.mkdir(exist_ok=True,parents=True)
    level=int(sys.argv[3])
    for pattern in sys.argv[4:]:
        for path in sorted(src.glob(pattern+'_*.json')):
            process(src,dst,level,path)
