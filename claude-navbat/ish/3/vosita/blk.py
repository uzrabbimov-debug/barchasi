import sys
p=sys.argv[1]; ns={}; exec(open(sys.argv[2],encoding='utf-8').read(),ns)
B=open(p,encoding='utf-8').read().rstrip('\n').split('\n## ')
for q,new in ns['R']:
    idx=[i for i,x in enumerate(B) if q in x]; assert len(idx)==1,(q,len(idx))
    if new is None: B.pop(idx[0])
    else: B[idx[0]]=new.strip('\n').removeprefix('## ')
for new in ns.get('A',[]): B.append(new.strip('\n').removeprefix('## '))
open(p,'w',encoding='utf-8').write('\n## '.join(B)+'\n'); print('ok')
