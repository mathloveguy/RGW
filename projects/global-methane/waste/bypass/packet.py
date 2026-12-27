"""Vector review packet. Values use the frozen 9-lane, 12-band test case."""
import argparse
import csv
from pathlib import Path
import math
import numpy as np
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.pdfbase.pdfmetrics import stringWidth
from loaded import catalog,PINCH,Grid,Damage,analyze
from assay import FLUXES,limits

HERE=Path(__file__).resolve().parent
NAME="T9.12.1"
NAVY="#0e3340"
INK="#15343d"
GRAY="#49636b"
MINT="#d6f3e4"
GREEN="#006556"
CYAN="#48c7a0"
SLATE="#607787"
GRID="#bbcbca"
MIST="#eef4f4"
LIGHT="#f9fbfa"
CREAM="#fff1d4"
GOLD="#f8ba5e"
RUST="#9c341d"
WHITE="#ffffff"
BLACK="#0f1d25"
REG="Helvetica"
BOLD="Helvetica-Bold"
MONO="Courier"
MAX=7
ITEM="T9"
ISSUE="REV A"


def stroke(col,w):
    c.setStrokeColor(HexColor(col))
    c.setLineWidth(w)


def poly(points,fill,edge=None,w=.23):
    p=c.beginPath()
    p.moveTo(points[0][0],210-points[0][1])
    for x,y in points[1:]:
        p.lineTo(x,210-y)
    p.close()
    if edge:
        stroke(edge,w)
    c.setFillColor(HexColor(fill))
    c.drawPath(p,fill=1,stroke=bool(edge))


def box(x,y,w,h,col,edge=None):
    if edge:
        stroke(edge,.23)
    c.setFillColor(HexColor(col))
    c.rect(x,210-y-h,w,h,fill=1,stroke=bool(edge))


def disk(x,y,r,col,edge=None,w=.23):
    if edge:
        stroke(edge,w)
    c.setFillColor(HexColor(col))
    c.circle(x,210-y,r,fill=1,stroke=bool(edge))


def line(x,y,u,v,col=INK,w=.2):
    stroke(col,w)
    c.line(x,210-y,u,210-v)


def arrow(x,y,u,v,col=GREEN,w=.45):
    a=math.atan2(v-y,u-x)
    line(x,y,u,v,col,w)
    p=[(u,v)]+[(u-2.4*math.cos(a+t),v-2.4*math.sin(a+t)) for t in (.4,-.4)]
    poly(p,col)


def width(s,pt,font):
    return stringWidth(s,font,pt/mm)


def text(x,y,s,pt=9,col=INK,font=REG,align="l",span=None):
    if span and width(s,pt,font)>span+.01:
        raise ValueError((s,round(width(s,pt,font),2),span))
    c.setFillColor(HexColor(col))
    c.setFont(font,pt/mm)
    {"l":c.drawString,"m":c.drawCentredString,"r":c.drawRightString}[align](x,210-y,s)


def label(x,y,s,col=GREEN):
    text(x,y,s,8,col,BOLD)


def para(x,y,s,span,pt=10,dy=4.8,col=GRAY,font=REG):
    words=s.split()
    rows=[]
    row=""
    for word in words:
        z=(row+" "+word).strip()
        if width(z,pt,font)>span:
            if not row:
                raise ValueError(word)
            rows.append(row)
            row=word
        else:
            row=z
    if row:
        rows.append(row)
    for i,row in enumerate(rows):
        text(x,y+i*dy,row,pt,col,font,span=span)
    return y+len(rows)*dy


def dim(x,u,y,s):
    line(x,y,u,y,GRAY,.14)
    for a in [x,u]:
        line(a,y-1.6,a,y+1.6,GRAY,.16)
        line(a-.7,y+.9,a+.7,y-.9,GRAY,.22)
    text((x+u)/2,y-1.2,s,8.4,INK,REG,"m")


