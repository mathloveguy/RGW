"""IAPWS SR1-86(1992) pressure correlation. Kelvin and kPa."""
from math import exp, log

def psat(t):
    d=1.-t/647.096
    return 22064.*exp((647.096/t)*(-7.85951783*d+1.84408259*d**1.5-11.7866497*d**3+
                                      22.6807411*d**3.5-15.9618719*d**4+1.80122502*d**7.5))

def heat(t):
    return .008314462618*t*t*log(psat(t+.01)/psat(t-.01))/.02
