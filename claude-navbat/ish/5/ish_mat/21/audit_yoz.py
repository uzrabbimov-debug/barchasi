#!/usr/bin/env python3
# 100 ta asl savol auditi → audit.json
import json, os
P = os.path.dirname(os.path.abspath(__file__))
asl = {t["asl_id"]: t for t in json.load(open(f"{P}/asl.json", encoding="utf-8"))["testlar"]}
xar = json.load(open(f"{P}/xarita.json", encoding="utf-8"))
E = {e["id"]: e for e in xar["elementlar"]}

S, T, D, AL, M = "SAQLASH", "TAHRIRLASH", "DARAJANI O‘ZGARTIRISH", "ALMASHTIRISH", "MANBA BILAN TEKSHIRISH"
HOL = {S: "saqlandi", T: "tahrirlandi", D: "ko‘chirildi", AL: "almashtirildi"}
YAN = "almashtirildi: o‘rniga yangi savol yozildi"
# nn: (haqiqiy_daraja, kognitiv, be, mezonlar, muammo, fakt_xato, takror, qaror, sabab, [yakuniy_holat])
A = {
 1: (1, "eslash", ["02"], [], "—", 0, [21], S, "Aniq eslash savoli, distraktorlar yaqin yillar; faqat manba beti 124 ga tuzatildi"),
 2: (1, "eslash", ["04"], [], "—", 0, [43, 77], S, "Shaxs↔voqea eslash; distraktorlar mavzudagi boshqa Bosh vazirlar"),
 3: (1, "eslash", ["06"], [], "—", 0, [44], S, "Bir ma’noli, darslikka mos (125-bet)"),
 4: (1, "eslash", ["08"], [], "—", 0, [26, 43], S, "Raqam aniq, distraktorlar tipik xatolar (raqam o‘rni, mln/mlrd)"),
 5: (1, "eslash", ["11"], [], "—", 0, [6], S, "Joyni eslash; #006 sanani so‘raydi — boshqa jihat"),
 6: (1, "eslash", ["11"], [3], "Savolda «qaysi oyda» deyilgan, variantlarda yil va oy berilgan", 0, [5, 27], T, "So‘roq «qachon» shakliga keltirildi"),
 7: (1, "eslash", ["13"], [], "—", 0, [45, 67, 92], S, "Aniq sana, distraktorlar Hindiston aloqalaridagi boshqa sanalar"),
 8: (1, "eslash", ["12"], [], "—", 0, [95], S, "Raqam aniq"),
 9: (1, "eslash", ["14"], [], "—", 0, [46], S, "Shaxs↔sana eslash"),
 10: (1, "eslash", ["18"], [], "—", 0, [31, 62], S, "Shaxs↔sana eslash; #031 takrori almashtirildi"),
 11: (1, "eslash", ["21"], [], "—", 0, [48, 79], S, "Asosiy hujjatni eslash; #048 almashtirildi, #079 3-darajaga ko‘chirildi"),
 12: (1, "eslash", ["22"], [], "—", 0, [49, 66], S, "Raqam aniq; taqqoslovchi takrorlar almashtirildi"),
 13: (1, "eslash", ["29"], [], "—", 0, [49, 66], S, "Raqam aniq"),
 14: (1, "eslash", ["23"], [], "—", 0, [35], S, "Sana aniq; distraktorlar mavzudagi boshqa sanalar"),
 15: (1, "eslash", ["27"], [5], "Ikki distraktor (Islom Karimov, Shavkat Mirziyoyev) Koreya Prezidenti emas — bema’ni variantlar", 0, [87], T, "So‘roq «xorijiy davlat rahbari» shakliga o‘tkazildi, distraktorlar 2015-yilda kelgan Bosh vazirlar bilan almashtirildi"),
 16: (1, "eslash", ["25"], [], "—", 0, [69], S, "Raqam aniq («Yodda tuting!», 126-bet)"),
 17: (1, "eslash", ["32"], [], "—", 0, [53, 69], S, "Shaxs↔voqea eslash"),
 18: (1, "eslash", ["36"], [], "—", 0, [56, 75], S, "Raqam aniq"),
 19: (1, "eslash", ["42"], [4, 5], "«Davlat va xalqaro tashkilotning bitimlari» distraktori ham ikki subyekt aloqasi — qisman to‘g‘ri deb tushunilishi mumkin", 0, [71], T, "Bahsli distraktor «bir davlat ichidagi ikki muassasa aloqalari» bilan almashtirildi"),
 20: (1, "eslash", ["34"], [], "—", 0, [38, 80], S, "Kitob nomi — C element; takrorlari almashtirildi"),
 21: (2, "tushunish", ["44", "02", "23"], [], "—", 0, [27], S, "Ikki davlat sanasini taqqoslash — 2-daraja talabiga mos"),
 22: (1, "eslash", ["04"], [6, 7], "Koidzumi bilan bayonot mavzusini eslash; #002, #060, #089 bilan mazmunan takror", 0, [2, 60, 89], AL, "Takror; o‘rniga 2014-yilgi deklaratsiya nomini tahlil qiluvchi MS+ manba savoli yozildi"),
 23: (2, "tushunish", ["05", "04"], [5], "To‘g‘ri javob boshqalardan ancha uzun — javobni oshkor qiladi", 0, [63], T, "Distraktorlar uzunligi va shakli to‘g‘ri javobga tenglashtirildi"),
 24: (2, "tushunish", ["07"], [], "—", 0, [42, 64], S, "Sohalar ro‘yxatini boshqa tashriflar sohalaridan ajratish"),
 25: (2, "tushunish", ["03"], [], "—", 0, [41, 68, 82], S, "Uchrashuv joyini ajratish; takrorlar (#041, #068) almashtirildi"),
 26: (1, "eslash", ["08"], [7], "Abe tashrifi natijasi #004 bilan bir xil fakt, bir xil usulda", 0, [4, 43], AL, "Takror; o‘rniga Hindiston hujjatiga oid parchani tahlil qiluvchi MS+ savol yozildi"),
 27: (2, "tushunish", ["44"], [7], "Diplomatik munosabatlar sanalari #001, #006, #014, #021 da allaqachon tekshirilgan", 0, [1, 6, 14, 21], AL, "Takror; o‘rniga Janubi-sharqiy Osiyo haqidagi parchani tahlil qiluvchi MS+ savol yozildi"),
 28: (2, "tushunish", ["14"], [], "—", 0, [85], S, "Tashrif↔hujjat bog‘lanishi, distraktorlar boshqa hujjatlar"),
 29: (1, "eslash", ["16"], [6, 7], "Faqat eslash; «Taqqoslash» turi asossiz; Singx tashrifi #046, #087 da ham tekshiriladi", 0, [46, 87], AL, "O‘rniga Koreya bilan aloqalar haqidagi parchani tahlil qiluvchi MS+ savol yozildi"),
 30: (1, "eslash", ["17"], [5, 7], "«Tranzit tashrif» — bema’ni distraktor; maqomlar farqi ikkinchi darajali tafsilot; #096 bilan qisman takror", 0, [96], AL, "O‘rniga madaniy-gumanitar faktlardan xulosa chiqaruvchi MS+ savol yozildi"),
 31: (1, "eslash", ["18", "08"], [6, 7], "Modi va Abe tashriflari #010, #062 bilan takror", 0, [10, 62], AL, "O‘rniga Yaponiya bilan aloqalar bo‘yicha ko‘p faktli MS+ savol yozildi"),
 32: (2, "tushunish", ["26"], [], "—", 0, [51, 65], S, "2012 va 2014-yil hujjatlarini farqlash"),
 33: (2, "tushunish", ["27"], [5], "To‘g‘ri javob boshqalardan ancha uzun", 0, [51, 65], T, "Distraktorlar mavzudagi boshqa hujjatlarning to‘liq nomlari bilan tenglashtirildi"),
 34: (2, "tushunish", ["28"], [], "—", 0, [64], S, "Sohalarni boshqa tashriflar sohalaridan ajratish"),
 35: (2, "tushunish", ["23"], [], "—", 0, [14, 50], S, "Ikki sanani ketma-ketlik bilan bog‘lash"),
 36: (2, "eslash", ["31"], [], "—", 0, [94], S, "Muassasalar nomlari aniq; #094 takrori almashtirildi"),
 37: (2, "tushunish", ["32"], [], "—", 0, [86], S, "Darslik bahosini boshqa tashrif turlaridan ajratish"),
 38: (1, "eslash", ["34"], [7], "#020 bilan bir xil fakt", 0, [20, 80], AL, "O‘rniga Hindiston haqidagi xulosalarni baholovchi MS+ savol yozildi"),
 39: (2, "eslash", ["38"], [], "—", 0, [73], S, "Mamlakatlarni boshqa mintaqa davlatlaridan ajratish"),
 40: (2, "tushunish", ["30"], [], "—", 0, [], S, "Ta’lim markazini til markazlaridan farqlash"),
 41: (2, "eslash", ["03"], [6, 7], "Yaponiyadagi uchrashuv yillarini tanlash #025, #068 bilan mazmunan bir xil; 3-daraja talabiga javob bermaydi", 0, [25, 68], AL, "O‘rniga Yaponiya aloqalarining xronologik tartibi savoli yozildi"),
 42: (2, "eslash", ["07"], [6, 7], "Maqsadni so‘rash — eslash; #024 bilan takror", 0, [24, 64], AL, "O‘rniga Karimov tashriflari va natijalarini moslashtiruvchi savol yozildi"),
 43: (3, "qo‘llash", ["04", "08"], [], "—", 0, [2, 4], S, "Ikki shaxs va ikki voqeani bog‘lash"),
 44: (3, "qo‘llash", ["06", "04", "07"], [], "—", 0, [3, 78], S, "Ikki sana oralig‘ini aniqlash"),
 45: (3, "qo‘llash", ["13", "11", "14"], [], "—", 0, [7], S, "Uch voqeani xronologik tartiblash"),
 46: (3, "qo‘llash", ["14", "16", "18"], [], "—", 0, [61, 87], S, "Uch tashrifni tartiblash"),
 47: (3, "qo‘llash", ["14", "15"], [], "—", 0, [85], S, "Ikki tomonlama tashriflarni ajratish"),
 48: (2, "eslash", ["21"], [6, 7], "Eng muhim hujjat maqsadi — #011, #079 bilan takror", 0, [11, 79], AL, "O‘rniga Koreya bilan oliy darajadagi uchrashuvlar yillarini ajratuvchi savol yozildi"),
 49: (2, "tushunish", ["48"], [7], "Korxonalar soni #012, #013, #066 da ham so‘ralgan", 0, [12, 13, 66], AL, "O‘rniga raqam↔fakt moslashtirish savoli yozildi"),
 50: (3, "qo‘llash", ["23", "26", "27"], [], "—", 0, [70], S, "To‘rt voqeani tartiblash; #070 takrori almashtirildi"),
 51: (2, "tushunish", ["26", "27"], [7], "2012/2014 hujjatlari #032, #033, #065 bilan takror", 0, [32, 33, 65], AL, "O‘rniga uch davlatni taqqoslovchi MS+ savol yozildi"),
 52: (2, "tushunish", ["26"], [6], "Natijani eslash — 3-daraja emas; to‘g‘ri javob boshqalardan ancha uzun", 0, [88], D, "2-darajaga ko‘chirildi, distraktorlar uzunligi tenglashtirildi"),
 53: (3, "qo‘llash", ["32", "27"], [], "—", 0, [15, 17], S, "Ikki Prezident va ikki voqeani bog‘lash"),
 54: (2, "tushunish", ["33"], [6], "Sohalarni eslash — 3-daraja emas", 0, [97], D, "2-darajaga ko‘chirildi"),
 55: (2, "tushunish", ["35"], [6], "Bitta element, tushunish darajasi", 0, [93], D, "2-darajaga ko‘chirildi"),
 56: (2, "tushunish", ["36"], [6], "Maqsadni tushunish, bitta element", 0, [18, 75], D, "2-darajaga ko‘chirildi"),
 57: (3, "tushunish", ["39", "37"], [5], "To‘g‘ri javob boshqalardan ancha uzun", 0, [74], T, "Distraktorlar uzunligi tenglashtirildi"),
 58: (2, "tushunish", ["38", "37"], [6], "Ikki faktni eslash — 2-daraja", 0, [73, 99], D, "2-darajaga ko‘chirildi"),
 59: (2, "tushunish", ["43"], [6], "Atama ta’rifi — 2-daraja; to‘g‘ri javob boshqalardan ancha uzun", 0, [72], D, "2-darajaga ko‘chirildi, variantlar uzunligi tenglashtirildi"),
 60: (3, "qo‘llash", ["45", "04", "21"], [5], "Bir distraktor («Hindiston bilan 2017-yil kitob») bema’ni", 0, [89], T, "Bema’ni distraktor mavzudagi hujjat bilan almashtirildi"),
 61: (3, "qo‘llash", ["14", "16", "17", "18"], [6, 7], "To‘rt sanani tartiblash — 3-daraja; #046 bilan takror", 0, [46], AL, "O‘rniga ikki shartli yil tahlili (4-daraja) yozildi"),
 62: (3, "qo‘llash", ["46", "18", "08"], [6], "Ikki faktni bog‘lash — 3-daraja; «bosh vaziri» imlosi", 0, [10, 31], D, "3-darajaga ko‘chirildi, imlo tuzatildi"),
 63: (2, "tushunish", ["05"], [6, 7], "#023 bilan mazmunan bir xil (bayonot ahamiyati)", 0, [23], AL, "O‘rniga tashrif yo‘nalishini tahlil qiluvchi savol yozildi"),
 64: (3, "qo‘llash", ["07", "28"], [7], "2011-yil sohalari #024 bilan takror", 0, [24, 42], AL, "O‘rniga ikki guruh mamlakatlarni taqqoslovchi savol yozildi"),
 65: (3, "qo‘llash", ["26", "27"], [7], "#051 bilan aynan bir xil mazmun", 0, [51, 32, 33], AL, "O‘rniga Yaponiya va Koreya aloqalarini taqqoslovchi savol yozildi"),
 66: (3, "qo‘llash", ["48"], [7], "#049 bilan aynan bir xil mazmun", 0, [49, 12, 13], AL, "O‘rniga belgilar orqali davlatni aniqlab xulosa chiqaruvchi savol yozildi"),
 67: (3, "tahlil", ["13", "11"], [6], "Ikki sanani bog‘lash — 3-daraja", 0, [7, 45], D, "3-darajaga ko‘chirildi"),
 68: (2, "eslash", ["03"], [6, 7], "#025 va #041 bilan bir xil fakt", 0, [25, 41], AL, "O‘rniga murakkab xronologik juftliklar savoli yozildi"),
 69: (3, "qo‘llash", ["25", "32"], [1, 3, 6], "12 marta oliy uchrashuv shaxsga (davlat rahbariga) nisbat berilgan, darslikda u ikki davlat o‘rtasidagi uchrashuvlar soni", 1, [16, 17], M, "Darslik (126–127-betlar) bo‘yicha aniqlandi: 12 uchrashuv O‘zbekiston va Koreya Respublikasi o‘rtasida bo‘lgan; savol davlatga nisbatan qayta yozildi va 3-darajaga ko‘chirildi", "ko‘chirildi"),
 70: (3, "qo‘llash", ["23", "26", "27"], [7], "#050 bilan aynan bir xil topshiriq", 0, [50], AL, "O‘rniga uch davlat jadvalini tahlil qiluvchi savol yozildi"),
 71: (2, "tushunish", ["42"], [6], "Ta’rifni misolda tanish — 2-daraja", 0, [19], D, "2-darajaga ko‘chirildi"),
 72: (2, "eslash", ["43"], [6, 7], "#059 bilan bir xil (atama ta’rifi)", 0, [59], AL, "O‘rniga sabab — jarayon — natija zanjiri savoli yozildi"),
 73: (2, "eslash", ["38"], [6, 7], "#039, #058 bilan bir xil; «Fakt» turi 4-darajaga mos emas", 0, [39, 58], AL, "O‘rniga fikrdagi mantiqiy xatoni topish savoli yozildi"),
 74: (2, "tushunish", ["39"], [6, 7], "#057 bilan aynan bir xil", 0, [57], AL, "O‘rniga 1992-yil voqealarini umumlashtiruvchi savol yozildi"),
 75: (2, "tushunish", ["36"], [6, 7], "#056 bilan bir xil", 0, [56, 18], AL, "O‘rniga Navoiy haykalining ahamiyati va o‘rnini tahlil qiluvchi savol yozildi"),
 76: (4, "tahlil", ["11", "14", "16", "17"], [3], "Jadval matnida ASCII apostrof (o', g') ishlatilgan", 0, [], T, "Jadval imlosi tuzatildi, savol 4-darajada qoldi"),
 77: (3, "qo‘llash", ["04", "14", "27", "08"], [6], "Uch qismli juftlik — 3-daraja", 0, [2, 43], D, "3-darajaga ko‘chirildi"),
 78: (2, "tushunish", ["06", "04"], [6, 7], "#044 bilan bir xil (2002 dan keyin — haykal)", 0, [44], AL, "O‘rniga Yaponiya va Hindiston aloqalarini taqqoslovchi savol yozildi"),
 79: (3, "qo‘llash", ["21", "20"], [6], "Ikki faktni bog‘lash — 3-daraja", 0, [11, 48], D, "3-darajaga ko‘chirildi"),
 80: (1, "eslash", ["34"], [6, 7], "#020 bilan bir xil fakt, faqat eslash", 0, [20, 38], AL, "O‘rniga noto‘g‘ri tashrif–natija juftini topish savoli yozildi"),
 81: (5, "tahlil", ["06", "16", "26", "27"], [], "—", 0, [], S, "Uch davlat voqealarini yagona vaqt chizig‘iga joylash — MS+ xronologik; izoh boyitildi"),
 82: (4, "tahlil", ["03", "04", "07", "08"], [6], "To‘rt faktni tekshirish — 4-daraja, MS+ emas", 0, [25], D, "4-darajaga ko‘chirildi"),
 83: (2, "qo‘llash", ["11", "18"], [6, 9], "Arifmetik hisob — tarixiy tahlil talab qilmaydi", 0, [], AL, "O‘rniga 2002-yilgi bayonot oqibatlarini tahlil qiluvchi MS+ savol yozildi"),
 84: (2, "qo‘llash", ["23", "32"], [6, 9], "Arifmetik hisob — tarixiy tahlil talab qilmaydi", 0, [], AL, "O‘rniga industrial rivojlanish atamasini 2011-yilgi bitimlarga qo‘llovchi MS+ savol yozildi"),
 85: (4, "tahlil", ["14", "15"], [6], "Ikki tashrif natijasini farqlash — 4-daraja", 0, [28, 47], D, "4-darajaga ko‘chirildi"),
 86: (4, "tahlil", ["30", "31", "32", "27"], [6], "To‘rt faktni tekshirish — 4-daraja", 0, [36, 37], D, "4-darajaga ko‘chirildi"),
 87: (4, "tahlil", ["14", "16", "08", "27"], [6], "To‘rt juftlikni moslash — 4-daraja", 0, [46], D, "4-darajaga ko‘chirildi"),
 88: (4, "tahlil", ["26", "27", "32"], [12], "Hujjat mazmuni o‘z so‘zi bilan berilgan; MS+ manba savoli uchun parcha kerak", 0, [52], T, "Savolga darslikdan qisqa iqtibos kiritildi, izoh mulohaza zanjiri bilan boyitildi"),
 89: (2, "tushunish", ["45"], [6, 7], "#060 bilan bir xil; faqat eslash", 0, [60], AL, "O‘rniga Hindiston hujjatlari bog‘liqligini tahlil qiluvchi MS+ savol yozildi"),
 90: (5, "baholash", ["44", "02", "11", "23"], [3], "Jadval matnida ASCII apostrof", 0, [], T, "Jadval imlosi tuzatildi, izoh boyitildi"),
 91: (2, "eslash", ["03", "16"], [6, 7], "Ikki faktni eslash, MS+ emas; #025, #029 bilan takror", 0, [25, 29], AL, "O‘rniga Koreya ta’lim markazi va diplomatik munosabatlarni bog‘lovchi savol yozildi"),
 92: (3, "qo‘llash", ["13", "23", "02", "11"], [6], "To‘rt sanani solishtirish — 3-daraja", 0, [7, 67], D, "3-darajaga ko‘chirildi"),
 93: (5, "tahlil", ["35", "36"], [], "—", 0, [55], S, "Omil, kurs va natijani farqlash; izoh boyitildi"),
 94: (1, "eslash", ["31"], [6, 7], "#036 bilan aynan bir xil fakt, faqat eslash", 0, [36], AL, "O‘rniga matndagi xatolarni aniqlash (ziddiyat) savoli yozildi"),
 95: (5, "tahlil", ["12", "13", "15", "17"], [], "—", 0, [8], S, "Tashrif yo‘nalishlarini farqlash talab etiladi; izoh boyitildi"),
 96: (4, "tahlil", ["47", "07", "17"], [6], "Ikki tashrifni tartiblash — 4-daraja", 0, [30], D, "4-darajaga ko‘chirildi"),
 97: (2, "tushunish", ["33"], [6, 7], "#054 bilan bir xil", 0, [54], AL, "O‘rniga matnni tuzatish (ziddiyat) savoli yozildi"),
 98: (4, "tahlil", ["11", "20", "14", "16"], [6], "Fikrlarni tekshirish — 4-daraja", 0, [5], D, "4-darajaga ko‘chirildi"),
 99: (2, "eslash", ["37"], [6, 7], "#058 bilan bir xil; faqat eslash", 0, [58], AL, "O‘rniga ikki hujjat oralig‘idagi voqealar xronologiyasi savoli yozildi"),
 100: (5, "tahlil", ["04", "07", "27", "08"], [], "—", 0, [], S, "Ikki davlat voqealarini aralash tartiblash; izoh boyitildi"),
}

