#!/usr/bin/env python3
"""Mustaqil sifat nazorati (9-bosqich) tuzatishlari: yakuniy_xom.json va nazorat.json."""
import json

P = "/opt/claude-navbat/ish/5/ish_mat/10"
xom = json.load(open(f"{P}/yakuniy_xom.json", encoding="utf-8"))
T = xom["testlar"] if isinstance(xom, dict) else xom
by = {t["asl_id"]: t for t in T}

# 1) #045 — bema'ni distraktorlar almashtirildi
t = by["trd_11_010#045"]
assert t["kalit"] == "A"
t["B"] = "Islom dinidagi 16 ta mazhabga tegishli jami 2238 ta masjid bor"
t["C"] = "2238 ta diniy tashkilotdan faqat 16 tasi konfessiya maqomiga ega"
t["D"] = "16 ta konfessiyaning har biri 2238 tadan tashkilotga ega"
t["distraktor_izoh"] = ("16 ta konfessiya faqat islom mazhablari emas — xristian, yahudiy, buddaviy va boshqa "
                        "konfessiyalar ham bor, masjidlar esa 2033 ta; konfessiya — tashkilot maqomi emas, e’tiqod "
                        "yo‘nalishi; 2238 — jami son, har bir konfessiyaniki emas.")
t["be_idlar"] = ["E10-45", "E10-33", "E10-17", "E10-06"]
t["manba_bet"] = "66–70"

# 2) #047 — #030 va #094 bilan joylashuv (Toshkent/Samarqand) takrori olib tashlandi
t = by["trd_11_010#047"]
assert t["kalit"] == "A"
t["savol"] = ("Imom Buxoriy nomi bilan bog‘liq ikki muassasa — islom instituti va xalqaro ilmiy-tadqiqot markazi "
              "haqida qaysi fikr to‘g‘ri?")
t["A"] = "Institut — diniy o‘quv yurti, markaz tarkibida esa hadisshunoslik oliy maktabi bor"
t["B"] = "Institut 2017-yil 27-martdagi qaror bilan markazning bo‘linmasi sifatida tashkil etilgan"
t["C"] = "Markaz tarkibida islom instituti va 9 ta o‘rta maxsus islom bilim yurti tashkil etilgan"
t["D"] = "Ikkalasi ham 2017-yil 15-dekabrdagi Prezident farmoni asosida tuzilgan"
t["izoh"] = ("Imom Buxoriy nomidagi Toshkent islom instituti darslikda 16 konfessiyaga mansub diniy ta’lim "
             "muassasalari qatorida tilga olingan. Imom Buxoriy xalqaro ilmiy-tadqiqot markazi 2017-yil 27-martdagi "
             "qaror bilan tuzilgan, uning tarkibida hadisshunoslik oliy maktabi, hadis, kalom va qiroat ilmi xonalari, "
             "qo‘lyozmalar kutubxonasi va muzey tashkil etilgan.")
t["distraktor_izoh"] = ("27-mart qarori markazni tuzgan, institut uning bo‘linmasi emas; markaz tarkibida institut va "
                        "bilim yurtlari yo‘q (oliy maktab, xonalar, kutubxona, muzey); 15-dekabr farmoni — Islom "
                        "akademiyasi.")
t["be_idlar"] = ["E10-34", "E10-40", "E10-39"]

# 3) #094 — 2-fikr (institut Samarqandda) #030 va #047 bilan takror edi; universitet yiliga almashtirildi
t = by["trd_11_010#094"]
assert t["kalit"] == "D" and t["D"] == "1, 3, 4"
t["savol"] = ("Diniy ta’limga oid to‘g‘ri fikrlarni aniqlang: 1) respublikada 9 ta o‘rta maxsus islom bilim yurti bor; "
              "2) Toshkent Islom universitetiga 2017-yilda asos solingan; 3) talabalar dunyoviy ilmlarni ham oladi; "
              "4) pravoslav va protestant seminariyalari faoliyat yuritadi.")
