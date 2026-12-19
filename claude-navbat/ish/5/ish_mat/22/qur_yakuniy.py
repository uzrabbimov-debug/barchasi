# 22-mavzu: yakuniy_xom.json (100 ta) — saqlangan/tahrirlangan/ko‘chirilgan asl savollar + yangi savollar
import json
D = "/opt/claude-navbat/ish/5/ish_mat/22"
asl = {t["asl_id"]: t for t in json.load(open(f"{D}/asl.json", encoding="utf-8"))["testlar"]}
xar = json.load(open(f"{D}/xarita.json", encoding="utf-8"))
NOM = {e["id"]: e["nom"] for e in xar["elementlar"]}
def eid(n): return f"E22-{n:02d}"
OUT = []

def A(n, daraja, tur, be, kog, bet, holat, izoh, dizoh, ms=None, **ov):
    a = asl[f"trd_11_022#{n:03d}"]
    t = {"daraja": daraja, "tur": tur, "ms_turi": ms, "savol": a["savol"], "A": a["A"], "B": a["B"], "C": a["C"],
         "D": a["D"], "kalit": a["kalit"]}
    t.update(ov)
    be = [eid(x) for x in be]
    t.update({"izoh": izoh, "distraktor_izoh": dizoh, "bilim_elementi": f"{be[0]} — {NOM[be[0]]}", "be_idlar": be,
              "kognitiv": kog, "manba_bet": bet, "audit_holati": holat, "asl_id": a["asl_id"]})
    OUT.append(t)

ROT = [0]
def N(n, daraja, tur, be, kog, bet, savol, opts, izoh, dizoh, ms=None, rasm=None):
    """opts[0] — to‘g‘ri javob; joylashuv aylantiriladi."""
    k = ROT[0] % 4; ROT[0] += 1
    o = opts[1:]; o.insert(k, opts[0])
    be = [eid(x) for x in be]
    t = {"daraja": daraja, "tur": tur, "ms_turi": ms, "savol": savol, "A": o[0], "B": o[1], "C": o[2], "D": o[3],
         "kalit": "ABCD"[k], "izoh": izoh, "distraktor_izoh": dizoh, "bilim_elementi": f"{be[0]} — {NOM[be[0]]}",
         "be_idlar": be, "kognitiv": kog, "manba_bet": bet, "audit_holati": "almashtirildi",
         "asl_id": f"trd_11_022#{n:03d}"}
    if rasm: t["rasm"] = rasm
    OUT.append(t)

S, T, K = "saqlandi", "tahrirlandi", "ko‘chirildi"
# ============================ 1-DARAJA ============================
A(1, 1, "Fakt", [1], "eslash", "129", S,
  "O‘zbekiston 1992-yil 2-martda BMTga qabul qilinib, jahon hamjamiyatining teng huquqli a’zosi bo‘ldi.",
  "1992-yil 13-oktabr — Afg‘oniston bilan diplomatik aloqalar o‘rnatilgan sana; 1993-yil 28-sentabr — 48-sessiyadagi ilk ma’ruza; 1993-yil 29-oktabr — YuNESKOga a’zolik.")
A(2, 1, "Fakt", [3], "eslash", "129", S,
  "I. Karimov BMT Bosh Assambleyasida ilk bor 1993-yil 28-sentabrda, 48-sessiyada ma’ruza qildi.",
  "50-sessiya — 1995-yil (BMTning 50 yilligi), 55-sessiya — 2000-yil «Ming yillik sammit», 65-sessiya — 2010-yil.")
A(3, 1, "Fakt", [5], "eslash", "129", S,
  "Toshkentda BMT vakolatxonasi 1993-yil oktabrda ish boshladi.",
  "1992-yil mart — BMTga qabul qilingan vaqt; 1995-yil sentabr — Toshkent kengash-seminari; 2001-yil — XK ning terrorizmga qarshi qo‘mitasi ta’sis etilgan yil.")
A(4, 1, "Fakt", [8], "eslash", "129", S,
  "«Ming yillik sammit» 2000-yilda BMT Bosh Assambleyasining 55-sessiyasida o‘tdi.",
  "48-sessiya — 1993-yil, 65-sessiya — 2010-yil, 72-sessiya — 2017-yil.")
A(5, 1, "Fakt", [9], "eslash", "129", S,
  "«Ming yillik sammit»da I. Karimov Xavfsizlik Kengashi doimiy a’zolari tarkibiga Germaniya va Yaponiyani kiritishni taklif qildi.",
  "Italiya, Turkiya, Hindiston, Braziliya darslikda bu taklif doirasida tilga olinmagan; «Germaniya va Hindiston» juftligi yarim to‘g‘ri bo‘lib, tuzoq vazifasini bajaradi.")
A(6, 1, "Fakt", [10], "eslash", "130", S,
  "Darslikka ko‘ra, O‘zbekiston Prezidenti tashabbusi bilan BMT XK ning terrorizmga qarshi kurash bo‘yicha maxsus qo‘mitasi 2001-yilda ta’sis etilgan.",
  "2000-yil — «Ming yillik sammit», 1997-yil — «6+2» tashabbusi, 2010-yil — 65-sessiyadagi nutq yili.")
A(7, 1, "Fakt", [12], "eslash", "130", S,
  "2002-yil oktabrda BMT Bosh kotibi Kofe Annan (darslikda «Kofe Anan») O‘zbekistonga tashrif buyurgan.",
  "Pan Gi Mun 2010-yil aprelda, Antoniu Guterrish 2017-yil iyunda kelgan; Federiko Mayor — YuNESKO Bosh direktori.")
A(8, 1, "Fakt", [13], "eslash", "130", S,
  "Antoniu Guterrish 2017-yil iyunda Samarqandda Prezident Shavkat Mirziyoyev bilan uchrashdi, so‘ng I. Karimov qabrini ziyorat qildi.",
  "I. Karimovning qabri ziyorat qilingan, u bilan uchrashuv bo‘lmagan; Ashraf G‘ani 2017-yil dekabrda kelgan; F. Mayor — 1995-yildagi YuNESKO rahbari.")
A(9, 1, "Fakt", [17], "eslash", "131", S,
  "Sh. Mirziyoyev BMT Bosh Assambleyasining 72-sessiyasida 2017-yil 19-sentabrda nutq so‘zladi.",
  "2017-yil iyun — Guterrish tashrifi, 2017-yil 4-dekabr — Ashraf G‘ani tashrifi, 2013-yil sentabrdagi sessiya — 68-sessiya.")
A(10, 1, "Fakt", [22], "eslash", "131", S,
  "O‘zbekistonni YuNESKOga a’zolikka qabul qilish marosimi 1993-yil 29-oktabrda Parijdagi qarorgohda bo‘ldi.",
  "1992-yil 2-mart — BMTga qabul, 1993-yil 28-sentabr — 48-sessiyadagi ma’ruza, 1995-yil iyul — Samarqanddagi institut ochilgan vaqt.")
A(11, 1, "Tushuncha", [21], "eslash", "131", S,
  "YuNESKO — BMT homiyligidagi ta’lim, fan va madaniyat bilan shug‘ullanuvchi xalqaro tashkilot.",
  "Sog‘liqni saqlash — JSST, bolalar — YuNISEF, mehnat — XMT, savdo va rivojlanish — BMTning boshqa tuzilmasi.")
A(12, 1, "Fakt", [25], "eslash", "132", S,
  "Samarqanddagi Markaziy Osiyo tadqiqotlari xalqaro instituti YuNESKO Bosh direktori Federiko Mayorning tashrifi chog‘ida, 1995-yil iyulda ochildi.",
  "1993-yil oktabr — YuNESKOga a’zolik, 1994-yil oktabr — Ulug‘bek haftaligi, 1996-yil oktabr — Amir Temur anjumani.")
A(13, 1, "Fakt", [27], "eslash", "132", S,
  "Amir Temur tavallud topgan Shahrisabz shahri YuNESKOning madaniy qadriyatlar ro‘yxatiga kiritildi.",
  "Samarqand, Qarshi va Termiz darslikda Amir Temurning tug‘ilgan joyi sifatida ko‘rsatilmagan.")
A(14, 1, "Fakt", [30], "eslash", "132", S,
  "I. Karimov «6+2» muloqot guruhini tuzish tashabbusi bilan 1997-yilda chiqdi.",
  "1999-yil — Toshkentdagi «6+2» anjumani, 1993-yil — 48-sessiyadagi ma’ruza, 2001-yil — XK qo‘mitasi ta’sis etilgan yil.")
A(15, 1, "Fakt", [33], "eslash", "133", T,
  "1999-yilgi Toshkent anjumanida Afg‘onistonda o‘zaro nifoqlashayotgan kuchlar vakillari ilk bor umumiy muzokaralar davrasiga jamlandi — darslik buni o‘zbek diplomatiyasining muhim yutug‘i deb baholaydi.",
  "Diplomatik aloqalar 1992-yilda o‘rnatilgan; temir yo‘l 2010-yilda ishga tushgan; Qobulni elektr bilan ta’minlash — amaliy ishlar qatorida, anjuman natijasi emas.",
  savol="Darslikka ko‘ra, 1999-yilgi Toshkent anjumanida qanday muhim yutuqqa erishildi?",
  A="O‘zbekiston va Afg‘oniston o‘rtasida diplomatik aloqalar birinchi bor o‘rnatildi",
  C="Afg‘onistondagi birinchi zamonaviy temir yo‘l qurilishi bo‘yicha bitim imzolandi",
  D="Afg‘onistondagi nifoqlashgan kuchlar ilk bor umumiy muzokaraga jamlandi")
A(16, 1, "Fakt", [34], "eslash", "133", S,
  "«Termiz – Hayraton – Mozori Sharif» — Afg‘oniston tarixidagi birinchi zamonaviy temir yo‘l; O‘zbekiston uni qurib, 2010-yili ishga tushirgan.",
  "1999-yil — Toshkent anjumani, 2013-yil — Orol dasturi, 2017-yil — Ashraf G‘ani tashrifi yili.")
A(17, 1, "Fakt", [36], "eslash", "133", S,
  "2017-yil 4-dekabrda Muhammad Ashraf G‘anining rasmiy tashrifi chog‘ida 16 hujjat imzolandi.",
  "21, 60 va 400 raqamlari 2017-yildagi Prezidentning umumiy xalqaro faoliyati ko‘rsatkichlari (tashriflar, uchrashuvlar, kelishuvlar).")
A(18, 1, "Fakt", [44], "eslash", "134", S,
  "Orolni qutqarish xalqaro jamg‘armasi 1993-yilda Qozog‘iston, Qirg‘iziston, Tojikiston, Turkmaniston va O‘zbekiston ta’sisligida tuzildi.",
  "1995-yil — 50-sessiyada Orolga ko‘mak so‘ralgan yil, 2010-yil — transchegaraviy muammolar konferensiyasi, 2013-yil — Orol dasturi.")
A(19, 1, "Tushuncha", [54], "eslash", "135", T,
  "Darslikdagi atamalar izohiga ko‘ra, transchegaraviy — chegaralararo, bir necha davlat hududidan o‘tuvchi; daryolar va yo‘llarga nisbatan qo‘llaniladi.",
  "Faqat chegarada joylashish, faqat ichki hududda oqish yoki chegara bo‘ylab inshoot — atamaning «bir necha davlat hududidan o‘tuvchi» degan mazmuniga mos emas.",
  savol="«Transchegaraviy» atamasining ma’nosi qaysi javobda to‘g‘ri berilgan?",
  A="Ikki davlat chegarasida, chegara chizig‘i ustida joylashgan",
  B="Faqat bitta davlatning ichki hududida oqib o‘tuvchi",
  D="Davlat chegarasi bo‘ylab qurilgan himoya inshooti")
