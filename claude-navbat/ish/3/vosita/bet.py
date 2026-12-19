import sys,re
# foydalanish: bet.py [-k tarix_07_ozbekiston] 12 13  -> betlarni chiqaradi
#              bet.py [-k kitob] -g so'z           -> so'z uchragan gaplar bet bilan
a=sys.argv[1:]
kitob='tarix_06_qadimgi_dunyo'
if a and a[0]=='-k':
    kitob=a[1]; a=a[2:]
t=open(f'/opt/claude-navbat/manba/kitob/{kitob}.txt',encoding='utf-8').read().split('\f')
if a[0]=='-g':
    w=a[1]
    for i,p in enumerate(t):
        s=re.sub(r'\s+',' ',p)
        for m in re.finditer(r'[^.!?]*'+w+r'[^.!?]*[.!?]?',s,re.I):
            print(i+1,'|',m.group(0).strip()[:300])
else:
    for n in a:
        print('=====',n); print(t[int(n)-1])
