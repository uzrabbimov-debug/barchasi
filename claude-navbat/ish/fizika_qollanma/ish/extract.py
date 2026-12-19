import pymupdf as f,unicodedata as u,re,json,glob
pdf=f.open('Innova_2023.pdf')
def norm(t):return ''.join(u.normalize("NFKC",c) if ord(c)>0xffff else c for c in t).replace('∙','·').replace('⃗⃗','⃗')
lines=[]
for i in range(304,345):
 for b in pdf[i].get_text('dict',flags=0)['blocks']:
  for l in b['lines']:
   if l['bbox'][1]<28:continue
   line=''
   for s in l['spans']:
    t=norm(s['text'])
    if s['size']<8.5:
     if s['flags']&1: t=t.translate(str.maketrans('0123456789−–-Oоo+','⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁻⁻°°°⁺'))
     else: t=t.translate(str.maketrans('0123456789','₀₁₂₃₄₅₆₇₈₉'))
    line+=t
   if line.strip():lines.append((i+1,tuple(round(x,1) for x in l['bbox']),line.strip()))
db={};sect=0;curr=None;keys={}
for p,b,t in lines:
 if re.match(r'^1[234]\d\. ',t):
  sect=int(t[:3]);curr=None;continue
 if sect<123 or sect>140:continue
 if m:=re.fullmatch(r'(\d+)([abcdeABCDE])',t):
  keys[f"{sect}.{m[1]}"]=m[2].upper();curr=None;continue
 if m:=re.match(r'^(\d{1,2})\*?\.\s*(?!\d)',t):
  curr=f"{sect}.{m[1]}"
  if curr in db:print("dup",curr,t)
  db[curr]={'p':p,'lines':[]};t=t[m.end():]
 if curr:db[curr]['lines'].append((p,b,t))
for sect in range(123,141):
 ids=[k for k in db if k.startswith(str(sect)+'.')]
 with open('ish/'+str(sect),'w') as out:
  for k in ids:
   q=db[k]; q['key']=keys.get(k,'?');t=' '.join((' '.join(x[2] for x in q['lines'])).split())
   q['parts']=[x.strip().rstrip('.') for x in re.split(r"(?<![(])[A-E]\)",t)]
   print(k.split('.')[1], '|'.join(q['parts']),file=out)
 print(sect,len(ids),len([x for x in keys if x.startswith(str(sect)+'.')]),[k for k in ids if k not in keys or len(db[k]['parts']) not in [5,6]])
json.dump(db,open('ish/db.json','w'),ensure_ascii=False)
for file in sorted(glob.glob('ish/bob/*pdf')):
 d=f.open(file);print(file,[(len(p.get_text()),len(p.get_images())) for p in d])
 for i,p in enumerate(d): 
  if len(p.get_text())>40:p.get_pixmap(matrix=f.Matrix(1.48,1.48)).save('ish/'+file.split('/')[-1][:3]+'_'+str(i)+'.png')
