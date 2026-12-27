"""Does the reported volumetric uptake support the high-capacity bed? See PACKING.md."""
import argparse
import csv
from dataclasses import replace
from pathlib import Path
from backflow import solve
from lattice import PORE, replay, setup
from model import HERE, prepare, write
from reproduce import parse

STP = 8.314462618*273.15/101.325   # ideal L per mol, 0 C and 1 atmosphere


def rows(library,gas):
    with (HERE/'rich_input.csv').open() as f:
        p = next(csv.DictReader(f))
    with (HERE/'rich.csv').open() as f:
        base = next(csv.DictReader(f))
    x = parse(p)
    q = float(base['q'])
    for vv,binder in [(84.,0.),(79.,0.),(84.,.05)]:
        fraction = 1.-PORE-binder
        cap = vv*fraction/STP
        duty = replace(setup(float(p['void']),int(p['ppm'])),retained=cap/3)
        result = solve(gas,x,duty,q,1.e7,1,960)
        r, = replay(library,True,True,False,'rich',capacity=cap)
        yield dict(crystal_vv=vv,binder=binder,required_vv=3.8*STP/fraction,cap=cap,
                   fixed_uptake=result['uptake'],required=q,
                   fixed_bed_removal=result['removal_on_bed_feed'],
                   resized_kg=r['kg'],resized_q=r['q'],resized_net=r['net'],
                   impurity=r['impurity'],spare=r['spare'],link_fits=r['link_fits'],
                   before_mixing=r['before_mixing'],subtotal=r['subtotal'],
                   preliminary_ok=r['preliminary_ok'])


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('library',type=Path)
    cli.add_argument('gas',type=Path)
    a=cli.parse_args()
    write('packing.csv',rows(a.library,a.gas))
