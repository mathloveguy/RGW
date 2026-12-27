"""Independent seven-module cost and pressure check using the stated membrane outputs."""
from math import pi,sqrt,log,exp,ceil
from statistics import mean
from pathlib import Path
import csv,sys

root=Path(sys.argv[1])
def row(f,**where):
    with (root/'results'/(f+'.csv')).open() as file:
        return next(r for r in csv.DictReader(file) if all(r[k]==str(v) for k,v in where.items()))

r=row('candidate',case='screen')
w=row('bores',case='fixed',limit=30.0,mixed=True)
N=7
R=.008314462618
M=44.0095
annual=1181467*.95*.85
flow=annual/7446
K=flow*1e6/(M*3600)
annual_rate=(.0884+(11089624+3548680*1.25+5323019)/671212000)/annual
cool=((674328+581474)/annual+2000*.06728/flow)*flow/585
electric=.06728+.0036*cool
up=1.18*1.48*1.10
# Membrane geometry and loss inputs from the 1,024 interval calculation.
fa,pa=13393.375506538214,163.17994153716683
xf,xp=.010914958171040262,.00034657981634402663
fco,pco=.00025118162830455834,.0006828905942645629
fl,pl=.000008295290490585172,.00022936748452869618
C=.3075*.95
rich=C+pco+pl
residual=.3075-fl-fco-rich
heel=(.633+residual)*.002/.998
gross=rich/C
z=.0352
incoming=xf+rich*z+heel
feed=K/C*(.633+.3075-fl-fco+rich*z+heel)*R*307.15/100
tail=K/C*(.633+residual+heel)*R*307.15/100
assert abs(float(w['inlet'])-feed)<1e-8 and abs(float(w['exit'])-tail)<1e-8
assert abs((feed-tail)*100/(R*307.15)-K*gross*(1+z))<1e-8
L=R*307.15*418.15/111
hc=hw=0.
i=0
for j in (14,27,39,49,58,66,73,79,84,88,92,95):
    co=.3075-fl-fco-rich*j/95
    wat=heel+rich*z*(95-j)/95
    allgas=co+wat+.633
    hc+=(j-i)/95*L*log(57.65985*allgas/(.81*co))
    hw+=(j-i)/95*max(47,L*log(1.78390*allgas/(.81*wat)))
    i=j
v=.02
q=2.42
dc=2.0473877388-100/(8.314462618*307.15*(1+z))
swing=q+dc*v
usable=3*(1-.9**30)/(1+.9**30)
def tau(t):
    return .000525**2/(30*4.11e-12*sqrt(t))+exp(23.21/R*(1/t-1/318))/.0136
ta,td=float(r['ta']),float(r['td'])
cycle_swing=usable/(1+1/(exp(ta/tau(307.15))-1)+1/(exp(td/tau(418.15))-1))
assert abs(cycle_swing-swing)<1e-8
rec=float(r['rec'])
massflow=K*gross/q
cp=1.5*massflow
cold=1.5/log(4/2.5)
hot=6.04
rx=massflow*swing*(hc+z*hw)
dt=111*(1-rec)
recover=cp*rec/(1-rec)
trim=cp*log((hot+dt)*(cold+dt)/(cold*hot))
UA=recover+trim+rx*(1/hot+1/cold)
heat=(rx+cp*dt)*.0036/flow
mass=(ta+td)*massflow+(2*recover+trim)*1000/143.1
period=mass/massflow
assert abs(mass-float(r['mass']))<.001
assert abs(UA-float(r['UA']))<.001
assert abs(heat-float(r['heat_GJ']))<1e-8
ads,des=int(N*ta/period),int(N*td/period)
assert (ads,des)==(3,2)
assert min(cold*ads,hot*des)*mass*.1431/N>=rx
print('gross, water, thermal',gross,heel,hc,hw,rx,heat,UA)
print('swing incl. refill, kg, seconds, hot count, time margin',swing,mass,period,N*td/period,td*N/2-period)

# Enumerate *every* multiset cheaper than the best feasible one-size fleet.
diam=(150,201,252,303,334,385)
length=(559,660,787,838,889,991)
cv=(4500,8900,14500,22000,28000,39000)
price=lambda b:b*558.306/453+7000*308.903/339.778
usd=tuple(map(price,(2332,3478,5605,8472,11784,16804)))
torque=(1100,2000,3600,5600,8000,11000)
area=[pi*(i/2000)**2 for i in diam]
G=[1/sqrt(6.89476/(c*.0000630902)**2+.25/a**2) for c,a in zip(cv,area)]
def select(rate):
    q=rate/ads
    best=min(ceil(q/(a*30))*u for a,u in zip(area,usd))+1e-4
    winner=()
    def visit(i,counts,bill,conductance,peak):
        nonlocal best,winner
        if bill>best:
            return
        if i<0:
            if conductance and q*peak<=30*conductance:
                best=bill
                winner=(counts,(q/conductance)**2,q*peak/conductance)
            return
        for k in range(int((best-bill)/usd[i])+1):
            visit(i-1,(k,)+counts,bill+k*usd[i],conductance+k*G[i],
                  max(peak,G[i]/area[i]) if k else peak)
    visit(5,(),0,0,0)
    return winner
f,df,vf=select(feed)
e,de,ve=select(tail)
eq=(feed*df*1.29891+tail*de*1.11679)/72.07921
combined=[a+b for a,b in zip(f,e)]
def total(items):
    return N*sum(u*k for u,k in zip(items,combined))
