# -*- coding: utf-8 -*-
"""15-bo‘lim. ATOM VA YADRO FIZIKASI — audit, takomillashtirish va chizmalar."""
from k import *

B = Bolim(15)
TO = "Tekshiruv ifodasi qayta hisoblandi"

# ================================================================== rangli uslub yordamchilari
KQ, KV, KA, KI, KB, KE, KN = "#D64545", "#1F6FD1", "#1E9E5A", "#D99B1F", "#7A4DD8", "#0E8C8C", "#E8590C"
ICH, SUYUQ, PRO, KUL = "#E8ECF8", "#CFE6FA", "#F6CACA", "#8A8FB0"
_RM = {KQ: "rq", KV: "rv", KA: "ra", KI: "ri", KB: "rb", KE: "re", KN: "rn", S: "rs"}
DEF = "<defs>" + "".join(
    f"<marker id='{m}' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='7' markerHeight='7' "
    f"orient='auto-start-reverse'><path d='M0 0 L10 5 L0 10 z' fill='{c}'/></marker>" for c, m in _RM.items()) + "</defs>"


def sv(w, h, *q):
    return svg(w, h, DEF, *q)


def AR(x1, y1, x2, y2, rang=KV, matn=None, dx=0, dy=-8, anc="middle", w=2.2, dash=None, fs=15):
    """Rangli strelka (uchi ham o‘sha rangda)."""
    s = (f"<line x1='{x1:g}' y1='{y1:g}' x2='{x2:g}' y2='{y2:g}' stroke='{rang}' stroke-width='{w}' "
         f"marker-end='url(#{_RM[rang]})'" + (f" stroke-dasharray='{dash}'" if dash else "") + "/>")
    if matn:
        s += T(x2 + dx, y2 + dy, matn, anc=anc, rang=rang, fs=fs)
    return s


def foton(x1, y1, x2, y2, rang=KN, n=None, a=5, matn=None, dx=0, dy=-12, anc="middle", fs=14, w=2):
    """To‘lqinsimon strelka — foton (γ-kvant)."""
    Ln = math.hypot(x2 - x1, y2 - y1); ux, uy = (x2 - x1) / Ln, (y2 - y1) / Ln; px, py = -uy, ux
    tl = Ln - 12
    n = n or max(2, round(tl / 16))
    pts = []
    for i in range(8 * n + 1):
        s_ = tl * i / (8 * n); o = a * math.sin(2 * math.pi * n * s_ / tl)
        pts.append((x1 + ux * s_ + px * o, y1 + uy * s_ + py * o))
    pts.append((x2, y2))
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    s = f"<path d='{d}' stroke='{rang}' stroke-width='{w}' fill='none' marker-end='url(#{_RM[rang]})'/>"
    if matn:
        s += T((x1 + x2) / 2 + dx, (y1 + y2) / 2 + dy, matn, anc=anc, rang=rang, fs=fs)
    return s


def doira(x, y, r, matn=None, fill=ICH, rang=S, fs=14, w=2, dash=None, trang=S):
    s = (f"<circle cx='{x:g}' cy='{y:g}' r='{r:g}' stroke='{rang}' stroke-width='{w}' fill='{fill}'"
         + (f" stroke-dasharray='{dash}'" if dash else "") + "/>")
    if matn:
        s += T(x, y + fs * 0.36, matn, fs=fs, rang=trang)
    return s


def nuklon(x, y, proton=True, r=10):
    return doira(x, y, r, "p" if proton else "n", fill=PRO if proton else ICH, fs=12)


def sathlar(x1, x2, lv, fs=14, w=2.4):
    """Energetik sathlar: lv = [(y, o‘ngdagi yozuv, chapdagi yozuv), ...]."""
    s = ""
    for y, o, c in lv:
        s += L(x1, y, x2, y, w=w)
        if o:
            s += T(x2 + 8, y + 5, o, anc="start", fs=fs)
        if c:
            s += T(x1 - 8, y + 5, c, anc="end", fs=fs)
    return s


def maydon(x0, y0, nx, ny, q, bosh=(), rang=KB):
    """⊗ belgili magnit maydon panjarasi; bosh — yozuvlar uchun bo‘sh qoldiriladigan to‘rtburchaklar."""
    s = ""
    for i in range(nx):
        for j in range(ny):
            x, y = x0 + i * q, y0 + j * q
            if any(a <= x <= c and b <= y <= d for a, b, c, d in bosh):
                continue
            s += maydon_x(x, y, r=6, rang=rang)
    return s


def hisoblagich(x, y, w=110, h=34, nom="hisoblagich"):
    return R(x, y, w, h, fill="#fff", rx=h / 2) + T(x + w / 2, y + h / 2 + 5, nom, fs=12)


# ================================================================== asl savollar
# ------------------------------------------------------------------ 1 — murakkablashtirildi
B.asl(1, "murakkablashtirildi", 5, "fzi_139", ["K3", "K6", "K7", "K8"], asl_daraja=3,
      integ="Rezerford tajribasi + impuls va energiya saqlanishi (mexanika) + Kulon qonuni",
      sabab="Asl savol bitta formulaga son qo‘yishdan iborat (3-daraja). Nishon yadrosi yengil va erkin qilib olindi: "
            "eng yaqin kelish paytida ikki zarra bir xil tezlikda harakatlanishini (yadroning tepilishini) hisobga olish talab etiladi.",
      fizik="Asl kalit (4,55·10⁻¹⁴ m) to‘g‘ri edi; asl D (2,84·10⁻¹¹ m) faqat 1 MeV = 1,6·10⁻¹⁶ J deb olinganda chiqadi. "
            "Yangi model: markaziy to‘qnashuvda eng yaqin nuqtada nisbiy tezlik nol, kinetik energiyaning M/(M + m) qismi Kulon energiyasiga aylanadi.",
      mat="Yangi javob 8,6·10⁻¹⁵ m; ikkinchi usul — massa markazi sistemasidagi kinetik energiya orqali.",
      savol=("Kinetik energiyasi 5 MeV bo‘lgan α-zarra boshda tinch turgan erkin alyuminiy-27 yadrosiga (Z = 13) markaziy "
             "to‘qnashuvda yaqinlashmoqda. Ular orasidagi eng kichik masofani toping. Massalar nisbatini massa sonlari nisbatiga "
             "teng deb oling; k = 9·10⁹ N·m²/C², e = 1,6·10⁻¹⁹ C, 1 MeV = 1,6·10⁻¹³ J."),
      ifoda="9e9*2*13*(1.6e-19)**2/(5*1.6e-13*27/31)*1e15", yoz=lambda x: f(x * 1e-15) + " m",
      xatolar=[("9e9*2*13*(1.6e-19)**2/(5*1.6e-13)*1e15", "yadroni qo‘zg‘almas deb, butun kinetik energiyani Kulon energiyasiga tenglash"),
               ("9e9*13*(1.6e-19)**2/(5*1.6e-13*27/31)*1e15", "α-zarra zaryadini 2e o‘rniga e deb olish"),
               ("9e9*2*13*(1.6e-19)**2/(5*1.6e-13*4/31)*1e15", "Kulon energiyasiga o‘tadigan ulushni m/(M + m) deb teskari olish")],
      t2="9e9*26*(1.6e-19)**2/(0.5*(4*27/31)*(2*5*1.6e-13/4))*1e15",
      y=Y("E = 5 MeV (α-zarra, m = 4 birlik), nishon — erkin ²⁷Al yadrosi (M = 27 birlik, Z = 13), boshda tinch; markaziy to‘qnashuv.",
          "α-zarra va yadro orasidagi eng kichik masofa r_min.",
          "Zarralar faqat Kulon kuchi orqali ta’sirlashadi (yopiq sistema): impuls va to‘liq energiya saqlanadi. Eng yaqin kelgan "
          "paytda zarralar bir-biriga nisbatan to‘xtaydi, ya’ni ikkalasi bir xil tezlik u bilan harakatlanadi.",
          "mv₀ = (m + M)u; E = (m + M)u²/2 + k·2e·Ze/r_min ⇒ k·2Ze²/r_min = E·M/(M + m).",
          "Kulon energiyasiga o‘tgan qism: E·27/31 = 5·0,871 ≈ 4,35 MeV ≈ 6,97·10⁻¹³ J. "
          "r_min = 9·10⁹·2·13·(1,6·10⁻¹⁹)²/6,97·10⁻¹³ ≈ 8,6·10⁻¹⁵ m. Yadro qo‘zg‘almas bo‘lganda 7,49·10⁻¹⁵ m chiqardi — farq 15 %.",
          "Chegaraviy tekshiruv: M ≫ m bo‘lsa (oltin yadrosi) M/(M + m) → 1 va Rezerford formulasi r = k·2Ze²/E ga qaytamiz; "
          "yengil nishonda esa yadro tepilishi sezilarli, uni e’tiborsiz qoldirish xato."),
      rasm=ch(sv(480, 200,
                 nuqtali(30, 95, 450, 95), doira(60, 95, 11, "α"), AR(76, 95, 145, 95, KV, "v₀", dy=-10),
                 T(60, 58, "E = 5 MeV", fs=14), doira(290, 95, 11, None, fill="#fff", rang=KUL, dash="4 3"),
                 T(290, 58, "eng yaqin nuqta", fs=13), doira(400, 95, 17, "Al", fill=PRO, fs=13),
                 T(400, 58, "²⁷Al (Z = 13)", fs=14), T(400, 132, "boshda tinch", fs=13),
                 nuqtali(290, 108, 290, 172), nuqtali(400, 140, 400, 172),
                 olcham(290, 168, 400, 168, "r_min = ?", d=(0, -8)))))

# ------------------------------------------------------------------ 2 — murakkablashtirildi
B.asl(2, "murakkablashtirildi", 5, "fzi_139", ["K3", "K5", "K6", "K8"], asl_daraja=2,
      integ="Bor postulatlari + elektronning elektr maydonda tezlanishi (Frank–Gers tajribasi g‘oyasi) + nurlanish spektri (fzi_135)",
      sabab="Asl savol (3 → 2 chizig‘i) bitta formulaga son qo‘yish (2-daraja). Endi qaysi sathgacha uyg‘otish mumkinligini "
            "elektronning energiyasidan aniqlash va spektrdagi eng uzun to‘lqinli o‘tishni topish kerak.",
      fizik="Asl kalit (656 nm) to‘g‘ri edi. Yangi model: elektron atomga istalgan miqdorda energiya bera oladi, lekin atom faqat "
            "sathlar farqiga teng energiyani qabul qiladi; 12,75 eV ≤ 13 eV < 13,06 eV ⇒ eng yuqori uyg‘ongan sath n = 4.",
      mat="Yangi javob 1 876 nm ≈ 1 880 nm; ikkinchi usul — Ridberg formulasi 1/λ = R(1/9 − 1/16).",
      savol=("Asosiy holatdagi vodorod atomlari bilan to‘ldirilgan naychada elektronlar 13 V potensiallar farqi bilan tezlatildi "
             "va atomlar bilan to‘qnashdi. Uyg‘ongan atomlar nurlanish spektridagi eng uzun to‘lqin uzunligini toping. "
             "Eₙ = −13,6/n² eV, hc = 1240 eV·nm."),
      ifoda="1240/(13.6*(1/9-1/16))", birlik="nm",
      xatolar=[("1240/(13.6*(1/4-1/9))", "elektron atomni faqat n = 3 gacha uyg‘otadi deb, Balmer seriyasining qizil chizig‘ini olish"),
               ("1240/13", "elektronning butun energiyasi bitta fotonga aylanadi deb hisoblash: λ = hc/(eU)"),
               ("1240/(13.6*(1-1/16))", "uyg‘otishdagi 1 → 4 o‘tishga teskari 4 → 1 chizig‘ini olish — bu eng qisqa to‘lqinli chiziq")],
      t2="1/(1.097e7*(1/9-1/16))*1e9",
      y=Y("Tezlatuvchi kuchlanish U = 13 V, atomlar asosiy holatda (n = 1), Eₙ = −13,6/n² eV, hc = 1240 eV·nm.",
          "Nurlanish spektridagi eng uzun to‘lqin uzunligi λ_max.",
          "Elektron atomga uning sathlar farqiga teng energiyani beradi, ortig‘i elektronda qoladi. Uyg‘ongan atom pastki sathlarga "
          "o‘tib, foton chiqaradi (Borning ikkinchi postulati). Eng uzun to‘lqin — eng kichik energiya farqiga mos.",
          "E_k = eU; Eₙ − E₁ = 13,6(1 − 1/n²) ≤ eU; hν = E_m − Eₙ; λ = hc/ΔE.",
          "E₄ − E₁ = 12,75 eV < 13 eV, E₅ − E₁ = 13,06 eV > 13 eV ⇒ atomlar n = 4 gacha uyg‘onadi. Mumkin bo‘lgan o‘tishlardan eng "
          "kichik farq 4 → 3: ΔE = 13,6(1/9 − 1/16) ≈ 0,661 eV. λ = 1240/0,661 ≈ 1 876 nm ≈ 1 880 nm (infraqizil, Pashen seriyasi).",
          "Avval «qaysi sathgacha yetadi?» degan savolga javob bering, keyin barcha o‘tishlarni sanang. Eng uzun to‘lqin har doim eng "
          "yuqori sathdan qo‘shni pastki sathga o‘tishga mos keladi."),
      rasm=ch(sv(480, 250,
                 R(20, 50, 200, 120, fill=ICH, rx=14), L(45, 72, 45, 148, w=3), L(185, 60, 185, 160, dash="4 4"),
                 T(58, 162, "K", fs=14), T(185, 44, "to‘r", fs=13),
                 AR(55, 92, 118, 92, KV, "e⁻", dx=10, dy=5, anc="start"), AR(55, 125, 118, 125, KV),
                 *[C(x, y, 4, rang=KUL, fill=KUL) for x, y in ((145, 80), (160, 110), (140, 140), (168, 135), (150, 98))],
                 L(45, 148, 45, 212), L(185, 160, 185, 212), manba(45, 212, 185, 212, "U = 13 V", d=(0, 24), musbat_chap=False),
                 T(266, 32, "E, eV", fs=13),
                 sathlar(300, 380, [(215, "n = 1", "−13,6"), (140, "n = 2", "−3,4"), (102, "n = 3", "−1,51"),
                                    (78, "n = 4", "−0,85"), (52, "n = ∞", "0")], fs=13))))

# ------------------------------------------------------------------ 3 — murakkablashtirildi
B.asl(3, "murakkablashtirildi", 4, "fzi_139", ["K1", "K6", "K2"], asl_daraja=2,
      integ="Bor modeli + fotoeffekt tenglamasi (fzi_138) + foton energiyasi (fzi_136)",
      sabab="Asl savol bitta formulaga son qo‘yish (2-daraja); asl D (4,1·10¹⁴ Hz) hech qanday tipik xatodan kelib chiqmaydi. "
            "Endi uyg‘ongan atomni ionlashtirish va urib chiqarilgan elektronning tezligini topish kerak — Bor modeli fotoeffekt "
            "tenglamasi bilan birlashadi.",
      fizik="Asl kalit (8,2·10¹⁴ Hz) to‘g‘ri edi. Yangi model: «ichki fotoeffekt» — foton energiyasi = ionlash energiyasi |E₂| + elektron kinetik energiyasi.",
      mat="Yangi javob 5,08·10⁵ m/s; ikkinchi usul — E_k joulda hisoblanib, v = √(2E_k/m).",
      savol=("Ikkinchi energetik sathda turgan vodorod atomi to‘lqin uzunligi 300 nm bo‘lgan fotonni yutib, ionlashdi. "
             "Atomdan chiqqan elektronning tezligini toping. Eₙ = −13,6/n² eV, hc = 1240 eV·nm, mₑ = 9,1·10⁻³¹ kg, 1 eV = 1,6·10⁻¹⁹ J."),
      ifoda="sqrt(2*(1240/300-13.6/4)*1.6e-19/9.1e-31)", birlik="m/s",
      xatolar=[("sqrt(2*(1240/300)*1.6e-19/9.1e-31)", "ionlash energiyasini ayirmay, foton energiyasini to‘liq elektronga berish"),
               ("sqrt(2*(1240/300-13.6*(1/4-1/9))*1.6e-19/9.1e-31)", "ionlash energiyasi o‘rniga 2 → 3 o‘tish energiyasini (1,89 eV) ayirish"),
               ("sqrt((1240/300-13.6/4)*1.6e-19/9.1e-31)", "E_k = mv²/2 formulasida 2 ni unutish")],
      t2="sqrt(2*((6.63e-34*3e8/300e-9)-13.6/4*1.6e-19)/9.1e-31)",
      y=Y("Atom n = 2 sathda, foton λ = 300 nm; Eₙ = −13,6/n² eV; mₑ = 9,1·10⁻³¹ kg.",
          "Urib chiqarilgan elektron tezligi v.",
          "Foton to‘liq yutiladi. Uning energiyasining bir qismi elektronni n = 2 sathdan uzib olishga (ionlashga), qolgani "
          "elektronning kinetik energiyasiga sarflanadi — bu fotoeffekt tenglamasining atom uchun ko‘rinishi.",
          "E_f = hc/λ; E_ion = |E₂| = 13,6/4 eV; E_k = E_f − E_ion; v = √(2E_k/mₑ).",
          "E_f = 1240/300 ≈ 4,13 eV; E_ion = 3,4 eV; E_k ≈ 0,733 eV ≈ 1,17·10⁻¹⁹ J. v = √(2·1,17·10⁻¹⁹/9,1·10⁻³¹) ≈ 5,08·10⁵ m/s.",
          "Ionlash chegarasi: λ_max = 1240/3,4 ≈ 365 nm (Balmer seriyasi chegarasi). 300 nm < 365 nm bo‘lgani uchun ionlash mumkin; "
          "asosiy holatdagi atomni esa bu foton ionlashtira olmaydi."),
      rasm=ch(sv(460, 240,
                 R(180, 22, 140, 46, fill=ICH, rang=ICH, sw=0), T(328, 45, "E > 0 (erkin)", anc="start", fs=13),
                 sathlar(180, 320, [(68, "n = ∞   0", None), (105, "n = 3   −1,51 eV", None),
                                    (145, "n = 2   −3,4 eV", None), (215, "n = 1   −13,6 eV", None)], fs=13),
                 foton(30, 145, 236, 145, matn="λ = 300 nm", dy=-14), C(250, 145, 6, rang=KV, fill=KV),
                 AR(250, 138, 250, 34, KV, "v = ?", dx=10, dy=6, anc="start"))))

