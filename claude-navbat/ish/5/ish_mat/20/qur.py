import json, collections
D = "/opt/claude-navbat/ish/5/ish_mat/20"
asl = {t["asl_id"][-3:]: t for t in json.load(open(f"{D}/asl.json", encoding="utf-8"))["testlar"]}
X = json.load(open(f"{D}/xarita.json", encoding="utf-8"))
EN = {e["id"]: e["nom"] for e in X["elementlar"]}
KOG = {1: "eslash", 2: "tushunish", 3: "qo‘llash", 4: "tahlil", 5: "baholash"}
OUT = []

def be(s):
    return ["E20-" + x for x in s.split()]

def K(n, daraja, tur, bes, bet, holat, dizoh, kog=None, izoh=None, ms=None, **o):
    """Asl savolni saqlash/tahrirlash/ko'chirish."""
    t = asl[n]
    q = {"daraja": daraja, "tur": tur, "ms_turi": ms, "savol": t["savol"], "A": t["A"], "B": t["B"], "C": t["C"],
         "D": t["D"], "kalit": t["kalit"], "izoh": izoh or t["izoh"], "distraktor_izoh": dizoh}
    q.update(o)
    b = be(bes)
    q.update({"bilim_elementi": f"{b[0]} — {EN[b[0]]}", "be_idlar": b, "kognitiv": kog or KOG[daraja],
              "manba_bet": bet, "audit_holati": holat, "asl_id": f"trd_11_020#{n}"})
    OUT.append(q)

def N(n, daraja, tur, savol, A, B, C, D_, kalit, izoh, dizoh, bes, bet, kog=None, ms=None, rasm=None):
    """Almashtirilgan asl savol o'rniga yangi savol."""
    b = be(bes)
    q = {"daraja": daraja, "tur": tur, "ms_turi": ms, "savol": savol, "A": A, "B": B, "C": C, "D": D_,
         "kalit": kalit, "izoh": izoh, "distraktor_izoh": dizoh, "bilim_elementi": f"{b[0]} — {EN[b[0]]}",
         "be_idlar": b, "kognitiv": kog or KOG[daraja], "manba_bet": bet, "audit_holati": "almashtirildi",
         "asl_id": f"trd_11_020#{n}"}
    if rasm:
        q["rasm"] = rasm
    OUT.append(q)

S, T, KO = "saqlandi", "tahrirlandi", "ko‘chirildi"

# ============================ 1-DARAJA ============================
K("001", 1, "Fakt", "01", "120", S, "1998-yil — iqtisodiy hamkorlik shartnomalari, 2004-yil — Strategik sheriklik, 2005-yil — Ittifoqchilik munosabatlari to‘g‘risidagi shartnomalar yili.")
K("002", 1, "Fakt", "02", "120", T, "Boshqa oraliqlar darslikda uchramaydi; 2004 va 2005-yillar Rossiya bilan boshqa shartnomalar imzolangan yillardir.",
  savol="Rossiya bilan 1998-yilda imzolangan shartnomalar qaysi yillar uchun mo‘ljallangan edi?")
K("003", 1, "Fakt", "03", "120", S, "2012-yilda Toshkent deklaratsiyasi qabul qilingan, 1992-yilda Do‘stlik asoslari, 2005-yilda Ittifoqchilik shartnomasi imzolangan.")
K("004", 1, "Fakt", "04", "120", S, "Toshkentda 2012-yilda strategik sheriklikni chuqurlashtirish deklaratsiyasi qabul qilingan; Samarqand va Sankt-Peterburg bu hujjat bilan bog‘lanmaydi.")
K("005", 1, "Fakt", "05", "120", T, "Do‘stlik asoslari shartnomasi 1992-yilda, Ittifoqchilik shartnomasi 2005-yilda Moskvada, Strategik sheriklik shartnomasi 2004-yilda imzolangan.",
  B="Davlatlararo munosabatlar, do‘stlik asoslari to‘g‘risidagi shartnoma",
  savol="Toshkentda 2012-yilda bo‘lib o‘tgan O‘zbekiston–Rossiya uchrashuvi qaysi hujjat qabul qilinishi bilan yakunlangan?")
K("006", 1, "Fakt", "06", "120", T, "Si Szinpin bilan 2017-yilda Sh. Mirziyoyev, B. Klinton bilan 1996-yilda I. Karimov, D. Tramp bilan 2017-yilda Sh. Mirziyoyev uchrashgan.",
  D="AQSh Prezidenti D.Tramp bilan",
  savol="I. Karimov 2013-yil aprelda Moskvada bo‘lib o‘tgan uchrashuvda kim bilan muzokara olib borgan?")
K("007", 1, "Fakt", "07", "120", S, "55 — 2017-yil Rossiya tashrifidagi hujjatlar, 105 — Xitoy tashrifidagi hujjatlar soni, 40 — «boshqa hujjatlar» soni.")
K("008", 1, "Fakt", "09", "120", S, "23 mlrd dollar — Xitoy bilan hujjatlar qiymati, 60 mlrd dollar — 2017-yilda barcha xorijiy shartnomalar qiymati, 35 — Xitoy ulushining foizi.")
N("009", 1, "Fakt", "Sh. Mirziyoyev 2017-yilda Rossiya Federatsiyasiga qaysi oyda tashrif buyurgan?",
  "Aprelda", "Mayda", "Sentabrda", "Iyunda", "A",
  "Darslikka ko‘ra, 2017-yil aprelda Sh. Mirziyoyev rasmiy tashrif bilan Rossiyada bo‘lgan va tashrif yakunida 55 ta hujjat imzolangan.",
  "Mayda Xitoyga davlat tashrifi va Ar-Riyod sammiti, sentabrda BMT 72-sessiyasi munosabati bilan AQSh safari bo‘lgan; iyun — 2012-yilda O‘zbekiston Prezidentining Xitoyga tashrifi oyi.",
  "08", "120")
K("010", 1, "Fakt", "12", "121", S, "1992-yil yanvarda diplomatik munosabatlar o‘rnatilgan, 1992-yil fevral — AQSh bilan diplomatik aloqalar sanasi.")
K("011", 1, "Fakt", "13", "121", S, "Fevralda AQSh bilan diplomatik aloqalar o‘rnatilgan, martda Toshkentda AQSh elchixonasi ochilgan, 1991-yil dekabrda Xitoy mustaqillikni tan olgan.")
K("012", 1, "Fakt", "16", "121", S, "Strategik hamkorlikni chuqurlashtirish deklaratsiyasi 2013-yilga, rivojlantirish dasturi 2014–2018-yillarga, Do‘stlik shartnomasi 2005-yilga tegishli.")
K("013", 1, "Fakt", "17", "121", S, "2012-yilda strategik sheriklik hujjati, 2010-yilda qo‘shma deklaratsiya qabul qilingan; 2004-yil — Rossiya bilan Strategik sheriklik shartnomasi yili.")
K("014", 1, "Fakt", "21", "121", S, "Boshqa oraliqlar darslikda uchramaydi; 2012, 2016 va 2017-yillar Xitoy bilan boshqa hujjatlar va tashriflar yillaridir.")
K("015", 1, "Fakt", "24", "121", S, "2012-yil iyunda Xitoyga I. Karimov tashrif buyurgan; 19-sentabr — Nyu-Yorkdagi uchrashuvlar, aprel — Rossiyaga tashrif sanasi.")
K("016", 1, "Fakt", "25", "121", S, "55 ta hujjat Rossiya bilan imzolangan; 35 — Xitoy ulushining foizi, 60 — 2017-yilgi barcha xorijiy shartnomalar qiymati (mlrd dollar).")
K("017", 1, "Fakt", "26", "121", S, "23 — Xitoy ulushining mlrd dollardagi miqdori; 55 va 16 Rossiya bilan imzolangan hujjatlar soni va qiymatiga tegishli.")
K("018", 1, "Fakt", "27", "122", S, "1992-yil martda Toshkentda AQSh elchixonasi ochilgan, 1996-yil iyunda I. Karimov B. Klinton bilan uchrashgan, 1991-yil dekabrda Xitoy mustaqillikni tan olgan.")
K("019", 1, "Fakt", "29", "122", S, "D. Tramp bilan 2017-yilda Sh. Mirziyoyev uchrashgan; J. Bush va R. Reygan bu mavzuda tilga olinmaydi.")
K("020", 1, "Fakt", "44", "123", S, "Guterrish — BMT Bosh kotibi, Zayd Raad al-Husayn — BMTning Inson huquqlari bo‘yicha Oliy komissari, Lagard — XVJ farmoyish beruvchi direktori.")

# ============================ 2-DARAJA ============================
K("021", 2, "Fakt", "04 03", "120", T, "Strategik sheriklikni chuqurlashtirish deklaratsiyasi 2012-yilda Toshkentda, Do‘stlik asoslari shartnomasi 1992-yilda, iqtisodiy hamkorlik shartnomalari 1998-yilda imzolangan.",
  savol="Rossiya bilan Strategik sheriklik to‘g‘risidagi shartnomadan bir yil o‘tib Moskvada qaysi hujjat imzolangan?",
  B="Strategik sheriklikni chuqurlashtirish to‘g‘risidagi deklaratsiya", C="Davlatlararo munosabatlar, do‘stlik asoslari to‘g‘risidagi shartnoma",
  D="1998–2007-yillar uchun iqtisodiy hamkorlik shartnomalari",
  izoh="Strategik sheriklik to‘g‘risidagi shartnoma 2004-yilda imzolangan, bir yil o‘tib — 2005-yilda Moskvada Ittifoqchilik munosabatlari to‘g‘risidagi shartnoma imzolangan.")
K("023", 2, "Tushuncha", "02", "120", T, "Harbiy-texnikaviy va migratsiya sohalari 2017-yilgi hujjatlarda uchraydi; ittifoqchilik munosabatlari 2005-yilgi shartnomaga tegishli.",
  A="Harbiy-texnikaviy hamkorlikni kengaytirishga", B="Ittifoqchilik munosabatlarini o‘rnatishga", D="Migratsiya masalalarini tartibga solishga",
  savol="O‘zbekiston va Rossiya 1998-yilda tuzgan shartnomalar nimaga qaratilgan edi?")
