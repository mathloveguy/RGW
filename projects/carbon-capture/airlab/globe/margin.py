"""Optimistic hardware budget using arbitrary independent hourly recovery choices."""
import math,sys
from climate import psat,histories,save
from money import idtag,environment,crf
from dual import relative,min_MWh
Q=.000420
def optimum(c,ex,price,purity):
    scale=8.31446261815324*(c+273.15)*1e6/44.0095/3.6e9*ex
    if scale*relative(purity,Q)/purity>=price:return 0.,0.
    a,b=0.,1.
    for _ in range(38):
        r=.5*(a+b)
        y=(1.-r)/(1./Q-r/purity)
        if scale*relative(purity,y)/purity<price:a=r
        else:b=r
    r=.5*(a+b)
    # Report the larger of the tangent at a evaluated at each end of [a,b].
    slope=price-scale*relative(purity,(1-a)/(1./Q-a/purity))/purity
    bonus=max(0.,slope*(b-a))
    upper=a*(price-ex*min_MWh(c,Q,purity,a))+bonus
    return r,upper
def window(data):
    for c,rh,p in data:
        if not (5<=c<=45 and .05<=rh<=.95):continue
        pc=Q*1000.*(p-rh*psat(c+273.15))
        yield c,pc/(8.31446261815324*(c+273.15))*44.0095/1.e6
def margin(tag,data,name,e,h,p=.995,u=.10,eta=.65):
    z=idtag(tag)
    forces=(0.,10.,75.)
    rent=[0.]*len(forces);n=[0]*len(forces);gas=[0.]*len(forces)
    peak=0.;hrs=0;feed=0.;cache={}
    for c,m in data:
        hrs+=1
        best=min(e,3.6*h/(1-(c+273.15)/393.15)) if h else e
        feed+=m*3600*u
        if c not in cache:cache[c]=optimum(c,best,5.,p)
        r,L=cache[c]
        if r==0:continue
        # m is inlet tonnes CO2 per m³ air, L dollars per inlet tonne.
        peak=max(peak,m*L*eta*3.6e9/e)
        for j,pressure in enumerate(forces):
            per_m3=m*L-e*pressure/(eta*3.6e9)
            if per_m3>0:
                rent[j]+=per_m3*3600*u
                n[j]+=1
                gas[j]+=m*3600*u*r
    rec=dict(**z,market=name,USD_MWh=e,USD_GJ_heat=h,purity=p,max_speed_m_s=u,
            fan_eff=eta,eligible=hrs,feed_t_max=feed,max_Pa=peak)
    for k,dp in enumerate(forces):
        for field,v in [('hours',n[k]),('product_t',gas[k]),('budget_USD_y',rent[k]),
                         ('capital_USD',rent[k]/crf(.08,25))]:
            rec[field+'_'+str(int(dp))]=v
    return rec
def run():
    for site,d in histories():
        q=environment(idtag(site)['station'])
        if not q['tariff']:continue
        a=list(window(d))
        for p in [.995,.95]:
            yield margin(site,a,'electric',q['tariff'],None,p)
            if q['gas']:yield margin(site,a,'either',q['tariff'],q['gas'],p)
        if idtag(site)['station']=='cairo':
            yield margin(site,a,'alternative_16.32',16.32,None)
if __name__=='__main__':save('margin.csv',run())
