# -*- coding: utf-8 -*-
"""14-bo‘lim. OPTIKA (nisbiylik va kvant optikasi elementlari bilan) — audit, takomillashtirish va chizmalar."""
from k import *

B = Bolim(14)
TO = "Tekshiruv ifodasi qayta hisoblandi"

# ------------------------------------------------------------------ rangli uslub (TEST_SPEC «RANGLI USLUB»)
NUR = "#E8590C"; VK = "#1F6FD1"; KF = "#D64545"; YSH = "#1E9E5A"; ICH = "#E8ECF8"; SQ = "#CFE6FA"; KUL = "#8A8FB0"
DEFS = ("<defs>"
        f"<marker id='mv' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='7' markerHeight='7' orient='auto-start-reverse'>"
        f"<path d='M0 0 L10 5 L0 10 z' fill='{VK}'/></marker>"
        f"<marker id='mf' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='7' markerHeight='7' orient='auto-start-reverse'>"
        f"<path d='M0 0 L10 5 L0 10 z' fill='{KF}'/></marker>"
        f"<marker id='mn' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='7' markerHeight='7' orient='auto-start-reverse'>"
        f"<path d='M0 0 L10 5 L0 10 z' fill='{NUR}'/></marker>"
        "</defs>")


def sv(w, h, *q):
    return svg(w, h, DEFS, *q)


def uch(x, y, ux, uy, rang=NUR, s=10):
    """(x, y) nuqtada (ux, uy) yo‘nalishdagi strelka uchi."""
    n = math.hypot(ux, uy); ux, uy = ux / n, uy / n; px, py = -uy, ux
    return PG([(x + ux * s * 0.6, y + uy * s * 0.6), (x - ux * s * 0.5 + px * s * 0.42, y - uy * s * 0.5 + py * s * 0.42),
               (x - ux * s * 0.5 - px * s * 0.42, y - uy * s * 0.5 - py * s * 0.42)], rang=rang, w=1, fill=rang)


def nur(*pts, dash=None, w=2.2, uchlar=True, rang=NUR):
    """Yorug‘lik nuri (siniq chiziq), har bo‘lak o‘rtasida strelka."""
    s = PL(pts, rang=rang, w=w, dash=dash)
    if uchlar:
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            s += uch((x1 + x2) / 2, (y1 + y2) / 2, x2 - x1, y2 - y1, rang=rang)
    return s


def vek(x1, y1, x2, y2, rang=VK, matn=None, dx=0, dy=-8, anc="middle", w=2.2):
    m = {VK: "mv", KF: "mf", NUR: "mn"}.get(rang, "mv")
    s = f"<line x1='{x1:g}' y1='{y1:g}' x2='{x2:g}' y2='{y2:g}' stroke='{rang}' stroke-width='{w}' marker-end='url(#{m})'/>"
    if matn:
        s += T(x2 + dx, y2 + dy, matn, anc=anc, rang=rang)
    return s


