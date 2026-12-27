"""Compare independent price and physical changes. Finite grids, no global optimality claim."""
from dataclasses import replace
from heapq import nsmallest
from time import monotonic
from common import write
from plant import Train, score, Z, CHEAP


def options():
    base=Train()
    active=Train(coolant=2.,dynamic=True)
    wall=replace(active,joint=140.)
    light=replace(active,joint=275.9,usd_lb=6.23,thermal=150.)
    for tag,b in [('separate',base),('separate_live',replace(base,dynamic=True)),
                  ('finite_cooling',active),('low_head',replace(active,head=20.)),
                  ('age_10pct',replace(active,retain=.9)),
                  ('age_20pct',replace(active,retain=.8)),
                  ('separate_discount',replace(active,shell=CHEAP,basis='fob')),
                  ('joint_140',wall),('joint_120',replace(wall,joint=120.7,usd_lb=4.33)),
                  ('joint_light',light),('joint_light_20',replace(light,head=20.))]:
        yield tag,b,False
    for tag,b in [('separate',active),('light',light),('light_20',replace(light,head=20.))]:
        for v in (2.125,.6,.25):
            for n,discharge in [(0,0),(4,0),(0,3),(4,3)]:
                if v==2.125 and n==discharge==0:
                    continue
                yield f'{tag}_V{v}_N{n}_out{discharge}',replace(
                    b,N=n,void=v,discharge=discharge),False
    for tag,b in [('at66',active),('at66_light',light),
                  ('at66_13',replace(active,transfer=2,returns=13)),
                  ('at66_100',replace(active,transfer=2,returns=100)),
                  ('at66_dense',replace(light,N=0,void=.25,discharge=3))]:
        yield tag,b,True


def find(b,at66=False):
    # Read the most promising pressure regions using the reference outlet moisture.
    seen={}
    def point(p,a,t,q,z,u,r):
        key=p,a,t,q,z,u,r
        if key in seen:
            return seen[key]
        cfg=replace(b,units=u,coolant=r)
        x=score(cfg,p,a,t,z,q)
        seen[key]=(x['total'] if x else 1e6,key)
        return seen[key]

    coarse=[]
    for p in ([66] if at66 else [15,20,25,30,35,40,45,50,55,60,66,70]):
        for a in (33,35,37,39,42):
            for t in (140,144,146,148):
                for q in (1.65,2.15,2.42,2.65):
                    y=point(p,a,t,q,Z,24,b.coolant)
                    if y[0]<1e6:
                        coarse.append(y)
    if not coarse:
        return None
    # Start from three distinct pressure/temperature basins and the best remaining combinations.
    initial=[]
    for x in sorted(coarse):
        if not any(abs(x[1][0]-y[1][0])<5 and abs(x[1][1]-y[1][1])<2 for y in initial):
            initial.append(x)
        if len(initial)==5:
            break
    humidity=(.028,.032,.034,.0352,.036,.038,.04,.045)
    for start in initial:
        cur=start
        for step in range(3):
            p,a,t,q,z,u,r=cur[1]
            if not at66:
                cur=min([cur]+[point(i,a,t,q,z,u,r)
                               for i in range(max(15,p-7),min(70,p+7)+1)])
            p,a,t,q,z,u,r=cur[1]
            cur=min([cur]+[point(p,i,j,q,z,u,r) for i in range(max(32,a-4),min(a+4,50)+1)
                           for j in range(max(125,t-4),min(150,t+4)+1)])
            p,a,t,q,z,u,r=cur[1]
            cur=min([cur]+[point(p,a,t,i/100,z,u,r) for i in range(120,291,5)])
            p,a,t,q,z,u,r=cur[1]
            cur=min([cur]+[point(p,a,t,q,i,u,r) for i in humidity])
            p,a,t,q,z,u,r=cur[1]
            rises=[0.] if r==0 else [i/4 for i in range(3,min(41,4*(a-30)))]
            cur=min([cur]+[point(p,a,t,q,z,i,j) for i in range(6,33) for j in rises])
    winner=None
    for _,(p,a,t,q,z,u,r) in nsmallest(24,seen.values()):
        x=score(replace(b,units=u,coolant=r),p,a,t,z,q,detail=1)
        if x and (winner is None or x['total']<winner['total']):
            winner=dict(rise_K=r,**x)
    return dict(attempts=len(seen),**winner)


def cases():
    start=monotonic()
    for name,b,at66 in options():
        y=find(b,at66)
        if y:
            print(round(monotonic()-start,1),name,y['bar'],y['q'],y['units'],
                  y['cold'],y['hot'],round(y['total'],5),flush=True)
            yield dict(tag=name,**y)
        else:
            print(name,'no point',flush=True)


if __name__=='__main__':
    write('routes',cases())
