"""Metered desorption, weather scheduling and cost limits. See README for scope."""
from collections import defaultdict
import csv
from datetime import datetime, timedelta
import hashlib
import json
import math
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

HERE = Path(__file__).resolve().parent
A = .05 * 1.9                    # effective solar aperture, m²
H, UP, CRF, YEARS = 8784, .9, .075, 12
FAN = .5 * 1000 / 3.6 * .03      # 0.5 MJ per kg
COMP = 132 * .03
B = 19 - COMP - FAN


def write(name, rows):
    with (HERE/name).open('w', newline='') as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator='\n')
        w.writeheader()
        for row in rows:
            w.writerow({k: round(v, 8) if isinstance(v, float) else v for k,v in row.items()})


def rebuild(book, beam):
    assert hashlib.sha256(book.read_bytes()).hexdigest() == (
        'f92bc34e34a0572fa8a1519ca75cdf12daa4cccfd4223ac8556d514ded6bc942')
    with zipfile.ZipFile(book) as z:
        def cols(i, keys):
            d = defaultdict(list)
            root = ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml'))
            for cell in root.findall('.//{*}c'):
                col = re.sub('[0-9]', '', cell.attrib['r'])
                value = cell.find('{*}v')
                if value is not None and cell.get('t') != 's':
                    d[col].append(float(value.text))
            return [d[k] for k in keys]

        # Wang et al. Fig. 6a,b and Supplementary Fig. 15a,b
        cases = [(20,'AB','ABCEF',320,80,56,3750,5.11),
                 (35,'AB','ABCEF',200,200,40,6000,2.89),
                 (35,'GH','JKLNO',420,80,57,3000,7.24)]
        rows = []
        for sheet, loading, heating, res, sil, rh, ghsv, mass in cases:
            a, v = cols(sheet, loading)
            t, flux, temp, u, q = cols(sheet+1, heating)
            end = a[v.index(q[-1])]
            ads, des, reload = end-u[-1], u[-1], a[-1]-end
            assert q[-1] < min(q[0], v[-1]) and abs(t[-1]-des) <= 2
            refill = min(1, (v[-1]-q[-1])/(q[0]-q[-1]))
            points = [(0., flux[0])] + list(zip(t, flux))
            if t[-1] < des:
                points.append((des, flux[-1]))
            dose = 0.
            for (x, f), (y, g) in zip(points, points[1:]):
                if x >= des:
                    break
                d = min(y, des) - x
                dose += (f + (g-f)*d/(y-x)/2)*d/60  # Wh/m²
            price = .02*res + .0015*sil
            row = dict(resin_ml=res, silica_ml=sil, RH=rh, ghsv=ghsv, first_min=ads,
                       sun_min=des, refill_min=reload, released_g=mass,
                       supported_g=mass*refill, dose_Wh_m2=dose,
                       mean_W_m2=dose*60/des, incident_GJ_t=dose*A*3.6/mass)
            # Test EVERY release cutoff. No time allowed for charging before t=0.
            for key, budget in [('5',5), ('19',19), ('net19',B)]:
                margin, cut = max(
                    (H*60*UP*YEARS*budget*mass*(q[0]-v_i)/(q[0]-q[-1])/1e6/price-t_i, t_i)
                    for t_i, v_i in zip(u, q) if v_i < q[0])
                row['max_reload_min_'+key] = margin
                row['cut_min_'+key] = cut
            rows.append(row)
    write('cycles.csv', rows)
    j = json.loads(beam.read_text())
    assert j['header']['time_standard'] == 'UTC'
    dni = j['properties']['parameter']['ALLSKY_SFC_SW_DNI']
    start = datetime(2024, 1, 1)
    write('dni.csv', [dict(UTC_hour=h, Wh_m2=dni[(start+timedelta(hours=h)).strftime('%Y%m%d%H')])
                      for h in range(H)])


def read(name):
    with (HERE/name).open() as f:
        return list(csv.DictReader(f))


def schedule(r, records, light, close):
    """Greedy disjoint intervals ending earliest. Adsorption immediately precedes release."""
    load = max(r['first_min'], r['refill_min'])/60
    rate = (r['resin_ml'] + r['silica_ml']) * 1e-6 * r['ghsv']
    finish = n = 0
    for h, sun in enumerate(light):
        start = h-load
        if start < finish or sun < r['mean_W_m2']:
            continue
        co2 = temp = humid = 0.
        for j in range(math.floor(start), h):
            length = min(1., j+1-start)
            t, rh, p = records[j]
            vap = rh/100 * 611.2*math.exp(17.62*t/(243.12+t))
            co2 += length * rate * 420e-6 * (p*1000-vap) * 44.0095/(8.314462618*(t+273.15))
            temp += length*t
            humid += length*rh
        if co2 < r['supported_g']:
            continue
        if close and (abs(temp/load-27)>7 or abs(humid/load-r['RH'])>10):
            continue
        finish = h + r['sun_min']/60
        n += 1
    return n


def evaluate():
    data = [d for d in read('../climate/year.csv') if d['site']=='daejeon']
    direct = read('dni.csv')
    for x in (data, direct):
        assert [int(d['UTC_hour']) for d in x] == list(range(H))
    weather = [[float(d[k]) for k in ('T_C','RH_pct','pressure_kPa')] for d in data]
    dni = [float(d['Wh_m2']) for d in direct]
    ghi = [float(d['GHI_Wh_m2']) for d in data]
    print('Daejeon 2024 kWh/m², direct normal and horizontal', sum(dni)/1000, sum(ghi)/1000)
    rows = []
    for vals in read('cycles.csv'):
        r = {k:float(v) for k,v in vals.items()}
        res, sil = int(r['resin_ml']), int(r['silica_ml'])
        price = .02*res + .0015*sil
        t = max(r['first_min'],r['refill_min']) + r['sun_min']
        schedules = {'continuous':math.floor(H*60/t),
                     'DNI':schedule(r,weather,dni,False),
                     'DNI_near':schedule(r,weather,dni,True),
                     'GHI_proxy':schedule(r,weather,ghi,False)}
        for key,n in schedules.items():
            annual = n*UP*r['supported_g']/1e6  # t per bed per year
            y = annual/A
            silica = .0015*sil/YEARS/annual
            gas = (res+sil)*1e-6*r['ghsv']*(t-r['sun_min'])/60
            pa_per_dollar = 3.6e6*.70*r['supported_g']/1e6/(gas*.03)
            rows.append(dict(resin_ml=res,mode=key,slots=n,kg_m2_y=1000*y,
                             km2_land_Mt_y_at_half_cover=2/y,
                             cap5_USD_m2=5*y/CRF,cap19_USD_m2=19*y/CRF,
                             cap19_after_power_USD_m2=B*y/CRF,
                             media_USD_t=price/YEARS/annual,
                             silica_USD_t=silica,
                             resin_limit_after_silica_power19_USD_m3=(B-silica)*annual*YEARS/(res*1e-6),
                             max_Pa_at5_after_COMP=pa_per_dollar*(5-COMP),
                             max_Pa_at19_after_COMP_silica=pa_per_dollar*(19-COMP-silica),
                             slots_for_silica19=math.ceil(.0015*sil*1e6/(YEARS*UP*r['supported_g']*B)),
                             sunlight_used_kWh_m2=n*UP*r['dose_Wh_m2']/1000))
    write('limits.csv', rows)


if __name__=='__main__':
    if len(sys.argv) == 3:
        rebuild(Path(sys.argv[1]), Path(sys.argv[2]))
    evaluate()
