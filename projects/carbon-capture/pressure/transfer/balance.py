"""Dry endpoint energy closure as a function of effective incremental heat capacity."""
from pair import H,L,TH,TC,Q,G,enthalpy
from price import price

equal=(enthalpy(H,TH)-enthalpy(L,TC))/(TH-TC)

if __name__=='__main__':
    print('gas enthalpy difference, effective Cp equalizing reaction heat, maximum Cp before cold pinch',
          (TH-TC)*equal,equal,G/(Q*(TH-TC)))
    for c in [0.,.001,.002,.005,.01,.02,equal]:
        for f in ([0.,.001,.0023,.003,.004] if c==0. else [0.,.001]):
            print('effective increment kJ/mol/K',c)
            try: price(f,c_ads=c)
            except ValueError as e: print('blocked',e)
