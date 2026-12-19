import json
P="/opt/claude-navbat/ish/5/ish_mat/08/"
E={e["id"]:e["nom"] for e in json.load(open(P+"xarita.json"))["elementlar"]}
Y=[]
def q(asl,ms,tur,kog,be,bet,savol,A,B,C,D,kalit,izoh,di):
    Y.append({"daraja":5,"tur":tur,"ms_turi":ms,"savol":savol,"A":A,"B":B,"C":C,"D":D,"kalit":kalit,"izoh":izoh,"distraktor_izoh":di,
       "bilim_elementi":f"{be[0]} — {E[be[0]]}","be_idlar":be,"kognitiv":kog,"manba_bet":bet,"audit_holati":"almashtirildi","asl_id":f"trd_11_008#{asl:03d}"})
# ---- manba (5) ----
q(91,"manba","Manba tahlili","baholash",["E08-17","E08-15","E08-16"],"54",
 "Parchani o‘qing: «Respublikada ijtimoiy himoyaning huquqiy muhiti yaratildi, unga qonuniy asos solindi. Ijtimoiy himoya tamoyillari O‘zbekiston Respublikasining Konstitutsiyasida kafolatlanib, qabul qilingan qonunlarda o‘z aksini topdi». Parchadan qaysi xulosa kelib chiqadi?",
 "Ijtimoiy himoya vaqtinchalik chora emas, Konstitutsiya va qonunlar kafolatlagan davlat majburiyati bo‘ldi",
 "Ijtimoiy himoya faqat qonunlar qabul qilingunga qadar vaqtincha amal qilgan chora bo‘lib qoldi",
 "Ijtimoiy himoyani davlat emas, asosan homiylar va xayriya jamg‘armalari ta’minlab bordi",
 "Konstitutsiyada faqat keksalarni ijtimoiy himoya qilish tamoyillari mustahkamlab qo‘yildi","A",
 "Parchada ijtimoiy himoyaning huquqiy muhiti yaratilgani va tamoyillari Konstitutsiyada kafolatlangani aytilgan. Konstitutsiya va qonunlarda mustahkamlangan narsa doimiy, majburiy davlat kafolatiga aylanadi. Bu darslikdagi «aholini ijtimoiy himoyalash davlat siyosatining bosh yo‘nalishi» degan fikr bilan uyg‘un. Demak, ijtimoiy himoya vaqtinchalik yoki faqat xayriyaga tayangan chora emas, huquqiy asosga ega davlat siyosati bo‘lgan.",
 "Parchada «vaqtincha» degan ma’no yo‘q, aksincha qonuniy asos haqida gap boradi; homiylar faqat ayrim muassasalarga yordam bergan; Konstitutsiyada ijtimoiy himoya tamoyillari faqat keksalar uchun emas, umuman kafolatlangan.")
q(78,"manba","Manba tahlili","tahlil",["E08-25","E08-61","E08-21","E08-18"],"54–55",
 "Parchani o‘qing: «1994-yilga kelib ... ijtimoiy ko‘mak berishning mutlaqo yangi ilg‘or tizimi shakllantirildi. Bu tizimning mohiyati shundan iboratki, bolalar va kam daromadli oilalar bu yordamdan bahramand bo‘luvchi asosiy kishilar bo‘lib qoldi». Bu tizim ilk bosqich choralaridan nimasi bilan farq qilgan?",
 "Yordam aholining barcha qatlamiga emas, asosan bolali va kam daromadli oilalarga yo‘naltirildi",
 "Ijtimoiy himoya to‘liq bekor qilinib, aholi ta’minoti bozor tartibiga topshirib yuborildi",
 "Yordam faqat pensionerlar, nogironlar va yolg‘iz keksalarga beriladigan bo‘lib qoldi",
 "Ichki bozorni himoya qilish uchun mahsulotlar eksportiga yuqori boj ilk bor joriy etildi","A",
 "Ilk bosqichda daromad olishning kafolatlanishi va ichki iste’mol bozorini himoya qilish butun aholiga qaratilgan, kam ta’minlanganlar esa uchinchi yo‘nalish sifatida turli yo‘llar bilan himoyalangan. Parchada esa 1994-yilgi tizimning mohiyati yordamning asosiy oluvchilari aniq belgilanganida — bolalar va kam daromadli oilalar ekanida ko‘rsatilgan. Shu bilan birga yagona nafaqa mahalla orqali beriladigan bo‘lgan. Demak, yangi tizimning farqi — yordamning muhtoj guruhlarga yo‘naltirilishida.",
 "Himoya bekor qilinmagan, «yangi ilg‘or tizim» shakllangan; asosiy oluvchilar keksalar emas, bolalar va kam daromadli oilalar; eksportga boj ilk bosqich chorasi, 1994-yil yangiligi emas.")
