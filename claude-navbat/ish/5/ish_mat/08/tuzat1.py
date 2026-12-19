import json
P="/opt/claude-navbat/ish/5/ish_mat/08/"
S=json.load(open(P+"saqlangan.json"))
S["55"].update({"savol":"Darslikka ko‘ra, eng kam ish haqi va boshqa to‘lovlarni narx-navoga bog‘lab oshirib borish aholi turmushiga qanday ta’sir ko‘rsatgan?",
 "A":"Ichki bozor eksport uchun to‘liq yopilib, tovarlar ko‘payib ketdi","B":"Narxlarni erkinlashtirish jarayoni butunlay to‘xtatib qo‘yildi",
 "C":"Aholining to‘lov qobiliyati saqlanib, turmush darajasi keskin tushmadi","D":"Barcha bolali oilalarga mahalla orqali yagona nafaqa joriy etildi","kalit":"C","audit_holati":"tahrirlandi",
 "distraktor_izoh":"Eksport nazorati — ichki bozor himoyasining alohida vositasi; narxlar erkinlashtirilishi to‘xtatilmagan; yagona nafaqa 1994-yilda alohida chora sifatida joriy etilgan."})
json.dump(S,open(P+"saqlangan.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
L={"trd_11_008#050":"Uy-joy siyosati bosqichlarini xronologik tartibda joylang: 1) qishloq infratuzilmasini yangilash boshlandi; 2) oilalarga qo‘shimcha yer va tomorqa ajratildi; 3) poytaxtda harbiylar va yosh olimlarga imtiyozli uylar topshirila boshlandi; 4) qishloq qurilishida yangi bosqich ochgan dastur qabul qilindi.",
"trd_11_008#074":"Uy-joyga oid qaysi fikrlar to‘g‘ri? 1) 1989–1990-yillarda 83,5 ming oilaga tomorqa berilgan; 2) 2009–2016-yillarda qishloqda 70 mingga yaqin uy qurilgan; 3) 2017-yildan yosh olimlarga imtiyozli uy berilmoqda; 4) 0,04 gektarli yerga bir qavatli uy mo‘ljallangan; 5) energiya tejovchi materiallar tannarxni tushirgan.",
"trd_11_008#078":"Parchani o‘qing: «1994-yilga kelib ... ijtimoiy ko‘mak berishning mutlaqo yangi ilg‘or tizimi shakllantirildi. Bu tizimning mohiyati shundan iboratki, bolalar va kam daromadli oilalar bu yordamdan bahramand bo‘luvchi asosiy kishilar bo‘lib qoldi». Tizim ilk bosqich choralaridan nimasi bilan farq qilgan?",
"trd_11_008#083":"Ijtimoiy siyosatning ustuvor yo‘nalishlarini xronologik tartibda joylang: 1) yil nomlari bilan yolg‘iz keksalar, ehtiyojmand oilalar va faxriylarga e’tibor; 2) daromadlar va ichki bozorni himoya qilish; 3) yordamni bolali va kam daromadli oilalarga mahalla orqali berish; 4) qishloqda imtiyozli uy-joy qurilishining yangi bosqichi.",
"trd_11_008#087":"Bolali oilalarga oid qaysi fikrlar to‘g‘ri? 1) 1994-yil sentabridan barcha bolali oilalarga yagona nafaqa joriy etilgan; 2) yagona nafaqa «Nuroniy» jamg‘armasi orqali berilgan; 3) 1996-yildan to‘rt bolali oilaga eng kam ish haqining 100 foizi belgilangan; 4) 1997-yildan barcha o‘quvchilarga qishki kiyim berilgan.",
"trd_11_008#100":"2018-yil 1-yanvar holatiga oid qaysi fikrlar to‘g‘ri? 1) aholi 32,65 million kishi bo‘lgan; 2) qishloq aholisi ko‘pchilik bo‘lgan; 3) O‘rta Osiyo aholisining uchdan biridan ko‘prog‘i O‘zbekistonda yashagan; 4) aholisi 3 milliondan oshgan viloyatlar 4 ta bo‘lgan; 5) aholi bir yilda 2,8 foizga o‘sgan."}
for fn in ["yangi_1.json","yangi_5.json"]:
    Y=json.load(open(P+fn))
    for t in Y:
        if t["asl_id"] in L: t["savol"]=L[t["asl_id"]]; print(t["asl_id"],len(t["savol"]))
        if t["asl_id"]=="trd_11_008#100":
            t["distraktor_izoh"]="2-fikr xato (qishloq aholisi 49,4 %), 5-fikr xato (2017-yilga nisbatan o‘sish 1,7 %, 2,8 % esa mustaqillik arafasidagi sur’at); ular kirgan javoblar noto‘g‘ri."
    json.dump(Y,open(P+fn,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
au=json.load(open(P+"audit.json"))
for a in au:
    if a["asl_id"]=="trd_11_008#055":
        a.update({"buzilgan_mezonlar":[5],"muammo":"To‘g‘ri javob boshqalardan ancha uzun va batafsil — ishora beradi","qaror":"TAHRIRLASH","yakuniy_holat":"tahrirlandi",
                  "sabab":"Distraktorlar to‘g‘ri javob bilan bir xil uzunlik va shaklga keltirildi, savol qayta ifodalandi. Asl manba_bet (53) — 54-bet."})
json.dump(au,open(P+"audit.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
