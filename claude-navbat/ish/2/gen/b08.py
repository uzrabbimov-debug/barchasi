# -*- coding: utf-8 -*-
"""8-bo‘lim. TERMODINAMIKA ASOSLARI — 30 ta MS+ masala."""
from umumiy import M, yoz, f

PCT = lambda x: f(x, 3) + " %"
R = 8.31

M("Bir atomli ideal gazga o‘zgarmas bosimda 500 J issiqlik berildi. Gaz qancha ish bajardi?",
  "500*2/5", ["500", "500*3/5", "500*2/3"], "J",
  "Izobarik jarayonda Q = (5/2)νRΔT, ish esa A = νRΔT. "
  "Demak issiqlikning 2/5 qismi ishga ketadi: A = 200 J, qolgan 300 J ichki energiyani oshiradi. "
  "300 J — ichki energiya o‘zgarishi, ish emas. "
  "Ikki atomli gazda bu ulush 2/7 bo‘lardi.",
  "368–373", ["fzi_074", "fzi_072"])

M("Ikki atomli ideal gazga o‘zgarmas bosimda 700 J issiqlik berildi. Gaz ichki energiyasi qanchaga ortdi?",
  "700*5/7", ["700*3/5", "700*2/7", "700"], "J",
  "Ikki atomli gaz uchun ΔU = (5/2)νRΔT, Q_p = (7/2)νRΔT. "
  "ΔU/Q = 5/7, demak ΔU = 500 J, ish esa 200 J. "
  "420 J — bir atomli gaz formulasini qo‘llash xatosi. "
  "Izoxorik jarayonda esa butun issiqlik ichki energiyaga ketardi.",
  "368–373", ["fzi_074", "fzi_071"])

M("Ideal gaz p–V diagrammada ko‘rsatilgan sikl bo‘yicha ishlaydi. Bir siklda gaz bajargan foydali ishni toping.",
  "2e5*2e-3", ["3e5*2e-3", "1e5*2e-3", "3e5*2e-3*2"], "J",
  "Yopiq siklda gazning foydali ishi p–V diagrammadagi sikl yuzasiga teng. "
  "To‘g‘ri to‘rtburchak tomonlari: Δp = 2·10⁵ Pa, ΔV = 2 l = 2·10⁻³ m³. "
  "A = 2·10⁵·2·10⁻³ = 400 J. "
  "600 J — faqat kengayish ishi; siqilishda gaz ustida bajarilgan 200 J ni ayirish kerak.",
  "352–357", ["fzi_072", "fzi_076"],
  rasm={"tur": "grafik", "x": "V, l", "y": "p, 10⁵ Pa", "x_min": 0, "x_max": 4, "y_min": 0, "y_max": 4,
        "qadam_x": 1, "qadam_y": 1, "chiziqlar": [{"nuqtalar": [[1, 1], [1, 3], [3, 3], [3, 1], [1, 1]], "nom": "sikl"}]})

M("Bir atomli ideal gaz quyidagi sikl bo‘yicha ishlaydi: (1 l; 10⁵ Pa) holatdan izoxorik ravishda 3·10⁵ Pa gacha, so‘ng "
  "izobarik ravishda 3 l gacha, keyin izoxorik ravishda 10⁵ Pa gacha va izobarik ravishda boshlang‘ich holatga. Siklning FIK ini toping.",
  "400/(1.5*1e-3*2e5+2.5*3e5*2e-3)*100", ["(1-1/9)*100", "400/(2.5*3e5*2e-3)*100", "1/9*100"], "%",
  "Sikl ishi A = Δp·ΔV = 2·10⁵·2·10⁻³ = 400 J. "
  "Gaz issiqlikni izoxorik qizishda (3/2)VΔp = 300 J va izobarik kengayishda (5/2)pΔV = 1500 J oladi, jami 1800 J. "
  "η = 400/1800 ≈ 22,2 %. "
  "88,9 % — eng yuqori va eng past temperaturalar uchun Karno FIK i, bu sikl undan ancha kam samarali.",
  "379–383", ["fzi_076", "fzi_074"], yoz=PCT)

