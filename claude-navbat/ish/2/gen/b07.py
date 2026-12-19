# -*- coding: utf-8 -*-
"""7-bo‘lim. MOLEKULYAR KINETIK NAZARIYA — 30 ta MS+ masala."""
from umumiy import M, yoz, f

PCT = lambda x: f(x, 3) + " %"

M("1 sm³ suvda nechta molekula bor? Suvning molyar massasi 18 g/mol, N_A = 6,02·10²³ mol⁻¹.",
  "1/18*6.02e23", ["6.02e23", "1e5/(1.38e-23*273)/1e6", "1/18*6.02e23/1000"], "ta",
  "1 sm³ suv massasi 1 g, bu 1/18 mol. "
  "N = νN_A = 6,02·10²³/18 ≈ 3,3·10²² ta. "
  "2,7·10¹⁹ — normal sharoitdagi gazning 1 sm³ idagi molekulalar soni (Loshmidt soni); suyuqlikda molekulalar ming marta zich joylashgan. "
  "6,02·10²³ — bir moldagi son, 1 sm³ dagi emas.",
  "286–292", ["fzi_057"])

M("Suv molekulalari orasidagi o‘rtacha masofani baholang. Suv zichligi 1000 kg/m³, molyar massasi 18 g/mol, "
  "N_A = 6,02·10²³ mol⁻¹.",
  "(18e-3/(1000*6.02e23))**(1/3)", ["18e-3/(1000*6.02e23)", "(18e-3/(1000*6.02e23))**(1/3)*10", "(18e-3/(1000*6.02e23))**(1/2)"], "m",
  "Bitta molekulaga to‘g‘ri keladigan hajm V₀ = M/(ρN_A) ≈ 3·10⁻²⁹ m³. "
  "Molekulani shu hajmdagi kub markazida deb hisoblasak, masofa d = ∛V₀ ≈ 3,1·10⁻¹⁰ m. "
  "3·10⁻²⁹ — masofa emas, hajm; birligi m³. "
  "Kvadrat ildiz olish o‘lchamlar bo‘yicha noto‘g‘ri.",
  "286–292", ["fzi_057"])

M("Gaz bosimi 10⁵ Pa, zichligi 1,2 kg/m³. Gaz molekulalarining o‘rtacha kvadratik tezligini toping.",
  "(3*1e5/1.2)**0.5", ["(1e5/1.2)**0.5", "(2*1e5/1.2)**0.5", "(6*1e5/1.2)**0.5"], "m/s",
  "MKN ning asosiy tenglamasi: p = ρv²/3, chunki n·m₀ = ρ. "
  "v = √(3p/ρ) = √250 000 = 500 m/s. "
  "3 ko‘paytuvchisini unutish 289 m/s beradi. "
  "Gaz turini bilmasdan ham bosim va zichlikdan tezlikni topish mumkin.",
  "299–303", ["fzi_058", "fzi_060"])

M("Gaz temperaturasi 27 °C. Molekulalarning o‘rtacha kvadratik tezligi 2 marta ortishi uchun gazni qanday temperaturagacha "
  "qizdirish kerak?",
  "300*4-273", ["27*2", "300*2-273", "27*4"], "°C",
  "v ∝ √T, demak tezlik 2 marta ortishi uchun absolyut temperatura 4 marta ortishi kerak: 300 K → 1200 K. "
  "Selsiyda bu 1200 − 273 = 927 °C. "
  "Selsiy shkalasidagi sonni ikkilantirish (54 °C) eng qo‘pol xato. "
  "327 °C — temperaturani faqat 2 marta oshirish, bunda tezlik √2 marta ortadi.",
  "304–309", ["fzi_060", "fzi_059"], yoz=lambda x: f(x, 3) + " °C")

M("Hajmi 10 l bo‘lgan idishda 300 K temperaturada 4 g geliy va 16 g kislorod bor. Aralashma bosimini toping. "
  "R = 8,31 J/(mol·K).",
  "(4/4+16/32)*8.31*300/0.01/1000", ["(4/4)*8.31*300/0.01/1000", "(16/32)*8.31*300/0.01/1000", "(4/4+16/32)*8.31*27/0.01/1000"], "kPa",
  "Dalton qonuni: aralashma bosimi parsial bosimlar yig‘indisi, ya’ni umumiy modda miqdori bilan aniqlanadi. "
  "ν = 4/4 + 16/32 = 1,5 mol. "
  "p = νRT/V = 1,5·8,31·300/0,01 ≈ 374 kPa. "
  "Kislorod molyar massasini 16 g/mol deb olish yoki faqat bitta gazni hisoblash noto‘g‘ri natija beradi.",
  "340–345", ["fzi_061"])

