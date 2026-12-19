import json
D = "/opt/claude-navbat/ish/5/ish_mat/20"
asl = {t["asl_id"][-3:]: t for t in json.load(open(f"{D}/asl.json", encoding="utf-8"))["testlar"]}
Y = {t["asl_id"][-3:]: t for t in json.load(open(f"{D}/yakuniy_xom.json", encoding="utf-8"))}
X = json.load(open(f"{D}/xarita.json", encoding="utf-8"))
EN = {e["id"]: e["nom"] for e in X["elementlar"]}
KOG = {1: "eslash", 2: "tushunish", 3: "qo‘llash", 4: "tahlil", 5: "baholash"}
BETF = {"E20-%02d" % i: ("120" if i <= 11 else "121" if i <= 26 else "122" if i <= 38 else "123") for i in range(1, 53)}
# almashtirilgan asl savollarning elementlari
ABE = {"009": "09", "022": "03", "024": "05", "026": "07", "027": "09", "028": "12 13", "032": "26", "033": "26",
       "034": "09 25", "041": "03 04", "043": "03", "044": "09", "048": "09 25", "049": "26 09", "051": "21",
       "053": "28 32", "059": "42 43 44", "061": "11 02 03 04 05", "062": "48 09 25", "063": "26", "064": "33",
       "065": "35", "069": "27 28 29 35", "070": "28 32", "072": "43", "075": "40 38", "079": "07", "080": "48 09 25",
       "085": "29 36", "092": "02 21", "096": "48 09 25", "097": "48 09 25", "099": "29 34", "100": "36"}
