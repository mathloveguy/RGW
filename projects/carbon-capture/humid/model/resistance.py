"""Boundary-layer, leakage and water-pinch checks for tandem drying."""
from optimize import candidate, write
from tandem import Film, C, K, GPU, PRESS, R_GAS, membranes, Pinch

def test(p,thick,rs,heel=2000.,feed=False,n=2048):
    m = Film(thickness=thick,external=rs)
    feed_mat = Film(thickness=thick,external=500. if feed else 0.)
    try:
        x = membranes(p,.036,lo=feed_mat,hi=m,tail_ppm=heel,n=n)
    except Pinch:
        return None
    return x


def stress():
    for p,stages in ((28,5),(32,12)):
        for feed in (False,True):
            for rs in (0.,100.,250.,500.,1000.,2000.,3000.,4000.,5100.):
                for thick in (5.,15.,50.):
                    info = dict(bar=p,stages=stages,film_um=thick,product_R=rs,feed_R=500.*feed)
                    sol = test(p,thick,rs,feed=feed)
                    if sol is None:
                        yield dict(info,status='pinch_or_loss')
                        continue
                    x = candidate(p,.036,20.,stages,divisions=2048,film=thick,
                           hi=Film(thickness=thick,external=rs),
                           lo=Film(thickness=thick,external=500.*feed))
                    prices = dict(partial=x['partial'],with_cooling=x['including_cooling']) if x else {}
                    ppm = sol['product_m2']*GPU*PRESS/K*1.e6
                    yield dict(info,status='candidate' if x else 'no_heat_solution',
                               capture=sol['capture'],feed_m2=sol['feed_m2'],product_m2=sol['product_m2'],
                               carbon_leak_pct=100*sol['product_loss']/C,ppm_per_gpu=ppm,
                               max_inert_gpu=300/ppm,**prices)


def thresholds():
    for p in (28,32):
        for film in (5.,15.,50.):
            lo,hi = 0.,5.e4
            for _ in range(22):
                value=(lo+hi)/2
                if test(p,film,value,n=256):
                    lo=value
                else:
                    hi=value
            print('bar, film um, practical numerical crossover s/m at 95%',p,film,lo,hi)
        # At the dry end, no driving force if incoming residue exceeds this fraction.
        print('maximum H2O ppm entering high side sweep',200*p/1.4)


if __name__=='__main__':
    print('external limit for 5100 s/m at 45 C',1/(5100*GPU*R_GAS*318.15))
    thresholds()
    write('resistance.csv',stress())
