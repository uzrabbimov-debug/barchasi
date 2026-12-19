# Saqlangan / tahrirlangan / ko'chirilgan asl savollar: K ro'yxati
K=[]
S,T,D,M="SAQLASH","TAHRIRLASH","DARAJANI O‘ZGARTIRISH","MANBA BILAN TEKSHIRISH"
def k(no,d,holat,qaror,hd,kog,tur,be,di,mez=(),muammo="—",takror=(),sabab="",fx=False,ov=None):
    K.append(dict(no=no,d=d,holat=holat,qaror=qaror,hd=hd,kog=kog,tur=tur,be=list(be),di=di,mez=list(mez),muammo=muammo,
                  takror=[f"trd_11_013#{x:03d}" for x in takror],sabab=sabab,fx=fx,ov=ov or {}))
SB="Bitta element, eslash; distraktorlar mavzu ichidagi bir jinsli faktlar. Faqat manba beti tuzatildi."
# ---------- 1-DARAJA ----------
k(1,1,"tahrirlandi",T,1,"eslash","Fakt",["E13-02"],"1992-yil iyul — ilm-fanni qo‘llab-quvvatlash farmoni; 1997-yil — Ma’mun akademiyasi tiklanishi; 2006-yil avgust — Fan va texnologiyalar qo‘mitasi sanasi.",
  [3],"Savolda «qaysi yili» deyilgan, variantlar esa bir yilning ikki oyini farqlaydi — so‘roq va javob mos emas.",[22],"So‘roq «qachon» shakliga keltirildi; mazmun saqlandi.",
  ov={"savol":"Oliy attestatsiya komissiyasi (OAK) qachon tashkil etilgan?"})
k(4,1,"saqlandi",S,1,"eslash","Fakt",["E13-06"],"OAK — alohida vakolatli organ; Vazirlar Mahkamasi huzurida 2006-yilda qo‘mita tuzilgan; Ma’mun akademiyasi markaz emas, FAning mintaqaviy bo‘linmasi.",sabab=SB)
k(5,1,"saqlandi",S,1,"eslash","Fakt",["E13-07"],"2000-yil — qo‘lyozmalar fondi YuNESKO ro‘yxatiga kiritilgan; 1992-yil — OAK tuzilgan; 2006-yil — qo‘mita tuzilgan.",sabab=SB)
k(7,1,"saqlandi",S,1,"eslash","Fakt",["E13-08"],"1997-yil — Ma’mun akademiyasi tiklangan yil; 2006-yil — qo‘mita; 1995-yil — FA a’zoligiga oxirgi saylov yili.",sabab=SB)
k(8,1,"tahrirlandi",T,1,"eslash","Fakt",["E13-09"],"Jamoatchilik kengashi faoliyati 2017-yilda qayta yo‘lga qo‘yilgan; Innovatsion rivojlanish vazirligi 2017-yilda, OAK 1992-yilda tuzilgan.",
  [5],"To‘g‘ri javob (to‘liq rasmiy nom) distraktorlardan ikki baravar uzun — uzunlik bo‘yicha topib olish mumkin.",[],"Distraktorlar ham to‘liq nom shakliga keltirildi, so‘roq tahrirlandi.",
  ov={"savol":"2006-yil avgustdagi qarorga muvofiq Vazirlar Mahkamasi huzurida qanday tuzilma tashkil etildi?","A":"Eng yangi tarix bo‘yicha Jamoatchilik kengashi","B":"Innovatsion rivojlanish vazirligi","C":"Oliy attestatsiya komissiyasi (OAK)"})
