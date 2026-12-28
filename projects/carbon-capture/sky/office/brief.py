"""Render the PDF decision brief. Uses local fonts, no external assets."""
from pathlib import Path
import os, math, csv
from statistics import median
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A4
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'output'/'pdf'
OUT.mkdir(parents=True,exist_ok=True)
def read(name):
    with (ROOT/name).open() as f:return list(csv.DictReader(f))
F=Path(os.environ.get('RGW_FONTS','/System/Library/Fonts/Supplemental'))
for key,name in [('S','Arial Unicode'),('B','Arial Bold'),('G','Georgia'),('H','Georgia Bold'),('I','Georgia Italic')]:
    pdfmetrics.registerFont(TTFont(key,str(F/(name+'.ttf'))))
W,H=A4
c=canvas.Canvas(str(OUT/'Air-capture.pdf'),pagesize=A4,invariant=1)
c.setTitle('Capturing CO₂ from ordinary air  |  Research and experimental decisions')
c.setAuthor('Resolve Global Warming')
c.setSubject('Direct air capture · Model thresholds, materials, heat transfer and a paired trial')
ink='#102f3c';green='#006c5b';teal='#00836d';mint='#a4e6d2';coral='#ab451b';sand='#f6e5d3';blue='#3c6d8c'
gray='#435e69';lt='#e9f4f1';rule='#c7d9d7';white='#ffffff';cream='#fbfaf5';gold='#f6bf76'
M=41;R=W-M;A=R-M
def fill(h):c.setFillColor(HexColor(h))
def rect(x,y,w,h,col,rad=0):
    fill(col);c.roundRect(x,H-y-h,w,h,rad,stroke=0,fill=1)
def line(x,y,x2,y2,col=rule,d=.7):
    c.setLineWidth(d);c.setStrokeColor(HexColor(col));c.line(x,H-y,x2,H-y2)
def dot(x,y,r,col):
    fill(col);c.circle(x,H-y,r,stroke=0,fill=1)
def poly(a,col):
    fill(col);p=c.beginPath();p.moveTo(a[0][0],H-a[0][1])
    for x,y in a[1:]:p.lineTo(x,H-y)
    p.close();c.drawPath(p,fill=1,stroke=0)
def length(s,f,z):return pdfmetrics.stringWidth(s,f,z)
def label(x,y,s,z=10,f='S',col=ink,align='l',mx=None):
    s=str(s)
    if f=='B' and any(q in s for q in '₂₁₃⁻'):f='S'
    w=length(s,f,z)
    if mx and w>mx+.2:print('width',pno,round(w-mx,1),s)
    if align=='r':x-=w
    if align=='c':x-=w*.5
    if x<-1 or x+w>W+1:print('bounds',pno,s)
    c.setFont(f,z);fill(col);c.drawString(x,H-y,s)
    return w
def wrap(s,w,z,f='S'):
    lines=[];r=''
    for q in s.split():
        t=(r+' '+q).strip()
        if length(t,f,z)>w and r:lines.append(r);r=q
        else:r=t
    return lines+[r]
def para(x,y,w,s,z=10.4,dy=15.5,col=ink,f='S',bottom=None):
    for ln in wrap(s,w,z,f):label(x,y,ln,z,f,col,mx=w);y+=dy
    if bottom and y-dy>bottom:print('height',pno,round(y-dy-bottom,1),s[:42])
    return y
def cap(x,y,s,col=green):label(x,y,s.upper(),8.1,'B',col)
def title(x,y,s,z=17.5):label(x,y,s,z,'G',ink)
def jump(x,y,s,url,z=9.4,col=green):
    w=label(x,y,s,z,'B',col)
    c.linkURL(url,(x,H-y-3,x+w,H-y+z+2),relative=0,thickness=0)
    line(x,y+2,x+w,y+2,col,.4)
def arrow(x1,y1,x2,y2,col=green,sw=1.2):
    line(x1,y1,x2,y2,col,sw)
    a=math.atan2(y2-y1,x2-x1)
    poly([(x2,y2)]+[(x2-5*math.cos(a+o),y2-5*math.sin(a+o)) for o in (-.52,.52)],col)
def start(n,subject,head,dek):
    global pno
    pno=n
    c.bookmarkPage(str(n));c.addOutlineEntry(subject,str(n),level=0)
    rect(0,0,W,H,white)
    cap(M,35,'RGW     /     DIRECT AIR CAPTURE')
    label(R,35,subject.upper(),8.1,'B',gray,'r')
    line(M,47,R,47)
    label(M,87,head,25,'G',ink,mx=A)
    para(M,113,A,dek,11.6,16.7,gray,bottom=150)
def end(source):
    line(M,785,R,785)
    label(M,800,source,8.15,'S',gray,mx=A-32)
    label(M,819,'RESEARCH MODEL     /     28 DEC 2026',7.6,'B',green)
    label(R,819,f'{pno:02}   /   12',8.5,'B',ink,'r')
    c.showPage()
