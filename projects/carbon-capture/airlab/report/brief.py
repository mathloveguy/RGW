"""Offline four-page English note. Rebuild after robust.py. See README for fonts."""
from pathlib import Path
import os,csv,math
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A4
from build import read,ROOT
F=Path(os.environ.get('RGW_FONTS','/System/Library/Fonts/Supplemental'))
for k,name in [('r','Arial Unicode'),('b','Arial Bold'),('d','Georgia'),('h','Georgia Bold')]:
    fm.registerFont(TTFont(k,str(F/(name+'.ttf'))))
C=canvas.Canvas(str(ROOT/'Air-lab.pdf'),pagesize=A4,invariant=1)
C.setTitle('Direct air capture | A decision on materials and cost')
C.setAuthor('Resolve Global Warming')
W,H=A4
M=39;R=W-M;A=R-M
navy='#10333e';accent='#006b5c';ink='#173842';muted='#46616a';soft='#dcebe6';white='#ffffff'
gold='#ffd598';paper='#fdfbf6';clay='#a84d24';peach='#f9e8d9';blue='#386783'
base='https://github.com/mathloveguy/RGW/blob/main/projects/carbon-capture/airlab/'
def length(s,f,z):return fm.stringWidth(s,f,z)
def box(x,y,w,h,color):
    C.setFillColor(HexColor(color));C.rect(x,H-y-h,w,h,fill=1,stroke=0)
def line(x,y,X,Y,col=soft,n=.7):
    C.setLineWidth(n);C.setStrokeColor(HexColor(col));C.line(x,H-y,X,H-Y)
def text(x,y,s,size=10,f='r',color=ink,w=None,right=False):
    s=str(s)
    if f in ('b','d','h') and any(c in s for c in '₂₃₁⇄→−≥≤µΔ'):f='r'
    z=length(s,f,size)
    if w is not None and z>w+.1:raise ValueError((s,z,w))
    C.setFillColor(HexColor(color));C.setFont(f,size)
    C.drawString(x-z*right,H-y,s)
def para(x,y,s,w=A,z=10.3,dy=15,color=ink,stop=800):
    a=''
    for word in s.split()+['']:
        t=(a+' '+word).strip()
        if length(t,'r',z)>w or not word:
            if y>stop:raise ValueError((s[:25],y,stop))
            text(x,y,a,z,'r',color,w)
            y+=dy;a=word
        else:a=t
    return y
def tag(x,y,s):text(x,y,s.upper(),8.5,'b',accent)
def page(n,k,title):
    box(0,0,W,H,paper);box(0,0,W,6,accent)
    text(M,34,'RGW   /   DIRECT AIR CAPTURE',8.8,'b',navy)
    text(R,34,'DEC 2026     /     '+k.upper(),8.8,'b',muted,right=True)
    line(M,47,R,47);text(M,88,title,25,'d',navy,A)
    line(M,786,R,786);text(M,810,'RESOLVE GLOBAL WARMING      /      SIMULATION STUDY',8,'b',muted)
    text(R,810,f'0{n}   /   04',9,'b',navy,right=True)
def links(items):
    x=M
    for s,url in items:
        text(x,766,s,8.7,'b',accent);w=length(s,'b',8.7)
        line(x,770,x+w,770,accent,.5)
        C.linkURL(url if url.startswith('https') else base+url,(x,H-772,x+w,H-754),relative=0)
        x+=w+21
    assert x-21<R+1
    C.showPage()
def table(y,columns,rows,widths,step=26,size=9.6):
    assert sum(widths)<=A+.2
    for j,row in enumerate([columns]+rows):
        box(M,y,A,step,navy if j==0 else (white if j%2 else '#eef3ee'))
        x=M
        for i,(w,s) in enumerate(zip(widths,row)):
            text(x+(w-7 if i else 7),y+step/2+3.2,s,8.4 if j==0 else size,'b' if j==0 else 'r',white if j==0 else ink,w-12,i>0)
            x+=w
        y+=step
    return y
def call(y,title,s):
    box(M,y,A,80,soft)
    tag(M+14,y+20,title)
    para(M+14,y+40,s,A-28,10.1,14,stop=y+72)
page(1,'Decision','Can air capture reach $5 per tonne?')
para(M,117,'No tested design supports that price. Run a small materials experiment if the goal is to resolve humid uptake. A plant commitment would require a different energy and equipment budget.',A,12,17,stop=163)
box(M,171,A,109,navy)
for j,(n,k,caption) in enumerate([('42','OUTDOOR LOCATIONS','33 countries, two years'),('$5.37','ENERGY ONLY','Best of the priced tests'),('$9.97','MEDIUM ONLY','Favorable E, 16,000 cycles')]):
    x=M+15+j*A/3
    if j:line(x-14,187,x-14,265,'#45656d',.6)
    text(x,196,k,8.0,'b',white);text(x,236,n,28,'d',gold)
    text(x,259,caption,9.0,'r',white)
