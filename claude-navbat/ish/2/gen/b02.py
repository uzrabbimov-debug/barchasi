# -*- coding: utf-8 -*-
"""2-bo‘lim. DINAMIKA ASOSLARI — 30 ta MS+ masala."""
from umumiy import M, yoz, f

M("Gorizontal stol ustidagi 2 kg massali brusok blok orqali o‘tgan ip bilan osilib turgan 3 kg massali yukka bog‘langan. "
  "Brusok va stol orasidagi ishqalanish koeffitsiyenti 0,2. Ipning taranglik kuchini toping (g = 10 m/s², ip va blok vaznsiz).",
  "3*(10-(3*10-0.2*2*10)/5)", ["3*10", "3*10-0.2*2*10", "2*(3*10-0.2*2*10)/5"], "N",
  "Tizim tezlanishi a = (m₂g − μm₁g)/(m₁ + m₂) = (30 − 4)/5 = 5,2 m/s². "
  "Osilgan yuk uchun m₂g − T = m₂a, bundan T = 3·(10 − 5,2) = 14,4 N. "
  "30 N javobi tizim tezlanayotganini unutib, ipni yuk og‘irligiga teng deb olishdan kelib chiqadi. "
  "10,4 N esa brusokni tezlatuvchi kuchni ishqalanishsiz deb olishdir.",
  "131–138", ["fzi_029", "fzi_028"])

M("Qiyalik burchagi 30° bo‘lgan tekislik bo‘ylab brusokka yuqoriga 10 m/s tezlik berildi. Ishqalanish koeffitsiyenti 0,3. "
  "Brusok qancha vaqtdan keyin boshlang‘ich nuqtaga qaytib keladi? g = 10 m/s².",
  "10/(10*(0.5+0.3*cos(radians(30))))+(2*(100/(2*10*(0.5+0.3*cos(radians(30)))))/(10*(0.5-0.3*cos(radians(30)))))**0.5",
  ["2*10/(10*(0.5+0.3*cos(radians(30))))", "2*10/(10*0.5)", "(2*(100/(2*10*(0.5+0.3*cos(radians(30)))))/(10*(0.5-0.3*cos(radians(30)))))**0.5"], "s",
  "Ko‘tarilishda ishqalanish og‘irlik tashkil etuvchisiga qo‘shiladi: a₁ = g(sin α + μ cos α) ≈ 7,6 m/s², t₁ ≈ 1,32 s, yo‘l ≈ 6,58 m. "
  "Tushishda ishqalanish yo‘nalishi o‘zgaradi: a₂ = g(sin α − μ cos α) ≈ 2,4 m/s², t₂ = √(2s/a₂) ≈ 2,34 s. "
  "Jami ≈ 3,66 s. "
  "Ko‘tarilish va tushish vaqtini teng deb olish (2,63 s) — ishqalanish yo‘nalishi almashganini unutishdir.",
  "124–130", ["fzi_028", "fzi_029"])

M("Uzunligi 1 m bo‘lgan ipga osilgan sharcha gorizontal tekislikda aylana chizmoqda, ip vertikal bilan 60° burchak hosil "
  "qiladi (konus mayatnik). Aylanish davrini toping. g = 10 m/s².",
  "2*pi*(1*cos(radians(60))/10)**0.5", ["2*pi*(1/10)**0.5", "2*pi*(1*sin(radians(60))/10)**0.5", "2*pi*(1/(10*cos(radians(60))))**0.5"], "s",
  "Ip taranglik kuchi va og‘irlik kuchining teng ta’sir etuvchisi mg·tg α markazga intilma kuch vazifasini bajaradi. "
  "mg tg α = mω²L sin α dan ω² = g/(L cos α). "
  "Davr T = 2π√(L cos α/g) = 2π√0,05 ≈ 1,40 s. "
  "Matematik mayatnik davri formulasini qo‘llash (1,99 s) bu yerda noto‘g‘ri.",
  "98–102", ["fzi_029", "fzi_016"])