A(20, 1, "Fakt", [49], "eslash", "134", S,
  "Darslikka ko‘ra, Amudaryoning yuqori qismida quriladigan Rog‘un GESining balandligi 350 metr.",
  "250, 300 va 450 metr darslikda keltirilmagan; ular yaqin raqamlar sifatida tanlangan.")

# ============================ 2-DARAJA ============================
A(21, 2, "Fakt", [4, 3], "tushunish", "129", S,
  "1993-yilgi 48-sessiyadagi ilk ma’ruzada Markaziy Osiyoni yadro qurolidan xoli zona deb e’lon qilish taklif etildi.",
  "Xavfsizlik Kengashi tarkibini kengaytirish — 2000-yil, terrorizmga qarshi qo‘mita — 2001-yil, Yoshlar huquqlari konvensiyasi — 2017-yil tashabbuslari.")
A(22, 2, "Fakt", [4], "tushunish", "129", S,
  "1993-yilgi ma’ruzada Orol muammosi bo‘yicha BMTning maxsus komissiyasini tuzish taklif qilindi.",
  "Xalqaro sud, alohida vakolatxona yoki tinchlikparvar kuchlar haqida darslikda gap yo‘q; Toshkentdagi BMT vakolatxonasi Orol bilan bog‘lanmagan.")
A(23, 2, "Fakt", [6], "tushunish", "129", S,
  "1995-yil sentabrdagi Toshkent kengash-seminari BMT rahnamoligida Markaziy Osiyoda xavfsizlik va hamkorlik masalalariga bag‘ishlangan edi.",
  "Afg‘onistondagi keskinlik 1995-yil oktabrdagi Nyu-York nutqida, Orol 48 va 50-sessiyalarda, yadro qurolidan xoli zona 1993-yilda ko‘tarilgan.")
A(24, 2, "Fakt", [7], "tushunish", "129", S,
  "1995-yil 24-oktabrda BMTning 50 yilligi munosabati bilan so‘zlangan nutqda Afg‘onistondagi keskinlikni hal etish kaliti, eng avvalo, tashqi kuchlarning aralashuvini bartaraf etish deb ko‘rsatildi.",
  "Bosh kotib vakolatlarini kengaytirish — 2000-yilgi taklif; temir yo‘llar qurilishi — keyingi amaliy ishlar; chegaralarni yopish taklifi darslikda yo‘q.")
A(25, 2, "Sabab-oqibat", [9], "tushunish", "129–130", T,
  "«Ming yillik sammit»da Bosh kotib vakolatlarini kengaytirish global va mintaqaviy tahdidlarga munosabat bildirishda tezkorlikni oshirish uchun zarur deb ko‘rsatildi.",
  "Moliya tuzilmalarini boshqarish, XK a’zolarini saylash yoki Orolni yakka hal etish — darslikda bu taklifning maqsadi sifatida keltirilmagan.",
  savol="I. Karimov «Ming yillik sammit»da BMT Bosh kotibi vakolatlarini kengaytirishni qanday maqsadda taklif qildi?",
  A="Xalqaro moliya tuzilmalarini bevosita Bosh kotib boshqarishi uchun",
  B="Xavfsizlik Kengashi a’zolarini Bosh kotibning o‘zi saylashi uchun",
  C="Tahdidlarga munosabat bildirishda tezkorlikni oshirish uchun",
  D="Orol muammosini Bosh kotib mustaqil ravishda hal etishi uchun")
A(27, 2, "Fakt", [18], "tushunish", "131", S,
  "72-sessiyada Sh. Mirziyoyev BMTning Yoshlar huquqlari to‘g‘risidagi xalqaro konvensiyasini ishlab chiqishni taklif qildi.",
  "Bolalar, ayollar yoki mehnat migrantlari huquqlari bo‘yicha konvensiya taklifi bu nutqda tilga olinmagan.")
A(30, 2, "Qo‘llash", [23, 22], "tushunish", "131", S,
  "O‘zbekiston YuNESKOga a’zo bo‘lgan kuni — 1993-yil 29-oktabrda Mirzo Ulug‘bek tavalludining 600 yilligini nishonlash YuNESKO dasturiga kiritildi.",
  "Amir Temur yubileyi 1996-yilda, Buxoro va Xiva yubileyi 1997-yilda nishonlangan; Samarqand yubileyi bu mavzuda tilga olinmagan.")
A(31, 2, "Qo‘llash", [26], "tushunish", "132", S,
  "Amir Temur tavalludining 660 yilligiga bag‘ishlangan bir haftalik xalqaro anjuman 1996-yil oktabrda Parijda bo‘lib o‘tdi.",
  "Shahrisabz — Temurning tug‘ilgan shahri, Samarqand — YuNESKO instituti joylashgan shahar; anjuman ularda emas, Parijda o‘tgan.")
A(32, 2, "Qo‘llash", [28], "tushunish", "132", S,
  "1997-yilda Parijda Buxoro va Xiva shaharlarining 2500 yillik sanalari keng nishonlandi.",
  "Toshkent, Samarqand va Shahrisabz yubileylari bu yilda Parijda o‘tgani darslikda aytilmagan.")
A(34, 2, "Tushuncha", [31], "tushunish", "132", S,
  "«6» — Afg‘onistonga qo‘shni olti davlat (Eron, Xitoy, Pokiston, Tojikiston, Turkmaniston, O‘zbekiston), «2» — AQSh va Rossiya.",
  "Xitoy, Eron va Pokiston — «6» tarkibidagi qo‘shni davlatlar, shuning uchun ularni o‘z ichiga olgan juftliklar mos emas.")
A(36, 2, "Fakt", [38, 37], "tushunish", "133", S,
  "Prezidentning Afg‘oniston bo‘yicha maxsus vakili 2017-yil yanvarda tayinlandi; darslik buni ikki tomonlama munosabatlarda alohida ahamiyatli qadam deb baholaydi.",
  "1992-yil oktabr — diplomatik aloqalar o‘rnatilgan vaqt, 2016-yil — hamkorlik izchil rivojlana boshlagan yil, 2017-yil dekabr — Ashraf G‘ani tashrifi.")
A(37, 2, "Qo‘llash", [40], "tushunish", "132", T,
  "Sh. Mirziyoyevga ko‘ra, Afg‘onistonda tinchlikka erishishning yagona yo‘li — markaziy hukumat va asosiy siyosiy kuchlar o‘rtasida oldindan hech qanday shart qo‘ymasdan, to‘g‘ridan-to‘g‘ri muloqot.",
  "Oldindan shart qo‘yish, xorijdagi muzokara yoki BMT harbiy kuchlarini kiritish nutqdagi «shartsiz», «Afg‘oniston hududida» degan talablarga zid.",
  savol="Sh. Mirziyoyev BMT Bosh Assambleyasi 72-sessiyasidagi nutqida Afg‘onistonda tinchlikka erishishning yagona yo‘lini nimada deb bildi?",
  A="Oldindan shartlar qo‘yilgan holda faqat qo‘shni davlatlar o‘tkazadigan muzokaralarda")
A(38, 2, "Qo‘llash", [45], "tushunish", "134", S,
  "2010-yilgi konferensiyada I. Karimov transchegaraviy daryolardan foydalanishda adolat tamoyiliga rioya etish zarurligini, aks holda mintaqaning eko olamiga ulkan fojialar kelishi mumkinligini aytdi.",
  "Hududiy yaxlitlik, kuch ishlatmaslik yoki «teng ulush» tamoyili bu konferensiyadagi chiqish mazmuni sifatida darslikda keltirilmagan.")
A(39, 2, "Fakt", [47], "tushunish", "134", S,
  "Orol dasturi 2013-yilda I. Karimov tashabbusi bilan BMT Bosh Assambleyasi 68-sessiyasining rasmiy hujjati sifatida ilgari surildi.",
  "48 va 50-sessiyalarda Orolga ko‘mak so‘ralgan, lekin dastur hujjati bo‘lmagan; 72-sessiya — 2017-yil.")
A(40, 2, "Sabab-oqibat", [53, 52], "tushunish", "135", S,
  "2017-yil yozida O‘zbekiston Rog‘un GESi qurilishiga qarshi emasligini, faqat milliy manfaatlari hisobga olinishi lozimligini bildirdi. Bu I. Karimov davridagi qat’iy qarshilikdan farq qiladi.",
  "«Avvalgidek qat’iy qarshi» — Karimov davri pozitsiyasi; so‘zsiz qo‘llab-quvvatlash yoki birgalikda moliyalash haqida darslikda gap yo‘q.")
A(43, 2, "Taqqoslash", [49], "tushunish", "134", K,
  "Darslikka ko‘ra, Rog‘un GESi Amudaryoning yuqori qismida, Qambarota GESi Sirdaryoning yuqori qismida quriladi.",
  "Ikkalasini bir daryoga joylash yoki daryolarni almashtirish — darslikdagi juftlikka zid.")
A(47, 2, "Taqqoslash", [44], "tushunish", "134", K,
  "OQXJni 1993-yilda Markaziy Osiyoning besh davlati — Qozog‘iston, Qirg‘iziston, Tojikiston, Turkmaniston va O‘zbekiston ta’sis etgan; Afg‘oniston ta’sischilar qatorida yo‘q.",
  "Tojikiston, Qirg‘iziston va Turkmaniston — jamg‘armaning ta’sischilari.")
A(72, 2, "Fakt", [13], "tushunish", "130", K,
  "Guterrish Samarqandda Sh. Mirziyoyev bilan uchrashdi, I. Karimov qabrini ziyorat qildi va Orolbo‘yi vaziyati bilan tanishdi.",
  "BMT vakolatxonasi 1993-yilda ochilgan; «6+2» anjumani 1999-yilda o‘tgan; Samarqand instituti 1995-yilda F. Mayor tashrifida ochilgan.")
A(77, 2, "Fakt", [10], "tushunish", "130", K,
  "Darslikka ko‘ra, 2001-yilda O‘zbekiston Prezidenti tashabbusi bilan BMT Xavfsizlik Kengashining terrorizmga qarshi kurash bo‘yicha maxsus qo‘mitasi ta’sis etildi.",
  "Qo‘mita Bosh Assambleyada emas, Xavfsizlik Kengashida tuzilgan; Orol va yadro qurolini tarqatmaslik masalalari bu qo‘mitaning vazifasi emas.")
A(78, 2, "Tushuncha", [55, 31], "tushunish", "135", K,
  "Darslikdagi izohga ko‘ra, shafe — homiy, vositachi, homiylik qiluvchi. Demak, «BMT shafeligida» — BMT homiyligi va vositachiligida degani.",
  "Majburiy qaror, harbiy kuchlar yoki moliyaviy mablag‘ «shafe» so‘zining ma’nosiga kirmaydi.")

# ============================ 3-DARAJA ============================
A(44, 3, "Sabab-oqibat", [52, 48], "tahlil", "135", S,
  "I. Karimov davrida O‘zbekiston Rog‘un qurilishi bilan daryolar suvi kamayib ketishini, to‘g‘on buzilsa ekologik falokat yuz berishi mumkinligini ta’kidlab, qurilishga qat’iy qarshi chiqqan.",
  "Orol sathining ko‘tarilishi, chegara masalalari yoki moliyalashtirish yo‘qligi darslikda qarshilik sababi sifatida keltirilmagan.")
