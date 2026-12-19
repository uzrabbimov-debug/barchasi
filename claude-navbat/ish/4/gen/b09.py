# -*- coding: utf-8 -*-
"""9-bo‘lim. ELEKTROSTATIKA — audit, takomillashtirish va chizmalar."""
from k import *

B = Bolim(9)
TO = "Tekshiruv ifodasi qayta hisoblandi"

# ------------------------------------------------------------------ rangli uslub (TEST_SPEC «RANGLI USLUB»)
QZ, KK, YS, FE, JF, DI = "#D64545", "#1F6FD1", "#1E9E5A", "#0E8C8C", "#E8ECF8", "#F4E8CC"
KUL = "#8A8FB0"


def _mk(i, c):
    return (f"<marker id='{i}' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='7' markerHeight='7' "
            f"orient='auto-start-reverse'><path d='M0 0 L10 5 L0 10 z' fill='{c}'/></marker>")


D9 = "<defs>" + _mk("q9", QZ) + _mk("k9", KK) + _mk("y9", YS) + _mk("e9", FE) + "</defs>"
_MK = {QZ: "q9", KK: "k9", YS: "y9", FE: "e9", S: "oq", U1: "ok", U2: "os"}


def sv(w, h, *q):
    return ch(svg(w, h, D9, *q))


def ar(x1, y1, x2, y2, rang=QZ, matn=None, dx=0, dy=-8, anc="middle", w=2.2, dash=None, fs=15):
    """Rangli strelka: kuch — QZ, tezlik — KK, E — FE."""
    s = (f"<line x1='{x1:g}' y1='{y1:g}' x2='{x2:g}' y2='{y2:g}' stroke='{rang}' stroke-width='{w}' "
         f"marker-end='url(#{_MK[rang]})'" + (f" stroke-dasharray='{dash}'" if dash else "") + "/>")
    if matn:
        s += T(x2 + dx, y2 + dy, matn, anc=anc, rang=rang, fs=fs)
    return s


def zr(x, y, ish="+", nom=None, d=(0, -22), r=13, fs=14):
    """Nuqtaviy zaryad (ishorasi ichida)."""
    s = C(x, y, r, fill=JF) + T(x, y + 6, ish, fs=18, b=True)
    if nom:
        s += T(x + d[0], y + d[1], nom, fs=fs)
    return s


def lab(x, y, s, fs=12, rang=S):
    """Oq fonli yozuv (chiziq ustida o‘qilishi uchun)."""
    w = len(s) * fs * 0.6 + 6
    return R(x - w / 2, y - fs + 1, w, fs + 4, rang="#fff", fill="#fff", sw=0) + T(x, y, s, fs=fs, rang=rang)


def plast(x1, y1, x2, y2, w=5):
    return L(x1, y1, x2, y2, w=w)


def kv_zaryad(ishoralar):
    """Tomoni 160 px kvadrat uchlarida zaryadlar: (chap-yuqori, o‘ng-yuqori, o‘ng-past, chap-past)."""
    uch = [(160, 40), (320, 40), (320, 200), (160, 200)]
    s = R(160, 40, 160, 160, fill="none") + nuqtali(160, 40, 320, 200) + nuqtali(320, 40, 160, 200)
    for (x, y), i in zip(uch, ishoralar):
        s += zr(x, y, i)
    return s + nuqta(240, 120) + T(240, 146, "O", fs=14) + olcham(355, 40, 355, 200, "a = 10 sm", d=(42, 4)) \
        + T(30, 125, "|q| = 1 nC", anc="start", fs=14)


# ------------------------------------------------------------------ 1 — murakkablashtirildi
B.asl(1, "murakkablashtirildi", 4, "fzi_077", ["K1", "K2", "K6"], asl_daraja=2,
      integ="Zaryadning saqlanish qonuni + Kulon qonuni (fzi_078) + kvadrat tenglama",
      sabab=("Asl savol bir qadamli (tekkizish → zaryad o‘rtachasi → kuch nisbati), 2-daraja. Teskari masala qo‘yildi: "
             "ikki kuch bo‘yicha boshlang‘ich zaryadlarni tiklash — zaryad saqlanishi va Kulon qonunidan tenglamalar tizimi."),
      fizik=("Asl javob (0,3 N) to‘g‘ri edi, asl D (1,2 N) — modullarni qo‘shish xatosi. Yangi model: q₁q₂ = −F₁r²/k, "
             "((q₁ + q₂)/2)² = F₂r²/k; ildizlar 6 va −2 μC (yoki −6 va 2 μC) — katta modul bir qiymatli."),
      mat=f"{TO}: 6 μC; ikkinchi usul — |q₁| = |q₁q₂|/|q₂| = 12/2.",
      savol=("Bir xil o‘lchamli ikki metall sharcha bir-biridan 30 sm masofada 1,2 N kuch bilan tortishadi. Sharchalar "
             "bir-biriga tekkizilib, avvalgi masofaga qaytarilgach, ular 0,4 N kuch bilan itarisha boshladi. Sharchalardan "
             "birining boshlang‘ich zaryadi moduli ikkinchisinikidan katta edi. Shu katta zaryad modulini toping. "
             "k = 9·10⁹ N·m²/C²."),
      ifoda="(2*sqrt(0.4*0.09/9e9)+sqrt(4*0.4*0.09/9e9+4*1.2*0.09/9e9))/2*1e6", birlik="μC",
      xatolar=[("2*sqrt(0.4*0.09/9e9)*1e6", "tekkizilgandan keyingi umumiy zaryad (q₁ + q₂) — bitta sharchaning boshlang‘ich zaryadi emas"),
               ("sqrt(1.2*0.09/9e9)*1e6", "zaryadlar modullarini teng deb, faqat birinchi kuchdan |q| = r√(F₁/k) ni topish"),
               ("(sqrt(64)-4)/2", "kvadrat tenglamaning ikkinchi ildizi — kichik zaryad moduli")],
      t2="1.2*0.09/9e9/2e-6*1e6",
      y=Y("r = 0,3 m; tekkizishdan oldin F₁ = 1,2 N (tortishish), keyin F₂ = 0,4 N (itarishish); k = 9·10⁹ N·m²/C².",
          "Katta boshlang‘ich zaryad moduli |q₁|.",
          "Tortishish — zaryadlar ishorasi har xil. Bir xil sharchalar tekkizilganda umumiy zaryad saqlanadi va teng bo‘linadi: har birida (q₁ + q₂)/2.",
          "F₁ = k|q₁q₂|/r², F₂ = k((q₁ + q₂)/2)²/r²; q₁ va q₂ — kvadrat tenglama ildizlari.",
          "|q₁q₂| = F₁r²/k = 1,2·0,09/9·10⁹ = 12·10⁻¹² C², demak q₁q₂ = −12 μC². (q₁ + q₂)/2 = r√(F₂/k) = 0,3·√(0,4/9·10⁹) = 2 μC, ya’ni q₁ + q₂ = 4 μC. t² − 4t − 12 = 0 ⇒ t = 6 va t = −2 (μC). Katta modul 6 μC.",
          "Zaryadlar yig‘indisi va ko‘paytmasi ma’lum bo‘lsa, ular Viyet teoremasi bo‘yicha kvadrat tenglamaning ildizlari; ishora shartidan (tortishish) ko‘paytma manfiy olinadi."),
      rasm=sv(480, 220,
              T(240, 24, "oldin: F₁ = 1,2 N, tortishish", fs=14),
              T(240, 46, "tekkizib qaytarilgach: F₂ = 0,4 N, itarishish", fs=14),
              zamin(20, 460, 175), L(140, 175, 140, 112, w=3), L(340, 175, 340, 112, w=3),
              C(140, 96, 16, fill=JF), C(340, 96, 16, fill=JF), T(112, 101, "q₁", anc="end"), T(368, 101, "q₂", anc="start"),
              ar(158, 96, 212, 96, QZ, "F₁", dy=-10), ar(322, 96, 268, 96, QZ, "F₁", dy=-10),
              olcham(140, 145, 340, 145, "r = 30 sm", d=(0, -8))))

# ------------------------------------------------------------------ 2 — murakkablashtirildi
B.asl(2, "murakkablashtirildi", 5, "fzi_078", ["K1", "K3", "K7"], asl_daraja=3,
      integ="Kulon qonuni + uch jism muvozanati (statika)",
      sabab=("Asl savol (uchinchi zaryadga kuch nol bo‘ladigan nuqta) 3-daraja. Yangi shart: uchala zaryad ham muvozanatda "
             "bo‘lishi kerak — joyidan tashqari uchinchi zaryadning kattaligi va ishorasini ham topish."),
      fizik=("Asl javob (10 sm) to‘g‘ri. Yangi model: q₃ joyi 10 sm (o‘zining kuchlari muvozanati), kattaligi esa +q zaryad "
             "muvozanatidan: |q₃| = 4q·(10/30)² = 4q/9, ishorasi manfiy. +4q ning muvozanati ham shu qiymatni beradi."),
      mat=f"{TO}: −4 nC; ikkinchi usul — +4q zaryad muvozanati: |q₃| = q·(20/30)².",
      savol=("Bir-biridan 30 sm masofada +9 nC va +36 nC li nuqtaviy zaryadlar joylashgan; ular mahkamlanmagan. Uchinchi "
             "zaryad ularni tutashtiruvchi to‘g‘ri chiziqqa shunday qo‘yildiki, uchala zaryad ham muvozanatda bo‘ldi. "
             "Uchinchi zaryadni toping."),
      ifoda="-4/9*9", birlik="nC",
      xatolar=[("4/9*9", "ishora xatosi: musbat q₃ chetki zaryadlarni itarib, ularning muvozanatini buzadi"),
               ("-4/3*9", "masofalar nisbatini kvadratga oshirmaslik: |q₃| = 4q·(10/30)"),
               ("-16/9*9", "+9 nC zaryad muvozanatida q₃ gacha masofani 20 sm deb olish")],
      t2="-9*(0.2/0.3)**2",
      y=Y("q = +9 nC, 4q = +36 nC, ular orasidagi masofa 30 sm; zaryadlar erkin, uchala zaryad muvozanatda.",
          "Uchinchi zaryad q₃ (kattaligi va ishorasi).",
          "Har bir zaryadga qolgan ikkitasining Kulon kuchlari ta’sir qiladi. q₃ ning muvozanati uning joyini, chetki zaryadlarning muvozanati esa q₃ ning kattaligi va ishorasini belgilaydi.",
          "q₃ uchun: kq/x² = k·4q/(l − x)²; q uchun: k|q₃|q/x² = k·4q·q/l².",
          "(l − x)/x = 2 ⇒ x = 10 sm (q dan). q zaryadni 4q itaradi, demak q₃ uni tortishi kerak — q₃ manfiy. |q₃| = 4q·x²/l² = 36·(10/30)² = 4 nC. Tekshirish (4q ning muvozanati): k|q₃|·4q/0,2² = kq·4q/0,3² ⇒ |q₃| = 9·(0,2/0,3)² = 4 nC ✓. Javob: q₃ = −4 nC.",
          "Erkin zaryadlar tizimining muvozanati uchun har bir zaryad alohida tekshiriladi; o‘rtadagi zaryad chetkilarga qarama-qarshi ishorali bo‘lishi shart (muvozanat esa beqaror)."),
      rasm=sv(480, 170,
              L(40, 90, 440, 90, w=1.4, rang=KUL, dash="5 4"),
              zr(80, 90, "+", "+9 nC", (0, -24)), zr(400, 90, "+", "+36 nC", (0, -24)),
              C(190, 90, 9, fill=JF), T(190, 66, "q₃ = ?", fs=14),
              olcham(80, 118, 190, 118, "x", d=(0, -6)), olcham(80, 145, 400, 145, "30 sm", d=(0, -6))))

# ------------------------------------------------------------------ 3 — tahrirlandi (adashtiruvchi)
B.asl(3, "tahrirlandi", 4, "fzi_078", ["K3", "K6", "K2"], asl_daraja=4,
      integ="Kulon qonuni + kuchlar muvozanati (statika)",
      sabab="Asl D variant (0,4 μC) hech qanday tipik xatodan kelib chiqmaydi; o‘rniga Kulon kuchini ip tarangligi mg/cos 45° ga tenglash xatosi (0,238 μC) qo‘yildi.",
      fizik="Model to‘g‘ri: har bir ip vertikal bilan 45°; F = mg·tg 45°, r = 2l sin 45° = 0,2 m.",
      mat=f"{TO}: 0,2 μC; ikkinchi usul — q = 2l sin α·√(mg tg α/k).",
      var={"D": "0,238 μC"},
      t2="2*0.1*sqrt(2)*sin(radians(45))*sqrt(0.9e-3*10*tan(radians(45))/9e9)*1e6",
      y=Y("m = 0,9 g = 9·10⁻⁴ kg, l = 10√2 sm ≈ 0,141 m, iplar orasidagi burchak 90°, k = 9·10⁹ N·m²/C², g = 10 m/s².",
          "Har bir sharcha zaryadi q.",
          "Sharcha uchta kuch ta’sirida muvozanatda: og‘irlik kuchi mg, ip tarangligi T va Kulon itarishish kuchi F (gorizontal).",
          "F = mg·tg α, α = 45°; r = 2l sin α; F = kq²/r².",
          "F = 9·10⁻⁴·10·1 = 9·10⁻³ N. r = 2·0,1√2·(√2/2) = 0,2 m. q = r√(F/k) = 0,2·√(9·10⁻³/9·10⁹) = 0,2·10⁻⁶ C = 0,2 μC.",
          "Kuchlar uchburchagi chizilsa, F/mg = tg α darhol ko‘rinadi; sharchalar orasidagi masofa ip uzunligi emas, vatar 2l sin α."),
      xato={"A": "r ni 2l sin α o‘rniga l sin α = 0,1 m deb olish (masofaning yarmi)",
            "B": "sharchalar orasidagi masofani ip uzunligiga teng deb olish",
            "D": "Kulon kuchini ip tarangligi T = mg/cos 45° ga teng deb olish"},
      rasm=sv(480, 230,
              shift(190, 290, 30), L(240, 30, 148, 122), L(240, 30, 332, 122),
              C(148, 122, 10, fill=JF), C(332, 122, 10, fill=JF), yoy(240, 30, 34, 225, 315, nom="90°"),
              T(184, 70, "l", anc="end", it=True),
              ar(342, 122, 400, 122, QZ, "F", dx=8, dy=5, anc="start"), ar(332, 133, 332, 192, QZ, "mg", dx=10, dy=0, anc="start"),
              ar(325, 115, 296, 86, QZ, "T", dx=10, dy=-4, anc="start"),
              T(30, 215, "m = 0,9 g;  l = 10√2 sm", anc="start", fs=14)))

