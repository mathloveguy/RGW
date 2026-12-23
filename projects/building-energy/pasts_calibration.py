"""Prospective, label-blind temperature-offset calibration for PaSTS v2.

Protocol: pasts_calibration_protocol.md (freeze SHA256 below). Python stdlib only.
Run `predict` with prior archive central-directory JSON and v2 reannotations.csv
(selects by split only), then `evaluate` on the generated prediction artifact.
The raw records are extracted one at a time to a temporary local file and removed.
"""
import argparse
import csv
from collections import Counter, deque
from datetime import date, timedelta
import hashlib
import json
import math
from pathlib import Path
import statistics as st
import struct
import tempfile
import time
import urllib.request
import zlib

REANN_MD5 = 'a8648ac4031d864a5559e15c6a8b2d17'
PROTOCOL_SHA = 'a33b077ded5987d7e0729f911b7b39ac473e37a4dd1f65820e39e43c1fd1e91a'
KNOWN = set('005 007 027 035 036 037 044 045 048 051 059 061 064 149 158 179 903'.split())
EXCLUDED = KNOWN | {'065', '068'}
MODELS = ('R2', 'NoDT', 'Static5', 'Adaptive')
PARTS = ('flow', 'night', 'neg_dt', 'tw')
CAP = 400_000_000


def check_protocol():
    p = Path(__file__).with_name('pasts_calibration_protocol.md')
    if hashlib.sha256(p.read_bytes()).hexdigest() != PROTOCOL_SHA:
        raise RuntimeError('Protocol changed after freeze')


def check_labels(path):
    if hashlib.md5(path.read_bytes()).hexdigest() != REANN_MD5:
        raise RuntimeError('Reannotation file mismatch')


def splits_from(path):
    check_labels(path)
    with path.open(newline='') as f:
        splits = {}
        for row in csv.DictReader(f):
            sid, split = row['system'].zfill(3), row['dataset']
            if splits.setdefault(sid, split) != split:
                raise RuntimeError(f'Nonunique split: {sid}')
    return splits


def either(parts):
    if any(v is True for v in parts):
        return True
    if any(v is False for v in parts):
        return False
    return None


def number(s):
    try:
        return float(s)
    except ValueError:
        return math.nan


def finish_day(day, n, nn, n_flow, noflow, night, pump, dts, tw, ge_first, ge_last):
    elig = n >= 1200
    md = st.median(dts) if dts else None
    mt = st.median(tw) if tw else None
    return dict(day=day, n=n, day_pumped=pump, n_valid_dt=len(dts), pwm_vf_n=n_flow,
                pwm_noflow=noflow, night_pwm=night, med_day_dt=md, med_tw=mt,
                ge_delta=ge_last-ge_first if ge_first is not None else None,
                flow=noflow/n_flow >= 0.25 if elig and n_flow >= 30 else None,
                night=night >= 120 if elig and nn >= 300 else None,
                neg_dt=md < 0 if elig and len(dts) >= 30 else None,
                tw=mt <= 2 or mt >= 110 if elig and len(tw) >= 1200 else None)


