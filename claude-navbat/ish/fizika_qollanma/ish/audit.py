from check import *
import re
pics=json.load(open('ish/pics.json'))
for t in sorted(ts):
 print(t, [k for k in ts[t] if k in pics])
 for k in ts[t]:
  p=db[k]['parts'];q=p[0]
  if k not in pics and re.search(r'rasm|chizma|shaklda|ko‘rsatilganidek|grafik',q,re.I) or any(len(x)>340 for x in p) or len(set(p[:5]))<5 or any(not x for x in p) or re.search(r'\b[lI][,·\)]|[’\x27]\w|\b[₀₁₂₃₄₅₆₇₈₉]|[а-яА-Я]|\d+O\b|\d+\.[0-9]|[\u200b-\u200f]|\. [A-E] ', ' '.join(p)): print(k,('|'.join(p))[:220])
