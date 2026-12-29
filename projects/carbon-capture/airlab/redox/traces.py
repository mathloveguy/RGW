"""Read only the N5-dGA public source workbook and reduce the selected traces.
Run python3 traces.py path/to/41467_2026_75916_MOESM3_ESM.xlsx
"""
import csv
import hashlib
import sys
from math import exp, log
from pathlib import Path
from statistics import mean, stdev
from xml.etree.ElementTree import fromstring
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
DIGEST = 'f56471dc302b02c9cb10da3bdb25bf4867bc78bb453826a775a2d9163679170e'
XC = 400e-6
XW = 0.8 * 3169.929339 / 101325
MASS = .065  # g
VM = 22.414  # L/mol STP

def save(name, rows):
    rows = list(rows)
    with (HERE / name).open('w', newline='', encoding='utf8') as out:
        w = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({k: format(v, '.11g') if isinstance(v, float) else v for k, v in r.items()})

def sheet(file, n):
    strings = [''.join(s.text or '' for s in node.findall('.//{*}t'))
               for node in fromstring(file.read('xl/sharedStrings.xml')).findall('{*}si')]
    nodes = fromstring(file.read('xl/worksheets/sheet%d.xml' % n))
    data = {}
    for cell in nodes.findall('.//{*}c'):
        a = cell.get('r')
        value = cell.findtext('{*}v')
        if not value:
            continue
        data[a] = strings[int(value)] if cell.get('t') == 's' else float(value)
    return data

def xy(c, x, y, n):
    points = [(float(c[x+str(i)]), float(c[y+str(i)])) for i in range(4, n+4)]
    assert all(a[0] < b[0] for a, b in zip(points, points[1:]))
    return points

def clip(points, threshold):
    for i, ((t0, y0), (t1, y1)) in enumerate(zip(points, points[1:])):
        if (y0 < threshold <= y1) or (y0 > threshold >= y1):
            t = t0 + (t1-t0)*(threshold-y0)/(y1-y0)
            return points[:i+1]+[(t,threshold)]
    raise ValueError('No crossing')

def at(points, time):
    for (t0, y0), (t1, y1) in zip(points, points[1:]):
        if t0 <= time <= t1:
            return y0 + (time-t0)*(y1-y0)/(t1-t0)
    raise ValueError('outside the trace')

def reduce(series):
    for name, curve, inlet, species in series:
        uptake = name.startswith('up')
        for limit in ['95pct','end'] if uptake else ['end']:
            d = clip(curve,.95) if limit == '95pct' else curve
            A = low = high = 0
            for (t0, y0), (t1, y1) in zip(d, d[1:]):
                z0, z1 = (1-y0, 1-y1) if uptake else (y0,y1)
                A += (z0+z1)*(t1-t0)/2
                low += min(z0,z1)*(t1-t0)
                high += max(z0,z1)*(t1-t0)
            factor = inlet*species/VM  # mL/min, x, L/mol gives mmol/min
            yield dict(case=name, stop=limit, count=len(d), min_per_g=d[-1][0],
                       elapsed_min=d[-1][0]*MASS, area_min_per_g=A,
                       conditional_mol_kg=factor*A,
                       rectangle_low_mol_kg=factor*low, rectangle_high_mol_kg=factor*high,
                       x_max=max(y for t,y in curve)*species)

def peaks(c):
    # Compare Fig 3C time-matched peak ratios to a thermal shift only.
    # The workbook contains one ESA temperature trace. Pairing it to both
    # ESA conditions is a diagnostic assumption, not proof of synchronization.
    for col,therm in [('P','T'),('Q','U'),('R','T')]:
        tm,ratio=max(xy(c,'O',col,22),key=lambda xy:xy[1])
        hot=at(xy(c,'S',therm,1950),tm)
        scale=.008314462618/(1/298.15-1/(273.15+hot))
        lift=exp(60.7/scale)
        yield dict(basis=c[col+'2'],time_min_g=tm,temperature_proxy_C=hot,
                   peak_C_C0=ratio,peak_Pa_if_1atm=101325*XC*ratio,
                   uniform_shift_60_7=lift,extra_shift_required=ratio/lift,
                   required_uniform_H_kJ_mol=scale*log(ratio))

