# -*- coding: utf-8 -*-
"""8-bo‘lim. TERMODINAMIKA ASOSLARI — audit, takomillashtirish va chizmalar."""
from k import *

B = Bolim(8)
TO = "Tekshiruv ifodasi qayta hisoblandi"

# ------------------------------------------------------------------ rangli uslub (TEST_SPEC, 15.11)
QIZ = "#D64545"   # kuch
KOK = "#1F6FD1"   # tezlik, oqim
ISS = "#E8590C"   # issiqlik oqimi Q
JISM = "#E8ECF8"  # jism ichi (porshen, yuk)
SUYUQ = "#CFE6FA"  # suyuqlik
GAZ = "#EEF3FB"   # gaz
KUL = "#8A8FB0"


def ok(x1, y1, x2, y2, rang=S, w=2.5, matn=None, dx=0, dy=-8, anc="middle", fs=15):
    """Istalgan rangdagi strelka (uchi — to‘ldirilgan uchburchak)."""
    a = math.atan2(y2 - y1, x2 - x1); u = 11; k = 5
    bx, by = x2 - u * math.cos(a), y2 - u * math.sin(a)
    s = L(x1, y1, bx, by, rang=rang, w=w)
    s += PG([(x2, y2), (bx + k * math.sin(a), by - k * math.cos(a)), (bx - k * math.sin(a), by + k * math.cos(a))],
            rang=rang, w=1, fill=rang)
    if matn:
        s += T(x2 + dx, y2 + dy, matn, anc=anc, rang=rang, fs=fs)
    return s


