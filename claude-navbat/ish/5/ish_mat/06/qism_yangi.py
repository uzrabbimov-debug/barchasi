"""Almashtirilgan asl savollar o‘rniga yangi savollar (12 ta 4-daraja, 20 ta 5-daraja) → qism_yangi.json"""
import json
P = "/opt/claude-navbat/ish/5/ish_mat/06/"
xar = {e["id"]: e for e in json.load(open(P + "xarita.json", encoding="utf-8"))["elementlar"]}


def Q(asl, d, tur, ms, kog, be, bet, savol, A, B, C, D, kalit, izoh, di, rasm=None):
    be = ["E06-" + b for b in be]
    t = {"daraja": d, "tur": tur, "ms_turi": ms, "savol": savol, "A": A, "B": B, "C": C, "D": D, "kalit": kalit,
         "izoh": izoh, "distraktor_izoh": di, "bilim_elementi": be[0] + " — " + xar[be[0]]["nom"], "be_idlar": be,
         "kognitiv": kog, "manba_bet": bet, "audit_holati": "almashtirildi", "asl_id": f"trd_11_006#{asl:03d}"}
    if rasm:
        t["rasm"] = rasm
    return t


L = []
# ---------------- 4-DARAJA (12 ta) ----------------
L.append(Q(84, 4, "Tushuncha", None, "tahlil", ["05", "07", "08"], "36",
  "Iqtisodiy islohotlarning uzoq muddatli asosiy strategik maqsadini birinchi bosqich vazifalaridan farqlang. Qaysi biri bosqich vazifasi emas, balki asosiy strategik maqsad hisoblanadi?",
  "Kishilar turmushini ta’minlaydigan kuchli, muntazam rivojlanuvchi iqtisodiy tizim",
  "Ma’muriy-buyruqbozlik tizimining og‘ir oqibatlarini yengib o‘tish",
  "Bozor munosabatlarining huquqiy negizlarini shakllantirish",
  "Tanglikka barham berib, iqtisodiyotni barqarorlashtirish", "A",
  "Darslikka ko‘ra, islohotning asosiy strategik maqsadi kishilar turmushi va faoliyati uchun zarur sharoitni ta’minlaydigan, kuchli va muntazam rivojlanib boruvchi iqtisodiy tizim barpo etishdir. Qolgan uchtasi shu maqsad yo‘lidagi birinchi bosqichda hal qilingan vazifalar.",
  "Oqibatlarni yengish va barqarorlashtirish — birinchi vazifa, huquqiy negizni shakllantirish — ikkinchi vazifa; ular vaqt bilan chegaralangan bosqich vazifalari."))

L.append(Q(70, 4, "Grafik/jadval", None, "tahlil", ["46", "41", "44", "45", "47"], "39–40",
  "Jadvalda mustaqillik yillarida O‘zbekiston qurgan temir yo‘l yo‘nalishlari berilgan. Jadval va bilimingizga tayanib, qaysi xulosa to‘g‘ri ekanini aniqlang.",
  "Jadvaldagi eng uzun yo‘nalish Farg‘ona vodiysini boshqa hududlar bilan bog‘lagan",
  "Angren–Pop yo‘li G‘uzor–Boysun–Qumqo‘rg‘on yo‘nalishidan uzunroq",
  "Jadvaldagi yo‘nalishlardan biri O‘zbekiston hududidan tashqarida qurilgan",
  "Jadvaldagi barcha yo‘nalishlar 2001-yilgacha qurib tamomlangan", "C",
  "Hayraton–Mozori Sharif temir yo‘li Afg‘oniston hududida joylashgan: O‘zbekiston 2010-yilda Afg‘oniston uchun strategik ahamiyatga ega bo‘lgan bu yo‘lning 75 km qismini qurib bergan. Jadvaldagi qolgan yo‘nalishlar respublika ichida.",
  "Eng uzun yo‘nalish — Navoiy–Uchquduq–Nukus, vodiyni esa Angren–Pop bog‘lagan; 123,1 km 220 km dan qisqa; 2007, 2010, 2016-yillarda tugagan yo‘nalishlar ham bor.",
  {"tur": "jadval", "ustunlar": ["Yo‘nalish", "Uzunligi", "Qurib bitkazilgan yili"],
   "qatorlar": [["Navoiy–Uchquduq–Nukus", "700 km ga yaqin", "2001 (1994-yildan)"],
                ["Navoiy–Uchquduq–Sultonzoda", "341 km", "2001"],
                ["G‘uzor–Boysun–Qumqo‘rg‘on", "220 km", "2007"],
                ["Hayraton–Mozori Sharif (qurib berilgan qismi)", "75 km", "2010"],
                ["Angren–Pop", "123,1 km", "2016 (iyun)"]]}))

L.append(Q(53, 4, "Xronologiya", None, "tahlil", ["48", "49"], "40–41",
  "O‘quvchi «Afrosiyob» haqida yozdi: 1) poyezd Samarqand viloyatidagi qadimiy shahar sharafiga nomlangan; 2) tijorat qatnovi 2011-yil oktabrda Toshkent–Buxoro yo‘nalishida boshlangan; 3) ikkinchi poyezd 2012-yil maydan qatnagan. Xato va uning tuzatilishi qaysi javobda to‘g‘ri?",
  "1-fikr: poyezd Buxoro viloyatidagi qadimiy shahar sharafiga nomlangan",
  "3-fikr: ikkinchi poyezd 2015-yilda keltirilib, Qarshigacha qatnagan",
  "2-fikr: tijorat qatnovi 2011-yilda emas, 2016-yil iyunda boshlangan",
  "2-fikr: dastlabki yo‘nalish Toshkent–Samarqand edi, Buxoroga 2016-yilda yetdi", "D",
  "Tezyurar poyezd dastlab Toshkent–Samarqand yo‘nalishida tashkil etilib, 2011-yil oktabrdan tijorat qatnovi boshlangan. Toshkent–Buxoro yo‘nalishi esa 2016-yilda ishga tushgan, shuning uchun 2-fikrda yo‘nalish xato.",
  "Nom Samarqand viloyatidagi shahar bilan bog‘liq; ikkinchi poyezd haqiqatan 2012-yil maydan qatnagan; 2011-yil sanasi to‘g‘ri, xato — yo‘nalishda."))

