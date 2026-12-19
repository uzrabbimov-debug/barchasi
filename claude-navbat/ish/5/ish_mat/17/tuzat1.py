# Variant uzunligi bo‘yicha tuzatishlar (to‘g‘ri javob eng uzun bo‘lib qolmasin)
import re
p='d_yangi.py'; s=open(p).read()
R = [
 ('"Surxondaryo qo‘g‘irchoq teatrining ochilishi va drama teatriga “Milliy teatr” maqomi berilishi"', '"Surxondaryo qo‘g‘irchoq teatri va drama teatriga “Milliy teatr” maqomi berilishi"'),
 ('"Konservatoriyaga yangi maqom berilishi va hududlarda 278 ta musiqa maktabi ochilishi"', '"Konservatoriyaning yangi maqomi va hududlarda 278 ta musiqa maktabi"'),
 ('"Birinchisi to‘g‘ri; ikkinchisi xato, chunki bu choralar 2014-yilda belgilangan"', '"Birinchisi to‘g‘ri; ikkinchisi xato: bu choralar 2014-yilda belgilangan"'),
 ('"Agentlikka bir yilda budjetdan 12 milliard 400 million so‘m ajratilgani"', '"Agentlikka bir yilda 12 milliard 400 million so‘m ajratilgani"'),
 ('"Teatr san’atini rivojlantirish poytaxt bilan cheklanmay, viloyatlarni qamradi"', '"Teatrni rivojlantirish poytaxt bilan cheklanmay, viloyatlarni qamradi"'),
 ('"Milliy an’anaviy san’at va nomoddiy merosni tiklash va asrash"', '"Milliy an’anaviy san’at va nomoddiy merosni asrash"'),
 ('"“Sozlar navosi” tanlovi, “Ijod” fondi orqali ilk kitoblar nashri, “Yosh kitobxon”"', '"“Sozlar navosi”, “Ijod” fondi orqali ilk kitoblar nashri, “Yosh kitobxon”"'),
 ('"Teatr-studiya Mudofaa vazirligi huzurida tuzilgan va barchaga xizmat qiladi"', '"Mudofaa vazirligi huzurida tuzilgan va barcha uchun xizmat qiladi"'),
 ('"Avval yangi birlashma va muassasalar tuzildi, keyin boshqaruv isloh qilinib, moliyalash kuchaydi"', '"Avval yangi muassasalar tuzildi, keyin boshqaruv isloh qilinib, moliyalash kuchaydi"'),
 ('"2018-yil 14-mayda; madaniyat xodimlari maoshi o‘rtacha 45 foizga oshirildi"', '"2018-yil 14-mayda; madaniyat xodimlari maoshi o‘rtacha 45 foizga oshdi"'),
 ('"O. Sharofiddinov, B. Qosimov romanlarida tarixiy mavzular chetga surildi"', '"O. Sharofiddinov, B. Qosimov romanlarida tarixiy mavzular butunlay chetga surildi"'),
 ('"A. Oripov, O. Yoqubov asarlarida Amir Temur, Bobur siymolari yangicha talqin etildi"', '"A. Oripov, O. Yoqubov asarlarida Temur, Bobur siymolari yangicha talqin etildi"'),
 ('"Muhammad Ali, T. Malik asarlarida faqat zamonaviy hayot tasvirlandi"', '"Muhammad Ali, T. Malik asarlarida faqat bugungi zamonaviy hayot tasvirlandi"'),
 ('"P. Qodirov, X. Davron asarlarida tarixiy siymolar eski talqinda qoldi"', '"P. Qodirov, X. Davron asarlarida tarixiy siymolar avvalgi eski talqinda qoldi"'),
 ('"Toshkent davlat konservatoriyasi O‘zbekiston davlat konservatoriyasiga aylantirilgan yildan KEYIN sodir bo‘lgan voqealarni toping: ', '"Konservatoriya O‘zbekiston davlat konservatoriyasiga aylantirilgan yildan KEYIN sodir bo‘lgan voqealar: '),
]
for a,b in R:
    assert s.count(a)==1, a
    s=s.replace(a,b)
open(p,'w').write(s)

p='d_saqla.py'; s=open(p).read()
R = [
 ('C="Xalqaro festivallarni faqat poytaxtda o‘tkazishni joriy etish", D="Madaniyatning jamiyatdagi o‘rnini oshirish va yosh avlodni tarbiyalash"',
  'C="Xalqaro festivallarni faqat poytaxtda o‘tkazishni joriy etish", D="Madaniyatning jamiyatdagi o‘rnini oshirish, yoshlarni tarbiyalash"'),
 ('A="“O‘zbekraqs” birlashmasi va “O‘zbeknavo” gastrol-konsert birlashmasi"', 'A="“O‘zbekraqs” birlashmasi va “O‘zbeknavo” gastrol-konsert birlashmasi"'),
 ('C="“O‘zbekraqs” birlashmasi va Toshkent davlat milliy raqs va xoreografiya oliy maktabi"', 'C="“O‘zbekraqs” va Toshkent davlat milliy raqs va xoreografiya oliy maktabi"'),
 ('B="Mustaqillikni madh etuvchi yuzlab qo‘shiqlar yaratilishiga turtki bo‘ldi"', 'B="Mustaqillikni madh etuvchi yuzlab qo‘shiqlarga turtki bo‘ldi"'),
]
for a,b in R:
    assert s.count(a)==1, a
    s=s.replace(a,b)