A(45, 3, "Sabab-oqibat", [43, 41], "tahlil", "134", S,
  "I. Karimov 48 va 50-sessiyalarda Orol kabi global muammoni BMT shafeligida xalqaro moliyaviy tuzilmalar va rivojlangan davlatlar ko‘magisiz hal etib bo‘lmasligini ta’kidladi.",
  "Muammoni faqat mintaqa davlatlari kuchi bilan hal etish yoki harbiy kuch kiritish Karimov chaqirig‘iga zid; daryo oqimini to‘xtatish esa Orolni yanada quritadi.")
A(49, 3, "Taqqoslash", [32, 31], "tahlil", "133", S,
  "1999-yilda Toshkentda «6+2» muloqot guruhining Afg‘oniston muammosiga bag‘ishlangan xalqaro anjumani BMT shafeligida o‘tkazildi.",
  "Jahon banki va YuNESKO Afg‘oniston muzokaralariga shafelik qilmagan; OQXJ — Orolga oid jamg‘arma.")
A(52, 3, "Taqqoslash", [15, 14], "tahlil", "130", T,
  "Darslikda JST, XVF va YeIK hamkorlik aloqalari yo‘lga qo‘yilgan muassasalar qatorida, Xalqaro avtomobilchilar ittifoqi esa O‘zbekiston a’zo bo‘lgan tashkilotlar qatorida keltirilgan.",
  "JST, XVF va BMTning Yevropa iqtisodiy komissiyasi darslikda «hamkorlik aloqalari yo‘lga qo‘yilgan» muassasalar ro‘yxatida berilgan.",
  A="Jahon savdo tashkiloti (JST)", B="BMTning Yevropa iqtisodiy komissiyasi", D="Xalqaro valyuta fondi (XVF)",
  savol="Darslikda O‘zbekiston hamkorlik aloqalarini yo‘lga qo‘ygan muassasalar va O‘zbekiston a’zo bo‘lgan tashkilotlar alohida sanab o‘tilgan. Qaysi tashkilot ikkinchi ro‘yxatda keltirilgan?")
A(54, 3, "Xronologiya", [22, 23, 25, 26], "qo‘llash", "131–132", S,
  "YuNESKOga a’zolik — 1993-yil oktabr, Ulug‘bek haftaligi — 1994-yil oktabr, Samarqanddagi institutning ochilishi — 1995-yil iyul, Amir Temur anjumani — 1996-yil oktabr.",
  "Boshqa qatorlarda institut a’zolikdan oldin yoki Temur anjumanidan keyin qo‘yilgan, Ulug‘bek haftaligi esa a’zolikdan oldinga o‘tkazilgan.")
A(55, 3, "Xronologiya", [12, 13], "qo‘llash", "130", S,
  "Kofe Annan 2002-yil oktabrda, Pan Gi Mun 2010-yil aprelda, Antoniu Guterrish 2017-yil iyunda O‘zbekistonga tashrif buyurgan.",
  "Qolgan qatorlarda Guterrish yoki Pan Gi Mun tashrifi Annan tashrifidan oldinga qo‘yilgan.")
A(56, 3, "Xronologiya", [36, 38, 13, 17], "qo‘llash", "130–133", S,
  "2017-yilda: maxsus vakil tayinlanishi — yanvar, Guterrish tashrifi — iyun, 72-sessiyadagi nutq — 19-sentabr, Ashraf G‘ani tashrifi — 4-dekabr. Eng so‘nggisi — Afg‘oniston Prezidentining tashrifi.",
  "Maxsus vakil yanvarda, Guterrish iyunda, nutq sentabrda — ularning hammasi dekabrdagi tashrifdan oldin.")
A(60, 3, "Taqqoslash", [18, 17], "tahlil", "131", S,
  "72-sessiyada Yoshlar huquqlari bo‘yicha BMT xalqaro konvensiyasini ishlab chiqish va Bosh Assambleyaning «Ma’rifat va diniy bag‘rikenglik» maxsus rezolyutsiyasini qabul qilish taklif etildi.",
  "Hujjat turlarini almashtirish yoki Orol, suv resurslarini konvensiya/rezolyutsiya mavzusi deb ko‘rsatish nutq mazmuniga mos emas.")
A(62, 3, "Xronologiya", [22, 44], "qo‘llash", "131, 134", K,
  "YuNESKOga a’zolik ham (1993-yil 29-oktabr), Orolni qutqarish xalqaro jamg‘armasining tuzilishi ham 1993-yilga to‘g‘ri keladi.",
  "Toshkent kengash-seminari va Samarqand instituti — 1995-yil, «6+2» tashabbusi — 1997-yil.")
A(63, 3, "Xronologiya", [34, 12], "qo‘llash", "130, 133", K,
  "Temir yo‘l 2010-yilda ishga tushirilgan; shu yili, aprelda, BMT Bosh kotibi Pan Gi Mun O‘zbekistonga kelgan.",
  "Kofe Annan 2002-yilda, Guterrish 2017-yilda kelgan; Federiko Mayor BMT Bosh kotibi emas, YuNESKO Bosh direktori.")
A(87, 3, "Xronologiya", [12, 11, 8, 10, 32], "qo‘llash", "129–130, 133", K,
  "Kofe Annan 2002-yil oktabrda kelgan. 65-sessiyadagi nutq 2010-yilda bo‘lgan, ya’ni tashrifdan keyin. «6+2» Toshkent anjumani (1999), «Ming yillik sammit» (2000) va XK qo‘mitasi (2001) undan oldin sodir bo‘lgan.",
  "1999, 2000 va 2001-yillardagi voqealar 2002-yildagi tashrifdan oldin bo‘lgani uchun mos emas.")
A(91, 3, "Fakt", [34, 35], "tushunish", "133", K,
  "Darslikka ko‘ra, Afg‘oniston tarixidagi birinchi zamonaviy temir yo‘l O‘zbekiston tomonidan qurilgan; O‘zbekiston Qobulni uzluksiz elektr energiyasi bilan ta’minlay boshlagan mamlakatlardan biri.",
  "Yo‘l Termizdan Mozori Sharifgacha boradi, Qobulgacha emas; u 1999-yilda emas, 2010-yilda ishga tushgan; O‘zbekiston Qobulni ta’minlagan yagona davlat emas.")
A(99, 3, "Tushuncha", [54, 48], "qo‘llash", "134–135", K,
  "Transchegaraviy atamasi bir necha davlat hududidan o‘tuvchi daryo va yo‘llarga nisbatan qo‘llanadi; Amudaryo — darslikda tilga olingan ikki asosiy transchegaraviy daryodan biri.",
  "Dengiz, GES yoki xalqaro seminar «daryo va yo‘llar»ga kirmaydi; chegaraga yaqinlik yoki ko‘p davlat qatnashishi atamaning mazmuni emas.")
N(41, 3, "Taqqoslash", [19, 7, 18], "tahlil", "129, 131",
  "Sh. Mirziyoyevning 2017-yilgi 72-sessiyadagi nutqida ko‘tarilgan masalalardan qaysi biri I. Karimovning 1995-yil 24-oktabrdagi Nyu-York nutqida ham asosiy mavzu bo‘lgan?",
  ["Afg‘onistonda tinchlik o‘rnatish masalasi",
   "Yoshlar huquqlari to‘g‘risidagi konvensiya",
   "«Ma’rifat va diniy bag‘rikenglik» rezolyutsiyasi",
   "Qo‘shnilar bilan yaxshi qo‘shnichilik munosabatlari"],
  "1995-yilgi nutqda Afg‘onistondagi keskinlikni hal etish kaliti — tashqi kuchlar aralashuvini bartaraf etish deb ko‘rsatilgan. 2017-yilgi nutqda ham Afg‘onistonda tinchlikka erishishning ma’rifiy yo‘llariga alohida to‘xtalingan. Demak, ikki nutqni Afg‘oniston masalasi bog‘laydi.",
  "Yoshlar konvensiyasi, bag‘rikenglik rezolyutsiyasi va yaxshi qo‘shnichilik faqat 2017-yilgi nutqda tilga olingan.")
N(42, 3, "Sabab-oqibat", [51, 48, 49], "tahlil", "134–135",
  "Darslikka ko‘ra, Tojikiston bilan O‘zbekiston o‘rtasidagi munosabatlar nima sababdan hamon murakkab bo‘lib qolmoqda?",
  ["Transchegaraviy daryolarni boshqarishda hamkorlik yo‘qligi sababli",
   "«6+2» muloqot guruhining tarkibi bo‘yicha kelishmovchilik sababli",
   "Orolni qutqarish jamg‘armasiga a’zolik masalasidagi nizo sababli",
   "BMT Xavfsizlik Kengashini isloh qilishdagi qarash farqi sababli"],
  "Darslikda munosabatlarning murakkabligi bevosita transchegaraviy daryolarni boshqarish sohasidagi hamkorlikning yo‘qligi bilan izohlanadi. Bu Amudaryo yuqorisida Rog‘un GESi qurilishi masalasi bilan bog‘liq.",
  "Tojikiston ham, O‘zbekiston ham «6+2» va OQXJ tarkibida birga qatnashadi; XK islohoti bo‘yicha ziddiyat darslikda tilga olinmagan.")
N(46, 3, "Sabab-oqibat", [42, 41], "tahlil", "133",
  "Nima uchun Orol fojiasi va uni bartaraf etish choralarini qidirish O‘zbekiston tashqi siyosatining ustuvor yo‘nalishlaridan biriga aylandi?",
  ["Muammo mintaqaviy va global xavfsizlik bilan chambarchas bog‘liq bo‘lgani uchun",
   "Orol dengizi faqat O‘zbekiston hududida joylashib, ichki muammo hisoblangani uchun",
   "Orol muammosi faqat 2010-yillardan keyin sezila boshlagani uchun",
   "Orolni qutqarish uchun mamlakatning ichki mablag‘i yetarli bo‘lgani uchun"],
  "Darslikka ko‘ra, 1990-yillardan Orol fojiasini boshdan kechirayotgan mamlakatlar muammoning mintaqaviy va global xavfsizlik bilan bog‘liqligiga jahon e’tiborini qaratib kelmoqda. Shu bois uni hal etish tashqi siyosat vazifasiga aylangan.",
  "Ichki muammo yoki ichki mablag‘ yetarliligi haqidagi fikrlar tashqi siyosatga chiqish zaruratini inkor etadi; muammo 1990-yillardan ko‘tarilgan.")
N(58, 3, "Taqqoslash", [21, 5, 25, 29], "tahlil", "129, 131–132",
  "Quyidagilardan qaysi biri O‘zbekistonning YuNESKO bilan emas, BMTning o‘zi bilan hamkorligiga tegishli?",
  ["Toshkentda vakolatxona ish boshlashi",
   "Samarqandda tadqiqotlar instituti ochilishi",
   "Shashmaqom va Navro‘zni targ‘ib etish",
   "Shahrisabzning qadriyatlar ro‘yxatiga kiritilishi"],
  "1993-yil oktabrda Toshkentda BMTning vakolatxonasi ish boshlagan. Samarqanddagi institut YuNESKO qarori bilan ochilgan, Shashmaqom va Navro‘zni saqlash hamda Shahrisabzni ro‘yxatga kiritish ham YuNESKO faoliyatiga tegishli.",
  "Institut, nomoddiy qadriyatlarni targ‘ib etish va madaniy qadriyatlar ro‘yxati — YuNESKOning ta’lim, fan va madaniyat sohasidagi ishi.")