k(9,1,"saqlandi",S,1,"eslash","Fakt",["E13-11"],"2010-yil — «O‘zbekiston Arxeologiyasi» jurnali, 2012-yil — Biotibbiyot markazi, 2006-yil — qo‘mita bilan bog‘liq sanalar.",sabab=SB)
k(10,1,"saqlandi",S,1,"eslash","Fakt",["E13-12"],"3000 dan ziyod — shartnomalar soni; 8000 va 1000 raqamlari darslikda yarmarkalarga nisbatan berilmagan.",sabab=SB)
k(11,1,"saqlandi",S,1,"eslash","Fakt",["E13-20"],"10, 2,8 va 4,2 marta degan ko‘rsatkichlar darslikda yo‘q; 2,8 — 8,2 raqamining o‘rni almashgan ko‘rinishi.",sabab=SB)
k(12,1,"saqlandi",S,1,"eslash","Fakt",["E13-16"],"2002-yildan «O‘zbekistonda arxeologik tadqiqotlar» yillik to‘plami chiqqan; 2008-yil — yarmarkalar boshlangan, 2012-yil — integratsiya bosqichi.",sabab=SB)
k(13,1,"saqlandi",S,1,"eslash","Fakt",["E13-18"],"Ma’lumotnoma Parij, Moskva yoki Toshkentda emas, Londonda va ingliz tilida chop etilgan.",takror=[99],sabab=SB+" #099 shu faktni takrorlagani uchun almashtirildi.")
k(14,1,"saqlandi",S,1,"eslash","Fakt",["E13-22"],"«Biotibbiyot» — 2012-yilda Immunologiya institutida ochilgan markaz; axborot texnologiyalari va nanotexnologiyalar nomli markaz darslikda yo‘q.",sabab=SB)
k(15,1,"saqlandi",S,1,"eslash","Fakt",["E13-24"],"2 ta institut 2014-yilda OTM qoshiga o‘tkazilgan; 9 ta muassasa 2017-yilda FAga qaytarilgan; 4 ta — 2012-yilda o‘tkazilgan mintaqaviy markazlar soni.",sabab=SB)
k(16,1,"saqlandi",S,1,"eslash","Fakt",["E13-26"],"2012-yil — farmon qabul qilingan yil, tizim esa 2013-yildan joriy etilgan; 2017-yil fevral — ikki bosqichli tizimga o‘tilgan sana; 2014-yil — integratsiya bilan bog‘liq.",sabab=SB)
k(17,1,"saqlandi",S,1,"eslash","Fakt",["E13-28"],"Ikki bosqichli tizim falsafa doktori va fan doktori darajalarini beradi; «fan nomzodi» va «magistr» bu tizimdagi darajalar sifatida ko‘rsatilmagan.",takror=[100],sabab=SB+" #100 shu faktni takrorlagani uchun almashtirildi.")
k(18,1,"saqlandi",S,1,"eslash","Fakt",["E13-30"],"2017-yil 17-fevral — FA haqidagi farmon va qaror, 2017-yil 29-dekabr — akademiklar tasdiqlangan sana; «2016-yil 17-fevral» — sanalarni aralashtirishdan kelib chiqqan.",sabab=SB)
k(19,1,"saqlandi",S,1,"eslash","Fakt",["E13-39"],"63 — 2017-yilgacha qolgan akademiklar, 22 — tanaffus yillari, 36 — ming mutaxassis soniga oid raqam.",sabab=SB)
k(20,1,"saqlandi",S,1,"eslash","Fakt",["E13-40"],"36 (ming) — mutaxassislar, 63 — akademiklar, 9 — FAga qaytarilgan muassasalar soni.",sabab=SB)
k(38,1,"ko‘chirildi",D,1,"eslash","Fakt",["E13-33"],"3 ta — FAning yangi bo‘limlari soni; 4 va 5 — 2012-yilda OTMlarga o‘tkazilgan markaz va institutlar soni.",
  [6],"Bitta raqamni eslash — 2-daraja emas, 1-daraja.",[],"1-darajaga ko‘chirildi (matn o‘zgarmagan).")
