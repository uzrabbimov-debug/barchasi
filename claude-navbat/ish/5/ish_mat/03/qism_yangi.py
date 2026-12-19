# Almashtirilgan asl savollar: audit ma'lumoti + o'rniga yozilgan yangi savol
A = []   # audit (asl savol muammosi)
def a(no, eski, hd, kog, be, mez, muammo, takror, sabab, fx=False):
    A.append(dict(no=no, eski=eski, hd=hd, kog=kog, be=be, mez=mez, muammo=muammo, takror=takror, sabab=sabab, fx=fx))
HIS = "Savolda kerakli raqamlar berilgan, yechim oddiy arifmetik amal; tarixiy bilim va tarixiy fikrlash talab etilmaydi, «Masala» turi tarix testiga xos emas."
a(24,2,1,"qo‘llash",["E03-08"],[6,9,10,12],HIS,["trd_11_003#002","trd_11_003#043"],"Arifmetik topshiriq; o‘rniga saylovlar ketma-ketligi sababini tahlil qiluvchi savol yozildi.")
a(32,2,1,"qo‘llash",["E03-25"],[6,9,12],HIS,["trd_11_003#010"],"Arifmetik; o‘rniga parlament davrlarini moslashtirish savoli yozildi.")
a(33,2,1,"qo‘llash",["E03-26"],[6,9,12],HIS,["trd_11_003#010","trd_11_003#092"],"Arifmetik; o‘rniga qamralmagan «afv» elementi bo‘yicha savol yozildi.")
a(43,3,1,"qo‘llash",["E03-08"],[6,9,10,12],HIS,["trd_11_003#024"],"Arifmetik; o‘rniga prezidentlik instituti haqidagi fikrdagi xatoni topish savoli yozildi.")
a(44,3,2,"eslash",["E03-07"],[7],"079 bilan mazmunan takror: ikkalasi ham I. Karimov nomzodini ko‘rsatgan tashkilotlarni tekshiradi.",["trd_11_003#079"],"Takror; o‘rniga Vazirlar Mahkamasining huquqiy asoslari (qamralmagan C elementlar) bo‘yicha savol yozildi.")
a(46,3,1,"qo‘llash",["E03-12","E03-14"],[3,4,9,12],"Savol grammatik buzilgan va ma’nosi noaniq («necha yilga saylov o‘tkazilgan 2015-yilgacha farq bor»); yechim — ayirish.",[],"Bir ma’noli emas; o‘rniga 2018-yil yanvaridagi ikki voqeani ajratish savoli yozildi.",fx=True)
a(47,3,2,"eslash",["E03-20","E03-21"],[7],"029 va 009 bilan takror: Oliy Kengash 150, Oliy Majlis 250 deputat.",["trd_11_003#029","trd_11_003#009"],"Takror; o‘rniga hokimiyatlar bo‘linishi haqidagi mantiqiy xatoni topish savoli yozildi.")
a(49,3,1,"qo‘llash",["E03-26"],[2,6,9,12],HIS+" Izohdagi «12 viloyat» ma’lumoti darslikda yo‘q.",["trd_11_003#062"],"Arifmetik; o‘rniga Prezidentning harbiy-xavfsizlik sohasidagi o‘rni haqida savol yozildi.")
a(51,3,1,"qo‘llash",["E03-38"],[6,9,12],HIS,[],"Arifmetik; o‘rniga Sh. Mirsaidovning «Bosh vazir maqomiga teng» lavozimi sababini tahlil qiluvchi savol yozildi.")
a(53,3,2,"tushunish",["E03-41","E03-47"],[7],"074 va 037 bilan takror: Oliy sud va Oliy xo‘jalik sudining birlashtirilishi.",["trd_11_003#074","trd_11_003#037"],"Takror; o‘rniga sud islohotlari bo‘yicha ko‘p fikrli tahlil savoli yozildi.")
a(54,3,1,"qo‘llash",["E03-50"],[6,9,12],HIS,["trd_11_003#065"],"Arifmetik; o‘rniga atamalarni (referendum, yurisdiksiya, doktrina) qo‘llash savoli yozildi.")
a(55,3,2,"eslash",["E03-46"],[6,7],"016 (sana) va 074 bilan bir xil faktlar; 3-daraja uchun sodda eslash.",["trd_11_003#016","trd_11_003#074"],"Takror; o‘rniga sudyalar muddati islohotining sabab-oqibatini tahlil qiluvchi MS+ savol yozildi.")
a(58,3,1,"qo‘llash",["E03-61"],[6,9,12],HIS,["trd_11_003#064"],"Arifmetik; o‘rniga Moskva voqealaridan «Vatan himoyachilari kuni»gacha sabab-oqibat zanjiri savoli yozildi.")
a(59,3,3,"tahlil",["E03-62","E03-63","E03-65"],[7],"076 bilan takror (o‘sha hujjatlar xronologiyasi, 076 to‘liqroq).",["trd_11_003#076"],"Takror; o‘rniga milliy xavfsizlik haqidagi fikrdagi xatolarni topish savoli yozildi.")
a(60,3,2,"tushunish",["E03-35"],[7],"052 va 035 bilan takror: 2003-yildan hukumatga Bosh vazir rahbarlik qilishi.",["trd_11_003#052","trd_11_003#035"],"Takror; o‘rniga sud islohoti davrlari haqidagi xato fikrni baholash savoli yozildi.")
a(61,4,1,"qo‘llash",["E03-20","E03-25"],[6,9,10,12],HIS,["trd_11_003#032"],"Arifmetik; o‘rniga parlament davrlari jadvali bo‘yicha xulosa savoli yozildi.")
a(62,4,1,"qo‘llash",["E03-26"],[2,6,7,9,12],HIS+" 049 bilan aynan takror; izohdagi «12 viloyat» darslikda yo‘q.",["trd_11_003#049"],"Arifmetik va takror; o‘rniga parlament haqidagi matndagi xatolarni topish savoli yozildi.")
a(63,4,1,"qo‘llash",["E03-49"],[6,9,12],HIS,[],"Arifmetik; o‘rniga sud islohoti maqsadi haqidagi manba tahlili savoli yozildi.")
a(64,4,1,"qo‘llash",["E03-61"],[6,9,12],HIS,["trd_11_003#058"],"Arifmetik; o‘rniga milliy xavfsizlik tushunchasi bo‘yicha manba tahlili savoli yozildi.")
a(65,4,1,"qo‘llash",["E03-50"],[6,9,12],HIS,["trd_11_003#054"],"Arifmetik; o‘rniga sud islohoti voqealari xronologiyasi va davrlash savoli yozildi.")
a(66,4,1,"qo‘llash",["E03-16","E03-08"],[6,9,12],HIS,[],"Arifmetik; o‘rniga prezidentlik vakolati va saylovlar faktlaridan xulosa savoli yozildi.")
a(67,4,2,"tushunish",["E03-35"],[6,7],"052 bilan deyarli so‘zma-so‘z takror (89-moddadan qism olib tashlanishining oqibati).",["trd_11_003#052"],"Takror; o‘rniga Vazirlar Mahkamasi maqomi haqidagi manba tahlili savoli yozildi.")
a(69,4,2,"eslash",["E03-22"],[3,6,7],"«Jadvalda» deyilgan, lekin jadval berilmagan; 030 bilan takror (fraksiyalar qaysi parlamentda tuzilgani).",["trd_11_003#030"],"Takror; o‘rniga palatalar va Bosh vazir nomzodini ko‘rish tartibi o‘rtasidagi sabab-oqibat savoli yozildi.")
a(70,4,2,"tushunish",["E03-11","E03-24"],[6,7],"045 bilan takror: 2002-yilgi referendumning ikki oqibati.",["trd_11_003#045"],"Takror; o‘rniga 2017-yilgi sud tizimi o‘zgarishlari bo‘yicha ko‘p faktli xulosa savoli yozildi.")
a(78,4,2,"eslash",["E03-03"],[6,7,11],"021 va 042 bilan takror (1-noyabr qonuni mazmuni); izoh to‘g‘ri javobni (apparatlar birlashtirilishi) asoslamaydi.",["trd_11_003#021","trd_11_003#042"],"Takror; o‘rniga 1-noyabr qonunidan parcha asosidagi manba tahlili savoli yozildi.")
a(80,4,2,"tushunish",["E03-18"],[6,7],"028 bilan takror: Prezident — uchala hokimiyatni muvofiqlashtiruvchi mustaqil organ.",["trd_11_003#028"],"Takror; o‘rniga Sh. Mirziyoyev faoliyatiga oid ko‘p faktli xulosa savoli yozildi.")
a(92,5,1,"qo‘llash",["E03-26","E03-25"],[6,9,10,12],HIS,["trd_11_003#033"],"Arifmetik; o‘rniga Qurolli Kuchlar shakllanish bosqichlari bo‘yicha savol yozildi.")
a(93,5,1,"qo‘llash",["E03-02"],[6,9,12],HIS,[],"Arifmetik; o‘rniga 1991-yilgi saylov haqidagi manba tahlili savoli yozildi.")