L.append(Q(51, 4, "Taqqoslash", None, "tahlil", ["39", "40", "38"], "38–39",
  "Mustaqillik yillarida avtomobil yo‘llarida turli ishlar bajarildi. Qaysi javobda faqat ta’mirlangan yo‘l va qurilishining birinchi bosqichi yakunlangan yo‘l to‘g‘ri ko‘rsatilgan?",
  "Ta’mirlangan — Qo‘ng‘irot–Beynov; birinchi bosqichi yakunlangan — Almati–Bishkek–Toshkent–Termiz",
  "Ta’mirlangan — Almati–Bishkek–Toshkent–Termiz; birinchi bosqichi yakunlangan — Qo‘ng‘irot–Beynov",
  "Ta’mirlangan — Toshkent–Andijon–O‘sh; birinchi bosqichi yakunlangan — Qo‘ng‘irot–Beynov",
  "Ta’mirlangan — Almati–Bishkek–Toshkent–Termiz; birinchi bosqichi yakunlangan — Toshkent–Andijon–O‘sh", "B",
  "Almati–Bishkek–Toshkent–Termiz yo‘lining respublika hududidagi qismida ta’mirlash ishlari olib borilgan. 340 km li Qo‘ng‘irot–Beynov yo‘lida esa yangi qurilishning birinchi bosqichi yakunlangan.",
  "Qo‘ng‘irot–Beynov ta’mirlanmagan, yangidan qurilgan; Toshkent–Andijon–O‘sh magistralining tog‘li uchastkalarida 1996-yildan yangi qurilish olib borilgan."))

L.append(Q(47, 4, "Xronologiya", None, "tahlil", ["27", "30", "32", "19"], "37–38",
  "1992-yil fevral, 1994-yil mart va 1994-yil avgust holatiga ko‘ra O‘zbekiston pul muomalasi qaysi qatorda to‘g‘ri tavsiflangan?",
  "Rubl zonasida edi → so‘m-kupon muomalada edi → so‘m yagona to‘lov vositasi edi",
  "So‘m-kupon muomalada edi → rubl zonasida edi → so‘m yagona to‘lov vositasi edi",
  "Rubl zonasida edi → so‘m yagona to‘lov vositasi edi → so‘m-kupon muomalada edi",
  "Rubl zonasida edi → rubl zonasida edi → so‘m-kupon muomalada edi", "A",
  "1991–1993-yillarda respublika rubl zonasida bo‘lgan, so‘m-kupon 1993-yil 1-noyabrdan, so‘m esa 1994-yil 1-iyuldan muomalaga kiritilgan. Shunga ko‘ra 1992-yil fevralda rubl, 1994-yil martda so‘m-kupon, avgustda so‘m amalda bo‘lgan.",
  "1992-yilda so‘m-kuponning faqat nusxalari tayyorlangan; 1994-yil martda so‘m hali chiqmagan; avgustga kelib so‘m yagona to‘lov vositasiga aylangan."))

L.append(Q(90, 4, "Qo‘llash", None, "tahlil", ["60", "62", "38"], "38–39, 43",
  "Markaziy Osiyodagi birinchi avtomobil zavodi ishga tushgan yili ishlab chiqarila boshlangan rusumlar va shu yili boshlangan transport qurilishi qaysi javobda to‘g‘ri?",
  "Matiz, Nexia Donc — Toshkent–Andijon–O‘sh magistrali tog‘li uchastkalari",
  "Damas, Tico, Nexia — Navoiy–Uchquduq–Nukus temir yo‘li",
  "Captiva, Epica, Tacuma — G‘uzor–Boysun–Qumqo‘rg‘on temir yo‘li",
  "Damas, Tico, Nexia — Toshkent–Andijon–O‘sh magistrali tog‘li uchastkalari", "D",
  "Asakadagi zavod 1996-yilda ishga tushib, shu yildan Damas, Tico, Nexia ishlab chiqarila boshlangan. Toshkent–Andijon–O‘sh magistralining tog‘li uchastkalarida qurilish ham 1996-yildan boshlangan.",
  "Matiz va Nexia Donc 2001–2002, Captiva, Epica, Tacuma 2007-yilga oid; Navoiy–Uchquduq–Nukus qurilishi 1994-yilda boshlangan."))

L.append(Q(44, 4, "Qo‘llash", None, "tahlil", ["14", "19", "32", "69"], "36–38, 44",
  "1992-yilda xususiylashtirishga rahbarlik qilish uchun Davlat qo‘mitasi tuzildi, 1994-yilda so‘m Prezident farmoni bilan kiritildi, 1995-yilda chorvachilikdagi xususiylashtirish VM qarori bilan davom ettirildi. Islohotni kim boshlab, boshqargani jihatidan bu faktlar qaysi tamoyilga mos?",
  "Kuchli ijtimoiy siyosat, muhtoj tabaqalarni himoyalash",
  "Davlat — bosh islohotchi va o‘zgarishlar tashabbuskori",
  "Iqtisodning siyosatdan ustunligi, mafkuradan xoliligi",
  "Qonun ustuvorligi, qonun oldida hammaning tengligi", "B",
  "Uchala faktda ham islohot tashabbusi va unga rahbarlik davlat organlari — qo‘mita, Prezident, Vazirlar Mahkamasi qo‘lida. Bu ikkinchi tamoyil — davlat bosh islohotchi va iqtisodiy o‘zgarishlarning tashabbuskori ekanini ko‘rsatadi.",
  "Faktlar muhtojlarni himoyalash, iqtisodning siyosatdan ajralishi yoki fuqarolarning qonun oldida tengligi haqida emas, islohotni kim boshqargani haqida."))

L.append(Q(99, 4, "Taqqoslash", None, "tahlil", ["57", "63"], "42–43",
  "1992-yil avgustdagi shartnoma va 2017-yilgi Prezident qarori asosidagi avtomobilsozlik loyihalarini taqqoslang. Ikkalasiga xos umumiy jihat qaysi?",
  "Ikkala korxona ham Andijon viloyatining Asaka shahrida joylashgan",
  "Ikkala loyiha ham faqat og‘ir yuk mashinalari ishlab chiqarishga qaratilgan",
  "Ikkala loyiha ham Janubiy Koreya kompaniyasi bilan amalga oshirilgan",
  "Ikkalasida ham xorijiy avtomobil kompaniyasi bilan hamkorlik yo‘lga qo‘yilgan", "D",
  "1992-yilgi shartnoma Janubiy Koreyaning «DAEWOO Motors» korporatsiyasi bilan, 2017-yilgi loyiha Fransiyaning «Pejo Sitroen» guruhi bilan tuzilgan. Demak, umumiy jihat — xorijiy kompaniya bilan hamkorlikda ishlab chiqarish.",
  "Ikkinchi loyiha Asakada emas, «Jizzax» erkin iqtisodiy zonasida; u yengil tijorat avtomobillariga qaratilgan; hamkor Fransiya guruhi."))

