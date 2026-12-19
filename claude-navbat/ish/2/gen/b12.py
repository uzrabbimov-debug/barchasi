# -*- coding: utf-8 -*-
"""12-bo‘lim. ELEKTROMAGNIT HODISALAR — 30 ta MS+ masala."""
from umumiy import M, yoz, f

MU = "(4*pi*1e-7)"

M("Bir-biridan 10 sm masofadagi ikki uzun parallel simdan bir yo‘nalishda 10 A va 20 A tok o‘tmoqda. Simlar orasida "
  "magnit induksiya nolga teng bo‘lgan nuqta 10 A li simdan qanday masofada?",
  "10*10/(10+20)", ["10/2", "10*20/(10+20)", "10*10/(20-10)"], "sm",
  "To‘g‘ri tok maydoni B = μ₀I/(2πr). Bir yo‘nalishdagi toklar orasida maydonlar qarama-qarshi yo‘nalgan. "
  "10/x = 20/(10 − x) shartidan x ≈ 3,33 sm. "
  "Nol nuqta kuchsiz tokka yaqinroq bo‘ladi. "
  "Masofani o‘rtadan olish (5 sm) toklar tengligini nazarda tutadi.",
  "585–590", ["fzi_104"])

M("Bir-biridan 10 sm masofadagi ikki uzun parallel simdan qarama-qarshi yo‘nalishda 5 A dan tok o‘tmoqda. Simlar "
  "o‘rtasidagi nuqtada magnit induksiyani toping. μ₀ = 4π·10⁻⁷ H/m.",
  f"2*{MU}*5/(2*pi*0.05)*1e6", ["0", f"{MU}*5/(2*pi*0.05)*1e6", f"4*{MU}*5/(2*pi*0.05)*1e6"], "μT",
  "Har bir sim o‘rtada B₁ = μ₀I/(2πr) = 2·10⁻⁷·5/0,05 = 20 μT maydon hosil qiladi. "
  "Qarama-qarshi toklar orasida maydonlar bir tomonga yo‘nalib qo‘shiladi: 40 μT. "
  "Nol javobi bir yo‘nalishdagi toklar holati. "
  "Parma qoidasi bilan yo‘nalishlarni tekshirish shart.",
  "585–590", ["fzi_104"])

M("Radiusi 10 sm bo‘lgan aylanma o‘ramdan 5 A tok o‘tmoqda. O‘ram markazidagi magnit induksiyani toping. "
  "μ₀ = 4π·10⁻⁷ H/m.",
  f"{MU}*5/(2*0.1)*1e6", [f"{MU}*5/(2*pi*0.1)*1e6", f"{MU}*5/0.1*1e6", f"{MU}*5/(4*0.1)*1e6"], "μT",
  "Aylanma tok markazidagi induksiya B = μ₀I/(2R). "
  "B = 4π·10⁻⁷·5/0,2 ≈ 3,14·10⁻⁵ T = 31,4 μT. "
  "To‘g‘ri sim formulasini qo‘llash (10 μT) π marta kichik natija beradi. "
  "O‘ramning barcha qismlari markazda bir xil yo‘nalishda maydon hosil qiladi.",
  "585–590", ["fzi_104"])

M("Uzunligi 50 sm bo‘lgan solenoidda 500 ta o‘ram bor, undan 2 A tok o‘tmoqda. Solenoid ichidagi magnit induksiyani "
  "toping. μ₀ = 4π·10⁻⁷ H/m.",
  f"{MU}*500*2/0.5*1000", [f"{MU}*500*2/0.5*1000/2", f"{MU}*500*2/0.5*1000*2", f"{MU}*500*2/(2*pi*0.5)*1000"], "mT",
  "Uzun solenoid ichida maydon bir jinsli: B = μ₀NI/l. "
  "B = 4π·10⁻⁷·500·2/0,5 ≈ 2,51·10⁻³ T = 2,51 mT. "
  "Uzunlikka bo‘lmaslik o‘ramlar zichligini unutishdir. "
  "Solenoid uchlarida induksiya markazdagining yarmiga teng.",
  "585–590", ["fzi_104"])

