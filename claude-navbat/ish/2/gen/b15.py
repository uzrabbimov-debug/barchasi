# -*- coding: utf-8 -*-
"""15-bo‘lim. Atom va yadro fizikasi — 30 ta MS+ masala."""
from umumiy import M, yoz, f

PCT = lambda x: f(x, 3) + " %"
TA = lambda x: f(x, 3) + " ta"

M("Kinetik energiyasi 5 MeV bo‘lgan α-zarra oltin yadrosiga (Z = 79) markaziy to‘qnashuvda qanday eng kichik masofagacha "
  "yaqinlasha oladi? Yadro qo‘zg‘almas deb olinsin. k = 9·10⁹ N·m²/C², e = 1,6·10⁻¹⁹ C, 1 MeV = 1,6·10⁻¹³ J.",
  "9e9*2*79*(1.6e-19)**2/(5*1.6e-13)", ["9e9*79*(1.6e-19)**2/(5*1.6e-13)", "2*9e9*2*79*(1.6e-19)**2/(5*1.6e-13)", "9e9*2*79*(1.6e-19)/(5*1.6e-13)*1e-19*1e3"], "m",
  "Eng yaqin nuqtada α-zarraning kinetik energiyasi to‘liq Kulon potensial energiyasiga aylanadi: E = k·2e·79e/r. "
  "r = 9·10⁹·158·(1,6·10⁻¹⁹)²/8·10⁻¹³ ≈ 4,5·10⁻¹⁴ m. "
  "α-zarra zaryadini e deb olish (2e o‘rniga) masofani ikki baravar kamaytiradi. "
  "Rezerford shu baho asosida yadro o‘lchami 10⁻¹⁴ m dan kichik degan xulosaga keldi.",
  "765–770", ["fzi_139", "fzi_083"])

M("Vodorod atomida elektron uchinchi energetik sathdan ikkinchisiga o‘tdi. Chiqarilgan foton to‘lqin uzunligini toping. "
  "Eₙ = −13,6/n² eV, hc = 1240 eV·nm.",
  "1240/(13.6*(1/4-1/9))", ["1240/(13.6/4)", "1240/(13.6*(1-1/9))", "1240/(13.6*(1/4-1/16))"], "nm",
  "Foton energiyasi sathlar farqiga teng: E = 13,6·(1/4 − 1/9) ≈ 1,89 eV. "
  "λ = 1240/1,89 ≈ 656 nm — Balmer seriyasining qizil chizig‘i. "
  "365 nm — Balmer seriyasining chegarasi (n = ∞ → 2). "
  "486 nm esa 4 → 2 o‘tishga mos keladi.",
  "771–777", ["fzi_139", "fzi_135"])

M("Vodorod atomini ikkinchi energetik sathdan ionlashtirish uchun yorug‘likning eng kichik chastotasi qancha bo‘lishi "
  "kerak? Eₙ = −13,6/n² eV, h = 6,63·10⁻³⁴ J·s, 1 eV = 1,6·10⁻¹⁹ J.",
  "13.6/4*1.6e-19/6.63e-34", ["13.6*1.6e-19/6.63e-34", "13.6*(1-1/4)*1.6e-19/6.63e-34", "13.6/8*1.6e-19/6.63e-34"], "Hz",
  "Ikkinchi sathdan ionlash energiyasi |E₂| = 13,6/4 = 3,4 eV. "
  "ν = E/h = 3,4·1,6·10⁻¹⁹/6,63·10⁻³⁴ ≈ 8,2·10¹⁴ Hz. "
  "13,6 eV — asosiy holatdan ionlash energiyasi. "
  "10,2 eV — 1-sathdan 2-sathga uyg‘otish energiyasi, ionlash emas.",
  "771–777", ["fzi_139", "fzi_136"])

