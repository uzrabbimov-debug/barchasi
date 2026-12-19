# 09-mavzu: yakuniy_xom.json (100 ta) — saqlangan/tahrirlangan/ko‘chirilgan asl savollar + yangi savollar
import json
D = "/opt/claude-navbat/ish/5/ish_mat/09"
asl = {t["asl_id"]: t for t in json.load(open(f"{D}/asl.json", encoding="utf-8"))["testlar"]}
xar = json.load(open(f"{D}/xarita.json", encoding="utf-8"))
NOM = {e["id"]: e["nom"] for e in xar["elementlar"]}
def eid(n): return f"E09-{n:02d}"
OUT = []

def A(n, daraja, tur, be, kog, bet, holat, izoh, dizoh, ms=None, **ov):
    a = asl[f"trd_11_009#{n:03d}"]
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
         "asl_id": f"trd_11_009#{n:03d}"}
    if rasm: t["rasm"] = rasm
    OUT.append(t)

# ============================ 1-DARAJA ============================
A(1, 1, "Tushuncha", [1], "eslash", "61", "tahrirlandi",
  "Darslik millatlararo totuvlik g‘oyasini Yer yuzidagi barcha etnik guruhlarning teng huquqlilik, o‘zaro hurmat va hamkorlik asosida tinch-totuv yashash g‘oyasi deb ta’riflaydi.",
  "Bir millat an’analarini boshqalarga joriy etish, yagona madaniyatga qo‘shilib ketish yoki faqat davlat tilini bilganlarning birga yashashi — teng huquqlilik va hurmat tamoyiliga zid.",
  savol="Darslikka ko‘ra, millatlararo totuvlik g‘oyasi nimani anglatadi?",
  A="Ko‘pchilikni tashkil etgan millat an’analarining boshqa xalqlarga joriy etilishini",
  C="Barcha millat va elatlarning yagona madaniyat va tilga qo‘shilib ketishini",
  D="Faqat davlat tilini bilgan millat vakillarining birgalikda yashashini")
A(2, 1, "Fakt", [5], "eslash", "61", "saqlandi",
  "Konstitutsiyaning 8-moddasida «O‘zbekiston xalqini millatidan qat’i nazar, O‘zbekiston Respublikasining fuqarolari tashkil etadi» degan qoida belgilangan.",
  "4-modda tillar, urf-odat va an’analar hurmati haqida; 12- va 18-moddalar bu mavzuda tilga olinmaydi.")
A(3, 1, "Fakt", [10], "eslash", "61–62", "saqlandi",
  "4-moddaga ko‘ra, davlat o‘z hududidagi barcha millat va elatlarning tillari, urf-odatlari va an’analari hurmat qilinishini ta’minlaydi, ularning rivojiga sharoit yaratadi.",
  "8-modda O‘zbekiston xalqini millatidan qat’i nazar fuqarolar tashkil etishi haqida; 6- va 14-moddalar mavzuda keltirilmagan.")
A(4, 1, "Fakt", [9], "eslash", "61", "saqlandi",
  "Darslikka ko‘ra, O‘zbekiston hududida o‘z madaniyati va an’analariga ega 130 dan ortiq millat va elat vakillari yashaydi.",
  "100, 80 va 150 raqamlari darslikda millatlar soni sifatida keltirilmagan; 138 — MMMlar soni bilan adashtirmaslik kerak.")
A(5, 1, "Fakt", [17], "eslash", "61–62", "tahrirlandi",
  "Darslikning «Yodda tuting!» blokiga ko‘ra, 1992-yilda 10 ta bo‘lgan milliy-madaniy markazlar soni darslik yozilgan paytga kelib 138 taga yetgan.",
  "130 — millat va elatlar soni, 10 — 1992-yildagi MMMlar soni, 118 esa darslikda uchramaydi.",
  savol="Darslikka ko‘ra (2018-yil holati), O‘zbekistonda nechta milliy-madaniy markaz faoliyat yuritmoqda?",
  D="118 ta")
A(6, 1, "Fakt", [14], "eslash", "62", "saqlandi",
  "Dastlabki milliy-madaniy markazlarni 1989-yilda koreyslar, qozoqlar, yahudiylar va armanlar respublika viloyatlarida tashkil etgan.",
  "1992 — Baynalmilal markaz tuzilgan va 10 ta MMM ishlagan yil; 1991 — mustaqillik yili; 1995 — YuNESKO deklaratsiyasi yili.")
A(7, 1, "Fakt", [16], "eslash", "62", "saqlandi",
  "Darslikka ko‘ra, 1992-yilda O‘zbekistonda 10 ta milliy-madaniy markaz ish olib borgan.",
  "138 — keyingi (2018) holat; 4 — 1989-yilda markaz tuzgan xalqlar soni bilan adashish; 30 darslikda yo‘q.")
A(8, 1, "Fakt", [18], "eslash", "62", "tahrirlandi",
  "Darslikning «Yodda tuting!» blokida O‘zbekiston aholisining 80 % ini o‘zbeklar tashkil etishi ko‘rsatilgan.",
  "77,7 %, 71 % va 85 % darslikda keltirilmagan raqamlar.",
  savol="Darslikka ko‘ra, O‘zbekiston aholisining qancha foizini o‘zbeklar tashkil etadi?")
A(10, 1, "Fakt", [21], "eslash", "62", "saqlandi",
  "Respublika Baynalmilal madaniyat markazi 1992-yilda tashkil etilgan va milliy-madaniy markazlar faoliyatini muvofiqlashtirib kelgan.",
  "1989 — dastlabki MMMlar yili, 1995 — YuNESKO deklaratsiyasi, 2017 — markaz negizida qo‘mita tuzilgan yil.")
A(11, 1, "Fakt", [24], "eslash", "63", "saqlandi",
  "YuNESKO Bosh konferensiyasining 30-sessiyasi (1999) 21-fevralni Xalqaro ona tili kuni deb e’lon qilgan.",
  "9-may — Xotira va qadrlash kuni, 8-dekabr — Konstitutsiya qabul qilingan kun, 16-noyabr — Xalqaro bag‘rikenglik kuni.")
A(13, 1, "Fakt", [27], "eslash", "63", "saqlandi",
  "Darslikka ko‘ra, YuNESKO 1995-yil Parijda «Bag‘rikenglik tamoyillari deklaratsiyasi»ni qabul qilgan.",
  "1999 — Xalqaro ona tili kuni e’lon qilingan yil; 1992 — Baynalmilal markaz tuzilgan yil; Nyu-York va Jeneva darslikda tilga olinmaydi.")
A(14, 1, "Fakt", [28], "eslash", "63", "saqlandi",
  "Birlashgan Millatlar Tashkiloti har yilning 16-noyabrini «Xalqaro bag‘rikenglik kuni» deb e’lon qilgan.",
  "21-fevral — Xalqaro ona tili kuni, 9-may — Xotira va qadrlash kuni, 8-dekabr — Konstitutsiya qabul qilingan kun.")
A(15, 1, "Fakt", [35], "eslash", "64", "saqlandi",
  "O‘zbekistonda ta’lim 7 tilda: o‘zbek, qoraqalpoq, rus, qozoq, turkman, tojik va qirg‘iz tillarida olib boriladi.",
  "12 — teleradio tillari soni, 10 — gazeta-jurnallar chop etiladigan tillarning quyi chegarasi, 5 darslikda yo‘q.")
A(16, 1, "Fakt", [36], "eslash", "64", "saqlandi",
  "Darslikka ko‘ra, teleradio ko‘rsatuv va eshittirishlar 12 tilda efirga uzatilmoqda.",
  "7 — ta’lim tillari soni, 10 dan ortiq — gazeta va jurnallar tillari; 15 darslikda keltirilmagan.")
A(17, 1, "Fakt", [40], "eslash", "64", "tahrirlandi",
  "«Millatlararo munosabatlar va xorijiy mamlakatlar bilan do‘stlik aloqalarini yanada takomillashtirish chora-tadbirlari to‘g‘risida»gi farmon 2017-yil 19-mayda qabul qilingan.",
  "2017-yil 9-may — Xotira va qadrlash kuni bilan adashish; 2018-yil — haykal maydonga qaytarilgan yil; 2021-yil — Harakatlar strategiyasining tugash yili.",
  savol="«Millatlararo munosabatlar va xorijiy mamlakatlar bilan do‘stlik aloqalarini yanada takomillashtirish chora-tadbirlari to‘g‘risida»gi Prezident farmoni qachon qabul qilingan?")
A(18, 1, "Fakt", [41], "eslash", "64", "tahrirlandi",
  "2017-yil 19-may farmoniga muvofiq Millatlararo munosabatlar va xorijiy mamlakatlar bilan do‘stlik aloqalari qo‘mitasi Respublika Baynalmilal madaniyat markazi negizida tashkil etildi.",
  "Koreys MMM — dastlabki markazlardan biri; do‘stlik jamiyatlari va ijodiy uyushmalar qo‘mita hamkorlik qiladigan tuzilmalar, uning negizi emas.",
  savol="Farmonga muvofiq Millatlararo munosabatlar va xorijiy mamlakatlar bilan do‘stlik aloqalari qo‘mitasi qaysi tashkilot negizida tuzildi?",
  A="Koreys milliy-madaniy markazi", B="Ijodiy uyushmalar kengashi", C="Respublika Baynalmilal madaniyat markazi",
  D="Do‘stlik jamiyatlari uyushmasi")
A(19, 1, "Fakt", [6], "eslash", "61", "tahrirlandi",
  "Darslikka ko‘ra, O‘zbekistonda ruslarning «Maslennitsa» bayrami nishonlanadi.",
  "«Sabanto‘y» — tatarlar, «Sayil» — uyg‘urlar, «Soller» — koreyslar bayrami.",
  savol="Darslikka ko‘ra, O‘zbekistonda ruslarning qaysi bayrami nishonlanadi?")
A(20, 1, "Fakt", [32], "eslash", "63", "saqlandi",
  "Darslikka ko‘ra, 9-may — Xotira va qadrlash kuni; bu tadbirlarda turli millat va elat vakillari faol qatnashadi.",
  "8-dekabr — Konstitutsiya qabul qilingan kun, 8-mart — Xotin-qizlar kuni, 21-fevral — Xalqaro ona tili kuni.")
A(82, 1, "Fakt", [7, 6], "eslash", "61", "ko‘chirildi",
  "«Ovol – tano» — koreyslar bayrami; xitoylarning yangi yili «Chunuze» deb ataladi. Shuning uchun xitoylarga «Ovol – tano»ni nisbat bergan ma’lumot noto‘g‘ri.",
  "Koreyslarning «Soller» va «Ovol – tano», xitoylarning «Chunuze», uyg‘urlarning «Sayil» bayramlari darslikda to‘g‘ri sanalgan.")
A(99, 1, "Tushuncha", [45], "eslash", "65", "ko‘chirildi",
  "«Atamalar izohi»ga ko‘ra, baynalmilal — arabcha «millatlar o‘rtasidagi, millatlararo» degani; xalqaro, umuminsoniy, umumxalqiy mazmunlarida qo‘llaniladi.",
  "«Aql, idrok» — nemischa «mentalitet» atamasining ma’nosi; atama forscha emas; milliy, mahalliy ma’no esa «baynalmilal»ga teskari.")

# ============================ 2-DARAJA ============================
A(21, 2, "Qo‘llash", [8, 1], "tushunish", "61", "tahrirlandi",
  "Darslikda har yili «Biz yagona oila farzandlarimiz» kabi shiorlar ostida o‘tkaziladigan festivallar millatlararo totuvlik g‘oyasini hayotga tatbiq etish yo‘llaridan biri sifatida ko‘rsatilgan.",
  "Sivilizatsiyalararo raqobat, yagona madaniyatga qo‘shish va bir millat an’analarini ustun qo‘yish g‘oyalari festival shiori mazmuniga zid.",
  savol="Yosh tadqiqotchi har yili o‘tkaziladigan «Biz yagona oila farzandlarimiz» festivalini o‘rganmoqda. Bu festival qaysi g‘oyani hayotga tatbiq etishga xizmat qiladi?",
  B="Sivilizatsiyalararo raqobat g‘oyasini", C="Barcha millatlarni yagona madaniyatga qo‘shish g‘oyasini",
  D="Ko‘pchilik millat an’analarini ustun qo‘yish g‘oyasini")
A(22, 2, "Qo‘llash", [10, 6], "qo‘llash", "61–62", "tahrirlandi",
  "Milliy bayramni nishonlash urf-odat va an’analarga taalluqli; 4-modda barcha millat va elatlarning tillari, urf-odatlari va an’analari hurmat qilinishini ta’minlaydi.",
  "8-modda xalq tarkibi haqida; bayramni qonun bilan tasdiqlash, alohida hudud ajratish yoki har bir millat bayramini davlat bayrami qilish Konstitutsiyada yo‘q.",
  savol="Toshkentlik rus oilasi «Maslennitsa» bayramini nishonlamoqda. Bu holat 1992-yilgi Konstitutsiyaning qaysi moddasi va qoidasiga muvofiq?",
  A="8-moddaga: har bir millat bayrami alohida qonun bilan tasdiqlanadi",
  B="4-moddaga: millat va elatlarning urf-odat, an’analari hurmat qilinadi",
  C="8-moddaga: har bir millatga alohida hudud ajratiladi",
  D="4-moddaga: har bir millat bayrami davlat bayrami bo‘ladi")
