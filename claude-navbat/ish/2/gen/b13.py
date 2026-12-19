# -*- coding: utf-8 -*-
"""13-bo‘lim. ELEKTROMAGNIT TEBRANISHLAR VA TO‘LQINLAR — 30 ta MS+ masala."""
import math
from umumiy import M, yoz, f

PCT = lambda x: f(x, 3) + " %"

M("Tebranish konturi induktivligi 10 mH bo‘lgan g‘altak va sig‘imi 1 μF bo‘lgan kondensatordan iborat. Konturning "
  "xususiy tebranishlar chastotasini toping.",
  "1/(2*pi*(10e-3*1e-6)**0.5)/1000", ["1/((10e-3*1e-6)**0.5)/1000", "2*pi*(10e-3*1e-6)**0.5*1000", "1/(pi*(10e-3*1e-6)**0.5)/1000"], "kHz",
  "Tomson formulasi: T = 2π√(LC) = 2π·10⁻⁴ s ≈ 6,28·10⁻⁴ s. "
  "Chastota ν = 1/T ≈ 1590 Hz ≈ 1,59 kHz. "
  "10 kHz — siklik chastota ω = 1/√(LC) = 10⁴ rad/s ni hertsda yozish xatosi. "
  "ω va ν orasidagi 2π farqni unutmaslik kerak.",
  "622–627", ["fzi_113"])

M("Radiopriyomnik konturi 300 m to‘lqin uzunligiga sozlangan, kondensator sig‘imi 100 pF. 600 m to‘lqinni qabul qilish "
  "uchun konturdagi kondensatorga parallel ravishda qanday sig‘imli kondensator ulash kerak?",
  "100*(600/300)**2-100", ["100*(600/300)-100", "100*(600/300)**2", "100*(600/300)"], "pF",
  "To‘lqin uzunligi λ = 2πc√(LC) ∝ √C, shuning uchun λ ni 2 marta oshirish uchun sig‘im 4 marta ortishi kerak: 400 pF. "
  "Parallel ulashda sig‘imlar qo‘shiladi: qo‘shimcha 400 − 100 = 300 pF. "
  "λ ni C ga proporsional deb olish 100 pF degan xato javob beradi. "
  "400 pF — umumiy sig‘im, qo‘shimchasi emas.",
  "653–659", ["fzi_113", "fzi_122"])

M("Sig‘imi 2 μF bo‘lgan kondensator 100 V gacha zaryadlanib, induktivligi 0,5 H bo‘lgan g‘altakka ulandi. Konturdagi "
  "tok kuchining eng katta qiymatini toping. Qarshilik yo‘q.",
  "100*(2e-6/0.5)**0.5", ["100*(2e-6/0.5)**0.5/2", "100*(2e-6/0.5)**0.5*2", "100*2e-6/0.5"], "A",
  "Energiya saqlanishi: CU²/2 = LI²/2. "
  "I_max = U√(C/L) = 100·√(4·10⁻⁶) = 0,2 A. "
  "Ildizni unutish (4·10⁻⁴ A) energiya emas, zaryad bilan adashtirishdan kelib chiqadi. "
  "Tok eng katta bo‘lgan paytda kondensator zaryadsiz bo‘ladi.",
  "622–627", ["fzi_114"])

M("Ideal tebranish konturida kondensatordagi eng katta zaryad 20 μC. Kondensator elektr maydon energiyasi g‘altak "
  "magnit maydon energiyasidan 3 marta katta bo‘lgan paytda kondensator zaryadi qancha?",
  "20*3**0.5/2", ["20*3/4", "20/2", "20/2**0.5"], "μC",
  "To‘liq energiya W = q_m²/(2C), shartga ko‘ra elektr energiya W_e = 3W/4. "
  "q²/(2C) = (3/4)·q_m²/(2C), bundan q = q_m√3/2 ≈ 17,3 μC. "
  "Energiyani zaryadga chiziqli bog‘liq deb olish 15 μC beradi. "
  "14,1 μC — energiyalar teng bo‘lgan holat.",
  "622–627", ["fzi_114", "fzi_112"])

