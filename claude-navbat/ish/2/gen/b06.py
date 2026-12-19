# -*- coding: utf-8 -*-
"""6-bo‘lim. TEBRANISH VA TO‘LQINLAR — 30 ta MS+ masala."""
import math
from umumiy import M, yoz, f

DEG = lambda x: f(x, 3) + "°"

M("Prujinali mayatnikning tebranish davri 1 s. Prujina teng ikkiga kesilib, ikkala bo‘lak parallel ulandi va o‘sha yuk "
  "osildi. Yangi tebranish davrini toping.",
  "1/2", ["1", "1/2**0.5", "2"], "s",
  "Prujina yarmining bikrligi 2k, ikki yarim parallel ulansa, umumiy bikrlik 4k bo‘ladi. "
  "T = 2π√(m/k) bo‘lgani uchun davr √4 = 2 marta kamayadi: 0,5 s. "
  "Kesish bikrlikni o‘zgartirmaydi deb o‘ylash davrni o‘zgarmas qoldiradi (1 s). "
  "0,71 s javobi faqat parallel ulashni hisobga olib, kesishni unutishdan kelib chiqadi.",
  "248–253", ["fzi_050", "fzi_020"])

M("Uzunligi 1 m bo‘lgan matematik mayatnik pastga 2 m/s² tezlanish bilan harakatlanayotgan liftda tebranmoqda. "
  "Tebranish davrini toping. g = 10 m/s².",
  "2*pi*(1/(10-2))**0.5", ["2*pi*(1/10)**0.5", "2*pi*(1/(10+2))**0.5", "2*pi*(1/2)**0.5"], "s",
  "Pastga tezlanuvchi liftda samarali erkin tushish tezlanishi g − a = 8 m/s². "
  "T = 2π√(L/(g − a)) = 2π√0,125 ≈ 2,22 s. "
  "g + a ni olish (1,81 s) tezlanish yo‘nalishini teskari olishdir. "
  "Erkin tushayotgan liftda (a = g) mayatnik umuman tebranmas edi.",
  "254–259", ["fzi_051", "fzi_022"])

M("Uzunligi 1 m bo‘lgan matematik mayatnik gorizontal 5 m/s² tezlanish bilan harakatlanayotgan avtomobil ichida "
  "tebranmoqda. Kichik tebranishlar davrini toping. g = 10 m/s².",
  "2*pi*(1/(10**2+5**2)**0.5)**0.5", ["2*pi*(1/10)**0.5", "2*pi*(1/(10+5))**0.5", "2*pi*(1/(10-5))**0.5"], "s",
  "Avtomobil sistemasida mayatnikka g va −a dan iborat samarali tortilish ta’sir qiladi. "
  "Ular perpendikulyar, shuning uchun g_s = √(10² + 5²) ≈ 11,2 m/s². "
  "T = 2π√(1/11,2) ≈ 1,88 s; muvozanat holati vertikaldan og‘gan bo‘ladi. "
  "Tezlanishlarni arifmetik qo‘shish (1,62 s) vektor yig‘indini buzadi.",
  "254–259", ["fzi_051", "fzi_016"])

M("Garmonik tebranayotgan jism muvozanat holatidan amplitudaning yarmigacha eng qisqa vaqtda yetib boradi. Tebranish "
  "davri 2,4 s. Bu vaqtni toping.",
  "2.4/12", ["2.4/8", "2.4/6", "2.4/4"], "s",
  "x = A sin(2πt/T) dan A/2 = A sin(2πt/T), demak 2πt/T = π/6 va t = T/12. "
  "t = 2,4/12 = 0,2 s. "
  "Harakat tekis deb o‘ylash T/8 = 0,3 s beradi, lekin muvozanat yaqinida jism tez, chetda sekin harakatlanadi. "
  "Shuning uchun yo‘lning birinchi yarmiga vaqtning uchdan biri ketadi.",
  "242–247", ["fzi_052", "fzi_049"])

