"""Cost versus the largest contact count per branch at fixed heat and gas clearance."""
from csv import DictWriter,DictReader
from pathlib import Path
from price import old, old_t, old_u, media_s, ann_u, price_one, weights, heats
from pair import H, cuts, L, TC, energy, V
from steps import run
from math import inf

def sweep(record,head=.001,grid=range(46),c_ads=None,feeds=()):
    import io
    with io.StringIO() as stream:
        writer=None
        for i in grid:
            f=i/1.e4
            for k,h,w in zip(cuts,heats,weights):
                try:
                    r=price_one(h,run(h,head,.5,H*f,c_ads=c_ads,feeds=feeds),H*f,c_ads)
                except ValueError as e:
                    if str(e) not in ('stalled pressure transfer','insufficient step clearance'):
                        raise
                    continue
                r['transfer']-=(H*(1-f)-L)*energy(L,TC)/L
                base=old['budgeted']+(r['seconds']-old_t)*media_s+(r['u']-old_u)*ann_u
                data=dict(cut=k,h=h,w=w,f=f,d=H*f,head=head,base=base,**r)
                if not writer:
                    writer=DictWriter(stream,fieldnames=data.keys())
                    writer.writeheader()
                writer.writerow(data)
        record.write_text(stream.getvalue())

def opt(record,t=.5):
    with record.open() as f:
        rows=[{k:float(v) for k,v in r.items()} for r in DictReader(f)]
    def cost(r): return r['base']+2*t*media_s*r['count']
    def avg(rs,fn): return sum(fn(r)*r['w'] for r in rs)
    best=[min((r for r in rows if r['cut']==k),key=cost) for k in cuts]
    print('seconds, cheapest unconstrained, range counts',t,round(avg(best,cost),7),
          min(r['count'] for r in best),max(r['count'] for r in best))
    last=inf
    for N in range(1,301):
        ok=[[r for r in rows if r['cut']==k and r['count']<=N] for k in cuts]
        if min(map(len,ok))==0: continue
        rs=[min(grp,key=cost) for grp in ok]
        bill=avg(rs,cost)
        if bill<=5.84:
            print('smallest passing max, price, previous price',N,round(bill,7),round(last,7))
            print('mean f, count, seconds, engagements per 10 years',
                  *(round(avg(rs,fn),7) for fn in [lambda r:r['f'],lambda r:r['count'],
                    lambda r:r['seconds']+2*t*r['count'],lambda r:2*r['count']*8760*.85*3600*10/(r['seconds']+2*t*r['count'])]))
            print('return bps by cut',*[round(1.e4*r['f']) for r in rs])
            print('count by cut',*[int(r['count']) for r in rs])
            break
        last=bill

def scan_side():
    from boost import plan
    path=Path('side.csv')
    schedule=plan([(125,145,130),(105,130,110),(90,110,95)])
    sweep(path,grid=range(81),c_ads='law',feeds=schedule)
    for t in [0.,.5,1.,3.]: opt(path,t)

if __name__=='__main__':
    path=Path('recover.csv')
    sweep(path)
    for t in [0.,.5,3.]: opt(path,t)
    scan_side()
