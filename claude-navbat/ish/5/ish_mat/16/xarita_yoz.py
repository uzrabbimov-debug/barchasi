import json
P = "/opt/claude-navbat/ish/5/ish_mat/16/"
par = [
 {"p": "P1", "nom": "Tarixiy xotiraning tiklanishi (buyuk ajdodlar yubileylari, Amir Temur xotirasi)", "bet": "95–96"},
 {"p": "P2", "nom": "Inson xotirasi boqiy (2017–2018-yillarda atoqli insonlar xotirasini abadiylashtirish; Sharof Rashidov, Islom Karimov)", "bet": "96–98"},
 {"p": "P3", "nom": "Milliy urf-odatlar, qadriyatlar va an’analarning tiklanishi (xotira kunlari, Navro‘z, haj, hayitlar, diniy nashrlar, yubileylar)", "bet": "98–100"},
 {"p": "P4", "nom": "Ma’naviyat targ‘iboti (1994, 2006, 2017-yillardagi tuzilmalar)", "bet": "101"},
]
E = [
 ("Ma’naviy yangilanishsiz mustaqillikni har tomonlama mustahkamlab bo‘lmasligi sababli rahbariyat istiqlolning dastlabki paytidanoq tarixiy xotirani tiklash choralarini ko‘rdi", "sabab-oqibat", "A", "P1", "95"),
 ("1991-yil — Alisher Navoiy tavalludining 550 yilligi keng nishonlandi", "sana", "A", "P1", "95"),
 ("Navoiy yubileyi: Alisher Navoiy nomida Davlat mukofoti ta’sis etildi, Adabiyot institutiga Navoiy nomi berildi", "voqea", "B", "P1", "95"),
 ("Toshkentdagi Komsomol ko‘li bog‘iga Navoiy haykali o‘rnatildi, bog‘ Alisher Navoiy nomidagi O‘zbekiston Milliy bog‘i deb ataldi", "voqea", "B", "P1", "95"),
 ("1994-yil — hukumat qarori bilan Ulug‘bek yili, uning 600 yilligi nishonlandi", "sana", "A", "P1", "95"),
 ("Ulug‘bek 600 yilligining YuNESKO qarorgohi Parijda nishonlanishi — allomalar merosi umuminsoniy qadriyatga aylanganining nishonasi", "boglanish", "B", "P1", "95"),
 ("1996-yil — Amir Temur tavalludining 660 yilligi; Prezident farmoni bilan «Amir Temur yili»", "sana", "A", "P1", "95"),
 ("«Temur tuzuklari» bir necha tilda chop etildi, temuriylar davri yodgorliklari tiklanib, yozma adabiyotlar ilmiy muomalaga kiritildi", "voqea", "C", "P1", "95"),
 ("Toshkentda qisqa fursatda Temuriylar tarixi davlat muzeyi qurildi", "voqea", "B", "P1", "95"),
 ("Amir Temur haykali: 1993-yil Toshkentda, 1996-yil Samarqand va Shahrisabzda ochildi", "sana", "A", "P1", "96"),
 ("1996-yil Samarqand va Shahrisabz shaharlari «Amir Temur» ordeni bilan mukofotlandi", "voqea", "B", "P1", "96"),
 ("1998-yil oktabr — Farg‘onada Ahmad al-Farg‘oniy tavalludining 1200 yilligi", "sana", "B", "P1", "96"),
 ("1999-yil dekabr — hukumat qarori bilan Xorazmda Ogahiy tavalludining 190, Nukusda Ajiniyoz tavalludining 175 yilligi", "sana", "B", "P1", "96"),
 ("Islom olamining allomalari yubileylari: Imom Ismoil Buxoriy — 1225, Imom Abu Iso Termiziy — 1200 yillik", "raqam", "B", "P1", "96"),
 ("Mahmud Zamaxshariy — 920, Najmiddin Kubro — 850, Bahouddin Naqshbandiy — 675, Xoja Ahror Valiy — 600 yillik yubileylari", "raqam", "C", "P1", "96"),
 ("Vazirlar Mahkamasi qarorlari: Abu Mansur al-Moturidiy — 1130 yillik, Burhoniddin al-Marg‘inoniy — hijriy sana bo‘yicha 910 yillik", "hujjat", "C", "P3", "100"),
 ("2003-yil — Abduxoliq G‘ijduvoniy tavalludining 900 yilligi", "sana", "C", "P3", "100"),
 ("1997-yil — Xiva va Buxoro shaharlarining 2500 yillik yubileyi", "sana", "B", "P3", "100"),
 ("2002-yil — Termizning 2500 yillik va Shahrisabzning 2700 yillik yubileyi", "sana", "B", "P3", "100"),
 ("2003-yil — Nukusning 70 yilligi, shahar «Do‘stlik» ordeni bilan mukofotlandi", "sana", "C", "P3", "100"),
 ("2006-yil — Qarshining 2700 yilligi va Xorazm Ma’mun akademiyasining 1000 yilligi", "sana", "C", "P3", "100"),
 ("2007-yil — Samarqandning 2750 yillik va Marg‘ilonning 2000 yillik yubileyi", "sana", "B", "P3", "100"),
 ("2009-yil — Toshkent shahrining 2200 yilligi", "sana", "B", "P3", "100"),
 ("Sh. Mirziyoyev e’tibori bilan elu yurtga mehnati singgan insonlar hurmatini joyiga qo‘yish an’anasi: 2017–2018-yillarda yirik tadbirlar, ularning nomi bilan markazlar va ijodiy maktablar tashkil etildi", "boglanish", "A", "P2", "96–97"),
 ("Hudud — shaxs: Namangan — Is’hoqxon Ibrat, Xorazm — Komiljon Otaniyozov, Qoraqalpog‘iston — Ibroyim Yusupov", "shaxs", "B", "P2", "96"),
 ("Hudud — shaxs: Farg‘ona — Erkin Vohidov, Qashqadaryo — Abdulla Oripov, Andijon — Muhammad Yusuf", "shaxs", "B", "P2", "96"),
 ("Jizzaxda Hamid Olimjon va Zulfiya xotirasiga bag‘ishlangan yodgorlik majmuasi ochildi", "voqea", "B", "P2", "97"),
 ("Prezidentning 2017-yil 27-martdagi qarori — atoqli davlat arbobi va yozuvchi Sharof Rashidov tavalludining 100 yilligini nishonlash", "hujjat", "A", "P2", "97"),
 ("2017-yil 6-noyabr — Sharof Rashidov tug‘ilgan kuni Jizzaxda tantanali tadbir, Sh. Mirziyoyev nutq so‘zladi", "sana", "B", "P2", "97"),
 ("Islom Karimov respublika rahbarligiga kelgach Sharof Rashidovga nisbatan tuhmat va ta’qiblar to‘xtadi, uning pok nomi oqlandi", "sabab-oqibat", "A", "P2", "97"),
 ("1992-yil — Sharof Rashidov tavalludining 75 yilligi keng nishonlandi", "sana", "B", "P2", "97"),
 ("2016-yil — Sh. Mirziyoyev tashabbusi bilan Jizzax tumaniga Sharof Rashidov nomi berildi", "sana", "B", "P2", "97"),
 ("Prezidentning 2017-yil 25-yanvardagi qarori — Birinchi Prezident Islom Karimov xotirasini abadiylashtirish", "hujjat", "A", "P2", "97"),
 ("Islom Karimov haykallari: Toshkent — poytaxt, Samarqand — tug‘ilib o‘sgan shahri, Qarshi — birinchi rahbar bo‘lib ishlagan Qashqadaryo viloyati markazi", "boglanish", "A", "P2", "97"),
 ("Samarqandda dafn etilgan hududda yodgorlik majmuasi, Toshkentdagi Oqsaroy qarorgohida ilmiy-ma’rifiy yodgorlik majmuasi; ko‘cha va obyektlarga Islom Karimov nomi berildi", "voqea", "B", "P2", "98"),
 ("Prezident farmoni bilan 2018-yil 30-yanvarda Islom Karimov tavalludining 80 yilligi nishonlandi, 24-martda Samarqandda xalqaro konferensiya o‘tkazildi", "sana", "B", "P2", "98"),
 ("Milliy-ma’naviy merosni tiklash, yangilash, xalq ongiga yetkazish muhim vazifa sifatida kun tartibiga qo‘yildi", "tushuncha", "C", "P3", "98"),
 ("1999-yildan 9-may — «Xotira va qadrlash kuni»", "sana", "A", "P3", "98"),
 ("2001-yildan 31-avgust — «Qatag‘on qurbonlarini yod etish kuni»", "sana", "A", "P3", "98"),
 ("2017-yildan 2-sentabr — Birinchi Prezident Islom Karimov xotirasi kuni", "sana", "A", "P3", "98"),
 ("1991-yildan Prezident farmoniga ko‘ra 21-mart — Navro‘z umumxalq bayrami; Navro‘zning xalqqa qaytarilishi katta voqea", "sana", "A", "P3", "98"),
 ("1990-yil 2-iyun — «Musulmonlarning Saudiya Arabistoniga haj qilishi to‘g‘risida»gi farmon (O‘zbekiston hali sovetlar qaramog‘ida edi)", "hujjat", "A", "P3", "99"),
 ("Islom dini omilidan unumli foydalanish, uning boy ma’naviy va madaniy qadriyat sifatidagi imkoniyatlarini kengaytirish choralari", "tushuncha", "B", "P3", "99"),
 ("1992-yil 27-mart — «Ro‘za hayitini dam olish kuni deb e’lon qilish to‘g‘risida»gi farmon: Qurbon va Ramazon hayitlari dam olish kunlari", "hujjat", "A", "P3", "99"),
 ("«Islom nuri» haftanomasi va «Hidoyat» jurnali chiqa boshladi, diniy-axloqiy adabiyotlar chop etildi", "tashkilot", "B", "P3", "99"),
 ("Imom Buxoriyning to‘rt jildli, Imom Termiziyning bir jildli hadis kitoblari yuz minglab nusxada chop etildi", "raqam", "C", "P3", "99"),
 ("Qur’oni Karim sakkiz marta, jami bir million nusxada nashr etildi", "raqam", "B", "P3", "99"),
 ("1992-yil — Qur’on ilk bor Alouddin Mansur tomonidan o‘zbek tiliga tarjima qilindi (uch marta, jami 300 ming nusxa)", "voqea", "A", "P3", "99–100"),
 ("2004-yil — Toshkent Islom universitetida shayx Abdulaziz Mansur tarjimasida Qur’onning izohli nashri", "voqea", "B", "P3", "100"),
 ("Haj: sovet davrida 3–4 kishigina; mustaqillik yillarida hukumat yordamida, 2016-yilga qadar har yili 5000 dan ortiq fuqaro", "taqqoslash", "B", "P3", "100"),
 ("2017-yildan haj kvotasi 5200 dan 7200 nafarga ko‘paytirildi (Sh. Mirziyoyev tashabbusi; sabab — aholi soni va hajga istak bildirganlar soni oshgani)", "sabab-oqibat", "B", "P3", "100"),
 ("2016-yil — o‘zbek palovi YuNESKOning nomoddiy madaniy meros ro‘yxatiga kiritildi", "sana", "B", "P3", "99"),
 ("Qadriyatlarning tiklanishi bir kunlik emas, izchil jarayon; VM qarorlari (Moturidiy, Marg‘inoniy) shu fikrning isboti", "tushuncha", "C", "P3", "100"),
 ("1994-yil — Prezident qarori bilan «Ma’naviyat va ma’rifat» jamoatchilik markazi tashkil etildi", "tashkilot", "A", "P4", "101"),
 ("2006-yil 25-avgust qarori — milliy g‘oya targ‘iboti samaradorligini oshirish uchun Respublika Ma’naviyat va ma’rifat kengashi tarkibida Respublika Ma’naviyat targ‘ibot markazi va Milliy g‘oya va mafkura ilmiy-amaliy markazi tuzildi", "hujjat", "A", "P4", "101"),
 ("2006-yil tizimi: Bosh vazir — Kengash raisi, hokimlar — viloyat hududiy kengashlari raislari", "tushuncha", "B", "P4", "101"),
 ("Dunyodagi murakkab va tahlikali vaziyat sohani tanqidiy baholab, zamon talablari asosida takomillashtirishni taqozo etdi → 2017-yilgi qaror", "sabab-oqibat", "A", "P4", "101"),
 ("2017-yil 28-iyul qarori — ikki markaz birlashtirilib, negizida Respublika Ma’naviyat va ma’rifat markazi qayta tashkil etildi", "hujjat", "A", "P4", "101"),
 ("2017-yildan Respublika Ma’naviyat va ma’rifat kengashiga Prezident raislik qiladi", "tushuncha", "B", "P4", "101"),
 ("Ma’naviyat targ‘iboti tizimining bosqichlari: 1994 (jamoatchilik markazi) → 2006 (ikki markaz) → 2017 (yagona markaz)", "bosqich", "B", "P4", "101"),
 ("Taqqoslash: 1990-yillarda asosan buyuk ajdodlar (Navoiy, Ulug‘bek, Temur, allomalar) yubileylari; 2017–2018-yillarda elu yurtga mehnati singgan yaqin o‘tmish arboblari xotirasi abadiylashtirildi", "taqqoslash", "B", "P1", "95–97"),
 ("Diniy qadriyatlarni tiklash bosqichlari: 1990 haj farmoni → 1992 hayitlar va Qur’on tarjimasi → 2004 izohli nashr → 2017 haj kvotasi", "bosqich", "B", "P3", "99–100"),
]
el = []
for i, (nom, toifa, m, p, bet) in enumerate(E, 1):
    el.append({"id": f"E16-{i:02d}", "nom": nom, "toifa": toifa, "muhimlik": m, "paragraf": p, "bet": bet,
               "testga_yaroqli": True, "istisno": None})
