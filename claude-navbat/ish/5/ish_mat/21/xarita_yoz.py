#!/usr/bin/env python3
# 21-mavzu bilim xaritasi (xarita.json) — elementlar ro'yxati; qamrov/istisno keyin yig.py da to'ldiriladi
import json, os
P = os.path.dirname(os.path.abspath(__file__))

PAR = [
    {"p": "P1", "nom": "O‘zbekiston – Yaponiya (sharqiy yo‘nalish, diplomatik munosabatlar, oliy darajadagi uchrashuvlar, 2002-yilgi Qo‘shma bayonot, Navoiy haykali, 2011 va 2015-yil natijalari)", "bet": "124–125"},
    {"p": "P2", "nom": "O‘zbekiston – Hindiston (bayonnoma, tashriflar, 1993-yilgi shartnoma, 40 ga yaqin hujjat, Strategik sheriklik to‘g‘risidagi Qo‘shma bayonot, 60 dan ortiq korxona)", "bet": "125–126"},
    {"p": "P3", "nom": "O‘zbekiston – Koreya Respublikasi (tan olinish va diplomatik munosabatlar, 2012, 2014, 2017-yil tashriflari, korxonalar, ta’lim va til markazlari, «Yodda tuting!»)", "bet": "126–127"},
    {"p": "P4", "nom": "Zamonaviy tashqi siyosat va Janubi-sharqiy Osiyo (faol, tashabbuskor, pragmatik kurs; 40 ta «yo‘l xaritasi»; yangi industrial rivojlanayotgan mamlakatlar)", "bet": "127–128"},
    {"p": "P5", "nom": "Atamalar izohi (ikki tomonlama aloqalar, industrial rivojlanish)", "bet": "128"},
]

