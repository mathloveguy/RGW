"""Verify the two previously suspected PaSTS duplicate pairs independently.

Additional structural audit, not used to select or recalibrate frozen predictions.
Optional overlap audit of the newly flagged 002/067 pair. Maximum transfer:
three compressed members (19.9 MB) or two other members (22.6 MB), plus headers.
"""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile

import pasts_calibration as p


def identity_stripped_digest(raw, sid):
    h = hashlib.sha256()
    n = 0
    with raw.open('rb') as f:
        header = next(f)
        h.update(header)
        for line in f:
            ts, system, tail = line.split(b',',2)
            if system.decode().zfill(3) != sid:
                raise RuntimeError(f'Unexpected system ID {system!r}')
            h.update(ts+b','+tail)
            n += 1
    return n,h.hexdigest()


def day_digests(raw, sid):
    """Hash all minute rows and a separate label-free physical trace by date."""
    data = {}
    with raw.open('rb') as f:
        header = next(f).strip().split(b',')
        physical = [header.index(k) for k in (b'datetime',b'TSA1',b'TSE',b'TW',b'TSV',b'TAM',
                                             b'VF',b'TE',b'GE',b'pwm',b'ctr',b'day')]
        for line in f:
            row = line.strip().split(b',')
            if row[1].decode().zfill(3)!=sid:
                raise RuntimeError('Unexpected system identity')
            day = row[-1]
            if day not in data:
                data[day] = hashlib.sha256(),hashlib.sha256()
            full, phys = data[day]
            full.update(b','.join(row[:1]+row[2:])+b'\n')
            phys.update(b','.join(row[i] for i in physical)+b'\n')
    return {d:(f.hexdigest(),p.hexdigest()) for d,(f,p) in data.items()}


def overlap(archive, entries):
    ids = ('002','067')
    reserved = sum(entries[s]['comp']+512 for s in ids)
    if reserved > 23_000_000:
        raise RuntimeError('Unexpected overlap-audit transfer')
    print('Reserved overlap audit',reserved,'bytes',flush=True)
    traces = {}
    for sid in ids:
        with tempfile.TemporaryDirectory(prefix='pasts-dup-') as t:
            raw = Path(t)/f'{sid}.csv'
            sha = p.extract(archive,entries[sid],raw)
            traces[sid] = day_digests(raw,sid)
        print(sid,'CRC verified raw SHA256',sha,flush=True)
    a,b = (traces[s] for s in ids)
    shared = a.keys() & b.keys()
    print('days',len(a),len(b),'shared',len(shared),'equal full',sum(a[d][0]==b[d][0] for d in shared),
          'equal physical',sum(a[d][1]==b[d][1] for d in shared))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--archive',type=Path,required=True)
    ap.add_argument('--known005',type=Path)
    ap.add_argument('--overlap-only',action='store_true')
    args = ap.parse_args()
    archive = json.loads(args.archive.read_text())['PaSTS.zip']
    if (archive['url']!='https://zenodo.org/api/records/25322190/files/PaSTS.zip/content'
            or archive['size']!=1504241270):
        raise RuntimeError('Invalid archive')
    entries = {e['name'][-7:-4]:e for e in archive['entries']
               if e['name'].startswith('PaSTS/preprocessed/system') and e['name'].endswith('.csv')}
    if args.overlap_only:
        overlap(archive,entries)
        return
    if args.known005 is None:
        ap.error('--known005 is required unless running --overlap-only')
    ids = ('054','065','068')
    reserved = sum(entries[s]['comp']+512 for s in ids)
    if reserved > 21_000_000:
        raise RuntimeError('Unexpected duplicate-audit transfer')
    print('Reserved duplicate-audit transfer',reserved,'bytes',flush=True)
    results = {'005':identity_stripped_digest(args.known005,'005')}
    print('005',results['005'],flush=True)
    for sid in ids:
        with tempfile.TemporaryDirectory(prefix='pasts-dup-') as t:
            raw = Path(t)/f'{sid}.csv'
            sha = p.extract(archive,entries[sid],raw)
            results[sid] = identity_stripped_digest(raw,sid)
        print(sid,'CRC verified raw SHA256',sha,'ID-stripped digest',results[sid],flush=True)
    print('Pair exact ID-stripped SHA match and row count:',results['005']==results['068'],results['054']==results['065'])


if __name__=='__main__':
    main()
