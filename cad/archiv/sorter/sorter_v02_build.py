# Erzeugt die SolidCraft-Befehle fuer das Sortiermodul (Masse hier aendern).
# python sorter_build.py  &&  solidcraft-cli run sorter_build.json --save sorter.sc
# Mit --mit-kamera wird das Kameramodul oben drauf verlinkt.
import json,sys
from math import *
C=[]
def c(cmd,**p): C.append({"command":cmd,"params":p})
PHI=degrees(atan2(90.153,18.342))      # Saeulenwinkel des Kameramoduls
A=34.                 # Rutschwinkel
T=tan(radians(A)); ZO=40.   # Hoehe der Rutsche bei r 84 (Schuette selbst endet bei r 83)
RM=52.                # Oeffnung oben (Innenradius)
RAND=8.               # Wandhoehe ueber der Rutsche am oberen Ende
TOP=round(ZO+(84+RM)*T+RAND,1)
H=round(TOP-13)       # Trichter ragt 13 mm ins Kameramodul (Klappe schwenkt bis 15,8)
PT=65.                # Oberseite Motorplatte
TT=PT-3               # Oberkante Motorturm
FO=ZO+35              # Oberkante Fenster (ohne Giebel)
zf=lambda x: ZO+(84-x)*T               # Rutschflaeche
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
G="Sorter_Gehaeuse"
# ---------- Gehaeuse ----------
SZ=ub(79)-1.76; cz=lambda r: SZ-(r-79)*T   # Schwelle unter dem Auslauf
poly("S_Mantel",radial(PHI),[(85.6,0),(87.6,0),(87.6,H),(85.6,H),(85.6,cz(85.6)),(79,SZ),(79,SZ-2.5),(85.6,SZ-9.1)])
rev("Mantel","S_Mantel","new",body=G)
for i in range(3):
    a=PHI+90*i
    rpoly(f"S_Steg_{i+1}",0,[(86.5,-4),(92,-4),(92,4),(86.5,4)],a); ext(f"Steg_{i+1}",f"S_Steg_{i+1}",H,"join",G)
    cyl(f"Saeule_{i+1}",10,H,pol(92,a)+[0],"join",G)
    cyl(f"Zapfen_{i+1}",5,3.4,pol(92,a)+[H],"join",G)
    cone(f"Zapfenfase_{i+1}",5,3.8,.6,pol(92,a)+[H+3.4],"join",G)
poly("S_Bodenring",radial(PHI),[(72,0),(86.5,0),(86.5,3),(72,3)]); rev("Bodenring","S_Bodenring","join",G)
poly("S_Motorturm",radial(PHI),[(27,0),(29.4,0),(29.4,TT),(27,TT)]); rev("Motorturm","S_Motorturm","join",G)
for i,a in enumerate((60,180,300)):
    rpoly(f"S_Speiche_{i+1}",0,[(28.2,-9),(74,-9),(74,9),(28.2,9)],PHI+a); ext(f"Speiche_{i+1}",f"S_Speiche_{i+1}",3,"join",G)
    cyl(f"Bodenloch_{i+1}",4.4,5,pol(57,PHI+a)+[-1],"cut",G)
for i,a in enumerate((0,120,240)):
    cyl(f"Turmdom_{i+1}",8,TT,pol(31.5,PHI+a)+[0],"join",G)
    cyl(f"Kernloch_{i+1}",2.5,13,pol(31.5,PHI+a)+[TT-12],"cut",G)
for i,a in enumerate((90,270)):
    poly(f"S_Turmschlitz_{i+1}",facing(PHI+a),[(-9,8),(9,8),(9,36),(0,47),(-9,36)])
    ext(f"Turmschlitz_{i+1}",f"S_Turmschlitz_{i+1}",12,"cut",G,start_offset=22)
for k in range(8):
    w=PHI+22.5+45*k; n=k+1
    poly(f"S_Haken_{n}",radial(w),[(86.6,7.2),(92.8,13.4),(92.8,19),(91.6,19),(91,18),(91,15.5),(86.6,15.5)])
    ext(f"Haken_{n}",f"S_Haken_{n}",12,"join",G,direction="symmetric")
    poly(f"S_Fenster_{n}",radial(w),[(84.6,cz(84.6)-.3),(89.5,cz(89.5)-.3),(89.5,FO),(84.6,FO)])
    rev(f"Fenster_{n}",f"S_Fenster_{n}","cut",G,angle="37 deg",direction="symmetric")
    poly(f"S_Giebel_{n}",facing(w),[(-27.2,FO-2),(27.2,FO-2),(27.2,FO),(0,FO+28.5),(-27.2,FO)])
    ext(f"Giebel_{n}",f"S_Giebel_{n}",20,"cut",G,start_offset=75)