# ------------------------------------------------------------------ 4
B.asl(4, "saqlandi", 4, "fzi_079", ["K1", "K2", "K3"], asl_daraja=4, t2="sqrt(2)*2*9e9*1e-9/(0.1**2/2)",
      integ="Superpozitsiya prinsipi + vektorlarni qo‘shish",
      fizik="Model to‘g‘ri: har bir diagonaldagi +q va −q maydonlari markazda bir tomonga yo‘nalib qo‘shiladi; diagonallar perpendikulyar.",
      mat=f"{TO}: 5 090 V/m; ikkinchi usul — tashkil etuvchilar: E_y = 4E₀ cos 45° = 4·1800·0,707 ≈ 5 090 V/m, E_x = 0.",
      y=Y("Kvadrat tomoni a = 0,1 m, |q| = 1 nC; bir tomondagi ikki uchda +q, qarshi tomonda −q; k = 9·10⁹ N·m²/C².",
          "Markazdagi maydon kuchlanganligi E.",
          "Superpozitsiya prinsipi: natijaviy maydon — har bir zaryad maydonining vektor yig‘indisi. Markazgacha masofa a/√2.",
          "E₀ = kq/(a²/2); diagonal bo‘yicha +q va −q maydonlari qo‘shiladi: 2E₀; ikki diagonal perpendikulyar: E = 2E₀√2.",
          "E₀ = 9·10⁹·10⁻⁹/0,005 = 1800 V/m. Har bir diagonal 3600 V/m beradi; E = 3600·√2 ≈ 5 090 V/m, manfiy zaryadlar tomonga yo‘nalgan.",
          "Avval zaryadlarni juftlab (diagonal bo‘ylab) qo‘shing — so‘ng ikki perpendikulyar vektorni Pifagor bilan birlashtiring."),
      xato={"A": "to‘rt maydon modulini arifmetik qo‘shish: 4E₀ — yo‘nalishlar hisobga olinmagan",
            "C": "faqat bitta diagonal juftining maydoni 2E₀",
            "D": "simmetriya tufayli nol deb olish — bu faqat barcha zaryadlar bir xil ishorali bo‘lganda to‘g‘ri"},
      rasm=sv(480, 240, kv_zaryad(["+", "+", "−", "−"])))

# ------------------------------------------------------------------ 5 — murakkablashtirildi
B.asl(5, "murakkablashtirildi", 5, "fzi_080", ["K1", "K3", "K7", "K8"], asl_daraja=3,
      integ="Zaryadlangan tekislik maydoni + Kulon kuchi (fzi_079) — jismga o‘z maydoni ta’sir qilmaydi",
      sabab=("Asl savol (plastinkalar orasidagi maydon) 3-daraja: σ/(2ε₀) superpozitsiyasi. Endi plastinkaga ta’sir kuchi "
             "so‘raldi — o‘quvchi natijaviy maydon emas, faqat boshqa plastinka maydonini olish kerakligini tushunishi lozim."),
      fizik=("Asl javob (1 000 V/m) to‘g‘ri edi. Yangi model: F₂ = σS·σ₁/(2ε₀); kichik plastinkaning o‘z maydoni unga kuch "
             "bermaydi. σ/ε₀ = 10⁵ V/m qilib tanlangan."),
      mat=f"{TO}: 2,66 mN; ikkinchi usul — F = q₂E₁, E₁ = 3σ/(2ε₀) = 1,5·10⁵ V/m.",
      savol=("Ikki katta parallel plastinka bir xil ishorali zaryadlangan: sirt zichliklari σ va 3σ, bu yerda σ = 0,885 μC/m². "
             "Har bir plastinka yuzi 200 sm². Kichik zaryad zichlikli plastinkaga ta’sir etuvchi elektr kuchini toping. "
             "ε₀ = 8,85·10⁻¹² F/m."),
      ifoda="3*0.885e-6**2*0.02/(2*8.85e-12)*1e3", birlik="mN",
      xatolar=[("0.885e-6*0.02*0.885e-6/8.85e-12*1e3", "plastinkalar orasidagi natijaviy maydonni (σ/ε₀) olish — o‘z maydoni ham qo‘shib yuborilgan"),
               ("0.885e-6*0.02*4*0.885e-6/(2*8.85e-12)*1e3", "plastinkalar tashqarisidagi natijaviy maydonni (4σ/2ε₀) olish"),
               ("0.885e-6*0.02*3*0.885e-6/8.85e-12*1e3", "boshqa plastinka maydonini kondensator formulasi 3σ/ε₀ bilan hisoblash")],
      t2="0.885e-6*0.02*1.5e5*1e3",
      y=Y("σ₁ = 3σ, σ₂ = σ = 0,885·10⁻⁶ C/m², S = 0,02 m², ε₀ = 8,85·10⁻¹² F/m.",
          "σ zichlikli plastinkaga ta’sir etuvchi kuch F.",
          "Katta plastinkani cheksiz tekislik deb olamiz: u har ikki tomonida σ/(2ε₀) bir jinsli maydon hosil qiladi. Jismga faqat boshqa jismlarning maydoni kuch bilan ta’sir etadi.",
          "E₁ = σ₁/(2ε₀); q₂ = σ₂S; F = q₂E₁.",
          "E₁ = 3·0,885·10⁻⁶/(2·8,85·10⁻¹²) = 1,5·10⁵ V/m. q₂ = 0,885·10⁻⁶·0,02 = 1,77·10⁻⁸ C. F = 1,77·10⁻⁸·1,5·10⁵ ≈ 2,66·10⁻³ N = 2,66 mN; plastinkalar itarishadi.",
          "Plastinkalar orasidagi maydon (σ/ε₀) va tashqaridagi maydon (2σ/ε₀) ikkalasida ham o‘z maydoni bor — kuchni hisoblashda u chiqarib tashlanadi. Shu sababli kondensator qoplamalari orasidagi tortishish qE/2 ga teng."),
      rasm=sv(480, 230,
              plast(180, 40, 180, 190), plast(300, 40, 300, 190),
              *[T(166, 62 + 30 * i, "+", fs=16, b=True) for i in range(5)],
              *[T(286, 54 + 15 * i, "+", fs=14, b=True) + T(314, 54 + 15 * i, "+", fs=14, b=True) for i in range(10)],
              T(180, 28, "σ", fs=16), T(300, 28, "3σ", fs=16), T(180, 212, "1", fs=14), T(300, 212, "2", fs=14),
              T(400, 120, "S = 200 sm²", fs=14)))

# ------------------------------------------------------------------ 6 — murakkablashtirildi
B.asl(6, "murakkablashtirildi", 4, "fzi_083", ["K1", "K3", "K8"], asl_daraja=2,
      integ="Zaryadlangan sharning maydoni va potensiali (fzi_080)",
      sabab=("Asl savol bir qadamli (o‘tkazgich ekvipotensial), 2-daraja. Endi shar zaryadi tashqi nuqtadagi potensialdan "
             "tiklanadi va ichki nuqtadagi potensial so‘raladi — φ ∝ 1/r ni sharning ichki sohasiga noto‘g‘ri qo‘llash tuzog‘i."),
      fizik="Asl javob (900 V) to‘g‘ri edi. Yangi model: tashqarida φ = kQ/r, ichkarida φ = kQ/R = const.",
      mat=f"{TO}: 900 V; ikkinchi usul — kQ = 90 V·m, φ_ichki = kQ/R.",
      savol=("Radiusi 10 sm bo‘lgan zaryadlangan metall shar markazidan 30 sm uzoqlikdagi B nuqtada potensial 300 V. "
             "Shar markazidan 5 sm uzoqlikdagi (shar ichidagi) A nuqtada potensial qanday?"),
      ifoda="300*0.3/0.1", birlik="V",
      xatolar=[("300*0.3/0.05", "A nuqtaga ham nuqtaviy zaryad formulasi kQ/r ni qo‘llash"),
               ("300*(0.3/0.1)**2", "potensialni maydon kabi 1/r² ga proporsional deb olish"),
               ("0*1", "o‘tkazgich ichida maydon nol bo‘lgani uchun potensial ham nol deb o‘ylash")],
      t2="9e9*(300*0.3/9e9)/0.1",
      y=Y("R = 0,1 m, r_B = 0,3 m, φ_B = 300 V, r_A = 0,05 m (shar ichida).",
          "A nuqtadagi potensial φ_A.",
          "Elektrostatik muvozanatda zaryad o‘tkazgich sirtida joylashadi; tashqarida maydon nuqtaviy zaryadnikidek, ichkarida maydon nol, demak potensial butun hajmda sirtdagiga teng.",
          "Tashqarida φ = kQ/r; r ≤ R da φ = kQ/R.",
          "kQ = φ_B·r_B = 300·0,3 = 90 V·m. Sirtda φ = 90/0,1 = 900 V. Ichkarida maydon nol — potensial o‘zgarmaydi: φ_A = 900 V.",
          "Maydon nolga tengligi potensial nol degani emas, balki potensial o‘zgarmas degani: E = −Δφ/Δr. Chegaraviy tekshiruv: r = R da ichki va tashqi formulalar bir xil qiymat beradi."),
      rasm=sv(480, 220,
              C(170, 110, 60, fill=JF), nuqta(170, 110), T(158, 128, "O", fs=14),
              L(170, 110, 128, 68, w=1.4), T(158, 82, "R", anc="start", fs=14, it=True),
              nuqta(200, 110, "A", (0, -10)), nuqta(350, 110), T(350, 92, "B (φ = 300 V)", fs=14),
              olcham(170, 155, 200, 155, "5 sm", d=(0, -6)), olcham(170, 195, 350, 195, "30 sm", d=(0, -6)),
              T(30, 30, "R = 10 sm", anc="start", fs=14)))

# ------------------------------------------------------------------ 7 — murakkablashtirildi
B.asl(7, "murakkablashtirildi", 4, "fzi_082", ["K1", "K3", "K8"], asl_daraja=2,
      integ="Maydon ishi + energiyaning saqlanish qonuni; elektron to‘pi",
      sabab=("Asl savol bitta formulaga son qo‘yish (eU = mv²/2), 2-daraja. Elektron avval tezlanib, keyin sekinlashadigan "
             "potensial manzarasi berildi: kinetik energiya faqat boshlang‘ich va oxirgi nuqta potensiallari farqiga bog‘liq."),
      fizik="Asl javob (5,93·10⁶ m/s) to‘g‘ri edi. Yangi model: eφ_M = mv²/2 (katoddan, φ = 0, tinch holatdan).",
      mat=f"{TO}: 3,56·10⁶ m/s; ikkinchi usul — v = v_anod·√(36/100).",
      savol=("Elektron tinch holatda katoddan (φ = 0) chiqib, potensiali +100 V bo‘lgan anod to‘ri teshigidan o‘tadi va "
             "potensiali +36 V bo‘lgan M nuqtaga yetib keladi. Elektronning M nuqtadagi tezligini toping. "
             "e = 1,6·10⁻¹⁹ C, mₑ = 9,1·10⁻³¹ kg."),
      ifoda="sqrt(2*1.6e-19*36/9.1e-31)", birlik="m/s",
      xatolar=[("sqrt(2*1.6e-19*64/9.1e-31)", "kinetik energiyani anod va M nuqta orasidagi farq (64 V) bilan hisoblash"),
               ("sqrt(2*1.6e-19*100/9.1e-31)", "anoddagi tezlik — anoddan keyingi sekinlanish hisobga olinmagan"),
               ("sqrt(2*1.6e-19*136/9.1e-31)", "potensiallarni qo‘shish: anoddan keyin ham tezlanadi deb olish")],
      t2="sqrt(2*1.6e-19*100/9.1e-31)*sqrt(0.36)",
      y=Y("φ_K = 0, φ_anod = 100 V, φ_M = 36 V, v₀ = 0; e = 1,6·10⁻¹⁹ C, m = 9,1·10⁻³¹ kg.",
          "M nuqtadagi tezlik v.",
          "Elektrostatik maydon potensial maydon: zaryad ustida bajarilgan ish yo‘lga emas, faqat boshlang‘ich va oxirgi nuqta potensiallariga bog‘liq. Elektron manfiy — yuqori potensial tomon tezlanadi.",
          "A = q(φ₁ − φ₂) = (−e)(0 − φ_M) = eφ_M; mv²/2 = eφ_M.",
          "Katoddan anodgacha elektron 100 eV oladi, anoddan M gacha 64 eV yo‘qotadi: W = 36 eV = 5,76·10⁻¹⁸ J. v = √(2·5,76·10⁻¹⁸/9,1·10⁻³¹) ≈ 3,56·10⁶ m/s.",
          "Oraliq nuqtalarni hisoblash shart emas: energiya — boshlang‘ich va oxirgi potensiallar farqi. v ≪ c, klassik formula o‘rinli."),
      rasm=sv(480, 200,
              T(240, 26, "elektron katoddan tinch holatda chiqadi", fs=13),
              plast(60, 50, 60, 150, w=6), plast(200, 50, 200, 94, w=5), plast(200, 106, 200, 150, w=5),
              L(66, 100, 385, 100, rang=KK, w=1.6, dash="6 4"), C(80, 100, 6, fill=KK, rang=KK), T(80, 88, "e", fs=14, rang=KK),
              nuqta(390, 100, "M", (0, -12)),
              T(60, 175, "K: φ = 0", fs=14), T(200, 175, "anod: φ = 100 V", fs=14), T(390, 135, "φ = 36 V", fs=14)))