N(53, 3, "Sabab-oqibat", [23, 22], "tahlil", "131",
  "1993-yil 29-oktabrda Mirzo Ulug‘bek tavalludining 600 yilligi YuNESKO dasturiga kiritildi. Bu qarorning bevosita davomi qaysi voqea bo‘ldi?",
  ["1994-yil oktabrda Parijda Ulug‘bek haftaligi o‘tdi",
   "1995-yil iyulda Samarqandda institut ochildi",
   "1996-yil oktabrda Parijda Temur anjumani o‘tdi",
   "1997-yilda Parijda Buxoro va Xiva yubileyi o‘tdi"],
  "Yubiley YuNESKO dasturiga kiritilgach, 1994-yil oktabrda Parijda Mirzo Ulug‘bek haftaligi tantana bilan o‘tkazildi. Qolgan voqealar boshqa qarorlar va boshqa yubileylarga tegishli.",
  "Institut YuNESKOning alohida qarori bilan ochilgan; Temur va Buxoro–Xiva yubileylari Ulug‘bekka emas, boshqa sanalarga bag‘ishlangan.")
N(59, 3, "Qo‘llash", [48, 54], "qo‘llash", "134–135",
  "Darslikka ko‘ra, Amudaryo va Sirdaryo nima uchun «transchegaraviy» daryolar deyiladi va ular Orol bilan qanday bog‘liq?",
  ["Bir necha davlat hududidan oqib o‘tadi va Orol havzasini suv bilan ta’minlagan",
   "Faqat O‘zbekiston hududidan oqadi va Orol havzasini suv bilan ta’minlagan",
   "Davlatlar chegarasi bo‘ylab oqadi, lekin Orol havzasiga suv bermaydi",
   "Bir necha davlat hududidan oqib o‘tadi, lekin Orolga quyilmaydi"],
  "Transchegaraviy — bir necha davlat hududidan o‘tuvchi. Darslikka ko‘ra, Amudaryo va Sirdaryo mintaqa xalqlarining umumiy boyligi bo‘lib, aynan ularning quyilishi hisobiga Orol havzasi suv bilan ta’minlangan.",
  "Faqat bir davlat hududidan oqish yoki Orolga suv bermaslik darslikdagi ta’rif va ma’lumotga zid.")
N(65, 3, "Qo‘llash", [53, 19, 51], "qo‘llash", "131, 135",
  "Sh. Mirziyoyev 72-sessiyada qo‘shni mamlakatlar bilan yaxshi qo‘shnichilikni mustahkamlash masalasiga to‘xtaldi. Shu yondashuvga 2017-yildagi qaysi qadam mos keladi?",
  ["Rog‘unga qarshi emasligini, milliy manfaatlar hisobga olinishi shartini bildirish",
   "Rog‘un qurilishiga qat’iy qarshi chiqib, to‘g‘on xavfi haqida ogohlantirish",
   "Transchegaraviy daryolar masalasida Tojikiston bilan muloqotni butunlay to‘xtatish",
   "Orolni qutqarish xalqaro jamg‘armasidan chiqishni rasman e’lon qilish"],
  "2017-yil yozida O‘zbekiston Rog‘un qurilishiga qarshi emasligini, faqat milliy manfaatlari hisobga olinishi lozimligini bildirdi. Bu qat’iy qarshilikdan muloqotga o‘tish bo‘lib, yaxshi qo‘shnichilik yondashuviga mos keladi.",
  "Qat’iy qarshilik — Karimov davri pozitsiyasi; muloqotni to‘xtatish va OQXJdan chiqish darslikda yo‘q va yaxshi qo‘shnichilikka zid.")

# ============================ 4-DARAJA ============================
A(57, 4, "Xronologiya", [1, 37, 3, 22], "tahlil", "129, 131, 133", K,
  "1992-yil 2-mart — BMTga qabul, 1992-yil 13-oktabr — Afg‘oniston bilan diplomatik aloqa, 1993-yil 28-sentabr — 48-sessiyadagi ma’ruza, 1993-yil 29-oktabr — YuNESKOga a’zolik. To‘rt voqea ikki yilga to‘g‘ri kelgani uchun oy va kunni bilish talab etiladi.",
  "Qolgan qatorlarda 48-sessiya YuNESKOga a’zolikdan keyin yoki diplomatik aloqa BMTga qabuldan oldin qo‘yilgan.")
A(61, 4, "Xronologiya", [5, 7, 8, 10], "tahlil", "129–130", S,
  "Vakolatxona — 1993-yil, Nyu-Yorkdagi 50 yillik nutqi — 1995-yil, «Ming yillik sammit» — 2000-yil, XK qo‘mitasi — 2001-yil. To‘g‘ri tartib: 2, 4, 3, 1.",
  "Sammit (2000) bilan qo‘mita (2001) ko‘pincha almashtiriladi; 1995-yilgi nutq vakolatxonadan (1993) oldin bo‘lmagan.")
A(64, 4, "Taqqoslash", [40, 7, 31, 4], "tahlil", "129, 132", S,
  "Oldindan shartsiz, to‘g‘ridan-to‘g‘ri muloqot g‘oyasi Sh. Mirziyoyevning 72-sessiyadagi nutqida aytilgan. Tashqi kuchlar aralashuvini bartaraf etish — I. Karimovning 1995-yilgi nutqiga tegishli.",
  "Muloqot guruhi — 1997-yildagi «6+2» tashabbusi, yadrosiz zona — 1993-yilgi taklif; ular 2017-yilgi nutq mazmuni emas.")
A(66, 4, "Sabab-oqibat", [50, 48, 49], "tahlil", "134–135", S,
  "Amudaryo va Sirdaryo Orol havzasining asosiy suv manbai. Ularning yuqori qismida quriladigan yirik to‘g‘onlar tabiiy oqimga, atrof-muhitga, hayvonot va o‘simlik dunyosiga ta’sir qilishi mumkin; shu sababli O‘zbekiston xolis xalqaro tekshiruvni talab qildi.",
  "GESlar O‘zbekiston hududida emas; XK qo‘mitasi va elektr taqsimoti bu talab bilan bog‘liq emas.")
A(67, 4, "Taqqoslash", [4, 9, 18, 16], "tahlil", "129–131", S,
  "Yadrosiz zona — 1993-yil (48-sessiya), Bosh kotib vakolatlarini kengaytirish — 2000-yil (55-sessiya), Yoshlar huquqlari konvensiyasi — 2017-yil (72-sessiya).",
  "Boshqa qatorlarda kamida bitta tashabbus boshqa sessiyaga ko‘chirilgan.")
A(75, 4, "Xronologiya", [37, 34, 38, 36], "tahlil", "133", S,
  "Diplomatik aloqalar — 1992-yil, temir yo‘l — 2010-yil, maxsus vakil — 2017-yil yanvar, Ashraf G‘ani tashrifi — 2017-yil dekabr. To‘g‘ri tartib: 2, 4, 1, 3.",
  "Ikkala 2017-yil voqeasining oylarini almashtirish yoki temir yo‘lni diplomatik aloqalardan oldin qo‘yish — xato.")
A(81, 4, "Taqqoslash", [14, 15], "tahlil", "130", K,
  "Darslikda Jahon banki, XVF, JST va YeIK bilan hamkorlik aloqalari yo‘lga qo‘yilgani, JSST, Xalqaro mehnat tashkiloti, YuNISEF va Xalqaro Olimpiya qo‘mitasiga esa a’zolik alohida-alohida berilgan. Ikki ro‘yxatni chalkashtirish — asosiy tuzoq.",
  "YuNISEF va Xalqaro Olimpiya qo‘mitasi a’zolik ro‘yxatida; JSST va XMT bilan «faqat hamkorlik» degan da’vo darslikka zid; «Jahon banki tarkibiga kirmagan» degan fikr darslikda yo‘q.")
N(26, 4, "Taqqoslash", [4, 6, 10, 28], "tahlil", "129–130",
  "Tashabbuslar: 1) Markaziy Osiyoni yadro qurolidan xoli zona deb e’lon qilish; 2) 1995-yilgi Toshkent kengash-seminari; 3) XK ning terrorizmga qarshi qo‘mitasi; 4) Ulug‘bek tavalludining 600 yilligi; 5) Buxoro va Xivaning 2500 yilligi. Qaysilari xavfsizlik masalasiga bag‘ishlangan?",
  ["1, 2, 3", "1, 3, 5", "2, 3, 4", "1, 2, 5"],
  "Yadrosiz zona va terrorizmga qarshi qo‘mita — bevosita xavfsizlik tashabbuslari. 1995-yilgi Toshkent kengash-seminari ham Markaziy Osiyoda xavfsizlik va hamkorlik masalalariga bag‘ishlangan. Ulug‘bek yubileyi va Buxoro–Xiva yubileyi — YuNESKO bilan madaniy hamkorlik.",
  "4 va 5-raqamli yubileylar madaniy yo‘nalishga tegishli; ularni o‘z ichiga olgan qatorlar mos emas.")
N(35, 4, "Taqqoslash", [19, 45], "tahlil", "131, 134",
  "Sh. Mirziyoyevning 72-sessiyadagi nutqida ko‘tarilgan qaysi masala I. Karimovning 2010-yilgi transchegaraviy ekologik muammolar konferensiyasidagi chiqishi bilan mazmunan bevosita bog‘liq?",
  ["Markaziy Osiyoda suv resurslaridan oqilona foydalanish",
   "Yoshlar huquqlari to‘g‘risidagi konvensiya ishlab chiqish",
   "«Ma’rifat va diniy bag‘rikenglik» rezolyutsiyasi",
   "Afg‘onistonda tinchlikning ma’rifiy yo‘llari"],
  "2010-yilgi konferensiyada Karimov transchegaraviy daryolardan foydalanishda adolat tamoyiliga rioya etish zarurligini aytgan. 2017-yilgi nutqdagi Markaziy Osiyoda suv resurslaridan oqilona foydalanish masalasi aynan shu mavzuning davomi.",
  "Yoshlar, diniy bag‘rikenglik va Afg‘oniston masalalari 72-sessiya nutqida bor, lekin ekologik konferensiya mavzusiga aloqasi yo‘q.")
N(85, 4, "Qo‘llash", [27, 26], "tahlil", "132",
  "YuNESKO ro‘yxatiga kiritilgan qaysi shahar Parijda o‘tgan qaysi tadbir bilan bitta tarixiy shaxs orqali bog‘lanadi?",
  ["Shahrisabz — 1996-yilgi Amir Temur anjumani",
   "Shahrisabz — 1994-yilgi Ulug‘bek haftaligi",
   "Buxoro — 1996-yilgi Amir Temur anjumani",
   "Xiva — 1994-yilgi Ulug‘bek haftaligi"],
  "Shahrisabz — Amir Temur tavallud topgan shahar, u YuNESKOning madaniy qadriyatlar ro‘yxatiga kiritilgan. 1996-yil oktabrda Parijda Amir Temur tavalludining 660 yilligiga bag‘ishlangan anjuman o‘tgan. Ikki faktni Amir Temur shaxsi bog‘laydi.",
  "Ulug‘bek haftaligi Shahrisabz bilan bog‘lanmaydi; Buxoro va Xiva darslikda Temur yoki Ulug‘bekning tug‘ilgan joyi sifatida keltirilmagan.")