faces=total([a*l*.001 for a,l in zip(area,length)])
pipes=total(area)
assert abs(eq-float(w['equivalent_pa']))<1e-7
print('feed and tail sets, peak, dp, area, face',f,e,max(vf,ve),eq,pipes,faces)
assert 7446*3600*30/period<1e6

# Direct billing, without repricing any nominal cold valve.
cost={}
cost['switch']=(total(usd)+N*price(1051))*up*annual_rate+(
    total(torque)+N*600)*pi/(.15*period*1000)*electric/flow
cost['staff']=1066625*1.25/annual
cost['initial']=6*mass*.0656/(1-1.0656**(-30))/annual
cost['later']=cost['initial']*(1.0656**-10+1.0656**-20)
cost['hx']=UA*150*annual_rate
cost['membranes']=(50*fa+200*pa)*annual_rate+10*(fa+pa)*(
    sum(1.0656**-k for k in range(5,30,5)))*.0656/(1-1.0656**-30)/annual
PPI05=mean([157.5,159.6,160.3,161,160.9,161.9,162.8,163.1,163.2,163.5,164.4,164.7])
ratio=.1*65/140
lb=2*ratio*(mass*1.02/1000)/N*(.284/.0254**3)*(1+ratio/2)*(1+.8/3)
mult=exp(log(lb/52000)*(.18255+.02297*log(lb*52000)))
cost['vessel']=N*51375/2*317.907/PPI05*mult*1.18*annual_rate
power=3.54392492/53.55780011*12490/162.862
cost['compression']=power*(.06728+flow*1.1*550*347.150/254.8*2*annual_rate)
steam=327628*1162*1.055056e-6*3/7/flow
cost['heat']=max(0.,heat-steam)*4.61/1.055056
fan=K/C*R*313.15/100/.7/flow
kiln=(.3075*4.8338043+.0595*4.0902706+.6052*3.5056079+.0278*3.5877943)/C/M
drain=.0595-heel-xp-xf-C*.0002/.9998
cond=(44.1373434*drain+.07533*10*(.0595-incoming))/(C*M)
cost['utility']=fan*.06728+cool*(heat+kiln+11.4312874/M+cond+.0036*(power+fan))
water=rx/(995*4.18*1.5)
wc=min(ceil(water/ads/(pi*(d/2000)**2*3))*2*b for d,b in
       ((200,597),(250,982),(300,1690),(400,3835)))*1.1274*255.009/300.275
def utility_bank(density,velocity):
    return min(price(b)*ceil(rx/2110.6/density/des/velocity/(pi*(i*.0254/2)**2))
               for b,i in zip((587,818,1655,2685,4436,6722,8936,13236),(3,4,6,8,10,12,14,16)))
cost['utility_switch']=(wc+utility_bank(2.613,30)+utility_bank(916.07,3))*N*up*annual_rate
cost['extra_pump']=max(0.,water*995*9.80665*20*.3048/800-1310*rx*.0036/585)*electric/flow
for k,u in cost.items():
    if k!='switch':
        assert abs(u-float(r[k]))<1e-7,(k,u,r[k])
bill=sum(cost.values())
assert abs(bill-float(w['adjusted']))<1.e-7
print('switch, total, headroom, installed',cost['switch'],bill,5.84-bill,(5.84-bill)/annual_rate)
bed_dp=(1000-eq)*72.07921/feed
depth=.000525/2*sqrt(.2)
gap=2*depth*v
path=sqrt(bed_dp*mass*v/1000*ads/N*gap**2/(12*17.5e-6*.5*(feed+tail)))
print('mixed dp, length mm, 50% gap share length mm',bed_dp,path*1000,path*1000*.5**1.5)
budget_area=mass/(2*depth*1000)
print('total and spare USD/m2',(5.84-bill+cost['hx'])/(annual_rate*budget_area),
      (5.84-bill)/(annual_rate*budget_area))

# At the stated target, intersect the frozen first-order limit with gas throughput.
# Grant all recycled gas immediately, unlimited heat transfer and no outlet slip.
bedkg=mass/N
feed_co2=100/(R*307.15)*(.3075-fl-fco)/(.633+.3075-fl-fco+rich*z+heel)
feed_area=sum(a*k for a,k in zip(area,f))
Bc=30*feed_area*feed_co2/bedkg
Bd=30*pi*(.0254*4/2)**2*2047.3877388/bedkg
buffer=2.0473877388*v
def least(t,B,H):
    # H is the maximum initial driving capacity before crediting the free gas.
    gap=H-buffer
    threshold=max(gap-B*t,0)/B
    return threshold+t*log(min(B*t,gap)/(H-swing))
for label,t,B,other,tother,hold in (('cold',tau(307.15),Bc,td,tau(418.15),ta),
                                    ('hot',tau(418.15),Bd,ta,tau(307.15),td)):
    H=usable-swing/(exp(other/tother)-1)
    print(label,'B, tau, optimistic and periodic minima, contact',B,t,least(t,B,usable),
          least(t,B,H),hold)
lo,hi=Bc,2*Bc
for _ in range(60):
    b=(lo+hi)/2
    if least(tau(307.15),b,usable)<ta:
        hi=b
    else:
        lo=b
needed=feed_area*hi/Bc
old=N*(sum(u*k for u,k in zip(usd,f))*up*annual_rate+
       sum(u*k for u,k in zip(torque,f))*pi/(.15*period*1000)*electric/flow)
minimum=needed*min(u/a for u,a in zip(usd,area))*N*up*annual_rate
print('least cold feed area, $/t old, new floor, revised floor holding rest fixed',
      needed,old,minimum,bill-old+minimum)
