"""Wet-volume, multi-pressure dispatch in unchanged control and new constant hot cycles."""
import csv,subprocess,sys,os,tempfile,math
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'globe'))
from transfer import transfer,SKY,setup,recipes,materialize
from replay import patch
from climate import save,read
from functools import lru_cache
setup=lru_cache(None)(setup)
BLOCKS=[(25,.80,100),(25,.20,100),(15,.8,100),(21,.55,76),(40,.15,100),(32,.80,100)]
SPAN=72
def script(hours):
    def fix(cpp,path):
        patch(cpp,[
        ('double slit_dp,air_end','double iso;\ndouble slit_dp,air_end'),
        ('constexpr int end=8760*slots;',f'constexpr int end={hours}*slots;'),
        ('if(x.p2>0)fixed.end=x.p2;', '''if(x.p2>0)fixed.end=x.p2;
    if(iso>0.)fixed.hot=iso;
    double wetVol=0.,earlyVol=0.,hotTime=0.,topT=0.;
    std::array<double,365> wetDays{};'''),
        ('Settings m=recipe?card.adapt(last.c):fixed;', '''Settings m=recipe?card.adapt(last.c):fixed;
            if(iso>0.)m.hot=iso;'''),
        ('b.c+=z.gas.c;', '''wetVol+=z.volume; earlyVol+=z.earlyC;
            topT=max(z.top,topT);hotTime+=z.seconds;
            wetDays.at(i/(24*slots))+=z.volume+purgeBill.vol;
            b.c+=z.gas.c;'''),
        ('double credit=max(0.,out.delivered+min(0.,delta));','''double credit=max(0.,out.delivered+min(0.,delta));
    double maxDay=*std::max_element(wetDays.begin(),wetDays.end());'''),
        ("<<x.site<<','<<x.type", """<<wetVol<<','<<earlyVol<<','<<maxDay<<','<<topT<<','<<hotTime<<','<<x.site<<','<<x.type"""),
        ('"site,type,rate,U,valve,','"wet_m3,at_high,peak_day,top_K,thermal_s,site,type,rate,U,valve,'),
        ('>>extra_void>>plate_cp','>>extra_void>>plate_cp>>iso')])
        if hours==8760:
            patch(path/'thermal/plate.hpp',[
            ('r.volume+=actual;', 'r.volume+=actual;if(line==high)r.upperVol+=actual;'),
            ('double absoluteEnergyError=0', 'double upperVol=0,hot100=0,dose40=0,dose80=0,dose120=0; double absoluteEnergyError=0'),
            ('Mol q=a.x.p;', '''Mol q=a.x.p;
            if(a.t>=373.15)r.hot100+=m.step;
            const double weight=exp(40./R*(1./393.15-1./a.t));
            const double dz=m.step*q.c/(.80*101.325);
            r.dose40+=dz*weight;
            r.dose80+=dz*weight*weight;
            r.dose120+=dz*weight*weight*weight;''')])
            patch(cpp,[
            ('double wetVol=0.', 'std::array<double,365> highDay{},lowDay{},coldDay{};double highTotal=0,coldWork=0,leak=1.e3,hot100=0,d40=0,d80=0,d120=0; double wetVol=0.'),
            ('wetVol+=z.volume;', '''int day=i/(24*slots);
            highTotal+=z.upperVol;coldWork+=purgeBill.W;
            highDay.at(day)+=z.upperVol;lowDay.at(day)+=z.volume-z.upperVol;coldDay.at(day)+=purgeBill.vol;
            leak=min(leak,z.gas.c*(1./.995-1.)-z.gas.i);
            hot100+=z.hot100;d40+=z.dose40;d80+=z.dose80;d120+=z.dose120;
            wetVol+=z.volume;'''),
            ('<<wetVol<<', "<<highTotal<<','<<coldWork<<','<<leak<<','<<*std::max_element(highDay.begin(),highDay.end())<<','<<*std::max_element(lowDay.begin(),lowDay.end())<<','<<*std::max_element(coldDay.begin(),coldDay.end())<<','<<hot100<<','<<d40<<','<<d80<<','<<d120<<','<<wetVol<<"),
            ('"wet_m3,at_high,', '"high_volume,cold_work,room_mol_kg,high_day,low_day,cold_day,hot_100_s,dose40_s,dose80_s,dose120_s,wet_m3,at_high,')])
    return fix
def bank(hours):
    path=hours/'blocks.csv'
    with path.open('w') as f:
        f.write('series,hour,T,RH,p\n')
        for i in range(8760):
            c,r,p=BLOCKS[(i//SPAN)%len(BLOCKS)]
            f.write(f'blocks,{i},{c},{r},{p}\n')
    return path
def programs():
    yield 'old',0.,6.,1.5
    for t in [90,98,105,112]:
        for high,low in [(6.,1.5),(12.,3.),(24.,6.),(36.,9.),(48.,12.),(48.,24.),(60.,18.),(75.,24.)]:
            yield f'{t}_{int(high)}_{low:g}',t,high,low
def command(site,design,arm):
    tag,c,high,low=design
    _,source=setup('wall' if arm=='dense' else arm)
    f=source.split()
    assert f[7]=='218'
    f[4:6]=map(str,[high,low])
    if tag=='112_same':
        f[1]=str(.003*math.exp(20./.008314462618*(1./371.15-1./385.15)))
    if arm=='dense':
        from shape import panel
        ratio=float(tag.split('_')[1])
        f[13]=str(float(f[13])*ratio)
        s=panel(218,g=.00025,density=550)
        f[-4:]=map(str,[s['dp_Pa'],.35,(s['free_L_kg']-s['old_L_kg'])/1000,s['heat_capacity_added']])
    # Old reference is an adaptive cycle. iso=0 retains that rule.
    return f"{site} {' '.join(f)} {c}"
def execute(folder,small,queries):
    weather=bank(folder) if small else materialize(folder)
    hours=len(BLOCKS)*SPAN if small else 8760
    exe=transfer(folder,1 if small else 84,script(hours))
    cli=[str(exe),str(weather),'early','choose','store','material']
    payload='\n'.join([recipes()[0]]+[command(*q) for q in queries])+'\n'
    with subprocess.Popen(cli,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,cwd=SKY/'thermal') as proc:
        proc.stdin.write(payload);proc.stdin.close()
        for (site,(tag,t,p,q),arm),d in zip(queries,csv.DictReader(proc.stdout),strict=True):
            assert site==d['site']
            yield dict(model=arm,policy=tag,hot_C=t,high=p,low=q,hours=hours,**d)
        if proc.wait():raise RuntimeError(proc.returncode)
def run(dst,spec,small):
    def key(r):return (r['site'],r['policy'],r['model'])
    old={key(r):r for r in read(dst)} if dst.exists() else {}
    queries=[q for q in spec if (q[0],q[1][0],q[2]) not in old]
    if queries:
        with tempfile.TemporaryDirectory() as tmp:
            for r in execute(Path(tmp),small,queries):
                old[key(r)]=r
                print(len(old),*key(r),r['fault'],r['n'],r['reject'],r['last_h'],flush=True)
                new=dst.with_suffix('.part')
                save(new,old.values());new.replace(dst)
    save(dst,(old[s,t[0],a] for s,t,a in spec))
if __name__=='__main__':
    spec=[('blocks',d,m) for m in ('218','wall') for d in programs()]
    run(Path(sys.argv[1]).resolve(),spec,True)
