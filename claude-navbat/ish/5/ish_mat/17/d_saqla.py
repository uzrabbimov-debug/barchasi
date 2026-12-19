# Saqlangan / ko‘chirilgan / tahrirlangan asl savollar ma’lumoti
# n: (yakuniy daraja, holat, qaror, be_idlar, kognitiv, tur, manba_bet, distraktor_izoh, audit{...}, tahrir{...})
S = {}
def k(n, d, holat, qaror, be, kog, tur, bet, dist, haq=None, buz=(), muammo="—", sabab="", takror=(), tahrir=None, izoh=None):
    S[n] = dict(d=d, holat=holat, qaror=qaror, be=list(be), kog=kog, tur=tur, bet=bet, dist=dist,
                haq=haq if haq else d, buz=list(buz), muammo=muammo, sabab=sabab, takror=list(takror),
                tahrir=tahrir or {}, izoh=izoh)

SQ = "Sifatli eslash savoli: bitta element, bir jinsli sana/nom distraktorlari, kalit darslikka mos. manba_bet darslik [bet] belgisiga ko‘ra tuzatildi."
# ---------- 1-daraja: hammasi saqlandi
k(1, 1, "saqlandi", "SAQLASH", ["E17-02"], "eslash", "Fakt", "102", "1993 — Xorazm teatri yili; 1994 — Qashqadaryo va Namangandagi guruhlar; 2001 — Surxondaryo teatri yili.", sabab=SQ)
k(2, 1, "saqlandi", "SAQLASH", ["E17-03"], "eslash", "Fakt", "102", "1991 va 1993 — Farg‘ona va Xorazm teatrlari ochilgan yillar; 1994-yilda faqat qo‘g‘irchoq guruhlari tuzilgan.", sabab=SQ)
k(3, 1, "saqlandi", "SAQLASH", ["E17-05"], "eslash", "Fakt", "102", "2009 — forumlar saroyi, 2011 — Ma’rifat markazi, 2014 — Farg‘onadagi Teatr-konsert saroyi yili.", sabab=SQ)
k(4, 1, "saqlandi", "SAQLASH", ["E17-06"], "eslash", "Fakt", "102", "1991 — Farg‘ona qo‘g‘irchoq teatri, 1996 — «O‘zbeknavo» va Temuriylar tarixi muzeyi, 2009 — forumlar saroyi yili.", sabab=SQ)
k(5, 1, "saqlandi", "SAQLASH", ["E17-07"], "eslash", "Fakt", "102", "2011 — Ma’rifat markazi, 2014 — Teatr-konsert saroyi, 1993 — «Turkiston» saroyi ochilgan yil.", sabab=SQ)
k(6, 1, "saqlandi", "SAQLASH", ["E17-09"], "eslash", "Fakt", "102", "2009 va 2011 — forumlar saroyi va Ma’rifat markazi, 2015 — katta teatrning qayta ochilishi.", sabab=SQ)
k(7, 1, "saqlandi", "SAQLASH", ["E17-10"], "eslash", "Fakt", "102", "2017 — birlashma tugatilgan yil; 2001 — «Milliy teatr» maqomi; 1991 — Farg‘ona qo‘g‘irchoq teatri.", sabab=SQ)
k(8, 1, "saqlandi", "SAQLASH", ["E17-12"], "eslash", "Fakt", "103", "1998 — teatr farmoni, 1999 — rus drama teatri binosi, 2014 — 100 yillik haqidagi qaror yili.", sabab=SQ)
k(9, 1, "saqlandi", "SAQLASH", ["E17-15"], "eslash", "Fakt", "103", "Yoshlar teatri, Ilhom teatri va «Eski masjid» — xalqaro aloqalarda faol jamoalar, harbiy teatr-studiya emas.", sabab=SQ)
k(10, 1, "saqlandi", "SAQLASH", ["E17-19"], "eslash", "Fakt", "103", "81 — teatrlarga ajratilgan milliard so‘m, 37 — teatrlar soni; 12 foiz matnda uchramaydi.", sabab=SQ)
k(11, 1, "saqlandi", "SAQLASH", ["E17-24"], "eslash", "Fakt", "104", "«O‘zbekraqs» — raqs birlashmasi (1997), «O‘zbekteatr» — teatr birlashmasi (1998), «O‘zbekkino» — kino agentligi (2004).", sabab=SQ)
k(12, 1, "saqlandi", "SAQLASH", ["E17-25"], "eslash", "Fakt", "104", "«O‘zbeknavo» — gastrol-konsert va estrada birlashmasi, «Sharq taronalari» — festival, «Hunarmand» — hunarmandlar uyushmasi.", sabab=SQ)
k(13, 1, "saqlandi", "SAQLASH", ["E17-28"], "eslash", "Fakt", "104", "Mart — tanlov o‘tkazila boshlagan oy; sentabr va iyun bayram kuni bilan bog‘lanmagan.", sabab=SQ)
k(14, 1, "saqlandi", "SAQLASH", ["E17-30"], "eslash", "Fakt", "104–105", "Shahrisabzda maqom festivali o‘tkaziladi; Toshkent va Qo‘qonda 1992-yilgi ko‘rik-tanlovlar bo‘lgan.", sabab=SQ)
k(15, 1, "saqlandi", "SAQLASH", ["E17-34"], "eslash", "Fakt", "105", "Samarqand — «Sharq taronalari» shahri; Termiz va Buxoro maqom festivali bilan bog‘lanmagan.", sabab=SQ)
k(16, 1, "saqlandi", "SAQLASH", ["E17-32"], "eslash", "Fakt", "105", "2009 — Navro‘z va Katta ashula, 2014 — Askiya, 2017 — maqom san’ati markazi tuzilgan yil.", sabab=SQ)
k(17, 1, "saqlandi", "SAQLASH", ["E17-36"], "eslash", "Fakt", "105", "1997 — Badiiy akademiya, 2001 — «O‘zbeknavo» estrada birlashmasi, 2004 — «O‘zbekkino» agentligi.", sabab=SQ)
k(18, 1, "saqlandi", "SAQLASH", ["E17-39"], "eslash", "Fakt", "105", "2002 — Toshkent foto uyi, 2004 — tasviriy san’at galereyasi, 1996 — «O‘zbeknavo» gastrol-konsert birlashmasi.", sabab=SQ)
k(19, 1, "saqlandi", "SAQLASH", ["E17-42"], "eslash", "Fakt", "106", "1997 — Badiiy akademiya, 2002 — konservatoriya, 2017 — agentlikka 12,4 mlrd so‘m ajratilgan yil.", sabab=SQ)
k(20, 1, "saqlandi", "SAQLASH", ["E17-50"], "eslash", "Fakt", "107", "2010 — «Ijod» fondi tuzilgan yil, 2017 — «Yosh kitobxon» tanlovi boshlangan yil.", sabab=SQ)

