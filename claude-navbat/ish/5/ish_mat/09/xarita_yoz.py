import json
P = [
 {"p": "P1", "nom": "Millatlararo totuvlik g‘oyasi (Konstitutsiya 8-moddasi, bayramlar, festivallar)", "bet": "61"},
 {"p": "P2", "nom": "O‘zbekistonda millatlararo munosabatlar (4-modda, MMM, Baynalmilal markaz, til bayramlari)", "bet": "61–63"},
 {"p": "P3", "nom": "O‘zbekiston – bag‘rikeng diyor (xalqaro sanalar, Vatan tutgan xalqlar, ta’lim va OAV tillari)", "bet": "63–64"},
 {"p": "P4", "nom": "Millatlararo munosabatlarda yangi davr (Harakatlar strategiyasi, 2017-yil farmoni, qo‘mita; Mulohaza qiling, Atamalar izohi)", "bet": "64–65"},
]
E = [
 ("01","Millatlararo totuvlik g‘oyasi — barcha etnik guruhlarning teng huquqlilik, o‘zaro hurmat va hamkorlik asosida tinch-totuv yashash g‘oyasi","tushuncha","A","P1","61"),
 ("02","Totuvlik g‘oyasi — tinchlik va barqarorlik g‘oyasi; barcha millat va elatlarning tili, urf-odati, an’analari, bayramlari rivojlanishini talab etadi","tushuncha","B","P1","61"),
 ("03","Totuvlik g‘oyasi millatchilik, fashizm, milliy va etnik urushlarga qarshi turadigan yagona ma’rifiy g‘oya","tushuncha","B","P1","61"),
 ("04","Neofashizm bosh ko‘tarayotgan, sivilizatsiyalararo to‘qnashuvlar sodir bo‘layotgan sharoitda totuvlik g‘oyasi dolzarb ahamiyat kasb etadi","sabab-oqibat","A","P1","61"),
 ("05","Konstitutsiyaning 8-moddasi: O‘zbekiston xalqini millatidan qat’i nazar O‘zbekiston Respublikasining fuqarolari tashkil etadi","hujjat","A","P1","61"),
 ("06","Milliy bayramlar: ruslarning «Maslennitsa», tatarlarning «Sabanto‘y», uyg‘urlarning «Sayil» bayramlari nishonlanadi","voqea","B","P1","61"),
 ("07","Xitoylarning «Chunuze» yangi yili, koreyslarning «Soller» va «Ovol – tano» bayramlari nishonlanadi","voqea","B","P1","61"),
 ("08","Har yili respublika miqyosida «Biz yagona oila farzandlarimiz», «Vatan yagonadir, Vatan bittadir», «O‘zbekiston – umumiy uyimiz» shiorli festivallar o‘tkaziladi","voqea","B","P1","61"),
 ("09","O‘zbekistonda 130 dan ortiq millat va elat vakillari yashaydi; ular barcha fuqarolar qatori bir xil huquq va majburiyatlarga ega","raqam","A","P2","61"),
 ("10","Konstitutsiyaning 4-moddasi: davlat barcha millat va elatlarning tillari, urf-odatlari, an’analari hurmat qilinishini ta’minlaydi, rivojlanishi uchun sharoit yaratadi","hujjat","A","P2","61–62"),
 ("11","Ko‘pmillatli mamlakat siyosatining asosiy maqsadi — millatlararo totuvlik va diniy bag‘rikenglikni shakllantirish","tushuncha","B","P2","62"),
 ("12","Mustaqillikning ilk kunlaridanoq ishlab chiqilgan milliy siyosatning o‘ziga xos yo‘li milliy bag‘rikenglikning barqaror rivojlanishiga zamin yaratdi","sabab-oqibat","A","P2","62"),
 ("13","Milliy-madaniy markazlar (MMM) turli millat vakillarining madaniy ehtiyojlarini qondirish uchun faoliyat yuritadi","tashkilot","B","P2","62"),
 ("14","Dastlabki MMMlar 1989-yilda koreyslar, qozoqlar, yahudiylar, armanlar tomonidan respublika viloyatlarida tashkil etilgan","sana","A","P2","62"),
 ("15","MMMlarning chinakam rivoji mustaqillikdan keyin boshlandi: keng imkoniyatlar yaratildi → soni yil sayin ortdi","sabab-oqibat","A","P2","62"),
 ("16","1992-yilda 10 ta milliy-madaniy markaz ish olib borgan","raqam","B","P2","62"),
 ("17","Darslik yozilgan davrda (2018) 138 ta milliy-madaniy markaz faoliyat yuritib, totuvlik g‘oyasini hayotga tatbiq etmoqda","raqam","A","P2","61–62"),
 ("18","Aholi tarkibi (darslik bo‘yicha): o‘zbeklar 80 %, tojiklar 4,9 %, ruslar 3,8 %, qozoqlar 3,6 %, boshqalar 7,7 %","raqam","B","P2","62"),
 ("19","MMM faoliyatining muhim yo‘nalishi — turli millat vakillarining ijtimoiy, ma’naviy-ma’rifiy hayotda faol ishtirokini ta’minlash","tushuncha","B","P2","62"),
 ("20","MMM va Baynalmilal markazning asosiy vazifalari: xorijdagi turdosh tashkilotlar bilan do‘stlik va madaniy-ma’rifiy aloqalar; davlat, jamoat tashkilotlari va ijodiy uyushmalar bilan hamkorlikda hamjihatlik va totuvlikni mustahkamlashga ko‘maklashish","tushuncha","B","P2","62"),
 ("21","1992-yilda Respublika Baynalmilal madaniyat markazi tashkil etilgan","sana","A","P2","62"),
 ("22","Baynalmilal markaz MMMlar faoliyatini muvofiqlashtirib, ularga tashkiliy va uslubiy yordam ko‘rsatib keldi","tashkilot","A","P2","62–63"),
 ("23","Baynalmilal markaz har yili ikki marta til bayrami o‘tkazadi: Xalqaro ona tili kuni va o‘zbek tiliga Davlat tili maqomi berilgan kun","voqea","B","P2","63"),
 ("24","21-fevral — Xalqaro ona tili kuni; YuNESKO Bosh konferensiyasining 30-sessiyasida (1999-yil) e’lon qilingan","sana","A","P2","63"),
 ("25","Xalqaro ona tili kuni 2000-yildan 195 ta a’zo davlatda nishonlanib kelinmoqda","raqam","C","P2","63"),
 ("26","Til bayramlari munosabati bilan har yili o‘zbek tili bo‘yicha notiqlik san’ati tanlovi o‘tkaziladi","voqea","C","P2","63"),
 ("27","YuNESKO 1995-yil Parijda «Bag‘rikenglik tamoyillari deklaratsiyasi»ni qabul qildi","hujjat","A","P3","63"),
 ("28","BMT har yilning 16-noyabrini «Xalqaro bag‘rikenglik kuni» deb e’lon qildi","sana","A","P3","63"),
 ("29","Millatlararo totuvlik va dinlararo bag‘rikenglik dunyoning eng dolzarb muammolaridan biri → shu munosabat bilan xalqaro hujjat va kun qabul qilindi","sabab-oqibat","B","P3","63"),
 ("30","Qatag‘on va Ikkinchi jahon urushi yillarida sitam ko‘rgan koreyslar, nemislar, turklar, polyaklar, greklar, qrim-tatarlar va boshqalar O‘zbekistonni Vatan tutdilar","voqea","A","P3","63"),
 ("31","Ularning hozirgi avlodlari uchun O‘zbekiston ona Vatanga aylandi, chunki ular shu yerda tug‘ilib kamolga yetdi, hayotda o‘z o‘rnini topdi","sabab-oqibat","B","P3","63"),
 ("32","Mustaqillik, Navro‘z, 8-dekabr – Konstitutsiya kuni, 8-mart – Xotin-qizlar kuni, 9-may – Xotira va qadrlash kuni tadbirlarida turli millat vakillari faol qatnashadi","voqea","B","P3","63"),
 ("33","Qadimdan millati, irqi, ijtimoiy kelib chiqishi va diniy e’tiqodidan qat’i nazar insonni insonligi uchun ulug‘lash bosh mezon bo‘lgan","tushuncha","B","P3","63"),
 ("34","Barcha oliy o‘quv yurtlarida turli millatga mansub talabalar tahsil oladi","boglanish","C","P3","64"),
 ("35","Ta’lim 7 tilda: o‘zbek, qoraqalpoq, rus, qozoq, turkman, tojik, qirg‘iz (dunyoda kamdan-kam holat)","raqam","A","P3","64"),
 ("36","Teleradio ko‘rsatuv va eshittirishlar 12 tilda, gazeta va jurnallar 10 dan ortiq tilda","raqam","B","P3","64"),
 ("37","Ko‘p tilda ta’lim, OAV va matbuot millatlararo totuvlikni mustahkamlashga xizmat qiladi","sabab-oqibat","B","P3","64"),
 ("38","Konstitutsiya 130 dan ortiq millat va elat vakillari uchun millatlararo totuvlik, barqarorlik va taraqqiyotning kafolati","tushuncha","B","P4","64"),
 ("39","Sh. Mirziyoyev tashabbusi bilan qabul qilingan 2017–2021-yillarga mo‘ljallangan besh ustuvor yo‘nalish bo‘yicha Harakatlar strategiyasida millatlararo totuvlikka alohida e’tibor qaratilgan","hujjat","A","P4","64"),
 ("40","2017-yil 19-mayda «Millatlararo munosabatlar va xorijiy mamlakatlar bilan do‘stlik aloqalarini yanada takomillashtirish chora-tadbirlari to‘g‘risida»gi Prezident farmoni (maqsadi — tinchlik va millatlararo barqarorlikni mustahkamlash)","hujjat","A","P4","64"),
 ("41","Farmonga muvofiq Baynalmilal madaniyat markazi negizida Millatlararo munosabatlar va xorijiy mamlakatlar bilan do‘stlik aloqalari qo‘mitasi tashkil etildi","tashkilot","A","P4","64"),
 ("42","Qo‘mita MMM va do‘stlik jamiyatlarini qo‘llab-quvvatlashda davlat idoralari va jamoat tashkilotlari hamkorligini kuchaytirishga tayanch bo‘ladi","sabab-oqibat","B","P4","64–65"),
 ("43","2017-yilda «Bobur» bog‘iga «Do‘stlik» bog‘i nomi berilib, Shomahmudovlar haykali uning markaziga ko‘chirildi; 2018-yilda haykal «Xalqlar do‘stligi» maydoniga qaytarildi","voqea","B","P4","65"),
 ("44","Shomahmudovlar oilasi Ikkinchi jahon urushi yillarida turli millatga mansub yetim bolalarni asrab olgan","shaxs","B","P4","65"),
 ("45","Baynalmilal — (arabcha – millatlar o‘rtasidagi, millatlararo) xalqaro, umuminsoniy, umumxalqiy mazmunlarida qo‘llaniladi","tushuncha","B","P4","65"),
 ("46","Mentalitet — (nem. – aql, idrok) jamiyat, millat, jamoa yoki shaxsning tarixan tarkib topgan tafakkur darajasi; an’ana, rasm-rusum, urf-odat, diniy e’tiqod va irimlarni qamraydi","tushuncha","B","P4","65"),
 ("47","MMM tizimining rivoj bosqichlari: 1989 – dastlabki markazlar → mustaqillikdan keyin ravnaq, 1992 – 10 ta MMM va Baynalmilal markaz → 2018 – 138 ta → 2017 – markaz negizida qo‘mita","bosqich","A","P2","62–64"),
 ("48","«O‘zingizni sinang!» bloki (Xalqaro ona tili kuni – …, Baynalmilal markazi – … va h.k.) — mustaqil mashq, yangi fakt bermaydi","tushuncha","C","P2","63"),
 ("49","Savol va topshiriqlar: «Harakatlar strategiyasining nechanchi yo‘nalishi millatlararo totuvlikka qaratilgan?» — javob mavzu matnida berilmagan","hujjat","C","P4","65"),
]
NOT = {"48": "Darslikdagi mashq bloki; yangi bilim elementi yo‘q (testga yaroqsiz).",
       "49": "Javob mavzu matnida yo‘q — savol tuzilsa darslikdan tashqari fakt kerak bo‘ladi (testga yaroqsiz)."}