M("Induktivligi 1 mH bo‘lgan g‘altak va sig‘imi 4 μF bo‘lgan kondensatordan iborat konturda kondensator zaryadi eng "
  "katta qiymatidan birinchi marta nolgacha kamayishi uchun qancha vaqt o‘tadi?",
  "2*pi*(1e-3*4e-6)**0.5/4*1e6", ["2*pi*(1e-3*4e-6)**0.5*1e6", "2*pi*(1e-3*4e-6)**0.5/2*1e6", "2*pi*(1e-3*4e-6)**0.5/8*1e6"], "μs",
  "Davr T = 2π√(LC) = 2π·2·10⁻⁴ ≈ 397 μs. "
  "Zaryad eng katta qiymatdan nolgacha davrning to‘rtdan birida kamayadi: T/4 ≈ 99 μs. "
  "T/2 (199 μs) — zaryad qayta eng katta (teskari ishorali) bo‘lguncha vaqt. "
  "Bu paytda butun energiya g‘altak magnit maydonida bo‘ladi.",
  "622–627", ["fzi_112", "fzi_113"])

M("Tebranish konturida kondensator zaryadi q = 2·10⁻⁶ cos(1000πt) qonun bo‘yicha o‘zgaradi (XBS da). Konturdagi tok "
  "kuchining amplitudasini toping.",
  "2e-6*1000*pi*1000", ["2e-6*1000*1000", "2e-6*1000*pi*1000/2", "2e-6*1000*pi*1000*2"], "mA",
  "Tok — zaryadning vaqt bo‘yicha hosilasi: I_m = q_m·ω. "
  "ω = 1000π rad/s, I_m = 2·10⁻⁶·3142 ≈ 6,28·10⁻³ A = 6,28 mA. "
  "π ni tushirib qoldirish 2 mA beradi. "
  "Tok kosinus emas, sinus qonuni bo‘yicha o‘zgaradi — u zaryaddan chorak davr oldinda.",
  "622–627", ["fzi_112"])

M("Rezistorga qo‘yilgan kuchlanish u = 311 sin(100πt) qonun bo‘yicha o‘zgaradi (XBS da). Rezistor qarshiligi 100 Ω. "
  "Rezistorda ajraladigan o‘rtacha quvvatni toping.",
  "(311/2**0.5)**2/100", ["311**2/100", "311*(311/2**0.5)/100", "(311/2**0.5)**2/100/2"], "W",
  "Ta’sir etuvchi kuchlanish U = U_m/√2 ≈ 220 V. "
  "O‘rtacha quvvat P = U²/R ≈ 484 W. "
  "Amplituda qiymatini qo‘yish (967 W) quvvatni ikki baravar oshiradi — bu faqat eng katta oniy quvvat. "
  "Maishiy tarmoq kuchlanishi 220 V aynan ta’sir etuvchi qiymat.",
  "628–633", ["fzi_116", "fzi_115"])

M("Neon lampa kuchlanish 156 V ga yetganda yonadi va undan pasayganda o‘chadi. Lampa ta’sir etuvchi kuchlanishi 220 V, "
  "chastotasi 50 Hz bo‘lgan tarmoqqa ulandi. Bir davr davomida lampa qancha vaqt yonib turadi?",
  "0.02*2/3*1000", ["0.02/2*1000", "0.02/3*1000", "0.02*5/6*1000"], "ms",
  "Kuchlanish amplitudasi 220√2 ≈ 311 V, yonish sharti |sin ωt| ≥ 156/311 ≈ 0,5. "
  "Har yarim davrda bu shart 30° dan 150° gacha, ya’ni yarim davrning 2/3 qismida bajariladi. "
  "Bir davrda yonish vaqti (2/3)·20 ms ≈ 13,3 ms. "
  "Faqat bitta yarim davrni hisobga olish 6,67 ms beradi — lampa ikkala ishorada ham yonadi.",
  "628–633", ["fzi_115", "fzi_102"])

