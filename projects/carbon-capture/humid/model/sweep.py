"""Reproduce the search and conditional stress tests, one CPU, standard library."""
import csv
from itertools import product
from paths import HERE
import sys
from cycle import Bed, Release, run, replace

DETAIL = "seconds capture q water drain z peak average cooled residual retained pc pw error".split()
KEYS = "case bar temp void tau ua cells dt status".split()


def cases():
    pressures = {140: (5, 7, 9, 11, 13, 15, 17, 19, 21, 23),
                 135: (3, 5, 7, 9, 11, 13, 15, 17, 19),
                 145: (7, 9, 11, 13, 15, 17, 19, 21, 23, 25, 27)}
    for t, seq in pressures.items():
        for tau, ua, p, v in product((10, 5, 20, 40), (2862, 11448, 45792), seq, (0., .425, 2.125)):
            yield 'kiln', Bed(tau=tau, ua=ua), Release(temp=t, bar=p, void=v)


def trial(tag, c, r):
    status, x = run(c, r, tol=2e-6 if tag == 'tight_root' else 2e-4)
    return [tag, r.bar, r.temp, r.void, c.tau, c.ua, c.cells, c.dt, status] + [
        f'{x[k]:.8f}' if x else '' for k in DETAIL]


def write(path, rows):
    with path.open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(KEYS + DETAIL)
        for i, (tag, c, r) in enumerate(rows, 1):
            out.writerow(trial(tag, c, r))
            f.flush()
            if i % 50 == 0:
                print(i, 'cases', flush=True)


if __name__ == '__main__':
    if sys.argv[1:] == ['--grid']:
        write(HERE/'grid.csv', cases())
    else:
        for v in (0, .425, 2.125):
            print(dict(zip(KEYS+DETAIL, trial('kiln', Bed(), Release(void=v)))))
