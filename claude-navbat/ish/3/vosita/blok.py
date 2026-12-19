#!/usr/bin/env python3
"""Blok ichida qator almashtirish: python3 blok.py src.txt edits.py
edits.py ichida E = [(savol_bo‘lagi, eski_qator, yangi_qator), ...]"""
import sys
src=sys.argv[1]; ns={}; exec(open(sys.argv[2],encoding='utf-8').read(),ns)
bloklar=open(src,encoding='utf-8').read().split('\n## ')
for q,a,b in ns['E']:
    idx=[i for i,x in enumerate(bloklar) if q in x]
    assert len(idx)==1,(q,len(idx))
    L=bloklar[idx[0]].split('\n'); j=[k for k,x in enumerate(L) if x==a]
    assert len(j)==1,(q,a); L[j[0]]=b; bloklar[idx[0]]='\n'.join(L)
open(src,'w',encoding='utf-8').write('\n## '.join(bloklar)); print(len(ns['E']),'ta almashtirildi')