M("Generator ramkasi 100 ta o‘ramdan iborat, yuzi 400 sm², u induksiyasi 0,1 T bo‘lgan maydonda sekundiga 50 marta "
  "aylanadi. Generator EYuK ining amplitudasini toping.",
  "100*0.1*0.04*2*pi*50", ["100*0.1*0.04*50", "100*0.1*0.04*2*pi*50/2**0.5", "100*0.1*0.04*2*pi*50*2"], "V",
  "Aylanuvchi ramkada E = NBSω sin ωt, amplituda E_m = NBSω. "
  "ω = 2π·50 ≈ 314 rad/s, E_m = 100·0,1·0,04·314 ≈ 126 V. "
  "Chastota ν ni ω o‘rniga qo‘yish 20 V beradi. "
  "88,9 V — ta’sir etuvchi qiymat, amplituda emas.",
  "628–633", ["fzi_115", "fzi_109"])

M("Sig‘imi 10 μF bo‘lgan kondensatorning 50 Hz chastotali o‘zgaruvchan tokdagi sig‘im qarshiligini toping.",
  "1/(2*pi*50*10e-6)", ["1/(50*10e-6)", "2*pi*50*10e-6", "1/(2*pi*50*10e-6)/2"], "Ω",
  "Sig‘im qarshiligi X_C = 1/(ωC) = 1/(2πνC). "
  "X_C = 1/(314·10⁻⁵) ≈ 318 Ω. "
  "ω o‘rniga ν ni qo‘yish (2000 Ω) 2π marta xato. "
  "Chastota ortsa, kondensator qarshiligi kamayadi — o‘zgarmas tokni u umuman o‘tkazmaydi.",
  "634–639", ["fzi_117"])

M("Induktivligi 0,5 H bo‘lgan, aktiv qarshiligi hisobga olinmaydigan g‘altak 220 V, 50 Hz tarmoqqa ulandi. Undan "
  "o‘tayotgan tokning ta’sir etuvchi qiymatini toping.",
  "220/(2*pi*50*0.5)", ["220/(50*0.5)", "220*2**0.5/(2*pi*50*0.5)", "220/(2*pi*50*0.5)/2"], "A",
  "Induktiv qarshilik X_L = ωL = 314·0,5 ≈ 157 Ω. "
  "I = U/X_L ≈ 1,4 A. "
  "ν ni ω o‘rniga qo‘yish 8,8 A beradi. "
  "1,98 A — tok amplitudasi; savolda ta’sir etuvchi qiymat so‘ralgan.",
  "634–639", ["fzi_118"])

M("Ketma-ket RLC zanjirda R = 40 Ω, X_L = 80 Ω, X_C = 50 Ω. Zanjirga 100 V ta’sir etuvchi kuchlanish berildi. "
  "Tok kuchining ta’sir etuvchi qiymatini toping.",
  "100/(40**2+(80-50)**2)**0.5", ["100/(40+80+50)", "100/40", "100/(40**2+(80+50)**2)**0.5"], "A",
  "To‘liq qarshilik Z = √(R² + (X_L − X_C)²) = √(1600 + 900) = 50 Ω. "
  "I = 100/50 = 2 A. "
  "Qarshiliklarni arifmetik qo‘shish (0,59 A) fazalar farqini unutishdir. "
  "Induktiv va sig‘im qarshiliklari bir-birini qisman kompensatsiyalaydi.",
  "640–646", ["fzi_119"])

M("Induktivligi 0,1 H bo‘lgan g‘altak va sig‘imi 10 μF bo‘lgan kondensator ketma-ket ulangan. Zanjirda rezonans "
  "qanday chastotada kuzatiladi?",
  "1/(2*pi*(0.1*10e-6)**0.5)", ["1/((0.1*10e-6)**0.5)", "50", "1/(2*pi*(0.1*10e-6)**0.5)*2"], "Hz",
  "Rezonansda X_L = X_C, ya’ni ω₀ = 1/√(LC) = 1000 rad/s. "
  "Chastota ν₀ = ω₀/(2π) ≈ 159 Hz. "
  "1000 Hz — siklik chastotani hertsda yozish xatosi. "
  "Rezonans chastota aktiv qarshilikka bog‘liq emas.",
  "640–646", ["fzi_119", "fzi_054"])

