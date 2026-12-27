"""Total vs partial pressure in the wet discharge. Also test a nonzero CO2 loss budget."""
from release import Bed, Release, Heating, repeat, HERE, csv


def tests():
    for bar in (9, 10, 10.5, 11, 11.5, 12, 13, 14):
        for target in (.95,.96):
            yield 'kiln',Bed(goal=target),Release(bar=bar,void=2.125),Heating()
    for v in (.425, 2.125):
        for p in (11.,12.):
            yield 'high_cooling',Bed(ua=11448),Release(bar=p,void=v),Heating()
            yield 'strong_hot',Bed(),Release(bar=p,void=v,co_shift=1.5),Heating()
            yield 'humid_both',Bed(cold_shift=1.5),Release(bar=p,void=v,co_shift=1.5),Heating()
    yield 'fine',Bed(cells=96,dt=.5),Release(bar=11,void=2.125),Heating(dt=1.)


def write():
    keys = 'min_pc max_pc delivered above vapor on_s ads_s err_C err_W'.split()
    with (HERE/'header.csv').open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow('tag bar capture V status steps'.split()+keys)
        for tag,c,r,h in tests():
            status,n,row = repeat(c,r,h,limit=130)
            writer.writerow([tag,r.bar,c.goal,r.void,status,n]+[f'{row[k]:.8f}' if row else '' for k in keys])
            f.flush()


if __name__ == '__main__':
    write()