tag(M,311,'Two separate tests of the budget  /  USD per tonne')
para(M,333,'The bars compare different constraints. Do not add them. The energy test grants a reversible process. The medium test grants 75% delivery of a hypothetical capacity and ignores all plant expenses.',stop=376)
x=M+145;scale=30
for j,(label,v,col) in enumerate([('Target',5,muted),('Power and partial lift',5.3706,clay),('Replacement material',9.97,accent)]):
    y=395+j*33
    text(M,y+11,label,10,'r',ink,136)
    box(x,y,v*scale,14,col)
    text(x+v*scale+7,y+11,'$%.2f'%v,10,'b',ink)
line(x+150,387,x+150,484,navy,1)
para(M,515,'Energy screen. For 420 ppm dry air, consider a 95% dry gas outlet. Credit free compression to 120 kPa and charge only the reversible lift to 2 MPa. Even the lowest priced test, Cairo weather in 2023, gives 110.46 + 41.45 kWh/t at $35.35/MWh. The process model requires 15 MPa.',stop=579)
para(M,591,'Material screen. The favorable E estimate is $12.44 per accepted kg. A 2.361 mol/kg loading, 75% usable recovery and 16,000 cycles allow only $6.24/kg if the entire $5 budget buys material.',stop=641)
call(654,'Scope of the finding','The utility screen uses the observed power proxies and, where available, purchased heat up to 120 °C. Direct use of solar heat, humidity gradients or alternative storage chemistry needs its own balance. No field removal has been measured.')
links([('Energy calculation','globe/DELIVERY.md'),('Plant boundary','plant/METHOD.md'),('Factory ledger','factory/README.md'),('Weather','globe/README.md')])
page(2,'Chemistry','Which specimen is worth making?')
para(M,116,'Start with a light ethylenediamine graft on a porous styrenic support. Measure how much water it retains. Keep the two-arm structure as a mechanistic comparison.',A,11.6,16,stop=157)
tag(M,179,'Target at 25 °C, 100 kPa, 80% RH and 420 ppm dry')
table(194,['Model response','CO2 min, mol/kg','Water max, mol/kg','Half-time max, min'],[
['218','2.361','1.617','9.453'],['7269','2.511','0.480','5.295']],[116,125,143,133],28,10.3)
para(M,301,'Use the finished dry mass, including structural support. The 218 and 7269 labels identify target response curves. Neither is a measured material.',stop=340)
tag(M,361,'01    E   /   Low-mass control')
para(M,383,'Prepare a B90 control with 90 mol% vinylbenzyl chloride feed. Compare three and ten amine equivalents per measured reactive chloride on separate precursor portions. Quantify bridges, residual amine, active nitrogen and swelling after washing.',stop=434)
para(M,449,'The design balance allows 3.939 accessible sites per kg. Yet the isolated E calculation needs about 45–49 kJ/mol of additional stabilization. Site count alone cannot establish capture.',stop=483)
tag(M,513,'02    G   /   Two neighboring arms')
para(M,535,'Pin two methyl-capped, gem-dimethyl-substituted diamines 5 Å apart. Tight-binding theory appears favorable at one entropy setting. The larger electronic basis instead puts the doubly occupied dry pair above the empty pair at ambient CO₂ pressure.',stop=586)
para(M,602,'With that endpoint ordering, even an arbitrarily stable single occupancy limits dry uptake to 1.629 mol/kg. At most one additional carbon per local hydration event requires at least 0.732 mol/kg water for 218. This conditional mechanism excludes 7269.',stop=643)
call(654,'The synthesis risk','A shared aromatic ring can place the two benzylic carbons about 5 Å apart. The amines may bridge the handles or point away from each other. Verify two independent attachments before testing a porous batch.')
links([('Synthesis plan','sites/LAB.md'),('Single-site model','molecular/README.md'),('Pair calculation','neighborhood/README.md'),('Shared ring','ring/SUPPORT.md')])
page(3,'Engineering','The cheapest gate can miss removal')
rows={a['site'].split('_')[0]:a for a in read('service/costs.csv') if a['case']=='engineering' and a['source']=='hp' and a['age']=='dry' and a['policy']=='98_24_6' and int(a['qualify'])}
assert len(rows)==41 and sum(float(a['net'])>0 for a in rows.values())==32
para(M,116,'The 98 °C heat-pump design clears the modeled gas-quality and recovery tests at 41 of 42 sites. At 32 the carbon balance is positive under dry thermal stress. Riyadh falls short on recovery.',A,11.4,16,stop=164)
tag(M,187,'One conditional design   /   Six continents   /   2025 weather')
selected=[]
for k,name in [('cairo','Cairo'),('marseille','Marseille'),('jakarta','Jakarta'),('phoenix','Phoenix'),('saopaulo','São Paulo'),('auckland','Auckland')]:
    a=rows[k]
    def val(y):return float(a[y])
    selected.append([name,'%.2f'%val('tariff'),f"{val('grid_kWh'):,.0f}",f"{val('gate'):,.0f}",'%+.3f'%val('net'),f"{val('net_cost'):,.0f}" if a['net_cost'] else 'N/A'])