M("Jism 5 sm amplituda va 0,5 s davr bilan garmonik tebranmoqda. Bir to‘liq davrdagi yo‘l bo‘yicha o‘rtacha tezlikni toping.",
  "4*5/0.5", ["0.1", "2*pi*5/0.5", "2*5/0.5"], "sm/s",
  "Bir davrda jism to‘rtta amplitudaga teng yo‘l bosadi: 4A = 20 sm. "
  "O‘rtacha tezlik 20/0,5 = 40 sm/s. "
  "62,8 sm/s — eng katta tezlik, o‘rtacha emas. "
  "Ko‘chish bo‘yicha o‘rtacha tezlik bir davrda nolga teng bo‘ladi, ammo savolda yo‘l so‘ralgan.",
  "242–247", ["fzi_049", "fzi_052"])

M("Prujinali mayatnik 10 sm amplituda bilan tebranmoqda. Muvozanat holatidan qanday masofada uning kinetik energiyasi "
  "potensial energiyasidan 3 marta katta bo‘ladi?",
  "10/2", ["10/2**0.5", "10/3", "10*3**0.5/2"], "sm",
  "To‘liq energiya kA²/2 = E_k + E_p, E_k = 3E_p bo‘lsa, E_p = E/4. "
  "kx²/2 = kA²/8, bundan x = A/2 = 5 sm. "
  "7,07 sm — energiyalar teng bo‘lgan nuqta. "
  "Energiyani masofaga chiziqli bog‘liq deb olish A/3 ≈ 3,33 sm degan xato javob beradi.",
  "260–264", ["fzi_053", "fzi_050"])

M("Bikrligi 100 N/m bo‘lgan prujinaga mahkamlangan 0,9 kg massali brusok silliq gorizontal sirtda tinch turibdi. Unga "
  "prujina o‘qi bo‘ylab 10 m/s tezlikli 0,1 kg massali o‘q kelib kirib qoldi. Hosil bo‘lgan tebranishlar amplitudasini toping.",
  "0.1*10/1*(1/100)**0.5*100", ["(0.1*10**2/100)**0.5*100", "0.1*10/1*(1/100)**0.5*100*2", "0.1*10/1*(1/100)*100"], "sm",
  "O‘q kirishi noelastik urilish: impuls saqlanadi, u = 0,1·10/1 = 1 m/s. "
  "Keyin energiya saqlanadi: (M + m)u²/2 = kA²/2, bundan A = u√((M + m)/k) = 0,1 m = 10 sm. "
  "O‘qning butun kinetik energiyasini prujinaga berish (31,6 sm) urilishdagi issiqlik yo‘qotishini unutishdir. "
  "Bunday masalalarda bosqichlarni ajratish shart.",
  "260–264", ["fzi_053", "fzi_033"])

M("Uzunligi 1 m bo‘lgan matematik mayatnik osilish nuqtasidan 0,5 m pastda devorga mix qoqilgan; mayatnik muvozanat "
  "holatidan bir tomonga o‘tganda ip mixga ilinadi. Bunday mayatnikning kichik tebranishlar davrini toping. g = 10 m/s².",
  "pi*((1/10)**0.5+(0.5/10)**0.5)", ["2*pi*(1/10)**0.5", "2*pi*(0.5/10)**0.5", "2*pi*((1/10)**0.5+(0.5/10)**0.5)"], "s",
  "Davrning yarmida mayatnik uzunligi 1 m, qolgan yarmida 0,5 m bo‘ladi. "
  "T = T₁/2 + T₂/2 = π(√(1/10) + √(0,5/10)) ≈ 1,70 s. "
  "Davrlarni to‘liq qo‘shish (3,39 s) har bir uzunlikda faqat yarim tebranish bo‘lishini unutishdir. "
  "Javob mixsiz mayatnik davri (1,99 s) dan kichik.",
  "254–259", "fzi_051")

