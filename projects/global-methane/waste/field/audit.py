"""Offline recheck of two US landfill reports. See README.md for sources."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from statistics import mean, median
import subprocess
import sys
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZipFile


def checked(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Review source version before using {path}")
    return path


def graph(folder):
    pdf = checked(folder / 'trial.pdf', 'f25212fe2ddf9b0a0b1de2548d14fc932034c328a6660fe49e7f29f54a7a53ac')
    with TemporaryDirectory() as temp:
        prefix = str(Path(temp) / 'raw')
        subprocess.run(['pdfimages', '-f', '8', '-l', '8', str(pdf), prefix], check=True)
        signature, size, scale, pixels = Path(prefix+'-000.ppm').read_bytes().split(b'\n', 3)
    assert (signature, size, scale) == (b'P6', b'1574 1246', b'255')
    changes = []
    # Approximate column centers read from Figure 2. Prior calendar year
    # changes color from gray to blue at the start of January.
    xs = (674,702,729,757,785,812,840,868,896,923,951,979,1006,1034,1062,1089,1117,1145,1172,1200)
    for x in xs:
        post, old = [], []
        for y in range(100, 710):
            k = 3*(1574*y + x)
            r, g, b = pixels[k:k+3]
            # Exclude colored labels above and below the traces.
            if (y < 350 if x < 730 else y >= 143) and g-r > 35 and g-b > 35 and g < 205:
                post.append(y)
            if x < 979 and 155 < r < 220 and 135 < g < 210 and 135 < b < 205 and -5 <= r-g < 26 and -7 <= r-b < 32:
                old.append(y)
            if x >= 979 and 485 <= y < 650 and b-r > 45 and b-g > 14 and b < 240:
                old.append(y)
        assert post and old and max(post)-min(post)<30 and max(old)-min(old)<30
        changes.append((median(old)-median(post))*1000/(854-190))
    for name, data in [('Oct-Jan', changes[:16]), ('Feb', changes[16:]), ('All', changes)]:
        increment = mean(data)
        print(name, 'MMBtu/d, annual margin USD, floor USD/MMBtu, max USD/well-year',
              round(increment, 1), round(increment*365*.70*3-300000),
              round(300000/(increment*365*.70), 3), round(increment*365*.70*3/50))


def rows(path, book, col):
    ns = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
    with ZipFile(path) as archive, ZipFile(BytesIO(archive.read(book))) as xlsx:
        strings = [''.join(t.itertext()).strip() for t in ET.fromstring(xlsx.read('xl/sharedStrings.xml'))]
        with xlsx.open('xl/worksheets/sheet1.xml') as sheet:
            for _, row in ET.iterparse(sheet):
                if row.tag != ns+'row':
                    continue
                record = {}
                for cell in row:
                    key = cell.get('r').rstrip('0123456789')
                    val = cell.findtext(ns+'v')
                    if val is not None:
                        record[key] = strings[int(val)] if cell.get('t') == 's' else val
                if record.get(col) in ('57133','58320'):
                    yield record
                row.clear()


def plants(folder):
    generators = checked(folder / 'eia8602025.zip', '2b27929d26cc1da9ad6a530da1cac6718cd8496098ee560c4d47cfffd96d08ba')
    reports = checked(folder / 'f923_2025.zip', '1bff7092a86f6678c069c986829da5a23104048fc1aafb65b0776e3c904284de')
    fleet = list(rows(generators, '3_1_Generator_Y2025.xlsx', 'C'))
    energy = list(rows(reports, 'EIA923_Schedules_2_3_4_5_M_12_2025_Final.xlsx', 'A'))
    assert len(fleet)==3 and len(energy)==2 and len({r['A'] for r in energy})==2
    headroom = gas = 0
    for r in energy:
        assert r['O']=='LFG' and r['N']=='IC' and r['CS']=='2025'
        units = [u for u in fleet if u['C']==r['A']]
        assert all(u['X']=='OP' and u['AH']=='LFG' and u['R']==u['S'] for u in units)
        mw = sum(float(u['R']) for u in units)
        used, mwh = float(r['CQ']), float(r['CR'])
        spare = max(0, mw*8760-mwh)
        print(r['D'], 'MW, MMBtu, MWh, spare MWh', mw, used, mwh, round(spare))
        headroom += spare
        gas += spare*used/mwh
    print('Spare MWh, MMBtu, share of 211,000', round(headroom), round(gas), round(gas/211000, 4))


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    graph(folder)
    plants(folder)
