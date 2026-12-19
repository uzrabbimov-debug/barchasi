# -*- coding: utf-8 -*-
"""1-bo‘lim. KINEMATIKA — 30 ta MS+ masala."""
from umumiy import M, yoz, f

M("Avtomobil yo‘lning birinchi uchdan bir qismini 30 km/soat tezlik bilan o‘tdi. Qolgan qismdagi harakat vaqtining "
  "yarmida 60 km/soat, ikkinchi yarmida 90 km/soat tezlik bilan yurdi. Butun yo‘ldagi o‘rtacha tezlikni toping.",
  "1/((1/3)/30+(2/3)/((60+90)/2))", ["(30+60+90)/3", "(30+(60+90)/2)/2", "1/((1/2)/30+(1/2)/75)"], "km/soat",
  "Qolgan qismda vaqt teng bo‘lingani uchun u yerdagi o‘rtacha tezlik (60 + 90)/2 = 75 km/soat. "
  "Butun yo‘l vaqti t = s/(3·30) + 2s/(3·75) = s/50, demak o‘rtacha tezlik 50 km/soat. "
  "Tezliklarning oddiy o‘rtachasi (60 yoki 52,5 km/soat) yo‘l qismlarining turli vaqtda o‘tilganini hisobga olmaydi. "
  "42,9 km/soat esa yo‘lni teng ikkiga bo‘lingan deb olishdan kelib chiqadi.",
  "18–24", "fzi_005")

M("Daryo oqimining tezligi 5 m/s, qayiqning suvga nisbatan tezligi 3 m/s, daryo kengligi 120 m. Qayiq qarshi qirg‘oqqa "
  "o‘tishda oqim bo‘ylab imkon qadar kam suriladigan yo‘nalishni tanladi. Qayiq qancha masofaga suriladi?",
  "120*(5**2-3**2)**0.5/3", ["120*5/3", "120*3/5", "120*(5**2-3**2)**0.5/5"], "m",
  "Oqim tezligi qayiq tezligidan katta bo‘lgani uchun qayiq to‘g‘ri qarshi nuqtaga yetolmaydi. "
  "Surilish eng kam bo‘lishi uchun natijaviy tezlik qayiqning nisbiy tezligiga perpendikulyar bo‘lishi, ya’ni sin θ = u/v = 0,6 bo‘lishi kerak. "
  "Unda surilish d·√(v² − u²)/u = 120·4/3 = 160 m. "
  "Qayiqni qirg‘oqqa tik yo‘naltirish 200 m surilish beradi — bu eng kichik qiymat emas.",
  "12–17", "fzi_004")

M("Yomg‘ir tomchilari shamolsiz havoda 8 m/s tezlik bilan tik tushmoqda. Avtomobilning orqa oynasi gorizontga 30° "
  "burchak ostida qiya. Avtomobil kamida qanday tezlik bilan yursa, tomchilar orqa oynaga tushmaydi?",
  "8/tan(radians(30))*3.6", ["8*tan(radians(30))*3.6", "8/sin(radians(30))*3.6", "8*3.6"], "km/soat",
  "Avtomobilga nisbatan tomchi tezligi gorizontal tashkil etuvchisi v (orqaga) va tik tashkil etuvchisi 8 m/s bo‘lgan vektor. "
  "Tomchi oynaga tegmasligi uchun bu vektor oyna tekisligidan qiyaroq bo‘lmasligi kerak: v ≥ 8·ctg 30° ≈ 13,9 m/s. "
  "Bu 13,9·3,6 ≈ 49,9 km/soat ga teng. "
  "tg bilan ctg ni almashtirish 16,6 km/soat beradi, bunda tomchilar oynaga tushadi.",
  "12–17", "fzi_004", r=3)