M("2 mol bir atomli ideal gaz adiabatik kengayib, 50 K ga sovidi. Gaz qancha ish bajardi? R = 8,31 J/(mol·K).",
  "1.5*2*8.31*50", ["2*8.31*50", "2.5*2*8.31*50", "0"], "J",
  "Adiabatik jarayonda Q = 0, shuning uchun A = −ΔU = (3/2)νRΔT. "
  "A = 1,5·2·8,31·50 ≈ 1250 J. "
  "Issiqlik berilmagani uchun ish nolga teng degan fikr birinchi qonunni noto‘g‘ri qo‘llashdir. "
  "νRΔT (831 J) izobarik jarayon ishi formulasi.",
  "374–378", ["fzi_075", "fzi_071"])

M("Ideal issiqlik mashinasida isitkich temperaturasi 527 °C, sovitkichniki 27 °C. Mashinaning eng katta FIK i qancha?",
  "(1-300/800)*100", ["(1-27/527)*100", "300/800*100", "50"], "%",
  "Karno FIK i absolyut temperaturalar bilan hisoblanadi: T₁ = 800 K, T₂ = 300 K. "
  "η = 1 − 300/800 = 0,625 = 62,5 %. "
  "Selsiy temperaturalarini qo‘yish 94,9 % degan mumkin bo‘lmagan natija beradi. "
  "37,5 % — sovitkichga beriladigan issiqlik ulushi.",
  "384–390", ["fzi_076", "fzi_075"], yoz=PCT)

M("Ideal issiqlik mashinasining sovitkich temperaturasi 300 K, FIK i 25 %. Sovitkich temperaturasi o‘zgarmagan holda FIK "
  "40 % bo‘lishi uchun isitkich temperaturasini qanchaga oshirish kerak?",
  "300/0.6-300/0.75", ["300/0.75*0.4/0.25-300/0.75", "300/0.75*0.15", "300/0.6"], "K",
  "η = 1 − T₂/T₁ dan T₁ = T₂/(1 − η). "
  "25 % da T₁ = 400 K, 40 % da T₁ = 500 K, demak 100 K ga oshirish kerak. "
  "FIK ni T₁ ga proporsional deb olish 240 K degan xato javob beradi. "
  "500 K — yangi temperaturaning o‘zi, o‘zgarishi emas.",
  "384–390", ["fzi_076", "fzi_075"])

M("200 g suvi bo‘lgan 30 °C li idishga −10 °C temperaturali 100 g muz solindi. Qancha muz eriydi? Suvning solishtirma "
  "issiqlik sig‘imi 4200 J/(kg·K), muzniki 2100 J/(kg·K), muzning solishtirma erish issiqligi 330 kJ/kg. Idish issiqlik sig‘imini hisobga olmang.",
  "(0.2*4200*30-0.1*2100*10)/330000*1000", ["100", "0.2*4200*30/330000*1000", "50"], "g",
  "Suv 0 °C gacha sovib 0,2·4200·30 = 25 200 J beradi. "
  "Muzni 0 °C gacha isitishga 0,1·2100·10 = 2100 J ketadi, erishga 23 100 J qoladi. "
  "Eriydigan muz 23 100/330 000 = 0,07 kg = 70 g, oxirgi temperatura 0 °C. "
  "Butun muz eriydi deb o‘ylash (100 g) uchun 33 000 J kerak edi — suv bunchalik issiqlik bera olmaydi.",
  "391–396", ["fzi_073"])

M("20 °C temperaturali 500 g suvga 100 °C li 10 g suv bug‘i kiritildi. Qaror topgan temperaturani toping. Suvning "
  "bug‘lanish issiqligi 2,3 MJ/kg, solishtirma issiqlik sig‘imi 4200 J/(kg·K).",
  "(0.01*2.3e6+0.01*4200*100+0.5*4200*20)/(0.51*4200)", ["(0.01*4200*100+0.5*4200*20)/(0.51*4200)", "(0.01*2.3e6+0.5*4200*20)/(0.5*4200)", "60"], "°C",
  "Bug‘ kondensatlanib 23 000 J, so‘ng hosil bo‘lgan suv 100 °C dan t gacha sovib 42(100 − t) J beradi. "
  "Sovuq suv 2100(t − 20) J oladi: 23 000 + 4200 − 42t = 2100t − 42 000. "
  "t ≈ 32,3 °C. "
  "Kondensatsiya issiqligini unutish (21,6 °C) bug‘ning asosiy issiqlik manbaini tashlab yuboradi.",
  "402–406", ["fzi_073"], yoz=lambda x: f(x, 3) + " °C")