# id, nom, toifa, muhimlik, paragraf, bet, testga_yaroqli
EL = [
 ("01", "Sharqiy yo‘nalishdagi tashqi siyosatda Yaponiya, Hindiston va Koreya Respublikasi bilan davlatlararo munosabatlar va manfaatli hamkorlikni mustahkamlashga alohida e’tibor berildi", "tushuncha", "B", "P1", "124"),
 ("02", "1992-yil yanvar — O‘zbekiston va Yaponiya o‘rtasida diplomatik munosabatlar o‘rnatildi", "sana", "A", "P1", "124"),
 ("03", "Yaponiya bilan oliy darajadagi uchrashuvlar: 1994-yil may, 2002-yil iyul, 2011-yil fevral — Yaponiyada; 2006-yil avgust — O‘zbekistonda", "voqea", "A", "P1", "124"),
 ("04", "2002-yil — I. Karimovning Yaponiyaga tashrifida Bosh vazir Jun’itiro Koidzumi bilan o‘zaro do‘stlik, strategik sheriklik va hamkorlik to‘g‘risidagi Qo‘shma bayonot imzolandi", "hujjat", "A", "P1", "124"),
 ("05", "2002-yilgi Qo‘shma bayonot — tomonlarning xalqaro muammolarga qarashlari o‘xshashligini va ko‘p qirrali hamkorlikni kengaytirishga intilishini tasdiqlovchi rasmiy hujjat", "sabab-oqibat", "B", "P1", "124–125"),
 ("06", "2004-yil — Tokiodagi Soka universiteti hududida Alisher Navoiyga haykal o‘rnatildi", "voqea", "B", "P1", "125"),
 ("07", "2011-yil fevral — Prezidentning Yaponiyaga rasmiy tashrifi: yuqori texnologiyali yirik kompaniyalar bilan yapon texnologiya va investitsiyalarini neft-gaz, kimyo, energetika, mashinasozlik, to‘qimachilik sanoatiga jalb etish bitimlari", "voqea", "A", "P1", "125"),
 ("08", "2015-yil oktabr — Yaponiya Bosh vaziri Sindzo Abening tashrifi; umumiy qiymati 8,5 mlrd dollardan ortiq qo‘shma loyihalarga kelishildi", "voqea", "A", "P1", "125"),
 ("09", "Yaponiya bilan oliy darajadagi uchrashuvlar ikki mamlakat aloqalariga «yangicha ma’no-mazmun bag‘ishladi» (darslik bahosi)", "sabab-oqibat", "C", "P1", "124"),
 ("10", "Hindiston — O‘zbekistonning yirik strategik hamkori", "tushuncha", "B", "P2", "125"),
 ("11", "1992-yil mart — Toshkentda O‘zbekiston va Hindiston o‘rtasida diplomatik munosabatlar o‘rnatilishi to‘g‘risidagi bayonnoma imzolandi", "sana", "A", "P2", "125"),
 ("12", "I. Karimov 2016-yilga qadar Hindistonga besh marotaba tashrif buyurgan", "raqam", "B", "P2", "125"),
 ("13", "I. Karimovning Hindistonga birinchi rasmiy tashrifi — 1991-yil avgust (diplomatik munosabatlardan oldin)", "sana", "A", "P2", "125"),
 ("14", "1993-yil may — Hindiston Bosh vaziri Narasimxa Raoning davlat tashrifi: davlatlararo munosabatlar va hamkorlik prinsiplari to‘g‘risida shartnoma, savdo-iqtisodiy hamkorlik bitimi", "hujjat", "A", "P2", "125"),
 ("15", "1993-yil — I. Karimovning Hindistonga rasmiy tashrifi: iqtisodiy, savdo va ilmiy-texnikaviy hamkorlik bitimlari", "voqea", "B", "P2", "125"),
 ("16", "2006-yil — Hindiston Bosh vaziri M. Singxning O‘zbekistonga rasmiy tashrifi", "voqea", "B", "P2", "125"),
 ("17", "2011-yil may — O‘zbekiston Prezidentining Hindistonga davlat tashrifi", "voqea", "B", "P2", "125"),
 ("18", "2015-yil iyun — Hindiston Bosh vaziri Narendra Modining O‘zbekistonga rasmiy tashrifi", "voqea", "A", "P2", "125"),
 ("19", "2006, 2011, 2015-yillardagi tashriflar hamkorlikni «yanada yuqori pog‘onaga ko‘tardi» (darslik bahosi)", "sabab-oqibat", "C", "P2", "125"),
 ("20", "O‘zbekiston va Hindiston o‘rtasida 40 ga yaqin hujjat qabul qilingan", "raqam", "B", "P2", "125"),
 ("21", "Eng muhim hujjat — munosabatlarni sifat jihatidan yangi darajaga ko‘tarishga qaratilgan Strategik sheriklik to‘g‘risidagi Qo‘shma bayonot", "hujjat", "A", "P2", "126"),
 ("22", "O‘zbekistonda Hindiston sarmoyasi ishtirokida 60 dan ortiq korxona faoliyat yuritmoqda (darslik, 2018)", "raqam", "B", "P2", "126"),
 ("23", "Koreya Respublikasi: 1991-yil dekabr — O‘zbekiston mustaqilligi tan olindi; 1992-yil yanvar — diplomatik munosabatlar o‘rnatildi", "sana", "A", "P3", "126"),
 ("24", "Bu tarixiy sanalar faol siyosiy muloqot va har tomonlama o‘zaro manfaatli hamkorlik shakllanishiga yo‘l ochdi", "sabab-oqibat", "C", "P3", "126"),
 ("25", "Diplomatik munosabatlar o‘rnatilganidan buyon O‘zbekiston va Koreya Respublikasi o‘rtasida 12 marta oliy darajadagi uchrashuv bo‘lgan («Yodda tuting!»)", "raqam", "B", "P3", "126"),
 ("26", "2012-yil sentabr — O‘zbekiston rahbarining Koreyaga tashrifi: Qo‘shma bayonot — hamkorlik holatiga baho berildi, istiqboldagi ustuvor yo‘nalishlar belgilandi", "hujjat", "A", "P3", "126"),
 ("27", "2014-yil iyun — Prezident Park Geunhening O‘zbekistonga rasmiy tashrifi: Strategik sherikchilikni yanada rivojlantirish va chuqurlashtirish to‘g‘risida Qo‘shma deklaratsiya", "hujjat", "A", "P3", "126"),
 ("28", "2014-yilgi hujjatlar sohalari: moliya, investitsiya, muqobil energetika va madaniyat", "voqea", "B", "P3", "126"),
 ("29", "O‘zbekistonda Koreya investitsiyasi ishtirokida 400 dan ortiq korxona faoliyat olib bormoqda (darslik, 2018)", "raqam", "B", "P3", "126"),
 ("30", "1992-yildan beri Toshkentda Koreya ta’lim markazi faoliyat olib bormoqda", "tashkilot", "B", "P3", "126–127"),
 ("31", "Koreys tili va madaniyati markazlari — O‘zbekiston davlat jahon tillari universiteti va Samarqand davlat chet tillari institutida", "tashkilot", "C", "P3", "127"),
 ("32", "2017-yil noyabr — Sh. Mirziyoyev Mun Chje In taklifiga binoan Koreya Respublikasiga bordi; «tarixiy burilish yasovchi davlat tashrifi»", "voqea", "A", "P3", "127"),
 ("33", "2017-yilgi muzokaralar va bitimlar: siyosiy, savdo-iqtisodiy, ilmiy-texnikaviy, madaniy-gumanitar va boshqa sohalar, mintaqaviy va xalqaro muammolar", "voqea", "B", "P3", "127"),
 ("34", "2017-yil — Koreya Respublikasida koreys tilida «O‘zbekiston Respublikasi Prezidenti Shavkat Mirziyoyev» kitobi chop etildi («Yodda tuting!»)", "voqea", "C", "P3", "126"),
 ("35", "Zamonaviy tashqi siyosat XXI asrning shiddat bilan o‘zgarayotgan voqeligini inobatga olib quriladi; faol, tashabbuskor, pragmatik kurs va xavf-xatarlarga o‘z vaqtida, adekvat javob talab etiladi", "tushuncha", "A", "P4", "127"),
 ("36", "Xalqaro hujjat va kelishuvlarni o‘z vaqtida to‘liq bajarish uchun 40 ta «yo‘l xaritasi» ishlab chiqildi", "sabab-oqibat", "B", "P4", "127"),
 ("37", "Yangi industrial rivojlanayotgan mamlakatlar bilan hamkorlikka katta e’tibor; bu toifaga to‘la ma’noda Janubi-sharqiy Osiyo mamlakatlari kiradi", "tushuncha", "A", "P4", "127"),
 ("38", "Janubi-sharqiy Osiyo — o‘nta rivojlanayotgan mamlakat; Indoneziya, Malayziya, Singapur, Tailand hayot darajasi va rivojlanish sur’ati bilan ajralib turadi", "raqam", "B", "P4", "127"),
 ("39", "Janubi-sharqiy Osiyo mamlakatlarining mustamlaka muteligidan qutulgach to‘plagan islohot tajribasi yangi mustaqil mamlakatlarga asqatishi mumkin", "sabab-oqibat", "A", "P4", "127"),
 ("40", "Rasmiy uchrashuvlarda o‘zaro anglashuv, do‘stlik va hamkorlik shartnomalari tuzilib, munosabatlarga poydevor yaratildi → savdo-iqtisodiy, ilmiy-texnikaviy, madaniy-gumanitar hamkorlik ravnaq topdi", "sabab-oqibat", "B", "P4", "127–128"),
 ("41", "Hamkorlikning chuqurlashuvi O‘zbekistonning jahon hamjamiyati bilan mustahkam aloqasidan dalolat beradi (umumiy baho)", "tushuncha", "C", "P4", "127"),
 ("42", "Atama: ikki tomonlama aloqalar — xalqaro munosabatlarda ikkita mustaqil subyektning (ikki davlat yoki ikki xalqaro tashkilotning) o‘zaro aloqalari", "tushuncha", "A", "P5", "128"),
 ("43", "Atama: industrial rivojlanish — og‘ir va yengil sanoat hamda jamiyat iqtisodiy yuksalishiga hal qiluvchi ta’sir ko‘rsatadigan muhim tarmoqlarning rivojlanishi", "tushuncha", "B", "P5", "128"),
 ("44", "Taqqoslash: diplomatik munosabatlar — Yaponiya va Koreya bilan 1992-yil yanvar, Hindiston bilan 1992-yil mart", "taqqoslash", "B", "P1", "124–126"),
 ("45", "Taqqoslash: strategik sheriklik hujjatlari — Yaponiya (2002, Qo‘shma bayonot), Hindiston (Strategik sheriklik to‘g‘risidagi Qo‘shma bayonot), Koreya (2014, Qo‘shma deklaratsiya)", "taqqoslash", "B", "P2", "124–126"),
 ("46", "Bog‘lanish: 2015-yilda ikki Bosh vazir tashrifi — Narendra Modi (iyun), Sindzo Abe (oktabr)", "boglanish", "C", "P2", "125"),
 ("47", "Bog‘lanish: 2011-yilda Prezident tashriflari — Yaponiyaga (fevral, rasmiy) va Hindistonga (may, davlat tashrifi)", "boglanish", "C", "P2", "125"),
 ("48", "Taqqoslash: xorijiy sarmoyali korxonalar — Hindiston bilan 60 dan ortiq, Koreya bilan 400 dan ortiq", "taqqoslash", "C", "P3", "126"),
]