L.append(Q(96, 4, "Qo‘llash", None, "tahlil", ["18", "13", "69"], "36–37, 44",
  "Fikrlar: 1) dastlabki bosqich xususiylashtirish qishloq xo‘jalik mahsulotlarini tayyorlash tizimini qamradi; 2) davlat xo‘jaliklari fermalari, bog‘lari tekinga berildi; 3) 1995-yilda chorvachilik bo‘yicha qaror chiqdi; 4) so‘ng go‘sht va sutning 75% ini davlat xo‘jaliklari berdi. To‘g‘rilari qaysi?",
  "1, 3", "2, 4", "1, 2, 3", "3, 4", "A",
  "Darslikka ko‘ra, dastlabki bosqich xususiylashtirish qishloq xo‘jalik mahsulotlarini tayyorlash tizimini qamrab olgan, 1995-yilda chorvachilik bo‘yicha VM qarori qabul qilingan. Davlat xo‘jaliklari mulki tekinga emas, imtiyozli shartlarda xususiylashtirilgan, 75% ni esa xususiy sektor bera boshlagan.",
  "2-fikrda «imtiyozli shartlar» «tekinga» bilan, 4-fikrda xususiy sektor davlat xo‘jaliklari bilan almashtirilgan."))

L.append(Q(92, 4, "Sabab-oqibat", None, "tahlil", ["52", "46"], "39–41",
  "O‘zbekistonning dengizga to‘g‘ridan-to‘g‘ri chiqish imkoni cheklanganligi transport siyosatida qaysi ikki yo‘nalishda o‘z aksini topdi?",
  "Toshkent metrosini kengaytirish va tezyurar poyezd qatnovini yo‘lga qo‘yish",
  "Havo transportini rivojlantirish va Afg‘oniston orqali temir yo‘l loyihalari",
  "Qo‘ng‘irot–Beynov yo‘lini qurish va Asakada avtomobil zavodini ochish",
  "Angren–Pop temir yo‘lini qurish va Qamchiq tunnelini ochish", "B",
  "Darslik havo transportining alohida ahamiyatini dengizga chiqish imkoni cheklangani bilan izohlaydi. Afg‘oniston orqali temir yo‘l loyihalari esa dengiz transportiga olib chiqadigan eng yaqin yo‘l shu mamlakat orqali o‘tgani uchun ishlab chiqilgan.",
  "Metro, tezyurar poyezd va Angren–Pop yo‘li ichki qatnovga xizmat qiladi; Qo‘ng‘irot–Beynov Rossiya bilan bog‘laydi, avtomobil zavodi esa transport yo‘li emas."))

L.append(Q(85, 4, "Xronologiya", None, "tahlil", ["70", "69", "71", "74", "76"], "44–45",
  "Xronologik tartibda joylashtiring: 1) «Dehqon (fermer) xo‘jaligi to‘g‘risida»gi qonun; 2) chorvachilik bo‘yicha VM qarori; 3) «Fermer xo‘jaliklari to‘g‘risida»gi qonun; 4) Ukraina va Polshadan pakana ko‘chatlar keltirildi; 5) meliorativ Davlat dasturi boshlandi.",
  "1, 3, 2, 5, 4", "1, 2, 3, 4, 5", "2, 1, 3, 5, 4", "1, 2, 3, 5, 4", "D",
  "Qonun 1992-yilda, VM qarori 1995-yilda, «Fermer xo‘jaliklari to‘g‘risida»gi qonun 1998-yilda qabul qilingan. Meliorativ Davlat dasturi 2008–2012-yillarni qamragan, pakana ko‘chatlar esa 2010-yilda keltirilgan.",
  "1995-yilgi qarorni 1998-yilgi qonundan keyin qo‘yish yoki 2010-yilgi ko‘chatlarni 2008-yilda boshlangan dasturdan oldin qo‘yish — xato."))

L.append(Q(100, 4, "Taqqoslash", None, "tahlil", ["19", "20", "35", "42"], "37–39",
  "Fikrlar: 1) 1992-yil fevralda xususiylashtirishga rahbarlik qiluvchi Davlat qo‘mitasi tuzildi; 2) 1994-yilda qo‘mitaga tadbirkorlikni qo‘llab-quvvatlash vazifasi qo‘shildi; 3) 1993-yilda «O‘zavtotrans» agentlikka aylandi; 4) 2004-yilda transport uyushmasi tuzildi. To‘g‘ri fikrlar qaysi?",
  "1, 3, 4", "1, 2, 4", "2, 3", "2, 3, 4", "B",
  "Qo‘mita 1992-yil fevralda ta’sis etilib, 1994-yilda tadbirkorlikni qo‘llab-quvvatlash qo‘mitasiga aylantirilgan; transport uyushmasi 2004-yilda tuzilgan. «O‘zavtotrans» 1993-yilda tashkil topgan, agentlikka esa 1998-yildan aylangan.",
  "3-fikrda «O‘zavtotrans»ning tuzilgan yili agentlikka aylangan yil bilan almashtirilgan; uni o‘z ichiga olgan har qanday javob noto‘g‘ri."))

# ---------------- 5-DARAJA (20 ta) ----------------
# manba (5)
L.append(Q(65, 5, "Manba tahlili", "manba", "tahlil", ["02", "01", "16"], "35",
  "«Jahon tajribasi ko‘rsatishicha, dunyodagi barcha mamlakatlar uchun maqbul bo‘lgan bir xil taraqqiyot yo‘li, bir xil andoza bo‘lishi mumkin emas.» Shu fikrdan kelib chiqib O‘zbekiston bozor iqtisodiyotiga o‘tishda qanday yo‘l tutgan?",
  "Sovet davridagi rejali iqtisodiyotni saqlab, uni asta-sekin yangilashni tanlagan",
  "Tarixiy an’ana va milliy xususiyatlarini hisobga olgan o‘z modelini ishlab chiqqan",
  "Rivojlangan davlatlardan birining tayyor modelini to‘liq o‘zlashtirgan",
  "Davlat mulkini chek vositasida aholiga bo‘lib berib, bozorga tez o‘tgan", "B",
  "Parchada barcha uchun yagona andoza yo‘qligi ta’kidlanadi. Darslik bundan har bir davlat o‘z tarixiy an’analari va milliy xususiyatlarini hisobga olib o‘z yo‘lini ishlab chiqishi lozim, degan xulosa chiqaradi. O‘zbekiston ham shu asosda o‘z yo‘lini — «O‘zbek modeli»ni tanlagan. Demak, to‘g‘ri javob parchadagi tamoyilning amaliy natijasidir.",
  "Rejalashtiruvchi siyosatdan voz kechilgan; tayyor andozani ko‘chirish parchaga zid; chek vositasi bilan xususiylashtirish g‘oyasidan esa voz kechilgan."))

