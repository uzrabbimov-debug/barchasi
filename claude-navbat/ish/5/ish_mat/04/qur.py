#!/usr/bin/env python3
"""04-mavzu: yakuniy 100 savol → qism_1..5.json va yakuniy_xom.json"""
import json, os, copy
P = os.path.dirname(os.path.abspath(__file__))
xar = json.load(open(f"{P}/xarita.json", encoding="utf-8"))
EN = {e["id"]: e["nom"] for e in xar["elementlar"]}
ASL = {t["asl_id"]: t for t in json.load(open(f"{P}/asl.json", encoding="utf-8"))["testlar"]}
Q = {d: [] for d in range(1, 6)}


def _yoz(d, t, be, kog, bet, hol, aid, tur, ms, izoh, dz):
    be = [f"E04-{b}" for b in be]
    t.update({"daraja": d, "tur": tur, "ms_turi": ms if d == 5 else None, "izoh": izoh, "distraktor_izoh": dz,
              "bilim_elementi": f"{be[0]} — {EN[be[0]]}", "be_idlar": be, "kognitiv": kog, "manba_bet": bet,
              "audit_holati": hol, "asl_id": aid})
    t.pop("tekshiruv", None)
    Q[d].append(t)


def K(n, d, hol, be, kog, bet, dz, tur=None, izoh=None, ms=None, **o):
    """Asl savolni saqlash/tahrirlash/ko‘chirish."""
    aid = f"trd_11_004#{n:03d}"
    a = copy.deepcopy(ASL[aid])
    t = {k: a[k] for k in ("savol", "A", "B", "C", "D", "kalit")}
    if "rasm" in a:
        t["rasm"] = a["rasm"]
    t.update(o)
    _yoz(d, t, be, kog, bet, hol, aid, tur or a["tur"], ms, izoh or a["izoh"], dz)


def N(n, d, be, kog, bet, tur, savol, A, B, C, D, kalit, izoh, dz, ms=None, rasm=None):
    """Almashtirilgan asl savol o‘rniga yangi savol."""
    t = {"savol": savol, "A": A, "B": B, "C": C, "D": D, "kalit": kalit}
    if rasm:
        t["rasm"] = rasm
    _yoz(d, t, be, kog, bet, "almashtirildi", f"trd_11_004#{n:03d}", tur, ms, izoh, dz)


S, T = "saqlandi", "tahrirlandi"
KO = "ko‘chirildi"
# ---------------- 1-daraja ----------------
K(1, 1, S, ["03"], "eslash", "22", "Kengash raisi lavozimi vakillik organiga, oqsoqol fuqarolar yig‘iniga tegishli; Prezident vakili — viloyat hokimining maqomi, qonun joriy etgan lavozim emas.")
K(2, 1, T, ["05"], "eslash", "22", "Darslikda mahalliy davlat hokimiyati asoslari aynan XXI bobda mustahkamlangani aytiladi; qo‘shni bob raqamlari — tipik chalkashlik.",
  savol="1992-yilgi Konstitutsiyaning qaysi bobi «Mahalliy davlat hokimiyati asoslari» deb nomlangan?",
  izoh="Darslikka ko‘ra, Konstitutsiyaning XXI bobi «Mahalliy davlat hokimiyati asoslari» deb nomlanib, unda mahalliy hokimiyat organlarining tizimi, vazifalari va tuzilish tartibi mustahkamlangan. 2023-yilgi yangi tahrirda bob raqamlari o‘zgargan, shuning uchun savol 1992-yilgi Konstitutsiyaga oid.")
K(3, 1, T, ["13"], "eslash", "23", "2,5 yil — fuqarolar yig‘ini raisining muddati; 4 va 7 yillik muddat darslikda mahalliy organlar uchun uchramaydi.",
  savol="1992-yilgi Konstitutsiyaning 101-moddasiga ko‘ra hokimlarning vakolat muddati necha yil?")
K(4, 1, S, ["10"], "eslash", "23", "Qurultoy — partiyalar anjumani, fuqarolar yig‘ini — o‘zini o‘zi boshqarish organi, referendum — umumxalq ovoz berishi; ular Kengash ishining shakli emas.")
K(5, 1, S, ["08"], "eslash", "23", "Uch bo‘g‘inli tizim Konstitutsiyagacha mavjud bo‘lgan; bir va to‘rt bo‘g‘inli tizim darslikda tilga olinmaydi.")
K(6, 1, S, ["11", "37"], "eslash", "23", "18 yosh — saylash huquqi, 25 yosh — Oliy Majlisga, 35 yosh — Prezidentlikka saylanish yoshi.")
K(7, 1, S, ["14"], "eslash", "23", "Qonunchilik palatasi, viloyat Kengashi va Markaziy saylov komissiyasi viloyat hokimini tayinlamaydi; Kengashlar tuman va shahar hokimlarini tasdiqlaydi.")
K(8, 1, S, ["15"], "eslash", "23", "Prezident viloyat va Toshkent shahar hokimini tayinlaydi; Kengash tasdiqlaydi, lekin tayinlamaydi; fuqarolar yig‘ini raisi hokim tayinlashda qatnashmaydi.")
K(9, 1, S, ["20"], "eslash", "24", "Mahalliy ijro va vakillik hokimiyati — davlat hokimiyati organlarining nomi; «jamoat o‘zini o‘zi boshqarishi» darslikda uchramaydi.")
K(10, 1, T, ["22"], "eslash", "24", "Besh yil — hokim va Kengash deputatlarining muddati; bir va uch yillik muddat darslikda uchramaydi.",
  savol="1992-yilgi Konstitutsiyaning 105-moddasiga ko‘ra fuqarolar yig‘ini raisini (oqsoqolni) necha yil muddatga saylaydi?")
K(11, 1, S, ["24"], "eslash", "24", "2004-yil — rais saylovi qonuni, 2017-yil — mahalla farmoni, 1992-yil — hokimlik qonuni yili.")
K(12, 1, S, ["26"], "eslash", "24", "Siyosiy partiyalar va saylov huquqlari kafolatlari to‘g‘risidagi hujjatlar — qonunlar, farmon emas; mahalliy hokimiyat idoralarini qayta tashkil etish qonuni 1992-yilda qabul qilingan.")
K(13, 1, S, ["29"], "eslash", "25", "Prezident va Senat raisi raislik qilishi belgilanmagan; viloyat hokimi Respublika kengashiga emas, hududiy kengashga raislik qiladi.")
K(14, 1, S, ["33"], "eslash", "25", "Kengashlar va Oliy Majlisga saylov to‘g‘risidagi qonunlar 90-yillar boshida keyinroq qabul qilingan; siyosiy partiyalar qonuni saylov tizimiga oid dastlabki qonunlar qatorida emas.")
K(15, 1, S, ["35"], "eslash", "26", "1998-yildan komissiya muvaqqat organ edi; 1991 va 2017-yillar komissiya maqomi bilan bog‘liq emas.")
K(16, 1, S, ["37"], "eslash", "26", "21 yosh — Kengashlarga, 25 yosh — Oliy Majlisga saylanish yoshi; 16 yosh darslikda yo‘q.")
K(17, 1, S, ["40"], "eslash", "26", "Bitta partiya yetakchiligi — ko‘ppartiyaviylikning aksi; hokimiyatning ikki organga bo‘linishi mahalliy hokimiyatga oid tushuncha.")
K(18, 1, S, ["41"], "eslash", "27", "«Adolat» va Milliy tiklanish 1995-yilda, O‘zLiDeP 2003-yilda tuzilgan — ular XDPdan keyingi partiyalar.")
K(19, 1, S, ["48"], "eslash", "28", "1995-yil fevral — «Adolat», 1995-yil iyun — Milliy tiklanish, 2008-yil avgust — Ekologik harakat tuzilgan sana.")
K(20, 1, S, ["52"], "eslash", "29", "2008-yil iyun — «Fidokorlar» va «Milliy tiklanish» birlashuvi, 2003-yil noyabr — O‘zLiDeP, 2017-yil dekabr — Murojaatnoma.")

# ---------------- 2-daraja ----------------
K(21, 2, S, ["11"], "tushunish", "23", "30 ta — tuman va shahar Kengashlari chegarasi; 135 va 150 — Qonunchilik palatasi deputatlari soni.")
K(23, 2, S, ["37", "11"], "qo‘llash", "26", "19 yoshli fuqaro Kengashga (21 yosh) va Oliy Majlisga (25 yosh) saylana olmaydi, lekin 18 yoshdan saylash huquqiga ega.")
K(24, 2, S, ["27"], "tushunish", "25", "Sessiya — Kengash ishining shakli; Respublika kengashi — yig‘inlar uyushmasi; yig‘in ishtirokchilari doimiy tuzilma emas.")
K(25, 2, S, ["16"], "tushunish", "24", "Viloyat hokimi tuman va shahar hokimlarini, shahar hokimi shahardagi tumanlar hokimlarini, Prezident viloyat hokimlarini tayinlaydi.")
K(26, 2, S, ["18"], "tushunish", "24", "Qonunchilik palatasi, Markaziy saylov komissiyasi va Respublika kengashining joylarda vakili sifatida hokimlar ko‘rsatilmagan.")
K(29, 2, T, ["38"], "eslash", "26", "Noyabr oyi, 2-o‘n kunlik yoki shanba kuni — tipik chalkashlik; darslikda dekabrning 3-o‘n kunligidagi 1-yakshanba ko‘rsatilgan.",
  savol="Darslikda keltirilgan konstitutsiyaviy qoidaga ko‘ra (2018-yil holati), Prezident va Qonunchilik palatasi saylovi vakolat muddati tugaydigan yilda qachon o‘tkaziladi?",
  izoh="Darslikka ko‘ra saylov vakolat muddati tugaydigan yilda dekabr oyi 3-o‘n kunligining 1-yakshanbasida o‘tkaziladi. 2023-yilgi yangi tahrirdagi Konstitutsiyada saylov muddati o‘zgargan, shuning uchun savol darslikdagi qoidaga oid.")
K(31, 2, T, ["35"], "tushunish", "26", "Prezident, Oliy Majlis va hokimlar ham davlat organlari, siyosiy partiyalar esa jamoat birlashmalari; komissiya ularning birortasining nazoratida yoki ular bilan kelishib ishlamaydi.",
  savol="Darslikka ko‘ra Markaziy saylov komissiyasining mustaqilligi qanday ta’riflangan?",
  A="Davlat organlaridan mustaqil, ammo Oliy Majlis nazoratida ishlaydi", B="Siyosiy partiyalardan mustaqil, ammo hokimlar bilan kelishib ishlaydi",
  C="Mansabdor shaxslardan mustaqil, ammo Prezidentga hisobot beradi", D="Davlat organlari, jamoat birlashmalari va mansabdor shaxslardan mustaqil ishlaydi", kalit="D",
  izoh="Darslikka ko‘ra, Markaziy saylov komissiyasi va uning a’zolari o‘z faoliyatini har qanday davlat organlari, jamoat birlashmalari va mansabdor shaxslardan mustaqil holda amalga oshiradi. Demak, mustaqillik biror organ bilan cheklanmaydi.")
