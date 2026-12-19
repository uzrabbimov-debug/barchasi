import json, collections
P="/opt/claude-navbat/ish/5/ish_mat/07/"
exec(open(P+"s_saqlangan.py",encoding="utf-8").read())
exec(open(P+"s_yangi.py",encoding="utf-8").read())
asl={t["asl_id"]:t for t in json.load(open(P+"asl.json",encoding="utf-8"))["testlar"]}
xar=json.load(open(P+"xarita.json",encoding="utf-8"))
E={e["id"]:e for e in xar["elementlar"]}
aid=lambda no:f"trd_11_007#{no:03d}"
nom=lambda b:f"{b} — {E[b]['nom']}"
# almashtirilgan asl savollar: no: (haqiqiy_daraja, be, kog, mez, muammo, fx, takror, sabab)
R={
12:(1,[18],"eslash",[7],"#013 bilan bir element (1996-yilgi inqiroz), #062 da ham qamralgan",False,[13,62],"Takror; 1-darajada joy yetishmaydi — o‘rniga 4-darajali jadval savoli (bosqichlar) yozildi."),
23:(2,[4,3],"tushunish",[5,7],"#004 ning teskari shakli; variantlardan faqat bittasi farmon (qolganlari qonun) — grammatik ishora",False,[4],"Takror va ishora; o‘rniga 4-darajali vaziyat savoli («Angren» zonasi) yozildi."),
25:(2,[8],"tushunish",[7,8],"#026 bilan bir element (xususiylashtirish imtiyozlari); distraktorlar bo‘lim sarlavhalari",False,[26],"Takror; o‘rniga 2008-yil inqirozi va soliq stavkasi bo‘yicha xulosa savoli yozildi."),
27:(1,[11],"qo‘llash",[7,9,10],"2002 + 3 arifmetikasi; tarixiy bilim faqat #008 dagi «3 yil» faktidan iborat",False,[8,71],"Arifmetik masala; o‘rniga sug‘urta va EIZ imtiyozlarini taqqoslash savoli yozildi."),
29:(1,[17,16],"eslash",[7],"#011 ning takrori (dastlabki banklar → II bosqich)",False,[11,65],"Takror; o‘rniga 2018-yilgi tadbirkor vaziyati savoli yozildi."),
31:(2,[18],"tushunish",[5,7],"#013 va #062 bilan takror (15%); distraktorlar o‘z-o‘zini inkor qiladi («hosildorlik oshdi»)",False,[13,62],"Takror; o‘rniga «bir yildagi voqealar» xronologik savoli yozildi."),
43:(3,[4,3],"tushunish",[2,5,7],"Darslikda bank mablag‘larini jalb qilish va bankrot korxonalar mexanizmi parallel choralar, «nima uchun» bog‘lanishi darslikda yo‘q; distraktorlar bema’ni; #004 takrori",False,[4,67],"Asossiz sabab-oqibat; o‘rniga 2008-yilgi farmon bo‘yicha xatoni topish savoli yozildi."),
44:(2,[6,2],"eslash",[7,10],"#005 va #002 ni birlashtirib takrorlaydi; teskari variant",False,[2,5],"Takror; o‘rniga I va III bosqich qonunlarini taqqoslash savoli yozildi."),
45:(1,[11,18],"qo‘llash",[9,10,12],"Arifmetik masala (2002 + 3 − 1996)",False,[27],"«Masala» tarixda ishlatilmaydi; o‘rniga 2000-yil islohotlari yo‘nalishi bo‘yicha taqqoslash savoli yozildi."),
49:(1,[19],"qo‘llash",[1,9,10,12],"Shartli raqam (800 mln dollar) darslikda yo‘q; foiz hisobi",False,[],"Arifmetik masala va o‘ylab topilgan raqam; o‘rniga xususiy mulkni himoya qilish bo‘yicha bosqichlar savoli yozildi."),
52:(2,[39],"tushunish",[6,7],"#074 bilan takror (nomlarni birxillashtirish); bitta faktni bilish",False,[74],"Takror; o‘rniga 2002-yilgi sug‘urta choralari va ularning maqsadi savoli yozildi."),
54:(1,[37],"qo‘llash",[9,10,12],"62 : 7 bo‘lish masalasi",False,[],"Arifmetik masala; o‘rniga II bosqich sharoiti savoli yozildi."),
58:(1,[46],"qo‘llash",[9,10,12],"10 − 5 ayirish masalasi",False,[64],"Arifmetik masala; o‘rniga xususiylashtirish imtiyozini vaqt bo‘yicha qo‘llash savoli yozildi."),
61:(2,[20,18,19],"tushunish",[6,7],"#032 takrori; bitta sabab-oqibat — 4-daraja emas",False,[32],"Takror; o‘rniga «yagona soliq to‘lovi»ning ikki ma’nosini taqqoslash savoli yozildi."),
65:(1,[17,16],"eslash",[6,7],"#011 va #029 takrori",False,[11,29],"Takror; o‘rniga «Urgut» zonasidagi investor vaziyati savoli yozildi."),
66:(2,[14],"tushunish",[6,7],"#028 takrori (I bosqich mazmuni)",False,[28],"Takror; o‘rniga 2011–2015 qarori va 2016 farmonini taqqoslash savoli yozildi."),
67:(1,[4,3],"eslash",[6,7],"#004 takrori; eslash bilan yechiladi",False,[4],"Takror; o‘rniga kreditga erishish imkoniyati evolyutsiyasi savoli yozildi."),
68:(2,[23],"tushunish",[6,7],"#033 takrori",False,[33],"Takror; o‘rniga atamalarni hodisalarga moslash savoli yozildi."),
70:(2,[22,7],"tushunish",[6,7],"#030 takrori",False,[30],"Takror; o‘rniga 2000-yilgi qonun parchasi bo‘yicha manba tahlili yozildi."),
71:(1,[11],"qo‘llash",[6,7,9],"#027 bilan bir xil arifmetika; «taxminan» so‘zi noaniqlik kiritadi",False,[27,8],"Takror va arifmetika; o‘rniga valuta haqidagi parcha bo‘yicha manba tahlili yozildi."),
72:(1,[54],"eslash",[6,7],"Bitta ta’rifni tanish — 4-daraja emas; #051 bilan qamralgan",False,[51],"Takror; o‘rniga EIZ ta’rifi parchasi bo‘yicha manba tahlili yozildi."),
73:(1,[54],"eslash",[6,7],"Bitta ta’rifni tanish — 4-daraja emas; #051 bilan qamralgan",False,[51],"Takror; o‘rniga soliq monitoringi parchasi bo‘yicha manba tahlili yozildi."),
75:(2,[33],"tushunish",[6,7],"#037 takrori (3–7 yil, investitsiyaga bog‘liq)",False,[37],"Takror; o‘rniga III bosqich yo‘nalishlari bo‘yicha ko‘p faktli savol yozildi."),
76:(1,[36,37],"eslash",[6,7],"#038 takrori, sonlarni eslash",False,[38],"Takror; o‘rniga soliq yukini kamaytirish dalillari bo‘yicha ko‘p faktli savol yozildi."),
77:(2,[40],"tushunish",[6,7],"#019 va #056 takrori",False,[19,56],"Takror; o‘rniga EIZ tizimi rivoji bo‘yicha ko‘p faktli savol yozildi."),
78:(2,[42],"eslash",[6,7],"#057 takrori; manba_bet 49 noto‘g‘ri (50)",False,[57],"Takror; o‘rniga 2008-yil choralari bo‘yicha ko‘p faktli savol yozildi."),
80:(3,[41,42,48,49],"tahlil",[7],"#059 bilan to‘rt elementdan uchtasi bir xil xronologiya; manba_bet «Q»",False,[59],"Takror; o‘rniga investitsiya jalb etish choralari bo‘yicha ko‘p faktli savol yozildi."),
81:(1,[29],"eslash",[6,7],"Ta’rifni eslash bilan yechiladi — 5-daraja emas; #035 bilan takror",False,[35],"Darajaga mos emas; o‘rniga paxta eksporti qisqarishining mexanizmi bo‘yicha sabab-oqibat savoli yozildi."),
82:(3,[1,6,2,3],"tahlil",[6,7],"Oddiy xronologiya — 3-daraja; #042 bilan takror",False,[42],"Takror; o‘rniga 2000-yilgi qonun → imtiyozlar → ijtimoiy kafolat zanjiri savoli yozildi."),
83:(2,[5],"tushunish",[6,7],"#024 takrori; eslash",False,[24],"Takror; o‘rniga EIZ imtiyozining mantiqi bo‘yicha sabab-oqibat savoli yozildi."),
84:(2,[8],"tushunish",[6,7],"#026 takrori (eskirgan fondlar bepul)",False,[26],"Takror; o‘rniga sabab-oqibat juftliklarini xronologik tekshirish savoli yozildi."),
86:(1,[55],"eslash",[6,7],"#018 takrori (logistika ta’rifi)",False,[18],"Takror; o‘rniga 2017-yil voqealari xronologiyasi yozildi."),
89:(3,[30,31,34,35],"tahlil",[6,7],"#053 takrori (zonalar xronologiyasi)",False,[53],"Takror; o‘rniga bosqichlar va boshqa paragraf voqealarini bog‘lash savoli yozildi."),
90:(1,[38],"eslash",[6],"C toifali nomlarni eslash — 5-daraja emas",False,[],"Darajaga mos emas, 100 talik limitda C element; o‘rniga xronologik xatoni topish savoli yozildi."),
93:(1,[45],"eslash",[5,6,7],"#040 takrori; distraktorlar o‘ylab topilgan",False,[40],"Takror; o‘rniga IV bosqich haqidagi fikrdagi xatolarni topish savoli yozildi."),
98:(1,[46],"qo‘llash",[9,10,12],"Shartli misol (200 mln so‘m) — arifmetika, tarixiy bilim talab qilmaydi",False,[58],"Arifmetik masala; o‘rniga EIZ statistikasi bo‘yicha xatoni topish savoli yozildi."),
99:(1,[52],"eslash",[6,8],"C toifali atama (magistral — transportga oid), eslash — 5-daraja emas",False,[],"Darajaga mos emas, 100 talik limitda C element; o‘rniga 2000–2002-yillar haqidagi fikrdagi xatolarni topish savoli yozildi."),
}
EB=lambda l:["E07-%02d"%b for b in l]
T=[]; AU=[]
for no,q in K.items():
    o=asl[aid(no)]
    holat={"SAQLASH":"saqlandi","TAHRIRLASH":"tahrirlandi","MANBA BILAN TEKSHIRISH":"tahrirlandi"}.get(q["qaror"],"ko‘chirildi")
    if q["d"]!=o["daraja"]: holat="ko‘chirildi"
    if q["qaror"]=="SAQLASH" and q["d"]!=o["daraja"]: raise SystemExit(no)
    t={"daraja":q["d"],"tur":q["tur"],"ms_turi":("manba" if q["d"]==5 else None),"savol":o["savol"],"A":o["A"],"B":o["B"],"C":o["C"],"D":o["D"],
       "kalit":o["kalit"],"izoh":o["izoh"],"distraktor_izoh":q["di"],"bilim_elementi":nom(q["be"][0]),"be_idlar":q["be"],"kognitiv":q["kog"],
       "manba_bet":q["bet"],"audit_holati":holat,"asl_id":aid(no)}
    t.update(q["ov"]); T.append(t)
    AU.append({"asl_id":aid(no),"eski_daraja":o["daraja"],"haqiqiy_daraja":q["hd"],"bilim_elementi":nom(q["be"][0]),"be_idlar":q["be"],
       "kognitiv_haqiqiy":q["kog"],"buzilgan_mezonlar":q["mez"],"muammo":q["muammo"],"fakt_xato":q["fx"],"takror_bilan":q["takror"],
       "qaror":q["qaror"],"sabab":q["sabab"],"manba":q["bet"]+"-bet","yakuniy_holat":holat})
