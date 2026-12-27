"""Emerald Park dual extraction records. Run with a directory of unmodified filings."""
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
import re
from statistics import median
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'triage'))
from extract import read


@dataclass(frozen=True)
class Level:
    key: str
    day: date
    page: int
    total: float
    height: float
    gallons: float | None
    status: str = ''
    screen_pct: float | None = None


def key(label):
    # Distinguish wells with different revision suffixes, including e.g. R vs R2.
    return re.sub(r'^(?:EPL)?(?:GEW|GW|GE)-?0*', '', label)


def pages(file, first, last):
    text = subprocess.check_output(['pdftotext', '-layout', '-f', str(first),
                                    '-l', str(last), str(file), '-']).decode()
    blocks = [p for p in text.split('\f') if p.strip()]
    assert len(blocks) == last - first + 1
    return enumerate(blocks, first)


def volumes(file):
    result = {}
    for _, page in pages(file, 126, 130):
        lines = [l.split() for l in page.splitlines() if l.strip()]
        assert lines[3][0] == '(2023)' and 'Volumes Pumped (gal)' in page
        for month, row in enumerate(lines[4:16], 1):
            assert len(row) == len(lines[3]) and row[0] == 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()[month-1]
            for label, cell in zip(lines[3][1:], row[1:]):
                idx = key(label), month
                assert idx not in result
                result[idx] = float(cell.replace(',', ''))
    assert len(result) == 57 * 12
    return result


def levels(file, year):
    first, last, expected = {2021:(242,260,599), 2022:(126,147,714), 2023:(114,125,691)}[year]
    vol = volumes(file) if year == 2023 else {}
    names = defaultdict(set)
    counts = Counter()
    monthly = defaultdict(list)
    flags = []
    for page, block in pages(file, first, last):
        assert 'Dual Extraction' in block
        for line in block.splitlines():
            if not re.match(r'^\s*(?:EPL)?(?:GEW|GW|GE)-?\d', line):
                continue
            counts['labels'] += 1
            fields = line.replace('(P)', '').split()
            code = key(fields[0])
            names[code].add(fields[0])
            if year < 2023:
                if len(fields) < 2 or not re.fullmatch(r'\d+/\d+/\d{4}-?', fields[1]):
                    counts['no_date'] += 1
                    continue
                day = datetime.strptime(fields[1].rstrip('-'), '%m/%d/%Y').date()
                note = line.lower()
                if re.search('abandon|unable to read|obstruct|no reading', note) or len(fields) < 8:
                    counts['unusable'] += 1
                    continue
                depth, total, height = map(float, fields[2:5])
                gallons = float(fields[6] if len(fields) == 8 or fields[8].isalpha() else fields[8])
                status = ''
                if 'pump not operable' in note:
                    status = 'pressure' if 'force main' in note else 'other_outage'
                    flags.append((code, day, status, gallons))
                elif 'pump stuck' in note or 'pump pulled' in note:
                    status = 'stuck_or_pulled'
                pct = None
            else:
                assert len(fields) == 17
                day = datetime.strptime(fields[4], '%m/%d/%Y').date()
                if fields[11] == '---':
                    counts['unusable'] += 1
                    continue
                total, depth, height = map(float, (fields[8], fields[10], fields[11]))
                pct = float(fields[14].rstrip('%'))
                assert abs(height * 100 / float(fields[13]) - pct) < 0.51
                gallons = vol.get((code, day.month))
                status = ''
            assert day.year == year
            if min(depth, height) < 0 or total <= 0 or abs(depth + height - total) > 0.11:
                counts['depth'] += 1
                continue
            monthly[code, day.month].append(Level(code, day, page, total, height, gallons, status, pct))
    assert counts['labels'] == expected and all(len(n) == 1 for n in names.values())
    panel = {k:r[0] for k, r in monthly.items() if len(r) == 1}
    counts['multiple'] = sum(len(r) for r in monthly.values() if len(r) > 1)
    counts['admitted'] = len(panel)
    assert counts['labels'] == sum(v for k, v in counts.items() if k != 'labels')
    counts['wells'] = len({l.key for l in panel.values()})
    return panel, counts, flags


