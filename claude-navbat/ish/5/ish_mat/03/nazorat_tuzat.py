#!/usr/bin/env python3
"""Mustaqil nazorat tuzatishlari (trd_11_003): yakuniy_xom.json, audit.json, nazorat.json."""
import json

P = "/opt/claude-navbat/ish/5/ish_mat/03"
X = json.load(open(f"{P}/yakuniy_xom.json", encoding="utf-8"))
AU = json.load(open(f"{P}/audit.json", encoding="utf-8"))
au = {a["asl_id"]: a for a in AU}
K = "trd_11_003#"


def q(n):
    return next(t for t in X if t["asl_id"] == K + n)


T = []  # tuzatishlar

# 1) #098 (3-daraja, bitta fakt) <-> #029 (2-daraja, ikki davrni taqqoslash): o‘rinlari ham almashtiriladi,
#    shunda boshqa savollarning ID lari o‘zgarmaydi.
i98 = X.index(q("098")); i29 = X.index(q("029"))
t98, t29 = X[i98], X[i29]
if t98["daraja"] == 3:
    t98["daraja"] = 2; t98["kognitiv"] = "tushunish"; t98["tur"] = "Fakt"
    t29["daraja"] = 3; t29["kognitiv"] = "tahlil"
    t29["B"] = "Oliy Kengash deb atalib, 250 deputatli edi"
    t29["D"] = "Oliy Majlis deb atalib, 150 deputatli edi"
    t29["izoh"] = ("1990–1994-yillarda parlament Oliy Kengash deb atalib, 150 deputatdan iborat edi. "
                   "1995–2004-yillarda esa 250 deputatli bir palatali Oliy Majlis ishladi; ikki palata 2005-yildan joriy etildi.")
    t29["distraktor_izoh"] = ("Ikki palata 2005-yildan; «Oliy Kengash» nomi birinchi davrga tegishli, "
                              "150 esa Oliy Kengash deputatlari soni.")
    t29["audit_holati"] = "ko‘chirildi"
    X[i98], X[i29] = t29, t98
a = au[K + "029"]
a.update(haqiqiy_daraja=3, kognitiv_haqiqiy="tahlil", buzilgan_mezonlar=[5, 6], qaror="DARAJANI O‘ZGARTIRISH",
         muammo="Ikki distraktor bir xil ma’noda (ikki palatali); ikki davrni taqqoslash 3-daraja talabiga mos.",
         sabab="Nazoratda: 3-darajaga ko‘chirildi (#098 bilan almashtirib), distraktorlar bir jinsli qilindi.",
         yakuniy_holat="ko‘chirildi")
a = au[K + "098"]
a.update(haqiqiy_daraja=2, sabab="Bitta fakt (o‘zgarish yo‘nalishi) — nazoratda 2-darajaga tushirildi.")
T.append({"id": "03-03-060", "asl_id": K + "098", "turi": "daraja",
          "muammo": "3-darajada, lekin bitta o‘zgarish yo‘nalishini eslash bilan yechiladi.",
          "tuzatish": "2-darajaga ko‘chirildi (#029 bilan o‘rin almashdi), kognitiv «tushunish»."})
T.append({"id": "03-02-028", "asl_id": K + "029", "turi": "distraktor",
          "muammo": "«Senat va Qonunchilik palatasiga bo‘lingan» va «Ikki palatadan iborat» — bir xil ma’noli ikki distraktor; ikki davrni taqqoslash 3-daraja talabi.",
          "tuzatish": "Distraktorlar nom/son kombinatsiyasiga almashtirildi; 3-darajaga ko‘chirildi, holat «ko‘chirildi»."})

# 2) #086 — sabab qismi 3 variantda bir xil edi, savol amalda #038 ni takrorlardi.
t = q("086")
t["A"] = "1992-yilgi Oliy Kengash qarorlari sabab bo‘lgan; SSSR IIV qo‘shinlari Prezidentga bo‘ysundirilgan"
t["B"] = "Moskvadagi to‘ntarish sabab bo‘lgan; Mudofaa ishlari vazirligi tashkil qilingan"
t["C"] = "Moskvadagi to‘ntarish sabab bo‘lgan; SSSR IIV qo‘shinlari Prezidentga bo‘ysundirilgan"
t["D"] = "Xavfsizlik kengashining taklifi sabab bo‘lgan; SSSR IIV qo‘shinlari Prezidentga bo‘ysundirilgan"
t["kalit"] = "C"
t["izoh"] = ("1991-yil 19–21-avgustdagi Moskvadagi to‘ntarishdan keyin hududiy yaxlitlikni qurolli himoya qilish yo‘lida "
             "qadamlar qo‘yildi: 25-avgust farmoni bilan IIV va DXK respublika tasarrufiga o‘tdi, SSSR IIV qo‘shinlari "
             "Prezidentga bo‘ysundirildi.")
t["distraktor_izoh"] = ("Oliy Kengash qarorlari 1992-yil yanvarda, Xavfsizlik kengashi 1995-yilda paydo bo‘lgan — ular 1991-yilgi "
                        "farmonga sabab bo‘la olmaydi; Mudofaa ishlari vazirligi 6-sentabr farmoni bilan tuzilgan.")
t["manba_bet"] = "18–20"
if "E03-58" not in t["be_idlar"]:
    t["be_idlar"].append("E03-58")
au[K + "086"]["sabab"] = ("4-darajaga tushirildi; nazoratda sabab qismi turlicha (xronologik tekshiriladigan) qilindi, "
                          "aks holda savol #038 ni takrorlardi.")