M("Vodorod atomlari to‘rtinchi energetik sathgacha uyg‘otildi. Ular asosiy holatga qaytishda nurlanish spektrida "
  "nechta turli chiziq kuzatilishi mumkin?",
  "4*3/2", ["4-1", "4", "4*3"], "ta",
  "Elektron 4-sathdan pastki sathlarning istalganiga, so‘ng undan pastroqlariga o‘tishi mumkin. "
  "Turli o‘tishlar soni — 4 ta sathdan ikkitasini tanlash: n(n − 1)/2 = 6. "
  "3 ta chiziq faqat ketma-ket pog‘onali o‘tishlarni hisoblaydi. "
  "Har bir o‘tish o‘z to‘lqin uzunligini beradi.",
  "771–777", ["fzi_139"], yoz=TA)

M("Vodorod atomida birinchi Bor orbitasi radiusi 0,53·10⁻¹⁰ m. Uchinchi orbita radiusini toping.",
  "0.53e-10*3**2", ["0.53e-10*3", "0.53e-10*2**2", "0.53e-10/3**2"], "m",
  "Bor nazariyasida orbita radiusi rₙ = r₁n². "
  "r₃ = 0,53·10⁻¹⁰·9 ≈ 4,8·10⁻¹⁰ m. "
  "Radiusni n ga chiziqli bog‘liq deb olish 1,59·10⁻¹⁰ m beradi. "
  "Energiya esa aksincha n² ga teskari proporsional.",
  "771–777", ["fzi_139"])

M("Vodorod atomida birinchi orbitadagi elektron tezligi 2,19·10⁶ m/s. Ikkinchi orbitadagi elektron tezligini toping.",
  "2.19e6/2", ["2.19e6*2", "2.19e6/4", "2.19e6"], "m/s",
  "Bor nazariyasida elektron tezligi vₙ = v₁/n. "
  "v₂ = 2,19·10⁶/2 ≈ 1,1·10⁶ m/s. "
  "n² ga bo‘lish radius formulasi bilan adashtirishdir. "
  "Tashqi orbitalarda elektron sekinroq harakatlanadi, chunki yadroga tortilish kuchsizroq.",
  "771–777", ["fzi_139"])

M("Tinch turgan vodorod atomi 10,2 eV energiyali foton chiqardi. Atom qanday tezlik bilan orqaga tepiladi? "
  "Atom massasi 1,67·10⁻²⁷ kg, c = 3·10⁸ m/s, 1 eV = 1,6·10⁻¹⁹ J.",
  "10.2*1.6e-19/3e8/1.67e-27", ["(2*10.2*1.6e-19/1.67e-27)**0.5", "2*10.2*1.6e-19/3e8/1.67e-27", "10.2*1.6e-19/3e8/1.67e-27/2"], "m/s",
  "Foton impulsi p = E/c ≈ 5,4·10⁻²⁷ kg·m/s. "
  "Impuls saqlanishiga ko‘ra atom teskari yo‘nalishda shuncha impuls oladi: v = p/m ≈ 3,3 m/s. "
  "Foton energiyasini atomning kinetik energiyasi deb olish (44 km/s) energiya taqsimotini noto‘g‘ri tushunishdir. "
  "Tepilish energiyasi juda kichik, shuning uchun u spektral chiziq o‘rnini deyarli siljitmaydi.",
  "771–777", ["fzi_139", "fzi_033", "fzi_136"])

M("Geliy-4 yadrosining bog‘lanish energiyasini toping. Proton massasi 1,00728 m.a.b., neytronniki 1,00866 m.a.b., "
  "geliy yadrosiniki 4,00151 m.a.b.; 1 m.a.b. ga 931,5 MeV energiya mos keladi.",
  "(2*1.00728+2*1.00866-4.00151)*931.5", ["(2*1.00728+2*1.00866-4.00151)*931.5/4", "(2*1.00728+2*1.00866-4.00151)*931.5*2", "(2*1.00728+2*1.00866)*931.5/100"], "MeV",
  "Massa defekti Δm = 2m_p + 2m_n − m_He = 0,03037 m.a.b. "
  "Bog‘lanish energiyasi E = Δm·931,5 ≈ 28,3 MeV. "
  "7,07 MeV — bitta nuklonga to‘g‘ri keladigan solishtirma bog‘lanish energiyasi. "
  "Yadro o‘z nuklonlari yig‘indisidan yengil — bu farq bog‘lanish energiyasiga mos keladi.",
  "778–782", ["fzi_142"])