# ------------------------------------------------------------------ 8 — murakkablashtirildi
B.asl(8, "murakkablashtirildi", 5, "fzi_082", ["K3", "K6", "K7"], asl_daraja=3,
      integ="Elektr maydonda zaryad harakati + gorizontal otilgan jism kinematikasi (fzi_010)",
      sabab=("Asl savol (kondensator ichidagi og‘ish) 3-daraja — gorizontal otilish formulasining o‘xshashi. Ekrandagi siljish "
             "so‘raldi: ichki parabolik va tashqi to‘g‘ri chiziqli bo‘laklarni birlashtirish kerak (osillograf trubkasi modeli). "
             "Asl A (22 sm) va D (0,55 sm) variantlari tipik xatodan kelib chiqmas edi."),
      fizik=("Asl javob (1,1 sm) to‘g‘ri edi. Yangi model: chiqishda tg θ = eEL/(mv₀²) = 0,44; tashqi to‘g‘ri chiziqning "
             "davomi kondensator o‘rtasidan o‘tadi: Y = tg θ·(L/2 + D). Plastinkalar oralig‘i 4 sm, ichki og‘ish 1,1 sm < 2 sm — "
             "elektron plastinkaga tegmaydi."),
      mat=f"{TO}: 9,9 sm; ikkinchi usul — Y = y + D·tg θ = 1,1 + 20·0,44.",
      savol=("Elektron yassi kondensator o‘qi bo‘ylab plastinkalarga parallel ravishda 2·10⁷ m/s tezlik bilan uchib kirdi. "
             "Plastinkalar uzunligi 5 sm, oralig‘i 4 sm, maydon kuchlanganligi 2·10⁴ V/m. Kondensator chetidan 20 sm "
             "masofada plastinkalarga perpendikulyar ekran turibdi. Elektron ekranga kondensator o‘qidan qanday masofada "
             "tushadi? e/m = 1,76·10¹¹ C/kg, og‘irlik kuchi hisobga olinmaydi."),
      ifoda="(1.76e11*2e4*0.05/(2e7)**2)*(0.05/2+0.20)*100", birlik="sm",
      xatolar=[("1.76e11*2e4*0.05**2/(2*(2e7)**2)*100", "faqat kondensator ichidagi og‘ish — tashqi to‘g‘ri chiziqli bo‘lak unutilgan"),
               ("1.76e11*2e4*0.05/(2e7)**2*0.20*100", "faqat tashqi bo‘lakdagi siljish D·tg θ — ichki og‘ish unutilgan"),
               ("1.76e11*2e4*0.05/(2e7)**2*0.25*100", "to‘g‘ri chiziqni kondensator kirish chetidan boshlanadi deb olish: tg θ·(L + D)")],
      t2="1.76e11*2e4*0.05**2/(2*(2e7)**2)*100+0.44*20",
      y=Y("v₀ = 2·10⁷ m/s, L = 0,05 m, E = 2·10⁴ V/m, D = 0,2 m, e/m = 1,76·10¹¹ C/kg.",
          "Ekrandagi siljish Y.",
          "Kondensator ichida: plastinkalar bo‘ylab tekis, ko‘ndalang yo‘nalishda a = eE/m tezlanish bilan (parabola). Chiqqandan keyin maydon yo‘q — elektron to‘g‘ri chiziq bo‘ylab uchadi.",
          "t = L/v₀; y = at²/2; tg θ = at/v₀ = eEL/(mv₀²); Y = y + D·tg θ.",
          "a = 1,76·10¹¹·2·10⁴ = 3,52·10¹⁵ m/s²; t = 2,5·10⁻⁹ s; y = 3,52·10¹⁵·6,25·10⁻¹⁸/2 = 1,1·10⁻² m = 1,1 sm. tg θ = 3,52·10¹⁵·2,5·10⁻⁹/2·10⁷ = 0,44. Y = 1,1 + 20·0,44 = 9,9 sm.",
          "Parabolaning chiqishdagi urinmasi kondensator o‘rtasidan o‘tadi, shuning uchun Y = tg θ·(L/2 + D) — tekshiruv uchun qulay ikkinchi yo‘l."),
      rasm=sv(480, 235,
              T(150, 30, "E = 2·10⁴ V/m", rang=FE, fs=14),
              plast(80, 70, 220, 70, w=4), plast(80, 150, 220, 150, w=4), T(150, 62, "+ + + + +", fs=14), T(150, 168, "− − − − −", fs=14),
              *[ar(x, 78, x, 140, FE, w=1.6) for x in (110, 150, 190)],
              ar(28, 110, 74, 110, KK, "v₀", dy=-8),
              P("M80 110 Q160 110 220 98 L420 58", rang=KK, w=1.6, dash="6 4"), nuqtali(220, 110, 430, 110),
              plast(420, 20, 420, 190, w=4), T(420, 210, "ekran", fs=13),
              olcham(80, 190, 220, 190, "L = 5 sm", d=(0, -6)), olcham(220, 190, 420, 190, "D = 20 sm", d=(0, -6)),
              olcham(448, 110, 448, 58, "Y", d=(14, 4))))

# ------------------------------------------------------------------ 9 — murakkablashtirildi
B.asl(9, "murakkablashtirildi", 4, "fzi_083", ["K1", "K6", "K2"], asl_daraja=3,
      integ="Nuqtaviy zaryad potensiali + energiyaning saqlanish qonuni (mexanika)",
      sabab=("Asl savol (ish = kQq(1/r₁ − 1/r₂)) 3-daraja; asl C (3,2·10⁻⁴ J) va D (1,2·10⁻³ J) variantlari tipik xatodan "
             "kelib chiqmas edi. Ish kinetik energiyaga bog‘landi: sharchaning tezligi so‘raladi."),
      fizik="Asl javob (1,2·10⁻⁴ J) to‘g‘ri edi. Yangi model: kQq(1/r₁ − 1/r₂) = mv²/2; silliq gorizontal sirt, ishqalanish yo‘q.",
      mat=f"{TO}: 1 m/s; ikkinchi usul — W = 1,2·10⁻⁴ J, v = √(2W/m).",
      savol=("Silliq gorizontal sirtda 2 μC li zaryad mahkamlangan. Undan 10 sm uzoqlikda massasi 0,24 g, zaryadi 1 nC "
             "bo‘lgan sharcha tinch holatda qo‘yib yuborildi. Sharcha zaryaddan 30 sm uzoqlashganda uning tezligi qanday "
             "bo‘ladi? k = 9·10⁹ N·m²/C²."),
      ifoda="sqrt(2*9e9*2e-6*1e-9*(1/0.1-1/0.3)/2.4e-4)", birlik="m/s",
      xatolar=[("sqrt(2*9e9*2e-6*1e-9/0.1**2*0.2/2.4e-4)", "kuchni o‘zgarmas (boshlang‘ich qiymatida) deb, ishni F·Δr bilan hisoblash"),
               ("sqrt(2*9e9*2e-6*1e-9/0.1/2.4e-4)", "oxirgi nuqtadagi potensial energiyani unutish — sharcha cheksizlikka ketgandek"),
               ("sqrt(9e9*2e-6*1e-9*(1/0.1-1/0.3)/2.4e-4)", "kinetik energiya formulasida 1/2 ni unutish: mv² = W")],
      t2="sqrt(2*1.2e-4/2.4e-4)",
      y=Y("Q = 2·10⁻⁶ C, q = 10⁻⁹ C, m = 2,4·10⁻⁴ kg, r₁ = 0,1 m, r₂ = 0,3 m, v₀ = 0.",
          "r₂ masofadagi tezlik v.",
          "Bir xil ishorali zaryadlar itarishadi; sharcha uzoqlashadi. Kulon kuchi masofa bilan o‘zgaradi, shuning uchun ish potensial energiyalar farqi orqali hisoblanadi.",
          "W = kQq(1/r₁ − 1/r₂); mv²/2 = W.",
          "W = 9·10⁹·2·10⁻⁶·10⁻⁹·(10 − 3,33) = 1,8·10⁻⁵·6,67 = 1,2·10⁻⁴ J. v = √(2·1,2·10⁻⁴/2,4·10⁻⁴) = 1 m/s.",
          "O‘zgaruvchan kuch ishini «kuch × yo‘l» bilan emas, potensial energiya farqi bilan hisoblang; cheksizlikda sharcha tezligi √1,5 ≈ 1,22 m/s ga intiladi — bu chegaraviy tekshiruv."),
      rasm=sv(480, 175,
              zamin(20, 460, 120), zr(80, 106, "+", "Q = 2 μC", (0, -24)),
              C(150, 112, 8, fill=JF), T(150, 92, "q, m", fs=14),
              C(290, 112, 8, rang=KUL, fill="none"), L(290, 112, 290, 112),
              olcham(80, 60, 290, 60, "30 sm", d=(0, -8)), olcham(80, 148, 150, 148, "10 sm", d=(0, -6))))

# ------------------------------------------------------------------ 10 — murakkablashtirildi
B.asl(10, "murakkablashtirildi", 4, "fzi_083", ["K1", "K8", "K2"], asl_daraja=3,
      integ="Potensial (skalyar) va maydon kuchlanganligi (vektor) superpozitsiyasi (fzi_079)",
      sabab=("Asl savol faqat potensialni so‘rar edi (3-daraja). Endi bir vaziyatda ham E (vektor), ham φ (skalyar) "
             "so‘raladi — ikki xil superpozitsiyani farqlash kompetensiyasi tekshiriladi."),
      fizik=("Asl javob (255 V) to‘g‘ri edi. Yangi: +q, +q diagonali maydonlari yo‘qoladi, +q va −q diagonali 2E₀ beradi; "
             "potensial ishorali yig‘indi k·2q/(a/√2)."),
      mat=f"{TO}: φ = 255 V; E = 2E₀ = 3 600 V/m (E₀ = 1 800 V/m) qo‘lda tekshirildi.",
      savol=("Tomoni 10 sm bo‘lgan kvadratning uchta uchida +1 nC, to‘rtinchisida −1 nC zaryad bor. Kvadrat markazidagi "
             "maydon kuchlanganligi E va potensial φ ni toping. k = 9·10⁹ N·m²/C²."),
      var={"A": "E = 0,9 kV/m; φ = 127 V", "B": "E = 3,6 kV/m; φ = 509 V",
           "C": "E = 7,2 kV/m; φ = 255 V", "D": "E = 3,6 kV/m; φ = 255 V"}, kalit="D",
      tekshiruv="9e9*2e-9/(0.1/sqrt(2))", t2="4*9e9*1e-9/(0.1*sqrt(2))",
      y=Y("a = 0,1 m; uchta uchda +q, bittasida −q, q = 10⁻⁹ C; markazgacha masofa r = a/√2 ≈ 0,0707 m.",
          "Markazdagi E va φ.",
          "Maydon kuchlanganliklari vektor sifatida, potensiallar esa skalyar sifatida (ishorasi bilan) qo‘shiladi.",
          "E₀ = kq/r², φ₀ = kq/r; E = |ΣE⃗ᵢ|, φ = Σφᵢ.",
          "E₀ = 9·10⁹·10⁻⁹/0,005 = 1 800 V/m. Ikkala +q joylashgan diagonalda maydonlar qarama-qarshi — yo‘qoladi. +q va −q diagonalida bir tomonga — 2E₀ = 3,6 kV/m. φ = kq(1 + 1 + 1 − 1)/r = 2·9/0,0707 ≈ 255 V.",
          "Bitta kvadratda E uchun «juftlarni yo‘qotish», φ uchun «ishorali yig‘indi» — bu ikki usulni aralashtirmaslik MS darajasidagi asosiy tuzoq."),
      xato={"A": "markazgacha masofani diagonal uzunligi a√2 deb olish",
            "B": "potensialda manfiy zaryad ishorasini e’tiborsiz qoldirish: 4kq/r",
            "C": "maydon kuchlanganliklari modullarini arifmetik qo‘shish: 4E₀"},
      rasm=sv(480, 240, kv_zaryad(["+", "+", "+", "−"])))

# ------------------------------------------------------------------ 11 — murakkablashtirildi
B.asl(11, "murakkablashtirildi", 5, "fzi_085", ["K3", "K7", "K2"], asl_daraja=2,
      integ="E va φ bog‘lanishi + ekvipotensial sirtlar (fzi_084) + vektor tashkil etuvchilari",
      sabab=("Asl savol bir formulaga son qo‘yish (U = Ed cos α), 2-daraja. Teskari masala: uch nuqtadagi potensial bo‘yicha "
             "bir jinsli maydonning kattaligini tiklash — maydon yo‘nalishi berilmagan."),
      fizik=("Asl javob (5 V) to‘g‘ri edi. Yangi model: bir jinsli maydonda φ(x, y) = φ_A − E_x·x − E_y·y; "
             "E_x = 12 V/4 sm = 300 V/m, E_y = 9 V/3 sm = 300 V/m."),
      mat=f"{TO}: 424 V/m; ikkinchi usul — E = 300√2.",
      savol=("Bir jinsli elektr maydonda, kuch chiziqlariga parallel tekislikda to‘g‘ri burchakli ABC uchburchak "
             "joylashgan: A burchagi to‘g‘ri, AB = 4 sm, AC = 3 sm. Uchlardagi potensiallar: φ_A = 12 V, φ_B = 0, "
             "φ_C = 3 V. Maydon kuchlanganligini toping."),
      ifoda="hypot(12/0.04, 9/0.03)", birlik="V/m",
      xatolar=[("12/0.04", "faqat AB bo‘ylab tashkil etuvchini olish — maydon AB ga parallel deb faraz qilish"),
               ("12/0.04+9/0.03", "perpendikulyar tashkil etuvchilarni arifmetik qo‘shish"),
               ("12/0.05", "eng katta potensiallar farqini (12 V) eng uzun tomonga (BC = 5 sm) bo‘lish")],
      t2="300*sqrt(2)",
      y=Y("AB = 0,04 m, AC = 0,03 m, ∠A = 90°; φ_A = 12 V, φ_B = 0, φ_C = 3 V; maydon bir jinsli.",
          "Maydon kuchlanganligi moduli E.",
          "Bir jinsli maydonda potensial koordinatalarga chiziqli bog‘liq. A ni koordinata boshi, AB ni x o‘qi, AC ni y o‘qi deb olsak, har bir o‘q bo‘yicha E ning tashkil etuvchisi shu o‘qdagi potensial kamayish tezligiga teng.",
          "E_x = (φ_A − φ_B)/AB, E_y = (φ_A − φ_C)/AC; E = √(E_x² + E_y²).",
          "E_x = 12/0,04 = 300 V/m, E_y = 9/0,03 = 300 V/m. E = 300√2 ≈ 424 V/m; maydon AB ga 45° burchak ostida.",
          "Ikkinchi yo‘l — ekvipotensial chiziq: AB da φ = 3 V bo‘lgan nuqta A dan 3 sm da yotadi, u C bilan birga 45° li ekvipotensialni beradi; E unga perpendikulyar. Har qanday kesma bo‘ylab U = E·d·cos α bajarilishini tekshiring."),
      rasm=sv(480, 240,
              PG([(120, 190), (320, 190), (120, 40)], fill="none"), PL([(120, 178), (132, 178), (132, 190)], w=1.2),
              nuqta(120, 190), nuqta(320, 190), nuqta(120, 40),
              T(110, 214, "A, φ = 12 V", anc="end", fs=14), T(330, 214, "B, φ = 0", anc="start", fs=14),
              T(110, 44, "C, φ = 3 V", anc="end", fs=14),
              T(220, 182, "4 sm", fs=14), T(128, 118, "3 sm", anc="start", fs=14),
              T(460, 40, "maydon bir jinsli,", anc="end", fs=13), T(460, 60, "uchburchak tekisligida", anc="end", fs=13)))

# ------------------------------------------------------------------ 12
B.asl(12, "saqlandi", 4, "fzi_081", ["K1", "K3", "K2"], asl_daraja=4, t2="1/(1/20+1/80)",
      integ="Dielektrik qatlam + kondensatorlarni ketma-ket ulash (fzi_087)",
      fizik="Model to‘g‘ri: ikki qatlam — ketma-ket ulangan ikki kondensator (havo: 2C₀ = 20 pF, dielektrik: 2εC₀ = 80 pF).",
      mat=f"{TO}: 16 pF; ikkinchi usul — 1/C = 1/20 + 1/80.",
      y=Y("C₀ = 10 pF (havo), plastinka qalinligi d/2, ε = 4.",
          "Yangi sig‘im C.",
          "Plastinkalarga parallel dielektrik qatlam kondensatorni ketma-ket ulangan ikki qatlamga ajratadi: har birida zaryad bir xil, kuchlanishlar qo‘shiladi.",
          "C₁ = ε₀S/(d/2) = 2C₀, C₂ = εε₀S/(d/2) = 2εC₀; 1/C = 1/C₁ + 1/C₂.",
          "C₁ = 20 pF, C₂ = 80 pF; C = 20·80/100 = 16 pF. Yoki C = C₀/(0,5 + 0,5/4) = 16 pF.",
          "Chegaraviy tekshiruv: ε → ∞ (metall plastinka) da C → 2C₀ = 20 pF; ε = 1 da C = C₀. Javob shu oraliqda."),
      xato={"B": "dielektrikni metall plastinka kabi olish: oraliq yarmiga qisqaradi, C = 2C₀",
            "C": "ε ning o‘rtacha qiymatini (2,5) olish — qatlamlar ketma-ketligi hisobga olinmagan",
            "D": "dielektrik oraliqni to‘liq to‘ldirgan holat: εC₀"},
      rasm=sv(480, 235,
              T(240, 24, "C₀ = 10 pF (dielektriksiz)", fs=14),
              R(240, 44, 86, 142, fill=DI, sw=1.5), plast(150, 40, 150, 190), plast(330, 40, 330, 190),
              T(283, 120, "ε = 4", fs=15), T(195, 120, "havo", fs=14),
              olcham(150, 212, 240, 212, "d/2", d=(0, -6)), olcham(240, 212, 330, 212, "d/2", d=(0, -6))))