def features(path, sid):
    """Read only physical signal fields from preprocessed minute records."""
    days = []
    with path.open(newline='') as f:
        reader = csv.reader(f)
        header = next(reader)
        ix = [header.index(x) for x in ('datetime','system','day','pwm','VF','TSV','TSE','TW','GE')]
        day = None
        for row in reader:
            ts, system, ds, p, vf, tsv, tse, twi, ge = (row[i] for i in ix)
            if system.zfill(3) != sid:
                raise RuntimeError(f'System mismatch {sid} vs {system}')
            if ds != day:
                if day is not None:
                    if ds <= day:
                        raise RuntimeError(f'Nonmonotone days at {day}, {ds}')
                    days.append(finish_day(day,n,nn,n_flow,noflow,night,pump,dts,tw,ge_first,ge_last))
                day = ds
                n = nn = n_flow = noflow = night = pump = 0
                dts, tw = [], []
                ge_first = ge_last = None
            n += 1
            hr = int(ts[11:13])
            is_night = hr >= 22 or hr <= 3
            nn += is_night
            t = number(twi)
            if math.isfinite(t):
                tw.append(t)
            g = number(ge)
            if math.isfinite(g):
                if ge_first is None:
                    ge_first = g
                ge_last = g
            pwm = number(p)
            if math.isfinite(pwm) and pwm > 0:
                night += is_night
                v = number(vf)
                if math.isfinite(v):
                    n_flow += 1
                    if v <= 0.1:
                        noflow += 1
                    elif 8 <= hr <= 18:
                        pump += 1
                        a, b = number(tsv), number(tse)
                        if math.isfinite(a) and math.isfinite(b):
                            dts.append(a-b)
        if day is not None:
            days.append(finish_day(day,n,nn,n_flow,noflow,night,pump,dts,tw,ge_first,ge_last))
    return days


def predictions(rows):
    history = deque(maxlen=14)
    for row in rows:
        day = date.fromisoformat(row['day'])
        while history and (day-history[0][0]).days > 45:
            history.popleft()
        mdt, ge, dt = (row[k] for k in ('med_day_dt','ge_delta','neg_dt'))
        positive_ge = ge is not None and ge > 0
        other = [row[k] for k in ('flow','night','tw')]
        row['R2'] = either(other + [dt])
        row['NoDT'] = either(other)
        candidate = dt is not None and positive_ge and not any(v is True for v in other)
        ready = len(history) == 14
        offset = 0.0
        if ready:
            vals = [v for _,v in history]
            b = st.median(vals)
            mad = st.median(abs(v-b) for v in vals)
            if b < -0.5 and mad <= 2:
                offset = max(-5.0, b-1.0)
        # Current GE is a guard; the offset estimate uses strictly prior days.
        row['candidate'] = candidate
        row['ready'] = ready
        row['offset'] = offset
        row['active'] = offset < 0 and positive_ge and dt is not None
        row['Static5'] = either(other + [(mdt < -5 if positive_ge else dt) if dt is not None else None])
        row['Adaptive'] = either(other + [(mdt < offset if positive_ge else dt) if dt is not None else None])
        if row['Adaptive'] is True and row['R2'] is not True:
            raise AssertionError('Correction cannot add an alarm')
        if (row['Adaptive'] is None) != (row['R2'] is None):
            raise AssertionError('Correction changed assessability')
        if candidate:
            history.append((day,mdt))
    return rows


def request_range(url, start, length, size):
    request = urllib.request.Request(url, headers={'Range': f'bytes={start}-{start+length-1}',
                                                   'Accept-Encoding': 'identity'})
    reply = urllib.request.urlopen(request, timeout=90)
    if reply.status != 206 or reply.headers.get('Content-Range') != f'bytes {start}-{start+length-1}/{size}':
        reply.close()
        raise RuntimeError('Server failed exact range; no whole-file download attempted')
    return reply


def extract(archive, entry, path):
    url, size = archive['url'], archive['size']
    start = entry['lho']
    with request_range(url, start, 512, size) as r:
        b = r.read(512)
    if len(b) != 512:
        raise RuntimeError('Short ZIP local header')
    sig, _, flag, meth, _, _, _, _, _, fnl, exl = struct.unpack('<4sHHHHHIIIHH',b[:30])
    if (sig != b'PK\x03\x04' or meth != entry['meth'] or flag & 1
            or b[30:30+fnl].decode() != entry['name'] or meth != 8):
        raise RuntimeError('Unexpected ZIP local header')
    comp = entry['comp']
    remaining, n, crc = comp, 0, 0
    sha = hashlib.sha256()
    dec = zlib.decompressobj(-zlib.MAX_WBITS)
    with request_range(url, start+30+fnl+exl, comp, size) as r, path.open('wb') as f:
        while remaining:
            chunk = r.read(min(remaining, 1<<17))
            if not chunk:
                raise RuntimeError('Short compressed payload')
            remaining -= len(chunk)
            raw = dec.decompress(chunk)
            n += len(raw)
            if n > entry['uncomp']:
                raise RuntimeError('Uncompressed size overflow')
            crc = zlib.crc32(raw,crc)
            sha.update(raw)
            f.write(raw)
        if not dec.eof or dec.unused_data or dec.unconsumed_tail or n != entry['uncomp'] or f'{crc:08x}' != entry['crc']:
            raise RuntimeError('Invalid DEFLATE size/end/CRC')
    return sha.hexdigest()


