"""Use the same dry residue to take water first from product and then from feed."""
from dataclasses import dataclass, replace
from math import exp
from functools import lru_cache
from drying import C,D,GPU,SPEC
from staged import CO2,H2O,HOT,K,MASS,best,split,saturation
from cost import (ANNUITY,HEAT,STEAM,TARGET,charge,pressure)
from burden import LABOR,EXTRA,AUX,MEMBRANE,MODULE
from search import MAX_GAS

INERT = D-CO2
WATER_MASS = .01801528
PRESS = 1e5
R_GAS = 8.314462618


@dataclass(frozen=True)
class Film:
    gpu: float = 10000.
    ratio: float = 3000.
    thickness: float = 0.   # micrometres, positive selects the SPEEK extrapolation

    external: float = 0.    # water resistance outside polymer, s/m

    def intrinsic(self,rh):
        if not self.thickness:
            return self.gpu,self.ratio
        # Approximate 30 C upstream RH correlation. Clamp outside data.
        a = max(0.,min(1.,(rh-.41)/.21))
        b = max(0.,min(1.,(rh-.62)/.19))
        return (45000+28000*a+97000*b)/self.thickness, 1900+200*a+1800*b

    def properties(self,rh):
        water,ratio = self.intrinsic(rh)
        factor = 1+water*GPU*R_GAS*303.15*self.external
        # A water-side limitation alone, no reduction in CO2 crossover.
        return water/factor,ratio/factor


def henry(celsius):
    return .034*exp(2400*(1/(celsius+273.15)-1/298.15))


class Pinch(ValueError):
    pass


def integrate(drop, width, film, n, reverse=False):
    """Midpoint method. Both fluxes must run toward residue throughout."""
    dx = width/n
    leak = area = 0.
    for i in range(n):
        def local(x,c):
            dw, dc, rh = drop(x,c)
            if min(dw,dc)<=0:
                raise Pinch
            gpu,ratio = film.properties(rh)
            return 1/(dw*gpu), dc/(dw*ratio)
        x = width-i*dx if reverse else i*dx
        k = local(x,leak)[1]
        size,slope = local(x+(-.5 if reverse else .5)*dx,leak+.5*dx*k)
        leak += dx*slope
        area += dx*size
    local(0 if reverse else width,leak)
    return area*(K/C)/(PRESS*GPU),leak


@lru_cache(maxsize=512)
def membranes(p,z,t=20.,ppm=200,lo=Film(),hi=Film(),enhance=1.4,n=256,tail_ppm=0.,target=.95):
    """One wet raw mole. The product is C dry moles after all four loss terms."""
    C = target*CO2  # per mole of kiln gas. Membrane areas use unchanged kiln throughput.
    ps = saturation(303.15)
    yi = ps*enhance/p
    ratio = yi/(1-yi)
    residue = C*ppm/(1e6-ppm)
    sf = min(H2O,saturation(t+273.15))
    # Henry sensitivity. Charge CO2 leaving in both drains against recovery.
    fliq = pliq = lf = lp = 0.
    for it in range(30):
        inlet = sf/(1-sf)*(D-fliq)
        fliq = (H2O-inlet)*WATER_MASS*henry(t)*(CO2-fliq)/(D-fliq+inlet)
        rich = C+lp+pliq
        shell = CO2-fliq-lf-rich
        heel = (shell+INERT)*tail_ppm/(1.e6-tail_ppm)
        if shell<=0 or z*rich+heel>=inlet or z*rich<=ratio*(C+lp):
            raise Pinch
        # High-pressure sheet, starting at the dry product end.
        xp = ratio*(C+lp)-residue
        def product(x,l):
            water = (residue+x)/(C+residue+x+l)
            total = INERT+shell+l+x+heel
            return p*water/enhance-(x+heel)/total, p*(1-water)-(shell+l)/total, p*water/enhance/ps
        pa,newp = integrate(product,xp,hi,n)
        pliq_new = (rich*z-xp-residue)*WATER_MASS*henry(30.)*p*(1-yi)
        # Low-pressure sheet, starting at the raw wet end. Residue entering
        # this sheet already contains all water and CO2 lost in the first.
        xf = inlet-z*rich-heel
        def feed(x,l):
            a = D-fliq-l+z*rich+x+heel
            b = D-fliq-l-C-pliq+xp+x+heel
            return ((z*rich+x+heel)/a-(xp+x+heel)/b,
                    (CO2-fliq-l)/a-(CO2-fliq-l-C-pliq)/b, (z*rich+x+heel)/a/ps)
        fa,newf = integrate(feed,xf,lo,n,reverse=True)
        error = max(abs(newp-lp),abs(newf-lf),abs(pliq_new-pliq))
        lp,lf,pliq = newp,newf,pliq_new
        if error<1e-12:
            break
    else:
        raise ArithmeticError('membrane flux iteration failed')
    # Audit a one-pass balance over both sheets, condensers and capture.
    exhaust = shell+lp+lf
    liquid = H2O-inlet+z*rich-xp-residue
    assert abs(C+exhaust+fliq+pliq-CO2)<1.e-10
    assert abs(xp+xf+heel+liquid+residue-H2O)<1.e-10
    assert min(shell,xp,xf,liquid,fliq,pliq)>=0
    assert abs((CO2-exhaust-fliq-pliq)/CO2-target)<1.e-9
    return dict(feed_m2=fa,product_m2=pa,product_water=xp,feed_water=xf,
                feed_loss=lf,product_loss=lp,feed_drain=fliq,product_drain=pliq,
                capture=rich/(CO2-fliq-lf),gross=rich/C,feed_co2=CO2-fliq-lf,
                outlet_co2=shell/(INERT+shell+heel),water_ppm=ppm,tail_water=heel)


