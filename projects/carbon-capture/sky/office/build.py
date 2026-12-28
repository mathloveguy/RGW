"""Build the offline atmospheric DAC decision calculator with frozen ledgers."""
from pathlib import Path
import csv,json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
def table(name):
    with (ROOT/name).open() as f:yield from csv.DictReader(f)
def build():
    props={r['recipe']:r for r in table('materials/joint.csv') if r['high']=='6'}
    base={(r['recipe'],r['site'],r['k']):r for r in table('materials/seasons.csv') if r['high']=='6'}
    raw=list(table('robust/results.csv'))
    for d in raw:
        if d['case']=='base' and d['arm'] in props:
            r=base[d['arm'],d['site'],d['k']]
            assert abs(float(d['track'])-float(r['total']))<.001
    extra=[dict(case='base',arm='6532',track=r['total'],**r)
           for r in base.values() if r['recipe']=='6532']
    stress=[dict(case='hardware',**d) for d in table('assembled/quotes.csv')]
    foil=[]
    for source,tag in [('quotes','foil'),('joint_quotes','joint')]:
        for r in table('foil/'+source+'.csv'):
            if r['installed']=='1.2':foil.append(dict(case=tag,track=r['total'],**r))
    skin=[]
    for r in table('skin/ledger.csv'):
        if r['meter']!='cap65':continue
        if r['status']=='pass':
            r.update(track=float(r['total'])+float(r['comp_adjust']),primary=r['adjusted12'])
        skin.append(dict(case='light_cap65',**r))
    quotes={(r['case'],r['arm'],r['site'],r['k']):r for r in table('purchase/allowance.csv')}
    history={}
    for d in raw+extra+stress+foil+skin:
        i=d['arm']
        if i not in props:continue
        z=history.setdefault(d['case'],{}).setdefault(i,[])
        r=dict(site=d['site'],rate=d['k'],status=d['status'])
        if d['status']=='pass':
            t=float(d['track']);m=float(d['kg_kg_y']);f=m*.476*float(props[i]['depth_mm'])
            if d['case']=='hardware':f/=1.05
            metal=0.
            if d['case'] in ('foil','joint','light_cap65'):
                f/=1.0165
                metal=float(d['foil'])
            n=float(d.get('cycles') or base[i,d['site'],d['k']]['cycles'])*.9
            q=quotes[d['case'],i,d['site'],d['k']]
            r.update(load=t,metal=metal,body=m,area=f,cycles=n,recovery=float(d['recovery']),
                     thermal=float(q['heat']),resist=float(q['resistance']))
            assert abs(t-float(q['E']))<.001 and abs(float(q['fixed'])-60/m-375/f-metal)<.001
            # Reconcile the embedded ledger against the original partial cost.
            bill=.012*t+60/m+375/f+metal
            assert abs(bill-float(d.get('primary') or d.get('subtotal') or d['subtotal12']))<.001
        z.append(r)
    assert all(len(r)==len({(v['site'],v['rate']) for v in r})==16 for g in history.values() for r in g.values())
    return history
if __name__=='__main__':
    values=build()
    print({k:{i:len(a) for i,a in g.items()} for k,g in values.items()})
    page=(HERE/'calculator.html.in').read_text()
    (ROOT/'output'/'air-cost.html').write_text(page.replace('__DATA__',json.dumps(values,separators=(',',':'))))