M("Gazni siqishda tashqi kuchlar 500 J ish bajardi, gaz esa atrofga 200 J issiqlik berdi. Gaz ichki energiyasi qanday "
  "o‘zgardi?",
  "500-200", ["500+200", "200-500", "-500-200"], "J",
  "Termodinamikaning birinchi qonuni: ΔU = Q + A_tashqi. "
  "Q = −200 J (gaz issiqlik bergan), A_tashqi = +500 J. "
  "ΔU = −200 + 500 = +300 J — ichki energiya ortadi, gaz qiziydi. "
  "Ishoralar qoidasini adashtirish 700 J yoki −300 J degan xato javoblarga olib keladi.",
  "363–367", ["fzi_074"], yoz=lambda x: f"ΔU = {'+' if x > 0 else ''}{f(x, 3)} J")

M("Hajmi 2 l bo‘lgan idishdagi bir atomli ideal gaz bosimi 10⁵ Pa. Gazning ichki energiyasini toping.",
  "1.5*1e5*2e-3", ["1e5*2e-3", "2.5*1e5*2e-3", "3*1e5*2e-3"], "J",
  "Bir atomli ideal gaz ichki energiyasi U = (3/2)νRT = (3/2)pV. "
  "U = 1,5·10⁵·2·10⁻³ = 300 J. "
  "500 J — ikki atomli gaz uchun qiymat. "
  "Ichki energiyani topish uchun temperatura va modda miqdorini alohida bilish shart emas.",
  "346–351", ["fzi_071"])

M("Issiqlik o‘tkazmaydigan ikki idishda bir xil bir atomli ideal gaz bor: birinchisida 2 l hajmda 10⁵ Pa, ikkinchisida "
  "1 l hajmda 3·10⁵ Pa. Idishlar ingichka nay bilan tutashtirildi. Qaror topgan bosimni toping.",
  "(1e5*2+3e5*1)/(2+1)/1e5", ["(1e5+3e5)/2/1e5", "(1e5*1+3e5*2)/3/1e5", "(1e5*2+3e5*1)/1e5"], "·10⁵ Pa",
  "Tizim yopiq va issiqlik o‘tkazmaydi, ish bajarilmaydi — ichki energiya saqlanadi: (3/2)(p₁V₁ + p₂V₂) = (3/2)p(V₁ + V₂). "
  "p = (2 + 3)/3·10⁵ ≈ 1,67·10⁵ Pa. "
  "Bosimlarning oddiy o‘rtachasi (2·10⁵ Pa) hajmlar turlicha ekanini hisobga olmaydi. "
  "Gazlar temperaturasi turlicha bo‘lsa ham, bu natija o‘rinli.",
  "346–351", ["fzi_071", "fzi_061"], yoz=lambda x: f(x, 3) + "·10⁵ Pa")

M("2 mol ideal gaz o‘zgarmas bosimda 100 K ga qizdirildi. Gaz qancha ish bajardi? R = 8,31 J/(mol·K).",
  "2*8.31*100", ["1.5*2*8.31*100", "2.5*2*8.31*100", "8.31*100"], "J",
  "Izobarik jarayonda A = pΔV = νRΔT. "
  "A = 2·8,31·100 = 1662 J. "
  "Bu natija gaz bir atomli yoki ko‘p atomli ekaniga bog‘liq emas. "
  "2493 J — bir atomli gaz ichki energiyasining o‘zgarishi, ish emas.",
  "352–357", ["fzi_072"])