def gaz(x, y, w, h, zich=22):
    """Gaz sohasi: och fon va molekulalar (nuqtalar)."""
    s = f"<rect x='{x:g}' y='{y:g}' width='{w:g}' height='{h:g}' fill='{GAZ}' stroke='none'/>"
    i = 0
    for yy in range(int(y) + 9, int(y + h) - 4, zich):
        for xx in range(int(x) + 8 + (i % 2) * zich // 2, int(x + w) - 4, zich):
            s += f"<circle cx='{xx}' cy='{yy}' r='1.8' fill='{KUL}'/>"
        i += 1
    return s


def yt(x, y, matn, fs=14, anc="middle"):
    """Gaz ustidagi yozuv: orqasida och fon (nuqtalar yozuvga tushmasin)."""
    w = len(matn) * fs * 0.56 + 8
    x0 = x - w / 2 if anc == "middle" else (x - 4 if anc == "start" else x - w + 4)
    return (f"<rect x='{x0:.1f}' y='{y - fs - 1:g}' width='{w:.1f}' height='{fs + 7:g}' fill='{GAZ}' stroke='none'/>"
            + T(x, y, matn, anc=anc, fs=fs))


def silindr_tik(x, y, w, h):
    """Yuqorisi ochiq tik silindr devorlari."""
    return PL([(x, y), (x, y + h), (x + w, y + h), (x + w, y)], w=2.5)


def porshen(x, y, w, h=14):
    return R(x, y, w, h, fill=JISM)


def alanga(cx, y, h=26):
    """Gorelka alangasi (pastki nuqtasi y)."""
    return (P(f"M{cx - 9:g} {y:g} Q{cx - 14:g} {y - h * 0.55:g} {cx:g} {y - h:g} Q{cx + 14:g} {y - h * 0.55:g} {cx + 9:g} {y:g} Z",
              rang=ISS, w=1.5, fill="#FBD3B8") + R(cx - 16, y, 32, 8, fill=JISM))


def termometr(x, y, h):
    return (R(x - 4, y, 8, h, rx=4, fill="#fff", sw=1.5) + C(x, y + h + 5, 7, rang=S, fill=KUL, w=1.5)
            + L(x, y + h * 0.45, x, y + h + 2, rang=KUL, w=3))


def muz(x, y, a=18):
    return R(x, y, a, a, fill="#F7FBFF", sw=1.5, rx=2)


def dvig_blok(x, y, w, h, matn1, matn2=None, fill=JISM):
    s = R(x, y, w, h, fill=fill, rx=4)
    if matn2:
        s += T(x + w / 2, y + h / 2 - 3, matn1, fs=14) + T(x + w / 2, y + h / 2 + 15, matn2, fs=14, b=True)
    else:
        s += T(x + w / 2, y + h / 2 + 5, matn1, fs=14)
    return s


def ishchi(cx, cy, r=28, nom="ishchi jism"):
    return C(cx, cy, r, fill=GAZ) + T(cx, cy - 2, nom.split()[0], fs=12) + T(cx, cy + 12, " ".join(nom.split()[1:]), fs=12)


# ------------------------------------------------------------------ 1 — murakkablashtirildi
B.asl(1, "murakkablashtirildi", 4, "fzi_072", ["K1", "K3", "K6"], asl_daraja=2,
      integ="Termodinamikada ish + gidrostatik muvozanat (porshen og‘irligi) + birinchi qonun (fzi_074)",
      sabab="Asl savol bitta nisbatni (A = 2Q/5) qo‘llashdan iborat, 2-daraja. Endi bosim porshen og‘irligi va atmosfera bosimidan tiklanadi, ish esa porshen ko‘tarilishiga aylantiriladi.",
      fizik="Asl javob (200 J) to‘g‘ri edi; 333 J varianti asoslanmagan edi. Yangi model: porshen erkin, sekin ko‘tariladi — bosim p = p₀ + mg/S o‘zgarmas, A = 2Q/5 = pSΔh.",
      mat="Yangi javob 33,3 sm Python bilan ikki usulda (ish orqali va ΔV orqali) hisoblandi.",
      savol=("Tik silindrda massasi 10 kg, yuzi 50 sm² bo‘lgan erkin porshen ostida bir atomli ideal gaz bor; tashqi "
             "atmosfera bosimi 10⁵ Pa. Gazga sekin 500 J issiqlik berildi. Porshen qanchaga ko‘tariladi? "
             "Ishqalanish yo‘q, g = 10 m/s²."),
      ifoda="500*2/5/(1e5+10*10/5e-3)/5e-3*100", birlik="sm",
      xatolar=[("500*2/5/1e5/5e-3*100", "porshen og‘irligini hisobga olmay, gaz bosimini p₀ deb olish"),
               ("500*3/5/(1e5+10*10/5e-3)/5e-3*100", "ichki energiya o‘zgarishini (3Q/5) ish deb olish"),
               ("500/(1e5+10*10/5e-3)/5e-3*100", "berilgan issiqlikning hammasi ishga ketadi deb olish")],
      t2="(2/5)*500/(1.2e5*50e-4)*100",
      y=Y("m = 10 kg, S = 50 sm² = 5·10⁻³ m², p₀ = 10⁵ Pa, Q = 500 J, gaz bir atomli, g = 10 m/s².",
          "Porshenning ko‘tarilish balandligi Δh.",
          "Porshen erkin va sekin harakatlanadi — har paytda muvozanatda: gaz bosimi o‘zgarmas, p = p₀ + mg/S. Jarayon izobarik; birinchi qonun Q = ΔU + A.",
          "p = p₀ + mg/S; A = pΔV = pSΔh; bir atomli gazda ΔU = (3/2)pΔV, demak Q = (5/2)pΔV va A = 2Q/5.",
          "p = 10⁵ + 100/5·10⁻³ = 1,2·10⁵ Pa. A = 2·500/5 = 200 J. ΔV = A/p = 200/1,2·10⁵ ≈ 1,67·10⁻³ m³; Δh = ΔV/S = 1,67·10⁻³/5·10⁻³ ≈ 0,333 m = 33,3 sm.",
          "Gaz ishi ikki qismga bo‘linadi: atmosferani surish (p₀SΔh = 167 J) va porshenni ko‘tarish (mgΔh = 33 J). Bosimni topishda porshen og‘irligini unutish — eng ko‘p uchraydigan xato."),
      rasm=ch(svg(460, 270,
                  silindr_tik(150, 30, 130, 195), gaz(152, 126, 126, 97), porshen(152, 112, 126, 14),
                  R(185, 80, 60, 32, fill=JISM), T(215, 101, "m", it=True),
                  nuqtali(130, 112, 300, 112), olcham(310, 70, 310, 112, "Δh", d=(18, 4)),
                  T(330, 40, "p₀ = 10⁵ Pa", anc="start", fs=14), T(330, 150, "S = 50 sm²", anc="start", fs=14),
                  T(330, 175, "bir atomli gaz", anc="start", fs=14),
                  alanga(215, 258), ok(170, 254, 170, 232, rang=ISS, matn="Q = 500 J", dx=-12, dy=8, anc="end"))))

# ------------------------------------------------------------------ 2 — murakkablashtirildi
B.asl(2, "murakkablashtirildi", 5, "fzi_074", ["K3", "K6", "K7"], asl_daraja=2,
      integ="Birinchi qonun + elastik kuch (prujina) + p–V diagrammada ish (fzi_072)",
      sabab="Asl savol ΔU = 5Q/7 nisbatini qo‘llashdan iborat (2-daraja). Prujinali porshen bosimni hajmga chiziqli bog‘laydi: ish trapetsiya yuzasi, ΔU esa pV o‘zgarishidan topiladi.",
      fizik="Asl javob (500 J) to‘g‘ri edi. Yangi model: porshen muvozanatda, p = p₀ + kx/S; boshida prujina deformatsiyalanmagan, demak p₁ = p₀.",
      mat="Yangi javob 1 150 J ikki usulda: Q = ΔU + (p₁ + p₂)ΔV/2 va Q = ΔU + p₀ΔV + kx²/2.",
      savol=("Gorizontal silindrda porshen bilan ikki atomli ideal gaz qamalgan; porshen yuzi 100 sm², silindr tubidan "
             "porshengacha masofa 20 sm. Porshen tashqi tomondan bikrligi 10 kN/m bo‘lgan prujina orqali qo‘zg‘almas devorga "
             "ulangan; boshida prujina deformatsiyalanmagan, atmosfera bosimi 10⁵ Pa. Gaz sekin isitilganda porshen 10 sm "
             "siljidi. Gazga qancha issiqlik berilgan? Ishqalanish yo‘q."),
      ifoda="(1e5+2e5)/2*1e-3+2.5*(2e5*3e-3-1e5*2e-3)", birlik="J",
      xatolar=[("2.5*(2e5*3e-3-1e5*2e-3)", "faqat ichki energiya o‘zgarishi — gaz ishi unutilgan"),
               ("(1e5+2e5)/2*1e-3+1.5*(2e5*3e-3-1e5*2e-3)", "gazni bir atomli deb, ΔU = (3/2)Δ(pV) olish"),
               ("3.5*1e5*1e-3", "prujinani unutib, jarayonni p₀ bosimdagi izobarik deb olish")],
      t2="2.5*(2e5*3e-3-1e5*2e-3)+1e5*1e-3+1e4*0.1**2/2",
      y=Y("S = 100 sm² = 10⁻² m², l₁ = 20 sm, k = 10⁴ N/m, x = 10 sm, p₀ = 10⁵ Pa, gaz ikki atomli (i = 5).",
          "Gazga berilgan issiqlik Q.",
          "Porshen sekin siljiydi — har paytda kuchlar muvozanati: pS = p₀S + kx. Bosim siljishga (demak, hajmga) chiziqli bog‘liq, p–V diagrammada jarayon — to‘g‘ri chiziq kesmasi.",
          "p₂ = p₀ + kx/S; A = (p₁ + p₂)ΔV/2; ΔU = (5/2)(p₂V₂ − p₁V₁); Q = ΔU + A.",
          "V₁ = 10⁻²·0,2 = 2·10⁻³ m³, V₂ = 3·10⁻³ m³, ΔV = 10⁻³ m³. p₂ = 10⁵ + 10⁴·0,1/10⁻² = 2·10⁵ Pa. A = 1,5·10⁵·10⁻³ = 150 J. ΔU = 2,5(600 − 200) = 1 000 J. Q = 1 150 J. Tekshirish: A = p₀ΔV + kx²/2 = 100 + 50 = 150 J.",
          "Ichki energiyani doim ΔU = (i/2)Δ(pV) ko‘rinishida yozing — bunda ν va T ni bilish shart emas. Prujinali porshenda gaz ishi atmosferani surish va prujina energiyasiga sarflanadi."),
      rasm=ch(svg(480, 250,
                  L(40, 80, 330, 80, w=2.5), L(40, 180, 330, 180, w=2.5), devor(40, 70, 190, chap=True),
                  gaz(41, 82, 159, 96), porshen(200, 82, 14, 96), L(214, 130, 250, 130),
                  prujina(250, 130, 420, 130, n=10), devor(430, 90, 170, chap=False), L(420, 130, 430, 130),
                  T(335, 112, "k = 10 kN/m", fs=14), olcham(40, 55, 200, 55, "20 sm", d=(0, -6)),
                  T(240, 235, "S = 100 sm²", fs=14, anc="start"), T(350, 60, "p₀ = 10⁵ Pa", fs=14, anc="start"),
                  yt(120, 150, "ikki atomli", fs=13), ok(150, 240, 150, 188, rang=ISS, matn="Q", dx=12, dy=36, anc="start"))))

# ------------------------------------------------------------------ 3 — murakkablashtirildi
B.asl(3, "murakkablashtirildi", 4, "fzi_074", ["K4", "K6", "K1"], asl_daraja=3,
      integ="p–V grafigi + birinchi qonun + issiqlik dvigateli (fzi_076)",
      sabab="Asl savol (sikl yuzasi) 3-daraja va 4-savol bilan bir xil sikl. Grafik saqlanib, ikki atomli gaz uchun sovitkichga berilgan issiqlik so‘raldi: issiqlik chiqadigan ikki bosqichni topish kerak.",
      fizik="Asl javob (400 J) to‘g‘ri edi; 1 200 J varianti asoslanmagan edi. Yangi model: issiqlik 3→4 (izoxorik sovish) va 4→1 (izobarik siqilish) bosqichlarida chiqadi.",
      mat="Yangi javob 2 200 J ikki usulda: Q₂ = Q₁ − A va Q₂ = |Q₃₄| + |Q₄₁|.",
      savol=("Ikki atomli ideal gaz grafikda ko‘rsatilgan sikl bo‘yicha 1 (1 l; 10⁵ Pa) → 2 (1 l; 3·10⁵ Pa) → "
             "3 (3 l; 3·10⁵ Pa) → 4 (3 l; 10⁵ Pa) → 1 yo‘nalishda ishlaydi. Bir siklda gaz sovitkichga qancha issiqlik beradi?"),
      ifoda="2.5*3e-3*2e5+3.5*1e5*2e-3", birlik="J",
      xatolar=[("1.5*1e-3*2e5+2.5*3e5*2e-3-400", "bir atomli gaz formulalarini qo‘llash"),
               ("2.5*3e-3*2e5", "faqat 3→4 izoxorik sovishni hisoblab, 4→1 izobarik siqilishni unutish"),
               ("2.5*1e-3*2e5+3.5*3e5*2e-3", "sovitkichga berilgan emas, isitkichdan olingan issiqlik Q₁")],
      t2="2.5*1e-3*2e5+3.5*3e5*2e-3-2e5*2e-3",
      y=Y("Sikl: 1 (1 l; 1·10⁵ Pa), 2 (1 l; 3·10⁵ Pa), 3 (3 l; 3·10⁵ Pa), 4 (3 l; 1·10⁵ Pa); gaz ikki atomli (i = 5).",
          "Bir siklda sovitkichga berilgan issiqlik Q₂.",
          "Sikl soat mili bo‘yicha o‘tiladi — gaz musbat ish bajaradi. Izoxorik bosqichda Q = (5/2)VΔp, izobarik bosqichda Q = (7/2)pΔV. Issiqlik bosim yoki hajm kamayadigan bosqichlarda (3→4, 4→1) chiqadi.",
          "Q₃₄ = (5/2)V₃(p₃ − p₄); Q₄₁ = (7/2)p₁(V₄ − V₁); Q₂ = |Q₃₄| + |Q₄₁|.",
          "|Q₃₄| = 2,5·3·10⁻³·2·10⁵ = 1 500 J; |Q₄₁| = 3,5·10⁵·2·10⁻³ = 700 J; Q₂ = 2 200 J. Tekshirish: Q₁ = Q₁₂ + Q₂₃ = 500 + 2 100 = 2 600 J, A = 2·10⁵·2·10⁻³ = 400 J, Q₂ = Q₁ − A = 2 200 J.",
          "Siklda issiqlik qayerda kirib, qayerda chiqishini har bosqichning ΔU va A ishorasi bo‘yicha aniqlang; sikl yuzasi — faqat Q₁ va Q₂ ayirmasi."))

# ------------------------------------------------------------------ 4
B.asl(4, "saqlandi", 4, "fzi_076", ["K3", "K6", "K2"], asl_daraja=4, t2="2e5*2e-3/(1.5*1e-3*2e5+2.5*3e5*2e-3)*100",
      integ="Birinchi qonun (fzi_074) + issiqlik dvigateli FIK i",
      fizik="Model to‘g‘ri: gaz faqat izoxorik qizish va izobarik kengayishda issiqlik oladi.",
      mat=f"{TO}: 22,2 %; ikkinchi usul — η = A/Q₁ = 400/(300 + 1 500).",
      y=Y("Bir atomli gaz; sikl: (1 l; 10⁵ Pa) → (1 l; 3·10⁵ Pa) → (3 l; 3·10⁵ Pa) → (3 l; 10⁵ Pa) → boshlang‘ich holat.",
          "Siklning FIK i η.",
          "Issiqlik dvigatelining FIK i — sikl ishining isitkichdan olingan issiqlikka nisbati. Issiqlik faqat temperatura ko‘tariladigan bosqichlarda olinadi.",
          "A = ΔpΔV; Q_izox = (3/2)VΔp; Q_izob = (5/2)pΔV; η = A/Q₁.",
          "A = 2·10⁵·2·10⁻³ = 400 J. Q₁ = 1,5·10⁻³·2·10⁵ + 2,5·3·10⁵·2·10⁻³ = 300 + 1 500 = 1 800 J. η = 400/1 800 ≈ 22,2 %.",
          "Real sikl FIK ini doim shu temperaturalar orasidagi Karno FIK i bilan solishtiring: bu yerda T_max/T_min = 9, Karno 88,9 % — real sikl undan ancha kichik bo‘lishi kerak."),
      xato={"A": "T_min/T_max nisbatini FIK deb olish (1/9)",
            "C": "Q₁ ga faqat izobarik kengayish issiqligini olish: 400/1 500",
            "D": "eng yuqori va eng past temperaturalar uchun Karno FIK i: 1 − 1/9"})

# ------------------------------------------------------------------ 5 — murakkablashtirildi
B.asl(5, "murakkablashtirildi", 4, "fzi_075", ["K3", "K6", "K1"], asl_daraja=2,
      integ="Adiabatik jarayon + energiyaning saqlanishi (mexanika)",
      sabab="Asl savol A = (3/2)νRΔT ga son qo‘yishdan iborat (2-daraja). Gaz ishi porshenning kinetik energiyasiga aylanadi — termodinamika va mexanika tabiiy bog‘lanadi.",
      fizik="Asl javob (1 250 J) to‘g‘ri edi. Yangi model: qobiq issiqlik o‘tkazmaydi (Q = 0), narigi tomonda vakuum — gaz ishi to‘liq porshen kinetik energiyasiga aylanadi.",
      mat="Yangi javob 15,8 m/s Python bilan ikki usulda hisoblandi.",
      savol=("Issiqlik o‘tkazmaydigan gorizontal silindrda massasi 10 kg bo‘lgan porshen 2 mol bir atomli ideal gazni qamab "
             "turibdi; porshenning narigi tomonida vakuum. Porshen qo‘yib yuborildi. Gaz temperaturasi 50 K ga pasaygan "
             "paytda porshen tezligi qanday bo‘ladi? Ishqalanish yo‘q, gaz massasini hisobga olmang. R = 8,31 J/(mol·K)."),
      ifoda="sqrt(2*1.5*2*8.31*50/10)", birlik="m/s",
      xatolar=[("sqrt(2*2*8.31*50/10)", "gaz ishini izobarik jarayondagidek νRΔT deb olish"),
               ("sqrt(2*2.5*2*8.31*50/10)", "gazni ikki atomli deb, ΔU = (5/2)νRΔT olish"),
               ("sqrt(1.5*2*8.31*50/10)", "kinetik energiya formulasida ½ ni unutish")],
      t2="sqrt(3*8.31*2*50/10)",
      y=Y("m = 10 kg, ν = 2 mol, gaz bir atomli, ΔT = −50 K, Q = 0, porshen ortida vakuum.",
          "Porshen tezligi v.",
          "Issiqlik almashinuvi yo‘q — jarayon adiabatik: gaz ishi ichki energiyasining kamayishi hisobiga bajariladi. Tashqi bosim nol, ishqalanish yo‘q — bu ish to‘liq porshenning kinetik energiyasiga aylanadi.",
          "A = −ΔU = (3/2)νR|ΔT|; mv²/2 = A.",
          "A = 1,5·2·8,31·50 ≈ 1 247 J. v = √(2A/m) = √(2·1 247/10) ≈ 15,8 m/s.",
          "Energiya zanjiri: gaz ichki energiyasi → gaz ishi → porshen kinetik energiyasi. Q = 0 bo‘lsa ham ish nolga teng emas — ish ichki energiya hisobiga bajariladi."),
      rasm=ch(svg(480, 220,
                  f"<rect x='30' y='60' width='420' height='10' fill='url(#sht)'/>", f"<rect x='30' y='170' width='420' height='10' fill='url(#sht)'/>",
                  f"<rect x='20' y='60' width='10' height='120' fill='url(#sht)'/>", f"<rect x='450' y='60' width='10' height='120' fill='url(#sht)'/>",
                  R(30, 70, 420, 100, fill="none", sw=2.5), gaz(32, 72, 188, 96), porshen(220, 72, 22, 96),
                  T(250, 125, "m", it=True, anc="start"), T(350, 125, "vakuum", fs=14, rang=KUL),
                  ok(250, 45, 310, 45, rang=KOK, matn="v", dx=10, dy=5, anc="start"),
                  yt(125, 112, "ν = 2 mol"), yt(125, 136, "bir atomli", fs=13),
                  T(240, 205, "issiqlik o‘tkazmaydigan qobiq", fs=13, rang=KUL))))

# ------------------------------------------------------------------ 6 — murakkablashtirildi
B.asl(6, "murakkablashtirildi", 4, "fzi_076", ["K3", "K6", "K8"], asl_daraja=2,
      integ="Karno FIK i + issiqlik balansi (oqar suv bilan sovitish, fzi_073)",
      sabab="Asl savol η = 1 − T₂/T₁ ga son qo‘yishdan iborat (2-daraja); 50 % varianti asoslanmagan edi. Sovitkichga beriladigan issiqlik quvvati oqar suvni isitishi bilan bog‘landi.",
      fizik="Asl javob (62,5 %) to‘g‘ri edi. Yangi model: ideal mashina, P₂ = P·T₂/(T₁ − T₂); P₂ oqar suvni isitadi: P₂ = μcΔt.",
      mat="Yangi javob 14,3 K ikki usulda: P₂ = P(1/η − 1) va P₂ = P·T₂/(T₁ − T₂).",
      savol=("Ideal issiqlik mashinasining isitkichi 527 °C, sovitkichi 27 °C temperaturada; mashinaning foydali quvvati "
             "10 kW. Sovitkich vazifasini oqar suv bajaradi: undan sekundiga 0,1 kg suv o‘tadi. Suv sovitkichdan "
             "o‘tishda necha kelvinga isiydi? c = 4200 J/(kg·K)."),
      ifoda="10e3*300/(800-300)/(0.1*4200)", birlik="K",
      xatolar=[("10e3/(0.1*4200)", "sovitkichga beriladigan quvvatni foydali quvvatga teng deb olish"),
               ("10e3/(1-300/800)/(0.1*4200)", "isitkichdan olinadigan butun quvvat suvga beriladi deb olish"),
               ("10e3*27/(527-27)/(0.1*4200)", "FIK ni Selsiy temperaturalari bilan hisoblash")],
      t2="10e3*(1/(1-300/800)-1)/420",
      y=Y("t₁ = 527 °C, t₂ = 27 °C, P = 10 kW, μ = 0,1 kg/s, c = 4200 J/(kg·K).",
          "Sovituvchi suvning isishi Δt.",
          "Ideal (Karno) mashina: FIK absolyut temperaturalar bilan aniqlanadi. Isitkichdan olingan quvvatning foydali ishga aylanmagan qismi sovitkichga — oqar suvga beriladi.",
          "η = 1 − T₂/T₁; P₁ = P/η; P₂ = P₁ − P = P·T₂/(T₁ − T₂); P₂ = μcΔt.",
          "T₁ = 800 K, T₂ = 300 K, η = 0,625. P₁ = 16 kW, P₂ = 6 kW. Δt = 6 000/(0,1·4200) ≈ 14,3 K.",
          "Hatto ideal mashina ham olingan issiqlikning T₂/T₁ qismini sovitkichga berishga majbur — elektr stansiyalari sovitish suvini shu sababli ko‘p talab qiladi."),
      rasm=ch(svg(460, 290,
                  dvig_blok(110, 20, 200, 48, "Isitkich", "527 °C"), ishchi(210, 140),
                  dvig_blok(110, 212, 200, 48, "Sovitkich (oqar suv)", "27 °C", fill=SUYUQ),
                  ok(210, 70, 210, 108, rang=ISS, matn="Q₁", dx=12, dy=-10, anc="start"),
                  ok(210, 170, 210, 210, rang=ISS, matn="Q₂", dx=12, dy=-12, anc="start"),
                  ok(240, 140, 330, 140, rang=S, matn="P = 10 kW", dx=6, dy=5, anc="start"),
                  ok(20, 236, 106, 236, rang=KOK, matn="0,1 kg/s", dx=-44, dy=-16), ok(314, 236, 400, 236, rang=KOK))))

# ------------------------------------------------------------------ 7 — murakkablashtirildi
B.asl(7, "murakkablashtirildi", 4, "fzi_076", ["K1", "K7", "K8"], asl_daraja=3,
      integ="Karno FIK i — ikki usulni taqqoslash",
      sabab="Asl savol T₁ = T₂/(1 − η) ni ikki marta qo‘llashdan iborat (3-daraja). Endi FIK ni oshirishning ikki yo‘li taqqoslanadi: bu fizik xulosani (sovitkichni pasaytirish samaraliroq) talab qiladi.",
      fizik="Asl javob (100 K) to‘g‘ri edi; 60 K varianti endi ikkinchi usulning to‘g‘ri natijasi. ΔT₁ = 100 K, ΔT₂ = 60 K.",
      mat="Yangi javob 5/3 ≈ 1,67 ikki usulda: alohida temperaturalar va ΔT₁/ΔT₂ = T₁/T₂′ formulasi (400/240).",
      savol=("Ideal issiqlik mashinasining sovitkichi 300 K temperaturada, FIK i 25 %. FIK ni 40 % ga yetkazishning ikki "
             "usuli bor: sovitkich temperaturasi o‘zgarmagan holda isitkichni ΔT₁ ga qizdirish yoki isitkich temperaturasi "
             "o‘zgarmagan holda sovitkichni ΔT₂ ga sovitish. ΔT₁/ΔT₂ nisbatini toping."),
      ifoda="(300/0.6-300/0.75)/(300-0.6*300/0.75)", birlik="",
      xatolar=[("1", "ikki usulni simmetrik deb, temperatura o‘zgarishlarini teng deb olish"),
               ("(300-0.6*300/0.75)/(300/0.6-300/0.75)", "nisbatni teskari olish (ΔT₂/ΔT₁)"),
               ("(400*0.4/0.25-400)/(300-0.6*300/0.75)", "FIK ni isitkich temperaturasiga proporsional deb, ΔT₁ = 240 K olish")],
      t2="(300/(1-0.4)-300/(1-0.25))/(300-300/(1-0.25)*(1-0.4))",
      y=Y("T₂ = 300 K, η₁ = 25 %, η₂ = 40 %.",
          "ΔT₁/ΔT₂ nisbati.",
          "Ideal (Karno) mashina FIK i faqat T₂/T₁ nisbatiga bog‘liq: FIK ni 40 % ga yetkazish uchun T₂/T₁ = 0,6 bo‘lishi kerak.",
          "η = 1 − T₂/T₁ ⇒ T₁ = T₂/(1 − η).",
          "Boshida T₁ = 300/0,75 = 400 K. 1-usul: T₁′ = 300/0,6 = 500 K, ΔT₁ = 100 K. 2-usul: T₂′ = 0,6·400 = 240 K, ΔT₂ = 60 K. ΔT₁/ΔT₂ = 100/60 ≈ 1,67.",
          "Temperatura bir xil kattalikka o‘zgartirilsa, sovitkichni sovitish FIK ni ko‘proq oshiradi: η = 1 − T₂/T₁ da T₂ suratda turadi. Umumiy holda ΔT₁/ΔT₂ = T₁/T₂′."),
      rasm=ch(svg(460, 270,
                  dvig_blok(120, 20, 180, 48, "Isitkich", "T₁"), ishchi(210, 135),
                  dvig_blok(120, 202, 180, 48, "Sovitkich", "T₂ = 300 K", fill=SUYUQ),
                  ok(210, 70, 210, 103, rang=ISS, matn="Q₁", dx=12, dy=-8, anc="start"),
                  ok(210, 165, 210, 200, rang=ISS, matn="Q₂", dx=12, dy=-10, anc="start"),
                  ok(240, 135, 320, 135, rang=S, matn="A", dx=8, dy=5, anc="start"),
                  T(310, 40, "+ΔT₁", anc="start", fs=14, rang=QIZ), T(310, 230, "−ΔT₂", anc="start", fs=14, rang=KOK),
                  T(20, 125, "η: 25 % → 40 %", anc="start", fs=14))))

# ------------------------------------------------------------------ 8 — tahrirlandi
B.asl(8, "tahrirlandi", 4, "fzi_073", ["K3", "K2", "K8"], asl_daraja=4, t2="(0.2*4200*30-0.1*2100*10)/330000*1000",
      sabab="Asl A variant (50 g) hech qanday tipik xatodan kelib chiqmaydi — o‘rniga muz issiqlik sig‘imini suvniki deb olish xatosi (63,6 g) qo‘yildi.",
      fizik="Model to‘g‘ri: suv 0 °C gacha sovib beradigan issiqlik muzni to‘liq eritishga yetmaydi — oxirgi temperatura 0 °C.",
      mat=f"{TO}: 70 g; ikkinchi usul — butun muzni eritish uchun 33 000 J kerak, mavjud 23 100 J ning ulushi 0,7.",
      var={"A": "63,6 g"},
      y=Y("Suv: 200 g, 30 °C, c_s = 4200 J/(kg·K); muz: 100 g, −10 °C, c_m = 2100 J/(kg·K); λ = 330 kJ/kg.",
          "Eriydigan muz massasi.",
          "Issiqlik balansi; avval muz to‘liq eriydimi yoki yo‘qmi baholanadi. Yetmasa — aralashma 0 °C da qoladi va muzning bir qismi eriydi.",
          "Q_ber = c_s m_s (30 − 0); Q_is = c_m m_m (0 − (−10)); Δm = (Q_ber − Q_is)/λ.",
          "Q_ber = 0,2·4200·30 = 25 200 J; Q_is = 0,1·2100·10 = 2 100 J; erishga 23 100 J qoladi. Δm = 23 100/330 000 = 0,07 kg = 70 g < 100 g — taxmin to‘g‘ri.",
          "Fazaviy o‘tishli balans masalasida avval «chegaraviy» issiqliklarni solishtiring: suv 0 °C gacha bera oladigan issiqlik va muzni to‘liq eritish uchun kerakli issiqlik."),
      xato={"A": "muzning solishtirma issiqlik sig‘imini suvniki (4200) deb olish",
            "C": "muzni −10 °C dan 0 °C gacha isitishni unutish: 25 200/330 000",
            "D": "issiqlik balansini tekshirmay, butun muz eriydi deb olish"},
      rasm=ch(svg(480, 240,
                  R(100, 50, 200, 170, fill="#fff", sw=2.5), suv(116, 110, 168, 96, SUYUQ), PL([(116, 60), (116, 206), (284, 206), (284, 60)], w=2),
                  muz(140, 112), muz(170, 116), muz(205, 111), muz(236, 117),
                  termometr(262, 30, 140), T(310, 90, "suv: 200 g, 30 °C", anc="start", fs=14),
                  T(310, 120, "muz: 100 g, −10 °C", anc="start", fs=14), T(200, 236, "kalorimetr", fs=13, rang=KUL))))

# ------------------------------------------------------------------ 9
B.asl(9, "saqlandi", 4, "fzi_073", ["K3", "K6", "K2"], asl_daraja=4,
      t2="(0.01*2.3e6+0.01*4200*100+0.5*4200*20)/((0.5+0.01)*4200)",
      fizik="Model to‘g‘ri: bug‘ kondensatlanadi, hosil bo‘lgan suv qaror temperaturasigacha soviydi.",
      mat=f"{TO}: 32,3 °C; ikkinchi usul — umumiy issiqliklar yig‘indisini umumiy issiqlik sig‘imiga bo‘lish.",
      y=Y("Suv: 500 g, 20 °C; bug‘: 10 g, 100 °C; r = 2,3 MJ/kg; c = 4200 J/(kg·K).",
          "Qaror topgan temperatura t.",
          "Issiqlik balansi: bug‘ kondensatlanib, so‘ng hosil bo‘lgan suv t gacha soviydi; sovuq suv t gacha isiydi.",
          "rm_b + cm_b(100 − t) = cm_s(t − 20).",
          "23 000 + 42(100 − t) = 2100(t − 20) ⇒ 23 000 + 4 200 + 42 000 = 2 142t ⇒ t ≈ 32,3 °C.",
          "Bug‘ning asosiy issiqlik manbai — kondensatsiya: 10 g bug‘ 100 °C dagi 10 g suvga qaraganda deyarli 6,5 marta ko‘p issiqlik beradi."),
      xato={"A": "kondensatsiya issiqligini unutish",
            "B": "kondensatsiyadan hosil bo‘lgan suvning 100 °C dan t gacha sovishini unutish",
            "D": "temperaturalarning oddiy o‘rtachasi (20 + 100)/2"},
      rasm=ch(svg(460, 240,
                  P("M60 110 Q40 150 60 190 L140 190 Q160 150 140 110 Z", fill="#fff"), L(85, 110, 85, 70), L(115, 110, 115, 70),
                  suv(62, 150, 76, 38, SUYUQ), alanga(100, 225), P("M100 70 L100 45 L330 45 L330 150", w=3),
                  ok(170, 60, 240, 60, rang=KUL, w=1.6), T(215, 82, "bug‘: 100 °C, 10 g", fs=14),
                  R(280, 100, 110, 110, fill="#fff", sw=2.5), suv(282, 130, 106, 78, SUYUQ),
                  T(335, 232, "suv: 500 g, 20 °C", fs=14))))

# ------------------------------------------------------------------ 10 — murakkablashtirildi
B.asl(10, "murakkablashtirildi", 4, "fzi_074", ["K1", "K3", "K8"], asl_daraja=1,
      integ="Birinchi qonun + ishqalanish kuchining ishi (mexanika)",
      sabab="Asl savol ΔU = Q + A_tashqi ga son qo‘yishdan iborat (1-daraja). Ishqalanish qo‘shildi: tashqi ishning bir qismi gazga ish sifatida emas, issiqlik sifatida yetadi.",
      fizik="Asl javob (+300 J) to‘g‘ri edi. Yangi model: porshen sekin siljiydi (kinetik energiyasi nolga yaqin); porshen gaz ustida A_t − |A_ishq| ish bajaradi, ishqalanish issiqligining yarmi gazga o‘tadi.",
      mat="Yangi javob 250 J ikki usulda: alohida ish va issiqliklar bo‘yicha hamda energiya balansi (500 − 200 − 50).",
      savol=("Silindrdagi gaz porshen yordamida sekin siqildi. Tashqi kuch porshen ustida 500 J ish bajardi; porshen va "
             "silindr devori orasidagi ishqalanish kuchi ishining moduli 100 J, ishqalanishda ajralgan issiqlikning yarmi "
             "gazga o‘tadi. Siqish davomida gaz silindr devorlari orqali atrofga 200 J issiqlik berdi. Gaz ichki "
             "energiyasining o‘zgarishini toping."),
      ifoda="(500-100)+100/2-200", birlik="J",
      xatolar=[("500-200", "ishqalanishni hisobga olmaslik (yoki uning hamma issiqligini gazga berish)"),
               ("500-100-200", "ishqalanish issiqligining gazga o‘tgan qismini unutish"),
               ("500+200", "gaz bergan issiqlikni ishora xatosi bilan qo‘shish")],
      t2="500-200-100/2",
      y=Y("A_t = 500 J, |A_ishq| = 100 J, ishqalanish issiqligining ½ qismi gazga; gaz atrofga Q_ch = 200 J beradi.",
          "Gaz ichki energiyasining o‘zgarishi ΔU.",
          "Porshen sekin siljiydi — unga ta’sir etuvchi kuchlar ishlarining yig‘indisi nolga yaqin. Porshen gaz ustida A = A_t − |A_ishq| ish bajaradi. Ishqalanish ishi issiqlikka aylanadi; uning yarmi gazga beriladi.",
          "ΔU = A + Q; A = A_t − |A_ishq|; Q = ½|A_ishq| − Q_ch.",
          "A = 500 − 100 = 400 J; Q = 50 − 200 = −150 J; ΔU = 400 − 150 = +250 J. Tekshirish (energiya balansi): 500 J kirdi, atrofga 200 J va devorlarga 50 J ketdi — gazda 250 J qoldi.",
          "Ishqalanish ishi yo‘qolmaydi — u issiqlikka aylanadi. Shu issiqlik qayerga ketishini aniqlash masalaning kaliti."),
      rasm=ch(svg(480, 230,
                  L(40, 70, 330, 70, w=2.5), L(40, 170, 330, 170, w=2.5), devor(40, 60, 180, chap=True),
                  gaz(41, 72, 179, 96), porshen(220, 72, 18, 96), L(238, 120, 300, 120, w=3),
                  ok(390, 120, 304, 120, rang=QIZ, matn="F", dx=40, dy=-10), T(390, 150, "A = 500 J", fs=14, anc="start"),
                  *[L(222 + 5 * i, 68, 226 + 5 * i, 62, w=1.2) for i in range(3)],
                  *[L(222 + 5 * i, 172, 226 + 5 * i, 178, w=1.2) for i in range(3)],
                  T(230, 50, "ishqalanish: 100 J", fs=13), ok(130, 175, 130, 220, rang=ISS, matn="200 J", dx=10, dy=-8, anc="start"),
                  ok(90, 65, 90, 22, rang=ISS, matn="Q", dx=10, dy=12, anc="start"))))

# ------------------------------------------------------------------ 11 — murakkablashtirildi
B.asl(11, "murakkablashtirildi", 5, "fzi_071", ["K1", "K7", "K8"], asl_daraja=1,
      integ="Ichki energiya + gaz massasining o‘zgarishi (fzi_063) + Klapeyron–Mendeleyev tenglamasi",
      sabab="Asl savol U = (3/2)pV ga son qo‘yishdan iborat (1-daraja). Shu formula nostandart vaziyatga — havosi tashqariga chiqib turadigan xonani isitishga qo‘llandi: U = (5/2)pV, p va V o‘zgarmas, demak U o‘zgarmaydi.",
      fizik="Asl javob (300 J) to‘g‘ri edi. Yangi model: xona havosining ichki energiyasi U = (i/2)νRT = (i/2)pV; isitishda ν kamayadi, T ortadi, νT esa o‘zgarmaydi.",
      mat="Yangi javob 0 ikki usulda: U = (5/2)pV dan va νRT ni ikkala temperaturada alohida hisoblab.",
      savol=("Hajmi 50 m³ bo‘lgan xona isitkich bilan 17 °C dan 27 °C gacha isitildi. Xona germetik emas: havo tirqishlar "
             "orqali chiqib turadi va xonadagi bosim doim tashqi bosimga — 10⁵ Pa ga teng. Havoni ikki atomli ideal gaz deb, "
             "xonadagi havo ichki energiyasining o‘zgarishini toping."),
      var={"A": "0", "B": "259 kJ", "C": "431 kJ", "D": "603 kJ"}, kalit="A",
      tekshiruv="2.5*1e5*50-2.5*1e5*50",
      t2="round(2.5*(1e5*50/(8.31*300))*8.31*300-2.5*(1e5*50/(8.31*290))*8.31*290,6)",
      y=Y("V = 50 m³, p = 10⁵ Pa (o‘zgarmas), T₁ = 290 K, T₂ = 300 K, havo ikki atomli (i = 5).",
          "Xonadagi havo ichki energiyasining o‘zgarishi ΔU.",
          "Xonadagi havo miqdori o‘zgaradi: isitishda havoning bir qismi chiqib ketadi. Ichki energiya — xonada qolgan havo molekulalari energiyalarining yig‘indisi.",
          "U = (i/2)νRT; pV = νRT ⇒ U = (i/2)pV.",
          "p va V o‘zgarmas ⇒ U = 2,5·10⁵·50 = 12,5 MJ ikkala holatda ham. ΔU = 0. Tekshirish: ν₁ = pV/(RT₁) ≈ 2 075 mol, ν₂ ≈ 2 005 mol; ν₁T₁ = ν₂T₂ — ichki energiya bir xil.",
          "Isitkich energiyasi xonadagi havoning ichki energiyasini oshirmaydi: u chiqib ketgan havo bilan tashqariga ketadi. Biz his qiladigan «iliqlik» — molekulalarning o‘rtacha kinetik energiyasi (T) ortgani."),
      xato={"B": "havoni bir atomli gaz deb va massasini o‘zgarmas deb olish: (3/2)(pV/T)ΔT",
            "C": "havo massasini o‘zgarmas deb olish: (5/2)(pV/T)ΔT",
            "D": "izobarik qizdirish issiqligi (7/2)(pV/T)ΔT ni ichki energiya o‘zgarishi deb olish"},
      rasm=ch(svg(460, 250,
                  zamin(20, 440, 220), R(60, 50, 320, 170, fill=GAZ, sw=2.5), P("M50 50 L220 10 L390 50", w=2.5),
                  *[L(90 + 8 * i, 150, 90 + 8 * i, 210, w=2) for i in range(7)], L(86, 150, 142, 150, w=2), L(86, 210, 142, 210, w=2),
                  T(115, 140, "isitkich", fs=13), ok(380, 90, 430, 90, rang=KOK, matn="havo", dx=-20, dy=-10),
                  L(375, 80, 385, 80, rang=KUL), L(375, 100, 385, 100, rang=KUL),
                  T(250, 105, "V = 50 m³", fs=14), T(250, 130, "p = 10⁵ Pa", fs=14), T(250, 160, "17 °C → 27 °C", fs=14))))

# ------------------------------------------------------------------ 12
B.asl(12, "saqlandi", 4, "fzi_071", ["K1", "K3", "K6"], asl_daraja=4, t2="(1.5*1e5*2e-3+1.5*3e5*1e-3)/(1.5*3e-3)/1e5",
      integ="Ichki energiyaning saqlanishi + ideal gaz holat tenglamasi (fzi_061)",
      fizik="Model to‘g‘ri: issiqlik almashinuvi va ish yo‘q — ichki energiya saqlanadi; U = (3/2)pV.",
      mat=f"{TO}: 1,67·10⁵ Pa; ikkinchi usul — ichki energiyalar yig‘indisini (3/2)V_um ga bo‘lish.",
      y=Y("V₁ = 2 l, p₁ = 10⁵ Pa; V₂ = 1 l, p₂ = 3·10⁵ Pa; gaz bir atomli, idishlar issiqlik o‘tkazmaydi.",
          "Qaror topgan bosim p.",
          "Gaz aralashadi, issiqlik almashinuvi yo‘q, hajm o‘zgarmas — ish bajarilmaydi. Demak umumiy ichki energiya saqlanadi.",
          "U = (3/2)pV; (3/2)(p₁V₁ + p₂V₂) = (3/2)p(V₁ + V₂).",
          "p = (10⁵·2 + 3·10⁵·1)/3 = 5·10⁵/3 ≈ 1,67·10⁵ Pa.",
          "Natija gazlarning temperaturasiga ham, modda miqdoriga ham bog‘liq emas — ichki energiyani pV orqali yozish masalani bir qatorga keltiradi."),
      xato={"A": "p₁V₁ + p₂V₂ ni umumiy hajmga emas, bitta idish hajmiga (1 l) bo‘lish",
            "B": "hajmlarni almashtirib yuborish: (10⁵·1 + 3·10⁵·2)/3",
            "C": "bosimlarning oddiy o‘rtachasi — hajmlar har xilligini hisobga olmaslik"},
      rasm=ch(svg(460, 220,
                  R(40, 60, 160, 120, fill=GAZ, sw=2.5), R(300, 85, 110, 80, fill=GAZ, sw=2.5),
                  L(200, 120, 300, 120, w=8), L(200, 120, 300, 120, w=4, rang="#fff"),
                  C(250, 120, 10, fill="#fff"), L(250, 108, 250, 132, w=2.5), T(250, 98, "jo‘mrak", fs=13),
                  yt(120, 115, "2 l"), yt(120, 140, "10⁵ Pa"), yt(355, 118, "1 l"), yt(355, 143, "3·10⁵ Pa"),
                  T(230, 205, "idishlar issiqlik o‘tkazmaydi", fs=13, rang=KUL))))

# ------------------------------------------------------------------ 13 — murakkablashtirildi
B.asl(13, "murakkablashtirildi", 4, "fzi_072", ["K1", "K6", "K7"], asl_daraja=1,
      integ="Izobarik jarayon ishi + birinchi qonun (fzi_074) + molyar issiqlik sig‘imlari (Mayer munosabati)",
      sabab="Asl savol A = νRΔT ga son qo‘yishdan iborat (1-daraja). Teskari masala: ishdan modda miqdori, issiqlik va ishdan esa gaz turini belgilovchi C_V topiladi.",
      fizik="Asl javob (1 660 J) to‘g‘ri edi. Yangi model: izobarik jarayonda A = νRΔT ⇒ ν = 2 mol; ΔU = Q − A = νC_VΔT.",
      mat="Yangi javob 20,8 J/(mol·K) ikki usulda: (Q − A)/(νΔT) va C_p − R (Mayer munosabati).",
      savol=("Porshenli silindrdagi ideal gaz o‘zgarmas bosimda 100 K ga qizdirildi: gazga 5,82 kJ issiqlik berildi, "
             "gaz esa 1,662 kJ ish bajardi. Gazning o‘zgarmas hajmdagi molyar issiqlik sig‘imini toping. "
             "R = 8,31 J/(mol·K)."),
      ifoda="(5820-1662)/(1662/(8.31*100)*100)", birlik="J/(mol·K)",
      xatolar=[("5820/(1662/(8.31*100)*100)", "Q/(νΔT) — bu o‘zgarmas bosimdagi C_p"),
               ("(5820-1662)/100", "modda miqdorini hisobga olmay, ΔU ni faqat ΔT ga bo‘lish"),
               ("1.5*8.31", "gazni oldindan bir atomli deb, C_V = 1,5R olish")],
      t2="5820/(1662/831)/100-8.31",
      y=Y("p = const, ΔT = 100 K, Q = 5,82 kJ, A = 1,662 kJ, R = 8,31 J/(mol·K).",
          "O‘zgarmas hajmdagi molyar issiqlik sig‘imi C_V.",
          "Izobarik jarayon: gaz ishi faqat modda miqdori va temperatura o‘zgarishiga bog‘liq. Ichki energiya o‘zgarishi — birinchi qonundan; ΔU = νC_VΔT har qanday jarayonda o‘rinli.",
          "A = νRΔT; ΔU = Q − A; C_V = ΔU/(νΔT); tekshirish: C_p = C_V + R.",
          "ν = 1 662/(8,31·100) = 2 mol. ΔU = 5 820 − 1 662 = 4 158 J. C_V = 4 158/(2·100) ≈ 20,8 J/(mol·K) = 2,5R — gaz ikki atomli. Tekshirish: C_p = 5 820/200 = 29,1 J/(mol·K), C_p − R = 20,8 J/(mol·K).",
          "Izobarik jarayonda gaz ishi va issiqlik nisbati gaz turini ochib beradi: A/Q = R/C_p = 2/7 — ikki atomli gaz."),
      rasm=ch(svg(440, 250,
                  silindr_tik(140, 30, 130, 180), gaz(142, 100, 126, 108), porshen(142, 86, 126, 14),
                  yt(205, 160, "ideal gaz"), T(300, 70, "p = const", anc="start", fs=14), T(300, 100, "ΔT = 100 K", anc="start", fs=14),
                  ok(205, 80, 205, 40, rang=KOK, w=2, matn="A = 1,662 kJ", dx=72, dy=10, anc="start"),
                  alanga(205, 245), ok(160, 240, 160, 216, rang=ISS, matn="Q = 5,82 kJ", dx=-12, dy=8, anc="end"))))

# ------------------------------------------------------------------ 14 — murakkablashtirildi
B.asl(14, "murakkablashtirildi", 4, "fzi_074", ["K4", "K6", "K8"], asl_daraja=3,
      integ="p–V grafigi (fzi_065) + ish (fzi_072) + ichki energiya (fzi_071)",
      sabab="Asl savol trapetsiya yuzasini topishdan iborat (3-daraja); 1 200 J varianti esa ΔpΔV xatosi edi. Grafik saqlanib, bir atomli gazga berilgan issiqlik so‘raldi: ish va ichki energiya o‘zgarishini birlashtirish kerak.",
      fizik="Asl javob (1 000 J) to‘g‘ri edi. Yangi model: p₁V₁ = 400 J, p₂V₂ = 500 J — jarayon izotermik emas, ΔU = 150 J.",
      mat="Yangi javob 1 150 J ikki usulda: Q = ΔU + A va Q = (5/2)Δ(pV) + yuzalar farqi orqali qayta hisoblandi.",
      savol=("Bir atomli ideal gaz grafikda ko‘rsatilgan to‘g‘ri chiziqli jarayonda 1-holatdan (1 l; 4·10⁵ Pa) "
             "2-holatga (5 l; 10⁵ Pa) o‘tdi. Shu jarayonda gazga berilgan issiqlik miqdorini toping."),
      ifoda="(4e5+1e5)/2*4e-3+1.5*(1e5*5e-3-4e5*1e-3)", birlik="J",
      xatolar=[("(4e5+1e5)/2*4e-3", "uchlarida temperatura teng deb (izotermik), ΔU = 0 olish"),
               ("1.5*(1e5*5e-3-4e5*1e-3)", "faqat ichki energiya o‘zgarishi — gaz ishi unutilgan"),
               ("(4e5+1e5)/2*4e-3-1.5*(1e5*5e-3-4e5*1e-3)", "birinchi qonunda ishorani adashtirish: Q = A − ΔU")],
      t2="1000+1.5*(500-400)",
      y=Y("Grafikdan: 1 (1 l; 4·10⁵ Pa), 2 (5 l; 1·10⁵ Pa); jarayon — to‘g‘ri chiziq; gaz bir atomli.",
          "Gazga berilgan issiqlik Q.",
          "Ish — grafik ostidagi yuza (trapetsiya); ichki energiya faqat boshlang‘ich va oxirgi holatga bog‘liq: U = (3/2)pV.",
          "A = (p₁ + p₂)(V₂ − V₁)/2; ΔU = (3/2)(p₂V₂ − p₁V₁); Q = ΔU + A.",
          "A = 2,5·10⁵·4·10⁻³ = 1 000 J. p₁V₁ = 400 J, p₂V₂ = 500 J, ΔU = 1,5·100 = 150 J. Q = 1 150 J.",
          "Uchlarida pV qiymatlarini darhol solishtiring: teng bo‘lmasa, jarayon izotermik emas va ΔU ≠ 0. Bunday chiziqli jarayonda gaz avval issiqlik olib, keyin berishi mumkin — Q bu yerda algebraik yig‘indi."))

# ------------------------------------------------------------------ 15 — tahrirlandi
B.asl(15, "tahrirlandi", 4, "fzi_072", ["K3", "K7", "K8"], asl_daraja=4, t2="320*(2.5*2.5)/(1*4)",
      integ="Grafikli masala (fzi_065) + Klapeyron tenglamasi (fzi_062)",
      sabab="Asl C variant (640 K) hech qanday tipik xatodan kelib chiqmaydi — o‘rniga bosimni o‘zgarmas deb olish xatosi (800 K) qo‘yildi.",
      fizik="Model to‘g‘ri: p = 5 − V (10⁵ Pa, l), T ∝ pV; maksimum V = 2,5 l da, kesma ichida.",
      mat=f"{TO}: 500 K; ikkinchi usul — parabola uchi V = 5/2, pV = 6,25.",
      var={"C": "800 K"},
      y=Y("1 (1 l; 4·10⁵ Pa), 2 (4 l; 10⁵ Pa), jarayon — to‘g‘ri chiziq, T₁ = 320 K.",
          "Jarayondagi eng katta temperatura.",
          "Klapeyron tenglamasiga ko‘ra T ∝ pV. Chiziq bo‘ylab pV — parabola; uning eng katta qiymati kesma ichida bo‘lishi mumkin.",
          "p = 5 − V; pV = 5V − V²; T = T₁·(pV)/(p₁V₁).",
          "pV eng katta qiymatga V = 2,5 l da erishadi: 2,5·2,5 = 6,25. p₁V₁ = 4. T_max = 320·6,25/4 = 500 K.",
          "Uchlarida temperatura teng bo‘lsa ham, oraliqda u ortib, keyin kamayadi — bu jarayon izotermik emas."),
      xato={"A": "uchlaridagi temperaturalar teng bo‘lgani uchun jarayonni izotermik deb olish",
            "C": "bosimni boshlang‘ich qiymatda o‘zgarmas deb, pV = 4·2,5 olish",
            "D": "eng katta bosim va eng katta hajmni ko‘paytirish: 4·4"})

# ------------------------------------------------------------------ 16 — tahrirlandi
B.asl(16, "tahrirlandi", 4, "fzi_076", ["K3", "K6", "K2"], asl_daraja=4, kalit="C",
      t2="15000*(1e5/20)/(6e-3*700*4.6e7)*100",
      integ="Issiqlik dvigateli FIK i + yonish issiqligi (fzi_073) + tekis harakat",
      sabab="Asl B variant (28 %) hech qanday tipik xatodan kelib chiqmaydi — o‘rniga tezlikni m/s ga o‘tkazmaslik xatosi (10,8 %) qo‘yildi; variantlar o‘sish tartibida.",
      fizik="Model to‘g‘ri: foydali ish = Pt, sarflangan energiya = qρV.",
      mat=f"{TO}: 38,8 %; ikkinchi usul — t = s/v = 10⁵/20 = 5 000 s.",
      var={"A": "10,8 %", "B": "27,2 %", "C": "38,8 %", "D": "61,2 %"},
      y=Y("v = 72 km/soat = 20 m/s, s = 100 km, V = 6 l, P = 15 kW, ρ = 700 kg/m³, q = 46 MJ/kg.",
          "Dvigatel FIK i η.",
          "Issiqlik dvigateli: yoqilg‘i yonishida ajralgan energiyaning bir qismi foydali ishga aylanadi.",
          "t = s/v; A_f = Pt; Q = qρV; η = A_f/Q.",
          "t = 10⁵/20 = 5 000 s; A_f = 15 000·5 000 = 7,5·10⁷ J. m = 700·6·10⁻³ = 4,2 kg; Q = 4,2·4,6·10⁷ ≈ 1,93·10⁸ J. η ≈ 38,8 %.",
          "Birliklar zanjirini nazorat qiling: litr → m³, km/soat → m/s, MJ → J. Bitta o‘tkazish xatosi javobni bir necha marta o‘zgartiradi."),
      xato={"A": "tezlikni m/s ga o‘tkazmay, vaqtni 100 000/72 s deb olish",
            "B": "benzin zichligini suvniki (1000 kg/m³) deb olish",
            "D": "yo‘qotilgan energiya ulushi (100 % − 38,8 %), FIK emas"},
      rasm=ch(svg(460, 180,
                  zamin(20, 440, 140), P("M60 132 L60 100 L110 100 L140 72 L230 72 L260 100 L300 100 L300 132 Z", fill=JISM),
                  C(100, 134, 15, fill="#fff"), C(255, 134, 15, fill="#fff"),
                  ok(310, 95, 380, 95, rang=KOK, matn="v = 72 km/soat", dx=-30, dy=-12),
                  T(30, 30, "100 km da 6 l benzin", anc="start", fs=14), T(30, 52, "P = 15 kW", anc="start", fs=14))))

# ------------------------------------------------------------------ 17 — murakkablashtirildi
B.asl(17, "murakkablashtirildi", 5, "fzi_073", ["K5", "K3", "K6", "K8"], asl_daraja=3,
      integ="Issiqlik miqdori + fazaviy o‘tish + elektr quvvati (FIK) — tajriba ma’lumotlarini izohlash",
      sabab="Asl savol uch qadamli to‘g‘ridan to‘g‘ri hisob (3-daraja). Teskari, eksperimental masala: termometr ko‘rsatishlari vaqtidan aralashma tarkibi tiklanadi; FIK qisqarib ketishini sezish kerak.",
      fizik="Asl javob (7,81 min) to‘g‘ri edi. Yangi model: 0 °C dagi bosqichda faqat muz eriydi, keyingi bosqichda butun suv 0 dan 100 °C gacha isiydi; quvvat va FIK o‘zgarmas.",
      mat="Yangi javob 38,2 % ikki usulda: massalarni alohida topib va m/M = (τ₁/τ₂)·c·100/λ formulasi bilan.",
      savol=("Quvvati 2 kW, FIK i 80 % bo‘lgan elektr choynakda 0 °C li suv va muz aralashmasi bor. Choynak yoqilgach, "
             "termometr 1,5 min davomida 0 °C ni ko‘rsatib turdi, so‘ng temperatura ko‘tarila boshladi va yana 5 min dan "
             "keyin suv qaynadi (100 °C). Aralashmadagi muzning massa ulushini toping. λ = 330 kJ/kg, c = 4200 J/(kg·K)."),
      ifoda="(1600*90/330000)/(1600*300/(4200*100))*100", birlik="%",
      xatolar=[("1.5/6.5*100", "muz ulushini umumiy vaqtga nisbatan erish vaqti ulushi deb olish"),
               ("1.5/5*100", "massalar nisbatini vaqtlar nisbatiga teng deb olish (λ va c·Δt farqini unutish)"),
               ("(1600*90/330000)/(1600*300/(4200*100)-1600*90/330000)*100", "muz massasini aralashma massasiga emas, suv massasiga nisbatini olish")],
      t2="1.5/5*4200*100/330000*100",
      y=Y("P = 2 kW, η = 80 %, τ₁ = 1,5 min = 90 s (0 °C da), τ₂ = 5 min = 300 s (0 → 100 °C), λ = 330 kJ/kg, c = 4200 J/(kg·K).",
          "Muzning massa ulushi m/M.",
          "Temperatura 0 °C da turgan vaqtda olingan issiqlik faqat muzni eritadi. Muz to‘liq erigach, butun suv (M) 0 dan 100 °C gacha isiydi. Foydali quvvat ηP ikkala bosqichda bir xil.",
          "ηPτ₁ = λm; ηPτ₂ = cM·100 K ⇒ m/M = (τ₁/τ₂)·(c·100 K/λ).",
          "ηP = 1 600 W. m = 1 600·90/330 000 ≈ 0,436 kg; M = 1 600·300/(4200·100) ≈ 1,143 kg. m/M ≈ 0,382 = 38,2 %.",
          "FIK va quvvat nisbatda qisqarib ketadi — tajribada ular noma’lum bo‘lsa ham, vaqtlarni o‘lchab, aralashma tarkibini aniqlash mumkin. Bu — kalorimetriyaning «vaqt bo‘yicha» usuli."),
      rasm=ch(svg(480, 250,
                  P("M110 70 L100 215 L260 215 L250 70 Z", fill="#fff", w=2.5), P("M250 95 Q300 100 290 170 L250 185", w=3),
                  P("M104 150 L256 150 L260 215 L100 215 Z", fill=SUYUQ, w=0), P("M110 70 L100 215 L260 215 L250 70 Z", w=2.5),
                  L(105, 60, 255, 60, w=4), muz(130, 152), muz(165, 158), muz(200, 153),
                  termometr(228, 40, 135), P("M100 225 L260 225", w=3),
                  T(310, 60, "P = 2 kW", anc="start", fs=14), T(310, 85, "η = 80 %", anc="start", fs=14),
                  T(310, 125, "0 °C: 1,5 min", anc="start", fs=14), T(310, 150, "0 → 100 °C: 5 min", anc="start", fs=14))))

# ------------------------------------------------------------------ 18
B.asl(18, "saqlandi", 4, "fzi_073", ["K3", "K6", "K2"], asl_daraja=4, t2="sqrt(2*(130*(327-27)+25000)/0.8)",
      integ="Kinetik energiya (mexanika) + issiqlik miqdori va erish",
      fizik="Model to‘g‘ri: kinetik energiyaning 80 % i qizdirish va eritishga ketadi; massa qisqaradi.",
      mat=f"{TO}: 400 m/s; ikkinchi usul — 0,8·v²/2 = 64 000 J/kg dan v² = 160 000.",
      y=Y("t₀ = 27 °C, t_e = 327 °C, c = 130 J/(kg·K), λ = 25 kJ/kg, kinetik energiyaning 80 % i o‘qqa.",
          "O‘q to‘liq erishi uchun eng kichik tezlik v.",
          "Urilishda kinetik energiya ichki energiyaga aylanadi; uning 80 % i o‘qni erish temperaturasigacha isitib, eritadi.",
          "0,8·mv²/2 = cm(t_e − t₀) + λm.",
          "130·300 + 25 000 = 64 000 J/kg. v² = 2·64 000/0,8 = 160 000 m²/s², v = 400 m/s.",
          "Massa tenglamaning ikki tomonida qisqaradi — natija o‘q massasiga bog‘liq emas. Bunday «solishtirma» hisob vaqtni tejaydi."),
      xato={"A": "kinetik energiya formulasida ½ ni unutish: v = √(64 000/0,8)",
            "B": "erish issiqligini unutish: v = √(2·39 000/0,8)",
            "C": "80 % ulushni hisobga olmaslik: v = √(2·64 000)"},
      rasm=ch(svg(440, 180,
                  devor(380, 30, 160, chap=False), P("M150 80 L210 80 Q240 80 250 95 Q240 110 210 110 L150 110 Z", fill=JISM),
                  ok(260, 95, 340, 95, rang=KOK, matn="v", dx=10, dy=5, anc="start"),
                  T(195, 140, "qo‘rg‘oshin o‘q, 27 °C", fs=14), T(395, 175, "devor", fs=13, anc="start", rang=KUL))))

# ------------------------------------------------------------------ 19 — murakkablashtirildi
B.asl(19, "murakkablashtirildi", 4, "fzi_075", ["K3", "K1", "K8"], asl_daraja=3,
      integ="Adiabatik jarayon + issiqlik dvigateli (dizel, fzi_076)",
      sabab="Asl savol T₂ = T₁ε^(γ−1) ga son qo‘yishdan iborat (3-daraja). Teskari, amaliy masala: dizel dvigatelida o‘z-o‘zidan alangalanish shartidan siqish darajasi topiladi; gaz — ikki atomli havo.",
      fizik="Asl javob (1 200 K) to‘g‘ri edi. Yangi model: tez siqish — adiabatik, TV^(γ−1) = const, γ = 1,4.",
      mat="Yangi javob ε = 3^2,5 ≈ 15,6 ikki usulda: daraja orqali va logarifm orqali.",
      savol=("Dizel dvigatelida silindrga so‘rilgan 27 °C li havo porshen bilan tez (adiabatik) siqiladi. Purkalgan "
             "yoqilg‘i o‘z-o‘zidan alangalanishi uchun havo temperaturasi kamida 627 °C bo‘lishi kerak. Siqish darajasi "
             "V₁/V₂ eng kamida qancha bo‘lishi kerak? Havo — ikki atomli ideal gaz, γ = 1,4."),
      ifoda="3**(1/0.4)", birlik="",
      xatolar=[("3", "temperaturani hajmga teskari proporsional deb (TV = const) olish"),
               ("3**1.5", "havoni bir atomli gaz (γ = 5/3) deb olish"),
               ("3**(1/1.4)", "adiabata tenglamasida γ − 1 o‘rniga γ ni olish")],
      t2="exp(log(900/300)/0.4)",
      y=Y("T₁ = 300 K, T₂ ≥ 900 K, γ = 1,4.",
          "Eng kichik siqish darajasi ε = V₁/V₂.",
          "Tez siqishda issiqlik almashinuviga vaqt yetmaydi — jarayon adiabatik: tashqi ish to‘liq havoning ichki energiyasiga aylanadi.",
          "T₁V₁^(γ−1) = T₂V₂^(γ−1) ⇒ ε = (T₂/T₁)^(1/(γ−1)).",
          "T₂/T₁ = 900/300 = 3; 1/(γ − 1) = 2,5. ε = 3^2,5 = 9√3 ≈ 15,6.",
          "Real dizel dvigatellarida siqish darajasi 14–22 — natija shu oraliqqa to‘g‘ri keladi. Benzin dvigatelida esa ε ≈ 8–11: yoqilg‘i uchqun bilan yondiriladi."),
      rasm=ch(svg(440, 260,
                  silindr_tik(150, 40, 110, 190), L(150, 40, 190, 40, w=2.5), L(220, 40, 260, 40, w=2.5),
                  PG([(195, 25), (215, 25), (210, 40), (200, 40)], fill=JISM), T(230, 22, "forsunka", anc="start", fs=13),
                  gaz(152, 42, 106, 88), porshen(152, 130, 106, 18), L(205, 148, 205, 225, w=4),
                  ok(120, 210, 120, 150, rang=QIZ, matn="F", dx=-12, dy=10, anc="end"),
                  T(290, 90, "havo: 27 °C", anc="start", fs=14), T(290, 115, "γ = 1,4", anc="start", fs=14),
                  T(290, 160, "alangalanish:", anc="start", fs=14), T(290, 182, "627 °C", anc="start", fs=14))))

# ------------------------------------------------------------------ 20 — murakkablashtirildi
B.asl(20, "murakkablashtirildi", 4, "fzi_073", ["K1", "K7", "K3"], asl_daraja=1,
      integ="Izoxorik jarayonda issiqlik miqdori + ichki energiya (fzi_071) + holat tenglamasi",
      sabab="Asl savol Q = (5/2)νRΔT ga son qo‘yishdan iborat (1-daraja). Endi ν va T berilmagan: issiqlik ballon hajmi va bosim o‘zgarishidan topiladi (Q = (5/2)VΔp).",
      fizik="Asl javob (2 080 J) to‘g‘ri edi. Yangi model: ballon mustahkam — hajm o‘zgarmas, A = 0, Q = ΔU = (5/2)VΔp.",
      mat="Yangi javob 3 750 J ikki usulda: (5/2)VΔp va (5/2)p₁V(p₂/p₁ − 1).",
      savol=("Hajmi 10 l bo‘lgan mustahkam ballonda 10⁵ Pa bosimli ikki atomli ideal gaz bor. Ballondagi saqlovchi klapan "
             "bosim 2,5·10⁵ Pa ga yetganda ochiladi. Klapan ochilguncha gazga qancha issiqlik berish mumkin? Ballonning "
             "kengayishi va issiqlik sig‘imini hisobga olmang."),
      ifoda="2.5*10e-3*(2.5e5-1e5)", birlik="J",
      xatolar=[("1.5*10e-3*1.5e5", "gazni bir atomli deb, Q = (3/2)VΔp olish"),
               ("3.5*10e-3*1.5e5", "izobarik molyar issiqlik sig‘imini (7/2)R qo‘llash"),
               ("2.5*10e-3*2.5e5", "o‘zgarish emas, oxirgi holatdagi ichki energiya U₂ = (5/2)p₂V")],
      t2="(2.5e5/1e5-1)*2.5*1e5*10e-3",
      y=Y("V = 10 l = 10⁻² m³, p₁ = 10⁵ Pa, p₂ = 2,5·10⁵ Pa, gaz ikki atomli (i = 5).",
          "Klapan ochilguncha beriladigan issiqlik Q.",
          "Hajm o‘zgarmas — gaz ish bajarmaydi, berilgan issiqlik to‘liq ichki energiyaga aylanadi. Ichki energiya U = (5/2)νRT = (5/2)pV.",
          "Q = ΔU = (5/2)V(p₂ − p₁).",
          "Q = 2,5·10⁻²·1,5·10⁵ = 3 750 J.",
          "Modda miqdori va temperatura berilmagan bo‘lsa, ichki energiyani pV orqali yozing — izoxorik jarayonda Q = (i/2)VΔp."),
      rasm=ch(svg(440, 260,
                  R(150, 60, 120, 160, rx=30, fill=GAZ, sw=2.5), R(195, 40, 30, 20, fill=JISM), L(210, 40, 210, 22, w=2),
                  prujina(210, 22, 210, 2, n=4, a=5), T(240, 30, "klapan: 2,5·10⁵ Pa", anc="start", fs=14),
                  L(270, 100, 300, 100, w=2), C(318, 100, 18, fill="#fff"), L(318, 100, 326, 88, w=2), T(345, 105, "p", anc="start", it=True),
                  yt(210, 130, "V = 10 l"), yt(210, 155, "10⁵ Pa"), yt(210, 178, "ikki atomli", fs=13),
                  alanga(210, 252), ok(170, 250, 170, 226, rang=ISS, matn="Q", dx=-10, dy=6, anc="end"))))

# ------------------------------------------------------------------ 21 — murakkablashtirildi
B.asl(21, "murakkablashtirildi", 5, "fzi_076", ["K4", "K6", "K7", "K8"], asl_daraja=2,
      integ="p–V grafigi (fzi_065) + birinchi qonun (fzi_074) + issiqlik dvigateli FIK i",
      sabab="Asl savol uchburchak yuzasini topishdan iborat (2-daraja); grafik nuqtalari tartibi siklni soat miliga teskari (ya’ni manfiy ish bilan) ko‘rsatar, yo‘nalish esa matnda aytilmagan edi. Yo‘nalish aniq berildi va FIK so‘raldi: qiya bosqichda issiqlik olish to‘xtaydigan nuqtani topish kerak.",
      fizik="Asl savolda sikl yo‘nalishi ko‘rsatilmagan (bir ma’nolilik buzilgan); 100 J va 600 J variantlari asoslanmagan edi. Yangi model: 2→3 kesmada p = 4 − V; dQ = (5/2)p dV + (3/2)V dp = 0 nuqta V = 2,5 l.",
      mat="Yangi javob 26,7 % ikki usulda: Q₁ = Q₁₂ + Q(2→V*) va ΔU + A orqali qayta hisoblandi.",
      savol=("Bir atomli ideal gaz grafikda ko‘rsatilgan uchburchak sikl bo‘yicha 1 (1 l; 10⁵ Pa) → 2 (1 l; 3·10⁵ Pa) → "
             "3 (3 l; 10⁵ Pa) → 1 yo‘nalishda ishlaydi. Siklning FIK ini toping."),
      ifoda="200/(300+450)*100", birlik="%",
      xatolar=[("200/(300+400)*100", "2→3 qiya bosqichning hammasida gaz issiqlik oladi deb olish"),
               ("200/300*100", "issiqlikni faqat 1→2 izoxorik bosqichda olinadi deb hisoblash"),
               ("(1-1/4)*100", "siklning eng yuqori va eng past temperaturalari uchun Karno FIK i")],
      t2="200/(1.5*1e-3*2e5+(1.5*(1.5e5*2.5e-3-3e5*1e-3)+(3e5+1.5e5)/2*1.5e-3))*100",
      y=Y("Sikl 1 (1 l; 10⁵ Pa) → 2 (1 l; 3·10⁵ Pa) → 3 (3 l; 10⁵ Pa) → 1; gaz bir atomli.",
          "Siklning FIK i η = A/Q₁.",
          "Sikl soat mili bo‘yicha — gaz musbat ish bajaradi. 1→2: izoxorik qizish (issiqlik oladi); 3→1: izobarik siqilish (issiqlik beradi); 2→3 qiya kesmada avval issiqlik oladi, keyin beradi — chegaraviy nuqtani topish kerak.",
          "A = ½ΔVΔp; 2→3 da p = 4 − V (10⁵ Pa va l da); kichik bosqichda dQ = (5/2)p dV + (3/2)V dp = (10 − 4V) dV (100 J birlikda) ⇒ V* = 2,5 l.",
          "A = ½·2·10⁻³·2·10⁵ = 200 J. Q₁₂ = 1,5·10⁻³·2·10⁵ = 300 J. 2 → V* (2,5 l; 1,5·10⁵ Pa): ΔU = 1,5(375 − 300) = 112,5 J, A = (3 + 1,5)/2·10⁵·1,5·10⁻³ = 337,5 J, Q = 450 J. Q₁ = 750 J, η = 200/750 ≈ 26,7 %.",
          "Qiya bosqichli sikllarda «issiqlik olish — berish» chegarasi temperatura maksimumi bilan mos kelmaydi (bu yerda T_max V = 2 l da, chegara esa V = 2,5 l da). Butun kesmani «issiqlik oladi» deb olish FIK ni oshirib yuboradi."))

# ------------------------------------------------------------------ 22 — murakkablashtirildi
B.asl(22, "murakkablashtirildi", 4, "fzi_075", ["K1", "K3", "K8"], asl_daraja=3,
      integ="Termodinamikaning II qonuni + teskari sikl (sovitkich mashinasi) + quvvat",
      sabab="Asl savol Q₂/Q₁ ≥ T₂/T₁ tengsizligini bir marta qo‘llashdan iborat (3-daraja); 525 K varianti asoslanmagan edi. Ikkinchi qonun teskari siklga — muzlatkichga qo‘llandi: ideal sovitish koeffitsiyenti va eng kam quvvat.",
      fizik="Asl javob (429 K) to‘g‘ri edi. Yangi model: ideal (Karno) sovitkich mashinasi, ε = T₂/(T₁ − T₂).",
      mat="Yangi javob 111 W ikki usulda: P = (Q₂/t)/ε va P = (Q₂/t)(T₁/T₂ − 1).",
      savol=("Ideal sovitkich mashinasi (muzlatkich) −13 °C li kameradan issiqlik olib, 27 °C li xona havosiga beradi. "
             "Devorlar orqali kameraga 1 soatda 2,6 MJ issiqlik kiradi. Kamera temperaturasi o‘zgarmay turishi uchun "
             "kompressorning quvvati eng kamida qancha bo‘lishi kerak?"),
      ifoda="2.6e6/3600*(300-260)/260", birlik="W",
      xatolar=[("2.6e6/3600*(300-260)/300", "issiqlik nasosi koeffitsiyenti T₁/(T₁ − T₂) ni qo‘llash"),
               ("2.6e6/3600", "kameradan olinadigan issiqlik quvvatini kompressor quvvatiga teng deb olish"),
               ("2.6e6/3600*260/40", "sovitish koeffitsiyentini teskari olish: P = (Q₂/t)·T₂/(T₁ − T₂)")],
      t2="2.6e6/3600*(300/260-1)",
      y=Y("T₂ = 260 K (kamera), T₁ = 300 K (xona), Q₂ = 2,6 MJ, t = 3 600 s.",
          "Kompressorning eng kichik quvvati P.",
          "Kamera temperaturasi o‘zgarmasligi uchun mashina kiradigan issiqlikni tashqariga chiqarishi kerak. Issiqlik o‘z-o‘zidan sovuqdan issiqqa o‘tmaydi (II qonun) — buning uchun ish sarflanadi. Ideal (Karno) mashinada sarf eng kam.",
          "Q₁/T₁ = Q₂/T₂ (ideal); A = Q₁ − Q₂ = Q₂(T₁ − T₂)/T₂; P = A/t.",
          "Q₂/t = 2,6·10⁶/3 600 ≈ 722 W. ε = 260/40 = 6,5. P = 722/6,5 ≈ 111 W.",
          "Ideal sovitish koeffitsiyenti 1 dan katta bo‘lishi mumkin — bu energiyaning saqlanishiga zid emas: mashina issiqlikni «yaratmaydi», balki ko‘chiradi. Real muzlatkichda ε 2–3 marta kichik."),
      rasm=ch(svg(460, 290,
                  dvig_blok(120, 20, 180, 48, "Xona havosi", "27 °C"), ishchi(210, 140, nom="sovitkich mashina"),
                  dvig_blok(120, 215, 180, 48, "Kamera", "−13 °C", fill=SUYUQ),
                  ok(210, 108, 210, 72, rang=ISS, matn="Q₁", dx=12, dy=22, anc="start"),
                  ok(210, 212, 210, 172, rang=ISS, matn="Q₂", dx=12, dy=22, anc="start"),
                  ok(110, 140, 178, 140, rang=S, matn="A (kompressor)", dx=-70, dy=-12),
                  T(325, 245, "2,6 MJ / 1 soat", anc="start", fs=14), ok(400, 225, 330, 225, rang=ISS, w=2))))

# ------------------------------------------------------------------ 23 — tahrirlandi
B.asl(23, "tahrirlandi", 4, "fzi_073", ["K5", "K3", "K2"], asl_daraja=4, t2="(0.1*4200*(80-38)-0.2*4200*(38-20))/(38-20)",
      kalit="C",
      sabab="Asl B (0 J/K) va D (280 J/K) variantlari tipik xatodan kelib chiqmaydi — o‘rniga kalorimetr temperatura o‘zgarishini 38 K deb olish (66,3 J/K) va issiqliklarni ayirish o‘rniga qo‘shish (1 820 J/K) xatolari qo‘yildi; variantlar o‘sish tartibida.",
      fizik="Model to‘g‘ri: kalorimetr sovuq suv bilan birga 20 °C dan 38 °C gacha isiydi.",
      mat=f"{TO}: 140 J/K; ikkinchi usul — kalorimetrsiz kutilgan 40 °C bilan solishtirish: (0,1 + 0,2)·4200·2/18 = 140 J/K.",
      var={"A": "60 J/K", "B": "66,3 J/K", "C": "140 J/K", "D": "1 820 J/K"},
      y=Y("Kalorimetrda m₁ = 200 g suv, 20 °C; quyilgan m₂ = 100 g suv, 80 °C; qaror temperatura 38 °C; c = 4200 J/(kg·K).",
          "Kalorimetrning issiqlik sig‘imi C.",
          "Issiqlik balansi: issiq suv bergan issiqlik sovuq suv va kalorimetrni 20 °C dan 38 °C gacha isitadi.",
          "cm₂(80 − 38) = (cm₁ + C)(38 − 20).",
          "Issiq suv 0,1·4200·42 = 17 640 J beradi; sovuq suv 0,2·4200·18 = 15 120 J oladi; kalorimetrga 2 520 J. C = 2 520/18 = 140 J/K.",
          "Kalorimetr boshida ichidagi suv bilan bir xil temperaturada — uning temperatura o‘zgarishi ham sovuq suvnikidek. Tajribada kalorimetr hisobga olinmasa, aralashma temperaturasi 40 °C bo‘lardi."),
      xato={"A": "kalorimetr temperaturasini issiq suv kabi 42 K ga o‘zgaradi deb olish: 2 520/42",
            "B": "kalorimetr temperatura o‘zgarishini 0 °C dan hisoblab, 38 K olish: 2 520/38",
            "D": "issiq va sovuq suv issiqliklarini ayirish o‘rniga qo‘shish: (17 640 + 15 120)/18"},
      rasm=ch(svg(460, 240,
                  R(80, 90, 170, 130, fill="#fff", sw=2.5), PL([(95, 98), (95, 208), (235, 208), (235, 98)], w=2), suv(97, 150, 136, 56, SUYUQ),
                  termometr(215, 60, 120), P("M300 40 L370 40 L362 120 L308 120 Z", fill="#fff"), suv(306, 70, 60, 48, "#F5C6B0"),
                  P("M300 40 Q270 45 255 95", w=2), L(258, 92, 250, 145, rang="#F5A07A", w=4),
                  T(140, 130, "200 g, 20 °C", fs=14), T(335, 145, "100 g, 80 °C", fs=14), T(165, 235, "kalorimetr", fs=13, rang=KUL))))

# ------------------------------------------------------------------ 24 — murakkablashtirildi
B.asl(24, "murakkablashtirildi", 4, "fzi_073", ["K5", "K3", "K2"], asl_daraja=3,
      integ="Issiqlik miqdori + bug‘lanish — tajriba ma’lumotlaridan solishtirma bug‘lanish issiqligini aniqlash",
      sabab="Asl savol bitta proporsiya (t ∝ Q), 3-daraja; 10 min varianti asoslanmagan edi. Teskari, eksperimental masala: o‘zgarmas quvvatli plita «soat» vazifasini bajaradi va r tajribadan topiladi.",
      fizik="Asl javob (68,5 min) to‘g‘ri edi. Yangi model: quvvat o‘zgarmas, yo‘qotish yo‘q — teng vaqtlarda teng issiqlik; 10 min ichida cm·80 K = r·0,146m.",
      mat="Yangi javob 2,30 MJ/kg ikki usulda hisoblandi (to‘g‘ridan to‘g‘ri va quvvat orqali).",
      savol=("Plitadagi idishda 20 °C li suv 10 min da qaynay boshladi. Shundan keyin yana 10 min qaynatilganda suv "
             "massasining 14,6 % i bug‘lanib ketdi. Plita quvvati o‘zgarmas; issiqlik yo‘qotilishi va idish issiqlik "
             "sig‘imini hisobga olmay, shu tajriba natijasidan suvning solishtirma bug‘lanish issiqligini toping. "
             "c = 4200 J/(kg·K)."),
      ifoda="4200*(100-20)/0.146/1e6", birlik="MJ/kg",
      xatolar=[("4200*100/0.146/1e6", "isish oralig‘ini 100 K deb olish (boshlang‘ich 20 °C ni unutish)"),
               ("4200*80/1e6", "bug‘langan ulushni hisobga olmay, r = cΔT deb olish"),
               ("4200*80*0.146/1e6", "bug‘langan ulushga bo‘lish o‘rniga ko‘paytirish")],
      t2="(1*4200*80/600)*600/(0.146*1)/1e6",
      y=Y("t₀ = 20 °C, τ₁ = 10 min (isish), τ₂ = 10 min (qaynash), bug‘langan ulush 14,6 %, c = 4200 J/(kg·K).",
          "Solishtirma bug‘lanish issiqligi r.",
          "Plita quvvati o‘zgarmas va yo‘qotish yo‘q — teng vaqtlarda suvga teng issiqlik beriladi. Birinchi 10 min da suv 80 K ga isiydi, keyingi 10 min da issiqlik faqat bug‘lanishga ketadi (temperatura 100 °C da turadi).",
          "Pτ₁ = cm(100 − 20); Pτ₂ = r·0,146m; τ₁ = τ₂ ⇒ r = c·80 K/0,146.",
          "r = 4200·80/0,146 = 336 000/0,146 ≈ 2,30·10⁶ J/kg = 2,30 MJ/kg.",
          "Massa ham, quvvat ham noma’lum — ular nisbatda qisqaradi. Haqiqiy tajribada yo‘qotishlar natijani biroz oshiradi, chunki qaynash paytida yo‘qotish isitishdagidan ko‘p."),
      rasm=ch(svg(460, 230,
                  R(100, 185, 180, 20, fill=JISM), L(110, 205, 110, 222, w=3), L(270, 205, 270, 222, w=3),
                  R(120, 105, 140, 80, fill="#fff", sw=2.5), suv(122, 130, 136, 53, SUYUQ), L(110, 105, 270, 105, w=3),
                  *[P(f"M{x} 95 Q{x - 10} 80 {x} 65 Q{x + 10} 50 {x} 35", rang=KUL, w=1.6) for x in (160, 190, 220)],
                  T(300, 120, "20 °C → 100 °C:", anc="start", fs=14), T(300, 142, "10 min", anc="start", fs=14),
                  T(300, 175, "keyingi 10 min:", anc="start", fs=14), T(300, 197, "14,6 % bug‘lanadi", anc="start", fs=14))))

# ------------------------------------------------------------------ 25 — murakkablashtirildi
B.asl(25, "murakkablashtirildi", 4, "fzi_074", ["K1", "K6", "K8"], asl_daraja=2,
      integ="Birinchi qonun + izojarayonlar (fzi_064) + ichki energiya holat funksiyasi ekanligi",
      sabab="Asl savol Q = (5/2)pΔV ga son qo‘yishdan iborat (2-daraja). Ikkinchi, izoxorik bosqich qo‘shildi: umumiy issiqlik ΔU = 0 dan foydalanib topiladi.",
      fizik="Asl javob (1 000 J) to‘g‘ri edi. Yangi model: 1-bosqich izobarik (Q = 1 000 J), 2-bosqich izoxorik sovish boshlang‘ich temperaturagacha (Q = −600 J); umumiy ΔU = 0, Q = A.",
      mat="Yangi javob 400 J ikki usulda: Q₁ + Q₂ va Q = A_um (ΔU = 0).",
      savol=("Porshenli silindrdagi bir atomli ideal gaz 2·10⁵ Pa o‘zgarmas bosimda 3 l dan 5 l gacha kengaydi. So‘ng "
             "porshen tirgak bilan mahkamlanib, gaz o‘zgarmas hajmda boshlang‘ich temperaturasigacha sovitildi. Ikkala "
             "jarayonda gazning olgan issiqligi (ishorasi bilan) jami qancha?"),
      ifoda="2e5*2e-3", birlik="J",
      xatolar=[("2.5*2e5*2e-3", "faqat izobarik bosqichni hisoblab, sovitishni unutish"),
               ("2.5*2e5*2e-3+1.5*2e5*2e-3", "ikki bosqich issiqliklarining modullarini qo‘shish"),
               ("0", "temperatura qaytgani uchun umumiy issiqlik ham nolga teng deb olish")],
      t2="2.5*2e5*2e-3-1.5*2e5*2e-3",
      y=Y("p = 2·10⁵ Pa, V₁ = 3 l, V₂ = 5 l; keyin V = 5 l da T boshlang‘ich qiymatga qaytadi; gaz bir atomli.",
          "Ikki jarayonda olingan umumiy issiqlik Q.",
          "Ichki energiya faqat temperaturaga bog‘liq — oxirgi temperatura boshlang‘ichiga teng, demak umumiy ΔU = 0. Ish faqat izobarik bosqichda bajariladi.",
          "Q = ΔU + A; A = pΔV; Q_izob = (5/2)pΔV; Q_izox = ΔU₂ = −(3/2)pΔV.",
          "A = 2·10⁵·2·10⁻³ = 400 J. Q_izob = 1 000 J, Q_izox = −600 J. Q = 400 J = A.",
          "Temperatura qaytsa, issiqlik nolga emas, bajarilgan ishga teng bo‘ladi: issiqlik va ish jarayon kattaliklari, ichki energiya esa holat kattaligi."),
      rasm=ch(svg(480, 220,
                  L(40, 60, 400, 60, w=2.5), L(40, 160, 400, 160, w=2.5), devor(40, 50, 170, chap=True),
                  gaz(41, 62, 199, 96), porshen(240, 62, 18, 96), L(258, 110, 330, 110, w=3),
                  R(330, 48, 10, 12, fill=S), R(330, 160, 10, 12, fill=S), T(335, 40, "tirgak", fs=13),
                  nuqtali(160, 50, 160, 170), T(160, 190, "3 l", fs=14), T(249, 190, "5 l", fs=14),
                  T(140, 40, "p = 2·10⁵ Pa", fs=14))))

# ------------------------------------------------------------------ 26
B.asl(26, "saqlandi", 4, "fzi_074", ["K1", "K6", "K8"], asl_daraja=4, t2="3e5*2e-3-1e5*2e-3",
      integ="Birinchi qonun + ish jarayon kattaligi (fzi_072)",
      fizik="Model to‘g‘ri: ΔU ikki yo‘lda bir xil, issiqliklar farqi ishlar farqiga teng.",
      mat=f"{TO}: 400 J; ikkinchi usul — ishlar alohida: 600 J va 200 J.",
      y=Y("1-holat (1 l; 10⁵ Pa), 2-holat (3 l; 3·10⁵ Pa); A yo‘l: izobarik → izoxorik; B yo‘l: izoxorik → izobarik.",
          "Q_B − Q_A.",
          "Ichki energiya — holat funksiyasi, uning o‘zgarishi yo‘lga bog‘liq emas; ish va issiqlik esa yo‘lga bog‘liq.",
          "Q = ΔU + A ⇒ Q_B − Q_A = A_B − A_A.",
          "A_A = 10⁵·2·10⁻³ = 200 J (kengayish past bosimda), A_B = 3·10⁵·2·10⁻³ = 600 J. Farq 400 J.",
          "Ikki yo‘l issiqliklarini solishtirishda ΔU ni hisoblash shart emas — u farqda qisqaradi."),
      xato={"A": "issiqlikni holat funksiyasi deb, yo‘lga bog‘liq emas deb hisoblash",
            "B": "A yo‘ldagi ish (200 J) — farq emas",
            "C": "ikki yo‘l ishlarini qo‘shish: 600 + 200"})

# ------------------------------------------------------------------ 27
B.asl(27, "saqlandi", 4, "fzi_076", ["K3", "K7", "K8"], asl_daraja=4, t2="(0.2+0.3*(1-0.2))*100",
      fizik="Model to‘g‘ri: ikkinchi mashina birinchisi sovitkichga bergan (1 − η₁)Q issiqlikni oladi.",
      mat=f"{TO}: 44 %; ikkinchi usul — η = η₁ + η₂(1 − η₁).",
      y=Y("η₁ = 20 %, η₂ = 30 %; ikkinchi mashina birinchisi sovitkichga bergan issiqlikni oladi.",
          "Qurilmaning umumiy FIK i.",
          "Ketma-ket (kaskad) mashinalar: birinchi mashinaning «chiqindi» issiqligi ikkinchisi uchun isitkich vazifasini bajaradi.",
          "A₁ = η₁Q; Q′ = (1 − η₁)Q; A₂ = η₂Q′; η = (A₁ + A₂)/Q = 1 − (1 − η₁)(1 − η₂).",
          "A₁ = 0,2Q, Q′ = 0,8Q, A₂ = 0,24Q. η = 0,44 = 44 %.",
          "Kaskadda «yo‘qotish ulushlari» ko‘paytiriladi: 1 − η = (1 − η₁)(1 − η₂). FIK lar qo‘shilmaydi ham, ko‘paytirilmaydi ham."),
      xato={"B": "FIK larni ko‘paytirish: 0,2·0,3",
            "C": "FIK larning o‘rtacha qiymati",
            "D": "FIK larni qo‘shish — ikkinchi mashina kamroq issiqlik olishini unutish"},
      rasm=ch(svg(440, 330,
                  dvig_blok(120, 10, 160, 40, "Isitkich"), ishchi(200, 88, r=22, nom="1"), T(240, 93, "η₁ = 20 %", anc="start", fs=14),
                  dvig_blok(120, 140, 160, 40, "Oraliq rezervuar", fill="#F3F4FA"), ishchi(200, 218, r=22, nom="2"),
                  T(240, 223, "η₂ = 30 %", anc="start", fs=14), dvig_blok(120, 270, 160, 40, "Sovitkich", fill=SUYUQ),
                  ok(200, 50, 200, 64, rang=ISS), ok(200, 110, 200, 138, rang=ISS), ok(200, 180, 200, 194, rang=ISS),
                  ok(200, 240, 200, 268, rang=ISS),
                  ok(178, 88, 110, 88, rang=S, matn="A₁", dx=-10, dy=5, anc="end"), ok(178, 218, 110, 218, rang=S, matn="A₂", dx=-10, dy=5, anc="end"))))

# ------------------------------------------------------------------ 28 — murakkablashtirildi
B.asl(28, "murakkablashtirildi", 5, "fzi_074", ["K3", "K6", "K7"], asl_daraja=2,
      integ="Birinchi qonun + p–V diagrammada ish (fzi_072) + issiqlik sig‘imlari",
      sabab="Asl savol Q_p/Q_V = 5/3 nisbatini qo‘llashdan iborat (2-daraja). Endi gaz turi noma’lum: Q_V va Q_p dan νRΔT topiladi, so‘ng nostandart jarayon (p ∝ V) uchun ish uchburchak–trapetsiya yuzasidan hisoblanadi.",
      fizik="Asl javob (500 J) to‘g‘ri edi. Yangi model: p = kV jarayonida A = ½(p₂V₂ − p₁V₁) = ½νRΔT; ΔU har qanday jarayonda Q_V ga teng.",
      mat="Yangi javob 360 J ikki usulda: ΔU + ½(Q_p − Q_V) va Q_V(1 + (γ − 1)/2).",
      savol=("Ideal gazni o‘zgarmas hajmda ΔT ga qizdirish uchun 300 J, o‘zgarmas bosimda xuddi shu ΔT ga qizdirish uchun "
             "420 J issiqlik kerak bo‘ldi. Shu gazni bosimi hajmiga to‘g‘ri proporsional (p ∝ V) ravishda o‘zgaradigan "
             "jarayonda xuddi shu ΔT ga qizdirish uchun qancha issiqlik kerak?"),
      ifoda="300+(420-300)/2", birlik="J",
      xatolar=[("420", "jarayonni izobarik deb olish — ishni pΔV = νRΔT deb hisoblash"),
               ("300", "ish nolga teng deb, issiqlikni faqat ichki energiya o‘zgarishiga tenglash"),
               ("1.5*(420-300)+(420-300)/2", "gazni oldindan bir atomli deb, ΔU = 1,5νRΔT olish")],
      t2="300*(1+(420/300-1)/2)",
      y=Y("Q_V = 300 J, Q_p = 420 J (bir xil ΔT); yangi jarayonda p = kV.",
          "p ∝ V jarayonida kerakli issiqlik Q.",
          "Ichki energiya o‘zgarishi faqat ΔT ga bog‘liq — har qanday jarayonda Q_V ga teng. Izobarik va izoxorik issiqliklar farqi izobarik ish νRΔT ni beradi. p = kV jarayoni p–V diagrammada koordinata boshidan o‘tuvchi to‘g‘ri chiziq.",
          "ΔU = Q_V; νRΔT = Q_p − Q_V; p = kV da A = ½(p₂V₂ − p₁V₁) = ½νRΔT; Q = ΔU + A.",
          "ΔU = 300 J; νRΔT = 120 J; A = 60 J; Q = 360 J.",
          "p ∝ V jarayonida molyar issiqlik sig‘imi C = C_V + R/2 — izoxorik va izobarik sig‘imlar o‘rtasida. Natija gaz turiga bog‘liq bo‘lmagan holda berilgan ikki o‘lchovdan topiladi."))

# ------------------------------------------------------------------ 29 — murakkablashtirildi
B.asl(29, "murakkablashtirildi", 4, "fzi_073", ["K4", "K5", "K6"], asl_daraja=3,
      integ="Grafik tahlili + issiqlik miqdori + erish; isitgich quvvatini grafik bo‘yicha «kalibrlash»",
      sabab="Asl savol Q = Pt va λ = Q/m ni qo‘llashdan iborat (3-daraja). Isitgich quvvati olib tashlandi, o‘rniga qattiq holatdagi issiqlik sig‘imi berildi: quvvat grafikning qizish qismidan tiklanadi.",
      fizik="Asl javob (90 kJ/kg) asl shartda to‘g‘ri edi. Grafik saqlandi: −20 °C dan 0 °C gacha 2 min, erish 2–8 min.",
      mat="Yangi javob 126 kJ/kg ikki usulda: avval P = 700 W, so‘ng λ = Pτ/m; va λ = cΔT·τ_er/τ_is.",
      savol=("2 kg massali qattiq modda o‘zgarmas quvvatli isitgichda qizdirilmoqda; temperaturaning vaqtga bog‘liqlik "
             "grafigi berilgan. Moddaning qattiq holatdagi solishtirma issiqlik sig‘imi 2 100 J/(kg·K), issiqlik "
             "yo‘qotilmaydi. Moddaning solishtirma erish issiqligini toping."),
      ifoda="2.1*20*(8-2)/2", birlik="kJ/kg",
      xatolar=[("2.1*20", "erish vaqtini hisobga olmay, λ = cΔT deb olish"),
               ("2.1*20*8/2", "erishni 0-minutdan boshlangan deb, 8 min olish"),
               ("2.1*20*6/2/2", "quvvatni hisoblashda massani unutib, keyin λ ni topishda massaga bo‘lish")],
      t2="(2*2100*20/120)*360/2/1000",
      y=Y("m = 2 kg, c_q = 2100 J/(kg·K); grafikdan: 0–2 min da −20 °C → 0 °C, 2–8 min da 0 °C (erish).",
          "Solishtirma erish issiqligi λ.",
          "Isitgich quvvati o‘zgarmas: grafikning qiya qismi quvvatni o‘lchash («kalibrlash»), gorizontal qismi esa erish uchun ketgan issiqlikni beradi.",
          "P = c_q m ΔT/τ_is; λ = Pτ_er/m = c_qΔT·τ_er/τ_is.",
          "P = 2100·2·20/120 = 700 W. Erish 6 min = 360 s davom etadi: Q = 700·360 = 252 kJ. λ = 252/2 = 126 kJ/kg. Tekshirish: 2,1·20·6/2 = 126 kJ/kg.",
          "Massa natijada qisqaradi — λ faqat grafikdagi vaqtlar nisbati va ma’lum c bilan topiladi. Bu laboratoriyada noma’lum quvvatli isitgich bilan ishlashning qulay usuli."))

# ------------------------------------------------------------------ 30 — murakkablashtirildi
B.asl(30, "murakkablashtirildi", 4, "fzi_071", ["K1", "K6", "K8"], asl_daraja=2,
      integ="Ichki energiya + gaz massasining o‘zgarishi (fzi_063)",
      sabab="Asl savol U ∝ pV ni bir qadamda qo‘llashdan iborat (2-daraja); 600 J varianti asoslanmagan edi. Gaz miqdori va temperaturasi birga o‘zgaradi: U = (3/2)νRT da ikkala omilni hisobga olish kerak.",
      fizik="Asl javob (1 500 J) to‘g‘ri edi. Yangi model: U ∝ νT; ν ikki marta kamayadi, T 1,5 marta ortadi ⇒ U₂ = 0,75U₁.",
      mat="Yangi javob −75 J ikki usulda: νT ko‘paytmasi orqali va pV orqali (V o‘zgarmas, p₂/p₁ = 0,75).",
      savol=("Ballondagi bir atomli ideal gazning ichki energiyasi 300 J. Ventil ochilib, gazning yarmi chiqarib yuborildi; "
             "so‘ng ventil yopilib, ballonda qolgan gaz isitildi va uning absolyut temperaturasi boshlang‘ich qiymatdan "
             "1,5 marta ortiq bo‘ldi. Ballondagi gaz ichki energiyasining dastlabki holatga nisbatan o‘zgarishini toping."),
      ifoda="300*(0.5*1.5-1)", birlik="J",
      xatolar=[("300*(1.5-1)", "gaz miqdori kamayganini unutish"),
               ("300*(0.5-1)", "temperatura ortganini unutish"),
               ("300*0.5*1.5", "o‘zgarish emas, oxirgi ichki energiya")],
      t2="(3/2)*(0.75*300/1.5)-300",
      y=Y("U₁ = 300 J; ν₂ = ν₁/2; T₂ = 1,5T₁; gaz bir atomli, ballon hajmi o‘zgarmas.",
          "Ichki energiya o‘zgarishi ΔU = U₂ − U₁.",
          "Ideal gaz ichki energiyasi molekulalar soniga va temperaturaga proporsional: U = (3/2)νRT.",
          "U₂/U₁ = (ν₂/ν₁)(T₂/T₁).",
          "U₂/U₁ = 0,5·1,5 = 0,75; U₂ = 225 J; ΔU = 225 − 300 = −75 J. Tekshirish: V o‘zgarmas, p ∝ νT ⇒ p₂ = 0,75p₁, U = (3/2)pV ham 0,75 marta kamayadi.",
          "Ichki energiya — ekstensiv kattalik: gazning bir qismi chiqib ketsa, temperatura ortgan bo‘lsa ham ichki energiya kamayishi mumkin."),
      rasm=ch(svg(440, 250,
                  R(150, 70, 110, 150, rx=28, fill=GAZ, sw=2.5), R(190, 50, 30, 20, fill=JISM), L(205, 50, 205, 35, w=3),
                  L(205, 35, 260, 35, w=3), C(235, 35, 8, fill="#fff"), L(229, 29, 241, 41, w=2),
                  ok(268, 35, 330, 35, rang=KOK, matn="gaz", dx=10, dy=5, anc="start"),
                  yt(205, 135, "U₁ = 300 J"), yt(205, 160, "bir atomli", fs=13),
                  T(290, 120, "ν → ν/2", anc="start", fs=14), T(290, 150, "T → 1,5T", anc="start", fs=14), T(260, 20, "ventil", fs=13))))

# ================================================================== yangi savollar (qamrov)
B.yangi(("Bir atomli ideal gaz 1→2→3→1 sikl bo‘yicha ishlaydi; jarayonlar turi va ma’lum qiymatlar jadvalda berilgan "
         "(Q — gazning olgan issiqligi, A — gazning bajargan ishi, ΔU — ichki energiya o‘zgarishi). Siklning FIK ini toping."),
        "fzi_076", ["K4", "K6", "K7"], daraja=5, ifoda="(400-200*2/3)/600*100", birlik="%",
        xatolar=[("(400-200)/600*100", "3→1 izobarik siqilishda ishni ichki energiya o‘zgarishiga teng deb olish"),
                 ("(400-200*2/5)/600*100", "3→1 bosqichni ikki atomli gaz formulasi bilan hisoblash"),
                 ("400/600*100", "siqilishda gaz ustida bajarilgan ishni ayirmaslik")],
        t2="(1-(200*5/3)/600)*100", integ="Jadval tahlili + birinchi qonun (fzi_074) + adiabatik jarayon (fzi_075)",
        sabab="Bo‘limda jadvalga asoslangan (K4) savol yo‘q edi; sikl bo‘yicha birinchi qonunni bosqichma-bosqich qo‘llash va ΔU_sikl = 0 shartidan foydalanish tekshirilmagan edi.",
        y=Y("1→2 izoxorik: Q₁₂ = 600 J; 2→3 adiabatik: A₂₃ = 400 J; 3→1 izobarik; gaz bir atomli.",
            "Siklning FIK i η.",
            "Har bosqichga birinchi qonun Q = ΔU + A qo‘llanadi; yopiq siklda ΔU larning yig‘indisi nol. Izobarik bosqichda bir atomli gaz uchun A = (2/3)ΔU, Q = (5/3)ΔU.",
            "ΔU₁₂ = Q₁₂ (A = 0); ΔU₂₃ = −A₂₃ (Q = 0); ΔU₃₁ = −(ΔU₁₂ + ΔU₂₃); A₃₁ = (2/3)ΔU₃₁; η = (A₂₃ + A₃₁)/Q₁₂.",
            "ΔU₁₂ = 600 J, ΔU₂₃ = −400 J, ΔU₃₁ = −200 J. A₃₁ = −133,3 J, Q₃₁ = −333,3 J (issiqlik beriladi). A = 400 − 133,3 = 266,7 J; issiqlik faqat 1→2 da olinadi: η = 266,7/600 ≈ 44,4 %. Tekshirish: η = 1 − 333,3/600 = 44,4 %.",
            "Jadvaldagi bo‘sh kataklarni ΔU_sikl = 0 sharti va jarayon turidan to‘ldiring. FIK ni ikki usulda (A/Q₁ va 1 − |Q₂|/Q₁) hisoblash — ishonchli tekshiruv."),
        rasm={"tur": "jadval", "ustunlar": ["Jarayon", "Turi", "Q, J", "A, J", "ΔU, J"],
              "qatorlar": [["1→2", "izoxorik", "600", "?", "?"], ["2→3", "adiabatik", "?", "400", "?"],
                           ["3→1", "izobarik", "?", "?", "?"]]})

B.yangi(("Joul tajribasining modeli: ikkita yuk (har birining massasi 11 kg) ip va bloklar orqali kalorimetrdagi parrakli "
         "valni aylantiradi. Yuklar 2 m balandlikdan tekis tushadi; tajriba 20 marta takrorlandi (har safar yuklar qayta "
         "ko‘tariladi, bu vaqtda val aylanmaydi). Kalorimetrda 1 kg suv bor, kalorimetr va parrakning umumiy issiqlik "
         "sig‘imi 200 J/K. Suv temperaturasi 2,0 K ga ko‘tarildi. Issiqlik yo‘qotilmaydi deb, shu tajribadan suvning "
         "solishtirma issiqlik sig‘imini toping. g = 10 m/s²."),
        "fzi_071", ["K5", "K3", "K6"], daraja=4, ifoda="20*2*11*10*2/2.0-200", birlik="J/(kg·K)",
        xatolar=[("20*2*11*10*2/2.0", "kalorimetr va parrak issiqlik sig‘imini unutish"),
                 ("20*11*10*2/2.0-200", "faqat bitta yukning ishini hisobga olish"),
                 ("20*2*11*10*2/2.0+200", "kalorimetr issiqlik sig‘imini ayirish o‘rniga qo‘shish")],
        t2="(20*2*11*10*2-200*2)/(1*2)", integ="Ichki energiyani ish orqali o‘zgartirish + mexanik energiya (potensial energiya) + issiqlik miqdori (fzi_073)",
        sabab="Ichki energiyani mexanik ish orqali o‘zgartirish (Joul tajribasi) va eksperimental kompetensiya (K5) bo‘limda yo‘q edi.",
        y=Y("Yuklar: 2 × 11 kg, h = 2 m, n = 20; suv m = 1 kg; C_k = 200 J/K; ΔT = 2,0 K; g = 10 m/s².",
            "Suvning solishtirma issiqlik sig‘imi c.",
            "Yuklar tekis tushadi — kinetik energiyasi o‘zgarmaydi, potensial energiyaning kamayishi to‘liq parrakning ishqalanish ishiga, u esa suv va kalorimetrning ichki energiyasiga aylanadi.",
            "E = n·2Mgh; E = (cm + C_k)ΔT ⇒ c = (E/ΔT − C_k)/m.",
            "E = 20·2·11·10·2 = 8 800 J. E/ΔT = 4 400 J/K; c = (4 400 − 200)/1 = 4 200 J/(kg·K).",
            "Joul tajribasi issiqlik — energiya uzatish shakli ekanini isbotlagan: ichki energiyani isitmasdan, faqat ish bilan ham oshirish mumkin. Kalorimetr issiqlik sig‘imini hisobga olmaslik natijani oshirib yuboradi."),
        rasm=ch(svg(480, 260,
                    R(170, 120, 140, 110, fill="#fff", sw=2.5), suv(172, 150, 136, 78, SUYUQ), L(240, 60, 240, 205, w=3),
                    *[R(222 + 0 * i, 160 + 18 * i, 36, 6, fill=JISM, sw=1.5) for i in range(3)],
                    R(225, 50, 30, 14, fill=JISM), L(225, 57, 90, 57), L(255, 57, 390, 57),
                    blok_g(80, 70, r=14), blok_g(400, 70, r=14), shift(40, 440, 40),
                    L(80, 56, 80, 40), L(400, 56, 400, 40), L(66, 70, 66, 150), L(414, 70, 414, 150),
                    R(50, 150, 32, 36, fill=JISM), R(398, 150, 32, 36, fill=JISM), T(66, 205, "11 kg", fs=13), T(414, 205, "11 kg", fs=13),
                    ok(40, 160, 40, 200, rang=KOK, w=2), olcham(455, 150, 455, 240, "h = 2 m", d=(-6, -52)),
                    T(240, 250, "1 kg suv, C = 200 J/K", fs=13))))

_V = [1, 1.2, 1.4, 1.7, 2, 2.5, 3, 3.5, 4, 5, 6, 7, 8]
B.yangi(("Issiqlik o‘tkazmaydigan qobiqdagi ideal gaz (bir atomli yoki ikki atomli ekani noma’lum) sekin kengaydi; "
         "jarayonning p–V grafigi berilgan. Egri chiziq 1 (1 l; 32·10⁵ Pa) va 2 (8 l; 10⁵ Pa) holatlarni tutashtiradi. "
         "Gaz bajargan ishni toping."),
        "fzi_075", ["K4", "K7", "K8"], daraja=5, ifoda="1.5*(32e5*1e-3-1e5*8e-3)", birlik="J",
        xatolar=[("32e5*1e-3-1e5*8e-3", "i/2 ko‘paytuvchini unutib, A = p₁V₁ − p₂V₂ olish"),
                 ("2.5*(32e5*1e-3-1e5*8e-3)", "gazni ikki atomli deb olish (γ ni grafikdan aniqlamaslik)"),
                 ("(2/3)*(32e5*1e-3-1e5*8e-3)", "formulani teskari yozish: A = (γ − 1)·Δ(pV)")],
        t2="(32e5*1e-3-1e5*8e-3)/(log(32)/log(8)-1)", integ="Grafik tahlili + adiabata tenglamasi + ichki energiya (fzi_071)",
        sabab="Adiabatik jarayonni grafik bo‘yicha tanish va adiabata ko‘rsatkichidan gaz turini aniqlash (K4, K7) bo‘limda yo‘q edi.",
        y=Y("Q = 0 (issiqlik o‘tkazmaydigan qobiq); 1 (1 l; 32·10⁵ Pa), 2 (8 l; 10⁵ Pa).",
            "Gaz bajargan ish A.",
            "Issiqlik almashinuvi yo‘q va jarayon sekin — kvazistatik adiabatik jarayon: pV^γ = const. Grafikdagi ikki nuqtadan γ, demak gaz turi topiladi; ish ichki energiya kamayishiga teng.",
            "p₁/p₂ = (V₂/V₁)^γ; γ = 5/3 bir atomli, 7/5 ikki atomli; A = −ΔU = (i/2)(p₁V₁ − p₂V₂).",
            "32 = 8^γ ⇒ γ = ln 32/ln 8 = 5/3 — gaz bir atomli (i = 3). p₁V₁ = 3 200 J, p₂V₂ = 800 J. A = 1,5·2 400 = 3 600 J.",
            "Natijani mantiqiy tekshiring: izotermik kengayishda pV o‘zgarmas bo‘lardi; bu yerda pV 4 marta kamaygan — gaz sovigan, ya’ni ish ichki energiya hisobiga bajarilgan."),
        rasm={"tur": "grafik", "x": "V, l", "y": "p, 10⁵ Pa", "x_min": 0, "x_max": 9, "y_min": 0, "y_max": 35, "qadam_x": 1,
              "qadam_y": 5, "chiziqlar": [{"nuqtalar": [[v, round(32 / v ** (5 / 3), 2)] for v in _V], "nom": "1→2"}]})

B.yoz()