L.append(Q(45, 5, "Manba tahlili", "manba", "tahlil", ["09", "10", "08"], "36",
  "«...bozor iqtisodiyotiga asoslangan jamiyatning huquqiy-iqtisodiy negizlari ... Konstitutsiyasida o‘z ifodasini topdi. ... Oliy Kengash tomonidan iqtisodiyotga oid 100 dan ortiq qonunlar qabul qilindi.» Parcha birinchi bosqichning qaysi vazifasi qanday hal etilganini ochadi?",
  "Iqtisodiyotni barqarorlashtirish — tanglikka qonunlar bilan barham berildi",
  "Milliy valyutaga o‘tish — Konstitutsiya so‘mni yagona to‘lov vositasi qildi",
  "Huquqiy negizlarni shakllantirish — Konstitutsiya va qonunlar qabul qilindi",
  "Xususiylashtirishni yakunlash — qonunlar bilan ommaviy xususiylashtirish tugadi", "C",
  "Birinchi bosqichda ikki vazifa hal qilingan: iqtisodiyotni barqarorlashtirish va bozor munosabatlarining huquqiy negizlarini shakllantirish. Parchada aynan «huquqiy-iqtisodiy negizlar», Konstitutsiya va 100 dan ortiq qonun haqida gap boradi. Shuning uchun u ikkinchi vazifaning qanday bajarilganini ko‘rsatadi.",
  "Barqarorlashtirish alohida vazifa, parchada u tilga olinmaydi; so‘m Konstitutsiya bilan emas, Prezident farmoni bilan kiritilgan; ommaviy xususiylashtirish birinchi bosqichdan keyin, 1995-yilda bo‘lgan."))

L.append(Q(61, 5, "Manba tahlili", "manba", "tahlil", ["26", "32", "27"], "37–38",
  "«O‘zbekiston ... o‘z valutasiga ega emasligi, muomalada esa ... rublning bo‘lganligi, ayrim ... mahsulotlarga ... arzon narx belgilanganligi uchun ularni respublikadan tashqariga olib chiqib ketish avj ola boshladi.» Parchadagi muammoning asosiy sababini bartaraf etgan chora qaysi?",
  "Mehnat jamoalariga aksiyalarni imtiyozli shartlarda sotish",
  "Davlat mulkini faqat sotish yo‘li bilan xususiylashtirish",
  "Transport uyushmasini tuzib, yuk tashishni muvofiqlashtirish",
  "Milliy valyutani bosqichma-bosqich muomalaga kiritish", "D",
  "Parchada mahsulotlarni olib chiqib ketishning sababi sifatida avvalo respublikaning o‘z valyutasi yo‘qligi va umumiy rubl muomalasi ko‘rsatiladi. Darslik shundan so‘ng milliy valyutaga o‘tishni bayon qiladi: 1993-yilda so‘m-kupon, 1994-yil 1-iyuldan so‘m muomalaga kiritilgan. Demak, muammoning ildiziga milliy valyuta joriy etilishi javob bergan.",
  "Aksiyalar, xususiylashtirish usuli va transport uyushmasi parchadagi valyuta muammosiga bevosita aloqador emas."))

L.append(Q(29, 5, "Manba tahlili", "manba", "tahlil", ["31", "30", "32"], "38",
  "«Uning kursi oldin muomalada bo‘lib kelgan rublga tenglashtirilgan edi. O‘zbekiston rahbariyati so‘m – kuponlar asosida zarur tajriba orttirdi, haqiqiy milliy valutani joriy qilish tadbirlarini ko‘rdi.» Parchaga ko‘ra so‘m-kupon valyuta tizimida qanday o‘rin tutgan?",
  "Rublga teng kursli oraliq pul bo‘lib, haqiqiy milliy valyutaga o‘tish tajribasini bergan",
  "Rubldan qimmat kursda chiqarilib, rublni muomaladan darhol siqib chiqargan",
  "Yagona, cheklanmagan va qonuniy to‘lov vositasi sifatida milliy valyuta bo‘lgan",
  "1994-yil 1-iyuldan so‘m o‘rniga kiritilgan vaqtinchalik pul bo‘lgan", "A",
  "Parchada so‘m-kupon kursi rublga tenglashtirilgani va u orqali «zarur tajriba» orttirilgani aytiladi. «Haqiqiy milliy valuta» iborasi so‘m-kuponning hali to‘liq milliy valyuta emas, oraliq bosqich ekanini ko‘rsatadi. Haqiqiy valyuta — so‘m keyin, 1994-yil 1-iyuldan yagona to‘lov vositasi sifatida chiqarilgan.",
  "Kurs rubldan qimmat emas, teng bo‘lgan; «yagona, cheklanmagan, qonuniy to‘lov vositasi» — so‘mga oid ta’rif; so‘m-kupon so‘mdan oldin, 1993-yilda kiritilgan."))

