# Saqlangan / tahrirlangan / ko‘chirilgan asl savollar
# no: (yakuniy daraja, tur, be, kognitiv, bet, haqiqiy_daraja, qaror, mezonlar, muammo, fakt_xato, takror, sabab, distraktor_izoh, override)
S="SAQLASH"; T="TAHRIRLASH"; D="DARAJANI O‘ZGARTIRISH"; M="MANBA BILAN TEKSHIRISH"
K={}
def k(no,d,tur,be,kog,bet,hd,q,mez,muammo,fx,tk,sabab,di,ov=None):
    K[no]=dict(no=no,d=d,tur=tur,be=["E07-%02d"%b for b in be],kog=kog,bet=bet,hd=hd,qaror=q,mez=mez,muammo=muammo,fx=fx,
               takror=["trd_11_007#%03d"%x for x in tk],sabab=sabab,di=di,ov=ov or {})
BETX="manba_bet noto‘g‘ri ko‘rsatilgan (darslikda bir bet keyin)"
# ---------- 1-daraja
k(1,1,"Fakt",[1],"eslash","46",1,S,[],"—",False,[],"Bitta sana, distraktorlar shu mavzudagi yillar.","1996-yil — EIZ qonuni va paxta inqirozi yili, 2002-yil — mahalliylashtirish dasturi, 2008-yil — nochor korxonalarni sog‘lomlashtirish farmoni yili.")
k(2,1,"Fakt",[2],"eslash","46",1,S,[],"—",False,[],"Bitta sana; 2000/2001/2002 yaqin sanalari yaxshi distraktor.","2000-yil — islohotlarning keyingi bosqichi, 2001-yil — tarkibiy qayta qurish boshlangan yil, 2008-yil — real sektor korxonalari farmoni.")
k(3,1,"Fakt",[3],"eslash","46",1,S,[],"—",False,[],"Hujjat yili; distraktorlar mavzudagi boshqa yillar.","2002-yil — mahalliylashtirish dasturi, 2009-yil — yagona soliq 7 foizga tushirilgan yil, 2013-yil — «Jizzax» va «Angren» zonalari farmonlari.")
k(4,1,"Fakt",[4,3],"eslash","47",1,S,[],"—",False,[23,43,67],"Mexanizm mazmuni aniq; asl manba_bet 46 → 47 tuzatildi. Shu faktni takrorlagan #023, #043, #067 almashtirildi.","Mehnat jamoasiga aksiyalar imtiyozli sotilgan (xususiylashtirish imtiyozi), sug‘urta tashkilotlari soliqdan ozod qilingan; xorijiy kompaniyalarga sotish haqida darslikda gap yo‘q.")
k(5,1,"Fakt",[6],"eslash","47",1,S,[],"—",False,[44],"Bitta sana; manba_bet 46 → 47.","1996-yil — EIZ qonuni, 2000-yil — tadbirkorlik erkinligi kafolatlari qonuni, 2002-yil — mahalliylashtirish dasturi.")
k(6,1,"Fakt",[7],"eslash","47",1,S,[],"—",False,[],"Qonun yili; manba_bet 46 → 47.","1996-yil — EIZ qonuni, 2001-yil — tarkibiy qayta qurish boshlanishi, 2008-yil — real sektor farmoni.")
k(7,1,"Fakt",[10],"eslash","47",1,S,[],"—",False,[],"Qonun yili; manba_bet 46 → 47.","2000-yil — tadbirkorlik erkinligi kafolatlari qonuni, 2001-yil — tarkibiy qayta qurish; 2005-yil darslikda alohida voqea sifatida yo‘q.")
k(8,1,"Fakt",[11],"eslash","47",1,S,[],"—",False,[27,71],"Raqam; manba_bet 46 → 47. Uni arifmetikaga aylantirgan #027, #071 almashtirildi.","7 yil — EIZ imtiyozining yuqori chegarasi, 2 yil — tekshirishlarga moratoriy muddati; 5 yil darslikda bu imtiyozga aloqador emas.")
k(9,1,"Fakt",[14],"eslash","47",1,S,[],"—",False,[],"Bosqich yillari.","1996–2000 — II, 2000–2016 — III, 2016-yildan — IV bosqich.")
k(10,1,"Fakt",[21],"eslash","48",1,S,[],"—",False,[],"Bosqich yillari; manba_bet 47 → 48.","1991–1996 — I, 1996–2000 — II bosqich; 2001–2010 oralig‘i darslikda bosqich sifatida yo‘q.")
k(11,1,"Fakt",[17],"eslash","48",1,S,[],"—",False,[29,65],"Bitta fakt; manba_bet 47 → 48. Takrorlovchi #029, #065 almashtirildi.","1991–1996 — mulkdorlar sinfi, 2000–2016 — huquqiy kafolatlar, 2016-yildan keyin — jadal rivojlantirish va moratoriy bosqichi.")
k(13,1,"Fakt",[18],"eslash","48",1,S,[],"—",False,[12,31],"Raqam; 15/25 adashtiruvchi juftlik; manba_bet 47 → 48.","25 foiz — 1998–1999-yillardagi noqulay ob-havo natijasidagi eksport qisqarishi; 8 va 10 foiz — yagona soliq stavkalari.")
k(14,1,"Fakt",[19],"eslash","48",1,S,[],"—",False,[],"Raqam; manba_bet 47 → 48.","15 foiz — 1996-yilgi inqiroz natijasidagi daromad qisqarishi; 10 va 20 foiz darslikda bu voqeaga aloqador emas.")
k(15,1,"Fakt",[25],"eslash","49",1,S,[],"—",False,[],"Sana; distraktorlar mavzudagi boshqa sanalar; manba_bet 48 → 49.","2017-yil 7-dekabr — Prezidentning tadbirkorlik haqidagi so‘zlari, 2018-yil 1-yanvar — soliq monitoringi; 2-sentabr valuta qaroriga oid, lekin 2017-yil.")
k(16,1,"Fakt",[26],"eslash","49",1,S,[],"—",False,[],"Raqam; manba_bet 48 → 49.","3 yil — sug‘urta imtiyozi muddati; 1 va 5 yil darslikda moratoriyga aloqador emas.")
k(17,1,"Fakt",[28],"eslash","49",1,S,[6],"Tur «Tushuncha» deb noto‘g‘ri belgilangan (sana savoli)",False,[],"Mazmun saqlandi, tur «Fakt» ga tuzatildi; manba_bet 48 → 49.","2008-yil — «Navoiy» zonasi farmoni, 1991-yil — soliq tizimi, 2000-yil — tadbirkorlik qonuni yili.")
k(19,1,"Fakt",[40],"eslash","49",1,S,[],"—",False,[77],"Ikki sana farqini tekshiradi.","2-sentabr — qaror qabul qilingan kun; 18-iyul — soliq ma’muriyatchiligi farmoni sanasi; 1-sentabr darslikda yo‘q.")
k(20,1,"Fakt",[49],"eslash","52",1,S,[],"—",False,[],"Sana; manba_bet 50 → 52 (darslikning 52-beti).","2017-yil 18-iyul — farmon sanasi, 2017-yil 5-sentabr — valuta erkin almashtirila boshlangan kun, 2008-yil — Soliq kodeksi yangi tahriri.")
k(38,1,"Fakt",[36],"eslash","50",1,D,[6],"2-darajada, lekin ikki sonni eslash bilan yechiladi",False,[76],"1-darajaga ko‘chirildi; manba_bet 49 → 50.","Variantlarda hudud va zona soni almashtirilgan; 7 — darslikda nomi tilga olingan, loyihalar amalga oshirilgan zonalar soni.")
k(39,1,"Fakt",[31],"eslash","49",1,D,[6],"2-darajada, lekin bitta faktni eslash",False,[],"1-darajaga ko‘chirildi.","«Qo‘qon», «Hazorasp», «Urgut», «G‘ijduvon» — 2016-yil oktabr zonalari; «Navoiy» 2008-yilda erkin industrial-iqtisodiy zona sifatida tuzilgan.")
# ---------- 2-daraja
k(18,2,"Tushuncha",[55],"tushunish","51",2,D,[3,7],"Savolda «darslikda» so‘zi; #086 bilan takror; atama mazmunini tushunish 2-darajaga mos",False,[86],"Savol matni qayta yozildi, 2-darajaga ko‘chirildi; #086 almashtirildi.",
  "Valutani erkin almashtirish — konvertatsiya, qaytarmaslik sharti bilan pul berish — dotatsiya, uchish apparatlarini yo‘ldan olib borish — aeronavigatsiya.",
  {"savol":"«Logistika» atamasining ma’nosi qaysi javobda to‘g‘ri berilgan?"})
