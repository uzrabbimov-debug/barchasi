from content import *
from pathlib import Path
import docx,pymupdf as f,sys,zipfile,hashlib
from docx.oxml.ns import qn
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path('ish/doc')
def bodytext(p):
 s=''
 for r in p.runs:
  v=r.text
  if r.font.superscript:v=v.translate(str.maketrans('0123456789−+','⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺'))
  if r.font.subscript:v=v.translate(str.maketrans('0123456789k','₀₁₂₃₄₅₆₇₈₉ₖ'))
  s+=v
 return s
assert len(set(sum(ts.values(),[])))==520
assert set(ts)==set(range(1,19))
assert len(list(base.glob('*.docx')))==18
total=0;di=[];tc=0;pages=0
for t in sorted(ts):
 file=base/(title(t)+'.docx')
 assert zipfile.ZipFile(file).testzip()==None
 d=docx.Document(file);n=30 if t<=16 else 20
 assert len(ts[t])==n
 assert d.paragraphs[-1].text=='Javoblar kaliti'
 assert d.paragraphs[0].text==(title(t) if t<=16 else topics[t].upper())
 assert len(d.tables)==1
 keys=[c.text for c in d.tables[0]._cells]
 assert len(keys)==n
 group=[]
 for p in d.paragraphs[1:-1]:
  text=bodytext(p)
  if re.match(r'^\d+\. ',text):
   group.append([text,[],0])
  elif p._p.xpath('.//w:drawing'):
   assert not group[-1][1]
   group[-1][2]+=1
  else:
   group[-1][1].extend(text.split('\t'))
 assert len(group)==n,(file,len(group))
 for i,(stem,opts,count) in enumerate(group,1):
  k=ts[t][i-1];ss,oo,aa=prepare(k)
  assert stem==(str(i)+'. '+ss.replace('⃗','')),(k,stem,ss)
  assert len(opts)==4 and opts==[c+') '+x.replace('⃗','') for c,x in zip('ABCD',oo)],(k,opts,oo)
  assert len(set(x[3:] for x in opts))==4
  assert keys[i-1]==f'{i}-{aa}',(k,keys[i-1],aa)
  assert aa in 'ABCD'
  assert count==int(k in pics)
  assert not re.search(r"[og][’']",stem+' '.join(opts))
  assert db[k]['key'] in 'ABCDE'
  if db[k]['ans']!=db[k]['key']:assert k in {'136.30','136.32','137.10','138.10','138.19','138.43','140.5'}
  total+=count;tc+=1
 for sh in d.inline_shapes:
  rid=sh._inline.xpath('.//a:blip')[0].get(qn('r:embed'))
  im=d.part.related_parts[rid].image
  dpi=min(im.px_width/sh.width.inches,im.px_height/sh.height.inches)
  assert dpi>=300 and im.horz_dpi>=300
  di.append(dpi)
 pdf=f.open('ish/pdf/'+title(t)+'.pdf');pages+=len(pdf)
 assert sum(len(p.get_image_info()) for p in pdf)==len(d.inline_shapes)
 txt='\n'.join(p.get_text() for p in pdf)
 assert '�' not in txt
 assert len(re.findall(r'\b\d+-[ABCD]\b',txt))==n
 assert all(x in txt for x in keys)
 assert len([p for p in pdf if 'Javoblar kaliti' in p.get_text() and all(x in p.get_text() for x in keys)])==1
 print(t,n,len(d.inline_shapes),len(pdf),'OK')
print('Jami',tc,total,min(di),pages)
assert tc==520 and total==len(di)==66
bob=Path('natija/KALIT_bob_testlar.md').read_text()
rows=[l.strip(chr(96)).split() for l in bob.splitlines() if l.startswith(chr(96))]
assert len(rows)==14 and sum(map(len,rows))==285
for j,row in enumerate(rows):
 assert len(row)==(25 if j==1 else 20)
 for i,a in enumerate(row,1):
  assert re.fullmatch(str(i)+'-[A-D?]',a)
assert sum(x.endswith('?') for row in rows for x in row)==1
for line in Path('ish/before').read_text().splitlines():
 sha,path=line.split('  ',1);assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==sha and Path(path).name in bob
print('Boblar va asl fayllar OK')
