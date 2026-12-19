
import json, glob, os, re, sqlite3, collections
OUT="/opt/claude-navbat/ish/tarix_audit_1206"; os.makedirs(OUT,exist_ok=True)
DB="file:/var/lib/docker/volumes/uzzehn-manager_uzzehn_snapshot/_data/current.db?mode=ro"
con=sqlite3.connect(DB,uri=True); c=con.cursor()
topics=c.execute("select id,code,name_uz_lat,section,\"order\" from topics where subject_id=5 order by section_no,\"order\",id").fetchall()
bot={}
for tid,code,name,sec,o in topics:
    rows=c.execute("select coalesce(review_status,''),is_published,difficulty_level_5 from tests where topic_id=?",(tid,)).fetchall()
    st=collections.Counter(r[0] for r in rows); pub=sum(r[1] for r in rows)
    uk=collections.Counter(r[2] for r in rows if r[0]=='ustoz_kutmoqda')
    pubd=collections.Counter(r[2] for r in rows if r[1]==1)
    bot[code]=dict(id=tid,nom=name,bolim=sec,jami=len(rows),nashr=pub,ustoz=st.get('ustoz_kutmoqda',0),yashirin=st.get('audit_yashirildi',0),uk=dict(uk),pubd={str(k):v for k,v in pubd.items()})
dars={}
for f in glob.glob("/opt/claude-navbat/manba/tarix_uzzehn/darslik/*.json"):
    for m in json.load(open(f)): dars[m["kod"]]=m
J="/opt/claude-navbat/ish/tarix_tezkor/natija/tarix/json"
def norm(s): return re.sub(r"[^a-zа-яё0-9ʻʼ‘’']+"," ",(s or "").lower()).strip()
STOP=set("Bu Shu U Ular Biroq Lekin Ammo Ushbu Darslik Savol Topshiriq Shuningdek Natijada Keyin Mavzu Bunda Uning Unda Chunki Ayniqsa Masalan Hatto Hamda Endi Bular Har Qadimgi Yangi Eng Ikkinchi Birinchi Mustaqil Tayanch Tushunchalar Savollar Topshiriqlar Mavzuni Mustahkamlash Rasm Jadval Xarita".split())
def ents(t):
    yrs=re.findall(r"\b(\d{3,4})-yil",t)
    nm=[w for w in re.findall(r"\b([A-ZÖĞŞÇOʻ][a-zʻ‘’']{3,})",t) if w not in STOP]
    cnt=collections.Counter(nm+yrs)
    return [w for w,n in cnt.most_common(30) if n>=2]
res=[]
for tid,code,name,sec,o in topics:
    b=bot[code]; r=dict(kod=code,nom=name,bolim=sec,bot_jami=b["jami"],bot_nashr=b["nashr"],bot_ustoz=b["ustoz"],bot_yashirin=b["yashirin"])
    for L in range(1,6): r[f"bot_d{L}"]=b["uk"].get(L,0)
    p=f"{J}/{code}.json"; issues=[]
    if os.path.exists(p):
        d=json.load(open(p)); T=d.get("testlar",[])
        cnt=collections.Counter(t.get("daraja") for t in T)
        for L in range(1,6): r[f"f_d{L}"]=cnt.get(L,0)
        r["f_jami"]=len(T)
        seen=collections.Counter(norm(t.get("savol")) for t in T); r["takror"]=sum(v-1 for v in seen.values() if v>1)
        bad=0; nobet=0
        for t in T:
            ops=[t.get(k) for k in "ABCD"]
            if t.get("kalit") not in list("ABCD") or not all(ops) or len(set(map(norm,ops)))<4 or not t.get("savol"): bad+=1
            if not t.get("manba_bet"): nobet+=1
        r["nosoz"]=bad; r["betsiz"]=nobet
        kalit=collections.Counter(t.get("kalit") for t in T); r["kalit_taqsimot"]=" ".join(f"{k}{kalit.get(k,0)}" for k in "ABCD")
        txt=" ".join(" ".join(str(t.get(k,"")) for k in ("savol","A","B","C","D","izoh")) for t in T).lower()
    else:
        for L in range(1,6): r[f"f_d{L}"]=0
        r.update(f_jami=0,takror=0,nosoz=0,betsiz=0,kalit_taqsimot=""); txt=""
    m=dars.get(code)
    if m:
        mt=m.get("matn","") or ""; r["darslik_belgi"]=len(mt); r["bet"]=f'{m.get("bet")}-{m.get("oxiri")}'
        E=ents(mt); hit=[e for e in E if e.lower() in txt]; miss=[e for e in E if e.lower() not in txt]
        r["qamrov_%"]=round(100*len(hit)/len(E)) if E else None; r["qamralmagan"]=", ".join(miss[:12])
    else:
        r["darslik_belgi"]=0; r["bet"]=""; r["qamrov_%"]=None; r["qamralmagan"]=""
    # holat
    if r["f_jami"]==0 and r["bot_ustoz"]==0:
        h="TEST YO‘Q (yangi darslik)"
    else:
        lv=[r[f"f_d{L}"] for L in range(1,6)]
        if min(lv)==0: issues.append("daraja yetishmaydi")
        elif min(lv)<20: issues.append("savol kam (<20/daraja)")
        if r["takror"]: issues.append(f"takror {r['takror']}")
        if r["nosoz"]: issues.append(f"nosoz {r['nosoz']}")
        if r["qamrov_%"] is not None and r["qamrov_%"]<60: issues.append("qamrov past")
        if r["darslik_belgi"] and r["darslik_belgi"]<3000: issues.append("darslik matni zaif (OCR)")
        if r["f_jami"]!=r["bot_ustoz"]: issues.append(f"fayl≠bot ({r['f_jami']}/{r['bot_ustoz']})")
        h="; ".join(issues) if issues else "OK"
    r["holat"]=h; res.append(r)
json.dump(res,open(f"{OUT}/audit.json","w"),ensure_ascii=False,indent=0)
print(len(res)); C=collections.Counter(x["holat"].split(";")[0] for x in res); print(C.most_common(30))