M("Yo‘lovchi to‘xtab turgan eskalatorda yuqoriga 90 s da chiqadi, harakatlanayotgan eskalatorda qimirlamay turib esa 60 s da "
  "ko‘tariladi. Eskalator pastga harakatlansa, yo‘lovchi unga nisbatan odatdagidan ikki marta tez yugurib yuqoriga necha sekundda chiqadi?",
  "1/(2/90-1/60)", ["1/(1/90+1/60)", "1/(2/90+1/60)", "90/2"], "s",
  "Eskalator uzunligini L desak, yo‘lovchi tezligi L/90, eskalatorniki L/60. "
  "Ikki marta tez yugurganda uning yerga nisbatan tezligi 2L/90 − L/60 = L/180 bo‘ladi. "
  "Demak chiqish vaqti 180 s. "
  "Tezliklarni qo‘shib yuborish (25,7 s yoki 36 s) eskalator yo‘nalishini e’tiborsiz qoldirish xatosidir.",
  "12–17", "fzi_004")

M("Tekis tezlanuvchan harakatlanayotgan jism ketma-ket keladigan ikkita 12 m lik bo‘lakdan birinchisini 2 s da, "
  "ikkinchisini 1 s da o‘tdi. Jismning tezlanishini toping.",
  "2*12*(2-1)/(2*1*(2+1))", ["(12/1-12/2)/(2+1)", "(12/1-12/2)/2", "(12/1-12/2)/1"], "m/s²",
  "Bo‘laklardagi o‘rtacha tezliklar 6 m/s va 12 m/s; ular har bo‘lak vaqtining o‘rtasidagi oniy tezliklarga teng. "
  "Bu ikki payt orasidagi vaqt (2 + 1)/2 = 1,5 s. "
  "Demak a = (12 − 6)/1,5 = 4 m/s². "
  "Tezliklar farqini umumiy vaqt 3 s ga bo‘lish (2 m/s²) eng ko‘p uchraydigan xato.",
  "25–30", "fzi_006")

M("Jism tezligining vaqtga bog‘liqlik grafigi berilgan. 0–8 s oralig‘ida jismning yo‘l bo‘yicha o‘rtacha tezligini toping.",
  "(0.5*2*4+0.5*4*8+2*8)/8", ["(-0.5*2*4+0.5*4*8+2*8)/8", "(8-4)/2", "(0.5*4*8+2*8)/8"], "m/s",
  "Grafik ostidagi yuzalar: 0–2 s da 4 m (teskari yo‘nalishda), 2–6 s da 16 m, 6–8 s da 16 m. "
  "Yo‘l — yuzalar modullarining yig‘indisi: 36 m, ko‘chish esa 28 m. "
  "Yo‘l bo‘yicha o‘rtacha tezlik 36/8 = 4,5 m/s. "
  "3,5 m/s — ko‘chish bo‘yicha o‘rtacha tezlik, u manfiy qismni ayirib yuboradi.",
  "31–36", ["fzi_009", "fzi_005"],
  rasm={"tur": "grafik", "x": "t, s", "y": "v, m/s", "x_min": 0, "x_max": 8, "y_min": -4, "y_max": 10,
        "qadam_x": 1, "qadam_y": 2, "chiziqlar": [{"nuqtalar": [[0, -4], [2, 0], [6, 8], [8, 8]], "nom": "v"}]})

M("Quduqqa tashlangan toshning suvga urilgan ovozi tashlangandan 3,15 s keyin eshitildi. Tovush tezligi 300 m/s, "
  "g = 10 m/s². Quduq chuqurligini toping (havo qarshiligini hisobga olmang).",
  "10*((-300+(300**2+2*10*300*3.15)**0.5)/10)**2/2", ["10*3.15**2/2", "10*3.15**2", "300*3.15/2"], "m",
  "Umumiy vaqt toshning tushish vaqti t₁ va tovushning ko‘tarilish vaqti h/c yig‘indisi: gt₁²/2 = c(T − t₁). "
  "Kvadrat tenglamadan t₁ = 3 s, demak h = 10·9/2 = 45 m, tovush esa 0,15 s da chiqadi. "
  "Tovush vaqtini hisobga olmaslik 49,6 m beradi. "
  "Formuladagi 1/2 ni unutish natijani ikki baravar oshiradi.",
  "37–41", ["fzi_008", "fzi_006"])

