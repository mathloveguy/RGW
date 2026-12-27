"""Gas switching cost scenarios for a bank of fixed beds. See SWITCHING.md.
All prices November 2022 US dollar proxies. No component selection or safety rating.
"""
import csv
from functools import lru_cache
from math import ceil, floor, log, pi, sqrt
from pathlib import Path

# Rates per original tonne. See the parent benchmark and humid/model/burden.py.
ANNUAL = 954034.6025
FLOW = ANNUAL / 7446
UPKEEP = (11089624 + 3548680*1.25 + 5323019)/671212000
FIXED = (.0884 + UPKEEP) / ANNUAL
WACC = .0656
CRF = WACC/(1-(1+WACC)**-30)
POWER = .06728 + .0036*2.3665134934/(585/FLOW)  # include shared cooling
REFERENCE_VOLUME = 387145.164407 / 320
PERIOD = 1155.843111
COLD = 458.319867/PERIOD
HOT = 300.914091/PERIOD
RAW, FEED, TAIL, GAS = 72.07921, 67.29417, 45.86530, .3978625
RHO_IN, RHO_OUT = 1.29891, 1.11679
EQU = .68*REFERENCE_VOLUME/PERIOD  # aggregate m3/s at hot-bed conditions
VALVE_PPI = 558.306/610.830
AUTOMATION_PPI = 308.903/339.778
UPLIFT = 1.18 * 1.48 * 1.10  # US EPA adsorber factors, local piping allowance only
# Nominal inches. 300 and 600 trunnion body prices in February 2021 USD,
# lower undated FOB USD, then Cv and torque N m (Emerson) by class.
INCH = (3,4,6,8,10,12,14,16,18,20,24)
RELIA = {300:(587,818,1655,2685,4436,6722,8936,13236),
         600:(725,1051,2332,3478,5605,8472,11784,16804)}
FOB = {300:(187,288,673,1035,1404,2135,3365,5288,6519,8269,12712),
       600:(288,415,948,1442,2385,3115,4077,6923,9038,12500,20577)}
CV = {300:(1100,2200,5400,10000,17100,25000,31000,42000,56000,72000,102000),
      600:(1000,1800,4500,8900,14500,22000,28000,39000,51000,66000,92000)}
TORQUE = {300:(210,330,680,1100,1900,3000,4400,6200,8000,10000,16000),
          600:(360,600,1100,2000,3600,5600,8000,11000,18000,22000,36000)}


def purchase(basis, cl, i):
    """Independent pricing assumptions, not coherent bids."""
    if basis=='utility':
        # Anchor endpoints of body and actuator to 6 and 36 inches.
        scale=max(1.,INCH[i]/6)
        body=9000*scale**(log(90000/9000)/log(6))*VALVE_PPI
        drive=7000*scale**(log(50000/7000)/log(6))*AUTOMATION_PPI
    else:
        body=(RELIA[cl][i]*558.306/453 if basis=='lean' else FOB[cl][i])
        drive=7000*AUTOMATION_PPI
    return body,drive


@lru_cache(maxsize=32768)
def bank(flow,rho,cl,basis,vmax,loss):
    """Cheapest like-size parallel bodies within a nominal velocity screen."""
    best=None
    for i,d in enumerate(INCH[:len(RELIA[cl])] if basis=='lean' else INCH):
        a=pi*(d*.0254)**2/4
        count=ceil(flow/(a*vmax))
        v=flow/(a*count)
        dp=6894.76*(rho/1000)*(flow/count/.0000630902/CV[cl][i])**2
        dp+=loss*rho*v**2/2
        b,m=purchase(basis,cl,i)
        candidate=((b+m)*count,count,d,b*count,m*count,TORQUE[cl][i]*count,dp,v)
        if best is None or candidate<best:
            best=candidate
    return best


