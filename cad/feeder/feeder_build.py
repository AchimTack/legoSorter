# Erzeugt die SolidCraft-Befehle fuer das Zufuehrmodul mit schraeger Scheibe (Masse hier aendern).
# python feeder_build.py  &&  solidcraft-cli run feeder_build.json --save feeder.sc
# Koordinaten wie im Separator: z 0 = Oberkante des Moduls darunter, Saeulen bei 45/225/315 Grad.
import json
from math import *
TILT=50.              # Neigung der Scheibe gegen die Waagerechte
AZ=165.               # Richtung des Fallschachts; hinter Abweiser (112) und Einlass (141) des Separators
CX,CZ=28.,62.         # Scheibenmitte: radial, Hoehe
DISC_R=70.; DISC_T=5. # Scheibe; nur eine Lage Pins tief, eine zweite Lage rollt ab; vorn ganz eben, so druckt sie ohne Stuetzen auf der Vorderseite
POCKET_N=8; POCKET_W=26.; POCKET_D=8.8   # Taschen: Anzahl, Breite (Teile bis 24 lang), Tiefe radial (Teile bis 8 dick, nur ein Pin)
POCKET_CH=.8; POCKET_FLARE=1.   # Fase vorn; Tasche wird nach hinten je Seite so viel breiter, Teile loesen sich
GLIDE_R0=24.5; GLIDE_R1=31.5; GLIDE_GAP=.3   # Ring hinten an der Scheibe, traegt die Gleitpunkte; Luft zur Rueckwand
PAD_D=6.; PAD_T=.6; PAD_FIT=.3; PAD_GAP=.05  # 3 PTFE-Gleitpunkte: Durchmesser, Dicke mit Kleber (nachmessen!), Spiel der Tasche, Luft zur Rueckwand
GAP=.8; GAP_BACK=.6   # Luft am Rand, Luft hinter der Scheibe
PLATE=4.; WALL=2.4    # Rueckwand, Wand
HOP_L=62.; HOP_TOP=76.# Laenge der Vorratswand ab Rueckwand, Oberkante der Vorratswand
RIM=20.               # Randhoehe rund um die Scheibe (ueber der Rueckwand; 14,4 ueber der Scheibe, gestapelte Teile fallen nicht heraus)
SH_Y=33.              # Fallschacht: halbe Breite; keine Wand zum Motor, so sind Muttern und Motor frei zugaenglich
WIN_R0=50.; WIN_W0=29.; WIN_W1=33. # Fenster: Innenradius, halbe Breite hinten/vorn (schraege Kanten heben Teile heraus)
RING_H=10.
RAMP_X=60.; RAMP_A=40.; RAMP_T=2.4; GUARD_X=20.; CHEEK_Y=27.; INS_GAP=.4  # Einsatz: Rampenkante, Neigung, Schutzwand; Durchgang 40 x 54
INS_TOP=29.; INS_TIP=1.2; INS_LINE=2.4   # Oberkante des Einsatzes = Druckbett (kopfueber), Breite der Auflage, Dicke der Aussenwand
SKIRT_GAP=13.; SKIRT_T=2.4; SEP_H=60.   # Schuerze im Separator: Luft ueber dem Kegel (Teile der zweiten Runde muessen darunter durch), Wandstaerke, Modulhoehe
INS_SX=68.; INS_SZ=15.  # Schrauben des Einsatzes
DRV_X=42.; DRV_Z=28.; DRV_HX=30.5; DRV_HZ=27.; DRV_S=6.  # ULN2003: Mitte, Lochabstand, Abstand zur Wand; so hoch, dass der Schraubendreher ueber den Ring passt

C=[]
def c(cmd,**p): C.append({"command":cmd,"params":p})
ta,az=radians(TILT),radians(AZ)
E=(cos(az),sin(az),0.); Y=(-sin(az),cos(az),0.)
U=(cos(ta)*E[0],cos(ta)*E[1],sin(ta))       # in der Scheibe bergauf
N=(-sin(ta)*E[0],-sin(ta)*E[1],cos(ta))     # aus der Scheibe heraus, zum Vorrat
def W(x,y,z): return [round(x*E[i]+y*Y[i]+(z if i==2 else 0),5) for i in range(3)]
def D(u,t,n): return [round(CX*E[i]+(CZ if i==2 else 0)+u*U[i]+t*Y[i]+n*N[i],5) for i in range(3)]
def XZ(u,n): return (CX+u*cos(ta)-n*sin(ta), CZ+u*sin(ta)+n*cos(ta))   # Scheibenkoordinaten im Schnitt
tilted=lambda n:{"origin":D(0,0,n),"x_dir":list(U),"y_dir":list(Y)}
flat=lambda z:{"origin":[0,0,z],"x_dir":list(E),"y_dir":list(Y)}
side=lambda y:{"origin":W(0,y,0),"x_dir":list(E),"y_dir":[0,0,1]}       # Normale zeigt nach -y
def poly(name,plane,pts):
    c("sketch.create",plane=plane,name=name); c("sketch.line",points=[[round(a,5) for a in q] for q in pts],closed=True); c("sketch.finish")
