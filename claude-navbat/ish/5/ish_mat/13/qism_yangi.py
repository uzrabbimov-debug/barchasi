# Almashtirilgan asl savollar auditi (A) va o'rniga yozilgan yangi savollar (N)
A=[]
def a(no,eski,hd,kog,be,mez,muammo,takror,sabab,fx=False):
    A.append(dict(no=no,eski=eski,hd=hd,kog=kog,be=be,mez=mez,muammo=muammo,takror=[f"trd_11_013#{x:03d}" for x in takror],sabab=sabab,fx=fx))
HIS="Savolda kerakli raqamlar berilgan yoki yechim oddiy arifmetik amalga tayanadi; tarixiy fikrlash talab etilmaydi, «Masala» turi tarix testiga xos emas."
TK="Mazmunan takror: shu faktni boshqa savol xuddi shu usulda tekshiradi."
a(21,2,1,"eslash",["E13-03","E13-02"],[3,7],"«Dissertatsiya topshirish» — darslikda OAK ilmiy kadrlar tayyorlanishini tashkil etuvchi organ deyiladi; savol #001 va #002 ni takrorlaydi.",[1,2],"Takror; o‘rniga yarmarka ko‘rsatkichlarining davr doirasini farqlovchi 3-daraja savol yozildi.")
a(24,2,1,"eslash",["E13-07"],[7],"#005 ning teskari shakli (yil → voqea o‘rniga voqea → yil).",[5,43],"Takror; o‘rniga ilm-fan rivoji bosqichlarini tartiblovchi savol yozildi.")
a(41,3,2,"tushunish",["E13-02","E13-04"],[6,7],"#022 va #078 bilan bir xil mart/iyul juftligi; 3-daraja talab qiladigan tahlil yo‘q.",[22,78],"Takror; o‘rniga «innovatsiya» atamasini vaziyatga qo‘llash savoli yozildi.")
a(43,3,2,"eslash",["E13-07","E13-08"],[6,7],"#042 xronologiyasi va #005, #007 dagi sanalarni juftlik shaklida takrorlaydi.",[42,5,7],"Takror; o‘rniga Innovatsion rivojlanish vazirligi vazifasini qo‘llash savoli yozildi.")
a(45,3,2,"tushunish",["E13-12","E13-13"],[6,7],"#029 dagi ishlanma/shartnoma solishtirishini takrorlaydi.",[29,86],"Takror; o‘rniga ilmiy darajalar tizimi va fan nomzodlari haqidagi xulosa savoli yozildi.")
a(46,3,1,"eslash",["E13-14"],[6],"Ro‘yxatdagi bitta sohani tanish — 1-daraja eslash; 3-darajaga mos emas.",[94],"Daraja mos emas, 1-darajada o‘rin yo‘q; o‘rniga FA–OTM o‘zgarishlari jadvali tahlili yozildi. E13-14 elementi 5-darajadagi yangi savolda qamraldi.")
a(47,3,2,"eslash",["E13-15","E13-16"],[6,7],"#030 va #012 dagi arxeologik nashrlarni juftlik shaklida takrorlaydi.",[30,12,71],"Takror; o‘rniga 1992-yilgi farmonlar haqidagi fikrdagi xatoni topish savoli yozildi.")
a(48,3,2,"tushunish",["E13-19"],[6,7],"#032 bilan aynan bir fakt va bir xil kognitiv usul.",[32,70],"Takror; o‘rniga turli yo‘nalishdagi to‘rt voqeani tartiblash savoli yozildi.")
a(52,3,2,"tushunish",["E13-25"],[7],"#074 ning teskari shakli (maqsad → chora), #035 bilan ham mazmunan bir xil.",[74,35],"Takror; o‘rniga «bir yilda sodir bo‘lgan voqealar» savoli yozildi.")
a(53,3,2,"tushunish",["E13-26","E13-28"],[6,7],"#036 dagi bir/ikki bosqichli tizim juftligini takrorlaydi.",[36],"Takror; o‘rniga bir bosqichli tizim amal qilgan davrni aniqlash savoli yozildi.")
a(54,3,2,"tushunish",["E13-27"],[7],"#037 dagi sababni takrorlaydi.",[37,62],"Takror; o‘rniga raqamlarni ma’lumot bilan moslashtirish savoli yozildi.")
a(61,4,3,"qo‘llash",["E13-02","E13-07","E13-08","E13-09"],[6,7],"#042 dagi aynan shu to‘rt voqeani xronologik tartiblash.",[42],"Aynan takror; o‘rniga hujjat ↔ natija moslashtirish savoli yozildi.")
a(62,4,2,"tushunish",["E13-27"],[6,7],"#037 dagi sababni takrorlaydi; 4-daraja talab qiladigan ikki fikrlash amali yo‘q.",[37,54],"Takror; o‘rniga 2006-yilgi qo‘mita haqidagi fikrdagi xatoni topish savoli yozildi.")
a(63,4,2,"qo‘llash",["E13-38","E13-39"],[9,10,12],HIS,[19,39],"Arifmetik masala (63 + 32); o‘rniga FA tuzilmasi raqamlari jadvalidagi xatoni topish savoli yozildi.")
a(64,4,2,"qo‘llash",["E13-38"],[9,12],HIS,[60],"Arifmetik masala; o‘rniga 2015-yil vaziyatida anaxronizmni aniqlash savoli yozildi.")
a(65,4,3,"tahlil",["E13-46"],[6,7],"#058 bilan qo‘mita va vazirlik vazifalarini aynan bir usulda taqqoslaydi.",[58],"Takror; o‘rniga «dalil — xulosa» juftligini baholash savoli yozildi.")
a(66,4,2,"tushunish",["E13-22","E13-21"],[6,7],"#014 (institut va markaz) va #051 (integratsiya jarayoni) ni birlashtirib takrorlaydi.",[14,51],"Takror; o‘rniga ikki voqea oralig‘idagi voqeani aniqlash savoli yozildi.")
a(68,4,2,"eslash",["E13-33","E13-34"],[6,7],"#057 va #038 dagi qaror natijalarini takrorlaydi.",[57,38],"Takror; o‘rniga ikki faktni asossiz sababiy bog‘lashdagi mantiqiy xatoni topish savoli yozildi.")
a(70,4,2,"tushunish",["E13-19"],[6,7],"#032 ning teskari shakli (xulosa → dalil).",[32,48],"Takror; o‘rniga Ma’mun akademiyasi va Navoiy bo‘limini taqqoslash savoli yozildi.")
a(71,4,2,"eslash",["E13-15","E13-16"],[6,7],"#030 dagi arxeologik nashrlarni takrorlaydi; 4-daraja tahlil yo‘q.",[30,47],"Takror; o‘rniga 2006-yilgi qo‘mita vazifalari parchasini tahlil qilish (MS+, manba) savoli yozildi.")
a(72,4,2,"tushunish",["E13-06"],[6,7],"#023 dagi markaz vazifasini takrorlaydi.",[23],"Takror; o‘rniga 2017-yil 17-fevral farmoni parchasi bo‘yicha manba tahlili yozildi.")
a(73,4,1,"qo‘llash",["E13-12"],[9,10,12],HIS,[10],"Arifmetik masala (4000 : 8); o‘rniga Harakatlar strategiyasi parchasi bo‘yicha manba tahlili yozildi.")
a(77,4,1,"qo‘llash",["E13-26","E13-28"],[9,10,12],HIS,[16,36],"Arifmetik masala (yillar ayirmasi); o‘rniga mustaqillikning dastlabki yillari haqidagi parcha tahlili yozildi.")
a(78,4,2,"tushunish",["E13-02","E13-04"],[6,7],"#022 va #041 dagi mart/iyul juftligini uchinchi marta takrorlaydi.",[22,41],"Takror; o‘rniga integratsiya bosqichlari haqidagi parcha tahlili yozildi.")
a(79,4,1,"qo‘llash",["E13-40"],[9,12],HIS,[40],"Arifmetik masala (2000 + 9000); o‘rniga xalqaro aloqalar haqidagi ko‘p faktli xulosa savoli yozildi.")
a(80,4,2,"tushunish",["E13-07"],[6,7],"#006 dagi Ma’mun akademiyasi maqomini takrorlaydi.",[6,98],"Takror; o‘rniga FA haqiqiy a’zolari dinamikasidan xulosa chiqarish savoli yozildi.")
a(82,5,2,"eslash",["E13-09"],[6,7,11],"#008 ni takrorlaydi; izohdagi «alohida tuzilgan vazirlik bilan aralashtirmaslik kerak» degan da’vo tasdiqlanmagan (qo‘mita amalda 2017-yilda vazirlikka aylantirilgan bo‘lishi mumkin — manba_konflikt).",[8],"Takror va izoh muammoli; o‘rniga innovatsiya tuzilmalari evolyutsiyasi bo‘yicha ko‘p faktli xulosa yozildi.")
a(83,5,3,"tahlil",["E13-32","E13-47"],[6,7],"#056 bilan farmon va qaror mazmunini aynan bir usulda farqlaydi; MS+ emas.",[56],"Takror; o‘rniga olimlar yutuqlari ro‘yxati va integratsiya markazlarini solishtiruvchi ko‘p faktli savol yozildi.")
a(85,5,1,"qo‘llash",["E13-20"],[9,10,12],HIS,[11],"Arifmetik masala (50 · 8,2); o‘rniga ilmiy darajalar tizimining sabab-oqibat zanjiri savoli yozildi.")
a(86,5,2,"eslash",["E13-12","E13-13"],[6,7],"#029 va #028 dagi raqamlarni takrorlaydi; faqat eslash.",[29,28,45],"Takror; o‘rniga 2017-yildagi burilish sababini tahlil qiluvchi savol yozildi.")
a(88,5,2,"qo‘llash",["E13-38","E13-39"],[9,10,12],HIS,[19,39],"Arifmetik masala (63 − 32); o‘rniga 2006-yilgi integratsiya vazifasi va keyingi voqealar bog‘liqligi savoli yozildi.")
a(89,5,1,"qo‘llash",["E13-40"],[9,12],HIS,[20],"Arifmetik masala (36 000 : 400); o‘rniga 2016-yilgi uchrashuv natijalarini aniqlash savoli yozildi.")
a(90,5,2,"qo‘llash",["E13-40"],[9,10,12],HIS,[40,79],"Arifmetik masala; o‘rniga yarmarkalar davri doirasidagi voqealarni aniqlash (xronologik) savoli yozildi.")
a(93,5,2,"eslash",["E13-08"],[6,7],"#025 va #007 dagi qo‘lyozmalar fondi faktini takrorlaydi; faqat eslash.",[25,7],"Takror; o‘rniga voqealar tartibini juftliklarda baholash savoli yozildi.")
a(94,5,1,"eslash",["E13-14"],[6],"Ro‘yxatni eslash — MS+ talab qiladigan tahlil yo‘q.",[46],"Daraja mos emas; o‘rniga bir bosqichli tizim davri va akademiklar saylovini parallel solishtirish savoli yozildi.")
a(96,5,3,"tahlil",["E13-10"],[6,7],"#044 bilan bir xil «qaysi vazifa yuklatilmagan» konstruksiyasi.",[44,26],"Takror; o‘rniga integratsiya boshlanishi haqidagi fikrni rad etish savoli yozildi.")
a(98,5,2,"tushunish",["E13-07"],[6,7],"#006 va #080 dagi Ma’mun akademiyasi maqomini takrorlaydi.",[6,80],"Takror; o‘rniga «1992–2005-yillarda yangi tuzilma bo‘lmagan» degan fikrni rad etish savoli yozildi.")
a(99,5,1,"eslash",["E13-18"],[6,7],"#013 dagi «Tabiiy birikmalar» faktini takrorlaydi; faqat eslash.",[13],"Takror; o‘rniga «qayta tiklangan» tuzilmalar bo‘yicha ziddiyatni topish savoli yozildi.")
a(100,5,1,"eslash",["E13-28"],[6,7],"#017 dagi ikki bosqichli tizim darajalarini takrorlaydi.",[17],"Takror; o‘rniga Mustaqillik yillarida tarixiy-madaniy merosga oid faktlardan umumiy xulosa savoli yozildi.")

