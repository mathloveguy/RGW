"""Re-read mixed CO2/H2O swing in Milner et al. (2017), Fig. 8 and Fig. S36.

Optional check using RGB PPM images from public PDFs. See ENDURANCE.md.
Read each source at native resolution. Treat the two figures as the same experiment.
"""
import statistics as st
from pathlib import Path
import sys


def read(filename, w, h):
    with Path(filename).open('rb') as f:
        assert f.readline().strip() == b'P6'
        assert f.readline().split() == [str(w).encode(), str(h).encode()]
        assert f.readline().strip() == b'255'
        pixels = f.read()
        assert len(pixels) == w*h*3

    def value(x,y,channel):
        p = 3*(w*y+x)
        return (255 if channel == 0 else pixels[p+channel]) - pixels[p]
    return value


def center(column, lower, upper, threshold, channel, value):
    marks = [(y,value(column,y,channel)) for y in range(lower,upper)]
    good = [(y,v) for y,v in marks if v>threshold]
    return sum(y*v for y,v in good)/sum(v for y,v in good)


def manuscript(value, n, threshold):
    # Blue open circles, right axis 16..4. Black circles, left axis 20..4.
    x = round(188.5 + (n-800)*1119/200)
    def stroke(lower, upper, channel=0):
        return st.median(center(j,lower,upper,threshold,channel,value) for j in range(x-43,x+44))
    blue = 16 - (stroke(440,513,2)-29)/75
    delta = (stroke(718,771)-stroke(146,206))/56.25
    return blue, delta


def supplement(value, n, threshold):
    # Green stroke, median upper/lower envelope where the image reaches each range.
    x = round(337.5 + (n-800)*643/200)
    tops, bottoms = [], []
    for j in range(x-26,x+27):
        a = [y for y in range(102,130) if value(j,y,1)>threshold]
        b = [y for y in range(426,470) if value(j,y,1)>threshold]
        if a:
            tops.append(min(a))
        if b:
            bottoms.append(max(b))
    return (st.median(bottoms)-st.median(tops))*15/517


def compare(values):
    first = st.mean(values[:2])
    last = st.mean(values[-2:])
    return first, last, first-last


if __name__ == '__main__':
    f8 = read(sys.argv[1],1500,1091)
    s36 = read(sys.argv[2],1280,633)
    print('trace,threshold,early_g_per_100g,late_g_per_100g,drop_g_per_100g')
    for threshold in (15,30,45,60):
        ns = range(810,1000,20)
        blue, delta = zip(*(manuscript(f8,n,threshold) for n in ns))
        raw = [supplement(s36,n,threshold) for n in ns]
        for name, row in [('Fig8_blue',blue), ('Fig8_difference',delta), ('S36',raw)]:
            early,late,drop = compare(row)
            print(f'{name},{threshold},{early:.4f},{late:.4f},{drop:.4f}')
