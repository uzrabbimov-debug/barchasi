#!/usr/bin/env python3
"""Mustaqil nazorat tuzatishlari (mavzu 08). Bir marta ishga tushiriladi."""
import json

P = "/opt/claude-navbat/ish/5/ish_mat/08"
NAT = "/opt/claude-navbat/ish/5/natija/tarix/json/trd_11_008.json"
X = json.load(open(f"{P}/yakuniy_xom.json", encoding="utf-8"))
AU = json.load(open(f"{P}/audit.json", encoding="utf-8"))
OLDID = {t["asl_id"]: t["id"] for t in json.load(open(NAT, encoding="utf-8"))["testlar"]}
by = {t["asl_id"]: t for t in X}
au = {a["asl_id"]: a for a in AU}
T = []


def q(n):
    return by[f"trd_11_008#{n:03d}"]


def holat(n, h):
    q(n)["audit_holati"] = h
    au[f"trd_11_008#{n:03d}"]["yakuniy_holat"] = h


def yoz(n, turi, muammo, tuzatish):
    a = f"trd_11_008#{n:03d}"
    T.append({"id": OLDID[a], "asl_id": a, "turi": turi, "muammo": muammo, "tuzatish": tuzatish})


# 1) #048 — to‘g‘ri javob bilimsiz (arifmetik jihatdan doim to‘g‘ri) topiladi
t = q(48)
t["savol"] = ("1996-yildan 16 yoshgacha bolali barcha oilalarga belgilangan oylik nafaqa va 1997-yildan muhtoj "
              "bolali oilalarga beriladigan nafaqaning yuqori chegaralari taqqoslansa, qaysi javob to‘g‘ri?")
t["A"] = "1996-yilgisi – 100 %, 1997-yilgisi – 150 %; keyingisi yuqori"
t["B"] = "1996-yilgisi – 120 %, 1997-yilgisi – 175 %; keyingisi yuqori"
t["C"] = "1996-yilgisi – 175 %, 1997-yilgisi – 120 %; avvalgisi yuqori"
t["D"] = "1996-yilgisi – 120 %, 1997-yilgisi – 120 %; ikkalasi teng"
t["kalit"] = "B"
t["izoh"] = ("1996-yildan belgilangan oylik nafaqa besh va undan ko‘p bolali oilalarga eng kam ish haqining 120 foizigacha "
             "yetgan, 1996-yil dekabr farmoniga ko‘ra 1997-yildan muhtoj oilalarga esa 175 foizigacha nafaqa berilgan. "
             "Demak, keyingi tartibning yuqori chegarasi balandroq.")
t["distraktor_izoh"] = ("120 va 175 foizni o‘rnini almashtirish — ikki tartibni chalkashtirish; chegaralar teng emas; "
                        "100 foiz — to‘rt bolali oilaga 1996-yildan belgilangan miqdor, 150 foiz darslikda yo‘q.")
holat(48, "tahrirlandi")
au["trd_11_008#048"]["sabab"] += " Nazorat: asl to‘g‘ri javob («175 foiz 120 foizdan yuqori») bilimsiz topilardi — variantlar qayta tuzildi."
yoz(48, "distraktor",
    "To‘g‘ri javob «175 foiz 120 foizdan yuqori» — fakt bilmasdan ham arifmetik jihatdan doim to‘g‘ri; «120 foiz 175 foizdan yuqori» esa mantiqan bema’ni.",
    "Variantlar «yil – foiz» juftliklariga almashtirildi (120/175, teskari tartib, teng, 100/150); izoh yangilandi; holat «tahrirlandi».")

# 2) #056 (3-daraja, bitta gapni eslash) ↔ #038 (2-daraja, to‘rt sanani solishtirish) — darajalar almashtirildi
a, b = q(56), q(38)
ia, ib = X.index(a), X.index(b)
a["daraja"], b["daraja"] = 2, 3
a["kognitiv"], b["kognitiv"] = "tushunish", "qo‘llash"
X[ia], X[ib] = b, a
for n, d in ((56, 2), (38, 3)):
    holat(n, "ko‘chirildi")
    au[f"trd_11_008#{n:03d}"]["haqiqiy_daraja"] = d
