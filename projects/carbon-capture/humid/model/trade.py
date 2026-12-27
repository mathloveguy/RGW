"""Maintain 95% net capture at fixed water ratio. Vary holdup and pressure-side film."""
from temperatures import (prepare, rate, DENSITY, Pinch, Q, MASS, SPEC, charge,
                          ANNUITY, EXTRA, TARGET, write)
from geometry import limits


def cases():
    for frac in (0.,.005,.01,.05,.10,.20,1.):
        yield frac,5.,0.
    for external in (100.,500.,2000.,5100.):
        for thick in (5.,15.,50.):
            yield 0.,thick,external
    yield .05,50.,5100.


def compare():
    z=.0352
    for frac,thick,external in cases():
        top=None
        keep=None
        for p in range(15,71):
            try:
                terms=prepare(p,z,12,thick,external)
            except Pinch:
                continue
            for a in range(32,51):
                for t in range(125,151):
                    x=rate(p,z,a,t,terms,frac)
                    if x and (not top or x['cooling']<top['cooling']):
                        top=x
                        keep=terms
        tags=dict(returned=frac,film=thick,resistance=external)
        if not top:
            yield dict(tags,status='no_match')
            continue
        d,_,_,_=keep
        kg=MASS*d['gross']*top['seconds']
        first,later=charge(kg,SPEC).values()
        thermal=top['UA']*ANNUITY*500
        area=limits(dict(top,inventory=kg,thermal=thermal),.56)['area_bound']
        fixed=top['shared']-first-later-thermal*(1+EXTRA)
        price=(TARGET-fixed-first-later)/(ANNUITY*(1+EXTRA))
        yield dict(tags,status='priced',**top,kg=kg,first=first,later=later,thermal=thermal,
                   cycles=10*8760*.85*3600/top['seconds'],fixed_shared=fixed,
                   mol_in_void=2.125*DENSITY[top['hot'],top['bar']],
                   feed_m2=d['feed_m2'],product_m2=d['product_m2'],min_area=area,
                   hx_unit_limit=price/top['UA'],hx_area_limit=price/area)


if __name__=='__main__':
    write('trade.csv',compare())
