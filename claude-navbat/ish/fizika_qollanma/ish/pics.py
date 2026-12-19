import pymupdf as f, json,math
db=json.load(open('ish/db.json'))
pdf=f.open('Innova_2023.pdf')
def pos(p,x,y):return (p*2+(x>298))*900+y
groups={}
for i in range(304,345):
 for s in pdf[i].get_image_info():
  r=f.Rect(s['bbox'])
  if r.width<39 or r.height<26:continue
  mid=pos(i+1,r.x0,r.y0+3)
  ids=[k for k,q in db.items() if pos(q['p'],*q['lines'][0][1][:2])<mid]
  if not ids:continue
  k=ids[-1]
  if k not in groups: groups[k]=[i+1,r]
  elif i+1==groups[k][0]:groups[k][1]|=r
for k in list(groups):
 if k=='127.16':groups[k][1].y1=579
 if k=='127.5':continue
 if groups[k][1].height>180: print('BIG',k,groups[k])
print(list(groups))
json.dump({k:[p,list(r)] for k,(p,r) in groups.items()},open('ish/pics.json','w'))
for j in range(0,len(groups),24):
 d=f.open();page=d.new_page(width=800,height=6*146)
 for n,(k,(p,r)) in enumerate(list(groups.items())[j:j+24]):
  x=n%4*200;y=n//4*146
  page.insert_text((x+4,y+12),k)
  page.show_pdf_page(f.Rect(x+2,y+14,x+198,y+144),pdf,p-1,clip=r)
 page.get_pixmap(matrix=f.Matrix(1.35,1.35)).save('ish/g%d.png'%(j//24))
