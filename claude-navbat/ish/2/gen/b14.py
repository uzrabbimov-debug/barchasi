# -*- coding: utf-8 -*-
"""14-bo‘lim. OPTIKA — 30 ta MS+ masala."""
from umumiy import M, yoz, f

DEG = lambda x: f(x, 3) + "°"
PCT = lambda x: f(x, 3) + " %"
TA = lambda x: f(x, 3) + " ta"

M("Ikki yassi ko‘zgu bir-biriga 60° burchak ostida joylashgan, ular orasida buyum turibdi. Ko‘zgularda buyumning "
  "nechta tasviri hosil bo‘ladi?",
  "360/60-1", ["360/60", "360/60/2", "360/60-2"], "ta",
  "Burchak ostidagi ko‘zgular uchun tasvirlar soni N = 360°/α − 1 (360/α butun son bo‘lganda). "
  "N = 6 − 1 = 5. "
  "6 javobi buyumning o‘zini ham tasvir deb hisoblashdir. "
  "Ko‘zgular parallel bo‘lsa (α → 0), tasvirlar soni cheksiz bo‘ladi.",
  "666–670", ["fzi_123"], yoz=TA)

M("Quyosh gorizontdan 30° balandlikda turibdi. Quyosh nurlarini tik pastga — quduq tubiga yo‘naltirish uchun yassi "
  "ko‘zguni gorizont bilan qanday burchak ostida o‘rnatish kerak?",
  "(90+30)/2", ["30", "45", "(30+90)/2+15"], "°",
  "Tushgan nur (Quyoshga qarab) gorizontdan 30° yuqorida, qaytgan nur tik pastga: ular orasidagi burchak 30° + 90° = 120°. "
  "Ko‘zgu normali shu burchakni teng ikkiga bo‘ladi va gorizontdan 30° pastga yo‘naladi. "
  "Ko‘zgu tekisligi normalga perpendikulyar, demak gorizont bilan 60° hosil qiladi. "
  "45° javobi Quyosh gorizontda turgan holga mos.",
  "666–670", ["fzi_123"], yoz=DEG)

M("Quyosh nurlanish spektridagi energiya eng ko‘p to‘g‘ri keladigan to‘lqin uzunligi taxminan 500 nm. Quyosh sirtining "
  "temperaturasini baholang. Vin doimiysi 2,9·10⁻³ m·K.",
  "2.9e-3/500e-9", ["2.9e-3/500e-9/2", "2.9e-3*500e-9*1e12", "2.9e-3/500e-9-273+5000"], "K",
  "Vinning siljish qonuni: λ_max·T = b. "
  "T = 2,9·10⁻³/5·10⁻⁷ = 5800 K. "
  "Jism qizigan sari nurlanish maksimumi qisqa to‘lqinlar tomonga siljiydi. "
  "Nanometrni metrga o‘tkazmaslik natijani milliard marta buzadi.",
  "741–746", ["fzi_135"])

M("Hovuz tubida tanga yotibdi. Hovuzda 2 m suv (n = 4/3), uning ustida 1 m qalinlikda yog‘ (n = 1,5) qatlami bor. "
  "Tik yuqoridan qaragan kuzatuvchiga tanga qanday chuqurlikda ko‘rinadi?",
  "2/(4/3)+1/1.5", ["2+1", "(2+1)/(4/3)", "(2+1)/1.5"], "m",
  "Tik qarashda har bir qatlamning ko‘rinma qalinligi h/n ga teng. "
  "Suv qatlami 2/(4/3) = 1,5 m, yog‘ qatlami 1/1,5 ≈ 0,67 m bo‘lib ko‘rinadi. "
  "Jami ≈ 2,17 m. "
  "Butun qatlamni bitta sindirish ko‘rsatkichi bilan hisoblash qatlamlar turli ekanini unutishdir.",
  "677–682", ["fzi_124"])