M("Baland jarlik ustidagi bitta nuqtadan bir vaqtda ikkita tosh 10 m/s tezlik bilan otildi: biri tik yuqoriga, ikkinchisi "
  "gorizontal. 2 s dan keyin toshlar orasidagi masofani toping (havo qarshiligi yo‘q).",
  "(10**2+10**2)**0.5*2", ["10*2", "2*10*2", "10*2*3**0.5"], "m",
  "Ikkala tosh bir xil g tezlanish bilan harakatlangani uchun ularning bir-biriga nisbatan tezlanishi nolga teng. "
  "Nisbiy tezlik o‘zgarmaydi: |v₁ − v₂| = √(10² + 10²) ≈ 14,1 m/s. "
  "Demak masofa 14,1·2 ≈ 28,3 m. "
  "Og‘irlik kuchini alohida hisoblash ham shu natijani beradi, lekin nisbiy harakat usuli ancha qisqa.",
  "12–17", ["fzi_004", "fzi_010"])

M("Gorizontga burchak ostida otilgan jismning uchish uzoqligi uning ko‘tarilish balandligidan 2 marta katta. "
  "Jism gorizontga qanday burchak ostida otilgan?",
  "degrees(atan(2))", ["45", "degrees(atan(0.5))", "degrees(atan(4))"], "°",
  "Ko‘tarilish balandligi H = v₀²sin²α/(2g), uchish uzoqligi L = v₀²sin 2α/g, ulardan H/L = tg α/4. "
  "L = 2H bo‘lsa, tg α = 2 va α ≈ 63,4°. "
  "45° — eng katta uzoqlik burchagi, u bu shartga aloqasi yo‘q. "
  "76° esa L = H holati uchun to‘g‘ri bo‘ladi.",
  "57–62", "fzi_010", yoz=lambda x: f(x, 3) + "°")

M("Jism gorizontga 60° burchak ostida 20 m/s tezlik bilan otildi. Otilgandan qancha vaqt o‘tgach jism tezligi boshlang‘ich "
  "tezlikka perpendikulyar bo‘ladi? g = 10 m/s².",
  "20/(10*sin(radians(60)))", ["20*sin(radians(60))/10", "20*cos(radians(60))/10", "2*20*sin(radians(60))/10"], "s",
  "Perpendikulyarlik sharti v⃗·v⃗₀ = 0: v₀² − g t v₀ sin α = 0, bundan t = v₀/(g sin α) ≈ 2,31 s. "
  "Uchish vaqti 2v₀ sin α/g ≈ 3,46 s, demak bu payt jism hali havoda bo‘ladi. "
  "1,73 s — eng yuqori nuqtaga chiqish vaqti, unda tezlik faqat gorizontal bo‘ladi, perpendikulyar emas.",
  "57–62", ["fzi_010", "fzi_011"])

M("Radiusi 0,5 m bo‘lgan g‘ildirak yo‘lda sirpanmasdan 10 m/s tezlik bilan tekis dumalamoqda. G‘ildirak gardishining eng "
  "yuqori nuqtasi traektoriyasining shu nuqtadagi egrilik radiusini toping.",
  "(2*10)**2/(10**2/0.5)", ["0.5", "2*0.5", "0.5/2"], "m",
  "Eng yuqori nuqtaning yerga nisbatan tezligi 2v = 20 m/s. "
  "Tekis dumalashda o‘q tezlanmaydi, shuning uchun nuqtaning tezlanishi faqat o‘qqa nisbatan aylanishdan: a = v²/R = 200 m/s², pastga yo‘nalgan. "
  "Bu tezlanish tezlikka perpendikulyar, demak egrilik radiusi ρ = (2v)²/a = 4R = 2 m. "
  "Javobni g‘ildirak radiusiga teng deb olish traektoriya (sikloida) bilan aylanani adashtirishdir.",
  "42–47", ["fzi_011", "fzi_004"])