def page(n,section,title):
    c.setPageSize((297*mm,210*mm))
    c.scale(mm,mm)
    c.setLineJoin(1)
    c.setLineCap(1)
    c.bookmarkPage("p"+str(n))
    c.addOutlineEntry(title,"p"+str(n))
    label(14,12,"RGW     /     WASTE METHANE                                      "+ITEM+"    •    "+section)
    text(283,12,f"ENGINEERING REVIEW     /     {ISSUE}     /     {n} OF {MAX}",8,GRAY,BOLD,"r")
    line(14,16,283,16,NAVY,.36)
    text(14,29,title,22,NAVY,BOLD,span=268)


def footer():
    line(14,194,283,194,GRID,.25)
    text(14,201,"CLEAN AIR TEST ONLY     /     NO SERVICE RATING     /     DIMENSIONS IN MM     /     REVIEW WITH THE LAB BEFORE FABRICATION",7.5,GRAY,BOLD)
    line(228,201,278,201,NAVY,.32)
    for x in [228,278]:
        line(x,200,x,202,NAVY,.32)
    text(253,199,"50 mm at 100%",7,GRAY,REG,"m")
    c.showPage()


def table(x,y,spans,rows,step=8,pt=9,first=None):
    for i,r in enumerate(rows):
        assert len(spans)==len(r)
        fill=NAVY if i==0 else MINT if first and i in first else MIST if i%2 else LIGHT
        col=WHITE if i==0 else INK
        box(x,y+i*step,sum(spans),step,fill)
        a=x
        for j,(s,b) in enumerate(zip(r,spans)):
            font=BOLD if not i or j==0 else REG
            text(a+2.5,y+(i+.5)*step+pt/mm*.33,str(s),pt,col,font,span=b-4)
            a+=b


def perspective():
    # Schematic view of a piece of the roll. Emphasize the transfer route.
    def project(x,y,z):
        return (29+9.5*x+9*y,95+4.6*x-4.8*y-3.6*z)
    def plane(x,y,u,v,z,fill,edge=None):
        poly([project(a,b,z) for a,b in ((x,y),(u,y),(u,v),(x,v))],fill,edge)
    def run(x,a,b,col,w,z=1.):
        line(*project(x,a,z),*project(x,b,z),col,w)
    base=[project(x,y,-.6) for x,y in [(0,0),(8.6,0),(8.6,7.65),(0,7.65)]]
    poly(base,"#cddbd9")
    plane(0,0,8.6,7.65,0,"#e2edeb",GRID)
    plane(0,6.6,8.6,7.65,.08,"#c7d4df")
    for i in range(46):
        line(*project(0,i/6,.1),*project(8.6,i/6,.1),"#ccdcd9",.09)
    for j in (1.35,4.05,6.95):
        plane(.12,j-.23,8.48,j+.23,.23,"#137865")
        plane(.12,j-.23,8.48,j+.23,.52,CYAN)
        for q in np.arange(.2,8.4,.16):
            line(*project(q,j-.23,.27),*project(q+.01,j-.23,.50),MINT,.115)
    for i in range(8,-1,-1):
        x=i+.3
        segments=[(.02,2.32),(2.83,7.54)] if i==4 else [(.02,7.54)]
        for a,b in segments:
            run(x,a,b,"#768f92",3.15,.72)
            run(x,a,b,NAVY,3.0)
            run(x,a,b,"#416570",1.8,1.09)
            run(x,a,b,"#9eb2b5",.45,1.25)
        for j in (1.35,4.05,6.95):
            run(x,j-.24,j+.24,GREEN,3.45,1.04)
            run(x,j-.21,j+.21,CYAN,1.55,1.25)
        px,py=project(x,.02,1.)
        disk(px,py,1.58,NAVY,WHITE,.14)
        disk(px,py,1.,WHITE)
    # Trace a blocked lane back through the neighbor.
    x=4.30
    for a,b in [((x,6.3),(x,4.15)),((x,4.05),(x+1,4.05)),((x+1,4.),(x+1,.48))]:
        arrow(*project(*a,1.64),*project(*b,1.64),GOLD,1.0)
    hx,hy=project(x,2.58,1.05)
    disk(hx,hy,2.4,RUST,WHITE)
    for q in [-1,1]:
        line(hx-1,hy+q,hx+1,hy-q,WHITE,.45)
    line(38,58,53,58,GRAY)
    line(53,58,*project(1.3,4.05,1.4),GRAY)
    label(22,55,"SLOTTED INSERT")
    line(30,125,47,125,GRAY)
    line(47,125,*project(1.3,.02,1.),GRAY)
    label(21,130,"ONE COLLECTION END")
    label(122,136,"PINCHED LANE",RUST)
    line(124,131,hx+6,hy+6,RUST,.22)
    line(hx+6,hy+6,hx+2,hy+2,RUST,.22)


