# -*- coding: utf-8 -*-
"""11-bo‘lim. TURLI MUHITLARDA ELEKTR TOKI — 30 ta MS+ masala."""
from umumiy import M, yoz, f

C = lambda x: f(x, 3) + " °C"

M("Mis simning qarshiligi 20 °C da 50 Ω. 320 °C da uning qarshiligi qancha bo‘ladi? Misning qarshilik temperatura "
  "koeffitsiyenti 0 °C ga nisbatan 0,004 K⁻¹.",
  "50/(1+0.004*20)*(1+0.004*320)", ["50*(1+0.004*300)", "50*(1+0.004*320)", "50"], "Ω",
  "R = R₀(1 + αt) formulasidagi R₀ — 0 °C dagi qarshilik: R₀ = 50/1,08 ≈ 46,3 Ω. "
  "320 °C da R = 46,3·2,28 ≈ 106 Ω. "
  "20 °C dagi qiymatni R₀ deb olish 110 Ω yoki 114 Ω degan noto‘g‘ri natija beradi. "
  "Mis qizdirilganda qarshilik ortadi, chunki kristall panjara tebranishlari kuchayadi.",
  "556–562", ["fzi_098"])

M("Volfram tolali lampaning 20 °C dagi qarshiligi 40 Ω. 220 V da u 100 W quvvat iste’mol qiladi. Ishchi holatda tola "
  "temperaturasini toping. Volfram uchun α = 0,0048 K⁻¹ (0 °C ga nisbatan).",
  "(220**2/100/(40/(1+0.0048*20))-1)/0.0048", ["(220**2/100/40-1)/0.0048", "(220**2/100/(40/(1+0.0048*20))-1)/0.0048+273", "(220**2/100/(40/(1+0.0048*20))-1)/0.0048/2"], "°C",
  "Ishchi qarshilik R = U²/P = 484 Ω, 0 °C dagi qarshilik R₀ = 40/1,096 ≈ 36,5 Ω. "
  "1 + αt = 484/36,5 ≈ 13,3, bundan t ≈ 2550 °C. "
  "20 °C dagi qarshilikni R₀ deb olish ≈ 2310 °C beradi. "
  "Kelvinga o‘tkazilgan qiymat (≈ 2830) selsiyda so‘ralgan javob emas.",
  "556–562", ["fzi_098", "fzi_093"], yoz=C)

M("Volfram tolali lampaning qarshiligi sovuq holatda 40 Ω, ishchi holatda 484 Ω. Lampa 220 V tarmoqqa ulangan paytda undan qanday tok o‘tadi?",
  "220/40", ["220/484", "220/40/2", "220/40*2"], "A",
  "Ulangan paytda tola hali sovuq, qarshiligi 40 Ω: I = 220/40 = 5,5 A. "
  "Ishchi tok esa 220/484 ≈ 0,45 A — 12 marta kichik. "
  "Shuning uchun lampalar ko‘pincha aynan yoqilgan paytda kuyadi. "
  "Nominal tokni javob deb olish metall qarshiligining temperaturaga bog‘liqligini unutishdir.",
  "556–562", ["fzi_098", "fzi_103"])

M("Mis kuporosi eritmasidan 1 soat davomida 2 A tok o‘tdi. Katodda qancha mis ajraladi? Misning elektrokimyoviy "
  "ekvivalenti 3,3·10⁻⁷ kg/C.",
  "3.3e-7*2*3600*1000", ["3.3e-7*2*60*1000", "3.3e-7*2*3600*1000*2", "3.3e-7*3600*1000"], "g",
  "Faradeyning birinchi qonuni: m = kIt. "
  "m = 3,3·10⁻⁷·2·3600 ≈ 2,38·10⁻³ kg ≈ 2,38 g. "
  "Vaqtni minutda olish 60 marta kichik natija beradi. "
  "Ajralgan modda massasi zanjirdan o‘tgan zaryadga proporsional.",
  "563–567", ["fzi_101"])

