"""Staggered hot-void tracer and ideal mixed receivers. See MIXING.md."""
import argparse
import csv
import ctypes as ct
import sys
from dataclasses import dataclass
from math import ceil, exp, expm1, fsum

import model
from common import M
from model import Duty, GAS_DENSITY, INERT, Z, arr, layers, prepare, unload
from reproduce import parse
from vessel import CHEAP, LB_M3, MAX_LB, vessel


@dataclass(frozen=True)
class Trace:
    """Packets are (delta CO2, delta inert), mol per kg active in ONE bed."""
    packets: tuple
    slot: float                    # seconds per stagger interval
    unit: float                    # kg active in one bed
    gross: float                   # mol gross CO2 per mol sold
    water_ppm: int                 # assumed sale water fraction in ppmv
    onset: float                   # gross inert/CO2 at the new bed's first delivery
    error: float                   # bound on integrated packet error, mol inert/bed kg

    @property
    def total(self):
        return fsum(v for v, _ in self.packets)

    @property
    def limit(self):
        return (500-self.water_ppm)/(999500*self.gross)

    def ppm(self, ratio):
        """Sale inert ppmv at fixed water and gross CO2 multiplier."""
        r = ratio*self.gross
        return (1e6-self.water_ppm)*r/(1+r)


def incoming(duty_row, input_row, cells=12, steps=1800):
    """After model.load(library), pass two matching CSV DictReader rows."""
    x = parse(input_row)
    water = int(input_row['ppm'])
    void = float(input_row['void'])
    if (input_row['case'] != duty_row['case'] or parse(duty_row) != x
            or float(duty_row['void']) != void or int(duty_row['water_ppm']) != water):
        raise ValueError('Mismatched duties and inputs')
    duty = Duty(supply=22., void=void, product_ppm=water)
    feed, vapour, gross, target = prepare(water)[:4]
    q = float(duty_row['q'])
    slot = x.period/x.beds
    ticks = cells*80
    dt = slot*x.cold_slots/ticks
    heel = void*GAS_DENSITY
    lean = 3/(1+x.drive**(-duty.order))
    tau = float(duty_row['hot_tau'])
    uptake = -expm1(-dt/float(duty_row['cold_tau']))
    _, cfg = layers(x, duty, cells)
    n = len(cfg)
    par = arr([feed, INERT+vapour+Z*(target-feed), Z, uptake, 3., lean,
               heel, slot*x.hot_slots, tau, dt])
    data = arr([a for row in cfg for a in row])
    moles = arr([q/(target*ticks)]*ticks)
    work = (ct.c_double*n)()
    history = (ct.c_double*(3*ticks+n))()
    if not model.run(n, ticks, duty.order, par, data, moles, work, history):
        raise ArithmeticError('No periodic solution')
    loaded = history[3*ticks:]
    if min(loaded) < lean:
        raise ArithmeticError('A cell takes up CO2 during discharge')
    i0 = void*100/(8.314462618*(273.15+x.adsorb))*history[3*ticks-1]*INERT

    def release(t):
        amount = rate = 0.
        for (wt, _, _, _, limit), start in zip(cfg, loaded):
            left = unload(start, lean, t, tau, limit)
            amount += wt*(start-left)
            rate += wt*min(limit, (left-lean)/tau)
        return max(0., amount-heel), rate

    # Resolve the discontinuity at first withdrawal before integrating packets.
    lo, hi = 0., slot
    for _ in range(50):
        mid = (lo+hi)/2
        if release(mid)[0] > 0:
            hi = mid
        else:
            lo = mid
    if abs(hi-float(duty_row['gas_contact_s'])) > 2.e-5:
        raise ArithmeticError('Check the cell count and cold supply')
    starts = [release(hi+j*slot) for j in range(x.hot_slots)]
    onset = i0/heel*fsum(r*exp(-v/heel) for v, r in starts)/fsum(r for _, r in starts)
    packets = []
    last = [release(j*slot)[0] for j in range(x.hot_slots)]
    for t in sorted({slot*j/steps for j in range(1, steps+1)} | {hi}):
        now = [release(t+j*slot)[0] for j in range(x.hot_slots)]
        v = fsum(b-a for a, b in zip(last, now))
        inert = i0*fsum(exp(-a/heel)*(-expm1((a-b)/heel)) for a, b in zip(last, now))
        if v > 0:
            packets.append((v, inert))
        last = now
    # Between switches, bound time variation and then the integrated error
    # from replacing a packet by its throughput-weighted mean. See MIXING.md.
    cap = fsum(r[0]*r[4] for r in cfg)
    slope = i0/heel*(cap/heel+1/tau)
    error = slope*slot/steps*max(v for v, _ in packets)/4
    trace = Trace(tuple(packets), slot, float(duty_row['kg'])/x.beds,
                  gross, water, onset, error)
    # Match the saved cold inventory and close both species over one slot.
    delivered = float(duty_row['delivered'])
    if (abs(trace.ppm(i0/q)-float(duty_row['inert_ppm'])) > .001
            or abs(trace.total-delivered) > 2.e-6
            or abs(fsum(a for _, a in packets)+i0*exp(-trace.total/heel)-i0) > 1.e-10):
        raise ArithmeticError('Tracer closure failed')
    return trace