M("Ideal gaz p–V diagrammada ko‘rsatilgan to‘g‘ri chiziqli jarayonda 1-holatdan 2-holatga o‘tdi. Gaz bajargan ishni toping.",
  "(4e5+1e5)/2*4e-3", ["4e5*4e-3", "1e5*4e-3", "(4e5-1e5)*4e-3"], "J",
  "Gaz ishi grafik ostidagi yuzaga teng — bu trapetsiya. "
  "A = (p₁ + p₂)/2·ΔV = 2,5·10⁵·4·10⁻³ = 1000 J. "
  "Bosimning faqat boshlang‘ich yoki oxirgi qiymatini olish 1600 J yoki 400 J beradi. "
  "Hajm ortgani uchun ish musbat.",
  "352–357", ["fzi_072", "fzi_065"],
  rasm={"tur": "grafik", "x": "V, l", "y": "p, 10⁵ Pa", "x_min": 0, "x_max": 6, "y_min": 0, "y_max": 5,
        "qadam_x": 1, "qadam_y": 1, "chiziqlar": [{"nuqtalar": [[1, 4], [5, 1]], "nom": "1→2"}]})

M("Ideal gaz p–V diagrammada (1 l; 4·10⁵ Pa) nuqtadan (4 l; 10⁵ Pa) nuqtaga to‘g‘ri chiziq bo‘ylab o‘tdi. 1-holatda "
  "temperatura 320 K. Jarayon davomida gaz temperaturasining eng katta qiymatini toping.",
  "320*6.25/4", ["320", "320*4/1", "320*2"], "K",
  "To‘g‘ri chiziq tenglamasi p = 5 − V (10⁵ Pa va l da), T esa pV ga proporsional. "
  "pV = 5V − V² ifoda V = 2,5 l da eng katta: 6,25 birlik, boshlang‘ich holatda esa 4. "
  "T_max = 320·6,25/4 = 500 K. "
  "Uchlaridagi temperaturalar teng (pV = 4) bo‘lgani uchun jarayonni izotermik deb o‘ylash — tuzoq.",
  "352–357", ["fzi_065", "fzi_062"])

M("Avtomobil 72 km/soat tezlikda 100 km yo‘lga 6 l benzin sarflaydi; dvigatelning foydali quvvati 15 kW. Benzin zichligi "
  "700 kg/m³, solishtirma yonish issiqligi 46 MJ/kg. Dvigatel FIK ini toping.",
  "15000*(100/72*3600)/(6e-3*700*4.6e7)*100", ["(1-15000*(100/72*3600)/(6e-3*700*4.6e7))*100", "15000*(100/72*3600)/(6e-3*1000*4.6e7)*100", "15000*3600/(6e-3*700*4.6e7)*100"], "%",
  "Yo‘l vaqti 100/72 soat = 5000 s, foydali ish 15 000·5000 = 7,5·10⁷ J. "
  "Yoqilg‘i massasi 0,006·700 = 4,2 kg, ajralgan issiqlik 4,2·4,6·10⁷ ≈ 1,93·10⁸ J. "
  "η ≈ 38,8 %. "
  "Benzin zichligini suvnikidek olish (27,2 %) massani noto‘g‘ri beradi.",
  "418–422", ["fzi_076", "fzi_073"], yoz=PCT)

M("Quvvati 2 kW, FIK i 80 % bo‘lgan elektr choynakka 0 °C li 1 kg muz solindi. Muz erib, suv qaynaguncha qancha vaqt "
  "o‘tadi? λ = 330 kJ/kg, c = 4200 J/(kg·K).",
  "(330000+4200*100)/(0.8*2000)/60", ["(330000+4200*100)/2000/60", "4200*100/(0.8*2000)/60", "(330000+4200*100)/(0.8**2*2000)/60"], "min",
  "Kerakli issiqlik: erishga 330 kJ, 0 °C dan 100 °C gacha isitishga 420 kJ, jami 750 kJ. "
  "Foydali quvvat 0,8·2000 = 1600 W. "
  "t = 750 000/1600 ≈ 469 s ≈ 7,8 min. "
  "Erish issiqligini unutish (4,4 min) muzni suv deb olishdir.",
  "391–396", ["fzi_073", "fzi_041"])