M("Temir-56 (Z = 26) yadrosining bog‘lanish energiyasi 492 MeV. Uning solishtirma bog‘lanish energiyasini toping.",
  "492/56", ["492/26", "492/30", "492"], "MeV/nuklon",
  "Solishtirma bog‘lanish energiyasi — bitta nuklonga to‘g‘ri keladigan energiya: ε = E/A. "
  "ε = 492/56 ≈ 8,79 MeV/nuklon — eng katta qiymatlardan biri. "
  "Protonlar soniga bo‘lish (18,9) nuklonlarni faqat protonlar deb hisoblashdir. "
  "Shu sababli temir guruhidagi yadrolar eng barqaror.",
  "778–782", ["fzi_142"])

M("Radioaktiv izotopning yarim yemirilish davri 8 sutka. 24 sutkada boshlang‘ich yadrolarning necha foizi yemiriladi?",
  "(1-2**(-24/8))*100", ["2**(-24/8)*100", "24/8/4*100", "(1-1/3)*100"], "%",
  "24 sutka — uchta yarim yemirilish davri: qolgan ulush (1/2)³ = 1/8 = 12,5 %. "
  "Yemirilgani 100 − 12,5 = 87,5 %. "
  "12,5 % — qolgan yadrolar, yemirilganlar emas. "
  "Yemirilishni chiziqli deb olish (har 8 sutkada 50 % dan) 24 sutkada 150 % degan bema’ni natija beradi.",
  "788–793", ["fzi_141"], yoz=PCT)

M("Qadimiy yog‘och namunasida ¹⁴C faolligi yangi kesilgan yog‘ochnikidan 16 marta kichik. ¹⁴C ning yarim yemirilish "
  "davri 5730 yil. Namunaning yoshini toping.",
  "5730*log2(16)", ["5730*16", "5730*16/2", "5730*log2(16)/2"], "yil",
  "Faollik har yarim yemirilish davrida ikki marta kamayadi: 16 = 2⁴. "
  "Demak 4 ta davr o‘tgan: t = 4·5730 = 22 920 yil. "
  "Faollikni vaqtga teskari proporsional deb olish (16·5730) eksponensial qonunni unutishdir. "
  "Radiouglerod usuli arxeologiyada keng qo‘llaniladi.",
  "788–793", ["fzi_141"])

M("Radioaktiv namunadagi yadrolar sonining vaqtga bog‘liqlik grafigi (boshlang‘ich sonning foizlarida) berilgan. "
  "10 soatdan keyin namunada yadrolarning necha foizi qoladi?",
  "100*2**(-10/2)", ["100*2**(-8/2)", "0", "100*2**(-12/2)"], "%",
  "Grafikdan yadrolar soni har 2 soatda ikki baravar kamayadi: T = 2 soat. "
  "10 soat — 5 ta davr: N = 100 %·(1/2)⁵ ≈ 3,1 %. "
  "Grafikni to‘g‘ri chiziq bilan davom ettirish nolga olib keladi — bu eksponensial kamayishga zid. "
  "Yadrolar soni hech qachon nolga tushmaydi, faqat cheksiz kamayadi.",
  "788–793", ["fzi_141"], yoz=PCT,
  rasm={"tur": "grafik", "x": "t, soat", "y": "N, %", "x_min": 0, "x_max": 8, "y_min": 0, "y_max": 100,
        "qadam_x": 1, "qadam_y": 10,
        "chiziqlar": [{"nuqtalar": [[t / 2, round(100 * 2 ** (-t / 4), 2)] for t in range(17)], "nom": "N"}]})