M("Dengiz sathida aniq yuradigan mayatnikli soat 3,2 km balandlikdagi tog‘ cho‘qqisiga olib chiqildi. Soat bir sutkada "
  "qancha orqada qoladi? Yer radiusi 6400 km.",
  "86400*3.2/6400", ["86400*3.2/6400/2", "86400*3.2/6400*2", "86400*(3.2/6400)**2"], "s",
  "Balandlikda g₁ = g·R²/(R + h)², shuning uchun davr T ∝ 1/√g ∝ (R + h) ortadi. "
  "Nisbiy o‘zgarish h/R = 3,2/6400 = 5·10⁻⁴. "
  "Sutkada orqada qolish 86 400·5·10⁻⁴ = 43,2 s. "
  "g ning nisbiy o‘zgarishi 2h/R, davrniki esa uning yarmi — 21,6 s yoki 86,4 s javoblari shu bog‘lanishni noto‘g‘ri qo‘llashdan kelib chiqadi.",
  "254–259", ["fzi_051", "fzi_019"])

M("1 kg massali brusok silliq gorizontal sirtda ikki prujina orasiga mahkamlangan: chapdagisining bikrligi 100 N/m, "
  "o‘ngdagisiniki 300 N/m, ikkinchi uchlari devorlarga mahkamlangan. Brusok tebranishlari davrini toping.",
  "2*pi*(1/400)**0.5", ["2*pi*(1/(100*300/400))**0.5", "2*pi*(1/100)**0.5", "2*pi*(1/300)**0.5"], "s",
  "Brusok x ga siljisa, bir prujina cho‘ziladi, ikkinchisi siqiladi va ikkala kuch bir tomonga yo‘naladi: F = −(k₁ + k₂)x. "
  "Demak bikrliklar parallel ulangandek qo‘shiladi: k = 400 N/m. "
  "T = 2π√(1/400) ≈ 0,314 s. "
  "Ketma-ket ulash formulasini qo‘llash (0,73 s) — tipik xato, chunki prujinalar bitta kuchni uzatmaydi.",
  "248–253", ["fzi_050", "fzi_020"])

M("Massasi 1000 kg bo‘lgan avtomobil ressorlarining umumiy bikrligi 4·10⁴ N/m. Yo‘l sirtidagi do‘ngliklar har 10 m da "
  "takrorlanadi. Avtomobil qanday tezlikda eng kuchli chayqaladi?",
  "(4e4/1000)**0.5/(2*pi)*10*3.6", ["(4e4/1000)**0.5/(2*pi)*10", "(4e4/1000)**0.5*10*3.6", "(4e4/1000)**0.5/(2*pi)*10*3.6/2"], "km/soat",
  "Rezonans majburlovchi chastota xususiy chastotaga teng bo‘lganda kuzatiladi. "
  "Xususiy chastota ν = √(k/m)/(2π) = √40/(2π) ≈ 1,0 Hz. "
  "Do‘ngliklar chastotasi v/d, demak v = νd ≈ 10,1 m/s ≈ 36,2 km/soat. "
  "Siklik chastota ω ni oddiy chastota o‘rniga qo‘yish (228 km/soat) 2π marta xato beradi.",
  "265–270", ["fzi_054", "fzi_050"])

M("To‘lqin tenglamasi y = 0,05 sin(10πt − 2πx) ko‘rinishida (barcha kattaliklar XBS da). Muhit zarralari tebranma "
  "harakatining eng katta tezligini toping.",
  "0.05*10*pi", ["10*pi/(2*pi)", "0.05*10", "0.05*20*pi"], "m/s",
  "Zarra tezligi amplitudasi v_max = Aω = 0,05·10π ≈ 1,57 m/s. "
  "5 m/s — to‘lqinning tarqalish tezligi ω/k, zarra tezligi emas. "
  "Bu ikki tezlik butunlay boshqa kattaliklar: biri energiya ko‘chishini, ikkinchisi zarra tebranishini tavsiflaydi. "
  "0,5 m/s javobi π ni unutishdan kelib chiqadi.",
  "271–277", ["fzi_055", "fzi_052"])

M("Havoda tovush tezligi 340 m/s, chastota 170 Hz. Tarqalish yo‘nalishida bir-biridan 0,75 m uzoqlikdagi ikki nuqta "
  "tebranishlarining fazalar farqini toping.",
  "360*0.75/(340/170)", ["360*0.75/(340/170)/2", "360*0.75/(340/170)*2", "360*0.75/(340/170)/3"], "°",
  "To‘lqin uzunligi λ = v/ν = 2 m. "
  "Fazalar farqi Δφ = 2π·Δx/λ = 2π·0,375 = 0,75π rad, ya’ni 135°. "
  "λ ni yarim to‘lqin bilan adashtirish 270° beradi. "
  "Bir to‘lqin uzunligi masofaga 360° fazalar farqi mos keladi.",
  "271–277", "fzi_055", yoz=DEG)

