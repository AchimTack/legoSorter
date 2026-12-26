# Erzeugt die SolidCraft-Befehle fuer das Sortiermodul (Masse hier aendern).
# python sorter_build.py  &&  solidcraft-cli run sorter_build.json --save sorter.sc
# Schmale Schuette (nur dieses Teil, fuer 2 Papierboxen je Fenster, siehe paper_boxes/):
# python sorter_build.py narrow  &&  solidcraft-cli run sorter_chute_narrow_build.json --save sorter_chute_narrow.sc
# Dasselbe mit duennen Waenden, druckt viel schneller: python sorter_build.py narrow fast (-> sorter_chute_narrow_fast_build.json)
# Gehaeuse mit niedrigen Oeffnungen, eine je Papierbox: python sorter_build.py low  &&  solidcraft-cli run sorter_low_build.json --save sorter_low.sc
import json, sys
from math import *
LOW="low" in sys.argv[1:]; NARROW=LOW or "narrow" in sys.argv[1:]; FAST=NARROW and "fast" in sys.argv[1:]
WALL,FLOOR=(.8,2.) if FAST else (2.,2.4)   # Schuette: Wand und Rutschboden. Innenform und Unterseite (Nabe) bleiben gleich
FRONT,STEP=1.3,8.     # nur FAST: Boden hinter den Schrauben (ab x = STEP) so duenn. Stufe nur abwaerts, sonst haengen Teile
OUTLET=19.            # Auslaufbreite der schmalen Schuette bei r 83 (innen), die breite hat 38
LOW_TOP,LOW_REST,POST=52.,56.,3.  # nur LOW: Oberkante der Oeffnungen / an der Restbox, Breite des Stegs zwischen zwei Boxen
C=[]
def c(cmd,**p): C.append({"command":cmd,"params":p})
PHI=degrees(atan2(90.153,18.342))      # Saeulenwinkel des Kameramoduls
A=34.                 # Rutschwinkel
T=tan(radians(A)); ZO=28.   # Hoehe der Rutsche bei r 84 (Schuette selbst endet bei r 83)
RM=48.                # Oeffnung oben (Innenradius)
RAND=8.               # Wandhoehe ueber der Rutsche am oberen Ende
TOP=round(ZO+(84+RM)*T+RAND,1)
H=round(TOP-16)       # Trichter ragt 16 mm ins Kameramodul (Klappe schwenkt bis 19,6)
PT=ZO+25              # Oberseite Motorplatte
TT=PT-3               # Oberkante Motorturm
FO=ZO+35              # Oberkante Fenster (ohne Giebel)
PAD_D=6.; PAD_T=.6; PAD_FIT=.3   # PTFE-Gleitpunkte: Durchmesser, Dicke mit Kleber (nachmessen!), Spiel der Tasche im Durchmesser
PAD_R=26.; PAD_OUT=.2 # Nabe: Radius der 3 Punkte (laufen auf dem Gleitring), Ueberstand unter die Nabe
zf=lambda x: ZO+(84-x)*T               # Rutschflaeche
zc=lambda x: zf(x)-(2.4-FLOOR)/cos(radians(A))   # Rutschflaeche der Schuette mit duennem Boden
ub=lambda x: zf(x)-2.4/cos(radians(A))# Unterseite
XYp=lambda z:{"origin":[0,0,z],"x_dir":[1,0,0],"y_dir":[0,1,0]}
def rnd(p): return [[round(a,5) for a in q] for q in p]
def pol(r,a): return [r*cos(radians(a)),r*sin(radians(a))]
def poly(name,plane,pts):
    c("sketch.create",plane=plane,name=name); c("sketch.line",points=rnd(pts),closed=True); c("sketch.finish")
def radial(a): # Ebene mit x=radial nach aussen, y=z
    a=radians(a); return {"origin":[0,0,0],"x_dir":[cos(a),sin(a),0],"y_dir":[0,0,1]}
