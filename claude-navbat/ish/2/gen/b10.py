# -*- coding: utf-8 -*-
"""10-bo‘lim. O‘ZGARMAS TOK QONUNLARI — 30 ta MS+ masala."""
from umumiy import M, yoz, f

PCT = lambda x: f(x, 3) + " %"

M("Tok manbaining EYuK i 12 V, ichki qarshiligi 2 Ω. Tashqi zanjirda ajralishi mumkin bo‘lgan eng katta quvvatni toping.",
  "12**2/(4*2)", ["12**2/2", "12**2/(2*2)", "12**2/(8*2)"], "W",
  "Tashqi quvvat P = E²R/(R + r)² tashqi qarshilik ichki qarshilikka teng bo‘lganda (R = r) eng katta bo‘ladi. "
  "P_max = E²/(4r) = 144/8 = 18 W. "
  "72 W — qisqa tutashuvda manba ichida ajraladigan quvvat; tashqariga undan hech narsa chiqmaydi. "
  "Bu holda FIK atigi 50 %.",
  "538–543", ["fzi_093", "fzi_096"])

M("Tok manbaiga navbat bilan 1 Ω va 4 Ω li rezistorlar ulanganda ularda bir xil quvvat ajraldi. Manbaning ichki "
  "qarshiligini toping.",
  "(1*4)**0.5", ["(1+4)/2", "4-1", "1+4"], "Ω",
  "Quvvatlar tengligi: E²R₁/(R₁ + r)² = E²R₂/(R₂ + r)². "
  "Soddalashtirilsa r² = R₁R₂, ya’ni r = √(1·4) = 2 Ω. "
  "Arifmetik o‘rtacha (2,5 Ω) — tipik xato. "
  "Shu bilan birga R = r = 2 Ω da quvvat eng katta bo‘ladi, ikki teng qiymat undan ikki tomonda yotadi.",
  "532–537", ["fzi_096", "fzi_093"])

M("Qarshiligi 10 Ω bo‘lgan sim cho‘zilib, uzunligi 2 marta orttirildi (hajmi o‘zgarmadi). Simning yangi qarshiligini toping.",
  "10*2**2", ["10*2", "10", "10*2**3"], "Ω",
  "R = ρl/S, hajm o‘zgarmasa S = V/l, demak R = ρl²/V ∝ l². "
  "Uzunlik 2 marta ortsa, qarshilik 4 marta ortadi: 40 Ω. "
  "Faqat uzunlik o‘zgarishini hisobga olish 20 Ω beradi — kesim yuzasi ham 2 marta kamayadi. "
  "Simni cho‘zib qizdirgichni kuchaytirib bo‘lmaydi.",
  "519–524", ["fzi_090"])

M("Kub qirralari bo‘ylab har biri 6 Ω bo‘lgan 12 ta bir xil rezistor kavsharlangan. Kubning bosh diagonali uchlari "
  "orasidagi qarshilikni toping.",
  "5*6/6", ["6", "6/2", "6*5/4"], "Ω",
  "Simmetriya bo‘yicha birinchi uchdan chiqqan 3 ta qirra bir xil potensialga keladi, oxirgi uchga kiradigan 3 tasi ham. "
  "Zanjir ketma-ket uch bo‘lakka ajraladi: 3 ta parallel (R/3), 6 ta parallel (R/6), 3 ta parallel (R/3). "
  "R_um = R/3 + R/6 + R/3 = 5R/6 = 5 Ω. "
  "Bitta qirra qarshiligini javob deb olish simmetriyani ko‘rmaslikdir.",
  "525–531", ["fzi_091"])

M("Ichki qarshiligi 90 Ω bo‘lgan galvanometr 10 mA tokda to‘liq og‘adi. Uni 1 A gacha tokni o‘lchaydigan ampermetrga "
  "aylantirish uchun qanday shunt kerak?",
  "90*0.01/(1-0.01)", ["90*(1-0.01)/0.01", "90/10", "90*0.01/(1-0.01)/10"], "Ω",
  "Shunt galvanometrga parallel ulanadi va 1 − 0,01 = 0,99 A tokni o‘tkazadi. "
  "Kuchlanishlar teng: 0,01·90 = 0,99·R_sh, bundan R_sh ≈ 0,909 Ω. "
  "8910 Ω — voltmetr uchun qo‘shimcha qarshilikka o‘xshash noto‘g‘ri hisob. "
  "Shunt qarshiligi galvanometrnikidan ancha kichik bo‘lishi kerak.",
  "549–555", ["fzi_092"])