N=[]
def n(no,daraja,tur,ms,savol,AA,B,C,DD,kalit,izoh,di,be,kog,rasm=None):
    N.append(dict(no=no,daraja=daraja,tur=tur,ms_turi=ms,savol=savol,A=AA,B=B,C=C,D=DD,kalit=kalit,izoh=izoh,distraktor_izoh=di,be_idlar=be,kognitiv=kog,rasm=rasm))
# ---------- 3-DARAJA (yangi) ----------
n(21,3,"Taqqoslash",None,"Toshkentdagi innovatsion yarmarkalarga oid ikki ko‘rsatkich qaysi davrga tegishli ekani qaysi javobda to‘g‘ri ko‘rsatilgan?",
  "4000 dan ortiq ishlanma — 2008–2015-yillar; 3000 dan ziyod shartnoma — 2008-yildan buyon",
  "4000 dan ortiq ishlanma — 2008-yildan buyon; 3000 dan ziyod shartnoma — 2008–2015-yillar",
  "4000 dan ortiq ishlanma ham, 3000 dan ziyod shartnoma ham — faqat 2008–2015-yillar",
  "4000 dan ortiq ishlanma ham, 3000 dan ziyod shartnoma ham — 2015-yildan buyon","A",
  "Darslikka ko‘ra, 4000 dan ortiq ishlanma 2008–2015-yillarda o‘tkazilgan I–VIII yarmarkalar doirasida taqdim etilgan, 113 mlrd. so‘mdan ortiq qiymatdagi 3000 dan ziyod shartnoma esa «2008-yildan buyon» tuzilgan.",
  "Davrlar o‘rni almashtirilgan javob va ikkala ko‘rsatkichni bitta davrga bog‘lagan javoblar darslikdagi ikki xil vaqt chegarasini e’tiborsiz qoldiradi; 2015-yil — yarmarkalar davrining oxiri, boshlanishi emas.",
  ["E13-12","E13-13","E13-11"],"tahlil")
n(24,3,"Xronologiya",None,"Ilm-fan sohasidagi o‘zgarishlarni xronologik tartibda joylashtiring: 1) FA institutlari OTMlarga o‘tkazila boshlandi; 2) OAK va innovatsiya tijorat markazi tuzildi; 3) Innovatsion rivojlanish vazirligi tuzildi; 4) Toshkentda innovatsion yarmarkalar o‘tkazila boshlandi.",
  "2, 4, 1, 3","2, 1, 4, 3","4, 2, 1, 3","2, 4, 3, 1","A",
  "OAK va tijorat markazi — 1992-yil; innovatsion yarmarkalar — 2008-yildan; FA institutlarining OTMlarga o‘tkazilishi — 2012-yildan; Innovatsion rivojlanish vazirligi — 2017-yil. Bu tartib ilm-fan rivojining asosiy bosqichlarini ham aks ettiradi.",
  "Noto‘g‘ri tartiblarda yarmarkalar (2008) institutlarni o‘tkazishdan (2012) keyin yoki 1992-yildan oldin, vazirlik (2017) esa 2012-yildan oldin qo‘yilgan.",
  ["E13-48","E13-02","E13-11","E13-24","E13-36"],"qo‘llash")
n(41,3,"Qo‘llash",None,"«Innovatsiya» atamasining izohiga tayanib aniqlang: quyidagilardan qaysi biri ilmiy yangiliklarni amaliyotga joriy etishga bevosita misol bo‘ladi?",
  "Yarmarkalarda taqdim etilgan ishlanmalar asosida shartnomalar tuzilishi","Xorazm Ma’mun akademiyasining qayta tiklanishi",
  "Qo‘lyozmalar fondining YuNESKO ro‘yxatiga kiritilishi","«O‘zbekistonda arxeologik tadqiqotlar» to‘plamining chiqishi","A",
  "Innovatsiya — ilg‘or texnologiya, boshqaruv va boshqa sohalardagi yangiliklar hamda ularning qo‘llanishi. 2008-yildan Toshkentdagi yarmarkalarda ishlanmalar taqdim etilib, ular asosida 3000 dan ziyod shartnoma tuzilgan — bu yangilikni amaliyotga olib chiqishdir.",
  "Akademiyani tiklash, qo‘lyozmalar fondining xalqaro e’tirofi va arxeologik to‘plam — ilmiy tuzilma, meros va nashrga oid voqealar; ularda yangilikni amaliyotda qo‘llash yo‘q.",
  ["E13-42","E13-11","E13-13"],"qo‘llash")
n(43,3,"Qo‘llash",None,"2017-yilda tuzilgan Innovatsion rivojlanish vazirligining darslikda belgilangan vazifalariga ko‘ra, quyidagi ishlardan qaysi biri uning faoliyat doirasiga kiradi?",
  "Qishloq xo‘jaligiga ilg‘or texnologiyalarni joriy etishni muvofiqlashtirish","Fanlar akademiyasining yangi haqiqiy a’zolarini tasdiqlash",
  "Dissertatsiya himoyasining bosqichlar tizimini belgilash","Ilmiy kadrlar tayyorlanishini tashkil etib, ularni attestatsiyalash","A",
  "Vazirlikka davlat va jamiyat qurilishi, iqtisodiyot tarmoqlari, qishloq xo‘jaligi, ijtimoiy rivojlanish, atrof-muhitni muhofaza qilish tizimiga innovatsiyalar va ilg‘or texnologiyalarni joriy etishda tashabbus qilish, muvofiqlashtirish va rag‘batlantirish vazifalari yuklangan.",
  "Akademiklarni Prezident farmoni tasdiqlagan; dissertatsiya himoyasi tizimi 2012-yilgi farmon va 2017-yildagi o‘zgarish bilan belgilangan; ilmiy kadrlar tayyorlashni tashkil etish — OAK vazifasi.",
  ["E13-37","E13-36"],"qo‘llash")
