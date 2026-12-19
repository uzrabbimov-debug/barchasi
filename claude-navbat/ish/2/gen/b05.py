# -*- coding: utf-8 -*-
"""5-bo‘lim. SUYUQLIK VA GAZLAR MEXANIKASI — 30 ta MS+ masala."""
from umumiy import M, yoz, f

DH = lambda x: f"Δh = {f(x, 3)} mm" + (" (pasayadi)" if x < 0 else " (ko‘tariladi)" if x > 0 else " (o‘zgarmaydi)")

M("Muz bo‘lagi ichiga tosh muzlab qolgan; ularning umumiy massasi 1 kg. Bo‘lak suvda to‘liq botib, suzib turibdi. "
  "Muz zichligi 900 kg/m³, tosh zichligi 2700 kg/m³, suvniki 1000 kg/m³. Toshning massasini toping.",
  "(1/900-1/1000)/(1/900-1/2700)", ["1*(1000-900)/(2700-900)", "1*(1000-900)/2700", "1-(1/900-1/1000)/(1/900-1/2700)"], "kg",
  "To‘liq botib suzish sharti: o‘rtacha zichlik suvnikiga teng, ya’ni umumiy hajm 1/1000 m³. "
  "m_t/2700 + (1 − m_t)/900 = 1/1000 tenglamasidan m_t = 0,15 kg. "
  "Zichliklar ayirmasi bo‘yicha massa ulushini olish (0,056 kg) hajm ulushini massa ulushi bilan adashtirishdir. "
  "0,85 kg — muz massasi.",
  "229–235", ["fzi_047", "fzi_015"])

M("Ichida yog‘och bo‘lagi suzib yurgan stakandagi suv sathi 10 sm. Stakan 2 m/s² tezlanish bilan yuqoriga ko‘tarila "
  "boshladi. Yog‘ochning suvga botgan qismi hajmi qanday o‘zgaradi?",
  "1", ["(10+2)/10", "10/(10+2)", "(10-2)/10"], "",
  "Tezlanuvchi sistemada samarali tortilish g + a ga teng bo‘ladi. "
  "Suzish sharti ρ_s(g + a)V_b = m(g + a) da (g + a) qisqaradi: botgan hajm o‘zgarmaydi. "
  "Arximed kuchi ham, og‘irlik ham bir xil nisbatda oshadi. "
  "1,2 marta oshadi degan javob faqat og‘irlik oshishini hisobga oladi.",
  "229–235", ["fzi_047", "fzi_022"],
  yoz=lambda x: "V₂/V₁ = " + f(x, 3) + (" (o‘zgarmaydi)" if x == 1 else ""))

M("U simon naychaga simob quyilgan. Bir tirsakka 27,2 sm balandlikda suv, ikkinchisiga 10 sm balandlikda kerosin "
  "quyildi. Simob sathlari farqini toping. Suv, kerosin va simob zichliklari 1000, 800 va 13 600 kg/m³.",
  "(1000*27.2-800*10)/13600*10", ["1000*27.2/13600*10", "(1000*27.2+800*10)/13600*10", "(1000*27.2-800*10)/(13600-1000)*10"], "mm",
  "Simobning past sathi bo‘ylab bosimlar teng: ρ_s·h_s = ρ_k·h_k + ρ_sim·Δh. "
  "27 200 − 8000 = 13 600·Δh (sm·kg/m³), bundan Δh ≈ 1,41 sm = 14,1 mm. "
  "Kerosin ustunini hisobga olmaslik 20 mm beradi. "
  "Simob suv tomonda pastroq turadi, chunki suv ustuni og‘irroq.",
  "213–218", ["fzi_044", "fzi_043"])

M("Gidravlik press porshenlari yuzalari 10 sm² va 500 sm². Kichik porshenga richag orqali kuch beriladi: richag yelkalari "
  "nisbati 1 : 5, odam 200 N kuch qo‘yadi. Press FIK i 80 %. Katta porshen qanday kuch hosil qiladi?",
  "0.8*200*5*500/10", ["200*5*500/10", "0.8*200*500/10", "200*5*500/10/0.8"], "N",
  "Richag kuchni 5 marta oshiradi: kichik porshenga 1000 N ta’sir qiladi. "
  "Paskal qonuniga ko‘ra press yana 500/10 = 50 marta oshiradi: 50 000 N. "
  "FIK hisobga olinsa: 0,8·50 000 = 40 000 N. "
  "FIK ga bo‘lish (62 500 N) — energiya yo‘qotilishi kuchni oshiradi degan noto‘g‘ri xulosa.",
  "219–222", ["fzi_046", "fzi_041"])

