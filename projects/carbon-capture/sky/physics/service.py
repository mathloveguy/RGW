"""Work and cash boundaries for direct air capture."""
from math import log, log1p
from pathlib import Path
import csv

HERE = Path(__file__).resolve().parent
MW, MW_W = 44.0095, 18.01528  # g/mol
TON = 1.e6/MW                 # mol CO2/t
R, ATM = 8.314462618, 101325.
HOURS, CRF, PRICE = 8760.*.9, .075, 30.


def table(name):
    with (HERE/name).open() as f:
        return list(csv.DictReader(f))


GAS = {int(r['C']):tuple(float(v) for v in list(r.values())[1:]) for r in table('fluids.csv')}


def export(path,rows):
    with Path(path).open('w') as f:
        for i,row in enumerate(rows):
            if not i:
                writer = csv.DictWriter(f,fieldnames=row.keys(),lineterminator='\n')
                writer.writeheader()
            writer.writerow({k:round(v,10) if isinstance(v,float) else v for k,v in row.items()})


def mkwh(c):
    return TON*R*(c+273.15)/3.6e6


def m(y):
    return y*log(y)+(1-y)*log1p(-y) if 0<y<1 else 0.


def mix(x,r,y=1.):
    """Dimensionless reversible work per mole CO2 for a dry ideal binary."""
    assert 0<x<y<=1 and 0<=r<=1
    if not r:
        return log(y/x)+((1-y)/y)*log((1-y)/(1-x)) if y<1 else -log(x)
    f,p=1/(x*r),1/y
    z=(1/r-1)/(f-p)
    return p*m(y)+(f-p)*m(z)-f*m(x)


def dilute(c=25,x=420.e-6,r=.745,y=1.):
    return mkwh(c)*mix(x,r,y)


def volume(c,x,r,rh=0.,p=ATM):
    return TON*R*(c+273.15)/((p-rh*GAS[c][1])*x*r)


def curves():
    for ppm in (400,420,425,450):
        for c in (5,20,25,30,40):
            for r in (0.,.25,.5,.745,.9,1.):
                x=ppm*1.e-6
                w = dilute(c,x,r)
                dense = GAS[c][0]
                air = volume(c,x,r) if r else None
                yield dict(ppm=ppm,celsius=c,recovery=r,air_m3_t=air,
                           separation95_kWh_t=dilute(c,x,r,.95),separation_kWh_t=w,
                           compression_kWh_t=dense,delivered_kWh_t=w+dense,
                           pure_1atm_USD_t=w*PRICE/1000,delivered_USD_t=(w+dense)*PRICE/1000,
                           fan10Pa_kWh_t=air*10/.65/3.6e6 if air else None)


def ceilings():
    for c,ppm in [(20,400),(25,420),(25,425),(30,420)]:
        x = ppm*1.e-6
        press = GAS[c][0]
        for r in (.25,.745):
            air = volume(c,x,r)
            sep = dilute(c,x,r)
            for target,price in [(1.13,30.),(1.24,60.),(5.,30.),(10.,30.),(19.,30.)]:
                allowed = target*1000/price
                b = allowed-press
                yield dict(ppm=ppm,celsius=c,recovery=r,USD_MWh=price,target_USD_t=target,
                           electricity_only_kWh_t=allowed,
                           max_USD_MWh_reversible=target*1000/(press+sep),
                           max_USD_MWh_compression=target*1000/press,
                           free_equivalent_needed_kWh_t=max(0.,press+sep-allowed),
                           allowable_fan_Pa=allowed*3.6e6*.65/air,
                           after_ideal_compression_Pa=b*3.6e6*.65/air,
                           max_capital_USD_per_nameplate_t=target*.9/CRF,
                           max_capital_after_compression=b*price*.9/1000/CRF)


def humidity():
    for c in [20,25]:
        coeff=mkwh(c)
        for dry in (.1,.15,.3,.5,.7):
            for wet in (.8,1.):
                for p in (500.,2000.,5000.,ATM):
                    w=dilute(c,420.e-6,.745)+coeff*log(p/ATM)
                    h=coeff*log(wet/dry)
                    nu=w/h
                    yield dict(celsius=c,dry_RH=dry,wet_RH=wet,release_CO2_Pa=p,
                               concentration_kWh_t=w,water_mol_mol=nu,
                               water_t_t=nu*MW_W/MW,
                               remaining_kWh_t=GAS[c][0]+coeff*log(ATM/p))


if __name__=='__main__':
    export(HERE/'minimum.csv',curves())
    export(HERE/'ceilings.csv',ceilings())
    export(HERE/'water.csv',humidity())
    print('Legacy dry 95% check',dilute(20,400e-6,.745,.95))
    # Independent small-x formula for pure product at finite recovery.
    assert abs(mix(.00042,.745)-(-log(.00042)+1+.255/.745*log(.255)))<.001
