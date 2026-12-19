#!/usr/bin/env python3
"""Mavzu 02: asl.json + tahrirlar + yangi savollar → qism_1..5.json va yakuniy_xom.json"""
import json, re
P = "/opt/claude-navbat/ish/5/ish_mat/02/"
asl = {t["asl_id"].split("#")[1]: t for t in json.load(open(P + "asl.json", encoding="utf-8"))["testlar"]}
xar = json.load(open(P + "xarita.json", encoding="utf-8"))
EL = {e["id"]: e for e in xar["elementlar"]}


def bet(be):
    s = set()
    for b in be:
        for x in re.split(r"[–-]", EL[b]["bet"]):
            s.add(int(x))
    lo, hi = min(s), max(s)
    return str(lo) if lo == hi else f"{lo}–{hi}"


def E(*n):
    return [f"E02-{x:02d}" for x in n]


KOG = {1: "eslash", 2: "tushunish", 3: "qo‘llash", 4: "tahlil", 5: "tahlil"}

# ---- asl savollar: num -> (daraja, tur, be, holat, distraktor_izoh, overrides) ----
K = {}
def k(num, d, tur, be, holat, dist, kog=None, **ov):
    K[num] = dict(daraja=d, tur=tur, be=be, holat=holat, dist=dist, kog=kog or KOG[d], ov=ov)

k("001", 1, "Fakt", E(1), "saqlandi", "VI sessiyada 1991-yil 31-avgustda mustaqillik e’lon qilingan, VIII sessiyada bayroq qonuni, XI sessiyada Konstitutsiya qabul qilingan.")
k("002", 1, "Tushuncha", E(8), "saqlandi", "Markaziy nazorat qo‘mitasi — Kompartiya organi; Ichki ishlar vazirligi va Davlat xavfsizligi komiteti 25-avgust farmoni bilan respublika tasarrufiga olingan idoralar.")
k("003", 1, "Fakt", E(9), "saqlandi", "Iqtisodiy erkinlik berish yoki Kompartiya faoliyatini to‘xtatish GKChP maqsadiga zid; darslik GKChP maqsadini xalqlarning mustaqillikka erishishiga yo‘l qo‘ymaslik deb ko‘rsatadi.")
k("004", 1, "Fakt", E(12), "saqlandi", "Mudofaa ishlari vazirligi 6-sentabrda tuzilgan; Rayosat, Markaziy nazorat qo‘mitasi va Vazirlar Mahkamasi tasarrufga olinmagan.")
k("005", 1, "Fakt", E(16), "saqlandi", "Bayroq qonuni 1991-yil 18-noyabrda qabul qilingan, Konstitutsiya komissiyasi 1990-yilda tuzilgan, 1-sentabrni Oliy Kengash qarori belgilagan.")
k("006", 1, "Fakt", E(18), "saqlandi", "II sessiyada Deklaratsiya, VIII sessiyada bayroq qonuni, XI sessiyada Konstitutsiya qabul qilingan.")
k("007", 1, "Fakt", E(22), "saqlandi", "26 — Konstitutsiyadagi boblar, 128 — Konstitutsiya moddalari, 64 — Konstitutsiya komissiyasi a’zolari soni.")
k("008", 1, "Fakt", E(25), "saqlandi", "31-avgust — mustaqillik e’lon qilingan kun, 8-dekabr — Konstitutsiya qabul qilingan kun, 20-iyun — Deklaratsiya qabul qilingan kun.")
k("009", 1, "Fakt", E(26), "saqlandi", "6-sentabrda Mudofaa ishlari vazirligi to‘g‘risidagi farmon imzolangan; 31-avgust va 1-sentabr — mustaqillik e’loni va Mustaqillik kuni.")
k("010", 1, "Fakt", E(27), "saqlandi", "Ichki qo‘shinlar 25-avgust farmoni bilan bo‘ysundirilgan, maydonni nomlash farmoni 5-sentabrda imzolangan, ramzlar bo‘yicha qarorlarni Oliy Kengash qabul qilgan.")
k("011", 1, "Fakt", E(30), "saqlandi", "1990-yil 20-iyunda Oliy Kengash yangi Konstitutsiya lozim degan xulosaga kelgan; 1991-yil oktabr–noyabrda dastlabki loyiha tayyorlangan.")
k("012", 1, "Fakt", E(31), "saqlandi", "128 — Konstitutsiya moddalari, 17 — mustaqillik asoslari qonuni moddalari, 80 ga yaqin — sessiyada kiritilgan o‘zgartirishlar soni.")
k("013", 1, "Fakt", E(33), "saqlandi", "Komissiya 1990-yil iyunidan 1992-yil dekabrigacha ishlagan; 1,5 yil, 3,5 yil va 5 yil bu muddatga mos emas.")
k("014", 1, "Fakt", E(34), "saqlandi", "149 — ikkinchi variant, 128 — qabul qilingan matn, 17 — mustaqillik asoslari qonunidagi moddalar soni.")
k("015", 1, "Fakt", E(46), "saqlandi", "1992-yil 2-iyulda gerb, 10-dekabrda madhiya qonuni qabul qilingan; 1991-yil 15-fevralda ramzlar haqida qaror chiqqan.")
k("016", 1, "Fakt", E(47), "saqlandi", "10-dekabrda madhiya qonuni, 8-dekabrda Konstitutsiya, 1991-yil 18-noyabrda bayroq qonuni qabul qilingan.")
k("017", 1, "Fakt", E(12), "tahrirlandi", "Rayosat va Vazirlar Mahkamasi 21-avgustdagi qo‘shma majlisda qatnashgan; Kompartiya MK 28-avgustda Plenum o‘tkazgan.",
  savol="1991-yil 25-avgustda mamlakatimizning to‘la mustaqilligi yo‘lida tamal toshini qo‘ygan muhim hujjatni kim e’lon qildi?",
  izoh="Darslikka ko‘ra, 1991-yil 25-avgustda O‘zbekiston SSR Prezidenti farmon e’lon qilib, respublika IIV va DXKni O‘zbekiston SSR tasarrufiga oldi.")
k("018", 1, "Fakt", E(10), "saqlandi", "Markaziy nazorat qo‘mitasi 28-avgustdagi Plenumda qatnashgan; IIV va DXK majlis o‘tkazmagan, ular 25-avgustda tasarrufga olingan; KPSS MQ — Ittifoq partiya organi.")
k("020", 1, "Fakt", E(37, 53), "tahrirlandi", "XI — Konstitutsiya qabul qilingan sessiya raqami; X va VIII — gerb va bayroq qonunlari qabul qilingan sessiyalar, ular chaqiriq emas.",
  savol="O‘zbekiston Respublikasi Konstitutsiyasini Oliy Kengashning nechanchi chaqirig‘i qabul qilgan?",
  izoh="Konstitutsiyani 1992-yil 8-dekabrda XII chaqiriq Oliy Kengashining XI sessiyasi qabul qilgan. XI — chaqiriq emas, sessiya raqami.")
# 2-daraja
k("021", 2, "Tushuncha", E(51), "saqlandi", "Komissiya, saylov va matbuotdagi e’lon sessiya emas: sessiya — organning yig‘ilish davri.")
k("022", 2, "Tushuncha", E(52), "tahrirlandi", "Yig‘ilish davri — sessiya atamasining ma’nosi; deputat tayinlanmaydi, balki saylanadi; komissiya a’zoligi deputatlik belgisi emas.",
  savol="«Deputat» atamasining ma’nosi qaysi javobda to‘g‘ri berilgan?",
  A="Vakolatli davlat organiga saylangan kishi, vakil", B="Vakolatli organning yig‘ilish o‘tkazadigan davri",
  C="Davlat organiga yuqoridan tayinlangan mansabdor", D="Qonun loyihasini tayyorlovchi komissiya a’zosi", kalit="A",
  izoh="Deputat (lot. deputatus — vakil qilingan, yuborilgan) — vakolatli davlat organiga saylangan kishi, vakil. Oliy Kengash deputatlari Deklaratsiyani ham, mustaqillik qonunini ham moddama-modda muhokama qilgan.")
