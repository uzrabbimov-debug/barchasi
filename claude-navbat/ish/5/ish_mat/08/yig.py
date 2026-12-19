import json,re,collections
P="/opt/claude-navbat/ish/5/ish_mat/08/"
S=json.load(open(P+"saqlangan.json"))
S["53"]["distraktor_izoh"]="Aholi Ittifoq sur’atidan sekin emas, uch barobardan ziyod tez o‘sgan; Konstitutsiyaviy kafolat mustaqillikdan keyingi davrga oid; investitsiyalarning to‘xtatilishi darslikda keskinlik sababi sifatida ko‘rsatilmagan."
Y=list(S.values())+json.load(open(P+"yangi_1.json"))+json.load(open(P+"yangi_5.json"))
# daraja ichida asl_id tartibi
Y.sort(key=lambda t:(t["daraja"],t["asl_id"]))
for d in range(1,6):
    q=[t for t in Y if t["daraja"]==d]
    json.dump(q,open(P+f"qism_{d}.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
json.dump(Y,open(P+"yakuniy_xom.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
# audit tuzatish
au=json.load(open(P+"audit.json"))
fix={"trd_11_008#023":"Hisob savoli. O‘rniga 4-darajali sabab-oqibat savoli (kichik uchastkali arzon uylar).",
     "trd_11_008#024":"Ma’lumot savolda berilgan — bilim talab etilmaydi. O‘rniga 4-darajali taqqoslash savoli (Ittifoq va mustaqillik davri ijtimoiy siyosati).",
     "trd_11_008#071":"Takror. O‘rniga 5-darajali manba tahlili (2016-yil qarori — «mantiqiy davomi»)."}
for a in au:
    if a["asl_id"] in fix: a["sabab"]=fix[a["asl_id"]]+(" "+a["sabab"].split(" Asl manba_bet",1)[1].join([" Asl manba_bet",""]) if " Asl manba_bet" in a["sabab"] else "")
json.dump(au,open(P+"audit.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
# tekshiruvlar
print(len(Y),collections.Counter(t["daraja"] for t in Y),collections.Counter(t["ms_turi"] for t in Y if t["daraja"]==5))
for t in Y:
    for f in ["savol","A","B","C","D","izoh","distraktor_izoh"]:
        s=t[f]
        if re.search(r"[А-Яа-яЁё]",s) or re.search(r"[oOgG]['`ʻʼ’]",s) or "'" in s or "`" in s: print("IMLO",t["asl_id"],f,s[:60])
    if len(t["savol"])>300: print("SAVOL",t["asl_id"],len(t["savol"]))
    for h in "ABCD":
        if len(t[h])>120: print("VAR",t["asl_id"],h,len(t[h]))
    L=sorted(len(t[h]) for h in "ABCD")
    if len(t[t["kalit"]])==L[3] and L[3]>1.6*L[2] and L[3]>25: print("UZUN",t["asl_id"])
print(collections.Counter(a["asl_id"] for a in au if True).most_common(1))