M("Silindrsimon idishdagi suvda massasi 200 g bo‘lgan muz bo‘lagi suzib yuribdi; idish tubining yuzi 50 sm². Muz to‘liq "
  "erigach, idishdagi suv sathi qanday o‘zgaradi?",
  "0", ["200/50*10", "-200/50*10", "(200/0.9-200)/50*10"], "mm",
  "Suzayotgan muz o‘z massasiga teng massadagi suvni siqib chiqaradi: 200 g suv hajmi 200 sm³. "
  "Erigan muz ham 200 g suv bo‘lib, aynan shu hajmni egallaydi. "
  "Demak sath o‘zgarmaydi (Δh = 0 mm). "
  "Muz hajmi (222 sm³) bilan suv hajmi farqini sath o‘zgarishi deb olish 4,44 mm degan xato javob beradi.",
  "229–235", "fzi_047", yoz=DH)

M("Ichida tosh bo‘lgan qayiq hovuzda suzib yuribdi. Tosh qayiqdan hovuzga tashlandi va tubga cho‘kdi. Tosh massasi "
  "50 kg, zichligi 2500 kg/m³, hovuz yuzi 25 m². Hovuzdagi suv sathi qanchaga o‘zgaradi?",
  "-(50/1000-50/2500)/25*1000", ["(50/1000-50/2500)/25*1000", "-50/2500/25*1000", "-50/1000/25*1000"], "mm",
  "Qayiqda tosh 50/1000 = 0,05 m³ suvni siqib chiqargan (o‘z massasi bo‘yicha). "
  "Tubda esa faqat o‘z hajmini — 50/2500 = 0,02 m³ ni siqib chiqaradi. "
  "Siqib chiqarilgan hajm 0,03 m³ ga kamayadi, sath 0,03/25 = 1,2 mm pasayadi. "
  "Sath ko‘tariladi degan sezgi tosh qayiqda turganda ko‘proq suv siqib chiqarganini unutadi.",
  "229–235", "fzi_047", yoz=DH)

M("Keng bakdagi suv sathidan 5 m pastda bak devorida kichik teshik bor; teshik yerdan 5 m balandlikda. Teshikdan otilib "
  "chiqayotgan suv oqimi bakdan qanday gorizontal masofada yerga tushadi?",
  "2*(5*5)**0.5", ["(5*5)**0.5", "2*(5*10)**0.5", "4*(5*5)**0.5"], "m",
  "Torichelli formulasi: v = √(2gH) = 10 m/s. "
  "Teshikdan gorizontal otilgan suv t = √(2h/g) = 1 s tushadi. "
  "Masofa s = vt = 2√(Hh) = 10 m. "
  "H + h o‘zgarmas bo‘lsa, eng uzoq oqim teshik bak balandligining o‘rtasida bo‘lganda bo‘ladi.",
  "236–241", ["fzi_048", "fzi_024"])

M("Gorizontal quvurning ko‘ndalang kesimi 20 sm² dan 5 sm² gacha torayadi. Keng qismda suv tezligi 1 m/s. Keng va tor "
  "qismlardagi bosimlar farqini toping. Suv zichligi 1000 kg/m³.",
  "1000*((1*20/5)**2-1**2)/2", ["1000*(1*20/5)**2/2", "1000*(1*20/5-1)**2/2", "1000*((1*20/5)**2-1**2)"], "Pa",
  "Uzluksizlik tenglamasi: v₂ = v₁S₁/S₂ = 4 m/s. "
  "Bernulli tenglamasi: p₁ − p₂ = ρ(v₂² − v₁²)/2 = 500·15 = 7500 Pa. "
  "Tezliklar ayirmasining kvadratini olish (4500 Pa) — algebraik xato. "
  "Tor qismda tezlik katta, bosim esa kichik bo‘ladi.",
  "236–241", "fzi_048")