M("Nikelning elektrokimyoviy ekvivalentini toping. Molyar massasi 58,7 g/mol, valentligi 2, Faradey doimiysi 96 500 C/mol.",
  "0.0587/(2*96500)", ["0.0587/96500", "0.0587/(4*96500)", "58.7/(2*96500)"], "kg/C",
  "Faradeyning ikkinchi qonuni: k = M/(nF). "
  "k = 0,0587/(2·96 500) ≈ 3,04·10⁻⁷ kg/C. "
  "Valentlikni hisobga olmaslik ikki baravar katta qiymat beradi. "
  "Molyar massani grammda qoldirish 1000 marta xato.",
  "563–567", ["fzi_101"])

M("Yuzi 100 sm² bo‘lgan buyumga qalinligi 50 μm nikel qatlam qoplash kerak. Tok kuchi 2 A, nikelning elektrokimyoviy "
  "ekvivalenti 3,04·10⁻⁷ kg/C, zichligi 8900 kg/m³. Jarayon qancha davom etadi?",
  "8900*1e-2*50e-6/(3.04e-7*2)/3600", ["8900*1e-2*50e-6/(3.04e-7)/3600", "8900*1e-2*50e-6/(3.04e-7*2)/3600/2", "8900*1e-4*50e-6/(3.04e-7*2)/3600*100/10"], "soat",
  "Qoplama massasi m = ρSd = 8900·10⁻²·5·10⁻⁵ ≈ 4,45·10⁻³ kg. "
  "t = m/(kI) = 4,45·10⁻³/(3,04·10⁻⁷·2) ≈ 7320 s ≈ 2,03 soat. "
  "Tok kuchini hisobga olmaslik vaqtni ikki baravar oshiradi. "
  "Yuzani sm² dan m² ga to‘g‘ri o‘tkazish shart: 100 sm² = 10⁻² m².",
  "563–567", ["fzi_101", "fzi_015"])

M("Alyuminiy elektroliz yo‘li bilan 5 V kuchlanishda olinadi. 1 kg alyuminiy olish uchun qancha elektr energiya "
  "sarflanadi? Alyuminiyning elektrokimyoviy ekvivalenti 9,3·10⁻⁸ kg/C.",
  "1*5/9.3e-8/3.6e6", ["1*5/9.3e-8/1e6", "1*5/9.3e-8/3.6e6/2", "1*5/9.3e-8/3.6e6*2"], "kW·soat",
  "Kerakli zaryad q = m/k ≈ 1,08·10⁷ C. "
  "Energiya W = qU ≈ 5,38·10⁷ J. "
  "1 kW·soat = 3,6·10⁶ J, demak W ≈ 14,9 kW·soat. "
  "53,8 — megajoullardagi qiymat, uni kW·soat deb yozish birlik xatosi.",
  "563–567", ["fzi_101", "fzi_093"])

M("Kumush nitrat eritmasi elektrolizida har bir kulon zaryad 1,118 mg kumush ajratadi. Kumushning molyar massasi "
  "108 g/mol, valentligi 1, e = 1,6·10⁻¹⁹ C. Shu ma’lumotlardan Avogadro sonini toping.",
  "0.108/(1.118e-6*1.6e-19)", ["0.108/(1.118e-6*1.6e-19)*1000", "0.108/(2*1.118e-6*1.6e-19)", "0.108/(1.118e-6*1.6e-19)*2"], "mol⁻¹",
  "Bir mol kumush ajralishi uchun q = M/k = 0,108/1,118·10⁻⁶ ≈ 96 600 C kerak — bu Faradey doimiysi. "
  "Har bir ion bitta elementar zaryad olib o‘tadi: N_A = F/e ≈ 6,04·10²³ mol⁻¹. "
  "Valentlikni 2 deb olish natijani ikki baravar kamaytiradi. "
  "Elektroliz tarixan elementar zaryadning mavjudligini isbotlagan dalillardan biri.",
  "563–567", ["fzi_101", "fzi_057"])

M("Vakuumli diodda to‘yinish toki 10 mA. Katod har sekundda nechta elektron chiqaradi? e = 1,6·10⁻¹⁹ C.",
  "0.01/1.6e-19", ["0.01/1.6e-19/1000", "0.01*1.6e-19", "0.01/1.6e-19*1000"], "ta",
  "To‘yinish holatida katoddan chiqqan barcha elektronlar anodga yetib boradi. "
  "N = I/e = 0,01/1,6·10⁻¹⁹ = 6,25·10¹⁶ ta. "
  "Milliamperni amperga o‘tkazmaslik 1000 marta xato beradi. "
  "To‘yinish toki katod temperaturasiga bog‘liq, anod kuchlanishiga emas.",
  "568–572", ["fzi_100"])

