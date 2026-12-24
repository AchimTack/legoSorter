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
XP,ZP=46.5,31.         # Drehachse (v1: 54/37, bis 2026-12-23: 54/34); Klappe, Servo und Halterunterkante wandern mit
DZ=ZP-37
XI,XO=XP-16,79.3      # Klappe innen/aussen (v1: 38/90, bis 2026-12-23: 38/79,3)
BOT=7.6               # Unterseite der Klappe und des Halters unter der Achse (bis 2026-12-23: 7)
ZB=ZP-BOT
R_OUT=hypot(XO-XP,BOT); RC=R_OUT+.4        # aeusserer Schwenkradius, mit Luft
# Mulde im Klappenboden: flache Mitte unter dem Objektiv, rundum Schraegen
DISH_Z=ZP-6.4; DISH_X=(52.5,64.5)            # tiefster Punkt; flacher Bereich innen/aussen
DISH_SIDE=28.; DISH_OUT=22.; DISH_IN=10.  # Neigung seitlich, aussen, innen (innen flach, damit die Teile beim Kippen herausrutschen)
DISH_W=6.5; DISH_FLARE=.2                # halbe Breite der Mitte unter dem Objektiv; wird zum Auswurf hin je mm so viel breiter
# Gegenlager gegenueber dem Servo: M3x10 Senkkopf, von aussen in den Dom am Halter geschraubt, die Spitze dreht sich in der Klappe
PIV_Y=27.8            # Aussenflaeche des Doms = Schraubenkopf buendig, Spitze bei PIV_Y-10
PIV_HOLE=3.4; PIV_END=17.3               # Lagerloch in der Klappe: Durchmesser, Grund (0,5 mm hinter der Schraubenspitze)
# Schacht
YW=21.6; T=2.         # Seitenwand innen, Wandstaerke
XW=35.5               # Innenwand oben (Flaeche im Schacht); unter den LEDs springt sie 45 Grad nach innen, damit die Klappe laenger wird
XN=XP-17.9; ZN=ZP+17.9*sin(radians(22))   # Innenwand unten; Oberkante des Dichtbogens
CAM_UP=3.             # Kamera und LEDs um so viel hoeher als bis 2026-12-23; die Platine taucht dafuer in eine Tasche im Deckel
LENS_X=57.5; LENS_D=22.; LENS_Z=LID-28+CAM_UP   # Objektiv: Mitte, Durchmesser, Spitze
PCB_X=LENS_X-3.7; PCB_Z=LID-4.2+CAM_UP          # Kameraplatine 25 x 30: Mitte, Unterseite
PCB_T=1.6             # Dicke der Platine, geschaetzt
# Echte Kamera, aus Fotos gemessen (2026-12-23, ca. +-1 mm). Kamerakoordinaten: cx 0 = Kante am Flachbandkabel, cx 25 = Kante zum Einlass;
# Tiefe ab Platine nach unten. Das schwarze Gehaeuse (IR-Filter) steht 4,5 mm ueber die Platine hinaus, Lichtsensor und Stecker sitzen in den Ecken
CX=lambda v:PCB_X-12.5+v
CAM_OPEN_X=CX(31)   # Oeffnung zum Einlass hin (Filtergehaeuse bis cx 29,5)
SEAT_Y=13.6           # halbe Oeffnung; die Platinenkante (y 15) liegt auf 45-Grad-Schraegen, druckt ohne Stuetzen
LIP=2.                # Dicke der Oberkante am Einlass (bis 2026-12-23: 7), nach innen 45 Grad dicker
PAD_GAP=.3; PAD_PRESS=.2                 # Stempel am Deckel: Luft zur Platine; Uebermass des Quetschgrats
RAMP=60.; RAMP_P=(84.7,60.)              # Einlauframpe: Neigung, Punkt auf der Flaeche
# Zwei LEDs 3 mm, vorverdrahtet (PATIKIL, 3-6 V, 20 mA): in der inneren Wand neben dem Objektiv, schraeg nach oben.
# und nach aussen gedreht: sie beleuchten die Seitenwaende ueber dem Bildfeld, auf die Klappe faellt nur gestreutes Licht.
# Ohne Drehung (LED_YAW 0) landet viel Licht auf Kameraplatine und schwarzem Objektiv
LED_Y=15.5; LED_Z=62.+CAM_UP; LED_TILT=45.; LED_YAW=45.   # seitlich +/-; Austritt an der Wandflaeche (ueber der Objektivspitze); Neigung (45 druckt ohne Stuetzen); Drehung zur Seitenwand
LED_BORE=3.4; LED_SEAT=4.6; LED_REAR=7.6 # Bohrung; Laenge bis zum Bund; hinten fuer die zwei Schrumpfschlaeuche (zusammen 4,8 x 2,3 mm, 19 mm lang; bis 2026-12-23: 3,2 und 6,6)
LED_IN=.5             # so weit liegt die Spitze hinter der Wandflaeche (laengs der Bohrung; bis 2026-12-23: 3,5)
LED_WALL=.8           # Restwand zwischen hinterer Bohrung und Schacht: die Bohrung laeuft dafuer nach vorn kegelig zu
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
# Einlass, links so breit wie der Schacht und oben ohne Schraege (seit 2026-12-23): die Schraege liess ueber dem Trichterboden nur 5 mm frei.
# Unterkante folgt dem Trichterauslauf 0,5 mm ueber dessen Unterkante, so deckt der Trichter den Spalt ab
SILL=[(10.5,-30.4),(8,-29.5),(6,-28.4),(4,-27.4),(2,-26.4),(0,-25.5),(-2,-24.7),(-4,-24.),(-6,-23.4),(-8,-22.8),(-10,-22.3),(-12,-21.4),(-14.1,-19.2)]
p=[(RO*sin(radians(a)),H+z) for a,z in SILL]
ext("Inlet",front(78),p+[(p[-1][0],LID),(p[0][0],LID)],14,"cut",G)
# Keil innen am Gehaeuse: oberer Teil der Einlauframpe
tr=tan(radians(RAMP)); ramp=lambda x:RAMP_P[1]-tr*(RAMP_P[0]-x)
KX=82.9; B="Inlet_Wedge"
ext("Inlet_Wedge",side(21.4),[(KX,ramp(KX)),(86.5,ramp(86.5)),(86.5,ramp(KX)-(86.5-KX))],42.8,"new",body=B)
cyl("Inlet_Wedge_Trim",2*(RI+.3),80,[0,0,10],Z,"intersect",B)
c("solid.combine",target=G,tools=[B],operation="join",name="Join_Inlet_Wedge")

