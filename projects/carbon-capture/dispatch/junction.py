"""How much open space can the round arrays place between contacts? See FACES.md."""
import csv
from math import log,sqrt
from model import HERE,prepare,write,OWN
from reproduce import parse
from axial import D
from faces import GAP,MU
from foil import USD_KG,RHO


def trial(variant,p,r):
    x = parse(p)
    f = float(p['bore_L_kg'])
    stages = int(r['zones'])
    n = stages-1
    unit = float(r['kg'])/x.beds
    spare = float(r['spare'])
    length = float(r['length_max'])
    pressure = float(r['head_available'])
    flow = prepare(int(p['ppm']))[5]*(x.adsorb+273.15)/(307.15*x.cold_slots)
    product = log(1+n/.0001)*D/.65
    drag = 1.25/2+32*MU/product
    c = 1000*n*n*flow*product*drag/(unit*pressure)
    t = 2*stages*(1+f)
    gap0 = max(0.,spare)*length/t
    best = gap = max_cost = min_solid = None
    if spare>c:
        # x = (chosen length / maximum length)^2. Use the root in (0,1).
        u = 2*(spare-c)/(2*spare+c+sqrt(c*(8*spare+c)))
        assert abs(spare*(1-u)**2-c*(1+u))<1.e-9
        best = length*sqrt(u)
        gap = (spare-c/(1-u))*best/t
        metal_area = n*unit*.001*(1+f)/(best*1.e-6)*x.beds
        max_cost = float(r['thermal'])/OWN/metal_area
        min_solid = metal_area*6.e-6*RHO*USD_KG
    return dict(variant=variant,zones=stages,spare=spare,length_max_um=length,
                gap_no_links_nm=gap0*1000,min_link_L_kg=c,length_opt_um=best,
                gap_with_links_nm=gap*1000 if gap else None,
                screen=int(gap is not None and gap>=GAP),
                plate_ceiling_USD_m2=max_cost,raw_6um_USD=min_solid)


def rows():
    for key in ['lattice','staged','rich','weekly','temperate']:
        with (HERE/(key+'_input.csv')).open() as f:
            p = next(csv.DictReader(f))
        with (HERE/(key+'.csv')).open() as f:
            for row in csv.DictReader(f):
                yield trial(key,p,row)


if __name__=='__main__':
    write('junction.csv',rows())