S2 = "O‘rta daraja uchun mos: tushunish/bog‘lash, bir jinsli distraktorlar, kalit darslikka mos. manba_bet tuzatildi."
# ---------- 2-daraja
k(22, 2, "saqlandi", "SAQLASH", ["E17-03"], "tushunish", "Fakt", "102", "Farg‘ona (1991) va Xorazmda (1993) davlat teatrlari ochilgan; Surxondaryo teatri 2001-yilda ochilgan.", sabab=S2)
k(23, 2, "tahrirlandi", "TAHRIRLASH", ["E17-04"], "tushunish", "Taqqoslash", "102", "Ilhom, Yoshlar va katta teatr binolari bu yillar bilan bog‘lanmagan; sanalari almashtirilgan juftlik ham xato.", sabab='Variantlar uzunligi tenglashtirildi, savol matni yangilandi; mazmun va kalit saqlandi. manba_bet tuzatildi.', buz=[5], muammo='To‘g‘ri javob boshqa variantlardan sezilarli uzun — taxmin bilan topiladi', tahrir=dict(savol='Poytaxtdagi qaysi teatrlarga 1999- va 2001-yillarda yangi binolar qurilgan?', A='1999 – O‘zbek akademik drama teatri, 2001 – rus drama teatri', B='1999 – Ilhom teatri, 2001 – O‘zbekiston akademik rus drama teatri', C='1999 – rus drama teatri, 2001 – O‘zbek akademik drama teatri', D='1999 – katta teatr, 2001 – O‘zbekiston Yoshlar teatri', kalit='C'))
k(24, 2, "tahrirlandi", "TAHRIRLASH", ["E17-08"], "tushunish", "Tushuncha", "102", "Forumlar saroyi (2009), «Turkiston» saroyi (1993) va Teatr-konsert saroyi (2014) — Ma’rifat markazidan alohida maskanlar.", sabab='Variantlar uzunligi tenglashtirildi, savol matni yangilandi; mazmun va kalit saqlandi. manba_bet tuzatildi.', buz=[5], muammo='To‘g‘ri javob boshqa variantlardan sezilarli uzun — taxmin bilan topiladi', tahrir=dict(savol='Ma’rifat markazi majmuasi (2011) tarkibiga qaysi ikki muassasa kiradi?', A='Teatr-konsert saroyi va Alisher Navoiy nomidagi Milliy kutubxona', B='“O‘zbekiston” xalqaro forumlar saroyi va Simpoziumlar saroyi', C='“Turkiston” saroyi va Alisher Navoiy nomidagi Milliy kutubxona', D='Simpoziumlar saroyi va Alisher Navoiy nomidagi Milliy kutubxona', kalit='D'))
k(26, 2, "tahrirlandi", "TAHRIRLASH", ["E17-11"], "tushunish", "Sabab-oqibat", "102", "«Turon» Mudofaa vazirligi huzurida tuzilgan; «Milliy teatr» maqomi drama teatriga berilgan; «O‘zbekkino» bilan birlashtirish tilga olinmagan.", sabab='Variantlar uzunligi tenglashtirildi, savol matni yangilandi; mazmun va kalit saqlandi. manba_bet tuzatildi.', buz=[5], muammo='To‘g‘ri javob boshqa variantlardan sezilarli uzun — taxmin bilan topiladi', tahrir=dict(savol='2017-yilda “O‘zbekteatr” faoliyatining tanqidiy o‘rganilishi qanday natijaga olib keldi?', A='Birlashma tugatilib, vazifalari Madaniyat vazirligiga o‘tkazildi', B='Birlashma Mudofaa vazirligi huzuridagi teatr-studiyaga aylantirildi', C='Birlashma “O‘zbekkino” milliy agentligi bilan birlashtirildi', D='Birlashmaga “Milliy teatr” maqomi berilib, budjeti oshirildi', kalit='A'))
k(27, 2, "tahrirlandi", "TAHRIRLASH", ["E17-14"], "tushunish", "Fakt", "103", "Qo‘g‘irchoq tomoshalari — viloyat qo‘g‘irchoq teatrlariga, harbiylar uchun tomosha — «Turon»ga xos.", sabab='Variantlar uzunligi tenglashtirildi, savol matni yangilandi; mazmun va kalit saqlandi. manba_bet tuzatildi. Tur «Qo‘llash» → «Fakt».', buz=[5], muammo='To‘g‘ri javob boshqa variantlardan sezilarli uzun — taxmin bilan topiladi', tahrir=dict(savol='Qashqadaryodagi “Eski masjid” teatr-studiyasi darslikda qaysi faoliyati bilan ajratib ko‘rsatilgan?', A='Xalqaro madaniy munosabatlarda qatnashishi', B='Viloyatda qo‘g‘irchoq tomoshalari yaratishi', C='Harbiylar va ularning oilalariga xizmat qilishi', D='Teatr binolarini ta’mirlashda qatnashishi', kalit='A'))
k(28, 2, "saqlandi", "SAQLASH", ["E17-22"], "tushunish", "Fakt", "104", "Milliy soz — martda Toshkentda; askiya — iyunda Qo‘qonda; lapar-yalla — avgustda Toshkentda.", sabab=S2, takror=["trd_11_017#029", "trd_11_017#067"])
k(29, 2, "tahrirlandi", "TAHRIRLASH", ["E17-22"], "tushunish", "Fakt", "104", "Folklor jamoalari Xorazmda, milliy soz va lapar-yalla ijrochilari Toshkentda bellashgan.", sabab=S2 + " #067 bilan takror — #067 almashtirildi.", takror=["trd_11_017#067"], buz=[5], muammo='To‘g‘ri javob boshqa variantlardan sezilarli uzun — taxmin bilan topiladi', tahrir=dict(savol='1992-yil iyun oyida Qo‘qon shahrida kimlarning ko‘rik-tanlovi bo‘lib o‘tdi?', A='Askiya, qiziqchi va masxarabozlarning', B='Mashhur san’atkorlar asarlari ijrochilarining', C='Folklor va etnografik jamoalarning', D='Lapar, yalla va qo‘shiq ijrochilarining', kalit='A'))
k(31, 2, "saqlandi", "SAQLASH", ["E17-35"], "tushunish", "Fakt", "105", "Maqom festivali 2018-yildan, «Sharq taronalari» 1997-yilgi qaror bilan; «Kamalak yulduzlari» — bolalar festivali.", sabab=S2)
k(32, 2, "saqlandi", "SAQLASH", ["E17-32"], "tushunish", "Fakt", "105", "Katta ashula va Navro‘z — 2009-yil, Boysun madaniy muhiti — 2008-yil.", sabab=S2)
k(34, 2, "saqlandi", "SAQLASH", ["E17-38"], "tushunish", "Fakt", "105", "«Asrlarga tengdosh navolar» va «Boqiy ovozlar» — 1992-yilgi tanlovlar; «Kamalak yulduzlari» — bolalar ijodiyoti festivali.", sabab=S2)
k(35, 2, "saqlandi", "SAQLASH", ["E17-41"], "tushunish", "Sabab-oqibat", "106", "Uy-joy, harbiy xizmatdan ozod etish va budjetdan oylik farmonda tilga olinmagan.", sabab=S2)
k(36, 2, "tahrirlandi", "TAHRIRLASH", ["E17-44"], "tushunish", "Fakt", "106", "Ijodkor ziyolilar bilan uchrashuv 2017-yil 3-avgustda bo‘lgan; teatr va muzey xodimlari bilan uchrashuv tilga olinmagan.", sabab='Variantlar uzunligi tenglashtirildi, savol matni yangilandi; mazmun va kalit saqlandi. manba_bet tuzatildi.', buz=[5], muammo='To‘g‘ri javob boshqa variantlardan sezilarli uzun — taxmin bilan topiladi', tahrir=dict(savol='Prezident Sh. Mirziyoyev 2017-yil 29-dekabr kuni kimlar bilan uchrashdi?', A='Milliy kino san’ati xodimlari va mutasaddilari', B='Ijodkor ziyolilar va Yozuvchilar uyushmasi a’zolari', C='Teatr arboblari va “O‘zbekteatr” rahbarlari', D='Muzey xodimlari va “O‘zbekmuzey” mutasaddilari', kalit='A'))
k(37, 2, "saqlandi", "SAQLASH", ["E17-53"], "tushunish", "Fakt", "107", "Madaniyat vazirligi, «O‘zbekkino» va «Ijod» fondi «Do‘stlar klubi»ni tuzgan tomonlar emas.", sabab=S2)
k(38, 2, "saqlandi", "SAQLASH", ["E17-52"], "tushunish", "Fakt", "107", "Boshqa yosh oraliqlari darslikdagi 10–30 yosh chegarasiga mos kelmaydi.", sabab=S2)
k(55, 2, "ko‘chirildi", "DARAJANI O‘ZGARTIRISH", ["E17-48"], "tushunish", "Fakt", "107", "Muhammad Ali, T. Malik, U. Azim — romannavis va shoirlar; Oripov, Yoqubov, Qodirov — tarixiy asarlar mualliflari; Said Ahmad, Vohidov, Yusuf — yalovbardorlar.",
  haq=2, buz=[6], muammo="Faqat nomlarni eslash talab qilinadi — 3-daraja talabiga javob bermaydi", sabab="Mazmuni to‘g‘ri, 2-darajaga ko‘chirildi. #089 bilan takror (#089 almashtirildi).", takror=["trd_11_017#089"])
