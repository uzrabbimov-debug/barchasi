# -*- coding: utf-8 -*-
"""4-bo‘lim. SAQLANISH QONUNLARI — 30 ta MS+ masala."""
from umumiy import M, yoz, f

DEG = lambda x: f(x, 3) + "°"

M("1 kg massali shar tinch turgan 4 kg massali sharga markaziy elastik urildi. Birinchi shar kinetik energiyasining "
  "necha foizi ikkinchi sharga o‘tadi?",
  "4*1*4/(1+4)**2*100", ["4/(1+4)*100", "1/(1+4)*100", "((4-1)/(4+1))**2*100"], "%",
  "Impuls va energiya saqlanishidan ikkinchi shar tezligi v₂ = 2m₁v/(m₁ + m₂) = 0,4v. "
  "Uzatilgan ulush m₂v₂²/(m₁v²) = 4m₁m₂/(m₁ + m₂)² = 16/25 = 64 %. "
  "36 % — birinchi sharda qolgan energiya ulushi. "
  "Energiya massalarga proporsional taqsimlanadi degan fikr (80 %) noto‘g‘ri.",
  "152–158", ["fzi_033", "fzi_035"])

M("10 g massali o‘q 500 m/s tezlik bilan ipga osilgan 0,99 kg massali qum to‘ldirilgan yashikka kirib qoldi. Yashik "
  "qanday balandlikka ko‘tariladi? g = 10 m/s².",
  "(0.01*500/1)**2/(2*10)", ["0.01*500**2/2/(1*10)", "(0.01*500/1)**2/10", "(0.01*500/1)/(2*10)"], "m",
  "Urilish noelastik va qisqa: impuls saqlanadi, energiya esa saqlanmaydi. "
  "u = 0,01·500/1 = 5 m/s, keyin energiya saqlanishidan h = u²/(2g) = 1,25 m. "
  "O‘q energiyasini to‘liq ko‘tarilishga sarflash (125 m) — noelastik urilishda energiya saqlanadi degan xato. "
  "Aslida o‘q energiyasining 99 % i issiqlikka aylanadi.",
  "152–158", ["fzi_033", "fzi_038"])

M("Tinch suvda turgan 120 kg massali, uzunligi 3 m bo‘lgan qayiqning tumshug‘idan quyrug‘iga 60 kg massali odam o‘tdi. "
  "Qayiq qirg‘oqqa nisbatan qancha masofaga suriladi? Suv qarshiligini hisobga olmang.",
  "3*60/(60+120)", ["3*60/120", "3", "3*120/(60+120)"], "m",
  "Tashqi gorizontal kuch yo‘q, shuning uchun tizim massa markazi joyida qoladi. "
  "Odam qayiqqa nisbatan 3 m yurganda m(3 − x) = Mx, bundan x = 3·60/180 = 1 m. "
  "1,5 m javobi odam qirg‘oqqa nisbatan ham 3 m yurdi deb olishdan kelib chiqadi. "
  "2 m — odamning qirg‘oqqa nisbatan ko‘chishi.",
  "147–151", "fzi_033")

M("Snaryad otilganda uchish uzoqligi 4 km bo‘lishi kerak edi. Traektoriyaning eng yuqori nuqtasida u ikkita teng bo‘lakka "
  "ajraldi: biri boshlang‘ich tezliksiz tik pastga tushdi. Ikkinchi bo‘lak to‘pdan qancha masofaga tushadi?",
  "4/2+2*4/2", ["4", "4*2", "4/2+4/2/2"], "km",
  "Eng yuqori nuqtada snaryad tezligi gorizontal: v. Impuls saqlanishidan mv = (m/2)·0 + (m/2)·u, bundan u = 2v. "
  "Bo‘laklar bir xil vaqt tushadi; tushish vaqtida butun snaryad L/2 = 2 km o‘tardi, ikkinchi bo‘lak esa 4 km o‘tadi. "
  "Jami 2 + 4 = 6 km. "
  "Tekshiruv: bo‘laklar massa markazi (2 + 6)/2 = 4 km ga tushadi, ya’ni portlash uni o‘zgartirmagan.",
  "147–151", ["fzi_033"])

