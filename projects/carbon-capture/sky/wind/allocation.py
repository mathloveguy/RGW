"""Separate the price of exposed coating from the price of the frontal structure."""
from contact import CRF, GAP, MODES, MU, RE_MAX, simulate, weather, write, HERE
import csv


def rows():
    with (HERE/'limits.csv').open() as f:
        angles = {r['station']:float(r['normal_deg']) for r in csv.DictReader(f)}
    with (HERE/'lengths.csv').open() as f:
        passive = list(csv.DictReader(f))
    for site, obs in weather().items():
        for bi in MODES:
            tag = 'perfect' if bi is None else str(bi)
            # At U = D L/(gap^2 theta), the exposed area for a fixed
            # capture rate is constant, the face ~1/L and fan power ~L^2.
            ref = .1
            angle = angles[site]
            fan = simulate(site,obs,angle,ref,bi,'fan')
            area = fan['sheet_m2_per_Mt_y']
            face_const = fan['face_m2_per_Mt_y']*ref
            energy_const = fan['fan_USD_t_30']/ref**2
            re_limit = min(RE_MAX*MU*GAP*MODES[bi][4]/(2*a.rho*a.diffusion) for a in obs)
            assert re_limit > ref
            subset = [r for r in passive if r['station']==site and r['Bi']==tag]
            for face in (5.,25.,100.):
                # Illustrative installed charges. Assign all remaining funds to sheet area.
                length = min(re_limit, (face*CRF*face_const/(2.e6*energy_const))**(1/3))
                base = dict(station=site,Bi=tag,face_USD_m2=face,Re_limit_mm=1000*re_limit)
                def cap(r):
                    other = face*CRF*float(r['face_m2_per_Mt_y'])/1.e6+float(r['fan_USD_t_30'])
                    return (1.13-other)*1.e6/(CRF*float(r['sheet_m2_per_Mt_y']))
                best = max(subset,key=cap)
                for policy in ('wind','fan','assist'):
                    r = best if policy == 'wind' else simulate(site,obs,angle,length,bi,policy)
                    if policy == 'fan':
                        assert abs(r['sheet_m2_per_Mt_y']/area-1) < 1.e-9
                        assert abs(r['fan_USD_t_30']/(energy_const*length**2)-1) < 1.e-9
                    decision = cap(r)
                    charge = face*CRF*float(r['face_m2_per_Mt_y'])/1.e6
                    yield dict(**base,policy=policy,length_mm=float(r['length_mm']),
                               face_m2_per_Mt_y=float(r['face_m2_per_Mt_y']),
                               sheet_m2_per_Mt_y=float(r['sheet_m2_per_Mt_y']),
                               structure_USD_t=charge,fan_USD_t=float(r['fan_USD_t_30']),
                               cap_USD_m2_30=decision)


if __name__ == '__main__':
    write('allocation.csv',list(rows()))
