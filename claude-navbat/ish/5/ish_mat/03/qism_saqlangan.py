# Saqlanadigan/tahrirlanadigan/ko'chiriladigan asl savollar: (asl_no, yangi_daraja, tur, kognitiv, be_idlar, bet, holat, qaror, haqiqiy, mezonlar, muammo, takror, sabab, override, distraktor_izoh)
K = []
def k(no, d, tur, kog, be, bet, holat, qaror, hd, mez, muammo, takror, sabab, ov, di, fx=False):
    K.append(dict(no=no, d=d, tur=tur, kog=kog, be=be, bet=bet, holat=holat, qaror=qaror, hd=hd, mez=mez,
                  muammo=muammo, takror=takror, sabab=sabab, ov=ov, di=di, fx=fx))
S = "SAQLASH"; T = "TAHRIRLASH"; D = "DARAJANI O‘ZGARTIRISH"; M = "MANBA BILAN TEKSHIRISH"
# ---------- 1-daraja
k(1,1,"Fakt","eslash",["E03-01"],"11","saqlandi",S,1,[],"—",[],"Sana–voqea, bitta element; distraktorlar mavzu sanalari.",{},
  "1990-yil 1-noyabr — ijroiya hokimiyatni qo‘shgan qonun, 1991-yil 29-dekabr — muqobil saylov, 1991-yil 31-avgust — mustaqillik e’lon qilingan kun.")
k(2,1,"Fakt","eslash",["E03-08"],"12","saqlandi",S,1,[],"—",[],"Raqamni eslash, distraktorlar boshqa saylovlar foizlari.",{},
  "90,39 % — 2015-yil, 88,1 % — 2007-yil natijasi, 12,3 % — raqib nomzod S. Madaminov olgan ulush.")
k(3,1,"Fakt","eslash",["E03-07"],"12","saqlandi",S,1,[],"—",["trd_11_003#079"],"Shaxsni eslash; 079 bilan qisman kesishadi, lekin u yerda nomzod va natija birga tahlil qilinadi.",{},
  "Sh. Mirsaidov vitse-prezident, A. Mutalov va O‘. Sultonov Bosh vazir bo‘lgan; ular saylovda nomzod bo‘lmagan.")
k(4,1,"Fakt","eslash",["E03-16"],"13","saqlandi",S,1,[],"—",[],"Shaxs–voqea, bitta element.",{},
  "A. Aripov 2016-yil 14-dekabrdan Bosh vazir; O‘. Sultonov va A. Mutalov oldingi Bosh vazirlar.")
k(5,1,"Fakt","eslash",["E03-15"],"13","saqlandi",S,1,[],"—",["trd_11_003#027"],"Sana–voqea; 027 da shu voqeaning oqibati so‘raladi (boshqa ko‘nikma).",{},
  "Sh. Mirziyoyev 4-dekabrda saylangan, A. Aripov 14-dekabrda tasdiqlangan; referendum bu yili o‘tkazilmagan.")
k(6,1,"Fakt","eslash",["E03-11"],"12–13","saqlandi",S,1,[],"—",[],"Bitta fakt; 2023-yilgi o‘zgarish savol javobiga ta’sir qilmaydi (yil aniq).",{},
  "«7 yildan 5 yilga» — 2011-yilgi o‘zgarish; «5 yildan 10 yilga» va «4 yildan 7 yilga» mavzuda uchramaydi.")
k(7,1,"Fakt","eslash",["E03-13"],"12","saqlandi",S,1,[],"—",[],"Sana eslash; darslikdagi «Mulohaza qiling!» bloki.",{},
  "2002 — vakolat 7 yilga uzaytirilgan yil, 2007 va 2015 — saylovlar yili.")
k(8,1,"Tushuncha","eslash",["E03-17"],"13","saqlandi",S,1,[],"—",[],"Konstitutsiya tamoyilini eslash.",{},
  "Prezident alohida tarmoq emas, muvofiqlashtiruvchi organ; Senat — Oliy Majlisning palatasi; ikki tarmoq varianti sud hokimiyatini tushirib qoldiradi.")
k(9,1,"Fakt","eslash",["E03-20"],"13–14","saqlandi",S,1,[],"—",["trd_11_003#029"],"Nom va raqamni eslash; 029 da ikki davr taqqoslanadi.",{},
  "250 deputat — 1995–2004-yillardagi Oliy Majlis; Qonunchilik palatasi 2005-yildan ishlaydi.")
k(10,1,"Fakt","eslash",["E03-25"],"14","tahrirlandi",M,1,[2,3],"Savol hozirgi zamonda («faoliyat ko‘rsatadi») berilgan; 2023-yilgi Konstitutsiyada Senat tarkibi o‘zgargan, vaqt ko‘rsatilmasa javob ikki ma’noli.",[],
  "Darslik bo‘yicha 100 senator tasdiqlandi; savolga «darslik (2018)» va «2005-yildan ish boshlagan» vaqt chegarasi qo‘shildi.",
  {"savol":"Darslik ma’lumotiga ko‘ra (2018), 2005-yildan ish boshlagan ikki palatali Oliy Majlisning Senati necha nafar senatordan iborat?"},
  "84 — hududlardan saylanadigan, 16 — Prezident tayinlaydigan senatorlar soni, 150 — Qonunchilik palatasi deputatlari.")