M("Bikrligi 500 N/m bo‘lgan prujina 2 sm ga cho‘zilgan holatdan 6 sm gacha cho‘zildi. Bunda qancha ish bajarildi?",
  "500*(0.06**2-0.02**2)/2", ["500*(0.06-0.02)**2/2", "500*0.06**2/2", "500*(0.06**2-0.02**2)"], "J",
  "Elastiklik kuchi cho‘zilishga chiziqli bog‘liq, shuning uchun ish potensial energiyalar farqiga teng. "
  "A = k(x₂² − x₁²)/2 = 250·(0,0036 − 0,0004) = 0,8 J. "
  "(x₂ − x₁)² ni olish (0,4 J) prujina boshidanoq cho‘zilganini unutishdir. "
  "Kuch–cho‘zilish grafigi ostidagi trapetsiya yuzi ham 0,8 J ni beradi.",
  "175–180", ["fzi_037", "fzi_034"])

M("Uzunligi 1 m bo‘lgan bir jinsli zanjir silliq stolda yotibdi, uning to‘rtdan bir qismi stol chetidan osilib turibdi. "
  "Zanjir qo‘yib yuborildi. Zanjir stoldan to‘liq sirpanib tushayotgan paytdagi tezligini toping. g = 10 m/s².",
  "(10*1*(1-0.25**2))**0.5", ["(2*10*1)**0.5", "(10*1*0.75)**0.5", "(10*1/2)**0.5"], "m/s",
  "Zanjir massa markazining pasayishi potensial energiyani beradi. "
  "Boshida osilgan qism (m/4) massa markazi L/8 chuqurlikda, oxirida butun zanjir massa markazi L/2 chuqurlikda. "
  "mv²/2 = mg(L/2 − L/32) = mg·15L/32, bundan v = √(15gL/16) ≈ 3,06 m/s. "
  "√(2gL) — zanjirni nuqtaviy jism kabi L balandlikdan tushgan deb olish xatosi.",
  "181–187", ["fzi_038", "fzi_036"])

M("0,5 kg massali kichik jism silliq novdan sirpanib, radiusi R bo‘lgan vertikal halqa ichidan o‘tmoqda. Jism 3R "
  "balandlikdan boshlang‘ich tezliksiz qo‘yib yuborildi. Halqaning eng yuqori nuqtasida jismning halqaga bosim kuchini "
  "toping. g = 10 m/s².",
  "0.5*10*(2*(3-2))-0.5*10", ["0", "0.5*10*(2*(3-2))+0.5*10", "0.5*10*2"], "N",
  "Eng yuqori nuqtada balandlik 2R, demak v² = 2g(3R − 2R) = 2gR. "
  "Nyutonning ikkinchi qonuni: N + mg = mv²/R = 2mg, bundan N = mg = 5 N. "
  "15 N javobi og‘irlik kuchi va bosim kuchi yo‘nalishini teskari olishdan kelib chiqadi. "
  "Javob R ga bog‘liq emas.",
  "181–187", ["fzi_038", "fzi_035"])

M("Ipga osilgan sharcha ip gorizontal holatda bo‘lgan joydan qo‘yib yuborildi. Ip sharcha og‘irligidan 2 marta katta "
  "taranglikka chidaydi. Ip vertikal bilan qanday burchak hosil qilganda uziladi?",
  "degrees(acos(2/3))", ["60", "degrees(asin(2/3))", "degrees(acos(1/3))"], "°",
  "Vertikaldan θ burchakda balandlik pasayishi L cos θ, shuning uchun v² = 2gL cos θ. "
  "Radial tenglama: T − mg cos θ = mv²/L, bundan T = 3mg cos θ. "
  "T = 2mg bo‘lganda cos θ = 2/3, θ ≈ 48,2°. "
  "Sinus va kosinusni almashtirish 41,8° ni beradi — burchak gorizontaldan o‘lchangan bo‘lib qoladi.",
  "181–187", ["fzi_038", "fzi_035"], yoz=DEG)