k("023", 2, "Fakt", E(2), "saqlandi", "KPSS qarorlari, Ittifoq shartnomasi va SSSR Konstitutsiyasi Deklaratsiyada asos sifatida ko‘rsatilmagan.")
k("024", 2, "Fakt", E(4), "saqlandi", "Xususiylashtirish, Ittifoqdan zudlik bilan chiqish va prezidentlik haqida Deklaratsiya muhokamasida gap bormaydi.")
k("025", 2, "Fakt", E(11), "saqlandi", "Kompartiya masalasi 28-avgustda ko‘rilgan, Mustaqillik kuni 31-avgustdagi qaror bilan belgilangan; GKChP hujjatlari qo‘llanmagan, aksincha rad etilgan.")
k("026", 2, "Fakt", E(13), "saqlandi", "Rayosatga qonun loyihasini tayyorlash taklif qilingan; Markaziy nazorat qo‘mitasi — partiya organi; Vazirlar Mahkamasi qo‘shma majlis ishtirokchisi.")
k("027", 2, "Fakt", E(15), "saqlandi", "Bayroq qonuni 18-noyabrda, KPSS tashkilotlaridan chiqish 28-avgustdagi Plenumda; Konstitutsiya 1992-yilda qabul qilingan.")
k("029", 2, "Fakt", E(19), "saqlandi", "Madhiya qonuni 1992-yilda qabul qilingan; Ittifoq shartnomasi va farmonlar to‘plami taklif qilinmagan.")
k("030", 2, "Fakt", E(24), "saqlandi", "«Sovet», «Demokratik», «Mustaqil» so‘zlari qarordagi rasmiy nomda yo‘q.")
k("033", 2, "Fakt", E(36), "saqlandi", "Referendum va yopiq majlis haqida darslikda gap yo‘q; loyiha birinchi marta emas, ikkinchi marta e’lon qilingan.")
k("035", 2, "Fakt", E(39), "saqlandi", "Bayroq qonuni 1991-yilda, gerb qonuni 1992-yil 2-iyulda qabul qilingan; Mustaqillik kuni 1991-yil 31-avgustdagi qaror bilan belgilangan.")
k("036", 2, "Tushuncha", E(41), "saqlandi", "KPSS Nizomi, GKChP qarorlari va Ittifoq shartnomasi mustaqillik g‘oyalariga zid; ramzlar haqidagi hujjatlar Konstitutsiya asosi sifatida tilga olinmagan.")
k("037", 2, "Fakt", E(49), "saqlandi", "Islom Karimov madhiya muallifi emas; Abdulla Oripov — shoir, Mutal Burhonov — bastakor, rollarni almashtirish xato.")
k("040", 2, "Xronologiya", E(21), "saqlandi", "Bayroq, madhiya qonunlari va Konstitutsiya keyinroq — 1991-yil noyabr va 1992-yil dekabrida qabul qilingan.")
k("048", 2, "Fakt", E(44), "ko‘chirildi", "GKChP 1991-yil avgustda paydo bo‘lgan; Prezident farmonlari va Ittifoq namunalari qarorda tilga olinmagan.",
  A="SSSR GKChPning maxsus ko‘rsatmalariga", C="O‘zbekiston SSR Prezidenti farmonlariga", D="Ittifoq hukumati tasdiqlagan namunalarga")
k("054", 2, "Fakt", E(32), "ko‘chirildi", "Ittifoq Oliy Kengashi deputatlari, GKChP a’zolari va KPSS MQ vakillari komissiya tarkibida bo‘lmagan.",
  A="Ittifoq Oliy Kengashining xalq deputatlari", B="Favqulodda holat davlat komiteti a’zolari", C="KPSS Markaziy Qo‘mitasining vakillari", D="Qoraqalpog‘iston va viloyatlar vakillari")
k("055", 2, "Fakt", E(5), "ko‘chirildi", "Sovet davri, xalqaro ittifoqlar yoki faqat iqtisodiy islohotlar tajribasi Deklaratsiyada tilga olinmagan.")
k("056", 2, "Fakt", E(14), "ko‘chirildi", "Referendum va Plenum taklif qilinmagan; farmonda «navbatdagi» emas, «navbatdan tashqari» sessiya deyilgan.")
k("067", 2, "Fakt", E(24, 25), "ko‘chirildi", "Mudofaa ishlari vazirligi 6-sentabrda Prezident farmoni bilan tuzilgan; 31-avgust Mustaqillik kuni emas; Konstitutsiya komissiyasi 1990-yilda tuzilgan.")
k("079", 2, "Fakt", E(45), "ko‘chirildi", "Gerb qonuni 1992-yilda qabul qilingan; Nizomlarni tasdiqlash va madhiya tanlovi ekspert guruhiga topshirilmagan, qonun loyihalari Oliy Kengash qo‘mitalariga yuklangan.")
# 3-daraja
k("045", 3, "Taqqoslash", E(46, 47, 48, 53), "saqlandi", "Bayroq qonuni VI sessiyada emas (unda mustaqillik e’lon qilingan); gerb va madhiya sessiyalarini almashtirish xato.")
k("046", 3, "Taqqoslash", E(34, 35), "saqlandi", "158 moddali variant birinchi, 149 moddali — ikkinchi; 1992-yil kuzi — loyiha muhokamasi vaqti, 128 — qabul qilingan matn.")
k("047", 3, "Sabab-oqibat", E(34, 35), "tahrirlandi", "Darslikda loyihaning Ittifoq Konstitutsiyasiga mos kelmagani yoki rad etilgani aytilmaydi; 128 — qabul qilingan matndagi moddalar soni, 1992-yil kuzi esa muhokama vaqti.",
  savol="Konstitutsiya loyihasining 1991-yil oktabr–noyabrda tayyorlangan dastlabki varianti nima uchun qayta ishlandi va buning natijasi qanday bo‘ldi?",
  A="Loyiha Ittifoq Konstitutsiyasiga mos emas edi; 1992-yil bahorida 149 moddali variant tayyorlandi",
  B="Loyiha hali mukammal emas edi; 1992-yil bahorida 149 moddali ikkinchi variant tayyorlandi",
  C="Loyiha hali mukammal emas edi; 1992-yil kuzida 128 moddali ikkinchi variant tayyorlandi",
  D="Loyihani Oliy Kengash rad etgan edi; 1992-yil kuzida 158 moddali yangi variant tayyorlandi", kalit="B",
  izoh="Darslikka ko‘ra, 158 moddali dastlabki loyiha hali mukammal emas edi, uning ustida yanada jiddiyroq ishlash zarur edi. Natijada 1992-yil bahorida 149 moddali ikkinchi variant ishlab chiqildi.")
k("052", 3, "Xronologiya", E(55, 1, 43, 7, 18), "saqlandi", "Ramzlar qarori (1991-yil fevral) to‘ntarishdan (avgust) oldin, mustaqillik e’loni esa to‘ntarishdan keyin bo‘lgan.")
k("053", 3, "Xronologiya", E(37, 48, 46, 47, 36), "saqlandi", "Bayroq va gerb qonunlari hamda loyihaning matbuotda ikkinchi marta e’lon qilinishi Konstitutsiyadan oldin bo‘lgan.")
k("058", 3, "Xronologiya", E(19, 20, 21), "saqlandi", "Bayonot qonundan keyin qabul qilingan; muhokama qonun qabul qilinishidan oldin bo‘lgan; sessiyani Karimov nutqi boshlab bergan.")
k("060", 3, "Taqqoslash", E(36, 38), "saqlandi", "6 mingdan ortiq — umumxalq muhokamasidagi takliflar, 80 ga yaqin — sessiyadagi o‘zgartirishlar; 128, 64, 158 boshqa ko‘rsatkichlarga tegishli.")
k("065", 3, "Taqqoslash", E(20, 22, 19), "ko‘chirildi", "«O‘zbekiston SSRning Mustaqillik Deklaratsiyasi» — 1990-yilgi hujjat; «Davlat mustaqilligi to‘g‘risida» — kun tartibidagi masala nomi; 26 — Konstitutsiyadagi boblar soni.")
k("068", 3, "Taqqoslash", E(23, 3, 11, 16), "ko‘chirildi", "GKChP hujjatlari 21-avgustda rad etilgan, KPSS bilan aloqa 28-avgustda uzilgan, Deklaratsiya 1990-yilda qabul qilingan va mustaqillikni birinchi bo‘lib e’lon qilgan hujjat sifatida baholanmagan.")
k("072", 3, "Taqqoslash", E(1, 31, 30, 43), "ko‘chirildi", "Ramzlar haqidagi qaror 1991-yil fevralda, Konstitutsiya g‘oyasi 1990-yil martda ilgari surilgan; mustaqillik 1991-yil 31-avgustda e’lon qilingan.")
k("089", 3, "Taqqoslash", E(18, 37, 53), "ko‘chirildi", "Ikkala sessiya ham XII chaqiriqniki; «XI chaqiriq», «navbatdan tashqari XI sessiya» noto‘g‘ri; VIII sessiyada bayroq qonuni qabul qilingan.")
k("090", 3, "Sabab-oqibat", E(19, 28), "ko‘chirildi", "Darslikka ko‘ra, Karimov GKChP, Kompartiya yoki Deklaratsiyani dalil qilmagan; u Deklaratsiyadan keyin yangi hujjat — Konstitutsiyaviy qonunni taklif qilgan.")
k("091", 3, "Xronologiya", E(46, 47, 48, 30, 43), "ko‘chirildi", "Madhiya qonuni 10-dekabrda, Konstitutsiya g‘oyasi 1990-yil martda, ramzlar haqidagi qaror 1991-yil 15-fevralda — bu juftliklar to‘g‘ri.",
  savol="Qaysi juftlikda sana va hujjat noto‘g‘ri moslangan?",
  izoh="1991-yil 18-noyabrda Oliy Kengashning VIII sessiyasida bayroq qonuni qabul qilingan. Gerb qonuni esa 1992-yil 2-iyulda X sessiyada qabul qilingan. Qolgan juftliklar darslikka mos.")