L.append(Q(43, 5, "Manba tahlili", "manba", "tahlil", ["15", "25", "16"], "37",
  "1-parcha: «Davlat mulkini xususiylashtirish zaruriyati bozor iqtisodiyoti munosabatlariga asoslangan jamiyatni barpo etishning asosiy shartidir». 2-parcha: «...natijasida mamlakatda ko‘p ukladli iqtisodiyot va mulkdorlar sinfi vujudga keldi». Ikki parchaga ko‘ra xususiylashtirishning o‘rni qanday?",
  "Bozor jamiyati qurib bo‘lingach, uning natijasi sifatida boshlangan",
  "Yagona davlat mulkini mustahkamlab, mulkdorlar sinfi paydo bo‘lishiga yo‘l qo‘ymagan",
  "Bozor jamiyatining sharti bo‘lib, ko‘p ukladli iqtisodiyot va mulkdorlarni yuzaga keltirgan",
  "Mulkdorlar sinfi avvaldan mavjud bo‘lgani uchun zarur bo‘lib qolgan", "C",
  "Birinchi parcha xususiylashtirishni bozor jamiyatini qurishning sharti, ya’ni sababi deb ko‘rsatadi. Ikkinchi parcha uning oqibatini — ko‘p ukladli iqtisodiyot va mulkdorlar sinfining vujudga kelishini qayd etadi. Ikki parchani bog‘lasak, xususiylashtirish bozor jamiyatiga olib boruvchi jarayon bo‘lib chiqadi.",
  "Sabab va oqibat o‘rnini almashtirish — tipik mantiqiy xato: xususiylashtirish bozor jamiyatining natijasi emas, sharti; mulkdorlar sinfi undan oldin emas, keyin vujudga kelgan."))

# kop_faktli (5)
L.append(Q(78, 5, "Taqqoslash", "kop_faktli", "baholash", ["64", "25", "69", "70"], "37, 44",
  "Faktlar: 1) xususiylashtirish natijasida mulkdorlar sinfi vujudga keldi; 2) 1995-yilgi qarordan so‘ng go‘sht va sutning 75% ini xususiy sektor bera boshladi; 3) fermer xo‘jaliklarining tashkil topishi agrar islohotlarning asosiy mazmuni bo‘ldi. Qanday umumiy xulosa chiqadi?",
  "Islohotlar davlat mulkini yagona mulk shakli sifatida mustahkamladi",
  "O‘zgarishlar faqat shahar iqtisodiyotini qamrab, qishloqqa yetib bormadi",
  "Xususiy sektor faqat chorvachilikda paydo bo‘lib, sanoatga kirmadi",
  "Shaharda ham, qishloqda ham ko‘p ukladli iqtisodiyot shakllandi", "D",
  "Birinchi fakt sanoat va xizmat sohasidagi xususiylashtirish natijasini, ikkinchi va uchinchi faktlar qishloq xo‘jaligidagi o‘zgarishlarni ko‘rsatadi. Darslikka ko‘ra xususiylashtirish ko‘p ukladli iqtisodiyotni, agrar islohotlar esa ko‘p ukladli xo‘jaliklarni shakllantirgan. Shuning uchun umumiy xulosa — turli mulk shakllari iqtisodiyotning barcha sohalarida qaror topgani.",
  "Faktlar davlat mulkining yagonaligiga zid; agrar islohotlar qishloqni qamragan; xususiylashtirish chorvachilikdan oldin sanoat va savdoda boshlangan."))

L.append(Q(83, 5, "Taqqoslash", "kop_faktli", "baholash", ["14", "27", "30", "21", "23", "70", "71"], "36–38, 44",
  "Faktlar: valyutada — rubl zonasi, so‘ng so‘m-kupon, keyin so‘m; xususiylashtirishda — 1994-yilda kichik xususiylashtirish tugab, 1995-yilda ommaviy davr boshlandi; fermerlikda — 1992-yilgi qonun dastlabki bosqichni, 1998-yilgisi to‘laqonli asosni berdi. Qaysi tamoyil amalda qo‘llangan?",
  "Bozor iqtisodiyotiga bosqichma-bosqich, izchil o‘tish",
  "Iqtisodning siyosatdan ustunligi, mafkuradan xoliligi",
  "Kuchli ijtimoiy siyosat, muhtoj tabaqalarni himoyalash",
  "Qonun ustuvorligi, qonun oldida hammaning tengligi", "A",
  "Uchala sohada ham o‘zgarish bir yo‘la emas, ketma-ket bosqichlar bilan amalga oshgan. Valyutada oraliq so‘m-kupon orqali tajriba orttirilgan, xususiylashtirish kichikdan ommaviyga o‘tgan, fermerlik huquqiy asosi ikki qonun bilan shakllangan. Bu beshinchi tamoyil — bozor iqtisodiyotiga bosqichma-bosqich, izchil o‘tishning amaldagi ko‘rinishi.",
  "Faktlar ijtimoiy himoya, iqtisodning mafkuradan xoliligi yoki fuqarolarning qonun oldida tengligi haqida emas, o‘zgarishlar ketma-ketligi haqida."))

L.append(Q(71, 5, "Taqqoslash", "kop_faktli", "baholash", ["41", "47", "46"], "39–40",
  "Faktlar: 1) Navoiy–Uchquduq–Nukus yo‘li yagona temir yo‘l tarmog‘ini vujudga keltirish uchun qurildi; 2) Angren–Pop yo‘li Farg‘ona vodiysini boshqa hududlar bilan bog‘ladi; 3) Hayraton–Mozori Sharif yo‘li tashqi savdo geografiyasini kengaytiradi. Temir yo‘l siyosatining umumiy yo‘nalishi qaysi?",
  "Yuk tashishni temir yo‘ldan avtomobil transportiga to‘liq o‘tkazish",
  "Ichki hududlarni yagona tarmoqqa bog‘lash va tashqi tranzitni kengaytirish",
  "Faqat yo‘lovchilar uchun tezyurar poyezd qatnovini yo‘lga qo‘yish",
  "Faqat Rossiya bilan bog‘lanish uchun shimoliy yo‘nalishlarni qurish", "B",
  "Birinchi va ikkinchi faktlar respublika hududlarini, jumladan Qoraqalpog‘iston va Farg‘ona vodiysini yagona temir yo‘l tarmog‘iga bog‘lashni ko‘rsatadi. Uchinchi fakt Afg‘oniston orqali tashqi tranzit va savdo yo‘lini kengaytirishga qaratilgan. Demak, siyosat ikki yo‘nalishni birlashtirgan: ichki bog‘lanish va tashqi tranzit.",
  "Faktlarda yuk tashishni avtomobilga o‘tkazish yoki faqat tezyurar qatnov haqida gap yo‘q; Rossiya bilan bog‘lanish Qo‘ng‘irot–Beynov avtomobil yo‘liga oid."))