M("Induksiyasi 0,2 T bo‘lgan bir jinsli magnit maydonda uzunligi 0,5 m bo‘lgan o‘tkazgich induksiya chiziqlariga 30° "
  "burchak ostida joylashgan, undan 4 A tok o‘tmoqda. Amper kuchini toping.",
  "0.2*4*0.5*sin(radians(30))", ["0.2*4*0.5", "0.2*4*0.5*cos(radians(30))", "0.2*4*0.5*sin(radians(30))/2"], "N",
  "Amper kuchi F = BIl sin α, bu yerda α — tok va induksiya vektori orasidagi burchak. "
  "F = 0,2·4·0,5·0,5 = 0,2 N. "
  "Kosinusni olish (0,35 N) burchakni noto‘g‘ri tanlashdir. "
  "O‘tkazgich induksiya chiziqlari bo‘ylab yotsa, kuch nolga teng bo‘ladi.",
  "580–584", ["fzi_105"])

M("Massasi 20 g, uzunligi 40 sm bo‘lgan gorizontal metall sterjen ikki yengil o‘tkazuvchi ipga osilgan va 0,25 T "
  "induksiyali gorizontal magnit maydonda unga perpendikulyar joylashgan. Iplarning tarangligi nolga teng bo‘lishi "
  "uchun sterjendan qanday tok o‘tishi kerak? g = 10 m/s².",
  "0.02*10/(0.25*0.4)", ["0.02*10*0.25*0.4", "0.02*10/(0.25*0.4)*4", "0.02*10/(0.25*0.4)*10"], "A",
  "Iplar bo‘shashishi uchun yuqoriga yo‘nalgan Amper kuchi og‘irlikni to‘liq muvozanatlashi kerak: BIl = mg. "
  "I = 0,2/(0,25·0,4) = 2 A. "
  "Massani grammda qoldirish 20 A degan xato javob beradi. "
  "Tok yo‘nalishini chap qo‘l qoidasi bilan tanlash kerak — teskari tokda taranglik ikki baravar ortadi.",
  "580–584", ["fzi_105", "fzi_019"])

M("Gorizont bilan 30° burchak hosil qilgan silliq parallel relslar ustida massasi 0,1 kg, uzunligi 0,2 m bo‘lgan "
  "o‘tkazgich yotibdi. Tizim 0,5 T induksiyali vertikal magnit maydonda joylashgan. O‘tkazgich muvozanatda turishi uchun "
  "undan qanday tok o‘tishi kerak? g = 10 m/s².",
  "0.1*10*tan(radians(30))/(0.5*0.2)", ["0.1*10*sin(radians(30))/(0.5*0.2)", "0.1*10/(0.5*0.2)", "0.1*10/tan(radians(30))/(0.5*0.2)"], "A",
  "Vertikal maydonda Amper kuchi gorizontal yo‘naladi. "
  "Qiyalik bo‘ylab muvozanat: BIl cos 30° = mg sin 30°, bundan I = mg tg 30°/(Bl) ≈ 5,77 A. "
  "5 A javobi Amper kuchini qiyalik bo‘ylab yo‘nalgan deb olishdan kelib chiqadi. "
  "Maydon yo‘nalishi kuch yo‘nalishini belgilaydi — chizma chizish shart.",
  "580–584", ["fzi_105", "fzi_031"])