M("Tubining yuzi 100 sm² bo‘lgan silindrsimon idishga 2 kg suv quyildi va unga ipga osilgan 500 sm³ hajmli metall "
  "silindr to‘liq botirildi (idish tubiga tegmaydi). Idish tubiga suvning bosim kuchi qanchaga ortdi? g = 10 m/s².",
  "1000*10*500e-6", ["0", "1000*10*500e-6*2", "7800*10*500e-6"], "N",
  "Silindr botirilganda suv sathi ΔV/S = 5 sm ga ko‘tariladi. "
  "Tubga gidrostatik bosim ρgΔh = 500 Pa ga oshadi, bosim kuchi esa 500·0,01 = 5 N ga ortadi. "
  "Bu aynan Arximed kuchiga teng — Nyutonning uchinchi qonuniga ko‘ra suv silindrni qanday itarsa, silindr ham suvni shunday bosadi. "
  "Silindr og‘irligi to‘liq ipga tushadi, metall zichligi ahamiyatsiz.",
  "213–218", ["fzi_043", "fzi_047", "fzi_017"])


M("Uzunligi 76 sm bo‘lgan, bir uchi kavsharlangan ingichka naycha ochiq uchi bilan yuqoriga qaratilgan. Tubida 38 sm "
  "havo ustuni bor, uning ustida ochiq uchgacha 38 sm simob turibdi. Naycha ochiq uchi bilan pastga aylantirildi. "
  "Qancha uzunlikdagi simob ustuni to‘kilib ketadi? Atmosfera bosimi 76 sm sim. ust., temperatura o‘zgarmaydi.",
  "38-(76-(114*38)**0.5)", ["38", "38/2", "76-(114*38)**0.5"], "sm",
  "Boshida havo bosimi 76 + 38 = 114 sm sim. ust., uzunligi 38 sm. "
  "Aylantirilgach naychada x sm simob qolsa, havo uzunligi 76 − x, bosimi esa 76 − x bo‘ladi. "
  "Boyl–Mariott qonuni: (76 − x)² = 114·38, bundan 76 − x ≈ 65,8 va x ≈ 10,2 sm. "
  "To‘kilgani 38 − 10,2 ≈ 27,8 sm; 10,2 sm — naychada qolgan simob ustuni.",
  "223–228", ["fzi_045", "fzi_064"])

M("Ichki radiusi 20 sm bo‘lgan Magdeburg yarimsharlari ichidagi havo bosimi atmosfera bosimining 10 % igacha "
  "kamaytirildi. Yarimsharlarni ajratish uchun qanday kuch kerak? Atmosfera bosimi 10⁵ Pa.",
  "0.9e5*pi*0.2**2", ["0.9e5*4*pi*0.2**2", "1e5*pi*0.2**2", "0.9e5*2*pi*0.2**2"], "N",
  "Yarimsharni ajratuvchi samarali yuza — sharning ko‘ndalang kesimi πr², sirt yuzi emas. "
  "Bosimlar farqi 0,9·10⁵ Pa. "
  "F = Δp·πr² ≈ 0,9·10⁵·0,126 ≈ 11 300 N. "
  "Yarimshar sirti 2πr² ni olish kuchni ikki baravar oshirib yuboradi, chunki bosim kuchlarining yon tashkil etuvchilari o‘zaro yo‘qoladi.",
  "223–228", ["fzi_045", "fzi_042"])

M("Simobli barometr naychasining yuqori qismiga biroz havo kirib qolgan. Haqiqiy bosim 76 sm sim. ust. bo‘lganda "
  "barometr 70 sm ni ko‘rsatgan, simob ustidagi havo ustuni esa 6 sm edi. Barometr 66 sm ni ko‘rsatganda haqiqiy "
  "bosim qancha? Naycha harakatsiz, temperatura o‘zgarmas.",
  "66+6*6/10", ["66+6", "66", "66-6*6/10"], "sm sim. ust.",
  "Kirib qolgan havo bosimi boshida 76 − 70 = 6 sm, uzunligi 6 sm. "
  "Simob 4 sm pasaysa, havo uzunligi 10 sm, bosimi Boyl–Mariott qonuni bo‘yicha 6·6/10 = 3,6 sm bo‘ladi. "
  "Haqiqiy bosim 66 + 3,6 = 69,6 sm sim. ust. "
  "Tuzatishni o‘zgarmas 6 sm deb olish (72 sm) havo kengayganini e’tiborsiz qoldiradi.",
  "223–228", ["fzi_045", "fzi_064"])