# ------------------------------------------------------------------ 13
B.asl(13, "saqlandi", 4, "fzi_088", ["K1", "K3", "K8"], asl_daraja=4, t2="(2e-6*100)**2/(2*1e-6)*1e3-2e-6*100**2/2*1e3",
      integ="Kondensator energiyasi + sig‘imning geometriyaga bog‘liqligi (fzi_086)",
      fizik="Model to‘g‘ri: manbadan uzilgan — q saqlanadi; C ikki marta kamayadi; W = q²/(2C) ikki marta ortadi.",
      mat=f"{TO}: 10 mJ; ikkinchi usul — q = 200 μC, W₂ = q²/(2·1 μF) = 20 mJ, W₁ = 10 mJ.",
      y=Y("C = 2 μF, U₀ = 100 V, manbadan uzilgan, d → 2d.",
          "Tashqi kuchlarning ishi A.",
          "Manbadan uzilgan kondensatorda zaryad saqlanadi. Qoplamalar tortishgani uchun ularni uzoqlashtirishda tashqi kuch musbat ish bajaradi va u maydon energiyasiga aylanadi.",
          "W = q²/(2C); C ∝ 1/d; A = W₂ − W₁.",
          "q = 2·10⁻⁶·100 = 2·10⁻⁴ C; W₁ = 2·10⁻⁶·10⁴/2 = 10 mJ. C₂ = 1 μF, W₂ = 4·10⁻⁸/(2·10⁻⁶) = 20 mJ. A = 10 mJ.",
          "Mustaqil tekshiruv: qoplamalar orasidagi tortishish kuchi F = qE/2 masofaga bog‘liq emas, A = F·d — bu ham W₁ ga teng."),
      xato={"A": "oxirgi energiya W₂ ni ish deb olish",
            "C": "kuchlanish saqlanadi deb, energiya ikki marta kamayadi deyish (|ΔW| = 5 mJ)",
            "D": "energiya o‘zgarmaydi deb o‘ylash — zaryad saqlanishini energiya saqlanishi bilan adashtirish"},
      rasm=sv(480, 215,
              plast(60, 50, 60, 160), plast(110, 50, 110, 160), T(60, 40, "+q", fs=14), T(110, 40, "−q", fs=14),
              olcham(60, 180, 110, 180, "d", d=(0, -6)),
              ar(150, 105, 260, 105, S, w=1.8), T(205, 92, "uzilgan holda", fs=13),
              plast(300, 50, 300, 160), plast(400, 50, 400, 160), T(300, 40, "+q", fs=14), T(400, 40, "−q", fs=14),
              olcham(300, 180, 400, 180, "2d", d=(0, -6)), T(240, 208, "C = 2 μF,  U₀ = 100 V", fs=14)))

# ------------------------------------------------------------------ 14 — murakkablashtirildi
B.asl(14, "murakkablashtirildi", 4, "fzi_088", ["K1", "K6", "K8"], asl_daraja=3,
      integ="Kondensator energiyasi + manba ishi + dielektrik (fzi_081, fzi_086)",
      sabab=("Asl savol (qo‘shimcha zaryad = (ε − 1)CU) 3-daraja. Energetik tahlil qo‘shildi: manba ishi, kondensator "
             "energiyasining o‘zgarishi va dielektrikni tortib kirituvchi maydon ishi orasidagi balans."),
      fizik=("Asl javob (200 μC) to‘g‘ri edi. Yangi model: A_manba = UΔq = 20 mJ; ΔW = 10 mJ; qolgan 10 mJ — maydon "
             "dielektrikni ichkariga tortishda bajargan mexanik ish (A_manba = 2ΔW)."),
      mat=f"{TO}: 20 mJ; ikkinchi usul — A_manba = 2ΔW = 2·(15 − 5) mJ.",
      savol=("Sig‘imi 1 μF bo‘lgan havo kondensatori 100 V li manbaga ulangan. Manbadan uzmasdan, oraliqqa dielektrik "
             "singdiruvchanligi 3 bo‘lgan plastinka sekin kiritilib, oraliq to‘liq to‘ldirildi. Bu jarayonda manba qancha "
             "ish bajardi?"),
      ifoda="100*(3-1)*1e-6*100*1e3", birlik="mJ",
      xatolar=[("(3-1)*1e-6*100**2/2*1e3", "manba ishini kondensator energiyasining o‘zgarishiga tenglash — dielektrikni tortishdagi mexanik ish unutilgan"),
               ("3*1e-6*100**2/2*1e3", "kondensatorning oxirgi energiyasini manba ishi deb olish"),
               ("100*3*1e-6*100*1e3", "kondensatordagi butun oxirgi zaryad manbadan o‘tgan deb olish")],
      t2="2*(3*1e-6*100**2/2-1e-6*100**2/2)*1e3",
      y=Y("C₀ = 1 μF, U = 100 V (manba ulangan), ε = 3.",
          "Manba bajargan ish A_m.",
          "Manbaga ulangan kondensatorda kuchlanish o‘zgarmaydi; sig‘im ortgani sari manbadan qo‘shimcha zaryad o‘tadi. Manba ishi UΔq ga teng.",
          "Δq = (ε − 1)C₀U; A_m = UΔq; ΔW = (ε − 1)C₀U²/2.",
          "Δq = 2·10⁻⁶·100 = 2·10⁻⁴ C = 200 μC. A_m = 100·2·10⁻⁴ = 2·10⁻² J = 20 mJ. Energiya 5 mJ dan 15 mJ ga, ya’ni 10 mJ ga ortdi; qolgan 10 mJ — maydon dielektrikni tortib kirgizishda bajargan ish.",
          "U = const bo‘lganda doim A_manba = 2ΔW: yarmi maydon energiyasiga, yarmi mexanik ishga (yoki issiqlikka) ketadi. Bu natija dielektrik kondensatorga tortilishini ham ko‘rsatadi."),
      rasm=sv(480, 225,
              plast(160, 80, 320, 80), plast(160, 150, 320, 150),
              L(240, 80, 240, 40), L(240, 40, 100, 40), manba(100, 40, 100, 190, "U = 100 V", d=(-52, 0)),
              L(100, 190, 240, 190), L(240, 190, 240, 150),
              R(285, 88, 140, 54, fill=DI, sw=1.5), T(370, 120, "ε = 3", fs=15), T(212, 120, "C₀ = 1 μF", fs=14),
              ar(440, 172, 360, 172, S, w=1.8), T(400, 200, "kiritilmoqda", fs=13)))

# ------------------------------------------------------------------ 15 — murakkablashtirildi
B.asl(15, "murakkablashtirildi", 4, "fzi_087", ["K1", "K3", "K6"], asl_daraja=2,
      integ="Ketma-ket ulash + dielektrik (fzi_081)",
      sabab=("Asl savol (ketma-ket ulanishda kuchlanish taqsimoti) 2-daraja. Manbaga ulangan holda kondensatorlardan biri "
             "dielektrik bilan to‘ldirildi — boshqa kondensatordagi kuchlanish o‘zgarishini tushunish talab etiladi."),
      fizik="Asl javob (60 V) to‘g‘ri edi. Yangi model: C₂′ = 6 μF; ketma-ket — zaryad bir xil, U₁ = U·C₂′/(C₁ + C₂′).",
      mat=f"{TO}: 75 V; ikkinchi usul — q = C_um·U = 1,5·100 = 150 μC, U₁ = 150/2.",
      savol=("Sig‘imlari 2 μF va 3 μF bo‘lgan havo kondensatorlari ketma-ket ulanib, 100 V li manbaga ulangan. Manbadan "
             "uzmasdan, 3 μF li kondensator oralig‘i dielektrik singdiruvchanligi 2 bo‘lgan modda bilan to‘liq to‘ldirildi. "
             "Endi 2 μF li kondensatordagi kuchlanish qanday?"),
      ifoda="100*6/(2+6)", birlik="V",
      xatolar=[("100*3/5", "dielektrikni hisobga olmaslik — boshlang‘ich holat"),
               ("100*2/8", "kuchlanishni sig‘imga to‘g‘ri proporsional taqsimlash (rezistorlar bilan adashtirish)"),
               ("100/2", "kuchlanish ketma-ket kondensatorlarga teng bo‘linadi deb olish")],
      t2="(100*2*6/8)/2",
      y=Y("C₁ = 2 μF, C₂ = 3 μF, ketma-ket, U = 100 V; C₂ ε = 2 bilan to‘ldiriladi.",
          "C₁ dagi yangi kuchlanish U₁.",
          "Manba ulangan — umumiy kuchlanish 100 V. Ketma-ket ulanishda kondensatorlar zaryadi bir xil, kuchlanish sig‘imga teskari proporsional taqsimlanadi.",
          "C₂′ = εC₂; C_um = C₁C₂′/(C₁ + C₂′); q = C_um·U; U₁ = q/C₁.",
          "C₂′ = 6 μF; C_um = 12/8 = 1,5 μF; q = 150 μC; U₁ = 150/2 = 75 V (oldin 60 V edi), U₂ = 25 V.",
          "Dielektrik kiritilgan kondensatorda kuchlanish kamayadi, boshqasida esa ortadi — teshilish xavfi aynan dielektriksiz kondensatorda paydo bo‘ladi."),
      rasm=sv(480, 225,
              L(60, 60, 60, 170), L(60, 60, 110, 60), kondensator(110, 60, 210, 60, "C₁ = 2 μF", d=(0, -30)),
              R(302, 44, 16, 32, fill=DI, sw=0), kondensator(210, 60, 410, 60, "C₂ = 3 μF, ε = 2", d=(0, -30), o=8, h=16),
              L(410, 60, 420, 60), L(420, 60, 420, 170), manba(60, 170, 420, 170, "U = 100 V", d=(0, 32))))

# ------------------------------------------------------------------ 16
B.asl(16, "saqlandi", 4, "fzi_087", ["K1", "K3", "K6"], asl_daraja=4, t2="(3*200-2*100)/5",
      integ="Kondensatorlarni ulash + zaryadning saqlanish qonuni (fzi_077)",
      fizik="Model to‘g‘ri: tutashgan qoplamalar juftida algebraik zaryad saqlanadi: 600 − 200 = 400 μC; parallel sig‘im 5 μF.",
      mat=f"{TO}: 80 V; ikkinchi usul — ulangan qoplamalar zaryadlari 2·80 = 160 va 3·80 = 240 μC, yig‘indisi 400 μC ✓.",
      y=Y("C₁ = 2 μF, U₁ = 100 V; C₂ = 3 μF, U₂ = 200 V; qarama-qarshi ishorali qoplamalar tutashtirildi.",
          "Qaror topgan kuchlanish U.",
          "Tutashtirilgan qoplamalar yakkalangan tizim hosil qiladi — undagi zaryadlarning algebraik yig‘indisi saqlanadi; oxirida ikkala kondensator kuchlanishi bir xil (parallel).",
          "q₁ = C₁U₁, q₂ = C₂U₂; U = |q₂ − q₁|/(C₁ + C₂).",
          "q₁ = 200 μC, q₂ = 600 μC. Qolgan zaryad 400 μC; U = 400/5 = 80 V.",
          "Zaryad saqlanishini har bir izolyatsiyalangan «orol» (ulangan qoplamalar) uchun alohida yozing — bu barcha ulanish masalalarining kaliti."),
      xato={"A": "sig‘imlarni hisobga olmay kuchlanishlar farqining yarmini olish: (200 − 100)/2",
            "C": "kuchlanishlarning oddiy o‘rtachasi",
            "D": "bir xil ishorali qoplamalar ulangan deb zaryadlarni qo‘shish: 800/5"},
      rasm=sv(480, 215,
              kondensator(140, 60, 140, 170), kondensator(340, 60, 340, 170),
              L(140, 60, 210, 60), kalit_g(210, 60, 270, nom="K"), L(270, 60, 340, 60), L(140, 170, 340, 170),
              T(158, 108, "+", anc="start", fs=16, b=True), T(158, 132, "−", anc="start", fs=16, b=True),
              T(322, 108, "−", anc="end", fs=16, b=True), T(322, 132, "+", anc="end", fs=16, b=True),
              T(118, 108, "C₁ = 2 μF", anc="end", fs=14), T(118, 130, "100 V", anc="end", fs=14),
              T(362, 108, "C₂ = 3 μF", anc="start", fs=14), T(362, 130, "200 V", anc="start", fs=14)))

# ------------------------------------------------------------------ 17 — murakkablashtirildi
B.asl(17, "murakkablashtirildi", 5, "fzi_088", ["K6", "K8", "K2"], asl_daraja=3,
      integ="Kondensator energiyasi + zaryadning saqlanish qonuni + issiqlik (elektr zanjiri)",
      sabab=("Asl savol (bir xil kondensatorlar, biri zaryadsiz) 3-daraja va javobi yodlangan «yarmi issiqlikka» qoidasidan "
             "chiqadi. Turli sig‘imli va ikkalasi zaryadlangan kondensatorlar olindi — umumiy energetik balans talab qilinadi."),
      fizik=("Asl javob (10 mJ) to‘g‘ri edi. Yangi model: q = 1 200 + 200 = 1 400 μC, U = 1 400/6 ≈ 233 V; "
             "Q = W₁ − W₂ = C₁C₂(U₁ − U₂)²/(2(C₁ + C₂)) — simlar qarshiligiga bog‘liq emas."),
      mat=f"{TO}: 26,7 mJ; ikkinchi usul — energiyalar farqi 190 − 163,3 mJ.",
      savol=("Sig‘imi 4 μF bo‘lgan kondensator 300 V gacha, sig‘imi 2 μF bo‘lgan kondensator 100 V gacha zaryadlangan. "
             "Ular bir xil ishorali qoplamalari bilan parallel ulandi. Ulash simlarida qancha issiqlik ajraladi?"),
      ifoda="4e-6*2e-6/(2*6e-6)*(300-100)**2*1e3", birlik="mJ",
      xatolar=[("0.5*6e-6*200**2*1e3", "kuchlanishlar farqiga parallel sig‘im C₁ + C₂ ni qo‘llash"),
               ("(0.5*4e-6*300**2-0.5*4e-6*(1400/6)**2)*1e3", "faqat birinchi kondensator energiyasining kamayishini issiqlik deb olish"),
               ("4e-6*2e-6/6e-6*200**2*1e3", "energiya formulasida 1/2 ni unutish")],
      t2="(0.5*4e-6*300**2+0.5*2e-6*100**2-0.5*6e-6*(1400/6)**2)*1e3",
      y=Y("C₁ = 4 μF, U₁ = 300 V; C₂ = 2 μF, U₂ = 100 V; bir xil ishorali qoplamalar ulandi.",
          "Ajralgan issiqlik Q.",
          "Ulashda zaryad saqlanadi, elektr energiyasi esa saqlanmaydi: zaryad oqib o‘tayotganda simlarda issiqlik ajraladi (va qisman nurlanadi).",
          "q = C₁U₁ + C₂U₂; U = q/(C₁ + C₂); Q = W₁ + W₂ − (C₁ + C₂)U²/2.",
          "q = 1 200 + 200 = 1 400 μC; U = 1 400/6 ≈ 233,3 V. Boshlang‘ich energiya 180 + 10 = 190 mJ, oxirgisi 6·10⁻⁶·233,3²/2 ≈ 163,3 mJ. Q ≈ 26,7 mJ.",
          "Umumiy formula Q = C₁C₂(U₁ − U₂)²/(2(C₁ + C₂)) — ketma-ket sig‘im va kuchlanishlar farqi. Chegaraviy holat: U₁ = U₂ da issiqlik nol."),
      rasm=sv(480, 215,
              kondensator(140, 60, 140, 170), kondensator(340, 60, 340, 170),
              L(140, 60, 210, 60), kalit_g(210, 60, 270, nom="K"), L(270, 60, 340, 60), L(140, 170, 340, 170),
              T(158, 108, "+", anc="start", fs=16, b=True), T(158, 132, "−", anc="start", fs=16, b=True),
              T(322, 108, "+", anc="end", fs=16, b=True), T(322, 132, "−", anc="end", fs=16, b=True),
              T(118, 108, "C₁ = 4 μF", anc="end", fs=14), T(118, 130, "300 V", anc="end", fs=14),
              T(362, 108, "C₂ = 2 μF", anc="start", fs=14), T(362, 130, "100 V", anc="start", fs=14)))

