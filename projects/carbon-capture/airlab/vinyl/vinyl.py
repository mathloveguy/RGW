"""Four-amine PPVAm screen. Run python3 -B vinyl.py. Standard library only."""
from math import exp, log, sqrt

h, tmc, frame = .95, .01, .04               # per original repeat, per dry kg
mass = h*.043069 + (1-h)*.071078 + tmc*(.26548-3*.03646)
n = (1-frame)/1.03/mass                     # mol repeat per kg, GO at 3% of polymer
free = h - 3*tmc
nvf, base, linker = n*.071078, n*(h+3*tmc)*.040, n*tmc*.26548
formate, salt, water = n*h*.068009, n*3*tmc*.05844, n*3*tmc*.01802
go = n*mass*.03
assert abs(nvf+base+linker+frame+go-1-formate-salt-water) < 1e-10
print("NVF NaOH TMC GO frame kg", nvf, base, linker, go, frame)
print("formate NaCl water kg", formate, salt, water, "repeats and active N", n, n*free)

# Opposed chain positions are independently usable with probability r.
# A carbon excludes two neighboring positions. Average over frozen run lengths.
def capacity(r):
    return n/2 * r*r/(1+r)


def uptake(r, z):
    prev = last = total = 0.
    ratio = 1.                             # Z_1/Z_0
    for k in range(2, 250):                # omitted tail < 1e-14 mol/kg here
        ratio = 1+z/ratio
        prev, last = last, (last+(ratio-1)*(1+prev))/ratio
        total += r**k*last
    return n/2 * (1-r)**2 * total


def root(fn, hi=1.):
    lo = 0.
    assert fn(lo) <= 0 <= fn(hi)
    for _ in range(38):
        mid = (lo+hi)/2
        if fn(mid) < 0:
            lo = mid
        else:
            hi = mid
    return hi


r0 = free**2
p, R, T = 40.935, 8.314462618, 298.15
x = 1.08/.071078
print("Graft ceiling, registered ceiling", x/(1+x*.043069)/4, capacity(r0))
designs = [(7269,2.51146,.47990,6.973,5.295,107.15,89.60),
           (218,2.36134,1.61698,9.708,9.453,114.51,85.70)]
for code,q,W,half,time,H,hot in designs:
    # Solve the capacity and half-pressure constraints together.
    def Kfit(r):
        return root(lambda z: uptake(r,z)-capacity(r)/2,10)/half
    g = root(lambda u: uptake(r0*u,Kfit(r0*u)*p)-q)
    r = r0*g
    K = Kfit(r)
    full = uptake(r0,K*p)
    assert abs(uptake(r,K*p)-q)<1e-8
    graft = .071078 * (4*q)/(1-.043069*4*q)
    print(code,"min graft, K, aligned q, g, M",
          graft,K,full,g,capacity(r),"q at g=.85, .50",uptake(.85*r0,K*p),uptake(.50*r0,K*p))
    print("W/N, H2O mass fraction on nonframe", W/(n*free), W*.018015/(1-frame))
    # Isolated waters that each exclude a random free amine during CO2 uptake.
    print("Max blocking H2O at dry alignment 1 and .95",
          *(n*free*(1-sqrt(g/align)) for align in [1.,.95]))
    # Extra TMC changes both the site count and the dry repeat mass.
    def q_linker(dose, geom):
        repeat = mass+(dose-tmc)*(.26548-3*.03646)
        return uptake(geom*(h-3*dose)**2,K*p)*mass/repeat
    max_tmc = root(lambda dose: q-q_linker(dose,1.), .10)
    g2 = root(lambda u: q_linker(.02,u)-q)
    print("TMC ceiling at full alignment and g_min at .02 TMC",max_tmc,g2)
    for temp in [60.,hot]:
        slope = (1/T-1/(temp+273.15))/R
        z10 = root(lambda z: uptake(r,z)-.10*q)
        residual = uptake(r,K*1500*exp(-1000*H*slope))
        print(temp,"C residual, kJ/mol for 90% release",residual,log(K*1500/z10)/(1000*slope))
    # Constant pressure-driven mobility in a planar ligament, exposed both sides.
    for barrer in [1.6,25.1]:
        d = sqrt(32*3.348e-16*barrer*p*time*60/(1200*q/(1-frame)))
        print(barrer,"Barrer max full thickness um",d*1e6)

# For costing, grant total release of the 218 loading.
q = next(t[1] for t in designs if t[0]==218)
solid, void = (1-frame)/1.20, formate/1.92    # L/kg, no shrinkage
print("void fraction, salt gap um at 0.30 um wall",void/(void+solid),.30*void/solid)
gap, wall, length, speed = .00050,.000080,.006498,.09423
face = length*1000/(solid+void)*wall/(wall+gap)
dp = 12*1.85e-5*length*speed*(gap+wall)/gap**3
gas, recovery, molmass = p/(R*T), .765, .0440095
fan = dp*1000*85.10/(3.6e9*.65*gas*recovery*molmass)
fill = face*q/(speed*gas*recovery)
life = 5*365*86400*.90/(fill+1800)
cycles = min(16000, life)
output = q*molmass*cycles/1000              # tonnes CO2 per dry kg
budget = (5-fan)*output
other = base*.75 + linker*10 + go*20 + frame*3 + (formate+salt)*.10 + 1.50
price = (nvf*4.30+other)/.90
print("face kg/m², Pa, fill s, cycles in 5y, fan USD/t",face,dp,fill,life,fan)
print("medium USD/kg, affordable finished and NVF USD/kg",price,budget,(.90*budget-other)/nvf)
print("medium + fan USD/t, minimum full cycles",price/output+fan,price*cycles/budget)
print("wet proxy mol/kg and water heat GJ/t",.078*(1-frame)/.018015,
      .078*(1-frame)/.018015*40/(q*molmass*1000))
