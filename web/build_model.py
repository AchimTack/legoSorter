# Wandelt cad/integration/integration.step in web/model.js um (Dreiecksnetze fuer index.html).
# pip install cascadio trimesh numpy scipy networkx ; python web/build_model.py
import cascadio,trimesh,numpy as np,base64,json,os,tempfile
H=os.path.dirname(os.path.abspath(__file__))
glb=os.path.join(tempfile.mkdtemp(),"m.glb")
cascadio.step_to_glb(os.path.join(H,"../cad/integration/integration.step"),glb,tol_linear=0.15,tol_angular=0.4)
s=trimesh.load(glb,process=False); M={}
for n in s.graph.nodes_geometry:
    T,g=s.graph[n]; m=s.geometry[g].copy(); m.apply_transform(T); m.apply_scale(1000); M[g]=m
# Feeder nur einmal (unterster, z 214); Nr. 2 und 3 setzt index.html 60/120 mm hoeher
names=dict(SOLID_4="sepHousing",SOLID_3="cone",SOLID_2="deflector",SOLID_1="sepMotor",SOLID="funnel",
 SOLID_5="camHousing",SOLID_6="holder",SOLID_7="flap",SOLID_8="lid",SOLID_14="sortHousing",SOLID_13="motorPlate",
 SOLID_12="sortMotor",SOLID_11="shaft",SOLID_10="chute",SOLID_9="hub")
out={v:M[k] for k,v in names.items()}
b=M["COMPOUND"]; mm=b.copy(); mm.merge_vertices(merge_norm=True,merge_tex=True)
for c in trimesh.graph.connected_components(mm.face_adjacency,nodes=np.arange(len(mm.faces)),min_len=20):
    p=b.submesh([c],append=True,repair=False); ce=p.bounds.mean(0); a=np.degrees(np.arctan2(ce[1],ce[0]))
    n=round(((a-281.5)%360)/45)%8 or 8
    assert f"box{n}" not in out,n; out[f"box{n}"]=p
assert len(out)==23,list(out)
f=out["flap"]; w={}
for nn,ar in zip(f.face_normals,f.area_faces):
    if abs(nn[2])<.01: k=round(np.degrees(np.arctan2(nn[1],nn[0]))%180,1); w[k]=w.get(k,0)+ar
print("flap wall normals",sorted(w.items(),key=lambda t:-t[1])[:3])
buf=b"";idx={}
for k,m in out.items():
    v=m.vertices; lo=v.min(0); sc=(v.max(0)-lo)/65535; q=np.round((v-lo)/sc).astype("<u2")
    t=m.faces.astype("<u2"); assert len(v)<65536
    idx[k]=dict(o=len(buf),v=len(v),f=len(t),lo=lo.round(4).tolist(),s=sc.tolist()); buf+=q.tobytes()+t.tobytes()
    print(k,len(v),len(t),m.bounds.round().tolist())
open(os.path.join(H,"model.js"),"w").write("window.MODEL="+json.dumps({"parts":idx,"data":base64.b64encode(buf).decode()})+";\n")
print(len(buf))
