p='vosita/src/trd_9_032.txt'; s=open(p).read()
R=[
("I. Buxoro Qo‘qon hududi shayboniylar va ashtarxoniylar davrida o‘z tarkibida bo‘lganini ta’kidlagan;","I. Buxoro Qo‘qon hududi ilgari o‘z tarkibida bo‘lganini ta’kidlagan;"),
("+ savdogarlar faoliyati, huquqlari va Qo‘qon tanga-pullari muomalasini","+ savdogarlar faoliyati va Qo‘qon tanga-pullari muomalasini"),
("- jung‘orlar bilan chegaradagi qorovulxonalarni","- jung‘orlar bilan chegaradagi qorovulxona va qal’alarni"),
("+ Koshg‘ar xo‘jalarini nazorat qilish evaziga yillik mablag‘ to‘lash","+ xo‘jalarni nazorat qilish evaziga yillik mablag‘ to‘lash"),
("+ Xitoyning Sharqiy Turkistonni bosib olishi Qo‘qonga ham xavf tug‘dirgani uchun","+ Xitoyning Sharqiy Turkistonni bosib olishi xavf tug‘dirgani uchun"),
("- savdoni faqat Buxoro savdogarlari orqali olib borgan","- savdoni faqat Buxoro savdogarlari orqali vositachilikda olib borgan"),
("+ Xitoy zaifligini tan olib, tinchlik evaziga Qo‘qonga yon berganini","+ Xitoy zaifligini tan olib, Qo‘qonga yon berganini"),
("- madrasalar uchun mudarris va kitoblar yuborishni","- madrasalar uchun mudarrislar va diniy kitoblar yuborishni so‘ragan"),
("+ hindlarning Qo‘qon askarlariga ingliz usulida mashg‘ulot o‘tishi","+ askarlarga ingliz usulida harbiy mashg‘ulot o‘tkazilishi"),
("+ jung‘orlarning Turkiston va Toshkentga bostirib kelishi Qo‘qonga ham xavf tug‘dirgani","+ jung‘orlar bosqini Qo‘qonning o‘ziga ham xavf tug‘dirgani"),
("+ uning mustaqil beklik maqomi tugatilib, Qo‘qonga qo‘shib olingan","+ mustaqil beklik maqomi tugatilib, Qo‘qonga qo‘shib olingan"),
("- 1792–1793 — Xoja Mir Qurbon","- 1792–1793 — elchi Xoja Mir Qurbon va Abdulqosim"),
("+ u butun musulmon olamining xalifasi deb e’tirof etilgani uchun","+ u musulmon olamining xalifasi deb e’tirof etilgani uchun"),
("- Buxoro amirligi Usmonli davlatining vassali bo‘lgani uchun","- Buxoro amirligi rasman Usmonli davlatining vassali bo‘lgani uchun"),
("- maktubda shifrlangan yozuv bilan batafsil bayon etilgan","- maktubda maxsus shifrlangan yozuv bilan batafsil bayon etilgan"),
("+ Xitoy yon berib savdo nazoratini bergan, Qo‘qon esa Jahongirxo‘ja avlodlarini o‘tkazmaslikka rozi bo‘lgan","+ Xitoy savdo nazoratini bergan, Qo‘qon esa Jahongirxo‘ja avlodlarini o‘tkazmaslikka rozi bo‘lgan"),
("- Xitoy Koshg‘arni Qo‘qonga berib, Jahongirxo‘ja avlodlarini hokim qilib tayinlagan","- Xitoy Koshg‘arni Qo‘qonga berib, Jahongirxo‘ja avlodlarini u yerga hokim qilib tayinlashga va’da bergan"),
("+ xorijliklarning ma’muriy va politsiya masalasida Qo‘qon vakiliga bo‘ysunishi","+ xorijliklarning ma’muriy masalada Qo‘qon vakiliga bo‘ysunishi"),
("+ Usmonlilarga ikki marta elchilik, Xoja Mir Qurbonni Istanbul va Sankt-Peterburgga yuborish","+ Usmonlilarga ikki elchilik, Xoja Mir Qurbonni Sankt-Peterburgga yuborish"),
("+ xudoydod Sharqiy Turkistonda savdogarlarni nazorat qilgan, muxtor elchi siyosiy masalani og‘zaki yetkazgan","+ xudoydod savdogarlarni nazorat qilgan, muxtor elchi siyosiy masalani og‘zaki yetkazgan"),
("- xudoydod — muxtor elchining shaxsiy ismi","- xudoydod — Koshg‘arda muxtor elchi bo‘lib ishlagan shaxsning ismi, unvoni emas"),
("+ ittifoqchi izlashdan savdo elchiliklariga, so‘ng Koshg‘ar savdosini to‘liq nazoratga olishga","+ ittifoqchi izlashdan savdo elchiliklariga, so‘ng savdoni to‘liq nazoratga olishga"),
("- jung‘or elchilari Qo‘qon xonini haqorat qilgani","- jung‘or elchilari Qo‘qon xoniga og‘ir shartlar qo‘yib, uni haqorat qilgani"),
]
for a,b in R:
    assert s.count(a)==1,a; s=s.replace(a,b)