def kozgu(x1, y1, x2, y2, tomon=1, q=13):
    """Yassi ko‘zgu: qalin chiziq va orqa tomonida shtrixlar (tomon = ±1)."""
    dx, dy = x2 - x1, y2 - y1; Ln = math.hypot(dx, dy); ux, uy = dx / Ln, dy / Ln
    nx, ny = -uy * tomon, ux * tomon
    s = L(x1, y1, x2, y2, w=3.2)
    k = int(Ln // q)
    for i in range(k + 1):
        px, py = x1 + ux * i * q, y1 + uy * i * q
        s += L(px, py, px + nx * 8 - ux * 5, py + ny * 8 - uy * 5, w=1.2)
    return s


def ellips(cx, cy, rx, ry, rang=S, fill="#fff", w=2):
    return f"<ellipse cx='{cx:g}' cy='{cy:g}' rx='{rx:g}' ry='{ry:g}' stroke='{rang}' stroke-width='{w}' fill='{fill}'/>"


def koz(x, y, ong=True):
    """Kuzatuvchi ko‘zi (yon ko‘rinish)."""
    return ellips(x, y, 16, 9) + C(x + (5 if ong else -5), y, 4, fill=S, w=0)


def tolqin(x1, y1, x2, y2, n=6, a=5, rang=NUR):
    """To‘lqinsimon nur (rentgen, foton) — oxirida strelka."""
    dx, dy = x2 - x1, y2 - y1; Ln = math.hypot(dx, dy); ux, uy = dx / Ln, dy / Ln; px, py = -uy, ux
    pts = []
    for i in range(0, 61):
        t = i / 60 * (Ln - 10)
        o = a * math.sin(2 * math.pi * n * t / (Ln - 10))
        pts.append((x1 + ux * t + px * o, y1 + uy * t + py * o))
    return PL(pts, rang=rang, w=1.8) + uch(x2 - ux * 4, y2 - uy * 4, ux, uy, rang=rang)


def kes(p, d, q, e):
    """p + t·d va q + s·e to‘g‘ri chiziqlar kesishishi."""
    det = d[0] * (-e[1]) - d[1] * (-e[0])
    t = ((q[0] - p[0]) * (-e[1]) - (q[1] - p[1]) * (-e[0])) / det
    return (p[0] + t * d[0], p[1] + t * d[1])


def fokus(x, y, nom="F"):
    return C(x, y, 3.2, fill=S, w=0) + T(x, y + 20, nom, fs=14)


def linza_d(x, y, h=60, rang=KUL):
    """Linzaning boshqa (taqqoslanadigan) holati — punktir."""
    return (L(x, y - h, x, y + h, rang=rang, w=2, dash="6 4") + uch(x, y - h, 0, -1, rang=rang, s=9)
            + uch(x, y + h, 0, 1, rang=rang, s=9))


# ------------------------------------------------------------------ 1 — murakkablashtirildi
_O = (50, 215); _f = math.radians(36)
_P1 = (300, 215); _d1 = (-130, -105)
_P2 = kes(_P1, _d1, _O, (math.cos(_f), -math.sin(_f)))
B.asl(1, "murakkablashtirildi", 5, "fzi_123", ["K1", "K3", "K6", "K7"], asl_daraja=2,
      integ="Burchak ostidagi ko‘zgularda tasvirlar soni + ikki marta qaytishda nurning burilishi",
      sabab="Asl savol bitta formulaga son qo‘yish (N = 360°/α − 1), 2-daraja. Endi burchak tasvirlar sonidan tiklanadi va ikki ko‘zgudan qaytgan nurning burilish burchagi so‘raladi — qaytish qonunini geometriya bilan birlashtirish talab etiladi.",
      fizik="Asl kalit to‘g‘ri edi (5 ta). Yangi model: ikki yassi ko‘zgudan ketma-ket qaytish nurni 2φ burchakka buradi va bu burchak tushish burchagiga bog‘liq emas; 9 ta tasvir φ = 36° ga mos.",
      mat="Yangi javob 72° — ikki usulda: 2φ va 360° − 2(180° − φ).",
      savol=("Ikki yassi ko‘zgu orasiga qo‘yilgan nuqtaviy buyumning ko‘zgularda jami 9 ta tasviri ko‘rinadi. Ko‘zgularga "
             "perpendikulyar tekislikda tarqalayotgan nur avval birinchi, so‘ng ikkinchi ko‘zgudan qaytib, ko‘zgular orasidan "
             "chiqib ketdi. Ikki marta qaytgan nur yo‘nalishi tushgan nur yo‘nalishiga nisbatan qanday burchakka burilgan?"),
      ifoda="2*360/(9+1)", birlik="°", yoz=lambda x: f(x) + "°",
      xatolar=[("2*360/9", "tasvirlar sonini N = 360°/φ deb olib, φ = 40° topish"),
               ("180-2*36", "yo‘nalishlar orasidagi burchak o‘rniga nur chiziqlari orasidagi qo‘shni burchakni olish"),
               ("360/(9+1)", "burilish burchagini ko‘zgular orasidagi burchakning o‘ziga teng deb olish")],
      t2="360-2*(180-360/10)",
      y=Y("Ko‘zgular orasidagi buyumning tasvirlari soni N = 9; nur ikki ko‘zgudan bir martadan qaytadi.",
          "Nurning to‘liq burilish burchagi δ.",
          "360°/φ butun son bo‘lganda tasvirlar soni N = 360°/φ − 1. Har bir qaytishda nur ko‘zgu tekisligiga nisbatan simmetrik akslanadi; ikki akslanish ketma-ketligi — ko‘zgular kesishish chizig‘i atrofida 2φ ga burishga teng.",
          "N = 360°/φ − 1; δ = 2φ (tushish burchagiga bog‘liq emas).",
          "360°/φ = N + 1 = 10 ⇒ φ = 36°. Birinchi ko‘zgudagi tushish burchagi i bo‘lsin; ko‘zgular va nur hosil qilgan uchburchakdan ikkinchi ko‘zgudagi tushish burchagi aniqlanadi va burchaklar yig‘indisidan δ = 2φ chiqadi: δ = 2·36° = 72°.",
          "Ikki ko‘zgu — burish qurilmasi: 90° li ko‘zgular nurni 180° ga qaytaradi (uchburchakli qaytargichlar shu asosda ishlaydi). Natija tushish burchagiga bog‘liq emasligini i ning ikki qiymatida tekshirib ko‘ring."),
      rasm=ch(sv(470, 240,
                 kozgu(_O[0], _O[1], 450, 215, tomon=1),
                 kozgu(_O[0], _O[1], _O[0] + 330 * math.cos(_f), _O[1] - 330 * math.sin(_f), tomon=-1),
                 yoy(_O[0], _O[1], 44, 0, 36, nom="φ", nr=60),
                 nuqta(232, 178, "S", (12, 4), rang=S),
                 nur((440, 112), _P1, _P2),
                 T(440, 205, "1", fs=15, b=True), T(_O[0] + 300 * math.cos(_f) - 16, _O[1] - 300 * math.sin(_f) - 4, "2", fs=15, b=True),
                 T(455, 105, "nur", fs=14, rang=NUR, anc="end"),
                 T(330, 60, "9 ta tasvir", fs=14))))

# ------------------------------------------------------------------ 2 — murakkablashtirildi
_M = (250, 110); _md = (0.5, 0.866); _id = (math.cos(math.radians(30)), math.sin(math.radians(30)))
B.asl(2, "murakkablashtirildi", 4, "fzi_123", ["K1", "K3", "K8"], asl_daraja=3,
      sabab="Asl savol (ko‘zgu gorizontga necha gradus) — 3-daraja, standart algoritm. Endi Quyosh balandligi o‘zgarganda ko‘zguni qanchaga burish so‘raladi: «ko‘zgu β ga burilsa, qaytgan nur 2β ga buriladi» xossasi va yo‘nalishni saqlash sharti birlashtiriladi.",
      fizik="Asl kalit to‘g‘ri edi (60°). Yangi model: ko‘zgu normali tushgan nurga teskari yo‘nalish va qaytgan nur orasidagi burchak bissektrisasi; Quyosh xuddi shu vertikal tekislikda qoladi deb olingan.",
      mat="Yangi javob 10°: (90° + 50°)/2 − (90° + 30°)/2; ikkinchi usul — Δh/2.",
      savol=("Quyosh gorizontdan 30° balandlikda bo‘lganda yassi ko‘zgu quyosh nurlarini tik pastga — quduq tubiga yo‘naltirib turibdi. "
             "Bir necha soatdan keyin Quyosh balandligi 50° ga yetdi (Quyosh o‘sha vertikal tekislikda qolgan deb hisoblang). "
             "Nurlar yana tik pastga yo‘nalishi uchun ko‘zguni qanday eng kichik burchakka burish kerak?"),
      ifoda="(50-30)/2", birlik="°", yoz=lambda x: f(x) + "°",
      xatolar=[("50-30", "ko‘zgu burilganda qaytgan nur ham xuddi shuncha burchakka buriladi deb hisoblash"),
               ("(90+50)/2", "ko‘zguning yangi holatda gorizont bilan hosil qilgan burchagini burish burchagi deb olish"),
               ("2*(50-30)", "qaytgan nurning burilishini ko‘zgu burilishidan ikki marta kichik deb, munosabatni teskari yozish")],
      t2="(90+50)/2-(90+30)/2",
      y=Y("Quyosh balandligi h₁ = 30°, keyin h₂ = 50°; qaytgan nur har doim tik pastga yo‘nalgan.",
          "Ko‘zguning burilish burchagi Δβ.",
          "Qaytish qonuni: normal tushgan nurga teskari yo‘nalish bilan qaytgan nur orasidagi burchakni teng ikkiga bo‘ladi. Ko‘zgu β ga burilsa, tushgan nur o‘zgarmagan holda qaytgan nur 2β ga buriladi.",
          "Ko‘zguning gorizont bilan burchagi β = (90° + h)/2; Δβ = Δh/2.",
          "Tushgan nurga teskari yo‘nalish gorizontdan h yuqorida, qaytgan nur tik pastga: ular orasidagi burchak 90° + h. Normal bu burchakni ikkiga bo‘ladi, ko‘zgu normalga perpendikulyar ⇒ β = (90° + h)/2. β₁ = 60°, β₂ = 70°, Δβ = 10°.",
          "Bu — «ko‘zgu burchagi ikkilanadi» qoidasining teskari ko‘rinishi: nurni Δh ga burish uchun ko‘zguni Δh/2 ga burish yetarli. Geliostatlar (quyosh kuzatgich ko‘zgulari) aynan shu nisbat bilan boshqariladi."),
      rasm=ch(sv(470, 260,
                 zamin(20, 225, 185), zamin(275, 450, 185), L(225, 185, 225, 250), L(275, 185, 275, 250),
                 T(330, 235, "quduq", fs=14, anc="start"),
                 C(_M[0] - 182 * _id[0], _M[1] - 182 * _id[1], 13, rang=U2, fill="#FFF1C9"),
                 T(_M[0] - 182 * _id[0], _M[1] - 182 * _id[1] + 34, "Quyosh", fs=13),
                 nur((_M[0] - 155 * _id[0], _M[1] - 155 * _id[1]), _M, (_M[0], 245)),
                 kozgu(_M[0] - 36 * _md[0], _M[1] - 36 * _md[1], _M[0] + 36 * _md[0], _M[1] + 36 * _md[1], tomon=-1),
                 nuqtali(_M[0] - 120, _M[1], _M[0], _M[1]), yoy(_M[0], _M[1], 70, 150, 180, nom="30°", nr=88),
                 T(300, 60, "ko‘zgu", fs=14, anc="start"))))

# ------------------------------------------------------------------ 3 — murakkablashtirildi
B.asl(3, "murakkablashtirildi", 5, "fzi_135", ["K1", "K6", "K2", "K8"], asl_daraja=2,
      integ="Vinning siljish qonuni + Stefan–Bolsman qonuni (issiqlik nurlanishi)",
      sabab="Asl savol bitta formulaga son qo‘yish (T = b/λ), 2-daraja. Endi ikki yulduzning temperaturalari nisbati spektrdan topiladi va nurlanish quvvatlari tengligidan radiuslar nisbati chiqariladi (Stefan–Bolsman qonuni shartda berilgan).",
      fizik="Asl kalit to‘g‘ri edi (5 800 K). Yangi model: T ∝ 1/λ_max; P = σ·4πR²·T⁴; P₁ = P₂ ⇒ R₁/R₂ = (T₂/T₁)² = (λ₁/λ₂)².",
      mat="Yangi javob 2,25 — ikki usulda: (λ₁/λ₂)² va Vin doimiysi orqali T₁, T₂ ni hisoblab.",
      savol=("Ikki yulduzni absolyut qora jism deb hisoblash mumkin. Birinchisining nurlanish spektrida energiya maksimumi 600 nm, "
             "ikkinchisiniki 400 nm to‘lqin uzunligiga to‘g‘ri keladi. Ikkala yulduzning to‘liq nurlanish quvvati bir xil. "
             "Sirtning nurlanish quvvati yuzaga va T⁴ ga proporsional (Stefan–Bolsman qonuni) ekanini hisobga olib, "
             "birinchi yulduz radiusining ikkinchisi radiusiga nisbatini toping."),
      ifoda="(600/400)**2",
      xatolar=[("600/400", "radiusni temperaturaga teskari proporsional deb, kvadratni unutish"),
               ("(600/400)**4", "T⁴ nisbatini to‘g‘ridan to‘g‘ri radiuslar nisbati deb olish (R² ni hisobga olmaslik)"),
               ("(400/600)**2", "Vin qonunida T va λ ni to‘g‘ri proporsional deb olish — nisbat teskari chiqadi")],
      t2="sqrt((2.9e-3/400e-9)**4/(2.9e-3/600e-9)**4)",
      y=Y("λ₁ = 600 nm, λ₂ = 400 nm (spektr maksimumlari); P₁ = P₂; P ∝ R²T⁴.",
          "Radiuslar nisbati R₁/R₂.",
          "Yulduz — absolyut qora jism. Vinning siljish qonuni temperaturani spektr maksimumi bilan bog‘laydi, Stefan–Bolsman qonuni esa to‘liq quvvatni sirt yuzasi va temperatura bilan bog‘laydi.",
          "λ_max·T = b; P = σ·4πR²·T⁴.",
          "T₂/T₁ = λ₁/λ₂ = 1,5 (ikkinchi yulduz issiqroq). P₁ = P₂ ⇒ R₁²T₁⁴ = R₂²T₂⁴ ⇒ R₁/R₂ = (T₂/T₁)² = 1,5² = 2,25. Tekshirish: T₁ ≈ 4 830 K, T₂ ≈ 7 250 K, (7 250/4 830)² ≈ 2,25.",
          "Sovuqroq yulduz bir xil quvvat chiqarishi uchun kattaroq bo‘lishi kerak — qizil gigantlar shunday. Vin doimiysi javobga kirmaydi: nisbatlar bilan ishlash ortiqcha hisobni yo‘qotadi."),
      rasm=ch(sv(470, 220,
                 C(130, 100, 58, fill="#FFE2CC", rang=S), C(340, 100, 58, fill="#E3EEFF", rang=S),
                 T(130, 106, "1", fs=18, b=True), T(340, 106, "2", fs=18, b=True),
                 T(130, 185, "maksimum: 600 nm", fs=14), T(340, 185, "maksimum: 400 nm", fs=14),
                 T(235, 30, "P₁ = P₂", fs=15), T(130, 210, "R₁ = ?", fs=14), T(340, 210, "R₂ = ?", fs=14))))

# ------------------------------------------------------------------ 4 — murakkablashtirildi
B.asl(4, "murakkablashtirildi", 5, "fzi_124", ["K3", "K6", "K7"], asl_daraja=3,
      integ="Yassi ko‘zguda qaytish (fzi_123) + qatlamlarda sinish (ko‘rinma chuqurlik)",
      sabab="Asl savol (ikki qatlamning ko‘rinma qalinliklari yig‘indisi) — 3-daraja. Endi hovuz tubida ko‘zgu bor va kuzatuvchi o‘z ko‘zining tasvirini ko‘radi: nur qatlamlardan ikki marta o‘tadi, qaytish va sinish birlashadi.",
      fizik="Asl kalit to‘g‘ri edi (2,17 m). Yangi model: kichik burchakli (paraksial) nurlar; har qatlam ko‘rinma qalinligi h/n; ko‘zgu tasviri ko‘rinma masofani ikki barobar qiladi.",
      mat="Yangi javob 5,33 m — ikki usulda: 2(0,5 + 1/1,5 + 2/(4/3)) va 1 + 4/3 + 3.",
      savol=("Hovuz tubiga gorizontal yassi ko‘zgu yotqizilgan. Hovuzda 2 m suv (n = 4/3), uning ustida 1 m qalinlikdagi yog‘ (n = 1,5) "
             "qatlami bor. Kuzatuvchining ko‘zi yog‘ sirtidan 0,5 m balandda. Tik pastga qaragan kuzatuvchi o‘z ko‘zining ko‘zgudagi "
             "tasvirini o‘zidan qanday masofada ko‘radi?"),
      ifoda="2*(0.5+1/1.5+2/(4/3))", birlik="m",
      xatolar=[("2*(0.5+3)", "sinishni hisobga olmay, ko‘zgu tasvirini haqiqiy masofa bo‘yicha topish"),
               ("0.5+1/1.5+2/(4/3)", "ko‘zdan ko‘zguning ko‘rinma o‘rnigacha masofa — tasvir ko‘zgu ortida xuddi shuncha masofada ekanini unutish"),
               ("2*(0.5+3/1.5)", "ikkala qatlamni yog‘ning sindirish ko‘rsatkichi bilan hisoblash")],
      t2="1+4/3+3",
      y=Y("Suv qatlami h₁ = 2 m (n₁ = 4/3), yog‘ qatlami h₂ = 1 m (n₂ = 1,5), ko‘z balandligi a = 0,5 m; tubida yassi ko‘zgu.",
          "Ko‘zdan uning tasvirigacha ko‘rinma masofa.",
          "Tik qarashda (kichik burchakli nurlar) har bir qatlam h/n qalinlikdek ko‘rinadi. Ko‘zdan chiqqan nur qatlamlardan o‘tib, ko‘zgudan qaytadi va yana o‘sha qatlamlardan o‘tadi: ko‘zgu tizimni «yoyadi», ya’ni nur yo‘li ikki barobar bo‘ladi.",
          "Ko‘rinma masofa l = 2(a + h₂/n₂ + h₁/n₁).",
          "Ko‘zgu ko‘zdan a + h₂/n₂ + h₁/n₁ = 0,5 + 0,667 + 1,5 ≈ 2,67 m masofada ko‘rinadi. Yassi ko‘zguda tasvir ko‘zgu ortida xuddi shunday masofada, demak l = 2·2,67 ≈ 5,33 m.",
          "Qaytish va sinish bitta masalada kelganda nurni ko‘zgu orqali «to‘g‘rilab» chizing: bir nechta qatlamdan ikki marta o‘tgan nur — qalinliklari ikki barobar bo‘lgan qatlamlardan bir marta o‘tgan nurning o‘zi."),
      rasm=ch(sv(460, 270,
                 suv(60, 85, 260, 50, fill="#FBE9C8"), suv(60, 135, 260, 100, fill=SQ),
                 PL([(60, 30), (60, 240), (320, 240), (320, 30)], w=2.5), L(60, 85, 320, 85, w=1.2), L(60, 135, 320, 135, w=1.2),
                 kozgu(62, 234, 318, 234, tomon=1), koz(190, 55),
                 T(130, 115, "yog‘, n = 1,5", fs=14), T(130, 195, "suv, n = 4/3", fs=14), T(190, 228, "ko‘zgu", fs=13),
                 olcham(345, 60, 345, 85, "0,5 m", d=(36, 4)), olcham(345, 85, 345, 135, "1 m", d=(26, 4)),
                 olcham(345, 135, 345, 235, "2 m", d=(26, 4)), T(212, 40, "ko‘z", fs=13, anc="start"))))

# ------------------------------------------------------------------ 5 — murakkablashtirildi
B.asl(5, "murakkablashtirildi", 4, "fzi_126", ["K1", "K3", "K7"], asl_daraja=3,
      sabab="Asl savol (yorug‘ doira radiusi = h·tg α₀) — 3-daraja. Endi teskari va nostandart vaziyat: sirtdagi shaffofmas disk barcha nurlarni to‘sishi uchun manba chuqurligining chegarasi so‘raladi.",
      fizik="Asl kalit to‘g‘ri edi (2,27 m). Yangi model: disk chetiga α₀ dan katta burchak ostida tushgan nurlar to‘la qaytadi; h ≤ r·ctg α₀ bo‘lsa havoga nur chiqmaydi.",
      mat="Yangi javob 1,32 m — ikki usulda: r/tg α₀ va r·√(n² − 1).",
      savol=("Suv (n = 4/3) sirtida radiusi 1,5 m bo‘lgan yupqa shaffofmas disk suzib yuribdi. Disk markazi ostida nuqtaviy yorug‘lik "
             "manbai joylashgan. Manba qanday eng katta chuqurlikda bo‘lganda suvdan havoga birorta ham nur chiqmaydi?"),
      ifoda="1.5/tan(asin(3/4))", birlik="m",
      xatolar=[("1.5*tan(asin(3/4))", "ctg α₀ o‘rniga tg α₀ ni olish — burchakni sirtga nisbatan o‘lchash"),
               ("1.5/(3/4)", "manbadan disk chetigacha bo‘lgan nur yo‘lini (gipotenuzani) chuqurlik deb olish: r/sin α₀"),
               ("1.5*cos(asin(3/4))", "ctg α₀ o‘rniga cos α₀ ni olish")],
      t2="1.5*sqrt((4/3)**2-1)",
      y=Y("n = 4/3, disk radiusi r = 1,5 m; manba disk markazi ostida.",
          "Manbaning eng katta chuqurligi h_max.",
          "Sirtga chegaraviy burchak α₀ dan katta burchak ostida tushgan nurlar to‘la ichki qaytadi. Havoga faqat manba ustidagi radiusi R = h·tg α₀ bo‘lgan doiradan nur chiqadi; bu doira disk bilan to‘liq yopilsa, nur chiqmaydi.",
          "sin α₀ = 1/n; R = h·tg α₀ ≤ r ⇒ h ≤ r/tg α₀ = r·√(n² − 1).",
          "sin α₀ = 0,75, cos α₀ = √(1 − 0,5625) ≈ 0,661, tg α₀ ≈ 1,134. h_max = 1,5/1,134 ≈ 1,32 m. Tekshirish: r·√(16/9 − 1) = 1,5·0,882 ≈ 1,32 m.",
          "Manba chuqurlashgan sari yorug‘ doira kengayadi: chuqurlik 1,32 m dan oshishi bilan disk chetidan yorug‘ halqa paydo bo‘ladi. Chegaraviy holatni tenglik orqali yozish — bunday masalalarning kaliti."),
      rasm=ch(sv(460, 230,
                 suv(30, 60, 400, 150, fill=SQ), L(30, 60, 430, 60, w=1.4, rang=U1),
                 R(140, 54, 180, 7, fill=S, sw=1), nuqta(230, 170, "S", (16, 6)),
                 nur((230, 170), (320, 61)), nur((230, 170), (140, 61)), nuqtali(230, 170, 230, 62),
                 olcham(140, 38, 230, 38, "r = 1,5 m", d=(0, -6)), olcham(80, 60, 80, 170, "h = ?", d=(-30, 4)),
                 nuqtali(80, 170, 226, 170), T(400, 195, "n = 4/3", fs=14, anc="end"), T(400, 45, "havo", fs=14, anc="end"))))

# ------------------------------------------------------------------ 6 — tahrirlandi (adashtiruvchi)
B.asl(6, "tahrirlandi", 5, "fzi_126", ["K1", "K3", "K6"], asl_daraja=5,
      t2="degrees(asin(1.5*cos(asin(1.4/1.5))))",
      integ="Sinish qonuni (fzi_124) + to‘la ichki qaytish; optik tola",
      sabab="Asl A variant (20,1°) hech qanday tipik xatodan kelib chiqmaydi. O‘rniga o‘zakdagi nurning o‘qqa nisbatan chegaraviy burchagini (21,0°) tushish burchagi deb olish xatosi qo‘yildi.",
      fizik="Model to‘g‘ri: o‘zak–qobiq chegarasida sin φ ≥ n₂/n₁, tola uchida sin α = n₁ sin β; sonli apertura √(n₁² − n₂²) ≈ 0,539.",
      mat=f"{TO}: 32,6°; ikkinchi usul — sin α = n₁·cos φ₀, φ₀ = arcsin(1,4/1,5).",
      var={"A": "21,0°"},
      y=Y("O‘zak n₁ = 1,5, qobiq n₂ = 1,4; nur tola uchiga havodan tushadi.",
          "Tola o‘qiga nisbatan eng katta tushish burchagi α_max.",
          "Tola uchida nur sinadi, so‘ng o‘zak–qobiq chegarasiga katta burchak ostida tushib, to‘la ichki qaytish bilan tarqaladi. Tushish burchagi oshsa, yon chegaradagi burchak kamayadi — chegaraviy holat tenglik bilan aniqlanadi.",
          "sin φ₀ = n₂/n₁; β = 90° − φ₀; sin α = n₁ sin β = √(n₁² − n₂²).",
          "sin φ₀ = 1,4/1,5 ≈ 0,933, φ₀ ≈ 69,0°; β_max = 21,0°. sin α_max = 1,5·sin 21,0° ≈ 0,539 ⇒ α_max ≈ 32,6°.",
          "√(n₁² − n₂²) — tolaning sonli aperturasi; u qobiq va o‘zak ko‘rsatkichlari qanchalik yaqin bo‘lsa, shuncha kichik. Tola uchidagi sinishni unutmang: havodagi burchak o‘zakdagidan katta."),
      xato={"A": "o‘zakdagi nurning o‘qqa nisbatan eng katta burchagi β = 90° − φ₀ — tola uchidagi sinish hisobga olinmagan",
            "C": "shisha–havo chegarasining chegaraviy burchagi arcsin(1/1,5) — qobiq e’tiborsiz qoldirilgan",
            "D": "o‘zak–qobiq chegaraviy burchagining o‘zi (normalga nisbatan), o‘qqa nisbatan emas"},
      rasm=ch(sv(470, 200,
                 R(110, 40, 340, 120, fill="#F3F4FA"), R(110, 70, 340, 60, fill=ICH),
                 nur((40, 140), (110, 100), (180, 70), (250, 130), (320, 70)), nur((320, 70), (390, 130), (450, 78), uchlar=False),
                 nuqtali(30, 100, 110, 100), yoy(110, 100, 34, 150, 180, nom="α", nr=48),
                 T(400, 32, "qobiq, n₂ = 1,4", fs=14), T(450, 182, "o‘zak, n₁ = 1,5", fs=14, anc="end"),
                 T(50, 182, "havo", fs=14))))

# ------------------------------------------------------------------ 7 — tahrirlandi (adashtiruvchilar)
_b7 = math.asin(math.sin(math.radians(60)) / 1.5); _d7 = (math.sin(math.radians(60)), math.cos(math.radians(60)))
_P7 = (170, 90); _Q7 = (170 + 80 * math.tan(_b7), 170); _E7 = (_Q7[0] + 60 * _d7[0], _Q7[1] + 60 * _d7[1])
_x7 = 80 * 1.5374 / 3; _F7 = (_E7[0] + _x7 * 0.5, _E7[1] - _x7 * 0.866)
B.asl(7, "tahrirlandi", 4, "fzi_124", ["K1", "K3", "K2"], asl_daraja=4,
      sabab="Asl A (0,866 sm) va D (3 sm) variantlar tipik xatodan kelib chiqmaydi. Ular cos β ga bo‘lishni unutish (1,26 sm) va siljishni plastinka sirti bo‘ylab o‘lchash (3,07 sm) xatolariga almashtirildi; B (1,38 sm) — d·tg(α − β) xatosi sifatida saqlandi.",
      fizik="Model to‘g‘ri: chiqqan nur tushgan nurga parallel; siljish — parallel nurlar orasidagi perpendikulyar masofa.",
      mat=f"{TO}: 1,54 sm; ikkinchi usul — x = d(tg α − tg β)·cos α.",
      var={"A": "1,26 sm", "D": "3,07 sm"},
      t2="3*(tan(radians(60))-tan(asin(sin(radians(60))/1.5)))*cos(radians(60))",
      y=Y("Plastinka qalinligi d = 3 sm, n = 1,5, tushish burchagi α = 60°.",
          "Chiqqan nurning surilishi x.",
          "Nur plastinkaning ikkala parallel sirtida sinadi; chiqqan nur tushgan nurga parallel, lekin yon tomonga suriladi.",
          "sin α = n sin β; plastinkadagi yo‘l l = d/cos β; x = l·sin(α − β) = d·sin(α − β)/cos β.",
          "sin β = 0,866/1,5 ≈ 0,577, β ≈ 35,3°, cos β ≈ 0,816. l ≈ 3,67 sm; x = 3,67·sin 24,7° ≈ 1,54 sm. Tekshirish: sirt bo‘ylab siljish 3(tg 60° − tg 35,3°) ≈ 3,07 sm, uni cos 60° ga ko‘paytirsak 1,54 sm.",
          "Surilish — parallel nurlar orasidagi perpendikulyar masofa; sirt bo‘ylab o‘lchangan kesma undan 1/cos α marta uzun."),
      xato={"A": "plastinkadagi yo‘lni d deb olish, ya’ni cos β ga bo‘lishni unutish: d·sin(α − β)",
            "B": "x = d·tg(α − β) — uchburchak tomonlarini adashtirish",
            "D": "siljishni plastinka sirti bo‘ylab o‘lchash: d(tg α − tg β) — perpendikulyar masofa emas"},
      rasm=ch(sv(460, 240,
                 R(40, 90, 400, 80, fill=ICH), nuqtali(170, 30, 170, 225),
                 nur((_P7[0] - 115 * _d7[0], _P7[1] - 115 * _d7[1]), _P7, _Q7, (_Q7[0] + 115 * _d7[0], _Q7[1] + 115 * _d7[1])),
                 L(_P7[0], _P7[1], _P7[0] + 165 * _d7[0], _P7[1] + 165 * _d7[1], rang=NUR, w=1.3, dash="6 4"),
                 yoy(170, 90, 34, 90, 150, nom="60°", nr=50),
                 olcham(_E7[0], _E7[1], _F7[0], _F7[1], "x", d=(14, 16)),
                 olcham(420, 90, 420, 170, "3 sm", d=(-26, 4)), T(80, 140, "n = 1,5", fs=14, anc="start"))))

# ------------------------------------------------------------------ 8 — murakkablashtirildi
B.asl(8, "murakkablashtirildi", 5, "fzi_128", ["K3", "K7", "K8"], asl_daraja=2,
      sabab="Asl savol bitta linza formulasi (2-daraja). Endi bosh optik o‘q bo‘ylab yotgan tayoqchaning tasviri so‘raladi: har bir uchi uchun formulani alohida qo‘llash va bo‘ylama kattalashtirish ko‘ndalangidan farqini sezish kerak.",
      fizik="Asl kalit to‘g‘ri edi (90 sm). Yangi model: tayoqcha uchlari — ikki alohida nuqtaviy buyum; bo‘ylama kattalashtirish ≈ Γ₁Γ₂, ko‘ndalang Γ ga teng emas.",
      mat="Yangi javob 13,3 sm — ikki usulda: f₁ − f₂ va Γ₁·Γ₂·l.",
      savol=("Fokus masofasi 20 sm bo‘lgan yig‘uvchi linzaning bosh optik o‘qi bo‘ylab uzunligi 5 sm bo‘lgan ingichka tayoqcha yotibdi; "
             "uning linzaga yaqin uchi linzadan 30 sm, uzoq uchi 35 sm masofada. Tayoqcha tasvirining uzunligini toping."),
      ifoda="1/(1/20-1/30)-1/(1/20-1/35)", birlik="sm",
      xatolar=[("2*5", "tayoqcha uzunligini ko‘ndalang kattalashtirish Γ = f/d = 2 ga ko‘paytirish"),
               ("2**2*5", "bo‘ylama kattalashtirishni yaqin uchdagi Γ² deb olish — Γ uzunlik bo‘ylab o‘zgarishini unutish"),
               ("5", "tasvir uzunligi buyum uzunligiga teng deb, yassi ko‘zgu bilan adashtirish")],
      t2="(60/30)*(1/(1/20-1/35)/35)*5",
      y=Y("F = 20 sm, tayoqcha uchlari d₁ = 30 sm va d₂ = 35 sm da, l = 5 sm.",
          "Tasvir uzunligi l′.",
          "Tayoqcha o‘q bo‘ylab yotgani uchun uning har bir nuqtasi o‘q ustida tasvirlanadi. Ikki uchining tasviri alohida topiladi; ko‘ndalang kattalashtirish bu yerda yaramaydi, chunki kattalashtirish masofaga bog‘liq.",
          "1/d + 1/f = 1/F ⇒ f = dF/(d − F); l′ = f₁ − f₂.",
          "f₁ = 30·20/10 = 60 sm, f₂ = 35·20/15 ≈ 46,7 sm. l′ = 60 − 46,7 ≈ 13,3 sm. Tasvir teskari joylashgan: yaqin uchning tasviri linzadan uzoqroqda. Tekshirish: Γ₁Γ₂l = 2·1,333·5 ≈ 13,3 sm.",
          "Bo‘ylama kattalashtirish ko‘ndalang kattalashtirishning kvadratiga yaqin, lekin cheklangan uzunlikda aniq qiymat — Γ₁Γ₂. Shu sababli o‘q bo‘ylab cho‘zilgan buyumlar tasviri «cho‘ziladi» yoki «siqiladi»."),
      rasm=ch(sv(470, 200,
                 L(20, 100, 450, 100, w=1.3, rang=KUL), linza(330, 100, 70),
                 fokus(250, 100, "F"), fokus(410, 100, "F"),
                 L(190, 100, 210, 100, rang=VK, w=6), T(200, 88, "l = 5 sm", fs=13),
                 olcham(210, 150, 330, 150, "30 sm", d=(0, -6)), olcham(190, 185, 330, 185, "35 sm", d=(0, -6)),
                 nuqtali(190, 104, 190, 185), nuqtali(210, 104, 210, 150), T(340, 30, "F = 20 sm", fs=14, anc="start"))))

# ------------------------------------------------------------------ 9 — murakkablashtirildi
B.asl(9, "murakkablashtirildi", 4, "fzi_128", ["K5", "K3", "K7"], asl_daraja=3,
      integ="Linza formulasi + fokus masofasini o‘lchash tajribasi (Bessel usuli)",
      sabab="Asl savol (√(L² − 4LF) formulasiga qo‘yish) — 3-daraja. Teskari masala — tajribadagi ikki holat orasidagi masofadan fokus masofasini aniqlash — Bessel usulining mohiyatini va tasvirlarning qaytuvchanligini tushunishni talab qiladi.",
      fizik="Asl kalit to‘g‘ri edi (40 sm). Yangi model: nurlarning qaytuvchanligi — ikki holatda d va f o‘rin almashadi: d₁ = (L − l)/2, f₁ = (L + l)/2.",
      mat="Yangi javob 20 sm — ikki usulda: (L² − l²)/(4L) va d₁f₁/(d₁ + f₁).",
      savol=("Fokus masofasini o‘lchash tajribasida buyum va ekran orasidagi masofa 90 sm qilib mahkamlandi. Yig‘uvchi linzani ular "
             "orasida siljitib, ekranda aniq tasvir hosil bo‘ladigan ikki holat topildi; bu holatlar orasidagi masofa 30 sm. "
             "Linzaning fokus masofasini toping."),
      ifoda="(90**2-30**2)/(4*90)", birlik="sm",
      xatolar=[("(90-30)**2/(4*90)", "L² − l² o‘rniga (L − l)² yozish — algebraik xato"),
               ("90/4", "F = L/4 — bu buyum va tasvir orasidagi eng kichik masofa sharti, ikki holat mavjud bo‘lganda yaramaydi"),
               ("(90-30)/2", "birinchi holatdagi buyum masofasini fokus masofasi deb olish")],
      t2="30*60/(30+60)",
      y=Y("Buyum–ekran masofasi L = 90 sm; aniq tasvir beruvchi ikki holat orasi l = 30 sm.",
          "Linzaning fokus masofasi F.",
          "Linza formulasi d va f ga nisbatan simmetrik: agar d₁, f₁ juftligi aniq tasvir bersa, d₂ = f₁, f₂ = d₁ juftligi ham beradi. Shuning uchun ikki holat buyum va ekran o‘rtasiga nisbatan simmetrik.",
          "d + f = L; f − d = l; 1/d + 1/f = 1/F ⇒ F = (L² − l²)/(4L).",
          "d₁ = (90 − 30)/2 = 30 sm, f₁ = (90 + 30)/2 = 60 sm. F = d₁f₁/(d₁ + f₁) = 1 800/90 = 20 sm. Formula bilan: (8 100 − 900)/360 = 20 sm.",
          "Bessel usulining afzalligi — linzaning qalinligi va uning optik markazi aniq qayerdaligi natijaga deyarli ta’sir qilmaydi, chunki faqat ikki holat orasidagi siljish o‘lchanadi."),
      rasm=ch(sv(470, 210,
                 L(30, 100, 440, 100, w=1.3, rang=KUL), buyum(40, 100, 40, rang=VK), T(40, 128, "buyum", fs=13),
                 R(436, 40, 8, 120, fill=ICH), T(440, 180, "ekran", fs=13, anc="end"),
                 linza(175, 100, 55), linza_d(310, 100, 55), T(175, 30, "1", fs=14, b=True), T(310, 30, "2", fs=14, b=True),
                 olcham(175, 172, 310, 172, "l = 30 sm", d=(0, -6)), olcham(40, 200, 440, 200, "L = 90 sm", d=(0, -6)),
                 nuqtali(175, 157, 175, 178), nuqtali(310, 157, 310, 178))))

# ------------------------------------------------------------------ 10 — murakkablashtirildi
B.asl(10, "murakkablashtirildi", 5, "fzi_128", ["K3", "K6", "K7"], asl_daraja=2,
      integ="Sochuvchi linza (fzi_127) + ikki linzali optik tizim",
      sabab="Asl savol bitta formula (sochuvchi linza, 2-daraja). Endi sochuvchi va yig‘uvchi linzadan iborat tizim: birinchi linzaning mavhum tasviri ikkinchisi uchun buyum vazifasini bajaradi.",
      fizik="Asl kalit to‘g‘ri edi (10 sm, mavhum). Yangi model: ketma-ket tasvirlash; L₁ tasviri buyum tomonida, L₂ dan 30 sm uzoqda.",
      mat="Yangi javob 60 sm — ikki usulda: linza formulasi va f = dF/(d − F).",
      savol=("Fokus masofasi 20 sm bo‘lgan sochuvchi linzadan 20 sm uzoqlikda buyum turibdi. Sochuvchi linzadan keyin, undan 20 sm "
             "masofada, fokus masofasi 20 sm bo‘lgan yig‘uvchi linza joylashgan (linzalar o‘qdosh). Tizim beradigan oxirgi tasvir "
             "yig‘uvchi linzadan qanday masofada hosil bo‘ladi?"),
      ifoda="1/(1/20-1/(20+1/(1/20+1/20)))", birlik="sm",
      xatolar=[("1/(1/20-1/40)", "sochuvchi linzani e’tiborsiz qoldirib, buyumni yig‘uvchi linzadan 40 sm da deb olish"),
               ("20", "sochuvchi linzani ham yig‘uvchi deb hisoblash: buyum fokusda, nurlar parallel chiqib, F₂ da yig‘iladi"),
               ("1/(1/20+1/30)", "yig‘uvchi linza uchun formulada ishorani adashtirish: 1/f = 1/F + 1/d")],
      t2="20*30/(30-20)",
      y=Y("Sochuvchi linza F₁ = −20 sm, buyum d₁ = 20 sm da; yig‘uvchi linza F₂ = 20 sm, linzalar orasi a = 20 sm.",
          "Oxirgi tasvirning yig‘uvchi linzadan masofasi f₂.",
          "Tizimda tasvir ketma-ket quriladi: birinchi linzaning tasviri ikkinchi linza uchun buyum bo‘ladi. Sochuvchi linza buyum tomonida mavhum tasvir beradi.",
          "1/d₁ − 1/|f₁| = −1/|F₁|; d₂ = a + |f₁|; 1/d₂ + 1/f₂ = 1/F₂.",
          "1/|f₁| = 1/20 + 1/20 ⇒ |f₁| = 10 sm (buyum tomonida, mavhum). Bu tasvir yig‘uvchi linzadan d₂ = 20 + 10 = 30 sm da. f₂ = d₂F₂/(d₂ − F₂) = 30·20/10 = 60 sm — haqiqiy tasvir.",
          "Har bir bosqichda tasvir qaysi tomonda ekanini chizmada belgilab boring: mavhum tasvirning masofasi linzalar orasidagi masofaga qo‘shiladi, haqiqiysi esa ayiriladi."),
      rasm=ch(sv(470, 190,
                 L(20, 100, 450, 100, w=1.3, rang=KUL), buyum(80, 100, 36, rang=VK),
                 linza(180, 100, 60, yiguvchi=False), linza(280, 100, 60),
                 T(180, 24, "F₁ = −20 sm", fs=13), T(290, 24, "F₂ = 20 sm", fs=13, anc="start"),
                 olcham(80, 180, 180, 180, "20 sm", d=(0, -6)), olcham(180, 180, 280, 180, "20 sm", d=(0, -6)),
                 nuqtali(80, 104, 80, 186), nuqtali(180, 164, 180, 186), nuqtali(280, 164, 280, 186))))

# ------------------------------------------------------------------ 11 — murakkablashtirildi
B.asl(11, "murakkablashtirildi", 5, "fzi_127", ["K1", "K6", "K7", "K8"], asl_daraja=2,
      integ="Linzalar tizimining optik kuchi + linza optik kuchining muhitga bog‘liqligi",
      sabab="Asl savol (optik kuchlarni qo‘shish) — 2-daraja. Endi tizim suvga tushiriladi: har bir linzaning optik kuchi (n/n_m − 1) ga proporsional ravishda o‘zgaradi; ikki qonun birlashadi.",
      fizik="Asl kalit to‘g‘ri edi (50 sm). Yangi model: yupqa linza uchun 1/F = (n/n_m − 1)(1/R₁ + 1/R₂); egriliklar o‘zgarmaydi, demak ikkala linzaning optik kuchi bir xil k = (n/n_m − 1)/(n − 1) marta kamayadi.",
      mat="Yangi javob 200 sm — ikki usulda: optik kuchlar orqali va fokus masofasini k ga bo‘lish orqali.",
      savol=("Shishadan (n = 1,5) yasalgan, havodagi optik kuchlari +5 dptr va −3 dptr bo‘lgan ikki yupqa linza bir-biriga zich "
             "taqab qo‘yilgan. Tizim butunlay suvga (n = 4/3) tushirildi. Suvdagi tizimning fokus masofasini toping."),
      ifoda="100/((1.5/(4/3)-1)/(1.5-1)*(5-3))", birlik="sm",
      xatolar=[("100/(5-3)", "muhitning ta’sirini hisobga olmaslik — havodagi fokus masofasi"),
               ("100/(5-3)*4/3", "havodagi fokus masofasini suvning sindirish ko‘rsatkichiga ko‘paytirish"),
               ("100/((1.5-4/3)/(1.5-1)*(5-3))", "n/n_m − 1 o‘rniga n − n_m ni olish")],
      t2="100*(1.5-1)/(1.5/(4/3)-1)/2",
      y=Y("Havoda D₁ = +5 dptr, D₂ = −3 dptr; shisha n = 1,5; suv n_m = 4/3; linzalar zich taqalgan.",
          "Suvdagi tizimning fokus masofasi F_s.",
          "Zich taqalgan yupqa linzalarning optik kuchlari qo‘shiladi. Linzaning sindiruvchi kuchi shisha va muhit ko‘rsatkichlarining nisbatiga bog‘liq: suvda shisha nurni kamroq sindiradi.",
          "1/F = (n/n_m − 1)(1/R₁ + 1/R₂); D_s = D_h·(n/n_m − 1)/(n − 1); D = D₁ + D₂.",
          "Havoda D = 5 − 3 = 2 dptr. k = (1,5/1,333 − 1)/(1,5 − 1) = 0,125/0,5 = 0,25. Suvda D_s = 0,25·2 = 0,5 dptr ⇒ F_s = 1/0,5 = 2 m = 200 sm.",
          "Suvda ko‘z yaxshi ko‘rmasligining sababi ham shu: shox parda va suvning sindirish ko‘rsatkichlari yaqin, ko‘zning optik kuchi keskin kamayadi. Linza ko‘rsatkichi muhitnikidan kichik bo‘lsa, yig‘uvchi linza sochuvchiga aylanadi."),
      rasm=ch(sv(460, 210,
                 idish(70, 30, 320, 160, suv_h=145, fill=SQ), L(40, 115, 420, 115, w=1.3, rang=KUL),
                 linza(222, 115, 55), linza(240, 115, 55, yiguvchi=False),
                 T(200, 70, "+5 dptr", fs=13, anc="end"), T(262, 70, "−3 dptr", fs=13, anc="start"),
                 T(330, 170, "suv, n = 4/3", fs=14), T(231, 20, "shisha: n = 1,5", fs=13))))

# ------------------------------------------------------------------ 12 — murakkablashtirildi
B.asl(12, "murakkablashtirildi", 5, "fzi_129", ["K3", "K6", "K8"], asl_daraja=2,
      integ="Ko‘z optikasi + linza formulasi (fzi_128)",
      sabab="Asl savol (D = −1/uzoq nuqta) — 2-daraja. Endi ko‘zoynak taqilgandan keyin aniq ko‘rishning yaqin chegarasi qanday siljishi so‘raladi: ko‘zoynak optik kuchini topish va mavhum tasvirni yaqin nuqtaga joylashtirish talab etiladi.",
      fizik="Asl kalit to‘g‘ri edi (−2,5 dptr). Yangi model: ko‘zoynak ko‘zga zich; u buyumning mavhum tasvirini ko‘zning yaqin va uzoq nuqtalari oralig‘iga keltirishi kerak.",
      mat="Yangi javob 17,1 sm — ikki usulda: 1/d = 1/12 − 1/40 va d = 12·40/(40 − 12).",
      savol=("Yaqindan ko‘ruvchi odam ko‘zoynaksiz faqat 12 sm dan 40 sm gacha masofadagi narsalarni aniq ko‘radi. U uzoqdagi "
             "narsalarni zo‘riqmasdan aniq ko‘rishi uchun mo‘ljallangan ko‘zoynak taqib oldi. Endi u eng kamida qanday masofadagi "
             "narsalarni aniq ko‘ra oladi? Ko‘zoynak ko‘zga zich deb hisoblansin."),
      ifoda="1/(1/12-1/40)", birlik="sm",
      xatolar=[("12", "ko‘zoynak yaqin nuqtani o‘zgartirmaydi deb hisoblash"),
               ("1/(1/12+1/40)", "sochuvchi linza uchun formulada ishorani adashtirish: 1/d = 1/12 + 1/40"),
               ("25", "javobni eng yaxshi ko‘rish masofasiga (25 sm) teng deb olish")],
      t2="12*40/(40-12)",
      y=Y("Ko‘zning yaqin nuqtasi a = 12 sm, uzoq nuqtasi b = 40 sm; ko‘zoynak ko‘zga zich.",
          "Ko‘zoynak bilan aniq ko‘rishning eng kichik masofasi d.",
          "Uzoqni ko‘rish uchun ko‘zoynak cheksizlikdagi buyumning mavhum tasvirini uzoq nuqtada beradi — bu sochuvchi linza, F = −b. Yaqin chegarada esa buyum tasviri ko‘zning yaqin nuqtasiga tushishi kerak.",
          "D = −1/b; 1/d − 1/a = D (tasvir mavhum, buyum tomonida).",
          "D = −1/0,4 = −2,5 dptr. 1/d = 1/a − 1/b = 1/12 − 1/40 = 7/120 ⇒ d = 120/7 ≈ 17,1 sm.",
          "Ko‘zoynak aniq ko‘rish oralig‘ini butunlay siljitadi: uzoq chegara cheksizlikka ketadi, yaqin chegara esa 12 sm dan 17,1 sm ga uzoqlashadi. Shuning uchun kuchli miopiyada o‘qish uchun alohida ko‘zoynak tavsiya etiladi."),
      rasm=ch(sv(470, 190,
                 C(410, 95, 32, fill="#fff"), P("M396 72 Q386 95 396 118", rang=U1, w=2), C(392, 95, 5, fill=S, w=0),
                 L(20, 95, 380, 95, w=1.3, rang=KUL), linza(360, 95, 40, yiguvchi=False),
                 T(410, 150, "ko‘z", fs=13), T(350, 38, "ko‘zoynak", fs=13, anc="end"),
                 olcham(234, 160, 380, 160, "12 sm", d=(0, -6)), olcham(40, 182, 380, 182, "40 sm", d=(0, -6)),
                 nuqtali(234, 99, 234, 166), nuqtali(40, 99, 40, 188),
                 T(234, 85, "yaqin nuqta", fs=12), T(40, 85, "uzoq nuqta", fs=12, anc="start"))))

# ------------------------------------------------------------------ 13 — murakkablashtirildi
B.asl(13, "murakkablashtirildi", 5, "fzi_137", ["K1", "K6", "K7", "K8"], asl_daraja=2,
      integ="Rentgen nurlanishining qisqa to‘lqinli chegarasi + relyativistik kinetik energiya (fzi_134)",
      sabab="Asl savol bitta formula (λ_min = hc/eU), 2-daraja. Endi spektr chegarasidan elektronlarning anodga urilish tezligi so‘raladi: 50 keV da klassik formula 7 % xato beradi — relyativistik formulani qo‘llash zarurligini sezish kerak.",
      fizik="Asl kalit to‘g‘ri edi (24,9 pm). Yangi model: eU = E_k = (γ − 1)mc²; λ_min = hc/E_k.",
      mat="Yangi javob 0,413c — ikki usulda: γ orqali va β = pc/E orqali.",
      savol=("Rentgen trubkasi nurlanishining qisqa to‘lqinli chegarasi 24,8 pm. Elektronlar anodga qanday tezlik bilan urilmoqda? "
             "Javobni yorug‘lik tezligi ulushlarida bering. Elektronning tinchlikdagi energiyasi 511 keV, hc = 1 240 eV·nm."),
      ifoda="sqrt(1-1/(1+1240/0.0248/511e3)**2)", yoz=lambda x: f(x) + "c",
      xatolar=[("sqrt(2*1240/0.0248/511e3)", "klassik formula mv²/2 = eU — 50 keV da relyativistik tuzatish sezilarli"),
               ("sqrt(1240/0.0248/511e3)", "klassik formulada ham 2 ni unutish: v² = eU/m"),
               ("1240/0.0248/511e3", "E_k/(mc²) = γ − 1 nisbatini tezlik ulushi deb olish")],
      t2="sqrt(50**2+2*50*511)/(50+511)",
      y=Y("λ_min = 24,8 pm = 0,0248 nm; mc² = 511 keV; hc = 1 240 eV·nm.",
          "Elektronlarning anod oldidagi tezligi v/c.",
          "Eng qisqa to‘lqinli foton elektron butun kinetik energiyasini bitta kvantga berganda hosil bo‘ladi. Elektron energiyasi tinchlikdagi energiyasining ~10 % ini tashkil etadi — relyativistik formula kerak.",
          "E_k = hc/λ_min = eU; γ = 1 + E_k/(mc²); v/c = √(1 − 1/γ²).",
          "E_k = 1 240/0,0248 = 50 000 eV = 50 keV. γ = 1 + 50/511 ≈ 1,0978. v/c = √(1 − 1/1,0978²) ≈ 0,413. Tekshirish: pc = √(E_k² + 2E_k·mc²) ≈ 231,5 keV, β = pc/E = 231,5/561 ≈ 0,413.",
          "Klassik formula E_k ≪ mc² bo‘lgandagina yaroqli. Bu yerda u 0,442c beradi — farq 7 %. Chegara anod materialiga bog‘liq emas, faqat kuchlanishga bog‘liq."),
      rasm=ch(sv(470, 220,
                 ellips(235, 95, 190, 62, fill="#F7F8FC"),
                 L(80, 75, 80, 115, w=3), P("M80 80 L92 86 L80 92 L92 98 L80 104 L92 110", w=1.5),
                 PG([(380, 60), (395, 60), (395, 130), (360, 130)], fill=ICH),
                 vek(110, 95, 340, 95, rang=VK, matn="e", dy=-10), T(80, 178, "katod", fs=13), T(432, 100, "anod", fs=13, anc="start"),
                 tolqin(360, 128, 330, 205), tolqin(375, 130, 375, 208),
                 T(325, 212, "rentgen nurlari", fs=13, anc="end"),
                 L(80, 75, 80, 20), L(80, 20, 200, 20), L(240, 20, 395, 20), L(395, 20, 395, 60),
                 T(220, 26, "U", fs=15, b=True), T(185, 14, "−", fs=16), T(260, 14, "+", fs=16))))

# ------------------------------------------------------------------ 14 — murakkablashtirildi
B.asl(14, "murakkablashtirildi", 5, "fzi_129", ["K3", "K7", "K6"], asl_daraja=2,
      integ="Mikroskop + linza formulasi (fzi_128)",
      sabab="Asl savol tayyor formula Γ = δD/(F₁F₂), 2-daraja. Endi mikroskop qanday ishlashi so‘raladi: oraliq tasvir okulyar fokusida bo‘lishi uchun buyum obyektiv fokusidan qancha uzoqda turishi kerak — bu juda kichik masofa ekanini his qilish muhim.",
      fizik="Asl kalit to‘g‘ri edi (400 marta). Yangi model: ko‘z akkomodatsiyasiz kuzatadi ⇒ okulyardan nurlar parallel chiqadi ⇒ oraliq tasvir F₂ da, ya’ni obyektivning orqa fokusidan δ masofada.",
      mat="Yangi javob 0,1 mm — ikki usulda: Nyuton formulasi x·x′ = F₁² va linza formulasidan d − F₁.",
      savol=("Mikroskop obyektivining fokus masofasi 4 mm, okulyarniki 25 mm, tubus uzunligi (obyektivning orqa fokusi bilan okulyarning "
             "old fokusi orasidagi masofa) 16 sm. Kuzatuvchi ko‘zi akkomodatsiyasiz (cheksizlikka moslangan) holda aniq tasvirni ko‘rishi uchun "
             "buyum obyektivning old fokusidan qanday masofada turishi kerak?"),
      ifoda="4**2/160", birlik="mm",
      xatolar=[("4*25/160", "Nyuton formulasida F₁² o‘rniga F₁F₂ ni olish"),
               ("25**2/160", "okulyarning fokus masofasini obyektiv uchun ishlatish"),
               ("0", "buyum aynan obyektiv fokusida turadi deb hisoblash — u holda oraliq tasvir cheksizlikda bo‘ladi")],
      t2="1/(1/4-1/(4+160))-4",
      y=Y("F₁ = 4 mm, F₂ = 25 mm, δ = 160 mm; yakuniy tasvir cheksizlikda.",
          "Buyumning obyektiv old fokusidan masofasi x.",
          "Obyektiv buyumning kattalashgan haqiqiy oraliq tasvirini beradi; okulyar lupa vazifasini bajaradi. Ko‘z akkomodatsiyasiz ko‘rishi uchun okulyardan nurlar parallel chiqishi, ya’ni oraliq tasvir okulyarning fokusida bo‘lishi kerak.",
          "Oraliq tasvir obyektivdan f₁ = F₁ + δ masofada; 1/d + 1/f₁ = 1/F₁; x = d − F₁ (Nyuton formulasi: x·δ = F₁²).",
          "f₁ = 4 + 160 = 164 mm; d = F₁f₁/(f₁ − F₁) = 4·164/160 = 4,1 mm ⇒ x = 0,1 mm. Nyuton formulasi bilan: x = F₁²/δ = 16/160 = 0,1 mm.",
          "Buyum fokusdan atigi 0,1 mm uzoqda — mikroskopni fokuslash vinti juda nozik bo‘lishining sababi shu. Bu holatda kattalashtirish Γ = δD/(F₁F₂) = 400 marta."),
      rasm=ch(sv(470, 200,
                 L(20, 100, 450, 100, w=1.3, rang=KUL), linza(110, 100, 34), linza(380, 100, 50),
                 fokus(90, 100, "F₁"), fokus(130, 100, "F₁"), fokus(330, 100, "F₂"),
                 buyum(76, 100, 18, rang=VK), olcham(130, 160, 330, 160, "δ = 16 sm", d=(0, -6)),
                 nuqtali(130, 104, 130, 166), nuqtali(330, 104, 330, 166),
                 T(110, 50, "obyektiv", fs=13), T(110, 35, "F₁ = 4 mm", fs=13), T(380, 32, "okulyar, F₂ = 25 mm", fs=13),
                 T(60, 140, "x = ?", fs=14), koz(438, 100))))

# ------------------------------------------------------------------ 15 — murakkablashtirildi
B.asl(15, "murakkablashtirildi", 5, "fzi_130", ["K1", "K6", "K7"], asl_daraja=2,
      integ="Interferensiya + yorug‘likning moddadagi tarqalishi (optik yo‘l uzunligi)",
      sabab="Asl savol bitta formula (Δx = λL/d), 2-daraja. Endi tirqishlardan biri yupqa plastinka bilan to‘silganda manzara siljishi so‘raladi: optik yo‘l farqi tushunchasi va polosalar kengligini birlashtirish kerak.",
      fizik="Asl kalit to‘g‘ri edi (2 mm). Yangi model: plastinka qo‘shimcha optik yo‘l farqi (n − 1)t yaratadi; manzara polosa kengligini saqlagan holda N = (n − 1)t/λ polosaga siljiydi.",
      mat="Yangi javob 12 mm — ikki usulda: (n − 1)tL/d va N·Δx.",
      savol=("Yung tajribasida tirqishlar orasidagi masofa 0,5 mm, ekrangacha masofa 2 m, yorug‘lik to‘lqin uzunligi 500 nm. Tirqishlardan biri "
             "qalinligi 6 μm, sindirish ko‘rsatkichi 1,5 bo‘lgan yupqa shaffof plastinka bilan to‘sildi. Ekrandagi markaziy (nolinchi) "
             "maksimum qancha masofaga siljiydi?"),
      ifoda="(1.5-1)*6e-6*2/0.5e-3*1000", birlik="mm",
      xatolar=[("1.5*6e-6*2/0.5e-3*1000", "qo‘shimcha optik yo‘lni (n − 1)t o‘rniga nt deb olish — plastinka egallagan havo qatlamini ayirmaslik"),
               ("6e-6*2/0.5e-3*1000", "optik yo‘l farqini plastinkaning geometrik qalinligiga teng deb olish"),
               ("(1.5-1)*6e-6/500e-9", "siljigan polosalar soni N = 6 ni millimetrdagi masofa deb yozish")],
      t2="(1.5-1)*6e-6/500e-9*(500e-9*2/0.5e-3)*1000",
      y=Y("d = 0,5 mm, L = 2 m, λ = 500 nm; plastinka t = 6 μm, n = 1,5.",
          "Markaziy maksimumning siljishi Δy.",
          "Markaziy maksimum ikki tirqishdan keluvchi nurlarning optik yo‘llari teng bo‘lgan nuqtada. Plastinka bir nurning optik yo‘lini (n − 1)t ga uzaytiradi, shuning uchun teng yo‘l nuqtasi plastinka tomonga siljiydi; polosalar kengligi o‘zgarmaydi.",
          "Yo‘l farqi δ = d·y/L; markaziy maksimum: d·y/L = (n − 1)t; Δx = λL/d.",
          "Δy = (n − 1)tL/d = 0,5·6·10⁻⁶·2/5·10⁻⁴ = 1,2·10⁻² m = 12 mm. Tekshirish: N = (n − 1)t/λ = 3·10⁻⁶/5·10⁻⁷ = 6 polosa, Δx = 2 mm, 6·2 = 12 mm.",
          "Manzara plastinka qo‘yilgan tirqish tomonga siljiydi. Bu usul bilan juda yupqa plyonkalar qalinligi yoki gazlarning sindirish ko‘rsatkichi o‘lchanadi (interferometrlar)."),
      rasm=ch(sv(470, 220,
                 R(100, 20, 10, 70, fill=S, sw=0), R(100, 100, 10, 20, fill=S, sw=0), R(100, 130, 10, 70, fill=S, sw=0),
                 R(112, 82, 9, 26, fill=ICH, rang=U1, sw=1.5), T(128, 72, "t = 6 μm, n = 1,5", fs=13, anc="start"),
                 *[nur((30, y), (98, y), uchlar=True) for y in (60, 160)],
                 T(30, 45, "λ = 500 nm", fs=13, anc="start"),
                 R(430, 20, 8, 180, fill=ICH), T(420, 214, "ekran", fs=13, anc="end"),
                 L(105, 95, 430, 110, rang=NUR, w=1.2, dash="5 4"), L(105, 125, 430, 110, rang=NUR, w=1.2, dash="5 4"),
                 olcham(85, 95, 85, 125, "d", d=(-12, 4)), olcham(110, 200, 430, 200, "L = 2 m", d=(0, -6)),
                 nuqta(434, 110, "0", (18, 5)))))

# ------------------------------------------------------------------ 16 — saqlandi
B.asl(16, "saqlandi", 4, "fzi_130", ["K1", "K3", "K8"], asl_daraja=4, t2="532/1.33/4",
      fizik="Model to‘g‘ri: havo–parda chegarasida qaytishda yarim to‘lqin yo‘qoladi, parda–havo chegarasida yo‘qolmaydi; maksimum sharti 2nd = (k − ½)λ.",
      mat=f"{TO}: 100 nm; ikkinchi usul — parda ichidagi to‘lqin uzunligining choragi: (532/1,33)/4.",
      y=Y("Sovun pardasi n = 1,33, havoda; tik tushgan yorug‘lik λ = 532 nm qaytgan nurda eng kuchli.",
          "Pardaning eng kichik qalinligi d.",
          "Pardaning ikki sirtidan qaytgan to‘lqinlar interferensiyalanadi. Yuqori sirtda (optik zichroq muhitdan qaytish) faza π ga o‘zgaradi — bu qo‘shimcha λ/2 yo‘l farqiga teng.",
          "Δ = 2nd + λ/2 = kλ ⇒ d = (2k − 1)λ/(4n).",
          "k = 1: d = λ/(4n) = 532/(4·1,33) = 100 nm. Tekshirish: parda ichidagi to‘lqin uzunligi 532/1,33 = 400 nm, uning choragi 100 nm.",
          "Qaytgan nurda maksimum uchun «chorak to‘lqin» qalinlik kerak; yarim to‘lqin yo‘qotishni unutish maksimum va minimum shartlarini almashtirib yuboradi."),
      xato={"B": "sindirish ko‘rsatkichiga bo‘lishni unutish: λ/4 — parda ichida to‘lqin qisqarishi hisobga olinmagan",
            "C": "yarim to‘lqin yo‘qotishni hisobga olmaslik: d = λ/(2n) — bu qaytgan nurdagi minimum sharti",
            "D": "parda ichidagi to‘lqin uzunligini (λ/n) qalinlik deb olish"},
      rasm=ch(sv(460, 210,
                 R(30, 100, 400, 40, fill=ICH), T(410, 126, "n = 1,33", fs=14, anc="end"),
                 nur((120, 25), (160, 100)), nur((160, 100), (200, 25)), nur((160, 100), (180, 140), (220, 100), (260, 25)),
                 nuqtali(160, 30, 160, 100), T(108, 22, "λ = 532 nm", fs=13, anc="end"), T(208, 22, "1", fs=14, b=True),
                 T(268, 22, "2", fs=14, b=True), olcham(60, 100, 60, 140, "d", d=(14, 4)),
                 T(330, 80, "havo", fs=14), T(330, 175, "havo", fs=14))))

# ------------------------------------------------------------------ 17 — murakkablashtirildi
B.asl(17, "murakkablashtirildi", 5, "fzi_131", ["K1", "K7", "K8"], asl_daraja=3,
      sabab="Asl savol (k_max = [d/λ], N = 2k + 1) — 3-daraja algoritm. Teskari masala — kuzatilgan maksimumlar sonidan to‘lqin uzunligi oralig‘ini tiklash — tengsizlik bilan ishlash va φ = 90° dagi maksimum ko‘rinmasligini hisobga olishni talab qiladi.",
      fizik="Asl kalit to‘g‘ri edi (7 ta). Yangi model: 2k_max + 1 = 7 ⇒ k_max = 3 ⇒ 3λ < d ≤ 4λ (4-tartib φ = 90° da bo‘lsa ham ko‘rinmaydi).",
      mat="Chegaralar Python bilan: d/4 = 500 nm, d/3 ≈ 666,7 nm.",
      savol=("Har millimetrida 500 ta shtrix bo‘lgan difraksion panjaraga monoxromatik yorug‘lik tik tushmoqda. Panjara ortidagi keng ekranda "
             "jami 7 ta bosh maksimum kuzatildi. Yorug‘likning to‘lqin uzunligi qaysi oraliqda yotadi?"),
      var={"A": "250 nm ≤ λ < 286 nm", "B": "286 nm ≤ λ < 333 nm", "C": "500 nm ≤ λ < 667 nm", "D": "λ < 667 nm"}, kalit="C",
      tekshiruv="1e-3/500/3*1e9", t2="1/(3*500e3)*1e9",
      y=Y("Panjara davri d = 1/500 mm = 2 μm; bosh maksimumlar soni N = 7; yorug‘lik tik tushadi.",
          "To‘lqin uzunligi λ ning mumkin bo‘lgan oralig‘i.",
          "Bosh maksimumlar markaziy maksimumga nisbatan simmetrik: N = 2k_max + 1. Maksimum ko‘rinishi uchun sin φ < 1 bo‘lishi kerak; sin φ = 1 dagi maksimum ekranga tushmaydi.",
          "d sin φ = kλ; k_max λ < d ≤ (k_max + 1)λ.",
          "2k_max + 1 = 7 ⇒ k_max = 3. 3λ < d ⇒ λ < 2 000/3 ≈ 667 nm; 4-tartib ko‘rinmasligi uchun 4λ ≥ d ⇒ λ ≥ 500 nm. Demak 500 nm ≤ λ < 667 nm.",
          "Teskari masalada faqat yuqori chegarani yozish yetarli emas: maksimumlar soni aniq 7 bo‘lishi uchun 4-tartib ham yo‘qolishi kerak — bu quyi chegarani beradi."),
      xato={"A": "7 ta maksimumni bir tomondagilar deb, k_max = 7 olish",
            "B": "markaziy maksimumni chiqarib, qolgan 6 tasini bir tomonda deb hisoblash (k_max = 6)",
            "D": "faqat 3λ < d shartini yozib, 4-tartib yo‘qolishi kerakligini unutish"},
      rasm=ch(sv(470, 220,
                 L(120, 20, 120, 200, w=3), *[L(114, y, 120, y, w=1.2) for y in range(26, 200, 8)],
                 *[nur((30, y), (112, y)) for y in (70, 110, 150)], T(80, 210, "500 shtrix/mm", fs=13),
                 R(420, 15, 8, 190, fill=ICH),
                 *[C(415, 110 + 26 * k, 4.5, fill=NUR, rang=NUR, w=0) for k in range(-3, 4)],
                 *[L(122, 110, 412, 110 + 26 * k, rang=NUR, w=1, dash="4 4") for k in (-3, 0, 3)],
                 T(400, 214, "ekranda 7 ta maksimum", fs=13, anc="end"), T(250, 30, "λ = ?", fs=14))))

# ------------------------------------------------------------------ 18 — murakkablashtirildi
B.asl(18, "murakkablashtirildi", 5, "fzi_131", ["K3", "K2", "K8"], asl_daraja=2,
      sabab="Asl savol bitta formula (d sin φ = kλ), 2-daraja. Endi ikki chiziq orasidagi masofa ekranda so‘raladi: burchaklar katta bo‘lgani uchun kichik burchak yaqinlashuvi (sin φ ≈ tg φ) 40 % xato beradi — modelning yaroqlilik chegarasini tekshirish kerak.",
      fizik="Asl kalit to‘g‘ri edi (30°). Yangi model: ekrandagi koordinata x = L·tg φ; sin φ₁ = 0,5, sin φ₂ = 0,6.",
      mat="Yangi javob 17,3 sm — ikki usulda: tg(arcsin) va sin/cos nisbatlari (0,6/0,8 − 0,5/0,866).",
      savol=("Davri 2 μm bo‘lgan difraksion panjaraga to‘lqin uzunliklari 500 nm va 600 nm bo‘lgan ikki monoxromatik nurdan iborat yorug‘lik "
             "tik tushmoqda. Panjaradan 1 m uzoqlikdagi tekis ekranda ikkinchi tartibli spektrdagi shu ikki chiziq orasidagi masofani toping."),
      ifoda="100*(tan(asin(2*600e-9/2e-6))-tan(asin(2*500e-9/2e-6)))", birlik="sm",
      xatolar=[("100*2*100e-9/2e-6", "kichik burchaklar uchun yaqinlashuvni (x = kλL/d) katta burchaklarda qo‘llash"),
               ("100*radians(degrees(asin(0.6))-30)", "masofani yoy uzunligi L·Δφ deb hisoblash — ekran tekis"),
               ("100*(tan(asin(600e-9/2e-6))-tan(asin(500e-9/2e-6)))", "birinchi tartibli spektr uchun hisoblash")],
      t2="100*(0.6/0.8-0.5/sqrt(0.75))",
      y=Y("d = 2 μm, λ₁ = 500 nm, λ₂ = 600 nm, k = 2, ekrangacha L = 1 m.",
          "Ekrandagi chiziqlar orasidagi masofa Δx.",
          "Har bir to‘lqin uzunligi o‘z burchagi ostida maksimum beradi; tekis ekranda markazdan masofa x = L·tg φ. Burchaklar 30° atrofida — sin φ ≈ tg φ yaqinlashuvi yaramaydi.",
          "d sin φ = kλ; x = L tg φ; Δx = x₂ − x₁.",
          "sin φ₁ = 2·0,5/2 = 0,5 ⇒ tg φ₁ = 0,577; sin φ₂ = 0,6 ⇒ tg φ₂ = 0,75. Δx = 1·(0,75 − 0,577) ≈ 0,173 m = 17,3 sm. Kichik burchak formulasi 10 sm berardi.",
          "Kichik burchak yaqinlashuvi faqat φ ≲ 10° da ishonchli. Javobni har doim burchak kattaligi bilan solishtiring: bu yerda farq 40 % dan oshadi."),
      rasm=ch(sv(540, 220,
                 L(80, 20, 80, 200, w=3), *[L(74, y, 80, y, w=1.2) for y in range(26, 200, 8)],
                 *[nur((20, y), (72, y)) for y in (80, 140)], R(430, 10, 8, 200, fill=ICH),
                 L(82, 190, 430, 190, rang=KUL, w=1.2, dash="5 4"),
                 L(82, 190, 430, 70, rang=NUR, w=1.6), L(82, 190, 430, 22, rang=NUR, w=1.6),
                 nuqta(430, 70, None, rang=NUR), nuqta(430, 22, None, rang=NUR), T(446, 75, "500 nm", fs=13, anc="start", rang=NUR),
                 T(446, 27, "600 nm", fs=13, anc="start", rang=NUR), olcham(515, 22, 515, 70, "Δx", d=(-1, -30)), olcham(82, 207, 430, 207, "L = 1 m", d=(0, -6)),
                 T(90, 14, "d = 2 μm", fs=13, anc="start"), T(300, 155, "k = 2", fs=13))))

# ------------------------------------------------------------------ 19 — murakkablashtirildi
B.asl(19, "murakkablashtirildi", 5, "fzi_132", ["K1", "K7", "K8"], asl_daraja=3,
      sabab="Asl savol (ikki polyaroid, ½cos²φ) — 3-daraja. Endi nostandart vaziyat: o‘tkazmaydigan ikki polyaroid orasiga uchinchisi qo‘yilsa yorug‘lik o‘ta boshlaydi — intuitsiyaga zid natijani Malyus qonuni bilan tushuntirish kerak.",
      fizik="Asl kalit to‘g‘ri edi (12,5 %). Yangi model: har bir polyaroid oldingisidan chiqqan qutblangan yorug‘likka Malyus qonunini qo‘llaydi; P₂ va P₃ orasidagi burchak 60°.",
      mat="Yangi javob 9,38 % — ikki usulda: ½cos²30°cos²60° va ½·(3/4)·(1/4).",
      savol=("Tabiiy yorug‘lik yo‘liga o‘tkazish tekisliklari o‘zaro perpendikulyar bo‘lgan ikki polyaroid qo‘yilgan — ulardan yorug‘lik "
             "o‘tmaydi. Ular orasiga uchinchi polyaroid o‘tkazish tekisligi birinchisinikiga nisbatan 30° burilgan holda kiritildi. "
             "Endi tizimdan boshlang‘ich intensivlikning necha foizi o‘tadi? Yutilish yo‘q."),
      ifoda="100*0.5*cos(radians(30))**2*cos(radians(60))**2", birlik="%",
      xatolar=[("0", "o‘rtadagi polyaroid yorug‘likni faqat kamaytira oladi, chetdagilar baribir perpendikulyar deb hisoblash"),
               ("100*cos(radians(30))**2*cos(radians(60))**2", "birinchi polyaroid tabiiy yorug‘likning yarmini yutishini unutish"),
               ("100*0.5*cos(radians(45))**4", "o‘rtadagi polyaroidni 45° burilgan deb olish — o‘tishning eng katta qiymati")],
      t2="100*(3/4)*(1/4)/2",
      y=Y("P₁ ⟂ P₃ (orasida 90°); P₂ birinchisiga nisbatan 30° burilgan; tabiiy yorug‘lik I₀.",
          "O‘tgan intensivlik ulushi I/I₀.",
          "Birinchi polyaroid tabiiy yorug‘likning yarmini o‘tkazib, uni qutblaydi. Keyingi har bir polyaroid kelayotgan qutblangan yorug‘likning o‘z o‘tkazish tekisligiga proyeksiyasini o‘tkazadi — yangi polyaroid yangi qutblanish yo‘nalishini «yaratadi».",
          "I₁ = I₀/2; I₂ = I₁cos²30°; I₃ = I₂cos²60° (P₂ va P₃ orasida 90° − 30° = 60°).",
          "I₃ = ½·0,75·0,25·I₀ = 0,09375·I₀ ≈ 9,38 %.",
          "Ikki polyaroid orasiga uchinchisini qo‘yish yorug‘likni «yoqib yuboradi» — bu yorug‘likning ko‘ndalang to‘lqin ekanining yorqin isboti. Burchakni 45° qilsak o‘tish eng katta: 12,5 %."),
      rasm=ch(sv(470, 200,
                 *[C(x, 95, 48, fill=ICH) for x in (120, 235, 350)],
                 L(120, 55, 120, 135, rang=U1, w=2.5),
                 L(235 - 40 * math.sin(math.radians(30)), 95 - 40 * math.cos(math.radians(30)),
                   235 + 40 * math.sin(math.radians(30)), 95 + 40 * math.cos(math.radians(30)), rang=U1, w=2.5),
                 L(310, 95, 390, 95, rang=U1, w=2.5), nuqtali(235, 50, 235, 95),
                 yoy(235, 95, 22, 90, 60, nom="30°", nr=34),
                 T(120, 168, "P₁", fs=14), T(235, 168, "P₂", fs=14), T(350, 168, "P₃", fs=14),
                 nur((20, 95), (68, 95)), nur((402, 95), (455, 95)), T(30, 80, "I₀", fs=14), T(445, 80, "I = ?", fs=14, anc="end"),
                 T(235, 22, "P₁ va P₃ o‘zaro perpendikulyar", fs=13))))

# ------------------------------------------------------------------ 20 — murakkablashtirildi
B.asl(20, "murakkablashtirildi", 4, "fzi_132", ["K1", "K3", "K8"], asl_daraja=3,
      integ="Bryuster qonuni + sinish qonuni (fzi_124) — ikki shaffof muhit chegarasi",
      sabab="Asl savol (havo–shisha, β = 90° − α_B) — 3-daraja, yodlangan natija. Endi chegara suv va shisha orasida: Bryuster shartida nisbiy sindirish ko‘rsatkichi ishlatilishini tushunish kerak.",
      fizik="Asl kalit to‘g‘ri edi (30°). Yangi model: tg α_B = n₂/n₁ (nisbiy ko‘rsatkich); qaytgan va singan nurlar perpendikulyar.",
      mat="Yangi javob 48,4° — ikki usulda: arctg(1,5/1,333) va 90° − arctg(1,333/1,5).",
      savol=("Suv havzasi tubida shisha plita (n = 1,5) yotibdi. Suvdagi (n = 4/3) yorug‘lik nuri plitaga tushmoqda. Plitadan qaytgan nur "
             "to‘liq qutblangan bo‘lishi uchun tushish burchagi qanday bo‘lishi kerak?"),
      ifoda="degrees(atan(1.5/(4/3)))", birlik="°", yoz=lambda x: f(x) + "°",
      xatolar=[("degrees(atan(1.5))", "havodan shishaga tushish uchun Bryuster burchagini olish — suv muhitini e’tiborsiz qoldirish"),
               ("degrees(atan((4/3)/1.5))", "nisbiy sindirish ko‘rsatkichini teskari olish (n₁/n₂)"),
               ("degrees(asin((4/3)/1.5))", "Bryuster burchagini to‘la ichki qaytish chegaraviy burchagi bilan adashtirish")],
      t2="90-degrees(atan((4/3)/1.5))",
      y=Y("Birinchi muhit — suv, n₁ = 4/3; ikkinchi muhit — shisha, n₂ = 1,5.",
          "Bryuster burchagi α_B (normalga nisbatan).",
          "Qaytgan nur singan nurga perpendikulyar bo‘lganda u tushish tekisligiga perpendikulyar tebranishlardangina iborat bo‘ladi — to‘liq qutblanadi.",
          "α + β = 90°; n₁ sin α = n₂ sin β ⇒ tg α_B = n₂/n₁.",
          "tg α_B = 1,5/1,333 = 1,125 ⇒ α_B ≈ 48,4°. Singan nur β = 90° − 48,4° = 41,6°. Tekshirish: 1,333·sin 48,4° ≈ 0,997; 1,5·sin 41,6° ≈ 0,996.",
          "Bryuster qonuniga har doim nisbiy ko‘rsatkich kiradi: muhitlar ko‘rsatkichlari yaqinlashgan sari α_B 45° ga intiladi. Qutblovchi ko‘zoynaklar suv yuzasidan qaytgan yaltirashni shu hodisa tufayli so‘ndiradi."),
      rasm=ch(sv(460, 230,
                 suv(30, 20, 400, 110, fill=SQ), suv(30, 130, 400, 85, fill=ICH), L(30, 130, 430, 130, w=2),
                 nuqtali(230, 25, 230, 210),
                 nur((230 - 125 * math.sin(math.radians(52)), 130 - 125 * math.cos(math.radians(52))), (230, 130)),
                 nur((230, 130), (230 + 125 * math.sin(math.radians(52)), 130 - 125 * math.cos(math.radians(52)))),
                 nur((230, 130), (230 + 85 * math.sin(math.radians(38)), 130 + 85 * math.cos(math.radians(38)))),
                 yoy(230, 130, 36, 90, 142, nom="α = ?", nr=58),
                 T(410, 45, "suv, n = 4/3", fs=14, anc="end"), T(410, 200, "shisha, n = 1,5", fs=14, anc="end"))))

# ------------------------------------------------------------------ 21 — saqlandi
B.asl(21, "saqlandi", 4, "fzi_133", ["K1", "K3", "K8"], asl_daraja=4,
      t2="0.99*3e8*2.2e-6/sqrt((1-0.99)*(1+0.99))/1000",
      integ="Vaqtning sekinlashishi + tekis harakat; kosmik nurlar tajribasi",
      fizik="Model to‘g‘ri: Yer sistemasida myuon yashash vaqti γτ₀, γ = 7,09; masofa vγτ₀.",
      mat=f"{TO}: 4,63 km; ikkinchi usul — myuon sistemasida qisqargan atmosfera: l₀ = γ·(vτ₀).",
      y=Y("Xususiy yashash vaqti τ₀ = 2,2 μs, v = 0,99c, c = 3·10⁸ m/s.",
          "Yer sistemasida myuon yemirilguncha o‘tgan masofa l.",
          "Harakatlanayotgan «soat» (myuonning ichki jarayonlari) Yerdagi kuzatuvchi uchun sekin yuradi; myuon tezligi o‘zgarmas deb olinadi.",
          "τ = τ₀/√(1 − v²/c²); l = vτ.",
          "√(1 − 0,99²) = √0,0199 ≈ 0,141 ⇒ γ ≈ 7,09; τ ≈ 15,6 μs; l = 0,99·3·10⁸·1,56·10⁻⁵ ≈ 4,63 km.",
          "Myuon sistemasida uning soati normal yuradi, lekin atmosfera γ marta qisqargan — ikki nuqtai nazar bir xil natija beradi. Bu nisbiylik nazariyasining eng ishonchli eksperimental tasdiqlaridan biri."),
      xato={"B": "masofani yana bir marta γ ga bo‘lish: vτ₀/γ — vaqt sekinlashishini teskari qo‘llash",
            "C": "klassik hisob vτ₀ — vaqtning sekinlashishi hisobga olinmagan",
            "D": "γ ni ikki marta ko‘paytirish: vτ₀γ² — vaqt sekinlashishi va uzunlik qisqarishini birga qo‘llash"},
      rasm=ch(sv(460, 220,
                 P("M20 200 Q230 170 440 200", w=2.5), suv(20, 30, 420, 140, fill="#EEF3FB"),
                 P("M20 200 Q230 170 440 200 L440 215 L20 215 Z", fill=ICH, w=0),
                 C(150, 40, 6, fill=VK, rang=VK), T(135, 44, "μ", fs=16, anc="end"),
                 vek(156, 50, 200, 120, rang=VK, matn="v = 0,99c", dx=-16, dy=0, anc="end"),
                 L(156, 50, 290, 186, rang=KUL, w=1.2, dash="5 4"),
                 T(330, 60, "τ₀ = 2,2 μs", fs=14, anc="start"), T(330, 85, "atmosfera", fs=13, anc="start"),
                 C(300, 175, 5, fill=S, w=0), L(300, 180, 300, 192, w=2), T(312, 168, "kuzatuvchi", fs=13, anc="start"))))

# ------------------------------------------------------------------ 22 — murakkablashtirildi
B.asl(22, "murakkablashtirildi", 5, "fzi_133", ["K3", "K7", "K8"], asl_daraja=2,
      sabab="Asl savol bitta formula (l = l₀√(1 − β²) dan β), 2-daraja. Endi tezlik ham, qisqargan uzunlik ham noma’lum: ular yonidan o‘tish vaqti orqali bog‘lanadi. Klassik hisob yorug‘likdan katta tezlik beradi — bu natijaning fizik mantiqini tekshirishga majbur qiladi.",
      fizik="Asl kalit to‘g‘ri edi (0,866c). Yangi model: stansiya sistemasida kema uzunligi l₀√(1 − β²), u stansiya yonidan v tezlikda o‘tadi: l₀√(1 − β²) = v·t.",
      mat="Yangi javob 0,8c — ikki usulda: β = l₀/√(l₀² + (ct)²) va bevosita tekshirish 120·0,6 = 72 m = 0,8·3·10⁸·0,3·10⁻⁶.",
      savol=("Xususiy uzunligi 120 m bo‘lgan kosmik kema kosmik stansiya yonidan uchib o‘tmoqda. Stansiyadagi kuzatuvchi o‘lchashicha, "
             "kemaning old va orqa uchlari stansiyaning bitta belgisi yonidan 0,3 μs farq bilan o‘tdi. Kemaning stansiyaga nisbatan tezligini "
             "c ulushlarida toping. c = 3·10⁸ m/s."),
      ifoda="120/sqrt(120**2+90**2)", yoz=lambda x: f(x) + "c",
      xatolar=[("120/90", "uzunlik qisqarishini unutib v = l₀/t deb hisoblash — yorug‘likdan katta tezlik, bunday bo‘lishi mumkin emas"),
               ("90/120", "β = ct/l₀ — qisqargan uzunlik o‘rniga xususiy uzunlikni olish va nisbatni tezlik deb yozish"),
               ("sqrt(1-(90/120)**2)", "ct/l₀ nisbatini √(1 − β²) ga tenglash")],
      t2="1/sqrt(1+(3e8*0.3e-6/120)**2)",
      y=Y("Xususiy uzunlik l₀ = 120 m; uchlar belgidan Δt = 0,3 μs farq bilan o‘tadi (stansiya sistemasida).",
          "Kemaning tezligi β = v/c.",
          "Stansiya sistemasida harakatlanayotgan kema qisqargan: l = l₀√(1 − β²). Bu uzunlikni kema belgi yonidan v tezlikda Δt vaqtda o‘tadi.",
          "l₀√(1 − β²) = βc·Δt ⇒ β = l₀/√(l₀² + (cΔt)²).",
          "cΔt = 3·10⁸·0,3·10⁻⁶ = 90 m. l₀²(1 − β²) = 90²β² ⇒ β = 120/√(120² + 90²) = 120/150 = 0,8. Tekshirish: l = 120·0,6 = 72 m, v·Δt = 0,8·90 = 72 m ✓.",
          "Klassik javob 1,33c — fizik jihatdan imkonsiz, bu relyativistik effektni hisobga olish shartligini ko‘rsatadi. Natijani doim β < 1 sharti bilan tekshiring."),
      rasm=ch(sv(470, 190,
                 P("M90 70 L300 70 L340 95 L300 120 L90 120 Z", fill=ICH), olcham(90, 50, 340, 50, "l₀ = 120 m", d=(0, -6)),
                 vek(350, 95, 420, 95, rang=VK, matn="v = ?", dx=6, dy=5, anc="start"),
                 R(170, 150, 120, 22, fill="#F3F4FA"), T(230, 166, "stansiya", fs=13), L(200, 132, 200, 150, rang=U2, w=3),
                 nuqta(200, 132, None, rang=U2), T(206, 145, "belgi", fs=12, anc="start"),
                 T(420, 165, "Δt = 0,3 μs", fs=14, anc="end"))))

# ------------------------------------------------------------------ 23 — murakkablashtirildi
B.asl(23, "murakkablashtirildi", 4, "fzi_134", ["K1", "K6", "K2", "K8"], asl_daraja=2,
      integ="Massa–energiya bog‘lanishi + foydali ish koeffitsiyenti (energetika)",
      sabab="Asl savol bitta formula (E = mc², m = E/q), 2-daraja; asl B (10 t) va C (300 t) variantlari asoslanmagan. Endi AES yoqilg‘isining yillik massa kamayishi so‘raladi: FIK, vaqt va mc² ni to‘g‘ri bog‘lash kerak.",
      fizik="Asl kalit to‘g‘ri edi (3 000 t). Yangi model: reaktorda ajralgan to‘liq energiya E = P_el·t/η; unga mos massa kamayishi Δm = E/c².",
      mat="Yangi javob 1,17 kg — ikki usulda: P·t/(ηc²) va (P/η)·t/c².",
      savol=("Elektr quvvati 1 GW bo‘lgan atom elektr stansiyasining foydali ish koeffitsiyenti 30 %. Stansiya bir yil (3,15·10⁷ s) uzluksiz "
             "ishlaganda reaktordagi yoqilg‘i va reaksiya mahsulotlarining umumiy massasi qanchaga kamayadi? c = 3·10⁸ m/s."),
      ifoda="1e9*3.15e7/(0.3*(3e8)**2)", birlik="kg",
      xatolar=[("1e9*3.15e7/(3e8)**2", "FIK ni hisobga olmay, faqat elektr energiyasiga mos massani topish"),
               ("0.3*1e9*3.15e7/(3e8)**2", "FIK ga bo‘lish o‘rniga ko‘paytirish"),
               ("1e9*3.15e7/(0.3*3e8)", "E = mc² da c² o‘rniga c ni olish")],
      t2="(1e9/0.3)*3.15e7/9e16",
      y=Y("P_el = 1 GW = 10⁹ W, η = 0,3, t = 3,15·10⁷ s, c = 3·10⁸ m/s.",
          "Bir yildagi massa kamayishi Δm.",
          "Yadro reaksiyalarida ajralgan energiya reaksiya mahsulotlari massasining kamayishiga mos. Elektr energiyasi ajralgan energiyaning faqat η qismi, qolgani issiqlik sifatida atrofga beriladi.",
          "E = P_el·t/η; Δm = E/c².",
          "E = 10⁹·3,15·10⁷/0,3 = 1,05·10¹⁷ J. Δm = 1,05·10¹⁷/9·10¹⁶ ≈ 1,17 kg.",
          "Butun yil davomida gigavattli stansiya bor-yo‘g‘i ~1 kg massani energiyaga «aylantiradi» — c² ning ulkanligi shu. Bu kamayish yoqilg‘ining umumiy massasiga nisbatan juda kichik, uni tarozida sezib bo‘lmaydi."),
      rasm=ch(sv(470, 190,
                 R(30, 60, 120, 60, fill=ICH), T(90, 95, "reaktor", fs=14),
                 R(230, 60, 120, 60, fill=ICH), T(290, 88, "turbina +", fs=13), T(290, 106, "generator", fs=13),
                 vek(150, 90, 228, 90, rang=KF, matn="E", dx=-38, dy=-10), vek(350, 90, 430, 90, rang=U2, matn="P = 1 GW", dx=-30, dy=-12),
                 vek(290, 120, 290, 170, rang=KUL, matn="issiqlik", dx=8, dy=-4, anc="start"),
                 T(290, 40, "η = 30 %", fs=14), T(90, 145, "Δm = ?", fs=14))))

# ------------------------------------------------------------------ 24 — murakkablashtirildi
B.asl(24, "murakkablashtirildi", 5, "fzi_134", ["K1", "K6", "K7", "K8"], asl_daraja=3,
      integ="Relyativistik impuls va energiya + elektr maydonda tezlatish (eU = E_k)",
      sabab="Asl savol (E_k = E₀ ⇒ γ = 2) — 3-daraja. Endi impuls berilgan (p = mc): γ ni impulsdan topish, so‘ng kinetik energiyani tezlatuvchi kuchlanish bilan bog‘lash kerak; klassik formula 20 % xato beradi.",
      fizik="Asl kalit to‘g‘ri edi (0,866c). Yangi model: p = γmv = mc ⇒ γβ = 1 ⇒ β = 1/√2, γ = √2; eU = (γ − 1)mc².",
      mat="Yangi javob 212 kV — ikki usulda: (√2 − 1)·511 va E = √(p²c² + m²c⁴) − mc².",
      savol=("Elektron tinch holatdan U potensiallar farqida tezlatilgach, uning impulsi mₑc ga teng bo‘ldi (mₑ — elektronning tinchlikdagi massasi). "
             "Tezlatuvchi kuchlanishni toping. Elektronning tinchlikdagi energiyasi 511 keV."),
      ifoda="(sqrt(2)-1)*511", birlik="kV",
      xatolar=[("511/2", "klassik formula E_k = p²/(2m) = mc²/2 ni qo‘llash"),
               ("sqrt(2)*511", "to‘liq energiyani (γmc²) kinetik energiya deb olish"),
               ("(1-1/sqrt(2))*511", "γ o‘rniga 1/γ ni olish: E_k = (1 − 1/γ)mc²")],
      t2="511*(1/sqrt(1-0.5)-1)",
      y=Y("p = mₑc, mₑc² = 511 keV, boshlang‘ich tezlik nol.",
          "Tezlatuvchi kuchlanish U.",
          "Elektr maydon bajargan ish elektronning relyativistik kinetik energiyasiga teng. Impuls va tezlik relyativistik formulalar bilan bog‘lanadi.",
          "p = mv/√(1 − β²); E_k = mc²(1/√(1 − β²) − 1); eU = E_k.",
          "mv/√(1 − β²) = mc ⇒ β² = 1 − β² ⇒ β = 1/√2 ≈ 0,707, γ = √2. E_k = (√2 − 1)·511 ≈ 211,7 keV ⇒ U ≈ 212 kV. Tekshirish: E = √(p²c² + m²c⁴) = √2·511 keV, E − mc² = 211,7 keV.",
          "p = mc da elektron yorug‘lik tezligining 71 % iga yetadi; klassik formula energiyani 20 % ga oshirib yuboradi. Bunday masalalarda avval γ ni toping — qolgan kattaliklar undan bir qadamda chiqadi."),
      rasm=ch(sv(460, 180,
                 R(80, 30, 10, 120, fill=S, sw=0), R(370, 30, 10, 120, fill=S, sw=0),
                 T(85, 20, "−", fs=18), T(375, 20, "+", fs=18), C(105, 90, 6, fill=VK, rang=VK), T(105, 115, "e", fs=14, rang=VK),
                 vek(120, 90, 200, 90, rang=VK, matn="v₀ = 0 → p = mₑc", dx=10, dy=5, anc="start"),
                 L(85, 150, 85, 168), L(85, 168, 375, 168), L(375, 168, 375, 150), R(200, 158, 60, 20, fill="#fff"),
                 T(230, 173, "U = ?", fs=14))))

# ------------------------------------------------------------------ 25 — murakkablashtirildi
B.asl(25, "murakkablashtirildi", 5, "fzi_136", ["K1", "K6", "K5"], asl_daraja=2,
      integ="Fotonlar oqimi (fzi_136) + fotoeffekt: kvant chiqishi va to‘yinish toki (fzi_138)",
      sabab="Asl savol bitta formula (N = Pλ/(hc)), 2-daraja. Endi fotonlar oqimi fotoelement to‘yinish toki bilan bog‘lanadi: kvant chiqishi tushunchasi orqali ikki mavzu birlashadi.",
      fizik="Asl kalit to‘g‘ri edi (2,51·10¹⁵ ta). Yangi model: to‘yinish tokida katoddan urib chiqarilgan barcha elektronlar anodga yetadi: I = ηNe.",
      mat="Yangi javob 40,2 μA — ikki usulda: SI birliklarda va foton energiyasini eV da olib (I = ηP/E_eV).",
      savol=("Quvvati 1 mW, to‘lqin uzunligi 500 nm bo‘lgan lazer nuri vakuumli fotoelement katodiga to‘liq tushmoqda. Fotoeffektning "
             "kvant chiqishi 10 % (o‘rtacha har 10 ta fotondan bittasi elektron urib chiqaradi). Fotoelementning to‘yinish tokini toping. "
             "h = 6,63·10⁻³⁴ J·s, c = 3·10⁸ m/s, e = 1,6·10⁻¹⁹ C."),
      ifoda="0.1*1e-3*500e-9/(6.63e-34*3e8)*1.6e-19*1e6", birlik="μA",
      xatolar=[("1e-3*500e-9/(6.63e-34*3e8)*1.6e-19*1e6", "kvant chiqishini hisobga olmaslik — har bir foton elektron urib chiqaradi deb hisoblash"),
               ("0.1*1e-3*1e6", "fotonlar sonini P/e deb, ya’ni foton energiyasini 1 eV deb olish"),
               ("1e-3*500e-9/(6.63e-34*3e8)*1.6e-19/0.1*1e6", "kvant chiqishiga ko‘paytirish o‘rniga bo‘lish")],
      t2="0.1*1e-3/(1240/500)*1e6",
      y=Y("P = 1 mW, λ = 500 nm, kvant chiqishi η = 0,1; h, c, e berilgan.",
          "To‘yinish toki I_t.",
          "Lazer nuri — fotonlar oqimi. Har bir foton katodda ko‘pi bilan bitta elektron urib chiqaradi; to‘yinish rejimida chiqqan barcha elektronlar anodga yetadi.",
          "E_f = hc/λ; N = P/E_f; I_t = η·N·e.",
          "E_f = 6,63·10⁻³⁴·3·10⁸/5·10⁻⁷ ≈ 3,98·10⁻¹⁹ J (≈ 2,48 eV). N ≈ 10⁻³/3,98·10⁻¹⁹ ≈ 2,51·10¹⁵ s⁻¹. I_t = 0,1·2,51·10¹⁵·1,6·10⁻¹⁹ ≈ 4,02·10⁻⁵ A = 40,2 μA.",
          "Tez hisob: I_t = η·P/(E_f eV hisobida) = 0,1·10⁻³/2,48 A. To‘yinish toki yorug‘lik quvvatiga proporsional (Stoletov qonuni), lekin chastotaga bog‘liqligi foton energiyasi orqali kiradi."),
      rasm=ch(sv(470, 220,
                 R(20, 70, 90, 34, fill=ICH), T(65, 92, "lazer", fs=14), nur((110, 87), (215, 87)),
                 T(160, 70, "1 mW, 500 nm", fs=13),
                 C(260, 90, 48, fill="#F7F8FC"), P("M240 58 A40 40 0 0 1 240 122", w=3, rang=S), C(285, 90, 5, fill=S, w=0),
                 T(232, 150, "katod", fs=12, anc="end"), T(314, 80, "anod", fs=12, anc="start"),
                 L(285, 90, 400, 90), manba(400, 90, 400, 190, nom=None), L(400, 190, 240, 190), L(240, 190, 240, 122),
                 asbob(320, 190, "A", r=12), T(420, 92, "+", fs=16))))

# ------------------------------------------------------------------ 26 — murakkablashtirildi
B.asl(26, "murakkablashtirildi", 5, "fzi_138", ["K3", "K6", "K7"], asl_daraja=2,
      integ="Fotoeffekt + yakkalangan sharning elektr sig‘imi va potensiali (elektrostatika)",
      sabab="Asl savol bitta Eynshteyn tenglamasi (U = hc/λe − A/e), 2-daraja. Endi yakkalangan shar yoritiladi: u musbat zaryadlanib, elektronlarni «to‘xtata» boshlaydi — to‘xtatuvchi potensial sharning potensialiga aylanadi va zaryad bilan bog‘lanadi.",
      fizik="Asl kalit to‘g‘ri edi (1,1 V). Yangi model: shar zaryadlanadi, toki uning potensiali φ_max = E_k max/e ga yetmaguncha; φ = kq/R, q = Ne.",
      mat="Yangi javob 7,64·10⁶ ta — ikki usulda: k = 9·10⁹ va 4πε₀ orqali.",
      savol=("Radiusi 1 sm bo‘lgan yakkalangan metall shar (chiqish ishi 2 eV) to‘lqin uzunligi 400 nm bo‘lgan yorug‘lik bilan uzoq vaqt "
             "yoritildi. Shar dastlab neytral bo‘lgan. Shardan eng ko‘pi bilan nechta elektron chiqib keta oladi? hc = 1 240 eV·nm, "
             "k = 9·10⁹ N·m²/C², e = 1,6·10⁻¹⁹ C."),
      ifoda="(1240/400-2)*0.01/(9e9*1.6e-19)", birlik="ta",
      xatolar=[("(1240/400)*0.01/(9e9*1.6e-19)", "chiqish ishini unutib, foton energiyasini (3,1 eV) to‘xtatuvchi potensial deb olish"),
               ("(1240/400+2)*0.01/(9e9*1.6e-19)", "Eynshteyn tenglamasida chiqish ishini qo‘shish (ishora xatosi)"),
               ("(1240/400-2)*1/(9e9*1.6e-19)", "radiusni metrga o‘tkazmay, 1 sm ni 1 m deb olish")],
      t2="4*pi*8.85e-12*0.01*1.1/1.6e-19",
      y=Y("Shar R = 1 sm = 0,01 m, A = 2 eV, λ = 400 nm; dastlab neytral; hc = 1 240 eV·nm.",
          "Shardan chiqib ketadigan elektronlarning eng katta soni N.",
          "Elektronlar chiqqan sari shar musbat zaryadlanadi va uning maydoni keyingi elektronlarni orqaga tortadi. Shar potensiali eng tez fotoelektronlarni to‘xtatadigan qiymatga yetganda elektronlar chiqib ketishi to‘xtaydi.",
          "E_k max = hc/λ − A; eφ_max = E_k max; φ = kq/R; q = Ne.",
          "hc/λ = 1 240/400 = 3,1 eV; E_k max = 1,1 eV ⇒ φ_max = 1,1 V. q = φR/k = 1,1·0,01/9·10⁹ ≈ 1,22·10⁻¹² C; N = q/e ≈ 7,64·10⁶.",
          "Yakkalangan jismda to‘xtatuvchi «kuchlanish»ni jismning o‘zi hosil qiladi. Shuning uchun kosmik apparatlar Quyosh nurida bir necha volt musbat potensialgacha zaryadlanadi."),
      rasm=ch(sv(460, 220,
                 C(280, 95, 45, fill=ICH), L(280, 140, 280, 195, w=4, rang=KUL), zamin(220, 340, 195),
                 L(280, 95, 325, 95, w=1.3), T(302, 88, "R", fs=14),
                 *[nur((60 + 0, 40 + 30 * i), (232 - 4 * i, 60 + 22 * i)) for i in range(3)],
                 T(40, 30, "λ = 400 nm", fs=14, anc="start"), T(370, 60, "A = 2 eV", fs=14, anc="start"),
                 T(370, 85, "R = 1 sm", fs=14, anc="start"), T(370, 175, "izolyator", fs=13, anc="start"),
                 L(345, 172, 285, 172, rang=KUL, w=1))))

# ------------------------------------------------------------------ 27 — murakkablashtirildi
B.asl(27, "murakkablashtirildi", 5, "fzi_138", ["K5", "K4", "K7"], asl_daraja=1,
      integ="Fotoeffekt tajribasi: ikki o‘lchash natijasidan qizil chegarani tiklash (Plank doimiysisiz)",
      sabab="Asl savol bitta formula (λ₀ = hc/A), 1-daraja. Endi tajriba natijalari (ikki to‘lqin uzunligi va ikki to‘xtatuvchi kuchlanish) beriladi va qizil chegarani doimiylarsiz topish talab etiladi: U ning 1/λ ga (λ ga emas) chiziqli bog‘liqligini tushunish kerak.",
      fizik="Asl kalit to‘g‘ri edi (276 nm). Yangi model: eU = hc/λ − A — U chastotaga (1/λ ga) chiziqli bog‘liq; ikki nuqtadan qiyalik hc/e = 1 240 V·nm va A = 2,48 eV chiqadi.",
      mat="Yangi javob 500 nm — ikki usulda: avval hc/e va A ni topib, hamda 1/λ₀ ni chiziqli ekstrapolyatsiya bilan.",
      savol=("Fotoeffekt tajribasida metall katod 310 nm to‘lqin uzunlikli yorug‘lik bilan yoritilganda to‘xtatuvchi kuchlanish 1,52 V, "
             "400 nm li yorug‘likda esa 0,62 V bo‘ldi. Plank doimiysi va boshqa doimiylardan foydalanmasdan, faqat shu o‘lchash natijalari "
             "bo‘yicha katod metali uchun fotoeffektning qizil chegarasini toping."),
      ifoda="((1.52-0.62)/(1/310-1/400))/((1.52-0.62)/(1/310-1/400)/310-1.52)", birlik="nm",
      xatolar=[("400+0.62/((1.52-0.62)/(400-310))", "U ni to‘lqin uzunligiga chiziqli bog‘liq deb ekstrapolyatsiya qilish (aslida U ∝ 1/λ ga chiziqli)"),
               ("1240/1.52", "to‘xtatuvchi kuchlanishni chiqish ishi deb olish: λ₀ = hc/(eU₁)"),
               ("1240/(1240/310+1.52)", "Eynshteyn tenglamasida ishorani adashtirish: A = hc/λ + eU")],
      t2="1/(1/310-1.52*(1/310-1/400)/(1.52-0.62))",
      y=Y("λ₁ = 310 nm da U₁ = 1,52 V; λ₂ = 400 nm da U₂ = 0,62 V; doimiylar berilmagan.",
          "Qizil chegara λ₀ (U = 0 bo‘ladigan to‘lqin uzunligi).",
          "Eynshteyn tenglamasidan to‘xtatuvchi kuchlanish chastotaga, ya’ni 1/λ ga chiziqli bog‘liq. Ikki o‘lchash nuqtasi to‘g‘ri chiziqni to‘liq aniqlaydi; qizil chegara — shu chiziq U = 0 ni kesgan nuqta.",
          "eU = hc/λ − A; hc/e = (U₁ − U₂)/(1/λ₁ − 1/λ₂); A = hc/λ₁ − eU₁; λ₀ = hc/A.",
          "1/λ₁ − 1/λ₂ = 1/310 − 1/400 ≈ 7,26·10⁻⁴ nm⁻¹. hc/e = 0,90/7,26·10⁻⁴ ≈ 1 240 V·nm. A = 1 240/310 − 1,52 = 4,00 − 1,52 = 2,48 eV. λ₀ = 1 240/2,48 = 500 nm.",
          "Bu — Milliken tajribasining g‘oyasi: U(ν) grafigining qiyaligi h/e ni, kesishish nuqtasi qizil chegarani beradi. Ekstrapolyatsiyani to‘g‘ri chiziqli bog‘lanishda (U va 1/λ) bajaring."),
      rasm=ch(sv(470, 230,
                 C(200, 90, 45, fill="#F7F8FC"), P("M180 58 A40 40 0 0 1 180 122", w=3), C(225, 90, 5, fill=S, w=0),
                 nur((40, 60), (172, 82)), T(45, 50, "λ", fs=15, anc="start", rang=NUR),
                 L(180, 122, 180, 190), L(225, 95, 225, 150), L(225, 150, 330, 150), L(330, 150, 330, 190),
                 manba(180, 190, 330, 190, nom=None, musbat_chap=True), T(240, 215, "rostlanuvchi manba", fs=12),
                 asbob(280, 150, "A", r=12), L(180, 175, 110, 175), L(110, 175, 110, 120), L(110, 105, 110, 40),
                 asbob(110, 112, "V", r=12), L(110, 40, 330, 40), L(330, 40, 330, 150),
                 T(160, 140, "katod", fs=12, anc="end"), T(250, 80, "anod", fs=12, anc="start"))))

# ------------------------------------------------------------------ 28 — murakkablashtirildi (grafik saqlandi)
B.asl(28, "murakkablashtirildi", 5, "fzi_138", ["K4", "K6", "K7"], asl_daraja=3,
      integ="Fotoeffekt grafigi (h/e qiyaligi) + ekstrapolyatsiya + elektron kinetik energiyasi",
      sabab="Asl savol grafikdan ν₀ ni o‘qib, A = hν₀ ni hisoblash — 3-daraja. Endi grafik qiyaligi Plank doimiysini o‘rniga ishlatiladi va grafik chegarasidan tashqaridagi chastota uchun ekstrapolyatsiya qilinadi; natija elektron tezligigacha olib boriladi.",
      fizik="Asl kalit to‘g‘ri edi (2,07 eV). Grafik nuqtalari (5; 0), (10; 2,07), (12; 2,9) — qiyalik 0,414 V/10¹⁴ Hz = h/e ga mos. ν = c/λ = 1,5·10¹⁵ Hz grafikdan tashqarida.",
      mat="Yangi javob 1,21·10⁶ m/s — ikki usulda: (5; 0)–(10; 2,07) va (10; 2,07)–(12; 2,9) nuqtalari qiyaliklari orqali.",
      savol=("Fotoeffektda to‘xtatuvchi kuchlanishning yorug‘lik chastotasiga bog‘liqlik grafigi berilgan. Shu metall to‘lqin uzunligi "
             "200 nm bo‘lgan ultrabinafsha nur bilan yoritilsa, fotoelektronlarning eng katta tezligi qancha bo‘ladi? Kerakli doimiylarni "
             "grafikdan aniqlang; c = 3·10⁸ m/s, e = 1,6·10⁻¹⁹ C, mₑ = 9,1·10⁻³¹ kg."),
      ifoda="sqrt(2*1.6e-19*(2.07/5)*(15-5)/9.1e-31)", birlik="m/s",
      xatolar=[("sqrt(2*1.6e-19*2.9/9.1e-31)", "grafikdagi eng katta kuchlanishni (2,9 V) olish — chastota grafikdan tashqarida ekanini e’tiborsiz qoldirish"),
               ("sqrt(2*1.6e-19*(2.07/5)*15/9.1e-31)", "U = (h/e)ν deb, qizil chegarani (chiqish ishini) hisobga olmaslik"),
               ("sqrt(1.6e-19*(2.07/5)*10/9.1e-31)", "kinetik energiya formulasida 2 ni unutish: v = √(eU/m)")],
      t2="sqrt(2*1.6e-19*(2.9+(2.9-2.07)/2*3)/9.1e-31)",
      y=Y("Grafik: U = 0 da ν₀ = 5·10¹⁴ Hz; ν = 10·10¹⁴ Hz da U = 2,07 V; λ = 200 nm; e, mₑ, c berilgan.",
          "Fotoelektronlarning eng katta tezligi v_max.",
          "Eynshteyn tenglamasidan U(ν) — to‘g‘ri chiziq: qiyaligi h/e, chastota o‘qini qizil chegarada kesadi. Grafik chiziqli bo‘lgani uchun uni katta chastotalarga davom ettirish mumkin.",
          "eU = h(ν − ν₀); ν = c/λ; mv²/2 = eU.",
          "Qiyalik h/e = 2,07/(5·10¹⁴) ≈ 4,14·10⁻¹⁵ V·s. ν = 3·10⁸/2·10⁻⁷ = 1,5·10¹⁵ Hz (grafikda 15). U = 4,14·10⁻¹⁵·(15 − 5)·10¹⁴ ≈ 4,14 V. v = √(2eU/m) = √(2·1,6·10⁻¹⁹·4,14/9,1·10⁻³¹) ≈ 1,21·10⁶ m/s.",
          "Grafikdan nafaqat kesishish nuqtasi, balki qiyalik ham ma’lumot beradi — bu yerda u Plank doimiysini almashtiradi. Ekstrapolyatsiya qilinayotgan qiymat grafik sohasidan tashqarida ekanini alohida qayd eting."))

# ------------------------------------------------------------------ 29 — murakkablashtirildi
B.asl(29, "murakkablashtirildi", 5, "fzi_136", ["K3", "K6", "K7"], asl_daraja=2,
      integ="Foton impulsi + impulsning o‘zgarishi (mexanika) — qisman qaytaruvchi sirtga qiya tushish",
      sabab="Asl savol bitta formula (F = 2P/c), 2-daraja. Endi nur qiya tushadi va sirt qisman yutadi: yutilgan va qaytgan qismlarning normal bo‘yicha impuls o‘zgarishini alohida hisoblash talab etiladi.",
      fizik="Asl kalit to‘g‘ri edi (6,67 nN). Yangi model: yutilgan qism normal bo‘yicha (P/c)cos θ, qaytgan qism 2(P/c)cos θ impuls beradi; F_n = (1 + R)(P/c)cos θ.",
      mat="Yangi javob 3 nN — ikki usulda: (1 + R)cos θ·P/c va qismlarni alohida qo‘shib.",
      savol=("Quvvati 1 W bo‘lgan lazer nuri ko‘zgu sirtiga normal bilan 60° burchak hosil qilib tushmoqda. Ko‘zgu tushgan yorug‘lik energiyasining "
             "80 % ini qaytaradi, 20 % ini yutadi. Nurning ko‘zguga sirtga perpendikulyar yo‘nalishda ta’sir kuchini toping. c = 3·10⁸ m/s."),
      ifoda="1/3e8*cos(radians(60))*(1+0.8)*1e9", birlik="nN",
      xatolar=[("1/3e8*(1+0.8)*1e9", "tushish burchagini hisobga olmay, nur tik tushgandek hisoblash"),
               ("2/3e8*cos(radians(60))*1e9", "yutilishni unutib, ko‘zguni ideal (to‘liq qaytaruvchi) deb olish"),
               ("1/3e8*cos(radians(60))**2*(1+0.8)*1e9", "bosim formulasidagi cos²θ ni kuch uchun ham qo‘llash — dasta kesimi o‘zgarmasligini unutish")],
      t2="(0.8*2*0.5+0.2*0.5)/3e8*1e9",
      y=Y("P = 1 W, tushish burchagi θ = 60°, qaytarish koeffitsiyenti R = 0,8 (yutish 0,2), c = 3·10⁸ m/s.",
          "Nurning sirtga normal bo‘ylab ta’sir kuchi F_n.",
          "Yorug‘lik impuls tashiydi: sekundiga P/c impuls keladi. Yutilgan fotonlar o‘z impulsini to‘liq beradi, qaytganlar esa normal bo‘ylab tashkil etuvchisini ikki marta o‘zgartiradi. Kuch — sekundiga berilgan impuls.",
          "Yutilgan qism: (1 − R)(P/c)cos θ; qaytgan qism: 2R(P/c)cos θ; F_n = (1 + R)(P/c)cos θ.",
          "P/c = 1/3·10⁸ ≈ 3,33·10⁻⁹ N. Yutilgan qism: 0,2·3,33·0,5 = 0,33 nN; qaytgan qism: 2·0,8·3,33·0,5 = 2,67 nN. F_n = 3,0 nN.",
          "Tik tushgan nur uchun natija (1 + R)P/c ga aylanadi: R = 1 da 2P/c, R = 0 da P/c. Yutilgan qism sirt bo‘ylab ham (1 − R)(P/c)sin θ kuch beradi — u so‘ralmagan normal kuchga kirmaydi."),
      rasm=ch(sv(460, 220,
                 kozgu(60, 180, 400, 180, tomon=1), nuqtali(230, 40, 230, 178),
                 nur((230 - 150 * math.sin(math.radians(60)), 180 - 150 * math.cos(math.radians(60))), (230, 180)),
                 nur((230, 180), (230 + 150 * math.sin(math.radians(60)), 180 - 150 * math.cos(math.radians(60)))),
                 yoy(230, 180, 40, 90, 150, nom="60°", nr=56), T(60, 92, "P = 1 W", fs=14, anc="start"),
                 T(400, 210, "qaytaradi 80 %, yutadi 20 %", fs=13, anc="end"))))

# ------------------------------------------------------------------ 30 — murakkablashtirildi
B.asl(30, "murakkablashtirildi", 5, "fzi_136", ["K1", "K6", "K5", "K7"], asl_daraja=2,
      integ="De Broyl to‘lqinlari + difraksiya (fzi_131) — Devisson–Jermer tajribasi",
      sabab="Asl savol bitta formula (λ = h/√(2meU)), 2-daraja. Endi elektron to‘lqin uzunligi kristall sirtidagi atom qatorlarida difraksiya burchagi bilan bog‘lanadi: zarra va to‘lqin tasavvurlari birlashadi.",
      fizik="Asl kalit to‘g‘ri edi (0,123 nm). Yangi model: kristall sirtidagi atom qatorlari d = 0,2 nm davrli qaytaruvchi panjara; tik tushishda maksimum d sin φ = kλ.",
      mat="Yangi javob 37,9° — ikki usulda: SI birliklarda va λ ≈ 1,226/√U nm formulasi orqali.",
      savol=("100 V potensiallar farqida tezlatilgan elektronlar dastasi kristall sirtiga tik tushmoqda. Sirtdagi atom qatorlari orasidagi "
             "masofa 0,2 nm bo‘lib, ular qaytaruvchi difraksion panjara vazifasini bajaradi. Sochilgan elektronlarning birinchi tartibli "
             "maksimumi tushish yo‘nalishiga teskari yo‘nalishdan (sirt normalidan) qanday burchak ostida kuzatiladi? "
             "h = 6,63·10⁻³⁴ J·s, mₑ = 9,1·10⁻³¹ kg, e = 1,6·10⁻¹⁹ C."),
      ifoda="degrees(asin(6.63e-34/sqrt(2*9.1e-31*1.6e-19*100)/0.2e-9))", birlik="°", yoz=lambda x: f(x) + "°",
      xatolar=[("degrees(asin(6.63e-34/sqrt(9.1e-31*1.6e-19*100)/0.2e-9))", "impulsni p = √(meU) deb, 2 ni unutish"),
               ("degrees(asin(6.63e-34/sqrt(2*9.1e-31*1.6e-19*100)/(2*0.2e-9)))", "Bregg shartini (2d sin θ = λ) sirt panjarasi uchun qo‘llash"),
               ("degrees(atan(6.63e-34/sqrt(2*9.1e-31*1.6e-19*100)/0.2e-9))", "panjara formulasida sin φ o‘rniga tg φ ni olish")],
      t2="degrees(asin(1.226/sqrt(100)/0.2))",
      y=Y("U = 100 V, d = 0,2 nm, k = 1; h, mₑ, e berilgan; elektronlar sirtga tik tushadi.",
          "Birinchi tartibli maksimum burchagi φ.",
          "Tezlatilgan elektron to‘lqin xossasiga ega (de Broyl to‘lqini). Sirtdagi atomlar qatori panjara kabi sochadi: qo‘shni qatorlardan sochilgan to‘lqinlar yo‘l farqi d sin φ ga teng bo‘lganda kuchayadi.",
          "p = √(2meU); λ = h/p; d sin φ = kλ.",
          "p = √(2·9,1·10⁻³¹·1,6·10⁻¹⁹·100) ≈ 5,40·10⁻²⁴ kg·m/s; λ ≈ 1,23·10⁻¹⁰ m = 0,123 nm. sin φ = 0,123/0,2 ≈ 0,614 ⇒ φ ≈ 37,9°.",
          "Devisson va Jermer 1927 yilda xuddi shunday tajribada (54 V, nikel) elektronlar difraksiyasini kuzatib, de Broyl gipotezasini tasdiqlagan. λ ≈ 1,226/√U nm formulasi tez hisoblash uchun qulay."),
      rasm=ch(sv(460, 230,
                 R(205, 20, 50, 40, fill=ICH), T(262, 38, "elektron", fs=12, anc="start"), T(262, 54, "to‘pi, U = 100 V", fs=12, anc="start"),
                 vek(230, 62, 230, 165, rang=VK, matn="e", dx=10, dy=-40, anc="start"),
                 R(60, 178, 340, 30, fill=ICH), *[C(80 + 25 * i, 178, 5, fill=S, w=0) for i in range(14)],
                 olcham(105, 196, 130, 196, "", d=(0, 0)), T(118, 222, "d = 0,2 nm", fs=13),
                 nuqtali(230, 175, 230, 100),
                 L(230, 175, 230 - 140 * math.sin(math.radians(38)), 175 - 140 * math.cos(math.radians(38)), rang=VK, w=1.6, dash="6 4"),
                 R(230 - 160 * math.sin(math.radians(38)) - 32, 175 - 160 * math.cos(math.radians(38)) - 12, 64, 24, fill="#fff"),
                 T(230 - 160 * math.sin(math.radians(38)), 175 - 160 * math.cos(math.radians(38)) + 5, "detektor", fs=11),
                 yoy(230, 175, 45, 90, 128, nom="φ", nr=60))))

# ================================================================== yangi savollar (qamrov)
B.yangi(("Jadvalda bir xil chastotali monoxromatik yorug‘likning turli muhitlardagi to‘lqin uzunligi berilgan. Shu yorug‘lik shishadan "
         "suvga o‘tadigan chegarada to‘la ichki qaytishning chegaraviy burchagini toping."),
        "fzi_125", ["K4", "K1", "K6"], daraja=5, ifoda="degrees(asin(400/450))", birlik="°", yoz=lambda x: f(x) + "°",
        xatolar=[("degrees(asin(400/600))", "shisha–havo chegarasi uchun chegaraviy burchakni olish"),
                 ("degrees(asin(450/600))", "suv–havo chegarasi uchun chegaraviy burchakni olish"),
                 ("degrees(acos(400/450))", "sin α₀ o‘rniga cos α₀ = n₂/n₁ deb yozish")],
        t2="degrees(asin((600/450)/(600/400)))",
        integ="Yorug‘likning to‘lqin tabiati (λ = λ₀/n, chastota o‘zgarmaydi) + to‘la ichki qaytish (fzi_126)",
        sabab="fzi_125 (yorug‘likning to‘lqin tabiati: muhitda to‘lqin uzunligi va tezlik o‘zgarishi) asl to‘plamda alohida tekshirilmagan; jadval (K4) bilan ishlash qo‘shildi.",
        y=Y("Jadval: havoda λ₀ = 600 nm, suvda 450 nm, shishada 400 nm, olmosda 248 nm; chastota barcha muhitlarda bir xil.",
            "Shisha–suv chegarasida chegaraviy burchak α₀.",
            "Yorug‘lik bir muhitdan ikkinchisiga o‘tganda chastotasi saqlanadi, tezligi va to‘lqin uzunligi n marta kamayadi: λ = λ₀/n. Demak sindirish ko‘rsatkichlari nisbati to‘lqin uzunliklarining teskari nisbatiga teng.",
            "n = λ₀/λ; sin α₀ = n₂/n₁ = λ₁/λ₂ (1 — shisha, 2 — suv).",
            "n_shisha = 600/400 = 1,5; n_suv = 600/450 = 4/3. sin α₀ = (4/3)/1,5 = 400/450 ≈ 0,889 ⇒ α₀ ≈ 62,7°. Olmos ma’lumoti bu savolga kerak emas.",
            "Optik zichroq muhit — to‘lqin uzunligi qisqaroq muhit. To‘la ichki qaytish faqat shu muhitdan chiqishda kuzatiladi; ko‘rsatkichlari yaqin muhitlar chegarasida chegaraviy burchak katta."),
        rasm={"tur": "jadval", "ustunlar": ["Muhit", "λ, nm"],
              "qatorlar": [["havo", 600], ["suv", 450], ["shisha", 400], ["olmos", 248]]})

B.yangi(("Shisha plastinkaning sindirish ko‘rsatkichini o‘lchash uchun mikroskop stol ustidagi ingichka chiziqqa aniq fokuslandi. So‘ng chiziq "
         "ustiga plastinka qo‘yildi: chiziqni yana aniq ko‘rish uchun mikroskop tubusini 1,0 mm yuqoriga ko‘tarishga to‘g‘ri keldi. Plastinkaning "
         "ustki sirtidagi chang zarrasini aniq ko‘rish uchun tubus yana 2,0 mm ko‘tarildi. Shishaning sindirish ko‘rsatkichi qancha?"),
        "fzi_124", ["K5", "K3", "K8"], daraja=4, ifoda="3.0/2.0",
        xatolar=[("3.0/1.0", "tubusning birinchi siljishini (1,0 mm) plastinkaning ko‘rinma qalinligi deb olish"),
                 ("2.0/1.0", "ikkinchi siljishni (2,0 mm) haqiqiy qalinlik, birinchisini ko‘rinma qalinlik deb olish"),
                 ("(3.0+1.0)/3.0", "ko‘rinma qalinlikni d + Δ deb, nisbatni teskari tuzish")],
        t2="1/(1-1.0/3.0)", integ="Sinish qonuni + ko‘rinma chuqurlik; laboratoriya o‘lchash usuli",
        sabab="Eksperimental kompetensiya (K5) bo‘limda yo‘q edi; ko‘rinma qalinlik usuli — maktab laboratoriya ishi.",
        y=Y("Plastinka qo‘yilgach tubus Δ₁ = 1,0 mm, so‘ng ustki sirtgacha yana Δ₂ = 2,0 mm ko‘tarildi.",
            "Shishaning sindirish ko‘rsatkichi n.",
            "Tik qarashda plastinka ostidagi chiziq ko‘tarilgandek ko‘rinadi: ko‘rinma qalinlik d/n. Mikroskop har safar aniq ko‘rinayotgan nuqtaga (tasvirga) fokuslanadi, shuning uchun tubus siljishlari tasvirlar orasidagi masofani o‘lchaydi.",
            "Haqiqiy qalinlik d = Δ₁ + Δ₂ (stoldan ustki sirtgacha); ko‘rinma qalinlik h = Δ₂ (chiziq tasviridan ustki sirtgacha); n = d/h.",
            "d = 1,0 + 2,0 = 3,0 mm, h = 2,0 mm ⇒ n = 3,0/2,0 = 1,5. Tekshirish: chiziq tasviri d(1 − 1/n) = 3·(1/3) = 1,0 mm ko‘tariladi — o‘lchashga mos.",
            "Usul faqat tubus siljishini o‘lchashga tayanadi va kichik burchakli nurlar uchun aniq. Xatoni kamaytirish uchun qalinroq plastinka va katta kattalashtirishli obyektiv tanlanadi."),
        rasm=ch(sv(460, 230,
                    R(190, 15, 50, 90, fill=ICH), R(198, 105, 34, 22, fill=ICH), T(250, 50, "mikroskop", fs=13, anc="start"),
                    vek(285, 95, 285, 60, rang=VK, matn="ko‘tariladi", dx=8, dy=20, anc="start"),
                    R(120, 165, 190, 34, fill="#EAF4FB"), T(330, 188, "shisha plastinka", fs=13, anc="start"),
                    zamin(60, 400, 199), L(205, 199, 225, 199, w=3, rang=KF), T(215, 222, "chiziq", fs=12),
                    nuqta(260, 165, None, rang=S), T(268, 158, "chang", fs=12, anc="start"),
                    nuqtali(215, 127, 215, 196))))

B.yangi(("Kosmik kema Yerdan 0,8c tezlik bilan uzoqlashmoqda. Kemadan orqaga — Yer tomonga kemaga nisbatan 0,5c tezlik bilan zond "
         "uchirildi. Yerdagi kuzatuvchiga nisbatan zondning tezligi va harakat yo‘nalishi qanday?"),
        "fzi_133", ["K1", "K7", "K8"], daraja=5,
        var={"A": "0,3c; Yerdan uzoqlashadi", "B": "0,5c; Yerga yaqinlashadi", "C": "0,5c; Yerdan uzoqlashadi",
             "D": "0,214c; Yerdan uzoqlashadi"}, kalit="C",
        xato={"A": "klassik qo‘shish u = v − u′ — relyativistik formuladagi maxraj unutilgan",
              "B": "son to‘g‘ri, lekin yo‘nalish noto‘g‘ri: zond kemaga nisbatan Yerga uchgani uchun Yerga ham yaqinlashadi deb o‘ylash",
              "D": "maxrajda ishorani adashtirish: (0,8 − 0,5)/(1 + 0,4)"},
        t2=None, integ="Tezliklarni qo‘shishning relyativistik qonuni; klassik chegara bilan solishtirish",
        sabab="fzi_133 da faqat vaqt sekinlashishi va uzunlik qisqarishi bor edi; tezliklarni qo‘shishning relyativistik qonuni tekshirilmagan.",
        y=Y("Kema tezligi v = 0,8c (Yerdan uzoqlashadi); zondning kemaga nisbatan tezligi u′ = 0,5c (Yerga tomon).",
            "Zondning Yerga nisbatan tezligi u va yo‘nalishi.",
            "Yorug‘likka yaqin tezliklarda tezliklar oddiy qo‘shilmaydi. Yo‘nalishni o‘q bilan belgilaymiz: Yerdan uzoqlashish — musbat, demak u′ = −0,5c.",
            "u = (v + u′)/(1 + vu′/c²).",
            "u = (0,8c − 0,5c)/(1 − 0,8·0,5) = 0,3c/0,6 = 0,5c > 0 — zond Yerdan uzoqlashishda davom etadi, lekin kemadan sekinroq.",
            "Klassik javob 0,3c dan farqi katta. Chegaraviy tekshiruv: u′ = −c bo‘lsa, formula u = −c beradi — yorug‘lik tezligi barcha sistemalarda bir xil."),
        rasm=ch(sv(470, 170,
                    C(60, 90, 40, fill="#DCEBFA"), T(60, 96, "Yer", fs=14),
                    P("M260 75 L340 75 L370 90 L340 105 L260 105 Z", fill=ICH), T(305, 95, "kema", fs=13),
                    vek(375, 90, 445, 90, rang=VK, matn="0,8c", dx=-20, dy=-12),
                    C(235, 90, 7, fill=U2, rang=U2), T(235, 72, "zond", fs=13),
                    vek(226, 90, 150, 90, rang=VK, matn="0,5c (kemaga nisbatan)", dx=40, dy=38),
                    T(150, 30, "u = ? (Yerga nisbatan)", fs=14, anc="start"))))

B.yoz()