M("Velosipedchi pedalni sekundiga 1 marta aylantiradi. Oldingi yulduzchada 48 ta, orqadagisida 16 ta tish bor, orqa "
  "g‘ildirak diametri 70 sm. Velosiped tezligini toping.",
  "1*48/16*pi*0.7*3.6", ["1*16/48*pi*0.7*3.6", "1*48/16*2*pi*0.7*3.6", "1*48/16*pi*0.7"], "km/soat",
  "Zanjir ikkala yulduzchada bir xil chiziqli tezlikka ega, shuning uchun orqa yulduzcha 48/16 = 3 marta tez aylanadi. "
  "Orqa g‘ildirak ham sekundiga 3 marta aylanadi va 3·π·0,7 ≈ 6,6 m yo‘l bosadi. "
  "Bu 6,6·3,6 ≈ 23,8 km/soat. "
  "Tishlar nisbatini teskari olish yoki diametrni radius deb olish boshqa variantlarni beradi.",
  "48–51", "fzi_012")

M("Avtomobil radiusi 50 m bo‘lgan aylana yo‘lda tinch holatdan 2 m/s² urinma tezlanish bilan tekis tezlanib harakatlana "
  "boshladi. Aylananing chorak qismini o‘tgan paytdagi to‘liq tezlanish modulini toping.",
  "2*(1+pi**2)**0.5", ["2*pi", "2", "2*pi+2"], "m/s²",
  "Chorak aylana yo‘li s = πR/2, unda v² = 2a s = πaR. "
  "Normal tezlanish aₙ = v²/R = πa ≈ 6,28 m/s² — u radiusga bog‘liq emas. "
  "To‘liq tezlanish a = √(aₙ² + aₜ²) = 2√(1 + π²) ≈ 6,59 m/s². "
  "Tashkil etuvchilarni arifmetik qo‘shish (8,28 m/s²) vektorlarning perpendikulyarligini e’tiborsiz qoldiradi.",
  "42–47", ["fzi_013", "fzi_011"])

M("Yerdan tik yuqoriga 30 m/s tezlik bilan A jism otildi. Shu paytda xuddi shu vertikalda, 60 m balandlikdan B jism "
  "10 m/s tezlik bilan pastga otildi. Jismlar qanday balandlikda uchrashadi? g = 10 m/s².",
  "30*(60/40)-5*(60/40)**2", ["30*2-5*2**2", "30*(60/40)", "60-30*(60/40)+5*(60/40)**2"], "m",
  "Ikkala jism bir xil g bilan tezlanadi, shuning uchun ular bir-biriga 30 + 10 = 40 m/s nisbiy tezlik bilan yaqinlashadi. "
  "Uchrashish vaqti t = 60/40 = 1,5 s. "
  "Bu paytda A jism balandligi 30·1,5 − 5·1,5² = 33,75 m. "
  "26,25 m — B jismning bosib o‘tgan yo‘li, balandlik emas.",
  "37–41", "fzi_008")

M("Tinch turgan jism tezlanishining vaqtga bog‘liqlik grafigi berilgan. Jismning 0–8 s davomida bosib o‘tgan yo‘lini toping.",
  "2*4**2/2+8**2/(2*4)*2", ["2*4**2/2", "2*4**2/2+8**2/(2*4)", "8"], "m",
  "0–4 s da jism tezlanib 8 m/s tezlikka erishadi va 16 m yo‘l bosadi. "
  "Keyin −4 m/s² tezlanish bilan 2 s da to‘xtab yana 8 m o‘tadi, so‘ng 2 s davomida orqaga qaytib yana 8 m yuradi. "
  "Yo‘l 16 + 8 + 8 = 32 m, ko‘chish esa 16 m. "
  "24 m — boshlang‘ich nuqtadan eng uzoq masofa, u yo‘l emas.",
  "31–36", ["fzi_009", "fzi_007"],
  rasm={"tur": "grafik", "x": "t, s", "y": "a, m/s²", "x_min": 0, "x_max": 8, "y_min": -5, "y_max": 3,
        "qadam_x": 1, "qadam_y": 1, "chiziqlar": [{"nuqtalar": [[0, 2], [4, 2], [4, -4], [8, -4]], "nom": "a"}]})

