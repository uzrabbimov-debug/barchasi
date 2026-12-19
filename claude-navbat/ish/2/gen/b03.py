# -*- coding: utf-8 -*-
"""3-bo‘lim. STATIKA — 30 ta MS+ masala."""
from umumiy import M, yoz, f

DEG = lambda x: f(x, 3) + "°"

M("Bir jinsli narvon silliq vertikal devorga suyab qo‘yilgan; narvon va pol orasidagi ishqalanish koeffitsiyenti 0,4. "
  "Narvon pol bilan qanday eng kichik burchak hosil qilganda ham sirpanmay turadi?",
  "degrees(atan(1/(2*0.4)))", ["45", "degrees(atan(0.4))", "degrees(atan(2/0.4))"], "°",
  "Devor silliq, shuning uchun uning reaksiyasi gorizontal: N₂ = F_ishq ≤ μmg. "
  "Pastki uchga nisbatan momentlar: N₂L sin α = mg(L/2) cos α, bundan tg α = 1/(2μ) = 1,25. "
  "α_min ≈ 51,3°. "
  "tg α = μ sharti qiya tekislikdagi brusokka tegishli, narvonga emas.",
  "195–201", "fzi_031", yoz=DEG)

M("Massasi 10 kg bo‘lgan bir jinsli sterjen bir uchi bilan devorga sharnir orqali mahkamlangan va gorizontal holatda "
  "turibdi. Uning erkin uchiga 20 kg yuk osilgan, shu uchni sterjen bilan 30° burchak hosil qiluvchi tros devorga "
  "bog‘lab turadi. Tros taranglik kuchini toping. g = 10 m/s².",
  "(10*10/2+20*10)/sin(radians(30))", ["(10*10/2+20*10)", "(10+20)*10", "(10+20)*10/sin(radians(30))"], "N",
  "Sharnirga nisbatan momentlar tenglamasi: T·L·sin 30° = m₁g·L/2 + m₂g·L. "
  "Bundan T·0,5 = 50 + 200 va T = 500 N. "
  "600 N javobi sterjen og‘irligini uning uchiga qo‘yilgan deb olishdan kelib chiqadi. "
  "sin 30° ni unutish esa trosning faqat tik tashkil etuvchisini topishga olib keladi.",
  "195–201", "fzi_031")

M("Radiusi 12 sm bo‘lgan bir jinsli yupqa disk chetidan radiusi 6 sm bo‘lgan doiraviy teshik kesib olindi; teshik disk "
  "chetiga ichkaridan urinadi. Qolgan qismning og‘irlik markazi disk markazidan qancha masofada?",
  "12/6", ["12/2", "12/4", "12/8"], "sm",
  "Kesilgan qism massasi butun disknikining 1/4 qismi, uning markazi disk markazidan R/2 = 6 sm uzoqlikda. "
  "Qolgan qism uchun: (3/4)·x = (1/4)·6, bundan x = 2 sm (teshikka qarama-qarshi tomonda). "
  "3 sm javobi qolgan massani butun disk massasi deb olishdan kelib chiqadi. "
  "Manfiy massa usuli bunday masalalarni bir qatorda yechadi.",
  "202–208", "fzi_030")

M("Uzunligi 24 sm bo‘lgan uchta bir xil g‘isht stol chetidan bir-birining ustiga pog‘ona qilib terildi. Eng yuqoridagi "
  "g‘isht stol chetidan ko‘pi bilan qancha chiqib turishi mumkin?",
  "24/2*(1+1/2+1/3)", ["24/2", "24/2+24/4", "24*1.5"], "sm",
  "Har bir yuqori to‘plamning og‘irlik markazi pastdagi g‘isht chetida bo‘lishi kerak. "
  "Eng yuqori g‘isht L/2, ikkinchisi L/4, uchinchisi L/6 ga suriladi. "
  "Jami L/2·(1 + 1/2 + 1/3) = 12·11/6 = 22 sm. "
  "Har g‘ishtni L/2 ga surish (36 sm) butun to‘plamni ag‘darib yuboradi.",
  "202–208", ["fzi_030", "fzi_031"])

