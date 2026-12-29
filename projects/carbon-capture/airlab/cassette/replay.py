"""Build an isolated overlay of the prior dynamic solver. No changes to prior results."""
import os,sys,subprocess,tempfile,shutil,csv,math
from pathlib import Path
from shape import HERE,save,panel
SKY=Path(os.environ.get('AIR_STUDY',HERE.parents[1]/'sky')).resolve()
def patch(file,edits):
    orig=file.read_text()
    for before,after in edits:
        if orig.count(before)!=1:raise ValueError(before)
        orig=orig.replace(before,after)
    file.write_text(orig)
def transfer(path,histories=8,modify=None):
    for src in SKY.glob('*/*.hpp'):
        dest=path/src.relative_to(SKY)
        dest.parent.mkdir(exist_ok=True)
        shutil.copyfile(src,dest)
    cpp=path/'thermal/years.cpp'
    shutil.copyfile(SKY/'thermal/years.cpp',cpp)
    # Dimensionless air velocity and bed thickness retain their old definitions
    # in the mass-flow expression. Physical flow length and porosity enter the
    # pressure drop through slit_dp. Slit cross-section excludes thermal plates.
    patch(cpp,[
        ('count!=8760*8','count!=8760*'+str(histories)),
        ('struct Arm {','double slit_dp,air_end,extra_void,plate_cp;\nstruct Arm {'),
        ('f.additionalVoid=.002/(476.*fixed.L);',
         'f.additionalVoid=.002/(476.*fixed.L)+extra_void; f.panelCap=plate_cp;'),
        ('ergun(a,fixed.velocity,fixed.L)','(slit_dp<0?ergun(a,fixed.velocity,fixed.L):slit_dp*pow(a.t/Tref,.72))'),
        ('purge(ta,u,1.,cold,purgeBill,.05)','purge(ta,u,air_end,cold,purgeBill,.05)'),
        ('h.wall+=2400.*.00010/(.002*476.);','h.wall+=slit_dp<0?2400.*.00010/(.002*476.):plate_cp;'),
        ('(.040*u.c+.034*u.w)*(a.t-u.t)','(.040*u.c+.034*u.w+plate_cp)*(a.t-u.t)'),
        ('test(records.at(x.site),x,d,mm*.001);',
         'if(!(std::cin>>slit_dp>>air_end>>extra_void>>plate_cp))return 7; test(records.at(x.site),x,d,mm*.001);')])
    patch(path/'amine/bed.hpp',[('double additionalVoid=0.;','double additionalVoid=0.,panelCap=0.;')])
    patch(path/'amine/face.hpp',[('const double cap=cp(u.t)+','const double cap=cp(u.t)+f.panelCap+')])
    if modify:modify(cpp,path)
    exe=path/'relay_years'
    subprocess.run(['c++','-O3','-std=c++17','-DASSEMBLED',str(cpp),'-o',str(exe)],check=True)
    return exe
def run(gap,endpoint,lines):
    spec=panel(218,w=.0002,g=gap*1.e-6)
    add_void=(spec['free_L_kg']-spec['old_L_kg'])/1000
    cp=spec['heat_capacity_added']
    for i,line in enumerate(lines):
        v=line.split()
        if v[1]=='-1':
            if v[5]==v[6]:continue
            arm='split';mm=.012;u=.072
        else:
            arm=v[8];mm=.001*float(v[-1]);u=mm*float(v[15])
        dp=12*1.8448e-5*(476*mm/spec['slit_density'])*(u/spec['aperture_fraction'])/(gap*1.e-6)**2
        row=dict(id=i,arm=arm,slit_um=gap,cold_end_kPa=endpoint,
                 physical_length_mm=mm*476000/spec['slit_density'],core_Pa_25C=dp,cp_increment=cp,
                 gas_L_kg=1000*(1/476-1/1123.1+.002/(476*mm)+add_void))
        yield row,line+' '+f'{dp} {endpoint} {add_void} {cp}'
def solve(path,only=False):
    exe=transfer(path)
    text=subprocess.check_output([sys.executable,'-B',str(SKY/'robust/series.py')],text=True).splitlines()
    assert len(text)==65
    cli=[str(exe),str(SKY/'relay/validation.csv'),'early','choose','store','material']
    for gap in [500,250,1000]:
        for endpoint in [1.,.35]:
            group=list(run(gap,endpoint,text[1:]))
            if only:group=group[:1]
            payload='\n'.join([text[0]]+[x[1] for x in group])+'\n'
            print('running',gap,endpoint,len(group),flush=True)
            with subprocess.Popen(cli,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,cwd=SKY/'thermal') as proc:
                proc.stdin.write(payload)
                proc.stdin.close()
                for (row,line),d in zip(group,csv.DictReader(proc.stdout),strict=True):
                    assert d['site']==line.split()[0]
                    yield dict(**row,**d)
                if proc.wait():raise RuntimeError(proc.returncode)
            if only:return
if __name__=='__main__':
    single='--one' in sys.argv
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp);rows=[]
        for r in solve(path,single):
            rows.append(r)
            if not single and 'AIR_RECOVERY' in os.environ:
                save(Path(os.environ['AIR_RECOVERY']).resolve(),rows)
            print(len(rows),r['arm'],r['site'],r['fault'],r['reject'],flush=True)
        if single:print(str(rows[0])[:500])
        else:save('raw.csv',rows)
