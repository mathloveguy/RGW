"""Generate demonstration data with a simultaneous shift in both sites."""
from pathlib import Path
import csv
from validate import INPUT


def write(demo, deceptive=False):
    with Path('blank.csv').open(newline='') as f:
        rows = list(csv.DictReader(f))
    with Path(demo).open('w', newline='') as f:
        out = csv.DictWriter(f, INPUT, lineterminator='\n')
        out.writeheader()
        for row in rows:
            test = row['site'].startswith('A')
            after = row['window'] == 'after'
            i = int(row['pair'][1:])
            gain = 63 + i * 2
            sold = 4 * gain
            collected = 210 + 3*i + 2*test + 12*after + gain*(test and after)
            emitted = 130 + 2*i + test - 12*after - (gain - 18)*(test and after)
            if deceptive and i == 3 and test and after:
                emitted = 130 + 2*i + test - 12 + 3
            power = 700 + i * 12 + 5*test + 48*after + sold*(test and after)
            rates = [collected, emitted, power, power * .035]
            row['review'] = 'OK'
            for col, v in zip(INPUT[6:], rates):
                row[col] = round(v * int(row['hours']), 2)
            out.writerow(row)


if __name__ == '__main__':
    write('synthetic.csv')
    write('synthetic_hold.csv', True)
