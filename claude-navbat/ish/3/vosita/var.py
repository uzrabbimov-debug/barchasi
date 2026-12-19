import sys
# Blok ichida variantni almashtiradi: python3 var.py src.txt juft.txt
# juft.txt qatori: savol_bo‘lagi ||| eski_variant_qatori ||| yangi_variant_qatori
p=sys.argv[1]; bl=open(p).read().split("\n## ")
for l in open(sys.argv[2]).read().split("\n"):
    if not l.strip(): continue
    q,a,b=[x.strip() for x in l.split(" ||| ")]
    idx=[i for i,x in enumerate(bl) if q in x]
    if len(idx)!=1: print("SAVOL TOPILMADI/KO‘P:",q[:60],len(idx)); continue
    L=bl[idx[0]].split("\n"); k=[j for j,x in enumerate(L) if x.strip()==a]
    if len(k)!=1: print("VARIANT TOPILMADI:",q[:40],a); continue
    L[k[0]]=b; bl[idx[0]]="\n".join(L)
open(p,'w').write("\n## ".join(bl))
