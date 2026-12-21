#!/usr/bin/env python3
"""Cyclic adequacy screen. MW and MWh are at the AC delivery boundary."""
from pathlib import Path
import argparse
import csv
import numpy as np

HERE=Path(__file__).resolve().parent
WIND=751.445
SOLAR=450.0
SHARE=.6667

def wind_output(speed,scale):
    """Illustrative net output, capped at 80% after losses. Wind speed in m/s."""
    v=speed*scale
    return np.where(v>=25,0.,.8*np.clip((v**3-3**3)/(12**3-3**3),0,1))

def sun_output(ghi,scale):
    return np.clip(ghi*scale/1000,0,1)

def scale_to(profile,values,mean):
    # The low root brackets the target, including the cutout discontinuities.
    low,high=0.,4. if profile is sun_output else 1.6
    if profile(values,high).mean()<mean:
        raise ValueError("Target outside bracket")
    for _ in range(30):
        mid=(low+high)/2
        if profile(values,mid).mean()<mean:
            low=mid
        else:
            high=mid
    return high

def increment(net,firm,power,eff):
    x=net-firm
    return np.where(x>0,x,eff*np.maximum(-power,x))

def worst_interval(u):
    """Largest sum on a possibly wrapping interval. End is exclusive."""
    c=np.r_[0.,np.cumsum(u)]
    up=c-np.minimum.accumulate(c)
    down=np.maximum.accumulate(c)-c
    end=int(np.argmax(up))
    start=int(np.argmax(down))
    if up[end]>=c[-1]+down[start]:
        return up[end],int(np.argmin(c[:end+1])),end
    return c[-1]+down[start],start,int(np.argmax(c[:start+1]))+len(u)

def minimum_firm(net,power,energy,eff):
    """Feasible end of a 0.0001 MW bracket. Firm power may recharge the battery."""
    if not power or not energy:
        return max(float(net.max()),0.),"power",0
    low,high=0.,max(float(net.max()),0.)
    def need(f):
        if net.max()-f>power:
            return "power"
        u=increment(net,f,power,eff)
        if u.sum()>1e-8:
            return "annual"
        if worst_interval(u)[0]>energy+1e-8:
            return "duration"
        return ""
    if not need(0.):
        return 0.,"none",0
    while high-low>.0001:
        mid=(low+high)/2
        if need(mid):
            low=mid
        else:
            high=mid
    return high,need(low),low

def greedy_mwh(net,power,energy,eff):
    """Minimum external energy when its MW are unlimited and it cannot recharge."""
    if power==0 or energy==0:
        return np.maximum(net,0)
    # Positive chunks discharge. Bypass excess over the power rating.
    step=np.minimum(increment(net,0.,power,eff),power)
    need=np.maximum(net-power,0)
    s=0. if step.sum()>=0 else energy
    for pass_number in range(2):
        start=s
        for i,u in enumerate(step):
            s-=u
            if s<0:
                if pass_number:
                    need[i]-=s
                s=0.
            elif s>energy:
                s=energy
    if abs(start-s)>1e-6:
        raise ValueError("Noncyclic battery")
    return need

def case(hours,load,gen,power,duration,eff=.85):
    net=load-gen
    energy=power*duration
    firm,reason,low=minimum_firm(net,power,energy,eff)
    needs=greedy_mwh(net,power,energy,eff)
    i=int(np.argmax(net))
    j=i+1
    if reason=="duration":
        _,i,j=worst_interval(increment(net,low,power,eff))
    if reason=="annual":
        i,j=0,len(hours)
    return dict(year=hours[0][:4],target_gwh=round(load.sum()/1000,4),
                available_gwh=round(gen.sum()/1000,4),min_extra_gwh=round(needs.sum()/1000,4),
                min_firm_mw=round(firm,4),binding=reason,start_mst=hours[i%len(hours)],
                end_inclusive_mst=hours[(j-1)%len(hours)],hours=j-i,
                wind_solar_mean_mw=round(np.take(gen,range(i,j),mode="wrap").mean(),4),
                target_mean_mw=round(np.take(load,range(i,j),mode="wrap").mean(),4))


