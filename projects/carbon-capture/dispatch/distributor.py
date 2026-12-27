"""Hydraulic cost of spreading gas over the face, see DISTRIBUTOR.md."""
from math import log,sqrt
import csv
from model import HERE,write,prepare
from faces import MU,N
from axial import D
from reproduce import parse


def bound(point,row,head,diff,all_space=False,link_pe=None):
    x = parse(point)
    f = float(point['bore_L_kg'])
    length = float(point['length_um'])*1.e-6
    m = float(row['kg'])/x.beds
    rate = prepare(int(point['ppm']))[5]*(x.adsorb+273.15)/(307.15*x.cold_slots)
    q = .65*rate
    b = diff*(log(1+N/.0001) if link_pe is None else link_pe)
    spare = sum(float(row[k]) for k in ('plenum_L_kg','link_L_kg','spare_L_kg'))
    if all_space:
        spare = float(point['void'])
    V = m*.001*spare
    longest = length*sqrt(head/(.65*float(row['bore_Pa'])))
    face = m*.001*(1+f)/longest
    u = rate/face
    v = sqrt(q*b/V)
    ratio = max(1.,v/u)
    F = .5*log(ratio)-.75+1/ratio-.25/ratio**2
    # The smallest log factor gives one link all the space. The convex
    # power-law part then uses the actual sum bound on all N links.
    velocity = sqrt(7*N*q*b/V)
    gap = (6/7)*V/(2*N*face)
    value = N*2*MU*sqrt(96*b*F*velocity/gap**3)
    return dict(head_Pa=head,gas_D=diff,whole_void=int(all_space),V_m3=V,
                length_max_um=longest*1.e6,face_min_m2=face,ratio_floor=ratio,
                gap_relaxed_um=gap*1.e6,velocity_relaxed=velocity,loss_Pa=value,
                multiple=value/head)


def study():
    with (HERE/'faces_input.csv').open() as f:
        point = next(csv.DictReader(f))
    with (HERE/'faces.csv').open() as f:
        row = min((r for r in csv.DictReader(f) if r['pass_model']=='1'),
                  key=lambda z:float(z['total']))
    base = float(row['head_Pa'])
    for head,whole in ((base,False),(1000.,False),(1000.,True)):
        for diff in (D,D/10):
            yield bound(point,row,head,diff,whole)


if __name__=='__main__':
    write('distributor.csv',study())
