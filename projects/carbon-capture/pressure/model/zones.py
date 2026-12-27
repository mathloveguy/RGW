"""Local replacement and inert displacement at the original 66 bar point."""
from math import exp, log, log1p
from common import ANNUAL, RECOVERY, write
from lifetime import cost, reference

def segment():
    tau,mass,fixed=reference()
    each=cost(mass,tau,210000)
    for share in (.01,3/95,.05,.10,14/95,.20):
        for local in (10000,50000,100000,210000):
            short=cost(mass,tau,local)
            for rest in (210000,231914,float('inf')):
                first=each[2]
                rest_cost=0. if rest==float('inf') else cost(mass,tau,rest)[3]
                repeat=share*short[3]+(1-share)*rest_cost
                yield dict(segment=share,local=local,rest=rest if rest<1.e9 else 'no_change',
                           full_renewal=short[3],local_plus_rest=repeat,saving=short[3]-repeat,
                           vs_210k=each[3]-repeat,subtotal=fixed+first+repeat,
                           added_mass_at_30pct_fade=share*mass*(1/.7-1))


def residual(volumes,n):
    # Equal well-mixed cells in series. All cells initially at the same concentration.
    u=volumes*n
    c=exp(-u)
    remain=c
    for j in range(1,n):
        c*=u/j
        remain+=c*(n-j)/n
    return remain


def purity():
    q=2.42
    gross=1.00230098397
    rich=.30724780318
    inert=.633
    max_extra=(rich/(.3075*.95*gross)-1.)*q
    for v in (2.125,.6,.25):
        for x in (inert/(inert+rich),1-.02227463586):
            gas=v*100/(8.314462618*307.15) # mol/kg at 1 bar
            limit=q/gross*300e-6/.9995
            for n in (1,2,4,8,16,32,64,0):
                # Fully dewatered 1 bar purge, no uptake during displacement.
                lo,hi=0.,8.
                for _ in range(56):
                    y=(lo+hi)/2
                    if gas*x*(residual(y,n) if n else max(1-y,0.))>limit:
                        lo=y
                    else:
                        hi=y
                passed=hi*gas
                vent=passed-gas*x+limit
                # Best case: initial gas contains a real CO2 inventory, which leaves the
                # bed over the purge. Its later displacement from the previous cycle is
                # separately recoverable. Compare mixed purge outlet against total slip.
                yield dict(void=v,inert=x,cells=n,purge_volumes=hi,purge=passed,
                           retained_inert=limit,vent_CO2=vent,all_spare_CO2=max_extra,
                           recycle_at_least=max(0.,1-max_extra/vent))


if __name__=='__main__':
    write('segments',segment())
    write('purge',purity())