M("O‘lchash chegarasi 3 V, ichki qarshiligi 1 kΩ bo‘lgan voltmetr bilan 15 V gacha kuchlanishni o‘lchash kerak. "
  "Qanday qo‘shimcha qarshilik va qanday ulanadi?",
  "1*(15/3-1)", ["1*15/3", "1/(15/3-1)", "3"], "kΩ",
  "Qo‘shimcha qarshilik voltmetrga ketma-ket ulanadi va ortiqcha 12 V ni o‘ziga oladi. "
  "Tok bir xil: 3/1000 = 12/R_q, bundan R_q = 4 kΩ. "
  "5 kΩ — voltmetr bilan birgalikdagi umumiy qarshilik. "
  "Parallel ulash kuchlanishni kamaytirmaydi, faqat voltmetrni shuntlaydi.",
  "549–555", ["fzi_092"], yoz=lambda x: f(x, 3) + " kΩ, ketma-ket")

M("EYuK lari 12 V va 6 V, ichki qarshiliklari 1 Ω va 2 Ω bo‘lgan ikki manba bir xil qutblari bilan parallel ulanib, "
  "4 Ω li tashqi rezistorga ulangan. Rezistordagi tokni toping.",
  "((12/1+6/2)/(1/1+1/2))/(4+1/(1/1+1/2))", ["(12+6)/(4+1+2)", "((12/1+6/2)/(1/1+1/2))/4", "(12-6)/(4+1+2)*2"], "A",
  "Ikki manbani bitta ekvivalent manba bilan almashtiramiz: E = (E₁/r₁ + E₂/r₂)/(1/r₁ + 1/r₂) = 15/1,5 = 10 V. "
  "Ekvivalent ichki qarshilik r = 1·2/3 ≈ 0,67 Ω. "
  "I = 10/(4 + 0,67) ≈ 2,14 A. "
  "EYuK larni ketma-ket ulangandek qo‘shish (2,57 A) parallel ulanish xossasiga zid.",
  "544–548", ["fzi_097", "fzi_096"])

M("EYuK i 1,5 V, ichki qarshiligi 0,5 Ω bo‘lgan 8 ta bir xil element bor. Ulardan 1 Ω li tashqi qarshilikda eng katta "
  "tok olish uchun batareya tuzildi. Bu tok qancha?",
  "4*1.5/(1+4*0.5/2)", ["8*1.5/(1+8*0.5)", "1.5/(1+0.5/8)", "8*1.5/1"], "A",
  "n ta ketma-ket elementdan iborat m ta parallel guruh uchun I = nE/(R + nr/m), nm = 8. "
  "Tok eng katta bo‘lishi uchun batareya ichki qarshiligi tashqisiga teng bo‘lishi kerak: n²·0,5/8 = 1, n = 4, m = 2. "
  "I = 6/(1 + 1) = 3 A. "
  "Hammasini ketma-ket ulash (2,4 A) ichki qarshilikni 4 Ω gacha oshirib yuboradi.",
  "544–548", ["fzi_097"])

M("Choynakning bir spirali ulanganda suv 10 minutda, ikkinchisi ulanganda 15 minutda qaynaydi. Ikkala spiral parallel "
  "ulansa, suv necha minutda qaynaydi? Tarmoq kuchlanishi o‘zgarmas, issiqlik yo‘qotilmaydi.",
  "10*15/(10+15)", ["10+15", "(10+15)/2", "15-10"], "min",
  "Kerakli issiqlik bir xil, quvvat P = U²/R vaqtga teskari proporsional. "
  "Parallel ulashda quvvatlar qo‘shiladi: 1/t = 1/10 + 1/15, t = 6 min. "
  "25 min — ketma-ket ulash javobi. "
  "O‘rtacha vaqt (12,5 min) hech qanday ulanishga mos emas.",
  "538–543", ["fzi_094", "fzi_093"])