n(45,3,"Sabab-oqibat",None,"Bir bosqichli va ikki bosqichli ilmiy darajalar tizimlari beradigan darajalarni hisobga olsak, darslikda tilga olingan 9 mingdan ortiq fan nomzodi haqida qaysi xulosa to‘g‘ri?",
  "Ular bu darajani 2013-yilgacha amal qilgan tizimda olgan","Ular bu darajani 2013–2017-yillardagi bir bosqichli tizimda olgan",
  "Ular bu darajani 2017-yildan joriy etilgan ikki bosqichli tizimda olgan","Ular bu darajani 2017-yil 29-dekabrdagi farmon asosida olgan","A",
  "2013-yil 1-yanvardan joriy etilgan bir bosqichli tizim fan doktori ilmiy darajasini bergan, 2017-yil fevralidan esa falsafa doktori va fan doktori darajalari beriladi. Demak, «fan nomzodi» darajasi bu ikki tizimda berilmagan — uni egallaganlar 2013-yilgacha amal qilgan tizimda olgan.",
  "Bir bosqichli tizim fan doktori darajasini, ikki bosqichli tizim falsafa doktori va fan doktori darajalarini beradi; 29-dekabrdagi farmon esa FA haqiqiy a’zolarini tasdiqlagan, ilmiy daraja bermagan.",
  ["E13-40","E13-26","E13-28"],"tahlil")
# ---------- 4-DARAJA (yangi) ----------
J1={"tur":"jadval","ustunlar":["Yil","O‘zgarish"],"qatorlar":[["2011","FA Fizika-texnika institutida ilmiy-o‘quv markazi ochildi"],["2012","FAning 5 ta instituti va 4 ta mintaqaviy ilmiy markazi OTMlarga o‘tkazildi"],["2014","FAning 2 ta instituti va 1 ta bo‘linmasi OTMlar qoshidagi ilmiy-tadqiqot markazlariga aylantirildi"],["2017","9 ta ilmiy-tadqiqot muassasasi FA tarkibiga qaytarildi"]]}
n(46,4,"Grafik/jadval",None,"Jadvalda berilgan ma’lumotlar asosida qaysi xulosa to‘g‘ri?",
  "2012–2014-yillarda FA tuzilmalari OTMlarga berilgan, 2017-yilda esa FA tarkibi qayta kengaytirilgan",
  "2011–2017-yillarda FA tarkibi to‘xtovsiz kengaytirib borilgan, OTMlarga hech narsa berilmagan",
  "2014-yilda FA tarkibiga muassasalar qaytarilib, 2017-yilda u yana qisqartirilgan",
  "Integratsiya FA tizimida emas, faqat 2017-yildan OTMlar ichida boshlangan","A",
  "Jadvalga ko‘ra 2012- va 2014-yillarda FA institutlari va bo‘linmalari oliy ta’lim muassasalariga yoki ular qoshiga o‘tkazilgan, ya’ni FA tarkibi qisqargan. 2017-yilda esa yo‘nalish o‘zgarib, 9 ta muassasa FAga qaytarilgan.",
  "To‘xtovsiz kengayish 2012–2014-yillardagi o‘tkazishlarga zid; 2014-yilda qaytarish emas, o‘tkazish bo‘lgan; integratsiya 2011-yilda FA tizimidagi ilmiy-o‘quv markazidan boshlangan.",
  ["E13-45","E13-24","E13-25","E13-33","E13-22"],"tahlil",J1)
n(47,4,"Sabab-oqibat",None,"Fikrni o‘qing: «1992-yil iyuldagi farmon asosida Oliy attestatsiya komissiyasi tuzildi, olimlar xorijga tajriba orttirishga yuborila boshlandi va FA tarkibida innovatsiya tijorat markazi tashkil etildi.» Fikrdagi xato qaysi?",
  "OAK iyuldagi emas, 1992-yil martdagi farmon bilan tuzilgan","Olimlar xorijga 2006-yilgi qarordan keyin yuborila boshlangan",
  "Tijorat markazi FA tarkibida emas, Vazirlar Mahkamasi huzurida tuzilgan","Tijorat markazi 1992-yilda emas, 2008-yilda tuzilgan","A",
  "Darslikka ko‘ra, OAK 1992-yil martdagi farmon bilan tuzilgan. Iyuldagi «Ilm-fanni davlat yo‘li bilan qo‘llab-quvvatlash va innovatsiya faoliyatini rivojlantirish to‘g‘risida»gi farmon asosida esa olimlarni xorijga yuborish yo‘lga qo‘yilgan va FA tarkibida tijorat markazi tuzilgan.",
  "Fikrning olimlarni xorijga yuborish va tijorat markazi haqidagi qismlari to‘g‘ri; Vazirlar Mahkamasi huzurida 2006-yilda qo‘mita tuzilgan, 2008-yil — yarmarkalar boshlangan yil.",
  ["E13-02","E13-04","E13-05","E13-06"],"tahlil")
n(48,4,"Xronologiya",None,"Voqealarni xronologik tartibda joylashtiring: 1) Immunologiya institutida «Biotibbiyot» markazi ish boshladi; 2) Innovatsion rivojlanish vazirligi tuzildi; 3) «O‘zbekiston Arxeologiyasi» jurnali chiqa boshladi; 4) Fan va texnologiyalarni rivojlantirishni muvofiqlashtirish qo‘mitasi tuzildi.",
  "4, 3, 1, 2","3, 4, 1, 2","4, 1, 3, 2","4, 3, 2, 1","A",
  "Qo‘mita — 2006-yil avgust; «O‘zbekiston Arxeologiyasi» jurnali — 2010-yildan; «Biotibbiyot» markazi — 2012-yil; Innovatsion rivojlanish vazirligi — 2017-yil. Savol boshqaruv, arxeologiya va integratsiyaga oid voqealarni yagona xronologiyaga joylashtirishni talab qiladi.",
  "Noto‘g‘ri tartiblarda jurnal (2010) qo‘mitadan (2006) oldin, markaz (2012) jurnaldan oldin yoki vazirlik (2017) markazdan oldin qo‘yilgan.",
  ["E13-09","E13-16","E13-23","E13-36"],"tahlil")
n(52,4,"Xronologiya",None,"Qaysi juftlikdagi ikkala voqea bir yilda sodir bo‘lgan?",
  "«Biotibbiyot» markazining ochilishi — attestatsiya tizimiga oid farmon","Ma’mun akademiyasining tiklanishi — qo‘lyozmalar fondining YuNESKOga kiritilishi",
  "Birinchi innovatsion yarmarka — «O‘zbekiston Arxeologiyasi» jurnalining chiqishi","OAKning tuzilishi — Xorazm Ma’mun akademiyasining qayta tiklanishi","A",
  "Immunologiya institutida «Biotibbiyot» markazi 2012-yilda ish boshlagan; «Oliy malakali ilmiy va ilmiy-pedagog kadrlar tayyorlash va ularni attestatsiyadan o‘tkazish tizimini yanada takomillashtirish to‘g‘risida»gi farmon ham 2012-yilda qabul qilingan.",
  "Ma’mun akademiyasi — 1997, YuNESKO ro‘yxati — 2000; birinchi yarmarka — 2008, jurnal — 2010; OAK — 1992, Ma’mun akademiyasi — 1997.",
  ["E13-23","E13-26","E13-07","E13-08","E13-11","E13-16","E13-02"],"tahlil")
n(53,4,"Qo‘llash",None,"Darslikka ko‘ra, fan doktori darajasini olish uchun dissertatsiyani bir bosqichli tizimda himoya qilish qaysi davrda mumkin bo‘lgan?",
  "2013-yil yanvaridan 2017-yil fevraligacha","2012-yildan 2013-yil 1-yanvarigacha","2017-yil fevralidan boshlab hozirgacha","1992-yil martidan 2012-yilgacha","A",
  "Bir bosqichli tizim 2012-yilgi farmonga muvofiq 2013-yil 1-yanvardan joriy etilgan va 2017-yil fevralida ikki bosqichli tizimga o‘tilgan. Demak, u shu ikki sana oralig‘ida amal qilgan.",
  "2012-yil — farmon qabul qilingan yil, tizim esa 2013-yildan ishlagan; 2017-yil fevralidan ikki bosqichli tizim amal qiladi; bir bosqichli tizim 2013-yilda joriy etilgani uchun 1992–2012-yillarda u bo‘lmagan.",
  ["E13-26","E13-28"],"qo‘llash")
n(54,4,"Taqqoslash",None,"Raqamlarni ular ifodalagan ma’lumot bilan moslang: 1) 8,2; 2) 10; 3) 22; 4) 400. a) «Tabiiy birikmalar» ma’lumotnomasining jildlari; b) FA ilmiy mahsulot eksporti necha marta oshgani; c) akademiklar saylovidagi tanaffus (yil); d) ro‘yxatga olingan ilmiy muassasalar.",
  "1-b, 2-a, 3-c, 4-d","1-a, 2-b, 3-c, 4-d","1-b, 2-a, 3-d, 4-c","1-b, 2-c, 3-a, 4-d","A",
  "Darslikka ko‘ra, FAning ilmiy mahsulot eksporti 8,2 martaga ko‘paygan; «Tabiiy birikmalar» — 10 jildlik ma’lumotnoma; 32 nafar akademik 22 yillik tanaffusdan so‘ng tasdiqlangan; ilmiy tadqiqot bilan shug‘ullanuvchi 400 ta muassasa ro‘yxatga olingan.",
  "Boshqa mosliklarda 8,2 va 10, 22 va 400 yoki 10 va 22 raqamlarining ma’nosi almashtirilgan; masalan, 22 — jildlar soni emas, yillar soni.",
  ["E13-20","E13-18","E13-39","E13-40"],"tahlil")