def first():
    page(1,"PILOT DECISION","Can one blocked tube drain through its neighbor?")
    box(14,39,174,108,LIGHT)
    perspective()
    text(20,143,"Local detail   /   Tube and slot sizes exaggerated. Top textile removed for visibility.",8,GRAY)
    label(196,44,"THE SAMPLE")
    text(196,57,"9 tubes   /   12 inserts",18,NAVY,BOLD)
    y=para(196,65,"Cut transverse grooves in fluted polypropylene. A recessed space beneath each tube links its holes to parallel air channels. Keep the outer filter continuous.",85)
    label(196,95,"WHAT WOULD BE SAVED")
    y=para(196,103,"Against 16 straight lanes, one roll omits 213.5 m of tubing and seven tube ends. It adds 108 seats, their dedicated ports and a stronger end textile.",85)
    y=para(196,130,"First quote an eight-tube roll with stronger fabric. It may be cheaper.",85,10,4.8,GREEN,BOLD)
    box(14,152,269,34,NAVY)
    label(20,160,"BUY ONE COMPARISON",CYAN)
    para(20,168,"Test two lanes on a clean bench. Reject the insert if a water film, a compressed rib or a leaking joint defeats transfer. No plant purchase is justified yet.",124,10.3,5,WHITE)
    label(158,160,"WHAT IS KNOWN",CYAN)
    para(158,168,"CAD solids and numerical air and contact tests are complete for these coupons. Fabrication, service life, installed cost and additional methane reduction remain unverified.",116,10.3,5,WHITE)
    footer()


def heat(x,y,w,h,p):
    scale=np.array([[239,248,243],[136,214,181],[34,144,133],[22,69,83],
                    [243,175,87],[178,64,33],[112,30,24]])/255.
    bins=[0,30,60,95,110,145,185]
    def color(z):
        c.setFillColorRGB(*[np.interp(z,bins,v) for v in scale.T])
    m,n=p.shape
    dy=h/(n-1)
    dx=w/(m-1)
    for i,row in enumerate(p):
        for j,z in enumerate(row):
            color(z)
            a=x+max(i-.5,0)*dx
            b=y+max(j-.5,0)*dy
            u=x+min(i+.5,m-1)*dx
            v=y+min(j+.5,n-1)*dy
            c.rect(a,210-v,u-a+.07,v-b+.07,stroke=0,fill=1)
    if y<70:
        for k in range(185):
            color(k)
            c.rect(212+.38*k,210-41,.39,2.8,stroke=0,fill=1)
        for k in [0,60,100,145,185]:
            text(212+.38*k,46,str(k),7.8,GRAY,REG,"m")