M("Nominal kuchlanishi 220 V, quvvatlari 100 W va 25 W bo‘lgan ikki lampa ketma-ket ulanib, 220 V li tarmoqqa ulandi. "
  "25 W li lampada qanday quvvat ajraladi? Qarshiliklar o‘zgarmas deb hisoblansin.",
  "(220/(484+1936))**2*1936", ["25", "(220/(484+1936))**2*484", "25*1936/(484+1936)"], "W",
  "Lampalar qarshiliklari R = U²/P: 484 Ω va 1936 Ω. "
  "Tok I = 220/2420 ≈ 0,091 A. "
  "25 W li lampada P = I²R ≈ 16 W ajraladi, 100 W li lampada esa atigi 4 W — ketma-ket ulanishda «kuchsiz» lampa yorqinroq yonadi. "
  "Nominal quvvatni javob deb olish (25 W) kuchlanish taqsimlanishini unutishdir.",
  "538–543", ["fzi_095", "fzi_093"])

M("Kesim yuzi 1 mm² bo‘lgan mis simdan 1,6 A tok o‘tmoqda. Misda erkin elektronlar konsentratsiyasi 8,5·10²⁸ m⁻³. "
  "Elektronlarning tartibli harakat tezligini toping.",
  "1.6/(8.5e28*1.6e-19*1e-6)*1000", ["1.6/(8.5e28*1.6e-19*1e-6)*1000*10", "1.6/(8.5e28*1.6e-19*1e-6)*1000/10", "1.6/(8.5e28*1.6e-19*1e-6)*1000*100"], "mm/s",
  "Tok kuchi I = nevS, bundan v = I/(neS). "
  "v = 1,6/(8,5·10²⁸·1,6·10⁻¹⁹·10⁻⁶) ≈ 1,2·10⁻⁴ m/s ≈ 0,12 mm/s. "
  "Elektronlar juda sekin siljiydi, lekin elektr maydon simda yorug‘lik tezligiga yaqin tezlikda tarqaladi. "
  "Shuning uchun chiroq kalit bosilishi bilan yonadi.",
  "508–513", ["fzi_089", "fzi_098"])

M("O‘tkazgichdagi tok kuchining vaqtga bog‘liqlik grafigi berilgan. 0–10 s davomida o‘tkazgich ko‘ndalang kesimidan "
  "nechta elektron o‘tgan? e = 1,6·10⁻¹⁹ C.",
  "0.5*4*10/1.6e-19", ["4*10/1.6e-19", "0.5*4*10/1.6e-19/2", "0.5*4*10/1.6e-19/10"], "ta",
  "Zaryad tok grafigi ostidagi yuzaga teng: q = 0,5·4·10 = 20 C. "
  "Elektronlar soni N = q/e = 20/1,6·10⁻¹⁹ = 1,25·10²⁰. "
  "Boshlang‘ich tokni butun vaqtga ko‘paytirish (2,5·10²⁰) tok kamayganini unutishdir. "
  "Tok chiziqli kamaygani uchun o‘rtacha tok 2 A.",
  "508–513", ["fzi_089"],
  rasm={"tur": "grafik", "x": "t, s", "y": "I, A", "x_min": 0, "x_max": 12, "y_min": 0, "y_max": 5,
        "qadam_x": 2, "qadam_y": 1, "chiziqlar": [{"nuqtalar": [[0, 4], [10, 0], [12, 0]], "nom": "I"}]})

M("12 V li manbaga (ichki qarshiligi yo‘q) ikkita 1000 Ω li rezistor ketma-ket ulangan. Ulardan biriga ichki qarshiligi "
  "1000 Ω bo‘lgan voltmetr parallel ulandi. Voltmetr nimani ko‘rsatadi?",
  "12*500/1500", ["12/2", "12/4", "12"], "V",
  "Voltmetr ulangan rezistor bilan birga 1000·1000/2000 = 500 Ω qarshilik hosil qiladi. "
  "Kuchlanish 500 : 1000 nisbatda taqsimlanadi: U = 12·500/1500 = 4 V. "
  "6 V — voltmetr ideal (cheksiz qarshilikli) bo‘lgandagi qiymat. "
  "Voltmetr qarshiligi o‘lchanayotgan qarshilikka yaqin bo‘lsa, katta xato beradi.",
  "549–555", ["fzi_092", "fzi_091"])