# ------------------------------------------------------------------ 4 — murakkablashtirildi
B.asl(4, "murakkablashtirildi", 4, "fzi_139", ["K3", "K7", "K8"], asl_daraja=2,
      integ="Bor postulatlari + kombinatorika + foton energiyasi (fzi_136)",
      sabab="Asl savol (4-sathdan nechta chiziq) — tayyor n(n − 1)/2 formulasi (2-daraja); asl B (4 ta) asoslanmagan. "
            "Teskari masala qo‘yildi: chiziqlar sonidan uyg‘otilgan sathni, undan yutilgan foton to‘lqin uzunligini topish.",
      fizik="Asl kalit (6 ta) to‘g‘ri edi. Yangi model: monoxromatik nur atomni faqat bitta sathga (n) uyg‘otadi; keyingi kaskad o‘tishlar n(n − 1)/2 chiziq beradi.",
      mat="Yangi javob 97,3 nm; ikkinchi usul — Ridberg formulasi bilan.",
      savol=("Asosiy holatdagi vodorod atomlari monoxromatik ultrabinafsha nur bilan yoritildi. Shundan so‘ng gazning nurlanish "
             "spektrida 6 ta turli chiziq kuzatildi. Yoritgan nurning to‘lqin uzunligini toping. Eₙ = −13,6/n² eV, hc = 1240 eV·nm."),
      ifoda="1240/(13.6*(1-1/16))", birlik="nm",
      xatolar=[("1240/(13.6*(1-1/9))", "n(n − 1) = 6 deb, ya’ni 2 ga bo‘lishni unutib, n = 3 ni olish"),
               ("1240/(13.6*(1-1/36))", "chiziqlar sonini uyg‘ongan sath raqamiga teng deb olish (n = 6)"),
               ("1240/(13.6*(1/9-1/16))", "yutilgan foton o‘rniga nurlanishdagi eng uzun to‘lqinli 4 → 3 chiziqni olish")],
      t2="1/(1.097e7*(1-1/16))*1e9",
      y=Y("Atomlar n = 1 da; nurlanishda N = 6 ta chiziq; Eₙ = −13,6/n² eV.",
          "Yutilgan fotonlarning to‘lqin uzunligi λ.",
          "Foton faqat energiyasi sathlar farqiga aynan teng bo‘lsa yutiladi, shuning uchun barcha atomlar bitta n-sathga o‘tadi. "
          "Qaytishda istalgan ikki sath orasida o‘tish mumkin.",
          "N = n(n − 1)/2; hc/λ = E_n − E₁ = 13,6(1 − 1/n²).",
          "n(n − 1)/2 = 6 ⇒ n = 4. ΔE = 13,6·15/16 = 12,75 eV; λ = 1240/12,75 ≈ 97,3 nm.",
          "Chiziqlar soni — sathlar juftlari soni. Teskari masalada natijani tekshiring: n = 4 dan 4→3, 4→2, 4→1, 3→2, 3→1, 2→1 — rostdan 6 ta."),
      rasm=ch(sv(480, 200,
                 doira(40, 100, 16, None, fill="#FFF4E8", rang=KN), T(40, 140, "manba", fs=13),
                 foton(60, 100, 150, 100, matn="λ = ?", dy=-16), R(155, 75, 120, 50, fill=ICH, rx=25), T(215, 105, "H", fs=15),
                 T(215, 148, "vodorod atomlari", fs=13), AR(280, 100, 328, 100, KN),
                 PG([(335, 130), (365, 72), (395, 130)], fill=ICH), T(358, 158, "prizma", fs=13),
                 R(405, 60, 60, 80, fill="#fff"), *[L(x, 64, x, 136, rang=KN, w=2) for x in (411, 416, 428, 441, 450, 459)],
                 T(430, 158, "6 ta chiziq", fs=13))))

# ------------------------------------------------------------------ 5 — murakkablashtirildi
B.asl(5, "murakkablashtirildi", 4, "fzi_139", ["K3", "K6", "K2"], asl_daraja=1,
      integ="Bor modeli + aylanma harakat + tok kuchi ta’rifi (elektrodinamika)",
      sabab="Asl savol rₙ = r₁n² ga son qo‘yish (1-daraja). Endi radius va tezlikning n ga bog‘liqligini birlashtirib, aylanayotgan "
            "elektron hosil qiladigan doiraviy tok topiladi.",
      fizik="Asl kalit (4,77·10⁻¹⁰ m) to‘g‘ri edi. Yangi model: I = e/T_ayl = ev/(2πr), rₙ ∝ n², vₙ ∝ 1/n ⇒ Iₙ ∝ 1/n³.",
      mat="Yangi javob 3,9·10⁻⁵ A; ikkinchi usul — I₁ = 1,05·10⁻³ A ni 27 ga bo‘lish.",
      savol=("Bor modelida vodorod atomining birinchi orbitasi radiusi 0,53·10⁻¹⁰ m, undagi elektron tezligi 2,19·10⁶ m/s. "
             "Uchinchi orbitada aylanayotgan elektronni doiraviy tok deb qarab, shu tok kuchini toping. e = 1,6·10⁻¹⁹ C."),
      ifoda="1.6e-19*(2.19e6/3)/(2*pi*0.53e-10*9)", birlik="A",
      xatolar=[("1.6e-19*2.19e6/(2*pi*0.53e-10*9)", "radius o‘zgarishini hisobga olib, tezlikni o‘zgarmas deb olish (I ∝ 1/n²)"),
               ("1.6e-19*(2.19e6/3)/(2*pi*0.53e-10)", "tezlik kamayishini hisobga olib, radiusni o‘zgarmas deb olish (I ∝ 1/n)"),
               ("1.6e-19*(2.19e6/9)/(2*pi*0.53e-10*9)", "tezlikni ham n² ga teskari proporsional deb olish (I ∝ 1/n⁴)")],
      t2="(1.6e-19*2.19e6/(2*pi*0.53e-10))/27",
      y=Y("r₁ = 0,53·10⁻¹⁰ m, v₁ = 2,19·10⁶ m/s, n = 3, e = 1,6·10⁻¹⁹ C.",
          "Uchinchi orbitadagi elektron hosil qiladigan tok kuchi I₃.",
          "Elektron orbita bo‘ylab tekis aylanadi; orbitaning istalgan nuqtasidan har aylanish davrida bitta e zaryad o‘tadi. "
          "Bor modelida rₙ = r₁n², vₙ = v₁/n.",
          "I = e/T = ev/(2πr); r₃ = 9r₁, v₃ = v₁/3 ⇒ I₃ = I₁/27.",
          "r₃ = 4,77·10⁻¹⁰ m, v₃ = 7,3·10⁵ m/s. I₃ = 1,6·10⁻¹⁹·7,3·10⁵/(2π·4,77·10⁻¹⁰) ≈ 3,9·10⁻⁵ A. "
          "Tekshirish: I₁ ≈ 1,05·10⁻³ A, I₁/27 ≈ 3,9·10⁻⁵ A.",
          "Tok yo‘nalishi elektron harakatiga teskari. Bog‘lanishlarni darajalar orqali yozish (r ∝ n², v ∝ 1/n, T ∝ n³) "
          "javobni bir qatorda olish imkonini beradi."),
      rasm=ch(sv(480, 262,
                 C(150, 128, 108, fill="none", w=1.6), C(150, 128, 48, fill="none", w=1.6), C(150, 128, 12, fill="none", w=1.6),
                 C(150, 128, 4, fill=KQ, rang=KQ), C(232.7, 58.6, 6, rang=KV, fill=KV),
                 AR(232.7, 58.6, 199, 18.5, KV, "v₃", dx=-10, dy=8, anc="end"),
                 AR(67.3, 197.4, 44.8, 170.6, KI, "I", dx=-8, dy=4, anc="end"),
                 T(150, 158, "n = 1", fs=13), T(150, 194, "n = 2", fs=13), T(150, 254, "n = 3", fs=13),
                 T(285, 95, "r₁ = 0,53·10⁻¹⁰ m", anc="start", fs=14), T(285, 122, "v₁ = 2,19·10⁶ m/s", anc="start", fs=14),
                 T(285, 149, "I₃ = ?", anc="start", fs=14, rang=KI))))

# ------------------------------------------------------------------ 6 — murakkablashtirildi
_to = [(140 + (80 + 16 * math.sin(2 * a)) * math.cos(a), 122 - (80 + 16 * math.sin(2 * a)) * math.sin(a))
       for a in [2 * math.pi * i / 160 for i in range(161)]]
B.asl(6, "murakkablashtirildi", 4, "fzi_139", ["K1", "K6", "K8"], asl_daraja=1,
      integ="Bor modeli + de Broyl gipotezasi (zarralarning to‘lqin xossalari)",
      sabab="Asl savol vₙ = v₁/n ga son qo‘yish (1-daraja). De Broyl to‘lqin uzunligini so‘rash Bor postulatini to‘lqin "
            "nuqtayi nazaridan tushunishni (orbitaga butun son to‘lqin sig‘ishi) talab qiladi.",
      fizik="Asl kalit (1,09·10⁶ m/s) to‘g‘ri edi. Yangi model: λₙ = h/(mvₙ), vₙ = v₁/n; tekshiruv — 2πrₙ = nλₙ.",
      mat="Yangi javob 6,65·10⁻¹⁰ m; ikkinchi usul — λ₂ = 2πr₂/2 = 2π·4r₁/2 ≈ 6,66·10⁻¹⁰ m.",
      savol=("Bor modelida vodorod atomining birinchi orbitasidagi elektron tezligi 2,19·10⁶ m/s. Ikkinchi orbitadagi "
             "elektronning de Broyl to‘lqin uzunligini toping. h = 6,63·10⁻³⁴ J·s, mₑ = 9,1·10⁻³¹ kg."),
      ifoda="6.63e-34/(9.1e-31*2.19e6/2)", birlik="m",
      xatolar=[("6.63e-34/(9.1e-31*2.19e6)", "orbitadan qat’i nazar birinchi orbitadagi tezlikni olish"),
               ("6.63e-34/(9.1e-31*2.19e6*2)", "tezlikni n ga to‘g‘ri proporsional deb olish"),
               ("6.63e-34/(9.1e-31*2.19e6/4)", "tezlikni n² ga teskari proporsional deb olish (radius formulasi bilan adashtirish)")],
      t2="2*pi*0.53e-10*4/2",
      y=Y("v₁ = 2,19·10⁶ m/s, n = 2, h = 6,63·10⁻³⁴ J·s, mₑ = 9,1·10⁻³¹ kg.",
          "Ikkinchi orbitadagi elektronning de Broyl to‘lqin uzunligi λ₂.",
          "Har qanday harakatlanayotgan zarraga λ = h/p to‘lqin mos keladi. Bor modelida statsionar orbita — uzunligiga butun son "
          "de Broyl to‘lqini sig‘adigan orbita: 2πrₙ = nλₙ (Borning birinchi postulati).",
          "vₙ = v₁/n; λₙ = h/(mₑvₙ).",
          "v₂ = 1,095·10⁶ m/s; λ₂ = 6,63·10⁻³⁴/(9,1·10⁻³¹·1,095·10⁶) ≈ 6,65·10⁻¹⁰ m. "
          "Tekshirish: r₂ = 4r₁ = 2,12·10⁻¹⁰ m, 2πr₂/2 ≈ 6,66·10⁻¹⁰ m — mos.",
          "λₙ = 2πr₁n — to‘lqin uzunligi n ga chiziqli o‘sadi. Bor kvantlash sharti mvr = nh/(2π) aslida «orbitada turg‘un to‘lqin» shartidir."),
      rasm=ch(sv(460, 250,
                 C(140, 122, 80, fill="none", rang=KUL, w=1.4), PL(_to, rang=KV, w=2.2), C(140, 122, 5, fill=KQ, rang=KQ),
                 T(140, 240, "n = 2", fs=14),
                 T(270, 82, "v₁ = 2,19·10⁶ m/s", anc="start", fs=14), T(270, 108, "mₑ = 9,1·10⁻³¹ kg", anc="start", fs=14),
                 T(270, 134, "h = 6,63·10⁻³⁴ J·s", anc="start", fs=14), T(270, 164, "λ₂ = ?", anc="start", fs=14, rang=KV))))

# ------------------------------------------------------------------ 7 — murakkablashtirildi
B.asl(7, "murakkablashtirildi", 4, "fzi_139", ["K1", "K6", "K8"], asl_daraja=3,
      integ="Bor postulatlari + foton impulsi (fzi_136) + impulsning saqlanishi",
      sabab="Asl savol foton energiyasi tayyor berilgan holda p = E/c ga son qo‘yish (3-daraja); asl A (1,63 m/s) asoslanmagan. "
            "Endi foton energiyasi sathlardan topiladi va natijaning kichikligi fizik baholanadi.",
      fizik="Asl kalit (3,26 m/s) to‘g‘ri edi. Yangi model: 3 → 1 o‘tish, E = 12,09 eV, atom impulsi foton impulsiga teng va qarama-qarshi.",
      mat="Yangi javob 3,86 m/s; ikkinchi usul — p = h/λ, λ = 1240/12,09 nm.",
      savol=("Tinch turgan vodorod atomida elektron uchinchi sathdan birinchi sathga o‘tib, foton chiqardi. Atom qanday tezlik "
             "bilan tepiladi? Eₙ = −13,6/n² eV, atom massasi 1,67·10⁻²⁷ kg, c = 3·10⁸ m/s, 1 eV = 1,6·10⁻¹⁹ J."),
      ifoda="13.6*(1-1/9)*1.6e-19/3e8/1.67e-27", birlik="m/s",
      xatolar=[("13.6/9*1.6e-19/3e8/1.67e-27", "foton energiyasi deb faqat |E₃| = 1,51 eV ni olish"),
               ("2*13.6*(1-1/9)*1.6e-19/3e8/1.67e-27", "atom impulsini 2p deb olish (ko‘zgudan qaytgan yorug‘lik bilan adashtirish)"),
               ("sqrt(2*13.6*(1-1/9)*1.6e-19/1.67e-27)", "foton energiyasini atomning kinetik energiyasiga tenglash — impuls saqlanishini buzish")],
      t2="6.63e-34/(1240/(13.6*8/9)*1e-9)/1.67e-27",
      y=Y("O‘tish 3 → 1; Eₙ = −13,6/n² eV; atom massasi m = 1,67·10⁻²⁷ kg; boshda atom tinch.",
          "Atomning tepilish tezligi v.",
          "Foton chiqarish — «ichki portlash»: atom + foton sistemasining impulsi nol bo‘lib qoladi. Foton energiyasi sathlar farqiga teng "
          "(tepilish energiyasi juda kichik, uni e’tiborsiz qoldiramiz).",
          "E = E₃ − E₁; p_f = E/c; mv = p_f.",
          "E = 13,6(1 − 1/9) ≈ 12,09 eV ≈ 1,93·10⁻¹⁸ J; p = 1,93·10⁻¹⁸/3·10⁸ ≈ 6,45·10⁻²⁷ kg·m/s; v = 6,45·10⁻²⁷/1,67·10⁻²⁷ ≈ 3,86 m/s.",
          "Tepilish energiyasi mv²/2 ≈ 1,2·10⁻²⁶ J ≈ 7,8·10⁻⁸ eV — foton energiyasidan 10⁸ marta kichik, shuning uchun spektral "
          "chiziq deyarli siljimaydi. Bu yondashuvning to‘g‘riligini tasdiqlaydi."),
      rasm=ch(sv(480, 200,
                 sathlar(30, 110, [(50, "n = 3", None), (150, "n = 1", None)], fs=13),
                 AR(70, 55, 70, 144, KN), T(118, 185, "o‘tish", fs=13),
                 doira(290, 105, 18, "H"), foton(310, 105, 450, 105, matn="foton", dy=-16),
                 AR(270, 105, 205, 105, KV, "v = ?", dy=-12), T(290, 150, "boshda tinch", fs=13))))