A(23, 2, "Qo‘llash", [5, 9], "qo‘llash", "61", "saqlandi",
  "8-moddaga ko‘ra, O‘zbekiston xalqini millatidan qat’i nazar Respublika fuqarolari tashkil etadi; demak, ozarbayjon millatiga mansub fuqaro ham xalq tarkibiga kiradi.",
  "Xalqni faqat o‘zbeklar yoki «tub aholi» tashkil etadi degan fikr 8-moddaga zid; 4-modda xalq tarkibini emas, tillar va urf-odatlar hurmatini belgilaydi.")
A(29, 2, "Tushuncha", [19], "tushunish", "62", "saqlandi",
  "Darslikka ko‘ra, turli millat vakillarining respublika ijtimoiy, ma’naviy-ma’rifiy hayotida faol ishtirokini ta’minlash MMMlar faoliyatining muhim yo‘nalishlaridan biri.",
  "Alohida davlat tillari, hududiy chegaralar yoki faqat savdo aloqalari MMMlar vazifasi sifatida ko‘rsatilmagan.")
A(30, 2, "Tushuncha", [22], "tushunish", "62–63", "tahrirlandi",
  "1992-yilda tuzilgan Respublika Baynalmilal madaniyat markazi milliy-madaniy markazlar faoliyatini muvofiqlashtirib, ularga tashkiliy va uslubiy yordam ko‘rsatib kelgan.",
  "Markaz MMMlar o‘rnini bosmagan, ularga davlat tilini belgilamagan va ularni chet el tashkilotlariga bo‘ysundirmagan.",
  savol="Darslikka ko‘ra, Respublika Baynalmilal madaniyat markazi milliy-madaniy markazlarga nisbatan qanday vazifani bajarib kelgan?",
  B="Ular uchun yagona davlat tilini belgilab bergan")
A(31, 2, "Fakt", [23], "tushunish", "63", "saqlandi",
  "Baynalmilal markaz har yili ikki til bayramini o‘tkazadi: 21-fevral — Xalqaro ona tili kuni va o‘zbek tiliga Davlat tili maqomi berilgan kun.",
  "Xalqaro bag‘rikenglik kuni, Konstitutsiya kuni va Xotira va qadrlash kuni til bayramlari emas.")
A(32, 2, "Taqqoslash", [24, 28], "tushunish", "63", "saqlandi",
  "21-fevral — YuNESKO e’lon qilgan Xalqaro ona tili kuni; 16-noyabr — BMT e’lon qilgan Xalqaro bag‘rikenglik kuni.",
  "Ikki kunning o‘rnini almashtirish tipik xato; Konstitutsiya kuni 8-dekabr, Navro‘z va Mustaqillik kuni boshqa sanalarda.")
A(33, 2, "Taqqoslash", [6, 7], "tushunish", "61", "saqlandi",
  "Darslikka ko‘ra, tatarlarning bayrami — «Sabanto‘y».",
  "«Sayil» — uyg‘urlar, «Chunuze» — xitoylar, «Soller» — koreyslar bayrami; ruslar «Maslennitsa»ni nishonlaydi.")
A(34, 2, "Taqqoslash", [27, 28], "tushunish", "63", "saqlandi",
  "«Bag‘rikenglik tamoyillari deklaratsiyasi»ni YuNESKO 1995-yilda Parijda qabul qilgan.",
  "Xalqaro ona tili kunini BMT emas, YuNESKO e’lon qilgan; 16-noyabrni esa YuNESKO emas, BMT e’lon qilgan; deklaratsiya BMT hujjati sifatida berilmagan.")
A(35, 2, "Sabab-oqibat", [31, 30], "tushunish", "63", "saqlandi",
  "Darslikka ko‘ra, sitam ko‘rgan xalqlar O‘zbekistonni Vatan tutdi, ularning avlodlari uchun esa u ona Vatanga aylandi, chunki ular shu yerda tug‘ilib kamolga yetdi, hayotda o‘z o‘rnini topdi.",
  "Davlatlarini qayta tiklash, davlat tilini bilmaslik yoki hududiy muxtoriyat darslikda sabab sifatida ko‘rsatilmagan.")
A(36, 2, "Sabab-oqibat", [15], "tushunish", "62", "tahrirlandi",
  "Markazlarning chinakam rivojlanishi O‘zbekiston mustaqillikka erishgandan keyin boshlandi: ularning samarali faoliyati uchun keng imkoniyatlar yaratildi va soni yil sayin ortdi.",
  "1989-yilda faqat dastlabki markazlar tuzilgan; xorijiy homiylik va davlat tilini bekor qilish darslikda yo‘q.",
  savol="Darslikka ko‘ra, milliy-madaniy markazlar chinakam ravnaq topishining asosiy sharti nima bo‘lgan?",
  B="Xorijiy davlatlarning moliyaviy homiyligi va maxsus dasturlari",
  C="1989-yilda dastlabki markazlarning respublika viloyatlarida tuzilishi",
  D="Davlat tilining bekor qilinib, barcha tillarning tenglashtirilishi")
A(37, 2, "Tushuncha", [35], "tushunish", "64", "saqlandi",
  "Ta’lim 7 tilda: o‘zbek va qoraqalpoq tillaridan tashqari rus, qozoq, turkman, tojik va qirg‘iz tillarida olib boriladi.",
  "Tatar, arman, uyg‘ur, koreys, ingliz va nemis tillari darslikdagi ta’lim tillari ro‘yxatida yo‘q.")
A(38, 2, "Fakt", [40], "tushunish", "64", "tahrirlandi",
  "2017-yil 19-maydagi farmon «Millatlararo munosabatlar va xorijiy mamlakatlar bilan do‘stlik aloqalarini yanada takomillashtirish chora-tadbirlari to‘g‘risida» deb nomlangan.",
  "Baynalmilal markaz 1992-yilda tuzilgan; ta’lim tillari va Xalqaro ona tili kuni bu farmonning predmeti emas.",
  savol="2017-yil 19-maydagi Prezident farmoni qanday masalaga bag‘ishlangan edi?",
  B="Respublika Baynalmilal madaniyat markazini tashkil etish va faoliyatini yo‘lga qo‘yish chora-tadbirlari",
  C="Ta’lim olib boriladigan tillar sonini ko‘paytirish va milliy maktablarni kengaytirish chora-tadbirlari",
  D="Xalqaro ona tili kunini respublika miqyosida nishonlash va til bayramlarini o‘tkazish chora-tadbirlari")
A(39, 2, "Sabab-oqibat", [42, 41], "tushunish", "64–65", "saqlandi",
  "Darslikka ko‘ra, qo‘mita MMM va do‘stlik jamiyatlarini qo‘llab-quvvatlashda davlat idoralari va jamoat tashkilotlari o‘rtasidagi hamkorlikni kuchaytirishga mustahkam tayanch bo‘ladi.",
  "Qo‘mita MMMlarni davlatdan ajratmagan, sonini cheklamagan va ularni yagona markazga birlashtirmagan.")
A(51, 2, "Sabab-oqibat", [4], "tushunish", "61", "ko‘chirildi",
  "Darslikka ko‘ra, neofashizm bosh ko‘tarayotgan va sivilizatsiyalararo to‘qnashuvlar sodir bo‘layotgan sharoitda millatlararo totuvlik g‘oyasi dolzarb ahamiyat kasb etadi.",
  "Aholining 80 % i o‘zbekligi dolzarblik sababi emas; bayramlar nishonlanishi to‘xtamagan, MMMlar soni esa ortgan.")
A(52, 2, "Sabab-oqibat", [12], "tushunish", "62", "ko‘chirildi",
  "Mustaqillikning ilk kunlaridanoq ishlab chiqilgan milliy siyosatning o‘ziga xos yo‘li milliy bag‘rikenglikning barqaror rivojlanishiga zamin yaratdi.",
  "Hududiy bo‘linish, aholi tarkibini bir xillashtirish va MMMlarni to‘xtatish darslikdagi siyosat mazmuniga zid.")
A(80, 2, "Tushuncha", [46, 45], "tushunish", "65", "ko‘chirildi",
  "«Atamalar izohi»ga ko‘ra, mentalitet (nem. – aql, idrok) — jamiyat, millat, jamoa yoki shaxsning tarixan tarkib topgan tafakkur darajasi; u an’ana, rasm-rusum, urf-odat, diniy e’tiqod va irimlarni qamraydi.",
  "Arabcha «millatlar o‘rtasidagi» ma’nosi — «baynalmilal» atamasiniki; teng huquqli tinch-totuv yashash — millatlararo totuvlik g‘oyasi; ijtimoiy hayotga jalb etish — MMM yo‘nalishi.")
A(86, 2, "Tushuncha", [11], "tushunish", "62", "ko‘chirildi",
  "Darslikka ko‘ra, ko‘pmillatli mamlakat siyosatining asosiy maqsadi millatlararo totuvlik va diniy bag‘rikenglikni shakllantirish bo‘lishi zarur.",
  "MMM ochish — maqsad emas, vosita; yagona til-madaniyatga birlashtirish va tarixiy vatanga qaytarish darslikda maqsad sifatida ko‘rsatilmagan.")
A(95, 2, "Fakt", [39], "eslash", "64", "ko‘chirildi",
  "Prezident Sh. Mirziyoyev tashabbusi bilan qabul qilingan Harakatlar strategiyasi 2017–2021-yillarga mo‘ljallangan va besh ustuvor yo‘nalishdan iborat; unda millatlararo totuvlikka alohida e’tibor qaratilgan.",
  "Yetti yo‘nalish, 2017–2022 yoki 2016–2020-yillar darslikdagi nomga mos emas.")
A(98, 2, "Fakt", [44, 43], "tushunish", "65", "ko‘chirildi",
  "Darslikning «Mulohaza qiling!» blokiga ko‘ra, Shomahmudovlar oilasi Ikkinchi jahon urushi yillarida turli millatga mansub yetim bolalarni asrab olgan; haykal shu xizmatni abadiylashtiradi.",
  "Dastlabki MMMlarni 1989-yilda koreyslar, qozoqlar, yahudiylar va armanlar tuzgan; Baynalmilal markaz 1992-yilda tuzilgan; surgunlarni yashirish haqida darslikda gap yo‘q.")

# ============================ 3-DARAJA ============================
A(41, 3, "Taqqoslash", [5, 10], "tahlil", "61–62", "saqlandi",
  "8-modda O‘zbekiston xalqini millatidan qat’i nazar fuqarolar tashkil etishini, 4-modda esa barcha millat va elatlarning tillari, urf-odatlari va an’analari hurmat qilinishini belgilaydi.",
  "Ikki modda mazmunini almashtirish — eng ko‘p uchraydigan xato; milliy bayramlar, hududiy muxtoriyat va fuqarolik tartibi bu moddalar mazmuni sifatida darslikda berilmagan.")
A(48, 3, "Xronologiya", [14, 21, 27, 40], "tahlil", "62–64", "saqlandi",
  "Dastlabki MMMlar — 1989-yil, Baynalmilal madaniyat markazi — 1992-yil, YuNESKO deklaratsiyasi — 1995-yil, farmon — 2017-yil; demak tartib 2, 1, 3, 4.",
  "Boshqa tartiblarda Baynalmilal markaz dastlabki MMMlardan oldin yoki farmon deklaratsiyadan oldin qo‘yilgan.")
A(49, 3, "Xronologiya", [27, 24, 25, 41], "tahlil", "63–64", "saqlandi",
  "YuNESKO deklaratsiyasi — 1995-yil, Xalqaro ona tili kunining e’lon qilinishi — 1999-yil, uning nishonlana boshlashi — 2000-yil, qo‘mita — 2017-yil; tartib 3, 2, 1, 4.",
  "Kun e’lon qilinmasdan nishonlanishi mumkin emas, shuning uchun 1 raqamini 2 dan oldin qo‘ygan tartiblar noto‘g‘ri.")
A(50, 3, "Sabab-oqibat", [37, 35, 36], "tahlil", "64", "tahrirlandi",
  "Darslikka ko‘ra, ta’limning 7 tilda, teleradioning 12 tilda olib borilishi, gazeta-jurnallarning 10 dan ortiq tilda chiqishi O‘zbekistonda millatlararo totuvlikni yanada mustahkamlashga xizmat qiladi.",
  "Davlat tili bitta — o‘zbek tili, 7 ta til davlat tili emas; o‘zbek tili cheklanmagan; 130 dan ortiq millat bo‘lgani uchun har bir millat o‘z tilida ta’lim oladi degan xulosa 7 tilga zid.",
  savol="Darslikka ko‘ra, O‘zbekistonda ta’lim 7 tilda, teleradio eshittirishlar 12 tilda olib boriladi, gazeta va jurnallar 10 dan ortiq tilda chiqadi. Bu holatdan qaysi xulosa kelib chiqadi?",
  A="Davlat tili sifatida 7 ta til belgilab qo‘yilgan",
  B="Ko‘p tillilik millatlararo totuvlikni mustahkamlashga xizmat qiladi",
  C="O‘zbek tilidan foydalanish doirasi cheklab qo‘yilgan",
  D="Har bir millat o‘z ona tilida ta’lim olish imkoniga ega", kalit="B")