k("094", 3, "Taqqoslash", E(25, 39), "ko‘chirildi", "Mustaqillik kuni 31-avgust emas, 1-sentabr; 10-dekabrda madhiya qonuni qabul qilingan, u bayram deb e’lon qilinmagan.")
k("096", 3, "Taqqoslash", E(3, 23, 24, 56), "ko‘chirildi", "Nomni o‘zgartirish 31-avgustdagi qarorda; Konstitutsiyaviy qonun bilan mustahkamlash va huquqiy holatni tubdan o‘zgartirish — 1991-yilgi qonunga tegishli.")
# 4-daraja
k("061", 4, "Xronologiya", E(17, 11, 12, 15, 16), "saqlandi", "Plenum (28-avgust) sessiya chaqirish qaroridan (26-avgust) keyin; farmon (25-avgust) qo‘shma majlisdan (21-avgust) keyin bo‘lgan.")
k("063", 4, "Sabab-oqibat", E(14, 12, 13, 18), "saqlandi", "Ichki qo‘shinlar, DXK va IIVga oid bandlar kuch tuzilmalarini respublika ixtiyoriga o‘tkazgan, mustaqillik qonuni va sessiya bilan bevosita bog‘lanmagan.")
k("064", 4, "Taqqoslash", E(14, 15), "saqlandi", "Bayonot 31-avgustda Oliy Kengash tomonidan qabul qilingan; sessiya sanasini farmon emas, Oliy Kengash belgilagan; farmon qonun qabul qilmagan.")
k("071", 4, "Xronologiya", E(42, 31, 34, 35, 36), "saqlandi", "Komissiya hamma bosqichlardan oldin tuzilgan; 158 moddali variant 149 moddalidan oldin; umumxalq muhokamasi 1992-yil kuzida — oxirgi bosqich.")
k("074", 4, "Qo‘llash", E(33, 31, 37), "saqlandi", "10-dekabr — madhiya qonuni sanasi; mart oyida komissiya emas, faqat g‘oya paydo bo‘lgan; 31-avgustda komissiya allaqachon ishlayotgan edi.")
k("076", 4, "Taqqoslash", E(37, 48, 53), "saqlandi", "Konstitutsiya 8-, madhiya qonuni 10-dekabrda qabul qilingan; X sessiyada gerb qonuni qabul qilingan.")
k("078", 4, "Sabab-oqibat", E(43, 1, 20), "saqlandi", "Mustaqillik asoslari qonuni 1991-yil 31-avgustda qabul qilingan, fevralda hali yo‘q edi; ramzlar ishi Rayosat va Vazirlar Mahkamasiga emas, Konstitutsiya komissiyasiga topshirilgan.")
k("083", 4, "Taqqoslash", E(34, 40), "ko‘chirildi", "Bo‘limlar soni oltiligicha qolgan, 26 — boblar soni; 21 ta farq 149 moddali ikkinchi variantga tegishli.")
k("086", 4, "Taqqoslash", E(16, 11, 10), "ko‘chirildi", "Vakillarni chaqirib olish, KPSS tashkilotlaridan chiqish va KPSS MQ bilan aloqani to‘xtatish — Plenum qarorlari.",
  savol="1991-yil 28-avgustdagi qo‘shma Plenum qarorlari orasida qaysi biri BO‘LMAGAN?")
k("088", 4, "Taqqoslash", E(12, 13), "ko‘chirildi", "DXK ham, IIV ham tasarrufga olingan; Prezidentga faqat SSSR IIV ichki qo‘shinlari bo‘ysundirilgan.")
k("098", 4, "Taqqoslash", E(54, 12, 15, 26, 27), "ko‘chirildi", "25-avgust, 5- va 6-sentabr hujjatlari — Prezident farmonlari.")
k("099", 4, "Xronologiya", E(30, 1, 31, 43), "ko‘chirildi", "Ramzlar qarori 1991-yilda; komissiya va Oliy Kengash xulosasi Deklaratsiya bilan bir kunda — 1990-yil 20-iyunda.")
# 5-daraja (saqlangan)
k("084", 5, "Xronologiya", E(55, 43, 30, 31, 46), "saqlandi", "Konstitutsiya g‘oyasi Deklaratsiyadan oldin (1990-yil mart), komissiya Deklaratsiya bilan bir kunda tuzilgan, bayroq qonuni to‘ntarishdan keyin (1991-yil noyabr) qabul qilingan.",
  kog="tahlil", ms_turi="xronologik",
  izoh="Deklaratsiya 1990-yil 20-iyunda, to‘ntarish 1991-yil 19–21-avgustda bo‘lgan. Bu oraliqqa faqat 1991-yil 15-fevraldagi «O‘zbekistonning davlat ramzlari to‘g‘risida»gi qaror tushadi. Konstitutsiya g‘oyasi Deklaratsiyadan oldin (1990-yil mart) ilgari surilgan, 64 kishilik komissiya Deklaratsiya bilan bir kunda tuzilgan. Bayroq qonuni esa to‘ntarishdan keyin — 1991-yil 18-noyabrda qabul qilingan.")
k("085", 5, "Xronologiya", E(55, 26, 27, 46, 47, 36), "saqlandi", "Gerb qonuni 1992-yil 2-iyulda, Konstitutsiyaning umumxalq muhokamasi 1992-yil kuzida bo‘lgan — 1991-yil oxirigacha emas.",
  kog="tahlil", ms_turi="xronologik",
  izoh="1991-yil 31-avgustdan yil oxirigacha quyidagilar bo‘lgan: 5-sentabrda Lenin nomidagi maydon Mustaqillik maydoni deb nomlandi, 6-sentabrda Mudofaa ishlari vazirligi tuzildi, 18-noyabrda bayroq qonuni qabul qilindi. Gerb qonuni 1992-yil 2-iyulda, Konstitutsiyaning umumxalq muhokamasi 1992-yil kuzida bo‘lgan. Demak, 1, 2 va 5-voqealar to‘g‘ri tanlangan.")

# ---- yangi savollar (almashtirilgan asl_id o‘rnida) ----
N = []
def n(asl_num, d, tur, be, savol, A, B, C, D, kalit, izoh, dist, kog=None, ms=None, rasm=None):
    N.append(dict(asl_num=asl_num, daraja=d, tur=tur, be=be, savol=savol, A=A, B=B, C=C, D=D, kalit=kalit,
                  izoh=izoh, dist=dist, kog=kog or KOG[d], ms=ms, rasm=rasm))

n("019", 1, "Fakt", E(37), "O‘zbekiston Respublikasining Asosiy Qonuni — Konstitutsiya qaysi sanada qabul qilingan?",
  "1992-yil 8-dekabrda", "1992-yil 10-dekabrda", "1992-yil 2-iyulda", "1991-yil 18-noyabrda", "A",
  "Konstitutsiya 1992-yil 8-dekabrda XII chaqiriq Oliy Kengashining XI sessiyasida qabul qilingan.",
  "10-dekabrda madhiya, 2-iyulda gerb, 1991-yil 18-noyabrda bayroq to‘g‘risidagi qonun qabul qilingan.")
# 3-daraja
n("039", 3, "Xronologiya", E(7, 11, 17), "Quyidagi qarorlardan qaysi biri Sovet Ittifoqidagi davlat to‘ntarishi kunlarining o‘zida qabul qilingan?",
  "GKChPning respublika qonunlariga zid hujjatlari amal qilmasligi haqidagi qaror",
  "IIV va DXKni respublika tasarrufiga olish to‘g‘risidagi farmon",
  "Mustaqillik qonuni loyihasini tayyorlash va sessiya chaqirish qarori",
  "Kompartiyaning KPSS bilan aloqani to‘xtatish haqidagi qarori", "A",
  "To‘ntarish 1991-yil 19–21-avgustda bo‘lgan. GKChP hujjatlarini amalsiz deb topgan qo‘shma majlis 21-avgustda, ya’ni to‘ntarishning oxirgi kunida qaror qabul qilgan.",
  "Farmon 25-avgustda, sessiya chaqirish qarori 26-avgustda, Kompartiya Plenumi 28-avgustda — to‘ntarishdan keyin bo‘lgan.")
n("044", 3, "Xronologiya", E(46, 47, 37, 48), "Hujjatlarni qabul qilingan vaqti bo‘yicha joylashtiring: 1) «Davlat gerbi to‘g‘risida»gi qonun; 2) Konstitutsiya; 3) «Davlat bayrog‘i to‘g‘risida»gi qonun; 4) «Davlat madhiyasi to‘g‘risida»gi qonun.",
  "3, 1, 2, 4", "3, 2, 1, 4", "1, 3, 2, 4", "3, 1, 4, 2", "A",
  "Bayroq qonuni 1991-yil 18-noyabrda, gerb qonuni 1992-yil 2-iyulda, Konstitutsiya 1992-yil 8-dekabrda, madhiya qonuni 1992-yil 10-dekabrda qabul qilingan.",
  "Gerb qonuni Konstitutsiyadan oldin, bayroq qonuni esa gerbdan oldin; madhiya qonuni Konstitutsiyadan ikki kun keyin qabul qilingan.")
n("051", 3, "Sabab-oqibat", E(29, 30, 18), "Yangi Konstitutsiya g‘oyasi 1990-yil martda ilgari surilgan edi. Darslikka ko‘ra, 1991-yil 31-avgustdan keyin Konstitutsiyani yaratish ishi qanday zarurat bilan bog‘landi?",
  "Davlat mustaqilligi va suverenitetini Konstitutsiya asosida mustahkamlash zarurati",
  "Respublika qonunlarini SSSR Konstitutsiyasiga moslashtirish zarurati",
  "GKChP hujjatlarining kuchini Konstitutsiya bilan bekor qilish zarurati",
  "Kompartiyaning KPSS bilan aloqasini qonun bilan rasmiylashtirish zarurati", "A",
  "Darslikka ko‘ra, mustaqillik qo‘lga kiritilgach, davlat mustaqilligi va suverenitetini Konstitutsiya asosida mustahkamlash zarurati yuzaga keldi. G‘oya avvalroq paydo bo‘lgan bo‘lsa-da, mustaqillik bu ishga yangi mazmun berdi.",
  "SSSR Konstitutsiyasiga moslashish mustaqillik g‘oyasiga zid; GKChP hujjatlari 21-avgustdayoq amalsiz deb topilgan; KPSS bilan aloqa masalasini 28-avgustda Kompartiya Plenumi hal qilgan.", kog="tahlil")