M("Ballondagi gaz bosimi 27 °C da 10 MPa edi. Gazning bir qismi ishlatilib, ballon 7 °C gacha sovigach, bosim 4 MPa "
  "bo‘ldi. Gazning necha foizi ishlatilgan?",
  "(1-(4/280)/(10/300))*100", ["(1-4/10)*100", "4/10*100", "(4/280)/(10/300)*100"], "%",
  "Hajm o‘zgarmas: m ∝ p/T. "
  "m₂/m₁ = (4/280)/(10/300) ≈ 0,43, ya’ni gazning 43 % i qolgan. "
  "Ishlatilgan ulush ≈ 57 %. "
  "Temperatura o‘zgarishini hisobga olmaslik 60 % beradi.",
  "310–314", ["fzi_063", "fzi_061"], yoz=PCT)

M("Gaz o‘zgarmas bosimda 3 K ga qizdirilganda uning hajmi 1 % ga ortdi. Gazning boshlang‘ich temperaturasini toping.",
  "3/0.01-273", ["3/0.01", "3/0.01/10", "3/0.01-273+243"], "°C",
  "Izobarik jarayonda V/T = const, demak ΔV/V = ΔT/T. "
  "0,01 = 3/T, bundan T = 300 K, ya’ni 27 °C. "
  "300 °C javobi kelvinni selsiy deb yozish xatosi. "
  "Nisbiy o‘zgarishlar faqat absolyut temperatura bilan to‘g‘ri hisoblanadi.",
  "325–329", ["fzi_064"], yoz=lambda x: f(x, 3) + " °C")

M("Hajmi 2 l bo‘lgan idishdan havo porshenli nasos bilan so‘rib olinmoqda; nasos har yurishda 0,2 l havo oladi. "
  "Boshlang‘ich bosim 100 kPa. 10 yurishdan keyin idishdagi bosim qancha bo‘ladi? Temperatura o‘zgarmas.",
  "100*(2/2.2)**10", ["100*(2/2.2)", "100-100*(2/2.2)**10", "0"], "kPa",
  "Har yurishda gaz 2 l dan 2,2 l gacha izotermik kengayadi, so‘ng 0,2 l chiqarib yuboriladi: bosim 2/2,2 marta kamayadi. "
  "10 yurishdan keyin p = 100·(1/1,1)¹⁰ ≈ 38,6 kPa. "
  "«Har yurishda 10 % olinadi, 10 yurishda hammasi» degan fikr (0) — chiziqli hisob xatosi. "
  "Shu sababli nasos bilan to‘liq vakuum hosil qilib bo‘lmaydi.",
  "321–324", ["fzi_064"])

M("Ideal gaz p–V diagrammada ko‘rsatilgan to‘g‘ri to‘rtburchak sikl bo‘yicha ishlaydi; 1-holatda temperatura 200 K. "
  "Sikldagi eng yuqori temperaturani toping.",
  "200*(3*2)/(1*1)", ["200*3", "200*2", "200*(3+2)/(1+1)*2"], "K",
  "pV = νRT, demak T ∝ pV. "
  "1-holatda pV = 1·1 (shartli birlikda), eng katta pV esa (3 l; 2·10⁵ Pa) nuqtada: 3·2 = 6. "
  "T_max = 200·6 = 1200 K. "
  "Faqat hajm yoki faqat bosim o‘zgarishini hisobga olish 600 K yoki 400 K beradi.",
  "335–339", ["fzi_065", "fzi_061"],
  rasm={"tur": "grafik", "x": "V, l", "y": "p, 10⁵ Pa", "x_min": 0, "x_max": 4, "y_min": 0, "y_max": 3,
        "qadam_x": 1, "qadam_y": 0.5, "chiziqlar": [{"nuqtalar": [[1, 1], [3, 1], [3, 2], [1, 2], [1, 1]], "nom": "1"}]})

