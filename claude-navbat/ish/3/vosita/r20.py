import sys
# r19 kabi, lekin «\n» yozuvi qator ko‘chishini bildiradi; bo‘sh qatorlar o‘tkazib yuboriladi
p=sys.argv[1]; s=open(p).read()
for l in open(sys.argv[2]).read().split("\n"):
    if not l.strip(): continue
    a,b=[x.replace("\\n","\n") for x in l.split(" ||| ")]
    if s.count(a)!=1: print("TOPILMADI/KO‘P:",a[:70]); continue
    s=s.replace(a,b)
open(p,'w').write(s)