def predict(args):
    check_protocol()
    archive = json.loads(args.archive.read_text())['PaSTS.zip']
    if archive['url'] != 'https://zenodo.org/api/records/25322190/files/PaSTS.zip/content' or archive['size'] != 1504241270:
        raise RuntimeError('Archive metadata mismatch')
    entries = {e['name'][-7:-4]: e for e in archive['entries']
               if e['name'].startswith('PaSTS/preprocessed/system') and e['name'].endswith('.csv')}
    selected = sorted((s for s,v in splits_from(args.reann).items() if v == 'test' and s not in EXCLUDED),
                      key=lambda s:(entries[s]['comp'],s))
    if len(selected) != 26 or sum(entries[s]['comp']+512 for s in selected) > CAP:
        raise RuntimeError('Unexpected system cohort or transfer cap')
    out = {'protocol_sha256': PROTOCOL_SHA, 'code_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
           'targets': selected, 'systems': {}, 'failed': {}, 'reserved_bytes': 0}
    if args.out.exists():
        out = json.loads(args.out.read_text())
        if (out['protocol_sha256'] != PROTOCOL_SHA or out['code_sha256'] != hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
                or out['targets'] != selected):
            raise RuntimeError('Resume artifact invalid')
    def save():
        tmp = args.out.with_suffix('.partial')
        tmp.write_text(json.dumps(out, separators=(',',':'), sort_keys=True))
        tmp.replace(args.out)
    for sid in selected:
        if sid in out['systems'] or sid in out['failed']:
            continue
        e = entries[sid]
        reserved = e['comp']+512
        if out['reserved_bytes'] + reserved > CAP:
            raise RuntimeError('Transfer cap exceeded')
        # Reserve whole range even for failures; no unbounded automatic retries.
        out['reserved_bytes'] += reserved
        save()
        t0 = time.monotonic()
        try:
            with tempfile.TemporaryDirectory(prefix='pasts-cal-') as tmp:
                raw = Path(tmp)/f'system{sid}.csv'
                sha = extract(archive,e,raw)
                rows = predictions(features(raw,sid))
            out['systems'][sid] = {'entry':e, 'sha256':sha,'days':rows}
            print(f'{sid} {reserved/1e6:.3f} MB {len(rows)} days {time.monotonic()-t0:.1f}s CRC verified',flush=True)
        except Exception as exc:
            out['failed'][sid] = str(exc)
            print(f'{sid} FAILED {type(exc).__name__}: {exc}',flush=True)
        save()
    print('Complete', len(out['systems']), 'of',len(selected), 'systems;',out['reserved_bytes'],'bytes reserved',flush=True)
    print('Prediction SHA256',hashlib.sha256(args.out.read_bytes()).hexdigest(),flush=True)


def informative(row):
    return (row['day_pumped'] >= 30 and row['neg_dt'] is not None and row['ge_delta'] is not None
            and row['ge_delta'] > 0)


def signatures(rows):
    cols = ('n','day_pumped','pwm_vf_n','pwm_noflow','night_pwm','med_day_dt','med_tw','ge_delta')
    return {row['day']:tuple(round(row[k],2) if row[k] is not None else None for k in cols)
            for row in rows if informative(row)}


