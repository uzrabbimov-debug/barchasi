"""Mustaqil sifat nazorati (9-bosqich) tuzatishlari — mavzu 06."""
import json, re
from pathlib import Path

P = Path(__file__).parent
YX = P / "yakuniy_xom.json"
AU = P / "audit.json"
XA = P / "xarita.json"

yx = json.loads(YX.read_text())
T = yx["testlar"]
au = json.loads(AU.read_text())
A = {r["asl_id"]: r for r in au}
xa = json.loads(XA.read_text())

def q(asl):
    return next(t for t in T if t["asl_id"] == asl)

tuz = []

# 1) Takror: #017 (50% ulush, 1-daraja) #074 bilan takrorlanadi -> qamralmagan E06-67 bo‘yicha yangi savol
t = q("trd_11_006#017")
old_id = "06-01-017"
t.update({
    "tur": "Fakt", "ms_turi": None,
    "savol": "Paxtachilikda chigitni plyonka ostiga ekish texnologiyasi kimlarning tashabbusi bilan joriy etildi?",
    "A": "Andijonlik paxtakorlarning",
    "B": "Isroillik sug‘orish mutaxassislarining",
    "C": "Toshkentlik bog‘bon fermerlarning",
    "D": "Ukrainalik va polshalik agronomlarning",
    "kalit": "A",
    "izoh": "Chigitni plyonka ostiga ekish texnologiyasi andijonlik paxtakorlar tashabbusi bilan joriy etilgan. Isroil texnologiyasi esa tomchilatib sug‘orish usuliga asos bo‘lgan.",
    "distraktor_izoh": "Isroil texnologiyalari tomchilatib sug‘orishga oid; Ukraina va Polshadan meva ko‘chatlari keltirilgan, ular asosan Toshkent va Samarqand viloyatlaridagi fermer xo‘jaliklariga ekilgan.",
    "bilim_elementi": "E06-67 — Andijonlik paxtakorlar tashabbusi bilan chigitni plyonka ostiga ekish texnologiyasi joriy etildi",
    "be_idlar": ["E06-67"], "kognitiv": "eslash", "manba_bet": "44",
    "audit_holati": "almashtirildi",
})
r = A["trd_11_006#017"]
r.update({"buzilgan_mezonlar": [12], "muammo": "Ulushning teng (50%) ekani #074 savolida ham eslash usulida so‘raladi — takror",
          "takror_bilan": ["trd_11_006#074"], "qaror": "ALMASHTIRISH",
          "sabab": "Mustaqil nazorat: takror olib tashlandi; o‘rniga qamralmagan E06-67 (plyonka ostiga ekish) bo‘yicha 1-darajali savol yozildi.",
          "manba": "44-bet", "yakuniy_holat": "almashtirildi"})
for e in xa["elementlar"]:
    if e["id"] == "E06-67":
        e["istisno"] = None
xa["qoshimcha_bank"] = [b for b in xa["qoshimcha_bank"] if b["element"] != "E06-67"]
xs = xa["mavzu_xulosa"]
xs["hal_etilmagan"] = xs["hal_etilmagan"].replace("Testga yaroqli 4 ta C element (atamalar, 40 aeroport, plyonka, kanop/tamaki)",
                                                  "Testga yaroqli 3 ta C element (atamalar, 40 aeroport, kanop/tamaki)")
tuz.append({"id": old_id, "asl_id": "trd_11_006#017", "turi": "takror",
            "muammo": "«O‘zDAEWOO avto»dagi teng (50%) ulush 1-darajada (#017) va 2-darajada (#074) bir xil eslash usulida so‘ralgan.",
            "tuzatish": "#017 almashtirildi: qamralmagan E06-67 (andijonlik paxtakorlar tashabbusi — plyonka ostiga ekish) bo‘yicha 1-darajali savol; audit va xarita yangilandi."})

# 2) Distraktor: #038 — variantlar bir jinsli emas (EIZ / shahar / viloyat aralash)
t = q("trd_11_006#038")
t.update({
    "savol": "«Uzbekistan Pejo Sitroen Automotive» korxonasi 2017-yilgi qarorga ko‘ra qaysi viloyatdagi erkin iqtisodiy zonada tashkil etildi?",
    "A": "Andijon viloyatidagi", "B": "Samarqand viloyatidagi", "C": "Toshkent viloyatidagi", "D": "Jizzax viloyatidagi",
    "kalit": "D",
    "izoh": "Prezidentning 2017-yildagi qaroriga ko‘ra korxona «Jizzax» erkin iqtisodiy zonasida «Pejo Sitroen» guruhi bilan hamkorlikda tashkil etilgan.",
    "distraktor_izoh": "Andijon viloyatining Asaka shahrida «O‘zDAEWOO avto», Samarqandda «SamAuto» joylashgan; Toshkent viloyati bu loyiha bilan bog‘lanmaydi.",
    "audit_holati": "tahrirlandi",
})
r = A["trd_11_006#038"]
r.update({"buzilgan_mezonlar": [5], "muammo": "Variantlar bir jinsli emas: faqat to‘g‘ri javob «erkin iqtisodiy zona» shaklida, qolganlari shahar/viloyat — ishora",
          "qaror": "TAHRIRLASH", "sabab": "Mustaqil nazorat: variantlar bir xil shaklga (viloyat) keltirildi.", "yakuniy_holat": "tahrirlandi"})