M("Radiusi 100 m bo‘lgan burilishda yo‘l gorizontga 15° burchak ostida qiya qilib qurilgan. Avtomobil qanday tezlik "
  "bilan harakatlansa, burilishda ishqalanish kuchi kerak bo‘lmaydi? g = 10 m/s².",
  "(10*100*tan(radians(15)))**0.5*3.6", ["(10*100)**0.5*3.6", "(10*100*tan(radians(15)))**0.5", "(10*100/tan(radians(15)))**0.5*3.6"], "km/soat",
  "Ishqalanishsiz holatda reaksiya kuchi va og‘irlik kuchining yig‘indisi markazga yo‘nalgan mg tg α ga teng bo‘ladi. "
  "mv²/R = mg tg α dan v = √(gR tg α) ≈ 16,4 m/s. "
  "Bu 16,4·3,6 ≈ 58,9 km/soat. "
  "16,4 km/soat javobi m/s ni km/soat ga o‘tkazmaslik xatosi.",
  "98–102", ["fzi_029", "fzi_027"])

M("Oyning Yer atrofida aylanish davri 27,3 sutka, orbita radiusi 3,84·10⁵ km. Shu ma’lumotlar asosida Yer massasini "
  "baholang. G = 6,67·10⁻¹¹ N·m²/kg².",
  "4*pi**2*(3.84e8)**3/(6.67e-11*(27.3*86400)**2)", ["(3.84e8)**3/(6.67e-11*(27.3*86400)**2)", "2*pi*(3.84e8)**3/(6.67e-11*(27.3*86400)**2)", "4*pi**2*(3.84e8)**3/(6.67e-11*(27.3*24)**2)/1e6"], "kg",
  "Oyni Yer tortish kuchi markazga intilma tezlanish bilan aylantiradi: GM/r² = 4π²r/T². "
  "Bundan M = 4π²r³/(GT²); r = 3,84·10⁸ m, T = 27,3·86 400 s qo‘yilsa, M ≈ 6,0·10²⁴ kg. "
  "4π² ko‘paytuvchisini tushirib qoldirish natijani taxminan 40 marta kamaytiradi. "
  "Birliklarni XBS ga o‘tkazmaslik ham qo‘pol xatoga olib keladi.",
  "85–91", ["fzi_018", "fzi_026"])

M("Massasi 60 kg bo‘lgan odam yuqoriga 4 m/s tezlik bilan ko‘tarilayotgan liftda tarozida turibdi. Lift tekis sekinlana "
  "boshlagach, tarozi 480 N ni ko‘rsatdi. Lift to‘xtaguncha yana qancha masofa o‘tadi? g = 10 m/s².",
  "4**2/(2*(10-480/60))", ["4**2/(10-480/60)", "4**2/(2*10)", "4**2/(2*480/60)"], "m",
  "Odam vazni P = m(g − a) = 480 N, bundan tezlanish a = 2 m/s² pastga yo‘nalgan. "
  "Yuqoriga harakatda bu sekinlanish: to‘xtash yo‘li v²/(2a) = 16/4 = 4 m. "
  "Formulada 2 ni unutish 8 m beradi. "
  "0,8 m javobi tezlanishni g ga teng deb olishdan kelib chiqadi.",
  "117–123", ["fzi_021", "fzi_016"])

M("Avtomobil radiusi 90 m bo‘lgan qavariq ko‘prik ustidan o‘tmoqda. Avtomobil qanday tezlikda bo‘lsa, ko‘prikning eng "
  "yuqori nuqtasida uning ko‘prikka bosim kuchi tinch turgandagidan 4 marta kichik bo‘ladi? g = 10 m/s².",
  "(0.75*10*90)**0.5*3.6", ["(10*90)**0.5*3.6", "(0.25*10*90)**0.5*3.6", "(1.25*10*90)**0.5*3.6"], "km/soat",
  "Eng yuqori nuqtada N = m(g − v²/R). "
  "N = mg/4 shartidan v² = 0,75gR = 675 m²/s², v ≈ 26 m/s ≈ 93,5 km/soat. "
  "√(gR) — to‘liq vaznsizlik tezligi (108 km/soat). "
  "√(1,25gR) botiq ko‘prik uchun ishorani almashtirib yuborishdan chiqadi.",
  "117–123", ["fzi_022", "fzi_021"])