table(202,['Location','$/MWh','kWh/t','Gate $/t','Net t/t','Stored $/net t'],selected,[109,75,75,80,72,106],25,10.2)
para(M,400,'Engineering capital and labor, 100,000 t/y conditioned product, 25 years, 8% real discount rate, 85% availability. Add a 100-mile transport and storage proxy of $121.54/t. Net t/t deducts emissions and losses from each delivered tonne.',A,9.5,14,muted,445)
tag(M,470,'Pressure and temperature must be tested together')
para(M,492,'Take 24 then 6 kPa absolute at a 98 °C upper set point into a small sealed test. Compare 60 then 18 kPa at 112 °C on the same formulation. Include initial evacuation, rejected gas, wet suction volume, seal water, refrigeration, leakage and final drying.',stop=544)
para(M,565,'With matched kinetics on ten sites, the hotter setting lowers median paired gate cost by 6.35% at the original engineering lifetime. It raises cost by 2.61% under a dry thermal stress proxy borrowed from a different resin. Use measured aging before choosing.',stop=624)
call(654,'Regional limits','National grid factors and tariff proxies are screening inputs. Replace them with the local marginal supply, demand charges, siting and storage contract. A positive calculated balance does not establish actual carbon removal.')
links([('Regional results','service/README.md'),('Electricity prices','worldpower/sources.md'),('Grid data and credit','worldgrid/NOTICE.md'),('Pump curves','suction/SOURCES.md')])
page(4,'Experimental design','The smallest useful experiment')
para(M,116,'Make the first decision on a 50 mg coupon. A failed measurement can stop an expensive trial. Passing the first test only justifies the next measurement.',A,11.6,16,stop=164)
for y,n,k,s in [
(184,1,'Match a blank and the dry mass','At 25 °C and 100 kPa, supply 420 ppm dry CO₂ and 80% relative humidity. Match the dry reference at 40.935 Pa CO₂. Independently measure inlet and outlet water and carbon. Qualify clock alignment and through-wall transport.'),
(290,2,'Check carbon at 567.18 seconds','For 50.00 ± 0.05 mg, stop if the corrected upper bound on carbon uptake is below 58.97459 µmol. An unbounded delay makes the rate decision indeterminate. A raw reading at ten minutes cannot replace this bound.'),
(396,3,'Close the wet balance','The joint target requires at least 2.361 mol/kg CO₂ and at most 1.617 mol/kg total water. Include the water remaining after regeneration. Compare equilibrium loading to useful CO₂ recovered in specification, with separate uncertainty bounds.'),
(502,4,'Escalate only on agreement','Reverse the dosing order, measure heat and hot residuals, and close complete cycles. Replicate with independent lots. Test wet oxygen, thermal aging, contaminant exposure and valve operation before buying a module.')]:
    box(M,y-12,29,29,accent);text(M+9,y+8,n,14,'b',white)
    text(M+42,y+4,k,13.1,'b',ink,A-43)
    para(M+42,y+26,s,A-47,10.1,14,stop=y+86)
call(642,'Optional independent comparison','A 65 mg conductive aerogel and its blank can check the published mass and time conventions. Reintegrating the same humid trace with a one-sample change gives 5.48 versus 6.57 mol/kg. The origin of the difference remains unresolved.')
text(M,740,'Laboratory proposal only. Obtain qualified chemical, heat and pressure safety review before use.',8.8,'r',muted,A)
links([('Decision rules','bench/README.md'),('Measurement template','bench/records.csv'),('Synthetic cases','bench/synthetic/results.csv'),('Aerogel check','redox/meter/README.md')])
C.save()