M("Massasi 1500 kg bo‘lgan avtomobil dvigatelining eng katta quvvati 60 kW. Harakatga qarshilik kuchi og‘irlikning 5 % iga "
  "teng. Qiyaligi sin α = 0,1 bo‘lgan tepalikka avtomobil qanday eng katta tezlik bilan chiqa oladi? g = 10 m/s².",
  "60000/(15000*(0.1+0.05))", ["60000/(15000*0.05)", "60000/(15000*0.1)", "60000/(15000*(0.1+0.05))*3.6"], "m/s",
  "Tekis harakatda tortish kuchi og‘irlik tashkil etuvchisi va qarshilik yig‘indisiga teng: F = mg(sin α + 0,05) = 2250 N. "
  "Eng katta tezlik v = P/F = 60 000/2250 ≈ 26,7 m/s. "
  "80 m/s — tekis yo‘ldagi tezlik, tepalikni hisobga olmaydi. "
  "96 m/s javobi m/s ni km/soat ga o‘tkazishda birlikni yozmay qoldirishdir.",
  "166–169", ["fzi_040", "fzi_029"])

M("Foydali ish koeffitsiyenti 80 % bo‘lgan 5 kW quvvatli nasos suvni 20 m balandlikka chiqaradi. Nasos 1 minutda "
  "qancha suv chiqaradi? g = 10 m/s².",
  "0.8*5000*60/(10*20)", ["5000*60/(10*20)", "5000*60/(0.8*10*20)", "0.8*5000/(10*20)"], "kg",
  "Foydali quvvat 0,8·5000 = 4000 W, 1 minutda 240 kJ foydali ish. "
  "Bu ish suvni ko‘tarishga ketadi: m = A/(gh) = 240 000/200 = 1200 kg. "
  "FIK ga bo‘lish (1875 kg) yo‘qotishni foyda deb hisoblash xatosi. "
  "20 kg — 1 sekundda chiqadigan suv.",
  "188–194", ["fzi_041", "fzi_040"])

M("Brusok balandligi 2 m bo‘lgan, gorizont bilan 30° burchak hosil qiluvchi qiyalikdan tinch holatdan sirpanib tushib, "
  "gorizontal sirtda to‘xtadi. Qiyalikda ham, gorizontal sirtda ham ishqalanish koeffitsiyenti 0,2. Brusok gorizontal "
  "sirtda qancha yo‘l bosadi?",
  "(2-0.2*cos(radians(30))*4)/0.2", ["2/0.2", "(2-0.2*4)/0.2", "(2-0.2*cos(radians(30))*2)/0.2"], "m",
  "Kinetik energiya haqidagi teorema: mgh − μmg cos α·l − μmg·s = 0, bu yerda qiyalik uzunligi l = h/sin 30° = 4 m. "
  "2 − 0,2·0,866·4 = 0,2s, bundan s ≈ 6,54 m. "
  "10 m javobi qiyalikdagi ishqalanishni unutadi. "
  "6 m esa qiyalikda normal bosimni mg deb olishdan kelib chiqadi.",
  "170–174", ["fzi_039", "fzi_035"])

M("0,5 kg massali to‘p devorga 4 m/s tezlik bilan perpendikulyar urildi. Devor ta’sir kuchining vaqtga bog‘liqlik grafigi "
  "berilgan. To‘p devordan qanday tezlik bilan qaytadi?",
  "0.5*400*0.02/0.5-4", ["0.5*400*0.02/0.5+4", "0.5*400*0.02/0.5", "0"], "m/s",
  "Kuch impulsi grafik ostidagi yuzaga teng: 0,5·400·0,02 = 4 N·s. "
  "Impuls o‘zgarishi: m(v + 4) = 4, bundan v = 8 − 4 = 4 m/s, teskari yo‘nalishda. "
  "8 m/s — impuls o‘zgarishini to‘g‘ridan to‘g‘ri tezlik deb olish xatosi. "
  "Boshlang‘ich impuls ishorasi hisobga olinishi shart.",
  "139–146", "fzi_032",
  rasm={"tur": "grafik", "x": "t, ms", "y": "F, N", "x_min": 0, "x_max": 25, "y_min": 0, "y_max": 500,
        "qadam_x": 5, "qadam_y": 100, "chiziqlar": [{"nuqtalar": [[0, 0], [10, 400], [20, 0]], "nom": "F"}]})