k(56, 2, "ko‘chirildi", "DARAJANI O‘ZGARTIRISH", ["E17-47"], "tushunish", "Taqqoslash", "107", "Said Ahmad, Abdulla Oripov va Erkin Vohidov — O‘zbekiston qahramonlari sifatida tilga olingan.",
  haq=2, buz=[6, 7], muammo="Bitta faktni farqlash — 2-daraja; #091 bilan mazmunan bir xil", sabab="2-darajaga ko‘chirildi; takrori #091 almashtirildi.", takror=["trd_11_017#091"])
k(60, 2, "ko‘chirildi", "DARAJANI O‘ZGARTIRISH", ["E17-59"], "tushunish", "Fakt", "108", "1998 — «O‘zbekmuzey» va muzeylar farmoni yili; ikki til yoki fransuz tili darslikka zid.",
  haq=2, buz=[6, 7], muammo="Eslash savoli 3-darajada; #093 bilan takror", sabab="2-darajaga ko‘chirildi; takrori #093 almashtirildi.", takror=["trd_11_017#093"])
k(88, 2, "ko‘chirildi", "DARAJANI O‘ZGARTIRISH", ["E17-21"], "tushunish", "Fakt", "104", "«Boqiy ovozlar» — aprelda mashhur san’atkorlar asarlari ijrochilari; lapar va yalla ijrochilari avgustda bellashgan.",
  haq=2, buz=[6], muammo="MS+ darajada nom va ishtirokchini eslash — tahlil talab qilinmaydi", sabab="Sifatli juftlash savoli, 2-darajaga ko‘chirildi.")