M("Ketma-ket zanjirda aktiv qarshilik 60 Ω, reaktiv qarshiliklar ayirmasi 80 Ω. Zanjirga 220 V ta’sir etuvchi kuchlanish "
  "berilgan. Zanjirda ajraladigan o‘rtacha quvvatni toping.",
  "(220/(60**2+80**2)**0.5)**2*60", ["220*220/(60**2+80**2)**0.5", "(220/(60**2+80**2)**0.5)**2*80", "220**2/60"], "W",
  "Z = √(60² + 80²) = 100 Ω, I = 2,2 A. "
  "Quvvat faqat aktiv qarshilikda ajraladi: P = I²R = 4,84·60 ≈ 290 W, cos φ = 0,6. "
  "UI = 484 W — to‘liq quvvat, o‘rtacha quvvat emas. "
  "Reaktiv elementlar energiyani to‘plab, qaytarib beradi va o‘rtacha quvvat iste’mol qilmaydi.",
  "640–646", ["fzi_119", "fzi_116"])

M("Ketma-ket RLC zanjirda R = 10 Ω, L = 0,1 H, C = 10 μF. Zanjirga rezonans chastotasidagi 20 V ta’sir etuvchi kuchlanish "
  "berildi. G‘altakdagi kuchlanishni toping.",
  "20/10*1000*0.1", ["20", "20/2", "0"], "V",
  "Rezonansda Z = R, tok I = 20/10 = 2 A. "
  "Rezonans siklik chastotasi ω₀ = 1/√(LC) = 1000 rad/s, X_L = 100 Ω. "
  "U_L = IX_L = 200 V — manba kuchlanishidan 10 marta katta. "
  "Bu kuchlanish rezonansi: U_L va U_C teng va qarama-qarshi fazada, shuning uchun yig‘indisi nol.",
  "640–646", ["fzi_119", "fzi_054"])

M("Transformatorning birlamchi chulg‘amida 1100 o‘ram, ikkilamchisida 50 o‘ram bor. Birlamchi chulg‘am 220 V ga ulangan. "
  "Ikkilamchi chulg‘am qarshiligi 0,2 Ω, unga 4,8 Ω li yuklama ulangan. Yuklamadagi kuchlanishni toping.",
  "220*50/1100*4.8/(4.8+0.2)", ["220*50/1100", "220*1100/50*4.8/5", "220*50/1100*0.2/5"], "V",
  "Ikkilamchi chulg‘amdagi EYuK E₂ = 220·50/1100 = 10 V. "
  "Chulg‘am ichki manba kabi: I = 10/(4,8 + 0,2) = 2 A. "
  "Yuklamadagi kuchlanish U = 2·4,8 = 9,6 V. "
  "10 V — salt yurishdagi kuchlanish; yuklama ulanganda u chulg‘am qarshiligi hisobiga kamayadi.",
  "647–652", ["fzi_120", "fzi_096"])

M("Transformator birlamchi chulg‘amiga 220 V berilgan va undan 2 A tok o‘tmoqda. Ikkilamchi chulg‘amda 12 V, 30 A. "
  "Transformatorning FIK ini toping.",
  "12*30/(220*2)*100", ["220*2/(12*30)*100", "12/220*100", "(1-12*30/(220*2))*100"], "%",
  "Foydali quvvat P₂ = 12·30 = 360 W, sarflangan quvvat P₁ = 220·2 = 440 W. "
  "η = 360/440 ≈ 81,8 %. "
  "Nisbatni teskari olish 100 % dan katta, ya’ni mumkin bo‘lmagan natija beradi. "
  "Yo‘qotish 18,2 % — chulg‘amlar qizishi va o‘zakdagi uyurma toklar.",
  "647–652", ["fzi_120", "fzi_041"], yoz=PCT)