def fleet(path):
    import gzip
    with gzip.open(path,'rt') as f:
        rows=list(csv.reader(f))
    check=rows[0]
    if check[1:3]!=['n3_mwh','n4_mwh'] or check[-2:]!=['wind_100m_ms','ghi_wm2']:
        raise ValueError(check)
    dates=np.array([r[0] for r in rows[1:]])
    expected=np.arange('2006-01-01','2026-01-01',dtype='datetime64[h]')
    if not np.array_equal(dates.astype('datetime64[h]'),expected):
        raise ValueError('Timeline changed')
    raw=np.array([[np.nan if not v else float(v) for v in r[1:]] for r in rows[1:]])
    n3,n4,m3,m4,pace,wnd,sun,v,q=raw.T
    old=dates<'2024'
    wind=scale_to(wind_output,v[old],.39)
    solar=scale_to(sun_output,q[old],.28)
    print("Wind and solar scale",wind,solar)
    print("Untuned and scaled wind, scaled solar on 2006-23",
          wind_output(v[old],1).mean(),wind_output(v[old],wind).mean(),
          sun_output(q[old],solar).mean())
    for year in range(2006,2026):
        ix=(dates>=str(year)) & (dates<str(year+1))
        t=dates[ix]
        local=WIND*wind_output(v[ix],wind)
        pv=SOLAR*sun_output(q[ix],solar)
        gen=local+pv
        # 349 MW every hour is an energy benchmark, not accredited capacity.
        flat=np.full(len(t),349.)
        for p,h in [(150,4),(600,4),(600,8),(600,100)]:
            yield dict(package=f"flat-{p}x{h}",**case(t,flat,gen,p,h))
        if year<2022:
            continue
        target=SHARE*(n3[ix]+n4[ix])
        top=np.argsort(-pace[ix],kind="stable")[:100]
        print(year,"Target GWh, max MW, Mt, mean MW in PACE top 100 (coal share, proxy wind, wind+solar)",
              *(round(x,3) for x in [target.sum()/1e3,target.max(),SHARE*.90718474e-6*(m3[ix]+m4[ix]).sum(),
                                      target[top].mean(),local[top].mean(),gen[top].mean()]))
        alt_w=np.maximum(0,wnd[ix])
        alt_s=np.maximum(0,sun[ix])
        def matched(x,total,cap):
            def output(x,k):
                return np.minimum(x*k,cap)
            return output(x,scale_to(output,x,total/len(x)))
        alt_w=matched(alt_w,local.sum(),WIND)
        alt_s=matched(alt_s,pv.sum(),SOLAR)
        if max(abs(alt_w.sum()-local.sum()),abs(alt_s.sum()-pv.sum()))>.1:
            raise ValueError("Annual energy matching failed")
        for label,shape in (("local",gen),("regional",alt_w+alt_s)):
            u=increment(target-shape,492.,600.,.85)
            if u.sum()>0 or max(u)>600:
                raise ValueError("Infeasible energy or power at 492 MW")
            mwh,i,j=worst_interval(u)
            print(year,label,"required MWh at 492 MW, hours of storage, interval",
                  round(mwh,3),round(mwh/600,3),t[i%len(t)],j-i)
        for name,supply,p,h in [
            ("wind",local,0,0),
            ("both",gen,0,0),
            ("both-150x4",gen,150,4),
            ("both-600x4",gen,600,4),
            ("both-600x8",gen,600,8),
            ("both-600x100",gen,600,100),
            ("unscaled-600x4",WIND*wind_output(v[ix],1)+pv,600,4),
            ("pace-600x4",alt_w+alt_s,600,4)
        ]:
            yield dict(package=name,**case(t,target,supply,p,h))

def summary(panel):
    for group in dict.fromkeys(r['package'] for r in panel):
        samples=[r for r in panel if r['package']==group]
        for title,sub in [('model years',[r for r in samples if r['year']<'2024']),
                          ('later years',[r for r in samples if r['year']>='2024'])]:
            worst=max(sub,key=lambda r:r['min_firm_mw'])
            print(group,title, "firm MW (worst), min external GWh (mean), binding interval",
                  worst['min_firm_mw'],round(np.mean([r['min_extra_gwh'] for r in sub]),2),
                  worst['start_mst'],worst['hours'])

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--history',type=Path,default=HERE/'bridger_hourly.csv.gz')
    ap.add_argument('--out',type=Path)
    opts=ap.parse_args()
    panel=list(fleet(opts.history))
    summary(panel)
    if opts.out:
        with opts.out.open('x',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(panel[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(panel)
