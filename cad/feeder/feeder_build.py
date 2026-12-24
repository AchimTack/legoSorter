# Feeder (v2): schraege Scheibe mit 0,3-l-Vorrat, Direktantrieb und kurzem Zickzack-Schacht (Masse hier aendern).
# Variante mit Zahnraedern: lokal in archiv/feeder_v2_mit_zahnraedern_2026-12-22/
# python feeder_build.py  &&  solidcraft-cli run feeder_build.json --save feeder.sc
# Koordinaten wie im Separator: z 0 = Oberkante des Moduls darunter, Saeulen bei 45/225/315 Grad.
import json
from math import *
TILT=50.; AZ=165.     # Neigung der Scheibe; Richtung des Fallschachts wie v1
CX,CZ=5.,62.9         # Scheibenmitte (v1: 28 / 62): weiter vorn, dahinter ist Platz fuer den Zickzack-Schacht
DISC_R=74.; DISC_T=5.; BACK=.5    # Scheibe: Radius, Dicke, Abstand zur Rueckwand
GAP=.8; PLATE=4.; WALL=2.4        # Luft am Rand, Rueckwand, Wand
TOP=130.              # hoechste Stelle: Rand oben an der Scheibe
TOWER=((40.,TOP),(88.,95.))   # Oberkante des Fallschachts (x, z): faellt nach hinten ab. Teile blieben im hinteren Drittel meist unter z 80, sehr sprungfreudige bis 94 (Simulation)
HOP_Z=85.; RIM=22.    # Rand der Wanne: vorn waagerecht auf HOP_Z (18 ueber der oberen Marke), oben um die Scheibe RIM ueber der Rueckwand (16,5 vor der Scheibe).
                      # Vorher rundum 130: die Ecken ragten 104 vor die Scheibenmitte, die Scheibe liess sich schlecht einsetzen
FILL_Z=(57.,67.)      # Fuellmarken: ca. 0,2 l (damit anfangen) und 0,3 l
# Taschen (Breite, Tiefe radial): 11 normale, 2 doppelt breite und 1 tiefe fuer das 16er-Zahnrad. Seit 2026-12-23 tiefer (vorher 7,6 / 14).
# Doppelte Tasche = 2 normale Schlitze nebeneinander + 1 in der Mitte: der Boden folgt so dem Rand und ist ueberall gleich tief
SLOT=(18.2,9.5); DEEP=(20.,15.); SLOTS=13; WIDE=(5,10)   # WIDE: Nummern der doppelten Taschen, 0 = die tiefe; 14 Taschen gesamt
POCKET_CH=.8; POCKET_FLARE=1.     # Fase vorn; Tasche wird nach hinten je Seite so viel breiter
PAD_D=6.; PAD_T=.6; PAD_FIT=.3; PAD_GAP=.05; PAD_R=28.   # 3 PTFE-Gleitpunkte: Dicke nachmessen!
WIN_R0=54.; WIN_W0=29.; WIN_W1=33.; WIN_E=18.; SKEW=18.  # Fenster; WIN_E: Einlaufkante am Rand, dadurch fallen die Teile mittig in den Schacht (vorher 33); Einlaufkante 45 Grad schraeg: uebereinander liegende Teile fallen nacheinander
SH_Y=33.; RING_H=10.; RO=87.6; RI=85.2
MF=-PLATE             # Anschraubflaeche des Motors (n)
# Einsatz, liegt beim Druck auf der Wange. Zwei glatte Rampen: Dach- und W-Formen verteilten die Teile in der Simulation nicht besser
W0=32.6; GX=30.; GUARD_GAP=.6; GUARD_T=2.; RAMP=40.
B1=(60.,44.); B_T=2.4       # untere Kante der oberen Rampe, Dicke
C1=(53.,-2.); C_T=2.        # untere Kante der unteren Rampe, Dicke
SKIRT_GAP=23.         # Abstand der Wange zum Kegel des Separators (Stege 1,4 hoch). Seit 2026-12-23 20 mm kuerzer, vorher 3 (so tief wie der Abweiser)
INS_SX=24.; INS_SZ=48.
DRV_X=42.; DRV_Z=28.; DRV_HX=30.5; DRV_HZ=27.; DRV_S=6.  # ULN2003 wie v1