# ------------------------------------------------------------------ 8 — murakkablashtirildi
B.asl(8, "murakkablashtirildi", 5, "fzi_142", ["K1", "K6", "K7", "K8"], asl_daraja=2,
      integ="Bog‘lanish energiyasi + massa va energiya bog‘lanishi (fzi_134) + energiya saqlanishi",
      sabab="Asl savol (⁴He bog‘lanish energiyasi) bitta formula (2-daraja); asl B (37,6 MeV) asoslanmagan. Endi yadroni "
            "nuklonlarga emas, ikkita murakkab bo‘lakka ajratish energiyasi so‘raladi — ortiqcha ma’lumot (m_p, m_n) tuzoq vazifasini bajaradi.",
      fizik="Asl kalit (28,3 MeV) to‘g‘ri edi. Yangi model: ajratish energiyasi = mahsulotlar va boshlang‘ich yadro tinchlik "
            "energiyalari farqi = E_bog‘(He) − 2E_bog‘(d).",
      mat="Yangi javob 23,8 MeV; ikkinchi usul — 28,29 − 2·2,226 = 23,84 MeV.",
      savol=("Geliy-4 yadrosini ikkita deytronga (²H yadrosiga) ajratish uchun eng kamida qancha energiya kerak? Yadro massalari: "
             "⁴He — 4,00151 m.a.b., ²H — 2,01355 m.a.b.; proton massasi 1,00728 m.a.b., neytronniki 1,00866 m.a.b.; "
             "1 m.a.b. ga 931,5 MeV energiya mos keladi."),
      ifoda="(2*2.01355-4.00151)*931.5", birlik="MeV",
      xatolar=[("(2*1.00728+2*1.00866-4.00151)*931.5", "geliy yadrosining to‘liq bog‘lanish energiyasi — yadro alohida nuklonlarga ajratilgan holat"),
               ("(2*1.00728+2*1.00866-4.00151)*931.5+2*(1.00728+1.00866-2.01355)*931.5",
                "deytronlarning bog‘lanish energiyasini ayirish o‘rniga qo‘shish (ishora xatosi)"),
               ("2*(1.00728+1.00866-2.01355)*931.5", "ikkita deytronning bog‘lanish energiyalari yig‘indisini olish")],
      t2="(2*1.00728+2*1.00866-4.00151)*931.5-2*(1.00728+1.00866-2.01355)*931.5",
      y=Y("m(⁴He) = 4,00151 m.a.b., m(²H) = 2,01355 m.a.b., m_p = 1,00728 m.a.b., m_n = 1,00866 m.a.b.",
          "⁴He → ²H + ²H jarayoni uchun eng kichik energiya E.",
          "Eng kichik energiya bo‘laklar tinch qolgan holga mos keladi; energiya saqlanishidan E = (Σm_mahsulot − m_boshl)c².",
          "E = (2m_d − m_He)·931,5 MeV; muqobil: E = E_bog‘(He) − 2E_bog‘(d).",
          "Δm = 2·2,01355 − 4,00151 = 0,02559 m.a.b.; E = 0,02559·931,5 ≈ 23,8 MeV. Tekshirish: E_bog‘(He) = 28,29 MeV, "
          "E_bog‘(d) = 2,23 MeV; 28,29 − 4,45 = 23,84 MeV.",
          "Yadroni istalgan bo‘laklarga ajratish energiyasi — bog‘lanish energiyalari farqi. Deytron juda bo‘sh bog‘langan, "
          "geliy-4 esa juda mustahkam: shuning uchun sintezda katta energiya ajraladi."),
      rasm=ch(sv(480, 190,
                 nuklon(79, 79), nuklon(101, 79, False), nuklon(79, 101, False), nuklon(101, 101), T(90, 138, "⁴He", fs=15),
                 AR(135, 90, 240, 90, S, "E = ?", dy=-12),
                 nuklon(299, 90), nuklon(321, 90, False), T(310, 128, "²H", fs=15),
                 nuklon(399, 90), nuklon(421, 90, False), T(410, 128, "²H", fs=15),
                 C(150, 168, 7, fill=PRO), T(162, 173, "proton", anc="start", fs=13),
                 C(260, 168, 7, fill=ICH), T(272, 173, "neytron", anc="start", fs=13))))

# ------------------------------------------------------------------ 9 — murakkablashtirildi
B.asl(9, "murakkablashtirildi", 4, "fzi_142", ["K1", "K2", "K8"], asl_daraja=1,
      integ="Bog‘lanish energiyasi + massa va energiya bog‘lanishi (fzi_134); atom va yadro massalari farqi",
      sabab="Asl savol (492/56) — bitta bo‘lish (1-daraja). Endi bog‘lanish energiyasi atom massalaridan hisoblanadi: elektronlar "
            "massasi ikki tomonda qisqarishini sezish (vodorod atomi massasidan foydalanish) talab etiladi.",
      fizik="Asl kalit (8,79 MeV/nuklon) to‘g‘ri edi. Yangi model: Δm = Z·m(¹H) + N·m_n − m(atom); 26 ta elektron ikki tomonda ham bor.",
      mat="Yangi javob 8,79 MeV/nuklon (492,2 MeV / 56); ikkinchi usul — Δm joulga o‘tkazilib, E = Δmc².",
      savol=("Temir-56 (Z = 26) atomining massasi 55,93494 m.a.b., vodorod-1 atomining massasi 1,00783 m.a.b., neytron massasi "
             "1,00866 m.a.b.; 1 m.a.b. ga 931,5 MeV energiya mos keladi. Temir-56 yadrosining solishtirma bog‘lanish energiyasini toping."),
      ifoda="(26*1.00783+30*1.00866-55.93494)*931.5/56", birlik="MeV/nuklon",
      xatolar=[("(26*1.00783+30*1.00866-55.93494)*931.5/26", "bog‘lanish energiyasini nuklonlar soniga emas, protonlar soniga bo‘lish"),
               ("(26*1.00783+30*1.00866-55.93494)*931.5/30", "bog‘lanish energiyasini neytronlar soniga bo‘lish"),
               ("(26*1.00783+30*1.00866-55.93494)*931.5", "to‘liq bog‘lanish energiyasini solishtirma energiya deb olish")],
      t2="(26*1.00783+30*1.00866-55.93494)*1.66054e-27*(3e8)**2/1.6e-13/56",
      y=Y("Z = 26, A = 56 (N = 30); m(⁵⁶Fe atomi) = 55,93494 m.a.b., m(¹H atomi) = 1,00783 m.a.b., m_n = 1,00866 m.a.b.",
          "Solishtirma bog‘lanish energiyasi ε = E_bog‘/A.",
          "Bog‘lanish energiyasi — yadroni nuklonlarga ajratish uchun kerak bo‘lgan energiya; u massa defektiga mos keladi. "
          "Atom massasida 26 ta elektron bor; Z ta vodorod atomi ham 26 ta elektronni o‘z ichiga oladi — elektronlar massasi qisqaradi.",
          "Δm = Z·m(¹H) + N·m_n − m(atom); E_bog‘ = Δm·931,5 MeV; ε = E_bog‘/A.",
          "Δm = 26,20358 + 30,25980 − 55,93494 = 0,52844 m.a.b.; E_bog‘ = 0,52844·931,5 ≈ 492 MeV; ε = 492/56 ≈ 8,79 MeV/nuklon.",
          "Jadvallarda odatda atom massalari beriladi: proton o‘rniga vodorod atomi massasini olish elektronlar hisobini avtomatik "
          "to‘g‘rilaydi. ⁵⁶Fe — solishtirma bog‘lanish energiyasi eng katta yadrolardan biri."),
      rasm=ch(sv(480, 170,
                 R(20, 45, 190, 80, fill=ICH, rx=8), T(115, 78, "26 · m(¹H atomi)", fs=14), T(115, 105, "+ 30 · mₙ", fs=14),
                 AR(218, 85, 292, 85, S, "Δm = ?", dx=-37, dy=24),
                 R(300, 45, 160, 80, fill=ICH, rx=8), T(380, 80, "⁵⁶Fe atomi", fs=14), T(380, 105, "55,93494 m.a.b.", fs=13),
                 T(240, 155, "ε = E_bog‘ / A = ?", fs=14))))

# ------------------------------------------------------------------ 10 — murakkablashtirildi
B.asl(10, "murakkablashtirildi", 5, "fzi_141", ["K3", "K7", "K8"], asl_daraja=1,
      integ="Radioaktiv yemirilish qonuni + parallel jarayonlar (tibbiyotda radioizotoplar)",
      sabab="Asl savol uchta yarim yemirilish davrini sanash (1-daraja); asl B (66,7 %) asoslanmagan. Endi ikki mustaqil "
            "eksponensial jarayon (yemirilish va biologik chiqarilish) birgalikda ishlaydi — ularning ulushlari ko‘paytiriladi.",
      fizik="Asl kalit (87,5 %) to‘g‘ri edi. Yangi model: N = N₀·2^(−t/T)·2^(−t/T_b), samarali davr 1/T_ef = 1/T + 1/T_b = 1/6 sutka⁻¹.",
      mat="Yangi javob 6,25 %; ikkinchi usul — T_ef = 6 sutka, 24 sutka = 4 davr, (1/2)⁴.",
      savol=("Qalqonsimon bez tekshiruvida bemorga yod-131 preparati yuborildi. Yod-131 ning yarim yemirilish davri 8 sutka. "
             "Bundan tashqari, organizm yodni biologik yo‘l bilan chiqaradi: faqat shu jarayon bo‘lganda organizmdagi yod miqdori "
             "har 24 sutkada ikki marta kamayar edi. 24 sutkadan keyin organizmda boshlang‘ich radioaktiv yod yadrolarining "
             "necha foizi qoladi?"),
      ifoda="100*2**(-24/8)*2**(-24/24)", birlik="%",
      xatolar=[("100*2**(-24/8)", "biologik chiqarilishni hisobga olmaslik — faqat radioaktiv yemirilish"),
               ("100*2**(-24/(8+24))", "ikki jarayonning davrlarini qo‘shib, «umumiy davr» 32 sutka deb olish"),
               ("(100*2**(-3)+100*2**(-1))/2", "ikki jarayon natijalarining o‘rtachasini olish")],
      t2="100*2**(-24/(1/(1/8+1/24)))",
      y=Y("Yarim yemirilish davri T = 8 sutka, biologik yarim chiqarilish davri T_b = 24 sutka, t = 24 sutka.",
          "Organizmda qolgan radioaktiv yod ulushi N/N₀.",
          "Har bir yadro ikki yo‘l bilan «yo‘qoladi»: yemiriladi yoki organizmdan chiqariladi. Jarayonlar bir-biriga bog‘liq emas, "
          "shuning uchun qolish ehtimollari ko‘paytiriladi.",
          "N/N₀ = 2^(−t/T)·2^(−t/T_b); teng kuchli yozuv: 1/T_ef = 1/T + 1/T_b.",
          "2^(−24/8) = 1/8, 2^(−24/24) = 1/2 ⇒ N/N₀ = 1/16 = 6,25 %. Tekshirish: T_ef = 1/(1/8 + 1/24) = 6 sutka, 24/6 = 4 davr, (1/2)⁴ = 6,25 %.",
          "Parallel kamayish jarayonlarida tezliklar (1/T) qo‘shiladi, davrlar emas. Samarali davr eng qisqa davrdan ham kichik — bu tekshiruv mezoni."),
      rasm=ch(sv(480, 190,
                 R(170, 45, 140, 80, fill=ICH, rx=16), T(240, 80, "organizm", fs=15), T(240, 106, "¹³¹I", fs=14),
                 AR(165, 85, 40, 85, KN), T(102, 74, "yemirilish", fs=13, rang=KN), T(102, 106, "T = 8 sutka", fs=13),
                 AR(315, 85, 440, 85, S), T(378, 74, "chiqarilish", fs=13), T(378, 106, "T_b = 24 sutka", fs=13),
                 T(240, 165, "t = 24 sutka:  N/N₀ = ?", fs=14))))

# ------------------------------------------------------------------ 11 — murakkablashtirildi
B.asl(11, "murakkablashtirildi", 4, "fzi_141", ["K5", "K3", "K2", "K8"], asl_daraja=3,
      integ="Radioaktiv yemirilish qonuni + radiouglerod usuli (eksperimental o‘lchash, normallashtirish)",
      sabab="Asl savolda faollik nisbati tayyor berilgan (3-daraja). Endi o‘lchash natijalari har xil massali namunalar uchun "
            "berilgan: avval solishtirma faollikka (1 g ga) keltirish kerak — haqiqiy laboratoriya vaziyati.",
      fizik="Asl kalit (22 900 yil) to‘g‘ri edi. Yangi model: solishtirma faollik ∝ ¹⁴C yadrolari ulushi; 16/(10/5) = 8 = 2³.",
      mat="Yangi javob 17 190 yil ≈ 17 200 yil; ikkinchi usul — t = 3T.",
      savol=("Tirik daraxtdan olingan 1 g uglerod hisoblagichda minutiga 16 ta ¹⁴C yemirilishini qayd ettiradi. Qadimiy yog‘ochdan "
             "olingan 5 g uglerodli namuna xuddi shunday sharoitda minutiga 10 ta yemirilishni qayd ettiradi. ¹⁴C ning yarim "
             "yemirilish davri 5730 yil. Namunaning yoshini toping."),
      ifoda="5730*log2(16/(10/5))", birlik="yil",
      xatolar=[("5730*log2(16/10)", "namunalar massasi har xil ekanini hisobga olmay, umumiy hisoblarni solishtirish"),
               ("5730*log(16/(10/5))", "log₂ o‘rniga natural logarifmni olish (t = T·ln 8)"),
               ("5730*16/(10/5)", "faollik nisbatini o‘tgan davrlar soni deb olish (chiziqli qonun)")],
      t2="3*5730",
      y=Y("Tirik namuna: 1 g da 16 ta/min; qadimiy namuna: 5 g da 10 ta/min; T = 5730 yil.",
          "Namunaning yoshi t.",
          "Tirik organizmda ¹⁴C ulushi o‘zgarmas; organizm o‘lgach ¹⁴C yangilanmaydi va eksponensial kamayadi. Faollik ¹⁴C yadrolari "
          "soniga proporsional, shuning uchun solishtirish 1 g uglerodga keltirilgan faolliklar orqali bo‘ladi.",
          "a = A/m; a₀/a = 2^(t/T) ⇒ t = T·log₂(a₀/a).",
          "Qadimiy namunada a = 10/5 = 2 ta/(min·g). a₀/a = 16/2 = 8 = 2³ ⇒ t = 3·5730 = 17 190 yil ≈ 17 200 yil.",
          "O‘lchashda doim bir xil miqdordagi moddaga (solishtirma faollikka) keltiring. Nisbat 2 ning darajasi bo‘lmasa, logarifm "
          "asosini adashtirmang: t = T·log₂(a₀/a)."),
      rasm=ch(sv(480, 210,
                 *[R(x + 60, 30, 80, 30, fill="#fff") + T(x + 100, 51, s, fs=14) + L(x + 100, 60, x + 100, 92)
                   + hisoblagich(x + 45, 92) + AR(x + 100, 160, x + 100, 132, KN) + R(x + 55, 162, 90, 14, fill=ICH)
                   + T(x + 100, 198, m, fs=13)
                   for x, s, m in ((15, "16 ta/min", "1 g (tirik daraxt)"), (255, "10 ta/min", "5 g (qadimiy namuna)"))])))

# ------------------------------------------------------------------ 12 — murakkablashtirildi (grafik saqlandi)
B.asl(12, "murakkablashtirildi", 4, "fzi_141", ["K4", "K1", "K8"], asl_daraja=3,
      integ="Grafik tahlil + radioaktiv yemirilish qonuni",
      sabab="Asl savol (10 soatda qolgan ulush) — davrni grafikdan olib, uni 5 marta ikkiga bo‘lish (3-daraja). Endi oraliqda "
            "yemirilgan ulush so‘raladi: ikki paytdagi qiymatlar ayirmasini topish va grafik chegarasidan tashqariga qonun bo‘yicha chiqish kerak.",
      fizik="Grafik saqlandi (T = 2 soat). Asl kalit (3,12 %) to‘g‘ri edi. Yangi javob: N(4) − N(10) = 25 % − 3,125 % = 21,875 %.",
      mat="Yangi javob 21,9 %; ikkinchi usul — 25 %·(1 − 2⁻³).",
      savol=("Radioaktiv namunadagi yadrolar sonining vaqtga bog‘liqlik grafigi (boshlang‘ich sonning foizlarida) berilgan. "
             "4-soatdan 10-soatgacha bo‘lgan vaqt oralig‘ida yemirilgan yadrolar soni boshlang‘ich yadrolar sonining necha foizini tashkil etadi?"),
      ifoda="100*(2**(-4/2)-2**(-10/2))", birlik="%",
      xatolar=[("100*2**(-10/2)", "10-soatda qolgan yadrolar ulushi, yemirilganlar emas"),
               ("100*2**(-6/2)", "6 soatlik oraliqda qolgan ulushni (1/2)³ ni boshlang‘ich songa nisbatan yemirilgan ulush deb olish"),
               ("100*(1-2**(-6/2))", "oraliqda yemirilganlarni boshlang‘ich songa emas, 4-soatdagi songa nisbatan olish")],
      t2="25*(1-1/8)",
      y=Y("Grafik: N(0) = 100 %, N(2) = 50 %, N(4) = 25 % — yarim yemirilish davri T = 2 soat.",
          "4–10 soat oralig‘ida yemirilgan yadrolar ulushi (N₀ ga nisbatan).",
          "Yadrolar soni eksponensial kamayadi; grafik 8 soatgacha berilgan, 10-soat uchun qonundan foydalaniladi. Oraliqda "
          "yemirilganlar — oraliq boshi va oxiridagi yadrolar soni ayirmasi.",
          "N(t) = N₀·2^(−t/T); ΔN = N(4) − N(10).",
          "N(4) = 100/4 = 25 %; N(10) = 100/2⁵ = 3,125 %. ΔN = 25 − 3,125 ≈ 21,9 %. Tekshirish: 4-soatdan keyin 3 ta davr, 25 %·(1 − 1/8) = 21,875 %.",
          "Avval grafikdan davrni oling va bir nechta nuqtada tekshiring (2 soat, 4 soat, 6 soat). «Kimga nisbatan foiz?» savolini "
          "doim aniq belgilang: N₀ ga yoki oraliq boshidagi songa."))