M("Bikrliklari 200 N/m va 300 N/m bo‘lgan ikki prujina ketma-ket ulanib, ularga 3 kg massali yuk osildi. Tizimning "
  "umumiy cho‘zilishini toping. g = 10 m/s².",
  "3*10*(1/200+1/300)*100", ["3*10/(200+300)*100", "3*10/200*100", "3*10/300*100"], "sm",
  "Ketma-ket ulanganda ikkala prujinada bir xil kuch 30 N ta’sir qiladi. "
  "Cho‘zilishlar 30/200 = 15 sm va 30/300 = 10 sm, yig‘indisi 25 sm. "
  "Bikrliklarni qo‘shish (6 sm) parallel ulash formulasidir. "
  "Ketma-ket ulashda umumiy bikrlik har bir prujinanikidan kichik bo‘ladi.",
  "103–109", "fzi_020")

M("Bikrligi 400 N/m bo‘lgan prujina uzunliklari 1 : 3 nisbatda bo‘ladigan ikki bo‘lakka kesildi va bo‘laklar parallel "
  "ulandi. Hosil bo‘lgan tizim bikrligini toping.",
  "400*4+400*4/3", ["400", "2*400", "400/4"], "N/m",
  "Prujina bikrligi uzunlikka teskari proporsional: 1/4 qismning bikrligi 1600 N/m, 3/4 qismniki 533 N/m. "
  "Parallel ulashda bikrliklar qo‘shiladi: 1600 + 533 ≈ 2130 N/m. "
  "«Kesish bikrlikni o‘zgartirmaydi» degan fikr 400 yoki 800 N/m javobiga olib keladi. "
  "Aslida kalta prujina bir xil kuchda kamroq cho‘ziladi.",
  "103–109", "fzi_020")

M("Gorizontal polda turgan 10 kg massali yashikni siljitish kerak; ishqalanish koeffitsiyenti 0,5. Kuchni gorizontga "
  "burchak ostida qo‘yish mumkin. Yashikni siljitish uchun eng kichik kuch qancha? g = 10 m/s².",
  "0.5*10*10/(1+0.5**2)**0.5", ["0.5*10*10", "0.5*10*10*(1+0.5**2)**0.5", "0.5*10*10*cos(atan(0.5))**2"], "N",
  "F burchak α ostida yuqoriga qo‘yilsa, F cos α = μ(mg − F sin α), ya’ni F = μmg/(cos α + μ sin α). "
  "Maxraj tg α = μ bo‘lganda eng katta qiymati √(1 + μ²) ga erishadi. "
  "Demak F_min = 50/√1,25 ≈ 44,7 N. "
  "Gorizontal tortish 50 N talab qiladi — u eng kichik kuch emas.",
  "110–116", ["fzi_027", "fzi_029"])

M("Silliq polda 3 kg massali taxta, uning ustida 1 kg massali brusok yotibdi; brusok va taxta orasidagi ishqalanish "
  "koeffitsiyenti 0,4. Brusokka gorizontal kuch qo‘yildi. Brusok taxtaga nisbatan sirpanmasligi uchun kuch ko‘pi bilan "
  "qancha bo‘lishi mumkin? g = 10 m/s².",
  "0.4*1*10*(3+1)/3", ["0.4*1*10", "0.4*(1+3)*10", "0.4*1*10*3/(3+1)"], "N",
  "Taxtani faqat ishqalanish kuchi tezlatadi, uning eng katta qiymati μmg = 4 N, demak a_max = 4/3 m/s². "
  "Butun tizim shu tezlanish bilan harakatlanishi uchun F = (M + m)a_max = 4·4/3 ≈ 5,33 N. "
  "4 N javobi taxtaning ham tezlanishi kerakligini unutishdir. "
  "16 N kuch taxtaga qo‘yilgan holat uchun to‘g‘ri bo‘lardi.",
  "110–116", ["fzi_027", "fzi_017", "fzi_029"])