def summarize(c, four, five, wet, water, n2):
    # Treat the plotted concentrations as wet mole fractions on a common clock
    # for this check only. A positive excess requires a different interpretation.
    tmax = min(d[-1][0] for d in (wet,water,n2))
    knots = sorted({t for d in (wet,water,n2) for t,_ in d if t <= tmax})
    def closure(t):
        return XC*at(wet,t)+XW*at(water,t)+(1-XC-XW)*at(n2,t)
    time = max(knots,key=closure)
    ads = xy(c,'Y','AA',60)
    # Fig. 3D. The last plateau point precedes the first decrease.
    idx = max(range(len(ads)),key=lambda i:(ads[i][1],ads[i][0]))
    peak = ads[idx][1]
    t95 = clip(ads[idx:],.05*peak)[-1][0] - ads[idx][0]
    def output(key, value, unit):
        return dict(item=key, value=value, unit=unit)
    for label, values in [('dry',[c['H'+str(i)] for i in range(4,7)]),
                          ('wet',[c['H'+str(i)] for i in range(7,10)])]:
        yield output('Fig3A_'+label+'_mean',mean(values),'mol/kg')
        yield output('Fig3A_'+label+'_sample_sd',stdev(values),'mol/kg')
    for label, val, unit in [
        ('Fig3A_F_peak_wet_sum',closure(time),'fraction'),
        ('time_at_sum_peak',time,'min/g'),
        ('Fig3D_uptake_t50',clip(ads[:idx+1],.5*peak)[-1][0]*MASS,'min'),
        ('Fig3D_release_t95',t95*MASS,'min'),
        ('Fig3D_release_t95_per_g',t95,'min/g'),
        ('Fig4A_sum_duties_0.6A',sum(four[k+'5'] for k in 'BCDEFG'),'GJ/t'),
        ('Fig4A_loss_adjusted_0.6A',four['H5'],'GJ/t'),
        ('Fig4A_loss_adjusted_error_0.6A',four['I5'],'GJ/t')]:
        yield output(label,val,unit)
    for i in range(4,144):
        if four['AJ'+str(i)] in [1,10,100,500]:
            yield output('Fig4C_cycle_%d' % four['AJ'+str(i)],four['AK'+str(i)],'mol/kg')
    for i in ('5','7'):
        label = five['P'+i]
        for col in ['Q','R','S','T']:
            yield output('Fig5D_'+label+'_'+five[col+'2'].strip(),five[col+i],'USD2022/t_net')
        yield output('Fig5D_'+label+'_total',sum(five[col+i] for col in 'QRST'),'USD2022/t_net')

if __name__ == '__main__':
    f = Path(sys.argv[1])
    if hashlib.sha256(f.read_bytes()).hexdigest()!=DIGEST:
        raise ValueError('Unexpected source file. Check the workbook layout before computing.')
    with ZipFile(f) as z:
        a,b,d = [sheet(z,i) for i in (2,3,4)]
    dry = xy(a,'A','B',16)
    wet = xy(a,'AK','AL',16)
    water = xy(a,'AM','AN',151)
    n2 = xy(a,'D','F',42)
    assert wet == xy(a,'A','C',16)
    cases = [('up_dry_C',dry,1000,XC),('up_wet_C',wet,1000,XC),
             ('up_water',water,1000,XW),('up_nitrogen_check',n2,1000,1-XC-XW),
             ('release_C',xy(a,'AR','AS',22),10,XC),
             ('release_water',xy(a,'AT','AU',113),10,XW)]
    save('integrals.csv',reduce(cases))
    save('checks.csv',summarize(a,b,d,wet,water,n2))
    save('peaks.csv',peaks(a))