M("Uran-238 (Z = 92) bir necha α- va β⁻-yemirilishdan so‘ng barqaror qo‘rg‘oshin-206 (Z = 82) ga aylanadi. Bu "
  "zanjirda nechta β⁻-yemirilish bo‘ladi?",
  "2*(238-206)/4-(92-82)", ["(238-206)/4", "92-82", "(238-206)/4+(92-82)-4"], "ta",
  "Massa soni faqat α-yemirilishda 4 ga kamayadi: (238 − 206)/4 = 8 ta α. "
  "8 ta α zaryadni 16 ga kamaytiradi: 92 − 16 = 76, lekin oxirida 82 bo‘lishi kerak. "
  "Har β⁻-yemirilish zaryadni 1 ga oshiradi: 82 − 76 = 6 ta β⁻. "
  "Zaryadlar farqini (10) to‘g‘ridan to‘g‘ri olish α-yemirilishlarning zaryadga ta’sirini unutishdir.",
  "783–787", ["fzi_140"], yoz=TA)

M("Toriy-232 (Z = 90) yadrosi ketma-ket uchta α- va ikkita β⁻-yemirilishga uchradi. Hosil bo‘lgan yadroda nechta "
  "neytron bor?",
  "(232-12)-(90-6+2)", ["90-6+2", "232-12", "232-90"], "ta",
  "Uchta α: A = 232 − 12 = 220, Z = 90 − 6 = 84. "
  "Ikkita β⁻: Z = 84 + 2 = 86, A o‘zgarmaydi. "
  "Neytronlar soni N = 220 − 86 = 134 (radon-220). "
  "β⁻-yemirilishda neytron protonga aylanadi, shuning uchun neytronlar kamayadi.",
  "783–787", ["fzi_140"], yoz=TA)

M("1 g radiy-226 ning faolligini toping. Yarim yemirilish davri 1600 yil, 1 yil = 3,16·10⁷ s, N_A = 6,02·10²³ mol⁻¹.",
  "log(2)*6.02e23/226/(1600*3.16e7)", ["6.02e23/226/(1600*3.16e7)", "log(2)*6.02e23/226/(1600*3.16e7)/2", "log(2)*6.02e23/(1600*3.16e7)"], "Bq",
  "Yadrolar soni N = N_A/M = 6,02·10²³/226 ≈ 2,66·10²¹. "
  "Faollik A = λN = (ln 2/T)·N ≈ 0,693·2,66·10²¹/5,06·10¹⁰ ≈ 3,7·10¹⁰ Bq. "
  "Aynan shu qiymat faollikning eski birligi — 1 kyuri sifatida qabul qilingan. "
  "ln 2 ni unutish 5,3·10¹⁰ Bq beradi.",
  "788–793", ["fzi_141", "fzi_057"])

M("⁷Li + ¹H → 2·⁴He reaksiyasining energiya chiqishini toping. Atom massalari: ⁷Li — 7,01601 m.a.b., ¹H — 1,00783 m.a.b., "
  "⁴He — 4,00260 m.a.b.; 1 m.a.b. — 931,5 MeV.",
  "(7.01601+1.00783-2*4.00260)*931.5", ["(7.01601+1.00783-2*4.00260)*931.5/2", "(7.01601+1.00783-4.00260)*931.5/1000", "(7.01601+1.00783-2*4.00260)*931.5*2"], "MeV",
  "Reaksiyagacha massa 8,02384 m.a.b., keyin 8,00520 m.a.b. "
  "Massa kamayishi 0,01864 m.a.b., ajralgan energiya ≈ 17,4 MeV. "
  "8,7 MeV — har bir α-zarraga tushadigan ulush. "
  "Bu sun’iy tezlatilgan protonlar bilan amalga oshirilgan birinchi yadro reaksiyalaridan biri.",
  "794–803", ["fzi_143", "fzi_142"])

M("Bitta uran-235 yadrosi bo‘linganda 200 MeV energiya ajraladi. 1 g uran-235 to‘liq bo‘linganda qancha energiya "
  "ajraladi? N_A = 6,02·10²³ mol⁻¹, 1 MeV = 1,6·10⁻¹³ J.",
  "6.02e23/235*200*1.6e-13", ["200*1.6e-13", "6.02e23*200*1.6e-13", "6.02e23/235*200*1.6e-13/1000"], "J",
  "1 g da yadrolar soni N = 6,02·10²³/235 ≈ 2,56·10²¹. "
  "E = 2,56·10²¹·200·1,6·10⁻¹³ ≈ 8,2·10¹⁰ J. "
  "Bu taxminan 2,7 t ko‘mir yonganda ajraladigan energiya. "
  "Molyar massaga bo‘lishni unutish natijani 235 marta oshiradi.",
  "794–803", ["fzi_143"])