K("025", 2, "Fakt", "06", "120", S, "2004-yilgi shartnoma uchrashuv emas, hujjat; 2017-yil aprel tashrifi 55 ta hujjat bilan, 2012-yilgi Toshkent uchrashuvi deklaratsiya bilan yakunlangan.")
K("029", 2, "Fakt", "22", "121", S, "Qo‘shma deklaratsiyalar 2010, 2012 va 2013-yillarda, Do‘stlik shartnomasi 2005-yilda qabul qilingan; dastur 2014–2018-yillarga mo‘ljallangan.")
K("030", 2, "Fakt", "18", "121", T, "Do‘stlik shartnomasi 2005-yilda, strategik sheriklik o‘rnatish deklaratsiyasi 2012-yilda, strategik hamkorlikni chuqurlashtirish deklaratsiyasi 2013-yilda qabul qilingan.",
  C="Do‘stlik, hamkorlik va sheriklikni har tomonlama chuqurlashtirish haqidagi qo‘shma deklaratsiya",
  savol="Xitoy bilan 2010-yilda qabul qilingan hujjat qanday nomlangan?")
K("031", 2, "Fakt", "20", "121", T, "Rivojlantirish dasturi 2014–2018-yillarga mo‘ljallangan; strategik sheriklik o‘rnatish bayonoti va deklaratsiyasi 2012-yilga tegishli.",
  D="Strategik hamkorlikni yanada chuqurlashtirish haqidagi Qo‘shma deklaratsiya",
  savol="O‘zbekiston va Xitoy 2013-yilda qaysi hujjatni qabul qilgan?")
K("035", 2, "Fakt", "28", "122", S, "1996-yilda O‘zbekistonning AQShdagi elchixonasi ochilgan; 1992-yil fevral — diplomatik aloqalar o‘rnatilgan oy; 2002-yil mart — I. Karimovning rasmiy davlat tashrifi.")
K("036", 2, "Fakt", "32", "122", S, "1992-yilda Toshkentda AQSh elchixonasi ochilgan; 2002 va 2017-yillar AQShga boshqa tashriflar yillaridir.")
K("037", 2, "Tushuncha", "31", "122", T, "Ittifoqchilik munosabatlari Rossiya bilan o‘rnatilgan; Toshkentda AQSh elchixonasi 1992-yilda ochilgan; Registon maketi 2017-yilda BMT binosida o‘rnatilgan.",
  B="Ittifoqchilik munosabatlarini o‘rnatishga", C="Toshkentda AQSh elchixonasini ochishga", D="BMT binosida Registon maketini o‘rnatishga",
  izoh="Darslikka ko‘ra, B. Klinton 1996-yil iyunda AQSh O‘zbekistonning tezroq dunyo hamjamiyatiga integratsiyalashuvi yo‘lida yordam berajagini ta’kidlagan.",
  savol="1996-yil iyunda B. Klinton AQSh O‘zbekistonga qaysi yo‘nalishda yordam berishini ta’kidlagan?")
K("038", 2, "Fakt", "35", "122", S, "Qolgan nomlar darslikda uchramaydi; I. Karimov 2002-yilda faqat «Xalqaro miqyosdagi lider» mukofoti bilan taqdirlangan.")
K("039", 2, "Fakt", "36", "122", T, "Nyu-Yorkda Tramp sentabrdagi qabulni o‘tkazgan, lekin ilk uchrashuv mayda bo‘lgan; Vashington va Toshkentdagi bunday uchrashuv darslikda yo‘q.",
  C="Toshkentda AQSh delegatsiyasi bilan muzokarada", D="Nyu-Yorkda BMT Bosh Assambleyasining 72-sessiyasida",
  savol="Sh. Mirziyoyev AQSh prezidenti Donald Tramp bilan birinchi marta qayerda uchrashgan?")
K("040", 2, "Fakt", "40", "123", T, "Amir Temur haykali, Mustaqillik monumenti va Ulug‘bek rasadxonasi maketining BMT binosiga o‘rnatilishi darslikda tilga olinmaydi.",
  savol="2017-yil sentabrda BMT binosida mamlakatimiz uchun muhim voqea sifatida nima o‘rnatildi?",
  izoh="Darslikka ko‘ra, BMT Bosh Assambleyasining 72-sessiyasi doirasida BMT binosida muazzam Registon maydonining maketi o‘rnatilgan.")
N("041", 2, "Sabab-oqibat", "Darslikka ko‘ra, Xitoy bilan hamkorlikning huquqiy bazasini tashkil etuvchi hujjatlarning qabul qilinishi nimaga xizmat qilmoqda?",
  "Uzoq muddatli istiqbolda munosabatlarni yanada rivojlantirishga", "Ikki davlat o‘rtasida ittifoqchilik munosabatlarini o‘rnatishga",
  "Xitoyning O‘zbekiston mustaqilligini tan olishini ta’minlashga", "O‘zbekistonning AQSh bilan hamkorligini kengaytirishga", "A",
  "Darslikda Xitoy bilan 2005–2016-yillarda qabul qilingan shartnoma, deklaratsiyalar, dastur va bayonot sanab o‘tilib, ularning qabul qilinishi uzoq muddatli istiqbolda mamlakatlar o‘rtasidagi munosabatlarni yanada rivojlantirishga xizmat qilayotgani aytiladi.",
  "Xitoy bilan ittifoqchilik hujjati yo‘q (ittifoqchilik — Rossiya bilan); Xitoy mustaqillikni 1991-yilda, ya’ni bu hujjatlardan ancha oldin tan olgan; AQSh bilan aloqalar Xitoy bilan hujjatlarga bog‘liq emas.",
  "23 52 17", "121")
K("050", 2, "Sabab-oqibat", "14", "121", KO, "Xitoy bilan ittifoqchilik shartnomasi yo‘q; Xitoy birinchi bo‘lib tan olgani darslikda aytilmagan; 60 mlrd dollar 2017-yilda barcha xorijiy davlatlar bilan shartnomalar qiymati.")
K("054", 2, "Sabab-oqibat", "33", "122", KO, "Diplomatik aloqalar va Toshkentdagi AQSh elchixonasi 1992-yilga, «Xalqaro miqyosdagi lider» mukofoti 2002-yilga tegishli.",
  A="AQSh davlat kotibi tashrif buyurib, diplomatik aloqalar o‘rnatildi", C="Sarmoya sharoitlari haqidagi axborot taqchilligi bartaraf etildi", D="Toshkentda birinchi bo‘lib AQSh elchixonasi ochilib, ish boshladi")
K("056", 2, "Sabab-oqibat", "35", "122", KO, "Registon maketi 2017-yilda o‘rnatilgan, Toshkentdagi AQSh elchixonasi 1992-yilda ochilgan; Klinton bilan uchrashuv mukofot sababi sifatida ko‘rsatilmagan.")
K("058", 2, "Fakt", "39", "123", KO, "Zayd Raad al-Husayn — BMTning Inson huquqlari bo‘yicha Oliy komissari, Jim Yeng Kim — Jahon banki prezidenti, Kristin Lagard — XVJ farmoyish beruvchi direktori.",
  savol="2017-yil 19-sentabrda BMTning Nyu-Yorkdagi bosh qarorgohida Sh. Mirziyoyev uchrashgan BMT Bosh kotibi kim?",
  A="Jim Yeng Kim", B="Antoniu Guterrish", C="Kristin Lagard", D="Zayd Raad al-Husayn",
  izoh="Darslikka ko‘ra, 19-sentabrda BMTning Nyu-Yorkdagi bosh qarorgohida Sh. Mirziyoyev BMT Bosh kotibi Antoniu Guterrish bilan uchrashgan.")
K("060", 2, "Tushuncha", "43", "123", KO, "«Xalqaro miqyosdagi lider» — 2002-yilda I. Karimovga berilgan mukofot nomi; strategik sheriklik bahosi va «eng tez islohotlar» iborasi Lagardga tegishli emas.",
  B="Xalqaro miqyosdagi yetakchilikning yorqin namunasi deb", C="Ikki tomonlama strategik sheriklikning yangi bosqichi deb", D="Markaziy Osiyodagi eng tez va izchil islohotlar deb")
K("090", 2, "Fakt", "10", "120", KO, "Sog‘liqni saqlash, migratsiya, turizm va harbiy-texnikaviy hamkorlik darslikda sanab o‘tilgan sohalar qatorida bor.",
  izoh="Darslikka ko‘ra, 2017-yil aprelda Rossiya bilan siyosiy, savdo-iqtisodiy, sarmoyaviy, harbiy-texnikaviy, migratsiya sohalari, mintaqalararo hamkorlik, turizm va sog‘liqni saqlashga oid hujjatlar imzolangan. Ta’lim va ilm-fan bu ro‘yxatda yo‘q.")
K("095", 2, "Tushuncha", "45", "123", KO, "Diaspora jamiyati tuzish, BMT tashabbuslarini targ‘ib qilish va Ar-Riyod qarorlari haqida darslikda so‘z yuritilmaydi.")

# ============================ 3-DARAJA ============================
K("042", 3, "Xronologiya", "11 01 02 03 04", "120", S, "Ittifoqchilik (2005) Strategik sheriklikdan (2004) keyin keladi; iqtisodiy hamkorlik shartnomalari (1998) Do‘stlik asoslaridan (1992) keyin imzolangan.")
K("045", 3, "Taqqoslash", "16 15", "121", T, "XXR Raisi O‘zbekistonga 2010-yilda kelgan; tan olish 1991-yilda, Do‘stlik shartnomasi 2005-yilda bo‘lgan.",
  B="O‘zbekiston Prezidenti Xitoyga davlat tashrifi bilan borib, strategik sheriklik haqida bayonot imzoladi", C="Xitoy O‘zbekiston mustaqilligini tan olib, u bilan diplomatik munosabatlar o‘rnatdi", D="O‘zbekiston Prezidenti Xitoyga borib, Do‘stlik, hamkorlik va sheriklik shartnomasini imzoladi",
  savol="2012-yil iyunda O‘zbekiston–Xitoy munosabatlarida qanday voqea sodir bo‘lgan?")