k(90, 2, "ko‘chirildi", "DARAJANI O‘ZGARTIRISH", ["E17-46"], "tushunish", "Fakt", "106", "Erkin Vohidov va Said Ahmad — yalovbardorlar qatorida, Muhammad Ali — romannavis sifatida tilga olingan.",
  haq=2, buz=[6], muammo="MS+ darajada mualliflar ro‘yxatini eslash", sabab="2-darajaga ko‘chirildi.")
k(96, 2, "ko‘chirildi", "DARAJANI O‘ZGARTIRISH", ["E17-16"], "tushunish", "Fakt", "103", "45 foiz — 2018-yilgi qaror natijasi; «O‘zbekteatr» tiklanmagan, aksincha tugatilgan; harbiy teatr-studiya faqat «Turon».",
  haq=2, buz=[6], muammo="MS+ darajada hujjat mazmunini eslash", sabab="2-darajaga ko‘chirildi.")

# ---------- 3-daraja
S3 = "3-daraja uchun mos: bir nechta faktni bog‘lash talab etiladi. manba_bet tuzatildi."
k(41, 3, "saqlandi", "SAQLASH", ["E17-06", "E17-07", "E17-08", "E17-09"], "tahlil", "Xronologiya", "102", "Forumlar saroyi (2009) Ma’rifat markazidan (2011) oldin, Teatr-konsert saroyi (2014) esa eng oxirida ochilgan.",
  sabab=S3 + " #062 bilan takror — #062 almashtirildi.", takror=["trd_11_017#062"])
k(44, 3, "tahrirlandi", "TAHRIRLASH", ["E17-17", "E17-66"], "tushunish", "Sabab-oqibat", "103", "Teatr va kinoni yagona agentlikka birlashtirish, muzeylarni homiylarga berish, festivallarni poytaxtga cheklash qarorda yo‘q.",
  haq=3, buz=[5], muammo="Distraktorlar bema’ni («muzeylarni xususiylashtirish»), to‘g‘ri javob boshqalardan ancha uzun", sabab="Variantlar bir jinsli va teng uzunlikda qilindi, savol matni yangilandi.",
  tahrir=dict(savol="Prezidentning “Madaniyat va san’at sohasini yanada rivojlantirish va takomillashtirishga doir chora-tadbirlar to‘g‘risida”gi qarori qanday maqsadni ko‘zlagan?",
              A="Teatr va kino sohalarini yagona davlat agentligiga birlashtirish", B="Muzeylarni budjetdan moliyalashni to‘xtatib, homiylarga topshirish",
              C="Xalqaro festivallarni faqat poytaxtda o‘tkazishni joriy etish", D="Madaniyatning jamiyatdagi o‘rnini oshirish, yoshlarni tarbiyalash", kalit="D"),
  izoh="Qaror madaniyat muassasalari faoliyatini tashkil etish, madaniyat va san’atning jamiyat hayotidagi o‘rni va ahamiyatini oshirish, yosh avlodni milliy va umuminsoniy qadriyatlarga sadoqat ruhida tarbiyalash maqsadida qabul qilingan.")