# ---------- Klappe ----------
F="Flap"
ext("Flap_Tray",front(XI),[(-20,ZB),(20,ZB),(20,ZP+7),(18.8,ZP+7),(18.8,ZP-3),(-18.8,ZP-3),(-18.8,ZP+7),(-20,ZP+7)],XO-XI,"new",body=F)
box("Flap_Wall_Outer",XO-1.2,XO,-20,20,ZB,44+DZ,"join",F)
ext("Flap_Outer_Wall_Low",side(30),[(XO-10,44+DZ),(XO,40+DZ),(XO+3,40+DZ),(XO+3,47+DZ),(XO-10,47+DZ)],60,"cut",F)
# Boden auffuellen und Mulde ausschneiden (Schnittkoerper = Schnittmenge aus Laengs- und zwei Seitenprofilen)
box("Flap_Floor_Fill",XI,XO-.6,-19.4,19.4,ZB+.5,40+DZ,"join",F)
DT="Dish_Tool"; tx=lambda d,a:d*tan(radians(a)); x0,x1=XI-3,XO-1.2
ext("Dish_Tool",side(18.8),[(x0,DISH_Z+tx(DISH_X[0]-x0,DISH_IN)),(DISH_X[0],DISH_Z),(DISH_X[1],DISH_Z),(x1,DISH_Z+tx(x1-DISH_X[1],DISH_OUT)),(x1,60),(x0,60)],37.6,"new",body=DT)
for i,k in enumerate((1,-1)):            # Ebene laengs der schraegen Muldenkante, Profil quer dazu
    n=hypot(1,DISH_FLARE); d=(1/n,-k*DISH_FLARE/n); e=(-d[1],d[0]); o=(20.,k*(DISH_W+DISH_FLARE*(LENS_X-20)))
    ex,ey=r5([e[0]*ct-e[1]*st,e[0]*st+e[1]*ct,0]),Z
    far=40.; ext(f"Dish_Side_{i+1}",{"origin":L(o[0],o[1],0),"x_dir":ex,"y_dir":Z},
        [(0,DISH_Z),(k*far,DISH_Z+tx(far,DISH_SIDE)),(k*far,70),(-k*80,70),(-k*80,DISH_Z)],100,"intersect",DT)