M("Ikki qoya orasida turgan odam o‘q uzdi va birinchi aks-sadoni 1,5 s dan, ikkinchisini 2,5 s dan keyin eshitdi. "
  "Qoyalar orasidagi masofani toping. Tovush tezligi 340 m/s.",
  "340*(1.5+2.5)/2", ["340*(1.5+2.5)", "340*(2.5-1.5)", "340*(2.5-1.5)/2"], "m",
  "Har bir aks-sado qoyagacha borib-keladi: masofalar 340·1,5/2 = 255 m va 340·2,5/2 = 425 m. "
  "Qoyalar orasi 255 + 425 = 680 m. "
  "Vaqtlarni 2 ga bo‘lmaslik masofani ikki baravar oshiradi (1360 m). "
  "Vaqtlar farqidan hisoblash (340 m) odamning qoyalar orasida turganini e’tiborsiz qoldiradi.",
  "278–285", "fzi_056")

M("Chastotasi 680 Hz bo‘lgan tovush havodan suvga o‘tdi. Havoda tovush tezligi 340 m/s, suvda 1480 m/s. Suvdagi to‘lqin "
  "uzunligini toping.",
  "1480/680", ["340/680", "680/1480", "1480/680/2"], "m",
  "Muhit almashganda to‘lqin chastotasi o‘zgarmaydi — u manbaga bog‘liq. "
  "Tezlik ortadi, shuning uchun to‘lqin uzunligi ham ortadi: λ = 1480/680 ≈ 2,18 m. "
  "0,5 m — havodagi to‘lqin uzunligi. "
  "Chastota o‘zgaradi deb o‘ylash muhitlar chegarasidagi tebranishlar uzluksizligiga zid.",
  "278–285", ["fzi_056", "fzi_055"])

M("Nuqtaviy tovush manbaidan 2 m uzoqlikda tovush intensivligi darajasi 80 dB. Tovush barcha tomonga bir xil tarqaladi "
  "va yutilmaydi. 20 m uzoqlikda daraja qancha bo‘ladi?",
  "80-10*log10((20/2)**2)", ["80/10", "80-10*log10(20/2)", "80-10*log10((20/2)**2)*2"], "dB",
  "Intensivlik masofa kvadratiga teskari kamayadi: masofa 10 marta ortsa, I 100 marta kamayadi. "
  "Daraja L = 10 lg(I/I₀), 100 marta kamayish 20 dB pasayishga mos keladi: 80 − 20 = 60 dB. "
  "Darajani masofaga teskari proporsional deb olish (8 dB) logarifmik shkalani unutishdir. "
  "70 dB javobi intensivlikni masofaga (kvadratiga emas) teskari deb olishdan kelib chiqadi.",
  "278–285", "fzi_056")

M("Bir joyda ishlayotgan ikki dvigatelning har biri alohida 60 dB va 70 dB shovqin hosil qiladi. Ular birgalikda "
  "ishlaganda shovqin darajasi qancha bo‘ladi?",
  "10*log10(10**6+10**7)", ["60+70", "(60+70)/2", "70+3"], "dB",
  "Manbalar qo‘shilganda detsibellar emas, intensivliklar qo‘shiladi: I = I₀(10⁶ + 10⁷) = 1,1·10⁷ I₀. "
  "L = 10 lg(1,1·10⁷) ≈ 70,4 dB. "
  "Kuchsizroq manba umumiy darajani juda kam oshiradi. "
  "+3 dB qoidasi faqat bir xil darajali ikki manba uchun to‘g‘ri; 130 dB esa dB larni qo‘shib yuborish xatosi.",
  "278–285", "fzi_056")