M("Suv havzasida 2 m chuqurlikda nuqtaviy yorug‘lik manbai joylashgan. Suvning sindirish ko‘rsatkichi 4/3. Suv sirtida "
  "nur chiqib keta oladigan doiraning radiusini toping.",
  "2*tan(asin(3/4))", ["2*3/4", "2/tan(asin(3/4))", "2/(3/4)"], "m",
  "Doira chetida nurlar to‘la ichki qaytish chegaraviy burchagi ostida tushadi: sin α₀ = 1/n = 0,75. "
  "Radius R = h·tg α₀ = 2·1,134 ≈ 2,27 m. "
  "Bu doiradan tashqariga tushgan nurlar suvga to‘liq qaytadi. "
  "tg o‘rniga sin olish (1,5 m) radiusni kamaytirib yuboradi.",
  "677–682", ["fzi_126"])

M("Optik tola o‘zagining sindirish ko‘rsatkichi 1,5, qobig‘iniki 1,4. Tola uchiga havodan tushgan nur o‘zakda to‘la "
  "ichki qaytish bilan tarqalishi uchun tola o‘qiga nisbatan eng katta tushish burchagi qancha?",
  "degrees(asin((1.5**2-1.4**2)**0.5))", ["degrees(asin(1.4/1.5))", "degrees(asin(1.5-1.4))*3.5", "degrees(asin(1/1.5))"], "°",
  "O‘zak–qobiq chegarasida to‘la qaytish uchun sin φ ≥ 1,4/1,5, ya’ni o‘zakdagi nur o‘qqa nisbatan β ≤ 90° − φ. "
  "Tola uchida sinish qonuni: sin α = n₁ sin β ≤ √(n₁² − n₂²) ≈ 0,539. "
  "α_max ≈ 32,6°. "
  "Chegaraviy burchakning o‘zini (69°) javob deb olish nur yo‘nalishini o‘qqa emas, normalga nisbatan o‘lchashdir.",
  "677–682", ["fzi_126", "fzi_124"], yoz=DEG)

M("Qalinligi 3 sm, sindirish ko‘rsatkichi 1,5 bo‘lgan shisha plastinkaga nur 60° burchak ostida tushdi. Plastinkadan "
  "chiqqan nur dastlabki yo‘nalishidan qancha masofaga suriladi?",
  "3*sin(radians(60)-asin(sin(radians(60))/1.5))/cos(asin(sin(radians(60))/1.5))", ["3", "3*tan(radians(60)-asin(sin(radians(60))/1.5))", "3*sin(radians(60))-3*sin(asin(sin(radians(60))/1.5))"], "sm",
  "Sinish burchagi: sin β = sin 60°/1,5 ≈ 0,577, β ≈ 35,3°. "
  "Plastinkadagi nur yo‘li d/cos β ≈ 3,67 sm. "
  "Surilish x = d sin(α − β)/cos β ≈ 1,54 sm; chiqqan nur tushgan nurga parallel. "
  "Plastinka qalinligini javob deb olish geometrik ma’noga ega emas.",
  "677–682", ["fzi_124"])

M("Fokus masofasi 20 sm bo‘lgan yig‘uvchi linzadan 30 sm uzoqlikda buyum turibdi. Buyum va uning tasviri orasidagi "
  "masofani toping.",
  "30+1/(1/20-1/30)", ["1/(1/20-1/30)", "1/(1/20+1/30)", "1/(1/20-1/30)-30"], "sm",
  "Linza formulasi: 1/d + 1/f = 1/F, bundan f = 1/(1/20 − 1/30) = 60 sm. "
  "Tasvir haqiqiy, linzaning narigi tomonida; buyum va tasvir orasi 30 + 60 = 90 sm. "
  "60 sm — tasvirning linzadan masofasi. "
  "Ishorani adashtirish (12 sm) 1/F = 1/d − 1/f deb yozishdan kelib chiqadi.",
  "688–694", ["fzi_128"])

M("Buyum va ekran orasidagi masofa 80 sm. Ular orasida fokus masofasi 15 sm bo‘lgan yig‘uvchi linza siljitilmoqda. "
  "Ekranda aniq tasvir hosil bo‘ladigan linzaning ikki holati orasidagi masofani toping.",
  "(80**2-4*80*15)**0.5", ["80-4*15", "4*15", "80"], "sm",
  "d + f = L va 1/d + 1/f = 1/F dan d² − Ld + LF = 0. "
  "Ildizlar d = (80 ± √(6400 − 4800))/2 = 60 sm va 20 sm. "
  "Holatlar orasidagi masofa √(L² − 4LF) = 40 sm. "
  "Ikki holat simmetrik: biri kattalashtirilgan, ikkinchisi kichiklashtirilgan tasvir beradi.",
  "688–694", ["fzi_128"])

