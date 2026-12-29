"""Gas-phase density-fitted r2SCAN-D4 optimization of selected local motifs."""
from pathlib import Path
import sys,json,time,multiprocessing as mp
import numpy as np
from ase.io import read,write
from ase.calculators.calculator import Calculator,all_changes
from ase.units import Bohr,Hartree
from ase.optimize import BFGS
from tblite.ase import TBLite
from pyscf import gto,dft
from dftd4.interface import DispersionModel,DampingParam
from geometry import describe

def mats(at,basis):
    return gto.M(atom=list(zip(at.get_chemical_symbols(),at.positions)),basis=basis,
                 charge=0,spin=0,unit='Angstrom',verbose=0,max_memory=980)

def d4(mol,gradient=True):
    m=DispersionModel(mol.atom_charges(),mol.atom_coords())
    return m.get_dispersion(DampingParam(method='r2scan'),grad=gradient)

def scf(mol,level,prior=None,tol=3.e-8):
    z=dft.RKS(mol).density_fit(auxbasis='def2-universal-jfit')
    z.xc='r2scan'
    z.grids.level=level
    z.conv_tol=tol
    z.max_cycle=70
    z.kernel(dm0=prior)
    if not z.converged:raise RuntimeError('SCF residual')
    return z

class DftStep(Calculator):
    implemented_properties=['energy','forces']
    def __init__(self,**kwargs):
        super().__init__(**kwargs)
        self.dm=None
    def calculate(self,atoms=None,properties=('energy','forces'),system_changes=all_changes):
        super().calculate(atoms,properties,system_changes)
        m=mats(atoms,'def2-svp')
        z=scf(m,1,self.dm)
        self.dm=z.make_rdm1()
        grad=z.nuc_grad_method()
        grad.grid_response=True
        grad.auxbasis_response=True
        v=d4(m)
        self.results={'energy':float(z.e_tot+v['energy'])*Hartree,
                      'forces':-(grad.kernel()+v['gradient'])*(Hartree/Bohr)}

def hessian(a,dx=.005):
    geom=a.positions.copy()
    H=[]
    for i in range(geom.size):
        v=np.zeros(geom.size)
        v[i]=dx
        a.positions=geom-v.reshape((-1,3))
        x=a.get_forces()
        a.positions=geom+v.reshape((-1,3))
        y=a.get_forces()
        H.append((x-y).ravel()/(2*dx))
    a.positions=geom
    H=np.array(H)
    return (H+H.T)*.5

def init(at):
    a=at.copy()
    a.calc=TBLite(method='GFN2-xTB',accuracy=.05,verbosity=0,max_iterations=420)
    f,q=np.linalg.eigh(hessian(a))
    return (q*np.clip(abs(f),.55,None))@q.T

def chosen(src,pair):
    result=[json.loads(x.read_text()) for x in sorted(src.glob(pair+'_*_gas_*.json'))]
    groups={}
    for x in result:
        if x['converged'] and x['stable'] and x['water'] in ('none','bound'):
            group=x['start'] if pair=='reference' else dict(B='base',A='p',I='s',Z='p',J='s')[x['start']]
            groups.setdefault((group,x['wet']),[]).append(x)
    return [min(rows,key=lambda t:(t['energy_eV'],t['key'])) for _,rows in sorted(groups.items())]

def job(data):
    src,dst,z=data
    name=z['key'];file=dst/(name+'.json')
    if file.exists():return name,'cached'
    start=time.time()
    a=read(src/(name+'.xyz'),format='xyz')
    initial=a.copy()
    y=dict(key=name,pair=z['pair'],start=z['start'],wet=z['wet'])
    try:
        a.calc=DftStep()
        opt=BFGS(a,logfile=str(dst/(name+'.log')),maxstep=.10)
        opt.H0=init(a)
        y['converged']=int(opt.run(fmax=.014,steps=65))
        y['force_eV_A']=float(np.linalg.norm(a.get_forces(),axis=1).max())
        y['steps']=opt.nsteps
        y['Eh']=a.get_potential_energy()/Hartree
        if z['pair']!='reference':
            y.update(describe(a,z['wet'],initial))
        else:y.update(stable=1,form=z['form'],water='none')
        write(dst/(name+'.xyz'),a,format='xyz')
    except Exception as e:
        y.update(converged=0,error=repr(e)[:300])
    y['wall_s']=round(time.time()-start,1)
    file.write_text(json.dumps(y))
    return name,y
if __name__=='__main__':
    src,dst=map(Path,sys.argv[1:3])
    dst.mkdir(exist_ok=True,parents=True)
    jobs=[(src,dst,x) for pair in sys.argv[4:] for x in chosen(src,pair)]
    with mp.get_context('spawn').Pool(int(sys.argv[3]),maxtasksperchild=3) as pool:
        for result in pool.imap_unordered(job,jobs):
            print(*result,flush=True)