M("27 °C temperaturali qo‘rg‘oshin o‘q devorga urilib to‘xtadi; o‘q kinetik energiyasining 80 % i uning o‘zini isitishga "
  "ketadi. O‘q to‘liq erishi uchun eng kamida qanday tezlikda bo‘lishi kerak? Qo‘rg‘oshin: c = 130 J/(kg·K), erish "
  "temperaturasi 327 °C, λ = 25 kJ/kg.",
  "(2*(130*300+25000)/0.8)**0.5", ["(2*(130*300+25000))**0.5", "(2*130*300/0.8)**0.5", "((130*300+25000)/0.8)**0.5"], "m/s",
  "Bir kilogramm o‘qni erish temperaturasigacha isitish va eritish uchun 130·300 + 25 000 = 64 000 J kerak. "
  "0,8·mv²/2 = 64 000m, bundan v = √(2·64 000/0,8) = 400 m/s. "
  "FIK ni hisobga olmaslik 358 m/s beradi. "
  "Massa qisqaradi — javob o‘q massasiga bog‘liq emas.",
  "397–401", ["fzi_073", "fzi_039"])

M("300 K temperaturali bir atomli ideal gaz adiabatik ravishda siqilib, hajmi 8 marta kamaydi. Gazning oxirgi "
  "temperaturasini toping.",
  "300*8**(2/3)", ["300*8", "300*8**(1/3)", "300"], "K",
  "Adiabata tenglamasi TV^(γ−1) = const, bir atomli gaz uchun γ − 1 = 2/3. "
  "T₂ = 300·8^(2/3) = 300·4 = 1200 K. "
  "Izobarik qonundagidek T ∝ V deb olish (2400 K) noto‘g‘ri. "
  "Siqishda tashqi ish to‘liq ichki energiyaga aylanadi — dizel dvigateli shu tufayli yoqilg‘ini o‘zi yondiradi.",
  "374–378", ["fzi_075"])

M("1 mol ikki atomli ideal gaz o‘zgarmas hajmda 100 K ga qizdirildi. Gazga qancha issiqlik berilgan? R = 8,31 J/(mol·K).",
  "2.5*8.31*100", ["1.5*8.31*100", "3.5*8.31*100", "8.31*100"], "J",
  "Izoxorik jarayonda ish nolga teng, issiqlik to‘liq ichki energiyaga ketadi: Q = (i/2)νRΔT. "
  "Ikki atomli gaz uchun i = 5: Q = 2,5·8,31·100 ≈ 2080 J. "
  "3,5 R — izobarik jarayondagi molyar issiqlik sig‘imi. "
  "1,5 R — bir atomli gaz uchun.",
  "358–362", ["fzi_073", "fzi_071"])

M("Bir atomli ideal gaz p–V diagrammada ko‘rsatilgan uchburchak sikl bo‘yicha ishlaydi. Bir siklda gaz bajargan ishni toping.",
  "0.5*2e-3*2e5", ["2e-3*2e5", "0.25*2e-3*2e5", "3*2e-3*2e5/2"], "J",
  "Sikl ishi p–V diagrammadagi yopiq shakl yuzasiga teng. "
  "To‘g‘ri burchakli uchburchak katetlari: ΔV = 2 l, Δp = 2·10⁵ Pa. "
  "A = 0,5·2·10⁻³·2·10⁵ = 200 J. "
  "Katetlar ko‘paytmasini olish (400 J) yuzani to‘g‘ri to‘rtburchak deb hisoblashdir.",
  "352–357", ["fzi_072", "fzi_076"],
  rasm={"tur": "grafik", "x": "V, l", "y": "p, 10⁵ Pa", "x_min": 0, "x_max": 4, "y_min": 0, "y_max": 4,
        "qadam_x": 1, "qadam_y": 1, "chiziqlar": [{"nuqtalar": [[1, 1], [3, 1], [1, 3], [1, 1]], "nom": "sikl"}]})