M("0 °C da havoda tovush tezligi 330 m/s. Havo temperaturasi −33 °C bo‘lganda tovush tezligi qancha bo‘ladi?",
  "330*(240/273)**0.5", ["330", "330*240/273", "330*(273/240)**0.5"], "m/s",
  "Gazda tovush tezligi v = √(γRT/M), ya’ni absolyut temperatura kvadrat ildiziga proporsional. "
  "T = 240 K va 273 K: v = 330·√(240/273) ≈ 309 m/s. "
  "Tezlikni T ga to‘g‘ri proporsional deb olish (290 m/s) — ildizni unutish. "
  "Selsiy shkalasidagi temperaturani to‘g‘ridan to‘g‘ri qo‘yish mumkin emas.",
  "278–285", ["fzi_056", "fzi_059"])

M("Jismning garmonik tebranish grafigi berilgan. Jism tezlanishining eng katta qiymatini toping.",
  "(2*pi/0.8)**2*0.04", ["2*pi/0.8*0.04", "(2*pi/0.8)**2*0.04/2", "(2*pi/0.8)**2*4"], "m/s²",
  "Grafikdan amplituda A = 4 sm = 0,04 m, davr T = 0,8 s. "
  "Siklik chastota ω = 2π/T ≈ 7,85 rad/s. "
  "Eng katta tezlanish a_max = ω²A ≈ 2,47 m/s². "
  "0,314 m/s — eng katta tezlik (ωA); santimetrni metrga o‘tkazmaslik 247 degan xato son beradi.",
  "242–247", ["fzi_052", "fzi_049"],
  rasm={"tur": "grafik", "x": "t, s", "y": "x, sm", "x_min": 0, "x_max": 1.6, "y_min": -5, "y_max": 5,
        "qadam_x": 0.2, "qadam_y": 1,
        "chiziqlar": [{"nuqtalar": [[round(i * 0.05, 2), round(4 * math.sin(2 * math.pi * i * 0.05 / 0.8), 3)] for i in range(33)], "nom": "x"}]})

M("Bikrligi 40 N/m bo‘lgan prujinaga osilgan 0,4 kg massali yuk tebranmoqda. Qanday uzunlikdagi matematik mayatnikning "
  "davri shunday bo‘ladi? g = 10 m/s².",
  "10*0.4/40", ["40/(10*0.4)", "0.4/40", "0.4"], "m",
  "Davrlar tengligi: 2π√(m/k) = 2π√(L/g), bundan L = gm/k. "
  "L = 10·0,4/40 = 0,1 m. "
  "Bu aslida yukning muvozanatdagi statik cho‘zilishi mg/k ga teng — chiroyli bog‘lanish. "
  "1 m javobi nisbatni teskari olishdan kelib chiqadi.",
  "254–259", ["fzi_051", "fzi_050"])

M("Bikrligi 200 N/m bo‘lgan prujinaga mahkamlangan 0,5 kg massali yuk 5 sm amplituda bilan tebranmoqda. Muvozanat "
  "holatidan 3 sm uzoqlikda yuk tezligi qancha?",
  "(200/0.5*(0.05**2-0.03**2))**0.5", ["(200/0.5)**0.5*0.05", "(200/0.5)**0.5*0.03", "(200/0.5)**0.5*(0.05-0.03)"], "m/s",
  "Energiya saqlanishi: kA²/2 = kx²/2 + mv²/2. "
  "v = √(k/m·(A² − x²)) = √(400·0,0016) = 0,8 m/s. "
  "1 m/s — muvozanat holatidagi eng katta tezlik. "
  "Tezlikni (A − x) ga proporsional deb olish (0,4 m/s) — tipik xato.",
  "260–264", ["fzi_053", "fzi_050"])

M("Prujinaga osilgan yuk muvozanat holatida prujinani 2,5 sm ga cho‘zadi. Yuk tik yo‘nalishda tebransa, tebranish "
  "davri qancha bo‘ladi? g = 10 m/s².",
  "2*pi*(0.025/10)**0.5", ["2*pi*(2.5/10)**0.5", "2*pi*(0.05/10)**0.5", "(0.025/10)**0.5"], "s",
  "Muvozanatda mg = kΔl, demak m/k = Δl/g. "
  "T = 2π√(Δl/g) = 2π·0,05 ≈ 0,314 s. "
  "Yuk massasi va bikrlik alohida berilmasa ham, davr statik cho‘zilishdan topiladi. "
  "Santimetrni metrga o‘tkazmaslik 3,14 s degan xato javob beradi.",
  "248–253", ["fzi_050", "fzi_020"])