M("Ideal kuchaytiruvchi transformator 220 V ni 11 kV ga oshiradi. Ikkilamchi chulg‘amdagi tok 0,5 A. Birlamchi "
  "chulg‘amdagi tokni toping.",
  "0.5*11000/220", ["0.5*220/11000", "0.5", "0.5*11000/220/2"], "A",
  "Ideal transformatorda quvvat saqlanadi: U₁I₁ = U₂I₂. "
  "I₁ = 0,5·11 000/220 = 25 A. "
  "Kuchlanish oshganda tok shuncha marta kamayadi — ikkilamchi chulg‘amda tok kichik. "
  "Nisbatni teskari olish (0,01 A) energiya saqlanishiga zid.",
  "647–652", ["fzi_120"])

M("Radiolokator sekundiga 1000 ta impuls yuboradi. Qaytgan signal keyingi impulsdan oldin kelishi kerak bo‘lsa, "
  "lokatorning eng katta ta’sir masofasi qancha? c = 3·10⁸ m/s.",
  "3e8/(2*1000)/1000", ["3e8/1000/1000", "3e8/(4*1000)/1000", "3e8/(2*1000)/1000/10"], "km",
  "Impulslar orasidagi vaqt 1/1000 s = 1 ms. "
  "Signal shu vaqtda nishongacha borib-qaytishi kerak: 2R = c·t, R = 3·10⁸·10⁻³/2 = 150 km. "
  "Borib-qaytishni hisobga olmaslik 300 km beradi. "
  "Uzoqroq nishonlarni ko‘rish uchun impuls chastotasini kamaytirish kerak.",
  "653–659", ["fzi_122"])

M("Priyomnik konturidagi g‘altak induktivligi 2 μH, kondensator sig‘imi 50 pF. Priyomnik qanday to‘lqin uzunligiga "
  "sozlangan? c = 3·10⁸ m/s.",
  "2*pi*3e8*(2e-6*50e-12)**0.5", ["3e8*(2e-6*50e-12)**0.5", "2*pi*3e8*(2e-6*50e-12)**0.5*10", "2*pi*3e8*(2e-6*50e-12)**0.5/10"], "m",
  "Rezonans sharti: kontur xususiy chastotasi to‘lqin chastotasiga teng. "
  "λ = cT = 2πc√(LC) = 6,28·3·10⁸·10⁻⁸ ≈ 18,8 m. "
  "2π ni tushirib qoldirish 3 m beradi. "
  "Bu qisqa to‘lqinlar diapazoni.",
  "653–659", ["fzi_121", "fzi_113"])

M("Chastotasi 300 MHz bo‘lgan elektromagnit to‘lqin suvga o‘tdi; shu chastotada suvning dielektrik singdiruvchanligi 81 "
  "(μ = 1). Suvdagi to‘lqin uzunligini toping.",
  "3e8/300e6/81**0.5*100", ["3e8/300e6*100", "3e8/300e6/81*100", "3e8/300e6*81**0.5*100"], "sm",
  "Muhitda EM to‘lqin tezligi v = c/√(εμ) = c/9. "
  "Chastota o‘zgarmaydi, shuning uchun λ = λ₀/9 = 1 m/9 ≈ 11,1 sm. "
  "ε ga bo‘lish (1,23 sm) ildizni unutishdir. "
  "100 sm — vakuumdagi to‘lqin uzunligi.",
  "653–659", ["fzi_121"])

M("Tebranish konturida kondensator zaryadining vaqtga bog‘liqlik grafigi berilgan. Konturdagi tok kuchining eng katta "
  "qiymatini toping.",
  "4e-6*2*pi/2e-3*1000", ["4e-6/2e-3*1000", "4e-6*pi/2e-3*1000", "4e-6*4*pi/2e-3*1000"], "mA",
  "Grafikdan zaryad amplitudasi 4 μC, davr 2 ms. "
  "ω = 2π/T ≈ 3142 rad/s, I_m = q_mω ≈ 12,6 mA. "
  "Zaryadni davrga bo‘lish (2 mA) 2π ko‘paytuvchisini unutishdir. "
  "Tok eng katta bo‘lgan paytlarda grafik vaqt o‘qini kesib o‘tadi.",
  "622–627", ["fzi_112", "fzi_114"],
  rasm={"tur": "grafik", "x": "t, ms", "y": "q, μC", "x_min": 0, "x_max": 4, "y_min": -5, "y_max": 5,
        "qadam_x": 0.5, "qadam_y": 1,
        "chiziqlar": [{"nuqtalar": [[round(i * 0.1, 2), round(4 * math.cos(math.pi * i * 0.1), 3)] for i in range(41)], "nom": "q"}]})

