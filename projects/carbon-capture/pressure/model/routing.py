"""Scale utility switching to each duty and active fraction. Compare thermal_paths.py."""
from math import pi, ceil
from functools import lru_cache
from common import FLOW, OWN, ANNUAL
from switching import bank, UPLIFT, POWER, renewal

COLD={200:597,250:982,300:1690,400:3835}
WATER=1.1274*255.009/300.275


@lru_cache(maxsize=80000)
def circuits(duty,ads,des,rise,head,n):
    water=duty/(995*4.18*rise)
    price,mm,branches=min((ceil(water/ads/(pi/4*(d*.001)**2*3))*2*n*usd*WATER,d,
                         ceil(water/ads/(pi/4*(d*.001)**2*3))) for d,usd in COLD.items())
    steam=duty/2110.6
    inlet=bank(steam/2.613/des,2.613,300,'lean',30.,0.)
    drain=bank(steam/916.07/des,916.07,300,'lean',3.,0.)
    hot=n*(inlet[0]+drain[0])
    cost=(price+hot)*UPLIFT*OWN
    drive=max(0.,water*995*9.80665*head*.3048/(1000*.8)-1310*duty*.0036/585)
    return cost,drive*POWER/FLOW
