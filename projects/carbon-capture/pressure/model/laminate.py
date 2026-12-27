"""External-void reduction versus gas access, mass transfer and thermal area."""
from math import exp, sqrt, log1p
from common import K, OWN, write
from lifetime import reference
from plant import R
from switching import FEED, TAIL, RAW, switching


def resist(a=34.,t=145.,porosity=.5):
    temps=(a+273.15,t+273.15)
    chem=sum(exp(23.21*(1/x-1/318.)/R)/.0136 for x in temps)
    diffusion=sum(1/(3*porosity*4.11e-12*sqrt(x)) for x in temps)
    return chem,diffusion


def floor(q,enhance=1.):
    # Lower estimate for one thermal partition shared by its two active coatings.
    tau,D=resist()
    D/=enhance
    depth=sqrt(tau/D)
    L=-log1p(-q/3.) if q else 0.
    area=K*sqrt(tau*D)/1000*(L/q if q else 1/3.)
    return dict(swing=q,D_multiplier=enhance,minimizer_um=depth*1.e6,
                minimum_m2=area,cost_if_88=88*OWN*area,cost_if_320=320*OWN*area)


def channels(v,mult=1.,share=1.):
    # Same mass-transfer time as the original pellet, with planar one-sided diffusion.
    period,mass,_=reference()
    depth=.000525/2*sqrt(mult/5.)
    area=mass/(1000*2*depth)
    width=2*depth*v*share
    gas=mass*v*share/1000
    s=switching(mass/320.,66.,2)
    active=gas*s['ads']/24
    # Mean local volumetric flow under a linear sink at 1 bar.
    qavg=.5*(FEED+TAIL)
    budget=(1000-s['equivalent_pa'])*RAW/FEED
    gradient=12*17.5e-6*qavg/(active*width**2)
    length=sqrt(budget/gradient)
    speed=FEED*length/active
    return dict(volume_L_kg=v,channel_share=share,diffusion_multiplier=mult,
                depth_um=depth*1e6,gap_um=width*1e6,m2=area,per_m2=31291.92712*300/area,
                dp_pa=budget,max_length_m=length,inlet_m_s=speed,
                area_per_vessel_m2=mass*(1+v*share)/1000/(24*length),
                Reynolds=1.30*speed*2*width/17.5e-6)


if __name__=='__main__':
    write('laminate',(floor(q,f) for q in (0.,1.5,2.42,2.7) for f in (1.,10.,100.,1000.)))
    write('channels',(channels(v,m,f) for v in (.1,.25,.28,.6,1.) for m in (1.,10.,100.)
                      for f in (1.,.75,.5)))