M("Elektr quvvati 1000 MW, FIK i 33 % bo‘lgan AES bir sutkada qancha uran-235 sarflaydi? 1 g uran-235 bo‘linganda "
  "8,2·10¹⁰ J energiya ajraladi.",
  "1e9/0.33*86400/8.2e10/1000", ["1e9*86400/8.2e10/1000", "1e9*0.33*86400/8.2e10/1000", "1e9/0.33*3600/8.2e10/1000"], "kg",
  "Reaktorning issiqlik quvvati 1000/0,33 ≈ 3030 MW. "
  "Sutkalik energiya 3,03·10⁹·86 400 ≈ 2,6·10¹⁴ J. "
  "Uran massasi 2,6·10¹⁴/8,2·10¹⁰ ≈ 3200 g ≈ 3,2 kg. "
  "FIK ni hisobga olmaslik 1,05 kg beradi — elektr energiyasini issiqlik bilan adashtirish.",
  "794–803", ["fzi_143", "fzi_041"])

M("Deyteriy va tritiy sintezi ²H + ³H → ⁴He + n reaksiyasida 17,6 MeV energiya ajraladi. Boshlang‘ich zarralar "
  "kinetik energiyasini hisobga olmasa, neytron qancha energiya oladi?",
  "17.6*4/5", ["17.6/5", "17.6/2", "17.6"], "MeV",
  "Boshlang‘ich impuls nolga yaqin, demak neytron va geliy teng va qarama-qarshi impuls oladi. "
  "Teng impulsda kinetik energiya massaga teskari proporsional: E_n/E_He = 4/1. "
  "Neytronga 17,6·4/5 ≈ 14,1 MeV, geliyga 3,5 MeV to‘g‘ri keladi. "
  "Energiyani teng bo‘lish (8,8 MeV) impuls saqlanishini unutishdir.",
  "794–803", ["fzi_143", "fzi_033"])

M("Tinch turgan radiy-226 yadrosi α-yemirilib radon-222 ga aylandi, ajralgan energiya 4,87 MeV. α-zarraning kinetik "
  "energiyasini toping.",
  "4.87*222/226", ["4.87*2", "4.87/2", "4.87*4/226"], "MeV",
  "Impuls saqlanishidan α-zarra va radon yadrosi teng impuls oladi, energiyalar massalarga teskari proporsional. "
  "α-zarraga Q·M_Rn/(M_Rn + M_α) = 4,87·222/226 ≈ 4,78 MeV. "
  "Qolgan 0,086 MeV — radon yadrosining tepilish energiyasi. "
  "Butun energiyani α-zarraga berish taxminan to‘g‘ri, lekin aniq emas.",
  "783–787", ["fzi_140", "fzi_033"])

M("Yadro 1 MeV energiyali γ-kvant chiqardi. Uning to‘lqin uzunligini toping. hc = 1240 eV·nm.",
  "1240/1e6*1000", ["1240/1e6*1000*10", "1240/1e6*1000/10", "1240/1e3*1000"], "pm",
  "Foton to‘lqin uzunligi λ = hc/E = 1240 eV·nm/10⁶ eV = 1,24·10⁻³ nm. "
  "Pikometrda bu 1,24 pm — atom o‘lchamidan yuz baravar kichik. "
  "MeV ni keV bilan adashtirish 1000 marta katta natija beradi. "
  "γ-nurlanish qisqa to‘lqinli va juda o‘tuvchan.",
  "783–787", ["fzi_140", "fzi_136"])

M("Vodorod spektrida Balmer seriyasi birinchi chizig‘ining (3 → 2) to‘lqin uzunligi Layman seriyasi birinchi chizig‘ining "
  "(2 → 1) to‘lqin uzunligidan necha marta katta?",
  "(1-1/4)/(1/4-1/9)", ["9/4", "3/2", "36/5"], "marta",
  "To‘lqin uzunligi foton energiyasiga teskari proporsional. "
  "Layman: ΔE ∝ 1 − 1/4 = 3/4; Balmer: ΔE ∝ 1/4 − 1/9 = 5/36. "
  "λ_B/λ_L = (3/4)/(5/36) = 5,4. "
  "Sath raqamlari nisbatini olish (1,5 yoki 2,25) energiya formulasidagi kvadratlarni noto‘g‘ri qo‘llashdir.",
  "771–777", ["fzi_139", "fzi_135"])