M("Uzunligi 2,5 m bo‘lgan arg‘imchoqni qanday chastota bilan turtib turilsa, uning tebranish amplitudasi eng tez ortadi? "
  "Arg‘imchoqni matematik mayatnik deb hisoblang, g = 10 m/s².",
  "(10/2.5)**0.5/(2*pi)", ["(10/2.5)**0.5", "1/(2*pi*(10/2.5)**0.5)", "2*(10/2.5)**0.5/(2*pi)"], "Hz",
  "Rezonans majburlovchi chastota xususiy chastotaga teng bo‘lganda bo‘ladi. "
  "ν = √(g/L)/(2π) = 2/(2π) ≈ 0,318 Hz, ya’ni har 3,14 s da bir turtki. "
  "2 Hz — siklik chastota ω, uni Hz da ifodalab bo‘lmaydi. "
  "Har ikkinchi tebranishda turtish ham amplitudani oshiradi, lekin sekinroq.",
  "265–270", ["fzi_054", "fzi_051"])

M("Avtomobil vertikal qoya tomon 20 m/s tezlik bilan harakatlanib signal berdi va aks-sadoni 2 s dan keyin eshitdi. "
  "Signal berilgan paytda avtomobil qoyadan qancha uzoqlikda bo‘lgan? Tovush tezligi 340 m/s.",
  "(340+20)*2/2", ["340*2/2", "(340-20)*2/2", "(340+20)*2"], "m",
  "2 s ichida tovush va avtomobil bosgan yo‘llar yig‘indisi boshlang‘ich masofaning ikki baravariga teng: 340·2 + 20·2 = 2d. "
  "Demak d = 360 m. "
  "Avtomobil harakatini hisobga olmaslik 340 m beradi. "
  "320 m javobi avtomobil qoyadan uzoqlashayotgan holatga mos.",
  "278–285", ["fzi_056", "fzi_008"])

M("Relsning bir uchiga bolg‘a bilan urildi. Ikkinchi uchidagi kuzatuvchi ikki tovushni — rels orqali va havo orqali "
  "kelganini 2 s oraliq bilan eshitdi. Tovush tezligi havoda 340 m/s, po‘latda 5000 m/s. Rels uzunligini toping.",
  "2/(1/340-1/5000)", ["340*2", "5000*2", "2*340*5000/(5000+340)"], "m",
  "Ikki tovush bir xil masofani turli tezlik bilan o‘tadi: L/340 − L/5000 = 2. "
  "L = 2/(1/340 − 1/5000) ≈ 730 m. "
  "Faqat havodagi tezlikni olish (680 m) relsdagi tovush ham vaqt sarflashini unutishdir. "
  "Shu usul bilan qattiq jismlarda tovush tezligini o‘lchash mumkin.",
  "278–285", ["fzi_056"])

M("Langarda turgan qayiqdan qaraganda to‘lqin cho‘qqilari orasidagi masofa 6 m. Qayiq to‘lqinlarga qarshi 1 m/s tezlik "
  "bilan suzganda cho‘qqilar har 1,5 s da qayiqqa urila boshladi. To‘lqinlarning tarqalish tezligini toping.",
  "6/1.5-1", ["6/1.5", "6/1.5+1", "6/1.5/2"], "m/s",
  "Qayiqqa nisbatan to‘lqin tezligi v + 1, cho‘qqilar orasi esa 6 m: (v + 1)·1,5 = 6. "
  "Bundan v = 4 − 1 = 3 m/s. "
  "4 m/s — qayiqqa nisbatan tezlik, suvga nisbatan emas. "
  "To‘lqin uzunligi qayiq harakatiga bog‘liq emas, o‘zgaradigani faqat urilishlar davri.",
  "271–277", ["fzi_055", "fzi_004"])

