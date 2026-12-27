"""Take the highest pressure first and empty the remaining hot charge to lower headers."""
import csv
from math import ceil
from paths import HERE
from front import Bed, R
from linked import Link, calibrate, unary, release, closed, COLD, HOT
from coupled import loop
from cost import HEAT, STEAM, ELEC, POWER, M

V=2.125


def power(p):
    a=int(p)
    return POWER[a]+(p-a)*(POWER[a+1]-POWER[a])


def compare(x,link,low):
    q=float(x['delivered'])
    y=float(x['vapor'])
    nc=q+float(x['left'])
    nw=y+float(x['retained'])
    # Treat every outlet as cooled at constant *total* pressure and dried for free.
    p1,w1 = closed(nc,nw,link,t=COLD)
    p2=float(x['final_pc'])
    w2=low-p2
    carbon=q+V/(10*R)*(p2/HOT-p1/COLD)
    water=y+V/(10*R)*(w2/HOT-w1/COLD)
    free=unary(w1,COLD)[0]-unary(w2,HOT)[0]
    # Average energy proxies. All heat of the solid's temperature swing is recovered.
    energy=(71.5*carbon+47*free+link.binding*(water-free))/(M*q)
    heat=HEAT*max(0.,energy-STEAM)
    peak=float(x['initial_bar'])
    assert peak>low and peak<69.
    def above(p):
        if p<=low:
            return q
        if p>=peak:
            return 0.
        sol=release(nc,nw,link,p)
        if sol['err']>1.e-6:
            sol=release(nc,nw,link,p,step_bar=.0005)
        assert sol['err']<1.e-5
        return sol['delivered']
    # Simultaneously test two outlets and bracket a continuously variable inlet
    # by assigning every quarter-bar parcel its higher and lower endpoint.
    high=10.5
    high_q=above(high)
    single=power(low)*ELEC
    two=single-(power(low)-power(high))*high_q/q*ELEC
    remain=q
    lo=hi=0.
    best=(single,low)
    for i in range(int(low*4)+1,ceil(peak*4)+1):
        p=i/4
        sent=above(p)
        slice_q=remain-sent
        assert slice_q>=-1.e-6
        lo+=slice_q*power(p)*ELEC/q
        hi+=slice_q*power(p-.25)*ELEC/q
        best=min(best,(single-(power(low)-power(p))*sent/q*ELEC,p))
        remain=sent
    assert lo-1.e-7<=best[0]<=two+1.e-6<=single+1.e-5
    return dict(q=q,water=y,peak=peak,last_pc=p2,above_10_5=high_q/q,
        reaction=energy,heat=heat,single=single,two=two,better_bar=best[1],
        best_two=best[0],continuous_min=lo,continuous_max=hi,
        energy_two=two+heat,energy_best=best[0]+heat,energy_optimistic=lo+heat)


def series(residual=False):
    with (HERE/'coupled.csv').open() as f:
        data=list(csv.DictReader(f))
    for water in (.0595,.00925):
        c=Bed(water=water,co2=.3075*(1-water)/.9405)
        for h in ((0.,47.,60.) if water==.0595 else (47.,60.)):
            link=calibrate(3.,2.,h) if h else Link()
            for p in ((2.5,2.,1.5,1.) if residual else (9.,10.5,7.,5.,3.)):
                if p>=9:
                    x,=[r for r in data if r['tag'] in ('raw','limited') and
                        int(r['n'])==48 and float(r['water_in'])==water and
                        float(r['bar'])==p and int(r['nu'])==(2 if h else 0) and
                        float(r['H'])==(h or 47.)]
                    status,it=x['result'],x['cycles']
                else:
                    status,it,x=loop(c,link,p)
                base=dict(water_in=water,H=h,bar=p,status=status,iterations=it)
                yield dict(base,**compare(x,link,p)) if status=='closed' else base


if __name__=='__main__':
    import sys
    residual=sys.argv[1:]==['--low']
    name='residual.csv' if residual else 'cascade.csv'
    keys=('water_in H bar status iterations q water peak last_pc above_10_5 reaction '
          'heat single two better_bar best_two continuous_min continuous_max '
          'energy_two energy_best energy_optimistic').split()
    with (HERE/name).open('w',newline='') as f:
        writer=csv.DictWriter(f,keys,lineterminator='\n')
        writer.writeheader()
        for row in series(residual):
            writer.writerow({k:round(v,8) if isinstance(v,float) else v for k,v in row.items()})
            f.flush()