M("Eni 20 m bo‘lgan to‘g‘on oldida suv chuqurligi 10 m. Suvning to‘g‘onga umumiy bosim kuchini toping. "
  "g = 10 m/s², atmosfera bosimini hisobga olmang.",
  "1000*10*10**2/2*20", ["1000*10*10*10*20", "1000*10*10**2/4*20", "1000*10*10**2*20*2"], "N",
  "Gidrostatik bosim chuqurlik bilan chiziqli ortadi: sirtda 0, tubda ρgh = 10⁵ Pa. "
  "O‘rtacha bosim ρgh/2 = 5·10⁴ Pa, devor yuzi 10·20 = 200 m². "
  "F = 5·10⁴·200 = 10⁷ N. "
  "Tubdagi bosimni butun devorga qo‘llash (2·10⁷ N) ikki baravar ortiq natija beradi.",
  "213–218", ["fzi_043", "fzi_042"])

M("Vertikal to‘g‘on oldida suv chuqurligi 10 m. Suv bosim kuchlarining teng ta’sir etuvchisi qo‘yilgan nuqta to‘g‘on "
  "tubidan qanday balandlikda joylashgan?",
  "10/3", ["10/2", "2*10/3", "10/4"], "m",
  "Bosim chuqurlik bilan chiziqli ortgani uchun bosim kuchi taqsimoti uchburchak shaklida. "
  "Uchburchak yuzining og‘irlik markazi asosdan balandlikning 1/3 qismida. "
  "Demak teng ta’sir etuvchi tubdan 10/3 ≈ 3,33 m balandlikda qo‘yilgan. "
  "5 m javobi bosimni bir xil deb olishdan kelib chiqadi; 6,67 m esa sirtdan o‘lchangan masofa.",
  "213–218", ["fzi_043", "fzi_030"])

M("Tirsaklarining ko‘ndalang kesim yuzlari 2 sm² va 6 sm² bo‘lgan U simon naychada suv bor. Tor tirsakka 40 sm³ "
  "yog‘ (zichligi 800 kg/m³) quyildi. Keng tirsakdagi suv sathi qanchaga ko‘tariladi?",
  "800*20/1000/4", ["800*20/1000/2", "800*20/1000", "800*20/1000*3/4"], "sm",
  "Yog‘ ustuni balandligi 40/2 = 20 sm. "
  "Tor tirsakda suv x ga tushsa, kengida x·2/6 = x/3 ga ko‘tariladi. "
  "Chegaradagi bosimlar tengligi: 800·20 = 1000·(x + x/3), bundan x = 12 sm, keng tirsakda ko‘tarilish 4 sm. "
  "Tirsaklar bir xil deb olish 8 sm beradi.",
  "213–218", ["fzi_044", "fzi_043"])

M("Hajmi 10 m³ bo‘lgan geliyli havo shari qobig‘i va jihozlarining massasi 2 kg. Havo zichligi 1,29 kg/m³, geliyniki "
  "0,18 kg/m³. Shar qanday eng katta yukni ko‘tara oladi?",
  "10*(1.29-0.18)-2", ["10*(1.29-0.18)", "10*1.29-2", "10*1.29"], "kg",
  "Ko‘tarish kuchi Arximed kuchi bilan geliy og‘irligi ayirmasi: 10·(1,29 − 0,18) = 11,1 kg ga mos. "
  "Qobiq massasini ayirsak, 9,1 kg yuk qoladi. "
  "Geliy massasini unutish 10,9 kg beradi. "
  "Havoda ham Arximed qonuni suyuqlikdagidek ishlaydi.",
  "229–235", "fzi_047")

M("Jism havoda 15 N, suvda 10 N, noma’lum suyuqlikda 11 N og‘irlik ko‘rsatadi. Suyuqlik zichligini toping. "
  "Suv zichligi 1000 kg/m³.",
  "(15-11)/(15-10)*1000", ["11/10*1000", "11/15*1000", "(15-10)/(15-11)*1000"], "kg/m³",
  "Suvdagi Arximed kuchi 5 N, suyuqlikdagi 4 N; hajm bir xil bo‘lgani uchun ular zichliklarga proporsional. "
  "ρ = 1000·4/5 = 800 kg/m³. "
  "Og‘irliklar nisbatini zichliklar nisbati deb olish (1100 kg/m³) xato — Arximed kuchlarini solishtirish kerak. "
  "Jism zichligi esa 1000·15/5 = 3000 kg/m³.",
  "229–235", ["fzi_047", "fzi_015"])

