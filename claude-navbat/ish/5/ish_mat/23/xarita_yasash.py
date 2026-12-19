#!/usr/bin/env python3
"""23-mavzu bilim xaritasi → xarita.json (qamrov/istisno keyin yig.py da to‘ldiriladi)"""
import json, os
P = os.path.dirname(os.path.abspath(__file__))
paragraflar = [
 {"p": "P1", "nom": "Mustaqil Davlatlar Hamdo‘stligi (tashkil topishi, tuzilmalari, qoidalari, tarkibi)", "bet": "136–137"},
 {"p": "P2", "nom": "Yodda tuting: «Turkiston – umumiy uyimiz» g‘oyasi", "bet": "137"},
 {"p": "P3", "nom": "Xalqaro moliyaviy tashkilotlar bilan aloqalar", "bet": "137–138"},
 {"p": "P4", "nom": "O‘zbekistonning Shanxay Hamkorlik Tashkiloti bilan aloqalari (tarixi, hujjatlari, kengayishi)", "bet": "138–140"},
 {"p": "P5", "nom": "ShHTning oliy organlari va bosh kotiblari", "bet": "139"},
 {"p": "P6", "nom": "Savol va topshiriqlar", "bet": "140"},
]
E = [
 ("01", "Sovet davridagi markazlashgan ma’muriy-buyruqbozlik usuli va mustabid siyosat respublikalarni iqtisodiy o‘zaro qaramlikka solgan → inqirozdan chiqishning birdan-bir yo‘li «bir yoqadan bosh chiqarib» harakat qilish → O‘zbekiston MDH g‘oyasini qo‘llab-quvvatladi", "sabab-oqibat", "A", "P1", "136"),
 ("02", "MDH mamlakatlari bilan teng manfaatli aloqalarni mustahkamlash — O‘zbekiston tashqi siyosatining diqqat markazida", "tushuncha", "B", "P1", "136"),
 ("03", "1991-yil 8-dekabr — Minskda Belorus, Rossiya va Ukraina rahbarlari MDHga asos soldi", "sana", "A", "P1", "136"),
 ("04", "1991-yil 21-dekabr — Almatida 11 davlat (jumladan O‘zbekiston) rahbarlari MDHga a’zo bo‘lib kirdi", "sana", "A", "P1", "136"),
 ("05", "MDH — ixtiyoriy iqtisodiy uyushma; tashkil topishi XX asrning muhim voqealaridan biri", "tushuncha", "B", "P1", "136"),
 ("06", "MDH hujjatlari iqtisodiy, madaniy, harbiy va boshqa aloqalarni mustaqil davlatlararo munosabatlar tarzida davom ettirishga qaratilgan", "tushuncha", "B", "P1", "136"),
 ("07", "1993-yil yanvar — Minskda davlat boshliqlari Kengashida MDH Nizomi qabul qilindi", "hujjat", "A", "P1", "136"),
 ("08", "1993-yil dekabr — Ashxabodda Gruziya MDHga qabul qilindi, tarkib 12 davlatga yetdi", "voqea", "A", "P1", "136"),
 ("09", "1994-yil oktabr — Moskvada Davlatlararo iqtisodiy qo‘mita (DIQ) tuzildi, shtab-kvartirasi Moskva", "tashkilot", "B", "P1", "136"),
 ("10", "1996-yil — MDH bayrog‘i qabul qilindi", "sana", "C", "P1", "136–137"),
 ("11", "MDH raisi lavozimi navbat bilan bir davlat rahbaridan keyingisiga o‘tadi", "tushuncha", "B", "P1", "137"),
 ("12", "MDH a’zolarining majburiyatlari: suverenitetni o‘zaro tan olish va hurmat qilish, teng huquqlilik, ichki ishlarga aralashmaslik, iqtisodiy kuch va boshqa tazyiqdan voz kechish", "tushuncha", "A", "P1", "137"),
 ("13", "2004-yil sentabr — Ostona sammitida terrorizmga qarshi kurash bo‘yicha MDH «Xavfsizlik Kengashi»ni tuzish qarori", "voqea", "B", "P1", "137"),
 ("14", "2005-yil avgust — Turkmaniston rasmiy a’zolikdan chiqib, MDHda kuzatuvchi maqomini oldi", "voqea", "A", "P1", "137"),
 ("15", "Gruziya: 2008-yil avgust — chiqish istagi; 2009-yil avgustdan a’zolik maqomi to‘xtatildi", "voqea", "A", "P1", "137"),
 ("16", "Darslik (2018) bo‘yicha MDH tarkibi: 10 a’zo (Rossiya, Ukraina, Belorus, Qozog‘iston, O‘zbekiston, Qirg‘iziston, Tojikiston, Ozarbayjon, Armaniston, Moldova) va kuzatuvchi Turkmaniston", "raqam", "B", "P1", "137"),
 ("17", "MDH tarkibi o‘zgarishi: 11 → 12 (Gruziya) → Turkmaniston kuzatuvchi → Gruziya chiqdi → 10 a’zo", "boglanish", "B", "P1", "136–137"),
 ("18", "«Turkiston – umumiy uyimiz» g‘oyasi — Islom Karimov; o‘zbek, qozoq, qirg‘iz, qoraqalpoq, tojik, turkman va mintaqadagi barcha xalqlarning qadimiy aloqalarini yangi sharoitda mustahkamlash", "tushuncha", "A", "P2", "137"),
 ("19", "Xalqaro moliyaviy institutlar bilan hamkorlikning kengayishi — har qanday davlat iqtisodiy taraqqiyotining asosi; O‘zbekiston uni yangi bosqichga ko‘tarish tashabbusi bilan chiqmoqda", "tushuncha", "B", "P3", "137"),
 ("20", "Hamkorlik ikki tomon uchun manfaatli: tinchlik va barqarorlik, katta ishlab chiqarish salohiyati, boy xomashyo va yerosti boyliklari, yuksak intellektual salohiyat", "sabab-oqibat", "B", "P3", "137–138"),
 ("21", "O‘zbekiston rahbari Jahon banki, Xalqaro valuta fondi va boshqa moliyaviy muassasalar bilan to‘g‘ridan-to‘g‘ri muloqotni yo‘lga qo‘ymoqda", "tashkilot", "A", "P3", "138"),
 ("22", "ShHT — submintaqaviy xalqaro tashkilot, Yevroosiyo hududining 61 foizini egallaydi", "tushuncha", "B", "P4", "138"),
 ("23", "ShHTning rasmiy tillari — rus va xitoy tillari", "tushuncha", "C", "P4", "138"),
 ("24", "ShHT ramzi — markazida tashkilot gerbi joylashgan oq bayroq", "tushuncha", "C", "P4", "138"),
 ("25", "ShHT shtab-kvartirasi — Pekin", "tashkilot", "B", "P4", "138"),
 ("26", "1996-yil 26-aprel — Shanxayda Xitoy, Rossiya, Qozog‘iston, Qirg‘iziston, Tojikiston chegara hududlarida harbiy sohada ishonch shartnomasini imzoladi → «Shanxay beshligi»", "sana", "A", "P4", "138"),
 ("27", "1997–1999-yillar — Moskva, Almati, Bishkek sammitlarida «Shanxay beshligi» mustahkamlandi, hamkorlik yangi bosqichga ko‘tarildi", "voqea", "C", "P4", "138"),
 ("28", "2000-yil — Dushanbe sammitida O‘zbekiston birinchi marta kuzatuvchi sifatida qatnashdi", "sana", "A", "P4", "138"),
 ("29", "2001-yil — Xitoydagi sammitda Islom Karimov O‘zbekistonning «Shanxay forumi»ga to‘la huquqli a’zo bo‘lishi haqidagi Bayonotni imzoladi", "sana", "A", "P4", "138"),
 ("30", "O‘zbekistonning qo‘shilishi munosabati bilan «Shanxay forumi» nomi «Shanxay Hamkorlik Tashkiloti – ShHT» deb o‘zgartirildi", "sabab-oqibat", "A", "P4", "138"),
 ("31", "2001-yil sammit hujjatlari: «ShHTni tuzish to‘g‘risida»gi deklaratsiya va terrorchilik, ayirmachilik, ekstremizmga qarshi kurash to‘g‘risida Shanxay konvensiyasi", "hujjat", "A", "P4", "138"),
 ("32", "2002-yil Sankt-Peterburg sammiti: rahbarlar deklaratsiyasi, ShHT Xartiyasi, Mintaqaviy antiterror tuzilmasi (MATT) haqidagi Bitim", "hujjat", "A", "P4", "138, 140"),
 ("33", "2003-yil Moskva sammiti: oliy organlar haqidagi Nizomlar tasdiqlandi, gerb va bayroq qabul qilindi", "hujjat", "B", "P4", "140"),
 ("34", "2003-yil Pekin sammiti: 20 yilga mo‘ljallangan savdo-iqtisodiy hamkorlik dasturi", "hujjat", "B", "P4", "140"),
 ("35", "2004-yil Toshkent sammiti: savdo-iqtisodiy hamkorlikni rivojlantirishga alohida e’tibor", "voqea", "B", "P4", "140"),
 ("36", "2005-yil — Hindiston, Eron, Pokistonga kuzatuvchi maqomi → tashkilot geografik kengaydi, xalqaro mavqeyi yuksaldi", "sabab-oqibat", "A", "P4", "140"),
 ("37", "Afg‘oniston va Mo‘g‘uliston — kuzatuvchi; Turkiya — muloqot bo‘yicha sherik", "voqea", "B", "P4", "140"),
 ("38", "2016-yil Toshkent sammiti — Hindiston va Pokistonning a’zolik yo‘lidagi majburiyatlari to‘g‘risidagi memorandumlar", "voqea", "A", "P4", "140"),
 ("39", "2017-yil Ostona sammiti — Hindiston va Pokiston ShHTga a’zo qilib qabul qilindi", "voqea", "A", "P4", "140"),
 ("40", "2017-yil iyun, Ostona — Sh. Mirziyoyev nutqi: Afg‘onistondagi vaziyatni yaxshilash, yoshlarni yot g‘oyalardan asrash, zamonaviy ta’lim-tarbiya, komil inson bo‘lib yetishida davlatlararo hamkorlik", "voqea", "A", "P4", "140"),
 ("41", "Tartibga ko‘ra 2017-yildan ShHTga raislik Xitoy Xalq Respublikasiga o‘tdi", "voqea", "C", "P4", "140"),
 ("42", "ShHT oliy organlari: Davlat boshliqlari Kengashi, Hukumat boshliqlari Kengashi, Tashqi ishlar vazirlari Kengashi, Milliy muvofiqlashtiruvchilar Kengashi, Vazirlar va (yoki) idoralar rahbarlari Yig‘ilishi, MATT, Kotibiyat", "tashkilot", "B", "P5", "139"),
 ("43", "ShHT organlarining boshlanish sanalari: Vazirlar va idoralar rahbarlari Yig‘ilishi — 2000; Tashqi ishlar vazirlari Kengashi va MATT — 2002; Kotibiyat — 2004-yil yanvar", "sana", "C", "P5", "139"),
 ("44", "2007-yil 1-yanvardan ShHT bosh kotibi lavozimi joriy etildi; birinchi bosh kotib — Bulat Nurgaliyev (Qozog‘iston)", "shaxs", "B", "P5", "139"),
 ("45", "2016-yildan ShHT bosh kotibi — Rashid Alimov (Tojikiston)", "shaxs", "C", "P5", "139"),
 ("46", "O‘zbekistonning ShHTdagi yo‘li: 2000 kuzatuvchi → 2001 to‘la a’zo → 2004 va 2016-yillarda Toshkent sammitlari", "bosqich", "A", "P4", "138, 140"),
 ("47", "Hindiston va Pokistonning a’zolik bosqichlari: 2005 kuzatuvchi → 2016 memorandum → 2017 a’zo", "bosqich", "B", "P4", "140"),
 ("48", "Terrorizmga qarshi tuzilmalar taqqoslanishi: MDH «Xavfsizlik Kengashi» (2004, Ostona) va ShHT MATT (2002, Sankt-Peterburg bitimi)", "taqqoslash", "B", "P1", "137–140"),
 ("49", "O‘zbekistonning MDH va ShHTdagi o‘rni taqqoslanishi: MDHga tashkil topish paytida (1991) a’zo bo‘lgan; «Shanxay beshligi»ga kirmagan, keyin kuzatuvchi va a’zo bo‘lgan", "taqqoslash", "B", "P4", "136–138"),
 ("50", "O‘zbek xalqining yuksak intellektual salohiyati, bunyodkorlik qudrati va umumbashariy manfaatlarga mos turmush tarzini qurishga qodirligi haqidagi umumiy baho", "tushuncha", "C", "P3", "137–138"),
]
yaroqsiz = {"50": "Umumiy baho gapi — tekshirib bo‘lmaydigan fikr"}
el = []
for i, nom, toifa, m, p, bet in E:
    el.append({"id": f"E23-{i}", "nom": nom, "toifa": toifa, "muhimlik": m, "paragraf": p, "bet": bet,
               "testga_yaroqli": i not in yaroqsiz, "istisno": yaroqsiz.get(i)})
