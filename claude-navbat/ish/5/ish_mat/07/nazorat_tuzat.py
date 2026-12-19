#!/usr/bin/env python3
"""Mustaqil nazorat tuzatishlari (07-mavzu): yakuniy_xom.json, audit.json, nazorat.json."""
import json

P = "/opt/claude-navbat/ish/5/ish_mat/07"
Y = json.load(open(f"{P}/yakuniy_xom.json", encoding="utf-8"))
A = json.load(open(f"{P}/audit.json", encoding="utf-8"))
N = json.load(open("/opt/claude-navbat/ish/5/natija/tarix/json/trd_11_007.json", encoding="utf-8"))
ID = {t["asl_id"]: t["id"] for t in N["testlar"]}
by = {q["asl_id"]: q for q in Y}
au = {a["asl_id"]: a for a in A}
T = []


def opt(asl, kalit_matn=None, **o):
    """o: harf→yangi matn (kalit harfi bo‘yicha emas, joriy harf bo‘yicha)."""
    q = by[asl]
    for k, v in o.items():
        q[k] = v


def saqlandidan(asl, savol, sabab):
    q = by[asl]
    q["savol"] = savol
    q["audit_holati"] = "tahrirlandi"
    a = au[asl]
    a["yakuniy_holat"] = "tahrirlandi"
    if a.get("qaror") == "SAQLASH":
        a["qaror"] = "TAHRIRLASH"
    a["sabab"] = (a.get("sabab") or "") + " Mustaqil nazorat: " + sabab
    if 11 not in a.get("buzilgan_mezonlar", []):
        pass


def yoz(asl, turi, muammo, tuzatish):
    T.append({"id": ID[asl], "asl_id": asl, "turi": turi, "muammo": muammo, "tuzatish": tuzatish})


# --- Kalit uzunligi bo‘yicha ishora (distraktor) ---
q = by["trd_11_007#056"]
assert q["kalit"] == "C"
q["A"] = "Konvertatsiya — xarajatni qaytarmaslik sharti bilan qoplash uchun pul berish"
q["B"] = "Konvertatsiya — faoliyatni moddiy-texnik ta’minlashni boshqarish tizimi"
q["C"] = "Konvertatsiya — milliy valutani xorijiy valutaga erkin, cheklanmagan almashtirish"
q["D"] = "Konvertatsiya — soliq solinadigan bazani kengaytirib, soliq yukini kamaytirish"
saqlandidan("trd_11_007#056",
            "2017-yil 5-sentabrdan xorijiy valutaning cheklovsiz almashtirila boshlanishi nega so‘mni "
            "konvertatsiyalash yo‘lidagi muhim qadam deb baholanadi?",
            "kalit boshqa variantlardan ancha uzun edi — variantlar bir xil shaklga keltirildi.")
yoz("trd_11_007#056", "distraktor",
    "To‘g‘ri javob eng uzun va yagona to‘liq ta’rif (105 belgi, qolganlari 53–72) — uzunlik javobni ochib qo‘yadi.",
    "Barcha variantlar «Konvertatsiya — …» shaklida, 70–83 belgiga tenglashtirildi; savol matni qayta tahrirlandi, holat «tahrirlandi».")

q = by["trd_11_007#060"]
assert q["kalit"] == "D"
q["A"] = "Soliq bazasi qisqarib, davlat byudjeti daromadlari keskin kamaydi"
q["C"] = "Savdoda yagona to‘lov o‘rniga uchta to‘lov qayta joriy etildi"
q["D"] = "Kichik va xususiy biznesni rivojlantirish rag‘batlantirildi"
saqlandidan("trd_11_007#060",
            "Darslikka ko‘ra yagona soliq to‘lovining 2008-yildan keyin 10 foizdan 5 foizgacha "
            "bosqichma-bosqich tushirilishi qanday natija berdi?",
            "kalit boshqa variantlardan ikki baravar uzun edi — variantlar tenglashtirildi.")