q(90,"manba","Manba tahlili","tahlil",["E08-42","E08-15","E08-63"],"54, 57",
 "Parchani o‘qing: «Mamlakatimizda 2007-yilning “Ijtimoiy himoya yili” deb e’lon qilinishi aholini ijtimoiy himoya qilishni ta’minlash ... keng ko‘lamli davlat siyosatining amaliy ifodasi bo‘ldi». Muallif «amaliy ifodasi» iborasi bilan nimani ta’kidlaydi?",
 "Ijtimoiy himoya 2007-yilda birinchi marta davlat siyosatiga kiritilganini",
 "Ijtimoiy himoya siyosati shu yili aniq amaliy choralarda namoyon bo‘lganini",
 "Yil nomi ramziy bo‘lib, unda hech qanday amaliy chora ko‘rilmaganini",
 "Ijtimoiy yordam berish mahalladan olinib, vazirlikka o‘tkazilganini","B",
 "«Amaliy ifoda» — umumiy siyosatning aniq ishlarda ko‘rinishi. Ijtimoiy himoya mustaqillikning dastlabki yillaridan davlat siyosatining bosh yo‘nalishi bo‘lgan, demak 2007-yilda u birinchi marta paydo bo‘lmagan. Darslikka ko‘ra, shu yili ehtiyojmand oilalarga yordam berishda o‘zini o‘zi boshqarish organlari rioya etadigan tamoyillar takomillashtirilgan — bu amaliy choraning misoli. Mahallaning roli kamaymagan, aksincha kuchaytirilgan.",
 "Ijtimoiy himoya 1990-yillardan bosh yo‘nalish bo‘lgan; 2007-yilda aniq choralar ko‘rilgan; o‘zini o‘zi boshqarish organlarining roli kuchaytirilgan, ular chetlatilmagan.")
q(71,"manba","Manba tahlili","tahlil",["E08-54","E08-52","E08-55"],"59",
 "Parchani o‘qing: «... 2016-yil 21-oktabrdagi ... qarori mazkur yo‘nalishdagi keng ko‘lamli islohotlarning mantiqiy davomi bo‘lib, qishloq qurilishida yangi bosqichni boshlab berdi». «Mantiqiy davomi» qaysi hujjatga ishora qiladi va yangi bosqichning belgisi nima?",
 "1996-yil dekabr farmoniga; bolali oilalarga nafaqa miqdorining oshirilishi",
 "2006-yilgi qarorga; yolg‘iz keksalar uy-joylarining ta’mirlab berilishi",
 "2009-yil 3-avgust qaroriga; imtiyozli kredit va yangilangan namunaviy loyihalar",
 "2009-yilgi reproduktiv salomatlik qaroriga; qishloq vrachlik punktlari qurilishi","C",
 "Darslikda qishloq infratuzilmasini yangilashga qaratilgan bunyodkorlik ishlari 2009-yil 3-avgustdagi «Qishloq joylarda uy-joy qurilishi ko‘lamini kengaytirishga oid qo‘shimcha chora-tadbirlar to‘g‘risida»gi qaror bilan boshlangani aytiladi. 2016-yil 21-oktabr qarori shu yo‘nalishni davom ettirib, 2017–2021-yillarda yangilangan namunaviy loyihalar bo‘yicha imtiyozli uylar qurishni belgilagan. Yangi bosqichning belgisi — qishloq aholisining arzon uylarga ehtiyojidan kelib chiqib joriy etilgan imtiyozli kredit shartlari.",
 "1996-yilgi farmon, 2006-yilgi va 2009-yilgi reproduktiv salomatlik qarorlari uy-joy qurilishiga emas, bolali oilalar, keksalar va sog‘liqni saqlashga oid; ular uy-joy islohotlarining «davomi» bo‘la olmaydi.")
