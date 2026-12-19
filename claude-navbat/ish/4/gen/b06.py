# -*- coding: utf-8 -*-
"""6-bo‘lim. TEBRANISH VA TO‘LQINLAR — audit, takomillashtirish va chizmalar."""
from k import *

B = Bolim(6)
TO = "Tekshiruv ifodasi qayta hisoblandi"
KUL = "#8A8FB0"


# ================================================================== bo‘lim uchun yordamchi chizma funksiyalari
def blok(x, y, w=50, h=40, nom="m", rang=U1):
    """To‘g‘ri to‘rtburchak yuk (chap-yuqori burchak)."""
    return R(x, y, w, h, rang=rang) + (T(x + w / 2, y + h / 2 + 5, nom, rang=rang, fs=14) if nom else "")


def mayatnik(x0, y0, Ln, gr, r=9, rang=U1, dash=None):
    """Osilish nuqtasi (x0,y0), uzunlik Ln, tikdan og‘ish gr (gradus, + o‘ngga)."""
    x = x0 + Ln * math.sin(math.radians(gr)); y = y0 + Ln * math.cos(math.radians(gr))
    return L(x0, y0, x, y, w=1.6, dash=dash) + C(x, y, r, rang=rang, fill=rang if not dash else "#fff")


def sinus(x0, y0, uz, lam, amp, faza=0.0, rang=U1, w=2, dash=None, ishora=-1):
    pts = []
    n = max(int(uz / 3), 2)
    for i in range(n + 1):
        x = x0 + uz * i / n
        pts.append((x, y0 + ishora * amp * math.sin(2 * math.pi * (x - x0) / lam + faza)))
    return PL(pts, rang=rang, w=w, dash=dash)


def karnay(x, y, s=1.0):
    """O‘ngga qaragan karnay (markazi x, y)."""
    return (R(x - 14 * s, y - 9 * s, 12 * s, 18 * s, fill=S)
            + PG([(x - 2 * s, y - 9 * s), (x + 14 * s, y - 20 * s), (x + 14 * s, y + 20 * s), (x - 2 * s, y + 9 * s)], fill="#fff"))


def mikrofon(x, y):
    return C(x, y, 7, fill=FON) + L(x, y + 7, x, y + 30, w=2)


def odam(x, y, rang=S):
    """Tik turgan odam; y — oyoq ostidagi nuqta."""
    return (C(x, y - 62, 8, rang=rang) + L(x, y - 54, x, y - 24, rang=rang) + L(x, y - 24, x - 9, y, rang=rang)
            + L(x, y - 24, x + 9, y, rang=rang) + L(x - 12, y - 44, x + 12, y - 44, rang=rang))


def qoya(x, y1, y2, chap=True, w=26):
    """Tik qoya (shtrixlangan)."""
    return devor(x, y1, y2, w=w, chap=chap)


def mashina(x, y, rang=U1):
    """Yengil avtomobil; x — chap uchi, y — yer sathi."""
    return (P(f"M{x} {y - 14} L{x} {y - 34} L{x + 22} {y - 34} L{x + 34} {y - 52} L{x + 74} {y - 52} L{x + 88} {y - 34} "
              f"L{x + 110} {y - 34} L{x + 110} {y - 14} Z", rang=rang, fill="#fff")
            + C(x + 24, y - 10, 10) + C(x + 86, y - 10, 10))


def gor_mayatnik(*qosh, W=460, H=170):
    """Silliq gorizontal sirtdagi prujinali mayatnik: devor, prujina, yuk, O va ±A belgilari."""
    return svg(W, H, devor(50, 40, 112), prujina(50, 85, 200, 85, n=10), blok(200, 64, 44, 42, "m"), zamin(40, 330, 106),
               L(110, 140, 340, 140, w=1.2), *[L(x, 135, x, 145, w=1.2) for x in (132, 222, 312)],
               T(132, 162, "−A", fs=14), T(222, 162, "0", fs=14), T(312, 162, "A", fs=14), nuqtali(222, 108, 222, 135),
               *qosh)


# ------------------------------------------------------------------ 1 — murakkablashtirildi
B.asl(1, "murakkablashtirildi", 5, "fzi_050", ["K1", "K3", "K6", "K7"], asl_daraja=3,
      integ="Elastiklik kuchi (fzi_020): bikrlikning prujina uzunligiga bog‘liqligi + prujinalarni ulash",
      sabab="Asl savol (teng ikkiga kesish, parallel ulash) 3-daraja: ikki tayyor qoidani ketma-ket qo‘llash. Prujina teng bo‘lmagan qismlarga kesilib, yuk ular orasiga joylandi — o‘quvchi har bo‘lak bikrligini mustaqil topishi va ulash turini kuchlar orqali aniqlashi kerak.",
      fizik="Asl javob (0,5 s) to‘g‘ri edi; asl C (1 s) va D (2 s) variantlari izohda asoslanmagan. Yangi model: kᵢ = k·l/lᵢ, yuk ikki prujina orasida — kuchlar bir tomonga, k = k₁ + k₂.",
      mat="Yangi javob 0,433 s Python bilan ikki usulda: T = T₀√(k/(k₁ + k₂)) va T = 2π√(m/k_u) (m/k = 1/(4π²)).",
      savol=("Silliq gorizontal sirtda prujinaga mahkamlangan yuk 1 s davr bilan tebranadi. Prujina uzunliklari 1 : 3 "
             "nisbatda bo‘lgan ikki bo‘lakka kesildi. Shu yuk bo‘laklar orasiga mahkamlanib, bo‘laklarning ikkinchi uchlari "
             "qarama-qarshi devorlarga mahkamlandi; muvozanatda ikkala bo‘lak deformatsiyalanmagan. Yangi tebranish davrini toping."),
      ifoda="1*sqrt(3/16)", birlik="s",
      xatolar=[("1/2", "prujinani teng ikkiga kesilgan deb olish: 2k + 2k = 4k"),
               ("1*sqrt((1/4+3/4)/1)", "bo‘lak bikrligini uzunligiga to‘g‘ri proporsional deb olish: k/4 + 3k/4 = k"),
               ("1*sqrt(16/3)", "davrni bikrlikning kvadrat ildiziga to‘g‘ri proporsional deb olish")],
      t2="2*pi*sqrt((1/(4*pi**2))/(4+4/3))",
      y=Y("Dastlabki davr T₀ = 1 s (bikrlik k, yuk m); bo‘laklar uzunligi l₁ = l/4, l₂ = 3l/4; yuk ular orasida, uchlari devorlarda.",
          "Yangi tebranish davri T.",
          "Bir xil o‘ramli prujinaning bikrligi uning uzunligiga teskari proporsional: kalta bo‘lak qattiqroq. Yuk x ga siljiganda bir bo‘lak cho‘ziladi, ikkinchisi siqiladi va ikkala elastiklik kuchi muvozanat tomonga yo‘naladi — bikrliklar qo‘shiladi.",
          "kᵢ = k·l/lᵢ; F = −(k₁ + k₂)x; T = 2π√(m/k) ⇒ T = T₀√(k/(k₁ + k₂)).",
          "k₁ = 4k, k₂ = 4k/3; k₁ + k₂ = 16k/3. T = 1·√(3/16) ≈ 0,433 s. Tekshirish: m/k = T₀²/(4π²), T = 2π√(m/(16k/3)) ≈ 0,433 s.",
          "Prujinalar «parallel» yoki «ketma-ket» ekanini rasmdan emas, kuchlardan aniqlang: bir siljishda ikkala kuch qo‘shilsa — bikrliklar qo‘shiladi. Chegaraviy tekshiruv: bo‘laklar teng bo‘lsa k_u = 4k, T = T₀/2."),
      rasm=ch(svg(480, 240,
                  devor(50, 30, 92), prujina(50, 62, 260, 62, n=12), blok(260, 42, 48, 40, "m"), zamin(40, 330, 82),
                  T(400, 67, "T₀ = 1 s", fs=15), olcham(50, 20, 260, 20, "l", d=(0, -4)),
                  devor(50, 140, 202), prujina(50, 172, 102, 172, n=5), blok(102, 152, 48, 40, "m"),
                  prujina(150, 172, 308, 172, n=12), devor(308, 140, 202, chap=False), zamin(40, 308, 192),
                  olcham(50, 222, 102, 222, "l/4", d=(0, -6)), olcham(150, 222, 308, 222, "3l/4", d=(0, -6)),
                  T(400, 177, "T = ?", fs=15))))

# ------------------------------------------------------------------ 2 — murakkablashtirildi
B.asl(2, "murakkablashtirildi", 5, "fzi_051", ["K1", "K3", "K6", "K8"], asl_daraja=3,
      integ="Vaznsizlik va o‘ta yuklanish (fzi_022) + prujinali mayatnik (fzi_050)",
      sabab="Asl savol bitta formulaga g − a ni qo‘yishdan iborat (3-daraja). Yangi shartda tezlanish yo‘nalishi «yashirin» (yuqoriga harakat, lekin tormozlanish) va ikki xil mayatnik solishtiriladi: biri g ga bog‘liq, ikkinchisi yo‘q.",
      fizik="Asl kalit (2,22 s) to‘g‘ri edi; asl D (4,44 s = 2π√(L/a)) asoslanmagan edi. Yangi model: lift sistemasida g_s = g − a (a pastga), prujinali mayatnik davri g ga bog‘liq emas.",
      mat="Yangi javob √(10/8) ≈ 1,12 Python bilan tekshirildi; ikkinchi usul — ikkala davrni L = 1 m, m/k = L/g bilan alohida hisoblab bo‘lish.",
      savol=("Tinch turgan liftda matematik mayatnik va prujinali mayatnik bir xil davr bilan tebranadi. Lift yuqoriga "
             "ko‘tarilib borayotib, 2 m/s² tezlanish bilan tormozlanmoqda. Shu vaqtda matematik mayatnik davrining prujinali "
             "mayatnik davriga nisbati qancha? g = 10 m/s²."),
      ifoda="sqrt(10/(10-2))", birlik="",
      xatolar=[("sqrt(10/(10+2))", "lift yuqoriga harakatlanayotgani uchun tezlanish ham yuqoriga deb olish: g + a"),
               ("10/(10-2)", "davrning g ga bog‘liqligida kvadrat ildizni unutish"),
               ("1", "ikkala mayatnik davri bir xil o‘zgaradi (yoki umuman o‘zgarmaydi) deb o‘ylash")],
      t2="(2*pi*sqrt(1/8))/(2*pi*sqrt(1/10))",
      y=Y("Lift tinch turganda T_mat = T_pr; lift yuqoriga harakatlanib, a = 2 m/s² tezlanish bilan tormozlanadi; g = 10 m/s².",
          "T_mat/T_pr nisbati.",
          "Tormozlanayotgan, yuqoriga harakatlanayotgan liftning tezlanishi pastga yo‘nalgan. Lift sistemasida jismlarga samarali «og‘irlik» g_s = g − a ta’sir qiladi. Matematik mayatnik davri g_s ga bog‘liq, prujinali mayatnik davri esa faqat m va k ga bog‘liq (og‘irlik kuchi faqat muvozanat holatini suradi).",
          "T_mat = 2π√(L/g_s); T_pr = 2π√(m/k) = const; tinch liftda 2π√(L/g) = 2π√(m/k).",
          "g_s = 10 − 2 = 8 m/s². T_mat/T_pr = √(L/g_s)/√(L/g) = √(g/g_s) = √(10/8) ≈ 1,12. Tekshirish: L = 1 m deb olsak, T_mat = 2π√(1/8) ≈ 2,22 s, T_pr = 2π√(1/10) ≈ 1,99 s, nisbat 1,12.",
          "Tezlanish yo‘nalishini tezlik yo‘nalishidan emas, tezlik qanday o‘zgarayotganidan aniqlang. Chegaraviy holat: lift erkin tushsa (a = g), matematik mayatnik tebranmaydi, prujinali mayatnik esa avvalgidek tebranadi."),
      rasm=ch(svg(420, 260,
                  R(70, 20, 200, 220, fill=FON), L(70, 20, 270, 20, w=4),
                  mayatnik(125, 20, 120, 14), nuqtali(125, 20, 125, 150),
                  prujina(220, 20, 220, 132, n=9), blok(200, 132, 40, 30, "m"),
                  T(125, 200, "L", fs=14), T(220, 200, "k", fs=14),
                  A(325, 140, 325, 60, rang=U1, matn="v", dx=12, dy=12, anc="start"),
                  A(370, 80, 370, 160, rang=U2), T(370, 186, "a = 2 m/s²", fs=13))))

# ------------------------------------------------------------------ 3
B.asl(3, "saqlandi", 4, "fzi_051", ["K1", "K3", "K6"], asl_daraja=4, t2="2*pi*sqrt(1/hypot(10,5))",
      integ="Nyutonning ikkinchi qonuni (fzi_016): noinersial sanoq sistemasida samarali tezlanish",
      fizik="Model to‘g‘ri: avtomobil sistemasida g⃗_s = g⃗ − a⃗, tashkil etuvchilar perpendikulyar; muvozanat holati tikdan arctg(a/g) ≈ 26,6° ga og‘adi.",
      mat=f"{TO}: 1,88 s; ikkinchi usul — g_s = g/cos α, tg α = 0,5.",
      y=Y("L = 1 m, avtomobil tezlanishi a = 5 m/s² (gorizontal), g = 10 m/s².",
          "Kichik tebranishlar davri T.",
          "Avtomobilga bog‘langan sanoq sistemasida mayatnikka og‘irlik kuchidan tashqari inersiya kuchi −ma⃗ ham ta’sir qiladi. Ular birgalikda samarali tezlanish hosil qiladi; mayatnik shu yo‘nalish atrofida tebranadi.",
          "g_s = √(g² + a²); T = 2π√(L/g_s).",
          "g_s = √(100 + 25) ≈ 11,18 m/s²; T = 2π√(1/11,18) ≈ 1,88 s.",
          "Noinersial sistemada «samarali g» vektor kattalik: tezlanishlarni modul bo‘yicha qo‘shish yoki ayirish faqat ular bir to‘g‘ri chiziqda bo‘lganda to‘g‘ri."),
      xato={"A": "tezlanishlarni arifmetik qo‘shish: g + a = 15 m/s²",
            "C": "avtomobil tezlanishini hisobga olmaslik: T = 2π√(L/g)",
            "D": "tezlanishlarni ayirish: g − a = 5 m/s² — vektorlar perpendikulyarligini unutish"},
      rasm=ch(svg(460, 220,
                  R(80, 55, 260, 105, rx=10, fill=FON), C(135, 168, 18), C(290, 168, 18), zamin(30, 440, 186),
                  L(210, 55, 210, 62, w=3), mayatnik(210, 62, 80, -22), nuqtali(210, 62, 210, 150),
                  T(232, 110, "L = 1 m", anc="start", fs=14),
                  A(360, 30, 430, 30, rang=U2, matn="a = 5 m/s²", dx=-35, dy=22))))