M("O‘zaro perpendikulyar ikki yo‘l chorrahaga qarab ikki avtomobil harakatlanmoqda: birinchisi chorrahadan 300 m "
  "uzoqlikda 12 m/s, ikkinchisi 200 m uzoqlikda 16 m/s tezlik bilan. Ular orasidagi eng kichik masofani toping.",
  "((300-12*17)**2+(200-16*17)**2)**0.5", ["300-12*12.5", "200", "300-12*17"], "m",
  "Ikkinchi avtomobilga bog‘langan sistemada birinchisi √(12² + 16²) = 20 m/s tezlik bilan to‘g‘ri chiziq bo‘ylab harakatlanadi. "
  "Masofa kvadrati d² = (300 − 12t)² + (200 − 16t)² ning minimumi t = 17 s da bo‘ladi. "
  "Bu paytda d = √(96² + 72²) = 120 m. "
  "150 m va 200 m — avtomobillardan biri chorrahaga yetgan paytdagi masofalar, eng kichigi emas.",
  "12–17", ["fzi_004", "fzi_008"])

M("Moddiy nuqta radiusi 2 m bo‘lgan aylana bo‘ylab 3,14 m/s o‘zgarmas tezlik bilan harakatlanmoqda. Davrning uchdan "
  "bir qismida o‘rtacha tezlik vektorining modulini toping.",
  "2*2*sin(radians(60))/((2*pi*2/3)/3.14)", ["3.14", "2/((2*pi*2/3)/3.14)", "2*2/((2*pi*2/3)/3.14)"], "m/s",
  "Davrning uchdan birida nuqta 120° li yoy chizadi, unga t = 2πR/(3v) ≈ 1,33 s ketadi. "
  "Ko‘chish — vatar uzunligi: 2R sin 60° ≈ 3,46 m. "
  "O‘rtacha tezlik vektori moduli 3,46/1,33 ≈ 2,6 m/s. "
  "3,14 m/s — yo‘l bo‘yicha o‘rtacha tezlik, u vektor kattalik emas.",
  "42–47", ["fzi_010", "fzi_005"])

M("Qiyalik burchagi 30° bo‘lgan tepalik cho‘qqisidan to‘p gorizontal yo‘nalishda 10 m/s tezlik bilan otildi. "
  "To‘p qiyalik bo‘ylab qancha masofada tushadi? g = 10 m/s².",
  "2*10**2*tan(radians(30))/(10*cos(radians(30)))", ["2*10**2*tan(radians(30))/10", "10**2*tan(radians(30))/(10*cos(radians(30)))", "4*10**2*tan(radians(30))/(10*cos(radians(30)))"], "m",
  "To‘p qiyalikka tushganda y/x = tg α: (gt²/2)/(v₀t) = tg α, bundan t = 2v₀ tg α/g ≈ 1,15 s. "
  "Gorizontal masofa x = v₀t ≈ 11,5 m. "
  "Qiyalik bo‘ylab masofa L = x/cos α ≈ 13,3 m. "
  "11,5 m — faqat gorizontal ko‘chish, qiyalik bo‘ylab masofa emas.",
  "52–56", ["fzi_010"])

M("Jism Ox o‘qi bo‘ylab tekis o‘zgaruvchan harakatlanmoqda; uning koordinatalari jadvalda keltirilgan. 0–3 s oralig‘ida "
  "jismning yo‘l bo‘yicha o‘rtacha tezligini toping.",
  "((6-4)+(12-4))/3", ["(12-6)/3", "12/3", "(4+8)/2"], "m/s",
  "Jadvaldan x = 6 − 4t + 2t²: boshlang‘ich tezlik −4 m/s, tezlanish 4 m/s². "
  "Jism t = 1 s da x = 4 m da to‘xtab, orqaga qaytadi. "
  "Yo‘l (6 − 4) + (12 − 4) = 10 m, o‘rtacha tezlik 10/3 ≈ 3,33 m/s. "
  "2 m/s — ko‘chish bo‘yicha o‘rtacha tezlik, u harakat yo‘nalishi o‘zgarganini hisobga olmaydi.",
  "31–36", ["fzi_007", "fzi_005"],
  rasm={"tur": "jadval", "ustunlar": ["t, s", "0", "1", "2", "3", "4"], "qatorlar": [["x, m", 6, 4, 6, 12, 22]]})