K(32, 2, S, ["48"], "tushunish", "28", "Milliy tiklanish milliy qadriyatlarni saqlashni, XDP ijtimoiy himoyaga muhtojlarni, «Adolat» o‘rta sinf va ehtiyojmandlarni maqsad qilgan.")
K(33, 2, S, ["47"], "tushunish", "28", "«Vatan taraqqiyoti» bilan birlashuv 2000-yil aprelda bo‘lgan; «Adolat» va XDP birlashuvlarda qatnashmagan.", tur="Fakt")
K(34, 2, S, ["53"], "tushunish", "29", "Murojaatnomada o‘rinlarni ko‘paytirish yoki saqlab qolish emas, ularni oldindan belgilamaslik taklif etilgan; harakatni saylovdan chetlatish ko‘zda tutilmagan.")
K(35, 2, S, ["52"], "tushunish", "29", "Yig‘ilish o‘tkazish, hokim bo‘lish va mulkdor bo‘lish huquqlari Ekologik harakat maqsadlari qatorida sanalmagan.")
K(36, 2, S, ["55"], "tushunish", "29", "Avvalgi holni saqlash yoki faqat nomini o‘zgartirish yangilanish emas; boshqa davlat tuzumiga o‘tkazish atama mazmuniga kirmaydi.")
K(37, 2, S, ["50"], "tushunish", "28–29", "Partiyaning tuzilgan yili, a’zolar soni va xorijiy aloqalari darslikda mavqe mezoni sifatida ko‘rsatilmagan.")
K(38, 2, T, ["28"], "tushunish", "25", "Hokimlarni Prezident va hokimlar tayinlaydi, saylovlarni Markaziy saylov komissiyasi tashkil etadi; sudlar faoliyati Respublika kengashi vazifasiga kirmaydi.",
  savol="Prezidentning 2017-yilgi farmoni asosida tuzilgan Respublika kengashining vazifasi nima?",
  A="Viloyat va tuman sudlarining faoliyatini muvofiqlashtiradi", B="Hokimlarni lavozimga tayinlash va ozod qilishni muvofiqlashtiradi",
  C="Fuqarolarning o‘zini o‘zi boshqarish organlari faoliyatini muvofiqlashtiradi", D="Xalq deputatlari Kengashlariga saylovlarni muvofiqlashtiradi", kalit="C",
  izoh="Darslikka ko‘ra, 2017-yilgi farmon asosida fuqarolar yig‘inlarining uyushmasi sifatida fuqarolarning o‘zini o‘zi boshqarish organlari faoliyatini muvofiqlashtirish bo‘yicha Respublika kengashi tashkil etildi.")
K(39, 2, S, ["31"], "tushunish", "25", "Keksalar, diniy-ma’rifiy va tashkiliy masalalar bo‘yicha lavozimlar fuqarolar yig‘inida emas, Respublika va hududiy kengashlarda joriy etilgan.")
K(40, 2, S, ["08", "07"], "tushunish", "22–23", "Viloyat, tuman va shahar Kengashlari saqlangan; hokimliklar vakillik organi emas, ijroiya hokimiyati.")
K(48, 2, KO, ["02"], "tushunish", "22", "Vakillik organlari fuqarolar yig‘inlari yoki hokimliklar negizida emas, Sovetlar negizida tuzilgan va faqat nomi bilan emas, demokratik mohiyati bilan farq qiladi.", tur="Fakt")
K(57, 2, KO, ["51"], "tushunish", "29", "15 deputat viloyat Kengashlari, Jo‘qorg‘i Kenges yoki Markaziy saylov komissiyasi qarori bilan emas, harakatning o‘z ichki qurultoyida saylanadi.", tur="Fakt")
K(92, 2, KO, ["49"], "eslash", "28", "«Siyosiy partiyalar to‘g‘risida»gi va moliyalashtirish to‘g‘risidagi hujjatlar oddiy qonunlar; saylov huquqlari kafolatlari to‘g‘risidagi qonun saylov qonunchiligiga oid.",
  tur="Fakt",
  savol="Siyosiy partiyalar faoliyatining huquqiy asoslari qatorida sanalgan qaysi hujjat Konstitutsiyaviy qonun hisoblanadi?",
  A="Fuqarolar saylov huquqlarining kafolatlari to‘g‘risidagi qonun", B="Siyosiy partiyalar to‘g‘risidagi qonun",
  C="Siyosiy partiyalarning rolini kuchaytirish to‘g‘risidagi qonun", D="Siyosiy partiyalarni moliyalashtirish to‘g‘risidagi qonun", kalit="C",
  izoh="Darslikka ko‘ra, partiyalar faoliyatining huquqiy asosini Konstitutsiya, «Siyosiy partiyalar to‘g‘risida»gi va «Siyosiy partiyalarni moliyalashtirish to‘g‘risida»gi qonunlar hamda «Davlat boshqaruvini yangilash va yanada demokratlashtirish hamda mamlakatni modernizatsiya qilishda siyosiy partiyalarning rolini kuchaytirish to‘g‘risida»gi Konstitutsiyaviy qonun tashkil etadi.")
K(97, 2, KO, ["17", "21"], "eslash", "24", "Qishloq, ovul, shaharcha va mahallalarda fuqarolar yig‘inlari ishlaydi; viloyatlar va Toshkent shahrida Kengashlar ham tuziladi.", tur="Fakt")

# ---------------- 3-daraja ----------------
K(42, 3, S, ["56", "41", "42", "45", "48"], "qo‘llash", "27–28", "XDP (1991) «Vatan taraqqiyoti»dan (1992) oldin, «Adolat» (1995) esa «Vatan taraqqiyoti»dan keyin tuzilgan; O‘zLiDeP (2003) — eng keyingisi.")
K(45, 3, S, ["10", "12"], "tahlil", "23", "Ijroiya apparati, oliy mansabdor shaxs boshchiligi va Prezident vakili maqomi hokimlikka xos belgilar.")
K(49, 3, S, ["40"], "tushunish", "26", "Yagona g‘oya ustuvorligi, bir partiya nomzodlari va hokimiyatning bir qo‘lda bo‘lishi ko‘ppartiyaviylikka zid.")
K(50, 3, S, ["44", "43"], "tushunish", "27", "Birlashuv Prezident farmoni, Ekologik harakat bilan raqobat yoki saylovdagi mag‘lubiyat tufayli emas, qo‘shma qurultoy qarori bilan bo‘lgan.")
K(51, 3, S, ["47", "46"], "tushunish", "28", "Ijtimoiy himoyaga muhtojlarga tayanish — XDP belgisi; Murojaatnoma 2017-yilda, birlashuvdan keyin e’lon qilingan; darslikda o‘rin ololmaganlik aytilmaydi.")
K(53, 3, S, ["29", "28"], "tahlil", "25", "Prezident, sud raislari, MSK raisi va Kengash deputatlari kengashlarga raislik qilishi belgilanmagan; Bosh vazir — Respublika kengashi raisi.")
K(54, 3, S, ["30", "28"], "tahlil", "25", "Yoshlar, diniy-ma’rifiy, keksalar va faxriylar ishlari bo‘yicha o‘rinbosarlar Respublika kengashida ham, hududiy kengashlarda ham joriy etilgan.")
K(60, 3, S, ["57", "33", "03", "24", "25"], "qo‘llash", "22–25", "Hokimlik qonuni (1992) referendum qonunidan (1991) keyin, o‘zini o‘zi boshqarish qonuni (1999) rais saylovi qonunidan (2004) oldin qabul qilingan.")
K(62, 3, KO, ["16", "14"], "qo‘llash", "23–24", "Prezident faqat viloyat va Toshkent shahar hokimini tayinlaydi; shahardagi tuman hokimini shahar Kengashi tasdiqlaydi, tuman Kengashi emas; Bosh vazir hokim tayinlamaydi.")
K(70, 3, KO, ["43", "44", "47"], "tahlil", "27–28", "«Vatan taraqqiyoti» faqat 2000-yilda, «Milliy tiklanish» faqat 2008-yilda birlashuvda qatnashgan; «Adolat» birlashuvlarda qatnashmagan.", tur="Taqqoslash")
K(76, 3, KO, ["45", "41", "48", "46"], "tahlil", "27–28", "Mulkdorlar va ishbilarmonlar — O‘zLiDeP, ijtimoiy himoyaga muhtojlar — XDP, milliy qadriyatlar — Milliy tiklanish tayanchi.")
K(82, 3, KO, ["07", "08"], "tahlil", "22–23", "Quyi bo‘g‘in olib tashlangan, saqlanmagan; «birinchi/ikkinchi bo‘g‘in» atamalari darslikda ishlatilmagan.")
K(86, 3, KO, ["21", "07", "23"], "tahlil", "22–24", "Posyolka — Konstitutsiyagacha bo‘lgan quyi bo‘g‘in Kengashlari ro‘yxatida; tuman va shahar tumani 105-moddada o‘zini o‘zi boshqarish hududi sifatida sanalmagan.")
K(89, 3, KO, ["36", "35"], "tushunish", "26", "Saylovlar to‘g‘ridan-to‘g‘ri (bilvosita emas) o‘tkaziladi va har bir saylovchi bir ovozga ega, shuning uchun 3 va 4-fikrlar qatnashgan javoblar noto‘g‘ri.")
K(93, 3, KO, ["41", "42", "46"], "tushunish", "27–28", "1992-yil — «Vatan taraqqiyoti» tuzilgan yil; milliy an’ana va qadriyatlarni saqlash — Milliy tiklanish partiyasining maqsadi.")
K(96, 3, KO, ["54", "55"], "tushunish", "29", "Yangilanish — modernizatsiya ta’rifi; fraksiya tuzish va ko‘ppartiyaviylik shartlari «partio» so‘zining ma’nosiga bog‘liq emas.", tur="Tushuncha")
K(99, 3, KO, ["52", "51", "53", "43"], "tushunish", "27–29", "2008-yilda harakat deputatlari ichki qurultoydan saylangan, teng raqobat 2017-yilda taklif qilingan; 1999-yilda «Fidokorlar» partiyasi ta’sis etilgan.")
N(41, 3, ["01", "02"], "tushunish", "22", "Sabab-oqibat",
  "Mustaqillikning dastlabki yillarida mahalliy hokimiyat tizimini qayta qurish zarurati darslikka ko‘ra qaysi vazifadan kelib chiqqan?",
  "Vakillik va o‘zini o‘zi boshqarish organlarining yangi sharoitga mos tizimini yaratish",
  "Xalq deputatlari Sovetlarini o‘zgarishsiz saqlab, ularga ijro vakolatini ham berish",
  "Mahalliy hokimiyatni markaziy vazirliklar tarkibiga o‘tkazib, Kengashlarni tugatish",
  "Siyosiy partiyalarning mahalliy bo‘linmalarini davlat hokimiyati organiga aylantirish", "A",
  "Darslikka ko‘ra, demokratik huquqiy davlat barpo etishdagi eng muhim vazifalardan biri davlat hokimiyatining vakillik va fuqarolarning o‘zini o‘zi boshqarish organlarining yangi sharoitga mos tizimini yaratish edi. Shu sababli yangi vakillik organlari Sovetlar negizida tuzilgan bo‘lsa-da, demokratik mohiyati bilan ulardan tubdan farq qiladi.",
  "Sovetlar o‘zgarishsiz saqlanmagan — yangi organlar ulardan tubdan farq qiladi; Kengashlar tugatilmagan, partiya bo‘linmalari davlat organiga aylantirilmagan.")