konf = [
 {"masala": "MDH tarkibi «bugungi kunda»", "darslik": "10 a’zo (shu jumladan Ukraina) va kuzatuvchi Turkmaniston (2018)",
  "qollanma_yoki_hozirgi": "Ukraina 2018-yildan MDH organlaridagi ishtirokini to‘xtatib, chiqish jarayonini boshlagan; Turkmanistonning maqomi rasmiy hujjatlarda «assotsiatsiyalangan a’zo» deb ham yuritiladi",
  "holat": "rasmiy manba bilan tekshirilmagan; savollarda «darslik yozilgan 2018-yil holati» deb vaqt aniq ko‘rsatildi"},
 {"masala": "ShHT tarkibi va kuzatuvchilari", "darslik": "2017-yilgacha: 8 a’zo; kuzatuvchilar — Eron, Afg‘oniston, Mo‘g‘uliston; muloqot sherigi — Turkiya",
  "qollanma_yoki_hozirgi": "Keyinchalik Eron (2023) va Belarus (2024) a’zo bo‘lgan; Belarus 2015-yildan kuzatuvchi bo‘lgan, darslikda tilga olinmagan",
  "holat": "rasmiy manba bilan tekshirilmagan; savollarda «darslikda nomi keltirilgan davlatlar» va 2017–2018-yil holati bilan cheklandi"},
 {"masala": "ShHT bosh kotibi", "darslik": "2016-yildan Rashid Alimov (Tojikiston) faoliyat ko‘rsatmoqda",
  "qollanma_yoki_hozirgi": "Keyingi yillarda bosh kotiblar almashgan (2019-yildan Vladimir Norov — O‘zbekiston vakili va boshqalar)",
  "holat": "rasmiy manba bilan tekshirilmagan; savollarda «2016-yildan» shaklida, hozirgi holat so‘ralmaydi"},
 {"masala": "Qozog‘iston poytaxti nomi", "darslik": "Ostona (2004 va 2017-yillardagi sammitlar)",
  "qollanma_yoki_hozirgi": "2019–2022-yillarda Nur-Sulton deb atalgan, keyin yana Astana (o‘zbekcha — Ostona)",
  "holat": "rasmiy manba bilan tekshirilmagan; savollarda darslikdagi «Ostona» nomi ishlatildi"},
 {"masala": "ShHT bayrog‘ining qabul qilinishi", "darslik": "Bir joyda ShHT ramzi oq bayroq deyiladi; 140-betda gerb va bayroq 2003-yil Moskva sammitida qabul qilingani aytiladi",
  "qollanma_yoki_hozirgi": "Qo‘llanma darslikka mos",
  "holat": "hal qilindi: ziddiyat yo‘q, ikkala ma’lumot birga ishlatildi"},
 {"masala": "Asl testlarda manba betlari", "darslik": "Mavzu 136–140-betlarda; MDH 2004–2009 voqealari 137-betda, 2003–2017 ShHT voqealari 140-betda, organlar 139-betda",
  "qollanma_yoki_hozirgi": "Asl testlarda 135, 136, 138 kabi betlar ko‘pincha noto‘g‘ri",
  "holat": "hal qilindi: betlar darslik.txt dagi [bet N] belgilari bo‘yicha qayta belgilandi"},
]
x = {"mavzu_kodi": "trd_11_023", "mavzu": "O‘zbekistonning mintaqaviy tashkilotlar doirasida ko‘ptomonlama hamkorligi",
     "paragraflar": paragraflar, "elementlar": el, "manba_konflikt": konf, "qoshimcha_bank": [],
     "mavzu_xulosa": {"dastlabki_muammolar": "", "hal_etilmagan": ""}}
if os.path.exists(f"{P}/xarita.json"):
    old = json.load(open(f"{P}/xarita.json", encoding="utf-8"))
    x["qoshimcha_bank"] = old.get("qoshimcha_bank", []); x["mavzu_xulosa"] = old.get("mavzu_xulosa", x["mavzu_xulosa"])
    oi = {e["id"]: e for e in old["elementlar"]}
    for e in el:
        if e["id"] in oi and e["testga_yaroqli"]:
            e["istisno"] = oi[e["id"]].get("istisno")
json.dump(x, open(f"{P}/xarita.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(el), "element")