n(61,4,"Taqqoslash",None,"Hujjatlarni natijasi bilan moslang: 1) 2006-yil avgust qarori; 2) 2012-yilgi farmon; 3) 2017-yil 17-fevral qarori; 4) 2017-yil 29-dekabr farmoni. a) bir bosqichli tizim joriy etildi; b) 9 ta muassasa FAga qaytarildi; c) VM huzurida qo‘mita tuzildi; d) 32 nafar akademik tasdiqlandi.",
  "1-c, 2-a, 3-b, 4-d","1-a, 2-c, 3-b, 4-d","1-c, 2-a, 3-d, 4-b","1-c, 2-b, 3-a, 4-d","A",
  "2006-yil avgustdagi qaror bilan Vazirlar Mahkamasi huzurida Fan va texnologiyalarni rivojlantirishni muvofiqlashtirish qo‘mitasi tuzilgan; 2012-yilgi farmonga muvofiq 2013-yildan bir bosqichli tizim joriy etilgan; 2017-yil 17-fevraldagi qaror 9 ta muassasani FAga qaytargan; 29-dekabrdagi farmon 32 nafar akademikni tasdiqlagan.",
  "Qolgan mosliklarda 2006- va 2012-yil hujjatlari, 17-fevral qarori va 29-dekabr farmoni natijalari o‘zaro almashtirilgan.",
  ["E13-09","E13-26","E13-33","E13-39"],"tahlil")
n(62,4,"Sabab-oqibat",None,"Fikrni o‘qing: «2006-yilda Fanlar akademiyasi tarkibida Fan va texnologiyalarni rivojlantirishni muvofiqlashtirish qo‘mitasi tuzildi va unga ilmiy natijalarni tashqi bozorga olib chiqish vazifasi yuklandi.» Fikrdagi xatolar qaysi javobda to‘g‘ri ko‘rsatilgan?",
  "Qo‘mita VM huzurida tuzilgan; bozorga chiqarish — 1992-yilgi tijorat markazi vazifasi",
  "Qo‘mita 2017-yilda tuzilgan; bozorga chiqarish — Innovatsion rivojlanish vazirligi vazifasi",
  "Qo‘mita OAK qoshida tuzilgan; bozorga chiqarish — innovatsion yarmarkalar vazifasi",
  "Qo‘mita 1992-yilda tuzilgan; bozorga chiqarish — Oliy attestatsiya komissiyasi vazifasi","A",
  "Qo‘mita 2006-yil avgustdagi qaror bilan FA tarkibida emas, Vazirlar Mahkamasi huzurida tuzilgan; unga ustuvor yo‘nalishlarni ishlab chiqish, integratsiya va xalqaro hamkorlikka ko‘maklashish yuklangan. Ilmiy natijalarni ichki va tashqi bozorga chiqarish — 1992-yilda FA tarkibida tuzilgan tijorat markazining vazifasi.",
  "Qo‘mita 2006-yilda tuzilgan (1992 yoki 2017-yilda emas) va OAK qoshida bo‘lmagan; vazirlik va OAKga ilmiy natijalarni bozorga chiqarish vazifasi yuklanmagan.",
  ["E13-09","E13-10","E13-06"],"tahlil")
J2={"tur":"jadval","ustunlar":["Qator","O‘zgarish","Soni"],"qatorlar":[[1,"2012-yildan OTMlarga o‘tkazilgan FA ilmiy-tadqiqot institutlari","5"],[2,"2014-yilda OTMlar qoshidagi markazlarga aylantirilgan institutlar","2"],[3,"2017-yilda FA tarkibiga qaytarilgan ilmiy-tadqiqot muassasalari","4"],[4,"2017-yilda tuzilgan FAning fan yo‘nalishlari bo‘yicha bo‘limlari","3"]]}
n(63,4,"Grafik/jadval",None,"Jadvalda FA tuzilmasidagi o‘zgarishlar va ularga oid sonlar berilgan. Qaysi qatordagi son darslikka zid?",
  "3-qator","1-qator","2-qator","4-qator","A",
  "2017-yil 17-fevraldagi qaror bilan FA tarkibiga 9 ta ilmiy-tadqiqot muassasasi qaytarilgan. 4 — 2012-yilda OTMlarga o‘tkazilgan mintaqaviy ilmiy markazlar soni; jadvalda bu raqamlar chalkashtirilgan.",
  "5 ta institut (2012-yildan), 2 ta institut (2014) va FAning 3 ta fan yo‘nalishi bo‘limi (2017) darslikka mos.",
  ["E13-33","E13-24","E13-25","E13-34"],"tahlil",J2)
n(64,4,"Qo‘llash",None,"2015-yilda ishlagan olim uchun qaysi imkoniyatlar mavjud edi? a) Toshkentdagi innovatsion yarmarkada ishlanma taqdim etish; b) dissertatsiyani bir bosqichli tizimda himoya qilish; c) Innovatsion rivojlanish vazirligi bilan hamkorlik qilish; d) FAning Navoiy bo‘limida ishlash.",
  "a, b","a, c","b, d","a, b, c","A",
  "2008–2015-yillarda I–VIII yarmarkalar o‘tkazilgan, bir bosqichli tizim 2013-yil yanvaridan 2017-yil fevraligacha amal qilgan — ikkalasi 2015-yilga to‘g‘ri keladi. Innovatsion rivojlanish vazirligi va FAning Navoiy bo‘limi esa 2017-yilda tuzilgan, 2015-yilda ular hali mavjud emas edi.",
  "Vazirlik (c) yoki Navoiy bo‘limi (d) kiritilgan javoblar anaxronizmga yo‘l qo‘yadi: ikkalasi 2017-yilda tuzilgan.",
  ["E13-11","E13-26","E13-36","E13-34"],"tahlil")
n(65,4,"Sabab-oqibat",None,"Qaysi juftlikda dalil va undan chiqarilgan xulosa darslik mazmuniga mos?",
  "Qadimiy shaharlar yoshining aniqlanishi — arxeologiya fanidagi siljish","FA eksportining 8,2 marta oshishi — FA tuzilmalari qisqargani",
  "Akademiklar sonining 63 taga tushishi — xalqaro standartlarga o‘tilgani","Yarmarkalarda 3000 dan ziyod shartnoma — ilmiy darajalar o‘zgargani","A",
  "Darslikda «Arxeologiya fani sohasida ham ma’lum siljishlar bo‘ldi» deyilib, dalil sifatida yillik to‘plam, ilmiy jurnal hamda qadimiy shaharlar yoshining aniqlanib, yubileylari nishonlangani keltirilgan.",
  "Eksport o‘sishi mustaqillikning dastlabki yillariga oid, FA tuzilmalarini qisqartirish esa 2014-yilda bo‘lgan; akademiklar kamayishi saylovlar to‘xtagani bilan bog‘liq; shartnomalar ishlanmalarning amaliyotga chiqishini ko‘rsatadi, ilmiy darajalarni emas.",
  ["E13-17","E13-20","E13-38","E13-13"],"tahlil")
n(66,4,"Xronologiya",None,"Qaysi voqea Xorazm Ma’mun akademiyasi qayta tiklanganidan keyin, lekin Fan va texnologiyalarni rivojlantirishni muvofiqlashtirish qo‘mitasi tuzilishidan oldin sodir bo‘lgan?",
  "«O‘zbekistonda arxeologik tadqiqotlar» to‘plami chiqa boshladi","Toshkentda innovatsion yarmarkalar o‘tkazila boshlandi",
  "«O‘zbekiston Arxeologiyasi» ilmiy jurnali chiqa boshladi","Olimlar xorijga tajriba orttirishga yuborila boshlandi","A",
  "Ma’mun akademiyasi 1997-yilda tiklangan, qo‘mita 2006-yilda tuzilgan. Variantlardan shu oraliqqa faqat 2002-yildan chiqa boshlagan «O‘zbekistonda arxeologik tadqiqotlar» yillik to‘plami to‘g‘ri keladi.",
  "Yarmarkalar (2008) va jurnal (2010) qo‘mitadan keyin, olimlarni xorijga yuborish (1992-yil iyul farmoni) esa Ma’mun akademiyasidan oldin boshlangan.",
  ["E13-15","E13-07","E13-09","E13-11","E13-16","E13-05"],"tahlil")