M("Bir-biridan 10 sm masofadagi ikki uzun parallel simdan 20 A va 30 A tok o‘tmoqda. Simlarning har 1 m uzunligiga "
  "ta’sir etuvchi o‘zaro ta’sir kuchini toping. μ₀ = 4π·10⁻⁷ H/m.",
  f"{MU}*20*30*1/(2*pi*0.1)*1000", [f"{MU}*20*30*1/(2*pi*0.1)*1000/2", f"{MU}*20*30*1/(2*pi*0.1)*1000*2", f"{MU}*20*30*1/(2*pi*0.1**2)*1000"], "mN",
  "Bir sim ikkinchisi joyida B = μ₀I₁/(2πd) maydon hosil qiladi, unga Amper kuchi ta’sir qiladi. "
  "F/l = μ₀I₁I₂/(2πd) = 2·10⁻⁷·600/0,1 = 1,2·10⁻³ N = 1,2 mN. "
  "Masofani kvadratga oshirish Kulon qonuni bilan adashtirishdir. "
  "Bir yo‘nalishdagi toklar tortishadi.",
  "580–584", ["fzi_105", "fzi_104"])

M("100 V potensiallar farqida tezlatilgan elektron induksiyasi 1 mT bo‘lgan bir jinsli magnit maydonga induksiya "
  "chiziqlariga perpendikulyar uchib kirdi. Elektron traektoriyasi radiusini toping. e = 1,6·10⁻¹⁹ C, mₑ = 9,1·10⁻³¹ kg.",
  "(2*9.1e-31*1.6e-19*100)**0.5/(1.6e-19*1e-3)*100", ["(9.1e-31*1.6e-19*100)**0.5/(1.6e-19*1e-3)*100", "(2*9.1e-31*1.6e-19*100)**0.5/(1.6e-19*1e-3)*200", "(2*9.1e-31*1.6e-19*100)**0.5/(1.6e-19*1e-3)*100*100"], "sm",
  "Elektron tezligi v = √(2eU/m) ≈ 5,93·10⁶ m/s. "
  "Lorens kuchi markazga intilma kuch vazifasini bajaradi: r = mv/(eB) = √(2meU)/(eB). "
  "r ≈ 3,37·10⁻² m = 3,37 sm. "
  "Diametr bilan radiusni adashtirish 6,74 sm beradi.",
  "591–596", ["fzi_106", "fzi_082"])

M("Proton induksiyasi 0,1 T bo‘lgan magnit maydonda aylana bo‘ylab harakatlanmoqda. Uning aylanish davrini toping. "
  "m_p = 1,67·10⁻²⁷ kg, e = 1,6·10⁻¹⁹ C.",
  "2*pi*1.67e-27/(1.6e-19*0.1)*1e6", ["2*pi*1.67e-27/(1.6e-19*0.1)*1e6*2", "1.67e-27/(1.6e-19*0.1)*1e6", "pi*1.67e-27/(1.6e-19*0.1)*1e6"], "μs",
  "Davr T = 2πr/v = 2πm/(eB) — u tezlikka va radiusga bog‘liq emas. "
  "T = 2π·1,67·10⁻²⁷/(1,6·10⁻²⁰) ≈ 6,56·10⁻⁷ s ≈ 0,656 μs. "
  "2π ni unutish siklik chastotaga teskari kattalikni beradi (0,104 μs). "
  "Siklotron aynan shu xossaga asoslangan.",
  "591–596", ["fzi_106"])

M("Elektron 10⁷ m/s tezlik bilan induksiyasi 0,01 T bo‘lgan magnit maydonga induksiya chiziqlariga 30° burchak ostida "
  "uchib kirdi. Elektron vint chizig‘ining qadamini toping. e/m = 1,76·10¹¹ C/kg.",
  "1e7*cos(radians(30))*2*pi/(1.76e11*0.01)*100", ["1e7*sin(radians(30))*2*pi/(1.76e11*0.01)*100", "1e7*2*pi/(1.76e11*0.01)*100", "1e7*sin(radians(30))/(1.76e11*0.01)*100"], "sm",
  "Tezlik ikki tashkil etuvchiga ajraladi: maydon bo‘ylab v cos 30° (o‘zgarmaydi) va unga perpendikulyar v sin 30° (aylanma harakat). "
  "Aylanish davri T = 2πm/(eB) ≈ 3,57·10⁻⁹ s. "
  "Qadam h = v cos 30°·T ≈ 3,09 sm. "
  "Sinusni olish (1,79 sm) tezlik tashkil etuvchilarini almashtirishdir; 0,28 sm — vint radiusi.",
  "591–596", ["fzi_106"])