M = "Arifmetik «Masala»: tarixiy fikrlash emas, hisob amali tekshiriladi"
# n: (haqiqiy_daraja, kognitiv, mezonlar, muammo, fakt_xato, takror, qaror, sabab)
A = {
 "002": (1, None, [3], "Savol matni («iqtisodiy hamkorlikni chuqurlashtirish») 023-savolning javobini ochib qo‘yadi", False, ["023"], "TAHRIRLASH", "Savol matnidan hujjat mazmuni olib tashlandi, faqat muddat so‘raladi."),
 "005": (1, None, [5], "To‘g‘ri javob boshqa variantlardan ancha uzun edi", False, ["024"], "TAHRIRLASH", "Hujjat nomlari uzunligi tenglashtirildi (1992-yilgi shartnomaning to‘liq nomi berildi)."),
 "006": (1, None, [5], "B. Yeltsin distraktori mavzu doirasidan tashqarida", False, [], "TAHRIRLASH", "Distraktor mavzudagi shaxs (D. Tramp) bilan almashtirildi."),
 "009": (1, None, [7], "008 bilan bir tashrif natijasini (55 ta / 16 mlrd) bir xil usulda so‘raydi", False, ["008", "044"], "ALMASHTIRISH", "Takror; o‘rniga Rossiya tashrifi sanasi (E20-08) bo‘yicha savol yozildi."),
 "021": (1, None, [5, 10], "Savol matni javobni ochib qo‘yadi («ittifoqchilik darajasiga ko‘targan»); 004 bilan bir faktni so‘raydi", False, ["004"], "TAHRIRLASH", "Savol 2004→2005 bog‘lanishi orqali qayta tuzildi, distraktorlar Rossiya hujjatlaridan olindi."),
 "022": (1, None, [7], "003 ni teskari shaklda takrorlaydi", False, ["003"], "ALMASHTIRISH", "Takror; o‘rniga Xitoy tashrifi natijalari (3-daraja) yozildi."),
 "023": (2, None, [5], "To‘g‘ri javob boshqa variantlardan uzun", False, ["002"], "TAHRIRLASH", "Distraktorlar uzunligi va shakli tenglashtirildi."),
 "024": (1, None, [7, 8], "005 bilan bir hujjatni (2012-yil deklaratsiyasi) so‘raydi, faqat turi o‘zgargan", False, ["005"], "ALMASHTIRISH", "Takror; o‘rniga 1992-yil voqealari bo‘yicha xronologik savol yozildi."),
 "026": (2, "qo‘llash", [9, 10], M + " (160 + 40)", False, ["079"], "ALMASHTIRISH", "Arifmetik savol; o‘rniga Klinton uchrashuvi mavzulari (E20-30) bo‘yicha savol."),
 "027": (2, "qo‘llash", [9, 10], M + " (16 000 : 55)", False, [], "ALMASHTIRISH", "Arifmetik savol; o‘rniga Klinton va Tramp bahosini taqqoslash savoli."),
 "028": (1, None, [7], "010 va 011 ni birlashtirib takrorlaydi", False, ["010", "011"], "ALMASHTIRISH", "Takror; o‘rniga strategik sheriklik yillarini taqqoslash savoli."),
 "030": (2, None, [5], "To‘g‘ri javob ancha uzun", False, [], "TAHRIRLASH", "To‘g‘ri variant qisqartirildi, mazmuni saqlandi."),
 "031": (2, None, [5], "To‘g‘ri javob ancha uzun", False, [], "TAHRIRLASH", "To‘g‘ri variant qisqartirildi, mazmuni saqlandi."),
 "032": (2, "qo‘llash", [7, 9], M + " (60 − 23)", False, ["033", "049", "063"], "ALMASHTIRISH", "Arifmetik va takroriy; o‘rniga 19-sentabr voqealari savoli."),
 "033": (2, "qo‘llash", [7, 9], M + "; 032 ning aynan takrori", False, ["032"], "ALMASHTIRISH", "O‘rniga Rossiya bilan 2005–2017-yillar xronologiyasi savoli."),
 "034": (2, "qo‘llash", [9], M + " (105 − 55)", False, ["062"], "ALMASHTIRISH", "O‘rniga Karimov va Mirziyoyev davri voqealarini ajratish savoli."),
 "037": (2, None, [5], "Distraktorlar (harbiy bazalar, XVJga a’zolik) mavzuga aloqasiz", False, [], "TAHRIRLASH", "Distraktorlar mavzudagi voqealar bilan almashtirildi."),
 "039": (2, None, [5], "Distraktor «Moskvada» juda qisqa va bema’ni; to‘g‘ri javob eng uzun", False, ["100"], "TAHRIRLASH", "Distraktorlar uzunligi tenglashtirildi."),
 "040": (2, None, [2], "Registon maketi o‘rnatilgan kun darslikda 19-sentabr deb aniq ko‘rsatilmagan (72-sessiya doirasida deyilgan)", False, ["075"], "TAHRIRLASH", "Sana «2017-yil sentabr» deb aniqlashtirildi, izoh darslik matniga moslandi."),
 "041": (1, None, [6, 7], "Ikki yilni eslash bilan yechiladi; 003, 004 va 042 ni takrorlaydi", False, ["003", "004", "042"], "ALMASHTIRISH", "O‘rniga Xitoy bilan huquqiy baza hujjatlarining ahamiyati (E20-23) bo‘yicha 2-daraja savol."),
 "043": (1, None, [6, 7], "003 ning takrori; 3-darajaga mos emas", False, ["003"], "ALMASHTIRISH", "O‘rniga 2016 va 2017-yil Xitoy hujjatlari turini taqqoslash savoli."),
 "044": (1, None, [6, 7], "008 va 009 ni birlashtiradi; faqat eslash", False, ["008", "009"], "ALMASHTIRISH", "O‘rniga Xitoy ulushini talqin qilish savoli."),
 "045": (3, None, [5], "To‘g‘ri javob boshqa variantlardan uzun", False, [], "TAHRIRLASH", "Variantlar uzunligi tenglashtirildi."),
 "048": (3, "qo‘llash", [9, 10], M + " (o‘rtacha qiymatlar farqi)", False, ["027"], "ALMASHTIRISH", "O‘rniga sentabr safari dasturi bo‘yicha savol."),
 "049": (2, "qo‘llash", [7, 9], M + " (60 − 23 − 16)", False, ["063", "032"], "ALMASHTIRISH", "O‘rniga 2017-yilgi safarlar jadvali tahlili (4-daraja)."),
 "050": (2, None, [6], "Bitta elementni tushunish — 3-daraja talabiga yetmaydi", False, [], "DARAJANI O‘ZGARTIRISH", "2-darajaga ko‘chirildi."),
 "051": (1, None, [6, 7], "014 ning takrori", False, ["014"], "ALMASHTIRISH", "O‘rniga Nyu-Yorkdagi shaxslarni tasniflash savoli (4-daraja)."),
 "053": (2, None, [7], "035 va 036 ni birlashtirib takrorlaydi", False, ["035", "036"], "ALMASHTIRISH", "O‘rniga muddatli hujjatlarni taqqoslash savoli (4-daraja)."),
 "054": (2, None, [6, 5], "Bitta sabab-oqibat bog‘lanishi; to‘g‘ri javob eng uzun", False, ["064"], "DARAJANI O‘ZGARTIRISH", "2-darajaga ko‘chirildi, variantlar tenglashtirildi."),
 "055": (3, None, [5], "To‘g‘ri javob ancha uzun", False, ["099"], "TAHRIRLASH", "Variantlar tenglashtirildi."),
 "056": (2, None, [6], "Bitta sabab-oqibat bog‘lanishi", False, ["065"], "DARAJANI O‘ZGARTIRISH", "2-darajaga ko‘chirildi."),
 "058": (2, None, [4, 6], "«BMTning qaysi rahbari» deyilgan — Oliy komissar ham BMT rahbari, ikkinchi to‘g‘ri javob ehtimoli; bitta shaxsni eslash", False, [], "DARAJANI O‘ZGARTIRISH", "Savol «BMT Bosh kotibi sifatida» deb aniqlashtirildi va 2-darajaga ko‘chirildi."),
 "059": (2, None, [6, 7], "098 bilan bir xil faktlarni tekshiradi; 3-darajaga yetmaydi", False, ["098"], "ALMASHTIRISH", "O‘rniga Rossiya va Xitoy tashriflarining umumiy belgisi savoli (4-daraja)."),
 "060": (2, None, [6], "Bitta baho mazmunini eslash", False, ["072"], "DARAJANI O‘ZGARTIRISH", "2-darajaga ko‘chirildi, distraktorlar tenglashtirildi."),
 "061": (3, None, [7], "042 dagi xronologik ketma-ketlikni takrorlaydi", False, ["042"], "ALMASHTIRISH", "O‘rniga juftliklar xronologiyasi savoli."),
 "062": (3, "qo‘llash", [9, 10], M + " (105 − 55, 23 − 16)", False, ["034"], "ALMASHTIRISH", "O‘rniga Klinton bayonoti parchasi tahlili (MS+, manba)."),
 "063": (3, "qo‘llash", [7, 9], M + "; 049 ning takrori", False, ["049"], "ALMASHTIRISH", "O‘rniga Lagard bahosi parchasi tahlili (MS+, manba)."),
 "064": (2, None, [6, 7], "054 ning aynan takrori", False, ["054"], "ALMASHTIRISH", "O‘rniga Rossiya bilan 2017-yil hujjatlari parchasi tahlili (MS+, manba)."),
 "065": (2, None, [6, 7], "056 ning aynan takrori", False, ["056"], "ALMASHTIRISH", "O‘rniga Xitoy 2012-yil parchasi tahlili (MS+, manba)."),
 "069": (3, None, [7], "052 dagi to‘rt voqeani aynan takrorlaydi", False, ["052"], "ALMASHTIRISH", "O‘rniga «strategik hamkor» xulosasini solishtirish (MS+, manba)."),
 "070": (2, "qo‘llash", [9, 10], M + " (1996 − 1992)", False, ["053"], "ALMASHTIRISH", "O‘rniga 2017-yilgi safarlar bo‘yicha ko‘p faktli savol."),
 "072": (2, None, [6, 7], "060 ni teskari shaklda takrorlaydi", False, ["060"], "ALMASHTIRISH", "O‘rniga Xitoy belgilari bo‘yicha ko‘p faktli savol."),
 "075": (1, None, [6, 7], "040 ning takrori; faqat eslash", False, ["040"], "ALMASHTIRISH", "O‘rniga Rossiya hujjatlarini ajratish savoli (MS+, kop_faktli)."),
 "079": (2, "qo‘llash", [9, 10], M + " (160 + 40)", False, ["026"], "ALMASHTIRISH", "O‘rniga 2004-yilgi shartnomaning «yangi bosqich» sababi savoli."),
 "080": (2, "qo‘llash", [9, 10], M + " (55 + 105, 16 + 23)", False, ["062"], "ALMASHTIRISH", "O‘rniga 1996-yilgi tashrif bahosini asoslash savoli."),
 "081": (4, None, [6], "Bir nechta faktni eslash bilan yechiladi — MS+ talabiga yetmaydi", False, [], "DARAJANI O‘ZGARTIRISH", "4-darajaga ko‘chirildi."),
 "082": (4, None, [6], "Bir nechta faktni eslash bilan yechiladi", False, [], "DARAJANI O‘ZGARTIRISH", "4-darajaga ko‘chirildi."),
 "083": (4, None, [6], "Bir nechta faktni eslash bilan yechiladi", False, [], "DARAJANI O‘ZGARTIRISH", "4-darajaga ko‘chirildi."),
 "084": (5, None, [3, 11], "Savol shakli («Juftlarni to‘g‘ri moslang: Rossiya – ?…») noaniq; izoh qisqa", False, [], "TAHRIRLASH", "Savol matni aniqlashtirildi, izoh mulohaza zanjiri bilan boyitildi."),
 "085": (2, "qo‘llash", [9, 10], M + " (2017 − 1996)", False, [], "ALMASHTIRISH", "O‘rniga Xitoy tashrifi «yangi bosqich» bahosining dalili savoli."),
 "087": (4, None, [3, 6], "Stemdagi «A) Moskva…» belgilari variant harflari bilan chalkashadi; aslida ko‘p faktli eslash", False, [], "DARAJANI O‘ZGARTIRISH", "Belgilar 1)–4), a)–d) shakliga o‘tkazildi, 4-darajaga ko‘chirildi."),
 "088": (4, None, [6], "Bir nechta faktni eslash", False, [], "DARAJANI O‘ZGARTIRISH", "4-darajaga ko‘chirildi."),
 "089": (3, None, [6], "Bitta uchrashuv mazmunini boshqa yillar voqealaridan ajratish — 3-daraja", False, [], "DARAJANI O‘ZGARTIRISH", "3-darajaga ko‘chirildi."),
 "090": (2, None, [6], "Bitta elementni (sohalar ro‘yxati) eslash", False, [], "DARAJANI O‘ZGARTIRISH", "2-darajaga ko‘chirildi, izoh to‘ldirildi."),
 "091": (4, None, [6], "Hujjatlar yillarini eslash", False, [], "DARAJANI O‘ZGARTIRISH", "4-darajaga ko‘chirildi."),
 "092": (3, "qo‘llash", [9, 10], M + " (yillar sonini hisoblash)", False, [], "ALMASHTIRISH", "O‘rniga 2012-yilgi Rossiya va Xitoy hujjatlari nomidagi farq sababi savoli."),
 "094": (5, None, [5], "«Saudiya Arabistoni» distraktori bema’ni", False, [], "TAHRIRLASH", "Variantlar davlat + hujjatlar yillari ko‘rinishida qayta tuzildi."),
 "095": (2, None, [6], "Bitta elementni eslash", False, [], "DARAJANI O‘ZGARTIRISH", "2-darajaga ko‘chirildi."),
 "096": (3, "qo‘llash", [1, 4, 9, 11], "Kalit noto‘g‘ri: 105 : 55 ≈ 1,9 — «ikki baravardan ko‘p» emas; izoh buzilgan; arifmetik", True, ["097"], "MANBA BILAN TEKSHIRISH", "Darslik bo‘yicha tekshirildi: Xitoy bilan 105 ta, Rossiya bilan 55 ta hujjat — kalitdagi xulosa xato. Savol almashtirildi (Xitoy huquqiy bazasi rivoji, MS+ xronologik)."),
 "097": (3, "qo‘llash", [7, 9], M + " (o‘rtacha qiymat); 096 ning takrori", False, ["096"], "ALMASHTIRISH", "O‘rniga Xitoy haqidagi fikrdagi xatolarni topish (MS+, ziddiyat)."),
 "098": (3, None, [3, 6], "Stemdagi «A) …» belgilari variant harflari bilan chalkashadi; moslashtirish — 3-daraja", False, ["059"], "DARAJANI O‘ZGARTIRISH", "Belgilar 1)–4), a)–d) shakliga o‘tkazildi, 3-darajaga ko‘chirildi."),
 "099": (2, None, [6, 7], "055 ning takrori; faqat eslash", False, ["055"], "ALMASHTIRISH", "O‘rniga AQSh haqidagi matndagi xatoni topish (MS+, ziddiyat)."),
 "100": (1, None, [6, 7], "039 ning takrori; faqat eslash", False, ["039"], "ALMASHTIRISH", "O‘rniga 2017-yilgi safarlar haqidagi matnni tuzatish (MS+, ziddiyat)."),
}
TAK = {"003": ["022", "043"], "010": ["028"], "011": ["028"], "035": ["053"], "036": ["053"], "040": ["075"],
       "052": ["069"], "008": ["009"], "042": ["061"]}
