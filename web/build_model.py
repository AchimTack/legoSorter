# Wandelt die STEP-Exporte aus cad/ in web/model.js um (Dreiecksnetze fuer index.html).
# pip install cascadio trimesh numpy scipy networkx ; python web/build_model.py
# Separatoren und Sortiermodul kommen aus integration.step, das Kameramodul aus seinem eigenen STEP
# (dieselbe Lage, nur 109 mm tiefer), damit Aenderungen daran ohne neuen Gesamtexport ankommen.
import cascadio,trimesh,numpy as np,base64,json,os,tempfile
H=os.path.dirname(os.path.abspath(__file__)); TMP=tempfile.mkdtemp()
def load(f,dz=0):
    glb=os.path.join(TMP,"m.glb")
    cascadio.step_to_glb(os.path.join(H,"../cad",f),glb,tol_linear=0.15,tol_angular=0.4)
    s=trimesh.load(glb,process=False); L=[]
    for n in s.graph.nodes_geometry:
        T,g=s.graph[n]; m=s.geometry[g].copy(); m.apply_transform(T); m.apply_scale(1000); m.apply_translation([0,0,dz]); L.append(m)
    return L
def split(m):
    mm=m.copy(); mm.merge_vertices(merge_norm=True,merge_tex=True)
    return [m.submesh([c],append=True,repair=False) for c in trimesh.graph.connected_components(mm.face_adjacency,nodes=np.arange(len(mm.faces)),min_len=20)]
ang=lambda m:np.degrees(np.arctan2(*m.bounds.mean(0)[1::-1]))
G=load("00 integration/integration.step"); C=load("camera_module/camera_module.step",109); out={}
# Erkennung ueber die Huelle: (Name, Unterkante z, Oberkante z); bei Formaenderungen hier anpassen
def take(L,name,z0,z1):
    h=[m for m in L if abs(m.bounds[0][2]-z0)<.3 and abs(m.bounds[1][2]-z1)<.3]
    assert len(h)==1,(name,len(h),[m.bounds[:,2].round(1).tolist() for m in L]); out[name]=h[0]
# Separator nur einmal (unterster, z 214); Nr. 2 und 3 setzt index.html 60/120 mm hoeher
for a in [("sepHousing",214,278),("cone",227,260.1),("deflector",230,271.9),("sepMotor",217,247.5),("funnel",181.8,274),
 ("sortHousing",0,113),("motorPlate",50,53.7),("sortMotor",31,51.5),("shaft",51.5,61.5),("chute",25.8,125),("hub",54,95.3),("boxes",0,45)]: take(G,*a)
for a in [("camHousing",109,218),("holder",133,206),("flap",139,163),("lid",183,209),("gapCover",209,213.6),("camera",178,210)]: take(C,*a)
for p in split(out.pop("funnel")):                 # Trichter und Treiberhalter kommen als ein Netz
    k="funnel" if abs(ang(p))<90 else "driverHolder"; assert k not in out,k; out[k]=p
for p in split(out.pop("boxes")):
    n=round(((ang(p)-281.5)%360)/45)%8 or 8
    assert f"box{n}" not in out,n; out[f"box{n}"]=p
assert len(out)==26,(len(out),list(out))
buf=b"";idx={}
for k,m in out.items():
    v=m.vertices; lo=v.min(0); sc=(v.max(0)-lo)/65535; q=np.round((v-lo)/sc).astype("<u2")
    t=m.faces.astype("<u2"); assert len(v)<65536
    idx[k]=dict(o=len(buf),v=len(v),f=len(t),lo=lo.round(4).tolist(),s=sc.tolist()); buf+=q.tobytes()+t.tobytes()
    print(k,len(v),len(t),m.bounds.round().tolist())
open(os.path.join(H,"model.js"),"w").write("window.MODEL="+json.dumps({"parts":idx,"data":base64.b64encode(buf).decode()})+";\n")
print(len(buf))
