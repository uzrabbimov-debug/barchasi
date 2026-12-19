import re, json
W='/opt/claude-navbat/ish/onatili_ms'
d=json.load(open(W+'/ochiq/savollar.json'))
have={(x['manba'],x['n']) for x in d}
for f in ['r0','r2','r5','r8']:
    t=open(f'{W}/ochiq/{f}.txt',encoding='utf-8',errors='ignore').read().replace('\f','\n')
    marks=[(m.start(),int(m.group(1))) for m in re.finditer(r'(?m)^\s*(\d{1,2})\.(?=\s)',t)]
    used=set(); acc=[]
    for pos,n in marks:
        if 1<=n<=45 and n not in used and (not used or n>max(used)-8): used.add(n); acc.append((pos,n))
    acc.sort()
    for k,(pos,n) in enumerate(acc):
        if (f,n) in have: continue
        seg=t[pos:(acc[k+1][0] if k+1<len(acc) else len(t))]
        seg=re.sub(r'Ona tili va adabiyot fanidan namunaviy test topshiriqlari','',seg)
        seg=re.sub(r'[ \t]+',' ',seg); seg=re.sub(r'\n{2,}','\n',seg).strip(); seg=re.sub(r'^\d{1,2}\.\s*','',seg)
        b=re.search(r'\[(\d,\d|\d+) ball\]',seg); seg=re.sub(r'\s*\[(\d,\d|\d+) ball\]','',seg)
        d.append({'manba':f,'n':n,'matn':seg[:3000],'ball':b.group(1) if b else ''}); print('qo‘shildi',f,n,seg[:120].replace('\n',' / '))
json.dump(d,open(W+'/ochiq/savollar.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
