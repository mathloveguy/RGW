"""Independent 500 MW replay. Read shared data and schedules only."""
import csv
from collections import defaultdict
from datetime import date
from pathlib import Path
from itertools import product
from fractions import Fraction
import numpy as np

ROOT = Path(__file__).resolve().parent
def rows(filename):
    with (ROOT / filename).open() as source:
        return list(csv.DictReader(source))

def shapes():
    days = defaultdict(lambda: defaultdict(list))
    for r in rows("tva_peak.csv"):
        dt = date.fromisoformat(r["day_ct"])
        fiscal = dt.year + (dt.month > 9)
        days[fiscal][dt].append((int(r["forecast_mw"]),int(r["adjusted_mw"])))
    for year, grouped in days.items():
        sections = []
        for winter in [True,False]:
            dates = [d for d in grouped if (d.month in {12,1,2})==winter]
            prop = np.array([grouped[d] for d in dates],dtype=int)
            forecast, actual = prop[:,:,0], prop[:,:,1]
            threshold = int(np.max(actual)) - 800
            sections.append((dates, forecast-threshold, actual-threshold))
        yield year, sections

# Half-MW units, load increases positive after a call.
def profile(which, start, duration):
    vec = np.zeros(28,dtype=int)
    rate = 440 if which == "I" else 180
    vec[start:start+duration] -= rate
    vec[start+duration:start+duration+4] += rate*duration//4
    return vec

def settle(hours, f=0):
    """Exact forward certificate at f/12 MW. Output in 1/240 MWh."""
    e = 480000
    misses = []
    for h in hours:
        gap12 = 6*int(h)-f
        if gap12 > 0:
            deliver = min(gap12*20, e, 120000)
            e -= deliver
            misses.append(20*gap12-deliver)
        else:
            e = min(480000,e+min(-gap12,6000)*17)
    return sum(misses)/240, max(misses,default=0)/240

def witness(year, sections, answer):
    start_to_clock = {"I":(0,24,2,96),"C":(5,20,1,32)}
    hours = {"I":0,"C":0}
    seen = set()
    calls = defaultdict(list)
    for s in answer["calls_day_kind_start_duration"].split():
        day,k,h,d = s.split("/")
        h,d = int(h),int(d)
        t0,t1,dmin,limit = start_to_clock[k]
        assert dmin <= d <= 4 and t0 <= h and h+d <= t1 and (day,k) not in seen
        hours[k] += d
        assert hours[k] <= limit
        seen.add((day,k))
        calls[date.fromisoformat(day)].append((k,h,d))
    f = 935 if year==2023 else 0
    assert abs(float(answer["firm_mw"])-f/12)<1e-6
    for dates, forecast, actual in sections:
        trace = np.r_[2*actual.flatten(),np.full(16,-200000)]
        for j,dt in enumerate(dates):
            for k,h,d in calls.pop(dt,[]):
                assert np.max(actual[j,h:h+d])>0
                trace[24*j:24*j+28] += profile(k,h,d)
        if date(2022,12,23) in dates:
            j = dates.index(date(2022,12,23))
            block = actual[j,17:23].tolist()
            assert block==[620,752,800,727,389,-93]
            relief = []
            for k,h0,h1,d0,must in (("I",0,24,2,18),("C",5,20,1,19)):
                relief.append(max(-int(profile(k,h,d)[17:23].sum())
                                  for d in range(d0,5) for h in range(h0,h1-d+1)
                                  if h<=must<h+d))
            assert relief==[1320,135]
            assert Fraction(sum(block)*2-sum(relief)-4000,12)==Fraction(935,12)
        assert settle(trace,f)==(0.,0.)
    assert not calls

def actions(k):
    h0,h1,d0 = (0,24,2) if k=="I" else (5,20,1)
    yield 0,0
    for start in range(h0,h1):
        for length in range(d0,min(4,h1-start)+1):
            yield start,length

# Sort once so ties after minimizing total uncovered and peak are
# resolved by shifted MWh, industrial start, commercial start, lengths.
pairs = sorted((220*di+90*dc,i,c,di,dc)
               for (i,di),(c,dc) in product(actions("I"),actions("C")))
load_shapes = np.array([profile("I",i,di)+profile("C",c,dc)
                        for _,i,c,di,dc in pairs])