c("solid.combine",target=F,tools=[DT],operation="cut",name="Dish")
# Unterkanten zum Auswurf hin abgeschraegt: sie tauchen beim Kippen in die runde Oeffnung der Schuette (r 48)
for i,k in enumerate((1,-1)): ext(f"Flap_Side_Bevel_{i+1}",front(XI-1),[(k*13.8,ZB-1),(k*21,ZB-1),(k*21,ZB+6.2)],11,"cut",F)
a0=degrees(asin(-BOT/17)); ext("Flap_Deflector_Disc",side(-19.5),arc(XP,ZP,17,a0,178.6,48)+[(XP-13,ZP-3),(XP-8,ZB)],3.5,"join",F)   # 0,5 mm in die Wand, sonst zwei lose Teile; innen unten frei fuer den Rand der Schuette
cyl("Horn_Screw_Access",4.5,12,L(XP,-24,ZP),EY,"cut",F)
for i,x in enumerate((XP-11,XP+11)): cyl(f"Horn_Hole_{i+1}",1.5,4,L(x,-24,ZP),EY,"cut",F)

# Gegenlager: Kegel innen an der Wand umschliesst das Lagerloch, schraeg, damit nichts daran haengen bleibt
cone("Pivot_Cone",5.5,2.9,2.8,L(XP,18.9,ZP),[-v for v in EY],"join",F)
cyl("Pivot_Hole",PIV_HOLE,21-PIV_END,L(XP,PIV_END,ZP),EY,"cut",F)
ext("Flap_Edge_Bevel",side(21),[(XI-1,ZB-1),(XI+4.9,ZB-1),(XI-1,ZB+4.9)],42,"cut",F)   # 3,9 mm, Luft zur Schuette beim Kippen

# ---------- Klappenhalter: rundum geschlossener Schacht ----------
D="Flap_Holder"; YO=YW+T
box("Top_Plate",33.5,74.5,-YO,YO,LID-5,LID,"new",body=D)
ext("Camera_Frame",side(18.8),[(PCB_X-16,LID-7),(69.5,LID-7),(72.5,LID-4),(PCB_X-16,LID-4)],37.6,"join",D)
for i,k in enumerate((1,-1)): box(f"Screw_Block_{i+1}",70,80.2,*sorted((k*14.6,k*YO)),LID-5,LID,"join",D)
for i,y in enumerate((YO,-YW)): ext(f"Side_Wall_{i+1}",side(y),[(XN-2,ZB),(87,ZB),(87,62),(80.2,LID-5),(80.2,LID),(XW-2,LID),(XW-2,ZN+XW-XN+.8),(XN-2,ZN+.8)],T,"join",D)
ext("Inner_Wall",side(YW+.1),[(XN,ZN),(XW,ZN+XW-XN),(XW,LID),(XW-2,LID),(XW-2,ZN+XW-XN+.8),(XN-2,ZN+.8),(XN-2,ZN-1),(XN,ZN-1)],2*YW+.2,"new",body="Inner_Wall"); c("solid.combine",target=D,tools=["Inner_Wall"],operation="join",name="Join_Inner_Wall")
# Dichtbogen innen, Kreis um die Klappenachse (wie v1)
ext("Seal_Arc",side(YW+.1),arc(XP,ZP,17.9,180-22,180+17.2,12)+[(XN-2,ZP-5.3),(XN-2,ZN+.8),(XN,ZN+2.8),(XN+1.3,ZN+1.3)],2*YW+.2,"join",D)
# Einlauframpe und Aussenwand: folgt der Klappenkante bis zur Achshoehe, dann senkrecht bis zum Klappenboden
lo,hi=70.,84.
for _ in range(60):
    m=(lo+hi)/2
    if hypot(m-XP,ramp(m)-ZP)<RC: lo=m
    else: hi=m