def renewal(yearly,life):
    """Equivalent annual full assembly replacements, first purchase excluded."""
    if not life:
        return 0.
    step=life/yearly
    n=ceil(30/step)-1
    if n<=0:
        return 0.
    r=(1+WACC)**(-step)
    return CRF*r*(1-r**n)/(1-r)


@lru_cache(maxsize=32768)
def _switch(n,bar,legs,basis,events,life,period,vmax,loss,equ,eff,cold=COLD,hot=HOT):
    cl=300 if bar<=40 else 600
    ads=max(1,floor(n*cold))
    des=max(1,floor(n*hot))
    # Use simultaneous low counts for peak sizing. Product volume scales as 1/P.
    paths=[bank(FEED/ads,RHO_IN,cl,basis,vmax,loss),
           bank(TAIL/ads,RHO_OUT,cl,basis,vmax,loss),
           bank(GAS*66/bar/des,93.*bar/66,cl,basis,vmax,loss)]
    extra=bank(equ,93.*bar/66,cl,basis,vmax,loss)
    rates=[(v,1,1) for v in paths]+[(extra,legs,events)]
    count=sum(i[1]*k*n for i,k,_ in rates)
    bodies=sum(i[3]*k*n for i,k,_ in rates)
    drives=sum(i[4]*k*n for i,k,_ in rates)
    installed=(bodies+drives)*UPLIFT
    annual_cycles=7446*3600/period
    replacements=sum(i[0]*k*n*renewal(annual_cycles*e,life) for i,k,e in rates)/ANNUAL
    # Work sensitivity: gross catalog torque over 2 x pi/2 rad per cycle.
    electric_kw=sum(i[5]*k*n*e for i,k,e in rates)*pi/(eff*period*1000)
    power=electric_kw*POWER/FLOW
    effective=(FEED*paths[0][6]+TAIL*paths[1][6])/RAW
    # Charge only the excess over 1 kPa already in the parent budget.
    fan=excess_fan(effective)
    return dict(units=n,bar=bar,basis=basis,legs=legs,events=events,life=life,ads=ads,des=des,
                count=count,feed=f'{paths[0][1]}x{paths[0][2]}',tail=f'{paths[1][1]}x{paths[1][2]}',
                product=f'{paths[2][1]}x{paths[2][2]}',leg=f'{extra[1]}x{extra[2]}' if legs else '-',
                bodies=bodies,drives=drives,installed=installed,capital_upkeep=installed*FIXED,
                replacements=replacements,power=power,equivalent_pa=effective,excess_fan=fan,
                usd_t=installed*FIXED+replacements+power+fan)


def switching(volume_m3,bar,legs=1,basis='lean',units=None,*,events=1,life=1000000,
              period=PERIOD,vmax=30.,loss=.5,equ=EQU,eff=.15,cold=COLD,hot=HOT):
    """Each leg is one extra independently valved branch per module.
    Events counts open-and-close cycles per leg per bed cycle. Life zero turns off renewals.
    """
    assert volume_m3>0 and 15<=bar<=70 and basis in ('lean','fob','utility')
    n=max(4,ceil(volume_m3/50.5)) if units is None else units
    assert n>=4 and legs>=0 and events>=1 and life>=0
    return _switch(n,bar,legs,basis,events,life,period,vmax,loss,equ,eff,cold,hot).copy()


def excess_fan(equivalent_pa):
    return max(0.,equivalent_pa-1000)*RAW/1000/.7/FLOW*POWER


