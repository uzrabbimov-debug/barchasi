#!/usr/bin/env python3
import json
P = "/opt/claude-navbat/ish/5/ish_mat/02/"
asl = {t["asl_id"].split("#")[1]: t for t in json.load(open(P + "asl.json", encoding="utf-8"))["testlar"]}
xar = json.load(open(P + "xarita.json", encoding="utf-8"))
EL = {e["id"]: e for e in xar["elementlar"]}
yak = {t["asl_id"]: t for t in json.load(open(P + "yakuniy_xom.json", encoding="utf-8"))["testlar"]}
KOG = {1: "eslash", 2: "tushunish", 3: "qo‘llash", 4: "tahlil", 5: "tahlil"}

S = "SAQLASH"; T = "TAHRIRLASH"; D = "DARAJANI O‘ZGARTIRISH"; A = "ALMASHTIRISH"
R = {}
def r(num, hd, be, qaror, mez=(), muammo="—", takror=(), sabab="", fakt=False, kog=None):
    R[num] = dict(hd=hd, be=[f"E02-{x:02d}" for x in be], qaror=qaror, mez=list(mez), muammo=muammo,
                  takror=[f"trd_11_002#{x}" for x in takror], sabab=sabab, fakt=fakt, kog=kog)

SQ = "Fakt darslikka mos, bitta aniq javob, distraktorlar mavzu ichidan va bir jinsli; daraja kognitiv talabga mos."
for num, e in [("001", 1), ("002", 8), ("003", 9), ("004", 12), ("005", 16), ("006", 18), ("007", 22), ("008", 25),
               ("009", 26), ("010", 27), ("011", 30), ("012", 31), ("013", 33), ("014", 34), ("015", 46), ("016", 47)]:
    r(num, 1, [e], S, sabab=SQ)
r("017", 1, [12], T, [5, 9], "Savoldagi «farmon» so‘zi javobni (Prezident) oshkor qiladi.", sabab="«Farmon» o‘rniga «muhim hujjat» deyildi; mazmun va variantlar saqlandi.")
r("018", 1, [10], S, takror=["087"], sabab=SQ + " 087-savol shu faktni 5-darajada takrorlagani uchun o‘sha almashtirildi.")
r("019", 1, [50], A, [8, 9, 12], "Mavzu doirasidan tashqari fakt (Turkiya); «Mulohaza qiling!» topshirig‘idagi ikkinchi darajali gap.",
  sabab="Testga yaroqsiz element; o‘rniga qamralmagan A element — Konstitutsiya qabul qilingan sana (E02-37) bo‘yicha 1-daraja savoli yozildi.")
r("020", 1, [37, 53], T, [3], "Savol grammatik jihatdan noaniq («qaysi chaqiriq Oliy Kengash»).", sabab="Savol «Oliy Kengashning nechanchi chaqirig‘i» deb aniqlashtirildi, izohda chaqiriq va sessiya farqi ko‘rsatildi.")
for num, e in [("021", 51), ("023", 2), ("024", 4), ("025", 11), ("026", 13), ("027", 15), ("029", 19), ("030", 24),
               ("033", 36), ("035", 39), ("036", 41), ("037", 49), ("040", 21)]:
    tk = {"023": ["100"], "025": ["062"], "036": ["097"], "037": ["092"], "040": ["066"]}.get(num, [])
    r(num, 2, [e], S, takror=tk, sabab=SQ + (" Takrorlovchi yuqori darajali savol almashtirildi." if tk else ""))
r("022", 2, [52], T, [5, 9], "To‘g‘ri javob eng uzun va «deputatlar» so‘zini o‘zida saqlaydi — javob savol kontekstidan topiladi.", takror=["080"],
  sabab="Savol atama ma’nosini tanishga aylantirildi, variantlar bir jinsli ta’riflar bilan almashtirildi.")
r("028", 2, [43], A, [7], "078-savol shu topshiriqni Deklaratsiya bilan bog‘lab tekshiradi; alohida eslash savoli ortiqcha.", takror=["078"],
  sabab="O‘rniga 1991-yil 15-fevral va 31-avgustdagi ramzlar qarorlarini taqqoslovchi 4-daraja savoli yozildi (E02-43, E02-45, E02-44).")