n(68,4,"Sabab-oqibat",None,"O‘quvchi xulosasi: «FA ilmiy mahsulot eksportining 8,2 martaga oshishiga 10 jildlik «Tabiiy birikmalar» ma’lumotnomasining Londonda chop etilishi sabab bo‘lgan.» Xulosadagi mantiqiy xato nimada?",
  "Darslik bu faktlarni sabab-oqibat sifatida bog‘lamaydi: eksport o‘sishi dastlabki yillarga oid",
  "Ma’lumotnoma Londonda emas, Moskvada rus tilida chop etilgan","Eksport 8,2 marta emas, ikki martadan ko‘proq oshgan",
  "Ma’lumotnomani FA emas, Oliy attestatsiya komissiyasi tayyorlagan","A",
  "Darslikda eksportning 8,2 martaga oshishi «mustaqillikning dastlabki yillari» ko‘rsatkichi, ma’lumotnoma esa xalqaro hamkorlik dalili sifatida alohida keltirilgan; ular o‘rtasida sabab-oqibat aloqasi ko‘rsatilmagan. Faktlarning o‘zi to‘g‘ri, xato — asossiz sababiy bog‘lashda.",
  "Ma’lumotnoma haqiqatan Londonda ingliz tilida chop etilgan va uni FA O‘simlik moddalari kimyosi instituti tayyorlagan; «ikki martadan ko‘proq» — akademiklar sonining qisqarishiga oid ibora.",
  ["E13-20","E13-18","E13-19"],"tahlil")
n(70,4,"Taqqoslash",None,"Fanlar akademiyasi tarkibidagi ikki tuzilma — Xorazm Ma’mun akademiyasi va Navoiy bo‘limi haqida qaysi fikr to‘g‘ri?",
  "Ma’mun akademiyasi 1997-yilda qayta tiklangan, Navoiy bo‘limi 2017-yilgi qaror bilan tuzilgan",
  "Navoiy bo‘limi 1997-yilda, Ma’mun akademiyasi esa 2017-yilgi qaror bilan tuzilgan",
  "Ikkalasi ham 2017-yil 17-fevraldagi qaror bilan tashkil etilgan","Ikkalasi ham 1992-yil iyuldagi farmon asosida tuzilgan","A",
  "Xorazm Ma’mun akademiyasi 1997-yilda qayta tiklanib, FAning mintaqaviy bo‘linmasi bo‘lgan. Navoiy bo‘limi esa 2017-yil 17-fevraldagi qaror asosida FAning fan yo‘nalishlari bo‘yicha 3 ta bo‘limi bilan birga tashkil etilgan.",
  "Sanalari almashtirilgan javob va «ikkalasi ham 2017-yilda» degan javob Ma’mun akademiyasining 1997-yilda tiklanganini inkor qiladi; 1992-yil iyul farmoni asosida tijorat markazi tuzilgan.",
  ["E13-07","E13-34"],"tahlil")
# ---------- 5-DARAJA (yangi) ----------
n(71,5,"Manba tahlili","manba","Parcha: «…ga fan va texnologiyalarni rivojlantirishning ustuvor yo‘nalishlarini ishlab chiqish, akademik va oliy ta’lim muassasalari fani integratsiyalashuviga, ilmiy sohadagi xalqaro hamkorlikni rivojlantirishga ko‘maklashish kabi vazifalar belgilab qo‘yildi.» Parcha qaysi tuzilmaga oid?",
  "2006-yilgi qaror bilan Vazirlar Mahkamasi huzurida tuzilgan qo‘mitaga (darslikka ko‘ra hozir vazirlik)",
  "1992-yil iyuldagi farmon asosida FA tarkibida tuzilgan innovatsiya tijorat markaziga",
  "1992-yil martdagi farmon bilan tuzilgan Oliy attestatsiya komissiyasiga",
  "2017-yil 17-fevraldagi qaror bilan tuzilgan FAning fan yo‘nalishlari bo‘limlariga","A",
  "Parchada ustuvor yo‘nalishlarni ishlab chiqish, akademik va OTM fani integratsiyasiga hamda xalqaro hamkorlikka ko‘maklashish — ya’ni butun soha bo‘yicha muvofiqlashtirish vazifalari sanalgan. Darslikda bu vazifalar 2006-yil avgustdagi qaror bilan Vazirlar Mahkamasi huzurida tuzilgan Fan va texnologiyalarni rivojlantirishni muvofiqlashtirish qo‘mitasiga yuklangani aytiladi. Tijorat markazi ilmiy natijalarni bozorga chiqargan, OAK ilmiy kadrlar tayyorlashni tashkil etgan, FA bo‘limlari esa muvofiqlashtiruvchi organ emas. Demak, parcha 2006-yilgi qo‘mitaga tegishli.",
  "Tijorat markazi, OAK va FA bo‘limlarining vazifalari boshqa: bozorga chiqarish, kadrlar tayyorlash va fan yo‘nalishlari bo‘yicha tadqiqot.",
  ["E13-10","E13-09","E13-06","E13-03"],"tahlil")
n(72,5,"Manba tahlili","manba","Parchani o‘qing: «…fan taraqqiyotini hozirgi zamon sivilizatsiyasi talablari asosida tashkil etish, … ishlab chiqarishni fan asosida rivojlantirish zarurligini ko‘rsatib berdi.» Parcha tegishli hujjat bilan bir kunda qabul qilingan boshqa hujjat qanday tashkiliy natija bergan?",
  "9 ta ilmiy-tadqiqot muassasasi FA tarkibiga qaytarilgan","FAning 32 nafar yangi haqiqiy a’zosi tasdiqlangan",
  "Dissertatsiya himoyasining bir bosqichli tizimi joriy etilgan","Vazirlar Mahkamasi huzurida muvofiqlashtirish qo‘mitasi tuzilgan","A",
  "Parcha 2017-yil 17-fevraldagi «FA faoliyatini takomillashtirish va rag‘batlantirish chora-tadbirlari to‘g‘risida»gi farmondan olingan. Xuddi shu kuni FA faoliyati, ilmiy-tadqiqot ishlarini tashkil etish, boshqarish va moliyalashtirishga oid qaror qabul qilinib, uning asosida 9 ta ilmiy-tadqiqot muassasasi FA tarkibiga qaytarilgan. Akademiklar 2017-yil 29-dekabrda, bir bosqichli tizim 2013-yilda, qo‘mita 2006-yilda — boshqa sanalarda bo‘lgan. Demak, parchani to‘g‘ri aniqlab, uni o‘sha kungi qaror bilan bog‘lash javobga olib keladi.",
  "32 nafar akademik 29-dekabrdagi farmon bilan tasdiqlangan; bir bosqichli tizim 2012-yilgi farmon asosida 2013-yildan, qo‘mita 2006-yilgi qaror bilan tuzilgan.",
  ["E13-32","E13-33","E13-47"],"tahlil")
n(73,5,"Manba tahlili","manba","Parcha: «…fan, ilmiy tadqiqot, innovatsiya yutuqlarini rag‘batlantirish va ularni amaliyotga joriy etishning samarali mexanizmlarini yaratish … masalalari alohida ta’kidlangan.» Parcha qaysi hujjatga oid va bu g‘oya 2017-yilda qaysi tuzilma vazifalarida aks etdi?",
  "Harakatlar strategiyasi; Innovatsion rivojlanish vazirligi","Harakatlar strategiyasi; Oliy attestatsiya komissiyasi",
  "2006-yilgi qaror; Fan va texnologiyalar qo‘mitasi","1992-yil iyuldagi farmon; innovatsiya tijorat markazi","A",
  "Darslikda bu masalalar Harakatlar strategiyasida ta’kidlangani aytiladi. 2017-yilda tuzilgan Innovatsion rivojlanish vazirligiga innovatsiyalar va ilg‘or texnologiyalarni joriy etishda tashabbus qilish, muvofiqlashtirish va rag‘batlantirish vazifalari yuklangan — strategiyadagi g‘oya aynan shu vazifalarda aks etadi. OAK kadrlar tayyorlash bilan shug‘ullanadi, 2006-yilgi qaror va 1992-yilgi farmon esa strategiyadan ancha oldin qabul qilingan. Demak, to‘g‘ri juftlik — Harakatlar strategiyasi va Innovatsion rivojlanish vazirligi.",
  "OAK innovatsiyalarni joriy etish bilan shug‘ullanmaydi; 2006- va 1992-yilgi hujjatlar parchadagi 2016–2017-yillar davri hujjati bo‘la olmaydi.",
  ["E13-31","E13-37","E13-36"],"tahlil")
n(77,5,"Manba tahlili","manba","Parchani o‘qing: «Yuzaga kelgan yangi tarixiy shart-sharoit ilm-fan sohasini tub islohot qilishni taqozo etdi. Zero, dolzarb ilmiy-texnik muammolar hal qilinishi respublikaning rivojlanishini ta’minlar edi.» Darslikka ko‘ra, shu vazifani hal etish yo‘lidagi birinchi qadam qaysi?",
  "Ilmiy kadrlar tayyorlashni tashkil etuvchi OAKning tuzilishi","Toshkentda innovatsion yarmarkalarning o‘tkazila boshlanishi",
  "FA institutlarining oliy ta’lim muassasalariga o‘tkazilishi","Fan va texnologiyalar qo‘mitasining tashkil etilishi","A",
  "Parcha mustaqillikning dastlabki yillaridagi vaziyatni tavsiflaydi. Darslik undan keyin «Avvalo, … 1992-yil martdagi farmoni bilan … Oliy attestatsiya komissiyasi (OAK) tashkil etildi» deb yozadi — ya’ni birinchi qadam ilmiy kadrlar tayyorlash tizimini yaratish bo‘lgan. Qo‘mita (2006), yarmarkalar (2008) va FA institutlarini OTMlarga o‘tkazish (2012) keyingi bosqichlarga oid. Demak, javob — OAKning tuzilishi.",
  "Qo‘mita 2006-yilda, yarmarkalar 2008-yildan, institutlarni OTMlarga o‘tkazish 2012-yildan boshlangan — ular «dastlabki yillar» emas.",
  ["E13-01","E13-02","E13-03"],"tahlil")
