import json
P = "/opt/claude-navbat/ish/5/ish_mat/02/"
paragraflar = [
 {"p": "P1", "nom": "Mustaqillik Deklaratsiyasining qabul qilinishi", "bet": "5"},
 {"p": "P2", "nom": "Mustaqillik uchun harakatlarning faollashishi (1991-yil avgust–sentabr)", "bet": "5–8"},
 {"p": "P3", "nom": "O‘zbekiston Respublikasi Konstitutsiyasining qabul qilinishi", "bet": "8–9"},
 {"p": "P4", "nom": "Davlat ramzlarining qabul qilinishi", "bet": "9–10"},
 {"p": "P5", "nom": "Atamalar izohi va mavzu bo‘yicha umumlashma (bog‘lanishlar)", "bet": "5–10"},
]
E = [
 ("1990-yil 20-iyun — O‘zbekiston SSR Oliy Kengashining II sessiyasida Mustaqillik Deklaratsiyasi qabul qilindi", "sana", "A", "P1", "5"),
 ("Deklaratsiya asoslari: xalqaro huquq qoidalari, umumbashariy qadriyatlar, demokratiya prinsiplari; «O‘zbekiston SSRning davlat mustaqilligini e’lon qiladi»", "hujjat", "A", "P1", "5"),
 ("Deklaratsiya ahamiyati: mustaqillik uchun dastlabki qadam, kurashning yangi bosqichini boshlab berdi", "sabab-oqibat", "A", "P1", "5"),
 ("Deputatlar Deklaratsiyani moddama-modda muhokama qildi; har bir millat o‘z taqdirini o‘zi belgilashi Deklaratsiya bilan kafolatlanishi ta’kidlandi", "voqea", "B", "P1", "5"),
 ("Deklaratsiyada o‘zbek xalqining davlat qurilishi va madaniy taraqqiyot borasidagi boy tarixiy tajribasi va an’analari hisobga olindi", "hujjat", "B", "P1", "5"),
 ("Deklaratsiya kirish qismi (manba parchasi): o‘z taqdirini o‘zi belgilash huquqini ta’minlash — oliy maqsad; tarixiy tajriba va an’analar", "hujjat", "C", "P1", "5"),
 ("1991-yil 19–21-avgust — Sovet Ittifoqida davlat to‘ntarishi, favqulodda holat joriy etildi", "voqea", "A", "P2", "5–6"),
 ("GKChP — Favqulodda holat davlat komiteti; hokimiyat uning qo‘liga o‘tdi", "tashkilot", "A", "P2", "6"),
 ("GKChP maqsadi — Ittifoq xalqlarining mustaqillikni qo‘lga kiritishiga yo‘l qo‘ymaslik", "sabab-oqibat", "A", "P2", "6"),
 ("1991-yil 21-avgust qo‘shma majlis ishtirokchilari: Oliy Kengash Rayosati, O‘zbekiston KP MK, Prezident huzuridagi Vazirlar Mahkamasi", "tashkilot", "B", "P2", "6"),
 ("21-avgust qarori: SSSR GKChPning O‘zbekiston SSR Konstitutsiyasi va qonunlariga zid hujjatlari O‘zbekiston hududida amal qilmaydi", "hujjat", "A", "P2", "6"),
 ("1991-yil 25-avgust — O‘zbekiston SSR Prezidenti farmoni («to‘la mustaqillik yo‘lida tamal toshi»): respublika IIV va DXK O‘zbekiston SSR tasarrufiga olindi", "hujjat", "A", "P2", "6"),
 ("25-avgust farmoni: respublikadagi SSSR IIV ichki qo‘shinlari bevosita O‘zbekiston SSR Prezidentiga bo‘ysundirildi", "hujjat", "B", "P2", "6"),
 ("25-avgust farmoni: Oliy Kengash Rayosatiga mustaqillik to‘g‘risidagi qonun loyihasini tayyorlab, navbatdan tashqari sessiyaga taqdim etish taklif qilindi", "hujjat", "B", "P2", "6"),
 ("1991-yil 26-avgust — Oliy Kengash qonun loyihasini tayyorlash va 31-avgustda sessiya chaqirishga qaror qildi", "voqea", "B", "P2", "6"),
 ("1991-yil 28-avgust — O‘zbekiston KP MK va Markaziy nazorat qo‘mitasining qo‘shma Plenumi: KPSS MQ bilan aloqani to‘xtatish, KPSS tashkilotlaridan chiqish, vakillarni chaqirib olish", "voqea", "B", "P2", "6"),
 ("1991-yil avgust qarorlarining ketma-ketligi: 21 → 25 → 26 → 28 → 31-avgust", "boglanish", "A", "P2", "6–7"),
 ("1991-yil 31-avgust — XII chaqiriq Oliy Kengashining navbatdan tashqari VI sessiyasi; davlat mustaqilligi e’lon qilindi", "sana", "A", "P2", "7"),
 ("Islom Karimov nutqi: Ittifoqdagi voqealar O‘zbekiston taqdiriga bevosita daxldorligini asosladi, mustaqillikni e’lon qilib, uni «Mustaqillik asoslari to‘g‘risida»gi Konstitutsiyaviy qonun bilan mustahkamlashni taklif qildi", "shaxs", "A", "P2", "7"),
 ("Moddama-modda muhokamadan so‘ng «O‘zbekiston Respublikasining davlat mustaqilligi asoslari to‘g‘risida»gi qonun qabul qilindi", "hujjat", "A", "P2", "7"),
 ("Qonundan so‘ng «Davlat mustaqilligi to‘g‘risidagi Oliy Kengash Bayonoti» qabul qilindi", "hujjat", "B", "P2", "7"),
 ("Davlat mustaqilligi asoslari to‘g‘risidagi qonun 17 moddadan iborat", "raqam", "B", "P2", "7"),
 ("Qonun ahamiyati: O‘zbekistonning huquqiy holati tubdan o‘zgardi, suveren respublikaning asosiy belgilari aniqlandi", "sabab-oqibat", "A", "P2", "7–8"),
 ("«Davlat mustaqilligini e’lon qilish to‘g‘risida»gi qaror: Bayonot tasdiqlandi, respublika bundan buyon O‘zbekiston Respublikasi deb ataladi", "hujjat", "A", "P2", "7"),
 ("1-sentabr — Mustaqillik kuni; 1991-yildan bayram va dam olish kuni", "sana", "A", "P2", "7"),
 ("1991-yil 5-sentabr — Toshkentdagi Lenin nomidagi maydonni Mustaqillik maydoni deb nomlash farmoni", "sana", "B", "P2", "8"),
 ("1991-yil 6-sentabr — «Mudofaa ishlari vazirligini tuzish to‘g‘risida»gi Prezident farmoni", "sana", "B", "P2", "8"),
 ("Sabab-oqibat zanjiri: GKChP to‘ntarishi → respublika javob choralari (21–28-avgust) → 31-avgustda mustaqillik e’loni", "sabab-oqibat", "A", "P2", "5–7"),
 ("Konstitutsiya zarurati: mustaqillik va suverenitetni Konstitutsiya asosida mustahkamlash", "sabab-oqibat", "A", "P3", "8"),
 ("1990-yil mart — yangi Konstitutsiya g‘oyasini Islom Karimov ilgari surdi", "sana", "B", "P3", "8"),
 ("1990-yil 20-iyun II sessiya: yangi Konstitutsiya lozim degan xulosa; Islom Karimov boshchiligida 64 kishilik Konstitutsiya komissiyasi", "tashkilot", "A", "P3", "8"),
 ("Komissiya tarkibi: deputatlar, Qoraqalpog‘iston va viloyatlar vakillari, davlat, jamoat tashkilotlari va xo‘jaliklar rahbarlari, olimlar, mutaxassislar", "tashkilot", "B", "P3", "8"),
 ("Konstitutsiyaviy komissiya 2,5 yil ishladi", "raqam", "C", "P3", "8"),
 ("1991-yil oktabr–noyabr — dastlabki variant: muqaddima, olti bo‘lim, 158 modda; mukammal emas edi", "bosqich", "B", "P3", "8"),
 ("1992-yil bahori — 149 moddali ikkinchi variant", "bosqich", "B", "P3", "9"),
 ("1992-yil kuzi — loyiha umumxalq muhokamasi uchun 2-marta matbuotda e’lon qilindi; 6 mingdan ortiq taklif va mulohaza", "bosqich", "B", "P3", "9"),
 ("1992-yil 8-dekabr — XII chaqiriq Oliy Kengashning XI sessiyasida Konstitutsiya qabul qilindi", "sana", "A", "P3", "9"),
 ("XI sessiyada deputatlar loyihaga 80 ga yaqin o‘zgartirish, qo‘shimcha va aniqlik kiritdi", "raqam", "C", "P3", "9"),
 ("«Konstitutsiya qabul qilingan kunni umumxalq bayrami deb e’lon qilish to‘g‘risida»gi qonun", "hujjat", "B", "P3", "9"),
 ("1992-yilgi Konstitutsiya tuzilishi: 6 bo‘lim, 26 bob, 128 modda", "raqam", "A", "P3", "9"),
 ("Konstitutsiya Mustaqillik Deklaratsiyasi va davlat mustaqilligi asoslari qonunidagi tamoyil va g‘oyalarni to‘la mujassamlashtirdi", "boglanish", "A", "P3", "9"),
 ("Konstitutsiya yaratilish bosqichlari ketma-ketligi (g‘oya → komissiya → 158 → 149 → muhokama → qabul)", "bosqich", "A", "P3", "8–9"),
 ("1991-yil 15-fevral — «O‘zbekistonning davlat ramzlari to‘g‘risida» qaror: Deklaratsiyaga amal qilib, Konstitutsiya komissiyasiga bayroq, gerb, madhiya takliflari va Nizomlarni tayyorlash topshirildi", "hujjat", "A", "P4", "9"),
 ("Komissiya respublika jamoatchiligi va deputatlarning fikrlariga tayanib ish ko‘rishi belgilandi", "hujjat", "C", "P4", "9"),
 ("Mustaqillik e’lon qilingan kuni ramzlar haqidagi maxsus qaror: ekspert guruhiga bayroq variantlari, Oliy Kengash qo‘mitalariga qonun loyihalari topshirildi", "hujjat", "B", "P4", "9–10"),
 ("1991-yil 18-noyabr — Oliy Kengash VIII sessiyasi: «Davlat bayrog‘i to‘g‘risida»gi qonun", "sana", "A", "P4", "10"),
 ("1992-yil 2-iyul — Oliy Kengash X sessiyasi: «Davlat gerbi to‘g‘risida»gi qonun", "sana", "A", "P4", "10"),
 ("1992-yil 10-dekabr — Oliy Kengash XI sessiyasi: «Davlat madhiyasi to‘g‘risida»gi qonun", "sana", "A", "P4", "10"),
 ("Madhiya mualliflari: shoir Abdulla Oripov (1941–2016) va bastakor Mutal Burhonov (1916–2002)", "shaxs", "A", "P4", "10"),
 ("Turkiyada Davlat madhiyasi muallifiga «Milliy shoir» maqomi berilgani («Mulohaza qiling!» topshirig‘i)", "tushuncha", "C", "P4", "10"),
 ("Sessiya — vakolatli organ yig‘ilish o‘tkazadigan davr (lot. sessio — majlis)", "tushuncha", "B", "P5", "10"),
 ("Deputat — vakolatli davlat organiga saylangan kishi, vakil (lot. deputatus)", "tushuncha", "B", "P5", "10"),
 ("Chaqiriq va sessiya farqi: XII chaqiriq Oliy Kengashi — VI (navbatdan tashqari), VIII, X, XI sessiyalar", "taqqoslash", "B", "P5", "7–10"),
 ("Hujjatlarni qabul qilgan organlar: Prezident farmonlari (25-avgust, 5- va 6-sentabr) va Oliy Kengash qonun/qarorlari", "taqqoslash", "B", "P5", "6–10"),
 ("Mavzu umumiy xronologiyasi 1990–1992: Deklaratsiya → ramzlar qarori → to‘ntarish → mustaqillik → bayroq → gerb → Konstitutsiya → madhiya", "boglanish", "A", "P5", "5–10"),
 ("Deklaratsiya (1990) va 31-avgust qonuni (1991) farqi: Deklaratsiya — dastlabki qadam, respublika hali O‘zbekiston SSR; qonun — huquqiy holatni tubdan o‘zgartirdi", "taqqoslash", "A", "P5", "5–8"),
]
el = []
for i, (nom, toifa, m, p, bet) in enumerate(E, 1):
    e = {"id": f"E02-{i:02d}", "nom": nom, "toifa": toifa, "muhimlik": m, "paragraf": p, "bet": bet,
         "testga_yaroqli": True, "istisno": None}
    if i == 50:
        e["testga_yaroqli"] = False
        e["istisno"] = "Mulohaza topshirig‘i; fakt Turkiya tarixiga oid, mavzu doirasidan tashqari — testga yaroqsiz"
    el.append(e)
