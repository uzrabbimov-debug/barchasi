import json, collections, re
P="/opt/claude-navbat/ish/5/ish_mat/13/"
exec(open(P+"qism_saqlangan.py",encoding="utf-8").read())
exec(open(P+"qism_yangi.py",encoding="utf-8").read())
asl={t["asl_id"]:t for t in json.load(open(P+"asl.json",encoding="utf-8"))["testlar"]}
xar=json.load(open(P+"xarita.json",encoding="utf-8"))
E={e["id"]:e for e in xar["elementlar"]}
aid=lambda no:f"trd_11_013#{no:03d}"
nom=lambda b:f"{b} — {E[b]['nom']}"
def bet(be):
    s=[]
    for b in be:
        p=[int(x) for x in re.split("[–-]",E[b]["bet"])]; s+=p
    lo,hi=min(s),max(s)
    return str(lo) if lo==hi else f"{lo}–{hi}"
T=[];AU=[]
for q in K:
    o=asl[aid(q["no"])]
    t={"daraja":q["d"],"tur":q["tur"],"ms_turi":None,"savol":o["savol"],"A":o["A"],"B":o["B"],"C":o["C"],"D":o["D"],"kalit":o["kalit"],
       "izoh":o["izoh"],"distraktor_izoh":q["di"],"bilim_elementi":nom(q["be"][0]),"be_idlar":q["be"],"kognitiv":q["kog"],
       "manba_bet":bet(q["be"]),"audit_holati":q["holat"],"asl_id":aid(q["no"])}
    if o.get("rasm"): t["rasm"]=o["rasm"]
    t.update(q["ov"]); T.append(t)
    AU.append({"asl_id":aid(q["no"]),"eski_daraja":o["daraja"],"haqiqiy_daraja":q["hd"],"bilim_elementi":nom(q["be"][0]),"be_idlar":q["be"],
       "kognitiv_haqiqiy":q["kog"],"buzilgan_mezonlar":q["mez"],"muammo":q["muammo"],"fakt_xato":q["fx"],"takror_bilan":q["takror"],
       "qaror":q["qaror"],"sabab":q["sabab"],"manba":bet(q["be"])+"-bet (asl manba_bet: "+str(o.get("manba_bet"))+")","yakuniy_holat":q["holat"]})
for q in N:
    t={k_:q[k_] for k_ in ["daraja","tur","ms_turi","savol","A","B","C","D","kalit","izoh","distraktor_izoh"]}
    t.update({"bilim_elementi":nom(q["be_idlar"][0]),"be_idlar":q["be_idlar"],"kognitiv":q["kognitiv"],"manba_bet":bet(q["be_idlar"]),
              "audit_holati":"almashtirildi","asl_id":aid(q["no"])})
    if q["rasm"]: t["rasm"]=q["rasm"]
    T.append(t)
for x in A:
    o=asl[aid(x["no"])]
    AU.append({"asl_id":aid(x["no"]),"eski_daraja":x["eski"],"haqiqiy_daraja":x["hd"],"bilim_elementi":nom(x["be"][0]),"be_idlar":x["be"],
       "kognitiv_haqiqiy":x["kog"],"buzilgan_mezonlar":x["mez"],"muammo":x["muammo"],"fakt_xato":x["fx"],"takror_bilan":x["takror"],
       "qaror":"ALMASHTIRISH","sabab":x["sabab"],"manba":bet(x["be"])+"-bet (asl manba_bet: "+str(o.get("manba_bet"))+")","yakuniy_holat":"almashtirildi"})
AU.sort(key=lambda a:a["asl_id"])
T.sort(key=lambda t:(t["daraja"],t["asl_id"]))
assert len(T)==100 and len({t["asl_id"] for t in T})==100
for d in range(1,6):
    json.dump([t for t in T if t["daraja"]==d],open(P+f"qism_{d}.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
json.dump(T,open(P+"yakuniy_xom.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
json.dump(AU,open(P+"audit.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
# qamrov va xarita yangilash
q=collections.Counter(b for t in T for b in t["be_idlar"])
bank=[]
for e in xar["elementlar"]:
    if not e["testga_yaroqli"]: continue
    if q[e["id"]]==0:
        e["istisno"]="100 talik limit — qo‘shimcha bankka"
        bank.append({"element":e["id"],"tavsiya":"2–3-daraja: sana/fakt ↔ voqea bog‘lash"})
    else: e["istisno"]=None
xar["qoshimcha_bank"]=bank
json.dump(xar,open(P+"xarita.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
asl_q=collections.Counter(b for a in AU for b in a["be_idlar"])  # taxminiy dastlabki qamrov
yar=[e for e in xar["elementlar"] if e["testga_yaroqli"]]
print("yakuniy qamrov:",sum(1 for e in yar if q[e["id"]]),"/",len(yar))
print("dastlabki (audit be_idlar):",sum(1 for e in yar if asl_q[e["id"]]),"/",len(yar))
print("qamralmagan:",[e["id"] for e in yar if not q[e["id"]]])
print(collections.Counter(a["qaror"] for a in AU), collections.Counter(a["yakuniy_holat"] for a in AU))
print("fakt_xato:",sum(a["fakt_xato"] for a in AU)," takror:",sum(1 for a in AU if a["takror_bilan"]))