L.append(Q(73, 5, "Taqqoslash", "kop_faktli", "baholash", ["53", "52", "54", "55", "56"], "41–42",
  "Havo transportiga oid faktlar: Markaziy Osiyoda yagona texnik xizmat markazi 320 ta xorijiy aviakompaniya samolyotiga xizmat ko‘rsatadi; parkda Boeing-767-300 ER yuk samolyotlari bor; 11 ta aeroport modernizatsiya qilindi. Qaysi xulosa shu faktlarga mos?",
  "Aviatsiya faqat yo‘lovchi tashishga ixtisoslashib, yuk tashimadi",
  "Aeroportlarni yangilash faqat poytaxt aeroporti bilan cheklandi",
  "Aviatsiya xorijiy aviakompaniyalarga ham xizmat qiluvchi tarmoqqa aylandi",
  "Texnik markaz faqat milliy aviakompaniya samolyotlariga xizmat qildi", "C",
  "Texnik markazning 320 ta xorijiy aviakompaniya samolyotiga xizmat ko‘rsatishi aviatsiyaning mintaqaviy xizmat markaziga aylanganini bildiradi. Yuk samolyotlarining borligi faqat yo‘lovchi tashish haqidagi fikrni, 11 ta aeroportning modernizatsiyasi esa faqat poytaxt bilan cheklanish haqidagi fikrni rad etadi. Qolgan xulosalarning har birini faktlardan biri inkor qiladi.",
  "Har bir noto‘g‘ri xulosani bitta fakt rad etadi: yuk samolyotlari, 11 ta aeroport, 320 ta xorijiy aviakompaniya."))

L.append(Q(97, 5, "Taqqoslash", "kop_faktli", "baholash", ["60", "57", "59", "61", "63"], "42–43",
  "Faktlar: 1992-yilda «DAEWOO Motors» bilan shartnoma tuzildi; 1000 dan ortiq yoshlar Janubiy Koreyada tajriba orttirdi; 1996-yilda Markaziy Osiyodagi birinchi avtomobil zavodi ishga tushdi; mahalliylashtirish natijasida 75 dan ortiq korxona ishlamoqda. Qaysi xulosa to‘g‘ri?",
  "Avtomobilsozlik sovet davridagi zavodlarni qayta jihozlash yo‘li bilan rivojlandi",
  "Tarmoq xorijiy hamkorlik va kadrlar tayyorlash asosida yangidan barpo etildi",
  "Ishlab chiqarish faqat bitta xorijiy hamkor bilan cheklanib qoldi",
  "Mahalliylashtirish tufayli butun ishlab chiqarish faqat Asakada jamlandi", "B",
  "1996-yilda ishga tushgan zavod Markaziy Osiyodagi birinchi avtomobil zavodi bo‘lgani tarmoq yangidan yaratilganini ko‘rsatadi. Bunga xorijiy hamkor bilan shartnoma va yoshlarning Koreyada tajriba orttirishi asos bo‘lgan. Mahalliylashtirish esa tarmoqni 75 dan ortiq korxonali tizimga aylantirgan.",
  "«Birinchi zavod» sovet davridan qolgan zavod haqidagi fikrga zid; keyin GM, MAN, «Pejo Sitroen» bilan ham hamkorlik qilingan; korxonalar Samarqand va Jizzaxda ham bor."))

# sabab_oqibat (4)
L.append(Q(79, 5, "Sabab-oqibat", "sabab_oqibat", "tahlil", ["66", "73", "72"], "44–45",
  "Qishloq xo‘jaligiga oid «sabab → chora → natija» zanjirlaridan qaysi biri to‘g‘ri tuzilgan?",
  "Suv tanqisligi → tomchilatib sug‘orish, meliorativ loyihalar → hosildorlik oshdi",
  "Suv tanqisligi → Polshadan ko‘chatlar keltirildi → paxta yakkahokimligi tiklandi",
  "G‘alla importi → tomchilatib sug‘orish joriy etildi → chorvada 75% xususiy sektor",
  "Paxta yakkahokimligi → plyonka ostiga ekish → g‘alla importi 82% ga yetdi", "A",
  "Darslikka ko‘ra, suv tanqisligi hisobga olinib 1998-yildan tomchilatib sug‘orish joriy etilgan. 2003–2009-yillarda suv ta’minoti va meliorativ holatni yaxshilash bo‘yicha 21 ta loyiha amalga oshirilib, ekinlar hosildorligi birmuncha oshgan. Shunday qilib, sabab, chora va natija bir-biriga mantiqan bog‘langan.",
  "Ko‘chatlar suv tanqisligiga javob emas va paxta yakkahokimligi tiklanmagan; 75% chorvachilikdagi qarorning natijasi; 82% — 1990-yilgi holat, islohot natijasi emas."))

L.append(Q(86, 5, "Sabab-oqibat", "sabab_oqibat", "tahlil", ["28", "29", "30", "32"], "38",
  "Sabab-oqibat zanjirini tiklang: 1) rubl qadri tushib bordi; 2) sovetlardan keyingi makonda yalpi ichki mahsulot ishlab chiqarish keskin pasaydi; 3) so‘m-kupon muomalaga kiritildi; 4) O‘zbekiston yangi milliy valyuta kiritish ishiga jiddiy kirishdi; 5) so‘m yagona qonuniy to‘lov vositasi bo‘ldi.",
  "1, 2, 4, 3, 5", "2, 1, 3, 4, 5", "2, 1, 4, 3, 5", "2, 4, 1, 3, 5", "C",
  "Darslikka ko‘ra, yalpi ichki mahsulotning keskin pasayishi natijasida rublning qadri tushib borgan. Shundan so‘ng O‘zbekiston yangi milliy valyuta kiritishga jiddiy kirishgan: 1992-yilda so‘m-kupon nusxalari tayyorlanib, 1993-yil 1-noyabrda ular muomalaga chiqarilgan. Tajriba asosida 1994-yil 1-iyuldan so‘m yagona qonuniy to‘lov vositasi bo‘lgan.",
  "Rubl qadrining tushishi YaIM pasayishining oqibati, sababi emas; valyutaga jiddiy kirishish so‘m-kuponni kiritishdan oldin bo‘lgan."))