# ------------------------------------------------------------------ 18 — murakkablashtirildi
B.asl(18, "murakkablashtirildi", 4, "fzi_088", ["K1", "K6", "K8"], asl_daraja=1,
      integ="Maydon energiyasi zichligi + dielektrik (fzi_081) + elektr teshilish",
      sabab=("Asl savol bitta formulaga son qo‘yish (w = ε₀E²/2), 1-daraja; asl B (13,3 J/m³) asoslanmagan. "
             "Real kondensatorning chegaraviy energiyasi so‘raldi: qaysi teshilish kuchlanganligi va qaysi formula (ε bilan) ishlashini tanlash kerak."),
      fizik=("Asl javob (39,8 J/m³) to‘g‘ri edi. Yangi model: oraliq dielektrik bilan to‘liq to‘ldirilgan — chegarani "
             "dielektrikning teshilish kuchlanganligi belgilaydi; w = εε₀E²/2, W = w·S·d."),
      mat=f"{TO}: 142 mJ; ikkinchi usul — C = εε₀S/d = 708 pF, U_max = 20 kV, W = CU²/2.",
      savol=("Yassi kondensator qoplamalarining yuzi 200 sm², oralig‘i 1 mm; oraliq dielektrik singdiruvchanligi 4 bo‘lgan "
             "modda bilan to‘liq to‘ldirilgan. Havoning teshilish kuchlanganligi 3·10⁶ V/m, shu moddaniki 2·10⁷ V/m. "
             "Kondensatorda to‘planishi mumkin bo‘lgan eng katta energiyani toping. ε₀ = 8,85·10⁻¹² F/m."),
      ifoda="4*8.85e-12*(2e7)**2/2*0.02*0.001*1e3", birlik="mJ",
      xatolar=[("4*8.85e-12*(3e6)**2/2*0.02*0.001*1e3", "chegarani havoning teshilish kuchlanganligi bilan olish — oraliqda havo yo‘q"),
               ("8.85e-12*(2e7)**2/2*0.02*0.001*1e3", "energiya zichligi formulasida ε ni unutish"),
               ("4*8.85e-12*(2e7)**2*0.02*0.001*1e3", "energiya zichligi formulasida 1/2 ni unutish")],
      t2="(4*8.85e-12*0.02/0.001)*(2e7*0.001)**2/2*1e3",
      y=Y("S = 0,02 m², d = 10⁻³ m, ε = 4, E_teshilish = 2·10⁷ V/m (dielektrik), 3·10⁶ V/m (havo).",
          "Eng katta energiya W_max.",
          "Energiya maydonda to‘planadi; maydon dielektrikda bir jinsli. Kuchlanish oshirilsa, dielektrik o‘zining teshilish kuchlanganligida buziladi — havo qiymati bu yerda ahamiyatsiz.",
          "w = εε₀E²/2; W = w·V = w·S·d.",
          "w = 4·8,85·10⁻¹²·4·10¹⁴/2 = 7 080 J/m³; V = 0,02·10⁻³ = 2·10⁻⁵ m³; W = 0,142 J = 142 mJ. Tekshirish: C = 708 pF, U = Ed = 20 kV, CU²/2 = 0,142 J.",
          "Kondensator «sig‘imi» (energiya bo‘yicha) dielektrikning εE²_teshilish ko‘paytmasi bilan belgilanadi — shuning uchun amaliyotda yupqa va mustahkam dielektriklar tanlanadi."),
      rasm=sv(480, 200,
              T(240, 40, "S = 200 sm²", fs=14),
              R(122, 74, 236, 52, fill=DI, sw=0), plast(120, 70, 360, 70), plast(120, 130, 360, 130), T(240, 106, "ε = 4", fs=15),
              olcham(390, 70, 390, 130, "d = 1 mm", d=(42, 4)),
              T(240, 168, "teshilish: havo 3·10⁶ V/m;  dielektrik 2·10⁷ V/m", fs=13)))

# ------------------------------------------------------------------ 19 — murakkablashtirildi (grafik saqlandi)
B.asl(19, "murakkablashtirildi", 5, "fzi_085", ["K4", "K3", "K8"], asl_daraja=3,
      integ="φ(x) grafigi + energiyaning saqlanish qonuni (fzi_082) — potensial «chuqurlik»dagi harakat",
      sabab=("Asl savol (grafik qiyaligidan E) 3-daraja; asl B (400 V/m) va C (2 000 V/m) variantlari asoslanmagan edi. "
             "Elektronning shu potensial manzarasidagi harakati so‘raldi: kuch yo‘nalishi (E ishorasi), energiya saqlanishi va "
             "burilish nuqtasi birgalikda tahlil qilinadi."),
      fizik=("Asl javob (3 000 V/m) to‘g‘ri edi. Yangi: x = 5 sm da E = +3 000 V/m, elektronga kuch −x tomonga; elektron "
             "φ ≥ φ(5) = 10 V sohasida harakatlanadi: 0–2 sm da φ = 20x ⇒ x = 0,5 sm burilish nuqtasi."),
      mat=f"{TO}: 0,5 sm; ikkinchi usul — φ(0,5) = 40·0,5/2 = 10 V = φ(5).",
      savol=("Ox o‘qi bo‘ylab elektr potensialining koordinataga bog‘liqlik grafigi berilgan. Elektron x = 5 sm nuqtada "
             "tinch holatda qo‘yib yuborildi. Elektron harakat davomida eng chapda qaysi koordinataga yetadi? "
             "Faqat elektr kuchi ta’sir qiladi."),
      ifoda="10/(40/2)", birlik="sm",
      xatolar=[("2", "E = 0 sohasining chegarasida elektron to‘xtaydi deb o‘ylash — u yerda elektron 30 eV energiyaga ega"),
               ("4", "maydon nol bo‘lgan sohaga yetganda elektron to‘xtaydi deb o‘ylash"),
               ("6", "elektron maydon yo‘nalishida (potensial kamayadigan tomonga) harakatlanadi deb, ishora xatosi")],
      t2="5-4.5",
      y=Y("Grafik: 0–2 sm da φ 0 dan 40 V gacha, 2–4 sm da 40 V, 4–6 sm da 40 dan −20 V gacha, 6–7 sm da −20 V; elektron x₀ = 5 sm da tinch.",
          "Elektron yetadigan eng chap nuqta x_min.",
          "Elektron manfiy: unga ta’sir etuvchi kuch E ga qarama-qarshi, ya’ni potensial ortadigan tomonga. To‘liq energiya saqlanadi: W_k − eφ = const, demak elektron faqat φ ≥ φ(x₀) bo‘lgan sohada harakatlana oladi.",
          "E = −Δφ/Δx; W_k(x) = e(φ(x) − φ(x₀)) ≥ 0.",
          "φ(5) = 40 − 30·1 = 10 V; x = 5 sm da E = +3 000 V/m, kuch −x tomonga. 4 sm gacha elektron 30 eV oladi, 2–4 sm da tekis harakatlanadi, 0–2 sm da φ = 20x (V, x sm da) kamayadi — elektron sekinlashadi va φ = 10 V bo‘lgan x = 0,5 sm da to‘xtaydi, so‘ng orqaga qaytadi. Elektron 0,5 sm va 5 sm orasida tebranadi.",
          "Potensial grafigini elektron uchun «teskari ag‘darilgan tepalik» deb tasavvur qiling: elektron −eφ potensial energiya chuqurligida dumalaydi; burilish nuqtalari φ(x) = φ(x₀) tenglamasidan topiladi."))

# ------------------------------------------------------------------ 20 — murakkablashtirildi
B.asl(20, "murakkablashtirildi", 5, "fzi_079", ["K5", "K6", "K2"], asl_daraja=3,
      integ="Maydon kuchi + dinamika (muvozanat) + zaryadning diskretligi (fzi_077); Milliken tajribasi",
      sabab=("Asl savol (muvozanatdagi zarradagi elektronlar soni) 3-daraja; asl C (6 250 ta) tipik xatodan kelib chiqmaydi. "
             "Milliken tajribasi ruhida qayta qurildi: ikki muvozanat holati bo‘yicha zaryad o‘zgarishini topish (K5)."),
      fizik=("Asl javob (12 500 ta) to‘g‘ri edi. Yangi model: q = mgd/U; manfiy zarra elektron yo‘qotsa |q| kamayadi, "
             "muvozanat uchun kattaroq U kerak — 500 V → 625 V mos. N = mgd/e·(1/U₁ − 1/U₂)."),
      mat=f"{TO}: 2 500 ta; ikkinchi usul — 12 500 − 10 000.",
      savol=("Gorizontal yassi kondensator qoplamalari orasida massasi 10⁻¹¹ kg bo‘lgan manfiy zaryadlangan chang zarrasi "
             "U₁ = 500 V kuchlanishda muvozanatda turibdi; qoplamalar oralig‘i 1 sm. Zarra ultrabinafsha nur bilan "
             "yoritilgach, bir necha elektron yo‘qotdi va endi U₂ = 625 V da muvozanatda turibdi. Zarra nechta elektron "
             "yo‘qotgan? e = 1,6·10⁻¹⁹ C, g = 10 m/s²."),
      ifoda="1e-11*10*0.01/1.6e-19*(1/500-1/625)", birlik="ta",
      xatolar=[("1e-11*10*0.01/500/1.6e-19", "boshlang‘ich zaryaddagi ortiqcha elektronlar soni — o‘zgarish emas"),
               ("1e-11*10*0.01/625/1.6e-19", "oxirgi zaryaddagi ortiqcha elektronlar soni"),
               ("1e-11*10*0.01/(625-500)/1.6e-19", "zaryad o‘zgarishini kuchlanishlar farqiga bog‘lash: Δq = mgd/ΔU")],
      t2="12500-10000",
      y=Y("m = 10⁻¹¹ kg, d = 0,01 m, U₁ = 500 V, U₂ = 625 V, e = 1,6·10⁻¹⁹ C, g = 10 m/s².",
          "Yo‘qotilgan elektronlar soni ΔN.",
          "Muvozanatda elektr kuchi og‘irlik kuchini muvozanatlaydi; bir jinsli maydon E = U/d. Zaryad elementar zaryadga karrali.",
          "|q|·U/d = mg ⇒ |q| = mgd/U; ΔN = (|q₁| − |q₂|)/e.",
          "|q₁| = 10⁻¹⁰·0,01/500 = 2·10⁻¹⁵ C (12 500 e); |q₂| = 10⁻¹²/625 = 1,6·10⁻¹⁵ C (10 000 e). ΔN = 2 500.",
          "Milliken tajribasining g‘oyasi: turli muvozanat kuchlanishlari zaryadlarning bir xil «qadam» bilan o‘zgarishini ko‘rsatadi — bu e ning mavjudligi isboti. Zaryad kamaysa, muvozanat kuchlanishi ortishi kerak — ishora tekshiruvi."),
      rasm=sv(480, 230,
              plast(110, 60, 370, 60), plast(110, 170, 370, 170),
              T(240, 50, "+  +  +  +  +  +  +", fs=14), T(240, 192, "−  −  −  −  −  −  −", fs=14),
              ar(150, 70, 150, 160, FE, "E", dx=-12, dy=-40, w=1.6), ar(330, 70, 330, 160, FE, w=1.6),
              C(240, 115, 7, fill=JF), ar(240, 107, 240, 75, QZ, "qE", dx=10, dy=12, anc="start"),
              ar(240, 123, 240, 155, QZ, "mg", dx=10, dy=0, anc="start"),
              olcham(400, 60, 400, 170, "d = 1 sm", d=(38, 4)),
              T(240, 220, "U₁ = 500 V;  U₂ = 625 V", fs=14)))

# ------------------------------------------------------------------ 21
B.asl(21, "saqlandi", 4, "fzi_083", ["K6", "K3", "K8"], asl_daraja=4, t2="sqrt(2*(9e9*(1.6e-19)**2/1e-12)/2/1.67e-27)",
      integ="Potensial energiya + impuls va energiyaning saqlanish qonunlari (mexanika)",
      fizik="Model to‘g‘ri: impuls saqlanishidan tezliklar teng va qarama-qarshi; potensial energiya ikkala protonga teng bo‘linadi.",
      mat=f"{TO}: 3,71·10⁵ m/s; ikkinchi usul — W_p = ke²/r = 2,3·10⁻¹⁶ J, har biriga W_p/2.",
      y=Y("r = 10⁻¹² m, e = 1,6·10⁻¹⁹ C, m_p = 1,67·10⁻²⁷ kg, k = 9·10⁹ N·m²/C²; boshida tinch.",
          "Uzoqlashgandan keyingi tezlik v.",
          "Ikki proton yopiq tizim: impuls saqlanadi (boshda nol), demak tezliklar teng va qarama-qarshi; o‘zaro ta’sir potensial energiyasi to‘liq kinetik energiyaga aylanadi.",
          "ke²/r = 2·mv²/2 ⇒ v = √(ke²/(rm)).",
          "ke²/r = 9·10⁹·2,56·10⁻³⁸/10⁻¹² ≈ 2,3·10⁻¹⁶ J. v = √(2,3·10⁻¹⁶/1,67·10⁻²⁷) ≈ 3,71·10⁵ m/s.",
          "Bitta jism mahkamlanmagan masalalarda impuls saqlanishini birinchi yozing — u energiya qanday taqsimlanishini aniqlaydi."),
      xato={"B": "energiyani ikki marta bo‘lish: har bir protonga ke²/(4r) berish",
            "C": "butun energiyani bitta protonga berish — impuls saqlanishi buzilgan",
            "D": "ildizni unutish: v² ni tezlik deb yozish"},
      rasm=sv(480, 160,
              T(240, 28, "boshda ikkala proton tinch", fs=13),
              zr(170, 80, "+", "p", (0, -22)), zr(310, 80, "+", "p", (0, -22)),
              ar(155, 80, 95, 80, KK, "v", dy=-8, dash="6 4"), ar(325, 80, 385, 80, KK, "v", dy=-8, dash="6 4"),
              olcham(170, 120, 310, 120, "r = 10⁻¹² m", d=(0, 22))))