def table(y,rows,widths,ht=26,fs=10,bold=(),x=M):
    assert abs(sum(widths)-A)<1
    for j,row in enumerate(rows):
        u=x
        bg=ink if j==0 else (lt if j in bold else (cream if j%2==0 else white))
        rect(x,y,sum(widths),ht,bg)
        for i,(s,w) in enumerate(zip(row,widths)):
            label(u+(8 if i==0 else w-8),y+ht*.5+3.35,s,fs-.6 if j==0 else fs,
                  'B' if not j or j in bold else 'S',white if j==0 else (green if j in bold else ink),
                  'l' if not i else 'r',mx=w-15)
            u+=w
        y+=ht
    line(x,y,x+sum(widths),y)
    return y
def note(y,h,head,body,kind='teal'):
    a,b=(lt,green) if kind=='teal' else ('#fdf0e4',coral)
    rect(M,y,A,h,a,4);rect(M,y,3.5,h,b)
    label(M+15,y+21,head,11.1,'B',b,mx=A-30)
    para(M+15,y+40,A-30,body,10,14.6,ink,bottom=y+h-10)
def col2(y,h,s1,t1,s2,t2):
    for j,(head,txt) in enumerate([(s1,t1),(s2,t2)]):
        x=M+j*(A/2+10)
        label(x,y,head,12,'B',ink,mx=A/2-10)
        para(x,y+21,A/2-12,txt,10,14.8,gray,bottom=y+h)
def span(x,y,w,s,z=10):
    return label(x+w/2,y,s,z,'B',ink,'c',mx=w)
def block(x,y,w,h,s,t,bg=lt):
    rect(x,y,w,h,bg,4);span(x,y+17,w,s,9.4)
    label(x+w/2,y+32,t,8.6,'S',gray,'c',mx=w-4)

# 01. Decision
pno=1
c.bookmarkPage('1');c.addOutlineEntry('What to fund','1')
rect(0,0,W,H,cream);rect(0,0,W,358,ink)
cap(M,40,'Resolve Global Warming    /    Research brief     01',mint)
label(R,40,'28 DEC 2026',8.1,'B',white,'r')
line(M,54,R,54,'#40616a')
label(M,112,'Capturing CO₂',42,'G',white)
label(M,162,'from ordinary air',42,'G',white)
para(M,199,357,'Can direct air capture reach one percent of current cost? The evidence supports a small experiment. A commercial cost claim is still out of reach.',12.4,18,mint,bottom=244)
for j in range(11):
    path=c.beginPath();x=38;y=285+5*j
    path.moveTo(x,H-y);path.curveTo(175,H-y+35,202,H-y-17,316,H-296-3.9*j)
    path.curveTo(375,H-296-3.9*j,407,H-265-5*j,477,H-265-5*j)
    c.setLineWidth(.95);c.setStrokeColor(HexColor(['#416774','#55838b','#609d9b'][j%3]))
    c.drawPath(path,stroke=1,fill=0)
for j in range(6):
    x=432+11*j
    poly([(x,227),(x+4,222),(x+4,324),(x,329)],'#94d6c4' if j%2 else '#cff3e4')
for j in (0,2,3,5,7,9):arrow(495,265+5*j,552,265+5*j,'#6db7b0',.85)
for x,y in [(77,293),(169,287),(314,315),(429,272),(440,293),(461,305),(483,282)]:dot(x,y,3.3,gold)
cap(M,388,'Funding recommendation')
title(M,417,'Measure humid uptake before buying hardware.',20.5)
para(M,442,A,'A solid that binds CO₂ rapidly while taking up little water could cut the heat needed to release a tonne. No reviewed material has demonstrated the full response, price and service life assumed here. Commission the measurements on pages 4 and 5 first.',11.1,16.5,ink,bottom=484)
line(M,503,R,503)
for j,(amount,head,sub) in enumerate([
 ('$5/t','Screening budget','One percent of the low end of an IEA removal estimate.'),
 ('$6.36/t','Fresh foil assembly','Highest subtotal at 420 ppm including heat pump capital.'),
 ('$7.18/t','Reduced capacity','Same assembly at 400 ppm with 70% of the carbon sites.')]):
    x=M+j*175
    label(x,545,amount,26,'G',green)
    label(x,569,head,10,'B',ink,mx=164)
    para(x,588,154,sub,9.6,14.2,gray,bottom=630)
line(M,646,R,646)
para(M,673,A,'Both scenarios assume a hypothetical sorbent, electricity at $4/MWh and heat equipment at $210.68 per thermal kW. Costs refer to gross atmospheric CO₂ with a 15 MPa compression allowance. Most installed equipment, final conditioning, staffing, transport, storage and emissions remain outside the estimate.',10.4,15.7,ink,bottom=727)
label(M,760,'EVIDENCE     /     Published measurements, model calculations and a proposed trial',8.6,'B',green)
end('No field trial, independent engineering review or verified net removal. Dollar figures are scenario inputs.')
# 02. Boundary
start(2,'Benchmarks','One percent of which cost?',
'Three different numbers matter. One describes removal projects, another describes a modeled plant, and the third is the physical work of separating and compressing a gas.')
table(161,[
 ['Reference','Original cost','1% test','How to use it'],
 ['IEA project estimate [1]','$500–1,900/t','$5–19/t','Removal sensitivity'],
 ['Keith et al. case C [2]','$113/t','$1.13/t','15 MPa, $30/MWh'],
 ['Same model, higher power price','$124/t','$1.24/t','15 MPa, $60/MWh']],
 [182,110,80,A-372],27,9.7)