def load(folder):
    gas = defaultdict(list)
    levels_by_year, flags = {}, []
    for year in (2021, 2022, 2023, 2024):
        file = folder / f'{year%100}.pdf'
        rows, _ = read(file)
        labels = defaultdict(set)
        for label, timestamp, flow, pct in rows:
            stamp = datetime.fromisoformat(timestamp)
            assert stamp.year == year
            labels[key(label)].add(label)
            gas[key(label)].append((stamp, float(flow)*float(pct)/100))
        assert all(len(v) == 1 for k,v in labels.items() if k and k[0].isdigit())
        if year == 2024:
            continue
        panel, qa, flagged = levels(file, year)
        assert all(len(labels[k]) == 1 for k, _ in panel)
        levels_by_year[year] = panel
        flags.extend(flagged)
        print(year, dict(qa), file=sys.stderr)
    for rows in gas.values():
        rows.sort()
    return levels_by_year, gas, flags


def endpoint(gas, level, side, mode):
    choices = []
    for stamp, q in gas[level.key]:
        distance = (stamp.date() - level.day).days
        if ((mode == 'outer' and 1 <= side*distance <= 35) or
                (mode == 'nearest' and abs(distance) <= 14)):
            choices.append((abs(distance), stamp, q))
    return min(choices)[1:] if choices else None


@dataclass(frozen=True)
class Pair:
    a: Level
    b: Level
    start: datetime
    end: datetime
    before: float
    after: float

    @property
    def dh(self):
        return round(self.b.height - self.a.height, 2)

    @property
    def dq(self):
        return round(self.after - self.before, 8)


def pairs(panel, gas, mode):
    counts = Counter()
    matched = []
    for (code, month), a in panel.items():
        b = panel.get((code, month + 1))
        if not b:
            continue
        counts['adjacent'] += 1
        if not 14 <= (b.day - a.day).days <= 46 or abs(a.total - b.total) > 1:
            continue
        counts['eligible'] += 1
        s = endpoint(gas, a, -1, mode)
        e = endpoint(gas, b, 1, mode)
        if s and e and s[0].date() < e[0].date():
            matched.append(Pair(a, b, s[0], e[0], s[1], e[1]))
    counts['paired'] = len(matched)
    return matched, counts


def peers(p, matches):
    # Stable liquid heights in the same two months, no flagged unavailability.
    eligible = [q for q in matches if q.a.key != p.a.key and abs(q.dh) < 5
                and q.start.date().replace(day=1) == p.start.date().replace(day=1)
                and q.end.date().replace(day=1) == p.end.date().replace(day=1)
                and not (q.a.status or q.b.status) and q.a.day.month == p.a.day.month]
    return sorted(eligible, key=lambda q:(abs(q.before-p.before), q.a.key))[:3]


def groups(p):
    if abs(p.dh)<5 and not p.a.status and not p.b.status:
        yield 'flat', 'stable'
    if p.a.status in ('pressure', 'other_outage') and not p.b.status and p.b.gallons > 0:
        yield 'unknown', p.a.status
    for cut in (10, 20):
        if abs(p.dh) >= cut:
            yield 'rise' if p.dh > 0 else 'fall', str(cut)
    if p.a.screen_pct is not None and (p.a.screen_pct >= 50) != (p.b.screen_pct >= 50):
        yield 'rise' if p.dh > 0 else 'fall', 'half_screen'