n("066", 3, "Taqqoslash", E(4, 20, 56), "Mustaqillik Deklaratsiyasi va «Davlat mustaqilligi asoslari to‘g‘risida»gi qonunning qabul qilinishida qanday umumiylik bor?",
  "Ikkalasini ham Oliy Kengash deputatlari moddama-modda muhokama qilib qabul qilgan",
  "Ikkalasi ham GKChP hujjatlariga javob sifatida qabul qilingan",
  "Ikkalasi ham respublikaning nomini O‘zbekiston Respublikasi deb belgilagan",
  "Ikkalasi ham O‘zbekiston SSR Prezidenti farmoni bilan e’lon qilingan", "A",
  "Darslikka ko‘ra, 1990-yilgi Deklaratsiya ham, 1991-yil 31-avgustdagi qonun ham Oliy Kengash deputatlari tomonidan moddama-modda muhokama qilinib qabul qilingan.",
  "Deklaratsiya 1990-yilda — GKChP paydo bo‘lishidan oldin qabul qilingan; yangi nom alohida qarorda belgilangan; ikkala hujjatni ham Prezident emas, Oliy Kengash qabul qilgan.", kog="tahlil")
n("080", 3, "Taqqoslash", E(10, 16), "Qaysi organ 1991-yil 21-avgustdagi qo‘shma majlisda ham, 28-avgustdagi qo‘shma Plenumda ham ishtirok etgan?",
  "O‘zbekiston Kompartiyasi Markaziy Komiteti", "O‘zbekiston SSR Oliy Kengashi Rayosati",
  "Kompartiyaning Markaziy nazorat qo‘mitasi", "Prezident huzuridagi Vazirlar Mahkamasi", "A",
  "21-avgustdagi qo‘shma majlisni Oliy Kengash Rayosati, Kompartiya MK va Vazirlar Mahkamasi, 28-avgustdagi Plenumni Kompartiya MK va Markaziy nazorat qo‘mitasi o‘tkazgan. Ikkalasida ham faqat Kompartiya MK bor.",
  "Rayosat va Vazirlar Mahkamasi faqat 21-avgustdagi majlisda, Markaziy nazorat qo‘mitasi faqat 28-avgustdagi Plenumda qatnashgan.", kog="tahlil")
# 4-daraja
n("028", 4, "Taqqoslash", E(43, 45, 44), "Davlat ramzlariga oid 1991-yil 15-fevraldagi qaror va mustaqillik e’lon qilingan kuni qabul qilingan maxsus qaror mazmunini taqqoslang. Qaysi javob to‘g‘ri?",
  "Fevralda takliflar va Nizomlar tayyorlash, avgustda bayroq variantlari va qonun loyihalari ustida ishlash topshirildi",
  "Fevralda bayroq qonuni qabul qilindi, avgustda gerb va madhiya bo‘yicha takliflar tayyorlash topshirildi",
  "Fevralda qonun loyihalarini ishlab chiqish, avgustda takliflar va Nizomlar tayyorlash topshirildi",
  "Fevralda ramzlar Prezident farmoni bilan tasdiqlandi, avgustda ular Oliy Kengashda muhokama qilindi", "A",
  "15-fevraldagi qarorda Konstitutsiya komissiyasiga bayroq, gerb va madhiyaga doir takliflar hamda Nizomlar tayyorlash topshirilgan. 31-avgustdagi maxsus qarorda esa ekspert guruhiga bayroq variantlari ustida ishlashni davom ettirish, Oliy Kengash qo‘mitalariga qonun loyihalarini ishlab chiqish yuklangan — ish takliflar bosqichidan qonun loyihalari bosqichiga o‘tgan.",
  "Bayroq qonuni 1991-yil 18-noyabrda qabul qilingan; topshiriqlarni teskari tartibda berish ishning rivojlanish izchilligiga zid; ramzlar Prezident farmoni bilan tasdiqlanmagan.")
n("034", 4, "Grafik/jadval", E(42, 34, 35, 36, 38), "Jadvalda Konstitutsiya loyihasi ustidagi ish bosqichlari berilgan. Jadval ma’lumotlariga ko‘ra qaysi xulosa to‘g‘ri?",
  "Umumxalq muhokamasi ikkinchi variant tayyorlanganidan keyin o‘tkazilgan",
  "Muhokamadagi takliflar sessiyadagi o‘zgartirishlardan kam bo‘lgan",
  "Loyiha ustidagi ish jami bir yildan kam vaqt davom etgan",
  "Loyihadagi moddalar soni har bosqichda ko‘payib borgan", "A",
  "Ikkinchi, 149 moddali variant 1992-yil bahorida tayyorlangan, umumxalq muhokamasi esa 1992-yil kuzida bo‘lgan — demak, muhokama ikkinchi variantdan keyin o‘tkazilgan. Bu xulosa uchun jadvaldagi vaqt ustunini bosqichlar bilan solishtirish kerak.",
  "6 mingdan ortiq taklif 80 ga yaqin o‘zgartirishdan ko‘p; ish 1991-yil kuzidan 1992-yil dekabrigacha — bir yildan ortiq davom etgan; moddalar soni 158 dan 149 ga kamaygan.",
  rasm={"tur": "jadval", "ustunlar": ["Vaqt", "Bosqich", "Ko‘rsatkich"],
        "qatorlar": [["1991-yil oktabr–noyabr", "Dastlabki variant", "158 modda"],
                     ["1992-yil bahori", "Ikkinchi variant", "149 modda"],
                     ["1992-yil kuzi", "Umumxalq muhokamasi", "6 mingdan ortiq taklif"],
                     ["1992-yil 8-dekabr", "XI sessiya", "80 ga yaqin o‘zgartirish"]]})
n("043", 4, "Taqqoslash", E(12, 27, 54, 18), "1991-yil 25-avgust va 6-sentabrdagi Prezident farmonlarini mustaqillik e’loniga nisbatan taqqoslang. Qaysi xulosa to‘g‘ri?",
  "Birinchisi e’longacha IIV va DXKni tasarrufga olgan, ikkinchisi e’londan keyin Mudofaa ishlari vazirligini tuzgan",
  "Birinchisi e’longacha Mudofaa ishlari vazirligini tuzgan, ikkinchisi e’londan keyin IIV va DXKni tasarrufga olgan",
  "Ikkalasi ham e’londan keyin chiqqan: biri IIV va DXKni tasarrufga olgan, biri maydon nomini o‘zgartirgan",
  "Ikkalasi ham e’longacha chiqqan: biri ichki qo‘shinlarni bo‘ysundirgan, biri Mudofaa vazirligini tuzgan", "A",
  "25-avgust farmoni mustaqillik e’lonidan (31-avgust) oldin respublika IIV va DXKni O‘zbekiston SSR tasarrufiga olgan. 6-sentabr farmoni esa e’londan keyin Mudofaa ishlari vazirligini tuzgan.",
  "Farmonlar mazmunini almashtirish xato; maydon nomi 5-sentabr farmoni bilan o‘zgargan; 6-sentabr farmoni mustaqillik e’lonidan keyin chiqqan.")
n("069", 4, "Xronologiya", E(55, 31, 43, 12, 26, 46), "Voqealarni mustaqillik e’lon qilingan 1991-yil 31-avgustga nisbatan ikki guruhga ajrating. Qaysi guruhlash to‘g‘ri?",
  "Oldin: 64 kishilik komissiya, ramzlar qarori, IIV va DXK farmoni. Keyin: Mustaqillik maydoni, bayroq qonuni",
  "Oldin: 64 kishilik komissiya, ramzlar qarori, bayroq qonuni. Keyin: Mustaqillik maydoni, IIV va DXK farmoni",
  "Oldin: ramzlar qarori, IIV va DXK farmoni, Mustaqillik maydoni. Keyin: 64 kishilik komissiya, bayroq qonuni",
  "Oldin: 64 kishilik komissiya, IIV va DXK farmoni. Keyin: ramzlar qarori, Mustaqillik maydoni, bayroq qonuni", "A",
  "Komissiya 1990-yil 20-iyunda, ramzlar qarori 1991-yil 15-fevralda, IIV va DXK farmoni 25-avgustda — mustaqillik e’lonigacha. Mustaqillik maydoni 5-sentabrda, bayroq qonuni 18-noyabrda — e’londan keyin.",
  "Bayroq qonuni noyabrda, maydon nomi sentabrda — e’londan keyin; ramzlar qarori fevralda, IIV va DXK farmoni avgustda — e’longacha qabul qilingan.")
n("073", 4, "Taqqoslash", E(43, 44, 31, 36), "Konstitutsiyani yaratish va davlat ramzlarini tayyorlash jarayonlarining umumiy jihati qaysi javobda to‘g‘ri ko‘rsatilgan?",
  "Ikkala ish ham Konstitutsiya komissiyasiga yuklangan va jamoatchilik fikriga tayanib olib borilgan",
  "Ikkala ish ham mustaqillik e’lon qilingandan keyin boshlangan va 1991-yilda yakunlangan",
  "Ikkala ish ham Prezident farmoni bilan boshlangan va Prezident farmoni bilan tasdiqlangan",
  "Ikkala ish ham GKChP to‘ntarishiga javob sifatida boshlangan va bir sessiyada yakunlangan", "A",
  "Konstitutsiya loyihasini 64 kishilik komissiya tayyorlagan, loyiha umumxalq muhokamasiga qo‘yilib, 6 mingdan ortiq taklif bildirilgan. 1991-yil 15-fevral qarori bilan ramzlar bo‘yicha takliflar ham shu komissiyaga topshirilgan va unga jamoatchilik hamda deputatlar fikriga tayanish buyurilgan.",
  "Ikkala ish ham mustaqillikdan oldin boshlanib, 1992-yilda yakunlangan; ular Prezident farmoni bilan emas, Oliy Kengash qarorlari bilan boshlangan; to‘ntarishdan ancha oldin boshlangan va turli sessiyalarda yakunlangan.")