para(M,293,A,'Case C uses 400 ppm dry air and 74.5% recovery in the reference study’s price basis. No verified current plant cost with the same outlet, annual utilization and capital boundary was found. A product price or a removal credit cannot supply that denominator.',10.3,15.5,gray,bottom=335)
title(M,367,'Work required by the service')
para(M,390,A,'Reversible reference at 25 °C, 420 ppm dry CO₂, 1 atm and 74.5% recovery. An ideal binary gas balance supplies the separation term. Real-fluid properties supply the compression term.',10.3,15.5,ink,bottom=420)
ww=A*129.98/191.97
rect(M,440,ww,39,green);rect(M+ww,440,A-ww,39,blue)
label(M+11,464,'Separation    129.98 kWh/t',11.2,'B',white)
label(R-11,464,'15 MPa    61.99 kWh/t',10.7,'B',white,'r')
label(M,503,'191.97 kWh/t',17.5,'G',ink)
label(R,502,'$5.76/t at $30/MWh before losses',12,'B',coral,'r')
para(M,528,A,'This ideal electric reference already exceeds $5/t. Heat, sunlight or humidity gradients can provide some of the work. An analysis using them must identify the source, regeneration duty, availability and cost. The result is conditional on the stated inputs.',10.3,15.4,gray,bottom=565)
note(593,100,'Avoid a misleading comparison','The Mammoth audit [3] reported 1,101.70 tonnes stored after its atmospheric-origin adjustment and 833.73 net credits before rounding. The same expense is 32% higher per net tonne. The audit does not provide the unit cost of a dry 15 MPa stream.','orange')
para(M,724,A,'Commissioning evidence must cover intake, repeatable inventory, moisture, product losses, measured costs, process emissions and durable storage on the same denominator.',10.5,15.5,ink,bottom=766)
end('Sources [1–3, 10]. Methods in physics/README.md and benchmark/COST.md.')

# 03. Annual comparisons
start(3,'Annual economics','What the annual models leave unpaid',
'The strongest material hypothesis still needs extraordinarily cheap electricity. Each point below is a year of hourly weather at a fixed release rate. The panels share the same eight records.')
cap(M,165,'Added plates and finite purge   /   7269   /   dollars per gross tonne')
a=[r for r in read('assembled/quotes.csv') if r['arm']=='7269']
sites=list(dict.fromkeys(r['site'] for r in a))
x0=M+119;x1=R-12;lo=7.8;hi=9.4
def xp(v):return x0+(v-lo)*(x1-x0)/(hi-lo)
for n in (8,8.3,8.6,8.9,9.2):
    x=xp(n);line(x,189,x,368,rule,.55);label(x,384,'$'+format(n,'.2f'),8.6,'S',gray,'c')
for j,site in enumerate(sites):
    y=199+j*22.7
    r=[d for d in a if d['site']==site]
    label(M,y+3,site.replace('_',' ').title(),9.8,'S',ink)
    u,v=[xp(float(t['primary'])) for t in r]
    line(u,y,v,y,'#799899',1.6)
    dot(u,y,4.2,coral);dot(v,y,3.3,green)
dot(M+4,409,4.2,coral);label(M+15,412,'Slower release, 0.003/s',9.1,'B',ink)
dot(M+162,409,3.3,green);label(M+173,412,'Faster release, 0.010/s',9.1,'B',ink)
label(R,412,'$12/MWh  ·  90% availability',9.2,'S',gray,'r')
table(437,[
 ['Response and assumptions','Median','Highest','Power at $5/t'],
 ['7269, original assembly','$8.28','$8.80','$6.02/MWh'],
 ['7269, plates and purge','$8.55','$9.09','$5.77/MWh'],
 ['218, plates and purge','$9.11','$9.86','$5.41/MWh'],
 ['7269, 70% carbon sites only','$9.11','$9.62','$5.37/MWh'],
 ['218, 70% carbon sites only','$10.14','$11.09','$4.90/MWh']],
 [235,78,83,A-396],24,9.9,(2,))
para(M,607,A,'Before heat pump capital, use $0.30/kg, five years and $5/m². With $7.64/kg, two years and $30/m² instead, the highest plate-case cost rises to $40.52 on 7269 and $34.48 on 218. The ranking reverses because 218 yields more gas per kg per year.',10.25,15.3,ink,bottom=652)
note(676,86,'A smaller compressor cannot close this gap','Without the 15 MPa allowance, the original 7269 median is still $7.28/t. In the most restrictive year the heating work must fall 75% to fit $5. Moving from half to full ideal heat-pump efficiency saves only 50%.')
end('Sources [4–5]. Eight NASA POWER series × two assumed rates. See assembled/quotes.csv and materials/WORK.md.')
# 04. Materials
start(4,'Material selection','Test for carbon and water together',
'The numerical labels describe hypothetical material responses. A laboratory can test the predictions with a shaped sorbent, including its binder and support, before considering a plant design.')
cap(M,163,'Same sample    /    25 °C    /    100 kPa    /    420 ppm dry    /    80% RH')
table(179,[
 ['Measured quantity','7269','218','6532'],
 ['CO₂ loading, mol/kg or more','2.511','2.361','1.323'],
 ['Water loading, mol/kg or less','0.480','1.617','3.134'],
 ['Molar CO₂ to water ratio','5.23','1.46','0.42'],
 ['Intrinsic uptake half-time, min','5.29','9.45','10.79'],
 ['Half-loading pressure, Pa','6.97','9.71','12.34'],
 ['Binding magnitude, kJ/mol','107.2','114.5','79.6'],
 ['Median baseline electricity, kWh/t','623','684','1,089']],
 [228,97,94,A-419],25.3,10.05,(2,7))