k(11,1,"Fakt","eslash",["E03-26"],"14","tahrirlandi",M,1,[2,3],"Vaqt ko‘rsatilmagan: 2023-yilgi Konstitutsiyada hududlardan saylanadigan senatorlar soni o‘zgargan.",[],
  "Darslikda 6 nafardan deyilgan; savolga vaqt chegarasi qo‘shildi.",
  {"savol":"Darslik yozilgan davrdagi (2018) tartibga ko‘ra, Senatga Qoraqalpog‘iston Respublikasi, viloyatlar va Toshkent shahridan nechtadan senator saylangan?"},
  "Darslikka ko‘ra har hududdan 6 nafardan, jami 84 kishi saylangan; 4, 5, 10 nafar darslikda uchramaydi.")
k(12,1,"Fakt","eslash",["E03-29"],"15","saqlandi",S,1,[],"—",["trd_11_003#050"],"Sana–lavozim, bitta element.",{},
  "Shu kuni vitse-prezident lavozimi tugatilgan; Vazirlar Mahkamasi Raisi — Prezident (1990–2003); Mudofaa ishlari vazirligi 1991-yilda tuzilgan.")
k(13,1,"Fakt","eslash",["E03-38"],"16","saqlandi",S,1,[],"—",[],"Shaxs–lavozim.",{},
  "A. Mutalov, O‘. Sultonov, Sh. Mirziyoyev — keyingi yillardagi Bosh vazirlar.")
k(14,1,"Fakt","eslash",["E03-38"],"16","saqlandi",S,1,[],"—",[],"Shaxs–davr; 013 dan boshqa shaxs.",{},
  "1995–2003 — O‘. Sultonov, 1992–1995 — A. Mutalov, 1990–1992 — vitse-prezident Sh. Mirsaidov davri.")
k(15,1,"Fakt","eslash",["E03-39"],"16","tahrirlandi",M,1,[2,3],"Modda raqami 1992-yilgi Konstitutsiyaga tegishli; 2023-yilgi tahrirda raqamlar o‘zgargan, savolda ko‘rsatilmagan.",[],
  "106-modda darslikdan tasdiqlandi; savolga «1992-yilgi Konstitutsiya» aniqligi qo‘shildi.",
  {"savol":"1992-yilgi Konstitutsiyaning qaysi moddasiga ko‘ra sud hokimiyati qonun chiqaruvchi va ijro etuvchi hokimiyatlardan mustaqil ish yuritadi?",
   "izoh":"Darslikka ko‘ra, sud hokimiyatining mustaqilligi Konstitutsiyaning 106-moddasida belgilangan. U qonun chiqaruvchi va ijro etuvchi hokimiyatlardan, siyosiy partiyalardan mustaqil ish yuritadi."},
  "93-modda — Prezident Oliy Bosh Qo‘mondon ekanligi, 89-modda — Vazirlar Mahkamasi Raisi haqidagi qism, «XX» — Vazirlar Mahkamasiga oid bob raqami.")
k(16,1,"Fakt","eslash",["E03-46"],"17","saqlandi",S,1,[],"—",[],"Sana eslash.",{},
  "2017-yil 21-fevral — sudlarni birlashtirish farmoni, 2016-yil 21-oktabr — sudyalar muddati farmoni, 2000-yil — «Sudlar to‘g‘risida»gi qonun yili.")
k(17,1,"Fakt","eslash",["E03-53"],"18","saqlandi",S,1,[5],"Distraktorlar bir jinsli emas (Xavfsizlik kengashi vazirlik emas), lekin mavzu ichidan va mantiqli.",[],"Asosan sifatli; jiddiy kamchilik yo‘q.",{},
  "IIV va DXK 25-avgust farmoni bilan respublika tasarrufiga o‘tgan; Xavfsizlik kengashi 1995-yil mayda tuzilgan.")
k(18,1,"Fakt","eslash",["E03-55"],"19","saqlandi",S,1,[],"—",["trd_11_003#073"],"Sanani eslash; 073 da sanani tanlash sababi so‘raladi.",{},
  "6-sentabr — Mudofaa ishlari vazirligi, 25-avgust — IIV va DXK haqidagi farmon, 10-yanvar — SSSR IIV qismlari haqidagi qaror sanasi.")
k(19,1,"Fakt","eslash",["E03-63"],"20","saqlandi",S,1,[],"—",[],"Yil eslash.",{},
  "1996 — qonun loyihasi muhokamasi, 1995 — Xavfsizlik kengashi tuzilishi, 2018 — Mudofaa doktrinasi.")
k(20,1,"Fakt","eslash",["E03-65"],"20","saqlandi",S,1,[],"—",[],"Sana eslash; distraktorlar yaqin sanalar.",{},
  "10-yanvar — Xavfsizlik kengashining kengaytirilgan yig‘ilishi, 1996-yil 24-aprel — loyiha muhokamasi, 1997-yil avgust — konsepsiya.")
# ---------- 2-daraja
k(21,2,"Fakt","tushunish",["E03-03"],"11–12","saqlandi",S,2,[],"—",["trd_11_003#042"],"Hujjat–natija bog‘lanishi.",{},
  "Xavfsizlik kengashi 1995-yilda, Qonunchilik palatasi 2005-yilda tuzilgan; «Hukumat kengashi» darslikda yo‘q.")
k(22,2,"Tushuncha","tushunish",["E03-05"],"12","saqlandi",S,2,[],"—",[],"Boshqaruv shakli tushunchasi.",{},
  "Darslikda qonun aynan prezidentlik respublikasini mustahkamlagani aytiladi; parlament, aralash respublika va monarxiya bu qonunga aloqasiz.")
k(23,2,"Fakt","tushunish",["E03-06"],"12","saqlandi",S,2,[],"—",[],"Sana–hujjat mazmuni.",{},
  "Referendum, parlament saylovi va sud faoliyati boshqa hujjatlar bilan tartibga solingan.")
