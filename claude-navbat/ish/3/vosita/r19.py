import sys
p=sys.argv[1]
s=open(p).read()
R=[l.split(" ||| ") for l in open(sys.argv[2]).read().strip().split("\n")]
for a,b in R:
    if s.count(a)!=1: print("TOPILMADI/KO‘P:",a); continue
    s=s.replace(a,b)
open(p,'w').write(s)