M("Elektron-nur trubkasida anod kuchlanishi 10 kV, nur toki 1 mA. Ekranga bir minutda qancha energiya keladi?",
  "10e3*1e-3*60", ["10e3*1e-3", "10e3*1e-3*60*10", "10e3*1e-3*60/10"], "J",
  "Har bir elektron eU energiya oladi, sekundiga I/e ta elektron keladi: quvvat P = UI = 10 W. "
  "Bir minutda W = 10·60 = 600 J. "
  "10 J — bir sekunddagi energiya. "
  "Bu energiya ekranni qizdiradi va lyuminoforni yoritadi.",
  "568–572", ["fzi_100", "fzi_093"])

M("Havoda elektronning erkin yugurish yo‘li 5 μm, molekulaning ionlanish energiyasi 15 eV. Elektron zarbli ionlash "
  "boshlanishi uchun maydon kuchlanganligi kamida qancha bo‘lishi kerak?",
  "15/5e-6", ["15*5e-6", "15/5e-6/1000", "15/5e-6/2"], "V/m",
  "Elektron erkin yugurish yo‘lida maydondan eEλ energiya oladi. "
  "Ionlash uchun eEλ ≥ W_i, ya’ni E ≥ 15 V/5·10⁻⁶ m = 3·10⁶ V/m. "
  "Bu qiymat havoning teshilish kuchlanganligiga mos keladi. "
  "Ko‘paytirish (7,5·10⁻⁵) birliklar bo‘yicha ma’nosiz natija beradi.",
  "568–572", ["fzi_102"])

M("Ionlovchi nurlanish plastinkalar orasidagi 100 sm³ havoda har sekundda har sm³ da 10⁹ juft ion hosil qiladi. "
  "To‘yinish tokini toping. e = 1,6·10⁻¹⁹ C.",
  "1e9*100*1.6e-19*1e9", ["2*1e9*100*1.6e-19*1e9", "1e9*1.6e-19*1e9", "1e9*100*1.6e-19*1e9*1000"], "nA",
  "To‘yinishda hosil bo‘lgan barcha ionlar plastinkalarga yetadi. "
  "Bir juft ion zanjirdan bitta elementar zaryad o‘tkazadi: musbat ion katodga, manfiy anodga borib, birgalikda bitta e ni tashiydi. "
  "I = 10⁹·100·1,6·10⁻¹⁹ = 1,6·10⁻⁸ A = 16 nA. "
  "Har juftni 2e deb olish (32 nA) zaryadni ikki marta hisoblashdir.",
  "568–572", ["fzi_102"])

M("Kremniy diod (ochilish kuchlanishi 0,7 V) 100 Ω li rezistor bilan ketma-ket ulanib, to‘g‘ri yo‘nalishda 5 V li "
  "manbaga ulandi. Zanjirdagi tokni toping. Diodning ochiq holatdagi qarshiligi hisobga olinmasin.",
  "(5-0.7)/100*1000", ["5/100*1000", "(5+0.7)/100*1000", "0"], "mA",
  "Ochiq diodda deyarli o‘zgarmas 0,7 V kuchlanish tushadi, qolgani rezistorga to‘g‘ri keladi. "
  "I = (5 − 0,7)/100 = 0,043 A = 43 mA. "
  "Diodni oddiy sim deb olish 50 mA beradi. "
  "Teskari ulanganda tok deyarli nolga teng bo‘lardi.",
  "573–579", ["fzi_099"])