k(21,2,"Tushuncha",[1],"tushunish","46",2,S,[],"—",False,[],"Bosqich mazmunini tushunish; distraktorlar mavzu ichidan.","1996–2000 — keng xususiylashtirish bosqichi, 2008-yilgi farmon — nochor korxonalarni sog‘lomlashtirish, 2017-yil — valuta erkinlashuvi.")
k(22,2,"Tushuncha",[2],"tushunish","46",1,T,[5,10],"To‘g‘ri javob savol matnini so‘zma-so‘z takrorlaydi; «Yagona soliq to‘lovi dasturi», «Soliq monitoringi dasturi» — o‘ylab topilgan nomlar",False,[],"Dastur mohiyatini tushunishga qayta yozildi, distraktorlar darslikdagi boshqa choralardan olindi.",
  "Bankrot korxonalarni banklarga berish — 2008-yilgi farmon mexanizmi, imtiyozli hudud — erkin iqtisodiy zona, yagona soliqni pasaytirish — soliq siyosati chorasi.",
  {"savol":"Ishlab chiqarishni mahalliylashtirish dasturining mohiyati qaysi javobda to‘g‘ri ochib berilgan?",
   "A":"Chetdan keltiriladigan mahsulot o‘rnini bosuvchi mahsulotni respublikaning o‘zida ishlab chiqarish",
   "B":"Nochor korxonalarni tijorat banklariga sotish yoki ularning balansiga berish",
   "C":"Alohida hududda bojxona va soliq imtiyozlari bilan sanoat zonasini tuzish",
   "D":"Kichik korxonalar uchun yagona soliq to‘lovi stavkasini pasaytirish","kalit":"A",
   "izoh":"2002-yildan boshlangan dastur import o‘rnini bosuvchi mahsulotlar ishlab chiqarish hamda ishlab chiqarishni mahalliylashtirishni nazarda tutgan: chetdan olinadigan mahsulot o‘rnini respublikada ishlab chiqarilgan mahsulot egallaydi."})