# ------------------------------------------------------------------ 4 — murakkablashtirildi
B.asl(4, "murakkablashtirildi", 4, "fzi_052", ["K1", "K3", "K2"], asl_daraja=3,
      integ="Garmonik tebranish tenglamasi + tebranish energiyasi (fzi_053)",
      sabab="Asl savol (muvozanatdan A/2 gacha vaqt) 3-daraja — tayyor T/12 natijasi. Yangi shartda avval energiyalar tengligidan koordinata topiladi (x = A/√2), keyin tenglama orqali vaqt.",
      fizik="Asl javob (T/12 = 0,2 s) to‘g‘ri edi; asl B (0,4 s) izohda asoslanmagan. Yangi model: E_k = E_p ⇔ E_p = E/2 ⇔ x = A/√2; x = A sin ωt.",
      mat="Yangi javob T/8 = 0,3 s Python bilan; ikkinchi usul — v = v_max cos ωt = v_max/√2.",
      savol=("Prujinali mayatnik 2,4 s davr bilan garmonik tebranmoqda. Yuk muvozanat holatidan o‘tgan paytdan boshlab eng "
             "kamida qancha vaqt o‘tgach uning kinetik energiyasi prujinaning potensial energiyasiga teng bo‘ladi?"),
      ifoda="2.4*asin(1/sqrt(2))/(2*pi)", birlik="s",
      xatolar=[("2.4/12", "energiyalar teng bo‘lgan nuqtani x = A/2 deb olish (energiyani siljishga chiziqli bog‘lash)"),
               ("2.4/6", "kinetik energiya yarmiga kamayganda tezlik ham yarmiga kamayadi deb olish: v = v_max/2"),
               ("2.4/16", "energiya tebranishlari davri T/2 ekanini eslab, T/8 ni yana ikkiga bo‘lish")],
      t2="2.4*acos(1/sqrt(2))/(2*pi)",
      y=Y("Davr T = 2,4 s; boshlang‘ich payt — yuk muvozanat holatidan o‘tmoqda.",
          "E_k = E_p bo‘ladigan eng kichik vaqt t.",
          "Garmonik tebranishda to‘liq energiya o‘zgarmas: E = kA²/2 = E_k + E_p. Muvozanatdan boshlansa x = A sin ωt.",
          "E_p = kx²/2 = E/2 ⇒ x = A/√2; sin ωt = 1/√2; ω = 2π/T.",
          "ωt = π/4 ⇒ t = T/8 = 2,4/8 = 0,3 s. Tekshirish: v = v_max cos ωt = v_max/√2, E_k = E/2 ✓.",
          "Energiya siljishning kvadratiga bog‘liq: E_k = E_p nuqta A/2 da emas, A/√2 ≈ 0,71A da. Jism muvozanat yaqinida tez harakatlangani uchun bu nuqtaga chorak davrning yarmida yetadi."),
      rasm=ch(gor_mayatnik(T(400, 60, "T = 2,4 s", fs=15), A(250, 50, 300, 50, rang=U2, matn="v", dx=10, dy=5, anc="start"))))

# ------------------------------------------------------------------ 5 — murakkablashtirildi
B.asl(5, "murakkablashtirildi", 5, "fzi_049", ["K1", "K3", "K7", "K8"], asl_daraja=2,
      integ="Garmonik tebranish tenglamasi (fzi_052) + yo‘l va ko‘chish (kinematika)",
      sabab="Asl savol (bir davrdagi o‘rtacha tezlik = 4A/T) 2-daraja. Yangi shartda T/3 oralig‘ida jism chetki nuqtadan qaytadi — yo‘lni ko‘chishdan farqlab, burilish nuqtasi bo‘yicha hisoblash kerak. Asl A varianti (0,1 sm/s) hech qanday xatodan kelib chiqmasdi.",
      fizik="Asl javob (40 sm/s) to‘g‘ri edi. Yangi model: x = A sin ωt, ωt: 0 → 2π/3; jism t = T/4 da x = A da to‘xtab, orqaga qaytadi.",
      mat="Yangi javob 34,0 sm/s Python bilan; ikkinchi usul — yo‘l = A + (A − A sin 120°) = 5,67 sm, vaqt 0,5/3 s.",
      savol=("Prujinali mayatnik yuki 5 sm amplituda va 0,5 s davr bilan garmonik tebranmoqda. Yuk muvozanat holatidan "
             "o‘tgan paytdan boshlab davrning uchdan bir qismiga teng vaqt ichida yo‘l bo‘yicha o‘rtacha tezligini toping."),
      ifoda="(5+(5-5*sin(2*pi/3)))/(0.5/3)", birlik="sm/s",
      xatolar=[("5*sin(2*pi/3)/(0.5/3)", "yo‘l o‘rniga ko‘chishni olish — chetki nuqtadan qaytishni hisobga olmaslik"),
               ("4*5/0.5", "butun davr bo‘yicha o‘rtacha tezlikni (4A/T) har qanday oraliqqa qo‘llash"),
               ("2*pi*5/0.5", "eng katta tezlik v_max = ωA ni o‘rtacha tezlik deb olish")],
      t2="(2*5-5*sqrt(3)/2)*3/0.5",
      y=Y("A = 5 sm, T = 0,5 s, t = T/3; boshlang‘ich payt — yuk muvozanatdan o‘tmoqda.",
          "t vaqt ichidagi yo‘l bo‘yicha o‘rtacha tezlik.",
          "x = A sin ωt. T/3 ichida faza 0 dan 2π/3 gacha o‘zgaradi: jism T/4 da chetki nuqtaga (x = A) yetib, to‘xtaydi va orqaga qaytadi. Yo‘l ikki qismdan iborat.",
          "s = A + (A − A sin(2π/3)); v̄ = s/t.",
          "Oxirgi koordinata x = 5·sin 120° ≈ 4,33 sm. Yo‘l s = 5 + (5 − 4,33) ≈ 5,67 sm; t = 0,5/3 ≈ 0,167 s; v̄ ≈ 34 sm/s.",
          "O‘rtacha tezlik 4A/T faqat butun davr (yoki yarim davr) uchun to‘g‘ri; boshqa oraliqlarda yo‘lni tenglama orqali, burilish nuqtalarini alohida hisobga olib toping."),
      rasm=ch(gor_mayatnik(T(400, 50, "A = 5 sm", fs=15), T(400, 75, "T = 0,5 s", fs=15),
                           A(250, 50, 300, 50, rang=U2, matn="v", dx=10, dy=5, anc="start"))))

# ------------------------------------------------------------------ 6 — murakkablashtirildi
B.asl(6, "murakkablashtirildi", 5, "fzi_053", ["K1", "K3", "K7"], asl_daraja=3,
      integ="Tebranish energiyasi + garmonik tenglama (fzi_052) + prujinali mayatnik davri (fzi_050)",
      sabab="Asl savol (E_k = 3E_p bo‘ladigan nuqta) 3-daraja. Yangi shartda shu nuqtadan foydalanib, bir davrda shart bajariladigan umumiy vaqt so‘raladi — energiya, koordinata va vaqt bog‘lanadi. Asl A varianti (3,33 sm) tipik xatodan kelib chiqmasdi.",
      fizik="Asl javob (x = A/2 = 5 sm) to‘g‘ri edi. Yangi model: E_k ≥ 3E_p ⇔ |x| ≤ A/2 ⇔ |sin ωt| ≤ 1/2; bir davrda bu davrning 1/3 qismi.",
      mat="Yangi javob T/3 ≈ 0,209 s Python bilan; ikkinchi usul — har o‘tishda |x| ≤ A/2 oralig‘i 2·T/12 = T/6, davrda ikki o‘tish.",
      savol=("Bikrligi 100 N/m bo‘lgan prujinaga mahkamlangan 1 kg massali yuk silliq gorizontal sirtda 10 sm amplituda "
             "bilan tebranmoqda. Bir davr davomida jami qancha vaqt yukning kinetik energiyasi prujinaning potensial energiyasidan "
             "kamida 3 marta katta bo‘ladi?"),
      ifoda="2*pi*sqrt(1/100)/3", birlik="s",
      xatolar=[("2*pi*sqrt(1/100)/6", "davrdagi ikki o‘tishdan faqat bittasini hisoblash"),
               ("2*pi*sqrt(1/100)/2", "chegarani energiyalar teng bo‘lgan nuqta (x = A/√2) deb olish"),
               ("2*pi*sqrt(1/100)*2/3", "teskari shart vaqtini hisoblash: |x| ≥ A/2 bo‘lgan qism")],
      t2="4*asin(0.5)/sqrt(100/1)",
      y=Y("k = 100 N/m, m = 1 kg, A = 10 sm.",
          "Bir davrda E_k ≥ 3E_p bo‘ladigan umumiy vaqt.",
          "E = E_k + E_p = kA²/2. E_k ≥ 3E_p sharti E_p ≤ E/4 ga teng, ya’ni kx²/2 ≤ kA²/8, |x| ≤ A/2. Endi garmonik tenglama yordamida yuk bu oraliqda qancha vaqt bo‘lishini topamiz.",
          "T = 2π√(m/k); x = A sin ωt; |sin ωt| ≤ 1/2 ⇔ ωt ∈ [−π/6; π/6] ∪ [5π/6; 7π/6].",
          "T = 2π√(1/100) ≈ 0,628 s. Har o‘tishda faza π/3 ga o‘zgaradi, vaqt T/6; davrda ikki o‘tish ⇒ T/3 ≈ 0,209 s.",
          "Yuk muvozanat atrofidagi tor oraliqni tez o‘tadi: amplitudaning yarmini tashkil etuvchi markaziy qism (|x| ≤ A/2) davrning faqat uchdan biriga to‘g‘ri keladi, chetlarda esa yuk uzoqroq «turib qoladi»."),
      rasm=ch(gor_mayatnik(T(400, 45, "k = 100 N/m", fs=14), T(400, 68, "m = 1 kg", fs=14), T(400, 91, "A = 10 sm", fs=14))))

# ------------------------------------------------------------------ 7 — tahrirlandi
B.asl(7, "tahrirlandi", 4, "fzi_053", ["K1", "K6", "K3"], asl_daraja=4,
      integ="Impulsning saqlanish qonuni (fzi_033) + tebranish energiyasi",
      sabab="Asl C variant (20 sm) hech qanday tipik xatodan kelib chiqmaydi; o‘rniga tebranayotgan massani faqat o‘q massasi deb olish xatosi (3,16 sm) qo‘yildi; variantlar o‘sish tartibida qayta joylandi.",
      fizik="Model to‘g‘ri: avval noelastik urilish (impuls saqlanadi), keyin tebranishda mexanik energiya saqlanadi.",
      mat="Tekshiruv: u = 1 m/s, A = u√((M + m)/k) = 0,1 m = 10 sm; ikkinchi usul — A = u/ω, ω = √(k/(M + m)) = 10 rad/s.",
      ifoda="(0.1*10/(0.9+0.1))*sqrt((0.9+0.1)/100)*100", birlik="sm",
      xatolar=[("(0.1*10/1)*(1/100)*100", "kvadrat ildizni unutish: A = u(M + m)/k"),
               ("1*sqrt(0.1/100)*100", "urilishdan keyin faqat o‘q massasi tebranadi deb olish"),
               ("10*sqrt(0.1/100)*100", "o‘qning butun kinetik energiyasini prujinaga berish — noelastik urilishdagi energiya yo‘qolishini unutish")],
      t2="(0.1*10/1)/sqrt(100/1)*100",
      y=Y("k = 100 N/m, M = 0,9 kg (brusok), m = 0,1 kg, v = 10 m/s (o‘q).",
          "Tebranishlar amplitudasi A.",
          "Ikki bosqich: 1) o‘q brusokka kirib qoladi — mutlaq noelastik urilish, impuls saqlanadi, energiyaning bir qismi issiqlikka aylanadi; 2) birgalikdagi tebranish — mexanik energiya saqlanadi.",
          "mv = (M + m)u; (M + m)u²/2 = kA²/2.",
          "u = 0,1·10/1 = 1 m/s. A = u√((M + m)/k) = 1·√(1/100) = 0,1 m = 10 sm. Tekshirish: ω = √(100/1) = 10 rad/s, A = u/ω = 0,1 m.",
          "Urilish va tebranishni ajrating: urilishda faqat impuls, tebranishda faqat energiya saqlanadi. Yo‘qolgan energiya ulushi M/(M + m) = 90 %."),
      rasm=ch(svg(460, 160,
                  devor(40, 40, 120), prujina(40, 85, 230, 85, n=12), blok(230, 60, 60, 50, "M"), zamin(40, 440, 110),
                  T(135, 50, "k = 100 N/m", fs=14), T(260, 135, "M = 0,9 kg", fs=14),
                  R(370, 80, 22, 10, rx=4, fill=S), A(365, 62, 320, 62, rang=U2, matn="v = 10 m/s", dx=40, dy=-10),
                  T(381, 135, "m = 0,1 kg", fs=14))))