M("Kremniyda atomlar konsentratsiyasi 5·10²⁸ m⁻³. Unga har million atomga bitta mishyak atomi kiritildi; har bir "
  "mishyak atomi bitta erkin elektron beradi. Kristalldagi erkin elektronlar konsentratsiyasini toping.",
  "5e28/1e6", ["5e28", "5e28/1e6/1e6", "5e28*1e6"], "m⁻³",
  "Mishyak besh valentli — donor kirishma: har atom bitta elektron beradi. "
  "Kirishma atomlari konsentratsiyasi 5·10²⁸/10⁶ = 5·10²² m⁻³, erkin elektronlar ham shuncha. "
  "Bu toza kremniydagi xususiy konsentratsiyadan (~10¹⁶ m⁻³) millionlab marta ko‘p. "
  "Shuning uchun juda oz kirishma ham o‘tkazuvchanlikni keskin oshiradi va n-tur yarimo‘tkazgich hosil bo‘ladi.",
  "573–579", ["fzi_099"])

M("Metall o‘tkazgich qarshiligining temperaturaga bog‘liqlik grafigi berilgan. Metallning qarshilik temperatura "
  "koeffitsiyentini toping.",
  "(56-40)/(40*100)", ["(56-40)/(56*100)", "(56-40)/100", "(56-40)/40/10"], "K⁻¹",
  "Grafikdan R₀ = 40 Ω (0 °C da), 100 °C da R = 56 Ω. "
  "α = (R − R₀)/(R₀t) = 16/(40·100) = 0,004 K⁻¹. "
  "Maxrajga oxirgi qarshilikni qo‘yish (0,0029 K⁻¹) ta’rifga zid. "
  "Grafik qiyaligi (0,16 Ω/K) — α emas, uni R₀ ga bo‘lish kerak.",
  "556–562", ["fzi_098"],
  rasm={"tur": "grafik", "x": "t, °C", "y": "R, Ω", "x_min": 0, "x_max": 120, "y_min": 30, "y_max": 60,
        "qadam_x": 20, "qadam_y": 5, "chiziqlar": [{"nuqtalar": [[0, 40], [100, 56], [120, 59.2]], "nom": "R"}]})

M("Mis kuporosi eritmasidan o‘tayotgan tok kuchining vaqtga bog‘liqlik grafigi berilgan. Shu vaqt ichida katodda "
  "qancha mis ajraladi? k = 3,3·10⁻⁷ kg/C.",
  "3.3e-7*0.5*4*2*3600*1000", ["3.3e-7*4*2*3600*1000", "3.3e-7*0.5*4*2*3600*1000/2", "3.3e-7*0.5*4*2*60*1000"], "g",
  "O‘tgan zaryad grafik ostidagi uchburchak yuzasiga teng: q = 0,5·4 A·7200 s = 14 400 C. "
  "m = kq = 3,3·10⁻⁷·14 400 ≈ 4,75·10⁻³ kg = 4,75 g. "
  "Boshlang‘ich tokni butun vaqtga ko‘paytirish 9,5 g beradi. "
  "Soatni sekundga o‘tkazmaslik qiymatni keskin kamaytiradi.",
  "563–567", ["fzi_101", "fzi_089"],
  rasm={"tur": "grafik", "x": "t, soat", "y": "I, A", "x_min": 0, "x_max": 2.5, "y_min": 0, "y_max": 5,
        "qadam_x": 0.5, "qadam_y": 1, "chiziqlar": [{"nuqtalar": [[0, 4], [2, 0], [2.5, 0]], "nom": "I"}]})

M("Suv elektrolizida 1 soat davomida 1 A tok o‘tdi. Normal sharoitda qancha hajm vodorod ajraladi? F = 96 500 C/mol, "
  "normal sharoitda 1 mol gaz hajmi 22,4 l.",
  "3600/(2*96500)*22.4", ["3600/96500*22.4", "3600/(4*96500)*22.4", "3600/(2*96500)*22.4*1000/100"], "l",
  "Bitta H₂ molekulasi hosil bo‘lishi uchun 2 ta elektron kerak. "
  "ν = q/(2F) = 3600/193 000 ≈ 0,0187 mol, V ≈ 0,0187·22,4 ≈ 0,42 l. "
  "Vodorodni bir valentli atom deb, molekula ekanini unutish 0,84 l beradi. "
  "Shu vaqtda kislorod ikki marta kam — 0,21 l ajraladi.",
  "563–567", ["fzi_101", "fzi_061"])

