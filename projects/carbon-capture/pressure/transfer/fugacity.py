"""Apply the stated log-fugacity line as a thermodynamic law between the endpoints."""
from pair import enthalpy,L,H,TH,TC,Q,G,heats,weights
from steps import ideal_h
from price import price

if __name__=='__main__':
    residual_h=enthalpy(H,TH)-ideal_h(TH)
    residual_c=enthalpy(L,TC)-ideal_h(TC)
    delta=ideal_h(TH)-ideal_h(TC)
    print('residual h, hot cold, ideal h increase (kJ/mol)',residual_h,residual_c,delta)
    print('Zero-return hot and cold trim',G-Q*residual_h,G-Q*(residual_h+delta))
    for f in [0.,.0001,.0002,.0003,.0004,.0005,.001]:
        try:
            rows=price(f,c_ads='law')
            for key in ('low_gap','high_gap','reaction','dt','ua'):
                print(key,sum(w*r[key] for w,r in zip(weights,rows)))
        except ValueError as e: print('blocked',f,e)