M("Uzunligi 4 m bo‘lgan bir jinsli bo‘lmagan xodaning A uchini yerdan ko‘tarish uchun 300 N, B uchini ko‘tarish uchun "
  "500 N kuch kerak. Xodaning og‘irlik markazi A uchidan qancha masofada?",
  "4*500/(300+500)", ["4*300/(300+500)", "4/2", "4*300/500"], "m",
  "Ikki kuch yig‘indisi og‘irlikka teng: P = 800 N. "
  "A uchini ko‘targanda B tayanch bo‘ladi: 300·4 = 800·(4 − x), bundan x = 2,5 m. "
  "Og‘irlik markazi og‘irroq ko‘tariladigan B uchga yaqin, ya’ni A dan 2,5 m. "
  "1,5 m — og‘irlik markazining B uchdan masofasi.",
  "202–208", ["fzi_030", "fzi_031"])

M("Bir jinsli kub qiyalik burchagini asta-sekin oshirish mumkin bo‘lgan taxta ustida turibdi; ishqalanish koeffitsiyenti "
  "0,8. Qiyalik burchagi qanday qiymatga yetganda kub harakatga keladi?",
  "degrees(atan(0.8))", ["45", "degrees(atan(1/0.8))", "degrees(atan(0.5))"], "°",
  "Kub ikki usulda muvozanatni yo‘qotishi mumkin: sirpanish (tg α > μ) yoki ag‘darilish (tg α > 1). "
  "μ = 0,8 < 1 bo‘lgani uchun sirpanish birinchi boshlanadi: α = arctg 0,8 ≈ 38,7°. "
  "45° — ag‘darilish burchagi, unga yetmasdan kub sirpanib ketadi. "
  "Agar μ > 1 bo‘lganda kub ag‘darilar edi.",
  "195–201", "fzi_031", yoz=DEG)

M("Radiusi 50 sm, massasi 20 kg bo‘lgan g‘ildirakni balandligi 10 sm bo‘lgan pog‘onaga chiqarish uchun uning o‘qiga "
  "qo‘yiladigan eng kichik gorizontal kuchni toping. g = 10 m/s².",
  "200*(2*50*10-10**2)**0.5/(50-10)", ["200", "200*(50-10)/(2*50*10-10**2)**0.5", "200*(2*50*10-10**2)**0.5/50"], "N",
  "G‘ildirak pog‘ona qirrasi atrofida aylanadi, shuning uchun momentlar shu nuqtaga nisbatan olinadi. "
  "Og‘irlik kuchi yelkasi √(2Rh − h²) = 30 sm, gorizontal kuch yelkasi R − h = 40 sm. "
  "F·40 = 200·30 dan F = 150 N. "
  "Yelkalarni almashtirib olish 267 N beradi.",
  "195–201", "fzi_031")

M("Massasi 2 kg bo‘lgan chiroq shiftga ikki arqon bilan osilgan: arqonlar shift bilan 30° va 60° burchak hosil qiladi. "
  "Kattaroq taranglik kuchini toping. g = 10 m/s².",
  "20*sin(radians(60))", ["20*sin(radians(30))", "20", "20/3**0.5"], "N",
  "Gorizontal muvozanat: T₁ cos 30° = T₂ cos 60°, ya’ni T₂ = √3·T₁. "
  "Tik muvozanat: T₁ sin 30° + T₂ sin 60° = 20, bundan 2T₁ = 20, T₁ = 10 N. "
  "Demak T₂ = 10√3 ≈ 17,3 N — tikroq arqon ko‘proq yuk ko‘taradi. "
  "Har bir arqonni yarim og‘irlikni ushlaydi deb o‘ylash burchaklarni hisobga olmaydi.",
  "195–201", "fzi_031")