M("Elektrolitik vannada qutblanish EYuK i 1,5 V, vanna qarshiligi 0,5 Ω. Vanna ichki qarshiligi hisobga olinmaydigan "
  "6 V li manbaga ulandi. Vannadan qanday tok o‘tadi?",
  "(6-1.5)/0.5", ["6/0.5", "1.5/0.5", "(6+1.5)/0.5"], "A",
  "Elektroliz paytida vannada tokka qarshi yo‘nalgan qutblanish EYuK i hosil bo‘ladi. "
  "Om qonuni: I = (U − E_q)/R = 4,5/0,5 = 9 A. "
  "Qutblanishni hisobga olmaslik 12 A beradi. "
  "Kuchlanish 1,5 V dan kichik bo‘lsa, elektroliz umuman bormaydi.",
  "563–567", ["fzi_101", "fzi_103"])

M("Uzunligi va qarshiligi bir xil bo‘lgan mis va alyuminiy simlar tayyorlandi. Mis sim massasi 10 kg. Alyuminiy sim "
  "massasini toping. Solishtirma qarshiliklar: mis 1,7·10⁻⁸ Ω·m, alyuminiy 2,8·10⁻⁸ Ω·m; zichliklar: 8900 va 2700 kg/m³.",
  "10*(2.8e-8*2700)/(1.7e-8*8900)", ["10*2700/8900", "10*2.8/1.7", "10"], "kg",
  "Qarshilik va uzunlik teng bo‘lsa, kesim yuzasi solishtirma qarshilikka proporsional: S_Al/S_Cu = 2,8/1,7. "
  "Massa m = ρ_zichlik·S·l, demak m_Al/m_Cu = (2,8·2700)/(1,7·8900) ≈ 0,5. "
  "Alyuminiy sim ≈ 5 kg — yo‘g‘onroq bo‘lsa ham ikki baravar yengil. "
  "Shu sababli elektr uzatish liniyalarida alyuminiy ishlatiladi.",
  "556–562", ["fzi_098", "fzi_090"])

M("Vakuumli diodda katoddan tezliksiz chiqqan elektronlar 100 V kuchlanishda tezlashib anodga uriladi, anod toki 10 mA. "
  "Elektronlar anodda to‘liq yutiladi. Elektronlar oqimining anodga bosim kuchini toping. e = 1,6·10⁻¹⁹ C, mₑ = 9,1·10⁻³¹ kg.",
  "0.01/1.6e-19*(2*9.1e-31*1.6e-19*100)**0.5", ["2*0.01/1.6e-19*(2*9.1e-31*1.6e-19*100)**0.5", "0.01/1.6e-19*(9.1e-31*1.6e-19*100)**0.5", "0.01*100"], "N",
  "Har bir elektron impulsi p = √(2meU) ≈ 5,4·10⁻²⁴ kg·m/s. "
  "Sekundiga N = I/e = 6,25·10¹⁶ ta elektron yutiladi, kuch impuls o‘zgarish tezligiga teng: F = Np ≈ 3,4·10⁻⁷ N. "
  "Elastik qaytish faraz qilinsa, kuch ikki baravar ortardi (6,7·10⁻⁷ N). "
  "1 — quvvat (W), kuch emas.",
  "568–572", ["fzi_100", "fzi_032"])

M("Ketma-ket ulangan ikki elektrolitik vannadan biri mis kuporosi, ikkinchisi kumush nitrat eritmasi bilan to‘ldirilgan. "
  "Birinchi vannada 6,35 g mis ajraldi. Ikkinchisida qancha kumush ajraladi? Cu: 63,5 g/mol, valentligi 2; Ag: 108 g/mol, valentligi 1.",
  "6.35*108/(63.5/2)", ["6.35*108/63.5", "6.35*108/(63.5/2)*2", "6.35*(63.5/2)/108"], "g",
  "Ketma-ket vannalardan bir xil zaryad o‘tadi, ajralgan massalar kimyoviy ekvivalentlarga (M/n) proporsional. "
  "Mis uchun 31,75 g/mol, kumush uchun 108 g/mol. "
  "m_Ag = 6,35·108/31,75 = 21,6 g. "
  "Valentlikni hisobga olmaslik 10,8 g beradi.",
  "563–567", ["fzi_101"])

