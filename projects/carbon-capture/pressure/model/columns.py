"""Shortlist continuous-flow designs by deterministic coordinate searches and refine them."""
from retune import link, write, solve, record, TA, TD, PER, X, sys, CLOCK, monotonic
from functools import lru_cache

@lru_cache(None)
def coarse(n,period,a,d,beta,bias,slope):
    if not (1020<=period<=2100 and 0.24<a<.7 and .12<d<.5 and
            period*(1-a-d)>180 and n*a>=1 and n*d>=1):
        return 1e6
    if abs(beta)>1.8 or min(bias+.5*slope,bias-.5*slope)<-.09: return 1e6
    y=solve(period*a,period*d,period,n,1,72,beta,bias,slope)
    return y['mixed'] if y else 1e6


def improve(point,adjust):
    n,period,a,d,beta,bias,slope=point
    winner=coarse(*point)
    for step in (1.,.5,.25):
        for i in ([4,1,2,3,0,5,6] if adjust else [4,1,2,3,0]):
            n,period,a,d,beta,bias,slope=point
            choices=[range(6,13),[period+j*step*80 for j in range(-3,4)],
                 [a+j*step*.04 for j in range(-3,4)]+[j/n+.0001 for j in range(2,7)],
                 [d+j*step*.035 for j in range(-3,4)]+[j/n+.0001 for j in range(1,5)],
                 [beta+j*step*.25 for j in range(-3,4)],
                 [bias+j*step*.04 for j in range(-3,4)],
                 [slope+j*step*.08 for j in range(-3,4)]][i]
            for value in choices:
                param=point[:i]+(value,)+point[i+1:]
                cost=coarse(*param)
                if cost<winner:
                    point=param
                    winner=cost
    if winner<1e6:
        print('coarse',round(monotonic()-CLOCK,1),winner,point,flush=True)
        return point


def run():
    seeds=[(7,PER,TA/PER,TD/PER,0.,0.,0.),(8,1450.,.50,.251,0.,0.,0.),
           (6,1500.,.501,.22,.25,0.,0.),(9,1520.,.45,.231,.4,0.,0.),
           (10,1330.,.41,.25,.2,0.,0.)]
    pool=[]
    for adjust in (False,True):
        print('allow shift',adjust,flush=True)
        for p in seeds:
            x=improve(p,adjust)
            if not x: continue
            n,period,a,d,beta,bias,slope=x
            kw=dict(ta=period*a,td=period*d,period=period,n=n,beta=beta,bias=bias,slope=slope)
            row=solve(**kw,m=3,s=260,exact=True)
            if row:
                pool.append((row['mixed'],x,kw))
                yield record('shifted' if adjust else 'redistribute',row)
        if pool:
            seeds=[x for c,x,k in sorted(pool)[:3]]+seeds[:1]
    for _,x,kw in sorted(pool)[:2]:
        for m,s in [(6,480),(10,800)]:
            y=record('refined',solve(**kw,m=m,s=s,exact=True))
            if y: yield y
    print('cache',coarse.cache_info(),flush=True)


if __name__=='__main__':
    link(sys.argv[1])
    write('columns',run())