M("50 Ω li rezistordan o‘tayotgan o‘zgaruvchan tok kuchining vaqtga bog‘liqlik grafigi berilgan. Rezistorda ajraladigan "
  "o‘rtacha quvvatni toping.",
  "2**2/2*50", ["2**2*50", "2*50/2**0.5", "2**2/4*50"], "W",
  "Grafikdan tok amplitudasi 2 A, ta’sir etuvchi qiymati 2/√2 ≈ 1,41 A. "
  "O‘rtacha quvvat P = I²R = 2·50 = 100 W. "
  "Amplitudani qo‘yish (200 W) eng katta oniy quvvatni beradi. "
  "Quvvat davr chastotasiga bog‘liq emas.",
  "628–633", ["fzi_116"],
  rasm={"tur": "grafik", "x": "t, ms", "y": "i, A", "x_min": 0, "x_max": 40, "y_min": -3, "y_max": 3,
        "qadam_x": 5, "qadam_y": 1,
        "chiziqlar": [{"nuqtalar": [[i, round(2 * math.sin(2 * math.pi * i / 20), 3)] for i in range(41)], "nom": "i"}]})

M("G‘altak 12 V o‘zgarmas kuchlanishga ulanganda undan 4 A, 12 V ta’sir etuvchi kuchlanishli 50 Hz o‘zgaruvchan "
  "kuchlanishga ulanganda 2,4 A tok o‘tdi. G‘altak induktivligini toping.",
  "((12/2.4)**2-(12/4)**2)**0.5/(2*pi*50)*1000", ["(12/2.4)/(2*pi*50)*1000", "(12/4)/(2*pi*50)*1000", "((12/2.4)**2-(12/4)**2)**0.5/50*1000"], "mH",
  "O‘zgarmas tokda faqat aktiv qarshilik ishlaydi: R = 12/4 = 3 Ω. "
  "O‘zgaruvchan tokda to‘liq qarshilik Z = 12/2,4 = 5 Ω, demak X_L = √(25 − 9) = 4 Ω. "
  "L = X_L/ω = 4/314 ≈ 12,7 mH. "
  "Z ni induktiv qarshilik deb olish (15,9 mH) aktiv qarshilikni unutishdir.",
  "634–639", ["fzi_118", "fzi_119"])

M("Kondensator o‘zgaruvchan kuchlanishli manbaga ulangan, chastota 50 Hz bo‘lganda undan 0,5 A tok o‘tadi. Kuchlanishning "
  "ta’sir etuvchi qiymati o‘zgarmagan holda chastota 200 Hz ga oshirildi. Tok qancha bo‘ladi?",
  "0.5*200/50", ["0.5*50/200", "0.5", "0.5*(200/50)**0.5"], "A",
  "Kondensator qarshiligi X_C = 1/(ωC) chastotaga teskari proporsional. "
  "Chastota 4 marta oshsa, qarshilik 4 marta kamayadi, tok esa 4 marta ortadi: 2 A. "
  "G‘altak bilan adashtirish teskari natija (0,125 A) beradi. "
  "Shuning uchun kondensator yuqori chastotali signallarni yaxshi o‘tkazadi.",
  "634–639", ["fzi_117"])

M("Sig‘imi 10 μF bo‘lgan kondensatorli real tebranish konturida boshida kondensator kuchlanishi 100 V edi. Bir necha "
  "tebranishdan keyin kuchlanish amplitudasi 80 V gacha kamaydi. Shu vaqt ichida qancha energiya issiqlikka aylandi?",
  "10e-6*(100**2-80**2)/2*1000", ["10e-6*(100-80)**2/2*1000", "10e-6*100**2/2*1000", "10e-6*80**2/2*1000"], "mJ",
  "Kontur energiyasi kuchlanish amplitudasi orqali W = CU_m²/2. "
  "ΔW = 10⁻⁵·(10 000 − 6400)/2 = 0,018 J = 18 mJ. "
  "Kuchlanish farqini kvadratga oshirish (2 mJ) kvadratlar ayirmasini buzadi. "
  "Energiya g‘altak va simlar qarshiligida issiqlikka aylanadi — tebranishlar so‘nadi.",
  "622–627", ["fzi_114", "fzi_094"])