def tahrir_qosh(n, savol, A, B, C, D, kalit, muammo, sabab):
    global s
    m = re.search(rf"^k\({n}, (\d), \"saqlandi\", \"SAQLASH\", (.*)$", s, re.M)
    assert m, n
    line = m.group(0)
    new = line.replace('"saqlandi", "SAQLASH"', '"tahrirlandi", "TAHRIRLASH"')
    new = new[:-1] + f', buz=[5], muammo={muammo!r}, tahrir=dict(savol={savol!r}, A={A!r}, B={B!r}, C={C!r}, D={D!r}, kalit={kalit!r}))'
    new = re.sub(r"sabab=[^,]+(?=, buz=)", f"sabab={sabab!r}", new) if "sabab=" in new.split(", buz=")[0] else new
    s = s.replace(line, new)

L = "To‘g‘ri javob boshqa variantlardan sezilarli uzun — taxmin bilan topiladi"
SB = "Variantlar uzunligi tenglashtirildi, savol matni yangilandi; mazmun va kalit saqlandi. manba_bet tuzatildi."
tahrir_qosh(23, "Poytaxtdagi qaysi teatrlarga 1999- va 2001-yillarda yangi binolar qurilgan?",
  "1999 – O‘zbek akademik drama teatri, 2001 – rus drama teatri", "1999 – Ilhom teatri, 2001 – O‘zbekiston akademik rus drama teatri",
  "1999 – rus drama teatri, 2001 – O‘zbek akademik drama teatri", "1999 – katta teatr, 2001 – O‘zbekiston Yoshlar teatri", "C", L, SB)
tahrir_qosh(24, "Ma’rifat markazi majmuasi (2011) tarkibiga qaysi ikki muassasa kiradi?",
  "Teatr-konsert saroyi va Alisher Navoiy nomidagi Milliy kutubxona", "“O‘zbekiston” xalqaro forumlar saroyi va Simpoziumlar saroyi",
  "“Turkiston” saroyi va Alisher Navoiy nomidagi Milliy kutubxona", "Simpoziumlar saroyi va Alisher Navoiy nomidagi Milliy kutubxona", "D", L, SB)
tahrir_qosh(26, "2017-yilda “O‘zbekteatr” faoliyatining tanqidiy o‘rganilishi qanday natijaga olib keldi?",
  "Birlashma tugatilib, vazifalari Madaniyat vazirligiga o‘tkazildi", "Birlashma Mudofaa vazirligi huzuridagi teatr-studiyaga aylantirildi",
  "Birlashma “O‘zbekkino” milliy agentligi bilan birlashtirildi", "Birlashmaga “Milliy teatr” maqomi berilib, budjeti oshirildi", "A", L, SB)
tahrir_qosh(27, "Qashqadaryodagi “Eski masjid” teatr-studiyasi darslikda qaysi faoliyati bilan ajratib ko‘rsatilgan?",
  "Xalqaro madaniy munosabatlarda qatnashishi", "Viloyatda qo‘g‘irchoq tomoshalari yaratishi",
  "Harbiylar va ularning oilalariga xizmat qilishi", "Teatr binolarini ta’mirlashda qatnashishi", "A", L, SB + " Tur «Qo‘llash» → «Fakt».")
tahrir_qosh(29, "1992-yil iyun oyida Qo‘qon shahrida kimlarning ko‘rik-tanlovi bo‘lib o‘tdi?",
  "Askiya, qiziqchi va masxarabozlarning", "Mashhur san’atkorlar asarlari ijrochilarining",
  "Folklor va etnografik jamoalarning", "Lapar, yalla va qo‘shiq ijrochilarining", "A", L, SB + " #067 bilan takror — #067 almashtirildi.")
tahrir_qosh(36, "Prezident Sh. Mirziyoyev 2017-yil 29-dekabr kuni kimlar bilan uchrashdi?",
  "Milliy kino san’ati xodimlari va mutasaddilari", "Ijodkor ziyolilar va Yozuvchilar uyushmasi a’zolari",
  "Teatr arboblari va “O‘zbekteatr” rahbarlari", "Muzey xodimlari va “O‘zbekmuzey” mutasaddilari", "A", L, SB)
tahrir_qosh(50, "“Sharq taronalari” va Xalqaro maqom san’ati festivalini taqqoslang. Qaysi fikr to‘g‘ri?",
  "Ikkalasi ham Samarqandda 1997-yilgi qaror bilan o‘tkaziladi", "Birinchisi har yili, ikkinchisi esa har ikki yilda bir marta o‘tkaziladi",
  "Birinchisi 2018-yildan, ikkinchisi 1997-yildan boshlab o‘tkaziladi", "Birinchisi 1997-yilgi qaror bilan, ikkinchisi 2018-yildan o‘tkaziladi", "D", L, SB)
tahrir_qosh(59, "1998-yilda tuzilgan “O‘zbekmuzey” Respublika jamg‘armasining asosiy vazifasi nima edi?",
  "Muzeylar faoliyatini muvofiqlashtirish, ilmiy-uslubiy yordam berish", "Bolalar va ota-onalariga muzeylarga bepul kirishni ta’minlash",
  "Har yili sentabrda “Muzeylar haftaligi”ni o‘tkazib, targ‘ibot qilish", "Xorijiy muzeylardan eksponatlar sotib olib, muzeylarni boyitish", "A", L, SB)
tahrir_qosh(65, "Qaysi juftlikdagi ikkala voqea ham 2018-yilga tegishli?",
  "“Yosh kitobxon” tanlovining tashkil etilishi, “Turon” teatr-studiyasining tuzilishi", "O‘zbek milliy maqom san’ati markazining tuzilishi, maoshlarning 45 foizga oshirilishi",
  "“Turon” teatr-studiyasining tuzilishi, xodimlar maoshining 45 foizga oshirilishi", "“Turon” harbiy teatr-studiyasining tuzilishi, “O‘zbekteatr” birlashmasining tugatilishi", "C", L, SB)
open(p,'w').write(s)