n(78,5,"Manba tahlili","manba","Parcha: «2012-yildan esa oliy ta’lim tizimida ilmiy sektor rivojini ta’minlash maqsadida Fanlar akademiyasining 5 ta ilmiy tadqiqot instituti, 4 ta mintaqaviy ilmiy markazlari … oliy ta’lim muassasalariga o‘tkazildi.» Bu bosqich oldingi bosqichdan nimasi bilan farq qiladi?",
  "Avval markazlar FA tizimi ichida tuzilgan, endi FA tuzilmalari OTMlarga o‘tkazilgan",
  "Avval FA tuzilmalari OTMlarga o‘tkazilgan, endi markazlar FA ichida tuzilgan",
  "Avval muassasalar FAga qaytarilgan, endi ular OTMlarga o‘tkazilgan",
  "Avval integratsiya OTMlarda boshlangan, endi u faqat FA ichida davom etgan","A",
  "Darslikka ko‘ra, integratsiya 2012-yilga qadar FA tizimida ilmiy-o‘quv markazlari tashkil etish orqali (2011-yil Fizika-texnika, 2012-yil Immunologiya instituti) amalga oshirilgan. Parchadagi «2012-yildan esa» iborasi yangi bosqichni bildiradi: endi FA institutlari va mintaqaviy markazlari oliy ta’lim muassasalariga o‘tkazilgan. Muassasalarni FAga qaytarish esa keyinroq — 2017-yilda bo‘lgan. Demak, farq integratsiya yo‘nalishining FA ichidan OTMlar tomon siljiganida.",
  "Bosqichlar tartibi teskari berilgan javoblar darslikdagi ketma-ketlikka zid; FAga qaytarish 2012-yildan oldin emas, 2017-yilda bo‘lgan.",
  ["E13-21","E13-24","E13-44"],"tahlil")
n(79,5,"Sabab-oqibat","kop_faktli","Faktlar: FA ilmiy mahsulot eksporti 8,2 marta oshdi; «Tabiiy birikmalar» Londonda ingliz tilida chop etildi; olimlar xorijga tajriba orttirishga yuborildi; 2006-yilgi qo‘mitaga xalqaro hamkorlikka ko‘maklashish yuklandi. Ulardan qaysi umumiy xulosa kelib chiqadi?",
  "Mustaqillik yillarida O‘zbekiston ilm-fanining xalqaro aloqalari kengayib borgan","Ilm-fan islohotlari faqat FA tuzilmalarini qisqartirishga qaratilgan",
  "Xalqaro ilmiy hamkorlik faqat 2016–2017-yillardagi islohotlardan keyin boshlangan","Ilm-fan rivoji asosan arxeologiya va tarix sohalarida kuzatilgan","A",
  "To‘rt faktning har biri tashqi dunyo bilan aloqaga oid: ilmiy mahsulot eksporti, xorijda nashr, olimlarning xorijda tajriba orttirishi va xalqaro hamkorlik vazifasi. Bu faktlar 1992–2006-yillar va undan keyingi davrga tegishli, demak xalqaro aloqalar 2016-yildan oldin ham rivojlangan. Faktlar arxeologiya bilan cheklanmaydi va tuzilmalarni qisqartirishga aloqador emas. Shu sababli umumiy xulosa — ilm-fanning xalqaro aloqalari kengaygani.",
  "Tuzilmalarni qisqartirish (2014) bu faktlarga aloqador emas; xalqaro aloqalar 1992-yildan boshlangan; faktlar kimyo, iqtisod va boshqaruvga oid, arxeologiyaga emas.",
  ["E13-19","E13-20","E13-18","E13-05","E13-10"],"baholash")
n(80,5,"Sabab-oqibat","kop_faktli","FA haqiqiy a’zolari sonining 1995–2017-yillardagi o‘zgarishi haqida qaysi xulosa darslik ma’lumotlaridan mantiqan kelib chiqadi?",
  "2017-yil dekabridagi tasdiqlashdan keyin ham akademiklar soni 1995-yildagidan kam bo‘lgan",
  "2017-yil dekabrida tasdiqlanganlar 2017-yilgacha qolgan akademiklardan ko‘p bo‘lgan",
  "1995–2017-yillarda akademiklar soni ikki baravardan kamroq qisqargan",
  "2017-yil dekabridan keyin akademiklar soni 1995-yildagidan oshib ketgan","A",
  "Darslikka ko‘ra, 1995-yildagi oxirgi saylovdan keyin akademiklar soni ikki martadan ko‘proq qisqarib, 2017-yilga kelib 63 nafar qolgan — demak, 1995-yilda ular 126 nafardan ko‘p bo‘lgan. 2017-yil 29-dekabrda 32 nafar yangi a’zo tasdiqlangach, ularning soni eng ko‘pi bilan 95 nafarga yetgan, bu 1995-yildagi darajadan kam. Yangi a’zolar (32) qolganlardan (63) kam, qisqarish esa ikki baravardan ko‘p bo‘lgan.",
  "32 nafar yangi a’zo 63 nafardan kam; darslikda qisqarish «ikki martadan ko‘proq» deyilgan; 63 + 32 yig‘indisi 1995-yildagi sondan (126 dan ortiq) kam.",
  ["E13-38","E13-39"],"tahlil")
n(82,5,"Sabab-oqibat","kop_faktli","Faktlar: 1992-yilda FA tarkibida innovatsiya tijorat markazi tuzildi; 2006-yilda VM huzurida qo‘mita tashkil etildi; 2008-yildan innovatsion yarmarkalar o‘tkazilmoqda; 2017-yilda Innovatsion rivojlanish vazirligi tuzildi. Qaysi xulosa asosli?",
  "Innovatsiya butun mustaqillik davrida ustuvor bo‘lib, uni boshqaruvchi tuzilmalar darajasi oshib borgan",
  "Innovatsiya faoliyati faqat 2017-yildan, Innovatsion rivojlanish vazirligi tuzilgach boshlangan",
  "Innovatsiya faoliyatini dastlabki yillarda Oliy attestatsiya komissiyasi muvofiqlashtirgan",
  "Innovatsion yarmarkalar 1992-yilgi farmon asosida o‘sha yildan o‘tkazila boshlangan","A",
  "Tijorat markazi FA tarkibida (1992), qo‘mita Vazirlar Mahkamasi huzurida (2006), so‘ng alohida vazirlik (2017) tuzilgan — innovatsiya masalasi akademiya ichidagi markazdan hukumat darajasidagi vazirlikkacha ko‘tarilgan. 2008-yildan muntazam yarmarkalar o‘tkazilishi bu yo‘nalishning uzluksizligini ko‘rsatadi. Innovatsiya 2017-yilgacha ham rivojlangan, OAK kadrlar tayyorlash bilan shug‘ullangan, yarmarkalar esa 2008-yildan boshlangan. Demak, asosli xulosa — innovatsiya ustuvor yo‘nalish bo‘lib, uni boshqarish darajasi oshgan.",
  "1992-yilgi markaz va 2008-yilgi yarmarkalar 2017-yildan oldin bo‘lgan; OAK ilmiy kadrlar tayyorlash organi; yarmarkalar 1992-yildan emas, 2008-yildan o‘tkaziladi.",
  ["E13-06","E13-09","E13-11","E13-36","E13-48"],"baholash")
n(83,5,"Taqqoslash","kop_faktli","Olimlar yutuqqa erishgan sohalar ro‘yxatini (energiya va xomashyoni tejash, kimyo, bio- va nanotexnologiya, tibbiyot, farmakologiya va b.) 2011–2012-yillarda FA institutlarida ochilgan ikki ilmiy markaz nomi bilan solishtiring. Qaysi xulosa to‘g‘ri?",
  "Ikki markaz nomi ro‘yxatdagi energetika va tibbiyot (biotexnologiya) yo‘nalishlariga mos",
  "Ikkala markaz ham ro‘yxatda yo‘q arxeologiya va tarix yo‘nalishlarida ochilgan",
  "Ikkala markaz ham Immunologiya institutida, faqat tibbiyot yo‘nalishida ochilgan",
  "Markazlar ro‘yxatdagi seysmologiya va geofizika yo‘nalishlarida ochilgan","A",
  "2011-yilda Fizika-texnika institutida «Qayta tiklanadigan energiya manbalari» ilmiy-o‘quv markazi, 2012-yilda Immunologiya institutida «Biotibbiyot» ilmiy-ta’lim innovatsion markazi ochilgan. Bu nomlar darslikdagi olimlar yutuqqa erishgan energiya tejash, bio-texnologiya va tibbiyot yo‘nalishlariga mos keladi. Markazlar ikki xil institutda ochilgan va arxeologiya yoki seysmologiyaga aloqador emas. Demak, integratsiya markazlari ilmiy yutuqlar qayd etilgan sohalarda tuzilgan.",
  "Markazlar arxeologiya, tarix, seysmologiya yoki geofizikaga oid emas; ular bitta emas, ikki xil institutda (Fizika-texnika va Immunologiya) ochilgan.",
  ["E13-14","E13-22","E13-23","E13-43"],"tahlil")
