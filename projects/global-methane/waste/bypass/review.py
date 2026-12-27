"""Rebuild the vector engineering review from local, unmeasured cases."""
from pathlib import Path
import csv
import math
import argparse
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
import packet as p
from packet import (text,box,label,para,poly,line,disk,arrow,dim,table,page,footer,
                    NAVY,INK,GRAY,GREEN,CYAN,GRID,MIST,LIGHT,MINT,WHITE,CREAM,GOLD,
                    RUST,BOLD,REG,MONO,SLATE)

HERE=Path(__file__).resolve().parent
TEAL="#0d8579"
BLUE="#24749a"
FADE="#dcebea"
CLAY="#b55a32"


def path(pts,col,w):
    z=p.c.beginPath()
    z.moveTo(pts[0][0],210-pts[0][1])
    for x,y in pts[1:]:
        z.lineTo(x,210-y)
    p.stroke(col,w)
    p.c.drawPath(z,fill=0,stroke=1)


def bend(i,j,u,r,x=0.):
    a=[(x,i),(u,i)]
    for h in range(1,15):
        t=math.pi*h/28
        a.append((u+r*math.sin(t),i+r*(1-math.cos(t))))
    a.append((u+r,j-r))
    for h in range(1,15):
        t=math.pi*h/28
        a.append((u+r*math.cos(t),j-r*(1-math.sin(t))))
    return a+[(x,j)]


def badge(x,y,key,desc):
    disk(x,y,3.2,GREEN)
    text(x,y+1,str(key),8,WHITE,BOLD,"m")
    label(x+5.3,y+1,desc)


def bottom(k,s,top=156):
    box(14,top,269,187-top,NAVY)
    label(20,top+8,k,CYAN)
    para(20,top+16,s,255,10,4.8,WHITE)


def overview():
    page(1,"BENCH PROPOSAL","Can four tubes keep collecting after two are blocked?")
    box(14,37,172,107,LIGHT)
    def iso(x,y,z=0):
        return 39+x*1.14+y*.40,101-x*.53+y*.50-z
    def point(a):
        return iso(*a)
    for t in (0,3.):
        a=[iso(x,y,t) for x,y in ((0,0),(96,0),(96,68),(0,68))]
        poly(a,FADE if t==0 else "#e3f3ea",GRID,.32)
    for j in range(3,68,3):
        line(*iso(0,j,3),*iso(96,j,3),"#c9e5d8",.13)
    for dx in (0,1.4):
        path([iso(x,y,6+dx) for x,y in ((1,-5),(1,73))],NAVY if dx==0 else BLUE,4)
        for i,j,u,col in ((9,59,95,TEAL),(21,47,85,BLUE)):
            path([iso(x,y,6+dx) for x,y in bend(i,j,u,4,1)],NAVY if dx==0 else col,2.6)
    for j in (9,21):
        u,v=iso(18,j,7.5)
        disk(u,v,3.3,WHITE)
        for t in (-1,1):
            line(u-1.8,v-1.8*t,u+1.8,v+1.8*t,RUST,1.05)
    for a,b,y in ((59,73,9),(48,63,21),(53,38,47),(38,23,59)):
        arrow(*iso(a,y,7.6),*iso(b,y,7.6),WHITE,.55)
    label(20,46,"ONE HALF     /     TWO INDEPENDENT PATHS")
    text(20,54,"The underside is shown with the cover lifted.",8.4,GRAY)
    line(40,64,*iso(18,9,11),RUST,.28)
    text(20,65,"Blocked pair",9,RUST,BOLD)
    text(180,138,"Layout exaggerated for clarity",7.7,GRAY,REG,"r")
    label(193,43,"THE PART TO TEST")
    text(193,55,"Two flat, nested returns",17,NAVY,BOLD,span=90)
    para(193,64,"Connect the outer lanes to each other and the inner lanes to each other. A cut across the first two lanes leaves one route out of each loop. No fitting is buried in the turn.",88,10.3,4.9)
    label(193,98,"ONE RECEIVER ACROSS THE CENTER")
    para(193,106,"Two mirrored halves feed a common open duct. Compare straight tubes and adjacent turns at the same duty. A narrow fault may miss the second lane of a simpler design.",87,10.1,4.9)
    box(14,150,269,37,NAVY)
    for x,k,value,s in ((20,"FIRST SAMPLE","2 m²","Clean air on a sheet coupon"),
                        (106,"CUTTING PLAN","3 panels","From two nominal 200 m coils"),
                        (197,"EVIDENCE","Model only","No measured gas gain or payback")):
        label(x,158,k,CYAN)
        text(x,171,value,20,WHITE,BOLD)
        text(x,180,s,9,WHITE,REG,span=83)
    footer()