N(80, 4, "Xronologiya", [11, 12, 45], "tahlil", "130, 134",
  "Quyidagi qatorlardan qaysi birida faqat 2010-yilda sodir bo‘lgan voqealar berilgan?",
  ["Pan Gi Mun tashrifi, BA 65-sessiyasidagi nutq, transchegaraviy muammolar konferensiyasi",
   "Kofe Anan tashrifi, BA 65-sessiyasidagi nutq, transchegaraviy muammolar konferensiyasi",
   "Pan Gi Mun tashrifi, BA 68-sessiyasidagi Orol dasturi, transchegaraviy muammolar konferensiyasi",
   "Pan Gi Mun tashrifi, BA 65-sessiyasidagi nutq, Toshkentdagi «6+2» anjumani"],
  "2010-yilda BMT Bosh kotibi Pan Gi Mun O‘zbekistonga keldi (aprel), I. Karimov BA 65-sessiyasida nutq so‘zladi va transchegaraviy ekologik muammolarga bag‘ishlangan xalqaro konferensiya o‘tdi.",
  "Kofe Anan 2002-yilda kelgan, Orol dasturi 68-sessiyada (2013) ilgari surilgan, «6+2» Toshkent anjumani 1999-yilda o‘tgan — har bir noto‘g‘ri qatorda bittadan boshqa yil voqeasi bor.")
N(68, 4, "Grafik/jadval", [32, 30, 34, 37, 38], "tahlil", "132–133",
  "Jadvalda O‘zbekiston–Afg‘oniston munosabatlariga oid voqealar berilgan. Qaysi voqeaning yili noto‘g‘ri ko‘rsatilgan?",
  ["Toshkentdagi «6+2» anjumani",
   "«6+2» guruhi tashabbusi",
   "Temir yo‘lning ishga tushishi",
   "Maxsus vakil tayinlanishi"],
  "Darslikka ko‘ra, «6+2» guruhining Toshkentdagi xalqaro anjumani 1999-yilda o‘tgan, jadvalda esa 2001-yil deb berilgan. Diplomatik aloqalar (1992), «6+2» tashabbusi (1997), temir yo‘l (2010) va maxsus vakil (2017) yillari to‘g‘ri.",
  "Tashabbus 1997-yilda, temir yo‘l 2010-yilda, maxsus vakil 2017-yilda — jadvaldagi bu yillar darslikka mos.",
  rasm={"tur": "jadval", "ustunlar": ["Yil", "Voqea"],
        "qatorlar": [["1992", "Diplomatik aloqalar o‘rnatildi"], ["1997", "«6+2» guruhi tashabbusi"],
                     ["2001", "Toshkentdagi «6+2» anjumani"], ["2010", "Temir yo‘lning ishga tushishi"],
                     ["2017", "Maxsus vakil tayinlanishi"]]})
N(69, 4, "Taqqoslash", [31, 30], "tahlil", "132",
  "«6+2» muloqot guruhi haqidagi qaysi fikrda xato bor?",
  ["Guruhdagi oltita qo‘shni davlat qatoriga Qozog‘iston ham kirgan",
   "Guruh tarkibiga AQSh va Rossiya ham kiritilgan",
   "Guruh tuzish tashabbusi 1997-yilda ilgari surilgan",
   "Guruh muammoni BMT shafeligida muzokara yo‘li bilan yechishga qaratilgan"],
  "«6» — Afg‘onistonga qo‘shni Eron, Xitoy, Pokiston, Tojikiston, Turkmaniston va O‘zbekiston; Qozog‘iston ular qatorida yo‘q. Qolgan uch fikr darslikdagi ma’lumotga mos: «2» — AQSh va Rossiya, tashabbus 1997-yilda, maqsad BMT shafeligida muzokara.",
  "AQSh va Rossiyaning ishtiroki, 1997-yil va BMT shafeligi darslikda aynan shunday berilgan, shuning uchun bu fikrlarda xato yo‘q.")
N(89, 4, "Qo‘llash", [40, 55], "tahlil", "132",
  "Faraz qiling: Afg‘oniston bo‘yicha muzokaralarni xorijda, markaziy hukumatga oldindan shartlar qo‘yib o‘tkazish taklif qilindi. Sh. Mirziyoyevning 72-sessiyadagi yondashuviga bu taklifning qaysi jihati mos kelmaydi?",
  ["Muzokara joyi ham, oldindan shart qo‘yilishi ham",
   "Faqat muzokaralar o‘tkaziladigan joy tanlovi",
   "Faqat oldindan shart qo‘yilishining o‘zi",
   "Faqat markaziy hukumatning ishtirok etishi"],
  "Nutqqa ko‘ra, muloqot oldindan hech qanday shart qo‘ymasdan olib borilishi va muzokaralar Afg‘oniston hududida, BMT shafeligida o‘tishi lozim. Taklifda ikkala talab ham buzilgan; markaziy hukumatning ishtiroki esa nutqdagi talabga mos.",
  "Bitta jihatni ko‘rsatgan javoblar to‘liq emas; markaziy hukumat muzokaraning asosiy ishtirokchisi sifatida nutqda alohida tilga olingan.")
N(79, 4, "Taqqoslash", [44, 32, 50, 55], "tahlil", "132–135",
  "Quyidagi holatlardan qaysi birida O‘zbekiston BMT shafeligida emas, Markaziy Osiyo davlatlarining o‘zi tuzgan tuzilma orqali harakat qilgan?",
  ["Orolni qutqarish xalqaro jamg‘armasini tuzishda",
   "1999-yilgi Toshkent anjumanini o‘tkazishda",
   "Rog‘un va Qambarota loyihalarini tekshirishni talab qilishda",
   "Afg‘oniston bo‘yicha «6+2» guruhini tuzishda"],
  "OQXJni 1993-yilda Qozog‘iston, Qirg‘iziston, Tojikiston, Turkmaniston va O‘zbekiston o‘zlari ta’sis etgan. «6+2» guruhi va 1999-yilgi Toshkent anjumani BMT shafeligida, GESlarni xolis tekshirish talabi ham BMT shafeligida ilgari surilgan.",
  "Darslikda «6+2», Toshkent anjumani va GES ekspertizasi uchun «BMT shafeligida» iborasi aniq ishlatilgan.")
N(76, 4, "Taqqoslash", [43, 3, 7], "tahlil", "129, 133–134",
  "I. Karimovning BMT Bosh Assambleyasidagi 1993-yilgi (48-sessiya) va 1995-yilgi (50-sessiya) nutqlarida umumiy bo‘lgan masala qaysi?",
  ["Orol va Orolbo‘yini qutqarishga xalqaro ko‘mak so‘rash",
   "Markaziy Osiyoni yadro qurolidan xoli zona deb e’lon qilish",
   "Afg‘onistondagi tashqi kuchlar aralashuvini bartaraf etish",
   "Xavfsizlik Kengashi doimiy a’zolari tarkibini kengaytirish"],
  "Darslikka ko‘ra, Karimov 1993-yil sentabrda 48-sessiyada va 1995-yil oktabrdagi 50-sessiyada so‘zlagan nutqlarida jahon hamjamiyatini Orol va Orolbo‘yini qutqarishga ko‘mak berishga chaqirgan. Boshqa takliflar faqat bitta nutqqa tegishli.",
  "Yadrosiz zona faqat 1993-yilda, tashqi aralashuvni bartaraf etish faqat 1995-yilda, XK tarkibi esa 2000-yilda ilgari surilgan.")
N(70, 4, "Taqqoslash", [21, 25], "tahlil", "131–132",
  "Fikr: «1993-yilda O‘zbekiston BMTning bolalar jamg‘armasi bo‘lgan YuNESKOga a’zo bo‘ldi va shu yili Samarqandda Markaziy Osiyo tadqiqotlari instituti ochildi». Fikrdagi xatolar qaysi qatorda to‘liq ko‘rsatilgan?",
  ["YuNESKO bolalar jamg‘armasi emas, institut 1995-yilda ochilgan",
   "Faqat institut ochilgan yil noto‘g‘ri berilgan",
   "Faqat YuNESKOning tavsifi noto‘g‘ri berilgan",
   "A’zolik 1992-yilda bo‘lgan, institut tavsifi noto‘g‘ri"],
  "YuNESKO — ta’lim, fan va madaniyat tashkiloti; bolalar jamg‘armasi — YuNISEF. Institut YuNESKO qarori bilan tashkil etilgan, lekin 1995-yil iyulda F. Mayor tashrifida ochilgan. A’zolik yili (1993) esa to‘g‘ri.",
  "Bitta xatoni ko‘rsatgan javoblar to‘liq emas; a’zolik yili 1993 — to‘g‘ri, 1992-yil BMTga qabul yili.")
N(73, 4, "Taqqoslash", [17, 18, 19, 4], "tahlil", "129, 131",
  "Sh. Mirziyoyevning BMT Bosh Assambleyasidagi ilk nutqi haqidagi qaysi fikr noto‘g‘ri?",
  ["Unda Markaziy Osiyoni yadrosiz zona deb e’lon qilish taklif etilgan",
   "U 2017-yil 19-sentabrda BA ning 72-sessiyasida so‘zlangan",
   "Unda Yoshlar huquqlari to‘g‘risidagi xalqaro konvensiya taklif etilgan",
   "Unda Orol dengizi qurishi muammosiga alohida to‘xtalingan"],
  "Markaziy Osiyoni yadro qurolidan xoli zona deb e’lon qilish taklifi I. Karimovning 1993-yilgi 48-sessiyadagi ma’ruzasiga tegishli. Mirziyoyevning 2017-yil 19-sentabrdagi 72-sessiya nutqida yoshlar konvensiyasi, suv resurslari va Orol masalalari ko‘tarilgan.",
  "Sana, sessiya, yoshlar konvensiyasi va Orol masalasi darslikda aynan shu nutq mazmuni sifatida berilgan.")
N(74, 4, "Xronologiya", [5, 22], "tahlil", "129, 131",
  "Toshkentda BMT vakolatxonasi ish boshlagan oy va yilda yana qaysi voqea sodir bo‘lgan?",
  ["O‘zbekiston YuNESKOga a’zolikka qabul qilindi",
   "I. Karimov BA 48-sessiyasida ilk bor ma’ruza qildi",
   "Toshkent kengash-seminari tashkil etildi",
   "I. Karimov Nyu-Yorkda BMTning 50 yilligida nutq so‘zladi"],
  "Vakolatxona 1993-yil oktabrda ish boshlagan; YuNESKOga a’zolik marosimi ham 1993-yil 29-oktabrda bo‘lgan.",
  "48-sessiya — 1993-yil sentabr (oy boshqa), kengash-seminar — 1995-yil sentabr, Nyu-York nutqi — 1995-yil oktabr (oy bir xil, yil boshqa).")
