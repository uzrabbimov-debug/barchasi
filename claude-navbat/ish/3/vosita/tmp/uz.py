import sys
s=open(sys.argv[1]).read(); mode=sys.argv[2] if len(sys.argv)>2 else 'max'
for b in s.split('\n## ')[1:]:
    L=b.split('\n'); S=[x for x in L if x.startswith('S:')][0]
    to=[x[2:] for x in L if x.startswith('+')][0]; xs=[x[2:] for x in L if x.startswith('- ')]
    c=len(to)>max(map(len,xs)) if mode=='max' else len(to)<min(map(len,xs))
    if c: print('#',S[3:55],'|',len(to),[len(x) for x in xs]); print('  +',to); [print('  -',x) for x in xs]
