from content import *
import docx,pymupdf as fitz,io,sys
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH as Align
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from copy import deepcopy
font=fitz.Font(fontfile='/usr/share/fonts/truetype/liberation2/LiberationSerif-Regular.ttf') if Path('/usr/share/fonts/truetype/liberation2/LiberationSerif-Regular.ttf').exists() else fitz.Font('tiro')
pdf=fitz.open('Innova_2023.pdf')
sample=next(Path('TUZATILGAN').glob('3.34*')).read_bytes()
def para(d,keep=True,align=Align.LEFT,after=0):
 p=d.add_paragraph();p.alignment=align
 pf=p.paragraph_format;pf.keep_together=True;pf.keep_with_next=keep;pf.space_after=Pt(after)
 return p
def addtext(p,t):
 for s in re.split(r'([⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺]+|[₀₁₂₃₄₅₆₇₈₉ₖ]+|[BE]⃗)',t):
  if not s:continue
  if s[0] in '⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺':
   p.add_run(s.translate(str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺','0123456789−+'))).font.superscript=True
  elif s[0] in '₀₁₂₃₄₅₆₇₈₉ₖ':
   p.add_run(s.translate(str.maketrans('₀₁₂₃₄₅₆₇₈₉ₖ','0123456789k'))).font.subscript=True
  elif '⃗' in s:
   r=p.add_run(s[0]);r.bold=True;r.italic=True
  else:p.add_run(s)
def make(t):
 d=docx.Document(io.BytesIO(sample));b=d._element.body;table=d.tables[0]
 for x in list(b):
  if x.tag!=qn('w:sectPr'):b.remove(x)
 for rid,rel in list(d.part.rels.items()):
  if rel.reltype==RT.IMAGE:d.part.drop_rel(rid)
 d.core_properties.title=title(t);d.core_properties.author='';d.core_properties.last_modified_by=''
 p=para(d,True,Align.CENTER,4);p.add_run(title(t) if t<=16 else topics[t].upper()).bold=True
 answers=[]
 for i,k in enumerate(ts[t],1):
  stem,opts,a=prepare(k);answers.append(a)
  p=para(d,True,Align.JUSTIFY);p.add_run(str(i)+'. ').bold=True;addtext(p,stem)
  if k in pics:
   page,box=pics[k];r=fitz.Rect(box)
   pix=pdf[page-1].get_pixmap(clip=r,dpi=480,alpha=False)
   w=min(208,1.42*r.width,128*r.width/r.height) * ({1:0.87,4:0.88,5:0.90,9:0.83}.get(t,1))
   p=para(d,True,Align.CENTER,2);p.paragraph_format.space_before=Pt(2)
   sh=p.add_run().add_picture(io.BytesIO(pix.tobytes('png')),width=Pt(w));sh._inline.docPr.set('descr',f'{i}-savol chizmasi. Innova {page}-bet, {k.replace(".","/")}.')
  widths=[font.text_length(c+') '+v,fontsize=12) for c,v in zip('ABCD',opts)]
  n=4 if max(widths)<58 else 2 if max(widths)<120 else 1
  for j in range(0,4,n):
   last=j+n==4
   p=para(d,not last,Align.LEFT,(2 if t in (1,4,5,9,10) else 5) if last else 0)
   for h in range(1,n):p.paragraph_format.tab_stops.add_tab_stop(Pt(258*h/n))
   for h in range(j,j+n):
    if h>j:p.add_run().add_tab()
    p.add_run('ABCD'[h]+') ');addtext(p,opts[h])
 p=para(d,True,Align.CENTER);p.paragraph_format.space_before=Pt(6);p.add_run('Javoblar kaliti').bold=True
 while len(table.rows)>len(answers)//5:table._tbl.remove(table.rows[-1]._tr)
 b.insert(len(b)-1,table._tbl)
 table.autofit=False
 for col in table.columns:col.width=Pt(50)
 for i,c in enumerate(table._cells):
  c.width=Pt(50);p=c.paragraphs[0];p.text=f'{i+1}-{answers[i]}';p.paragraph_format.keep_with_next=i<len(answers)-1
 path=Path('ish/doc')/(title(t)+'.docx')
 d.save(path)
 print(t,len(d.inline_shapes),path.stat().st_size,flush=True)
if __name__=='__main__':
 for t in (map(int,sys.argv[1:]) if len(sys.argv)>1 else range(1,19)):make(t)
