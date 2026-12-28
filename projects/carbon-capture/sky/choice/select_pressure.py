"""Select robust settings on the artificial grid. Annual records do not enter the ranking."""
from training import HERE,sys,train,csv,parameters,Path
from summary import read,rate,save,defaultdict
def weighted(rows,field):
    return sum(x[field]*x['kg_kg_y'] for x in rows)/sum(x['kg_kg_y'] for x in rows)
def score(path):
    data=defaultdict(list)
    for inp,d in zip(train(),read(path),strict=True):
        assert d['id']==inp[0] and d['rate']==inp[5]
        b='A' if inp[1]<0 else '7269'
        high,low=inp[-2:]
        data[b,high,low].append(rate(d))
    rows=[];best={}
    for (b,p,q),trial in data.items():
        assert len(trial)==18
        ok=[x for x in trial if x['status']=='pass']
        entry=dict(bed=b,high=p,low=q,single=int(p==q),passed=len(ok))
        if len(ok)==18:
            field='gross_heat_subtotal' if b=='A' else 'electric_subtotal_12'
            for j,k in [('fast',.01),('slow',.003)]:
                r=[x for x in ok if x['rate']==k]
                entry[j]=weighted(r,field)
                entry[j+'_output']=sum(x['kg_kg_y'] for x in r)/9
                entry[j+'_work']=weighted(r,'power_kWh')
                entry[j+'_heat']=weighted(r,'heat_GJ')
            entry['score']=max(entry['fast'],entry['slow'])
            key=b,p==q
            if key not in best or entry['score']<best[key]['score']:best[key]=entry
        rows.append(entry)
    assert len(best)==4
    save(HERE/'training.csv',rows);save(HERE/'selected.csv',list(best.values()))

def choices():
    d={}
    with (HERE/'selected.csv').open() as f:
        for r in csv.DictReader(f):
            d[r['bed'],int(r['single'])]=float(r['high']),float(r['low'])
    return d
def panel():
    d=choices()
    with (HERE.parent/'relay/sources.csv').open() as f:
        sites=[r['series'] for r in csv.DictReader(f)]
    for body in ('A','7269'):
        for k in [.003,.01]:
            for site in sites:
                for key,cap in [(1,3.),(0,3.),(1,12.)]:
                    a,z=d[body,key]
                    yield site,(-1 if body=='A' else 1),k,.30,13,a,z,cap
if __name__=='__main__':
    score(Path(sys.argv[1]))
    print(*parameters())
    for x in panel():print(*x)
