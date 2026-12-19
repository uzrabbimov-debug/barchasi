import json,sys
for f in sys.argv[1:]:
    T=json.load(open(f))["testlar"]
    def yagona(t,fn):
        L=[len(t[h]) for h in "ABCD"]; k=len(t[t["kalit"]])
        return k==fn(L) and L.count(k)==1
    n=sum(yagona(t,max) for t in T); m=sum(yagona(t,min) for t in T)
    print(f.split('/')[-1], f"to‘g‘ri javob eng uzun: {n}/{len(T)}, eng qisqa: {m}/{len(T)}")