n(85,5,"Sabab-oqibat","sabab_oqibat","Ilmiy darajalar tizimidagi o‘zgarishlar uchun qaysi sabab-oqibat zanjiri to‘g‘ri tuzilgan?",
  "2012-yilgi farmon → bir bosqichli tizim → xalqaro standartlarga nomuvofiqlik → ikki bosqichli tizim",
  "Xalqaro standartlarga nomuvofiqlik → 2012-yilgi farmon → ikki bosqichli tizim → bir bosqichli tizim",
  "Ilmiy salohiyatning tushishi → ikki bosqichli tizim → 2012-yilgi farmon → bir bosqichli tizim",
  "OAKning tugatilishi → 2012-yilgi farmon → bir bosqichli tizim → OAKning qayta tiklanishi","A",
  "2012-yilgi farmonga muvofiq 2013-yil 1-yanvardan bir bosqichli tizim joriy etilgan. Bu tizim xalqaro ilm-fan standartlariga to‘la mos kelmagani va ilmiy salohiyat tushib ketgani sababli 2017-yil fevralidan falsafa doktori va fan doktori darajalarini beruvchi ikki bosqichli tizimga o‘tilgan. Zanjirda hujjat tizimdan, aniqlangan kamchilik (sabab) esa yangi tizimdan (oqibat) oldin turishi kerak. OAKning tugatilishi darslikda tilga olinmagan.",
  "Ikki bosqichli tizim bir bosqichlidan oldin qo‘yilgan zanjirlar xronologiyaga zid; OAK tugatilgani va tiklangani haqida darslikda ma’lumot yo‘q.",
  ["E13-26","E13-27","E13-28"],"tahlil")
n(86,5,"Sabab-oqibat","sabab_oqibat","2012–2014-yillarda FA muassasalari OTMlarga o‘tkazilgan bo‘lsa, 2017-yilda 9 ta muassasa FA tarkibiga qaytarildi. Darslik mantiqiga ko‘ra, bu burilishning eng asosli izohi qaysi?",
  "FA faoliyatini takomillashtirish, fanni zamon talablari asosida tashkil etish vazifasi qo‘yilgan edi",
  "FA tuzilmalarini qisqartirish va integratsiyani kuchaytirish maqsadi ilgari surilgan edi",
  "Dissertatsiya himoyasining bir bosqichli tizimini joriy etish talab qilingan edi",
  "Xorazm Ma’mun akademiyasini qayta tiklash uchun muassasalar kerak bo‘lgan edi","A",
  "9 ta muassasa 2017-yil 17-fevraldagi qaror bilan FAga qaytarilgan; o‘sha kuni qabul qilingan farmon FA faoliyatini takomillashtirish, fan taraqqiyotini zamonaviy sivilizatsiya talablari asosida tashkil etish va ishlab chiqarishni fan asosida rivojlantirish zarurligini ko‘rsatgan. FA tuzilmalarini qisqartirish esa 2014-yildagi teskari jarayonning maqsadi bo‘lgan. Bir bosqichli tizim 2013-yilga, Ma’mun akademiyasining tiklanishi 1997-yilga oid. Demak, burilish 2017-yilgi FAni mustahkamlash siyosati bilan izohlanadi.",
  "Qisqartirish maqsadi 2014-yilga tegishli va qaytarishga zid; bir bosqichli tizim 2013-yilda, Ma’mun akademiyasi 1997-yilda — boshqa davrda.",
  ["E13-33","E13-32","E13-45","E13-25"],"tahlil")
n(88,5,"Sabab-oqibat","sabab_oqibat","2006-yilgi qo‘mitaga akademik va OTM fani integratsiyasiga ko‘maklashish vazifasi yuklangan edi. Keyingi voqealar bilan bog‘lab, qaysi mulohaza sabab-oqibat jihatidan to‘g‘ri?",
  "Belgilangan integratsiya vazifasi 2011–2014-yillarda markazlar va o‘tkazishlar orqali amalga oshirildi",
  "Integratsiya vazifasi 2017-yilda 9 ta muassasani FAga qaytarish bilan boshlandi",
  "FA tuzilmalari OTMlarga o‘tkazilgani sababli 2006-yilda qo‘mita tuzildi",
  "Integratsiya vazifasi OAKga o‘tkazilgani uchun 2011-yilda markazlar ochildi","A",
  "Qo‘mitaga 2006-yilda integratsiya vazifasi yuklangan; darslikda fan va ta’lim integratsiyasi keyinroq — 2011–2012-yillarda FA tizimidagi ilmiy-o‘quv markazlari, 2012-yildan institutlarni OTMlarga o‘tkazish va 2014-yildagi o‘zgarishlar orqali amalga oshirilgani bayon qilinadi. Sabab oqibatdan oldin turishi kerak: 2012–2014-yillardagi o‘tkazishlar 2006-yilgi qo‘mitaning sababi bo‘la olmaydi. 2017-yildagi qaytarish integratsiyaning boshlanishi emas, OAKga vazifa o‘tkazilgani esa darslikda yo‘q.",
  "Keyingi voqeani oldingisining sababi qilib ko‘rsatgan mulohaza xronologiyaga zid; integratsiya 2011-yilda boshlangan, 2017-yilda emas; OAK integratsiya bilan bog‘lanmagan.",
  ["E13-10","E13-21","E13-24","E13-25"],"tahlil")
n(89,5,"Sabab-oqibat","sabab_oqibat","2016-yil 30-dekabrdagi uchrashuvda ilm-fanga e’tiborni kuchaytirish belgilandi. Qaysilari shu yo‘nalishning keyingi natijasi bo‘ldi? 1) FA haqidagi 2017-yil 17-fevral farmoni va qarori; 2) 32 nafar akademikning tasdiqlanishi; 3) Innovatsion rivojlanish vazirligi; 4) bir bosqichli tizim.",
  "1, 2, 3","1, 2, 4","2, 3, 4","1, 3, 4","A",
  "Uchrashuv 2016-yil oxirida bo‘lib, darslik 2016–2017-yillarni ilm-fandagi tub islohotlar davri deb ataydi. Uchrashuvdan keyin 2017-yil 17-fevralda FA haqida farmon va qaror, 2017-yilda Innovatsion rivojlanish vazirligi to‘g‘risidagi qaror, 29-dekabrda 32 nafar akademikni tasdiqlash farmoni qabul qilingan. Bir bosqichli tizim esa 2013-yilda — uchrashuvdan oldin joriy etilgan, shuning uchun u uchrashuvning natijasi bo‘la olmaydi.",
  "4-band (bir bosqichli tizim, 2013) kiritilgan javoblar noto‘g‘ri: oqibat sababdan oldin bo‘lishi mumkin emas.",
  ["E13-29","E13-30","E13-32","E13-39","E13-36","E13-26"],"baholash")
n(90,5,"Xronologiya","xronologik","2008–2015-yillarda Toshkentda I–VIII innovatsion yarmarkalar o‘tkazildi. Quyidagi voqealardan qaysi biri shu yarmarkalar davri doirasiga to‘g‘ri kelmaydi?",
  "9 ta ilmiy-tadqiqot muassasasining FA tarkibiga qaytarilishi","«O‘zbekiston Arxeologiyasi» jurnalining chiqa boshlashi",
  "Fizika-texnika institutida ilmiy-o‘quv markazining ochilishi","2 ta institutning OTMlar qoshidagi markazlarga aylantirilishi","A",
  "Yarmarkalar davri 2008–2015-yillarni qamraydi. «O‘zbekiston Arxeologiyasi» jurnali 2010-yildan, Fizika-texnika institutidagi markaz 2011-yilda, 2 ta institutning OTM qoshiga o‘tkazilishi 2014-yilda bo‘lgan — ularning hammasi shu oraliqda. 9 ta muassasa esa 2017-yil 17-fevraldagi qaror bilan FAga qaytarilgan, ya’ni davr tugaganidan keyin. Savol voqealarni bir xronologik oraliqqa nisbatan joylashtirishni talab qiladi.",
  "Jurnal (2010), Fizika-texnika markazi (2011) va 2014-yilgi o‘zgarish 2008–2015-yillar oralig‘iga kiradi.",
  ["E13-12","E13-16","E13-22","E13-25","E13-33"],"tahlil")