yoz("trd_11_007#060", "distraktor",
    "Kalit 103 belgi, qolgan variantlar 41–68 belgi — eng uzun javob ishora beradi.",
    "Kalit qisqartirildi, ikki distraktor to‘ldirildi (58–68 belgi); savol matni qayta tahrirlandi, holat «tahrirlandi».")

q = by["trd_11_007#041"]
assert q["kalit"] == "C"
q["C"] = "Birinchisida davlat aralashuvi kamaytirildi, ikkinchisida nochor korxonalar sog‘lomlashtirildi"
saqlandidan("trd_11_007#041",
            "2000-yildan boshlangan islohotlar bosqichi bilan 2008-yildagi real sektor farmonining "
            "ustuvor yo‘nalishlari qanday farqlanadi?",
            "kalit eng uzun edi — teskari juftlik bilan bir shaklga keltirildi.")
yoz("trd_11_007#041", "distraktor",
    "Kalit 112 belgi, boshqalari 81–94 belgi; «ustuvor bo‘lgan» qo‘shimchasi bilan ajralib turardi.",
    "Kalit teskari juftlik varianti bilan bir xil grammatik shaklga keltirildi (93 belgi); savol matni tahrirlandi.")

q = by["trd_11_007#050"]
assert q["kalit"] == "D"
q["B"] = "To‘rtinchisida dastlabki xususiy tijorat banklari va kredit uyushmalari ish boshladi"
q["C"] = "To‘rtinchisida 2008-yilgi jahon inqirozi oqibatlarini bartaraf etish choralari ko‘rildi"
q["D"] = "To‘rtinchisi 2016-yil farmoni bilan boshlanib, tekshirishlarga moratoriy e’lon qilindi"
saqlandidan("trd_11_007#050",
            "Kichik biznes rivojining to‘rtinchi bosqichini uchinchi bosqichdan ajratib turadigan belgi qaysi?",
            "kalit eng uzun va eng batafsil edi — variantlar tenglashtirildi.")
yoz("trd_11_007#050", "distraktor",
    "Kalit 98 belgi, ikki distraktor 53–59 belgi — eng batafsil javob ishora beradi.",
    "Distraktorlar to‘ldirildi, kalit qisqartirildi (81–87 belgi); savol matni tahrirlandi, holat «tahrirlandi».")

q = by["trd_11_007#022"]
assert q["kalit"] == "A"
q["A"] = "Import qilinadigan mahsulot o‘rniga shunday mahsulotni respublikaning o‘zida ishlab chiqarish"
q["B"] = "Nochor korxonalarni tijorat banklariga sotish yoki to‘g‘ridan-to‘g‘ri balansiga berish"
q["C"] = "Alohida chegaralangan hududda bojxona va soliq imtiyozlari bilan sanoat zonasini tuzish"
q["D"] = "Ishlab chiqaruvchi kichik korxonalar uchun yagona soliq to‘lovi stavkasini pasaytirish"
yoz("trd_11_007#022", "distraktor",
    "Kalit 98 belgi, distraktorlar 67–76 belgi.",
    "Variantlar 83–94 belgiga tenglashtirildi (mazmun o‘zgarmagan).")

q = by["trd_11_007#045"]
assert q["kalit"] == "A"
q["B"] = "Nochor korxonalarni tijorat banklari mablag‘lari hisobidan moliyaviy sog‘lomlashtirish"
q["C"] = "Paxta eksportini tiklab, respublikaga keladigan valuta tushumini ko‘paytirish"
q["D"] = "Erkin iqtisodiy zonalar orqali mamlakatga chet el kapitali va texnologiyasini jalb qilish"
yoz("trd_11_007#045", "distraktor",
    "Kalit 90 belgi, distraktorlar 61–76 belgi.",
    "Distraktorlar mazmuni saqlangan holda 77–89 belgiga to‘ldirildi.")

