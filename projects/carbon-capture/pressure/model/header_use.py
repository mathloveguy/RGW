"""Two common gas headers versus dedicated equalization branches.
This checks flow-time budgets for a density ladder, not thermodynamic feasibility.
"""
from math import log
from switching import PERIOD, EQU, REFERENCE_VOLUME, switching, write, COLD, HOT


def header(steps, dead_s=0., shared=True, density_ratio=66., n=24, life=1000000):
    """Assume isothermal gas transfer at equal density increments and no sorption."""
    gap=(density_ratio-1)/(steps+1)
    receivals=[EQU*log((1+i*gap)/(1+(i-1)*gap)) for i in range(1,steps+1)]
    assert abs(sum(receivals)-EQU*log(density_ratio-gap))<1.e-10
    cycle_slot=PERIOD/n
    slots=2 if shared else steps
    occupied=dead_s*steps/slots/cycle_slot
    # Each event occupies one donor and one receiver. Count all time outside
    # cold and hot contacts as potentially available, even during sensible duties.
    bed_use=2*dead_s*steps/((1-COLD-HOT)*PERIOD)
    pooling=n*(1-COLD-HOT)/2
    result=dict(levels=steps,route='shared' if shared else 'dedicated',
                dead_s=dead_s,ratio=density_ratio,life=life,slots=slots,
                mean_slot_s=cycle_slot*slots/steps,header_dead_fraction=occupied,
                bed_dead_fraction=bed_use,open_equivalent_m3_s=sum(receivals))
    if max(occupied,bed_use)>=1:
        return dict(result,status='no_time',peak_m3_s=None,
                    valves=None,installed=None,replacements=None,usd_t=None)
    # For shared headers assign half the total receiver volume to each.
    # For dedicated lines grant full-time availability to every line even
    # if the combined time among beds would rule it out.
    need=[sum(receivals)/2] if shared else receivals
    rates=[x/(1-occupied) for x in need]
    base=switching(REFERENCE_VOLUME,66,0,units=n,life=life)
    paths=[switching(REFERENCE_VOLUME,66,2 if shared else 1,units=n,life=life,
                     events=steps if shared else 2,equ=q) for q in rates]
    def total(k):
        return base[k]+sum(m[k]-base[k] for m in paths)
    return dict(result,status='overlap_needed' if slots>pooling else 'screened',
                peak_m3_s=max(rates),valves=total('count'),installed=total('installed'),
                replacements=total('replacements'),usd_t=total('usd_t'))


def examples():
    for life in (1000000,210000):
        for dead in (0.,4.):
            for shared in (True,False):
                for k in (1,2,4,8,12,20,24,25,48,100):
                    yield header(k,dead,shared,life=life)


if __name__=='__main__':
    write('header_use.csv',examples())
