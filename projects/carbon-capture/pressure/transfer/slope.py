"""Independent Clapeyron check and limiting recuperator without any void occupancy."""
from math import exp, log
from pair import TC,TH,Q,Z,G,CO,R,heats,weights,enthalpy,fh,mol,H,L,fug,V,cp
from steps import Load,ideal_h
from price import contact, gamma,up,down, mass,old, old_t,old_u, media_s,ann_u

def eqp(h,t):
    target=fh/.8*exp(h/(CO.gas_constant()/1000)*(1/TH-1/t))
    p=target
    for _ in range(24):
        p*=target/fug(mol(p,t),t)
    return p

def check():
    error=0.
    for h in heats:
        for t in [TC,350.,380.,TH]:
            p=eqp(h,t)
            n=mol(p,t)
            dp=(eqp(h,t+.002)-eqp(h,t-.002))/.004
            value=t*V/n*dp*100
            expected=h+enthalpy(n,t)-ideal_h(t)
            error=max(error,abs(value-expected))
    assert error<1.e-5,error
    print('max discrepancy between T v dp/dT and h + residual kJ/mol',error)

def zero(N=1024):
    a=Load('law',Q)
    rh=enthalpy(H,TH)-ideal_h(TH)
    rl=enthalpy(L,TC)-ideal_h(TC)
    gh=G-Q*rh
    gl=gh-a.energy(TH)
    hot=TH
    for _ in range(6):
        hot=TH-(gh-a.energy(TH)+a.energy(hot))/cp
    def quadrature(lo,hi,f):
        width=(hi-lo)/N
        return width*sum(f(lo+width*(i+.5)) for i in range(N))
    rec=quadrature(TC,hot,lambda t:(cp+a.cap(t))*cp/(gl+a.energy(t)))
    u_h=quadrature(hot,TH,lambda t:(cp+a.cap(t))/(424.19-t))
    u_l=cp*log(1+gl/(cp*down))
    sec=(2*rec+u_h+u_l)*1000/gamma
    u=rec+u_h+u_l
    for w,h in zip(weights,heats):
        high=Q*(h+47*Z+rh)/up
        low=Q*(h+47*Z+rl)/down
        ta,td=contact(1000*low/gamma,1000*high/gamma,Q/3,cold=TC,hot=TH)
        sec+=w*(ta+td)
        u+=w*(high+low)
    base=old['budgeted']+(sec-old_t)*media_s+(u-old_u)*ann_u
    print('voidless limit, intervals, UArec specific, UA, sec, base',N,rec,u*mass,sec,base)

if __name__=='__main__':
    check()
    zero()
    zero(4096)