r("031", 2, [25], A, [5, 7], "Distraktorlar sun’iy («Ish kuni, lekin qisqartirilgan»); 1-sentabr fakti 008 va 094-savollarda tekshiriladi.", takror=["008", "094"],
  sabab="O‘rniga 31-avgustdagi hujjatlar majmuidan xulosa chiqaruvchi MS+ (kop_faktli) savol yozildi.")
r("032", 2, [23], A, [5, 7], "Ikki distraktor «Faqat…» bilan boshlanib oson chiqariladi, to‘g‘ri javob eng uzun; 068 bilan mazmunan takror.", takror=["068"],
  sabab="Qonun ahamiyati 068 da qoldi; o‘rniga Deklaratsiya va 31-avgust qonuni farqiga oid MS+ ziddiyat savoli yozildi (E02-56).")
r("034", 2, [38], A, [7], "80 ga yaqin o‘zgartirish 060 va 075-savollarda ham so‘ralgan.", takror=["060", "075"],
  sabab="060 ikki sonni farqlash orqali yaxshiroq tekshiradi; o‘rniga Konstitutsiya bosqichlari jadvalini tahlil qiluvchi 4-daraja savoli yozildi.")
r("038", 1, [35, 40], A, [8, 9, 10, 12], "Arifmetik masala (149 − 128): tarixiy bilim emas, ayirish tekshiriladi; «Masala» turi tarixda ishlatilmaydi.", takror=["070"],
  sabab="O‘rniga Konstitutsiya tayyorlanishidagi ishtirok va muhokama faktlaridan xulosa chiqaruvchi MS+ savol yozildi.")
r("039", 1, [7], A, [8, 9, 10, 12], "Kunlarni sanash masalasi — tarixiy tafakkur talab qilinmaydi.",
  sabab="O‘rniga to‘ntarish sanasini 21-avgust qarori bilan bog‘lovchi 3-daraja xronologiya savoli yozildi.")
r("041", 1, [34, 35, 40], A, [6, 9, 10, 12], "Arifmetik masala (ayirmalar farqi) — tarixiy mazmun yo‘q, murakkablik sun’iy.",
  sabab="O‘rniga Konstitutsiya tarixiga oid fikrlardagi xatolarni topish (ziddiyat) MS+ savoli yozildi.")
r("042", 1, [11, 18], A, [6, 9, 10, 12], "Kunlar ayirmasi masalasi — tarixiy bilim emas.",
  sabab="O‘rniga 21–28-avgust choralaridan umumiy xulosa chiqaruvchi MS+ (kop_faktli) savol yozildi.")
r("043", 1, [12, 27], A, [6, 9, 10, 12], "Kunlar sonini hisoblash masalasi — tarixiy bilim emas.",
  sabab="O‘rniga 25-avgust va 6-sentabr farmonlarini mustaqillik e’loniga nisbatan taqqoslovchi 4-daraja savoli yozildi.")
r("044", 1, [1, 37], A, [6, 9, 10, 12], "Rim raqamlari ayirmasi — tarixiy mazmunsiz sun’iy hisob.",
  sabab="O‘rniga davlat ramzlari qonunlari va Konstitutsiyani xronologik tartiblash savoli (3-daraja) yozildi.")
r("045", 3, [46, 47, 48], S, takror=["077"], sabab=SQ + " Bir xil 077-savol almashtirildi.")
r("046", 3, [34, 35], S, sabab=SQ)
r("047", 2, [34, 35], T, [6], "Bitta jumlani eslash bilan yechiladi — 3-daraja uchun yetarli emas.",
  sabab="Savol sabab va natijani (149 moddali ikkinchi variant) birga so‘raydigan qilib qayta tuzildi, variantlar ikki qismli.")
r("048", 2, [44], D, [6], "Qaror matnini eslash savoli 3-darajada berilgan.", sabab="2-darajaga ko‘chirildi.")
r("049", 2, [3], A, [6, 7], "Eslash savoli; 096 bilan takror (096 boshqa hujjatlar ahamiyatini farqlash orqali yaxshiroq).", takror=["096"],
  sabab="O‘rniga Deklaratsiya keyingi qaysi hujjatlarga asos bo‘lganini aniqlovchi MS+ sabab-oqibat savoli yozildi.")