# ------------------------------------------------------------------ 13 — murakkablashtirildi
B.asl(13, "murakkablashtirildi", 4, "fzi_140", ["K1", "K6", "K2"], asl_daraja=3,
      integ="Radioaktiv siljish qoidalari + molekulyar fizika (mol, normal sharoitdagi molyar hajm)",
      sabab="Asl savol (β⁻ soni) to‘g‘ri va yaxshi, lekin standart algoritm (3-daraja). Unga α-zarralar geliy atomiga aylanishi "
            "va to‘plangan geliy hajmi qo‘shildi — har ikki saqlanish qonunidan olingan son (α va β soni) birgalikda tekshiriladi.",
      fizik="Asl kalit (6 ta β⁻) to‘g‘ri edi. Yangi qism: 8 ta α ⇒ 1 mmol uranda 8 mmol He; V = 8·10⁻³·22,4 L = 179 sm³.",
      mat="Ikkinchi usul: (238 − 206)/4 = 8; 8·22,4 = 179,2 sm³.",
      savol=("Uran-238 (Z = 92) bir necha α- va β⁻-yemirilishdan so‘ng barqaror qo‘rg‘oshin-206 (Z = 82) ga aylanadi. Har bir "
             "α-zarra keyinchalik ikkita elektron biriktirib, geliy atomiga aylanadi. Bitta yadroning yemirilish zanjirida nechta "
             "β⁻-yemirilish bo‘ladi va 1 mmol uran-238 to‘liq qo‘rg‘oshinga aylanganda normal sharoitda qancha hajmli geliy to‘planadi? "
             "V_m = 22,4 L/mol."),
      var={"A": "8 ta; 134 sm³", "B": "10 ta; 179 sm³", "C": "6 ta; 179 sm³", "D": "6 ta; 134 sm³"}, kalit="C",
      tekshiruv="(238-206)/4*1e-3*22.4*1000", t2="8*22.4",
      xato={"A": "α va β⁻ yemirilishlar sonini almashtirib yuborish (8 ta β⁻, 6 ta α)",
            "B": "β⁻ sonini zaryadlar farqi 92 − 82 = 10 deb olish — α-yemirilish zaryadni 2 ga kamaytirishini unutish",
            "D": "geliy miqdorini β⁻-yemirilishlar soni (6 mmol) bo‘yicha hisoblash"},
      y=Y("²³⁸U (Z = 92) → ²⁰⁶Pb (Z = 82); ν(U) = 1 mmol; V_m = 22,4 L/mol.",
          "β⁻-yemirilishlar soni va to‘plangan geliy hajmi.",
          "α-yemirilishda A 4 ga, Z 2 ga kamayadi; β⁻-yemirilishda A o‘zgarmaydi, Z 1 ga ortadi (massa soni va zaryad saqlanishi). "
          "Har bir α-zarra — bitta geliy atomi.",
          "n_α = ΔA/4; Z_oxir = Z₀ − 2n_α + n_β; V = n_α·ν·V_m.",
          "n_α = (238 − 206)/4 = 8; 92 − 16 + n_β = 82 ⇒ n_β = 6. Geliy: 8·1 mmol = 8 mmol; V = 8·10⁻³·22,4 L ≈ 0,179 L = 179 sm³.",
          "Massa soni faqat α ga bog‘liq — avval α sonini toping, keyin zaryad balansidan β⁻ sonini. Uran rudalarida geliy "
          "to‘planishi aynan shu bilan tushuntiriladi."),
      rasm=ch(sv(480, 210,
                 R(20, 40, 112, 44, fill=ICH, rx=6), T(76, 68, "²³⁸U (Z = 92)", fs=14),
                 AR(137, 62, 328, 62, S), T(232, 50, "α, β⁻ yemirilishlar zanjiri", fs=13),
                 R(335, 40, 125, 44, fill=ICH, rx=6), T(397, 68, "²⁰⁶Pb (Z = 82)", fs=14),
                 AR(232, 70, 232, 126, KV, "α", dx=12, dy=-18, anc="start"),
                 R(182, 130, 100, 60, fill=ICH, rx=6), T(232, 166, "He", fs=15), T(296, 166, "V = ?", anc="start", fs=14),
                 T(76, 112, "1 mmol", fs=14))))

# ------------------------------------------------------------------ 14 — murakkablashtirildi
B.asl(14, "murakkablashtirildi", 4, "fzi_140", ["K1", "K7", "K8"], asl_daraja=2,
      integ="Yadro tarkibi + radioaktiv siljish qoidalari; invariant (N − Z) orqali yechish",
      sabab="Asl savol (neytronlar soni) — siljish qoidalarini to‘g‘ridan to‘g‘ri qo‘llash (2-daraja). Endi N − Z ayirma "
            "so‘raladi: α-yemirilish uni o‘zgartirmasligini, har β⁻ uni 2 ga kamaytirishini anglash kerak.",
      fizik="Asl kalit (134 ta) to‘g‘ri edi. Yangi javob: ²²⁰Rn da N − Z = 134 − 86 = 48.",
      mat="Ikkinchi usul: 142 − 90 − 2·2 = 48.",
      savol=("Toriy-232 (Z = 90) yadrosi ketma-ket uchta α- va ikkita β⁻-yemirilishga uchradi. Hosil bo‘lgan yadroda neytronlar "
             "soni protonlar sonidan nechtaga ko‘p?"),
      ifoda="(232-3*4)-2*(90-3*2+2)", birlik="ta",
      xatolar=[("232-2*90", "yemirilishlar N − Z ayirmani o‘zgartirmaydi deb, boshlang‘ich 142 − 90 ni olish"),
               ("(232-90-90)-2", "β⁻-yemirilishda faqat Z ortadi deb, neytronlar kamayishini unutish"),
               ("(232-90-90)+4", "β⁻-yemirilishda neytron hosil bo‘ladi deb, ishorani teskari olish")],
      t2="(232-2*90)-2*2",
      y=Y("²³²Th: Z = 90, N = 142; 3 ta α va 2 ta β⁻.",
          "Hosil bo‘lgan yadroda N − Z.",
          "α-zarra 2 proton va 2 neytrondan iborat: u N ni ham, Z ni ham 2 ga kamaytiradi. β⁻-yemirilishda yadro ichida neytron protonga aylanadi: N 1 ga kamayadi, Z 1 ga ortadi.",
          "Δ(N − Z)_α = 0; Δ(N − Z)_β = −2.",
          "Boshida N − Z = 142 − 90 = 52. Uchta α buni o‘zgartirmaydi, ikkita β⁻ 4 ga kamaytiradi: 52 − 4 = 48. "
          "Tekshirish: A = 220, Z = 86 (radon-220), N = 134; 134 − 86 = 48.",
          "Qaysi kattalik qaysi jarayonda saqlanishini (invariantni) topish hisobni keskin qisqartiradi."),
      rasm=ch(sv(480, 110,
                 *[R(x - 25, 30, 50, 34, fill=ICH, rx=6) + T(x, 52, s, fs=13)
                   for x, s in ((32, "²³²Th"), (116, "?"), (200, "?"), (284, "?"), (368, "?"), (452, "X"))],
                 *[AR(x + 27, 47, x + 56, 47, S) + T(x + 42, 38, s, fs=13)
                   for x, s in ((32, "α"), (116, "α"), (200, "α"), (284, "β⁻"), (368, "β⁻"))],
                 T(32, 86, "Z = 90", fs=12), T(452, 86, "N − Z = ?", fs=12))))

# ------------------------------------------------------------------ 15 — murakkablashtirildi
B.asl(15, "murakkablashtirildi", 4, "fzi_141", ["K3", "K6", "K2"], asl_daraja=3,
      integ="Faollik + issiqlik quvvati (energiya saqlanishi, fzi_057 modda miqdori)",
      sabab="Asl savol (A = λN) uch qadamli standart hisob (3-daraja); asl D (1,83·10¹⁰ Bq) asoslanmagan. Endi faollik "
            "orqali preparatning issiqlik quvvati so‘raladi — radioaktivlikning energetik oqibati.",
      fizik="Asl kalit (3,65·10¹⁰ Bq) to‘g‘ri edi. Yangi model: har sekundda A ta α-zarra E_α energiyani issiqlikka aylantiradi: P = A·E_α.",
      mat="Yangi javob 0,0279 W; ikkinchi usul — P = N·E_α·ln 2/T.",
      savol=("Yangi tozalangan 1 g radiy-226 preparati kalorimetrga joylashtirildi. Har bir yemirilishda chiquvchi α-zarraning kinetik "
             "energiyasi 4,78 MeV, u kalorimetrda to‘liq yutiladi. Yarim yemirilish davri 1600 yil, 1 yil = 3,16·10⁷ s, "
             "N_A = 6,02·10²³ mol⁻¹, 1 MeV = 1,6·10⁻¹³ J. α-nurlanish hisobiga ajraladigan issiqlik quvvatini toping "
             "(qiz izotoplarning yemirilishi va yadro tepilishi hisobga olinmasin)."),
      ifoda="log(2)*6.02e23/226/(1600*3.16e7)*4.78*1.6e-13", birlik="W",
      xatolar=[("6.02e23/226/(1600*3.16e7)*4.78*1.6e-13", "yemirilish doimiysini λ = ln 2/T o‘rniga 1/T deb olish"),
               ("log(2)*6.02e23/(1600*3.16e7)*4.78*1.6e-13", "1 g dagi yadrolar sonini topishda molyar massaga bo‘lishni unutish"),
               ("log(2)*6.02e23/226/(1600*3.16e7)*4.78*1.6e-19", "MeV ni joulga o‘tkazishda 1 eV = 1,6·10⁻¹⁹ J ni olish (10⁶ ni unutish)")],
      t2="(6.02e23/226)*4.78*1.6e-13/((1600*3.16e7)/log(2))",
      y=Y("m = 1 g, M = 226 g/mol, T = 1600 yil = 5,06·10¹⁰ s, E_α = 4,78 MeV.",
          "Issiqlik quvvati P.",
          "Preparat faolligi A — sekundiga yemirilishlar soni. Har yemirilishdagi α-zarra energiyasi to‘liq ichki energiyaga aylanadi, "
          "demak quvvat P = A·E_α.",
          "N = mN_A/M; A = λN = N·ln 2/T; P = A·E_α.",
          "N = 6,02·10²³/226 ≈ 2,66·10²¹; λ = 0,693/5,06·10¹⁰ ≈ 1,37·10⁻¹¹ s⁻¹; A ≈ 3,65·10¹⁰ Bq. "
          "P = 3,65·10¹⁰·4,78·1,6·10⁻¹³ ≈ 0,0279 W.",
          "Kichik bo‘lib ko‘rinsa ham, bu quvvat ming yillar davomida deyarli o‘zgarmaydi: bitta gramm radiy bir yilda ~8,8·10⁵ J "
          "issiqlik beradi. Radioizotop termoelektr generatorlari shu tamoyilga asoslangan."),
      rasm=ch(sv(420, 230,
                 idish(80, 50, 240, 140, suv_h=110, fill=SUYUQ), L(300, 30, 300, 165, w=3), C(300, 170, 7, fill=KQ, rang=KQ),
                 T(312, 38, "termometr", anc="start", fs=12), R(170, 140, 60, 30, fill=KUL), T(200, 160, "Ra", fs=13),
                 AR(200, 138, 200, 108, KV), AR(232, 145, 258, 122, KV), AR(168, 145, 142, 122, KV), T(258, 112, "α", fs=14, rang=KV),
                 T(210, 218, "m = 1 g,  E_α = 4,78 MeV,  P = ?", fs=14))))

# ------------------------------------------------------------------ 16 — murakkablashtirildi
B.asl(16, "murakkablashtirildi", 5, "fzi_143", ["K3", "K6", "K7", "K8"], asl_daraja=2,
      integ="Yadro reaksiyasining energiya chiqishi + impuls va energiya saqlanishi (vektorlar uchburchagi)",
      sabab="Asl savol energiya chiqishini topish (2-daraja); asl A (3,75 MeV) asoslanmagan. Endi Kokroft–Uolton tajribasi "
            "vaziyati: proton energiyasi va reaksiya energiyasidan α-zarralar orasidagi burchak topiladi — energiya va impuls "
            "saqlanishi birgalikda qo‘llanadi.",
      fizik="Asl kalit (17,4 MeV) to‘g‘ri edi. Yangi model: E_α = (Q + K_p)/2; impulslar uchburchagi: p_p = 2p_α·cos(θ/2).",
      mat="Yangi javob 170,5°; ikkinchi usul — tg(θ/2) = √(p_α² − p_p²/4)/(p_p/2).",
      savol=("Kokroft va Uolton tajribasida kinetik energiyasi 1 MeV bo‘lgan proton tinch turgan ⁷Li yadrosiga urilib, "
             "⁷Li + ¹H → 2·⁴He reaksiyasi sodir bo‘ldi. Hosil bo‘lgan ikki α-zarra proton yo‘nalishiga nisbatan simmetrik "
             "uchib ketdi. α-zarralar trayektoriyalari orasidagi burchakni toping. Atom massalari: ⁷Li — 7,01601, ¹H — 1,00783, "
             "⁴He — 4,00260 m.a.b.; 1 m.a.b. — 931,5 MeV; m_α ≈ 4m_p deb oling."),
      ifoda="2*degrees(acos(1/(2*sqrt(4*((7.01601+1.00783-2*4.00260)*931.5+1)/2))))",
      yoz=lambda x: f(x, 4) + "°",
      xatolar=[("180", "proton impulsini hisobga olmaslik: α-zarralar qarama-qarshi uchadi deb hisoblash"),
               ("2*degrees(acos(1/sqrt(4*((7.01601+1.00783-2*4.00260)*931.5+1)/2)))",
                "impulslar uchburchagida p_p = p_α·cos(θ/2) deb, 2 ni unutish"),
               ("90", "teng massali zarralarning elastik to‘qnashuvidagi 90° qoidasini noelastik reaksiyaga qo‘llash")],
      t2="2*degrees(atan(2*sqrt(4*((7.01601+1.00783-2*4.00260)*931.5+1)/2-0.25)))",
      y=Y("K_p = 1 MeV; massalar ⁷Li — 7,01601, ¹H — 1,00783, ⁴He — 4,00260 m.a.b.; m_α = 4m_p; α-zarralar simmetrik.",
          "α-zarralar trayektoriyalari orasidagi burchak θ.",
          "Reaksiyada energiya va impuls saqlanadi. Ajralgan energiya Q proton energiyasiga qo‘shilib, ikki α-zarraga teng bo‘linadi "
          "(simmetriya). Impulslar: p⃗_p = p⃗_α1 + p⃗_α2 — teng yonli uchburchak.",
          "Q = Δm·931,5 MeV; E_α = (Q + K_p)/2; p = √(2mE); p_p = 2p_α·cos(θ/2) ⇒ cos(θ/2) = √(m_pK_p)/(2√(m_αE_α)).",
          "Q = (8,02384 − 8,00520)·931,5 ≈ 17,36 MeV; E_α = (17,36 + 1)/2 ≈ 9,18 MeV. cos(θ/2) = √(1·1)/(2√(4·9,18)) ≈ 0,0825 ⇒ "
          "θ/2 ≈ 85,3°, θ ≈ 170,5°.",
          "Chegaraviy holat: K_p → 0 bo‘lsa θ → 180° (tinch sistemadagi «portlash»). Natija 180° ga yaqin, chunki protonning "
          "impulsi α-zarralarnikidan ancha kichik — Vilson kamerasi fotosuratlarida shunday ko‘rinadi."),
      rasm=ch(sv(480, 230,
                 doira(55, 115, 9, "p", fs=12, fill=PRO), AR(68, 115, 170, 115, KV, "K = 1 MeV", dy=-12),
                 doira(230, 115, 16, "Li", fill=PRO, fs=13), T(222, 152, "⁷Li (tinch)", anc="end", fs=13),
                 nuqtali(248, 115, 430, 115),
                 AR(246, 113, 286, 20, KV, "α", dx=12, dy=8, anc="start"), AR(246, 117, 286, 210, KV, "α", dx=12, dy=0, anc="start"),
                 yoy(246, 115, 32, -67, 67), T(300, 104, "θ = ?", anc="start", fs=14))))