k(28,1,"ko‘chirildi",D,1,"eslash","Fakt",["E13-13"],"36 va 63 — darslikdagi boshqa raqamlar (mutaxassislar, akademiklar), 400 — ilmiy muassasalar soni; shartnomalar qiymati 113 mlrd. so‘mdan ortiq.",
  [3,5,6],"«…bo‘lsa, qiymati qancha» — savol masala ko‘rinishida, lekin javob oddiy eslash; «4000 mlrd.» distraktori bema’ni.",[29],"So‘roq soddalashtirildi, distraktorlar almashtirildi va 1-darajaga ko‘chirildi.",
  ov={"savol":"2008-yildan buyon Toshkentdagi innovatsion yarmarkalar doirasida tuzilgan 3000 dan ziyod shartnomaning umumiy qiymati qancha?",
      "A":"36 mlrd. so‘mdan ortiq","B":"63 mlrd. so‘mdan ortiq","C":"113 mlrd. so‘mdan ortiq","D":"400 mlrd. so‘mdan ortiq","kalit":"C",
      "izoh":"Darslikka ko‘ra, 2008-yildan buyon umumiy qiymati 113 mlrd. so‘mdan ortiq bo‘lgan 3000 dan ziyod shartnoma tuzilgan."})
k(40,1,"ko‘chirildi",D,1,"eslash","Fakt",["E13-40"],"Fan doktori va fan nomzodi sonlarining o‘rni almashtirilgan; 400 — muassasalar, 36 ming — barcha mutaxassislar soni.",
  [6],"Ikki raqamni eslash — haqiqiy daraja 1.",[20],"1-darajaga ko‘chirildi (matn o‘zgarmagan).")
# ---------- 2-DARAJA ----------
k(2,2,"ko‘chirildi",D,2,"tushunish","Tushuncha",["E13-03"],"Qo‘lyozmalar Sharqshunoslik instituti fondida saqlanadi; olimlarni xorijga yuborish 1992-yil iyuldagi farmon, bozorga chiqarish tijorat markazi bilan bog‘liq.",
  [6],"Tashkilot vazifasini (tushunchani) farqlash — 2-daraja talabiga mos.",[21],"2-darajaga ko‘chirildi (matn o‘zgarmagan).")
k(3,2,"ko‘chirildi",D,2,"tushunish","Fakt",["E13-04","E13-05"],"Qolgan hujjatlar 2006-yilgi qaror, 2017-yilgi vazirlik to‘g‘risidagi qaror va 2017-yil 29-dekabrdagi farmonga ishora qiladi — ular olimlarni xorijga yuborish bilan bog‘liq emas.",
  [6],"Hujjat ↔ natija bog‘lanishi — 2-daraja talabiga mos.",[22,41,78],"2-darajaga ko‘chirildi (matn o‘zgarmagan).")
k(6,2,"ko‘chirildi",D,2,"tushunish","Fakt",["E13-07"],"Ma’mun akademiyasi vazirlik, OAK filiali yoki tijorat markazi bo‘lmagan — u FAning mintaqaviy bo‘linmasi sifatida tiklangan.",
  [6],"Maqomni tushunish — 2-daraja.",[80,98],"2-darajaga ko‘chirildi; #080, #098 shu faktni takrorlagani uchun almashtirildi.")
k(22,2,"saqlandi",S,2,"tushunish","Taqqoslash",["E13-02","E13-04"],"Tijorat markazi va Ma’mun akademiyasi OAK bilan juftlashtirilgan, lekin OAK iyulda emas, martda tuzilgan; qo‘llab-quvvatlash farmoni esa iyulda qabul qilingan.",
  takror=[41,78],sabab="Sana ↔ hodisa bog‘lanishi; #041, #078 shu juftlikni takrorlagani uchun almashtirildi.")
k(23,2,"saqlandi",S,2,"tushunish","Tushuncha",["E13-06"],"Arxeologik nashrlar FA institutlariga, attestatsiya OAKga tegishli; qo‘lyozmalarni YuNESKOga taqdim etish markaz vazifasi bo‘lmagan.",
  takror=[72],sabab="Tashkilot vazifasini tushunish; #072 takror sifatida almashtirildi.")
k(25,2,"saqlandi",S,2,"tushunish","Fakt",["E13-08"],"Fond «yagona», «eng qadimiy kutubxona» yoki «arxeologik to‘plam» deb emas, dunyoning eng boy qo‘lyozmalar xazinalaridan biri deb baholangan.",
  takror=[93],sabab="Voqea ↔ baho bog‘lanishi; #093 takror sifatida almashtirildi.")
