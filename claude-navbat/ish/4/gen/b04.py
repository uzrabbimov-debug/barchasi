# -*- coding: utf-8 -*-
"""4-bo‘lim. SAQLANISH QONUNLARI — audit, takomillashtirish va chizmalar (rangli uslub)."""
from k import *

B = Bolim(4)
TO = "Tekshiruv ifodasi qayta hisoblandi"

# ------------------------------------------------------------------ rangli uslub (TEST_SPEC «RANGLI USLUB»)
KQ = "#D64545"; TV = "#1F6FD1"; TA = "#1E9E5A"; ICH = "#E8ECF8"; SY = "#CFE6FA"; KUL = "#8A8FB0"
_MK = {"F": ("mF", KQ), "v": ("mV", TV), "a": ("mA", TA), "s": ("oq", S)}
DEF = "<defs>" + "".join(
    f"<marker id='{i}' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='7' markerHeight='7' orient='auto-start-reverse'>"
    f"<path d='M0 0 L10 5 L0 10 z' fill='{r}'/></marker>" for i, r in (("mF", KQ), ("mV", TV), ("mA", TA))) + "</defs>"


def sv(w, h, *q):
    return ch(svg(w, h, DEF, *q))


def AR(x1, y1, x2, y2, k="v", matn=None, dx=0, dy=-8, anc="middle", dash=None, w=2.2, fs=15):
    """Rangli strelka: k = F (kuch, qizil), v (tezlik, ko‘k), a (tezlanish, yashil), s (qora)."""
    m, r = _MK[k]
    s = (f"<line x1='{x1:g}' y1='{y1:g}' x2='{x2:g}' y2='{y2:g}' stroke='{r}' stroke-width='{w}' marker-end='url(#{m})'"
         + (f" stroke-dasharray='{dash}'" if dash else "") + "/>")
    if matn:
        s += T(x2 + dx, y2 + dy, matn, anc=anc, rang=r, fs=fs)
    return s


def J(x, y, w, h, nom=None, fs=14, dash=None):
    """Jism (to‘g‘ri to‘rtburchak): chap-yuqori (x, y)."""
    s = (f"<rect x='{x:g}' y='{y:g}' width='{w:g}' height='{h:g}' fill='{ICH}' stroke='{S}' stroke-width='2'"
         + (f" stroke-dasharray='{dash}'" if dash else "") + "/>")
    if nom:
        s += T(x + w / 2, y + h / 2 + 5, nom, fs=fs)
    return s


def Jq(x, y, alfa, w=44, h=26, nom=None, fs=14):
    """Qiya sirtda turgan jism: (x, y) — pastki markaz, alfa — SVG burish burchagi (soat mili bo‘yicha)."""
    return (f"<g transform='translate({x:.1f},{y:.1f}) rotate({alfa:g})'>"
            f"<rect x='{-w / 2:g}' y='{-h:g}' width='{w}' height='{h}' fill='{ICH}' stroke='{S}' stroke-width='2'/>"
            + (T(0, -h / 2 + 5, nom, fs=fs) if nom else "") + "</g>")


def shar(x, y, r, nom=None, fs=14, dash=None):
    s = (f"<circle cx='{x:g}' cy='{y:g}' r='{r:g}' fill='{ICH}' stroke='{S}' stroke-width='2'"
         + (f" stroke-dasharray='{dash}'" if dash else "") + "/>")
    if nom:
        s += T(x, y + 5, nom, fs=fs)
    return s


def avto(x, y, nom=None):
    """Avtomobil: (x, y) — chap-pastki g‘ildiraklar sathi."""
    return (P(f"M{x} {y - 8} L{x} {y - 30} L{x + 22} {y - 30} L{x + 34} {y - 48} L{x + 78} {y - 48} L{x + 92} {y - 30} "
              f"L{x + 110} {y - 30} L{x + 110} {y - 8} Z", fill=ICH)
            + C(x + 24, y - 8, 8, fill="#fff") + C(x + 86, y - 8, 8, fill="#fff")
            + (T(x + 55, y - 15, nom, fs=13) if nom else ""))


def zanjir(pts, r=3.2):
    return "".join(C(x, y, r, rang=S, fill=KUL, w=1) for x, y in pts)


# ------------------------------------------------------------------ 1
B.asl(1, "saqlandi", 4, "fzi_033", ["K1", "K6", "K2"], asl_daraja=4, t2="(1-((1-4)/(1+4))**2)*100",
      integ="Impulsning saqlanishi + kinetik energiya (fzi_035)",
      fizik="Model to‘g‘ri: markaziy elastik urilishda impuls va kinetik energiya saqlanadi; ulush 4m₁m₂/(m₁ + m₂)².",
      mat=f"{TO}: 64 %; ikkinchi usul — birinchi shar tezligi (m₁ − m₂)v/(m₁ + m₂) = −0,6v, unda qolgan ulush 0,36, uzatilgani 1 − 0,36 = 0,64.",
      y=Y("m₁ = 1 kg (harakatda), m₂ = 4 kg (tinch); urilish markaziy va elastik.",
          "Birinchi shar kinetik energiyasining ikkinchi sharga o‘tgan ulushi.",
          "Elastik markaziy urilish: sharlar bir to‘g‘ri chiziq bo‘ylab harakatlanadi, impuls ham, kinetik energiya ham saqlanadi.",
          "m₁v = m₁v₁ + m₂v₂; m₁v²/2 = m₁v₁²/2 + m₂v₂²/2 ⇒ v₂ = 2m₁v/(m₁ + m₂), v₁ = (m₁ − m₂)v/(m₁ + m₂).",
          "v₂ = 2·1·v/5 = 0,4v. Uzatilgan ulush: m₂v₂²/(m₁v²) = 4·0,16 = 0,64 = 64 %. Tekshirish: v₁ = −0,6v, birinchi sharda 0,36 = 36 % qoladi, 36 % + 64 % = 100 %.",
          "Uzatilgan ulush 4m₁m₂/(m₁ + m₂)² massalar teng bo‘lganda 100 % ga yetadi — massalar qancha farq qilsa, energiya shuncha yomon uzatiladi (yadro reaktorida neytronlarni sekinlatish uchun yengil yadrolar tanlanishining sababi)."),
      xato={"A": "energiya massalarga teskari proporsional emas, m₁/(m₁ + m₂) ulushda taqsimlanadi deb olish",
            "B": "birinchi sharda qolgan ulushni uzatilgan ulush deb olish",
            "D": "energiya massalarga proporsional taqsimlanadi deb m₂/(m₁ + m₂) ni olish"},
      rasm=sv(460, 160,
              zamin(30, 430, 124), shar(110, 108, 16, "m₁"), AR(132, 108, 200, 108, "v", "v", dx=12, dy=5, anc="start"),
              shar(300, 98, 26, "m₂"), T(110, 150, "1 kg", fs=14), T(300, 150, "4 kg", fs=14), T(300, 58, "tinch", fs=14)))

# ------------------------------------------------------------------ 2
B.asl(2, "saqlandi", 4, "fzi_033", ["K3", "K6", "K8"], asl_daraja=4, t2="(0.01*500)**2/(2*1**2*10)",
      integ="Impulsning saqlanishi (noelastik urilish) + to‘liq mexanik energiyaning saqlanishi (fzi_038)",
      fizik="Model to‘g‘ri: urilish bosqichida impuls, ko‘tarilish bosqichida mexanik energiya saqlanadi; yashik massasi 0,99 kg — o‘q bilan 1 kg.",
      mat=f"{TO}: 1,25 m; ikkinchi usul — h = (mv)²/(2g(m + M)²).",
      y=Y("m = 10 g = 0,01 kg, v = 500 m/s, M = 0,99 kg, g = 10 m/s².",
          "Yashikning ko‘tarilish balandligi h.",
          "Ikki bosqich: 1) o‘q yashikda qolishi — qisqa noelastik urilish, impuls saqlanadi, energiya qisman issiqlikka aylanadi; 2) yashik o‘q bilan birga ko‘tariladi — mexanik energiya saqlanadi.",
          "mv = (m + M)u; (m + M)u²/2 = (m + M)gh.",
          "u = 0,01·500/1 = 5 m/s; h = u²/(2g) = 25/20 = 1,25 m. O‘q energiyasi 1 250 J, yashik energiyasi 12,5 J — 99 % issiqlikka aylangan.",
          "Ballistik mayatnik masalasida saqlanish qonunlarini bosqichma-bosqich qo‘llang: bitta bosqichga ikki qonunni birdaniga yozish — eng ko‘p uchraydigan xato."),
      xato={"A": "kvadratni unutish: h = u/(2g)",
            "C": "energiya formulasida 1/2 ni unutish: h = u²/g",
            "D": "noelastik urilishda ham energiya saqlanadi deb, o‘q energiyasini to‘liq ko‘tarilishga sarflash"},
      rasm=sv(460, 220,
              shift(180, 320, 30), L(250, 30, 250, 140), J(215, 140, 70, 45, "M"),
              P("M250 30 L310 118", rang=KUL, w=1.4, dash="5 4"), J(275, 118, 70, 45, dash="5 4"),
              R(80, 158, 22, 6, fill=S, rang=S), AR(108, 161, 200, 161, "v", "v = 500 m/s", dx=-45, dy=-12),
              T(91, 185, "m = 10 g", fs=14), T(250, 210, "M = 0,99 kg", fs=14),
              olcham(380, 185, 380, 163, "", d=(0, 0)), T(392, 180, "h", anc="start")))

# ------------------------------------------------------------------ 3
B.asl(3, "saqlandi", 4, "fzi_033", ["K1", "K3", "K8"], asl_daraja=4, t2="3-3*120/(60+120)",
      integ="Impulsning saqlanishi + harakatning nisbiyligi (fzi_004)",
      fizik="Model to‘g‘ri: gorizontal tashqi kuch yo‘q (suv qarshiligi hisobga olinmaydi) — tizim massa markazi joyida qoladi.",
      mat=f"{TO}: 1 m; ikkinchi usul — odamning qirg‘oqqa nisbatan ko‘chishi 3·M/(m + M) = 2 m, qayiqniki 3 − 2 = 1 m.",
      y=Y("M = 120 kg, qayiq uzunligi l = 3 m, odam massasi m = 60 kg.",
          "Qayiqning qirg‘oqqa nisbatan ko‘chishi x.",
          "Odam–qayiq tizimiga gorizontal tashqi kuch ta’sir etmaydi: tizim impulsi har onda nol, massa markazi siljimaydi.",
          "m(l − x) = Mx (odamning va qayiqning qirg‘oqqa nisbatan ko‘chishlari qarama-qarshi).",
          "60(3 − x) = 120x ⇒ 180 = 180x ⇒ x = 1 m; odam qirg‘oqqa nisbatan 2 m ko‘chadi.",
          "Javob odamning qanday yurganiga (tez, sekin, to‘xtab-to‘xtab) bog‘liq emas — faqat massa markazining holati muhim."),
      xato={"B": "odam qirg‘oqqa nisbatan ham 3 m yurdi deb, mx = Ml dan x = 1,5 m olish",
            "C": "odamning qirg‘oqqa nisbatan ko‘chishini qayiqniki deb olish",
            "D": "qayiq odam bilan teng masofaga suriladi deb olish"},
      rasm=sv(460, 210,
              suv(20, 140, 420, 50, SY), PG([(60, 118), (380, 118), (350, 162), (90, 162)], fill=ICH),
              T(220, 148, "M = 120 kg", fs=14), C(100, 70, 8, fill="#fff"), L(100, 78, 100, 116, w=3),
              T(100, 50, "m = 60 kg", fs=14), AR(120, 92, 340, 92, "v", dash="6 4"), T(230, 84, "odam yo‘li", fs=13, rang=TV),
              olcham(90, 185, 350, 185, "l = 3 m", d=(0, -6))))