XC=lo; ac=degrees(atan2(ramp(XC)-ZP,XC-XP)); XS=XP+RC
ext("Shield",side(YW+.1),[(82.1,ramp(81.2)),(81.2,ramp(81.2))]+arc(XP,ZP,RC,ac,0,12)+[(XS,ZB),(82.1,ZB),(82.1,45.5),(81.,49.6),(82.1,51.3)],2*YW+.2,"join",D)
cyl("Holder_Outline",2*RH,H,[0,0,0],Z,"intersect",D)
# Servo: sitzt mit Horn und Klappe auf einem abnehmbaren Traeger, der von unten eingeschoben und von aussen verschraubt wird
SX0,SX1=XP-11,XP+11; SB=ZP+28; ST=ZP+50      # Traeger (Mass unveraendert 22 x 63): Breite; Block am Halter: Unterkante, Anschlag oben
box("Servo_Block",SX0,SX1,-33,-22.6,SB,LID,"join",D)
box("Servo_Stop",SX0,SX1,-37,-32,ST+.1,LID,"join",D)
cyl("Horn_Relief",35,3.5,L(XP,-24.5,ZP),EY,"cut",D)
box("Horn_Slot",XP-17.5,XP+17.5,-24.5,-21,ZB-1,ZP,"cut",D)      # unten offen, die Scheibe der Klappe faehrt hier hoch
# Dom fuer das Gegenlager, oben 45 Grad (Halter wird kopfueber gedruckt)
ext("Pivot_Boss",front(XP-4.5),[(YO-.1,ZP-5),(PIV_Y,ZP-5),(PIV_Y,ZP+4.5),(YO-.1,ZP+4.5+PIV_Y-YO+.1)],9,"join",D)
cyl("Pivot_Pilot",2.5,PIV_Y-YW+2,L(XP,YW-1,ZP),EY,"cut",D)
cone("Pivot_Screw_Head",3.4,1.25,2.15,L(XP,PIV_Y,ZP),[-v for v in EY],"cut",D)
SV="Servo_Bracket"
box("Servo_Bracket",SX0,SX1,-37,-33,24+DZ,ST,"new",body=SV)
box("Servo_Cutout",XP-6.3,XP+6.3,-38,-32,30.8+DZ,54+DZ,"cut",SV)
for i,z in enumerate((28.6+DZ,56.2+DZ)): cyl(f"Servo_Screw_{i+1}",1.8,8,L(XP,-39,z),EY,"cut",SV)
for i,(x,z) in enumerate(((XP+u,ZP+v) for u,v in ((-6.5,33),(6.5,33),(-6.5,45),(6.5,45)))):   # M3x10 Senkkopf
    cyl(f"Bracket_Screw_{i+1}",3.4,6,L(x,-38,z),EY,"cut",SV)
    cone(f"Bracket_Screw_Head_{i+1}",3.4,1.7,1.7,L(x,-37,z),EY,"cut",SV)
    cyl(f"Bracket_Pilot_{i+1}",2.5,9,L(x,-34,z),EY,"cut",D)