au = []
for n in range(1, 101):
    aid = f"trd_11_021#{n:03d}"
    r = A[n]
    hd, kog, be, mez, muammo, fx, tk, q, sabab = r[:9]
    be = [f"E21-{b}" for b in be]
    hol = r[9] if len(r) > 9 else HOL[q]
    if q == AL:
        sabab = sabab + " (" + YAN.split(": ")[1] + ")" if "yozildi" not in sabab else sabab
    bets = sorted({x for b in be for x in E[b]["bet"].replace("–", "-").split("-")}, key=int)
    au.append({"asl_id": aid, "eski_daraja": asl[aid]["daraja"], "haqiqiy_daraja": hd,
               "bilim_elementi": f"{be[0]} — {E[be[0]]['nom']}", "be_idlar": be, "kognitiv_haqiqiy": kog,
               "buzilgan_mezonlar": mez, "muammo": muammo, "fakt_xato": bool(fx),
               "takror_bilan": [f"trd_11_021#{x:03d}" for x in tk], "qaror": q, "sabab": sabab,
               "manba": (bets[0] if len(bets) == 1 else f"{bets[0]}–{bets[-1]}") + "-bet", "yakuniy_holat": hol})
json.dump(au, open(f"{P}/audit.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
import collections
print(collections.Counter(a["qaror"] for a in au))