q(79,"manba","Manba tahlili","tahlil",["E08-18","E08-22"],"54",
 "Parchani o‘qing: «Eng kam ish haqi va boshqa to‘lovlar odatda, oldindan ko‘paytirib kelindi, narx-navo o‘zgarishi bilan bog‘lab olib borildi». Parchadagi «oldindan» so‘zi bu siyosatning qaysi xususiyatini ko‘rsatadi?",
 "To‘lovlar narxlar pasaygandan keyingina oshirib borilganini",
 "To‘lovlar mustaqillikdan oldin, Ittifoq davrida oshirilganini",
 "To‘lovlar islohotlar boshida bir marta oshirilib, to‘xtatilganini",
 "To‘lovlar narx o‘sishi zarbasining oldini olish uchun ilgariroq oshirilganini","D",
 "Parchaga ko‘ra, to‘lovlar narx-navo o‘zgarishi bilan bog‘langan va «oldindan» ko‘paytirilgan, ya’ni narxlar oshib, aholi qiynalib qolgandan keyin emas, uning oldini olish uchun oshirilgan. Darslik bu yo‘l aholining to‘lov qobiliyati saqlanib qolishini ta’minlab, turmush darajasining keskin pasayishiga yo‘l qo‘ymaganini ta’kidlaydi. Narxlar erkinlashtirilib, pul qadrsizlanayotgan sharoitda bu ijtimoiy himoyaning eng asosiy yo‘nalishi bo‘lgan.",
 "Narxlar pasaymagan, aksincha erkinlashib oshgan; gap mustaqillik yillaridagi islohotlar haqida, Ittifoq davri haqida emas; «odatda ... ko‘paytirib kelindi» iborasi to‘lovlar muntazam oshirilganini bildiradi, bir martalik emas.")
# ---- kop_faktli (5) ----
q(100,"kop_faktli","Fakt","tahlil",["E08-10","E08-11","E08-12","E08-13"],"53",
 "2018-yil 1-yanvar holatiga oid qaysi fikrlar darslikka mos? 1) aholi 32,65 million kishi bo‘lgan; 2) qishloq aholisi ko‘pchilikni tashkil etgan; 3) O‘rta Osiyo aholisining uchdan biridan ko‘prog‘i O‘zbekistonda yashagan; 4) aholisi 3 milliondan oshgan viloyatlar 4 ta bo‘lgan; 5) aholi 2017-yilga nisbatan 2,8 foizga o‘sgan.",
 "1, 3, 4","1, 2, 5","2, 3, 4","1, 4, 5","A",
 "2018-yil 1-yanvar holatiga ko‘ra aholi 32,65 million kishi, shahar aholisi 50,6, qishloq aholisi 49,4 foiz bo‘lgan; demak, qishloq aholisi ko‘pchilik emas. O‘rta Osiyo aholisining uchdan biridan ko‘prog‘i O‘zbekistonda yashaydi, aholisi 3 milliondan oshgan hududlar 4 ta — Samarqand, Farg‘ona, Qashqadaryo va Andijon. 2017-yilga nisbatan o‘sish 1,7 foiz bo‘lgan, 2,8 foiz esa mustaqillik arafasidagi o‘rtacha yillik sur’at.",
 "2-fikr xato (qishloq aholisi 49,4 %), 5-fikr xato (2,8 % — mustaqillik arafasidagi sur’at); ular kirgan javoblar noto‘g‘ri.")