N(43, 3, ["13", "11", "22", "51"], "tahlil", "23–29", "Taqqoslash",
  "Vakolat muddati besh yil bo‘lgan lavozimlarni aniqlang: 1) hokim; 2) viloyat Kengashi deputati; 3) fuqarolar yig‘ini raisi; 4) Qonunchilik palatasi deputati (2008-yilgi qonun); 5) fuqarolar yig‘ini raisining maslahatchisi.",
  "1, 2, 4", "1, 2, 3", "2, 4, 5", "1, 3, 5", "A",
  "Hokimning vakolat muddati 101-moddaga ko‘ra 5 yil, Kengash deputatlari ham 5 yilga saylanadi, 2008-yilgi qonunga ko‘ra Qonunchilik palatasi deputatlari besh yil muddatga saylanadi. Fuqarolar yig‘ini raisi va uning maslahatchilari esa ikki yarim yilga saylanadi.",
  "3 va 5-raqamlar ikki yarim yillik muddatga tegishli, shuning uchun ular qatnashgan javoblar noto‘g‘ri.")
N(47, 3, ["33", "34"], "qo‘llash", "25–26", "Xronologiya",
  "Saylov qonunlarini ikki guruhga ajrating — 1991-yil 18-noyabrda qabul qilinganlar va 90-yillar boshida keyinroq qabul qilinganlar: 1) referendum to‘g‘risida; 2) Prezident saylovi to‘g‘risida; 3) Oliy Majlisga saylov to‘g‘risida; 4) fuqarolar saylov huquqlarining kafolatlari to‘g‘risida.",
  "18-noyabr — 1, 2; keyinroq — 3, 4", "18-noyabr — 1, 3; keyinroq — 2, 4", "18-noyabr — 2, 4; keyinroq — 1, 3", "18-noyabr — 1, 4; keyinroq — 2, 3", "A",
  "Darslikka ko‘ra, saylov tizimini yo‘lga qo‘yish maqsadida dastlab 1991-yil 18-noyabrda referendum va Prezident saylovi to‘g‘risidagi qonunlar qabul qilingan. Oliy Majlisga saylov, Kengashlarga saylov va fuqarolar saylov huquqlarining kafolatlari to‘g‘risidagi qonunlar 90-yillar boshida keyinroq qabul qilingan.",
  "Oliy Majlisga saylov yoki saylov huquqlari kafolatlari to‘g‘risidagi qonunni 1991-yil 18-noyabrga qo‘shgan har qanday guruhlash noto‘g‘ri.")

# ---------------- 4-daraja ----------------
K(95, 4, KO, ["22", "11", "13", "14"], "tahlil", "23–24", "Qolgan uch qatorda deputatlar soni, saylash yoki tayinlash tartibi va muddat darslikka mos.",
  tur="Grafik/jadval",
  savol="Jadvalda mahalliy organlar va lavozimlarga oid ma’lumotlar berilgan. Qaysi qatordagi ma’lumot darslikka zid?",
  A="Viloyat Kengashi deputatlari", B="Tuman Kengashi deputatlari", C="Viloyat hokimi", D="Fuqarolar yig‘ini raisi", kalit="D",
  rasm={"tur": "jadval", "ustunlar": ["Organ yoki lavozim", "Kim saylaydi yoki tayinlaydi", "Muddat"],
        "qatorlar": [["Viloyat Kengashi deputatlari (60 tadan ko‘p emas)", "fuqarolar saylaydi", "5 yil"],
                     ["Tuman Kengashi deputatlari (30 tadan ko‘p emas)", "fuqarolar saylaydi", "5 yil"],
                     ["Viloyat hokimi", "Prezident tayinlaydi", "5 yil"],
                     ["Fuqarolar yig‘ini raisi", "fuqarolar yig‘ini saylaydi", "5 yil"]]},
  izoh="Darslikka ko‘ra, Kengash deputatlari 5 yilga saylanadi (viloyat Kengashiga 60 tadan, tuman Kengashiga 30 tadan ko‘p bo‘lmagan), viloyat hokimini Prezident tayinlaydi, hokimning vakolat muddati esa 5 yil. Fuqarolar yig‘ini raisni besh emas, ikki yarim yil muddatga saylaydi — shu qatordagi ma’lumot darslikka zid.")
N(44, 4, ["41", "45"], "tahlil", "27", "Taqqoslash",
  "Birinchi partiya mustaqillik davridagi ilk siyosiy partiya bo‘lib, ijtimoiy himoyaga muhtoj aholi manfaatlarini himoya qiladi. Ikkinchisi xalqaro sotsial-demokratik harakatlarda faol ishtirok etishga intiladi. Ular qachon tuzilgan?",
  "1991-yil noyabr va 1995-yil fevral", "1991-yil noyabr va 1995-yil iyun", "1992-yil va 1995-yil fevral", "1992-yil va 2003-yil noyabr", "A",
  "Birinchi tavsif O‘zbekiston Xalq demokratik partiyasiga tegishli — unga 1991-yil noyabrida asos solingan. Ikkinchisi O‘zbekiston «Adolat» sotsial-demokratik partiyasi bo‘lib, u 1995-yil fevralda tuzilgan.",
  "1995-yil iyun — Milliy tiklanish partiyasi, 1992-yil — «Vatan taraqqiyoti», 2003-yil noyabr — O‘zLiDeP tuzilgan sana.")
N(46, 4, ["15", "14"], "tahlil", "23", "Qo‘llash",
  "Samarqand viloyatidagi tumanlardan birining hokimi lavozimidan ozod qilindi. Yangi tuman hokimini tayinlaydigan mansabdor shaxsning o‘zi kim tomonidan lavozimga tayinlanadi?",
  "O‘zbekiston Respublikasi Prezidenti", "Xalq deputatlari viloyat Kengashi", "O‘zbekiston Respublikasi Bosh vaziri", "Xalq deputatlari tuman Kengashi", "A",
  "Tuman hokimini tegishli viloyat hokimi tayinlaydi, tuman Kengashi esa tasdiqlaydi. Viloyat hokimini qonunga muvofiq O‘zbekiston Respublikasi Prezidenti tayinlaydi va lavozimidan ozod etadi — demak, javob ikki bosqichli mulohaza bilan topiladi.",
  "Tuman Kengashi tuman hokimini tasdiqlaydi, lekin viloyat hokimini tayinlamaydi; viloyat Kengashi va Bosh vazir viloyat hokimini tayinlashi darslikda ko‘rsatilmagan.")
N(55, 4, ["57", "25", "51", "35", "26"], "tahlil", "24–29", "Xronologiya",
  "Hujjat va voqealarni xronologik tartibda joylashtiring: 1) Ekologik harakatga Qonunchilik palatasida 15 o‘rin belgilagan qonun; 2) Markaziy saylov komissiyasining doimiy organga aylanishi; 3) fuqarolar yig‘ini raisi saylovi to‘g‘risidagi qonun; 4) mahalla institutini takomillashtirish farmoni.",
  "3, 1, 2, 4", "1, 3, 2, 4", "3, 2, 1, 4", "1, 3, 4, 2", "A",
  "Rais saylovi to‘g‘risidagi qonun 2004-yilda, Ekologik harakatga 15 o‘rin ajratgan qonun 2008-yilda qabul qilingan. Markaziy saylov komissiyasi 2014-yildan doimiy organ bo‘ldi, mahalla farmoni esa 2017-yilda imzolandi.",
  "2008-yilgi qonunni 2004-yilgisidan, 2014-yilgi voqeani 2008-yilgisidan yoki 2017-yilgi farmonni 2014-yildan oldin qo‘yish ketma-ketlikni buzadi.")
N(59, 4, ["03", "09", "06"], "tahlil", "22–23", "Tushuncha",
  "Fikr: «1992-yil 4-yanvar qonuni mahalliy hokimiyatni yagona organga birlashtirdi, Konstitutsiya esa mahalliy vakillik organlariga yana Sovetlar nomini berdi». Qaysi javobda fikrdagi xatolar to‘g‘ri tuzatilgan?",
  "Qonun vakillik va ijro organlari tizimini yaratdi; Konstitutsiya vakillik organlarini Kengashlar deb atadi",
  "Qonun Kengashlarni tugatib, hokimni yagona rahbar qildi; Konstitutsiya Sovetlar nomini saqlab qoldi",
  "Qonun vakillik va ijro organlari tizimini yaratdi; Konstitutsiya vakillik organlarini hokimliklar deb atadi",
  "Qonun hokimni Kengash raisi qilib tayinladi; Konstitutsiya vakillik organlarini Kengashlar deb atadi", "A",
  "Darslikka ko‘ra, 1992-yil 4-yanvar qonuni mahalliy hokimiyatning ikki mustaqil organi — vakillik va ijro organlari tizimini yaratib, hokimlik va hokim lavozimini joriy etdi. Konstitutsiyaga ko‘ra esa avvalgi mahalliy vakillik organlarining nomi Kengashlar deb o‘zgartirildi. Demak, fikrdagi ikkala qism ham xato edi.",
  "Konstitutsiya Sovetlar nomini saqlamagan va vakillik organlarini hokimlik deb atamagan; hokim Kengash raisi emas, ijroiya hokimiyati rahbari.")
N(52, 4, ["42", "43", "56"], "tahlil", "27", "Grafik/jadval",
  "Jadvaldagi so‘roq belgisi qo‘yilgan kataklarga mos voqealar qaysi javobda to‘g‘ri berilgan?",
  "1992 — «Vatan taraqqiyoti» tuzildi; 1999 — «Fidokorlar» ta’sis etildi",
  "1992 — «Fidokorlar» ta’sis etildi; 1999 — «Vatan taraqqiyoti» tuzildi",
  "1992 — «Vatan taraqqiyoti» tuzildi; 1999 — ikki partiyaning qo‘shma qurultoyi",
  "1992 — «Fidokorlar» ta’sis etildi; 1999 — Ekologik harakat tashkil topdi", "A",
  "Darslikka ko‘ra, «Vatan taraqqiyoti» partiyasi 1992-yilda tashkil topgan, «Fidokorlar» milliy demokratik partiyasi esa 1999-yilda ta’sis etilgan. Ikki partiyaning qo‘shma qurultoyi 2000-yil aprelda bo‘lgan.",
  "Qo‘shma qurultoy 1999-yilda emas, 2000-yil aprelda; Ekologik harakat 2008-yil avgustda tashkil topgan; ikki partiya yillarini almashtirish — tipik xato.",
  rasm={"tur": "jadval", "ustunlar": ["Yil", "Ko‘ppartiyaviylik tarixidagi voqea"],
        "qatorlar": [["1991", "O‘zbekiston XDPga asos solindi"], ["1992", "?"],
                     ["1995", "«Adolat» SDP va Milliy tiklanish DP tuzildi"], ["1999", "?"],
                     ["2003", "O‘zLiDeP tashkil topdi"]]})