M("Issiqlik mashinasi har siklda isitkichdan 5 kJ issiqlik olib, 300 K temperaturali sovitkichga 3,5 kJ beradi. "
  "Isitkich temperaturasi eng kamida qancha bo‘lishi kerak?",
  "300/(1-1.5/5)", ["300/(1.5/5)", "300*(1+1.5/5)", "300/(1-1.5/3.5)"], "K",
  "Mashina FIK i η = (5 − 3,5)/5 = 30 %. "
  "Termodinamikaning ikkinchi qonuniga ko‘ra η ≤ 1 − T₂/T₁, demak T₁ ≥ 300/0,7 ≈ 429 K. "
  "390 K javobi FIK ni temperaturaga chiziqli qo‘shishdan kelib chiqadi. "
  "Bundan past isitkich bilan bunday mashina qurib bo‘lmaydi.",
  "384–390", ["fzi_075", "fzi_076"])

M("Kalorimetrda 20 °C li 200 g suv bor. Unga 80 °C li 100 g suv quyilgach, temperatura 38 °C ga qaror topdi. "
  "Kalorimetrning issiqlik sig‘imini toping. c = 4200 J/(kg·K).",
  "(0.1*4200*42-0.2*4200*18)/18", ["0", "(0.1*4200*42-0.2*4200*18)/18*2", "(0.1*4200*42-0.2*4200*18)/42"], "J/K",
  "Issiq suv 0,1·4200·42 = 17 640 J beradi. "
  "Sovuq suv 0,2·4200·18 = 15 120 J oladi, qolgan 2520 J kalorimetrni 18 K ga isitadi. "
  "C = 2520/18 = 140 J/K. "
  "Kalorimetr ham sovuq suv bilan birga isiydi, shuning uchun temperatura o‘zgarishi 18 K olinadi, 42 K emas.",
  "391–396", ["fzi_073"])

M("Plitada 20 °C li suv 10 minutda qaynay boshladi. Plita quvvati o‘zgarmasa, suv to‘liq bug‘lanib ketishi uchun yana "
  "qancha vaqt kerak? c = 4200 J/(kg·K), r = 2,3 MJ/kg, issiqlik yo‘qotilmaydi.",
  "10*2.3e6/(4200*80)", ["10", "10*4200*80/2.3e6", "10*2.3e6/(4200*100)"], "min",
  "Quvvat o‘zgarmas, demak vaqt kerakli issiqlikka proporsional. "
  "Isitishga cΔT = 4200·80 = 336 kJ/kg, bug‘lanishga 2300 kJ/kg kerak. "
  "t = 10·2300/336 ≈ 68,5 min. "
  "ΔT ni 100 K deb olish (54,8 min) boshlang‘ich temperatura 20 °C ekanini unutishdir.",
  "402–406", ["fzi_073"])

M("Bir atomli ideal gaz 2·10⁵ Pa o‘zgarmas bosimda 3 l dan 5 l gacha kengaydi. Gazga qancha issiqlik berilgan?",
  "2.5*2e5*2e-3", ["2e5*2e-3", "1.5*2e5*2e-3", "3.5*2e5*2e-3"], "J",
  "Ish A = pΔV = 2·10⁵·2·10⁻³ = 400 J. "
  "Ichki energiya o‘zgarishi ΔU = (3/2)pΔV = 600 J. "
  "Birinchi qonun: Q = ΔU + A = (5/2)pΔV = 1000 J. "
  "Faqat ish yoki faqat ichki energiyani olish yarim yechimdir.",
  "363–367", ["fzi_074", "fzi_072"])

M("Ideal gaz (1 l; 10⁵ Pa) holatdan (3 l; 3·10⁵ Pa) holatga ikki yo‘l bilan o‘tkazildi: A yo‘l — avval izobarik, so‘ng "
  "izoxorik; B yo‘l — avval izoxorik, so‘ng izobarik. B yo‘lda gaz olgan issiqlik A yo‘ldagidan qanchaga ko‘p?",
  "(3e5-1e5)*2e-3", ["0", "2*(3e5-1e5)*2e-3", "1e5*2e-3"], "J",
  "Boshlang‘ich va oxirgi holatlar bir xil, demak ichki energiya o‘zgarishi ikkala yo‘lda teng. "
  "Ishlar farq qiladi: A yo‘lda 10⁵·2·10⁻³ = 200 J, B yo‘lda 3·10⁵·2·10⁻³ = 600 J. "
  "Q = ΔU + A bo‘lgani uchun issiqliklar farqi 400 J. "
  "Issiqlik holat funksiyasi emas — u jarayon yo‘liga bog‘liq; nol javobi shu sababli xato.",
  "363–367", ["fzi_074", "fzi_072"])