k(25,2,"Fakt","tushunish",["E03-09"],"12","saqlandi",S,2,[],"—",[],"Sana–voqea mazmuni; 5→7 yil distraktori yaxshi tuzoq.",{},
  "5 yildan 7 yilga uzaytirish — 2002-yil, ikki palatali parlamentga asos — 2002-yil, vitse-prezidentlikni tugatish — 1992-yil.")
k(26,2,"Fakt","tushunish",["E03-12"],"13","saqlandi",S,2,[],"—",[],"Ikki faktni bog‘lash (muddat va natija).",{},
  "5 yillik muddat 2011-yildan keyin qaytgan; 86 % — 1991-yil, 90,39 % — 2015-yil natijasi.")
k(27,2,"Sabab-oqibat","tushunish",["E03-15"],"13","saqlandi",S,2,[],"—",["trd_11_003#005"],"Sabab–oqibat; 005 dan farqli ko‘nikma.",{},
  "Muddat tugashi navbatdagi saylovga sabab bo‘ladi; Konstitutsiyaga o‘zgartish va referendum bekor qilinishi darslikda bu saylov bilan bog‘lanmagan.")
k(28,2,"Tushuncha","tushunish",["E03-18"],"13","tahrirlandi",T,2,[5],"To‘g‘ri javob qo‘shimcha izoh («mustaqil organ sifatida») bilan boshqalardan uzun va ajralib turadi.",["trd_11_003#080"],"Distraktorlar bir xil shaklga keltirildi; 080 aynan takror (almashtirildi).",
  {"savol":"Darslikka ko‘ra, uch hokimiyat faoliyatini muvofiqlashtiruvchi mustaqil organ kim hisoblanadi?","A":"Oliy Majlis Senati, yuqori palata sifatida","B":"Vazirlar Mahkamasi, hukumat sifatida","C":"Konstitutsiyaviy sud, sud organi sifatida"},
  "Senat — qonun chiqaruvchi palata, Vazirlar Mahkamasi — ijro etuvchi organ, Konstitutsiyaviy sud — sud hokimiyati qismi; ular muvofiqlashtiruvchi emas.")
k(29,2,"Taqqoslash","tushunish",["E03-21","E03-20"],"14","saqlandi",S,2,[],"—",["trd_11_003#047","trd_11_003#009"],"Ikki davrni sodda taqqoslash; 047 aynan shu faktni takrorlaydi (047 almashtirildi).",{},
  "Ikki palatalilik 2005-yildan; Oliy Kengash 150 deputatli bo‘lgan, 100 emas.")
k(30,2,"Fakt","tushunish",["E03-22"],"14","saqlandi",S,2,[],"—",["trd_11_003#069"],"Davr–voqea; 069 aynan takror (069 almashtirildi).",{},
  "Oliy Kengashda fraksiyalar tuzilmagan, Ministrlar Soveti parlament emas, Senat 2005-yildan ishlaydi.")
k(31,2,"Fakt","tushunish",["E03-23"],"14","saqlandi",S,1,[6],"Amalda sana eslash, lekin 2002-yil distraktori sabab va natijani farqlashni talab qiladi.",[],"2-darajada qoldirildi: referendum yili bilan ish boshlash yilini ajratish kerak.",{},
  "2002 — asos bo‘lgan referendum yili, 1995 — bir palatali Oliy Majlis, 2003 — 89-moddaga o‘zgartish yili.")
k(34,2,"Fakt","tushunish",["E03-28"],"15","saqlandi",S,2,[],"—",[],"Lavozim–vazifa.",{},
  "Bosh vazir lavozimi 1992-yilda ta’sis etilgan; Qonunchilik palatasi 2005-yildan; apparatlar birlashtirilgan, lekin rahbarlik vitse-prezidentga yuklangan.")
k(35,2,"Fakt","tushunish",["E03-35"],"16","saqlandi",S,2,[],"—",["trd_11_003#052","trd_11_003#067","trd_11_003#060"],"Hujjat mazmuni; 052 natijani so‘raydi, 067 va 060 takror (almashtirildi).",{},
  "Senatorlarni tayinlash, sud mustaqilligi (106-modda) va Oliy Bosh Qo‘mondonlik (93-modda) 89-moddaga oid emas.")
k(36,2,"Fakt","tushunish",["E03-36"],"16","tahrirlandi",M,2,[2,3],"«Hozirda» — 2023-yilgi Konstitutsiyada tartib o‘zgargan; vaqt ko‘rsatilmagan.",[],"Darslik bo‘yicha tasdiqlandi; vaqt chegarasi qo‘shildi.",
  {"savol":"Darslik yozilgan davrdagi (2018) tartibga ko‘ra, Bosh vazir nomzodi Prezident taqdimiga binoan qanday ko‘rib chiqilgan?"},
  "Faqat Prezident tasdiqlashi — Vazirlar Mahkamasining boshqa a’zolari uchun; palatalar tartibi teskari yoki bitta palata bilan cheklangan variantlar darslikka zid.")
k(37,2,"Fakt","tushunish",["E03-47"],"17","saqlandi",S,2,[],"—",["trd_11_003#074"],"Hujjat–natija.",{},
  "Harbiy sudlar Oliy sud tizimiga o‘tkazilgan, lekin birlashtirilgan oliy sudlar — Oliy sud va Oliy xo‘jalik sudi; Konstitutsiyaviy sud alohida qolgan.")