def facing(a): # Ebene senkrecht zum Radius, x=tangential, y=z, Normale nach aussen
    a=radians(a); return {"origin":[0,0,0],"x_dir":[-sin(a),cos(a),0],"y_dir":[0,0,1]}
def ext(name,sk,dist,op,tgt=None,body=None,**k):
    p=dict(sketch=sk,distance=dist,operation=op,name=name,**k)
    if tgt:p["targets"]=[tgt]
    if body:p["body_name"]=body
    c("solid.extrude",**p)
def rev(name,sk,op,tgt=None,body=None,**k):
    p=dict(sketch=sk,axis="Z",operation=op,name=name,**k)
    if tgt:p["targets"]=[tgt]
    if body:p["body_name"]=body
    c("solid.revolve",**p)
def cyl(name,d,h,base,op,tgt=None,body=None,axis=None):
    p=dict(diameter=d,height=h,base=[round(x,5) for x in base],operation=op,name=name)
    if axis:p["axis"]=axis
    if tgt:p["targets"]=[tgt]
    if body:p["body_name"]=body
    c("solid.cylinder",**p)
def cone(name,d1,d2,h,base,op,tgt,axis=None):
    p=dict(radius=d1/2,top_radius=d2/2,height=h,base=[round(x,5) for x in base],operation=op,name=name,targets=[tgt])
    if axis:p["axis"]=axis
    c("solid.cone",**p)
def rot(p,a):
    a=radians(a); return [p[0]*cos(a)-p[1]*sin(a),p[0]*sin(a)+p[1]*cos(a)]
def rpoly(name,z,pts,a): poly(name,XYp(z),[rot(p,a) for p in pts])
c("parameters.add",name="phi_S",expression="11 deg")
G="Sorter_Housing"
# Schwalbenschwanz im Grundriss: halbe Breite 4,5 bei r 87,4 und 7 bei r 92; off = Spiel je Seite
def dove(r0,r1,off):
    h=lambda r:4.5+(r-87.4)*2.5/4.6+off
    return [(r0,-h(r0)),(r1,-h(r1)),(r1,h(r1)),(r0,h(r0))]
# ---------- Gehaeuse ----------
SZ=ub(79)-1.76; cz=lambda r: SZ-(r-79)*T   # Schwelle unter dem Auslauf
poly("S_Shell",radial(PHI),[(85.6,0),(87.6,0),(87.6,H),(85.6,H),(85.6,cz(85.6)),(79,SZ),(79,SZ-2.5),(85.6,SZ-9.1)])
rev("Shell","S_Shell","new",body=G)
if LOW:   # Wand ueber den Oeffnungen 1,2 statt 2 mm, spart Material. Oben bleibt ein voller Rand
    poly("S_Thin_Wall",radial(PHI),[(85,LOW_REST+2),(85.6,LOW_REST+2),(86.4,LOW_REST+2.8),(86.4,H-4.8),(85.6,H-4),(85,H-4)]); rev("Thin_Wall","S_Thin_Wall","cut",G)
for i in range(3):
    a=PHI+90*i
    rpoly(f"S_Web_{i+1}",0,[(86.5,-4),(92,-4),(92,4),(86.5,4)],a); ext(f"Web_{i+1}",f"S_Web_{i+1}",H,"join",G)
    cyl(f"Pillar_{i+1}",10,H,pol(92,a)+[0],"join",G)
    cyl(f"Pin_{i+1}",5,3.4,pol(92,a)+[H],"join",G)
    cone(f"Pin_Chamfer_{i+1}",5,3.8,.6,pol(92,a)+[H+3.4],"join",G)
poly("S_Base_Ring",radial(PHI),[(72,0),(86.5,0),(86.5,3),(72,3)]); rev("Base_Ring","S_Base_Ring","join",G)
poly("S_Motor_Tower",radial(PHI),[(27,0),(29.4,0),(29.4,TT),(27,TT)]); rev("Motor_Tower","S_Motor_Tower","join",G)
for i,a in enumerate((60,180,300)):
    rpoly(f"S_Spoke_{i+1}",0,[(28.2,-9),(74,-9),(74,9),(28.2,9)],PHI+a); ext(f"Spoke_{i+1}",f"S_Spoke_{i+1}",3,"join",G)
    cyl(f"Floor_Hole_{i+1}",4.4,5,pol(57,PHI+a)+[-1],"cut",G)
