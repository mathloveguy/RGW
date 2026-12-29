"""A conditional support check for Fiban A1. The first and last humidity branches are measured separately."""
from math import log, exp
from weather_io import output

# q, b per Pa, Toth exponent for 15% and nominal 80% RH. GAB m, b(T), k(T).
FIT={25:((.82,3.30,1.),(.40,.70,.38),(6.1,8.2,.76),.90),
     45:((.65,3.30,.82),(.40,.20,.41),(4.9,5.27,.55),.55)}
TOP=5000.
H=log(.8/.15)

def toth(p,par):
    q,b,n=par
    return q*b*p/(1+(b*p)**n)**(1/n)

def gab(temp,a):
    m,b,k=FIT[temp][2]
    u=k*a
    return m*b*u/((1-u)*(1+(b-1)*u))

def baseline(temp,a):
    m,b,k=FIT[temp][2]
    return m*log((1+(b-1)*k*a)/(1-k*a))

def interp(t,a,b):
    return a+(b-a)*(t-25.)/20.

def dry(c,p):
    return interp(c,toth(p,FIT[25][0]),toth(p,FIT[45][0]))

def wet(c):
    # Leave at least the computed equilibrium and the empirical endpoint interpolation.
    return max(interp(c,toth(TOP,FIT[25][1]),toth(TOP,FIT[45][1])),interp(c,.364,.3382))

def inventory(c,activity):
    def value(temp):
        scale=FIT[temp][3] if activity==.15 else 1.
        return scale*gab(temp,activity)
    return interp(c,value(25),value(45))

def integral(p,par):
    # F(p)=integral_{0}^{p} q(s) d ln s. Midpoint in ln p over 32 natural log units.
    step=.001
    return step*sum(toth(p*exp(-(i+.5)*step),par) for i in range(32000))

def report():
    for t,(dryfit,wetfit,gabfit,scale) in FIT.items():
        # Dry Toth coefficient, capacity and exponent all dominate wet for positive p.
        assert all(x>y for x,y in zip(dryfit,wetfit))
        delta=baseline(t,.80)-baseline(t,.15)
        wh=gab(t,.8)
        w0=gab(t,.15)
        fw=integral(TOP,wetfit)
        for p in (8.,15.,42.,100.,TOP):
            fd=integral(p,dryfit)
            wd_max=(delta+fw-fd-toth(p,dryfit)*log(TOP/p))/H
            assert scale*w0 < wd_max and wh>delta/H
            yield dict(T_C=t, dry_Pa=p, wet_Pa=TOP, dry_Toth=toth(p,dryfit),
                       wet_Toth=toth(TOP,wetfit), GAB_delta=delta, response_dry_area=fd,
                       response_wet_area=fw, dry_water_0ppm=w0, wet_water_0ppm=wh,
                       dry_water_max=wd_max, needed_reduction=w0-wd_max,
                       assigned_dry_water=scale*w0, headroom=wd_max-scale*w0)

def transition():
    for t,(df,wf,_,scale) in FIT.items():
        wd=scale*gab(t,.15)
        for p in (8.,42.):
            fd,fw=integral(p,df),integral(p,wf)
            d0=baseline(t,.15)+fd
            def delta(a):
                return baseline(t,a)+fw-d0-wd*log(a/.15)
            lo,hi=.15,.80
            assert delta(lo)<0<delta(hi)
            for _ in range(42):
                mid=(lo+hi)*.5
                if delta(mid)>0: hi=mid
                else: lo=mid
            qw=toth(p,wf)
            qd=toth(p,df)
            assert gab(t,hi)>wd
            humid=delta(.80)
            co2=qd*log(TOP/p)-integral(TOP,wf)+fw
            yield dict(T_C=t,p_CO2_Pa=p,transition_RH=hi,water_before=wd,
                       water_after=gab(t,hi),CO2_before=qd,CO2_after=qw,
                       coupled_water_per_CO2=(gab(t,hi)-wd)/(qd-qw),
                       water_area_mol_kg=humid,carbon_area_mol_kg=co2,
                       remaining_area_mol_kg=humid-co2)

if __name__=='__main__':
    output('support.csv',report())
    output('transition.csv',transition())