M("Bir xil kuchlanishda tezlatilgan ²⁰Ne⁺ va ²²Ne⁺ ionlari mass-spektrometrda magnit maydonda yarim aylana chizib, "
  "fotoplastinkaga tushadi. ²⁰Ne⁺ ionining traektoriya radiusi 10 sm. Ionlar izlari orasidagi masofani toping.",
  "2*10*((22/20)**0.5-1)", ["2*10*(22/20-1)", "10*((22/20)**0.5-1)", "4*10*(22/20-1)"], "sm",
  "Tezlatilgan ion uchun r = √(2mU/e)/B, ya’ni r ∝ √m. "
  "²²Ne⁺ uchun r = 10·√1,1 ≈ 10,49 sm. "
  "Izlar orasidagi masofa diametrlar farqiga teng: 2·0,49 ≈ 0,98 sm. "
  "Radiusni massaga proporsional deb olish (2 sm) — tezlik ham massaga bog‘liqligini unutishdir.",
  "591–596", ["fzi_106", "fzi_082"])

M("Tezlik selektorida o‘zaro perpendikulyar elektr (10⁴ V/m) va magnit (0,02 T) maydonlar bor. Qanday tezlikdagi "
  "zaryadli zarralar selektordan og‘masdan o‘tadi?",
  "1e4/0.02", ["1e4*0.02", "0.02/1e4", "1e4/0.02*2"], "m/s",
  "Zarra og‘maydi, agar elektr kuchi Lorens kuchini muvozanatlasa: qE = qvB. "
  "v = E/B = 10⁴/0,02 = 5·10⁵ m/s. "
  "Natija zarra zaryadi va massasiga bog‘liq emas. "
  "Ko‘paytirish (200 m/s) — birliklar tahlili bilan oson aniqlanadigan xato.",
  "591–596", ["fzi_106", "fzi_079"])

M("Yuzi 200 sm² bo‘lgan yassi kontur induksiyasi 0,5 T bo‘lgan bir jinsli magnit maydonda turibdi, uning normali "
  "induksiya chiziqlariga parallel. Kontur normali induksiya bilan 60° burchak hosil qiladigan holatga burildi. "
  "Magnit oqimi qanchaga o‘zgardi?",
  "0.5*0.02*(1-cos(radians(60)))*1000", ["0.5*0.02*1000", "0.5*0.02*sin(radians(60))*1000", "0.5*0.02*(1-cos(radians(30)))*1000"], "mWb",
  "Magnit oqimi Φ = BS cos α, bu yerda α — normal va induksiya orasidagi burchak. "
  "Boshida Φ₁ = 0,01 Wb, oxirida Φ₂ = 0,01·0,5 = 0,005 Wb. "
  "Oqim 5 mWb ga kamaydi. "
  "Burchakni kontur tekisligidan o‘lchash (1 − cos 30°) noto‘g‘ri natija beradi.",
  "597–603", ["fzi_108"])

M("100 o‘ramli g‘altakning yuzi 50 sm², u induksiya chiziqlariga perpendikulyar joylashgan. Magnit induksiya 0,1 s "
  "davomida 0,2 T dan 0,6 T gacha tekis ortdi. G‘altakda induksiyalangan EYuK ni toping.",
  "100*0.005*(0.6-0.2)/0.1", ["0.005*(0.6-0.2)/0.1", "100*0.005*0.6/0.1", "100*0.005*(0.6+0.2)/0.1"], "V",
  "Faradey qonuni: E = NΔΦ/Δt = NSΔB/Δt. "
  "E = 100·0,005·0,4/0,1 = 2 V. "
  "Oqimning o‘zgarishi emas, oxirgi qiymatini olish (3 V) — tipik xato. "
  "O‘ramlar sonini unutish natijani 100 marta kamaytiradi.",
  "604–609", ["fzi_109", "fzi_108"])