# LED-Halter aussen an der inneren Wand, laengs der Bohrung geneigt (Halter wird kopfueber gedruckt)
ca,sa=cos(radians(LED_TILT)),sin(radians(LED_TILT)); lt=LED_IN+LED_SEAT   # Wandflaeche im Schacht; Absatz fuer den Bund
cy_,sy_=cos(radians(LED_YAW)),sin(radians(LED_YAW))
lp=lambda t,n=0:(t*ca-n*sa,LED_Z+t*sa+n*ca)              # (u,z): u waagerecht laengs der Bohrung ab Wandflaeche; t laengs, n quer nach oben
rot=lambda x,y,z=0:r5([x*ct-y*st,x*st+y*ct,z])           # Richtung lokal -> Modell
LEDA=lambda k:rot(ca*cy_,k*ca*sy_,sa); LEDP=lambda t,k:L(XW+t*ca*cy_,k*(LED_Y+t*ca*sy_),LED_Z+t*sa)
nw=ca*cy_; tw=sqrt(1-nw*nw)               # Bohrung zur Wand: Anteil laengs und quer zur Wandnormalen
rc=round((lt*nw-LED_WALL)/tw,5); rl=LED_REAR/2-.1; lc=round((rl*tw+LED_WALL)/nw,5)   # Kegel: Radius am Bund (Bund 3,8 mm), Anfang des Kegels (0,1 mm Absatz, buendig gibt es einen Splitter)
assert rc>=1.95, rc
for i,k in enumerate((1,-1)):            # Block als eigener Koerper, innen an der Wand abgeschnitten, dann angefuegt
    h=LED_W/2; B=f"LED_Block_{i+1}"
    ext(B,{"origin":L(XW-h*k*sy_,k*LED_Y+h*cy_,0),"x_dir":rot(cy_,k*sy_),"y_dir":Z},[lp(14,h),lp(-LED_BLOCK,h),lp(-LED_BLOCK,-h),lp(14,-h)],LED_W,"new",body=B)
    box(f"LED_Trim_{i+1}",10,XW-1.6,-YO,YO,40,88,"intersect",B)
    c("solid.combine",target=D,tools=[B],operation="join",name=f"Join_LED_Block_{i+1}")
    cyl(f"LED_Bore_{i+1}",LED_BORE,lt+4,LEDP(-lt-1,k),LEDA(k),"cut",D)
    cyl(f"LED_Rear_{i+1}",LED_REAR,LED_BLOCK-lc+3,LEDP(-LED_BLOCK-3,k),LEDA(k),"cut",D)
    cone(f"LED_Rear_Cone_{i+1}",rl,rc,round(lc-lt,5),LEDP(-lc,k),LEDA(k),"cut",D)