k(47, 3, "tahrirlandi", "TAHRIRLASH", ["E17-25", "E17-24", "E17-26"], "tahlil", "Taqqoslash", "104", "«O‘zbeknavo» gastrol-konsert birlashmasi — 1996, estrada birlashmasi va Kengash — 2001, davlat konservatoriyasi — 2002-yil.",
  haq=2, buz=[6], muammo="Asl ko‘rinishda bitta faktni eslash (2-daraja)", sabab="Juftliklarni yillar bo‘yicha taqqoslashga aylantirildi — 3-daraja talabiga moslandi.",
  tahrir=dict(savol="Qaysi juftlikdagi ikkala muassasa ham 1997-yilgi Prezident farmoni bilan tuzilgan?",
              A="“O‘zbekraqs” birlashmasi va “O‘zbeknavo” gastrol-konsert birlashmasi", B="Milliy estrada san’atini rivojlantirish Kengashi va raqs oliy maktabi",
              C="“O‘zbekraqs” va Toshkent davlat milliy raqs va xoreografiya oliy maktabi", D="“O‘zbeknavo” estrada birlashmasi va O‘zbekiston davlat konservatoriyasi", kalit="C"),
  izoh="1997-yilda Prezident farmoni bilan Mukarrama Turg‘unboyeva nomidagi “O‘zbekraqs” milliy raqs birlashmasi hamda Toshkent davlat milliy raqs va xoreografiya oliy maktabi birga tuzilgan.")
k(48, 3, "tahrirlandi", "TAHRIRLASH", ["E17-29", "E17-27"], "tushunish", "Sabab-oqibat", "104", "Estrada Kengashi 2001-yilda, «Sharq taronalari» 1997-yilgi qaror bilan tuzilgan; Askiyaning YuNESKO ro‘yxatiga kirishi bu tanlov bilan bog‘lanmagan.",
  haq=3, buz=[5], muammo="Distraktorlar bema’ni («folklor jamoalari to‘xtatildi», «festival bekor qilindi»)", sabab="Distraktorlar mavzu ichidagi haqiqiy, ammo bu tanlovga aloqasiz faktlar bilan almashtirildi.",
  tahrir=dict(savol="“O‘zbekiston – Vatanim manim” ko‘rik-tanlovining madaniy hayotdagi natijasi qaysi javobda to‘g‘ri ko‘rsatilgan?",
              A="Milliy estrada san’atini muvofiqlashtiruvchi Kengash tuzildi", B="Mustaqillikni madh etuvchi yuzlab qo‘shiqlarga turtki bo‘ldi",
              C="Samarqandda xalqaro musiqa festivali o‘tkaziladigan bo‘ldi", D="Askiyaning YuNESKO ro‘yxatiga kiritilishiga asos bo‘ldi", kalit="B"),
  izoh="1996-yil martdan o‘tkazilayotgan tanlov mustaqillikni, Vatanni anglash va ulug‘lash yo‘lidagi muhim qadam bo‘ldi va mustaqillikni madh etuvchi yuzlab qo‘shiqlar yaratilishiga turtki berdi.")
k(50, 3, "tahrirlandi", "TAHRIRLASH", ["E17-30", "E17-34"], "tahlil", "Taqqoslash", "104–105", "Ikkalasi ham Samarqandda emas; ikkalasi ham ikki yilda bir marta o‘tkaziladi; sanalar almashtirilgan variant xato.", sabab='Variantlar uzunligi tenglashtirildi, savol matni yangilandi; mazmun va kalit saqlandi. manba_bet tuzatildi.', buz=[5], muammo='To‘g‘ri javob boshqa variantlardan sezilarli uzun — taxmin bilan topiladi', tahrir=dict(savol='“Sharq taronalari” va Xalqaro maqom san’ati festivalini taqqoslang. Qaysi fikr to‘g‘ri?', A='Ikkalasi ham Samarqandda 1997-yilgi qaror bilan o‘tkaziladi', B='Birinchisi har yili, ikkinchisi esa har ikki yilda bir marta o‘tkaziladi', C='Birinchisi 2018-yildan, ikkinchisi 1997-yildan boshlab o‘tkaziladi', D='Birinchisi 1997-yilgi qaror bilan, ikkinchisi 2018-yildan o‘tkaziladi', kalit='D'))
k(51, 3, "saqlandi", "SAQLASH", ["E17-32"], "tahlil", "Taqqoslash", "105", "Shashmaqom va Boysun madaniy muhiti — 2008, Askiya — 2014-yil.",
  sabab="Beshta unsurni yillar bo‘yicha ajratish talab etiladi. #073 bilan takror — #073 almashtirildi.", takror=["trd_11_017#073"])