N = []   # yangi savollar
def n(no, d, tur, ms, kog, be, bet, savol, A_, B_, C_, D_, kalit, izoh, di, rasm=None):
    N.append(dict(no=no, daraja=d, tur=tur, ms_turi=ms, kognitiv=kog, be_idlar=be, manba_bet=bet, savol=savol,
                  A=A_, B=B_, C=C_, D=D_, kalit=kalit, izoh=izoh, distraktor_izoh=di, rasm=rasm))
# ---------- 4-daraja (11 ta)
n(32,4,"Taqqoslash",None,"tahlil",["E03-19","E03-20","E03-21","E03-22","E03-24"],"13–14",
  "Belgilarni parlament davrlari bilan moslang: 1) ilk bor fraksiyalar tuzildi; 2) 2002-yilgi referendum va Konstitutsiyaviy qonunlarga asoslandi; 3) Oliy Kengash deb atalib, 150 deputatdan iborat edi; 4) bir palatali, 250 deputatli edi. Davrlar: a) 1990–1994; b) 1995–2004; c) 2005-yildan.",
  "1–b, 2–c, 3–a, 4–b","1–c, 2–b, 3–a, 4–b","1–b, 2–c, 3–b, 4–a","1–a, 2–c, 3–a, 4–b","A",
  "Fraksiyalar 1995–2004-yillardagi 250 deputatli bir palatali Oliy Majlisda tuzilgan. 2002-yilgi referendum va Konstitutsiyaviy qonunlar 2005-yildan ishlagan ikki palatali parlamentga asos bo‘lgan, 150 deputatli Oliy Kengash esa 1990–1994-yillarga tegishli.",
  "Fraksiyalarni ikki palatali parlamentga yoki Oliy Kengashga bog‘lash, 250 va 150 deputat raqamlarini almashtirish — davrlar belgilarini chalkashtirishdan kelib chiqadi.")
n(24,4,"Sabab-oqibat",None,"tahlil",["E03-10","E03-09","E03-11","E03-12"],"12–13",
  "I. Karimov 1991-yil dekabrda Prezident etib saylangan. Nima uchun navbatdagi prezidentlik saylovi 2000-yil 9-yanvarda, undan keyingisi esa 2007-yil dekabrda o‘tkazildi?",
  "1995-yilgi referendum vakolatni 2000-yilgacha uzaytirgan, 2002-yilgi referendum esa muddatni 7 yilga oshirgan",
  "1995-yilgi referendum muddatni 7 yilga oshirgan, 2002-yilgi referendum esa vakolatni 2000-yilgacha uzaytirgan",
  "1991-yilgi qonun muddatni 7 yil qilib belgilagan, 2011-yilgi o‘zgarish esa uni 5 yilga qaytargan",
  "2000-yilgi saylov navbatdan tashqari o‘tkazilgan, 2002-yilgi referendum esa muddatni 5 yilga qisqartirgan","A",
  "1995-yil 26-martdagi referendum Prezident vakolatini 1997-yildan 2000-yilgacha uzaytirgan, shuning uchun saylov 2000-yil 9-yanvarda bo‘lgan. 2002-yil 27-yanvardagi referendum vakolatni 5 yildan 7 yilga uzaytirgani sababli keyingi saylov 2007-yil dekabrga to‘g‘ri keldi.",
  "Ikki referendum mazmunini almashtirish, 7 yillik muddatni 1991-yilgi qonunga bog‘lash yoki 2000-yilgi saylovni navbatdan tashqari deb hisoblash darslikka zid.")
n(33,4,"Tushuncha",None,"qo‘llash",["E03-49","E03-66"],"18, 21",
  "2017-yilda Prezident farmoni bilan 2 ming 700 nafar mahkum afv etildi. «Afv etish» atamasining ma’nosi va shu farmon haqidagi ma’lumotga ko‘ra qaysi fikr to‘g‘ri?",
  "Jinoiy ishlar sud hukmigacha to‘xtatildi; bunday farmon 2008-yilda ham qabul qilingan edi",
  "Jazolangan shaxslar jazodan ozod qilindi; afv to‘g‘risidagi qarorni Oliy sud qabul qildi",
  "Jazolangan shaxslar jazodan ozod qilindi; afv etilganlarning barchasi koloniyalardagi 956 kishi edi",
  "Jazolangan shaxslar jazodan ozod qilindi yoki jazosi yengillashdi; bunday farmon ilk bor qabul qilindi","D",
  "Afv etish — sud hukmi bilan jazo tayinlangan shaxsni javobgarlikdan ozod qilish yoki jazoni yengillashtirish, odatda davlat boshlig‘i qarori bilan. Darslikka ko‘ra, 2017-yilgi farmon mamlakat tarixida ilk marotaba qabul qilingan.",
  "Afv sud hukmidan keyin qo‘llanadi; qarorni Prezident qabul qilgan, Oliy sud emas; 956 kishi — afv etilgan 2 700 kishining bir qismi (koloniyalardagilar).")
