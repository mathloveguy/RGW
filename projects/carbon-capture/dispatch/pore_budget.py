"""Invert the linked pore volume, hydraulic gap and mass-transfer budget."""
import argparse
import csv
from math import sqrt
from model import HERE, write
from financed import LINKS,TRIALS
from integrated import CASES
from reproduce import parse


def samples(prefix,files):
    points = {}
    for path in files:
        with (HERE/path).open() as f:
            for row in csv.DictReader(f):
                points[row.get('case',row.get('name'))] = row
    with (HERE/(prefix+'package.csv')).open() as f:
        for row in csv.DictReader(f):
            name = row['case']
            x = parse(points[name])
            case = TRIALS[name][0] if name in TRIALS else name
            area = float(row['support_m2'])
            kg = float(row['kg'])
            span = CASES[case][2]
            channel = float(row['gap_um'])*.001*area/kg
            slack = float(row['slack_L_kg'])
            depth = x.diameter/sqrt(20)
            pore,rate = 0.,1.
            if name in LINKS:
                span,rate = LINKS[name]
                pore = .003
                depth *= sqrt(2*rate*pore)
            # V = 1 L/kg. Underlying reference proxy on the unscaled coating.
            factor = depth*sqrt(20)/x.diameter
            c = channel*factor**(2/3)
            a = slack+channel+pore
            assert 0<a<.5
            critical = 128*c**3/(27*a**4)
            t = (4*c/(3*a))**1.5
            free = a/4
            assert abs(t*t/(2*free*critical)-1)<1e-9
            assert abs(free+c*t**(-2/3)-a)<1e-9
            depth_at_ref = x.diameter/sqrt(20)*sqrt(a/2)
            min_foil = .003*1000/depth_at_ref
            # Independent of the pressure law. Require a specified minimum gap.
            # c0 = L/kg occupied at 0.7 micrometre on the reference footprint.
            c0 = .7e-3*factor*area/kg
            at700 = 27*c0*c0/(8*a**3)
            assert abs(a/3+c0/sqrt(2*at700*a/3)-a)<1e-9
            gap = float(row['gap_um'])
            yield dict(case=name,gap_nm=1000*gap,air_Kn=.070/gap,
                       max_gap_nm=1e6*(a-pore)*kg/area,
                       diffusivity_700nm=at700,largest_gap_at_ref_nm=700/sqrt(at700),
                       current_depth_um=depth,path_mm=span,channel_L_kg=channel,
                       allocated_pore=pore,used_multiplier=rate,available=a,
                       fixed_limit=slack+pore,
                       fixed_multiplier=factor**2/(2*(slack+pore)) if slack+pore>0 else None,
                       best_pore=a/4,best_depth_ratio=t,required_multiplier=critical,
                       max_reference_path_um=span*1000/sqrt(critical),
                       reference_depth_um=depth_at_ref,area_at_reference=kg*1000/(2*depth_at_ref),
                       foil_L_kg=min_foil,added_capacity=min_foil*2.7*.935/1.5)


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--prefix',default='')
    cli.add_argument('--inputs',nargs='+',default=['inputs.csv','finance_inputs.csv'])
    a=cli.parse_args()
    write(a.prefix+'pore_budget.csv',samples(a.prefix,a.inputs))
