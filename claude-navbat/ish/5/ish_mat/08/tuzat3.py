import json
P="/opt/claude-navbat/ish/5/ish_mat/08/"
L={"trd_11_008#074":"Qaysi fikrlar to‘g‘ri? 1) 1989–1990-yillarda 83,5 ming oilaga tomorqa berilgan; 2) 2009–2016-yillarda qishloqda 70 mingga yaqin uy qurilgan; 3) 2017-yildan yosh olimlarga imtiyozli uy berilmoqda; 4) 0,04 gektarga bir qavatli uy mo‘ljallangan; 5) energiya tejovchi materiallar tannarxni tushirgan.",
"trd_11_008#083":"Ijtimoiy siyosatdagi ustuvor yo‘nalishlarni xronologik tartiblang: 1) yil nomlari bilan keksalar, ehtiyojmand oilalar va faxriylarga e’tibor; 2) daromad va ichki bozorni himoya qilish; 3) yordamni bolali, kam daromadli oilalarga mahalla orqali berish; 4) qishloq uy-joy qurilishida yangi bosqich."}
for fn in ["yangi_1.json","yangi_5.json"]:
    Y=json.load(open(P+fn))
    for t in Y:
        if t["asl_id"] in L: t["savol"]=L[t["asl_id"]]; print(t["asl_id"],len(t["savol"]))
    json.dump(Y,open(P+fn,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