M("80 kg massali yuk uchta ko‘char blokdan iborat tizim bilan ko‘tarilmoqda: har bir ko‘char blok alohida ipga osilgan, "
  "ip uchi oldingi blok o‘qiga bog‘langan (Arximed tizimi). Har bir blok massasi 1 kg. Yukni tekis ko‘tarish uchun oxirgi "
  "ip uchiga qanday kuch qo‘yish kerak? g = 10 m/s².",
  "(((800+10)/2+10)/2+10)/2", ["800/8", "800/6", "800/8+15"], "N",
  "Har bir ko‘char blok o‘ziga osilgan yukni va o‘z og‘irligini ikki ipga teng bo‘ladi. "
  "Birinchi blok ipida (800 + 10)/2 = 405 N, ikkinchisida (405 + 10)/2 = 207,5 N, uchinchisida (207,5 + 10)/2 ≈ 108,8 N. "
  "Bloklar og‘irligini hisobga olmaslik 100 N beradi. "
  "800/6 — bitta ip oltita tarmoqli polispast uchun formula, bu tizimga mos emas.",
  "209–212", ["fzi_031"])

M("Massasi 10 kg bo‘lgan bir jinsli sterjen pastki uchi bilan polga sharnir orqali mahkamlangan va gorizont bilan 60° "
  "burchak hosil qilib turibdi. Sterjenning yuqori uchi gorizontal ip bilan devorga bog‘langan. Ip tarangligini toping. g = 10 m/s².",
  "100/(2*tan(radians(60)))", ["100/2", "100*tan(radians(60))/2", "100/tan(radians(60))"], "N",
  "Sharnirga nisbatan: ip kuchi yelkasi L sin 60°, og‘irlik kuchi yelkasi (L/2) cos 60°. "
  "T·L sin 60° = mg·(L/2)·cos 60°, bundan T = mg/(2 tg 60°) ≈ 28,9 N. "
  "57,7 N javobi og‘irlikni sterjen uchiga qo‘yilgan deb olishdan kelib chiqadi. "
  "Burchak tik bo‘lgani sari ip tarangligi kamayadi.",
  "195–201", "fzi_031")

M("Uzunligi 40 sm bo‘lgan bir jinsli sim o‘rtasidan to‘g‘ri burchak ostida bukildi. Hosil bo‘lgan jismning og‘irlik "
  "markazi bukilish nuqtasidan qancha masofada?",
  "20*2**0.5/4", ["20/2", "20/4", "20*2**0.5/2"], "sm",
  "Har bir yarim (20 sm) ning og‘irlik markazi o‘z o‘rtasida, bukilish nuqtasidan 10 sm. "
  "Ikki teng massa markazi koordinatalari (10; 0) va (0; 10), umumiy markaz (5; 5). "
  "Masofa 5√2 ≈ 7,07 sm. "
  "Og‘irlik markazi jism ichida emas, bo‘shliqda yotadi — bu bukilgan jismlar uchun odatiy hol.",
  "202–208", "fzi_030")

M("Yelkalari teng bo‘lmagan pallali tarozida jism chap pallaga qo‘yilganda 2,25 kg, o‘ng pallaga qo‘yilganda 4 kg toshlar "
  "bilan muvozanatlashdi. Jismning haqiqiy massasini toping.",
  "(2.25*4)**0.5", ["(2.25+4)/2", "4", "2.25"], "kg",
  "Yelkalar l₁ va l₂ bo‘lsin: m·l₁ = 2,25·l₂ va 4·l₁ = m·l₂. "
  "Tenglamalarni ko‘paytirib m² = 2,25·4, bundan m = 3 kg. "
  "Arifmetik o‘rtacha (3,125 kg) yelkalar nisbati 1 ga yaqin bo‘lgandagina taxminan to‘g‘ri. "
  "To‘g‘ri javob — geometrik o‘rtacha.",
  "195–201", "fzi_031")

M("Oralig‘i 10 m bo‘lgan ikki ustun orasiga tortilgan kir yoyadigan arqon o‘rtasiga 2 kg yuk osildi va arqon o‘rtasi "
  "25 sm ga osildi. Arqon taranglik kuchini toping (arqon massasini hisobga olmang). g = 10 m/s².",
  "20/(2*0.25/(5**2+0.25**2)**0.5)", ["20/2", "20", "20/(0.25/(5**2+0.25**2)**0.5)"], "N",
  "Arqon yarmi gorizont bilan kichik α burchak hosil qiladi: sin α = 0,25/√(25 + 0,0625) ≈ 0,05. "
  "Tik muvozanat: 2T sin α = mg, bundan T = 20/(2·0,05) ≈ 200 N. "
  "Arqon qancha tarang tortilsa (α kichik), taranglik shuncha katta bo‘ladi. "
  "Shuning uchun arqonni butunlay to‘g‘ri tortib, unga yuk osib bo‘lmaydi.",
  "195–201", "fzi_031")