# ------------------------------------------------------------------ 4 — tahrirlandi
B.asl(4, "tahrirlandi", 5, "fzi_033", ["K3", "K6", "K7", "K8"], asl_daraja=5, t2="(2*4-4/2)",
      integ="Impulsning saqlanishi + gorizontga burchak ostida otilgan jism (fzi_010)",
      sabab="Asl A variant (3 km) hech qanday tipik xatodan kelib chiqmaydi; o‘rniga impuls o‘rniga energiya saqlanishini qo‘llash xatosi (u = v√2, 4,83 km) qo‘yildi; variantlar o‘sish tartibida.",
      fizik="Model to‘g‘ri: eng yuqori nuqtada tezlik gorizontal; bo‘laklar bir xil vaqtda tushadi; massa markazi 4 km ga tushadi (tekshiruv).",
      mat=f"{TO}: 6 km; ikkinchi usul — massa markazi: (x₁ + x₂)/2 = 4 km, x₁ = 2 km ⇒ x₂ = 6 km.",
      var={"A": "4 km", "B": "4,83 km", "C": "6 km", "D": "8 km"}, kalit="C",
      y=Y("Portlashsiz uchish uzoqligi L = 4 km; eng yuqori nuqtada teng ikki bo‘lak; biri tezliksiz tik tushadi.",
          "Ikkinchi bo‘lakning to‘pdan uzoqligi.",
          "Portlash ichki kuchlar ta’sirida bir zumda sodir bo‘ladi — portlash paytida impuls saqlanadi (energiya esa portlovchi modda hisobiga ortadi). Bo‘laklar eng yuqori nuqtadan bir xil vaqt tushadi.",
          "mv = (m/2)·0 + (m/2)u ⇒ u = 2v; tushish vaqtida gorizontal ko‘chish x = u·t.",
          "Portlashsiz snaryad eng yuqori nuqtadan keyin yana L/2 = 2 km uchardi. Ikkinchi bo‘lak 2 marta tez — 4 km uchadi. Jami 2 + 4 = 6 km. Tekshirish: massa markazi (2 + 6)/2 = 4 km — portlash ichki kuch bo‘lgani uchun uni o‘zgartirmaydi.",
          "Ichki kuchlar massa markazi harakatini o‘zgartira olmaydi: bo‘laklar bir vaqtda yerga tushsa, ularning massa markazi portlashsiz tushish nuqtasida bo‘ladi."),
      xato={"A": "ikkinchi bo‘lak massa markazi tushadigan nuqtaga tushadi deb olish — massa markazi bilan bo‘lakni adashtirish",
            "B": "impuls o‘rniga kinetik energiya saqlanadi deb, u = v√2 dan 2 + 2√2 km olish",
            "D": "ikkinchi bo‘lak 2v tezlik bilan to‘pdan boshlab butun uchish vaqtida uchadi deb 2L olish"},
      rasm=sv(480, 240,
              zamin(20, 460, 190), PG([(30, 190), (58, 172), (64, 180), (40, 190)], fill=S),
              P("M45 185 Q220 -90 400 190", rang=KUL, w=1.4, dash="7 5"), nuqta(222, 52, "portlash", (0, -14)),
              nuqtali(222, 60, 222, 190), C(214, 62, 6, fill=ICH), AR(232, 52, 300, 52, "v", "u", dx=12, dy=5, anc="start"),
              olcham(45, 215, 400, 215, "L = 4 km (portlashsiz)", d=(0, 18))))

# ------------------------------------------------------------------ 5 — murakkablashtirildi
B.asl(5, "murakkablashtirildi", 5, "fzi_037", ["K1", "K6", "K7", "K8"], asl_daraja=2,
      integ="Prujina potensial energiyasi + og‘irlik kuchi ishi + mexanik ish (fzi_034)",
      sabab="Asl savol bitta formulaga son qo‘yish (2-daraja). Yuk osilgan vertikal prujina olindi: qo‘l bajargan ish prujina energiyasi o‘zgarishidan og‘irlik kuchi ishi qadar kam — yashirin energetik bog‘lanish.",
      fizik="Asl javob (0,8 J) to‘g‘ri edi. Yangi model: yuk sekin tortiladi (kinetik energiya nolga yaqin), qo‘l ishi = ΔE_pruj − mgΔx; muvozanatdan hisoblangan siljish uchun ish kΔ²/2.",
      mat="Yangi javob 0,4 J ikki usulda: 0,8 − 10·0,04 = 0,4 J va 500·0,04²/2 = 0,4 J.",
      savol=("Bikrligi 500 N/m bo‘lgan vertikal prujinaga osilgan yuk muvozanatda turibdi, bunda prujina 2 sm ga cho‘zilgan. "
             "Yukni qo‘l bilan sekin pastga tortib, prujina cho‘zilishini 6 sm ga yetkazishdi. Qo‘l qancha ish bajardi? g = 10 m/s²."),
      ifoda="500*(0.06**2-0.02**2)/2-500*0.02*0.04", birlik="J", r=2,
      xatolar=[("500*(0.06**2-0.02**2)/2", "og‘irlik kuchining musbat ishini hisobga olmay, faqat prujina energiyasi o‘zgarishini olish"),
               ("500*(0.06**2-0.02**2)/2+500*0.02*0.04", "og‘irlik kuchi ishini ishora xatosi bilan qo‘shish"),
               ("500*(0.06**2-0.02**2)", "prujina energiyasi formulasida 1/2 ni unutish va og‘irlikni hisobga olmaslik")],
      t2="500*(0.06-0.02)**2/2",
      y=Y("k = 500 N/m, muvozanatda x₁ = 2 sm, oxirida x₂ = 6 sm; yuk sekin tortiladi.",
          "Qo‘lning ishi A.",
          "Yukka qo‘l, og‘irlik va elastiklik kuchi ta’sir etadi. Harakat sekin — kinetik energiya o‘zgarmaydi, demak qo‘l ishi va og‘irlik ishi yig‘indisi prujina energiyasi o‘zgarishiga teng.",
          "A + mg(x₂ − x₁) = k(x₂² − x₁²)/2; muvozanatda mg = kx₁.",
          "mg = 500·0,02 = 10 N. ΔE_pruj = 250·(0,0036 − 0,0004) = 0,8 J; og‘irlik ishi 10·0,04 = 0,4 J. A = 0,8 − 0,4 = 0,4 J. Tekshirish: muvozanatdan Δ = 4 sm siljishda qo‘l kuchi 0 dan kΔ = 20 N gacha chiziqli o‘sadi, A = kΔ²/2 = 0,4 J.",
          "Og‘irlik maydonidagi prujina uchun energiyani muvozanat holatidan hisoblash qulay: «og‘irlik + prujina» tizimi bikrligi k bo‘lgan bitta prujina kabi ishlaydi."),
      rasm=sv(460, 250,
              shift(60, 400, 30), prujina(130, 30, 130, 106, n=8), J(110, 106, 40, 30, "m"),
              prujina(320, 30, 320, 138, n=10), J(300, 138, 40, 30, "m"), AR(320, 170, 320, 222, "F", "F", dx=12, dy=-6, anc="start"),
              nuqtali(80, 90, 380, 90), T(225, 84, "deformatsiyasiz", fs=13, rang=KUL),
              T(130, 160, "x₁ = 2 sm", fs=14), T(260, 240, "x₂ = 6 sm", fs=14), T(225, 60, "k = 500 N/m", fs=14)))

# ------------------------------------------------------------------ 6
B.asl(6, "saqlandi", 5, "fzi_038", ["K3", "K6", "K7"], asl_daraja=5, t2="sqrt(2*10*(1/2-1/32))",
      integ="Potensial energiya (fzi_036) + massa markazi + energiyaning saqlanishi",
      fizik="Model to‘g‘ri: stol silliq, zanjir uzilmaydi; energiya massa markazi pasayishi orqali hisoblanadi.",
      mat=f"{TO}: 3,06 m/s; ikkinchi usul — v² = g(L² − l²)/L, l = L/4.",
      y=Y("Zanjir uzunligi L = 1 m, boshida osilgan qism l = L/4, stol silliq, g = 10 m/s².",
          "Zanjir stoldan to‘liq tushgan paytdagi tezlik v.",
          "Ishqalanish yo‘q — mexanik energiya saqlanadi. Zanjirning barcha bo‘laklari bir xil tezlikka ega; potensial energiya o‘zgarishi massa markazining pasayishi bilan aniqlanadi.",
          "mv²/2 = mgΔh_mm; osilgan qism massa markazi l/2 chuqurlikda.",
          "Boshida: osilgan m/4 qismning potensial energiyasi −(m/4)g·L/8 = −mgL/32, stoldagi qismniki 0. Oxirida: −mgL/2. Δh = L/2 − L/32 = 15L/32. v = √(2g·15L/32) = √(150/16) ≈ 3,06 m/s.",
          "Uzluksiz jismlarda energiyani massa markazi orqali hisoblang; tekshiruv sifatida v² = g(L² − l²)/L formulasi l = L da v = 0 ni berishini ko‘ring."),
      xato={"A": "faqat dastlab osilgan qismni nuqtaviy jism kabi L/4 ga tushgan deb olish: √(2g·L/4)",
            "B": "butun zanjirning massa markazi boshida L/8 chuqurlikda deb, pasayishni 3L/8 olish",
            "D": "zanjirni nuqtaviy jism kabi L balandlikdan tushgan deb olish: √(2gL)"},
      rasm=sv(440, 240,
              f"<rect x='40' y='92' width='260' height='130' fill='url(#sht)' stroke='none'/>", L(40, 92, 300, 92), L(300, 92, 300, 222),
              zanjir([(120 + 8 * i, 88) for i in range(23)]), zanjir([(305, 96 + 8 * i) for i in range(8)]),
              olcham(120, 64, 300, 64, "3L/4", d=(0, -6)), olcham(330, 92, 330, 158, "L/4", d=(22, 4)),
              T(160, 30, "L = 1 m, stol silliq", fs=14)))

# ------------------------------------------------------------------ 7
B.asl(7, "saqlandi", 5, "fzi_038", ["K3", "K6", "K1"], asl_daraja=4, t2="0.5*10*(2*(3-2)-1)",
      integ="Energiyaning saqlanishi + aylana bo‘ylab harakat dinamikasi (fzi_011, fzi_022)",
      fizik="Model to‘g‘ri: eng yuqori nuqtada N va mg ikkalasi markazga yo‘nalgan.",
      mat=f"{TO}: 5 N; ikkinchi usul — umumiy formula N = mg(2H/R − 5) = 0,5·10·(6 − 5) = 5 N.",
      y=Y("m = 0,5 kg, boshlang‘ich balandlik H = 3R, v₀ = 0, nov silliq, g = 10 m/s².",
          "Halqaning eng yuqori nuqtasidagi bosim kuchi N.",
          "Silliq novda mexanik energiya saqlanadi; eng yuqori nuqtada jism aylana bo‘ylab harakatlanadi — markazga intilma tezlanishni og‘irlik va reaksiya kuchi birga beradi.",
          "mgH = mg·2R + mv²/2; N + mg = mv²/R.",
          "v² = 2g(3R − 2R) = 2gR; N = m·2gR/R − mg = mg = 5 N. Nyutonning III qonuniga ko‘ra jism halqaga ham 5 N bilan bosadi.",
          "Javobning R ga bog‘liq emasligi — tekshirish belgisi: energiya va dinamika tenglamalarida R qisqaradi. H = 2,5R da N = 0 — halqadan o‘tishning chegaraviy sharti."),
      xato={"A": "eng yuqori nuqtadan o‘tishning chegaraviy holati (N = 0) deb olish",
            "C": "N = mv²/R — og‘irlik kuchini dinamika tenglamasiga kiritmaslik",
            "D": "og‘irlik kuchi yo‘nalishini teskari olish: N = mv²/R + mg"},
      rasm=sv(440, 230,
              P("M70 20 Q100 200 240 200 L300 200", w=2.5), C(300, 140, 60, rang=S, fill="none", w=2.5),
              J(62, 6, 22, 14), olcham(40, 20, 40, 200, "3R", d=(-20, 4)), L(300, 140, 342, 98, w=1.3),
              T(330, 128, "R", fs=14), nuqta(300, 80, "A", (0, -10)), zamin(20, 420, 202), T(370, 40, "m = 0,5 kg", fs=14)))