for i,a in enumerate((0,120,240)):
    cyl(f"Tower_Boss_{i+1}",8,TT,pol(31.5,PHI+a)+[0],"join",G)
    cyl(f"Pilot_Hole_{i+1}",2.5,13,pol(31.5,PHI+a)+[TT-12],"cut",G)
for i,a in enumerate((90,270)):
    poly(f"S_Tower_Slot_{i+1}",facing(PHI+a),[(-9,8),(9,8),(9,ZO-4),(0,ZO+7),(-9,ZO-4)])
    ext(f"Tower_Slot_{i+1}",f"S_Tower_Slot_{i+1}",12,"cut",G,start_offset=22)
for k in range(8):
    w=PHI+22.5+45*k; n=k+1
    # Schwalbenschwanz (senkrecht): Box von oben aufsetzen; oben 1,5 mm schmaler als Einfuehrhilfe
    rpoly(f"S_Dovetail_{n}",0,dove(86.6,92,0),w); ext(f"Dovetail_{n}",f"S_Dovetail_{n}",8.5,"join",G)
    rpoly(f"S_Dovetail_Lead_{n}",8,dove(86.6,91.3,-.7),w); ext(f"Dovetail_Lead_{n}",f"S_Dovetail_Lead_{n}",2,"join",G)
    if LOW:   # je Papierbox eine Oeffnung, bei der Restbox eine gemeinsame. Obere Ecken 45 Grad, dazwischen kurze Bruecke
        e=degrees(POST/2/87.6); wins=[(w,26.,LOW_REST,10.)] if k==4 else [(w+q*(18.5+e)/2,18.5-e,LOW_TOP,6.) for q in (-1,1)]
        for j,(v,wa,top,cut) in enumerate(wins):
            m=f"{n}{'ab'[j]}"; hw=86.6*sin(radians(wa/2)); zb=top-cut
            poly(f"S_Window_{m}",radial(v),[(84.6,cz(84.6)-.3),(89.5,cz(89.5)-.3),(89.5,zb),(84.6,zb)])
            rev(f"Window_{m}",f"S_Window_{m}","cut",G,angle=f"{wa:g} deg",direction="symmetric")
            poly(f"S_Window_Top_{m}",facing(v),[(-hw,zb-2),(hw,zb-2),(hw,zb),(hw-cut,top),(cut-hw,top),(-hw,zb)])
            ext(f"Window_Top_{m}",f"S_Window_Top_{m}",20,"cut",G,start_offset=75)
        continue
    poly(f"S_Window_{n}",radial(w),[(84.6,cz(84.6)-.3),(89.5,cz(89.5)-.3),(89.5,FO),(84.6,FO)])
    rev(f"Window_{n}",f"S_Window_{n}","cut",G,angle="37 deg",direction="symmetric")
    poly(f"S_Gable_{n}",facing(w),[(-27.2,FO-2),(27.2,FO-2),(27.2,FO),(0,FO+28.5),(-27.2,FO)])
    ext(f"Gable_{n}",f"S_Gable_{n}",20,"cut",G,start_offset=75)
for i,k in enumerate((3,5,6,7)):        # Teiler ohne Saeule (0,2,4 = Saeulen; 1 = siehe unten)
    a=PHI+45*k
    poly(f"S_Divider_Diamond_{i+1}",facing(a),[(0,FO+9),(12,FO+24.2),(0,FO+39.4),(-12,FO+24.2)])
    ext(f"Divider_Diamond_{i+1}",f"S_Divider_Diamond_{i+1}",20,"cut",G,start_offset=75)