K("046", 3, "Xronologiya", "12 17 16 21", "121", S, "Tan olish (1991) barcha hujjatlardan oldin; qo‘shma bayonot (2012) Do‘stlik shartnomasidan (2005) keyin, dastur (2014–2018) bayonotdan keyin.")
K("047", 3, "Taqqoslash", "19 20", "121", S, "Do‘stlik shartnomasi 2005-yilda, dastur 2014–2018-yillar uchun; strategik sheriklik 2012-yilda o‘rnatilib, 2013-yilda chuqurlashtirilgan — teskarisi emas.")
K("052", 3, "Xronologiya", "27 28 29 35", "122", S, "Toshkentdagi elchixona (1992-yil mart) diplomatik aloqalardan (fevral) keyin ochilgan; Klinton bilan uchrashuv (1996) elchixonadan keyin bo‘lgan.")
K("055", 3, "Taqqoslash", "29 34", "122", T, "Diplomatik aloqalar 1992-yilda o‘rnatilgan; Tramp bilan 2017-yilda Sh. Mirziyoyev uchrashgan; Klinton bilan uchrashuv iyunda, rasmiy tashrif martda bo‘lgan.",
  B="1996-yil iyunda Klinton bilan uchrashuv; 2002-yil martda rasmiy davlat tashrifi", C="1996-yil iyunda Tramp bilan uchrashuv; 2002-yil martda Ar-Riyod sammiti",
  savol="I. Karimovning 1996 va 2002-yillardagi AQSh safarlari qaysi javobda to‘g‘ri tavsiflangan?")
K("057", 3, "Xronologiya", "36 38", "122", S, "Ar-Riyod sammiti mayda, Nyu-Yorkdagi BMT sessiyasi sentabrda bo‘lgan; aprelda Rossiyaga tashrif bo‘lgan, Moskvada AQSh bilan uchrashuv yo‘q.")
K("089", 3, "Taqqoslash", "06 04 05 09", "120", KO, "Ittifoqchilik shartnomasi 2005-yilda, strategik sheriklikni chuqurlashtirish deklaratsiyasi 2012-yilda Toshkentda, 55 ta hujjat 2017-yilda imzolangan.")
K("098", 3, "Taqqoslash", "42 43", "123", KO, "Lagard va Zayd Raad al-Husayn lavozimlarini, Rudev va Kvirikashvili davlatlarini almashtirib yuborish — asosiy xatolar.",
  savol="Nyu-Yorkda uchrashilgan shaxslarni lavozimlari bilan moslang: 1) Zayd Raad al-Husayn; 2) Kristin Lagard; 3) Rumen Rudev; 4) Georgiy Kvirikashvili. a) Gruziya Bosh vaziri; b) BMTning Inson huquqlari bo‘yicha Oliy komissari; c) XVJ farmoyish beruvchi direktori; d) Bolgariya Prezidenti.",
  A="1b, 2c, 3d, 4a", B="1c, 2b, 3d, 4a", C="1c, 2b, 3a, 4d", D="1b, 2c, 3a, 4d", kalit="A",
  izoh="Zayd Raad al-Husayn — BMTning Inson huquqlari bo‘yicha Oliy komissari, Kristin Lagard — XVJ farmoyish beruvchi direktori, Rumen Rudev — Bolgariya Prezidenti, Georgiy Kvirikashvili — Gruziya Bosh vaziri.")
N("022", 3, "Taqqoslash", "Sh. Mirziyoyevning 2017-yil 11–13-maydagi Xitoyga davlat tashrifi natijalari qaysi javobda to‘g‘ri ko‘rsatilgan?",
  "Si Szinpin bilan Qo‘shma bayonot; 23 mlrd dollarlik 105 ta hujjat", "Si Szinpin bilan Qo‘shma bayonot; 16 mlrd dollarlik 55 ta hujjat",
  "Strategik sheriklik o‘rnatish bayonoti; 23 mlrd dollarlik 105 ta hujjat", "Ittifoqchilik shartnomasi; 60 mlrd dollarlik 105 ta hujjat", "A",
  "Darslikka ko‘ra, muzokaralar yakunida Sh. Mirziyoyev va Si Szinpin Qo‘shma bayonotni imzolagan, tashrif davomida umumiy qiymati 23 mlrd dollar bo‘lgan 105 ta ikki tomonlama hujjat imzolangan.",
  "55 ta hujjat va 16 mlrd dollar — Rossiya tashrifi natijasi; strategik sheriklik o‘rnatish hujjati 2012-yilda imzolangan; ittifoqchilik shartnomasi Rossiya bilan tuzilgan, 60 mlrd dollar esa 2017-yildagi barcha xorijiy shartnomalar qiymati.",
  "24 25 16", "121")
N("024", 3, "Xronologiya", "Quyidagi voqealardan qaysi biri 1992-yilda sodir bo‘lmagan?",
  "Rossiya bilan Do‘stlik asoslari to‘g‘risidagi shartnoma imzolanishi", "Xitoy bilan diplomatik munosabatlar o‘rnatilishi",
  "Toshkentda AQSh elchixonasining ochilishi", "O‘zbekistonning AQShdagi elchixonasi ochilishi", "D",
  "O‘zbekistonning AQShdagi elchixonasi 1996-yilda ochilgan. Rossiya bilan Do‘stlik asoslari shartnomasi, Xitoy bilan diplomatik munosabatlar (yanvar) va Toshkentdagi AQSh elchixonasi (mart) esa 1992-yilga to‘g‘ri keladi.",
  "Uchala voqea mustaqillikning dastlabki yili — 1992-yilda sodir bo‘lgan: Rossiya bilan shartnoma, yanvarda Xitoy bilan diplomatik munosabat, martda Toshkentda AQSh elchixonasi.",
  "50 32 01 13 28", "120–122")
N("026", 3, "Taqqoslash", "1996-yil iyundagi I. Karimov va B. Klinton uchrashuvida qaysi masalalar muhokama qilingan?",
  "Siyosiy, iqtisodiy va xavfsizlik masalalari", "Harbiy-texnikaviy, migratsiya va turizm masalalari",
  "Ilm-fan, ta’lim va texnologiya masalalari", "Mintaqalararo hamkorlik va sog‘liqni saqlash", "A",
  "Darslikka ko‘ra, uchrashuvda ikki mamlakat munosabatlarini chuqurlashtirish, tomonlar manfaatiga daxldor siyosiy, iqtisodiy va xavfsizlik masalalari muhokama etilgan.",
  "Harbiy-texnikaviy hamkorlik, migratsiya, turizm, mintaqalararo hamkorlik va sog‘liqni saqlash — 2017-yilda Rossiya bilan imzolangan hujjatlar sohalari; ilm-fan, ta’lim va texnologiya — 2017-yilda AQShdagi vatandoshlar fikr bildirgan sohalar.",
  "30 10 45", "122")
N("027", 3, "Taqqoslash", "Qaysi javobda AQSh prezidenti va uning O‘zbekiston haqidagi fikri to‘g‘ri juftlangan?",
  "B. Klinton — O‘zbekistonning dunyo hamjamiyatiga integratsiyalashuviga yordam berish",
  "D. Tramp — O‘zbekistonning dunyo hamjamiyatiga integratsiyalashuviga yordam berish",
  "B. Klinton — O‘zbekistondagi islohotlarni «O‘zbekiston renessansi» deb baholash",
  "D. Tramp — O‘zbekiston rahbarini «Xalqaro miqyosdagi lider» deb taqdirlash", "A",
  "1996-yil iyunda B. Klinton AQSh O‘zbekistonning tezroq dunyo hamjamiyatiga integratsiyalashuviga yordam berajagini ta’kidlagan. D. Tramp esa 2017-yil mayda Ar-Riyodda islohotlar jarayonini yuqori baholagan.",
  "Integratsiyaga yordam va’dasi Trampga emas, Klintonga tegishli; «O‘zbekiston renessansi» bahosini 2017-yilda XVJ rahbari K. Lagard bergan; «Xalqaro miqyosdagi lider» mukofotini 2002-yilda Amerika jamoatchiligi bergan.",
  "31 37 43 35", "122–123")
N("028", 3, "Taqqoslash", "Darslikka ko‘ra, O‘zbekiston Rossiya va Xitoy bilan strategik sheriklik munosabatlarini qaysi yillarda hujjat bilan rasmiylashtirgan?",
  "Rossiya bilan — 2004-yilda, Xitoy bilan — 2012-yilda", "Rossiya bilan — 2012-yilda, Xitoy bilan — 2004-yilda",
  "Rossiya bilan — 2005-yilda, Xitoy bilan — 2013-yilda", "Rossiya bilan — 2004-yilda, Xitoy bilan — 2005-yilda", "A",
  "Rossiya bilan Strategik sheriklik to‘g‘risidagi shartnoma 2004-yilda, Xitoy bilan strategik sheriklik o‘rnatish hujjati 2012-yil iyundagi davlat tashrifi chog‘ida imzolangan.",
  "2012-yilda Rossiya bilan strategik sheriklik o‘rnatilmagan, balki chuqurlashtirilgan; 2005-yil Rossiya bilan ittifoqchilik, Xitoy bilan do‘stlik, hamkorlik va sheriklik shartnomasi yili; 2013-yilda Xitoy bilan hamkorlik chuqurlashtirilgan.",
  "03 16 49", "120–121")
N("032", 3, "Taqqoslash", "2017-yil 19-sentabrda Nyu-Yorkda bo‘lib o‘tgan voqealar qaysi javobda to‘g‘ri ko‘rsatilgan?",
  "BMT Bosh kotibi bilan uchrashuv; D. Tramp bergan qabulda ishtirok", "D. Tramp bilan ilk uchrashuv; BMT Bosh kotibi bilan uchrashuv",
  "Si Szinpin bilan Qo‘shma bayonot; BMT Bosh kotibi bilan uchrashuv", "Ar-Riyod sammitida ishtirok; D. Tramp bergan qabulda ishtirok", "A",
  "Darslikka ko‘ra, 19-sentabrda Sh. Mirziyoyev BMT bosh qarorgohida Bosh kotib A. Guterrish bilan uchrashgan; shu kuni D. Tramp 72-sessiya ishtirokchilari sharafiga bergan qabulda rafiqasi bilan qatnashgan.",
  "D. Tramp bilan ilk uchrashuv va sammit 2017-yil mayda Ar-Riyodda bo‘lgan; Si Szinpin bilan Qo‘shma bayonot 2017-yil mayda Xitoyda imzolangan.",
  "39 41 36", "123")