for i,k in enumerate((3,5,6,7)):        # Teiler ohne Saeule (0,2,4 = Saeulen; 1 = siehe unten)
    a=PHI+45*k
    poly(f"S_Teilerraute_{i+1}",facing(a),[(0,FO+9),(15,FO+28),(0,FO+47),(-15,FO+28)])
    ext(f"Teilerraute_{i+1}",f"S_Teilerraute_{i+1}",20,"cut",G,start_offset=75)
poly("S_Teilerraute_5",facing(PHI+45),[(0,FO+9),(15,FO+28),(0,FO+47),(-15,FO+28)]); ext("Teilerraute_5","S_Teilerraute_5",20,"cut",G,start_offset=75)
for i,k in enumerate((1,3,5,6,7)):
    poly(f"S_Kabelloch_{i+1}",facing(PHI+45*k),[(-5.5,6),(5.5,6),(5.5,18),(0,24),(-5.5,18)])
    ext(f"Kabelloch_{i+1}",f"S_Kabelloch_{i+1}",20,"cut",G,start_offset=75)
# ---------- Motorplatte ----------
P="Motorplatte"
cyl("Motorplatte",58.8,3,[0,0,TT],"new",body=P)
for i,a in enumerate((0,120,240)):
    b=pol(31.5,PHI+a)
    cyl(f"Plattenohr_{i+1}",9,3,b+[TT],"join",P); cyl(f"Plattenloch_{i+1}",3.4,5,b+[TT-1],"cut",P)
    cone(f"Plattensenkung_{i+1}",3.4,6.4,1.5,b+[PT-1.5],"cut",P)
cyl("Motorbund_Loch",9.8,5,[0,0,TT-1],"cut",P)
for s,n in((1,1),(-1,2)):
    b=rot((-8,17.5*s),PHI)
    cyl(f"Motorloch_{n}",3.4,5,b+[TT-1],"cut",P); cone(f"Motorsenkung_{n}",3.4,6.4,1.5,b+[PT-1.5],"cut",P)
rpoly("S_Halltasche",PT,[(19.2,-2.4),(22.8,-2.4),(22.8,2.4),(19.2,2.4)],PHI); ext("Halltasche","S_Halltasche",-1.8,"cut",P)
rpoly("S_Hallbeine",PT,[(16.2,-2.4),(19.3,-2.4),(19.3,2.4),(16.2,2.4)],PHI); ext("Hallbeine","S_Hallbeine",-4,"cut",P)
# ---------- Motor (Referenz) ----------
M="Motor_28BYJ48"; b=rot((-8,0),PHI)
cyl("Motor",28,19,b+[TT-19],"new",body=M)
rpoly("S_Motorohren",TT,[(-11.5,-17.5),(-4.5,-17.5),(-4.5,17.5),(-11.5,17.5)],PHI); ext("Motorohren","S_Motorohren",-.8,"join",M)
for s,n in((1,1),(-1,2)):
    b=rot((-8,17.5*s),PHI); cyl(f"Motorohr_{n}",7,.8,b+[TT-.8],"join",M); cyl(f"Motorohrloch_{n}",4.2,3,b+[TT-2],"cut",M)
rpoly("S_Motorstecker",TT-19,[(-25,-7.3),(-15,-7.3),(-15,7.3),(-25,7.3)],PHI); ext("Motorstecker","S_Motorstecker",18.5,"join",M)
cyl("Motorbund",9,1.5,[0,0,TT],"join",M); cyl("Motorwelle",5,10,[0,0,TT+1.5],"new",body="Motorwelle")
for s,n in((1,1),(-1,2)):
    rpoly(f"S_Wellenflach_{n}",TT+5.5,[(-4,1.5*s),(4,1.5*s),(4,4*s),(-4,4*s)],0); ext(f"Wellenflach_{n}",f"S_Wellenflach_{n}",8,"cut","Motorwelle")
# ---------- Schuette (Auslauf = +X bei phi_S = 0) ----------
S="Schuette"
def tear(R,off):   # Tropfen: Kreis R + Tangenten auf 2 x 13 Grad Auslauf
    t=13+degrees(acos(RM/84)); n=pol(1,t); L=75; p=[R*n[0],R*n[1]]; q=[p[0]+L*n[1],p[1]-L*n[0]]
    f=(95-p[0])/(q[0]-p[0]); q=[95,p[1]+f*(q[1]-p[1])]
    return p,q
def drop(name,R):
    p,q=tear(R,0); m=lambda a:[a[0],-a[1]]
    c("sketch.create",plane="XY",name=name)
    c("sketch.line",points=rnd([p,q,m(q),m(p)]),closed=False)
    c("sketch.arc.three_point",start=rnd([m(p)])[0],end=rnd([p])[0],through=[-R,0]); c("sketch.finish")