M("Tom chetidan suv tomchilari teng vaqt oralig‘ida uziladi. Beshinchi tomchi uzilgan paytda birinchisi yerga yetdi. "
  "Tom balandligi 16 m. Shu paytda uchinchi va to‘rtinchi tomchilar orasidagi masofani toping.",
  "16*3/16", ["16/4", "16*5/16", "16*1/16"], "m",
  "Birinchi tomchi 4τ vaqt tushadi, uchinchisi 2τ, to‘rtinchisi τ. "
  "Erkin tushishda ketma-ket teng vaqtlarda o‘tiladigan yo‘llar 1 : 3 : 5 : 7 nisbatda, jami 16 ulush. "
  "To‘rtinchi va uchinchi tomchilar orasi 3 ulushga, ya’ni 16·3/16 = 3 m ga teng. "
  "4 m javobi tomchilar teng masofada joylashgan degan noto‘g‘ri tasavvurdan kelib chiqadi.",
  "37–41", ["fzi_007", "fzi_008"])

M("Bitta o‘qqa bir-biridan 0,5 m masofada mahkamlangan ikki yupqa disk sekundiga 10 marta aylanmoqda. O‘q o‘qqa parallel "
  "uchib, ikkala diskni teshib o‘tdi; teshiklar bir-biriga nisbatan 18° ga surilgan. O‘qning tezligini toping "
  "(disklar bir martadan kam aylangan).",
  "0.5/((18/360)/10)", ["0.5/((18/360)/10)/2", "0.5/((18/360)/10)*2", "0.5/(18/10)*3600"], "m/s",
  "O‘q disklar orasini uchib o‘tguncha disk 18°, ya’ni aylanishning 1/20 qismiga buriladi. "
  "Bu vaqt t = (1/20)·(1/10) = 0,005 s. "
  "O‘q tezligi 0,5/0,005 = 100 m/s. "
  "Aylanish chastotasi bilan burchak tezligini (ω = 2πn) aralashtirish boshqa javoblarga olib keladi.",
  "42–47", ["fzi_010", "fzi_008"])

M("Ikki shkiv tasma bilan ulangan: radiuslari 10 sm va 30 sm. Kichik shkiv gardishidagi nuqtaning markazga intilma "
  "tezlanishi 9 m/s². Katta shkivning o‘qdan 15 sm uzoqlikdagi nuqtasining markazga intilma tezlanishini toping.",
  "(9*0.1/0.3**2)*0.15", ["9*0.1/0.3", "9*0.1/0.15", "9/2"], "m/s²",
  "Tasma sirpanmasa, ikkala shkiv gardishida chiziqli tezlik bir xil: v² = a₁r₁ = 0,9 m²/s². "
  "Katta shkivning burchak tezligi kvadrati ω₂² = v²/r₂² = 10 s⁻². "
  "O‘qdan 15 sm uzoqlikdagi nuqta uchun a = ω₂²r = 1,5 m/s². "
  "3 m/s² — katta shkiv gardishining tezlanishi; 15 sm dagi nuqtaning chiziqli tezligi gardishnikidan kichik.",
  "48–51", ["fzi_012", "fzi_011"])

