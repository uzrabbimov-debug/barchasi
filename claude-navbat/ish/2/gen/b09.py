# -*- coding: utf-8 -*-
"""9-bo‘lim. ELEKTROSTATIKA — 30 ta MS+ masala."""
from umumiy import M, yoz, f

M("Bir xil o‘lchamli ikki metall sharcha +6 μC va −2 μC zaryadga ega bo‘lib, bir-biri bilan 0,9 N kuch bilan tortishadi. "
  "Sharchalar bir-biriga tekkizilib, avvalgi masofaga qaytarildi. Endi ular qanday kuch bilan ta’sirlashadi?",
  "0.9*2*2/(6*2)", ["0.9", "0.9*4*4/(6*2)", "0"], "N",
  "Tekkizilganda umumiy zaryad (+6 − 2) = +4 μC teng bo‘linadi: har birida +2 μC. "
  "Kuch zaryadlar ko‘paytmasiga proporsional: |6·(−2)| = 12 edi, endi 2·2 = 4. "
  "F₂ = 0,9·4/12 = 0,3 N, endi sharchalar itarishadi. "
  "Zaryadlar o‘zaro yo‘qolib ketadi degan fikr (0) saqlanish qonuniga zid.",
  "452–457", ["fzi_077", "fzi_078"])

M("Bir-biridan 30 sm masofada +q va +4q nuqtaviy zaryadlar mahkamlangan. Uchinchi zaryadni +q zaryaddan qanday masofaga "
  "qo‘yilsa, unga ta’sir etuvchi natijaviy kuch nolga teng bo‘ladi?",
  "30/3", ["30/5", "30/2", "30*2/3"], "sm",
  "Kuchlar teng bo‘lishi uchun kq/x² = k·4q/(30 − x)², ya’ni (30 − x)/x = 2. "
  "x = 10 sm — kichik zaryadga yaqinroq nuqta. "
  "Masofani zaryadlar nisbatida (1 : 4) bo‘lish 6 sm beradi — kvadrat bog‘lanish unutilgan. "
  "Natija uchinchi zaryadning kattaligi va ishorasiga bog‘liq emas.",
  "452–457", ["fzi_078"])

M("Massasi 0,9 g bo‘lgan bir xil zaryadlangan ikki sharcha bir nuqtaga osilgan, har birining uzunligi 10√2 sm bo‘lgan "
  "iplarda turibdi; iplar orasidagi burchak 90°. Har bir sharcha zaryadini toping. k = 9·10⁹ N·m²/C², g = 10 m/s².",
  "2*0.1*2**0.5*sin(radians(45))*(0.9e-3*10/9e9)**0.5*1e6", ["0.1*2**0.5*sin(radians(45))*(0.9e-3*10/9e9)**0.5*1e6", "4*0.1*2**0.5*sin(radians(45))*(0.9e-3*10/9e9)**0.5*1e6", "0.1*2**0.5*(0.9e-3*10/9e9)**0.5*1e6"], "μC",
  "Har bir ip vertikal bilan 45° hosil qiladi, shuning uchun Kulon kuchi F = mg·tg 45° = 9·10⁻³ N. "
  "Sharchalar orasidagi masofa r = 2L sin 45° = 0,2 m. "
  "q = r√(F/k) = 0,2·10⁻⁶ C = 0,2 μC. "
  "Masofani ip uzunligiga teng deb olish 0,14 μC degan xato javob beradi.",
  "452–457", ["fzi_078", "fzi_031"])

M("Tomoni 10 sm bo‘lgan kvadratning uchlarida 1 nC li zaryadlar joylashgan: bir tomondagi ikki uchida musbat, qarshi "
  "tomondagi ikki uchida manfiy. Kvadrat markazidagi maydon kuchlanganligini toping. k = 9·10⁹ N·m²/C².",
  "4*2**0.5*9e9*1e-9/0.1**2", ["0", "4*9e9*1e-9/0.1**2", "8*9e9*1e-9/0.1**2"], "V/m",
  "Har bir zaryadning markazdagi maydoni E₀ = kq/(a²/2) = 1800 V/m. "
  "Diagonal bo‘yicha qarama-qarshi turgan +q va −q maydonlari bir tomonga yo‘nalib qo‘shiladi: 2E₀. "
  "Ikki diagonal perpendikulyar, shuning uchun E = 2E₀√2 ≈ 5090 V/m. "
  "Simmetriya tufayli nol degan javob faqat barcha zaryadlar bir xil ishorali bo‘lganda to‘g‘ri.",
  "458–464", ["fzi_079"])

