"""Four landscape A4 prototype drawings. Requires ReportLab."""
import math
import sys
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor

INK = "#142f3f"
NOTE = "#385361"
GREEN = "#077468"
SEA = "#63d9bb"
PALE = "#e9f7f3"
SKY = "#aabecd"
GRAY = "#d4dfe5"
WHITE = "#ffffff"
RED = "#a13d20"
FONT="Helvetica"
BOLD="Helvetica-Bold"


def line(x,y,u,v,c=INK,w=.22):
    doc.setLineWidth(w)
    doc.setStrokeColor(HexColor(c))
    doc.line(x,210-y,u,210-v)


def txt(x,y,s,size=9,c=INK,font=FONT,anchor="l"):
    doc.setFillColor(HexColor(c))
    doc.setFont(font,size/mm)
    {"l":doc.drawString,"c":doc.drawCentredString,"r":doc.drawRightString}[anchor](x,210-y,s)


def label(x,y,s):
    txt(x,y,s,8,GREEN,BOLD)


def para(x,y,s,dy=5,size=9.5,color=NOTE):
    for i,l in enumerate(s.split("|")):
        txt(x,y+i*dy,l,size,color)


def poly(p,fill,out=INK,w=.22):
    doc.setStrokeColor(HexColor(out))
    doc.setFillColor(HexColor(fill))
    doc.setLineWidth(w)
    path=doc.beginPath()
    path.moveTo(p[0][0],210-p[0][1])
    for x,y in p[1:]:
        path.lineTo(x,210-y)
    path.close()
    doc.drawPath(path,stroke=1,fill=1)


def rect(x,y,w,h,col=PALE,out=PALE):
    poly([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],col,out)


def arrow(x,y,u,v,c=GREEN,w=.35):
    a=math.atan2(v-y,u-x)
    line(x,y,u,v,c,w)
    poly([(u,v)]+[(u-2.2*math.cos(a+t),v-2.2*math.sin(a+t)) for t in [.38,-.38]],c,c,.1)


def dim(x,u,y,value):
    center=(x+u)/2
    line(x,y,u,y,NOTE,.15)
    for a in [x,u]:
        line(a,y-2,a,y+2,NOTE,.15)
        line(a-.6,y+.9,a+.6,y-.9,NOTE,.18)
    txt(center,y-1.5,value,8,NOTE,FONT,"c")


def hole(x,y,r):
    doc.setLineWidth(.24)
    doc.setStrokeColor(HexColor(INK))
    doc.setFillColor(HexColor(WHITE))
    doc.circle(x,210-y,r,fill=1,stroke=1)
    line(x-r-1.5,y,x+r+1.5,y,NOTE,.10)
    line(x,y-r-1.5,x,y+r+1.5,NOTE,.10)


def header(n,heading):
    doc.setPageSize((297*mm,210*mm))
    doc.scale(mm,mm)
    doc.setLineJoin(1)
    label(14,12,"RGW    /    WASTE RECOVERY                                    R6    /    LAB FIXTURE")
    txt(283,12,"DESIGN REVIEW     /     REV A     /     "+str(n)+" OF 4",8,NOTE,BOLD,"r")
    line(14,16,283,16,INK,.42)
    txt(14,29,heading,22,INK,BOLD)


def footer():
    line(14,195,283,195,GRAY,.28)
    txt(14,202,"CLEAN SURROGATES ONLY     /     MACHINIST REVIEW REQUIRED     /     ALL DIMENSIONS IN MM",7.5,NOTE,BOLD)
    line(233,201,283,201)
    for p in range(233,284,10):
        line(p,200,p,202)
    txt(258,199,"50 mm check at 100%",7,NOTE,FONT,"c")
    doc.showPage()


