"""Add finite-approach hot product gas side heaters to the fugacity-law case."""
from price import price, weights

def plan(data):
    return [tuple(t+273.15 for t in item) for item in data]

if __name__=='__main__':
    for spec in [[(90,145,100)],[(115,145,120),(95,120,100)],[(125,145,130),(105,130,110),(90,110,95)]]:
        print('schedule',spec)
        for f in [0.,.001,.002,.003,.004]:
            try:
                rs=price(f,c_ads='law',feeds=plan(spec))
                print('mean boost, boost UA, low trim, min approach',
                      *(round(sum(w*r[k] for w,r in zip(weights,rs)),6)
                        for k in ['extra_q','extra_u','low_gap','dt']))
            except ValueError as e: print('blocked',f,e)
