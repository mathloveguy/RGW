"""Electrochemical atmospheric CO2 screen. Optional first argument = Hou source XLSX."""
import hashlib
import math
import re
import sys
import zipfile
from pathlib import Path

R, F, M = 8.314462618, 96485.33, 44.0095  # J/mol/K, C/mol electrons, g/mol
RT = R * 293.15
P, X, REC, PUR = 101325, 420e-6, .745, .95
H, CRF, B, TAR = .9 * 8760, .075, 1.13, .03  # h/y, 1/y, $/t, $/kWh
J = 3.6 * M  # J/mol per kWh/t


def mix(x):
    return x * math.log(x) + (1 - x) * math.log1p(-x) if x else 0.


def work(x, inlet_mix=None):
    """Ideal binary, per mol feed. Allow full recovery of inlet mixing exergy."""
    captured = x * REC  # moles CO2 collected per mole of feed
    cut = captured / PUR
    y = (x - captured) / (1 - cut)
    inlet = mix(x) if inlet_mix is None else inlet_mix
    return RT * (cut * mix(PUR) + (1 - cut) * mix(y) - inlet) / captured / J


def source(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == (
        '1f164b548085634fd69d34f1540f3c13eae36033ca17a3d32af9c6f8dfb38ebb')
    with zipfile.ZipFile(path) as z:
        def cols(sheet, letters):
            xml = z.read(f'xl/worksheets/sheet{sheet}.xml')
            for letter in letters:
                raw = re.findall(rb'<c r="' + letter.encode() + rb'\d+"[^>]*><v>([^<]+)</v>', xml)
                yield list(map(float, raw[1:]))  # skip header
        t, v, hour, ppm = cols(12, 'ABDE')  # Fig 4b
        cycles, fe = cols(13, 'AD')         # Fig 4c
    assert len(t) == len(v) == 27553 and len(hour) == len(ppm) == 275047
    assert len(cycles) == len(fe) == 48 and sum(b < a for a, b in zip(hour, hour[1:])) == 1
    gas = sorted(zip(hour, ppm))
    w = {}
    for (a, x), (b, y) in zip(gas, gas[1:]):
        for c in (x, y):
            w[c] = w.get(c, 0.) + (b-a) / (2 * (gas[-1][0]-gas[0][0]))
    assert abs(sum(w.values()) - 1) < 1e-10
    mean = sum(x * dt for x, dt in w.items()) * 1e-6
    inlet_mix = sum(mix(x * 1e-6) * dt for x, dt in w.items())
    need, cut = mean * REC, 0.
    for x in sorted(w, reverse=True):  # best possible valve at fixed carbon recovery
        amount = w[x] * x * 1e-6
        if amount >= need:
            cut += need / (x * 1e-6)
            break
        cut += w[x]
        need -= amount
    print(f'Fig 4b h {gas[-1][0]:.5f}, 4c cycles {len(cycles)}, FE {sum(fe)/len(fe):.4f}%')
    print(f'ppm min {min(ppm):.0f}, max {max(ppm):.0f}, mean {mean*1e6:.4f}')
    print(f'Gate >= {x:.0f} ppm incl fractional tie, volume {cut:.6f}, ppm {mean*REC/cut*1e6:.3f}')
    print(f'Mixed / time-resolved reversible kWh/t {work(mean):.4f} / {work(mean, inlet_mix):.4f}')
    for shift in (-10, 0, 10):  # inferred pulse clock offset in seconds
        dt, area = [0., 0.], [0., 0.]
        for a, b, u, z in zip(t, t[1:], v, v[1:]):
            s = ((a+b)*1800 - shift) % (95*60)
            if s < 900 or 3000 <= s < 3900:
                i = int(s >= 3000)
                dt[i] += b-a
                area[i] += (u+z)*(b-a)/2
        left, right = (a/b for a, b in zip(area, dt))
        print(f'Inferred pulse shift {shift:+d} s, V {left:.5f} / {right:.5f}, '
              f'gap {right-left:.5f}, kJ/mol at 0.796 {(right-left)*F/.796/1000:.3f}')


def area(eps, duty):
    """Two equal and opposite current pulses. Both incur I^2 R loss."""
    ra = 14.4 * 4e-4  # ohm m2
    k = eps * duty * H * 3600 * M / (F * 1e6)
    air = P * X * REC / RT * M * H / 1e6  # t/y per m3/h air
    q = .6  # 4 mL/min over 4 cm2 -> m3/h per m2
    a, b = TAR * 2 * F / (eps * J), CRF / k
    j = min(B/(2*a*ra), q*air/k)
    print(f'eps {eps:g}, duty {duty:.6f}, ASR {ra*1e4:.3f} ohm cm2')
    print(f'  Current yield K {k:.8f}, air limit {q*air:.8f} t/m2/y, free-power $/m2 {B*q*air/CRF:.5f}')
    print(f'  At 2 A/m2 resistive $/t {2*a*ra:.5f}, best A/m2 {j:.5f}, '
          f'cap $/m2 {(B-a*ra*j)*j/b:.5f}, unlimited air $/m2 {B*B/(4*a*b*ra):.5f}')
    print(f'  $1/m2 limiting ASR {1e4*B*B/(4*a*b):.5f} ohm cm2, at A/m2 {2*b/B:.5f}, '
          f'air >= {2*CRF/B/air:.5f} m3/h/m2')


if __name__ == '__main__':
    for budget, rate in ((B, TAR), (1.24, .06)):
        print(f'{rate*1000:.0f} $/MWh, $/t {budget}, kWh/t {budget/rate:.4f}, '
              f'kJ/mol {budget*J/rate/1000:.4f}, mV eq {1000*budget*J/(rate*F):.4f}')
    for x in (400e-6, X):
        print(f'{x*1e6:.0f} ppm reversible kWh/t {work(x):.4f}, $/t {TAR*work(x):.4f}')
    for energy in (16.4, 65, 106.9):
        print(f'{energy:g} kJ/mol -> kWh/t {energy*1000/J:.3f}, $/t {TAR*energy*1000/J:.3f}')
    print(f'Neutral red apparent carbon ratio {880/(96*60*1000*.000410):.4f}, '
          f'including preload {880/(108*60*1000*.000410):.4f}')
    for t in (298.15, 273.15):
        feed = 4 * 95 * 400e-6 * P / (R*t)  # umol, all 95 min
        print(f'{t:.2f} K feed umol {feed:.4f}, max mg BPT at 3.3 mmol/g {feed/3.3:.4f}')
    area(.796, 15/95)
    area(.90, .45)
    if len(sys.argv) > 1:
        source(Path(sys.argv[1]))