N(64, 4, ["10", "12", "18", "11", "09"], "tahlil", "23–24", "Taqqoslash",
  "Belgilarni Kengash va hokimlikka ajrating: 1) kollegial asosda ishlaydi; 2) rahbari Prezidentning joydagi vakili bo‘lishi mumkin; 3) asosiy shakli — sessiya; 4) hududdagi oliy mansabdor shaxs boshqaradi; 5) a’zolari 21 yoshdan saylanadi.",
  "Kengash — 1, 3, 5; hokimlik — 2, 4", "Kengash — 1, 3; hokimlik — 2, 4, 5", "Kengash — 1, 5; hokimlik — 2, 3, 4", "Kengash — 3, 5; hokimlik — 1, 2, 4", "A",
  "Xalq deputatlari Kengashlari jamoaviy (kollegial) asosda ishlaydi, asosiy shakli — sessiya, deputatlikka 21 yoshga to‘lgan fuqarolar saylanadi. Ijroiya hokimiyatini hududdagi oliy mansabdor shaxs — hokim boshqaradi; viloyat va Toshkent shahar hokimi Prezidentning shu joylardagi vakili hisoblanadi.",
  "Sessiya va kollegiallik hokimlikka emas, Kengashga xos; 21 yoshdan saylanish talabi Kengash deputatlariga tegishli, hokim esa tayinlanadi.")
N(72, 4, ["22", "31", "27"], "tahlil", "24–25", "Qo‘llash",
  "Mahallada fuqarolar yig‘ini raisi (oqsoqol) saylanmoqda. Darslik ma’lumotlariga ko‘ra (2017-yilgi farmondan keyingi holat) qaysi tavsif to‘g‘ri?",
  "Rais ikki yarim yilga saylanadi, yoshlar masalalari bo‘yicha maslahatchi uning o‘rinbosari bo‘ladi",
  "Rais besh yilga saylanadi, yoshlar masalalari bo‘yicha maslahatchi uning o‘rinbosari bo‘ladi",
  "Rais ikki yarim yilga saylanadi, uni Respublika kengashi raisi lavozimga tayinlaydi",
  "Rais besh yilga saylanadi, fuqarolar yig‘ini esa doimiy faoliyat ko‘rsatuvchi tuzilma bo‘ladi", "A",
  "105-moddaga ko‘ra fuqarolar yig‘ini raisni (oqsoqolni) va uning maslahatchilarini ikki yarim yilga saylaydi. 2017-yilgi farmondan keyin fuqarolar yig‘ini raisining o‘rinbosari — yoshlar masalalari bo‘yicha maslahatchi lavozimi joriy etildi.",
  "Besh yil — hokim va deputatlar muddati; raisni Respublika kengashi tayinlamaydi, uni yig‘in saylaydi; doimiy tuzilma — yig‘in emas, rais va maslahatchilar.")
N(61, 4, ["01", "03", "09"], "tahlil", "22–23", "Sabab-oqibat",
  "Zanjirni to‘ldiring. Sabab: eski vakillik tizimi yangi demokratik sharoitga mos emas edi. Jarayon: … . Natija: mahalliy davlat hokimiyati vakillik va ijroiya organlariga bo‘lindi.",
  "1992-yil 4-yanvar qonuni bilan hokimlik va hokim lavozimi joriy etildi",
  "1991-yil 18-noyabr qonunlari bilan Prezident saylovi tartibi belgilandi",
  "1999-yilgi qonun bilan o‘zini o‘zi boshqarish organlari maqomi belgilandi",
  "2017-yilgi farmon bilan fuqarolar yig‘inlarining Respublika kengashi tuzildi", "A",
  "Demokratik huquqiy davlat barpo etish uchun vakillik organlarining yangi sharoitga mos tizimini yaratish zarur edi. 1992-yil 4-yanvar qonuni hokimlik va hokim lavozimini joriy etib, mahalliy hokimiyatning ikki mustaqil organi — vakillik va ijro organlari tizimini yaratdi; Konstitutsiya bu bo‘linishni mustahkamladi.",
  "Saylov qonunlari, 1999-yilgi qonun va 2017-yilgi farmon mahalliy hokimiyatni vakillik va ijroiya organlariga ajratmagan — ular saylov tizimi va o‘zini o‘zi boshqarishga oid.")
N(68, 4, ["37", "34", "11"], "tahlil", "23–26", "Qo‘llash",
  "22 yoshli fuqaro deputatlikka nomzod bo‘lmoqchi. Darslikka ko‘ra u qaysi saylovda nomzod bo‘la oladi va bu saylov qaysi qonun bilan tartibga solinadi?",
  "Kengashlar saylovida; Kengashlarga saylov to‘g‘risidagi qonun bilan",
  "Oliy Majlis saylovida; Oliy Majlisga saylov to‘g‘risidagi qonun bilan",
  "Kengashlar saylovida; Prezident saylovi to‘g‘risidagi qonun bilan",
  "Oliy Majlis va Kengashlar saylovida; referendum to‘g‘risidagi qonun bilan", "A",
  "Kengashlarga 21 yoshga to‘lgan, Oliy Majlisga esa 25 yoshga to‘lgan fuqarolar deputat etib saylanadi, shuning uchun 22 yoshli fuqaro faqat viloyat, tuman va shahar Kengashlariga nomzod bo‘la oladi. Darslikka ko‘ra, bu talab «Xalq deputatlari viloyat, tuman va shahar Kengashlariga saylov to‘g‘risida»gi qonunda belgilangan.",
  "Oliy Majlisga saylanish uchun 25 yosh kerak; Prezident saylovi va referendum to‘g‘risidagi qonunlar Kengashlar saylovini tartibga solmaydi.")
N(67, 4, ["36"], "tahlil", "26", "Qo‘llash",
  "Saylovda ikki qoidabuzarlik qayd etildi: bir fuqaro ikki marta ovoz berdi, boshqasi esa byulletenni hammaning ko‘z oldida to‘ldirishga majbur qilindi. Bu holatlar saylovning qaysi tamoyillarini buzadi?",
  "Teng saylov huquqi va yashirin ovoz berish", "Umumiy saylov huquqi va to‘g‘ridan-to‘g‘ri saylov",
  "To‘g‘ridan-to‘g‘ri saylov va yashirin ovoz berish", "Teng saylov huquqi va umumiy saylov huquqi", "A",
  "Darslikka ko‘ra, saylovlar umumiy, teng, to‘g‘ridan-to‘g‘ri saylov huquqi asosida yashirin ovoz berish yo‘li bilan o‘tkaziladi va har bir saylovchi bir ovozga ega. Ikki marta ovoz berish «bir saylovchi — bir ovoz» qoidasini, ya’ni teng saylov huquqini buzadi; ochiq to‘ldirishga majburlash yashirin ovoz berish tamoyiliga zid.",
  "Umumiy saylov huquqi (18 yoshdan barcha fuqarolar) va to‘g‘ridan-to‘g‘ri saylov (vositachisiz saylash) bu holatlarda buzilmagan.")
N(63, 4, ["29", "14"], "tahlil", "23–25", "Qo‘llash",
  "2017-yilgi farmonga ko‘ra Navoiy viloyatidagi hududiy kengashga jamoatchilik asosida kim raislik qiladi va bu mansabdor shaxs qanday tartibda lavozimga kiradi?",
  "Viloyat hokimi; uni Prezident tayinlaydi", "Viloyat hokimi; uni viloyat Kengashi saylaydi",
  "Viloyat Kengashi raisi; uni Kengash sessiyasi saylaydi", "Fuqarolar yig‘ini raisi; uni yig‘in saylaydi", "A",
  "Darslikka ko‘ra, hududiy kengashlarga viloyatlar, Toshkent shahar, tumanlar va shaharlar hokimlari jamoatchilik asosida raislik qiladi. Viloyat hokimini esa O‘zbekiston Respublikasi Prezidenti qonunga muvofiq tayinlaydi va lavozimidan ozod etadi.",
  "Viloyat hokimini Kengash saylamaydi; viloyat Kengashi raisi va fuqarolar yig‘ini raisi hududiy kengashga raislik qilishi belgilanmagan.")
N(56, 4, ["46", "48", "45", "47"], "tahlil", "27–28", "Grafik/jadval",
  "Jadvalda nomi yashirilgan uch partiya berilgan. Partiyalarni aniqlab, qaysi xulosa to‘g‘ri ekanini toping.",
  "X 2008-yilda «Fidokorlar» bilan birlashgan, Z — sotsial-demokratik partiya",
  "Y 2000-yilda «Vatan taraqqiyoti» bilan birlashgan, Z — liberal partiya",
  "Z — mustaqillik davridagi ilk partiya, X — sotsial-demokratik partiya",
  "X — liberal-demokratik partiya, Y 2008-yilda «Fidokorlar» bilan birlashgan", "A",
  "X — Milliy tiklanish demokratik partiyasi (1995-yil iyun, milliy qadriyatlar), Y — O‘zLiDeP (2003-yil noyabr), Z — «Adolat» sotsial-demokratik partiyasi (1995-yil fevral). 2008-yil iyunda Milliy tiklanish va «Fidokorlar» birlashtirilgan, demak X va Z haqidagi xulosa to‘g‘ri.",
  "O‘zLiDeP birlashuvlarda qatnashmagan va liberal partiya — Y; ilk partiya — XDP; «Vatan taraqqiyoti» 2000-yilda «Fidokorlar» bilan birlashgan.",
  rasm={"tur": "jadval", "ustunlar": ["Partiya", "Tuzilgan vaqti", "Asosiy yo‘nalishi"],
        "qatorlar": [["X", "1995-yil iyun", "milliy an’ana va qadriyatlarni saqlash"],
                     ["Y", "2003-yil noyabr", "mulkdorlar, kichik biznes, ishbilarmonlar manfaati"],
                     ["Z", "1995-yil fevral", "ijtimoiy muammolarni hal etish; o‘rta sinf va ehtiyojmand aholi"]]})
N(69, 4, ["56", "44"], "tahlil", "27–28", "Xronologiya",
  "Qaysi voqea «Adolat» partiyasi tuzilganidan keyin, lekin O‘zLiDeP tashkil topishidan oldin sodir bo‘lgan?",
  "«Vatan taraqqiyoti» va «Fidokorlar» qo‘shma qurultoyi", "O‘zbekiston ekologik harakatining tashkil topishi",
  "O‘zbekiston XDPga asos solinishi", "Mahalla institutini takomillashtirish farmoni", "A",
  "«Adolat» 1995-yil fevralda, O‘zLiDeP 2003-yil noyabrda tuzilgan. Bu oraliqqa variantlar ichidan faqat 2000-yil apreldagi «Vatan taraqqiyoti» va «Fidokorlar» qo‘shma qurultoyi to‘g‘ri keladi.",
  "XDP 1991-yilda — oraliqdan oldin; Ekologik harakat (2008) va mahalla farmoni (2017) — oraliqdan keyin.")
