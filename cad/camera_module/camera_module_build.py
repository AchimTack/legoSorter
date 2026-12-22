# Erzeugt die SolidCraft-Befehle fuer das geschlossene Kameramodul (Masse hier aendern).
# python camera_module_build.py  &&  solidcraft-cli run camera_module_build.json --save camera_module.sc
# Koordinaten: z 0 = Oberkante Sorter. "lokal" = um THETA gedreht, +x zeigt zum Trichterauslauf.
import json
from math import *
H=97.                 # Modulhoehe (v1: 105)
THETA=-16.            # Richtung des Trichterauslaufs
RO=87.6; RI=85.6; RH=85.2   # Gehaeuse aussen/innen, groesster Radius des Halters
LID=H-8               # Unterkante Deckel (Grundform von v1, H-105 tiefer)
WIN_W=31.5; WIN_SILL=18.; WIN_TOP=H-21   # Gehaeusefenster
CABLE_A=224.5         # Kabelkerbe zum Pi, senkrecht unter den Kabelhaken der Treiberhalter (bis 2026-12-20: 239)
# Klappe
XP,ZP=54.,34.         # Drehachse (v1: z 37); Klappe, Servo und Halterunterkante wandern mit
DZ=ZP-37
XI,XO=38.,79.3        # Klappe innen/aussen (v1: 90)
R_OUT=hypot(XO-XP,7); RC=R_OUT+.4        # aeusserer Schwenkradius, mit Luft
# Mulde im Klappenboden: flache Mitte unter dem Objektiv, rundum Schraegen
DISH_Z=31.2+DZ; DISH_X=(52.5,64.5)            # tiefster Punkt; flacher Bereich innen/aussen
DISH_SIDE=28.; DISH_OUT=22.; DISH_IN=8.  # Neigung seitlich, aussen, innen (innen flach, damit die Teile beim Kippen herausrutschen)
DISH_W=6.5; DISH_FLARE=.2                # halbe Breite der Mitte unter dem Objektiv; wird zum Auswurf hin je mm so viel breiter
# Gegenlager gegenueber dem Servo: M3x10 Senkkopf, von aussen in den Dom am Halter geschraubt, die Spitze dreht sich in der Klappe
PIV_Y=27.8            # Aussenflaeche des Doms = Schraubenkopf buendig, Spitze bei PIV_Y-10
PIV_HOLE=3.4; PIV_END=17.3               # Lagerloch in der Klappe: Durchmesser, Grund (0,5 mm hinter der Schraubenspitze)
# Schacht
YW=21.6; T=2.         # Seitenwand innen, Wandstaerke
LENS_X=57.5; LENS_D=22.; LENS_Z=LID-28   # Objektiv: Mitte, Durchmesser, Spitze
PCB_X=LENS_X-3.7; PCB_Z=LID-4.2          # Kameraplatine 25 x 30: Mitte, Unterseite
PCB_T=1.6             # Dicke der Platine, geschaetzt
PAD_GAP=.3; PAD_PRESS=.2                 # Stempel am Deckel: Luft zur Platine; Uebermass des Quetschgrats
RAMP=60.; RAMP_P=(84.7,60.)              # Einlauframpe: Neigung, Punkt auf der Flaeche
# Zwei LEDs 3 mm, vorverdrahtet (PATIKIL, 3-6 V, 20 mA): in der inneren Wand neben dem Objektiv, schraeg nach oben.
# und nach aussen gedreht: sie beleuchten die Seitenwaende ueber dem Bildfeld, auf die Klappe faellt nur gestreutes Licht.
# Ohne Drehung (LED_YAW 0) landet viel Licht auf Kameraplatine und schwarzem Objektiv
LED_Y=15.5; LED_Z=62.; LED_TILT=45.; LED_YAW=45.   # seitlich +/-; Austritt an der Wandflaeche (ueber der Objektivspitze); Neigung (45 druckt ohne Stuetzen); Drehung zur Seitenwand
LED_BORE=3.2; LED_SEAT=4.6; LED_REAR=6.6 # Bohrung; Laenge bis zum Bund; hinten fuer den Schrumpfschlauch
LED_IN=3.5            # so weit liegt die Spitze hinter der Wandflaeche (laengs der Bohrung)
LED_BLOCK=12.; LED_W=10.                 # Blocklaenge laengs der Bohrung ab Wandflaeche; Blockbreite