assert set(R)=={x["no"] for x in N}, set(R)^{x["no"] for x in N}
assert not set(R)&set(K) and len(R)+len(K)==100
for q in N:
    t={k_:q[k_] for k_ in ["daraja","tur","ms_turi","savol","A","B","C","D","kalit","izoh","distraktor_izoh"]}
    t.update({"bilim_elementi":nom(q["be_idlar"][0]),"be_idlar":q["be_idlar"],"kognitiv":q["kognitiv"],"manba_bet":q["manba_bet"],
              "audit_holati":"almashtirildi","asl_id":aid(q["no"])})
    if q["rasm"]: t["rasm"]=q["rasm"]
    T.append(t)
    hd,be,kog,mez,mu,fx,tk,sab=R[q["no"]]; o=asl[aid(q["no"])]
    AU.append({"asl_id":aid(q["no"]),"eski_daraja":o["daraja"],"haqiqiy_daraja":hd,"bilim_elementi":nom(EB(be)[0]),"be_idlar":EB(be),
       "kognitiv_haqiqiy":kog,"buzilgan_mezonlar":mez,"muammo":mu,"fakt_xato":fx,"takror_bilan":[aid(x) for x in tk],
       "qaror":"ALMASHTIRISH","sabab":sab,"manba":f"{o.get('manba_bet')}-bet (asl ko‘rsatkich)","yakuniy_holat":"almashtirildi"})