M("2 kg massali jism aylana bo‘ylab 5 m/s o‘zgarmas tezlik bilan harakatlanmoqda. Davrning chorak qismida jism "
  "impulsining o‘zgarishi moduli qancha?",
  "2*5*2**0.5", ["0", "2*5", "2*2*5"], "N·s",
  "Tezlik moduli o‘zgarmasa ham uning yo‘nalishi 90° ga buriladi. "
  "Impuls o‘zgarishi Δp = p₂ − p₁, perpendikulyar teng vektorlar ayirmasining moduli p√2 ≈ 14,1 N·s. "
  "Nol javobi impulsni skalyar deb qarash xatosi. "
  "20 N·s — yarim davrdagi o‘zgarish.",
  "139–146", "fzi_032")

M("Massasi 50 kg bo‘lgan aravacha silliq relsda 2 m/s tezlik bilan ketmoqda. Unga tik yog‘ayotgan yomg‘irdan 10 kg suv "
  "yig‘ildi, keyin bu suv aravacha tubidagi teshikdan aravachaga nisbatan tik oqib chiqib ketdi. Aravachaning oxirgi "
  "tezligini toping.",
  "50*2/60", ["2", "2*(50/60)**2", "50*2/40"], "m/s",
  "Tik tushgan suvning gorizontal impulsi yo‘q, shuning uchun suv yig‘ilganda 50·2 = 60·u va u ≈ 1,67 m/s. "
  "Teshikdan tik oqib chiqqan suv aravacha bilan bir xil gorizontal tezlikka ega, u impulsni olib ketadi, lekin aravacha tezligini o‘zgartirmaydi. "
  "Demak tezlik 1,67 m/s bo‘lib qoladi. "
  "Suv chiqib ketsa tezlik tiklanadi (2 m/s) degan fikr impuls saqlanishiga zid.",
  "147–151", "fzi_033")

M("Bikrligi 800 N/m bo‘lgan prujinali to‘pponcha prujinasi 5 sm ga siqilgan. 20 g massali sharcha tik yuqoriga otildi. "
  "Sharcha prujina siqilgan holatdagi joyidan qanday balandlikka ko‘tariladi? g = 10 m/s².",
  "800*0.05**2/2/(0.02*10)", ["800*0.05**2/(0.02*10)", "800*0.05**2/4/(0.02*10)", "800*0.05/2/(0.02*10)/100"], "m",
  "Prujina energiyasi kx²/2 = 800·0,0025/2 = 1 J. "
  "Bu energiya to‘liq potensial energiyaga aylanadi: mgh = 1 J, h = 1/0,2 = 5 m. "
  "10 m javobi energiya formulasidagi 1/2 ni unutishdan kelib chiqadi. "
  "Balandlik siqilgan holatdan o‘lchangani uchun 5 sm ni ayirish shart emas.",
  "175–180", ["fzi_037", "fzi_038"])

M("10 m/s tezlik bilan uchayotgan sharcha unga qarab 2 m/s tezlik bilan harakatlanayotgan og‘ir devorga perpendikulyar "
  "elastik urildi. Sharcha qanday tezlik bilan qaytadi?",
  "10+2*2", ["10+2", "10", "10-2"], "m/s",
  "Devor bilan bog‘liq sistemada sharcha 12 m/s tezlik bilan yaqinlashadi va elastik urilishda 12 m/s bilan qaytadi. "
  "Yerga qaytsak, unga devor tezligini qo‘shamiz: 12 + 2 = 14 m/s. "
  "12 m/s — devorga nisbatan tezlik. "
  "Raketka bilan to‘pni urishda tezlik shu sababli keskin oshadi.",
  "152–158", ["fzi_033", "fzi_004"])

M("Silliq stolda massalari 1 kg va 3 kg bo‘lgan aravachalar orasida siqilgan prujina bor; prujina energiyasi 24 J. "
  "Prujina qo‘yib yuborilgach, yengil aravacha qanday tezlik oladi?",
  "(2*24*3/(1*4))**0.5", ["(2*24*1/(3*4))**0.5", "(24)**0.5", "(2*24/1)**0.5"], "m/s",
  "Impuls saqlanishidan m₁v₁ = m₂v₂, ya’ni v₂ = v₁/3. "
  "Energiya teskari massalarga proporsional taqsimlanadi: yengil aravachaga 24·3/4 = 18 J. "
  "v₁ = √(2·18/1) = 6 m/s. "
  "Barcha energiyani yengil aravachaga berish (6,93 m/s) impuls saqlanishini buzadi.",
  "147–151", ["fzi_033", "fzi_037"])

