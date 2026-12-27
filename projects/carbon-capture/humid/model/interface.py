"""Iterate wet contactor loading and both membrane losses at a fixed bed inlet humidity."""
import csv
from paths import HERE
from coupled import Bed, calibrate, loop
from tandem import Film, CO2, D, INERT, Pinch, membranes



def solve(y,h,ppm,pre=20.,p=10.5,film=5.,r_ext=0.,n=48,tau=10.,warm=False,target=.95,details=None):
    """No purge loss. Optionally keep all inventory between commissioning steps."""
    link=calibrate(3,2,h)
    co2=CO2*(1-y)/D
    goal=.95
    start=(0.,0.)
    for i in range(1,9):
        bed = Bed(tau=tau,water=y,co2=co2,goal=goal,cells=n,dt=48/n)
        status,cycles,x=loop(bed,link,p,limit=500,eps=.00001,start=start)
        if status!='closed':
            return status,i,{}
        if warm:
            start=(x['left'],x['retained'])
        z=x['vapor']/x['delivered']
        take=goal*co2
        tail=(y-z*take)/(1-(1+z)*take)
        if not 0<=tail<ppm*1.e-6*p/1.4:
            return 'sweep_wet',i,{}
        try:
            data=membranes(p,z,t=pre,ppm=ppm,tail_ppm=tail*1.e6,target=target,
                           lo=Film(thickness=film),hi=Film(thickness=film,external=r_ext),n=1024)
        except Pinch:
            return 'pinch_or_loss',i,{}
        new_goal=data['capture']
        new_co2=data['feed_co2']*(1-y)/(INERT+data['feed_co2'])
        if max(abs(new_co2-co2),abs(new_goal-goal))<1.e-6:
            # Check continuity at both membrane/bed boundaries.
            water=z*data['gross']*target*CO2+data['tail_water']
            wet=water+INERT+data['feed_co2']
            actual=(goal*data['feed_co2']-data['product_drain']-data['product_loss'])/CO2
            assert abs(actual-target)<1.1e-6 and abs(water/wet-y)<1.e-6
            if details is not None:
                details.update(bed=bed,link=link,state=start,mem=data)
            return 'closed',i,dict(bed_capture=goal,net_capture=actual,co2=co2,
                co2_per_kg=x['delivered'],z=z,tail_ppm=tail*1.e6,minimum_pc=x['min_pc'],
                feed_area=data['feed_m2'],product_area=data['product_m2'],
                water_error=water/wet-y,carbon_error=actual-target,cycles=cycles)
        goal,co2=new_goal,new_co2
    return 'outer_limit',i,{}


def cases():
    for y,pre in ((.00925,15.),(.013,20.),(.02,25.)):
        for ppm in (350,425,475):
            yield y,60.,ppm,pre,0.,48
    for ppm in (425,475):
        yield .00925,47.,ppm,15.,0.,48
        yield .013,60.,ppm,20.,100.,48
    yield .013,60.,475,20.,0.,96


def slower():
    for tau in (15.,20.):
        for h,ppm,r in ((60.,350,0.),(60.,425,100.),(47.,425,0.)):
            yield tau,h,ppm,r


if __name__=='__main__':
    import sys
    slow = sys.argv[1:]==['--long']
    warm = sys.argv[1:]==['--warm']
    name = 'long.csv' if slow else ('warm.csv' if warm else 'interface.csv')
    with (HERE/name).open('w',newline='') as out:
        keys=('water_in H ppm pre R_ext cells status outer bed_capture net_capture co2 '
              'co2_per_kg z tail_ppm minimum_pc feed_area product_area water_error carbon_error cycles').split()
        if slow:
            keys.insert(0,'tau')
        writer=csv.DictWriter(out,keys,lineterminator='\n')
        writer.writeheader()
        trials = ((tau,.013,h,ppm,20.,r,48) for tau,h,ppm,r in slower()) if slow else (
            (10.,*spec) for spec in cases())
        for tau,y,h,ppm,t,r,n in trials:
            status,i,x=solve(y,h,ppm,t,r_ext=r,n=n,tau=tau,warm=warm)
            row=dict(water_in=y,H=h,ppm=ppm,pre=t,R_ext=r,cells=n,status=status,outer=i,**x)
            if slow:
                row['tau']=tau
            writer.writerow({k:round(v,9) if isinstance(v,float) else v for k,v in row.items()})
            out.flush()