k(24,2,"Sabab-oqibat",[5,3],"tushunish","47",2,T,[5],"Distraktorlar bema’ni («paxta eksportini 25 foizga oshirish», «soliq yukini 5 foizgacha tushirish»)",False,[83],"Distraktorlar shu farmon va xususiylashtirish choralari bilan almashtirildi; #083 takrori almashtirildi; manba_bet 46 → 47.",
  "Aksiyalarni imtiyozli sotish — xususiylashtirishdagi imtiyoz; bankrot korxonalarni banklarga berish — farmonning boshqa mexanizmi; uchta to‘lov o‘rniga yagona soliq — soliq tizimidagi o‘zgarish.",
  {"savol":"2008-yilgi farmonga ko‘ra xususiylashtirilgan obyektlarga narx belgilashning samarali mexanizmi nima maqsadda joriy etildi?",
   "A":"Mehnat jamoalariga aksiyalarni imtiyozli sotish uchun","B":"To‘g‘ridan-to‘g‘ri investitsiyalarni jalb etish uchun",
   "C":"Bankrot korxonalarni banklar balansiga o‘tkazish uchun","D":"Savdodagi uchta to‘lovni birlashtirish uchun","kalit":"B",
   "izoh":"Darslikka ko‘ra korxonalarni modernizatsiyalash va barqaror rivojlantirish uchun to‘g‘ridan-to‘g‘ri investitsiyalarni jalb etish maqsadida xususiylashtirilgan obyektlarga narx belgilashning samarali mexanizmi joriy etilgan."})
k(26,2,"Fakt",[8],"tushunish","47",2,S,[],"—",False,[84,25],"To‘rt xil topshirish shartini farqlashni talab qiladi; manba_bet 46 → 47. #084 takrori almashtirildi.","Ijara, aksiya yoki kredit evaziga topshirish darslikda tilga olinmagan; aksiyalar mehnat jamoasiga imtiyozli sotilgan, bepul emas.")
k(28,2,"Tushuncha",[14],"tushunish","47–48",2,S,[],"—",False,[66],"Bosqich mazmunini ajratish; #066 takrori almashtirildi.","Keng xususiylashtirish — II, moratoriy — IV, huquqiy kafolatlar va imtiyozli kredit — III bosqich.")
k(30,2,"Fakt",[22,7],"tushunish","48",2,S,[],"—",False,[70],"Qonun mazmuni; manba_bet 47 → 48. #070 takrori almashtirildi.","Darslikka ko‘ra mexanizm to‘xtatilmagan, markazlashtirilmagan va faqat chet elliklarga tegishli bo‘lmagan — u soddalashtirilgan.")
k(32,2,"Sabab-oqibat",[20,18,19],"tushunish","48",2,T,[5,7],"Distraktorlar bema’ni («erkin iqtisodiy zonalarni yopish»); #061 bilan takror",False,[61],"Savol va distraktorlar qayta yozildi; #061 almashtirildi; manba_bet 47 → 48.",
  "Valutani cheklovsiz almashtirish 2017-yilda, moratoriy 2018-yilda boshlangan; paxta eksportini ko‘paytirish haqida darslikda gap yo‘q — aksincha, eksport qisqargan.",
  {"savol":"1996–1999-yillarda paxta eksportidan valuta tushumi qisqargach, hukumat iqtisodiy siyosatida qaysi yo‘nalishga e’tibor kuchaytirildi?",
   "A":"Paxta ekin maydonlarini kengaytirib, xom paxta eksportini ko‘paytirishga","B":"Import o‘rnini bosuvchi ishlab chiqarish va valuta zaxirasini saqlashga",
   "C":"Xorijiy valutani cheklovsiz almashtirishga ruxsat berishga","D":"Tadbirkorlarni tekshirishga moratoriy e’lon qilishga","kalit":"B",
   "izoh":"Darslikka ko‘ra 1996-yilgi inqiroz va 1998–1999-yillardagi noqulay ob-havo tufayli valuta tushumi kamaygach, hukumat import o‘rnini bosuvchi ishlab chiqarishni qo‘llab-quvvatlashga, qiyinchilik bilan topilayotgan valuta zaxirasini saqlash va undan unumli foydalanishga e’tibor qaratgan."})