k(26,2,"saqlandi",S,2,"tushunish","Tushuncha",["E13-10"],"Akademiklarni tasdiqlash — 2017-yilgi farmon, olimlarni xorijga yuborish — 1992-yilgi farmon, ilmiy darajalar — attestatsiya tizimi bilan bog‘liq.",
  takror=[96],sabab="Tuzilma ↔ vazifa; #096 takror sifatida almashtirildi.")
k(27,2,"saqlandi",S,2,"tushunish","Taqqoslash",["E13-09","E13-36"],"OAK 1992-yilda, tijorat markazi 1992-yilda tuzilgan; uchinchi juftlikda sanalar o‘rni almashtirilgan.",sabab="Sana ↔ tuzilma bog‘lanishi, 2-darajaga mos.")
k(29,2,"saqlandi",S,2,"tushunish","Taqqoslash",["E13-12","E13-13"],"Ishlanma va shartnoma sonlari o‘rni almashtirilgan; 8000 raqami darslikda yo‘q; 113 — shartnomalar soni emas, ularning mlrd. so‘mdagi qiymati.",
  takror=[45,86],sabab="Ikki ko‘rsatkichni farqlash; #045, #086 takror sifatida almashtirildi.")
k(30,2,"saqlandi",S,2,"tushunish","Fakt",["E13-15"],"2010-yildan «O‘zbekiston Arxeologiyasi» ilmiy jurnali chiqqan; 2002-yildagi nashr jurnal emas, yillik to‘plam.",
  takror=[47,71],sabab="Nashr ↔ yil ↔ shakl bog‘lanishi; #047, #071 takror sifatida almashtirildi.")
k(31,2,"saqlandi",S,2,"tushunish","Fakt",["E13-17"],"Darslikda qadimiy shaharlarni qayta qurish, nomini o‘zgartirish yoki xaritasini YuNESKOga topshirish haqida gap yo‘q.",sabab="Tadqiqot ↔ natija; C element, 2-daraja uchun maqbul.")
k(32,2,"saqlandi",S,2,"tushunish","Sabab-oqibat",["E13-19","E13-18"],"Eksport kamaymagan (8,2 marta oshgan); FA tarkibining qisqarishi va ilmiy darajalar tizimining o‘zgarishi bu nashrga aloqador emas.",
  takror=[48,70],sabab="Fakt ↔ xulosa bog‘lanishi; #048, #070 takror sifatida almashtirildi.")
k(33,2,"saqlandi",S,2,"tushunish","Taqqoslash",["E13-22","E13-23"],"Institutlar o‘rni yoki yillar almashtirilgan; 2010 va 2013-yillar markazlar ochilishiga tegishli emas.",sabab="Yil ↔ institut bog‘lanishi.")
k(34,2,"saqlandi",S,2,"tushunish","Sabab-oqibat",["E13-24"],"Dissertatsiya himoyasi bekor qilinmagan, FA tugatilmagan; eksport o‘sishi mustaqillikning dastlabki yillariga oid.",sabab="Chora ↔ maqsad bog‘lanishi.")
k(35,2,"saqlandi",S,2,"tushunish","Fakt",["E13-25"],"Ilmiy-o‘quv markazlari 2011–2012-yillarda FA tizimida tuzilgan; vazirlik 2017-yilda tuzilgan; mintaqaviy bo‘linma — Ma’mun akademiyasi maqomi.",
  takror=[52],sabab="Chora mazmunini tushunish; #052 takror sifatida almashtirildi.")
k(36,2,"saqlandi",S,2,"tushunish","Taqqoslash",["E13-26","E13-28"],"Uch bosqichli tizim darslikda yo‘q; 2014-yil — integratsiya yili; bir va ikki bosqichli tizimlarning tartibi teskari berilgan juftlik ham noto‘g‘ri.",
  takror=[53],sabab="Sana ↔ tizim; #053 takror sifatida almashtirildi.")
k(37,2,"saqlandi",S,2,"tushunish","Sabab-oqibat",["E13-27"],"OAK tugatilmagan, fan doktori darajasi bekor qilinmagan; darslikka ko‘ra ilmiy salohiyat oshmagan, aksincha tushib ketgan.",
  takror=[54,62],sabab="Sabab ↔ oqibat; #054, #062 takror sifatida almashtirildi.")