q(96,"kop_faktli","Taqqoslash","tahlil",["E08-35","E08-36","E08-37"],"56",
 "Keksalar va nogironlarga tibbiy va ijtimoiy g‘amxo‘rlik haqidagi qaysi fikr darslik ma’lumotlariga zid?",
 "Toshkentda faxriylarga 150 o‘rinli «Nuroniy» shifoxonasi xizmat qiladi",
 "Viloyat shifoxonalari qoshida keksa va nogironlarni bepul davolovchi xonalar bor",
 "Nuroniylarni dispanser ko‘rigidan jamg‘arma vazirliklarsiz, yakka o‘zi o‘tkazgan",
 "«Mehribonlik» uylari va maktab-internatlarga homiylar har yili yordam beradi","C",
 "Darslikka ko‘ra, nuroniylar Mehnat va aholini ijtimoiy muhofaza qilish hamda Sog‘liqni saqlash vazirliklarining hududiy bo‘limlari bilan hamkorlikda to‘liq dispanser ko‘rigidan o‘tkazilgan, ya’ni ish yakka tartibda bajarilmagan. Toshkentdagi 150 o‘rinli «Nuroniy» shifoxonasi, viloyatlardagi «Nuroniylar xonalari» va homiylarning «Mehribonlik» uylari hamda maktab-internatlarga yordami esa darslikda aynan shunday berilgan. Shu sababli zid fikr bitta.",
 "Shifoxona, «Nuroniylar xonalari» va homiylik yordami haqidagi fikrlar darslikka to‘liq mos, shuning uchun ular zid fikr bo‘la olmaydi.")
q(74,"kop_faktli","Fakt","tahlil",["E08-53","E08-57","E08-58","E08-51","E08-56"],"59–60",
 "Uy-joy qurilishiga oid qaysi fikrlar to‘g‘ri? 1) 1989–1990-yillarda 83,5 ming oilaga tomorqa berilgan; 2) 2009–2016-yillarda qishloqda 70 mingga yaqin uy qurilgan; 3) 2017-yildan yosh olimlarga imtiyozli uylar berilmoqda; 4) 0,04 gektarli yerga bir qavatli uylar mo‘ljallangan; 5) energiya tejovchi materiallar tannarxni pasaytirgan.",
 "2, 3, 5","1, 2, 3","2, 4, 5","1, 3, 4","A",
 "1989–1990-yillarda tomorqa 700 ming oilaga berilgan, 83,5 ming esa 2009–2016-yillarda sharoiti yaxshilangan oilalar soni. 0,04 gektarli uchastkalarga ikki qavatli 4 xonali uylar, 0,02 gektarlilarga bir qavatli uylar mo‘ljallangan. 2009–2016-yillarda 70 mingga yaqin namunaviy uy qurilgani, 2017-yildan yosh olimlar va boshqa toifalarga imtiyozli uylar topshirilayotgani, energiya tejovchi materiallar tannarxni pasaytirgani esa darslikka mos.",
 "1-fikrda ikki davr raqamlari aralashtirilgan, 4-fikrda uchastka o‘lchamlari almashtirilgan; ular kirgan javoblar noto‘g‘ri.")
q(82,"kop_faktli","Taqqoslash","baholash",["E08-48","E08-45","E08-46","E08-50","E08-43"],"57–58",
 "Emlash darajasi, qishloq vrachlik punktlari, skrining tizimi, o‘rtacha umr ko‘rish va JSST ma’lumotlarini birga baholasak, qaysi umumiy xulosa darslikka mos?",
 "Tibbiy tarmoq faqat poytaxtda kengaygan, qishloqda vrachlik punktlari qisqargan",
 "Umr ko‘rish uzaygan, lekin bolalarni emlash darajasi sezilarli pasayib ketgan",
 "Profilaktika va tibbiy tarmoq kengaygani bilan aholi va bolalar salomatligi yaxshilangan",
 "Umr ko‘rish faqat ayollarda uzaygan, erkaklarda esa deyarli o‘zgarmay qolgan","C",
 "Darslikka ko‘ra, bolalarni emlash darajasi qariyb 100 foizga yetgan, har bir tumanda QVPlar ochilib, ularning soni 3000 ga yaqinlashgan, «Ona va bola skriningi» tizimi tuzilgan. 2015-yilga kelib JSST ma’lumotiga ko‘ra tug‘ilayotgan bolalarning 92 foizi mutlaq sog‘lom bo‘lgan, o‘rtacha umr 67 yoshdan 74 yoshga uzaygan. Bu faktlar birgalikda profilaktika va tibbiy tarmoq kengayishi salomatlik ko‘rsatkichlarini yaxshilaganini ko‘rsatadi.",
 "QVPlar qishloq tumanlarida ko‘paygan; emlash pasaymagan, qariyb 100 foizga yetgan; erkaklar umri ham 66 yoshdan 70 yoshga uzaygan.")
