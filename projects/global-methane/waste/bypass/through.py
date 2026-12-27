"""Standalone R3 review sheets. All results are modeled."""
from pathlib import Path
import argparse
import math
from review import (p,canvas,mm,page,footer,label,text,para,box,disk,dim,arrow,
    line,path,bend,table,TEAL,BLUE,GREEN,NAVY,WHITE,MIST,GRAY,RUST,BOLD,CREAM,
    INK,GRID,MONO,LIGHT,MINT,CYAN,bottom)


def overview():
    page(1,"THROUGH WINDOW","One fewer collector row for three panels")
    box(14,37,269,80,LIGHT)
    label(20,46,"TOP VIEW     /     FOUR CONTINUOUS U PIECES     /     ACTIVE AREA 366 m²")
    text(276,46,"Schematic, tube spacing exaggerated",8.5,GRAY,align="r")
    for x in (70,148,226):
        box(x-4,53,8,52,NAVY)
    for j in (-1,1):
        for a,b,u,col in [(60,98,112,TEAL),(70,88,101,BLUE)]:
            path([(148+j*x,y) for x,y in bend(a,b,u,5,2)],col,2.1)
            for y in (a,b):
                disk(148+j*78,y,1.9,WHITE,col,.4)
                for d in (-1,1):
                    disk(148+j*78+.8*d,y,.45,NAVY)
    for y in (60,70,88,98):
        arrow(77,y,101,y,WHITE,.55)
    for x,cap in [(70,"OUTER ROW CLOSED"),(148,"CENTER OPEN"),(226,"OUTER ROW OPEN")]:
        text(x,112,cap,8,RUST if x==70 else GREEN,BOLD,"m")
    line(65,51,75,51,RUST,1.6)
    line(65,106,75,106,RUST,1.6)
    for x,tag,n,s in [(14,"SHARED STRAIGHT CONTROL","4 rows","366 m of straight tube"),
                      (108,"CONTINUOUS OPTION","3 rows","375.58 m including crossings"),
                      (201,"LOST OUTSIDE ROW","55.82 Pa","P4 baseline with open runs")]:
        label(x,126,tag)
        text(x,138,n,17,NAVY,BOLD)
        text(x,146,s,9,GRAY)
    bottom("THE FIRST PURCHASE DECISION",
           "Price one 600 mm duct and two witness patterns. Each outer tube can vent into the duct or continue to the center. A failed branch leaves a route only if the tube stays open. If four ordinary rows cost less at the same duty, keep them.",154)
    footer()


def windows():
    page(2,"LAB DRAWING","Test the opening and the remaining wall together")
    label(14,42,"W4     /     TWO THROUGH BORES")
    label(155,42,"W4S     /     FOUR SINGLE WALL OPENINGS")
    for i,cx in enumerate((77,219)):
        y=75
        scale=1.63
        box(cx-63,48,126,56,LIGHT)
        box(cx-32*scale,48,64*scale,56,NAVY)
        box(cx-25*scale,48,50*scale,56,MIST)
        box(cx-61,y-12.5*scale,122,25*scale,TEAL)
        box(cx-61,y-9.15*scale,122,18.3*scale,WHITE)
        for j,x in enumerate((-7.5,7.5) if i==0 else (-12,-4,4,12)):
            for d in ((1,-1) if i==0 else ((-1,1)[j%2],)):
                a=cx+x*scale
                start=y+d*9.1*scale if d>0 else y+d*12.6*scale
                box(a-3*scale,start,6*scale,3.5*scale,CREAM)
                arrow(a,y+d*6*scale,a,y+d*15.2*scale,RUST,.32)
        for t in (-25,25):
            line(cx+t*scale,104,cx+t*scale,108,GRAY,.2)
        dim(cx-25*scale,cx+25*scale,110,"50 clear")
        text(cx,118,"Centers at ±7.5" if not i else "Centers at -12, -4, +4, +12",9,INK,BOLD,"m")
    table(14,125,[70,30,30],[
        ["Section comparison","W4","W4S"],
        ["Net wall area","82.1%","91.1%"],
        ["Weak section modulus","65.7%","74.9%"],
        ["First clipping at shift","14.5 mm","10.0 mm"]],8.5,9.2,first=[2])
    para(154,128,"Cut from a smooth 400 mm witness. Outside 25, inside 18.30. Center at 200. Both patterns expose 113.1 mm². Use the W4S layer names for face orientation.",127,9.8,4.7)
    para(154,150,"The duct has a 32 bore in each opposed 7 mm wall. Seal and support independently. Drawings omit seals.",127,9.5,4.5)
    box(14,166,269,21,CREAM)
    label(20,174,"DIMENSIONS FOR REVIEW ONLY",RUST)
    text(20,182,"Equal open area does not establish flow or strength. Use the blank first. Reject a test for wear, distortion, leakage or unresolved onset.",9.3,INK)
    footer()