N(66, 4, ["27", "10", "09", "20"], "tahlil", "23–25", "Taqqoslash",
  "Fuqarolar yig‘ini va xalq deputatlari Kengashini taqqoslang. Qaysi javobda ularning umumiy va farqli jihati to‘g‘ri ko‘rsatilgan?",
  "Ikkalasi to‘planib ish yuritadi; Kengash — davlat hokimiyati organi, yig‘in — o‘zini o‘zi boshqarish organi",
  "Ikkalasi davlat hokimiyati organi; farqi — yig‘in hokimga, Kengash esa Prezidentga bo‘ysunadi",
  "Ikkalasi hokim boshchiligida ishlaydi; farqi — Kengash sessiyasiz, yig‘in sessiyada ishlaydi",
  "Ikkalasi doimiy faoliyat ko‘rsatuvchi tuzilma; farqi — Kengash deputatlari 18 yoshdan saylanadi", "A",
  "Kengash ishining asosiy shakli sessiya bo‘lsa, fuqarolar yig‘ini ham ma’lum muddatda to‘planib ish yuritadi. Biroq Kengash — davlat hokimiyatining mahalliy vakillik organi, fuqarolar yig‘ini esa Konstitutsiyaning 105-moddasiga ko‘ra fuqarolarning o‘zini o‘zi boshqarish organi.",
  "Fuqarolar yig‘ini davlat hokimiyati organi emas; Kengashga hokim boshchilik qilmaydi; doimiy tuzilma — yig‘in emas, rais va maslahatchilar; deputatlikka saylanish yoshi — 21.")
N(71, 4, ["29", "28"], "tahlil", "25", "Fakt",
  "Fikr: «2017-yilgi farmon asosida tuzilgan Respublika kengashiga Prezident raislik qiladi, hududiy kengashlarga esa fuqarolar yig‘inlarining raislari raislik qiladi». Qaysi javobda xatolar to‘g‘ri tuzatilgan?",
  "Respublika kengashiga Bosh vazir, hududiy kengashlarga hokimlar va Jo‘qorg‘i Kenges raisi raislik qiladi",
  "Respublika kengashiga Oliy Majlis raisi, hududiy kengashlarga viloyat Kengashlari raislari raislik qiladi",
  "Respublika kengashiga Bosh vazir, hududiy kengashlarga yig‘inlarning yoshlar maslahatchilari raislik qiladi",
  "Respublika kengashiga Prezident, hududiy kengashlarga viloyat, tuman va shahar hokimlari raislik qiladi", "A",
  "Darslikka ko‘ra, Respublika kengashiga O‘zbekiston Respublikasi Bosh vaziri, hududiy kengashlarga esa Qoraqalpog‘iston Respublikasi Jo‘qorg‘i Kengesi raisi, viloyatlar, Toshkent shahar, tumanlar va shaharlar hokimlari jamoatchilik asosida raislik qiladi. Fikrning ikkala qismi ham xato edi.",
  "Prezident va Oliy Majlis raisi Respublika kengashiga raislik qilishi belgilanmagan; yoshlar maslahatchisi — fuqarolar yig‘inidagi lavozim, hududiy kengash raisi emas.")
N(58, 4, ["19", "18"], "tahlil", "24", "Qo‘llash",
  "Viloyatda huquqbuzarliklarning oldini olish dasturi tayyorlanmoqda. Darslikka ko‘ra viloyat hokimligi bu ishda qaysi organlar bilan hamkorlik qiladi va viloyat hokimi qanday maqomga ega?",
  "Sud, prokuratura, ichki ishlar, adliya organlari bilan; Prezidentning shu joydagi vakili",
  "Markaziy saylov komissiyasi va partiyalar bilan; viloyat Kengashining raisi",
  "Sud va prokuratura organlari bilan; Bosh vazirning shu joydagi vakili",
  "Fuqarolar yig‘inlari uyushmasi bilan; Oliy Majlisning shu joydagi vakili", "A",
  "Darslikka ko‘ra, mahalliy davlat hokimiyati organlari sud, prokuratura, ichki ishlar, adliya singari huquqni muhofaza qilish organlari bilan hamkorlikda ish olib boradi. Viloyat hokimlari va Toshkent shahar hokimi esa O‘zbekiston Prezidentining shu joylardagi vakili hisoblanadi.",
  "Markaziy saylov komissiyasi huquqni muhofaza qilish organi emas; viloyat hokimi Kengash raisi, Bosh vazir yoki Oliy Majlis vakili emas.")
N(74, 4, ["20", "21", "08"], "tahlil", "23–24", "Taqqoslash",
  "Xorijlik tadqiqotchi o‘z mamlakatidagi «mahalliy o‘zini o‘zi boshqarish»ni O‘zbekistondagi shunga o‘xshash institut bilan solishtirmoqda. Darslikka ko‘ra unga qaysi izoh to‘g‘ri?",
  "O‘zbekistonda u «fuqarolarning o‘zini o‘zi boshqarishi» deyiladi, organlari — fuqarolar yig‘inlari",
  "O‘zbekistonda ham u «mahalliy o‘zini o‘zi boshqarish» deyiladi, organlari — tuman Kengashlari",
  "O‘zbekistonda u «mahalliy davlat hokimiyati» deyiladi, organlari — hokimliklar",
  "O‘zbekistonda u «fuqarolarning o‘zini o‘zi boshqarishi» deyiladi, organlari — qishloq Kengashlari", "A",
  "Darslikka ko‘ra, jahonning deyarli barcha mamlakatlarida bu institut «mahalliy o‘zini o‘zi boshqarish», O‘zbekistonda esa «fuqarolarning o‘zini o‘zi boshqarishi» deb ataladi. 105-moddaga ko‘ra uning organlari — fuqarolarning yig‘inlari; qishloq, posyolka, ovul Kengashlaridan iborat quyi bo‘g‘in esa Konstitutsiya bilan olib tashlangan.",
  "Hokimlik va tuman Kengashi — davlat hokimiyati organlari; qishloq Kengashlari Konstitutsiyadan keyin saqlanmagan.")
N(73, 4, ["40", "41", "45", "46", "48"], "tahlil", "26–28", "Tushuncha",
  "XDP ijtimoiy himoyaga muhtojlar, «Adolat» o‘rta sinf va ehtiyojmandlar, Milliy tiklanish milliy qadriyatlar, O‘zLiDeP mulkdorlar va ishbilarmonlar manfaatini ifodalaydi. Bu holat ko‘ppartiyaviylikning qaysi xususiyatini ko‘rsatadi?",
  "Jamiyat taraqqiyoti fikrlar xilma-xilligiga asoslanib, turli qatlamlar manfaati turli partiyalarda ifodalanishini",
  "Partiyalar faqat ijtimoiy himoyaga muhtoj qatlam manfaatini turli usullarda himoya qilishini",
  "Har bir partiya butun jamiyat manfaatini birdek ifodalab, qatlamlarni farqlamasligini",
  "Partiyalar birlashib borishi natijasida yagona partiya tizimi shakllanayotganini", "A",
  "Darslikka ko‘ra, ko‘ppartiyaviylik — ikki yoki undan ortiq partiyaning faoliyati bo‘lib, jamiyat taraqqiyoti fikrlar xilma-xilligiga asoslanadi. Partiya esa muayyan ijtimoiy guruh yoki qatlam manfaatlarini himoya qiluvchi tashkilot; to‘rt partiyaning turli qatlamlarga tayanishi aynan shu xilma-xillikni ko‘rsatadi.",
  "O‘zLiDeP va Milliy tiklanish ijtimoiy himoyaga muhtojlarga tayanmaydi; partiya butun jamiyatni emas, uning bir qismini ifodalaydi; birlashuvlardan keyin ham bir necha partiya faoliyat yuritgan.")
N(65, 4, ["51", "53"], "tahlil", "29", "Taqqoslash",
  "2008-yilgi qonun va 2017-yil 22-dekabr Murojaatnomasidagi Ekologik harakatga oid yondashuvlarni taqqoslang. Qaysi javob to‘g‘ri?",
  "2008 — 15 o‘rin harakatning ichki qurultoyida to‘ldiriladi; 2017 — o‘rin saylovda teng raqobatda olinadi",
  "2008 — 15 o‘rin saylovda teng raqobatda olinadi; 2017 — o‘rin harakatning ichki qurultoyida to‘ldiriladi",
  "2008 — harakatga 30 o‘rin ajratiladi; 2017 — o‘rinlar soni 15 taga qisqartiriladi",
  "2008 — 15 o‘rin MSK qarori bilan beriladi; 2017 — harakat partiyaga qo‘shilib saylovga chiqadi", "A",
  "2008-yilgi qonunga ko‘ra Qonunchilik palatasining 15 deputati O‘zbekiston ekologik harakatidan, uning o‘z ichki qurultoyidan saylanadigan bo‘ldi. 2017-yil 22-dekabrdagi Murojaatnomada esa bu 15 o‘rinni oldindan belgilamasdan, harakat boshqa partiyalar bilan teng raqobatda saylovlar orqali deputatlik o‘rniga erishishi taklif etildi.",
  "Ikki yondashuvni almashtirish — tipik xato; 30 o‘rin, MSK qarori va partiyaga qo‘shilish darslikda yo‘q.")

# ---------------- 5-daraja ----------------
K(94, 5, S, ["56", "44", "48", "47", "52"], "tahlil", "27–29", "Qo‘shma qurultoy bilan O‘zLiDeP o‘rnini almashtirish 2000 va 2003-yillarni chalkashtirishdir; Ekologik harakatni iyundagi birlashuvdan oldin qo‘yish oylarni bilmaslikdan kelib chiqadi.",
  ms="xronologik",
  izoh="2000-yil aprelda «Vatan taraqqiyoti» va «Fidokorlar» qo‘shma qurultoyi bo‘lgan, O‘zLiDeP esa 2003-yil noyabrda tuzilgan. 2008-yilda ikki voqea bor: iyunda «Fidokorlar» va «Milliy tiklanish» birlashuv qurultoyi, avgustda Ekologik harakat tashkil topgan. Demak, to‘g‘ri tartib: qo‘shma qurultoy → O‘zLiDeP → «Milliy tiklanish» bilan birlashuv → Ekologik harakat. Oxirgi ikki voqea bir yilda bo‘lgani uchun oyini bilish hal qiluvchi ahamiyatga ega.")