n(44,4,"Tushuncha",None,"tahlil",["E03-30","E03-31","E03-34","E03-33"],"15–16",
  "Vazirlar Mahkamasiga oid fikrlardan qaysilari to‘g‘ri? 1) maqomi Konstitutsiyaning XX bobida belgilangan; 2) u haqidagi qonun ilk bor 2003-yilda qabul qilingan; 3) Rayosati Bosh vazir va o‘rinbosarlaridan iborat doimiy organ; 4) 1992–2003-yillarda uning raisi Bosh vazir bo‘lgan.",
  "1, 2","1, 3","2, 4","3, 4","B",
  "Darslikka ko‘ra, Vazirlar Mahkamasining konstitutsiyaviy-huquqiy maqomi Konstitutsiyaning XX bobida belgilangan, Rayosat esa Bosh vazir va o‘rinbosarlaridan iborat doimiy organ. «Vazirlar Mahkamasi to‘g‘risida»gi qonun 1993-yilda qabul qilingan (2003-yil — yangi tahriri), 1992–2003-yillarda Rais Prezident bo‘lgan.",
  "2-fikr qonunning yangi tahriri yilini qabul qilingan yil bilan adashtiradi; 4-fikr Bosh vazirni Rais deb ko‘rsatadi, holbuki sxemada Rais — Prezident.")
n(43,4,"Xronologiya",None,"tahlil",["E03-01","E03-03","E03-07"],"11–12",
  "O‘quvchi yozdi: «O‘zbekistonda prezidentlik instituti 1991-yil 29-dekabrdagi muqobil saylov natijasida vujudga keldi, Ministrlar Soveti esa shundan keyin Vazirlar Mahkamasiga aylantirildi». Fikrdagi xato nimada?",
  "Institut 1991-yil 18-noyabr qonuni bilan vujudga kelgan, Vazirlar Mahkamasiga aylantirish 1992-yilda bo‘lgan",
  "Institut 1990-yil 24-martda vujudga kelgan, Ministrlar Soveti esa 1992-yil 4-yanvarda tugatilgan",
  "Institut 1990-yil 24-martda vujudga kelgan, Vazirlar Mahkamasiga aylantirish 1990-yil 1-noyabrda bo‘lgan",
  "Saylov muqobil bo‘lmagan, Ministrlar Soveti esa 2003-yilgacha o‘z nomini saqlab qolgan","C",
  "Prezidentlik instituti 1990-yil 24-martda vujudga kelgan, 1991-yil 29-dekabrda esa Prezident muqobillik asosida saylangan. Ministrlar Soveti 1990-yil 1-noyabrdagi qonun bilan Prezident huzuridagi Vazirlar Mahkamasiga aylantirilgan, ya’ni saylovdan ancha oldin.",
  "1991-yil 18-noyabr — saylov qonuni sanasi; 1992-yil 4-yanvarda vitse-prezident lavozimi tugatilgan, Ministrlar Soveti emas; 1991-yilgi saylov muqobil bo‘lgan.")
n(46,4,"Taqqoslash",None,"tahlil",["E03-61","E03-65","E03-58"],"20",
  "2018-yil yanvarida xavfsizlik sohasida ikki muhim voqea bo‘ldi. Sanalar va voqealar mazmuni to‘g‘ri berilgan javobni toping.",
  "9-yanvar — Mudofaa doktrinasi haqidagi qonun; 10-yanvar — shaylik 5 kundan 3 soatga yetgani ta’kidlandi",
  "9-yanvar — Kengashning kengaytirilgan yig‘ilishi; 10-yanvar — Mudofaa doktrinasi haqidagi qonun qabul qilindi",
  "9-yanvar — Mudofaa doktrinasi haqidagi qonun; 10-yanvar — shaylik 3 soatdan 5 kunga uzaytirilgani aytildi",
  "9-yanvar — Milliy xavfsizlik konsepsiyasi; 10-yanvar — shaylik 5 kundan 3 soatga yetgani ta’kidlandi","A",
  "2018-yil 9-yanvarda «Mudofaa doktrinasi to‘g‘risida»gi qonun qabul qilindi. Ertasi kuni Xavfsizlik kengashining ilk kengaytirilgan ochiq yig‘ilishida Qurolli Kuchlarning jangovar shayligi ilgarigi 5 kundan 3 soatga yetkazilgani ta’kidlandi.",
  "Sanalarni almashtirish, shaylik o‘zgarishi yo‘nalishini teskari tushunish yoki 1997-yilgi konsepsiyani 2018-yilga ko‘chirish — xato.")
n(47,4,"Tushuncha",None,"tahlil",["E03-18","E03-39","E03-17"],"13, 16",
  "O‘quvchi shunday xulosa chiqardi: «Prezident uchala hokimiyat faoliyatini muvofiqlashtiradi, demak, sud hokimiyati Prezidentga bo‘ysunadi». Xulosadagi mantiqiy xato nimada?",
  "Prezident faqat ijro etuvchi hokimiyatni muvofiqlashtiradi, sud esa Oliy Majlisga bo‘ysunadi",
  "Muvofiqlashtirish bo‘ysundirish emas: Konstitutsiyaga ko‘ra sud boshqa hokimiyatlardan mustaqil",
  "Hokimiyat ikki tarmoqqa bo‘linadi, sud esa ijro etuvchi hokimiyat tarkibiga kiradi",
  "Sud hokimiyatini Prezident emas, Vazirlar Mahkamasi muvofiqlashtiradi va boshqaradi","B",
  "Darslikka ko‘ra, uch hokimiyatdan har biri faoliyatda mustaqil, Prezident esa ularni muvofiqlashtiruvchi mustaqil organ. Konstitutsiyaning 106-moddasiga ko‘ra sud hokimiyati qonun chiqaruvchi va ijro etuvchi hokimiyatlardan mustaqil, shuning uchun «muvofiqlashtiradi» degani «bo‘ysundiradi» degani emas.",
  "Prezident uchala hokimiyatni muvofiqlashtiradi; hokimiyat uch tarmoqqa bo‘linadi; sud na Oliy Majlisga, na Vazirlar Mahkamasiga bo‘ysunmaydi.")
n(49,4,"Fakt",None,"tahlil",["E03-58","E03-57","E03-53"],"18–20",
  "Prezidentning harbiy va xavfsizlik sohasidagi o‘rniga oid qaysi fikr NOTO‘G‘RI?",
  "1992-yilgi Konstitutsiyaning 93-moddasiga ko‘ra Prezident Qurolli Kuchlarning Oliy Bosh Qo‘mondoni",
  "Prezident lavozimiga ko‘ra o‘z huzuridagi Xavfsizlik kengashining raisi hisoblanadi",
  "Xavfsizlik kengashi 1991-yil avgustdagi to‘ntarishdan so‘ng Prezident farmoni bilan darhol tuzilgan",
  "Mudofaa ishlari vazirligi 1991-yil 6-sentabrda Prezident farmoniga asosan tashkil qilingan","C",
  "Darslikka ko‘ra, Xavfsizlik kengashi 1995-yilning may oyida davlat va jamiyat xavfsizligini ta’minlash maqsadida tuzilgan, to‘ntarishdan keyin darhol emas. 1991-yil avgustdan keyingi birinchi qadamlar 25-avgust va 6-sentabr farmonlari bo‘lgan.",
  "Qolgan uch fikr darslikka mos: 93-modda, Kengash raisligi va Mudofaa ishlari vazirligining tashkil etilishi to‘g‘ri berilgan.")