M("Yer va Oy markazlari orasidagi masofa 3,84·10⁵ km, Yer massasi Oy massasidan 81 marta katta. Yer markazidan qanday "
  "masofada jismga ta’sir etuvchi Yer va Oyning tortish kuchlari tenglashadi?",
  "3.84e5*9/10", ["3.84e5*81/82", "3.84e5/2", "3.84e5/10"], "km",
  "GM/x² = G(M/81)/(d − x)² tenglikdan (d − x)/x = 1/9. "
  "Demak x = 0,9d ≈ 3,46·10⁵ km. "
  "Massalar nisbatini masofalar nisbatiga to‘g‘ridan to‘g‘ri tenglash (81/82 ulush) kuchning masofa kvadratiga teskari bog‘liqligini unutishdir. "
  "3,84·10⁴ km — shu nuqtaning Yerdan emas, Oy markazidan masofasi.",
  "85–91", "fzi_018")

M("Yer sirtidan qanday balandlikda erkin tushish tezlanishi sirtdagidan 19 % kichik bo‘ladi? Yer radiusi 6400 km.",
  "6400/9", ["6400*0.19", "6400*0.19/2", "6400*(1/0.81-1)"], "km",
  "g ∝ 1/(R + h)², demak (R/(R + h))² = 0,81 va R/(R + h) = 0,9. "
  "Bundan h = R/9 ≈ 711 km. "
  "Kamayishni balandlikka proporsional deb olish 1216 km beradi. "
  "1501 km esa ildiz chiqarishni unutish xatosi.",
  "85–91", "fzi_019")

M("Yerni bir jinsli shar deb hisoblang (radiusi 6400 km). Qanday chuqurlikda erkin tushish tezlanishi Yer sirtidan "
  "6400 km balandlikdagi bilan bir xil bo‘ladi?",
  "6400*3/4", ["6400", "6400/2", "6400/4"], "km",
  "Balandlik h = R bo‘lganda g₁ = g/4. "
  "Bir jinsli shar ichida g chuqurlik bilan chiziqli kamayadi: g(1 − d/R). "
  "g(1 − d/R) = g/4 dan d = 3R/4 = 4800 km. "
  "Ichkarida ham g ni masofa kvadratiga teskari deb olish noto‘g‘ri — ichki qatlamlar tortmaydi.",
  "85–91", "fzi_019")

M("5 m balandlikdan to‘p 4 m uzoqlikdagi vertikal devorga qarab gorizontal yo‘nalishda 10 m/s tezlik bilan otildi. "
  "Devordan elastik qaytgan to‘p yerga devordan qancha masofada tushadi? g = 10 m/s².",
  "10*(2*5/10)**0.5-4", ["10*(2*5/10)**0.5", "4", "10*(2*5/10)**0.5-2*4"], "m",
  "Elastik urilishda tezlikning gorizontal tashkil etuvchisi teskarisiga almashadi, tik tashkil etuvchisi o‘zgarmaydi. "
  "Shuning uchun tushish vaqti devorsiz holdagidek: t = √(2h/g) = 1 s. "
  "Gorizontal bo‘yicha jami 10 m yo‘l bosiladi, 4 m devorgacha, 6 m qaytishda. "
  "Demak to‘p devordan 6 m uzoqlikka tushadi; 10 m javobi devorni hisobga olmaydi.",
  "52–56", "fzi_024")