M("Fokus masofasi 20 sm bo‘lgan sochuvchi linzadan 20 sm uzoqlikda buyum turibdi. Tasvir linzadan qanday masofada hosil "
  "bo‘ladi?",
  "1/(1/20+1/20)", ["20", "1/(1/20+1/20)*4", "1/(1/20+1/20)*2/3"], "sm",
  "Sochuvchi linza uchun 1/d − 1/|f| = −1/|F|, bundan 1/|f| = 1/20 + 1/20 va |f| = 10 sm. "
  "Tasvir mavhum, to‘g‘ri, kichiklashgan (Γ = 0,5) va buyum tomonda joylashadi. "
  "Yig‘uvchi linzadagidek tasvir cheksizlikda yoki 20 sm da deb o‘ylash ishoralar qoidasini buzishdir. "
  "Sochuvchi linza har doim mavhum tasvir beradi.",
  "688–694", ["fzi_128", "fzi_127"], yoz=lambda x: f(x, 3) + " sm (mavhum)")

M("Optik kuchlari +5 dptr va −3 dptr bo‘lgan ikki yupqa linza bir-biriga zich taqab qo‘yilgan. Tizimning fokus "
  "masofasini toping.",
  "1/(5-3)*100", ["1/(5+3)*100", "100/5+100/3", "(1/5-1/3)*-100"], "sm",
  "Zich taqalgan yupqa linzalar optik kuchlari qo‘shiladi: D = 5 − 3 = 2 dptr. "
  "F = 1/D = 0,5 m = 50 sm. "
  "Ishoralarni hisobga olmaslik 8 dptr va 12,5 sm beradi. "
  "Fokus masofalarini to‘g‘ridan to‘g‘ri qo‘shish yoki ayirish noto‘g‘ri.",
  "688–694", ["fzi_128"])

M("Yaqindan ko‘ruvchi odam 40 sm dan uzoqdagi narsalarni aniq ko‘rmaydi. Unga uzoqni yaxshi ko‘rishi uchun qanday optik "
  "kuchli ko‘zoynak kerak?",
  "-1/0.4", ["1/0.4", "-1/0.25", "-0.4"], "dptr",
  "Ko‘zoynak cheksizlikdagi buyumning mavhum tasvirini aniq ko‘rish chegarasida (40 sm da) hosil qilishi kerak. "
  "Bu sochuvchi linza: F = −40 sm, D = −2,5 dptr. "
  "Musbat ishora (yig‘uvchi linza) uzoqdan ko‘ruvchi ko‘z uchun. "
  "−4 dptr javobi eng yaxshi ko‘rish masofasi (25 sm) bilan adashtirishdan kelib chiqadi.",
  "695–700", ["fzi_129"], yoz=lambda x: ("+" if x > 0 else "") + f(x, 3) + " dptr")

M("Rentgen trubkasiga 50 kV kuchlanish berilgan. Trubka nurlanishining eng qisqa to‘lqin uzunligini toping. "
  "h = 6,63·10⁻³⁴ J·s, c = 3·10⁸ m/s, e = 1,6·10⁻¹⁹ C.",
  "6.63e-34*3e8/(1.6e-19*50e3)*1e12", ["6.63e-34*3e8/(1.6e-19*50e3)*1e12/2", "6.63e-34*3e8/(1.6e-19*50e3)*1e12*2", "6.63e-34*3e8/(1.6e-19*50e3)*1e12/10"], "pm",
  "Elektron anodga eU energiya bilan yetadi; uni bitta fotonga to‘liq berganda eng qisqa to‘lqin hosil bo‘ladi. "
  "λ_min = hc/(eU) ≈ 2,49·10⁻¹¹ m ≈ 24,9 pm. "
  "Kuchlanish oshirilsa, λ_min kamayadi — nurlar «qattiqlashadi». "
  "Spektrning qisqa to‘lqinli chegarasi anod materialiga bog‘liq emas.",
  "741–746", ["fzi_137", "fzi_136"])