n(51,4,"Sabab-oqibat",None,"tahlil",["E03-38","E03-28","E03-29"],"15–16",
  "Darslik hukumat rahbarlari ro‘yxatida Shukrullo Mirsaidovni «Bosh vazir maqomiga teng» vitse-prezident sifatida ko‘rsatadi. Buning sababi nimada?",
  "Vitse-prezident 1990–1992-yillarda Vazirlar Mahkamasining Raisi bo‘lgan, Prezident esa hukumatga kirmagan",
  "Bosh vazir lavozimi 1990-yilda ta’sis etilgan, vitse-prezident esa Bosh vazirning birinchi o‘rinbosari edi",
  "Vitse-prezident 2003-yilgacha Bosh vazir bilan birga hukumatni boshqargan, so‘ng bu lavozim tugatilgan",
  "1990–1992-yillarda hukumatga rahbarlik vitse-prezidentga yuklangan, keyin bu vakolatlar Bosh vazirga o‘tgan","D",
  "1990-yil 15-noyabr farmoni bilan vitse-prezident zimmasiga Vazirlar Mahkamasiga rahbarlik qilish va uning ishini uyushtirish yuklangan. 1992-yil 4-yanvarda bu lavozim tugatilib, Bosh vazir ta’sis etilgan va unga vitse-prezident vakolatlari berilgan — shuning uchun Sh. Mirsaidov Bosh vazirlar qatorida ko‘rsatiladi.",
  "Vazirlar Mahkamasi Raisi Prezident bo‘lgan; Bosh vazir lavozimi 1992-yilda paydo bo‘lgan; vitse-prezidentlik 1992-yilda tugatilgan, 2003-yilgacha saqlanmagan.")
n(53,4,"Fakt",None,"tahlil",["E03-40","E03-42","E03-46","E03-48"],"16–18",
  "Sud islohotlariga oid fikrlardan qaysilari to‘g‘ri? 1) 2000-yilgi «Sudlar to‘g‘risida»gi qonun islohotlarning huquqiy asosidir; 2) 1991–2016-yillarda sudlar besh yilga saylangan; 3) 2008-yildan qamoqqa olishga sanksiyani prokuratura beradi; 4) 2017-yilda harbiy sudlar Oliy sud tizimiga o‘tkazildi.",
  "1, 2, 3","2, 3, 4","1, 3, 4","1, 2, 4","D",
  "Darslikka ko‘ra, Konstitutsiya va 2000-yilgi «Sudlar to‘g‘risida»gi qonun sud islohotlarining huquqiy asosi; birinchi davrda sudlar besh yilga saylangan; 2017-yil farmoni bilan harbiy sudlar Oliy sud tizimiga o‘tkazilgan. 3-fikr xato: 2008-yildan sanksiya berish huquqi prokuraturadan sudlarga o‘tgan.",
  "3-fikrni o‘z ichiga olgan barcha javoblar xato, chunki sanksiya huquqining o‘tish yo‘nalishi teskari berilgan.")
n(54,4,"Tushuncha",None,"qo‘llash",["E03-67","E03-68","E03-69","E03-11","E03-54","E03-65"],"12, 19–21",
  "Atamalarni mavzudagi misollar bilan moslang: 1) referendum; 2) yurisdiksiya; 3) doktrina. Misollar: a) 2002-yil 27-yanvardagi umumxalq ovoz berish; b) 1992-yil yanvarda sobiq SSSR harbiy tuzilmalariga nisbatan huquqning respublikaga o‘tishi; c) 2018-yil 9-yanvardagi qonun nomidagi atama.",
  "1–b, 2–a, 3–c","1–a, 2–c, 3–b","1–c, 2–b, 3–a","1–a, 2–b, 3–c","D",
  "Referendum — davlat ahamiyatiga ega masala bo‘yicha umumxalq ovoz berishi (2002-yil 27-yanvar). Yurisdiksiya — organ vakolatlari doirasidagi huquq sohasi: 1992-yil yanvarda sobiq SSSR qismlari O‘zbekiston yurisdiksiyasiga olingan. Doktrina — asosiy nazariy yoki siyosiy nuqtayi nazar (Mudofaa doktrinasi).",
  "Qolgan moslashtirishlarda atamalar ta’riflari almashtirilgan: referendum huquq sohasi yoki ta’limot emas, yurisdiksiya ovoz berish emas.")
# ---------- 5-daraja (17 ta)
n(78,5,"Manba tahlili","manba","tahlil",["E03-04","E03-03","E03-05"],"11–12",
  "Parchani o‘qing: «...qonun chiqaruvchi, ijro etuvchi va sud hokimiyatini bir-biridan qat’iy farqlab qo‘yish muhim ekanligini hisobga olib, prezidentlik hokimiyati bilan Ministrlar Sovetining ijroiya-boshqaruv hokimiyati qo‘shib yuborildi». Parcha qaysi hujjatga oid va uning natijasi qanday bo‘ldi?",
  "1990-yil 15-noyabr farmoni; Bosh vazir lavozimi ta’sis etilib, hukumatga u rahbar bo‘ldi",
  "1990-yil 1-noyabr qonuni; ijro hokimiyati Prezidentdan ajratilib, Bosh vazirga berildi",
  "1990-yil 1-noyabr qonuni; boshqaruv shakli prezidentlik respublikasiga asoslanishi mustahkamlandi",
  "1991-yil 18-noyabr qonuni; Prezident muqobillik asosida saylanadigan bo‘ldi","C",
  "Parchada prezidentlik hokimiyati bilan Ministrlar Sovetining ijroiya-boshqaruv hokimiyati qo‘shilgani aytiladi — bu 1990-yil 1-noyabrdagi qonun mazmuni. Qo‘shilish natijasida ijro hokimiyati Prezidentdan ajratilmadi, aksincha unga birlashtirildi: Ministrlar Soveti Prezident huzuridagi Vazirlar Mahkamasiga aylandi. Darslik xulosasiga ko‘ra, bu qonun davlat boshqaruv shakli prezidentlik respublikasiga asoslanishini mustahkamlab qo‘ydi.",
  "15-noyabr farmoni Vazirlar Mahkamasi tarkibini tasdiqlagan va vitse-prezident lavozimini joriy etgan (Bosh vazir 1992-yilda); 18-noyabr qonuni saylovga oid; ijro hokimiyatini Prezidentdan ajratish parcha mazmuniga teskari.")