k(33,2,"Sabab-oqibat",[23],"tushunish","48",2,T,[5,6],"«Faqat ...» bilan boshlanuvchi zaif distraktorlar; tur «Taqqoslash» noto‘g‘ri; #068 bilan takror",False,[68],"Distraktorlar boshqa davr choralari bilan almashtirildi; #068 almashtirildi.",
  "3 yillik daromad solig‘i imtiyozi — 2002-yilda sug‘urta tashkilotlariga, moratoriy — 2018-yilda; kichik korxonalarni zonalarga ko‘chirish darslikda yo‘q.",
  {"savol":"Darslikka ko‘ra 2008-yildagi jahon moliyaviy-iqtisodiy inqirozi oqibatlarini yumshatish uchun kichik biznesga qanday ko‘mak berildi?",
   "A":"Bank kreditlaridan foydalanish kengaytirildi, yagona soliq stavkasi pasaytirildi","B":"Kichik korxonalar 3 yil muddatga daromad solig‘idan to‘liq ozod qilindi",
   "C":"Moliya-xo‘jalik faoliyatini tekshirishga ikki yillik moratoriy e’lon qilindi","D":"Kichik korxonalar erkin iqtisodiy zonalarga ko‘chirilib, bojdan ozod etildi","kalit":"A",
   "izoh":"Inqiroz oqibatlarini bartaraf etish uchun kichik biznes subyektlarining tijorat banklari kredit resurslaridan foydalanish imkoniyatlari kengaytirilgan, ishlab chiqarish bilan shug‘ullanuvchi kichik korxonalar uchun yagona soliq to‘lovi stavkasi yanada pasaytirilgan."})
k(34,2,"Tushuncha",[26],"tushunish","49",2,T,[5],"To‘g‘ri javob eng uzun va yagona rasmiy nom; ikki distraktor nomi o‘ylab topilgan",False,[16],"Savol «dastur → chora» shakliga keltirildi, distraktorlar darslikdagi boshqa hujjatlar choralaridan olindi.",
  "Ro‘yxatdan o‘tkazishni soddalashtirish — 2000-yilgi qonun, yagona soliqni pasaytirish — 2008-yil inqiroziga qarshi chora, sug‘urta imtiyozi — 2002-yil.",
  {"savol":"2018-yilda tasdiqlangan «Faol tadbirkorlik, innovatsion g‘oyalar va texnologiyalarni qo‘llab-quvvatlash yili» Davlat dasturida tadbirkorlar uchun qanday chora belgilandi?",
   "A":"Moliya-xo‘jalik faoliyatini tekshirishga moratoriy e’lon qilindi","B":"Davlat ro‘yxatidan o‘tkazish mexanizmi soddalashtirildi",
   "C":"Ishlab chiqaruvchi kichik korxonalarga yagona soliq pasaytirildi","D":"Sug‘urta tashkilotlari daromad solig‘idan ozod qilindi","kalit":"A",
   "izoh":"Darslikka ko‘ra shu Davlat dasturida tadbirkorlik subyektlarining moliya-xo‘jalik faoliyatini tekshirishga ikki yil muddatga moratoriy (to‘xtab turish) e’lon qilingan."})
