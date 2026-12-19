# -*- coding: utf-8 -*-
"""7-bo‘lim. MOLEKULYAR KINETIK NAZARIYA — audit, takomillashtirish va chizmalar."""
from k import *

B = Bolim(7)
TO = "Tekshiruv ifodasi qayta hisoblandi"
KUL = "#8A8FB0"; SIMOB = "#9AA0B8"; GAZ = "#EEF0F8"


# ------------------------------------------------------------------ yordamchi chizmalar
def zarra(x0, y0, w, h, q=16, r=2.2, rang=U1):
    """To‘rtburchak ichida bir tekis «molekulalar» (nuqtalar)."""
    s = ""
    j = 0
    y = y0 + q / 2
    while y < y0 + h:
        x = x0 + q / 2 + (q / 2 if j % 2 else 0)
        while x < x0 + w:
            s += C(x, y, r, rang=rang, fill=rang, w=0)
            x += q
        y += q; j += 1
    return s


def ballon(x, y, w, h, gaz=True):
    """Ballon: tana (yumaloq burchakli), bo‘yin; (x, y) — tananing chap-yuqori burchagi."""
    s = R(x, y, w, h, fill=GAZ if gaz else "#fff", rx=18) + R(x + w / 2 - 12, y - 18, 24, 18, fill="#fff")
    return s


def manometr(x, y, r=16, nom="p"):
    return C(x, y, r) + L(x, y, x + r * 0.6, y - r * 0.55, w=1.6) + C(x, y, 2.5, fill=S) + T(x, y + r + 16, nom, fs=13)


def termometr(x, y, h=80, nom=None):
    s = R(x - 4, y, 8, h, rx=4) + C(x, y + h + 6, 8, fill="#E05A47", rang=S) + L(x, y + h * 0.45, x, y + h + 2, rang="#E05A47", w=3)
    if nom:
        s += T(x + 14, y + 12, nom, anc="start", fs=13)
    return s


def tomchi(x, y, r=4, rang=U1):
    return P(f"M{x:g} {y - 2 * r:g} Q{x + r:g} {y - r * 0.2:g} {x:g} {y + r:g} Q{x - r:g} {y - r * 0.2:g} {x:g} {y - 2 * r:g} Z",
             rang=rang, w=1.2, fill="#DCE6F7")


def tolqin(x1, x2, y, a=6, q=30):
    d = f"M{x1:g} {y:g} "
    x = x1
    while x < x2:
        d += f"q{q / 4:g} {-a:g} {q / 2:g} 0 q{q / 4:g} {a:g} {q / 2:g} 0 "
        x += q
    return P(d, rang=U1, w=2)


# ------------------------------------------------------------------ 1 — murakkablashtirildi
B.asl(1, "murakkablashtirildi", 5, "fzi_057", ["K3", "K2", "K7", "K8"], asl_daraja=2,
      integ="Modda miqdori + taxminiy baholash (Fermi usuli)",
      sabab="Asl savol bitta formulali (N = mN_A/M), 2-daraja. Molekulalar sonining ulkanligini his qildiradigan klassik baholash masalasi bilan almashtirildi: ikki marta ulush olish, km³ → m³ tuzog‘i.",
      fizik="Asl kalit to‘g‘ri edi (3,34·10²² ta). Yangi model: stakandagi N molekula okeandagi barcha suvga bir tekis taqsimlanadi; qaytarib olingan namunadagi ulush V/V_ok.",
      mat="Yangi javob ≈ 976 ta (≈ 10³) Python bilan ikki usulda: N·V/V_ok va N²·m/m_ok.",
      savol=("Stakandagi 200 g suv okeanga quyilib, uning molekulalari butun okean suvida bir tekis aralashib ketdi, deylik. "
             "So‘ng okeandan yana 200 g suv olindi. Unda dastlabki stakandagi molekulalardan taxminan nechtasi bo‘ladi? "
             "Okean suvining hajmi 1,37·10⁹ km³, suv zichligi 1000 kg/m³, M = 18 g/mol, N_A = 6,02·10²³ mol⁻¹."),
      ifoda="200/18*6.02e23*200e-6/1.37e18", birlik="ta",
      xatolar=[("6.02e23*200e-6/1.37e18", "stakandagi molekulalar sonini N_A (1 mol) deb olish"),
               ("200/18*6.02e23*200e-6/1.37e9", "okean hajmini km³ dan m³ ga o‘tkazmaslik (10⁹ marta kichik hajm)"),
               ("200/18000*6.02e23*200e-6/1.37e18", "massani kilogrammda, molyar massani esa 18 deb (g/mol o‘rniga kg/mol) qo‘yish")],
      t2="(200/18*6.02e23)**2*18/(6.02e23*1.37e24)",
      y=Y("Stakandagi suv m = 200 g (V = 200 sm³ = 2·10⁻⁴ m³); okean hajmi V_ok = 1,37·10⁹ km³; M = 18 g/mol; N_A = 6,02·10²³ mol⁻¹.",
          "Qaytarib olingan 200 g suvdagi «belgilangan» molekulalar soni N′.",
          "Stakandagi N ta molekula okeanning butun hajmiga bir tekis tarqaladi. Okeandan olingan har qanday namunadagi ulushi namunaning hajm ulushiga teng.",
          "N = (m/M)·N_A; N′ = N·V/V_ok.",
          "N = (200/18)·6,02·10²³ ≈ 6,69·10²⁴ ta. V_ok = 1,37·10⁹·10⁹ m³ = 1,37·10¹⁸ m³. Ulush V/V_ok = 2·10⁻⁴/1,37·10¹⁸ ≈ 1,46·10⁻²². N′ ≈ 6,69·10²⁴·1,46·10⁻²² ≈ 976 ≈ 10³ ta.",
          "Natija hayratlanarli: har bir stakan suvda «o‘sha» molekulalardan mingga yaqini bor — chunki bitta stakandagi molekulalar soni okeandagi stakanlar sonidan qariyb ming marta ko‘p. km³ → m³ o‘tkazishda 10⁹ ko‘paytuvchi kerakligini unutmang."),
      rasm=ch(svg(480, 220,
                  PG([(40, 70), (120, 70), (112, 180), (48, 180)], fill="#fff"), suv(45, 95, 70, 84),
                  T(80, 205, "200 g suv", fs=14),
                  P("M180 120 L460 120 L460 200 L180 200 Z", rang="none", fill="#DCE6F7"), tolqin(180, 430, 120),
                  T(320, 165, "okean", fs=15), T(320, 188, "V = 1,37·10⁹ km³", fs=14),
                  A(125, 85, 230, 105, rang=U2, matn="quyiladi", dx=-10, dy=-18),
                  A(250, 140, 125, 160, rang=U2, dash="6 4"), T(185, 214, "yana 200 g olinadi", fs=13, rang=U2, anc="start"),
                  T(300, 50, "N′ = ?", fs=16, b=True))))

# ------------------------------------------------------------------ 2 — murakkablashtirildi
B.asl(2, "murakkablashtirildi", 5, "fzi_057", ["K3", "K6", "K2", "K8"], asl_daraja=3,
      integ="Modda tuzilishi + ideal gaz holat tenglamasi (fzi_061); suyuq va gaz holat taqqoslanadi",
      sabab="Asl savol (∛V₀) uch qadamli, 3-daraja. Suyuqlik va bug‘ holatidagi molekulalararo masofalarni taqqoslash fizik ma’noni chuqurlashtiradi: bitta molekulaga to‘g‘ri keladigan hajm ikki xil qonun bilan topiladi.",
      fizik="Asl kalit to‘g‘ri edi (3,1·10⁻¹⁰ m); asl A (3,1·10⁻⁹ m) ρ = 1 deb (g/sm³ ni SI deb) olish xatosi sifatida asoslandi. Yangi model: d ∝ (V_m/N_A)^(1/3), bug‘ uchun V_m = RT/p, suyuqlik uchun V_m = M/ρ.",
      mat="Yangi javob 11,8 marta; ikkinchi usul — k = R/N_A orqali molekula hajmlari nisbati.",
      savol=("Normal atmosfera bosimida (10⁵ Pa) 100 °C li suv bug‘ga aylandi. Bug‘ni ideal gaz deb hisoblab, molekulalar orasidagi "
             "o‘rtacha masofa suyuqlikdagiga nisbatan necha marta ortganini baholang. 100 °C dagi suv zichligi 960 kg/m³, "
             "M = 18 g/mol, R = 8,31 J/(mol·K)."),
      ifoda="(8.31*373/1e5/(18e-3/960))**(1/3)", birlik="marta",
      xatolar=[("(8.31*100/1e5/(18e-3/960))**(1/3)", "temperaturani selsiyda (100) qo‘yish"),
               ("sqrt(8.31*373/1e5/(18e-3/960))", "hajmlar nisbatidan kub ildiz o‘rniga kvadrat ildiz olish"),
               ("8.31*373/1e5/(18e-3/960)", "hajmlar nisbatini masofalar nisbati deb olish (ildizni unutish)")],
      t2="((1.38e-23*373/1e5)/(18e-3/(960*6.02e23)))**(1/3)",
      y=Y("p = 10⁵ Pa, T = 373 K; suv zichligi ρ = 960 kg/m³; M = 0,018 kg/mol.",
          "d_bug‘/d_suv nisbati.",
          "Har bir molekulaga o‘rtacha V₀ hajm to‘g‘ri keladi; molekulalar orasidagi o‘rtacha masofa — shu kub hajmning qirrasi d = ∛V₀. Suyuqlikda V₀ zichlikdan, bug‘da holat tenglamasidan topiladi.",
          "Suyuqlik: V_m = M/ρ; bug‘: V_m = RT/p; d₂/d₁ = ∛(V_m,bug‘/V_m,suv).",
          "V_m,suv = 0,018/960 ≈ 1,88·10⁻⁵ m³; V_m,bug‘ = 8,31·373/10⁵ ≈ 3,10·10⁻² m³. Nisbat ≈ 1 650, uning kub ildizi ≈ 11,8.",
          "Hajm 1 650 marta ortsa ham, masofa atigi ~12 marta ortadi: d ∝ V^(1/3). Shuning uchun bug‘da molekulalar orasidagi masofa molekula o‘lchamidan ~10 marta katta — ideal gaz modeli shunga asoslanadi."),
      rasm=ch(svg(480, 210,
                  R(40, 40, 120, 120, fill="#DCE6F7"), zarra(40, 40, 120, 120, q=15, r=3),
                  R(280, 40, 120, 120, fill=GAZ), *[C(x, y, 3, rang=U1, fill=U1, w=0) for x, y in
                                                     ((302, 66), (352, 60), (387, 98), (318, 118), (366, 144), (300, 150))],
                  olcham(302, 175, 352, 175, "d₂", d=(0, 20)), olcham(47, 175, 62, 175, "", d=(0, 0)), T(55, 200, "d₁", fs=14),
                  T(100, 28, "suv, 100 °C", fs=14), T(340, 28, "bug‘, 100 °C, 10⁵ Pa", fs=14),
                  A(172, 100, 268, 100, rang=U2), T(220, 88, "bug‘lanish", fs=13, rang=U2))))

# ------------------------------------------------------------------ 3 — murakkablashtirildi
B.asl(3, "murakkablashtirildi", 4, "fzi_058", ["K1", "K6", "K3"], asl_daraja=3,
      integ="MKN asosiy tenglamasi + porshen muvozanati (statika, fzi_04x)",
      sabab="Asl savol bitta formulaga qo‘yish (v = √(3p/ρ)), 3-daraja. Bosim porshen muvozanatidan topiladigan qilib, mexanika bilan bog‘landi.",
      fizik="Asl kalit to‘g‘ri edi (500 m/s); asl D (707 m/s) asoslanmagan. Yangi model: gaz bosimi p = p₀ + Mg/S, keyin p = ρv²/3.",
      mat="Yangi javob 500 m/s: ikki usulda (p = 1,2·10⁵ Pa ni alohida hisoblab va bitta ifodada).",
      savol=("Vertikal silindrda massasi 20 kg, yuzi 100 sm² bo‘lgan porshen ostida ideal gaz muvozanatda turibdi. Gaz zichligi "
             "1,44 kg/m³, atmosfera bosimi 10⁵ Pa, g = 10 m/s², ishqalanish yo‘q. Gaz molekulalarining o‘rtacha kvadratik tezligini toping."),
      ifoda="sqrt(3*(1e5+20*10/0.01)/1.44)", birlik="m/s",
      xatolar=[("sqrt(3*1e5/1.44)", "porshen og‘irligini unutib, gaz bosimini atmosfera bosimiga teng deb olish"),
               ("sqrt((1e5+20*10/0.01)/1.44)", "MKN tenglamasidagi 3 ko‘paytuvchini unutish: p = ρv²"),
               ("sqrt(3*20*10/0.01/1.44)", "faqat porshen bosimini olish — atmosfera bosimini unutish")],
      t2="sqrt(3*1.2e5/1.44)",
      y=Y("Porshen massasi M = 20 kg, yuzi S = 100 sm² = 0,01 m²; p₀ = 10⁵ Pa; gaz zichligi ρ = 1,44 kg/m³; g = 10 m/s².",
          "Molekulalarning o‘rtacha kvadratik tezligi v.",
          "Porshen muvozanatda: gaz bosim kuchi atmosfera bosim kuchi va og‘irlik kuchini muvozanatlaydi. Gaz bosimi MKN asosiy tenglamasi orqali molekulalar tezligi bilan bog‘langan.",
          "pS = p₀S + Mg ⇒ p = p₀ + Mg/S; p = ⅓ρv² ⇒ v = √(3p/ρ).",
          "Mg/S = 200/0,01 = 2·10⁴ Pa; p = 1,2·10⁵ Pa. v = √(3·1,2·10⁵/1,44) = √250 000 = 500 m/s.",
          "Gaz turini bilish shart emas: nm₀ = ρ bo‘lgani uchun bosim va zichlik tezlikni to‘liq aniqlaydi. Porshenli masalada bosimni doim kuchlar muvozanatidan boshlang."),
      rasm=ch(svg(460, 240,
                  L(170, 30, 170, 210, w=3), L(290, 30, 290, 210, w=3), L(168, 210, 292, 210, w=3),
                  suv(172, 102, 116, 107, fill=GAZ), zarra(172, 104, 116, 104, q=18, r=2.2),
                  R(172, 80, 116, 22, fill=FON), T(230, 96, "M = 20 kg", fs=13),
                  A(230, 30, 230, 74, rang=S), T(305, 45, "p₀ = 10⁵ Pa", anc="start", fs=14),
                  T(305, 95, "S = 100 sm²", anc="start", fs=14), T(305, 160, "ρ = 1,44 kg/m³", anc="start", fs=14),
                  T(305, 185, "v = ?", anc="start", fs=14, b=True))))