M("Bitta nuqtadan ikki tosh bir xil 20 m/s tezlik bilan gorizontga 30° va 60° burchak ostida otildi. Ular bir joyga "
  "tushadi. Toshlarning yerga tushish vaqtlari farqini toping. g = 10 m/s².",
  "2*20*(sin(radians(60))-sin(radians(30)))/10", ["0", "2*20*sin(radians(60))/10", "4*20*(sin(radians(60))-sin(radians(30)))/10"], "s",
  "Uchish uzoqligi sin 2α ga bog‘liq bo‘lgani uchun 30° va 60° da masofa bir xil. "
  "Uchish vaqti esa t = 2v₀ sin α/g: 2 s va 3,46 s. "
  "Farq ≈ 1,46 s. "
  "«Masofa teng — vaqt ham teng» degan xulosa noto‘g‘ri: tik otilgan tosh balandroq ko‘tariladi.",
  "57–62", "fzi_025")

M("Sayyora radiusi Yernikidan 2 marta katta, o‘rtacha zichligi esa Yernikiga teng. Sayyora uchun birinchi kosmik "
  "tezlikni toping (Yer uchun 7,9 km/s).",
  "7.9*2", ["7.9", "7.9*2**0.5", "7.9*4"], "km/s",
  "Birinchi kosmik tezlik v = √(GM/R), massa esa M = ρ·(4/3)πR³. "
  "Demak v = R√(4πGρ/3), ya’ni zichlik bir xil bo‘lsa, v radiusga proporsional. "
  "Radius 2 marta katta — tezlik 15,8 km/s. "
  "√2 marta oshadi degan javob massaning ham o‘zgarishini hisobga olmaydi.",
  "92–97", ["fzi_026", "fzi_018"])

M("Sun’iy yo‘ldosh Yer sirtidan Yer radiusiga teng balandlikda doiraviy orbita bo‘ylab aylanmoqda. Uning aylanish davrini "
  "toping (R = 6400 km, g = 10 m/s²).",
  "2*pi*(6.4e6/10)**0.5*2**1.5/3600", ["2*pi*(6.4e6/10)**0.5/3600", "2*pi*(6.4e6/10)**0.5*2/3600", "2*pi*(6.4e6/10)**0.5*4/3600"], "soat",
  "Sirt yonidagi orbita davri T₀ = 2π√(R/g) ≈ 5030 s ≈ 1,4 soat. "
  "Kepler qonuniga ko‘ra T ∝ r^(3/2); radius 2R bo‘lsa, davr 2√2 marta oshadi. "
  "T ≈ 1,4·2,83 ≈ 3,95 soat. "
  "Davrni radiusga proporsional deb olish 2,8 soat beradi.",
  "92–97", "fzi_026")

M("Gorizontal sirtda bir-biriga tegib turgan 1 kg va 2 kg massali ikki brusokdan birinchisiga 12 N gorizontal kuch "
  "qo‘yildi. Har ikki brusok uchun ishqalanish koeffitsiyenti 0,2. Brusoklarning o‘zaro ta’sir kuchini toping. g = 10 m/s².",
  "12*2/3", ["12", "(12-0.2*3*10)*2/3", "12-(12-0.2*3*10)/3*1"], "N",
  "Tezlanish a = (12 − 0,2·30)/3 = 2 m/s². "
  "Ikkinchi brusok uchun N − μm₂g = m₂a, bundan N = 4 + 4 = 8 N. "
  "Koeffitsiyentlar bir xil bo‘lsa, javob ishqalanishsiz holdagidek F·m₂/(m₁ + m₂) bo‘ladi. "
  "Nyutonning uchinchi qonuniga ko‘ra birinchi brusokka ham 8 N teskari kuch ta’sir qiladi.",
  "81–84", ["fzi_017", "fzi_016"])