# ------------------------------------------------------------------ 17 — murakkablashtirildi
B.asl(17, "murakkablashtirildi", 4, "fzi_143", ["K1", "K6", "K8"], asl_daraja=2,
      integ="Yadro bo‘linishi + massa va energiya orasidagi bog‘lanish (fzi_134) + modda miqdori",
      sabab="Asl savol (1 g dagi energiya) ikki qadamli standart hisob (2-daraja). Endi shu energiyaga mos massa kamayishi "
            "so‘raladi — E = mc² ni yadro energetikasiga tatbiq etish va natijaning fizik ma’nosini baholash.",
      fizik="Asl kalit (8,2·10¹⁰ J) to‘g‘ri edi. Yangi model: Δm = E/c²; nisbiy kamayish 200/(235·931,5) ≈ 0,09 %.",
      mat="Yangi javob 0,911 mg; ikkinchi usul — har bo‘linishda 200/931,5 = 0,215 m.a.b., ulush 0,215/235.",
      savol=("Bitta uran-235 yadrosi bo‘linganda 200 MeV energiya ajraladi. 1 g uran-235 to‘liq bo‘linganda reaksiya mahsulotlarining "
             "tinchlikdagi umumiy massasi boshlang‘ich zarralar (uran va yutilgan neytronlar) massasidan qanchaga kam bo‘ladi? "
             "N_A = 6,02·10²³ mol⁻¹, 1 MeV = 1,6·10⁻¹³ J, c = 3·10⁸ m/s."),
      ifoda="6.02e23/235*200*1.6e-13/9e16*1e6", birlik="mg",
      xatolar=[("2*6.02e23/235*200*1.6e-13/9e16*1e6", "E = mc² o‘rniga kinetik energiya kabi E = mc²/2 formulasini qo‘llash"),
               ("6.02e23*200*1.6e-13/9e16*1e6", "yadrolar sonini topishda molyar massaga bo‘lishni unutish"),
               ("6.02e23/235*200*1.6e-13/9e16*1e9", "kilogrammni milligrammga o‘tkazishda 10⁶ o‘rniga 10⁹ ga ko‘paytirish")],
      t2="1000*(200/931.5)/235",
      y=Y("m = 1 g ²³⁵U, M = 235 g/mol, bitta bo‘linishda E₁ = 200 MeV, c = 3·10⁸ m/s.",
          "Massa kamayishi Δm.",
          "Bo‘linishda ajralgan energiya mahsulotlarning kinetik energiyasi va nurlanishga o‘tadi; tinchlik massasi esa shu energiyaga "
          "mos ravishda kamayadi (massa va energiya ekvivalentligi).",
          "N = mN_A/M; E = N·E₁; Δm = E/c².",
          "N = 6,02·10²³/235 ≈ 2,56·10²¹; E ≈ 2,56·10²¹·3,2·10⁻¹¹ ≈ 8,2·10¹⁰ J; Δm = 8,2·10¹⁰/9·10¹⁶ ≈ 9,11·10⁻⁷ kg = 0,911 mg.",
          "Massaning atigi ~0,09 % qismi energiyaga aylanadi, lekin bu kimyoviy yonishdagidan millionlab marta ko‘p. "
          "Δm boshlang‘ich massadan katta chiqsa (masalan, yuzlab mg) — hisobda xato bor."),
      rasm=ch(sv(480, 200,
                 doira(35, 100, 9, "n", fs=12), AR(47, 100, 112, 100, KV),
                 doira(145, 100, 26, "²³⁵U", fill=PRO, fs=13), AR(176, 100, 250, 100, S), T(213, 88, "200 MeV", fs=13),
                 doira(300, 62, 18, "X₁", fill=PRO, fs=13), doira(300, 140, 16, "X₂", fill=PRO, fs=13),
                 *[doira(x, y, 8, "n", fs=11) for x, y in ((388, 74), (400, 104), (388, 134))],
                 AR(320, 100, 376, 78, KV), AR(320, 104, 388, 104, KV), AR(320, 108, 376, 130, KV),
                 T(240, 188, "m(²³⁵U) = 1 g  →  Δm = ?", fs=14))))

# ------------------------------------------------------------------ 18 — saqlandi
B.asl(18, "saqlandi", 4, "fzi_143", ["K3", "K6", "K2"], asl_daraja=4,
      integ="Yadro energetikasi + FIK va quvvat (fzi_041)",
      fizik="Model to‘g‘ri: elektr quvvati FIK orqali reaktorning issiqlik quvvatiga o‘tkaziladi; har bir adashtiruvchi aniq xatoga mos.",
      mat=f"{TO}: 3,19 kg; ikkinchi usul — sutkalik elektr energiyasi 8,64·10¹³ J, issiqlik 2,62·10¹⁴ J.",
      t2="(1e9*86400/0.33)/(8.2e10*1000)",
      y=Y("P_el = 1000 MW, η = 33 %, t = 1 sutka = 86 400 s; 1 g ²³⁵U dan 8,2·10¹⁰ J.",
          "Bir sutkada sarflanadigan uran-235 massasi.",
          "AES da yadro energiyasi avval issiqlikka, keyin bug‘ turbinasi va generator orqali elektr energiyasiga aylanadi; "
          "FIK foydali (elektr) energiyaning reaktorda ajralgan issiqlikka nisbati.",
          "P_iss = P_el/η; Q = P_iss·t; m = Q/q (q = 8,2·10¹⁰ J/g).",
          "P_iss = 1000/0,33 ≈ 3030 MW; Q = 3,03·10⁹·86 400 ≈ 2,62·10¹⁴ J; m = 2,62·10¹⁴/8,2·10¹⁰ ≈ 3 190 g ≈ 3,19 kg.",
          "FIK bilan ishlashda «nimani nimaga bo‘lamiz?» deb tekshiring: sarf (issiqlik) har doim foydali ishdan katta, "
          "demak uran massasi FIK hisobga olinmagan qiymatdan katta chiqishi kerak."),
      xato={"A": "sutka o‘rniga bir soatdagi sarfni hisoblash (3,19/24)",
            "B": "FIK ga bo‘lish o‘rniga ko‘paytirish: 1,05·0,33",
            "C": "FIK ni hisobga olmay, elektr energiyasini reaktor issiqligiga tenglash"},
      rasm=ch(sv(480, 170,
                 R(15, 50, 95, 60, fill=ICH, rx=6), T(62, 85, "reaktor", fs=14), AR(112, 80, 138, 80, S),
                 R(140, 50, 95, 60, fill=ICH, rx=6), T(187, 85, "turbina", fs=14), AR(237, 80, 263, 80, S),
                 R(265, 50, 105, 60, fill=ICH, rx=6), T(317, 85, "generator", fs=14), AR(372, 80, 405, 80, KI),
                 T(412, 76, "P_el =", anc="start", fs=14, rang=KI), T(412, 96, "1000 MW", anc="start", fs=14, rang=KI),
                 T(62, 135, "²³⁵U: m = ?", fs=13), T(240, 135, "η = 33 %", fs=14),
                 T(240, 160, "t = 1 sutka", fs=13))))

# ------------------------------------------------------------------ 19 — saqlandi
B.asl(19, "saqlandi", 4, "fzi_143", ["K1", "K6", "K3"], asl_daraja=4,
      integ="Termoyadro sintezi + impuls va energiya saqlanishi (fzi_033)",
      fizik="Model to‘g‘ri: boshlang‘ich impuls ≈ 0, mahsulotlar impulslari teng va qarama-qarshi; E ∝ 1/m.",
      mat=f"{TO}: 14,08 MeV; ikkinchi usul — E_He = 17,6/5 = 3,52 MeV, E_n = 17,6 − 3,52.",
      t2="17.6-17.6*1/5",
      y=Y("Q = 17,6 MeV; m_n = 1, m_He = 4 (massa birliklarida); boshlang‘ich kinetik energiya va impuls ≈ 0.",
          "Neytronning kinetik energiyasi E_n.",
          "Reaksiyada impuls va energiya saqlanadi. Boshlang‘ich impuls nolga teng bo‘lgani uchun mahsulotlar teng modulli, "
          "qarama-qarshi yo‘nalgan impulslar oladi.",
          "p_n = p_He; E = p²/(2m) ⇒ E_n/E_He = m_He/m_n = 4; E_n + E_He = Q.",
          "E_n = Q·4/5 = 17,6·0,8 ≈ 14,1 MeV; E_He = 3,52 MeV.",
          "Teng impulslarda yengil zarra ko‘proq energiya oladi. Shu sababli termoyadro reaktorida energiyaning 80 % ini "
          "neytronlar olib ketadi — uni ushlab qolish uchun maxsus qobiq kerak."),
      xato={"A": "geliy yadrosining energiyasi (Q/5), neytronniki emas",
            "B": "energiyani mahsulotlar orasida teng bo‘lish — impuls saqlanishini unutish",
            "D": "butun energiyani neytronga berish"},
      rasm=ch(sv(480, 210,
                 T(20, 65, "oldin", anc="start", fs=13), doira(170, 60, 13, "d", fs=13, fill=PRO),
                 doira(310, 60, 15, "t", fs=13, fill=PRO), T(240, 66, "+", fs=18), T(240, 100, "²H + ³H", fs=14),
                 L(20, 122, 460, 122, rang=KUL, w=1, dash="4 4"),
                 T(20, 170, "keyin", anc="start", fs=13), doira(215, 165, 16, "α", fs=14, fill=PRO),
                 AR(197, 165, 110, 165, KV, "⁴He", dy=-12), doira(275, 165, 8, "n", fs=11),
                 AR(285, 165, 400, 165, KV, "E_n = ?", dy=-12))))

# ------------------------------------------------------------------ 20 — murakkablashtirildi
B.asl(20, "murakkablashtirildi", 5, "fzi_140", ["K3", "K5", "K6", "K8"], asl_daraja=4,
      integ="α-yemirilish + impuls saqlanishi + Lorens kuchi (zaryadli zarraning magnit maydondagi harakati)",
      sabab="Asl savol (energiya taqsimoti) 4-daraja, lekin asl A (9,74 MeV) hech qanday xatodan kelib chiqmaydi va izohda "
            "«butun energiyani α ga berish taxminan to‘g‘ri» deyilgan — kalit (4,78) bilan 4,87 orasidagi farq 2 % dan kam, "
            "ya’ni o‘quvchi uchun ikki ma’noli. Savol Vilson kamerasidagi trek radiusiga aylantirildi: energiya taqsimoti → "
            "impuls → Lorens kuchi zanjiri.",
      fizik="Asl kalit (4,78 MeV) to‘g‘ri edi. Yangi model: E_α = Q·M_Rn/(M_Rn + m_α), r = p/(qB), q = 2e.",
      mat="Yangi javob 31,5 sm; ikkinchi usul — v = √(2E/m) ≈ 1,52·10⁷ m/s, r = mv/(2eB).",
      savol=("Vilson kamerasida tinch turgan radiy-226 yadrosi α-yemirilib, radon-222 ga aylandi; ajralgan energiya 4,87 MeV. "
             "Kamera induksiyasi 1 T bo‘lgan bir jinsli magnit maydonda joylashgan; α-zarra induksiya chiziqlariga tik uchib chiqdi. "
             "α-zarra trayektoriyasining radiusini toping. m_α = 6,64·10⁻²⁷ kg, e = 1,6·10⁻¹⁹ C, 1 MeV = 1,6·10⁻¹³ J; "
             "massalar nisbatini massa sonlari nisbatiga teng deb oling."),
      ifoda="sqrt(2*6.64e-27*4.87*222/226*1.6e-13)/(2*1.6e-19*1)*100", birlik="sm",
      xatolar=[("sqrt(2*6.64e-27*4.87*222/226*1.6e-13)/(1.6e-19*1)*100", "α-zarra zaryadini 2e o‘rniga e deb olish"),
               ("sqrt(2*6.64e-27*4.87/2*1.6e-13)/(2*1.6e-19*1)*100", "energiyani α-zarra va radon yadrosi orasida teng bo‘lish"),
               ("sqrt(2*6.64e-27*4.87*222/226*1.6e-13)/(86*1.6e-19*1)*100", "radon yadrosining (zaryadi 86e) trek radiusini hisoblash")],
      t2="6.64e-27*sqrt(2*4.87*222/226*1.6e-13/6.64e-27)/(2*1.6e-19)*100",
      y=Y("Q = 4,87 MeV, A(Rn) = 222, A(α) = 4, B = 1 T, m_α = 6,64·10⁻²⁷ kg, q = 2e.",
          "α-zarra trayektoriyasining radiusi r.",
          "Tinch yadro ikki bo‘lakka ajraladi: impulslar teng va qarama-qarshi, energiya massaga teskari taqsimlanadi. "
          "Magnit maydonda Lorens kuchi markazga intilma kuch vazifasini bajaradi, α-zarra aylana bo‘ylab harakatlanadi.",
          "E_α = Q·M/(M + m); p = √(2mE_α); qvB = mv²/r ⇒ r = p/(qB).",
          "E_α = 4,87·222/226 ≈ 4,78 MeV ≈ 7,65·10⁻¹³ J; p = √(2·6,64·10⁻²⁷·7,65·10⁻¹³) ≈ 1,01·10⁻¹⁹ kg·m/s; "
          "r = 1,01·10⁻¹⁹/(3,2·10⁻¹⁹·1) ≈ 0,315 m = 31,5 sm.",
          "Impulslar teng bo‘lgani uchun trek radiuslari zaryadlarga teskari proporsional: radon izi 43 marta kichik aylana "
          "chizadi va qarama-qarshi tomonga buriladi. Trek radiusidan zarra energiyasini o‘lchash — yadro fizikasining asosiy usullaridan biri."),
      rasm=ch(sv(460, 260,
                 maydon(40, 30, 10, 6, 40, bosh=((215, 150, 300, 200), (380, 0, 460, 50), (300, 200, 380, 260), (180, 200, 236, 236))),
                 T(440, 30, "B", rang=KB, fs=16), T(400, 50, "B = 1 T", rang=KB, fs=13),
                 P("M330 220 A130 130 0 0 0 70 220", rang=KV, w=2, dash="7 5"),
                 AR(330, 220, 330, 165, KV, "v", dx=12, dy=10, anc="start"), doira(330, 222, 6, None, fill=KQ, rang=KQ),
                 T(330, 250, "Ra", fs=14), nuqta(200, 220), olcham(200, 220, 292, 128, "", d=(0, 0)),
                 T(258, 182, "r = ?", anc="start", fs=14))))

# ------------------------------------------------------------------ 21 — murakkablashtirildi
B.asl(21, "murakkablashtirildi", 4, "fzi_140", ["K4", "K1", "K8"], asl_daraja=1,
      integ="γ-nurlanish va yadro energetik sathlari + foton energiyasi (fzi_136); diagramma tahlili",
      sabab="Asl savol λ = hc/E ga son qo‘yish (1-daraja); asl A va C (0,124 va 12,4 pm) faqat vergul siljishi. Endi γ-kvant "
            "energiyasi yadro sathlari diagrammasidan topiladi: γ-nurlanish atomdagi kabi sathlar orasidagi o‘tish ekanini tushunish kerak.",
      fizik="Asl kalit (1,24 pm) to‘g‘ri edi. Yangi model: ⁶⁰Ni sathlari 2,506 va 1,333 MeV; eng kichik energiyali o‘tish 2,506 → 1,333 MeV.",
      mat="Yangi javob 1,06 pm; ikkinchi usul — λ = h·c/E joullarda.",
      savol=("⁶⁰Co yadrosining β⁻-yemirilishidan hosil bo‘lgan ⁶⁰Ni yadrosi uyg‘ongan holatda bo‘ladi va γ-kvantlar chiqarib, asosiy "
             "holatga o‘tadi. Chizmada ⁶⁰Ni yadrosining energetik sathlari (asosiy holatga nisbatan) va γ-o‘tishlar ko‘rsatilgan. "
             "Chiqariladigan γ-kvantlardan eng uzun to‘lqinlisining to‘lqin uzunligini toping. hc = 1240 eV·nm."),
      ifoda="1240/((2.506-1.333)*1e6)*1000", birlik="pm",
      xatolar=[("1240/(2.506*1e6)*1000", "eng katta energiyali (2,506 MeV) o‘tishni olish — bu eng qisqa to‘lqin"),
               ("1240/(1.333*1e6)*1000", "o‘tish energiyasi deb yuqori sathning to‘liq energiyasi 1,333 MeV emas, farqini olish kerakligini unutish"),
               ("1240/((2.506-1.333)*1e3)*1000", "MeV ni eV ga o‘tkazishda 10⁶ o‘rniga 10³ ni olish")],
      t2="6.63e-34*3e8/((2.506-1.333)*1.6e-13)*1e12",
      y=Y("⁶⁰Ni sathlari: 2,506 MeV, 1,333 MeV, 0; o‘tishlar γ₁: 2,506 → 1,333, γ₂: 1,333 → 0, γ₃: 2,506 → 0; hc = 1240 eV·nm.",
          "Eng uzun to‘lqinli γ-kvantning to‘lqin uzunligi.",
          "Yadro ham atom kabi diskret energetik sathlarga ega. Uyg‘ongan yadro pastki sathga o‘tganda energiyasi sathlar farqiga "
          "teng γ-kvant chiqaradi. To‘lqin uzunligi energiyaga teskari proporsional.",
          "E_γ = E_yuqori − E_quyi; λ = hc/E_γ.",
          "Energiyalar: γ₁ = 1,173 MeV, γ₂ = 1,333 MeV, γ₃ = 2,506 MeV. Eng kichigi γ₁: λ = 1240 eV·nm/1,173·10⁶ eV ≈ 1,06·10⁻³ nm = 1,06 pm.",
          "Atom sathlari eV, yadro sathlari MeV tartibida — shuning uchun γ-nurlar to‘lqin uzunligi ko‘rinadigan yorug‘likdan "
          "~10⁵–10⁶ marta qisqa. ⁶⁰Co ning ikki γ-chizig‘i (1,17 va 1,33 MeV) tibbiyot va defektoskopiyada keng ishlatiladi."),
      rasm=ch(sv(460, 250,
                 sath(30, 110, 28, None), T(70, 20, "⁶⁰Co", fs=14), AR(100, 32, 160, 48, S, "β⁻", dx=-40, dy=16),
                 sathlar(150, 310, [(50, "2,506 MeV", None), (130, "1,333 MeV", None), (220, "0", None)]),
                 AR(200, 53, 200, 127, KN, "γ₁", dx=-10, dy=-30, anc="end"),
                 AR(200, 133, 200, 217, KN, "γ₂", dx=-10, dy=-36, anc="end"),
                 AR(270, 53, 270, 217, KN, "γ₃", dx=10, dy=-70, anc="start"),
                 T(230, 244, "⁶⁰Ni", fs=14))))