A(59, 3, "Tushuncha", [33, 30], "tahlil", "63", "tahrirlandi",
  "«O‘zbekiston – bag‘rikeng diyor» qismida qatag‘on va urush yillarida sitam ko‘rgan xalqlarning O‘zbekistonni Vatan tutgani hamda qadimdan insonni insonligi uchun ulug‘lash bosh mezon bo‘lgani asos qilib keltiriladi.",
  "Yagona millat ustunligi, xorijiy ko‘rsatma yoki milliy bayramlardan voz kechish bag‘rikenglik g‘oyasiga zid va darslikda yo‘q.",
  savol="Darslikka ko‘ra, «O‘zbekiston – bag‘rikeng diyor» degan xulosa qaysi asoslarga tayanadi?",
  A="Davlatda yagona millat ustunligi qonun bilan mustahkamlangani",
  B="Xorijiy tashkilotlar ko‘rsatmasi bilan millatlar ko‘chirib keltirilgani",
  C="Sitam ko‘rgan xalqlar Vatan tutgani va insonni insonligi uchun ulug‘lash mezoni",
  D="Barcha millatlar o‘z milliy bayramlaridan voz kechib, bitta bayram nishonlagani")
A(71, 3, "Taqqoslash", [21, 22, 41], "tahlil", "62–64", "ko‘chirildi",
  "Respublika Baynalmilal madaniyat markazi 1992-yilda tuzilib, MMMlar faoliyatini muvofiqlashtirgan; 2017-yil 19-may farmoniga ko‘ra uning negizida qo‘mita tashkil etilgan.",
  "1989 — dastlabki MMMlar yili; qo‘mita MMMlarni tugatmagan; markaz qo‘mita negizida emas, aksincha qo‘mita markaz negizida tuzilgan.")
A(79, 3, "Xronologiya", [43], "tushunish", "65", "ko‘chirildi",
  "2017-yilda «Bobur» bog‘iga «Do‘stlik» bog‘i nomi berilib, haykal uning markaziga ko‘chirildi; 2018-yilda esa «Xalqlar do‘stligi» maydoniga qaytarildi.",
  "Yillarni almashtirish yoki bog‘ va maydon nomlarini aralashtirish — tipik xato: «Bobur» bog‘ning eski nomi, «Do‘stlik» — yangi nomi.")
A(84, 3, "Tushuncha", [1, 2, 3], "tahlil", "61", "ko‘chirildi",
  "Darslikka ko‘ra, totuvlik g‘oyasi tinchlik va barqarorlik g‘oyasi, u millatchilik, fashizm, milliy va etnik urushlarga qarshi turadigan yagona ma’rifiy g‘oya. U faqat ko‘pchilik millatning emas, barcha millat va elatlarning tili, urf-odati va bayramlari rivojini talab etadi, shuning uchun 2-fikr noto‘g‘ri.",
  "2 raqamini o‘z ichiga olgan variantlar noto‘g‘ri; 1, 3, 4-fikrlar darslik ta’rifiga mos.")
A(87, 3, "Tushuncha", [20, 19], "tahlil", "62", "ko‘chirildi",
  "Darslikda MMM va Baynalmilal markaz vazifalari sifatida ijtimoiy, ma’naviy-ma’rifiy hayotda ishtirokni ta’minlash, xorijdagi turdosh tashkilotlar bilan aloqa va ijodiy uyushmalar bilan hamkorlikda hamjihatlikni mustahkamlash sanalgan; alohida davlat organlari tuzish vazifasi yo‘q.",
  "Qolgan uch vazifa darslikda bevosita sanab o‘tilgan.")
A(100, 3, "Taqqoslash", [9, 17, 16, 14], "tahlil", "61–62", "ko‘chirildi",
  "130 dan ortiq millat yashashi va 1992-yilda 10 ta MMM ishlagani to‘g‘ri. 138 ta MMM soni millatlar soniga bog‘lanmagan, dastlabki markazlar esa 1989-yilda, ya’ni mustaqillikdan oldin tuzilgan.",
  "2- va 4-fikrlarni o‘z ichiga olgan variantlar noto‘g‘ri: biri raqamlarni sun’iy bog‘laydi, ikkinchisi 1989-yilni e’tiborsiz qoldiradi.")
# --- yangi 3-daraja ---
N(57, 3, "Qo‘llash", [13, 10, 7], "qo‘llash", "61–62",
  "Toshkentdagi koreys milliy-madaniy markazi «Soller» bayramini o‘tkazdi va koreys tili to‘garagini ochdi. Bu faoliyat MMMning qaysi vazifasiga va Konstitutsiyaning qaysi moddasiga mos keladi?",
  ["Madaniy ehtiyojlarni qondirish; 4-modda", "Madaniy ehtiyojlarni qondirish; 8-modda",
   "Diplomatik munosabat o‘rnatish; 4-modda", "Davlat tili maqomini belgilash; 8-modda"],
  "Darslikka ko‘ra, MMMlar turli millat vakillarining madaniy ehtiyojlarini qondirish uchun faoliyat yuritadi. Bayram va ona tilini rivojlantirish 4-moddadagi tillar, urf-odat va an’analar hurmati, ularning rivojiga sharoit yaratish qoidasiga mos.",
  "8-modda xalq tarkibi haqida, til va urf-odatga taalluqli emas; diplomatik munosabat o‘rnatish va davlat tili maqomini belgilash MMM vakolatiga kirmaydi.")
N(94, 3, "Taqqoslash", [33, 1], "tahlil", "61, 63",
  "Darslikka ko‘ra, millatlararo totuvlik g‘oyasi bilan qadimdan bosh mezon bo‘lgan «insonni insonligi uchun ulug‘lash» tamoyili o‘rtasidagi umumiylik nimada?",
  ["Ikkalasi ham millati va e’tiqodidan qat’i nazar insonlarni teng hurmat qilishga tayanadi",
   "Ikkalasi ham ko‘pchilikni tashkil etgan millat qadriyatlarining ustunligiga tayanadi",
   "Ikkalasi ham faqat diniy e’tiqod umumiyligi asosida birlashishni talab qiladi",
   "Ikkalasi ham mustaqillik yillarida xalqaro tashkilotlar tavsiyasi bilan paydo bo‘lgan"],
  "Totuvlik g‘oyasi etnik guruhlarning teng huquqlilik va o‘zaro hurmat asosida yashashini, qadimiy mezon esa insonni millati, irqi, kelib chiqishi va diniy e’tiqodidan qat’i nazar ulug‘lashni anglatadi. Demak, ikkalasining umumiy asosi — insonlarning tengligi va hurmati.",
  "Ko‘pchilik ustunligi va diniy umumiylik talabi ikkala tamoyilga zid; qadimiy mezon «qadimdan» shakllangan, mustaqillik yillarida paydo bo‘lmagan.")
N(97, 3, "Qo‘llash", [38, 5, 10], "tahlil", "61–62, 64",
  "Darslikka ko‘ra, Konstitutsiya 130 dan ortiq millat va elat vakillari uchun millatlararo totuvlik, barqarorlik va taraqqiyot kafolatidir. Bu bahoni Konstitutsiyaning qaysi qoidalari asoslaydi?",
  ["Xalqni millatidan qat’i nazar fuqarolar tashkil etishi va barcha millatlar tili, urf-odati hurmat qilinishi",
   "Har bir millatga alohida hudud ajratilishi va milliy-madaniy markazlarga davlat maqomi berilishi",
   "Ta’lim faqat davlat tilida olib borilishi va fuqarolik millatiga qarab berilishi",
   "Ko‘pchilik millat vakillariga boshqaruvda ustunlik berilib, boshqa tillar cheklanishi"],
  "Konstitutsiyaning 8-moddasi xalq tarkibini millatga emas, fuqarolikka bog‘laydi; 4-moddasi barcha millat va elatlarning tillari, urf-odatlari va an’analari hurmat qilinishini ta’minlaydi. Aynan shu ikki qoida turli millatlarning teng va tinch yashashiga huquqiy kafolat beradi.",
  "Hududiy bo‘linish, MMMlarga davlat maqomi, ta’limni bitta tilga cheklash va ko‘pchilik ustunligi Konstitutsiyada yo‘q va totuvlik g‘oyasiga zid.")
N(58, 3, "Fakt", [23, 24, 25, 26], "tahlil", "63",
  "Baynalmilal markazning til bayramlari haqidagi to‘g‘ri fikrlarni aniqlang: 1) ulardan biri YuNESKO 1999-yilda e’lon qilgan kun; 2) ulardan biri 16-noyabrda o‘tkaziladi; 3) shu munosabat bilan o‘zbek tili bo‘yicha notiqlik tanlovi o‘tkaziladi; 4) Xalqaro ona tili kuni 2000-yildan nishonlanadi.",
  ["1, 3, 4", "1, 2, 3", "2, 3, 4", "1, 2, 4"],
  "Til bayramlari — 1999-yilda YuNESKO Bosh konferensiyasi e’lon qilgan Xalqaro ona tili kuni (21-fevral, 2000-yildan 195 ta a’zo davlatda nishonlanadi) va o‘zbek tiliga Davlat tili maqomi berilgan kun; ular munosabati bilan o‘zbek tili bo‘yicha notiqlik san’ati tanlovi o‘tkaziladi.",
  "16-noyabr — Xalqaro bag‘rikenglik kuni, til bayrami emas; shuning uchun 2-fikr kiritilgan variantlar noto‘g‘ri.")
N(56, 3, "Sabab-oqibat", [40, 41], "tahlil", "64",
  "2017-yil 19-maydagi Prezident farmonining maqsadi va tashkiliy natijasi qaysi javobda to‘g‘ri ko‘rsatilgan?",
  ["Tinchlik va millatlararo barqarorlikni mustahkamlash; Baynalmilal markaz negizida qo‘mita tuzildi",
   "Tinchlik va millatlararo barqarorlikni mustahkamlash; qo‘mita negizida Baynalmilal markaz tuzildi",
   "Milliy-madaniy markazlar sonini kamaytirish; Baynalmilal markaz negizida qo‘mita tuzildi",
   "Xalqaro ona tili kunini joriy etish; milliy-madaniy markazlar yagona qo‘mitaga birlashtirildi"],
  "Darslikka ko‘ra, farmon tinchlikni yanada mustahkamlash va millatlararo barqarorlikni yuksaltirish maqsadida qabul qilingan; unga muvofiq Baynalmilal madaniyat markazi negizida Millatlararo munosabatlar va xorijiy mamlakatlar bilan do‘stlik aloqalari qo‘mitasi tashkil etilgan.",
  "Baynalmilal markaz 1992-yildan mavjud edi, uni qo‘mita negizida tuzish xronologiyaga zid; MMMlarni kamaytirish yoki birlashtirish, ona tili kunini joriy etish farmon mazmuniga kirmaydi.")
N(9, 3, "Taqqoslash", [18, 9], "tahlil", "61–62",
  "Darslikka ko‘ra, O‘zbekiston aholisining milliy tarkibi va mamlakatda yashovchi millatlar soni haqidagi ma’lumotlardan qaysi xulosa kelib chiqadi?",
  ["Ko‘pchilik o‘zbeklar bo‘lsa-da, 7,7 % ulush yuzdan ortiq boshqa millat o‘rtasida taqsimlangan",
   "Ruslar ulushi tojiklar ulushidan ko‘p, qozoqlar ulushidan esa kam",
   "130 dan ortiq millatning har biri aholining kamida 3,6 % ini tashkil etadi",
   "Qozoqlar mamlakatda o‘zbeklardan keyin ikkinchi o‘rinda turadigan millat"],
  "Darslikka ko‘ra, aholining 80 % i o‘zbek, 4,9 % i tojik, 3,8 % i rus, 3,6 % i qozoq, 7,7 % i boshqa millatlar; mamlakatda 130 dan ortiq millat yashaydi. Demak, nomi alohida keltirilgan to‘rt millatdan tashqari yuzdan ortiq millat jami 7,7 % ni tashkil etadi.",
  "Ruslar (3,8 %) tojiklardan (4,9 %) kam; har bir millat 3,6 % dan kam bo‘lmasa, 130 millat 100 % dan oshib ketadi; ikkinchi o‘rinda qozoqlar emas, tojiklar turadi.")