C=[]
def c(cmd,**p): C.append({"command":cmd,"params":p})
ta,az=radians(TILT),radians(AZ)
E=(cos(az),sin(az),0.); Y=(-sin(az),cos(az),0.)
U=(cos(ta)*E[0],cos(ta)*E[1],sin(ta)); N=(-sin(ta)*E[0],-sin(ta)*E[1],cos(ta))
def W(x,y,z): return [round(x*E[i]+y*Y[i]+(z if i==2 else 0),5) for i in range(3)]
def D(u,t,n): return [round(CX*E[i]+(CZ if i==2 else 0)+u*U[i]+t*Y[i]+n*N[i],5) for i in range(3)]
def XZ(u,n): return (CX+u*cos(ta)-n*sin(ta), CZ+u*sin(ta)+n*cos(ta))
tilted=lambda n:{"origin":D(0,0,n),"x_dir":list(U),"y_dir":list(Y)}
flat=lambda z:{"origin":[0,0,z],"x_dir":list(E),"y_dir":list(Y)}
side=lambda y:{"origin":W(0,y,0),"x_dir":list(E),"y_dir":[0,0,1]}       # Normale zeigt nach -y
Z=(0,0,1)
def poly(name,plane,pts):
    c("sketch.create",plane=plane,name=name); c("sketch.line",points=[[round(a,5) for a in q] for q in pts],closed=True); c("sketch.finish")
def ext(name,plane,pts,dist,op,tgt=None,body=None):
    poly("S_"+name,plane,pts); p=dict(sketch="S_"+name,distance=dist,operation=op,name=name)
    if tgt:p["targets"]=[tgt]
    if body:p["body_name"]=body
    c("solid.extrude",**p)
def cyl(name,d,h,base,axis,op,tgt=None,body=None):
    p=dict(diameter=d,height=h,base=base,axis=list(axis),operation=op,name=name)
    if tgt:p["targets"]=[tgt]
    if body:p["body_name"]=body
    c("solid.cylinder",**p)