M("Massasi 890 g bo‘lgan ichi kovak mis shar suvda yarmigacha botib suzib yuribdi. Mis zichligi 8900 kg/m³. "
  "Shar ichidagi bo‘shliq hajmini toping.",
  "2*890/1-890/8.9", ["2*890/1", "890/1-890/8.9", "890/1"], "sm³",
  "Yarmi botgan holda Arximed kuchi og‘irlikka teng: ρ_s·V/2 = m, bundan V = 2·890 = 1780 sm³. "
  "Misning o‘z hajmi 890/8,9 = 100 sm³. "
  "Bo‘shliq 1780 − 100 = 1680 sm³. "
  "790 sm³ javobi shar to‘liq botgan deb olishdan kelib chiqadi.",
  "229–235", ["fzi_047", "fzi_015"])

M("Samolyot tezligini o‘lchovchi Pito naychasidagi to‘liq va statik bosimlar farqi 2 kPa. Havo zichligi 1,25 kg/m³. "
  "Samolyotning havoga nisbatan tezligini toping.",
  "(2*2000/1.25)**0.5", ["(2000/1.25)**0.5", "(4*2000/1.25)**0.5", "(2*2000/1000)**0.5"], "m/s",
  "Naycha og‘zida oqim to‘xtaydi va dinamik bosim ρv²/2 statik bosimga qo‘shiladi. "
  "ρv²/2 = 2000 Pa, bundan v = √(4000/1,25) ≈ 56,6 m/s. "
  "1/2 ko‘paytuvchisini unutish 40 m/s beradi. "
  "2 m/s — suv zichligini qo‘yish xatosi.",
  "236–241", "fzi_048")

M("Samolyot qanotining ustida havo oqimi tezligi 70 m/s, ostida 60 m/s. Qanotlar yuzi 20 m², havo zichligi 1,2 kg/m³. "
  "Ko‘taruvchi kuchni baholang.",
  "1.2*(70**2-60**2)/2*20", ["1.2*(70-60)**2/2*20", "1.2*(70**2-60**2)*20", "1.2*(70**2-60**2)/4*20"], "N",
  "Bernulli tenglamasi: p_ost − p_ust = ρ(v_ust² − v_ost²)/2 = 0,6·1300 = 780 Pa. "
  "Ko‘taruvchi kuch F = Δp·S = 780·20 = 15 600 N. "
  "Tezliklar ayirmasini kvadratga ko‘tarish (1200 N) — kvadratlar ayirmasini buzish xatosi. "
  "Kuch yuqoriga, chunki tezlik katta joyda bosim kichik.",
  "236–241", "fzi_048")

M("Uzunligi 2 m bo‘lgan ochiq sisterna suv bilan to‘ldirilib, gorizontal yo‘lda 2,5 m/s² tezlanish bilan harakatlanmoqda. "
  "Sisternaning old va orqa devorlari yonidagi suv sathlari farqini toping. g = 10 m/s².",
  "2*2.5/10", ["2*10/2.5", "2*2.5/(10+2.5)", "2.5/10"], "m",
  "Sisterna bilan bog‘liq sistemada samarali tortilish g va −a vektorlarining yig‘indisi. "
  "Suv sirti shu vektorga perpendikulyar bo‘lib, gorizontga tg θ = a/g = 0,25 burchak ostida qiyalanadi. "
  "Sathlar farqi L·a/g = 0,5 m, orqa devorda suv balandroq. "
  "a/g ni to‘g‘ridan to‘g‘ri javob deb olish (0,25 m) uzunlikni hisobga olmaydi.",
  "213–218", ["fzi_043", "fzi_016"])