M("Mikroskop obyektivining fokus masofasi 4 mm, okulyarniki 25 mm, tubus uzunligi (fokuslar orasidagi masofa) 16 sm. "
  "Eng yaxshi ko‘rish masofasi 25 sm. Mikroskopning kattalashtirishini toping.",
  "160*250/(4*25)", ["250/4", "160/4", "160*250/(4*25)*4"], "marta",
  "Mikroskop kattalashtirishi Γ = δD/(F₁F₂). "
  "Γ = 160·250/(4·25) = 400 marta. "
  "Faqat obyektiv yoki faqat okulyar kattalashtirishini olish (40 yoki 62,5) — tizimni to‘liq ko‘rmaslik. "
  "Umumiy kattalashtirish ikki bosqich kattalashtirishlari ko‘paytmasiga teng.",
  "695–700", ["fzi_129"])

M("Yung tajribasida tirqishlar orasidagi masofa 0,5 mm, ekrangacha masofa 2 m, yorug‘lik to‘lqin uzunligi 500 nm. "
  "Ekrandagi qo‘shni yorug‘ yo‘llar orasidagi masofani toping.",
  "500e-9*2/0.5e-3*1000", ["500e-9*2/0.5e-3*1000/2", "500e-9*2/0.5e-3*1000*2", "500e-9*2/0.5e-3*100"], "mm",
  "Interferension yo‘llar kengligi Δx = λL/d. "
  "Δx = 5·10⁻⁷·2/5·10⁻⁴ = 2·10⁻³ m = 2 mm. "
  "Yorug‘ va qorong‘i yo‘l orasidagi masofa bundan ikki baravar kichik (1 mm). "
  "Tirqishlarni yaqinlashtirsak, yo‘llar kengayadi.",
  "701–706", ["fzi_130"])

M("Sovun pardasi (n = 1,33) havoda turibdi va unga tik tushgan 532 nm to‘lqin uzunlikli yashil yorug‘likni eng kuchli "
  "qaytaradi. Pardaning eng kichik qalinligini toping.",
  "532/(4*1.33)", ["532/(2*1.33)", "532/1.33", "532/4"], "nm",
  "Parda yuqori sirtidan qaytgan nur yarim to‘lqin yo‘qotadi, pastki sirtidan qaytgani esa yo‘qotmaydi. "
  "Maksimum sharti: 2nd + λ/2 = kλ, eng kichik qalinlik k = 1 da: d = λ/(4n) = 100 nm. "
  "Yarim to‘lqin yo‘qotishni hisobga olmaslik d = λ/(2n) = 200 nm beradi — bu qaytgan yorug‘lik minimumi. "
  "Sindirish ko‘rsatkichiga bo‘lishni unutish (133 nm) parda ichidagi to‘lqin uzunligi qisqarishini e’tiborsiz qoldiradi.",
  "701–706", ["fzi_130"])

M("Har millimetrida 500 ta shtrix bo‘lgan difraksion panjaraga 600 nm to‘lqin uzunlikli yorug‘lik tik tushmoqda. "
  "Ekranda jami nechta bosh maksimum kuzatiladi?",
  "2*floor(1e-3/500/600e-9)+1", ["floor(1e-3/500/600e-9)", "2*floor(1e-3/500/600e-9)", "floor(1e-3/500/600e-9)+1"], "ta",
  "Panjara davri d = 1/500 mm = 2 μm. "
  "Eng katta tartib k ≤ d/λ = 3,33, ya’ni k_max = 3. "
  "Markaziy maksimum va ikki tomonda 3 tadan: jami 2·3 + 1 = 7 ta. "
  "Faqat bir tomondagi maksimumlarni sanash (3 ta) yoki markaziyni unutish (6 ta) tipik xatolar.",
  "707–711", ["fzi_131"], yoz=TA)

