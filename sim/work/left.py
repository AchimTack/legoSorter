import json,collections,sys
for f in sys.argv[1:]:
  for r in json.load(open(f)):
    print(f[5:8],r['tag'].ljust(16),'sim',r['sim'],'out',len(r['drops']),dict(collections.Counter(d[1] for d in r['drops'])))
