# Wandelt die SolidCraft-Modelle aus cad/ in web/model.js um (Dreiecksnetze fuer index.html).
# pip install cascadio trimesh numpy scipy networkx ; python web/build_model.py
# Liest jede Moduldatei einzeln (aus einer Kopie), nicht integration.sc: deren Links koennen aelter sein.
# Danach in index.html die Zahl in model.js?v=... erhoehen, sonst zeigt der Browser das alte Modell.
import cascadio,trimesh,numpy as np,base64,json,os,re,shutil,subprocess,tempfile
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); TMP=tempfile.mkdtemp()
CLI=os.environ.get("SOLIDCRAFT_CLI",r"C:\Program Files\SolidCraft\solidcraft-cli.exe")
def load(mod):
    sc,step,glb=(os.path.join(TMP,mod+e) for e in (".sc",".step",".glb"))
    shutil.copy(os.path.join(H,"../cad",mod,mod+".sc"),sc)
    subprocess.run([CLI,"run","--in",sc,"--out",step,"--quiet"],check=True)
    names=re.findall(r"MANIFOLD_SOLID_BREP\('([^']*)'",open(step,encoding="utf-8",errors="replace").read())
    cascadio.step_to_glb(step,glb,tol_linear=0.15,tol_angular=0.4)
    s=trimesh.load(glb,process=False); L=[]
    for n in s.graph.nodes_geometry:
        T,g=s.graph[n]; m=s.geometry[g].copy(); m.apply_transform(T); m.apply_scale(1000); L.append(m)
    # Gleitpads (0,6 mm) kommen teils zu einem Netz verschmolzen an, darum Namen und Netze beide weglassen
    names=[n for n in names if not n.startswith("Glide_Pad")]; L=[m for m in L if min(m.bounding_box_oriented.primitive.extents)>1]
    if mod=="sorter":       # alle Boxen kommen als ein Netz
        names=[n for n in names if not n.startswith("Box")]; names[names.index("Rest_Box")]="Boxes"
    assert len(names)==len(L),(mod,names,len(L))
    return dict(zip(names,L))     # gleiche Reihenfolge wie im STEP
with ThreadPoolExecutor() as ex: M=dict(zip(("separator","feeder","camera_module","sorter"),ex.map(load,("separator","feeder","camera_module","sorter"))))
M["camera_module"]["LED"]=trimesh.util.concatenate([M["camera_module"].pop(n) for n in ("LED_1","LED_2")])     # ein Teil in index.html
out={}
def take(mod,z,rot,**names):
    T=trimesh.transformations.rotation_matrix(np.radians(rot),[0,0,1]); T[2,3]=z
    for k,n in names.items(): m=M[mod][n]; m.apply_transform(T); out[k]=m
# Separator und Feeder bleiben hier auf z 214 (Lage vor dem 8 mm niedrigeren Kameramodul), index.html setzt beide 8 mm tiefer (DZ),
# Separator 2 dazu 60 mm hoeher und den Feeder 120 mm hoeher. So stimmen sie mit integration.sc ueberein (206 / 266 / 326).
take("separator",214,-146.5,sepHousing="Housing",cone="Cone",deflector="Deflector",sepMotor="Motor_28BYJ48",funnel="Funnel",driverHolder="Driver_Holder")
take("feeder",214,-146.5,feedHousing="Feeder_Housing",feedDisc="Feeder_Disc",dropChute="Drop_Chute",feedMotor="Motor_28BYJ48")
take("camera_module",109,0,camHousing="Camera_Housing",holder="Flap_Holder",flap="Flap",lid="Lid",bracket="Servo_Bracket",camera="Camera",led="LED")
take("sorter",0,0,sortHousing="Sorter_Housing",motorPlate="Motor_Plate",sortMotor="Motor_28BYJ48",shaft="Motor_Shaft",chute="Chute",hub="Hub",boxes="Boxes")
b=out.pop("boxes"); mm=b.copy(); mm.merge_vertices(merge_norm=True,merge_tex=True)
for c in trimesh.graph.connected_components(mm.face_adjacency,nodes=np.arange(len(mm.faces)),min_len=20):
    p=b.submesh([c],append=True,repair=False); ce=p.bounds.mean(0); n=round(((np.degrees(np.arctan2(ce[1],ce[0]))-281.5)%360)/45)%8 or 8
    assert f"box{n}" not in out,n; out[f"box{n}"]=p
assert len(out)==31,(len(out),list(out))
buf=b"";idx={}
for k,m in out.items():
    v=m.vertices; lo=v.min(0); sc=(v.max(0)-lo)/65535; q=np.round((v-lo)/sc).astype("<u2")
    t=m.faces.astype("<u2"); assert len(v)<65536
    idx[k]=dict(o=len(buf),v=len(v),f=len(t),lo=lo.round(4).tolist(),s=sc.tolist()); buf+=q.tobytes()+t.tobytes()
    print(k,len(v),len(t),m.bounds.round(1).tolist())
open(os.path.join(H,"model.js"),"w").write("window.MODEL="+json.dumps({"parts":idx,"data":base64.b64encode(buf).decode()})+";\n")
print(len(buf)); shutil.rmtree(TMP,ignore_errors=True)