N(86, 4, "Grafik/jadval", [20, 36], "tahlil", "131, 133",
  "Jadvalda 2017-yilga oid ko‘rsatkichlar berilgan. Ulardan qaysi biri Prezidentning yillik xalqaro faoliyatiga emas, bitta davlat rahbarining tashrifiga tegishli?",
  ["16", "21", "60", "400 dan ortiq"],
  "Darslikka ko‘ra, 2017-yilda Prezidentning xalqaro faoliyati doirasida 21 ta oliy darajadagi tashrif, 60 ta uchrashuv, 400 dan ortiq kelishuvga erishildi. 16 hujjat esa 2017-yil 4-dekabrda Afg‘oniston Prezidenti Ashraf G‘ani tashrifi chog‘ida imzolangan.",
  "21, 60 va 400 dan ortiq — darslikning «Yodda tuting!» qismidagi yillik ko‘rsatkichlar.",
  rasm={"tur": "jadval", "ustunlar": ["Ko‘rsatkich (2017-yil)", "Soni"],
        "qatorlar": [["Oliy darajadagi tashriflar", "21"], ["Davlat va xalqaro tashkilotlar bilan uchrashuvlar", "60"],
                     ["Kelishuvlar", "400 dan ortiq"], ["Imzolangan hujjatlar", "16"]]})

# ============================ 5-DARAJA ============================
# --- manba (5)
N(50, 5, "Manba tahlili", [40, 7, 39], "baholash", "129, 132",
  "«Aminmizki, Afg‘onistonda tinchlikka erishishning yagona yo‘li – markaziy hukumat va mamlakat ichidagi asosiy siyosiy kuchlar o‘rtasida oldindan hech qanday shart qo‘ymasdan, to‘g‘ridan-to‘g‘ri muloqot olib borishdir». Parchani 1995-yilgi Nyu-York nutqi bilan solishtirib, qaysi xulosa asosli?",
  ["Ikkala nutqda muammoni tashqi aralashuvsiz, afg‘onlarning o‘zi hal etishi g‘oyasi bor",
   "1995-yilgi nutqda harbiy yo‘l, 2017-yilgi nutqda esa muloqot yo‘li taklif qilingan",
   "Ikkala nutqda ham afg‘on muzokaralarini faqat Toshkent shahrida o‘tkazish talab qilingan",
   "2017-yilgi nutqda markaziy hukumatga oldindan shartlar qo‘yish taklif etilgan"],
  "1995-yilda I. Karimov Afg‘onistondagi keskinlikni hal etish kaliti — tashqi kuchlar aralashuvini bartaraf etish, deb hisoblagan. 2017-yilgi parchada esa tinchlik yo‘li ichki kuchlarning shartsiz, to‘g‘ridan-to‘g‘ri muloqoti deb ko‘rsatiladi va «afg‘on xalqi o‘z taqdirini o‘zi hal qilishga haqli» deyiladi. Demak, ikki nutqni tashqi aralashuvsiz, afg‘onlarning o‘zi hal qiluvchi tinch yechim g‘oyasi bog‘laydi.",
  "1995-yilgi nutqda harbiy yo‘l taklif qilinmagan; muzokara joyi sifatida Toshkent emas, Afg‘oniston hududi ko‘rsatilgan; parchada «hech qanday shart qo‘ymasdan» deyilgan.",
  ms="manba")
N(90, 5, "Manba tahlili", [39, 34, 35], "baholash", "132–133",
  "«Xalqaro hamjamiyatning sa’y-harakatlari, birinchi navbatda, Afg‘onistondagi o‘tkir ijtimoiy-iqtisodiy muammolarni hal qilishga qaratilmog‘i kerak» (Sh. Mirziyoyev, 72-sessiya). O‘zbekistonning qaysi amaliy ishi shu yondashuvga eng mos keladi?",
  ["Afg‘onistonda temir yo‘l qurib, Qobulni elektr energiyasi bilan ta’minlashi",
   "XK ning terrorizmga qarshi qo‘mitasini tuzish tashabbusi bilan chiqishi",
   "1992-yilda Afg‘oniston bilan diplomatik aloqalar o‘rnatishi",
   "Markaziy Osiyoni yadro qurolidan xoli zona deb e’lon qilishni taklif etishi"],
  "Parchada ustuvor vazifa — ijtimoiy-iqtisodiy muammolarni hal etish. O‘zbekiston Afg‘onistonda avtomobil va temir yo‘llar, ko‘priklar qurdi, birinchi zamonaviy temir yo‘lni ishga tushirdi va Qobulni uzluksiz elektr energiyasi bilan ta’minlay boshladi. Bular infratuzilma va iqtisodga qaratilgan amaliy ishlar bo‘lib, parchadagi yondashuvni aynan aks ettiradi.",
  "Terrorizmga qarshi qo‘mita va yadrosiz zona — xavfsizlik tashabbuslari; diplomatik aloqa o‘rnatish — siyosiy qadam, ijtimoiy-iqtisodiy yordam emas.",
  ms="manba")
N(88, 5, "Manba tahlili", [50, 32, 43], "baholash", "132–135",
  "«O‘zbekiston Amudaryo va Sirdaryoning tabiiy oqimiga, atrof-muhitga... qanday ta’sir etishi mumkinligini aniqlash maqsadida BMT shafeligida xolis xalqaro tekshiruvdan o‘tkazilishi kerak, deb hisobladi». Parcha O‘zbekiston tashqi siyosatining qaysi umumiy yondashuvini aks ettiradi?",
  ["Mintaqaviy muammolarni BMT ishtirokida, xalqaro mexanizmlar orqali hal etish",
   "Suv masalasini qo‘shnilar bilan faqat ikki tomonlama, vositachisiz hal etish",
   "Qo‘shni davlatlardagi barcha GES qurilishini xalqaro sanksiya bilan to‘xtatish",
   "Transchegaraviy daryolar masalasini O‘zbekistonning ichki ishi deb e’lon qilish"],
  "Parchada GES masalasini BMT shafeligida, xolis xalqaro tekshiruv orqali aniqlash talab qilinadi. Xuddi shu yondashuv afg‘on muammosida («6+2» va 1999-yilgi anjuman BMT shafeligida) va Orol muammosida (BMT shafeligida xalqaro ko‘mak) ham ko‘rinadi. Demak, bu O‘zbekistonning mintaqaviy muammolarni xalqaro mexanizmlar orqali hal etish siyosatining bir qismi.",
  "Parchada vositachisiz yo‘l emas, BMT shafeligi talab qilingan; sanksiya yoki «ichki ish» degan g‘oyalar darslikda yo‘q va transchegaraviy daryo tushunchasiga zid.",
  ms="manba")
N(98, 5, "Manba tahlili", [45, 54, 48], "baholash", "134–135",
  "2010-yilgi konferensiya nomi: «O‘rta Osiyoning transchegaraviy ekologik muammolari: ularni hal etishda xalqaro huquq mexanizmlarini qo‘llash». Nom va «transchegaraviy» atamasi ma’nosidan qaysi xulosa kelib chiqadi?",
  ["Bir necha davlatdan o‘tuvchi daryolar muammosi xalqaro huquq asosida hal etilishi kerak",
   "Konferensiya faqat O‘zbekistonning ichki daryolarini muhofaza qilishga bag‘ishlangan",
   "Transchegaraviy muammolarni har bir davlat faqat o‘z milliy qonunlari bilan hal etadi",
   "Konferensiya Orol dengizini barcha davlatlarga tegishli xalqaro hudud deb e’lon qildi"],
  "Transchegaraviy — bir necha davlat hududidan o‘tuvchi; bunday daryolar bir davlatga tegishli emas. Konferensiya nomida yechim sifatida xalqaro huquq mexanizmlari ko‘rsatilgan. Karimov shu konferensiyada daryolardan foydalanishda adolat tamoyiliga rioya etish zarurligini aytgan. Xulosa: umumiy daryolar muammosi xalqaro huquq asosida, adolatli hal etilishi kerak.",
  "«Ichki daryolar» va «faqat o‘z qonunlari» atamaning ma’nosiga zid; Orolni xalqaro hudud deb e’lon qilish haqida darslikda gap yo‘q.",
  ms="manba")
N(94, 5, "Manba tahlili", [53, 52, 51], "baholash", "135",
  "«O‘zbekiston Rog‘un GES qurilishiga qarshi emasligi, faqat bu jarayonda O‘zbekiston milliy manfaatlari ham hisobga olinishi lozimligini ma’lum qildi» (2017-yil yozi). Buni I. Karimov davridagi pozitsiya bilan solishtirsak, qaysi xulosa to‘g‘ri?",
  ["Qat’iy qarshilik shartli rozilikka o‘zgardi, milliy manfaat himoyasi esa saqlandi",
   "O‘zbekiston suv manfaatlaridan voz kechib, loyihani so‘zsiz qo‘llab-quvvatladi",
   "Pozitsiya o‘zgarmadi: O‘zbekiston avvalgidek qurilishni to‘xtatishni talab qildi",
   "O‘zbekiston Rog‘un o‘rniga endi Qambarota GESiga qarshi chiqa boshladi"],
  "Karimov davrida O‘zbekiston Rog‘un qurilishiga qat’iy qarshi chiqqan va suv kamayishi, to‘g‘on buzilishi xavfidan ogohlantirgan. 2017-yilgi bayonotda «qarshi emas» deyilgan, ammo «milliy manfaatlar hisobga olinishi lozim» degan shart qo‘yilgan. Demak, pozitsiya yumshagan, biroq suv xavfsizligi bilan bog‘liq manfaatlar himoyasi saqlangan.",
  "Parchada «faqat... milliy manfaatlar hisobga olinishi lozim» degan shart bor, shuning uchun so‘zsiz qo‘llab-quvvatlash ham, o‘zgarmagan qarshilik ham noto‘g‘ri; Qambarota haqida bunday bayonot darslikda yo‘q.",
  ms="manba")
# --- kop_faktli (5)
N(97, 5, "Grafik/jadval", [4, 19, 9, 7, 47], "baholash", "129, 131, 134",
  "Jadvalda BMT Bosh Assambleyasi minbaridan ilgari surilgan ayrim tashabbuslar berilgan. Jadval ma’lumotlariga ko‘ra qaysi xulosa noto‘g‘ri?",
  ["BMT tuzilmasini isloh qilish takliflari faqat 2017-yilgi nutqda ilgari surilgan",
   "Afg‘oniston masalasi 1995 va 2017-yilgi nutqlarda ko‘tarilgan",
   "Orol muammosi ham I. Karimov, ham Sh. Mirziyoyev nutqlarida tilga olingan",
   "Yoshlar huquqlariga oid hujjat taklifi 72-sessiyada ilgari surilgan"],
  "Jadvalga ko‘ra, Xavfsizlik Kengashi tarkibini kengaytirish va Bosh kotib vakolatlarini oshirish — BMT tuzilmasiga oid takliflar 2000-yilda, 55-sessiyada ilgari surilgan; 2017-yilgi nutqda bunday taklif yo‘q. Afg‘oniston 1995 va 2017-yil qatorlarida, Orol 1993, 1995, 2013 va 2017-yil qatorlarida uchraydi. Shuning uchun faqat birinchi xulosa jadvalga zid.",
  "Afg‘oniston, Orol va yoshlar konvensiyasi haqidagi xulosalar jadvaldagi qatorlar bilan tasdiqlanadi.",
  ms="kop_faktli",
  rasm={"tur": "jadval", "ustunlar": ["Sessiya (yil)", "Tashabbuslar"],
        "qatorlar": [["48 (1993)", "Yadro qurolidan xoli zona; Orol bo‘yicha BMT maxsus komissiyasi"],
                     ["50 (1995)", "Afg‘onistonda tashqi aralashuvni bartaraf etish; Orolni qutqarishga ko‘mak"],
                     ["55 (2000)", "XK doimiy a’zolariga Germaniya va Yaponiya; Bosh kotib vakolatlarini kengaytirish"],
                     ["68 (2013)", "Orol dasturi — sessiyaning rasmiy hujjati"],
                     ["72 (2017)", "Yoshlar huquqlari konvensiyasi; suv resurslari va Orol; Afg‘onistonda ma’rifiy yo‘llar"]]})