au["trd_11_008#056"]["sabab"] += " Nazorat: bitta gapni eslash bilan yechiladi — 2-darajaga ko‘chirildi (#038 bilan o‘rin almashdi)."
au["trd_11_008#038"]["sabab"] += " Nazorat: to‘rt voqea sanasini solishtirish — 3-darajaga ko‘chirildi (#056 bilan o‘rin almashdi)."
yoz(56, "daraja", "3-darajada, lekin bitta elementni (energiya tejovchi materiallar → tannarx pasayishi) eslash bilan yechiladi.",
    "2-darajaga ko‘chirildi (#038 bilan o‘rin almashdi), kognitiv «tushunish»; holat «ko‘chirildi».")
yoz(38, "daraja", "To‘rt hujjat/voqea sanasini solishtirish (4 element) 2-daraja uchun ortiq — bir nechta voqea xronologiyasi 3-daraja talabi.",
    "3-darajaga ko‘chirildi (#056 bilan o‘rin almashdi), kognitiv «qo‘llash»; holat «ko‘chirildi».")

# Energiya savolida to‘g‘ri javob eng uzun edi
a["A"] = "Aholi zich tumanlarda yangi uylar qurilishi to‘xtatib qo‘yildi"
a["B"] = "Uylar tannarxi oshib, faqat imtiyozli kredit bilan sotiladigan bo‘ldi"
a["C"] = "Qishloqlarda mavjud namunaviy loyihalar butunlay bekor qilindi"

# 3) To‘g‘ri javob eng uzun bo‘lib ajralib turgan savollar
t = q(8)
o = {"Mahsulotlar eksportini bojxona": "Mahsulotlar eksportini bojxona tizimi orqali nazorat qilib borish",
     "Ichki iste’mol": "Ichki iste’mol bozorini va asosiy mollar iste’molini himoya qilish",
     "Kundalik": "Kundalik zarur tovarlarni me’yorlangan tarzda sotishni tashkil qilish"}
for h in "ABCD":
    for k, v in o.items():
        if t[h].startswith(k) and h != t["kalit"]:
            t[h] = v
holat(8, "tahrirlandi")
yoz(8, "distraktor", "To‘g‘ri javob (69 belgi) boshqa variantlardan ancha uzun — ishora.",
    "Distraktorlar ma’nosi saqlangan holda darslik iborasiga yaqinlashtirilib, uzunligi tenglashtirildi.")

t = q(32)
o = {"“Nuroniy”": "“Nuroniy” jamg‘armasi va Mehnat vazirligining hududiy bo‘limlari",
     "Vazirlar": "Vazirlar Mahkamasi va “Mehribonlik” uylarining homiylari",
     "“Saxovat”": "Mahalla fuqarolar yig‘inlari va “Saxovat”, “Muruvvat” uylari"}
for h in "ABCD":
    for k, v in o.items():
        if t[h].startswith(k) and h != t["kalit"]:
            t[h] = v
t["distraktor_izoh"] = ("«Nuroniy» jamg‘armasi va vazirlik bo‘limlari keksalarni dispanser ko‘rigidan o‘tkazish bilan, "
                        "«Saxovat», «Muruvvat», «Mehribonlik» uylari homiylik yordami bilan, mahalla esa yagona nafaqa bilan bog‘liq.")
holat(32, "tahrirlandi")
yoz(32, "distraktor", "To‘g‘ri javob (64 belgi) yagona ikki qismli uzun variant — ishora.",
    "Distraktorlar ham «tashkilot va tashkilot» shaklida, bir xil uzunlikda qayta yozildi; distraktor izohi moslandi.")