def assembly():
    """An axonometric exploded view of the dimensioned parts."""
    def project(x,y,z):
        return (88 + 1.03*x - .69*y,122 + .29*x + .48*y - 1.08*z)
    def face(points,col,edge=INK,w=.18):
        poly([project(*p) for p in points],col,edge,w)
    def top(x,y,z,w,h,color):
        face([(x,y,z),(x+w,y,z),(x+w,y+h,z),(x,y+h,z)],color)
    def ring(x,y,z,r,color):
        face([(x+r*math.cos(i*math.pi/16), y+r*math.sin(i*math.pi/16),z)
              for i in range(32)],color)
    def front(x,y,z,w,h,color):
        face([(x,y,z),(x+w,y,z),(x+w,y,z+h),(x,y,z+h)],color)
    def end(x,y,z,w,h,color):
        face([(x,y,z),(x,y+w,z),(x,y+w,z+h),(x,y,z+h)],color)
    top(-60,-24,-27,120,24,SKY)
    front(-60,0,-28,120,1,NOTE)
    face([(60,0,-28),(60,0,-27),(60,-24,-27),(60,-24,-40)],NOTE)
    for x in (-54,54):
        ring(x,-17,-27,2,INK)
        a,b=project(x,-17,-27)
        u,v=project(x,-17,32)
        doc.setDash([1.6,.9])
        line(a,b,u,v,NOTE,.2)
        doc.setDash()
    top(-48,-24,.2,96,45,SEA)
    front(-48,21,0,96,.2,GREEN)
    for i in range(16):
        x=-46+6*i
        top(x,-24,1.5,2,45,PALE)
        end(x+2,-24,.2,45,1.3,GREEN)
        front(x,21,.2,2,1.3,GREEN)
    top(-60,-24,32,120,24,GRAY)
    front(-60,0,22,120,10,SKY)
    end(60,-24,22,24,10,NOTE)
    for x in (-54,54):
        ring(x,-17,32,2.25,WHITE)
        ring(x,-17,32,.85,INK)
    for x in (-30,30):
        ring(x,-12,32,2.5,INK)
    for x in (-54,54):
        # Exploded shank and head.
        a,b=project(x,-17,35)
        u,v=project(x,-17,51)
        line(a,b,u,v,NOTE,3.7)
        line(a-.9,b,u-.9,v,SKY,.5)
        line(u,v,u,v-4,INK,6.2)
        ring(x,-17,55,3.5,SKY)
        ring(x,-17,55,1.5,INK)


def first():
    header(1,"A continuous wiping edge with a ribbed back")
    assembly()
    txt(62,41,"EXPLODED VIEW",8,NOTE,BOLD)
    txt(62,46,"R6.step includes a flat test plate.",8,NOTE)
    label(184,42,"01    /    LAB QUESTION")
    para(184,50,"Can sixteen ribs carry the working load while a thin|web follows shallow grooves? Test against a plain|strip and a commercial soft lip at matched force.|Measure solids in the receiver and drag separately.")
    line(184,74,283,74,GRAY)
    label(184,83,"02    /    BUILD ONE COMMON HOLDER")
    para(184,91,"One upper jaw, one tapered lower jaw, two M4 x 16|cap screws and an interchangeable insert. The rear|ends sit flush. The uninterrupted face contacts the|test plate. All screw geometry is schematic.")
    label(184,121,"03    /    ORDER CONTROLS WITH THE SAMPLE")
    para(184,129,"Make R6, a same-reach plain strip (P21) and a short|plain strip (P8) first. P6 tests the clearance limit.|R8 tests wider rib spacing. Compare on both surfaces|before committing to tooling.")
    rect(14,174,269,15)
    txt(18,180,"Decision",10,GREEN,BOLD)
    txt(42,180,"Use clean plates on a guarded laboratory stage. No plant installation, food use or waste handling is authorized by these drawings.",9,INK)
    txt(42,185,"Stop on loss of tip contact, clamp slip, unexpected force or visible damage. The fixture has not been fabricated or load rated.",9,INK)
    footer()