def relaxed(basis='lean',cl=600,loss=0.,package=True):
    """Allow fractional parallel bores and arbitrary velocity on just two cold paths."""
    curve=RELIA[cl] if basis=='lean' else FOB[cl]
    entries=[]
    for i in range(len(curve)):
        b,m=purchase(basis,cl,i)
        area=pi*(INCH[i]*.0254)**2/4
        price=(b+m)*UPLIFT if package else b
        # dp = rho*(q/B)^2 where B^-2 converts Cv and includes the assumed fitting.
        inv_b=sqrt(6.89476/(CV[cl][i]*.0000630902)**2+loss/(2*area**2))
        entries.append((price*inv_b,price/area,INCH[i]))
    cheapest,_,d=min(entries)
    per_area=min(row[1] for row in entries)
    thirty=per_area*(FEED+TAIL)/(COLD*30)
    terms=[(q*sqrt(rho)*cheapest/COLD,q/RAW) for q,rho in
           ((FEED,RHO_IN),(TAIL,RHO_OUT))]
    s=sum((m*m*w)**(1/3) for m,w in terms)
    numerator=s**1.5
    dp=max(1000.,(FIXED*numerator/(2*excess_fan(1001)))**(2/3))
    d1,d2=[(m/w)**(2/3)*dp/s for m,w in terms]
    cost=numerator/sqrt(dp)
    assert abs(sum(w*x for x,(_,w) in zip((d1,d2),terms))-dp)<1.e-6
    assert abs(sum(m/sqrt(x) for x,(m,_) in zip((d1,d2),terms))-cost)<1.e-5
    return dict(basis=basis,pressure_class=cl,loss=loss,package=package,nominal_in=d,
                feed_pa=d1,tail_pa=d2,equivalent_pa=dp,purchase_or_installed=cost,
                usd_t=FIXED*cost+excess_fan(dp),capital_if_30_m_s=thirty)


def cases():
    for basis in ('lean','fob','utility'):
        for bar in (15,25,35,40,41,55,66,70):
            for n in (8,12,16,24,36,48):
                yield dict(test='size',**switching(REFERENCE_VOLUME,bar,2,basis,n))
    for legs in (0,1,2,3):
        yield dict(test='extra_path',**switching(REFERENCE_VOLUME,66,legs))
    for life in (100000,210000,1000000,0):
        for levels in (1,2,4,8,12,20,48):
            for label,legs,events in [('shared',2,levels),('dedicated',levels,2)]:
                yield dict(test=label,**switching(REFERENCE_VOLUME,66,legs,events=events,life=life))
    for velocity in (15,30,40,60,90):
        for loss in (0.,.5,2.):
            yield dict(test=f'v{velocity}_K{loss}',**switching(REFERENCE_VOLUME,66,2,vmax=velocity,loss=loss))
    for rate in (.5,1.,2.,4.):
        yield dict(test=f'transfer_{rate}',**switching(REFERENCE_VOLUME,66,2,equ=EQU*rate))


def write(name,rows):
    with (Path(__file__).resolve().parents[1]/'results'/name).open('w',newline='') as f:
        for i,row in enumerate(rows):
            if not i:
                w=csv.DictWriter(f,list(row),lineterminator='\n')
                w.writeheader()
            w.writerow({k:round(v,8) if isinstance(v,float) else v for k,v in row.items()})


def service():
    # Alternative older maintenance history for a different gas. Replace the
    # regular mechanical maintenance charge and omit assembly renewals.
    labor=UPKEEP-11089624/671212000
    price=3333*558.306/436.600
    count=switching(REFERENCE_VOLUME,66,0)['count']
    for k in (1,2,4,8,12,20,48):
        x=switching(REFERENCE_VOLUME,66,2,events=k,life=0)
        base=switching(REFERENCE_VOLUME,66,2,events=k)
        annual=7446*3600/PERIOD
        charge=price*(count*renewal(annual,100000)+
                      (x['count']-count)*renewal(k*annual,100000))/ANNUAL
        removed=x['installed']*labor/ANNUAL
        yield dict(events=k,service=charge,removed=removed,
                   service_case=x['usd_t']-removed+charge,standard_case=base['usd_t'])


if __name__=='__main__':
    write('service.csv',service())
    write('switching.csv',cases())
    write('relaxed.csv',(relaxed(b,c,k,g) for b in ('lean','fob','utility')
                         for c in (300,600) for k in (0.,.05,.5,1.) for g in (True,False)))