# ------------------------------------------------------------------ 8
B.asl(8, "saqlandi", 5, "fzi_051", ["K3", "K7", "K8"], asl_daraja=5, t2="2*pi*sqrt(1/10)/2+2*pi*sqrt(0.5/10)/2",
      fizik="Model to‘g‘ri: muvozanatning bir tomonida uzunlik 1 m, ikkinchi tomonida 0,5 m; har tomonda yarim tebranish.",
      mat=f"{TO}: 1,70 s; ikkinchi usul — ikki davrning o‘rta arifmetigi (T₁ + T₂)/2.",
      y=Y("L₁ = 1 m, mix osilish nuqtasidan 0,5 m pastda (L₂ = 0,5 m), g = 10 m/s².",
          "Kichik tebranishlar davri T.",
          "Mixsiz tomonda mayatnik L₁ uzunlik bilan, mix tomonida L₂ uzunlik bilan tebranadi; har tomonda yarim tebranish bajariladi.",
          "T = T₁/2 + T₂/2; Tᵢ = 2π√(Lᵢ/g).",
          "T₁ = 2π√0,1 ≈ 1,99 s, T₂ = 2π√0,05 ≈ 1,40 s. T = (1,99 + 1,40)/2 ≈ 1,70 s.",
          "Davr qismlarga ajratiladi: har bir qismda tizim o‘z «xususiy» davrining aynan yarmini o‘tadi. Javob T₂ va T₁ orasida bo‘lishi shart."),
      xato={"A": "ikkala uzunlikdagi to‘liq davrlarni qo‘shish",
            "B": "mixni hisobga olmaslik: T = 2π√(L/g)",
            "D": "faqat qisqa (0,5 m) mayatnik davrini olish"},
      rasm=ch(svg(420, 240,
                  shift(110, 300, 30), nuqta(200, 30), nuqtali(200, 30, 200, 225),
                  mayatnik(200, 30, 180, -12), L(200, 30, 200, 120, w=1.6, dash="5 4"),
                  mayatnik(200, 120, 90, 16, dash="5 4"), C(200, 120, 4.5, fill=U2, rang=U2), T(212, 116, "mix", anc="start", fs=13),
                  olcham(110, 30, 110, 206, "1 m", d=(-22, 4)), olcham(300, 30, 300, 120, "0,5 m", d=(30, 4)))))

# ------------------------------------------------------------------ 9 — tahrirlandi
B.asl(9, "tahrirlandi", 4, "fzi_051", ["K1", "K6", "K2", "K8"], asl_daraja=4,
      integ="Butun olam tortishish qonuni: g ning balandlikka bog‘liqligi (fzi_019)",
      sabab="Asl A variant (0,0216 s) hech qanday xatodan kelib chiqmaydi; o‘rniga birliklarni aralashtirish xatosi (h metrda, R kilometrda: 43 200 s) qo‘yildi.",
      fizik="Model to‘g‘ri: g ∝ 1/(R + h)², T ∝ 1/√g ∝ (R + h); ΔT/T = h/R.",
      mat="Tekshiruv: 86 400·3,2/6 400 = 43,2 s; aniq formula 86 400·(1 − R/(R + h)) = 43,18 s — farq yaxlitlash darajasida.",
      ifoda="86400*3.2/6400", birlik="s",
      xatolar=[("86400*3.2/(2*6400)", "davrning nisbiy o‘zgarishini h/(2R) deb, ildizni ikki marta qo‘llash"),
               ("86400*2*3.2/6400", "g ning nisbiy o‘zgarishini (2h/R) davrning o‘zgarishi deb olish"),
               ("86400*3200/6400", "h ni metrda, R ni kilometrda qoldirib, birliklarni aralashtirish")],
      t2="86400*(1-6400/(6400+3.2))",
      y=Y("Balandlik h = 3,2 km, Yer radiusi R = 6 400 km; dengiz sathida soat aniq.",
          "Bir sutkada (86 400 s) soatning orqada qolishi.",
          "Mayatnikli soat bir tebranishni bir xil «sekund» deb sanaydi. Balandlikda g kamayadi, davr ortadi va soat sekin yuradi.",
          "g_h = gR²/(R + h)²; T ∝ 1/√g ⇒ T_h/T = (R + h)/R; Δt = t·h/R.",
          "T_h/T = 1 + h/R = 1 + 5·10⁻⁴. Sutkada orqada qolish 86 400·5·10⁻⁴ = 43,2 s. Aniq hisob: 86 400·(1 − R/(R + h)) ≈ 43,18 s.",
          "Kichik o‘zgarishlarda nisbiy farqlarni qo‘llash qulay: g ning nisbiy o‘zgarishi 2h/R, davrniki esa uning yarmi h/R. Birliklarni bir xil (km yoki m) qilib oling."),
      rasm=ch(svg(460, 250,
                  P("M10 147 A440 440 0 0 1 450 147", w=2.5), PG([(180, 125), (230, 70), (280, 125)], fill=FON),
                  nuqtali(230, 125, 230, 245), T(240, 205, "R = 6 400 km", anc="start", fs=14),
                  olcham(310, 70, 310, 120, "h = 3,2 km", d=(52, 4)), nuqtali(232, 70, 310, 70),
                  C(230, 48, 16, fill="#fff"), L(230, 48, 230, 38, w=1.6), L(230, 48, 238, 52, w=1.6),
                  C(90, 112, 16, fill="#fff"), L(90, 112, 90, 102, w=1.6), L(90, 112, 98, 116, w=1.6),
                  T(90, 160, "dengiz sathi", fs=13))))

# ------------------------------------------------------------------ 10 — murakkablashtirildi
B.asl(10, "murakkablashtirildi", 5, "fzi_050", ["K3", "K7", "K6", "K8"], asl_daraja=3,
      integ="Elastiklik kuchi (fzi_020) + davrni qismlarga ajratish (fzi_051 dagi mixli mayatnik g‘oyasi)",
      sabab="Asl savol (ikki prujina orasidagi brusok, k = k₁ + k₂) 3-daraja — tayyor qoida. Yangi shartda o‘ng prujina mahkamlanmagan: muvozanatning bir tomonida bitta, ikkinchi tomonida ikkita prujina ishlaydi — davrni qismlarga ajratish kerak.",
      fizik="Asl javob (0,314 s) to‘g‘ri edi. Yangi model: x < 0 da k₁, x > 0 da k₁ + k₂; har tomonda tegishli davrning yarmi.",
      mat="Yangi javob 0,471 s Python bilan; ikkinchi usul — T = π/ω₁ + π/ω₂, ω₁ = 10 rad/s, ω₂ = 20 rad/s.",
      savol=("1 kg massali brusok silliq gorizontal sirtda turibdi. U chap tomondan bikrligi 100 N/m bo‘lgan prujinaga "
             "mahkamlangan (prujinaning ikkinchi uchi devorda). Muvozanat holatida brusok o‘ng tomondan bikrligi 300 N/m "
             "bo‘lgan deformatsiyalanmagan prujinaning uchiga tegib turadi, lekin unga mahkamlanmagan; bu prujinaning ikkinchi "
             "uchi ham devorga mahkamlangan. Brusok tebranishlari davrini toping."),
      ifoda="pi*sqrt(1/100)+pi*sqrt(1/400)", birlik="s",
      xatolar=[("2*pi*sqrt(1/400)", "ikkala prujina doim ishlaydi deb olish: k = k₁ + k₂"),
               ("2*pi*sqrt(1/100)", "o‘ng prujinani umuman hisobga olmaslik"),
               ("2*pi*sqrt(1/100)+2*pi*sqrt(1/400)", "har tomondagi to‘liq davrlarni qo‘shish (yarim davrlar o‘rniga)")],
      t2="pi/sqrt(100/1)+pi/sqrt(400/1)",
      y=Y("m = 1 kg; chap prujina k₁ = 100 N/m (mahkamlangan); o‘ng prujina k₂ = 300 N/m (faqat tegib turadi).",
          "Tebranish davri T.",
          "Brusok chapga siljiganda o‘ng prujinadan ajraladi — faqat k₁ ishlaydi. O‘ngga siljiganda ikkala prujina ham uni muvozanatga qaytaradi (k₁ + k₂). Har bir tomonda harakat garmonik, lekin chastotalari har xil; muvozanatdan o‘tishda tezlik uzluksiz.",
          "T = T₁/2 + T₂/2 = π√(m/k₁) + π√(m/(k₁ + k₂)).",
          "π√(1/100) ≈ 0,314 s; π√(1/400) ≈ 0,157 s. T ≈ 0,471 s.",
          "Bu — mixli mayatnikning «prujinali» o‘xshashi: kuch qonuni muvozanatning ikki tomonida turlicha bo‘lsa, davr yarim davrlar yig‘indisidan iborat. Javob T(k₁ + k₂) = 0,314 s va T(k₁) = 0,628 s orasida bo‘lishi kerak."),
      rasm=ch(svg(460, 160,
                  devor(40, 45, 125), prujina(40, 88, 190, 88, n=10), blok(190, 66, 50, 44, "m"),
                  L(243, 76, 243, 100, w=3), prujina(243, 88, 410, 88, n=10), devor(410, 45, 125, chap=False), zamin(40, 410, 110),
                  T(115, 58, "k₁ = 100 N/m", fs=14), T(326, 58, "k₂ = 300 N/m", fs=14), T(215, 140, "m = 1 kg", fs=14),
                  T(326, 140, "mahkamlanmagan", fs=13))))

# ------------------------------------------------------------------ 11 — murakkablashtirildi
B.asl(11, "murakkablashtirildi", 4, "fzi_054", ["K3", "K6", "K2", "K8"], asl_daraja=3,
      integ="Prujinali mayatnik (fzi_050) + tekis harakat: majburlovchi ta’sir chastotasi",
      sabab="Asl savol 3-daraja (ikki formula). Yangi shartda tebranayotgan massa yo‘lovchilar bilan birga olinishi kerak — xususiy chastota massaga bog‘liqligi tekshiriladi. Asl C varianti (18,1 km/soat) asoslanmagan edi.",
      fizik="Asl javob (36,2 km/soat) to‘g‘ri edi. Yangi model: rezonansda v/d = ν₀ = √(k/m)/(2π), m = 1 300 kg.",
      mat="Yangi javob 31,8 km/soat Python bilan; ikkinchi usul — 36,24·√(1 000/1 300).",
      savol=("Massasi 1 000 kg bo‘lgan avtomobil ressorlarining umumiy bikrligi 4·10⁴ N/m. Avtomobilda umumiy massasi "
             "300 kg bo‘lgan yo‘lovchilar o‘tiribdi. Yo‘ldagi ko‘ndalang do‘ngliklar har 10 m da takrorlanadi. Avtomobil qanday "
             "tezlikda harakatlanganda eng kuchli chayqaladi?"),
      ifoda="10*sqrt(4e4/1300)/(2*pi)*3.6", birlik="km/soat",
      xatolar=[("10*sqrt(4e4/1000)/(2*pi)*3.6", "yo‘lovchilar massasini hisobga olmaslik"),
               ("10*sqrt(4e4/1000)/(2*pi)*3.6*sqrt(1.3)", "massa ortsa xususiy chastota ham ortadi deb, nisbatni teskari olish"),
               ("10*sqrt(4e4/1300)/(2*pi)", "tezlikni m/s da topib, km/soatga o‘tkazmaslik")],
      t2="36.237*sqrt(1000/1300)",
      y=Y("m_a = 1 000 kg, yo‘lovchilar 300 kg, k = 4·10⁴ N/m, do‘ngliklar oralig‘i d = 10 m.",
          "Eng kuchli chayqalish tezligi v.",
          "Avtomobil ressorlarda prujinali mayatnik kabi tebranadi; do‘ngliklar davriy majburlovchi ta’sir beradi. Rezonans — majburlovchi chastota xususiy chastotaga teng bo‘lganda. Ressorlarda yo‘lovchilar ham tebranadi, demak m = 1 300 kg.",
          "ν₀ = √(k/m)/(2π); majburlovchi chastota ν = v/d; ν = ν₀.",
          "ν₀ = √(4·10⁴/1 300)/(2π) ≈ 0,883 Hz; v = ν₀d ≈ 8,83 m/s ≈ 31,8 km/soat.",
          "Yuk ortsa xususiy chastota kamayadi va rezonans past tezlikka siljiydi; shuning uchun yuklangan mashinaning «chayqaladigan» tezligi boshqacha bo‘ladi."),
      rasm=ch(svg(480, 210,
                  L(20, 170, 460, 170), *[P(f"M{x - 12} 170 A12 12 0 0 1 {x + 12} 170", fill=FON) for x in (60, 180, 300, 420)],
                  R(145, 95, 180, 42, rx=10, fill=FON), P("M185 95 L205 68 L285 68 L305 95", fill="#fff"),
                  C(185, 146, 14), C(285, 146, 14), prujina(185, 137, 185, 120, n=4, a=5), prujina(285, 137, 285, 120, n=4, a=5),
                  A(340, 110, 400, 110, rang=U1, matn="v", dx=10, dy=5, anc="start"),
                  olcham(180, 192, 300, 192, "10 m", d=(0, -6)), T(110, 40, "k = 4·10⁴ N/m", fs=14),
                  T(380, 40, "1 000 kg + 300 kg", fs=14))))