N(60, 3, "Xronologiya", [21, 27, 24, 43, 41, 16, 14], "tahlil", "62–65",
  "Qaysi juftlikda birinchi voqea ikkinchisidan oldin sodir bo‘lgan?",
  ["Respublika Baynalmilal madaniyat markazi tuzildi — bag‘rikenglik deklaratsiyasi qabul qilindi",
   "Xalqaro ona tili kuni e’lon qilindi — bag‘rikenglik deklaratsiyasi qabul qilindi",
   "Shomahmudovlar haykali «Xalqlar do‘stligi» maydoniga qaytarildi — qo‘mita tuzildi",
   "10 ta milliy-madaniy markaz ish olib bordi — dastlabki milliy-madaniy markazlar tuzildi"],
  "Baynalmilal madaniyat markazi 1992-yilda, YuNESKO «Bag‘rikenglik tamoyillari deklaratsiyasi» 1995-yilda qabul qilingan, ya’ni birinchi voqea oldin.",
  "Ona tili kuni 1999-yilda e’lon qilingan (deklaratsiyadan keyin); haykal 2018-yilda qaytarilgan (qo‘mita 2017-yilda tuzilgan); 10 ta MMM 1992-yilda ishlagan (dastlabki markazlar 1989-yilda tuzilgan).")
N(12, 3, "Tushuncha", [45, 22], "qo‘llash", "62–63, 65",
  "«Baynalmilal» atamasining ma’nosiga tayansak, Respublika Baynalmilal madaniyat markazi nomi uning qaysi faoliyatini to‘g‘ri aks ettiradi?",
  ["Turli millatlarning milliy-madaniy markazlari faoliyatini muvofiqlashtirishni",
   "Faqat o‘zbek madaniyatini xorijiy mamlakatlarda keng targ‘ib qilishni",
   "Faqat bitta millatning tili va urf-odatlarini rivojlantirishni",
   "Davlat tilini o‘rganish bo‘yicha imtihonlarni tashkil etishni"],
  "Baynalmilal — arabcha «millatlar o‘rtasidagi, millatlararo» degani. Markaz turli millatlarning milliy-madaniy markazlari faoliyatini muvofiqlashtirib, ularga tashkiliy va uslubiy yordam ko‘rsatgani uchun nomi aynan millatlararo vazifasini ifodalaydi.",
  "Bir millat madaniyatini targ‘ib qilish yoki rivojlantirish «millatlararo» ma’nosiga zid; davlat tili imtihonlari markaz vazifasi sifatida darslikda yo‘q.")
N(53, 3, "Taqqoslash", [32, 6, 1], "tahlil", "61, 63",
  "Darslikka ko‘ra, Navro‘z va Mustaqillik bayramlari bilan «Maslennitsa», «Sabanto‘y» bayramlari o‘rtasidagi farq va umumiylik qaysi javobda to‘g‘ri?",
  ["Birinchilari umumxalq, ikkinchilari ayrim xalqlar bayramlari; ikkalasining nishonlanishi totuvlik ifodasi",
   "Birinchilari ayrim xalqlar, ikkinchilari umumxalq bayramlari; ikkalasi ham faqat oilada nishonlanadi",
   "Birinchilari umumxalq bayramlari, ikkinchilari esa O‘zbekistonda nishonlanmaydigan xorijiy bayramlar",
   "Ikkalasi ham faqat o‘zbeklar nishonlaydigan bayramlar bo‘lib, ularda boshqa millatlar qatnashmaydi"],
  "Navro‘z va Mustaqillik umumxalq bayrami sifatida nishonlanadi va ularda turli millat vakillari faol qatnashadi; «Maslennitsa» (ruslar) va «Sabanto‘y» (tatarlar) ayrim xalqlarning milliy bayramlari bo‘lib, ular ham O‘zbekistonda nishonlanadi. Ikkalasi ham millatlararo totuvlik g‘oyasining amaldagi ifodasi.",
  "Bayramlar turini almashtirish, ularni «faqat oilada» yoki «faqat o‘zbeklar» bayrami deb ko‘rsatish darslikka zid; milliy bayramlar O‘zbekistonda nishonlanadi.")
N(54, 3, "Qo‘llash", [20, 22], "qo‘llash", "62",
  "O‘zbekistondagi arman milliy-madaniy markazi Armanistondagi madaniyat tashkiloti bilan hamkorlikda ko‘rgazma o‘tkazdi. Bu tadbir darslikda MMMlarga yuklatilgan qaysi vazifaga mos keladi?",
  ["Xorijiy mamlakatlardagi turdosh tashkilotlar bilan do‘stlik va madaniy-ma’rifiy aloqalar o‘rnatish",
   "Respublikadagi barcha milliy-madaniy markazlar faoliyatini muvofiqlashtirib, uslubiy yordam berish",
   "O‘zbek tiliga Davlat tili maqomi berilgan kunda notiqlik san’ati tanlovini o‘tkazish",
   "Mamlakatda ta’lim olib boriladigan tillar ro‘yxatini belgilab, uni kengaytirib borish"],
  "Darslikka ko‘ra, xorijiy mamlakatlardagi turdosh tashkilotlar bilan do‘stlik, hamkorlik, madaniy-ma’rifiy aloqalar o‘rnatish milliy-madaniy markazlarning asosiy vazifalaridan biri; Armanistondagi tashkilot bilan qo‘shma ko‘rgazma aynan shunga misol.",
  "Barcha MMMlarni muvofiqlashtirish — Baynalmilal markazning vazifasi; notiqlik tanlovi til bayrami bilan bog‘liq; ta’lim tillarini belgilash MMM vakolatiga kirmaydi.")

# ============================ 4-DARAJA ============================
A(91, 4, "Xronologiya", [16, 27, 25, 43], "tahlil", "62–63, 65", "ko‘chirildi",
  "10 ta MMM 1992-yilda ishlagan, deklaratsiya 1995-yilda qabul qilingan, Xalqaro ona tili kuni ilk bor 2000-yilda nishonlangan, Shomahmudovlar haykali 2018-yilda maydonga qaytarilgan; tartib 4, 3, 1, 2.",
  "Voqealardan biri sana bilan emas, holat bilan berilgan (10 ta MMM), uni 1992-yilga bog‘lay olmaslik va ona tili kunini e’lon yili bilan aralashtirish boshqa tartiblarga olib keladi.")
N(64, 4, "Grafik/jadval", [14, 16, 21, 27, 24], "tahlil", "62–63",
  "Jadvaldagi qaysi qatorlarda darslikka zid ma’lumot bor?",
  ["2 va 3", "1 va 3", "3 va 4", "1 va 4"],
  "2-qatorda xato: 1992-yilda 138 ta emas, 10 ta MMM faoliyat yuritgan (138 — darslik yozilgan davr holati). 3-qatorda xato: deklaratsiyani BMT emas, YuNESKO Parijda qabul qilgan. 1- va 4-qatorlar darslikka mos.",
  "1-qator (1989, to‘rt xalq) va 4-qator (1999, YuNESKO 30-sessiyasi) to‘g‘ri, ularni o‘z ichiga olgan juftliklar noto‘g‘ri.",
  rasm={"tur": "jadval", "ustunlar": ["№", "Yil", "Voqea", "Ishtirokchi yoki holat"],
        "qatorlar": [["1", "1989", "Dastlabki milliy-madaniy markazlar tuzildi", "Koreyslar, qozoqlar, yahudiylar, armanlar"],
                     ["2", "1992", "Respublika Baynalmilal madaniyat markazi tuzildi", "Shu yili 138 ta MMM faoliyatda"],
                     ["3", "1995", "«Bag‘rikenglik tamoyillari deklaratsiyasi» qabul qilindi", "BMT, Nyu-York"],
                     ["4", "1999", "21-fevral Xalqaro ona tili kuni deb e’lon qilindi", "YuNESKO Bosh konferensiyasi 30-sessiyasi"]]})
N(72, 4, "Sabab-oqibat", [15, 21, 41, 14], "tahlil", "62–64",
  "O‘quvchi fikri: «Dastlabki MMMlar 1989-yilda tuzilgani sababli ularning chinakam ravnaqi ham shu yildan boshlangan; 1992-yilda esa ularni muvofiqlashtirish uchun Millatlararo munosabatlar qo‘mitasi tuzilgan». Xatolar qaysi javobda to‘liq tuzatilgan?",
  ["Ravnaq mustaqillikdan keyin boshlangan; 1992-yilda qo‘mita emas, Baynalmilal madaniyat markazi tuzilgan",
   "Dastlabki markazlar 1992-yilda tuzilgan; ravnaq esa 2017-yilgi farmondan keyin boshlangan",
   "Ravnaq 1989-yildan boshlangani to‘g‘ri; faqat qo‘mita 1992-yilda emas, 1995-yilda tuzilgan",
   "Ravnaq mustaqillikdan keyin boshlangan; 1992-yilda qo‘mita MMMlarni tugatish uchun tuzilgan"],
  "Fikrda ikki xato bor. Birinchidan, darslikka ko‘ra MMMlarning chinakam rivoji mustaqillikdan keyin boshlangan. Ikkinchidan, 1992-yilda MMMlarni muvofiqlashtiruvchi Respublika Baynalmilal madaniyat markazi tuzilgan, qo‘mita esa 2017-yilda uning negizida tashkil etilgan.",
  "1989-yil to‘g‘ri berilgan, uni o‘zgartirish xato; ravnaqni 1989-yilga bog‘lash yoki qo‘mitani 1992/1995-yilga qo‘yish xatoni tuzatmaydi; qo‘mita MMMlarni tugatmagan.")
N(62, 4, "Xronologiya", [21, 27, 14, 16, 41, 24], "tahlil", "62–64",
  "Qaysi voqealar mustaqillikdan keyin, ammo Xalqaro ona tili kuni e’lon qilinishidan oldin sodir bo‘lgan? 1) Baynalmilal madaniyat markazi tuzildi; 2) Bag‘rikenglik tamoyillari deklaratsiyasi qabul qilindi; 3) dastlabki MMMlar tuzildi; 4) 10 ta MMM ish olib bordi; 5) qo‘mita tuzildi.",
  ["1, 2, 4", "1, 3, 4", "2, 4, 5", "1, 2, 5"],
  "Oraliq — 1991-yil mustaqillikdan 1999-yilgacha. Baynalmilal markaz (1992), 10 ta MMM faoliyati (1992) va YuNESKO deklaratsiyasi (1995) shu oraliqqa tushadi.",
  "Dastlabki MMMlar 1989-yilda — mustaqillikdan oldin, qo‘mita 2017-yilda — ona tili kuni e’lon qilinganidan keyin tuzilgan; 3 yoki 5 raqami bor variantlar noto‘g‘ri.")
N(70, 4, "Qo‘llash", [22, 41, 42, 21], "tahlil", "62–65",
  "Darslikka ko‘ra, 1995-yilda va 2018-yilda milliy-madaniy markazlar faoliyatini respublika miqyosida qo‘llab-quvvatlagan tuzilmalar qaysi javobda to‘g‘ri ko‘rsatilgan?",
  ["1995 – Respublika Baynalmilal madaniyat markazi; 2018 – markaz negizida tuzilgan qo‘mita",
   "1995 – Millatlararo munosabatlar qo‘mitasi; 2018 – Respublika Baynalmilal madaniyat markazi",
   "1995 – dastlabki milliy-madaniy markazlar; 2018 – Respublika Baynalmilal madaniyat markazi",
   "1995 – YuNESKO Bosh konferensiyasi; 2018 – Millatlararo munosabatlar qo‘mitasi"],
  "1992-yilda tuzilgan Baynalmilal markaz MMMlar faoliyatini muvofiqlashtirib kelgan, demak 1995-yilda shu markaz faoliyatda edi. 2017-yil 19-maydagi farmon bilan uning negizida qo‘mita tuzilgani uchun 2018-yilda MMMlarni qo‘llab-quvvatlash qo‘mita zimmasida edi.",
  "Qo‘mita 1995-yilda hali tuzilmagan; dastlabki MMMlar o‘zlari qo‘llab-quvvatlanuvchi tuzilmalar; YuNESKO respublika tuzilmasi emas.")
N(61, 4, "Sabab-oqibat", [3, 4], "tahlil", "61",
  "Darslik millatlararo totuvlik g‘oyasini millatchilik va fashizmga qarshi turuvchi ma’rifiy g‘oya deb ta’riflaydi va uning bugungi dolzarbligini neofashizm bilan bog‘laydi. Bu ikki fikr o‘rtasidagi mantiqiy bog‘liqlik qaysi?",
  ["G‘oya fashizmga qarshi turgani uchun neofashizm bosh ko‘targan sharoitda uning ahamiyati ortadi",
   "Neofashizm kuchaygani uchun totuvlik g‘oyasi o‘z ahamiyatini yo‘qota boshlagan",
   "Totuvlik g‘oyasi neofashizm ta’sirida paydo bo‘lgan va uning davomi hisoblanadi",
   "Neofashizmga qarshi kurash faqat davlatlararo urushlar orqali olib boriladi"],
  "Ta’rifga ko‘ra, totuvlik g‘oyasi millatchilik, fashizm va etnik urushlarga qarshi turadi. Shuning uchun neofashizm bosh ko‘tarayotgan, sivilizatsiyalararo to‘qnashuvlar sodir bo‘layotgan sharoitda bu g‘oyaga ehtiyoj kuchayadi — darslik uni «dolzarb ahamiyat kasb etadi» deydi.",
  "Ahamiyatni yo‘qotish va neofashizmdan kelib chiqish g‘oyaning mohiyatiga zid; urush yo‘li esa urushlarga qarshi g‘oya mantiqiga teskari.")