M("Manbaning EYuK i 12 V, qisqa tutashuv toki 6 A. Unga 4 Ω li rezistor ulanganda manba qisqichlaridagi kuchlanish qancha?",
  "12*4/(4+12/6)", ["12", "12*2/6", "12/2"], "V",
  "Qisqa tutashuv tokidan ichki qarshilik r = E/I_q = 2 Ω. "
  "Tok I = 12/(4 + 2) = 2 A, qisqichlardagi kuchlanish U = IR = 8 V. "
  "12 V — ochiq zanjirdagi kuchlanish (EYuK). "
  "4 V — manba ichidagi kuchlanish tushuvi.",
  "532–537", ["fzi_096"])

M("Elektr stansiyadan iste’molchiga 100 kW quvvat qarshiligi 5 Ω bo‘lgan liniya orqali 10 kV kuchlanishda uzatilmoqda. "
  "Liniyadagi quvvat isrofini toping.",
  "(100e3/10e3)**2*5", ["(100e3/1e3)**2*5", "(10e3)**2/5", "100e3/10e3*5"], "W",
  "Liniyadagi tok I = P/U = 10 A. "
  "Isrof P_is = I²R = 100·5 = 500 W, ya’ni 0,5 %. "
  "U²/R formulasi liniyaga emas, iste’molchiga tushadigan kuchlanish bilan ishlaydi — uni qo‘llash 20 MW degan bema’ni natija beradi. "
  "Kuchlanish 10 marta oshirilsa, isrof 100 marta kamayadi.",
  "538–543", ["fzi_093", "fzi_094"])

M("Ko‘prik sxemasida R₁ = 2 Ω va R₂ = 4 Ω ketma-ket, R₃ = 3 Ω va R₄ = 6 Ω ham ketma-ket, ikki tarmoq parallel; R₁–R₂ va "
  "R₃–R₄ tutashgan nuqtalar orasiga 10 Ω li rezistor ulangan. Zanjirning umumiy qarshiligini toping.",
  "(2+4)*(3+6)/(2+4+3+6)", ["2*4/(2+4)+3*6/(3+6)", "2+4+3+6", "10"], "Ω",
  "R₁/R₂ = R₃/R₄ = 1/2, demak ko‘prik muvozanatda: o‘rta nuqtalar potensiali teng va 10 Ω dan tok o‘tmaydi. "
  "Uni olib tashlash mumkin: R = 6·9/15 = 3,6 Ω. "
  "O‘rtadagi rezistorni hisobga olib murakkab hisob qilish shart emas — muvozanat sharti vaqtni tejaydi. "
  "Rezistorlarni noto‘g‘ri juftlash (R₁||R₂ + R₃||R₄ ≈ 3,33 Ω) — tipik xato.",
  "525–531", ["fzi_091"])

M("Cheksiz zanjir bir xil bo‘g‘inlardan tuzilgan: har bo‘g‘inda 10 Ω li rezistor ketma-ket, keyin 10 Ω li rezistor "
  "parallel (narvonsimon sxema). Zanjir kirishidagi qarshilikni toping.",
  "10*(1+5**0.5)/2", ["20", "10", "10/2"], "Ω",
  "Bir bo‘g‘in qo‘shilganda cheksiz zanjir qarshiligi o‘zgarmaydi: R_x = R + R·R_x/(R + R_x). "
  "R_x² − R·R_x − R² = 0, bundan R_x = R(1 + √5)/2 ≈ 16,2 Ω. "
  "20 Ω — faqat birinchi bo‘g‘in ketma-ket ulanganda. "
  "Javob «oltin kesim» soniga bog‘liq bo‘lib chiqadi.",
  "525–531", ["fzi_091"])

