import re, json, os, subprocess
W='/opt/claude-navbat/ish/onatili_ms'
subprocess.run(['pdftotext',W+'/manba/namuna_infoedu_2026-03.pdf',W+'/ochiq/r0.txt'])
SRC={0:'r0',2:'r2',5:'r5',8:'r8'}
out=[]
for k,f in SRC.items():
    t=open(f'{W}/ochiq/{f}.txt',encoding='utf-8',errors='ignore').read()
    t=t.replace('\f','\n')
    marks=[(m.start(),int(m.group(1))) for m in re.finditer(r'(?m)^\s*(\d{1,2})\.(?=\s)',t)]
    used=set(); acc=[]
    for pos,n in marks:
        if 1<=n<=45 and n not in used and (not used or n>max(used)-8):
            used.add(n); acc.append((pos,n))
    acc.sort()
    for i,(pos,n) in enumerate(acc):
        end=acc[i+1][0] if i+1<len(acc) else len(t)
        seg=t[pos:end]
        seg=re.sub(r'\n\s*\d{1,2}\s*\n',' \n',seg)  # sahifa raqamlari
        seg=re.sub(r'Ona tili va adabiyot fanidan namunaviy test topshiriqlari','',seg)
        seg=re.sub(r'[ \t]+',' ',seg); seg=re.sub(r'\n{2,}','\n',seg).strip()
        seg=re.sub(r'^\d{1,2}\.\s*','',seg)
        ball=re.search(r'\[(\d,\d|\d+) ball\]',seg)
        out.append({'manba':f,'n':n,'matn':seg[:3000],'ball':ball.group(1) if ball else ''})
    print(f, len(acc), sorted(set(range(1,46))-used))
json.dump(out,open(W+'/ochiq/savollar.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
import importlib
for m in ['openpyxl','reportlab','fpdf','docx']:
    print(m, importlib.util.find_spec(m) is not None)
print(subprocess.run('fc-list | grep -iE "dejavu|noto|liberation" | head -5; which libreoffice soffice wkhtmltopdf chromium chromium-browser',shell=True,capture_output=True,text=True).stdout)
