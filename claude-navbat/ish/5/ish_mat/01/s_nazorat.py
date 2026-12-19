# Mustaqil sifat nazorati (9-bosqich) — trd_11_001 tuzatishlari
import json
P = "/opt/claude-navbat/ish/5/ish_mat/01/"
Q = json.load(open(P + "yakuniy_xom.json"))
A = json.load(open(P + "audit.json"))
AM = {a["asl_id"]: a for a in A}
QM = {t["asl_id"]: t for t in Q}
T = []

def fix(asl, turi, muammo, tuzatish, holat=None, **maydon):
    t = QM[asl]
    for k, v in maydon.items():
        t[k] = v
    a = AM[asl]
    if holat:
        t["audit_holati"] = holat
        a["yakuniy_holat"] = holat
        if a["qaror"] == "SAQLASH" and holat == "tahrirlandi":
            a["qaror"] = "TAHRIRLASH"
    a["sabab"] = a["sabab"].rstrip() + " Nazorat: " + tuzatish
    T.append({"id": a["yangi_id"], "asl_id": asl, "turi": turi, "muammo": muammo, "tuzatish": tuzatish})

fix("trd_11_001#018", "distraktor",
    "To‘g‘ri javob boshqalardan ancha uzun (70 belgi, qolganlari 36–44) — uzunlik ishora beradi.",
    "Kalit «Keng ko‘lamli jadal islohotlar bilan» shakliga qisqartirildi.", "tahrirlandi",
    D="Keng ko‘lamli jadal islohotlar bilan")

fix("trd_11_001#023", "distraktor",
    "To‘g‘ri javob eng uzun va eng batafsil (65 belgi, qolganlari 31–50).",
    "Variantlar uzunligi tenglashtirildi: kalit qisqartirildi, ikki distraktor to‘ldirildi.", "tahrirlandi",
    A="Davlat mustaqilligiga erishish jarayoni", C="Sovet tizimidan chiqib ketish jarayoni",
    D="Demokratik islohotlarni yanada chuqurlashtirish")

fix("trd_11_001#056", "daraja",
    "3-darajada turib faqat ro‘yxatni eslashni talab qiladi (haqiqiy daraja 2); «qaysi juftlikda ikkala masala ham yoritilgan» "
    "konstruksiyasi 3-darajadagi #051 savol bilan takrorlanadi; kalit eng uzun.",
    "Savol qo‘llash topshirig‘iga aylantirildi: ikki mavzu darslik kirishida sanalgan masalalarga tasniflanadi (E01-06, E01-08).",
    "tahrirlandi",
    tur="Qo‘llash", kognitiv="qo‘llash",
    savol="Ikki dars mavzusi: 1) «Xususiylashtirish va kichik biznesni rivojlantirish»; 2) «O‘zbekistonning xalqaro "
          "tashkilotlar bilan hamkorligi». Ular darslik kirishida sanalgan qaysi masalalar doirasida o‘rganiladi?",
    A="1 — iqtisodiy islohotlarni chuqurlashtirish; 2 — ma’naviy-ruhiy poklanish",
    B="1 — huquqiy demokratik davlat qurilishi; 2 — jahon hamjamiyatidan o‘rin olish",
    C="1 — fuqarolik jamiyatini shakllantirish; 2 — milliy qadriyatlarning tiklanishi",
    D="1 — iqtisodiy islohotlarni chuqurlashtirish; 2 — jahon hamjamiyatidan o‘rin olish",
    kalit="D",
    izoh="Xususiylashtirish va kichik biznes iqtisodiy sohaga oid, shuning uchun darslikdagi «iqtisodiy islohotlarni "
         "chuqurlashtirishga doir tadbirlar» masalasiga kiradi. Xalqaro tashkilotlar bilan hamkorlik esa "
         "«O‘zbekistonning jahon hamjamiyatidan munosib o‘rin olishi» masalasini yoritadi.",
    distraktor_izoh="Ma’naviy-ruhiy poklanish va milliy qadriyatlar ma’naviy sohaga, huquqiy demokratik davlat va "
                    "fuqarolik jamiyati siyosiy-huquqiy sohaga oid; bu juftliklarda kamida bitta mavzu noto‘g‘ri tasniflangan.",
    bilim_elementi="E01-06 — Darslik masalasi: iqtisodiy islohotlarni chuqurlashtirishga doir tadbirlar",
    be_idlar=["E01-06", "E01-08", "E01-05", "E01-07"])

fix("trd_11_001#047", "til",
    "Kalitdagi «chuqurlashtirish bosqichini ochgan» iborasi darslikdagi ikki rasmiy bosqich atamasi bilan chalkashadi "
    "(D variantda «ikkinchi bosqich» bor).",
    "«Bosqich» so‘zi «jarayon» bilan almashtirildi (kalit va izohda).",
    C="Konsepsiya avval boshlangan islohotlarni chuqurlashtirish jarayonini boshlab bergan",
    izoh="«Yanada chuqurlashtirish» iborasi islohotlar va modernizatsiyalash 2010-yilgacha ham borganini ko‘rsatadi "
         "(darslikka ko‘ra, 2000-yildan faol yangilanish va modernizatsiyalash kuzatilgan). «Uning boshlanishi» "
         "chuqurlashtirish jarayoniga ishora qiladi; demak, konsepsiya chuqurlashtirish jarayonini boshlab bergan.")