def maps():
    page(2,"ONE FAULT","A shortcut across lanes changes where pressure builds")
    para(14,41,"Calculated pressure above a shared outlet, Pa. The left edge is the collection end. The red mark is a cut at 78% of the strip length.",177,10)
    mesh=Grid(2,240)
    for idx,(name,note) in enumerate([
           ("Plain9","Same tube positions"),
           (NAME,"12 inserts + end textile"),
           ("Heavy8","Stronger full textile")]):
        g,p,f=catalog(name)
        a=analyze(g,Damage((0,),.78),PINCH if g.spans else None,mesh,p,f)
        y=55+32*idx
        text(14,y+5,["9 straight lanes","T9.12.1","8 straight lanes"][idx],12.7,INK,BOLD)
        text(14,y+11,note,8.8,GRAY)
        text(14,y+21,f"{a.peak:.1f} Pa",15,GREEN if a.peak<100 else RUST,BOLD)
        heat(64,y,219,24,a.sheet)
        for j in range(g.n):
            disk(63.5,y+24*(j+.5)/g.n,.74,NAVY,WHITE,.12)
        if g.spans:
            for lo,hi in g.spans:
                xx=64+219*.5*(lo+hi)/30.5
                line(xx,y+24.1,xx,y+25.4,GREEN,.38)
        x=64+.78*219
        poly([(x-1.5,y-3.2),(x+1.5,y-3.2),(x,y+.2)],RUST)
    text(64,149,"0 m",8,GRAY)
    text(173.5,149,"15.25 m",8,GRAY,REG,"m")
    text(283,149,"30.5 m",8,GRAY,REG,"r")
    line(14,154,283,154,GRID)
    label(14,161,"MATCHED TRIAL")
    para(14,168,"All three receive 3.05 L/s of air over 122 m². T9 also loses its nearest transfer port. The 100 Pa limit is an engineering comparison only.",82,9.3,4.3)
    label(106,161,"WHY TEST THE SIMPLE ROLL")
    para(106,168,"A heavier wet fabric gave 1.87 × 10^-6 m²/s in a separate coupon. If that carries over, it rivals the insert here with fewer parts.",82,9.3,4.3)
    label(198,161,"WHAT THIS CANNOT SHOW")
    para(198,168,"The model forces the same inlet rate. Lower pressure does not establish more usable gas. The comparison must include leaks and displaced recovery.",83,9.3,4.3)
    footer()


def layout():
    page(3,"ROLL TEMPLATE","Register the grooves to the tube axes")
    label(14,41,"ONE 4,000 × 30,500 SURROGATE STRIP    /    PLAN    /    ORIGIN AT THE COLLECTION END")
    x,y,w,h=29,51,245,38
    box(x,y,w,h,MIST,GRID)
    box(x+w-w/30.5,y,w/30.5,h,"#9cbbb8")
    g,_,_=catalog(NAME)
    for i,(a,b) in enumerate(g.spans,1):
        xx=x+w*a/30.5
        box(xx,y,w*(b-a)/30.5,h,CYAN)
        text(xx+.5,48,str(i),7.7,GREEN,BOLD,"m")
    for z in g.centers():
        yy=y+h*z/4
        line(x,yy,x+w,yy,NAVY,.55)
        disk(x-.7,yy,.63,NAVY)
    dim(x,x+w,96,"30,500")
    text(22,72,"4,000",8,GRAY,REG,"m")
    text(14,106,"INSERT   /   TOP VIEW     •     12 PLACES     •     STOCK FLUTES RUN LEFT TO RIGHT",8,GREEN,BOLD)
    box(14,112,143,11,MINT,GREEN)
    for j in range(9):
        xx=14+143*(25+475*j)/3850
        box(xx-.42,112,.84,11,NAVY)
    dim(14,157,130,"3,850 × 120")
    label(14,141,"CUT ONE MASTER FIRST")
    para(14,148,"One 5 mm twin-wall PP blank. Nominal 3 mm rib pitch. Open nine top grooves across the 120 mm width, each 8 wide and 2.50 deep. Leave the bottom intact. Inspect a cut section.",141,9.6,4.5)
    para(14,165,"First slot center 25 from the trimmed end, then 475 pitch. Center the insert across the roll. Tube centers lie 100 to 3,900 from the roll edge. Reserve the last 1,000 for an additional transverse textile.",141,9.6,4.5)
    text(14,186,"Use core/T9.12.1.dxf for tooling review. Pocket outlines are not through cuts.",8.5,RUST,BOLD)
    rows=[["Row","Start","Center","End"]]
    with (HERE/"core/stations.csv").open() as src:
        for r in csv.DictReader(src):
            if r["option"]==NAME:
                rows.append([r[k] for k in ("number","start_mm","center_mm","end_mm")])
    table(166,105,[20,30,34,33],rows,6.25,8.5,first=[12])
    footer()