M("Ideal tebranish konturida kondensatordagi eng katta kuchlanish 10 V, C = 1 μF, L = 10 mH. Kondensator kuchlanishi "
  "6 V bo‘lgan paytdagi tok kuchini toping.",
  "(1e-6/10e-3*(10**2-6**2))**0.5*1000", ["(1e-6/10e-3)**0.5*10*1000", "(1e-6/10e-3)**0.5*(10-6)*1000", "(1e-6/10e-3)**0.5*6*1000"], "mA",
  "Energiya saqlanishi: CU_m²/2 = Cu²/2 + LI²/2. "
  "I = √(C/L·(U_m² − u²)) = √(10⁻⁴·64) = 0,08 A = 80 mA. "
  "100 mA — eng katta tok, u kondensator zaryadsiz bo‘lgan paytga tegishli. "
  "Tokni kuchlanishlar farqiga proporsional deb olish (40 mA) — tipik xato.",
  "622–627", ["fzi_114"])

M("220 V, 50 Hz tarmoqqa 100 Ω li rezistor ideal diod orqali ulandi (bir yarim davrli to‘g‘rilagich). Rezistorda "
  "ajraladigan o‘rtacha quvvatni toping.",
  "220**2/100/2", ["220**2/100", "220**2/100/4", "220**2/100/2**0.5"], "W",
  "Diodsiz rezistorda 220²/100 = 484 W ajralar edi. "
  "Diod tokni faqat har davrning yarmida o‘tkazadi, qolgan yarmida tok yo‘q. "
  "O‘rtacha quvvat 484/2 = 242 W. "
  "Quvvatni √2 ga bo‘lish (342 W) — ta’sir etuvchi qiymat bilan adashtirish.",
  "628–633", ["fzi_116", "fzi_099"])

M("Ketma-ket RLC zanjirda voltmetrlar rezistorda 30 V, g‘altakda 70 V, kondensatorda 30 V ni ko‘rsatdi. Zanjirga "
  "berilgan kuchlanishning ta’sir etuvchi qiymatini toping.",
  "(30**2+(70-30)**2)**0.5", ["30+70+30", "70", "70-30"], "V",
  "Elementlardagi kuchlanishlar fazada siljigan: U_L va U_C qarama-qarshi, U_R ularga 90° siljigan. "
  "U = √(U_R² + (U_L − U_C)²) = √(900 + 1600) = 50 V. "
  "Arifmetik yig‘indi (130 V) vektor diagrammani e’tiborsiz qoldiradi. "
  "Shuning uchun alohida elementlardagi kuchlanish umumiy kuchlanishdan katta bo‘lishi mumkin.",
  "640–646", ["fzi_119"])

M("Yer sirtidagi stansiya geostatsionar yo‘ldosh orqali radiosignal yubordi; yo‘ldosh signalni darhol boshqa stansiyaga "
  "uzatdi. Yo‘ldosh balandligi 36 000 km, stansiyalar yo‘ldosh ostida deb olinsin. Signal qancha vaqtda yetib boradi? "
  "c = 3·10⁸ m/s.",
  "2*36e6/3e8", ["36e6/3e8", "4*36e6/3e8", "2*36e3/3e8"], "s",
  "Signal yo‘ldoshgacha va undan qaytib 2·36 000 km yo‘l bosadi. "
  "t = 7,2·10⁷/3·10⁸ = 0,24 s. "
  "Faqat bir yo‘nalishni olish 0,12 s beradi. "
  "Shuning uchun yo‘ldosh orqali suhbatda savol va javob orasida yarim sekunddan ko‘proq kechikish seziladi.",
  "653–659", ["fzi_122", "fzi_121"])

yoz(13)