M("Bir xil massali ideal gaz ikki izobarik jarayonining V–T grafiklari berilgan. 1-jarayonda bosim 100 kPa. "
  "2-jarayondagi bosimni toping.",
  "100*2", ["100/2", "100", "100*4"], "kPa",
  "Izobara V = (νR/p)·T — koordinata boshidan o‘tuvchi to‘g‘ri chiziq, qiyaligi bosimga teskari proporsional. "
  "Grafikdan 1-chiziq qiyaligi 2 l/100 K, 2-chiziqniki 1 l/100 K. "
  "Qiyalik 2 marta kichik — bosim 2 marta katta: 200 kPa. "
  "Tikroq chiziqni katta bosim deb o‘ylash (50 kPa) — p–T grafigi bilan adashtirish.",
  "335–339", ["fzi_065", "fzi_064"],
  rasm={"tur": "grafik", "x": "T, K", "y": "V, l", "x_min": 0, "x_max": 500, "y_min": 0, "y_max": 10,
        "qadam_x": 100, "qadam_y": 2, "chiziqlar": [{"nuqtalar": [[0, 0], [500, 10]], "nom": "1"},
                                                    {"nuqtalar": [[0, 0], [500, 5]], "nom": "2"}]})

M("Silindrda nisbiy namligi 40 % bo‘lgan havo bor. Temperatura o‘zgarmagan holda havo hajmi 3 marta kamaytirildi. "
  "Silindrdagi havoning nisbiy namligi qancha bo‘ladi?",
  "100", ["40*3", "40", "40/3"], "%",
  "Siqilganda bug‘ zichligi 3 marta ortib, to‘yingan bug‘ zichligining 120 % iga teng bo‘lishi kerak edi. "
  "Ammo bug‘ zichligi to‘yingan bug‘nikidan oshmaydi: ortiqcha bug‘ kondensatlanadi (shudring hosil bo‘ladi). "
  "Shuning uchun namlik 100 % da to‘xtaydi. "
  "120 % javobi to‘yingan bug‘ Boyl–Mariott qonuniga bo‘ysunmasligini unutishdir.",
  "407–411", ["fzi_066", "fzi_067"], yoz=PCT)

M("Hajmi 50 m³ bo‘lgan xonada 20 °C da havoning nisbiy namligi 60 %. Xona 10 °C gacha sovitildi. Qancha suv "
  "kondensatlanadi? To‘yingan bug‘ zichligi 20 °C da 17,3 g/m³, 10 °C da 9,4 g/m³.",
  "50*(0.6*17.3-9.4)", ["50*0.6*17.3", "50*9.4", "50*(17.3-9.4)"], "g",
  "20 °C da bug‘ zichligi 0,6·17,3 = 10,38 g/m³, bu 10 °C dagi to‘yingan bug‘ zichligidan katta. "
  "Ortiqcha bug‘ 10,38 − 9,4 = 0,98 g/m³ kondensatlanadi. "
  "Butun xonada 50·0,98 ≈ 49 g. "
  "To‘yingan zichliklar ayirmasini olish (395 g) havo boshda to‘yingan bo‘lmaganini unutishdir.",
  "412–417", ["fzi_067", "fzi_066"])

M("25 °C da havoning shudring nuqtasi 15 °C. To‘yingan bug‘ zichligi 25 °C da 23 g/m³, 15 °C da 12,8 g/m³. Havoning "
  "nisbiy namligini toping.",
  "12.8/23*100", ["15/25*100", "(23-12.8)/23*100", "23/12.8*100"], "%",
  "Shudring nuqtasida bug‘ to‘yinadi, demak havodagi bug‘ zichligi 12,8 g/m³. "
  "φ = ρ/ρ_t(25 °C) = 12,8/23 ≈ 55,7 %. "
  "Temperaturalar nisbati (60 %) namlikka aloqasi yo‘q. "
  "Bug‘ zichligi sovitishda o‘zgarmaydi, faqat to‘yingan bug‘ zichligi kamayadi.",
  "412–417", ["fzi_067"], yoz=PCT)

