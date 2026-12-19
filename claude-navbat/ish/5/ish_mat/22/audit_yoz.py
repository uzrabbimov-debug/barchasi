# 22-mavzu: audit.json — 100 ta asl savol auditi
import json
D = "/opt/claude-navbat/ish/5/ish_mat/22"
asl = {t["asl_id"]: t for t in json.load(open(f"{D}/asl.json", encoding="utf-8"))["testlar"]}
xar = json.load(open(f"{D}/xarita.json", encoding="utf-8"))
NOM = {e["id"]: e["nom"] for e in xar["elementlar"]}
BET = {e["id"]: e["bet"] for e in xar["elementlar"]}
yak = {t["asl_id"]: t for t in json.load(open(f"{D}/yakuniy_xom.json", encoding="utf-8"))}
S, T, K, M, AL = "SAQLASH", "TAHRIRLASH", "DARAJANI O‘ZGARTIRISH", "MANBA BILAN TEKSHIRISH", "ALMASHTIRISH"
MAS = "«Masala» savoli: tarixiy bilim emas, arifmetika (yillar yoki raqamlar farqi) tekshiriladi"
BET_OK = "Sifatli; manba_bet darslikdagi [bet] belgisiga moslandi."
# n: (haqiqiy, be, kognitiv, mezonlar, muammo, fakt_xato, takror, qaror, sabab)
R = {
1: (1, [1], "eslash", [], "—", False, [57], S, "Sana eslash, distraktorlar mavzudagi boshqa sanalar; manba_bet 128→129."),
2: (1, [3], "eslash", [], "—", False, [84], S, "Bitta element, sifatli; manba_bet 128→129."),
3: (1, [5], "eslash", [], "—", False, [], S, "Sifatli; manba_bet 128→129."),
4: (1, [8], "eslash", [], "—", False, [82], S, BET_OK),
5: (1, [9], "eslash", [], "—", False, [82], S, BET_OK),
6: (1, [10], "eslash", [], "—", False, [77], S, "Sana eslash; #077 boshqa jihatni (organ) so‘raydi. manba_bet 129→130."),
7: (1, [12], "eslash", [], "—", False, [55], S, "Sifatli; ism darslikda «Kofe Anan» — ziddiyat xaritada qayd etildi."),
8: (1, [13], "eslash", [], "—", False, [72], S, BET_OK),
9: (1, [17], "eslash", [], "—", False, [], S, BET_OK),
10: (1, [22], "eslash", [], "—", False, [], S, BET_OK),
11: (1, [21], "eslash", [], "—", False, [97], S, BET_OK),
12: (1, [25], "eslash", [], "—", False, [86], S, BET_OK),
13: (1, [27], "eslash", [], "—", False, [], S, BET_OK),
14: (1, [30], "eslash", [], "—", False, [], S, "Sifatli; manba_bet 133→132."),
15: (1, [33], "eslash", [5], "To‘g‘ri javob boshqa variantlardan ancha uzun va batafsil", False, [69], T, "Variantlar uzunligi tenglashtirildi, savol aniqlashtirildi; #069 takrori almashtirildi."),
16: (1, [34], "eslash", [], "—", False, [], S, "Sifatli; manba_bet 134→133."),
17: (1, [36], "eslash", [], "—", False, [92], S, "Sifatli; manba_bet 134→133."),
18: (1, [44], "eslash", [], "—", False, [47, 74], S, BET_OK),
19: (1, [54], "eslash", [5], "To‘g‘ri javob boshqa variantlardan sezilarli uzun", False, [99], T, "Distraktorlar uzunligi va shakli tenglashtirildi; manba_bet 135."),
20: (1, [49], "eslash", [], "—", False, [], S, "Raqam eslash; darslikdagi 350 m saqlandi (ziddiyat xaritada); manba_bet 135→134."),
21: (2, [4, 3], "tushunish", [], "—", False, [67], S, "Sessiya ↔ taklif bog‘lanishi, 2-daraja uchun mos; manba_bet 128→129."),
22: (2, [4], "tushunish", [], "—", False, [83], S, "Sifatli; manba_bet 128→129."),
23: (2, [6], "tushunish", [], "—", False, [98], S, "Sifatli; manba_bet 128→129."),
24: (2, [7], "tushunish", [], "—", False, [64], S, "Sifatli; «Sabab-oqibat» turi «Fakt» ga to‘g‘rilandi."),
25: (2, [9], "tushunish", [5], "To‘g‘ri javob eng uzun variant bo‘lib ajralib turadi", False, [], T, "Variantlar uzunligi tenglashtirildi, savolda shaxs va voqea aniq ko‘rsatildi; manba_bet 129–130."),
26: (1, [16], "eslash", [9, 10, 6], MAS, False, [41, 84], AL, "Arifmetika; o‘rniga xavfsizlik va madaniy tashabbuslarni ajratish (4-daraja) savoli yozildi."),
27: (2, [18], "tushunish", [], "—", False, [60, 88], S, BET_OK),
28: (1, [15], "eslash", [3, 5, 9], "Barcha variantlar a’zolik ro‘yxatidan; javob tashkilot nomidagi «bolalar» so‘zidan topiladi, tarixiy bilim talab etilmaydi; «Darslikda» so‘zi", False, [52, 81], AL, "O‘rniga 2010-yil voqealarini bir-biridan farqlovchi 5-daraja xronologik savol yozildi."),
29: (1, [20], "eslash", [7], "#073 bilan bir raqamni bir xil usulda so‘raydi", False, [73], AL, "Takror; o‘rniga BMT va YuNESKO voqealarini bitta vaqt chizig‘iga joylovchi 5-daraja xronologik savol yozildi."),
30: (2, [23, 22], "tushunish", [], "—", False, [], S, BET_OK),
31: (2, [26], "tushunish", [], "—", False, [], S, BET_OK),
32: (2, [28], "tushunish", [], "—", False, [], S, BET_OK),
33: (1, [24], "eslash", [1, 5, 12], "Darslikdagi 411 raqami rasmiy ma’lumotga zid bo‘lishi mumkin; distraktorlar raqamlar o‘rnini almashtirish (141, 114) — sun’iy", False, [96], M, "Darslikda 411 deb yozilgan, lekin raqam tekshirilmagan (xaritada ziddiyat). Almashtirildi: Rog‘un/Qambarota haqidagi fikrdagi xatolarni topish (5-daraja)."),
34: (2, [31], "tushunish", [], "—", False, [68], S, "Sifatli; #068 shu faktni takrorlaydi va almashtirildi; manba_bet 133→132."),
35: (1, [30], "eslash", [9, 10, 6], MAS, False, [14], AL, "Arifmetika; o‘rniga 72-sessiya va 2010-yilgi konferensiya mazmunini bog‘lovchi 4-daraja savol yozildi."),
36: (2, [38, 37], "tushunish", [], "—", False, [], S, BET_OK),
37: (2, [40], "tushunish", [3, 5], "Distraktordagi «BMT hududida o‘tadigan muzokaralar» iborasi g‘alati va mantiqsiz", False, [51, 89, 64], T, "Savol matni aniqlashtirildi, distraktor tabiiy ko‘rinishga keltirildi; manba_bet 133→132."),
38: (2, [45], "tushunish", [], "—", False, [76], S, BET_OK),
39: (2, [47], "tushunish", [], "—", False, [95], S, BET_OK),
40: (2, [53, 52], "tushunish", [], "—", False, [65], S, BET_OK),
41: (1, [16], "eslash", [9, 10], MAS, False, [26, 84], AL, "Arifmetika; o‘rniga 1995 va 2017-yilgi nutqlarning umumiy mavzusini aniqlash (3-daraja) savoli yozildi."),
42: (1, [12], "eslash", [9, 10], MAS, False, [55], AL, "Arifmetika; o‘rniga Tojikiston bilan munosabatlar murakkabligi sababi (3-daraja) savoli yozildi."),
43: (2, [49], "tushunish", [6], "Ikki faktni juftlash — 2-daraja talabi", False, [80], K, "3→2-daraja; #080 shu juftlikni takrorlaydi va almashtirildi."),
44: (3, [52, 48], "tahlil", [], "—", False, [], S, BET_OK),
45: (3, [43, 41], "tahlil", [], "—", False, [100], S, "Sifatli; manba_bet 134."),
46: (2, [43], "eslash", [6, 7], "Eslash darajasidagi savol 3-darajada; #079 bilan bir xil fakt", False, [79], AL, "O‘rniga Orol fojiasi tashqi siyosat ustuvorligiga aylanishi sababi (3-daraja) savoli yozildi."),
47: (2, [44], "tushunish", [6], "Ta’sischilar ro‘yxatini bilish — 2-daraja", False, [18, 74], K, "3→2-daraja."),
48: (2, [46], "eslash", [6, 7], "Eslash; #094 bilan bir xil fakt bir xil usulda", False, [94], AL, "O‘rniga YuNESKO yubileylari aralashtirilgan fikrdagi xatoni topish (5-daraja) savoli yozildi; 2013-yil rejasi kop_faktli savolda qamraldi."),
49: (3, [32, 31], "tahlil", [], "—", False, [], S, "Ikki elementni (guruh va tashkilot) bog‘laydi; manba_bet 133."),
50: (2, [39], "eslash", [6, 7], "Nutq mazmunini eslash; #090 bilan takror", False, [90], AL, "O‘rniga «Buni o‘qing!» parchasini 1995-yilgi nutq bilan solishtiruvchi manba tahlili (5-daraja) yozildi."),
51: (2, [40], "eslash", [6, 7], "Nutq mazmunini eslash; #089 va #037 bilan takror", False, [89, 37], AL, "O‘rniga Afg‘oniston bilan hamkorlik bosqichlarini ajratuvchi 5-daraja xronologik savol yozildi."),
52: (3, [15, 14], "tahlil", [3], "Savol matni og‘ir va chalkash («...qatorida emas, keltirilgan»)", False, [81], T, "Savol matni soddalashtirildi, ikki ro‘yxat aniq ko‘rsatildi; to‘g‘ri javob eng uzun bo‘lmasligi uchun distraktorlar to‘liq nom bilan berildi."),
53: (1, [26, 23], "eslash", [9, 10], MAS, False, [], AL, "Arifmetika; o‘rniga Ulug‘bek yubileyi qarorining natijasi (3-daraja) savoli yozildi."),
54: (3, [22, 23, 25, 26], "qo‘llash", [], "—", False, [70], S, "Xronologik tartib, 3-daraja uchun mos; manba_bet 131–132."),
55: (3, [12], "qo‘llash", [], "—", False, [42, 87], S, BET_OK),
56: (3, [36, 38, 13, 17], "qo‘llash", [], "—", False, [], S, "Sifatli; manba_bet 130–133."),
57: (4, [1, 37, 3, 22], "tahlil", [6], "Ikki yil ichidagi to‘rt voqeani oy-kun bo‘yicha tartiblash — 3-darajadan murakkabroq", False, [1], K, "3→4-daraja; manba_bet 129, 131, 133."),
58: (2, [11], "eslash", [6], "Eslash darajasidagi savol 3-darajada", False, [], AL, "O‘rniga BMT va YuNESKO bilan hamkorlikni farqlash (3-daraja) savoli yozildi; 65-sessiya 4-daraja savolda qamraldi."),
59: (2, [8], "eslash", [6], "Eslash darajasidagi savol 3-darajada", False, [], AL, "O‘rniga transchegaraviy daryolar va Orol bog‘lanishi (3-daraja) savoli yozildi; dastur mazmuni 5-daraja sabab-oqibat savolida qamraldi."),
60: (3, [18, 17], "tahlil", [], "—", False, [27, 88], S, "Hujjat turlarini farqlash — 3-daraja; #088 takrori almashtirildi."),
61: (4, [5, 7, 8, 10], "tahlil", [], "—", False, [], S, "Sifatli; manba_bet 129–130."),
62: (3, [22, 44], "qo‘llash", [6], "Ikki sanani bog‘lash — 3-daraja", False, [], K, "4→3-daraja; manba_bet 131, 134."),
63: (3, [34, 12], "qo‘llash", [6], "Ikki sanani bog‘lash — 3-daraja", False, [], K, "4→3-daraja; manba_bet 130, 133."),
64: (4, [40, 7, 31, 4], "tahlil", [], "—", False, [24, 37], S, "Ikki nutqni farqlash; sifatli; manba_bet 129, 132."),
65: (2, [53], "eslash", [6, 7], "#040 bilan bir fakt bir xil usulda; haqiqiy daraja 2", False, [40], AL, "O‘rniga yaxshi qo‘shnichilik g‘oyasini 2017-yildagi qadam bilan bog‘lovchi 3-daraja savol yozildi."),
66: (4, [50, 48, 49], "tahlil", [], "—", False, [], S, "Sabab-oqibat; manba_bet 134–135."),
67: (4, [4, 9, 18, 16], "tahlil", [], "—", False, [21], S, "Uch sessiyani tashabbuslar bilan moslash; manba_bet 129–131."),
68: (2, [31], "eslash", [6, 7], "#034 bilan aynan bir savol", False, [34], AL, "Takror; o‘rniga jadvaldagi noto‘g‘ri sanani topish (4-daraja) savoli yozildi."),
69: (2, [33], "eslash", [6, 7], "#015 bilan bir fakt bir xil usulda", False, [15], AL, "Takror; o‘rniga «6+2» haqidagi fikrlardan xatosini topish (4-daraja) savoli yozildi."),
70: (3, [23, 25, 26, 28], "qo‘llash", [7], "#054 bilan uchta voqea bir xil xronologik usulda", False, [54], AL, "O‘rniga YuNESKO va YuNISEF chalkashtirilgan fikrdagi xatoni topish (4-daraja) savoli yozildi."),
71: (1, [23], "eslash", [9, 10, 2], "Tug‘ilgan yilni arifmetik hisoblash; Ulug‘bekning tug‘ilgan yili bu mavzu darsligida yo‘q", False, [85], AL, "O‘rniga BMTga qabul yiliga oid xatoli fikrni tahlil qilish (5-daraja) savoli yozildi."),
72: (2, [13], "tushunish", [6], "Bir tashrif tafsilotlarini eslash — 2-daraja", False, [8], K, "4→2-daraja."),
73: (1, [20], "eslash", [6, 7], "Raqamlarni eslash 4-darajada; #029 bilan takror", False, [29], AL, "O‘rniga Orol sessiyalari bo‘yicha 4-daraja taqqoslash savoli yozildi."),
74: (2, [44], "eslash", [6, 7], "#047 va #018 bilan bir fakt", False, [47, 18], AL, "O‘rniga Toshkentdagi BMT vakolatxonasi bilan bir oyda bo‘lgan voqeani topish (4-daraja) savoli yozildi."),
75: (4, [37, 34, 38, 36], "tahlil", [], "—", False, [], S, BET_OK),
76: (2, [45], "eslash", [6, 7], "#038 bilan bir fakt bir xil usulda", False, [38], AL, "O‘rniga Karimovning 1993 va 1995-yilgi nutqlaridagi umumiy masalani topish (4-daraja) savoli yozildi."),
77: (2, [10], "tushunish", [6], "Organ va maqsadni bilish — 2-daraja", False, [6], K, "4→2-daraja; manba_bet 130."),
78: (2, [55, 31], "tushunish", [6], "Atamani izohlash — 2-daraja", False, [], K, "4→2-daraja; manba_bet 135."),
79: (2, [43], "eslash", [6, 7], "#046 bilan bir xil fakt", False, [46], AL, "O‘rniga BMT shafeligida bo‘lmagan mintaqaviy qadamni ajratish (4-daraja) savoli yozildi."),
80: (2, [49], "eslash", [6, 7], "#043 ni kengaytirilgan takrori; eslash", False, [43], AL, "O‘rniga 2010-yil voqealarini to‘g‘ri tanlash (4-daraja) savoli yozildi."),
81: (4, [14, 15], "tahlil", [6], "5-daraja emas: ikki ro‘yxatni solishtirish — 4-daraja", False, [52], K, "5→4-daraja; tuzoqli variantlar sifatli; «Jahon banki a’zoligi» bo‘yicha ziddiyat xaritada."),
82: (2, [8, 9], "eslash", [6], "Ikki faktni eslash 5-darajada", False, [4, 5], AL, "O‘rniga 2000-yilgi g‘oya va 2001-yilgi natija bog‘lanishi (5-daraja sabab-oqibat) yozildi."),
83: (2, [3, 4], "eslash", [6], "Sana va taklifni eslash 5-darajada", False, [2, 22], AL, "O‘rniga «6+2» tashabbusi 1995-yilgi g‘oyaning davomi ekanini asoslash (5-daraja) yozildi."),
84: (1, [16], "eslash", [6, 9, 10], MAS, False, [26, 41], AL, "Arifmetika; o‘rniga Orol bo‘yicha sabab–jarayon–natija zanjiri (5-daraja) yozildi."),
85: (1, [26, 27], "eslash", [9, 10], "Tug‘ilgan yilni arifmetik hisoblash; javob tarixiy bilimsiz topiladi", False, [71], AL, "O‘rniga Shahrisabz va Parijdagi Temur anjumanini bog‘lash (4-daraja) savoli yozildi."),
86: (2, [25], "eslash", [6], "Eslash 5-darajada; #012 bilan takror", False, [12], AL, "O‘rniga 2017-yil ko‘rsatkichlari jadvali tahlili (4-daraja) yozildi."),
87: (3, [12, 11, 8, 10, 32], "qo‘llash", [6], "Xronologik bog‘lash — 3-daraja", False, [55], K, "5→3-daraja."),
88: (2, [18], "eslash", [6, 7], "#060 va #027 bilan bir xil fakt", False, [60, 27], AL, "O‘rniga GES masalasidagi «BMT shafeligida» talabini manba sifatida tahlil qilish (5-daraja) yozildi."),
89: (2, [40], "eslash", [6, 7], "#051 bilan aynan bir fakt", False, [51, 37], AL, "O‘rniga Mirziyoyev yondashuvini vaziyatga qo‘llash (4-daraja) savoli yozildi."),
90: (2, [39], "eslash", [6, 7], "#050 bilan aynan bir fakt", False, [50], AL, "O‘rniga «Buni o‘qing!» parchasini amaliy ishlar bilan bog‘lash (5-daraja manba) yozildi."),
91: (3, [34, 35], "tushunish", [6], "Matnni diqqat bilan o‘qish — 3-daraja", False, [16], K, "5→3-daraja."),
92: (2, [36], "eslash", [6, 7], "#017 bilan takror; eslash", False, [17], AL, "O‘rniga Afg‘oniston siyosatiga oid ko‘p faktli xulosa (5-daraja) yozildi."),
93: (2, [38], "eslash", [6], "Eslash 5-darajada", False, [36], AL, "O‘rniga BMT Bosh kotiblari tashriflari va Orol masalasidan xulosa (5-daraja) yozildi."),
94: (2, [46], "eslash", [6, 7], "#048 bilan takror", False, [48], AL, "O‘rniga 2017-yilgi Rog‘un bayonotini manba sifatida tahlil qilish (5-daraja) yozildi."),
95: (2, [47], "eslash", [6, 7], "#039 bilan takror", False, [39], AL, "O‘rniga Orolga oid to‘rt faktdan BMT darajasidagilarni ajratish (5-daraja) yozildi."),
96: (2, [24, 27], "eslash", [1, 6, 7, 12], "411 raqami tekshirilmagan; #033 bilan takror; eslash 5-darajada", False, [33], M, "Raqam rasmiy manba bilan tasdiqlanmagan; almashtirildi: YuNESKO tadbirlaridan ko‘p faktli xulosa (5-daraja)."),
97: (2, [21, 29], "eslash", [6, 7], "#011 bilan takror; eslash", False, [11], AL, "O‘rniga BA sessiyalari jadvalidan xulosa (5-daraja kop_faktli) yozildi."),
98: (2, [6], "eslash", [6, 7], "#023 bilan takror; eslash", False, [23], AL, "O‘rniga 2010-yilgi konferensiya nomini manba sifatida tahlil qilish (5-daraja) yozildi."),
99: (3, [54, 48], "qo‘llash", [6], "Ta’rifni misolga qo‘llash — 3-daraja", False, [19], K, "5→3-daraja."),
100: (2, [43], "eslash", [6, 7], "#045 bilan aynan bir fakt", False, [45], AL, "O‘rniga «6+2» bo‘yicha sabab–jarayon–natija zanjiri (5-daraja) yozildi."),
}
out = []
for n in range(1, 101):
    aid = f"trd_11_022#{n:03d}"
    h, be, kog, mez, muammo, fx, tak, qar, sabab = R[n]
    be = [f"E22-{x:02d}" for x in be]
    y = yak[aid]
    holat = y["audit_holati"]
    if qar == M:
        assert holat == "almashtirildi"
    manba = (y["manba_bet"] if holat != "almashtirildi" else BET[be[0]]) + "-bet"
    out.append({"asl_id": aid, "eski_daraja": asl[aid]["daraja"], "haqiqiy_daraja": h,
                "bilim_elementi": f"{be[0]} — {NOM[be[0]]}", "be_idlar": be, "kognitiv_haqiqiy": kog,
                "buzilgan_mezonlar": mez, "muammo": muammo, "fakt_xato": fx,
                "takror_bilan": [f"trd_11_022#{x:03d}" for x in tak], "qaror": qar, "sabab": sabab,
                "manba": manba, "yakuniy_holat": holat})
    # izchillik
    if qar == S: assert holat == "saqlandi", aid
    if qar == T: assert holat == "tahrirlandi", aid
    if qar == K: assert holat == "ko‘chirildi", aid
    if qar == AL: assert holat == "almashtirildi", aid
json.dump(out, open(f"{D}/audit.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
import collections
print(collections.Counter(a["qaror"] for a in out))