M("Chuqurligi 2 m bo‘lgan suv to‘ldirilgan bak liftda turibdi. Lift yuqoriga 2 m/s² tezlanish bilan ko‘tarilmoqda. "
  "Bak tubidagi gidrostatik bosimni (atmosfera bosimisiz) toping. g = 10 m/s².",
  "1000*(10+2)*2/1000", ["1000*10*2/1000", "1000*(10-2)*2/1000", "1000*(10+2)*2/1000+100"], "kPa",
  "Yuqoriga tezlanuvchi sistemada suyuqlik ustuni «og‘irlashadi»: p = ρ(g + a)h. "
  "p = 1000·12·2 = 24 000 Pa = 24 kPa. "
  "16 kPa javobi tezlanish yo‘nalishini teskari olishdir. "
  "124 kPa — atmosfera bosimi qo‘shilgan to‘liq bosim.",
  "213–218", ["fzi_043", "fzi_021"])

M("Qirrasi 10 sm, zichligi 900 kg/m³ bo‘lgan kub suv (pastda) va yog‘ (ustda, zichligi 800 kg/m³) chegarasida suzib "
  "yuribdi; kub to‘liq suyuqliklarga botgan. Kubning suvga botgan qismining balandligini toping.",
  "10*(900-800)/(1000-800)", ["10*900/1000", "10*(900-800)/1000", "10*(1000-900)/(1000-800)*1.5"], "sm",
  "Suzish sharti: ρ_k·a = ρ_s·x + ρ_y·(a − x). "
  "900·10 = 1000x + 800(10 − x), bundan 200x = 1000 va x = 5 sm. "
  "Yog‘ni hisobga olmaslik 9 sm beradi — yog‘ ham kubga Arximed kuchi bilan ta’sir qiladi. "
  "Kubning har ikkala qismiga turli suyuqliklar bosimi ta’sir etadi.",
  "229–235", "fzi_047")

M("Ko‘l tubidan 20 m chuqurlikda paydo bo‘lgan havo pufakchasi sirtga ko‘tarildi. Pufakcha hajmi necha marta ortadi? "
  "Atmosfera bosimi 10⁵ Pa, temperatura o‘zgarmas, g = 10 m/s².",
  "(1e5+1000*10*20)/1e5", ["1000*10*20/1e5", "20", "(1e5+1000*10*20)/1e5/2"], "marta",
  "Chuqurlikdagi bosim atmosfera va gidrostatik bosim yig‘indisi: 10⁵ + 2·10⁵ = 3·10⁵ Pa. "
  "Izotermik jarayonda pV = const, demak hajm 3 marta ortadi. "
  "Atmosfera bosimini unutish 2 marta degan javob beradi. "
  "Har 10 m suv ustuni taxminan bir atmosferaga teng.",
  "223–228", ["fzi_045", "fzi_043", "fzi_064"])

M("Porshenli so‘rish nasosi kerosinni qanday eng katta balandlikka ko‘tara oladi? Kerosin zichligi 800 kg/m³, "
  "atmosfera bosimi 10⁵ Pa, g = 10 m/s².",
  "1e5/(800*10)", ["1e5/(1000*10)", "1e5/(13600*10)", "1e5/(800*10)/2"], "m",
  "So‘rish nasosi suyuqlikni atmosfera bosimi hisobiga ko‘taradi: ustun bosimi p₀ dan oshmaydi. "
  "h = p₀/(ρg) = 10⁵/8000 = 12,5 m. "
  "10 m — suv uchun javob; kerosin yengilroq, shuning uchun balandroq ko‘tariladi. "
  "Chuqurroq quduqlarda nasos pastga tushiriladi.",
  "223–228", ["fzi_045", "fzi_043"])

M("Gidravlik pressning kichik porsheni 100 N kuch ta’sirida 20 sm pastga tushganda katta porshen 0,4 sm ko‘tarildi. "
  "Katta porshen qanday og‘irlikdagi yukni ko‘targan? Ishqalanish yo‘q.",
  "100*20/0.4", ["100*(20/0.4)**2", "100*0.4/20", "100*(20/0.4)**0.5"], "N",
  "Suyuqlik siqilmaydi: S₁h₁ = S₂h₂, demak yuzalar nisbati 20/0,4 = 50. "
  "Paskal qonuni bo‘yicha kuch ham 50 marta ortadi: 5000 N. "
  "Ish saqlanishi bilan tekshiramiz: 100·0,2 = 5000·0,004 = 20 J. "
  "Yuzalar nisbatini kvadratga ko‘tarish diametrlar nisbati bilan adashtirishdan kelib chiqadi.",
  "219–222", ["fzi_046", "fzi_034"])