poly("S_Divider_Diamond_5",facing(PHI+45),[(0,FO+9),(12,FO+24.2),(0,FO+39.4),(-12,FO+24.2)]); ext("Divider_Diamond_5","S_Divider_Diamond_5",20,"cut",G,start_offset=75)
for i,k in enumerate((1,3,5,6,7)):
    poly(f"S_Cable_Hole_{i+1}",facing(PHI+45*k),[(-5.5,4),(5.5,4),(5.5,11),(0,16.5),(-5.5,11)])
    ext(f"Cable_Hole_{i+1}",f"S_Cable_Hole_{i+1}",20,"cut",G,start_offset=75)
# ---------- Motorplatte ----------
P="Motor_Plate"
cyl("Motor_Plate",58.8,3,[0,0,TT],"new",body=P)
for i,a in enumerate((0,120,240)):
    b=pol(31.5,PHI+a)
    cyl(f"Plate_Ear_{i+1}",9,3,b+[TT],"join",P); cyl(f"Plate_Hole_{i+1}",3.4,5,b+[TT-1],"cut",P)
    cone(f"Plate_Countersink_{i+1}",3.4,6.4,1.5,b+[PT-1.5],"cut",P)
# Gleitring: 0,3 mm Luft zur Nabenscheibe, begrenzt das Kippen der Schuette
poly("S_Glide_Ring",radial(PHI),[(24.4,PT-.5),(27.5,PT-.5),(27.5,PT+.7),(24.4,PT+.7)]); rev("Glide_Ring","S_Glide_Ring","join",P)
cyl("Motor_Collar_Hole",9.8,5,[0,0,TT-1],"cut",P)
for s,n in((1,1),(-1,2)):
    b=rot((-8,17.5*s),PHI)
    cyl(f"Motor_Hole_{n}",3.4,5,b+[TT-1],"cut",P); cone(f"Motor_Countersink_{n}",3.4,6.4,1.5,b+[PT-1.5],"cut",P)
rpoly("S_Hall_Pocket",PT,[(19.2,-2.4),(22.8,-2.4),(22.8,2.4),(19.2,2.4)],PHI); ext("Hall_Pocket","S_Hall_Pocket",-1.8,"cut",P)
rpoly("S_Hall_Leads",PT,[(16.2,-2.4),(19.3,-2.4),(19.3,2.4),(16.2,2.4)],PHI); ext("Hall_Leads","S_Hall_Leads",-4,"cut",P)
# ---------- Motor (Referenz) ----------
M="Motor_28BYJ48"; b=rot((-8,0),PHI)
cyl("Motor",28,19,b+[TT-19],"new",body=M)
rpoly("S_Motor_Ears",TT,[(-11.5,-17.5),(-4.5,-17.5),(-4.5,17.5),(-11.5,17.5)],PHI); ext("Motor_Ears","S_Motor_Ears",-.8,"join",M)
for s,n in((1,1),(-1,2)):
    b=rot((-8,17.5*s),PHI); cyl(f"Motor_Ear_{n}",7,.8,b+[TT-.8],"join",M); cyl(f"Motor_Ear_Hole_{n}",4.2,3,b+[TT-2],"cut",M)
rpoly("S_Motor_Connector",TT-19,[(-25,-7.3),(-15,-7.3),(-15,7.3),(-25,7.3)],PHI); ext("Motor_Connector","S_Motor_Connector",18.5,"join",M)
cyl("Motor_Collar",9,1.5,[0,0,TT],"join",M); cyl("Motor_Shaft",5,10,[0,0,TT+1.5],"new",body="Motor_Shaft")
for s,n in((1,1),(-1,2)):
    rpoly(f"S_Shaft_Flat_{n}",TT+5.5,[(-4,1.5*s),(4,1.5*s),(4,4*s),(-4,4*s)],0); ext(f"Shaft_Flat_{n}",f"S_Shaft_Flat_{n}",8,"cut","Motor_Shaft")
