"""Export the shared-ring minima and the corresponding molecular and feedstock balances."""
from pathlib import Path
import sys,csv
from dataclasses import replace
HERE=Path(__file__).resolve().parent
for name in ['molecular','neighborhood','factory']:
    sys.path.insert(0,str(HERE.parent/name))
from report import cycles,ev
from cost import LEAN,make,DESIGN,bill
from design import SCENARIO,CL
def save(file,records):
    data=list(records)
    with (HERE/file).open('w',newline='') as f:
        w=csv.DictWriter(f,list(dict.fromkeys(k for d in data for k in d)),lineterminator='\n')
        w.writeheader()
        for r in data:w.writerow({k:format(x,'.14g') if isinstance(x,float) else x for k,x in r.items()})
def export(src,parents):
    from parents import rows,winners,usable,read
    import shutil
    keep=HERE/'xyz';keep.mkdir(exist_ok=True)
    data=rows(src)+rows(parents)
    assert len(data)==198
    save('attempts.csv',data)
    print(len(data),sum(map(usable,data)))
    raw=winners(rows(src))
    best=winners(data)
    assert len(best)==len(raw)==12
    for k,r in sorted(best.items()):
        f=(parents if 'parent' in r else src)/(r['key']+'.xyz')
        shutil.copyfile(f,keep/f.name)
        atoms=read(f,format='xyz')
        nit=[a.index for a in atoms if a.symbol=='N']
        assert len(nit)==4
        r.update(N_nearest=min(atoms.get_distance(a,b) for a in nit[:2] for b in nit[2:]),
            N_terminal=atoms.get_distance(nit[1],nit[3]),
            decrease_kJ=(raw[k]['energy_eV']-r['energy_eV'])*ev)
    save('selected.csv',[best[k] for k in sorted(best)])
def score():
    with (HERE/'selected.csv').open() as f:
        a={(r['pair'],'meta',int(r['carbon']),int(r['wet'])):
           dict(energy_eV=float(r['energy_eV']),ion_count=int(r['ion_count'])) for r in csv.DictReader(f)}
    for r in cycles(a):
        r.pop('anchor_A')
        assert abs(r['second_wet']-r['second']-r['water_loaded']+r['water_single'])<1e-5
        yield r
def material():
    mon=(.90*.20109,.05*.13019,.05*.10415)
    feed=tuple(x*5.009/sum(mon) for x in mon)
    halide=.9*2*CL/sum(mon)
    for s in ['E','G']:
        for mode in ['ideal','proposal','difficult']:
            single,bridge,active,avail=SCENARIO[mode]
            b=bill(halide,s,mode)
            n=b['mol_Cl']/b['finished_kg']
            p=single*avail
            support=n/2
            low,mid,high=[n*q for q in (max(2*p-1,0),p*p,p)]
            def delivered(rate):
                a=replace(LEAN,graft_scheme=mode,vbc=rate)
                return make(a,s,handles=halide,monomers=feed,reactive_mass=.20109/2)
            m,c=delivered(0)
            f=c['USD_kg']
            slope=delivered(1)[1]['USD_kg']-f
            assert abs(slope*4.97+f-delivered(4.97)[1]['USD_kg'])<1.e-7
            for label,(C,*_) in DESIGN.items():
                limit=5*16000*.75*C*.0440095/1000
                yield dict(arm=s,mode=mode,target=label,chlorine=halide,rings_mol_kg=support,
                    available_all=n*p,paired_low=low,paired_independent=mid,paired_high=high,
                    paired_fraction_needed=C/n,needed_two_C_utilization=C/mid if mid else None,
                    one_C_ceiling=high/2,BCMS_kg_kg=m['vbc'],amine_kg_kg=m['makeup_diamine'],
                    material_limit=limit,raw_only_limit=(limit-m['makeup_diamine']*getattr(LEAN,s))/m['vbc'],
                    factory_intercept=f,slope=slope,BCMS_limit=(limit-f)/slope,
                    if_BCMS_4_97=f+slope*4.97,cost_t_repeat=(f+slope*4.97)*5/limit)
if __name__=='__main__':
    if len(sys.argv)>1:export(*map(Path,sys.argv[1:3]))
    save('association.csv',score())
    save('manufacture.csv',material())