def results():
    page(3,"SELECTION","When does the extra flow path pay for itself?")
    label(14,42,"CALCULATED PEAK SHEET PRESSURE     /     Pa")
    table(14,48,[86,37,37],[
        ["Condition","Nested P4","Adjacent U4"],
        ["Intact","18.74","14.67"],
        ["Middle row unavailable","37.96","33.84"],
        ["One outer row unavailable","55.82","51.69"],
        ["Outer outage with an edge patch","95.74","59.78"],
        ["Outer outage and two cuts there","90.49","123.07"],
        ["Middle outage and two outer cuts","177.81","154.70"]],9,9.3,first=[3])
    label(184,42,"QUOTE THE STRAIGHT CONTROL")
    para(184,51,"Four ordinary shared rows give about 29.2 Pa after any single row outage. Removing one row saves a 4 m run but adds continuous parts up to 94.4 m long. Both designs require 24 seals.",98,9.8,4.7)
    label(184,84,"THE LARGEST UNCERTAINTY")
    para(184,93,"If the usable window area falls from 60% to 15% and the duct losses increase, losing only the middle row gives 129.47 Pa for nested turns.",98,9.8,4.7)
    para(14,121,"Each panel contributes 0.576 L/s of air. The patch moves 5% of one panel's feed to the edge. A loss of four tubes at an outer crossing can isolate 61 m². Neither failure frequency nor gas recovery is measured.",160,9.6,4.6)
    label(184,125,"ORDER OF TESTS")
    para(184,134,"Leakage, branch loss, open run, simultaneous split flow, wet recovery, handling and long-run durability.",98,9.6,4.5)
    bottom("USE THE PACKAGE     /     R3.md   •   continuous/   •   templates/w4.csv   •   OFFER.md",
           "Request actual costs for all parts and operations. Give the proposed design no policy credits or gas premium. Reject it if the delivered control is cheaper or the opening moves outside its measured tolerance. No avoided methane is assigned.",154)
    footer()


def rebalanced():
    page(4,"P600","A different spacing with the same two coils")
    label(14,42,"TRANSVERSE POSITION     /     4,000 WIDE     /     RECEIVER VIEW")
    for y,code,positions,col in ((55,"P4",(850,1200,2800,3150),BLUE),
                                 (78,"P600",(600,1450,2550,3400),TEAL)):
        text(14,y+1.2,code,10,col,BOLD)
        box(39,y-4,237,8,LIGHT)
        line(39,y,276,y,NAVY,.6)
        for x in positions:
            u=39+237*x/4000
            disk(u,y,2.75,col)
            text(u,y+9,str(x),8.7,INK,BOLD,"m")
    label(14,98,"MODELED PEAK PRESSURE     /     Pa     /     60% EFFECTIVE AREA")
    table(14,103,[85,32,32],[
        ["Condition","P4","P600"],
        ["Intact","18.74","13.40"],
        ["One outer row unavailable","55.82","50.56"],
        ["Outer outage with edge patch","95.74","75.45"],
        ["Middle outage and two outer cuts","177.81","161.57"]],8.6,9.2,first=[3])
    label(173,98,"SHARED STRAIGHT CONTROL")
    para(173,107,"On the same four axes the conventional four rows need 25.37 Pa after one row is lost. With evenly spaced lanes they need 23.53 Pa.",109,9.6,4.5)
    para(173,129,"Each P600 coil supplies a 95,045 and a 93,145 blank. W4 positions along each leg are unchanged. See R3-P600-cuts.csv.",109,9.6,4.5)
    bottom("DO NOT MIX THE THREE DRAWING SETS",
           "Use the P600 receiver locations on all three rows. The full P600 assembly uses nested turns and the same W4 coupons. A center outage plus a pair of cuts still fails the 100 Pa comparison. Check wet performance and installation cost first.",154)
    footer()


def build(dst):
    dst.parent.mkdir(exist_ok=True,parents=True)
    p.c=canvas.Canvas(str(dst),pagesize=(297*mm,210*mm),invariant=1)
    p.c.setTitle("R3   /   Through-window test for waste gas collection")
    p.c.setAuthor("Resolve Global Warming")
    p.MAX=4
    p.ITEM="R3"
    p.ISSUE="LAB 01"
    for fn in (overview,windows,results,rebalanced):
        fn()
    p.c.save()


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("out",type=Path)
    build(ap.parse_args().out)