M("Radiusi 0,5 mm bo‘lgan kapillyarda suv 29,2 mm ga ko‘tariladi (σ = 73 mN/m). Radiusi 0,2 mm bo‘lgan kapillyarda "
  "kerosin qancha ko‘tariladi? Kerosin uchun σ = 24 mN/m, zichligi 800 kg/m³, ho‘llash to‘liq, g = 10 m/s².",
  "2*0.024/(800*10*0.0002)*1000", ["29.2*0.5/0.2", "29.2*0.2/0.5", "2*0.024/(800*10*0.0004)*1000"], "mm",
  "Kapillyarda ko‘tarilish balandligi h = 2σ/(ρgr). "
  "Kerosin uchun h = 2·0,024/(800·10·0,0002) = 0,03 m = 30 mm. "
  "Faqat radiuslar nisbatini olish (73 mm) suyuqlik almashganini unutishdir. "
  "Diametrni radius o‘rniga qo‘yish natijani ikki baravar kamaytiradi.",
  "434–438", ["fzi_068"])

M("Sovun pardasi tortilgan ramkaning harakatlanuvchi tomoni uzunligi 5 sm. Sovunli eritmaning sirt taranglik "
  "koeffitsiyenti 40 mN/m. Pardani muvozanatda ushlab turish uchun bu tomonga qanday kuch qo‘yish kerak?",
  "2*0.04*0.05*1000", ["0.04*0.05*1000", "4*0.04*0.05*1000", "0.04*0.05*100"], "mN",
  "Sovun pardasining ikki sirti bor, har biri chegara bo‘ylab σL kuch bilan tortadi. "
  "F = 2σL = 2·0,04·0,05 = 0,004 N = 4 mN. "
  "Bitta sirtni hisoblash (2 mN) eng ko‘p uchraydigan xato. "
  "Kuch parda yuzasiga bog‘liq emas, faqat chegara uzunligiga bog‘liq.",
  "429–433", ["fzi_068"])

M("Ichki diametri 1 mm bo‘lgan pipetkadan suv tomchilab tushmoqda. Suvning sirt taranglik koeffitsiyenti 73 mN/m. "
  "Tomchi uzilish paytida uning massasi qancha? g = 10 m/s².",
  "0.073*pi*1e-3/10*1e6", ["0.073*pi*0.5e-3/10*1e6", "2*0.073*pi*1e-3/10*1e6", "0.073*1e-3/10*1e6"], "mg",
  "Tomchi bo‘yni aylanasi bo‘ylab sirt taranglik kuchi σπd ta’sir qiladi; uzilish paytida u og‘irlikka teng. "
  "m = σπd/g = 0,073·π·10⁻³/10 ≈ 2,3·10⁻⁵ kg ≈ 22,9 mg. "
  "Radiusni diametr o‘rniga qo‘yish 11,5 mg beradi. "
  "Tomchi bitta sirtga ega, shuning uchun 2 ko‘paytuvchisi kerak emas.",
  "429–433", ["fzi_068"])

M("Uzunligi 12,5 m bo‘lgan po‘lat relslar −20 °C da yotqizilmoqda. Yozda harorat 40 °C gacha ko‘tariladi. Relslar "
  "orasida kamida qanday tirqish qoldirish kerak? Po‘latning chiziqli kengayish koeffitsiyenti 1,2·10⁻⁵ K⁻¹.",
  "12.5*1.2e-5*60*1000", ["12.5*1.2e-5*40*1000", "12.5*1.2e-5*20*1000", "12.5*1.2e-5*60*1000/2"], "mm",
  "Δl = αl₀ΔT, temperatura farqi 40 − (−20) = 60 K. "
  "Δl = 12,5·1,2·10⁻⁵·60 = 9·10⁻³ m = 9 mm. "
  "Faqat 40 °C ni olish (6 mm) yotqizish paytidagi manfiy temperaturani unutishdir. "
  "Tirqish bo‘lmasa, rels egilib qoladi.",
  "423–428", ["fzi_070"])

