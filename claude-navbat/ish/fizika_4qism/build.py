import pymupdf, json, re, sys
SRC="/opt/claude-navbat/manba/kitob/pdf/UZZEHN_FIZIKA_PREMIUM_QOLLANMA_YANGI.pdf"
OUT="/opt/claude-navbat/ish/fizika_4qism/natija"
import os; os.makedirs(OUT,exist_ok=True)
src=pymupdf.open(SRC)
toc=src.get_toc()
# shriftlar
fb={}
for x in src[435].get_fonts():
    if x[3] in ("Segoe UI Bold","Segoe UI Regular"):
        n,ext,typ,buf=src.extract_font(x[0]); fb[x[3]]=buf
assert len(fb)==2, fb.keys()
FB,FR=fb["Segoe UI Bold"],fb["Segoe UI Regular"]
def col(h): return tuple(((h>>s)&255)/255 for s in (16,8,0))
NAVY=col(0x2a2e7a); GREY=col(0x5b6178); DARK=col(0x1a1c3a); BLUE=col(0x1f4e8c); GOLD=col(0xd99b1f); WHITE=(1,1,1)
chap_start={int(t[1].split(".")[0]):t[2] for t in toc if t[0]==1 and t[1][0].isdigit()}
ilova=[t for t in toc if t[1].startswith("Ilova")][0][2]   # 799
LAST=src.page_count  # 803 orqa muqova
def ch_end(c): return (chap_start[c+1]-1) if c+1 in chap_start else ilova-1
QISM=[(1,"MEXANIKA","Mexanika",[1,2,3,4,5]),
      (2,"MOLEKULYAR FIZIKA","Molekulyar fizika va termodinamika",[6,7,8,9,10]),
      (3,"ELEKTR VA MAGNETIZM","Elektr va magnetizm",[11,12,13,14,15]),
      (4,"TEBRANISH, OPTIKA, ATOM","Elektromagnit tebranishlar, optika, atom va yadro",[16,17,18,19,20,21,22])]
def redact_text(page, rects):
    for r in rects: page.add_redact_annot(r, fill=None)
    page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
def put(page, x, y, txt, size, bold=True, color=NAVY, align="l"):
    fn="sb" if bold else "sr"
    page.insert_font(fontname=fn, fontbuffer=FB if bold else FR)
    f=pymupdf.Font(fontbuffer=FB if bold else FR); w=f.text_length(txt,size)
    if align=="c": x-=w/2
    if align=="r": x-=w
    page.insert_text((x,y),txt,fontname=fn,fontsize=size,color=color)
    return w
def spans(page):
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines",[]):
            for s in l["spans"]: yield s