# Kamera: Platine liegt nur mit den Laengskanten auf 45-Grad-Schraegen, der Deckel haelt sie von oben (Camera_Pad). Alles andere ist frei
u=SEAT_Y-15
ext("Camera_Seat",front(PCB_X-12.9),[(.3-SEAT_Y,PCB_Z+u-.3),(SEAT_Y-.3,PCB_Z+u-.3),(15.4,PCB_Z+.4),(15.4,LID+1),(-15.4,LID+1),(-15.4,PCB_Z+.4)],25.8,"cut",D)
box("Camera_Opening",PCB_X-12.9,PCB_X+12.9,-SEAT_Y,SEAT_Y,LID-9,LID+1,"cut",D)
box("Camera_Filter_Opening",PCB_X+12,CAM_OPEN_X,-12.5,12.5,LID-9,LID+1,"cut",D)       # daneben bleibt der Anschlag fuer die Platine
box("Camera_Corner_Pockets",CX(-.8),CX(9),-16.2,16.2,LID-9,LID+1,"cut",D)              # Lichtsensor (-y) und Stecker (+y)
box("Camera_Wire_Notch",CX(13.5),CX(20.5),-17,0,LID-9,LID+1,"cut",D)                   # rot-schwarzes Kabel des IR-Filters
box("Ribbon_Notch",XW,PCB_X-10.8,-9.5,9.5,LID-9,LID+1,"cut",D)                     # Kabel kommt an der Unterseite der Platine heraus
# Schraege Klappe unter dem Flachbandkabel: kein direktes Licht durch den Kabelschlitz, keine Teile dahinter
ext("Ribbon_Shield",side(10.5),[(XW-.5,PCB_Z-3.5),(XW,PCB_Z-4),(XW+5,PCB_Z-9),(XW+5,PCB_Z-11.3),(XW-.5,PCB_Z-5.8)],21,"join",D)
# Oberkante am Einlass duenn und innen schraeg, Schraubenbloecke zum Schacht hin angefast
ext("Inlet_Lip",side(14.6),[(82,LID-LIP),(74.5,LID-LIP),(69.5,LID-LIP-5),(69.5,LID-9),(82,LID-9)],29.2,"cut",D)
for i,k in enumerate((1,-1)): ext(f"Screw_Block_Chamfer_{i+1}",front(69.5),[(k*14.5,LID-2.9),(k*16.7,LID-5.1),(k*14.5,LID-5.1)],12,"cut",D)
# Schrauben M3x8 in Kernloch. Aussen an den Deckelloechern von v1, innen neue Loecher: die alten (41,25/15) laegen auf der Platine
for i,(x,y) in enumerate(((37.2,19.2),(37.2,-19.2),(77,18.6),(77,-18.6))): cyl(f"Holder_Pilot_{i+1}",2.5,6.5,L(x,y,LID-6),Z,"cut",D)

for i,k in enumerate((1,-1)):            # Deckel: 89...92 (lokal LID...LID+3), Senkung wie die vorhandenen Loecher
    cyl(f"Lid_Old_Hole_Fill_{i+1}",8.4,3,L(41.25,k*15,LID),Z,"join","Lid")
    cyl(f"Lid_Screw_{i+1}",3.4,8,L(37.2,k*19.2,LID-2),Z,"cut","Lid")
    cone(f"Lid_Screw_Head_{i+1}",1.7,4.06,2.36,L(37.2,k*19.2,LID+.84),Z,"cut","Lid")
# Deckelfenster aussen verkleinert, vier Stempel druecken auf die Ecken der Platine; der schmale Grat am Ende wird beim Anschrauben gequetscht
PT=round(PCB_Z+PCB_T,5)
box("Lid_Window_Fill",65,71,-17.5,17.5,LID,LID+3,"join","Lid")
for i,k in enumerate((1,-1)): box(f"Lid_Window_Corner_{i+1}",61,71,*sorted((k*10.5,k*18)),LID,LID+3,"join","Lid")
# Tasche von unten fuer die Platine; ueber den Loetpunkten des Lichtsensors tiefer. Kabelschlitz neben die Platine versetzt (vorher x 41-44,7)
PK=round(PT+1,5)        # Decke der Tasche
box("Lid_Old_Ribbon_Slot_Fill",40.2,45.5,-9.6,9.6,LID,LID+3,"join","Lid")
box("Lid_Camera_Pocket",CX(-.7),CX(25.7),-15.7,15.7,LID-1,PK,"cut","Lid")
box("Lid_Solder_Pocket",CX(-.7),CX(8.5),-15.7,-10,LID-1,PK+.7,"cut","Lid")
box("Lid_Ribbon_Slot",XW,CX(-.1),-9,9,LID-1,LID+4,"cut","Lid")
for n,x0,y0,y1 in (("Inner_1",CX(.3),12.,14.9),("Inner_2",CX(.3),-9.4,-6.5),("Outer_1",CX(21.4),12.,14.9),("Outer_2",CX(21.4),-14.9,-12.)):   # Inner_2 neben den Loetpunkten
    e=(y0,y0+.8) if y0<0 else (y1-.8,y1)
    box(f"Camera_Pad_{n}",x0,x0+3.4,y0,y1,PT+PAD_GAP,PK+.5,"join","Lid")
    box(f"Camera_Pad_Ridge_{n}",x0,x0+3.4,*e,PT-PAD_PRESS,PT+.8,"join","Lid")