# ---------- Schuette (Auslauf = +X bei phi_S = 0) ----------
S="Chute"; FIRST=len(C)
SPREAD=degrees(acos(RM/hypot(83,OUTLET/2))+atan2(OUTLET/2,83)-acos(RM/84)) if NARROW else 13.
def tear(R,off):   # Tropfen: Kreis R + Tangenten auf 2 x 13 Grad Auslauf
    t=SPREAD+degrees(acos(RM/84)); n=pol(1,t); L=75; p=[R*n[0],R*n[1]]; q=[p[0]+L*n[1],p[1]-L*n[0]]
    f=(95-p[0])/(q[0]-p[0]); q=[95,p[1]+f*(q[1]-p[1])]
    return p,q
def drop(name,R):
    p,q=tear(R,0); m=lambda a:[a[0],-a[1]]
    c("sketch.create",plane="XY",name=name)
    c("sketch.line",points=rnd([p,q,m(q),m(p)]),closed=False)
    c("sketch.arc.three_point",start=rnd([m(p)])[0],end=rnd([p])[0],through=[-R,0]); c("sketch.finish")
XZ={"origin":[0,0,0],"x_dir":[1,0,0],"y_dir":[0,0,1]}
drop("S_Chute_outer",RM+WALL); ext("Chute_outer","S_Chute_outer",TOP-10,"new",body=S,start_offset=10)
drop("S_Chute_inner",RM);  ext("Chute_inner","S_Chute_inner",TOP-5,"new",body="Inner",start_offset=10)
def xz(name,feat,pts,op,tgt):
    poly(name,XZ,pts); ext(feat,name,200,op,tgt,direction="symmetric")
d=FLOOR-FRONT; a=radians(A); zs=lambda x: zc(x)-d/cos(a)
xz("S_Inner_Floor","Inner_Floor",[(-80,zc(-80))]+([(STEP,zc(STEP)),(STEP-d*sin(a),zc(STEP)-d*cos(a)),(100,zs(100))] if FAST else [(100,zc(100))])+[(100,5),(-80,5)],"cut","Inner")
c("solid.combine",target=S,tools=["Inner"],operation="cut",name="Chute_hollow")
xz("S_Chute_bottom","Chute_bottom",[(-80,ub(-80)),(100,ub(100)),(100,5),(-80,5)],"cut",S)
xz("S_Chute_front","Chute_front",[(48,TOP+1),(48,TOP),(84,ZO+36),(100,ZO+36-16*(TOP-ZO-36)/36),(100,TOP+1)],"cut",S)
cyl("Chute_Swing_Circle",166,TOP,[0,0,5],"intersect",S)
LAST=len(C)
# ---------- Nabe ----------
N="Hub"
poly("S_Hub",XZ,[(0,PT+1),(PAD_R+4,PT+1),(PAD_R+4,PT+5.5),(12,PT+5.5),(12,PT+10),(20,PT+18),(20,PT+55),(0,PT+55)]); rev("Hub","S_Hub","new",body=N)
xz("S_Hub_slanted","Hub_slanted",[(-80,ub(-80)),(100,ub(100)),(100,200),(-80,200)],"cut",N)
cyl("Shaft_Hole_round",5.4,3,[0,0,PT],"cut",N)
cyl("Shaft_Hole_DD",5.16,6.6,[0,0,PT+2],"new",body="DD")
for q,n in((1,1),(-1,2)):
    rpoly(f"S_DD_{n}",PT+1,[(-4,1.56*q),(4,1.56*q),(4,4*q),(-4,4*q)],0); ext(f"DD_flat_{n}",f"S_DD_{n}",9,"cut","DD")
c("solid.combine",target=N,tools=["DD"],operation="cut",name="Shaft_Hole_Cut")
cyl("Magnet_Pocket",6.2,3.2,pol(21,157.5)+[PT],"cut",N)
# Gleitpunkte: 0,1 mm Luft zum Gleitring der Motorplatte, 60 Grad neben dem Magneten
PADS=[]
for i,a in enumerate((97.5,217.5,337.5)):
    b=pol(PAD_R,a); z=PT+1-PAD_OUT; PADS.append(f"Glide_Pad_{i+1}")
    cyl(f"Glide_Pad_Pocket_{i+1}",PAD_D+PAD_FIT,PAD_T+.5,b+[z-.5],"cut",N)
    cyl(f"Glide_Pad_{i+1}",PAD_D,PAD_T,b+[z],"new",body=PADS[-1])   # Kaufteil, nicht drucken
