"""Extract the two 2024 NOAA LCDv2 station years used by contact.py."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from hashlib import sha256
from io import StringIO
from pathlib import Path
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
INPUTS = {
    'PHX': ('USW00023183', 'cfd589dc15a1e1f144aaca4322fad345127f103c86ebb4bcadd4b632877f7455'),
    'APN': ('USW00094849', 'f78dcd8afe8a66103e6c2accae48013226b365a6d0fdc5ee966f4d3aaeb321b9'),
}
URL = 'https://www.ncei.noaa.gov/oa/local-climatological-data/v2/access/2024/'
FIELDS = ['DryBulbTemperature', 'DewPointTemperature', 'WetBulbTemperature',
          'StationPressure', 'RelativeHumidity', 'WindSpeed']


def source(station, local):
    ident, digest = INPUTS[station]
    if local:
        body = (local / ('sky_hourly_'+station.lower()+'.csv')).read_bytes()
    else:
        with urlopen(f'{URL}LCD_{ident}_2024.csv', timeout=120) as f:
            body = f.read()
    if sha256(body).hexdigest() != digest:
        raise ValueError(f'Check updated release for {ident}')
    return csv.DictReader(StringIO(body.decode('utf-8-sig')))


def rows(station, local):
    valid = defaultdict(set)
    for row in source(station, local):
        if row['REPORT_TYPE'] != 'FM-15':
            continue
        t = datetime.fromisoformat(row['DATE'])
        assert row['STATION'] == INPUTS[station][0] and t.year == 2024 and not t.tzinfo
        hour = int((t-datetime(2024, 1, 1)).total_seconds()//3600)
        bucket = valid[hour]
        direction = row['HourlyWindDirection']
        try:
            vals = tuple(float(row['Hourly'+k]) for k in FIELDS)
            azimuth = -1 if direction == 'VRB' else int(direction)
        except ValueError:
            continue
        dry, dew, wet, p, rh, speed = vals
        if not (-45 <= dew <= wet <= dry <= 60 and 800 < p < 1100 and 0 <= rh <= 100
                and 0 <= speed < 100 and -1 <= azimuth <= 360):
            raise ValueError((t, vals, direction))
        bucket.add((*vals, azimuth))
    counts = Counter(len(records) for records in valid.values())
    print(station, 'absent', 8784-len(valid), 'unusable', counts[0],
          'conflicting', len(valid)-counts[0]-counts[1], 'retained', counts[1])
    for hour, records in sorted(valid.items()):
        if len(records) == 1:
            yield (station, hour, *next(iter(records)))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--raw', type=Path, help='Folder with sky_hourly_{phx,apn}.csv')
    args = cli.parse_args()
    records = [r for station in INPUTS for r in rows(station, args.raw)]
    with (HERE/'hours.csv').open('w', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(['station','hour','dry_C','dew_C','wet_C','hPa','RH_pct','m_s','wind_from_deg'])
        out.writerows(records)