title(M,414,'Why run two material screens?')
para(M,439,A,'Response 218 can admit 3.37 times as much water as 7269 and still come within $0.59/t on the original median estimate. Its modeled throughput is 306 versus 241 kg of CO₂ per dry kg per year. More frequent cycles make the replacement guarantee more demanding.',10.55,15.3,ink,bottom=480)
col2(520,113,'A real material to measure','COF-999 [6] reached 2.09 ± 0.03 mol/kg at 400 ppm, 25 °C and 75% RH. Ask for simultaneous water uptake on a shaped sample at the target conditions. The reported half-time of 18.8 min was at 50% RH.','What to ask a supplier','Quote a complete dry kilogram. Measure both species through reversal and repeated exposure to oxygen. Require cumulative product at specified purity, losses, energy and replacement cost over the warranted service life.')
note(658,103,'Do not substitute a dry isotherm for a joint measurement','Four models fitting the same single-gas measurements can disagree on humid adsorption and release. The prospective curves assume independent water sites. A measured coupling or hysteresis requires refitting the dynamics, even if the first loading test passes.','orange')
end('Sources [5–6]. Material screen in materials/joint.csv. Coupled equilibria in amine/MODEL.md.')
# 05. Assay
start(5,'First experiment','Separate supply time from uptake time',
'A large bed can look slow simply because too little carbon arrives. Start with a small specimen and a blank. Keep the ten-gram apparatus for the pressure intervention.')
rect(M,159,A,127,ink,5)
cap(M+16,184,'Feed-limited time to reach half loading   /   7269',mint)
label(M+16,229,'100.6 min',28,'G',white)
label(M+17,255,'10 g at 7.56 L/min, even at full capture',10,'S',white)
arrow(M+253,219,M+302,219,mint,1.3)
label(M+326,229,'5.29 min',28,'G',gold)
label(M+328,255,'Assumed intrinsic half-time',10,'S',white)
title(M,321,'How small is the water signal?')
para(M,344,A,'At 25 °C, 100 kPa, 80% RH and 420 ppm dry, air carries 0.01651 mmol CO₂/L. Limit the initial depletion to 10% in a simple rate model. For 50 mg of dry medium, the following are necessary flow and signal budgets, subject to separate transport checks.',10.35,15.2,gray,bottom=383)
table(400,[
 ['Target','Min. L/min','Five half-times','CO₂ signal','Water signal¹','10% of water¹'],
 ['7269','9.96','26.47 min','11.74 ppm','2.26 ppm','0.226 ppm'],
 ['218','5.24','47.26 min','11.74 ppm','8.09 ppm','0.809 ppm']],
 [65,77,103,81,91,A-417],27,9.6)
para(M,502,A,'¹ Maximum flow-normalized wet signal for the full target water uptake. Carbon is measured on a dry basis. Neither column is an analyzer specification. The water difference sits on a background of about 25,400 ppm.',9.1,13.2,gray,bottom=535)
col2(568,91,'Control the blank','Record gas and liquid inventory, sample displacement, oxygen, temperature, dry mass and sensor delays. Use an inert blank to capture line losses and drift.','Check the rate','Repeat at a different flow and mass. Require convergence of the inferred intrinsic rate. Extend the equilibrium test beyond the transient and measure the reverse path.')
note(680,80,'Decision for the next measurement','Use independent preparations and joint uncertainty bounds. If neither response is supported, retain the measured curves and reprice them before committing to thermal hardware.')
end('See assay/sizing.py, assay/limits.csv, assay/samples.csv and assay/screen.py. Assay predictions only.')

# 06. Uptake response
start(6,'Kinetic uncertainty','One half-time can mislead a designer',
'COF-999 reached 50% uptake at 18.8 minutes and 80% at 61.7 minutes [6]. Under a mixture of first-order rates, two measurements constrain the curve without identifying each rate.')
cap(M,161,'Uptake as a share of final loading    /   400 ppm, 50% RH')
import sys
sys.path.insert(0,str(ROOT/'assay'))
from response import curves,T,S
xx=lambda t:M+39+((t-5)/115)*(A-50)
yy=lambda f:416-232*f
for k in (0,.25,.50,.75,1.):
    y=yy(k);line(xx(5),y,xx(120),y)
    label(xx(5)-9,y+3,format(k,'.0%'),8.8,'S',gray,'r')
for t in (5,18.8,35.16,61.7,90,120):
    label(xx(t),432,format(t,'g'),8.5,'S',gray,'c')
    line(xx(t),yy(0),xx(t),yy(0)+4,gray,.6)