q(87,"kop_faktli","Fakt","tahlil",["E08-26","E08-27","E08-30","E08-32"],"55–56",
 "Bolali oilalarni qo‘llab-quvvatlashga oid qaysi fikrlar to‘g‘ri? 1) 1994-yil sentabridan barcha bolali oilalarga yagona nafaqa joriy etilgan; 2) yagona nafaqa «Nuroniy» jamg‘armasi orqali berilgan; 3) 1996-yildan to‘rt bolali oilaga eng kam ish haqining 100 foizi belgilangan; 4) 1997-yildan barcha o‘quvchilarga qishki kiyim berilgan.",
 "1, 3","1, 2","3, 4","2, 4","A",
 "Yagona nafaqa 1994-yil sentabridan barcha bolali oilalarga joriy etilgan va «Nuroniy» jamg‘armasi orqali emas, mahalla fuqarolar yig‘inlari orqali berilgan. 1996-yildan to‘rt bolali oilalarga eng kam ish haqining 100 foizi miqdorida nafaqa belgilangan. 1997-yildan qishki issiq kiyim barcha o‘quvchilarga emas, faqat kam ta’minlangan oilalarning boshlang‘ich sinfda o‘qiydigan bolalariga berilgan. Demak, faqat 1 va 3-fikrlar to‘g‘ri.",
 "2-fikr nafaqa beruvchi tuzilmani, 4-fikr yordam oluvchilar doirasini noto‘g‘ri ko‘rsatgan; ular kirgan javoblar xato.")
# ---- sabab_oqibat (4) ----
q(99,"sabab_oqibat","Sabab-oqibat","tahlil",["E08-55","E08-56","E08-54"],"59–60",
 "2016-yil 21-oktabr qaroriga oid holatlar: 1) qishloq aholisining zamonaviy va arzon uylarga ehtiyoji o‘sdi; 2) imtiyozli kredit berishning yuqori shartlari joriy etildi; 3) energiya tejovchi materiallar keng qo‘llandi; 4) uylar tannarxi pasaydi. Qaysi «sabab → oqibat» juftligi darslikka mos?",
 "1 → 2","2 → 1","4 → 3","4 → 2","A",
 "Darslikka ko‘ra, imtiyozli kredit berishning yuqori darajadagi shartlari qishloq aholisining zamonaviy va arzon uylarga o‘sib borayotgan ehtiyojlaridan kelib chiqib joriy etilgan: ehtiyoj — sabab, kredit — oqibat. Teskari bog‘lanishlar mantiqan xato: kredit ehtiyojni yuzaga keltirmagan, tannarx pasayishi esa energiya tejovchi materiallarning natijasi bo‘lib, ularning sababi emas. Kredit shartlari ham tannarx pasayishidan kelib chiqmagan.",
 "«2 → 1» va «4 → 3» bog‘lanishlarida sabab bilan oqibat o‘rin almashgan; «4 → 2» darslikda yo‘q — kredit tannarxdan emas, ehtiyojdan kelib chiqib joriy etilgan.")
q(93,"sabab_oqibat","Sabab-oqibat","tahlil",["E08-51","E08-03","E08-05"],"52–53, 59",
 "1989–1990-yillarda bir yarim milliondan ortiq oilaga qo‘shimcha yer, 700 ming oilaga tomorqa ajratilishi qaysi muammoga javob bo‘lgan va bu muammo nimadan kelib chiqqan?",
 "Aholini uy-joyli qilish muammosi; aholi tez o‘sgani holda hayot sharoitlari yaratilmagan",
 "Qishloq xo‘jaligida ishchi kuchi taqchilligi; aholi soni keskin kamayib ketgan",
 "Shaharlarning haddan tashqari kengayishi; qishloq aholisi ommaviy ko‘chib ketgan",
 "Yerni xususiylashtirish zarurati; bozor islohotlarida narxlar erkinlashtirilgan","A",
 "Darslikka ko‘ra, istiqlol arafasida, hali mustabid tuzum hukmron bo‘lgan paytda aholini uy-joyli qilish masalasining yechimi topilib, oilalarga qo‘shimcha yer va tomorqa ajratilgan. Bu muammoning ildizi — aholining tez o‘sishi uzoq yillar davomida ish joylari va hayot ta’minoti uchun zarur shart-sharoitlar yaratish bilan mustahkamlanmagani. Aholi kamaymagan, aksincha yiliga o‘rtacha 2,8 foizga o‘sgan, ko‘pchiligi qishloqda yashagan.",
 "Aholi kamaymagan, tez o‘sgan; qishloqdan ommaviy ko‘chish darslikda qayd etilmagan; narx erkinlashuvi va bozor islohotlari mustaqillikdan keyingi davrga oid, 1989–1990-yillarga emas.")
