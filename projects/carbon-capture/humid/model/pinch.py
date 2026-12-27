"""Can the water-selective tandem actually use the residue of the coadsorption model?"""
import csv
from paths import HERE
from front import Bed, saturation
from coupled import calibrate, loop
from drying import temperature



def extra():
    """Explore small net-loss allowances. Keep the dry kiln ratio fixed."""
    for p,h in ((10.5,47.),(10.5,60.),(12.,60.)):
        for y in (.006,.00925,.013,.02):
            for capture in (.95,.953,.956,.96):
                if p==10.5 and capture==.95:
                    continue
                c = Bed(water=y,co2=.3075*(1-y)/.9405,goal=capture)
                link = calibrate(3.,2.,h)
                status,i,x = loop(c,link,p)
                yield p,h,y,capture,status,i,x


def rows():
    with (HERE/'coupled.csv').open() as f:
        for row in csv.DictReader(f):
            if (row['tag']=='limited' and row['bar']=='10.5'
                    and .006<=float(row['water_in'])<=.02):
                yield (10.5,float(row['H']),float(row['water_in']),.95,row['result'],
                       int(row['cycles']),row)
    yield from extra()


def check(p,h,y,capture,status,i,x):
    values = dict(bar=p,H=h,water_in=y,capture=capture,status=status,cycles=i)
    if status!='closed':
        return values
    co2 = .3075*(1-y)/.9405
    take = co2*capture
    q = float(x['delivered'])
    z = float(x['vapor'])/q
    # Here we use the net inventory at closure, assuming no separate bed drain.
    tail = (y-z*take)/(1-(1+z)*take)
    # Assume no CO2 losses in the conditioning system. Water from the high
    # pressure sheet enters the residue before it sweeps the low pressure sheet.
    wet = 1.4*saturation(303.15)/p
    ratio = wet/(1-wet)
    assert wet<1. and tail>=0
    low = 1.e6*tail*1.4/p
    data = dict(values,q=q,min_pc=float(x['min_pc']),water_ratio=z,tail_ppm=tail*1.e6,
                min_product_ppm=low,loss_pct=100*(1-.95/capture))
    for ppm in (200,350,500):
        target = ppm/(1.e6-ppm)
        bound = z-ratio+target
        # The wet feed entrance cannot be drier than the specified bed feed.
        data['max_pre_c_'+str(ppm)] = temperature(bound) if bound>y and ppm>low else ''
    return data


if __name__=='__main__':
    keys = ('bar H water_in capture status cycles q min_pc water_ratio tail_ppm '
            'min_product_ppm loss_pct max_pre_c_200 max_pre_c_350 max_pre_c_500').split()
    with (HERE/'pinch.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,keys,lineterminator='\n')
        writer.writeheader()
        for args in rows():
            x=check(*args)
            writer.writerow({k:round(v,8) if isinstance(v,float) else v for k,v in x.items()})
            f.flush()