k(53, 3, "tahrirlandi", "TAHRIRLASH", ["E17-65"], "qo‘llash", "Tushuncha", "108", "Peshayvon — so‘zning kelib chiqishi, ayvoncha emas; sahna oldidagi qatorlar va lojalar atama izohida yo‘q.",
  haq=2, buz=[6, 7], muammo="Atama izohini eslash; #086 bilan takror", sabab="Atamani vaziyatda qo‘llashga aylantirildi; #086 almashtirildi.", takror=["trd_11_017#086"],
  tahrir=dict(savol="Teatr tomoshabinining chiptasida o‘rni “galereya” deb ko‘rsatilgan. Atama izohiga ko‘ra, u tomosha zalining qaysi qismida o‘tiradi?",
              A="Sahnaga eng yaqin oldingi qatorlarda", B="Zalning eng yuqori yarusida", C="Zalning o‘rtasidagi lojalarda", D="Bino oldidagi ochiq ayvonchada", kalit="B"),
  izoh="Galereya (fran. – peshayvon) atamasining ikki ma’nosi bor: binoning ikki qismini birlashtiruvchi usti yopiq uzun yo‘lak va tomosha zalida eng yuqorigi yarus. Teatr chiptasidagi galereya — zalning eng yuqori yarusi.")
k(54, 3, "tahrirlandi", "TAHRIRLASH", ["E17-64", "E17-63"], "qo‘llash", "Tushuncha", "108", "Galereya — yo‘lak yoki zalning yuqori yarusi, tadbir turi emas; atamalar almashtirilgan juftlik ham xato.",
  haq=2, buz=[6], muammo="Ta’riflarni eslash — 2-daraja", sabab="Atamalarni aniq vaziyatga qo‘llash topshirig‘iga aylantirildi.",
  tahrir=dict(savol="Qaysi atamalar quyidagi tadbirlarga mos keladi: 1) Samarqandda 66 mamlakat ijrochilari qatnashgan “Sharq taronalari”; 2) bir ilmiy muammo bo‘yicha turli mamlakat olimlari to‘plangan anjuman?",
              A="1 – festival, 2 – simpozium", B="1 – simpozium, 2 – festival", C="1 – festival, 2 – galereya", D="1 – galereya, 2 – simpozium", kalit="A"),
  izoh="Festival — san’at sohalaridagi eng yaxshi yutuqlar bo‘yicha tanlov va ko‘rikdan iborat ommaviy bayram; simpozium — biror ilmiy masala bo‘yicha xalqaro ilmiy kengash, ilmiy anjuman.")
k(57, 3, "tahrirlandi", "TAHRIRLASH", ["E17-51", "E17-53", "E17-44", "E17-19"], "tahlil", "Xronologiya", "103–107", "Kino xodimlari bilan uchrashuv (29-dekabr) ijodkor ziyolilar bilan uchrashuvdan (3-avgust) keyin; mehnat haqi qarori 2018-yilga tegishli.",
  haq=1, buz=[6, 9, 10], muammo="Sanalar savolning o‘zida berilgan — tartiblash bilimsiz bajariladi", sabab="Sanalar olib tashlandi, voqealar raqamlandi.",
  tahrir=dict(savol="Voqealarni vaqt bo‘yicha joylashtiring: 1) Prezidentning kino xodimlari bilan uchrashuvi; 2) kitobxonlik bo‘yicha komissiya tuzish haqidagi qaror; 3) Prezidentning ijodkor ziyolilar bilan uchrashuvi; 4) madaniyat xodimlari mehnat haqini oshirish haqidagi qaror.",
              A="2, 1, 3, 4", B="3, 2, 1, 4", C="2, 3, 4, 1", D="2, 3, 1, 4", kalit="D"),
  izoh="Komissiya haqidagi qaror — 2017-yil 12-yanvar, ijodkor ziyolilar bilan uchrashuv — 2017-yil 3-avgust, kino xodimlari bilan uchrashuv — 2017-yil 29-dekabr, mehnat haqini oshirish haqidagi qaror — 2018-yil 14-may.")
k(58, 3, "saqlandi", "SAQLASH", ["E17-55", "E17-58", "E17-59", "E17-56"], "tahlil", "Xronologiya", "107–108", "«O‘zbekmuzey» (1998) Temuriylar tarixi muzeyidan (1996) keyin, jurnal nashri (1999) esa Qatag‘on qurbonlari muzeyidan (2002) oldin.", sabab=S3)
k(59, 3, "tahrirlandi", "TAHRIRLASH", ["E17-58", "E17-60"], "tushunish", "Sabab-oqibat", "108", "Bepul kunlar va «Muzeylar haftaligi» 2014-yilgi qaror bilan belgilangan; eksponat sotib olish maqsad sifatida ko‘rsatilmagan.", sabab='Variantlar uzunligi tenglashtirildi, savol matni yangilandi; mazmun va kalit saqlandi. manba_bet tuzatildi.', buz=[5], muammo='To‘g‘ri javob boshqa variantlardan sezilarli uzun — taxmin bilan topiladi', tahrir=dict(savol='1998-yilda tuzilgan “O‘zbekmuzey” Respublika jamg‘armasining asosiy vazifasi nima edi?', A='Muzeylar faoliyatini muvofiqlashtirish, ilmiy-uslubiy yordam berish', B='Bolalar va ota-onalariga muzeylarga bepul kirishni ta’minlash', C='Har yili sentabrda “Muzeylar haftaligi”ni o‘tkazib, targ‘ibot qilish', D='Xorijiy muzeylardan eksponatlar sotib olib, muzeylarni boyitish', kalit='A'))
k(63, 3, "ko‘chirildi", "DARAJANI O‘ZGARTIRISH", ["E17-10", "E17-11"], "tushunish", "Sabab-oqibat", "102", "1996 — «O‘zbeknavo» yili; 2018 — «Turon» yili; vazifalar «O‘zbeknavo»ga emas, Madaniyat vazirligiga o‘tgan.",
  haq=3, buz=[6], muammo="Ikki faktni birlashtirish — 4-daraja emas, 3-daraja", sabab="3-darajaga ko‘chirildi.")