# ------------------------------------------------------------------ 8 — tahrirlandi
B.asl(8, "tahrirlandi", 5, "fzi_038", ["K3", "K6", "K8"], asl_daraja=4, t2="degrees(atan2(sqrt(1-(2/3)**2), 2/3))",
      integ="Energiyaning saqlanishi + aylana bo‘ylab harakat dinamikasi (fzi_022)",
      sabab="Asl C (60°) va D (70,5°) variantlari tipik xato bilan izohlanmagan. 60° og‘irlikni ip yo‘nalishiga proyeksiyalamaslik xatosi bilan asoslandi; 70,5° o‘rniga og‘irlik tashkil etuvchisini butunlay unutish xatosi (0°) qo‘yildi; variantlar o‘sish tartibida.",
      fizik="Model to‘g‘ri: T = 3mg cos θ (θ — vertikaldan); pastki nuqtada T = 3mg > 2mg, demak ip pastga yetmay uziladi.",
      mat=f"{TO}: 48,2°; ikkinchi usul — atan2 orqali; cos θ = 2/3.",
      var={"A": "0°", "B": "41,8°", "C": "48,2°", "D": "60°"}, kalit="C",
      y=Y("Ip boshida gorizontal, sharcha tinch qo‘yib yuboriladi; ip T_max = 2mg ga chidaydi.",
          "Uzilish paytida ipning vertikal bilan burchagi θ.",
          "Sharcha aylana yoyi bo‘ylab harakatlanadi: energiya saqlanadi, ip yo‘nalishida esa taranglik va og‘irlikning radial tashkil etuvchisi markazga intilma tezlanish beradi.",
          "mv²/2 = mgL cos θ; T − mg cos θ = mv²/L.",
          "v² = 2gL cos θ ⇒ T = mg cos θ + 2mg cos θ = 3mg cos θ. 3mg cos θ = 2mg ⇒ cos θ = 2/3 ⇒ θ ≈ 48,2°.",
          "T = 3mg cos θ: taranglik pastga tushgan sari o‘sadi va eng pastda 3mg ga yetadi — shu sababli 2mg ga chidaydigan ip yo‘lning o‘rtasidayoq uziladi."),
      xato={"A": "og‘irlikning radial tashkil etuvchisini unutish: T = 2mg cos θ = 2mg ⇒ cos θ = 1 (ip eng pastda uziladi)",
            "B": "burchakni gorizontdan o‘lchash: sin θ = 2/3",
            "D": "og‘irlik kuchini ip yo‘nalishiga proyeksiyalamaslik: T = mg + 2mg cos θ = 2mg ⇒ cos θ = 1/2"},
      rasm=sv(420, 230,
              shift(140, 360, 40), nuqtali(200, 40, 340, 40), shar(340, 40, 10, dash="4 3"), nuqtali(200, 40, 200, 200),
              L(200, 40, 307, 130), shar(307, 130, 11), yoy(200, 40, 46, -90, -40, rang=U2, nom="θ", nr=62),
              AR(300, 124, 268, 97, "F", None) + T(292, 94, "T", anc="start", rang=KQ), AR(307, 141, 307, 196, "F", "mg", dx=10, dy=-4, anc="start"),
              T(300, 68, "boshlang‘ich holat", fs=13, rang=KUL)))

# ------------------------------------------------------------------ 9
B.asl(9, "saqlandi", 4, "fzi_040", ["K3", "K6", "K2"], asl_daraja=4, t2="60/1.5/(0.1+0.05)/10",
      integ="Quvvat + dinamika: qiya tekislikdagi muvozanat (fzi_029)",
      fizik="Model to‘g‘ri: eng katta tezlikda harakat tekis, tortish kuchi = mg sin α + 0,05mg; qarshilik «og‘irlikning 5 %» deb berilgan.",
      mat=f"{TO}: 26,7 m/s; ikkinchi usul — v = P/(mg(sin α + 0,05)) ni kW va t da hisoblash.",
      y=Y("m = 1 500 kg, P = 60 kW, F_q = 0,05mg, sin α = 0,1, g = 10 m/s².",
          "Tepalikka chiqishdagi eng katta tezlik v.",
          "Eng katta tezlikda tezlanish nol: dvigatel tortish kuchi og‘irlikning qiyalik bo‘ylab tashkil etuvchisi va qarshilik kuchini muvozanatlaydi; quvvat P = Fv.",
          "F = mg sin α + F_q; v = P/F.",
          "F = 15 000·0,1 + 15 000·0,05 = 1 500 + 750 = 2 250 N; v = 60 000/2 250 ≈ 26,7 m/s (96 km/soat).",
          "Quvvat cheklangan bo‘lsa, tezlik tortish kuchiga teskari proporsional: tepalikda kuch 3 marta ortgani uchun tezlik 3 marta kamayadi."),
      xato={"A": "tezlikni km/soatda topib (96 km/soat), birlikni m/s deb yozish",
            "B": "tepalikni hisobga olmay, faqat qarshilikni yengish: 60 000/750",
            "C": "qarshilik kuchini unutib, faqat qiyalik tashkil etuvchisini olish: 60 000/1 500"},
      rasm=sv(460, 230,
              PG([(30, 200), (440, 200), (440, 90)], fill=ICH), zamin(20, 450, 200),
              f"<g transform='translate(250,141) rotate(-15)'>{avto(-55, 0)}</g>",
              AR(320, 104, 380, 88, "v", "v", dx=8, dy=0, anc="start"), AR(185, 140, 135, 153, "F", "F_q", dx=-6, dy=-8, anc="end"),
              yoy(30, 200, 60, 0, 15, rang=U2, nom="α", nr=74), T(130, 60, "sin α = 0,1;  P = 60 kW", fs=14),
              T(130, 84, "m = 1 500 kg", fs=14)))

# ------------------------------------------------------------------ 10 — murakkablashtirildi
B.asl(10, "murakkablashtirildi", 4, "fzi_041", ["K3", "K6", "K8"], asl_daraja=2,
      integ="FIK + quvvat (fzi_040) + kinetik energiya (fzi_035)",
      sabab="Asl savol ikki qadamli (FIK·P·t = mgh), 2-daraja. Suv quvurdan tezlik bilan otilib chiqadi: foydali ish faqat ko‘tarish emas, kinetik energiya berishni ham o‘z ichiga oladi — modelni o‘quvchi o‘zi to‘ldiradi.",
      fizik="Asl javob (1 200 kg) to‘g‘ri edi. Yangi model: η·P·t = m(gh + v²/2); suvning boshlang‘ich tezligi nolga yaqin (havzadan olinadi).",
      mat="Yangi javob 960 kg; ikkinchi usul — 1 kg suvga ketadigan foydali ish 250 J, minutiga foydali ish 240 kJ.",
      savol=("Foydali ish koeffitsiyenti 80 %, quvvati 5 kW bo‘lgan nasos havzadagi suvni 20 m balandlikdagi quvur og‘ziga chiqaradi; "
             "suv quvurdan 10 m/s tezlik bilan otilib chiqadi. Nasos 1 minutda qancha suv chiqaradi? g = 10 m/s²."),
      ifoda="0.8*5000*60/(10*20+10**2/2)", birlik="kg",
      xatolar=[("0.8*5000*60/(10*20)", "suvga berilgan kinetik energiyani hisobga olmaslik"),
               ("0.8*5000*60/(10*20+10**2)", "kinetik energiya formulasida 1/2 ni unutish: mv²"),
               ("5000/0.8*60/(10*20+10**2/2)", "FIK ga ko‘paytirish o‘rniga bo‘lish — foydali quvvat to‘liqdan katta chiqadi")],
      t2="(0.8*5000*60)/250",
      y=Y("η = 0,8, P = 5 kW, h = 20 m, chiqish tezligi v = 10 m/s, t = 60 s, g = 10 m/s².",
          "1 minutda chiqarilgan suv massasi m.",
          "Nasosning foydali ishi suvni ko‘tarishga (potensial energiya) va unga tezlik berishga (kinetik energiya) sarflanadi; qolgan 20 % issiqlikka aylanadi.",
          "η = A_f/A_t; A_t = Pt; A_f = mgh + mv²/2.",
          "A_t = 5 000·60 = 300 kJ; A_f = 0,8·300 = 240 kJ. 1 kg suvga: 10·20 + 100/2 = 250 J. m = 240 000/250 = 960 kg.",
          "Javobni chegaraviy holatda tekshiring: v → 0 da natija oddiy «ko‘tarish» masalasiga (1 200 kg) o‘tadi; tezlik ortsa, chiqarilgan suv kamayadi."),
      rasm=sv(440, 260,
              idish(30, 180, 120, 60, suv_h=40, fill=SY), J(170, 206, 54, 30, "nasos", fs=12),
              L(150, 225, 170, 225, w=3), L(197, 206, 197, 50, w=4), L(197, 50, 300, 50, w=4),
              AR(305, 50, 365, 50, "v", "v = 10 m/s", dx=-20, dy=-12), P("M300 52 Q380 56 410 160", rang=TV, w=1.3, dash="5 4"),
              olcham(250, 200, 250, 52, "", d=(0, 0)), T(260, 130, "h = 20 m", anc="start", fs=14),
              T(220, 254, "P = 5 kW,  η = 80 %", fs=14)))

# ------------------------------------------------------------------ 11
B.asl(11, "saqlandi", 4, "fzi_039", ["K3", "K6", "K2"], asl_daraja=4, t2="2/0.2-2/tan(radians(30))",
      integ="Ishqalanish kuchi ishi + kinetik energiya teoremasi + qiya tekislik dinamikasi (fzi_028)",
      fizik="Model to‘g‘ri: qiyalikda normal bosim mg cos α, uzunlik h/sin α; burilish joyida energiya yo‘qolmaydi deb olinadi.",
      mat=f"{TO}: 6,54 m; ikkinchi usul — umumiy gorizontal proyeksiya h/μ = 10 m dan qiyalik asosi h·ctg α = 3,46 m ni ayirish.",
      y=Y("h = 2 m, α = 30°, μ = 0,2 (hamma joyda), v₀ = 0, g = 10 m/s².",
          "Gorizontal sirtdagi yo‘l s.",
          "Kinetik energiya haqidagi teorema: boshida va oxirida jism tinch, demak og‘irlik ishi ishqalanish ishlari yig‘indisiga teng.",
          "mgh = μmg cos α·l + μmg·s; l = h/sin α.",
          "l = 4 m; 2 = 0,2·0,866·4 + 0,2s ⇒ 2 = 0,693 + 0,2s ⇒ s ≈ 6,54 m.",
          "μmg cos α·l = μmg·(l cos α): qiyalikdagi ishqalanish ishi uning gorizontal proyeksiyasidagi ishga teng. Shuning uchun to‘xtash nuqtasining gorizontal masofasi h/μ — qiyalik burchagiga bog‘liq emas."),
      xato={"A": "qiyalikda normal bosim kuchini mg cos α emas, mg deb olish",
            "C": "qiyalik uzunligini balandlikka teng (2 m) deb olish",
            "D": "qiyalikdagi ishqalanishni unutish: s = h/μ"},
      rasm=sv(460, 230,
              PG([(40, 60), (40, 180), (248, 180)], fill="#fff"), zamin(20, 450, 180),
              Jq(83, 85, 30, nom="m"), yoy(248, 180, 40, 150, 180, rang=U2, nom="30°", nr=60),
              olcham(25, 60, 25, 180, "", d=(0, 0)), T(50, 165, "h = 2 m", anc="start", fs=14), J(372, 154, 44, 26, dash="5 4"),
              olcham(248, 205, 394, 205, "s", d=(0, -6)), T(330, 120, "μ = 0,2", fs=14)))

# ------------------------------------------------------------------ 12
B.asl(12, "saqlandi", 4, "fzi_032", ["K4", "K1", "K8"], asl_daraja=4, t2="(0.5*400*0.020-0.5*4)/0.5",
      integ="Grafik tahlil + impulsning vektor tabiati",
      fizik="Grafik va javob mos: kuch impulsi — F(t) ostidagi uchburchak yuzi 4 N·s.",
      mat=f"{TO}: 4 m/s; ikkinchi usul — o‘rtacha kuch 200 N, 20 ms, Δp = 4 N·s.",
      y=Y("m = 0,5 kg, v₀ = 4 m/s (devorga tik); F(t): 0–10 ms da 0 dan 400 N gacha, 10–20 ms da 400 N dan 0 gacha.",
          "To‘pning qaytish tezligi v.",
          "Kuch impulsi impuls o‘zgarishiga teng; impuls — vektor, yo‘nalish o‘zgarsa ishora hisobga olinadi.",
          "FΔt = S (grafik ostidagi yuza); m(v + v₀) = S (v devordan qaytish yo‘nalishida).",
          "S = ½·400·0,02 = 4 N·s. 0,5(v + 4) = 4 ⇒ v = 4 m/s — to‘p xuddi shunday tezlik bilan qaytadi (urilish elastik).",
          "Grafikning vaqt o‘qi millisekundda — birlikni o‘tkazishni unutmang; impuls o‘zgarishi «tezliklar ayirmasi» emas, vektor ayirmasi."),
      xato={"A": "boshlang‘ich impuls ishorasini teskari olish: v = 8 + 4",
            "B": "impuls o‘zgarishini massaga bo‘lib, natijani qaytish tezligi deb olish",
            "D": "faqat kuchning o‘sish qismini (0–10 ms) hisobga olish: S = 2 N·s"})