def pattern():
    page(2,"P4     /     FABRICATION REVIEW","Cut two continuous returns for each half")
    label(14,41,"PLAN     /     CENTER OUTLET AT LEFT     /     STRAIGHT RUN COMPRESSED")
    box(24,50,122,78,MIST)
    box(19,50,5,78,NAVY)
    for y,s in zip((58,70,108,120),("850","1,200","2,800","3,150")):
        text(16,y+1.1,s,7.5,GRAY,REG,"r")
        line(24,y,146,y,GRID,.25)
    for i,j,u,c in [(58,120,159,TEAL),(70,108,152,BLUE)]:
        path(bend(i,j,u,6,23),c,1.8)
    for i,y in enumerate((58,70,108,120),1):
        disk(33,y,3.25,WHITE,GREEN,.24)
        text(33,y+1,str(i),8,GREEN,BOLD,"m")
    line(146,48,146,129,SLATE,.23)
    dim(24,146,137,"15,250 active")
    line(59,86,90,86,BLUE,.5)
    text(60,82,"Inner turn   /   lanes 2 and 3",9,BLUE,BOLD)
    text(60,94,"Outer turn   /   lanes 1 and 4",9,GREEN,BOLD)
    line(59,98,90,98,GREEN,.5)
    text(26,47,"x from same edge",7.9,GRAY)
    text(164,134,"R120",8.6,GREEN,BOLD,"r")
    label(175,41,"ONE COIL     /     THREE IDENTICAL HALVES")
    table(175,47,[29,26,24,29],[
        ["Loop","Lead","Span","Blank"],
        ["1 to 4","140","2,300","33,417"],
        ["2 to 3","40","1,600","32,517"]],9,9)
    para(175,82,"Leave 100 at each end before final fit. One pair uses 65,934. Three pairs leave 2,198 before kerf, defects and stock variation.",106,10,4.8)
    para(175,107,"From each lead, turn 90° twice at 120 centerline radius, joined by a straight tangent. Verify springback, collapse, assembly time and the minimum bend radius on actual stock.",106,10,4.8)
    text(175,139,"center/metric/P4-turns.dxf",9,GREEN,MONO)
    bottom("FINISHED TEST ENVELOPE     /     4,000 × 31,109 × 64",
           "Mirror a second half at the open receiver. Count only 4.00 × 30.50 m of test face. The duct and the projecting turns receive no collection allowance. The CAD shows unperforated smooth tubes. Preserve filtration and qualify actual intake separately.",150)
    footer()


def manifold():
    page(3,"C64     /     INTERFACE","Separate entry losses from losses in the common duct")
    label(14,41,"SECTION THROUGH OPPOSING TEST TUBES     /     METRIC OPTION")
    cx=92
    cy=91
    k=1.34
    box(14,47,157,90,LIGHT)
    box(cx-32*k,cy-32*k,64*k,64*k,NAVY)
    box(cx-25*k,cy-25*k,50*k,50*k,WHITE)
    box(cx-32*k,cy-16*k,64*k,32*k,WHITE)
    for d in (-1,1):
        xx=cx+16*k if d>0 else 19
        w=165-cx-16*k if d>0 else cx-16*k-19
        box(xx,cy-12.5*k,w,25*k,TEAL)
        box(xx,cy-9.15*k,w,18.3*k,WHITE)
        arrow(cx+d*42*k,cy,cx+d*11*k,cy,BLUE,.6)
        for z in (-1,1):
            x=cx-36*k if d==-1 else cx+32*k
            box(x,cy+z*17*k-2,4*k,4,CREAM,CLAY)
    dim(cx-16*k,cx+16*k,84,"32 clear")
    text(cx,114,"50 square",9,NAVY,BOLD,"m")
    dim(cx-32*k,cx+32*k,144,"64 outside")
    label(177,41,"MACHINE ONE 600 mm BLANK FIRST")
    para(177,50,"Use a square passage with 7 walls. At the midpoint, one 32 bore crosses both sidewalls. Locate two 1.2 top tap marks 80 either side of center. Keep both duct ends open for the initial bench comparison.",105,9.7,4.7)
    para(177,80,"Smooth witnesses are 200 long, with 25 outside and 18.30 inside diameters. Each tip sits 16 beyond the outer face, including the wall. Check tip position after fitting.",105,9.7,4.7)
    label(177,108,"SEAL IS A PROCUREMENT HOLD")
    para(177,116,"Amber marks show the seal location only. Confirm the gasket, insertion depth, support and surface with the supplier. Reject a leaking blank. Do not press a corrugated tube into this fit.",105,9.7,4.7)
    bottom("ONE BLANK     /     ONE TUBE     /     BOTH TUBES",
           "Measure leakage and pressure on each side at matched total flow. Compare balanced and one-sided inflow. Charge every adapter, seal and occupied length. The separate 27.5 bore drawings require a different fit. Never combine the two versions.",152)
    footer()