M("Po‘lat plastinkada diametri 10 sm bo‘lgan teshik bor. Plastinka 20 °C dan 520 °C gacha qizdirildi. Teshik diametri "
  "qanchaga o‘zgaradi? α = 1,2·10⁻⁵ K⁻¹.",
  "100*1.2e-5*500", ["-100*1.2e-5*500", "100*2*1.2e-5*500", "100*3*1.2e-5*500"], "mm",
  "Qizdirilganda plastinka barcha o‘lchamlari bir xil nisbatda o‘sadi — xuddi fotosuratni kattalashtirgandek. "
  "Teshik ham shu metalldan yasalgan disk kabi kengayadi: Δd = αdΔT = 100·1,2·10⁻⁵·500 = 0,6 mm. "
  "«Metall teshikka qarab kengayib, uni toraytiradi» degan fikr (−0,6 mm) noto‘g‘ri. "
  "Yuza bo‘yicha 2α koeffitsiyenti diametrga emas, yuzaga tegishli.",
  "423–428", ["fzi_070"], yoz=lambda x: f"Δd = {f(x, 3)} mm")

M("Sig‘imi 1 l bo‘lgan shisha kolba 0 °C da simob bilan to‘ldirilgan. Kolba 100 °C gacha qizdirildi. Qancha simob "
  "to‘kiladi? Simobning hajmiy kengayish koeffitsiyenti 1,8·10⁻⁴ K⁻¹, shishaniki 2,7·10⁻⁵ K⁻¹.",
  "1000*(1.8e-4-2.7e-5)*100", ["1000*1.8e-4*100", "1000*(1.8e-4+2.7e-5)*100", "1000*2.7e-5*100"], "sm³",
  "Simob ham, kolba ham kengayadi; to‘kiladigan hajm ular kengayishlarining farqiga teng. "
  "ΔV = V₀(β_s − β_sh)ΔT = 1000·1,53·10⁻⁴·100 ≈ 15,3 sm³. "
  "Kolba kengayishini unutish 18 sm³ beradi. "
  "Shu farq bo‘yicha simobli termometr ishlaydi.",
  "423–428", ["fzi_070"])

M("Uzunligi 2 m, diametri 1 mm bo‘lgan po‘lat simga 10 kg yuk osildi. Po‘latning Yung moduli 2·10¹¹ Pa, g = 10 m/s². "
  "Simning absolyut uzayishini toping.",
  "100*2/(2e11*pi*(0.5e-3)**2)*1000", ["100*2/(2e11*pi*(1e-3)**2)*1000", "100*2/(2e11*(1e-3)**2)*1000", "100*2/(2e11*pi*(0.5e-3)**2)*1000*2"], "mm",
  "Guk qonuni: Δl = Fl₀/(ES), bu yerda S = πd²/4 ≈ 7,85·10⁻⁷ m². "
  "Δl = 100·2/(2·10¹¹·7,85·10⁻⁷) ≈ 1,27·10⁻³ m = 1,27 mm. "
  "Diametrni radius o‘rniga qo‘yish yuzani 4 marta oshirib, 0,32 mm beradi. "
  "Mexanik kuchlanish σ = F/S ≈ 127 MPa — po‘lat uchun ruxsat etilgan chegarada.",
  "444–451", ["fzi_069"])

M("Ikki uchi qo‘zg‘almas devorlarga mahkamlangan po‘lat sterjen 50 K ga qizdirildi. Sterjenda qanday mexanik kuchlanish "
  "hosil bo‘ladi? E = 2·10¹¹ Pa, α = 1,2·10⁻⁵ K⁻¹.",
  "2e11*1.2e-5*50/1e6", ["2e11*1.2e-5*50/1e6/2", "2e11*1.2e-5*50/1e6*2", "2e11*1.2e-5/1e6"], "MPa",
  "Erkin sterjen εl = αΔT nisbiy uzayishga erishgan bo‘lardi. "
  "Devorlar uni shu miqdorda siqib turadi: σ = Eε = EαΔT. "
  "σ = 2·10¹¹·1,2·10⁻⁵·50 = 1,2·10⁸ Pa = 120 MPa. "
  "Natija sterjen uzunligi va kesimiga bog‘liq emas.",
  "444–451", ["fzi_069", "fzi_070"])

