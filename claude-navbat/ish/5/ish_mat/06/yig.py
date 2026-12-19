import json, collections
P = "/opt/claude-navbat/ish/5/ish_mat/06/"
S = json.load(open(P + "qism_saqlangan.json", encoding="utf-8"))
Y = json.load(open(P + "qism_yangi.json", encoding="utf-8"))
T = S + Y
for d in range(1, 6):
    json.dump([t for t in T if t["daraja"] == d], open(P + f"qism_{d}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"testlar": T}, open(P + "yakuniy_xom.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

xar = json.load(open(P + "xarita.json", encoding="utf-8"))
q = collections.Counter(b for t in T for b in t["be_idlar"])
BANK = {
 "E06-03": ("Atamalar izohi (konsepsiya, sanksiya, strategiya) oldingi mavzu (Harakatlar strategiyasi, konsepsiya) bilan bog‘liq; C — qo‘shimcha bankka",
            "1-daraja: «Strategiya» atamasining darslikdagi ta’rifini tanlash (konsepsiya va sanksiya ta’riflari distraktor)."),
 "E06-43": ("C toifali raqam; darslikning o‘zida 40 aeroport / 25 mamlakat / ellikka yaqin mamlakat raqamlari chalkash (manba_konflikt) — 100 talik limit, qo‘shimcha bankka",
            "1-daraja: «O‘zbekiston havo yo‘llari» samolyotlari nechta aeroportga muntazam qatnay boshlagan? (40 dan ziyod; 11, 25, 75 distraktor)."),
 "E06-67": ("C toifali tafsilot; 100 talik limit — qo‘shimcha bankka",
            "2-daraja: chigitni plyonka ostiga ekish kimning tashabbusi bilan joriy etilgani (Andijonlik paxtakorlar) — Isroil texnologiyasi bilan farqlash."),
 "E06-68": ("C toifali tafsilot; 100 talik limit — qo‘shimcha bankka",
            "1-daraja: O‘zbekiston qaysi ekinlarni yetishtirishda dunyoda yetakchi o‘rinlarda (kanop, tamaki)."),
}
for e in xar["elementlar"]:
    if e["testga_yaroqli"]:
        e["istisno"] = None if q[e["id"]] else BANK[e["id"]][0]
xar["qoshimcha_bank"] = [{"element": k, "tavsiya": v[1]} for k, v in BANK.items()] + [
 {"element": "E06-77", "tavsiya": "Ochiq (yozma) topshiriq sifatida: «Har ikki oiladan biri shaxsiy avtomobilga ega» jumlasini avtomobilsozlik islohotlari bilan izohlash — test emas, esse."}]
xar["manba_konflikt"] = [
 {"masala": "So‘m-kupon muomalaga kiritilgan sana", "darslik": "1993-yil 1-noyabr", "qollanma_yoki_hozirgi": "Qo‘llanma darslikka mos (1993-yil 1-noyabr). Boshqa adabiyotlarda 1993-yil 15-noyabr sanasi ham uchraydi",
  "holat": "rasmiy manba bilan tekshirilmagan; savollarda darslik sanasi ishlatildi"},
 {"masala": "Kichik xususiylashtirishning tugallanishi", "darslik": "«Kichik xususiylashtirish 1994-yildayoq tugallandi» (aniq sana yo‘q)", "qollanma_yoki_hozirgi": "Qo‘llanma xronologiyasida «1994-yil 1-iyul» qatoriga so‘m bilan birga qo‘yilgan",
  "holat": "hal qilindi: savollarda faqat yil (1994) so‘raladi"},
 {"masala": "«O‘zbekiston temir yo‘llari»ning tashkiliy shakli", "darslik": "38-bet: «aksiyadorlik kompaniyasi» (1994); 39-bet: «davlat-aksiyadorlik kompaniyasi»", "qollanma_yoki_hozirgi": "Darslik ichidagi nomuvofiqlik",
  "holat": "hal qilindi: savollarda ««O‘zbekiston temir yo‘llari» kompaniyasi» deb umumiy nom ishlatildi"},
 {"masala": "«O‘zbekiston havo yo‘llari» qamrovi", "darslik": "39-bet: 40 dan ziyod aeroport; 41-bet: 25 dan ortiq mamlakat; 42-bet: ellikka yaqin mamlakat bilan bevosita bog‘langan", "qollanma_yoki_hozirgi": "Darslik ichida raqamlar bir-biriga mos emas (turli yillarga oid bo‘lishi mumkin)",
  "holat": "hal qilindi: «25 mamlakat» va «ellikka yaqin mamlakat» savollarda solishtirilmaydi; «40 aeroport» qo‘shimcha bankka"},
 {"masala": "2003–2009-yillardagi 21 ta meliorativ loyiha qiymati", "darslik": "801,5 ming AQSh dollari", "qollanma_yoki_hozirgi": "Qo‘llanma darslik raqamini takrorlaydi; 21 ta loyiha uchun bu summa juda kichik — ehtimol «million» bo‘lishi kerak",
  "holat": "rasmiy manba bilan tekshirilmagan; summa savollarda ishlatilmadi (asl #085 almashtirildi)"},
 {"masala": "Sergeli metro liniyasi", "darslik": "2016-yildan quriladi, 7,1 km, 2020-yilgacha topshirish ko‘zda tutilgan, estakada usulida", "qollanma_yoki_hozirgi": "Darslik yozilgandan keyin liniya foydalanishga topshirilgan (2020); uning qurilish usuli haqidagi hozirgi ma’lumot alohida tekshirilishi kerak",
  "holat": "rasmiy manba bilan tekshirilmagan; savolda «darslik yozilgan davrda (2018-yil) qurilayotgan» deb vaqt aniqlashtirildi"},
 {"masala": "Dengizga chiqish imkoni cheklangan davlatlar soni", "darslik": "34 ta davlat", "qollanma_yoki_hozirgi": "Qo‘llanma darslikka mos; xalqaro hisoblarda ichki kontinental davlatlar soni boshqacha (40 dan ortiq) beriladi",
  "holat": "rasmiy manba bilan tekshirilmagan; savolda darslik raqami so‘raladi"},
 {"masala": "Tezyurar «Afrosiyob» yo‘nalishlari", "darslik": "2015 — Qarshi, 2016 — Toshkent–Buxoro, 2018 — Toshkent–Xiva", "qollanma_yoki_hozirgi": "Qo‘llanma darslikka mos; Xiva yo‘nalishi ishga tushgan yil boshqa manbalarda keyinroq ko‘rsatilishi mumkin",
  "holat": "rasmiy manba bilan tekshirilmagan; savollarda darslik ma’lumoti ishlatildi"},
 {"masala": "Mavzu betlari va qo‘llanma atamalari", "darslik": "Mavzu 35–45-betlar; «Magistral», «Aeronavigatsiya» atamalari darslik matnida (txt) yo‘q", "qollanma_yoki_hozirgi": "Qo‘llanmada 35–46-bet va bu ikki atama izohi berilgan (ehtimol darslik hoshiyasidan)",
  "holat": "hal qilindi: atamalar bo‘yicha savol tuzilmadi"},
 {"masala": "Davlat tashkilotlarining keyingi o‘zgarishlari", "darslik": "Davlat mulkini boshqarish qo‘mitasi, «O‘zavtosanoat», transport uyushmasi 2018-yilgacha bo‘lgan nomlari bilan", "qollanma_yoki_hozirgi": "2018-yildan keyin bir qator idoralar qayta tashkil etilgan/nomlangan",
  "holat": "rasmiy manba bilan tekshirilmagan; savollarda tashkil etilgan yili va o‘sha davrdagi nomi so‘raladi"},
]
yar = [e for e in xar["elementlar"] if e["testga_yaroqli"]]
qam = [e for e in yar if q[e["id"]]]
asl_qam = set()
for a in json.load(open(P + "audit.json", encoding="utf-8")):
    asl_qam |= set(a["be_idlar"])
xar["mavzu_xulosa"] = {
 "dastlabki_muammolar": f"Asl 100 savol {len(asl_qam & {e['id'] for e in yar})} ta elementni qamragan ({100*len(asl_qam & {e['id'] for e in yar})/len(yar):.0f}%): «O‘zbek modeli» g‘oyasi, strategik maqsad, Konstitutsiyadagi huquqiy negiz, xususiylashtirishning bozor jamiyatidagi o‘rni, so‘m-kupon tajribasi va agrar islohotlarning ko‘p ukladli natijasi umuman so‘ralmagan. 32 ta savol takroriy yoki sifatsiz edi (xususiylashtirish usuli, so‘m-kupon, DAEWOO, meliorativ raqamlar 2–4 martadan), 5-darajadagi savollarning deyarli barchasi faqat eslash bilan yechilardi, bitta arifmetik «masala» bor edi; manba_bet aksariyat savollarda 1–2 bet siljigan.",
 "hal_etilmagan": "Rasmiy manba bilan tekshirilmagan farqlar: so‘m-kupon sanasi (1-noyabr / 15-noyabr), 801,5 ming dollar raqami, 34 davlat, Sergeli liniyasi va Afrosiyob–Xiva sanasi (manba_konflikt). Testga yaroqli 4 ta C element (atamalar, 40 aeroport, plyonka, kanop/tamaki) qo‘shimcha bankda."}
json.dump(xar, open(P + "xarita.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
c = collections.Counter(e["muhimlik"] for e in yar)
cq = collections.Counter(e["muhimlik"] for e in qam)
print("yaroqli", len(yar), dict(c), "qamralgan", len(qam), dict(cq))
print("qamralmagan:", [e["id"] for e in yar if not q[e["id"]]])
print(len(T), collections.Counter(t["daraja"] for t in T))
