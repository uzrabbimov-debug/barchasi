"""Saqlangan, tahrirlangan va ko‘chirilgan asl savollar (68 ta) → qism_saqlangan.json"""
import json
P = "/opt/claude-navbat/ish/5/ish_mat/06/"
asl = {t["asl_id"]: t for t in json.load(open(P + "asl.json", encoding="utf-8"))["testlar"]}
au = {a["asl_id"]: a for a in json.load(open(P + "audit.json", encoding="utf-8"))}
xar = {e["id"]: e for e in json.load(open(P + "xarita.json", encoding="utf-8"))["elementlar"]}

# n: (daraja, tur, kognitiv, distraktor_izoh, o‘zgarishlar dict)
K = {
 1: (1, "Fakt", "eslash", "1992-yil fevral — xususiylashtirish qo‘mitasi ta’sis etilgan, 1993-yil 1-noyabr — so‘m-kupon, 1994-yil 1-iyul — so‘m muomalaga chiqqan sana.", {}),
 2: (1, "Fakt", "eslash", "Qonun ustuvorligi — uchinchi, davlatning bosh islohotchiligi — ikkinchi, bosqichma-bosqich o‘tish — beshinchi tamoyil.", {}),
 3: (1, "Fakt", "eslash", "Chek vositasi bilan xususiylashtirish g‘oyasidan voz kechilgan; aksiyalar mehnat jamoasiga bepul emas, imtiyozli shartlarda sotilgan; ijaraga berish yo‘li darslikda tilga olinmaydi.",
     {"D": "Ijaraga berish yo‘li bilan", "savol": "Xususiylashtirish chog‘ida O‘zbekistonda davlat mol-mulki yangi mulkdorga qaysi yo‘l bilan o‘tkazila boshlandi?"}),
 4: (1, "Fakt", "eslash", "1993-yil — so‘m-kuponning muomalaga kiritilgan, 1994-yil — so‘mning chiqarilgan yili; 1991-yilda hali valyuta tayyorlanmagan.", {}),
 5: (1, "Fakt", "eslash", "1995-yil — ommaviy xususiylashtirish davri, 1998-yil — xususiylashtirilgan korxonalar keskin ko‘paygan yil, 1992-yil — qo‘mita tuzilgan yil.", {}),
 6: (1, "Fakt", "eslash", "1994-yil 1-iyul — so‘mning muomalaga chiqqan sanasi, 1991-yil 18-noyabr — xususiylashtirish qonuni sanasi; 1992-yilda faqat nusxalar tayyorlangan.", {}),
 7: (1, "Fakt", "eslash", "1993-yil 1-noyabr — so‘m-kupon joriy etilgan sana; 1992-yil fevral — xususiylashtirish qo‘mitasi tuzilgan vaqt; 1995-yil sanasi darslikda valyuta bilan bog‘lanmaydi.", {}),
 8: (1, "Fakt", "eslash", "200 so‘mlik banknot 1997-yildan, 500 so‘mlik 2000-yildan, 1000 so‘mlik 2001-yildan chiqarilgan.",
     {"savol": "1994-yilda muomalaga chiqarilgan banknotlar ichida eng katta nominal qaysi edi?"}),
 9: (1, "Fakt", "eslash", "1993-yil — «O‘zavtotrans», 1994-yil — «O‘zbekiston temir yo‘llari», 2004-yil — transport uyushmasi tuzilgan yil.", {}),
 10: (1, "Fakt", "eslash", "1992-yil — aviakompaniya, 1993-yil — «O‘zavtotrans», 2004-yil — transport uyushmasi tuzilgan yil.", {}),
 11: (1, "Fakt", "eslash", "123,1 km — Angren–Pop, 341 km — Navoiy–Uchquduq–Sultonzoda, 220 km — G‘uzor–Boysun–Qumqo‘rg‘on yo‘nalishining uzunligi.", {}),
 12: (1, "Fakt", "eslash", "2011-yil oktabr — «Afrosiyob» tijorat qatnovi, 2010-yil — Hayraton–Mozori Sharif yo‘li, 2018-yil — Toshkent–Xiva tezyurar yo‘nalishi.", {}),
 13: (1, "Fakt", "eslash", "2012-yil maydan ikkinchi poyezd qatnagan; 2015-yil va 2018-yil — yo‘nalishning Qarshi va Xivagacha uzaytirilgan yillari.", {}),
 14: (1, "Fakt", "eslash", "7, 11 va 4 sonlari Yunusobod yo‘nalishiga tegishli emas; 7,1 km — Sergeli liniyasining uzunligi, 11 — modernizatsiya qilingan aeroportlar soni.", {}),
 15: (1, "Fakt", "eslash", "25 — aviakompaniya parvoz qiladigan mamlakatlar (25 dan ortiq), 11 — modernizatsiya qilingan aeroportlar, 40 — qatnov qilinadigan aeroportlar soniga oid raqam.", {}),
 16: (1, "Fakt", "eslash", "Toshkentda faqat shartnoma imzolangan; Jizzaxda «Pejo Sitroen» bilan hamkorlik, Samarqandda «SamAuto» faoliyat yuritadi.", {}),
 17: (1, "Fakt", "eslash", "Ulushlar teng qilib belgilangan, shuning uchun teng bo‘lmagan har qanday nisbat noto‘g‘ri.", {}),
 18: (1, "Fakt", "eslash", "1998-yil — «Fermer xo‘jaliklari to‘g‘risida»gi qonun, 1995-yil — chorvachilik bo‘yicha VM qarori yili; 1990-yil — import ko‘rsatkichlari keltirilgan yil.", {}),
 19: (1, "Fakt", "eslash", "60% — sut va sut mahsulotlari, 50% — kartoshka va go‘sht importi; 75% — xususiy sektor bergan go‘sht va sut ulushi.", {}),
 20: (1, "Fakt", "eslash", "Ukraina va Polshadan meva ko‘chatlari keltirilgan; Janubiy Koreya avtomobilsozlikda hamkor bo‘lgan.", {}),
 21: (2, "Qo‘llash", "tushunish", "Valyuta va agrar islohotlar boshqa yo‘nalishlar; chek vositasi bilan xususiylashtirishdan esa voz kechilgan.", {}),
 22: (2, "Qo‘llash", "tushunish", "Bu qonunlarning mazmuni davlatning islohotchilik roli, qonun ustuvorligi yoki iqtisodning siyosatdan ustunligiga emas, muhtojlarni himoyalashga qaratilgan.", {}),
 23: (2, "Tushuncha", "tushunish", "So‘m-kupon joriy etilishi bosqichni yakunlamagan; 1998-yil va ommaviy xususiylashtirish birinchi bosqichdan keyingi davrga oid.", {}),
 24: (2, "Fakt", "tushunish", "Milliy valyutani kiritish bosqichning yakuniy chegarasi; fermer xo‘jaliklari va ommaviy xususiylashtirish keyingi davr vazifalari.", {}),
 25: (2, "Tushuncha", "tushunish", "Transport, valyuta va fermer xo‘jaliklari boshqa idoralar va hujjatlar zimmasida bo‘lgan; qo‘mitaning yangi nomida aynan tadbirkorlik aks etgan.",
     {"savol": "1992-yil fevralda ta’sis etilgan Davlat mulkini boshqarish va xususiylashtirish Davlat qo‘mitasi 1994-yilda qayta tashkil etildi. Yangi nomida qo‘mita faoliyatiga qaysi yo‘nalish qo‘shilgani aks etgan?",
      "A": "Transport korxonalarini aksiyalashtirish", "B": "Milliy valyutani muomalaga kiritish", "C": "Fermer xo‘jaliklarini tashkil etish",
      "D": "Tadbirkorlikni qo‘llab-quvvatlash", "kalit": "D",
      "izoh": "1994-yilda qo‘mita Davlat mulkini boshqarish va tadbirkorlikni qo‘llab-quvvatlash Davlat qo‘mitasiga aylantirildi. Demak, xususiylashtirishga rahbarlik qilishga tadbirkorlikni qo‘llab-quvvatlash vazifasi qo‘shildi."}),
 26: (2, "Sabab-oqibat", "tushunish", "Xususiylashtirish yagona davlat mulkchiligi va rejali tizimdan voz kechishni bildiradi; chek usulidan esa voz kechilgan.", {}),
 27: (2, "Sabab-oqibat", "tushunish", "Ichki talab to‘yingani haqida darslikda gap yo‘q; narxlar tannarxdan past bo‘lgan; chek usulidan voz kechilgan.",
     {"A": "Ularga tannarxidan arzon narx belgilangan va o‘z valyutasi bo‘lmagan", "savol": "Mustaqillikning dastlabki yillarida ayrim mahsulotlar nima sababdan respublikadan tashqariga olib chiqib ketila boshlandi?"}),
 28: (2, "Sabab-oqibat", "tushunish", "Rubl qadri so‘m-kupon joriy etilishidan oldin tusha boshlagan; qonunlar va xususiylashtirish rubl qadriga sabab sifatida ko‘rsatilmagan.", {}),
 32: (2, "Fakt", "tushunish", "Uyushma moliyalashtirish, avtomobilsozlik yoki xususiylashtirish uchun emas, transport turlarini muvofiqlashtirish uchun tuzilgan.", {"C": "Transport turlari va transmilliy yo‘laklar faoliyatini muvofiqlashtirish uchun", "savol": "2004-yilda «O‘zbekiston transport va transport kommunikatsiyalari uyushmasi» qanday maqsadda tashkil etildi?"}),
 33: (2, "Taqqoslash", "tushunish", "220 km li yo‘nalish 2007-yilda, 123,1 km li yo‘l 2016-yilda tugagan; 700 km ga yaqin — Navoiy–Uchquduq–Nukus yo‘li.", {}),
 34: (2, "Qo‘llash", "tushunish", "2007-yil — G‘uzor–Boysun–Qumqo‘rg‘on, 2016-yil — Angren–Pop yo‘li; yo‘l Afg‘oniston uchun qurilgan.", {}),
 35: (2, "Fakt", "tushunish", "2015-yil — Qarshigacha, 2018-yil — Xivagacha, 2011-yil — Toshkent–Samarqand tijorat qatnovi.", {}),
 36: (2, "Sabab-oqibat", "tushunish", "Avtomobil yo‘llari va temir yo‘llar ham rivojlangan; aviakompaniya tashkil topgan yil sabab emas.", {}),
 37: (2, "Taqqoslash", "tushunish", "Qolgan variantlarda sanalar almashtirilgan yoki oy va yil xato berilgan.", {}),
 38: (2, "Fakt", "tushunish", "Asakada «O‘zDAEWOO avto», Samarqandda «SamAuto» joylashgan; «Navoiy» erkin iqtisodiy zonasi bu loyiha bilan bog‘lanmagan.", {}),
 39: (2, "Sabab-oqibat", "tushunish", "Plyonka ostiga ekish alohida texnologiya; paxta yakkahokimligiga esa barham berilgan.", {}),
 41: (2, "Fakt", "tushunish", "Banklar, og‘ir sanoat va transport korxonalari dastlabki bosqich xususiylashtirish qamroviga kiritilgani aytilmagan.",
     {"savol": "1991-yil 18-noyabrdagi qonundan so‘ng boshlangan dastlabki bosqich xususiylashtirish qaysi sohalarni qamrab oldi?",
      "A": "Banklar, sug‘urta kompaniyalari va birja tashkilotlari", "C": "Og‘ir sanoat, energetika va kon sanoati korxonalari", "D": "Temir yo‘l, havo va avtomobil transporti korxonalari"}),
 74: (2, "Taqqoslash", "tushunish", "«Avtoqishxo‘jmash» shartnomani imzolagan, lekin ta’sischi bo‘lmagan; «General Motors» darslikda keyingi davr korxonalari bilan bog‘liq; ulushlar teng bo‘lgan.", {}),
 80: (2, "Qo‘llash", "tushunish", "Isroil texnologiyasi tomchilatib sug‘orishga oid; Janubiy Koreya avtomobilsozlikka tegishli; Andijon va Farg‘ona viloyatlari ko‘chatlar bilan bog‘lanmagan.", {}),
 81: (2, "Tushuncha", "tushunish", "Qolgan uchtasi besh tamoyil ro‘yxatida bor; chek vositasida taqsimlashdan esa O‘zbekiston voz kechgan.", {}),
 42: (3, "Xronologiya", "qo‘llash", "Boshqa tartiblarda 1994, 1995 va 1998-yillar ketma-ketligi buzilgan.", {}),
 46: (3, "Sabab-oqibat", "tahlil", "Rubl qadri tushib borgan, so‘m-kupon 1993-yilda kiritilgan, Konstitutsiyada milliy valyutani taqiqlash yo‘q.", {}),
 48: (3, "Taqqoslash", "qo‘llash", "Qolgan qatorlarda 200, 500 va 1000 so‘mlik banknotlar yillari o‘zaro almashtirilgan.", {}),
 50: (3, "Taqqoslash", "tahlil", "Qo‘ng‘irot–Beynov — tunnelsiz avtomobil yo‘li, G‘uzor–Boysun–Qumqo‘rg‘on yo‘nalishida tunnel tilga olinmaydi; avtomobil va temir yo‘l tunnellarini almashtirish — tipik xato.",
     {"savol": "Mustaqillik yillarida «Qamchiq» nomi ham avtomobil yo‘li, ham temir yo‘l qurilishi bilan bog‘liq holda tilga olinadi. Qaysi javobda ular to‘g‘ri farqlangan?",
      "A": "Avtomobil tunneli — Qo‘ng‘irot–Beynov yo‘lida; temir yo‘l tunneli — Angren–Pop yo‘lida (2016)",
      "B": "Avtomobil tunneli — Toshkent–Andijon–O‘sh magistralida; temir yo‘l tunneli — G‘uzor–Boysun yo‘lida (2007)",
      "C": "Avtomobil tunneli — Angren–Pop yo‘lida; temir yo‘l tunneli — Toshkent–Andijon–O‘sh yo‘lida (1996)",
      "D": "Avtomobil tunneli — Toshkent–Andijon–O‘sh magistralida; temir yo‘l tunneli — Angren–Pop yo‘lida (2016)",
      "kalit": "D",
      "izoh": "1996-yildan Toshkent–Andijon–O‘sh magistralining tog‘li uchastkalarida qurilish olib borilib, Qamchiq va Rezak tunnellari foydalanishga topshirilgan. 2016-yil iyunda esa Angren–Pop temir yo‘li bilan birga 19,2 km li Qamchiq temir yo‘l tunneli ochilgan."}),
 52: (3, "Sabab-oqibat", "tahlil", "Navoiy–Nukus — yagona tarmoq uchun qurilgan yo‘l, tezyurar qatnov — Toshkent–Samarqand yo‘nalishi, Afg‘onistonga tranzit — Hayraton–Mozori Sharif yo‘li.", {}),
 56: (3, "Taqqoslash", "qo‘llash", "Qolgan qatorlarda 1999, 2007 va 2009-yillar korxonalar o‘rtasida almashtirilgan yoki xato berilgan.", {}),
 57: (3, "Taqqoslash", "tahlil", "Suv ta’minoti va meliorativ holat qonunlarga emas, keyingi davlat dasturlariga oid; chorvachilik 1995-yilgi qaror bilan bog‘liq; qonunlar o‘rnini almashtirish — tipik xato.", {}),
 58: (3, "Sabab-oqibat", "tahlil", "50% va 60% — 1990-yilgi import ko‘rsatkichlari; paxta yakkahokimligiga barham berilgan.", {}),
 59: (3, "Taqqoslash", "qo‘llash", "113 ming ga — sho‘rlangan maydonlar qisqarishi, 1,5 mln ga — holati yaxshilangan jami maydon; raqamlarni almashtirish — tipik xato.", {}),
 60: (3, "Taqqoslash", "qo‘llash", "Loyihalar va drenaj tarmog‘i davrlari almashtirilgan; 415 ming ga va 5,5 ming ga boshqa ko‘rsatkichlar.", {}),
 62: (3, "Xronologiya", "qo‘llash", "Boshqa tartiblarda qo‘mita (1992) va qonun (1991) yoki so‘m-kupon (1993) va so‘m (1994) o‘rni almashtirilgan.", {}),
 66: (3, "Xronologiya", "qo‘llash", "Korxonalarning keskin ko‘payishi 1998-yilga, ommaviy xususiylashtirish 1995-yilga, qonun 1991-yilga oid.", {}),
 67: (3, "Qo‘llash", "tahlil", "Savdo va xizmat korxonalari xususiylashtirish obyekti bo‘lgan, ammo tekinga berilmagan; aksiyalar va davlat xo‘jaliklari mulki imtiyozli shartlarda sotilgan.", {}),
 68: (3, "Qo‘llash", "qo‘llash", "Dreamliner va Angren–Pop yo‘li 2016-yilga, Toshkent–Xiva yo‘nalishi 2018-yilga to‘g‘ri keladi.", {}),
 69: (3, "Xronologiya", "qo‘llash", "Boshqa tartiblarda 1992, 1993 va 1994-yillar almashtirilgan.", {}),
 72: (3, "Sabab-oqibat", "tahlil", "Afg‘onistondagi avtomobil zavodlari yoki paxta xaridi darslikda sabab qilib ko‘rsatilmagan; 220 km va G‘uzor–Boysun–Qumqo‘rg‘on yo‘li boshqa loyihaga tegishli.", {}),
 82: (3, "Taqqoslash", "qo‘llash", "20 va 100 sonlari o‘rnini almashtirish yoki 40, 75 kabi boshqa raqamlarni qo‘shish — tipik xato; 75 — «O‘zavtosanoat» tarkibidagi korxonalar soni.", {}),
 91: (3, "Qo‘llash", "qo‘llash", "Almati–Bishkek–Toshkent–Termiz yo‘lida faqat ta’mirlash olib borilgan; yo‘l to‘liq emas, birinchi bosqichda qurilgan; 700 km — temir yo‘l uzunligi.", {}),
 94: (3, "Taqqoslash", "qo‘llash", "6 bekatli Yunusobod yo‘nalishi 2001-yilda ochilgan; 19,2 km — Qamchiq temir yo‘l tunneli uzunligi; Sergeli liniyasi 2016-yildan Sh. Mirziyoyev tashabbusi bilan qurilmoqda.",
     {"savol": "Darslik yozilgan davrda (2018-yil) qurilayotgan Toshkent metropolitenining Sergeli liniyasi haqidagi qaysi ma’lumot to‘g‘ri?"}),
 95: (3, "Taqqoslash", "qo‘llash", "75 ming — tranzit havo harakati, 25 — parvoz qilinadigan mamlakatlar, 40 — qatnov qilinadigan aeroportlar soniga oid raqam.", {}),
 63: (4, "Qo‘llash", "tahlil", "Qo‘mitaning ta’sis etilishi (1992), qonun (1991) va so‘m-kupon nusxalarining tayyorlanishi (1992) birinchi bosqich ichida sodir bo‘lgan.", {}),
 75: (4, "Qo‘llash", "tahlil", "Lasetti va Matiz Best 2003–2004, Nexia II va Spark 2008–2010, Malibu va Cobalt 2012-yilga oid.", {}),
 76: (4, "Sabab-oqibat", "tahlil", "Chorvachilik xususiylashtirilgan; paxta maydonlarini kengaytirish yakkahokimlikka barham berishga zid; intensiv bog‘lar ancha keyin, 2010-yildan boshlangan.", {}),
 77: (4, "Qo‘llash", "tahlil", "Pakana ko‘chatlar 2010-yilga, chorvachilik qarori 1995-yilga, kollektor-drenaj dasturi 2008–2012-yillarga oid.", {}),
 88: (4, "Qo‘llash", "tahlil", "500 so‘mlik banknot 2000-yildan, 5000 so‘mlik 2013-yildan, 200 so‘mlik 1997-yildan chiqarilgan.", {}),
 89: (4, "Taqqoslash", "tahlil", "«O‘zavtotrans» bu paytda agentlikka aylangan edi; «O‘zavtosanoat» va «Avtoqishxo‘jmash» avtomobilsozlikka oid tashkilotlar.", {}),
 93: (4, "Xronologiya", "tahlil", "Boshqa tartiblarda tijorat qatnovi bilan ikkinchi poyezd yoki Qarshi va Buxoro yo‘nalishlari o‘rni almashtirilgan.", {}),
 98: (4, "Xronologiya", "tahlil", "Boshqa tartiblarda Nexia Donc (2002) va Nexia II (2008) yoki Nexia-3 (2015) o‘rni almashtirilgan.", {}),
}
out = []
for n, (d, tur, kog, di, ozg) in K.items():
    aid = f"trd_11_006#{n:03d}"
    a, A = asl[aid], au[aid]
    t = {"daraja": d, "tur": tur, "ms_turi": None, "savol": a["savol"], "A": a["A"], "B": a["B"], "C": a["C"], "D": a["D"],
         "kalit": a["kalit"], "izoh": a["izoh"], "distraktor_izoh": di}
    t.update(ozg)
    be = A["be_idlar"]
    if n == 50:
        be = ["E06-38", "E06-47"]
    if n == 52:
        be = ["E06-47", "E06-41", "E06-46"]
    if n == 58:
        be = ["E06-69", "E06-65"]
    if n == 41:
        be = ["E06-18", "E06-17"]
    t.update({"bilim_elementi": be[0] + " — " + xar[be[0]]["nom"], "be_idlar": be, "kognitiv": kog,
              "manba_bet": A["manba"].replace("-bet", ""), "audit_holati": A["yakuniy_holat"], "asl_id": aid})
    out.append(t)
json.dump(out, open(P + "qism_saqlangan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
import collections
print(len(out), collections.Counter(t["daraja"] for t in out))