M("EYuK i 12 V, ichki qarshiligi 0,5 Ω bo‘lgan akkumulyator 2 A tok bilan zaryadlanmoqda. Zaryadlovchi qurilma "
  "akkumulyator qisqichlariga qanday kuchlanish beradi?",
  "12+2*0.5", ["12-2*0.5", "12", "12+2*0.5*2"], "V",
  "Zaryadlashda tok akkumulyator ichida EYuK ga qarshi yo‘nalishda o‘tadi. "
  "Shuning uchun qisqichlardagi kuchlanish EYuK dan ichki tushuv qadar katta: U = E + Ir = 13 V. "
  "11 V — razryadlanish holatidagi kuchlanish. "
  "Akkumulyatorni EYuK ga teng kuchlanish bilan zaryadlab bo‘lmaydi — tok o‘tmaydi.",
  "532–537", ["fzi_096"])

M("EYuK i 10 V, ichki qarshiligi 2 Ω bo‘lgan manbaga 6 Ω li rezistor ulangan. Manbaning foydali ish koeffitsiyentini toping.",
  "6/(6+2)*100", ["2/(6+2)*100", "50", "100"], "%",
  "Foydali quvvat tashqi qarshilikda, to‘liq quvvat esa butun zanjirda ajraladi: η = R/(R + r). "
  "η = 6/8 = 75 %. "
  "50 % — eng katta foydali quvvat holati (R = r) dagi FIK. "
  "R oshgani sari FIK ortadi, lekin foydali quvvat kamayadi.",
  "538–543", ["fzi_093", "fzi_096"], yoz=PCT)

M("220 V tarmoqda 1 kW quvvat beradigan isitgich uchun diametri 0,5 mm bo‘lgan nixrom simdan qancha uzunlik kerak? "
  "Nixromning solishtirma qarshiligi 1,1·10⁻⁶ Ω·m.",
  "220**2/1000*pi*(0.25e-3)**2/1.1e-6", ["220**2/1000*pi*(0.5e-3)**2/1.1e-6", "220**2/1000*(0.5e-3)**2/1.1e-6", "220/1000*pi*(0.25e-3)**2/1.1e-6*100"], "m",
  "Kerakli qarshilik R = U²/P = 48,4 Ω. "
  "Sim kesimi S = πd²/4 ≈ 1,96·10⁻⁷ m². "
  "l = RS/ρ ≈ 8,6 m. "
  "Diametrni radius o‘rniga qo‘yish kesimni 4 marta oshirib, 34,6 m beradi.",
  "519–524", ["fzi_090", "fzi_093"])

M("Rezistor qarshiligini o‘lchashda ichki qarshiligi 0,5 Ω bo‘lgan ampermetr rezistorga ketma-ket ulangan, voltmetr esa "
  "ampermetr va rezistorni birgalikda o‘lchaydi. Voltmetr 10 V, ampermetr 2 A ni ko‘rsatdi. Rezistorning haqiqiy qarshiligi qancha?",
  "10/2-0.5", ["10/2", "10/2+0.5", "10/2-0.5*2"], "Ω",
  "Voltmetr rezistor va ampermetrdagi kuchlanishlar yig‘indisini ko‘rsatadi. "
  "U/I = 5 Ω — rezistor va ampermetr qarshiliklari yig‘indisi. "
  "R = 5 − 0,5 = 4,5 Ω. "
  "Asboblarni ideal deb olish (5 Ω) bu sxemada qarshilikni oshirib ko‘rsatadi.",
  "549–555", ["fzi_092", "fzi_090"])