M("Jo‘mrakdan tik pastga oqayotgan suv oqimining diametri jo‘mrak og‘zida 1 sm, tezligi 1 m/s. Og‘izdan 20 sm pastda "
  "oqim diametri qancha bo‘ladi? g = 10 m/s².",
  "1*(1/(1+2*10*0.2)**0.5)**0.5", ["1/(1+2*10*0.2)**0.5", "1", "1/(1+2*10*0.2)"], "sm",
  "Erkin tushayotgan suv tezlashadi: v² = v₀² + 2gh = 5, v ≈ 2,24 m/s. "
  "Uzluksizlik tenglamasi: S·v = const, yuza tezlikka teskari proporsional. "
  "Diametr yuzaning kvadrat ildiziga proporsional: d = 1·√(1/2,24) ≈ 0,67 sm. "
  "Diametrni tezlikka teskari proporsional deb olish (0,45 sm) — eng ko‘p uchraydigan xato.",
  "236–241", ["fzi_048", "fzi_023"])

M("Qirrasi 10 sm bo‘lgan alyuminiy kub dinamometrga osilgan va yarmigacha suvga botirilgan. Dinamometr ko‘rsatishini "
  "toping. Alyuminiy zichligi 2700 kg/m³, g = 10 m/s².",
  "2700*10*1e-3-1000*10*0.5e-3", ["2700*10*1e-3-1000*10*1e-3", "2700*10*1e-3", "2700*10*1e-3+1000*10*0.5e-3"], "N",
  "Kub og‘irligi 2700·10·10⁻³ = 27 N. "
  "Botgan hajm 0,5 dm³, Arximed kuchi 1000·10·0,5·10⁻³ = 5 N. "
  "Dinamometr 27 − 5 = 22 N ni ko‘rsatadi. "
  "17 N javobi kub to‘liq botgan deb olishdan kelib chiqadi.",
  "229–235", ["fzi_047", "fzi_020"])

M("Yer sirti yaqinida havo zichligi 1,29 kg/m³. Qancha balandlikka ko‘tarilganda atmosfera bosimi taxminan 1 mm sim. "
  "ust. (133 Pa) ga kamayadi? g = 10 m/s².",
  "133/(1.29*10)", ["133/(1.29*10)/10", "133/(1.29*10)*10", "133/10"], "m",
  "Kichik balandlikda havo zichligini o‘zgarmas deb olish mumkin: Δp = ρgΔh. "
  "Δh = 133/(1,29·10) ≈ 10,3 m. "
  "Bu natija bino balandligini barometr bilan o‘lchashga asos bo‘ladi. "
  "Simob zichligi bilan hisoblash butunlay boshqa kattalikni — simob ustunini beradi.",
  "223–228", ["fzi_045", "fzi_043"])

M("Idishga ikki aralashmaydigan suyuqlik quyilgan: ustda zichligi 800 kg/m³ bo‘lgan yog‘. Gidrostatik bosimning "
  "chuqurlikka bog‘liqlik grafigi berilgan. Pastki suyuqlik zichligini toping. g = 10 m/s².",
  "(10.4-3.2)*1000/(10*0.6)", ["10.4*1000/(10*1.0)", "800", "10.4*1000/(10*0.6)"], "kg/m³",
  "Grafikning sinish nuqtasi — suyuqliklar chegarasi: 0,4 m chuqurlikda 3,2 kPa (800·10·0,4). "
  "Pastki qatlamda bosim 0,6 m da 7,2 kPa ga ortadi, grafik qiyaligi ρg ga teng. "
  "ρ = 7200/(10·0,6) = 1200 kg/m³. "
  "Umumiy bosimni umumiy chuqurlikka bo‘lish (1040 kg/m³) o‘rtacha zichlikni beradi, pastki suyuqlik zichligini emas.",
  "213–218", ["fzi_043", "fzi_015"],
  rasm={"tur": "grafik", "x": "h, m", "y": "p, kPa", "x_min": 0, "x_max": 1.2, "y_min": 0, "y_max": 12,
        "qadam_x": 0.2, "qadam_y": 2, "chiziqlar": [{"nuqtalar": [[0, 0], [0.4, 3.2], [1.0, 10.4]], "nom": "p"}]})

yoz(5)