k(38,2,"Fakt","tushunish",["E03-52"],"18","saqlandi",S,2,[],"—",["trd_11_003#086"],"Hujjat mazmuni; 086 da sabab bilan birga tahlil.",{},
  "Xavfsizlik kengashi (1995), Mudofaa ishlari vazirligi (6-sentabr) va Chegara qo‘shinlari (1992) bu farmondan keyin tuzilgan.")
k(39,2,"Fakt","tushunish",["E03-54"],"19","tahrirlandi",T,1,[5,9],"Savol matnida «yurisdiksiyasiga olindi» deyilib, to‘g‘ri javobda ham «O‘zbekiston Respublikasi yurisdiksiyasiga» — javob savoldan ko‘rinib turadi; distraktorlar sun’iy.",["trd_11_003#087"],
  "Qarorni qabul qilgan organ va mazmunini bog‘lash talab qilinadigan qilib qayta tuzildi.",
  {"savol":"1992-yil 10- va 14-yanvardagi qarorlarni qaysi organ qabul qilgan va ular nimaga oid edi?",
   "A":"Vazirlar Mahkamasi; Mudofaa ishlari vazirligini tashkil etishga","B":"Prezident; Chegara qo‘shinlari boshqarmasini tuzishga",
   "C":"Oliy Majlis; Milliy xavfsizlik konsepsiyasini qabul qilishga","D":"Oliy Kengash; sobiq SSSR harbiy qismlarini respublika yurisdiksiyasiga olishga","kalit":"D",
   "izoh":"Darslikka ko‘ra, 1992-yil 10- va 14-yanvarda Oliy Kengash qarorlar qabul qildi; ularga muvofiq sobiq SSSR Qurolli Kuchlari va IIVning respublikadagi qismlari, harbiy o‘quv yurtlari O‘zbekiston yurisdiksiyasiga olindi."},
  "Mudofaa ishlari vazirligi 1991-yil 6-sentabr farmoni, Chegara qo‘shinlari boshqarmasi 1992-yilgi farmon bilan tuzilgan; konsepsiya 1997-yilda Oliy Majlisda qabul qilingan.")
k(40,2,"Fakt","tushunish",["E03-57"],"19","tahrirlandi",M,1,[2,6],"Modda raqami 1992-yilgi Konstitutsiyaga tegishli (2023-yilda o‘zgargan); amalda 1-daraja eslash.",[],"Vaqt chegarasi qo‘shildi; modda ↔ mansab bog‘lanishi sifatida 2-darajada qoldi.",
  {"savol":"1992-yilgi Konstitutsiyaning 93-moddasiga muvofiq, mamlakat Qurolli Kuchlarining Oliy Bosh Qo‘mondoni kim hisoblanadi?"},
  "Bosh vazir hukumat rahbari, Mudofaa vaziri vazirlik rahbari; Xavfsizlik kengashi — maslahatlashuv organi.")
k(88,2,"Fakt","tushunish",["E03-56"],"19","ko‘chirildi",D,2,[6],"5-darajada, lekin faqat tashkilot–tasarruf bog‘lanishini eslash bilan yechiladi.",[],"2-darajaga tushirildi.",{},
  "Mudofaa ishlari vazirligi, IIV va Xavfsizlik kengashi — mavzuda tilga olingan, lekin Chegara qo‘shinlari boshqarmasi ularning tasarrufida tuzilmagan.")
k(99,2,"Tushuncha","tushunish",["E03-68"],"21","ko‘chirildi",D,2,[6],"5-darajada, lekin atama ta’rifini tanish bilan yechiladi.",[],"2-darajaga tushirildi.",{},
  "Qolgan ta’riflar referendum (umumxalq ovoz berish), doktrina (ta’limot) va afv etish (jazoni yengillashtirish) atamalariga tegishli.")
k(100,2,"Fakt","tushunish",["E03-59"],"20","ko‘chirildi",D,2,[6],"5-darajada, lekin bitta faktni eslash bilan yechiladi.",["trd_11_003#075"],"2-darajaga tushirildi.",{},
  "Darslikda «faqat» deputatlar, vazirlar yoki zobitlar deb cheklanmagan; taklif doimiy emas, muvaqqat.")
# ---------- 3-daraja
k(41,3,"Sabab-oqibat","tushunish",["E03-04","E03-03"],"11–12","tahrirlandi",T,3,[5,11],"To‘g‘ri javob boshqalardan ancha uzun; izohda «qolgan variantlar matnda yo‘q» — asoslanmagan.",["trd_11_003#078"],"Distraktorlar uzunligi tenglashtirildi, izoh boyitildi.",
  {"savol":"1990-yil 1-noyabr qonuni bilan prezidentlik hokimiyati va Ministrlar Sovetining ijroiya-boshqaruv hokimiyati nima maqsadda qo‘shib yuborildi?","A":"Vitse-prezident lavozimini mustahkamlab, unga hukumat rahbarligini berish","B":"Ijro hokimiyatini Oliy Kengashga bo‘ysundirib, uning nazoratini kuchaytirish","C":"Sud hokimiyatini Prezident huzuriga o‘tkazib, ijro hokimiyatiga qo‘shish","izoh":"Darslikka ko‘ra, 1990-yil 1-noyabrdagi qonun davlat boshqaruvining uyg‘un tizimini yaratish va qonun chiqaruvchi, ijro etuvchi, sud hokimiyatini bir-biridan qat’iy farqlash muhimligini hisobga olib qabul qilingan. Shu maqsadda ijro hokimiyati Prezident qo‘lida birlashtirildi."},
  "Vitse-prezident lavozimi 15-noyabr farmoni bilan ta’sis etilgan; ijro hokimiyati Oliy Kengashga emas, Prezidentga birlashtirilgan; sud hokimiyati Prezident huzuriga o‘tkazilmagan.")