r("050", 2, [24, 25], A, [6, 7], "Qaror mazmunini eslash; 067 bilan mazmunan takror; madhiya distraktori juda oson.", takror=["067"],
  sabab="O‘rniga Deklaratsiya parchasini respublika nomi orqali sanalovchi MS+ manba savoli yozildi.")
r("051", 3, [42], A, [7], "Konstitutsiya bosqichlari tartibi 071 (4 bosqich, muhokama bilan) va 046 da tekshiriladi.", takror=["071", "046"],
  sabab="O‘rniga qamralmagan A element — Konstitutsiya zarurati (E02-29) bo‘yicha 3-daraja sabab-oqibat savoli yozildi.")
r("052", 3, [55, 1, 43, 7, 18], S, sabab=SQ)
r("053", 3, [37, 48], S, sabab=SQ)
r("054", 2, [32], D, [6], "Eslash savoli 3-darajada.", takror=["073"], sabab="2-darajaga ko‘chirildi; takrorlovchi 073 almashtirildi.")
r("055", 2, [5], D, [6], "Eslash savoli 3-darajada.", sabab="2-darajaga ko‘chirildi.")
r("056", 2, [14], D, [6], "Eslash savoli 3-darajada.", sabab="2-darajaga ko‘chirildi.")
r("057", 3, [54, 26], A, [7], "098 shu ko‘nikmani (hujjatni organ bo‘yicha ajratish) murakkabroq tekshiradi.", takror=["098"],
  sabab="O‘rniga Islom Karimov faoliyatiga oid sanalardan xulosa chiqaruvchi MS+ (kop_faktli) savol yozildi.")
r("058", 3, [19, 20, 21], S, sabab=SQ)
r("059", 2, [8, 12], A, [5, 10], "Ikki aloqasiz tuzilmani sun’iy taqqoslash; distraktorlar bir-birini inkor etadi, javob oson topiladi.",
  sabab="O‘rniga GKChP to‘ntarishining O‘zbekistondagi oqibatini baholovchi MS+ sabab-oqibat savoli yozildi.")
r("060", 3, [36, 38], S, takror=["075"], sabab=SQ)
r("061", 4, [17, 11, 12, 15, 16], S, sabab=SQ)
r("062", 2, [9, 11], A, [6, 7], "Kirish gap qo‘shilgan bo‘lsa-da, savol 025 kabi 21-avgust qarorini eslashni so‘raydi.", takror=["025"],
  sabab="O‘rniga 21-avgust qarori parchasini tahlil qiluvchi MS+ manba savoli yozildi.")
r("063", 4, [14, 12, 18], S, sabab=SQ)
r("064", 4, [14, 15], S, sabab=SQ)
r("065", 3, [20, 22], D, [6], "Nom va modda sonini farqlash — 4-daraja uchun bitta fikrlash amali yetarli.", sabab="3-darajaga ko‘chirildi.")
r("066", 2, [21], A, [6, 7], "040 bilan bir xil fakt (qonundan keyin Bayonot) eslash usulida.", takror=["040"],
  sabab="O‘rniga Deklaratsiya va mustaqillik asoslari qonunining qabul qilinishini taqqoslovchi 3-daraja savoli yozildi.")
r("067", 2, [24, 25], D, [6], "Qaror mazmunini eslash savoli 4-darajada.", sabab="2-darajaga ko‘chirildi; 31-avgust/1-sentabr tuzog‘i saqlandi.")
r("068", 3, [23], D, [6], "Hujjatlar ahamiyatini farqlash — 3-daraja talabi.", takror=["032"], sabab="3-darajaga ko‘chirildi.")
r("069", 2, [26, 27], A, [6, 7], "009 va 010 faktlarini oddiy juftlash, 4-daraja emas.", takror=["009", "010"],
  sabab="O‘rniga voqealarni mustaqillik e’loniga nisbatan guruhlovchi 4-daraja xronologiya savoli yozildi.")