N("033", 3, "Xronologiya", "O‘zbekiston–Rossiya munosabatlaridagi voqealarni xronologik tartibda joylashtiring: 1) I. Karimov va V. Putinning Moskva uchrashuvi; 2) strategik sheriklikni chuqurlashtirish deklaratsiyasi; 3) Sh. Mirziyoyevning Rossiyaga tashrifi; 4) Ittifoqchilik munosabatlari to‘g‘risidagi shartnoma.",
  "4, 2, 1, 3", "2, 4, 1, 3", "4, 1, 2, 3", "1, 4, 2, 3", "A",
  "Tartib: 2005-yil — Moskvada Ittifoqchilik shartnomasi, 2012-yil — Toshkentda deklaratsiya, 2013-yil aprel — Karimov va Putinning Moskva uchrashuvi, 2017-yil aprel — Sh. Mirziyoyevning tashrifi.",
  "Deklaratsiya (2012) Ittifoqchilik shartnomasidan (2005) keyin, lekin Moskva uchrashuvidan (2013) oldin qabul qilingan; Moskva uchrashuvi birinchi bo‘lishi ham, deklaratsiyadan oldin kelishi ham xato.",
  "04 05 06 08", "120")
N("034", 3, "Taqqoslash", "AQSh bilan munosabatlardagi quyidagi voqealardan qaysilari Sh. Mirziyoyev davriga tegishli? 1) Ar-Riyodda D. Tramp bilan ilk uchrashuv; 2) «Xalqaro miqyosdagi lider» mukofoti; 3) BMT binosida Registon maketining o‘rnatilishi; 4) B. Klinton bilan uchrashuv.",
  "1, 3", "1, 2", "2, 4", "3, 4", "A",
  "Ar-Riyoddagi ilk uchrashuv (2017-yil may) va Registon maketining o‘rnatilishi (2017-yil sentabr) Sh. Mirziyoyev davriga tegishli. Klinton bilan uchrashuv (1996) va mukofot (2002) I. Karimov davriga oid.",
  "2 va 4 raqamli voqealar — I. Karimov davri (1996, 2002); ularni o‘z ichiga olgan har qanday javob noto‘g‘ri.",
  "36 40 35 29", "122–123")
N("043", 3, "Taqqoslash", "Xitoy bilan 2016-yilda va 2017-yil may tashrifi chog‘ida imzolangan asosiy siyosiy hujjatlar qaysi turga mansub?",
  "Ikkalasi ham Qo‘shma bayonot", "Ikkalasi ham Qo‘shma deklaratsiya", "2016-yilda — dastur, 2017-yilda — shartnoma", "2016-yilda — shartnoma, 2017-yilda — deklaratsiya", "A",
  "Darslikka ko‘ra, Xitoy bilan hamkorlikning huquqiy bazasiga 2016-yilda imzolangan Qo‘shma bayonot kiradi; 2017-yil may tashrifida ham Sh. Mirziyoyev va Si Szinpin Qo‘shma bayonotni imzolagan.",
  "Qo‘shma deklaratsiyalar 2010, 2012 va 2013-yillarda, Do‘stlik shartnomasi 2005-yilda qabul qilingan; dastur 2014–2018-yillarga mo‘ljallangan.",
  "22 24", "121")
N("044", 3, "Tushuncha", "2017-yilda Xitoy bilan imzolangan hujjatlarning qiymati haqida qaysi xulosa to‘g‘ri?",
  "Shu yilgi xorijiy shartnomalar qiymatining uchdan biridan ko‘prog‘i Xitoyga to‘g‘ri kelgan",
  "Shu yilgi xorijiy shartnomalar qiymatining yarmidan ko‘prog‘i Xitoyga to‘g‘ri kelgan",
  "Xitoy bilan hujjatlar qiymati Rossiya bilan hujjatlar qiymatiga teng bo‘lgan",
  "Xitoy ulushi shu yilgi xorijiy shartnomalar qiymatining choragiga ham yetmagan", "A",
  "Darslikka ko‘ra, 2017-yilda xorij bilan 60 mlrd dollarlik shartnoma imzolangan, uning 35 foizi (23 mlrd dollari) Xitoyga to‘g‘ri keladi. 35 foiz uchdan birdan ko‘p, lekin yarmidan kam.",
  "35 foiz yarmidan ham kam, choragidan esa ko‘p; Rossiya bilan hujjatlar qiymati 16 mlrd dollar bo‘lib, Xitoynikidan (23 mlrd) kam.",
  "26 25", "121")
N("048", 3, "Taqqoslash", "Sh. Mirziyoyevning 2017-yil sentabrdagi AQSh safari dasturiga qaysi uchrashuvlar kirgan?",
  "Vatandoshlar va ishbilarmon doiralar vakillari bilan uchrashuvlar", "D. Tramp bilan ilk uchrashuv va Ar-Riyod sammitida ishtirok",
  "Si Szinpin bilan muzokaralar va Qo‘shma bayonot imzolanishi", "V. Putin bilan uchrashuv va 55 ta hujjatning imzolanishi", "A",
  "Darslikka ko‘ra, sentabrdagi safarda Sh. Mirziyoyev AQShda istiqomat qilayotgan vatandoshlar bilan uchrashgan hamda O‘zbekiston va AQSh ishbilarmon doiralari vakillari ishtirokidagi qabul marosimida qatnashgan.",
  "Tramp bilan ilk uchrashuv va Ar-Riyod sammiti 2017-yil mayda bo‘lgan; Si Szinpin bilan Qo‘shma bayonot — may oyidagi Xitoy tashrifi, 55 ta hujjat — aprel oyidagi Rossiya tashrifi natijasi.",
  "45 46 36", "122–123")

# ============================ 4-DARAJA ============================
K("066", 4, "Xronologiya", "12 13 15 16", "121", S, "Diplomatik munosabatlar (1992) tan olishdan (1991) keyin o‘rnatilgan; qo‘shma bayonot (2012) Rais tashrifidan (2010) keyin imzolangan.")
K("067", 4, "Taqqoslash", "04 17", "120–121", S, "Strategik sheriklik shartnomasi 2004-yilda, Do‘stlik asoslari shartnomasi 1992-yilda imzolangan; Xitoy bilan strategik sheriklik 2012-yilga, ittifoqchilik esa faqat Rossiyaga tegishli.")
K("068", 4, "Taqqoslash", "05 16 19 03", "120–121", S, "Rossiya bilan strategik sheriklik 2004-yilda o‘rnatilgan, 2012-yilda chuqurlashtirilgan; Xitoy bilan ittifoqchilik munosabati o‘rnatilmagan.")
K("071", 4, "Qo‘llash", "31 29", "122", S, "D. Tramp 2017-yilda islohotlar jarayonini yuqori baholagan; 2002-yil martda Klinton bilan uchrashuv bo‘lmagan — u rasmiy davlat tashrifi sanasi.")
K("073", 4, "Taqqoslash", "24 36", "121–122", S, "Rossiyaga tashrif aprelda, BMT 72-sessiyasi va Guterrish bilan uchrashuv sentabrda bo‘lgan.")
K("074", 4, "Xronologiya", "48 08 24 38", "120–122", S, "BMT sessiyasi (sentabr) yilning oxirgi safari; Xitoy (may) Rossiyadan (aprel) keyin bo‘lgan.")
K("076", 4, "Xronologiya", "52 17 20 21 22", "121", S, "Do‘stlik shartnomasi (2005) eng birinchi; 2016-yilgi Qo‘shma bayonot 2014-yildan boshlangan dasturdan keyin keladi.")
K("077", 4, "Taqqoslash", "06 20 05 21", "120–121", S, "Toshkent uchrashuvi 2012-yilda, Ittifoqchilik shartnomasi 2005-yilda bo‘lgan; rivojlantirish dasturi 2014–2018-yillarga mo‘ljallangan.")
K("078", 4, "Taqqoslash", "17 19 21 04", "120–121", S, "Rivojlantirish dasturi, strategik sheriklik o‘rnatish deklaratsiyasi va Do‘stlik, hamkorlik va sheriklik shartnomasi Xitoy bilan hamkorlikning huquqiy bazasiga kiradi.")
K("081", 4, "Tushuncha", "02 07 04 06", "120", KO, "3-fikr xato: Ittifoqchilik shartnomasi Moskvada imzolangan; shu fikr kirgan javoblar noto‘g‘ri.")
K("082", 4, "Tushuncha", "12 13 16 15", "121", KO, "2-fikr xato: diplomatik munosabatlar yanvarda o‘rnatilgan, fevral — AQSh bilan diplomatik aloqalar oyi.")
K("083", 4, "Tushuncha", "27 28 29 32", "122", KO, "1-fikr xato: AQSh davlat kotibi fevralda tashrif buyurgan; martda elchixona ochilgan.")
K("087", 4, "Qo‘llash", "04 05 36 39", "120–123", KO, "Moskva va Toshkentdagi hujjatlarni yoki Ar-Riyod va Nyu-Yorkdagi uchrashuvlarni almashtirib yuborish — asosiy xatolar.",
  savol="Shaharlarni voqealar bilan moslang: 1) Moskva; 2) Toshkent; 3) Ar-Riyod; 4) Nyu-York. a) A. Guterrish bilan uchrashuv; b) Ittifoqchilik munosabatlari to‘g‘risidagi shartnoma; c) D. Tramp bilan ilk uchrashuv; d) strategik sheriklikni chuqurlashtirish deklaratsiyasi.",
  A="1b, 2d, 3c, 4a", B="1d, 2b, 3a, 4c", C="1b, 2d, 3a, 4c", D="1d, 2b, 3c, 4a", kalit="A",
  izoh="Moskvada 2005-yilda Ittifoqchilik shartnomasi imzolangan, Toshkentda 2012-yilda deklaratsiya qabul qilingan, Ar-Riyodda 2017-yil mayda D. Tramp bilan ilk uchrashuv, Nyu-Yorkda sentabrda Guterrish bilan uchrashuv bo‘lgan.")
