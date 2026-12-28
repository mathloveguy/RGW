"""A humidity integral, measured-pressure rectangles and staged release work."""
from math import exp, log, log1p
from service import ATM, GAS, PRICE, mkwh, HERE, table, export

DRY, WET, TEMP = .15,.80,25
DH = log(WET/DRY)
# Carrier pressure is a proxy. Differences of logarithms cancel it.
TEST = 1.e5
ANCHOR = 409.
P0 = ANCHOR*TEST*1.e-6
DATA = [z for z in table('../moisture/fiban.csv') if int(z['temperature_C'])==TEMP]
def observations(h):
    return [(float(z['CO2_ppm']),float(z['CO2_mol_kg']),float(z['CO2_reported_error_mol_kg']))
            for z in DATA if int(z['nominal_RH_pct'])==h]
D = observations(15)
W = observations(80)
QD = next(q for p,q,_ in D if p==ANCHOR)
K = mkwh(TEMP)
BASE = GAS[TEMP][0]+K*log(ATM/P0)


def zero_water(a):
    """GAB, zero CO2, Table 3. Derivative wrt log a is water loading."""
    v=.76*a
    free=6.1*log((1+7.2*v)/(1-v))
    return free,6.1*8.2*v/((1-v)*(1+7.2*v))


def toth(p,wet):
    q,b,tau = (.40,.70,.38) if wet else (.82,3.30,1.)
    return q*b*p/(1+(b*p)**tau)**(1/tau)


def integral(f,a,b,n=1024):
    """Simpson rule on log-pressure."""
    w=(b-a)/n
    return w/3*(f(a)+f(b)+sum((2 if j%2==0 else 4)*f(a+j*w) for j in range(1,n)))


def composite(p,dry_water=None):
    """Diagnostic conditional on joining independent endpoint fits at p->0."""
    d=zero_water(DRY)
    zero=zero_water(WET)[0]-d[0]
    w=d[1] if dry_water is None else dry_water
    change=integral(lambda u:toth(exp(u),True),-40.,log(p))-.82*log1p(3.30*p)
    return zero+change-w*DH


def rectangles(anchor,cut,err=0.,reported=False):
    """Bounds on integral of dry anchor loading less wet curve. No interpolation."""
    assert anchor<=cut<=W[-1][0]
    dry,de = next((v,e) for p,v,e in D if p==anchor)
    de = de if reported else err
    left,prev,prev_err=anchor,0.,0.
    low=high=0.
    for x,y,e in W:
        e = e if reported else err
        if x>left:
            dx=log(min(x,cut)/left)
            low += (dry-de-y-e)*dx
            high += (dry+de-max(0.,prev-prev_err))*dx
            left=x
        prev,prev_err=y,e
        if left>=cut:
            break
    return low,high


def diagnostic():
    for anchor,cd,_ in D:
        p=anchor*TEST*1.e-6
        s=composite(p)
        for cut,cw,_ in W:
            if cut<=anchor:
                continue
            low,high=rectangles(anchor,cut)
            fitted=toth(p,False)*log(cut/anchor)-integral(
                lambda u:toth(exp(u),True),log(p),log(cut*TEST*1.e-6))
            yield dict(dry_ppm=anchor,wet_ppm=cut,dry_load=cd,wet_load=cw,
                       S_joined=s,S_with_water347=composite(p,3.47),
                       D_lower=low,D_upper=high,D_reported_low=rectangles(anchor,cut,reported=True)[0],
                       D_plusminus_01_low=rectangles(anchor,cut,.01)[0],
                       D_fitted=fitted,mean_delta_water_needed=low/DH,
                       excess_over_joined=low-s,zero_curve_increase_needed=(low-s)/DH)


def gates():
    for pressure_service in ('1atm','15MPa'):
        final = GAS[TEMP][0] if pressure_service=='15MPa' else 0.
        for eta in (.5,.6,.65,.7,.75,.8,1.):
            for price,reserve in ((1.13,0.),(5.,0.),(5.,.5),(5.,1.),(5.,2.),(19.,10.)):
                paid=eta*(price-reserve)*1000/PRICE
                p=ATM*exp((final-paid)/K)
                y=.45
                yield dict(service=pressure_service,eff=eta,target=price,other_USD_t=reserve,
                           min_geomean_CO2_Pa=p if p<=ATM else None,
                           needs_superambient=int(p>ATM),max_power_kWh_t=paid/eta,
                           S_needed_for_045=max(0.,y*log(p/P0)),
                           within_last_wet_point=int(p<=W[-1][0]*TEST*1.e-6))


def fit_bounds():
    for a in (123.,409.,1065.):
        p=a*TEST*1.e-6
        for wd in (3.47,zero_water(DRY)[1]):
            s=composite(p,wd)
            for err in (0.,.01,.03):
                lo,hi=a,W[-1][0]
                if rectangles(a,hi,err)[0]<=s:
                    limit=None
                else:
                    for _ in range(45):
                        mid=(hi+lo)/2
                        if rectangles(a,mid,err)[0]<=s:
                            lo=mid
                        else:
                            hi=mid
                    limit=hi*TEST*1.e-6
                yield dict(dry_ppm=a,wd=wd,uncertainty_each=err,S_joined=s,
                           upper_consistent_Pa=limit,
                           D_last_min=rectangles(a,W[-1][0],err)[0])


if __name__=='__main__':
    export(HERE/'compatibility.csv',diagnostic())
    export(HERE/'gates.csv',gates())
    export(HERE/'fit_bounds.csv',fit_bounds())