M("Ikki katta parallel plastinka bir xil ishorali zaryadlangan: sirt zichliklari σ va 3σ, bu yerda σ = 8,85 nC/m². "
  "Plastinkalar orasidagi maydon kuchlanganligini toping. ε₀ = 8,85·10⁻¹² F/m.",
  "(3-1)*8.85e-9/(2*8.85e-12)", ["(3+1)*8.85e-9/(2*8.85e-12)", "(3+1)*8.85e-9/8.85e-12", "8.85e-9/(2*8.85e-12)"], "V/m",
  "Har bir cheksiz plastinka E = σ/(2ε₀) maydon hosil qiladi. "
  "Plastinkalar orasida maydonlar qarama-qarshi yo‘nalgan: E = (3σ − σ)/(2ε₀) = σ/ε₀ = 1000 V/m. "
  "Tashqarida ular qo‘shiladi: 2000 V/m. "
  "Kondensator formulasi σ/ε₀ ni har bir plastinkaga qo‘llash 4000 V/m degan xato beradi.",
  "465–470", ["fzi_080", "fzi_079"])

M("Radiusi 10 sm bo‘lgan o‘tkazgich sharning sirtidagi potensial 900 V. Shar markazidagi potensialni toping.",
  "900", ["0", "900*2", "900/2"], "V",
  "Elektrostatik muvozanatda o‘tkazgich ichida maydon nolga teng. "
  "Maydon nol bo‘lgan sohada potensial o‘zgarmaydi, shuning uchun markazdagi potensial sirtdagi bilan bir xil: 900 V. "
  "«Markazda maydon nol — potensial ham nol» degan fikr E bilan φ ni adashtirishdir. "
  "Butun o‘tkazgich ekvipotensial jism.",
  "465–470", ["fzi_083", "fzi_080"])

M("Tinch turgan elektron 100 V potensiallar farqida tezlatildi. Elektron qanday tezlikka erishadi? e = 1,6·10⁻¹⁹ C, "
  "mₑ = 9,1·10⁻³¹ kg.",
  "(2*1.6e-19*100/9.1e-31)**0.5", ["(1.6e-19*100/9.1e-31)**0.5", "2*1.6e-19*100/9.1e-31", "(4*1.6e-19*100/9.1e-31)**0.5"], "m/s",
  "Maydon ishi elektron kinetik energiyasiga aylanadi: eU = mv²/2. "
  "v = √(2eU/m) ≈ 5,9·10⁶ m/s. "
  "Ildizni unutish (3,5·10¹³) tezlik emas, uning kvadratini beradi. "
  "Bu tezlik yorug‘lik tezligidan ancha kichik, shuning uchun klassik formula o‘rinli.",
  "471–476", ["fzi_082"])

M("Elektron yassi kondensator plastinkalariga parallel ravishda 2·10⁷ m/s tezlik bilan uchib kirdi. Plastinkalar "
  "uzunligi 5 sm, maydon kuchlanganligi 2·10⁴ V/m. Kondensatordan chiqishda elektron dastlabki yo‘nalishidan qancha "
  "og‘adi? e/m = 1,76·10¹¹ C/kg.",
  "1.76e11*2e4*0.05**2/(2*(2e7)**2)*100", ["1.76e11*2e4*0.05**2/((2e7)**2)*100", "1.76e11*2e4*0.05**2/(4*(2e7)**2)*100", "1.76e11*2e4*0.05/(2*(2e7)**2)*100"], "sm",
  "Plastinkalar bo‘ylab elektron tekis harakatlanadi: t = L/v₀ = 2,5·10⁻⁹ s. "
  "Ko‘ndalang yo‘nalishda tezlanish a = eE/m ≈ 3,5·10¹⁵ m/s². "
  "Og‘ish y = at²/2 = eEL²/(2mv₀²) ≈ 1,1 sm. "
  "Bu gorizontal otilgan jism masalasining aynan o‘xshashi; 1/2 ni unutish 2,2 sm beradi.",
  "477–483", ["fzi_082", "fzi_085"])