k(35,2,"Tushuncha",[29,28],"tushunish","49",2,T,[5],"«Dotatsiya zonasi», «Soliq monitoringi hududi» — o‘ylab topilgan bema’ni distraktorlar",False,[81],"Distraktorlar darslikdagi real tushunchalar bilan almashtirildi; manba_bet 48 → 49.",
  "Maxsus industrial zonalar 2013-yildan tuzilgan va yangi texnologiya, maxsus sanoat mahsulotiga yo‘naltirilgan; logistika markazi — Navoiydagi intermodal markaz; xususiylashtirilgan obyekt — hudud emas, mulk.",
  {"savol":"1996-yilgi qonunga ko‘ra muayyan mintaqani jadal rivojlantirish uchun mamlakat va chet el kapitali, texnologiya va boshqaruv tajribasini jalb etishga mo‘ljallangan, alohida huquqiy tartibotli hudud qanday ataladi?",
   "A":"Erkin iqtisodiy zona","B":"Maxsus industrial zona","C":"Xalqaro logistika markazi","D":"Xususiylashtirilgan obyekt","kalit":"A",
   "izoh":"1996-yilgi «Erkin iqtisodiy zonalar to‘g‘risida»gi qonunga binoan erkin iqtisodiy zona — kapital, istiqbolli texnologiya va boshqaruv tajribasini jalb etish uchun tuziladigan, aniq ma’muriy chegaralari va alohida huquqiy tartiboti bo‘lgan maxsus ajratilgan hudud."})
k(36,2,"Fakt",[30],"tushunish","49",2,T,[5],"Distraktorlar o‘ylab topilgan («aeronavigatsiya markazi», «tezyurar poyezd markazi»)",False,[],"Ikki faktni bog‘lashga (zona maqomi + bunyod etilgan markaz) qayta yozildi.",
  "Maxsus industrial zona maqomi 2013-yilda «Jizzax» va «Angren»ga berilgan; maxsus iqtisodiy zona — atama, Navoiyga berilgan maqom emas; farmatsevtika korxonalari 2018-yilda boshqa hududlarda qurilmoqda.",
  {"savol":"2008-yilda Navoiy viloyatida qanday maqomdagi zona tashkil etildi va uning asosida nima bunyod etildi?",
   "A":"Erkin industrial-iqtisodiy zona; xalqaro intermodal logistika markazi","B":"Maxsus industrial zona; xalqaro intermodal logistika markazi",
   "C":"Erkin industrial-iqtisodiy zona; farmatsevtika korxonalari majmuasi","D":"Maxsus iqtisodiy zona; xalqaro intermodal logistika markazi","kalit":"A",
   "izoh":"Prezidentning 2008-yildagi «Navoiy viloyatida erkin industrial-iqtisodiy zona tashkil qilish to‘g‘risida»gi farmoni asosida «Navoiy» xalqaro intermodal logistika markazi bunyod etilgan."})