q = by["trd_11_007#049"]
assert q["kalit"] == "A"
q["B"] = "II bosqichda — keng qamrovli xususiylashtirishda; III bosqichda — 2011–2015-yillardagi islohotlarga oid qarorda"
q["C"] = "Faqat IV bosqichda — 2018-yilgi Davlat dasturida tadbirkorlarni tekshirishga moratoriy e’lon qilish orqali"
q["D"] = "I bosqichda — erkin iqtisodiy zonalar to‘g‘risidagi qonunda; II bosqichda — sug‘urta faoliyati to‘g‘risidagi qonunda"
yoz("trd_11_007#049", "distraktor",
    "Kalit 111 belgi, distraktorlar 81–96 belgi.",
    "Distraktorlar 105–115 belgiga to‘ldirildi.")

q = by["trd_11_007#054"]
assert q["kalit"] == "A"
q["C"] = "Kichik mulkdorlar sinfining shakllanishi so‘mning xorijiy valutaga erkin konvertatsiyasi sharoitida kechgan"
q["D"] = "Dastlabki xususiy banklarning ochilishi jahon bozorida paxta narxining keskin o‘sishi sharoitida kechgan"
yoz("trd_11_007#054", "distraktor",
    "Kalit 115 belgi, ikki distraktor 89–90 belgi.",
    "Ikki distraktor 103–107 belgiga to‘ldirildi.")

q = by["trd_11_007#067"]
assert q["kalit"] == "A"
q["A"] = "II bosqichda kredit uyushmalari paydo bo‘ldi, so‘ng imtiyozli kredit huquqi va bank krediti kengaydi"
q["C"] = "2008-yildagi jahon inqirozi tufayli kichik biznes subyektlariga bank kreditlari berish to‘xtatildi"
q["D"] = "Imtiyozli kredit olish huquqi I bosqichda belgilanib, II bosqichda esa butunlay bekor qilindi"
yoz("trd_11_007#067", "distraktor",
    "Kalit 119 belgi (120 lik chegaraga yaqin), distraktorlar 74–100 belgi.",
    "Kalit qisqartirildi, distraktorlar to‘ldirildi (93–102 belgi).")

q = by["trd_11_007#078"]
assert q["kalit"] == "A"
q["A"] = "Korxonalarni sog‘lomlashtirish, investitsiya jalb qilish va soliq-kredit yengilliklari birga olib borilgan"
q["B"] = "Iqtisodiy siyosat faqat paxta eksportini tiklash va kamayib ketgan valuta zaxirasini saqlashga qaratilgan"
q["C"] = "Erkin iqtisodiy zonalar to‘g‘risidagi ilk qonun qabul qilinib, mamlakatda zonalar tizimi yaratila boshlagan"
q["D"] = "Tadbirkorlarni tekshirishga moratoriy e’lon qilinib, eski Soliq kodeksi butunlay bekor qilingan"
yoz("trd_11_007#078", "distraktor",
    "Kalit 113 belgi, distraktorlar 86–90 belgi — eng uzun va eng umumlashgan javob.",
    "Kalit qisqartirildi, distraktorlar to‘ldirildi (94–108 belgi).")

q = by["trd_11_007#098"]
assert q["kalit"] == "A"
q["C"] = "Zonalar soni to‘g‘ri berilgan, lekin loyihalar 46 ta, farmatsevtika korxonalari esa 14 ta bo‘lgan"
q["D"] = "Raqamlar to‘g‘ri, faqat farmatsevtika korxonalari 2016-yilda qurib bitkazilib, foydalanishga topshirilgan"
yoz("trd_11_007#098", "distraktor",
    "Kalit 110 belgi, ikki distraktor 78–88 belgi.",
    "Ikki distraktor 96–106 belgiga to‘ldirildi.")