times=sorted([5+i*.25 for i in range(461)]+[T,S])
poly([(xx(t),yy(min(curves(t)))) for t in times]+[(xx(t),yy(max(curves(t)))) for t in times[::-1]],'#b6e5d6')
for idx in (0,1,2):
    path=c.beginPath()
    for i,t in enumerate(times):
        v=curves(t)[idx] if idx<2 else 1-2**(-t/T)
        (path.moveTo if i==0 else path.lineTo)(xx(t),H-yy(v))
    c.setStrokeColor(HexColor(green if idx<2 else coral))
    if idx==2:c.setDash(4,2)
    c.setLineWidth(1.1 if idx<2 else 1.6);c.drawPath(path,fill=0,stroke=1);c.setDash()
for t,y in ((T,.5),(S,.8)):
    dot(xx(t),yy(y),4.4,ink);dot(xx(t),yy(y),1.8,white)
rect(M+56,191,16,9,'#b6e5d6');label(M+78,199,'Two-point bounds',8.8,'B',green)
line(M+56,215,M+72,215,coral,1.6);label(M+78,218,'Single exponential',8.8,'B',coral)
label(R,451,'Minutes since exposure began',8.7,'S',gray,'r')
title(M,482,'Choose the next two readings')
para(M,506,A,'Between the anchor times the limiting curves are furthest apart at 35.16 minutes. Also record a later point to resolve a slow tail. At 120 minutes the single-rate estimate can exceed the allowed uptake by 4.6 to 14.6 percentage points.',10.3,15.1,ink,bottom=545)
table(562,[['After exposure','Two-point range','With ±2 points¹','Single rate'],
    ['35.16 min','64.75–68.67%','62.54–70.88%','72.65%'],
    ['120 min','84.18–94.24%','80.61–95.74%','98.80%']],[120,139,133,A-392],24.5,9.9,(1,))
para(M,658,A,'¹ Shift the two fractions independently by two percentage points at fixed times. Green denotes pointwise bounds on the central values. Different rate distributions attain the two upper endpoints.',9.4,13.4,gray,bottom=685)
para(M,712,A,'The bound assumes a fixed gas boundary and no delay. Check flow, heat and sensor response. A violation after uncertainty suggests a different mechanism or an unresolved measurement. This is a proposed check for a new sample under the same conditions.',10.2,15.2,ink,bottom=761)
end('Source [6], figures 3–4. Derivation, limitations and numerical reproduction in assay/BOUNDS.md and response.py.')

# 06. Conductance and foil
start(7,'Thermal design','Can a thin sheet carry enough heat?',
'A 12 mm bed heated through its outer faces alone gives only 0.21 W/K per 10 g, even with ideal contact at the measured bulk conductivity scale. Internal plates can shorten the heating path.')
rect(M,155,A,190,'#f2f6f5',5)
cap(M+14,179,'Edge-fed plates   /   conceptual section')
for j in range(4):
    y=212+j*30
    rect(126,y,175,4,blue)
    if j<3:
        for n in range(14):
            for row in (0,1):dot(135+12*n,y+10+11*row,4.5,'#b9d6cb' if (n+row+j)%3 else '#81ab9e')
        arrow(63,y+17,121,y+17,green,1.3)
        arrow(300,y+17,341,y+17,green,1.3)
for j in (0,1):
    for r0 in range(4):rect(121+j*178,208+r0*30,9,12,coral,1)
label(64,203,'Air in',9.1,'B',green)
label(306,203,'Out',9.1,'B',green)
label(213,201,'Air path 6.50–7.86 mm',9.3,'B',ink,'c')
line(124,322,303,322,blue,1);line(124,318,124,326,blue);line(303,318,303,326,blue)
for j,(txt,col) in enumerate([('Heated rail ends',coral),('Aluminum foil',blue),('Packed sorbent','#81ab9e')]):
    dot(369,206+19*j,3.4,col);label(381,209+19*j,txt,9.5,'S',ink)
para(361,274,170,'2 mm clear spacing. The two rails feed each sheet. Air flows between the sheets. Dimensions are schematic.',9.2,13,gray,bottom=328)
para(M,371,A,'A 30 ± 3 µm foil between rails was screened at the thinnest gauge for conduction and the thickest for cost and heat capacity. At a low bed conductivity of 0.060 W/(m K), the 7269 assembly has only 0.011 K/W left for joint resistance at the 1.20 W/K target.',10.1,14.6,ink,bottom=419)
d=read('foil/bounds.csv')
j=read('foil/joint_bounds.csv')
def fline(tag,data,i):
    r=next(a for a in data if a['arm']==i and a['G']=='1.2')
    assert int(r['completed'])==16
    return [tag,i]+['$'+format(float(r[k]),'.2f') for k in ('primary_max','lower_max','with_5y_max')]
table(440,[['Air and carbon sites','Bed','At $12/MWh','At $4/MWh','At $4, 5 yr¹'],
       fline('420 ppm, full',d,'7269'),fline('420 ppm, full',d,'218'),
       fline('400 ppm, 70%',j,'7269'),fline('400 ppm, 70%',j,'218')],
       [153,65,99,97,A-414],25,9.55,(1,))