n(93,5,"Xronologiya","xronologik","Qaysi juftlikda birinchi voqea ikkinchisidan keyin sodir bo‘lgan?",
  "9 ta muassasaning FAga qaytarilishi — Prezidentning olimlar bilan ilk uchrashuvi",
  "OAKning tuzilishi — ilm-fanni qo‘llab-quvvatlash farmonining qabul qilinishi",
  "Qo‘lyozmalar fondining YuNESKO ro‘yxatiga kiritilishi — arxeologik to‘plamning chiqishi",
  "«Biotibbiyot» markazining ochilishi — 2 ta institutning OTM qoshiga o‘tkazilishi","A",
  "Prezidentning yetakchi olimlar bilan ilk uchrashuvi 2016-yil 30-dekabrda, 9 ta muassasani FAga qaytargan qaror esa 2017-yil 17-fevralda bo‘lgan — birinchi voqea keyin sodir bo‘lgan. Qolgan juftliklarda tartib to‘g‘ri: OAK (1992-yil mart) farmondan (iyul) oldin, YuNESKO ro‘yxati (2000) to‘plamdan (2002) oldin, «Biotibbiyot» markazi (2012) 2014-yildagi o‘zgarishdan oldin. Tuzoq — 2016-yil oxiridagi uchrashuvni 2017-yilga nisbat berish.",
  "Uchala juftlikda birinchi voqea ikkinchisidan oldin: 1992-yil mart — iyul, 2000 — 2002, 2012 — 2014.",
  ["E13-30","E13-33","E13-02","E13-04","E13-08","E13-15","E13-23","E13-25"],"tahlil")
n(94,5,"Xronologiya","xronologik","Dissertatsiya himoyasining bir bosqichli tizimi amal qilgan yillarda FA haqiqiy a’zoligi bilan bog‘liq holat qanday edi?",
  "Saylov o‘tkazilmagan: oxirgisi 1995-yilda bo‘lgan, yangi a’zolar 2017-yil oxirida tasdiqlangan",
  "Har yili haqiqiy a’zolikka yangi saylovlar o‘tkazilib, akademiklar soni barqaror saqlangan",
  "Bir bosqichli tizim bilan bir vaqtda 32 nafar yangi haqiqiy a’zo saylanib, tasdiqlangan",
  "Shu yillarda akademiklar soni ikki martadan ko‘proq oshib, 63 nafardan ortgan","A",
  "Bir bosqichli tizim 2013-yil 1-yanvardan 2017-yil fevraligacha amal qilgan. FA haqiqiy a’zoligiga oxirgi saylov 1995-yilda o‘tkazilgan, yangi a’zolar esa faqat 2017-yil 29-dekabrda — 22 yillik tanaffusdan so‘ng tasdiqlangan. Demak, bir bosqichli tizim davri to‘liq shu tanaffusga to‘g‘ri keladi; bu davrda akademiklar soni oshmagan, aksincha qisqarib borgan.",
  "1995-yildan 2017-yil dekabrigacha saylov bo‘lmagan; 32 nafar a’zo bir bosqichli tizim bekor qilingandan keyin tasdiqlangan; akademiklar soni oshmagan, ikki martadan ko‘proq qisqargan.",
  ["E13-26","E13-28","E13-38","E13-39"],"tahlil")
n(96,5,"Sabab-oqibat","ziddiyat","Fikr: «Fan va ta’lim integratsiyasi 2012-yilda FAning 5 ta instituti OTMlarga o‘tkazilishi bilan boshlangan, undan oldin bu yo‘nalishda hech qanday chora ko‘rilmagan.» Bu fikrni qaysi dalil rad etadi?",
  "2011-yilda Fizika-texnika institutida ilmiy-o‘quv markazi ish boshlagan","2014-yilda 2 ta institut OTMlar qoshidagi markazlarga aylantirilgan",
  "2017-yilda 9 ta ilmiy-tadqiqot muassasasi FA tarkibiga qaytarilgan","2013-yildan dissertatsiya himoyasining bir bosqichli tizimi joriy etilgan","A",
  "Darslikka ko‘ra, integratsiya 2012-yilga qadar FA tizimida ilmiy-o‘quv markazlari tashkil etish orqali amalga oshirilgan: 2011-yilda Fizika-texnika institutida «Qayta tiklanadigan energiya manbalari» markazi ish boshlagan. Bu dalil fikrdagi «undan oldin chora ko‘rilmagan» degan da’voni rad etadi. Qolgan dalillar 2012-yildan keyingi voqealar bo‘lgani uchun integratsiyaning boshlanishi haqidagi da’voni inkor eta olmaydi.",
  "2013, 2014 va 2017-yillardagi voqealar 2012-yildan keyin bo‘lgan, shuning uchun «2012-yilgacha chora ko‘rilmagan» degan da’voga qarshi dalil bo‘la olmaydi.",
  ["E13-21","E13-22","E13-24"],"baholash")
n(98,5,"Sabab-oqibat","ziddiyat","Fikr: «Mustaqillikning dastlabki yillarida ilm-fan e’tibordan chetda qoldi: 1992–2005-yillarda birorta yangi ilmiy tuzilma tashkil etilmadi.» Bu fikrni qaysi dalil eng aniq rad etadi?",
  "1992-yilda OAK va FA tarkibida innovatsiya tijorat markazi tuzilgan","2008-yildan Toshkentda innovatsion yarmarkalar o‘tkazilmoqda",
  "2017-yilda 9 ta muassasa FA tarkibiga qaytarilgan","2012-yildan FA institutlari OTMlarga o‘tkazila boshlagan","A",
  "Darslikka ko‘ra, 1992-yil martda OAK, iyul farmoni asosida esa FA tarkibida Respublika ilmiy ishlanmalarni innovatsiya tijorat markazi tuzilgan; 1997-yilda Xorazm Ma’mun akademiyasi ham qayta tiklangan. Bu faktlar fikrdagi da’voga bevosita zid. Qolgan dalillar 2005-yildan keyingi davrga oid, shuning uchun fikrni rad eta olmaydi. Demak, eng aniq raddiya — 1992-yilda tuzilgan tuzilmalar.",
  "2008, 2012 va 2017-yillardagi voqealar fikrda tilga olingan 1992–2005-yillar oralig‘idan tashqarida.",
  ["E13-02","E13-06","E13-01","E13-07"],"baholash")
n(99,5,"Sabab-oqibat","ziddiyat","Fikrlar: 1) Xorazm Ma’mun akademiyasi 1997-yilda ilk bor tuzilgan; 2) eng yangi tarix bo‘yicha Jamoatchilik kengashi 2017-yilda ilk bor tuzilgan; 3) qo‘lyozmalar fondi 2000-yilda YuNESKO ro‘yxatiga kiritilgan; 4) OAK 1992-yilda tuzilgan. Qaysi fikrlar darslikka zid?",
  "1 va 2","2 va 3","1 va 4","3 va 4","A",
  "Darslikka ko‘ra, Xorazm Ma’mun akademiyasi 1997-yilda «qayta tiklanib» FAning mintaqaviy bo‘linmasi bo‘lgan, Jamoatchilik kengashi faoliyati esa 2017-yilda «qayta yo‘lga qo‘yilgan» — ikkala tuzilma avval ham mavjud bo‘lgan. Demak, «ilk bor tuzilgan» degan 1- va 2-fikrlar darslikka zid. Qo‘lyozmalar fondi (2000) va OAK (1992) haqidagi fikrlar darslikka mos.",
  "3- va 4-fikrlar to‘g‘ri, shuning uchun ularni o‘z ichiga olgan javoblar noto‘g‘ri.",
  ["E13-07","E13-35","E13-08","E13-02"],"baholash")
n(100,5,"Sabab-oqibat","kop_faktli","Quyidagi faktlarni birlashtiruvchi umumiy yo‘nalishni aniqlang: Xorazm Ma’mun akademiyasining qayta tiklanishi; qo‘lyozmalar fondining YuNESKO ro‘yxatiga kiritilishi; qadimiy shaharlar yoshining aniqlanib, yubileylari nishonlanishi.",
  "Ilm-fan orqali milliy tarixiy-madaniy merosni tiklash va uni e’tirof ettirish","Ilmiy ishlanmalarni ichki va tashqi bozorga olib chiqish",
  "Fan va oliy ta’lim muassasalari integratsiyasini kuchaytirish","Ilmiy darajalar tizimini xalqaro standartlarga moslashtirish","A",
  "Ma’mun akademiyasining qayta tiklanishi qadimiy ilmiy an’anaga murojaatni, qo‘lyozmalar fondining 2000-yilda YuNESKO madaniy merosi ro‘yxatiga kiritilishi — xalqaro e’tirofni, arxeologik tadqiqotlar natijasida qadimiy shaharlar yubileylarining nishonlanishi — tarixiy merosni o‘rganishni bildiradi. Uchala faktda ham ilm-fan milliy tarixiy-madaniy merosni tiklash va targ‘ib qilishga xizmat qilgan. Bozor, integratsiya va ilmiy darajalar masalasi bu faktlarga aloqador emas.",
  "Bozorga chiqarish — tijorat markazi, integratsiya — 2011–2014-yillardagi markazlar, xalqaro standartlar — ilmiy darajalar islohoti bilan bog‘liq; keltirilgan faktlarda bular yo‘q.",
  ["E13-07","E13-08","E13-17"],"baholash")