c("appearance.assign",bodies=PADS,color="#1a1a1a")
nx,nz=sin(radians(A)),cos(radians(A)); ax=[-nx,0,-nz]
for i,(px,py) in enumerate(((2,13),(2,-13),(-9,0))):
    f=lambda d:[px-nx*d,py,zf(px)-nz*d]   # d = Tiefe unter der Rutschflaeche
    cyl(f"Hub_Hole_{i+1}",3.4,6,f(-2),"cut",S,axis=ax)
    cone(f"Hub_Countersink_{i+1}",7.2,3.2,2.0,f(2.4-FLOOR-.2),"cut",S,axis=ax)
    cyl(f"Hub_Pilot_Hole_{i+1}",2.5,10.5,f(1.5),"cut",N,axis=ax)
# ---------- Box ----------
BH=45.                 # Boxenhoehe
def box(B,W,RA):   # RA = Aussenradius
    h=radians(22.5)
    PP=lambda s,d:(s*cos(h)+d*sin(h)*1-0, s*sin(h)-d*cos(h))
    on=lambda r,d:PP(sqrt(r*r-d*d),d)
    A_,B_,C_,D_=on(88.4,6.4),PP(99,6.4),PP(99,.4),on(RA,.4); m=lambda p:(p[0],-p[1])
    Q=lambda p:rnd([rot(p,W)])[0]
    c("sketch.create",plane="XY",name="S_"+B)
    c("sketch.line",points=[Q(p) for p in (A_,B_,C_,D_)]); c("sketch.arc.three_point",start=Q(D_),end=Q(m(D_)),through=Q((RA,0)))
    c("sketch.line",points=[Q(p) for p in (m(D_),m(C_),m(B_),m(A_))]); c("sketch.arc.three_point",start=Q(m(A_)),end=Q(A_),through=Q((88.4,0))); c("sketch.finish")
    ext(B,"S_"+B,BH,"new",body=B)
    c("solid.shell",faces=[Q((120,0))+[BH]],thickness=1.6,name=B+"_hollow")
    c("solid.fillet",edges=[Q((RA-1.6,0))+[1.6]],radius=10,name=B+"_Scoop")   # Teile mit den Fingern herausstreichen
    poly("S_"+B+"_Inlet",radial(W),[(80,cz(80)-.5),(90.2,cz(90.2)-.5),(90.2,70),(80,70)])
    rev(B+"_Inlet","S_"+B+"_Inlet","cut",B,angle="33.8 deg",direction="symmetric")
    # innen: Schraege (34 Grad) bis auf den Boden, darunter sitzt die Tasche fuer den Schwalbenschwanz
    ext(B+"_Ramp","S_"+B,20,"new",body=B+"_Ramp"); zr=lambda x:17.5-(x-89)*T
    poly("S_"+B+"_Ramp_Top",radial(W),[(80,zr(80)),(113.2,zr(113.2)),(113.2,-1),(240,-1),(240,60),(80,60)])
    rev(B+"_Ramp_Top","S_"+B+"_Ramp_Top","cut",B+"_Ramp",angle="60 deg",direction="symmetric")
    c("solid.combine",target=B,tools=[B+"_Ramp"],operation="join",name=B+"_Ramp_join")
    rpoly("S_"+B+"_Dovetail_Slot",-1,dove(84,92.4,.4),W); ext(B+"_Dovetail_Slot","S_"+B+"_Dovetail_Slot",11.6,"cut",B)
    poly("S_"+B+"_Handle",radial(W),[(RA-1.4,BH-12),(RA-.5,BH-12),(RA+8.5,BH-3),(RA+8.5,BH),(RA-1.4,BH)]); ext(B+"_Handle","S_"+B+"_Handle",30,"join",B,direction="symmetric")