n(67,5,"Manba tahlili","manba","tahlil",["E03-32","E03-35","E03-17"],"15–16",
  "Parchani o‘qing: «Vazirlar Mahkamasi ... Oliy Majlisning qonunlari, O‘zbekiston Respublikasi Prezidentining farmonlari, qarorlari va farmoyishlari bajarilishiga rahbarlikni ta’minlovchi ... ijro etuvchi hokimiyat organidir». Parcha va 2003-yildagi o‘zgarishga tayanib qaysi xulosa to‘g‘ri?",
  "Vazirlar Mahkamasi qonun chiqaruvchi organ; 2003-yildan unga Bosh vazir rahbarlik qiladi",
  "Vazirlar Mahkamasi ijro etuvchi organ; 2003-yildan ham Prezident uning Raisi bo‘lib qoladi",
  "Vazirlar Mahkamasi Prezident farmonlarini tasdiqlovchi organ; 2003-yildan unda Rais lavozimi joriy etildi",
  "Vazirlar Mahkamasi qonun va farmonlar ijrosini ta’minlaydi; 2003-yildan unga Bosh vazir rahbarlik qiladi","D",
  "Parchaga ko‘ra Vazirlar Mahkamasi qonunlarni o‘zi qabul qilmaydi, balki Oliy Majlis qonunlari va Prezident hujjatlari bajarilishiga rahbarlik qiladi — demak u ijro etuvchi hokimiyat organi. 2003-yilda Konstitutsiya 89-moddasining «Prezident ayni vaqtda Vazirlar Mahkamasining Raisi» degan qismi olib tashlangan. Shundan keyin hukumatga Bosh vazir rahbarlik qiladi va tarkibda Rais lavozimi bo‘lmaydi.",
  "Qonun chiqaruvchi organ — Oliy Majlis; 2003-yildan Rais lavozimi joriy etilmadi, aksincha olib tashlandi; farmonlarni tasdiqlash Vazirlar Mahkamasining vazifasi emas.")
n(93,5,"Manba tahlili","manba","tahlil",["E03-07","E03-06","E03-08"],"12",
  "Parchani o‘qing: «Oliy lavozimga ikki nomzod – O‘zbekiston Xalq demokratik partiyasi va O‘zbekiston kasaba uyushmalari Federatsiyasi nomzodi Islom Karimov va “Erk” Demokratik partiyasi vakili Saloy Madaminov (Muhammad Solih) nomzodi qo‘yildi». Parchadagi saylov haqida qaysi xulosa to‘g‘ri?",
  "Saylov 1995-yilgi referendumdan keyin muqobil asosda o‘tdi; g‘olib 88,1 foiz ovoz oldi",
  "Saylov 1991-yil 18-noyabrdagi qonun asosida muqobil o‘tdi; g‘olib 86 foiz ovoz oldi",
  "Saylov Prezident vafoti munosabati bilan navbatdan tashqari o‘tdi; g‘olib 88,61 foiz oldi",
  "Saylov 1991-yil 18-noyabrdagi qonun asosida o‘tdi; raqib nomzod 86 foiz ovoz oldi","B",
  "Parchada «Erk» partiyasi vakili Saloy Madaminov tilga olingan — bu 1991-yil 29-dekabrdagi saylov. Darslikka ko‘ra, u 1991-yil 18-noyabrda qabul qilingan «O‘zbekiston Respublikasi Prezidenti saylovi to‘g‘risida»gi qonun asosida muqobillik asosida o‘tgan. Ikki nomzod qatnashgani ham saylov muqobil bo‘lganini tasdiqlaydi; g‘olib I. Karimov 86 foiz, S. Madaminov 12,3 foiz ovoz olgan.",
  "88,1 % — 2007-yil, 88,61 % — 2016-yildagi navbatdan tashqari saylov natijasi; 86 % ni raqibga berish g‘olib va raqib natijalarini almashtirishdir.")
n(63,5,"Manba tahlili","manba","baholash",["E03-45","E03-46"],"17",
  "Parchani o‘qing: «Sudlarning alohida hokimiyat sifatida belgilanishidan maqsad ... sudni avvalgi jazolovchi organdan shaxs huquq va erkinliklarini to‘laqonli himoya qila oladigan organga aylantirishdir». Qaysi juftlik shu maqsadga xizmat qilgan choralarni to‘g‘ri ko‘rsatadi?",
  "Sanksiya berish huquqi sudlardan prokuraturaga o‘tdi; o‘lim jazosi bekor qilindi",
  "Sanksiya berish huquqi prokuraturadan sudga o‘tdi; sudlarga hukm ijrosi ham yuklandi",
  "Favqulodda sudlar tuzildi; sudlar o‘zlariga tegishli bo‘lmagan vazifalardan ozod etildi",
  "Sanksiya berish huquqi prokuraturadan sudga o‘tdi; o‘lim jazosi bekor qilindi","D",
  "Parchadagi maqsad — sudni jazolovchi organdan inson huquqlarini himoya qiluvchi organga aylantirish. Darslikka ko‘ra, 2008-yil 1-yanvardan o‘lim jazosi bekor qilindi va qamoqqa olishga sanksiya berish huquqi prokuraturadan sudlarga o‘tkazildi. Birinchi chora jazolash tizimini insonparvar qildi, ikkinchisi shaxs erkinligini cheklash masalasini xolis organ — sudga topshirdi; ikkalasi ham maqsadga mos.",
  "Sanksiya huquqi sudlardan prokuraturaga emas, aksincha o‘tgan; sudlar hukm ijrosi kabi vazifalardan ozod etilgan; favqulodda sudlar tuzishga yo‘l qo‘yilmaydi.")
n(64,5,"Manba tahlili","manba","baholash",["E03-64","E03-65"],"20",
  "Parchani o‘qing: «Xorij tajribasida milliy xavfsizlik deganda ko‘proq davlat xavfsizligi tushuniladi. ... masalaga bunday yondashuv milliy xavfsizlik muammosining mohiyatini birmuncha toraytiradi». Muallif fikrini mavzudagi qaysi fakt eng yaxshi tasdiqlaydi?",
  "Chegara qo‘shinlari boshqarmasi Milliy xavfsizlik xizmati tasarrufida tuzilgani",
  "Mudofaa doktrinasi haqidagi qonun axborot makonidagi kurash tahdidini ham nazarda tutgani",
  "Prezident Qurolli Kuchlarning Oliy Bosh Qo‘mondoni hisoblanishi",
  "Qurolli Kuchlarning jangovar shayligi 5 kundan 3 soatga yetkazilgani","B",
  "Muallif milliy xavfsizlikni faqat davlat va harbiy xavfsizlik bilan cheklash uni toraytiradi, deb hisoblaydi. Buni tasdiqlash uchun harbiy sohadan tashqaridagi tahdidni hisobga olgan fakt kerak. 2018-yilgi Mudofaa doktrinasi to‘g‘risidagi qonun terrorizm, ekstremizm bilan birga axborot makonidagi kurash kuchayishiga qarshi tura olishni ham kafolatlaydi — bu kengroq yondashuvga dalil.",
  "Chegara qo‘shinlari, Oliy Bosh Qo‘mondonlik va jangovar shaylik — harbiy va davlat xavfsizligiga oid faktlar; ular muallif tanqid qilgan tor yondashuv doirasida qoladi.")