K("088", 4, "Tushuncha", "41 36 42 39", "122–123", KO, "2-fikr xato: Tramp bilan ilk uchrashuv Ar-Riyodda bo‘lgan; 4-fikr xato: Guterrish bilan BMTning Nyu-Yorkdagi qarorgohida uchrashilgan.")
K("091", 4, "Taqqoslash", "18 19 20 22", "121", KO, "2005-yilda shartnoma, 2016-yilda Qo‘shma bayonot imzolangan; 2017-yilda Qo‘shma bayonot imzolangan — ular deklaratsiya emas.")
N("049", 4, "Grafik/jadval", "Jadvalda Sh. Mirziyoyevning 2017-yilgi xorijiy safarlari berilgan. Jadval va mavzu ma’lumotlari asosida qaysi xulosa to‘g‘ri?",
  "Hujjatlar soni va qiymati bo‘yicha eng yirik natija Xitoy safarida qayd etilgan", "D. Tramp bilan ilk uchrashuv BMT Bosh Assambleyasi sessiyasida bo‘lgan",
  "Rossiyaga safar Xitoyga safardan keyin, yoz oylarida amalga oshirilgan", "Xitoy safari yil davomidagi xorijiy shartnomalar qiymatining yarmini bergan", "A",
  "Jadvalga ko‘ra, Xitoyda 105 ta hujjat (23 mlrd dollar), Rossiyada 55 ta hujjat (16 mlrd dollar) imzolangan — ikkala ko‘rsatkich bo‘yicha ham Xitoy safari yetakchi. Mavzudan ma’lumki, 23 mlrd dollar yillik 60 mlrd dollarning 35 foizi, ya’ni yarmidan kam.",
  "Tramp bilan ilk uchrashuv mayda Ar-Riyodda bo‘lgan; Rossiyaga safar aprelda, Xitoyga safardan oldin bo‘lgan; Xitoy ulushi 35 foiz — yarmidan kam.",
  "48 25 26 36", "120–122", rasm={"tur": "jadval", "ustunlar": ["Oy (2017-yil)", "Davlat yoki shahar", "Asosiy natija"],
  "qatorlar": [["aprel", "Rossiya", "55 ta hujjat, 16 mlrd dollar"], ["11–13-may", "Xitoy", "Qo‘shma bayonot, 105 ta hujjat, 23 mlrd dollar"],
               ["may", "Ar-Riyod", "D. Tramp bilan uchrashuv"], ["sentabr", "Nyu-York", "BMT Bosh Assambleyasining 72-sessiyasi"]]})
N("051", 4, "Taqqoslash", "2017-yil sentabrda Nyu-Yorkda Sh. Mirziyoyev uchrashgan shaxslardan qaysilari xalqaro moliya tashkilotlarining rahbarlari edi?",
  "Kristin Lagard va Jim Yeng Kim", "Antoniu Guterrish va Zayd Raad al-Husayn", "Rumen Rudev va Georgiy Kvirikashvili", "Kristin Lagard va Antoniu Guterrish", "A",
  "Kristin Lagard — Xalqaro valuta jamg‘armasining farmoyish beruvchi direktori, Jim Yeng Kim — Jahon banki prezidenti. XVJ va Jahon banki — xalqaro moliya tashkilotlari.",
  "Guterrish — BMT Bosh kotibi, Zayd Raad al-Husayn — BMTning Inson huquqlari bo‘yicha Oliy komissari; Rudev va Kvirikashvili — Bolgariya va Gruziya davlat rahbarlari.",
  "43 44 39 42", "123")
N("053", 4, "Taqqoslash", "Rossiya va Xitoy bilan imzolangan hujjatlardan qaysilari muayyan yillar oralig‘iga mo‘ljallangan?",
  "Rossiya bilan iqtisodiy hamkorlik shartnomalari, Xitoy bilan sheriklikni rivojlantirish dasturi",
  "Rossiya bilan Ittifoqchilik shartnomasi, Xitoy bilan Do‘stlik, hamkorlik va sheriklik shartnomasi",
  "Rossiya bilan Strategik sheriklik shartnomasi, Xitoy bilan 2016-yilda imzolangan Qo‘shma bayonot",
  "Rossiya bilan Do‘stlik asoslari shartnomasi, Xitoy bilan 2013-yilgi strategik hamkorlik deklaratsiyasi", "A",
  "Darslikda faqat ikki hujjatning muddati ko‘rsatilgan: 1998-yilda Rossiya bilan imzolangan iqtisodiy hamkorlikni chuqurlashtirish shartnomalari 1998–2007-yillarga, Xitoy bilan Strategik sheriklik munosabatlarini rivojlantirish dasturi 2014–2018-yillarga mo‘ljallangan.",
  "Ittifoqchilik, Strategik sheriklik va Do‘stlik asoslari shartnomalari, shuningdek Xitoy bilan deklaratsiya va bayonotlar uchun darslikda amal qilish muddati ko‘rsatilmagan.",
  "02 21", "120–121")
N("059", 4, "Taqqoslash", "Sh. Mirziyoyevning 2017-yildagi Rossiya va Xitoyga tashriflarini taqqoslang. Darslikka ko‘ra, qaysi fikr ikkala tashrifga ham tegishli?",
  "Yakunida umumiy qiymati milliardlab dollarlik ko‘plab hujjatlar imzolangan",
  "Davlat rahbari bilan Qo‘shma bayonot imzolangani alohida qayd etilgan",
  "Munosabatlarni yangi bosqichga ko‘targani darslikda ta’kidlangan",
  "Imzolangan hujjatlar harbiy-texnikaviy va migratsiya sohalarini qamragan", "A",
  "Rossiyada 16 mlrd dollarlik 55 ta, Xitoyda 23 mlrd dollarlik 105 ta hujjat imzolangan — bu umumiy belgi. Qolgan belgilar darslikda faqat bitta tashrifga nisbatan aytilgan.",
  "Si Szinpin bilan Qo‘shma bayonot va «yangi bosqich» bahosi faqat Xitoy tashrifiga, harbiy-texnikaviy va migratsiya sohalari esa faqat Rossiya bilan hujjatlarga tegishli.",
  "48 09 25 24 10", "120–121")
N("061", 4, "Xronologiya", "Qaysi juftlikda birinchi voqea ikkinchisidan oldin sodir bo‘lgan?",
  "Rossiya bilan Ittifoqchilik shartnomasi — XXR Raisining O‘zbekistonga tashrifi",
  "Xitoy bilan Do‘stlik shartnomasi — Rossiya bilan Strategik sheriklik shartnomasi",
  "Karimov va Putinning Moskva uchrashuvi — Toshkentda qabul qilingan deklaratsiya",
  "Sh. Mirziyoyevning Xitoyga tashrifi — Sh. Mirziyoyevning Rossiyaga tashrifi", "A",
  "Ittifoqchilik shartnomasi 2005-yilda imzolangan, XXR Raisi O‘zbekistonga 2010-yilda kelgan — tartib to‘g‘ri. Qolgan juftliklarda birinchi voqea ikkinchisidan keyin sodir bo‘lgan.",
  "Xitoy bilan Do‘stlik shartnomasi (2005) Rossiya bilan Strategik sheriklik shartnomasidan (2004) keyin; Moskva uchrashuvi (2013) Toshkent deklaratsiyasidan (2012) keyin; Xitoyga tashrif (may) Rossiyaga tashrifdan (aprel) keyin.",
  "04 15 17 03 06 05", "120–121")

# ============================ 5-DARAJA ============================
K("084", 5, "Sabab-oqibat", "51 03 24 29", "120–122", T, "2005-yilgi Ittifoqchilik shartnomasi, 2012-yil iyundagi tashrif va 2002-yil martdagi tashrif darslikda «yangi bosqich» bilan bog‘lanmaydi.",
  ms="kop_faktli",
  savol="Darslikka ko‘ra, qaysi voqealar O‘zbekistonning Rossiya, Xitoy va AQSh bilan munosabatlarini yangi bosqichga (pog‘onaga) ko‘targan? Javoblar shu davlatlar tartibida berilgan.",
  izoh="Darslikda Rossiya bilan munosabatlarning yangi bosqichga ko‘tarilishida 2004-yilgi Strategik sheriklik shartnomasi muhim ahamiyat kasb etgani aytiladi. Xitoy bilan munosabatlarni Sh. Mirziyoyevning 2017-yil 11–13-maydagi davlat tashrifi yangi bosqichga ko‘targan. AQSh bilan munosabatlarni esa I. Karimovning 1996-yil iyundagi tashrifi «yangi pog‘onaga» ko‘targan. Demak, uchala yo‘nalishda ham burilish nuqtasi turlicha — shartnoma yoki oliy darajadagi tashrif.")
K("086", 5, "Xronologiya", "50 12 13 27 28", "121–122", S, "1992-yil yanvarda Xitoy bilan, fevralda AQSh bilan diplomatik aloqalar o‘rnatilgan; Xitoy bilan munosabatni birinchi qo‘yish yoki elchixonani diplomatik aloqadan oldin ochish xato.",
  ms="xronologik",
  izoh="Xitoy O‘zbekiston mustaqilligini 1991-yil 27-dekabrda tan olgan — bu ro‘yxatdagi eng birinchi voqea. 1992-yil yanvarda Xitoy bilan diplomatik munosabatlar o‘rnatilgan. Fevralda AQSh davlat kotibining tashrifi chog‘ida AQSh bilan diplomatik aloqalar o‘rnatilgan, martda esa Toshkentda AQSh elchixonasi ochilgan. Demak, to‘g‘ri tartib: 4, 2, 1, 3.")
K("093", 5, "Xronologiya", "04 29 15 35", "120–122", S, "Mukofot (2002) Klinton bilan uchrashuvdan (1996) keyin, lekin Ittifoqchilik shartnomasidan (2005) oldin; XXR Raisining tashrifi (2010) eng oxirgi voqea.",
  ms="xronologik",
  izoh="I. Karimov B. Klinton bilan 1996-yil iyunda uchrashgan. 2002-yilda u AQShni sinovli damlarda qo‘llab-quvvatlagani uchun «Xalqaro miqyosdagi lider» mukofoti bilan taqdirlangan. 2005-yilda Moskvada Rossiya bilan Ittifoqchilik shartnomasi imzolangan, 2010-yilda esa XXR Raisi O‘zbekistonga davlat tashrifi bilan kelgan. Demak, to‘g‘ri tartib: 2, 4, 1, 3.")
