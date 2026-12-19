import sys,runpy
p=sys.argv[1]; E=runpy.run_path(sys.argv[2])['E']
s=open(p).read(); bl=s.split('\n## ')
for q,o,n in E:
    hits=[i for i,b in enumerate(bl) if q in b]
    if len(hits)!=1: print('BO‘LAK',len(hits),q); continue
    b=bl[hits[0]]; L=b.split('\n'); ok=0
    for j,l in enumerate(L):
        if l[:2] in('+ ','- ') and l[2:]==o: L[j]=l[:2]+n; ok=1; break
    if not ok: print('TOPILMADI',o)
    bl[hits[0]]='\n'.join(L)
open(p,'w').write('\n## '.join(bl))