# ------------------------------------------------------------------ 22 — murakkablashtirildi
B.asl(22, "murakkablashtirildi", 4, "fzi_139", ["K1", "K7", "K8"], asl_daraja=3,
      integ="Bor nazariyasi vodorodsimon ionlar uchun + nurlanish spektrlari (fzi_135)",
      sabab="Asl savol (Balmer va Layman chiziqlari nisbati) — ikki formulani bo‘lish (3-daraja); asl D (7,2) asoslanmagan. "
            "Endi vodorodsimon ion uchun sath energiyasi Z² ga proporsionalligidan foydalanish va natijani vodorod spektri bilan solishtirish kerak.",
      fizik="Asl kalit (5,4) to‘g‘ri edi. Yangi model: He⁺ uchun Eₙ = −54,4/n² eV; 4 → 2 o‘tish energiyasi 10,2 eV — vodorodning Layman-α chizig‘i bilan bir xil.",
      mat="Yangi javob 122 nm; ikkinchi usul — Z²/n² = 4/16 = 1/4 va 4/4 = 1: He⁺ (4 → 2) ≡ H (2 → 1).",
      savol=("Yadrosi atrofida bitta elektron bo‘lgan ion (vodorodsimon ion) uchun Bor nazariyasida Eₙ = −13,6·Z²/n² eV. "
             "Bir marta ionlashgan geliy He⁺ (Z = 2) ionida elektron to‘rtinchi sathdan ikkinchi sathga o‘tdi. Chiqarilgan fotonning "
             "to‘lqin uzunligini toping. hc = 1240 eV·nm."),
      ifoda="1240/(13.6*4*(1/4-1/16))", birlik="nm",
      xatolar=[("1240/(13.6*(1/4-1/16))", "Z² ko‘paytuvchini unutib, vodorodning 4 → 2 chizig‘ini olish"),
               ("1240/(13.6*16*(1/4-1/16))", "energiyani Z⁴ ga proporsional deb olish"),
               ("1240/(13.6*2*(1/4-1/16))", "energiyani Z² o‘rniga Z ga proporsional deb olish")],
      t2="1240/(13.6*(1-1/4))",
      y=Y("He⁺: Z = 2; o‘tish 4 → 2; Eₙ = −13,6Z²/n² eV; hc = 1240 eV·nm.",
          "Foton to‘lqin uzunligi λ.",
          "Vodorodsimon ionda elektron Z marta katta zaryadli yadro maydonida harakatlanadi; Bor nazariyasining barcha natijalari "
          "saqlanadi, faqat energiya Z² marta ortadi.",
          "ΔE = 13,6Z²(1/2² − 1/4²); λ = hc/ΔE.",
          "ΔE = 13,6·4·(1/4 − 1/16) = 54,4·3/16 = 10,2 eV; λ = 1240/10,2 ≈ 122 nm (ultrabinafsha).",
          "Z²/n² kombinatsiyasi bir xil bo‘lsa, sathlar ham bir xil: He⁺ ning juft n li sathlari (n = 2k) vodorodning k-sathlariga mos. "
          "Shuning uchun He⁺ spektrining bir qismi vodorod chiziqlari bilan ustma-ust tushadi — bu natijani tekshirishning qulay usuli."),
      rasm=ch(sv(460, 220,
                 C(120, 110, 96, fill="none", w=1.4, rang=KUL), C(120, 110, 24, fill="none", w=1.4, rang=KUL),
                 doira(120, 110, 9, None, fill=PRO), T(120, 152, "n = 2", fs=12), T(120, 200, "n = 4", fs=12),
                 C(203.1, 62, 6, rang=KV, fill=KV), AR(198, 66, 145, 99, S, dash="5 4"),
                 foton(225, 110, 345, 110, matn="λ = ?", dy=-16),
                 T(300, 170, "He⁺ ioni (Z = 2)", anc="start", fs=14))))

# ------------------------------------------------------------------ 23 — murakkablashtirildi
B.asl(23, "murakkablashtirildi", 5, "fzi_141", ["K3", "K7", "K8"], asl_daraja=3,
      integ="Yemirilish qonuni + faollik (A = λN); logarifmik tenglama",
      sabab="Asl savolda jiddiy nuqson bor: T₂ − T₁ = 1 soat bo‘lgani uchun t = T₁T₂/(T₂ − T₁) = 6 soat noto‘g‘ri usul — "
            "davrlarni ko‘paytirish (2·3 = 6) — bilan ham aynan kalitga chiqadi; asl D (12 soat) asoslanmagan. Savol "
            "faolliklar tengligiga aylantirildi: yadrolar soni va faollik farqini anglash talab etiladi.",
      fizik="Asl kalit (6 soat) to‘g‘ri edi, lekin noto‘g‘ri usul ham shu javobni berardi. Yangi model: A₁/A₂ = (T₂/T₁)·2^(−t/6) = 1.",
      mat="Yangi javob 3,51 soat; ikkinchi usul — natural logarifm orqali t = ln 1,5/(λ₁ − λ₂).",
      savol=("Ikki radioaktiv izotopning yarim yemirilish davrlari 2 soat va 3 soat. Boshlang‘ich paytda ikkala preparatdagi "
             "yadrolar soni teng. Qancha vaqtdan keyin ikkala preparatning faolliklari tenglashadi?"),
      ifoda="6*log2(1.5)", birlik="soat",
      xatolar=[("6*log(1.5)", "log₂ o‘rniga natural logarifmni olish"),
               ("1.2*log2(1.5)", "davrlarning teskari qiymatlarini ayirish o‘rniga qo‘shish: 1/(1/2 + 1/3) = 1,2 soat"),
               ("6*1.5", "tenglamada logarifm o‘rniga nisbatning o‘zini olish: t = 6·1,5")],
      t2="log(1.5)/(log(2)/2-log(2)/3)",
      y=Y("T₁ = 2 soat, T₂ = 3 soat, N₁(0) = N₂(0).",
          "Faolliklar tenglashadigan payt t.",
          "Faollik A = λN — yadrolar soni va yemirilish doimiysining ko‘paytmasi. Boshda yadrolar teng, lekin qisqa davrli izotop "
          "faolroq (λ₁ > λ₂). U tezroq kamaygani uchun bir paytda faolliklar tenglashadi.",
          "A = (ln 2/T)·N₀·2^(−t/T); A₁ = A₂ ⇒ (T₂/T₁)·2^(−t/T₁ + t/T₂) = 1.",
          "1/T₁ − 1/T₂ = 1/2 − 1/3 = 1/6 soat⁻¹. 1,5·2^(−t/6) = 1 ⇒ 2^(t/6) = 1,5 ⇒ t = 6·log₂1,5 ≈ 6·0,585 ≈ 3,51 soat.",
          "Faollik va yadrolar soni — turli kattaliklar: yadrolar soni hech qachon tenglashmaydi (qisqa davrlisi doim kam), "
          "faolliklar esa bir marta tenglashadi. Tekshirish: t = 3,51 soatda N₁/N₂ = 2^(−0,585) = 2/3, A₁/A₂ = 1,5·2/3 = 1."))

# ------------------------------------------------------------------ 24 — murakkablashtirildi
B.asl(24, "murakkablashtirildi", 5, "fzi_141", ["K3", "K6", "K7", "K8"], asl_daraja=3,
      integ="Yemirilish qonuni + modda miqdori (massadan yadrolar soniga o‘tish); uran-qo‘rg‘oshin usuli (geoxronologiya)",
      sabab="Asl savol (12 sutkada qiz va ona yadrolar nisbati) uch davrni sanash (3-daraja). Endi tog‘ jinsining yoshini "
            "massalar nisbatidan topish kerak: avval yadrolar soniga o‘tish, keyin qiz yadrolarni boshlang‘ich songa qo‘shish va logarifmlash.",
      fizik="Asl kalit (7 marta) to‘g‘ri edi. Yangi model: N_Pb/N_U = (0,1/206)/(1/238) = 0,1155; N₀/N = 1 + N_Pb/N_U; t = T·log₂(1,1155).",
      mat="Yangi javob 7,1·10⁸ yil; ikkinchi usul — t = T·ln(1,1155)/ln 2.",
      savol=("Uran rudasi namunasida 1 g uran-238 ga 0,1 g qo‘rg‘oshin-206 to‘g‘ri keladi. Ruda hosil bo‘lganda unda qo‘rg‘oshin "
             "bo‘lmagan, barcha qo‘rg‘oshin uranning yemirilishidan hosil bo‘lgan, oraliq mahsulotlar miqdori juda kam. "
             "Uran-238 ning yarim yemirilish davri 4,5·10⁹ yil. Rudaning yoshini toping."),
      ifoda="4.5e9*log2(1+0.1*238/206)", birlik="yil",
      xatolar=[("4.5e9*log2(1+0.1)", "massalar nisbatini yadrolar soni nisbatiga teng deb olish"),
               ("4.5e9*0.1*238/206", "kichik nisbatlarda chiziqli qonunni qo‘llash: t = T·N_Pb/N_U"),
               ("4.5e9*log2(206/(0.1*238))", "qo‘rg‘oshin va uran yadrolari nisbatini qolgan ulush N/N₀ deb olish")],
      t2="4.5e9*log((1/238+0.1/206)/(1/238))/log(2)",
      y=Y("m_U = 1 g (A = 238), m_Pb = 0,1 g (A = 206); T = 4,5·10⁹ yil; boshda qo‘rg‘oshin yo‘q.",
          "Rudaning yoshi t.",
          "Har bir yemirilgan uran yadrosi oxir-oqibat bitta qo‘rg‘oshin-206 yadrosiga aylanadi. Demak hozirgi uran va qo‘rg‘oshin "
          "yadrolari yig‘indisi boshlang‘ich uran yadrolari soniga teng.",
          "N = m/M·N_A; N₀ = N_U + N_Pb; N_U = N₀·2^(−t/T) ⇒ t = T·log₂(1 + N_Pb/N_U).",
          "N_Pb/N_U = (0,1/206)/(1/238) ≈ 0,1155. t = 4,5·10⁹·log₂(1,1155) ≈ 4,5·10⁹·0,158 ≈ 7,1·10⁸ yil.",
          "Natijani fizik mantiq bilan tekshiring: rudaning yoshi Yer yoshidan (≈ 4,5·10⁹ yil) katta chiqsa, nisbat noto‘g‘ri "
          "talqin qilingan. Kichik nisbatlarda t ≈ T·(N_Pb/N_U)/ln 2 — chiziqli yaqinlashishda ham ln 2 ni unutmang."))

# ------------------------------------------------------------------ 25 — murakkablashtirildi
_t25 = B.asl(25, "murakkablashtirildi", 4, "fzi_139", ["K1", "K5", "K8"], asl_daraja=2,
      integ="Bor postulatlari + foton yutilishi va elektron zarbasi bilan uyg‘otishning farqi (Frank–Gers tajribasi)",
      sabab="Asl savol (12,75 eV → n = 4) — bitta tenglama (2-daraja). Endi foton va elektron bilan uyg‘otish solishtiriladi: "
            "foton faqat to‘liq yutiladi, elektron esa energiyasining bir qismini bera oladi — Bor postulatlarini chuqur tushunish talab qilinadi.",
      fizik="Asl kalit (n = 4) to‘g‘ri edi. Yangi tahlil: 12,6 eV hech bir sathlar farqiga (10,2; 12,09; 12,75; …; 13,6 eV) teng emas — foton yutilmaydi; "
            "elektron esa 10,2 eV yoki 12,09 eV ni berib, ortig‘ini o‘zida saqlaydi.",
      mat="Sathlar farqlari Python bilan hisoblandi: E₂ − E₁ = 10,2; E₃ − E₁ = 12,09; E₄ − E₁ = 12,75 eV; ionlash 13,6 eV.",
      savol=("Asosiy holatdagi vodorod atomlari bilan to‘ldirilgan ikki naycha olindi. Birinchisidan energiyasi 12,6 eV bo‘lgan "
             "fotonlar oqimi, ikkinchisidan kinetik energiyasi 12,6 eV bo‘lgan elektronlar oqimi o‘tkazildi. Qaysi tasdiq to‘g‘ri? "
             "Eₙ = −13,6/n² eV."),
      var={"A": "Ikkala naychada ham atomlar n = 3 sathgacha uyg‘onadi",
           "B": "Fotonlar yutilmaydi; elektronlar atomlarni n = 2 va n = 3 sathlarga uyg‘ota oladi",
           "C": "Fotonlar atomlarni n = 3 sathga uyg‘otadi; elektronlar atomlarni uyg‘ota olmaydi",
           "D": "Ikkala naychada ham atomlar n = 4 sathgacha uyg‘onadi"}, kalit="B", tekshiruv=None,
      xato={"A": "foton ham elektron kabi energiyasining bir qismini berib, ortig‘ini olib ketadi deb o‘ylash",
            "C": "foton va elektron rollarini almashtirish: aslida aniq energiya talabi fotonga qo‘yiladi",
            "D": "12,6 eV ni 12,75 eV ga yaxlitlab, n = 4 sathgacha uyg‘otish mumkin deb hisoblash"},
      y=Y("Atomlar n = 1 da; foton energiyasi hν = 12,6 eV; elektron kinetik energiyasi E_k = 12,6 eV; Eₙ = −13,6/n² eV.",
          "Har bir naychada uyg‘otish bo‘ladimi va qaysi sathlargacha.",
          "Borning ikkinchi postulati: atom faqat sathlar farqiga teng energiyani yutadi. Foton bo‘linmas — u yo to‘liq yutiladi, "
          "yo umuman yutilmaydi. Elektron esa noelastik to‘qnashuvda energiyasining bir qismini berib, qolganini o‘zida saqlab qoladi.",
          "Eₙ − E₁ = 13,6(1 − 1/n²): 10,2 eV (n = 2), 12,09 eV (n = 3), 12,75 eV (n = 4); ionlash 13,6 eV.",
          "12,6 eV hech bir farqqa teng emas va 13,6 eV dan kichik ⇒ foton yutilmaydi. Elektron uchun 12,6 ≥ 12,09 eV, lekin < 12,75 eV ⇒ "
          "u atomni n = 2 yoki n = 3 ga uyg‘otadi, n = 4 ga emas. To‘g‘ri javob — B.",
          "Frank va Gers tajribasi aynan elektron zarbasi bilan atom energiyasining diskretligini isbotlagan. «Teng» (foton) va "
          "«kamida» (elektron) shartlarini farqlash — bu turdagi masalalarning kaliti."),
      rasm=ch(sv(480, 230,
                 T(14, 64, "1", fs=14, b=True), foton(32, 60, 150, 60, matn="hν = 12,6 eV", dy=-18),
                 R(155, 35, 110, 50, fill=ICH, rx=10), T(210, 66, "H (n = 1)", fs=13),
                 T(14, 164, "2", fs=14, b=True), AR(32, 160, 150, 160, KV, "e⁻, E_k = 12,6 eV", dx=-58, dy=-12),
                 R(155, 135, 110, 50, fill=ICH, rx=10), T(210, 166, "H (n = 1)", fs=13),
                 T(300, 26, "E, eV", fs=13),
                 sathlar(335, 405, [(210, "n = 1", "−13,6"), (122, "n = 2", "−3,4"), (90, "n = 3", "−1,51"),
                                    (68, "n = 4", "−0,85"), (44, "n = ∞", "0")], fs=13))))

_t25["tekshiruv"] = None