k(42,3,"Taqqoslash","tahlil",["E03-01","E03-03"],"11–12","saqlandi",S,3,[],"—",["trd_11_003#021"],"Ikki sanani mazmun bo‘yicha farqlash.",{},
  "Prezidentlik saylovi 1991-yil dekabrda, Bosh vazir lavozimi 1992-yilda, Vazirlar Mahkamasi 1-noyabr qonuni bilan tuzilgan — sanalar almashtirilgan.")
k(45,3,"Sabab-oqibat","tahlil",["E03-11","E03-24"],"12–14","saqlandi",S,3,[],"—",["trd_11_003#070","trd_11_003#048"],"Bir voqeaning ikki oqibati; 070 takror (almashtirildi).",{},
  "Vitse-prezidentlik 1992-yilda tugatilgan, sudlar 2017-yilda birlashtirilgan, vakolat 2011-yilda 5 yilga qaytgan.")
k(48,3,"Sabab-oqibat","tahlil",["E03-24","E03-23"],"14","tahrirlandi",T,3,[5],"To‘g‘ri javob boshqalardan ancha uzun va batafsil.",["trd_11_003#045"],"Distraktorlar bir xil shaklga keltirildi; 045 dan farqli — oqibat hujjatlar orqali so‘raladi.",
  {"savol":"Oliy Majlisning 2005-yildan ikki palatali tarzda ish boshlashi qaysi asoslarga tayangan?","A":"1995-yilgi referendum va «Sudlar to‘g‘risida»gi qonunga","B":"1991-yilgi «Prezident saylovi to‘g‘risida»gi qonun va 1993-yilgi qonunga","C":"2003-yilgi 89-moddadagi o‘zgarish va 1995-yilgi referendumga"},
  "1995-yil referendumi vakolat muddatiga, 1991-yilgi qonun prezident saylovlariga, 89-moddadagi o‘zgarish hukumatga oid.")
k(50,3,"Taqqoslash","tahlil",["E03-29","E03-28"],"15","saqlandi",S,3,[],"—",["trd_11_003#012"],"Ikki lavozimni taqqoslash.",{},
  "Vazirlar Mahkamasi Raisi Prezident bo‘lgan; Bosh vazir vitse-prezidentlikdan keyin ta’sis etilgan; ikki lavozim bir vaqtda mavjud bo‘lmagan.")
k(52,3,"Sabab-oqibat","tushunish",["E03-35","E03-37"],"16","saqlandi",S,3,[],"—",["trd_11_003#067","trd_11_003#035"],"Hujjat o‘zgarishi → natija; 067 aynan takror (almashtirildi).",{},
  "Oliy Bosh Qo‘mondonlik 93-moddaga oid va o‘zgarmagan; Bosh vazirni palatalar ko‘rib chiqadi, Senat tayinlamaydi; vitse-prezidentlik tiklanmagan.")
k(56,3,"Taqqoslash","tahlil",["E03-52","E03-53"],"18","saqlandi",S,3,[],"—",["trd_11_003#086","trd_11_003#038"],"Ikki farmonni taqqoslash.",{},
  "Farmonlar mazmuni teskari berilgan yoki harbiy qismlarni yurisdiksiyaga olish (1992-yil yanvar), Chegara qo‘shinlari (1992), Xavfsizlik kengashi (1995) bilan aralashtirilgan.")
k(57,3,"Sabab-oqibat","tahlil",["E03-51","E03-52"],"18","tahrirlandi",T,2,[5,6],"Distraktorlar mavzuning boshqa bo‘limlaridan, aniq bema’ni (sud, parlament) — javob osongina topiladi.",[],"Distraktorlar harbiy soha ichidan, xronologik tuzoq bilan qayta yozildi.",
  {"savol":"1991-yil 19–21-avgustda Moskvada ro‘y bergan davlat to‘ntarishi O‘zbekistonda qanday qadamlarga turtki berdi?",
   "A":"Darhol Xavfsizlik kengashi tuzilib, Prezident uning raisi bo‘ldi",
   "B":"Sobiq SSSR harbiy qismlari o‘sha avgust oyidayoq respublika yurisdiksiyasiga olindi",
   "C":"Hududiy yaxlitlikni qurolli himoya qilish yo‘lida qadamlar qo‘yildi, birinchisi 25-avgust farmoni bo‘ldi",
   "D":"Milliy xavfsizlik konsepsiyasi qabul qilinib, harbiy okruglar tuzildi","kalit":"C",
   "izoh":"Darslikka ko‘ra, to‘ntarish mamlakatni halokat girdobiga keltirdi va hududiy yaxlitlik, aholi tinchligini qurolli himoya qilish yo‘lida yangi qadamlar qo‘yildi. Ulardan birinchisi — IIV va DXKni respublika tasarrufiga o‘tkazgan 1991-yil 25-avgust farmoni."},
  "Xavfsizlik kengashi 1995-yil mayda, SSSR qismlarini yurisdiksiyaga olish 1992-yil yanvarda, Milliy xavfsizlik konsepsiyasi 1997-yilda bo‘lgan.")
k(72,3,"Qo‘llash","qo‘llash",["E03-60"],"19","ko‘chirildi",D,3,[6],"4-daraja deyilgan, lekin bitta ro‘yxatni qo‘llash bilan yechiladi.",["trd_11_003#083"],"3-darajaga tushirildi.",{},
  "Jizzax — Markaziy, Qashqadaryo — Janubi-g‘arbiy; Xorazm — Shimoli-g‘arbiy, Buxoro — Janubi-g‘arbiy; Sirdaryo — Markaziy, Toshkent viloyati — Toshkent harbiy okrugi.")