k(37,2,"Fakt",[33],"tushunish","50",2,S,[],"—",False,[75],"Oraliqning yuqori chegarasini tushunish; manba_bet 49 → 50.","3 yil — imtiyozning quyi chegarasi; 5 va 10 yil darslikda ko‘rsatilmagan.")
k(40,2,"Fakt",[45],"tushunish","51",2,S,[],"—",False,[93],"Fakt; manba_bet 50 → 51. #093 takrori almashtirildi.","1991-yilgi qonun va EIZ tajribasi deklaratsiya bilan bog‘lanmagan; darslikda MDH tajribasi haqida gap yo‘q.")
k(55,2,"Fakt",[34],"tushunish","50",2,D,[6],"3-darajada, lekin bitta faktni boshqa davr zonalaridan ajratish",False,[],"2-darajaga ko‘chirildi; manba_bet 49 → 50.","«Navoiy» — 2008, «Jizzax» va «Angren» — 2013-yil; «Zomin», «Nukus» — farmatsevtika korxonalari nomlarida.")
k(64,2,"Xronologiya",[46],"tushunish","51",2,D,[6],"4-darajada, lekin bitta ketma-ketlikni bilish yetarli",False,[58],"2-darajaga ko‘chirildi; manba_bet 50 → 51.","Stavka faqat kamayish tomon o‘zgargan: 10 → 8 → 7 (2009) → 5; boshqa ketma-ketliklarda o‘sish yoki tartib buzilishi bor.")
k(87,2,"Tushuncha",[50],"qo‘llash","46",2,D,[6],"5-darajada, lekin atama ta’rifini vaziyatga qo‘llash 2-daraja",False,[],"2-darajaga ko‘chirildi.","Investitsiya — foyda olish uchun kiritiladigan mablag‘, moratoriy — to‘xtab turish, konvertatsiya — valutani erkin almashtirish.")
k(91,2,"Sabab-oqibat",[47],"tushunish","51",2,D,[6],"5-darajada, lekin bitta hujjat mazmunini bilish yetarli",False,[],"2-darajaga ko‘chirildi; manba_bet 50 → 51.","Stavkalarni oshirish va bazani toraytirish strategiya maqsadiga zid; uchta to‘lovni tiklash darslikda yo‘q.")
k(92,2,"Sabab-oqibat",[48,47],"tushunish","51–52",2,D,[6],"5-darajada, lekin farmon maqsadini bilish yetarli",False,[],"2-darajaga ko‘chirildi; manba_bet 50 → 51–52.","3–7 yillik imtiyoz — zonalarga, 3 yillik daromad solig‘i imtiyozi — sug‘urta tashkilotlariga, 10 → 8 foiz — 2008-yildan keyingi stavka pasayishi.")
k(96,2,"Sabab-oqibat",[12],"tushunish","47",2,D,[6],"5-darajada, lekin ikki faktni eslash bilan yechiladi",False,[],"2-darajaga ko‘chirildi; manba_bet 46 → 47.","Harakatlar strategiyasi 2017-yilga oid; «jadal sakrash» va «davlat mulkini saqlab qolish» darslikdagi tadrijiy yo‘lga zid.")
# ---------- 3-daraja
k(41,3,"Taqqoslash",[1,3],"tahlil","46–47",3,S,[],"—",False,[],"Ikki bosqich mazmunini farqlash; ko‘zgu distraktor bor.","Teskari juftlik ikki hujjat mazmunini almashtiradi; valuta va soliq monitoringi — 2017–2018-yillar; erkin zonalar — 1996-yil qonuni va keyingi farmonlar.")
k(42,3,"Xronologiya",[1,2,3,31],"tahlil","46–49",3,S,[],"—",False,[82],"To‘rt voqea xronologiyasi.","Qolgan tartiblarda 2000 va 2002 yoki 2002 va 2008 o‘rni almashgan.")
k(46,3,"Taqqoslash",[16,17,21,22],"tahlil","48",3,S,[],"—",False,[],"Ikki bosqichni taqqoslash; manba_bet 47 → 48.","Teskari juftlik bosqichlarni almashtiradi; kichik mulkdorlar sinfi — I, moratoriy — IV bosqich.")
k(47,3,"Xronologiya",[14,17,22,26,13],"tahlil","47–49",3,S,[],"—",False,[],"To‘rt bosqich belgilari xronologiyasi.","2000-yilgi qonun (III) kredit uyushmalaridan (II) keyin, moratoriy (2018) eng oxirida.")
k(48,3,"Sabab-oqibat",[19,18],"tahlil","48",3,S,[],"—",False,[],"Ikki sababni farqlash talab qilinadi; manba_bet 47 → 48.","Narx tushishi 1996-yilgi inqirozga oid; import o‘rnini bosish — oqibat, sabab emas; banklar paxta savdosini to‘xtatgani darslikda yo‘q.")
k(50,3,"Taqqoslash",[25,26,21],"tahlil","48–49",3,S,[],"—",False,[],"Ikki bosqichni taqqoslash.","2000-yilgi qonun va 2008-yil choralari — III bosqich, dastlabki xususiy banklar — II bosqich.")
k(51,3,"Tushuncha",[54],"tahlil","51",3,S,[],"—",False,[72,73],"Ikki tushunchani farqlash; manba_bet 48 → 51 (atamalar izohi). #072, #073 takrorlari almashtirildi.","Teskari juftlik ta’riflarni almashtiradi; «ochiq tizim» va «imtiyoz-chegirma» erkin va maxsus iqtisodiy zonalar ta’rifiga oid.")
k(53,3,"Xronologiya",[28,30,31,34],"tahlil","49–50",3,S,[],"—",False,[89],"To‘rt hujjat xronologiyasi.","Qolgan tartiblarda 1996-yilgi qonun yoki 2013/2016-yil farmonlari o‘rni buzilgan.")
k(56,3,"Sabab-oqibat",[40,56],"qo‘llash","49, 51",3,S,[],"—",False,[77],"Atama ta’rifini voqeaga qo‘llash; manba_bet 50 → 49, 51.","Qaytarmaslik sharti bilan qoplash — dotatsiya, moddiy-texnik ta’minotni boshqarish — logistika; soliq bazasi bilan konvertatsiya bog‘liq emas.")
k(57,3,"Taqqoslash",[42],"tahlil","50",3,S,[],"—",False,[78],"Ikki hujjat va yilni farqlash; ko‘zgu distraktor bor. #078 takrori almashtirildi.","Teskari juftlik yillarni almashtiradi; tadbirkorlik qonuni — 2000, sug‘urta qonuni — 2002, EIZ qonuni — 1996-yil.")
k(59,3,"Xronologiya",[41,42,48,40],"tahlil","50–52",3,M,[1,4,11],"Kalit noto‘g‘ri: «2, 4, 1, 3» berilgan, izohning o‘zi 18-iyul 2-sentabrdan oldin ekanini tan oladi",True,[80],"Darslik bo‘yicha tekshirildi: 1991-yil avgust → 2008 → 2017-yil 18-iyul → 2017-yil 2-sentabr; kalit «2, 4, 3, 1» ga tuzatildi, savol va izoh qayta yozildi.",
  "2017-yil 18-iyuldagi farmon 2-sentabrdagi valuta qaroridan oldin; 2008-yilgi Soliq kodeksi tahriri 1991-yil soliq tizimidan keyin.",
  {"savol":"Soliq va valuta sohasidagi voqealarni xronologik tartibda joylashtiring: 1) valuta almashtirish to‘g‘risidagi qaror; 2) yangi tipdagi soliq tizimining yuzaga kelishi; 3) soliq ma’muriyatchiligi farmoni; 4) Soliq kodeksining yangi tahriri.",
   "A":"2, 4, 3, 1","B":"4, 2, 1, 3","C":"2, 1, 4, 3","D":"2, 4, 1, 3","kalit":"A",
   "izoh":"Yangi tipdagi soliq tizimi 1991-yil avgustda yuzaga kelgan, Soliq kodeksi 2008-yilda yangi tahrirda qabul qilingan. 2017-yilda avval 18-iyulda soliq ma’muriyatchiligi farmoni, so‘ng 2-sentabrda valuta qarori qabul qilingan. Demak, tartib: 2, 4, 3, 1."})