N(40, 4, "Sabab-oqibat", [39, 40, 41, 42], "tahlil", "64–65",
  "Darslik mantiqiga ko‘ra, sabab–jarayon–natija tartibida joylashtiring: 1) Baynalmilal markaz negizida qo‘mita tuzildi; 2) Harakatlar strategiyasida millatlararo totuvlikka alohida e’tibor qaratildi; 3) 2017-yil 19-may farmoni qabul qilindi; 4) MMMlarni qo‘llab-quvvatlashga tayanch yaratildi.",
  ["2, 3, 1, 4", "3, 2, 1, 4", "2, 1, 3, 4", "3, 1, 2, 4"],
  "Darslikda avval Harakatlar strategiyasi millatlararo totuvlikka alohida e’tibor qaratgani aytiladi, keyin shu yo‘nalishda 2017-yil 19-may farmoni qabul qilingani, farmonga muvofiq qo‘mita tuzilgani va qo‘mita MMM hamda do‘stlik jamiyatlarini qo‘llab-quvvatlashda tayanch bo‘lishi ko‘rsatiladi.",
  "Qo‘mita farmondan oldin tuzilmagan (u farmonga muvofiq tuzilgan); farmonni strategiyadan oldin qo‘yish darslik mantiqidagi «umumiy ustuvorlik → aniq chora» ketma-ketligiga zid.")
N(66, 4, "Qo‘llash", [46, 10, 6], "qo‘llash", "61–62, 65",
  "Tadqiqotchi tatar oilalarida «Sabanto‘y» bayramining rasm-rusumlari avloddan avlodga o‘tib kelayotganini o‘rgandi. Bu kuzatish qaysi atama bilan ifodalanadi va Konstitutsiyaning qaysi moddasi uning hurmat qilinishini ta’minlaydi?",
  ["Mentalitet; 4-modda", "Baynalmilal; 4-modda", "Mentalitet; 8-modda", "Baynalmilal; 8-modda"],
  "Mentalitet — millat yoki jamoaning tarixan tarkib topgan tafakkur darajasi bo‘lib, an’ana, rasm-rusum va urf-odatlarni qamraydi; avloddan avlodga o‘tayotgan bayram rasm-rusumlari shunga misol. Konstitutsiyaning 4-moddasi barcha millatlarning urf-odat va an’analari hurmat qilinishini ta’minlaydi.",
  "Baynalmilal — «millatlararo, xalqaro» ma’nosidagi atama, bir millat ichidagi an’analarni ifodalamaydi; 8-modda xalq tarkibi haqida.")
N(74, 4, "Xronologiya", [43, 40, 21, 25], "tahlil", "62–65",
  "Shomahmudovlar haykali «Xalqlar do‘stligi» maydoniga qaytarilganidan bir yil oldin nima sodir bo‘lgan? 1) Millatlararo munosabatlar haqidagi farmon qabul qilindi; 2) «Bobur» bog‘iga «Do‘stlik» nomi berildi; 3) Baynalmilal madaniyat markazi tuzildi; 4) Xalqaro ona tili kuni ilk bor nishonlandi.",
  ["1, 2", "1, 3", "2, 4", "3, 4"],
  "Haykal 2018-yilda qaytarilgan, demak so‘ralayotgan yil — 2017. Shu yili 19-maydagi farmon qabul qilingan va «Bobur» bog‘iga «Do‘stlik» bog‘i nomi berilgan.",
  "Baynalmilal markaz 1992-yilda tuzilgan, Xalqaro ona tili kuni ilk bor 2000-yilda nishonlangan; 3 yoki 4 raqami bor variantlar noto‘g‘ri.")
N(85, 4, "Sabab-oqibat", [11, 12], "tahlil", "62",
  "Darslik mantiqiga ko‘ra, O‘zbekistonning milliy siyosatida maqsad, vosita va natija qaysi javobda to‘g‘ri ajratilgan?",
  ["Maqsad – totuvlik va diniy bag‘rikenglik; vosita – o‘ziga xos milliy siyosat; natija – bag‘rikenglik rivojiga zamin",
   "Maqsad – o‘ziga xos milliy siyosat; vosita – bag‘rikenglik rivojiga zamin; natija – totuvlik va diniy bag‘rikenglik",
   "Maqsad – bag‘rikenglik rivojiga zamin; vosita – totuvlik va diniy bag‘rikenglik; natija – o‘ziga xos milliy siyosat",
   "Maqsad – totuvlik va diniy bag‘rikenglik; vosita – bag‘rikenglik rivojiga zamin; natija – o‘ziga xos milliy siyosat"],
  "Darslikka ko‘ra, ko‘pmillatli mamlakat siyosatining asosiy maqsadi — millatlararo totuvlik va diniy bag‘rikenglikni shakllantirish; buning uchun mustaqillikning ilk kunlaridanoq milliy siyosatning o‘ziga xos yo‘li ishlab chiqildi (vosita); u milliy bag‘rikenglikning barqaror rivojlanishiga zamin yaratdi (natija).",
  "Qolgan variantlarda maqsad, vosita va natija o‘rinlari almashtirilgan: siyosat — maqsad emas, vosita; «zamin yaratish» — vosita emas, natija.")
N(75, 4, "Xronologiya", [39, 40, 41, 21], "tahlil", "62–64",
  "Darslikda «millatlararo munosabatlarda yangi davr» deb ta’riflangan bosqichga qaysi voqealar guruhi mansub?",
  ["Harakatlar strategiyasida totuvlikka e’tibor; 2017-yil 19-may farmoni; qo‘mitaning tuzilishi",
   "Dastlabki MMMlarning tuzilishi; Baynalmilal markazning tashkil etilishi; 10 ta MMM faoliyati",
   "YuNESKO deklaratsiyasi; BMTning bag‘rikenglik kuni; Xalqaro ona tili kunining e’lon qilinishi",
   "Ta’limning 7 tilda olib borilishi; teleradioning 12 tilda; Baynalmilal markazning tuzilishi"],
  "«Millatlararo munosabatlarda yangi davr» qismida 2017–2021-yillarga mo‘ljallangan Harakatlar strategiyasi, 2017-yil 19-maydagi farmon va uning asosida Baynalmilal markaz negizida qo‘mita tuzilishi bayon qilinadi.",
  "1989–1992-yillardagi MMM va Baynalmilal markaz voqealari oldingi bosqichga; YuNESKO va BMT qarorlari xalqaro voqealarga; ta’lim va OAV tillari «bag‘rikeng diyor» qismiga tegishli.")
N(67, 4, "Qo‘llash", [5, 18, 9], "tahlil", "61–62",
  "Fikr: «Konstitutsiyaning 8-moddasiga ko‘ra O‘zbekiston xalqini o‘zbeklar tashkil etadi, chunki aholining 80 % i o‘zbeklardir». Fikrdagi xato qaysi javobda to‘g‘ri aniqlangan?",
  ["Xulosada: 8-moddaga ko‘ra xalqni millatidan qat’i nazar barcha fuqarolar tashkil etadi",
   "Statistikada: darslikka ko‘ra o‘zbeklar aholining 80 % ini emas, 4,9 % ini tashkil etadi",
   "Moddada: xalq tarkibi haqidagi qoida 8-moddada emas, 4-moddada berilgan",
   "Raqamda: mamlakatda 130 emas, 138 millat yashagani uchun xulosa noto‘g‘ri"],
  "Fikrdagi statistik ma’lumot (80 %) va modda raqami (8-modda) to‘g‘ri, ammo xulosa noto‘g‘ri: 8-moddaga ko‘ra O‘zbekiston xalqini millatidan qat’i nazar Respublika fuqarolari tashkil etadi. Aholi ulushi xalq tarkibini belgilamaydi.",
  "4,9 % — tojiklar ulushi; xalq tarkibi 4-moddada emas, 8-moddada; 138 — MMMlar soni, millatlar soni emas.")
N(78, 4, "Taqqoslash", [44, 30], "tahlil", "63, 65",
  "Darslikka ko‘ra, Shomahmudovlar oilasining xizmati qaysi fakt bilan mazmunan eng yaqin bog‘liq?",
  ["Qatag‘on va urush yillarida sitam ko‘rgan turli xalqlar O‘zbekistonni Vatan tutgani",
   "1989-yilda koreyslar, qozoqlar, yahudiylar va armanlar dastlabki MMMlarni tuzgani",
   "O‘zbekistonda ta’lim 7 tilda, teleradio ko‘rsatuvlari esa 12 tilda olib borilishi",
   "YuNESKO Bosh konferensiyasi 21-fevralni Xalqaro ona tili kuni deb e’lon qilgani"],
  "Shomahmudovlar oilasi Ikkinchi jahon urushi yillarida turli millatga mansub yetim bolalarni asrab olgan. Bu — urush va qatag‘on yillarida sitam ko‘rgan turli xalqlar vakillari O‘zbekistonda boshpana topib, uni Vatan tutganining yorqin misoli; ikkala fakt ham bir davr va bir mazmunga (bag‘rikenglik) tegishli.",
  "MMMlar tuzilishi, ta’lim tillari va ona tili kuni boshqa davr va boshqa yo‘nalishdagi faktlar; ular oila xizmati bilan bevosita bog‘lanmaydi.")
N(76, 4, "Fakt", [21, 22, 23, 41], "tahlil", "62–64",
  "Respublika Baynalmilal madaniyat markazi haqidagi to‘g‘ri fikrlarni aniqlang: 1) 1992-yilda tuzilgan; 2) MMMlar faoliyatini muvofiqlashtirgan; 3) har yili ikki marta til bayrami o‘tkazadi; 4) 2017-yilda uning negizida qo‘mita tuzilgan; 5) dastlabki MMMlarni 1989-yilda o‘zi tuzgan.",
  ["1, 2, 3, 4", "1, 2, 4, 5", "2, 3, 4, 5", "1, 3, 4, 5"],
  "Markaz 1992-yilda tashkil etilgan, MMMlar faoliyatini muvofiqlashtirib, tashkiliy-uslubiy yordam ko‘rsatgan, har yili ikki til bayramini o‘tkazadi va 2017-yilda uning negizida qo‘mita tuzilgan. 5-fikr xato: markazning o‘zi 1992-yilda paydo bo‘lgan, 1989-yilda MMMlarni koreyslar, qozoqlar, yahudiylar va armanlar tuzgan.",
  "5 raqami bor barcha variantlar noto‘g‘ri, chunki 1989-yilda markaz hali mavjud emas edi.")
N(63, 4, "Grafik/jadval", [47, 15, 14, 16], "tahlil", "62–64",
  "Jadvaldagi qaysi ikki sana oralig‘ida O‘zbekiston mustaqillikka erishgan va darslikka ko‘ra MMMlar sonining keyingi o‘sishiga nima sabab bo‘lgan?",
  ["1989–1992; mustaqillikdan keyin markazlarning samarali faoliyati uchun keng imkoniyatlar yaratilgani",
   "1992–2017; Baynalmilal markaz negizida qo‘mita tuzilib, markazlarga homiylik qilingani",
   "1989–1992; YuNESKO bag‘rikenglik deklaratsiyasini qabul qilib, markazlarga homiylik qilgani",
   "2017–2018; Harakatlar strategiyasi qabul qilinib, dastlabki markazlar tashkil etilgani"],
  "O‘zbekiston 1991-yilda mustaqillikka erishgan — bu 1989 va 1992-yillar oralig‘i. Darslikka ko‘ra, markazlarning chinakam rivoji mustaqillikdan keyin boshlandi: ularning samarali faoliyati uchun keng imkoniyatlar yaratildi va soni yil sayin ortib, 10 tadan 138 taga yetdi.",
  "Mustaqillik 1992–2017 yoki 2017–2018 oralig‘ida emas; YuNESKO deklaratsiyasi 1995-yilda qabul qilingan va darslikda MMMlar o‘sishining sababi sifatida ko‘rsatilmagan; dastlabki markazlar 1989-yilda tuzilgan.",
  rasm={"tur": "jadval", "ustunlar": ["Yil", "Milliy-madaniy markazlar (MMM) tizimi"],
        "qatorlar": [["1989", "Dastlabki MMMlar tuzildi (koreys, qozoq, yahudiy, arman)"],
                     ["1992", "10 ta MMM; Respublika Baynalmilal madaniyat markazi tuzildi"],
                     ["2017", "Baynalmilal markaz negizida qo‘mita tuzildi"],
                     ["2018 (darslik)", "138 ta MMM faoliyat yuritmoqda"]]})