K("094", 5, "Qo‘llash", "11 01 03 04 17", "120–121", T, "Rossiya bilan ittifoqchilik strategik sheriklikdan keyin (2005) o‘rnatilgan; Xitoy bilan hujjatlarda ittifoqchilik bosqichi yo‘q.",
  ms="kop_faktli",
  savol="Tarixchi yozadi: «Munosabatlar do‘stlik asoslari to‘g‘risidagi shartnomadan boshlanib, strategik sheriklikdan keyin ittifoqchilik darajasiga ko‘tarildi». Fikr qaysi davlat va hujjatlar yillariga mos keladi?",
  A="Rossiya: 1992 → 2004 → 2005", B="Rossiya: 1992 → 2005 → 2004", C="Xitoy: 2005 → 2012 → 2013", D="Xitoy: 1992 → 2012 → 2016", kalit="A",
  izoh="Fikrda uch bosqich bor: do‘stlik asoslari, strategik sheriklik va ittifoqchilik. Rossiya bilan Davlatlararo munosabatlar, Do‘stlik asoslari to‘g‘risidagi shartnoma 1992-yilda, Strategik sheriklik shartnomasi 2004-yilda, Ittifoqchilik shartnomasi 2005-yilda imzolangan. Xitoy bilan hujjatlarda ittifoqchilik bosqichi umuman yo‘q. Demak, fikr Rossiyaga va 1992 → 2004 → 2005 ketma-ketligiga mos.")
N("062", 5, "Manba tahlili", "«Bill Klinton AQSh ma’muriyati Markaziy Osiyo mamlakatlarining mustaqilligi, barqarorligi va ravnaqidan manfaatdor ekanini ... ta’kidladi». Parcha va mavzu ma’lumotlari asosida qaysi xulosa asosli?",
  "Bayonot AQSh mustaqillikning dastlabki yillarida O‘zbekistonning xalqaro maydonga chiqishini qo‘llaganini ko‘rsatadi",
  "Bayonot 2017-yil Ar-Riyod sammitida aytilgan va O‘zbekistondagi islohotlar jarayoniga berilgan baho hisoblanadi",
  "Bayonotdan so‘ng AQSh va O‘zbekiston o‘rtasida ittifoqchilik munosabatlari to‘g‘risida shartnoma imzolangan",
  "Bayonot AQSh O‘zbekiston mustaqilligini tan olib, u bilan diplomatik aloqalar o‘rnatganini bildiradi", "A",
  "Parchadagi so‘zlar 1996-yil iyunda I. Karimov bilan uchrashuvda aytilgan; Klinton O‘zbekistonning tezroq dunyo hamjamiyatiga integratsiyalashuviga yordam berajagini ham ta’kidlagan. O‘sha yili O‘zbekistonning AQShdagi elchixonasi ochilgan va darslik bu tashrif munosabatlarni yangi pog‘onaga ko‘targanini qayd etadi. Demak, bayonot mustaqillikning dastlabki yillarida AQSh yosh davlatning xalqaro maydonga chiqishini qo‘llab-quvvatlaganini ko‘rsatadi.",
  "Ar-Riyod sammiti 2017-yilda bo‘lib, unda D. Tramp islohotlarni baholagan; ittifoqchilik shartnomasi Rossiya bilan tuzilgan; diplomatik aloqalar 1992-yil fevralda, ya’ni bayonotdan to‘rt yil oldin o‘rnatilgan.",
  "31 29 32 27", "122", ms="manba")
N("063", 5, "Manba tahlili", "«Kristin Lagardning mamlakatimizda amalga oshirilayotgan keng ko‘lamli islohotlar haqida to‘xtalib, ularga O‘zbekiston renessansi, yangi uyg‘onish davrining boshlanishi sifatida baho bergani ayniqsa diqqatga sazovordir». Mavzudagi qaysi fakt shu bahoga hamohang?",
  "2017-yil mayda D. Tramp O‘zbekistondagi islohotlar jarayonini yuqori baholagani",
  "1996-yilda B. Klinton O‘zbekistonning integratsiyasiga yordam va’da qilgani",
  "2002-yilda I. Karimovga «Xalqaro miqyosdagi lider» mukofoti berilgani",
  "2013-yilda Moskvada hamkorlik holati va istiqboli ko‘rib chiqilgani", "A",
  "Parchadagi baho 2017-yil sentabrda Nyu-Yorkda XVJ rahbari tomonidan berilgan va uning obyekti — mamlakatda amalga oshirilayotgan islohotlar. Shu yili mayda Ar-Riyodda D. Tramp ham O‘zbekistonda olib borilayotgan islohotlar jarayonini yuqori baholagan. Demak, ikkala baho bir davrga va bir mavzuga — 2017-yildagi islohotlarning xalqaro e’tirofiga tegishli.",
  "Klinton va’dasi 1996-yilda integratsiyaga oid bo‘lib, islohotlarga baho emas; 2002-yilgi mukofot AQShni qo‘llab-quvvatlagani uchun berilgan; 2013-yilgi uchrashuv ikki tomonlama hamkorlikka bag‘ishlangan.",
  "43 37 31 35", "122–123", ms="manba")
N("064", 5, "Manba tahlili", "«...siyosiy, savdo-iqtisodiy, sarmoyaviy, harbiy-texnikaviy, migratsiya sohalari, shuningdek, mintaqalararo hamkorlik, turizm va sog‘liqni saqlashga oid ... 55 ta hujjat imzolandi». Parchadan qaysi xulosa kelib chiqadi?",
  "2017-yilda Rossiya bilan hamkorlik iqtisod bilan cheklanmay, xavfsizlik va ijtimoiy sohalarni ham qamragan",
  "Hujjatlar 1998–2007-yillarga mo‘ljallangan iqtisodiy shartnomalarni davom ettirish uchun imzolangan",
  "Parchadagi hujjatlar Xitoyga davlat tashrifi chog‘ida imzolangan va qiymati 23 mlrd dollar bo‘lgan",
  "Hujjatlar ikki davlat o‘rtasida ittifoqchilik munosabatlarini birinchi marta o‘rnatgan", "A",
  "Parcha 2017-yil aprelda Sh. Mirziyoyevning Rossiyaga tashrifi yakunlariga oid: umumiy qiymati 16 mlrd dollar bo‘lgan 55 ta hujjat imzolangan. Sanab o‘tilgan sohalar uch guruhga bo‘linadi: siyosiy va savdo-iqtisodiy-sarmoyaviy; harbiy-texnikaviy (xavfsizlik); migratsiya, turizm va sog‘liqni saqlash (ijtimoiy soha). Demak, hamkorlik ko‘p tarmoqli bo‘lib, faqat iqtisod bilan cheklanmagan.",
  "1998–2007-yillar shartnomalari bilan bog‘liqlik parchada aytilmagan; 105 ta hujjat va 23 mlrd dollar Xitoyga tegishli; ittifoqchilik 2005-yilgi shartnoma bilan o‘rnatilgan.",
  "10 09 08 04", "120", ms="manba")
N("065", 5, "Manba tahlili", "«Buning yaqqol dalili sifatida O‘zbekiston rahbarining Xitoyga tashrifi chog‘ida davlatlar rahbarlari tomonidan “Strategik sheriklik munosabatlari o‘rnatish to‘g‘risidagi qo‘shma bayonot” imzolanganini ko‘rsatish mumkin». Darslik bu faktni qaysi fikrning dalili sifatida keltiradi?",
  "2010 va 2012-yilgi davlat tashriflari hamkorlik istiqbollarini belgilagani", "Xitoy O‘zbekiston mustaqilligini boshqalardan oldin tan olgani",
  "2017-yilgi tashrif munosabatlarni yangi bosqichga ko‘targani", "Xitoy bilan ittifoqchilik munosabatlari o‘rnatilgani", "A",
  "Parchadan oldin darslikda XXR Raisining 2010-yilda O‘zbekistonga va O‘zbekiston Prezidentining 2012-yil iyunda Xitoyga davlat tashriflari tarixiy ahamiyatga ega bo‘lgani, uchrashuvlarda hamkorlik istiqbollari belgilangani aytiladi. «Buning» so‘zi aynan shu fikrga ishora qiladi: istiqbollar belgilanganining dalili — 2012-yilgi strategik sheriklik bayonoti. Demak, bayonot 2010–2012-yillardagi tashriflar natijasining isboti sifatida keltirilgan.",
  "Darslikda Xitoyning boshqalardan oldin tan olgani aytilmagan; 2017-yilgi «yangi bosqich» 105 ta hujjat bilan asoslanadi va 2012-yildan besh yil keyin bo‘lgan; Xitoy bilan ittifoqchilik hujjati yo‘q.",
  "15 16 24", "121", ms="manba")
N("069", 5, "Manba tahlili", "«Bugungi kunda O‘zbekiston va AQSh strategik hamkor va sherik mamlakatlardir». Bu xulosani Rossiya va Xitoy bilan munosabatlar bayoni bilan solishtirsak, darslik asosida qaysi fikr to‘g‘ri?",
  "Rossiya (2004) va Xitoy (2012) bilan strategik sheriklik hujjatlari tilga olingan, AQSh bilan esa hujjat nomi yo‘q",
  "AQSh bilan strategik sheriklik 2004-yilda, Rossiya bilan esa 2012-yilda shartnoma orqali o‘rnatilgan",
  "Uchala davlat bilan ham strategik sheriklik 1992-yilda imzolangan shartnomalar orqali o‘rnatilgan",
  "Xitoy bilan strategik sheriklik 2005-yilgi shartnoma, AQSh bilan 1996-yilgi uchrashuvda o‘rnatilgan", "A",
  "Darslikda Rossiya bilan 2004-yilgi Strategik sheriklik to‘g‘risidagi shartnoma va Xitoy bilan 2012-yilgi strategik sheriklik o‘rnatish hujjati nomma-nom keltiriladi. AQSh bo‘limida esa 1992, 1996, 2002 va 2017-yillardagi tashrif va uchrashuvlar sanab o‘tilib, xulosada ikki davlat strategik hamkor va sherik ekani aytiladi, ammo bunday hujjat nomi berilmaydi. Demak, darslikdagi bu xulosa maxsus hujjatga emas, munosabatlarning umumiy rivojiga tayanadi.",
  "2004-yilgi strategik sheriklik shartnomasi Rossiya bilan, 2012-yilgi Rossiya hujjati esa chuqurlashtirish deklaratsiyasi; 1992-yilda faqat aloqalar asoslari yaratilgan; Xitoy bilan 2005-yilgi shartnoma do‘stlik, hamkorlik va sheriklik haqida.",
  "47 49 03 16", "120–123", ms="manba")