# ------------------------------------------------------------------ 4 — murakkablashtirildi
B.asl(4, "murakkablashtirildi", 5, "fzi_060", ["K1", "K6", "K7", "K8"], asl_daraja=3,
      integ="O‘rtacha kvadratik tezlik + gaz massasining o‘zgarishi (fzi_063) + izoxorik jarayon",
      sabab="Asl savol (v ∝ √T, °C → K) ikki qadamli, 3-daraja. Yangi shartda temperatura nisbati to‘g‘ridan to‘g‘ri berilmaydi: uni gaz massasining kamayishi va bosimning ortishidan holat tenglamasi orqali topish kerak.",
      fizik="Asl kalit to‘g‘ri edi (927 °C). Yangi model: V = const, pV = (m/M)RT ⇒ T ∝ p/m; v ∝ √T.",
      mat="Yangi javob: 2 marta (T: 300 K → 1 200 K); ikkinchi usul — √(1200/300).",
      savol=("Ballonda 27 °C temperaturali ideal gaz bor. Klapan ochilib, gazning yarmi chiqarib yuborildi, so‘ng klapan yopilib, "
             "qolgan gaz qizdirildi. Natijada ballondagi bosim boshlang‘ich bosimdan 2 marta katta bo‘ldi. Gaz molekulalarining "
             "o‘rtacha kvadratik tezligi boshlang‘ich holatdagiga nisbatan necha marta ortdi?"),
      ifoda="sqrt(2/(1/2))", yoz=lambda x: f(x) + " marta",
      xatolar=[("1", "massa kamayishini teskari hisobga olish: T₂/T₁ = 2·½ = 1"),
               ("sqrt(2)", "gazning yarmi chiqib ketganini e’tiborsiz qoldirish: T faqat 2 marta ortgan deb"),
               ("4", "temperatura nisbatini tezliklar nisbati deb olish (kvadrat ildizni unutish)")],
      t2="sqrt(1200/300)",
      y=Y("t₁ = 27 °C (T₁ = 300 K); m₂ = m₁/2; p₂ = 2p₁; ballon hajmi o‘zgarmas.",
          "v₂/v₁ — o‘rtacha kvadratik tezliklar nisbati.",
          "Ballon hajmi o‘zgarmaydi, gaz massasi kamayadi — Mendeleyev–Klapeyron tenglamasini ikki holat uchun yozib, temperatura nisbati topiladi. Molekulalar tezligi faqat temperaturaga bog‘liq.",
          "pV = (m/M)RT ⇒ T₂/T₁ = (p₂/p₁)·(m₁/m₂); v = √(3RT/M) ⇒ v₂/v₁ = √(T₂/T₁).",
          "T₂/T₁ = 2·2 = 4, ya’ni T₂ = 1 200 K (927 °C). v₂/v₁ = √4 = 2.",
          "Molekulalar soni kamaygan, bosim esa ortgan — demak har bir urilish ancha «kuchli» bo‘lishi kerak: temperatura 4 marta ortadi. Tezlik nisbati esa temperatura nisbatining ildizi."),
      rasm=ch(svg(460, 240,
                  ballon(170, 60, 100, 160), zarra(172, 62, 96, 156, q=20, r=2.4),
                  L(220, 42, 220, 30, w=2), L(220, 30, 300, 30, w=2), PG([(250, 22), (250, 38), (266, 30)], fill=S),
                  PG([(282, 22), (282, 38), (266, 30)], fill=S), A(305, 30, 360, 30, rang=U2, matn="m/2 chiqadi", dx=6, dy=5, anc="start"),
                  T(330, 140, "t₁ = 27 °C", anc="start", fs=15), manometr(120, 120), L(136, 120, 170, 120, w=2),
                  *[P(f"M{x} 232 q-6 -8 0 -16", rang="#E05A47", w=2) for x in (195, 220, 245)],
                  T(330, 200, "p₂ = 2p₁", anc="start", fs=15))))

# ------------------------------------------------------------------ 5 — murakkablashtirildi
B.asl(5, "murakkablashtirildi", 4, "fzi_061", ["K1", "K3", "K6"], asl_daraja=3,
      integ="Holat tenglamasi + Dalton qonuni + izotermik kengayish (fzi_064)",
      sabab="Asl savol bitta idishdagi aralashma (ν yig‘indisi), 3-daraja; asl D (33,7 kPa) shartda temperatura kelvinda berilgani uchun asoslanmagan. Gazlar avval alohida ballonlarda bo‘lib, so‘ng aralashadigan holatga o‘tkazildi — bosimlarni qo‘shish yoki o‘rtachasini olish kabi real xatolar paydo bo‘ladi.",
      fizik="Asl kalit to‘g‘ri edi (374 kPa). Yangi model: jo‘mrak ochilgach har bir gaz V₁ + V₂ hajmni egallaydi; T o‘zgarmas; p = Σνᵢ·RT/(V₁ + V₂).",
      mat="Yangi javob 374 kPa; ikkinchi usul — har bir gazni Boyl–Mariott qonuni bilan 10 l gacha kengaytirib, parsial bosimlarni qo‘shish.",
      savol=("Hajmlari 4 l va 6 l bo‘lgan ikki ballon ingichka nay va jo‘mrak orqali ulangan. Birinchi ballonda 4 g geliy, ikkinchisida "
             "16 g kislorod bor, ikkalasining temperaturasi 300 K. Jo‘mrak ochilib, gazlar aralashdi; temperatura o‘zgarmadi. "
             "Aralashma bosimini toping. R = 8,31 J/(mol·K), naycha hajmini hisobga olmang."),
      ifoda="(4/4+16/32)*8.31*300/0.01/1000", birlik="kPa",
      xatolar=[("(4/4*8.31*300/0.004+16/32*8.31*300/0.006)/2/1000", "ballonlardagi dastlabki bosimlarning o‘rta arifmetigini olish"),
               ("(4/4*8.31*300/0.004+16/32*8.31*300/0.006)/1000", "dastlabki bosimlarni qo‘shish — gazlar umumiy hajmga kengayganini unutish"),
               ("(4/4+16/16)*8.31*300/0.01/1000", "kislorodning molyar massasini 16 g/mol deb olish (O₂ emas, O)")],
      t2="(4/4*8.31*300/0.004*0.4+16/32*8.31*300/0.006*0.6)/1000",
      y=Y("V₁ = 4 l, m(He) = 4 g; V₂ = 6 l, m(O₂) = 16 g; T = 300 K; R = 8,31 J/(mol·K).",
          "Jo‘mrak ochilgandan keyingi aralashma bosimi p.",
          "Har bir gaz idishlarning umumiy hajmini to‘liq egallaydi va o‘z parsial bosimini hosil qiladi (Dalton qonuni). Temperatura o‘zgarmas.",
          "ν = m/M; p = (ν₁ + ν₂)RT/(V₁ + V₂).",
          "ν(He) = 4/4 = 1 mol, ν(O₂) = 16/32 = 0,5 mol. p = 1,5·8,31·300/0,01 ≈ 3,74·10⁵ Pa = 374 kPa. Tekshirish: p(He) = 623·4/10 ≈ 249 kPa, p(O₂) = 208·6/10 ≈ 125 kPa, yig‘indi 374 kPa.",
          "Bosimlar qo‘shilmaydi va o‘rtachalanmaydi — modda miqdorlari qo‘shiladi. Aralashma bosimi faqat umumiy ν, T va umumiy hajmga bog‘liq."),
      rasm=ch(svg(480, 220,
                  ballon(50, 70, 120, 120), ballon(300, 70, 130, 120),
                  L(170, 120, 300, 120, w=2), L(170, 128, 300, 128, w=2),
                  PG([(222, 112), (222, 136), (238, 124)], fill=S), PG([(254, 112), (254, 136), (238, 124)], fill=S),
                  T(238, 100, "jo‘mrak", fs=13), T(110, 120, "He, 4 g", fs=14), T(110, 145, "V₁ = 4 l", fs=14),
                  T(365, 120, "O₂, 16 g", fs=14), T(365, 145, "V₂ = 6 l", fs=14), T(240, 210, "T = 300 K", fs=14))))

# ------------------------------------------------------------------ 6
B.asl(6, "saqlandi", 4, "fzi_063", ["K1", "K3", "K2"], asl_daraja=4, t2="100-100*(4*300)/(10*280)",
      integ="Gaz massasining o‘zgarishi + holat tenglamasi (fzi_061)",
      fizik="Model to‘g‘ri: V = const ⇒ m ∝ p/T; ikkala temperatura kelvinga o‘tkazilgan.",
      mat=f"{TO}: 57,1 %; ikkinchi usul — qolgan ulush p₂T₁/(p₁T₂) = 0,429.",
      y=Y("p₁ = 10 MPa, t₁ = 27 °C (300 K); p₂ = 4 MPa, t₂ = 7 °C (280 K); ballon hajmi o‘zgarmas.",
          "Ishlatilgan gaz ulushi (foizda).",
          "Ballon hajmi o‘zgarmas, gaz massasi va temperatura o‘zgaradi — Mendeleyev–Klapeyron tenglamasi ikki holat uchun yoziladi.",
          "pV = (m/M)RT ⇒ m ∝ p/T; ishlatilgan ulush 1 − m₂/m₁.",
          "m₂/m₁ = (4/280)/(10/300) = 1 200/2 800 ≈ 0,429. Ishlatilgan ulush 1 − 0,429 ≈ 0,571, ya’ni 57,1 %.",
          "Bosim 2,5 marta kamaygan, lekin uning bir qismi sovishdan: sovish hisobga olinmasa, ishlatilgan gaz miqdori oshirib ko‘rsatiladi."),
      xato={"A": "temperatura o‘zgarishini hisobga olmay, faqat bosimlar nisbatidan 1 − 4/10",
            "C": "ballonda qolgan gaz ulushi — ishlatilgani emas",
            "D": "temperaturani hisobga olmay topilgan qolgan ulush 4/10"},
      rasm=ch(svg(440, 230,
                  ballon(170, 50, 90, 165), manometr(220, 22, r=14, nom=""), L(220, 36, 220, 32),
                  T(70, 75, "boshida", fs=13, rang=KUL), T(350, 75, "keyin", fs=13, rang=KUL), T(70, 100, "27 °C", fs=14), T(70, 122, "10 MPa", fs=14), A(105, 140, 160, 140, rang=U2),
                  T(350, 100, "7 °C", fs=14), T(350, 122, "4 MPa", fs=14), A(330, 140, 275, 140, rang=U2),
                  T(215, 140, "gaz", fs=14), A(270, 70, 330, 45, rang=U2, matn="ishlatiladi", dx=4, dy=-4, anc="start"))))

# ------------------------------------------------------------------ 7 — murakkablashtirildi
B.asl(7, "murakkablashtirildi", 4, "fzi_064", ["K3", "K5", "K2", "K8"], asl_daraja=2,
      integ="Izobarik jarayon + gidrostatika (simob ustuni bosimi); gaz termometri g‘oyasi",
      sabab="Asl savol bitta proporsiya, 2-daraja; asl B (30 °C) va C (270 °C) hech qanday tipik xatodan kelib chiqmaydi. Yangi shartda jarayon izobarik ekanini o‘quvchi qurilmadan o‘zi aniqlashi (simob ustuni bosimi o‘zgarmas) va sm/mm birliklarini moslashi kerak.",
      fizik="Asl kalit to‘g‘ri edi (27 °C). Yangi model: nay vertikal, ochiq uchi yuqorida; havo bosimi p₀ + ρgh o‘zgarmas ⇒ L/T = const.",
      mat="Yangi javob 27 °C; ikkinchi usul — T₁ = ΔT/(ΔL/L).",
      savol=("Ochiq uchi yuqoriga qaratilgan vertikal ingichka nayda simob ustuni ostida havo qamalgan; havo ustunining uzunligi 20 sm. "
             "Havo 30 K ga qizdirilganda simob ustuni 20 mm yuqoriga siljidi. Havoning boshlang‘ich temperaturasini selsiy "
             "shkalasida toping. Atmosfera bosimi o‘zgarmas, nayning kengayishini hisobga olmang."),
      ifoda="30*200/20-273", birlik="°C",
      xatolar=[("30*200/20", "kelvinda topilgan 300 ni selsiy gradus deb yozish"),
               ("30*220/20-273", "oxirgi temperaturani (330 K) topish"),
               ("30*200/200-273", "20 mm ni 20 sm deb, ΔL/L = 1 olish (birliklarni moslashtirmaslik)")],
      t2="30/(2/20)-273",
      y=Y("L₁ = 20 sm = 200 mm; ΔT = 30 K; ΔL = 20 mm; nay ingichka, kesimi o‘zgarmas.",
          "Boshlang‘ich temperatura t₁ (°C).",
          "Havoga ta’sir etuvchi bosim — atmosfera bosimi va simob ustuni bosimining yig‘indisi; ikkalasi ham o‘zgarmaydi, demak jarayon izobarik. Nay kesimi o‘zgarmas — hajm ustun uzunligiga proporsional.",
          "V/T = const ⇒ L/T = const ⇒ ΔL/L₁ = ΔT/T₁.",
          "ΔL/L₁ = 20/200 = 0,1 ⇒ T₁ = 30/0,1 = 300 K ⇒ t₁ = 300 − 273 = 27 °C.",
          "Qurilmaga qarab jarayon turini aniqlash — asosiy qadam: simob ustuni «porshen» vazifasini bajaradi va bosimni o‘zgarmas saqlaydi. Nisbiy o‘zgarishlar faqat absolyut temperatura bilan to‘g‘ri chiqadi."),
      rasm=ch(svg(400, 240,
                  L(190, 20, 190, 220, w=2.5), L(214, 20, 214, 220, w=2.5), L(188, 220, 216, 220, w=2.5),
                  suv(191, 100, 22, 119, fill=GAZ), R(191, 70, 22, 30, rang=S, fill=SIMOB, sw=0),
                  T(225, 90, "simob", anc="start", fs=14), T(225, 165, "havo", anc="start", fs=14),
                  olcham(165, 100, 165, 220, "20 sm", d=(-28, 4)), A(250, 60, 250, 40, rang=U2, matn="20 mm", dx=8, dy=14, anc="start"),
                  T(300, 200, "+30 K", fs=15, rang="#E05A47"), T(300, 135, "t₁ = ?", fs=15, b=True))))