M("Davri 2 μm bo‘lgan difraksion panjaraga 500 nm to‘lqin uzunlikli yorug‘lik tik tushmoqda. Ikkinchi tartibli "
  "maksimum qanday burchak ostida kuzatiladi?",
  "degrees(asin(2*500e-9/2e-6))", ["degrees(asin(500e-9/2e-6))", "2*degrees(asin(2*500e-9/2e-6))", "degrees(2*500e-9/2e-6)"], "°",
  "Panjara formulasi: d sin φ = kλ. "
  "sin φ = 2·5·10⁻⁷/2·10⁻⁶ = 0,5, φ = 30°. "
  "Birinchi tartib uchun burchak ≈ 14,5° — ikkinchisi uning ikki barobari emas, chunki sinus chiziqli emas. "
  "Radianni gradus deb olish (≈ 28,6) ham xato.",
  "707–711", ["fzi_131"], yoz=DEG)

M("Tabiiy yorug‘lik bir-biriga nisbatan o‘tkazish tekisliklari 60° burilgan ikki polyaroiddan o‘tdi. O‘tgan yorug‘lik "
  "intensivligi boshlang‘ich intensivlikning necha foizini tashkil qiladi? Yutilish yo‘q.",
  "0.5*cos(radians(60))**2*100", ["cos(radians(60))**2*100", "cos(radians(60))*100", "0.5*cos(radians(60))**2*100/2"], "%",
  "Birinchi polyaroid tabiiy yorug‘likning yarmini o‘tkazadi va uni qutblaydi. "
  "Ikkinchisidan Malyus qonuni bo‘yicha I = I₁cos²60° = I₁/4 o‘tadi. "
  "Jami I₀/8 = 12,5 %. "
  "Birinchi polyaroidda yarmi yo‘qolishini unutish 25 % beradi.",
  "718–726", ["fzi_132"], yoz=PCT)

M("Yorug‘lik havodan sindirish ko‘rsatkichi √3 bo‘lgan shishaga Bryuster burchagi ostida tushmoqda. Sinish burchagini toping.",
  "90-degrees(atan(3**0.5))", ["degrees(atan(3**0.5))", "degrees(asin(1/3**0.5))", "45"], "°",
  "Bryuster sharti: tg α_B = n = √3, ya’ni α_B = 60°. "
  "Bu holda qaytgan va singan nurlar perpendikulyar: β = 90° − 60° = 30°. "
  "Sinish qonuni bilan tekshiramiz: sin 60°/sin 30° = √3. "
  "Qaytgan nur bu holda to‘liq qutblangan bo‘ladi.",
  "718–726", ["fzi_132", "fzi_124"], yoz=DEG)

M("Myuonning xususiy yashash vaqti 2,2 μs. U atmosferada 0,99c tezlik bilan harakatlanmoqda. Yerdagi kuzatuvchi "
  "nuqtai nazaridan myuon yemirilguncha qancha masofa o‘tadi? c = 3·10⁸ m/s.",
  "0.99*3e8*2.2e-6/(1-0.99**2)**0.5/1000", ["0.99*3e8*2.2e-6/1000", "0.99*3e8*2.2e-6*(1-0.99**2)**0.5/1000", "0.99*3e8*2.2e-6/(1-0.99**2)/1000"], "km",
  "Harakatlanayotgan soat sekin yuradi: τ = τ₀/√(1 − v²/c²) ≈ 2,2·7,09 ≈ 15,6 μs. "
  "Masofa l = vτ ≈ 0,99·3·10⁸·1,56·10⁻⁵ ≈ 4,63 km. "
  "Klassik hisob (0,65 km) myuonlar atmosfera ostiga yetib kelishini tushuntira olmaydi. "
  "Myuon sistemasida esa atmosfera qalinligi shuncha marta qisqargan bo‘ladi.",
  "727–732", ["fzi_133"])

M("Sterjen o‘z uzunligi bo‘ylab harakatlanmoqda. Qo‘zg‘almas kuzatuvchi o‘lchagan uzunligi xususiy uzunligining yarmiga "
  "teng bo‘lishi uchun sterjen qanday tezlikda harakatlanishi kerak? Javobni c ulushlarida bering.",
  "(1-0.5**2)**0.5", ["0.5", "0.5**0.5", "1-0.5**2"], "",
  "Uzunlik qisqarishi: l = l₀√(1 − v²/c²). "
  "√(1 − v²/c²) = 0,5, bundan v = c√0,75 ≈ 0,866c. "
  "Tezlikni uzunlik qisqarishiga chiziqli bog‘liq deb olish (0,5c) noto‘g‘ri. "
  "0,75 — ildiz chiqarilmagan qiymat.",
  "727–732", ["fzi_133"], yoz=lambda x: f(x, 3) + "c")