def section(x,y,scale,bare):
    # Center is x, top of the 5 mm sheet is y.
    r=12.5*scale
    cy=y-(math.sqrt(12.5**2-4**2) if bare else 13.5)*scale
    box(x-17*scale,y,34*scale,5*scale,CYAN,GREEN)
    box(x-4*scale,y-.1,8*scale,2.5*scale+.1,WHITE)
    for j in [-4,4]:
        line(x+j*scale,y,x+j*scale,y+2.5*scale,GREEN,.25)
    line(x-4*scale,y+2.5*scale,x+4*scale,y+2.5*scale,GREEN)
    if not bare:
        disk(x,cy,13.8*scale,NAVY)
        box(x-6*scale,cy,12*scale,y-cy,NAVY)
        box(x-4*scale,cy,8*scale,y-cy+.42*scale,WHITE)
        disk(x,cy,12.65*scale,WHITE)
    disk(x,cy,r,"#d1dfe0",INK,.35)
    disk(x,cy,9.15*scale,WHITE,INK,.3)
    box(x-scale,cy+8.8*scale,2*scale,4*scale,WHITE)
    for j in (-1,1):
        line(x+j*scale,cy+9.10*scale,x+j*scale,cy+12.46*scale,INK,.18)
    arrow(x,cy+5*scale,x,y+1.65*scale,GREEN,.48)
    dim(x-4*scale,x+4*scale,y+8*scale,"8")
    text(x,cy-1,"ID 18.30",9,INK,BOLD,"m")


def loading():
    page(4,"CONTACT TEST","Test the same air path with and without support")
    label(14,41,"A    /    BARE TUBE")
    label(106,41,"B    /    SPLIT LOAD SPREADER")
    section(56,108,2.25,True)
    section(149,108,2.25,False)
    text(56,136,"1.843 mm at first contact",10,INK,BOLD,"m")
    text(149,136,"3.50 mm centered, 3.35 mm seated",10,INK,BOLD,"m")
    para(14,145,"The green section cuts through a rib. Groove depth is measured from the top face, across the rib tips. The adjacent hollow flutes remain open. Flow spreads along the groove into the flutes.",173,9.7,4.6)
    box(14,163,176,23,CREAM)
    para(19,171,"Local stress at a sharp unsupported shoulder increases with refinement. Compare permanent set, edge whitening and loss of transfer. A rigid footprint in a model cannot validate the thin split ring.",165,9.6,4.3,INK)
    label(199,42,"LOADED COUPONS")
    para(199,50,"Use the bare and supported assemblies at 150 and 475 pitch. The longer coupon measures 525 × 120. Hold both rods parallel in external guides.",83,9.6)
    label(199,78,"SEAT PROFILE")
    para(199,86,"Bore 25.30, outside 27.60. Two 2 mm lands span 4 to 6 either side of the centerline. Keep the 8 mm slot clear. Index the flat opposite the holes.",83,9.6)
    label(199,113,"ISOLATE BYPASS")
    para(199,121,"Use independent lab seals on rod ends, grooves, annular clearance and flute ends. Block the intended path and repeat. Stop if the leakage bound cannot be demonstrated.",83,9.6)
    label(199,152,"HOLD POINT")
    para(199,160,"Check rib pitch and thickness, seat position, actual under-rod clearance and wet recovery under the approved fixture loads. Record all movement and any damage.",83,9.6)
    footer()