# ------------------------------------------------------------------ 8
B.asl(8, "saqlandi", 5, "fzi_064", ["K3", "K7", "K2", "K8"], asl_daraja=4, t2="100*exp(10*log(2/2.2))",
      integ="Izotermik jarayon + geometrik progressiya; vakuum texnikasi",
      fizik="Model to‘g‘ri: har yurish — idish va nasos silindrining umumiy hajmigacha izotermik kengayish.",
      mat=f"{TO}: 38,6 kPa; ikkinchi usul — logarifm orqali.",
      y=Y("V = 2 l, nasos silindri ΔV = 0,2 l, p₀ = 100 kPa, n = 10 yurish, T = const.",
          "10 yurishdan keyingi bosim p₁₀.",
          "Har bir yurishda idishdagi gaz V dan V + ΔV gacha izotermik kengayadi, so‘ng ΔV dagi qismi tashqariga chiqariladi. Idishda qolgan gaz bosimi har safar bir xil marta kamayadi.",
          "pV = p′(V + ΔV) ⇒ p′ = p·V/(V + ΔV); n yurishdan keyin pₙ = p₀(V/(V + ΔV))ⁿ.",
          "V/(V + ΔV) = 2/2,2 = 1/1,1. p₁₀ = 100·1,1⁻¹⁰ ≈ 100·0,386 = 38,6 kPa.",
          "Bosim geometrik progressiya bo‘yicha kamayadi va hech qachon nolga yetmaydi — porshenli nasos bilan mutlaq vakuum olib bo‘lmaydi."),
      xato={"A": "har yurishda dastlabki gazning 10 % i chiqariladi deb chiziqli hisoblash: 10·10 % = 100 %",
            "C": "chiqarib yuborilgan gaz ulushiga mos bosim (100 − 38,6) — qolgan bosim emas",
            "D": "faqat bitta yurishdan keyingi bosim 100/1,1"},
      rasm=ch(svg(480, 220,
                  R(40, 70, 170, 120, fill=GAZ), T(125, 120, "V = 2 l", fs=14), T(125, 145, "p₀ = 100 kPa", fs=14),
                  L(210, 120, 270, 120, w=2), L(210, 128, 270, 128, w=2), PG([(236, 116), (236, 132), (248, 124)], fill=S),
                  R(270, 95, 150, 58, fill="#fff"), R(370, 97, 14, 54, fill=FON), L(384, 124, 450, 124, w=3),
                  A(440, 100, 400, 100, rang=U2), T(350, 82, "ΔV = 0,2 l", fs=14, anc="start"), L(300, 95, 300, 70, w=2),
                  PG([(294, 78), (306, 78), (300, 66)], fill=S), T(330, 185, "nasos", fs=14), T(125, 210, "idish", fs=14))))

# ------------------------------------------------------------------ 9
B.asl(9, "saqlandi", 4, "fzi_065", ["K4", "K1", "K8"], asl_daraja=4, t2="200*(3/1)*(2/1)",
      integ="p–V grafigi + holat tenglamasi (fzi_061)",
      fizik="Grafik va javob mos: T ∝ pV, eng katta ko‘paytma (3 l; 2·10⁵ Pa) nuqtada. D varianti (1 000 K) ikki yon holat temperaturalarini qo‘shish xatosi sifatida asoslandi.",
      mat=f"{TO}: 1 200 K; ikkinchi usul — ketma-ket izobarik (×3) va izoxorik (×2) o‘tishlar.",
      y=Y("Grafik: to‘g‘ri to‘rtburchak sikl, uchlari (1 l; 1·10⁵ Pa), (3 l; 1·10⁵ Pa), (3 l; 2·10⁵ Pa), (1 l; 2·10⁵ Pa); T₁ = 200 K.",
          "Sikldagi eng yuqori temperatura T_max.",
          "Gaz miqdori o‘zgarmas: pV = νRT, demak T ∝ pV. Eng yuqori temperatura pV ko‘paytmasi eng katta bo‘lgan holatda.",
          "T/T₁ = (pV)/(p₁V₁).",
          "pV ning qiymatlari (shartli birlikda): 1, 3, 6, 2. Eng kattasi 6 — (3 l; 2·10⁵ Pa) nuqta. T_max = 200·6 = 1 200 K.",
          "p–V diagrammada izotermalar — giperbolalar; to‘rtburchakning koordinata boshidan eng uzoq (o‘ng-yuqori) uchi eng «issiq» izotermada yotadi."),
      xato={"A": "faqat bosim o‘zgarishini hisobga olish: 200·2",
            "B": "faqat hajm o‘zgarishini hisobga olish: 200·3",
            "C": "ikki yon holat temperaturalarini qo‘shish: 600 K + 400 K (ko‘paytirish o‘rniga)"})

# ------------------------------------------------------------------ 10 — murakkablashtirildi
B.asl(10, "murakkablashtirildi", 4, "fzi_065", ["K4", "K3", "K8"], asl_daraja=3,
      integ="V–T grafigi + izoxorik jarayon (fzi_064)",
      sabab="Asl savol qiyaliklar nisbatini o‘qishdan iborat, 3-daraja; asl B (100 kPa) va D (400 kPa) asoslanmagan. Grafik saqlandi; endi o‘quvchi V–T diagrammada izoxorani (gorizontal chiziq) o‘zi qurishi va ikkinchi izobaradagi nuqtani topishi kerak.",
      fizik="Asl kalit to‘g‘ri edi (200 kPa). Yangi model: V–T diagrammada izoxora — T o‘qiga parallel chiziq; 1-izobaradagi (200 K; 4 l) nuqtadan 2-izobaragacha (4 l; 400 K).",
      mat="Yangi javob 400 K; ikkinchi usul — p₂/p₁ = 2 ⇒ T₂ = 2T₁ (izoxorik jarayon).",
      savol=("Bir xil massali ideal gaz ikki izobarik jarayonining V–T grafiklari berilgan. Gaz 1-izobaradagi T = 200 K temperaturali "
             "holatdan izoxorik ravishda 2-izobaradagi holatga o‘tkazildi. Oxirgi holatdagi temperaturani toping."),
      ifoda="4*500/5", birlik="K",
      xatolar=[("200/2", "tikroq izobarani kattaroq bosimli deb, izoxorik o‘tishda bosim 2 marta kamayadi deb olish"),
               ("200", "izoxorik o‘tishni grafikda vertikal chiziq (T = const) bo‘ylab qurish — izoterma bilan adashtirish"),
               ("200*4", "bosimdan tashqari hajmni ham 2 marta ortgan deb, T ∝ pV dan 4 marta olish")],
      t2="200*(10/500)/(5/500)",
      y=Y("Grafikdan: 1-izobara V = 2 l/100 K·T (500 K da 10 l), 2-izobara V = 1 l/100 K·T (500 K da 5 l); boshlang‘ich holat 1-izobarada, T₁ = 200 K.",
          "Izoxorik o‘tishdan keyingi temperatura T₂.",
          "V–T diagrammada izobara koordinata boshidan o‘tuvchi to‘g‘ri chiziq, qiyaligi bosimga teskari proporsional. Izoxorik jarayon — hajm o‘zgarmas, ya’ni T o‘qiga parallel gorizontal chiziq.",
          "V = (νR/p)·T; izoxorik jarayonda V₂ = V₁.",
          "1-izobarada T₁ = 200 K da V₁ = 4 l. Gorizontal chiziq bo‘ylab 2-izobaragacha: 4 = 5·T₂/500 ⇒ T₂ = 400 K. Tekshirish: 2-izobaraning qiyaligi 2 marta kichik — bosimi 2 marta katta; izoxorik jarayonda p ∝ T ⇒ T₂ = 2·200 = 400 K.",
          "V–T diagrammada qaysi yo‘nalish qaysi izojarayonga mos kelishini aniq ajrating: gorizontal — izoxora, vertikal — izoterma, koordinata boshidan o‘tuvchi to‘g‘ri chiziq — izobara."))

# ------------------------------------------------------------------ 11
B.asl(11, "saqlandi", 5, "fzi_066", ["K1", "K3", "K8"], asl_daraja=4, t2="min(100, 40*3)",
      integ="To‘yingan bug‘ + nisbiy namlik (fzi_067) + izotermik siqish",
      fizik="Model to‘g‘ri: bug‘ zichligi to‘yingan bug‘ zichligidan oshmaydi, ortiqcha bug‘ kondensatlanadi; to‘yingan bug‘ Boyl–Mariott qonuniga bo‘ysunmaydi.",
      mat=f"{TO}: 100 %; ikkinchi usul — min(100 %, 3·40 %).",
      y=Y("φ₁ = 40 %, T = const, hajm 3 marta kamaytirildi.",
          "Siqilgandan keyingi nisbiy namlik φ₂.",
          "Izotermik siqishda bug‘ zichligi hajmga teskari proporsional ortadi, to‘yingan bug‘ zichligi esa o‘zgarmaydi (T o‘zgarmas). Bug‘ to‘yinish chegarasiga yetgach, ortiqcha qismi kondensatlanadi.",
          "φ = ρ/ρ_t·100 %; siqishda ρ₂ = 3ρ₁, lekin ρ₂ ≤ ρ_t.",
          "Agar kondensatsiya bo‘lmaganda φ = 3·40 % = 120 % bo‘lardi — bu mumkin emas. Hajm 2,5 marta kamayganda bug‘ to‘yinadi (φ = 100 %), keyingi siqishda shudring tushadi, namlik 100 % bo‘lib qoladi.",
          "Natijani doim fizik chegaraga solishtiring: nisbiy namlik 100 % dan oshmaydi. Bu — bug‘ning ideal gazdan asosiy farqi."),
      xato={"A": "siqilganda namlik kamayadi deb nisbatni teskari olish: 40/3",
            "B": "temperatura o‘zgarmagani uchun namlik o‘zgarmaydi deb o‘ylash",
            "D": "to‘yingan bug‘ ham Boyl–Mariott qonuniga bo‘ysunadi deb, 3·40 % olish"},
      rasm=ch(svg(460, 200,
                  L(60, 50, 400, 50, w=3), L(60, 150, 400, 150, w=3), L(60, 48, 60, 152, w=3),
                  suv(61, 51, 289, 98, fill=GAZ), R(350, 51, 18, 98, fill=FON), L(368, 100, 430, 100, w=3),
                  nuqtali(157, 40, 157, 160), A(345, 172, 165, 172, rang=U2), T(255, 192, "V → V/3", fs=14, rang=U2),
                  T(205, 95, "nam havo", fs=14), T(205, 120, "φ₁ = 40 %", fs=14), T(230, 30, "T = const", fs=14))))