k(39,2,"saqlandi",S,2,"tushunish","Taqqoslash",["E13-38","E13-39"],"63 va 32 raqamlari o‘rni almashtirilgan; 22 — tanaffus yillari soni; 36 — mutaxassislar soniga (ming) oid raqam.",sabab="Ikki raqamni vaziyat bilan bog‘lash.")
k(84,2,"ko‘chirildi",D,2,"tushunish","Fakt",["E13-35"],"Darslikda «qayta yo‘lga qo‘yildi» deyilgan — demak kengash ilk bor tuzilmagan; Navoiy bo‘limi va vazirlik bu kengash bilan bog‘lanmagan.",
  [6,12],"Bitta iborani tushunish — MS+ darajasidagi tahlil talab qilinmaydi.",[],"2-darajaga ko‘chirildi (matn o‘zgarmagan).")
k(75,2,"ko‘chirildi",D,2,"tushunish","Fakt",["E13-41"],"Bu olimlar «Mulohaza qiling!» ruknida tarix fani akademiklari sifatida keltirilgan; arxeologiya va sharqshunoslik — tarixga yaqin sohalar, immunologiya — boshqa fan.",
  [2,6],"Fakt darslikning 85-betida bor, savolda esa «qo‘llanmaga ko‘ra» deyilgan; shaxs ↔ soha bog‘lanishi 4-daraja emas.",[],"Manba ifodasi tuzatildi va 2-darajaga ko‘chirildi.",
  ov={"savol":"Darslikka ko‘ra, Ahmadali Asqarov, Edvard Rtveladze, Anatoliy Sagdullayev va Dilorom Yusupova qaysi fan sohasidagi akademiklar?",
      "izoh":"«Mulohaza qiling!» ruknida bu to‘rt olim tarix fani sohasida faoliyat olib borayotgan akademiklar sifatida keltirilgan (darslik yozilgan 2018-yil holati)."})
# ---------- 3-DARAJA ----------
k(42,3,"saqlandi",S,3,"qo‘llash","Xronologiya",["E13-02","E13-07","E13-08","E13-09"],"Boshqa tartiblarda Ma’mun akademiyasi (1997) OAKdan (1992) oldin yoki qo‘mita (2006) YuNESKO ro‘yxatidan (2000) oldin qo‘yilgan.",
  takror=[61,43],sabab="To‘rt voqeani tartiblash — 3-daraja; #061 aynan shu to‘rt voqeani takrorlagani uchun almashtirildi.")
k(44,3,"saqlandi",S,3,"tahlil","Tushuncha",["E13-10","E13-39"],"Ustuvor yo‘nalishlar, integratsiya va xalqaro hamkorlik qo‘mitaga yuklatilgan vazifalar; akademiklarni tasdiqlash — 2017-yilgi farmon mazmuni.",
  takror=[96],sabab="Vazifalar ichidan begonasini ajratish; #096 takror sifatida almashtirildi.")
k(49,3,"tahrirlandi",M,3,"qo‘llash","Xronologiya",["E13-22","E13-23","E13-24","E13-25"],"Boshqa tartiblarda 2011-yilgi Fizika-texnika markazi yoki 2014-yilgi o‘zgarish noto‘g‘ri o‘ringa qo‘yilgan.",
  [4],"Asl variantlarda «2, 4, 1, 3» (kalit) va «2, 1, 4, 3» ikkalasi ham himoyalanadi: Immunologiya markazi ham, 5 ta institutning o‘tkazilishi ham 2012-yilga to‘g‘ri keladi.",[67],
  "Darslik bilan tekshirildi: ikkala voqea 2012-yilda; ikki ma’nolilikni yo‘qotish uchun «2, 1, 4, 3» varianti boshqasiga almashtirildi, savol so‘rovi tahrirlandi.",
  ov={"savol":"Voqealarni sodir bo‘lish tartibida joylashtiring: 1) 5 ta institut OTMlarga o‘tkazildi; 2) Fizika-texnika institutida ilmiy-o‘quv markazi ochildi; 3) 2 ta institut OTM qoshidagi markazlarga aylantirildi; 4) Immunologiya institutida markaz ish boshladi.",
      "A":"2, 4, 1, 3","B":"4, 2, 1, 3","C":"2, 3, 4, 1","D":"1, 2, 4, 3","kalit":"A",
      "izoh":"Fizika-texnika markazi — 2011-yil; Immunologiya institutidagi «Biotibbiyot» markazi va 5 ta institutning OTMlarga o‘tkazilishi — 2012-yil (darslikda markaz avval, o‘tkazish «2012-yildan esa» deb keyin bayon qilinadi); 2 ta institut — 2014-yil."})