M("Silliq gorizontal sirtda yotgan bir jinsli arqonning bir uchidan 20 N gorizontal kuch bilan tortishmoqda. Kuch "
  "qo‘yilgan uchdan arqon uzunligining to‘rtdan bir qismi uzoqlikdagi kesimda taranglik kuchi qancha?",
  "20*3/4", ["20", "20/4", "20/2"], "N",
  "Arqonning barcha qismlari bir xil a = F/m tezlanish bilan harakatlanadi. "
  "Kesimdan orqadagi bo‘lak massasi 3m/4, uni shu kesimdagi taranglik tezlatadi: T = (3m/4)·a = 3F/4 = 15 N. "
  "Taranglikni hamma joyda F ga teng deb olish faqat vaznsiz arqonga to‘g‘ri keladi. "
  "5 N — kuch qo‘yilgan uchdagi bo‘lakni tezlatuvchi kuchlar farqi.",
  "75–80", "fzi_016")

M("Qo‘zg‘almas blokdan o‘tgan ipning bir uchiga 4 kg massali yuk osilgan, ikkinchi uchi esa 4 kg massali yuk osilgan "
  "ko‘char blokni ushlab turadi (ipning ikkinchi uchi shiftga mahkamlangan). Birinchi yukning tezlanishini toping. "
  "g = 10 m/s², bloklar va iplar vaznsiz.",
  "(4*10-4*10/2)/(4+4/4)", ["0", "(4*10-4*10/2)/(4+4/4)/2", "(4*10-4*10/2)/4"], "m/s²",
  "Ko‘char blok qo‘zg‘almas blokdagi yukka nisbatan ikki marta sekin harakatlanadi: a₂ = a₁/2. "
  "Tenglamalar: m₁g − T = m₁a₁ va 2T − m₂g = m₂a₁/2. "
  "Ularni yechsak a₁ = (m₁ − m₂/2)g/(m₁ + m₂/4) = 20/5 = 4 m/s². "
  "Massalar teng bo‘lgani uchun muvozanat deb o‘ylash (0) ko‘char blokning kuchni ikki baravar oshirishini unutishdir.",
  "131–138", ["fzi_029", "fzi_016"])

M("Avtomobil radiusi 50 m bo‘lgan gorizontal burilishda 3 m/s² urinma tezlanish bilan tezlanmoqda. Shinalar va yo‘l "
  "orasidagi ishqalanish koeffitsiyenti 0,5. Avtomobil sirpanib ketmasdan erisha oladigan eng katta tezlik qancha? g = 10 m/s².",
  "(((0.5*10)**2-3**2)**0.5*50)**0.5", ["(0.5*10*50)**0.5", "((0.5*10-3)*50)**0.5", "((0.5*10+3)*50)**0.5"], "m/s",
  "Ishqalanish kuchi ham urinma, ham normal tezlanishni ta’minlaydi: √(aₙ² + aₜ²) ≤ μg = 5 m/s². "
  "aₜ = 3 m/s² bo‘lsa, aₙ ≤ 4 m/s², ya’ni v² ≤ aₙR = 200 m²/s². "
  "Demak v_max = √200 ≈ 14,1 m/s. "
  "Urinma tezlanishni hisobga olmaslik 15,8 m/s beradi — bunda avtomobil sirpanib ketadi.",
  "110–116", ["fzi_028", "fzi_029"])

M("Yerning o‘z o‘qi atrofida aylanish davri qancha bo‘lganda ekvatordagi jismlar vaznsiz bo‘lib qolar edi? "
  "R = 6400 km, g = 10 m/s².",
  "2*pi*(6.4e6/10)**0.5/60", ["2*pi*(6.4e6/10)**0.5/60/2", "2*pi*(6.4e6/10)**0.5/60*2", "(6.4e6/10)**0.5/60"], "min",
  "Ekvatorda vazn P = m(g − ω²R); vaznsizlik uchun ω²R = g. "
  "Davr T = 2π√(R/g) = 2π·800 ≈ 5030 s ≈ 83,8 min. "
  "Bu sirt yonidagi sun’iy yo‘ldosh davriga teng — ekvatordagi jism «orbitada» bo‘lib qoladi. "
  "13,3 min javobi 2π ko‘paytuvchisini unutishdan kelib chiqadi.",
  "117–123", ["fzi_022", "fzi_026"])