def peak(trace, h, stages):
    """Peak periodic inert/CO2 for h mol CO2 per bed kg in each ideal stage."""
    if stages not in (1, 2):
        raise ValueError('One or two stages required')
    span = trace.total/h
    gain = -expm1(-span)
    # First pass gives the forced end state from empty tracer. The second
    # starts from the periodic solution and also checks interior maxima.
    a = b = 0.
    for replay in (False, True):
        high = a if stages == 1 else b
        for v, inert in trace.packets:
            u, r = v/h, inert/v
            g = -expm1(-u)
            if stages == 2:
                if replay and a != r:
                    t = 1-(b-r)/(a-r)
                    if 0 < t < u:
                        high = max(high, r+exp(-t)*(a-r))
                b += g*(r-b)+u*exp(-u)*(a-r)
            a += g*(r-a)
            if replay:
                high = max(high, a if stages == 1 else b)
        if not replay:
            a /= gain
            b = (b+span*exp(-span)*a)/gain
    return high


def shells(m3, stages=1):
    """Price equal parallel shells per stage at 66 bar, total gas volume in m³."""
    if not m3:
        return dict(shells=0, lb_each=0., reference_t=0., low_t=0.)
    h = 6.5/140
    pounds = 2*h*LB_M3*m3*(1+.8/3)*(1+h/2)
    n = stages*ceil(pounds/(stages*MAX_LB))
    if pounds/n < 1000:
        return dict(shells=n, lb_each=pounds/n, reference_t='', low_t='')
    cost = vessel(66, m3, n=n, density=1.)
    return dict(shells=n, lb_each=cost['unit_lb'], reference_t=cost['usd_t'],
                low_t=cost['usd_t']*CHEAP)


def receiver(trace, stages):
    mean = fsum(w for _, w in trace.packets)/trace.total
    start = max(w/v for v, w in trace.packets)
    result = dict(stages=stages, water_ppm=trace.water_ppm, mean_inert_ppm=trace.ppm(mean),
                  onset_inert_ppm=trace.ppm(trace.onset), packet_peak_ppm=trace.ppm(start))
    if start == 0:
        hi = guard = 0.
    elif mean >= trace.limit:
        return dict(**result, status='mean fails', guard_ppm='', hold_kmol='', seconds='', co2_t='',
                    m3='', shells='', lb_each='', reference_t='', low_t='')
    else:
        def exceeds(h):
            return peak(trace, h, stages)+2*trace.error/h > trace.limit
        lo, hi = 0., trace.total
        while exceeds(hi):
            hi *= 2
            if hi > 1.e7*trace.total:
                raise ArithmeticError('No practical finite receiver bracket')
        for _ in range(36):
            mid = (lo+hi)/2
            if exceeds(mid):
                lo = mid
            else:
                hi = mid
        guard = trace.ppm(trace.limit)-trace.ppm(trace.limit-2*trace.error/hi)
    hold = hi*stages
    mol = hold*trace.unit
    m3 = mol/(1000*GAS_DENSITY)
    cost = shells(m3, stages)
    return dict(**result, status='sized' if cost['reference_t'] != '' else 'weight too low',
                guard_ppm=guard, hold_kmol=mol/1000, seconds=hold*trace.slot/trace.total,
                co2_t=mol*M/1e6, m3=m3, **cost)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('library')
    parser.add_argument('duties', nargs='?', default='duties.csv')
    parser.add_argument('inputs', nargs='?', default='inputs.csv')
    parser.add_argument('--cells', type=int, default=12)
    parser.add_argument('--steps', type=int, default=1800)
    args = parser.parse_args()
    model.load(args.library)
    with open(args.inputs) as f:
        rows = {r['case']: r for r in csv.DictReader(f)}
    writer = None
    with open(args.duties) as f:
        for y in csv.DictReader(f):
            name = y['case']
            trace = incoming(y, rows[name], args.cells, args.steps)
            for stages in (1, 2):
                row = dict(case=name, cells=args.cells, steps=args.steps,
                           **receiver(trace, stages))
                if writer is None:
                    writer = csv.DictWriter(sys.stdout, row.keys(), lineterminator='\n')
                    writer.writeheader()
                writer.writerow({k: round(a, 9) if isinstance(a, float) else a
                                 for k, a in row.items()})


if __name__ == '__main__':
    main()
