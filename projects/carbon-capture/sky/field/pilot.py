"""Recover integrated pilot measurements from the linked supplement's vector plots."""
from bisect import bisect_right
import csv
import hashlib
import re
import sys
from zipfile import ZipFile
import zlib

# Table S3 and selected S5 row. Duration, initial wet interval (minutes),
# captured, released (g/kg resin), fan SEC (kWh/kg released).
CASES = [(248.7, 47.0, 18.7, 18.8, 4.4), (257.7, 48.8, 17.8, 18.1, 4.4),
         (262.7, 51.8, 19.1, 17.9, 4.4), (252.7, 51.3, 18.5, 18.2, 4.4),
         (262.7, 53.8, 18.4, 17.8, 4.4), (153.8, 36.7, 20.9, 22.3, 2.5)]
# Points at two labelled ordinate ticks per panel. Temperature (C), flow
# (m3/h), CO2 (ppm), pressure drop (Pa). The first three have in/out lines.
SCALE = {5: [(298.424025,20,374.685707,30), (36.711875,0,106.080483,40),
             (178.413619,500,237.378837,2000), (34.342960,800,104.881363,950)],
         8: [(301.635649,20,363.220554,40), (36.711875,0,118.340497,60),
             (164.990125,0,228.285192,2000), (36.588264,0,118.995858,1500)]}


def paths(doc, fig):
    data = doc.read(f"word/media/image{fig}.emf").split(b"%PDF-", 1)[1]
    stream = zlib.decompress(data.split(b"stream\n", 1)[1])
    lines = re.findall(rb"(?:[\d.]+ [\d.]+ [ml]\n){8,}", stream)
    assert len(lines) == 11 * {5:5, 7:9, 8:5, 9:3}[fig]
    return [[(float(x), float(y)) for x, y, _ in
             (s.split() for s in line.splitlines())] for line in lines]


def chart(line, scale, duration):
    y0, v0, y1, v1 = scale
    line = sorted(line, key=lambda point: point[0])
    start, end = line[0][0], line[-1][0]
    t = [(x-start)/(end-start)*duration for x, _ in line]
    v = [v0 + (y-y0)*(v1-v0)/(y1-y0) for _, y in line]

    def interp(u):
        k = bisect_right(t, u)
        return v[k-1] + (v[k]-v[k-1])*(u-t[k-1])/(t[k]-t[k-1])
    return t, v, interp


def evaluate(lines, fig, i, case, trace=None):
    length, wet, cap, rel, fan = case
    series = [chart(lines[j], SCALE[fig][axis], length)
              for axis, base in enumerate([0, 20, 40, 50])
              for j in ([base+2*i, base+2*i+1] if base < 50 else [base+i])]
    stops = {wet, length}
    if trace:
        stops.update(range(5, int(length), 5))
        start = inlet = nout = outlet = delta = work = 0
    times = sorted(stops.union(*(s[0] for s in series)))
    release = capture = fixed = swept = power = co2 = total = 0
    for a, b in zip(times, times[1:]):
        mid = (a+b)/2
        ti, to, qi, qo, ci, co, dp = [s[2](mid) for s in series]
        dt = (b-a)/60
        ni = qi*dt*101325/8.31446/(ti+273.15)
        no = qo*dt*101325/8.31446/(to+273.15)
        net_g = (no*co - ni*ci)*44.01e-6
        power += dp*qi*dt/3600  # Wh imparted to gas
        if trace:
            inlet += ni
            nout += no
            outlet += no*co
            delta += net_g
            work += dp*qi*dt/3600
            if b in stops:
                trace.writerow([round(x, 4) for x in (start, b, inlet, outlet/nout, delta, work)])
                start, inlet, nout, outlet, delta, work = b, 0, 0, 0, 0, 0
        total += ni
        co2 += ni*ci
        if mid < wet:
            release += net_g
            fixed += ni*(co-ci)*44.01e-6
            swept += ni
        else:
            capture -= net_g
    peak = max(series[5][1])
    # A 100 kPa sweep with dry 420 ppm CO2. Hold the net release fixed.
    allowed = release/44.01*(1-0.05)/(0.05-0.00042)
    label = f"S5-C{i+1}" if fig == 5 else "S8-0.44"
    return [label, length, wet, cap, rel, fan] + [round(x, 3) for x in (
        co2/total, peak, release, fixed, capture, swept, swept/allowed,
        power, power/release, release/rel)]


def main(path):
    with open(path, 'rb') as fp:
        assert hashlib.sha256(fp.read()).hexdigest() == (
            'd044a5ab20395f377e7f58c4ef8b0e29e1ca218bc311ee7ea422fdf66a730373')
    with ZipFile(path) as doc:
        f5, f8 = paths(doc, 5), paths(doc, 8)
        # Every plotted outlet in the four groups, including repeated settings.
        for fig, lines, scale in [
            (5, f5, SCALE[5][2]), (7, paths(doc, 7), (198.971617,1000,233.428166,2000)),
            (8, f8, SCALE[8][2]), (9, paths(doc, 9), (199.294463,1000,234.118635,2000))]:
            n = len(lines)//11
            peaks = [max(chart(line, scale, 1)[1]) for line in lines[8*n+1:10*n:2]]
            print(f"S{fig} peaks, ppm", *(round(v) for v in peaks), file=sys.stderr)
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow("run,min,wet_min,reported_ads_g_kg,reported_des_g_kg,fan_group_kWh_kg,"
                 "in_ppm,out_peak_ppm,wet_net_g,equal_flow_g,rest_net_captured_g,"
                 "wet_in_mol,sweep_ratio,gas_Wh,gas_kWh_kg,implied_kg".split(","))
    for i, case in enumerate(CASES[:5]):
        out.writerow(evaluate(f5, 5, i, case))
    with open("spray.csv", "w", newline="") as fp:
        trace = csv.writer(fp, lineterminator="\n")
        trace.writerow(["start_min","end_min","in_mol","out_ppm","net_g_released","gas_Wh"])
        out.writerow(evaluate(f8, 8, 2, CASES[-1], trace))


if __name__ == '__main__':
    main(sys.argv[1])