q(94,"sabab_oqibat","Sabab-oqibat","tahlil",["E08-03","E08-14","E08-07"],"52–53",
 "Mustaqillik arafasida aholining tez o‘sishi bilan maktab va kasalxonalarning 60 foizi nobop binolarda bo‘lishi birgalikda qanday oqibatni kuchaytirgan?",
 "Aholi ko‘paygani sari xizmatlarga ehtiyoj oshib, eng oddiy sharoitlar ham yetishmay qolgan",
 "Ish joylari ortiqcha bo‘lgani uchun aholi daromadi oshib, xizmatlarni pullik olgan",
 "Muammo faqat shaharlarda sezilgan, chunki aholining ko‘pchiligi shaharda yashagan",
 "Aholi o‘sishi Ittifoq sur’atidan past bo‘lgani uchun bu muammo deyarli sezilmagan","A",
 "Darslikka ko‘ra, aholining tez o‘sishi uzoq yillar davomida ish joylari va hayot ta’minoti uchun zarur shart-sharoitlarni yaratish bilan mustahkamlanmagan. Ijtimoiy infratuzilma — sog‘liqni saqlash, xalq ta’limi, bog‘chalar og‘ir ahvolda bo‘lib, maktab va kasalxonalarning 60 foizi nobop binolarda edi. Aholi ko‘paygani sari bu obyektlarga ehtiyoj ortgan, natijada darslik ta’kidlaganidek, yashash uchun kerak bo‘lgan eng oddiy narsalar ham yetishmagan.",
 "Ish joylari ortiqcha emas, yetishmagan, daromadlar kamaygan; aholining ko‘pchiligi qishloqda yashagan; o‘sish Ittifoq sur’atidan uch barobardan ziyod yuqori bo‘lgan.")
q(81,"sabab_oqibat","Sabab-oqibat","tahlil",["E08-19","E08-20","E08-22"],"54",
 "Mustaqillikning dastlabki yillarida mahsulotlar eksportiga yuqori boj joriy etilishi va kundalik tovarlarning me’yorlangan sotilishi aholi uchun qanday ahamiyatga ega bo‘lgan?",
 "Asosiy oziq-ovqat va nooziq-ovqat mollari iste’moli muayyan darajada saqlab turilgan",
 "Tovarlar tashqi bozorga ko‘proq chiqarilib, aholining ichki ehtiyoji kamaygan",
 "Narxlar erkinlashtirilishi to‘xtatilib, pulning qadrsizlanishiga barham berilgan",
 "Eksportdan tushgan boj hisobidan barcha oilalarga yagona nafaqa to‘lab borilgan","A",
 "Darslikka ko‘ra, ichki iste’mol bozorini himoya qilish ijtimoiy himoyaning ikkinchi yo‘nalishi bo‘lib, oziq-ovqat va nooziq-ovqat mollari asosiy turlari iste’molini muayyan darajada saqlab turishga qaratilgan. Eksportni bojxona orqali nazorat qilish va yuqori boj tovarlarning tashqariga chiqib ketishini cheklagan, me’yorlangan savdo esa kundalik zarur tovarlarning aholiga taqsimlanishini ta’minlagan. Natijada narxlar erkinlashayotgan sharoitda aholi asosiy tovarlarsiz qolmagan.",
 "Boj eksportni ko‘paytirmagan, aksincha cheklagan; narxlar erkinlashtirilishi to‘xtatilmagan — shuning uchun daromadlar muntazam oshirilgan; yagona nafaqa bojlar bilan bog‘lanmagan va 1994-yildan joriy etilgan.")