def fixture():
    page(5,"FLOW FIXTURE","Separate the hole loss from the channel loss")
    label(14,42,"UNDERSIDE OF A 200 LONG WITNESS    /    TANGENT PROJECTION")
    x,k=20,.78
    dim(x,x+200*k,51,"200")
    for i,(name,num,d) in enumerate([("P1",20,1),("P2",5,2)]):
        y=65+i*32
        box(x,y-12.5*k,200*k,25*k,MIST,NAVY)
        box(x,y-12.5*k,22*k,25*k,"#d3e3e5")
        line(x,y,x+200*k,y,GRAY,.1)
        for j in range(num):
            u=x+(40+(j+.5)*120/num)*k
            disk(u,y,d*k/2,GREEN,NAVY,.14)
        text(x+11*k,y+1,name,9,INK,BOLD,"m")
        text(x+100*k,y+7,f"{num} holes   /   Ø{d}   /   pitch {120//num}   /   first center {40+60/num:.0f} from index end",8.7,INK,REG,"m")
    dim(x+40*k,x+160*k,114,"120 active")
    label(14,126,"REMOVABLE RAILS    /    REFERENCE MASK ONLY")
    for i,h in enumerate([100,150,200]):
        y=130+i*16
        w=.51
        box(20,y,290*w,12,MIST,GRID)
        for d in [-h/2,h/2]:
            z=20+(145+d)*w
            box(z-20*w,y,40*w,12,NAVY)
            box(z-4*w,y+.9,8*w,10.2,CYAN)
        text(20+145*w,y+7,str(h),9,NAVY,BOLD,"m")
    text(20,183,"290 × 140 plan. Label gives center spacing. Window widths are exaggerated.",8.5,GRAY)
    label(189,42,"MATCHED AREA     /     15.708 mm²")
    para(189,50,"Smooth Ø25, bore Ø18.30. Index end at left. Cut a 22 long, 1 deep flat on top opposite the ports. Center the row. Include the blank witness.",92,9.6,4.7)
    para(189,74,"F1 and F2 add 45° relief at both faces, respectively 0.25 and 0.50 on the center meridian. Verify the actual throats and burrs.",92,9.6,4.7)
    label(189,100,"SHOE     /     TWO PER RIG")
    para(189,108,"40 × 140 × 34, bore Ø25.30 through at height 17. Center a 118 × 8 slot with R4 ends under the bore. Use infill strips 75, 50 or 25 on each side and 60, 110 or 160 in the middle.",92,9.6,4.7)
    label(189,138,"SEPARATE SETUPS")
    para(189,146,"The 270 × 120 flat window and 8 thick envelope are for the reference sheet. Use the separate 5 thick routed coupons and external guides for the insert. Do not leave a 3 mm flow gap.",92,9.6,4.7)
    para(189,173,"Dimensions are nominal. STEP controls geometry. The laboratory must design the seals, guard and supports.",92,9.4,4.6,RUST,BOLD)
    footer()


def assay():
    page(6,"DECISION LIMITS","Predict the hidden spacing before opening its readings")
    rows=[["Flow per m","120 width","Pair limit","Slope limit","At 150","At 475"]]
    for u in FLUXES:
        a,b=limits(u,"weak")
        rows.append([f"{u:g} L/s",f"{7.2*u:.2f} L/min",f"{a:.3f} Pa",f"{b:.3f} Pa/m",
                     f"{a+.15*b:.3f} Pa",f"{a+.475*b:.3f} Pa"])
    table(14,39,[30,30,30,33,28,28],rows,9.4,9.1,first=[3])
    para(14,104,"Preselected weak limits for the 120 wide coupon. The pair includes both tube transitions. Use unrounded bounds in assay.py. The last column extrapolates to the lane spacing.",176,9.4,4.6)
    box(14,122,179,63,MIST)
    label(19,130,"WHY TWO PITCHES")
    for i,(l,v) in enumerate([(100,34),(200,68),(150,51),(475,161.5)]):
        y=140+i*10
        col=[GREEN,GREEN,RUST,NAVY][i]
        line(24,y,24+v,y,SLATE,.28)
        for x in [24,24+v]:
            box(x-1.8,y-2.2,3.6,4.4,col)
        text(28,y-1.2,str(l),8.1,col,BOLD)
        if i<3:
            text(110,y+1,["A    /    measure first","B    /    measure first","(A + B) / 2    /    held out"][i],9,col,BOLD)
    text(19,180,"Pair = 2A - B      •      Slope = 10(B - A) Pa/m      •      Full pitch = 3.75B - 2.75A",9,NAVY,BOLD)
    label(201,42,"01    /    START WITH A BLANK")
    para(201,50,"Bound bypass leakage to 1% of each target. Include meter uncertainty, fixture offsets, drift and wet breakthrough. Do not increase the 100 Pa test ceiling to force a reading.",81,9.6,4.6)
    label(201,79,"02    /    REPEAT IN BOTH DIRECTIONS")
    para(201,87,"Use three independent lots, dry and after drainage. Bracket every target within 4%. A missing point, nonmonotone branch or unresolved loss component puts the design on hold.",81,9.6,4.6)
    label(201,117,"03    /    PRESERVE THE FORECAST")
    para(201,125,"Archive the end data and forecast digest separately. Compare every 150 reading with the prediction interval. Report failed cells before fitting anything else.",81,9.6,4.6)
    label(201,154,"04    /    CHECK THE ACTUAL PITCH")
    para(201,162,"Use new specimens at 475. Recheck losses under load, after cycling and with water retained. Test the fabric control at the same boundaries.",81,9.6,4.6)
    footer()