M("Uzunligi 6 m, massasi 60 kg bo‘lgan bir jinsli to‘sin ikki tayanchda yotibdi: biri chap uchidan 1 m uzoqlikda, "
  "ikkinchisi o‘ng uchida. Chap uchidan 2 m uzoqlikda 80 kg massali odam turibdi. O‘ng tayanchning reaksiya kuchini "
  "toping. g = 10 m/s².",
  "1400-(600*3+800*4)/5", ["1400/2", "(600*3+800*4)/5", "1400-(600*3+800*4)/6"], "N",
  "O‘ng tayanchga nisbatan momentlar: R₁·5 = 600·3 + 800·4, bundan R₁ = 1000 N. "
  "Kuchlar yig‘indisidan R₂ = 1400 − 1000 = 400 N. "
  "Reaksiyalarni teng deb olish (700 N) yuklarning joylashuvini e’tiborsiz qoldiradi. "
  "Yelkalarni to‘sin uchidan emas, tayanchdan o‘lchash kerak.",
  "195–201", "fzi_031")

M("Uzunligi 4 m, massasi 20 kg bo‘lgan bir jinsli taxta stol ustiga qo‘yilgan bo‘lib, 1,5 m qismi stol chetidan chiqib "
  "turibdi. Massasi 60 kg bo‘lgan bola taxtaning chiqib turgan qismi bo‘ylab stol chetidan ko‘pi bilan qancha uzoqlasha oladi?",
  "20*0.5/60", ["1.5", "0.5", "20*1/60"], "m",
  "Taxta ag‘darilishi stol cheti atrofida bo‘ladi. "
  "Taxtaning og‘irlik markazi stol chetidan ichkarida 2 − 1,5 = 0,5 m uzoqlikda. "
  "Muvozanat chegarasi: 20·0,5 = 60·x, bundan x ≈ 0,17 m. "
  "Taxtaning uchigacha borish mumkin degan javob (1,5 m) bola og‘irligi hosil qiladigan momentni e’tiborsiz qoldiradi.",
  "195–201", ["fzi_031", "fzi_030"])

M("Massasi 2 kg, radiusi 10 sm bo‘lgan shar silliq vertikal devorga ip yordamida osilgan; ipning uzunligi 10 sm, u shar "
  "sirtiga mahkamlangan va davomi shar markazidan o‘tadi. Sharning devorga bosim kuchini toping. g = 10 m/s².",
  "20*tan(asin(10/(10+10)))", ["20/cos(asin(10/(10+10)))", "20/2", "20"], "N",
  "Ip davomi shar markazidan o‘tgani uchun ip devor bilan sin α = R/(L + R) = 0,5, ya’ni α = 30° burchak hosil qiladi. "
  "Uchta kuch muvozanati: T cos α = mg, N = T sin α. "
  "Demak N = mg·tg 30° ≈ 11,5 N. "
  "23,1 N — ipning taranglik kuchi, devorga bosim emas.",
  "195–201", "fzi_031")

M("Uzunligi 1,2 m bo‘lgan sterjenning chiziqli zichligi bir uchidan boshlab masofaga to‘g‘ri proporsional ortib boradi. "
  "Sterjen og‘irlik markazi shu uchidan qancha masofada?",
  "2*1.2/3", ["1.2/2", "1.2/3", "3*1.2/4"], "m",
  "Massa elementi dm ∝ x dx, og‘irlik markazi x_c = ∫x² dx/∫x dx = (L³/3)/(L²/2) = 2L/3. "
  "L = 1,2 m bo‘lsa, x_c = 0,8 m. "
  "Bir jinsli sterjen uchun L/2 to‘g‘ri, bu yerda massa og‘ir uchga to‘plangan. "
  "0,4 m — og‘irlik markazining og‘ir uchdan masofasi.",
  "202–208", "fzi_030")