# ---------- Kaufteile als Platzhalter, nicht drucken ----------
P="Camera"
box("Camera_PCB",PCB_X-12.5,PCB_X+12.5,-15,15,PCB_Z,PCB_Z+PCB_T,"new",body=P)
cyl("Camera_Lens",LENS_D,PCB_Z-16-LENS_Z,L(LENS_X,0,LENS_Z),Z,"join",P)
cyl("Camera_Barrel",15.5,16.5,L(LENS_X,0,PCB_Z-16.2),Z,"join",P)
cam=lambda n,x0,x1,y0,y1,d0,d1: box(n,CX(x0),CX(x1),15-y1,15-y0,PCB_Z-d1,PCB_Z-d0,"join",P)   # y ab Kante mit dem Stecker, Tiefe ab Platine
ext("Camera_Filter",flat(PCB_Z-9),[(CX(a),15-b) for a,b in ((6,8),(10,3.3),(24,3.3),(29.5,9),(29.5,20.5),(24,26.8),(10,26.8),(6,22))],5.5,"join",P)
cam("Camera_Plug",0,7.7,0,4.2,-.1,5); cam("Camera_Ribbon_Connector",0,5,5,24,-.1,2.7); cam("Camera_Ribbon",-3.4,.1,7,23,1,1.6)
cyl("Camera_Light_Sensor",5.7,10.1,L(CX(2.9),-12.1,PCB_Z-10),Z,"join",P)
box("Camera_Heatsink",CX(12.8),CX(23),-5.4,5.4,PCB_Z+1,PCB_Z+8.2,"join",P)
LEDS=["LED_1","LED_2"]
for b,k in zip(LEDS,(1,-1)):
    cyl(b+"_Lens",3,LED_SEAT,LEDP(-lt,k),LEDA(k),"new",body=b)
    cyl(b+"_Flange",3.8,1.2,LEDP(-lt-1.2,k),LEDA(k),"join",b)
    for q in (1,-1):                     # zwei Schrumpfschlaeuche uebereinander, die flache Seite zur anderen LED
        w=[p+1.25*q*v for p,v in zip(LEDP(-lt-1-19.3,k),rot(-sa*cy_,-k*sa*sy_,ca))]
        cyl(b+("_Wire_Top" if q>0 else "_Wire_Bottom"),2.3,19.3,w,LEDA(k),"join",b)
c("appearance.assign",bodies=[P],color="#2a7f4f"); c("appearance.assign",bodies=LEDS,color="#ffd27a")
c("appearance.assign",bodies=[D],color="#e8e8e4"); c("appearance.assign",bodies=[SV],color="#5b9bd5"); c("appearance.assign",bodies=[F],color="#f0a030"); c("appearance.assign",bodies=[G],color="#8a9097")
c("body.print_face",body=D,point=L(48,-29,LID)); c("body.print_face",body=SV,point=L(XP-9,-33,ZP+16)); c("body.print_face",body=F,point=L(60,0,ZB)); c("body.print_face",body="Lid",point=L(60,-30,LID+3)); c("body.print_face",body=G,point=r5([*pol(82,40),0]))
json.dump({"commands":C},open("camera_module_build.json","w"),indent=0)
d=RAMP_P; n=(-sin(radians(RAMP)),cos(radians(RAMP)))
print("LED: Radius am Bund",rc,"voll ab",lc)
print(len(C),"Schritte; Schwenkradius",round(R_OUT,2),"Rampenkante",round(XC,2),round(ramp(XC),2),
      "Durchgang Objektiv-Rampe",round((LENS_X+LENS_D/2-d[0])*n[0]+(LENS_Z-d[1])*n[1],1))