# ------------------------------------------------------------------ 22 — murakkablashtirildi
B.asl(22, "murakkablashtirildi", 5, "fzi_080", ["K1", "K6", "K8"], asl_daraja=3,
      integ="O‘tkazgichlarda zaryad taqsimoti + shar potensiali (fzi_083) + sirtdagi maydon",
      sabab=("Asl savol (potensiallar tenglashganda zaryad taqsimoti) 3-daraja. Sirt yaqinidagi maydonlar so‘raldi: "
             "zaryad katta sharda ko‘p bo‘lsa ham, maydon kichik sharda kuchli — «uchli joylarda maydon kuchli» qoidasining asosi."),
      fizik=("Asl javob (6 nC) to‘g‘ri edi. Yangi model: q₁ = 2 nC, q₂ = 6 nC; E = kq/R² = φ/R ⇒ E₁/E₂ = R₂/R₁ = 3."),
      mat=f"{TO}: E₁ = 45 kV/m, E₂ = 15 kV/m; ikkinchi usul — φ = kq₂/R₂ = 900 V, E = φ/R.",
      savol=("Radiuslari 2 sm va 6 sm bo‘lgan ikki metall shar bir-biridan uzoqda joylashgan. Kichik sharda 8 nC zaryad bor, "
             "kattasi zaryadsiz. Sharlar ingichka sim bilan tutashtirildi. Shundan keyin kichik shar (E₁) va katta shar (E₂) "
             "sirti yaqinidagi maydon kuchlanganliklarini toping. k = 9·10⁹ N·m²/C²."),
      var={"A": "E₁ = 90 kV/m; E₂ = 10 kV/m", "B": "E₁ = 18 kV/m; E₂ = 18 kV/m",
           "C": "E₁ = 135 kV/m; E₂ = 5 kV/m", "D": "E₁ = 45 kV/m; E₂ = 15 kV/m"}, kalit="D",
      tekshiruv="9e9*(8e-9*2/8)/0.02**2/1e3", t2="9e9*(8e-9*6/8)/0.06/0.02/1e3",
      y=Y("R₁ = 0,02 m, R₂ = 0,06 m, q₀ = 8·10⁻⁹ C (kichik sharda), sharlar uzoqda, sim ingichka.",
          "Sirt yaqinidagi E₁ va E₂.",
          "Sim bilan tutashgan o‘tkazgichlar bitta ekvipotensial tizim: zaryad potensiallar tenglashguncha oqadi. Sharlar uzoq — har birining potensiali faqat o‘z zaryadidan.",
          "kq₁/R₁ = kq₂/R₂, q₁ + q₂ = q₀; E = kq/R² = φ/R.",
          "q₁ : q₂ = R₁ : R₂ = 1 : 3 ⇒ q₁ = 2 nC, q₂ = 6 nC. φ = 9·10⁹·6·10⁻⁹/0,06 = 900 V. E₁ = 900/0,02 = 45 kV/m, E₂ = 900/0,06 = 15 kV/m.",
          "E = φ/R munosabati: bir xil potensialda maydon egrilik radiusiga teskari proporsional. Shu sababli toj razryadi va chaqmoq qaytargich uchli uchlarda yuz beradi."),
      xato={"A": "zaryadni sharlarga teng (4 nC dan) bo‘lish — faqat bir xil sharlar uchun to‘g‘ri",
            "B": "zaryadni sirt yuzasiga proporsional (σ teng) taqsimlash",
            "C": "zaryadni radiuslarga teskari proporsional taqsimlash (6 nC kichik sharda)"},
      rasm=sv(480, 210,
              C(110, 110, 20, fill=JF), C(330, 110, 60, fill=JF), L(130, 110, 270, 110, w=1.2),
              T(200, 102, "sim", fs=13), T(110, 76, "8 nC", fs=14), T(330, 36, "q = 0", fs=14),
              T(110, 152, "R₁ = 2 sm", fs=14), T(330, 196, "R₂ = 6 sm", fs=14)))

# ------------------------------------------------------------------ 23 — murakkablashtirildi
B.asl(23, "murakkablashtirildi", 4, "fzi_086", ["K3", "K6", "K8"], asl_daraja=1,
      integ="Yakkalangan o‘tkazgich sig‘imi + zaryadlangan shar maydoni (fzi_080); atmosfera elektr maydoni",
      sabab=("Asl savol bitta formula (C = R/k), 1-daraja. Yer zaryadi atmosfera maydoni bo‘yicha topiladi: "
             "maydon yo‘nalishidan ishora, shar maydoni yoki sig‘im × potensial orqali kattalik."),
      fizik=("Asl javob (711 μF) to‘g‘ri edi. Yangi model: E = k|Q|/R²; maydon yerga (pastga) yo‘nalgan — zaryad manfiy. "
             "Tekshiruv: Q = Cφ, C = 711 μF, φ = ER ≈ 8,3·10⁸ V."),
      mat=f"{TO}: −5,9·10⁵ C; ikkinchi usul — Q = C·E·R.",
      savol=("Yerni radiusi 6 400 km bo‘lgan yakkalangan o‘tkazgich shar deb hisoblang. Ochiq havoda Yer sirti yaqinida "
             "elektr maydon kuchlanganligi 130 V/m bo‘lib, u tik pastga yo‘nalgan. Yerning zaryadini toping. "
             "k = 9·10⁹ N·m²/C²."),
      ifoda="-130*6.4e6**2/9e9", birlik="C", r=2,
      xatolar=[("130*6.4e6**2/9e9", "ishora xatosi: maydon zaryad tomonga yo‘nalgani — zaryad manfiy"),
               ("-2*130*6.4e6**2/9e9", "o‘tkazgich sirtida E = σ/ε₀ o‘rniga tekislik formulasi E = σ/(2ε₀) ni qo‘llash"),
               ("-130*6.4e6/9e9", "maydon formulasida R² o‘rniga R olish")],
      t2="-(6.4e6/9e9)*130*6.4e6",
      y=Y("R = 6,4·10⁶ m, E = 130 V/m (pastga), k = 9·10⁹ N·m²/C².",
          "Yer zaryadi Q (ishorasi bilan).",
          "Zaryadlangan o‘tkazgich shar tashqarisidagi maydon — markazdagi nuqtaviy zaryad maydoni. Maydon chiziqlari manfiy zaryadga kiradi.",
          "E = k|Q|/R²; C = R/k, φ = kQ/R, Q = Cφ.",
          "|Q| = ER²/k = 130·4,1·10¹³/9·10⁹ ≈ 5,9·10⁵ C; maydon pastga — Q ≈ −5,9·10⁵ C. Tekshirish: C = 711 μF, |φ| = ER ≈ 8,3·10⁸ V, Cφ ≈ 5,9·10⁵ C.",
          "Ulkan zaryad ham Yer o‘lchamida kichik maydon beradi; sig‘im (711 μF) esa juda kichik — yakkalangan o‘tkazgich sig‘imi faqat radiusga chiziqli bog‘liq."),
      rasm=sv(480, 240,
              C(170, 125, 90, fill="#DCE6F7"),
              *[ar(170 + 118 * math.cos(math.radians(a)), 125 - 118 * math.sin(math.radians(a)),
                   170 + 96 * math.cos(math.radians(a)), 125 - 96 * math.sin(math.radians(a)), FE, w=1.8)
                for a in (45, 90, 135, 180, 225, 270, 315)],
              L(170, 125, 260, 125, w=1.4), C(170, 125, 3, fill=S), T(215, 117, "R", fs=14, it=True),
              T(300, 95, "R = 6 400 km", anc="start", fs=14), T(300, 120, "E = 130 V/m", anc="start", fs=14, rang=FE),
              T(300, 143, "(sirt yaqinida, pastga)", anc="start", fs=13)))

# ------------------------------------------------------------------ 24
B.asl(24, "saqlandi", 4, "fzi_087", ["K1", "K3", "K8"], asl_daraja=4, t2="1e-6*100/(1e-6*2e-6/3e-6)",
      integ="Ketma-ket ulash + elektr teshilish (xavfsizlik chegarasi)",
      fizik="Model to‘g‘ri: ketma-ket — zaryad bir xil, q_max = min(C·U_max) = 100 μC; U = q/C_um.",
      mat=f"{TO}: 150 V; ikkinchi usul — q_max = 100 μC, C_um = 2/3 μF, U = 150 V.",
      y=Y("C₁ = 1 μF, C₂ = 2 μF (ketma-ket), har biri 100 V gacha chidaydi.",
          "Batareyaga berish mumkin bo‘lgan eng katta kuchlanish U_max.",
          "Ketma-ket ulanishda zaryad bir xil, kuchlanish sig‘imga teskari: kichik sig‘imli kondensator birinchi chegaraga yetadi.",
          "U₁/U₂ = C₂/C₁; U = U₁ + U₂; q = C₁U₁ = C₂U₂.",
          "U₁ = 2U₂. U₁ = 100 V da U₂ = 50 V, U_max = 150 V. Tekshirish: q = 100 μC, C_um = 2/3 μF, U = 150 V.",
          "Batareyaning «zaif bo‘g‘ini» — eng kichik q_max = C·U_max ga ega kondensator; zaryad chegarasi orqali yechish eng ishonchli."),
      xato={"A": "eng kichik chidamlilik kuchlanishini butun batareya chegarasi deb olish",
            "B": "chidamlilik kuchlanishlarini qo‘shish — 1 μF li kondensator 133 V ostida teshiladi",
            "C": "zaryad chegarasini katta sig‘imli kondensatordan olish: q = 2 μF·100 V, U = q/C_um"},
      rasm=sv(480, 190,
              T(240, 22, "har bir kondensator 100 V gacha chidaydi", fs=13),
              L(60, 70, 100, 70), kondensator(100, 70, 220, 70, "C₁ = 1 μF", d=(0, -24)),
              kondensator(220, 70, 360, 70, "C₂ = 2 μF", d=(0, -24)), L(360, 70, 420, 70), L(420, 70, 420, 140),
              L(60, 70, 60, 140), manba(60, 140, 420, 140, "U = ?", d=(0, 32))))

# ------------------------------------------------------------------ 25 — murakkablashtirildi
B.asl(25, "murakkablashtirildi", 5, "fzi_081", ["K3", "K6", "K7"], asl_daraja=2,
      integ="Dielektrikda Kulon kuchi (fzi_078) + Arximed kuchi + muvozanat (mexanika)",
      sabab=("Asl savol bir qadamli (r₀ = r√ε), 2-daraja. Klassik integratsion masala qo‘yildi: suyuq dielektrikka "
             "botirilganda Kulon kuchi ε marta, og‘irlik esa Arximed kuchi tufayli kamayadi; burchak o‘zgarmasligi sharti."),
      fizik=("Asl javob (4,24 sm) to‘g‘ri edi. Yangi model: tg α = F/(mg) havoda; moyda tg α = (F/ε)/(mg − ρ_m·Vg). "
             "Masofa (burchak) o‘zgarmaydi ⇒ ε(1 − ρ_m/ρ) = 1 ⇒ ρ = ερ_m/(ε − 1)."),
      mat=f"{TO}: 1 500 kg/m³; ikkinchi usul — ρ = ρ_m/(1 − 1/ε).",
      savol=("Bir nuqtaga bir xil uzunlikdagi iplar bilan osilgan ikki bir xil zaryadlangan sharcha bir-biridan itarilib, "
             "iplar orasida qandaydir burchak hosil qildi. Sharchalar dielektrik singdiruvchanligi 2,5 va zichligi 900 kg/m³ "
             "bo‘lgan moyga to‘liq botirilganda iplar orasidagi burchak o‘zgarmadi. Sharchalar moddasining zichligini toping."),
      ifoda="900*2.5/(2.5-1)", birlik="kg/m³",
      xatolar=[("900*2.5", "Arximed kuchini hisobga olmay, ρ = ερ_m deb tenglamani noto‘g‘ri yechish"),
               ("900*2.5/(2.5+1)", "Arximed kuchini og‘irlik kuchiga qo‘shish (ishora xatosi)"),
               ("900*(2.5-1)/2.5", "nisbatni teskari olish — bunday sharcha moyda suzib chiqqan bo‘lardi")],
      t2="900/(1-1/2.5)",
      y=Y("ε = 2,5, ρ_m = 900 kg/m³; havoda va moyda iplar orasidagi burchak bir xil.",
          "Sharcha moddasining zichligi ρ.",
          "Har bir sharcha muvozanatda: tg α = F_gorizontal/F_vertikal. Moyda Kulon kuchi ε marta kamayadi, vertikal kuch esa og‘irlik minus Arximed kuchi. Burchak bir xil bo‘lsa, masofa ham bir xil.",
          "Havoda: tg α = F/(ρVg). Moyda: tg α = (F/ε)/((ρ − ρ_m)Vg).",
          "Tenglab: ρ = ε(ρ − ρ_m) ⇒ ρ(ε − 1) = ερ_m ⇒ ρ = 2,5·900/1,5 = 1 500 kg/m³.",
          "Chegaraviy tekshiruv: ε → 1 da ρ → ∞ (Kulon kuchi kamaymasa, og‘irlik ham kamaymasligi kerak); ρ > ρ_m — sharcha cho‘kadi, ip taranglashgan, model izchil."),
      rasm=sv(480, 260,
              suv(111, 90, 258, 140, fill="#CFE6FA"), PL([(110, 60), (110, 230), (370, 230), (370, 60)], w=2.5),
              shift(200, 280, 40), L(240, 40, 180, 160), L(240, 40, 300, 160),
              C(180, 160, 10, fill=JF), C(300, 160, 10, fill=JF), yoy(240, 40, 40, 243.4, 296.6, nom="2α"),
              T(380, 115, "moy:", anc="start", fs=14), T(380, 138, "ε = 2,5", anc="start", fs=14),
              T(380, 161, "ρ = 900 kg/m³", anc="start", fs=13),
              T(240, 252, "havoda ham, moyda ham burchak 2α", fs=13)))