M("2 μC li nuqtaviy zaryad maydonida 1 nC li zaryad undan 10 sm masofadan 30 sm masofaga ko‘chirildi. Maydon kuchlari "
  "qancha ish bajardi? k = 9·10⁹ N·m²/C².",
  "9e9*2e-6*1e-9*(1/0.1-1/0.3)", ["9e9*2e-6*1e-9/0.1", "9e9*2e-6*1e-9*(1/0.1-1/0.3)*10", "9e9*2e-6*1e-9*(1/0.1**2-1/0.3**2)*0.2"], "J",
  "Maydon ishi potensial energiyalar farqiga teng: A = kQq(1/r₁ − 1/r₂). "
  "A = 9·10⁹·2·10⁻⁶·10⁻⁹·(10 − 3,33) ≈ 1,2·10⁻⁴ J. "
  "Kuchni o‘zgarmas deb olib, uni yo‘lga ko‘paytirish (kuch kvadrat bog‘lanishli) noto‘g‘ri. "
  "Bir xil ishorali zaryadlar itarishgani uchun ish musbat.",
  "471–476", ["fzi_082", "fzi_083"])

M("Tomoni 10 sm bo‘lgan kvadratning uchta uchida +1 nC, to‘rtinchisida −1 nC zaryad bor. Kvadrat markazidagi "
  "potensialni toping. k = 9·10⁹ N·m²/C².",
  "9e9*2e-9/(0.1/2**0.5)", ["9e9*4e-9/(0.1/2**0.5)", "0", "9e9*2e-9/(0.1*2**0.5)"], "V",
  "Potensial skalyar: barcha zaryadlar potensiallari ishorasi bilan qo‘shiladi. "
  "Markazgacha masofa a/√2 ≈ 7,07 sm, yig‘indi zaryad 3q − q = 2q. "
  "φ = k·2q/r ≈ 255 V. "
  "Masofani diagonal uzunligiga teng deb olish natijani ikki baravar kamaytiradi.",
  "471–476", ["fzi_083"])

M("Kuchlanganligi 200 V/m bo‘lgan bir jinsli maydonda bir-biridan 5 sm uzoqlikdagi A va B nuqtalarni tutashtiruvchi kesma "
  "kuch chiziqlari bilan 60° burchak hosil qiladi. Nuqtalar orasidagi potensiallar farqini toping.",
  "200*0.05*cos(radians(60))", ["200*0.05", "200*0.05*sin(radians(60))", "200/0.05"], "V",
  "Bir jinsli maydonda U = E·d, bu yerda d — kuch chizig‘i bo‘ylab masofa. "
  "d = 5·cos 60° = 2,5 sm, U = 200·0,025 = 5 V. "
  "Kesma uzunligining o‘zini olish (10 V) ekvipotensial sirtlarga parallel tashkil etuvchini ham hisobga oladi. "
  "Kuch chiziqlariga perpendikulyar ko‘chishda potensial o‘zgarmaydi.",
  "477–483", ["fzi_085", "fzi_084"])

M("Havo kondensatorining sig‘imi 10 pF. Plastinkalar orasiga qalinligi oraliqning yarmiga teng bo‘lgan, dielektrik "
  "singdiruvchanligi 4 bo‘lgan plastinka qo‘yildi. Kondensator sig‘imini toping.",
  "10/(0.5+0.5/4)", ["10*(1+4)/2", "10*4", "10*2"], "pF",
  "Kondensatorni ketma-ket ulangan ikki qatlam deb qarash mumkin: havo (d/2) va dielektrik (d/2, ε = 4). "
  "C = ε₀S/(d/2 + d/(2ε)) = C₀/(0,5 + 0,125) = 1,6C₀ = 16 pF. "
  "ε larning o‘rtacha qiymatini olish (25 pF) qatlamlar ketma-ket joylashganini unutishdir. "
  "Dielektrik oraliqni to‘liq to‘ldirganda sig‘im 40 pF bo‘lardi.",
  "489–494", ["fzi_086", "fzi_081"])