n("075", 4, "Qo‘llash", E(48, 49, 37, 53), "O‘quvchi yozdi: «Davlat madhiyasi to‘g‘risidagi qonun 1992-yil 8-dekabrda Oliy Kengashning X sessiyasida qabul qilindi, madhiya matnini Mutal Burhonov yozgan». Bu fikrda nechta faktik xato bor?",
  "Bitta", "Ikkita", "Uchta", "To‘rtta", "C",
  "Madhiya qonuni 1992-yil 10-dekabrda (8-dekabrda Konstitutsiya qabul qilingan) XI sessiyada (X sessiyada gerb qonuni) qabul qilingan. Matn muallifi — shoir Abdulla Oripov, Mutal Burhonov esa bastakor. Demak, uchta xato bor: sana, sessiya va muallif.",
  "Bitta yoki ikkita deb javob berish xatolardan birini (ko‘pincha sessiya raqamini) e’tibordan chetda qoldirishdan kelib chiqadi; yil (1992) va organ (Oliy Kengash) to‘g‘ri, shuning uchun to‘rtta xato yo‘q.")
n("087", 4, "Xronologiya", E(11, 7, 17, 10), "Tarixchi 1991-yil 21-avgustdagi qo‘shma majlis qarorini O‘zbekiston rahbariyatining GKChPga birinchi rasmiy javobi deb baholadi. Qaysi dalil bu bahoni tasdiqlaydi?",
  "Qaror to‘ntarishning oxirgi kuni qabul qilingan, farmon va Plenum qarorlari undan keyin chiqqan",
  "Qaror Prezident farmoni bilan e’lon qilinib, to‘ntarishdan bir kun oldin kuchga kirgan",
  "Qaror 31-avgustdagi sessiyada qabul qilinib, mustaqillik qonunining birinchi moddasi bo‘lgan",
  "Qaror Kompartiya Plenumida qabul qilinib, KPSS bilan aloqani uzish bilan boshlangan", "A",
  "To‘ntarish 1991-yil 19–21-avgustda bo‘lgan; qo‘shma majlis 21-avgustda GKChPning respublika Konstitutsiyasi va qonunlariga zid hujjatlarini amalsiz deb topdi. Keyingi choralar — 25-avgust farmoni, 26-avgust qarori, 28-avgust Plenumi — undan keyin bo‘lgani uchun bu qaror birinchi rasmiy javob hisoblanadi.",
  "Qarorni Prezident yakka o‘zi emas, uch organning qo‘shma majlisi qabul qilgan, u to‘ntarishdan oldin bo‘lishi mumkin emas; 31-avgustdagi qonun va 28-avgustdagi Plenum — boshqa hujjatlar.")
n("093", 4, "Xronologiya", E(15, 16, 17), "O‘quvchi yozdi: «21-avgustda GKChP hujjatlari amalsiz deb topildi, 25-avgustda IIV va DXK respublika tasarrufiga olindi, 28-avgustda Oliy Kengash 31-avgustga sessiya chaqirdi». Fikrdagi xatoni toping.",
  "Sessiya chaqirish qarori 26-avgustda qabul qilingan, 28-avgustda esa Kompartiya Plenumi bo‘lgan",
  "GKChP hujjatlari 21-avgustda emas, 25-avgustda amalsiz deb topilgan",
  "IIV va DXK 25-avgustda emas, 31-avgustdagi sessiyada tasarrufga olingan",
  "Sessiya 31-avgustga emas, navbatdagi kuzgi sessiya muddatiga chaqirilgan", "A",
  "Oliy Kengash qonun loyihasini tayyorlash va 31-avgustda sessiya chaqirishga 26-avgustda qaror qilgan. 28-avgustda esa O‘zbekiston Kompartiyasi MK va Markaziy nazorat qo‘mitasining qo‘shma Plenumi KPSS bilan aloqani to‘xtatgan. Fikrning qolgan qismi to‘g‘ri.",
  "GKChP hujjatlari aynan 21-avgustda rad etilgan, IIV va DXK aynan 25-avgust farmoni bilan tasarrufga olingan; sessiya navbatdan tashqari tarzda 31-avgustga chaqirilgan.")
# 5-daraja — manba
n("092", 5, "Manba tahlili", E(6, 4, 5, 1), "Parcha: «…o‘zbek xalqining davlat qurilishidagi tarixiy tajribasi va tarkib topgan boy an’analari, har bir millatning o‘z taqdirini o‘zi belgilash huquqini ta’minlashdan iborat oliy maqsad haqi… davlat mustaqilligini e’lon qiladi». Parchadagi g‘oyalar hujjat muhokamasida qanday aks etgan?",
  "Deputatlar o‘z taqdirini o‘zi belgilash kafolatini va xalqning tarixiy tajribasi hisobga olinishini ta’kidlagan",
  "Deputatlar bu g‘oyalarni Ittifoq shartnomasiga zid deb, parchani muhokamadan chiqarib tashlagan",
  "Deputatlar bu g‘oyalarni 1991-yil 31-avgustda qabul qilingan Bayonotga ko‘chirishni taklif qilgan",
  "Deputatlar bu g‘oyalarni GKChP hujjatlarini rad etish uchun asos qilib ko‘rsatgan", "A",
  "Parcha — 1990-yil 20-iyunda qabul qilingan Mustaqillik Deklaratsiyasining kirish qismi. Darslikka ko‘ra, deputatlar Deklaratsiyani moddama-modda muhokama qilib, har bir millat o‘z taqdirini o‘zi belgilashi Deklaratsiya bilan kafolatlanishini qayta-qayta ta’kidlagan. Unda o‘zbek xalqining davlat qurilishi va madaniy taraqqiyotdagi boy tarixiy tajribasi hisobga olinishi ham uqtirilgan. Demak, parchadagi ikki g‘oya muhokamada bevosita aks etgan.",
  "GKChP Deklaratsiyadan bir yildan ortiq vaqt keyin paydo bo‘lgan, shuning uchun 1990-yilgi muhokama unga javob bo‘la olmaydi; Bayonot 1991-yilda alohida qabul qilingan; Ittifoq shartnomasi haqida darslikda gap yo‘q.", ms="manba")
n("062", 5, "Manba tahlili", E(11, 9, 10, 18, 24), "1991-yil 21-avgustdagi qo‘shma majlis qarori: «SSSR GKChPning O‘zbekiston SSR Konstitutsiyasi va qonunlariga zid hujjatlari O‘zbekiston hududida amal qilmaydi». Parchadan qaysi xulosa kelib chiqadi?",
  "Respublika o‘z Konstitutsiyasi va qonunlarini GKChP hujjatlaridan ustun qo‘ydi, ammo hali mustaqillikni e’lon qilmadi",
  "Respublika bu qaror bilan davlat mustaqilligini e’lon qilib, O‘zbekiston Respublikasi nomini oldi",
  "Respublika barcha Ittifoq qonunlarini bekor qilib, SSSR Konstitutsiyasidan butunlay voz kechdi",
  "Qarorni O‘zbekiston SSR Prezidenti yakka o‘zi qabul qilib, uni farmon shaklida e’lon qildi", "A",
  "Parchada respublika hali «O‘zbekiston SSR» deb ataladi va faqat GKChPning respublika Konstitutsiyasi va qonunlariga zid hujjatlari amalsiz deb topiladi. Bu respublika qonunchiligini GKChP hujjatlaridan ustun qo‘yish edi. Davlat mustaqilligi esa o‘n kundan keyin — 31-avgustda e’lon qilinib, yangi nom shu kungi qaror bilan belgilangan.",
  "Mustaqillik va yangi nom 31-avgustga tegishli; parcha barcha Ittifoq qonunlari haqida emas, faqat GKChP hujjatlari haqida; qarorni uch organning qo‘shma majlisi qabul qilgan.", ms="manba")
n("095", 5, "Manba tahlili", E(14, 15, 18, 20), "25-avgust farmonidan: «O‘zbekiston SSR Oliy Kengashi Rayosatiga juda qisqa muddatda Respublikaning davlat mustaqilligi to‘g‘risidagi qonun loyihasini tayyorlash va uni… navbatdan tashqari sessiyasi muhokamasiga taqdim etish taklif qilinsin». Bu taklif qanday amalga oshdi?",
  "26-avgustda Oliy Kengash sessiyani 31-avgustga chaqirdi, VI sessiya mustaqillik asoslari qonunini qabul qildi",
  "28-avgustda Kompartiya Plenumi loyihani ma’qulladi, VI sessiya uni Konstitutsiya sifatida qabul qildi",
  "Loyiha Konstitutsiya komissiyasiga berildi, VIII sessiya 1991-yil noyabrida uni qonun sifatida qabul qildi",
  "26-avgustda Rayosat qonunni o‘zi qabul qildi, 31-avgustdagi sessiya esa faqat Bayonotni tasdiqladi", "A",
  "Farmondagi taklif ikki bosqichda amalga oshdi. 26-avgustda Oliy Kengash qonun loyihasini tayyorlash va 31-avgustda sessiya chaqirishga qaror qildi. 31-avgustda XII chaqiriq Oliy Kengashining navbatdan tashqari VI sessiyasi deputatlarning moddama-modda muhokamasidan so‘ng «Davlat mustaqilligi asoslari to‘g‘risida»gi qonunni qabul qildi.",
  "Plenum partiya masalasini hal qilgan, Konstitutsiya 1992-yilda qabul qilingan; VIII sessiyada bayroq qonuni qabul qilingan; qonunni Rayosat emas, sessiya qabul qilgan, Bayonot esa qonundan keyin qabul qilingan.", ms="manba")
