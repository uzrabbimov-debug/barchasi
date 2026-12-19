import json,collections
db=json.load(open('ish/db.json')); ts=collections.defaultdict(list)
seen=set()
for l in open('ish/choose'):
 if not l.strip():continue
 t,s,*vals=l.split()
 for v in vals:
  k=s+'.'+v[:-1];ans=v[-1];q=db[k];ts[int(t)].append(k)
  if k in seen:print('duplicate',k)
  seen.add(k)
  q["ans"]=ans
if __name__=='__main__':print({t:len(v) for t,v in ts.items()})
