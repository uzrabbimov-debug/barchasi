import re, json, subprocess
W='/opt/claude-navbat/ish/onatili_ms'
PDF={'r0':W+'/manba/namuna_infoedu_2026-03.pdf'}
import glob
tg=sorted(glob.glob('/opt/kunlik/onatili/tg/*.pdf'))
PDF['r2']=tg[1]; PDF['r5']=tg[4]; PDF['r8']=tg[7]
def okat(l,i): return len(l)<=i or l[max(0,i-1):i+2].strip()==''
def decol(page):
    L=page.split('\n'); mx=max((len(l) for l in L),default=0)
    if mx<60: return page
    best=None
    for i in range(int(mx*.35),int(mx*.65)):
        c=sum(1 for l in L if l.strip() and okat(l,i))
        if best is None or c>best[0]: best=(c,i)
    i=best[1]; out=[]; blk=[]
    def flush():
        if len(blk)>=4:
            out.extend(l[:i].rstrip() for l in blk); out.extend(l[i:].strip() for l in blk)
        else: out.extend(blk)
        blk.clear()
    for l in L:
        if (not l.strip()) or (okat(l,i) and len(l)>i): blk.append(l)
        elif okat(l,i): blk.append(l)
        else: flush(); out.append(l)
    flush(); return '\n'.join(out)
out=[]
for f,p in PDF.items():
    t=subprocess.run(['pdftotext','-layout',p,'-'],capture_output=True,text=True).stdout
    t='\n'.join(decol(pg) for pg in t.split('\f'))
    open(f'{W}/ochiq/{f}_dc.txt','w').write(t)
    marks=[(m.start(),int(m.group(1))) for m in re.finditer(r'(?m)^\s*(\d{1,2})\.(?=\s)',t)]
    used=set(); acc=[]
    for pos,n in marks:
        if 1<=n<=45 and n not in used and (not used or n>max(used)-8):
            used.add(n); acc.append((pos,n))
    acc.sort()
    for k,(pos,n) in enumerate(acc):
        end=acc[k+1][0] if k+1<len(acc) else len(t)
        seg=t[pos:end]
        seg=re.sub(r'Ona tili va adabiyot fanidan namunaviy test topshiriqlari','',seg)
        seg=re.sub(r'(?m)^\s*\d{1,2}\s*$','',seg)
        seg=re.sub(r'[ \t]+',' ',seg); seg=re.sub(r'\n\s*\n+','\n',seg).strip()
        seg=re.sub(r'^\d{1,2}\.\s*','',seg)
        ball=re.search(r'\[(\d,\d|\d+) ball\]',seg)
        seg=re.sub(r'\s*\[(\d,\d|\d+) ball\]','',seg)
        out.append({'manba':f,'n':n,'matn':seg[:3000],'ball':ball.group(1) if ball else ''})
    print(f,len(acc),sorted(set(range(1,46))-used))
json.dump(out,open(W+'/ochiq/savollar.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
d={(x['manba'],x['n']):x['matn'] for x in out}
for k in [('r0',13),('r0',15),('r0',33),('r2',7),('r8',20)]: print('##',k,d.get(k,'')[:300].replace('\n',' / '))