n(61,5,"Grafik/jadval","kop_faktli","tahlil",["E03-20","E03-21","E03-23","E03-25","E03-22"],"13–14",
  "Jadvalda parlament rivojining uch davri berilgan (darslik ma’lumoti, 2018). Qaysi xulosa jadval va mavzu faktlariga mos?",
  "Parlament a’zolari soni har bir yangi davrda oshib borib, 2005-yildan 400 kishiga yetgan",
  "2005-yildan parlament a’zolari soni 250 tadan 150 taga kamayib, Senat alohida organga aylangan",
  "1995-yildan parlament a’zolari soni 250 kishi bo‘lib qoldi, 2005-yildan ular ikki palataga taqsimlandi",
  "Bir palatali parlament 1995-yildan 250 deputatli bo‘lib, ilk fraksiyalar 2005-yildan tuzilgan","C",
  "Jadvalga ko‘ra 1995–2004-yillarda bir palatali Oliy Majlisda 250 deputat bo‘lgan. 2005-yildan Qonunchilik palatasida 150 deputat va Senatda 100 senator, ya’ni jami yana 250 kishi faoliyat ko‘rsatgan. Demak, soni o‘zgarmagan, faqat tuzilishi ikki palatali bo‘lgan. Fraksiyalar esa jadvalda yo‘q qo‘shimcha fakt: ular 1995–2004-yillardagi parlamentda tuzilgan.",
  "400 — 150 va 250 ni noto‘g‘ri qo‘shish natijasi; 150 — faqat quyi palata deputatlari, Senat esa parlament tarkibida; fraksiyalar bir palatali Oliy Majlisda tuzilgan.",
  rasm={"tur":"jadval","ustunlar":["Davr","Parlament","Tarkibi"],
        "qatorlar":[["1990–1994","Oliy Kengash","150 deputat"],["1995–2004","Oliy Majlis (bir palatali)","250 deputat"],
                    ["2005-yildan","Oliy Majlis: Qonunchilik palatasi va Senat","150 deputat va 100 senator"]]})
n(80,5,"Taqqoslash","kop_faktli","tahlil",["E03-38","E03-35","E03-16"],"13, 16",
  "Shavkat Mirziyoyevga oid faktlarni bog‘lang. Qaysi xulosa to‘g‘ri?",
  "U Bosh vazir bo‘lgan barcha yillarda Vazirlar Mahkamasining Raisi Prezident bo‘lgan",
  "U Milliy xavfsizlik konsepsiyasi qabul qilinganda Bosh vazir bo‘lib, 2016-yilda Prezident bo‘lgan",
  "U 2016-yil 4-dekabrda Prezident etib saylanib, shu kuni Bosh vazirlikni A. Aripovga topshirgan",
  "U hukumatga Bosh vazir rahbarlik qila boshlagan yili Bosh vazir bo‘lib, Prezidentlikka shu lavozimdan saylangan","D",
  "Sh. Mirziyoyev 2003–2016-yillarda Bosh vazir bo‘lgan. 2003-yilda 89-moddadan «Prezident ayni vaqtda Vazirlar Mahkamasining Raisi» degan qism olib tashlanib, hukumatga Bosh vazir rahbarlik qila boshlagan — demak u bu tartibda ishlagan ilk Bosh vazir. 2016-yil 4-dekabrda u Bosh vazir sifatida Prezident etib saylangan, A. Aripov esa 14-dekabrdan Bosh vazir.",
  "Rais lavozimi 2003-yilda olib tashlangan; konsepsiya 1997-yilda O‘. Sultonov davrida qabul qilingan; A. Aripov 14-dekabrda tasdiqlangan, 4-dekabrda emas.")
n(92,5,"Xronologiya","xronologik","tahlil",["E03-52","E03-53","E03-54","E03-51"],"18–19",
  "1991–1992-yillardagi faktlar asosida milliy Qurolli Kuchlarning shakllanish bosqichlari haqida qaysi xulosa to‘g‘ri?",
  "Avval Mudofaa ishlari vazirligi tuzildi, so‘ng IIV va DXK tasarrufga o‘tdi, keyin SSSR qismlari olindi",
  "Avval IIV va DXK respublika tasarrufiga o‘tdi, so‘ng vazirlik tuzildi, keyin SSSR qismlari yurisdiksiyaga olindi",
  "Avval SSSR qismlari yurisdiksiyaga olindi, so‘ng IIV va DXK o‘tdi, keyin Mudofaa ishlari vazirligi tuzildi",
  "Avval IIV va DXK tasarrufga o‘tdi, so‘ng SSSR qismlari olindi, keyin Mudofaa ishlari vazirligi tuzildi","B",
  "Moskvadagi to‘ntarishdan keyin birinchi qadam — 1991-yil 25-avgust farmoni bilan IIV va DXK respublika tasarrufiga o‘tdi. So‘ng 1991-yil 6-sentabr farmoni bilan Mudofaa ishlari vazirligi tashkil qilindi. 1992-yil 10- va 14-yanvardagi Oliy Kengash qarorlari bilan sobiq SSSR Qurolli Kuchlarining respublikadagi qismlari O‘zbekiston yurisdiksiyasiga olindi. Demak, jarayon mavjud idoralarni o‘zlashtirishdan milliy vazirlikka, so‘ng ittifoq qismlarini qabul qilishga qarab borgan.",
  "Vazirlikni 25-avgustdan oldin qo‘yish yoki SSSR qismlarini 1991-yilga ko‘chirish farmon va qarorlar sanalarini (25-avgust, 6-sentabr, 1992-yil yanvar) chalkashtirishdir.")
n(66,5,"Taqqoslash","kop_faktli","tahlil",["E03-12","E03-13","E03-14","E03-09","E03-10"],"12–13",
  "Prezidentlik vakolati va saylovlarga oid faktlarni tahlil qiling. Qaysi xulosa to‘g‘ri?",
  "2015-yilgi saylov ham 7 yillik muddatga o‘tkazilgan, chunki 2002-yilgi qoida o‘zgarmagan edi",
  "1995-yilgi referendum vakolatni 5 yildan 7 yilga oshirgani uchun saylov 2000-yilda o‘tgan",
  "2007-yilgi saylov 7 yillik muddatga o‘tgan, 2015-yilgi saylov esa vakolat 5 yilga qaytgandan keyin bo‘lgan",
  "2000-yilgi saylov navbatdan tashqari bo‘lib, Prezident vafoti munosabati bilan o‘tkazilgan","C",
  "2002-yilgi referendum vakolatni 5 yildan 7 yilga uzaytirgan, shuning uchun 2007-yil 23-dekabrda I. Karimov 7 yilga saylangan. 2011-yilda Konstitutsiyaga o‘zgartish kiritilib, vakolat 5 yilga qaytarilgan. 2015-yil 29-martdagi saylov 2011-yildan keyin bo‘lgani uchun «2002-yilgi qoida o‘zgarmagan» degan fikr xato.",
  "2002-yilgi qoida 2011-yilda o‘zgargan; 1995-yilgi referendum vakolatni 2000-yilgacha uzaytirgan, 7 yilga emas; navbatdan tashqari saylov 2016-yilda bo‘lgan.")