el = []
for i, nom, t, m, p, b in E:
    el.append({"id": f"E09-{i}", "nom": nom, "toifa": t, "muhimlik": m, "paragraf": p, "bet": b,
               "testga_yaroqli": i not in NOT, "istisno": NOT.get(i)})
konf = [
 {"masala": "Mavzu betlari", "darslik": "To‘liq kitobda 8-mavzu 61-betdan boshlanib 65-betda («Mulohaza qiling!», «Atamalar izohi», savollar) tugaydi; darslik.txt faqat 61–64-betlarni o‘z ichiga oladi (sarlavhadagi «60–64» noaniq)", "qollanma_yoki_hozirgi": "Qo‘llanma 61–65-betlar deb ko‘rsatadi", "holat": "hal qilindi: 65-bet matni /opt/claude-navbat/manba/kitob/tarix_11_ozbekiston.txt dan olindi; elementlar 61–65-bet bilan belgilandi"},
 {"masala": "Asl testlardagi manba_bet", "darslik": "[bet N] belgilari bo‘yicha: 8-modda, bayramlar – 61; MMM, aholi tarkibi, Baynalmilal markaz – 62; xalqaro sanalar, Vatan tutgan xalqlar – 63; tillar, farmon – 64; haykal va atamalar – 65", "qollanma_yoki_hozirgi": "Asl testlarda 60, 61, 62 kabi bir bet siljigan raqamlar va «Q» belgisi uchraydi", "holat": "hal qilindi: yakuniy testlarda bet darslik bo‘yicha qayta belgilandi"},
 {"masala": "Shomahmudovlar haykali va «Do‘stlik» bog‘i (asl #098 da manba «qo‘llanma»)", "darslik": "65-bet «Mulohaza qiling!» blokida bor", "qollanma_yoki_hozirgi": "Qo‘llanma bilan bir xil", "holat": "hal qilindi: manba – darslik 65-bet"},
 {"masala": "Konstitutsiya moddalari (8- va 4-moddalar)", "darslik": "1992-yilgi Konstitutsiya matni bo‘yicha", "qollanma_yoki_hozirgi": "2023-yilda Konstitutsiyaning yangi tahriri qabul qilingan; moddalar raqamlanishi va matni o‘zgargan bo‘lishi mumkin", "holat": "rasmiy manba bilan tekshirilmagan; savollarda «darslikka ko‘ra» / «1992-yilgi Konstitutsiya» deb vaqt aniqlashtirildi"},
 {"masala": "Milliy-madaniy markazlar soni, aholi tarkibi, millatlar soni, ta’lim va OAV tillari", "darslik": "138 ta MMM; 80/4,9/3,8/3,6/7,7 %; 130 dan ortiq millat; ta’lim 7, teleradio 12, nashrlar 10 dan ortiq tilda (2018-yil holati)", "qollanma_yoki_hozirgi": "Keyingi yillarda MMM soni va statistik ko‘rsatkichlar o‘zgargan (aniq hozirgi raqamlar tekshirilmagan)", "holat": "rasmiy manba bilan tekshirilmagan; savollarda «darslikka ko‘ra» deb belgilanadi"},
 {"masala": "Millatlararo munosabatlar va xorijiy mamlakatlar bilan do‘stlik aloqalari qo‘mitasi", "darslik": "2017-yil 19-may farmoni bilan Baynalmilal markaz negizida tuzilgan", "qollanma_yoki_hozirgi": "Keyinchalik qo‘mitaning tuzilmasi va nomi o‘zgargan bo‘lishi mumkin", "holat": "rasmiy manba bilan tekshirilmagan; savollar faqat darslik ma’lumotiga tayanadi"},
 {"masala": "Xalqaro bag‘rikenglik kuni kim tomonidan e’lon qilingan", "darslik": "BMT 16-noyabrni e’lon qilgan", "qollanma_yoki_hozirgi": "Umumiy ma’lumotga ko‘ra deklaratsiya 1995-yil 16-noyabrda YuNESKO tomonidan qabul qilingan, kunni BMT Bosh Assambleyasi 1996-yilda e’lon qilgan — darslikka zid emas", "holat": "rasmiy manba bilan tekshirilmagan; savollarda e’lon yili so‘ralmaydi"},
]
bank = [
 {"element": "E09-49", "tavsiya": "Harakatlar strategiyasining tegishli yo‘nalishini so‘rash uchun avval 2-mavzu (Harakatlar strategiyasi) matni bilan bog‘lash kerak; bu mavzu ichida savol tuzilmadi."},
]
xar = {"mavzu_kodi": "trd_11_009", "mavzu": "O‘zbekistonda millatlararo munosabatlar va bag‘rikenglik",
       "paragraflar": P, "elementlar": el, "manba_konflikt": konf, "qoshimcha_bank": bank,
       "mavzu_xulosa": {"dastlabki_muammolar": "Mavzu matni qisqa (61–65-bet), shu sabab 100 ta asl savolda bir xil faktlar (8/4-modda, 21-fevral/16-noyabr, MMM soni, bayramlar) 3–5 martadan takrorlangan. 17 ta «Masala» savoli tarixiy bilim emas, arifmetika (foiz, yillar farqi) tekshiradi. 5-darajadagi savollarning ko‘pchiligi oddiy eslash; manba_bet ko‘pincha bir bet siljigan.",
                        "hal_etilmagan": "—"}}
json.dump(xar, open("/opt/claude-navbat/ish/5/ish_mat/09/xarita.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(el))
