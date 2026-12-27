"""Refine the rate-limited 35 m/s cases and calculate missing buffer and purchase limits."""
from common import read,write,OWN, TARGET, FLOW
from retune import solve,link,sys
from peaks import replay
from plant import LIMIT


def trials():
    for fraction,retention,void,seconds,m,s in [
        (.6,1.,.02,1780.,8,640),(.7,1.,.02,1780.,8,640),(.8,1.,.02,1780.,8,640),
        (.7,.99,.02,1780.,8,640),(.7,.95,.02,1780.,8,640),
        (.7,1.,.025,1780.,8,640),(.7,1.,.03,1780.,8,640),
        (.7,1.,.0225,1780.,8,640),(.7,.99,.0225,1780.,8,640),(.7,.95,.0225,1780.,8,640),
        (.7,.97,.02,1780.,8,640),(.7,1.,.02,1780.,14,1120),(.7,1.,.02,1780.,20,1600)]:
        x=solve(ta=seconds*(5/9+.0001),td=seconds*(2/9+.0001),period=seconds,n=9,
                beta=-.2875,slope=.08,retention=retention,throttle=fraction,void=void,
                m=m,s=s,exact=1)
        if not x: continue
        y=replay(x,m,s,35.,retention,throttle=fraction)
        assert abs(y['actual']-x['delivered'])<1.e-5
        budget=(TARGET-y['total'])/OWN
        print(fraction,retention,void,m,y['net'],y['total'],y['buffer_GJ'],flush=True)
        yield dict(throttle=fraction,void=void,room_USD=budget,
               storage_USD_kWh=budget*.0036/y['buffer_GJ'],hot_max_MW=LIMIT*FLOW/3.6,
               service_GJ=x['heat_GJ'],mass_price=x['initial']+x['later'],UA=x['UA'],
               vessel=x['vessel'],media_renewal=x['later'],**y)


if __name__=='__main__':
    link(sys.argv[1])
    write('pulse',trials())