def cone(name,r0,r1,h,base,axis,tgt): c("solid.cone",radius=r0,top_radius=r1,height=h,base=base,axis=list(axis),operation="cut",name=name,targets=[tgt])
def comb(t,tools,op,name): c("solid.combine",target=t,tools=tools,operation=op,name=name)
def arc(r,a0,a1,n=24): return [(r*cos(radians(a0+(a1-a0)*i/n)),r*sin(radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
G="Feeder_Housing"; R_IN=DISC_R+GAP; R_OUT=R_IN+WALL

# ---------- Gehaeuse: Wanne = schraeger Zylinder, vorn vom senkrechten Aussenzylinder begrenzt ----------
cyl("Bowl",2*R_OUT,PLATE+175,D(0,0,-PLATE),N,"new",body=G)
tip=XZ(-R_OUT,-PLATE)[0]
ext("Keel",flat(0),[(tip-3,-SH_Y-1),(tip+3,-SH_Y-1),(tip+3,SH_Y+1),(tip-3,SH_Y+1)],11,"join",G)
cyl("Bowl_Outline",2*RO,TOP,[0,0,0],Z,"intersect",G)
cyl("Bowl_Inside",2*R_IN,180,D(0,0,0),N,"new",body="Bowl_Core"); cyl("Bowl_Inside_Outline",2*RI,TOP+10,[0,0,0],Z,"intersect","Bowl_Core")
for i,z in enumerate(FILL_Z):
    cyl(f"Fill_Mark_{i+1}",2*RI+1.2,1.2,[0,0,z],Z,"new",body=f"Fill_Tool_{i+1}")
    ext(f"Fill_Mark_Front_{i+1}",flat(z-1),[(-60,-99),(99,-99),(99,99),(-60,99)],4,"cut",f"Fill_Tool_{i+1}")
comb(G,["Bowl_Core"],"cut","Bowl_Hollow"); comb(G,["Fill_Tool_1","Fill_Tool_2"],"cut","Fill_Mark_Cut")
# ---------- Seitenwaende = Stuetzen und Schachtwaende ----------
def on_n(n,z): return CX+((z-CZ)*cos(ta)-n)/sin(ta)     # x auf der Ebene n in Hoehe z
xe=sqrt(RO**2-(SH_Y+WALL)**2)-.3; s0=-sqrt(R_OUT**2-SH_Y**2)+1.9
p0=XZ(s0,-PLATE+.5); xf=-xe; nf=(CX+s0*cos(ta)-xf)/sin(ta); p2=XZ(s0,nf)
ur=sqrt(R_OUT**2-SH_Y**2)-1; p1=XZ(ur,-PLATE+.5); p3=XZ(ur+1,0); p4=XZ(ur+1,(TOP-p3[1])/cos(ta))   # vorn bis an den schraegen Wannenrand, sonst bleibt dort ein Spalt offen
for i,y in enumerate((-SH_Y,SH_Y+WALL)):
    ext(f"Side_Wall_{i+1}",side(y),[(-xe,0),(xe,0),(xe,TOP),p4,p3,p1,p0,p2],WALL,"join",G)
# ---------- Grundring, Schachtwand ----------
cyl("Ring",2*RO,TOP,[0,0,0],Z,"new",body="Ring")
for i,d in enumerate((45,225,315)):
    q=radians(d-AZ); r=lambda x,y:(x*cos(q)-y*sin(q),x*sin(q)+y*cos(q))
    ext(f"Web_{i+1}",flat(0),[r(84,-4),r(92,-4),r(92,4),r(84,4)],RING_H,"join","Ring")
    cyl(f"Pillar_{i+1}",10,RING_H,[round(92*cos(radians(d)),5),round(92*sin(radians(d)),5),0],Z,"join","Ring")
cyl("Ring_Inside",2*RI,TOP+2,[0,0,-1],Z,"cut","Ring")
yb=SH_Y+WALL/2
ext("Ring_Top",flat(RING_H),[(40,-yb),(99,-yb),(99,-99),(-99,-99),(-99,99),(99,99),(99,yb),(40,yb)],TOP,"cut","Ring")
for i,d in enumerate((45,225,315)):
    cyl(f"Pin_Hole_{i+1}",5.4,6,[round(92*cos(radians(d)),5),round(92*sin(radians(d)),5),-1],Z,"cut","Ring")
# ---------- Treiber wie v1: zwei Stege aussen an der Seitenwand ----------
yw=-SH_Y-WALL; yf=yw-DRV_S
for i,x in enumerate((DRV_X-DRV_HX/2,DRV_X+DRV_HX/2)):
    ext(f"Driver_Rib_{i+1}",flat(0),[(x-3,yf),(x+3,yf),(x+3,yw+1),(x-3,yw+1)],DRV_Z+DRV_HZ/2+3,"join",G)
    for j,z in enumerate((DRV_Z-DRV_HZ/2,DRV_Z+DRV_HZ/2)): cyl(f"Driver_Pilot_{2*i+j+1}",1.8,7.5,W(x,yf-1,z),Y,"cut",G)
DB="Driver_ULN2003"            # Platzhalter, nicht drucken
ext("Driver_Board",side(yf),[(DRV_X-17.5,DRV_Z-16),(DRV_X+17.5,DRV_Z-16),(DRV_X+17.5,DRV_Z+16),(DRV_X-17.5,DRV_Z+16)],1.6,"new",body=DB)
ext("Driver_Plugs_Envelope",side(yf-1.5),[(DRV_X-15,DRV_Z-11),(DRV_X+15,DRV_Z-11),(DRV_X+15,DRV_Z+11),(DRV_X-15,DRV_Z+11)],21.5,"join",DB)
comb(G,["Ring"],"join","Join_Ring")
# ---------- Rand der Wanne: weg ist nur, was hoeher als HOP_Z und weiter als RIM vor der Rueckwand liegt ----------
ext("Hopper_Rim",side(-110),[(-110,HOP_Z),(on_n(RIM,HOP_Z),HOP_Z),(on_n(RIM,TOP+5),TOP+5),(-110,TOP+5)],-220,"cut",G)
ext("Tower_Top",side(-110),[*TOWER,(110,TOWER[1][1]),(110,TOP+10),(TOWER[0][0],TOP+10)],-220,"cut",G)
# ---------- Motor direkt an der Rueckwand, M3x8 Senkkopf von vorn, Muttern hinten ----------
cyl("Motor_Boss_Hole",9.6,PLATE+2,D(0,0,-PLATE-1),N,"cut",G)
for i,t in enumerate((-17.5,17.5)):
    cyl(f"Motor_Screw_{i+1}",3.4,PLATE+2,D(-8,t,-PLATE-1),N,"cut",G); cone(f"Motor_Screw_Head_{i+1}",1.7,3.4,1.7,D(-8,t,-1.7),N,G)
ext("Cable_Opening",side(-SH_Y+1),[(5,6),(14,6),(14,21),(9.5,25.5),(5,21)],WALL+2,"cut",G)
# ---------- Fenster ----------
TL="Window_Tool"; cross=lambda u:{"origin":D(u,0,0),"x_dir":list(Y),"y_dir":list(N)}
ext("Window_Tool",cross(20),[(-WIN_W0,-PLATE-.5),(WIN_E,-PLATE-.5),(WIN_E,60),(-WIN_W1,60),(-WIN_W1,0),(-WIN_W0,-PLATE)],62,"new",body=TL)
cyl("Window_Inner_Edge",2*WIN_R0,90,D(0,0,-PLATE-4),N,"cut",TL)
ub=sqrt(R_OUT**2-WIN_W1**2); ue=sqrt(R_OUT**2-WIN_E**2)
ext("Window_Skew",tilted(-PLATE-2),[(ue,WIN_E+.01),(ue-SKEW,WIN_E-SKEW),(18,WIN_E-SKEW),(18,WIN_E+9),(ue,WIN_E+9)],PLATE+2,"cut",TL)
cyl("Window_Shaft_Limit",2*RI,200,[0,0,-20],Z,"intersect",TL)     # Schachtwand aussen bleibt stehen
comb(G,[TL],"cut","Window")
ext("Rim_Lead",tilted(0),[(ub,-WIN_W1),(ub-6,-WIN_W1-4.5),(ub-8,-WIN_W1+1),(ub,-WIN_W1+1)],22,"cut",G)    # Randende am Auslauf innen angeschraegt
for i,k in enumerate((1,-1)):      # Einsatz: M3x8 Senkkopf von aussen
    cyl(f"Drop_Chute_Screw_{i+1}",3.4,WALL+2,W(INS_SX,k*(SH_Y-1) if k>0 else -SH_Y-WALL-1,INS_SZ),Y,"cut",G)
    cone(f"Drop_Chute_Screw_Head_{i+1}",1.7,3.4,1.7,W(INS_SX,k*(SH_Y+WALL-1.7),INS_SZ),[k*v for v in Y],G)
# ---------- Scheibe: Druck mit der Rueckseite aufs Bett ----------
B="Feeder_Disc"; n0=BACK; n1=n0+DISC_T
cyl("Disc",2*DISC_R,DISC_T,D(0,0,n0),N,"new",body=B)
PADS=[]
for i,a in enumerate((30,150,270)):
    q=radians(a); u,t=PAD_R*cos(q),PAD_R*sin(q); PADS.append(f"Glide_Pad_{i+1}")
    cyl(f"Glide_Pad_Pocket_{i+1}",PAD_D+PAD_FIT,PAD_T+.5,D(u,t,PAD_GAP-.5),N,"cut",B)
    cyl(f"Glide_Pad_{i+1}",PAD_D,PAD_T,D(u,t,PAD_GAP),N,"new",body=PADS[-1])   # Kaufteil
rimw=lambda w:2*degrees(asin(w/2/DISC_R)); half=degrees(atan((SLOT[0]/2-.4)/(DISC_R-SLOT[1])))   # Winkel am Rand; Versatz der Haelften einer doppelten Tasche, 0,8 ueberlappt (genau aneinander lehnt der CAD-Kern ab)
KIND=["deep"]+["wide" if i in WIDE else "slot" for i in range(1,SLOTS+1)]
ANG={"deep":rimw(DEEP[0]),"slot":rimw(SLOT[0]),"wide":rimw(SLOT[0])+2*half}
web=(360-sum(ANG[k] for k in KIND))/len(KIND)     # Stege zwischen den Taschen alle gleich breit
POCKETS=[]; a=-ANG["deep"]/2
for i,k in enumerate(KIND):
    m=a+ANG[k]/2; a+=ANG[k]+web
    for j,o in enumerate((0,-half,half) if k=="wide" else (0,)): POCKETS.append((f"Slot_{i+1}"+(f"_{'ABC'[j]}" if k=="wide" else ""),m+o)+(DEEP if k=="deep" else SLOT))
for name,a,w,d in POCKETS:
    q=radians(a); h=w/2; ri=DISC_R-d; et=[-sin(q)*U[k]+cos(q)*Y[k] for k in range(3)]
    ext(name,{"origin":D(ri*cos(q),ri*sin(q),0),"x_dir":et,"y_dir":list(N)},
        [(-h-POCKET_FLARE,n0-.01),(h+POCKET_FLARE,n0-.01),(h,n1-POCKET_CH),(h+POCKET_CH,n1+.01),(-h-POCKET_CH,n1+.01),(-h,n1-POCKET_CH)],d+3,"cut",B)
cyl("Shaft_Round",5.2,1.2,D(0,0,n0-.01),N,"cut",B)
f=degrees(asin(1.6/2.57)); ext("Shaft_Flats",tilted(n0),arc(2.57,-f,f,8)+arc(2.57,180-f,180+f,8),DISC_T+1,"cut",B)   # durchgehend, die Welle steht vorn 2 mm vor
# ---------- Einsatz im Fallschacht ----------
I="Drop_Chute"; tr=tan(radians(RAMP)); cr=cos(radians(RAMP))
zu=lambda x:B1[1]+(x-B1[0])*tr
zl=lambda x:C1[1]+(C1[0]-x)*tr
g0=GX-GUARD_T
zp=lambda x:CZ+(x-CX)*tan(radians(TILT))-PLATE/cos(radians(TILT))-GUARD_GAP   # knapp unter der Rueckwand: kein Teil springt zum Motor
ext("Guard",side(W0),[(g0,zl(g0)-C_T/cr),(GX,zl(GX)-C_T/cr),(GX,zp(GX)),(g0,zp(g0))],2*W0,"new",body=I)
ext("Lower_Ramp",side(W0),[(g0,zl(g0)),C1,(C1[0],C1[1]-C_T/cr),(g0,zl(g0)-C_T/cr)],2*W0,"new",body="Lower_Ramp")
ext("Upper_Ramp",side(W0),[B1,(90,zu(90)),(90,zu(90)-B_T/cr),(B1[0],B1[1]-B_T/cr)],2*W0,"new",body="Upper_Ramp")
# Wange: verbindet die Rampen, Oberkante liegt unter den Rutschflaechen, unten folgt sie dem Kegel
zs=lambda x:40.62-(hypot(x,W0)-15)*.364-60+SKIRT_GAP     # Kegel des Separators, Modulhoehe 60
a0=zu(0)-.4; b0=zl(0)-.4; xk=(b0-a0)/(2*tr)
ext("Cheek",side(-W0+2),[(g0,zl(g0)-.4),(xk,a0+xk*tr),(90,zu(90)-.4),*[(x,zs(x)) for x in (90,84,78,72,66,60,C1[0]+1)],(C1[0]+1,-12),(g0,zl(g0)-6)],2,"new",body="Cheek")
ext("Screw_Block_1",flat(INS_SZ-5),[(GX-1,-W0),(INS_SX-4,-W0),(INS_SX-4,-W0+6),(GX-1,-W0+6)],10,"new",body="Block_1")
ext("Screw_Block_2",flat(INS_SZ-5),[(GX-1,W0),(INS_SX-4,W0),(INS_SX-4,W0-4.5),(GX-1,W0-14.5)],10,"new",body="Block_2")
comb(I,["Lower_Ramp","Upper_Ramp","Cheek","Block_1","Block_2"],"join","Join_Drop_Chute")
cyl("Drop_Chute_Outline",2*(RI-.4),200,[0,0,-50],Z,"intersect",I)
for i,k in enumerate((1,-1)): cyl(f"Drop_Chute_Pilot_{i+1}",2.5,9,W(INS_SX,W0-8 if k>0 else -W0-1,INS_SZ),Y,"cut",I)
# ---------- Motor als Platzhalter ----------
M="Motor_28BYJ48"; m=MF
cyl("Motor_Body",28,19,D(-8,0,m-19),N,"new",body=M)
ext("Motor_Ears",tilted(m-1),[(-11.5,-21),(-4.5,-21),(-4.5,21),(-11.5,21)],1,"join",M)
for i,t in enumerate((-17.5,17.5)): cyl(f"Motor_Ear_Hole_{i+1}",4.2,3,D(-8,t,m-2),N,"cut",M)
ext("Motor_Cable_Cover",tilted(m-19),[(-25,-7.3),(-15,-7.3),(-15,7.3),(-25,7.3)],16,"join",M)
cyl("Motor_Boss",9,1.5,D(0,0,m),N,"join",M); cyl("Motor_Shaft",5,10.5,D(0,0,m+1),N,"join",M)
for i,k in enumerate((1,-1)): ext(f"Motor_Shaft_Flat_{i+1}",tilted(m+5.5),[(-4,1.5*k),(4,1.5*k),(4,4*k),(-4,4*k)],8,"cut",M)
for b,col in ((G,"#6ab500"),(B,"#e8e8e4"),(M,"#9aa4ad"),(I,"#f0a030")): c("appearance.assign",bodies=[b],color=col)
c("appearance.assign",bodies=PADS,color="#1a1a1a"); c("appearance.assign",bodies=[DB],color="#2a7f4f",opacity=.45)
# Auflageflaechen fuer den Druck
for b,p in ((G,W(tip,0,0)),(B,D(0,45,n0)),(I,W(70,-W0,0))): c("body.print_face",body=b,point=p)
if __name__=="__main__":
    json.dump({"commands":C},open("feeder_build.json","w"),indent=0)
    print(len(C),"Schritte, Taschen",len(KIND),"Steg am Rand",round(radians(web)*DISC_R,1))
