"""Sorption support limits for separate CO2 pressure cuts at a fixed wet activity."""
from math import log, exp
from contact import report, H, TOP
from weather_io import K, B, G, MC, P_ATM, sat, output

def pressure():
    for r in report():
        if r['dry_Pa']!=42.:
            continue
        t=r['T_C']
        q=r['dry_Toth']
        qw=r['wet_Toth']
        area=H*r['headroom']
        assert area>0 and q>qw
        for pw in (0.,.8*sat(273.15+t)):
            span=log((P_ATM-pw)/TOP)
            cap=min(q-qw,area/span)
            for e in (58.5,85.10):
                base=e*(G+K*log(P_ATM/(TOP+pw)))/1000
                final=e*G/1000
                gain=base-final
                for strokes in (25000,50000,100000):
                    replacement=.30*1000/(strokes*MC)
                    # Minimize the bound over all recovered moles, including low cuts.
                    def bill(m):
                        return base+(replacement-gain*min(m,cap))/m
                    cost=min(bill(cap),bill(q))
                    needed=replacement/(B-final) if final<B else None
                    swing_possible=needed is not None and needed<=q-qw
                    required_area=needed*span if swing_possible else None
                    wlim=r['dry_water_max']-required_area/H if swing_possible else None
                    minimum_strokes=1000*.30/(MC*(B-final)*cap) if final<B else None
                    p0=P_ATM*exp(-(B*1000/e-G)/K) if final<B else None
                    target=(p0-pw) if p0 else None
                    swing=min(q-qw,area/log(target/TOP)) if target and target>TOP else None
                    assert cost>=final+replacement/q and base>B
                    yield dict(T_C=t,dry_Pa=r['dry_Pa'],credited_vapor_Pa=pw,power_USD_MWh=e,
                               strokes=strokes,dry_q=q,wet_q_at_5kPa=qw,assumed_dry_water=r['assigned_dry_water'],
                               area_mol_kg=area,log_span=span,high_equivalent_mol_kg=cap,
                               one_atm_USD_t=final,base_USD_t=base,min_comp_and_media_USD_t=cost,
                               min_strokes_for_5=minimum_strokes,necessary_equivalent_for_5=needed,
                               necessary_area_for_5=required_area,max_dry_water_for_5=wlim,
                               single_cut_min_CO2_Pa_for_power_only=target,max_swing_at_that_Pa=swing)

if __name__=='__main__':
    output('cuts.csv',pressure())