M("Samolyot A shahardan 600 km shimoldagi B shaharga uchib, qaytib keldi. Uning havoga nisbatan tezligi 200 km/soat. "
  "Butun parvoz davomida janubdan shimolga 40 km/soat tezlikli shamol esdi. Borib-kelish uchun ketgan vaqtni toping.",
  "600/240+600/160", ["1200/200", "600/240*2", "600/160*2"], "soat",
  "Borishda yerga nisbatan tezlik 240 km/soat, qaytishda 160 km/soat. "
  "Vaqt 600/240 + 600/160 = 2,5 + 3,75 = 6,25 soat. "
  "«Shamol bir tomonda yordam berib, bir tomonda xalaqit beradi — ta’siri yo‘qoladi» degan fikr noto‘g‘ri: qarshi shamolda ko‘proq vaqt o‘tadi. "
  "5 soat esa shamol ikkala yo‘nalishda ham yordam beradi deb hisoblashdan chiqadi.",
  "12–17", ["fzi_004", "fzi_005"])

M("Balandligi 25 m bo‘lgan minoradan tosh gorizontga 30° burchak ostida yuqoriga 20 m/s tezlik bilan otildi. "
  "Tosh minora asosidan qancha gorizontal masofada yerga tushadi? g = 10 m/s².",
  "20*cos(radians(30))*(1+6**0.5)", ["20**2*sin(radians(60))/10", "20*cos(radians(30))*5**0.5", "20*cos(radians(30))*(2+5**0.5)"], "m",
  "Tik yo‘nalishda: −25 = 10t − 5t², bundan t² − 2t − 5 = 0 va t = 1 + √6 ≈ 3,45 s. "
  "Gorizontal tezlik 20 cos 30° ≈ 17,3 m/s o‘zgarmaydi. "
  "Masofa 17,3·3,45 ≈ 59,7 m. "
  "34,6 m — tekis yerdagi uchish uzoqligi, minora balandligini hisobga olmaydi.",
  "57–62", ["fzi_010"])

M("Balandligi 4 m bo‘lgan ustundagi chiroq ostidan bo‘yi 1,6 m bo‘lgan odam 1,2 m/s tezlik bilan uzoqlashmoqda. "
  "Odam soyasi uchining yerga nisbatan tezligini toping.",
  "1.2*4/(4-1.6)", ["1.2*1.6/(4-1.6)", "1.2", "1.2*4/1.6"], "m/s",
  "O‘xshash uchburchaklardan soya uchining koordinatasi X = xH/(H − h), bu yerda x — odam koordinatasi. "
  "Demak soya uchi tezligi vH/(H − h) = 1,2·4/2,4 = 2 m/s. "
  "0,8 m/s — soya uzunligining o‘zgarish tezligi, soya uchining tezligi emas. "
  "Javob vaqtga bog‘liq emas: soya uchi ham tekis harakatlanadi.",
  "12–17", ["fzi_004", "fzi_002"])

M("Haydovchi 36 km/soat tezlikda to‘siqni ko‘rib tormoz bersa, avtomobil 10 m yo‘l bosib to‘xtaydi (reaksiya vaqtini hisobga "
  "olmaganda). Haydovchi reaksiya vaqti 0,5 s bo‘lsa, 72 km/soat tezlikda to‘siqni ko‘rgan paytdan to‘xtaguncha qancha yo‘l "
  "bosiladi? Tormozlanish tezlanishi bir xil.",
  "20*0.5+10*(20/10)**2", ["10*(20/10)**2", "10*2", "20*0.5+10*2"], "m",
  "Tormoz yo‘li tezlik kvadratiga proporsional: tezlik 2 marta oshsa, yo‘l 4 marta oshib 40 m bo‘ladi. "
  "Reaksiya davomida avtomobil tekis harakatlanib 20·0,5 = 10 m o‘tadi. "
  "Jami 50 m. "
  "Tormoz yo‘lini tezlikka chiziqli bog‘liq deb olish (30 m) — tipik xato.",
  "25–30", ["fzi_007", "fzi_006"])