N(77, 4, "Taqqoslash", [27, 28, 24], "tahlil", "63",
  "Fikr: «BMT 1995-yilda Parijda «Bag‘rikenglik tamoyillari deklaratsiyasi»ni qabul qilib, 21-fevralni Xalqaro bag‘rikenglik kuni deb e’lon qildi». Fikrdagi xatolar qaysi javobda to‘liq tuzatilgan?",
  ["Deklaratsiyani YuNESKO qabul qilgan; Xalqaro bag‘rikenglik kuni – 16-noyabr",
   "Deklaratsiya 1999-yilda qabul qilingan; Xalqaro bag‘rikenglik kuni – 16-noyabr",
   "Deklaratsiyani YuNESKO Nyu-Yorkda qabul qilgan; 21-fevral to‘g‘ri ko‘rsatilgan",
   "Deklaratsiyani BMT qabul qilgani to‘g‘ri; 21-fevral – Xalqaro ona tili kuni"],
  "Fikrda yil (1995) va shahar (Parij) to‘g‘ri, ammo ikki xato bor: deklaratsiyani BMT emas, YuNESKO qabul qilgan; Xalqaro bag‘rikenglik kuni 21-fevral emas, 16-noyabr (21-fevral — Xalqaro ona tili kuni).",
  "1999 — ona tili kuni e’lon qilingan yil; Nyu-York darslikda yo‘q va 21-fevral bag‘rikenglik kuni emas; deklaratsiyani BMTga nisbat berish xatoni qoldiradi.")
N(96, 4, "Qo‘llash", [42, 40, 41], "tahlil", "64–65",
  "Qo‘mita nomida «millatlararo munosabatlar» va «xorijiy mamlakatlar bilan do‘stlik aloqalari» yo‘nalishlari bor. Darslikka ko‘ra, qo‘mita qaysi tuzilmalarni qo‘llab-quvvatlash orqali bu yo‘nalishlarni amalga oshiradi?",
  ["Milliy-madaniy markazlar va do‘stlik jamiyatlarini", "Viloyat hokimliklari va mahalla yig‘inlarini",
   "Oliy o‘quv yurtlari va teleradio kanallarini", "Ijodiy uyushmalar va xorijiy elchixonalarni"],
  "Darslikka ko‘ra, qo‘mita mamlakatda faoliyat yuritayotgan milliy-madaniy markazlar hamda do‘stlik jamiyatlarini qo‘llab-quvvatlashda tayanch bo‘ladi: MMMlar millatlararo munosabatlar yo‘nalishiga, do‘stlik jamiyatlari xorijiy mamlakatlar bilan do‘stlik aloqalari yo‘nalishiga mos keladi.",
  "Hokimlik, mahalla, OTM, teleradio va elchixonalar qo‘mita qo‘llab-quvvatlaydigan tuzilmalar sifatida darslikda ko‘rsatilmagan.")
N(45, 4, "Sabab-oqibat", [16, 21, 22], "tahlil", "62–63",
  "1992-yilda O‘zbekistonda 10 ta MMM ish olib borgan va shu yili Respublika Baynalmilal madaniyat markazi tashkil etilgan. Darslik ma’lumotlariga ko‘ra, bu ikki fakt o‘rtasidagi bog‘liqlik qaysi?",
  ["Ko‘payayotgan markazlar faoliyatini muvofiqlashtirib, ularga uslubiy yordam beruvchi markaz kerak edi",
   "Baynalmilal markaz tuzilgach, 10 ta MMM faoliyati to‘xtatilib, yagona markazga birlashtirildi",
   "10 ta MMM birlashib, Millatlararo munosabatlar va do‘stlik aloqalari qo‘mitasini tuzdi",
   "Baynalmilal markaz YuNESKO qarori bilan tuzilib, MMMlarni xorijiy tashkilotlarga bo‘ysundirdi"],
  "Mustaqillikdan keyin MMMlar soni ortib, 1992-yilda 10 taga yetgan. Shu yili tuzilgan Baynalmilal markaz ular faoliyatini muvofiqlashtirib, tashkiliy va uslubiy yordam ko‘rsatgan; demak markaz ko‘payayotgan MMMlarni yagona tizimga keltirish ehtiyojiga javob bo‘lgan.",
  "MMMlar to‘xtatilmagan, aksincha ko‘paygan (138 taga yetgan); qo‘mita 2017-yilda tuzilgan; YuNESKO qarori va xorijga bo‘ysundirish darslikda yo‘q.")
N(69, 4, "Qo‘llash", [35, 34, 9, 36], "tahlil", "61, 64",
  "Fikr: «O‘zbekistonda ta’lim 130 dan ortiq millatning har birining tilida olib boriladi, bunga barcha oliy o‘quv yurtlarida turli millat talabalari o‘qishi dalil bo‘ladi». Fikrga to‘g‘ri baho bergan javobni toping.",
  ["Ta’lim 7 tilda olib boriladi; talabalarning turli millatga mansubligi ta’lim tillari soniga dalil emas",
   "Ta’lim 12 tilda olib boriladi; talabalar haqidagi dalil esa fikrni to‘liq tasdiqlaydi",
   "Fikr to‘g‘ri, faqat millatlar soni 130 emas, 138 ta deb ko‘rsatilishi kerak",
   "Ta’lim 10 dan ortiq tilda olib boriladi; talabalar haqidagi dalil fikrni qisman tasdiqlaydi"],
  "Darslikka ko‘ra, ta’lim 7 tilda (o‘zbek, qoraqalpoq, rus, qozoq, turkman, tojik, qirg‘iz) olib boriladi — bu 130 dan ortiq millat sonidan ancha kam. Turli millat talabalarining oliy o‘quv yurtlarida o‘qishi ularning qaysi tilda ta’lim olishini isbotlamaydi, ya’ni dalil xulosaga mos emas.",
  "12 — teleradio, 10 dan ortiq — matbuot tillari soni; 138 — MMMlar soni, millatlar soni emas.")
N(68, 4, "Taqqoslash", [13, 22, 42], "tahlil", "62–65",
  "Tuzilma va uning vazifasini moslang: 1) MMMlar; 2) Baynalmilal madaniyat markazi; 3) 2017-yilgi qo‘mita. a) MMMlar faoliyatini muvofiqlashtirish, uslubiy yordam; b) MMM va do‘stlik jamiyatlarini qo‘llab-quvvatlashga tayanch; c) millatlarning madaniy ehtiyojlarini qondirish.",
  ["1c, 2a, 3b", "1a, 2c, 3b", "1c, 2b, 3a", "1b, 2a, 3c"],
  "MMMlar turli millat vakillarining madaniy ehtiyojlarini qondiradi (1c); Baynalmilal markaz ular faoliyatini muvofiqlashtirib, tashkiliy-uslubiy yordam ko‘rsatgan (2a); 2017-yilda tuzilgan qo‘mita MMM va do‘stlik jamiyatlarini qo‘llab-quvvatlashda davlat va jamoat hamkorligiga tayanch bo‘ladi (3b).",
  "Markaz va qo‘mita vazifalarini almashtirish yoki MMMlarga muvofiqlashtirish vazifasini berish darslikka zid.")

# ============================ 5-DARAJA (MS+) ============================
N(42, 5, "Manba tahlili", [5, 9, 18], "baholash", "61–62",
  "«O‘zbekiston xalqini millatidan qat’i nazar, O‘zbekiston Respublikasining fuqarolari tashkil etadi» (1992-yilgi Konstitutsiya, 8-modda). Shu qoida va darslik ma’lumotlari asosida qaysi xulosa eng asosli?",
  ["Xalqqa mansublik millatga emas, fuqarolikka bog‘liq; shu bois 130 dan ortiq millat vakillari teng huquqli",
   "Xalq tarkibi millatlar ulushiga qarab belgilanadi; ko‘pchilik millat alohida huquqqa ega bo‘ladi",
   "Har bir millat alohida xalq hisoblanadi; shuning uchun har biriga milliy-madaniy markaz ochiladi",
   "Fuqarolik millatga qarab beriladi; shu bois aholining faqat 80 % i xalq tarkibiga kiradi"],
  "Parchadagi asosiy so‘z — «millatidan qat’i nazar»: xalqni millat emas, fuqarolik birlashtiradi. Darslikka ko‘ra, 130 dan ortiq millat va elat vakillari barcha fuqarolar qatori bir xil huquq va majburiyatlarga ega. Demak, aholining 80 % i o‘zbek bo‘lishi boshqa millat vakillarining xalq tarkibidagi o‘rnini kamaytirmaydi. Xulosa: 8-modda ko‘pmillatli jamiyatda teng huquqlilikning huquqiy asosidir.",
  "Millat ulushiga ko‘ra huquq berish, har millatni alohida xalq deb hisoblash yoki fuqarolikni millatga bog‘lash parchadagi «millatidan qat’i nazar» iborasiga bevosita zid.",
  ms="manba")
N(73, 5, "Manba tahlili", [40, 41, 21, 22], "tahlil", "62–64",
  "«...millatlararo barqarorlikni yuksaltirish maqsadida 2017-yil 19-mayda ... farmoni qabul qilindi. Farmonga muvofiq Baynalmilal madaniyat markazi negizida ... qo‘mitasi tashkil etildi». Parcha va mavzudagi boshqa faktlar asosida qaysi xulosa to‘g‘ri?",
  ["Qo‘mita 1992-yildan MMMlarni muvofiqlashtirib kelgan tuzilma negizida, uning tajribasiga tayanib tuzildi",
   "Farmon qo‘mitani tugatib, uning o‘rnida 1992-yilda Respublika Baynalmilal madaniyat markazini tuzdi",
   "Qo‘mita tuzilishi bilan milliy-madaniy markazlar faoliyati to‘xtatilib, vazifalari davlatga o‘tdi",
   "Farmon faqat xorijiy davlatlar bilan iqtisodiy aloqalarni kengaytirish maqsadida qabul qilingan"],
  "Parchada qo‘mita Baynalmilal madaniyat markazi «negizida» tuzilgani aytiladi. Mavzudan ma’lumki, bu markaz 1992-yilda tashkil etilib, MMMlar faoliyatini muvofiqlashtirib, tashkiliy-uslubiy yordam ko‘rsatib kelgan. Demak, qo‘mita yangi bo‘sh joyda emas, 25 yillik tajribaga ega tuzilma asosida vujudga kelgan va uning vazifasini yuqoriroq darajada davom ettirgan.",
  "Markaz qo‘mitadan oldin (1992) mavjud bo‘lgan, uni farmon tuzmagan; MMMlar to‘xtatilmagan — qo‘mita ularni qo‘llab-quvvatlaydi; farmon maqsadi parchada «millatlararo barqarorlik» deb ko‘rsatilgan, iqtisodiy aloqalar emas.",
  ms="manba")
N(47, 5, "Manba tahlili", [43, 44, 39, 1], "baholash", "64–65",
  "«2017-yilda Toshkentdagi «Bobur» bog‘iga «Do‘stlik» bog‘i nomi berilib, bog‘ning markaziga Ikkinchi jahon urushi yillarida turli millatga mansub yetim bolalarni asrab olgan ... Shomahmudovlar oilasi haykali ko‘chirib keltirilgan». Bu qaror mavzudagi qaysi g‘oya va davr bilan bog‘liq?",
  ["Millatlararo do‘stlik ramzini ulug‘lash; millatlararo munosabatlardagi yangi davr",
   "Faqat bir oilaning xizmatini ulug‘lash; dastlabki MMMlar tuzilgan davr",
   "Xalqaro ona tili kunini nishonlash; YuNESKO qarorlari qabul qilingan davr",
   "Bog‘ni qayta rejalashtirish; Respublika Baynalmilal madaniyat markazi tuzilgan davr"],
  "Parchada bog‘ga «Do‘stlik» nomi berilgani va markaziga turli millat yetim bolalarini asrab olgan oila haykali qo‘yilgani aytiladi — bu ikkalasi millatlararo do‘stlik va totuvlikni ulug‘lashdir. Voqea 2017-yilda, ya’ni Harakatlar strategiyasi va 19-may farmoni bilan boshlangan «yangi davr»da sodir bo‘lgan. Shu sababli qaror shaxsiy xizmatni emas, millatlararo do‘stlik ramzini ulug‘lash siyosatining bir qismi sifatida baholanadi.",
  "1989 va 1992-yillar, YuNESKO qarorlari boshqa davrga oid; qarorni faqat bir oila xizmati yoki texnik rejalashtirish bilan izohlash parchadagi «Do‘stlik» nomi va haykal mazmunini e’tiborsiz qoldiradi.",
  ms="manba")
N(43, 5, "Manba tahlili", [10, 35, 6, 36, 18], "tahlil", "61–62, 64",
  "«...barcha millat va elatlarning tillari, urf-odatlari va an’analari hurmat qilinishini ta’minlaydi» (4-modda). Qaysi faktlar qoida bajarilishini ko‘rsatadi? 1) ta’lim 7 tilda; 2) «Maslennitsa», «Sabanto‘y» nishonlanadi; 3) aholining 80 % i o‘zbek; 4) teleradio 12 tilda; 5) 1995-yilgi deklaratsiya.",
  ["1, 2, 4", "1, 3, 4", "2, 3, 5", "1, 4, 5"],
  "Parchada ikki yo‘nalish bor: tillar va urf-odat-an’analar hurmati. Ta’limning 7 tilda va teleradioning 12 tilda olib borilishi tillar hurmatining, turli xalqlar bayramlarining nishonlanishi esa urf-odat va an’analar hurmatining amaldagi ifodasidir. Aholi tarkibi — statistik holat, qoidaning bajarilishi emas; 1995-yilgi deklaratsiya — YuNESKO hujjati, O‘zbekiston Konstitutsiyasining amaliyoti emas.",
  "3 yoki 5 raqami bor variantlar noto‘g‘ri: biri qoidaning bajarilishini emas, aholi tarkibini, ikkinchisi xalqaro tashkilot qarorini ko‘rsatadi.",
  ms="manba")