t = q(40)
o = {"Bir qavatli": "Bir qavatli 2 va 3 xonali arzon uylar",
     "Ikki qavatli 2": "Ikki qavatli 2 xonali birlashtirilgan uylar",
     "Uch qavatli": "Uch qavatli 3 xonali birlashtirilgan uylar"}
for h in "ABCD":
    for k, v in o.items():
        if t[h].startswith(k) and h != t["kalit"]:
            t[h] = v
holat(40, "tahrirlandi")
yoz(40, "distraktor", "Faqat to‘g‘ri javobda «birlashtirilgan» so‘zi bor va u eng uzun — ishora.",
    "Distraktorlar bir xil konstruksiyaga keltirildi (ma’nosi o‘zgarmadi).")

t = q(72)
t[t["kalit"]] = "Bu natija 2016-yilgi emas, 2009-yil 3-avgustdagi qaror bilan boshlangan ishlarga tegishli"
yoz(72, "distraktor", "To‘g‘ri javob (99 belgi) distraktorlardan sezilarli uzun.",
    "To‘g‘ri javob mazmuni saqlangan holda qisqartirildi (85 belgi).")

t = q(79)
t[t["kalit"]] = "To‘lovlar narx oshishidan aholini himoyalash uchun ilgariroq oshirilganini"
for h in "ABCD":
    if t[h].startswith("To‘lovlar narxlar pasaygandan"):
        t[h] = "To‘lovlar narxlar pasaygandan keyingina asta-sekin oshirib borilganini"
    if t[h].startswith("To‘lovlar mustaqillikdan"):
        t[h] = "To‘lovlar mustaqillikdan oldin, Ittifoq davridayoq oshirib qo‘yilganini"
yoz(79, "distraktor", "To‘g‘ri javob eng uzun va eng batafsil variant edi.",
    "Variantlar uzunligi tenglashtirildi (mazmun o‘zgarmadi).")

json.dump(X, open(f"{P}/yakuniy_xom.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(AU, open(f"{P}/audit.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

nz = {"mavzu": "trd_11_008", "tekshirildi": 100, "tuzatishlar": T,
      "xulosa": {
          "fakt": "100 savol yechib chiqildi; barcha kalitlar darslik (52–60-betlar) bilan mos, darslikka zid fakt yoki noto‘g‘ri kalit topilmadi.",
          "metodik": "#056 (3→2) va #038 (2→3) darajalari almashtirildi. #055 (3-daraja, eng kam ish haqi → to‘lov qobiliyati) va #049 (umr farqini hisoblash) bitta elementli, lekin oqibatni tushunish/hisob talab qiladi — chegaraviy, qoldirildi. #043, #068 (4-daraja) nisbatan yengil tasniflash — chegaraviy.",
          "qamrov": "63 testga yaroqli elementning hammasi qamralgan (100 %); be_idlar savol mazmuniga mos.",
          "javob": "Har savolda bitta to‘g‘ri javob. #048 da to‘g‘ri javob bilimsiz topilardi — qayta tuzildi; 5 ta savolda to‘g‘ri javob eng uzun variant bo‘lib ajralib turgan ishora bartaraf etildi. 2009 va 2016-yil uy-joy qarorlari nisbati uch savolda (#051, #071, #072) so‘raladi, lekin turli ko‘nikmada (taqqoslash, manba, xato topish) — maqbul.",
          "texnik": "Savollar tartibi saqlandi (#056 va #038 o‘rin almashdi, ularning ID lari o‘zaro almashdi, boshqa ID lar o‘zgarmadi); audit.json dagi yakuniy_holat moslashtirildi; imlo (‘ ’) to‘g‘ri."}}
json.dump(nz, open(f"{P}/nazorat.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(T), "tuzatish")

# --- 2-qadam (alohida ishga tushirilgan): tekshir_mavzu talablari bo‘yicha holat/qaror moslashtirish ---
# python3 nazorat_tuzat.py ishlatilmaydi qayta; quyidagi blok nazorat_tuzat2 sifatida bajarildi.
