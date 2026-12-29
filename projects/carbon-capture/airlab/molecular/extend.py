"""Continue an unfinished BFGS run once, from its last xyz, with a new preconditioner."""
import sys,json,shutil
from pathlib import Path
from ase.io import read,write
from ase.optimize import BFGS
from relax import init,DftStep,Hartree,describe,np
def extend(src,dst,name):
    raw=dst/(name+'.json')
    info=json.loads(raw.read_text())
    if info.get('converged') or 'first_steps' in info or 'Eh' not in info:return
    at=read(dst/(name+'.xyz'),format='xyz')
    initial=read(src/(name+'.xyz'),format='xyz')
    at.calc=DftStep()
    opt=BFGS(at,logfile=str(dst/(name+'.more')),maxstep=.070)
    opt.H0=init(at)
    done=opt.run(fmax=.014,steps=70)
    first=dst/'first'
    first.mkdir(exist_ok=True)
    for ext in ('.xyz','.json'):
        shutil.copyfile(dst/(name+ext),first/(name+ext))
    info.update(first_steps=info['steps'],first_force=info['force_eV_A'],
                converged=int(done),steps=info['steps']+opt.nsteps,
                force_eV_A=float(np.linalg.norm(at.get_forces(),axis=1).max()),
                Eh=at.get_potential_energy()/Hartree)
    info.update(describe(at,info['wet'],initial))
    write(dst/(name+'.xyz'),at,format='xyz')
    raw.write_text(json.dumps(info))
    print(info,flush=True)
if __name__=='__main__':
    src,dst=map(Path,sys.argv[1:3])
    for pair in sys.argv[3:]:
        for p in sorted(dst.glob(pair+'_*.json')):
            extend(src,dst,p.stem)