N(22, 5, ["21", "08", "27", "22"], "tahlil", "23–24", "Manba tahlili",
  "«Shaharcha, qishloq va ovullarda, shuningdek, ular tarkibidagi mahallalarda hamda shaharlardagi mahallalarda fuqarolarning yig‘inlari o‘zini o‘zi boshqarish organlari…» (105-modda). Normani mavzu ma’lumotlari bilan bog‘lab, to‘g‘ri xulosani toping.",
  "Konstitutsiya olib tashlagan quyi bo‘g‘in Kengashlari o‘rnini shu hududlarda fuqarolar yig‘inlari egalladi",
  "Fuqarolar yig‘inlari davlat hokimiyatining vakillik organi bo‘lib, raisini tuman hokimi tayinlaydi",
  "Norma faqat shaharlarga tegishli; qishloq va ovullarda xalq deputatlari Kengashlari saqlanib qoldi",
  "Fuqarolar yig‘ini doimiy tuzilma bo‘lib, rais va maslahatchilar hokim kabi besh yilga saylanadi", "A",
  "Parchada o‘zini o‘zi boshqarish organlari tuziladigan hududlar — shaharcha, qishloq, ovul va mahallalar sanalgan. Konstitutsiyagacha qishloq, posyolka va ovul Kengashlari vakillik tizimining quyi bo‘g‘ini edi; Konstitutsiya bu bo‘g‘inni olib tashlab, o‘rniga fuqarolarning o‘zini o‘zi boshqarish organlarini belgiladi. Demak, aynan shu hududlarda boshqaruv fuqarolar yig‘inlariga o‘tdi. Yig‘in davlat organi emas, raisni u ikki yarim yilga o‘zi saylaydi.",
  "Yig‘in raisini hokim tayinlamaydi; norma qishloq va ovullarni ham qamraydi, ularda Kengashlar saqlanmagan; doimiy tuzilma — rais va maslahatchilar, muddat — ikki yarim yil.",
  ms="manba")
N(27, 5, ["40", "50"], "baholash", "26–29", "Manba tahlili",
  "Fikr: «Jamiyatda siyosiy partiyalarning erkin faoliyat ko‘rsatishi demokratik huquqiy davlat barpo etishning asosiy garovidir». Muallif mantiqiga ko‘ra qaysi holat demokratik huquqiy davlat barpo etish jarayoniga eng mos keladi?",
  "Bir necha partiya o‘z dasturi bilan saylovda raqobatlashib, vakillik organlariga deputat kiritadi",
  "Saylovda faqat bitta partiya nomzodlari qatnashib, qolgan partiyalar kuzatuvchi bo‘lib qoladi",
  "Partiyalar faoliyati cheklanib, vakillik organlaridagi o‘rinlar oldindan taqsimlab qo‘yiladi",
  "Barcha partiyalar birlashib, jamiyatda yagona g‘oya va yagona dastur qaror topadi", "A",
  "Muallif partiyalarning erkin faoliyatini demokratik huquqiy davlatning garovi deb biladi. Darslikka ko‘ra, saylovlarning ko‘ppartiyaviylik asosida o‘tkazilishi demokratiyaning asosiy mezonlaridan biri, partiya mavqeini esa vakillik organlariga saylovdagi natijasi belgilaydi. Shuning uchun partiyalarning saylovdagi erkin raqobati bu fikrga to‘liq mos keladi. Yagona g‘oya yoki oldindan taqsimlangan o‘rinlar fikrlar xilma-xilligiga zid.",
  "Bitta partiya nomzodlari, o‘rinlarni oldindan taqsimlash va yagona g‘oya ko‘ppartiyaviylik hamda fikrlar xilma-xilligini inkor etadi.",
  ms="manba")
N(28, 5, ["45", "40"], "tahlil", "27", "Manba tahlili",
  "«…partiyalarning asosiy maqsadi jamiyatdagi ijtimoiy muammolarni hal etishga qaratilgan. Partiya shuning uchun ham rivojlangan mamlakatlardagi … partiyalar bilan aloqalarni yo‘lga qo‘yishga … intilmoqda». Parcha qaysi partiyaga oid va undagi bog‘lanish qanday?",
  "«Adolat» SDP; sotsial-demokratik maqsad — sabab, xalqaro aloqalar — oqibat",
  "O‘zLiDeP; liberal maqsad — sabab, xalqaro aloqalar — oqibat",
  "«Adolat» SDP; xalqaro aloqalar — sabab, partiyaning tuzilishi — oqibat",
  "XDP; ijtimoiy himoya maqsadi — sabab, parlament fraksiyasi — oqibat", "A",
  "Parchada sotsial-demokratik partiyalarning maqsadi — ijtimoiy muammolarni hal etish deb ko‘rsatilgan; darslikda bu tavsif O‘zbekiston «Adolat» sotsial-demokratik partiyasiga berilgan. «Shuning uchun ham» birikmasi sababni (umumiy sotsial-demokratik maqsad) oqibat bilan (rivojlangan mamlakatlardagi shu yo‘nalishdagi partiyalar bilan aloqa) bog‘laydi. Xalqaro aloqalar partiya tuzilishining sababi emas, balki uning maqsadidan kelib chiqadigan intilish.",
  "O‘zLiDeP mulkdorlar va ishbilarmonlarga tayanadi; XDP ijtimoiy himoyaga muhtojlarni himoya qiladi, lekin parchadagi xalqaro sotsial-demokratik aloqalar unga tegishli emas; sabab va oqibatni almashtirish — mantiqiy xato.",
  ms="manba")
N(30, 5, ["35", "36"], "tahlil", "26", "Manba tahlili",
  "«Markaziy saylov komissiyasi va uning a’zolari o‘z faoliyatini har qanday davlat organlari, jamoat birlashmalari va mansabdor shaxslardan mustaqil holda amalga oshiradi». Bu qoida nimaga xizmat qiladi va komissiya qachondan doimiy organ?",
  "Saylovni hokimiyat va partiyalar ta’siridan holi tashkil etishga; 2014-yildan",
  "Saylovni davlat organlari nazoratida o‘tkazishga; 1998-yildan",
  "Saylov natijalarini Oliy Majlis tasdig‘iga topshirishga; 2014-yildan",
  "Saylovni hokimiyat va partiyalar ta’siridan holi tashkil etishga; 1998-yildan", "A",
  "Parchada komissiyaning davlat organlari, jamoat birlashmalari (jumladan, siyosiy partiyalar) va mansabdor shaxslardan mustaqilligi mustahkamlangan — bu saylovlarni xolis tashkil etishning sharti. Darslikka ko‘ra komissiya 1998-yildan mustaqil muvaqqat organ sifatida faoliyat boshlagan, 2014-yildan esa doimiy organ sifatida tashkil etilgan. Shuning uchun to‘g‘ri javob ham maqsadni, ham 2014-yilni to‘g‘ri ko‘rsatishi kerak.",
  "1998-yil — komissiya muvaqqat organ sifatida ish boshlagan yil; davlat organlari nazorati va Oliy Majlis tasdig‘i parchadagi mustaqillik qoidasiga zid.",
  ms="manba")
N(75, 5, ["15", "09", "14"], "tahlil", "23", "Manba tahlili",
  "«Tuman va shaharlarning hokimlari tegishli viloyat hokimi tomonidan tayinlanadi va lavozimidan ozod qilinadi hamda tegishli xalq deputatlari Kengashi tomonidan tasdiqlanadi». Parchadagi tartib haqida qaysi xulosa to‘g‘ri?",
  "Tayinlashda ijroiya va vakillik organlari ishtirok etadi: hokim tayinlaydi, Kengash tasdiqlaydi",
  "Tuman hokimini aholi bevosita saylaydi, viloyat hokimi faqat natijani tasdiqlaydi",
  "Tuman hokimini Kengash sessiyasi saylaydi, viloyat hokimi uni ozod eta olmaydi",
  "Tuman hokimini Prezident tayinlaydi, Kengash bu jarayonda umuman ishtirok etmaydi", "A",
  "Parchaga ko‘ra tuman va shahar hokimini ijroiya hokimiyatining yuqori bo‘g‘ini — viloyat hokimi tayinlaydi va ozod qiladi, vakillik organi — tegishli Kengash esa tasdiqlaydi. Demak, mahalliy hokimiyatning ikki mustaqil organi — vakillik va ijroiya organlari bu jarayonda birgalikda ishtirok etadi. Prezident esa faqat viloyat va Toshkent shahar hokimlarini tayinlaydi.",
  "Hokim saylanmaydi, tayinlanadi; ozod qilish huquqi viloyat hokimida; Prezident tuman hokimini bevosita tayinlamaydi.",
  ms="manba")
N(77, 5, ["28", "29", "30"], "baholash", "25", "Taqqoslash",
  "2017-yilgi farmondan keyin Respublika kengashiga Bosh vazir, hududiy kengashlarga hokimlar jamoatchilik asosida raislik qiladi; kengashlarda yoshlar, diniy-ma’rifiy, keksalar ishlari bo‘yicha rais o‘rinbosarlari joriy etildi. Bu faktlar qaysi umumiy xulosaga olib keladi?",
  "Fuqarolar yig‘inlari faoliyati davlat rahbarlari ishtirokida respublika va hududiy darajada muvofiqlashtiriladi",
  "Fuqarolar yig‘inlari davlat hokimiyatining vakillik organlariga aylantirilib, Kengashlar o‘rnini egalladi",
  "Fuqarolar yig‘ini raislari endi saylanmaydigan, hokimlar tomonidan tayinlanadigan bo‘ldi",
  "Mahalla tizimi faqat yoshlar masalalari bilan shug‘ullanadigan tor sohaviy tuzilmaga aylandi", "A",
  "Darslikka ko‘ra, 2017-yilgi farmon asosida fuqarolar yig‘inlarining uyushmasi sifatida o‘zini o‘zi boshqarish organlari faoliyatini muvofiqlashtiruvchi Respublika kengashi tashkil etildi. Unga Bosh vazir, hududiy kengashlarga hokimlar jamoatchilik asosida raislik qiladi, turli yo‘nalishlar bo‘yicha rais o‘rinbosarlari joriy etildi. Demak, faktlar mahalla tizimining davlat rahbarlari ishtirokida muvofiqlashtirilishini ko‘rsatadi. Yig‘inlar esa o‘zini o‘zi boshqarish organi bo‘lib qoldi, raislar avvalgidek saylanadi.",
  "Yig‘inlar vakillik organiga aylanmagan; rais tayinlanmaydi, saylanadi; rais o‘rinbosarlari faqat yoshlar emas, diniy-ma’rifiy, keksalar va faxriylar ishlari bo‘yicha ham joriy etilgan.",
  ms="kop_faktli")
N(78, 5, ["14", "18", "15", "12"], "baholash", "23–24", "Taqqoslash",
  "Faktlar: viloyat hokimini Prezident tayinlaydi; viloyat hokimi Prezidentning shu joydagi vakili; tuman hokimini viloyat hokimi tayinlaydi; hokim — hududdagi oliy mansabdor shaxs. Bu faktlardan qaysi xulosa kelib chiqadi?",
  "Ijroiya hokimiyati Prezidentdan viloyat va tumangacha tayinlash zanjiri orqali tuzilgan",
  "Hokimlar aholi tomonidan bevosita saylanadigan vakillik organining rahbarlaridir",
  "Viloyat hokimi faqat viloyat Kengashiga bo‘ysunadi, Prezident bilan bog‘lanmagan",
  "Tuman hokimlari ham Prezident tomonidan bevosita tayinlanib, uning vakili hisoblanadi", "A",
  "Viloyat hokimini Prezident tayinlaydi va u Prezidentning joydagi vakili hisoblanadi; tuman va shahar hokimini esa viloyat hokimi tayinlaydi. Bu bo‘g‘inlar yuqoridan pastga yagona tayinlash zanjirini hosil qiladi, har bir bo‘g‘inda hokim hududdagi oliy mansabdor shaxs. Hokimlar saylanmaydi va vakillik organi emas — ular ijroiya hokimiyatiga kiradi.",
  "Hokimlar saylanmaydi; viloyat hokimi Prezident vakili, demak u bilan bevosita bog‘liq; tuman hokimini Prezident emas, viloyat hokimi tayinlaydi.",
  ms="kop_faktli")