n(70,5,"Taqqoslash","kop_faktli","tahlil",["E03-42","E03-47","E03-48"],"17–18",
  "1991–2016-yillardagi sud tizimi tarkibini 2017-yil 21-fevral farmonidan keyingi o‘zgarishlar bilan solishtiring. Qaysi xulosa to‘g‘ri?",
  "Avval sud tizimida bo‘lmagan harbiy sudlar 2017-yilda ilk bor tuzilib, Oliy sud tizimiga kiritildi",
  "Konstitutsiyaviy sud va Oliy sud birlashtirilib, fuqarolik va jinoiy ishlar bo‘yicha yagona sud tuzildi",
  "Oliy sud va Oliy xo‘jalik sudi birlashdi, harbiy sudlar esa Oliy sud tarkibidan Qurolli Kuchlarga o‘tdi",
  "Alohida bo‘lgan Oliy sud va Oliy xo‘jalik sudi birlashdi, harbiy sudlar Qurolli Kuchlardan Oliy sudga o‘tdi","D",
  "Birinchi davr ro‘yxatida Oliy sud va Oliy xo‘jalik sudi alohida, harbiy sudlar ham tizimda bo‘lgan. 2017-yil 21-fevral farmoni bilan Oliy sud va Oliy xo‘jalik sudi birlashtirilib, yagona Oliy sud tuzildi. Shu bilan birga Harbiy sud, okrug va hududiy harbiy sudlar shtat birliklari Qurolli Kuchlar tarkibidan Oliy sud tizimiga o‘tkazildi.",
  "Harbiy sudlar 1991–2016-yillarda ham mavjud edi; Konstitutsiyaviy sud birlashtirilmagan; harbiy sudlar Qurolli Kuchlarga emas, ulardan Oliy sud tizimiga o‘tgan.")
n(58,5,"Sabab-oqibat","sabab_oqibat","tahlil",["E03-51","E03-54","E03-55","E03-52"],"18–19",
  "1991-yil avgustdagi Moskva voqealaridan «Vatan himoyachilari kuni»gacha bo‘lgan sabab-oqibat zanjirini to‘g‘ri tiklang.",
  "To‘ntarish → Xavfsizlik kengashining tuzilishi → 1992-yil 14-yanvar qarori → 1993-yilgi qonun",
  "To‘ntarish → hududiy yaxlitlikni himoya qilish zarurati → 1991-yil 6-sentabr farmoni → 1993-yilgi qonun",
  "To‘ntarish → hududiy yaxlitlikni qurolli himoya qilish zarurati → 1992-yil 14-yanvar qarori → 1993-yilgi qonun",
  "To‘ntarish → 1993-yilgi qonun → 1992-yil 14-yanvar qarori → hududiy yaxlitlikni himoya qilish zarurati","C",
  "Darslikka ko‘ra, 1991-yil 19–21-avgustdagi to‘ntarish mamlakatni halokat girdobiga keltirdi va hududiy yaxlitlikni qurolli himoya qilish zarurati tug‘ildi. Shu yo‘ldagi qadamlardan biri — Oliy Kengashning 1992-yil 14-yanvar qarori bilan sobiq SSSR harbiy qismlari respublika yurisdiksiyasiga olindi. 1993-yilgi qonun aynan shu kunni «Vatan himoyachilari kuni» deb e’lon qildi, shuning uchun zanjir qonun bilan tugaydi.",
  "Xavfsizlik kengashi 1995-yilda tuzilgan; 6-sentabr farmoni vazirlikni tuzgan, bayram sanasi bilan bog‘liq emas; qonunni qarordan oldin qo‘yish sabab va oqibatni almashtiradi.")
n(69,5,"Sabab-oqibat","sabab_oqibat","tahlil",["E03-36","E03-23","E03-21","E03-24"],"14, 16",
  "Darslik yozilgan davrda (2018) Bosh vazir nomzodi «avval Qonunchilik palatasida, so‘ngra Senatda» ko‘rib chiqilgan. Nima uchun bunday tartib 1995–2004-yillarda bo‘lishi mumkin emas edi?",
  "U davrda Bosh vazir lavozimi hali ta’sis etilmagan, hukumatga vitse-prezident rahbarlik qilgan",
  "U davrda parlament bir palatali edi: Qonunchilik palatasi va Senat 2005-yildan ish boshlagan",
  "U davrda Senat a’zolarining barchasini Prezident tayinlagan, Qonunchilik palatasi esa saylanmagan",
  "U davrda parlament Oliy Kengash deb atalib, 150 deputatdan iborat bo‘lgan","B",
  "1995–2004-yillarda 250 deputatdan iborat bir palatali Oliy Majlis ishlagan. Qonunchilik palatasi va Senat 2002-yil 27-yanvar referendumi va Konstitutsiyaviy qonunlar asosida faqat 2005-yildan ish boshlagan. Demak, nomzodni ikki palatada ketma-ket ko‘rish uchun institutsional asos 2005-yilgacha yo‘q edi.",
  "Bosh vazir lavozimi 1992-yildan bor; 1995–2004-yillarda Senat umuman bo‘lmagan; Oliy Kengash 1990–1994-yillarga tegishli.")
n(55,5,"Sabab-oqibat","sabab_oqibat","baholash",["E03-50","E03-42"],"17–18",
  "2016-yil 21-oktabr farmoni bilan sudyalar birinchi marta besh yilga, ikkinchi marta o‘n yilga, keyin muddatsiz tayinlanadigan bo‘ldi. Bu o‘zgarishning sababi va oqibati to‘g‘ri berilgan javobni toping.",
  "Avval sudyalar muddatsiz ishlardi; yangi tartib ularning ishini besh yil bilan cheklab qo‘ydi",
  "Avval sudlar besh yilga saylanardi; yangi tartib sudyalarni har besh yilda almashtirishni majburiy qildi",
  "Avval sudyalar bir yilga tayinlanardi; yangi tartib harbiy sudlarni Oliy sud tizimiga o‘tkazdi",
  "Avval sudlar besh yilga saylanardi; yangi tartib tajribali sudyalarning uzoqroq ishlashini kafolatladi","D",
  "Darslikka ko‘ra, birinchi davrda sud tizimiga besh yil muddatga saylanadigan sudlar kirgan. 2016-yil 21-oktabr farmoni tayinlash muddatlariga qat’iy aniqlik kiritdi: besh yil, o‘n yil, so‘ng muddatsiz. Darslik bu o‘zgarish sudyalarning yoshi, malakasi va kasb mahoratini hisobga olib, ularning uzoqroq muddat faoliyat ko‘rsatishini kafolatlashini ta’kidlaydi.",
  "Avval sudyalar muddatsiz yoki bir yilga emas, besh yilga saylangan; yangi tartib muddatni qisqartirmadi, aksincha uzaytirdi; harbiy sudlar 2017-yilgi boshqa farmon bilan o‘tkazilgan.")
