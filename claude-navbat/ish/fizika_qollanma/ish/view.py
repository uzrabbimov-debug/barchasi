from content import *
import pymupdf as f
for t in sorted(ts):
 file=Path('ish/pdf')/(title(t)+'.pdf')
 if not file.exists():continue
 d=f.open(file);print(t,len(d),[len(p.get_text()) for p in d],sum(len(p.get_image_info()) for p in d),[(p.number+1,len(re.findall(r'\b\d+\-[ABCD]\b',p.get_text()))) for p in d if 'kaliti' in p.get_text()])
 if t in (1,5,8,12,15,17,18):
  for no in {0,len(d)-1}:d[no].get_pixmap(matrix=f.Matrix(1.4,1.4)).save(f'ish/v{t}_{no}.png')
