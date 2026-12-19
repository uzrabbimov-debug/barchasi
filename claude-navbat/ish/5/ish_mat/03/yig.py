import json, collections
P="/opt/claude-navbat/ish/5/ish_mat/03/"
exec(open(P+"qism_saqlangan.py",encoding="utf-8").read())
exec(open(P+"qism_yangi.py",encoding="utf-8").read())
asl={t["asl_id"]:t for t in json.load(open(P+"asl.json",encoding="utf-8"))["testlar"]}
xar=json.load(open(P+"xarita.json",encoding="utf-8"))
E={e["id"]:e for e in xar["elementlar"]}
aid=lambda no:f"trd_11_003#{no:03d}"
nom=lambda b:f"{b} — {E[b]['nom']}"
T=[]; AU=[]
for q in K:
    o=asl[aid(q["no"])]
    t={"daraja":q["d"],"tur":q["tur"],"ms_turi":"sabab_oqibat" if q["d"]==5 and q["tur"]=="Sabab-oqibat" else ("xronologik" if q["d"]==5 else None),
       "savol":o["savol"],"A":o["A"],"B":o["B"],"C":o["C"],"D":o["D"],"kalit":o["kalit"],"izoh":o["izoh"],"distraktor_izoh":q["di"],
       "bilim_elementi":nom(q["be"][0]),"be_idlar":q["be"],"kognitiv":q["kog"],"manba_bet":q["bet"],"audit_holati":q["holat"],"asl_id":aid(q["no"])}
    for k_,v in q["ov"].items(): t[k_]=v
    T.append(t)
    AU.append({"asl_id":aid(q["no"]),"eski_daraja":o["daraja"],"haqiqiy_daraja":q["hd"],"bilim_elementi":nom(q["be"][0]),"be_idlar":q["be"],
       "kognitiv_haqiqiy":q["kog"] if q["holat"]=="saqlandi" or q["qaror"]==D else q["kog"],"buzilgan_mezonlar":q["mez"],"muammo":q["muammo"],
       "fakt_xato":q["fx"],"takror_bilan":q["takror"],"qaror":q["qaror"],"sabab":q["sabab"],"manba":q["bet"]+"-bet","yakuniy_holat":q["holat"]})
assert {x["no"] for x in A}=={q["no"] for q in N}
for q in N:
    t={k_:q[k_] for k_ in ["daraja","tur","ms_turi","savol","A","B","C","D","kalit","izoh","distraktor_izoh"]}
    t.update({"bilim_elementi":nom(q["be_idlar"][0]),"be_idlar":q["be_idlar"],"kognitiv":q["kognitiv"],"manba_bet":q["manba_bet"],
              "audit_holati":"almashtirildi","asl_id":aid(q["no"])})
    if q["rasm"]: t["rasm"]=q["rasm"]
    T.append(t)
for x in A:
    AU.append({"asl_id":aid(x["no"]),"eski_daraja":x["eski"],"haqiqiy_daraja":x["hd"],"bilim_elementi":nom(x["be"][0]),"be_idlar":x["be"],
       "kognitiv_haqiqiy":x["kog"],"buzilgan_mezonlar":x["mez"],"muammo":x["muammo"],"fakt_xato":x["fx"],"takror_bilan":x["takror"],
       "qaror":"ALMASHTIRISH","sabab":x["sabab"],"manba":asl[aid(x["no"])].get("manba_bet","")+"-bet (asl; darslikda bir bet keyin)","yakuniy_holat":"almashtirildi"})
AU.sort(key=lambda a:a["asl_id"])
T.sort(key=lambda t:(t["daraja"],t["asl_id"]))
print(collections.Counter(t["daraja"] for t in T), len(T), len({t["asl_id"] for t in T}))
for d in range(1,6):
    json.dump([t for t in T if t["daraja"]==d],open(P+f"qism_{d}.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
json.dump(T,open(P+"yakuniy_xom.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
json.dump(AU,open(P+"audit.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
# qamrov: dastlabki (asl audit be_idlar) va yakuniy
dast=set(b for a in AU for b in a["be_idlar"])
yak=collections.Counter(b for t in T for b in t["be_idlar"])
bank=[]
for e in xar["elementlar"]:
    e["istisno"]=None
    if not yak[e["id"]]:
        e["istisno"]="C toifali ikkinchi darajali raqam; 100 talik limit va arifmetik savolga aylanish xavfi — qo‘shimcha bankka"
        bank.append({"element":e["id"],"tavsiya":"1-daraja: «BMTga a’zo 193 davlatdan nechtasida Prezident lavozimi ta’sis etilgan?» (eslash, yaqin raqamlar distraktor)"})
xar["qoshimcha_bank"]=bank
ty=[e for e in xar["elementlar"] if e["testga_yaroqli"]]
def foiz(s,f=lambda e:True):
    L=[e for e in ty if f(e)]; return f"{sum(1 for e in L if e['id'] in s)}/{len(L)} ({100*sum(1 for e in L if e['id'] in s)/len(L):.0f}%)"
ys={k_ for k_ in yak}
print("dastlabki",foiz(dast),"A",foiz(dast,lambda e:e["muhimlik"]=="A"),"B",foiz(dast,lambda e:e["muhimlik"]=="B"),"C",foiz(dast,lambda e:e["muhimlik"]=="C"))
print("yakuniy",foiz(ys),"A",foiz(ys,lambda e:e["muhimlik"]=="A"),"B",foiz(ys,lambda e:e["muhimlik"]=="B"),"C",foiz(ys,lambda e:e["muhimlik"]=="C"))
print("ortiqcha:",[(k_,v) for k_,v in yak.most_common(8)])
xar["mavzu_xulosa"]={
 "dastlabki_muammolar":"Asl 100 savoldan 18 tasi tarix emas, arifmetik masala edi (raqamlar savolda berilgan, «Masala» turi), 10 tasi mavzu ichidagi takror (89-modda, fraksiyalar, 2002-yil referendumi, Prezidentning muvofiqlashtiruvchi roli). 5-darajadagi savollarning ko‘pi oddiy eslash bilan yechilardi; 094-savolda ikki to‘g‘ri javob bor edi, 069 va 091 da jadvalsiz «jadvalda» deyilgan. Senat tarkibi, Bosh vazirni tasdiqlash tartibi va modda raqamlari 2023-yilgi Konstitutsiya bilan to‘qnashadi — vaqt ko‘rsatilmagan edi; asl manba betlari bir bet oldin ko‘rsatilgan.",
 "hal_etilmagan":"2023-yilgi Konstitutsiya bo‘yicha yangi ma’lumotlar (Senat 65 a’zo, Prezident muddati 7 yil, modda raqamlari, hukumatni tasdiqlash tartibi) rasmiy manba bilan tekshirilmagan — savollar darslik (2018) va «1992-yilgi Konstitutsiya» doirasida vaqt bo‘yicha aniqlangan. Darslikdagi parlament birinchi davri (1990–1994 / 1991–1994) nomuvofiqligi savolga kiritilmadi. E03-02 (C) qo‘shimcha bankda."}
json.dump(xar,open(P+"xarita.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