M("Uzunligi 1 m, massasi 2 kg bo‘lgan bir jinsli sterjenning chap uchiga 3 kg, o‘ng uchiga 1 kg yuk osilgan. Sterjen "
  "gorizontal turishi uchun uni chap uchdan qanday masofada osib qo‘yish kerak?",
  "(2*0.5+1*1)/(3+2+1)", ["1*1/(3+1)", "0.5", "(2*0.5+1*1)/(3+2)"], "m",
  "Osilish nuqtasi tizim og‘irlik markazida bo‘lishi kerak. "
  "x = (3·0 + 2·0,5 + 1·1)/6 = 2/6 ≈ 0,33 m. "
  "Sterjen massasini e’tiborsiz qoldirish 0,25 m beradi. "
  "Massalarning yig‘indisini maxrajga to‘liq qo‘yish shart.",
  "202–208", ["fzi_030", "fzi_031"])

M("Uzunligi 5 m, massasi 20 kg bo‘lgan narvon silliq devorga pol bilan 60° burchak hosil qilib suyalgan; pol bilan "
  "ishqalanish koeffitsiyenti 0,4. Massasi 60 kg bo‘lgan odam narvon bo‘ylab pastdan ko‘pi bilan qancha masofaga ko‘tarila oladi? g = 10 m/s².",
  "(0.4*800*5*sin(radians(60))-200*2.5*cos(radians(60)))/(600*cos(radians(60)))",
  ["5", "2.5", "0.4*800*5*sin(radians(60))/(600*cos(radians(60)))"], "m",
  "Polning normal reaksiyasi 800 N, eng katta ishqalanish 320 N; u devor reaksiyasini muvozanatlaydi. "
  "Pastki uchga nisbatan: N_d·L sin 60° = 200·(L/2) cos 60° + 600·x cos 60°. "
  "1386 = 250 + 300x, bundan x ≈ 3,79 m. "
  "Narvon og‘irligini unutish 4,62 m beradi — bu xavfli ortiqcha baho.",
  "195–201", "fzi_031")

M("Yer va Oy markazlari orasidagi masofa 384 000 km, Yer massasi Oynikidan 81 marta katta. Yer–Oy tizimining massa "
  "markazi Yer markazidan qancha masofada?",
  "384000/82", ["384000*81/82", "384000/2", "384000/82*10"], "km",
  "Massa markazi x = d·m/(M + m) = 384 000/82 ≈ 4680 km. "
  "Bu Yer radiusidan (6400 km) kichik, ya’ni massa markazi Yer ichida yotadi. "
  "379 300 km — massa markazining Oy markazidan masofasi. "
  "Massalar nisbatini masofaga teskari qo‘llash kerak.",
  "202–208", "fzi_030")

M("Eni 2 m, massasi 30 kg bo‘lgan darvoza tavaqasi bir-biridan 1,5 m tik masofadagi ikki ilgakka osilgan; tavaqaning "
  "og‘irlik markazi uning o‘rtasida. Yuqori ilgakka ta’sir etuvchi gorizontal kuchni toping. g = 10 m/s².",
  "300*1/1.5", ["300/2", "300", "300*2/1.5"], "N",
  "Pastki ilgakka nisbatan momentlar: gorizontal kuch F·1,5 m ga og‘irlik kuchi 300 N·1 m teng. "
  "Bundan F = 200 N; pastki ilgakda shuncha kuch teskari yo‘nalgan. "
  "150 N — og‘irlikni ikki ilgakka teng bo‘lish, bu tik tashkil etuvchi bilan adashtirishdir. "
  "Yelkani tavaqa enining yarmi deb olish kerak.",
  "195–201", "fzi_031")

M("80 kg massali usta 20 kg massali osma taxtada turib, shiftdagi qo‘zg‘almas blokdan o‘tgan arqonning bir uchidan "
  "tortmoqda; arqonning ikkinchi uchi taxtaga bog‘langan. Usta o‘zini taxta bilan birga tekis ko‘tarishi uchun arqonni "
  "qanday kuch bilan tortishi kerak? g = 10 m/s².",
  "(800+200)/2", ["800+200", "800", "800/2"], "N",
  "Usta va taxtani bitta tizim deb qarasak, unga yuqoriga ikkita arqon tarmog‘i tortadi: 2T. "
  "Tekis ko‘tarilish sharti 2T = (80 + 20)·10, bundan T = 500 N. "
  "Usta qo‘llari bilan 500 N tortadi va taxtaga 800 − 500 = 300 N bosadi. "
  "1000 N javobi ustaning o‘zi ham arqonga osilganini hisobga olmaydi.",
  "209–212", "fzi_031")

