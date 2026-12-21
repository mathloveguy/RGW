#!/usr/bin/env python3
"""Replay two call rules using EIA day-ahead forecasts. A policy test only."""
import csv
import sys
import numpy as np
from tva_service import panel, blocks, dispatch, OFFERS, ETA


def options(offer, kind, remaining, first):
    yield 0, 0, np.zeros(28)
    for h,d,net in blocks(offer,kind):
        if d <= remaining and h >= first:
            yield h,d,net


def plan(offer, forecast, i_left, c_left, first=0, state=None):
    """Reduce predicted uncovered energy, then peak, then MW-hours shifted.

    Plan each day with a full store, including the four hours after midnight for
    recovery using the same day's 00-04 forecast as a fixed proxy. Apply the
    chosen calls on actual demand with actual state carried across days.
    """
    begin = max(first-1,0)
    if forecast[begin:].max()<=0:
        return 0,0,np.zeros(28),0,0
    profiles = []
    meta = []
    for ih,idur,i in options(offer,"I",i_left,first):
        for ch,cdur,c in options(offer,"C",c_left,first):
            profiles.append(i+c)
            meta.append((idur,cdur,ih,ch))
    net = np.array(profiles)
    total = np.zeros(len(profiles))
    peak = total.copy()
    storage = np.full(len(profiles),offer.mwh if state is None else state,dtype=float)
    for r in (forecast-net).T[begin:]:
        unmet = np.maximum(0, r - np.minimum(offer.mw, storage))
        total += unmet
        peak = np.maximum(peak,unmet)
        storage += ETA*np.clip(-r,0,offer.mw) - np.maximum(0,r-unmet)
        np.clip(storage,0,offer.mwh,out=storage)
    def score(k):
        a,b,i,c = meta[k]
        return round(float(total[k]),6), round(float(peak[k]),6), a*offer.industrial+b*offer.commercial,i,c,a,b
    best = min(range(len(meta)),key=score)
    return meta[best][0],meta[best][1],net[best],*meta[best][2:]


def replay(dates, fc, dem, offer, update):
    sections = []
    i_left, c_left = 96,32
    for winter in [True,False]:
        ids = np.flatnonzero([(d.month in (12,1,2))==winter for d in dates])
        scheduled = np.zeros(24*len(ids)+16)
        state = offer.mwh
        for j,day in enumerate(ids):
            n = 24*j
            later = np.r_[fc[day],fc[day,:4]]+offer.gap
            if not update:
                i,c,net,_,_ = plan(offer,later-scheduled[n:n+28],i_left,c_left)
                scheduled[n:n+28] += net
                i_left -= i
                c_left -= c
                continue
            used_i = used_c = False
            # No midnight starts. At 00:00 the state is available to plan the 01:00 call.
            for h in range(1,24):
                # Decide on a call starting at h one hour in advance. At h-1,
                # only measurements through the hour starting at h-2 are available.
                bias = 0.
                if h>=2:
                    measured = dem[day,h-2]+offer.gap-scheduled[n+h-2]
                    _,state = dispatch([measured],offer,state)
                    bias = dem[day,h-2]-fc[day,h-2]
                if used_i and used_c:
                    continue
                pred = later + bias - scheduled[n:n+28]
                i,c,_,ih,ch = plan(offer,pred,0 if used_i else i_left,0 if used_c else c_left,h,state)
                for kind,start,length in (("I",ih,i),("C",ch,c)):
                    if length and start==h:
                        scheduled[n:n+28] += next(vec for a,b,vec in blocks(offer,kind)
                                                   if (a,b)==(h,length))
                        if kind=="I":
                            i_left -= length
                            used_i = True
                        else:
                            c_left -= length
                            used_c = True
            _,state = dispatch(dem[day,-2:]+offer.gap-scheduled[n+22:n+24],offer,state)
        sections.append(np.r_[dem[ids].ravel()+offer.gap,np.full(16,-1e5)]-scheduled)
    def check(firm):
        short = np.concatenate([dispatch(s-firm, offer)[0] for s in sections])
        return short.sum(),short.max()
    lo,hi = 0.,offer.gap+offer.commercial+offer.industrial
    if check(hi)[1] > 1e-6:
        raise RuntimeError("Invalid bracket")
    # Measure backup for fixed calls after delivery. Supplemental resource may also recharge.
    while hi-lo > 1e-4:
        mid = (lo+hi)/2
        if check(mid)[1] > 1e-7:
            lo = mid
        else:
            hi = mid
    total,peak = check(0.)
    return round(hi,3),round(total,3),round(peak,3),96-i_left,32-c_left


def main():
    w = csv.writer(sys.stdout,lineterminator="\n")
    w.writerow(["fy","offer","policy","firm_mw","uncovered_mwh","max_uncovered_mw","industrial_h","commercial_h"])
    for fy,dates,fc,y in panel():
        for key in ("320","500","500-long","900-only","full-1000","full-1500","full-1500-long"):
            for update in (False,True):
                w.writerow([fy,key,"1h" if update else "DA",*replay(dates,fc,y,OFFERS[key],update)])
            sys.stdout.flush()


if __name__=="__main__":
    main()