k(50,3,"saqlandi",S,3,"tahlil","Taqqoslash",["E13-24","E13-25"],"Raqamlar yillar o‘rtasida almashtirilgan; 9 ta muassasa 2012-yilda emas, 2017-yilda FAga qaytarilgan.",sabab="Ikki bosqichni taqqoslash, 3-darajaga mos.")
k(51,3,"saqlandi",S,3,"tushunish","Tushuncha",["E13-21","E13-44"],"Eksport, attestatsiya va FA a’zolari saylovi ilmiy-o‘quv markazlari bilan bog‘liq emas.",sabab="Jarayonning bosqichini aniqlash.")
k(55,3,"tahrirlandi",M,3,"qo‘llash","Xronologiya",["E13-26","E13-30","E13-32","E13-39"],"Boshqa tartiblarda 2013-yilgi bir bosqichli tizim 2016-yil oxiridagi uchrashuvdan keyin yoki FA hujjatlari uchrashuvdan oldin qo‘yilgan.",
  [4],"«Farmon va qaror qabul qilindi» (2017-yil 17-fevral) va «ikki bosqichli tizimga o‘tildi» (2017-yil fevral) bir oyga to‘g‘ri keladi — «2, 1, 4, 3» (kalit) va «2, 4, 1, 3» ikkalasi ham himoyalanadi.",[91],
  "Darslik bilan tekshirildi: ikki bosqichli tizimning aniq kuni berilmagan. 4-band 2013-yilgi bir bosqichli tizimga almashtirildi, variantlar yangilandi.",
  ov={"savol":"Voqealarni xronologik tartibda joylashtiring: 1) FA faoliyatiga oid farmon va qaror qabul qilindi; 2) Prezident olimlar bilan ilk bor uchrashdi; 3) FAning yangi haqiqiy a’zolari tasdiqlandi; 4) dissertatsiya himoyasining bir bosqichli tizimi joriy etildi.",
      "A":"2, 4, 1, 3","B":"4, 2, 1, 3","C":"4, 1, 2, 3","D":"2, 1, 4, 3","kalit":"B",
      "izoh":"Bir bosqichli tizim — 2013-yil 1-yanvar; uchrashuv — 2016-yil 30-dekabr; FA haqidagi farmon va qaror — 2017-yil 17-fevral; 32 nafar yangi akademik — 2017-yil 29-dekabr."})
k(56,3,"saqlandi",S,3,"tahlil","Taqqoslash",["E13-47","E13-32","E13-33"],"Akademiklar 29-dekabrdagi farmon bilan, vazirlik alohida qaror bilan tasdiqlangan; to‘rtinchi juftlikda farmon va qaror mazmuni o‘rni almashtirilgan.",
  takror=[83],sabab="Ikki hujjat mazmunini taqqoslash; #083 takror sifatida almashtirildi.")
k(57,3,"saqlandi",S,3,"qo‘llash","Fakt",["E13-34","E13-35"],"Mintaqaviy markazlar va tijorat markazi boshqa yillarga oid; 9 — qaytarilgan muassasalar, bo‘limlar emas; OAK 1992-yilda tuzilgan.",
  takror=[68],sabab="Qaror natijalarini ajratish; #068 takror sifatida almashtirildi.")
