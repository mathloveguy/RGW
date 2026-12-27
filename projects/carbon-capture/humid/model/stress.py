"""Reproduce selected grid refinements, kinetic, isostere and field-feed stresses."""
from sweep import Bed, Release, replace, write, HERE
from front import saturation


def variants():
    # Each hypothesis is tested at the original point and independent cost candidates.
    refs = [(9,140,2862), (11,135,11448), (15,140,11448), (19,145,11448), (25,140,11448)]
    for bar, temp, ua in refs:
        c = Bed(ua=ua)
        r = Release(bar=bar,temp=temp)
        yield 'anchor',c,r
        yield 'gas_left',c,replace(r,void=2.125)
        yield 'pressure_plus_16pct',c,replace(r,bar=bar*1.16)
        yield 'Sips',c,replace(r,anchor=0)
        yield 'anchor_120',c,replace(r,anchor=120)
        for h in (50,85):
            yield f'heat_{h}',c,replace(r,iso=h)
        for hw in (46,48):
            yield f'water_{hw}',replace(c,hw=hw),r
        yield 'slow_water',replace(c,kw=.001),r
        yield 'fast_water',replace(c,kw=.1),r
        yield 'water_affinity',replace(c,wet_shift=2.5),r
        yield 'strong_hot',c,replace(r,co_shift=1.5)
        yield 'strong_both',replace(c,cold_shift=1.5),replace(r,co_shift=1.5)
        yield 'strong_all',replace(c,cold_shift=1.5,wet_shift=2.5),replace(r,co_shift=1.5)
        yield 'warm',replace(c,cold=318.15),r
        yield 'dry',replace(c,water=0.,co2=c.co2/(1-c.water)),r
        yield 'slow_pore',replace(c,porosity=.25),r
        yield 'fast_pore',replace(c,porosity=.75),r
        yield 'small',replace(c,diameter=.00035),r
        yield 'large',replace(c,diameter=.00070),r
        yield 'high_capture',replace(c,goal=.96),r
        yield 'reserve_purge',replace(c,goal=.98),r
        yield 'isothermal',replace(c,ua=-1),r
        yield 'adiabatic',replace(c,ua=0),r
    for water in (.01,.013,.02,.03,.04):
        c = Bed(water=water,co2=.3075*(1-water)/(1-.0595))
        yield f'kiln_{100*water:g}pct',c,Release()
    # Other feeds after cooling to 40 C. Not interchangeable with the target.
    for co2, water in ((.18,.02),(.22,.04),(.18,.11),(.18,.15),(.18,.18)):
        y = min(water,saturation(313.15))
        c = Bed(co2=co2*(1-y)/(1-water),water=y)
        for ua in (2862,11448):
            yield f'other_{co2:g}_{water:g}',replace(c,ua=ua),Release()
    for bar,temp,ua in refs[:3]:
        for n,dt in ((24,2.),(96,.5),(192,.25)):
            yield 'resolution', Bed(ua=ua,cells=n,dt=dt), Release(bar=bar,temp=temp)
    for bar,temp,ua in refs[:3]:
        yield 'tight_root',Bed(ua=ua),Release(bar=bar,temp=temp)


if __name__ == '__main__':
    write(HERE/'stress.csv',variants())