k(60,3,"Sabab-oqibat",[46],"tahlil","51",3,S,[],"—",False,[],"Choraning oqibatini baholash; manba_bet 50 → 51.","Darslikda soliq bazasi qisqarishi, deklaratsiyani bekor qilish yoki uchta to‘lovni tiklash haqida gap yo‘q — aksincha, rag‘batlantiruvchi omillar yaratilgan.")
k(62,3,"Taqqoslash",[18,19],"tahlil","48",3,D,[6],"4-darajada, lekin ikki sabab-raqam juftini farqlash 3-daraja talabi",False,[13,14],"3-darajaga ko‘chirildi; manba_bet 47 → 48.","Teskari juftliklar sabab yoki foizlarni almashtiradi; 2008-yilgi jahon inqirozi paxta eksportiga bog‘lanmagan.")
k(69,3,"Qo‘llash",[26,25,24],"tahlil","48–49",3,D,[6],"4-darajada, lekin uch faktni bog‘lash 3-daraja",False,[],"3-darajaga ko‘chirildi.","«Kichik biznes va xususiy tadbirkorlik yili» — III bosqich, 2016-yil farmoni — IV bosqichni boshlagan, 2017-yil farmoni — zonalarga oid.")
k(79,3,"Sabab-oqibat",[43,44],"tahlil","50",3,D,[3,6],"«Yangi tipdagi soliq tizimida» degan ifoda darslikdagi bog‘lanishni aniq bermaydi; ikki choralni bilish 3-daraja",False,[],"Savol aniqlashtirildi, 3-darajaga ko‘chirildi; manba_bet 49 → 50.",
  "Xarajatlar soliq bazasiga qo‘shilmagan, chiqarilgan; barcha korxonalarni 3 yilga ozod qilish darslikda yo‘q; savdoda bojxona to‘lovi emas, uchta to‘lov o‘rniga yagona soliq joriy etilgan.",
  {"savol":"Soliq tizimini takomillashtirishda korxonalar soliq yukini kamaytirish va savdodagi to‘lovlarni soddalashtirish uchun qanday choralar ko‘rildi?"})