M("Qarshiligi 2 Ω, yuzi 100 sm² bo‘lgan yopiq halqa induksiyasi 0,4 T bo‘lgan maydonda induksiya chiziqlariga "
  "perpendikulyar turibdi. Halqa 180° ga burildi. Halqa orqali qancha zaryad o‘tadi?",
  "2*0.4*0.01/2*1000", ["0.4*0.01/2*1000", "0", "4*0.4*0.01/2*1000"], "mC",
  "O‘tgan zaryad q = ΔΦ/R — u burish tezligiga bog‘liq emas. "
  "180° burilganda oqim BS dan −BS gacha o‘zgaradi: ΔΦ = 2BS = 8·10⁻³ Wb. "
  "q = 8·10⁻³/2 = 4·10⁻³ C = 4 mC. "
  "Oqim faqat BS ga o‘zgaradi deb olish 2 mC beradi; boshlang‘ich va oxirgi oqim modullari tengligi uchun nol deyish ham xato.",
  "604–609", ["fzi_109", "fzi_108"])

M("Uzunligi 0,5 m bo‘lgan o‘tkazgich parallel relslar bo‘ylab 10 m/s tezlik bilan induksiyasi 0,2 T bo‘lgan "
  "perpendikulyar maydonda harakatlanmoqda. Relslar 2 Ω li rezistor bilan tutashtirilgan. O‘tkazgichni tekis harakatlantirish "
  "uchun unga qanday kuch qo‘yish kerak? Boshqa qarshiliklar va ishqalanish yo‘q.",
  "0.2**2*0.5**2*10/2", ["0.2*0.5*10/2", "0.2*0.5*10", "0.2**2*0.5**2*10"], "N",
  "Induksiya EYuK i E = Blv = 1 V, tok I = E/R = 0,5 A. "
  "Tokli o‘tkazgichga harakatga qarshi Amper kuchi ta’sir qiladi: F = BIl = 0,2·0,5·0,5 = 0,05 N. "
  "Tekis harakat uchun tashqi kuch shunga teng; uning quvvati Fv = 0,5 W rezistordagi issiqlikka teng. "
  "0,5 N — tok kuchini kuch bilan adashtirish natijasi.",
  "610–614", ["fzi_109", "fzi_105"])

M("Vertikal o‘tkazuvchi relslar bo‘ylab massasi 10 g, uzunligi 0,2 m bo‘lgan o‘tkazgich ishqalanishsiz sirpanib "
  "tushmoqda. Relslar yuqorida 0,1 Ω li rezistor bilan tutashtirilgan, tizim 0,5 T induksiyali gorizontal maydonda "
  "(relslar tekisligiga perpendikulyar). O‘tkazgichning barqaror tezligini toping. g = 10 m/s².",
  "0.01*10*0.1/(0.5**2*0.2**2)", ["0.01*10*0.1/(0.5*0.2)", "0.01*10*0.1/(0.5**2*0.2**2)*2", "0.01*10/(0.5**2*0.2**2)"], "m/s",
  "Tezlik ortgan sari induksiya toki va tormozlovchi Amper kuchi ortadi. "
  "Barqaror holatda B²l²v/R = mg, bundan v = mgR/(B²l²) = 0,01/0,01 = 1 m/s. "
  "Bu holatda og‘irlik kuchi ishi to‘liq issiqlikka aylanadi. "
  "Kvadratlarni unutish (0,1 m/s) Amper kuchining tezlikka bog‘liqligini noto‘g‘ri yozishdir.",
  "610–614", ["fzi_109", "fzi_105", "fzi_016"])

