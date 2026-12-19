import sys
B="/opt/claude-navbat/manba/kitob/fizika_premium_qollanma.txt"
p=open(B,encoding="utf-8").read().split("\f")
if sys.argv[1]=="bosh":
    import re
    for i,s in enumerate(p,1):
        for l in s.splitlines()[:12]:
            m=re.match(r"\s+(\d+\.\d+)\s{3,}(\S.*)",l)
            if m: print(i,m.group(1),m.group(2)[:90]); break
else:
    a,b=map(int,sys.argv[1:3])
    for i in range(a,b+1):
        print(f"=== BET {i} ===")
        print("\n".join(" ".join(l.split()) for l in p[i-1].splitlines() if l.strip()))