k(85,3,"Tushuncha",[53],"tahlil","51",3,D,[6],"5-darajada, lekin ikki ta’rifni farqlash 3-daraja",False,[],"3-darajaga ko‘chirildi.","Teskari juftlik ta’riflarni almashtiradi; modernizatsiya va eksport-import — erkin industrial-iqtisodiy zonaga, yangi texnologiya — maxsus industrial zonaga xos.")
k(88,3,"Sabab-oqibat",[31,32],"tahlil","49–50",3,D,[6],"5-darajada, lekin hujjat maqsadini bilish 3-daraja",False,[],"3-darajaga ko‘chirildi; manba_bet 48 → 49–50.","Paxta eksporti — 1990-yillar muammosi, farmatsevtika korxonalari va logistika markazi boshqa hududlarga oid.")
k(94,3,"Qo‘llash",[24,25,21],"tahlil","48–49",3,D,[6],"5-darajada, lekin ikki hujjatni bosqichga joylash 3-daraja",False,[],"3-darajaga ko‘chirildi.","2011–2015-yillarga oid qaror III bosqichda (2000–2016), 5-oktabr farmoni IV bosqichni boshlagan.")
# ---------- 4-daraja
k(63,4,"Xronologiya",[28,7,10,31],"tahlil","47–49",4,S,[],"—",False,[],"To‘rt hujjatning yillarini aniqlab tartiblash; manba_bet 46 → 47–49.","Qolgan tartiblarda 1996 va 2000 yoki 2000 va 2002 o‘rni almashgan.")
k(74,4,"Xronologiya",[30,31,39],"tahlil","49–50",4,S,[],"—",False,[52],"Uch zona maqomi va qayta nomlanish sanasini bog‘lash. #052 takrori almashtirildi.","«Navoiy» maxsus industrial zona bo‘lmagan; nomlar 2013 yoki 2017-yilda emas, 2016-yilda birxillashtirilgan.")
k(97,4,"Qo‘llash",[2,6,46,16],"tahlil","46–51",4,D,[6],"5-darajada; to‘rt fikrni darslik bilan solishtirish 4-daraja talabi",False,[],"4-darajaga ko‘chirildi.","2-fikr xato — daromad solig‘i stavkalari kamaytirilgan; 4-fikr xato — II bosqich 1996–2000-yillar.")
k(100,4,"Qo‘llash",[34,30,28,33],"tahlil","49–50",4,D,[6],"5-darajada; to‘rt fikrni tekshirish 4-daraja talabi",False,[],"4-darajaga ko‘chirildi.","2-fikr xato — «Navoiy» markazi 2008-yilgi farmon asosida; 4-fikr xato — imtiyoz muddati investitsiya miqdoriga bog‘liq.")
# ---------- 5-daraja
k(95,5,"Manba tahlili",[27,26,25],"baholash","49–50",5,T,[6,9],"Iqtibos mazmunini savolda bermay, uning birinchi gapini javob qilib qo‘ygan — eslash bilan yechiladi",False,[],"Manba tahliliga aylantirildi: to‘liq iqtibos berilib, uning keyingi yildagi amaliy ifodasi so‘raladi.",
  "Ro‘yxatdan o‘tishni soddalashtirish — 2000-yil, sug‘urta imtiyozi — 2002-yil, bankrot korxonalar mexanizmi — 2008-yil; ular iqtibosdan oldingi davrga oid.",
  {"savol":"Parcha: «Tadbirkorlik yo‘lidagi har qanday to‘siqlarni olib tashlash davlat rahbari sifatida mening eng katta vazifamdir. Tadbirkor yo‘liga to‘siq bo‘lish davlatga xiyonat sifatida qaraladi» (Sh. Mirziyoyev, 2017-yil 7-dekabr). Bu yondashuv keyingi yili qaysi chorada aks etgan?",
   "A":"Tadbirkorlarning moliya-xo‘jalik faoliyatini tekshirishga ikki yillik moratoriy e’lon qilindi",
   "B":"Tadbirkorlik subyektlarini davlat ro‘yxatidan o‘tkazish mexanizmi soddalashtirildi",
   "C":"Sug‘urta tashkilotlari uch yil muddatga daromad solig‘idan ozod qilindi",
   "D":"Bankrot korxonalarni tijorat banklari balansiga berish mexanizmi belgilandi","kalit":"A",
   "izoh":"Iqtibos 2017-yil 7-dekabrga oid bo‘lib, tadbirkor yo‘lidagi to‘siqlarni olib tashlashni davlat rahbarining asosiy vazifasi deb biladi. Keyingi yili — 2018-yilda tasdiqlangan «Faol tadbirkorlik, innovatsion g‘oyalar va texnologiyalarni qo‘llab-quvvatlash yili» Davlat dasturida tadbirkorlik subyektlarining moliya-xo‘jalik faoliyatini tekshirishga ikki yil muddatga moratoriy e’lon qilingan. Tekshiruvlarni to‘xtatib turish tadbirkor yo‘lidagi to‘siqni bevosita kamaytiradi. Qolgan choralar ham tadbirkorlikni qo‘llab-quvvatlaydi, lekin ular 2000, 2002 va 2008-yillarga oid."})
