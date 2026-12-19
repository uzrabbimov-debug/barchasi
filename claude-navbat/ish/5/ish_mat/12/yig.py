import json, collections
P="/opt/claude-navbat/ish/5/ish_mat/12/"
exec(open(P+"qism_saqlangan.py",encoding="utf-8").read())
exec(open(P+"qism_yangi.py",encoding="utf-8").read())
asl={t["asl_id"]:t for t in json.load(open(P+"asl.json",encoding="utf-8"))["testlar"]}
xar=json.load(open(P+"xarita.json",encoding="utf-8"))
E={e["id"]:e for e in xar["elementlar"]}
aid=lambda no:f"trd_11_012#{no:03d}"
nom=lambda b:f"{b} — {E[b]['nom']}"
T=[]; AU=[]
for q in K:
    o=asl[aid(q["no"])]
    t={"daraja":q["d"],"tur":q["tur"],"ms_turi":q["ms"] if q["d"]==5 else None,
       "savol":o["savol"],"A":o["A"],"B":o["B"],"C":o["C"],"D":o["D"],"kalit":o["kalit"],"izoh":o["izoh"],"distraktor_izoh":q["di"],
       "bilim_elementi":nom(q["be"][0]),"be_idlar":q["be"],"kognitiv":q["kog"],"manba_bet":q["bet"],"audit_holati":q["holat"],"asl_id":aid(q["no"])}
    t.update(q["ov"]); T.append(t)
    AU.append({"asl_id":aid(q["no"]),"eski_daraja":o["daraja"],"haqiqiy_daraja":q["hd"],"bilim_elementi":nom(q["be"][0]),"be_idlar":q["be"],
       "kognitiv_haqiqiy":q["kog"],"buzilgan_mezonlar":q["mez"],"muammo":q["muammo"],"fakt_xato":q["fx"],"takror_bilan":q["takror"],
       "qaror":q["qaror"],"sabab":q["sabab"],"manba":q["bet"]+"-bet","yakuniy_holat":q["holat"]})
assert {x["no"] for x in A}=={q["no"] for q in N}, ({x["no"] for x in A}^{q["no"] for q in N})
for q in N:
    t={k_:q[k_] for k_ in ["daraja","tur","ms_turi","savol","A","B","C","D","kalit","izoh","distraktor_izoh"]}
    t.update({"bilim_elementi":nom(q["be_idlar"][0]),"be_idlar":q["be_idlar"],"kognitiv":q["kognitiv"],"manba_bet":q["manba_bet"],
              "audit_holati":"almashtirildi","asl_id":aid(q["no"])})
    if q["rasm"]: t["rasm"]=q["rasm"]
    T.append(t)
for x in A:
    o=asl[aid(x["no"])]
    AU.append({"asl_id":aid(x["no"]),"eski_daraja":x["eski"],"haqiqiy_daraja":x["hd"],"bilim_elementi":nom(x["be"][0]),"be_idlar":x["be"],
       "kognitiv_haqiqiy":x["kog"],"buzilgan_mezonlar":x["mez"],"muammo":x["muammo"],"fakt_xato":x["fx"],"takror_bilan":x["takror"],
       "qaror":x["qaror"],"sabab":x["sabab"],"manba":f"asl: {o.get('manba_bet')}","yakuniy_holat":"almashtirildi"})
AU.sort(key=lambda a:a["asl_id"])
T.sort(key=lambda t:(t["daraja"],t["asl_id"]))
print(collections.Counter(t["daraja"] for t in T), len(T), len({t["asl_id"] for t in T}))
for d in range(1,6):
    json.dump([t for t in T if t["daraja"]==d],open(P+f"qism_{d}.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
json.dump(T,open(P+"yakuniy_xom.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
json.dump(AU,open(P+"audit.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
dast=set(b for a_ in AU for b in a_["be_idlar"])
yak=collections.Counter(b for t in T for b in t["be_idlar"])
bank=[]
for e in xar["elementlar"]:
    e["istisno"]=None
    if not e["testga_yaroqli"]:
        e["istisno"]="Umumiy baho gapi, tekshirib bo‘lmaydi — testga yaroqsiz"
    elif not yak[e["id"]]:
        e["istisno"]="100 talik limit — qo‘shimcha bankka"
        bank.append({"element":e["id"],"tavsiya":"2-daraja, tushunish"})
xar["qoshimcha_bank"]=bank
ty=[e for e in xar["elementlar"] if e["testga_yaroqli"]]
def foiz(s,f=lambda e:True):
    L=[e for e in ty if f(e)]; c=sum(1 for e in L if e['id'] in s); return f"{c}/{len(L)} ({100*c/len(L):.0f}%)"
ys=set(yak)
for nm_,s in (("dastlabki",dast),("yakuniy",ys)):
    print(nm_,foiz(s),"A",foiz(s,lambda e:e["muhimlik"]=="A"),"B",foiz(s,lambda e:e["muhimlik"]=="B"),"C",foiz(s,lambda e:e["muhimlik"]=="C"),
          "sabab",foiz(s,lambda e:e["toifa"]=="sabab-oqibat"),"sana",foiz(s,lambda e:e["toifa"]=="sana"))
print("eng ko‘p:",yak.most_common(8))
print("qarorlar:",collections.Counter(a_["qaror"] for a_ in AU))
print("fakt_xato:",sum(a_["fakt_xato"] for a_ in AU),"takror:",sum(1 for a_ in AU if a_["takror_bilan"] and a_["yakuniy_holat"]=="almashtirildi"))
xar["mavzu_xulosa"]={
 "dastlabki_muammolar":"Asl 100 savoldan 18 tasi «Masala» turidagi savol edi (17 tasi tarixiy bilim talab qilmaydigan arifmetika), 18 tasi mavzu ichida mazmunan takror (test 15 kun, ijodiy imtihon, filiallar yo‘nalishi va yili, PhD, magistr ta’rifi). 5-darajadagi savollarning ko‘pi oddiy eslash bilan yechilardi; 086-savolning kaliti noto‘g‘ri (darslikka mos qator «xato» deb belgilangan), 074-savol yechimi yagona emas; 066 va 086 da jadvalsiz «jadvalda» deyilgan. Filiallar haqidagi savollarda manba «Q» (qo‘llanma) deb ko‘rsatilgan, holbuki jadval darslikning 77-betida bor; bir qator betlar bir bet oldin ko‘rsatilgan.",
 "hal_etilmagan":"Darslikdagi «yana sakkizta pedagogika institutiga universitet maqomi» va faqat 5 ta nomlangan universitet o‘rtasidagi nomuvofiqlik savollarga kiritilmadi. 2017-yildan keyingi o‘zgarishlar (Davlat test markazining qayta tashkil etilishi, 2020-yilgi «Ta’lim to‘g‘risida»gi qonun, Taraqqiyot strategiyasi, OTMlar soni) rasmiy manba bilan tekshirilmagan — savollar darslik (2018) holati bilan aniq vaqtga bog‘langan. Xorijiy filiallarning real ochilish yillari tekshirilmagan (darslik jadvali olindi)."}
json.dump(xar,open(P+"xarita.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