# ------------------------------------------------------------------ 13 — murakkablashtirildi
B.asl(13, "murakkablashtirildi", 5, "fzi_032", ["K1", "K3", "K6", "K8"], asl_daraja=2,
      integ="Kuch impulsi + tekis aylanma harakat (fzi_011)",
      sabab="Asl savol (Δp = mv√2) 2-daraja. O‘rtacha natijaviy kuch so‘raldi va oniy markazga intilma kuch bilan farqi tekshiriladi — vektor o‘rtacha va modul o‘rtachasini farqlash talab etiladi.",
      fizik="Asl javob (14,1 N·s) to‘g‘ri edi. Yangi model: ⟨F⟩ = Δp/Δt, Δp = mv√2, Δt = T/4 = πR/(2v); natija 2√2/π·mv²/R.",
      mat="Yangi javob 45,0 N ikki usulda: 10√2/(π/10) va (2√2/π)·50.",
      savol=("2 kg massali jism radiusi 1 m bo‘lgan aylana bo‘ylab 5 m/s o‘zgarmas tezlik bilan harakatlanmoqda. "
             "Chorak aylanish davomida jismga ta’sir etgan natijaviy kuchning vaqt bo‘yicha o‘rtacha qiymati (vektor kattalik sifatida) moduli qancha?"),
      ifoda="2*5*sqrt(2)/(2*pi*1/5/4)", birlik="N",
      xatolar=[("2*5**2/1", "o‘rtacha kuchni oniy markazga intilma kuch moduli mv²/R ga teng deb olish"),
               ("(2*5+2*5)/(2*pi*1/5/4)", "impulslarni skalyar ayirib, Δp = 2mv deb olish"),
               ("2*5/(2*pi*1/5/4)", "impuls o‘zgarishini boshlang‘ich impulsga teng (mv) deb olish")],
      t2="2*sqrt(2)/pi*2*5**2/1",
      y=Y("m = 2 kg, R = 1 m, v = 5 m/s (tekis), vaqt oralig‘i — davrning chorak qismi.",
          "O‘rtacha natijaviy kuch vektorining moduli ⟨F⟩.",
          "Tekis aylanma harakatda tezlik moduli o‘zgarmaydi, yo‘nalishi esa chorak davrda 90° ga buriladi. O‘rtacha kuch vektori — impuls o‘zgarishi vektorining vaqtga nisbati.",
          "⟨F⟩ = |Δp|/Δt; |Δp| = mv√2; Δt = T/4 = 2πR/(4v).",
          "|Δp| = 2·5·√2 ≈ 14,1 N·s; Δt = 2π·1/(4·5) = π/10 ≈ 0,314 s; ⟨F⟩ = 14,1/0,314 ≈ 45,0 N. Oniy kuch moduli doim mv²/R = 50 N.",
          "O‘rtacha kuch vektori oniy kuch modulidan kichik: ⟨F⟩ = (2√2/π)·mv²/R ≈ 0,9·mv²/R, chunki oniy kuch yo‘nalishi o‘zgarib turadi va vektorlar qisman bir-birini «yeydi». To‘liq davrda ⟨F⟩ = 0."),
      rasm=sv(400, 250,
              C(180, 130, 90, rang=S, fill="none"), C(180, 130, 3, fill=S), P("M270 130 A90 90 0 0 0 180 40", rang=TV, w=4),
              L(180, 130, 270, 130, w=1.3), T(225, 122, "R = 1 m", fs=13), shar(270, 130, 8), shar(180, 40, 8),
              AR(270, 122, 270, 62, "v", "v₁", dx=10, dy=10, anc="start"), AR(172, 40, 112, 40, "v", "v₂", dx=-6, dy=5, anc="end"),
              T(330, 200, "m = 2 kg", fs=14), T(330, 222, "v = 5 m/s", fs=14)))

# ------------------------------------------------------------------ 14
B.asl(14, "saqlandi", 5, "fzi_033", ["K1", "K3", "K7", "K8"], asl_daraja=5, t2="2*50/(50+10)",
      integ="Impulsning saqlanishi (gorizontal tashkil etuvchi) + harakatning nisbiyligi (fzi_004)",
      fizik="Model to‘g‘ri: suv tik tushadi (gorizontal impulsi yo‘q); aravachaga nisbatan tik oqib chiqqan suv aravacha tezligini olib ketadi — tezlik o‘zgarmaydi.",
      mat=f"{TO}: 1,67 m/s; ikkinchi usul — oqib chiqish bosqichida M·u = (M − Δm)·u′ + Δm·u ⇒ u′ = u.",
      y=Y("M = 50 kg, v₀ = 2 m/s, yig‘ilgan suv 10 kg (tik tushgan), keyin aravachaga nisbatan tik oqib chiqadi; relslar silliq.",
          "Aravachaning oxirgi tezligi.",
          "Gorizontal yo‘nalishda tashqi kuch yo‘q — gorizontal impuls saqlanadi. Ikki bosqich: suv yig‘ilishi (noelastik «qo‘shilish») va suvning oqib chiqishi.",
          "1) Mv₀ = (M + m)u; 2) (M + m)u = Mu′ + m·u (oqayotgan suvning gorizontal tezligi u).",
          "u = 50·2/60 ≈ 1,67 m/s; ikkinchi bosqichda u′ = u ≈ 1,67 m/s.",
          "Massa ajralib chiqqanda tezlik o‘zgarishi uchun ajralayotgan qism jismga NISBATAN tezlikka ega bo‘lishi kerak — reaktiv harakatning mohiyati shu."),
      xato={"A": "suv oqib chiqishini ham suv tushishi kabi «tormozlovchi» deb, tezlikni yana 50/60 ga ko‘paytirish",
            "C": "suv chiqib ketsa aravacha dastlabki tezligini tiklaydi deb olish",
            "D": "massalarni qo‘shish o‘rniga ayirish: 50·2/40"},
      rasm=sv(460, 220,
              L(20, 190, 440, 190, w=3), PL([(110, 90), (110, 160), (290, 160), (290, 90)], w=2.5), suv(112, 130, 176, 29, SY),
              C(140, 172, 12, fill="#fff"), C(260, 172, 12, fill="#fff"), AR(300, 125, 370, 125, "v", "v₀ = 2 m/s", dx=8, dy=5, anc="start"),
              *[AR(x, 22, x, 56, "v", w=1.3) for x in (140, 180, 220, 260)], T(310, 40, "yomg‘ir", anc="start", fs=14, rang=TV),
              *[C(200, y, 2.5, rang=TV, fill=TV, w=0) for y in (168, 176)], T(200, 146, "10 kg suv", fs=13), T(200, 110, "M = 50 kg", fs=14)))

# ------------------------------------------------------------------ 15 — murakkablashtirildi
B.asl(15, "murakkablashtirildi", 4, "fzi_037", ["K3", "K6", "K2"], asl_daraja=2,
      integ="Prujina potensial energiyasi + gorizontga burchak ostida otilgan jism (fzi_010)",
      sabab="Asl savol (kx²/2 = mgh) 2-daraja. To‘pponcha 30° burchak ostida otadi: eng yuqori nuqtada gorizontal tezlik saqlanib qoladi, prujina energiyasi to‘liq potensial energiyaga aylanmaydi.",
      fizik="Asl javob (5 m) to‘g‘ri edi. Yangi model: prujina energiyasi → kinetik energiya; eng yuqori nuqtada tezlikning faqat vertikal tashkil etuvchisi nolga aylanadi. Stvol ichidagi og‘irlik ishi (0,005 J) shart bo‘yicha hisobga olinmaydi.",
      mat="Yangi javob 1,25 m ikki usulda: v₀² sin²α/(2g) va H = (E/mg)·sin²α.",
      savol=("Bikrligi 800 N/m bo‘lgan prujinali to‘pponcha prujinasi 5 sm ga siqilgan. To‘pponcha 20 g massali sharchani gorizontga 30° burchak ostida otdi. "
             "Sharcha otilgan nuqtasidan qanday eng katta balandlikka ko‘tariladi? Havo qarshiligi va stvol ichidagi og‘irlik kuchi ishini hisobga olmang; g = 10 m/s²."),
      ifoda="(2*(800*0.05**2/2)/0.02)*sin(radians(30))**2/(2*10)", birlik="m",
      xatolar=[("800*0.05**2/2/(0.02*10)", "prujina energiyasini to‘liq potensial energiyaga aylantirish — eng yuqori nuqtadagi gorizontal tezlikni unutish"),
               ("(2*(800*0.05**2/2)/0.02)*cos(radians(30))**2/(2*10)", "tezlikning vertikal tashkil etuvchisi uchun sin o‘rniga cos olish"),
               ("800*0.05**2/(0.02*10)", "prujina energiyasida 1/2 ni unutib, energiyani to‘liq potensialga aylantirish")],
      t2="800*0.05**2/2/(0.02*10)*0.25",
      y=Y("k = 800 N/m, x = 0,05 m, m = 0,02 kg, α = 30°, g = 10 m/s².",
          "Otilish nuqtasidan eng katta ko‘tarilish balandligi H.",
          "Ikki bosqich: prujina energiyasi sharchaning kinetik energiyasiga aylanadi; parvozda gorizontal tezlik o‘zgarmaydi, faqat vertikal tashkil etuvchi nolgacha kamayadi.",
          "kx²/2 = mv₀²/2; H = v₀² sin²α/(2g).",
          "kx²/2 = 800·0,0025/2 = 1 J; v₀² = 2·1/0,02 = 100 m²/s², v₀ = 10 m/s. H = 100·0,25/20 = 1,25 m. Eng yuqori nuqtada 0,75 J kinetik energiya qoladi (v = v₀ cos 30°).",
          "Energiya saqlanishini «hammasi potensialga aylanadi» deb qo‘llashdan oldin eng yuqori nuqtada jism to‘xtaydimi, deb so‘rang: burchak ostida otilganda — yo‘q."),
      rasm=sv(460, 230,
              zamin(20, 440, 200), f"<g transform='translate(60,190) rotate(-30)'>"
              f"<rect x='0' y='-12' width='110' height='24' fill='{ICH}' stroke='{S}' stroke-width='2'/>"
              + prujina(4, 0, 70, 0, n=7, a=6) + C(80, 0, 7, fill="#fff") + "</g>",
              yoy(60, 190, 90, 0, 30, rang=U2, nom="30°", nr=108), P("M160 133 Q260 40 400 170", rang=TV, w=1.4, dash="7 5"),
              nuqtali(160, 133, 330, 133), olcham(300, 133, 300, 88, "", d=(0, 0)), T(290, 116, "H", anc="end"),
              T(300, 30, "k = 800 N/m, x = 5 sm", fs=14), T(300, 52, "m = 20 g", fs=14)))