report={}
FN={1:"Mexanika",2:"Molekulyar_fizika",3:"Elektr_va_magnetizm",4:"Tebranish_optika_atom"}
for q,UP,nom,chs in QISM:
    ranges=[(chap_start[c],ch_end(c)) for c in chs]
    pages=[p for a,b in ranges for p in range(a,b+1)]+list(range(ilova,LAST))  # ilova 799-802
    out=pymupdf.open()
    # 1) muqova
    out.insert_pdf(src,from_page=0,to_page=0)
    cv=out[0]
    kill=[]
    for s in spans(cv):
        y=s["bbox"][1]; t=s["text"]
        if (370<=y<=412) or (440<=y<=585) or ("Premium qo‘llanma · 2026" in t) or t.startswith("K I T O B"):
            kill.append(pymupdf.Rect(s["bbox"]))
    redact_text(cv,kill)
    topics=[t for t in toc if t[0]==2 and t[2]>=ranges[0][0] and t[2]<=ranges[-1][1]]
    ncont=len(pages)
    total=2+ncont+1
    # qism belgisi (yuqori o'ng)
    put(cv,540,150,f"{q}-QISM",34,True,GOLD,"r")
    put(cv,540,172,UP,11,True,WHITE,"r")
    # statistika
    plakat=sum(1 for p in pages if "PLAKAT" in src[p-1].get_text())
    for i,(v,l) in enumerate([(str(len(topics)),"MAVZU"),(str(len(chs)),"BOB"),(str(total),"BET"),(str(plakat),"PLAKAT"),(f"{q} / 4","QISM")]):
        x=[57,158,259,359,460][i]
        put(cv,x,394,v,18,True,NAVY); put(cv,x,409,l,6.6,True,GREY)
    put(cv,45,438,"S H U   Q I S M D A",7,True,BLUE)
    # boblar ro'yxati 2 ustunda
    chs_t=[t for t in toc if t[0]==1 and t[1][0].isdigit() and int(t[1].split(".")[0]) in chs]
    fB=pymupdf.Font(fontbuffer=FB)
    per=3 if len(chs_t)>6 else 2
    for i,t in enumerate(chs_t):
        colx=[54,225,397][min(i//per,2)]; y=456+(i%per)*34 if len(chs_t)<=6 else 456+(i%per)*34
        if len(chs_t)>6 and i>=6: colx=397; y=456+(i-6+ (0))*34
        title=t[1].replace("'", "‘")
        n=sum(1 for u in topics if u[1].startswith(t[1].split(".")[0]+"."))
        words=title.split(" "); l1=""; rest=""
        for j,w in enumerate(words):
            if fB.text_length((l1+" "+w).strip(),8.2)<160 and not rest: l1=(l1+" "+w).strip()
            else: rest=(rest+" "+w).strip()
        put(cv,colx,y,l1,8.2,True,NAVY)
        yy=y
        if rest: yy+=11; put(cv,colx,yy,rest,8.2,True,NAVY)
        put(cv,colx,yy+10,f"{n} ta mavzu",6.8,False,GREY)
    put(cv,77,815,f" | FIZIKA · Premium qo‘llanma · {q}-qism · 2026",7.8,False,GREY)
    # 2) mundarija
    mp=out.new_page(width=src[1].rect.width,height=src[1].rect.height)
    mp.draw_rect(pymupdf.Rect(0,0,mp.rect.width,70),color=None,fill=col(0x14184b))
    put(mp,45,32,"U Z Z E H N  ·  F I Z I K A",9,True,col(0xf3d79a))
    put(mp,45,56,f"MUNDARIJA — {q}-qism: {nom}",15,True,WHITE)
    # sahifa xaritasi
    pmap={p:i+3 for i,p in enumerate(pages)}  # 1-asos asl -> yangi
    links=[]; y=98; newtoc=[[1,"Muqova",1],[1,"Mundarija",2]]
    lines=[]
    for t in toc:
        lvl,title,pg=t
        if pg in pmap and t[1]!="Muqova" and (lvl<=2):
            lines.append((lvl,title.replace("'", "‘"),pmap[pg]))
    for t in toc:
        if t[2] in pmap: newtoc.append([t[0],t[1],pmap[t[2]]])
    newtoc.append([1,"Orqa muqova",total])
    fs=8.2; lh=12.2
    need=sum(lh+(4 if l==1 else 0) for l,_,_ in lines)
    if need>842-98-50: s=(842-98-50)/need; fs*=s; lh*=s
    f=pymupdf.Font(fontbuffer=FR)
    for lvl,title,pg in lines:
        if lvl==1: y+=4
        x=45 if lvl==1 else 60
        maxw=470-(x-45)
        tt=title
        while f.text_length(tt,fs)>maxw: tt=tt[:-2]
        if tt!=title: tt=tt[:-1]+"…"
        w=put(mp,x,y,tt,fs,lvl==1,NAVY if lvl==1 else DARK)
        put(mp,550,y,str(pg),fs,lvl==1,NAVY,"r")
        dots_x=x+w+4
        while dots_x<535: mp.insert_text((dots_x,y),".",fontsize=fs,color=GREY); dots_x+=4
        links.append((pymupdf.Rect(x,y-fs,552,y+2),pg-1))
        y+=lh
    put(mp,45,822,"Sahifa raqamini bosing — kerakli mavzu ochiladi.",7,False,GREY)
    put(mp,550,822,f"2 / {total}",7.6,False,GREY,"r")
    # 3) mazmun
    for a,b in [(p,p) for p in pages]:
        out.insert_pdf(src,from_page=a-1,to_page=b-1,links=False)
    # 4) orqa muqova
    out.insert_pdf(src,from_page=LAST-1,to_page=LAST-1)
    bk=out[-1]
    k=[pymupdf.Rect(s["bbox"]) for s in spans(bk) if "134 MAVZU" in s["text"]]
    if k:
        rb=k[0]; redact_text(bk,k)
        put(bk,(rb.x0+rb.x1)/2,rb.y1-2,f"{q}-QISM · {len(topics)} MAVZU · NAZARIYA · FORMULA · GRAFIK",8,True,WHITE,"c")
    # sahifa raqamlari
    for i in range(2,2+ncont):
        pg=out[i]; orig=pages[i-2]
        rs=[pymupdf.Rect(x["bbox"]) for x in spans(pg) if x["text"].strip()==f"{orig} / 803"]
        if rs:
            r=rs[0]; redact_text(pg,[r])
            put(pg,(r.x0+r.x1)/2,r.y1-2.2,f"{i+1} / {total}",7.6,False,GREY,"c")
        else: print("raqam topilmadi",orig)
    for r,p in links: out[1].insert_link({"kind":pymupdf.LINK_GOTO,"from":r,"page":p})
    out.set_toc(newtoc)
    out.set_metadata({"title":f"UZZEHN Fizika — Premium qo‘llanma, {q}-qism: {nom}","author":src.metadata["author"],"subject":f"{q}-qism: {nom}","keywords":src.metadata["keywords"],"creator":"UZZEHN fizika_qollanma","producer":"UZZEHN"})
    fn=f"{OUT}/UZZEHN_Fizika_Premium_{q}-qism_{FN[q]}.pdf"
    out.save(fn,garbage=4,deflate=True,deflate_fonts=True)
    report[q]={"fayl":fn,"bet":total,"mavzu":len(topics),"boblar":chs,"asl_betlar":f"{pages[0]}-{pages[-5]} + ilova {ilova}-{LAST-1}","hajm_mb":round(os.path.getsize(fn)/1e6,1)}
    print(q,report[q],flush=True)
json.dump(report,open(f"{OUT}/hisobot.json","w"),ensure_ascii=False,indent=1)
