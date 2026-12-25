#!/usr/bin/env python3
"""Watch coal-mine methane plumes in China with Carbon Mapper's public catalogue.

    python3 coal_watch.py pull  --cache DIR     download plumes, group them, list every look (about 25 min)
    python3 coal_watch.py build --cache DIR     write coal_sources.csv and print the baseline figures
    python3 coal_watch.py test  --cache DIR --plan interim|final     the pre-registered statistics
    python3 coal_watch.py power --cache DIR     placebo years and simulated power

Standard library only. No credentials. One request at a time with a pause after each.
Data by Carbon Mapper, Inc. (https://carbonmapper.org/terms): non-commercial use, with attribution.
Keep the cache outside the repository: it holds raw catalogue records.
"""
import argparse, collections, csv, hashlib, heapq, json, math, os, random, statistics, sys, time
import urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
API = 'https://api.carbonmapper.org/api/v1/catalog/'
STAC = 'https://api.carbonmapper.org/api/v1/stac/search'
NE = ('https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/'
      'ne_10m_admin_1_states_provinces.geojson')
NE_SHA = '22d0e3ad85eb3e27f17cabf8ba2d50e554fbc27a87796ff891d958185da62fb5'
BASE_SHA = 'f4dde33cc64e441db89cc9845d72652a713b343b0474f81b509630d706be8e92'   # frozen 25 December 2026
R = 300.0          # metres: a plume belongs to a source if it starts this close to the source centre
TH = 430.0         # kg/h: 10 m3 of pure methane a minute at 273.15 K and 101.325 kPa (0.7168 kg/m3)
PAUSE = 0.7        # seconds between requests
KEEP = ('plume_id geometry_json scene_id scene_timestamp instrument platform emission_auto '
        'emission_uncertainty_auto wind_speed_avg_auto sensitivity_mode emission_version sector status '
        'published_at').split()


# ---------------------------------------------------------------- download
def get(path, q, base=API):
    url = base + path + '?' + urllib.parse.urlencode(q)
    for a in range(6):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=180)
            d = json.load(r)
            time.sleep(PAUSE)
            return d
        except Exception as e:
            print('retry', a + 1, str(e)[:80], flush=True)
            time.sleep(10 * (a + 1))
    sys.exit('gave up on ' + url)


def pages(path, q):
    seen, off = {}, 0
    while True:
        d = get(path, q + [('sort', 'asc'), ('limit', 1000), ('offset', off)])
        for i in d['items']:
            seen[i['id']] = i
        off += len(d['items'])
        if len(d['items']) < 1000:
            return list(seen.values())


class Places:
    """Point-in-polygon test against Natural Earth 1:10m provinces (public domain)."""

    def __init__(self, cache):
        p = os.path.join(cache, 'ne_admin1.geojson')
        if not os.path.exists(p):
            urllib.request.urlretrieve(NE, p)
        b = open(p, 'rb').read()
        if hashlib.sha256(b).hexdigest() != NE_SHA:
            sys.exit('boundary file has changed')
        self.f, self.memo = [], {}
        for x in json.loads(b)['features']:
            g = x['geometry']
            if not g:
                continue
            for p in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]):
                xs, ys = [q[0] for q in p[0]], [q[1] for q in p[0]]
                self.f.append((min(xs), min(ys), max(xs), max(ys), p,
                               (x['properties']['admin'], x['properties']['name'])))

    def __call__(self, x, y):
        def inside(r):
            k = False
            for (x1, y1), (x2, y2) in zip([q[:2] for q in r], [q[:2] for q in r[1:]]):
                if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                    k = not k
            return k
        if (x, y) not in self.memo:
            self.memo[x, y] = next((n for a, b, c, d, p, n in self.f if a <= x <= c and b <= y <= d
                                    and inside(p[0]) and not any(map(inside, p[1:]))), ('unknown', 'unknown'))
        return self.memo[x, y]


def dist(a, b):
    return math.hypot((a[0] - b[0]) * 111320 * math.cos(math.radians((a[1] + b[1]) / 2)), (a[1] - b[1]) * 110540)


