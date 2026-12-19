# Saqlangan / tahrirlangan / ko‘chirilgan asl savollar
import json
P = "/opt/claude-navbat/ish/5/ish_mat/16/"
asl = {int(t["asl_id"].split("#")[1]): t for t in json.load(open(P + "asl.json"))["testlar"]}
# n: (daraja, tur, ms, kognitiv, be, bet, distraktor_izoh, yangi_izoh|None, tahrirlar)
K = {
1: (1, "Fakt", None, "eslash", [2], "95", "1992-yilda Sharof Rashidovning 75 yilligi, 1994-yilda Ulug‘bek yili, 1996-yilda Amir Temur yili nishonlangan.", None, {}),
2: (1, "Fakt", None, "eslash", [5], "95", "1991-yil — Navoiy yubileyi, 1996-yil — Amir Temur yili, 1998-yil — Ahmad al-Farg‘oniy yubileyi yili.", None, {}),
3: (1, "Fakt", None, "eslash", [6], "95", "Moskva, Jeneva va Nyu-York darslikda Ulug‘bek yubileyi bilan bog‘lanmagan; YuNESKO qarorgohi Parijda joylashgan.", "Darslikka ko‘ra, Ulug‘bek tavalludining 600 yilligi O‘zbekistonda va jahon miqyosida, xususan, YuNESKO qarorgohi Parijda keng nishonlangan.", {}),
4: (1, "Fakt", None, "eslash", [7], "95", "Ulug‘bekning 600 yilligi 1994-yilda, Navoiyning 550 yilligi 1991-yilda nishonlangan; Bahouddin Naqshbandiy yubileyi 675 yillik bo‘lgan.",
    "Darslikka ko‘ra, 1996-yil Amir Temur tavalludining 660 yilligi keng nishonlandi va Prezident farmoni bilan bu yil «Amir Temur yili» deb ataldi.",
    {"savol": "1996-yil qaysi buyuk ajdod tavalludining 660 yilligi keng miqyosda nishonlandi?"}),
5: (1, "Fakt", None, "eslash", [10], "96", "1996-yilda haykallar Samarqand va Shahrisabzda ochilgan; 1994 va 1991-yillar — Ulug‘bek va Navoiy yubileylari yillari.", None, {}),
6: (1, "Fakt", None, "eslash", [11], "96", "Toshkentda haykal 1993-yilda ochilgan, lekin orden bilan mukofotlangani aytilmagan; Buxoro, Xiva va Qarshi «Amir Temur» ordeni bilan bog‘lanmagan.", None, {}),
7: (1, "Fakt", None, "eslash", [12], "96", "Xorazmda Ogahiy, Nukusda Ajiniyoz yubileyi o‘tgan; Termiz o‘zining 2500 yillik yubileyini nishonlagan.", None, {}),
8: (1, "Fakt", None, "eslash", [15], "96", "920 — Mahmud Zamaxshariy, 600 — Xoja Ahror Valiy, 675 — Bahouddin Naqshbandiy yubileylari.", None, {}),
9: (1, "Fakt", None, "eslash", [25], "96", "Muhammad Yusuf — Andijonda, Abdulla Oripov — Qashqadaryoda, Erkin Vohidov — Farg‘onada e’zozlangan.", None, {}),
10: (1, "Fakt", None, "eslash", [27], "97", "Is’hoqxon Ibrat, Komiljon Otaniyozov, Muhammad Yusuf, Ibroyim Yusupov, Erkin Vohidov va Abdulla Oripov xotirasi boshqa hududlarda — Namangan, Xorazm, Andijon, Qoraqalpog‘iston, Farg‘ona va Qashqadaryoda abadiylashtirilgan.",
    "Darslikka ko‘ra, Jizzax shahrida Hamid Olimjon va Zulfiya xotirasiga bag‘ishlab barpo etilgan yodgorlik majmuasi ochilgan.",
    {"savol": "Jizzax shahrida qaysi ikki ijodkor xotirasiga bag‘ishlangan yodgorlik majmuasi ochildi?",
     "A": "Is’hoqxon Ibrat va Komiljon Otaniyozov", "C": "Muhammad Yusuf va Ibroyim Yusupov"}),
11: (1, "Fakt", None, "eslash", [29], "97", "Toshkent, Qarshi va Samarqandda Islom Karimov haykallari o‘rnatilgan; Rashidov 100 yilligi tadbiri Jizzaxda bo‘lgan.", None, {}),
12: (1, "Fakt", None, "eslash", [31], "97", "2017-yil — 100 yillik, 2016-yil — Jizzax tumaniga nom berilishi; 1999-yil Rashidov xotirasi bilan bog‘lanmagan.", None, {}),
13: (1, "Fakt", None, "eslash", [34], "97", "Jizzax, Andijon va Namanganda Islom Karimov haykali o‘rnatilgani darslikda qayd etilmagan; Qarshi — u birinchi rahbar bo‘lib ishlagan Qashqadaryo viloyatining shahri.", None, {}),
14: (1, "Fakt", None, "eslash", [36], "98", "2018-yil 24-mart — Samarqanddagi xalqaro konferensiya, 2017-yil 25-yanvar — xotirani abadiylashtirish qarori, 2-sentabr — xotira kuni.", None, {}),
15: (1, "Fakt", None, "eslash", [38], "98", "2001-yildan 31-avgust, 2017-yildan 2-sentabr xotira kuni; 1991-yildan Navro‘z umumxalq bayrami nishonlanadi.", None, {}),
16: (1, "Fakt", None, "eslash", [40], "98", "Amir Temur, Navoiy va Rashidov yubileylari nishonlangan, ammo rasmiy xotira kuni sifatida 2-sentabr faqat Islom Karimovga bag‘ishlangan.", None, {}),
17: (1, "Fakt", None, "eslash", [41], "98", "9-may — Xotira va qadrlash kuni, 2-iyun — 1990-yilgi haj farmoni sanasi; 1-sentabr bu mavzuda bayram sifatida tilga olinmagan.", None, {}),
18: (1, "Fakt", None, "eslash", [44], "99", "1990-yil — haj farmoni, 1991-yil — Navro‘zning tiklanishi, 2004-yil — Qur’onning izohli nashri.", None, {}),
19: (1, "Fakt", None, "eslash", [52], "99", "Darslikda 2016-yilda YuNESKO ro‘yxatiga faqat o‘zbek palovi kiritilgani qayd etilgan; boshqa variantlar bu ma’lumot bilan bog‘lanmagan.", None, {}),
20: (1, "Fakt", None, "eslash", [58], "101", "Milliy g‘oya va mafkura markazi hamda Ma’naviyat targ‘ibot markazi 2006-yilda tuzilib, 2017-yilda birlashtirilgan; jamoatchilik markazi 1994-yilda tuzilgan.", None, {}),
# ---- 2-daraja
22: (2, "Fakt", None, "tushunish", [4, 2], "95", "Bog‘ga Ulug‘bek yoki Amir Temur haykali o‘rnatilmagan; «Madaniyat bog‘i» nomi darslikda yo‘q — bog‘ Alisher Navoiy nomidagi O‘zbekiston Milliy bog‘i deb atalgan.",
    "Darslikka ko‘ra, 1991-yilda Navoiy tavalludining 550 yilligi munosabati bilan uning haykali Toshkentning Komsomol ko‘li deb nomlangan istirohat bog‘iga o‘rnatilgan va bog‘ Alisher Navoiy nomidagi O‘zbekiston Milliy bog‘i deb ataladigan bo‘lgan.",
    {"savol": "1991-yilda Navoiy yubileyi munosabati bilan Toshkentdagi Komsomol ko‘li istirohat bog‘iga nima o‘rnatildi va bog‘ qanday nom oldi?", "A": "Navoiy haykali; Alisher Navoiy nomidagi Madaniyat bog‘i", "C": "Ulug‘bek haykali; Mirzo Ulug‘bek nomidagi O‘zbekiston Milliy bog‘i",
     "D": "Temur haykali; Amir Temur nomidagi O‘zbekiston Milliy bog‘i"}),
32: (2, "Fakt", None, "tushunish", [25], "96", "Muhammad Yusuf — Andijonda, Abdulla Oripov — Qashqadaryoda, Ibroyim Yusupov — Qoraqalpog‘istonda e’zozlangan.", None, {}),
33: (2, "Taqqoslash", None, "tushunish", [26], "96", "Farg‘onada Erkin Vohidov, Namanganda Is’hoqxon Ibrat, Xorazmda Komiljon Otaniyozov xotirasi abadiylashtirilgan; «Andijon va Qashqadaryo» juftligida tartib teskari berilgan.", None, {}),
36: (2, "Fakt", None, "tushunish", [39], "98", "21-mart — Navro‘z, 2-sentabr — Islom Karimov xotirasi kuni (2017-yildan), 9-may — Xotira va qadrlash kuni (1999-yildan).", None, {}),
39: (2, "Fakt", None, "tushunish", [55], "101", "Respublika Ma’naviyat va ma’rifat markazi 2017-yilda shu ikki markaz negizida tuzilgan; «Ma’naviyat va ma’rifat» jamoatchilik markazi 1994-yilda tashkil etilgan.",
    "Darslikka ko‘ra, 2006-yil 25-avgustdagi qaror bilan Respublika Ma’naviyat va ma’rifat kengashi tarkibida ikki markaz — Respublika Ma’naviyat targ‘ibot markazi va Milliy g‘oya va mafkura ilmiy-amaliy markazi tashkil etilgan; 2017-yilda ular birlashtirilgan.",
    {"savol": "Respublika Ma’naviyat va ma’rifat kengashi tarkibida 2006-yil 25-avgustdagi qaror bilan tuzilgan ikki markaz qaysi javobda to‘g‘ri ko‘rsatilgan?", "A": "Ma’naviyat targ‘ibot markazi hamda Milliy g‘oya va mafkura ilmiy-amaliy markazi",
     "B": "Ma’naviyat va ma’rifat markazi hamda Milliy g‘oya va mafkura ilmiy-amaliy markazi",
     "C": "«Ma’naviyat va ma’rifat» jamoatchilik markazi hamda Ma’naviyat targ‘ibot markazi",
     "D": "Milliy g‘oya va mafkura markazi hamda «Ma’naviyat va ma’rifat» jamoatchilik markazi"}),
42: (2, "Taqqoslash", None, "tushunish", [48, 49], "99–100", "Ikki tarjimonning nomini almashtirish — asosiy tuzoq; 1990-yil haj farmoni yili, 2001-yil esa Qur’on nashrlari bilan bog‘lanmagan.",
    "Darslikka ko‘ra, Qur’on ilk bor 1992-yilda Alouddin Mansur tomonidan o‘zbek tiliga tarjima qilingan; 2004-yilda Toshkent Islom universitetida shayx Abdulaziz Mansur tarjimasida izohli nashr chop etilgan.",
    {"D": "1992-yil – Alouddin Mansur; 2004-yil – Abdulaziz Mansur"}),
44: (2, "Taqqoslash", None, "tushunish", [56, 59], "101", "Hokimlar 2006-yilda viloyat hududiy kengashlariga raislik qilgan, Respublika kengashiga emas; Oliy Majlis Raisi darslikda Kengash bilan bog‘lanmagan.", None, {}),
45: (2, "Xronologiya", None, "tushunish", [38, 39, 40], "98", "Sanalarni taqvimdagi tartibi (may, avgust, sentabr) bilan emas, joriy etilgan yili bilan solishtirish kerak: 1999, 2001, 2017.", None, {}),
50: (2, "Taqqoslash", None, "tushunish", [50], "100", "7200 — 2017-yildan belgilangan haj kvotasi; 500 va «30–40 kishi» darslikda yo‘q.", None, {}),
51: (2, "Fakt", None, "eslash", [51], "100", "Kvota kamaytirilmagan, ko‘paytirilgan; 5000 — 2016-yilgacha har yili hoji bo‘lganlar soni; 3200 darslikda yo‘q.", None, {}),
52: (2, "Fakt", None, "eslash", [46], "99", "Buxoriy kitoblari bir yoki uch jildli emas, to‘rt jildli; Termiziyniki ikki emas, bir jildli.", None, {}),
53: (2, "Taqqoslash", None, "tushunish", [19, 22], "100", "Shahrisabz va Samarqand yubiley yoshlari yaqin (2700 va 2750) bo‘lgani uchun almashtirib yuborish oson; 2200 — Toshkentniki.", None, {}),
54: (2, "Taqqoslash", None, "tushunish", [21, 22], "100", "Qarshi 2700 yilligini 2007-yilda emas, 2006-yilda nishonlagan; 2009-yil — Toshkent yubileyi yili; yubiley yoshlarini almashtirish ham xato.", None, {}),
55: (2, "Taqqoslash", None, "tushunish", [18, 23], "100", "2002-yilda Termiz, 2007-yilda Samarqand yubileyi o‘tgan; Xiva va Buxoro 2700 yoki 2200 yillik emas, 2500 yillik.", None, {}),
56: (2, "Fakt", None, "tushunish", [20], "100", "2002-yilda Termiz va Shahrisabz, 2006-yilda Qarshi yubileyi o‘tgan; «Amir Temur» ordeni 1996-yilda Samarqand va Shahrisabzga berilgan.", None,
    {"A": "2002-yil, 70 yillik, «Do‘stlik» ordeni"}),
57: (2, "Xronologiya", None, "tushunish", [42, 44], "99", "Haj farmoni mustaqillikdan oldin — 1990-yilda, hayitlar farmoni 1992-yilda; sanalarni almashtirish yoki 1991-yilni qo‘yish xato.", None, {}),
58: (2, "Taqqoslash", None, "tushunish", [35], "98", "Maqbara Samarqandda, ilmiy-ma’rifiy majmua Toshkentdagi Oqsaroy qarorgohida; Qarshida Karimov haykali o‘rnatilgan.", None, {}),
74: (2, "Tushuncha", None, "eslash", [16], "100", "Zamaxshariy, Moturidiy va G‘ijduvoniy yubileylari ham nishonlangan, lekin «hijriy sana bo‘yicha» deb faqat Marg‘inoniy yubileyi ko‘rsatilgan.", None, {}),
92: (2, "Fakt", None, "eslash", [45], "99", "«Hidoyat» — jurnal, «Islom nuri» — haftanoma; nomlarni yoki nashr turini almashtirish — asosiy tuzoq.", None, {}),
100: (2, "Fakt", None, "eslash", [41], "98", "1990-yilda haj farmoni, 1992-yilda hayitlar farmoni chiqqan; Navro‘z hukumat qarori bilan emas, Prezident farmoni bilan tiklangan.", None, {}),
# ---- 3-daraja
43: (3, "Taqqoslash", None, "tahlil", [60, 55, 58], "101", "2006-yilda bitta emas, ikki markaz tuzilgan; 2017-yilda markazlar tugatilmagan va bo‘linmagan, birlashtirilgan; Bosh vazirga bo‘ysundirish haqida gap yo‘q — 2017-yildan Kengashga Prezident raislik qiladi.", None, {}),
47: (3, "Xronologiya", None, "tahlil", [42, 41, 44], "98–99", "Haj farmoni (1990) Navro‘zdan (1991) oldin, hayitlar farmoni (1992) eng oxirgi; Navro‘z yoki hayitlarni boshga qo‘yish xato.", None, {}),
48: (3, "Xronologiya", None, "tahlil", [31, 32, 28], "97", "75 yillik (1992) eng birinchi; tumanga nom 2016-yilda, 100 yillik esa 2017-yilda — nom berilishi 100 yillikdan oldin.", None, {}),
62: (3, "Xronologiya", None, "tahlil", [41, 39], "98", "9-may 1999-yildan (8 yil o‘tib), 2-sentabr 2017-yildan joriy etilgan; 21-mart — xotira kuni emas, Navro‘zning o‘zi.", None, {}),
63: (3, "Sabab-oqibat", None, "tahlil", [34, 33], "97", "Oqsaroy qarorgohi Toshkentda; Karimov Samarqandda tug‘ilib o‘sgan va o‘sha yerda dafn etilgan.", None, {}),
64: (3, "Xronologiya", None, "tahlil", [31, 44, 5], "95–99", "Ulug‘bek yili qarori 1994-yilda, haj farmoni 1990-yilda, haj kvotasi 2017-yilda — ularning hech biri 1992-yilga to‘g‘ri kelmaydi.",
    "Sharof Rashidov tavalludining 75 yilligi 1992-yilda keng nishonlangan; xuddi shu yili, 1992-yil 27-martda «Ro‘za hayitini dam olish kuni deb e’lon qilish to‘g‘risida»gi Prezident farmoni qabul qilingan.",
    {"savol": "Sharof Rashidov tavalludining 75 yilligi nishonlangan yili qaysi hujjat qabul qilingan?", "A": "Ulug‘bek yilini e’lon qilish to‘g‘risidagi hukumat qarori"}),
70: (3, "Sabab-oqibat", None, "tushunish", [6, 5], "95", "Muzey Toshkentda qurilgan; darslikda O‘zbekistonning YuNESKOga a’zo bo‘lishi tilga olinmagan; hukumat qarori Ulug‘bek yilini e’lon qilgan, xalqaro e’tirofni emas.", None, {}),
71: (3, "Sabab-oqibat", None, "tushunish", [1, 57], "95–101", "Bog‘ va muzeylarni qayta nomlash yoki YuNESKO talabi darslikda sabab sifatida keltirilmagan; tahlikali vaziyat 2017-yilgi ma’naviyat qaroriga sabab bo‘lgan.", None, {}),
72: (3, "Sabab-oqibat", None, "tushunish", [57, 58], "101", "Targ‘ibot markazi 2006-yilda tuzilgan va 2017-yilda birlashtirilgan, to‘xtatilmagan; hokimlarning bosh tortgani haqida gap yo‘q; jamoatchilik markazi 1994-yilda tuzilgan, tugatilmagan.", None, {}),
76: (3, "Taqqoslash", None, "tushunish", [13, 12], "96", "Ogahiy — Xorazmda (190), Ajiniyoz — Nukusda (175); joy yoki yoshlarni almashtirish xato; Farg‘oniy yubileyi 1998-yilda o‘tgan.", None, {}),
79: (3, "Xronologiya", None, "tahlil", [52, 32, 30], "97–99", "Tuhmat va ta’qiblar Islom Karimov rahbarlikka kelgach to‘xtagan; 100 yillik 2017-yilda, 75 yillik 1992-yilda nishonlangan.", None,
    {"B": "Sharof Rashidovga nisbatan tuhmat va ta’qiblar to‘xtatildi"}),
88: (3, "Xronologiya", None, "tahlil", [5, 54], "95–101", "Milliy g‘oya va mafkura markazi hamda Ma’naviyat targ‘ibot markazi 2006-yilda, Respublika Ma’naviyat va ma’rifat markazi 2017-yilda tuzilgan.", None, {}),
95: (3, "Sabab-oqibat", None, "tahlil", [10, 9, 7], "95–96", "Navoiy nomidagi Milliy bog‘ 1991-yilda nom olgan; Oqsaroy majmuasi va Karimov nomidagi obyektlar 2017-yildan keyingi tadbirlarga tegishli.", None, {}),
96: (3, "Sabab-oqibat", None, "tushunish", [30, 32], "97", "100 yillik qarori, Mirziyoyevning nutqi va tumanga nom berilishi 2016–2017-yillarda — tuhmatlar ancha oldin to‘xtagan.", None, {}),
97: (3, "Fakt", None, "tahlil", [29, 27], "97", "Is’hoqxon Ibrat — Namanganda, Erkin Vohidov — Farg‘onada, Abdulla Oripov — Qashqadaryoda, Muhammad Yusuf — Andijonda e’zozlangan.", None, {}),
98: (3, "Tushuncha", None, "tahlil", [21, 22], "100", "2000 yillik — Marg‘ilon, 2700 yillik — Qarshi, 2750 yillik — Samarqand yubileylari, ya’ni shahar yubileylari.", None, {}),
# ---- 4-daraja
61: (4, "Xronologiya", None, "tahlil", [2, 5, 7, 12], "95–96", "Ulug‘bek yili (1994) Navoiy yubileyidan (1991) keyin; Farg‘oniy yubileyi (1998) eng oxirgi.", None, {}),
68: (4, "Taqqoslash", None, "tahlil", [19, 21, 22, 18], "100", "Termiz 2500, Shahrisabz 2700 yillik; Marg‘ilon 2000, Toshkent 2200 yillik; Samarqand 2750 yillik — bu juftliklarda yubiley yoshlari har xil.", None, {}),
73: (4, "Xronologiya", None, "tahlil", [33, 29, 36], "97–98", "Rashidov tantanalari (2017-yil noyabr) Karimovning 80 yilligidan (2018-yil yanvar) oldin; konferensiya 80 yillikdan keyin, 2018-yil martda bo‘lgan.",
    "Karimov xotirasini abadiylashtirish qarori — 2017-yil 25-yanvar, Rashidov 100 yilligining Jizzaxdagi tantanalari — 2017-yil 6-noyabr, Karimov tavalludining 80 yilligi — 2018-yil 30-yanvar, Samarqanddagi xalqaro konferensiya — 2018-yil 24-mart. Tartib: 2, 4, 3, 1.",
    {"savol": "Voqealarni xronologik tartibda joylashtiring: 1) Samarqandda xalqaro konferensiya; 2) Karimov xotirasini abadiylashtirish qarori; 3) Karimov tavalludining 80 yilligi; 4) Sharof Rashidov 100 yilligining Jizzaxdagi tantanalari."}),
78: (4, "Taqqoslash", None, "tahlil", [42, 51, 44, 48], "99–100", "Kvota 2017-yilda, hayitlar farmoni va Qur’onning o‘zbekcha tarjimasi 1992-yilda — mustaqillikdan keyin.", None, {}),
87: (4, "Xronologiya", None, "tahlil", [17, 20, 21], "100", "Termiz yubileyi 2002-yilda, Ma’mun akademiyasi yubileyi 2006-yilda, Shahrisabzga orden 1996-yilda berilgan.",
    "2003-yilda Abduxoliq G‘ijduvoniy tavalludining 900 yilligi keng nishonlangan, shu yili Nukusning 70 yilligi nishonlanib, shahar «Do‘stlik» ordeni bilan mukofotlangan. Boshqa juftliklarda bitta voqea boshqa yilga tegishli.",
    {"C": "Ma’mun akademiyasining 1000 yilligi va Nukusning «Do‘stlik» ordeni bilan taqdirlanishi"}),
94: (4, "Taqqoslash", None, "tahlil", [3, 4, 8, 7], "95", "Bog‘dagi haykal, Adabiyot institutiga nom berilishi va Davlat mukofotining ta’sis etilishi — 1991-yilgi Navoiy yubileyi tadbirlari.", None, {}),
}
# yakuniy holat audit.json dan olinadi
au = {a["asl_id"]: a for a in json.load(open(P + "audit.json"))}
xa = {e["id"]: e["nom"] for e in json.load(open(P + "xarita.json"))["elementlar"]}


def chiq():
    res = []
    for n, (d, tur, ms, kog, be, bet, dz, iz, ed) in K.items():
        t = dict(asl[n]); aid = t["asl_id"]
        for k, v in ed.items():
            t[k] = v
        bes = [f"E16-{i:02d}" for i in be]
        r = {"daraja": d, "tur": tur, "ms_turi": ms, "savol": t["savol"], "A": t["A"], "B": t["B"], "C": t["C"], "D": t["D"],
             "kalit": t["kalit"], "izoh": iz or t["izoh"], "distraktor_izoh": dz,
             "bilim_elementi": f"{bes[0]} — {xa[bes[0]]}", "be_idlar": bes, "kognitiv": kog, "manba_bet": bet,
             "audit_holati": au[aid]["yakuniy_holat"], "asl_id": aid}
        res.append(r)
    return res


if __name__ == "__main__":
    import collections
    r = chiq(); print(len(r), collections.Counter(x["daraja"] for x in r))