# ------------------------------------------------------------------ 16
B.asl(16, "saqlandi", 4, "fzi_033", ["K1", "K3", "K8"], asl_daraja=4, t2="abs(2*(-2)-10)",
      integ="Impulsning saqlanishi (elastik urilish) + harakatning nisbiyligi (fzi_004)",
      fizik="Model to‘g‘ri: devor juda og‘ir — urilishda uning tezligi o‘zgarmaydi; devor sistemasida elastik urilish — tezlik moduli saqlanadi.",
      mat=f"{TO}: 14 m/s; ikkinchi usul — elastik urilish formulasi M → ∞ da v′ = 2V − v = 2·(−2) − 10 ⇒ |v′| = 14 m/s.",
      y=Y("Sharcha tezligi v = 10 m/s, devor unga qarab V = 2 m/s bilan harakatlanadi; urilish elastik, devor juda og‘ir.",
          "Sharchaning qaytish tezligi (Yerga nisbatan).",
          "Devor bilan bog‘langan sanoq sistemasiga o‘tamiz: unda devor tinch, urilish elastik — sharcha tezligining moduli o‘zgarmaydi.",
          "u = v + V (devorga nisbatan yaqinlashish); qaytishda Yerga nisbatan v′ = u + V.",
          "u = 10 + 2 = 12 m/s; devordan 12 m/s bilan qaytadi; Yerga nisbatan v′ = 12 + 2 = 14 m/s.",
          "Harakatlanayotgan og‘ir jismdan elastik qaytishda sharcha tezligi 2V ga ortadi — raketka bilan to‘pni urish, «gravitatsion manyovr»ning sodda modeli."),
      xato={"A": "devor tezligini ayirish: 10 − 2",
            "B": "devor harakatini e’tiborsiz qoldirish",
            "C": "devorga nisbatan tezlikni Yerga nisbatan tezlik deb olish"},
      rasm=sv(420, 180,
              zamin(20, 400, 150), shar(110, 120, 14), AR(130, 120, 200, 120, "v", "v = 10 m/s", dy=-14),
              J(300, 40, 26, 110), AR(320, 30, 268, 30, "v", "V = 2 m/s", dx=-6, dy=5, anc="end"), T(313, 172, "og‘ir devor", fs=13)))

# ------------------------------------------------------------------ 17
B.asl(17, "saqlandi", 4, "fzi_033", ["K1", "K6", "K2"], asl_daraja=4, t2="sqrt(2*24/(1+1/3))",
      integ="Impulsning saqlanishi + prujina energiyasi (fzi_037)",
      fizik="Model to‘g‘ri: stol silliq, aravachalar tinch boshlaydi; prujina massasiz.",
      mat=f"{TO}: 6 m/s; ikkinchi usul — v₁ = √(2E/(m₁ + m₁²/m₂)).",
      y=Y("m₁ = 1 kg, m₂ = 3 kg, prujina energiyasi E = 24 J; boshida tizim tinch.",
          "Yengil aravacha tezligi v₁.",
          "Prujina ichki kuch: tizim impulsi nol bo‘lib qoladi, prujina energiyasi aravachalarning kinetik energiyasiga aylanadi.",
          "m₁v₁ = m₂v₂; m₁v₁²/2 + m₂v₂²/2 = E.",
          "v₂ = v₁/3; v₁²/2 + 3·v₁²/18 = 24 ⇒ (2/3)v₁² = 24 ⇒ v₁ = 6 m/s, v₂ = 2 m/s. Energiyalar: 18 J va 6 J.",
          "Impulslar teng bo‘lganda kinetik energiya E = p²/(2m) — massaga teskari proporsional: yengil jism energiyaning katta qismini oladi."),
      xato={"A": "barcha energiyani yengil aravachaga berish — impuls saqlanishini buzish",
            "C": "energiyani aravachalar orasida teng (12 J dan) taqsimlash",
            "D": "og‘ir aravacha tezligi"},
      rasm=sv(440, 160,
              zamin(20, 420, 124), J(90, 74, 60, 40, "m₁"), J(270, 64, 90, 50, "m₂"), prujina(150, 94, 270, 94, n=10),
              C(105, 118, 6, fill="#fff"), C(135, 118, 6, fill="#fff"), C(290, 118, 6, fill="#fff"), C(340, 118, 6, fill="#fff"),
              T(120, 60, "1 kg", fs=14), T(315, 50, "3 kg", fs=14), T(210, 70, "E = 24 J", fs=14), T(210, 150, "stol silliq", fs=13, rang=KUL)))

# ------------------------------------------------------------------ 18
B.asl(18, "saqlandi", 4, "fzi_040", ["K3", "K6", "K8"], asl_daraja=3, t2="20*exp(3*log(120/90))",
      integ="Quvvat + qarshilik kuchi (fzi_026) + tekis harakat",
      fizik="Model to‘g‘ri: tekis harakatda tortish kuchi = qarshilik ∝ v², shuning uchun P = Fv ∝ v³. Daraja 4: munosabatni o‘quvchi o‘zi quradi, oddiy formula qo‘yish emas.",
      mat=f"{TO}: 47,4 kW; ikkinchi usul — (4/3)³ = 64/27 ≈ 2,37 marta.",
      y=Y("v₁ = 90 km/soat da P₁ = 20 kW; F_q ∝ v²; v₂ = 120 km/soat; harakat tekis.",
          "v₂ dagi quvvat P₂.",
          "Tekis harakatda tortish kuchi qarshilik kuchiga teng; quvvat — kuch va tezlik ko‘paytmasi.",
          "F = βv²; P = Fv = βv³ ⇒ P₂/P₁ = (v₂/v₁)³.",
          "v₂/v₁ = 4/3; P₂ = 20·64/27 ≈ 47,4 kW. Nisbat bo‘lgani uchun km/soat ni m/s ga o‘tkazish shart emas.",
          "Tezlik 33 % ga oshganda quvvat 2,4 marta ortadi; yo‘l birligidagi yoqilg‘i sarfi esa (F ∝ v²) 1,8 marta ortadi."),
      xato={"A": "quvvatni tezlikka chiziqli proporsional deb olish",
            "B": "quvvatni qarshilik kuchi kabi v² ga proporsional deb olish",
            "D": "darajani bittaga oshirib yuborish: P ∝ v⁴"},
      rasm=sv(440, 150,
              zamin(20, 420, 120), avto(150, 120), AR(270, 82, 330, 82, "v", "v", dx=10, dy=5, anc="start"),
              AR(145, 96, 85, 96, "F", "F_q ∝ v²", dx=-6, dy=-10, anc="end"), T(330, 30, "v₁ = 90 km/soat: 20 kW", fs=14),
              T(330, 52, "v₂ = 120 km/soat: ?", fs=14)))

# ------------------------------------------------------------------ 19
B.asl(19, "saqlandi", 4, "fzi_036", ["K3", "K1", "K8"], asl_daraja=3, t2="4*10*(2/2)**2/(2*2)",
      integ="Og‘irlik kuchi maydonidagi potensial energiya + massa markazi + ish (fzi_034)",
      fizik="Model to‘g‘ri: arqon sekin ko‘tariladi; ish ko‘tarilgan qism potensial energiyasining ortishiga teng. Daraja 4: massa markazi modelini o‘quvchi o‘zi qurishi kerak.",
      mat=f"{TO}: 10 J; ikkinchi usul — A = (m/L)·g·l²/2, l = 1 m.",
      y=Y("L = 2 m, m = 4 kg, ko‘tarilgan qism l = L/2 = 1 m (tik), g = 10 m/s².",
          "Bajarilgan ish A.",
          "Arqon sekin ko‘tariladi — ish ko‘tarilgan qismning potensial energiyasi o‘zgarishiga teng. Bir jinsli bo‘lak massa markazi uning o‘rtasida.",
          "A = m′g·h_mm; m′ = m·l/L; h_mm = l/2.",
          "m′ = 2 kg, h_mm = 0,5 m; A = 2·10·0,5 = 10 J. Ikkinchi usul: chiziqli zichlik 2 kg/m, A = 2·10·1²/2 = 10 J.",
          "Arqonning chiziqli zichligi ρ bo‘lsa, l uzunlikni tik ko‘tarish ishi ρgl²/2 — ko‘tarilgan uzunlik kvadratiga proporsional: butun arqonni tik qilish 4 marta ko‘p ish talab qiladi."),
      xato={"A": "massa markazining ko‘tarilishini 2 marta kam (0,25 m) olish",
            "C": "ko‘tarilgan qism massa markazini uning yuqori uchida deb olish",
            "D": "butun arqon massasini 1 m balandlikka ko‘tarilgan deb olish"},
      rasm=sv(380, 220,
              zamin(20, 360, 190), L(60, 187, 200, 187, w=5, rang=KUL), L(200, 187, 200, 60, w=5, rang=KUL),
              AR(200, 56, 200, 26, "F", "F", dx=12, dy=14, anc="start"), olcham(240, 187, 240, 60, "L/2", d=(20, 4)),
              T(110, 160, "L = 2 m, m = 4 kg", fs=14)))

# ------------------------------------------------------------------ 20
B.asl(20, "tahrirlandi", 5, "fzi_033", ["K1", "K3", "K6", "K8"], savol=("Tinch turgan sharga xuddi shunday massali ikkinchi shar 10 m/s tezlik bilan elastik urildi (markaziy bo‘lmagan urilish). "
             "Urgan shar urilishdan keyin dastlabki harakat yo‘nalishidan 30° ga og‘di. Dastlab tinch turgan shar qanday tezlik oladi?"),
      sabab="Asl shartdagi «urilgan shar» iborasi ikki xil o‘qiladi: tinch turgan (urilgan) shar 30° ga og‘di deb tushunilsa, to‘g‘ri javob 8,66 m/s (C) bo‘lib chiqadi. Shart «urgan shar» deb aniqlashtirildi.", asl_daraja=5, t2="sqrt(10**2-(10*cos(radians(30)))**2)",
      integ="Impulsning saqlanishi (vektor) + kinetik energiyaning saqlanishi (fzi_035)",
      fizik="Model to‘g‘ri: teng massali sharlarning elastik markaziy bo‘lmagan urilishida tezliklar o‘zaro tik. Shart ikki ma’noli edi — tuzatildi.",
      mat=f"{TO}: 5 m/s; ikkinchi usul — energiyadan v₂ = √(v² − v₁²), v₁ = v cos 30°.",
      y=Y("Massalar teng, v = 10 m/s, ikkinchi shar tinch, urilish elastik; birinchi shar dastlabki yo‘nalishdan 30° ga og‘di.",
          "Tinch turgan shar olgan tezlik v₂.",
          "Impuls — vektor: v⃗ = v⃗₁ + v⃗₂ (massalar teng). Energiya saqlanishi: v² = v₁² + v₂². Ikkalasi birga — v⃗₁ ⟂ v⃗₂.",
          "Pifagor teoremasi: tezliklar uchburchagi to‘g‘ri burchakli; v₁ = v cos 30°, v₂ = v sin 30°.",
          "v₁ ≈ 8,66 m/s, v₂ = 10·0,5 = 5 m/s. Tekshirish: 75 + 25 = 100 ✓.",
          "Bilyardda teng sharlar elastik urilgandan keyin har doim 90° burchak ostida tarqaladi — o‘yinchilar shu qoidadan foydalanadi."),
      xato={"B": "tezlikni sharlar orasida teng taqsimlash (45° burchak) deb olish",
            "C": "birinchi (urgan) sharning urilishdan keyingi tezligi",
            "D": "markaziy urilishdagidek butun tezlik uzatiladi deb olish"},
      rasm=sv(440, 220,
              shar(70, 130, 16, "1"), AR(90, 130, 160, 130, "v", "v = 10 m/s", dy=-14), shar(220, 140, 16, "2"),
              nuqtali(236, 130, 420, 130), AR(250, 125, 360, 62, "v", "v₁", dx=8, dy=0, anc="start", dash="6 4"),
              yoy(250, 125, 60, 0, 30, rang=U2, nom="30°", nr=80), AR(236, 150, 300, 200, "v", "v₂ ?", dx=8, dy=4, anc="start", dash="6 4"),
              T(80, 200, "massalar teng", fs=13, rang=KUL)))