M("Xromlash vannasidan 30 minut davomida 10 A tok o‘tdi. Qancha xrom ajraladi? Xromning molyar massasi 52 g/mol, "
  "valentligi 3, F = 96 500 C/mol.",
  "0.052/(3*96500)*10*1800*1000", ["0.052/96500*10*1800*1000", "0.052/(2*96500)*10*1800*1000", "0.052/(3*96500)*10*30*1000"], "g",
  "Elektrokimyoviy ekvivalent k = M/(nF) = 0,052/(3·96 500) ≈ 1,8·10⁻⁷ kg/C. "
  "Zaryad q = 10·1800 = 18 000 C. "
  "m = kq ≈ 3,23·10⁻³ kg ≈ 3,23 g. "
  "Valentlikni tashlab ketish natijani 3 marta oshiradi.",
  "563–567", ["fzi_101"])

M("EYuK i 12 V, ichki qarshiligi 1 Ω bo‘lgan akkumulyator suv elektrolizi vannasiga ulangan; vanna qarshiligi 2 Ω, "
  "qutblanish EYuK i 2 V. 1 g vodorod olish uchun qancha vaqt kerak? F = 96 500 C/mol.",
  "96500/((12-2)/(1+2))/3600", ["96500/(12/(1+2))/3600", "2*96500/((12-2)/(1+2))/3600", "96500/((12-2)/(1+2))/3600/2"], "soat",
  "Zanjir toki: I = (E − E_q)/(r + R) = 10/3 ≈ 3,33 A. "
  "1 g vodorod — 1 mol H atomi, ularni ajratish uchun 1 mol elektron, ya’ni F = 96 500 C zaryad kerak. "
  "t = 96 500/3,33 ≈ 28 950 s ≈ 8,04 soat. "
  "Qutblanishni hisobga olmaslik 6,7 soat beradi.",
  "563–567", ["fzi_101", "fzi_096", "fzi_103"])

M("220 V, 100 W li lampa 110 V kuchlanishga ulandi. Bunda tola sovuqroq bo‘lib, qarshiligi nominal qiymatning 70 % ini "
  "tashkil qiladi. Lampa qanday quvvat iste’mol qiladi?",
  "110**2/(0.7*220**2/100)", ["25", "50", "110**2*0.7/(220**2/100)"], "W",
  "Nominal qarshilik R = 220²/100 = 484 Ω, 110 V da R₁ = 0,7·484 ≈ 339 Ω. "
  "P = 110²/339 ≈ 35,7 W. "
  "Qarshilikni o‘zgarmas deb olish 25 W beradi — kuchlanish ikki marta kamayganda quvvat 4 marta kamayadi degan taxmin metallar uchun aniq emas. "
  "Metall sovuganda qarshiligi kamayadi, shuning uchun quvvat 25 W dan katta.",
  "556–562", ["fzi_098", "fzi_095"])

M("Vakuumli diodning anod kuchlanishi 100 V, anod toki 5 mA. Anod massasi 10 g, materialining solishtirma issiqlik "
  "sig‘imi 400 J/(kg·K). Issiqlik uzatilmasa, anod bir minutda necha gradusga qiziydi?",
  "100*5e-3*60/(0.01*400)", ["100*5e-3/(0.01*400)", "100*5e-3*3600/(0.01*400)", "100*5e-3*60*2/(0.01*400)"], "K",
  "Anodga urilgan elektronlar kinetik energiyasi issiqlikka aylanadi: P = UI = 0,5 W. "
  "Bir minutda Q = 30 J. "
  "ΔT = Q/(cm) = 30/(400·0,01) = 7,5 K. "
  "Bir soat davomida hisoblash (450 K) — vaqt birligini adashtirish; real anod issiqlikni nurlanish orqali ham yo‘qotadi.",
  "568–572", ["fzi_100", "fzi_073", "fzi_103"])

M("Kumush qoplash vannasida tokning 80 % i foydali sarflanadi. 5 A tokda 5,59 g kumush ajratish uchun qancha vaqt kerak? "
  "Kumushning elektrokimyoviy ekvivalenti 1,118·10⁻⁶ kg/C.",
  "5.59e-3/(1.118e-6*5*0.8)/60", ["5.59e-3/(1.118e-6*5)/60", "5.59e-3/(1.118e-6*5*0.8**2)/60", "5.59e-3/(1.118e-6*5)*0.8/60"], "min",
  "Foydali tok 0,8·5 = 4 A. "
  "t = m/(kI_f) = 5,59·10⁻³/(1,118·10⁻⁶·4) = 1250 s ≈ 20,8 min. "
  "Foydali ulushni hisobga olmaslik 16,7 min beradi. "
  "FIK ni ko‘paytirish vaqtni qisqartiradi degan xulosa noto‘g‘ri.",
  "563–567", ["fzi_101", "fzi_041"])