M("Tok manbai qisqichlaridagi kuchlanishning tok kuchiga bog‘liqlik grafigi berilgan. Bu manbadan tashqi zanjirda "
  "olinishi mumkin bo‘lgan eng katta quvvatni toping.",
  "12**2/(4*3)", ["12*4", "12*4/2", "12**2/3/4*3"], "W",
  "Grafikdan EYuK E = 12 V (I = 0 da), qisqa tutashuv toki 4 A, demak r = 12/4 = 3 Ω. "
  "Eng katta foydali quvvat R = r da: P = E²/(4r) = 144/12 = 12 W. "
  "48 W — EYuK va qisqa tutashuv toki ko‘paytmasi, bunday quvvat hech qachon ajralmaydi. "
  "Grafikda bu holat I = 2 A, U = 6 V nuqtaga mos.",
  "532–537", ["fzi_096", "fzi_093"],
  rasm={"tur": "grafik", "x": "I, A", "y": "U, V", "x_min": 0, "x_max": 5, "y_min": 0, "y_max": 14,
        "qadam_x": 1, "qadam_y": 2, "chiziqlar": [{"nuqtalar": [[0, 12], [4, 0]], "nom": "U"}]})

M("Ikki bir xil lampa ketma-ket ulanib, o‘zgarmas kuchlanishli tarmoqda jami 40 W quvvat iste’mol qiladi. Shu lampalar "
  "parallel ulanib, o‘sha tarmoqqa ulansa, qanday quvvat iste’mol qiladi? Qarshiliklar o‘zgarmas.",
  "40*4", ["40*2", "40", "40/2"], "W",
  "Ketma-ket ulanishda umumiy qarshilik 2R, parallelda R/2 — 4 marta kichik. "
  "Kuchlanish bir xil bo‘lgani uchun P = U²/R_um, quvvat 4 marta ortadi: 160 W. "
  "2 marta ortadi degan javob faqat har lampadagi kuchlanish ikkilanishini hisobga oladi. "
  "Har lampada kuchlanish 2 marta, quvvat esa 4 marta ortadi.",
  "538–543", ["fzi_095"])

M("12 V li manbaga (ichki qarshiligi hisobga olinmaydi) 4 Ω li rezistor va unga ketma-ket ulangan parallel ikki "
  "rezistor (6 Ω va 3 Ω) ulangan. 3 Ω li rezistordan o‘tayotgan tokni toping.",
  "(12/(4+2))*2/3", ["(12/(4+2))/3", "12/(4+2)", "(12/(4+2))/2"], "A",
  "Parallel qism qarshiligi 6·3/9 = 2 Ω, umumiy qarshilik 6 Ω, umumiy tok 2 A. "
  "Parallel qismdagi kuchlanish 2·2 = 4 V. "
  "3 Ω li rezistordan 4/3 ≈ 1,33 A, 6 Ω li dan 0,67 A o‘tadi. "
  "Tok kichik qarshilikdan ko‘proq o‘tadi — teskari taqsimlash 0,67 A degan xato beradi.",
  "525–531", ["fzi_091"])

M("Quvvati 1,5 kW, FIK i 75 % bo‘lgan elektr choynakda 1,5 l suv 20 °C dan qaynaguncha qancha vaqt isitiladi? "
  "c = 4200 J/(kg·K).",
  "1.5*4200*80/(0.75*1500)/60", ["1.5*4200*80/1500/60", "1.5*4200*100/(0.75*1500)/60", "1.5*4200*80*0.75/1500/60"], "min",
  "Kerakli issiqlik Q = 1,5·4200·80 = 504 kJ. "
  "Foydali quvvat 0,75·1500 = 1125 W, vaqt t = 504 000/1125 ≈ 448 s ≈ 7,5 min. "
  "FIK ni ko‘paytirib qo‘yish (4,2 min) yo‘qotishlar vaqtni qisqartiradi degan bema’ni xulosa. "
  "ΔT ni 100 K deb olish boshlang‘ich temperaturani unutishdir.",
  "538–543", ["fzi_094", "fzi_041"])

M("Manbaga 2 Ω li rezistor ulanganda zanjirda 4 A, 5 Ω li rezistor ulanganda 2 A tok o‘tdi. Manbaning EYuK ini toping.",
  "4*(2+(2*5-4*2)/(4-2))", ["4*2", "2*5", "4*2+2*5-4"], "V",
  "To‘liq zanjir uchun Om qonuni: E = I₁(R₁ + r) = I₂(R₂ + r). "
  "4(2 + r) = 2(5 + r) dan r = 1 Ω. "
  "E = 4·3 = 12 V. "
  "Ichki qarshilikni hisobga olmaslik ikki xil EYuK (8 V va 10 V) beradi — bu shartning o‘zi ichki qarshilik borligini ko‘rsatadi.",
  "532–537", ["fzi_096"])