N(79, 5, ["41", "50", "40"], "baholash", "27–29", "Taqqoslash",
  "XDP 1991-yilda tuzilgan, besh marotaba Prezident saylovlarida hamda parlament saylovlarida qatnashib, parlamentda o‘z fraksiyasini tuzgan. Partiya mavqeining asosiy mezonini hisobga olsak, qaysi xulosa asosli?",
  "XDP saylovlarda muntazam qatnashib, siyosiy tizimda o‘z o‘rnini mustahkamlagan partiya",
  "XDP 2000-yilda «Fidokorlar» bilan birlashib, mustaqil faoliyatini to‘xtatgan partiya",
  "XDPning mavqei saylov natijasi bilan emas, eng qadimiy partiya ekani bilan belgilanadi",
  "XDP faqat mahalliy Kengashlar saylovida qatnashib, parlamentga kira olmagan partiya", "A",
  "Darslikka ko‘ra, partiyaning jamiyatdagi mavqeini belgilovchi asosiy mezon — vakillik organlariga saylovlardagi natijasi. XDP tashkil etilganidan beri besh marotaba Prezident saylovlarida va parlament saylovlarida qatnashib, parlamentda o‘z fraksiyasini tuzishga erishgan. Bu dalillar birgalikda partiyaning siyosiy tizimda mustahkam o‘rin egallaganini ko‘rsatadi.",
  "«Fidokorlar» XDP bilan emas, «Vatan taraqqiyoti» bilan birlashgan; mavqe mezoni — tuzilgan yil emas, saylov natijasi; XDP parlamentda fraksiya tuzgan.",
  ms="kop_faktli")
N(80, 5, ["57", "03", "08", "24", "26"], "baholash", "22–25", "Taqqoslash",
  "Qaysi xulosa 1992–2017-yillardagi mahalliy boshqaruv o‘zgarishlarini to‘g‘ri umumlashtiradi?",
  "Avval vakillik va ijroiya tizimi qayta qurildi, so‘ng o‘zini o‘zi boshqarishning huquqiy asosi kengaytirildi",
  "Avval fuqarolar yig‘inlari tuzildi, so‘ng ular hokimliklarga aylantirilib, davlat organiga o‘tkazildi",
  "Avval hokimliklar tuzildi, so‘ng 2017-yilgi farmon bilan ular tugatilib, vakolati Kengashlarga berildi",
  "Davr davomida Sovetlar tizimi o‘zgarmay saqlanib, faqat organlarning nomlari almashtirildi", "A",
  "1992-yil 4-yanvar qonuni hokimlik va hokim lavozimini joriy etdi, Konstitutsiya vakillik organlarini Kengashlar deb atab, ikki bo‘g‘inli tizimni mustahkamladi. Shundan so‘ng fuqarolarning o‘zini o‘zi boshqarish organlari haqida 1999 va 2004-yillarda qonunlar qabul qilindi, 2017-yilda mahalla institutini takomillashtirish farmoni imzolandi. Demak, avval davlat hokimiyatining mahalliy tizimi, keyin esa o‘zini o‘zi boshqarish tizimi bosqichma-bosqich mustahkamlandi.",
  "Fuqarolar yig‘inlari hokimlikka aylantirilmagan; 2017-yilgi farmon hokimliklarni tugatmagan; yangi organlar Sovetlardan demokratik mohiyati bilan tubdan farq qiladi.",
  ms="kop_faktli")
N(81, 5, ["04", "03", "05"], "tahlil", "22", "Taqqoslash",
  "1992-yilda hokimlar ilk bor Toshkent shahrida, 12 viloyatda, 163 qishloq tumani, 18 shahar tumani va 120 shaharda tayinlanib, hokimiyatlar tuzildi. Bu ma’lumot va 1992-yil 4-yanvar qonunidan qaysi xulosa kelib chiqadi?",
  "Yangi ijroiya tizimi qonun qabul qilingan yilning o‘zida viloyatdan tuman va shahargacha joriy etildi",
  "Hokimlar faqat viloyat markazlarida tayinlanib, tumanlarda eski ijroiya tizimi saqlandi",
  "Hokimlar 1992-yilda aholining bevosita ovozi bilan saylanib, keyin Kengashda tasdiqlandi",
  "Hokimliklar Konstitutsiyaning XXI bobi asosida tuzilgandan keyingina qonun qabul qilindi", "A",
  "1992-yil 4-yanvar qonuni hokimlik va hokim lavozimini joriy etgan. O‘sha yili hokimlar Toshkent shahri va 12 viloyatdan tortib 163 qishloq tumani, 18 shahar tumani va 120 shahargacha tayinlanib, hokimiyatlar tuzilgan. Demak, yangi ijroiya tizimi qisqa vaqtda barcha bo‘g‘inlarda joriy etildi; hokimlar saylanmagan, balki tayinlangan va tasdiqlangan.",
  "Hokimlar tumanlarda ham tayinlangan; ular saylanmagan; qonun hokimliklar tuzilishidan oldin, 1992-yil yanvarda qabul qilingan.",
  ms="kop_faktli")
N(83, 5, ["53", "40", "51"], "baholash", "26–29", "Sabab-oqibat",
  "2017-yil 22-dekabr Murojaatnomasida Ekologik harakatning 15 o‘rnini oldindan belgilamaslik taklif etildi. Darslik mantiqiga ko‘ra bu taklifning eng asosli sababi qaysi?",
  "Saylovlarning ko‘ppartiyaviylik va teng raqobat asosida o‘tishi demokratiyaning asosiy mezoni hisoblanadi",
  "Ekologik harakat 2008-yilda boshqa partiyalar bilan birlashib, alohida tashkilot bo‘lmay qolgan edi",
  "Harakat deputatlari ichki qurultoyda emas, Markaziy saylov komissiyasi qarori bilan saylanar edi",
  "Ekologik harakat tabiiy resurslarni muhofaza qilish maqsadidan voz kechgan edi", "A",
  "Darslikka ko‘ra, hozirgi davrda demokratiyaning asosiy mezonlaridan biri — saylovlarning ko‘ppartiyaviylik asosida o‘tkazilishi. 2008-yilgi qonun Ekologik harakatga 15 o‘rinni uning ichki qurultoyidagi saylov orqali kafolatlagan edi, ya’ni bu o‘rinlar umumiy saylovdagi raqobatdan tashqarida qolgan. Murojaatnomadagi taklif harakatni boshqa partiyalar bilan teng sharoitga qo‘yib, saylovlarni raqobat tamoyiliga moslashtiradi.",
  "Ekologik harakat partiyalar bilan birlashmagan (2008-yil iyunda «Fidokorlar» va «Milliy tiklanish» birlashgan); 15 deputat ichki qurultoyda saylangan; harakat maqsadidan voz kechgani darslikda aytilmaydi.",
  ms="sabab_oqibat")
N(84, 5, ["08", "21", "24"], "tahlil", "23–24", "Sabab-oqibat",
  "Zanjirni tiklang. Sabab: Konstitutsiya quyi bo‘g‘in Kengashlarini olib tashladi. Jarayon: … . Natija: 1999-yilda «Fuqarolarning o‘zini o‘zi boshqarish organlari to‘g‘risida»gi qonun qabul qilindi. Bo‘sh bo‘g‘inga qaysi jarayon mos?",
  "Fuqarolar yig‘inlari o‘zini o‘zi boshqarish organi sifatida konstitutsiyaviy maqom oldi",
  "Qishloq va ovullarda hokimliklarning ijroiya apparati quyi bo‘g‘in sifatida tuzildi",
  "Markaziy saylov komissiyasi mustaqil muvaqqat organ sifatida faoliyat boshladi",
  "Fuqarolar yig‘inlarining uyushmasi sifatida Respublika kengashi tashkil etildi", "A",
  "Konstitutsiya quyi bo‘g‘in — qishloq, posyolka, ovul Kengashlarini olib tashlab, o‘rniga fuqarolarning o‘zini o‘zi boshqarish organlarini belgiladi. 105-moddaga ko‘ra shaharcha, qishloq, ovul va mahallalardagi fuqarolar yig‘inlari shunday organ bo‘ldi, ya’ni ularning huquqiy zamini mustahkamlandi. Shu konstitutsiyaviy asosni rivojlantirib, 1999-yilda maxsus qonun qabul qilindi.",
  "Hokimliklar quyi bo‘g‘in o‘rnini egallamagan; MSK (1998) saylovga oid va zanjirga aloqasiz; Respublika kengashi 2017-yilda — natijadan keyin tuzilgan.",
  ms="sabab_oqibat")
N(85, 5, ["49", "50", "40"], "tahlil", "28–29", "Sabab-oqibat",
  "Partiyalar rivoji uchun huquqiy asos yaratilgan, biroq partiya mavqeining asosiy mezoni — saylov natijasi. Bu ikki fikr qanday bog‘langan?",
  "Qonunlar partiyalarning erkin faoliyatiga sharoit yaratadi, jamiyatdagi o‘rnini esa saylovchilar ovozi belgilaydi",
  "Konstitutsiyaviy qonun har bir partiyaga parlamentda teng sonli o‘rinni oldindan kafolatlab beradi",
  "Moliyalashtirish to‘g‘risidagi qonun partiya mavqeini uning mablag‘i hajmiga bog‘lab qo‘yadi",
  "Partiyaning mavqei qaysi qonun asosida ro‘yxatdan o‘tgani bilan oldindan belgilanadi", "A",
  "Darslikka ko‘ra, Konstitutsiya, «Siyosiy partiyalar to‘g‘risida»gi, «Siyosiy partiyalarni moliyalashtirish to‘g‘risida»gi qonunlar va Konstitutsiyaviy qonun partiyalar rivojining huquqiy asosini tashkil etadi. Biroq partiyaning jamiyatdagi mavqeini belgilovchi asosiy mezon — davlat hokimiyati vakillik organlariga saylovlarda erishgan natijasi. Demak, qonunlar faoliyat uchun sharoit yaratadi, mavqeni esa saylovdagi raqobat belgilaydi.",
  "Partiyalarga o‘rin kafolatlanishi, mavqening mablag‘ yoki ro‘yxatdan o‘tish asosiga bog‘liqligi darslikda aytilmaydi — bu saylov natijasi mezoniga zid.",
  ms="sabab_oqibat")
