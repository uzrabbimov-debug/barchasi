import json
P="/opt/claude-navbat/ish/5/ish_mat/08/"
L={"trd_11_008#050":"Uy-joy siyosati bosqichlarini xronologik tartibda joylang: 1) qishloq infratuzilmasini yangilash boshlandi; 2) oilalarga qo‘shimcha yer va tomorqa ajratildi; 3) poytaxtda yosh olimlarga imtiyozli uylar topshirila boshlandi; 4) qishloq qurilishida yangi bosqich ochgan dastur qabul qilindi.",
"trd_11_008#074":"Qaysi fikrlar to‘g‘ri? 1) 1989–1990-yillarda 83,5 ming oilaga tomorqa berilgan; 2) 2009–2016-yillarda qishloqda 70 mingga yaqin uy qurilgan; 3) 2017-yildan yosh olimlarga imtiyozli uy berilmoqda; 4) 0,04 gektarli yerga bir qavatli uy mo‘ljallangan; 5) energiya tejovchi materiallar tannarxni tushirgan.",
"trd_11_008#078":"«1994-yilga kelib ... ijtimoiy ko‘mak berishning mutlaqo yangi ilg‘or tizimi shakllantirildi. Bu tizimning mohiyati shundan iboratki, bolalar va kam daromadli oilalar bu yordamdan bahramand bo‘luvchi asosiy kishilar bo‘lib qoldi». Parchadagi tizim ilk bosqich choralaridan nimasi bilan farq qilgan?",
"trd_11_008#083":"Ijtimoiy siyosatdagi ustuvor yo‘nalishlarni xronologik tartiblang: 1) yil nomlari bilan yolg‘iz keksalar, ehtiyojmand oilalar va faxriylarga e’tibor; 2) daromadlar va ichki bozorni himoya qilish; 3) yordamni bolali, kam daromadli oilalarga mahalla orqali berish; 4) qishloqda imtiyozli uy-joy qurilishining yangi bosqichi.",
"trd_11_008#087":"Qaysi fikrlar to‘g‘ri? 1) 1994-yil sentabridan barcha bolali oilalarga yagona nafaqa joriy etilgan; 2) yagona nafaqa «Nuroniy» jamg‘armasi orqali berilgan; 3) 1996-yildan to‘rt bolali oilaga eng kam ish haqining 100 foizi belgilangan; 4) 1997-yildan barcha o‘quvchilarga qishki kiyim berilgan."}
for fn in ["yangi_1.json","yangi_5.json"]:
    Y=json.load(open(P+fn))
    for t in Y:
        if t["asl_id"] in L: t["savol"]=L[t["asl_id"]]; print(t["asl_id"],len(t["savol"]))
    json.dump(Y,open(P+fn,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
au=json.load(open(P+"audit.json"))
for a in au: a["sabab"]=a["sabab"].replace("  "," ")
json.dump(au,open(P+"audit.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