box("Box",PHI+22.5,170)
c("solid.pattern.circular",bodies=["Box"],axis="Z",count=8,skip=[5],name="Boxes")
box("Rest_Box",PHI+202.5,225)   # gleiches Fenster wie die Home-Position
c("solid.move",bodies=[S,N,"Motor_Shaft"]+PADS,axis=[0,0,1],angle="phi_S",name="Chute_rotate")
# ---------- Halter fuer die ULN2003-Platine der Schuette (flach im Ringraum, am Turmschlitz PHI+90, nahe der Kabeloeffnung PHI+135) ----------
AD=PHI+90; DR,DT=27.,30.5     # Lochabstand radial / tangential (aus Foto gemessen)
bar=lambda n,x0,x1,y,w: rpoly(n,0,[(x0,y-w/2),(x1,y-w/2),(x1,y+w/2),(x0,y+w/2)],AD)
for i,t in enumerate((-DT/2,DT/2)):
    bar(f"S_Driver_Bar_{i+1}",25,73,t,7); ext(f"Driver_Bar_{i+1}",f"S_Driver_Bar_{i+1}",3,"join",G)
    for j,r in enumerate((50-DR/2,50+DR/2)):
        n=2*i+j+1; b=rot((r,t),AD)
        cyl(f"Driver_Standoff_{n}",6,6,b+[2],"join",G); cyl(f"Driver_Pilot_{n}",1.8,8,b+[1.5],"cut",G)
DB="Driver_ULN2003"            # Platzhalter, nicht drucken: Platine 35 x 32 und Platz fuer Stecker
rpoly("S_Driver_Board",8,[(34,-17.5),(66,-17.5),(66,17.5),(34,17.5)],AD); ext("Driver_Board","S_Driver_Board",1.6,"new",body=DB)
rpoly("S_Driver_Plugs",9.5,[(39,-15),(61,-15),(61,15),(39,15)],AD); ext("Driver_Plugs_Envelope","S_Driver_Plugs",21.5,"join",DB)
# ---------- Kabelbinder-Oesen (Binder 3,6 mm) fuer das Kabel vom Pi zum Treiber der Schuette ----------
AK=PHI+135                     # Steg mit Kabeloeffnung 3, der Kabelstrang kommt hier von oben
for i,t in enumerate((-6,6)):  # Schlitzpaar im Steg; keine Oese aussen, sonst zu breit fuers 180er-Bett
    poly(f"S_Tie_Wall_Slot_{i+1}",facing(AK),[(t-1,70),(t+1,70),(t+1,74.5),(t-1,74.5)])
    ext(f"Tie_Wall_Slot_{i+1}",f"S_Tie_Wall_Slot_{i+1}",15,"cut",G,start_offset=78)
for i,a in enumerate((AK-10,AK-23)):   # im Ringraum unter der Auslaufschwelle
    rpoly(f"S_Tie_Ring_{i+1}",2.5,[(77,-4),(83,-4),(83,4),(77,4)],a); ext(f"Tie_Ring_{i+1}",f"S_Tie_Ring_{i+1}",5.5,"join",G)
    poly(f"S_Tie_Ring_Slot_{i+1}",facing(a),[(-2.25,3.3),(2.25,3.3),(2.25,6),(-2.25,6)])
    ext(f"Tie_Ring_Slot_{i+1}",f"S_Tie_Ring_Slot_{i+1}",12,"cut",G,start_offset=74)
c("body.print_face",body=N,point=[-3.4,-13.2,PT+1])   # Nabe druckt auf der Unterseite
if NARROW and not LOW: # nur die Schuette samt Schraubloechern fuer die Nabe, in Stellung phi_S = 0
    C=C[FIRST:LAST]+[x for x in C[LAST:] if x["params"].get("targets")==[S]]
    c("body.print_face",body=S,point=[40,0,ub(40)])
print("H",H,"TOP",TOP); json.dump({"commands":C},open("sorter_low_build.json" if LOW else "sorter_chute_narrow_fast_build.json" if FAST else "sorter_chute_narrow_build.json" if NARROW else "sorter_build.json","w"),indent=0)
print(len(C))