# ------------------------------------------------------------------ 12 — murakkablashtirildi
B.asl(12, "murakkablashtirildi", 4, "fzi_055", ["K1", "K2", "K8"], asl_daraja=2,
      integ="Garmonik tebranish tenglamasi (fzi_052): zarra tezligi — siljishning vaqt bo‘yicha hosilasi",
      sabab="Asl savol (v_max = Aω) 2-daraja. Yangi shartda berilgan nuqta va paytdagi zarra tezligi so‘raladi: fazani hisoblash va tezlik tenglamasini (cos) siljish tenglamasidan (sin) farqlash kerak.",
      fizik="Asl javob (1,57 m/s) to‘g‘ri edi; asl C (3,14 m/s) izohda asoslanmagan. Yangi model: v = ∂y/∂t = Aω cos(ωt − kx).",
      mat="Yangi javob |1,571·cos 0,8π| ≈ 1,27 m/s Python bilan; ikkinchi usul — v = −ω·(siljish) ni chetlab, v² = ω²(A² − y²).",
      savol=("To‘lqin tenglamasi y = 0,05 sin(10πt − 2πx) ko‘rinishida (barcha kattaliklar XBS da). x = 0,1 m nuqtadagi "
             "muhit zarrasining t = 0,1 s paytdagi tezligi modulini toping."),
      ifoda="abs(0.05*10*pi*cos(10*pi*0.1-2*pi*0.1))", birlik="m/s",
      xatolar=[("0.05*10*pi", "zarra tezligining amplitudasini (eng katta qiymatini) olish — fazani hisobga olmaslik"),
               ("abs(0.05*10*pi*sin(10*pi*0.1-2*pi*0.1))", "tezlik uchun ham sin ni olish — hosilada sin cos ga aylanishini unutish"),
               ("(10*pi)/(2*pi)", "to‘lqinning tarqalish tezligi ω/k ni zarra tezligi deb olish")],
      t2="10*pi*sqrt(0.05**2-(0.05*sin(0.8*pi))**2)",
      y=Y("y = 0,05 sin(10πt − 2πx): A = 0,05 m, ω = 10π rad/s, k = 2π m⁻¹; x = 0,1 m, t = 0,1 s.",
          "Zarra tezligining moduli |v|.",
          "Muhitning har bir zarrasi o‘z joyida garmonik tebranadi; uning tezligi siljishning vaqt bo‘yicha o‘zgarish tezligi. To‘lqin tezligi (fazaning ko‘chishi) bilan zarra tezligini adashtirmaslik kerak.",
          "v = Aω cos(ωt − kx); v² = ω²(A² − y²).",
          "Faza φ = 10π·0,1 − 2π·0,1 = 0,8π. v = 0,05·10π·cos 0,8π ≈ 1,571·(−0,809) ≈ −1,27 m/s; |v| ≈ 1,27 m/s. Tekshirish: y = 0,05·sin 0,8π ≈ 0,0294 m, v = 10π√(0,05² − 0,0294²) ≈ 1,27 m/s.",
          "Zarraning tezlik amplitudasi Aω = 1,57 m/s, to‘lqin tezligi ω/k = 5 m/s — bular har xil kattaliklar; ularning nisbati Aω/(ω/k) = kA to‘lqinning «tikligi»ni bildiradi."),
      rasm=ch(svg(460, 200,
                  oqlar(40, 110, 400, 90, "x", "y"), sinus(40, 110, 380, 160, 45, ishora=1),
                  nuqta(56, 110 + 45 * math.sin(2 * math.pi * 16 / 160), "M", (-14, 18), rang=U2),
                  A(300, 30, 370, 30, rang=U2, matn="tarqalish", dx=-35, dy=-10),
                  T(150, 195, "t = 0 dagi profil; M: x = 0,1 m", fs=13))))

# ------------------------------------------------------------------ 13 — murakkablashtirildi
B.asl(13, "murakkablashtirildi", 5, "fzi_055", ["K5", "K3", "K1", "K8"], asl_daraja=2,
      integ="Tovush to‘lqinlari (fzi_056): fazalar farqi orqali tovush tezligini o‘lchash tajribasi",
      sabab="Asl savol (Δφ = 2πΔx/λ) 2-daraja, asl A varianti (45°) tipik xatodan kelib chiqmasdi. Fazalar farqi g‘oyasi eksperimental vaziyatga ko‘chirildi: ostsillografdagi faza mosligi bo‘yicha to‘lqin uzunligini aniqlash (K5).",
      fizik="Asl javob (135°) to‘g‘ri edi. Yangi model: signallar faqat Δx = nλ bo‘lganda bir xil fazada; 4-moslik Δx = 4λ.",
      mat="Yangi javob 340 m/s Python bilan; ikkinchi usul — Δφ = 2π·3,2/λ = 4·2π ⇒ λ = 0,8 m.",
      savol=("Tovush tezligini o‘lchash uchun karnay 425 Hz chastotali tovush chiqaradi, ikki mikrofonning signallari "
             "ostsillograf ekranida kuzatiladi. Mikrofonlar karnay bilan bir to‘g‘ri chiziqda joylashgan; boshida ikkala signal "
             "bir xil fazada. Ikkinchi mikrofon karnaydan asta uzoqlashtirildi; signallar yana bir xil fazada bo‘lgan holat "
             "4 marta kuzatildi, to‘rtinchisida mikrofon boshlang‘ich joyidan 3,2 m ga surilgan edi. Havoda tovush tezligini toping."),
      ifoda="3.2/4*425", birlik="m/s",
      xatolar=[("3.2/4/2*425", "ketma-ket ikki bir xil faza holati orasini yarim to‘lqin uzunligi deb olish"),
               ("3.2/3*425", "boshlang‘ich holatni ham sanab, oraliqlar sonini 3 deb olish"),
               ("3.2*425", "butun siljishni bitta to‘lqin uzunligi deb olish")],
      t2="425*2*pi*3.2/(4*2*pi)",
      y=Y("ν = 425 Hz; bir xil fazali holatlar soni (boshlang‘ichdan tashqari) n = 4; siljish Δx = 3,2 m.",
          "Havodagi tovush tezligi v.",
          "Mikrofonlar orasidagi masofa Δx ga mos fazalar farqi Δφ = 2πΔx/λ. Signallar faqat Δφ = 2π·n bo‘lganda, ya’ni Δx har safar λ ga ortganda yana bir xil fazada ko‘rinadi.",
          "Δx = nλ; v = λν.",
          "λ = 3,2/4 = 0,8 m; v = 0,8·425 = 340 m/s.",
          "Ko‘p to‘lqin uzunligi bo‘yicha o‘lchash nisbiy xatoni kamaytiradi. Natijani tekshiring: 340 m/s — xona haroratidagi havo uchun real qiymat; 1 360 yoki 170 m/s kabi javoblar fizik mantiqqa zid."),
      rasm=ch(svg(480, 260,
                  karnay(40, 80), mikrofon(130, 80), mikrofon(250, 80), mikrofon(410, 80).replace(S, KUL),
                  A(262, 50, 400, 50, rang=U2, dash="6 4"), olcham(250, 30, 410, 30, "3,2 m", d=(0, -6)),
                  T(40, 130, "425 Hz", fs=14),
                  P("M130 110 L130 170 L190 170", w=1.4), P("M250 110 L250 170 L230 170", w=1.4),
                  R(150, 165, 120, 80, fill=FON), sinus(158, 190, 104, 52, 10, rang=U1, w=1.6), sinus(158, 222, 104, 52, 10, rang=U2, w=1.6),
                  T(330, 210, "ostsillograf", anc="start", fs=14))))

# ------------------------------------------------------------------ 14 — murakkablashtirildi
B.asl(14, "murakkablashtirildi", 4, "fzi_056", ["K3", "K7", "K8"], asl_daraja=3,
      integ="Tovushning qaytishi (aks-sado) + tekis harakat",
      sabab="Asl savol (qoyalar orasidagi masofa) 3-daraja: ikki aks-sado vaqtini qo‘shish. Yangi shartda tovushning ko‘p marta qaytish yo‘llarini modellashtirib, uchinchi aks-sado paytini aniqlash kerak.",
      fizik="Asl javob (680 m) to‘g‘ri edi. Yangi model: uchinchi aks-sado ikki qoyadan ketma-ket qaytgan tovush, yo‘li 2d₁ + 2d₂; ikki yo‘nalishdagi tovush bir paytda keladi.",
      mat="Yangi javob 4 s; ikkinchi usul — d₁ = 255 m, d₂ = 425 m, t = 2(d₁ + d₂)/340 = 4 s.",
      savol=("Ikki parallel tik qoya orasida turgan odam o‘q uzdi va birinchi aks-sadoni 1,5 s dan, ikkinchisini 2,5 s "
             "dan keyin eshitdi. O‘q uzilgandan qancha vaqt o‘tgach u uchinchi aks-sadoni eshitadi?"),
      ifoda="1.5+2.5", birlik="s",
      xatolar=[("2*1.5", "tovush yaqin qoyadan ikki marta ketma-ket qaytadi deb olish (oradagi uzoq qoyani unutish)"),
               ("2*2.5", "uzoq qoyadan ikki marta ketma-ket qaytish deb olish"),
               ("2*1.5+2.5", "keyingi — to‘rtinchi aks-sado paytini olish (yaqin qoya ikki marta, uzoq qoya bir marta)")],
      t2="2*(340*1.5/2+340*2.5/2)/340",
      y=Y("Birinchi aks-sado t₁ = 1,5 s, ikkinchisi t₂ = 2,5 s; odam qoyalar orasida.",
          "Uchinchi aks-sado payti t₃.",
          "Tovush qoyalardan qaytadi va odam yonidan o‘tib, qarama-qarshi qoyagacha boradi. Birinchi aks-sado — yaqin qoyadan, ikkinchisi — uzoq qoyadan. Keyingisi — ikkala qoyadan ketma-ket qaytgan tovush: u qoyalar orasini ikki marta bosib o‘tadi.",
          "t₁ = 2d₁/c, t₂ = 2d₂/c; t₃ = (2d₁ + 2d₂)/c = t₁ + t₂.",
          "t₃ = 1,5 + 2,5 = 4 s. Tekshirish: d₁ = 340·0,75 = 255 m, d₂ = 425 m; 2·680/340 = 4 s. «Yaqin → uzoq» va «uzoq → yaqin» yo‘llari teng, shuning uchun ikki tovush bir paytda kelib, aks-sado kuchliroq eshitiladi.",
          "Tovush yo‘llarini nurlar kabi chizing: yaqin qoyadan qaytgan tovush yana o‘sha qoyaga qaytishi uchun avval uzoq qoyadan qaytishi shart. Shuning uchun 2t₁ = 3 s da aks-sado bo‘lmaydi."),
      rasm=ch(svg(460, 220,
                  qoya(46, 40, 200), qoya(414, 40, 200, chap=False), zamin(46, 414, 200), odam(160, 200),
                  A(145, 120, 56, 120, rang=U2), A(175, 120, 404, 120, rang=U1),
                  T(100, 108, "1,5 s", fs=14), T(290, 108, "2,5 s", fs=14))))

# ------------------------------------------------------------------ 15 — murakkablashtirildi
B.asl(15, "murakkablashtirildi", 4, "fzi_056", ["K1", "K3", "K2", "K8"], asl_daraja=2,
      integ="Mexanik to‘lqinlar (fzi_055): chegaradan o‘tishda chastotaning saqlanishi",
      sabab="Asl savol (λ = v/ν) 2-daraja, asl C varianti (1,09 m) asoslanmagan edi. Yangi shartda chastota to‘lqin uzunligining o‘zgarishidan topiladi: «chastota saqlanadi» g‘oyasi tenglama tuzishga aylantirildi.",
      fizik="Asl javob (2,18 m) to‘g‘ri edi. Yangi model: ν bir xil, λ_s − λ_h = (v_s − v_h)/ν.",
      mat="Yangi javob 679 Hz Python bilan; ikkinchi usul — ν = 1 480/λ_s, λ_s = 1,68 + 340/ν dan tekshirildi.",
      savol=("Tovush to‘lqini havodan suvga o‘tganda to‘lqin uzunligi 1,68 m ga ortdi. Tovush tezligi havoda 340 m/s, "
             "suvda 1 480 m/s. Tovush chastotasini toping."),
      ifoda="(1480-340)/1.68", birlik="Hz", yoz=lambda x: f"{round(x):,}".replace(",", " ") + " Hz",
      xatolar=[("340/1.68", "1,68 m ni havodagi to‘lqin uzunligi deb olish"),
               ("1480/1.68", "1,68 m ni suvdagi to‘lqin uzunligi deb olish"),
               ("(1480+340)/1.68", "to‘lqin uzunliklari farqi o‘rniga yig‘indisini yozish")],
      t2="1480/(1480/678.5714)",
      y=Y("Δλ = λ_s − λ_h = 1,68 m; v_h = 340 m/s, v_s = 1 480 m/s.",
          "Tovush chastotasi ν.",
          "Chegarada tebranishlar uzluksiz: chegaraning ikkala tomonidagi zarralar bir xil chastota bilan tebranadi, shuning uchun ν o‘zgarmaydi. Tezlik o‘zgargani uchun to‘lqin uzunligi o‘zgaradi.",
          "λ = v/ν; Δλ = (v_s − v_h)/ν.",
          "ν = (1 480 − 340)/1,68 = 1 140/1,68 ≈ 679 Hz. Tekshirish: λ_h ≈ 0,50 m, λ_s ≈ 2,18 m, farqi 1,68 m ✓.",
          "Muhit almashganda chastota manbaga bog‘liq bo‘lib qoladi; tezlik va to‘lqin uzunligi esa muhitga bog‘liq. Δλ dan foydalanish ikki noma’lumli masalani bitta tenglamaga keltiradi."),
      rasm=ch(svg(460, 250,
                  suv(20, 125, 420, 120), L(20, 125, 440, 125, w=2.5),
                  *[L(80, y, 330, y, rang=U1, w=1.5) for y in (41, 55, 69, 83, 97, 111)],
                  *[L(80, y, 330, y, rang=U1, w=1.5) for y in (186, 247)],
                  A(380, 40, 380, 230, rang=U2), T(30, 30, "havo: 340 m/s", anc="start", fs=14),
                  T(30, 150, "suv: 1 480 m/s", anc="start", fs=14), T(395, 140, "tovush", anc="start", fs=13))))