M("Elektron-nur trubkasida nur toki 0,32 mA. Ekranga har sekundda nechta elektron uriladi? e = 1,6·10⁻¹⁹ C.",
  "0.32e-3/1.6e-19", ["0.32/1.6e-19", "0.32e-3/1.6e-19/1000", "0.32e-3*1.6e-19"], "ta",
  "Tok — sekundiga o‘tadigan zaryad: N = I/e. "
  "N = 3,2·10⁻⁴/1,6·10⁻¹⁹ = 2·10¹⁵ ta. "
  "Milliamperni amperga o‘tkazmaslik 2·10¹⁸ beradi. "
  "Elektronlar soni anod kuchlanishiga bog‘liq emas.",
  "568–572", ["fzi_100", "fzi_089"])

M("Ikki parallel tarmoqli zanjir 10 V li manbaga ulangan: birinchi tarmoqda ideal diod va 5 Ω li rezistor, ikkinchisida "
  "teskari ulangan ideal diod va 10 Ω li rezistor. Birinchi tarmoqdagi diod to‘g‘ri yo‘nalishda ulangan. Manbadan "
  "o‘tayotgan tokni toping.",
  "10/5", ["10/5+10/10", "10/10", "10/15"], "A",
  "Ideal diod to‘g‘ri yo‘nalishda tokni to‘siqsiz o‘tkazadi, teskari yo‘nalishda umuman o‘tkazmaydi. "
  "Ikkinchi tarmoq yopiq, tok faqat birinchisidan o‘tadi: I = 10/5 = 2 A. "
  "Ikkala tarmoqni ham ochiq deb olish 3 A beradi. "
  "Manba qutblari almashtirilsa, tok 1 A bo‘lar edi.",
  "573–579", ["fzi_099", "fzi_091"])

M("Chaqmoqda 20 C zaryad 10⁹ V potensiallar farqida o‘tadi. Shu energiyaning hammasi 20 °C li suvni qaynatib, to‘liq "
  "bug‘latishga sarflansa, qancha suvni bug‘latish mumkin? c = 4200 J/(kg·K), r = 2,3 MJ/kg.",
  "20*1e9/(4200*80+2.3e6)", ["20*1e9/(4200*80)", "20*1e9/2.3e6", "20*1e9/(4200*80+2.3e6)/1000"], "kg",
  "Chaqmoq energiyasi W = qU = 2·10¹⁰ J. "
  "1 kg suvni qaynatib bug‘latish uchun 4200·80 + 2,3·10⁶ ≈ 2,64·10⁶ J kerak. "
  "m = 2·10¹⁰/2,64·10⁶ ≈ 7590 kg — taxminan 7,6 tonna. "
  "Faqat isitishni hisoblash (59 500 kg) bug‘lanish issiqligini unutishdir.",
  "568–572", ["fzi_102", "fzi_073", "fzi_103"])

M("Mis kuporosi eritmasidan 1 A tok 1 soat o‘tganda katodda 1,185 g mis ajraldi. Shu tajribadan Faradey doimiysini "
  "toping. Misning molyar massasi 63,5 g/mol, valentligi 2.",
  "0.0635*3600*1/(2*1.185e-3)", ["0.0635*3600*1/(1.185e-3)", "0.0635*3600*1/(4*1.185e-3)", "0.0635*60*1/(2*1.185e-3)"], "C/mol",
  "Faradeyning birlashgan qonuni: m = MIt/(nF). "
  "F = MIt/(nm) = 0,0635·3600/(2·1,185·10⁻³) ≈ 96 500 C/mol. "
  "Valentlikni tashlab ketish ikki baravar katta qiymat beradi. "
  "Vaqtni minutda olish 60 marta xato.",
  "563–567", ["fzi_101"])

yoz(11)
