#!/usr/bin/env python3
# 19-mavzu: 100 ta asl savol auditi
import json, os
P = os.path.dirname(os.path.abspath(__file__))
asl = json.load(open(f"{P}/asl.json", encoding="utf-8"))["testlar"]
xar = {e["id"]: e for e in json.load(open(f"{P}/xarita.json", encoding="utf-8"))["elementlar"]}

S, T, D, A, M = "SAQLASH", "TAHRIRLASH", "DARAJANI O‘ZGARTIRISH", "ALMASHTIRISH", "MANBA BILAN TEKSHIRISH"
s, t, k, a = "saqlandi", "tahrirlandi", "ko‘chirildi", "almashtirildi"
OK = "Aniq, bir ma’noli; distraktorlar bir jinsli va mavzu ichidan"
BET = "; manba_bet darslik betiga ko‘ra tuzatildi"

# n: (haqiqiy_daraja, be_idlar, kognitiv, mezonlar, muammo, fakt_xato, takror, qaror, sabab, yakuniy_holat)
R = {
 1: (1, ["04"], "eslash", [], "—", False, [], S, OK + BET, s),
 2: (1, ["05"], "eslash", [], "—", False, ["023", "100"], S, OK + "; #023 va #100 shu faktni takrorlagani uchun ular almashtirildi" + BET, s),
 3: (1, ["06"], "eslash", [], "—", False, [], S, OK + BET, s),
 4: (1, ["08"], "eslash", [], "—", False, [], S, OK + BET, s),
 5: (1, ["13"], "eslash", [3], "Savolda imlo xatosi («anjumonda»)", False, [], T, "Imlo tuzatildi («anjumanda»)" + BET, t),
 6: (1, ["14"], "eslash", [], "—", False, [], S, OK + BET, s),
 7: (1, ["16"], "eslash", [], "—", False, [], S, OK + BET, s),
 8: (1, ["19"], "eslash", [], "—", False, [], S, OK + BET, s),
 9: (1, ["53"], "eslash", [], "—", False, [], S, "Atama ta’rifi aniq, distraktorlar mavzudagi boshqa tushunchalar" + BET, s),
 10: (1, ["54"], "eslash", [5], "To‘g‘ri javob boshqa variantlardan ancha uzun — ishora beradi", False, [], T, "Variantlar uzunligi tenglashtirildi, savol matni qisqartirildi" + BET, t),
 11: (1, ["24"], "eslash", [], "—", False, [], S, OK + BET, s),
 12: (1, ["25"], "eslash", [], "—", False, [], S, OK + "; distraktorlar mavzudagi boshqa raqamlar" + BET, s),
 13: (1, ["28"], "eslash", [], "—", False, [], S, OK + BET, s),
 14: (1, ["31"], "eslash", [], "—", False, [], S, OK + BET, s),
 15: (1, ["32"], "eslash", [], "—", False, [], S, OK + BET, s),
 16: (1, ["35"], "eslash", [], "—", False, [], S, OK + BET, s),
 17: (1, ["36"], "eslash", [], "—", False, [], S, OK + BET, s),
 18: (1, ["41"], "eslash", [], "—", False, [], S, OK + BET, s),
 19: (1, ["52"], "eslash", [], "—", False, [], S, OK + BET, s),
 20: (1, ["48"], "eslash", [], "—", False, [], S, OK + BET, s),
 21: (1, ["01"], "eslash", [2, 5, 8, 12], "Tashqi siyosat tamoyillari oldingi (17-) mavzuga tegishli; to‘g‘ri javob savol matnini so‘zma-so‘z takrorlaydi va eng uzun", False, ["022", "097"], A, "Mavzu doirasidan tashqari va javobni ochib qo‘yadi; o‘rniga Markaziy Osiyo xalqlarini yaqinlashtirish zamini haqidagi parcha tahlili (MS+) yozildi", a),
 22: (1, ["01"], "eslash", [2, 8, 12], "Tashqi siyosat tamoyili oldingi mavzuga tegishli; savol javobni deyarli aytib qo‘yadi", False, ["021", "097"], A, "Mavzu doirasidan tashqari; o‘rniga mintaqaviy ko‘p tomonlama hamkorlik bo‘yicha ko‘p faktli xulosa savoli yozildi", a),
 23: (1, ["05"], "eslash", [5, 7, 10], "Distraktorlarda mintaqaga kirmaydigan davlatlar (Afg‘oniston, Rossiya) bor — javob mantiqan topiladi; #002 va #100 bilan takror", False, ["002", "100"], A, "Sifatsiz distraktorlar va takror; o‘rniga Toshkent uchrashuvi va Orol bo‘yicha amaliy hamkorlik o‘rtasidagi sabab-oqibat savoli yozildi", a),
 24: (2, ["07"], "eslash", [], "—", False, [], S, "Sana↔joy bog‘lanishi; distraktorlar boshqa Orol uchrashuvlari shaharlari" + BET, s),
 25: (2, ["09", "08"], "tushunish", [], "—", False, ["099"], S, "Majlis mazmunini tushunishni tekshiradi; #099 takrori almashtirildi" + BET, s),
 26: (2, ["11", "10"], "tushunish", [], "—", False, ["087"], S, "2017-yilgi tashriflar va 2018-yilgi uchrashuvni farqlash; #087 teskari takrori almashtirildi" + BET, s),
 27: (2, ["15"], "tushunish", [5], "To‘g‘ri javob boshqa variantlardan ancha uzun — ishora beradi", False, [], T, "Distraktorlar to‘g‘ri javob bilan bir xil uzunlik va shaklga keltirildi" + BET, t),
 28: (2, ["21"], "eslash", [3], "Savol matni chalkash («to‘g‘ri juftlang:», lekin bitta yil so‘raladi)", False, [], T, "Savol matni aniqlashtirildi; hujjat↔sana bog‘lanishi sifatida 2-darajada qoldi" + BET, t),
 29: (2, ["20"], "tushunish", [], "—", False, [], S, OK + BET, s),
 30: (2, ["23"], "tushunish", [], "—", False, [], S, OK + BET, s),
 31: (2, ["26"], "eslash", [], "—", False, ["071"], S, "Yil↔tadbir bog‘lanishi; #071 takrori almashtirildi; tur «Fakt» deb tuzatildi" + BET, s),
 32: (2, ["27"], "tushunish", [], "—", False, [], S, "Joy va shaxsni voqea bilan bog‘lash" + BET, s),
 33: (2, ["29", "28"], "tushunish", [5], "To‘g‘ri javob boshqa variantlardan ancha uzun — ishora beradi", False, ["069"], T, "Variantlar uzunligi tenglashtirildi; #069 takrori almashtirildi" + BET, t),
 34: (2, ["33", "32"], "tushunish", [], "—", False, [], S, "Ikki fakt bog‘liqligi (bitim → postlar ochilishi)" + BET, s),
 35: (2, ["34"], "tushunish", [], "—", False, [], S, "Shaxs↔voqea; Atambayev distraktori yaxshi tuzoq" + BET, s),
 36: (2, ["36", "35"], "tushunish", [], "—", False, ["050", "065"], S, "Sabab-oqibat bog‘lanishining sodda shakli; #050 va #065 takrorlari almashtirildi" + BET, s),
 37: (2, ["37"], "tushunish", [], "—", False, [], S, "Shaxs↔voqea; Mirziyoyev distraktori anaxronizmni tekshiradi" + BET, s),
 38: (2, ["40"], "tushunish", [5], "To‘g‘ri javob boshqa variantlardan uzunroq (davlat nomi faqat unda)", False, [], T, "Variantlar bir xil shaklga keltirildi" + BET, t),
 39: (2, ["42"], "tushunish", [], "—", False, [], S, "Ikki «ilk bor» tadbirni farqlash; tur «Fakt» deb tuzatildi" + BET, s),
 40: (2, ["51"], "eslash", [], "—", False, [], S, "Hujjat↔sana; distraktorlar Turkmaniston bilan boshqa voqealar sanalari" + BET, s),
 41: (2, ["21", "16"], "eslash", [7], "#046 dagi to‘rt hujjat tartibining qismi — mazmunan takror", False, ["046", "063"], A, "Takror; o‘rniga turli davlatlar bilan bog‘liq voqealarning murakkab xronologiyasi (MS+) yozildi", a),
 42: (3, ["19", "32"], "qo‘llash", [9, 10], "Murakkablik ayirish amali bilan sun’iy oshirilgan; #062 bilan bir xil faktlar", False, ["062"], A, "Arifmetik savol tarixiy fikrlashni tekshirmaydi; o‘rniga 2010 va 2017-yil voqealarini aralashtirgan fikrdagi xatoni topish savoli yozildi", a),
 43: (1, ["19"], "qo‘llash", [9, 10, 12], "«Masala»: barcha ma’lumot savolda berilgan, yechim faqat foiz hisobi", False, ["044", "061"], A, "Tarixiy bilim talab etmaydi; o‘rniga 2002-yilgi bitim zarurati haqidagi sabab-oqibat savoli yozildi", a),
 44: (1, ["19"], "qo‘llash", [9, 10, 12], "«Masala»: faqat 2440 × 0,96 hisobi", False, ["043", "061"], A, "Tarixiy bilim talab etmaydi; o‘rniga Toshkentda o‘tgan voqealarni ajratish savoli yozildi", a),
 45: (3, ["06", "07", "08"], "qo‘llash", [4], "Bir distraktor (Qizil O‘rda – Nukus – Nukus – Doshhovuz – Ashxobod) ham to‘g‘ri bo‘lishi mumkin: Doshhovuz va ikkinchi Nukus uchrashuvi ikkalasi 1995-yilda", False, [], M, "Darslikda ikkala uchrashuv ham 1995-yil deb berilgan, yil ichidagi tartib ko‘rsatilmagan; shubhali distraktor aniq noto‘g‘ri tartib bilan almashtirildi", t),
 46: (3, ["14", "16", "18", "21"], "qo‘llash", [], "—", False, ["041", "063"], S, "To‘rt hujjatni xronologik tartiblash; #041 va #063 takrorlari almashtirildi" + BET, s),
 47: (3, ["28", "31", "32", "34"], "qo‘llash", [5], "To‘g‘ri javob «a – b – c – d» — berilgan tartibning o‘zi, bu ishora bo‘ladi", False, [], T, "Voqealar savolda aralash tartibda berildi, variantlar qayta tuzildi" + BET, t),
 48: (3, ["28", "30"], "tahlil", [5], "To‘g‘ri javob boshqa variantlardan ikki baravar uzun", False, [], T, "Variantlar uzunligi tenglashtirildi" + BET, t),
 49: (3, ["35", "59"], "tushunish", [], "—", False, [], S, "Sabab-oqibat; distraktorlar mavzudagi boshqa voqealar" + BET, s),
 50: (3, ["36"], "tushunish", [7], "#036 bilan aynan bir xil fakt va usul", False, ["036", "065"], A, "Takror; o‘rniga Tojikiston bilan munosabatlardagi sabab–jarayon–natija zanjiri (MS+) yozildi", a),
 51: (3, ["38", "21", "51"], "tahlil", [], "—", False, ["079"], S, "Hujjatlar to‘plamini boshqa davlatlar bilan tuzilgan hujjatlardan ajratish" + BET, s),
 52: (3, ["42", "40"], "qo‘llash", [1, 4], "Darslikka ko‘ra madaniyat kunlari «may boshida», Ar-Riyod uchrashuvi «may oyida» — tartibni aniqlab bo‘lmaydi, ikki variant to‘g‘ri bo‘lishi mumkin", True, ["078"], M, "Darslikda aniq kun yo‘q, kalit isbotlanmaydi; savol 2017-yildagi Tojikiston bilan «ilk bor» voqealardan xulosa chiqarish savoli bilan almashtirildi", a),
 53: (2, ["41"], "qo‘llash", [9, 10], "2017 − 25 ayirish; tarixiy bilim talab etilmaydi; #085 bilan takror", False, ["085"], A, "Arifmetik savol; o‘rniga «sammit» tushunchasini 2017-yildagi uchrashuvlarga qo‘llash savoli yozildi", a),
 54: (2, ["33"], "qo‘llash", [9, 10], "2017 − 7 ayirish; tarixiy bilim talab etilmaydi; #084 bilan takror", False, ["084"], A, "Arifmetik savol; o‘rniga chegara postlari haqidagi darslik parchasini tahlil qilish savoli yozildi", a),
 55: (3, ["43", "44", "51", "55"], "qo‘llash", [], "—", False, ["064"], S, "Turkmaniston bilan shartnomalar tadrijini tartiblash" + BET, s),
 56: (1, ["45", "50"], "qo‘llash", [9, 10, 12], "«Masala»: 11 + 2; tarixiy fikrlash talab etilmaydi", False, [], A, "Arifmetik savol; o‘rniga 2017-yildagi ikki tashrif va ilk rasmiy tashrifni bog‘lash savoli yozildi", a),
 57: (2, ["44", "07"], "eslash", [6], "Joy va sanani eslash — 3-daraja talabiga javob bermaydi", False, ["089"], D, "Mazmun saqlanib 2-darajaga (sana↔joy↔hujjat bog‘lanishi) ko‘chirildi; #089 takrori almashtirildi" + BET, k),
 58: (1, ["25", "48"], "eslash", [6, 7], "Ikki raqamni eslash; #012 va #070 bilan takror", False, ["012", "070"], A, "Takror va daraja mos emas; o‘rniga Qozog‘iston bilan munosabatlar tadriji bo‘yicha ko‘p faktli xulosa (MS+) yozildi", a),
 59: (3, ["51", "52"], "tushunish", [], "—", False, ["088"], S, "Ikki elementni bog‘laydi; #088 takrori almashtirildi" + BET, s),
 60: (2, ["32", "34"], "eslash", [7], "#077 bilan bir xil faktlar (Qirg‘iziston bilan 2017-yilgi ikki tashrif oylari)", False, ["077"], A, "Takror; o‘rniga 2017-yil sentabrdagi turli davlatlar bilan voqealarni bog‘lash savoli yozildi", a),
 61: (2, ["19"], "qo‘llash", [7, 9, 10], "«Masala» (2440 km ning 4 %), #043 takrori", False, ["043", "044"], A, "Arifmetik savol va takror; o‘rniga asosiy do‘stlik shartnomalari imzolangan sharoitlarni taqqoslash (MS+) yozildi", a),
 62: (3, ["19", "32", "18"], "tushunish", [6], "Ikki chegara bitimini taqqoslash — 3-daraja", False, ["042"], D, "4-darajadan 3-darajaga ko‘chirildi" + BET, k),
 63: (3, ["14", "16", "18", "21"], "qo‘llash", [7], "#046 bilan aynan bir xil to‘rt hujjat tartibi", False, ["046", "041"], A, "Takror; o‘rniga 2017-yildagi Qozog‘iston bilan bog‘liq tashriflarni farqlash savoli yozildi", a),
 64: (3, ["43", "44", "51"], "qo‘llash", [7], "#055 bilan bir xil (Turkmaniston shartnomalari tartibi)", False, ["055"], A, "Takror; o‘rniga Turkmaniston bilan munosabatlar tavsifi asosida davlatni aniqlash savoli yozildi", a),
 65: (2, ["36"], "tushunish", [6, 7], "#036 bilan bir xil fakt va usul", False, ["036", "050"], A, "Takror; o‘rniga mavzudagi raqamlar va ularning ma’nosini moslashtirish savoli yozildi", a),
 66: (3, ["52", "40"], "tushunish", [3, 6], "Savol matni javobni ochib qo‘yadi («martda Turkmanistonga, mayda Ar-Riyodga bordi»); tur «Tushuncha» noto‘g‘ri", False, [], D, "Ishora olib tashlandi, tur tuzatildi, 3-darajaga ko‘chirildi" + BET, k),
 67: (4, ["06", "07", "08"], "tahlil", [], "—", False, [], S, "Shaharlar → davlatlar → istisno: ikki fikrlash amali" + BET, s),
 68: (4, ["15", "30"], "tahlil", [], "—", False, [], S, "Ikki davlat bilan bir xil mazmundagi shartnomalarni bog‘lash" + BET, s),
 69: (2, ["29", "28"], "tushunish", [6, 7], "#033 bilan aynan bir xil (Bayonot maqsadi)", False, ["033"], A, "Takror; o‘rniga O‘sh Bayonoti matnidan parcha asosida hujjatni aniqlash (MS+, manba) yozildi", a),
 70: (2, ["25", "48"], "eslash", [6, 7], "#058 va #012 bilan takror (diaspora raqamlari)", False, ["058", "012"], A, "Takror; o‘rniga turkman madaniyat markazi haqidagi parcha tahlili (MS+, manba) yozildi", a),
 71: (2, ["26"], "eslash", [6, 7], "#031 bilan takror; faqat yillarni almashtirgan distraktorlar", False, ["031"], A, "Takror; o‘rniga 2017-yilgi tashriflar jadvalidagi xatoni topish savoli yozildi", a),
 72: (1, ["12"], "eslash", [6], "Anjuman nomini eslash — 4-daraja emas", False, [], A, "Faqat eslash; daraja balansi uchun o‘rniga Qirg‘iziston haqidagi fikrlardagi xatolarni topish (MS+) yozildi; anjuman nomi 4-darajadagi taqqoslash savolida tekshiriladi", a),
 73: (4, ["23", "24"], "tahlil", [], "—", False, [], S, "Ikki tashrifning yo‘nalishi, oyi va sababini farqlash" + BET, s),
 74: (2, ["53", "19"], "qo‘llash", [3, 6], "Savolda atamaning ta’rifi to‘liq berilgan — javob matndan topiladi; 4-daraja emas", False, ["009"], D, "Ta’rif olib tashlandi, atamani vaziyatga qo‘llash sifatida 2-darajaga ko‘chirildi" + BET, k),
 75: (4, ["20", "17", "58"], "tahlil", [], "—", False, ["093"], S, "Chegara masalasining huquqiy yakunini aniqlash" + BET, s),
 76: (3, ["02", "05", "01"], "tushunish", [6], "Ikki elementni bog‘laydi, lekin 4-daraja talabiga yetmaydi", False, [], D, "3-darajaga ko‘chirildi" + BET, k),
 77: (3, ["32", "34"], "tushunish", [6], "Ikki tashrifni farqlash — 3-daraja", False, ["060"], D, "3-darajaga ko‘chirildi" + BET, k),
 78: (4, ["41", "42", "40"], "tahlil", [], "—", False, ["052"], S, "To‘rt voqeani oylar bo‘yicha guruhlash" + BET, s),
 79: (2, ["38", "37"], "eslash", [6], "Hujjatlar mazmunini tanish — 4-daraja emas", False, ["051"], D, "2-darajaga ko‘chirildi" + BET, k),
 80: (3, ["45", "46", "48"], "tushunish", [6], "Raqamlarni farqlash — 3-daraja", False, [], D, "3-darajaga ko‘chirildi" + BET, k),
 81: (3, ["06", "07", "08"], "qo‘llash", [6], "Faqat eslash bilan yechiladi — 5-daraja emas", False, [], D, "Uchrashuvlar ro‘yxatini tiklash talab etiladi — 3-darajaga ko‘chirildi" + BET, k),
 82: (4, ["43", "14", "27"], "tahlil", [6], "Ko‘p faktli moslashtirish, lekin MS+ darajasidagi xulosa talab etilmaydi", False, [], D, "4-darajaga ko‘chirildi" + BET, k),
 83: (3, ["54", "17", "05", "23"], "qo‘llash", [6], "Tushunchani qo‘llash; ko‘rgazma distraktori oson ajraladi — 5-daraja emas", False, [], D, "3-darajaga ko‘chirildi" + BET, k),
 84: (3, ["33", "31"], "qo‘llash", [6], "Hisob + bitta fakt — 5-daraja emas", False, ["054"], D, "3-darajaga ko‘chirildi; savol sabab bog‘lanishini da’vo qilmaydi, faqat yilni aniqlaydi" + BET, k),
 85: (3, ["41", "35"], "qo‘llash", [6], "Hisob + bitta fakt — 5-daraja emas", False, ["053"], D, "3-darajaga ko‘chirildi" + BET, k),
 86: (4, ["18", "47", "17", "20"], "tahlil", [6], "Turli davlatlar voqealarini yil bo‘yicha ajratish — 4-daraja", False, [], D, "4-darajaga ko‘chirildi" + BET, k),
 87: (2, ["11"], "eslash", [6, 7], "#026 ning teskari takrori; faqat eslash", False, ["026"], A, "Takror; o‘rniga 2017-yilgi yangi davr oqibatlarini ajratish (MS+, sabab-oqibat) yozildi", a),
 88: (3, ["51", "52"], "tushunish", [6, 7], "#059 bilan aynan bir xil faktlar", False, ["059"], A, "Takror; o‘rniga Chorjo‘y muzokaralari haqidagi matndagi xatoni topish (MS+, ziddiyat) yozildi", a),
 89: (2, ["44"], "eslash", [6, 7], "#057 bilan takror; faqat eslash", False, ["057"], A, "Takror; o‘rniga 1990-yillarda Turkmaniston va Tojikiston bilan munosabatlarni taqqoslash savoli yozildi", a),
 90: (3, ["49", "28", "32", "51"], "tushunish", [4], "«A. Akayev – 1993-yilda O‘shda Bayonot» distraktori tarixan to‘g‘ri bo‘lishi mumkin (Bayonot ikki davlat o‘rtasida imzolangan)", False, [], M, "Darslikda Bayonotni kim imzolagani ko‘rsatilmagan, A. Akayev o‘sha yillarda Qirg‘iziston Prezidenti edi — distraktor aniq noto‘g‘ri juftlik bilan almashtirildi, 3-darajaga ko‘chirildi", k),
 91: (5, ["57", "44", "37", "14", "27", "28"], "tahlil", [], "—", False, [], S, "Tashrif turlarini nozik farqlash — ko‘p faktli MS+" + BET, s),
 92: (4, ["05", "07", "08"], "tahlil", [6], "Mulohazalarni baholash — 4-daraja", False, [], D, "4-darajaga ko‘chirildi" + BET, k),
 93: (5, ["58", "17", "18", "20"], "tahlil", [], "—", False, ["075"], S, "Chegara masalasining bosqichlari, joyi va tartibi" + BET, s),
 94: (5, ["22", "49", "21", "51"], "tahlil", [], "—", False, [], S, "Bir yilga tegishli voqealarni turli davlatlar kesimida ajratish" + BET, s),
 95: (4, ["14", "06", "28", "04"], "tahlil", [6], "Xronologik istisno — 4-daraja", False, [], D, "4-darajaga ko‘chirildi" + BET, k),
 96: (5, ["39", "35", "38", "16"], "tahlil", [], "—", False, [], S, "Yo‘nalishi almashtirilgan mulohaza tuzog‘i — ziddiyatni topish" + BET, s),
 97: (2, ["01"], "eslash", [2, 8, 12], "Tashqi siyosat tamoyillari oldingi mavzuga tegishli", False, ["021", "022"], A, "Mavzu doirasidan tashqari; o‘rniga 1993-yilgi Toshkent uchrashuvi va 2017-yilgi Samarqand anjumanini taqqoslash savoli yozildi", a),
 98: (4, ["55", "21", "51"], "tahlil", [6], "Ikki davlat va yillarni moslashtirish — 4-daraja", False, [], D, "4-darajaga ko‘chirildi" + BET, k),
 99: (2, ["09"], "tushunish", [6, 7], "#025 bilan aynan bir xil fakt", False, ["025"], A, "Takror; o‘rniga Ashxobod majlisi haqidagi parcha tahlili (MS+, manba) yozildi", a),
 100: (1, ["05"], "eslash", [6, 7], "#002 va #023 bilan takror; faqat eslash", False, ["002", "023"], A, "Takror; o‘rniga 1993 va 2017-yil tashabbuslarini taqqoslash (3-daraja) yozildi", a),
}