M("Qanotlari uchlari orasidagi masofa 40 m bo‘lgan samolyot gorizontal yo‘nalishda 900 km/soat tezlik bilan uchmoqda. "
  "Yer magnit maydoni induksiyasining vertikal tashkil etuvchisi 5·10⁻⁵ T. Qanot uchlari orasidagi potensiallar farqini toping.",
  "5e-5*40*900/3.6", ["5e-5*40*900", "5e-5*40*900/3.6/2", "0"], "V",
  "Qanot — harakatlanuvchi o‘tkazgich, unda E = Blv induksiyalanadi; bu yerda faqat vertikal tashkil etuvchi ishtirok etadi. "
  "v = 250 m/s, E = 5·10⁻⁵·40·250 = 0,5 V. "
  "Tezlikni km/soat da qoldirish 1,8 V beradi. "
  "Bu potensiallar farqini samolyot ichidagi asbob bilan o‘lchab bo‘lmaydi — simlarda ham xuddi shunday EYuK hosil bo‘ladi.",
  "610–614", ["fzi_109"])

M("Uzunligi 1 m bo‘lgan metall sterjen bir uchi atrofida induksiya chiziqlariga perpendikulyar tekislikda sekundiga 10 "
  "marta aylanmoqda. Maydon induksiyasi 0,1 T. Sterjen uchlari orasidagi EYuK ni toping.",
  "0.1*2*pi*10*1**2/2", ["0.1*2*pi*10*1**2", "0.1*10*1**2/2", "0.1*10*1**2"], "V",
  "Sterjen nuqtalari tezligi o‘qdan masofaga chiziqli bog‘liq: v = ωr. "
  "O‘rtacha tezlik ωL/2, demak E = BωL²/2. "
  "ω = 2π·10 ≈ 62,8 rad/s, E = 0,1·62,8·0,5 ≈ 3,14 V. "
  "Uchining tezligini olish (6,28 V) barcha nuqtalar bir xil tezlikda deb hisoblashdir.",
  "610–614", ["fzi_109"])

M("Induktivligi 0,2 H bo‘lgan g‘altakdagi tok 0,01 s davomida 5 A dan nolgacha tekis kamaydi. O‘zinduksiya EYuK ini toping.",
  "0.2*5/0.01", ["0.2*5", "0.2*5/0.01/10", "0.2*5/0.01*5"], "V",
  "O‘zinduksiya EYuK i E = LΔI/Δt. "
  "E = 0,2·5/0,01 = 100 V. "
  "Tok tez uzilganda kichik g‘altakda ham yuzlab volt hosil bo‘ladi — shuning uchun kalit uchqunlaydi. "
  "Vaqtga bo‘lishni unutish 1 V beradi.",
  "615–621", ["fzi_110"])

M("Induktivligi 0,5 H bo‘lgan g‘altakdagi tok 2 A dan 6 A gacha oshdi. G‘altak magnit maydoni energiyasi qanchaga ortdi?",
  "0.5*(6**2-2**2)/2", ["0.5*(6-2)**2/2", "0.5*(6**2-2**2)", "0.5*6**2/2"], "J",
  "Magnit maydon energiyasi W = LI²/2. "
  "ΔW = 0,5·(36 − 4)/2 = 8 J. "
  "Tok o‘zgarishini kvadratga oshirish (4 J) — kvadratlar ayirmasini buzish. "
  "9 J — oxirgi energiyaning o‘zi.",
  "615–621", ["fzi_111"])