k(58,3,"saqlandi",S,3,"tahlil","Taqqoslash",["E13-46","E13-10","E13-37"],"Attestatsiya — OAK vazifasi; yarmarkalar 2008-yildan o‘tkaziladi, vazirlik ularni joriy qilmagan; uchinchi javobda vazifalar teskari berilgan.",
  takror=[65],sabab="Ikki tuzilma vazifalarini taqqoslash; #065 takror sifatida almashtirildi.")
k(59,3,"saqlandi",S,3,"tahlil","Sabab-oqibat",["E13-39","E13-38"],"Haqiqiy a’zolik bekor qilinmagan, FA bu farmon bilan tuzilmagan; 63 — qolgan akademiklar soni, yangi tasdiqlanganlar emas.",sabab="Farmon ahamiyatini asoslash (22 yillik tanaffus bilan bog‘lash).")
k(60,3,"saqlandi",S,3,"qo‘llash","Sabab-oqibat",["E13-38","E13-39"],"Akademiklar soni ko‘paymagan va o‘zgarmay qolmagan; 32 — yangi tasdiqlanganlar soni, qolganlar emas.",sabab="Jarayon natijasini tushunish (C/B element).")
k(95,3,"ko‘chirildi",D,3,"tushunish","Sabab-oqibat",["E13-01","E13-27","E13-38"],"Akademiklar sonining qisqarishi, OTMlarga o‘tkazish va bir bosqichli tizimdagi muammolar keyingi yillarga (2012–2017) oid sabablar.",
  [6],"Bitta sabab-oqibat bog‘lanishi; distraktorlarni davr bo‘yicha ajratish kerak — 3-daraja, MS+ emas.",[],"3-darajaga ko‘chirildi (matn o‘zgarmagan).")
k(74,3,"ko‘chirildi",D,3,"tushunish","Sabab-oqibat",["E13-25","E13-45"],"Eksportni oshirish, bir bosqichli tizim va mintaqaviy bo‘linmalarni ko‘paytirish 2014-yilgi o‘zgarish maqsadi sifatida ko‘rsatilmagan.",
  [6],"Chora ↔ maqsad — bitta bog‘lanish, 4-daraja talab qiladigan ko‘p bosqichli tahlil yo‘q.",[52],"3-darajaga ko‘chirildi (matn o‘zgarmagan).")
k(76,3,"ko‘chirildi",D,3,"tahlil","Tushuncha",["E13-31","E13-29"],"OAK orqali kadrlar tayyorlash va olimlarni xorijga yuborish 1992-yilgi hujjatlarga, institutlarni OTMlarga o‘tkazish 2012–2014-yillarga oid.",
  [6],"Hujjat mazmunini boshqa hujjatlardan ajratish — 3-daraja.",[],"3-darajaga ko‘chirildi (matn o‘zgarmagan).")
k(81,3,"ko‘chirildi",D,3,"tahlil","Tushuncha",["E13-44","E13-42","E13-43"],"Immunologiya — yunoncha, innovatsiya — inglizcha so‘z; integratsiya ham lotincha, yunoncha emas.",
  [6],"Atamalarni taqqoslash — tahlil talab qiladi, lekin tarixiy dalillardan xulosa chiqarish yo‘q; MS+ emas.",[],"3-darajaga ko‘chirildi (matn o‘zgarmagan).")
# ---------- 4-DARAJA ----------
k(67,4,"saqlandi",S,4,"tahlil","Xronologiya",["E13-45","E13-21","E13-24","E13-25","E13-33"],"Noto‘g‘ri tartiblarda 2014-yilgi o‘tkazish 2012-yilgidan oldin, 2017-yilgi qaytarish 2014-yildan oldin yoki ilmiy-o‘quv markazlari 2012-yildan keyin qo‘yilgan.",sabab="To‘rt bosqichli jarayonni tiklash — 4-daraja.")
k(69,4,"tahrirlandi",T,4,"tahlil","Grafik/jadval",["E13-06","E13-02","E13-07","E13-11"],"1992 — OAK, 1997 — Ma’mun akademiyasi, 2008 — birinchi yarmarka darslikka mos; xato faqat tijorat markazi sanasida.",
  [3],"Jadvalda ASCII apostrof («Ma'mun»); so‘roq «xato bor» deb noaniq.",[],"Jadval imlosi va so‘roq tahrirlandi; mazmun saqlandi.",
  ov={"savol":"Ilm-fanga oid voqealar jadvalda berilgan. Qaysi qatordagi ma’lumot darslikka zid?",
      "rasm":{"tur":"jadval","ustunlar":["Qator","Yil","Voqea"],"qatorlar":[[1,"1992","Oliy attestatsiya komissiyasi tuzildi"],[2,"1997","Xorazm Ma’mun akademiyasi qayta tiklandi"],[3,"2008","Toshkentda birinchi innovatsion yarmarka"],[4,"2008","Innovatsiya tijorat markazi tuzildi"]]}})