L.append(Q(49, 5, "Sabab-oqibat", "sabab_oqibat", "tahlil", ["37", "42", "34", "36"], "38–39",
  "Mustaqillik yillarida transport sohasidagi o‘zgarishlarning «maqsad → chora → keyingi qadam» zanjiri qaysi javobda to‘g‘ri?",
  "Xizmat sifatini oshirish → yangi idoralar, aksiyadorlik shakllari → 2004-yilda uyushma",
  "Xususiylashtirishni tugatish → «O‘zavtosanoat» tuzildi → 2004-yilda transport vazirligi",
  "Dengizga chiqish → Qo‘ng‘irot–Beynov yo‘li qurildi → 1998-yilda transport uyushmasi",
  "Avtomobilsozlikni rivojlantirish → «O‘zavtotrans» tuzildi → 2004-yilda Asaka zavodi", "A",
  "Transportning xizmat sifatini tubdan yaxshilash va boshqaruvni takomillashtirish maqsadida 1992–1994-yillarda yangi idoralar tuzilgan, korxonalar aksiyadorlik kompaniyalari, korporatsiyalar va boshqa shakllarga aylantirilgan. Keyingi qadamda, 2004-yilda, transport turlari faoliyatini muvofiqlashtirish uchun uyushma tashkil etilgan. Zanjirning har bir bo‘g‘ini darslik faktiga mos.",
  "«O‘zavtosanoat» avtomobilsozlikka oid; Qo‘ng‘irot–Beynov Rossiya bilan bog‘laydi; uyushma 1998-yilda emas, 2004-yilda tuzilgan; Asaka zavodi 1996-yilda ochilgan."))

L.append(Q(40, 5, "Sabab-oqibat", "sabab_oqibat", "tahlil", ["76", "72"], "45",
  "2010-yildan boshlangan intensiv bog‘dorchilik jarayonining bosqichlari qaysi javobda to‘g‘ri bog‘langan?",
  "Isroil texnologiyalari keltirildi → tomchilatib sug‘orish dasturi → 5,5 ming ga, Yevropaga eksport",
  "Ukraina va Polshadan ko‘chatlar → bog‘larni kengaytirish dasturi → 1,5 mln ga intensiv bog‘",
  "Ukraina va Polshadan ko‘chatlar → bog‘larni kengaytirish dasturi → 5,5 ming ga, Yevropaga eksport",
  "Ukraina va Polshadan ko‘chatlar → Andijon va Farg‘onada ekildi → Yevropadan meva importi", "C",
  "2010-yilda Ukraina va Polshadan pakana va yarim pakana ko‘chatlar keltirilib, asosan Toshkent va Samarqand viloyatlariga ekilgan. So‘ng bunday bog‘larni kengaytirish uchun chora-tadbirlar dasturi ishlab chiqilgan. Natijada 2017-yilga kelib 5,5 ming gektardan ortiq intensiv bog‘ barpo etilgan va mevalar Yevropaga ham eksport qilinmoqda.",
  "Isroil texnologiyasi paxtachilikdagi sug‘orishga oid; 1,5 mln ga — meliorativ holati yaxshilangan yerlar; ko‘chatlar Toshkent va Samarqandga ekilgan, mevalar esa eksport qilinadi."))

# xronologik (3)
L.append(Q(30, 5, "Xronologiya", "xronologik", "tahlil", ["57", "30", "41", "38", "71"], "38–39, 42, 44",
  "Xronologik tartibda joylashtiring: 1) Navoiy–Uchquduq–Nukus temir yo‘li qurila boshlandi; 2) Asakada qo‘shma korxona qurish shartnomasi tuzildi; 3) so‘m-kupon muomalaga kiritildi; 4) «Fermer xo‘jaliklari to‘g‘risida»gi qonun qabul qilindi; 5) Toshkent–Andijon–O‘sh magistralida qurilish boshlandi.",
  "2, 1, 3, 5, 4", "3, 2, 1, 5, 4", "2, 3, 5, 1, 4", "2, 3, 1, 5, 4", "D",
  "Voqealar turli soha bo‘yicha tarqoq berilgan, shuning uchun har birining yilini aniqlash kerak. Shartnoma 1992-yil avgustda, so‘m-kupon 1993-yil 1-noyabrda, Navoiy–Uchquduq–Nukus qurilishi 1994-yilda, magistraldagi qurilish 1996-yilda boshlangan. «Fermer xo‘jaliklari to‘g‘risida»gi qonun esa 1998-yilda qabul qilingan.",
  "Temir yo‘l qurilishini so‘m-kupondan oldin qo‘yish yoki 1996-yilgi magistral qurilishini 1994-yildan oldin qo‘yish — xato; so‘m-kupon 1992-yilgi shartnomadan keyin kiritilgan."))

L.append(Q(31, 5, "Xronologiya", "xronologik", "tahlil", ["21", "36", "41"], "37–39",
  "Kichik xususiylashtirish tugallangan yili transport sohasida qaysi ikki voqea yuz bergan?",
  "«O‘zbekiston havo yo‘llari» tuzildi; Toshkent–Andijon–O‘sh magistralida qurilish boshlandi",
  "«O‘zbekiston temir yo‘llari» kompaniyasi tuzildi; Navoiy–Uchquduq–Nukus qurilishi boshlandi",
  "«O‘zavtotrans» korporatsiyasi tuzildi; Navoiy–Uchquduq–Sultonzoda yo‘nalishi tugallandi",
  "Transport uyushmasi tuzildi; G‘uzor–Boysun–Qumqo‘rg‘on yo‘nalishi tugallandi", "B",
  "Avval sanani aniqlash kerak: kichik xususiylashtirish 1994-yilda tugallangan. Shu yili «O‘zbekiston temir yo‘llari» aksiyadorlik kompaniyasi tashkil etilgan va 1994–2001-yillarda qurilgan Navoiy–Uchquduq–Nukus temir yo‘li qurilishi boshlangan. Demak, ikki sohadagi voqealar bir yilga to‘g‘ri keladi.",
  "Havo yo‘llari 1992-yilda, magistral qurilishi 1996-yilda; «O‘zavtotrans» 1993-yilda, Sultonzoda yo‘nalishi 2001-yilda; uyushma 2004-yilda, G‘uzor yo‘nalishi 2007-yilda."))