tuz.append({"id": "06-02-035", "asl_id": "trd_11_006#038", "turi": "distraktor",
            "muammo": "Savol «qaysi erkin iqtisodiy zonada» deb so‘raydi, lekin faqat to‘g‘ri javob EIZ nomi, qolganlari shahar/viloyat — javobga ishora.",
            "tuzatish": "Savol «qaysi viloyatdagi erkin iqtisodiy zonada» shakliga keltirildi, to‘rt variant ham viloyat nomi."})

# 3) Izoh: #050 — darslikda yo‘q «tunnelsiz» da’vosi
t = q("trd_11_006#050")
t["distraktor_izoh"] = ("Qamchiq tunneli Qo‘ng‘irot–Beynov yo‘li yoki G‘uzor–Boysun–Qumqo‘rg‘on yo‘nalishi bilan bog‘lab tilga olinmaydi; "
                        "avtomobil va temir yo‘l tunnellarini almashtirish — tipik xato.")
tuz.append({"id": "06-03-044", "asl_id": "trd_11_006#050", "turi": "izoh",
            "muammo": "distraktor_izoh da Qo‘ng‘irot–Beynov «tunnelsiz yo‘l» deyilgan — darslikda bunday ma’lumot yo‘q.",
            "tuzatish": "Izoh darslik doirasida qayta yozildi: Qamchiq tunneli bu yo‘llar bilan bog‘lab tilga olinmaydi."})

# 4) Izoh: #004 — «1991-yilda hali valyuta tayyorlanmagan» asossiz
t = q("trd_11_006#004")
t["distraktor_izoh"] = ("1993-yil — so‘m-kuponning muomalaga kiritilgan, 1994-yil — so‘mning chiqarilgan yili; "
                        "1991-yil darslikda xususiylashtirish qonuni bilan bog‘liq, so‘m-kupon nusxalari bilan emas.")
tuz.append({"id": "06-01-004", "asl_id": "trd_11_006#004", "turi": "izoh",
            "muammo": "distraktor_izoh da darslikda yo‘q da’vo («1991-yilda hali valyuta tayyorlanmagan»).",
            "tuzatish": "1991-yil darslikdagi voqea (xususiylashtirish qonuni) bilan izohlandi."})

# 5) Til: «valuta» -> «valyuta», «so‘m–kupon» -> «so‘m-kupon» (iqtiboslardan tashqari)
QUOTE_SAVOL = {"trd_11_006#061", "trd_11_006#029"}  # manba parchalari — iqtibos o‘zgartirilmaydi
nt = 0
for t in T:
    for f in ["savol", "A", "B", "C", "D", "izoh", "distraktor_izoh"]:
        if f == "savol" and t["asl_id"] in QUOTE_SAVOL:
            continue
        s = t[f]
        if f == "izoh" and t["asl_id"] == "trd_11_006#029":
            continue  # «Haqiqiy milliy valuta» — iqtibos
        s2 = re.sub(r"valut(?=a)", "valyut", s)
        s2 = s2.replace("So‘m–kupon", "So‘m-kupon").replace("so‘m–kupon", "so‘m-kupon")
        if s2 != s:
            t[f] = s2; nt += 1
tuz.append({"id": "06-01-006, 06-02-023, 06-02-024, 06-02-027, 06-02-028, 06-03-042, 06-03-051, 06-04-061",
            "asl_id": "trd_11_006#006, #023, #024, #027, #028, #046, #062, #063", "turi": "til",
            "muammo": "Imlo bir xil emas: «valuta» va «valyuta», «so‘m–kupon» va «so‘m-kupon» aralash ishlatilgan.",
            "tuzatish": f"Iqtiboslardan tashqari {nt} ta maydonda «valyuta», «so‘m-kupon» shakliga keltirildi (mazmun o‘zgarmagan)."})

YX.write_text(json.dumps(yx, ensure_ascii=False, indent=1))
AU.write_text(json.dumps(au, ensure_ascii=False, indent=1))
XA.write_text(json.dumps(xa, ensure_ascii=False, indent=1))

naz = {"mavzu": "trd_11_006", "tekshirildi": 100, "tuzatishlar": tuz,
       "xulosa": {
           "fakt": "100 savol darslik (34–45-betlar) bilan solishtirildi; kalit yoki faktda xato topilmadi. Ikki distraktor izohida darslikda yo‘q da’vo bor edi — tuzatildi.",
           "metodik": "Darajalar 5×20; 5-darajadagi savollar (manba 5, ko‘p faktli 5, sabab-oqibat 4, xronologik 3, ziddiyat 3) eslash bilan yechilmaydi. 4 ta 3–4-darajali savolda be_idlar bittadan (banknotlar, «O‘zavtosanoat» korxonalari, meliorativ raqamlar, Nexia rusumlari) — bir element ichidagi bir nechta faktni taqqoslaydi, qabul qilindi.",
           "qamrov": "Barcha A/B elementlar qamralgan; #017 almashtirilishi bilan C toifali E06-67 ham qamraldi. Qamralmaganlar (E06-03, E06-43, E06-68) istisno bilan qo‘shimcha bankda.",
           "javob": "Har savolda bitta to‘g‘ri javob; bitta savolda (#038) to‘g‘ri variant shakli bilan ajralib turardi — bir jinsli qilindi. Izohlarda variant harflari yo‘q.",
           "texnik": "1 ta takror (#017/#074) almashtirish bilan bartaraf etildi; imlo birxillashtirildi; audit.json va xarita.json moslashtirildi; savollar tartibi saqlandi."}}
(P / "nazorat.json").write_text(json.dumps(naz, ensure_ascii=False, indent=1))
print("tuzatishlar:", len(tuz), "til maydonlari:", nt)
