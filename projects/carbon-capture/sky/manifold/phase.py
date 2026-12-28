"""Reconstruct a 1 kg manifold from the post-selection 10 g withdrawal traces."""
from pathlib import Path
import csv, math
import numpy as np
HERE=Path(__file__).resolve().parent
BASE=HERE.parent/'choice'
N=100
DT=.5
YEAR=365*86400*.9
def table(name):
    with (BASE/name).open() as f:
        for r in csv.DictReader(f):
            yield {k:v if k=='arm' else float(v) for k,v in r.items()}
def save(name,rows):
    with (HERE/name).open('w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        for r in rows:w.writerow({k:format(v,'.10g') if isinstance(v,float) else v for k,v in r.items()})
def store(raw,speed):
    # Repeating duty. Unused capacity may be shed. Maximum circular excess.
    a=(raw-speed)*DT/60.
    if a.sum()>1.e-7:raise ValueError('insufficient mean capacity')
    y=np.r_[0.,np.cumsum(np.r_[a,a])]
    return np.max(y-np.minimum.accumulate(y))
def study():
    lines=[];top=[];ratios=[]
    costs={}
    for j,d in enumerate(table('prediction.csv')):
        sec=math.ceil((d['air_h']*3600+2700.)/DT)*DT
        size=round(sec/DT)
        trace=list(table(f'time{j}.csv'))
        raw=np.zeros((4,size))
        raw[0,:len(trace)]=[x['Lmin_10g'] if x['level_kPa']==d['high'] else 0. for x in trace]
        if d['high']!=d['low']:
            raw[1,:len(trace)]=[x['Lmin_10g'] if x['level_kPa']==d['low'] else 0. for x in trace]
        raw[2,:len(trace)]=[max(0.,x['W_10g']) for x in trace]
        raw[3,:len(trace)]=[max(0.,-x['W_10g']) for x in trace]
        assert abs(np.sum(raw[:2])*DT/60.-d['suction_L'])<1.e-5
        tpy=(YEAR/sec)*N*d['gas_g']*1e-6
        tag=dict(arm=d['arm'],k=d['k'],time_s=sec)
        costs[d['arm'],d['k']]=(d,tpy,sec)
        for g in (1,5,10,20,50,100):
            # Nearly equal spacing, using the nearest 0.5 s slot.
            bank=(N//g)*sum(np.roll(raw,round(size*i/g),axis=1) for i in range(g))
            for branch,pressure in enumerate([d['high'],d['low']]):
                q=bank[branch]
                if not q.any():continue
                mean=q.mean()
                lines.append(dict(**tag,groups=g,pressure=pressure,mean_Lmin=mean,
                    peak_Lmin=q.max(),unbuffered_factor=q.max()/mean,
                    buffer10_L=store(q,1.1*mean),buffer50_L=store(q,1.5*mean),
                    suction_m3_t=mean*YEAR/60./1000./tpy))
            top.append(dict(**tag,groups=g,kg_y=tpy*1000,
                heating_peak=bank[2].max(),cooling_peak=bank[3].max(),heat_mean=bank[2].mean(),
                both_fraction=np.mean((bank[0]>0)&(bank[1]>0))))
    for k in (.003,.01):
        x,t,seconds=costs['H',k]
        for rival in 'OL':
            y,_,_=costs[rival,k]
            save_t=y['as_heat']-x['as_heat']
            saving=save_t*t
            ratios.append(dict(k=k,ref=rival,saving_USD_t=save_t,kg_y=1000*t,dollars_y=saving,
                capital=saving/.075,idle_W_all_year=saving/.030*1000/8760,
                idle_W_active=saving/.030*1000/(8760*.90),
                allowable_J_10g=save_t*x['gas_g']*1e-6/.030*3.6e6))
    save('line.csv',lines);save('schedule.csv',top);save('value.csv',ratios)
if __name__=='__main__':study()