def coupon():
    page(4,"X500     /     MEASUREMENT","Can the wet sheet carry air to the next open lane?")
    label(14,41,"2 m² SPECIMEN     /     PLAN     /     EIGHT FEED ZONES BELOW THE SHEET")
    x=16
    a=64/1000
    y=49
    for i,s in enumerate(["168.20","67.57","35.73","33.68","33.65","33.65","33.65","33.65"]):
        u=x+32*i
        box(u,y,32,32,MINT if i==0 else MIST,GRID)
        text(u+16,y+6,f"{i+1}",8.8,GRAY,BOLD,"m")
        text(u+16,y+28,s,9,INK,BOLD,"m")
    for i,t in enumerate((850,1200,2800,3150)):
        line(x+a*t,y+7.5,x+a*t,y+23,TEAL if i else RUST,1.4)
    for t in (25,575,1175,1575,2000,2425,2825,3425,3975):
        disk(x+a*t,y+16,.8,WHITE,NAVY,.5)
    text(16,88,"Above, inlet mL/min at half duty with the edge patch. Even duty is 35.42 per zone. Use the unrounded setpoints in x500.py.",9,GRAY)
    table(14,97,[38,27,30,32],[
        ["Tap maximum","P4","U4","Straight E4"],
        ["Intact","23.03","5.22","7.04"],
        ["Lane 1 shut","40.40","62.64","74.62"],
        ["Lane 2 shut","23.06","11.34","10.65"]],8.6,9.2,first=[2])
    para(14,140,"Predictions in Pa from the nine marked taps with edge feed. Lower is better. X500 tests positions alone. A straight tube at the same position has the same prediction.",128,9.4,4.5)
    label(151,100,"CHECK A DIFFERENCE BEFORE ANY FULL PANEL")
    para(151,109,"With lane 1 shut, no active intake lies between 25 and 1,175. The predicted drop across that interval is 38.97 Pa for every layout if the sheet retains 1.87 × 10^-6 m²/s. A mismatch calls for a leak, wetting or fabric check.",129,9.6,4.6)
    para(151,137,"Use three independent lots, both dry and drained, and preserve all stops. Compare absolute meter bounds. An apparent win with mismatched inlet flows is inconclusive.",129,9.6,4.6)
    box(14,164,269,23,CREAM)
    label(20,172,"STOP AT THE LAB LIMIT OR BELOW THE 100 Pa COMPARISON CEILING",RUST)
    text(20,180,"A stopped run is a hold. Avoid extrapolating a partial pressure curve or counting a tube-spacing result as evidence for a loop.",9.5,INK,span=258)
    footer()