M("Sig‘imi 2 μF bo‘lgan kondensator 100 V gacha zaryadlanib, manbadan uzildi. So‘ng plastinkalar orasidagi masofa 2 "
  "marta orttirildi. Bunda qancha ish bajarildi?",
  "2e-6*100**2/2*1000", ["2e-6*100**2/4*1000", "2e-6*100**2*1000", "0"], "mJ",
  "Manbadan uzilgan kondensatorda zaryad saqlanadi, energiya W = q²/(2C). "
  "Masofa 2 marta ortsa, sig‘im 2 marta kamayadi, energiya 2 marta ortadi: 10 mJ dan 20 mJ ga. "
  "Tashqi kuchlar ishi energiya o‘zgarishiga teng: 10 mJ. "
  "20 mJ — oxirgi energiyaning o‘zi; plastinkalar tortishgani uchun ularni ajratishda ish bajarish kerak.",
  "502–507", ["fzi_088", "fzi_086"])

M("Sig‘imi 1 μF bo‘lgan havo kondensatori 100 V li manbaga ulangan. Manbadan uzmasdan, oraliq dielektrik singdiruvchanligi "
  "3 bo‘lgan modda bilan to‘liq to‘ldirildi. Manbadan kondensatorga qancha qo‘shimcha zaryad o‘tadi?",
  "1e-6*100*(3-1)*1e6", ["1e-6*100*3*1e6", "1e-6*100/3*1e6", "1e-6*100*(1-1/3)*1e6"], "μC",
  "Manbaga ulangan kondensatorda kuchlanish saqlanadi. "
  "Sig‘im 3 marta ortadi: zaryad 100 μC dan 300 μC ga ko‘payadi. "
  "Qo‘shimcha zaryad 200 μC. "
  "Zaryad saqlanadi deb o‘ylash (manbadan uzilgan holat) kuchlanish kamayadi degan noto‘g‘ri xulosaga olib keladi.",
  "489–494", ["fzi_086", "fzi_081"])

M("Sig‘imlari 2 μF va 3 μF bo‘lgan kondensatorlar ketma-ket ulanib, 100 V kuchlanishli manbaga ulandi. 2 μF li "
  "kondensatordagi kuchlanishni toping.",
  "100*3/5", ["100*2/5", "100/2", "100"], "V",
  "Ketma-ket ulanganda kondensatorlar zaryadi bir xil: q = C_um·U = 1,2·100 = 120 μC. "
  "2 μF dagi kuchlanish 120/2 = 60 V, 3 μF dagisi 40 V. "
  "Kichik sig‘imli kondensatorda kuchlanish katta bo‘ladi. "
  "Kuchlanishni sig‘imga proporsional taqsimlash (40 V) — qarshiliklar bilan adashtirish.",
  "495–501", ["fzi_087"])

M("Sig‘imi 2 μF bo‘lgan kondensator 100 V gacha, 3 μF li kondensator 200 V gacha zaryadlandi. Ular qarama-qarshi ishorali "
  "qoplamalari bilan parallel ulandi. Qaror topgan kuchlanishni toping.",
  "(3*200-2*100)/(2+3)", ["(3*200+2*100)/(2+3)", "(200+100)/2", "(200-100)/2"], "V",
  "Qarama-qarshi ishorali qoplamalar ulanganda zaryadlar qisman neytrallashadi: q = 600 − 200 = 400 μC. "
  "Bu zaryad umumiy 5 μF sig‘imga taqsimlanadi: U = 400/5 = 80 V. "
  "Bir xil ishorali ulash 160 V beradi. "
  "Kuchlanishlarning oddiy o‘rtachasi sig‘imlar farqini hisobga olmaydi.",
  "495–501", ["fzi_087", "fzi_077"])

M("Sig‘imi 4 μF bo‘lgan kondensator 100 V gacha zaryadlanib, xuddi shunday zaryadsiz kondensatorga parallel ulandi. "
  "Bunda qancha energiya issiqlikka aylanadi?",
  "4e-6*100**2/4*1000", ["0", "4e-6*100**2/8*1000", "4e-6*100**2/2*1000"], "mJ",
  "Zaryad saqlanadi: 400 μC ikki kondensatorga teng bo‘linib, kuchlanish 50 V bo‘ladi. "
  "Boshlang‘ich energiya 20 mJ, oxirgisi 2·(4·10⁻⁶·50²/2) = 10 mJ. "
  "10 mJ ulash simlaridagi issiqlikka va nurlanishga aylanadi. "
  "Energiya saqlanadi degan fikr (0) zaryad saqlanish qonuni bilan zid kelib qoladi.",
  "502–507", ["fzi_088", "fzi_087"])

