import csv,collections
rows=csv.DictReader(l.replace('\0','') for l in open('work/real_parts.csv',encoding='utf8',errors='replace',newline=''))
A=[r for r in rows if r['run'] and r['run'].isdigit()]
R=[r for r in A if int(r['run'])/1e9>1797807600]
c=collections.Counter(r['id'] for r in R if r['why']!='several parts at once'); print(len(A),len(R),sum(c.values()))
K=[("pin 2L","2780 3673",.17,"0x2b2b2e","[cyl(2.4, 16), cyl(2.85, 1.8)]"),
("pin 3/4","32002",.13,"0x8a8d8f","[cyl(2.4, 12), cyl(2.85, 1.8, [2, 0, 0])]"),
("pin 3L","6558 32556",.27,"0x1f5fbf","[cyl(2.4, 24), cyl(2.85, 1.8, [-4, 0, 0])]"),
("pin 3L stop","32054",.35,"0xc4281b","[cyl(2.4, 16, [-4, 0, 0]), cyl(2.85, 1.8, [-4, 0, 0]), cyl(3.7, 8, [8, 0, 0])]"),
("pin + hole","15100",.33,"0x3b3d3f","[cyl(2.4, 8, [-6, 0, 0]), cyl(2.85, 1.8, [-2.9, 0, 0]), cyl(3.7, 8, [2, 0, 0], Y)]"),
("axle pin","43093 3749",.18,"0x2f7fd0","[cyl(2.4, 8, [-4, 0, 0]), cyl(2.85, 1.8), axle(8, [4, 0, 0])]"),
("axle pin 3L","11214 18651",.28,"0x2f7fd0","[cyl(2.4, 16, [-4, 0, 0]), cyl(2.85, 1.8, [4, 0, 0]), axle(8, [8, 0, 0])]"),
("axle 2L","32062",.23,"0xc4281b","[axle(16)]"),("axle 3L","4519",.35,"0x9ba19d","[axle(24)]"),
("bush","3713 49283",.20,"0xa3a2a4","[cyl(3.7, 2.2, [-2.9, 0, 0]), cyl(3.0, 8), cyl(3.7, 2.2, [2.9, 0, 0])]"),
("half bush","4265c",.10,"0xf2cd37","[cyl(3.7, 4)]"),
("connector 2L","6538c",.45,"0x6c6e68","[cyl(3.7, 16)]"),
("angle #1","32013",.40,"0x6c6e68","[cyl(3.7, 8, [-4, 0, 0], Y), cyl(3.7, 9, [3.5, 0, 0])]"),
("angle 3L","32016 32034",.60,"0x3b3d3f","[cyl(3.7, 16, [-4, 0, 0]), cyl(3.7, 8, [4, 0, 0], Y), cyl(3.7, 6, [7, 0, 0])]"),
("cross 3L","32184 42003",.75,"0x9ba19d","[cyl(3.7, 7.8, [-8, 0, 0], Y), cyl(3.7, 7.8, [0, 0, 0], Z), cyl(3.7, 7.8, [8, 0, 0], Y), box(16, 5, 5)]"),
("thin beam 2","41677",.16,"0x237841","[box(8, 7.4, 3.9), cyl(3.7, 3.9, [-4, 0, 0], Z), cyl(3.7, 3.9, [4, 0, 0], Z)]"),
("thin beam 3","6632",.24,"0x237841","[box(16, 7.4, 3.9), cyl(3.7, 3.9, [-8, 0, 0], Z), cyl(3.7, 3.9, [8, 0, 0], Z)]"),
("gear 12","32270 6589",.40,"0xd9bb7b","[cyl(6.6, 4.5, [0, 0, 0], Z), cyl(4, 7.6, [0, 0, 0], Z)]"),
("gear 16","94925",.70,"0x6c6e68","[cyl(8.6, 4.2, [0, 0, 0], Z), cyl(4, 7.8, [0, 0, 0], Z)]"),
("beam 3","32523",.48,"0x237841","[box(16, 7.4, 7.8), cyl(3.9, 7.4, [-8, 0, 0], Y), cyl(3.9, 7.4, [8, 0, 0], Y)]")]
L=[]; used=set()
for n,ids,m,col,sh in K:
    w=max(1,sum(c[i] for i in ids.split())); used|=set(ids.split()); L.append(f'  "{n}":'.ljust(18)+f'[{w}, {m}, {col}, {sh}],   // {ids}')
print('left out:',[(k,v) for k,v in c.most_common() if k not in used])
s=open('parts.mjs').read(); h='export const PARTS = {\n'; a=s.index(h)+len(h); b=s.index('};\nexport function rngOf')
s=s[:a]+'\n'.join(L)+'\n'+s[b:]
s=s.replace("// Only parts that pass","// Shares: how often the machine sorted each LEGO number on 2026-12-21 (logs/parts.csv on the Pi); only Technic parts, no plates or bricks. Shapes are simplified.\n// Only parts that pass")
open('parts.mjs','w').write(s)
t=open('work/mk_thick.mjs').read(); i=t.index('const T = ['); j=t.index('], kinds',i)
open('work/mk_thick.mjs','w').write(t[:i]+'const T = ["bush", "connector 2L", "angle 3L", "cross 3L", "pin 3L stop", "gear 12", "beam 3", "angle #1"'+t[j:])