N(92, 5, "Manba tahlili", [31, 30], "tahlil", "63",
  "«...O‘zbekistonni Vatan tutdilar. Ularning hozirgi avlodlari uchun esa O‘zbekiston ona Vatanga aylandi. Chunki ular shu yerda tug‘ilib kamolga yetdilar...». Parchadagi «Vatan tutdilar» va «ona Vatanga aylandi» iboralarining farqi nimani ko‘rsatadi?",
  ["Birinchi avlod bu yurtni sitam yillarida Vatan deb qabul qilgan, keyingi avlod esa shu yerda tug‘ilgan",
   "Birinchi avlod O‘zbekistonda tug‘ilgan, keyingi avlod esa sitam yillarida bu yerga ko‘chib kelgan",
   "Ikki ibora sinonim bo‘lib, ikkalasi ham faqat 1989-yilda MMM tuzgan xalqlarga tegishli",
   "Birinchi avlod O‘zbekistonni vaqtinchalik boshpana deb bilgan, keyingi avlod esa uni tark etgan"],
  "Parchadan oldin qatag‘on va Ikkinchi jahon urushi yillarida sitam ko‘rgan koreyslar, nemislar, turklar, polyaklar, greklar, qrim-tatarlar haqida gap boradi. Ular uchun O‘zbekiston tanlangan, qabul qilingan Vatan («Vatan tutdilar»). Avlodlari esa shu yerda tug‘ilib kamolga yetgani uchun O‘zbekiston ularning ona Vatani. Demak, iboralar ikki avlodning yurt bilan bog‘lanish tarzidagi farqni ko‘rsatadi.",
  "Avlodlar tartibini teskari qo‘yish parchadagi «chunki ular shu yerda tug‘ildi» izohiga zid; 1989-yilgi MMM asoschilari boshqa ro‘yxat; «tark etgan» degan fikr parchada yo‘q.",
  ms="manba")
N(44, 5, "Taqqoslash", [9, 35, 36, 17, 37], "baholash", "61–62, 64",
  "Darslikka ko‘ra: mamlakatda 130 dan ortiq millat yashaydi; ta’lim 7 tilda, teleradio 12 tilda olib boriladi; 138 ta MMM faoliyat yuritadi. Bu faktlardan qaysi umumlashma kelib chiqadi?",
  ["Davlat ko‘pmillatli aholining madaniy va til ehtiyojlariga sharoit yaratib, totuvlikni mustahkamlaydi",
   "Har bir millat o‘z tilida ta’lim oladi va har bir millat uchun alohida MMM ochilgan",
   "Teleradio tillari soni ta’lim tillaridan kam, shu sababli MMMlar ko‘paytirilgan",
   "MMMlar soni millatlar soniga teng bo‘lgani uchun barcha millatlar teng huquqli"],
  "To‘rt faktni solishtirsak: millatlar ko‘p (130 dan ortiq), ta’lim va OAV bir necha asosiy tilda (7 va 12), madaniy ehtiyojlar esa 138 ta MMM orqali qondiriladi. Darslik ko‘p tilda ta’lim va OAV totuvlikni mustahkamlashga xizmat qiladi, MMMlar madaniy ehtiyojni qondiradi, deydi. Demak, umumlashma — davlat turli millatlarning til va madaniy ehtiyojlariga sharoit yaratadi.",
  "7 til 130 dan ortiq millatdan ancha kam — «har bir millat o‘z tilida» degan fikr noto‘g‘ri; 12 ta teleradio tili 7 ta ta’lim tilidan ko‘p; 138 va 130 dan ortiq — turli ko‘rsatkichlar, ular tenglashtirilmaydi.",
  ms="kop_faktli")
N(46, 5, "Taqqoslash", [5, 10, 41, 17, 38], "tahlil", "61–64",
  "Faktlarni darslik mantiqidagi o‘rni bilan moslang: 1) Konstitutsiyaning 8- va 4-moddalari; 2) 2017-yilda tuzilgan qo‘mita; 3) 138 ta milliy-madaniy markaz. a) huquqiy kafolat; b) davlat darajasidagi tuzilma; c) madaniy ehtiyojni qondiruvchi jamoat tuzilmalari.",
  ["1a, 2b, 3c", "1b, 2a, 3c", "1c, 2b, 3a", "1a, 2c, 3b"],
  "Darslikda millatlararo totuvlik tizimi uch qatlamda ko‘rinadi. Konstitutsiyaning 8- va 4-moddalari 130 dan ortiq millat uchun totuvlik kafolati — huquqiy asos (1a). Prezident farmoni bilan tuzilgan qo‘mita davlat idoralari va jamoat tashkilotlari hamkorligini ta’minlovchi davlat tuzilmasi (2b). MMMlar turli millatlarning madaniy ehtiyojlarini qondiruvchi, qo‘mita qo‘llab-quvvatlaydigan jamoat tuzilmalari (3c).",
  "Konstitutsiyani tuzilma deb, qo‘mitani huquqiy kafolat deb yoki MMMlarni davlat organi deb ko‘rsatish darslikdagi rollarni almashtiradi.",
  ms="kop_faktli")
N(65, 5, "Taqqoslash", [47, 14, 41], "baholash", "62–64",
  "Xulosa: «Milliy-madaniy markazlar harakati mustaqillikdan oldin boshlanib, 2017-yilda tashkiliy jihatdan yangi bosqichga ko‘tarildi». Qaysi faktlar juftligi bu xulosaning ikkala qismini ham asoslaydi?",
  ["1989-yilda dastlabki MMMlar tuzilgani; 2017-yilda Baynalmilal markaz negizida qo‘mita tuzilgani",
   "1992-yilda 10 ta MMM ishlagani; 1995-yilda YuNESKO bag‘rikenglik deklaratsiyasini qabul qilgani",
   "1989-yilda dastlabki MMMlar tuzilgani; 1992-yilda Respublika Baynalmilal madaniyat markazi tuzilgani",
   "Harakatlar strategiyasida totuvlikka e’tibor qaratilgani; 2017-yil 19-mayda farmon qabul qilingani"],
  "Xulosa ikki qismdan iborat. Birinchi qism — harakat mustaqillikdan (1991) oldin boshlangan — 1989-yilda dastlabki MMMlar tuzilgani bilan isbotlanadi. Ikkinchi qism — 2017-yilda tashkiliy yangi bosqich — Baynalmilal markaz negizida qo‘mita tuzilgani bilan isbotlanadi. Faqat shu juftlik ikkala qismni birga asoslaydi.",
  "1992 va 1995-yillardagi faktlar mustaqillikdan keyin bo‘lgan; 1989 va 1992 juftligi 2017-yilni asoslamaydi; strategiya va farmon faqat ikkinchi qismga tegishli, birinchi qismni isbotlamaydi.",
  ms="kop_faktli")
N(55, 5, "Taqqoslash", [14, 7, 30, 18, 35, 6], "tahlil", "61–64",
  "Qaysi xalq haqida berilgan uchala ma’lumot ham darslikka mos?",
  ["Koreyslar: dastlabki MMMni tuzgan; «Soller»ni nishonlaydi; sitam yillarida O‘zbekistonni Vatan tutgan",
   "Qozoqlar: dastlabki MMMni tuzgan; aholining 4,9 % ini tashkil etadi; ta’lim ularning tilida ham bor",
   "Ruslar: «Maslennitsa»ni nishonlaydi; aholining 3,8 % ini tashkil etadi; dastlabki MMMni tuzgan",
   "Uyg‘urlar: «Sayil»ni nishonlaydi; ta’lim ularning tilida ham bor; sitam yillarida Vatan tutgan"],
  "Koreyslar uch ro‘yxatda ham uchraydi: 1989-yilda dastlabki MMMlarni tuzganlar (koreyslar, qozoqlar, yahudiylar, armanlar), bayramlari nishonlanadigan xalqlar («Soller», «Ovol – tano») va qatag‘on hamda urush yillarida O‘zbekistonni Vatan tutganlar (koreyslar, nemislar, turklar, polyaklar, greklar, qrim-tatarlar). Har bir ma’lumot darslikdagi alohida faktga mos.",
  "Qozoqlar ulushi 3,6 % (4,9 % — tojiklar); ruslar dastlabki MMM tuzganlar qatorida yo‘q; uyg‘ur tili ta’lim tillari ro‘yxatiga kirmaydi.",
  ms="kop_faktli")
N(93, 5, "Fakt", [24, 27, 28, 25, 23], "tahlil", "63",
  "Qaysi fikrlar to‘g‘ri? 1) 21-fevralni YuNESKO Bosh konferensiyasi 1999-yilda e’lon qilgan; 2) bag‘rikenglik deklaratsiyasi Parijda qabul qilingan; 3) 16-noyabrni YuNESKO e’lon qilgan; 4) ona tili kuni 2000-yildan 195 ta davlatda nishonlanadi; 5) Baynalmilal markaz shu kunlardan birini o‘tkazadi.",
  ["1, 2, 4, 5", "1, 2, 3, 5", "2, 3, 4, 5", "1, 3, 4, 5"],
  "Xalqaro ona tili kunini YuNESKO Bosh konferensiyasining 30-sessiyasi 1999-yilda e’lon qilgan, u 2000-yildan 195 ta a’zo davlatda nishonlanadi. «Bag‘rikenglik tamoyillari deklaratsiyasi» 1995-yilda Parijda qabul qilingan. Baynalmilal markaz Xalqaro ona tili kunini til bayrami sifatida o‘tkazadi. 16-noyabrni esa YuNESKO emas, BMT e’lon qilgan, shuning uchun 3-fikr xato.",
  "3 raqami bor barcha variantlar noto‘g‘ri: ikki xalqaro tashkilot qarorlarini almashtirish tipik xato.",
  ms="kop_faktli")
N(88, 5, "Sabab-oqibat", [12, 15, 11, 17], "tahlil", "62",
  "Darslikka ko‘ra, mustaqillikning ilk kunlaridan ishlab chiqilgan milliy siyosat, MMMlar ravnaqi va milliy bag‘rikenglik o‘rtasidagi bog‘liqlik qaysi javobda to‘g‘ri?",
  ["Siyosat MMMlarga keng imkoniyat yaratdi, ularning soni ortdi va bag‘rikenglikning barqaror rivojiga zamin bo‘ldi",
   "MMMlar soni ortgani uchun O‘zbekiston mustaqillikka erishib, milliy siyosatini ishlab chiqdi",
   "1989-yilgi dastlabki MMMlar milliy siyosatni ishlab chiqib, bag‘rikenglikni qonun bilan joriy etdi",
   "Milliy siyosat MMMlar sonini cheklab, bag‘rikenglikni faqat davlat tuzilmalari orqali ta’minladi"],
  "Darslikda ikki bog‘lanish bor: mustaqillikdan keyin MMMlarning samarali faoliyati uchun keng imkoniyatlar yaratildi va natijada ularning soni yil sayin ortdi (10 tadan 138 taga); mustaqillikning ilk kunlaridanoq ishlab chiqilgan milliy siyosat esa milliy bag‘rikenglikning barqaror rivojlanishiga zamin yaratdi. Bu zanjirda siyosat — sabab, MMMlar ravnaqi — jarayon, barqaror bag‘rikenglik — natija.",
  "Sabab va oqibatni teskari qo‘yish (MMMlar → mustaqillik), siyosatni 1989-yilgi markazlarga nisbat berish yoki MMMlarni cheklangan deb ko‘rsatish darslikka zid.",
  ms="sabab_oqibat")
N(89, 5, "Sabab-oqibat", [4, 29, 27], "tahlil", "61, 63",
  "Darslik mantiqiga ko‘ra zanjirning bo‘sh bo‘g‘inini toping: neofashizm bosh ko‘tarishi, sivilizatsiyalararo to‘qnashuvlar → ? → YuNESKO «Bag‘rikenglik tamoyillari deklaratsiyasi»ni qabul qiladi.",
  ["Millatlararo totuvlik va dinlararo bag‘rikenglik dunyoning eng dolzarb muammolaridan biriga aylanadi",
   "O‘zbekistonda dastlabki milliy-madaniy markazlar tuzilib, ularning soni 138 taga yetadi",
   "BMT 21-fevralni Xalqaro bag‘rikenglik kuni deb e’lon qilib, uni 195 ta davlatda nishonlaydi",
   "YuNESKO Bosh konferensiyasining 30-sessiyasi Xalqaro ona tili kunini e’lon qiladi"],
  "Darslikning 61-betida neofashizm va sivilizatsiyalararo to‘qnashuvlar millatlararo totuvlik g‘oyasini dolzarb qilishi aytiladi. 63-betda esa «millatlararo totuvlik va dinlararo bag‘rikenglik g‘oyasi dunyoda eng dolzarb muammolardan biridir. Shu munosabat bilan YuNESKO 1995-yil ... deklaratsiyani qabul qildi» deyiladi. Ikki fikrni bog‘lasak, o‘rta bo‘g‘in — muammoning global dolzarbligi.",
  "O‘zbekistondagi MMMlar xalqaro deklaratsiyaga sabab emas; 21-fevral — ona tili kuni va u bag‘rikenglik kuni emas; ona tili kuni 1999-yilda, ya’ni deklaratsiyadan keyin e’lon qilingan.",
  ms="sabab_oqibat")