M("Tinch turgan 2 kg massali jismga gorizontal kuch ta’sir qila boshladi; kuchning vaqtga bog‘liqlik grafigi berilgan. "
  "Ishqalanish yo‘q. Jismning 0–9 s davomidagi ko‘chishini toping.",
  "0.5*2*3**2+6*2+(6+2)/2*4", ["0.5*2*3**2+6*2+6*4", "0.5*2*3**2+6*2", "0.5*2*3**2+6*2+(6+2)/2*4-8"], "m",
  "0–3 s: a = 2 m/s², tezlik 6 m/s gacha oshadi, ko‘chish 9 m. "
  "3–5 s: kuch yo‘q, jism 6 m/s tezlik bilan tekis harakatlanib 12 m o‘tadi (Nyutonning birinchi qonuni). "
  "5–9 s: a = −1 m/s², tezlik 2 m/s gacha kamayadi, ko‘chish (6 + 2)/2·4 = 16 m. "
  "Jami 37 m; kuch yo‘q oraliqda jism to‘xtaydi deb o‘ylash qo‘pol xato.",
  "75–80", ["fzi_016", "fzi_014"],
  rasm={"tur": "grafik", "x": "t, s", "y": "F, N", "x_min": 0, "x_max": 9, "y_min": -3, "y_max": 5,
        "qadam_x": 1, "qadam_y": 1, "chiziqlar": [{"nuqtalar": [[0, 4], [3, 4], [3, 0], [5, 0], [5, -2], [9, -2]], "nom": "F"}]})

M("Qiyalik burchagi 30° bo‘lgan tekislikda 10 kg massali yukni gorizontal kuch bilan tekis yuqoriga surish kerak. "
  "Ishqalanish koeffitsiyenti 0,2. Bu kuch qancha bo‘lishi kerak? g = 10 m/s².",
  "100*(0.5+0.2*cos(radians(30)))/(cos(radians(30))-0.2*0.5)", ["100*(0.5+0.2*cos(radians(30)))", "100*tan(radians(30))", "100"], "N",
  "Gorizontal kuchning qiyalik bo‘ylab tashkil etuvchisi F cos α, tekislikka bosuvchi tashkil etuvchisi F sin α. "
  "Normal bosim N = mg cos α + F sin α, shuning uchun F cos α = mg sin α + μ(mg cos α + F sin α). "
  "Bundan F = mg(sin α + μ cos α)/(cos α − μ sin α) ≈ 87,9 N. "
  "67,3 N — kuch qiyalik bo‘ylab qo‘yilgandagi qiymat; gorizontal kuch ishqalanishni ham oshiradi.",
  "124–130", ["fzi_028", "fzi_029"])

M("Sayyora radiusi Yernikidan 2 marta kichik, massasi esa 8 marta kichik. Shu sayyorada jism tik yuqoriga 20 m/s "
  "tezlik bilan otildi. Jism qanday balandlikka ko‘tariladi? Yerda g = 10 m/s².",
  "20**2/(2*10*(1/8)/(1/2)**2)", ["20**2/(2*10)", "20**2/(2*10/8)", "20**2/(2*10*(1/8)/(1/2))"], "m",
  "g = GM/R² bo‘lgani uchun sayyorada g₁ = 10·(1/8)/(1/4) = 5 m/s². "
  "Ko‘tarilish balandligi h = v₀²/(2g₁) = 400/10 = 40 m. "
  "Radius kvadratini emas, radiusning o‘zini olish 80 m beradi. "
  "20 m — Yerdagi javob.",
  "85–91", ["fzi_018", "fzi_023"])