def devrows(paths):
    out = {}
    for p in paths:
        systems = json.loads(p.read_text())['systems']
        for sid,s in systems.items():
            out[sid] = [dict(r['diag'],day=r['day'],
                             **{k:r[k] for k in PARTS}) for r in s['days']]
    return out


def duplication(unseen, dev):
    sig = {sid:signatures(rows) for sid,rows in {**dev,**unseen}.items()}
    repeats = {}
    # Sequentially prefer any development ID, then earlier unseen ID.
    keep = sorted(dev)
    for sid in sorted(unseen):
        for sid2 in keep:
            a,b = sig[sid],sig[sid2]
            matched = sum(a[d] == b[d] for d in a.keys() & b.keys())
            small = min(len(a),len(b))
            if matched >= 5 and matched >= 0.5*small:
                repeats[sid] = (sid2, matched, small)
                break
        else:
            keep.append(sid)
    return repeats


def count(rows, model, group):
    subset = [r for r in rows if group(r)]
    return (sum(r[model] is True for r in subset),sum(r[model] is None for r in subset),len(subset))


CLASSES = {'ok': lambda r:r['fr']==0, 'original': lambda r:r['fo']==1,
           'missed': lambda r:r['fo']==0 and r['fr']==1, 'fault': lambda r:r['fr']==1}


def triplet(c):
    h,u,n = c
    return f'{h}/{n} ({h/n:.2%}; {u} unassessed)' if n else '-'


def runs(rows, pred, model):
    out = []
    previous = None
    active = None
    for r in rows:
        day = date.fromisoformat(r['day'])
        adjacent = previous is not None and day-previous[0] == timedelta(days=1)
        if pred(r):
            if not adjacent or active is None:
                active = {'left_censored':not adjacent, 'delay':None,'duration':0}
                out.append(active)
            active['duration'] += 1
            if r[model] is True and active['delay'] is None:
                active['delay'] = active['duration']-1
        else:
            active = None
        previous = day,r
    return out


def report(systems):
    rows = [r for system in systems.values() for r in system]
    print('Systems',len(systems),'days',len(rows),'; class day counts',Counter(('ok' if r['fr']==0 else 'original' if r['fo']==1 else 'missed') for r in rows))
    for model in MODELS:
        print(model, ' | '.join(f'{c} {triplet(count(rows,model,p))}' for c,p in CLASSES.items()))
        print('  macro', ' | '.join(f'{c} {st.mean(rates):.2%} ({len(rates)} systems)' if rates else f'{c} NA'
             for c,p in CLASSES.items() for rates in [[h/n for sy in systems.values() for h,u,n in [count(sy,model,p)] if n]]))
    for k in PARTS:
        print('Assessable',k, ' | '.join(f'{grp}: {n-u}/{n}' for grp,p in CLASSES.items() for h,u,n in [count(rows,k,p)]))
    for model in MODELS:
        for c in ('fault','missed'):
            full = [x for sy in systems.values() for x in runs(sy,CLASSES[c],model)]
            for nm, cohort in [('all',full), ('observed-onset',[x for x in full if not x['left_censored']])]:
                delays = [x['delay'] for x in cohort if x['delay'] is not None]
                print('Runs',model,c,nm, f'{len(delays)}/{len(cohort)} detected; delay median/max',
                      f'{st.median(delays)}/{max(delays)}' if delays else '-', 'left-censored',sum(x['left_censored'] for x in cohort))
    print('Per-system hit counts of all days (FA/original/missed), R2 / NoDT / Static5 / Adaptive')
    for sid, rs in systems.items():
        print(sid, ' '.join(str(sum(p(r) for r in rs)) for c,p in CLASSES.items() if c!='fault'),
              ' | '.join(model+':'+ '/'.join(str(count(rs,model,p)[0]) for c,p in CLASSES.items() if c!='fault') for model in MODELS),
              f"ready {sum(r['ready'] for r in rs)}/{len(rs)} active {sum(r['active'] for r in rs)}")
    for desc, subset in [('early14',[r for rs in systems.values() for r in rs[:14]]),('after14',[r for rs in systems.values() for r in rs[14:]]),
                         ('early45',[r for rs in systems.values() for r in rs[:45]]),('after45',[r for rs in systems.values() for r in rs[45:]]),
                         ('history-ready',[r for r in rows if r['ready']]),('history-not-ready',[r for r in rows if not r['ready']]),
                         ('active',[r for r in rows if r['active']]),('candidate',[r for r in rows if r['candidate']])]:
        print(desc,len(subset),'days; ', ' | '.join(f'{c} {sum(p(r) for r in subset)}' for c,p in CLASSES.items()))
        for mod in ('R2','Static5','Adaptive'):
            print(' ', mod, ' | '.join(f'{c} {triplet(count(subset,mod,p))}' for c,p in CLASSES.items()))
    for mod in ('NoDT','Static5','Adaptive'):
        removed = [r for r in rows if r['R2'] is True and r[mod] is not True]
        print(mod,'removed R2 warnings',[(c,sum(p(r) for r in removed)) for c,p in CLASSES.items()])
        print('  removal sites',[(sid,sum(r['R2'] is True and r[mod] is not True and r['fr']==0 for r in rs),
                                  sum(r['R2'] is True and r[mod] is not True and r['fr']==1 for r in rs))
                                 for sid,rs in systems.items() if any(r['R2'] is True and r[mod] is not True for r in rs)])