k(73,3,"Sabab-oqibat","tushunish",["E03-55","E03-54"],"19","ko‘chirildi",D,3,[6],"4-daraja deyilgan, ammo bitta sabab-oqibat bog‘lanishi.",["trd_11_003#018"],"3-darajaga tushirildi.",{},
  "Chegara qo‘shinlari boshqarmasi va Mudofaa ishlari vazirligi boshqa sanalarda tuzilgan; harbiy qasamyod matni sanasi darslikda berilmagan.")
k(74,3,"Taqqoslash","tahlil",["E03-41","E03-47","E03-46"],"16–17","ko‘chirildi",D,3,[6,7],"4-daraja deyilgan, ammo bir faktni davrga joylash; 037 bilan qisman kesishadi.",["trd_11_003#037","trd_11_003#053"],"3-darajaga tushirildi; davrni ajratish ko‘nikmasi 037 dan farq qiladi.",{},
  "Sanksiya huquqining o‘tishi, o‘lim jazosining bekor qilinishi (2008) va sudlarni ijro vazifasidan ozod qilish — birinchi davr o‘zgarishlari.")
k(75,3,"Tushuncha","tushunish",["E03-59","E03-58"],"20","ko‘chirildi",D,3,[6],"4-daraja deyilgan, lekin tartibni bilish yetarli.",["trd_11_003#100"],"3-darajaga tushirildi.",{},
  "Darslikda «ko‘pchilik ovoz» deyilgan, bir ovozdan emas; Prezident tasdig‘isiz kuchga kirmaydi; Senat ma’qullashi talab etilmaydi.")
k(77,3,"Taqqoslash","tushunish",["E03-64"],"20","ko‘chirildi",D,3,[6],"4-daraja deyilgan, lekin bitta mulohazani tushunish.",[],"3-darajaga tushirildi.",{},
  "Darslikka ko‘ra harbiy va davlat xavfsizligi asosiy o‘rin tutadi; «faqat davlat xavfsizligi» — xorij yondashuvi; axborot makoni Mudofaa doktrinasida tilga olinadi, lekin yagona mezon emas.")
k(79,3,"Taqqoslash","tahlil",["E03-07","E03-08"],"12","ko‘chirildi",D,3,[6],"4-daraja deyilgan, lekin ikki faktni bog‘lash.",["trd_11_003#003","trd_11_003#044"],"3-darajaga tushirildi; 044 takrori almashtirildi.",{},
  "«Erk» partiyasi Madaminovni ko‘rsatgan, Karimovni emas; 88,1 % — 2007-yil natijasi; Madaminov XDP nomzodi bo‘lmagan.")
k(84,3,"Fakt","tahlil",["E03-43","E03-42","E03-47"],"17","ko‘chirildi",D,3,[6],"5-daraja (MS+) deyilgan, lekin faktni tanlash bilan yechiladi.",[],"3-darajaga tushirildi.",{},
  "Birinchi davrda sudlar besh yilga saylangan; harbiy sudlar tizimga kirgan; Oliy xo‘jalik sudi alohida bo‘lib, 2017-yilda qo‘shilgan.")
k(85,3,"Qo‘llash","qo‘llash",["E03-44"],"17","ko‘chirildi",D,3,[6],"5-daraja deyilgan, ammo bitta qoidani vaziyatga qo‘llash.",[],"3-darajaga tushirildi.",{},
  "«Faqat» bilan cheklangan variantlar darslikdagi uchinchi imkoniyatni (ko‘pchilik aholi tili) inkor etadi; sudlanuvchi tanlovi haqida darslikda gap yo‘q.")
k(87,3,"Taqqoslash","tahlil",["E03-54"],"19","ko‘chirildi",D,3,[6],"5-daraja deyilgan, ammo ikki qaror nomini farqlash.",["trd_11_003#039"],"3-darajaga tushirildi.",{},
  "Qarorlar mazmuni teskari berilgan yoki darslikda yo‘q tuzilmalar (Milliy gvardiya) bilan almashtirilgan; Mudofaa vazirligi va Chegara qo‘shinlari boshqa hujjatlar bilan tuzilgan.")
k(89,3,"Taqqoslash","tahlil",["E03-35","E03-57","E03-39"],"16, 19","ko‘chirildi",D,3,[3,6],"5-daraja deyilgan, ammo uch moddani eslab moslash; «VM» qisqartmasi; Konstitutsiya tahriri ko‘rsatilmagan.",["trd_11_003#015","trd_11_003#040"],"3-darajaga tushirildi, qisqartma ochildi, «1992-yilgi Konstitutsiya» qo‘shildi.",
  {"savol":"1992-yilgi Konstitutsiya moddalarini mazmuni bilan to‘g‘ri moslang: 89-modda; 93-modda; 106-modda.",
   "A":"Sud mustaqilligi; Oliy Bosh Qo‘mondon; Vazirlar Mahkamasi Raisi haqidagi qism",
   "B":"Vazirlar Mahkamasi Raisi haqidagi qism; sud mustaqilligi; Oliy Bosh Qo‘mondon",
   "C":"Vazirlar Mahkamasi Raisi haqidagi qism; Oliy Bosh Qo‘mondon; sud mustaqilligi",
   "D":"Oliy Bosh Qo‘mondon; Vazirlar Mahkamasi Raisi haqidagi qism; sud mustaqilligi","kalit":"C",
   "izoh":"89-moddadan 2003-yilda «Prezident ayni vaqtda Vazirlar Mahkamasining Raisi» degan qism olib tashlangan. 93-moddaga ko‘ra Prezident Oliy Bosh Qo‘mondon, 106-modda sud hokimiyatining mustaqilligini belgilaydi."},
  "Qolgan moslashtirishlarda moddalar o‘rni almashgan: 106-modda Oliy Bosh Qo‘mondonga yoki 89-modda sudga bog‘langan.")
