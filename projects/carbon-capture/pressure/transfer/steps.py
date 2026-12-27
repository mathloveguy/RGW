"""Adaptive pressure contacts with an optional quantity D reloaded before the next charge."""
from pair import (L,H,TH,TC,bar,energy,enthalpy,mol,E,cap,step,shift,donor,
                  saturation,Z,Q,G,heats,weights,CO,V,DmolarT_INPUTS)

def ideal_h(t):
    CO.update(DmolarT_INPUTS,L/V,t)
    return CO.hmolar_idealgas()/1000

ideal_c=ideal_h(TC)

class Load:
    """Additional stored energy of the loaded stream over the lean stream."""
    def __init__(self,c,w):
        self.law=c=='law'
        self.w=w
        self.cp=0. if self.law else (c or 0.)*w
    def energy(self,t):
        return self.w*(ideal_h(t)-ideal_c) if self.law else self.cp*(t-TC)
    def cap(self,t):
        if self.law:
            CO.update(DmolarT_INPUTS,L/V,t)
            return self.w*CO.cp0molar()/1000
        return self.cp

def cold(n,t,j,d,add):
    """Determine T_c for E(n,T_h) - E(n-D,T_c) - E_load(T_c) = j."""
    m=n-d
    target=E(n,t)-j
    y=t-(j-enthalpy(n,t)*d)/cap(m,t)
    for _ in range(3 if add.cp or add.law else 2):
        y-=(E(m,y)+add.energy(y)-target)/(cap(m,y)+add.cap(y))
    assert abs(E(m,y)+add.energy(y)-target)<1e-8
    return y

def sensible(n,t1,t0,j,d,add,nq):
    if t0>t1: raise ValueError('crossed hot steps')
    q=E(n,t1)-E(n,t0)
    ua=0.
    for k in range(nq):
        t=t0+(t1-t0)*(k+.5)/nq
        ua+=cap(n,t)*(t1-t0)/nq/(t-cold(n,t,j,d,add))
    return q,ua,min(t1-cold(n,t1,j,d,add),t0-cold(n,t0,j,d,add))

def next_m(n,t,high,head,d):
    """Largest adiabatic discharge until final pressures differ by head."""
    goal=bar(n-d,high)+head
    m=mol(goal,t)
    if m>=n-1e-12: raise ValueError('insufficient pressure even before discharge')
    if n<=L+d+1.e-10: return L+d
    # Donor cools slightly. Compute the buoyancy correction as a fixed point.
    for _ in range(6):
        t2,_=donor(n,t,m)
        m=mol(goal,t2)
    if abs(bar(m,donor(n,t,m)[0])-goal)>1e-6:
        for _ in range(5):
            m=mol(goal,donor(n,t,m)[0])
    return max(L+d,m)

def endpoint(h,d,c_ads):
    """None keeps the original project reaction assumption. Numeric modes close a dry endpoint balance."""
    rx=h+47*Z
    add=Load(c_ads,Q+d)
    if c_ads is None: return add,(Q+d)*rx,(Q+d)*rx
    a=(ideal_h(TH) if add.law else enthalpy(H,TH))-rx
    high=Q*enthalpy(H,TH)+energy(H,TH)-energy(H-d,TH)-(Q+d)*a
    low=Q*enthalpy(L,TC)+energy(L+d,TC)-energy(L,TC)-(Q+d)*a+add.energy(TH)
    return add,high,low