out = []
for n, t in sorted(asl.items()):
    y = Y[n]
    if n in A:
        hd, kg, mz, mu, fx, tk, qr, sb = A[n]
    else:
        hd, kg, mz, mu, fx, tk, qr, sb = t["daraja"], None, [], "—", False, TAK.get(n, []), "SAQLASH", \
            "Fakt darslikka mos, bitta aniq javob, distraktorlar bir jinsli; faqat manba_bet aniqlashtirildi va distraktor izohi qo‘shildi."
    if y["audit_holati"] == "almashtirildi":
        b = ["E20-" + x for x in ABE[n].split()]
    else:
        b = y["be_idlar"]
    bet = y["manba_bet"] if y["audit_holati"] != "almashtirildi" else BETF[b[0]]
    out.append({"asl_id": t["asl_id"], "eski_daraja": t["daraja"], "haqiqiy_daraja": hd,
                "bilim_elementi": f"{b[0]} — {EN[b[0]]}", "be_idlar": b, "kognitiv_haqiqiy": kg or KOG[hd],
                "buzilgan_mezonlar": mz, "muammo": mu, "fakt_xato": fx, "takror_bilan": ["trd_11_020#" + x for x in tk],
                "qaror": qr, "sabab": sb, "manba": f"{bet}-bet", "yakuniy_holat": y["audit_holati"]})
    # izchillik
    exp = {"SAQLASH": "saqlandi", "TAHRIRLASH": "tahrirlandi", "DARAJANI O‘ZGARTIRISH": "ko‘chirildi", "ALMASHTIRISH": "almashtirildi"}
    if qr in exp and exp[qr] != y["audit_holati"]:
        print("MOS EMAS", n, qr, y["audit_holati"])
json.dump(out, open(f"{D}/audit.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
import collections
print(len(out), collections.Counter(a["qaror"] for a in out), sum(a["fakt_xato"] for a in out))