M("Avtomobil 90 km/soat tezlikda tekis harakatlanganda dvigatel 20 kW quvvat sarflaydi. Qarshilik kuchi tezlik kvadratiga "
  "proporsional. 120 km/soat tezlikda tekis harakat uchun qanday quvvat kerak?",
  "20*(120/90)**3", ["20*120/90", "20*(120/90)**2", "20*(120/90)**4"], "kW",
  "Tekis harakatda N = F·v, qarshilik F ∝ v², demak N ∝ v³. "
  "N = 20·(4/3)³ ≈ 47,4 kW. "
  "35,6 kW javobi quvvatni kuch kabi v² ga proporsional deb olishdir. "
  "Shu sababli yuqori tezlikda yoqilg‘i sarfi keskin oshadi.",
  "166–169", "fzi_040")

M("Polda yotgan, uzunligi 2 m va massasi 4 kg bo‘lgan bir jinsli arqonning bir uchidan ushlab, uning yarmini tik holatga "
  "ko‘tarishdi. Bunda qancha ish bajarildi? g = 10 m/s².",
  "2*10*0.5", ["2*10*1", "4*10*1", "2*10*0.25"], "J",
  "Ko‘tarilgan yarim massasi 2 kg, uzunligi 1 m. "
  "Uning massa markazi poldan 0,5 m balandga ko‘tariladi: A = mgh = 2·10·0,5 = 10 J. "
  "20 J javobi massa markazini ko‘tarilgan qism uchida deb olishdan kelib chiqadi. "
  "Polda qolgan yarim ish talab qilmaydi.",
  "175–180", ["fzi_036", "fzi_034"])

M("Tinch turgan bir xil massali sharga ikkinchi shar 10 m/s tezlik bilan elastik urildi (markaziy bo‘lmagan urilish). "
  "Urilgan shar dastlabki yo‘nalishdan 30° ga og‘di. Tinch turgan shar qanday tezlik oladi?",
  "10*sin(radians(30))", ["10*cos(radians(30))", "10", "10/2**0.5"], "m/s",
  "Teng massali sharlarning elastik markaziy bo‘lmagan urilishida sochilgandan keyingi tezliklar o‘zaro perpendikulyar. "
  "Impuls uchburchagi to‘g‘ri burchakli: v₁ = v cos 30° ≈ 8,66 m/s, v₂ = v sin 30° = 5 m/s. "
  "Energiya tekshiruvi: 8,66² + 5² = 100. "
  "8,66 m/s — urilgan sharning o‘z tezligi.",
  "152–158", ["fzi_033", "fzi_035"])

M("2 kg massali jism 6 m/s tezlik bilan unga qarama-qarshi 3 m/s tezlik bilan kelayotgan 4 kg massali jismga urilib, "
  "u bilan yopishib qoldi. Urilishda qancha mexanik energiya issiqlikka aylandi?",
  "2*6**2/2+4*3**2/2", ["2*6**2/2", "0", "4*3**2/2"], "J",
  "Impulslar 12 va −12 kg·m/s, yig‘indisi nol — jismlar urilgandan keyin to‘xtaydi. "
  "Demak barcha kinetik energiya issiqlikka aylanadi: 36 + 18 = 54 J. "
  "36 J javobi faqat bitta jism energiyasini hisoblaydi. "
  "Noelastik urilishda energiya saqlanadi degan fikr (0) xato.",
  "152–158", ["fzi_033", "fzi_039"])

M("0,5 kg massali tosh gorizontga 30° burchak ostida 20 m/s tezlik bilan otildi. Uchish davomida (otilgandan yerga "
  "tushguncha) tosh impulsining o‘zgarishi moduli qancha? Havo qarshiligi yo‘q.",
  "0.5*2*20*sin(radians(30))", ["0", "2*0.5*20", "0.5*2*20*cos(radians(30))"], "N·s",
  "Impulsning gorizontal tashkil etuvchisi o‘zgarmaydi, tik tashkil etuvchisi teskarisiga almashadi. "
  "Δp = 2mv₀ sin α = 2·0,5·10 = 10 N·s, pastga yo‘nalgan. "
  "Tezlik moduli o‘zgarmagani uchun nol deb javob berish — impuls vektor ekanini unutishdir. "
  "Xuddi shu qiymatni og‘irlik kuchi impulsi mg·t ham beradi.",
  "139–146", ["fzi_032"])