el = [{"id": f"E21-{i}", "nom": n, "toifa": t, "muhimlik": m, "paragraf": p, "bet": b,
       "testga_yaroqli": i != "41", "istisno": None if i != "41" else "Umumiy baho gapi — tekshirib bo‘ladigan alohida fakt emas"}
      for i, n, t, m, p, b in EL]

KONF = [
 {"masala": "Narendra Modining O‘zbekistonga tashrifi sanasi",
  "darslik": "2015-yil iyun (125-bet)",
  "qollanma_yoki_hozirgi": "Qo‘llanma darslikni takrorlaydi (2015-yil iyun). Hozirgi ma’lumotlarga ko‘ra tashrif 2015-yil 6–7-iyulda bo‘lgan",
  "holat": "rasmiy manba bilan tekshirilmagan; savollarda darslikdagi «2015-yil iyun» ishlatildi, oy alohida so‘raladigan savollar soni kamaytirildi"},
 {"masala": "Sh. Mirziyoyevning 2017-yil noyabrdagi Koreya tashrifi maqomi",
  "darslik": "Bir gapda «rasmiy tashrif bilan bordi», keyingisida «davlat tashrifi bo‘ldi» (127-bet) — darslik ichidagi nomuvofiqlik",
  "qollanma_yoki_hozirgi": "Qo‘llanmada «tarixiy burilish yasovchi tashrif» deyilgan, maqom ko‘rsatilmagan",
  "holat": "hal qilindi: savollarda bu tashrifning maqomi (rasmiy/davlat) so‘ralmaydi"},
 {"masala": "Koreya Respublikasi bilan munosabatlar darajasi",
  "darslik": "2014-yil — Strategik sherikchilikni yanada rivojlantirish va chuqurlashtirish to‘g‘risida Qo‘shma deklaratsiya",
  "qollanma_yoki_hozirgi": "Keyinchalik (2019-yil) munosabatlar «alohida strategik sheriklik» darajasiga ko‘tarilgan",
  "holat": "rasmiy manba bilan tekshirilmagan; savollar darslik (2018) holatida tuzildi"},
 {"masala": "Xorijiy sarmoyali korxonalar soni (Hindiston — 60 dan ortiq, Koreya — 400 dan ortiq)",
  "darslik": "Darslik yozilgan 2018-yilgacha bo‘lgan statistika",
  "qollanma_yoki_hozirgi": "Qo‘llanma «darslikka ko‘ra» deb takrorlaydi; hozirgi raqamlar ancha farq qilishi mumkin",
  "holat": "rasmiy manba bilan tekshirilmagan; savollarda «darslikka ko‘ra» doirasida ishlatildi"},
 {"masala": "Koreya Prezidentlari ismlarining yozilishi",
  "darslik": "Park Geunhe, Mun Chje In",
  "qollanma_yoki_hozirgi": "Boshqa manbalarda Pak Kin Xe / Park Kin Xye, Mun Jae In (Mun Chje In) shakllari uchraydi",
  "holat": "hal qilindi: darslikdagi yozilish saqlandi"},
 {"masala": "Mavzu raqami va asl testlardagi manba_bet",
  "darslik": "Darslikda 20-mavzu (124–128-betlar)",
  "qollanma_yoki_hozirgi": "Bazada trd_11_021; asl testlarda manba_bet ko‘pincha 1 bet kam (123, 124 ...) ko‘rsatilgan",
  "holat": "hal qilindi: betlar darslik.txt dagi [bet N] belgilari bo‘yicha qayta aniqlandi"},
]

json.dump({"mavzu_kodi": "trd_11_021",
           "mavzu": "O‘zbekistonning Yaponiya, Hindiston va Koreya Respublikasi bilan ikki tomonlama aloqalarining rivojlanishi",
           "paragraflar": PAR, "elementlar": el, "manba_konflikt": KONF, "qoshimcha_bank": [],
           "mavzu_xulosa": {"dastlabki_muammolar": "", "hal_etilmagan": ""}},
          open(f"{P}/xarita.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(el), "element")