def audit(panels, flags):
    assert len(flags)==55 and all(d.year==2022 for _,d,_,_ in flags)
    print('2022 inoperable wells', len({k for k,_,_,_ in flags}), file=sys.stderr)
    for reason in ('pressure', 'other_outage'):
        rows = [(k,d,g) for k,d,status,g in flags if status == reason]
        print(reason, 'rows, wells, positive gallons, admitted, months',
              len(rows), len({k for k,_,_ in rows}), sum(g>0 for k,d,g in rows),
              sum((k,d.month) in panels[2022] for k,d,g in rows),
              sorted(Counter(d.month for k,d,g in rows).items()), file=sys.stderr)
    next_rows = [panels[2022].get((k,m+1)) for (k,m),l in panels[2022].items()
                 if l.status in ('pressure','other_outage')]
    print('next status', Counter(None if b is None else b.status for b in next_rows),
          file=sys.stderr)
    recent = panels[2023].values()
    high = [l for l in recent if l.screen_pct>=50]
    print('2023 missing volume, half submerged rows, wells',
          sum(l.gallons is None for l in recent), len(high), len({l.key for l in high}),
          file=sys.stderr)


def summary(panels, gas, out, local=None):
    if local:
        local.writerow(['timing','well','liquid_page_a','liquid_page_b','date_a','date_b',
                        'height_a_ft','height_b_ft','screen_a_pct','screen_b_pct','status_a','status_b',
                        'gallons_a','gallons_b','gas_start','gas_end','ch4_a_scfm','ch4_b_scfm',
                        'peer_codes','peer_net_change_scfm'])
    out.writerow(['timing','year','cut','water','paired','with_3_peers','wells','median_dh_ft',
                  'median_raw_dq_scfm','median_net_dq_scfm','raw_positive','net_positive',
                  'both_positive','both_negative','fall_both_positive','end_positive_gallons','median_peer_gap_scfm','median_gas_span_days'])
    for mode in ('outer', 'nearest'):
        all_groups = defaultdict(list)
        for year, panel in panels.items():
            matches, counts = pairs(panel, gas, mode)
            print(mode, year, dict(counts), file=sys.stderr)
            for p in matches:
                near = peers(p, matches)
                if local:
                    local.writerow([mode, p.a.key, p.a.page, p.b.page, p.a.day, p.b.day,
                                    p.a.height, p.b.height, p.a.screen_pct, p.b.screen_pct,
                                    p.a.status, p.b.status, p.a.gallons, p.b.gallons,
                                    p.start, p.end, round(p.before,5), round(p.after,5),
                                    ' '.join(q.a.key for q in near),
                                    round(p.dq-median(q.dq for q in near),5) if len(near)==3 else None])
                for water, cut in groups(p):
                    for y in (year, 'pooled'):
                        all_groups[y, cut, water].append((p,near))
        for (year, cut, water), items in sorted(all_groups.items(), key=lambda t:str(t[0])):
            data = [(p, p.dq - median(q.dq for q in near),
                     median(abs(p.before-q.before) for q in near)) for p,near in items if len(near)==3]
            if not data:
                out.writerow([mode,year,cut,water,len(items),0,0,*['']*11])
                continue
            out.writerow([mode,year,cut,water,len(items),len(data),len({p.a.key for p,_,_ in data}),
                round(median(p.dh for p,_,_ in data),2),round(median(p.dq for p,_,_ in data),3),
                round(median(net for _,net,_ in data),3),sum(p.dq>0 for p,_,_ in data),
                sum(net>0 for _,net,_ in data),sum(min(p.dq,net)>0 for p,net,_ in data),
                sum(max(p.dq,net)<0 for p,net,_ in data),
                sum(p.dh<0 and min(p.dq,net)>0 for p,net,_ in data),
                sum((p.b.gallons or 0)>0 for p,_,_ in data),
                round(median(gap for _,_,gap in data),3),median((p.end.date()-p.start.date()).days for p,_,_ in data)])


if __name__ == '__main__':
    if not __debug__ or len(sys.argv) not in (2,3):
        raise SystemExit('Run Python without -O. Usage: paired.py PDF_DIRECTORY [NEW_LOCAL_DETAIL_CSV]')
    panels, gas, flags = load(Path(sys.argv[1]))
    audit(panels, flags)
    output = csv.writer(sys.stdout, lineterminator='\n')
    if len(sys.argv) == 3:
        with Path(sys.argv[2]).open('x', newline='') as local_file:
            summary(panels, gas, output, csv.writer(local_file, lineterminator='\n'))
    else:
        summary(panels, gas, output)