# ------------------------------------------------------------------ 12
B.asl(12, "tahrirlandi", 4, "fzi_067", ["K3", "K2", "K8"], asl_daraja=4,
      savol=("Hajmi 50 m³ bo‘lgan germetik yopiq xonada 20 °C da havoning nisbiy namligi 60 %. Xona 10 °C gacha sovitildi. "
             "Qancha suv kondensatlanadi? To‘yingan bug‘ zichligi 20 °C da 17,3 g/m³, 10 °C da 9,4 g/m³."),
      sabab="Asl shartda xona yopiqligi aytilmagan: shamollatiladigan xonada bug‘ massasi saqlanmaydi va masala aniqlanmaydi. «Germetik yopiq» qo‘shildi.", t2="0.6*17.3*50-9.4*50",
      integ="Nisbiy namlik + to‘yingan bug‘ (fzi_066)",
      fizik="Model to‘g‘ri (shart aniqlashtirildi): xona germetik — sovitishda bug‘ zichligi o‘zgarmaydi, to‘yingan bug‘ zichligidan ortiqcha qismi kondensatlanadi.",
      mat=f"{TO}: 49 g; ikkinchi usul — boshlang‘ich bug‘ massasi 519 g dan oxirgi to‘yingan bug‘ massasi 470 g ni ayirish.",
      y=Y("V = 50 m³; 20 °C da φ = 60 %, ρ_t(20 °C) = 17,3 g/m³; ρ_t(10 °C) = 9,4 g/m³.",
          "Kondensatlangan suv massasi Δm.",
          "Xona yopiq: sovitishda bug‘ massasi o‘zgarmaydi, ammo to‘yingan bug‘ zichligi kamayadi. Bug‘ zichligi yangi to‘yingan zichlikdan katta bo‘lsa, farq kondensatlanadi.",
          "ρ = φρ_t; Δm = (ρ − ρ_t′)·V, agar ρ > ρ_t′.",
          "ρ = 0,6·17,3 = 10,38 g/m³ > 9,4 g/m³ — kondensatsiya bo‘ladi. Δm = (10,38 − 9,4)·50 = 0,98·50 ≈ 49 g.",
          "Avval kondensatsiya umuman bo‘ladimi-yo‘qmi tekshiring (ρ > ρ_t′ sharti); keyin faqat ortiqcha zichlik kondensatlanadi."),
      xato={"B": "havoni boshda to‘yingan deb, to‘yingan zichliklar ayirmasini olish: (17,3 − 9,4)·50",
            "C": "10 °C da xonada qolgan to‘yingan bug‘ massasi 9,4·50",
            "D": "boshlang‘ich bug‘ massasining hammasi kondensatlanadi deb olish: 10,38·50"},
      rasm=ch(svg(460, 220,
                  R(60, 40, 300, 160, fill="#fff"), R(90, 70, 80, 70, fill="#DCE6F7"), L(130, 70, 130, 140, w=1.5), L(90, 105, 170, 105, w=1.5),
                  *[tomchi(x, y) for x, y in ((105, 90), (150, 122), (118, 128), (156, 86))],
                  T(260, 90, "V = 50 m³", fs=15), T(260, 118, "φ = 60 %", fs=15), T(260, 146, "20 °C → 10 °C", fs=15),
                  termometr(395, 60, 90, None), T(130, 165, "deraza", fs=13))))

# ------------------------------------------------------------------ 13 — murakkablashtirildi
B.asl(13, "murakkablashtirildi", 5, "fzi_067", ["K5", "K3", "K8"], asl_daraja=3,
      integ="Shudring nuqtasini o‘lchash tajribasi (kondensatsion gigrometr) + nisbiy namlik",
      sabab="Asl savol bitta nisbat (ρ_t(t_sh)/ρ_t(t)), 3-daraja. Shudring nuqtasi tajriba orqali beriladi (K5) va xona temperaturasi keyin o‘zgaradi: o‘quvchi bug‘ zichligi o‘zgarmasligini, φ esa o‘zgarishini tushunishi kerak.",
      fizik="Asl kalit to‘g‘ri edi (55,7 %); u yangi savolda tipik xato sifatida qoldi. Yangi model: absolyut namlik ρ = ρ_t(t_sh) — o‘zgarmas; φ = ρ/ρ_t(t).",
      mat="Yangi javob 74,0 %; ikkinchi usul — φ₂ = φ₁·ρ_t(25)/ρ_t(20).",
      savol=("Xona temperaturasi 25 °C. Ichida termometr bo‘lgan yaltiroq metall stakandagi suvga asta-sekin muz solib aralashtirilganda, "
             "stakanning tashqi devori 15 °C da xiralasha (terlay) boshladi. Kechasi xona havosi 20 °C gacha sovidi, bug‘ miqdori "
             "o‘zgarmadi. Shu paytdagi nisbiy namlikni toping. To‘yingan bug‘ zichligi: 25 °C da 23,0 g/m³, 20 °C da 17,3 g/m³, "
             "15 °C da 12,8 g/m³."),
      ifoda="12.8/17.3*100", birlik="%",
      xatolar=[("12.8/23*100", "25 °C dagi namlikni olish — sovitishda φ o‘zgarmaydi deb o‘ylash"),
               ("100", "sovitilganda havo albatta to‘yinadi deb o‘ylash (20 °C shudring nuqtasidan yuqori)"),
               ("17.3/12.8*100", "nisbatni teskari olish — natija 100 % dan katta, fizik ma’noga ega emas")],
      t2="(12.8/23)*(23/17.3)*100",
      y=Y("t₁ = 25 °C, shudring nuqtasi t_sh = 15 °C; t₂ = 20 °C; ρ_t: 23,0; 17,3; 12,8 g/m³.",
          "20 °C dagi nisbiy namlik φ₂.",
          "Stakan devori shudring nuqtasigacha sovuganda unga tegib turgan havodagi bug‘ to‘yinadi va devor terlaydi. Demak havodagi bug‘ zichligi 15 °C dagi to‘yingan bug‘ zichligiga teng. Xona sovuganda bug‘ miqdori o‘zgarmaydi, faqat to‘yingan bug‘ zichligi kamayadi.",
          "ρ = ρ_t(t_sh); φ = ρ/ρ_t(t)·100 %.",
          "ρ = 12,8 g/m³. 25 °C da φ₁ = 12,8/23 ≈ 55,7 %. 20 °C da φ₂ = 12,8/17,3 ≈ 0,740 = 74,0 %. 20 °C > 15 °C — kondensatsiya hali yo‘q.",
          "Shudring nuqtasi absolyut namlikni beradi, u havo sovuganda o‘zgarmaydi; nisbiy namlik esa sovishda ortadi va shudring nuqtasida 100 % ga yetadi."),
      rasm=ch(svg(440, 230,
                  PL([(150, 50), (160, 200), (270, 200), (280, 50)], w=3), suv(156, 80, 118, 119),
                  R(175, 110, 22, 22, rang=U1, fill="#fff"), R(220, 140, 22, 22, rang=U1, fill="#fff"), R(240, 95, 20, 20, rang=U1, fill="#fff"),
                  termometr(210, 20, 120, None), T(226, 34, "15 °C", anc="start", fs=13),
                  *[tomchi(x, y, r=3.5) for x, y in ((142, 110), (139, 150), (146, 182), (287, 120), (291, 165))],
                  T(60, 90, "xona", fs=14), T(60, 112, "25 °C", fs=14), T(360, 90, "kechasi", fs=14), T(360, 112, "20 °C", fs=14),
                  T(215, 222, "devor terlay boshladi", fs=13))))

# ------------------------------------------------------------------ 14
B.asl(14, "saqlandi", 4, "fzi_068", ["K1", "K2", "K8"], asl_daraja=4, t2="29.2*(24/73)*(1000/800)*(0.5/0.2)",
      fizik="Model to‘g‘ri: h = 2σ/(ρgr), to‘liq ho‘llash (cos θ = 1). Suv haqidagi ma’lumot ortiqcha, ammo tekshiruv uchun foydali: 2·0,073/(1000·10·0,0005) = 29,2 mm ✓.",
      mat=f"{TO}: 30 mm; ikkinchi usul — suv natijasidan nisbatlar orqali.",
      y=Y("Suv: r₁ = 0,5 mm, h₁ = 29,2 mm, σ₁ = 73 mN/m; kerosin: r₂ = 0,2 mm, σ₂ = 24 mN/m, ρ₂ = 800 kg/m³; g = 10 m/s².",
          "Kerosinning ko‘tarilish balandligi h₂.",
          "Ho‘llovchi suyuqlik kapillyarda sirt taranglik kuchi ustun og‘irligini muvozanatlaguncha ko‘tariladi.",
          "2πrσ = ρgπr²h ⇒ h = 2σ/(ρgr).",
          "h₂ = 2·0,024/(800·10·0,0002) = 0,048/1,6 = 0,03 m = 30 mm. Tekshirish: h₂ = h₁·(σ₂/σ₁)·(ρ₁/ρ₂)·(r₁/r₂) = 29,2·0,329·1,25·2,5 ≈ 30 mm.",
          "Nisbatlar usulida uchta ko‘paytuvchining har biri «qaysi tomonga» ta’sir qilishini tekshiring: σ kichik — pastroq, ρ kichik va r kichik — balandroq."),
      xato={"A": "radiuslar nisbatini teskari olish: 29,2·0,2/0,5",
            "B": "radius o‘rniga diametrni qo‘yish (natija 2 marta kichik)",
            "D": "faqat radiuslar nisbatini olish, suyuqlik almashganini unutish: 29,2·0,5/0,2"},
      rasm=ch(svg(480, 220,
                  idish(40, 120, 160, 80, suv_h=50), L(110, 30, 110, 190, w=1.5), L(122, 30, 122, 190, w=1.5),
                  suv(111, 60, 10, 90), T(60, 30, "suv", fs=14), T(150, 50, "r₁ = 0,5 mm", anc="start", fs=13),
                  olcham(135, 150, 135, 60, "29,2 mm", d=(36, 4)),
                  idish(270, 120, 160, 80, suv_h=50, fill="#F6E7C1"), L(344, 30, 344, 190, w=1.2), L(352, 30, 352, 190, w=1.2),
                  T(290, 30, "kerosin", fs=14), T(362, 50, "r₂ = 0,2 mm", anc="start", fs=13), T(390, 105, "h = ?", fs=14, b=True))))

# ------------------------------------------------------------------ 15 — murakkablashtirildi
B.asl(15, "murakkablashtirildi", 5, "fzi_068", ["K3", "K6", "K7", "K8"], asl_daraja=2,
      integ="Sirt taranglik + kuchlar muvozanati + sim massasi (zichlik, geometriya)",
      sabab="Asl savol F = 2σL ga to‘g‘ridan to‘g‘ri qo‘yish, 2-daraja; asl A (8 mN) va D (0,2 mN) asoslanmagan. Yangi savolda parda sim og‘irligini ushlab turadi: ikki sirt, kesim yuzasi va zichlik birlashadi, natija sim uzunligiga bog‘liq emasligi — fizik «tuzoq».",
      fizik="Asl kalit to‘g‘ri edi (4 mN). Yangi model: 2σl = ρ(πd²/4)lg ⇒ d = √(8σ/(πρg)), l qisqaradi.",
      mat="Yangi javob 1,07 mm; ikkinchi usul — r = √(2σ/(πρg)) dan d = 2r.",
      savol=("Vertikal sim ramkaga sovun pardasi tortilgan; ramkaning pastki tomoni — gorizontal mis sim bo‘lagi — ramka bo‘ylab "
             "ishqalanishsiz sirpana oladi. Parda bu simni muvozanatda ushlab turishi uchun simning diametri qanday bo‘lishi kerak? "
             "Sovunli eritmaning sirt taranglik koeffitsiyenti 40 mN/m, misning zichligi 8 900 kg/m³, g = 10 m/s²."),
      ifoda="sqrt(8*0.04/(pi*8900*10))*1000", birlik="mm",
      xatolar=[("sqrt(4*0.04/(pi*8900*10))*1000", "pardaning faqat bitta sirtini hisobga olish (F = σl)"),
               ("sqrt(2*0.04/(pi*8900*10))*1000", "kesim yuzasini πd² deb olish (radius formulasiga diametrni qo‘yish)"),
               ("sqrt(16*0.04/(pi*8900*10))*1000", "simning ostida ham parda bor deb, to‘rtta sirt kuchini olish")],
      t2="2*sqrt(2*0.04/(pi*8900*10))*1000",
      y=Y("σ = 0,04 N/m; ρ = 8 900 kg/m³; g = 10 m/s²; sim uzunligi l (berilmagan).",
          "Simning diametri d.",
          "Sovun pardasi yupqa suyuqlik qatlami — uning ikki sirti bor, har biri chegara bo‘ylab σl kuch bilan simni yuqoriga tortadi. Muvozanatda bu kuch sim og‘irligiga teng.",
          "F = 2σl; mg = ρ·(πd²/4)·l·g; 2σl = ρπd²lg/4.",
          "l qisqaradi: d² = 8σ/(πρg) = 0,32/(π·8 900·10) ≈ 1,14·10⁻⁶ m² ⇒ d ≈ 1,07·10⁻³ m = 1,07 mm.",
          "Natija sim uzunligiga bog‘liq emas — sirt taranglik kuchi ham, og‘irlik ham l ga proporsional. Sovun pardasida doim ikki sirt borligini unutmang."),
      rasm=ch(svg(440, 240,
                  L(130, 40, 310, 40, w=3), L(130, 40, 130, 210, w=3), L(310, 40, 310, 210, w=3),
                  f"<rect x='132' y='42' width='176' height='103' fill='#E6E1F5' opacity='0.8'/>",
                  L(125, 146, 315, 146, rang=U2, w=6), T(195, 95, "sovun pardasi", fs=14),
                  A(275, 140, 275, 70, rang=U1, matn="F", dx=12, dy=14, anc="start"),
                  A(250, 152, 250, 205, rang=S, matn="mg", dx=12, dy=-4, anc="start"),
                  T(330, 150, "mis sim, d = ?", anc="start", fs=14), olcham(132, 225, 308, 225, "l", d=(0, -6)))))

