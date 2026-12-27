"""Reprice the nine-bed example after limiting instantaneous regeneration heat transfer."""
from retune import link,write,solve,sys
from peaks import replay
from common import read


def run():
    design=read('columns')[-3]
    assert int(design['units'])==9
    for lifetime in (1.,.99,.95):
        for f in (1.,.9,.8,.7,.6,.55,.5,.45):
            # Use the indicated duration on each leg. Adjust inventory to preserve 95% collection.
            x=solve(ta=float(design['ta']),td=float(design['td']),period=1780,n=9,
                    beta=-.2875,slope=.08,retention=lifetime,throttle=f,m=4,s=320,exact=1)
            if not x:
                print('infeasible',f,lifetime,flush=True)
                continue
            for limit in [30.,35.]:
                y=replay(x,4,320,limit,lifetime,throttle=f)
                assert abs(y['actual']-x['delivered'])<2.e-6
                print(lifetime,f,limit,round(y['total'],6),round(y['reaction_peak_MW'],4),flush=True)
                yield dict(throttle=f,**y)


if __name__=='__main__':
    link(sys.argv[1])
    write('pace',run())