M("Gorizontal 4 m/s² tezlanish bilan harakatlanayotgan vagon shiftiga bikrligi 100 N/m bo‘lgan prujina orqali 0,5 kg "
  "massali yuk osilgan; yuk vagonga nisbatan tinch. Prujina cho‘zilishini toping. g = 10 m/s².",
  "0.5*(10**2+4**2)**0.5/100*100", ["0.5*10/100*100", "0.5*(10+4)/100*100", "0.5*4/100*100"], "sm",
  "Yuk vagon bilan birga a tezlanish oladi, shuning uchun prujina kuchi og‘irlikni ham muvozanatlashi, ham ma’lum gorizontal tezlanish berishi kerak. "
  "F = m√(g² + a²) = 0,5·10,77 ≈ 5,39 N. "
  "Cho‘zilish x = F/k ≈ 5,4 sm, prujina esa vertikaldan og‘adi. "
  "Tezlanishlarni arifmetik qo‘shish (7 sm) vektor tabiatni e’tiborsiz qoldiradi.",
  "103–109", ["fzi_020", "fzi_016"])

M("Oltin va kumush qotishmasidan yasalgan buyumning massasi 400 g, zichligi 14 g/sm³. Oltin zichligi 19,3 g/sm³, "
  "kumushniki 10,5 g/sm³. Buyumdagi oltin massasini toping (qotishmada hajm o‘zgarmaydi).",
  "(400/10.5-400/14)/(1/10.5-1/19.3)", ["400/2", "400*(14-10.5)/(19.3-10.5)", "400-(400/10.5-400/14)/(1/10.5-1/19.3)"], "g",
  "Umumiy hajm V = 400/14 ≈ 28,57 sm³ va m_o/19,3 + (400 − m_o)/10,5 = V. "
  "Bu tenglamadan m_o ≈ 219 g. "
  "(14 − 10,5)/(19,3 − 10,5) ≈ 0,4 — oltinning hajm ulushi, massa ulushi emas; uni 400 g ga ko‘paytirish 159 g beradi. "
  "181 g — kumush massasi.",
  "63–69", "fzi_015")

M("Sayyora o‘z o‘qi atrofida 4 soatda bir marta aylanadi. Uning ekvatorida jismlar og‘irligi qutbdagidan 2 marta kichik. "
  "Sayyoraning o‘rtacha zichligini toping. G = 6,67·10⁻¹¹ N·m²/kg².",
  "6*pi/(6.67e-11*(4*3600)**2)", ["3*pi/(6.67e-11*(4*3600)**2)", "12*pi/(6.67e-11*(4*3600)**2)", "pi/(6.67e-11*(4*3600)**2)"], "kg/m³",
  "Ekvatorda P = m(g − ω²R), shart bo‘yicha ω²R = g/2. "
  "Bir jinsli shar uchun g = (4/3)πGρR, bundan ω² = (2/3)πGρ va ρ = 6π/(GT²). "
  "T = 14 400 s qo‘yilsa, ρ ≈ 1360 kg/m³. "
  "3π/(GT²) formulasi to‘liq vaznsizlik holatiga tegishli, bu yerda og‘irlik faqat yarmiga kamaygan.",
  "117–123", ["fzi_022", "fzi_018", "fzi_015"])

M("Gorizontal yo‘nalishda 10 m/s tezlik bilan otilgan sharcha qiyalik burchagi 30° bo‘lgan tekislikka perpendikulyar "
  "urildi. Sharcha qancha vaqt uchgan? g = 10 m/s².",
  "10*tan(radians(60))/10", ["10*tan(radians(30))/10", "2*10*tan(radians(30))/10", "1"], "s",
  "Tezlik qiyalikka perpendikulyar bo‘lishi uchun u gorizont bilan 90° − 30° = 60° burchak hosil qilishi kerak. "
  "Demak v_y = v₀ tg 60° ≈ 17,3 m/s va t = v_y/g ≈ 1,73 s. "
  "1,15 s — qiyalik cho‘qqisidan otilib, qiyalikka tushish vaqti; bu boshqa shart. "
  "0,58 s javobi burchakni noto‘g‘ri tanlashdan kelib chiqadi.",
  "52–56", "fzi_024")

yoz(2)