r("070", 1, [35, 40], A, [8, 9, 10, 12], "Arifmetik masala, 038 bilan takror.", takror=["038"],
  sabab="O‘rniga besh voqeani xronologik tartiblovchi MS+ (xronologik) savol yozildi.")
r("071", 4, [42, 31, 34, 35, 36], S, takror=["051"], sabab=SQ)
r("072", 3, [1, 31], D, [6], "Ikki faktni bog‘lash — 3-daraja.", sabab="3-darajaga ko‘chirildi.")
r("073", 2, [32], A, [6, 7], "054 bilan bir xil (komissiya tarkibi), eslash savoli 4-darajada.", takror=["054"],
  sabab="O‘rniga Konstitutsiya va davlat ramzlarini tayyorlash jarayonlarini taqqoslovchi 4-daraja savoli yozildi.")
r("074", 4, [33, 31, 37], S, sabab=SQ + " Tekshirildi: 1990-yil 20-iyun — 1992-yil 8-dekabr oralig‘i darslikdagi «2,5 yil» bilan mos.")
r("075", 2, [38, 39], A, [6, 7], "034, 035 va 060 faktlarini birlashtirgan eslash savoli.", takror=["034", "035", "060"],
  sabab="O‘rniga madhiya haqidagi fikrdagi xatolarni sanovchi 4-daraja savoli yozildi.")
r("076", 4, [37, 48, 53], S, sabab=SQ)
r("077", 3, [46, 47, 48], A, [6, 7], "045 bilan aynan bir xil savol.", takror=["045"],
  sabab="O‘rniga davlat ramzlari jarayoniga oid faktlardan xulosa chiqaruvchi MS+ (kop_faktli) savol yozildi.")
r("078", 4, [43, 1, 20], S, takror=["028"], sabab=SQ)
r("079", 2, [45], D, [6], "Qaror mazmunini eslash savoli 4-darajada.", sabab="2-darajaga ko‘chirildi.")
r("080", 2, [52, 51], A, [6, 7, 10], "Atama ta’rifini eslash 4-daraja sifatida berilgan; 021/022 bilan takror.", takror=["021", "022"],
  sabab="O‘rniga 21-avgust majlisi va 28-avgust Plenumi ishtirokchilarini taqqoslovchi 3-daraja savoli yozildi.")
r("081", 2, [1, 18], A, [8, 9, 10, 12], "Oylarni hisoblash masalasi — tarixiy tahlil emas.",
  sabab="O‘rniga qonun va Konstitutsiya bog‘liqligidagi ziddiyatni topuvchi MS+ savol yozildi.")
r("082", 2, [43, 46], A, [8, 9, 10, 12], "Oylarni hisoblash masalasi — tarixiy tahlil emas.",
  sabab="O‘rniga ramzlar haqidagi 31-avgust qarori parchasini tahlil qiluvchi MS+ manba savoli yozildi.")
r("083", 4, [34, 40], D, [6], "Ikki tuzilmani taqqoslash — MS+ uchun yetarli emas.", sabab="4-darajaga ko‘chirildi.")
r("084", 5, [55, 43, 30, 31, 46], S, sabab=SQ + " Izoh mulohaza zanjiri bilan boyitildi.")
r("085", 5, [55, 26, 27, 46, 47, 36], S, sabab=SQ + " Izoh boyitildi.")
r("086", 4, [16, 11], D, [6], "Ikki majlis qarorlarini farqlash — 4-daraja.", sabab="4-darajaga ko‘chirildi, inkor so‘zi ajratib yozildi.")
r("087", 1, [10], A, [6, 7], "018 bilan aynan bir xil fakt, 5-darajada eslash.", takror=["018"],
  sabab="O‘rniga 21-avgust qarorini GKChPga birinchi javob sifatida dalillash (4-daraja) savoli yozildi.")
r("088", 4, [12, 13], D, [6], "Ikki chorani farqlash — 4-daraja.", sabab="4-darajaga ko‘chirildi.")
r("089", 3, [18, 37, 53], D, [6], "Chaqiriq va sessiyani farqlash — 3-daraja.", sabab="3-darajaga ko‘chirildi.")
r("090", 3, [19, 28], D, [6], "Darslikdagi asoslashni tushunish — 3-daraja.", sabab="3-darajaga ko‘chirildi.")
r("091", 3, [46, 47, 48, 30, 43], D, [3, 6], "«Jadvaldagi» deyilgan, lekin jadval berilmagan; to‘rt juftlikni tekshirish — 3-daraja.",
  sabab="3-darajaga ko‘chirildi, savol matnidan «jadval» olib tashlandi.")