t["izoh"] = ("Darslikka ko‘ra 9 ta o‘rta maxsus islom bilim yurti, pravoslav va protestant seminariyalari faoliyat "
             "yuritadi, ularda talabalar dunyoviy ilmlarni ham oladi. Toshkent Islom universitetiga esa 1999-yilda "
             "asos solingan, shuning uchun 2-fikr xato.")
t["distraktor_izoh"] = ("2-fikr xato: universitetga 1999-yilda Islom Karimov tashabbusi bilan asos solingan; 2017-yil — "
                        "Imom Buxoriy markazi, Islom madaniyati markazi va Islom akademiyasi tuzilgan yil.")
t["be_idlar"] = ["E10-34", "E10-37"]

json.dump(xom, open(f"{P}/yakuniy_xom.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

nz = {
    "mavzu": "trd_11_010", "tekshirildi": 100,
    "tuzatishlar": [
        {"id": "10-04-070", "asl_id": "trd_11_010#045", "turi": "distraktor",
         "muammo": "Distraktorlar bema’ni edi («har bir tashkilotda 2238 tadan dindor», «2238 masjiddan 16 tasi "
                   "boshqa konfessiyaga berilgan») — 4-darajada savol tanlovsiz yechilardi.",
         "tuzatish": "Ikki distraktor tipik xatolarga almashtirildi: 16 konfessiyani faqat islom mazhablari deb "
                     "bilish va konfessiyani tashkilot maqomi deb tushunish; be_idlar ga E10-06 qo‘shildi."},
        {"id": "10-04-072", "asl_id": "trd_11_010#047", "turi": "takror",
         "muammo": "Kalit «institut Toshkentda, markaz Samarqandda» edi — xuddi shu fakt 10-04-066 va 10-04-080 da "
                   "bir xil usulda tekshirilgan.",
         "tuzatish": "Variantlar markaz tarkibi (hadisshunoslik oliy maktabi) va institut maqomini farqlashga "
                     "qaratildi; be_idlar: E10-34, E10-40, E10-39."},
        {"id": "10-04-080", "asl_id": "trd_11_010#094", "turi": "takror",
         "muammo": "Xato 2-fikr («islom instituti Samarqandda») 10-04-066 va 10-04-072 dagi joylashuv tuzog‘ini "
                   "takrorlardi.",
         "tuzatish": "2-fikr «Toshkent Islom universitetiga 2017-yilda asos solingan» (darslikda 1999) ga "
                     "almashtirildi; kalit (1, 3, 4) saqlandi, be_idlar: E10-34, E10-37."},
    ],
    "xulosa": {
        "fakt": "100 savol darslik (65–70-betlar) bilan solishtirildi: sana, son (89/2033/2238/16/2400/88 %), "
                "hujjat va muassasa nomlari to‘g‘ri; fakt xatosi topilmadi.",
        "metodik": "Darajalar umuman mos; 3-darajadagi 4 ta savol (10-03-047, 054, 056, 057) aslida tushunish "
                   "darajasida — chegaraviy, lekin bir nechta elementni bog‘lagani uchun qoldirildi. 5-darajada "
                   "faqat eslash bilan yechiladigan savol yo‘q, ms_turi taqsimoti 5/5/4/3/3.",
        "qamrov": "51 ta testga yaroqli elementning hammasi qamralgan (100 %); be_idlar mazmunga mos.",
        "javob": "Har savol yechib ko‘rildi: kalitlar to‘g‘ri, ikkinchi to‘g‘ri variant yo‘q; 1 savolda bema’ni "
                 "distraktorlar va 2 savolda joylashuv faktining takrori tuzatildi. 10-01-001/002 o‘xshash shaklda, "
                 "lekin turli faktni (1991 qonun / 1998 tahrir) so‘raydi — qoldirildi.",
        "texnik": "Imlo (‘ ’), kirill harfi va ASCII apostrof yo‘q; savollar tartibi va asl_id lar o‘zgarmagan; "
                  "audit_holati o‘zgarmadi (almashtirildi/ko‘chirildi), audit.json ga tuzatish kerak bo‘lmadi.",
    },
}
json.dump(nz, open(f"{P}/nazorat.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("tayyor")