N(92, 5, "Qo‘llash", [32, 34, 36, 30], "baholash", "132–133",
  "Faktlar: 1997-yilda «6+2» tashabbusi ilgari surildi; 1999-yilda Toshkent anjumani o‘tdi; 2010-yilda Afg‘onistondagi birinchi zamonaviy temir yo‘l ishga tushdi; 2017-yilda 16 hujjat imzolandi. Bu faktlar asosida qaysi xulosa asosli?",
  ["Siyosiy-diplomatik tashabbuslar amaliy iqtisodiy hamkorlik bilan mustahkamlab borilgan",
   "O‘zbekiston Afg‘onistonda barqarorlikka faqat harbiy yo‘l bilan erishishga intilgan",
   "Afg‘oniston bilan hamkorlik 1999-yildan keyin butunlay to‘xtab qolgan",
   "O‘zbekiston afg‘on masalasini BMTdan tashqarida, yakka o‘zi hal qilishga uringan"],
  "1997 va 1999-yil voqealari — siyosiy-diplomatik tashabbuslar (BMT shafeligida muloqot va muzokara). 2010-yildagi temir yo‘l — amaliy iqtisodiy qadam, 2017-yildagi 16 hujjat esa hamkorlikning davom etganini ko‘rsatadi. Darslik ham O‘zbekiston taklif va g‘oyalarini amaliy ishlar bilan mustahkamlab borganini ta’kidlaydi.",
  "Faktlar orasida harbiy choralar yo‘q; 2010 va 2017-yil voqealari hamkorlik to‘xtamaganini ko‘rsatadi; «6+2» va Toshkent anjumani BMT shafeligida bo‘lgan.",
  ms="kop_faktli")
N(96, 5, "Qo‘llash", [23, 26, 28], "baholash", "131–132",
  "1994-yilda Mirzo Ulug‘bek haftaligi, 1996-yilda Amir Temurga bag‘ishlangan anjuman, 1997-yilda Buxoro va Xivaning 2500 yilligi nishonlandi. Bu faktlar asosidagi qaysi xulosa to‘g‘ri?",
  ["Tadbirlar Parijda o‘tib, milliy merosni jahon hamjamiyatiga tanitishga xizmat qilgan",
   "Tadbirlar Samarqandda o‘tib, Markaziy Osiyo institutining ochilishiga bag‘ishlangan",
   "Tadbirlar Toshkentda o‘tib, YuNESKOga a’zolikka qabul marosimi bilan bog‘langan",
   "Tadbirlar Nyu-Yorkda o‘tib, BMTning 50 yilligi dasturiga kiritilgan"],
  "Darslikka ko‘ra, Ulug‘bek haftaligi 1994-yil oktabrda Parijda, Temur anjumani 1996-yil oktabrda Parijda, Buxoro va Xiva yubileyi 1997-yilda Parijda o‘tkazilgan. Uchala tadbir YuNESKO qarorgohida, xalqaro miqyosda o‘tib, o‘zbek xalqining tarixiy-madaniy merosini dunyoga tanitgan.",
  "Samarqand instituti 1995-yilda ochilgan alohida voqea; a’zolik marosimi Toshkentda emas, Parijda bo‘lgan; Nyu-York va BMTning 50 yilligi Karimovning 1995-yilgi nutqiga tegishli.",
  ms="kop_faktli")
N(95, 5, "Qo‘llash", [43, 47, 44, 46], "baholash", "133–134",
  "Orolga oid faktlar: 1) 1993-yilda besh davlat OQXJni tuzdi; 2) 1993 va 1995-yillarda BA minbaridan ko‘mak so‘raldi; 3) 2013-yilda Amudaryo deltasi loyihalarini moliyalash rejasi tasdiqlandi; 4) Orol dasturi BA 68-sessiyasi hujjati bo‘ldi. Qaysilari muammo BMT minbariga chiqqanini ko‘rsatadi?",
  ["2 va 4", "1 va 3", "1 va 2", "3 va 4"],
  "BMT Bosh Assambleyasi bilan bevosita bog‘liq faktlar: 48 va 50-sessiyalardagi chaqiriqlar hamda 68-sessiyaning rasmiy hujjatiga aylangan Orol dasturi. OQXJ — mintaqa davlatlarining o‘zi tuzgan jamg‘arma, Amudaryo deltasi loyihalarini moliyalash rejasi esa amaliy chora. Demak, muammoning BMT minbariga olib chiqilganini 2 va 4-faktlar ko‘rsatadi.",
  "1-fakt mintaqaviy darajadagi qadam, 3-fakt amaliy moliyalash rejasi; ularni o‘z ichiga olgan juftliklar BMT minbari bilan bog‘lanmaydi.",
  ms="kop_faktli")
N(93, 5, "Qo‘llash", [12, 13, 19], "baholash", "130–131",
  "Faktlar: 2002-yilda Kofe Anan, 2010-yilda Pan Gi Mun, 2017-yilda Antoniu Guterrish O‘zbekistonga keldi; Guterrish Orolbo‘yi vaziyati bilan tanishdi; Sh. Mirziyoyev 72-sessiyada Orol dengizi xaritasini namoyish qildi. Qaysi xulosa asosli?",
  ["Tashriflar mamlakat obro‘si ortganini, Orol esa doimiy kun tartibida qolganini ko‘rsatadi",
   "Tashriflar faqat Afg‘oniston masalasiga bag‘ishlangan bo‘lib, Orol bilan bog‘liq emas",
   "BMT Bosh kotiblari faqat I. Karimov prezidentligi davrida O‘zbekistonga kelgan",
   "Orol masalasi 2017-yildan keyin BMT kun tartibidan chiqarib tashlangan"],
  "Darslik Bosh kotiblar tashriflarini O‘zbekistonning xalqaro hamjamiyatdagi o‘rni mustahkamlanib, obro‘si ortganining dalili deb baholaydi. Guterrishning 2017-yilda Orolbo‘yiga borishi va Mirziyoyevning shu yili BMT minbaridan Orol xaritasini ko‘rsatishi Orol muammosi yangi davrda ham BMT bilan munosabatlarning markazida qolganini ko‘rsatadi.",
  "Guterrish Orolbo‘yiga borgan, demak tashriflar Orol bilan bog‘liq; 2017-yilgi tashrif Sh. Mirziyoyev davriga to‘g‘ri keladi; 2017-yilda Orol aksincha BMT minbarida yana ko‘tarilgan.",
  ms="kop_faktli")
# --- sabab_oqibat (4)
N(100, 5, "Sabab-oqibat", [32, 30, 33], "tahlil", "132–133",
  "Zanjirni to‘ldiring: 1997-yilda «6+2» guruhi tashabbusi → O‘zbekiston, AQSh va Afg‘onistonda qurolli to‘qnashuv ishtirokchilari bilan maxsus muzokaralar → ?",
  ["1999-yilda Toshkentda nifoqlashgan kuchlar ilk bor bir muzokara davrasiga yig‘ildi",
   "2010-yilda «Termiz – Hayraton – Mozori Sharif» temir yo‘li ishga tushirildi",
   "1995-yilda Toshkentda xavfsizlik bo‘yicha kengash-seminar o‘tkazildi",
   "2001-yilda XK ning terrorizmga qarshi qo‘mitasi ta’sis etildi"],
  "Tashabbusni amalga oshirish uchun siyosiy-diplomatik choralar ko‘rildi, uch mamlakatda urushayotgan tomonlar bilan maxsus muzokaralar olib borildi. Natijada 1999-yilda Toshkentda BMT shafeligida «6+2» anjumani o‘tkazilib, afg‘on kuchlari ilk bor bir davraga jamlandi. Zanjirning mantiqiy yakuni aynan shu anjuman.",
  "1995-yilgi seminar tashabbusdan oldin bo‘lgan; temir yo‘l — amaliy iqtisodiy qadam, XK qo‘mitasi — terrorizmga oid tashabbus; ular muzokaralarning bevosita natijasi emas.",
  ms="sabab_oqibat")
N(82, 5, "Sabab-oqibat", [9, 10, 8], "tahlil", "129–130",
  "2000-yilda I. Karimov global va mintaqaviy tahdidlarga munosabat bildirishda tezkorlikni oshirish uchun BMT tuzilmalarini kuchaytirishni taklif qildi. Qaysi voqeani shu g‘oyaning amaliy davomi deb hisoblash mumkin?",
  ["2001-yilda XK huzurida terrorizmga qarshi kurash maxsus qo‘mitasining ta’sis etilishi",
   "2002-yilda BMT Bosh kotibi Kofe Ananning O‘zbekistonga tashrif buyurishi",
   "1999-yilda Toshkentda «6+2» guruhining xalqaro anjumani o‘tkazilishi",
   "2013-yilda Orol dasturining BA 68-sessiyasi hujjati sifatida ilgari surilishi"],
  "«Ming yillik sammit»da Bosh kotib vakolatlarini kengaytirish va BMTning global muammolarni hal etishdagi o‘rnini oshirish taklif qilingan. Bir yildan so‘ng, 2001-yilda, O‘zbekiston Prezidenti tashabbusi bilan XK da terrorizmga qarshi maxsus qo‘mita tuzildi — bu global tahdidga qarshi BMT tuzilmasini kuchaytirishning bevosita amaliy ifodasi.",
  "1999-yilgi anjuman sammitdan oldin bo‘lgan, shuning uchun davomi bo‘la olmaydi; Bosh kotib tashrifi va Orol dasturi BMT tuzilmasini kuchaytirish bilan bog‘liq emas.",
  ms="sabab_oqibat")
N(84, 5, "Sabab-oqibat", [41, 43, 47], "tahlil", "133–134",
  "Orol muammosiga oid sabab–jarayon–natija zanjiri qaysi qatorda to‘g‘ri tiklangan?",
  ["Fojia xavfsizlikka tahdid → BMT minbaridan ko‘mak so‘raldi → 2013-yilda Orol dasturi BA hujjati bo‘ldi",
   "2013-yilda Orol dasturi BA hujjati bo‘ldi → fojia global xavf deb tan olindi → 1993-yilda ko‘mak so‘raldi",
   "Rog‘un GESi qurib bitkazildi → Orol fojiasi boshlandi → 1993-yilda besh davlat OQXJni tuzdi",
   "BMT minbaridan ko‘mak so‘raldi → Orol fojiasi boshlandi → OQXJ faoliyati to‘xtatib qo‘yildi"],
  "Darslikka ko‘ra, 1990-yillardan Orol fojiasi mintaqaviy va global xavfsizlik bilan bog‘liq muammo sifatida qaraldi (sabab). Shu bois Karimov 1993 va 1995-yillarda BA minbaridan ko‘mak so‘radi (jarayon). Natijada 2013-yilda Orol dasturi BA 68-sessiyasining rasmiy hujjati sifatida ilgari surildi. Boshqa qatorlarda vaqt tartibi buzilgan yoki darslikda yo‘q voqealar keltirilgan.",
  "Ikkinchi qatorda xronologiya teskari; Rog‘un GESi darslikda qurib bitkazilgan deb aytilmagan; OQXJ faoliyati to‘xtatilgani haqida darslikda gap yo‘q.",
  ms="sabab_oqibat")