def evaluate(args):
    check_protocol()
    blob = args.pred.read_bytes()
    out = json.loads(blob)
    print('Prediction SHA256',hashlib.sha256(blob).hexdigest())
    if out['protocol_sha256'] != PROTOCOL_SHA:
        raise RuntimeError('Protocol mismatch')
    unseen = {sid:out['systems'][sid]['days'] for sid in out['targets'] if sid in out['systems']}
    repeats = duplication(unseen,devrows(args.dev))
    print('Repeat trace check (before labels):',repeats)
    print('Transfer reservation',out['reserved_bytes'],'bytes; failed',out['failed'])
    # Only here, after freezing predictions and the trace check, are unseen targets read.
    check_labels(args.reann)
    labels={sid:{} for sid in unseen}
    with args.reann.open(newline='') as f:
        for r in csv.DictReader(f):
            sid=r['system'].zfill(3)
            if sid in unseen:
                if r['dataset']!='test' or r['date'] in labels[sid]:
                    raise RuntimeError('Label split or uniqueness failed')
                labels[sid][r['date']] = int(r['fault_original']),int(r['fault_reannotated'])
    for sid,rows in unseen.items():
        if {r['day'] for r in rows} != set(labels[sid]):
            raise RuntimeError(f'Label dates do not match {sid}')
        for r in rows:
            r['fo'],r['fr']=labels[sid][r['day']]
            if r['fo']>r['fr']:
                raise RuntimeError('Label revision reversed')
    print('--- Primary unseen cohort ---')
    report({sid:rs for sid,rs in unseen.items() if sid not in repeats})
    if repeats:
        print('--- All downloaded including repeats ---')
        report(unseen)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    sp=ap.add_subparsers(required=True)
    p=sp.add_parser('predict')
    p.add_argument('--archive',type=Path,required=True)
    p.add_argument('--reann',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.set_defaults(func=predict)
    q=sp.add_parser('evaluate')
    q.add_argument('--pred',type=Path,required=True)
    q.add_argument('--reann',type=Path,required=True)
    q.add_argument('--dev',type=Path,nargs=2,required=True)
    q.set_defaults(func=evaluate)
    args=ap.parse_args()
    args.func(args)

if __name__=='__main__':
    main()
