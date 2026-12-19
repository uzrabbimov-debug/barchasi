import json,sys
# to‘g‘ri javobi yagona eng qisqa (yoki eng uzun: 2-argument "max") bo‘lgan testlarni chiqaradi
T=json.load(open(sys.argv[1]))['testlar']; fn=max if len(sys.argv)>2 else min
for i,t in enumerate(T,1):
    L={h:len(t[h]) for h in 'ABCD'}; k=t['kalit']; m=fn(L.values())
    if L[k]==m and list(L.values()).count(m)==1:
        print(i,t['daraja'],'|',t[k],'||',' / '.join(t[h] for h in 'ABCD' if h!=k))