M("Massasi 1 t bo‘lgan tinch turgan raketa bir zumda 50 kg yoqilg‘i gazini raketaga nisbatan emas, Yerga nisbatan "
  "1000 m/s tezlik bilan chiqardi. Raketa qanday tezlik oladi?",
  "50*1000/950", ["50*1000/1000", "50*1000/1050", "50*1000/950/10"], "m/s",
  "Boshlang‘ich impuls nol: 50·1000 = 950·v. "
  "Raketaning qolgan massasi 950 kg, shuning uchun v ≈ 52,6 m/s. "
  "1000 kg ga bo‘lish (50 m/s) chiqib ketgan gaz massasini ayirmaslik xatosi. "
  "Reaktiv harakat aynan impulsning saqlanishiga asoslangan.",
  "147–151", "fzi_033")

M("1 kg massali brusok 3 m/s tezlik bilan gorizontal sirtda bikrligi 100 N/m bo‘lgan prujinaga yetib keldi; brusok va "
  "sirt orasidagi ishqalanish koeffitsiyenti 0,2. Prujinaning eng katta siqilishini toping. g = 10 m/s².",
  "(-2+(4+4*50*4.5)**0.5)/100", ["(2*4.5/100)**0.5", "(4.5/50)**0.5*2**0.5/2*2", "(2+(4+4*50*4.5)**0.5)/100"], "m",
  "Energiya balansi: mv²/2 = kx²/2 + μmgx, ya’ni 4,5 = 50x² + 2x. "
  "Kvadrat tenglamaning musbat ildizi x ≈ 0,28 m. "
  "Ishqalanishni hisobga olmaslik 0,3 m beradi. "
  "Ishqalanish ishining ishorasini adashtirish 0,32 m ga olib keladi.",
  "181–187", ["fzi_039", "fzi_037"])

M("Uzunligi 5 m, balandligi 1 m bo‘lgan qiya tekislik bo‘ylab 100 kg massali yashikni 300 N kuch bilan tekis tortib "
  "chiqarishdi; kuch qiyalik bo‘ylab yo‘nalgan. Qiya tekislikning foydali ish koeffitsiyentini toping. g = 10 m/s².",
  "100*10*1/(300*5)*100", ["(1-100*10*1/(300*5))*100", "1/5*100", "(100*10*1)/(300*5+100*10*1)*100"], "%",
  "Foydali ish — yukni 1 m ko‘tarish: 1000 J. "
  "Bajarilgan to‘liq ish: 300·5 = 1500 J. "
  "η = 1000/1500 ≈ 66,7 %. "
  "33,3 % — ishqalanishga sarflangan ulush, FIK emas.",
  "188–194", "fzi_041")

M("Yerga nisbatan 4 m/s tezlik bilan ketayotgan vagonda yo‘lovchi tinch turgan 2 kg massali jismni vagon harakati "
  "yo‘nalishida vagonga nisbatan 3 m/s tezlikkacha tezlatdi. Yer bilan bog‘langan sistemada jism kinetik energiyasining "
  "o‘zgarishini toping.",
  "2*(4+3)**2/2-2*4**2/2", ["2*3**2/2", "2*(4+3)**2/2", "2*(4+3)**2/2-2*4**2/2-2*3**2/2"], "J",
  "Vagon sistemasida energiya o‘zgarishi 9 J. "
  "Yer sistemasida jism tezligi 4 dan 7 m/s gacha o‘zgaradi: ΔE = 49 − 16 = 33 J. "
  "Kinetik energiya va bajarilgan ish sanoq sistemasiga bog‘liq, chunki yo‘l ham turlicha. "
  "9 J javobi Yer sistemasida ham energiyani nisbiy tezlik bilan hisoblashdan kelib chiqadi.",
  "170–174", ["fzi_035", "fzi_004"])