def run(h,head=.001,bias=.5,d=0.,nq=1,return_path=False,c_ads=None,feeds=(),quota=G):
    """Head in bar and D in mol/kg."""
    add,rx_h,rx_l=endpoint(h,d,c_ads)
    gap=quota+Q*(h+47*Z)-rx_h
    j=gap+energy(H,TH)-energy(H-d,TH)-add.energy(TH)
    # Each entry is (switch T, product inlet T, product outlet T) in kelvins.
    todo=list(feeds)
    extra_u=extra_q=0.
    tin=TH
    n=H
    q=u=trans=balance=0.
    dp=dt=adv=wet=1.e6
    path=[]
    while n>L+d+1.e-11:
        switch=step(n,h)
        t=switch+bias
        heat,area,approach=sensible(n,tin,t,j,d,add,nq if n!=H else 8*nq)
        q+=heat
        u+=area
        dt=min(dt,approach)
        while todo and t<=todo[0][0]:
            _,gas_in,gas_out=todo.pop(0)
            boost=Q*(enthalpy(mol(66,gas_in),gas_in)-enthalpy(mol(66,gas_out),gas_out))
            assert boost>0.
            exit_cold=cold(n,t,j,d,add)
            # Charge conservative area at the smallest possible approach.
            assert gas_out>exit_cold
            extra_u+=boost/(gas_out-exit_cold)
            extra_q+=boost
            j+=boost
        high=cold(n,t,j,d,add)
        m=next_m(n,t,high,head,d)
        # If the cold gas at entry would release early, take a smaller contact.
        def clearance(x):
            t_o=donor(n,t,x)[0]
            return step(x-d,h)-cold(x,t_o,j,d,add)
        if clearance(m)<.5:
            a,b=m,n
            if clearance(n)<.5: raise ValueError("insufficient step clearance")
            for _ in range(30):
                trial=.5*(a+b)
                if clearance(trial)<.5: a=trial
                else: b=trial
            m=b
        t2,fh=donor(n,t,m)
        low=cold(m,t2,j,d,add)
        if n-m<1e-12: raise ValueError("stalled pressure transfer")
        assert t2<t and high>low and m<n
        delta=bar(m,t2)-bar(n-d,high)
        if delta<head-1e-6:
            raise ValueError((n,m,head,delta))
        dp=min(dp,delta)
        change=E(n,t)-E(m,t2)
        received=E(n-d,high)-E(m-d,low)+add.energy(high)-add.energy(low)
        assert abs(received-change)<1.e-8
        trans+=change
        balance+=change-fh
        adv=min(adv,t-switch,step(m-d,h)-low)
        wet=min(wet,saturation(low)-Z/(1+Z)*bar(n-d,high))
        tin=t2
        path.append((n,m,t,t2,high,low,delta))
        n=m
        if len(path)>3000: raise ValueError('too many steps')
    if todo: raise ValueError('side heater outside pressure contact range')
    low_gap=j+E(L,TC)-E(n,TC)
    if low_gap<=0: raise ValueError('cold pinch')
    if c_ads is not None:
        assert abs(rx_h+gap-rx_l-low_gap+extra_q-Q*(enthalpy(H,TH)-enthalpy(L,TC)))<1.e-8
    end=shift(n,TC,low_gap)
    heat,area,approach=sensible(n,tin,end,j,d,add,nq*32)
    q+=heat
    u+=area
    dt=min(dt,approach)
    closure=E(H,TH)-E(L,TC)-j-q-trans
    assert abs(sum(row[0]-row[1] for row in path)+L+d-H)<1e-9
    assert abs(closure)<1.e-8 and wet>0
    if return_path: return path
    return dict(count=len(path),ua=u,sensible=q,transfer=trans,balance=balance,
                closure=closure,dp=dp,dt=dt,threshold=adv,dew=wet,tlast=tin,
                low_gap=low_gap,high_gap=gap,extra_u=extra_u,extra_q=extra_q)

def summarize(**kw):
    rows=[run(h,**kw) for h in heats]
    def avg(k): return sum(w*r[k] for w,r in zip(weights,rows))
    print(kw,'counts',*(r['count'] for r in rows))
    print('avg', *(f'{k} {avg(k):.6f}' for k in ('count','ua','sensible','transfer','balance','closure','low_gap','high_gap')))
    print('min',*(f'{k} {min(d[k] for d in rows):.7g}' for k in ('dp','dt','threshold','dew','tlast')))
    return rows

if __name__=='__main__':
    for frac in (0.,.001,.002,.003):
        for head in (.001,):
            summarize(head=head,d=frac*H)
