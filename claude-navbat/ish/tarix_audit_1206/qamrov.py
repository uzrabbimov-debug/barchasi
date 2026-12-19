
import json, re, os, subprocess, collections, difflib
W="/opt/claude-navbat/ish/tarix_audit_1206"; Y="/opt/claude-navbat/manba/kitob/yangi"; K="/opt/claude-navbat/manba/kitob"
BK={"6-sinf. Qadimgi dunyo tarixi":f"{Y}/qadimgi-dunyo-tarixi-6-sinf-uz.pdf"}
for s in (7,8,9,10):
    BK[f"{s}-sinf. Jahon tarixi"]=f"{Y}/jahon-tarixi-{s}-sinf-uz.pdf"; BK[f"{s}-sinf. O'zbekiston tarixi"]=f"{Y}/ozbekiston-tarixi-{s}-sinf-uz.pdf"
BK["11-sinf. Jahon tarixi"]=f"{K}/tarix_11_jahon.txt"; BK["11-sinf. O'zbekiston tarixi"]=f"{K}/tarix_11_ozbekiston.txt"
def pages(p):
    if p.endswith(".pdf"):
        t=f"{W}/manba/"+os.path.basename(p)+".txt"
        if not os.path.exists(t): subprocess.run(["pdftotext",p,t])
        p=t
    return open(p,errors="ignore").read().split("\f")
def N(s): return re.sub(r"[^a-z0-9]+"," ",s.lower().replace("‘","").replace("’","").replace("ʻ","").replace("'","").replace("–"," ").replace("-"," ")).strip()
R=json.load(open(f"{W}/audit.json"))
J="/opt/claude-navbat/ish/tarix_tezkor/natija/tarix/json"
STOP=set(N(x) for x in "Bu Shu U Ular Biroq Lekin Ammo Ushbu Darslik Savol Topshiriq Shuningdek Natijada Keyin Mavzu Bunda Uning Unda Chunki Ayniqsa Masalan Hatto Hamda Endi Bular Har Qadimgi Yangi Eng Ikkinchi Birinchi Mustaqil Tayanch Tushunchalar Savollar Topshiriqlar Mavzuni Mustahkamlash Rasm Jadval Xarita Sizningcha Nima Qanday Nega Qachon Kim Qaysi Fikringizcha Izohlang Tushuntiring Mundarija Shunday Bunday Agar Faqat Ular Uni Ularning Bizning Siz Biz Men Mazkur Ammo".split())
def ents(t):
    yrs=re.findall(r"\b(\d{3,4})-yil",t)
    nm=[w for w in re.findall(r"\b([A-ZÖĞŞÇ][a-zA-Z‘’ʻ']{3,})",t) if N(w) not in STOP and not w.isupper()]
    cnt=collections.Counter([N(w)[:7] for w in nm]+yrs)
    return [w for w,n in cnt.most_common(25) if n>=2]
by=collections.defaultdict(list)
for r in R: by[r["bolim"]].append(r)
out={}
for sec,rows in by.items():
    if sec not in BK: continue
    P=pages(BK[sec]); NP=[N(p) for p in P]
    starts=[]
    for r in rows:
        nm=N(re.sub(r"^\d+[\-–]?\d*[\-–]?§\.?\s*","",r["nom"]))[:60]
        cand=[i for i,p in enumerate(NP) if nm and nm in p and i>4]
        if not cand:
            # fuzzy: first 3 words
            w=" ".join(nm.split()[:4]); cand=[i for i,p in enumerate(NP) if w and w in p and i>4]
        starts.append(cand[0] if cand else None)
    for i,r in enumerate(rows):
        s=starts[i]
        if s is None: out[r["kod"]]=dict(bet="topilmadi"); continue
        nxt=[x for x in starts[i+1:] if x is not None and x>s]
        e=min(nxt[0]-1 if nxt else s+8, s+15)
        txt=" ".join(P[s:e+1]); E=ents(txt)
        p=f"{J}/{r['kod']}.json"
        tt=""
        if os.path.exists(p):
            T=json.load(open(p))["testlar"]; tt=N(" ".join(" ".join(str(t.get(k,"")) for k in ("savol","A","B","C","D","izoh")) for t in T))
        tt2=" "+tt.replace(" "," ")+" "
        hit=[x for x in E if (x in tt) ]; miss=[x for x in E if x not in tt]
        out[r["kod"]]=dict(bet=f"{s+1}-{e+1}",belgi=len(txt),qamrov=round(100*len(hit)/len(E)) if E else None,qamralmagan=", ".join(miss[:10]))
json.dump(out,open(f"{W}/qamrov.json","w"),ensure_ascii=False)
q=[v for v in out.values() if v.get("qamrov") is not None]
print(len(out), "topilmadi:",sum(1 for v in out.values() if v["bet"]=="topilmadi"))
print(collections.Counter((v["qamrov"]//10)*10 for v in q))
bad=[(k,v) for k,v in out.items() if v.get("qamrov") is not None and v["qamrov"]<60]
for k,v in sorted(bad,key=lambda x:x[1]["qamrov"])[:25]: print(k,v)
print([k for k,v in out.items() if v["bet"]=="topilmadi"])