konflikt = [
 {"masala": "1990-yil 20-iyundagi II sessiyani o‘tkazgan organ nomi", "darslik": "5-betda «O‘zbekiston SSR Oliy Kengashi», 8-betda «O‘zbekiston Respublikasi Oliy Kengashi» deb yozilgan (darslik ichida nomuvofiqlik; «O‘zbekiston Respublikasi» nomi 1991-yil 31-avgustdan)", "qollanma_yoki_hozirgi": "Qo‘llanmada «O‘zbekiston SSR Oliy Kengashi» / «Oliy Kengash»", "holat": "hal qilindi: savollarda «O‘zbekiston SSR Oliy Kengashi» yoki «Oliy Kengash» deb yozildi"},
 {"masala": "1991-yil 26-avgustdagi qaror qabul qilgan organ nomi", "darslik": "«O‘zbekiston Respublikasi Oliy Kengashi» (anaxronizm: respublika nomi 31-avgustdan keyin o‘zgargan)", "qollanma_yoki_hozirgi": "Qo‘llanmada «Oliy Kengash»", "holat": "hal qilindi: savollarda «Oliy Kengash» deb yozildi"},
 {"masala": "Bastakor familiyasining yozilishi", "darslik": "Matnda «Mutal Burhonov», rasm ostida «Mutal Burxonov»", "qollanma_yoki_hozirgi": "Qo‘llanmada «Burhonov» (rasm ostida «Burxonov»)", "holat": "hal qilindi: darslikning asosiy matnidagi «Mutal Burhonov» shakli olindi"},
 {"masala": "Mavzu betlari va to‘ntarish joyi", "darslik": "5–10-betlar; to‘ntarish «Sovet Ittifoqida» sodir etildi", "qollanma_yoki_hozirgi": "Qo‘llanma «5–11-bet» deb ko‘rsatadi; xronologiya chizmasida «Moskvadagi to‘ntarish»", "holat": "hal qilindi: savollarda darslik ifodasi («Sovet Ittifoqida») ishlatildi; mazmuniy ziddiyat yo‘q"},
 {"masala": "Konstitutsiyaning tuzilishi (6 bo‘lim, 26 bob, 128 modda)", "darslik": "2018-yilgi darslikda 1992-yil 8-dekabrda qabul qilingan Konstitutsiya: 6 bo‘lim, 26 bob, 128 modda", "qollanma_yoki_hozirgi": "2023-yil 30-aprel referendumida yangi tahrirdagi Konstitutsiya qabul qilingan (ma’lum bo‘lishicha 6 bo‘lim, 27 bob, 155 modda)", "holat": "rasmiy manba bilan tekshirilmagan; savollarda «1992-yilda qabul qilingan Konstitutsiya» deb vaqt aniq ko‘rsatildi"},
 {"masala": "Karimov taklif qilgan hujjat nomi va qabul qilingan qonun nomi", "darslik": "Karimov «Mustaqillik asoslari to‘g‘risida»gi Konstitutsiyaviy qonunni taklif qildi; deputatlar «O‘zbekiston Respublikasining davlat mustaqilligi asoslari to‘g‘risida»gi qonunni qabul qildi; kun tartibidagi masala — «Davlat mustaqilligi to‘g‘risida»", "qollanma_yoki_hozirgi": "Qo‘llanma darslik bilan bir xil; rasmiy nomi «Konstitutsiyaviy qonun» ekani lex.uz da tekshirilmagan", "holat": "rasmiy manba bilan tekshirilmagan; savollarda darslikdagi nomlar aynan berildi, uch nom bir-biridan farqlandi"},
 {"masala": "8-dekabrning hozirgi maqomi va Mustaqillik kuni", "darslik": "8-dekabr — umumxalq bayrami (1992-yilgi qonun); 1-sentabr — Mustaqillik kuni, 1991-yildan bayram va dam olish kuni", "qollanma_yoki_hozirgi": "Keyingi yillarda bayram va dam olish kunlari qonunchiligi o‘zgargan bo‘lishi mumkin", "holat": "rasmiy manba bilan tekshirilmagan; savollar faqat 1991–1992-yilgi qarorlar mazmunini so‘raydi"},
]
xar = {"mavzu_kodi": "trd_11_002", "mavzu": "O‘zbekiston Respublikasi mustaqilligining qo‘lga kiritilishi",
       "manba": "N. Jo‘rayev, A. Zamonov. O‘zbekiston tarixi (Mustaqillik davri). 11-sinf, 2018, 5–10-betlar; UZZEHN premium qo‘llanma",
       "paragraflar": paragraflar, "elementlar": el, "manba_konflikt": konflikt, "qoshimcha_bank": [],
       "mavzu_xulosa": {"dastlabki_muammolar": "", "hal_etilmagan": ""}}
json.dump(xar, open(P + "xarita.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(el))