A={2:'''## 2 | Fakt | yangi nashr 172
S: 1745-yilda jung‘orlar qaysi hududlarga bostirib kelgan?
+ Turkiston va Toshkent hududiga
- Farg‘ona va Xo‘jand hududiga
- Koshg‘ar va Oltishahar hududiga
- Buxoro va Samarqand hududiga
I: Jung‘orlar Turkiston va Toshkent hududiga bostirib kelgan, bu Qo‘qonga ham xavf tug‘dirgan.

''',3:'''## 3 | Taqqoslash | yangi nashr 173
S: Xitoy Sharqiy Turkistonni egallagach, Erdonaxon qanday ikki yo‘nalishda harakat qilgan?
+ afg‘on hukmdorini ittifoqqa chaqirgan va Xitoy bilan savdoni davom ettirgan
- Xitoyga qarshi qo‘shin yuborgan va Koshg‘arni egallagan
- Xitoyga bo‘ysunib, unga soliq to‘lay boshlagan va savdoni to‘xtatgan
- Usmonli sultonidan yordam so‘ragan va Rossiya bilan ittifoq tuzib, Xitoyga qarshi qo‘yilgan
I: Erdonaxon Ahmadshoh Durroniyga ittifoq maktubi yuborgan, ayni paytda Xitoy bilan savdoni davom ettirib, savdogarlarga imtiyozlar olgan.

## 3 | Xronologiya | yangi nashr 174
S: Qo‘qon XIX asrda elchilik aloqalarini boshlagan davlatlarni xronologik tartibda joylashtiring.
+ Rossiya → Usmonli sultonligi → Hindiston
- Usmonli sultonligi → Rossiya → Hindiston
- Hindiston → Rossiya → Usmonli sultonligi
- Rossiya → Hindiston → Usmonli sultonligi
I: Rossiya bilan elchilik 1810-yilda, Usmonli bilan 1819–1820-yillarda, Hindistonga dastlabki elchilik 1837-yilda.

## 3 | Xronologiya | yangi nashr 174
S: Muhammad Alixon Usmonlilar poytaxtiga elchiliklarni qaysi yillarda yuborgan?
+ 1833 va 1837-yillarda
- 1819 va 1820-yillarda
- 1810 va 1831-yillarda
- 1831 va 1850-yillarda
I: Muhammad Alixon 1833 va 1837-yillarda Usmonlilar poytaxtiga elchilik yuborgan; 1819–1820 — munosabatlarning boshlanishi.

''',4:'''## 4 | Taqqoslash | yangi nashr 174
S: Minglar talablarining uchinchi va beshinchi bandlarida qanday umumiy jihat bor?
+ boj va yig‘imlar Qo‘qon foydasiga undirilishi
- koshg‘arliklarning gunohlari kechirilishi
- musodara qilingan mol-mulkning qaytarilishi
- xorijliklarning Xitoy ma’muriyati va politsiyasiga bo‘ysunishi
I: Uchinchi bandda elchilar va savdogarlardan olinadigan boj, beshinchi bandda xorijliklar mollari uchun yig‘imlar Qo‘qonga tegishli bo‘lishi so‘ralgan.

## 4 | Sabab-oqibat | yangi nashr 172–173
S: 1782–1831-yillarda Xitoy bilan munosabatlarda Qo‘qon mavqei kuchayganini qaysi dalil ko‘rsatadi?
+ Xitoy avval yillik mablag‘ to‘lashga, keyin talablarga yon berishga rozi bo‘lgan
- Qo‘qon Xitoyga har yili soliq to‘lay boshlagan
- Xitoy Koshg‘ardagi Qo‘qon vakolatxonasini yopib qo‘ygan
- Qo‘qon Jahongirxo‘ja avlodlarini Koshg‘ar taxtiga o‘tqazib, ular orqali boshqargan
I: Elchiliklardan keyin Xitoy Qo‘qonga yillik mablag‘ to‘lagan, 1831-yilda esa zaifligini tan olib, Qo‘qon talablariga yon bergan.

''',5:'''## 5 | Qo‘llash | yangi nashr 172, 174
S: Mirza Muhammad Rahim elchiligi boshlangan yildan Usmonli bilan elchilik munosabatlari boshlangan yilgacha necha yil o‘tgan?
+ 27 yil
- 37 yil
- 23 yil
- 28 yil
I: 1819 − 1792 = 27 yil.

## 5 | Sabab-oqibat | yangi nashr 172–173
S: Qaysi tadbir Qo‘qonning Sharqiy Turkistondagi savdo mavqeini kuchaytirishga XIZMAT QILMAGAN?
+ Bobobek boshchiligida qo‘shin yuborilishi
- xudoydod mansabining joriy etilishi
- 1831-yilgi Qo‘qon–Pekin shartnomasi
- Norbo‘taxonning Pekinga elchiliklari
I: Bobobek qo‘shini jung‘orlarga qarshi yuborilib, mag‘lub bo‘lgan; qolgan tadbirlar Qo‘qon savdosini kuchaytirgan.

'''}
for d,txt in A.items():
    i=s.index(f"## {d+1} |") if d<5 else len(s)
    s=s[:i]+txt+s[i:] if d<5 else s.rstrip("\n")+"\n\n"+txt
open(p,'w').write(s)