N("070", 5, "Qo‘llash", "2017-yilgi safarlar: 1) aprelda Rossiyada 55 ta hujjat imzolangan; 2) Xitoyda Si Szinpin bilan Qo‘shma bayonot imzolangan; 3) D. Tramp bilan ilk uchrashuv Nyu-Yorkda bo‘lgan; 4) 19-sentabrda BMT Bosh kotibi bilan uchrashilgan; 5) Xitoy ulushi yillik shartnomalarning yarmidan ko‘p. Qaysilari to‘g‘ri?",
  "1, 2, 4", "1, 3, 5", "2, 3, 4", "1, 2, 5", "A",
  "1-fikr to‘g‘ri: aprel tashrifida 55 ta hujjat imzolangan. 2-fikr to‘g‘ri: 2017-yil mayda Si Szinpin bilan Qo‘shma bayonot imzolangan. 4-fikr to‘g‘ri: 19-sentabrda BMT qarorgohida Guterrish bilan uchrashilgan. 3-fikr xato — ilk uchrashuv Ar-Riyodda bo‘lgan; 5-fikr xato — Xitoy ulushi 35 foiz, ya’ni yarmidan kam.",
  "3 yoki 5 raqami bor javoblar noto‘g‘ri: ilk uchrashuv joyi Ar-Riyod, Xitoy ulushi esa 35 foiz.",
  "48 09 24 39 26", "120–123", ms="kop_faktli")
N("072", 5, "Qo‘llash", "Belgilar: diplomatik munosabatlar 1992-yilda o‘rnatilgan; strategik sheriklik O‘zbekiston Prezidentining davlat tashrifi chog‘ida o‘rnatilgan; 2017-yilda bir tashrifda 100 dan ortiq hujjat imzolangan. Qaysi javobda shu davlat va belgilarni tasdiqlovchi sanalar to‘g‘ri?",
  "Xitoy: diplomatik munosabatlar — yanvarda, strategik sheriklik — 2012-yil iyunda",
  "Rossiya: diplomatik munosabatlar — fevralda, strategik sheriklik — 2004-yilda",
  "AQSh: diplomatik munosabatlar — fevralda, strategik sheriklik — 1996-yil iyunda",
  "Xitoy: diplomatik munosabatlar — martda, strategik sheriklik — 2010-yilda", "A",
  "100 dan ortiq hujjat faqat Xitoy bilan imzolangan (2017-yil mayda 105 ta). Xitoy bilan diplomatik munosabatlar 1992-yil yanvarda o‘rnatilgan, strategik sheriklik esa O‘zbekiston Prezidentining 2012-yil iyundagi davlat tashrifi chog‘ida imzolangan bayonot bilan o‘rnatilgan. Demak, uchala belgi Xitoyga va shu sanalarga mos.",
  "Rossiya bilan 2017-yilda 55 ta, AQSh bilan esa hujjatlar soni darslikda keltirilmagan — uchinchi belgi ularga mos emas; 2010-yilda O‘zbekistonga XXR Raisi kelgan, strategik sheriklik o‘rnatilmagan.",
  "49 13 16 25", "120–122", ms="kop_faktli")
N("075", 5, "Qo‘llash", "Qaysi hujjatlar Rossiya bilan imzolangan? 1) Do‘stlik asoslari to‘g‘risidagi shartnoma; 2) Do‘stlik, hamkorlik va sheriklik shartnomasi; 3) Ittifoqchilik munosabatlari shartnomasi; 4) Strategik sheriklikni chuqurlashtirish deklaratsiyasi; 5) Strategik sheriklik o‘rnatish Qo‘shma deklaratsiyasi.",
  "1, 3, 4", "1, 2, 3", "2, 4, 5", "1, 3, 5", "A",
  "Rossiya bilan 1992-yilda Do‘stlik asoslari to‘g‘risidagi shartnoma, 2005-yilda Ittifoqchilik shartnomasi imzolangan, 2012-yilda Toshkentda strategik sheriklikni chuqurlashtirish deklaratsiyasi qabul qilingan. 2005-yilgi Do‘stlik, hamkorlik va sheriklik shartnomasi hamda 2012-yilgi strategik sheriklik o‘rnatish Qo‘shma deklaratsiyasi Xitoy bilan tuzilgan. Nomlar o‘xshash bo‘lgani uchun hujjatni yili va hamkor davlati bilan birga eslash kerak.",
  "2 va 5 raqamli hujjatlar Xitoy bilan imzolangan; ular kirgan javoblar noto‘g‘ri.",
  "11 01 04 05 17 19", "120–121", ms="kop_faktli")
N("079", 5, "Sabab-oqibat", "Darslik 2004-yilgi shartnomani O‘zbekiston–Rossiya munosabatlarining yangi bosqichga ko‘tarilishi bilan bog‘laydi. Oldingi hujjatlar bilan solishtirganda buning sababi nimada?",
  "1992 va 1998-yilgi hujjatlar do‘stlik va iqtisodiy hamkorlikka oid, 2004-yilgisi esa strategik sheriklik o‘rnatgan",
  "2004-yilgi shartnoma ikki davlatning birinchi hujjati bo‘lib, undan oldin rasmiy aloqalar bo‘lmagan",
  "2004-yilgi shartnoma ittifoqchilik munosabatlarini o‘rnatgan va Moskvada imzolangan birinchi hujjat bo‘lgan",
  "2004-yilgi shartnoma 1998–2007-yillar uchun tuzilgan iqtisodiy shartnomalar muddatini uzaytirgan", "A",
  "Darslikka ko‘ra, munosabatlar dastlab 1992-yilgi Do‘stlik asoslari shartnomasi va 1998-yilgi iqtisodiy hamkorlikni chuqurlashtirish shartnomalari asosida rivojlangan. 2004-yilgi shartnoma munosabatlarga yangi sifat — strategik sheriklik maqomini bergan. Shu sababli darslik uni yangi bosqich boshlanishi bilan bog‘laydi; keyingi ittifoqchilik shartnomasi (2005) ham shu bosqich ustiga qurilgan.",
  "1992-yildan boshlab shartnomalar bo‘lgan; ittifoqchilik 2005-yilda Moskvada o‘rnatilgan; 1998–2007-yillar shartnomalari muddatining uzaytirilishi darslikda aytilmagan.",
  "03 01 02 11", "120", ms="sabab_oqibat")
N("080", 5, "Sabab-oqibat", "Darslik 1996-yil iyundagi tashrifni O‘zbekiston–AQSh munosabatlarini «yangi pog‘onaga» ko‘targan voqea deb baholaydi. Qaysi faktlar majmui bu bahoni asoslaydi?",
  "Klinton bilan siyosat, iqtisod, xavfsizlik muhokama qilinib, shu yili AQShda O‘zbekiston elchixonasi ochildi",
  "Shu tashrifda diplomatik aloqalar o‘rnatilib, Toshkentda birinchi bo‘lib AQSh elchixonasi ochildi",
  "Shu tashrifda strategik sheriklik shartnomasi imzolanib, Karimov «Xalqaro miqyosdagi lider» bo‘ldi",
  "Shu tashrifda AQSh prezidenti O‘zbekistondagi islohotlarni «O‘zbekiston renessansi» deb atadi", "A",
  "1996-yil iyunda I. Karimov B. Klinton bilan uchrashib, siyosiy, iqtisodiy va xavfsizlik masalalarini muhokama qilgan; Klinton AQShning Markaziy Osiyo mustaqilligidan manfaatdorligini va O‘zbekistonning integratsiyasiga yordam berishini bildirgan. Shu yili O‘zbekistonning AQShdagi elchixonasi ochilgan, delegatsiya safari esa sarmoya sharoitlari haqidagi axborot taqchilligini bartaraf etgan. Oliy darajadagi muloqot, elchixona va iqtisodiy natija birgalikda «yangi pog‘ona» bahosini asoslaydi.",
  "Diplomatik aloqalar va Toshkentdagi AQSh elchixonasi 1992-yilga tegishli; mukofot 2002-yilda berilgan, AQSh bilan strategik sheriklik shartnomasi darslikda yo‘q; «O‘zbekiston renessansi» bahosini 2017-yilda K. Lagard bergan.",
  "29 30 32 33 31", "122", ms="sabab_oqibat")
N("085", 5, "Sabab-oqibat", "Darslik Sh. Mirziyoyevning 2017-yil 11–13-maydagi Xitoyga davlat tashrifi munosabatlarni yangi bosqichga ko‘targanini ta’kidlaydi. Qaysi dalil bu bahoni eng kuchli asoslaydi?",
  "Bir tashrifda imzolangan hujjatlar shu yilgi xorijiy shartnomalar qiymatining 35 foizini tashkil etgani",
  "Xitoy Xalq Respublikasi O‘zbekiston mustaqilligini 1991-yil 27-dekabrda tan olgani",
  "Strategik sheriklik o‘rnatish hujjati tashrifdan besh yil oldin, 2012-yilda imzolangani",
  "2014–2018-yillarga mo‘ljallangan rivojlantirish dasturi tashrifdan oldin qabul qilingani", "A",
  "«Yangi bosqich» bahosi 2017-yilgi tashrif natijasiga tayanishi kerak. Tashrif davomida umumiy qiymati 23 mlrd dollar bo‘lgan 105 ta hujjat imzolangan; bu shu yili xorij bilan tuzilgan 60 mlrd dollarlik shartnomalarning 35 foizi. Bitta tashrif yillik tashqi shartnomalarning uchdan biridan ko‘prog‘ini bergani hamkorlik ko‘lami keskin oshganini ko‘rsatadi.",
  "1991, 2012 va 2014-yillardagi voqealar tashrifdan oldin sodir bo‘lgan; ular munosabatlarning asosini ko‘rsatadi, lekin 2017-yildagi yangi bosqichni isbotlay olmaydi.",
  "24 25 26", "121", ms="sabab_oqibat")