def comparison():
    page(5,"PANEL COMPARISON","Damage width changes which layout wins")
    label(14,41,"PEAK SHEET PRESSURE     /     Pa     /     LOWER IS BETTER")
    label(160,41,"EXACTLY WHICH TEST?")
    para(160,51,"Feed 0.576 L/s over 122 m². Move 5% into a localized patch at the left edge, 43% along the panel. Disable a 508 mm length next to the midline. Keep the original sheet intact.",122,9.8,4.7)
    para(160,77,"Top row fixes the positions at 850, 1,200, 2,800 and 3,150. Only the returns change. The next rows use each design's own positions and slide the specified damage width across all lanes.",122,9.8,4.7)
    para(160,105,"A 500 mm fault can span two P4 lanes spaced 350 apart, but only one U4 lane. If damage is narrow, the simpler layout deserves the first bid.",122,9.8,4.7)
    for j,(s,vals) in enumerate([("Same centers  /  lanes 1 and 2",(53.16,150.97,159.66)),
                                ("Own centers  /  500 wide",(53.16,30.77,71.19)),
                                ("Own centers  /  1,500 wide",(53.16,83.41,71.19))]):
        y=50+j*32
        text(14,y,s,9.3,INK,BOLD)
        for i,(key,col,val) in enumerate(zip(("P4","U4","E4"),(GREEN,BLUE,SLATE),vals)):
            cy=y+5+6.8*i
            text(14,cy+3.1,key,8,INK,BOLD)
            box(26,cy,val*.63,4,col)
            text(29+val*.63,cy+3.3,f"{val:.2f}",8,INK,BOLD)
        line(89,y+3.6,89,y+23.5,CLAY,.4)
    text(14,145,"Orange line at 100 Pa. Same sheet property as page 4.",8.3,GRAY)
    text(160,138,"D4 scores 15.95 Pa in the 500 wide test.",10,GREEN,BOLD)
    text(160,145,"It has two end headers held at ideal pressure.",9,GRAY)
    bottom("THE CLAIM TO CHALLENGE",
           "Use returns only where the expected fault pattern and prices support them. No measured failure rates were used. In the separate 10% patch test, P4 reaches 128.74 Pa. A wet intake or a blocked common duct could stop the entire panel.",154)
    footer()


def money():
    page(6,"BUYER REVIEW","How much extra work can the returns pay for?")
    label(14,41,"PER 122 m² ACTIVE PANEL     /     BEFORE TRIM OR CONNECTORS")
    rows=[
        ["Option","Tube","Ends","Header rows","What to price"],
        ["P4 nested","131.07 m","8","1 center","4 flat loops, seals and fit"],
        ["U4 adjacent","128.27 m","8","1 center","Same number of returns"],
        ["E4 straight","122.00 m","8","1 center","8 blind tips"],
        ["D4 straight","122.00 m","8","2 ends","Access to both edges"],
        ["S6 straight","183.00 m","6","1 end","6 blind tips"],
        ["S8 straight","244.00 m","8","1 end","8 blind tips"]]
    table(14,47,[34,26,17,29,64],rows,9,9,first=[1])
    label(193,41,"REQUEST THE LOWER BID FIRST")
    para(193,50,"A second accessible header can favor D4. P4 spends 9.07 m of extra tube and four turns to avoid it. Price the longer footprint, any lost active area and all labor.",89,9.7,4.7)
    para(193,80,"Against U4, the same two coils make the same three panels. Require measured service savings before paying a premium.",88,9.7,4.7)
    box(14,119,269,32,MIST)
    label(20,128,"THE SMALLEST ORDER     /     REQUEST A QUOTE, NO EQUIPMENT COMMITMENT")
    para(20,137,"One C64 blank. Two smooth inlet witnesses. The X500 layout comparison on three independent lots. Ask for effective wet conductance, a blank leakage record, assembly time, and a separate installed quote against the lowest qualifying alternative.",256,9.6,4.6)
    bottom("NO SUBSIDY OR GAS SALES IN THE PURCHASE CASE",
           "Saving 51.93 m against S6 is worth about £48 to £51 at two sports-drain retail prices. That is a material proxy only. It excludes two extra ends, stock waste, qualification, labor and the need for compatible tubes. See OFFER.md for the actual bid test.",156)
    footer()