M("Ikki radioaktiv izotopning yarim yemirilish davrlari 2 soat va 3 soat. Boshda ularning yadrolari soni teng edi. "
  "Qancha vaqtdan keyin birinchi izotop yadrolari ikkinchisinikidan 2 marta kam bo‘ladi?",
  "1/(1/2-1/3)", ["3-2", "2*3/(2+3)", "2*3*2"], "soat",
  "N₁/N₂ = 2^(−t/2)/2^(−t/3) = 2^(−t/6). "
  "Nisbat 1/2 bo‘lishi uchun t/6 = 1, ya’ni t = 6 soat. "
  "Davrlar farqini olish (1 soat) eksponensial qonunni chiziqli deb hisoblashdir. "
  "Tekshiruv: 6 soatda birinchisi 1/8, ikkinchisi 1/4 qismga kamayadi.",
  "788–793", ["fzi_141"])

M("Yarim yemirilish davri 4 sutka bo‘lgan izotop barqaror izotopga aylanadi. Boshda faqat ona izotop bor edi. "
  "12 sutkadan keyin hosil bo‘lgan barqaror yadrolar soni qolgan ona yadrolar sonidan necha marta ko‘p?",
  "(1-1/8)/(1/8)", ["8", "12/4", "1-1/8"], "marta",
  "12 sutka — uchta davr, ona yadrolar 1/8 qismga kamayadi. "
  "Yemirilgan 7/8 qismi barqaror yadrolarga aylangan. "
  "Nisbat (7/8)/(1/8) = 7. "
  "8 marta javobi boshlang‘ich son bilan qolgan son nisbatini beradi, so‘ralgan nisbatni emas.",
  "788–793", ["fzi_141"])

M("Asosiy holatdagi vodorod atomi 12,75 eV energiyali fotonni yutdi. Elektron qaysi energetik sathga o‘tadi? "
  "Eₙ = −13,6/n² eV.",
  "(13.6/(13.6-12.75))**0.5", ["(13.6/(13.6-12.75))**0.5-1", "(13.6/(13.6-12.75))**0.5+1", "2"], "",
  "Yutilgandan keyingi energiya −13,6 + 12,75 = −0,85 eV. "
  "−13,6/n² = −0,85 dan n² = 16, n = 4. "
  "Foton energiyasi aynan sathlar farqiga teng bo‘lgani uchun u yutiladi. "
  "Shundan keyin atom 6 xil chiziq chiqarib asosiy holatga qaytishi mumkin.",
  "771–777", ["fzi_139"], yoz=lambda x: "n = " + f(x, 3))

M("Uran-235 yadrosining solishtirma bog‘lanish energiyasi taxminan 7,6 MeV/nuklon, bo‘linish parchalarinikidir esa "
  "8,5 MeV/nuklon. Bitta yadro bo‘linganda ajraladigan energiyani baholang (236 nuklon).",
  "236*(8.5-7.6)", ["8.5-7.6", "236*8.5", "236*7.6"], "MeV",
  "Bo‘linishda nuklonlar mustahkamroq bog‘langan yadrolarga o‘tadi; ajralgan energiya bog‘lanish energiyalari farqiga teng. "
  "E ≈ 236·(8,5 − 7,6) ≈ 212 MeV. "
  "0,9 MeV — bitta nuklonga to‘g‘ri keladigan ulush. "
  "Natija bo‘linishda o‘rtacha 200 MeV ajralishi bilan mos keladi.",
  "794–803", ["fzi_142", "fzi_143"])