# ------------------------------------------------------------------ 26 — murakkablashtirildi (jadval qo‘shildi)
B.asl(26, "murakkablashtirildi", 5, "fzi_142", ["K4", "K6", "K7", "K8"], asl_daraja=3,
      integ="Solishtirma bog‘lanish energiyasi jadvali + bo‘linish va sintez reaksiyalari (fzi_143)",
      sabab="Asl savol (236·0,9) — bitta ko‘paytma (3-daraja). Endi jadvaldan foydalanib, bo‘linish va sintezni «yoqilg‘i "
            "nuklonlari» bo‘yicha samaradorlik nuqtayi nazaridan solishtirish kerak — bog‘lanish energiyasi egri chizig‘ining ma’nosi.",
      fizik="Asl kalit (212 MeV) to‘g‘ri edi. Yangi model: Q_sintez = 4·7,07 − 2·1,11 − 3·2,83 = 17,57 MeV (5 nuklon); "
            "Q_bo‘linish = 236·(8,5 − 7,6) = 212 MeV (236 nuklon).",
      mat="Yangi javob ≈ 3,9 marta; ikkinchi usul — (17,57/5)/(212,4/236).",
      savol=("Jadvalda ba’zi yadrolarning solishtirma bog‘lanish energiyalari berilgan. Uran-235 neytron yutib hosil qilgan uran-236 "
             "yadrosi ikkita A ≈ 118 li bo‘lakka bo‘linadi; ²H + ³H → ⁴He + n sintez reaksiyasi ham sodir bo‘lishi mumkin. "
             "Reaksiyada qatnashgan bitta nuklonga to‘g‘ri keladigan ajralgan energiya sintezda bo‘linishdagidan necha marta ko‘p?"),
      ifoda="((4*7.07-2*1.11-3*2.83)/5)/(236*(8.5-7.6)/236)", birlik="marta",
      xatolar=[("(4*7.07-2*1.11-3*2.83)/(236*(8.5-7.6))", "bir nuklonga emas, bitta reaksiyaga to‘g‘ri keladigan energiyalarni solishtirish"),
               ("7.07/(8.5-7.6)", "⁴He ning solishtirma bog‘lanish energiyasini sintezda nuklon boshiga ajralgan energiya deb olish"),
               ("((4*7.07-2*1.11-3*2.83)/5)/8.5", "bo‘linishda nuklon boshiga ajralgan energiya deb parchalarning ε = 8,5 MeV ni olish")],
      t2="(17.57/5)/(212.4/236)",
      y=Y("ε(²H) = 1,11; ε(³H) = 2,83; ε(⁴He) = 7,07; ε(A ≈ 118) = 8,5; ε(²³⁶U) = 7,6 MeV/nuklon.",
          "Nuklon boshiga ajralgan energiyalar nisbati q_sintez/q_bo‘linish.",
          "Reaksiyada ajralgan energiya = mahsulotlar bog‘lanish energiyasi − boshlang‘ich yadrolar bog‘lanish energiyasi "
          "(erkin neytronning bog‘lanish energiyasi nol). Bog‘lanish energiyasi E = A·ε.",
          "Q = ΣA·ε (mahsulot) − ΣA·ε (boshlang‘ich); q = Q/A_umumiy.",
          "Sintez: Q = 28,28 − (2,22 + 8,49) ≈ 17,57 MeV, q₁ = 17,57/5 ≈ 3,51 MeV/nuklon. Bo‘linish: Q = 236·8,5 − 236·7,6 ≈ 212 MeV, "
          "q₂ = 0,9 MeV/nuklon. Nisbat q₁/q₂ ≈ 3,9.",
          "Bitta reaksiyada bo‘linish ko‘proq energiya beradi (212 > 17,6 MeV), lekin massa birligiga sintez ~4 marta samaraliroq. "
          "Bu bog‘lanish energiyasi egri chizig‘ining yengil yadrolar sohasida keskin o‘sishi bilan bog‘liq."),
      rasm={"tur": "jadval", "ustunlar": ["Yadro", "²H", "³H", "⁴He", "A ≈ 118", "²³⁶U"],
            "qatorlar": [["ε, MeV/nuklon", "1,11", "2,83", "7,07", "8,5", "7,6"]]})

# ------------------------------------------------------------------ 27 — murakkablashtirildi
B.asl(27, "murakkablashtirildi", 5, "fzi_143", ["K3", "K6", "K7", "K8"], asl_daraja=2,
      integ="Endotermik yadro reaksiyasi + impuls va energiya saqlanishi (reaksiya bo‘sag‘asi)",
      sabab="Asl savol (Q ni hisoblash) — bitta formula (2-daraja); asl B (−2,4) va C (−0,12) faqat son siljishi. "
            "Endi Rezerford reaksiyasi uchun bo‘sag‘a energiyasi so‘raladi: |Q| ni bilish yetarli emas, mahsulotlar impulsni "
            "olib ketishi kerakligini hisobga olish zarur.",
      fizik="Asl kalit (Q = −1,2 MeV) to‘g‘ri edi. Yangi model: bo‘sag‘ada mahsulotlar bitta tezlik bilan harakatlanadi; "
            "K_min = |Q|·(1 + m_α/M_N).",
      mat="Yangi javob 1,54 MeV; ikkinchi usul — K_min·M/(M + m) = |Q| tenglamasini K_min ga nisbatan yechish.",
      savol=("¹⁴N + ⁴He → ¹⁷O + ¹H reaksiyasini tinch turgan azot yadrolarini α-zarralar bilan bombardimon qilib amalga oshirish "
             "mumkin. Atom massalari: ¹⁴N — 14,00307, ⁴He — 4,00260, ¹⁷O — 16,99913, ¹H — 1,00783 m.a.b.; 1 m.a.b. — 931,5 MeV. "
             "Saqlanish qonunlariga ko‘ra α-zarraning kinetik energiyasi eng kamida qancha bo‘lishi kerak? Kulon itarilishini "
             "hisobga olmang, massalar nisbatini massa sonlari nisbatiga teng deb oling."),
      ifoda="abs((14.00307+4.00260-16.99913-1.00783)*931.5)*(1+4/14)", birlik="MeV",
      xatolar=[("abs((14.00307+4.00260-16.99913-1.00783)*931.5)", "bo‘sag‘a energiyasini |Q| ga teng deb, mahsulotlar harakatini unutish"),
               ("abs((14.00307+4.00260-16.99913-1.00783)*931.5)*(1+14/4)", "formulada massalar o‘rnini almashtirish: |Q|(1 + M/m)"),
               ("abs((14.00307+4.00260-16.99913-1.00783)*931.5)*14/18", "|Q| ni M/(M + m) ga bo‘lish o‘rniga ko‘paytirish")],
      t2="(lambda Q: Q/(14/18))(abs((14.00307+4.00260-16.99913-1.00783)*931.5))",
      y=Y("Massalar (m.a.b.): ¹⁴N 14,00307; ⁴He 4,00260; ¹⁷O 16,99913; ¹H 1,00783; azot tinch; m_α : M_N = 4 : 14.",
          "α-zarraning bo‘sag‘a kinetik energiyasi K_min.",
          "Reaksiya energiya yutadi (Q < 0). α-zarra impulsini mahsulotlar olib ketishi shart, shuning uchun kinetik energiyaning "
          "hammasi ichki energiyaga aylana olmaydi. Bo‘sag‘ada mahsulotlar bir butun kabi bir xil tezlik bilan harakatlanadi.",
          "Q = (Σm_boshl − Σm_mahs)·931,5 MeV; mv₀ = (m + M)u; K_min − (m + M)u²/2 = |Q| ⇒ K_min = |Q|(1 + m/M).",
          "Q = (18,00567 − 18,00696)·931,5 ≈ −1,20 MeV. K_min = 1,20·(1 + 4/14) = 1,20·18/14 ≈ 1,54 MeV.",
          "Faqat K·M/(M + m) qismi «foydali» — bu massa markazi sistemasidagi energiya. Og‘ir nishonda (M ≫ m) K_min → |Q|. "
          "Real tajribada Kulon to‘sig‘i tufayli Rezerford ~7,7 MeV li α-zarralardan foydalangan."),
      rasm=ch(sv(480, 200,
                 doira(45, 100, 11, "α", fs=13), AR(60, 100, 160, 100, KV, "K_min = ?", dx=-50, dy=-14),
                 doira(198, 100, 20, "N", fill=PRO, fs=13), T(198, 142, "¹⁴N (tinch)", fs=13),
                 AR(228, 100, 290, 100, S),
                 doira(340, 70, 20, "O", fill=PRO, fs=13), T(340, 40, "¹⁷O", fs=13), AR(362, 68, 440, 52, KV),
                 doira(340, 140, 9, "p", fs=12, fill=PRO), T(340, 172, "¹H", fs=13), AR(351, 143, 440, 165, KV))))

# ------------------------------------------------------------------ 28 — murakkablashtirildi (jadval yangilandi)
B.asl(28, "murakkablashtirildi", 5, "fzi_141", ["K4", "K5", "K8"], asl_daraja=3,
      integ="Jadval tahlili + eksperimental o‘lchash (tabiiy fonni ayirish) + yemirilish qonuni",
      sabab="Asl savol (jadvaldan T, keyin 5 davr) 3-daraja. Jadvalga tabiiy fon qo‘shildi: real Geiger hisoblagichi o‘lchovida "
            "avval fonni ayirish, keyin qonunni qo‘llash va oxirida fonni qayta qo‘shish kerak — eksperimental kompetensiya (K5).",
      fizik="Asl kalit (25 ta/min) to‘g‘ri edi. Yangi jadval: 820, 420, 220, 120 ta/min = 800·2^(−t/5) + 20 (fon).",
      mat="Yangi javob 45 ta/min; ikkinchi usul — 15-minutdagi sof qiymat 100 dan ikki davr: 100/4 + 20 = 45.",
      savol=("Radioaktiv preparatni Geiger hisoblagichi bilan o‘lchash natijalari jadvalda berilgan. Preparat olib qo‘yilganda "
             "hisoblagich minutiga 20 ta zarrani qayd etadi (tabiiy fon). 25-minutda hisoblagich minutiga nechta zarrani qayd etadi?"),
      var={"A": "25 ta/min", "B": "0 ta/min", "C": "30 ta/min", "D": "45 ta/min"}, kalit="D",
      tekshiruv="800*2**(-25/5)+20", t2="(120-20)/4+20",
      xato={"A": "fonni hisobga olmaslik: sof preparat hisobini (800/32) qayd etish natijasi deb olish",
            "B": "kamayishni chiziqli deb (har 5 minutda 400 ta), qayd etish nolga tushadi deb hisoblash",
            "C": "fon ham preparat kabi yemiriladi deb, 120 ni yana ikki marta ikkiga bo‘lish"},
      y=Y("Jadval: t = 0, 5, 10, 15 min da 820, 420, 220, 120 ta/min; fon 20 ta/min.",
          "25-minutdagi qayd etish tezligi.",
          "Hisoblagich preparat zarralari bilan birga kosmik nurlar va atrofdagi tabiiy radioaktivlik zarralarini ham qayd etadi. "
          "Fon o‘zgarmas; eksponensial kamayadigan — faqat preparat hissasi.",
          "n(t) = n_f + n₀·2^(−t/T).",
          "Sof qiymatlar: 800, 400, 200, 100 ta/min ⇒ T = 5 min. t = 25 min — 5 davr: 800/32 = 25 ta/min. Hisoblagich ko‘rsatishi: 25 + 20 = 45 ta/min.",
          "Fonni ayirmasangiz, davr «uzayib» ketadi (820/420 ≈ 1,95, ikki emas) — jadvaldagi nisbatlar aynan 2 chiqmasligi fon borligining belgisi."),
      rasm={"tur": "jadval", "ustunlar": ["t, min", "0", "5", "10", "15"], "qatorlar": [["Qayd etish, ta/min", 820, 420, 220, 120]]})

# ------------------------------------------------------------------ 29 — murakkablashtirildi
B.asl(29, "murakkablashtirildi", 5, "fzi_139", ["K5", "K6", "K2", "K8"], asl_daraja=2,
      integ="Vodorod spektri (Bor nazariyasi) + difraksion panjara (fzi_131): spektral tahlil tajribasi",
      sabab="Asl savol (Layman seriyasining eng uzun chizig‘i) — bitta formula (2-daraja). Endi vodorod spektri difraksion "
            "panjarali spektroskopda kuzatiladi: Balmer chiziqlarini topish va ularning burchaklarini aniq hisoblash kerak.",
      fizik="Asl kalit (122 nm) to‘g‘ri edi. Yangi model: λ(3 → 2) = 656 nm, λ(4 → 2) = 486 nm; d sin θ = λ (1-tartib), d = 1 mkm.",
      mat="Yangi javob 11,9°; ikkinchi usul — arcsin(0,656) − arcsin(0,486) gradusda.",
      savol=("Vodorod lampasining nuri har 1 mm da 1000 ta shtrixi bo‘lgan difraksion panjaraga tik tushmoqda. Birinchi tartibli "
             "spektrda Balmer seriyasining ikkita eng uzun to‘lqinli chizig‘i orasidagi burchakni toping. Eₙ = −13,6/n² eV, "
             "hc = 1240 eV·nm."),
      ifoda="degrees(asin(1240/(13.6*(1/4-1/9))/1000))-degrees(asin(1240/(13.6*(1/4-1/16))/1000))",
      yoz=lambda x: f(x) + "°",
      xatolar=[("degrees((1240/(13.6*(1/4-1/9))-1240/(13.6*(1/4-1/16)))/1000)", "kichik burchak yaqinlashuvini qo‘llash: Δθ ≈ Δλ/d — 30–40° da noto‘g‘ri"),
               ("degrees(asin(1240/(13.6*(1-1/9))/1000))-degrees(asin(1240/(13.6*(1-1/16))/1000))", "Balmer o‘rniga Layman seriyasi chiziqlarini (3 → 1, 4 → 1) olish"),
               ("degrees(asin(1240/(13.6*(1/4-1/9))/1000))-degrees(asin(1240/(13.6*(1/4-1/25))/1000))", "ikkinchi chiziqni 5 → 2 o‘tish deb olish")],
      t2="degrees(asin(656.47e-9/1e-6))-degrees(asin(486.27e-9/1e-6))",
      y=Y("Panjara davri d = 1 mm/1000 = 1 mkm; 1-tartib (k = 1); Balmer seriyasi (n → 2); Eₙ = −13,6/n² eV.",
          "3 → 2 va 4 → 2 chiziqlari orasidagi burchak Δθ.",
          "Balmer seriyasining eng uzun to‘lqinli chiziqlari — eng kichik energiya farqlariga, ya’ni 3 → 2 va 4 → 2 o‘tishlarga mos. "
          "Difraksion panjara har bir to‘lqin uzunligini o‘z burchagiga yo‘naltiradi.",
          "λ = hc/ΔE; d sin θ = kλ.",
          "λ₁ = 1240/1,889 ≈ 656 nm, λ₂ = 1240/2,55 ≈ 486 nm. sin θ₁ = 0,656 ⇒ θ₁ ≈ 41,0°; sin θ₂ = 0,486 ⇒ θ₂ ≈ 29,1°. Δθ ≈ 11,9°.",
          "Burchaklar katta bo‘lganda sin θ ≈ θ yaqinlashuvi 18 % gacha xato beradi. Layman chiziqlari ultrabinafsha sohada — "
          "oddiy shisha spektroskopda ko‘rinmaydi, shuning uchun vodorodning ko‘rinadigan spektri Balmer seriyasidir."),
      rasm=ch(sv(480, 260,
                 doira(35, 150, 16, "H", fs=13, fill="#FFF4E8", rang=KN), AR(52, 150, 98, 150, KN),
                 L(105, 85, 105, 143, w=3), L(105, 157, 105, 215, w=3), T(105, 76, "tirqish", fs=12),
                 L(105, 150, 160, 125, rang=KN, w=1.6), L(105, 150, 160, 175, rang=KN, w=1.6), linza(160, 150, h=58, rang=S),
                 L(160, 125, 230, 125, rang=KN, w=1.6), L(160, 175, 230, 175, rang=KN, w=1.6),
                 L(230, 85, 230, 215, w=3, dash="3 3"), T(230, 76, "panjara", fs=12), T(230, 236, "d = 1 mkm", fs=13),
                 L(400, 20, 400, 240, w=3), T(420, 250, "ekran", fs=12),
                 AR(230, 150, 397, 150, KN, "0", dx=14, dy=5, anc="start"), AR(230, 150, 397, 33, KN, "3 → 2", dx=8, dy=0, anc="start"),
                 AR(230, 150, 397, 89, KN, "4 → 2", dx=8, dy=5, anc="start"),
                 yoy(230, 150, 70, 20, 35, rang=S), T(318, 132, "Δθ = ?", anc="start", fs=14))))

# ------------------------------------------------------------------ 30 — murakkablashtirildi
B.asl(30, "murakkablashtirildi", 4, "fzi_143", ["K1", "K5", "K6", "K8"], asl_daraja=2,
      integ="Elementar zarralar o‘zgarishi + massa va energiya bog‘lanishi (fzi_134) + magnit maydonda zaryadli zarralar",
      sabab="Asl savol (annigilyatsiya, E = mc²) — bitta formula (2-daraja); asl A (0,256 MeV) asoslanmagan. Teskari jarayon — "
            "γ-kvantdan juft hosil bo‘lishi olindi: tinchlik energiyasi va kinetik energiyani ajratish, Vilson kamerasidagi treklarni talqin qilish kerak.",
      fizik="Asl kalit (0,512 MeV) to‘g‘ri edi. Yangi model: E_γ = 2mₑc² + 2E_k (yadro olgan energiya hisobga olinmaydi, yadro faqat impulsni oladi).",
      mat="Yangi javob 0,988 MeV; ikkinchi usul — mₑc² = 0,512 MeV, (3 − 1,024)/2.",
      savol=("Magnit maydonga joylashtirilgan Vilson kamerasida energiyasi 3 MeV bo‘lgan γ-kvant qo‘rg‘oshin plastinka yadrosi yaqinida "
             "elektron-pozitron juftiga aylandi va kamerada qarama-qarshi tomonlarga egilgan ikkita trek kuzatildi. Yadroga o‘tgan "
             "energiyani hisobga olmay va energiya zarralar orasida teng taqsimlangan deb, pozitronning kinetik energiyasini toping. "
             "mₑ = 9,1·10⁻³¹ kg, c = 3·10⁸ m/s, 1 MeV = 1,6·10⁻¹³ J."),
      ifoda="(3-2*9.1e-31*9e16/1.6e-13)/2", birlik="MeV",
      xatolar=[("(3-9.1e-31*9e16/1.6e-13)/2", "ikki zarra uchun faqat bitta mₑc² ni ayirish"),
               ("3/2", "zarralarning tinchlikdagi energiyasini hisobga olmaslik"),
               ("3-2*9.1e-31*9e16/1.6e-13", "ikki zarraning umumiy kinetik energiyasini bitta pozitronga berish")],
      t2="1.5-9.1e-31*(3e8)**2/1.6e-13",
      y=Y("E_γ = 3 MeV; mₑ = 9,1·10⁻³¹ kg; energiya e⁻ va e⁺ orasida teng bo‘linadi; yadroga o‘tgan energiya ≈ 0.",
          "Pozitronning kinetik energiyasi E_k.",
          "γ-kvant energiyasi ikki zarraning tinchlik energiyasiga va kinetik energiyasiga sarflanadi. Yadro impuls saqlanishini "
          "ta’minlaydi (bo‘sh fazoda juft hosil bo‘lmaydi), lekin og‘ir bo‘lgani uchun deyarli energiya olmaydi.",
          "E_γ = 2mₑc² + E_k(e⁻) + E_k(e⁺); mₑc² = mₑc²(J)/1,6·10⁻¹³ MeV.",
          "mₑc² = 9,1·10⁻³¹·9·10¹⁶ = 8,19·10⁻¹⁴ J ≈ 0,512 MeV. E_k = (3 − 2·0,512)/2 ≈ 0,988 MeV.",
          "Juft hosil bo‘lish bo‘sag‘asi 2mₑc² ≈ 1,02 MeV. Magnit maydonda e⁻ va e⁺ treklari qarama-qarshi egiladi (zaryad ishorasi), "
          "energiyalari teng bo‘lsa radiuslari ham teng — trekdan zarra energiyasini aniqlash mumkin."),
      rasm=ch(sv(480, 240,
                 maydon(40, 25, 11, 6, 40, bosh=((0, 95, 175, 145), (300, 0, 480, 55), (300, 185, 480, 240), (195, 100, 300, 140))),
                 T(458, 22, "B", rang=KB, fs=16),
                 foton(20, 120, 150, 120, matn="γ, 3 MeV", dy=-16), R(155, 85, 14, 70, fill="url(#sht)"), T(162, 172, "Pb", fs=13),
                 P("M170 120 Q 270 112 330 45", rang=KV, w=2.2, dash="7 4"), P("M170 120 Q 270 128 330 195", rang=KV, w=2.2, dash="7 4"),
                 T(340, 45, "e⁺, E_k = ?", anc="start", fs=14, rang=KV), T(340, 205, "e⁻", anc="start", fs=14, rang=KV))))