N("092", 5, "Sabab-oqibat", "2012-yilda Rossiya bilan strategik sheriklikni «chuqurlashtirish», Xitoy bilan esa strategik sheriklik «o‘rnatish» haqidagi hujjatlar qabul qilingan. Bu farqning sababi nimada?",
  "Rossiya bilan strategik sheriklik 2004-yildan mavjud edi, Xitoy bilan esa u aynan 2012-yilda o‘rnatildi",
  "Rossiya bilan ittifoqchilik 2012-yilda bekor qilingan, Xitoy bilan esa ittifoqchilik o‘rnatilgan",
  "Xitoy bilan strategik sheriklik 2005-yildan mavjud bo‘lib, 2012-yilda qayta tiklangan edi",
  "Rossiya bilan hujjat Moskvada, Xitoy bilan esa Toshkentda imzolangani uchun nomlari farqlangan", "A",
  "Rossiya bilan Strategik sheriklik to‘g‘risidagi shartnoma 2004-yilda imzolangan, 2005-yilda esa ittifoqchilik munosabatlari o‘rnatilgan; shuning uchun 2012-yilgi Toshkent hujjati mavjud sheriklikni chuqurlashtirgan. Xitoy bilan 2005-yilda do‘stlik, hamkorlik va sheriklik shartnomasi imzolangan, strategik sheriklik esa 2012-yil iyundagi tashrif chog‘ida o‘rnatilgan. Demak, nomlardagi farq ikki yo‘nalishdagi munosabatlar turli bosqichda bo‘lganini aks ettiradi.",
  "Ittifoqchilik bekor qilingani va Xitoy bilan ittifoqchilik darslikda yo‘q; 2005-yilgi Xitoy shartnomasi strategik sheriklik emas; Rossiya bilan 2012-yilgi hujjat Toshkentda qabul qilingan.",
  "05 03 16 19 49", "120–121", ms="sabab_oqibat")
N("096", 5, "Xronologiya", "O‘zbekiston–Xitoy hamkorligining huquqiy bazasi qanday yo‘nalishda rivojlangan? Hujjatlar ketma-ketligiga tayanib aniqlang.",
  "Do‘stlik va sheriklik shartnomasidan strategik sheriklik o‘rnatish va chuqurlashtirishga, so‘ng muddatli dasturga",
  "Strategik sheriklik dasturidan do‘stlik shartnomasiga, so‘ng strategik sheriklik o‘rnatish deklaratsiyasiga",
  "Ittifoqchilik shartnomasidan strategik sheriklikka, so‘ng do‘stlik va hamkorlik haqidagi deklaratsiyaga",
  "Strategik hamkorlikni chuqurlashtirishdan strategik sheriklik o‘rnatishga, so‘ng do‘stlik shartnomasiga", "A",
  "Hujjatlar ketma-ketligi: 2005-yil — Do‘stlik, hamkorlik va sheriklik shartnomasi; 2010-yil — shu munosabatlarni chuqurlashtirish deklaratsiyasi; 2012-yil — strategik sheriklik o‘rnatish; 2013-yil — strategik hamkorlikni yanada chuqurlashtirish; 2014–2018-yillar — rivojlantirish dasturi; 2016-yil — Qo‘shma bayonot. Demak, munosabatlar umumiy asoslardan strategik sheriklikka, so‘ng aniq muddatli dasturga o‘tgan; darslik bu hujjatlar uzoq muddatli istiqbolga xizmat qilishini ta’kidlaydi.",
  "Dastur (2014–2018) Do‘stlik shartnomasidan (2005) keyin qabul qilingan; Xitoy bilan ittifoqchilik shartnomasi yo‘q; strategik sheriklik avval o‘rnatilib (2012), keyin chuqurlashtirilgan (2013), teskarisi emas.",
  "52 17 19 20 21 23", "121", ms="xronologik")
N("097", 5, "Qo‘llash", "O‘quvchi yozgan: «Xitoy O‘zbekiston mustaqilligini 1992-yil yanvarda tan oldi va o‘sha oyda diplomatik munosabatlar o‘rnatildi. 2005-yilda Xitoy bilan Ittifoqchilik munosabatlari to‘g‘risida shartnoma imzolandi». Matndagi xatolar qaysi javobda to‘liq va to‘g‘ri tuzatilgan?",
  "Tan olish — 1991-yil 27-dekabrda; 2005-yilgi hujjat — Do‘stlik, hamkorlik va sheriklik shartnomasi",
  "Diplomatik munosabatlar — 1992-yil fevralda; 2005-yilgi hujjat — Strategik sheriklik shartnomasi",
  "Tan olish — 1991-yil 27-dekabrda; 2005-yilgi hujjat — Strategik sheriklik o‘rnatish deklaratsiyasi",
  "Diplomatik munosabatlar — 1992-yil martda; ittifoqchilik shartnomasi to‘g‘ri ko‘rsatilgan", "A",
  "Matnda ikkita xato bor. Birinchisi: Xitoy mustaqillikni 1992-yil yanvarda emas, 1991-yil 27-dekabrda tan olgan (diplomatik munosabatlar esa haqiqatan 1992-yil yanvarda o‘rnatilgan). Ikkinchisi: 2005-yilda Xitoy bilan Do‘stlik, hamkorlik va sheriklik munosabatlari to‘g‘risidagi shartnoma imzolangan; Ittifoqchilik shartnomasi shu yili Rossiya bilan Moskvada imzolangan.",
  "Diplomatik munosabatlar sanasi (yanvar) matnda to‘g‘ri — fevral va mart AQSh bilan aloqalarga tegishli; strategik sheriklik hujjati Xitoy bilan 2012-yilda imzolangan; ittifoqchilik shartnomasi Xitoyga tegishli emas.",
  "12 13 17 04", "120–121", ms="ziddiyat")
N("099", 5, "Qo‘llash", "Matnni o‘qing: «AQSh bilan diplomatik aloqalar 1992-yil martda o‘rnatildi va shu oyda Toshkentda birinchi bo‘lib AQSh elchixonasi ochildi. O‘zbekistonning AQShdagi elchixonasi esa 1996-yilda ochildi». Matndagi xato qaysi javobda to‘g‘ri tuzatilgan?",
  "Diplomatik aloqalar AQSh davlat kotibining 1992-yil fevraldagi tashrifi chog‘ida o‘rnatilgan",
  "Toshkentdagi AQSh elchixonasi 1996-yilda, O‘zbekiston elchixonasi esa 1992-yilda ochilgan",
  "O‘zbekistonning AQShdagi elchixonasi 2002-yil martdagi rasmiy tashrif chog‘ida ochilgan",
  "Toshkentdagi AQSh elchixonasi diplomatik aloqalar bilan bir kunda, 1992-yil fevralda ochilgan", "A",
  "Darslikka ko‘ra, 1992-yil fevralda AQSh davlat kotibi O‘zbekistonga rasmiy tashrif buyurgan va diplomatik aloqalar o‘rnatilgan. Toshkentdagi AQSh elchixonasi martda, O‘zbekistonning AQShdagi elchixonasi 1996-yilda ochilgan — bu qismlar to‘g‘ri. Demak, matndagi yagona xato — diplomatik aloqalar o‘rnatilgan oy.",
  "Elchixonalar ochilgan yillar (1992-yil mart va 1996-yil) matnda to‘g‘ri berilgan; ularni o‘zgartiradigan tuzatishlar to‘g‘ri ma’lumotni buzadi.",
  "27 28 32 34", "122", ms="ziddiyat")
N("100", 5, "Qo‘llash", "Jurnalist yozgan: «2017-yil mayda Sh. Mirziyoyev Rossiyaga davlat tashrifi bilan borib, umumiy qiymati 23 mlrd dollar bo‘lgan 105 ta hujjat imzoladi; shu oyda Ar-Riyodda D. Tramp bilan ilk bor uchrashdi». Matnni to‘g‘rilash uchun qaysi bitta tuzatish yetarli?",
  "«Rossiyaga» so‘zini «Xitoyga» deb almashtirish", "«mayda» so‘zini «aprelda» deb almashtirish",
  "«Ar-Riyodda» so‘zini «Nyu-Yorkda» deb almashtirish", "«105 ta» so‘zini «55 ta» deb almashtirish", "A",
  "2017-yil mayda (11–13-may) Sh. Mirziyoyev Xitoyga davlat tashrifi bilan borgan va u yerda 23 mlrd dollarlik 105 ta hujjat imzolangan; shu oyda Ar-Riyodda D. Tramp bilan ilk uchrashuv bo‘lgan. Demak, faqat davlat nomi xato: «Rossiyaga» o‘rniga «Xitoyga» yozilsa, oy, raqamlar va Ar-Riyod uchrashuvi to‘g‘ri bo‘lib qoladi.",
  "Oyni aprelga almashtirsak, Ar-Riyod uchrashuvi va 23 mlrd/105 raqamlari xato bo‘lib qoladi; «55 ta» deyilsa, 23 mlrd dollar va may oyi Rossiyaga mos kelmaydi; ilk uchrashuv Nyu-Yorkda emas, Ar-Riyodda bo‘lgan.",
  "24 25 08 09 36", "120–122", ms="ziddiyat")

json.dump(OUT, open(f"{D}/yakuniy_xom.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for d in range(1, 6):
    json.dump([q for q in OUT if q["daraja"] == d], open(f"{D}/qism_{d}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
c = collections.Counter(q["daraja"] for q in OUT)
ids = collections.Counter(q["asl_id"] for q in OUT)
print(len(OUT), dict(c), [k for k, v in ids.items() if v > 1], len(ids))
print(collections.Counter(q["ms_turi"] for q in OUT if q["daraja"] == 5))
