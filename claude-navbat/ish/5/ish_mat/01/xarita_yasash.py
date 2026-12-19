#!/usr/bin/env python3
"""01-mavzu (Kirish) bilim xaritasi → xarita.json"""
import json, os
P = os.path.dirname(os.path.abspath(__file__))

paragraflar = [
    {"p": "P1", "nom": "Mustaqillik davri — O‘zbekiston tarixining yangi sahifasi (davr qamrovi, mohiyati, xususiyatlari)", "bet": "3"},
    {"p": "P2", "nom": "Darslikda yoritilgan masalalar", "bet": "3"},
    {"p": "P3", "nom": "Mustaqillik davrining birinchi bosqichi: 1991–2016-yillar (2000 va 2010-yillardan boshlangan yo‘nalishlar)", "bet": "3–4"},
    {"p": "P4", "nom": "Mustaqillik davrining ikkinchi bosqichi: 2017-yildan keyingi yillar va yangi iboralar", "bet": "4"},
    {"p": "P5", "nom": "Savol va topshiriqlar", "bet": "4"},
]

# (id, nom, toifa, muhimlik, paragraf, bet)
E = [
 ("01", "XX asrning so‘nggi yillari va XXI asr boshi — O‘zbekiston tarixida butunlay yangi sahifa ochilgan davr", "sana", "A", "P1", "3"),
 ("02", "Bu davr tarixiy davr sifatida tub burilish hodisasini boshlab berdi", "tushuncha", "B", "P1", "3"),
 ("03", "Sovet tizimi sharoitidagi oxirgi yillar va mustaqil taraqqiyot davri ko‘p ming yillik tarixda mazmuni, mohiyati, jarayonlarining tezkorligi va voqealarning shiddatliligi bilan ajralib turadi", "taqqoslash", "B", "P1", "3"),
 ("04", "Darslik masalasi: davlat mustaqilligiga erishish va yangi jamiyatga o‘tish davrida siyosiy islohotlar", "tushuncha", "B", "P2", "3"),
 ("05", "Darslik masalasi: huquqiy demokratik davlat qurilishi va fuqarolik jamiyatining shakllantirilishi", "tushuncha", "B", "P2", "3"),
 ("06", "Darslik masalasi: iqtisodiy islohotlarni chuqurlashtirishga doir tadbirlar", "tushuncha", "C", "P2", "3"),
 ("07", "Darslik masalasi: ma’naviy-ruhiy poklanish va milliy qadriyatlarning tiklanishi", "tushuncha", "B", "P2", "3"),
 ("08", "Darslik masalasi: O‘zbekistonning jahon hamjamiyatidan munosib o‘rin olishi", "tushuncha", "B", "P2", "3"),
 ("09", "O‘zbek xalqi ko‘p ming yillik taraqqiyot yo‘lini bosib o‘tgan; o‘tmishida katta tarixiy siljishlar bilan birga tanazzul va inqirozlarga guvoh bo‘lgan", "tushuncha", "C", "P1", "3"),
 ("10", "XX asr oxiri – XXI asr boshidagi bunyodkorliklar va siyosiy, iqtisodiy, huquqiy, ijtimoiy, ma’naviy sohadagi yutuqlar", "voqea", "C", "P1", "3"),
 ("11", "Bu yutuqlar O‘zbekistonning uzoq kelajakka mo‘ljallangan taraqqiyotiga asos bo‘lib xizmat qiladi", "sabab-oqibat", "B", "P1", "3"),
 ("12", "Davr mohiyati — butunlay yangi tuzum, yangicha turmush tarzi, zamonaviy jahon sivilizatsiyasi talablariga javob bera oladigan aqliy salohiyat va intellektual imkoniyat", "tushuncha", "A", "P1", "3"),
 ("13", "Mustaqillik davri tarixan qisqa davr", "tushuncha", "C", "P1", "3"),
 ("14", "Mustabid tuzum iskanjasidan chiqish, xalq mustaqilligi va erkinligini ta’minlash — g‘oyatda tahdidli va tahlikali, ayni paytda sharafli jarayon", "tushuncha", "B", "P1", "3"),
 ("15", "Davrlashtirish mezoni: bosib o‘tilgan yo‘lning mazmun-mohiyati va xususiyatlarini obyektiv baholash", "tushuncha", "B", "P3", "3"),
 ("16", "Mustaqillik davri ikki bosqichga bo‘linib o‘rganiladi", "bosqich", "A", "P3", "3"),
 ("17", "Birinchi bosqich — 1991–2016-yillar", "sana", "A", "P3", "3"),
 ("18", "Birinchi bosqich mazmuni: milliy davlatchilik asoslari va ijtimoiy yo‘naltirilgan bozor iqtisodiyotini yuzaga keltirishga qaratilgan o‘tish davrining dastlabki islohotlariga ilk qadamlar", "bosqich", "A", "P3", "3–4"),
 ("19", "Demokratik an’analar asosida yangi davlat boshqaruv tizimi — qonun chiqaruvchi, ijro etuvchi va sud hokimiyati tashkil etildi", "voqea", "A", "P3", "4"),
 ("20", "Birinchi bosqich boshida fuqarolik jamiyati asoslari yaratildi, erkin bozor iqtisodiyotiga o‘tila boshlandi", "voqea", "A", "P3", "4"),
 ("21", "2000-yildan faol demokratik yangilanish va modernizatsiyalash jarayonlari kuzatildi", "sana", "A", "P3", "4"),
 ("22", "2000-yildan «kuchli davlatdan – kuchli fuqarolik jamiyatiga» bosqichma-bosqich o‘tish asosiy vazifa qilib qo‘yildi", "tushuncha", "A", "P3", "4"),
 ("23", "Natija: siyosiy va iqtisodiy hayotda demokratlashtirish va liberallashtirish jarayonlari chuqurlashdi", "sabab-oqibat", "A", "P3", "4"),
 ("24", "Natija: inson haq-huquqlari va erkinliklarini himoya qiluvchi mustaqil sud tizimi mustahkamlandi", "sabab-oqibat", "B", "P3", "4"),
 ("25", "Natija: fuqarolik jamiyati asoslari rivojlandi (2000-yildan)", "sabab-oqibat", "B", "P3", "4"),
 ("26", "2010-yildan demokratik islohotlar va mamlakatni modernizatsiyalash jarayonini yanada chuqurlashtirish masalasi ilgari surildi", "sana", "A", "P3", "4"),
 ("27", "Uning boshlanishi Birinchi Prezident I. Karimov tomonidan fuqarolik jamiyatini shakllantirish va demokratik islohotlarni yanada chuqurlashtirish konsepsiyasining ishlab chiqilishi bilan bog‘liq", "hujjat", "A", "P3", "4"),
 ("28", "2010-yildan boshlangan davr yo‘nalishlari: davlat hokimiyati va boshqaruvini demokratlashtirish, sud-huquq tizimi va axborotlashtirish sohasini isloh etish, so‘z erkinligi, saylov qonunchiligi, demokratik bozor islohotlari", "bosqich", "B", "P3", "4"),
 ("29", "Ikkinchi bosqich — 2017-yildan keyingi yillar", "sana", "A", "P4", "4"),
 ("30", "Sh. Mirziyoyev 2016-yil dekabrda O‘zbekiston Prezidenti etib saylandi", "shaxs", "A", "P4", "4"),
 ("31", "Ikkinchi bosqich mazmuni: strategik taraqqiyotga asoslangan keng ko‘lamli jadal islohotlar davri", "bosqich", "A", "P4", "4"),
 ("32", "Hayotga kirib kelgan yangi iboralar (10 ta): xalq bilan muloqot, xalq qabulxonalari, virtual qabulxona, tanqidiy tahlil, qat’iy tartib-intizom, arzon uylar, texnoparklar, o‘z bolangni o‘zing asra, yo‘l xaritasi, kafolatlangan xavfsizlik", "tushuncha", "B", "P4", "4"),
 ("33", "Bu tushunchalar hayotimizning ajralmas qismiga aylandi (jadal islohotlar natijasi)", "sabab-oqibat", "C", "P4", "4"),
 ("34", "Islom Karimov — O‘zbekistonning Birinchi Prezidenti", "shaxs", "B", "P3", "4"),
 ("35", "Bosqichlarni taqqoslash: ilk qadamlar va bosqichma-bosqich chuqurlashtirish (1-bosqich) ↔ keng ko‘lamli jadal islohotlar (2-bosqich)", "taqqoslash", "A", "P3", "3–4"),
 ("36", "Birinchi bosqich ichki xronologiyasi: 1991-yildan → 2000-yildan → 2010-yildan → 2016-yil dekabr → 2017-yildan", "boglanish", "A", "P3", "3–4"),
 ("37", "Sud sohasi izchilligi: sud hokimiyati tashkil etildi → mustaqil sud tizimi mustahkamlandi → sud-huquq tizimini isloh etish", "boglanish", "B", "P3", "4"),
 ("38", "Fuqarolik jamiyati izchilligi: asoslari yaratildi → asoslari rivojlandi → shakllantirish konsepsiyasi ishlab chiqildi", "boglanish", "B", "P3", "4"),
 ("39", "Bozor iqtisodiyoti izchilligi: erkin bozorga o‘tila boshlandi → iqtisodiy hayotda liberallashtirish → demokratik bozor islohotlarini chuqurlashtirish", "boglanish", "B", "P3", "3–4"),
 ("40", "Demokratlashtirish izchilligi: demokratik an’analar asosida boshqaruv tizimi → siyosiy va iqtisodiy hayotda demokratlashtirish → davlat hokimiyati va boshqaruvini yanada demokratlashtirish", "boglanish", "B", "P3", "4"),
 ("41", "10-sinf kursi bilan uzviylik (Savol va topshiriqlar, 1-savol: 10-sinfda qaysi davr o‘rganilgani)", "boglanish", "C", "P5", "4"),
]