# ---- xronologik (2 + asl #085) ----
q(83,"xronologik","Xronologiya","tahlil",["E08-61","E08-20","E08-25","E08-42","E08-54"],"54–59",
 "Ijtimoiy siyosatda ustuvor bo‘lgan yo‘nalishlarni xronologik tartibda joylashtiring: 1) yil nomlari orqali yolg‘iz keksalar, ehtiyojmand oilalar va faxriylarga e’tibor; 2) daromadlar va ichki iste’mol bozorini himoya qilish; 3) yordamni bolali va kam daromadli oilalarga mahalla orqali yo‘naltirish; 4) qishloqda imtiyozli uy-joy qurishning yangi bosqichi.",
 "2, 3, 1, 4","3, 2, 1, 4","2, 1, 3, 4","2, 3, 4, 1","A",
 "Iqtisodiy islohotlarning ilk bosqichida daromad olishni kafolatlash va ichki iste’mol bozorini himoya qilish asosiy vazifa bo‘lgan. 1994-yilga kelib yordam asosan bolalar va kam daromadli oilalarga yo‘naltirilib, mahalla orqali beriladigan bo‘lgan. 2005, 2007 va 2015-yillar nomlari yolg‘iz keksalar, ehtiyojmand oilalar va faxriylarga e’tiborni kuchaytirgan. 2016-yil 21-oktabr qarori esa qishloq qurilishida yangi bosqichni boshlab bergan.",
 "Yil nomlari 2005-yildan boshlangan, 1994-yildagi o‘zgarishdan keyin; ilk bosqich 1994-yildan oldin; uy-joyda yangi bosqich 2016-yilda — yil nomlaridan keyin.")
q(97,"xronologik","Xronologiya","tahlil",["E08-34","E08-52","E08-33","E08-38","E08-54"],"56–59",
 "Prezidentning 2006-yildagi qarori bilan tasdiqlangan yolg‘iz keksalar, pensioner va nogironlarni muhofaza qilish dasturi amal qilgan davr ichida quyidagilardan qaysi biri yuz bergan?",
 "«Sihat-salomatlik yili» doirasida uylarning ta’mirlanishi",
 "Qishloqda uy-joy qurilishini kengaytirish qarorining qabul qilinishi",
 "Yilning «Keksalarni e’zozlash yili» deb e’lon qilinishi",
 "Imtiyozli uy-joylar qurish dasturi qarorining qabul qilinishi","B",
 "2006-yilgi qaror 2007–2010-yillarga mo‘ljallangan dasturni tasdiqlagan. Qishloq joylarda uy-joy qurilishi ko‘lamini kengaytirish qarori 2009-yil 3-avgustda qabul qilingan, ya’ni shu davr ichiga to‘g‘ri keladi. «Sihat-salomatlik yili» — 2005-yil, dastur boshlanishidan oldin; «Keksalarni e’zozlash yili» — 2015-yil, imtiyozli uy-joylar dasturi qarori — 2016-yil, ya’ni dastur tugaganidan keyin. Tuzoq — qaror qabul qilingan 2006-yilni dastur davri deb hisoblash.",
 "2005-yil dastur boshlanishidan oldin, 2015 va 2016-yillar esa u tugaganidan keyin.")
# ---- ziddiyat (3) ----
q(84,"ziddiyat","Taqqoslash","baholash",["E08-26","E08-29","E08-27","E08-30"],"55–56",
 "O‘quvchi yozdi: «1994-yil sentabrda joriy etilgan yagona nafaqa faqat muhtoj bolali oilalarga, bolalar soniga qarab eng kam ish haqining 50–175 foizi miqdorida berildi». Bu fikrdagi xato qaysi javobda to‘g‘ri ko‘rsatilgan?",
 "Yagona nafaqa barcha bolali oilalarga joriy etilgan; 50–175 foiz 1997-yildan berilgan",
 "Yagona nafaqa faqat keksalarga berilgan; 50–175 foiz 1994-yildan berilgan",
 "Yagona nafaqa 1996-yilda joriy etilgan; 50–175 foiz ham shu yildan berilgan",
 "Yagona nafaqa barcha bolali oilalarga berilgan; 50–175 foiz 1994-yildan berilgan","A",
 "Darslikka ko‘ra, 1994-yil sentabridan yagona nafaqa muhtojlar uchungina emas, barcha bolali oilalar uchun joriy etilgan va mahalla orqali berilgan. Bolalar soniga qarab eng kam ish haqining 50 foizidan 175 foizigacha nafaqa esa 1996-yil dekabr farmoniga ko‘ra 1997-yildan yordamga muhtoj oilalarga belgilangan. O‘quvchi ikki xil chorani — 1994-yilgi yagona nafaqa va 1997-yildan berilgan nafaqani — aralashtirib yuborgan.",
 "Yagona nafaqa keksalarga emas, bolali oilalarga; u 1996-yilda emas, 1994-yilda joriy etilgan; 50–175 foizli nafaqa 1994-yildan emas, 1997-yildan berilgan.")
