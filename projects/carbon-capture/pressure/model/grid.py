"""Coarse pressure search followed by finer evaluation of candidate regions."""
from dataclasses import replace
from heapq import nsmallest
from common import write
from plant import Train, Z, CHEAP, score
from time import monotonic


def scan(b,pressures,ads,hot,swings,water=(Z,)):
    for z in water:
        for p in pressures:
            for a in ads:
                for t in hot:
                    for q in swings:
                        x=score(b,p,a,t,z,q)
                        if x is not None:
                            yield x


def large(b,full=False,water=(Z,),pressures=None):
    if full:
        return scan(b,range(15,71) if pressures is None else pressures,
                    range(32,51),range(125,151),[2.42],water)
    return scan(b,sorted(set([15,40,41,66,70]+list(range(16,71,2)))) if pressures is None else pressures,
                range(32,47,2),range(128,151,2),[1.5,1.95,2.25,2.42,2.6,2.75],water)


def best(b,rows,tag,n=12):
    count=0
    def candidates():
        nonlocal count
        for row in rows:
            count+=1
            yield row
    pool=nsmallest(n,candidates(),key=lambda x:x['total'])
    if not pool:
        return None
    revised=[score(b,x['bar'],x['cold'],x['hot'],x['z'],x['q'],detail=1) for x in pool]
    return dict(tag=tag,choices=count,**min(revised,key=lambda x:x['total']))


def options():
    for tag,b in [('relaxed',Train()),('relaxed_10y',Train(turns=300000)),
                  ('relaxed_low',Train(shell=CHEAP,basis='fob')),
                  ('relaxed_costly',Train(thermal=500.,basis='utility')),
                  ('relaxed_new_cooling',Train(cooling=True)),('relaxed_chill',Train(chiller=True)),
                  ('relaxed_dry30',Train(precool=30.)),('relaxed_aged',Train(retain=.9)),
                  ('relaxed_half_wall',Train(steel=.5)),('relaxed_slab',Train(surface=320.47)),
                  ('relaxed_resistance',Train(external=500.))]:
        yield tag,b,True
    for void in (2.125,1.,.6,.25,.1):
        for stages in (-1,0,1,3,6,10,16,25,40,64):
            yield f'V{void}_eq{stages}',Train(N=stages,void=void),False


def run():
    start=monotonic()
    for tag,b,full in options():
        water=(.05,.055,.06) if b.precool==30. else (Z,)
        win=best(b,large(b,full,water),tag)
        if win:
            print(round(monotonic()-start,1),tag,win['choices'],win['bar'],win['cold'],win['hot'],
                  win['q'],round(win['total'],5),flush=True)
            yield win
        else:
            print(tag,'none',flush=True)


if __name__=='__main__':
    write('grid',run())