n(65,5,"Xronologiya","xronologik","tahlil",["E03-40","E03-46","E03-50","E03-47","E03-41"],"16–18",
  "Sud islohoti voqealarini xronologik tartibda joylashtiring va birinchi davrga (1991–2016) tegishlilarini aniqlang: 1) sudyalarni tayinlash muddatlari aniqlashtirildi; 2) yangi tahrirdagi «Sudlar to‘g‘risida»gi qonun; 3) Oliy sud va Oliy xo‘jalik sudi birlashtirildi; 4) o‘lim jazosi bekor qilindi.",
  "2, 4, 1, 3; birinchi davrga — 2, 4","4, 2, 1, 3; birinchi davrga — 4, 2, 1",
  "2, 4, 3, 1; birinchi davrga — 2, 4","2, 4, 1, 3; birinchi davrga — 2, 4, 1","D",
  "Sanalar: «Sudlar to‘g‘risida»gi qonun (yangi tahrirda) — 2000-yil, o‘lim jazosining bekor qilinishi — 2008-yil 1-yanvar, sudyalar muddati haqidagi farmon — 2016-yil 21-oktabr, Oliy sudlarning birlashtirilishi — 2017-yil 21-fevral. Darslik islohotlarni 1991–2016 va 2017-yildan keyingi davrlarga bo‘ladi. Shuning uchun 2016-yil oktabridagi farmon ham birinchi davrga kiradi, ikkinchi davr esa 2017-yil 21-fevral farmoni bilan tavsiflanadi.",
  "2016-yilgi farmonni ikkinchi davrga qo‘shish davr chegarasini bilmaslikdan; birlashtirishni 2016-yilgi farmondan oldin qo‘yish sanalarni chalkashtirishdan; o‘lim jazosini 2000-yildan oldin qo‘yish xronologik xatodir.")
n(59,5,"Tushuncha","ziddiyat","baholash",["E03-62","E03-63","E03-64"],"20",
  "Tarixchi fikri: «Milliy xavfsizlik konsepsiyasi 1996-yil 24-aprelda Oliy Majlisning beshinchi sessiyasida qabul qilingan va unda xorijdagidek milliy xavfsizlik faqat davlat xavfsizligi deb tushuniladi». Fikrdagi xatolarni to‘g‘ri ko‘rsatgan javobni toping.",
  "Konsepsiya 1997-yil IX sessiyada qabul qilingan; tushuncha xorijdagidek faqat davlat xavfsizligini anglatadi",
  "Sana va sessiya to‘g‘ri; xato shundaki, O‘zbekistonda milliy xavfsizlik harbiy masalalarni qamramaydi",
  "Konsepsiya 1997-yil IX sessiyada qabul qilingan; milliy xavfsizlik faqat davlat xavfsizligi bilan cheklanmaydi",
  "Konsepsiya 2018-yil 9-yanvarda qabul qilingan; milliy xavfsizlik faqat davlat xavfsizligi bilan cheklanmaydi","C",
  "Fikrda ikki xato bor. Birinchidan, 1996-yil 24-aprelda V sessiyada «Milliy xavfsizlik to‘g‘risida»gi qonun loyihasi muhokama qilingan, konsepsiya esa 1997-yil avgustda IX sessiyada qabul qilingan. Ikkinchidan, darslikka ko‘ra O‘zbekiston yondashuvi xorijdagidan farq qiladi: harbiy va davlat xavfsizligi asosiy o‘rin tutsa ham, milliy xavfsizlik faqat ular bilan cheklanmaydi.",
  "Faqat bitta xatoni ko‘rsatgan javob to‘liq emas; harbiy masalalar milliy xavfsizlikda asosiy o‘rin tutadi; 2018-yil 9-yanvar — Mudofaa doktrinasi to‘g‘risidagi qonun sanasi.")
n(60,5,"Tushuncha","ziddiyat","baholash",["E03-47","E03-50","E03-41"],"16–18",
  "Tarixchi fikri: «Oliy sud va Oliy xo‘jalik sudi 2016-yil 21-oktabrdagi farmon bilan birlashtirildi, shuning uchun sud islohotining ikkinchi davri 2016-yildan boshlanadi». Fikrni baholang.",
  "Fikr to‘g‘ri: ikki oliy sud 2016-yilda birlashgan va ikkinchi davr aynan shu farmondan boshlangan",
  "Sudlar 2017-yil 21-fevral farmoni bilan birlashgan, 2016-yilgi farmon sudyalar muddatini belgilagan",
  "Sudlar 2017-yilda birlashgan, lekin ikkinchi davr 2008-yilda o‘lim jazosi bekor qilingach boshlangan",
  "Sudlar 2016-yilda birlashgan, ammo ikkinchi davr 2017-yilgi afv farmonidan boshlangan","B",
  "Fikrning asosi (dalil) xato: Oliy sud va Oliy xo‘jalik sudi 2017-yil 21-fevral farmoni bilan birlashtirilgan. 2016-yil 21-oktabr farmoni esa sudyalarni tayinlash muddatlariga aniqlik kiritgan. Darslik ikkinchi davrni 2017-yildan boshlaydi va uning asosiy xususiyatini aynan 2017-yil 21-fevral farmoni bilan bog‘laydi, shuning uchun xulosa ham noto‘g‘ri.",
  "Ikki farmon mazmunini aralashtirish yoki ikkinchi davrni 2008-yil yoki afv farmoni bilan boshlash darslikdagi davrlashtirishga zid.")
n(62,5,"Tushuncha","ziddiyat","baholash",["E03-21","E03-23","E03-24","E03-26"],"14",
  "O‘quvchi yozdi: «1995–2004-yillarda 250 deputatli bir palatali Oliy Majlis ishladi. 2002-yilgi referendumdan so‘ng parlament o‘sha yilning o‘zidayoq ikki palataga bo‘lindi va Senatning barcha a’zolarini Prezident tayinlaydigan bo‘ldi». Darslik (2018) bo‘yicha xatolarni ko‘rsating.",
  "Bir palatali Oliy Majlis 150 deputatli bo‘lgan; Senat a’zolarining barchasi hududlardan saylanadi",
  "Ikki palatali parlament 2005-yildan ishlagan; Senat a’zolarining barchasi hududlardan saylanadi",
  "Referendum 2005-yilda o‘tkazilgan; senatorlarning 16 nafari saylanadi, 84 nafarini Prezident tayinlaydi",
  "Ikki palatali parlament 2005-yildan ishlagan; 84 senator saylanadi, 16 nafarini Prezident tayinlaydi","D",
  "Matnning birinchi gapi to‘g‘ri: 1995–2004-yillarda 250 deputatli bir palatali Oliy Majlis ishlagan. Xatolar ikkinchi gapda: 2002-yil 27-yanvar referendumi ikki palatalikka asos bo‘lgan, lekin Oliy Majlis ikki palatali tarzda 2005-yildan ish boshlagan. Darslikka ko‘ra Senatga hududlardan 6 nafardan 84 kishi saylanadi, 16 nafarini Prezident tayinlaydi.",
  "To‘g‘ri gapni (250 deputat) xato deb ko‘rsatish, senatorlarning barchasini saylanadigan deb hisoblash yoki 84 va 16 ni almashtirish darslikka zid.")