# ------------------------------------------------------------------ 16 — murakkablashtirildi
B.asl(16, "murakkablashtirildi", 5, "fzi_068", ["K5", "K6", "K3", "K8"], asl_daraja=3,
      integ="Sirt tarangligini tomchilar usulida o‘lchash tajribasi (taqqoslash usuli)",
      sabab="Asl savol bitta formula (m = σπd/g), 3-daraja. Laboratoriya ishiga mos taqqoslash usuliga o‘tkazildi (K5): pipetka diametri qisqaradi, tomchilar soni va zichliklar nisbati birlashadi.",
      fizik="Asl kalit to‘g‘ri edi (22,9 mg). Yangi model: uzilish paytida m₀g = σπd; bir xil V hajm: N·m₀ = ρV ⇒ σ ∝ ρ/N.",
      mat="Yangi javob 23,4 mN/m; ikkinchi usul — σ₂ = σ₁·0,32.",
      savol=("Spirtning sirt taranglik koeffitsiyentini aniqlash uchun bir xil pipetkadan avval suv, so‘ng spirt tomchilatildi. "
             "Bir xil hajmdagi suyuqlikdan suv 40 tomchi, spirt 100 tomchi bo‘lib tomdi. Suvning sirt taranglik koeffitsiyenti "
             "73 mN/m, zichligi 1000 kg/m³, spirtning zichligi 800 kg/m³. Spirtning sirt taranglik koeffitsiyentini toping."),
      ifoda="73*(800/1000)*(40/100)", birlik="mN/m",
      xatolar=[("73*(40/100)", "zichliklar farqini hisobga olmay, faqat tomchilar sonlari nisbatini olish"),
               ("73*(1000/800)*(40/100)", "zichliklar nisbatini teskari olish"),
               ("73*(800/1000)*(100/40)", "tomchilar sonlari nisbatini teskari olish: ko‘p tomchi — katta σ deb")],
      t2="73*0.32",
      y=Y("N₁ = 40 (suv), N₂ = 100 (spirt), hajm V bir xil; σ₁ = 73 mN/m; ρ₁ = 1000 kg/m³, ρ₂ = 800 kg/m³.",
          "Spirtning sirt taranglik koeffitsiyenti σ₂.",
          "Tomchi bo‘yni pipetka uchi aylanasi bo‘ylab uziladi: uzilish paytida tomchi og‘irligi sirt taranglik kuchiga teng. Bir xil hajm N ta tomchiga bo‘linadi.",
          "m₀g = σπd; m₀ = ρV/N ⇒ σ = ρVg/(Nπd) ⇒ σ₂/σ₁ = (ρ₂/ρ₁)·(N₁/N₂).",
          "σ₂ = 73·(800/1000)·(40/100) = 73·0,8·0,4 ≈ 23,4 mN/m.",
          "Taqqoslash usulining afzalligi — pipetka diametri, g va hajmni o‘lchash shart emas. Tomchilar ko‘p bo‘lsa, har bir tomchi yengil — σ kichik."),
      rasm=ch(svg(460, 230,
                  *[R(x - 6, 40, 12, 90, fill="#fff") + C(x, 30, 12, fill=FON) + tomchi(x, 152, r=5) + tomchi(x, 182, r=5)
                    for x in (130, 330)],
                  idish(90, 195, 80, 30), idish(290, 195, 80, 30),
                  T(60, 80, "suv", fs=14), T(60, 102, "40 tomchi", fs=14),
                  T(400, 80, "spirt", fs=14), T(400, 102, "100 tomchi", fs=14), T(230, 160, "bir xil V", fs=14))))

# ------------------------------------------------------------------ 17 — murakkablashtirildi
B.asl(17, "murakkablashtirildi", 5, "fzi_070", ["K3", "K6", "K7", "K8"], asl_daraja=2,
      integ="Issiqlikdan kengayish + Guk qonuni (fzi_069): tirqish yopilgandan keyingi termik kuchlanish",
      sabab="Asl savol bitta formula (Δl = αlΔt), 2-daraja. Tirqish yetarli bo‘lmagan holat ko‘rib chiqiladi: avval tirqish yopiladigan temperatura, keyin qolgan qizish hosil qiladigan kuchlanish — ikki bosqichli jarayon.",
      fizik="Asl kalit to‘g‘ri edi (9 mm). Yangi model: 40 °C gacha rels erkin uzayadi (tirqish yopiladi), keyingi 15 K da uzayish to‘liq to‘sib qo‘yiladi: σ = EαΔT′.",
      mat="Yangi javob 36 MPa; ikkinchi usul — ε = (αlΔt − δ)/l.",
      savol=("Uzunligi 12,5 m bo‘lgan po‘lat relslar 10 °C da orasida 4,5 mm tirqish qoldirib yotqizilgan. Yozda relslar 55 °C gacha "
             "qizidi. Relslarda qanday mexanik kuchlanish hosil bo‘ladi? Relslar uchlari bir-biriga tiralgach, ular uzaya olmaydi, deb "
             "hisoblang. Po‘lat uchun α = 1,2·10⁻⁵ K⁻¹, E = 2·10¹¹ Pa."),
      ifoda="2e11*1.2e-5*(55-10-4.5e-3/(12.5*1.2e-5))/1e6", birlik="MPa",
      xatolar=[("2e11*1.2e-5*45/1e6", "tirqishni hisobga olmay, butun qizishni kuchlanishga aylantirish"),
               ("4.5e-3/12.5*2e11/1e6", "tirqish kengligini rels deformatsiyasi deb olish"),
               ("(12.5*1.2e-5*55-4.5e-3)/12.5*2e11/1e6", "temperatura o‘zgarishi o‘rniga yozgi temperaturani (55 °C) qo‘yish")],
      t2="(12.5*1.2e-5*45-4.5e-3)/12.5*2e11/1e6",
      y=Y("l = 12,5 m, δ = 4,5 mm, t₁ = 10 °C, t₂ = 55 °C, α = 1,2·10⁻⁵ K⁻¹, E = 2·10¹¹ Pa.",
          "Relsdagi mexanik kuchlanish σ.",
          "Ikki bosqich: avval rels erkin uzayadi va tirqishni yopadi; shundan keyingi qizishda uzayishga yo‘l qo‘yilmaydi — rels siqiladi, Guk qonuni bo‘yicha kuchlanish hosil bo‘ladi.",
          "Δl = αlΔt; ε = (αlΔt − δ)/l; σ = Eε.",
          "Erkin uzayish αlΔt = 1,2·10⁻⁵·12,5·45 = 6,75 mm; tirqish 4,5 mm, to‘sib qo‘yilgan uzayish 2,25 mm. ε = 2,25·10⁻³/12,5 = 1,8·10⁻⁴; σ = 2·10¹¹·1,8·10⁻⁴ = 3,6·10⁷ Pa = 36 MPa. (Tirqish 40 °C da yopiladi, qolgan 15 K: σ = EαΔT′ = 36 MPa.)",
          "Bosqichlarni ajrating: tirqish yopilguncha kuchlanish nol, keyin u temperatura bilan chiziqli o‘sadi."),
      rasm=ch(svg(480, 190,
                  R(20, 90, 205, 22, fill=FON), R(233, 90, 230, 22, fill=FON), zamin(10, 470, 125),
                  *[R(x, 112, 26, 12, fill="#C9B79C", sw=1) for x in (50, 130, 200, 280, 360, 430)],
                  olcham(20, 70, 225, 70, "12,5 m", d=(0, -6)), A(200, 150, 223, 115, rang=U2), A(258, 150, 235, 115, rang=U2),
                  T(229, 172, "4,5 mm", fs=14), T(360, 50, "10 °C → 55 °C", fs=14), T(360, 74, "σ = ?", fs=14, b=True))))

# ------------------------------------------------------------------ 18
B.asl(18, "saqlandi", 4, "fzi_070", ["K1", "K3", "K8"], asl_daraja=4, t2="0.1*1.2e-5*500*1000",
      fizik="Model to‘g‘ri: bir jinsli plastinkada barcha chiziqli o‘lchamlar, jumladan teshik diametri, bir xil nisbatda o‘sadi.",
      mat=f"{TO}: 0,6 mm; ikkinchi usul — d = 0,1 m, natija metrdan mm ga o‘tkazildi.",
      y=Y("d₀ = 10 sm = 100 mm, Δt = 520 − 20 = 500 K, α = 1,2·10⁻⁵ K⁻¹.",
          "Teshik diametrining o‘zgarishi Δd.",
          "Qizdirilganda plastinka o‘xshashlik bilan kattalashadi — teshik ham xuddi shu materialdan yasalgan disk kabi kengayadi.",
          "Δd = αd₀Δt.",
          "Δd = 1,2·10⁻⁵·100·500 = 0,6 mm (teshik kattalashadi).",
          "Teshikni «yo‘qolgan disk» deb tasavvur qiling: diskni qayta joyiga qo‘ysak, u plastinka bilan birga kengayib, teshikni aynan to‘ldiradi."),
      xato={"A": "metall teshik tomonga kengayib, uni toraytiradi deb o‘ylash (ishora xatosi)",
            "C": "yuza kengayish koeffitsiyenti 2α ni diametrga qo‘llash",
            "D": "hajmiy kengayish koeffitsiyenti 3α ni diametrga qo‘llash"},
      rasm=ch(svg(440, 210,
                  R(90, 30, 260, 150, fill=FON), C(220, 105, 50, fill="#fff"), olcham(170, 105, 270, 105, "d = 10 sm", d=(0, -8)),
                  *[P(f"M{x} 205 q-6 -8 0 -16", rang="#E05A47", w=2) for x in (170, 220, 270)],
                  T(390, 60, "20 °C", fs=14), T(390, 82, "↓", fs=14), T(390, 104, "520 °C", fs=14))))

# ------------------------------------------------------------------ 19
B.asl(19, "saqlandi", 4, "fzi_070", ["K1", "K6", "K2"], asl_daraja=4, t2="1000*1.8e-4*100-1000*2.7e-5*100",
      fizik="Model to‘g‘ri: kolba ichki hajmi shishaning hajmiy kengayish koeffitsiyenti bilan kengayadi; to‘kiladigan hajm — kengayishlar farqi.",
      mat=f"{TO}: 15,3 sm³; ikkinchi usul — simob va kolba kengayishlarini alohida hisoblab ayirish (18 − 2,7).",
      y=Y("V₀ = 1 l = 1000 sm³; Δt = 100 K; β_simob = 1,8·10⁻⁴ K⁻¹; β_shisha = 2,7·10⁻⁵ K⁻¹.",
          "To‘kiladigan simob hajmi ΔV.",
          "Simob ham, kolba ham kengayadi; kolba ichki bo‘shlig‘i xuddi shishadan yasalgan yaxlit jism kabi kengayadi.",
          "ΔV = V₀(β_s − β_sh)Δt.",
          "Simob: 1000·1,8·10⁻⁴·100 = 18 sm³; kolba: 1000·2,7·10⁻⁵·100 = 2,7 sm³. To‘kiladi 18 − 2,7 = 15,3 sm³.",
          "Suyuqlikning ko‘rinma kengayishi — haqiqiy kengayish va idish kengayishining farqi; termometrlar shu farq hisobiga ishlaydi."),
      xato={"A": "faqat kolba kengayishini olish",
            "C": "kolba kengayishini unutish",
            "D": "kengayishlarni ayirish o‘rniga qo‘shish"},
      rasm=ch(svg(460, 230,
                  P("M190 30 L190 90 A70 70 0 1 0 230 90 L230 30", fill=SIMOB, w=2.5), T(210, 165, "simob", fs=14),
                  T(320, 80, "V₀ = 1 l", anc="start", fs=14), T(320, 105, "0 °C → 100 °C", anc="start", fs=14),
                  A(240, 30, 280, 50, rang=U2, matn="ΔV = ?", dx=4, dy=8, anc="start"),
                  *[P(f"M{x} 228 q-6 -8 0 -16", rang="#E05A47", w=2) for x in (180, 210, 240)])))

# ------------------------------------------------------------------ 20 — murakkablashtirildi
B.asl(20, "murakkablashtirildi", 4, "fzi_069", ["K6", "K3", "K2"], asl_daraja=3,
      integ="Guk qonuni + Arximed kuchi (gidrostatika)",
      sabab="Asl savol Guk qonuniga to‘g‘ridan to‘g‘ri qo‘yish, 3-daraja; asl D (2,55 mm) asoslanmagan. Yuk suvga botirilgan holat — sim tarangligi Arximed kuchi bilan kamayadi; mexanika va molekulyar fizika birlashadi.",
      fizik="Asl kalit to‘g‘ri edi (1,27 mm). Yangi model: F = mg − ρ_suv·g·m/ρ_temir; Δl = Fl/(ES).",
      mat="Yangi javob 1,11 mm; ikkinchi usul — Δl = Δl₀·(1 − ρ_suv/ρ_temir).",
      savol=("Uzunligi 2 m, diametri 1 mm bo‘lgan po‘lat simga massasi 10 kg bo‘lgan temir yuk osilgan; yuk suvli idishga to‘liq "
             "botirilgan va idish tubiga tegmaydi. Simning absolyut uzayishini toping. Po‘latning Yung moduli 2·10¹¹ Pa, temir zichligi "
             "7 800 kg/m³, suv zichligi 1000 kg/m³, g = 10 m/s²."),
      ifoda="100*(1-1000/7800)*2/(2e11*pi*(0.5e-3)**2)*1000", birlik="mm",
      xatolar=[("100*2/(2e11*pi*(0.5e-3)**2)*1000", "Arximed kuchini unutish — sim yukning to‘liq og‘irligini tutadi deb"),
               ("100*(1-1000/7800)*2/(2e11*pi*(1e-3)**2)*1000", "kesim yuzasida diametrni radius o‘rniga qo‘yish (S 4 marta katta)"),
               ("100*(1+1000/7800)*2/(2e11*pi*(0.5e-3)**2)*1000", "Arximed kuchini og‘irlik kuchiga qo‘shish (yo‘nalish xatosi)")],
      t2="1.2732*(1-1000/7800)",
      y=Y("l = 2 m, d = 1 mm, m = 10 kg, ρ_t = 7 800 kg/m³, ρ_s = 1000 kg/m³, E = 2·10¹¹ Pa, g = 10 m/s².",
          "Simning uzayishi Δl.",
          "Yuk muvozanatda: sim tarangligi + Arximed kuchi = og‘irlik kuchi. Sim elastik deformatsiyalanadi — Guk qonuni.",
          "F = mg − ρ_s g V, V = m/ρ_t; S = πd²/4; Δl = Fl/(ES).",
          "V = 10/7 800 ≈ 1,28·10⁻³ m³; F_A ≈ 12,8 N; F ≈ 100 − 12,8 = 87,2 N. S = π·(0,5·10⁻³)² ≈ 7,85·10⁻⁷ m². Δl = 87,2·2/(2·10¹¹·7,85·10⁻⁷) ≈ 1,11·10⁻³ m = 1,11 mm.",
          "Sim faqat u bevosita tutib turgan kuch bilan cho‘ziladi; suv yukning «og‘irligini» kamaytirib, uzayishni (1 − ρ_s/ρ_t) marta kichraytiradi."),
      rasm=ch(svg(420, 250,
                  shift(140, 280, 20), L(210, 20, 210, 150, w=1.6), idish(110, 100, 200, 130, suv_h=105),
                  R(185, 150, 50, 45, fill="#7C8094"), T(210, 178, "10 kg", fs=13, rang="#fff"),
                  olcham(330, 20, 330, 150, "l = 2 m", d=(34, 4)), T(140, 60, "d = 1 mm", fs=14, anc="end"),
                  T(270, 220, "suv", fs=14))))

