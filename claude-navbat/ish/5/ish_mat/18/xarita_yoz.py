import json
P = "/opt/claude-navbat/ish/5/ish_mat/18/"
par = [
 {"p": "P1", "nom": "O‘zbekistonning geosiyosiy holati (qulay imkoniyatlar va qiyinchilik tug‘diruvchi omillar)", "bet": "109–111"},
 {"p": "P2", "nom": "Mustaqil tashqi siyosat asoslarining ishlab chiqilishi (diplomatik aloqalar, huquqiy asoslar, Konsepsiya ta’rifi)", "bet": "111"},
 {"p": "P3", "nom": "2012-yilgi Tashqi siyosiy faoliyati konsepsiyasining mazmuni", "bet": "112"},
 {"p": "P4", "nom": "Konstitutsiyaning 17-moddasi va tashqi siyosat tamoyillari", "bet": "112–113"},
]
E = [
 # P1
 ("E18-01","O‘zbekiston geografik joylashuvining qulay va noqulay tomonlari geosiyosiy vaziyat, geostrategik manfaatlar, ichki va tashqi siyosatni tanlash va belgilashda muhim ahamiyatga ega","sabab-oqibat","A","P1","109"),
 ("E18-02","Qadimda Sharq va G‘arb o‘rtasidagi savdo-sotiq, madaniy-ilmiy va diplomatik aloqalar yo‘li — Buyuk Ipak yo‘li O‘zbekiston hududidan o‘tgan","voqea","B","P1","109"),
 ("E18-03","Hozir ham Yevropa va Yaqin Sharqdan Osiyo – Tinch okeani mintaqasiga olib boradigan yo‘llar Markaziy Osiyo va O‘zbekistondan o‘tadi","boglanish","B","P1","109"),
 ("E18-04","Markaziy Osiyo markazidagi joylashuv — mintaqada kuchlar nisbati va muvozanatini saqlash, iqtisodiy integratsiya, barqarorlik va hamkorlikni mustahkamlash imkoniyati","sabab-oqibat","A","P1","109"),
 ("E18-05","O‘zbekiston qo‘shni davlatlar — Qozog‘iston, Qirg‘iziston, Tojikiston, Turkmaniston va Afg‘oniston o‘rtasida bog‘lovchi halqa vazifasini o‘taydi","tushuncha","B","P1","109"),
 ("E18-06","O‘zbekiston Markaziy Osiyoning transport, energetika, kommunikatsiya va suv tizimi markazida joylashgan","tushuncha","B","P1","109"),
 ("E18-07","Qulay tabiiy iqlim, ulkan mineral-xomashyo zaxiralari va strategik materiallar, rivojlangan dehqonchilik madaniyati, oziq-ovqat bilan o‘zini ta’minlashga qodirlik","tushuncha","B","P1","109"),
 ("E18-08","O‘zbekiston o‘zini neft, gaz, rangli metallar bilan ta’minlabgina qolmay, ularni eksport qilish imkoniyatiga ham ega","tushuncha","B","P1","109–110"),
 ("E18-09","Darslikka ko‘ra, O‘zbekiston yer ostida Mendeleyev davriy tizimining barcha elementlari mavjud","raqam","C","P1","110"),
 ("E18-10","Fors ko‘rfazi, Kaspiy va Tarim havzalarining neft-gazga boy konlari joylashgan yarim halqaning strategik markazida turish → energiya taqchilligida ko‘p davlatlarning mos kelmaydigan manfaatlari to‘qnashuvi; kuchli davlatlar mintaqada manfaat izlamoqda","sabab-oqibat","A","P1","110"),
 ("E18-11","Etnik murosasizlik, narkobiznes va ichki mojarolari tugatilmagan Afg‘oniston bilan chegaradoshlik — qiyinchilik omili","sabab-oqibat","A","P1","110"),
 ("E18-12","O‘zbekiston bevosita dengizga chiqa olmaydi va dengiz portlaridan eng uzoqda joylashgan — qiyinchilik omili","tushuncha","A","P1","110"),
 ("E18-13","Qora, Boltiq, Yapon va Shimoliy dengizlarga olib chiquvchi eng qisqa temir yo‘l qariyb 3 ming km","raqam","C","P1","110"),
 ("E18-14","Uzunligi 150 km va undan ortiq daryolar 50 tadan oshsa-da, suv resurslari cheklangan, ekologik muammolar bor","sabab-oqibat","B","P1","110–111"),
 ("E18-15","Orol fojiasi — mamlakat uchun noqulaylik omili","tushuncha","B","P1","111"),
 ("E18-16","Geosiyosiy holatning qulay imkoniyatlari va qiyinchilik tug‘diruvchi omillarini ajratish (imkoniyatlarga qaramay joylashuv noqulayliklardan mustasno emas)","taqqoslash","A","P1","109–111"),
 ("E18-17","«Markaziy Osiyoning siyosiy xaritasi»: O‘zbekiston va qo‘shni hamda yaqin davlatlar (Eron, Xitoy, Pokiston, Ozarbayjon va b.)","tushuncha","C","P1","110"),
 # P2
 ("E18-18","Xalqaro hamjamiyat O‘zbekiston diplomatiyasining dastlabki qadamlari, Markaziy Osiyodagi mavqei va mintaqa xavfsizligini ta’minlashdagi o‘rnini tan olmoqda","tushuncha","C","P2","111"),
 ("E18-19","Tashqi siyosatning ma’naviy yo‘nalishi: insonparvarlik, oshkoralik, qadr-qimmat, o‘z imkoniyatlariga tayanish, insoniyatning yagona oilasida o‘z taraqqiyot yo‘liga ega bo‘lish","tushuncha","B","P2","111"),
 ("E18-20","Istiqlol yillarida O‘zbekiston 133 davlat bilan rasmiy diplomatik munosabatlar o‘rnatgan","raqam","B","P2","111"),
 ("E18-21","Toshkentda 45 ta xorijiy davlat elchixonasi, 9 ta faxriy konsullik, 11 ta xalqaro tashkilot vakolatxonasi faoliyat yuritadi (2018-yil holati)","raqam","B","P2","111"),
 ("E18-22","2018-yil yanvar — Prezident mamlakat tarixida ilk bor xorijdagi elchilar bilan ochiq muloqot shaklidagi yig‘ilish o‘tkazdi","sana","B","P2","111"),
 ("E18-23","Mustaqillikni mustahkamlash, xavfsizlik, barqarorlik va taraqqiyot ko‘p jihatdan xorijiy davlatlar bilan diplomatik aloqalarning yo‘lga qo‘yilishiga bog‘liq edi","sabab-oqibat","A","P2","111"),
 ("E18-24","Tashqi siyosat tizimi Konstitutsiya hamda Vazirlar Mahkamasining 1992-yil may va 1994-yil mart qarorlari asosida shakllantirildi","hujjat","A","P2","111"),
 ("E18-25","1992-yil may — VM qarori «O‘zbekiston Respublikasi Tashqi ishlar vazirligi faoliyatini tashkil etish masalalari to‘g‘risida»","hujjat","A","P2","111"),
 ("E18-26","1994-yil mart — VM qarori «O‘zbekiston Respublikasi Tashqi ishlar vazirligi faoliyatini takomillashtirish to‘g‘risida»","hujjat","A","P2","111"),
 ("E18-27","1996-yil — «O‘zbekiston Respublikasi tashqi siyosiy faoliyatining asosiy prinsiplari to‘g‘risida»gi qonun","hujjat","A","P2","111"),
 ("E18-28","2012-yil sentabr — O‘zbekiston Respublikasining «Tashqi siyosiy faoliyati konsepsiyasi» e’lon qilindi","sana","A","P2","111"),
 ("E18-29","Konsepsiya ta’rifi: tashqi siyosat prinsiplari, strategik ustuvor yo‘nalishlari, xalqaro maydondagi maqsad va vazifalari, milliy manfaatlarni ilgari surish mexanizmlarini belgilovchi qarashlarning yaxlit tizimi","tushuncha","A","P2","111"),
 ("E18-30","Tashqi siyosat huquqiy asoslarining shakllanish bosqichlari: 1992 (TIVni tashkil etish) → 1994 (takomillashtirish) → 1996 (qonun) → 2012 (Konsepsiya)","bosqich","A","P2","111"),
 # P3
 ("E18-31","Konsepsiyada Markaziy Osiyoga alohida e’tibor: «O‘zbekistonning hayotiy muhim manfaatlari shu mintaqa bilan bog‘liq» deb rasman e’tirof etilgan","hujjat","A","P3","112"),
 ("E18-32","Markaziy Osiyo muhim geosiyosiy joylashuvi va ulkan mineral xomashyo zaxiralari tufayli jahon e’tibori obyektiga, yirik davlatlar strategik manfaatlari to‘qnashadigan hududga aylanmoqda","sabab-oqibat","A","P3","112"),
 ("E18-33","Yirik davlatlarning mintaqadagi raqobati inobatga olinib: Markaziy Osiyo muammolari tashqi kuchlar aralashuvisiz, mintaqa davlatlarining o‘zlari tomonidan yechilishi zarur","sabab-oqibat","A","P3","112"),
 ("E18-34","Konsepsiya: tinchliksevar siyosat, harbiy-siyosiy bloklarda ishtirok etmaslik","hujjat","A","P3","112"),
 ("E18-35","Davlatlararo tuzilma harbiy-siyosiy blokka aylansa, O‘zbekiston undan chiqish huquqini o‘zida saqlaydi","hujjat","B","P3","112"),
 ("E18-36","Konsepsiya: O‘zbekiston qo‘shni davlatlardagi qurolli ziddiyatlarga tortilishining oldini olish choralarini ko‘radi","hujjat","B","P3","112"),
 ("E18-37","Konsepsiya: o‘z hududida xorijiy davlatlarning harbiy bazalari va obyektlari joylashtirilishiga yo‘l qo‘ymaydi","hujjat","A","P3","112"),
 ("E18-38","Konsepsiya: O‘zbekiston Qurolli Kuchlari xorijdagi tinchlikparvarlik operatsiyalarida ishtirok etmaydi","hujjat","B","P3","112"),
 # P4
 ("E18-39","Konstitutsiya 17-moddasi: O‘zbekiston xalqaro munosabatlarning to‘la huquqli subyekti","hujjat","A","P4","112"),
 ("E18-40","17-modda: tashqi siyosat suveren tenglik, kuch ishlatmaslik yoki kuch bilan tahdid qilmaslik, chegaralar daxlsizligi, nizolarni tinch hal etish, ichki ishlarga aralashmaslik va xalqaro huquqning umume’tirof etilgan qoidalariga asoslanadi","hujjat","A","P4","112"),
 ("E18-41","Tamoyil: mafkuraviy qarashlardan qat’i nazar hamkorlik uchun ochiqlik; umuminsoniy qadriyatlarga, tinchlik va xavfsizlikni saqlashga sodiqlik","tushuncha","B","P4","112"),
 ("E18-42","Tamoyil: davlatlarning suveren tengligi va chegaralar daxlsizligini hurmat qilish","tushuncha","B","P4","112"),
 ("E18-43","Tamoyil: boshqa davlatlarning ichki ishlariga aralashmaslik","tushuncha","B","P4","112"),
 ("E18-44","Tamoyil: nizolarni tinch yo‘l bilan hal etish","tushuncha","B","P4","112"),
 ("E18-45","Tamoyil: kuch ishlatmaslik va kuch bilan tahdid qilmaslik","tushuncha","B","P4","112–113"),
 ("E18-46","Tamoyil: inson huquqlari va erkinliklarini hurmatlash","tushuncha","C","P4","113"),
 ("E18-47","Tamoyil: ichki milliy qonunlar va huquqiy normalardan xalqaro huquqning umume’tirof etilgan qoidalari va normalarining ustuvorligi","tushuncha","B","P4","113"),
 ("E18-48","Tamoyil: davlat va xalqning oliy manfaatlari, farovonligi va xavfsizligi uchun ittifoqlar tuzish, hamdo‘stliklarga kirish va ulardan ajralib chiqish","tushuncha","B","P4","113"),
 ("E18-49","Tamoyil: tajovuzkor harbiy bloklar va uyushmalarga kirmaslik","tushuncha","B","P4","113"),
 ("E18-50","Tamoyil: davlatlararo aloqalarda teng huquqlilik va o‘zaro manfaatdorlik, davlat milliy manfaatlarining ustunligi","tushuncha","B","P4","113"),
 ("E18-51","Tamoyil: tashqi aloqalarni ham ikki tomonlama, ham ko‘p tomonlama kelishuvlar asosida rivojlantirish","tushuncha","C","P4","113"),
 ("E18-52","Tamoyil: bir davlat bilan yaqinlashish hisobiga boshqasidan uzoqlashmaslik","tushuncha","B","P4","113"),
 ("E18-53","Taqqoslash: Konstitutsiya 17-moddasi, tamoyillar ro‘yxati va Konsepsiya qoidalari — qaysi qoida qaysi hujjatda","taqqoslash","B","P4","111–113"),
 ("E18-54","Bog‘lanish: geosiyosiy xavflar (yirik davlatlar manfaatlari to‘qnashuvi, Afg‘onistondagi mojarolar) Konsepsiyadagi tinchliksevar, blokdan tashqari siyosat qoidalarini asoslaydi","boglanish","B","P1","110–112"),
]
el = [{"id":i,"nom":n,"toifa":t,"muhimlik":m,"paragraf":p,"bet":b,"testga_yaroqli":True,"istisno":None} for i,n,t,m,p,b in E]
konf = [
 {"masala":"Mavzu betlari va raqami","darslik":"Matn 109–113-betlarda; darslikda «17-mavzu» deb berilgan","qollanma_yoki_hozirgi":"Qo‘llanmada ham 109–113-bet, 17-mavzu; UZZEHN bazasida mavzu kodi trd_11_018. Asl testlarda manba_bet ko‘pincha bir bet kam (108–112) yoki «Q» (qo‘llanma) deb ko‘rsatilgan","holat":"hal qilindi: manba_bet darslik.txt dagi [bet N] belgilari bo‘yicha qayta belgilandi; 113-betdagi tamoyillar darslik matnida bor, «Q» havolalari darslik betiga almashtirildi"},
 {"masala":"Konstitutsiyaning tashqi siyosatga oid moddasi","darslik":"1992-yilgi Konstitutsiyaning 17-moddasi (to‘la huquqli subyekt, suveren tenglik va b.)","qollanma_yoki_hozirgi":"2023-yilgi yangi tahrirdagi Konstitutsiyada moddalar raqamlanishi va matni o‘zgargan, tashqi siyosatga oid qoidaning raqami boshqacha bo‘lishi mumkin","holat":"rasmiy manba bilan tekshirilmagan; savollarda «Konstitutsiyaning 17-moddasi» darslik (2018) bo‘yicha olindi"},
 {"masala":"Qurolli Kuchlarning tinchlikparvarlik operatsiyalaridagi ishtiroki","darslik":"2012-yilgi Konsepsiyaga ko‘ra, Qurolli Kuchlar xorijdagi tinchlikparvarlik operatsiyalarida ishtirok etmaydi","qollanma_yoki_hozirgi":"Keyingi yillarda (taxminan 2019–2020-yillardan) qonunchilikka O‘zbekiston harbiylarining BMT tinchlikparvarlik operatsiyalarida qatnashishiga imkon beruvchi o‘zgarishlar kiritilgani ma’lum","holat":"rasmiy manba bilan tekshirilmagan; savollar «2012-yilgi Konsepsiyaga ko‘ra» deb aniqlashtirildi"},
 {"masala":"Diplomatik statistika","darslik":"133 davlat bilan munosabat; Toshkentda 45 elchixona, 9 faxriy konsullik, 11 xalqaro tashkilot vakolatxonasi","qollanma_yoki_hozirgi":"Qo‘llanmada ham shunday; hozirgi ko‘rsatkichlar ancha yuqori bo‘lishi mumkin","holat":"rasmiy manba bilan tekshirilmagan; savollarda darslik (2018-yil holati) raqamlari olindi"},
 {"masala":"«Yer ostida Mendeleyev davriy tizimining barcha elementlari mavjud»","darslik":"Darslik shunday yozadi","qollanma_yoki_hozirgi":"Qo‘llanma «(darslik bo‘yicha)» deb ehtiyotkorlik bilan beradi; ilmiy jihatdan bu mubolag‘a (odatda «davriy tizimdagi ko‘plab elementlar» deyiladi)","holat":"tekshirilmagan; savollarda faqat qulay omil sifatida, «darslikka ko‘ra» doirasida ishlatildi, raqamli detal so‘ralmadi"},
 {"masala":"Tashqi siyosiy faoliyat konsepsiyasining amaldagi holati","darslik":"2012-yil sentabrda e’lon qilingan Konsepsiya","qollanma_yoki_hozirgi":"2017-yildan keyin tashqi siyosatda yangi ustuvorliklar e’lon qilingan; yangi konsepsiya qabul qilingan-qilinmagani aniqlanmadi","holat":"rasmiy manba bilan tekshirilmagan; savollar «2012-yilgi Konsepsiyaga ko‘ra» deb berildi"},
]
x = {"mavzu_kodi":"trd_11_018","mavzu":"O‘zbekiston Respublikasi tashqi siyosiy faoliyatining shakllanishi va uning ustuvor yo‘nalishlari",
     "paragraflar":par,"elementlar":el,"manba_konflikt":konf,"qoshimcha_bank":[],"mavzu_xulosa":{}}
json.dump(x, open(P+"xarita.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(el))