def large():
    p.ITEM="F6"
    page(7,"HIGHER FLOW","Cross the tubes only when the lower-cost tests fail")
    label(14,41,"REV B     /     ONE END OF THE ACTIVE FACE")
    box(14,47,144,96,MIST)
    for a,b,h,col in [(57,81,110,TEAL),(109,133,110,TEAL),(69,121,138,BLUE)]:
        if col==BLUE:
            for y in (69,121):
                box(111,y-5,10,10,WHITE,NAVY)
        path(bend(a,b,h,6,42),col,1.7)
    for i,y in enumerate((57,69,81,109,121,133)):
        text(37,y+1,f"{[220,720,1660,2340,3280,3780][i]:,}",8.5,INK,BOLD,"r")
        disk(51,y,3,WHITE,NAVY)
        text(51,y+1,str(i+1),8.3,INK,BOLD,"m")
    label(47,94,"40 mm LIFT ON THE BLUE PATH",BLUE)
    text(47,100,"B55 supports at both crossings",8.3,GRAY)
    label(168,41,"PAIRED BY LANE     /     THREE RETURNS PER SIDE")
    table(168,48,[31,24,26,34],[
        ["Pair","Level","Count","Blank each"],
        ["1 to 3","0","2","32,637"],
        ["2 to 5","+40","2","34,112"],
        ["4 to 6","0","2","32,637"]],8.7,9.2,first=[2])
    para(168,91,"Two sides consume 198,772 before kerf. Each end carries 200 of stock. Trim to 16 beyond the active face for the metric witness. Use the complete assembly to avoid overlapping the center tails.",114,9.6,4.6)
    para(168,119,"All turns use R120. Lower legs run 80 before turning. The upper path rises across 150 using two R150.625 arcs, runs level to 250 and turns across at 370.",114,9.6,4.6)
    text(14,149,"Layout is schematic. Use returns/rev-B/turns.dxf and center/metric/F6-assembled.step.",8.3,GRAY)
    bottom("HIGH FLOW IS A SEPARATE STRESS     /     3.05 L/s UNIFORM CLEAN AIR",
           "With the first two lanes blocked at the center on both halves and both duct ends open, the model gives 94.88 Pa. Blocking the first three pickups instead gives 148.49 Pa. Localized input, compression and moisture can erase the margin.",155)
    footer()


def block():
    page(8,"CROSSING CHECK","The spacer must keep both tubes round")
    label(14,41,"B55     /     ORTHOGONAL SECTIONS")
    for i,x in enumerate((24,101)):
        k=1.03
        y=54
        for z,t,col in ((0,20,MINT),(20,40,FADE),(60,20,MINT)):
            box(x,y+z*k,55*k,t*k,col,GREEN)
        for a in (6.25,48.75):
            box(x+(a-2.75)*k,y,5.5*k,80*k,WHITE,GRID)
        b=20+40*i
        u=x+27.5*k
        box(x,y+(80-b-15)*k,55*k,30*k,WHITE,GRAY)
        box(x,y+(80-b-12.5)*k,55*k,25*k,TEAL)
        box(x,y+(80-b-9.15)*k,55*k,18.3*k,WHITE)
        disk(u,y+b*k,15*k,WHITE,NAVY,.3)
        disk(u,y+b*k,12.5*k,BLUE)
        disk(u,y+b*k,9.15*k,WHITE)
        dim(x,x+55*k,144,"55")
    text(91,50,"Split at both bore axes",8.2,GRAY,REG,"m")
    label(171,41,"THREE PLATES     /     20 + 40 + 20")
    para(171,50,"Cut two perpendicular 30 bores, one through each split. Centers sit 20 and 60 above the bottom. Four 5.5 through holes are 21.25 each side of the two plan centerlines. Restraint design belongs to the lab.",110,9.6,4.7)
    label(171,84,"REJECT RUBBING OR DEFORMATION")
    para(171,92,"A 25.5 outside diameter witness, offset 0.4 and tilted 2.5 degrees, has a nominal radial margin of 0.64. At 5 degrees it interferes by 0.60. A load estimate is no substitute for creep and wear tests.",111,9.6,4.7)
    text(171,126,"returns/rev-B/B55.step",9,GREEN,MONO)
    text(171,134,"returns/rev-B/F6-window.step",9,GREEN,MONO)
    text(171,142,"returns/rev-B/B55-check.csv",9,GREEN,MONO)
    bottom("WHAT THE DRAWINGS LEAVE OPEN",
           "Review with a geosynthetics laboratory. Keep assemblies separate from waste and operating equipment. Test only clean air and clean water with independent guarding. Read BENCH.md, OFFER.md and EVIDENCE.md before requesting samples.",153)
    footer()


def build(out):
    out.parent.mkdir(exist_ok=True,parents=True)
    p.ITEM="P4"
    p.ISSUE="LAB 01"
    p.MAX=8
    p.c=canvas.Canvas(str(out),pagesize=(297*mm,210*mm),invariant=1)
    p.c.setTitle("P4   /   Planar returns for waste gas collection research")
    p.c.setAuthor("Resolve Global Warming")
    for fn in [overview,pattern,manifold,coupon,comparison,money,large,block]:
        fn()
    p.c.save()


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("out",type=Path)
    build(ap.parse_args().out)