C=[]
def c(cmd,**p): C.append({"command":cmd,"params":p})
ct,st=cos(radians(THETA)),sin(radians(THETA))
r5=lambda p:[round(v,5) for v in p]
L=lambda x,y,z:r5([x*ct-y*st,x*st+y*ct,z])      # lokal -> Modell
pol=lambda r,a:(r*cos(radians(a)),r*sin(radians(a)))
EX=r5([ct,st,0]); EY=r5([-st,ct,0]); Z=[0,0,1]
flat=lambda z:{"origin":[0,0,z],"x_dir":EX,"y_dir":EY}          # Grundriss lokal, Normale oben
world=lambda z:{"origin":[0,0,z],"x_dir":[1,0,0],"y_dir":[0,1,0]}
side=lambda y:{"origin":L(0,y,0),"x_dir":EX,"y_dir":Z}          # (x,z), Normale -y
front=lambda x:{"origin":L(x,0,0),"x_dir":EY,"y_dir":Z}         # (y,z), Normale +x
def poly(name,plane,pts):
    c("sketch.create",plane=plane,name=name); c("sketch.line",points=[r5(q) for q in pts],closed=True); c("sketch.finish")
def ext(name,plane,pts,dist,op,tgt=None,body=None):
    poly("S_"+name,plane,pts); p=dict(sketch="S_"+name,distance=dist,operation=op,name=name)
    if tgt:p["targets"]=[tgt]
    if body:p["body_name"]=body
    c("solid.extrude",**p)
def box(name,x0,x1,y0,y1,z0,z1,op,tgt=None,body=None): ext(name,flat(z0),[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],round(z1-z0,5),op,tgt,body)
def cyl(name,d,h,base,axis,op,tgt=None,body=None):
    p=dict(diameter=d,height=h,base=r5(base),axis=list(axis),operation=op,name=name)
    if tgt:p["targets"]=[tgt]
    if body:p["body_name"]=body
    c("solid.cylinder",**p)
def cone(name,r0,r1,h,base,axis,op,tgt): c("solid.cone",radius=r0,top_radius=r1,height=h,base=r5(base),axis=list(axis),operation=op,name=name,targets=[tgt])
def arc(cx,cz,r,a0,a1,n): return [(cx+r*cos(radians(a0+(a1-a0)*i/n)),cz+r*sin(radians(a0+(a1-a0)*i/n))) for i in range(n+1)]

# ---------- Deckel: aus v1 uebernommen, Aenderungen weiter unten ----------
c("file.insert_step",path="camera_module_lid_source.step",name="Lid",matrix=[1,0,0,0, 0,1,0,0, 0,0,1,H-105],link=False)

# ---------- Gehaeuse ----------
G="Camera_Housing"
cyl("Wall_Outer",2*RO,H,[0,0,0],Z,"new",body=G)
cyl("Interior",2*RI,H,[0,0,3],Z,"cut",G)
cyl("Floor_Opening",156,5,[0,0,-1],Z,"cut",G)
# Deckelauflage, unten 45 Grad angeschraegt; im Schacht frei, dort geht der Halter durch
K="Ledge"
cyl("Ledge",2*RI+.6,8,[0,0,LID-8],Z,"new",body=K)
cyl("Ledge_Inside",162,10,[0,0,LID-9],Z,"cut",K)
cone("Ledge_Chamfer",RI,81,5,[0,0,LID-8],Z,"cut",K)
box("Ledge_Gap",20,100,-24.3,24.3,LID-9,LID+1,"cut",K)
c("solid.combine",target=G,tools=[K],operation="join",name="Join_Ledge")
PILLARS=(78.5,168.5,258.5)
for i,a in enumerate(PILLARS):
    x,y=(18.342,90.153) if i==0 else (-90.153,18.342) if i==1 else (-18.342,-90.153)
    cyl(f"Pillar_{i+1}",10,H,[x,y,0],Z,"join",G)
    cyl(f"Pin_{i+1}",5,3.4,[x,y,H],Z,"join",G); cone(f"Pin_Tip_{i+1}",2.5,1.9,.6,[x,y,H+3.4],Z,"join",G)
    cyl(f"Pin_Bore_{i+1}",5.4,6,[x,y,-1],Z,"cut",G)
