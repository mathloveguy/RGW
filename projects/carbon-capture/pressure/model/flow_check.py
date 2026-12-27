"""Ergun pressure drop diagnostic for the 66 bar candidate. See SWITCHING.md."""
from math import pi, sqrt, log
from switching import (REFERENCE_VOLUME, FEED, TAIL, RHO_IN, RHO_OUT, RAW, COLD,
                       switching, excess_fan)


def profile(x, case):
    """M3/s, kg/m3, Pa s, all referred to 1 bar at 34 C."""
    if case=='small':
        return TAIL,RHO_OUT,15.e-6
    if case=='large':
        return FEED,RHO_IN,20.7e-6
    q=(1-x)*FEED+x*TAIL
    return q,((1-x)*RHO_IN*FEED+x*RHO_OUT*TAIL)/q,17.5e-6


def flow(mode='axial',aspect=3.,case='linear',units=24,plenum_v=30.,cells=1024,
         diameter=.000525,void=.68):
    s=switching(REFERENCE_VOLUME,66,2,units=units)
    V=REFERENCE_VOLUME/units
    D=(4*V/(pi*aspect))**(1/3)
    L=aspect*D
    A=V/L
    n=s['ads']
    ai=ao=0.
    if mode=='radial':
        ai=FEED/(n*plenum_v)
        ao=TAIL/(n*plenum_v)
    visc=inert=0.
    for j in range(cells):
        x=(j+.5)/cells
        area=A if mode=='axial' else 2*pi*L*sqrt((ai+x*A)/pi)
        ds=V/cells/area
        q,rho,mu=profile(x,case)
        u=q/(n*area)
        visc+=ds*150*mu*(1-void)**2*u/(void**3*diameter**2)
        inert+=ds*1.75*(1-void)*rho*u**2/(void**3*diameter)
    # Isothermal ideal-gas correction for a fixed outlet at 1 bar.
    z=visc+inert
    ratio=sqrt(1+2*z/100000)
    effective=1e5*FEED/RAW*log(ratio)+s['equivalent_pa']
    # With evenly staggered starts there are n or n+1 adsorbing beds.
    # Keep fixed bores/plenums. Flow per open branch and per bed falls as 1/n.
    f=units*COLD-n
    r=n/(n+1)
    ratio2=sqrt(1+2*(r*visc+r*r*inert)/100000)
    pa2=1e5*FEED/RAW*log(ratio2)+s['equivalent_pa']*r*r
    mean=(1-f)*effective+f*pa2
    return dict(mode=mode,aspect=aspect,case=case,units=units,active=n,diameter=D,
                length=L,plenum_v=plenum_v if ai else 0.,extra_volume_frac=(ai+ao)/A,
                extra_gas_mol_kg=(ai+ao)/A*4.48167681/.68,visc_pa=visc,
                inert_pa=inert,z_pa=z,inlet_bar=ratio,raw_work_pa=effective,
                fan_extra_t=excess_fan(effective)-s['excess_fan'],
                mean_raw_work_pa=mean,mean_total_excess_fan_t=excess_fan(mean))


def rows():
    for a in (1.,2.,3.,6.):
        for case in ('small','linear','large'):
            yield flow('axial',a,case)
            for speed in (15.,30.,60.):
                yield flow('radial',a,case,plenum_v=speed)
    for n in (8,12,16,36,48):
        for mode in ('axial','radial'):
            yield flow(mode,units=n)


if __name__=='__main__':
    from switching import write
    write('flow.csv',rows())
