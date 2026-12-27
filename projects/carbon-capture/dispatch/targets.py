"""Cost reductions required at fixed service, geometry, flow and life."""
import csv
from model import HERE, OWN, cost, write, HEAT, STEAM

TARGET = 5.84


def points(case):
    with (HERE/(case+'_input.csv')).open() as f:
        x = next(csv.DictReader(f))
    with (HERE/(case+'.csv')).open() as f:
        rows = list(csv.DictReader(f))
    if case in ('rich','weekly','temperate'):
        r, = rows
        labels = ('coolest','weekly')
        thermal = float(r['thermal'])
        raw = None
    else:
        r = min((p for p in rows if p['pass_model']=='1' and float(p['stagnant'])==0),
                key=lambda p:float(p['total']))
        labels = ('total','weekly')
        thermal = OWN*float(r['thermal_budget'])
        raw = float(r['raw_metal'])
    kg = float(r['kg'])
    life,n,first,rest = cost(kg,float(x['period']),210000)
    assert abs(kg*float(x['gamma'])*.001*150*OWN/.95-thermal)<1.e-7
    media = first+rest
    if 'media' in r:
        assert abs(media-float(r['media']))<1.e-7
    fuel = max(0.,float(r['hot_GJ'])-STEAM)*HEAT
    for label in labels:
        baseline = float(r[label])
        room = TARGET-baseline
        # Negative ceilings explicitly retain the size of the deficit.
        yield dict(case=case,calendar='three_stops' if label=='weekly' else 'coolest',
                   USD_t=baseline,kg=kg,life_y=life,renewals=n,media_t=media,
                   contact_heat_t=thermal,extra_fuel_t=fuel,without_fuel=baseline-fuel,
                   zero_media_and_contact_heat=baseline-media-thermal,
                   media_ceiling_USD_kg=6*(1+room/media),
                   contact_heat_ceiling_USD_kW_K=150*(1+room/thermal),
                   common_fraction=1+room/(thermal+media),
                   heat_ceiling_with_1M=150*(1+(room-1.e6*OWN)/thermal),
                   heat_ceiling_with_3kg_media=150*(1+(room+.5*media)/thermal),
                   thermal_capital=thermal/OWN,raw_metal=raw,
                   room_beyond_metal=(thermal+room)/OWN-raw if raw is not None else None,
                   remaining_capital=room/OWN)


def build(case):
    from math import pi
    from lattice import HALF
    from foil import RHO, USD_KG
    from model import prepare
    with (HERE/(case+'_input.csv')).open() as f:
        x = next(csv.DictReader(f))
    with (HERE/(case+'.csv')).open() as f:
        r = min((r for r in csv.DictReader(f) if r['pass_model']=='1' and float(r['stagnant'])==0),
                key=lambda r:float(r['total']))
    count = int(x['zones'])-1+2*(case=='ends')
    solid = float(r['kg'])*.001
    plate = solid*(1+float(x['bore_L_kg']))/(float(x['length_um'])*1.e-6)
    collector = solid/(2*HALF*1.e-6)
    holes = count*plate/(pi*(float(r['spacing_um'])*.5e-6)**2)
    link_area = pi*(float(r['opening_um'])*.5e-6)**2
    flow = prepare(int(x['ppm']))[5]*(float(x['adsorb'])+273.15)/307.15
    per_plate = flow/int(x['cold_slots'])/float(r['link_speed'])/link_area
    assert abs(per_plate*int(x['beds'])*count/holes-1)<1.e-7
    raw = RHO*USD_KG*(collector*6.e-6+plate*count*float(r['link_length_um'])*1.e-6)
    assert abs(raw/float(r['raw_metal'])-1)<1.e-7
    capital = float(r['thermal_budget'])+(TARGET-float(r['total']))/OWN
    area = collector+plate*count
    net = capital-raw
    return dict(case=case,plates_per_stack=count,plate_m2=count*plate,collector_m2=collector,
                openings=holes,open_fraction=link_area*holes/(count*plate),
                thermal_ceiling_USD=capital,raw_metal_USD=raw,remaining_USD=net,
                remaining_USD_m2=net/area,remaining_USD_per_million_openings=net*1.e6/holes,
                remaining_with_1M_USD_m2=(net-1.e6)/area)


def patches(case):
    """Reassign unallocated but already charged mobile gas to radial gaps."""
    from math import sqrt
    a = build(case)
    with (HERE/(case+'.csv')).open() as f:
        p = min((r for r in csv.DictReader(f) if r['pass_model']=='1' and float(r['stagnant'])==0),
                key=lambda r:float(r['total']))
    with (HERE/(case+'_input.csv')).open() as f:
        x = next(csv.DictReader(f))
    r = {k:float(v) for k,v in p.items() if k!='case' and v}
    d = r['face_Pa']
    assert abs(d-r['tubes_Pa'])<1.e-5
    slope = r['added_fan']/r['extra_Pa']
    space = r['plenum_L_kg']
    if case!='ends':
        space -= 1.4*(1+float(x['bore_L_kg']))/float(x['length_um'])
    for use in (0.,.5,1.):
        scale = 1+use*r['spare_L_kg']/space
        z = scale**3
        for mode,ratio in [('low_head',sqrt(z)),('few_openings',z+sqrt(z*(z-1)))]:
            saved = d*(2-ratio/z-1/ratio)
            assert -1.e-6<saved<=r['extra_Pa']
            holes = a['openings']/ratio
            capital = a['remaining_USD']+saved*slope/OWN
            yield dict(case=case,used_fraction=use,objective=mode,
                       remaining_L_kg=r['spare_L_kg']*(1-use),gap_um=scale*r['radial_gap_um'],
                       opening_um=r['opening_um']*sqrt(ratio),patch_um=r['spacing_um']*sqrt(ratio),
                       holes=holes,saved_Pa=saved,cost=r['total']-saved*slope,
                       remaining_USD_per_million=capital*1.e6/holes)


if __name__=='__main__':
    write('targets.csv',(row for name in ('rich','temperate','weekly','faces','compact','redistribute','trim','mild','ends')
                         for row in points(name)))
    write('fabrication.csv',(build(name) for name in ('compact','redistribute','trim','mild','ends')))
    write('patches.csv',(z for name in ('redistribute','trim','ends') for z in patches(name)))