M("EYuK lari 12 V va 4 V, ichki qarshiliklari 1 Ω dan bo‘lgan ikki manba qarama-qarshi qutblari bilan ketma-ket ulanib, "
  "6 Ω li rezistorga ulangan. Kichik manba qisqichlaridagi kuchlanishni toping.",
  "4+(12-4)/(6+1+1)*1", ["4-(12-4)/(6+1+1)*1", "4", "12-4"], "V",
  "EYuK lar qarama-qarshi: zanjirdagi tok I = (12 − 4)/(6 + 2) = 1 A. "
  "Tok kichik manba ichida uning EYuK iga qarshi o‘tadi (u zaryadlanmoqda). "
  "Qisqichlardagi kuchlanish U = E₂ + Ir₂ = 4 + 1 = 5 V. "
  "3 V — tok yo‘nalishini noto‘g‘ri olish natijasi.",
  "544–548", ["fzi_097", "fzi_096"])

M("Ikki rezistor uchun tok kuchining kuchlanishga bog‘liqlik grafiklari berilgan. Rezistorlar parallel ulanib, 8 V "
  "kuchlanishga ulandi. Umumiy tok kuchini toping.",
  "8/2+8/4", ["8/(2+4)", "8/4", "8/2+8/4+6"], "A",
  "Grafiklardan qarshiliklar: R₁ = 4 V/2 A = 2 Ω, R₂ = 4 V/1 A = 4 Ω. "
  "Parallel ulanganda har biriga 8 V tushadi: I₁ = 4 A, I₂ = 2 A. "
  "Umumiy tok 6 A. "
  "1,33 A — ketma-ket ulash holati.",
  "514–518", ["fzi_090", "fzi_091"],
  rasm={"tur": "grafik", "x": "U, V", "y": "I, A", "x_min": 0, "x_max": 8, "y_min": 0, "y_max": 4,
        "qadam_x": 1, "qadam_y": 1, "chiziqlar": [{"nuqtalar": [[0, 0], [8, 4]], "nom": "1"},
                                                  {"nuqtalar": [[0, 0], [8, 2]], "nom": "2"}]})

M("EYuK i 12 V, ichki qarshiligi 1 Ω bo‘lgan manbaga 3 Ω li rezistor ulangan; rezistorga parallel ravishda 10 μF li "
  "kondensator ulangan. Barqaror holatda kondensator zaryadini toping.",
  "10*12*3/(3+1)", ["10*12", "10*12*1/(3+1)", "0"], "μC",
  "Barqaror holatda kondensatordan tok o‘tmaydi, zanjirdagi tok I = 12/(3 + 1) = 3 A. "
  "Kondensator kuchlanishi rezistornikiga teng: 9 V. "
  "q = CU = 10·9 = 90 μC. "
  "EYuK ni kondensator kuchlanishi deb olish (120 μC) ichki qarshilikdagi tushuvni unutishdir.",
  "532–537", ["fzi_096", "fzi_086"])

M("Bir xil materialdan yasalgan, uzunliklari teng ikki simning diametrlari 1 : 2 nisbatda. Simlar ketma-ket ulanib, tok "
  "manbaiga ulandi. Ingichka simda ajralgan issiqlik yo‘g‘on simdagidan necha marta ko‘p?",
  "4", ["2", "1/4", "1/2"], "marta",
  "Qarshilik kesim yuzasiga teskari proporsional, yuza esa diametr kvadratiga proporsional: R₁/R₂ = 4. "
  "Ketma-ket ulanishda tok bir xil, Q = I²Rt, demak Q₁/Q₂ = 4. "
  "Diametrlar nisbatini to‘g‘ridan to‘g‘ri olish (2 marta) — yuzani unutish. "
  "Parallel ulanganda esa aksincha, yo‘g‘on sim 4 marta ko‘p issiqlik berardi.",
  "538–543", ["fzi_094", "fzi_090"])

yoz(10)