# ================================================================== yangi savollar (qamrov)
B.yangi(("Radioaktiv preparat nurlanishini o‘rganishda preparat va Geiger hisoblagichi orasiga turli yutgichlar qo‘yildi; "
         "o‘lchash natijalari chizmadagi jadvalda berilgan. Preparat olib qo‘yilganda hisoblagich minutiga 50 ta zarrani "
         "qayd etadi (tabiiy fon). Preparat qanday nurlanishlar chiqaradi?"),
        "fzi_140", ["K5", "K4", "K1", "K8"], daraja=4, t2=None,
        var={"A": "α va β", "B": "faqat α", "C": "β va γ", "D": "α, β va γ"}, kalit="A",
        xato={"B": "alyuminiy ham faqat α-zarralarni to‘xtatadi deb, qog‘oz va alyuminiydagi kamayishni bitta nurlanishga yozish",
              "C": "qog‘ozdagi kamayishni β-zarralar yutilishi deb, alyuminiydan keyingi 50 ta/min ni γ-nurlanish deb olish",
              "D": "fonni (50 ta/min) qo‘rg‘oshindan ham o‘tadigan γ-nurlanish deb talqin qilish"},
        integ="Radioaktiv nurlanish turlari va ularning o‘tuvchanligi; jadval tahlili; fonni hisobga olish",
        sabab="fzi_140 da α, β, γ nurlanishlarning tabiati va o‘tuvchanligi bo‘yicha eksperimental savol yo‘q edi (K4, K5).",
        y=Y("Qayd etish (ta/min): yutgichsiz 1250; qog‘oz 850; alyuminiy 5 mm — 50; qo‘rg‘oshin 5 sm — 50; fon 50.",
            "Preparat nurlanishining tarkibi.",
            "α-zarralarni qog‘oz varag‘i to‘xtatadi; β-zarralar qog‘ozdan o‘tadi, lekin bir necha millimetr alyuminiyda yutiladi; "
            "γ-nurlanish alyuminiydan deyarli to‘liq o‘tadi va faqat qalin qo‘rg‘oshinda sezilarli susayadi. Hisoblagich doim fonni ham qayd etadi.",
            "Har bir nurlanish hissasi = qo‘shni yutgichlar oldi va ortidagi qayd etishlar farqi; sof qiymat = o‘lchov − fon.",
            "Qog‘oz: 1250 − 850 = 400 ta/min — α. Alyuminiy: 850 − 50 = 800 ta/min — β. Alyuminiydan keyin faqat fon (50) qoladi, "
            "qo‘rg‘oshin hech narsani o‘zgartirmaydi ⇒ γ yo‘q. Javob: α va β.",
            "Eksperimental xulosa chiqarishdan oldin fon darajasini aniqlang: fonga teng qoldiq — «nurlanish yo‘q» degani. "
            "γ bor bo‘lganda alyuminiydan keyingi qiymat fondan sezilarli katta bo‘lardi."),
        rasm=ch(sv(480, 270,
                   R(20, 48, 32, 32, fill=KUL), T(36, 38, "preparat", fs=12), AR(54, 64, 110, 64, KN),
                   R(116, 30, 12, 68, fill=ICH), T(122, 22, "yutgich", fs=12), AR(130, 64, 186, 64, KN),
                   hisoblagich(190, 47, 120, 34), L(310, 64, 340, 64), R(340, 49, 70, 30, fill="#fff"), T(375, 69, "N, ta/min", fs=12),
                   R(30, 120, 420, 140, fill="#fff"), L(30, 148, 450, 148), L(250, 120, 250, 260),
                   *[L(30, y, 450, y, w=1, rang=KUL) for y in (176, 204, 232)],
                   T(140, 139, "Yutgich", fs=14, b=True), T(350, 139, "Qayd etish, ta/min", fs=14, b=True),
                   *[T(140, y, a, fs=14) + T(350, y, b, fs=14) for y, a, b in
                     ((167, "yo‘q", "1250"), (195, "qog‘oz varag‘i", "850"), (223, "alyuminiy, 5 mm", "50"), (251, "qo‘rg‘oshin, 5 sm", "50"))])))

B.yangi(("Yadro reaktorida tez neytronlar grafit (uglerod-12) yadrolari bilan to‘qnashib sekinlashadi. Har bir to‘qnashuvni "
         "boshda tinch turgan erkin yadro bilan markaziy elastik to‘qnashuv deb hisoblang. Neytron energiyasi 2 MeV dan 0,025 eV "
         "gacha kamayishi uchun kamida nechta to‘qnashuv kerak? Massalar nisbatini massa sonlari nisbatiga teng deb oling."),
        "fzi_143", ["K3", "K6", "K7", "K2"], daraja=5, ifoda="ceil(log(2e6/0.025)/log(169/121))", birlik="ta",
        xatolar=[("ceil(log(2e6/0.025)/log(13/11))", "neytron tezligining nisbatini (11/13) energiya nisbati deb olish — kvadratni unutish"),
                 ("ceil(log(2e6/0.025)/log(169/48))", "yadroga o‘tgan energiya ulushini (48/169) neytronda qolgan ulush deb olish"),
                 ("ceil(log(2e6/0.025)/log(12))", "har to‘qnashuvda energiya massalar nisbati (12 marta) qadar kamayadi deb hisoblash")],
        t2="ceil(log10(8e7)/log10((13/11)**2))",
        integ="Yadro reaktori (neytronlarni sekinlatish) + impuls va energiya saqlanishi (elastik to‘qnashuv) + geometrik progressiya",
        sabab="fzi_143 da zanjir reaksiya va reaktor fizikasi (sekinlatkich vazifasi) bo‘yicha savol yo‘q edi; mexanika bilan tabiiy integratsiya.",
        y=Y("m_n : M_C = 1 : 12; E₀ = 2 MeV = 2·10⁶ eV; E = 0,025 eV; to‘qnashuvlar markaziy elastik, yadro boshda tinch.",
            "Kerakli to‘qnashuvlarning eng kichik soni N.",
            "Har bir to‘qnashuvda impuls va kinetik energiya saqlanadi. Markaziy to‘qnashuvdan keyin neytron tezligi "
            "v₁ = v₀(m − M)/(m + M) bo‘ladi; energiya har safar bir xil ulushga kamayadi — geometrik progressiya.",
            "E₁/E₀ = ((M − m)/(M + m))² = (11/13)² = 121/169; E_N = E₀·(121/169)^N.",
            "E₀/E = 2·10⁶/0,025 = 8·10⁷. N = ln(8·10⁷)/ln(169/121) = 18,20/0,334 ≈ 54,5 ⇒ kamida 55 ta to‘qnashuv.",
            "Yengil sekinlatkich yaxshiroq: vodorodda (M = m) markaziy to‘qnashuvda neytron bir urilishda to‘xtaydi. Haqiqiy "
            "(markaziy bo‘lmagan) to‘qnashuvlarda grafitda ~110 ta to‘qnashuv kerak — model chegarasini anglash muhim."),
        rasm=ch(sv(480, 200,
                   T(18, 65, "oldin", anc="start", fs=13), doira(90, 60, 8, "n", fs=11), AR(100, 60, 205, 60, KV, "E₀ = 2 MeV", dx=-55, dy=-12),
                   doira(240, 60, 20, "C", fill=PRO, fs=13), T(240, 100, "¹²C (tinch)", fs=13),
                   L(18, 118, 462, 118, rang=KUL, w=1, dash="4 4"),
                   T(18, 165, "keyin", anc="start", fs=13), doira(180, 160, 8, "n", fs=11), AR(170, 160, 100, 160, KV, "v₁", dy=-10),
                   doira(240, 160, 20, "C", fill=PRO, fs=13), AR(262, 160, 340, 160, KV, "v₂", dy=-10),
                   T(360, 55, "markaziy", anc="start", fs=13), T(360, 75, "elastik zarba", anc="start", fs=13),
                   T(300, 190, "E = 0,025 eV gacha: N = ?", anc="start", fs=13))))

B.yangi(("Mass-spektrografda bir marta ionlashgan ²³⁵U⁺ va ²³⁸U⁺ ionlari 10 kV potensiallar farqi bilan tezlatilib, induksiyasi "
         "1 T bo‘lgan bir jinsli magnit maydonga induksiya chiziqlariga tik uchib kiradi va yarim aylana chizib fotoplastinkaga "
         "tushadi. Plastinkadagi ikki iz orasidagi masofani toping. 1 m.a.b. = 1,66·10⁻²⁷ kg, e = 1,6·10⁻¹⁹ C, ion massasini "
         "massa soniga mos deb oling."),
        "fzi_140", ["K5", "K3", "K6", "K8"], daraja=5,
        ifoda="2*(sqrt(2*238*1.66e-27*1e4/1.6e-19)-sqrt(2*235*1.66e-27*1e4/1.6e-19))*1000", birlik="mm",
        xatolar=[("(sqrt(2*238*1.66e-27*1e4/1.6e-19)-sqrt(2*235*1.66e-27*1e4/1.6e-19))*1000",
                  "izlar orasidagi masofani diametrlar emas, radiuslar farqi deb olish"),
                 ("2*sqrt(2*235*1.66e-27*1e4/1.6e-19)*3/235*1000", "ionlar bir xil tezlikda uchadi deb, radiusni massaga to‘g‘ri proporsional olish"),
                 ("2*(sqrt(238*1.66e-27*1e4/1.6e-19)-sqrt(235*1.66e-27*1e4/1.6e-19))*1000", "qU = mv²/2 da 2 ni unutish")],
        t2="2*sqrt(2*235*1.66e-27*1e4/1.6e-19)*(sqrt(238/235)-1)*1000",
        integ="Izotoplar (yadro tarkibi) + elektr maydonda tezlatish (energiya saqlanishi) + Lorens kuchi",
        sabab="fzi_140 da izotoplar va ularni ajratish usullari (mass-spektrometriya) bo‘yicha savol yo‘q edi; tajriba (K5) kompetensiyasi.",
        y=Y("q = e, U = 10⁴ V, B = 1 T; m₁ = 235·1,66·10⁻²⁷ kg, m₂ = 238·1,66·10⁻²⁷ kg.",
            "Fotoplastinkadagi izlar orasidagi masofa Δx.",
            "Izotoplar kimyoviy jihatdan bir xil, faqat massasi bilan farq qiladi. Bir xil kuchlanishda ionlar bir xil kinetik "
            "energiya oladi, lekin impulslari har xil; magnit maydonda radiuslar impulsga proporsional. Iz kirish tirqishidan "
            "diametr (2r) masofada hosil bo‘ladi.",
            "qU = mv²/2; r = mv/(qB) = √(2mU/q)/B; Δx = 2(r₂ − r₁).",
            "r₁ = √(2·3,90·10⁻²⁵·10⁴/1,6·10⁻¹⁹) ≈ 0,2208 m; r₂ = r₁√(238/235) ≈ 0,2222 m. Δx = 2·(0,2222 − 0,2208) ≈ 2,81·10⁻³ m = 2,81 mm.",
            "r ∝ √m bo‘lgani uchun nisbiy farq Δr/r ≈ Δm/(2m) ≈ 0,64 % — izotoplarni ajratish qiyin. Chizma masshtabsiz: haqiqiy "
            "yarim aylanalar deyarli ustma-ust tushadi."),
        rasm=ch(sv(460, 270,
                   R(20, 30, 420, 180, fill="none", rang=KB, sw=1.2), maydon(45, 50, 10, 4, 40, bosh=((120, 70, 340, 130), (360, 30, 440, 70))),
                   T(415, 50, "B", rang=KB, fs=16),
                   L(20, 210, 440, 210, w=4), T(60, 232, "fotoplastinka", fs=12),
                   P("M400 210 A110 110 0 0 0 180 210", rang=KV, w=2), P("M400 210 A125 125 0 0 0 150 210", rang=KV, w=2, dash="7 4"),
                   T(290, 125, "²³⁵U⁺", fs=14, rang=KV), T(275, 80, "²³⁸U⁺", fs=14, rang=KV),
                   R(385, 238, 30, 22, fill=ICH), T(375, 254, "U = 10 kV", anc="end", fs=12), AR(400, 238, 400, 214, KV),
                   olcham(150, 222, 180, 222, ""), T(165, 252, "Δx = ?", fs=13), T(30, 22, "masshtabsiz", anc="start", fs=12))))

B.yangi(("Reaktorda neytronlarni ko‘paytirish koeffitsiyenti k = 1,005, bitta neytron avlodining o‘rtacha yashash vaqti "
         "(kechikkan neytronlar bilan birga) 0,1 s. Boshqaruv sterjenlari qo‘zg‘atilmasa, reaktor quvvati qancha vaqtda ikki marta ortadi?"),
        "fzi_143", ["K3", "K1", "K2", "K8"], daraja=4, ifoda="0.1*log(2)/log(1.005)", birlik="s",
        xatolar=[("0.1*1/0.005", "neytronlar soni har avlodda 0,005 tadan qo‘shiladi deb, chiziqli o‘sish: N = N₀(1 + 0,005n)"),
                 ("log(2)/log(1.005)", "avlodlar sonini sekundlar soni deb olish — avlod vaqtini unutish"),
                 ("0.1*log10(2)/log(1.005)", "suratda o‘nli, maxrajda natural logarifmni aralashtirish")],
        t2="0.1/log2(1.005)",
        integ="Zanjir reaksiya + eksponensial o‘sish (radioaktiv yemirilish qonunining «teskari» ko‘rinishi)",
        sabab="fzi_143 da zanjir yadro reaksiyasi va ko‘paytirish koeffitsiyenti tushunchasi tekshirilmagan edi.",
        y=Y("k = 1,005; avlod vaqti τ = 0,1 s; quvvat neytronlar soniga proporsional.",
            "Quvvat ikki marta ortadigan vaqt t₂.",
            "Har avlodda neytronlar soni k marta ortadi; bo‘linishlar soni va demak quvvat neytronlar soniga proporsional. "
            "n avloddan keyin N = N₀kⁿ — eksponensial o‘sish.",
            "kⁿ = 2 ⇒ n = ln 2/ln k; t₂ = n·τ.",
            "n = 0,693/0,004988 ≈ 139 avlod; t₂ = 139·0,1 ≈ 13,9 s.",
            "k ning 1 dan atigi 0,5 % ga oshishi ham quvvatni 14 s da ikki baravar oshiradi. Agar faqat tezkor neytronlar bo‘lsa "
            "(τ ~ 10⁻⁴ s), bu vaqt mingdan bir qismga qisqarar edi — reaktorni boshqarish aynan kechikkan neytronlar tufayli mumkin."),
        rasm=ch(sv(480, 210,
                   R(130, 40, 220, 150, fill=ICH, rx=8), T(240, 30, "faol zona", fs=13),
                   R(178, 40, 12, 88, fill=KUL), R(290, 40, 12, 70, fill=KUL), T(370, 52, "sterjenlar", anc="start", fs=13),
                   L(304, 48, 366, 48, rang=KUL, w=1),
                   *[doira(x, y, 9, "U", fs=10, fill=PRO) for x, y in ((165, 160), (240, 105), (320, 160))],
                   AR(175, 156, 228, 112, KV), AR(250, 112, 308, 154, KV), AR(240, 116, 240, 170, KV), AR(330, 154, 345, 120, KV),
                   T(370, 140, "k = 1,005", anc="start", fs=14), T(370, 165, "τ = 0,1 s", anc="start", fs=14),
                   T(60, 115, "P(t) = ?", fs=14))))

B.yoz()