q(72,"ziddiyat","Taqqoslash","baholash",["E08-53","E08-52","E08-54"],"59",
 "O‘quvchi yozdi: «2016-yil 21-oktabrdagi qaror asosida 2009–2016-yillarda qishloqda 70 mingga yaqin namunaviy uy qurildi». Bu fikrdagi mantiqiy xato nimada?",
 "Qaror 2016-yil oxirida qabul qilingan, 2009–2016-yillar natijasi esa 2009-yilgi qaror bilan bog‘liq",
 "2009–2016-yillarda qishloqda umuman uy qurilmagan, faqat infratuzilma yangilangan",
 "2009–2016-yillarda qishloqda 70 ming emas, 700 mingga yaqin namunaviy uy qurilgan",
 "2016-yil 21-oktabr qarori uy-joyga emas, keksalarni ijtimoiy muhofaza qilishga oid","A",
 "2016-yil 21-oktabr qarori 2017–2021-yillarga mo‘ljallangan dasturni tasdiqlagan, shuning uchun u o‘zidan oldingi 2009–2016-yillar natijasining asosi bo‘la olmaydi. Darslikka ko‘ra, qishloq infratuzilmasini yangilash 2009-yil 3-avgustdagi qaror bilan boshlangan va 2009–2016-yillarda 70 mingga yaqin namunaviy uy qurilib, 83,5 mingdan ortiq oilaning sharoiti yaxshilangan. O‘quvchi hujjat va natija o‘rtasidagi xronologik izchillikni buzgan.",
 "70 mingga yaqin uy qurilgani darslikda aniq aytilgan; 700 ming — tomorqa olgan oilalar soni; 2016-yil qarori aynan qishloq uy-joyiga oid.")
q(73,"ziddiyat","Sabab-oqibat","baholash",["E08-09","E08-03","E08-07"],"52–53",
 "O‘quvchi yozdi: «Mustaqillik arafasida O‘zbekistonda aholi Ittifoqdagiga qaraganda sekin o‘sgani sababli ishchi kuchi yetishmay, ishlab chiqarish va daromadlar kamaydi». Bu fikrdagi xatoni tuzatgan javobni toping.",
 "Aholi Ittifoqdagidan uch barobardan ziyod tez o‘sgan, ish joylari esa yetishmay, ishsizlik ko‘paygan",
 "Aholi Ittifoqdagidan tez o‘sgan, shuning uchun ishchi kuchi ortib, daromadlar keskin oshgan",
 "Aholi Ittifoq sur’atida o‘sgan, ishchi kuchi yetarli bo‘lib, daromadlar o‘zgarmay qolgan",
 "Aholi sekin o‘sgan, lekin ishchi kuchi ortiqcha bo‘lgani uchun ishsizlik ko‘payib ketgan","A",
 "Darslikka ko‘ra, mustaqillik arafasida aholining o‘rtacha yillik o‘sishi 2,8 foiz bo‘lib, Ittifoq sur’atlaridan uch barobardan ziyod yuqori bo‘lgan. Muammo ishchi kuchining yetishmasligida emas, aksincha aholi o‘sishining ish joylarini ko‘paytirish bilan mustahkamlanmaganida edi. Natijada ishsizlar soni ko‘paygan, mehnat unumdorligi va daromadlar kamaygan.",
 "Daromadlar oshmagan, kamaygan; aholi Ittifoq sur’atida emas, undan tez o‘sgan; sekin o‘sish haqidagi da’vo darslikka zid.")
json.dump(Y,open(P+"yangi_5.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(len(Y))