# ------------------------------------------------------------------ 16 — murakkablashtirildi
B.asl(16, "murakkablashtirildi", 5, "fzi_056", ["K1", "K6", "K7", "K2"], asl_daraja=3,
      integ="Intensivlik darajasi + manbalar intensivligining qo‘shilishi + teskari kvadratlar qonuni",
      sabab="Asl savol (masofa 10 marta → −20 dB) 3-daraja, asl C varianti (40 dB) asoslanmagan edi. Yangi shartda manbalar intensivligi qo‘shiladi va masofa topiladi — logarifmik shkala va teskari kvadratlar qonuni birga ishlatiladi.",
      fizik="Asl javob (60 dB) to‘g‘ri edi. Yangi model: 10 ta manba — 10I; I ∝ N/r²; daraja bir xil bo‘lishi uchun N/r² o‘zgarmas.",
      mat="Yangi javob 2√10 ≈ 6,32 m Python bilan; ikkinchi usul — dB orqali: +10 dB ni 20 lg(r/2) = 10 kompensatsiya qiladi.",
      savol=("Nuqtaviy tovush manbaidan 2 m uzoqlikda tovush intensivligi darajasi 80 dB. Shunday 10 ta bir xil manba bir "
             "joyga yig‘ilib, bir vaqtda ishga tushirildi. Ulardan qanday masofada tovush intensivligi darajasi yana 80 dB bo‘ladi? "
             "Tovush barcha tomonga bir xil tarqaladi va yutilmaydi."),
      ifoda="2*sqrt(10)", birlik="m",
      xatolar=[("2*10", "intensivlikni masofaning kvadratiga emas, birinchi darajasiga teskari proporsional deb olish"),
               ("2", "manbalar soni darajani o‘zgartirmaydi deb, detsibellarni intensivlik kabi qo‘shmaslik"),
               ("2*10**2", "intensivlik nisbati bilan masofa nisbatini teskari bog‘lash: r ∝ N²")],
      t2="2*10**(10/20)",
      y=Y("Bitta manba: r₁ = 2 m da L = 80 dB; N = 10 ta bir xil manba; yutilish yo‘q.",
          "10 manbadan daraja 80 dB bo‘ladigan masofa r.",
          "Bir-biriga bog‘liq bo‘lmagan manbalardan kelgan tovush intensivliklari (detsibellar emas) qo‘shiladi. Nuqtaviy manbada energiya sfera sirtiga taqsimlanadi: I ∝ 1/r².",
          "I_N = N·I₀(r₁/r)²; L bir xil ⇔ I_N(r) = I₁(r₁) ⇒ r = r₁√N.",
          "r = 2·√10 ≈ 6,32 m. Tekshirish dB da: 10 manba +10 dB beradi (90 dB 2 m da); masofa r ga ortsa daraja 20 lg(r/2) ga kamayadi: 20 lg 3,16 = 10 dB ✓.",
          "Daraja logarifmik: intensivlikni N marta oshirish +10 lg N dB, masofani n marta oshirish −20 lg n dB beradi. Ikkalasini bir shkalada solishtirish eng qisqa yo‘l."),
      rasm=ch(svg(460, 230,
                  karnay(50, 60), olcham(66, 92, 170, 92, "2 m", d=(0, -6)), nuqta(170, 60, "80 dB", (0, -14), rang=U2),
                  nuqtali(66, 60, 165, 60),
                  karnay(40, 150, 0.7), karnay(40, 175, 0.7), karnay(40, 200, 0.7), T(80, 228, "10 ta manba", fs=13),
                  nuqtali(60, 175, 330, 175), nuqta(330, 175, "80 dB", (0, -14), rang=U2), olcham(60, 205, 330, 205, "r = ?", d=(0, -6)))))

# ------------------------------------------------------------------ 17
B.asl(17, "saqlandi", 4, "fzi_056", ["K1", "K2", "K8"], asl_daraja=4, t2="70+10*log10(1+10**(-1))",
      fizik="Model to‘g‘ri: mustaqil manbalarning intensivliklari qo‘shiladi.",
      mat=f"{TO}: 70,4 dB; ikkinchi usul — L = L₂ + 10 lg(1 + 10^((L₁ − L₂)/10)).",
      y=Y("L₁ = 60 dB, L₂ = 70 dB (har bir dvigatel alohida).",
          "Birgalikdagi shovqin darajasi L.",
          "Bir-biriga bog‘liq bo‘lmagan manbalardan kelgan tovush energiyalari, ya’ni intensivliklari qo‘shiladi; daraja esa logarifmik kattalik.",
          "L = 10 lg(I/I₀); I = I₁ + I₂.",
          "I₁ = 10⁶I₀, I₂ = 10⁷I₀; I = 1,1·10⁷I₀; L = 10 lg(1,1·10⁷) ≈ 70,4 dB.",
          "10 dB kuchsizroq manba umumiy darajani atigi 0,4 dB ga oshiradi — shuning uchun shovqinni kamaytirishda eng kuchli manbani pasaytirish muhim."),
      xato={"A": "darajalarning o‘rta arifmetigi",
            "C": "teng manbalar uchun +3 dB qoidasini teng bo‘lmagan manbalarga qo‘llash",
            "D": "detsibellarni to‘g‘ridan to‘g‘ri qo‘shish"},
      rasm=ch(svg(420, 180,
                  R(30, 30, 110, 50, rx=6, fill=FON), T(85, 61, "60 dB", fs=15), R(30, 105, 110, 50, rx=6, fill=FON),
                  T(85, 136, "70 dB", fs=15), *[P(f"M{150 + 16 * i} 40 A40 40 0 0 1 {150 + 16 * i} 70", rang=KUL, w=1.4) for i in range(3)],
                  *[P(f"M{150 + 16 * i} 115 A40 40 0 0 1 {150 + 16 * i} 145", rang=KUL, w=1.4) for i in range(3)],
                  odam(330, 160), T(330, 30, "L = ?", fs=15))))

# ------------------------------------------------------------------ 18 — murakkablashtirildi
B.asl(18, "murakkablashtirildi", 4, "fzi_056", ["K1", "K6", "K3"], asl_daraja=3,
      integ="Gazdagi tovush tezligining temperaturaga bog‘liqligi (fzi_059) + quvurdagi turg‘un to‘lqin (fzi_055)",
      sabab="Asl savol (v ∝ √T) 3-daraja. Yangi shartda tovush tezligining o‘zgarishi quvurning rezonans chastotasiga bog‘lanadi: uzunlik o‘zgarmasligi va ν ∝ v ekanini o‘quvchi o‘zi aniqlashi kerak.",
      fizik="Asl javob (309 m/s) to‘g‘ri edi. Yangi model: bir uchi berk quvur, ν₁ = v/(4L); L o‘zgarmas (issiqlikdan kengayish e’tiborsiz), v ∝ √T.",
      mat="Yangi javob 165·√(240/273) ≈ 155 Hz Python bilan; ikkinchi usul — L = 330/(4·165) = 0,5 m, v = 309,4 m/s, ν = v/(4L).",
      savol=("Bir uchi berk organ quvurining asosiy toni chastotasi 0 °C da 165 Hz. Havo temperaturasi −33 °C ga tushganda "
             "shu quvur asosiy tonining chastotasi qancha bo‘ladi? Quvur o‘lchamlarining o‘zgarishini hisobga olmang."),
      ifoda="165*sqrt(240/273)", birlik="Hz",
      xatolar=[("165*240/273", "tovush tezligini absolyut temperaturaga to‘g‘ri proporsional deb, ildizni unutish"),
               ("165*sqrt(273/240)", "sovuqda tovush tezligi ortadi deb, nisbatni teskari olish"),
               ("165", "quvur uzunligi o‘zgarmagani uchun chastota ham o‘zgarmaydi deb o‘ylash")],
      t2="sqrt(240/273)*330/(4*(330/(4*165)))",
      y=Y("Bir uchi berk quvur; ν₁ = 165 Hz (T₁ = 273 K); T₂ = 240 K.",
          "T₂ dagi asosiy ton chastotasi ν₂.",
          "Quvurda turg‘un to‘lqin hosil bo‘ladi: berk uchida tugun, ochiq uchida do‘nglik, asosiy tonda L = λ/4. Quvur uzunligi (demak λ) o‘zgarmaydi, tovush tezligi esa gazning absolyut temperaturasiga bog‘liq.",
          "ν = v/(4L); v = √(γRT/M) ∝ √T ⇒ ν₂ = ν₁√(T₂/T₁).",
          "ν₂ = 165·√(240/273) ≈ 165·0,9376 ≈ 155 Hz. Tekshirish: L = 330/(4·165) = 0,5 m; v₂ = 330·0,9376 ≈ 309,4 m/s; ν₂ = 309,4/2 ≈ 155 Hz.",
          "Puflama cholg‘ular sovuqda pastroq, issiqda balandroq jaranglaydi — sababi quvur emas, havodagi tovush tezligi. Temperaturani har doim kelvinda oling."),
      rasm=ch(svg(460, 200,
                  L(60, 70, 380, 70, w=2.5), L(60, 130, 380, 130, w=2.5), L(60, 66, 60, 134, w=6),
                  P("M60 100 " + " ".join(f"L{60 + 320 * i / 40:.1f} {100 - 26 * math.sin(math.pi * i / 80):.1f}" for i in range(41)), rang=U1, dash="6 4"),
                  P("M60 100 " + " ".join(f"L{60 + 320 * i / 40:.1f} {100 + 26 * math.sin(math.pi * i / 80):.1f}" for i in range(41)), rang=U1, dash="6 4"),
                  T(60, 160, "berk uchi", fs=13), T(380, 160, "ochiq uchi", fs=13),
                  T(230, 40, "0 °C da 165 Hz; −33 °C da ν = ?", fs=14))))

# ------------------------------------------------------------------ 19 — tahrirlandi
B.asl(19, "tahrirlandi", 4, "fzi_052", ["K4", "K1", "K2"], asl_daraja=4, t2="0.04*(2*pi/0.8)**2",
      integ="Grafik tahlil + garmonik tebranish kinematikasi (fzi_049)",
      sabab="Asl B variant (1,23 m/s²) asoslanmagan; o‘rniga grafikdagi butun oraliqni (1,6 s) bir davr deb olish xatosi (0,617 m/s²) qo‘yildi.",
      fizik="Grafik va javob mos: A = 4 sm, T = 0,8 s (1,6 s oraliqda ikki davr).",
      mat=f"{TO}: 2,47 m/s²; ikkinchi usul — a_max = 4π²A/T².",
      var={"B": "0,617 m/s²"},
      y=Y("Grafikdan: A = 4 sm = 0,04 m, T = 0,8 s.",
          "Tezlanishning eng katta qiymati a_max.",
          "Garmonik tebranishda tezlanish siljishga proporsional va teskari yo‘nalgan: a = −ω²x; u chetki nuqtalarda eng katta.",
          "ω = 2π/T; a_max = ω²A.",
          "ω = 2π/0,8 ≈ 7,85 rad/s; a_max = 61,7·0,04 ≈ 2,47 m/s².",
          "Grafikdan davrni ikki qo‘shni bir xil holat (masalan, ikki maksimum) orasidan oling; oynada nechta davr ko‘rinayotganini sanab chiqing."),
      xato={"A": "eng katta tezlik ωA ni olish (u m/s da o‘lchanadi)",
            "B": "grafikdagi butun oraliqni (1,6 s) bir davr deb olish",
            "D": "santimetrni metrga o‘tkazmaslik"})

# ------------------------------------------------------------------ 20 — murakkablashtirildi
B.asl(20, "murakkablashtirildi", 5, "fzi_051", ["K3", "K6", "K7", "K8"], asl_daraja=2,
      integ="Prujinali mayatnik (fzi_050) + elastiklik kuchi (fzi_020): statik cho‘zilish mayatnik uzunligiga qo‘shiladi",
      sabab="Asl savol (L = mg/k) 2-daraja, asl C va D variantlari asoslanmagan edi. Yangi shartda bitta tizimning ikki xil tebranishi solishtiriladi; yashirin shart — mayatnik uzunligi prujinaning cho‘zilgan uzunligiga teng.",
      fizik="Asl javob (0,1 m) to‘g‘ri edi. Yangi model: T_tik = 2π√(m/k) = 2π√(Δl/g); mayatnik uzunligi l₀ + Δl.",
      mat="Yangi javob √((l₀ + Δl)/Δl) = 2 Python bilan; ikkinchi usul — T_may = 1,257 s, T_tik = 0,628 s.",
      savol=("Bikrligi 40 N/m, deformatsiyalanmagan uzunligi 30 sm bo‘lgan yengil prujinaga 0,4 kg massali kichik yuk "
             "osilgan. Yuk ikki xil usulda tebrantirildi: tik yo‘nalishda (prujina bo‘ylab) va kichik burchakka og‘dirib, "
             "mayatnik kabi (bunda prujina uzunligi deyarli o‘zgarmaydi). Mayatnikdek tebranish davri tik tebranish davridan "
             "necha marta katta? g = 10 m/s²."),
      ifoda="sqrt((0.3+0.4*10/40)/(0.4*10/40))", birlik="",
      xatolar=[("sqrt(0.3/(0.4*10/40))", "mayatnik uzunligini prujinaning deformatsiyalanmagan uzunligi (30 sm) deb olish"),
               ("(0.3+0.4*10/40)/(0.4*10/40)", "davrlar nisbatida kvadrat ildizni unutish"),
               ("1", "ikkala tebranish ham bir xil prujina va yuk bilan bo‘lgani uchun davrlar teng deb o‘ylash")],
      t2="(2*pi*sqrt(0.4/10))/(2*pi*sqrt(0.4/40))",
      y=Y("k = 40 N/m, l₀ = 0,3 m, m = 0,4 kg, g = 10 m/s².",
          "T_may/T_tik nisbati.",
          "Tik tebranishda yuk prujinali mayatnik. Mayatnikdek tebranishda yuk ip o‘rnidagi cho‘zilgan prujinada osilgan matematik mayatnik; uning uzunligi — prujinaning muvozanatdagi uzunligi l₀ + Δl.",
          "Δl = mg/k; T_tik = 2π√(m/k) = 2π√(Δl/g); T_may = 2π√((l₀ + Δl)/g).",
          "Δl = 0,4·10/40 = 0,1 m; mayatnik uzunligi 0,4 m. T_may/T_tik = √(0,4/0,1) = 2. Tekshirish: T_may = 2π√0,04 ≈ 1,257 s, T_tik = 2π√0,01 ≈ 0,628 s.",
          "T_tik = 2π√(Δl/g) — prujinali mayatnik davri statik cho‘zilish orqali ham ifodalanadi. Nisbat aynan 2 bo‘lganda tizimda parametrik rezonans yuz beradi: tebranish energiyasi tik va burchakli tebranishlar orasida navbatma-navbat o‘tib turadi."),
      rasm=ch(svg(440, 240,
                  shift(60, 380, 30), prujina(130, 30, 130, 150, n=10), blok(115, 150, 30, 26, None),
                  A(170, 140, 170, 190, rang=U2, w=1.6), A(170, 190, 170, 140, rang=U2, w=1.6), T(130, 212, "tik tebranish", fs=13),
                  nuqtali(300, 30, 300, 200), prujina(300, 30, 300 + 150 * math.sin(math.radians(14)), 30 + 150 * math.cos(math.radians(14)), n=10),
                  C(300 + 163 * math.sin(math.radians(14)), 30 + 163 * math.cos(math.radians(14)), 12, fill=U1, rang=U1),
                  yoy(300, 30, 50, -90, -76, rang=U2), T(300, 228, "mayatnikdek tebranish", fs=13),
                  T(205, 60, "k = 40 N/m", fs=13), T(205, 82, "l₀ = 30 sm", fs=13), T(205, 104, "m = 0,4 kg", fs=13))))