fix("trd_11_001#054", "distraktor",
    "To‘g‘ri javob eng uzun va yagona to‘liq rasmiy nom (64 belgi, qolganlari 40–43).",
    "Variantlar bir xil uzunlik va bir jinsli shaklga keltirildi; kalit «Fuqarolik jamiyatini shakllantirish konsepsiyasi» bo‘ldi.",
    B="Mustaqil sud tizimining mustahkamlanib borishi",
    C="Uch hokimiyatli boshqaruv tizimining tashkil etilishi",
    D="Fuqarolik jamiyatini shakllantirish konsepsiyasi")

fix("trd_11_001#078", "distraktor",
    "To‘g‘ri javob 113 belgi, distraktorlar 78–84 — eng uzun va eng batafsil variant ishora beradi.",
    "Kalit ixchamlashtirildi.",
    B="2010-yil yo‘nalishi I. Karimov konsepsiyasi, 2-bosqich Sh. Mirziyoyev islohotlari bilan bog‘liq")

fix("trd_11_001#085", "distraktor",
    "5-darajada distraktorlar bema’ni (sovet yillari, «darslikda yoritilmagan») va kalit eng uzun — savol eslashsiz ham taxmin bilan yechiladi.",
    "Uchta distraktor tipik xatolarga asoslangan (rahbar almashuvi mezoni, islohot sekinlashuvi, faqat iqtisodiy soha) va uzunligi tenglashtirildi.",
    A="Bu yillarda davlat rahbari almashmagani, bosqichlar esa rahbarga qarab ajratilgani uchun",
    C="Bu yillarda bozor iqtisodiyotiga o‘tish to‘xtab, islohotlar sekinlashgani uchun",
    D="Ular faqat iqtisodiy sohaga oid bo‘lib, siyosiy hayotni qamramagani uchun",
    distraktor_izoh="Darslik bosqichlarni rahbar almashuvi bilan emas, bosib o‘tilgan yo‘lning mazmun-mohiyatini "
                    "obyektiv baholash asosida ajratadi; bozorga o‘tish to‘xtamagan — 2000-yildan liberallashtirish, "
                    "2010-yildan bozor islohotlari chuqurlashgan; 2000-yildan siyosiy hayotda ham demokratlashtirish chuqurlashgan.")

fix("trd_11_001#098", "distraktor",
    "5-darajadagi sabab-oqibat savolida distraktorlar faqat sanalar tartibini ochiq buzadi (2017 → 2000) — sabab-oqibatni bilmasdan yechiladi.",
    "Distraktorlar xronologik jihatdan ishonarli, lekin sabab yoki natija noto‘g‘ri bog‘langan zanjirlarga almashtirildi.",
    A="2000-yilgi vazifa uch hokimiyatni tuzdi, 2010-yildan bu tizim yanada demokratlashtirildi",
    C="2010-yilgi konsepsiya mustaqil sud tizimini mustahkamladi, 2017-yildan u isloh etildi",
    D="2000-yilgi vazifa liberallashtirishni chuqurlashtirdi, 2017-yildan uni konsepsiya davom ettirdi",
    distraktor_izoh="Uch hokimiyat 2000-yilgi vazifadan oldin, birinchi bosqich boshida tuzilgan; mustaqil sud tizimi "
                    "2000-yilgi vazifa natijasida mustahkamlangan, sud-huquq tizimini isloh etish esa 2010-yildan "
                    "boshlangan; konsepsiya 2017-yildan emas, 2010-yildan boshlangan jarayon bilan bog‘liq.")

for t in Q:
    for k in "ABCD":
        assert len(t[k]) <= 120, (t["asl_id"], k, len(t[k]))
    assert len(t["savol"]) <= 300, (t["asl_id"], len(t["savol"]))

json.dump(Q, open(P + "yakuniy_xom.json", "w"), ensure_ascii=False, indent=1)
json.dump(A, open(P + "audit.json", "w"), ensure_ascii=False, indent=1)
N = {"mavzu": "trd_11_001", "tekshirildi": 100, "tuzatishlar": T,
     "xulosa": {
       "fakt": "100 savol darslik (3–4-betlar) bilan solishtirildi: sana, shaxs, ibora va ketma-ketliklarda fakt xatosi yoki noto‘g‘ri kalit topilmadi.",
       "metodik": "Darajalar umuman mos; bitta 3-darajali eslash savoli qo‘llash topshirig‘iga aylantirildi. 3-darajadagi #051 va #055 hamda 5-darajadagi #095, #099 savollari eslashga yaqin, lekin bir nechta faktni birlashtirgani uchun qoldirildi.",
       "qamrov": "Barcha A/B elementlar qamralgan; E01-41 testga yaroqsiz deb asosli chiqarilgan. Mavzu 2 betlik bo‘lgani uchun bir fakt turli darajada qayta tekshiriladi (2010-yil yo‘nalishlari, I. Karimov konsepsiyasi), lekin ko‘nikma har gal o‘zgaradi.",
       "javob": "Har savol yechib chiqildi: bir nechta to‘g‘ri javob holati yo‘q; 6 savolda kalit uzunligi ishorasi va 2 ta 5-darajali savolda kuchsiz distraktorlar tuzatildi.",
       "texnik": "Imlo (‘ ’), kirill harfi, uzunlik chegaralari tekshirildi; audit.json dagi yakuniy_holat moslashtirildi; savollar tartibi o‘zgarmagan."}}
json.dump(N, open(P + "nazorat.json", "w"), ensure_ascii=False, indent=1)
print(len(T), "tuzatish")