k(87,4,"ko‘chirildi",D,4,"tahlil","Xronologiya",["E13-23","E13-24","E13-26","E13-25"],"4-band (2 ta institut OTM qoshiga) 2014-yilga oid, shuning uchun uni o‘z ichiga olgan javoblar noto‘g‘ri.",
  [6],"Bir yilga oid to‘rt faktni saralash — 4-daraja; MS+ dagi chuqur xulosa talab qilinmaydi.",[],"4-darajaga ko‘chirildi (matn o‘zgarmagan).")
k(91,4,"ko‘chirildi",D,4,"tahlil","Xronologiya",["E13-26","E13-30","E13-33","E13-39"],"Noto‘g‘ri tartiblarda 2016-yil oxiridagi uchrashuv 2013-yildan oldin yoki 29-dekabrdagi tasdiqlash 17-fevraldan oldin qo‘yilgan.",
  [6],"To‘rt sanani tartiblash — 4-daraja; MS+ uchun yetarli emas.",[55],"4-darajaga ko‘chirildi (matn o‘zgarmagan).")
k(92,4,"ko‘chirildi",D,4,"tahlil","Taqqoslash",["E13-36","E13-26","E13-39","E13-02"],"2012-yilgi attestatsiya hujjati, 1992-yilgi OAK hujjati va 2017-yil 29-dekabrdagi akademiklar hujjati — farmonlar.",
  [6],"To‘rt hujjat turini farqlash — ko‘p faktli tahlil (4-daraja), MS+ dagi mulohaza zanjiri yo‘q.",[],"4-darajaga ko‘chirildi (matn o‘zgarmagan).")
k(97,4,"ko‘chirildi",M,4,"tahlil","Xronologiya",["E13-30","E13-39","E13-36"],"Akademiklar uchrashuv kuni emas, 2017-yil 29-dekabrda tasdiqlangan; vazirlik 2016-yilda emas, 2017-yilda tuzilgan — shu ikki fikrni to‘g‘ri deb hisoblagan javoblar noto‘g‘ri.",
  [1,4,6],"3-fikr («uchrashuvdan so‘ng 32 akademik tasdiqlandi») aslida to‘g‘ri — tasdiqlash uchrashuvdan keyin (2017-yil 29-dekabr) bo‘lgan; kalit «3 noto‘g‘ri» deb hisoblaydi, natijada to‘g‘ri javob variantlar orasida yo‘q.",[],
  "Darslik bilan tekshirildi: 3-fikr «shu uchrashuv kuni tasdiqlandi» shakliga keltirildi (endi aniq noto‘g‘ri), kalit to‘g‘ri bo‘ldi; 4-darajaga ko‘chirildi.",True,
  ov={"savol":"Fikrlarni baholang: 1) Prezident yetakchi olimlar bilan ilk bor 2016-yil 30-dekabrda uchrashdi; 2) uchrashuvda ilm-fanga e’tiborni kuchaytirish belgilandi; 3) FAning 32 nafar yangi a’zosi shu uchrashuv kuni tasdiqlandi; 4) Innovatsion rivojlanish vazirligi 2016-yilda tuzildi.",
      "izoh":"1- va 2-fikr darslikka mos. 32 nafar akademik uchrashuv kuni emas, deyarli bir yil o‘tib — 2017-yil 29-dekabrdagi farmon bilan tasdiqlangan; Innovatsion rivojlanish vazirligi 2017-yilda tuzilgan."})