# ------------------------------------------------------------------ 21 — murakkablashtirildi
B.asl(21, "murakkablashtirildi", 5, "fzi_053", ["K3", "K6", "K7", "K8"], asl_daraja=3,
      integ="Tik prujinali mayatnik: elastiklik kuchi (fzi_020) + tebranish energiyasi; sanoq boshini muvozanat holatiga ko‘chirish",
      sabab="Asl savol (v = ω√(A² − x²)) 3-daraja — formula qo‘yish. Yangi shartda yuk tik tebranadi va nuqta muvozanatdan emas, prujinaning deformatsiyalanmagan holatidan berilgan: o‘quvchi statik cho‘zilishni topib, siljishni muvozanatdan hisoblashi kerak.",
      fizik="Asl javob (0,8 m/s) to‘g‘ri edi. Yangi model: tik prujinada og‘irlik kuchi faqat muvozanatni Δl = mg/k ga suradi; x muvozanatdan o‘lchanadi. A = 4 sm > Δl = 2,5 sm, demak yuk deformatsiyalanmagan holatga yetadi.",
      mat="Yangi javob 0,624 m/s Python bilan; ikkinchi usul — to‘liq energiya (prujina + og‘irlik) saqlanishidan.",
      savol=("Bikrligi 200 N/m bo‘lgan prujinaga osilgan 0,5 kg massali yuk tik yo‘nalishda 4 sm amplituda bilan "
             "tebranmoqda. Prujina deformatsiyalanmagan holatdan o‘tayotgan paytda yukning tezligi qancha? g = 10 m/s²."),
      ifoda="sqrt(200/0.5)*sqrt(0.04**2-(0.5*10/200)**2)", birlik="m/s",
      xatolar=[("sqrt(200/0.5)*0.04", "deformatsiyalanmagan holatni muvozanat holati deb, eng katta tezlikni olish"),
               ("sqrt(200/0.5)*(0.5*10/200)", "tezlikni siljishga proporsional deb olish: v = ωΔl"),
               ("sqrt(200/0.5)*(0.04-0.5*10/200)", "tezlikni chetki nuqtagacha masofaga proporsional deb olish: v = ω(A − x)")],
      t2="sqrt((200*(0.04+0.025)**2/2 - 0.5*10*(0.04+0.025))*2/0.5)",
      y=Y("k = 200 N/m, m = 0,5 kg, A = 4 sm, g = 10 m/s².",
          "Prujina deformatsiyalanmagan paytdagi tezlik v.",
          "Tik osilgan yuk muvozanati prujina Δl ga cho‘zilgan holatda. Shu nuqtadan o‘lchangan siljish uchun tebranish oddiy garmonik: og‘irlik kuchi faqat muvozanatni suradi. Deformatsiyalanmagan holat muvozanatdan Δl yuqorida.",
          "Δl = mg/k; ω = √(k/m); v = ω√(A² − x²), x = Δl.",
          "Δl = 0,5·10/200 = 0,025 m; ω = 20 rad/s; v = 20·√(0,04² − 0,025²) = 20·0,0312 ≈ 0,624 m/s. Tekshirish (pastki chetki nuqtadan energiya): prujina 0,065 m cho‘zilgan, k·0,065²/2 − mg·0,065 = 0,4225 − 0,325 = 0,0975 J = mv²/2 ⇒ v ≈ 0,624 m/s.",
          "Tik prujinali mayatnikda «x» ni doim muvozanatdan o‘lchang; agar A < Δl bo‘lsa, prujina hech qachon deformatsiyalanmagan holatga kelmaydi — shartning ma’nosini tekshirish kerak."),
      rasm=ch(svg(420, 240,
                  shift(110, 290, 30), prujina(200, 30, 200, 140, n=10), blok(180, 140, 40, 30, "m"),
                  nuqtali(140, 155, 180, 155), nuqtali(220, 155, 330, 155), T(335, 160, "muvozanat", anc="start", fs=13),
                  olcham(110, 125, 110, 155, "A", d=(-14, 4)), olcham(110, 155, 110, 185, "A", d=(-14, 4)),
                  nuqtali(100, 125, 160, 125), nuqtali(100, 185, 160, 185),
                  T(250, 70, "k = 200 N/m", anc="start", fs=14), T(250, 95, "A = 4 sm", anc="start", fs=14))))

# ------------------------------------------------------------------ 22 — murakkablashtirildi
B.asl(22, "murakkablashtirildi", 5, "fzi_050", ["K3", "K6", "K7", "K2"], asl_daraja=2,
      integ="Elastiklik kuchi (fzi_020): statik cho‘zilish + davrning massaga bog‘liqligi",
      sabab="Asl savol (T = 2π√(Δl/g)) 2-daraja, asl B varianti (0,444 s) asoslanmagan edi. Yangi shartda massa ham, bikrlik ham noma’lum: ikki holatni solishtirib (davr nisbati) massani, keyin statik cho‘zilishdan bikrlikni topish kerak.",
      fizik="Asl javob (0,314 s) to‘g‘ri edi. Yangi model: T ∝ √m ⇒ (m + Δm)/m = 4; k = mg/Δl.",
      mat="Yangi javob 40 N/m Python bilan; ikkinchi usul — T₁ = 2π√(Δl/g) = 0,314 s, T₂ = 0,628 s = 2π√(0,4/k) ⇒ k = 40 N/m.",
      savol=("Prujinaga osilgan yuk muvozanat holatida prujinani 2,5 sm ga cho‘zadi. Bu yukka massasi 300 g bo‘lgan yana bir "
             "yuk qo‘shilganda tik tebranishlar davri 2 marta ortdi. Prujina bikrligini toping. g = 10 m/s²."),
      ifoda="(0.3/(2**2-1))*10/0.025", birlik="N/m",
      xatolar=[("0.3*10/0.025", "davr 2 marta ortgani uchun massa ham 2 marta ortdi deb olish (m = 300 g)"),
               ("(0.3/3+0.3)*10/0.025", "2,5 sm cho‘zilishni umumiy massaga (400 g) tegishli deb olish"),
               ("(0.3/3)*10/2.5", "cho‘zilishni santimetrda qoldirish")],
      t2="4*pi**2*(0.1+0.3)/(2*2*pi*sqrt(0.025/10))**2",
      y=Y("Δl = 2,5 sm = 0,025 m (birinchi yuk bilan); Δm = 0,3 kg; T₂ = 2T₁; g = 10 m/s².",
          "Prujina bikrligi k.",
          "Davr massaning kvadrat ildiziga proporsional: davr 2 marta ortsa, massa 4 marta ortadi. Birinchi yukning massasini topgach, bikrlikni statik muvozanatdan aniqlaymiz.",
          "T = 2π√(m/k); (m + Δm)/m = (T₂/T₁)²; mg = kΔl.",
          "m + 0,3 = 4m ⇒ m = 0,1 kg. k = 0,1·10/0,025 = 40 N/m. Tekshirish: T₁ = 2π√(0,1/40) ≈ 0,314 s, T₂ = 2π√(0,4/40) ≈ 0,628 s = 2T₁ ✓.",
          "Nisbatlar usuli noma’lumlarni yo‘qotadi: k ni bilmay turib massani topamiz. Statik cho‘zilish faqat o‘sha yuk uchun berilganini e’tibordan qochirmang."),
      rasm=ch(svg(420, 240,
                  shift(40, 380, 30), prujina(120, 30, 120, 120, n=9), blok(100, 120, 40, 30, "m"),
                  nuqtali(60, 95, 100, 95), olcham(70, 95, 70, 120, "2,5 sm", d=(-30, 4)),
                  prujina(290, 30, 290, 150, n=11), blok(270, 150, 40, 30, "m"), blok(272, 180, 36, 26, "Δm", rang=U2),
                  T(350, 200, "300 g", anc="start", fs=14), T(120, 190, "T₁", fs=15), T(355, 100, "T₂ = 2T₁", fs=14))))

# ------------------------------------------------------------------ 23 — murakkablashtirildi
B.asl(23, "murakkablashtirildi", 5, "fzi_054", ["K1", "K3", "K7", "K8"], asl_daraja=2,
      integ="Rezonans + matematik mayatnik (fzi_051): davriy turtkilarning fazasi",
      sabab="Asl savol (ν₀ = √(g/L)/(2π)) 2-daraja — bitta formula. Yangi shartda rezonansning mohiyati tekshiriladi: turtkilar har safar bir xil fazada berilsa (ν₀/n chastotalarda) ham amplituda ortadi; nobutun nisbatda esa yo‘q.",
      fizik="Asl javob (0,318 Hz) to‘g‘ri edi. Yangi model: turtki har safar mayatnik bir xil holatda va bir xil yo‘nalishda harakatlanayotganda berilishi uchun turtkilar oralig‘i davrga karrali bo‘lishi kerak: τ = nT.",
      mat="Yangi javob 1,5ν₀ ≈ 0,477 Hz Python bilan; ν₀/2 va ν₀/3 da τ = 2T, 3T (butun), 1,5ν₀ da τ = 2T/3 (nobutun).",
      savol=("Uzunligi 2,5 m bo‘lgan arg‘imchoqni (uni matematik mayatnik deb hisoblang) ota bir xil yo‘nalishdagi qisqa "
             "turtkilar bilan o‘zgarmas chastotada turtadi; birinchi turtki arg‘imchoq otadan uzoqlasha boshlagan paytda berildi. "
             "Turtkilar chastotasi quyidagilardan qaysi biri bo‘lganda arg‘imchoq amplitudasi muntazam ortib bormaydi? g = 10 m/s²."),
      ifoda="1.5*sqrt(10/2.5)/(2*pi)", birlik="Hz",
      xatolar=[("sqrt(10/2.5)/(2*pi)", "faqat aynan xususiy chastotada amplituda ortadi deb, rezonans chastotasini «ortmaydigan» deb belgilashdagi chalkashlik"),
               ("sqrt(10/2.5)/(2*pi)/2", "har ikkinchi tebranishda berilgan turtki ham amplitudani oshirishini bilmaslik"),
               ("sqrt(10/2.5)/(2*pi)/3", "har uchinchi tebranishda berilgan turtki ham bir xil fazada ekanini sezmaslik")],
      t2="3/(4*pi*sqrt(2.5/10))",
      y=Y("L = 2,5 m, g = 10 m/s²; turtkilar bir xil yo‘nalishda, o‘zgarmas chastotada.",
          "Amplituda ortmaydigan turtish chastotasi.",
          "Turtki tebranish energiyasini oshirishi uchun u har safar mayatnik harakati yo‘nalishida berilishi kerak. Birinchi turtki to‘g‘ri fazada berilgan; keyingilari ham shunday bo‘lishi uchun turtkilar oralig‘i τ davrga karrali bo‘lishi lozim: τ = nT, ya’ni ν = ν₀/n.",
          "ν₀ = √(g/L)/(2π); amplituda ortadi ⇔ ν₀/ν — butun son.",
          "ν₀ = √4/(2π) ≈ 0,318 Hz. 0,318 Hz (n = 1), 0,159 Hz (n = 2), 0,106 Hz (n = 3) — turtkilar doim bir xil fazada. 0,477 Hz da τ = 2T/3: ikkinchi turtki mayatnik qaytib kelayotganda (harakatga qarshi) tushadi, turtkilar ta’siri o‘rtacha yo‘qoladi.",
          "Rezonans — majburlovchi kuch va tebranishning fazalari mos kelishi. Kuch ν₀ dan katta chastotada (1,5ν₀) berilsa ham amplituda o‘smaydi; ν₀/n chastotalarda esa o‘sadi, faqat sekinroq."),
      rasm=ch(svg(420, 240,
                  shift(90, 300, 26), L(170, 26, 170 + 150 * math.sin(math.radians(-18)), 26 + 150 * math.cos(math.radians(-18)), w=1.6),
                  L(230, 26, 230 + 150 * math.sin(math.radians(-18)), 26 + 150 * math.cos(math.radians(-18)), w=1.6),
                  L(170 + 150 * math.sin(math.radians(-18)) - 6, 26 + 150 * math.cos(math.radians(-18)),
                    230 + 150 * math.sin(math.radians(-18)) + 6, 26 + 150 * math.cos(math.radians(-18)), w=5, rang=U1),
                  nuqtali(200, 26, 200, 200), olcham(80, 26, 80, 168, "L = 2,5 m", d=(-42, 4)),
                  odam(330, 210), A(318, 160, 255, 160, rang=U2), T(330, 232, "ota", fs=13))))

# ------------------------------------------------------------------ 24 — murakkablashtirildi
B.asl(24, "murakkablashtirildi", 4, "fzi_056", ["K3", "K6", "K8"], asl_daraja=3,
      integ="Aks-sado + tekis harakat (fzi_008): ikki payt va ikki masofani farqlash",
      sabab="Asl savol (signal paytidagi masofa) 3-daraja. Yangi shartda aks-sado eshitilgan paytdagi masofa so‘raladi: o‘quvchi avval signal paytidagi masofani topib, so‘ng avtomobil bosgan yo‘lni hisobga olishi kerak.",
      fizik="Asl javob (360 m) to‘g‘ri edi. Yangi model: 2d = (c + v)t; aks-sado paytida masofa d − vt.",
      mat="Yangi javob 320 m Python bilan; ikkinchi usul — aks-sado paytidagi masofa d' = (c − v)t/2 = 320 m.",
      savol=("Avtomobil tik qoya tomon 20 m/s tezlik bilan tekis harakatlanib, signal berdi va aks-sadoni 2 s dan keyin "
             "eshitdi. Aks-sadoni eshitgan paytda avtomobil qoyadan qanday masofada bo‘lgan? Tovush tezligi 340 m/s."),
      ifoda="(340+20)*2/2-20*2", birlik="m",
      xatolar=[("(340+20)*2/2", "signal berilgan paytdagi masofani olish"),
               ("340*2/2", "avtomobilni harakatsiz deb, oddiy aks-sado formulasini qo‘llash"),
               ("340*2/2-20*2", "boshlang‘ich masofani avtomobil harakatini hisobga olmay topib, keyin uning yo‘lini ayirish")],
      t2="(340-20)*2/2",
      y=Y("v = 20 m/s, c = 340 m/s, t = 2 s; avtomobil qoyaga yaqinlashmoqda.",
          "Aks-sado eshitilgan paytdagi masofa d'.",
          "t vaqt ichida tovush qoyagacha borib, qaytib keladi; avtomobil esa shu vaqtda qoyaga vt ga yaqinlashadi. Tovush va avtomobil yo‘llari yig‘indisi boshlang‘ich masofaning ikki baravariga teng.",
          "ct + vt = 2d; d' = d − vt.",
          "d = (340 + 20)·2/2 = 360 m; d' = 360 − 40 = 320 m. Tekshirish: d' = (c − v)t/2 = 320·2/2 = 320 m.",
          "Harakatdagi kuzatuvchi masalalarida qaysi payt haqida so‘ralayotganini aniqlang: signal paytidagi va aks-sado paytidagi masofalar ct/2 ning ikki tomonida simmetrik joylashgan (360 va 320 m)."),
      rasm=ch(svg(460, 200,
                  zamin(20, 410, 170), qoya(410, 30, 180, chap=False), mashina(50, 170),
                  A(170, 100, 230, 100, rang=U1, matn="v = 20 m/s", dx=-30, dy=-12),
                  A(170, 135, 400, 135, rang=U2, dash="6 4"), A(400, 150, 170, 150, rang=U2, dash="6 4"),
                  T(290, 128, "c = 340 m/s", fs=14), T(290, 60, "t = 2 s", fs=14))))

