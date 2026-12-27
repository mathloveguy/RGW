"""Stabilize the wet bed first, then turn on the losses and test a small recovery margin."""
import csv
from dataclasses import replace
from interface import HERE, solve, CO2
from coupled import load
from linked import release
from cascade import compare, power
from cost import HEAT, ELEC, STEAM

TARGET = .9502


def confirm(y,h,ppm,pre,n,r_ext):
    p=10.5
    info={}
    status,i,row=solve(y,h,ppm,pre,p=p,n=n,warm=True,target=TARGET,r_ext=r_ext,details=info)
    result=dict(y=y,h=h,ppm=ppm,pre=pre,cells=n,external=r_ext,status=status,outer=i)
    if status!='closed':
        return result
    c,w=info['state']
    b=info['bed']
    link=info['link']
    d=info['mem']
    history=[]
    # Fix the operating point, repeat and debit inventory drift before counting product.
    for _ in range(25):
        charge=load(replace(b,initial=c,retained=w,cp=b.cp+.075*w),link)
        if not charge:
            return dict(result,status='restart_failure')
        out=release(c+charge['q'],w+charge['water'],link,p,step_bar=.002)
        assert out['status']=='open' and out['err']<.00001
        nc=c+charge['q']-out['delivered']
        nw=w+charge['water']-out['vapor']
        gross=d['feed_co2']*b.goal*out['delivered']/charge['q']
        net=(gross-d['product_drain']-d['product_loss'])/CO2
        history.append((net,abs(nc-c),abs(nw-w),out['min_pc']))
        c,w=nc,nw
    a=compare(dict(out,left=c,retained=w),link,p)
    # Ignore all solid sensible heat, all capital and any energy for cooling.
    reaction=a['reaction']*d['gross']
    energy=max(0.,reaction-STEAM)*HEAT+ELEC*power(p)
    return dict(result,bed_capture=b.goal,net_min=min(x[0] for x in history),
                max_delta_c=max(x[1] for x in history),max_delta_w=max(x[2] for x in history),
                minimum_pc=min(x[3] for x in history),q=out['delivered'],z=out['vapor']/out['delivered'],
                ads_s=charge['seconds'],sweep_ppm=row['tail_ppm'],reaction_GJ_t=reaction,
                heat_and_power=energy,feed_area=row['feed_area'],product_area=row['product_area'])


if __name__=='__main__':
    cols=('y h ppm pre cells external status outer bed_capture net_min max_delta_c max_delta_w '
          'minimum_pc q z ads_s sweep_ppm reaction_GJ_t heat_and_power feed_area product_area').split()
    with (HERE/'verify_wet.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,cols,lineterminator='\n')
        writer.writeheader()
        for trial in ((.00925,60.,350,15.,48,0.),(.013,60.,425,20.,48,0.),
                      (.013,60.,425,20.,48,100.),(.00925,47.,425,15.,48,0.),
                      (.00925,60.,350,15.,96,0.),(.013,60.,425,20.,96,0.)):
            x=confirm(*trial)
            writer.writerow({k:round(v,10) if isinstance(v,float) else v for k,v in x.items()})
            f.flush()