M("Havoda elektr teshilish maydon kuchlanganligi 3·10⁶ V/m da boshlanadi. Shu maydonning energiya zichligini toping. "
  "ε₀ = 8,85·10⁻¹² F/m.",
  "8.85e-12*(3e6)**2/2", ["8.85e-12*(3e6)**2", "8.85e-12*3e6/2", "8.85e-12*(3e6)**2/6"], "J/m³",
  "Elektr maydon energiya zichligi w = ε₀E²/2. "
  "w = 8,85·10⁻¹²·9·10¹²/2 ≈ 39,8 J/m³. "
  "1/2 ni unutish 79,7 J/m³ beradi. "
  "Kuchlanganlikni kvadratga oshirmaslik qiymatni million marta kamaytiradi.",
  "502–507", ["fzi_088"])

M("Ox o‘qi bo‘ylab elektr potensialining koordinataga bog‘liqlik grafigi berilgan. x = 5 sm nuqtadagi maydon "
  "kuchlanganligi modulini toping.",
  "60/0.02", ["40/0.02", "0", "20/0.05"], "V/m",
  "Maydon kuchlanganligi potensial grafigining qiyaligiga teng: E = −Δφ/Δx. "
  "4–6 sm oralig‘ida potensial 40 V dan −20 V gacha, ya’ni 60 V ga 2 sm da kamayadi. "
  "E = 60/0,02 = 3000 V/m, maydon x o‘qi yo‘nalishida. "
  "Potensialning o‘zini masofaga bo‘lish (400 V/m) — φ bilan E ni adashtirish.",
  "477–483", ["fzi_085", "fzi_084"],
  rasm={"tur": "grafik", "x": "x, sm", "y": "φ, V", "x_min": 0, "x_max": 7, "y_min": -30, "y_max": 50,
        "qadam_x": 1, "qadam_y": 10, "chiziqlar": [{"nuqtalar": [[0, 0], [2, 40], [4, 40], [6, -20], [7, -20]], "nom": "φ"}]})

M("Gorizontal yassi kondensator plastinkalari orasida massasi 10⁻¹¹ kg bo‘lgan manfiy zaryadlangan chang zarrasi "
  "muvozanatda turibdi. Plastinkalar orasidagi masofa 1 sm, kuchlanish 500 V. Zarrada nechta ortiqcha elektron bor? g = 10 m/s².",
  "1e-11*10*0.01/500/1.6e-19", ["1e-11*10*0.01/500/1.6e-19/100", "1e-11*10*0.01/500/1.6e-19*100", "1e-11*10*0.01/500/1.6e-19/2"], "ta",
  "Muvozanat sharti: qE = mg, bu yerda E = U/d = 5·10⁴ V/m. "
  "q = mg/E = 10⁻¹⁰/5·10⁴ = 2·10⁻¹⁵ C. "
  "Elektronlar soni N = q/e = 12 500. "
  "Masofani santimetrda qoldirish natijani 100 marta o‘zgartiradi.",
  "477–483", ["fzi_079", "fzi_077"])

M("Bir-biridan 10⁻¹² m masofada tinch turgan ikki proton qo‘yib yuborildi. Ular bir-biridan juda uzoqlashganda har "
  "birining tezligi qancha bo‘ladi? k = 9·10⁹, e = 1,6·10⁻¹⁹ C, m_p = 1,67·10⁻²⁷ kg.",
  "(9e9*(1.6e-19)**2/1e-12/1.67e-27)**0.5", ["(2*9e9*(1.6e-19)**2/1e-12/1.67e-27)**0.5", "(9e9*(1.6e-19)**2/1e-12/(2*1.67e-27))**0.5", "9e9*(1.6e-19)**2/1e-12/1.67e-27"], "m/s",
  "Tizimning potensial energiyasi ke²/r ≈ 2,3·10⁻¹⁶ J ikkala protonning kinetik energiyasiga teng bo‘linadi. "
  "2·mv²/2 = ke²/r, bundan v = √(ke²/(rm)) ≈ 3,7·10⁵ m/s. "
  "Butun energiyani bitta protonga berish (5,3·10⁵ m/s) impuls saqlanishini buzadi. "
  "Protonlar teskari yo‘nalishda bir xil tezlik bilan uchadi.",
  "471–476", ["fzi_083", "fzi_078"])