n("082", 5, "Manba tahlili", E(45, 46, 43, 47, 48), "Mustaqillik e’lon qilingan kuni qabul qilingan qarordan: «…Konstitutsiya komissiyasining ekspert guruhiga Davlat bayrog‘ining variantlari ustida ishlashni davom ettirish… topshirildi». Bu topshiriqning birinchi qonuniy natijasi qaysi?",
  "1991-yil 18-noyabrda VIII sessiyada «Davlat bayrog‘i to‘g‘risida»gi qonun qabul qilindi",
  "1991-yil 15-fevralda «O‘zbekistonning davlat ramzlari to‘g‘risida» qaror qabul qilindi",
  "1992-yil 2-iyulda X sessiyada «Davlat gerbi to‘g‘risida»gi qonun qabul qilindi",
  "1992-yil 10-dekabrda XI sessiyada «Davlat madhiyasi to‘g‘risida»gi qonun qabul qilindi", "A",
  "Parchadagi «davom ettirish» so‘zi bayroq ustidagi ish 1991-yil 15-fevral qaroridan beri boshlanganini ko‘rsatadi. 31-avgustdagi topshiriqdan keyin birinchi bo‘lib, 1991-yil 18-noyabrda VIII sessiyada bayroq qonuni qabul qilindi. Gerb va madhiya qonunlari 1992-yilda qabul qilingan, fevral qarori esa topshiriqdan oldin bo‘lgan.",
  "15-fevral qarori topshiriqdan oldin bo‘lgani uchun uning natijasi bo‘la olmaydi; gerb (1992-yil 2-iyul) va madhiya (1992-yil 10-dekabr) qonunlari bayroqdan keyin qabul qilingan.", ms="manba")
n("050", 5, "Manba tahlili", E(2, 1, 24, 56), "Hujjatdan: «…xalqaro huquq qoidalariga, umumbashariy qadriyatlarga va demokratiya prinsiplariga asoslanib, O‘zbekiston SSRning davlat mustaqilligini e’lon qiladi». Respublika nomiga va mazmunga tayanib, parcha haqida qaysi xulosa to‘g‘ri?",
  "Hujjat 1991-yil 31-avgustgacha, respublika hali O‘zbekiston SSR deb atalgan davrda qabul qilingan",
  "Hujjat Konstitutsiya qabul qilingandan keyin, respublika nomi rasman o‘zgargach qabul qilingan",
  "Hujjat respublikaning nomini O‘zbekiston SSR deb rasman belgilagan birinchi qonun bo‘lgan",
  "Hujjat GKChP to‘ntarishi kunlarida qo‘shma majlis tomonidan qabul qilingan", "A",
  "Parcha — 1990-yil 20-iyunda qabul qilingan Mustaqillik Deklaratsiyasidan. Unda respublika «O‘zbekiston SSR» deb ataladi, chunki «O‘zbekiston Respublikasi» nomi 1991-yil 31-avgustdagi Oliy Kengash qarori bilan belgilangan. Demak, hujjat mustaqillik e’lonigacha qabul qilingan va mustaqillik sari dastlabki qadam bo‘lgan.",
  "Konstitutsiya 1992-yilda, nom o‘zgarishi esa undan oldin — 1991-yilda bo‘lgan; O‘zbekiston SSR nomi bu hujjat bilan belgilanmagan; 21-avgustdagi qaror mustaqillikni e’lon qilmagan, faqat GKChP hujjatlarini rad etgan.", ms="manba")
# 5 — ko‘p faktli
n("042", 5, "Sabab-oqibat", E(28, 11, 12, 16, 18), "Faktlar: 21-avgustda GKChPning respublika qonunlariga zid hujjatlari amalsiz deb topildi; 25-avgustda IIV va DXK respublika tasarrufiga olindi; 28-avgustda Kompartiya KPSS bilan aloqani uzdi. Bu faktlardan qaysi xulosa kelib chiqadi?",
  "Respublika markaz bilan huquqiy, kuch va partiya aloqalarini bosqichma-bosqich uzib, mustaqillikka zamin yaratdi",
  "Respublika GKChP talablarini bajarib, Ittifoq tarkibida qolish yo‘lini tanladi",
  "Bu qarorlar bilan davlat mustaqilligi rasman e’lon qilinib, Konstitutsiya qabul qilindi",
  "Bu qarorlar faqat partiya ichidagi o‘zgarishlar bo‘lib, davlat tuzilmalariga daxl qilmadi", "A",
  "Uchala fakt turli sohaga tegishli: 21-avgust qarori — huquqiy (GKChP hujjatlari rad etildi), 25-avgust farmoni — kuch tuzilmalari (IIV va DXK respublika tasarrufiga o‘tdi), 28-avgust Plenumi — partiya (KPSS bilan aloqa uzildi). Ularning barchasi Ittifoq markaziga qaramlikni kamaytirib, 31-avgustda mustaqillik e’lon qilinishiga zamin tayyorlagan. Mustaqillikning o‘zi esa bu faktlarda emas, 31-avgustda e’lon qilingan.",
  "GKChP hujjatlari bajarilmagan, rad etilgan; mustaqillik 31-avgustda, Konstitutsiya 1992-yilda qabul qilingan; IIV va DXK — davlat tuzilmalari, shuning uchun o‘zgarishlar faqat partiyaga oid emas.", ms="kop_faktli")
n("038", 5, "Taqqoslash", E(31, 32, 36, 38, 42), "Faktlar: Konstitutsiya komissiyasiga deputatlar, hududlar vakillari, olimlar kiritildi; loyiha matbuotda 2-marta e’lon qilinib, 6 mingdan ortiq taklif bildirildi; sessiyada deputatlar 80 ga yaqin o‘zgartirish kiritdi. Qaysi xulosa to‘g‘ri?",
  "Konstitutsiya keng jamoatchilik va deputatlar ishtirokida, ko‘p bosqichli muhokama orqali tayyorlangan",
  "Umumxalq muhokamasi yakuniy bosqich bo‘lib, undan keyin matnga o‘zgartirish kiritilmagan",
  "Komissiya faqat deputatlardan tuzilgani uchun xalq takliflari alohida to‘plangan",
  "Takliflar o‘zgartirishlardan ko‘p bo‘lgani muhokama rasmiyatchilik bo‘lganini ko‘rsatadi", "A",
  "Komissiya tarkibiga deputatlar bilan birga hududlar vakillari, rahbarlar, olimlar va mutaxassislar kirgan. Loyiha matbuotda ikki marta e’lon qilinib, xalq 6 mingdan ortiq taklif bildirgan, yakuniy sessiyada ham deputatlar 80 ga yaqin o‘zgartirish kiritgan. Uchala fakt birgalikda Konstitutsiya keng ishtirok va bir necha bosqichli muhokama orqali tayyorlanganini ko‘rsatadi.",
  "Sessiyadagi 80 ga yaqin o‘zgartirish muhokamadan keyin ham matn o‘zgarganini ko‘rsatadi; komissiya faqat deputatlardan iborat bo‘lmagan; takliflar va o‘zgartirishlar sonining farqi muhokamani rasmiyatchilik deyishga asos bermaydi.", kog="baholash", ms="kop_faktli")
n("077", 5, "Xronologiya", E(43, 45, 46, 47, 48, 55), "Faktlar: 1991-yil 15-fevralda ramzlar haqida qaror; 31-avgustda ramzlar bo‘yicha maxsus qaror; 18-noyabrda bayroq, 1992-yil 2-iyulda gerb, 10-dekabrda madhiya to‘g‘risidagi qonunlar. Qaysi xulosa to‘g‘ri?",
  "Ramzlar ishi mustaqillikdan oldin boshlanib, qonunlar uch xil sessiyada, bayroqdan madhiyagacha qabul qilingan",
  "Ramzlar ishi mustaqillikdan keyin boshlanib, uchala qonun ham bitta sessiyada qabul qilingan",
  "Ramzlar ishi to‘ntarishga javob sifatida boshlanib, birinchi bo‘lib gerb qonuni qabul qilingan",
  "Ramzlar ishi Konstitutsiya qabul qilingach boshlanib, madhiya qonuni bilan yakunlangan", "A",
  "Ramzlar bo‘yicha birinchi qaror 1991-yil 15-fevralda — mustaqillikdan ham, to‘ntarishdan ham oldin qabul qilingan. Qonunlar turli sessiyalarda chiqqan: bayroq — VIII (1991-yil noyabr), gerb — X (1992-yil iyul), madhiya — XI (1992-yil dekabr). Demak, jarayon mustaqillikdan oldin boshlanib, bayroqdan madhiyagacha bosqichma-bosqich yakunlangan.",
  "Fevral qarori mustaqillikdan va to‘ntarishdan oldin; qonunlar uch xil sessiyada; birinchi bo‘lib bayroq qonuni qabul qilingan; ish Konstitutsiyadan ancha oldin boshlangan.", ms="kop_faktli")