el = []
for i, nom, toifa, m, p, bet in E:
    el.append({"id": f"E01-{i}", "nom": nom, "toifa": toifa, "muhimlik": m, "paragraf": p, "bet": bet,
               "testga_yaroqli": i != "41",
               "istisno": "Darslik matnida javob berilmagan (10-sinf mazmuni boshqa kurs) — testga yaroqsiz" if i == "41" else None})

xarita = {
    "mavzu_kodi": "trd_11_001", "mavzu": "Kirish",
    "paragraflar": paragraflar,
    "elementlar": el,
    "manba_konflikt": [
        {"masala": "Mavzuning darslikdagi betlari",
         "darslik": "Kirish matni 3–4-betlarda ([bet 3], [bet 4]); qo‘llanma ham «3–4-bet» deydi",
         "qollanma_yoki_hozirgi": "darslik.txt sarlavhasida «betlar 2–4»; asl testlarda manba_bet «2» va «3» (bosqichlar mazmuni aslida 4-betda)",
         "holat": "hal qilindi: yakuniy testlarda manba_bet darslik.txt dagi [bet N] belgilariga ko‘ra 3, 3–4 yoki 4 qilib tuzatildi"},
        {"masala": "Mustaqillik davrining ikkinchi bosqichi chegarasi",
         "darslik": "2) 2017-yildan keyingi yillar — 2016-yil dekabrda saylangan Prezident Sh. Mirziyoyevning keng ko‘lamli jadal islohotlar davri (2018-yilgi nashr)",
         "qollanma_yoki_hozirgi": "Keyinchalik rasmiy nutqda «Yangi O‘zbekiston» davri, Harakatlar strategiyasi (2017–2021), «Taraqqiyot strategiyasi» (2022–2026), 2023-yilgi yangi tahrirdagi Konstitutsiya va muddatidan oldingi Prezident saylovi qo‘shildi — bular darslikda yo‘q",
         "holat": "rasmiy manba bilan tekshirilmagan; savollarda faqat darslik (2018) ma’lumoti ishlatildi"},
        {"masala": "Darslik va qo‘llanma o‘zaro mosligi",
         "darslik": "Ikki bosqich, 2000 va 2010-yillardan boshlangan yo‘nalishlar, 10 ta yangi ibora",
         "qollanma_yoki_hozirgi": "Qo‘llanma darslikni aynan takrorlaydi (jadval va xronologiya ko‘rinishida); zid ma’lumot topilmadi",
         "holat": "hal qilindi: ziddiyat yo‘q"},
    ],
    "qoshimcha_bank": [],
    "mavzu_xulosa": {
        "dastlabki_muammolar": "Asl 100 savol asosan 1991–2016 / 2000 / 2010 / 2017 sanalari va 10 ta ibora atrofida aylanadi: bir fakt bir xil usulda 3–5 martagacha so‘ralgan (ibora → davr, yil → davr, «kuchli davlatdan…» vazifasi). 4–5-darajadagi savollarning ko‘pi faqat eslash bilan yechiladi; 4 ta arifmetik «Masala» savoli (yil ayirish, so‘z sanash) tarixiy bilimni tekshirmaydi; ayrim distraktorlar mavzudan tashqari yoki bema’ni (Abdulla Qodiriy, «mustamlakachilik siyosatini kuchaytirish»), «faqat …» shaklidagi variantlar javobni ochib qo‘yadi. Asl manba_bet ko‘p hollarda noto‘g‘ri.",
        "hal_etilmagan": "Kirish matni qisqa (2 bet, 40 ta testga yaroqli element) — 100 savol uchun elementlar turli kognitiv darajalarda qayta ishlatildi; bir nechta element (masalan 2010-yil yo‘nalishlari, ikki bosqich chegarasi) 4–6 savolda turli ko‘nikma bilan uchraydi, bu matn hajmidan kelib chiqqan cheklov. Darslikdagi «Savol va topshiriqlar» 1-savoli (10-sinf kursi) matnda javobga ega emas — testga kiritilmadi. 2018-yildan keyingi o‘zgarishlar rasmiy manba bilan tekshirilmagan."
    },
}
json.dump(xarita, open(f"{P}/xarita.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(el), "element")