M("Tomoni 12 sm bo‘lgan kvadrat shakldagi bir jinsli plastinkaning bir burchagidan tomoni 6 sm bo‘lgan kvadrat kesib "
  "olindi. Qolgan qismning og‘irlik markazi kvadrat markazidan qancha masofaga siljidi?",
  "12/12*2**0.5", ["12/12", "12/6*2**0.5", "12*2**0.5/4"], "sm",
  "Kesilgan qism massasi 1/4, uning markazi kvadrat markazidan har o‘q bo‘yicha a/4 = 3 sm uzoqlikda. "
  "Qolgan qism uchun: (3/4)·x = (1/4)·3, bundan har o‘q bo‘yicha x = 1 sm. "
  "Diagonal bo‘yicha siljish √2 ≈ 1,41 sm, kesilgan burchakka qarama-qarshi tomonga. "
  "1 sm — siljishning faqat bitta o‘qdagi tashkil etuvchisi.",
  "202–208", "fzi_030")

M("Kran strelasi pastki uchi bilan sharnirga mahkamlangan va gorizont bilan 60° burchak hosil qiladi. Strelaning yuqori "
  "uchiga 1000 N yuk osilgan va shu uch gorizontal tros bilan ushlab turiladi. Strela massasi hisobga olinmasin. Tros "
  "taranglik kuchini toping.",
  "1000/tan(radians(60))", ["1000", "1000/sin(radians(60))", "1000*tan(radians(60))"], "N",
  "Vaznsiz strela faqat o‘z o‘qi bo‘ylab kuch uzatadi, shuning uchun yuqori uchdagi uch kuch yopiq uchburchak hosil qiladi. "
  "Tik: S sin 60° = 1000 N; gorizontal: T = S cos 60°. "
  "Demak T = 1000/tg 60° ≈ 577 N, strela esa 1155 N siqiladi. "
  "1155 N — strela siqilish kuchi, tros taranglik kuchi emas.",
  "195–201", "fzi_031")

M("Asosi 0,6 m bo‘lgan baland bir jinsli yashik yuk mashinasi kuzovida turibdi. Mashina 5 m/s² tezlanish bilan "
  "tormozlanadi; yashik sirpanmaydi. Yashik ag‘darilmasligi uchun uning balandligi ko‘pi bilan qancha bo‘lishi mumkin? g = 10 m/s².",
  "2*10*0.6/(2*5)", ["10*0.6/(2*5)", "10*0.6/(2*5)/2", "4*10*0.6/(2*5)"], "m",
  "Mashina bilan bog‘liq sistemada yashikning og‘irlik markaziga oldinga yo‘nalgan ma inersiya kuchi qo‘yiladi. "
  "Old qirraga nisbatan ag‘darilmaslik sharti: ma·(H/2) ≤ mg·(b/2), bundan H ≤ gb/a = 1,2 m. "
  "0,6 m — og‘irlik markazining eng katta balandligi, yashikning o‘zi ikki baravar baland bo‘lishi mumkin. "
  "Shart ishqalanish yetarli bo‘lgandagina o‘rinli.",
  "195–201", ["fzi_031", "fzi_030"])

M("Asosining eni 0,5 m bo‘lgan baland yashikni polda gorizontal kuch bilan itarishmoqda; ishqalanish koeffitsiyenti 0,5. "
  "Kuch qo‘yilgan nuqta qanday eng kichik balandlikda bo‘lsa, yashik sirpanmasdan ag‘dariladi?",
  "0.5/(2*0.5)", ["0.5/2", "0.5/0.5*2", "0.5/4"], "m",
  "Sirpanish F = μmg da boshlanadi. "
  "Old qirraga nisbatan ag‘darilish sharti F·h ≥ mg·b/2. "
  "F = μmg qo‘yilsa, h ≥ b/(2μ) = 0,5 m. "
  "Bu natija yashik balandligiga bog‘liq emas, faqat asos eni va μ ga bog‘liq.",
  "195–201", "fzi_031")