r("092", 1, [49], A, [6, 7, 10], "037 bilan bir xil fakt; yillarni almashtirish sun’iy murakkablik.", takror=["037"],
  sabab="O‘rniga Deklaratsiya kirish qismi parchasini tahlil qiluvchi MS+ manba savoli yozildi.")
r("093", 2, [36, 35, 38], A, [6, 7], "033 va 060 faktlarini takrorlaydi, eslash darajasida.", takror=["033", "060"],
  sabab="O‘rniga avgust qarorlari haqidagi fikrdagi xatoni topuvchi 4-daraja savoli yozildi.")
r("094", 3, [25, 39], D, [6], "Ikki faktni bog‘lash — 3-daraja.", sabab="3-darajaga ko‘chirildi.")
r("095", 2, [18, 37], A, [1, 8, 9, 10, 12], "Oylarni hisoblash masalasi; izohda mavjud bo‘lmagan sana («1992-yil 31-noyabr») bor.",
  fakt=True, sabab="O‘rniga 25-avgust farmoni parchasini tahlil qiluvchi MS+ manba savoli yozildi.")
r("096", 3, [3, 23, 24, 56], D, [6], "Hujjatlar ahamiyatini farqlash — 3-daraja.", takror=["049"], sabab="3-darajaga ko‘chirildi.")
r("097", 2, [41], A, [6, 7], "036 bilan aynan bir xil savol.", takror=["036"],
  sabab="O‘rniga uch juft sabab-oqibatni moslashtiruvchi MS+ savol yozildi.")
r("098", 4, [54, 12, 15, 26, 27], D, [6], "Hujjatlarni organ bo‘yicha ajratish — 4-daraja.", takror=["057"], sabab="4-darajaga ko‘chirildi.")
r("099", 4, [30, 1, 31, 43], D, [6], "084 bilan bir xil konstruksiya; 4-daraja xronologiya.", sabab="4-darajaga ko‘chirildi.")
r("100", 2, [2], A, [6, 7], "023 bilan bir xil fakt, raqamlangan ro‘yxat ko‘rinishidagi eslash.", takror=["023"],
  sabab="O‘rniga 25-avgust farmonining «tamal toshi» bahosini asoslovchi MS+ sabab-oqibat savoli yozildi.")

assert len(R) == 100, len(R)
HOL = {S: "saqlandi", T: "tahrirlandi", D: "ko‘chirildi", A: "almashtirildi"}
au = []
for num in sorted(R):
    m = R[num]; a = asl[num]; y = yak[a["asl_id"]]
    hol = y["audit_holati"]
    if m["qaror"] == S and hol != "saqlandi":
        raise SystemExit(f"{num}: SAQLASH lekin {hol}")
    if m["qaror"] in (D, A, T) and hol != HOL[m["qaror"]]:
        raise SystemExit(f"{num}: {m['qaror']} lekin {hol}")
    be = m["be"]
    au.append({"asl_id": a["asl_id"], "eski_daraja": a["daraja"], "haqiqiy_daraja": m["hd"],
               "bilim_elementi": f"{be[0]} — {EL[be[0]]['nom']}", "be_idlar": be,
               "kognitiv_haqiqiy": m["kog"] or KOG[m["hd"]], "buzilgan_mezonlar": m["mez"], "muammo": m["muammo"],
               "fakt_xato": m["fakt"], "takror_bilan": m["takror"], "qaror": m["qaror"], "sabab": m["sabab"],
               "manba": f"{y['manba_bet'] if hol != 'almashtirildi' else EL[be[0]]['bet']}-bet", "yakuniy_holat": hol})
json.dump(au, open(P + "audit.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
import collections
print(collections.Counter(a["qaror"] for a in au), sum(a["fakt_xato"] for a in au), sum(bool(a["takror_bilan"]) for a in au))