# ------------------------------------------------------------------ 25
B.asl(25, "saqlandi", 4, "fzi_056", ["K3", "K5", "K2"], asl_daraja=4, t2="2*340*5000/(5000-340)",
      integ="Tovushning turli muhitlarda tarqalishi; qattiq jismda tovush tezligini o‘lchash g‘oyasi",
      fizik="Model to‘g‘ri: bir xil masofa, turli tezliklar; vaqtlar farqi 2 s.", mat=f"{TO}: 730 m; ikkinchi usul — L = Δt·v₁v₂/(v₂ − v₁).",
      y=Y("Δt = 2 s, havoda v₁ = 340 m/s, po‘latda v₂ = 5 000 m/s.",
          "Rels uzunligi L.",
          "Zarbadan ikki tovush chiqadi: biri rels bo‘ylab, ikkinchisi havo orqali; ikkalasi bir xil L masofani o‘tadi, lekin havodagisi kechikadi.",
          "L/v₁ − L/v₂ = Δt.",
          "L = 2/(1/340 − 1/5 000) = 2·340·5 000/4 660 ≈ 730 m.",
          "Tezliklar juda farq qilganda L ≈ v₁Δt (680 m) — birinchi yaqinlashish; aniq javob undan biroz katta bo‘lishi kerak."),
      xato={"B": "vaqtlar farqi o‘rniga yig‘indisini yozish: L/340 + L/5 000 = 2",
            "C": "relsdagi tovush vaqtini hisobga olmaslik: 340·2",
            "D": "faqat po‘latdagi tezlikni olish: 5 000·2"},
      rasm=ch(svg(480, 200,
                  R(40, 140, 360, 12, fill=FON), *[L(60 + 40 * i, 152, 60 + 40 * i, 162, w=4) for i in range(9)],
                  L(52, 100, 52, 136, w=3), R(38, 92, 28, 14, fill=S), odam(440, 152),
                  A(70, 80, 410, 80, rang=U2, dash="6 4"), T(240, 70, "havo: 340 m/s", fs=14),
                  T(240, 185, "po‘lat: 5 000 m/s", fs=14), olcham(40, 125, 400, 125, "L", d=(0, -6)))))

# ------------------------------------------------------------------ 26 — murakkablashtirildi
B.asl(26, "murakkablashtirildi", 5, "fzi_055", ["K3", "K6", "K7", "K8"], asl_daraja=3,
      integ="Mexanik to‘lqinlar + harakatning nisbiyligi (fzi_004): ikki noma’lumli tizim",
      sabab="Asl savol (λ berilgan, bitta tenglama) 3-daraja, asl A varianti (2 m/s) asoslanmagan edi. Yangi shartda λ ham, v ham noma’lum: ikki holat (to‘lqinga qarshi va to‘lqin bo‘ylab) tizim beradi, so‘ralayotgan kattalik — langardagi davr.",
      fizik="Asl javob (3 m/s) to‘g‘ri edi. Yangi model: λ = (v + u)t₁ = (v − u)t₂; T = λ/v.",
      mat="Yangi javob 2 s Python bilan; ikkinchi usul — u = v holatida T = 2t₁t₂/(t₁ + t₂) (garmonik o‘rtacha).",
      savol=("Qayiq to‘lqinlarga qarshi suvga nisbatan 1 m/s tezlik bilan suzganda to‘lqin cho‘qqilari unga har 1,5 s da "
             "uriladi, to‘lqinlar yo‘nalishida xuddi shunday tezlik bilan suzganda esa har 3 s da uriladi. Langarda turgan "
             "qayiqqa cho‘qqilar qanday vaqt oralig‘ida uriladi?"),
      ifoda="(lambda v: (v+1)*1.5/v)((1.5+3)/(3-1.5))", birlik="s",
      xatolar=[("(1.5+3)/2", "ikki davrning o‘rta arifmetigini olish"),
               ("3", "to‘lqin yo‘nalishidagi harakat langardagi holatdan farq qilmaydi deb olish"),
               ("1.5+3", "ikki davrni qo‘shish")],
      t2="2*1.5*3/(1.5+3)",
      y=Y("u = 1 m/s (qayiq, suvga nisbatan); qarshi harakatda t₁ = 1,5 s; bo‘ylab harakatda t₂ = 3 s.",
          "Langardagi urilishlar davri T.",
          "To‘lqin uzunligi λ qayiq harakatiga bog‘liq emas, faqat cho‘qqilarning qayiqqa nisbatan tezligi o‘zgaradi: qarshi harakatda v + u, bo‘ylab harakatda v − u.",
          "λ = (v + u)t₁ = (v − u)t₂; T = λ/v.",
          "1,5(v + 1) = 3(v − 1) ⇒ v = 3 m/s; λ = 4·1,5 = 6 m; T = 6/3 = 2 s. Tekshirish: (3 − 1)·3 = 6 m ✓.",
          "Bu yerda u = 1 m/s va v = 3 m/s bo‘lgani uchun T garmonik o‘rtacha 2t₁t₂/(t₁ + t₂) ga teng chiqdi — bu tasodif emas: 1/t₁ + 1/t₂ = 2v/λ = 2/T har qanday u da bajariladi."),
      rasm=ch(svg(460, 200,
                  suv(20, 110, 420, 85), sinus(20, 110, 420, 120, 12, ishora=-1, rang=U1, w=2),
                  P("M180 98 L280 98 L265 120 L195 120 Z", fill="#fff"), L(230, 98, 230, 60, w=2), PG([(232, 62), (232, 92), (262, 92)], fill=FON),
                  A(60, 40, 140, 40, rang=U1, matn="to‘lqin", dx=-40, dy=-10),
                  A(300, 40, 360, 40, rang=U2), A(300, 40, 240, 40, rang=U2), T(300, 30, "u = 1 m/s", fs=14),
                  T(330, 150, "qarshi: 1,5 s", fs=14, anc="start"), T(330, 175, "bo‘ylab: 3 s", fs=14, anc="start"))))

# ------------------------------------------------------------------ 27 — murakkablashtirildi
B.asl(27, "murakkablashtirildi", 5, "fzi_049", ["K1", "K3", "K7", "K8"], asl_daraja=3,
      integ="Matematik mayatnik (fzi_051): faza va tebranish yo‘nalishi",
      sabab="Asl savol (bir xil faza qayta tiklanishi, t = T₁T₂/(T₁ − T₂)) 3-daraja, asl A varianti (0,667 s) asoslanmagan edi. Yangi shartda qarama-qarshi yo‘nalish so‘raladi: muvozanatdan o‘tishlar yarim davrda takrorlanishi va yo‘nalish almashinishi tahlil qilinadi.",
      fizik="Asl javob (6 s) to‘g‘ri edi. Yangi model: mayatnik muvozanatdan har T/2 da o‘tadi, yo‘nalishi har safar almashadi; ikkala ketma-ketlikning umumiy payti — EKUK(0,75; 0,6) = 3 s.",
      mat="Yangi javob 3 s; ikkinchi usul — fazalar farqi π ga yetadigan payt: t/1,2 − t/1,5 = 1/2.",
      savol=("Davrlari 1,5 s va 1,2 s bo‘lgan ikki mayatnik bir paytda muvozanat holatidan bir xil yo‘nalishda o‘tdi. "
             "Shundan keyin eng kamida qancha vaqt o‘tgach ular muvozanat holatidan yana bir paytda, lekin qarama-qarshi "
             "yo‘nalishlarda o‘tadi?"),
      ifoda="0.5/(1/1.2-1/1.5)", birlik="s",
      xatolar=[("1/(1/1.2-1/1.5)", "fazalar farqi 2π ga yetadigan paytni — yana bir xil yo‘nalishda o‘tishni olish"),
               ("1.5*1.2", "davrlarni ko‘paytirish"),
               ("1.5+1.2", "davrlarni qo‘shish")],
      t2="4*0.75",
      y=Y("T₁ = 1,5 s, T₂ = 1,2 s; t = 0 da ikkalasi muvozanatdan bir xil yo‘nalishda o‘tmoqda.",
          "Qarama-qarshi yo‘nalishda bir paytda o‘tishning eng kichik vaqti.",
          "Har bir mayatnik muvozanat holatidan har yarim davrda o‘tadi va har safar yo‘nalishi almashadi. Bir paytda o‘tishlar — T₁/2 = 0,75 s va T₂/2 = 0,6 s ning umumiy karralilari; yo‘nalishlar esa yarim davrlar sonining juft-toqligiga bog‘liq.",
          "t = n₁·T₁/2 = n₂·T₂/2; n₁ va n₂ ning juft-toqligi har xil bo‘lsa — yo‘nalishlar qarama-qarshi. Yoki: 2πt/T₂ − 2πt/T₁ = π.",
          "0,75n₁ = 0,6n₂ ⇒ eng kichik: n₁ = 4, n₂ = 5, t = 3 s. n₁ juft (birinchisi boshlang‘ich yo‘nalishda), n₂ toq (ikkinchisi teskari yo‘nalishda) — shart bajariladi. Tekshirish: 3/1,2 − 3/1,5 = 2,5 − 2 = 0,5 ✓.",
          "Fazalar farqi tilida: bir xil faza — Δφ = 2π (6 s), qarama-qarshi faza — Δφ = π (3 s). Bu ikki mayatnikning «tepkilar» (bieniya) davri bilan bog‘liq: T_b = T₁T₂/(T₁ − T₂)."),
      rasm=ch(svg(400, 230,
                  shift(60, 340, 30), nuqta(140, 30), nuqta(270, 30), nuqtali(140, 30, 140, 225), nuqtali(270, 30, 270, 180),
                  mayatnik(140, 30, 180, 0), mayatnik(270, 30, 144, 0, rang=U2),
                  A(152, 210, 192, 210, rang=U1), A(282, 174, 322, 174, rang=U2),
                  T(105, 120, "T₁ = 1,5 s", fs=14, anc="end"), T(330, 120, "T₂ = 1,2 s", fs=14, anc="start"))))

# ------------------------------------------------------------------ 28
B.asl(28, "saqlandi", 4, "fzi_053", ["K4", "K1", "K2"], asl_daraja=4, t2="sqrt(2*(8e-3-8e-3*(2/4)**2)/0.1)",
      integ="Grafik tahlil + mexanik energiyaning saqlanishi (fzi_037)",
      fizik="Grafik va javob mos: E_p = 0,5x² mJ (x sm da), E = 8 mJ.", mat=f"{TO}: 0,346 m/s; ikkinchi usul — E_p = E(x/A)².",
      y=Y("m = 0,1 kg; grafikdan: A = 4 sm da E_p = 8 mJ, x = 2 sm da E_p = 2 mJ.",
          "x = 2 sm dagi tezlik v.",
          "Ishqalanish yo‘q — to‘liq mexanik energiya o‘zgarmas va chetki nuqtadagi potensial energiyaga teng.",
          "E = E_p(A); E_k = E − E_p(x); v = √(2E_k/m).",
          "E_k = 8 − 2 = 6 mJ; v = √(2·0,006/0,1) = √0,12 ≈ 0,346 m/s.",
          "Grafikdan qiymat olishda parabola ekanini hisobga oling: x ikki marta kamaysa, E_p to‘rt marta kamayadi."),
      xato={"B": "kinetik energiyani x = 2 sm dagi potensial energiyaga (2 mJ) teng deb olish",
            "C": "E_p ni siljishga chiziqli bog‘liq deb, 4 mJ olish",
            "D": "to‘liq energiyani kinetik energiya deb olish — bu muvozanatdagi eng katta tezlik"})