L.append(Q(54, 5, "Xronologiya", "xronologik", "tahlil", ["50", "45", "46", "48", "54"], "39–41",
  "Xronologik tartibda joylashtiring: 1) G‘uzor–Boysun–Qumqo‘rg‘on yo‘nalishi qurib tamomlandi; 2) Hayraton–Mozori Sharif yo‘lining 75 km qismi qurib berildi; 3) Yunusobod yo‘nalishining birinchi qismi ishga tushdi; 4) «Afrosiyob» tijorat qatnovi boshlandi; 5) Boeing-787 Dreamliner keltirildi.",
  "3, 1, 4, 2, 5", "3, 1, 2, 4, 5", "1, 3, 2, 4, 5", "3, 2, 1, 4, 5", "B",
  "Har bir voqeaning yilini tiklash kerak: Yunusobod yo‘nalishi 2001-yil avgustda, G‘uzor–Boysun–Qumqo‘rg‘on 2007-yilda tamomlangan. Hayraton–Mozori Sharif yo‘li 2010-yilda qurib berilgan, «Afrosiyob» tijorat qatnovi 2011-yil oktabrda boshlangan. Dreamliner esa 2016-yilda keltirilgan.",
  "2010 va 2011-yillarni almashtirish yoki 2001 va 2007-yillar tartibini buzish — xato."))

# ziddiyat (3)
L.append(Q(87, 5, "Taqqoslash", "ziddiyat", "baholash", ["06", "30", "27", "32"], "36–38",
  "O‘quvchi fikrlari: 1) O‘zbekiston 1991–1993-yillarda rubl zonasida bo‘ldi; 2) so‘m-kupon kursi rublga teng edi; 3) so‘m-kupon joriy etilishi bilan islohotlarning birinchi bosqichi yakunlandi; 4) so‘m 1994-yil 1-iyuldan yagona qonuniy to‘lov vositasi bo‘ldi. Xato va uning sababi qaysi javobda?",
  "1-fikr: O‘zbekiston rubl zonasidan 1992-yilda, kupon nusxalari tayyorlanganda chiqqan",
  "2-fikr: so‘m-kupon kursi rubldan yuqori qilib belgilangan edi",
  "4-fikr: so‘m yagona to‘lov vositasi sifatida 1993-yil 1-noyabrdan joriy etilgan",
  "3-fikr: birinchi bosqich so‘m-kupon bilan emas, milliy valyuta kiritilishi bilan tugagan", "D",
  "Darslikka ko‘ra, birinchi bosqich mustaqillik kunidan milliy valyutani muomalaga kiritishgacha bo‘lgan vaqtni o‘z ichiga oladi. So‘m-kupon esa haqiqiy milliy valyutaga o‘tish uchun tajriba bo‘lgan oraliq pul edi. Demak, bosqich 1993-yil noyabrda emas, so‘m kiritilgan 1994-yil 1-iyulda yakunlangan; 3-fikr xato, qolganlari darslikka mos.",
  "Rubl zonasi 1991–1993-yillarni qamragan; so‘m-kupon kursi rublga teng bo‘lgan; 1993-yil 1-noyabr — so‘m-kupon sanasi, so‘mniki emas."))

L.append(Q(55, 5, "Taqqoslash", "ziddiyat", "baholash", ["58", "57"], "42",
  "Fikr: «1992-yil avgustda Toshkentda shartnomani «DAEWOO Motors» va «Avtoqishxo‘jmash» davlat konserni imzolagan, demak, qo‘shma korxonaning o‘zbek tomondagi ta’sischisi ham «Avtoqishxo‘jmash» bo‘lgan». Bu fikrdagi xato qaysi javobda to‘g‘ri ko‘rsatilgan?",
  "Shartnoma Toshkentda emas, Asakada imzolangani uchun ta’sischi Asaka shahri bo‘lgan",
  "Shartnoma 1996-yil iyulda imzolangan, 1992-yilda esa faqat muzokara boshlangan",
  "O‘zbek tomondan ta’sischi «SamAuto» bo‘lgan, «Avtoqishxo‘jmash» esa vositachi edi",
  "Imzolagan tomon ta’sischi bilan bir emas: o‘zbek ta’sischisi «O‘zavtosanoat» uyushmasi", "D",
  "Fikrda «imzoladi, demak ta’sischi» degan asossiz xulosa bor. Darslikka ko‘ra, shartnomani «Avtoqishxo‘jmash» konserni imzolagan, ammo korxona ta’sischilari etib «DAEWOO Motors» va «O‘zavtosanoat» uyushmasi teng, 50% dan ulush bilan belgilangan. Demak, xato faktlarda emas, ulardan chiqarilgan mantiqiy xulosada.",
  "Shartnoma haqiqatan 1992-yil avgustda Toshkentda imzolangan; 1996-yil iyul — korxona ochilgan sana; «SamAuto» 1999-yilda tashkil topgan."))

L.append(Q(64, 5, "Tushuncha", "ziddiyat", "baholash", ["14", "16"], "36",
  "O‘quvchi fikri: «Besh tamoyilga ko‘ra iqtisod siyosatga bo‘ysundirilishi, bozor iqtisodiyotiga esa bir yo‘la, tezkor o‘tilishi kerak edi». Fikr qaysi javobda to‘g‘ri tuzatilgan?",
  "Iqtisod siyosatdan ustun qo‘yilgan; bozorga bosqichma-bosqich, izchil o‘tish nazarda tutilgan",
  "Iqtisod siyosatdan ustun qo‘yilgan; bozorga o‘tish davlat ishtirokisiz kechishi kerak edi",
  "Iqtisod siyosatga bo‘ysundirilgan; lekin bozorga bosqichma-bosqich o‘tish nazarda tutilgan",
  "Iqtisod mafkuraga bo‘ysundirilgan; bozorga tez o‘tish uchun chek usuli tanlangan", "A",
  "Fikrda ikki xato bor. Birinchi tamoyilga ko‘ra iqtisod siyosatdan ustun, mafkuradan xoli bo‘lishi kerak edi; beshinchi tamoyil esa bozor iqtisodiyotiga bosqichma-bosqich, izchil o‘tishni talab qilgan. Ikki xatoni ham tuzatgan javobgina to‘g‘ri; ikkinchi tamoyil davlatni bosh islohotchi deb belgilagani uchun «davlat ishtirokisiz» degan tuzatish ham noto‘g‘ri.",
  "Ikkinchi tamoyilga ko‘ra davlat bosh islohotchi bo‘lgan; bitta xatoni tuzatib, ikkinchisini qoldirgan javob to‘liq emas; chek usulidan voz kechilgan."))

json.dump(L, open(P + "qism_yangi.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
import collections
print(len(L), collections.Counter(t["daraja"] for t in L), collections.Counter(t["ms_turi"] for t in L))
for t in L:
    if len(t["savol"]) > 300 or any(len(t[h]) > 120 for h in "ABCD"):
        print("UZUN", t["asl_id"], len(t["savol"]), [len(t[h]) for h in "ABCD"])
