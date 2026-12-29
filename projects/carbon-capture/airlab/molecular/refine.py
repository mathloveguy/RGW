"""One bounded restart on the lower branch from follow.py. Keep old structures."""
from follow import Grid2,read,write,BFGS,Hartree,np,sys,Path,json,describe
from relax import init
from moving_grid import step
from points import process
def refine(root,key):
    base=root/'follow'
    dst=root/'refined'
    dst.mkdir(exist_ok=True,parents=True)
    lab=key+'r'
    file=dst/(lab+'.json')
    if not file.exists():
        z=json.loads((base/(key+'.json')).read_text())
        assert not z['converged']
        s=read(base/(key+'.xyz'),format='xyz')
        a=s.copy()
        s.calc=Grid2()
        opt=BFGS(s,logfile=str(dst/(lab+'.log')),maxstep=.075)
        opt.H0=init(s)
        ok=opt.run(fmax=.006,steps=40)
        y={k:z[k] for k in ('pair','start','wet','origin','old')}
        y.update(describe(s,z['wet'],a))
        y.update(key=lab,steps=opt.nsteps,converged=int(ok),force_eV_A=float(np.linalg.norm(s.get_forces(),axis=1).max()),
                 Eh=s.get_potential_energy()/Hartree)
        write(dst/(lab+'.xyz'),s,format='xyz')
        file.write_text(json.dumps(y))
        print(y,flush=True)
    if json.loads(file.read_text())['converged']:
        process(dst,root/'points',lab,['full','core','guest'])
        step(dst,root/'modes',lab)
if __name__=='__main__':
    for k in sys.argv[2:]:refine(Path(sys.argv[1]),k)