def ext(name,sk,dist,op,tgt=None,body=None,**k):
    p=dict(sketch=sk,distance=dist,operation=op,name=name,**k)
    if tgt:p["targets"]=[tgt]
    if body:p["body_name"]=body
    c("solid.extrude",**p)
def cyl(name,d,h,base,axis,op,tgt=None,body=None):
    p=dict(diameter=d,height=h,base=base,axis=list(axis),operation=op,name=name)
    if tgt:p["targets"]=[tgt]
    if body:p["body_name"]=body
    c("solid.cylinder",**p)
Z=(0,0,1)
G="Feeder_Housing"; R_IN=DISC_R+GAP; R_OUT=R_IN+WALL

# ---------- Gehaeuse: Wanne ----------
cyl("Bowl",2*R_OUT,PLATE+HOP_L,D(0,0,-PLATE),N,"new",body=G)
tip=XZ(-R_OUT,-PLATE)[0]   # Kiel zwischen den Seitenwaenden: sonst beginnt die Wanne 3 bis 9 mm ueber dem Druckbett in der Luft
poly("S_Keel",flat(0),[(tip-3,-SH_Y-1),(tip+3,-SH_Y-1),(tip+3,SH_Y+1),(tip-3,SH_Y+1)]); ext("Keel","S_Keel",11,"join",G)
cyl("Bowl_Inside",2*R_IN,HOP_L+5,D(0,0,0),N,"cut",G)
u=(HOP_TOP-CZ-RIM*cos(ta))/sin(ta); a,b=XZ(u,RIM),XZ(u+200,RIM)
poly("S_Bowl_Opening",side(100),[a,b,(-130,b[1]),(-130,HOP_TOP)]); ext("Bowl_Opening","S_Bowl_Opening",200,"cut",G)
# ---------- Seitenwaende = Stuetzen und Schachtwaende ----------
s0=-63.4; p0,p1,p2=XZ(s0,-PLATE+.5),XZ(R_OUT-1,-PLATE+.5),XZ(s0,HOP_L-1)
RO=87.6; RI=85.2; xe=sqrt(RO**2-(SH_Y+WALL)**2)-.3; SH_TOP=round(p1[1],1)
for i,y in enumerate((-SH_Y,SH_Y+WALL)):     # Extrusion nach -y
    poly(f"S_Side_Wall_{i+1}",side(y),[(-xe,0),(xe,0),(xe,SH_TOP),p1,p0,p2,(-xe,RING_H)])
    ext(f"Side_Wall_{i+1}",f"S_Side_Wall_{i+1}",WALL,"join",G)