# ------------------------------------------------------------------ 21 — murakkablashtirildi
B.asl(21, "murakkablashtirildi", 5, "fzi_039", ["K1", "K3", "K7", "K8"], asl_daraja=3,
      integ="Noelastik urilish + harakatning nisbiyligi (fzi_004): issiqlik miqdori sanoq sistemasiga bog‘liq emas",
      sabab="Asl savol (impulslar yig‘indisi nol, barcha energiya issiqlikka aylanadi) 3-daraja. To‘qnashuv harakatlanayotgan vagonda berildi va Yer sistemasida so‘raldi: kinetik energiya sistemaga bog‘liq, issiqlik esa yo‘q.",
      fizik="Asl javob (54 J) to‘g‘ri edi. Yangi model: Yer sistemasida tezliklar 16 va 7 m/s, umumiy tezlik 10 m/s; Q = 354 − 300 = 54 J — vagon sistemasidagidek.",
      mat="Yangi javob 54 J ikki usulda: Yer sistemasida energiyalar farqi va keltirilgan massa orqali μv_nisb²/2 = (4/3)·81/2.",
      savol=("Yerga nisbatan 10 m/s tezlik bilan tekis ketayotgan vagonning silliq polida 2 kg massali jism vagonga nisbatan 6 m/s tezlik bilan "
             "vagon harakati yo‘nalishida, 4 kg massali jism esa unga qarama-qarshi vagonga nisbatan 3 m/s tezlik bilan sirpanmoqda. "
             "Jismlar to‘qnashib, yopishib qoldi. Yer sanoq sistemasida hisoblaganda to‘qnashuvda qancha mexanik energiya issiqlikka aylanadi?"),
      ifoda="(2*16**2/2+4*7**2/2)-(6*10**2/2)", birlik="J",
      xatolar=[("2*16**2/2+4*7**2/2", "Yer sistemasida ham jismlar to‘xtaydi deb, barcha kinetik energiyani issiqlik deb olish"),
               ("6*10**2/2", "to‘qnashuvdan keyingi kinetik energiyani issiqlik deb olish"),
               ("2*6**2/2", "faqat bitta jismning (vagonga nisbatan) kinetik energiyasini olish")],
      t2="(2*4/(2+4))*(6+3)**2/2",
      y=Y("Vagon tezligi V = 10 m/s; m₁ = 2 kg, vagonga nisbatan u₁ = 6 m/s (oldinga); m₂ = 4 kg, u₂ = 3 m/s (orqaga); pol silliq; urilish noelastik.",
          "Yer sistemasida issiqlikka aylangan energiya Q.",
          "To‘qnashuvda impuls saqlanadi, mexanik energiyaning bir qismi issiqlikka aylanadi. Issiqlik miqdori — jismlarning ichki holati o‘zgarishi; u sanoq sistemasiga bog‘liq emas, kinetik energiyalar esa bog‘liq.",
          "Yer sistemasida v₁ = V + u₁, v₂ = V − u₂; (m₁ + m₂)u = m₁v₁ + m₂v₂; Q = E_boshl − E_oxir.",
          "v₁ = 16 m/s, v₂ = 7 m/s. Boshida E = 2·256/2 + 4·49/2 = 256 + 98 = 354 J. u = (32 + 28)/6 = 10 m/s, oxirida E = 6·100/2 = 300 J. Q = 354 − 300 = 54 J. Vagon sistemasida: impuls 12 − 12 = 0, jismlar to‘xtaydi, Q = 36 + 18 = 54 J — bir xil.",
          "Noelastik urilishdagi issiqlik Q = μv_nisb²/2, μ = m₁m₂/(m₁ + m₂) — u faqat nisbiy tezlikka bog‘liq, shuning uchun istalgan inersial sistemada bir xil. Eng qulay sistema — impuls nol bo‘lgani."),
      rasm=sv(480, 200,
              L(20, 180, 460, 180, w=3), R(40, 40, 400, 120, fill="#fff"), L(40, 140, 440, 140, w=2.5),
              C(100, 168, 12, fill="#fff"), C(380, 168, 12, fill="#fff"), AR(400, 22, 460, 22, "v", "V = 10 m/s", dx=-90, dy=5, anc="end"),
              J(80, 106, 50, 34, "2 kg"), AR(135, 123, 195, 123, "v", None), T(165, 100, "u₁ = 6 m/s", fs=14, rang=TV),
              J(330, 100, 56, 40, "4 kg"), AR(325, 123, 265, 123, "v", None), T(285, 100, "u₂ = 3 m/s", fs=14, rang=TV),
              T(240, 64, "pol silliq", fs=13, rang=KUL)))

# ------------------------------------------------------------------ 22
B.asl(22, "saqlandi", 4, "fzi_032", ["K1", "K6", "K8"], asl_daraja=4, t2="0.5*10*(2*20*sin(radians(30))/10)",
      integ="Kuch impulsi + gorizontga burchak ostida otilgan jism (fzi_010)",
      fizik="Model to‘g‘ri: boshlang‘ich va oxirgi nuqtalar bir sathda, havo qarshiligi yo‘q.",
      mat=f"{TO}: 10 N·s; ikkinchi usul — og‘irlik kuchi impulsi mg·t, t = 2v₀ sin α/g = 2 s.",
      y=Y("m = 0,5 kg, v₀ = 20 m/s, α = 30°, g = 10 m/s².",
          "Uchish davomida impuls o‘zgarishi moduli |Δp⃗|.",
          "Impuls vektor; parvozda yagona tashqi kuch — og‘irlik kuchi (tik), shuning uchun faqat vertikal tashkil etuvchi o‘zgaradi.",
          "Δp⃗ = mg⃗·t; |Δp| = 2mv₀ sin α.",
          "|Δp| = 2·0,5·20·0,5 = 10 N·s (pastga). Tekshirish: t = 2 s, mg·t = 5·2 = 10 N·s.",
          "Impuls o‘zgarishini topishning eng qisqa yo‘li — natijaviy kuch impulsi: kuch o‘zgarmas bo‘lsa, Δp⃗ = F⃗t."),
      xato={"B": "tezlik moduli o‘zgarmagani uchun impuls ham o‘zgarmaydi deb olish — impulsning vektor ekanini unutish",
            "C": "vertikal tashkil etuvchi o‘rniga cos α ni olish: 2mv₀ cos α",
            "D": "impuls butunlay teskarisiga aylanadi deb 2mv₀ olish"},
      rasm=sv(440, 200,
              zamin(20, 420, 170), P("M50 170 Q210 50 370 170", rang=KUL, w=1.4, dash="7 5"), shar(50, 162, 7),
              AR(56, 160, 120, 123, "v", "v₀ = 20 m/s", dx=8, dy=17, anc="start"), yoy(50, 170, 34, 0, 30, rang=U2, nom="30°", nr=54),
              AR(400, 60, 400, 110, "F", "mg", dx=10, dy=-14, anc="start"), T(250, 30, "m = 0,5 kg", fs=14)))

# ------------------------------------------------------------------ 23 — murakkablashtirildi
B.asl(23, "murakkablashtirildi", 5, "fzi_033", ["K3", "K6", "K7", "K8"], asl_daraja=2,
      integ="Impulsning saqlanishi + harakatning nisbiyligi (fzi_004): reaktiv harakat",
      sabab="Asl savol bitta tenglama (2-daraja) va gaz tezligi Yerga nisbatan berilgan — real reaktiv harakatdan uzoq. Gaz raketaga nisbatan tezlik bilan ikki porsiyada chiqariladi: sanoq sistemasini to‘g‘ri tanlash va bosqichlarga ajratish talab etiladi.",
      fizik="Asl javob (52,6 m/s) to‘g‘ri edi. Yangi model: har porsiya chiqqandan keyingi raketaga nisbatan u = 1 000 m/s; har bosqichda raketa bilan birga harakatlanuvchi sistemada impuls nol.",
      mat="Yangi javob 450 m/s ikki usulda: Yer sistemasida impuls tenglamalari va Δv = m·u/(M_oldin) yig‘indisi (200 + 250).",
      savol=("Massasi yoqilg‘isi bilan birga 1 000 kg bo‘lgan raketa kosmosda tinch turibdi. U 400 kg gazni ikki teng porsiyada ketma-ket chiqaradi; "
             "har bir porsiya, u chiqib bo‘lgandan keyingi raketaga nisbatan, 1 000 m/s tezlik bilan otiladi. Ikkinchi porsiyadan keyin raketa qanday tezlikka erishadi?"),
      ifoda="200*1000/1000+200*1000/800", birlik="m/s",
      xatolar=[("400*1000/1000", "butun gazni bir yo‘la chiqarish — porsiyalarga bo‘lishni hisobga olmaslik"),
               ("200*1000/800+200*1000/600", "gaz tezligini qolgan raketaga emas, Yerga (oldingi tezlikka) nisbatan deb olish"),
               ("400*1000/600", "gazni bir yo‘la, Yerga nisbatan 1 000 m/s deb olish")],
      t2="(lambda v1: v1+200*1000/800)(200*1000/1000)",
      y=Y("M = 1 000 kg, gaz 2 × 200 kg, u = 1 000 m/s (chiqib bo‘lgandan keyingi raketaga nisbatan); boshida raketa tinch.",
          "Ikkinchi porsiyadan keyingi tezlik v₂.",
          "Har bir otilish — ichki kuchlar ta’siridagi bir zumli jarayon: impuls saqlanadi. Har bosqichni otilishdan oldingi raketa bilan birga harakatlanuvchi sistemada yozamiz; gazning shu sistemadagi tezligi Δv − u.",
          "1-bosqich: 0 = (M − m)v₁ + m(v₁ − u) ⇒ v₁ = mu/M. 2-bosqich: 0 = (M − 2m)Δv + m(Δv − u) ⇒ Δv = mu/(M − m).",
          "v₁ = 200·1 000/1 000 = 200 m/s; Δv = 200·1 000/800 = 250 m/s; v₂ = 450 m/s. Bir yo‘la chiqarilganda atigi 400·1 000/1 000 = 400 m/s bo‘lardi.",
          "Gazni mayda porsiyalarda chiqarish raketaga ko‘proq tezlik beradi: keyingi porsiyalar yengillashgan raketani itaradi. Porsiyalar soni cheksiz ko‘paysa, Siolkovskiy formulasi v = u·ln(M/M_oxir) ≈ 511 m/s ga yaqinlashiladi."),
      rasm=sv(480, 190,
              P("M210 70 L360 70 L410 95 L360 120 L210 120 Z", fill=ICH), PG([(210, 70), (190, 52), (190, 70)], fill=ICH),
              PG([(210, 120), (190, 138), (190, 120)], fill=ICH), T(300, 100, "M = 1 000 kg", fs=13),
              C(150, 95, 22, rang=KUL, fill="#F3F4FA"), T(150, 100, "1", fs=14), C(80, 95, 22, rang=KUL, fill="#F3F4FA", ), T(80, 100, "2", fs=14),
              T(105, 150, "porsiyalar: 200 kg + 200 kg", fs=13), AR(140, 40, 60, 40, "v", "u = 1 000 m/s", dx=40, dy=-10),
              T(330, 170, "u — raketaga nisbatan", fs=13, rang=TV)))

# ------------------------------------------------------------------ 24
B.asl(24, "saqlandi", 5, "fzi_039", ["K3", "K6", "K2", "K8"], asl_daraja=4, t2="(-0.2*10+sqrt((0.2*10)**2+100*9))/100",
      integ="Ishqalanish ishi + prujina potensial energiyasi (fzi_037) + kinetik energiya",
      fizik="Model to‘g‘ri: ishqalanish siqilish davomida ham ta’sir qiladi; eng katta siqilishda brusok bir lahza to‘xtaydi.",
      mat=f"{TO}: 0,281 m; ikkinchi usul — kvadrat tenglama 50x² + 2x − 4,5 = 0 umumiy formula bilan.",
      y=Y("m = 1 kg, v = 3 m/s (prujinaga tekkan paytda), k = 100 N/m, μ = 0,2, g = 10 m/s².",
          "Prujinaning eng katta siqilishi x.",
          "Brusok kinetik energiyasi prujina potensial energiyasiga va ishqalanish ishi orqali issiqlikka aylanadi.",
          "mv²/2 = kx²/2 + μmgx.",
          "4,5 = 50x² + 2x ⇒ x = (−2 + √(4 + 900))/100 ≈ 0,281 m. Tekshirish: 50·0,0788 + 0,562 ≈ 4,50 J ✓.",
          "Javobni chegaraviy holat bilan solishtiring: μ = 0 da x = v√(m/k) = 0,3 m; ishqalanish uni faqat kamaytirishi mumkin."),
      xato={"B": "ishqalanishni hisobga olmaslik: x = v√(m/k)",
            "C": "ishqalanish ishining ishorasini adashtirish: 50x² − 2x = 4,5",
            "D": "prujina energiyasida 1/2 ni unutish: mv² = kx²/2 ko‘rinishidagi aralash formula"},
      rasm=sv(440, 160,
              devor(40, 50, 130), zamin(30, 420, 130), prujina(40, 100, 170, 100, n=10), J(270, 82, 50, 48, "m"),
              AR(268, 106, 210, 106, "v", "v = 3 m/s", dx=0, dy=-28, dash=None),
              T(105, 75, "k = 100 N/m", fs=14), T(340, 155, "μ = 0,2", fs=14), T(300, 70, "1 kg", fs=13)))