konf = [
 {"masala": "Mavzu raqamlanishi", "darslik": "Darslikda bu — VII bobning 15-mavzusi (95–101-betlar)",
  "qollanma_yoki_hozirgi": "Test bazasida trd_11_016 (16-mavzu) kodi bilan berilgan; qo‘llanmada ham «15-mavzu»",
  "holat": "hal qilindi: mazmun darslikning 15-mavzusiga to‘liq mos, faqat raqamlash farqi"},
 {"masala": "Asl testlardagi manba_bet", "darslik": "Material 95–101-betlarda; masalan, Navoiy yubileyi 95-bet, xotira kunlari 98-bet, shahar yubileylari 100-bet",
  "qollanma_yoki_hozirgi": "Asl testlarda betlar ko‘p hollarda 1 betga siljigan (94, 95, 96 …)",
  "holat": "hal qilindi: barcha manba_bet darslik.txt dagi [bet N] belgilari bo‘yicha qayta aniqlandi"},
 {"masala": "Sharof Rashidov 75 yilligining sanasi", "darslik": "Faqat «1992-yil» deb berilgan (97-bet)",
  "qollanma_yoki_hozirgi": "Qo‘llanma xronologiyasida «1992-yil 27-mart» qatoriga hayit farmoni bilan birga yozilgan — bu aniq kun degan noto‘g‘ri tasavvur uyg‘otishi mumkin",
  "holat": "hal qilindi: savollarda faqat yil (1992) ishlatildi"},
 {"masala": "Toshkent Islom universiteti", "darslik": "2004-yilda Qur’onning izohli nashri Toshkent Islom universitetida tayyorlangan",
  "qollanma_yoki_hozirgi": "Keyinchalik oliy islom ta’limi muassasalari qayta tashkil etilgan (O‘zbekiston xalqaro islom akademiyasi tuzilgan) — rasmiy manba bilan tekshirilmagan",
  "holat": "rasmiy manba bilan tekshirilmagan; savollarda 2004-yildagi nom ishlatildi"},
 {"masala": "Haj kvotasi", "darslik": "2017-yildan 5200 dan 7200 nafarga ko‘paytirildi",
  "qollanma_yoki_hozirgi": "Keyingi yillarda kvota miqdori o‘zgargan bo‘lishi mumkin",
  "holat": "rasmiy manba bilan tekshirilmagan; savollarda «2017-yildan» deb vaqt ko‘rsatildi"},
 {"masala": "Respublika Ma’naviyat va ma’rifat markazi", "darslik": "2017-yil 28-iyuldagi qaror bilan qayta tashkil etilgan, Kengashga Prezident raislik qiladi",
  "qollanma_yoki_hozirgi": "Darslikdan keyin ma’naviyat sohasidagi tuzilmalar yana qayta tashkil etilgan bo‘lishi mumkin",
  "holat": "rasmiy manba bilan tekshirilmagan; savollarda 2017-yilgi qaror holati so‘raladi"},
]
xar = {"mavzu_kodi": "trd_11_016", "mavzu": "O‘zbekistonda ma’naviy va tarixiy merosning tiklanishi",
       "manba": "Darslik: N. Jo‘rayev, A. Zamonov, 11-sinf, 2018, VII bob, 15-mavzu, 95–101-betlar; UZZEHN qo‘llanmasi (15-mavzu)",
       "paragraflar": par, "elementlar": el, "manba_konflikt": konf, "qoshimcha_bank": [],
       "mavzu_xulosa": {"dastlabki_muammolar": "", "hal_etilmagan": ""}}
if __name__ == "__main__":
    import os
    if os.path.exists(P + "xarita.json"):
        old = json.load(open(P + "xarita.json"))
        xar["qoshimcha_bank"] = old.get("qoshimcha_bank", [])
        xar["mavzu_xulosa"] = old.get("mavzu_xulosa", xar["mavzu_xulosa"])
        oi = {e["id"]: e.get("istisno") for e in old["elementlar"]}
        for e in xar["elementlar"]:
            e["istisno"] = oi.get(e["id"])
    json.dump(xar, open(P + "xarita.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(el), "element")