def second():
    header(2,"Machine the jaws and check the incoming sections")
    for u in [18,159]:
        upper=u==18
        label(u,40,"TOP JAW     /     PLAN 1:1" if upper else "LOWER WEDGE     /     PLAN 1:1")
        dim(u,u+120,50,"120")
        rect(u,54,120,24,"#edf2f5",INK)
        for dx in (6,114):
            hole(u+dx,61,2.25 if upper else 2)
        if upper:
            for dx in (30,90):
                hole(u+dx,66,2.5)
        txt(u+60,76,"BLADE EXIT",7,NOTE,BOLD,"c")
        txt(u+60,86,"24 deep. Hole positions from left and rear edges.",8.5,NOTE,FONT,"c")
    para(18,94,"120 x 24 x 10. Two Ø4.5 through at (6,7) and (114,7).|Two M5 x 0.8 through at (30,12) and (90,12) for a lab head.|Limit adapter screw penetration to 6. Keep the underside flat.",4.6,8.5)
    para(159,94,"Two M4 x 0.7 through at (6,7) and (114,7). Tap from flat face.|Depth tapers from 13 at rear to 1 at exit. Hole axes are normal|to the flat clamping plane. Remove burrs. Keep the wedge flat.",4.6,8.5)
    line(14,110,283,110,GRAY)
    label(18,119,"R6    /    PARTIAL END SECTION   6:1")
    poly([(18,146),(138,146),(138,144.8),(114,144.8),(114,137),(102,137),
          (102,144.8),(78,144.8),(78,137),(66,137),(66,144.8),(42,144.8),
          (42,137),(30,137),(30,144.8),(18,144.8)],SEA)
    dim(30,42,134,"2")
    dim(42,66,134,"4")
    dim(66,102,134,"6 pitch")
    para(18,154,"Flat face below. Start the first rib 2 from the left edge. Repeat|16 times. End with 2 clear. Overall 1.50, web 0.20. Extrude the|same section through the 24 heel and 21 free length.",4.6,8.5)
    label(159,119,"INSERT SCHEDULE    /    ALL 96 WIDE")
    for xx,key in zip([159,178,195,211,230,247,264],["ID","Total","Free","Stock","Web","Pitch","Ribs"]):
        txt(xx,130,key,8,NOTE,BOLD)
    entries=[("R6","45","21","1.50","0.20","6","16 x 2"),
             ("R8","45","21","1.50","0.25","8","12 x 2"),
             ("P21","45","21","1.00","-","-","-"),
             ("P8","32","8","0.50","-","-","-"),
             ("P6","30","6","0.35","-","-","-")]
    for i,entry in enumerate(entries):
        y=137+i*6
        for x,key in zip([159,178,195,211,230,247,264],entry):
            txt(x,y,key,8.5,INK,BOLD if key==entry[0] else FONT)
    rect(14,172,269,17)
    para(18,178,"Quote machined aluminum jaws and polypropylene inserts. Request +/-0.10 on lengths, +/-0.03 on stock and +/-0.04 on the web.|Record actual section, jaw flatness, root radius and tip straightness. Inspect for warp, steps, cracks and sharp edges. DXFs show nominal XZ profiles.",5.1,9,INK)
    footer()


def third():
    header(3,"Verify the dry pass before measuring recovery")
    label(14,41,"SIDE VIEW    /    R6 AT FIRST TOUCH    /    2.25:1")
    def side(y,z):
        return (139+2.25*(.866025404*(y-21)+.5*z),125+2.25*(.5*(y-21)-.866025404*z))
    def draw(points,col):
        poly([side(*p) for p in points],col)
    draw([(-24,0),(-24,-13),(0,-1),(0,0)],SKY)
    draw([(-24,0),(21,0),(21,1.5),(-24,1.5)],SEA)
    draw([(-24,1.5),(0,1.5),(0,11.5),(-24,11.5)],GRAY)
    rect(15,125,151,12,GRAY,INK)
    txt(20,132,"4    /    SUPPORTED PLATE",8.5,NOTE,BOLD)
    arrow(88,131,153,131)
    txt(120,135,"plate travel",7.5,GREEN,FONT,"c")
    line(115,125,139,125,NOTE,.15)
    txt(111,121,"30°",9,NOTE,BOLD)
    arrow(89,51,89,72)
    txt(94,57,"vertical load",8.5,GREEN,BOLD)
    txt(94,62,"tare the holder",8,NOTE)
    line(57,100,57,125,GREEN,.18)
    txt(42,111,"check",8,NOTE)
    txt(42,116,"gap",8,NOTE)
    label(180,41,"01    /    REFERENCE")
    para(180,49,"Hold the insert at 30° to the plate, pointing downstream.|The lower jaw must clear the surface, the applied film|and any accumulating material throughout the stroke.|No screws or rigid corners may approach the plate.")
    label(180,78,"02    /    FORCE")
    para(180,86,"Use a qualified, guarded force stage. Approach on a|clean, stationary plate first. Start unloaded. A reference|of 9.6 N across 96 mm is a comparison setting, subject|to independent lab review. Measure both force axes.")
    label(180,115,"03    /    CHECK BOTH PLATES")
    para(180,123,"Compare the flat plate with W16.step. The crest-to-valley|height is 0.40 over a 16 pitch. Align the width centers.|Keep all procedures on the bench. No powered belt.")
    line(14,145,283,145,GRAY)
    label(15,154,"PLATE TOP VIEW    /    SCHEMATIC")
    rect(16,159,143,27,"#eef2f4",INK)
    rect(77,164,25,17,SEA,GREEN)
    rect(16,159,33.5,27,PALE,GREEN)
    txt(32.75,173,"receiver",8,GREEN,BOLD,"c")
    txt(89.5,173,"patch",8,GREEN,BOLD,"c")
    arrow(123,179,52,179)
    txt(123,168,"start",8,INK,BOLD,"c")
    txt(12,174,"120",8,NOTE,FONT,"r")
    txt(153,183,"200",8,NOTE,FONT,"r")
    label(180,154,"04    /    ONE STROKE")
    para(180,162,"Reference the tip at 0 with 50 to the downstream end.|In plate coordinates sweep from 0 to -100. Place the|35 × 72 patch between -65 and -30. Test the split|plate on sheet 4. Count only material delivered to|the receiver. Log manual transfer separately.",4.9,9.5)
    footer()