n("057", 5, "Taqqoslash", E(30, 31, 12, 19, 27), "Islom Karimov faoliyatiga oid sanalar: 1990-yil mart; 1990-yil 20-iyun; 1991-yil 25-avgust; 1991-yil 31-avgust; 1991-yil 6-sentabr. Shu sanalarda bo‘lgan voqealarga tayanib, qaysi xulosa to‘g‘ri?",
  "U Konstitutsiya g‘oyasini ilgari surgan, komissiyani boshqargan, farmonlar chiqargan va mustaqillikni e’lon qilgan",
  "U Konstitutsiya g‘oyasini qo‘llagan, ammo komissiyaga a’zo bo‘lmagan va mustaqillikni farmon bilan e’lon qilgan",
  "U Mustaqillik Deklaratsiyasini farmon bilan tasdiqlagan va davlat ramzlari qonunlarini o‘zi qabul qilgan",
  "U komissiyani boshqargan, ammo 1991-yil avgustdagi barcha qarorlarni Oliy Kengash Rayosati qabul qilgan", "A",
  "1990-yil martda Konstitutsiya g‘oyasini Islom Karimov ilgari surgan, 20-iyunda uning boshchiligida 64 kishilik komissiya tuzilgan. 1991-yil 25-avgust va 6-sentabrda u Prezident sifatida farmonlar chiqargan, 31-avgustdagi sessiyada nutq so‘zlab, davlat mustaqilligini e’lon qilgan. Faqat shu xulosa beshala sanani to‘g‘ri qamraydi.",
  "Komissiya aynan uning boshchiligida tuzilgan, mustaqillik farmon bilan emas, sessiyada e’lon qilingan; Deklaratsiya va ramzlar qonunlarini Oliy Kengash qabul qilgan; 25-avgust farmonini Prezident chiqargan.", ms="kop_faktli")
n("031", 5, "Taqqoslash", E(20, 21, 24, 25, 45), "1991-yil 31-avgustda qabul qilingan hujjatlar: davlat mustaqilligi asoslari qonuni, Oliy Kengash Bayonoti, mustaqillikni e’lon qilish to‘g‘risidagi qaror, ramzlar bo‘yicha maxsus qaror. Bu hujjatlar majmuidan qaysi xulosa to‘g‘ri?",
  "Mustaqillik bir kunda qonun, siyosiy bayonot, yangi nom, bayram kuni va ramzlar ishi bilan mustahkamlandi",
  "Shu kuni qabul qilingan qonun respublika nomini o‘zgartirdi, Bayonot esa 1-sentabrni bayram qildi",
  "Shu kuni davlat ramzlari to‘g‘risidagi uchala qonun ham qabul qilinib, ramzlar ishi yakunlandi",
  "Shu kuni Konstitutsiya qabul qilinib, 1-sentabr Konstitutsiya kuni deb e’lon qilindi", "A",
  "31-avgustda qonun mustaqillikning huquqiy asosini — suveren respublika belgilarini yaratdi, Bayonot uni siyosiy jihatdan e’lon qildi. Qaror respublikani O‘zbekiston Respublikasi deb atab, 1-sentabrni Mustaqillik kuni qildi, maxsus qaror esa ramzlarni joriy etish ishini boshlab berdi. Demak, mustaqillik bir kunda bir necha yo‘nalishda mustahkamlandi; ramzlar qonunlari va Konstitutsiya keyinroq qabul qilingan.",
  "Nom va 1-sentabr qonunda yoki Bayonotda emas, mustaqillikni e’lon qilish to‘g‘risidagi qarorda belgilangan; ramzlar qonunlari 1991–1992-yillarda, Konstitutsiya 1992-yil 8-dekabrda qabul qilingan.", ms="kop_faktli")
# 5 — sabab-oqibat
n("059", 5, "Sabab-oqibat", E(9, 28, 11, 12, 18), "GKChP Ittifoq xalqlarining mustaqillikni qo‘lga kiritishiga yo‘l qo‘ymaslikni maqsad qilgan edi. 1991-yil avgust voqealariga tayanib, to‘ntarishning O‘zbekistondagi oqibatini baholang.",
  "To‘ntarish kutilganining aksini berdi: respublika GKChPni rad etib, o‘n kun ichida mustaqillikni e’lon qildi",
  "To‘ntarish maqsadiga erishdi: respublika mustaqillik e’lonini Konstitutsiya qabul qilinguncha kechiktirdi",
  "To‘ntarish ta’sir qilmadi: mustaqillik 1990-yilgi Deklaratsiya bilan allaqachon yakunlangan edi",
  "To‘ntarish Deklaratsiya qabul qilinishiga sabab bo‘lib, kurashning yangi bosqichini boshlab berdi", "A",
  "GKChP mustaqillikka yo‘l qo‘ymaslikni ko‘zlagan bo‘lsa-da, O‘zbekistonda teskari natija bo‘ldi. 21-avgustda uning hujjatlari amalsiz deb topildi, 25-avgustda IIV va DXK respublika tasarrufiga olindi, 26-avgustda sessiya chaqirildi va 31-avgustda mustaqillik e’lon qilindi. Deklaratsiya esa to‘ntarishdan ancha oldin — 1990-yilda qabul qilingan va faqat dastlabki qadam bo‘lgan.",
  "Mustaqillik Konstitutsiyadan (1992) oldin e’lon qilingan; Deklaratsiya dastlabki qadam bo‘lib, mustaqillik 1991-yil 31-avgustda e’lon qilingan; Deklaratsiya to‘ntarishdan oldin qabul qilingani uchun to‘ntarish uning sababi bo‘la olmaydi.", kog="baholash", ms="sabab_oqibat")
n("049", 5, "Sabab-oqibat", E(1, 43, 41, 3), "Mustaqillik Deklaratsiyasi keyingi qaysi hujjatlarga bevosita g‘oyaviy-huquqiy asos bo‘lgani darslik faktlari bilan tasdiqlanadi?",
  "1991-yil 15-fevraldagi davlat ramzlari to‘g‘risidagi qaror va 1992-yilgi Konstitutsiya",
  "1991-yil 21-avgustdagi qo‘shma majlis qarori va 25-avgustdagi Prezident farmoni",
  "1991-yil 28-avgustdagi Plenum qarori va 26-avgustdagi Oliy Kengash qarori",
  "1991-yil 5- va 6-sentabrdagi maydon va Mudofaa ishlari vazirligi farmonlari", "A",
  "15-fevraldagi qarorda «Mustaqillik to‘g‘risidagi Deklaratsiyaga amal qilib» deb yozilgan, ya’ni ramzlar ishi bevosita Deklaratsiyadan kelib chiqqan. Darslik 1992-yilgi Konstitutsiya Mustaqillik Deklaratsiyasi va mustaqillik asoslari qonunidagi tamoyillarni to‘la mujassamlashtirganini ta’kidlaydi. Avgust–sentabr qarorlari esa darslikda to‘ntarish sharoiti va mustaqillik e’loni bilan bog‘lanadi, ularda Deklaratsiyaga havola yo‘q.",
  "21–28-avgust qarorlari GKChP to‘ntarishiga javob sifatida qabul qilingan; 5- va 6-sentabr farmonlari mustaqillik e’lonidan keyingi choralar; ularda Deklaratsiyaga asoslanish ko‘rsatilmagan.", ms="sabab_oqibat")
n("100", 5, "Sabab-oqibat", E(12, 13, 14, 18), "Darslik 1991-yil 25-avgust farmonini mamlakatning to‘la mustaqilligi yo‘lida tamal toshini qo‘ygan hujjat deb ataydi. Bu bahoning asosi qaysi javobda to‘liq ko‘rsatilgan?",
  "Farmon kuch tuzilmalarini respublika ixtiyoriga o‘tkazdi va mustaqillik qonuni loyihasini tayyorlashni boshlab berdi",
  "Farmon bilan davlat mustaqilligi e’lon qilinib, respublika O‘zbekiston Respublikasi deb ataldi",
  "Farmon bilan Mudofaa ishlari vazirligi tuzilib, respublika o‘z qurolli kuchlariga ega bo‘ldi",
  "Farmon bilan Kompartiya KPSSdan ajralib, partiya tashkilotlari respublikaga bo‘ysundirildi", "A",
  "Farmon ikki yo‘nalishda ahamiyatli edi: respublika IIV va DXK O‘zbekiston SSR tasarrufiga olinib, SSSR IIV ichki qo‘shinlari Prezidentga bo‘ysundirildi; Oliy Kengash Rayosatiga mustaqillik qonuni loyihasini tayyorlab, navbatdan tashqari sessiyaga taqdim etish taklif qilindi. Bu taklif 26-avgustdagi qaror va 31-avgustdagi mustaqillik e’loni bilan amalga oshdi. Shuning uchun farmon to‘la mustaqillik yo‘lidagi tamal toshi deb baholanadi.",
  "Mustaqillik va yangi nom 31-avgustda, Mudofaa ishlari vazirligi 6-sentabrda, KPSS bilan aloqani uzish 28-avgustdagi Plenumda belgilangan — bular farmon mazmuniga kirmaydi.", kog="baholash", ms="sabab_oqibat")
n("097", 5, "Sabab-oqibat", E(9, 11, 14, 15, 1, 43), "Sabab va oqibatni moslang. Sabablar: 1) GKChP hokimiyatni egalladi; 2) 25-avgust farmonidagi taklif; 3) Mustaqillik Deklaratsiyasi. Oqibatlar: a) 1991-yil 15-fevraldagi ramzlar qarori; b) 21-avgustdagi qo‘shma majlis qarori; c) 26-avgustda sessiya chaqirish qarori.",
  "1b, 2c, 3a", "1b, 2a, 3c", "1c, 2b, 3a", "1a, 2c, 3b", "A",
  "GKChP hokimiyatni egallagach, 21-avgustda qo‘shma majlis uning respublika qonunlariga zid hujjatlarini amalsiz deb topdi (1b). 25-avgust farmonida qonun loyihasini tayyorlab navbatdan tashqari sessiyaga taqdim etish taklif qilingan, 26-avgustda Oliy Kengash shunga ko‘ra 31-avgustga sessiya chaqirdi (2c). 15-fevraldagi ramzlar qarori «Deklaratsiyaga amal qilib» qabul qilingan (3a). Har bir juftlikda oqibat sababdan keyin keladi.",
  "Ramzlar qarori (1991-yil fevral) 25-avgust farmonidan oldin bo‘lgani uchun uning oqibati bo‘la olmaydi; 21-avgust qarori farmondan oldin qabul qilingan; GKChP hujjatlarini rad etish Deklaratsiyaning emas, to‘ntarishning oqibati.", ms="sabab_oqibat")