# ------------------------------------------------------------------ 21 — murakkablashtirildi
B.asl(21, "murakkablashtirildi", 5, "fzi_069", ["K3", "K6", "K7", "K8"], asl_daraja=3,
      integ="Guk qonuni + issiqlikdan kengayish (fzi_070): ketma-ket ulangan ikki sterjen",
      sabab="Asl savol σ = EαΔT ga bitta qo‘yish, 3-daraja; asl B (60 MPa) va D (240 MPa) asoslanmagan. Ikki xil materialdan ketma-ket sterjen: kuchlanish bir xil, deformatsiyalar yig‘indisi erkin kengayishlar yig‘indisiga teng — modellashtirish talab qilinadi.",
      fizik="Asl kalit to‘g‘ri edi (120 MPa). Yangi model: kesimlar teng ⇒ kuchlanish ikkala sterjenda bir xil; σ(l₁/E₁ + l₂/E₂) = (α₁l₁ + α₂l₂)ΔT.",
      mat="Yangi javob 93,3 MPa; ikkinchi usul — σ = E₁E₂(α₁ + α₂)ΔT/(E₁ + E₂) (l₁ = l₂).",
      savol=("Kesim yuzalari bir xil bo‘lgan 1 m uzunlikdagi po‘lat va 1 m uzunlikdagi alyuminiy sterjenlar uchma-uch tiralib, ikki "
             "qo‘zg‘almas devor orasiga tirqishsiz o‘rnatilgan. Sterjenlar 50 K ga qizdirildi. Ularda qanday mexanik kuchlanish hosil "
             "bo‘ladi? Po‘lat: E = 200 GPa, α = 1,2·10⁻⁵ K⁻¹; alyuminiy: E = 70 GPa, α = 2,4·10⁻⁵ K⁻¹."),
      ifoda="(1.2e-5+2.4e-5)*50/(1/2e11+1/7e10)/1e6", birlik="MPa",
      xatolar=[("2e11*1.2e-5*50/1e6", "faqat po‘lat sterjenni devorlar orasida qisilgan deb hisoblash"),
               ("7e10*2.4e-5*50/1e6", "faqat alyuminiy sterjenni devorlar orasida qisilgan deb hisoblash"),
               ("(2e11*1.2e-5+7e10*2.4e-5)*50/1e6", "har bir sterjen alohida qisilgandagi kuchlanishlarni qo‘shish")],
      t2="2e11*7e10*(1.2e-5+2.4e-5)*50/(2e11+7e10)/1e6",
      y=Y("l₁ = l₂ = 1 m; E₁ = 2·10¹¹ Pa, α₁ = 1,2·10⁻⁵ K⁻¹ (po‘lat); E₂ = 7·10¹⁰ Pa, α₂ = 2,4·10⁻⁵ K⁻¹ (alyuminiy); ΔT = 50 K; kesimlar teng.",
          "Sterjenlardagi mexanik kuchlanish σ.",
          "Devorlar orasidagi umumiy uzunlik o‘zgarmaydi. Ikkala sterjen bir-birini bir xil kuch bilan itaradi, kesimlar teng — kuchlanish bir xil. Har bir sterjenning issiqlikdan erkin uzayishi elastik siqilish bilan to‘liq kompensatsiyalanadi, lekin har biriniki alohida emas — faqat yig‘indisi.",
          "Δl_erkin = (α₁l₁ + α₂l₂)ΔT; Δl_siq = σ(l₁/E₁ + l₂/E₂); ular teng.",
          "Erkin uzayish (1,2 + 2,4)·10⁻⁵·50 = 1,8·10⁻³ m. Muvofiqlik koeffitsiyenti 1/2·10¹¹ + 1/7·10¹⁰ ≈ 1,929·10⁻¹¹ m/Pa. σ = 1,8·10⁻³/1,929·10⁻¹¹ ≈ 9,33·10⁷ Pa = 93,3 MPa.",
          "Natija ikki «yolg‘iz» qiymat (84 va 120 MPa) orasida bo‘lishi kerak — bu tekshiruv javobni darhol tasdiqlaydi. Ketma-ket elastik elementlarda kuch bir xil, deformatsiyalar qo‘shiladi."),
      rasm=ch(svg(480, 180,
                  devor(40, 50, 150), devor(440, 50, 150, chap=False),
                  R(40, 88, 200, 26, fill=FON), R(240, 88, 200, 26, fill="#fff", rang=U1),
                  T(140, 106, "po‘lat", fs=14), T(340, 106, "alyuminiy", fs=14, rang=U1),
                  olcham(40, 70, 240, 70, "1 m", d=(0, -6)), olcham(240, 70, 440, 70, "1 m", d=(0, -6)),
                  T(240, 150, "ΔT = 50 K", fs=15), T(240, 172, "σ = ?", fs=14, b=True))))

# ------------------------------------------------------------------ 22
B.asl(22, "saqlandi", 5, "fzi_064", ["K3", "K6", "K8"], asl_daraja=4, t2="20*(1e5+2e4)/(1e5-2e4)",
      integ="Izotermik jarayon + porshen muvozanati (statika)",
      fizik="Model to‘g‘ri: to‘ntarishda porshen og‘irligi gaz bosimini kamaytiradi; p₀ − mg/S > 0 — porshen muvozanatda bo‘la oladi.",
      mat=f"{TO}: 30 sm; ikkinchi usul — Mg/S = 2·10⁴ Pa ni alohida hisoblab, h₂ = h₁·1,2/0,8.",
      y=Y("Porshen massasi m = 10 kg, S = 50 sm² = 5·10⁻³ m², h₁ = 20 sm, p₀ = 10⁵ Pa, g = 10 m/s², T = const.",
          "To‘ntarilgandan keyingi gaz ustuni balandligi h₂.",
          "Ikkala holatda porshen muvozanatda; bosimlar kuchlar muvozanatidan topiladi. Gaz massasi va temperaturasi o‘zgarmas — Boyl–Mariott qonuni.",
          "p₁ = p₀ + mg/S; p₂ = p₀ − mg/S; p₁h₁ = p₂h₂.",
          "mg/S = 100/0,005 = 2·10⁴ Pa. p₁ = 1,2·10⁵ Pa, p₂ = 0,8·10⁵ Pa. h₂ = 20·1,2/0,8 = 30 sm.",
          "Porshen og‘irligi birinchi holatda gazni siqadi, ikkinchisida «cho‘zadi» — kuchlar diagrammasini har holat uchun alohida chizing."),
      xato={"A": "bosimlar nisbatini teskari olish: 20·0,8/1,2",
            "B": "porshen og‘irligini ikkala holatda ham hisobga olmaslik — bosim o‘zgarmaydi deb",
            "C": "porshen og‘irligini faqat bitta holatda hisobga olish: 20·1,2/1"},
      rasm=ch(svg(500, 240,
                  L(70, 40, 70, 200, w=3), L(170, 40, 170, 200, w=3), L(68, 200, 172, 200, w=3),
                  suv(72, 140, 96, 59, fill=GAZ), R(72, 118, 96, 22, fill=FON), T(120, 134, "m", fs=13),
                  olcham(50, 140, 50, 200, "20 sm", d=(-24, 4)), T(120, 225, "1-holat", fs=14),
                  A(225, 120, 275, 120, rang=U2, matn="to‘ntariladi", dy=-12),
                  L(320, 40, 320, 200, w=3), L(420, 40, 420, 200, w=3), L(318, 40, 422, 40, w=3),
                  suv(322, 42, 96, 90, fill=GAZ), R(322, 132, 96, 22, fill=FON), T(370, 148, "m", fs=13),
                  olcham(440, 42, 440, 132, "h = ?", d=(28, 4)), T(370, 225, "2-holat", fs=14),
                  T(240, 200, "S = 50 sm²", fs=14))))

# ------------------------------------------------------------------ 23 — murakkablashtirildi
B.asl(23, "murakkablashtirildi", 5, "fzi_063", ["K3", "K6", "K2", "K8"], asl_daraja=3,
      integ="Gaz massasining o‘zgarishi + holat tenglamasi (fzi_061); ikki parametr bir vaqtda o‘zgaradi",
      sabab="Asl savolda faqat temperatura o‘zgaradi (3-daraja); asl B (24,1 kg) hech qanday tipik xatodan kelib chiqmaydi. Yangi shartda temperatura bilan birga atmosfera bosimi ham o‘zgaradi — ikkala ta’sirni to‘g‘ri hisobga olish kerak.",
      fizik="Asl kalit to‘g‘ri edi (2,41 kg). Yangi model: xona hajmi o‘zgarmas, havo derazadan erkin chiqadi; m = pVM/(RT) — ikki holat uchun.",
      mat="Yangi javob 3,83 kg; ikkinchi usul — VM/R ko‘paytmasi va p/T farqi alohida hisoblandi.",
      savol=("Hajmi 60 m³ bo‘lgan xonaning derazasi ochiq. Kun davomida xonadagi havo temperaturasi 17 °C dan 27 °C gacha ko‘tarildi, "
             "atmosfera bosimi esa 101 kPa dan 99 kPa gacha pasaydi. Xonadan qancha havo chiqib ketdi? Havoning molyar massasi 29 g/mol, "
             "R = 8,31 J/(mol·K)."),
      ifoda="60*0.029/8.31*(101000/290-99000/300)", birlik="kg",
      xatolar=[("60*0.029/8.31*101000*(1/290-1/300)", "bosim o‘zgarishini e’tiborsiz qoldirish — faqat temperatura ta’sirini olish"),
               ("60*0.029/8.31*(101000-99000)/290", "temperatura o‘zgarishini e’tiborsiz qoldirish — faqat bosim ta’sirini olish"),
               ("60*0.029/8.31*(101000/17-99000/27)", "temperaturani selsiy shkalasida qo‘yish")],
      t2="60*(101000/290-99000/300)/(8.31/0.029)",
      y=Y("V = 60 m³; t₁ = 17 °C (290 K), p₁ = 101 kPa; t₂ = 27 °C (300 K), p₂ = 99 kPa; M = 0,029 kg/mol.",
          "Chiqib ketgan havo massasi Δm.",
          "Deraza ochiq — xonadagi havo bosimi atmosfera bosimiga teng, hajm o‘zgarmas, massa esa o‘zgaradi. Har bir holat uchun Mendeleyev–Klapeyron tenglamasi yoziladi.",
          "m = pVM/(RT); Δm = (VM/R)·(p₁/T₁ − p₂/T₂).",
          "VM/R = 60·0,029/8,31 ≈ 0,2094 kg·K/Pa. p₁/T₁ = 101 000/290 ≈ 348,3 Pa/K; p₂/T₂ = 99 000/300 = 330,0 Pa/K. Δm ≈ 0,2094·18,3 ≈ 3,83 kg. (m₁ ≈ 72,9 kg, m₂ ≈ 69,1 kg.)",
          "Isish va bosim pasayishi bir xil yo‘nalishda — havoni xonadan «siqib chiqaradi»; shuning uchun ta’sirlar qo‘shiladi, alohida olingan har biri javobni kamaytirib ko‘rsatadi."),
      rasm=ch(svg(460, 220,
                  R(60, 40, 280, 160, fill="#fff"), L(340, 70, 340, 140, rang="#fff", w=4), L(340, 70, 385, 55, w=2.5), L(340, 140, 385, 125, w=2.5),
                  A(350, 105, 392, 105, rang=U2, matn="havo", dx=4, dy=5, anc="start"),
                  T(170, 80, "V = 60 m³", fs=15), T(170, 115, "17 °C → 27 °C", fs=15), T(170, 150, "101 kPa → 99 kPa", fs=15),
                  termometr(300, 70, 80, None))))