def b(x): return f"E19-{x}"
def bet(be):
    bs = []
    for x in be:
        for p in xar[b(x)]["bet"].replace("–", "-").split("-"):
            bs.append(int(p))
    lo, hi = min(bs), max(bs)
    return f"{lo}" if lo == hi else f"{lo}–{hi}"

out = []
for q in asl:
    n = int(q["asl_id"].split("#")[1])
    hd, be, kog, mez, muammo, fx, tk, qar, sab, hol = R[n]
    be = [b(x) for x in be]
    if hd == 3 and kog in ("eslash", "tushunish"): kog = "qo‘llash"
    if hd >= 4 and kog in ("eslash", "tushunish", "qo‘llash"): kog = "tahlil"
    out.append({"asl_id": q["asl_id"], "eski_daraja": q["daraja"], "haqiqiy_daraja": hd,
                "bilim_elementi": f"{be[0]} — {xar[be[0]]['nom']}", "be_idlar": be,
                "kognitiv_haqiqiy": kog, "buzilgan_mezonlar": mez, "muammo": muammo, "fakt_xato": fx,
                "takror_bilan": [f"trd_11_019#{x}" for x in tk], "qaror": qar, "sabab": sab,
                "manba": bet([x[4:] for x in be]) + "-bet", "yakuniy_holat": hol})
json.dump(out, open(f"{P}/audit.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
import collections
print(len(out), collections.Counter(a["qaror"] for a in out), collections.Counter(a["yakuniy_holat"] for a in out))
