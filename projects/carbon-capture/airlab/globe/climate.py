"""Exposure limits, dilution and utility thresholds by weather year."""
import csv,gzip,math,sys,itertools
from fetch import HERE,read
sys.path.insert(0,str(HERE.parent/'boundary'))
from dual import min_MWh
def save(name,rows):
    rows=list(rows)
    with open(HERE/name,'w',newline='') as f:
        w=csv.DictWriter(f,list(dict.fromkeys(k for r in rows for k in r)),lineterminator='\n')
        w.writeheader()
        for r in rows:w.writerow({k:format(v,'.10g') if isinstance(v,float) else v for k,v in r.items()})
def psat(T):
    d=1.-T/647.096; r=math.sqrt(d); x=d**3
    return 22064.*math.exp(647.096/T*(-7.85951783*d+1.84408259*d*r-11.7866497*x+
                        22.6807411*x*r-15.9618719*x*d+1.80122502*d*x*x*r))
def pctl(xs,p):
    return sorted(xs)[round(p*(len(xs)-1))]
def summary(tag,values,kind):
    eligible=[]
    cold=hot=wet=dry=0
    tc=[];rel=[];bar=[];ppm=[];times=[]
    for i,(c,a,p) in enumerate(values):
        assert -80<c<70 and 0<=a<=1 and 50<p<120
        tc.append(c);rel.append(a);bar.append(p)
        T=c+273.15
        w=a*psat(T)
        pc=.42*(p-w)
        ppm.append(pc)
        if c<5:cold+=1
        if c>45:hot+=1
        if a<.05:dry+=1
        if a>.95:wet+=1
        if kind=='central':ok=15<=c<=35 and .2<=a<=.8
        else:ok=5<=c<=45 and .05<=a<=.95
        times.append(ok)
        if ok:eligible.append((c,a,pc,w,p,pc/(8.314462618*T)))
    s,y=tag.rsplit('_',1)
    h=len(eligible)
    runs=[(k,len(list(g))) for k,g in itertools.groupby(times)]
    wmax=max([n for k,n in runs if not k]+[0])
    wgood=sum(n for k,n in runs if k and n>=4)
    q=dict(series=tag,station=s,year=y,window=kind,hours=h,percent=100*h/len(times),
           long_runs_h=wgood,shutdown_max_h=wmax,below5=cold,above45=hot,below5RH=dry,above95RH=wet,
           air_C_min=min(tc),air_C_avg=sum(tc)/len(tc),air_C_max=max(tc),RH_avg=sum(rel)/len(rel),kPa_avg=sum(bar)/len(bar),
           year_pCO2_05=pctl(ppm,.05),year_pCO2_median=pctl(ppm,.5),year_pCO2_95=pctl(ppm,.95))
    if not h:return q
    c,a,pc,w,p,density=zip(*eligible)
    tmin=min(c)
    mean_c=sum(c)/h
    mol_t=1.e6/44.0095
    vol=mol_t*h/sum(density)/.745
    dry=min_MWh(tmin)
    phi=1-(273.15+tmin)/393.15
    q.update(pCO2_Pa_min=min(pc),pCO2_Pa_median=pctl(pc,.5),pw_kPa_median=pctl(w,.5),
        T_min=tmin,T_mean=mean_c,avg_m3_t_at745=vol,fan_kWh_75Pa_65eff=vol*75/.65/3.6e6,
        threshold_e=5/dry,threshold_h=5*phi/dry,
        min_MWh_95_lim=dry,min_MWh_995_at745=min_MWh(tmin,p=.995,r=.745))
    return q
def histories():
    with gzip.open(HERE/'weather.csv.gz','rt') as f:
        for k,g in itertools.groupby(csv.DictReader(f),key=lambda b:b['series']):
            rows=[]
            for j,s in enumerate(g):
                assert int(s['UTC_hour'])==j
                rows.append(tuple(float(s[z]) for z in ('T_C','RH_fraction','total_kPa')))
            assert len(rows)==8760
            yield k,rows
if __name__=='__main__':
    rows=[summary(tag,data,k) for tag,data in histories() for k in ('extended','central')]
    assert len(rows)==168
    save('windows.csv',rows)