M("Davrlari 1,5 s va 1,2 s bo‘lgan ikki mayatnik bir vaqtda bir xil fazada tebrana boshladi. Eng kamida qancha vaqtdan "
  "keyin ular yana bir vaqtda boshlang‘ich holatdan bir xil yo‘nalishda o‘tadi?",
  "1.5*1.2/(1.5-1.2)", ["1.5+1.2", "1.5*1.2", "1.5*1.2/(1.5+1.2)"], "s",
  "Tez mayatnik sekiniga nisbatan bir to‘liq tebranishga o‘zib ketganda fazalar yana mos tushadi: t/1,2 − t/1,5 = 1. "
  "t = 1,5·1,2/(1,5 − 1,2) = 6 s. "
  "Tekshiruv: 6 s da birinchisi 4, ikkinchisi 5 ta to‘liq tebranish qiladi. "
  "Davrlarni qo‘shish yoki ko‘paytirish (2,7 s, 1,8 s) butun son tebranish shartini bajarmaydi.",
  "242–247", ["fzi_049", "fzi_051"])

M("0,1 kg massali yuk prujinada tebranmoqda; tizim potensial energiyasining siljishga bog‘liqlik grafigi berilgan, "
  "amplituda 4 sm. x = 2 sm nuqtada yuk tezligini toping.",
  "(2*(8-2)*1e-3/0.1)**0.5", ["(2*8e-3/0.1)**0.5", "(2*4e-3/0.1)**0.5", "(2*2e-3/0.1)**0.5"], "m/s",
  "Grafikdan to‘liq energiya E = E_p(4 sm) = 8 mJ, x = 2 sm da E_p = 2 mJ. "
  "Kinetik energiya 8 − 2 = 6 mJ. "
  "v = √(2·0,006/0,1) ≈ 0,35 m/s. "
  "Potensial energiyani siljishga chiziqli deb olish (E_p = 4 mJ) parabolik bog‘lanishni unutishdir.",
  "260–264", ["fzi_053", "fzi_037"],
  rasm={"tur": "grafik", "x": "x, sm", "y": "Eₚ, mJ", "x_min": -4, "x_max": 4, "y_min": 0, "y_max": 8,
        "qadam_x": 1, "qadam_y": 1, "chiziqlar": [{"nuqtalar": [[x / 2, (x / 2) ** 2 / 2] for x in range(-8, 9)], "nom": "Eₚ"}]})

M("Yerda tebranish davri 2 s bo‘lgan matematik mayatnik Oyga olib borildi. Oyda erkin tushish tezlanishi Yerdagidan 6 "
  "marta kichik. Mayatnikning Oydagi tebranish davrini toping.",
  "2*6**0.5", ["2*6", "2/6**0.5", "2*3"], "s",
  "T = 2π√(L/g) bo‘lgani uchun g 6 marta kamaysa, davr √6 ≈ 2,45 marta ortadi. "
  "T = 2·2,45 ≈ 4,9 s. "
  "Davrni g ga teskari proporsional deb olish 12 s beradi. "
  "Prujinali mayatnik davri esa Oyda o‘zgarmas edi.",
  "254–259", ["fzi_051", "fzi_018"])

M("Zilzila o‘chog‘idan bo‘ylama to‘lqinlar 8 km/s, ko‘ndalang to‘lqinlar 4,5 km/s tezlik bilan tarqaladi. Seysmik "
  "stansiya ularni 30 s oraliq bilan qayd etdi. O‘choqqacha masofani toping.",
  "30/(1/4.5-1/8)", ["8*30", "4.5*30", "(8-4.5)*30"], "km",
  "Ikki to‘lqin bir xil masofani turli vaqtda o‘tadi: L/4,5 − L/8 = 30. "
  "L = 30/(0,2222 − 0,125) ≈ 309 km. "
  "Tezliklar ayirmasini vaqtga ko‘paytirish (105 km) — tipik xato, chunki to‘lqinlar bir paytda chiqadi, lekin bir paytda yetmaydi. "
  "Uch stansiya ma’lumotidan o‘choqning aniq joyi topiladi.",
  "271–277", "fzi_055")

yoz(6)