# ------------------------------------------------------------------ 25 — murakkablashtirildi
B.asl(25, "murakkablashtirildi", 5, "fzi_041", ["K1", "K3", "K6", "K7"], asl_daraja=2,
      integ="FIK + qiya tekislik dinamikasi va ishqalanish (fzi_028)",
      sabab="Asl savol bitta nisbat (A_f/A_t), 2-daraja. Endi FIK bo‘yicha ishqalanishni tiklab, teskari harakatni (o‘z-o‘zidan sirpanish) bashorat qilish talab etiladi — FIK ning fizik ma’nosi chuqurroq tekshiriladi.",
      fizik="Asl javob (66,7 %) to‘g‘ri edi. Yangi model: η = sin α/(sin α + μ cos α) ⇒ μ cos α = sin α(1 − η)/η; pastga a = g(sin α − μ cos α). η > 50 % — o‘z-o‘zidan sirpanish sharti.",
      mat="Yangi javob 1,5 m/s² ikki usulda: μ cos α = 0,05 orqali va a = g sin α(2 − 1/η).",
      savol=("Uzunligi 5 m, balandligi 1 m bo‘lgan qiya tekislik bo‘ylab yashikni qiyalik bo‘ylab yo‘nalgan kuch bilan tekis tortib chiqarishganda "
             "qiya tekislikning foydali ish koeffitsiyenti 80 % bo‘ldi. Shu yashik qiyalik tepasida qo‘yib yuborilsa, qanday tezlanish bilan sirpanadi? g = 10 m/s²."),
      ifoda="10*(0.2-0.2*(1-0.8)/0.8)", birlik="m/s²", yoz=lambda x: f(x, 2) + " m/s²",
      xatolar=[("0", "FIK yuqori bo‘lsa yashik o‘zi sirpanmaydi deb o‘ylash (aslida η > 50 % da sirpanadi)"),
               ("10*0.2", "ishqalanishni hisobga olmaslik: a = g sin α"),
               ("10*(0.2+0.2*(1-0.8)/0.8)", "pastga sirpanishda ham ishqalanish kuchini harakat yo‘nalishiga qo‘shish")],
      t2="10*0.2*(2-1/0.8)",
      y=Y("l = 5 m, h = 1 m (sin α = 0,2), tortib chiqarishda η = 0,8, g = 10 m/s².",
          "Qo‘yib yuborilgan yashikning tezlanishi a.",
          "Tekis tortishda tortish kuchi og‘irlik tashkil etuvchisi va ishqalanishni muvozanatlaydi; FIK ishqalanish ulushini ko‘rsatadi. Pastga sirpanishda ishqalanish yo‘nalishi teskariga almashadi.",
          "η = mgh/(F l) = sin α/(sin α + μ cos α); pastga: a = g(sin α − μ cos α).",
          "μ cos α = sin α(1 − η)/η = 0,2·0,25 = 0,05. a = 10·(0,2 − 0,05) = 1,5 m/s².",
          "Qiya tekislik «o‘zini tormozlovchi» bo‘lishi uchun (yuk o‘zi tushmasligi uchun) μ ≥ tg α, ya’ni η ≤ 50 % bo‘lishi kerak — vintli domkratlarning FIK i shu sababli 50 % dan kam."),
      rasm=sv(460, 200,
              PG([(40, 170), (400, 170), (400, 98)], fill="#fff"), zamin(20, 420, 170),
              Jq(360, 106, -11.3, w=44, h=26, nom="m"), olcham(420, 170, 420, 98, "1 m", d=(16, 4)),
              T(200, 118, "l = 5 m", fs=14), T(150, 40, "tortib chiqarishda η = 80 %", fs=14)))

# ------------------------------------------------------------------ 26 — tahrirlandi
B.asl(26, "tahrirlandi", 4, "fzi_035", ["K1", "K3", "K8"], asl_daraja=4, t2="2*4*3+2*3**2/2",
      integ="Kinetik energiya + harakatning nisbiyligi (fzi_004)",
      sabab="Asl C variant (24 J) tipik xato sifatida izohlanmagan; o‘rniga tezliklarni vektor sifatida tik qo‘shish xatosi (m(4² + 3²)/2 = 25 J) qo‘yildi.",
      fizik="Model to‘g‘ri: kinetik energiya va bajarilgan ish sanoq sistemasiga bog‘liq; ΔE_Yer = ΔE_vagon + m·V·Δu.",
      mat=f"{TO}: 33 J; ikkinchi usul — ΔE = mVu + mu²/2 = 24 + 9.",
      var={"C": "25 J"},
      y=Y("Vagon tezligi V = 4 m/s; m = 2 kg; jism vagonga nisbatan 0 dan u = 3 m/s gacha tezlatildi (harakat yo‘nalishida).",
          "Yer sistemasida kinetik energiya o‘zgarishi ΔE.",
          "Yer sistemasida jism tezligi V dan V + u gacha o‘zgaradi; energiya tezlik kvadratiga bog‘liq bo‘lgani uchun o‘zgarish sanoq sistemasiga bog‘liq.",
          "ΔE = m(V + u)²/2 − mV²/2.",
          "ΔE = 2·49/2 − 2·16/2 = 49 − 16 = 33 J. Vagon sistemasida esa 9 J. Farq 24 J = mVu — yo‘lovchi qo‘lining Yer sistemasida bosib o‘tgan qo‘shimcha yo‘lidagi ishi.",
          "Energiya o‘zgarishini hisoblashda tezliklar kvadratlarining ayirmasini oling, ayirmaning kvadratini emas: (V + u)² − V² ≠ u²."),
      xato={"B": "Yer sistemasida ham energiyani nisbiy tezlik bilan hisoblash: mu²/2",
            "C": "tezliklarni tik vektorlar kabi qo‘shish: m(V² + u²)/2",
            "D": "oxirgi kinetik energiyani uning o‘zgarishi deb olish"},
      rasm=sv(460, 190,
              L(20, 170, 440, 170, w=3), R(40, 50, 380, 100, fill="#fff"), L(40, 130, 420, 130, w=2.5),
              C(100, 160, 10, fill="#fff"), C(360, 160, 10, fill="#fff"), AR(380, 30, 440, 30, "v", "V = 4 m/s", dx=-30, dy=-8),
              C(160, 80, 8, fill="#fff"), L(160, 88, 160, 130, w=3), J(200, 100, 34, 30, "m"), L(166, 100, 198, 112, w=2),
              AR(240, 115, 300, 115, "v", "u = 3 m/s", dx=8, dy=5, anc="start"), T(217, 92, "2 kg", fs=13)))

# ------------------------------------------------------------------ 27 — murakkablashtirildi
B.asl(27, "murakkablashtirildi", 4, "fzi_040", ["K3", "K6", "K8"], asl_daraja=3,
      integ="Quvvat + Nyutonning II qonuni (fzi_018) + tekis tezlanuvchan harakat (fzi_007)",
      sabab="Asl savol (F = ma, N = Fv) 3-daraja; B variant (10 kW) asoslanmagan. Qarshilik kuchi qo‘shildi: tortish kuchini dinamikadan tiklash va oniy/o‘rtacha quvvatni farqlash kerak; barcha adashtiruvchilar tipik xatolardan.",
      fizik="Asl javob (40 kW) qarshiliksiz to‘g‘ri edi. Yangi model: F = ma + F_q = 2 500 N (o‘zgarmas), N = Fv.",
      mat="Yangi javob 50 kW ikki usulda: (ma + F_q)v va dE/dt yig‘indisi (mav + F_q v = 40 + 10).",
      savol=("1 000 kg massali avtomobil joyidan tekis tezlanuvchan harakat qilib, 10 s da 20 m/s tezlikka erishdi. Harakatga qarshilik kuchi o‘zgarmas va 500 N ga teng. "
             "10-sekund oxirida dvigatelning oniy quvvati qancha?"),
      ifoda="(1000*20/10+500)*20/1000", birlik="kW",
      xatolar=[("1000*20/10*20/1000", "qarshilik kuchini hisobga olmaslik"),
               ("(1000*20/10+500)*10/1000", "oniy quvvat o‘rniga o‘rtacha quvvat (o‘rtacha tezlik 10 m/s)"),
               ("(1000*20/10-500)*20/1000", "qarshilik kuchini tortish kuchidan ayirish — ishora xatosi")],
      t2="(1000*2*20+500*20)/1000",
      y=Y("m = 1 000 kg, v₀ = 0, t = 10 s da v = 20 m/s, F_q = 500 N.",
          "t = 10 s dagi oniy quvvat N.",
          "Tekis tezlanuvchan harakat: tezlanish o‘zgarmas, demak tortish kuchi ham o‘zgarmas. Oniy quvvat — tortish kuchi va shu ondagi tezlik ko‘paytmasi.",
          "a = v/t; F − F_q = ma; N = Fv.",
          "a = 2 m/s²; F = 1 000·2 + 500 = 2 500 N; N = 2 500·20 = 50 000 W = 50 kW. Bundan 40 kW kinetik energiya o‘sishiga, 10 kW qarshilikni yengishga ketadi.",
          "Tekis tezlanishda oniy quvvat vaqtga chiziqli o‘sadi: o‘rtacha quvvat oxirgi quvvatning yarmi. Shuning uchun dvigatel cheklangan quvvatda uzoq vaqt tekis tezlana olmaydi."),
      rasm=sv(460, 170,
              zamin(20, 440, 140), avto(170, 140), AR(290, 100, 350, 100, "F", "F", dx=10, dy=5, anc="start"),
              AR(165, 116, 105, 116, "F", "F_q = 500 N", dx=-6, dy=-10, anc="end"), AR(225, 60, 285, 60, "a", "a", dx=10, dy=5, anc="start"),
              T(370, 30, "m = 1 000 kg", fs=14), T(370, 52, "0 → 20 m/s, 10 s", fs=14)))

# ------------------------------------------------------------------ 28 — murakkablashtirildi
B.asl(28, "murakkablashtirildi", 5, "fzi_037", ["K1", "K3", "K6", "K7"], asl_daraja=2,
      integ="Prujina energiyasi + Guk qonuni (fzi_024): kesilgan prujina bikrligi, ketma-ket ulash",
      sabab="Asl savol (ketma-ket bikrlik + kx²/2) 2-daraja. Prujina ikkiga kesiladi (bikrlik ikki marta ortadi) va energiya alohida prujina bo‘yicha so‘raladi — Guk qonuni va energiyani ketma-ket ulashda birlashtirish talab etiladi.",
      fizik="Asl javob (0,4 J) to‘g‘ri edi. Yangi model: yarmining bikrligi 200 N/m; ketma-ket ulanganda kuch bir xil, F = k_um·x = 13,3 N; yumshoqroq prujinada E = F²/(2k).",
      mat="Yangi javob 0,444 J ikki usulda: F²/(2k₁) va umumiy energiyaning k₂/(k₁ + k₂) ulushi (0,667·2/3).",
      savol=("Bikrligi 100 N/m bo‘lgan prujina teng ikkiga kesildi va uning yarmi bikrligi 400 N/m bo‘lgan prujina bilan ketma-ket ulandi. "
             "Hosil bo‘lgan tizim 10 sm ga cho‘zildi. Yumshoqroq prujinada qancha potensial energiya to‘plangan?"),
      ifoda="(200*400/600*0.1)**2/(2*200)", birlik="J",
      xatolar=[("(100*400/500*0.1)**2/(2*100)", "kesilgan yarmining bikrligini butun prujinaniki (100 N/m) bilan bir xil deb olish"),
               ("(50*400/450*0.1)**2/(2*50)", "prujina kesilganda bikrlik ikki marta kamayadi deb olish"),
               ("200*400/600*0.1**2/2", "butun tizim energiyasini yumshoqroq prujina energiyasi deb olish")],
      t2="(200*400/600*0.1**2/2)*400/600", r=3,
      y=Y("Butun prujina k = 100 N/m, kesilgan yarmi; ikkinchi prujina k₂ = 400 N/m; ketma-ket; umumiy cho‘zilish x = 0,1 m.",
          "Yumshoqroq prujina (kesilgan yarim) energiyasi E₁.",
          "Prujina bir xil kuchda yarim uzunlikda yarim cho‘ziladi — kesilgan yarmining bikrligi 2k. Ketma-ket ulangan prujinalarda kuch bir xil, cho‘zilishlar qo‘shiladi.",
          "k₁ = 2k = 200 N/m; k_um = k₁k₂/(k₁ + k₂); F = k_um·x; E₁ = F²/(2k₁).",
          "k_um = 200·400/600 ≈ 133,3 N/m; F ≈ 13,3 N; x₁ = F/k₁ ≈ 6,67 sm, x₂ ≈ 3,33 sm. E₁ = 13,33²/400 ≈ 0,444 J; E₂ ≈ 0,222 J; jami 0,667 J ✓.",
          "Ketma-ket ulashda energiya bikrlikka teskari proporsional taqsimlanadi (E = F²/2k): «yumshoq» prujina ko‘proq energiya to‘playdi; parallel ulashda — aksincha."),
      rasm=sv(460, 170,
              devor(40, 50, 140), prujina(40, 95, 170, 95, n=8), C(172, 95, 3, fill=S), prujina(172, 95, 300, 95, n=12, a=6),
              AR(304, 95, 360, 95, "F", "F", dx=10, dy=5, anc="start"), T(105, 70, "100 N/m ning yarmi", fs=13),
              T(236, 70, "400 N/m", fs=13), olcham(300, 130, 380, 130, "", d=(0, 0)), T(340, 152, "10 sm", fs=14),
              nuqtali(300, 80, 300, 135)))