choices = np.array(pairs)
def choose(t, prediction, left_i, left_c, starting):
    if prediction.max()<=0:
        return pairs[0]
    _,ih,ch,di,dc = choices.T
    ix = np.flatnonzero(((di==0)|(ih>=t)) & ((dc==0)|(ch>=t)) &
                         (di<=left_i) & (dc<=left_c))
    # 1/40 MWh inventory, i.e. 0.5 MW times 0.85 roundtrip exactly.
    inventory = np.full(ix.size,starting)
    total, peak = np.zeros_like(ix), np.zeros_like(ix)
    for load in (load_shapes[ix,28-len(prediction):]+prediction).T:
        level = inventory - 20*np.maximum(load,0) + 17*np.clip(-load,0,1000)
        uncovered = np.maximum(np.maximum(0,-level),20*(load-1000))
        inventory = np.minimum(80000,level+uncovered)
        total += uncovered
        peak = np.maximum(peak,uncovered)
    best = np.flatnonzero(total==total.min())
    return pairs[ix[best[np.argmin(peak[best])]]]

def policy(sections, update):
    hi,hc = 96,32
    traces = []
    alerts = {}
    stress = []
    for dates,fc,y in sections:
        net = np.r_[2*y.flatten(),np.full(16,-200000)]
        live = 80000
        for day in range(len(dates)):
            idx = 24*day
            delta = np.r_[net[idx:idx+24]-2*y[day],np.zeros(4,dtype=int)]
            expected = 2*np.r_[fc[day],fc[day,:4]]
            if not update:
                _,i,c,di,dc = choose(0,expected+delta,hi,hc,80000)
                net[idx:idx+28] += profile("I",i,di)+profile("C",c,dc)
                hi -= di
                hc -= dc
                continue
            # No midnight start. At hour t decide on a t+1 start with
            # measurements through t-1 and carried state.
            avail_i, avail_c = hi,hc
            for t in range(24):
                bias = 0 if t==0 else int(2*(y[day,t-1]-fc[day,t-1]))
                look = expected[t:]+delta[t:]+bias
                if t<23 and (avail_i or avail_c):
                    _,i,c,di,dc = choose(t+1,look,avail_i,avail_c,live)
                    changed = np.zeros(28,dtype=int)
                    if t+1==i:
                        avail_i=0
                        hi-=di
                        changed += profile("I",i,di)
                    if t+1==c:
                        avail_c=0
                        hc-=dc
                        changed += profile("C",c,dc)
                    if np.any(changed):
                        alerts.setdefault(str(dates[day]),[]).append(
                            (t+1,di if t+1==i else 0,dc if t+1==c else 0))
                    net[idx:idx+28] += changed
                    delta += changed
                q = int(net[idx+t])
                live = max(0,min(80000,live-20*min(1000,max(0,q))+17*min(1000,max(0,-q))))
        k = int(net.argmax())
        day,hr = divmod(k,24)
        stress.append((int(net[k])/2-500,str(dates[day]),hr,int(y[day,hr]),int(fc[day,hr])))
        traces.append(net)
    profile_all = np.concatenate(traces)
    net_energy, net_peak = settle(profile_all)
    lo,up = -1,2220
    while up-lo>1:
        mid = (lo+up)//2
        if settle(profile_all,6*mid)[1]>0:
            lo=mid
        else:
            up=mid
    # Each firm requirement also follows from a single hourly power bound.
    assert max(0,max(profile_all)-1000)==up
    if update and up>600:
        peak = max(stress)
        print("Extreme net gap, CT date & hour, actual & forecast gaps", peak)
        print("Call starts and industrial/commercial durations", alerts.get(peak[1]))
    return up/2, net_energy, net_peak,96-hi,32-hc

def main():
    saved = {int(r["fy"]):r for r in rows("tva_service.csv") if r["offer"]=="500"}
    policies = {(int(r["fy"]),r["policy"]):r for r in rows("tva_forecast.csv") if r["offer"]=="500"}
    for year, sections in shapes():
        witness(year, sections, saved[year])
        for tag in ("DA","1h"):
            outcome = policy(sections,tag=="1h")
            expected = policies[year,tag]
            original = tuple(float(expected[key]) for key in ["firm_mw","uncovered_mwh","max_uncovered_mw","industrial_h","commercial_h"])
            if outcome != original:
                raise ValueError((year,tag,outcome,original))
            print(year,tag,outcome,"OK")

if __name__=="__main__":
    main()