M("1 g modda massasiga ekvivalent energiyani toshko‘mir yoqib olish uchun qancha ko‘mir kerak? Ko‘mirning solishtirma "
  "yonish issiqligi 3·10⁷ J/kg, c = 3·10⁸ m/s.",
  "1e-3*(3e8)**2/3e7/1000", ["1*(3e8)**2/3e7/1000", "1e-3*3e8/3e7/1000*1e6", "1e-3*(3e8)**2/3e7/1000/10"], "t",
  "Massa–energiya bog‘lanishi: E = mc² = 10⁻³·9·10¹⁶ = 9·10¹³ J. "
  "Ko‘mir massasi m = E/q = 9·10¹³/3·10⁷ = 3·10⁶ kg = 3000 t. "
  "Massani grammda qoldirish 1000 marta katta natija beradi. "
  "Yadro reaksiyalarida massaning juda kichik qismi energiyaga aylansa ham, ulkan energiya ajraladi.",
  "733–740", ["fzi_134"])

M("Elektronning kinetik energiyasi uning tinchlikdagi energiyasiga teng. Elektron tezligini c ulushlarida toping.",
  "(1-1/2**2)**0.5", ["2**0.5", "1/2**0.5", "0.5"], "",
  "To‘liq energiya E = E₀ + E_k = 2mc², ya’ni γ = 2. "
  "1/√(1 − v²/c²) = 2, bundan v = c√(3/4) ≈ 0,866c. "
  "Klassik formula mv²/2 = mc² dan v = √2·c chiqadi — yorug‘likdan tez, bu mumkin emas. "
  "Yuqori energiyalarda faqat relyativistik formulalar to‘g‘ri.",
  "733–740", ["fzi_134", "fzi_133"], yoz=lambda x: f(x, 3) + "c")

M("Quvvati 1 mW bo‘lgan lazer 500 nm to‘lqin uzunlikli yorug‘lik chiqaradi. Lazer har sekundda nechta foton chiqaradi? "
  "h = 6,63·10⁻³⁴ J·s, c = 3·10⁸ m/s.",
  "1e-3*500e-9/(6.63e-34*3e8)", ["1*500e-9/(6.63e-34*3e8)", "1e-3/1.6e-19", "1e-3*500e-9/(6.63e-34*3e8)/1000"], "ta",
  "Bitta foton energiyasi E = hc/λ ≈ 3,98·10⁻¹⁹ J (≈ 2,5 eV). "
  "Sekundiga fotonlar soni N = P/E = 10⁻³/3,98·10⁻¹⁹ ≈ 2,5·10¹⁵. "
  "Quvvatni elementar zaryadga bo‘lish (6,25·10¹⁵) foton energiyasini 1 eV deb olishga teng. "
  "Kichik lazer ham juda ko‘p foton chiqaradi — shuning uchun yorug‘lik uzluksiz ko‘rinadi.",
  "741–746", ["fzi_136"])

M("Chiqish ishi 2 eV bo‘lgan metall 400 nm to‘lqin uzunlikli yorug‘lik bilan yoritildi. Fotoelektronlarni to‘xtatuvchi "
  "kuchlanishni toping. hc = 1240 eV·nm.",
  "1240/400-2", ["1240/400", "2", "1240/400+2"], "V",
  "Foton energiyasi hc/λ = 1240/400 = 3,1 eV. "
  "Eynshteyn tenglamasi: E_k max = 3,1 − 2 = 1,1 eV. "
  "To‘xtatuvchi kuchlanish eU = E_k max, U = 1,1 V. "
  "Foton energiyasini to‘g‘ridan to‘g‘ri kuchlanish deb olish (3,1 V) chiqish ishini unutishdir.",
  "747–752", ["fzi_138"])

