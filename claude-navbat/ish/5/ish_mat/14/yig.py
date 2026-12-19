import json
P="/opt/claude-navbat/ish/5/ish_mat/14/"
exec(open(P+"saqlangan.py",encoding="utf-8").read())
exec(open(P+"yangi.py",encoding="utf-8").read())
exec(open(P+"audit_data.py",encoding="utf-8").read())
asl={t["asl_id"]:t for t in json.load(open(P+"asl.json",encoding="utf-8"))["testlar"]}
X=json.load(open(P+"xarita.json",encoding="utf-8"))
E={e["id"]:e for e in X["elementlar"]}
aid=lambda n:f"trd_11_014#{n:03d}"
be_nom=lambda b:f"{b} — {E[b]['nom']}"
Y=[]
for n,k in K.items():
    t=dict(asl[aid(n)]); t.update(k.get("o",{}))
    Y.append({"daraja":k["d"],"tur":k["tur"],"ms_turi":None,"savol":t["savol"],"A":t["A"],"B":t["B"],"C":t["C"],"D":t["D"],
      "kalit":t["kalit"],"izoh":k["izoh"],"distraktor_izoh":k["dist"],"bilim_elementi":be_nom(k["be"][0]),"be_idlar":k["be"],
      "kognitiv":k["kog"],"manba_bet":k["bet"],"audit_holati":k["h"],"asl_id":aid(n)})
for x in N:
    r={"daraja":x["daraja"],"tur":x["tur"],"ms_turi":x["ms_turi"],"savol":x["savol"],"A":x["A"],"B":x["B"],"C":x["C"],"D":x["D"],
      "kalit":x["kalit"],"izoh":x["izoh"],"distraktor_izoh":x["distraktor_izoh"],"bilim_elementi":be_nom(x["be"][0]),"be_idlar":x["be"],
      "kognitiv":x["kognitiv"],"manba_bet":x["manba_bet"],"audit_holati":"almashtirildi","asl_id":aid(x["asl"])}
    if "rasm" in x: r["rasm"]=x["rasm"]
    Y.append(r)
Y.sort(key=lambda t:(t["daraja"],t["asl_id"]))
assert len(Y)==100 and len({t["asl_id"] for t in Y})==100
holat={t["asl_id"]:t for t in Y}
au=[]
for n,(hd,be,kog,mz,muam,fx,tk,qar,sab) in sorted(AU.items()):
    a=asl[aid(n)]; t=holat[aid(n)]
    au.append({"asl_id":aid(n),"eski_daraja":a["daraja"],"haqiqiy_daraja":hd,"bilim_elementi":be_nom(be[0]),"be_idlar":be,
      "kognitiv_haqiqiy":kog,"buzilgan_mezonlar":mz,"muammo":muam,"fakt_xato":fx,"takror_bilan":[aid(i) for i in tk],
      "qaror":qar,"sabab":sab,"manba":(t["manba_bet"] if t["audit_holati"]!="almashtirildi" else E[be[0]]["bet"])+"-bet","yakuniy_holat":t["audit_holati"]})
json.dump(au,open(P+"audit.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
for d in range(1,6):
    json.dump([t for t in Y if t["daraja"]==d],open(P+f"qism_{d}.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
json.dump(Y,open(P+"yakuniy_xom.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
# qamrov va qo‘shimcha bank
from collections import Counter
q=Counter(b for t in Y for b in t["be_idlar"]); q0=Counter(b for a in au for b in a["be_idlar"])
bank=[]
for e in X["elementlar"]:
    if not q[e["id"]]:
        e["istisno"]="100 talik limit — qo‘shimcha bankka"; bank.append({"element":e["id"],"tavsiya":"2–3-daraja savol"})
X["qoshimcha_bank"]=bank or [
 {"element":"E14-45","tavsiya":"Barcha elementlar qamralgan; qo‘shimcha bank uchun: 2-daraja — Ermatovning 2015-yilgi mukofoti («Buyuk xizmatlari uchun» ordeni va Malibu avtomobili) bo‘yicha tanish savoli"},
 {"element":"E14-09","tavsiya":"3-daraja — Toshkentdagi uch majmua («Yunusobod», «Jar», «Bunyodkor») ro‘yxatini boshqa shahar majmualaridan ajratish (takrorlanmasligi uchun 1-darajadagi «Pahlavon» savolidan boshqa konstruksiyada)"},
 {"element":"E14-15","tavsiya":"4-daraja — xotin-qizlar sportidagi o‘zgarishni (mahalliy millat qizlari faolligi) dalil sifatida baholash"}]
ya=[e for e in X["elementlar"] if e["testga_yaroqli"]]
X["mavzu_xulosa"]["qamrov"]={"dastlabki":f"{sum(1 for e in ya if q0[e['id']])}/{len(ya)}","yakuniy":f"{sum(1 for e in ya if q[e['id']])}/{len(ya)}"}
json.dump(X,open(P+"xarita.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(Counter(t["daraja"] for t in Y), Counter(t["audit_holati"] for t in Y), X["mavzu_xulosa"]["qamrov"])
print("qamralmagan:",[e["id"] for e in ya if not q[e["id"]]], "dastlab qamralmagan:",[e["id"] for e in ya if not q0[e["id"]]])