para(M,586,A,'Highest modeled USD/t over 16 histories on each row, with favorable media and tracked heat. Price the foil as raw metal [7–8] at 7.5% per year. ¹ Last column replaces that charge with the cost of a new sheet every five years. Rails, fabrication and heat pumps are extra.',9.3,13.5,gray,bottom=624)
note(647,107,'Test a removable coupon before commissioning the heating system','Measure the center and edge temperatures, assembled heat conductance, contact resistance and pressure drop. A 2 mm gap spans only about three reference particles. Narrow passages can change both the effective conductivity and air distribution. Reject a scaling claim if these inputs do not hold.')
end('Sources [7–9]. See conduction/profile.py, assembled/quotes.csv and foil/window.py. No build authorization.')
# Heating purchase
start(8,'Heat supply','What can the project pay for heat?',
'Even an efficient heat pump has a purchase cost. Divide the annual heat needed per tonne by 7,884 operating hours to get a minimum capacity. Peaky demand or part-load operation can increase it.')
cap(M,159,'Response 7269   /   highest annual subtotal in USD per gross tonne')
rows=read('purchase/envelope.csv')
def get(tag):return next(r for r in rows if r['case']==tag and r['arm']=='7269')
def mny(a):return '$'+format(float(a),'.2f')
def charges(tag,title):
    x=get(tag)
    return [title]+[mny(x[k]) for k in ('low_4_max','high_4_max','low_12_max','low_30_max')]
table(173,[['Assembly','At $4¹','At $4²','At $12¹','At $30¹'],
           charges('foil','Foil, 420 ppm, fresh'),
           charges('joint','Foil, 400 ppm, 70% sites'),
           charges('light_cap65','Light insert, 400 ppm, 70%')],
           [198,76,76,80,A-430],27,9.9,(2,))
para(M,301,A,'Column headings give electricity prices per MWh. Annualize ¹ $210.68 or ² $316.02 per kW of useful heat at 7.5%. Both are sensitivities based on a different duty. Each cell takes the highest of eight weather years at two release rates. Omitted costs remain.',9.7,14.3,gray,bottom=335)
title(M,370,'Set a ceiling before requesting quotes')
para(M,395,A,'At $4/MWh and a $5/t budget, the full-capacity foil allows $97.89 per thermal kW. With 400 ppm and 70% sites it allows $55.54. Reserving $1/t for everything else cuts the fresh limit to $15.18 and leaves no room in the stressed case.',10.4,15.1,ink,bottom=442)
col2(477,113,'Use a direct heater as a control','At fixed demand and zero heater capital, direct electricity beats the lower pump price below about $2.9/MWh in the fresh case. At $4/MWh its highest subtotal is $7.27/t. Price the peak connection and heater separately.',
'Challenge the thermal model','The light insert assumes one quarter of the original moving wall heat capacity, 60% of ideal efficiency capped at COP 5 and a revised 15 MPa train. Verify leakage to the casing and actual heating and cooling maps.')
note(594,94,'A supplier example gives scale only','GEA reports €200–300 per kW excluding integration. The temperatures, capacity and source differ from the proposed cycle. The table uses the 2022 average of $1.0534 per euro. Obtain matched delivered-heat and full equipment quotes before treating either price as attainable.','orange')
jump(M,721,'GEA   /   supplier data, p. 2','https://heatpumpingtechnologies.org/content/uploads/sites/70/2022/07/hthpannex58suppliertechnologygea.pdf#page=2')
jump(M+162,721,'Federal Reserve   /   FX','https://www.federalreserve.gov/releases/g5a/20250106/')
jump(M+315,721,'Annex 58   /   testing guidance','https://heatpumpingtechnologies.org/annex58/wp-content/uploads/sites/70/2024/04/annex-58-task-4-report-definition-and-testing-of-hp-1.pdf#page=25')
para(M,751,A,'Request a price per delivered kW at the measured temperature lift, turndown and duty cycle.',10,14,gray)
end('Methods in purchase/README.md and skin/README.md. Capital is charged only for the stated components.')

# Temperature matching
start(9,'Heat recovery','How much heat is hot enough?',
'Test the light 7269 insert in the 2025 Daejeon record with slower release, 400 ppm and 70% of sites. At $4/MWh even this favorable model has little room for the heat exchangers.')
cap(M,162,'Thermal duty at minimum compression work    /    kWh of heat per tonne')
x=M
for v,col,txt in [(531.10,green,'531.10'),(133.54,blue,'133.54'),(651.7047,ink,'651.70')]:
    w=A*v/1316.35
    rect(x,179,w,39,col)
    label(x+w/2,203,txt,10.4,'B',white,'c')
    x+=w
for x,col,s in [(M,green,'Bed cooling'),(M+144,blue,'Compressor'),(M+290,ink,'Heat still needed')]:
    dot(x+4,238,4,col);label(x+15,241,s,9.5,'B',ink)
para(M,272,A,'First give the full 1,316.35 kWh/t demand access to every unit of heat from both sources regardless of temperature. At the reference equipment price and a COP limit of 5, the cost bound is already $4.10/t. The following test asks which sources are actually hot enough.',10.1,14.7,gray,bottom=310)
title(M,347,'A lower bound with passive heat exchange')
d=read('pinch/verified.csv')
cuts=[['Required temperature gap','Full grid','Stages ≤ 150 °C','Room at $5¹']]
for a in ('0','3','6'):
    u,v=[r for r in d if r['approach']==a]
    v0=float(v['margin5'])
    cuts.append([a+' K','$%.4f'%float(u['lower']),'$%.4f'%float(v['lower']),('−' if v0<0 else '')+'$%.4f'%abs(v0)])