M("Tekis sekinlanuvchan harakatlanib to‘xtagan jism birinchi sekundda 9 m, to‘xtashdan oldingi oxirgi sekundda 1 m "
  "yo‘l bosdi. Jism to‘xtaguncha jami qancha yo‘l bosgan?",
  "10**2/(2*2)", ["9+1", "10**2/2", "10*2"], "m",
  "Teskari vaqtda to‘xtash oldidagi harakat tinch holatdan tezlanishga o‘xshaydi: oxirgi sekundda a/2 = 1 m, demak a = 2 m/s². "
  "Birinchi sekundda v₀ − a/2 = 9, bundan v₀ = 10 m/s. "
  "To‘liq yo‘l v₀²/(2a) = 25 m. "
  "50 m javobi formulada 2 ni unutishdan kelib chiqadi.",
  "25–30", ["fzi_007", "fzi_006"])

M("Bitta nuqtadan tik yuqoriga 30 m/s tezlik bilan ikkita sharcha 2 s oraliq bilan ketma-ket otildi. Sharchalar qanday "
  "balandlikda uchrashadi? g = 10 m/s².",
  "30*4-5*4**2", ["30**2/20", "30*2-5*2**2-10", "30*5-5*5**2"], "m",
  "Sharchalar bir xil harakat qilgani uchun simmetriyadan ular birinchisi otilgandan t = τ/2 + v₀/g = 1 + 3 = 4 s keyin uchrashadi. "
  "Bu paytda balandlik 30·4 − 5·16 = 40 m. "
  "45 m — eng katta ko‘tarilish balandligi, sharchalar u yerda uchrasha olmaydi. "
  "Ikkinchi sharcha bu paytda 2 s davomida harakatda bo‘lib, xuddi shu 40 m balandlikda bo‘ladi.",
  "37–41", "fzi_008")

M("Radiusi 20 sm bo‘lgan g‘ildirak tinch holatdan tekis tezlanuvchan aylana boshladi va 4 s da burchak tezligi 20 rad/s "
  "ga yetdi. Harakat boshlangandan 0,5 s o‘tgach g‘ildirak gardishidagi nuqtaning to‘liq tezlanishini toping.",
  "((5*0.2)**2+(2.5**2*0.2)**2)**0.5", ["2.5**2*0.2", "5*0.2", "5*0.2+2.5**2*0.2"], "m/s²",
  "Burchak tezlanish ε = 20/4 = 5 rad/s², 0,5 s da ω = 2,5 rad/s. "
  "Urinma tezlanish aₜ = εR = 1 m/s², normal tezlanish aₙ = ω²R = 1,25 m/s². "
  "To‘liq tezlanish √(1² + 1,25²) ≈ 1,6 m/s². "
  "Tashkil etuvchilarni arifmetik qo‘shish (2,25 m/s²) yoki faqat bittasini olish — tipik xato.",
  "42–47", ["fzi_013", "fzi_011"])

M("Bir nuqtadan bir yo‘nalishda harakatlanayotgan ikki jism tezliklarining grafiklari berilgan: 1-jism 0 paytdan, 2-jism "
  "2 s dan keyin harakatni boshlagan. 2-jism 1-jismga qachon yetib oladi (harakat boshidan)?",
  "5+21**0.5", ["5", "6", "8"], "s",
  "1-jism: x₁ = 6t; 2-jism t = 2 s dan 2 m/s² tezlanish bilan harakatlanadi: x₂ = (t − 2)². "
  "Tenglik (t − 2)² = 6t dan t² − 10t + 4 = 0 va t = 5 + √21 ≈ 9,6 s. "
  "5 s — tezliklar tenglashgan payt; bu paytda jismlar orasidagi masofa eng katta bo‘ladi, ular uchrashmaydi. "
  "Uchrashuv grafiklar kesishgan joyda emas, ular ostidagi yuzalar tenglashganda bo‘ladi.",
  "31–36", ["fzi_009", "fzi_008"],
  rasm={"tur": "grafik", "x": "t, s", "y": "v, m/s", "x_min": 0, "x_max": 12, "y_min": 0, "y_max": 20,
        "qadam_x": 1, "qadam_y": 2, "chiziqlar": [{"nuqtalar": [[0, 6], [12, 6]], "nom": "1"},
                                                  {"nuqtalar": [[2, 0], [12, 20]], "nom": "2"}]})

yoz(1)