def design(p,z,nstage=5,prices=SPEC,high_cost=200.,low_cost=MODULE,
           cp=1.5,gamma=143.1,void=0.,allowance=MAX_GAS,heat_penalty=0.,**kwargs):
    """Return a partial cost only. No price for a pressure shell or bulk cooling."""
    if z*p/(1+z)>=saturation(HOT):
        return None
    try:
        data = membranes(p,z,**kwargs)
    except Pinch:
        return None
    # Drying without glycol. Remove the original dryer package and its burden.
    s = replace(prices,dryer=0.,glycol=0.)
    gross = data['gross']
    split.cache_clear()
    point = best(nstage,p,s,gamma=gamma,kinetics=True,duty_limit=STEAM+allowance,
                 equipment_adder=EXTRA,z=z,leak=CO2-data['feed_co2'],gross=gross,
                 dry_feed=True,cp=cp,void=void,residual=data['tail_water'],heat_penalty=heat_penalty)
    if point is None:
        return None
    fa,pa = data['feed_m2'],data['product_m2']
    # Product housing may be more expensive. Identical replacement film cost.
    price = pressure(p,s)
    hx = point['rec']+point['heater']+point['cooler']
    costs = dict(power=price['power'],compression=price['compression'],
                 heat=HEAT*max(0.,point['heat']-STEAM),
                 thermal=hx*ANNUITY*s.install*s.unit,
                 **charge(MASS*gross*point['seconds'],s))
    base = sum(costs.values())
    assert abs(base+(costs['thermal']+price['compression'])*EXTRA-point['total'])<1.e-7
    costs.update(membrane=(fa*low_cost+pa*high_cost)*ANNUITY,
                 renew=(pa+fa)*MEMBRANE,labor=LABOR)
    costs['maintenance_tax'] = EXTRA*sum(costs[k] for k in ('thermal','compression','membrane'))
    partial = sum(costs.values())
    return dict(p=p,z=z,n=nstage,**data,**costs,kJ_mol=point['h'],recovery=point['r'],
                heat_GJ_t=point['heat'],duration=point['seconds'],cuts=point['cuts'],
                UA=hx,inventory=MASS*gross*point['seconds'],partial=partial,
                budget=TARGET-partial,quarter=partial+.25*AUX,half=partial+.5*AUX)


if __name__=='__main__':
    print(membranes(28,.036))
    print(design(28,.036))
    for n in (4,5,8,12):
        for p in (22,25,28,30,32):
            x=design(p,.036,n)
            print(n,p,*(round(x[k],5) for k in ('partial','quarter','capture','feed_m2','product_m2')) if x else '-')
