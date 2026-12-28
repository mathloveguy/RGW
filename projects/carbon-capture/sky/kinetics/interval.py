"""Read off a few Bos et al. (2019) plot boundaries and compare coupon diagnostics."""
import csv
import math
from pathlib import Path

# PDF vertical coordinates (pt) of the stack top and three successively lower edges.
# Fig. 4, right 400 ppm group, 200 mbar. Fig. 6, 400 ppm at 68 and 69% RH.
# A bar edge is the remaining loading at t, NOT the height of one colored layer.
bars = [
    (4,  0, 'CO2', 598.41, 625.33, 631.67, 646.96),
    (6, 68, 'CO2', 210.62, 219.39, 222.17, 223.47),
    (6, 69, 'CO2', 212.27, 222.52, 225.55, 226.86),
    (6, 68, 'H2O', 154.77, 188.30, 200.46, 217.65),
    (6, 69, 'H2O', 133.06, 194.81, 205.58, 207.75),
]
print('Fig RH gas   q0    q600   q900   qend   600-900 lower / conditional upper (1/s)')
for fig,rh,gas,*y in bars:
    zero, top, scale = (678.66,525.11,2.) if fig==4 else (243.88,104.31,5.)
    q,a,b,r = [(zero-j)*scale/(zero-top) for j in y]
    print(fig,rh,gas, *(f'{x:.3f}' for x in (q,a,b,r)),
          f'{math.log(a/b)/300:.6f} {math.log((a-r)/(b-r))/300:.6f}')

# Fig. 13, 0 steam, plotted q at 0, 320, 500 s and end (mol/kg). Approximate.
q0, q320, q500, end = 1.193, 1.193, .949, .730
print('Fig 13 fractions at 180 s after nominal onset',
      round((q320-q500)/q0,4),round((q320-q500)/(q0-end),4))
print('50% apparent rate per s', round(math.log(2)/180,6))

base = Path(__file__).resolve().parent.parent / 'thermal'
with (base/'closure.csv').open() as f:
    purge = {r['id']:float(r['loss']) for r in csv.DictReader(f)}
for run in ('315','318'):
    with (base/f'time{run}.csv').open() as f:
        rows = [r for r in csv.DictReader(f) if r['phase']=='1']
    t0 = float(rows[-1]['time_s'])-900
    take = float(rows[-1]['C_released'])+purge[run]  # near-periodic proxy
    start = next(r for r in rows if float(r['time_s'])-t0==180)
    cross = next(float(r['time_s'])-t0 for r in rows if float(r['C_released'])>=.5*take)
    c = float(start['C_released'])
    water_mg = float(start['W_released'])*.010*18.01528*1000
    margin_mg = (.5*take-c)*.010*44.0095*1000
    print(f'{run}: 180s fraction {c/take:.5f}, apparent per s {-math.log1p(-c/take)/180:.6f}, '
          f'crossing s {cross:.1f}, CO2 deficit mg {margin_mg:.3f}, water mg {water_mg:.3f}, '
          f'ratio {abs(margin_mg/water_mg):.4%}')