q = by["trd_11_007#069"]
assert q["kalit"] == "D"
q["A"] = "2011-yil, “Kichik biznes va xususiy tadbirkorlik yili” davlat dasturi to‘g‘risidagi qaror; III bosqich"
q["B"] = "2017-yil, “Erkin iqtisodiy zonalar faoliyatini faollashtirish va kengaytirish” farmoni; IV bosqich"
q["C"] = "2016-yil, “Tadbirkorlik faoliyatining jadal rivojlanishini ta’minlash” to‘g‘risidagi farmon; III bosqich"
yoz("trd_11_007#069", "distraktor",
    "Kalit 107 belgi, distraktorlar 82–91 belgi.",
    "Distraktorlar 97–102 belgiga to‘ldirildi (hujjat nomlari darslikdagidek).")

# --- manba_bet ---
by["trd_11_007#059"]["manba_bet"] = "49–52"
yoz("trd_11_007#059", "manba_bet",
    "Valuta qarori (2017-yil 2-sentabr) 49-betdagi «Yodda tuting!»da, lekin manba_bet «50–52» edi.",
    "manba_bet «49–52» qilindi.")
by["trd_11_007#070"]["manba_bet"] = "49–50"
yoz("trd_11_007#070", "manba_bet",
    "«Jizzax», «Angren» farmonlari maqsadi (investitsiya jalb etish, ish o‘rinlari) 49–50-betlarda; manba_bet faqat «49» edi.",
    "manba_bet «49–50» qilindi.")

# --- tur ---
by["trd_11_007#043"]["tur"] = "Qo‘llash"
yoz("trd_11_007#043", "til",
    "4-darajadagi «fikrdagi xatoni tuzatish» topshirig‘i «Fakt» turida belgilangan edi.",
    "tur «Qo‘llash» qilindi (metadata).")

json.dump(Y, open(f"{P}/yakuniy_xom.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(A, open(f"{P}/audit.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

for q in Y:
    for k in "ABCD":
        assert len(q[k]) <= 120, (q["asl_id"], k, len(q[k]))
    assert len(q["savol"]) <= 300 or q.get("rasm"), q["asl_id"]

nz = {"mavzu": "trd_11_007", "tekshirildi": 100, "tuzatishlar": T,
      "xulosa": {
          "fakt": "100 savol darslik (45–52-betlar; 52-bet kitobdan tekshirildi) bilan solishtirildi: kalitlar to‘g‘ri, "
                  "darslikka zid fakt topilmadi. Sanalar, foizlar (15%, 25%, 10→8→7→5%), zona nomlari va bosqich chegaralari mos.",
          "metodik": "Darajalar umuman kognitiv talabga mos; 5-darajada 20 ta savol 5 xil ms_turi bo‘yicha (5/5/4/3/3), "
                     "eslash bilan yechiladigani yo‘q. Ayrim 2-darajadagi savollar (#026, #040) amalda eslash, 3-darajadagi "
                     "atama farqlash savollari (#051, #085) 2–3-daraja chegarasida — jiddiy emas, qoldirildi. "
                     "#023 va #074 bir xil faktlarga (Angren/Jizzax maqomi, 2016-yilgi qayta nomlash) tayanadi, lekin konstruksiya farqli.",
          "qamrov": "be_idlar savol mazmuniga mos; xaritadagi qamralmagan elementlar istisno/qoshimcha_bank da qayd etilgan.",
          "javob": "Har savolda bitta to‘g‘ri javob; 12 ta savolda kalit uzunligi bo‘yicha ishora bor edi — tenglashtirildi. "
                   "Izohlarda variant harflari yo‘q.",
          "texnik": "2 ta manba_bet va 1 ta tur maydoni tuzatildi; 4 ta saqlangan savol «tahrirlandi»ga o‘tkazildi "
                    "(audit.json da yakuniy_holat va qaror moslashtirildi). Ayrim savollarda “ ” va « » qo‘shtirnoqlari aralash."}}
json.dump(nz, open(f"{P}/nazorat.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(T), "tuzatish")