M("Radiuslari 2 sm va 6 sm bo‘lgan ikki metall shar bir-biridan uzoqda joylashgan. Kichik sharda 8 nC zaryad bor, "
  "kattasi zaryadsiz. Sharlar ingichka sim bilan tutashtirildi. Katta sharda qancha zaryad bo‘ladi?",
  "8*6/(2+6)", ["8/2", "8*2/(2+6)", "8*36/(4+36)"], "nC",
  "Sim bilan tutashgan o‘tkazgichlar potensiallari tenglashadi: kq₁/R₁ = kq₂/R₂. "
  "Zaryadlar radiuslarga proporsional taqsimlanadi: q₂ = 8·6/8 = 6 nC, kichik sharda 2 nC qoladi. "
  "Teng bo‘linadi degan fikr (4 nC) faqat bir xil sharlar uchun to‘g‘ri. "
  "Sirt yuzasiga proporsional taqsimlash (7,2 nC) — tipik xato.",
  "465–470", ["fzi_080", "fzi_083"])

M("Yerni radiusi 6400 km bo‘lgan o‘tkazgich shar deb hisoblab, uning elektr sig‘imini toping. k = 9·10⁹ N·m²/C².",
  "6.4e6/9e9*1e6", ["6.4e6/9e9*1e3", "2*6.4e6/9e9*1e6", "6.4e3/9e9*1e6*100"], "μF",
  "Yakkalangan sharning sig‘imi C = 4πε₀R = R/k. "
  "C = 6,4·10⁶/9·10⁹ ≈ 7,1·10⁻⁴ F = 711 μF. "
  "Bunday ulkan jismning sig‘imi oddiy kondensatornikidan ham kichik — bu yakkalangan o‘tkazgich sig‘imining tabiati. "
  "Radiusni kilometrda qoldirish qo‘pol xatoga olib keladi.",
  "489–494", ["fzi_086"])

M("Ketma-ket ulangan ikki kondensatordan birining sig‘imi 1 μF, ikkinchisiniki 2 μF; har biri 100 V gacha kuchlanishga "
  "chidaydi. Bu batareyaga eng ko‘pi bilan qanday kuchlanish berish mumkin?",
  "100+100*1/2", ["100+100", "100", "100+100*2"], "V",
  "Ketma-ket ulanishda zaryadlar teng, kuchlanish sig‘imga teskari: U₁ = 2U₂. "
  "Kichik sig‘imli kondensator birinchi bo‘lib chegaraga yetadi: U₁ = 100 V da U₂ = 50 V. "
  "Batareyaga ko‘pi bilan 150 V berish mumkin. "
  "200 V da 1 μF li kondensator 133 V ostida qolib, teshiladi.",
  "495–501", ["fzi_087"])

M("Ikki nuqtaviy zaryad kerosinda (ε = 2) bir-biridan 3 sm masofada joylashgan. Havoda ular qanday masofada bo‘lsa, "
  "o‘zaro ta’sir kuchi o‘sha qiymatda bo‘ladi?",
  "3*2**0.5", ["3*2", "3/2", "3/2**0.5"], "sm",
  "Dielektrikda Kulon kuchi ε marta kamayadi: F = kq₁q₂/(εr²). "
  "Havoda bir xil kuch uchun r₀² = εr², ya’ni r₀ = r√ε ≈ 4,24 sm. "
  "Masofani ε ga ko‘paytirish (6 sm) kuchning masofa kvadratiga bog‘liqligini unutishdir. "
  "Havoda zaryadlar uzoqroq bo‘lishi kerak, chunki u kuchni susaytirmaydi.",
  "484–488", ["fzi_081", "fzi_078"])

