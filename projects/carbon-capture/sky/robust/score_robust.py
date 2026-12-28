"""Compare two independent stress histories with their own matching controls."""
from series import panel,sys,Path,HERE,cards
from summary import save,read,MW,defaultdict,median
from budget import evaluate
import csv
def table(name):
    with (HERE.parent/name).open() as f:
        for r in csv.DictReader(f):
            yield r

def baseline():
    for r in table('choice/costs.csv'):
        if r['bed']!='A' or r['model']=='large':continue
        yield dict(arm=r['model'],site=r['site'],k=float(r['k']),status=r['status'],rejected=float(r['rejected']),
            kg_kg_y=float(r['kg_y']),recovery=float(r['recovery']),subtotal=float(r['primary']),
            power=float(r['power']),heat=float(r['heat']),dry=float(r['worst_dry']))
    for r in table('materials/seasons.csv'):
        if r['recipe'] not in ('7269','218') or r['high']!='6':continue
        yield dict(arm=r['recipe'],site=r['site'],k=float(r['k']),status=r['status'],rejected=float(r['reject']),
            kg_kg_y=float(r['kg_kg_y']),recovery=float(r['recovery']),subtotal=float(r['subtotal12']),
            power=float(r['power']),heat=float(r['heat']),dry=float(r['dry']),track=float(r['total']),
            price5=float(r['tariff5']),reprice12=float(r['annual_price_12']),reprice30=float(r['annual_price_30']))

def stress(path):
    co=cards()
    for task,d in zip(panel(),read(path),strict=True):
        site,m,k,u,j,p,q,cap=task[:8]
        assert (d['site'],d['type'],d['rate'],d['U'],d['valve'])==tuple(task[:5])
        arm=('single' if p==q else 'split') if m<0 else str(int(task[8]))
        e=evaluate(d)
        r=dict(arm=arm,site=site,k=k,status=e['status'],rejected=d['reject'],last_h=d['last_h'],
            cycles=d['n'],fault=d['fault'],dry=d['worst_dry'])
        if e['status']=='pass':
            body=e['kg_kg_y']
            r.update(kg_kg_y=body,recovery=e['recovery'],power=e['power_kWh'],heat=e['heat_GJ'])
            if m<0:r['subtotal']=e['gross_heat_subtotal']
            else:
                face=body*.001*476.*float(co[int(arm)]['depth_mm'])
                cheap=60/body+375/face
                other=3820/body+2250/face
                track=e['power_kWh']+(d['track06']+d['gap_heat'])/(3.6*d['credit']*MW)
                r.update(track=track,subtotal=cheap+.012*track,price5=(5-cheap)*1000/track,
                         reprice12=other+.012*track,reprice30=other+.030*track)
        yield r
def calculate():
    b=list(baseline())
    bench={(r['arm'],r['site'],r['k']):r for r in b}
    for label,rows in [('base',b),('matched',stress(HERE/'matched.csv')),('impaired',stress(HERE/'impaired.csv'))]:
        for row in rows:
            old=bench[row['arm'],row['site'],row['k']]
            if row['status']=='pass':
                row.update(product_change_pct=100*(row['kg_kg_y']/old['kg_kg_y']-1),
                           extra=row['subtotal']-old['subtotal'])
            yield dict(case=label,**row)
def summarize(data):
    g=defaultdict(list)
    for d in data:g[d['case'],d['arm']].append(d)
    for (case,arm),all_rows in g.items():
        ok=[x for x in all_rows if x['status']=='pass']
        z=dict(case=case,arm=arm,passed=len(ok),interrupted=sum(d.get('fault',0)!=0 for d in all_rows),
               rejected=sum(d['rejected'] for d in all_rows))
        if ok:
            for v in ('recovery','subtotal','extra','product_change_pct','price5','track','reprice12','reprice30'):
                if v not in ok[0]:continue
                x=[r[v] for r in ok]
                z.update({v+'_min':min(x),v+'_median':median(x),v+'_max':max(x)})
        yield z
def comparisons(data):
    g=defaultdict(dict)
    for d in data:g[d['case'],d['site'],d['k']][d['arm']]=d
    for (case,site,k),d in g.items():
        assert len(d)==4
        z=dict(case=case,site=site,k=k)
        for x,y,cols in [('single','split',['subtotal']),('7269','218',['subtotal','reprice12','reprice30'])]:
            if d[x]['status']==d[y]['status']=='pass':
                for field in cols:z[x+'_minus_'+y+'_'+field]=d[x][field]-d[y][field]
        yield z
if __name__=='__main__':
    data=list(calculate())
    save(HERE/'results.csv',data)
    save(HERE/'summary.csv',list(summarize(data)))
    save(HERE/'comparisons.csv',list(comparisons(data)))