N(90, 5, "Sabab-oqibat", [39, 40, 41], "tahlil", "64",
  "Darslikka ko‘ra, 2017-yil 19-maydagi farmon qabul qilinishiga qaysi omillar asos bo‘lgan?",
  ["Harakatlar strategiyasida totuvlikka alohida e’tibor qaratilgani, tinchlik va barqarorlikni mustahkamlash zarurati",
   "Milliy-madaniy markazlar sonining keskin kamaygani va Baynalmilal markazning tugatilishi zarurati",
   "YuNESKO Bosh konferensiyasi 30-sessiyasining O‘zbekistonga yo‘llagan maxsus talabi",
   "1989-yilda tuzilgan dastlabki MMMlarning yangi qo‘mita tuzishni talab qilgani"],
  "Darslikda farmondan oldin 2017–2021-yillarga mo‘ljallangan Harakatlar strategiyasida millatlararo totuvlikni ta’minlashga alohida e’tibor qaratilgani aytiladi; farmon esa «tinchlikni yanada mustahkamlash, millatlararo barqarorlikni yuksaltirish maqsadida» qabul qilingan. Demak, umumiy strategik ustuvorlik va barqarorlik zarurati farmonning asosi bo‘lgan.",
  "MMMlar kamaymagan, aksincha 138 taga yetgan; Baynalmilal markaz tugatilmagan, qo‘mita uning negizida tuzilgan; YuNESKO talabi va 1989-yilgi markazlar talabi darslikda yo‘q.",
  ms="sabab_oqibat")
N(81, 5, "Sabab-oqibat", [2, 10, 6], "tahlil", "61–62",
  "Darslik mantiqiga ko‘ra «g‘oya talabi → konstitutsiyaviy kafolat → amaldagi natija» zanjiri qaysi javobda to‘g‘ri tiklangan?",
  ["Barcha millatlar tili, bayramlari rivoji talabi → 4-modda → «Maslennitsa», «Sayil» bayramlari nishonlanadi",
   "Barcha millatlar tili, bayramlari rivoji talabi → 8-modda → dastlabki MMMlar 1989-yilda tuziladi",
   "Yagona madaniyatga qo‘shilish talabi → 4-modda → ta’lim faqat davlat tilida olib boriladi",
   "Fuqarolar teng huquqliligi talabi → Harakatlar strategiyasi → 1995-yilda deklaratsiya qabul qilinadi"],
  "Millatlararo totuvlik g‘oyasi barcha millat va elatlarning tili, urf-odati, an’analari va bayramlari rivojlanishini talab etadi. Konstitutsiyaning 4-moddasi aynan shu talabni kafolatlaydi: davlat tillar, urf-odat va an’analar hurmatini ta’minlab, rivojiga sharoit yaratadi. Natijada ruslarning «Maslennitsa», uyg‘urlarning «Sayil» kabi bayramlari O‘zbekistonda nishonlanadi.",
  "8-modda xalq tarkibi haqida, 1989-yilgi MMMlar esa mustaqillikdan va amaldagi Konstitutsiyadan oldin tuzilgan; «yagona madaniyat» talabi g‘oyaga zid; Harakatlar strategiyasi 2017-yilniki, 1995-yilgi YuNESKO hujjatiga sabab bo‘la olmaydi.",
  ms="sabab_oqibat")
N(25, 5, "Xronologiya", [21, 16, 43, 41, 27], "tahlil", "62–65",
  "Qaysi voqealar bir yilda sodir bo‘lgan? 1) Respublika Baynalmilal madaniyat markazi tuzildi; 2) «Bobur» bog‘iga «Do‘stlik» nomi berildi; 3) 10 ta MMM ish olib bordi; 4) Millatlararo munosabatlar qo‘mitasi tuzildi; 5) «Bag‘rikenglik tamoyillari deklaratsiyasi» qabul qilindi.",
  ["1 va 3; 2 va 4", "1 va 5; 2 va 4", "1 va 3; 4 va 5", "3 va 5; 1 va 2"],
  "Har bir voqeani yilga bog‘laymiz: Baynalmilal markaz — 1992, «Do‘stlik» bog‘i — 2017, 10 ta MMM — 1992, qo‘mita — 2017, deklaratsiya — 1995. Demak, bir yilda 1 va 3 (1992) hamda 2 va 4 (2017) sodir bo‘lgan. 5-voqea (1995) hech qaysi voqea bilan bir yilga to‘g‘ri kelmaydi.",
  "5 raqami bor juftliklar noto‘g‘ri, chunki 1995-yilda boshqa sanalgan voqea yo‘q; 1 va 2 juftligi 1992 va 2017-yillarni aralashtiradi.",
  ms="xronologik")
N(26, 5, "Xronologiya", [27, 14, 21, 24, 43], "tahlil", "62–65",
  "Voqealar xronologik tartibda joylashtirilsa, uchinchi o‘rinda qaysi biri turadi: Xalqaro ona tili kuni e’lon qilinishi; dastlabki MMMlar tuzilishi; «Do‘stlik» bog‘i nomlanishi; «Bag‘rikenglik tamoyillari deklaratsiyasi»; Respublika Baynalmilal madaniyat markazi tashkil etilishi?",
  ["«Bag‘rikenglik tamoyillari deklaratsiyasi»", "Respublika Baynalmilal madaniyat markazi tashkil etilishi",
   "Xalqaro ona tili kuni e’lon qilinishi", "«Do‘stlik» bog‘ining nomlanishi"],
  "Yillar: dastlabki MMMlar — 1989, Baynalmilal markaz — 1992, deklaratsiya — 1995, Xalqaro ona tili kuni e’lon qilinishi — 1999, «Do‘stlik» bog‘i — 2017. Tartib: 1989 → 1992 → 1995 → 1999 → 2017, demak uchinchi o‘rinda 1995-yilgi YuNESKO deklaratsiyasi turadi.",
  "Baynalmilal markaz — ikkinchi, ona tili kuni — to‘rtinchi, «Do‘stlik» bog‘i — beshinchi o‘rinda.",
  ms="xronologik")
N(27, 5, "Xronologiya", [24, 25, 21, 14, 41, 43], "tahlil", "62–65",
  "Qaysi juftlikda ikkinchi voqea birinchisining bevosita davomi bo‘lib, undan keyin sodir bo‘lgan?",
  ["Xalqaro ona tili kuni e’lon qilindi → bu kun 195 ta a’zo davlatda nishonlana boshladi",
   "Respublika Baynalmilal madaniyat markazi tuzildi → dastlabki milliy-madaniy markazlar paydo bo‘ldi",
   "Millatlararo munosabatlar qo‘mitasi tuzildi → Respublika Baynalmilal madaniyat markazi tashkil etildi",
   "Shomahmudovlar haykali maydonga qaytarildi → «Bobur» bog‘iga «Do‘stlik» nomi berildi"],
  "Xalqaro ona tili kuni 1999-yilda YuNESKO tomonidan e’lon qilingan va 2000-yildan 195 ta a’zo davlatda nishonlanadi: ikkinchi voqea birinchisidan kelib chiqadi va undan keyin sodir bo‘lgan. Boshqa juftliklarda bog‘liqlik bor, lekin ketma-ketlik teskari berilgan.",
  "Dastlabki MMMlar (1989) Baynalmilal markazdan (1992) oldin; qo‘mita (2017) markaz negizida tuzilgan, aksincha emas; bog‘ 2017-yilda nomlangan, haykal 2018-yilda maydonga qaytarilgan.",
  ms="xronologik")
N(28, 5, "Taqqoslash", [14, 15, 47, 16], "baholash", "62",
  "Ikki o‘quvchi bahslashmoqda. Birinchisi: «MMMlar faqat mustaqillik yillarida paydo bo‘lgan». Ikkinchisi: «MMMlar mustaqillikdan oldin paydo bo‘lgan, mustaqillik ularning rivojiga ta’sir qilmagan». Darslik asosida bahs qanday hal etiladi?",
  ["Ikkalasi ham qisman xato: markazlar 1989-yilda tuzilgan, ammo chinakam ravnaqi mustaqillikdan keyin boshlangan",
   "Birinchisi haq: dastlabki markazlar 1992-yilda Baynalmilal markaz bilan birga tuzilgan",
   "Ikkinchisi haq: markazlar 1989-yilda tuzilib, keyingi davrda soni o‘zgarmagan",
   "Ikkalasi ham haq: markazlar 1989-yilda tuzilgan va 2017-yilgacha faqat 10 ta bo‘lgan"],
  "Darslikka ko‘ra, dastlabki MMMlar 1989-yilda, ya’ni mustaqillikdan oldin tuzilgan — bu birinchi o‘quvchi fikrini rad etadi. Shu bilan birga, «bu markazlarning chinakam rivojlanishi va ravnaq topishi O‘zbekiston mustaqillikka erishgandan keyin boshlandi», soni 1992-yildagi 10 tadan 138 taga yetdi — bu ikkinchi o‘quvchi fikrini rad etadi. Demak, har biri haqiqatning faqat bir qismini ko‘radi.",
  "Markazlar 1992-yilda paydo bo‘lmagan; ularning soni o‘zgarmagan emas, ortgan; 10 ta — faqat 1992-yil holati.",
  ms="ziddiyat")
N(83, 5, "Taqqoslash", [43, 44], "baholash", "65",
  "Matn: «2018-yilda «Bobur» bog‘iga «Xalqlar do‘stligi» nomi berilib, qatag‘on yillarida surgun qilinganlarni yashirgan Shomahmudovlar oilasi haykali u yerga ko‘chirildi». Matndagi xatolarni to‘liq tuzatgan javobni toping.",
  ["2017-yilda; «Do‘stlik» bog‘i nomi; urush yillarida turli millat yetim bolalarini asrab olgan oila",
   "2017-yilda; «Xalqlar do‘stligi» nomi to‘g‘ri; urush yillarida yetim bolalarni asrab olgan oila",
   "2018-yil to‘g‘ri; «Do‘stlik» bog‘i nomi; qatag‘on yillarida surgunlarga yordam bergan oila",
   "2017-yilda; «Do‘stlik» bog‘i nomi; 1989-yilda dastlabki MMMni tuzgan oila"],
  "Matnda uchta xato bor. Bog‘ 2017-yilda nomlangan (2018-yilda haykal «Xalqlar do‘stligi» maydoniga qaytarilgan). Bog‘ga «Xalqlar do‘stligi» emas, «Do‘stlik» nomi berilgan — «Xalqlar do‘stligi» maydonning nomi. Shomahmudovlar oilasi qatag‘on qurbonlarini yashirgani bilan emas, Ikkinchi jahon urushi yillarida turli millat yetim bolalarini asrab olgani bilan mashhur.",
  "Qolgan javoblarda xatolardan kamida bittasi qolgan: maydon va bog‘ nomi, 2018-yil yoki oilaning xizmati noto‘g‘ri; 1989-yilda MMMni oila emas, to‘rt xalq vakillari tuzgan.",
  ms="ziddiyat")
N(24, 5, "Xronologiya", [24, 25], "baholash", "63",
  "Matn: «Xalqaro ona tili kuni YuNESKO Bosh konferensiyasining 30-sessiyasida 2000-yilda e’lon qilinib, 1999-yildan buyon nishonlanib kelinmoqda». Matndagi mantiqiy ziddiyat nimada?",
  ["Kun e’lon qilinmasdan oldin nishonlangan bo‘lib chiqadi; aslida 1999-yilda e’lon qilinib, 2000-yildan nishonlanadi",
   "Kunni YuNESKO emas, BMT e’lon qilgan; matndagi yillar esa to‘g‘ri ko‘rsatilgan",
   "Ona tili kuni 21-fevralda emas, 16-noyabrda nishonlanadi; matndagi yillar to‘g‘ri",
   "Sessiya raqami noto‘g‘ri: kun 1995-yilgi Parij sessiyasida e’lon qilingan"],
  "Matnda yillar almashtirilgan: biror kun e’lon qilinishidan oldin nishonlana boshlashi mumkin emas — bu ichki mantiqiy ziddiyat. Darslikka ko‘ra, YuNESKO Bosh konferensiyasining 30-sessiyasi 1999-yilda 21-fevralni Xalqaro ona tili kuni deb e’lon qilgan, u 2000-yildan 195 ta a’zo davlatda nishonlanadi. Tashkilot va sessiya raqami matnda to‘g‘ri.",
  "YuNESKO to‘g‘ri ko‘rsatilgan; 16-noyabr — Xalqaro bag‘rikenglik kuni; 1995-yil Parij — bag‘rikenglik deklaratsiyasi bilan bog‘liq.",
  ms="ziddiyat")

assert len(OUT) == 100, len(OUT)
json.dump(OUT, open(f"{D}/yakuniy_xom.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for d in range(1, 6):
    q = [t for t in OUT if t["daraja"] == d]
    json.dump(q, open(f"{D}/qism_{d}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(d, len(q))