# ------------------------------------------------------------------ 24 — murakkablashtirildi
B.asl(24, "murakkablashtirildi", 4, "fzi_059", ["K1", "K6", "K2"], asl_daraja=2,
      integ="Molekulalarning o‘rtacha kinetik energiyasi + elektr maydonida zaryadning tezlanishi (elektrostatika)",
      sabab="Asl savol E = (3/2)kT ga bitta qo‘yish, 2-daraja. Issiqlik harakati energiyasini elektr maydoni bajargan ish bilan taqqoslash — ikki bo‘lim tabiiy bog‘lanadi va «issiqlik energiyasi necha voltga teng» degan fizik tasavvur shakllanadi.",
      fizik="Asl kalit to‘g‘ri edi (7 730 K). Yangi model: eU = (3/2)kT.",
      mat="Yangi javob 38,8 mV; ikkinchi usul — k = R/N_A orqali.",
      savol=("Tinch turgan elektron qanday potensiallar farqini o‘tganda uning kinetik energiyasi 27 °C temperaturadagi gaz "
             "molekulalari ilgarilanma harakatining o‘rtacha kinetik energiyasiga teng bo‘ladi? k = 1,38·10⁻²³ J/K, e = 1,6·10⁻¹⁹ C."),
      ifoda="3*1.38e-23*300/(2*1.6e-19)*1000", birlik="mV",
      xatolar=[("1.38e-23*300/1.6e-19*1000", "o‘rtacha kinetik energiyani kT deb olish (3/2 ni unutish)"),
               ("3*1.38e-23*300/1.6e-19*1000", "3/2 o‘rniga 3 ko‘paytuvchini olish"),
               ("3*1.38e-23*27/(2*1.6e-19)*1000", "temperaturani selsiyda (27) qo‘yish")],
      t2="1.5*8.31*300/(6.02e23*1.6e-19)*1000",
      y=Y("T = 300 K; k = 1,38·10⁻²³ J/K; e = 1,6·10⁻¹⁹ C; elektronning boshlang‘ich tezligi nol.",
          "Potensiallar farqi U.",
          "Elektr maydon elektron ustida eU ish bajaradi — u elektronning kinetik energiyasiga aylanadi. Gaz molekulalari ilgarilanma harakatining o‘rtacha kinetik energiyasi faqat absolyut temperaturaga bog‘liq.",
          "E = (3/2)kT; eU = E ⇒ U = 3kT/(2e).",
          "E = 1,5·1,38·10⁻²³·300 = 6,21·10⁻²¹ J. U = 6,21·10⁻²¹/1,6·10⁻¹⁹ ≈ 0,0388 V = 38,8 mV.",
          "Xona temperaturasida issiqlik harakati energiyasi atigi ~0,04 eV; shuning uchun atomni ionlash (bir necha eV) uchun minglab kelvin kerak."),
      rasm=ch(svg(420, 190,
                  L(110, 40, 110, 150, w=4), L(310, 40, 310, 150, w=4), T(110, 30, "−", fs=18), T(310, 30, "+", fs=18),
                  C(130, 95, 7, fill=U1, rang=U1), T(130, 120, "e", fs=14), A(145, 95, 285, 95, rang=U2, matn="E_k", dy=-10),
                  olcham(110, 170, 310, 170, "U = ?", d=(0, -6)))))

# ------------------------------------------------------------------ 25
B.asl(25, "saqlandi", 4, "fzi_060", ["K1", "K3", "K8"], asl_daraja=4, t2="(-73+273)*32/2",
      fizik="Model to‘g‘ri: v = √(3RT/M), tezliklar teng ⇒ T/M bir xil.",
      mat=f"{TO}: 3 200 K; ikkinchi usul — T(O₂) = T(H₂)·M(O₂)/M(H₂).",
      y=Y("T(H₂) = −73 °C = 200 K; M(H₂) = 2 g/mol; M(O₂) = 32 g/mol.",
          "Kislorodning temperaturasi T(O₂).",
          "O‘rtacha kvadratik tezlik temperatura va molyar massaga bog‘liq; tezliklar teng bo‘lishi uchun T/M nisbati bir xil bo‘lishi kerak.",
          "v = √(3RT/M) ⇒ T₁/M₁ = T₂/M₂.",
          "T(O₂) = 200·32/2 = 3 200 K.",
          "Avval selsiyni kelvinga o‘tkazing; nisbatlarda ildiz faqat tezlikka tegishli — temperaturalar nisbati massalar nisbatiga to‘g‘ridan to‘g‘ri teng."),
      xato={"A": "massalar nisbatini teskari olish: 200·2/32",
            "B": "massalar nisbatining kvadrat ildizini olish: 200·√16",
            "C": "3 200 ni selsiyga o‘tkazib, kelvin deb yozish (3 200 − 273)"})

# ------------------------------------------------------------------ 26
B.asl(26, "saqlandi", 4, "fzi_064", ["K1", "K3", "K8"], asl_daraja=4, t2="(2+1)*(47+273)/(7+273)-1",
      integ="Izoxorik jarayon + manometr ko‘rsatishi (ortiqcha bosim)",
      fizik="Model to‘g‘ri: gaz qonuni absolyut bosim uchun; manometr ortiqcha bosimni ko‘rsatadi.",
      mat=f"{TO}: 2,43 atm; ikkinchi usul — p₂ = 3·320/280 = 3,43 atm, minus 1 atm.",
      y=Y("Manometr ko‘rsatishi Δp₁ = 2 atm, t₁ = 7 °C (280 K); t₂ = 47 °C (320 K); p_atm = 1 atm; V = const.",
          "Manometrning yangi ko‘rsatishi Δp₂.",
          "Shina hajmi o‘zgarmas — izoxorik jarayon. Gaz qonunlariga absolyut bosim qo‘yiladi, manometr esa atmosfera bosimidan ortiqchasini ko‘rsatadi.",
          "p = Δp + p_atm; p₁/T₁ = p₂/T₂.",
          "p₁ = 3 atm; p₂ = 3·320/280 ≈ 3,43 atm; Δp₂ = 3,43 − 1 ≈ 2,43 atm.",
          "Manometr ko‘rsatishini gaz qonuniga to‘g‘ridan to‘g‘ri qo‘yish — eng ko‘p uchraydigan xato; avval absolyut bosimga o‘ting."),
      xato={"B": "ortiqcha bosimni absolyut bosim deb qonunga qo‘yish: 2·320/280",
            "C": "absolyut bosimni manometr ko‘rsatishi deb javob berish",
            "D": "temperaturani selsiyda olib, ortiqcha bosimni qonunga qo‘yish: 2·47/7"},
      rasm=ch(svg(440, 220,
                  C(170, 115, 85, fill="#4A4E63"), C(170, 115, 45, fill="#fff"), C(170, 115, 10, fill=FON),
                  L(250, 85, 300, 70, w=2), manometr(320, 65, r=18, nom=""), T(320, 110, "2 atm", fs=14),
                  T(380, 160, "7 °C → 47 °C", fs=14), T(380, 185, "p_atm = 1 atm", fs=14))))

# ------------------------------------------------------------------ 27
B.asl(27, "saqlandi", 4, "fzi_065", ["K4", "K1", "K2"], asl_daraja=4, t2="300*(2*6)/(1*6)",
      integ="p–V grafigi + holat tenglamasi (fzi_061)",
      fizik="Grafik va javob mos: pastki izoterma pV = 6 (10⁵ Pa·l), yuqorisi pV = 12; T ∝ pV.",
      mat=f"{TO}: 600 K; ikkinchi usul — bir xil V = 2 l da bosimlar nisbati 6/3 = 2.",
      y=Y("Grafik: pastki izoterma (300 K) (1 l; 6·10⁵ Pa), (2 l; 3·10⁵ Pa) …; yuqori izoterma (2 l; 6·10⁵ Pa), (3 l; 4·10⁵ Pa) ….",
          "Yuqori izoterma temperaturasi T.",
          "Izotermada pV = νRT = const; bir xil massali gaz uchun turli izotermalarning pV qiymatlari temperaturalarga proporsional.",
          "T₂/T₁ = (pV)₂/(pV)₁.",
          "Pastki: 2 l·3·10⁵ Pa = 600 J; yuqori: 3 l·4·10⁵ Pa = 1 200 J. T = 300·2 = 600 K. Tekshirish: V = 2 l da bosimlar 6 va 3 (·10⁵ Pa) — nisbat 2.",
          "Grafikdan qiymat olishda panjara tugunlariga aniq tushadigan nuqtalarni tanlang; bir xil V (yoki bir xil p) da taqqoslash eng ishonchli usul."),
      xato={"A": "ikkala izotermani bir xil temperaturali deb o‘ylash",
            "B": "turli hajmdagi nuqtalarning faqat bosimlari nisbatini olish: 300·4/3",
            "C": "turli bosimdagi nuqtalarning faqat hajmlari nisbatini olish: 300·3/2"})

# ------------------------------------------------------------------ 28 — murakkablashtirildi
B.asl(28, "murakkablashtirildi", 4, "fzi_062", ["K4", "K3", "K6"], asl_daraja=3,
      integ="Jadval tahlili + Klapeyron tenglamasi + izojarayonlar ketma-ketligi (fzi_064)",
      sabab="Asl savol Klapeyron tenglamasiga bitta qo‘yish, 3-daraja. Jadval saqlandi; endi o‘tish ikki izojarayonga ajratiladi: avval V₂ ni Klapeyron tenglamasidan topish, so‘ng oraliq holatni izobarik qonun bilan aniqlash kerak.",
      fizik="Asl kalit to‘g‘ri edi (4 l). Yangi model: 1 → oraliq (p = 100 kPa, V = V₂) izobarik, oraliq → 2 izoxorik.",
      mat="Yangi javob 200 K; ikkinchi usul — izoxorik qismdan teskari: T′ = T₂·p₁/p₂ = 400·100/200.",
      savol=("O‘zgarmas massali ideal gazning ikki holati jadvalda berilgan. Gaz 1-holatdan 2-holatga avval izobarik, so‘ng izoxorik "
             "ravishda o‘tkazildi. Oraliq holatdagi temperaturani toping."),
      ifoda="300*(6*100*400/(200*300))/6", birlik="K",
      xatolar=[("300*(100*6/200)/6", "temperatura o‘zgarishini hisobga olmay V₂ = 3 l deb topish"),
               ("400", "oraliq holat temperaturasini oxirgi holat temperaturasiga teng deb olish"),
               ("300*6/4", "izobarik qismda hajmlar nisbatini teskari olish: T′ = T₁·V₁/V₂")],
      t2="400*100/200",
      y=Y("Jadval: 1-holat p₁ = 100 kPa, V₁ = 6 l, T₁ = 300 K; 2-holat p₂ = 200 kPa, V₂ = ?, T₂ = 400 K. O‘tish: izobarik, so‘ng izoxorik.",
          "Oraliq holat temperaturasi T′.",
          "Gaz massasi o‘zgarmas. Izobarik bosqichda bosim p₁ ga teng qoladi va hajm V₂ gacha o‘zgaradi (keyingi izoxorik bosqichda hajm o‘zgarmaydi). Demak avval V₂ ni topish kerak.",
          "p₁V₁/T₁ = p₂V₂/T₂; izobarik qism: V₁/T₁ = V₂/T′.",
          "V₂ = V₁·(p₁/p₂)·(T₂/T₁) = 6·0,5·4/3 = 4 l. T′ = T₁·V₂/V₁ = 300·4/6 = 200 K. Tekshirish: izoxorik qismda p ∝ T: 200·200/100 = 400 K = T₂ ✓.",
          "Ikki bosqichli o‘tishda oraliq holat ikki qonunning «kesishmasi»: bir parametri boshlang‘ich holatdan, ikkinchisi oxirgi holatdan olinadi."))

# ------------------------------------------------------------------ 29 — murakkablashtirildi
B.asl(29, "murakkablashtirildi", 4, "fzi_063", ["K5", "K3", "K8"], asl_daraja=3,
      integ="Gaz massasining o‘zgarishi + izobarik siqilish; tajriba vaziyati",
      sabab="Asl savol m ∝ 1/T ga bitta qo‘yish, 3-daraja. Klassik tajribaga aylantirildi (K5): qizdirilgan kolba suvga to‘ntariladi va soviganda suv kiradi — o‘quvchi ikki bosqichni (havoning chiqishi va qolgan havoning siqilishi) bog‘lashi kerak. Javob va variantlar saqlandi.",
      fizik="Asl kalit to‘g‘ri edi (25 %). Yangi model: 127 °C da kolbada qolgan havo sovishda izobarik siqiladi: V′ = V·300/400; kirgan suv V − V′.",
      mat=f"{TO}: 25 %; ikkinchi usul — 1 − T₂/T₁.",
      savol=("Og‘zi ochiq kolba 127 °C gacha qizdirildi, so‘ng og‘zi pastga qaratilib suvga botirildi va 27 °C gacha sovitildi. "
             "Kolbaga kirgan suv kolba hajmining qancha qismini egallaydi? Atmosfera bosimi o‘zgarmas; suv bug‘ining bosimi, suv "
             "ustunining gidrostatik bosimi va kolbaning kengayishini hisobga olmang."),
      t2="100*(400-300)/400",
      y=Y("t₁ = 127 °C (400 K), t₂ = 27 °C (300 K); p = const; kolba hajmi V.",
          "Kirgan suv hajmining kolba hajmiga nisbati.",
          "Qizdirishda havoning bir qismi kolbadan chiqadi. Og‘zi suvga botirilgach qolgan havo miqdori o‘zgarmaydi; sovishda u o‘zgarmas bosimda (atmosfera bosimi) siqiladi va bo‘shagan joyga suv kiradi.",
          "Izobarik jarayon: V/T = const ⇒ V′ = V·T₂/T₁; kirgan suv ΔV = V − V′.",
          "V′ = V·300/400 = 0,75V. ΔV = 0,25V, ya’ni kolba hajmining 25 % i.",
          "Bu tajriba havo massasining temperaturaga bog‘liqligini ko‘rgazmali isbotlaydi: 127 °C da chiqib ketgan havo ulushi aynan kirgan suv ulushiga teng."),
      xato={"B": "ΔV ni kolba hajmiga emas, sovigan havo hajmiga nisbatan olish: 100/300",
            "C": "kolbada qolgan havo egallagan qismni suv hajmi deb olish",
            "D": "temperaturalarni selsiyda olish: 1 − 27/127"},
      rasm=ch(svg(480, 240,
                  idish(40, 130, 280, 95, suv_h=70),
                  P("M200 200 L200 120 A60 60 0 1 1 240 120 L240 200", fill=GAZ, w=2.5), suv(202, 175, 36, 24, fill="#B8CCEA"),
                  T(220, 70, "havo", fs=14), A(330, 112, 245, 178, rang=U2), T(335, 108, "suv kiradi", fs=14, anc="start", rang=U2),
                  T(300, 40, "127 °C da qizdirilgan,", fs=13, anc="start"), T(300, 62, "so‘ng 27 °C gacha", fs=13, anc="start"), T(300, 84, "soviydi", fs=13, anc="start"))))