# ------------------------------------------------------------------ 29
B.asl(29, "saqlandi", 5, "fzi_039", ["K3", "K7", "K2", "K8"], asl_daraja=5, t2="5+2*5*0.64/(1-0.64)",
      integ="Mexanik energiyaning issiqlikka aylanishi + cheksiz geometrik progressiya",
      fizik="Model to‘g‘ri: har urilishda kinetik energiyaning 64 % i qoladi — keyingi ko‘tarilish balandligi 0,64 marta.",
      mat=f"{TO}: 22,8 m; ikkinchi usul — progressiya yig‘indisi H + 2H·q/(1 − q).",
      y=Y("H = 5 m, har urilishda kinetik energiyaning 36 % i yo‘qoladi; havo qarshiligi yo‘q.",
          "To‘xtaguncha bosib o‘tilgan yo‘l s.",
          "Parvozlar orasida mexanik energiya saqlanadi; urilishda uning 36 % i issiqlikka aylanadi. Har keyingi balandlik hₙ₊₁ = 0,64hₙ.",
          "s = H + 2(h₁ + h₂ + …) = H + 2H·q/(1 − q), q = 0,64.",
          "s = 5 + 2·5·0,64/0,36 = 5 + 17,8 ≈ 22,8 m = H(1 + q)/(1 − q).",
          "Cheksiz ko‘p urilish chekli yo‘l va (geometrik progressiya bo‘yicha) chekli vaqt beradi — to‘p haqiqatan to‘xtaydi."),
      xato={"B": "faqat ko‘tarilish yo‘llarini bir marta qo‘shish: H·q/(1 − q)",
            "C": "har ko‘tarilish yo‘li ikki marta (yuqoriga va pastga) o‘tilishini unutish: H/(1 − q)",
            "D": "birinchi tushishni ham ikki marta hisoblash: 2H/(1 − q)"},
      rasm=sv(440, 210,
              zamin(20, 420, 185), shar(60, 40, 9), nuqtali(60, 50, 60, 185), olcham(30, 40, 30, 185, "", d=(0, 0)), T(72, 110, "H = 5 m", anc="start", fs=14),
              P("M60 180 Q120 50 180 180 Q228 75 276 180 Q314 100 352 180 Q380 130 400 180", rang=TV, w=1.4, dash="6 4"),
              T(300, 40, "har urilishda", fs=13), T(300, 60, "−36 % E_k", fs=13)))

# ------------------------------------------------------------------ 30
B.asl(30, "saqlandi", 4, "fzi_034", ["K4", "K6", "K2"], asl_daraja=4, t2="sqrt((6+2)/2*10)",
      integ="F(x) grafigi bo‘yicha ish + kinetik energiya teoremasi (fzi_035)",
      fizik="Grafik va javob mos: trapetsiya yuzi 40 J; sirt silliq, kuch harakat yo‘nalishida.",
      mat=f"{TO}: 6,32 m/s; ikkinchi usul — trapetsiya formulasi (6 + 2)/2·10 = 40 J.",
      y=Y("m = 2 kg, v₀ = 0; F(x): 0–2 m da 0 dan 10 N gacha, 2–4 m da 10 N, 4–6 m da 10 dan 0 N gacha.",
          "x = 6 m dagi tezlik v.",
          "O‘zgaruvchan kuchning ishi F(x) grafigi ostidagi yuzaga teng; boshqa kuchlar ish bajarmaydi (sirt silliq, gorizontal).",
          "A = S; mv²/2 = A.",
          "A = 10 + 20 + 10 = 40 J; v = √(2·40/2) = √40 ≈ 6,32 m/s.",
          "O‘zgaruvchan kuchli masalada tezlanish va vaqt bilan ishlash qiyin, energetik usul esa bitta yuza hisobiga keltiradi."),
      xato={"A": "faqat o‘rtadagi to‘g‘ri to‘rtburchak yuzini (20 J) olish",
            "B": "ishni x = 6 m o‘rniga x = 4 m gacha hisoblash (30 J)",
            "C": "kinetik energiya formulasida 1/2 ni unutish: mv² = A"})

# ================================================================== yangi savollar (qamrov)
B.yangi(("Ishqalanishsiz harakatlanayotgan 1 kg massali jismning potensial energiyasi koordinataga bog‘liqligi grafikda berilgan "
         "(jismga boshqa kuchlar ish bajarmaydi). Jism x = 4 m nuqtadan manfiy yo‘nalishda 2 m/s tezlik bilan harakat boshladi. "
         "U qaysi koordinatali nuqtada to‘xtab, orqaga qaytadi?"),
        "fzi_036", ["K4", "K1", "K3", "K8"], daraja=5, ifoda="(8-(4+1*2**2/2))/3.5", birlik="m",
        yoz=lambda x: f(x, 2) + " m" if x else "0 m",
        xatolar=[("2", "jism potensial «chuqur»ning tubida (U eng kichik) to‘xtaydi deb o‘ylash"),
                 ("(8-4)/3.5", "kinetik energiyani unutib, to‘liq energiyani faqat U(4) = 4 J deb olish"),
                 ("(8-(4+1*2**2))/3.5", "kinetik energiyada 1/2 ni unutish: E = 4 + mv² = 8 J ⇒ x = 0")],
        t2="2-(6-1)/3.5", integ="Grafik tahlil + to‘liq mexanik energiyaning saqlanishi (fzi_038)",
        sabab="fzi_036 (potensial energiya) faqat og‘irlik maydonidagi hisob-kitoblar bilan berilgan edi; U(x) grafigi bo‘yicha harakat chegaralarini aniqlash (K4) yo‘q edi.",
        y=Y("m = 1 kg; U(x) siniq chiziq: (0; 8), (2; 1), (4; 4), (6; 0), (8; 5) J; boshlang‘ich holat x = 4 m, v = 2 m/s (manfiy yo‘nalishda).",
            "Burilish nuqtasining koordinatasi x₁.",
            "Faqat potensial kuch ish bajaradi — to‘liq mexanik energiya E = U + mv²/2 o‘zgarmaydi. Jism faqat U(x) ≤ E bo‘lgan sohada harakatlana oladi; U = E bo‘lgan nuqtada tezlik nolga teng — jism to‘xtab, orqaga qaytadi.",
            "E = U(4) + mv²/2; U(x₁) = E; 0–2 m oraliqda U = 8 − 3,5x.",
            "E = 4 + 1·4/2 = 6 J. Chapga harakatda jism x = 2 m dagi chuqurdan (U = 1 J, bu yerda eng tez) o‘tadi va 0–2 m qiyalikda U = 6 J bo‘lgan nuqtaga yetadi: 8 − 3,5x₁ = 6 ⇒ x₁ ≈ 0,57 m.",
            "U(x) grafigida E ni gorizontal chiziq bilan chizing: u grafikni kesgan nuqtalar — burilish nuqtalari, chiziq va grafik orasidagi masofa — kinetik energiya."),
        rasm={"tur": "grafik", "x": "x, m", "y": "U, J", "x_min": 0, "x_max": 8, "y_min": 0, "y_max": 9, "qadam_x": 1,
              "qadam_y": 1, "chiziqlar": [{"nuqtalar": [[0, 8], [2, 1], [4, 4], [6, 0], [8, 5]], "nom": "U(x)"}]})

B.yangi(("Ishqalanish koeffitsiyentini o‘lchash tajribasida brusok qiya taxtaning h balandligidagi nuqtasidan tinch qo‘yib yuborildi; u qiyalikdan sirpanib tushib, "
         "xuddi shu materialdan bo‘lgan gorizontal sirtda to‘xtadi. Chizmada o‘lchangan masofalar ko‘rsatilgan: h = 20 sm, qiyalikning gorizontal proyeksiyasi d = 35 sm, "
         "gorizontal sirtdagi yo‘l s = 45 sm. Brusok va sirt orasidagi ishqalanish koeffitsiyentini toping."),
        "fzi_039", ["K5", "K6", "K3", "K8"], daraja=5, ifoda="0.20/(0.35+0.45)", birlik="", yoz=lambda x: f(x, 2) if x >= 0.3 else f(x, 3),
        xatolar=[("0.20/(hypot(0.35,0.20)+0.45)", "qiyalikdagi ishqalanish ishida gorizontal proyeksiya o‘rniga qiyalik uzunligini olish"),
                 ("0.20/0.45", "qiyalikdagi ishqalanishni hisobga olmaslik"),
                 ("0.20/0.35", "gorizontal sirtdagi yo‘lni hisobga olmay, faqat qiyalikni olish")],
        t2="(0.20/0.80)", integ="Eksperimental vaziyat + ish va energiya (fzi_034, fzi_038) + qiya tekislik dinamikasi",
        sabab="Bo‘limda eksperimental kompetensiya (K5) yo‘q edi; energetik usul bilan μ ni o‘lchash — burchakni o‘lchamasdan ishlaydigan nostandart laboratoriya usuli.",
        y=Y("h = 0,20 m, qiyalik proyeksiyasi d = 0,35 m, gorizontal yo‘l s = 0,45 m; boshida va oxirida brusok tinch.",
            "Ishqalanish koeffitsiyenti μ.",
            "Kinetik energiya haqidagi teorema: og‘irlik kuchining ishi qiyalikdagi va gorizontal sirtdagi ishqalanish ishlari yig‘indisiga teng. Qiyalikda ishqalanish kuchi μmg cos α, yo‘l l = d/cos α.",
            "mgh = μmg cos α·l + μmg·s = μmg(d + s).",
            "Qiyalikdagi ishqalanish ishi μmg cos α·(d/cos α) = μmgd — burchakka bog‘liq emas. μ = h/(d + s) = 0,20/0,80 = 0,25.",
            "Bu usulda burchak o‘lchanmaydi — faqat uchta uzunlik; o‘lchov xatosini kamaytirish uchun tajribani turli h larda takrorlab, h ning (d + s) ga bog‘liqlik grafigi qiyaligidan μ topiladi."),
        rasm=sv(480, 220,
                PG([(40, 70), (40, 170), (215, 170)], fill="#fff"), zamin(20, 460, 170),
                Jq(70, 95, 29.7, w=36, h=22), J(377, 148, 36, 22, dash="5 4"),
                olcham(24, 70, 24, 170, "h", d=(-12, 4)), olcham(40, 196, 215, 196, "d", d=(0, 18)),
                olcham(215, 196, 395, 196, "s", d=(0, 18)), T(330, 60, "h = 20 sm, d = 35 sm", fs=14), T(330, 82, "s = 45 sm", fs=14),
                T(100, 62, "boshlang‘ich holat", anc="start", fs=12, rang=KUL), T(395, 140, "to‘xtadi", fs=12, rang=KUL)))

B.yoz()