M("Massasi 4 kg bo‘lgan bir jinsli sterjen yuqori uchi bilan sharnirga osilgan. Pastki uchiga qo‘yilgan gorizontal kuch "
  "uni vertikaldan 30° ga og‘dirib ushlab turibdi. Kuchni toping. g = 10 m/s².",
  "40*tan(radians(30))/2", ["40*tan(radians(30))", "40/2", "40"], "N",
  "Sharnirga nisbatan: F·L cos 30° = mg·(L/2) sin 30°. "
  "Bundan F = (mg/2)·tg 30° ≈ 11,5 N. "
  "23,1 N — og‘irlikni sterjen uchiga qo‘yilgan deb olish xatosi. "
  "Yelkani kuch chizig‘idan aylanish o‘qigacha perpendikulyar masofa sifatida olish kerak.",
  "195–201", "fzi_031")

M("Uzunligi 1 m bo‘lgan sterjenning bir yarmi po‘latdan (7,8 g/sm³), ikkinchi yarmi alyuminiydan (2,7 g/sm³) yasalgan, "
  "ko‘ndalang kesimi bir xil. Sterjenning og‘irlik markazi po‘lat uchidan qancha masofada?",
  "(7.8*0.25+2.7*0.75)/(7.8+2.7)", ["0.5", "0.25", "1-(7.8*0.25+2.7*0.75)/(7.8+2.7)"], "m",
  "Yarimlar massalari zichliklarga proporsional: 7,8 va 2,7 ulush. "
  "Markazlar po‘lat uchidan 0,25 m va 0,75 m da: x = (7,8·0,25 + 2,7·0,75)/10,5 ≈ 0,38 m. "
  "0,62 m — xuddi shu nuqtaning alyuminiy uchidan masofasi. "
  "Og‘irlik markazi og‘ir materialga yaqinlashadi.",
  "202–208", "fzi_030")

M("Og‘irligi 10 N bo‘lgan shar har biri gorizont bilan 45° burchak hosil qiluvchi ikki silliq qiya tekislik orasidagi "
  "novda yotibdi. Sharning har bir tekislikka bosim kuchini toping.",
  "10/(2*cos(radians(45)))", ["10/2", "10", "10/cos(radians(45))"], "N",
  "Har bir reaksiya kuchi tekislikka perpendikulyar, ya’ni vertikal bilan 45° hosil qiladi. "
  "Gorizontal tashkil etuvchilar o‘zaro yo‘qoladi, tiklari esa og‘irlikni ushlaydi: 2N cos 45° = P. "
  "N = 10/√2 ≈ 7,07 N. "
  "Har tekislikka og‘irlikning yarmi tushadi degan javob (5 N) kuchlarning qiya yo‘nalishini unutishdir.",
  "195–201", "fzi_031")

M("Minorali kran gorizontal strelasi tayanch ustunga nisbatan ikki tomonga chiqqan. Ustundan 20 m uzoqlikka 2 t yuk osilgan, "
  "strelaning o‘zi 1 t massali bo‘lib, og‘irlik markazi yuk tomonda ustundan 5 m uzoqlikda. Ustunning qarama-qarshi "
  "tomonida 5 m masofada qancha massali posangi bo‘lsa, ustunga ag‘daruvchi moment ta’sir qilmaydi?",
  "(2*20+1*5)/5", ["2*20/5", "(2*20-1*5)/5", "(2*20+1*5)/5+1"], "t",
  "Ustun o‘qiga nisbatan momentlar muvozanati: m·5 = 2·20 + 1·5. "
  "Bundan m = 45/5 = 9 t. "
  "Strela og‘irligini hisobga olmaslik 8 t beradi. "
  "7 t javobi strela og‘irlik markazini posangi tomonda deb olishdan kelib chiqadi.",
  "195–201", ["fzi_031", "fzi_030"])

yoz(3)