# zehn Fenster wie v1, keines am Schacht
for i,a in enumerate((97.5,123.5,149.5,187.5,213.5,239.5,277.5,303.5,33.5,59.5)):
    n=pol(1,a); h=WIN_W/2
    ext(f"Housing_Window_{i+1}",{"origin":r5([84*n[0],84*n[1],0]),"x_dir":r5([-n[1],n[0],0]),"y_dir":Z},
        [(-h,WIN_SILL),(h,WIN_SILL),(h,WIN_TOP-h*1.05),(0,WIN_TOP),(-h,WIN_TOP-h*1.05)],5,"cut",G)
# Kabelkerben oben, offen
def notch(a,w=26.,r0=85.,r1=91.):        # Rechteck quer zum Radius
    n=pol(1,a); t=(-n[1],n[0]); return [(r*n[0]+k*w/2*t[0],r*n[1]+k*w/2*t[1]) for r,k in ((r0,-1),(r1,-1),(r1,1),(r0,1))]
for name,pts in (("Cable_Notch_124",[(-54.57,59.81),(-61.19,69.82),(-40.35,83.62),(-33.73,73.61)]),
                 ("GPIO_Cable_Notch",notch(CABLE_A))):
    ext(name,world(H-5),pts,6,"cut",G)
# Einlass: Unterkante folgt dem Trichterauslauf 0,5 mm ueber dessen Unterkante, so deckt der Trichter den Spalt ab
SILL=[(10.5,-30.4),(8,-29.5),(6,-28.4),(4,-27.4),(2,-26.4),(0,-25.5),(-2,-24.7),(-4,-24.),(-6,-23.4),(-8,-22.8),(-10,-22.3),(-12,-21.4),(-14.1,-19.2)]
p=[(RO*sin(radians(a)),H+z) for a,z in SILL]
ext("Inlet",front(78),p+[(p[-1][0],LID-5),(p[-1][0]+5,LID),(p[0][0]-5,LID),(p[0][0],LID-5)],14,"cut",G)
# Keil innen am Gehaeuse: oberer Teil der Einlauframpe
tr=tan(radians(RAMP)); ramp=lambda x:RAMP_P[1]-tr*(RAMP_P[0]-x)
KX=82.9; B="Inlet_Wedge"
ext("Inlet_Wedge",side(21.4),[(KX,ramp(KX)),(86.5,ramp(86.5)),(86.5,ramp(KX)-(86.5-KX))],42.8,"new",body=B)
cyl("Inlet_Wedge_Trim",2*(RI+.3),80,[0,0,10],Z,"intersect",B)
c("solid.combine",target=G,tools=[B],operation="join",name="Join_Inlet_Wedge")

# ---------- Klappe ----------
F="Flap"
ext("Flap_Tray",front(XI),[(y,z+DZ) for y,z in ((-20,30),(20,30),(20,44),(18.8,44),(18.8,33.176),(0,31.2),(-18.8,33.176),(-18.8,44),(-20,44))],XO-XI,"new",body=F)
box("Flap_Wall_Outer",XO-1.2,XO,-20,20,30+DZ,44+DZ,"join",F)
ext("Flap_Outer_Wall_Low",side(30),[(XO-10,44+DZ),(XO,40+DZ),(XO+3,40+DZ),(XO+3,47+DZ),(XO-10,47+DZ)],60,"cut",F)
# Boden auffuellen und Mulde ausschneiden (Schnittkoerper = Schnittmenge aus Laengs- und zwei Seitenprofilen)
box("Flap_Floor_Fill",XI,XO-.6,-19.4,19.4,30.5+DZ,40+DZ,"join",F)
DT="Dish_Tool"; tx=lambda d,a:d*tan(radians(a)); x0,x1=XI-3,XO-1.2
ext("Dish_Tool",side(18.8),[(x0,DISH_Z+tx(DISH_X[0]-x0,DISH_IN)),(DISH_X[0],DISH_Z),(DISH_X[1],DISH_Z),(x1,DISH_Z+tx(x1-DISH_X[1],DISH_OUT)),(x1,60),(x0,60)],37.6,"new",body=DT)
for i,k in enumerate((1,-1)):            # Ebene laengs der schraegen Muldenkante, Profil quer dazu
    n=hypot(1,DISH_FLARE); d=(1/n,-k*DISH_FLARE/n); e=(-d[1],d[0]); o=(20.,k*(DISH_W+DISH_FLARE*(LENS_X-20)))
    ex,ey=r5([e[0]*ct-e[1]*st,e[0]*st+e[1]*ct,0]),Z
    far=40.; ext(f"Dish_Side_{i+1}",{"origin":L(o[0],o[1],0),"x_dir":ex,"y_dir":Z},
        [(0,DISH_Z),(k*far,DISH_Z+tx(far,DISH_SIDE)),(k*far,70),(-k*80,70),(-k*80,DISH_Z)],100,"intersect",DT)
