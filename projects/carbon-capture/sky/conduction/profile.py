"""Check a prescribed mean-temperature cycle by the transverse heat equation.
All calculations are diagnostic. No hardware control or automatic safety decision.
"""
from math import exp,pi,sqrt
from pathlib import Path
import csv

ROOT=Path(__file__).resolve().parent
V=.010/476
CV=950000.
DT=.5
N=36
def history(index):
    with (ROOT.parent/'choice'/f'time{index}.csv').open() as f:
        for j,r in enumerate(csv.DictReader(f),1):
            assert abs(j*DT-float(r['time_s']))<1.e-7
            yield int(r['phase']),j*DT,float(r['T_C']),float(r['W_10g'])

def field(data,k,s,h):
    b=s/2.
    # Compute the exact steady parabola and only truncate the decaying correction.
    t1=b*b*CV/(k*pi*pi)
    lag=[exp(-DT*n*n/t1) for n in range(1,N+1)]
    coeff=[2*b*b/(V*k*pi*pi*n*n) for n in range(1,N+1)]
    state=[0.]*N
    for phase,t,mean,p in data:
        ws=p*s*s/(12*k*V)
        edge=ws;axis=-ws/2
        for j,(l,a) in enumerate(zip(lag,coeff)):
            correction=(state[j]-p*a)*l
            state[j]=correction+p*a
            edge+=correction
            axis+=correction if j%2 else -correction
        film=p*s/(2*V*h) if h else 0
        interface=mean+edge+film
        yield dict(phase=phase,t=t,mean=mean,power=p,mid=mean+axis,
                   edge=mean+edge,interface=interface,span=edge-axis)

def run():
    for index in (0,1,3,4):
        data=list(history(index))
        for k in (.060,.120,.240):
            for gap in (1.5,2.,3.,4.,6.,12.):
                s=.001*gap
                r=list(field(data,k,s,100.))
                hot=[x for x in r if x['phase']<2]
                cool=[x for x in r if x['phase']==2]
                # Film-independent limits and the required contact coefficient.
                def requirement(x):
                    head=(118 if x['power']>0 else 25)-x['edge']
                    return x['power']*s/(2*V*head) if head*x['power']>0 else float('inf')
                h=max(requirement(x) for x in r if abs(x['power'])>.0001)
                yield dict(arm='OH'[index%3],khot=.003 if index>2 else .01,
                    conductivity=k,gap_mm=gap,bed_G=12*k*V/(s*s),G_at_h100=V/(s*s/(12*k)+s/200),
                    heat_span=max(x['span'] for x in hot),cool_span=max(-x['span'] for x in cool),
                    hottest_edge=max(x['edge'] for x in hot),coldest_edge=min(x['edge'] for x in cool),
                    source_100=max(x['interface'] for x in hot),sink_100=min(x['interface'] for x in cool),
                    required_h=h if h<float('inf') else 'infeasible',tau_s=CV*(s/2)**2/(pi*pi*k))

def geometry():
    for bed,L,p,G in [('A',.012,10.,.30),('7269',.00785677339,7.,.60),('218',.006498229111,7.,.60)]:
        for k in (.060,.120,.240):
            for h in (0.,100.,250.):
                a=1/(12*k);b=1/(2*h) if h else 0.
                s=2*(V/G)/(b+sqrt(b*b+4*a*V/G))
                s2=sqrt(8*k*V*2/p)
                for case,w in [('conductance',s),('span2',min(s,s2))]:
                    yield dict(bed=bed,k=k,h=h or 'ideal',target=case,max_gap_mm=1000*w,
                        beads_across=w/.0006,active_area_per_face=2*L/w,span=p*w*w/(8*k*V),
                        plate_solid_limit_um=1.e6*2400*w/(2.4e6*L),
                        plate_fraction_100um=.0001/(w+.0001))
def save(name,data):
    r=list(data)
    with (ROOT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(r[0]),lineterminator='\n');w.writeheader()
        for row in r:w.writerow({k:format(v,'.9g') if type(v)==float else v for k,v in row.items()})
if __name__=='__main__':
    save('geometry.csv',geometry())
    save('paths.csv',run())
    save('trace.csv',[dict(gap_mm=g,**x) for g in (2,4,12) for x in field(history(1),.12,.001*g,100.)
        if x['t']%5==0 or x['t']==1800.5])