# 5 — xronologik
n("070", 5, "Xronologiya", E(55, 30, 43, 16, 27, 46), "Voqealarni xronologik tartibda joylashtiring: 1) Mudofaa ishlari vazirligining tuzilishi; 2) Konstitutsiya g‘oyasining ilgari surilishi; 3) Kompartiyaning KPSS bilan aloqani uzishi; 4) «Davlat bayrog‘i to‘g‘risida»gi qonun; 5) davlat ramzlari to‘g‘risidagi qaror.",
  "2, 5, 3, 1, 4", "2, 5, 1, 3, 4", "5, 2, 3, 1, 4", "2, 3, 5, 1, 4", "A",
  "Konstitutsiya g‘oyasi 1990-yil martda, ramzlar to‘g‘risidagi qaror 1991-yil 15-fevralda, Kompartiya Plenumi 1991-yil 28-avgustda, Mudofaa ishlari vazirligi 6-sentabrda, bayroq qonuni 18-noyabrda. Eng nozik joy — 28-avgust va 6-sentabr: Plenum mustaqillik e’lonidan oldin, vazirlik esa undan keyin bo‘lgan. Shu ikki tayanch nuqta bilan to‘g‘ri tartib aniqlanadi.",
  "Vazirlikni Plenumdan oldin qo‘yish 28-avgust va 6-sentabrni adashtirishdan; ramzlar qarorini Konstitutsiya g‘oyasidan oldin qo‘yish 1991-yil fevral va 1990-yil martni chalkashtirishdan; Plenumni ramzlar qarori oldiga qo‘yish yillarni chalkashtirishdan kelib chiqadi.", ms="xronologik")
# 5 — ziddiyat
n("032", 5, "Taqqoslash", E(56, 3, 23, 22), "Fikr: «Mustaqillik Deklaratsiyasi 1990-yilda davlat mustaqilligini e’lon qilgani uchun 1991-yil 31-avgustdagi qonun faqat rasmiyatchilik edi». Darslikka tayanib, bu fikrdagi xatoni aniqlang.",
  "Xato bahoda: Deklaratsiya dastlabki qadam edi, huquqiy holatni esa 31-avgust qonuni tubdan o‘zgartirdi",
  "Xato sanada: Deklaratsiya 1990-yilda emas, 1991-yil 15-fevralda qabul qilingan",
  "Xato hujjat nomida: 31-avgustda qonun emas, faqat Oliy Kengash Bayonoti qabul qilingan",
  "Xato mazmunda: Deklaratsiyada mustaqillik e’lon qilinmagan, faqat Konstitutsiya komissiyasi tuzilgan", "A",
  "Darslikka ko‘ra, Deklaratsiyadagi mustaqillikni e’lon qilish haqidagi satrlar «mustaqillik uchun tashlangan dastlabki qadam» bo‘lib, kurashning yangi bosqichini boshlab bergan; respublika hali O‘zbekiston SSR sifatida qolgan edi. 1991-yil 31-avgustdagi 17 moddali qonun esa O‘zbekistonning huquqiy holatini tubdan o‘zgartirib, suveren respublikaning asosiy belgilarini aniqlagan. Shuning uchun qonunni rasmiyatchilik deyish xato.",
  "Deklaratsiya 1990-yil 20-iyunda qabul qilingan (15-fevral — ramzlar qarori sanasi); 31-avgustda qonun ham, Bayonot ham qabul qilingan; Deklaratsiyada «davlat mustaqilligini e’lon qiladi» degan satr bor.", kog="baholash", ms="ziddiyat")
n("041", 5, "Taqqoslash", E(31, 34, 36, 40, 1), "Fikrlar: 1) Konstitutsiya komissiyasi Deklaratsiya qabul qilingan sessiyada tuzilgan; 2) loyihaning dastlabki varianti 149 moddadan iborat bo‘lgan; 3) loyiha 1992-yil kuzida umumxalq muhokamasiga chiqarilgan; 4) 1992-yilgi Konstitutsiya 6 bo‘lim, 26 bob, 158 moddadan iborat. Qaysilarida xato bor?",
  "2, 4", "1, 2", "3, 4", "1, 4", "A",
  "1-fikr to‘g‘ri: II sessiya 1990-yil 20-iyunda ham Deklaratsiyani qabul qilgan, ham 64 kishilik komissiyani tuzgan. 2-fikr xato: dastlabki variant 158 moddali, 149 modda — ikkinchi variant. 3-fikr to‘g‘ri: umumxalq muhokamasi 1992-yil kuzida bo‘lgan. 4-fikr xato: qabul qilingan Konstitutsiya 128 moddadan iborat, 158 — dastlabki loyihadagi moddalar soni.",
  "1-fikrni xato deyish komissiya tuzilishini Konstitutsiya g‘oyasi (1990-yil mart) bilan adashtirishdan; 3-fikrni xato deyish ikkinchi variant bahorda tayyorlanganini muhokama vaqti bilan chalkashtirishdan kelib chiqadi.", kog="baholash", ms="ziddiyat")
n("081", 5, "Taqqoslash", E(41, 20, 37), "Fikr: «1992-yilgi Konstitutsiya «Davlat mustaqilligi asoslari to‘g‘risida»gi qonundan oldin qabul qilingan, qonun esa Konstitutsiyaning g‘oyalarini rivojlantirgan». Bu fikrdagi ziddiyatni aniqlang.",
  "Ketma-ketlik teskari: qonun 1991-yilda qabul qilingan, Konstitutsiya esa uning g‘oyalarini mujassamlashtirgan",
  "Ziddiyat yo‘q: Konstitutsiya haqiqatan ham qonundan oldin qabul qilinib, unga asos bo‘lgan",
  "Ziddiyat mazmunda: Konstitutsiya Deklaratsiya g‘oyalarini emas, GKChP qarorlarini rivojlantirgan",
  "Ziddiyat raqamda: qonun 128 moddali, Konstitutsiya esa 17 moddadan iborat bo‘lgan", "A",
  "«Davlat mustaqilligi asoslari to‘g‘risida»gi qonun 1991-yil 31-avgustda, Konstitutsiya esa 1992-yil 8-dekabrda qabul qilingan. Darslikka ko‘ra, aynan Konstitutsiya bu qonunda va Mustaqillik Deklaratsiyasida mustahkamlangan tamoyil va g‘oyalarni o‘zida to‘la mujassamlashtirgan. Demak, fikrda hujjatlarning ketma-ketligi ham, ular orasidagi bog‘liqlik yo‘nalishi ham teskari berilgan.",
  "Konstitutsiya qonundan keyin qabul qilingan; u GKChP qarorlarini emas, Deklaratsiya va qonun g‘oyalarini mujassamlashtirgan; qonun 17, Konstitutsiya 128 moddadan iborat — raqamlar almashtirilgan.", kog="baholash", ms="ziddiyat")

# ---- yig‘ish ----
out = []
for num, m in K.items():
    a = asl[num]
    ov = m["ov"]
    t = {"daraja": m["daraja"], "tur": m["tur"], "ms_turi": ov.get("ms_turi"),
         "savol": ov.get("savol", a["savol"])}
    for h in "ABCD":
        t[h] = ov.get(h, a[h])
    t["kalit"] = ov.get("kalit", a["kalit"])
    t["izoh"] = ov.get("izoh", a["izoh"])
    t["distraktor_izoh"] = m["dist"]
    be = m["be"]
    t["bilim_elementi"] = f"{be[0]} — {EL[be[0]]['nom']}"
    t["be_idlar"] = be
    t["kognitiv"] = m["kog"]
    t["manba_bet"] = bet(be)
    t["audit_holati"] = m["holat"]
    t["asl_id"] = a["asl_id"]
    out.append(t)
for m in N:
    be = m["be"]
    t = {"daraja": m["daraja"], "tur": m["tur"], "ms_turi": m["ms"], "savol": m["savol"],
         "A": m["A"], "B": m["B"], "C": m["C"], "D": m["D"], "kalit": m["kalit"], "izoh": m["izoh"],
         "distraktor_izoh": m["dist"], "bilim_elementi": f"{be[0]} — {EL[be[0]]['nom']}", "be_idlar": be,
         "kognitiv": m["kog"], "manba_bet": bet(be), "audit_holati": "almashtirildi",
         "asl_id": f"trd_11_002#{m['asl_num']}"}
    if m["rasm"]:
        t["rasm"] = m["rasm"]
    out.append(t)

out.sort(key=lambda t: (t["daraja"], t["asl_id"]))
for d in range(1, 6):
    q = [t for t in out if t["daraja"] == d]
    json.dump(q, open(P + f"qism_{d}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(d, len(q))
json.dump({"testlar": out}, open(P + "yakuniy_xom.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("jami", len(out), "almashtirildi", sum(t["audit_holati"] == "almashtirildi" for t in out))