c("solid.combine",target=F,tools=[DT],operation="cut",name="Dish")
a0=degrees(asin(-7/17)); ext("Flap_Deflector_Disc",side(-19.5),arc(XP,ZP,17,a0,180-a0,48),3.5,"join",F)   # 0,5 mm in die Wand, sonst zwei lose Teile
cyl("Horn_Screw_Access",4.5,12,L(XP,-24,ZP),EY,"cut",F)
for i,x in enumerate((XP-11,XP+11)): cyl(f"Horn_Hole_{i+1}",1.5,4,L(x,-24,ZP),EY,"cut",F)

# Gegenlager: Kegel innen an der Wand umschliesst das Lagerloch, schraeg, damit nichts daran haengen bleibt
cone("Pivot_Cone",5.5,2.9,2.8,L(XP,18.9,ZP),[-v for v in EY],"join",F)
cyl("Pivot_Hole",PIV_HOLE,21-PIV_END,L(XP,PIV_END,ZP),EY,"cut",F)
ext("Flap_Edge_Bevel",side(21),[(XI-1,29+DZ),(XI+2.5,29+DZ),(XI-1,32.5+DZ)],42,"cut",F)   # 1,5 mm, Luft zur Schuette beim Kippen

# ---------- Klappenhalter: rundum geschlossener Schacht ----------
D="Flap_Holder"; YO=YW+T
box("Top_Plate",33.5,74.5,-YO,YO,LID-5,LID,"new",body=D)
box("Camera_Frame",PCB_X-16,74.5,-18.8,18.8,LID-7,LID-4,"join",D)
for i,k in enumerate((1,-1)): box(f"Screw_Block_{i+1}",70,80.2,*sorted((k*14.6,k*YO)),LID-5,LID,"join",D)
for i,y in enumerate((YO,-YW)): ext(f"Side_Wall_{i+1}",side(y),[(33.5,30+DZ),(87,30+DZ),(87,62),(80.2,LID-5),(80.2,LID),(33.5,LID)],T,"join",D)
box("Inner_Wall",33.5,35.5,-YW-.1,YW+.1,35+DZ,LID,"join",D)
# Dichtbogen innen, Kreis um die Klappenachse (wie v1)
ext("Seal_Arc",side(YW+.1),arc(XP,ZP,17.9,180-22,180+17.2,12)+[(33.5,31.7+DZ),(33.5,47+DZ),(35.5,47+DZ)],2*YW+.2,"join",D)
# Einlauframpe und Aussenwand: folgt der Klappenkante bis zur Achshoehe, dann senkrecht bis zum Klappenboden
lo,hi=70.,84.
for _ in range(60):
    m=(lo+hi)/2
    if hypot(m-XP,ramp(m)-ZP)<RC: lo=m
    else: hi=m