k(90,3,"Taqqoslash","tahlil",["E03-62","E03-63"],"20","ko‘chirildi",D,3,[6],"5-daraja deyilgan, ammo ikki hujjat sana va sessiyasini farqlash.",["trd_11_003#019"],"3-darajaga tushirildi.",{},
  "Sessiyalar yoki yillar almashtirilgan; 1995-yilda loyiha muhokamasi bo‘lmagan.")
k(98,3,"Sabab-oqibat","tushunish",["E03-48","E03-47"],"17–18","ko‘chirildi",D,3,[6],"5-daraja deyilgan, ammo bitta o‘zgarish yo‘nalishini bilish.",["trd_11_003#037"],"3-darajaga tushirildi.",{},
  "Harbiy sudlar tugatilmagan va xo‘jalik sudlariga topshirilmagan; yo‘nalish teskari emas — ular Qurolli Kuchlar tarkibidan chiqarilgan.")
# ---------- 4-daraja
k(68,4,"Xronologiya","tahlil",["E03-27","E03-29","E03-31","E03-35"],"15–16","saqlandi",S,4,[],"—",[],"To‘rt voqea xronologiyasi, ikki darajali bilim.",{},
  "Bosh vazir lavozimi (1992) farmondan (1990) oldin bo‘lmagan; qonun (1993) 89-moddadagi o‘zgarishdan (2003) oldin qabul qilingan.")
k(71,4,"Taqqoslash","tahlil",["E03-33","E03-37","E03-35"],"15–16","tahrirlandi",M,4,[2,3],"«Hozirgi tarkib» — darslik (2018) bo‘yicha; vaqt ko‘rsatilmagan.",[],"Vaqt chegarasi qo‘shildi.",
  {"savol":"1992–2003-yillardagi Vazirlar Mahkamasi tuzilishini darslik yozilgan davrdagi (2018) tarkibi bilan solishtiring. Keyingi tarkibda qaysi lavozim yo‘q?"},
  "Birinchi o‘rinbosar, davlat qo‘mitalari raislari va Qoraqalpog‘iston Vazirlar Kengashi Raisi ikkala tarkibda ham bor.")
k(76,4,"Xronologiya","tahlil",["E03-58","E03-62","E03-63","E03-65"],"19–20","saqlandi",S,4,[],"—",["trd_11_003#059"],"To‘rt hujjat xronologiyasi; 059 shu tartibning soddalashtirilgan takrori (almashtirildi).",{},
  "Kengash (1995) loyihadan (1996) oldin tuzilgan; konsepsiya (1997) loyihadan keyin qabul qilingan.")
k(81,4,"Qo‘llash","tahlil",["E03-31","E03-38"],"15–16","ko‘chirildi",D,4,[6],"5-daraja deyilgan, lekin ikki faktni (yil va lavozim davri) bog‘lash — 4-daraja.",[],"4-darajaga tushirildi.",{},
  "2003 — qonunning yangi tahriri yili (O‘. Sultonov davri oxiri), Sh. Mirsaidov vitse-prezident bo‘lgan, Sh. Mirziyoyev 2003-yildan Bosh vazir.")
k(82,4,"Qo‘llash","tahlil",["E03-63","E03-38"],"16, 20","ko‘chirildi",D,4,[6],"5-daraja deyilgan, lekin ikki faktni bog‘lash.",[],"4-darajaga tushirildi.",{},
  "A. Aripov 2016-yildan, A. Mutalov 1995-yilgacha, Sh. Mirziyoyev 2003-yildan Bosh vazir — 1997-yilga to‘g‘ri kelmaydi.")
k(83,4,"Taqqoslash","tahlil",["E03-60"],"19","ko‘chirildi",D,4,[6],"5-daraja deyilgan; ro‘yxatni tahlil qilib ikki belgini topish — 4-daraja.",["trd_11_003#072"],"4-darajaga tushirildi.",{},
  "Shimoli-g‘arbiy okrugda bitta viloyat va Qoraqalpog‘iston, Sharqiy va Markaziy okruglarda uchtadan viloyat bor; «maxsus» so‘zi faqat Janubi-g‘arbiy okrug nomida.")
k(86,4,"Sabab-oqibat","tahlil",["E03-51","E03-52","E03-53"],"18","ko‘chirildi",D,4,[6],"5-daraja deyilgan; sabab va mazmunni bog‘lash — 4-daraja.",["trd_11_003#038","trd_11_003#056"],"4-darajaga tushirildi.",{},
  "Mustaqillik e’loni farmondan keyin bo‘lgan; Mudofaa ishlari vazirligi 6-sentabrda, Chegara qo‘shinlari 1992-yilda tuzilgan.")
k(91,4,"Grafik/jadval","tahlil",["E03-08","E03-12","E03-14","E03-16"],"12–13","ko‘chirildi",D,4,[3,6],"«Jadvalda» deyilgan, lekin jadval berilmagan; 5-daraja uchun sodda.",[],"Jadval (rasm) qo‘shildi, 4-darajaga tushirildi.",
  {"rasm":{"tur":"jadval","ustunlar":["Saylov sanasi","G‘olib","Ovozlar ulushi"],
           "qatorlar":[["1991-yil 29-dekabr","I. Karimov","86 %"],["2007-yil 23-dekabr","I. Karimov","88,1 %"],
                       ["2015-yil 29-mart","I. Karimov","90,39 %"],["2016-yil 4-dekabr","Sh. Mirziyoyev","88,61 %"]]}},
  "2016-yilda ulush pasaygan, demak uzluksiz o‘sish yo‘q; eng yuqori natija 2015-yilda; 2007-yilgi 88,1 % 2016-yilgi 88,61 % dan past.")