def group(points, radius):
    """Merge the two nearest group centres until none are within `radius` metres. Returns [(centre, members)]."""
    cell = lambda p: (int(p[0] // .05), int(p[1] // .05))
    cl = {k: (p, [k]) for k, p in enumerate(points)}
    grid = collections.defaultdict(set)
    for k, p in enumerate(points):
        grid[cell(p)].add(k)
    near = lambda p: [j for u in (-1, 0, 1) for v in (-1, 0, 1) for j in grid.get((cell(p)[0] + u, cell(p)[1] + v), ())]
    hp = [(dist(p, points[j]), k, j) for k, p in enumerate(points) for j in near(p) if j > k]
    hp = [h for h in hp if h[0] <= radius]
    heapq.heapify(hp)
    n = len(points)
    while hp:
        _, k, j = heapq.heappop(hp)
        if k not in cl or j not in cl:
            continue
        m = []
        for t in (k, j):
            c, mm = cl.pop(t)
            grid[cell(c)].discard(t)
            m += mm
        c = (sum(points[t][0] for t in m) / len(m), sum(points[t][1] for t in m) / len(m))
        for o in near(c):
            q = dist(c, cl[o][0])
            if q <= radius:
                heapq.heappush(hp, (q, n, o))
        cl[n] = (c, m)
        grid[cell(c)].add(n)
        n += 1
    return sorted(cl.values())


def pt(p):
    return tuple(p['geometry_json']['coordinates'][:2])


def pull(cache):
    """All coal-tagged methane plumes in the world, all other methane plumes near China, and every look at each source."""
    os.makedirs(cache, exist_ok=True)
    t0 = time.time()
    pp, lp = cache + '/plumes.json', cache + '/looks.json'
    if os.path.exists(cache + '/pods.json'):
        sys.exit('this cache holds a finished pull; use a new --cache directory')
    if not os.path.exists(pp):
        pull_plumes(cache, pp)
    P = json.load(open(pp))['plumes']
    print(len(P), 'plumes', round(time.time() - t0), 's', flush=True)
    src = sources(P)
    if os.path.exists(HERE + '/baseline_sources.csv'):
        have = {s['id'] for s in src}
        src += [r for r in frozen() if r['id'] not in have]
    looks = json.load(open(lp))['looks'] if os.path.exists(lp) else {}
    for n, s in enumerate(src):
        if s['id'] in looks:
            continue
        g = json.dumps({'type': 'Point', 'coordinates': [s['lon'], s['lat']]})
        d, off = [], 0
        while True:
            x = get('scenes/annotated', [('intersects', g), ('limit', 200), ('offset', off)])['items']
            d += x
            off += len(x)
            if len(x) < 200:
                break
        looks[s['id']] = [{k: i.get(k) for k in ('id', 'name', 'timestamp', 'platform', 'instrument', 'cloud_cover_pct',
                          'light_haze_pct', 'sensitivity_mode', 'published_plume_count', 'published_at', 'off_nadir')} for i in d]
        if n % 50 == 49:
            json.dump({'done': False, 'looks': looks}, open(lp, 'w'))
            print(n + 1, 'of', len(src), 'sources', round(time.time() - t0), 's', flush=True)
    json.dump({'done': True, 'looks': looks}, open(lp, 'w'))
    # each scene's modelled 50% detection rate, from the public STAC record of the scene
    names = sorted({l['name'] for v in looks.values() for l in v})
    pods = {}
    for k in range(0, len(names), 60):
        d = get('', [('collections', 'l2b-ch4'), ('ids', ','.join(names[k:k + 60])), ('limit', 60)], STAC)
        for f in d['features']:
            q = (f['properties'].get('cm:pod') or {}).get('0.5')
            if q:
                pods[f['id']] = round(q, 1)
    json.dump(pods, open(cache + '/pods.json', 'w'))
    print(len(names), 'scenes,', len(pods), 'with a detection model; done in', round(time.time() - t0), 's')


def pull_plumes(cache, pp):
    where = Places(cache)
    P = {}
    for q in ([('plume_gas', 'CH4'), ('sectors', '1B1a')],
              [('plume_gas', 'CH4')] + [('bbox', v) for v in (73, 18, 135.1, 53.6)]):
        for i in pages('plumes/annotated', q):
            P[i['plume_id']] = dict({k: i.get(k) for k in KEEP}, place=where(*pt(i)))
    P = [P[k] for k in sorted(P)]
    json.dump({'pulled': time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime()), 'plumes': P}, open(pp, 'w'))


def sources(P, radius=R):
    coal = [p for p in P if p['sector'] == '1B1a']
    out = []
    for c, m in group([pt(p) for p in coal], radius):
        w = collections.Counter(tuple(coal[k]['place']) for k in m).most_common(1)[0][0]
        out.append(dict(id='%.4f_%.4f' % c, lon=round(c[0], 4), lat=round(c[1], 4), country=w[0], province=w[1]))
    return out


def frozen():
    b = open(HERE + '/baseline_sources.csv', 'rb').read()
    if hashlib.sha256(b).hexdigest() != BASE_SHA:
        sys.exit('baseline_sources.csv has been changed since it was frozen')
    return [dict(r, lon=float(r['lon']), lat=float(r['lat'])) for r in csv.DictReader(b.decode().splitlines())]


# ---------------------------------------------------------------- looks and detections
def pod(q, q50):
    """Carbon Mapper's own detection curve (STAC field cm:pod_model), rewritten in terms of the 50% rate."""
    return 1 - (1 + 0.5874 * (q / q50) ** (2 * 1.6077136)) ** -1.5


class Data:
    def __init__(self, cache):
        d = json.load(open(cache + '/plumes.json'))
        self.pulled, self.P = d['pulled'], d['plumes']
        self.L = json.load(open(cache + '/looks.json'))['looks']
        self.pods = json.load(open(cache + '/pods.json'))
        self.S = [s for s in sources(self.P) if s['id'] in self.L]
        self.passes = {}

    def assign(self, src):
        """Every methane plume, whatever its sector tag, goes to the nearest source within R metres."""
        grid = collections.defaultdict(list)
        for s in src:
            grid[int(s['lon'] // .02), int(s['lat'] // .02)].append(s)
        by = collections.defaultdict(list)
        for p in self.P:
            x, y = pt(p)
            b = [(dist((x, y), (s['lon'], s['lat'])), s['id']) for u in (-1, 0, 1) for v in (-1, 0, 1)
                 for s in grid.get((int(x // .02) + u, int(y // .02) + v), ())]
            if b and min(b)[0] <= R:
                by[min(b)[1]].append(p)
        return by

    def table(self, src):
        """{source id: [pass]}. A pass is one satellite on one UTC day; its frames are merged."""
        by, out = self.assign(src), {}
        for s in src:
            pl = collections.defaultdict(list)
            for p in by.get(s['id'], ()):
                pl[plat(p['platform']), p['scene_timestamp'][:10]].append(p)
            fr = collections.defaultdict(list)
            for l in self.L[s['id']]:
                fr[plat(l['platform']), l['timestamp'][:10]].append(l)
            rows = []
            for k in sorted(set(fr) | set(pl), key=lambda k: (k[1], k[0])):
                clear = [l for l in fr.get(k, ()) if l['cloud_cover_pct'] is not None and l['cloud_cover_pct'] <= 25]
                q50 = min([self.pods[l['name']] for l in clear if l['name'] in self.pods], default=None)
                e = [p['emission_auto'] for p in pl.get(k, ()) if p['emission_auto']]
                sd = [p['emission_uncertainty_auto'] or 0 for p in pl.get(k, ()) if p['emission_auto']]
                rows.append(dict(plat=k[0], day=k[1], listed=k in fr, clear=bool(clear), q50=q50,
                                 plume=k in pl, rate=max(e) if e else None, total=sum(e) if e else None,
                                 sd=sd[e.index(max(e))] if e else None,
                                 wind=max([p['wind_speed_avg_auto'] or 0 for p in pl.get(k, ())], default=None)))
            out[s['id']] = rows
        return out


def plat(p):
    p = (p or '').lower()
    return 'EMIT' if 'iss' in p or 'emit' in p else 'Tanager-' + p.split()[-1].split('-')[-1] if 'tan' in p else p


def capable(l, rate=TH, chance=.5):
    """Tanager, scene cloud 25% or less, and at least this chance of seeing a plume of `rate` kg/h in that scene."""
    return l['plat'].startswith('Tanager') and l['clear'] and l['q50'] is not None and pod(rate, l['q50']) >= chance


def high(l):
    """1 if a plume at or above TH was published, 0 if none was, None if a plume was published without a rate."""
    return None if l['plume'] and l['rate'] is None else int(bool(l['plume'] and l['rate'] >= TH))


def qualifies(rows, before):
    """The baseline rule: plumes at or above TH on three or more dates, any satellite, cloud not considered."""
    return len({l['day'] for l in rows if l['day'] < before and l['plume'] and high(l)}) >= 3



# ---------------------------------------------------------------- the baseline tables
# What a 30 m colour image shows at 35 of the 36 largest sources (one AI look each, 25 December 2026)
IMAGES = [
    (112.5283, 35.6086, 'yard or works'),
    (113.2416, 37.8906, 'yard or works'),
    (113.2249, 37.9506, 'small separate pad'),
    (111.7017, 36.9810, 'yard or works'),
    (113.2695, 37.9595, 'small separate pad'),
    (113.4370, 37.9672, 'small separate pad'),
    (112.5687, 35.6421, 'small separate pad'),
    (113.0228, 37.9382, 'unclear'),
    (113.4237, 37.9412, 'small separate pad'),
    (112.4222, 35.7304, 'yard or works'),
    (113.3996, 37.1577, 'yard or works'),
    (112.9463, 36.2327, 'yard or works'),
    (112.6104, 35.6181, 'small separate pad'),
    (112.6311, 35.5453, 'small separate pad'),
    (111.1927, 38.4155, 'small separate pad'),
    (113.0052, 37.8937, 'unclear'),
    (113.1583, 36.7884, 'small separate pad'),
    (112.8770, 36.3889, 'unclear'),
    (116.8210, 32.8644, 'unclear'),
    (113.4623, 37.8420, 'small separate pad'),
    (113.1055, 36.7462, 'small separate pad'),
    (112.9374, 36.4148, 'small separate pad'),
    (112.5155, 35.6522, 'yard or works'),
    (112.5676, 35.6746, 'small separate pad'),
    (111.0389, 37.7483, 'small separate pad'),
    (112.8576, 36.3624, 'unclear'),
    (110.8503, 37.4840, 'small separate pad'),
    (113.3272, 36.9864, 'yard or works'),
    (113.5617, 37.7721, 'yard or works'),
    (113.4706, 37.2487, 'unclear'),
    (112.5479, 35.5392, 'small separate pad'),
    (113.4222, 37.1671, 'yard or works'),
    (112.9901, 36.2464, 'small separate pad'),
    (113.0569, 37.8798, 'small separate pad'),
    (113.0721, 37.9012, 'small separate pad'),
]
# Plume attributions by Global Energy Monitor (gem.wiki), read only in search results, 25 December 2026
GEM = [
    (113.5613, 37.7723, 'ventilation shaft', 'Guishigou shaft of Yangquan No. 5 mine'),
    (111.1090, 38.8750, 'ventilation shaft', 'Wangjialing mine (Shanxi Coal Transportation and Sales)'),
    (112.9720, 36.3650, 'drainage station', 'Changcun mine'),
]


def near(s, items, r=R):
    b = min(items, key=lambda i: dist((s['lon'], s['lat']), i[:2]))
    return b if dist((s['lon'], s['lat']), b[:2]) <= r else None


def freeze(cache):
    """Write baseline_sources.csv once. Never rerun after 25 December 2026."""
    fn = HERE + '/baseline_sources.csv'
    if os.path.exists(fn):
        sys.exit('baseline_sources.csv exists and is frozen')
    D = Data(cache)
    tab = D.table(D.S)
    with open(fn, 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['id', 'lon', 'lat', 'country', 'province'] + list(CUTS))
        for s in D.S:
            q = [round(statistics.median(l['rate'] for l in tab[s['id']] if l['rate'] and l['day'] < CUTS[c]))
                 if qualifies(tab[s['id']], CUTS[c]) else '' for c in CUTS]
            if any(q):
                w.writerow([s['id'], s['lon'], s['lat'], s['country'], s['province']] + q)
    print(hashlib.sha256(open(fn, 'rb').read()).hexdigest())


def build(cache):
    D = Data(cache)
    cn = [s for s in D.S if s['country'] == 'China']
    tab, rnd = D.table(cn), random.Random(3)
    base = {r['id'] for r in frozen() if r['final_list'] and r['country'] == 'China'} if os.path.exists(HERE + '/baseline_sources.csv') else set()
    out = []
    for s in cn:
        T = tab[s['id']]
        tan, emi = [l for l in T if l['plat'].startswith('Tan')], [l for l in T if l['plat'] == 'EMIT']
        tc, ec, cap = [l for l in tan if l['clear']], [l for l in emi if l['clear']], [l for l in T if capable(l)]
        rates = [l['rate'] for l in T if l['rate']]
        seen = [l['day'] for l in T if l['plume']]
        h = [high(l) for l in cap if high(l) is not None]
        g, im = near(s, GEM), near(s, IMAGES, 20)
        sh = lambda n, d: round(n / d, 3) if d else ''
        # mean over clear Tanager looks, zero where nothing was published, looks without a rate left out
        m = [(l['total'] or 0) for l in tc if not (l['plume'] and l['rate'] is None)]
        out.append(dict(id=s['id'], lon=s['lon'], lat=s['lat'], province=s['province'], frozen_baseline=int(s['id'] in base),
            looks_tanager=len(tan), clear_looks_tanager=len(tc), capable_looks=len(cap),
            detections_clear_tanager=sum(l['plume'] for l in tc), share_clear_tanager=sh(sum(l['plume'] for l in tc), len(tc)),
            high_capable=sum(h), share_high_capable=sh(sum(h), len(h)),
            looks_emit=len(emi), clear_looks_emit=len(ec), detections_clear_emit=sum(l['plume'] for l in ec),
            share_clear_emit=sh(sum(l['plume'] for l in ec), len(ec)),
            plume_dates=len(set(seen)), rated=len(rates), median_kg_h=round(statistics.median(rates)) if rates else '',
            min_kg_h=round(min(rates)) if rates else '', max_kg_h=round(max(rates)) if rates else '',
            mean_clear_tanager_kg_h=round(statistics.mean(m)) if m else '',
            high_clear_looks=sum(1 for l in T if l['clear'] and high(l)),
            first=min(seen) if seen else '', last=max(seen) if seen else '',
            image_note=im[2] if im else '', class_guess=g[2] if g else 'unclassified',
            confidence='medium' if g else 'none', basis=('Global Energy Monitor, ' + g[3]) if g else ''))
    with open(HERE + '/coal_sources.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, list(out[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(out)
    P = [p for p in D.P if p['sector'] == '1B1a' and p['place'][0] == 'China']
    print('pulled', D.pulled, '; coal plumes in China', len(P), 'with a rate', sum(bool(p['emission_auto']) for p in P),
          'from', min(p['scene_timestamp'] for p in P)[:10], 'to', max(p['scene_timestamp'] for p in P)[:10])
    for r in (100, 150, 200, 250, 300, 400, 500, 800):
        g = group([pt(p) for p in P], r)
        print(f'  radius {r} m: {len(g)} sources,', sum(len({P[k]["scene_timestamp"][:10] for k in m}) >= 3 for _, m in g), 'on 3+ dates,',
              sum(len({P[k]['scene_id'] for k in m}) < len(m) for _, m in g), 'with two plumes in one scene')
    print('sources', len(out), collections.Counter(o['province'] for o in out).most_common())
    for a in ('Tanager', 'EMIT'):
        L = [l for s in cn for l in tab[s['id']] if l['plat'].startswith(a)]
        c = [l for l in L if l['clear']]
        q = sorted(l['q50'] for l in c if l['q50'])
        print(f'  {a}: {len(L)} looks, {len(c)} clear, {sum(l["plume"] for l in c)} with a plume; not listed as a look but with a plume '
              f'{sum(not l["listed"] for l in L)}; plume although cloud above 25% {sum(l["plume"] and not l["clear"] for l in L)}')
        d = lambda x: round(statistics.quantiles(q, n=20)[x])
        print(f'    50% detection rate at clear looks, kg/h: 5th {d(0)}, median {d(9)}, 95th {d(18)}; 90% rate is 1.764 times that; '
              f'share of clear looks with at least an even chance at {TH:.0f} kg/h {sum(x <= TH for x in q) / len(q):.2f}')
    print('  sources by look:', {k: sum(o[k] != '' and o[k] >= 3 for o in out) for k in ('clear_looks_tanager', 'capable_looks', 'high_clear_looks')}, 'with 3 or more')
    B = [o for o in out if o['high_clear_looks'] >= 3]
    sim = []
    for _ in range(300):
        n = 0
        for o in out:
            n += sum(1 for l in tab[o['id']] if l['clear'] and l['rate'] and rnd.gauss(l['rate'], l['sd'] or 0) >= TH) >= 3
        sim.append(n)
    sim.sort()
    print('sources at or above', TH, 'on three or more clear looks:', len(B), '; with rate errors redrawn', sim[7], 'to', sim[292])
    sure = sum(1 for o in out if sum(1 for l in tab[o['id']] if l['clear'] and l['rate'] and l['rate'] - 1.645 * (l['sd'] or 0) >= TH) >= 3)
    print('  above by more than 1.645 standard errors on three clear looks:', sure)
    for nm, X in (('those sources', B), ('all sources', out)):
        for k in ('median_kg_h', 'mean_clear_tanager_kg_h'):
            t = sum(o[k] or 0 for o in X) * 8760 / 1e9
            print(f'  {nm}, {k}, held all year: {t:.2f} Mt CH4, {t * 29.8:.0f} Mt CO2e (100 years, 29.8), {t * 82.5:.0f} (20 years, 82.5)')
    print('  share of the first total in the largest fifth:', round(sum(sorted((o['median_kg_h'] for o in B), reverse=True)[:len(B) // 5]) / sum(o['median_kg_h'] for o in B), 2))
    print('  classes', collections.Counter(o['class_guess'] for o in out), 'images', collections.Counter(o['image_note'] for o in out))
    ys = collections.Counter(l['day'][:4] for s in cn for l in tab[s['id']] if capable(l))
    print('  capable looks by year', sorted(ys.items()))


# ---------------------------------------------------------------- the pre-registered statistics
CELL = 0.25        # degrees: sources in one cell are swapped together, because they share scenes and weather
# arm: (column of baseline_sources.csv, before window, after window); windows include both end dates
PLANS = {
    'interim': dict(main=('interim_list', '2026-04-01', '2026-08-31', '2027-04-01', '2027-08-31'),
                    placebo=('interim_placebo_list', '2025-04-01', '2025-08-31', '2026-04-01', '2026-08-31')),
    'final': dict(main=('final_list', '2026-11-26', '2027-03-31', '2027-11-26', '2028-03-31'),
                  placebo=('final_placebo_list', '2025-11-26', '2026-03-31', '2026-11-26', '2027-03-31')),
}
CUTS = dict(interim_list='2026-04-01', interim_placebo_list='2025-04-01', final_list='2026-11-26',
            final_placebo_list='2025-11-26')


def arm(tab, ids, a, b, c, d, look=capable, hit=high, size=CELL, chance=False):
    """Per source: (cell, before looks, before highs, after looks, after highs), sources with looks on both sides only."""
    out = []
    for i, rate in ids.items():
        r = [(l['day'], pod(rate, l['q50']) if chance else hit(l)) for l in tab.get(i, ()) if look(l, rate)]
        x = [h for t, h in r if a <= t <= b and h is not None]
        y = [h for t, h in r if c <= t <= d and h is not None]
        if x and y:
            lon, lat = map(float, i.split('_'))
            out.append(((math.floor(lon / size), math.floor(lat / size)), len(x), sum(x), len(y), sum(y), i))
    return out


def cells(rows):
    """Sum per cell: weight, weighted before share, weighted after share. Weight is n1*n2/(n1+n2)."""
    c = collections.defaultdict(lambda: [0.0, 0.0, 0.0])
    for k, n1, h1, n2, h2, *_ in rows:
        w = n1 * n2 / (n1 + n2)
        c[k][0] += w
        c[k][1] += w * h1 / n1
        c[k][2] += w * h2 / n2
    return dict(c)


def fall(c):
    """Change in the high-detection share, after minus before (negative is a fall), and the before share."""
    w = sum(v[0] for v in c)
    return ((sum(v[2] for v in c) - sum(v[1] for v in c)) / w, sum(v[1] for v in c) / w) if w else (0.0, 0.0)


def stat(x, y):
    """Difference of the two weighted mean changes over its standard error (a small floor avoids division by zero)."""
    out, var = [], 0.0
    for c in (x, y):
        w = sum(v[0] for v in c)
        m = sum(v[2] - v[1] for v in c) / w
        var += sum((v[2] - v[1] - v[0] * m) ** 2 for v in c) / w ** 2 * len(c) / max(1, len(c) - 1)
        out.append(m)
    return (out[0] - out[1]) / math.sqrt(var + 1e-4)


def shuffle_test(main, placebo, n=20000, seed=20261225):
    """One-sided p that main falls more than placebo: cells are dealt at random to the two arms, sizes kept."""
    rnd = random.Random(seed)
    x, y = list(main.values()), list(placebo.values())
    obs, z, hit = stat(x, y), x + y, 1
    for _ in range(n):
        rnd.shuffle(z)
        hit += stat(z[:len(x)], z[len(x):]) <= obs + 1e-12
    return fall(x)[0] - fall(y)[0], hit / (n + 1)


def paired_test(main, placebo, n=20000, seed=20261225):
    """Primary test since the amendment of 25 December 2026. One-sided p that main falls more than placebo.

    A cell's main and placebo changes share a window of looks, so they stay together: each cell's whole
    contribution to the difference, measured against the pooled mean change, gets one random sign."""
    rnd = random.Random(seed)
    w = [sum(v[0] for v in c.values()) for c in (main, placebo)]
    pooled = sum(v[2] - v[1] for c in (main, placebo) for v in c.values()) / sum(w)
    part = lambda c, k, i: (c[k][2] - c[k][1] - c[k][0] * pooled) / w[i] if k in c else 0.0
    u = [part(main, k, 0) - part(placebo, k, 1) for k in sorted(set(main) | set(placebo))]
    obs = sum(u)
    hit = 1 + sum(sum(q if rnd.random() < .5 else -q for q in u) <= obs + 1e-12 for _ in range(n))
    return fall(main.values())[0] - fall(placebo.values())[0], hit / (n + 1)


def flip_test(c, n=20000, seed=20261225):
    """One-sided p for a fall in one arm alone, swapping before and after cell by cell (exact if 14 cells or fewer)."""
    rnd, v = random.Random(seed), [x[2] - x[1] for x in c.values()]
    k, obs = len(v), sum(x[2] - x[1] for x in c.values())
    if k <= 14:
        t = [sum(-q if (j >> i) & 1 else q for i, q in enumerate(v)) for j in range(2 ** k)]
        return sum(q <= obs + 1e-12 for q in t) / len(t)
    return (1 + sum(sum(q if rnd.random() < .5 else -q for q in v) <= obs + 1e-12 for _ in range(n))) / (n + 1)


def boot(main, placebo=None, n=4000, seed=1):
    """90% interval for the change in main, or for main minus placebo, resampling cells (both arms of a cell together)."""
    rnd, v = random.Random(seed), []
    placebo = placebo or {}
    keys = sorted(set(main) | set(placebo))
    while len(v) < n:
        k = rnd.choices(keys, k=len(keys))
        x, y = [main[i] for i in k if i in main], [placebo[i] for i in k if i in placebo]
        if x and (y or not placebo):
            v.append(fall(x)[0] - (fall(y)[0] if y else 0))
    v.sort()
    return v[int(.05 * n)], v[int(.95 * n)]


def listed(F, col, china=True):
    return {r['id']: float(r[col]) for r in F if r[col] and (r['country'] == 'China') == china}


def describe(name, rows, tab, ids, w):
    c = cells(rows)
    f, b = fall(c.values())
    print(f'  {name}: {len(ids)} listed, {len(rows)} with capable looks both sides, {len(c)} cells, '
          f'{sum(r[1] for r in rows)} looks before, {sum(r[3] for r in rows)} after')
    if rows:
        rates = lambda a, z: [l['rate'] for i, q in ids.items() for l in tab.get(i, ()) if capable(l, q) and high(l) and a <= l['day'] <= z]
        x, y = rates(*w[:2]), rates(*w[2:])
        print(f'    share of looks at or above {TH:.0f} kg/h: {b:.3f} before, {b + f:.3f} after; change {f:+.3f}'
              f' ({100 * f / b if b else 0:+.0f}%)')
        if x and y:
            print(f'    median rate when at or above: {statistics.median(x):.0f} before, {statistics.median(y):.0f} after')
        on = [r for r in rows if r[1] >= 3 and r[2] / r[1] >= .5 and r[3] >= 3]
        off = [r for r in on if r[4] == 0]
        print(f'    switched off (at least half of 3+ looks before, none of 3+ after): {len(off)} of {len(on)}')
    return c


def test(cache, plan, windows=None):
    D = Data(cache)
    F = frozen()
    tab = D.table(F)
    plan = PLANS[plan]
    if windows:
        plan = dict(plan, main=(plan['main'][0],) + tuple(windows))
    print('catalogue pulled', D.pulled)
    ids = {a: listed(F, plan[a][0]) for a in plan}
    away = {a: listed(F, plan[a][0], False) for a in plan}
    cover = []
    for a in plan:
        for s, e in (plan[a][1:3], plan[a][3:5]):
            q = [l['q50'] is not None for i in ids[a] for l in tab.get(i, ())
                 if l['plat'].startswith('Tanager') and l['clear'] and s <= l['day'] <= e]
            cover.append(sum(q) / len(q) if q else 1.0)
    fallback = min(cover) < .9
    print(f'lowest share of clear Tanager looks with a detection model in the four windows: {min(cover):.3f}'
          + (' (below 0.9: the primary uses all clear looks)' if fallback else ''))
    strict = lambda l, q: capable(l, q, .9)
    fixed = lambda l, q: capable(l)
    clear = lambda l, q: l['plat'].startswith('Tanager') and l['clear']
    anyp = lambda l: int(l['plume'])
    asno = lambda l: high(l) or 0
    asyes = lambda l: int(l['plume'] and (l['rate'] is None or l['rate'] >= TH))
    res = {}
    for name, look, hit in (('PRIMARY', clear if fallback else capable, high), ('capable looks', capable, high), ('looks with a 90% chance or better', strict, high),
                            (f'looks with an even chance at {TH:.0f} kg/h', fixed, high), ('all clear looks', clear, high),
                            ('any published plume', capable, anyp), ('plumes without a rate counted below', capable, asno),
                            ('plumes without a rate counted above', capable, asyes),
                            ('Tanager 1 only', lambda l, q: capable(l, q) and l['plat'] == 'Tanager-1', high),
                            ('CONTROL, coal sources outside China', clear if fallback else capable, high)):
        r = {a: arm(tab, (away if name[0] == 'C' else ids)[a], *plan[a][1:], look=look, hit=hit) for a in plan}
        if name[0] in 'PC':
            print(name)
            c = {a: describe(a, r[a], tab, (away if name[0] == 'C' else ids)[a], plan[a][1:]) for a in plan}
        else:
            c = {a: cells(r[a]) for a in plan}
        if not c['main'] or not c['placebo']:
            print(f'{name}: one arm has no looks yet')
            continue
        d, p = paired_test(c['main'], c['placebo'])
        res[name[:4]] = (d, p, min(len(c['main']), len(c['placebo'])))
        p_old = shuffle_test(c['main'], c['placebo'])[1]
        p1 = flip_test(c['main'])
        lo, hi = boot(c['main'], c['placebo'])
        print(f"{name}: main {fall(c['main'].values())[0]:+.3f}, placebo {fall(c['placebo'].values())[0]:+.3f}, "
              f'difference {d:+.3f} (90% interval {lo:+.3f} to {hi:+.3f}), one-sided p {p:.4f}; main alone p {p1:.4f}; '
              f'p of the test as first written {p_old:.4f}')


    r = {a: arm(tab, ids[a], *plan[a][1:], look=clear if fallback else capable, chance=True) for a in plan}
    g = None
    if r['main'] and r['placebo']:
        g = fall(cells(r['main']).values())[0] - fall(cells(r['placebo']).values())[0]
        print(f'sensitivity guard: placebo-adjusted change in the modelled chance of detection {g:+.3f}')
    if 'PRIM' not in res:
        print('VERDICT: none, an arm has no looks')
        return
    d, p, n = res['PRIM']
    c = res.get('CONT')
    if n < 15 and plan['main'][0] == 'final_list':
        v = 'undecided (fewer than 15 cells in an arm)'
    elif p >= .05:
        v = 'no visible effect'
    elif (c and c[1] < .05 and c[0] <= d) or (g is not None and g <= -.05):
        v = 'doubtful (control outside China or sensitivity guard)'
    else:
        v = 'visible fall, consistent with the standard'
    print('VERDICT:' if plan['main'][0] == 'final_list' else 'INTERIM reading, not the verdict:', v,
          '(NOT PLANNED: windows changed)' if windows else '')


def shared_window_sim(pool, k, kp, f, sims, flips=600, stop_rate=.08, noise=.7):
    """Chance of p < 0.05 for the paired test and for the test as first written, when the placebo after window
    and the main before window are the same looks. Each source has its own high share (Beta(6, 1)), may stop for
    ordinary reasons each year, and each cell-window has weather noise on the log-odds. Looks per cell come from
    the pool of real cells; in the last window a source also stops with chance f."""
    rnd, new, old = random.Random(11), 0, 0
    for s in range(sims):
        main, plc = {}, {}
        for c in range(k):
            eff = [rnd.gauss(0, noise) for _ in range(3)]
            rm, rp = [], []
            for _, n1, _h1, n2, _h2, _i in rnd.choice(pool):
                p, on = rnd.betavariate(6, 1), [1, 1, 1]
                if rnd.random() < stop_rate:
                    on[1] = on[2] = 0
                if rnd.random() < stop_rate or rnd.random() < f:
                    on[2] = 0
                ns = (n1, n2, rnd.choice(rnd.choice(pool))[3])
                h = [sum(rnd.random() < on[t] / (1 + (1 - p) / p * math.exp(-eff[t])) for _ in range(ns[t]))
                     for t in range(3)]
                rp.append((c, ns[0], h[0], ns[1], h[1]))
                rm.append((c, ns[1], h[1], ns[2], h[2]))
            main.update(cells(rm))
            if c < kp:
                plc.update(cells(rp))
        new += paired_test(main, plc, n=flips, seed=s)[1] < .05
        old += shuffle_test(main, plc, n=flips, seed=s)[1] < .05
    return new / sims, old / sims


def power(cache, sims=300):
    """The placebo year as it stands, and the chance of a one-sided p below 0.05 when a share f of sources stops."""
    D = Data(cache)
    F = frozen()
    tab = D.table(F)
    pl = PLANS['interim']['placebo']
    ids = listed(F, pl[0])
    base = arm(tab, ids, *pl[1:])
    print('INTERIM PLACEBO, April to August, 2025 against 2026')
    c = describe('placebo', base, tab, ids, pl[1:])
    print('    p for a fall, placebo alone', round(flip_test(c), 3))
    for size in (.1, .25, .5, 1):
        k = cells(arm(tab, ids, *pl[1:], size=size))
        v = [boot(k)]
        print(f'    cells of {size} degree: {len(k)}, 90% interval of the change {v[0][0]:+.3f} to {v[0][1]:+.3f}')
    n26 = arm(tab, listed(F, 'interim_list'), '2026-04-01', '2026-08-31', '2026-04-01', '2026-08-31')
    print(f'    interim main arm so far: {len(n26)} sources, {len(cells(n26))} cells, {sum(r[1] for r in n26)} looks in April to August 2026')
    n27 = arm(tab, listed(F, 'final_placebo_list'), '2025-11-26', '2026-03-31', '2025-11-26', '2026-03-31')
    print(f'    winter 2025-26, final placebo list: {len(n27)} sources, {len(cells(n27))} cells, {sum(r[1] for r in n27)} looks')
    rnd = random.Random(7)
    by = collections.defaultdict(list)
    for r in arm(tab, listed(F, 'interim_list'), *pl[1:]):   # a larger pool of cells over the same two years
        by[r[0]].append(r)
    keys = sorted(by)
    print('POWER WITH THE SHARED WINDOW (amendment of 25 December 2026): paired test, then the test as first written')
    pool = [by[k] for k in sorted(by)]
    for label, k, kp in (('interim', 27, 10), ('final', 26, 26), ('final with twice the cells', 52, 52)):
        for f in (0, .1, .17, .25, .36, .5):
            a, b = shared_window_sim(pool, k, kp, f, 2000 if f == 0 else 1000)
            print(f'  {label} ({k} and {kp} cells), f={f:.2f}: {a:.3f}, {b:.3f}', flush=True)
    a, b = shared_window_sim(pool, 26, 26, 0, 2000, noise=0)
    print(f'  final (26 and 26 cells), f=0.00, no weather noise: {a:.3f}, {b:.3f}', flush=True)
    a, b = shared_window_sim(pool, 26, 26, 0, 2000, stop_rate=0, noise=0)
    print(f'  final (26 and 26 cells), f=0.00, no weather noise, no ordinary stops: {a:.3f}, {b:.3f}', flush=True)
    print('POWER, arms drawn independently (as first written; it ignores the shared window): cells redrawn from the 2025-to-2026 pool for both arms; in the main arm each source stops with chance f')
    one = arm(tab, ids, *pl[1:3], *pl[1:3])
    k0 = len(cells(base))
    keep = k0 / len(cells(one))
    print(f'    of the {len(cells(one))} placebo cells looked at in 2025, {k0} were looked at again in 2026; cells in the pool: {len(keys)}')
    m0, w0 = round(len(cells(n26)) * keep), round(len(cells(n27)) * keep)
    for label, km, kp in (('interim, October 2027', m0, k0), ('final, May 2028', w0, w0),
                          ('final with twice the cells', 2 * w0, 2 * w0)):
        for f in (0, .1, .17, .25, .36, .5, .75):
            win, eff = 0, []
            for s in range(sims):
                A, B = {}, {}
                for arm_, stop, k in ((A, f, km), (B, 0, kp)):
                    for n in range(k):
                        arm_.update(cells([(n, a, b, c_, 0 if rnd.random() < stop else d)
                                           for _, a, b, c_, d, _i in by[rnd.choice(keys)]]))
                d, p = shuffle_test(A, B, n=400, seed=s)
                win += p < .05
                eff.append(d)
            print(f'  {label} ({km} and {kp} cells), f={f:.2f}: mean difference {statistics.mean(eff):+.3f}, power {win / sims:.2f}', flush=True)


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('cmd', choices=['pull', 'build', 'freeze', 'test', 'power'])
    a.add_argument('--cache', required=True)
    a.add_argument('--plan', choices=list(PLANS), default='interim')
    a.add_argument('--windows', nargs=4, metavar='DATE', help='before start, before end, after start, after end (main arm)')
    o = a.parse_args()
    if o.cmd == 'test':
        test(o.cache, o.plan, o.windows)
    else:
        dict(pull=pull, build=build, freeze=freeze, power=power)[o.cmd](o.cache)