AU.sort(key=lambda a:a["asl_id"])
T.sort(key=lambda t:(t["daraja"],t["asl_id"]))
print(collections.Counter(t["daraja"] for t in T), len(T), len({t["asl_id"] for t in T}))
print(collections.Counter(t["ms_turi"] for t in T if t["daraja"]==5))
for d in range(1,6):
    json.dump([t for t in T if t["daraja"]==d],open(P+f"qism_{d}.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
json.dump(T,open(P+"yakuniy_xom.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
json.dump(AU,open(P+"audit.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
# qamrov
dast=set(b for a in AU if a["qaror"]!="ALMASHTIRISH" or True for b in a["be_idlar"])
dast=set(b for a in AU for b in a["be_idlar"])
yak=collections.Counter(b for t in T for b in t["be_idlar"])
yar=[e for e in E.values() if e["testga_yaroqli"]]
bank=[]
for e in xar["elementlar"]:
    if e["testga_yaroqli"] and not yak[e["id"]]:
        e["istisno"]="100 talik limit: C toifali ikkinchi darajali tafsilot — qo‘shimcha bankka" if e["muhimlik"]=="C" else "100 talik limit — qo‘shimcha bankka"
        bank.append(e)
    elif e["testga_yaroqli"]: e["istisno"]=None
xar["qoshimcha_bank"]=[{"element":e["id"],"tavsiya":"1–2-daraja: atama ta’rifini tanish yoki hodisaga qo‘llash (yopiq test)" if e["toifa"]=="tushuncha" else "2-daraja: tushunish/bog‘lash savoli"} for e in bank]
xar["qoshimcha_bank"].append({"element":"E07-38","tavsiya":"2-daraja: farmatsevtika korxonalari nomini erkin iqtisodiy zonalar nomidan ajratish (hozir faqat 5-darajali ziddiyat savolida qisman)"} if yak["E07-38"] else None)
xar["qoshimcha_bank"]=[x for x in xar["qoshimcha_bank"] if x]
dq=sum(1 for e in yar if e["id"] in dast and any(e["id"] in a["be_idlar"] for a in AU)); 
# dastlabki qamrov — asl savollar audit be_idlari bo‘yicha
d0=len({b for a in AU for b in a["be_idlar"]}&{e["id"] for e in yar})
yq=sum(1 for e in yar if yak[e["id"]])
xar["mavzu_xulosa"]={"dastlabki_muammolar":"Asl 100 savolda 5 ta arifmetik «Masala» (tarixiy bilim talab qilmaydi), bitta noto‘g‘ri kalit (#059, xronologiya), 30 ga yaqin mazmunan takror (bankrot mexanizmi, 15/25 foiz, II bosqich, 3 yillik sug‘urta imtiyozi). 4–5-darajadagi ko‘p savollar bitta faktni eslash bilan yechilardi; ko‘p savolda manba_bet bir bet oldin ko‘rsatilgan. Distraktorlarning bir qismi o‘ylab topilgan yoki bema’ni edi.",
 "hal_etilmagan":"Darslikdan keyingi o‘zgarishlar (2019-yilgi yangi Soliq kodeksi, 2020-yilgi maxsus iqtisodiy zonalar qonuni, yagona soliq to‘lovining bekor qilinishi, Taraqqiyot strategiyasi) rasmiy manba bilan tekshirilmagan — savollar darslik davri bilan cheklangan. "+f"Qamralmagan testga yaroqli elementlar: {', '.join(e['id'] for e in bank) or 'yo‘q'} (C toifali, qo‘shimcha bankda).",
 "qamrov":{"dastlabki_asl":f"{d0}/{len(yar)}","yakuniy":f"{yq}/{len(yar)}"}}
json.dump(xar,open(P+"xarita.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("qamrov dastlabki(audit be):",d0,"yakuniy:",yq,"/",len(yar),"bank:",[e["id"] for e in bank])
