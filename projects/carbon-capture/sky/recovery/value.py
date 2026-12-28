"""Optimistic recovery from the dense train. Reprice the strongest paired challenge."""
from pathlib import Path
from math import inf
import csv
HERE=Path(__file__).resolve().parent
def read(name):
    with (HERE/name).open() as f:yield from csv.DictReader(f)
def save(name,r):
    with (HERE/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(r[0]),lineterminator='\n');w.writeheader()
        for x in r:w.writerow({k:format(v,'.10g') if type(v)==float else v for k,v in x.items()})
def rates(hot,approach,booster):
    vals={}
    d=1/298.15-1/(273.15+hot)
    for j in range(25,132):
        Ts=j+273.15-approach
        best=0
        for a in range(5,45):
            Ta=a+273.15-5.
            Th=min(393.15,max(343.15,1/(1/(a+274.15)-d)))+8.
            # One unit delivered by passive exchange at most displaces e0.
            credit=2*(1-Ta/min(Th,Ts))
            if booster and Th>Ts>Ta:
                # One unit donor, lifted to Th. Avoided electricity per unit donor.
                credit=max(credit,2*(Ts-Ta)/(2*Ts-Th))
            best=max(best,credit)
        vals['C'+str(j)]=best
    return vals
def solve(edges,cost,maxT,limit=8):
    n=max(int(e['j']) for e in edges)
    last={0:(0,[])}
    for stage in range(1,limit+1):
        best={}
        for e in edges:
            i,j=int(e['i']),int(e['j'])
            if i not in last or e['T_C']>maxT:continue
            q=sum(e.get(k,0.)*v for k,v in cost.items())
            val=last[i][0]+e['power']-q
            if val<best.get(j,(inf,))[0]:
                best[j]=val,last[i][1]+[(e,q)]
        if n in best:
            val,path=best[n]
            power=sum(e['power'] for e,q in path);heat=sum(e['rejection'] for e,q in path)
            assert abs(val-power+sum(q for e,q in path))<1.e-6
            yield dict(stages=stage,net=val,power=power,rejection=heat,credit=power-val,
                 hottest=max(e['T_C'] for e,q in path),path_MPa=' '.join(format(e['outlet']/1e6,'.6g') for e,q in path))
        last=best
def search():
    edges=[{k:float(v) for k,v in d.items() if v} for d in read('stages.csv')]
    hot={int(r['recipe']):float(r['hot']) for r in read('../materials/joint.csv')}
    tests=list(read('../foil/joint_quotes.csv'))
    for i in [7269,218]:
        unit=[r for r in tests if int(r['arm'])==i and r['installed']=='1.2']
        # No rejected discharges or material inventory credit above the real stream.
        raw=list(read('../foil/jointfoil.csv'))
        ratio=max(float(x['delivered'])/float(x['credit']) for x in raw)
        assert ratio>=1 and ratio<1.001
        for mode in ('none','passive','lift'):
            rho=rates(hot[i],3,mode=='lift') if mode!='none' else {}
            for limit in (150,1000):
                for row in solve(edges,rho,limit):
                    change=row['net']-61.99102695/.75
                    # Pick the favorable endpoint even for rejected inventory.
                    change*=ratio if change<0 else 1
                    worst=max(float(r['lower']) for r in unit)+.004*change
                    yield dict(arm=i,mode=mode,Tlimit=limit,**row,max_saving_kWh=-change,
                         budget4_floor=worst,remaining=4.-worst)
if __name__=='__main__':
    records=list(search());save('cost.csv',records)
    out=[]
    for key in dict.fromkeys((r['arm'],r['mode'],r['Tlimit']) for r in records):
        out.append(min((x for x in records if (x['arm'],x['mode'],x['Tlimit'])==key),key=lambda r:r['net']))
    save('best.csv',out)