# ------------------------------------------------------------------ 26 — tahrirlandi
B.asl(26, "tahrirlandi", 4, "fzi_079", ["K1", "K3", "K8"], asl_daraja=4, t2="30/(sqrt(4)-1)",
      integ="Superpozitsiya + maydon yo‘nalishini tahlil qilish",
      sabab=("Asl B variant (15 sm) hech qanday tipik xatodan kelib chiqmaydi; o‘rniga «kvadratni unutib, zaryadlar orasida 1 : 4 "
             "nisbatda bo‘lish» xatosi (6 sm) qo‘yildi; variantlar o‘sish tartibida joylashtirildi."),
      fizik="Model to‘g‘ri: turli ishorali zaryadlar orasida maydonlar bir tomonga — nol nuqta tashqarida, kichik zaryad tomonda.",
      mat=f"{TO}: 30 sm; ikkinchi usul — (x + 30)/x = √4 = 2.",
      var={"A": "6 sm", "B": "10 sm", "C": "30 sm", "D": "60 sm"}, kalit="C",
      y=Y("+4q va −q, oraliq 30 sm.",
          "E = 0 bo‘ladigan nuqtaning −q zaryaddan masofasi x.",
          "Maydon nolga teng bo‘lishi uchun ikki zaryad maydonlari teng va qarama-qarshi bo‘lishi kerak. Zaryadlar orasida maydonlar bir tomonga yo‘nalgan; katta zaryad orqasida uning maydoni doim ustun — nol nuqta faqat −q ning tashqi tomonida.",
          "k·4q/(x + 30)² = kq/x².",
          "(x + 30)/x = 2 ⇒ x = 30 sm (+4q dan 60 sm).",
          "Avval nol nuqta qaysi sohada bo‘lishi mumkinligini sifat jihatdan aniqlang, so‘ng tenglama tuzing — aks holda «ichki» ildiz yolg‘on javob beradi."),
      xato={"A": "kvadratni unutib, zaryadlar orasidagi nuqtani 1 : 4 nisbatda olish",
            "B": "bir xil ishorali zaryadlar uchun javob — zaryadlar orasidagi nuqta",
            "D": "shu nuqtaning +4q zaryaddan masofasi"},
      rasm=sv(480, 150,
              L(30, 80, 460, 80, w=1.4, rang=KUL, dash="5 4"),
              zr(100, 80, "+", "+4q", (0, -22)), zr(280, 80, "−", "−q", (0, -22)),
              olcham(100, 120, 280, 120, "30 sm", d=(0, -6))))

# ------------------------------------------------------------------ 27 — murakkablashtirildi
B.asl(27, "murakkablashtirildi", 5, "fzi_086", ["K1", "K6", "K8"], asl_daraja=2,
      integ="Kondensator maydoni + zaryadlangan tekislik maydoni (fzi_080) + Kulon kuchi",
      sabab=("Asl savol bir qadamli (q = ε₀ES), 2-daraja; asl C (44,2 nC) asoslanmagan. Qoplamalar orasidagi tortishish kuchi "
             "so‘raldi: qoplamaga faqat ikkinchi qoplamaning maydoni (E/2) ta’sir qilishini tushunish kerak."),
      fizik="Asl javob (88,5 nC) to‘g‘ri edi. Yangi model: F = q·E/2 = ε₀E²S/2.",
      mat=f"{TO}: 22,1 mN; ikkinchi usul — q = 88,5 nC, F = qE/2.",
      savol=("Havo kondensatori qoplamalarining yuzi 200 sm², ular orasidagi maydon kuchlanganligi 5·10⁵ V/m. "
             "Qoplamalar bir-birini qanday kuch bilan tortadi? ε₀ = 8,85·10⁻¹² F/m."),
      ifoda="8.85e-12*(5e5)**2*0.02/2*1e3", birlik="mN",
      xatolar=[("8.85e-12*(5e5)**2*0.02*1e3", "qoplama zaryadini butun maydon E ga ko‘paytirish — o‘z maydoni ham qo‘shilgan"),
               ("8.85e-12*(5e5)**2*0.002/2*1e3", "200 sm² ni 0,002 m² deb noto‘g‘ri o‘tkazish"),
               ("2*8.85e-12*(5e5)**2*0.02*1e3", "zaryadni bitta plastinka formulasi E = σ/(2ε₀) dan topib, uni E ga ko‘paytirish")],
      t2="88.5e-9*5e5/2*1e3",
      y=Y("S = 0,02 m², E = 5·10⁵ V/m, ε₀ = 8,85·10⁻¹² F/m.",
          "Qoplamalarning tortishish kuchi F.",
          "Kondensator ichidagi maydon ikki qoplama maydonlarining yig‘indisi: har biri E/2. Qoplamaga faqat qarshi qoplamaning maydoni ta’sir qiladi.",
          "q = ε₀ES; F = q·E/2 = ε₀E²S/2.",
          "q = 8,85·10⁻¹²·5·10⁵·0,02 = 88,5 nC. F = 88,5·10⁻⁹·2,5·10⁵ ≈ 2,21·10⁻² N = 22,1 mN.",
          "Ikkinchi qarash: F = w·S, bu yerda w = ε₀E²/2 — maydon energiyasi zichligi; maydon «bosimi» qoplamalarni bir-biriga tortadi."),
      rasm=sv(480, 220,
              T(240, 28, "E = 5·10⁵ V/m", fs=14, rang=FE),
              plast(150, 40, 150, 180), plast(330, 40, 330, 180),
              *[T(134, 62 + 28 * i, "+", fs=16, b=True) for i in range(5)],
              *[T(346, 62 + 28 * i, "−", fs=16, b=True) for i in range(5)],
              *[ar(160, y, 320, y, FE, w=1.6) for y in (65, 110, 155)],
              T(240, 208, "S = 200 sm²", fs=14)))

# ------------------------------------------------------------------ 28 — murakkablashtirildi
B.asl(28, "murakkablashtirildi", 4, "fzi_082", ["K3", "K6", "K8"], asl_daraja=3,
      integ="Bir jinsli maydonda zaryad harakati + burchak ostida otilgan jism kinematikasi (fzi_010)",
      sabab=("Asl savol (eEd = W) 3-daraja; asl A (5 sm) va B (20 sm) variantlari tipik xatodan kelib chiqmas edi. "
             "Elektron kuch chiziqlariga burchak ostida uchib kiradi — faqat bo‘ylama tezlik tashkil etuvchisining energiyasi sarflanadi."),
      fizik=("Asl javob (10 sm) to‘g‘ri edi. Yangi model: ko‘ndalang tezlik o‘zgarmaydi; eEd_max = W cos²α. "
             "Bu — vertikal otilgan jismning maksimal balandligi bilan aynan o‘xshash."),
      mat=f"{TO}: 7,5 sm; ikkinchi usul — (W − W sin²α)/(eE).",
      savol=("Energiyasi 100 eV bo‘lgan elektron kuchlanganligi 1 000 V/m bo‘lgan bir jinsli elektr maydonga uchib kirdi; "
             "uning tezligi kuch chiziqlari yo‘nalishiga 30° burchak ostida yo‘nalgan. Elektron kuch chiziqlari yo‘nalishida "
             "kirish nuqtasidan eng ko‘pi bilan qancha masofaga siljiydi?"),
      ifoda="100*cos(radians(30))**2/1000*100", birlik="sm",
      xatolar=[("100/1000*100", "butun kinetik energiya sarflanadi deb olish — ko‘ndalang tezlik o‘zgarmasligi unutilgan"),
               ("100*cos(radians(30))/1000*100", "energiyani cos²α o‘rniga cos α ga ko‘paytirish"),
               ("100*sin(radians(30))**2/1000*100", "tezlikning ko‘ndalang tashkil etuvchisini (sin α) olish")],
      t2="(100-100*sin(radians(30))**2)/1000*100",
      y=Y("W = 100 eV, E = 1 000 V/m, α = 30° (tezlik va kuch chiziqlari orasida).",
          "Kuch chiziqlari bo‘ylab eng katta siljish d_max.",
          "Elektron manfiy — kuch E ga qarama-qarshi, ya’ni kuch chiziqlari bo‘ylab tezlik tashkil etuvchisi kamayadi; ko‘ndalang tashkil etuvchi o‘zgarmaydi (bu yo‘nalishda kuch yo‘q).",
          "W∥ = W cos²α; eE·d_max = W∥.",
          "W∥ = 100·0,75 = 75 eV. d_max = 75 V/1 000 V/m = 0,075 m = 7,5 sm. So‘ng elektron orqaga qaytadi (parabola bo‘ylab).",
          "Energiya eV da berilsa, siljish d = W(eV)/E — massani bilish shart emas; tezlikni tashkil etuvchilarga ajratish — energiyani ham cos²α va sin²α ulushlarga ajratish."),
      rasm=sv(480, 200,
              *[ar(30, y, 450, y, FE, w=1.6) for y in (50, 100, 150)],
              T(460, 36, "E = 1000 V/m", anc="end", fs=14, rang=FE),
              C(100, 130, 6, fill=KK, rang=KK), T(90, 128, "e", anc="end", fs=14, rang=KK),
              ar(100, 130, 175, 87, KK, "v₀", dx=8, dy=0, anc="start"), yoy(100, 130, 40, 0, 30, nom="30°", nr=58),
              T(30, 190, "W = 100 eV", anc="start", fs=14)))

# ------------------------------------------------------------------ 29 — murakkablashtirildi
B.asl(29, "murakkablashtirildi", 4, "fzi_084", ["K1", "K6", "K8"], asl_daraja=2,
      integ="Ekvipotensial sirtlar + maydon ishi (fzi_082) + energiyaning saqlanish qonuni",
      sabab=("Asl savol bir formulaga son qo‘yish (A = q(φ_A − φ_B)), 2-daraja. Manfiy zaryad va kinetik energiya kiritildi: "
             "zaryad ishorasi, potensial ishorasi va energiya saqlanishi birgalikda tekshiriladi."),
      fizik=("Asl javob (1,5 μJ) to‘g‘ri edi. Yangi model: A = q(φ_A − φ_B) = −5·10⁻⁹·300 = −1,5 μJ; "
             "W_k,B = W_k,A + A = 2,5 μJ; yo‘l shakli ahamiyatsiz."),
      mat=f"{TO}: 2,5 μJ; ikkinchi usul — qφ_A + W_kA = qφ_B + W_kB.",
      savol=("Zaryadi −5 nC bo‘lgan zarra potensiali 200 V bo‘lgan ekvipotensial sirtdagi A nuqtadan potensiali −100 V "
             "bo‘lgan sirtdagi B nuqtaga egri chiziqli yo‘l bo‘ylab ko‘chdi. A nuqtada zarraning kinetik energiyasi 4 μJ edi. "
             "Faqat elektr kuchi ta’sir qilsa, B nuqtada uning kinetik energiyasi qanday?"),
      ifoda="4+(-5e-9)*(200-(-100))*1e6", birlik="μJ",
      xatolar=[("4+5e-9*300*1e6", "zaryad ishorasini e’tiborsiz qoldirish — maydon ishini musbat deb olish"),
               ("4-5e-9*(200-100)*1e6", "φ_B ishorasini unutish: potensiallar farqini 100 V deb olish"),
               ("5e-9*300*1e6", "maydon ishi modulini kinetik energiya deb olish — boshlang‘ich energiya unutilgan")],
      t2="4-(5e-9*200+5e-9*100)*1e6",
      y=Y("q = −5·10⁻⁹ C, φ_A = 200 V, φ_B = −100 V, W_kA = 4 μJ; faqat elektr kuchi.",
          "B dagi kinetik energiya W_kB.",
          "Elektrostatik maydon ishi yo‘l shakliga bog‘liq emas — faqat boshlang‘ich va oxirgi ekvipotensial sirtlarga bog‘liq. Manfiy zaryad potensial kamayadigan tomonga harakatlanganda maydon manfiy ish bajaradi.",
          "A = q(φ_A − φ_B); W_kB = W_kA + A.",
          "A = −5·10⁻⁹·(200 + 100) = −1,5·10⁻⁶ J. W_kB = 4 − 1,5 = 2,5 μJ.",
          "To‘liq energiya W_k + qφ saqlanadi: 4 + (−5·10⁻⁹·200)·10⁶ = 3 μJ, B da qφ_B = +0,5 μJ, W_kB = 3 − 0,5 = 2,5 μJ — ikkinchi mustaqil hisob."),
      rasm=sv(480, 215,
              P("M120 25 Q90 105 120 185", rang=FE, dash="6 4"), P("M360 25 Q390 105 360 185", rang=FE, dash="6 4"),
              T(120, 205, "φ = 200 V", fs=14, rang=FE), T(360, 205, "φ = −100 V", fs=14, rang=FE),
              nuqta(105, 105, "A", (-14, 5)), nuqta(375, 105, "B", (16, 5)),
              P("M105 105 C180 20 270 200 375 105", rang=S, w=1.6, dash="3 4"),
              T(240, 26, "q = −5 nC", fs=14), T(240, 205, "A da W = 4 μJ", fs=13)))

# ------------------------------------------------------------------ 30 — murakkablashtirildi
B.asl(30, "murakkablashtirildi", 4, "fzi_087", ["K1", "K3", "K6"], asl_daraja=2,
      integ="Aralash ulash + dielektrik (fzi_081) + kuchlanish manbai",
      sabab=("Asl savol (aralash ulanish sig‘imi) 2-daraja. Manbaga ulangan aralash batareyada bitta kondensatorga dielektrik "
             "kiritildi — boshqa tarmoqdagi kondensator zaryadining o‘zgarishi so‘raladi."),
      fizik=("Asl javob (2 μF) to‘g‘ri edi. Yangi model: oldin C_um = 2 μF, q = 180 μC, har bir parallel kondensatorda 90 μC; "
             "C₃′ = 6 μF dan keyin C_um = 3 μF, q = 270 μC, har birida 135 μC."),
      mat=f"{TO}: 45 μC; ikkinchi usul — parallel qism kuchlanishi 30 V → 45 V, Δq = 3 μF·15 V.",
      savol=("Sig‘imi 3 μF bo‘lgan uchta bir xil havo kondensatoridan ikkitasi (C₁ va C₂) parallel ulangan, uchinchisi (C₃) "
             "ularga ketma-ket ulangan; batareya 90 V li manbaga ulangan. Manbadan uzmasdan, C₃ ning oralig‘i dielektrik "
             "singdiruvchanligi 2 bo‘lgan modda bilan to‘liq to‘ldirildi. C₁ kondensator zaryadi qanchaga o‘zgaradi?"),
      ifoda="(90*6*6/12)/2-(90*6*3/9)/2", birlik="μC",
      xatolar=[("0*1", "dielektrik faqat C₃ ni o‘zgartiradi, boshqa kondensatorlar zaryadi o‘zgarmaydi deb o‘ylash"),
               ("90*6*6/12-90*6*3/9", "batareya umumiy zaryadining o‘zgarishi — u ikki parallel kondensatorga bo‘linadi"),
               ("90*6*6/12/2", "C₁ ning oxirgi zaryadi — o‘zgarishi emas")],
      t2="3*(90/2-90/3)",
      y=Y("C₁ = C₂ = C₃ = 3 μF; (C₁ ∥ C₂) ketma-ket C₃; U = 90 V; C₃ ε = 2 bilan to‘ldiriladi.",
          "C₁ zaryadining o‘zgarishi Δq₁.",
          "Manba ulangan — umumiy kuchlanish o‘zgarmaydi. C₃ sig‘imi ortgach, unda kuchlanish kamayadi va parallel qismga ko‘proq kuchlanish tushadi.",
          "C₁₂ = C₁ + C₂; C_um = C₁₂C₃/(C₁₂ + C₃); U₁₂ = q/C₁₂; q₁ = C₁U₁₂.",
          "Oldin: C₁₂ = 6, C_um = 2 μF, q = 180 μC, U₁₂ = 30 V, q₁ = 90 μC. Keyin: C₃′ = 6 μF, C_um = 3 μF, q = 270 μC, U₁₂ = 45 V, q₁ = 135 μC. Δq₁ = +45 μC.",
          "Kuchlanish taqsimoti U₁₂ : U₃ = C₃ : C₁₂ — bir kondensator sig‘imi o‘zgarsa, ketma-ket zanjirdagi barcha kuchlanishlar qayta taqsimlanadi."),
      rasm=sv(480, 260,
              L(60, 65, 60, 205), L(60, 65, 140, 65), L(140, 35, 140, 95),
              kondensator(140, 35, 280, 35, "C₁", d=(32, -9)), kondensator(140, 95, 280, 95, "C₂", d=(0, 32)),
              L(280, 35, 280, 95), L(280, 65, 320, 65),
              R(367, 51, 16, 28, fill=DI, sw=0), kondensator(320, 65, 430, 65, "C₃, ε = 2", d=(0, -30), o=8, h=16),
              L(430, 65, 430, 205), manba(60, 205, 430, 205, "U = 90 V", d=(0, 32)),
              T(240, 160, "C₁ = C₂ = C₃ = 3 μF", fs=14)))