k(66, 3, "ko‘chirildi", "DARAJANI O‘ZGARTIRISH", ["E17-12", "E17-13"], "tushunish", "Taqqoslash", "103", "1998 — teatr farmoni yili, 2015 — katta teatrning qayta ochilishi; sanalari almashtirilgan juftlik xato.",
  haq=3, buz=[6], muammo="Ikki sanani juftlash — 3-daraja", sabab="3-darajaga ko‘chirildi.")
k(69, 3, "ko‘chirildi", "DARAJANI O‘ZGARTIRISH", ["E17-24", "E17-26"], "tushunish", "Taqqoslash", "104", "1997 — «O‘zbekraqs» yili, 2002 — konservatoriya yili; turlari almashtirilgan juftlik ham xato.",
  haq=3, buz=[6], muammo="Ikki sanani farqlash — 3-daraja", sabab="3-darajaga ko‘chirildi.")
k(77, 3, "ko‘chirildi", "DARAJANI O‘ZGARTIRISH", ["E17-50", "E17-52"], "tahlil", "Xronologiya", "107", "«Yosh kitobxon» 2017-yilda — uchalasidan eng keyingi; ilk kitoblarni chop etish fond tuzilganidan keyin boshlangan.",
  haq=3, buz=[6], muammo="Uch voqeani tartiblash — 3-daraja", sabab="3-darajaga ko‘chirildi.")
k(97, 3, "ko‘chirildi", "DARAJANI O‘ZGARTIRISH", ["E17-36", "E17-40"], "tahlil", "Taqqoslash", "105–106", "Badiiy akademiya — 1997, estrada birlashmasi — 2001, tasviriy san’at galereyasi — 2004-yil.",
  haq=3, buz=[6], muammo="Ikki faktni yil bo‘yicha bog‘lash — MS+ emas", sabab="3-darajaga ko‘chirildi.")
k(99, 3, "ko‘chirildi", "DARAJANI O‘ZGARTIRISH", ["E17-04", "E17-05"], "tahlil", "Xronologiya", "102", "O‘zbek drama teatri binosi (2001) rus drama teatri binosidan (1999) keyin, katta teatr esa 2015-yilda ochilgan.",
  haq=3, buz=[6], muammo="Uch sanani tartiblash — MS+ emas", sabab="3-darajaga ko‘chirildi.")
k(100, 3, "ko‘chirildi", "DARAJANI O‘ZGARTIRISH", ["E17-38"], "tushunish", "Tushuncha", "105", "«Zulfiya» va «Nihol» — davlat mukofotlari; «Sozlar navosi» — yosh musiqa ijrochilari ko‘rik-tanlovi.",
  haq=3, buz=[6], muammo="Nomlarni turi bilan juftlash — MS+ emas", sabab="3-darajaga ko‘chirildi.")