# ---------- Grundring, Schachtwaende, Boden ----------
def arc(r,a0,a1,n=24): return [(r*cos(radians(a0+(a1-a0)*i/n)),r*sin(radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
cyl("Ring",2*RO,SH_TOP,[0,0,0],Z,"new",body="Ring")   # in voller Hoehe, unten bleibt der Ring, aussen die Schachtwand
for i,d in enumerate((45,225,315)):
    q=radians(d-AZ); r=lambda x,y:(x*cos(q)-y*sin(q),x*sin(q)+y*cos(q))
    poly(f"S_Web_{i+1}",flat(0),[r(84,-4),r(92,-4),r(92,4),r(84,4)]); ext(f"Web_{i+1}",f"S_Web_{i+1}",RING_H,"join","Ring")
    cyl(f"Pillar_{i+1}",10,RING_H,[round(92*cos(radians(d)),5),round(92*sin(radians(d)),5),0],Z,"join","Ring")
cyl("Ring_Inside",2*RI,SH_TOP+2,[0,0,-1],Z,"cut","Ring")
yb=SH_Y+WALL/2; ai=degrees(asin(yb/RI))
poly("S_Ring_Top",flat(RING_H),[(40,-yb),(99,-yb),(99,-99),(-99,-99),(-99,99),(99,99),(99,yb),(40,yb)]); ext("Ring_Top","S_Ring_Top",SH_TOP,"cut","Ring")
for i,d in enumerate((45,225,315)):
    cyl(f"Pin_Hole_{i+1}",5.4,6,[round(92*cos(radians(d)),5),round(92*sin(radians(d)),5),-1],Z,"cut","Ring")
# unten offen, der Motor wird von unten eingebaut; der Stecker geht durch die Seitenwand direkt zum Treiber
poly("S_Cable_Opening",side(-SH_Y+1),[(5,5),(14,5),(14,20),(9.5,24.5),(5,20)]); ext("Cable_Opening","S_Cable_Opening",WALL+2,"cut",G)
# ---------- Treiber: zwei senkrechte Stege ab Druckbett, aussen an der Seitenwand; die Platine wird direkt angeschraubt (4x M2x6) ----------
yw=-SH_Y-WALL; yf=yw-DRV_S
for i,x in enumerate((DRV_X-DRV_HX/2,DRV_X+DRV_HX/2)):
    poly(f"S_Driver_Rib_{i+1}",flat(0),[(x-3,yf),(x+3,yf),(x+3,yw+1),(x-3,yw+1)]); ext(f"Driver_Rib_{i+1}",f"S_Driver_Rib_{i+1}",DRV_Z+DRV_HZ/2+3,"join",G)
    for j,z in enumerate((DRV_Z-DRV_HZ/2,DRV_Z+DRV_HZ/2)):
        cyl(f"Driver_Pilot_{2*i+j+1}",1.8,7.5,W(x,yf-1,z),Y,"cut",G)
DB="Driver_ULN2003"            # Platzhalter, nicht drucken: Platine 35 x 32 und Platz fuer Stecker
poly("S_Driver_Board",side(yf),[(DRV_X-17.5,DRV_Z-16),(DRV_X+17.5,DRV_Z-16),(DRV_X+17.5,DRV_Z+16),(DRV_X-17.5,DRV_Z+16)]); ext("Driver_Board","S_Driver_Board",1.6,"new",body=DB)
poly("S_Driver_Plugs",side(yf-1.5),[(DRV_X-15,DRV_Z-11),(DRV_X+15,DRV_Z-11),(DRV_X+15,DRV_Z+11),(DRV_X-15,DRV_Z+11)]); ext("Driver_Plugs_Envelope","S_Driver_Plugs",21.5,"join",DB)
c("solid.combine",target=G,tools=["Ring"],operation="join",name="Join_Ring")
# ---------- Fenster und Motor ----------
# Fenster oben offen: kein Bogen ueber dem Fenster, an dem Teile klemmen und der Stuetzen braeuchte
TL="Window_Tool"; cross=lambda u:{"origin":D(u,0,0),"x_dir":list(Y),"y_dir":list(N)}   # Normale zeigt bergauf
poly("S_Window",cross(20),[(-WIN_W0,-PLATE-.5),(WIN_W0,-PLATE-.5),(WIN_W0,-PLATE),(WIN_W1,0),(WIN_W1,RIM+3),(-WIN_W1,RIM+3),(-WIN_W1,0),(-WIN_W0,-PLATE)])
ext("Window_Tool","S_Window",58,"new",body=TL)
cyl("Window_Inner_Edge",2*WIN_R0,RIM+12,D(0,0,-PLATE-4),N,"cut",TL)
c("solid.combine",target=G,tools=[TL],operation="cut",name="Window")
for i,k in enumerate((1,-1)):    # Randenden innen angeschraegt, fuehrt vorstehende Teile zurueck in die Tasche
    u1=sqrt(R_OUT**2-WIN_W1**2); poly(f"S_Rim_Lead_{i+1}",tilted(0),[(u1,k*WIN_W1),(u1-6,k*(WIN_W1+4.5)),(u1-8,k*(WIN_W1-1)),(u1,k*(WIN_W1-1))])
    ext(f"Rim_Lead_{i+1}",f"S_Rim_Lead_{i+1}",RIM+2,"cut",G)
cyl("Motor_Boss_Hole",9.6,PLATE+2,D(0,0,-PLATE-1),N,"cut",G)
for i,t in enumerate((-17.5,17.5)):
    cyl(f"Motor_Screw_{i+1}",3.4,PLATE+2,D(-8,t,-PLATE-1),N,"cut",G)
    c("solid.cone",radius=1.7,top_radius=3.4,height=1.7,base=D(-8,t,-1.7),axis=list(N),operation="cut",name=f"Motor_Screw_Head_{i+1}",targets=[G])
# ---------- Scheibe ----------
B="Feeder_Disc"; n0=GAP_BACK
cyl("Disc",2*DISC_R,DISC_T,D(0,0,n0),N,"new",body=B)
cyl("Glide_Ring",2*GLIDE_R1,n0-GLIDE_GAP+1,D(0,0,GLIDE_GAP),N,"join",B)
cyl("Glide_Ring_Inside",2*GLIDE_R0,n0-GLIDE_GAP,D(0,0,GLIDE_GAP),N,"cut",B)
PADS=[]
for i,a in enumerate((30,150,270)):
    q=radians(a); r=(GLIDE_R0+GLIDE_R1)/2; u,t=r*cos(q),r*sin(q); PADS.append(f"Glide_Pad_{i+1}")
    cyl(f"Glide_Pad_Pocket_{i+1}",PAD_D+PAD_FIT,PAD_T+.5,D(u,t,PAD_GAP-.5),N,"cut",B)
    cyl(f"Glide_Pad_{i+1}",PAD_D,PAD_T,D(u,t,PAD_GAP),N,"new",body=PADS[-1])   # Kaufteil, nicht drucken
c("appearance.assign",bodies=PADS,color="#1a1a1a")
for i in range(POCKET_N):
    q=2*pi*i/POCKET_N; h=POCKET_W/2; ri=DISC_R-POCKET_D; n1=n0+DISC_T
    et=[-sin(q)*U[k]+cos(q)*Y[k] for k in range(3)]
    poly(f"S_Pocket_{i+1}",{"origin":D(ri*cos(q),ri*sin(q),0),"x_dir":et,"y_dir":list(N)},
        [(-h-POCKET_FLARE,n0-.01),(h+POCKET_FLARE,n0-.01),(h,n1-POCKET_CH),(h+POCKET_CH,n1+.01),(-h-POCKET_CH,n1+.01),(-h,n1-POCKET_CH)])
    ext(f"Pocket_{i+1}",f"S_Pocket_{i+1}",POCKET_D+3,"cut",B)
cyl("Shaft_Round",5.2,1.1,D(0,0,n0),N,"cut",B)
w=1.6; f=degrees(asin(w/2.57))   # Flaechen quer zu t
poly("S_Shaft_Flat",tilted(n0),arc(2.57,-f,f,8)+arc(2.57,180-f,180+f,8)); ext("Shaft_Flat","S_Shaft_Flat",DISC_T+1,"cut",B)   # durchgehend, die Welle steht vorn 1,9 mm vor
# ---------- Einsatz im Fallschacht: Rampe wie beim Trichter bremst die Teile, Schutzwand haelt sie vom Motor weg ----------
I="Drop_Chute"; w0=SH_Y-INS_GAP
r5=RAMP_T/sin(radians(RAMP_A)); xr=90.; hr=(xr-RAMP_X)*tan(radians(RAMP_A))
poly("S_Ramp",side(w0-1),[(RAMP_X,0),(RAMP_X+r5,0),(xr,hr-RAMP_T/cos(radians(RAMP_A))),(xr,hr)]); ext("Ramp","S_Ramp",2*w0-2,"new",body=I)
poly("S_Guard",side(w0-1),[(GUARD_X-2,0),(GUARD_X,0),(GUARD_X,INS_TOP),(GUARD_X-2,INS_TOP)]); ext("Guard","S_Guard",2*w0-2,"new",body="Guard")
# Schuerze: haelt springende Teile von Auswurf- und Einlassfenster des Separators ab, beide liegen auf der Seite -y.
# Seite +y bleibt offen, dorthin dreht der Kegel die Teile weg. Unterkante folgt dem Kegel.
def skirt_z(x,y): return 40.62-(max(hypot(x,y),15)-15)*.364+SKIRT_GAP-SEP_H   # Kegel ohne Stege (1,4 hoch)
ys=[-w0+2*w0*i/24 for i in range(25)]
poly("S_Skirt_Guard",{"origin":W(GUARD_X-2,0,0),"x_dir":list(Y),"y_dir":[0,0,1]},[(-w0,1),*[(y,skirt_z(GUARD_X,y)) for y in ys],(w0,1)]); ext("Skirt_Guard","S_Skirt_Guard",2,"new",body="Skirt_Guard")
xs=[GUARD_X-2+(xr-GUARD_X+2)*i/24 for i in range(25)]
poly("S_Skirt_Side",side(-w0+SKIRT_T),[(xs[0],1),*[(x,skirt_z(x,w0)) for x in xs],(xr,1)]); ext("Skirt_Side","S_Skirt_Side",SKIRT_T,"new",body="Skirt_Side")
# Aussenwand ueber der Rampe: so steht die Rampe beim Druck kopfueber auf dem Bett
poly("S_Lining",flat(14.5),[(70,-w0+1),(xr,-w0+1),(xr,w0-1),(70,w0-1)]); ext("Lining","S_Lining",INS_TOP-14.5,"new",body="Lining")
ro=RI-INS_GAP; cyl("Lining_Inside",2*(ro-INS_LINE),INS_TOP,[0,0,1],Z,"cut","Lining")
c("solid.cone",radius=ro-INS_LINE,top_radius=ro-INS_TIP,height=2.4,base=[0,0,INS_TOP-2.4],axis=list(Z),operation="cut",name="Lining_Top",targets=["Lining"])
cheeks=[]
for i,k in enumerate((1,-1)):      # Wangen: oben schraeg, kein Absatz; 5,6 mm dick fuer die Schraube
    B2=f"Cheek_{i+1}"; cheeks.append(B2)
    poly(f"S_{B2}",{"origin":W(GUARD_X-2,0,0),"x_dir":list(Y),"y_dir":[0,0,1]},[(k*w0,0),(k*CHEEK_Y,0),(k*CHEEK_Y,19),(k*(w0-INS_TIP),INS_TOP),(k*w0,INS_TOP)])
    ext(B2,f"S_{B2}",xr-GUARD_X+2,"new",body=B2)
c("solid.combine",target=I,tools=["Guard","Skirt_Guard","Skirt_Side","Lining"]+cheeks,operation="join",name="Join_Drop_Chute")
cyl("Drop_Chute_Outline",2*(RI-INS_GAP),100,[0,0,-50],Z,"intersect",I)
cyl("Drop_Chute_Pilots",2.5,2*w0+2,W(INS_SX,-w0-1,INS_SZ),Y,"cut",I)
for i,k in enumerate((1,-1)):      # M3x8 Senkkopf von aussen durch die Seitenwand, ueber dem Ring zugaenglich
    cyl(f"Drop_Chute_Screw_{i+1}",3.4,WALL+2,W(INS_SX,k*(SH_Y-1) if k>0 else -SH_Y-WALL-1,INS_SZ),Y,"cut",G)
    c("solid.cone",radius=1.7,top_radius=3.4,height=1.7,base=W(INS_SX,k*(SH_Y+WALL-1.7),INS_SZ),axis=[k*v for v in Y],operation="cut",name=f"Drop_Chute_Screw_Head_{i+1}",targets=[G])
# ---------- Motor als Platzhalter ----------
M="Motor_28BYJ48"; m=-PLATE
cyl("Motor_Body",28,19,D(-8,0,m-19),N,"new",body=M)
poly("S_Motor_Ears",tilted(m-1),[(-11.5,-21),(-4.5,-21),(-4.5,21),(-11.5,21)]); ext("Motor_Ears","S_Motor_Ears",1,"join",M)
for i,t in enumerate((-17.5,17.5)): cyl(f"Motor_Ear_Hole_{i+1}",4.2,3,D(-8,t,m-2),N,"cut",M)
poly("S_Motor_Cable",tilted(m-19),[(-25,-7.3),(-15,-7.3),(-15,7.3),(-25,7.3)]); ext("Motor_Cable_Cover","S_Motor_Cable",16,"join",M)
cyl("Motor_Boss",9,1.5,D(0,0,m),N,"join",M)
cyl("Motor_Shaft",5,10.5,D(0,0,m+1),N,"join",M)
for i,k in enumerate((1,-1)):
    poly(f"S_Motor_Shaft_Flat_{i+1}",tilted(m+5.5),[(-4,1.5*k),(4,1.5*k),(4,4*k),(-4,4*k)]); ext(f"Motor_Shaft_Flat_{i+1}",f"S_Motor_Shaft_Flat_{i+1}",8,"cut",M)
c("appearance.assign",bodies=[G],color="#6ab500"); c("appearance.assign",bodies=[B],color="#e8e8e4"); c("appearance.assign",bodies=[M],color="#9aa4ad"); c("appearance.assign",bodies=[DB],color="#2a7f4f",opacity=.45)
c("appearance.assign",bodies=[I],color="#f0a030"); c("body.print_face",body=I,point=W(GUARD_X-1,0,INS_TOP)); c("body.print_face",body=G,point=W(tip,0,0)); c("body.print_face",body=B,point=D(0,35,n0+DISC_T))
json.dump({"commands":C},open("feeder_build.json","w"),indent=0)
print(len(C),"Schritte, Schacht bis",RI,"Oberkante",SH_TOP,"Vorrat bis z",HOP_TOP)