# ------------------------------------------------------------------ 30 — murakkablashtirildi
B.asl(30, "murakkablashtirildi", 4, "fzi_057", ["K3", "K6", "K2", "K8"], asl_daraja=1,
      integ="Molekulalar soni + ideal gaz holat tenglamasi (fzi_061) + aralashma tarkibi; biologik vaziyat",
      sabab="Asl savol bitta bo‘lish (m₀ = M/N_A), 1-daraja. Hayotiy vaziyat: nafas chiqarishdagi CO₂ molekulalari soni — hajmiy ulush, holat tenglamasi va Avogadro soni birlashadi; keraksiz ma’lumot (havo molyar massasi) tanlash ko‘nikmasini tekshiradi.",
      fizik="Asl kalit to‘g‘ri edi (7,31·10⁻²⁶ kg). Yangi model: hajmiy ulush = modda miqdori ulushi (bir xil p va T da); N = 0,04·pV/(kT).",
      mat="Yangi javob 4,67·10²⁰ ta; ikkinchi usul — N = 0,04·pV/(kT).",
      savol=("Odam bir nafas chiqarganda 0,5 l havo chiqaradi; unda karbonat angidridning (CO₂) hajmiy ulushi 4 %. Chiqarilgan havo "
             "temperaturasi 37 °C, bosimi 10⁵ Pa. Bir nafasda nechta CO₂ molekulasi chiqariladi? R = 8,31 J/(mol·K), "
             "N_A = 6,02·10²³ mol⁻¹, havoning molyar massasi 29 g/mol."),
      ifoda="1e5*0.5e-3*0.04/(8.31*310)*6.02e23", birlik="ta",
      xatolar=[("1e5*0.5e-3/(8.31*310)*6.02e23", "hajmiy ulushni (4 %) unutib, barcha molekulalarni sanash"),
               ("1e5*0.5e-3*0.04/(8.31*37)*6.02e23", "temperaturani selsiyda (37) qo‘yish"),
               ("1e5*0.5e-3*0.029/(8.31*310)*0.04/0.044*6.02e23", "hajmiy ulushni massa ulushi deb, havo massasining 4 % ini CO₂ massasi deb olish")],
      t2="0.04*1e5*0.5e-3/(1.38e-23*310)",
      y=Y("V = 0,5 l = 5·10⁻⁴ m³; CO₂ ning hajmiy ulushi 4 %; T = 310 K; p = 10⁵ Pa; N_A = 6,02·10²³ mol⁻¹.",
          "CO₂ molekulalari soni N.",
          "Bir xil bosim va temperaturada gazlar aralashmasidagi hajmiy ulush modda miqdori (molekulalar soni) ulushiga teng. Chiqarilgan havo ideal gaz.",
          "ν_havo = pV/(RT); ν(CO₂) = 0,04·ν_havo; N = ν(CO₂)·N_A.",
          "ν_havo = 10⁵·5·10⁻⁴/(8,31·310) ≈ 1,94·10⁻² mol; ν(CO₂) ≈ 7,76·10⁻⁴ mol; N ≈ 7,76·10⁻⁴·6,02·10²³ ≈ 4,67·10²⁰ ta.",
          "Havoning molyar massasi kerak emas — bu ataylab berilgan ortiqcha ma’lumot. Hajmiy ulushni massa ulushi bilan adashtirmang: CO₂ havodan og‘ir, ularning qiymatlari farq qiladi."),
      rasm=ch(svg(440, 200,
                  P("M150 100 C150 40 290 40 290 100 C290 160 150 160 150 100 Z", fill=GAZ),
                  R(110, 92, 40, 16, fill=FON), A(70, 100, 108, 100, rang=U2), T(60, 80, "nafas", fs=14),
                  T(220, 92, "V = 0,5 l", fs=14), T(220, 116, "CO₂: 4 %", fs=14),
                  T(340, 80, "37 °C", fs=14, anc="start"), T(340, 105, "10⁵ Pa", fs=14, anc="start"), T(340, 130, "N(CO₂) = ?", fs=14, anc="start"))))

# ================================================================== yangi savollar (qamrov)
B.yangi(("Silindrdagi suv bug‘i 100 °C da porshen bilan sekin (izotermik) siqildi; bug‘ bosimining hajmga bog‘liqlik grafigi "
         "berilgan. Hajm 1 l ga yetgan paytgacha qancha suv kondensatlangan? Bug‘ni ideal gaz deb hisoblang, hosil bo‘lgan "
         "suyuqlik hajmini hisobga olmang; M = 18 g/mol, R = 8,31 J/(mol·K)."),
        "fzi_066", ["K4", "K3", "K6", "K8"], daraja=5, ifoda="1e5*3e-3/(8.31*373)*18*(1-1/3)", birlik="g",
        xatolar=[("1e5*3e-3/(8.31*373)*18", "to‘yinish boshlangan paytdagi bug‘ning hammasi kondensatlanadi deb olish"),
                 ("1e5*1e-3/(8.31*373)*18", "silindrda qolgan to‘yingan bug‘ massasini javob deb olish"),
                 ("1e5*3e-3/(8.31*100)*18*(2/3)", "temperaturani selsiyda (100) qo‘yish")],
        t2="1e5*(3e-3-1e-3)*18/(8.31*373)",
        integ="To‘yingan bug‘ + grafik tahlil (fzi_065) + holat tenglamasi (fzi_061)",
        sabab="fzi_066 (to‘yingan bug‘) faqat bitta sifat savolda (11) tekshirilgan; to‘yingan bug‘ izotermasining grafigi (K4) va kondensatlanish miqdori yo‘q edi.",
        y=Y("Grafikdan: 6 l dan 3 l gacha bosim 50 kPa dan 100 kPa gacha giperbola bo‘yicha ortadi; 3 l dan 1 l gacha bosim 100 kPa da o‘zgarmaydi. T = 373 K.",
            "1 l gacha siqilganda kondensatlangan suv massasi Δm.",
            "Gorizontal qism — to‘yingan bug‘: bosim hajmga bog‘liq emas, siqishda bug‘ kondensatlanadi. To‘yinish V = 3 l da boshlanadi. Har qanday paytda bug‘ massasi holat tenglamasidan topiladi.",
            "m = pVM/(RT); Δm = p_t(V₁ − V₂)M/(RT).",
            "V = 3 l da bug‘ massasi m₁ = 10⁵·3·10⁻³·18/(8,31·373) ≈ 1,74 g; V = 1 l da m₂ ≈ 0,58 g. Δm = 1,74 − 0,58 ≈ 1,16 g.",
            "To‘yingan bug‘ izotermasidagi gorizontal qism — kondensatsiya jarayoni: siqish ishi bug‘ni suyuqlikka aylantirishga sarflanadi, bosim esa o‘zgarmaydi. 100 °C da to‘yingan bug‘ bosimi atmosfera bosimiga teng — suv shu temperaturada qaynashining sababi."),
        rasm={"tur": "grafik", "x": "V, l", "y": "p, kPa", "x_min": 0, "x_max": 7, "y_min": 0, "y_max": 120, "qadam_x": 1,
              "qadam_y": 20, "chiziqlar": [{"nuqtalar": [[round(6 - 0.25 * i, 2), round(300 / (6 - 0.25 * i), 2)] for i in range(13)]
                                           + [[1, 100]], "nom": "100 °C"}]})

B.yangi(("Molekula o‘lchamini baholash tajribasida 1 ml olein kislotasi spirtda eritilib, eritma hajmi 500 ml ga yetkazildi. "
         "Pipetkadan 1 ml eritma 50 tomchi bo‘lib tomadi. Suv sirtiga bitta tomchi tomizilganda spirt suvda eriydi, kislota esa "
         "diametri 16 sm bo‘lgan doiraviy bir molekula qalinlikdagi parda hosil qiladi. Olein kislotasi molekulasining o‘lchamini baholang."),
        "fzi_057", ["K5", "K3", "K2"], daraja=4, ifoda="1e-6/50/500/(pi*0.08**2)", birlik="m",
        xatolar=[("1e-6/50/500/(pi*0.16**2)", "dog‘ diametrini radius deb olish (yuza 4 marta katta)"),
                 ("1e-6/500/(pi*0.08**2)", "bitta tomchi emas, 1 ml eritmadagi kislotani olish (50 ga bo‘lmaslik)"),
                 ("1e-6/50/(pi*0.08**2)", "eritma suyultirilganini hisobga olmaslik (500 ga bo‘lmaslik)")],
        t2="4e-11/(pi*0.16**2/4)",
        integ="Modda tuzilishi + eksperimental baholash (Releyning moy pardasi tajribasi)",
        sabab="Molekula o‘lchamini tajribada baholash (K5) va fzi_057 da eksperimental savol asl to‘plamda yo‘q edi.",
        y=Y("Kislota eritmada 1 : 500 nisbatda; 1 ml eritma = 50 tomchi; parda diametri D = 16 sm.",
            "Molekula o‘lchami d (parda qalinligi).",
            "Kislota suv sirtida bir molekula qalinlikdagi parda hosil qiladi: parda hajmi tomchidagi kislota hajmiga teng, qalinligi — molekula o‘lchami.",
            "V = (1 ml/50)·(1/500); S = πD²/4; d = V/S.",
            "V = (10⁻⁶/50)/500 = 4·10⁻¹¹ m³. S = π·0,08² ≈ 2,01·10⁻² m². d = 4·10⁻¹¹/2,01·10⁻² ≈ 2·10⁻⁹ m.",
            "Juda kichik hajmni o‘lchash uchun suyultirish va tomchilarga bo‘lish qo‘llanadi; natijaning tartibi (nanometrlar) molekula o‘lchami haqida ishonchli baho beradi."),
        rasm=ch(svg(460, 220,
                    R(50, 120, 360, 70, fill="#DCE6F7"), f"<ellipse cx='230' cy='150' rx='95' ry='18' fill='#F6E7C1' stroke='{U2}' stroke-width='2'/>",
                    olcham(135, 200, 325, 200, "D = 16 sm", d=(0, 16)), R(224, 30, 12, 60, fill="#fff"), C(230, 22, 10, fill=FON),
                    tomchi(230, 104, r=5), T(260, 60, "1 tomchi (1 ml = 50 tomchi)", anc="start", fs=13),
                    T(60, 40, "eritma 1 : 500", anc="start", fs=14), T(230, 155, "parda", fs=13))))

B.yangi(("Azot molekulalari (M = 28 g/mol) dastasi tekis devorga devor normaliga 60° burchak ostida 500 m/s tezlik bilan uchib "
         "kelib, elastik qaytadi. Dastadagi barcha molekulalar bir xil tezlik bilan parallel harakatlanadi, ularning konsentratsiyasi "
         "2·10¹⁹ m⁻³. Dasta devorga qanday bosim beradi? N_A = 6,02·10²³ mol⁻¹."),
        "fzi_058", ["K1", "K3", "K7", "K8"], daraja=5, ifoda="2*2e19*0.028/6.02e23*500**2*cos(radians(60))**2", birlik="Pa",
        xatolar=[("2*2e19*0.028/6.02e23*500**2*cos(radians(60))", "cos α ni bir marta olish — urilishlar soni ham burchakka bog‘liqligini unutish"),
                 ("2e19*0.028/6.02e23*500**2*cos(radians(60))**2", "urilishni noelastik deb, impuls o‘zgarishida 2 ni unutish"),
                 ("2*2e19*0.028/6.02e23*500**2", "dasta devorga tik tushadi deb, burchakni hisobga olmaslik")],
        t2="2*2e19*4.6512e-26*(500*0.5)**2",
        integ="MKN asosiy tenglamasini keltirib chiqarish g‘oyasi + impuls o‘zgarishi (saqlanish qonunlari)",
        sabab="fzi_058 (MKN asosiy tenglamasi) faqat bitta formulaga qo‘yish savoli bilan tekshirilgan; bosimning molekulyar mexanizmi (impuls uzatish) savoli yo‘q edi.",
        y=Y("M = 0,028 kg/mol; v = 500 m/s; α = 60° (normalga); n = 2·10¹⁹ m⁻³; urilish elastik.",
            "Dastaning devorga bosimi p.",
            "Bosim — devorga vaqt birligida yuza birligiga uzatilgan impuls. Elastik urilishda tezlikning faqat normal tashkil etuvchisi ishorasini o‘zgartiradi.",
            "m₀ = M/N_A; bitta urilishda Δp₁ = 2m₀v cos α; 1 s da 1 m² ga urilishlar soni n·v cos α; p = 2nm₀v²cos²α.",
            "m₀ = 0,028/6,02·10²³ ≈ 4,65·10⁻²⁶ kg. p = 2·2·10¹⁹·4,65·10⁻²⁶·500²·0,25 ≈ 0,116 Pa.",
            "cos α ikki marta kiradi: bir marta har bir urilishdagi impuls o‘zgarishida, bir marta urilishlar chastotasida. Barcha yo‘nalishlar bo‘yicha o‘rtalashtirilsa, aynan shu mulohazadan p = ⅓nm₀v̄² kelib chiqadi."),
        rasm=ch(svg(460, 260,
                    devor(340, 20, 240, chap=False), nuqtali(190, 150, 336, 150),
                    *[A(290, y, 338, y + 84, rang=U1) for y in (26, 66, 106)],
                    A(340, 150, 292, 234, rang=U2, dash="6 4"), yoy(340, 150, 40, 120, 180, rang=U2, nom="60°", nr=58),
                    T(270, 30, "v = 500 m/s", fs=14, anc="end"), T(40, 230, "n = 2·10¹⁹ m⁻³", fs=14, anc="start"),
                    T(215, 170, "normal", fs=13, rang=KUL))))

B.yoz()