M("Volframning chiqish ishi 4,5 eV. Volfram uchun fotoeffektning qizil chegarasi (eng katta to‘lqin uzunligi) qancha? "
  "hc = 1240 eV·nm.",
  "1240/4.5", ["1240/4.5*2", "1240/4.5/2", "4.5*1240/10/1.5"], "nm",
  "Qizil chegarada foton energiyasi chiqish ishiga teng: hc/λ₀ = A. "
  "λ₀ = 1240/4,5 ≈ 276 nm — ultrabinafsha soha. "
  "Bundan uzun to‘lqinli yorug‘lik, intensivligi qanchalik katta bo‘lmasin, fotoeffekt bermaydi. "
  "Shuning uchun volfram ko‘rinadigan yorug‘likka sezgir emas.",
  "747–752", ["fzi_138"])

M("Fotoeffektda to‘xtatuvchi kuchlanishning yorug‘lik chastotasiga bog‘liqlik grafigi berilgan. Metallning chiqish "
  "ishini toping. h = 6,63·10⁻³⁴ J·s, e = 1,6·10⁻¹⁹ C.",
  "6.63e-34*5e14/1.6e-19", ["6.63e-34*10e14/1.6e-19", "6.63e-34*5e14/1.6e-19/2", "2.07/5"], "eV",
  "Grafik chastota o‘qini qizil chegara ν₀ = 5·10¹⁴ Hz da kesadi. "
  "Chiqish ishi A = hν₀ = 6,63·10⁻³⁴·5·10¹⁴ ≈ 3,3·10⁻¹⁹ J ≈ 2,07 eV. "
  "Grafik qiyaligi h/e — u barcha metallar uchun bir xil. "
  "Grafikdagi eng katta chastotani olish chiqish ishini ikki baravar oshiradi.",
  "747–752", ["fzi_138"],
  rasm={"tur": "grafik", "x": "ν, 10¹⁴ Hz", "y": "U, V", "x_min": 0, "x_max": 12, "y_min": 0, "y_max": 3,
        "qadam_x": 1, "qadam_y": 0.5, "chiziqlar": [{"nuqtalar": [[5, 0], [10, 2.07], [12, 2.9]], "nom": "U"}]})

M("Quvvati 1 W bo‘lgan lazer nuri ideal ko‘zguga tik tushib, to‘liq qaytmoqda. Nurning ko‘zguga bosim kuchini toping. "
  "c = 3·10⁸ m/s.",
  "2*1/3e8*1e9", ["1/3e8*1e9", "0", "4*1/3e8*1e9"], "nN",
  "Yorug‘lik impulsi oqimi P/c ga teng. "
  "To‘liq qaytishda impuls o‘zgarishi ikki baravar: F = 2P/c ≈ 6,67·10⁻⁹ N. "
  "3,33 nN — qora (yutuvchi) sirt uchun javob. "
  "Bu kuch juda kichik, lekin quyosh yelkanlari aynan shu hodisaga asoslangan.",
  "753–758", ["fzi_136"])

M("Tinch holatdan 100 V potensiallar farqida tezlatilgan elektronning de-Broyl to‘lqin uzunligini toping. "
  "h = 6,63·10⁻³⁴ J·s, mₑ = 9,1·10⁻³¹ kg, e = 1,6·10⁻¹⁹ C.",
  "6.63e-34/(2*9.1e-31*1.6e-19*100)**0.5*1e9", ["6.63e-34/(9.1e-31*1.6e-19*100)**0.5*1e9", "6.63e-34/(2*9.1e-31*1.6e-19*100)**0.5*1e9/2", "6.63e-34/(2*9.1e-31*1.6e-19*100)**0.5*1e9*2"], "nm",
  "Elektron impulsi p = √(2meU) ≈ 5,4·10⁻²⁴ kg·m/s. "
  "de-Broyl to‘lqin uzunligi λ = h/p ≈ 1,23·10⁻¹⁰ m = 0,123 nm. "
  "Bu kristall panjara davriga yaqin — shuning uchun elektronlar kristallda difraksiyalanadi. "
  "Impulsdagi 2 ni unutish 0,174 nm beradi.",
  "759–764", ["fzi_136"])

yoz(14)
