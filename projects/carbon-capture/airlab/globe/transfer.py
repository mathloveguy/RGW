"""Fixed global annual comparisons. Previous control records are reused."""
import csv,gzip,os,shutil,sys,tempfile,subprocess
from pathlib import Path
from fetch import read,HERE,SKY
sys.path.insert(0,str(HERE.parent/'cassette'))
from replay import transfer,run
from shape import save
HIST=84
def recipes():
    raw=subprocess.check_output([sys.executable,'-B',str(SKY/'robust/series.py')],text=True).splitlines()
    return raw[0],list(run(250,.35,raw[1:]))
def existing():
    packed=read(SKY/'assembled'/'hardware.csv')
    wall=HERE.parent/'cassette'/'raw.csv'
    plates={int(r['id']):r for r in read(wall) if float(r['slit_um'])==250 and float(r['cold_end_kPa'])==.35} if wall.exists() else {}
    for r,command in recipes()[1]:
        i=r['id']
        if float(command.split()[2])!=.003:continue
        h=packed[i]
        for code in [r['arm']]+(['wall'] if r['arm']=='218' and i in plates else []):
            x=plates[i] if code=='wall' else h
            yield dict(model=code,**{k:x[k] for k in h})
def setup(model):
    origin='218' if model=='wall' else model
    row,line=next((d,line) for d,line in recipes()[1] if d['arm']==origin)
    v=line.split()
    assert v[2]=='0.003'
    if model!='wall':v[-4:]=['-1','1','0','0']
    return row,' '.join(v[1:])
def materialize(folder):
    target=folder/'weather.csv'
    with gzip.open(HERE/'weather.csv.gz','rb') as f,target.open('wb') as o:
        shutil.copyfileobj(f,o)
    return target
def keys():
    x=read(HERE/'manifest.csv')
    assert len(x)==HIST and len({r['series'] for r in x})==HIST
    assert all(int(d['hours'])==8760 for d in x)
    return sorted([r['series'] for r in x],key=lambda t:(t[-4:],t))
def execute(exe,weather,model,tags):
    _,line=setup(model)
    cli=[str(exe),str(weather),'early','choose','store','material']
    header=recipes()[0]
    payload='\n'.join([header]+[tag+' '+line for tag in tags])+'\n'
    with subprocess.Popen(cli,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,cwd=SKY/'thermal') as proc:
        proc.stdin.write(payload);proc.stdin.close()
        for tag,d in zip(tags,csv.DictReader(proc.stdout),strict=True):
            assert d['site']==tag
            yield dict(model=model,**d)
        if proc.wait():raise RuntimeError(proc.returncode)
def main(folder,dst,models):
    def key(r):return (r['model'],r['site'])
    tags=keys()
    history={key(r):r for r in existing() if r['model'] in models}
    if dst.exists():history.update({key(r):r for r in read(dst)})
    io=materialize(folder)
    exe=transfer(folder,HIST)
    # One exact old-weather comparison catches changes to flags, forcing or controls.
    test,=execute(exe,io,'218',['phoenix_2023'])
    old=history[key(test)]
    for k in test:
        if k not in ('model','site'):
            assert abs(float(test[k])-float(old[k]))<1.e-6*max(1.,abs(float(old[k]))),(k,test[k],old[k])
    print('control passed',flush=True)
    for model in models:
        todo=[s for s in tags if (model,s) not in history]
        if not todo:continue
        for r in execute(exe,io,model,todo):
            history[key(r)]=r
            print(len(history),model,r['site'],r['n'],r['fault'],r['reject'],flush=True)
            nxt=dst.with_suffix('.partial')
            save(nxt,history.values());nxt.replace(dst)
    save(dst,(history[model,s] for model in models for s in tags))
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        main(Path(tmp),Path(sys.argv[1]).resolve(),sys.argv[2:] or ['218','7269','split','wall'])