XZ={"origin":[0,0,0],"x_dir":[1,0,0],"y_dir":[0,0,1]}
drop("S_Schuette_aussen",RM+2); ext("Schuette_aussen","S_Schuette_aussen",TOP-10,"new",body=S,start_offset=10)
drop("S_Schuette_innen",RM);  ext("Schuette_innen","S_Schuette_innen",TOP-5,"new",body="Innen",start_offset=10)
def xz(name,feat,pts,op,tgt):
    poly(name,XZ,pts); ext(feat,name,200,op,tgt,direction="symmetric")
xz("S_Innen_Boden","Innen_Boden",[(-80,zf(-80)),(100,zf(100)),(100,5),(-80,5)],"cut","Innen")
c("solid.combine",target=S,tools=["Innen"],operation="cut",name="Schuette_hohl")
xz("S_Schuette_unten","Schuette_unten",[(-80,ub(-80)),(100,ub(100)),(100,5),(-80,5)],"cut",S)
xz("S_Schuette_vorne","Schuette_vorne",[(48,TOP+1),(48,TOP),(84,ZO+36),(100,ZO+36-16*(TOP-ZO-36)/36),(100,TOP+1)],"cut",S)
cyl("Schuette_Drehkreis",166,TOP,[0,0,5],"intersect",S)
# ---------- Nabe ----------
N="Nabe"
poly("S_Nabe",XZ,[(0,PT+1),(26,PT+1),(26,PT+5.5),(12,PT+5.5),(12,PT+10),(20,PT+18),(20,PT+55),(0,PT+55)]); rev("Nabe","S_Nabe","new",body=N)
xz("S_Nabe_schraeg","Nabe_schraeg",[(-80,ub(-80)),(100,ub(100)),(100,200),(-80,200)],"cut",N)
cyl("Wellenloch_rund",5.4,3,[0,0,PT],"cut",N)
cyl("Wellenloch_DD",5.16,6.6,[0,0,PT+2],"new",body="DD")
for q,n in((1,1),(-1,2)):
    rpoly(f"S_DD_{n}",PT+1,[(-4,1.56*q),(4,1.56*q),(4,4*q),(-4,4*q)],0); ext(f"DD_flach_{n}",f"S_DD_{n}",9,"cut","DD")
c("solid.combine",target=N,tools=["DD"],operation="cut",name="Wellenloch_Schnitt")
cyl("Magnettasche",6.2,3.2,pol(21,157.5)+[PT],"cut",N)
nx,nz=sin(radians(A)),cos(radians(A)); ax=[-nx,0,-nz]
for i,(px,py) in enumerate(((2,13),(2,-13),(-9,0))):
    f=lambda d:[px-nx*d,py,zf(px)-nz*d]   # d = Tiefe unter der Rutschflaeche
    cyl(f"Nabenloch_{i+1}",3.4,6,f(-2),"cut",S,axis=ax)
    cone(f"Nabensenkung_{i+1}",7.2,3.2,2.0,f(-.2),"cut",S,axis=ax)
    cyl(f"Nabenkern_{i+1}",2.5,10.5,f(1.5),"cut",N,axis=ax)
# ---------- Box ----------
BH=ZO+5                # Boxenhoehe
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
    c("solid.shell",faces=[Q((120,0))+[BH]],thickness=1.6,name=B+"_hohl")
    poly("S_"+B+"_Einlauf",radial(W),[(80,cz(80)-.5),(90.2,cz(90.2)-.5),(90.2,70),(80,70)])
    rev(B+"_Einlauf","S_"+B+"_Einlauf","cut",B,angle="33.8 deg",direction="symmetric")
    poly("S_"+B+"_Hakenloch",facing(W),[(-6.75,3),(6.75,3),(6.75,15.7),(-6.75,15.7)]); ext(B+"_Hakenloch","S_"+B+"_Hakenloch",6,"cut",B,start_offset=86)
    poly("S_"+B+"_Griff",radial(W),[(RA-1.4,BH-12),(RA-.5,BH-12),(RA+8.5,BH-3),(RA+8.5,BH),(RA-1.4,BH)]); ext(B+"_Griff","S_"+B+"_Griff",30,"join",B,direction="symmetric")
box("Box",PHI+22.5,170)
c("solid.pattern.circular",bodies=["Box"],axis="Z",count=8,skip=[5],name="Boxen")
box("Restbox",PHI+202.5,225)   # gleiches Fenster wie die Home-Position
c("solid.move",bodies=[S,N,"Motorwelle"],axis=[0,0,1],angle="phi_S",name="Schuette_drehen")
if "--mit-kamera" in sys.argv:
    c("component.insert_design",path="C:/Users/Achim/Documents/GitHub/private/legoSorter/cad/kameramodul/kameramodul.sc",name="Kameramodul",translate=[0,0,H])
print("H",H,"TOP",TOP); json.dump({"commands":C},open("sorter_build.json","w"),indent=0)
print(len(C))