M("¹⁴N + ⁴He → ¹⁷O + ¹H reaksiyasining energiya chiqishini toping. Atom massalari: ¹⁴N — 14,00307, ⁴He — 4,00260, "
  "¹⁷O — 16,99913, ¹H — 1,00783 m.a.b.; 1 m.a.b. — 931,5 MeV.",
  "(14.00307+4.00260-16.99913-1.00783)*931.5", ["-(14.00307+4.00260-16.99913-1.00783)*931.5", "(14.00307+4.00260-16.99913-1.00783)*931.5*2", "(14.00307+4.00260-16.99913-1.00783)*931.5/10"], "MeV",
  "Reaksiyagacha massa 18,00567, keyin 18,00696 m.a.b.: mahsulotlar og‘irroq. "
  "Q = −0,00129·931,5 ≈ −1,2 MeV — reaksiya energiya yutadi (endotermik). "
  "Ishorani adashtirish reaksiyani energiya ajratadi degan noto‘g‘ri xulosaga olib keladi. "
  "Bu Rezerford 1919-yilda amalga oshirgan birinchi sun’iy yadro reaksiyasi.",
  "794–803", ["fzi_143", "fzi_142"], yoz=lambda x: "Q = " + ("+" if x > 0 else "") + f(x, 3) + " MeV")

M("Radioaktiv preparatni hisoblagich bilan o‘lchash natijalari jadvalda berilgan. 25-minutda hisoblagich minutiga nechta "
  "zarrani qayd etadi?",
  "800*2**(-25/5)", ["0", "800*2**(-20/5)", "800*2**(-30/5)"], "ta/min",
  "Jadvaldan qayd etish tezligi har 5 minutda ikki baravar kamayadi: T = 5 min. "
  "25 min — 5 ta davr: 800/2⁵ = 25 ta/min. "
  "Kamayishni chiziqli davom ettirish (har 5 minutda 400 ta kamayadi) 10-minutdan keyin nol beradi — bu eksponensial qonunga zid. "
  "Faollik qolgan yadrolar soniga proporsional.",
  "788–793", ["fzi_141"],
  rasm={"tur": "jadval", "ustunlar": ["t, min", "0", "5", "10", "15"], "qatorlar": [["Qayd etish, ta/min", 800, 400, 200, 100]]})

M("Vodorod spektridagi Layman seriyasining eng uzun to‘lqinli chizig‘ini toping. Eₙ = −13,6/n² eV, hc = 1240 eV·nm.",
  "1240/(13.6*(1-1/4))", ["1240/13.6", "1240/(13.6*(1-1/9))", "1240/(13.6*(1/4-1/9))"], "nm",
  "Layman seriyasi asosiy sathga o‘tishlardan iborat; eng uzun to‘lqin eng kichik energiya farqiga — 2 → 1 o‘tishga mos. "
  "ΔE = 13,6·3/4 = 10,2 eV, λ = 1240/10,2 ≈ 122 nm (ultrabinafsha). "
  "91,2 nm — seriyaning qisqa to‘lqinli chegarasi. "
  "656 nm — Balmer seriyasining chizig‘i.",
  "771–777", ["fzi_139", "fzi_135"])

M("Tinch turgan elektron va pozitron annigilyatsiyalanib, ikkita bir xil γ-kvantga aylandi. Har bir kvant energiyasini "
  "toping. Elektron massasi 9,1·10⁻³¹ kg, c = 3·10⁸ m/s, 1 MeV = 1,6·10⁻¹³ J.",
  "9.1e-31*(3e8)**2/1.6e-13", ["2*9.1e-31*(3e8)**2/1.6e-13", "9.1e-31*(3e8)**2/1.6e-13/2", "1.67e-27*(3e8)**2/1.6e-13"], "MeV",
  "Zarralarning umumiy tinchlikdagi energiyasi 2mc² ≈ 1,02 MeV. "
  "Impuls saqlanishi uchun ikki kvant teskari yo‘nalishda uchadi va energiyani teng bo‘ladi: har biri mc² ≈ 0,51 MeV. "
  "1,02 MeV — ikkala kvantning umumiy energiyasi. "
  "Bitta kvant hosil bo‘lishi impuls saqlanishiga zid.",
  "733–740", ["fzi_143", "fzi_134"])

yoz(15)