N(87, 5, ["51", "52"], "tahlil", "29", "Sabab-oqibat",
  "2008-yilgi qonun Qonunchilik palatasining 15 o‘rnini O‘zbekiston ekologik harakatiga belgiladi. Harakatning maqsadlarini hisobga olsak, bu qarorning mantiqiy asosi qaysi?",
  "Atrof-muhit, aholi salomatligi va tabiiy resurslar muhofazasi manfaatlarini parlamentda ifodalash",
  "Harakatni mustaqillik davrida tuzilgan eng qadimiy siyosiy tashkilot sifatida taqdirlash",
  "Harakatning «Fidokorlar» partiyasi bilan birlashuvi natijasida yangi fraksiya tuzish",
  "Markaziy saylov komissiyasi vazifalarining bir qismini harakatga topshirish", "A",
  "Darslikka ko‘ra, Ekologik harakat fuqarolarning qulay atrof-muhitda yashashi, aholi salomatligini yaxshilash, tabiiy resurslarni muhofaza qilish va oqilona foydalanish huquqlarini ta’minlashga qaratilgan. 2008-yilgi qonun bilan harakatga Qonunchilik palatasida 15 o‘rin ajratilgani bu manfaatlarning qonunchilik jarayonida alohida ifodalanishiga imkon berdi. Harakat 2008-yil avgustda tuzilgan, demak u eng qadimiy tashkilot emas.",
  "Eng qadimiy partiya — 1991-yilda tuzilgan XDP; «Fidokorlar» «Milliy tiklanish» bilan birlashgan; harakat saylovni tashkil etmaydi.",
  ms="sabab_oqibat")
N(88, 5, ["56", "43", "45", "33", "35"], "tahlil", "22–29", "Xronologiya",
  "Qaysi juftlikda birinchi voqea ikkinchisidan keyin sodir bo‘lgan?",
  "«Fidokorlar» partiyasining ta’sis etilishi — «Adolat» partiyasining tuzilishi",
  "Referendum to‘g‘risidagi qonun — hokimlik joriy etilgan qonun",
  "MSKning muvaqqat organ sifatida ish boshlashi — «Fidokorlar» partiyasining ta’sisi",
  "«Fidokorlar» va «Milliy tiklanish» birlashuvi — Ekologik harakatning tashkil topishi", "A",
  "«Fidokorlar» 1999-yilda ta’sis etilgan, «Adolat» esa 1995-yil fevralda tuzilgan — birinchi voqea haqiqatan keyin bo‘lgan. Referendum qonuni (1991-yil 18-noyabr) hokimlik qonunidan (1992-yil 4-yanvar) oldin, Markaziy saylov komissiyasi 1998-yildan ish boshlagan — «Fidokorlar»dan oldin. 2008-yilda birlashuv qurultoyi iyunda, Ekologik harakat avgustda tuzilgan, shuning uchun bu juftlikda ham birinchi voqea oldin sodir bo‘lgan.",
  "Qolgan juftliklarda birinchi voqea ikkinchisidan oldin: 1991 < 1992, 1998 < 1999, 2008-yil iyun < 2008-yil avgust.",
  ms="xronologik")
N(90, 5, ["56", "35", "43", "48", "52"], "tahlil", "26–29", "Xronologiya",
  "Markaziy saylov komissiyasi muvaqqat organ sifatida ishlagan davrda (1998–2014-yillar) sodir bo‘lgan voqealar qaysi qatorda to‘liq to‘g‘ri berilgan?",
  "«Fidokorlar» ta’sisi, O‘zLiDeP tuzilishi, Ekologik harakat tashkil topishi",
  "XDPga asos solinishi, qo‘shma qurultoy, O‘zLiDeP tuzilishi",
  "Rais saylovi to‘g‘risidagi qonun, Ekologik harakat, mahalla farmoni",
  "O‘zini o‘zi boshqarish organlari qonuni, «Vatan taraqqiyoti» tuzilishi, 2008-yilgi birlashuv", "A",
  "Komissiya 1998-yildan muvaqqat, 2014-yildan doimiy organ bo‘lgan. «Fidokorlar» 1999-yilda, O‘zLiDeP 2003-yilda, Ekologik harakat 2008-yilda tuzilgan — uchalasi ham shu davrga tushadi. Boshqa qatorlarda bittadan voqea oraliqdan tashqarida: XDP — 1991, mahalla farmoni — 2017, «Vatan taraqqiyoti» — 1992-yil.",
  "XDP (1991) va «Vatan taraqqiyoti» (1992) oraliqdan oldin, mahalla farmoni (2017) oraliqdan keyin.",
  ms="xronologik")
N(91, 5, ["45", "46", "41", "44"], "baholash", "27–28", "Xronologiya",
  "Matn: «1991-yil noyabrida tuzilgan XDP mustaqillik davridagi ilk partiya bo‘ldi. 1992-yilda tuzilgan «Vatan taraqqiyoti» 2000-yilda «Fidokorlar» bilan birlashdi. 1995-yil iyunda «Adolat» SDP, shu yilning fevralida esa Milliy tiklanish DP tuzildi». Matndagi xato qaysi?",
  "Uchinchi gapda oylar almashgan: «Adolat» fevralda, Milliy tiklanish iyunda tuzilgan",
  "Birinchi gapda: mustaqillik davridagi ilk partiya «Vatan taraqqiyoti» bo‘lgan",
  "Ikkinchi gapda: «Vatan taraqqiyoti» va «Fidokorlar» 2008-yilda birlashgan",
  "Ikkinchi gapda: «Vatan taraqqiyoti» «Milliy tiklanish» bilan birlashgan", "A",
  "Darslikka ko‘ra, XDPga 1991-yil noyabrida asos solingan va u mustaqillik davridagi ilk partiya. «Vatan taraqqiyoti» 1992-yilda tuzilgan va 2000-yil aprelda «Fidokorlar» bilan qo‘shma qurultoyda birlashgan — ikkinchi gap ham to‘g‘ri. «Adolat» SDP esa 1995-yil fevralda, Milliy tiklanish DP 1995-yil iyunda tuzilgan, demak uchinchi gapda oylar almashtirilgan.",
  "2008-yilda «Fidokorlar» «Milliy tiklanish» bilan birlashgan, «Vatan taraqqiyoti» bilan emas; ilk partiya — XDP.",
  ms="ziddiyat")
N(98, 5, ["08", "07", "12"], "baholash", "22–23", "Tushuncha",
  "Birinchi o‘quvchi: «Konstitutsiya quyi bo‘g‘in Kengashlarini olib tashlab, qishloqlarda boshqaruvni hokimliklarga topshirdi». Ikkinchisi: «Konstitutsiya quyi bo‘g‘in o‘rniga fuqarolarning o‘zini o‘zi boshqarish organlarini belgiladi». Qaysi baho to‘g‘ri?",
  "Ikkinchisi haq; quyi bo‘g‘in o‘rniga hokimlik emas, o‘zini o‘zi boshqarish organlari tuzilgan",
  "Birinchisi haq; ikkinchisi Konstitutsiyagacha bo‘lgan uch bo‘g‘inli tizimni tasvirlagan",
  "Ikkalasi haq, chunki hokimlik ham, fuqarolar yig‘ini ham o‘zini o‘zi boshqarish organi",
  "Ikkalasi xato, chunki Konstitutsiya uch bo‘g‘inli tizimni o‘zgarishsiz saqlab qolgan", "A",
  "Konstitutsiya mahalliy vakillik organlarining ikki bo‘g‘inli tizimini mustahkamlab, quyi bo‘g‘in — qishloq, posyolka, ovul Kengashlarini olib tashladi va ularning o‘rniga fuqarolarning o‘zini o‘zi boshqarish organlari tuziladigan bo‘ldi. Hokimlik esa davlat hokimiyatining ijroiya organi, o‘zini o‘zi boshqarish organi emas. Shu sababli birinchi o‘quvchi quyi bo‘g‘in o‘rnini egallagan organni noto‘g‘ri ko‘rsatgan.",
  "Uch bo‘g‘inli tizim Konstitutsiyagacha bo‘lgan va saqlanmagan; hokimlik o‘zini o‘zi boshqarish organi emas.",
  ms="ziddiyat")
N(100, 5, ["33", "34", "35", "37"], "baholash", "25–26", "Fakt",
  "Matn: «Saylov tizimini yo‘lga qo‘yish uchun 1991-yil 18-noyabrda Oliy Majlisga saylov to‘g‘risidagi qonun qabul qilindi. Markaziy saylov komissiyasi 1998-yildan muvaqqat, 2014-yildan doimiy organ. Prezidentlikka 35 yoshdan kam bo‘lmagan fuqaro saylanadi». Xato qaysi gapda va qanday tuzatiladi?",
  "Birinchi gapda: 1991-yil 18-noyabrda referendum va Prezident saylovi to‘g‘risidagi qonunlar qabul qilingan",
  "Ikkinchi gapda: komissiya 1998-yildan doimiy, 2014-yildan esa muvaqqat organ bo‘lgan",
  "Uchinchi gapda: Prezidentlikka 25 yoshga to‘lgan fuqaro saylanishi mumkin",
  "Ikkinchi gapda: komissiya 1991-yildan boshlab doimiy organ sifatida ishlagan", "A",
  "Darslikka ko‘ra, saylov tizimini yo‘lga qo‘yish maqsadida 1991-yil 18-noyabrda «O‘zbekiston Respublikasining referendumi to‘g‘risida» va «O‘zbekiston Respublikasi Prezidenti saylovi to‘g‘risida»gi qonunlar qabul qilingan; Oliy Majlisga saylov to‘g‘risidagi qonun 90-yillar boshida keyinroq qabul qilingan. Ikkinchi va uchinchi gaplar darslikka mos: komissiya 1998-yildan muvaqqat, 2014-yildan doimiy organ, Prezidentlikka 35 yoshdan kam bo‘lmagan fuqaro saylanadi.",
  "Komissiya maqomlari yillarini almashtirish yoki 1991-yilni ko‘rsatish darslikka zid; 25 yosh — Oliy Majlisga saylanish yoshi.",
  ms="ziddiyat")

# ---------------- yozish ----------------
hamma = []
for d in range(1, 6):
    json.dump(Q[d], open(f"{P}/qism_{d}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    hamma += Q[d]
    print(d, len(Q[d]))
json.dump(hamma, open(f"{P}/yakuniy_xom.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
ids = sorted(t["asl_id"] for t in hamma)
assert len(set(ids)) == 100 == len(ids), (len(ids), len(set(ids)))
au = {a["asl_id"]: a for a in json.load(open(f"{P}/audit.json", encoding="utf-8"))}
for t in hamma:
    if au[t["asl_id"]]["yakuniy_holat"] != t["audit_holati"]:
        print("NOMOS:", t["asl_id"], au[t["asl_id"]]["yakuniy_holat"], t["audit_holati"])
for t in hamma:
    L = [len(t[h]) for h in "ABCD"]
    if len(t["savol"]) > 300 or max(L) > 120:
        print("UZUN:", t["asl_id"], len(t["savol"]), L)