# ---------- 4-daraja
S4 = "4-daraja uchun mos: bir nechta yaqin faktni ajratish va baholash talab etiladi. manba_bet tuzatildi."
k(61, 4, "saqlandi", "SAQLASH", ["E17-02", "E17-03"], "tahlil", "Xronologiya", "102", "Xorazm (1993) Farg‘onadan (1991) keyin; Surxondaryo teatri (2001) guruhlardan (1994) keyin ochilgan.", sabab=S4)
k(65, 4, "tahrirlandi", "TAHRIRLASH", ["E17-15", "E17-19", "E17-33", "E17-52", "E17-11"], "tahlil", "Xronologiya", "103–107", "Maqom markazi, «Yosh kitobxon» va «O‘zbekteatr»ning tugatilishi 2017-yilga tegishli.", sabab='Variantlar uzunligi tenglashtirildi, savol matni yangilandi; mazmun va kalit saqlandi. manba_bet tuzatildi.', buz=[5], muammo='To‘g‘ri javob boshqa variantlardan sezilarli uzun — taxmin bilan topiladi', tahrir=dict(savol='Qaysi juftlikdagi ikkala voqea ham 2018-yilga tegishli?', A='“Yosh kitobxon” tanlovining tashkil etilishi, “Turon” teatr-studiyasining tuzilishi', B='O‘zbek milliy maqom san’ati markazining tuzilishi, maoshlarning 45 foizga oshirilishi', C='“Turon” teatr-studiyasining tuzilishi, xodimlar maoshining 45 foizga oshirilishi', D='“Turon” harbiy teatr-studiyasining tuzilishi, “O‘zbekteatr” birlashmasining tugatilishi', kalit='C'))
k(68, 4, "saqlandi", "SAQLASH", ["E17-20", "E17-22"], "tahlil", "Sabab-oqibat", "103–104", "Konservatoriya 2002-yilda o‘zgartirilgan; yuzlab qo‘shiqlarga turtki — «Vatanim manim» tanlovi; xalqaro festival saralovi tilga olinmagan.", sabab=S4)
k(70, 4, "saqlandi", "SAQLASH", ["E17-39", "E17-25", "E17-30", "E17-35", "E17-58"], "tahlil", "Xronologiya", "104–108", "«O‘zbeknavo» — 1996, simfonik festival va «O‘zbekmuzey» — 1998-yil.", sabab=S4)
k(71, 4, "saqlandi", "SAQLASH", ["E17-27", "E17-28"], "tahlil", "Xronologiya", "104", "Farmon (1996-yil 27-avgust) tanlov boshlanganidan (1996-yil mart) keyin chiqqan.", sabab=S4)
k(72, 4, "saqlandi", "SAQLASH", ["E17-30", "E17-34"], "tahlil", "Taqqoslash", "104–105", "Maqom festivali 2018-yildan Shahrisabzda; «Sharq taronalari» 1997-yilgi qaror bilan Samarqandda.", sabab=S4)
k(74, 4, "saqlandi", "SAQLASH", ["E17-39", "E17-40"], "tahlil", "Xronologiya", "105–106", "Foto uyi (2002) galereyadan (2004) oldin; Badiiy akademiya (1997) eng birinchi.", sabab=S4)
k(76, 4, "saqlandi", "SAQLASH", ["E17-42", "E17-43", "E17-18"], "tahlil", "Taqqoslash", "103–106", "1998 va 2018 — boshqa voqealar yili; 81 milliard so‘m — teatrlarga ajratilgan mablag‘.", sabab=S4)
k(78, 4, "saqlandi", "SAQLASH", ["E17-53", "E17-50", "E17-51"], "tahlil", "Sabab-oqibat", "107", "«Ijod» fondi 2010-yilda; komissiya 12-yanvar qarori bilan; kinoteatrlar 29-dekabr uchrashuvida muhokama qilingan.", sabab=S4)
k(79, 4, "saqlandi", "SAQLASH", ["E17-57", "E17-58", "E17-60"], "tahlil", "Sabab-oqibat", "107–108", "Bepul kunlar va «Muzeylar haftaligi» — 2014-yil; Temuriylar muzeyi — 1996-yil.", sabab=S4)
k(80, 4, "saqlandi", "SAQLASH", ["E17-60"], "tahlil", "Fakt", "108", "Haftalik avgustda emas; dam olish kunlari va barcha fuqarolar uchun bepul xizmat qarorda yo‘q.",
  sabab="Uch yaqin tafsilotni bir vaqtda ajratish talab etiladi; 4-darajada qoldirildi. manba_bet tuzatildi.")
k(98, 4, "ko‘chirildi", "DARAJANI O‘ZGARTIRISH", ["E17-22", "E17-32"], "tahlil", "Sabab-oqibat", "104–105", "Askiya 2009-yilda emas, 2014-yilda kiritilgan; Shashmaqom va Katta ashula — musiqa merosi, Qo‘qon tanlovi bilan bog‘lanmagan.",
  haq=4, buz=[6], muammo="Ikki bosqichli bog‘lash — 4-daraja, MS+ uchun chuqur tahlil yetishmaydi", sabab="4-darajaga ko‘chirildi.")

# Ichki ro‘yxat A)–D) harflari variant harflari bilan chalkashmasligi uchun raqamlarga o‘tkazildi (#041, #058)
import json as _j
_A = {int(t["asl_id"][-3:]): t for t in _j.load(open("/opt/claude-navbat/ish/5/ish_mat/17/asl.json", encoding="utf-8"))["testlar"]}
def _raqam(n, savol):
    t = _A[n]; tr = {"A": "1", "B": "2", "C": "3", "D": "4"}
    S[n]["tahrir"] = dict(savol=savol, **{h: ", ".join(tr[x] for x in t[h].split("–")) for h in "ABCD"}, kalit=t["kalit"])
    S[n]["izoh"] = t["izoh"]
    S[n].update(holat="tahrirlandi", qaror="TAHRIRLASH", buz=[3],
                muammo="Ichki ro‘yxat A)–D) harflari bilan belgilangan — variant harflari bilan chalkashadi (kalit muvozanatlanganda chalkashlik kuchayadi)",
                sabab="Ro‘yxat elementlari raqamlandi, mazmun va kalit saqlandi. manba_bet tuzatildi.")
_raqam(41, "Ma’naviyat maskanlarini ochilish yili bo‘yicha qadimgisidan yangisiga qarab joylashtiring: 1) Teatr-konsert saroyi; 2) “Turkiston” saroyi; 3) Ma’rifat markazi majmuasi; 4) “O‘zbekiston” xalqaro forumlar saroyi.")
_raqam(58, "Muzey ishiga oid voqealarni qadimgisidan yangisiga joylashtiring: 1) “Moziydan sado” nashri boshlandi; 2) Temuriylar tarixi davlat muzeyi ochildi; 3) Qatag‘on qurbonlari xotirasi muzeyi ochildi; 4) “O‘zbekmuzey” jamg‘armasi tuzildi.")