M("Vertikal silindrda gaz massasi 10 kg, yuzi 50 sm² bo‘lgan porshen ostida turibdi; ustun balandligi 20 sm. Silindr "
  "ochiq tomoni pastga qaratib to‘ntarildi (porshen tushib ketmaydi). Gaz ustunining balandligi qancha bo‘ladi? "
  "Atmosfera bosimi 10⁵ Pa, temperatura o‘zgarmas, g = 10 m/s².",
  "20*(1e5+100/50e-4)/(1e5-100/50e-4)", ["20*(1e5-100/50e-4)/(1e5+100/50e-4)", "20", "20*(1e5+100/50e-4)/1e5"], "sm",
  "Boshida gaz bosimi p₀ + mg/S = 1,2·10⁵ Pa, to‘ntarilgach porshen og‘irligi gazni cho‘zadi: p₀ − mg/S = 0,8·10⁵ Pa. "
  "Izotermik jarayon: p₁h₁ = p₂h₂, bundan h₂ = 20·1,2/0,8 = 30 sm. "
  "Porshen og‘irligini faqat bir holatda hisobga olish 24 sm beradi. "
  "Nisbatni teskari olish (13,3 sm) bosim kamayganda hajm ortishini unutishdir.",
  "321–324", ["fzi_064", "fzi_042"])

M("Hajmi 60 m³ bo‘lgan xonada havo temperaturasi 17 °C dan 27 °C gacha ko‘tarildi, bosim 10⁵ Pa ga teng bo‘lib qoldi. "
  "Xonadan qancha havo chiqib ketdi? Havoning molyar massasi 29 g/mol, R = 8,31 J/(mol·K).",
  "1e5*60*0.029/8.31*(1/290-1/300)", ["1e5*60*0.029/8.31*(1/290-1/300)*10", "1e5*60*0.029/8.31/290*10/17", "1e5*60*0.029/8.31/290"], "kg",
  "Bosim va hajm o‘zgarmas bo‘lsa, havo massasi absolyut temperaturaga teskari proporsional: m = pVM/(RT). "
  "17 °C da m₁ ≈ 72,2 kg, 27 °C da m₂ ≈ 69,8 kg. "
  "Chiqib ketgan havo ≈ 2,4 kg. "
  "Selsiy shkalasidagi nisbatdan foydalanish (10/17 ulush) noto‘g‘ri natija beradi.",
  "310–314", ["fzi_063", "fzi_061"])

M("Qanday temperaturada gaz molekulalari ilgarilanma harakatining o‘rtacha kinetik energiyasi 1 eV ga teng bo‘ladi? "
  "k = 1,38·10⁻²³ J/K, 1 eV = 1,6·10⁻¹⁹ J.",
  "2*1.6e-19/(3*1.38e-23)", ["1.6e-19/1.38e-23", "1.6e-19/(3*1.38e-23)", "3*1.6e-19/(2*1.38e-23)"], "K",
  "Molekula o‘rtacha kinetik energiyasi E = (3/2)kT. "
  "T = 2E/(3k) = 2·1,6·10⁻¹⁹/(3·1,38·10⁻²³) ≈ 7730 K. "
  "E = kT deb olish 11 600 K beradi. "
  "Shunday yuqori temperaturada gaz ionlasha boshlaydi — plazmaga o‘tadi.",
  "304–309", ["fzi_059"])

M("Kislorod molekulalarining o‘rtacha kvadratik tezligi −73 °C dagi vodorod molekulalarinikiga teng bo‘lishi uchun "
  "kislorod qanday temperaturada bo‘lishi kerak? M(H₂) = 2 g/mol, M(O₂) = 32 g/mol.",
  "200*16", ["200*4", "200/16", "200*16-273"], "K",
  "v = √(3RT/M), tezliklar teng bo‘lsa T/M bir xil. "
  "T(O₂) = 200·32/2 = 3200 K. "
  "Massalar nisbatining ildizini olish (800 K) — tezlik ildizini temperaturaga ko‘chirish xatosi. "
  "Selsiy temperaturasini qo‘yish manfiy, ma’nosiz natija beradi.",
  "304–309", ["fzi_060"])

M("Avtomobil shinasidagi manometr 7 °C da 2 atm ortiqcha bosimni ko‘rsatdi. Yurish davomida shina 47 °C gacha qizidi. "
  "Manometr endi qanday ortiqcha bosimni ko‘rsatadi? Atmosfera bosimi 1 atm, shina hajmi o‘zgarmaydi.",
  "3*320/280-1", ["2*320/280", "2*47/7", "3*320/280"], "atm",
  "Gaz qonunlari absolyut bosim uchun yoziladi: p₁ = 2 + 1 = 3 atm. "
  "Izoxorik jarayon: p₂ = 3·320/280 ≈ 3,43 atm (absolyut). "
  "Manometr ko‘rsatishi 3,43 − 1 ≈ 2,43 atm. "
  "Ortiqcha bosimni to‘g‘ridan to‘g‘ri qonunga qo‘yish (2,29 atm) — eng ko‘p uchraydigan xato.",
  "330–334", ["fzi_064", "fzi_062"])