XC=lo; ac=degrees(atan2(ramp(XC)-ZP,XC-XP)); XS=XP+RC
ext("Shield",side(YW+.1),[(82.1,ramp(81.2)),(81.2,ramp(81.2))]+arc(XP,ZP,RC,ac,0,12)+[(XS,30+DZ),(82.1,30+DZ),(82.1,45.5),(81.,49.6),(82.1,51.3)],2*YW+.2,"join",D)
cyl("Holder_Outline",2*RH,H,[0,0,0],Z,"intersect",D)
# Servo: sitzt mit Horn und Klappe auf einem abnehmbaren Traeger, der von unten eingeschoben und von aussen verschraubt wird
SX0,SX1=43.,65.; SB=62.; ST=LID-5        # Traeger: Breite; Block am Halter: Unterkante, Anschlag oben
box("Servo_Block",SX0,SX1,-33,-22.6,SB,LID,"join",D)
box("Servo_Stop",SX0,SX1,-37,-32,ST+.1,LID,"join",D)
cyl("Horn_Relief",35,3.5,L(XP,-24.5,ZP),EY,"cut",D)
box("Horn_Slot",XP-17.5,XP+17.5,-24.5,-21,29+DZ,ZP,"cut",D)      # unten offen, die Scheibe der Klappe faehrt hier hoch
# Dom fuer das Gegenlager, oben 45 Grad (Halter wird kopfueber gedruckt)
ext("Pivot_Boss",front(XP-4.5),[(YO-.1,ZP-5),(PIV_Y,ZP-5),(PIV_Y,ZP+4.5),(YO-.1,ZP+4.5+PIV_Y-YO+.1)],9,"join",D)
cyl("Pivot_Pilot",2.5,PIV_Y-YW+2,L(XP,YW-1,ZP),EY,"cut",D)
cone("Pivot_Screw_Head",3.4,1.25,2.15,L(XP,PIV_Y,ZP),[-v for v in EY],"cut",D)
SV="Servo_Bracket"
box("Servo_Bracket",SX0,SX1,-37,-33,24+DZ,ST,"new",body=SV)
box("Servo_Cutout",XP-6.3,XP+6.3,-38,-32,30.8+DZ,54+DZ,"cut",SV)
for i,z in enumerate((28.6+DZ,56.2+DZ)): cyl(f"Servo_Screw_{i+1}",1.8,8,L(XP,-39,z),EY,"cut",SV)
for i,(x,z) in enumerate(((47.5,67),(60.5,67),(47.5,79),(60.5,79))):   # M3x10 Senkkopf
    cyl(f"Bracket_Screw_{i+1}",3.4,6,L(x,-38,z),EY,"cut",SV)
    cone(f"Bracket_Screw_Head_{i+1}",3.4,1.7,1.7,L(x,-37,z),EY,"cut",SV)
    cyl(f"Bracket_Pilot_{i+1}",2.5,9,L(x,-34,z),EY,"cut",D)
# LED-Halter aussen an der inneren Wand, laengs der Bohrung geneigt (Halter wird kopfueber gedruckt)
XW=35.5; ca,sa=cos(radians(LED_TILT)),sin(radians(LED_TILT)); lt=LED_IN+LED_SEAT   # Wandflaeche im Schacht; Absatz fuer den Bund
cy_,sy_=cos(radians(LED_YAW)),sin(radians(LED_YAW))
lp=lambda t,n=0:(t*ca-n*sa,LED_Z+t*sa+n*ca)              # (u,z): u waagerecht laengs der Bohrung ab Wandflaeche; t laengs, n quer nach oben
rot=lambda x,y,z=0:r5([x*ct-y*st,x*st+y*ct,z])           # Richtung lokal -> Modell
LEDA=lambda k:rot(ca*cy_,k*ca*sy_,sa); LEDP=lambda t,k:L(XW+t*ca*cy_,k*(LED_Y+t*ca*sy_),LED_Z+t*sa)
for i,k in enumerate((1,-1)):            # Block als eigener Koerper, innen an der Wand abgeschnitten, dann angefuegt
    h=LED_W/2; B=f"LED_Block_{i+1}"
    ext(B,{"origin":L(XW-h*k*sy_,k*LED_Y+h*cy_,0),"x_dir":rot(cy_,k*sy_),"y_dir":Z},[lp(14,h),lp(-LED_BLOCK,h),lp(-LED_BLOCK,-h),lp(14,-h)],LED_W,"new",body=B)
    box(f"LED_Trim_{i+1}",10,33.9,-YO,YO,40,85,"intersect",B)
    c("solid.combine",target=D,tools=[B],operation="join",name=f"Join_LED_Block_{i+1}")
    cyl(f"LED_Bore_{i+1}",LED_BORE,lt+4,LEDP(-lt-1,k),LEDA(k),"cut",D)
    cyl(f"LED_Rear_{i+1}",LED_REAR,LED_BLOCK-lt+3,LEDP(-LED_BLOCK-3,k),LEDA(k),"cut",D)
# Kamera: Platine liegt rundum auf 1,5 mm Rand, der Deckel haelt sie von oben (Camera_Pad). Bis 2026-12-22: zwei Federarme
z0=PCB_Z-.1; hx,hy=12.9,15.4
box("Camera_Recess",PCB_X-hx,PCB_X+hx,-hy,hy,z0,LID+1,"cut",D)
box("Camera_Opening",PCB_X-10.8,PCB_X+11,-13.5,13.5,LID-9,LID+1,"cut",D)
cyl("Camera_Lens_Bore",LENS_D+1.2,12,L(LENS_X,0,LID-9),Z,"cut",D)
box("Ribbon_Notch",PCB_X-16.2,PCB_X-10.8,-10,10,z0,LID+1,"cut",D)
# Schrauben M3x8 in Kernloch. Aussen an den Deckelloechern von v1, innen neue Loecher: die alten (41,25/15) laegen auf der Platine
for i,(x,y) in enumerate(((37.2,19.2),(37.2,-19.2),(77,18.6),(77,-18.6))): cyl(f"Holder_Pilot_{i+1}",2.5,6.5,L(x,y,LID-6),Z,"cut",D)