def fourth():
    header(4,"Compare a plain insert using a removable receiver")
    label(14,41,"P6    /    0.35 THICK    /    6 FREE LENGTH    /    45° TRIAL")
    txt(14,49,"Same jaws. Substitute P6 and rotate the holder by 15°. Zero the new tip position.",9.3,NOTE)
    label(14,62,"TOP VIEW     /     NOMINAL TIP STOPS ON THE TRACK")
    rect(17,72,37.52,84,PALE,GREEN)
    rect(54.6,72,122.4,84,"#f4f7f7",INK)
    rect(85,88.8,28,50.4,SEA,GREEN)
    txt(99,116,"patch",10,INK,BOLD,"c")
    for x in (57,137):
        line(x,79,x,148,INK,.32)
    txt(60,85,"stop",8.5,INK,BOLD)
    txt(140,85,"start",8.5,INK,BOLD)
    arrow(137,144,57,144)
    txt(35.75,114,"receiver",8.5,GREEN,BOLD,"c")
    txt(151,114,"track",8.5,NOTE,BOLD,"c")
    dim(17,54.52,68,"46.90")
    dim(54.6,177,68,"153")
    dim(57,137,164,"100 travel")
    txt(17,174,"The slot is 0.10 wide. The receiver ends at -103.10 and the track starts at -103.",9.2,NOTE)
    txt(17,182,"Flat or W16 profile, 120 wide. Support the two pieces separately on the 8 thick backing.",9.2,NOTE)
    label(189,41,"FIRST FIT")
    para(189,49,"Use the unloaded P6-45 STEP models. Hold the|parts flush and align the wave crests. Verify the|tip stays on the main plate and all hardware|clears both pieces under load. Stop before the|seam even with tracking error.",4.8,9.4)
    label(189,85,"ONE WEIGHING BOUNDARY")
    para(189,93,"Weigh the dry receiver. After the pass, secure|the stage, separate the receiver and reweigh.|Keep material on the blade, track, in the slot|or on the backing in separate accounts. Record|losses and manual work.",4.8,9.4)
    label(189,130,"WHY QUOTE P6 FIRST")
    para(189,138,"On 128 calculated surfaces, P6 at 45° had a|smaller 90th percentile gap than R6 at 30°.|It also left less room for the accumulated bead.|Test both and a commercial blade at matched|force. Reject a part that leaves less usable|material after accounting for labor and wear.",4.8,9.4)
    txt(189,181,"No measured mass recovery or methane benefit.",9,RED,BOLD)
    footer()


if __name__=="__main__":
    doc=canvas.Canvas(sys.argv[1],pagesize=(297*mm,210*mm),invariant=1)
    doc.setTitle("R6 | Clean coupon fixture | Design review A")
    doc.setAuthor("Resolve Global Warming")
    first()
    second()
    third()
    fourth()
    doc.save()