k(97,4,"Qo‘llash","qo‘llash",["E03-36"],"16","ko‘chirildi",D,4,[2,6],"5-daraja deyilgan; «hozirgi tartib» 2023-yilda o‘zgargan.",["trd_11_003#036"],"4-darajaga tushirildi, vaqt chegarasi qo‘shildi.",
  {"savol":"Darslik yozilgan davrdagi (2018) tartibga ko‘ra, Vazirlar Mahkamasi tarkibiga kiradigan vazir (Bosh vazir o‘rinbosari emas) nomzodi qanday tasdiqlangan?"},
  "Palatalarda faqat Bosh vazir va uning o‘rinbosarlari nomzodlari ko‘rib chiqilgan; vazir nomzodini Prezident emas, Bosh vazir taqdim etgan.")
# ---------- 5-daraja
k(94,5,"Xronologiya","tahlil",["E03-07","E03-09","E03-11","E03-12","E03-13"],"12–13","tahrirlandi",M,4,[1,4],"Ikki to‘g‘ri javob: «muqobil asosda Prezident saylovi» ham 1991-yilgi, ham 2000-yilgi saylovga mos; 1991 deb olinsa «1, 2, 4, 3» varianti ham to‘g‘ri.",[],
  "Darslik bo‘yicha tekshirildi: 1991 va 2000-yilgi saylovlar ikkalasi ham muqobil. Band aniqlashtirildi va 5-band (2011) qo‘shildi; javob yagona.",
  {"savol":"Voqealarni xronologik tartibda joylashtiring: 1) «Erk» partiyasi nomzodi qatnashgan prezidentlik saylovi; 2) vakolatni 2000-yilgacha uzaytirgan referendum; 3) Prezident 7 yil muddatga saylandi; 4) vakolatni 7 yilga uzaytirgan referendum; 5) vakolat 5 yilga qaytarildi.",
   "A":"1, 2, 4, 3, 5","B":"1, 2, 4, 5, 3","C":"2, 1, 4, 3, 5","D":"1, 4, 2, 3, 5","kalit":"A",
   "izoh":"«Erk» nomzodi S. Madaminov qatnashgan saylov 1991-yil 29-dekabrda bo‘lgan. 1995-yil 26-martdagi referendum vakolatni 2000-yilgacha uzaytirgan, 2002-yil 27-yanvardagi referendum esa 5 yildan 7 yilga oshirgan. Shu asosda 2007-yil 23-dekabrda Prezident 7 yilga saylangan. Vakolatning 5 yilga qaytarilishi 2011-yilga to‘g‘ri keladi, demak u 7 yillik saylovdan keyin turadi."},
  "5 ni 3 dan oldin qo‘yish 2011 va 2007 sanalarini chalkashtirishdan; referendumni (2) birinchi qo‘yish 1991-yilgi saylovni 2000-yilgi bilan adashtirishdan; 4 ni 2 dan oldin qo‘yish ikki referendum mazmunini almashtirishdan kelib chiqadi.", fx=True)
k(95,5,"Xronologiya","tahlil",["E03-15","E03-50","E03-16","E03-38"],"13, 16, 18","saqlandi",S,5,[11],"Izoh qisqa, MS+ uchun mulohaza zanjiri yetarli emas.",[],"Mazmun saqlanib, izoh boyitildi.",
  {"izoh":"Sanalar: I. Karimov 2016-yil 2-sentabrda vafot etgan; sud-huquq tizimini isloh qilish haqidagi farmon 21-oktabrda qabul qilingan; navbatdan tashqari saylov 4-dekabrda o‘tgan; A. Aripov 14-dekabrdan Bosh vazir etib tasdiqlangan. Mantiqan ham Bosh vazir almashinuvi Bosh vazir Sh. Mirziyoyev Prezident etib saylangandan keyin bo‘lishi kerak, sud farmoni esa saylovdan oldin qabul qilingan."},
  "Farmonni vafotdan oldin qo‘yish 21-oktabr sanasini bilmaslikdan; Aripovni saylovdan oldin qo‘yish Bosh vazir almashinuvining sababini tushunmaslikdan kelib chiqadi.")
k(96,5,"Sabab-oqibat","tahlil",["E03-29","E03-27","E03-35","E03-23"],"14–16","saqlandi",S,5,[11],"Izoh qisqa, mulohaza zanjiri to‘liq emas.",[],"Mazmun saqlanib, izoh boyitildi.",
  {"izoh":"1990-yil 15-noyabr farmoni bilan Vazirlar Mahkamasining Raisi Prezident bo‘lgan, rahbarlik esa vitse-prezidentga yuklangan. 1992-yil 4-yanvarda vitse-prezidentlik tugatilib, uning vakolatlari Bosh vazirga berilgan, Raislik esa Prezidentda qolgan. Bu holat 2003-yilda 89-moddadan Rais haqidagi qism olib tashlanguncha davom etgan. Palatalar 2005-yildan ishlagani uchun 1992-yilda Bosh vazirni ular tasdiqlay olmas edi."},
  "Palatalarda tasdiqlash 2005-yildan keyingi tartib; Bosh vazir Rais bo‘lishi 2003-yilgacha mumkin emas edi; vitse-prezidentlik 1992-yilda saqlanmagan.")