# ================================================================== yangi savollar (qamrov)
B.yangi(("Yassi havo kondensatori sig‘imining qoplamalar oralig‘i d ga bog‘liqligi o‘lchandi; natijalar jadvalda. "
         "O‘lchovga ulash simlari va asbobning o‘zgarmas «parazit» sig‘imi ham qo‘shilgan. Qoplamalar yuzini toping. "
         "ε₀ = 8,85·10⁻¹² F/m."),
        "fzi_086", ["K4", "K5", "K8"], daraja=5,
        ifoda="(192-44.5)/(1/1-1/6)*1e-15/8.85e-12*1e4", birlik="sm²",
        xatolar=[("192*1e-15/8.85e-12*1e4", "bitta nuqtadan (d = 1 mm) S = Cd/ε₀ ni hisoblash — parazit sig‘im ayirilmagan"),
                 ("44.5*6e-15/8.85e-12*1e4", "bitta nuqtadan (d = 6 mm) hisoblash — parazit sig‘imning ulushi eng katta"),
                 ("(192*1+103.5*2+74*3+44.5*6)/4*1e-15/8.85e-12*1e4", "har bir nuqta uchun Cd/ε₀ ni hisoblab, o‘rtachasini olish — tizimli xato o‘rtachalashda yo‘qolmaydi")],
        t2="(103.5-74)/(1/2-1/3)*1e-15/8.85e-12*1e4",
        integ="Jadval tahlili (C ning 1/d ga chiziqli bog‘liqligi) + tajriba xatosi (parazit sig‘im)",
        sabab="K4 va K5 kompetensiyalari bo‘limda sig‘im mavzusida umuman yo‘q edi; tizimli xatoni chiziqlashtirish orqali yo‘qotish — haqiqiy laboratoriya usuli.",
        y=Y("Jadval: d = 1; 2; 3; 6 mm da C = 192; 103,5; 74; 44,5 pF; ε₀ = 8,85·10⁻¹² F/m; o‘zgarmas parazit sig‘im C₀ bor.",
            "Qoplamalar yuzi S.",
            "O‘lchanayotgan sig‘im — kondensator sig‘imi va parazit sig‘im yig‘indisi (parallel): C = ε₀S/d + C₀. C ni 1/d ga nisbatan chizsak, to‘g‘ri chiziq hosil bo‘ladi; qiyalik ε₀S, kesma C₀.",
            "C = ε₀S·(1/d) + C₀; ε₀S = ΔC/Δ(1/d).",
            "1/d = 1; 0,5; 0,333; 0,167 mm⁻¹. Qiyalik: (192 − 44,5)/(1 − 0,167) = 147,5/0,833 = 177 pF·mm = 1,77·10⁻¹³ F·m. S = 1,77·10⁻¹³/8,85·10⁻¹² = 0,02 m² = 200 sm². C₀ = 192 − 177 = 15 pF; boshqa nuqtalar ham shu chiziqqa tushadi (88,5 + 15 = 103,5; 59 + 15 = 74).",
            "Tizimli (o‘zgarmas) xatoni bitta o‘lchovdan ayirib bo‘lmaydi — chiziqlashtirilgan grafikning qiyaligi uni avtomatik yo‘qotadi. Bu usul Om qonuni, prujina bikrligi va boshqa laboratoriya ishlarida ham qo‘llanadi."),
        rasm={"tur": "jadval", "ustunlar": ["d, mm", "1", "2", "3", "6"],
              "qatorlar": [["C, pF", "192", "103,5", "74", "44,5"]]})

B.yangi(("Elektrometrga ulangan metall silindr (Faradey idishi) va elektrometrning umumiy sig‘imi 20 pF. Izolyatsiyalangan "
         "dastali sharchaga 3 nC zaryad berilib, u silindr ichiga devorlariga tegmasdan kiritildi. So‘ng sharcha silindrning "
         "ichki devoriga tekkizildi va tashqariga chiqarib olindi. Shundan keyin elektrometr ko‘rsatishi U va sharcha zaryadi "
         "q qanday bo‘ladi? Boshda silindr zaryadsiz edi."),
        "fzi_080", ["K5", "K1", "K8"], daraja=4,
        var={"A": "U = 150 V; q = 0", "B": "U = 0; q = 3 nC", "C": "U = 75 V; q = 1,5 nC", "D": "U = 150 V; q = 3 nC"},
        kalit="A", t2="0.5*3e-9*2/20e-12",
        xato={"B": "sharcha chiqarilgach induksiyalangan zaryad yo‘qoladi va sharcha zaryadini saqlaydi deb o‘ylash",
              "C": "tekkizilganda zaryad sharcha va silindr orasida teng bo‘linadi deb olish (tashqi tegishdagi kabi)",
              "D": "ko‘rsatish kiritishdayoq 150 V bo‘lgani uchun tegishning ta’siri yo‘q deb, sharcha zaryadini saqlaydi deyish"},
        integ="O‘tkazgichda zaryad faqat tashqi sirtda (fzi_080) + zaryadning saqlanishi (fzi_077) + sig‘im (fzi_086); Faradey tajribasi",
        sabab="Eksperimental kompetensiya (K5) va «o‘tkazgich ichida zaryad yo‘q» g‘oyasi bo‘limda tajriba orqali tekshirilmagan edi.",
        y=Y("C = 20 pF (silindr + elektrometr), sharcha zaryadi q₀ = 3 nC; sharcha ichkariga kiritiladi, ichki devorga tekkiziladi, chiqariladi.",
            "Elektrometr ko‘rsatishi U va sharcha zaryadi q (oxirida).",
            "Sharcha ichkarida turganda silindr ichki sirtida −q₀, tashqi sirtida +q₀ induksiyalanadi — elektrometr shu tashqi zaryadni sezadi. Tekkizilganda sharcha va silindr bitta o‘tkazgichga aylanadi: o‘tkazgich ichida zaryad bo‘lmaydi, sharcha zaryadi ichki sirt zaryadini to‘liq neytrallaydi.",
            "U = Q_tashqi/C; ichki bo‘shliqdagi o‘tkazgich (sharcha) tegishdan keyin zaryadsiz.",
            "Kiritilganda: tashqi sirtda +3 nC, U = 3·10⁻⁹/20·10⁻¹² = 150 V. Tekkizilgach: sharcha zaryadsizlanadi, silindrning tashqi sirtida +3 nC qoladi. Chiqarilgach ham U = 150 V, q = 0.",
            "Faradey idishi zaryadni to‘liq «yig‘ib oladi» — bu usul bilan zaryadlarni o‘lchash va qo‘shish mumkin; elektrometr ko‘rsatishi sharcha ichkariga kiritilgan paytdayoq o‘zgarmaydi — zaryad saqlanishi va induksiyaning tajribaviy isboti."),
        rasm=sv(480, 240,
                PL([(170, 60), (170, 190), (310, 190), (310, 60)], w=3), L(240, 190, 240, 215, w=3, rang=KUL), zamin(180, 300, 215),
                L(240, 15, 240, 108, w=2, rang=KUL), C(240, 118, 10, fill=JF), T(240, 124, "+", fs=14, b=True),
                T(255, 40, "q₀ = 3 nC", anc="start", fs=14),
                L(310, 150, 370, 150), C(400, 140, 30, fill="#fff"), L(400, 150, 415, 118), C(400, 150, 3, fill=S),
                T(400, 190, "elektrometr", fs=13), T(400, 210, "C = 20 pF", fs=13)))

B.yangi(("Nuqtaviy musbat zaryad maydonining to‘rtta ekvipotensial sirti kesimi chizmada ko‘rsatilgan; ularning potensiallari "
         "120 V, 60 V, 40 V va 30 V. Eng ichki (120 V) sirtning radiusi 5 sm. 40 V li sirtdagi M nuqtada maydon "
         "kuchlanganligini toping."),
        "fzi_084", ["K4", "K3", "K8"], daraja=5,
        ifoda="40/(120*0.05/40)", birlik="V/m",
        xatolar=[("(60-40)/(120*0.05/40-120*0.05/60)", "qo‘shni sirtlar orasidagi o‘rtacha kuchlanganlikni M nuqtadagi qiymat deb olish"),
                 ("(40-30)/(120*0.05/30-120*0.05/40)", "tashqi tomondagi qo‘shni sirt bo‘yicha o‘rtacha qiymat"),
                 ("120/0.05", "eng ichki sirtdagi kuchlanganlik φ₁/r₁ ni olish")],
        t2="40**2/(120*0.05)",
        integ="Ekvipotensial sirtlar + nuqtaviy zaryad potensiali (fzi_083) + E va φ bog‘lanishi (fzi_085)",
        sabab="fzi_084 (ekvipotensial sirtlar) asl to‘plamda faqat bir jinsli maydon misolida, sodda tarzda tekshirilgan edi.",
        y=Y("φ₁ = 120 V (r₁ = 0,05 m), boshqa sirtlar: 60 V, 40 V, 30 V; M nuqta φ = 40 V sirtda.",
            "M nuqtadagi E.",
            "Nuqtaviy zaryad ekvipotensial sirtlari — konsentrik sferalar, φ = kQ/r. Maydon kuchlanganligi ekvipotensial sirtga perpendikulyar, radial yo‘nalgan, kattaligi E = kQ/r² = φ/r.",
            "kQ = φ₁r₁; r = kQ/φ; E = φ/r = φ²/(kQ).",
            "kQ = 120·0,05 = 6 V·m. 40 V li sirt radiusi r = 6/40 = 0,15 m. E = 40/0,15 ≈ 267 V/m. (Radiuslar 5, 10, 15, 20 sm — teng qadamli, potensial qadamlari esa har xil.)",
            "Teng qadamli radiuslarda potensial farqlari kamayib boradi — bu maydon zaryaddan uzoqlashgan sari susayishining grafik belgisi. Qo‘shni sirtlar bo‘yicha Δφ/Δr — faqat o‘rtacha qiymat, nuqtadagi E emas."),
        rasm=sv(480, 250,
                *[C(170, 125, r, rang=FE, fill="none", w=1.6) for r in (25, 50, 75, 100)],
                zr(170, 125, "+", r=10),
                *[lab(170 + r * 0.707, 125 - r * 0.707 + 5, s, rang=FE)
                  for r, s in ((25, "120 V"), (50, "60 V"), (75, "40 V"), (100, "30 V"))],
                nuqta(117, 178), T(108, 194, "M", anc="end", fs=14),
                L(170, 125, 145, 125, w=1.4), T(310, 100, "Q — nuqtaviy zaryad", anc="start", fs=13),
                T(310, 125, "ichki sirt: r₁ = 5 sm", anc="start", fs=13)))

B.yangi(("Yassi havo kondensatori 600 V gacha zaryadlanib, manbadan uzildi; qoplamalar oralig‘i 2 mm. So‘ng oraliq dielektrik "
         "singdiruvchanligi 3 bo‘lgan plastinka bilan to‘liq to‘ldirildi. Dielektrik sirtlarida hosil bo‘lgan bog‘langan "
         "(qutblanish) zaryadlarning sirt zichligini toping. ε₀ = 8,85·10⁻¹² F/m."),
        "fzi_081", ["K1", "K3", "K6"], daraja=5,
        ifoda="8.85e-12*600/0.002*(1-1/3)*1e6", birlik="μC/m²",
        xatolar=[("8.85e-12*600/0.002/3*1e6", "bog‘langan zaryad zichligini σ/ε deb olish (bu maydonning ε marta kamayishiga mos ulush)"),
                 ("8.85e-12*600/0.002*1e6", "dielektrikni o‘tkazgich kabi qarab, bog‘langan zaryad erkin zaryadga teng deb olish"),
                 ("8.85e-12*600/0.002*(3-1)*1e6", "qutblanish zaryadini σ(ε − 1) deb olish — bunda dielektrik ichida maydon teskari bo‘lib qolardi")],
        t2="8.85e-12*(600/0.002-600/3/0.002)*1e6",
        integ="Dielektrikning qutblanishi + kondensator maydoni (fzi_086) + zaryadning saqlanishi (manbadan uzilgan)",
        sabab="fzi_081 (dielektriklar) faqat sig‘im formulasi orqali tekshirilgan edi; qutblanish mexanizmi (bog‘langan zaryad) yo‘q edi.",
        y=Y("U₀ = 600 V, d = 2·10⁻³ m, manbadan uzilgan, ε = 3, ε₀ = 8,85·10⁻¹² F/m.",
            "Bog‘langan zaryadlar sirt zichligi σ′.",
            "Manbadan uzilgan kondensatorda qoplamalardagi erkin zaryad σ saqlanadi. Dielektrik qutblanib, sirtlarida qarama-qarshi ishorali bog‘langan zaryadlar σ′ hosil bo‘ladi; ular maydonni ε marta susaytiradi.",
            "σ = ε₀E₀ = ε₀U₀/d; E = E₀/ε = (σ − σ′)/ε₀ ⇒ σ′ = σ(1 − 1/ε).",
            "E₀ = 600/0,002 = 3·10⁵ V/m; σ = 8,85·10⁻¹²·3·10⁵ = 2,655 μC/m². σ′ = 2,655·(1 − 1/3) = 1,77 μC/m². Dielektrik ichida E = 10⁵ V/m, kuchlanish 200 V ga tushadi.",
            "Chegaraviy tekshiruv: ε = 1 da σ′ = 0 (dielektrik yo‘q), ε → ∞ da σ′ → σ (o‘tkazgich — maydon to‘liq yo‘qoladi). Javob har doim 0 va σ orasida."),
        rasm=sv(480, 235,
                T(240, 24, "600 V gacha zaryadlanib, manbadan uzilgan", fs=13),
                R(146, 44, 188, 142, fill=DI, sw=1), plast(140, 40, 140, 190), plast(340, 40, 340, 190),
                *[T(124, 62 + 28 * i, "+", fs=16, b=True) for i in range(5)],
                *[T(356, 62 + 28 * i, "−", fs=16, b=True) for i in range(5)],
                *[T(158, 64 + 28 * i, "−", fs=12) for i in range(5)],
                *[T(322, 64 + 28 * i, "+", fs=12) for i in range(5)],
                T(240, 120, "ε = 3", fs=16), olcham(140, 212, 340, 212, "d = 2 mm", d=(0, -6))))

B.yoz()