M("Ikki issiqlik mashinasi ketma-ket ishlaydi: ikkinchisi birinchisi sovitkichga bergan issiqlikni oladi. Birinchisining "
  "FIK i 20 %, ikkinchisiniki 30 %. Butun qurilmaning FIK ini toping.",
  "(1-0.8*0.7)*100", ["(0.2+0.3)*100", "(0.2+0.3)/2*100", "0.2*0.3*100"], "%",
  "Birinchi mashina Q dan 0,2Q ish bajarib, 0,8Q ni ikkinchisiga beradi. "
  "Ikkinchisi 0,3·0,8Q = 0,24Q ish bajaradi. "
  "Umumiy FIK (0,2 + 0,24)Q/Q = 44 %. "
  "FIK larni qo‘shish (50 %) ikkinchi mashina kamroq issiqlik olishini unutishdir.",
  "379–383", ["fzi_076"], yoz=PCT)

M("Bir atomli ideal gazni o‘zgarmas hajmda ma’lum ΔT ga qizdirish uchun 300 J issiqlik kerak bo‘ldi. Shu gazni o‘zgarmas "
  "bosimda xuddi shu ΔT ga qizdirish uchun qancha issiqlik kerak?",
  "300*5/3", ["300", "300*7/5", "300*3/5"], "J",
  "Izoxorik: Q_V = (3/2)νRΔT, izobarik: Q_p = (5/2)νRΔT. "
  "Nisbat Q_p/Q_V = γ = 5/3, demak Q_p = 500 J. "
  "Qo‘shimcha 200 J gaz kengayishida bajaradigan ishga ketadi. "
  "7/5 nisbati ikki atomli gazga tegishli.",
  "358–362", ["fzi_073", "fzi_074"])

M("2 kg massali qattiq modda quvvati 500 W bo‘lgan isitgichda qizdirilmoqda; temperaturaning vaqtga bog‘liqlik "
  "grafigi berilgan. Issiqlik yo‘qotilmaydi. Moddaning solishtirma erish issiqligini toping.",
  "500*(8-2)*60/2/1000", ["500*(8-2)*60/1000", "500*8*60/2/1000", "500*2*60/2/1000"], "kJ/kg",
  "Grafikdagi gorizontal qism — erish jarayoni: u 2-minutdan 8-minutgacha, 6 min = 360 s davom etadi. "
  "Shu vaqtda modda 500·360 = 180 kJ issiqlik oladi. "
  "λ = Q/m = 180/2 = 90 kJ/kg. "
  "Massaga bo‘lishni unutish 180 kJ/kg beradi; 120 kJ/kg esa erishni 0-minutdan boshlangan deb olish xatosi.",
  "397–401", ["fzi_073"],
  rasm={"tur": "grafik", "x": "t, min", "y": "θ, °C", "x_min": 0, "x_max": 12, "y_min": -20, "y_max": 40,
        "qadam_x": 1, "qadam_y": 10, "chiziqlar": [{"nuqtalar": [[0, -20], [2, 0], [8, 0], [12, 40]], "nom": "t"}]})

M("Bir atomli ideal gazning ichki energiyasi 300 J. Gaz shunday holatga o‘tkazildiki, bosimi 2 marta, hajmi 3 marta "
  "ortdi. Ichki energiya qanchaga o‘zgardi?",
  "300*(2*3-1)", ["300*(2+3-1)", "300*2*3", "300*(3-1)"], "J",
  "Bir atomli gaz uchun U = (3/2)pV, ya’ni U pV ko‘paytmaga proporsional. "
  "pV 6 marta ortadi: U₂ = 1800 J. "
  "O‘zgarish ΔU = 1800 − 300 = 1500 J. "
  "1800 J — yangi ichki energiyaning o‘zi, o‘zgarishi emas.",
  "346–351", ["fzi_071", "fzi_062"])

yoz(8)
