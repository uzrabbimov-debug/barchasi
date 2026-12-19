import json, collections
P="/opt/claude-navbat/ish/5/ish_mat/11/"
exec(open(P+"qism_saqlangan.py",encoding="utf-8").read())
exec(open(P+"qism_yangi.py",encoding="utf-8").read())
asl={t["asl_id"]:t for t in json.load(open(P+"asl.json",encoding="utf-8"))["testlar"]}
E={e["id"]:e for e in json.load(open(P+"xarita.json",encoding="utf-8"))["elementlar"]}
aid=lambda n:f"trd_11_011#{n:03d}"
nom=lambda b:f"{b} — {E[b]['nom']}"
T=[]
for (no,d,tur,be,kog,qaror,holat,mez,muammo,sabab,bet,takror,di,ov) in K:
    o=asl[aid(no)]
    t={"daraja":d,"tur":tur,"ms_turi":MS.get(no) if d==5 else None,"savol":o["savol"],"A":o["A"],"B":o["B"],"C":o["C"],"D":o["D"],
       "kalit":o["kalit"],"izoh":o["izoh"],"distraktor_izoh":di,"bilim_elementi":nom(be[0]),"be_idlar":be,"kognitiv":kog,
       "manba_bet":bet,"audit_holati":holat,"asl_id":aid(no)}
    t.update(ov)
    T.append(t)
assert set(A)=={x["no"] for x in N}
for x in N:
    t={k:x[k] for k in ["daraja","tur","ms_turi","savol","A","B","C","D","kalit","izoh","distraktor_izoh"]}
    t.update({"bilim_elementi":nom(x["be_idlar"][0]),"be_idlar":x["be_idlar"],"kognitiv":x["kognitiv"],"manba_bet":x["manba_bet"],
              "audit_holati":"almashtirildi","asl_id":aid(x["no"])})
    if x["rasm"]: t["rasm"]=x["rasm"]
    T.append(t)
T.sort(key=lambda t:(t["daraja"],t["asl_id"]))
for d in range(1,6):
    json.dump([t for t in T if t["daraja"]==d],open(P+f"qism_{d}.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
json.dump(T,open(P+"yakuniy_xom.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(collections.Counter(t["daraja"] for t in T), len({t["asl_id"] for t in T}))
# qamrov va istisno / qoshimcha_bank
xar=json.load(open(P+"xarita.json",encoding="utf-8"))
q=collections.Counter(b for t in T for b in t["be_idlar"])
asl_be=collections.Counter(b for a in json.load(open(P+"audit.json",encoding="utf-8")) if a["qaror"]!="ALMASHTIRISH" for b in a["be_idlar"])
bank=[]
for e in xar["elementlar"]:
    if e["testga_yaroqli"] and not q[e["id"]]:
        e["istisno"]="100 talik limit — qo‘shimcha bankka"
        bank.append({"element":e["id"],"tavsiya":"2–3-darajada tushunish yoki bog‘lash savoli"})
xar["qoshimcha_bank"]=bank
json.dump(xar,open(P+"xarita.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
yar=[e for e in xar["elementlar"] if e["testga_yaroqli"]]
print("qamralmagan:",[e["id"] for e in yar if not q[e["id"]]])
print("yakuniy qamrov:",sum(1 for e in yar if q[e["id"]]),"/",len(yar))