M("Uzunligi 25 sm, ko‘ndalang kesim yuzi 10 sm² bo‘lgan o‘zaksiz solenoidda 500 ta o‘ram bor. Uning induktivligini "
  "toping. μ₀ = 4π·10⁻⁷ H/m.",
  f"{MU}*500**2*1e-3/0.25*1000", [f"{MU}*500*1e-3/0.25*1000", f"{MU}*500**2*1e-3/0.25*1000*4", f"{MU}*500**2*1e-3/0.25*1000/4"], "mH",
  "Solenoid induktivligi L = μ₀N²S/l. "
  "L = 4π·10⁻⁷·250 000·10⁻³/0,25 ≈ 1,26·10⁻³ H = 1,26 mH. "
  "O‘ramlar sonini kvadratga oshirmaslik natijani 500 marta kamaytiradi. "
  "Induktivlik N² ga proporsional, chunki har bir o‘ram oqimni ham hosil qiladi, ham sezadi.",
  "615–621", ["fzi_110"])

M("50 o‘ramli g‘altakning har bir o‘rami orqali o‘tayotgan magnit oqimining vaqtga bog‘liqlik grafigi berilgan. "
  "G‘altakda induksiyalangan EYuK ning eng katta modulini toping.",
  "50*4e-3/1", ["50*4e-3/2", "0", "4e-3/1"], "V",
  "EYuK oqim grafigining qiyaligiga proporsional: E = N|ΔΦ/Δt|. "
  "0–2 s da qiyalik 2 mWb/s, 2–4 s da nol, 4–5 s da 4 mWb/s — eng katta. "
  "E_max = 50·4·10⁻³ = 0,2 V. "
  "Oqim eng katta bo‘lgan paytda EYuK ham eng katta degan fikr xato: 2–4 s da oqim katta, lekin EYuK nol.",
  "604–609", ["fzi_109", "fzi_108"],
  rasm={"tur": "grafik", "x": "t, s", "y": "Φ, mWb", "x_min": 0, "x_max": 6, "y_min": 0, "y_max": 5,
        "qadam_x": 1, "qadam_y": 1, "chiziqlar": [{"nuqtalar": [[0, 0], [2, 4], [4, 4], [5, 0], [6, 0]], "nom": "Φ"}]})

M("Induktivligi 0,5 H bo‘lgan g‘altakdagi tok kuchining vaqtga bog‘liqlik grafigi berilgan. O‘zinduksiya EYuK ining "
  "eng katta modulini toping.",
  "0.5*4/1", ["0.5*4/2", "0.5*4/6", "4/1/0.5"], "V",
  "O‘zinduksiya EYuK i E = L|ΔI/Δt|. "
  "Tok eng tez 6–7 s oralig‘ida o‘zgaradi: 4 A ga 1 s da. "
  "E_max = 0,5·4/1 = 2 V. "
  "0–2 s dagi qiyalikni olish 1 V beradi; tok o‘zgarmas bo‘lgan 2–6 s da EYuK nolga teng.",
  "615–621", ["fzi_110"],
  rasm={"tur": "grafik", "x": "t, s", "y": "I, A", "x_min": 0, "x_max": 8, "y_min": 0, "y_max": 5,
        "qadam_x": 1, "qadam_y": 1, "chiziqlar": [{"nuqtalar": [[0, 0], [2, 4], [6, 4], [7, 0], [8, 0]], "nom": "I"}]})

M("Solenoid ichiga temir o‘zak kiritilganda undagi magnit induksiya 2 mT dan 1,2 T gacha ortdi (tok o‘zgarmagan). "
  "Shu holatda temirning magnit singdiruvchanligini toping.",
  "1.2/2e-3", ["2e-3/1.2", "1.2/2", "1.2/2e-3*4"], "",
  "Magnit singdiruvchanlik μ = B/B₀ — moddadagi induksiya vakuumdagidan necha marta katta ekanini ko‘rsatadi. "
  "μ = 1,2/0,002 = 600. "
  "Millitesla va teslani aralashtirish (0,6) qo‘pol xato. "
  "Ferromagnetiklarda μ juda katta va maydonga bog‘liq bo‘ladi.",
  "597–603", ["fzi_107"], yoz=lambda x: "μ = " + f(x, 3))

