import json,sys
v1=dict(name="bench v1, 8 slots",R=70,T=5,CX=28,CZ=62,ridges=[],pockets=[[26,8.8,1]]*8,spots=[[-22,-20],[-22,20]])
mus=[float(a) for a in sys.argv[2].split(',')]; seeds=range(int(sys.argv[3])); sec=float(sys.argv[4]); wall=float(sys.argv[5]); save=len(sys.argv)>6
json.dump([dict(tag=f"bench mu {mu} e {e}",seconds=sec,wall=wall,grams=30,extra=0,seed=s,disc=v1,noCamera=True,meshes=dict(feeder="meshes/bench/feeder.json"),
  phys=dict(mu=mu,e=e,exitZ=-34),control=dict(freeRpm=.9,catchAfter=1e9,standstill=4.2),**({'save':f'bench_mu{mu}'} if save else {})) for s in seeds for mu in mus for e in (.5,)],open(sys.argv[1],'w'))