M("Bir xil massali ideal gazning ikki izotermasi p–V diagrammada berilgan; pastki izoterma temperaturasi 300 K. Yuqori "
  "izoterma temperaturasini toping.",
  "300*(3*4)/(2*3)", ["300*4/3", "300*3/2", "300"], "K",
  "Izotermada pV = const = νRT. "
  "Grafikdan pastki izoterma uchun pV = 2 l·3·10⁵ Pa = 600 J, yuqorisi uchun 3 l·4·10⁵ Pa = 1200 J. "
  "Temperaturalar pV ga proporsional: T = 300·2 = 600 K. "
  "Faqat bosimlar yoki faqat hajmlar nisbatini olish 400 K yoki 450 K degan xato javob beradi.",
  "335–339", ["fzi_065", "fzi_064"],
  rasm={"tur": "grafik", "x": "V, l", "y": "p, 10⁵ Pa", "x_min": 0, "x_max": 8, "y_min": 0, "y_max": 8,
        "qadam_x": 1, "qadam_y": 1,
        "chiziqlar": [{"nuqtalar": [[v / 4, round(6 / (v / 4), 3)] for v in range(4, 33)], "nom": "300 K"},
                      {"nuqtalar": [[v / 4, round(12 / (v / 4), 3)] for v in range(7, 33)], "nom": "T"}]})

M("O‘zgarmas massali ideal gazning ikki holati jadvalda berilgan. 2-holatdagi hajmni toping.",
  "6*100*400/(200*300)", ["6*100/200", "6*400/300", "6*200*300/(100*400)"], "l",
  "Klapeyron tenglamasi: p₁V₁/T₁ = p₂V₂/T₂. "
  "V₂ = V₁·(p₁/p₂)·(T₂/T₁) = 6·0,5·(4/3) = 4 l. "
  "Temperaturani hisobga olmaslik 3 l beradi. "
  "Bosim va temperatura ta’sirlari qarama-qarshi: bosim hajmni kamaytiradi, qizish oshiradi.",
  "315–320", ["fzi_062"],
  rasm={"tur": "jadval", "ustunlar": ["Holat", "p, kPa", "V, l", "T, K"], "qatorlar": [[1, 100, 6, 300], [2, 200, "?", 400]]})

M("Og‘zi ochiq kolba 27 °C dan 127 °C gacha qizdirildi. Kolbadagi havoning necha foizi chiqib ketadi? Atmosfera bosimi "
  "o‘zgarmas.",
  "(1-300/400)*100", ["(400-300)/300*100", "(127-27)/127*100", "300/400*100"], "%",
  "Bosim va hajm o‘zgarmas, demak m ∝ 1/T. "
  "m₂/m₁ = 300/400 = 0,75, chiqib ketgani 25 %. "
  "33,3 % — xuddi shu haroratda gaz hajmi qancha ortishi, lekin kolba hajmiga nisbatan ulush 25 %. "
  "Selsiy bo‘yicha hisoblash (78,7 %) mutlaqo noto‘g‘ri.",
  "310–314", ["fzi_063", "fzi_064"], yoz=PCT)

M("Bitta karbonat angidrid (CO₂) molekulasining massasini toping. N_A = 6,02·10²³ mol⁻¹.",
  "44e-3/6.02e23", ["44/6.02e23", "6.02e23/44e-3", "16e-3/6.02e23"], "kg",
  "Molyar massa M = 12 + 2·16 = 44 g/mol = 0,044 kg/mol. "
  "m₀ = M/N_A = 0,044/6,02·10²³ ≈ 7,3·10⁻²⁶ kg. "
  "Molyar massani grammda qoldirish 1000 marta katta javob beradi. "
  "Nisbatni teskari olish fizik ma’noga ega emas.",
  "286–292", ["fzi_057"])

yoz(7)