# ------------------------------------------------------------------ 29 — murakkablashtirildi
B.asl(29, "murakkablashtirildi", 4, "fzi_051", ["K1", "K3", "K6", "K8"], asl_daraja=2,
      integ="Erkin tushish tezlanishi (fzi_018) + mayatnikli soatning ishlash tamoyili",
      sabab="Asl savol (T ∝ 1/√g) 2-daraja — bitta nisbat, asl C varianti (6 s) asoslanmagan edi. Yangi shartda davr o‘zgarishi soat ko‘rsatkichiga aylantiriladi: soat haqiqiy vaqtni emas, tebranishlar sonini sanashini tushunish kerak.",
      fizik="Asl javob (4,9 s) to‘g‘ri edi. Yangi model: soat har tebranishni T₀ deb sanaydi; Oyda T = T₀√6, ko‘rsatkich t·T₀/T.",
      mat="Yangi javob 60/√6 ≈ 24,5 min Python bilan; ikkinchi usul — tebranishlar soni N = 3 600/(2√6) ≈ 735, ko‘rsatkich N·2 s.",
      savol=("Yerda aniq yuradigan mayatnikli soat Oyga olib borildi. Oyda erkin tushish tezlanishi Yerdagidan 6 marta kichik. "
             "Haqiqiy vaqt bo‘yicha 1 soat o‘tganda bu soat necha minutni ko‘rsatadi?"),
      ifoda="60/sqrt(6)", birlik="min",
      xatolar=[("60/6", "davrni g ga teskari proporsional deb, ildizni unutish"),
               ("60*sqrt(6)", "davr ortgani uchun soat tez yuradi deb, nisbatni teskari olish"),
               ("60", "mayatnikli soat ham prujinali soat kabi g ga bog‘liq emas deb o‘ylash")],
      t2="(3600/(2*sqrt(6)))*2/60",
      y=Y("g_Oy = g/6; haqiqiy vaqt t = 1 soat = 60 min.",
          "Soat ko‘rsatadigan vaqt t'.",
          "Mayatnikli soat tebranishlar sonini sanaydi va har birini Yerdagi davr T₀ ga teng deb hisoblaydi. Oyda davr T = 2π√(L/g_Oy) katta, shuning uchun tebranishlar kam bo‘ladi va soat sekin yuradi.",
          "T/T₀ = √(g/g_Oy) = √6; t' = N·T₀ = (t/T)·T₀ = t/√6.",
          "t' = 60/√6 ≈ 60/2,449 ≈ 24,5 min. Tekshirish: T₀ = 2 s bo‘lsa, T ≈ 4,9 s, N = 3 600/4,9 ≈ 735, t' = 735·2 = 1 470 s ≈ 24,5 min.",
          "Soat sekin yuradi — ko‘rsatkich haqiqiy vaqtdan kichik. Prujinali (balansirli) soat esa Oyda ham aniq yuradi, chunki uning davri g ga bog‘liq emas."),
      rasm=ch(svg(420, 220,
                  C(80, 80, 45, fill="#E8E9F2"), C(65, 65, 8, fill="#D5D7E6", w=1), C(95, 95, 6, fill="#D5D7E6", w=1),
                  T(80, 150, "Oy: g/6", fs=14),
                  R(200, 25, 90, 180, rx=8, fill=FON), C(245, 70, 30), L(245, 70, 245, 50, w=2), L(245, 70, 260, 76, w=2),
                  mayatnik(245, 105, 75, 12), T(320, 115, "1 soat → ?", anc="start", fs=14))))

# ------------------------------------------------------------------ 30
B.asl(30, "saqlandi", 4, "fzi_055", ["K3", "K1", "K2"], asl_daraja=4, t2="30*4.5*8/(8-4.5)",
      integ="Bo‘ylama va ko‘ndalang to‘lqinlar; seysmologiyada masofani aniqlash",
      fizik="Model to‘g‘ri: to‘lqinlar bir paytda chiqadi, bir xil masofani turli tezlikda o‘tadi.",
      mat=f"{TO}: 309 km; ikkinchi usul — L = Δt·v₁v₂/(v₁ − v₂).",
      y=Y("Bo‘ylama to‘lqin v₁ = 8 km/s, ko‘ndalang to‘lqin v₂ = 4,5 km/s; kechikish Δt = 30 s.",
          "O‘choqqacha masofa L.",
          "Ikki to‘lqin o‘choqdan bir paytda chiqadi va bir xil L masofani o‘tadi; sekinroq ko‘ndalang to‘lqin Δt ga kech keladi.",
          "L/v₂ − L/v₁ = Δt.",
          "L = 30/(1/4,5 − 1/8) = 30·4,5·8/3,5 ≈ 309 km.",
          "Bitta stansiya faqat masofani beradi; o‘choqning joyi uch stansiyadan chizilgan aylanalarning kesishgan nuqtasida."),
      xato={"A": "tezliklar ayirmasini vaqtga ko‘paytirish: (8 − 4,5)·30",
            "B": "faqat ko‘ndalang to‘lqin tezligini olish: 4,5·30",
            "C": "faqat bo‘ylama to‘lqin tezligini olish: 8·30"},
      rasm=ch(svg(460, 190,
                  L(20, 60, 440, 60, w=2.5), suv(20, 61, 420, 120, fill="#EFE9DF"), PG([(370, 60), (384, 30), (398, 60)], fill=FON),
                  T(384, 22, "stansiya", fs=13), C(80, 150, 7, fill=U2, rang=U2), T(80, 177, "o‘choq", fs=13),
                  A(92, 140, 370, 70, rang=U1), A(92, 152, 380, 76, rang=U2, dash="6 4"),
                  T(200, 92, "8 km/s", fs=14, rang=U1), T(290, 140, "4,5 km/s", fs=14, rang=U2))))

# ================================================================== yangi savollar (qamrov)
_lam, _amp = 4, 2
B.yangi(("Ko‘ndalang to‘lqin x o‘qining musbat yo‘nalishida tarqalmoqda. Grafikda ip shaklining t = 0 (1-chiziq) va t = 0,5 s "
         "(2-chiziq) paytlardagi ko‘rinishi berilgan; shu vaqt ichida to‘lqin bir to‘lqin uzunligidan kichik masofaga siljigan. "
         "To‘lqin chastotasini toping."),
        "fzi_055", ["K4", "K1", "K8"], daraja=5, ifoda="(1/0.5)/4", birlik="Hz",
        xatolar=[("(3/0.5)/4", "to‘lqin yo‘nalishini teskari olib, siljishni 3 m deb hisoblash"),
                 ("1/0.5", "to‘lqin tezligini (m/s) chastota deb yozish"),
                 ("(1/0.5)/8", "grafikdagi ikki to‘lqinni bitta deb, λ = 8 m olish")],
        t2="1/(4*0.5)", integ="Grafik tahlil: to‘lqin profili, tarqalish yo‘nalishi va siljish",
        sabab="fzi_055 da to‘lqin profili grafigini tahlil qiluvchi savol yo‘q edi (K4).",
        y=Y("Grafikdan: λ = 4 m, A = 2 sm; t = 0,5 s da profil o‘ngga 1 m (yoki chapga 3 m) siljigan ko‘rinadi; to‘lqin musbat yo‘nalishda tarqaladi, siljish < λ.",
            "To‘lqin chastotasi ν.",
            "Sinusoidal profil tarqalganda o‘z shaklini saqlab, tarqalish yo‘nalishida siljiydi. Grafikdagi siljish λ ga karrali noaniqlikka ega, shuning uchun yo‘nalish va «siljish < λ» sharti bitta qiymatni tanlaydi.",
            "v = Δx/Δt; ν = v/λ (yoki Δt = (Δx/λ)T).",
            "Musbat yo‘nalishda Δx = 1 m; v = 1/0,5 = 2 m/s; ν = 2/4 = 0,5 Hz. Tekshirish: Δx = λ/4 ⇒ Δt = T/4 ⇒ T = 2 s, ν = 0,5 Hz.",
            "Profil grafigida avval λ ni o‘lchang (qo‘shni ikki cho‘qqi orasi), keyin bitta cho‘qqining siljishini tarqalish yo‘nalishi bo‘yicha kuzating; shart bo‘lmasa javob bir qiymatli bo‘lmasdi."),
        rasm={"tur": "grafik", "x": "x, m", "y": "y, sm", "x_min": 0, "x_max": 8, "y_min": -3, "y_max": 3, "qadam_x": 1,
              "qadam_y": 1, "chiziqlar": [
                  {"nuqtalar": [[round(i * 0.25, 2), round(_amp * math.sin(2 * math.pi * i * 0.25 / _lam), 3)] for i in range(33)], "nom": "1"},
                  {"nuqtalar": [[round(i * 0.25, 2), round(_amp * math.sin(2 * math.pi * (i * 0.25 - 1) / _lam), 3)] for i in range(33)], "nom": "2"}]})

B.yangi(("Erkin tushish tezlanishini aniqlash uchun mayatnik ipining uzunligi l osilish nuqtasidan sharchaning yuqori "
         "nuqtasigacha o‘lchandi; sharcha radiusi o‘lchanmadi. l = 0,30 m da 20 ta tebranish 23,7 s, l = 0,80 m da 37,0 s davom "
         "etdi. Bu o‘lchovlardan g ning eng ishonchli qiymatini toping."),
        "fzi_051", ["K5", "K4", "K6", "K8"], daraja=5, ifoda="4*pi**2*(0.80-0.30)/((37.0/20)**2-(23.7/20)**2)", birlik="m/s²",
        xatolar=[("4*pi**2*0.80/(37.0/20)**2", "bitta o‘lchovdan g = 4π²l/T² — sharcha radiusini hisobga olmaslik (l = 0,80 m)"),
                 ("4*pi**2*0.30/(23.7/20)**2", "bitta o‘lchovdan g = 4π²l/T² — sharcha radiusini hisobga olmaslik (l = 0,30 m)"),
                 ("4*pi**2*(0.80-0.30)/((37.0-23.7)/20)**2", "farqlar usulida davrlar kvadratlari farqi o‘rniga davrlar farqining kvadratini olish")],
        t2="4*pi**2*0.5/(1.85*1.85-1.185*1.185)", integ="Tajriba: matematik mayatnik bilan g ni o‘lchash, sistematik xatoni yo‘qotish",
        sabab="Bo‘limda eksperimental vaziyat (K5) yetarli emas edi; laboratoriya ishi — mayatnik yordamida g ni aniqlash, noma’lum tuzatmani farqlar usuli bilan yo‘qotish.",
        y=Y("l₁ = 0,30 m, 20T₁ = 23,7 s; l₂ = 0,80 m, 20T₂ = 37,0 s; haqiqiy uzunlik L = l + r, r noma’lum.",
            "Erkin tushish tezlanishi g.",
            "Mayatnik uzunligi osilish nuqtasidan sharcha markazigacha o‘lchanadi. Noma’lum r har ikki o‘lchovda bir xil — sistematik xato. Ikki tenglamani ayirsak, r yo‘qoladi.",
            "T² = 4π²(l + r)/g ⇒ T₂² − T₁² = 4π²(l₂ − l₁)/g.",
            "T₁ = 1,185 s, T₂ = 1,85 s; T₂² − T₁² = 3,4225 − 1,4042 = 2,0183 s². g = 4π²·0,5/2,0183 ≈ 9,78 m/s². (Shundan r = gT₁²/(4π²) − l₁ ≈ 0,05 m.)",
            "T²(l) grafigi to‘g‘ri chiziq: uning qiyaligi 4π²/g, l o‘qini kesgan nuqtasi esa −r. Qiyalik bo‘yicha o‘lchash sistematik xatoni avtomatik yo‘qotadi; bitta o‘lchovli natijalar (9,23 va 8,43) bir-biriga ham mos kelmaydi — bu xato belgisi."),
        rasm=ch(svg(480, 250,
                    shift(40, 200, 30), L(60, 30, 60, 235, w=3), zamin(30, 200, 235), nuqta(130, 30),
                    L(130, 30, 130, 160, w=1.6), C(130, 178, 18, fill=U1, rang=U1), olcham(160, 30, 160, 160, "l", d=(10, 4)),
                    T(88, 214, "r = ?", fs=13),
                    R(240, 60, 220, 120, fill="#fff"), L(240, 100, 460, 100, w=1.2), L(240, 140, 460, 140, w=1.2), L(330, 60, 330, 180, w=1.2),
                    T(285, 86, "l, m", fs=14), T(395, 86, "20T, s", fs=14), T(285, 126, "0,30", fs=14), T(395, 126, "23,7", fs=14),
                    T(285, 166, "0,80", fs=14), T(395, 166, "37,0", fs=14))))

B.yangi(("Ikki uchi mahkamlangan, uzunligi 0,6 m bo‘lgan torda turg‘un to‘lqinlar hosil bo‘ladigan ikki qo‘shni rezonans "
         "chastotasi 420 Hz va 560 Hz. Tor bo‘ylab to‘lqinning tarqalish tezligini toping."),
        "fzi_055", ["K1", "K3", "K7", "K8"], daraja=5, ifoda="2*0.6*(560-420)", birlik="m/s",
        xatolar=[("4*0.6*(560-420)", "bir uchi berk quvur formulasini (ν₁ = v/4L) qo‘llash"),
                 ("2*0.6*420", "420 Hz ni asosiy ton (birinchi garmonika) deb olish"),
                 ("0.6*(560-420)", "asosiy tonda to‘lqin uzunligini tor uzunligiga teng deb olish (λ = L)")],
        t2="560*2*0.6/4", integ="Turg‘un to‘lqinlar: torning xususiy chastotalari (garmonikalar)",
        sabab="fzi_055 da turg‘un to‘lqin (tor) savoli yo‘q edi; garmonikalar raqamini qo‘shni chastotalardan aniqlash — yangi yondashuv.",
        y=Y("Tor uzunligi L = 0,6 m, ikki uchi mahkamlangan; qo‘shni rezonanslar ν_n = 420 Hz, ν_{n+1} = 560 Hz.",
            "To‘lqin tezligi v.",
            "Ikki uchi mahkamlangan torda uchlarda tugun bo‘ladi, torga butun sondagi yarim to‘lqin joylashadi: L = nλ/2. Rezonans chastotalari asosiy ton chastotasiga karrali, qo‘shnilar farqi esa asosiy tonga teng.",
            "ν_n = n·v/(2L); ν_{n+1} − ν_n = v/(2L).",
            "Asosiy ton ν₁ = 560 − 420 = 140 Hz (420 = 3·140, 560 = 4·140 — 3- va 4-garmonikalar). v = 2Lν₁ = 2·0,6·140 = 168 m/s. Tekshirish: 4-garmonikada λ = 2L/4 = 0,3 m, v = 0,3·560 = 168 m/s.",
            "Qo‘shni ikki chastota garmonika raqamini bilmasdan asosiy tonni beradi. Agar chastotalar nisbati toq sonlar nisbati (3 : 5) bo‘lsa, bir uchi berk quvur bo‘lardi — formula tanlashni shu orqali tekshiring."),
        rasm=ch(svg(460, 160,
                    devor(60, 50, 120), devor(400, 50, 120, chap=False), L(60, 85, 400, 85, w=2.5, rang=U1),
                    olcham(60, 135, 400, 135, "L = 0,6 m", d=(0, -6)), T(230, 35, "rezonanslar: 420 Hz va 560 Hz", fs=14))))

B.yoz()