for i,k in enumerate((1,-1)):            # Deckel: 89...92 (lokal LID...LID+3), Senkung wie die vorhandenen Loecher
    cyl(f"Lid_Old_Hole_Fill_{i+1}",8.4,3,L(41.25,k*15,LID),Z,"join","Lid")
    cyl(f"Lid_Screw_{i+1}",3.4,8,L(37.2,k*19.2,LID-2),Z,"cut","Lid")
    cone(f"Lid_Screw_Head_{i+1}",1.7,4.06,2.36,L(37.2,k*19.2,LID+.84),Z,"cut","Lid")
# Deckelfenster aussen verkleinert, vier Stempel druecken auf die Ecken der Platine; der schmale Grat am Ende wird beim Anschrauben gequetscht
PT=round(PCB_Z+PCB_T,5)
box("Lid_Window_Fill",65,71,-17.5,17.5,LID,LID+3,"join","Lid")
for i,k in enumerate((1,-1)):
    s=lambda a,b:sorted((k*a,k*b))
    box(f"Lid_Window_Corner_{i+1}",61,71,*s(10.5,18),LID,LID+3,"join","Lid")
    for m,x0 in (("Inner",PCB_X-12.2),("Outer",PCB_X+8.9)):
        box(f"Camera_Pad_{m}_{i+1}",x0,x0+3.4,*s(12,14.9),PT+PAD_GAP,LID+.5,"join","Lid")
        box(f"Camera_Pad_Ridge_{m}_{i+1}",x0,x0+3.4,*s(14.1,14.9),PT-PAD_PRESS,PT+.8,"join","Lid")

# ---------- Kaufteile als Platzhalter, nicht drucken ----------
P="Camera"
box("Camera_PCB",PCB_X-12.5,PCB_X+12.5,-15,15,PCB_Z,PCB_Z+PCB_T,"new",body=P)
cyl("Camera_Lens",LENS_D,PCB_Z-LENS_Z+.5,L(LENS_X,0,LENS_Z),Z,"join",P)
box("Camera_Heatsink",LENS_X-5,LENS_X+5,-5.4,5.4,PCB_Z+1,PCB_Z+8.2,"join",P)
LEDS=["LED_1","LED_2"]
for b,k in zip(LEDS,(1,-1)):
    cyl(b+"_Lens",3,LED_SEAT,LEDP(-lt,k),LEDA(k),"new",body=b)
    cyl(b+"_Flange",3.8,1.2,LEDP(-lt-1.2,k),LEDA(k),"join",b)
    cyl(b+"_Wires",5.4,8,LEDP(-lt-9,k),LEDA(k),"join",b)
c("appearance.assign",bodies=[P],color="#2a7f4f"); c("appearance.assign",bodies=LEDS,color="#ffd27a")
c("appearance.assign",bodies=[D],color="#e8e8e4"); c("appearance.assign",bodies=[SV],color="#5b9bd5"); c("appearance.assign",bodies=[F],color="#f0a030"); c("appearance.assign",bodies=[G],color="#8a9097")
c("body.print_face",body=D,point=L(48,-29,LID)); c("body.print_face",body=SV,point=L(45,-33,50)); c("body.print_face",body=F,point=L(60,0,30+DZ)); c("body.print_face",body="Lid",point=L(60,-30,LID+3)); c("body.print_face",body=G,point=r5([*pol(82,40),0]))
json.dump({"commands":C},open("camera_module_build.json","w"),indent=0)
d=RAMP_P; n=(-sin(radians(RAMP)),cos(radians(RAMP)))
print(len(C),"Schritte; Schwenkradius",round(R_OUT,2),"Rampenkante",round(XC,2),round(ramp(XC),2),
      "Durchgang Objektiv-Rampe",round((LENS_X+LENS_D/2-d[0])*n[0]+(LENS_Z-d[1])*n[1],1))