M("1000 kg massali avtomobil joyidan tekis tezlanuvchan harakat qilib, 10 s da 20 m/s tezlikka erishdi. Qarshilik "
  "kuchlari hisobga olinmasin. 10-sekund oxirida dvigatelning oniy quvvati qancha?",
  "1000*20/10*20/1000", ["1000*20**2/2/10/1000", "1000*20**2/2/10/1000/2", "1000*20/10*20*2/1000"], "kW",
  "Tortish kuchi F = ma = 1000·2 = 2000 N, u o‘zgarmaydi. "
  "Oniy quvvat N = Fv = 2000·20 = 40 kW. "
  "20 kW — o‘rtacha quvvat (energiya/vaqt), u tezlanish oxiridagi quvvatning yarmi. "
  "Tekis tezlanishda quvvat vaqtga chiziqli ortadi.",
  "166–169", ["fzi_040", "fzi_035"])

M("Bikrliklari 100 N/m va 400 N/m bo‘lgan ketma-ket ulangan ikki prujina birgalikda 10 sm ga cho‘zildi. Tizimning "
  "potensial energiyasini toping.",
  "0.5*(100*400/(100+400))*0.1**2", ["0.5*(100+400)*0.1**2", "0.5*100*0.1**2", "0.5*400*0.1**2"], "J",
  "Ketma-ket ulangan prujinalarning umumiy bikrligi k = k₁k₂/(k₁ + k₂) = 80 N/m. "
  "Energiya E = kx²/2 = 0,5·80·0,01 = 0,4 J. "
  "Bikrliklarni qo‘shish (2,5 J) parallel ulashga tegishli. "
  "Energiyaning ko‘p qismi yumshoq prujinada to‘planadi.",
  "175–180", "fzi_037")

M("To‘p 5 m balandlikdan tushirildi. Har urilishda to‘p kinetik energiyasining 36 % ini yo‘qotadi. To‘p to‘xtaguncha "
  "bosib o‘tadigan to‘liq yo‘lni toping (havo qarshiligini hisobga olmang).",
  "5*(1+0.64)/(1-0.64)", ["5/(1-0.64)", "2*5/(1-0.64)", "5/0.36*0.64"], "m",
  "Har urilishdan keyin to‘p oldingi balandlikning 0,64 qismiga ko‘tariladi. "
  "Yo‘l: H + 2H(0,64 + 0,64² + …) = H + 2H·0,64/0,36 = H(1 + 0,64)/(1 − 0,64). "
  "Bu 5·1,64/0,36 ≈ 22,8 m ga teng. "
  "Har ko‘tarilish yo‘li ikki marta (yuqoriga va pastga) o‘tilishini unutish 13,9 m beradi.",
  "181–187", ["fzi_039", "fzi_038"])

M("Silliq gorizontal sirtda tinch turgan 2 kg massali jismga harakat yo‘nalishida kuch ta’sir qila boshladi; kuchning "
  "koordinataga bog‘liqlik grafigi berilgan. x = 6 m nuqtada jism tezligini toping.",
  "(2*(0.5*2*10+2*10+0.5*2*10)/2)**0.5", ["(2*(2*10)/2)**0.5", "(2*(0.5*2*10+2*10+0.5*2*10))**0.5", "(2*(0.5*2*10+2*10)/2)**0.5"], "m/s",
  "Kuchning ishi F(x) grafigi ostidagi yuzaga teng: 10 + 20 + 10 = 40 J. "
  "Kinetik energiya haqidagi teoremaga ko‘ra mv²/2 = 40 J, bundan v = √40 ≈ 6,32 m/s. "
  "Faqat o‘rta to‘g‘ri to‘rtburchakni hisoblash 4,47 m/s beradi. "
  "8,94 m/s — energiya formulasidagi 1/2 ni unutish natijasi.",
  "159–165", ["fzi_034", "fzi_035"],
  rasm={"tur": "grafik", "x": "x, m", "y": "F, N", "x_min": 0, "x_max": 7, "y_min": 0, "y_max": 12,
        "qadam_x": 1, "qadam_y": 2, "chiziqlar": [{"nuqtalar": [[0, 0], [2, 10], [4, 10], [6, 0]], "nom": "F"}]})

yoz(4)