M("Siklotron magnit maydon induksiyasi 1 T, duantlar radiusi 0,5 m. Protonlar siklotronda qanday eng katta kinetik "
  "energiyaga erishadi? e = 1,6·10⁻¹⁹ C, m_p = 1,67·10⁻²⁷ kg, 1 MeV = 1,6·10⁻¹³ J.",
  "(1.6e-19*1*0.5)**2/(2*1.67e-27)/1.6e-13", ["(1.6e-19*1*0.5)**2/(1.67e-27)/1.6e-13", "(1.6e-19*1*0.5)**2/(4*1.67e-27)/1.6e-13", "(1.6e-19*1*1)**2/(2*1.67e-27)/1.6e-13"], "MeV",
  "Duant chetida r = mv/(eB), bundan v = eBR/m. "
  "E = mv²/2 = (eBR)²/(2m) ≈ 1,92·10⁻¹² J ≈ 12 MeV. "
  "Radius o‘rniga diametrni qo‘yish (48 MeV) 4 marta xato beradi. "
  "Energiya tezlatuvchi kuchlanishga bog‘liq emas — u faqat aylanishlar sonini belgilaydi.",
  "591–596", ["fzi_106"])

M("100 o‘ramli, yuzi 20 sm² bo‘lgan ramkadan 0,5 A tok o‘tmoqda. Ramka induksiyasi 0,2 T bo‘lgan maydonda turibdi, "
  "ramka tekisligi induksiya chiziqlariga parallel. Ramkaga ta’sir etuvchi aylantiruvchi momentni toping.",
  "100*0.2*0.5*20e-4", ["0", "100*0.2*0.5*20e-4/2", "100*0.2*0.5*20e-4*2"], "N·m",
  "Ramkaga ta’sir etuvchi moment M = NBIS sin α, α — normal va induksiya orasidagi burchak. "
  "Tekislik induksiyaga parallel bo‘lsa, normal perpendikulyar: α = 90°. "
  "M = 100·0,2·0,5·0,002 = 0,02 N·m — eng katta qiymat. "
  "Nol javobi ramka tekisligi induksiyaga perpendikulyar bo‘lgan holatga tegishli.",
  "580–584", ["fzi_105"])

M("Induksiyasi 1 T bo‘lgan magnit maydon energiyasining hajmiy zichligini toping. μ₀ = 4π·10⁻⁷ H/m.",
  f"1**2/(2*{MU})", [f"1**2/{MU}", f"1**2/(4*{MU})", "1/2"], "J/m³",
  "Magnit maydon energiya zichligi w = B²/(2μ₀). "
  "w = 1/(2·4π·10⁻⁷) ≈ 3,98·10⁵ J/m³. "
  "1/2 ni unutish ikki baravar katta qiymat beradi. "
  "Kuchli magnit maydon ulkan energiya saqlaydi — 1 T da bir litr hajmda taxminan 400 J.",
  "615–621", ["fzi_111"])

M("Tomoni 10 sm, qarshiligi 0,01 Ω bo‘lgan kvadrat ramka induksiyasi 1 T bo‘lgan bir jinsli maydondan 1 m/s tezlik bilan "
  "tekis tortib chiqarilmoqda; ramka tekisligi induksiyaga perpendikulyar. Ramka maydondan to‘liq chiqquncha qancha issiqlik ajraladi?",
  "(1*0.1*1)**2/0.01*0.1/1", ["(1*0.1*1)**2/0.01", "(1*0.1*1)**2/0.01*0.1/1/10", "(1*0.1*1)**2/0.01*0.1/1*2"], "J",
  "Ramkaning maydon chegarasini kesayotgan tomoni E = Blv = 0,1 V EYuK hosil qiladi. "
  "Quvvat P = E²/R = 1 W, chiqish vaqti t = a/v = 0,1 s. "
  "Q = Pt = 0,1 J. "
  "1 J — bir sekunddagi issiqlik, lekin ramka 0,1 s da chiqadi.",
  "610–614", ["fzi_109", "fzi_094"])

yoz(12)
