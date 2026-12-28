"""Prepare heat duties by temperature, carbon-normalized only after the LP."""
from pathlib import Path
from collections import defaultdict
import sys, math, csv
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'thermal'))
from summary import read,rate,save,MW
from pinch import hgas

def pick(plan):
    for j,line in enumerate(plan):
        if j==0:
            print(line.strip())
            continue
        _,m,v,t,rh,k,U,W,e,A,dt,wall,s=map(float,line.split())
        if ((m==-1 and v==1 and k==.01) or (m==1 and k==.003)) and (
                U,W,A,wall,s)==(.30,10.,20.,1.,3.) and e in (0.,.6):
            print(line.strip())

def powers(root,d):
    # A common plate can send (or receive) heat at grade T + W/G.
    stream=[]
    cold=max(25.,d['C']+5.)
    released=water=0.
    for r in read(root/'profile'/('time%d.csv'%d['id'])):
        T=r['T_C']
        w=r['W_10g']
        # Per dry kg, kJ per step
        if abs(w)>1e-10:stream.append(('plate',T,w,w*d['dt']/10.))
        C=r['C_released']-released
        H=r['W_released']-water
        released+=C
        water+=H
        if H+C<1e-10:continue
        # Inert from same gas ratio. Split before mixing. No credit under vacuum
        # until after throttling to the selected header pressure.
        p=r['level_kPa']
        inert=(H+C)*r['pI']/(r['pC']+r['pW'])
        mix=(C,H,inert)
        high=T
        while high>cold+1.e-8:
            low=max(cold,high-1.)
            q=hgas(p,mix,high)-hgas(p,mix,low)
            assert q>=-1.e-9
            if q>1.e-12:stream.append(('gas',low,high,-q))
            high=low
    assert abs(sum(e for typ,t,w,e in stream if typ=='plate' and e>0)-d['warm']-d['hold'])<1e-4
    return stream

def binning(stream,G,bins,relax):
    duty=defaultdict(float)
    for typ,t,w,q in stream:
        # The gas cooler is allowed a 5 K approach. Bin rounding is one-sided.
        if typ=='plate':
            z=t+w/G
            key='demand' if q>0 else 'plate'
        else:
            z=(w if relax else t)-5.
            key='gas'
        fn=math.ceil if ((q>0) != relax) else math.floor
        slot=fn(round(z/bins,5))*bins
        duty[key,slot]+=abs(q)
    return duty

def summarize(root):
    prices=[];tab=[]
    for d in read(root/'selected.csv'):
        a=rate(d)
        assert a['status']=='pass'
        stream=powers(root,d)
        prices.append(dict(id=int(d['id']),bed='A' if d['type']<0 else '7269',C=d['C'],RH=d['RH'],
            schedule='single' if not d['early'] else 'split',rate=d['rate'],kg_y=a['kg_kg_y'],
            kg=d['C_out']*MW,power=a['power_kWh'],total=a['all_kWh'],GJ=a['heat_GJ'],
            fixed=a['resin']+a['face'],purity=a['purity'],recovery=a['recovery']))
        for G in (.30,.60,1.20,3.,math.inf):
            for relaxed in (0,1):
                for (key,t),q in sorted(binning(stream,G,2.,relaxed).items()):
                    tab.append(dict(id=int(d['id']),UA=G,relaxed=relaxed,key=key,C=t,kJ_kg=q))
    assert len(prices)==36
    save(HERE/'inputs.csv',prices)
    save(HERE/'duties.csv',tab)
if __name__=='__main__':
    if len(sys.argv)==1:pick(sys.stdin)
    else:summarize(Path(sys.argv[1]))