table(365,cuts,[192,98,124,A-414],26,9.7,(2,))
para(M,490,A,'¹ Headroom under the stage temperature limit. A negative value rules out the price in this model. A positive value leaves it undecided. The digits allow arithmetic checks. Real uncertainties are larger.',9.35,13.7,gray,bottom=522)
para(M,552,A,'Count the heat needed and released at each temperature. Allow both recovered streams free, lossless storage and any compatible sink. Buy remaining heat when needed. The calculation compares every path of up to eight stages on a 51-pressure grid with direct heat or a surface-tracking pump.',10.15,14.7,ink,bottom=607)
note(630,116,'Commission a thermal measurement, then reprice the design','Measure both surface temperatures, signed heat flow and all auxiliary loads together. At a 3 K approach and stage outlets up to 150 °C, the upper allowance for all missing equipment is just $0.097 per tonne of annual output at 7.5% if other expenses vanish. New sources, active lifting, changed duty or cheaper equipment would require a new calculation.','orange')
end('Conditional model. See purchase/REUSE.md and pinch/README.md. Saved weights can be checked with pinch/certificate.py.')

# Pressure trial
start(10,'Reference resin trial','Collect the wet gas at higher pressure',
'Use an existing amine resin to test a separate process idea. Early gas can release water in a cooler at higher pressure. Deeper suction later can recover the remaining CO₂. Meter both streams.')
cap(M,160,'Hypothesis    /    same bed, intake and expanded-flow limit')
block(M,177,96,44,'Outdoor air','420 ppm dry')
block(167,177,106,44,'10 g bed','Lewatit reference')
block(306,177,111,44,'Cooled suction','Wet gas meters')
block(450,177,104,44,'Receiver','Assay & balance')
for x,x2 in [(137,167),(273,306),(417,450)]:arrow(x+3,199,x2-4,199)
para(M,246,A,'Keep the reference O at 4.5 kPa absolute. On H, collect at 12 kPa during 900 s of heating and at 2 kPa for the next 900 s. Allow withdrawal in both arms during heating. Model a 3 actual L/min cap on expanded gas before condensation per 10 g.',10.3,15.3,ink,bottom=284)
cap(M,317,'Regeneration pressure in the chamber   /   kPa absolute')
x0=M+29;x1=R-11;y0=475
for v in (0,10,20,30):
    y=y0-v*4.25;line(x0,y,x1,y,rule,.65);label(x0-9,y+3,str(v),8.7,'S',gray,'r')
for v in (0,450,900,1350,1800):
    x=x0+(x1-x0)*v/1800
    if v==900:line(x,343,x,y0,'#94afae',.9)
    label(x,y0+15,str(v)+' s',8.6,'S',gray,'c')
for index,colr in [(0,coral),(1,green)]:
    path=c.beginPath()
    for k,r in enumerate(read('choice/time%d.csv'%index)):
        if float(r['time_s'])>1800:break
        x=x0+(x1-x0)*float(r['time_s'])/1800
        y=y0-4.25*float(r['total_kPa'])
        (path.moveTo if not k else path.lineTo)(x,H-y)
    c.setStrokeColor(HexColor(colr));c.setLineWidth(1.7);c.drawPath(path,fill=0,stroke=1)
for j,(clr,s) in enumerate([(coral,'O    4.5 kPa'),(green,'H    12 then 2 kPa')]):
    x=365+j*85;dot(x,333,3.5,clr);label(x+9,336,s,8.45,'B',ink)
table(509,[
 ['Predicted per cycle','CO₂, g','Suction, L','Peak kPa','Heat, J'],
 ['Single pressure O','0.491','27.98','29.31','4,614'],
 ['Two pressures H','0.513','10.22','13.27','4,682']],
 [171,79,102,82,A-434],24,9.75,(2,))
para(M,604,A,'25 °C, 50% RH, 100 kPa, 75% uptake endpoint and 0.010/s hot rate. Suction is cooled pump volume at the respective inlet pressures. H uses more heat per cycle but less per tonne in the model. Compare bills divided by actual accepted gas.',9.9,14.5,gray,bottom=645)
note(667,93,'Use the strongest available control','In the original annual screen H saves $1.80–4.26/t against O. Against a fourfold flow limit the minimum falls to $0.44/t, enough for only $3.16/m² more installed cost. The split subtotal on this resin is $70.22–98.54/t before the full equipment bill.','orange')
end('Model traces in choice/time0.csv and time1.csv. Annual comparisons in choice/performance.csv. No equipment rating.')

# 08. Criteria
start(11,'Trial decision','Set the stopping rules in advance',
'The test asks whether changing suction pressure pays for itself on a real rig. It cannot verify plant cost, a five-year warranty or a hypothetical material.')
for j,(head,body) in enumerate([
 ('Require a signed engineering review','A qualified facility must assess hot solids, oxygen ingress, blocked flow, vacuum and pressure hazards, gas monitoring, relief, containment and ventilation. Use the analytical receiver only. Do not commission 15 MPa delivery for this test.'),
 ('Calibrate the comparison','Run an empty and wet blank, a tracer pulse and a receiver check. Include heating, cooling, controls, valves, purge, conditioning and standby on one clock. An added 1.21 mL of ambient-equivalent inert gas can spoil the predicted O purity.'),
 ('Randomize matched positions','Use 12 independent blocks with two fresh, matched 10 g cartridges in each. Randomly assign O and H to the two positions. After conditioning, score exactly three consecutive cycles on each side. Keep missing and failed attempts visible.'),
 ('Check every discharge','Require lower bounds of 99.5% dry purity and 74.5% atmospheric recovery. Require independent carbon and water closures including signed inventory. A balance outside its error envelope holds the trial even if the residual appears small.')]):
    y=174+j*92
    dot(M+13,y-4,12,green)
    label(M+13,y,str(j+1),10.5,'B',white,'c')
    label(M+38,y,head,12,'B',ink)
    para(M+38,y+20,A-40,body,10.25,14.7,gray,bottom=y+68)