M("Bir-biridan 30 sm masofada +4q va −q zaryadlar joylashgan. Ularni tutashtiruvchi to‘g‘ri chiziqda maydon "
  "kuchlanganligi nolga teng bo‘lgan nuqta −q zaryaddan qanday masofada?",
  "30", ["10", "15", "60"], "sm",
  "Turli ishorali zaryadlar orasida maydonlar bir tomonga yo‘naladi, shuning uchun nol nuqta tashqarida, kichik zaryad tomonda yotadi. "
  "k·4q/(x + 30)² = kq/x² dan (x + 30)/x = 2, x = 30 sm. "
  "10 sm — bir xil ishorali zaryadlar uchun javob (zaryadlar orasida). "
  "60 sm — shu nuqtaning +4q zaryaddan masofasi.",
  "458–464", ["fzi_079"])

M("Havo kondensatori plastinkalarining yuzi 200 sm², ular orasidagi maydon kuchlanganligi 5·10⁵ V/m. Kondensator "
  "zaryadini toping. ε₀ = 8,85·10⁻¹² F/m.",
  "8.85e-12*5e5*0.02*1e9", ["2*8.85e-12*5e5*0.02*1e9", "8.85e-12*5e5*0.02*1e9/2", "8.85e-12*5e5*200*1e9/1e5"], "nC",
  "Kondensator ichidagi maydon E = σ/ε₀, bundan σ = ε₀E. "
  "q = σS = 8,85·10⁻¹²·5·10⁵·0,02 ≈ 8,85·10⁻⁸ C = 88,5 nC. "
  "Bitta plastinka maydoni σ/(2ε₀) formulasini qo‘llash zaryadni ikki baravar oshiradi. "
  "Natija oraliq kengligiga bog‘liq emas.",
  "489–494", ["fzi_086", "fzi_080"])

M("100 eV energiyali elektron kuchlanganligi 1000 V/m bo‘lgan bir jinsli maydonga kuch chiziqlari yo‘nalishida uchib "
  "kirdi. Elektron to‘xtaguncha qancha masofa o‘tadi?",
  "100/1000*100", ["100/1000*1000", "100/1000*100*2", "100/1000*100/2"], "sm",
  "Elektron manfiy, shuning uchun kuch chiziqlari bo‘ylab harakatda unga maydon kuchi teskari ta’sir qiladi va uni sekinlashtiradi. "
  "To‘xtash sharti: eEd = 100 eV, ya’ni Ed = 100 V. "
  "d = 100/1000 = 0,1 m = 10 sm. "
  "Elektron massasini bilish shart emas — energiya eV da berilgani hisobni qisqartiradi.",
  "477–483", ["fzi_082", "fzi_085"])

M("5 nC li zaryad potensiali 200 V bo‘lgan A nuqtadan potensiali −100 V bo‘lgan B nuqtaga ixtiyoriy yo‘l bo‘ylab "
  "ko‘chirildi. Maydon kuchlari qancha ish bajardi?",
  "5e-9*(200+100)*1e6", ["5e-9*(200-100)*1e6", "-5e-9*(200+100)*1e6", "0"], "μJ",
  "Elektrostatik maydon ishi yo‘lga bog‘liq emas: A = q(φ_A − φ_B). "
  "A = 5·10⁻⁹·(200 − (−100)) = 1,5·10⁻⁶ J = 1,5 μJ. "
  "Potensiallar ishorasini unutish 0,5 μJ beradi. "
  "Musbat zaryad yuqori potensialdan pastga o‘tganda maydon musbat ish bajaradi.",
  "471–476", ["fzi_082", "fzi_084"])

M("Sig‘imi 3 μF bo‘lgan uchta bir xil kondensatordan ikkitasi parallel ulanib, uchinchisi ularga ketma-ket ulangan. "
  "Batareyaning umumiy sig‘imini toping.",
  "6*3/(6+3)", ["3*3", "3/3", "(3+3+3)/2"], "μF",
  "Parallel ulangan ikkitasining sig‘imi 3 + 3 = 6 μF. "
  "Ketma-ket ulanganda 1/C = 1/6 + 1/3, C = 2 μF. "
  "9 μF — hammasi parallel ulangandagi sig‘im. "
  "Ketma-ket ulash umumiy sig‘imni eng kichik sig‘imdan ham kamaytiradi.",
  "495–501", ["fzi_087"])

yoz(9)