au[K + "086"]["be_idlar"] = t["be_idlar"]
T.append({"id": "03-04-078", "asl_id": K + "086", "turi": "takror",
          "muammo": "Uch variantda sabab bir xil («Moskvadagi to‘ntarish»), savol amalda 2-darajadagi #038 ni (25-avgust farmoni mazmuni) takrorlardi.",
          "tuzatish": "Sabab qismi turlicha qilindi (1992-yilgi qarorlar, 1995-yilgi Kengash — anaxronizm), endi sabab va mazmunni bog‘lash talab etiladi."})

# 3) #083 — 4-darajada, amalda ro‘yxatdan bitta okrugni topish; ko‘p fikrli tahlilga aylantirildi.
t = q("083")
t["savol"] = ("Harbiy okruglarga oid fikrlardan qaysilari to‘g‘ri? 1) Toshkent viloyati Markaziy harbiy okrugga kiradi; "
              "2) Xorazm viloyati Qoraqalpog‘iston Respublikasi bilan bir okrugda; 3) eng ko‘p viloyatni birlashtirgan okrug "
              "nomida «maxsus» so‘zi bor; 4) Sharqiy harbiy okrugga to‘rt viloyat kiradi.")
t["A"], t["B"], t["C"], t["D"], t["kalit"] = "1, 2", "2, 3", "3, 4", "1, 4", "B"
t["izoh"] = ("Xorazm viloyati Qoraqalpog‘iston Respublikasi bilan birga Shimoli-g‘arbiy harbiy okrugga kiradi. "
             "To‘rt viloyat (Buxoro, Navoiy, Qashqadaryo, Surxondaryo) Janubi-g‘arbiy maxsus harbiy okrugga kiradi — bu eng ko‘p.")
t["distraktor_izoh"] = ("Toshkent viloyati Toshkent shahri bilan birga Toshkent harbiy okrugiga kiradi; Sharqiy okrugda uchta viloyat "
                        "(Andijon, Namangan, Farg‘ona) bor.")
t["kognitiv"] = "tahlil"; t["tur"] = "Taqqoslash"
au[K + "083"]["sabab"] = "4-darajaga tushirildi; nazoratda to‘rt fikrni tekshiradigan tahlil savoliga aylantirildi."
T.append({"id": "03-04-077", "asl_id": K + "083", "turi": "daraja",
          "muammo": "4-darajada, lekin ro‘yxatdan bitta okrugni sanab topish bilan yechiladi; «maxsus» belgisi uch variantda takrorlanib, ikkinchi qism ma’nosiz edi.",
          "tuzatish": "To‘rt fikrni tekshiradigan tahlil savoliga aylantirildi (holat «ko‘chirildi» saqlandi)."})

# 4) #058 — to‘g‘ri javobda «qurolli» so‘zi bor edi, distraktorlarda yo‘q (ishora).
t = q("058")
t["B"] = t["B"].replace("hududiy yaxlitlikni himoya", "hududiy yaxlitlikni qurolli himoya")
t["D"] = t["D"].replace("hududiy yaxlitlikni himoya", "hududiy yaxlitlikni qurolli himoya")
T.append({"id": "03-05-082", "asl_id": K + "058", "turi": "distraktor",
          "muammo": "Faqat to‘g‘ri javobda darslik iborasi «qurolli himoya qilish zarurati» to‘liq berilgan — ishora.",
          "tuzatish": "Distraktorlarda ham ibora bir xil shaklga keltirildi."})

# 5) 3-darajadagi kognitiv yorliqlar («tushunish» → «tahlil») — sabab-oqibatni bog‘laydigan savollar.
for n in ("041", "052", "073"):
    q(n)["kognitiv"] = "tahlil"
T.append({"id": "03-03-041, 03-03-046, 03-03-050", "asl_id": "trd_11_003#041, #052, #073", "turi": "daraja",
          "muammo": "3-darajadagi sabab-oqibat savollarida kognitiv «tushunish» deb belgilangan.",
          "tuzatish": "kognitiv «tahlil» qilindi (savol matni o‘zgarmadi)."})

json.dump(X, open(f"{P}/yakuniy_xom.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(AU, open(f"{P}/audit.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

N = {"mavzu": "trd_11_003", "tekshirildi": 100, "tuzatishlar": T,
     "xulosa": {
         "fakt": "100 savol yechib chiqildi; barcha kalitlar darslik (11–21-betlar) bilan mos, fakt xatosi topilmadi.",
         "metodik": "2 ta daraja nomuvofiqligi tuzatildi (#098 3→2, #029 2→3; #083 4-darajaga mos tahlilga aylantirildi); "
                    "3 ta kognitiv yorliq to‘g‘rilandi. #097 (4-daraja, vazir nomzodini tasdiqlash) va #075 (3-daraja) "
                    "chegaraviy — bitta elementni qo‘llash; qoldirildi.",
         "qamrov": "69 testga yaroqli elementdan 68 tasi qamralgan; qolgan bitta element istisno bilan qo‘shimcha bankda.",
         "javob": "Har savolda bitta to‘g‘ri javob; bir ma’noli ikki distraktor (#029) va ishora (#058) tuzatildi; "
                  "#086 ning #038 bilan takrori bartaraf etildi. #057, #086, #038 bir mavzuni (25-avgust farmoni) turli "
                  "ko‘nikmada so‘raydi — maqbul.",
         "texnik": "Savollar tartibi saqlandi (#098 va #029 o‘rin almashdi, ID lari o‘zaro almashdi, boshqa ID lar o‘zgarmadi); "
                   "audit.json yakuniy_holat moslashtirildi."}}
json.dump(N, open(f"{P}/nazorat.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("tayyor", len(T))