rect(M,538,A,121,ink,5)
cap(M+15,559,'Primary decision   /   72 scored cycles',mint)
label(M+15,594,'10 of 12 pairs',22,'G',white)
para(M+15,617,A-30,'Advance only if every quality test passes and at least ten blocks save more than $1/t after subtracting the upper H bill per tonne from the lower O bill. Otherwise hold. A pass supports replication with another lot and the larger-flow comparator.',9.95,14.2,white,bottom=650)
para(M,688,A,'At the slower release rate, allowing ±10 J per arm and 0.3% product uncertainty leaves only 40.7 J per cycle of incremental H overhead. Meter unshared parasitic loads first. At 70% carbon capacity the model rejects 844 of 57,027 H discharges even though annual recovery passes.',10.35,15.1,ink,bottom=740)
label(M,763,'Use proposal/PLAN.md, DATA.md, manifest.csv, trace.csv and reduce.py before unblinding.',9.4,'B',green,mx=A)
end('No external registration or test has occurred. A paired sign calculation is given in proposal/PLAN.md.')
# 09. Sources
start(12,'Audit trail','Evidence to reproduce the decision',
'The accompanying research package contains equations, study choices, source links, annual ledgers and an offline calculator. The following links open the primary references.')
refs=[
 ('IEA   /   Removal costs','https://www.iea.org/commentaries/driving-down-the-cost-of-carbon-removal-why-innovation-matters','Project estimate and technology scope.'),
 ('Keith et al.   /   Joule, 2018','https://davidkeith.earth/wp-content/uploads/2023/10/Keith-et-al.-2018-A-Process-for-Capturing-CO2-from-the-Atmosphere.pdf#page=10','Model cost, 400 ppm feed and case C delivery.'),
 ('Mammoth   /   Monitoring audit','https://my.puro.earth/documents/content/WxMbw-CRQCOaRqYql3Ubrwo330a#page=15','Atmospheric storage and net credited removal.'),
 ('NASA POWER   /   Hourly weather','https://power.larc.nasa.gov/docs/services/api/temporal/hourly/','Temperature, RH and surface pressure.'),
 ('Low et al.   /   Resin properties','https://pmc.ncbi.nlm.nih.gov/articles/PMC10726313/','Single-component data, density and heat capacity.'),
 ('Zhou et al.   /   COF-999','https://yaghi.berkeley.edu/pdfPublications/24CO2COF.pdf#page=3','Humid uptake kinetics and outdoor cycles.'),
 ('IMF via FRED   /   Aluminum','https://fred.stlouisfed.org/series/PALUMUSDA/','2025 metal price, excluding fabrication.'),
 ('Matthey   /   1050 strip','https://www.matthey.ch/fileadmin/user_upload/downloads/fichetechnique/EN/Al-99.5-1050_v25E.pdf#page=2','Nominal properties and strip tolerance.'),
 ('Bos   /   Appendix B, table B.2','https://ris.utwente.nl/ws/portalfiles/portal/118422552/Martin_Bos_Storage_of_renewable_electricity_in_methanol.pdf#page=282','Packed-bed bulk thermal conductivity.'),
 ('CoolProp   /   Carbon dioxide','https://coolprop.org/fluid_properties/fluids/CarbonDioxide.html','Reproducible real-fluid compression calculation.')]
for j,(name,url,s) in enumerate(refs):
    y=172+j*27
    label(M,y,f'{j+1:02}',8.7,'B',gray);jump(M+23,y,name,url,9.4)
    label(M+228,y,s,9.2,'S',ink,mx=A-228)
    line(M,y+9,R,y+9,rule,.45)
title(M,469,'How to use the files')
for i,(colname,ex) in enumerate([
 ('Reprice the histories','Open output/air-cost.html offline. Vary tariffs, service life, cycle limits, auxiliary power and cost. Export the selected annual cases to CSV.'),
 ('Examine the equations','Start with physics, amine and thermal. Read choice for controls and materials for the wet sorbent targets. See purchase for heating equipment.'),
 ('Request measurements','Use assay for simultaneous carbon and water uptake. Use proposal to plan the paired resin experiment and seek independent review.')]):
    y=500+i*50
    label(M,y,colname,10.2,'B',green)
    para(M+138,y,A-138,ex,9.5,13.7,ink,bottom=y+30)
note(660,102,'What would change the funding decision?','Require a real material with fitted humid adsorption and release, a measured energy and mass balance, an installed quotation and verified durability. Compare annual atmospheric tonnes at an identical certified outlet. Reconcile life-cycle emissions and permanent storage separately.')
end('No sponsor endorsement is implied. Check source data licenses and recalibrate on the intended lot before use.')
c.save()