def quote():
    page(7,"COMMERCIAL TEST","Which costs actually disappear?")
    label(14,41,"PER 4 × 30.5 m ROLL     /     NOMINAL BUILD QUANTITIES")
    rows=[
        ["Layout","Tube","Outlets","Additions beyond shared 540 g/m² textile"],
        ["Plain 8","244 m","8","Reference. Check the cost of local repairs."],
        ["Heavy 8","244 m","8","17.08 kg more fabric at 680 g/m²"],
        ["Turn 10","305 m + arcs","10","Five returns. Allow the bend envelope."],
        ["Plain 13","396.5 m","13","Four additional ends relative to T9"],
        ["Plain 16","488 m","16","Seven additional ends relative to T9"],
        ["T9.12.1","274.5 m","9","12 inserts, 108 seats and 4 m² end textile"]]
    table(14,47,[29,32,22,98],rows,9,9.1,first=[2,6])
    para(14,118,"Quote a second header, ties and installation. Paired fittings can share a header port (EP 2673421 B1, Fig. 1). Include adapter, labor, protection, scrap, service and disposal costs.",179,9.7,4.6)
    box(14,138,181,47,NAVY)
    label(20,147,"MAXIMUM ALLOWABLE ASSEMBLY COST",CYAN)
    para(20,155,"Against Heavy 8, the entire insert system must cost less than the fabric upgrade minus 30.5 m of tube, one outlet and the end textile. A negative allowance ends the price case immediately.",168,10,5,WHITE)
    para(20,175,"Give the insert zero gas revenue and zero policy credits in this first comparison.",168,9.4,4.5,WHITE,BOLD)
    label(203,41,"WHAT COULD KILL IT")
    para(203,49,"An installer can patch damage before burial. Test faults that develop later. Two neighboring cuts, a lost end layer or blocked wet holes can defeat the proposed benefit.",79,9.6,4.7)
    label(203,82,"RELEASE ONLY A BENCH REVIEW")
    para(203,90,"Ask for a matched delivered quote and one blank plus one P2 pair first. Stop if a simpler option meets the same duty for less or the wet path will not reopen.",79,9.6,4.7)
    label(203,121,"READ THE EVIDENCE")
    para(203,129,"README.md gives the decision. See EVIDENCE.md for prior work, methods, numerical limits and source links. BENCH.md defines controls and record custody.",79,9.6,4.7)
    para(203,159,"No certification, performance warranty, measured methane saving or validated payback.",79,10,5,RUST,BOLD)
    footer()


def build(out):
    global c
    out.parent.mkdir(parents=True,exist_ok=True)
    c=canvas.Canvas(str(out),pagesize=(297*mm,210*mm),invariant=1)
    c.setTitle("T9   /   Two-lane transfer test")
    c.setAuthor("Resolve Global Warming")
    for fn in [first,maps,layout,loading,fixture,assay,quote]:
        fn()
    c.save()


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    build(p.parse_args().out)