N(83, 5, "Sabab-oqibat", [7, 31, 30], "tahlil", "129, 132",
  "I. Karimov 1995-yilda afg‘on keskinligini hal etish kaliti tashqi kuchlar aralashuvini bartaraf etishda deb hisoblagan. 1997-yilgi «6+2» tashabbusi shu g‘oyaning mantiqiy davomi ekanini qaysi dalil ko‘rsatadi?",
  ["Guruhga Afg‘onistonga qo‘shni davlatlar hamda AQSh va Rossiya jamlangan",
   "Guruhga faqat Afg‘oniston ichidagi siyosiy kuchlar kiritilgan",
   "Guruh Orolni qutqarish jamg‘armasi a’zolaridan tuzilgan",
   "Guruh BMT ishtirokisiz, faqat O‘zbekiston vositachiligida ishlagan"],
  "Agar keskinlikning kaliti tashqi aralashuvni bartaraf etish bo‘lsa, yechim Afg‘oniston ishlariga ta’sir ko‘rsata oladigan tashqi tomonlarni bir muloqot maydoniga yig‘ishni talab qiladi. «6+2» guruhiga aynan Afg‘onistonga qo‘shni olti davlat hamda AQSh va Rossiya kiritilib, BMT shafeligida muzokara yo‘li tanlangan. Shu tarkib 1995-yilgi g‘oyaning amaliy davomi ekanini ko‘rsatadi.",
  "Guruh tarkibi ichki kuchlardan emas, davlatlardan iborat; OQXJ a’zolari boshqa (Qozog‘iston va Qirg‘iziston bor, Eron va Xitoy yo‘q); guruh BMT shafeligida ishlashi ko‘zda tutilgan.",
  ms="sabab_oqibat")
# --- xronologik (3)
N(51, 5, "Xronologiya", [38, 36, 37], "tahlil", "133",
  "Afg‘oniston bilan diplomatik aloqalar 1992-yilda o‘rnatilgan bo‘lsa-da, darslikka ko‘ra hamkorlik 2016-yilga kelib izchil rivojlana boshladi. Quyidagilardan qaysilari shu jarayonning keyingi bosqichiga tegishli?",
  ["Maxsus vakil tayinlanishi va Ashraf G‘ani tashrifi",
   "«6+2» guruhi tashabbusi va Toshkentdagi xalqaro anjuman",
   "Temir yo‘lning ishga tushishi va Pan Gi Mun tashrifi",
   "Nyu-Yorkdagi nutq va Toshkent kengash-seminari"],
  "Hamkorlik 2016-yildan izchil rivojlana boshlagan bo‘lsa, uning keyingi bosqichi 2016-yildan keyingi voqealarda ko‘rinadi: 2017-yil yanvarda maxsus vakil tayinlandi, 2017-yil 4-dekabrda Ashraf G‘ani rasmiy tashrif bilan keldi va 16 hujjat imzolandi. Qolgan juftliklar 1995, 1997–1999 va 2010-yillarga, ya’ni 2016-yildan oldingi davrga tegishli.",
  "«6+2» (1997, 1999), temir yo‘l va Pan Gi Mun tashrifi (2010), Nyu-York nutqi va kengash-seminar (1995) — 2016-yildan oldingi voqealar.",
  ms="xronologik")
N(29, 5, "Xronologiya", [23, 25, 6, 7, 26], "tahlil", "129, 131–132",
  "Voqealarni xronologik tartibda joylashtiring: 1) Parijda Ulug‘bek haftaligi; 2) Toshkent kengash-seminari; 3) Samarqanddagi institutning ochilishi; 4) Nyu-Yorkda BMTning 50 yilligidagi nutq; 5) Parijda Amir Temur anjumani.",
  ["1, 3, 2, 4, 5", "1, 2, 3, 4, 5", "3, 1, 2, 4, 5", "1, 3, 4, 2, 5"],
  "Ulug‘bek haftaligi — 1994-yil oktabr. 1995-yildagi uch voqeani oylar ajratadi: institut — iyul, kengash-seminar — sentabr, Nyu-York nutqi — 24-oktabr. Temur anjumani — 1996-yil oktabr. Demak, tartib: 1, 3, 2, 4, 5. Savol BMT va YuNESKO yo‘nalishlarini bitta vaqt chizig‘iga joylashtirishni talab qiladi.",
  "Seminarni institutdan oldin yoki Nyu-York nutqidan keyin qo‘yish 1995-yildagi oylar tartibini buzadi; institut 1994-yildagi haftalikdan oldin bo‘lmagan.",
  ms="xronologik")
N(28, 5, "Xronologiya", [8, 32, 47, 34, 13], "tahlil", "129–130, 133–134",
  "Quyidagi voqealardan qaysi biri «Ming yillik sammit» bilan Sh. Mirziyoyevning BMT Bosh Assambleyasidagi ilk nutqi oralig‘ida sodir bo‘lmagan?",
  ["Toshkentda «6+2» guruhining xalqaro anjumani",
   "Orol dasturining BA 68-sessiyasida ilgari surilishi",
   "«Termiz – Hayraton – Mozori Sharif» temir yo‘lining ishga tushishi",
   "Antoniu Guterrishning Samarqandga tashrifi"],
  "Oraliq 2000-yildan (55-sessiya) 2017-yil 19-sentabrgacha. Orol dasturi (2013), temir yo‘l (2010) va Guterrish tashrifi (2017-yil iyun) shu oraliqqa tushadi. Toshkent «6+2» anjumani esa 1999-yilda, ya’ni sammitdan oldin o‘tgan. Eng nozik joy — Guterrish tashrifi: u 2017-yilda bo‘lsa ham, iyunda, ya’ni sentabrdagi nutqdan oldin.",
  "2013, 2010 va 2017-yil iyunidagi voqealar 2000-yil bilan 2017-yil sentabr oralig‘ida joylashgan.",
  ms="xronologik")
# --- ziddiyat (3)
N(71, 5, "Taqqoslash", [1, 3, 4, 5], "baholash", "129",
  "O‘quvchi fikri: «I. Karimov BA 48-sessiyasida ilk bor ma’ruza qilib, Markaziy Osiyoni yadro qurolidan xoli zona deb e’lon qilishni taklif etdi; shu yili Toshkentda BMT vakolatxonasi ochildi va O‘zbekiston BMTga qabul qilindi». Fikrdagi xato qaysi?",
  ["O‘zbekiston BMTga 1993-yilda emas, 1992-yil 2-martda qabul qilingan",
   "Ilk ma’ruza 48-sessiyada emas, 55-sessiyada bo‘lgan",
   "Yadrosiz zona taklifi 1993-yilda emas, 2017-yilda ilgari surilgan",
   "BMT vakolatxonasi Toshkentda emas, Samarqandda ochilgan"],
  "Fikrdagi uch ma’lumot to‘g‘ri: ilk ma’ruza 1993-yil 28-sentabrda 48-sessiyada bo‘lgan, unda yadrosiz zona taklif qilingan, 1993-yil oktabrda Toshkentda BMT vakolatxonasi ish boshlagan. Ammo «shu yili BMTga qabul qilindi» degan qism noto‘g‘ri: O‘zbekiston 1992-yil 2-martda qabul qilingan. Bundan tashqari, BMTga a’zo bo‘lmasdan BA minbarida so‘zlash va vakolatxona ochish mumkin emasligi ham bu xatoni ko‘rsatadi.",
  "48-sessiya, 1993-yildagi yadrosiz zona taklifi va Toshkentdagi vakolatxona darslikka mos; ularni «tuzatish» to‘g‘ri ma’lumotni buzadi.",
  ms="ziddiyat")
N(33, 5, "Taqqoslash", [49, 52], "baholash", "134–135",
  "Fikr: «Qirg‘iziston Amudaryo yuqorisida Rog‘un, Tojikiston esa Sirdaryo yuqorisida Qambarota GESini qurmoqchi; I. Karimov davrida O‘zbekiston bu loyihalarni qo‘llab-quvvatlagan». Fikrdagi xatolar qaysi qatorda to‘liq ko‘rsatilgan?",
  ["Davlatlar almashtirilgan, Karimov davridagi pozitsiya ham noto‘g‘ri",
   "Faqat daryolar o‘rni almashtirilgan, pozitsiya to‘g‘ri berilgan",
   "Faqat Karimov davridagi pozitsiya noto‘g‘ri, qolgani to‘g‘ri berilgan",
   "Davlatlar ham, daryolar ham almashtirilgan, pozitsiya to‘g‘ri berilgan"],
  "Darslikka ko‘ra, Rog‘un — Amudaryo yuqorisida, Tojikiston loyihasi; Qambarota — Sirdaryo yuqorisida, Qirg‘iziston loyihasi. Fikrda daryolar to‘g‘ri, lekin davlatlar almashtirilgan. Bundan tashqari, Karimov davrida O‘zbekiston Rog‘un qurilishiga qat’iy qarshi chiqqan. Demak, ikki xato bor: davlatlar va pozitsiya.",
  "Daryolar fikrda to‘g‘ri berilgan, shuning uchun «daryolar almashtirilgan» degan javoblar noto‘g‘ri; faqat pozitsiyani ko‘rsatish xatolarni to‘liq qamramaydi.",
  ms="ziddiyat")
N(48, 5, "Taqqoslash", [23, 22, 26], "baholash", "131–132",
  "Fikr: «1993-yil 29-oktabrda O‘zbekiston YuNESKOga a’zo bo‘ldi; shu kuni Amir Temur tavalludining 660 yilligi YuNESKO dasturiga kiritildi va 1994-yil oktabrda Parijda Temur haftaligi o‘tdi». Qaysi tuzatish to‘g‘ri?",
  ["Yubiley ham, haftalik ham Temurga emas, Mirzo Ulug‘bekka (600 yillik) tegishli",
   "A’zolik 1992-yil 2-martda bo‘lgan, fikrning qolgan qismi to‘g‘ri",
   "Haftalik Parijda emas, Samarqandda o‘tgan, fikrning qolgan qismi to‘g‘ri",
   "Temur yubileyi to‘g‘ri berilgan, faqat haftalik 1996-yilda o‘tgan"],
  "A’zolik sanasi (1993-yil 29-oktabr) to‘g‘ri. Ammo o‘sha kuni YuNESKO dasturiga Mirzo Ulug‘bek tavalludining 600 yilligi kiritilgan va 1994-yil oktabrda Parijda Ulug‘bek haftaligi o‘tgan. Amir Temurning 660 yilligi esa keyinroq, 1996-yil oktabrda Parijdagi anjuman bilan nishonlangan. Fikrda ikki yubiley aralashtirilgan.",
  "1992-yil 2-mart — BMTga qabul sanasi; haftalik Parijda o‘tgan; Temur yubileyi dasturga a’zolik kuni kiritilmagan.",
  ms="ziddiyat")

assert len(OUT) == 100, len(OUT)
json.dump(OUT, open(f"{D}/yakuniy_xom.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
import collections
print(collections.Counter(t["daraja"] for t in OUT))
print(collections.Counter(t.get("ms_turi") for t in OUT if t["daraja"] == 5))
ids = collections.Counter(t["asl_id"] for t in OUT); print([k for k, v in ids.items() if v > 1])
