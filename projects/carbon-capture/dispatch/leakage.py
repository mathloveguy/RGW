"""What if upstream leakage is tolerated? Constant link Pe sensitivity."""
import argparse
import csv
from dataclasses import replace
from math import expm1,log
from pathlib import Path
from backflow import solve
from distributor import bound
from model import HERE,prepare,write
from faces import D,make,N
from reproduce import parse


def rows(lib):
    with (HERE/'faces_input.csv').open() as f:
        p = next(csv.DictReader(f))
    with (HERE/'faces.csv').open() as f:
        r = min((r for r in csv.DictReader(f) if r['pass_model']=='1'),
                key=lambda z:float(z['total']))
    x = parse(p)
    duty = make(float(p['bore_L_kg']),float(p['length_um']),float(p['void']),
                int(p['ppm']),float(p['margin']))
    q = float(r['q'])
    spent = float(r['wash_mol_kg'])
    gross = prepare(duty.product_ppm)[2]
    head = float(r['head_Pa'])
    # Give all bed uptake to the operator, including CO2 normally lost in
    # the downstream film and drains. Keep the specified product rinse.
    def run(pe):
        z = solve(lib,x,duty,q,-pe,1,960)
        best = .95*gross*(z['uptake']-spent)/q
        a = bound(p,r,head,D,link_pe=pe)
        b = bound(p,r,1000,D/10,link_pe=pe)
        return dict(link_Pe=pe,reverse=1/expm1(pe),uptake=z['uptake'],max_net=best,
                    balance=z['balance'],residual=z['max_flux_error'],
                    pressure_Pa=a['loss_Pa'],relaxed_Pa=b['loss_Pa'])
    lo,hi = .1,log(1+N/1.e-4)
    assert run(lo)['max_net']<.95<=run(hi)['max_net']
    for _ in range(14):
        mid = (lo+hi)/2
        if run(mid)['max_net']<.95:
            lo = mid
        else:
            hi = mid
    for pe in sorted([1.,lo,hi,5.,log(1+N/1.e-4)]):
        yield run(pe)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('lib',type=Path)
    a=cli.parse_args()
    write('leakage.csv',rows(a.lib))
