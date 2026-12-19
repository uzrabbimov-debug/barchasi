# -*- coding: utf-8 -*-
"""10-bo‘lim. O‘ZGARMAS TOK QONUNLARI — audit, takomillashtirish va chizmalar (elektr sxemalar)."""
from k import *

B = Bolim(10)
TO = "Tekshiruv ifodasi qayta hisoblandi"
TOK = "#D99B1F"      # tok yo‘nalishi (RANGLI USLUB)
TEZ = "#1F6FD1"      # tezlik
KUL = "#8A8FB0"


# ------------------------------------------------------------------ sxema yordamchilari (faqat shu bo‘lim uchun)
def Ar(x1, y1, x2, y2, rang=TOK, matn=None, dx=0, dy=-8, anc="middle", w=2, fs=15):
    """Ixtiyoriy rangdagi strelka (uchi ko‘pburchak)."""
    Ln = math.hypot(x2 - x1, y2 - y1); ux, uy = (x2 - x1) / Ln, (y2 - y1) / Ln
    bx, by = x2 - 11 * ux, y2 - 11 * uy
    s = L(x1, y1, bx, by, rang=rang, w=w) + PG([(x2, y2), (bx - 4.5 * uy, by + 4.5 * ux), (bx + 4.5 * uy, by - 4.5 * ux)],
                                                rang=rang, w=1, fill=rang)
    if matn:
        s += T(x2 + dx, y2 + dy, matn, anc=anc, rang=rang, fs=fs)
    return s


def vman(x, y1, y2, n1=None, n2=None, chap=False, musbat_tepa=True):
    """Vertikal manba; yozuvlar o‘ngda (yoki chapda)."""
    my = (y1 + y2) / 2
    s = manba(x, y1, x, y2, musbat_chap=musbat_tepa)
    xx, anc = (x - 22, "end") if chap else (x + 22, "start")
    if n1:
        s += T(xx, my - 2, n1, anc=anc, fs=14)
    if n2:
        s += T(xx, my + 16, n2, anc=anc, fs=14)
    return s


def hman(x1, x2, y, nom=None, past=True, musbat_chap=True, dy=None):
    s = manba(x1, y, x2, y, musbat_chap=musbat_chap)
    if nom:
        s += T((x1 + x2) / 2, y + (dy if dy is not None else (34 if past else -22)), nom, fs=14)
    return s


def vrez(x, y1, y2, nom=None, chap=False):
    my = (y1 + y2) / 2
    s = rezistor(x, y1, x, y2)
    if nom:
        s += T(x - 14, my + 5, nom, anc="end", fs=14) if chap else T(x + 14, my + 5, nom, anc="start", fs=14)
    return s


def hrez(x1, x2, y, nom=None, past=False):
    s = rezistor(x1, y, x2, y)
    if nom:
        s += T((x1 + x2) / 2, y + 28 if past else y - 15, nom, fs=14)
    return s


def hasb(x1, x2, y, harf):
    mx = (x1 + x2) / 2
    return L(x1, y, mx - 14, y) + L(mx + 14, y, x2, y) + asbob(mx, y, harf)


def vasb(x, y1, y2, harf):
    my = (y1 + y2) / 2
    return L(x, y1, x, my - 14) + L(x, my + 14, x, y2) + asbob(x, my, harf)


def hkal(x1, x2, y, nom="K", ochiq=True):
    mx = (x1 + x2) / 2
    return L(x1, y, mx - 15, y) + kalit_g(mx - 15, y, mx + 15, ochiq, nom) + L(mx + 15, y, x2, y)


def reo_v(x, y1, y2, nom=None):
    """Reostat (o‘zgaruvchan rezistor): to‘rtburchak ustidan qiya strelka."""
    my = (y1 + y2) / 2
    s = rezistor(x, y1, x, y2) + Ar(x - 17, my + 22, x + 17, my - 22, rang=S, w=1.6)
    if nom:
        s += T(x + 26, my + 5, nom, anc="start", fs=14)
    return s


def rq(x1, y1, x2, y2, t=0.5, uz=28, en=11):
    """Qiya qirradagi rezistor (kub chizmasi uchun)."""
    Ln = math.hypot(x2 - x1, y2 - y1); ux, uy = (x2 - x1) / Ln, (y2 - y1) / Ln
    cx, cy = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
    a = math.degrees(math.atan2(y2 - y1, x2 - x1))
    return (L(x1, y1, cx - ux * uz / 2, cy - uy * uz / 2) + L(cx + ux * uz / 2, cy + uy * uz / 2, x2, y2)
            + f"<g transform='translate({cx:.1f},{cy:.1f}) rotate({a:.1f})'>"
              f"<rect x='{-uz / 2:g}' y='{-en / 2:g}' width='{uz}' height='{en}' fill='#fff' stroke='{S}' stroke-width='2'/></g>")


def qisqich(x, y, nom=None, d=(0, 24)):
    s = C(x, y, 4, fill="#fff")
    if nom:
        s += T(x + d[0], y + d[1], nom, fs=14)
    return s


def dashrect(x, y, w, h):
    return f"<rect x='{x}' y='{y}' width='{w}' height='{h}' fill='none' stroke='{KUL}' stroke-width='1.4' stroke-dasharray='6 4'/>"


def dashasbob(x, y, harf):
    return (f"<circle cx='{x}' cy='{y}' r='14' fill='#fff' stroke='{KUL}' stroke-width='2' stroke-dasharray='4 3'/>"
            + T(x, y + 5, harf, b=True, rang=KUL))


# ------------------------------------------------------------------ 1 — murakkablashtirildi
B.asl(1, "murakkablashtirildi", 5, "fzi_093", ["K3", "K6", "K7", "K8"], asl_daraja=2,
      integ="O‘zgarmas tok quvvati + to‘liq zanjir uchun Om qonuni (fzi_096): ekvivalent manba usuli",
      sabab="Asl savol bitta formulaga son qo‘yish (P_max = ε²/4r), 1–2-daraja. Yangi shartda o‘zgaruvchan rezistorga parallel R₁ ulangan: «R = r» qoidasini to‘g‘ridan to‘g‘ri qo‘llash noto‘g‘ri, manba va R₁ ni bitta ekvivalent manbaga keltirish kerak.",
      fizik="Asl savol to‘g‘ri edi (18 W). Yangi model: ε_e = εR₁/(R₁ + r), r_e = rR₁/(R₁ + r); P_max = ε_e²/(4r_e).",
      mat="Javob 13,5 W ikki usulda: ekvivalent manba va P(R) funksiyasini R = 1,5 Ω atrofida sonli tekshirish.",
      savol=("Sxemada EYuK i ε = 12 V, ichki qarshiligi r = 2 Ω bo‘lgan manbaga R₁ = 6 Ω li rezistor va unga parallel "
             "ravishda reostat R ulangan. Reostat qarshiligi o‘zgartirilganda unda ajraladigan eng katta quvvat qancha bo‘ladi?"),
      ifoda="(12*6/(6+2))**2/(4*(2*6/(6+2)))", birlik="W", r=3,
      xatolar=[("12**2/(4*2)", "R₁ ni e’tiborsiz qoldirib, P_max = ε²/(4r) formulasini qo‘llash"),
               ("(12*6/8)**2/(4*2)", "ekvivalent EYuK ni topib, ichki qarshilikni o‘zgarmas (2 Ω) deb qoldirish"),
               ("12**2/(4*(2*6/8))", "ekvivalent ichki qarshilikni topib, EYuK ni o‘zgarmas (12 V) deb qoldirish")],
      t2="(1.5*(12/(2+6*1.5/7.5))*6/7.5)**2/1.5",
      y=Y("ε = 12 V, r = 2 Ω, R₁ = 6 Ω (reostatga parallel), reostat qarshiligi R o‘zgaruvchan.",
          "Reostatda ajraladigan eng katta quvvat P_max.",
          "Reostatga nisbatan qolgan zanjirning hammasi (manba va R₁) bitta ekvivalent manba kabi ishlaydi: uning EYuK i — reostat uzilgandagi kuchlanish, ichki qarshiligi — reostat qisqichlaridan «ko‘rinadigan» qarshilik. Shundan keyin «tashqi qarshilik ichki qarshilikka teng bo‘lganda quvvat eng katta» qoidasini qo‘llash mumkin.",
          "ε_e = εR₁/(R₁ + r); r_e = rR₁/(R₁ + r); P_max = ε_e²/(4r_e) (R = r_e da).",
          "Reostat uzilganda tok I = 12/(6 + 2) = 1,5 A, R₁ dagi kuchlanish ε_e = 1,5·6 = 9 V. r_e = 2·6/8 = 1,5 Ω. P_max = 9²/(4·1,5) = 13,5 W, bunda R = 1,5 Ω. Tekshirish: R = 1,5 Ω da R₁||R = 1,2 Ω, umumiy tok 12/3,2 = 3,75 A, tarmoqlanish kuchlanishi 4,5 V, reostatdagi quvvat 4,5²/1,5 = 13,5 W.",
          "Murakkab zanjirning bir elementidagi quvvat haqida savol berilsa, qolgan qismini ekvivalent manba bilan almashtiring; «R = r» sharti faqat shu ekvivalent ichki qarshilik uchun to‘g‘ri."),
      rasm=ch(svg(470, 230,
                  vman(60, 50, 180, "ε = 12 V", "r = 2 Ω"), L(60, 50, 380, 50), L(60, 180, 380, 180),
                  vrez(240, 50, 180, "R₁ = 6 Ω"), reo_v(380, 50, 180, "R"),
                  tugun(240, 50), tugun(240, 180))))

# ------------------------------------------------------------------ 2 — tahrirlandi (adashtiruvchi)
B.asl(2, "tahrirlandi", 4, "fzi_096", ["K1", "K6", "K7"], asl_daraja=4, t2="sqrt(1*4)",
      integ="To‘liq zanjir uchun Om qonuni + tok quvvati (fzi_093)",
      sabab="Asl C variant (3 Ω) hech qanday tipik xatodan kelib chiqmaydi; o‘rniga «parallel ulanish» formulasini qo‘llash xatosi (0,8 Ω) qo‘yildi; variantlar o‘sish tartibida.",
      fizik="Model to‘g‘ri: P(R) = ε²R/(R + r)² tenglamasi R₁ ≠ R₂ uchun r² = R₁R₂ ni beradi.",
      mat=f"{TO}: 2 Ω; ikkinchi usul — ε = 1 deb P(1) = 1/9 va P(4) = 4/36 = 1/9 ekanini tekshirish.",
      var={"A": "0,8 Ω", "B": "2 Ω", "C": "2,5 Ω", "D": "5 Ω"}, kalit="B",
      y=Y("Rezistorlar R₁ = 1 Ω va R₂ = 4 Ω navbat bilan ulanadi; ulardagi quvvatlar teng.",
          "Manbaning ichki qarshiligi r.",
          "Bir manbaning o‘zi ikki xil tashqi qarshilikka ulanadi: EYuK va r o‘zgarmaydi, quvvat P = I²R = ε²R/(R + r)².",
          "ε²R₁/(R₁ + r)² = ε²R₂/(R₂ + r)²  ⇒  R₁(R₂ + r)² = R₂(R₁ + r)²  ⇒  r² = R₁R₂.",
          "Qavslarni ochsak: R₁R₂² + R₁r² = R₂R₁² + R₂r², ya’ni (R₂ − R₁)(R₁R₂ − r²) = 0. R₁ ≠ R₂, demak r = √(1·4) = 2 Ω. Tekshirish: ε = 6 V da P₁ = 36·1/9 = 4 W, P₂ = 36·4/36 = 4 W.",
          "Teng quvvatli ikki tashqi qarshilik eng katta quvvat nuqtasi R = r ning ikki tomonida yotadi va ularning geometrik o‘rtachasi r ga teng."),
      xato={"A": "parallel ulanish formulasi R₁R₂/(R₁ + R₂) ni qo‘llash",
            "C": "geometrik o‘rniga arifmetik o‘rtachani olish: (1 + 4)/2",
            "D": "qarshiliklar yig‘indisi R₁ + R₂ — ketma-ket ulanish bilan adashtirish"},
      rasm=ch(svg(520, 230,
                  T(120, 30, "1)", fs=14), L(50, 50, 190, 50), L(50, 50, 50, 180), L(190, 50, 190, 50),
                  hman(50, 190, 180, "ε, r"), vrez(190, 50, 180, "R₁ = 1 Ω"),
                  T(360, 30, "2)", fs=14), L(290, 50, 430, 50), L(290, 50, 290, 180),
                  hman(290, 430, 180, "ε, r"), vrez(430, 50, 180, "R₂ = 4 Ω"),
                  T(240, 222, "P₁ = P₂", fs=15, rang=U1, b=True))))

# ------------------------------------------------------------------ 3 — murakkablashtirildi
B.asl(3, "murakkablashtirildi", 4, "fzi_090", ["K1", "K3", "K2"], asl_daraja=2,
      sabab="Asl savol bitta munosabat (R ∝ l²), 2-daraja. Cho‘zish, bo‘laklarga kesish va parallel ulash birlashtirildi — har bosqichda kesim yuzasi o‘zgarishini kuzatish kerak.",
      fizik="Asl savol to‘g‘ri edi (40 Ω). Yangi model: hajm saqlanadi ⇒ R ∝ l²; bo‘laklar parallel ulanadi.",
      mat="Javob 2,5 Ω: R = 10·2² = 40 Ω, bo‘lak 10 Ω, to‘rttasi parallel 2,5 Ω; ikkinchi usul — R₀·n²/k².",
      savol=("Qarshiligi R₀ = 10 Ω bo‘lgan sim cho‘zilib, uzunligi 2 marta orttirildi (hajmi o‘zgarmadi). So‘ng sim teng "
             "4 bo‘lakka kesildi va bo‘laklar parallel ulandi. Hosil bo‘lgan o‘tkazgichning qarshiligini toping."),
      ifoda="10*2**2/4/4", birlik="Ω", r=3,
      xatolar=[("10*2/4/4", "cho‘zishda kesim yuzasi kamayishini hisobga olmaslik (R ∝ l deb olish)"),
               ("10*2**2/4", "bitta bo‘lak qarshiligini javob deb olish — parallel ulash unutilgan"),
               ("10/4/4", "cho‘zishni umuman hisobga olmaslik")],
      t2="(10*4)/16",
      y=Y("R₀ = 10 Ω; cho‘zish: l → 2l, V = const; so‘ng 4 ta teng bo‘lak parallel ulanadi.",
          "Oxirgi o‘tkazgichning qarshiligi R.",
          "Sim hajmi o‘zgarmasa, uzunlik ortgan sari kesim yuzasi kamayadi: S = V/l. Kesilgan bo‘laklar bir xil, ularni parallel ulash qarshilikni bo‘laklar soniga bo‘ladi.",
          "R = ρl/S = ρl²/V ∝ l²; n ta bir xil rezistor parallel: R/n.",
          "Cho‘zilgan sim: R₁ = 10·2² = 40 Ω. Har bo‘lak: 40/4 = 10 Ω. To‘rttasi parallel: 10/4 = 2,5 Ω.",
          "Hajm saqlanganda R ∝ l² — bu cho‘zish masalalarining kaliti; bo‘laklarga bo‘lib parallel ulash esa qarshilikni n² marta kamaytiradi."),
      rasm=ch(svg(480, 240,
                  L(60, 50, 200, 50, w=4), tugun(60, 50), tugun(200, 50), T(130, 34, "l, R₀ = 10 Ω", fs=14),
                  Ar(220, 50, 270, 50, rang=S, w=1.6), T(245, 76, "cho‘zish", fs=13),
                  L(290, 50, 450, 50, w=2), tugun(290, 50), tugun(450, 50), T(370, 34, "2l", fs=14),
                  T(240, 120, "teng 4 bo‘lak, parallel:", fs=14),
                  L(110, 150, 110, 210), L(270, 150, 270, 210), L(70, 180, 110, 180), L(270, 180, 310, 180),
                  qisqich(70, 180), qisqich(310, 180),
                  *[L(110, y, 270, y) for y in (150, 170, 190, 210)],
                  *[tugun(110, y) + tugun(270, y) for y in (150, 170, 190, 210)])))

# ------------------------------------------------------------------ 4 — tahrirlandi (adashtiruvchilar)
B.asl(4, "tahrirlandi", 5, "fzi_091", ["K3", "K7", "K8"], asl_daraja=5, t2="6*(1/3+1/6+1/3)",
      sabab="Asl A (3 Ω) va D (7,5 Ω) variantlari tipik xatodan kelib chiqmaydi. Ular o‘rta qatlamni unutish (4 Ω) va yon yoq diagonali bilan adashtirish (4,5 Ω) xatolariga almashtirildi; variantlar o‘sish tartibida.",
      fizik="Model to‘g‘ri: simmetriya tufayli teng potensialli uchlar birlashtiriladi — R/3 + R/6 + R/3 = 5R/6.",
      mat=f"{TO}: 5 Ω; ikkinchi usul — Kirxgof tenglamalari (tok I, qirralarda I/3, I/6, I/3) bilan U = I(R/3 + R/6 + R/3).",
      var={"A": "4 Ω", "B": "4,5 Ω", "C": "5 Ω", "D": "6 Ω"}, kalit="C",
      y=Y("Kubning 12 qirrasining har birida R = 6 Ω; qarshilik bosh diagonal uchlari A va B orasida o‘lchanadi.",
          "Umumiy qarshilik R_AB.",
          "Simmetriya: A dan chiqqan 3 qirra bo‘ylab toklar teng, demak ularning ikkinchi uchlari bir xil potensialda — ularni bitta tugunga birlashtirish mumkin. B ga kiradigan 3 qirraning uchlari ham shunday.",
          "Uch ketma-ket qatlam: 3 ta parallel (R/3), 6 ta parallel (R/6), 3 ta parallel (R/3).",
          "R_AB = 6/3 + 6/6 + 6/3 = 2 + 1 + 2 = 5 Ω (5R/6). Tekshirish: tok I kirsa, birinchi qirralarda I/3, o‘rta 6 qirrada I/6; U = (I/3)R + (I/6)R + (I/3)R = 5IR/6.",
          "Teng potensialli nuqtalarni simmetriya orqali topib birlashtirish (yoki ular orasidagi qirralarni olib tashlash) — murakkab zanjirlarning asosiy usuli."),
      xato={"A": "o‘rta qatlamdagi 6 qirrani unutish: R/3 + R/3",
            "B": "yon yoq diagonali uchun qarshilik (3R/4) bilan adashtirish",
            "D": "o‘rta qatlamni 6 emas, 3 ta parallel qirra deb olish: R/3 + R/3 + R/3 = R"},
      rasm=ch(svg(420, 300,
                  # orqa (ko‘rinmas) uchdan chiqqan qirralar — punktir
                  L(180, 30, 180, 190, rang=KUL, dash="5 4"), L(180, 190, 340, 190, rang=KUL, dash="5 4"),
                  L(90, 270, 180, 190, rang=KUL, dash="5 4"),
                  rq(180, 30, 180, 190, t=0.3), rq(180, 190, 340, 190, t=0.72), rq(90, 270, 180, 190, t=0.5),
                  rq(90, 110, 250, 110, t=0.33), rq(250, 110, 250, 270, t=0.3), rq(250, 270, 90, 270),
                  rq(90, 270, 90, 110), rq(180, 30, 340, 30), rq(340, 30, 340, 190), rq(90, 110, 180, 30),
                  rq(250, 110, 340, 30), rq(250, 270, 340, 190),
                  *[tugun(x, y) for x, y in ((90, 110), (250, 110), (250, 270), (90, 270), (180, 30), (340, 30),
                                             (340, 190), (180, 190))],
                  C(90, 270, 6, fill=U1, rang=U1), C(340, 30, 6, fill=U1, rang=U1),
                  T(72, 290, "A", fs=16, b=True, rang=U1), T(362, 26, "B", fs=16, b=True, rang=U1),
                  T(360, 255, "har qirrada", fs=14), T(360, 275, "R = 6 Ω", fs=14))))

# ------------------------------------------------------------------ 5 — murakkablashtirildi
B.asl(5, "murakkablashtirildi", 5, "fzi_092", ["K3", "K6", "K8"], asl_daraja=2,
      sabab="Asl savol shunt formulasiga son qo‘yish, 2-daraja. Yangi savol ikki bosqichli asbob yasashni so‘raydi: galvanometr → shuntli ampermetr → voltmetr; o‘quvchi to‘liq og‘ish toki endi 1 A ekanini va shunt qolishini tushunishi kerak.",
      fizik="Asl savol to‘g‘ri edi (0,909 Ω). Yangi model: ampermetr qarshiligi R_A = R_g·R_sh/(R_g + R_sh) = R_g·I_g/I = 0,9 Ω; 10 V da tok 1 A bo‘lishi kerak.",
      mat="Javob 9,1 Ω ikki usulda: R_q = U/I − R_A va galvanometrdagi kuchlanish (0,9 V) + R_q dagi kuchlanish = 10 V.",
      savol=("Ichki qarshiligi 90 Ω bo‘lgan galvanometr 10 mA tokda to‘liq og‘adi. Unga shunt ulab, 1 A gacha tokni o‘lchaydigan "
             "ampermetr yasaldi. So‘ng shu ampermetrga (shuntni olib tashlamasdan) ketma-ket qo‘shimcha rezistor ulab, 10 V gacha "
             "kuchlanishni o‘lchaydigan voltmetr hosil qilindi. Qo‘shimcha rezistor qarshiligini toping."),
      ifoda="10/1 - 90*0.01/1", birlik="Ω", r=3,
      xatolar=[("10/1", "ampermetrning o‘z qarshiligini (0,9 Ω) hisobga olmaslik"),
               ("10/0.01 - 90", "shunt borligini unutib, galvanometrning o‘zidan voltmetr yasash formulasini qo‘llash"),
               ("10/0.01", "shuntni unutish va galvanometr qarshiligini ham ayirmaslik")],
      t2="10/1 - 90*(0.9/0.99)/(90+0.9/0.99)",
      y=Y("R_g = 90 Ω, I_g = 10 mA; ampermetr chegarasi I = 1 A; voltmetr chegarasi U = 10 V.",
          "Qo‘shimcha (ketma-ket) rezistor qarshiligi R_q.",
          "Shuntli galvanometr — qarshiligi R_A bo‘lgan, 1 A da to‘liq og‘adigan asbob. Unga ketma-ket R_q ulansa, U = 10 V da zanjirdan aynan 1 A tok o‘tishi kerak.",
          "R_sh = R_g·I_g/(I − I_g); R_A = R_gR_sh/(R_g + R_sh) = R_g·I_g/I; R_q = U/I − R_A.",
          "R_sh = 0,9/0,99 ≈ 0,909 Ω; R_A = 90·0,01/1 = 0,9 Ω (galvanometrdagi kuchlanish 0,9 V bo‘lganda umumiy tok 1 A). R_q = 10/1 − 0,9 = 9,1 Ω. Tekshirish: 1 A da R_q dagi kuchlanish 9,1 V, asbobdagi 0,9 V, jami 10 V.",
          "Har qanday o‘lchov asbobini «qarshiligi va to‘liq og‘ish toki» bilan tavsiflang: shunt to‘liq og‘ish tokini, qo‘shimcha rezistor esa to‘liq og‘ish kuchlanishini o‘zgartiradi."),
      rasm=ch(svg(480, 220,
                  qisqich(40, 80), L(44, 80, 110, 80), hasb(110, 250, 80, "G"), tugun(110, 80), tugun(250, 80),
                  L(110, 80, 110, 150), L(250, 80, 250, 150), hrez(110, 250, 150, "R_sh", past=True),
                  hrez(250, 400, 80, "R_q = ?"), L(400, 80, 436, 80), qisqich(440, 80),
                  T(180, 52, "90 Ω, 10 mA", fs=14), dashrect(96, 36, 168, 150),
                  T(180, 208, "ampermetr: 0–1 A", fs=14, rang=U1), T(240, 26, "voltmetr: 0–10 V", fs=14, rang=U1))))

# ------------------------------------------------------------------ 6 — murakkablashtirildi
B.asl(6, "murakkablashtirildi", 4, "fzi_092", ["K3", "K2", "K8"], asl_daraja=2,
      sabab="Asl savol bitta formula (R_q = R_V(n − 1)), 2-daraja. Ko‘p chegarali voltmetr sxemasi: ikkinchi rezistor birinchisi bilan ketma-ket ishlashini tushunish kerak.",
      fizik="Asl savol to‘g‘ri edi (4 kΩ). Yangi model: to‘liq og‘ish toki 3 mA; 75 V chiqishda tok R_V, R₁, R₂ dan o‘tadi.",
      mat="Javob 20 kΩ ikki usulda: 75/0,003 − 1 − 4 = 20 kΩ va (75 − 15)/0,003 = 20 kΩ.",
      savol=("O‘lchash chegarasi 3 V, ichki qarshiligi 1 kΩ bo‘lgan voltmetrdan ikki chegarali asbob yasaldi: voltmetrga ketma-ket "
             "R₁ va R₂ rezistorlar ulandi; «15 V» qisqichi R₁ dan keyin, «75 V» qisqichi R₂ dan keyin olinadi. R₂ ni toping."),
      ifoda="(75-15)/(3/1000)/1000", birlik="kΩ", r=3,
      xatolar=[("1*(75/15-1)", "15 V chegarali asbobni «voltmetr» deb, R_V(n − 1) formulasini noto‘g‘ri qo‘llash"),
               ("75/(3/1000)/1000 - 1", "R₁ ham tok yo‘lida ekanini unutish: R₂ = U/I − R_V"),
               ("75/(3/1000)/1000", "asbobning to‘liq qarshiligini R₂ deb olish")],
      t2="75/0.003/1000 - 1 - (15/0.003/1000 - 1)",
      y=Y("Voltmetr: U_V = 3 V, R_V = 1 kΩ; chegaralar 15 V (R₁ dan keyin) va 75 V (R₂ dan keyin).",
          "R₂ qarshiligi.",
          "Har ikki chegarada voltmetrdan to‘liq og‘ish toki I = U_V/R_V o‘tadi. 75 V qisqichiga ulanganda tok ketma-ket R_V, R₁, R₂ dan o‘tadi.",
          "I = 3/1000 = 3 mA; R_V + R₁ = 15/I; R_V + R₁ + R₂ = 75/I.",
          "15 V da umumiy qarshilik 15/0,003 = 5 kΩ (R₁ = 4 kΩ). 75 V da 75/0,003 = 25 kΩ. R₂ = 25 − 5 = 20 kΩ. Boshqacha: R₂ dagi kuchlanish 75 − 15 = 60 V, R₂ = 60/0,003 = 20 kΩ.",
          "Ko‘p chegarali asboblarda har bir qo‘shimcha rezistor oldingilari bilan ketma-ket ishlaydi — har chegara uchun to‘liq qarshilikni yozib, ayirmani oling."),
      rasm=ch(svg(480, 210,
                  qisqich(40, 160, "0", (0, 26)), L(40, 156, 40, 90), L(40, 90, 76, 90), asbob(90, 90, "V"),
                  L(104, 90, 130, 90), hrez(130, 240, 90, "R₁"), tugun(240, 90), hrez(240, 370, 90, "R₂"),
                  L(370, 90, 420, 90), L(240, 90, 240, 156), qisqich(240, 160, "15 V", (0, 26)),
                  L(420, 90, 420, 156), qisqich(420, 160, "75 V", (0, 26)), T(90, 60, "3 V, 1 kΩ", fs=14))))

# ------------------------------------------------------------------ 7
B.asl(7, "saqlandi", 4, "fzi_097", ["K1", "K3", "K6"], asl_daraja=4,
      t2="(12/1+6/2)/(1/1+1/2+1/4)/4",
      integ="Manbalarni parallel ulash + to‘liq zanjir uchun Om qonuni (fzi_096)",
      fizik="Model to‘g‘ri: ekvivalent manba ε = 10 V, r = 2/3 Ω; uchala variant tipik xatodan kelib chiqadi.",
      mat=f"{TO}: 2,14 A; ikkinchi usul — tugun potensiali φ = (12/1 + 6/2)/(1 + 1/2 + 1/4) ≈ 8,57 V, I = φ/4.",
      y=Y("ε₁ = 12 V, r₁ = 1 Ω; ε₂ = 6 V, r₂ = 2 Ω; bir xil qutblari bilan parallel; R = 4 Ω.",
          "Rezistordagi tok I.",
          "Parallel manbalar bitta ekvivalent manbaga keltiriladi (yoki tugun potensiali usuli). Kichik EYuK li manba orqali tok teskari yo‘nalishda ham o‘tishi mumkin.",
          "ε = (ε₁/r₁ + ε₂/r₂)/(1/r₁ + 1/r₂), r = r₁r₂/(r₁ + r₂), I = ε/(R + r).",
          "ε = (12 + 3)/1,5 = 10 V, r = 2/3 Ω; I = 10/(4 + 0,667) ≈ 2,14 A. Tugun usuli: φ = 15/1,75 ≈ 8,57 V, I = 8,57/4 ≈ 2,14 A. 2-manba orqali tok (8,57 − 6)/2 ≈ 1,29 A — u zaryadlanmoqda.",
          "Tugun potensiali usuli parallel tarmoqlar uchun eng tez yo‘l: har tarmoq toki (ε − φ)/r ko‘rinishida yoziladi."),
      xato={"A": "faqat birinchi manba EYuK ini olib, ichki qarshiliklarni ketma-ket qo‘shish: 12/(4 + 1 + 2)",
            "C": "ekvivalent ichki qarshilikni hisobga olmaslik: 10/4",
            "D": "EYuK larni ketma-ket ulangandek qo‘shish: 18/(4 + 1 + 2)"},
      rasm=ch(svg(470, 240,
                  L(70, 50, 380, 50), L(70, 200, 380, 200),
                  vman(70, 50, 200, "ε₁ = 12 V", "r₁ = 1 Ω"), vman(220, 50, 200, "ε₂ = 6 V", "r₂ = 2 Ω"),
                  vrez(380, 50, 200, "R = 4 Ω"), tugun(220, 50), tugun(220, 200))))

# ------------------------------------------------------------------ 8
B.asl(8, "saqlandi", 5, "fzi_097", ["K3", "K7", "K8"], asl_daraja=5, t2="max(n*1.5/(1+n*0.5/(8/n)) for n in (1,2,4,8))",
      fizik="Model to‘g‘ri: nm = 8 bo‘lgan barcha butun variantlar sanab chiqildi (1×8, 2×4, 4×2, 8×1); eng katta tok 4×2 da.",
      mat=f"{TO}: 3 A; ikkinchi usul — barcha to‘rt ulanish uchun tok sonli hisoblandi (1,41; 2,4; 3; 2,4 A).",
      y=Y("8 ta element: ε = 1,5 V, r = 0,5 Ω; tashqi qarshilik R = 1 Ω.",
          "Eng katta tok va unga mos ulanish.",
          "Batareya n ta ketma-ket elementdan iborat m ta parallel guruhdan tuziladi (nm = 8). Uning EYuK i nε, ichki qarshiligi nr/m.",
          "I = nε/(R + nr/m); tok eng katta bo‘lishiga yaqin shart — batareya ichki qarshiligi tashqisiga teng: nr/m = R.",
          "n²·0,5/8 = 1 ⇒ n = 4, m = 2: I = 6/(1 + 1) = 3 A. Solishtirish: 8×1 — 12/5 = 2,4 A; 2×4 — 3/1,25 = 2,4 A; 1×8 — 1,5/1,0625 ≈ 1,41 A.",
          "Butun sonli ulanishlar soni kam bo‘lsa, ularni sanab chiqish — eng ishonchli tekshiruv; optimum batareya ichki qarshiligi tashqi qarshilikka yaqin bo‘lganda."),
      xato={"A": "hamma elementlarni parallel ulash",
            "B": "hamma elementlarni ketma-ket ulash (2×4 ulanishda ham shu natija)",
            "D": "ichki qarshilikni unutish: 8·1,5/1"},
      rasm=ch(svg(480, 220,
                  dashrect(30, 45, 270, 130),
                  *[hman(x - 22, x + 22, y) for x in (65, 130, 195, 260) for y in (80, 140)],
                  T(165, 117, "?", fs=22, b=True, rang=U1),
                  L(300, 80, 400, 80), L(300, 140, 400, 140), vrez(400, 80, 140, "R = 1 Ω"),
                  T(165, 205, "8 ta element: ε = 1,5 V, r = 0,5 Ω", fs=14))))

# ------------------------------------------------------------------ 9 — murakkablashtirildi
B.asl(9, "murakkablashtirildi", 4, "fzi_094", ["K1", "K6", "K8"], asl_daraja=3,
      integ="Joul–Lens qonuni + ulanish turlari (fzi_091) + quvvatning kuchlanishga bog‘liqligi (fzi_093)",
      sabab="Asl savol bitta munosabat (1/t = 1/t₁ + 1/t₂), 3-daraja. Ketma-ket ulash va tarmoq kuchlanishining pasayishi qo‘shildi: P ∝ U² bog‘lanishini sezish talab etiladi.",
      fizik="Asl savol to‘g‘ri edi (6 min). Yangi model: ketma-ket ulashda t = t₁ + t₂ (U da), kuchlanish 0,9U bo‘lsa quvvat 0,81 marta kamayadi.",
      mat="Javob 30,9 min ikki usulda: (10 + 15)/0,81 va R ∝ t, P = (0,9U)²/(R₁ + R₂).",
      savol=("Choynakning bir spirali ulanganda suv 10 minutda, ikkinchisi ulanganda 15 minutda qaynaydi. Spirallar ketma-ket "
             "ulanib, kuchlanishi 10 % ga pasaygan tarmoqqa ulandi. Suv necha minutda qaynaydi? Issiqlik isrofi va "
             "spirallar qarshiligining o‘zgarishi hisobga olinmasin."),
      ifoda="(10+15)/0.9**2", birlik="min", r=3,
      xatolar=[("10+15", "kuchlanish pasayishini hisobga olmaslik"),
               ("(10+15)/0.9", "quvvatni kuchlanishga chiziqli bog‘liq deb olish (P ∝ U)"),
               ("10*15/(10+15)/0.9**2", "spirallarni parallel ulangan deb hisoblash")],
      t2="1/((1/(10+15))*0.81)",
      y=Y("t₁ = 10 min, t₂ = 15 min (har spiral alohida, nominal U da); spirallar ketma-ket; tarmoq kuchlanishi U′ = 0,9U.",
          "Qaynash vaqti t.",
          "Suvni qaynatish uchun kerakli issiqlik Q bir xil. Spiral quvvati P = U²/R, demak t = QR/U²: vaqt qarshilikka to‘g‘ri, kuchlanish kvadratiga teskari proporsional.",
          "R₁ ∝ t₁, R₂ ∝ t₂; ketma-ket: R = R₁ + R₂ ⇒ t(U) = t₁ + t₂; t(U′) = t(U)·(U/U′)².",
          "Nominal kuchlanishda ketma-ket ulangan spirallar 10 + 15 = 25 min da qaynatadi. Kuchlanish 0,9U bo‘lsa, quvvat 0,81 marta kamayadi: t = 25/0,81 ≈ 30,9 min.",
          "Isitgich masalalarida avval «vaqt ∝ R/U²» proporsiyasini yozing: ulanish turi R ni, tarmoq esa U² ni o‘zgartiradi."),
      rasm=ch(svg(520, 210,
                  L(60, 50, 60, 160), L(360, 50, 360, 160), hrez(60, 210, 50, "R₁"), hrez(210, 360, 50, "R₂"),
                  hman(60, 360, 160, "U′ = 0,9U"),
                  T(380, 70, "alohida, U da:", fs=14, anc="start"), T(380, 95, "R₁ — 10 min", fs=14, anc="start"),
                  T(380, 120, "R₂ — 15 min", fs=14, anc="start"))))

# ------------------------------------------------------------------ 10
B.asl(10, "saqlandi", 4, "fzi_095", ["K1", "K6", "K8"], asl_daraja=4, t2="25*(1936/(484+1936))**2",
      integ="Lampalarni ketma-ket ulash + tok quvvati (fzi_093)",
      fizik="Model to‘g‘ri: lampa qarshiligi nominal qiymatlardan topiladi, qarshiliklar o‘zgarmas deb olingan (shartda aytilgan).",
      mat=f"{TO}: 16 W; ikkinchi usul — kuchlanish ulushi 1936/2420 = 0,8, P = P_nom·0,8².",
      y=Y("Lampalar: 220 V, 100 W va 220 V, 25 W; ketma-ket, U = 220 V.",
          "25 W li lampada ajraladigan quvvat.",
          "Ketma-ket ulanishda tok bir xil, kuchlanish qarshiliklarga proporsional taqsimlanadi. Lampa qarshiligi nominal ma’lumotlardan R = U²/P.",
          "R = U²/P; I = U/(R₁ + R₂); P = I²R.",
          "R₁ = 484 Ω, R₂ = 1936 Ω, I = 220/2420 ≈ 0,0909 A; P₂ = 0,0909²·1936 ≈ 16 W (P₁ ≈ 4 W). Tekshirish: 25 W li lampadagi kuchlanish 0,8·220 = 176 V, P = 25·0,8² = 16 W.",
          "Ketma-ket ulanishda nominal quvvati kichik (qarshiligi katta) lampa yorqinroq yonadi."),
      xato={"A": "100 W li lampadagi quvvat",
            "C": "ikkala lampaning umumiy quvvati: 220²/2420",
            "D": "nominal quvvatni javob deb olish — kuchlanish taqsimlanishini unutish"},
      rasm=ch(svg(440, 200,
                  L(60, 60, 60, 160), L(380, 60, 380, 160), L(60, 60, 137, 60), lampa(150, 60, nom="100 W"),
                  L(163, 60, 277, 60), lampa(290, 60, nom="25 W"), L(303, 60, 380, 60),
                  hman(60, 380, 160, "U = 220 V"))))

# ------------------------------------------------------------------ 11 — murakkablashtirildi
B.asl(11, "murakkablashtirildi", 5, "fzi_089", ["K3", "K6", "K8"], asl_daraja=2,
      integ="Tok kuchi (mikroskopik model) + Om qonuni va solishtirma qarshilik (fzi_090)",
      sabab="Asl savol I = nevS ga son qo‘yish, 2-daraja; adashtiruvchilar faqat 10 ning darajasi bilan farq qilardi. Yangi savolda elektronning drift vaqtini topish uchun Om qonunini mikroskopik ko‘rinishga keltirish kerak; kesim yuzasi natijaga ta’sir qilmasligini va «signal tezligi» bilan adashtirmaslikni tushunish tekshiriladi.",
      fizik="Asl savol to‘g‘ri edi (0,118 mm/s). Yangi model: v = j/(ne), j = E/ρ, E = U/l ⇒ v = U/(ρlne), t = l/v.",
      mat="Javob 1,36·10⁵ s ikki usulda: t = l²ρne/U va I = US/(ρl) = 1 A, v = I/(neS).",
      savol=("Uzunligi 20 m, kesim yuzi 0,5 mm² bo‘lgan mis simning uchlariga 0,68 V kuchlanish berildi. Misning solishtirma "
             "qarshiligi 1,7·10⁻⁸ Ω·m, erkin elektronlar konsentratsiyasi 8,5·10²⁸ m⁻³, e = 1,6·10⁻¹⁹ C. Elektron simning bir "
             "uchidan ikkinchisigacha o‘rtacha qancha vaqtda siljib boradi?"),
      ifoda="20**2*1.7e-8*8.5e28*1.6e-19/0.68", birlik="s", r=3,
      xatolar=[("20/3e8", "elektronning siljish tezligini elektr maydonning tarqalish tezligi (≈ c) bilan adashtirish"),
               ("20*1.7e-8*8.5e28*1.6e-19/0.68", "maydon kuchlanganligini E = U/l emas, U deb olish (uzunlikka bo‘lmaslik)"),
               ("20**2*1.7e-8*8.5e28*1.6e-19/0.68*100", "v = I/(neS) da mm² ni m² ga o‘tkazishda xato (S = 0,5·10⁻⁴ m²)")],
      t2="20/((0.68*0.5e-6/(1.7e-8*20))/(8.5e28*1.6e-19*0.5e-6))",
      y=Y("l = 20 m, S = 0,5 mm² = 5·10⁻⁷ m², U = 0,68 V, ρ = 1,7·10⁻⁸ Ω·m, n = 8,5·10²⁸ m⁻³, e = 1,6·10⁻¹⁹ C.",
          "Elektronning sim bo‘ylab siljish vaqti t.",
          "Tok — erkin elektronlarning maydon ta’sirida juda sekin tartibli siljishi. Om qonunini j = E/ρ ko‘rinishida yozsak, siljish tezligi faqat maydon kuchlanganligi va materialga bog‘liq bo‘ladi, kesim yuzasiga bog‘liq emas.",
          "I = U/R = US/(ρl); I = neSv ⇒ v = U/(ρlne); t = l/v = ρl²ne/U.",
          "I = 0,68·5·10⁻⁷/(1,7·10⁻⁸·20) = 1 A. v = 1/(8,5·10²⁸·1,6·10⁻¹⁹·5·10⁻⁷) ≈ 1,47·10⁻⁴ m/s. t = 20/1,47·10⁻⁴ ≈ 1,36·10⁵ s (taxminan 38 soat). Tekshirish: t = 1,7·10⁻⁸·400·1,36·10¹⁰/0,68 = 1,36·10⁵ s.",
          "Kalit bosilganda lampa darhol yonadi, chunki simdagi barcha elektronlar bir vaqtda siljiy boshlaydi (maydon ≈ c tezlikda tarqaladi); bitta elektronning o‘zi esa soatlab yuradi."),
      rasm=ch(svg(500, 210,
                  R(60, 70, 340, 26, fill="#E8ECF8"), L(60, 83, 60, 160), L(400, 83, 400, 160),
                  hman(60, 400, 160, "U = 0,68 V"), olcham(60, 50, 400, 50, "l = 20 m"),
                  C(320, 83, 6, fill=TEZ, rang=TEZ), Ar(310, 83, 250, 83, rang=TEZ), T(238, 88, "v", anc="end", fs=15, rang=TEZ),
                  T(410, 88, "S = 0,5 mm²", anc="start", fs=14), T(110, 118, "mis", fs=14))))

# ------------------------------------------------------------------ 12 — murakkablashtirildi (grafik)
B.asl(12, "murakkablashtirildi", 5, "fzi_089", ["K4", "K6", "K8"], asl_daraja=3,
      integ="I(t) grafigi: zaryad (fzi_089) + Joul–Lens qonuni (fzi_094)",
      sabab="Asl savol grafik ostidagi yuzani topish, 3-daraja. Yangi savolda zaryad bilan birga issiqlik ham so‘raladi: zaryad o‘rtacha tokka, issiqlik esa tok kvadratining o‘rtachasiga bog‘liqligini farqlash kerak. Grafik pog‘onali qilib o‘zgartirildi (maktab matematikasi doirasida).",
      fizik="Asl savol to‘g‘ri edi (1,25·10²⁰). Yangi model: q = ΣIᵢtᵢ, Q = RΣIᵢ²tᵢ ≠ R·Ī²·t.",
      mat="N = 22/1,6·10⁻¹⁹ = 1,375·10²⁰; Q = 5·(16·4 + 1·6) = 350 J; o‘rtacha tok bilan 242 J chiqishi alohida tekshirildi.",
      savol=("Qarshiligi 5 Ω bo‘lgan o‘tkazgichdagi tok kuchining vaqtga bog‘liqlik grafigi berilgan. 0–10 s davomida o‘tkazgich "
             "ko‘ndalang kesimidan o‘tgan elektronlar soni N va o‘tkazgichda ajralgan issiqlik miqdori Q ni toping. e = 1,6·10⁻¹⁹ C."),
      var={"A": "N = 1,38·10²⁰; Q = 242 J", "B": "N = 1,56·10²⁰; Q = 313 J", "C": "N = 1,38·10²⁰; Q = 350 J",
           "D": "N = 2,5·10²⁰; Q = 800 J"}, kalit="C",
      tekshiruv="5*(4**2*4+1**2*6)", t2="(4*4+1*6)/1.6e-19",
      xato={"A": "zaryad to‘g‘ri, issiqlikni o‘rtacha tok (2,2 A) orqali hisoblash: 2,2²·5·10",
            "B": "o‘rtacha tokni vaqt bo‘yicha emas, ikki qiymatning o‘rtachasi (2,5 A) deb olish",
            "D": "boshlang‘ich tokni (4 A) butun 10 s davomida o‘zgarmas deb olish"},
      y=Y("Grafikdan: 0–4 s da I₁ = 4 A, 4–10 s da I₂ = 1 A; R = 5 Ω; e = 1,6·10⁻¹⁹ C.",
          "Elektronlar soni N va issiqlik miqdori Q.",
          "Zaryad — I(t) grafigi ostidagi yuza; issiqlik esa har bir bo‘lakda Joul–Lens qonuni bo‘yicha alohida hisoblanib qo‘shiladi, chunki Q tok kvadratiga proporsional.",
          "q = I₁t₁ + I₂t₂; N = q/e; Q = I₁²Rt₁ + I₂²Rt₂.",
          "q = 4·4 + 1·6 = 22 C; N = 22/1,6·10⁻¹⁹ ≈ 1,38·10²⁰. Q = 16·5·4 + 1·5·6 = 320 + 30 = 350 J. O‘rtacha tok 2,2 A bilan hisoblash 242 J beradi — bu noto‘g‘ri, chunki (Ī)² < I² ning o‘rtachasi.",
          "Zaryad uchun o‘rtacha tok, issiqlik uchun esa tok kvadratining o‘rtachasi kerak — o‘zgaruvchan tokning «ta’sir etuvchi qiymati» g‘oyasi shu yerdan boshlanadi."),
      rasm={"tur": "grafik", "x": "t, s", "y": "I, A", "x_min": 0, "x_max": 12, "y_min": 0, "y_max": 5, "qadam_x": 2,
            "qadam_y": 1, "chiziqlar": [{"nuqtalar": [[0, 4], [4, 4], [4, 1], [10, 1], [10, 0], [12, 0]], "nom": "I"}]})

# ------------------------------------------------------------------ 13 — murakkablashtirildi
B.asl(13, "murakkablashtirildi", 5, "fzi_092", ["K3", "K7", "K8"], asl_daraja=4,
      integ="Voltmetrning zanjirga ta’siri + ketma-ket va parallel ulash (fzi_091)",
      sabab="Asl savol (voltmetr qarshiligi berilgan) 3–4-daraja, A (3 V) va D (12 V) variantlari asoslanmagan. Yangi savolda voltmetr qarshiligi noma’lum: uni birinchi o‘lchashdan topish yoki «ko‘rsatishlar nisbati qarshiliklar nisbatiga teng» degan yashirin qonuniyatni ko‘rish kerak.",
      fizik="Asl savol to‘g‘ri edi (4 V). Yangi model: U₁/U₂ = R₁/R₂ voltmetr qarshiligidan qat’i nazar (umumiy maxraj simmetrik).",
      mat="Javob 6 V ikki usulda: R_V = 1,5 kΩ ni topib, 12·1/(1 + 1) = 6 V; va U₂ = U₁R₂/R₁.",
      savol=("Ichki qarshiligi hisobga olinmaydigan 12 V li manbaga R₁ = 1 kΩ va R₂ = 3 kΩ rezistorlar ketma-ket ulangan. "
             "Voltmetr R₁ ga parallel ulanganda 2 V ni ko‘rsatdi. Shu voltmetr R₂ ga parallel ulansa, nimani ko‘rsatadi?"),
      ifoda="2*3/1", birlik="V", r=3,
      xatolar=[("12-2", "ikki ko‘rsatish yig‘indisi EYuK ga teng deb olish (voltmetr zanjirni o‘zgartirishini unutish)"),
               ("12*3/(1+3)", "voltmetrni ideal deb, uning qarshiligini hisobga olmaslik"),
               ("12*1/(1+3)", "R_V ni to‘g‘ri topib, R₂||R_V = 1 kΩ ni umumiy qarshilik o‘zgarmagan (4 kΩ) holda bo‘lish")],
      t2="12*(3*1.5/(3+1.5))/(1+3*1.5/(3+1.5))",
      y=Y("ε = 12 V (r = 0), R₁ = 1 kΩ, R₂ = 3 kΩ; voltmetr R₁ da 2 V ko‘rsatdi.",
          "Voltmetr R₂ ga ulangandagi ko‘rsatish U₂.",
          "Voltmetr — qarshiligi R_V bo‘lgan rezistor; ulanganda zanjirni o‘zgartiradi. Ideal voltmetr R₁ da 3 V ko‘rsatgan bo‘lardi, 2 V esa R_V cheklangan ekanini bildiradi.",
          "U₁ = εR₁R_V/(R₁R_V + R₂R_V + R₁R₂), U₂ = εR₂R_V/(R₁R_V + R₂R_V + R₁R₂) ⇒ U₂/U₁ = R₂/R₁.",
          "1-usul: R₁||R_V = x, 12x/(x + 3) = 2 ⇒ x = 0,6 kΩ ⇒ R_V = 1,5 kΩ. R₂||R_V = 1 kΩ, U₂ = 12·1/(1 + 1) = 6 V. 2-usul: maxrajlar bir xil, demak U₂ = U₁R₂/R₁ = 2·3 = 6 V.",
          "Bir voltmetr bilan ketma-ket rezistorlardagi ko‘rsatishlar nisbati qarshiliklar nisbatiga teng, ammo ularning yig‘indisi EYuK dan kichik. Natijani ideal voltmetr chegarasi (9 V) bilan solishtiring: 6 V < 9 V — mantiqan to‘g‘ri."),
      rasm=ch(svg(460, 230,
                  hman(60, 400, 180, "ε = 12 V"), L(60, 90, 60, 180), L(400, 90, 400, 180),
                  hrez(60, 230, 90, "R₁ = 1 kΩ", past=True), hrez(230, 400, 90, "R₂ = 3 kΩ", past=True),
                  tugun(90, 90), tugun(200, 90), L(90, 90, 90, 40), L(200, 90, 200, 40), hasb(90, 200, 40, "V"),
                  T(214, 34, "2 V", fs=14, anc="start", rang=U1),
                  L(260, 90, 260, 40, rang=KUL, dash="4 3"), L(370, 90, 370, 40, rang=KUL, dash="4 3"),
                  L(260, 40, 301, 40, rang=KUL, dash="4 3"), L(329, 40, 370, 40, rang=KUL, dash="4 3"),
                  dashasbob(315, 40, "V"), T(384, 34, "?", fs=16, anc="start", rang=U1, b=True),
                  tugun(260, 90), tugun(370, 90))))

# ------------------------------------------------------------------ 14 — murakkablashtirildi
B.asl(14, "murakkablashtirildi", 5, "fzi_096", ["K3", "K6", "K7"], asl_daraja=3,
      sabab="Asl savol ikki qadamli (r = ε/I_q, U = IR), 3-daraja. Yangi savolda EYuK va r noma’lum; faqat ikki rejimdagi qisqich kuchlanishlari berilgan — tok ikki marta ortadi degan tipik xatoni chetlab o‘tish kerak.",
      fizik="Asl savol to‘g‘ri edi (8 V). Yangi model: U = εR_t/(R_t + r); R_t = R va R/2.",
      mat="Javob 12 V ikki usulda: r = R/2 dan ε = U₁(1 + r/R); va ε = U₂(1 + 2r/R).",
      savol=("Tok manbaiga R rezistor ulanganda manba qisqichlaridagi kuchlanish 8 V edi. Kalit yopilib, R ga parallel ravishda "
             "yana xuddi shunday rezistor ulanganda qisqichlardagi kuchlanish 6 V bo‘ldi. Manbaning EYuK ini toping."),
      ifoda="8*6/(2*6-8)", birlik="V", r=3,
      xatolar=[("8", "manbani ideal deb, EYuK ni birinchi kuchlanishga tenglashtirish"),
               ("8+(8-6)", "zanjirdagi tok ikki marta ortadi deb olish: ε = U₁ + Ir = U₂ + 2Ir"),
               ("8*(1+2*0.5)", "r/R = 0,5 ni topib, ifodalarni almashtirish: ε = U₁(1 + 2r/R)")],
      t2="6*(1+2*0.5)",
      y=Y("Kalit ochiq: tashqi qarshilik R, U₁ = 8 V. Kalit yopiq: tashqi qarshilik R/2, U₂ = 6 V.",
          "Manbaning EYuK i ε.",
          "Qisqich kuchlanishi U = ε − Ir. Tashqi qarshilik kamayganda tok ortadi, lekin ikki marta emas — ichki qarshilik tufayli ozroq. Noma’lumlar: ε va k = r/R.",
          "U = εR_t/(R_t + r) ⇒ ε = U(1 + r/R_t).",
          "ε = 8(1 + k) = 6(1 + 2k) ⇒ 8 + 8k = 6 + 12k ⇒ k = 0,5. ε = 8·1,5 = 12 V. Tekshirish: 6·(1 + 1) = 12 V. Toklar nisbati: I₂/I₁ = (U₂/(R/2))/(U₁/R) = 12/8 = 1,5 (2 emas).",
          "Ichki qarshilikli manbada tashqi qarshilik ikki marta kamaysa, tok ikki martadan kam ortadi — buni tekshirish ε ni to‘g‘ri topishning kaliti."),
      rasm=ch(svg(470, 230,
                  hman(60, 300, 180, "ε, r"), L(60, 60, 60, 180), L(60, 60, 300, 60), vrez(300, 60, 180, "R", chap=True),
                  hkal(300, 400, 60), vrez(400, 60, 180, "R"), L(300, 180, 400, 180), tugun(300, 60), tugun(300, 180))))

# ------------------------------------------------------------------ 15 — murakkablashtirildi
B.asl(15, "murakkablashtirildi", 5, "fzi_093", ["K3", "K6", "K8"], asl_daraja=3,
      integ="Tok quvvati + to‘liq zanjir (liniya qarshiligi) + kvadrat tenglama ildizlarini fizik tanlash",
      sabab="Asl savol I = P/U, P = I²R — ikki qadam, 3-daraja. Yangi shartda iste’molchi quvvati va stansiya kuchlanishi berilgan: liniyadagi kuchlanish tushuvi tok kuchiga bog‘liq, kvadrat tenglama hosil bo‘ladi va ikki ildizdan fizik ma’nolisini tanlash kerak.",
      fizik="Asl savol to‘g‘ri edi (500 W). Yangi model: P_ist = I(U − IR_l); ikki rejimdan kichik tokli (yuqori FIK li) rejim tanlanadi.",
      mat="Javob 17,2 kW: I = (2000 − √(2000² − 4·5·10⁵))/10 ≈ 58,6 A; ikkinchi usul — iste’molchi kuchlanishi U_i = 1707 V, I = 10⁵/1707.",
      savol=("Stansiya generatori chiqishidagi kuchlanish 2 kV. Qarshiligi 5 Ω bo‘lgan liniya orqali iste’molchi 100 kW quvvat "
             "olmoqda. Iste’molchi rejimi liniya isrofi kichik bo‘ladigan qilib tanlangan. Liniyadagi quvvat isrofini toping."),
      ifoda="5*((2000-sqrt(2000**2-4*5*1e5))/10)**2/1000", birlik="kW", r=3,
      xatolar=[("5*(1e5/2000)**2/1000", "tokni I = P/U deb, liniyadagi kuchlanish tushuvini hisobga olmaslik"),
               ("5*((2000+sqrt(2000**2-4*5*1e5))/10)**2/1000", "kvadrat tenglamaning katta ildizini olish (FIK ≈ 15 % bo‘lgan rejim)"),
               ("2000**2/5/1000", "U²/R formulasini liniyaga qo‘llash — liniyadagi kuchlanish 2 kV emas")],
      t2="2000*(1e5/(2000/2+sqrt(2000**2/4-5*1e5)))/1000 - 100",
      y=Y("Stansiya kuchlanishi U = 2000 V, liniya qarshiligi R_l = 5 Ω, iste’molchi quvvati P = 100 kW.",
          "Liniyadagi isrof P_is.",
          "Liniya va iste’molchi ketma-ket: tok bir xil, stansiya kuchlanishi liniyadagi tushuv va iste’molchi kuchlanishiga bo‘linadi. Bir xil 100 kW ni ikki xil tok bilan olish mumkin; isrof kichik rejim kichik tokka mos.",
          "P = I(U − IR_l) ⇒ R_lI² − UI + P = 0; P_is = I²R_l.",
          "5I² − 2000I + 10⁵ = 0 ⇒ I = (2000 ∓ 1414)/10: I₁ ≈ 58,6 A, I₂ ≈ 341 A. Kichik tok: P_is = 5·58,6² ≈ 1,72·10⁴ W = 17,2 kW (iste’molchi kuchlanishi ≈ 1707 V, FIK ≈ 85 %). Tekshirish: 58,6·1707 ≈ 1,0·10⁵ W, 58,6·2000 − 1,0·10⁵ ≈ 17,2 kW.",
          "Taxminiy formula (P/U)²R isrofni kamaytirib ko‘rsatadi; liniyadagi tushuv sezilarli bo‘lsa, tok aniq tenglamadan topiladi. Kuchlanishni oshirish isrofni keskin kamaytiradi — elektr uzatishning asosiy g‘oyasi."),
      rasm=ch(svg(480, 220,
                  hman(70, 400, 170, "U = 2 kV (stansiya)"), L(70, 50, 70, 170), hrez(70, 260, 50, "R_l = 5 Ω (liniya)"),
                  L(260, 50, 400, 50), vrez(400, 50, 170, "iste’molchi", chap=True), T(386, 132, "100 kW", anc="end", fs=14))))

# ------------------------------------------------------------------ 16 — tahrirlandi
B.asl(16, "tahrirlandi", 4, "fzi_091", ["K1", "K3", "K7"], asl_daraja=4, t2="1/(1/(2+4)+1/(3+6))",
      sabab="Asl C variant (10 Ω — faqat diagonal rezistor) tipik xatoga asoslanmagan; o‘rniga diagonal rezistorni butun zanjirga parallel deb olish xatosi (2,65 Ω) qo‘yildi; variantlar o‘sish tartibida.",
      fizik="Model to‘g‘ri: R₁/R₂ = R₃/R₄ — ko‘prik muvozanatda, diagonal orqali tok o‘tmaydi.",
      mat=f"{TO}: 3,6 Ω; ikkinchi usul — (R₁ + R₃ ... ) emas, C va D potensiallari tengligini tekshirish: φ_C = φ_D = U/3.",
      var={"A": "2,65 Ω", "B": "3,33 Ω", "C": "3,6 Ω", "D": "15 Ω"}, kalit="C",
      y=Y("R₁ = 2 Ω, R₂ = 4 Ω (yuqori tarmoq), R₃ = 3 Ω, R₄ = 6 Ω (pastki tarmoq), diagonalda R₅ = 10 Ω.",
          "A va B orasidagi umumiy qarshilik.",
          "Ko‘prik sxemasi: agar R₁/R₂ = R₃/R₄ bo‘lsa, C va D nuqtalar potensiali teng va diagonaldan tok o‘tmaydi — uni olib tashlash mumkin.",
          "Muvozanat sharti R₁R₄ = R₂R₃; R = (R₁ + R₂)(R₃ + R₄)/(R₁ + R₂ + R₃ + R₄).",
          "2·6 = 4·3 = 12 — ko‘prik muvozanatda. R = 6·9/15 = 3,6 Ω. Tekshirish: U = 1 V da φ_C = 1·2/6 = 1/3 V, φ_D = 1·3/9 = 1/3 V (A ga nisbatan tushuv) — teng.",
          "Ko‘prikni ko‘rsangiz, avval muvozanat shartini tekshiring — bu uzun hisobni bir qatorga keltiradi."),
      xato={"A": "diagonal rezistorni butun zanjirga parallel deb olish: 3,6·10/(3,6 + 10)",
            "B": "rezistorlarni noto‘g‘ri juftlash: (R₁||R₂) + (R₃||R₄)",
            "D": "barcha to‘rt rezistorni ketma-ket qo‘shish"},
      rasm=ch(svg(480, 240,
                  qisqich(30, 120, "A", (0, -12)), L(34, 120, 60, 120), L(60, 50, 60, 190), tugun(60, 120),
                  hrez(60, 240, 50, "R₁ = 2 Ω"), hrez(240, 420, 50, "R₂ = 4 Ω"),
                  hrez(60, 240, 190, "R₃ = 3 Ω", past=True), hrez(240, 420, 190, "R₄ = 6 Ω", past=True),
                  L(420, 50, 420, 190), tugun(420, 120), L(420, 120, 446, 120), qisqich(450, 120, "B", (0, -12)),
                  vrez(240, 50, 190, "R₅ = 10 Ω"), tugun(240, 50), tugun(240, 190),
                  T(226, 72, "C", fs=14, anc="end", rang=U1), T(226, 180, "D", fs=14, anc="end", rang=U1))))

# ------------------------------------------------------------------ 17 — tahrirlandi
B.asl(17, "tahrirlandi", 5, "fzi_091", ["K3", "K7", "K8"], asl_daraja=5, t2="10+1/(1/10+1/16.1803)",
      sabab="Asl A variant (5 Ω) tipik xatodan kelib chiqmaydi; o‘rniga kvadrat tenglamani noto‘g‘ri tuzish (R_x² + RR_x − R² = 0) natijasi (6,18 Ω) qo‘yildi; variantlar kamayish tartibida.",
      fizik="Model to‘g‘ri: cheksiz zanjirga bitta bo‘g‘in qo‘shilsa kirish qarshiligi o‘zgarmaydi.",
      mat=f"{TO}: 16,2 Ω; ikkinchi usul — R_x = R + R||R_x tengligini sonli tekshirish (10 + 10·16,18/26,18 ≈ 16,18).",
      var={"A": "20 Ω", "B": "16,2 Ω", "C": "10 Ω", "D": "6,18 Ω"}, kalit="B",
      y=Y("Har bo‘g‘in: ketma-ket R = 10 Ω va parallel R = 10 Ω; bo‘g‘inlar soni cheksiz.",
          "Kirish qarshiligi R_x.",
          "Cheksiz zanjirning birinchi bo‘g‘inidan keyingi qismi yana xuddi shunday cheksiz zanjir, ya’ni uning qarshiligi ham R_x.",
          "R_x = R + R·R_x/(R + R_x) ⇒ R_x² − RR_x − R² = 0.",
          "R_x = R(1 + √5)/2 = 10·1,618 ≈ 16,2 Ω (manfiy ildiz fizik ma’noga ega emas). Tekshirish: 10 + 10·16,18/26,18 ≈ 16,18 Ω.",
          "O‘z-o‘ziga o‘xshash (cheksiz) zanjirlarda «bir bo‘g‘in qo‘shsak, hech narsa o‘zgarmaydi» tenglamasini tuzing; natija R < R_x < 2R oralig‘ida bo‘lishi kerak."),
      xato={"A": "faqat birinchi bo‘g‘inni olish: R + R",
            "C": "cheksiz ko‘p parallel rezistorlar qarshiligini nol deb, faqat birinchi ketma-ket R ni qoldirish",
            "D": "tenglamani R_x² + RR_x − R² = 0 ko‘rinishida noto‘g‘ri tuzish: R(√5 − 1)/2"},
      rasm=ch(svg(480, 200,
                  qisqich(30, 50), qisqich(30, 150), L(34, 150, 360, 150),
                  hrez(34, 130, 50, "R"), hrez(130, 230, 50, "R"), hrez(230, 330, 50, "R"), L(330, 50, 360, 50),
                  vrez(130, 50, 150, "R"), vrez(230, 50, 150, "R"), vrez(330, 50, 150, "R"),
                  *[tugun(x, y) for x in (130, 230, 330) for y in (50, 150)],
                  T(390, 105, "…", fs=24), T(420, 30, "R = 10 Ω", fs=14), T(30, 108, "kirish", fs=13))))

# ------------------------------------------------------------------ 18 — murakkablashtirildi
B.asl(18, "murakkablashtirildi", 5, "fzi_093", ["K3", "K6", "K8"], asl_daraja=2,
      integ="Tok ishi va quvvati + manbalarni qarama-qarshi ulash (fzi_097) + energiya saqlanishi",
      sabab="Asl savol U = ε + Ir, 2-daraja. Yangi savol zaryadlash jarayonining energetik balansini so‘raydi: manba energiyasining qaysi qismi kimyoviy energiyaga, qaysi qismi issiqlikka aylanishini ajratish kerak.",
      fizik="Asl savol to‘g‘ri edi (13 V). Yangi model: I = (ε₁ − ε₂)/(r₁ + r₂); kimyoviy energiyaga aylanish quvvati ε₂I, zaryadlovchi quvvati ε₁I.",
      mat="Javob 80 % ikki usulda: η = ε₂/ε₁ va η = 1 − I²(r₁ + r₂)/(ε₁I) = 1 − 4·1,5/30.",
      savol=("EYuK i 15 V, ichki qarshiligi 1 Ω bo‘lgan zaryadlovchi qurilma EYuK i 12 V, ichki qarshiligi 0,5 Ω bo‘lgan "
             "akkumulyatorga bir xil qutblari bilan ulangan. Zaryadlovchi qurilma sarflagan energiyaning necha foizi "
             "akkumulyatorda kimyoviy energiya sifatida to‘planadi?"),
      ifoda="12/15*100", birlik="%", r=3,
      xatolar=[("(12+2*0.5)/15*100", "akkumulyator qisqichlaridagi quvvatni (U = 13 V) to‘liq to‘planadi deb olish"),
               ("12/(12+2*0.5)*100", "faqat akkumulyator ichidagi isrofni hisobga olib, zaryadlovchi ichidagi isrofni unutish"),
               ("(1-12/15)*100", "issiqlikka aylangan ulushni javob deb olish")],
      t2="(1-((15-12)/1.5)**2*1.5/(15*(15-12)/1.5))*100",
      y=Y("ε₁ = 15 V, r₁ = 1 Ω (zaryadlovchi); ε₂ = 12 V, r₂ = 0,5 Ω (akkumulyator); bir xil qutblar tutashtirilgan.",
          "Kimyoviy energiyaga aylangan ulush η.",
          "EYuK lar qarama-qarshi yo‘nalgan, tok katta EYuK li manbadan chiqib, akkumulyator ichidan uning EYuK iga qarshi o‘tadi. Zaryadlovchining ε₁I quvvati ikki qismga bo‘linadi: ε₂I — kimyoviy energiya, I²(r₁ + r₂) — issiqlik.",
          "I = (ε₁ − ε₂)/(r₁ + r₂); η = ε₂I/(ε₁I) = ε₂/ε₁.",
          "I = 3/1,5 = 2 A. Zaryadlovchi quvvati 15·2 = 30 W; kimyoviy energiyaga 12·2 = 24 W; issiqlik 4·1,5 = 6 W. η = 24/30 = 80 %. Tekshirish: 24 + 6 = 30 W.",
          "Energetik balans tuzing: manbalarning εI quvvatlari ishoralari bilan yig‘indisi barcha rezistorlardagi I²R ga teng. Akkumulyator qisqichlaridagi kuchlanish (13 V) bilan EYuK ini (12 V) farqlang."),
      rasm=ch(svg(460, 220,
                  hman(80, 360, 50, "zaryadlovchi: ε₁ = 15 V, r₁ = 1 Ω", past=False),
                  hman(80, 360, 170, "akkumulyator: ε₂ = 12 V, r₂ = 0,5 Ω"),
                  L(80, 50, 80, 170), L(360, 50, 360, 170),
                  T(208, 78, "+", fs=14, rang=U1), T(208, 160, "+", fs=14, rang=U1))))

# ------------------------------------------------------------------ 19 — murakkablashtirildi
B.asl(19, "murakkablashtirildi", 5, "fzi_093", ["K1", "K6", "K8"], asl_daraja=2,
      integ="FIK + foydali quvvat (fzi_096)",
      sabab="Asl savol η = R/(R + r) ga son qo‘yish, 2-daraja. Yangi savolda FIK dan R/r nisbati tiklanadi va foydali quvvatning o‘zgarishi tahlil qilinadi: «kuchlanish o‘zgarmas» yoki «tok o‘zgarmas» degan sodda taxminlar noto‘g‘ri natija beradi.",
      fizik="Asl savol to‘g‘ri edi (75 %). Yangi model: η = 0,75 ⇒ R = 3r; parallel ulangandan keyin R/2 = 1,5r; P = ε²R/(R + r)².",
      mat="Javob 1,28 ikki usulda: (1,5/2,5²)/(3/4²) va U, I orqali: (0,6ε)²/(1,5r) : (0,75ε)²/(3r).",
      savol=("Manbaga R rezistor ulanganda manbaning FIK i 75 % edi. Kalit yopilib, R ga parallel ravishda yana xuddi shunday "
             "rezistor ulandi. Tashqi zanjirdagi foydali quvvat necha marta o‘zgaradi?"),
      ifoda="(1.5/2.5**2)/(3/4**2)", birlik="marta", r=3,
      xatolar=[("2", "manba qisqichlaridagi kuchlanishni o‘zgarmas deb, P = U²/R dan foydalanish"),
               ("0.5", "zanjirdagi tokni o‘zgarmas deb, P = I²R dan foydalanish"),
               ("0.6/0.75", "quvvatlar nisbatini FIK lar nisbati (60 % : 75 %) deb olish")],
      t2="((0.6)**2/1.5)/((0.75)**2/3)",
      y=Y("Kalit ochiq: η₁ = 75 %; kalit yopiq: tashqi qarshilik R/2.",
          "Foydali quvvatlar nisbati P₂/P₁.",
          "FIK η = R_t/(R_t + r) tashqi va ichki qarshiliklar nisbatini beradi. Foydali quvvat P = ε²R_t/(R_t + r)² — R_t = r da maksimal; R_t r ga yaqinlashsa quvvat ortadi.",
          "η = R/(R + r) ⇒ R = 3r; P = ε²R_t/(R_t + r)².",
          "P₁ = ε²·3r/(4r)² = 0,1875ε²/r. P₂ = ε²·1,5r/(2,5r)² = 0,24ε²/r. P₂/P₁ = 1,28 — quvvat 1,28 marta ortadi (FIK esa 60 % gacha kamayadi).",
          "Quvvat va FIK qarama-qarshi o‘zgaradi: tashqi qarshilik r ga yaqinlashganda quvvat ortadi, FIK esa kamayadi. Natijani chegaraviy holatlar bilan tekshiring: r = 0 bo‘lsa javob 2, r → ∞ bo‘lsa 0,5 bo‘lardi."),
      rasm=ch(svg(470, 230,
                  hman(60, 300, 180, "ε, r"), L(60, 60, 60, 180), L(60, 60, 300, 60), vrez(300, 60, 180, "R", chap=True),
                  hkal(300, 400, 60), vrez(400, 60, 180, "R"), L(300, 180, 400, 180), tugun(300, 60), tugun(300, 180),
                  T(170, 30, "K ochiq: η = 75 %", fs=14, rang=U1))))

# ------------------------------------------------------------------ 20 — murakkablashtirildi
B.asl(20, "murakkablashtirildi", 4, "fzi_090", ["K3", "K6", "K2"], asl_daraja=3,
      integ="Qarshilik va solishtirma qarshilik + tok quvvati (fzi_093)",
      sabab="Asl savol ikki formula (R = U²/P, l = RS/ρ), 3-daraja; A (3,93 m) va B (11 m) variantlari asoslanmagan. Yangi savolda uzunlik oraliq natija bo‘ladi va spiral qisqartirilganda quvvat qanday o‘zgarishi so‘raladi (P ∝ 1/l).",
      fizik="Asl savol to‘g‘ri edi (8,64 m). Yangi model: U o‘zgarmas, R ∝ l ⇒ P′ = P·l/(l − Δl).",
      mat="Javob 1131 W ikki usulda: l = 8,64 m, P′ = 1000·8,64/7,64; va R′ = 48,4·7,64/8,64 = 42,8 Ω, P′ = 220²/42,8.",
      savol=("220 V tarmoqda 1 kW quvvat beradigan isitgich spirali diametri 0,5 mm bo‘lgan nixrom simdan yasalgan "
             "(ρ = 1,1·10⁻⁶ Ω·m). Spiral kuyib, uzilgan joyi atrofidagi 1 m qismi olib tashlandi va uchlari qayta ulandi. "
             "Isitgichning yangi quvvatini toping."),
      ifoda="1000*(220**2/1000*pi*(0.25e-3)**2/1.1e-6)/(220**2/1000*pi*(0.25e-3)**2/1.1e-6-1)", birlik="W", r=3,
      xatolar=[("1000*(1-1/(220**2/1000*pi*(0.25e-3)**2/1.1e-6))", "quvvatni sim uzunligiga to‘g‘ri proporsional deb, kamayadi deb hisoblash"),
               ("1000", "qarshilik o‘zgarishini e’tiborsiz qoldirish"),
               ("1000*((220**2/1000*pi*(0.25e-3)**2/1.1e-6)/(220**2/1000*pi*(0.25e-3)**2/1.1e-6-1))**2", "quvvatni uzunlik kvadratiga teskari proporsional deb olish")],
      t2="220**2/(48.4*(1-1/(48.4*pi*(0.5e-3)**2/4/1.1e-6)))",
      y=Y("U = 220 V, P = 1 kW, d = 0,5 mm, ρ = 1,1·10⁻⁶ Ω·m; olib tashlangan qism Δl = 1 m.",
          "Qisqartirilgan spiral quvvati P′.",
          "Tarmoq kuchlanishi o‘zgarmas, shuning uchun P = U²/R; sim qarshiligi uning uzunligiga proporsional. Qancha qismi olib tashlanganini bilish uchun avval to‘liq uzunlik topiladi.",
          "R = U²/P; S = πd²/4; l = RS/ρ; P′ = P·l/(l − Δl).",
          "R = 220²/1000 = 48,4 Ω; S = π·(0,5·10⁻³)²/4 ≈ 1,96·10⁻⁷ m²; l = 48,4·1,96·10⁻⁷/1,1·10⁻⁶ ≈ 8,64 m. P′ = 1000·8,64/7,64 ≈ 1 131 W (≈ 13 % ga ortadi).",
          "Qisqartirilgan spiral kuchliroq qiziydi va tezroq kuyadi: qarshilik kamayishi bilan o‘zgarmas kuchlanishda tok va quvvat ortadi."),
      rasm=ch(svg(460, 210,
                  L(60, 60, 60, 160), L(400, 60, 400, 160), L(60, 60, 100, 60), prujina(100, 60, 340, 60, n=16, a=10),
                  L(340, 60, 400, 60), hman(60, 400, 160, "U = 220 V"),
                  L(290, 40, 290, 82, rang=KUL, dash="4 3"), L(340, 40, 340, 82, rang=KUL, dash="4 3"),
                  T(315, 30, "1 m", fs=14, rang=U1), T(190, 30, "nixrom, d = 0,5 mm", fs=14))))

# ------------------------------------------------------------------ 21 — murakkablashtirildi (tajriba)
B.asl(21, "murakkablashtirildi", 5, "fzi_092", ["K5", "K3", "K7", "K8"], asl_daraja=3,
      integ="Ampermetr–voltmetr usuli: asboblarning ulanish xatosi; to‘liq zanjir (fzi_091)",
      sabab="Asl savol bitta sxemada R = U/I − R_A, 3-daraja; B (4 Ω) varianti asoslanmagan. Yangi savol ikki sxema natijalarini birlashtirib, asboblarning noma’lum qarshiliklarini chetlab o‘tishni talab qiladi — haqiqiy tajriba vaziyati.",
      fizik="Asl savol to‘g‘ri edi (4,5 Ω). Yangi model: ideal manba U₀; a) sxemada U₀/I₁ = R + R_A; b) sxemada ampermetrdagi tushuv U₀ − U₂ = I₂R_A.",
      mat="Javob 6 Ω ikki usulda: R_A = (35 − 28)/7 = 1 Ω, R = 35/5 − 1; va R_V = 12 Ω topilib, b) sxema qayta hisoblandi: 35/(1 + 6·12/18) = 7 A.",
      savol=("Ichki qarshiligi hisobga olinmaydigan manbaga ulangan rezistor qarshiligi ikki sxemada o‘lchandi. a) sxemada voltmetr "
             "ampermetr va rezistorga birgalikda ulangan: 35 V va 5 A. b) sxemada voltmetr faqat rezistorga ulangan: 28 V va 7 A. "
             "Asboblar ideal emas. Rezistorning haqiqiy qarshiligini toping."),
      ifoda="35/5-(35-28)/7", birlik="Ω", r=3,
      xatolar=[("28/7", "b) sxema natijasini (U₂/I₂) to‘g‘ridan to‘g‘ri olish — voltmetr toki ham ampermetrdan o‘tadi"),
               ("(35/5+28/7)/2", "ikki o‘lchash natijasining o‘rtachasini olish"),
               ("35/5", "a) sxema natijasini olish — ampermetr qarshiligi qo‘shilib ketgan")],
      t2="35/5 - 35*(1-28/35)/7",
      y=Y("Manba ideal, kuchlanishi U₀. a) U₁ = 35 V, I₁ = 5 A (voltmetr ampermetr + rezistorga); b) U₂ = 28 V, I₂ = 7 A (voltmetr faqat rezistorga).",
          "Rezistorning haqiqiy qarshiligi R.",
          "a) sxemada voltmetr manba qisqichlariga ulangan: U₁ = U₀, ampermetr esa faqat rezistor tokini o‘lchaydi. b) sxemada ampermetr umumiy tokni o‘lchaydi va undagi kuchlanish U₀ − U₂ ga teng — bundan ampermetr qarshiligi topiladi.",
          "a): U₀ = I₁(R + R_A); b): U₀ − U₂ = I₂R_A.",
          "U₀ = 35 V. R_A = (35 − 28)/7 = 1 Ω. R = 35/5 − 1 = 6 Ω. Tekshirish: b) da R||R_V = 28/7 = 4 Ω ⇒ R_V = 12 Ω; tok 35/(1 + 4) = 7 A ✓.",
          "Ampermetr–voltmetr usulida bitta sxema doim sistematik xato beradi (U/I katta yoki kichik chiqadi). Ikki sxema natijalari va manba haqidagi ma’lumot birgalikda asboblar qarshiligini topishga imkon beradi."),
      rasm=ch(svg(520, 230,
                  T(22, 22, "a)", fs=15, b=True), L(40, 70, 40, 180), L(220, 70, 220, 180), hman(40, 220, 180, "U₀"),
                  L(40, 70, 70, 70), asbob(84, 70, "A"), L(98, 70, 120, 70), hrez(120, 220, 70, "R", past=True),
                  tugun(55, 70), tugun(220, 70), L(55, 70, 55, 30), L(220, 70, 220, 30), hasb(55, 220, 30, "V"),
                  T(292, 22, "b)", fs=15, b=True), L(310, 70, 310, 180), L(490, 70, 490, 180), hman(310, 490, 180, "U₀"),
                  L(310, 70, 340, 70), asbob(354, 70, "A"), L(368, 70, 390, 70), hrez(390, 490, 70, "R", past=True),
                  tugun(400, 70), tugun(490, 70), L(400, 70, 400, 30), L(490, 70, 490, 30), hasb(400, 490, 30, "V"))))

# ------------------------------------------------------------------ 22 — murakkablashtirildi (grafik)
B.asl(22, "murakkablashtirildi", 5, "fzi_096", ["K4", "K6", "K8"], asl_daraja=3,
      integ="U(I) grafigi + foydali quvvat va FIK (fzi_093)",
      sabab="Asl savol grafikdan ε, r ni olib P_max = ε²/4r ni hisoblash, 3-daraja; B (36 W) varianti asoslanmagan. Yangi savolda berilgan quvvatga ikki tashqi qarshilik mos keladi va FIK sharti bilan to‘g‘risini tanlash kerak.",
      fizik="Asl savol to‘g‘ri edi (12 W). Yangi model: P = ε²R/(R + r)² = 9 W ⇒ R² − 10R + 9 = 0 ⇒ R = 1 Ω yoki 9 Ω; FIK kattasi — R = 9 Ω (75 %).",
      mat="Javob 9 Ω ikki usulda: kvadrat tenglama va tekshirish I = 12/12 = 1 A, P = 1²·9 = 9 W.",
      savol=("Tok manbai qisqichlaridagi kuchlanishning tok kuchiga bog‘liqlik grafigi berilgan. Shu manbaga qanday tashqi "
             "qarshilik ulansa, unda 9 W quvvat ajraladi va bunda manbaning FIK i eng katta bo‘ladi?"),
      ifoda="(10+sqrt(100-36))/2", birlik="Ω", r=3,
      xatolar=[("(10-sqrt(100-36))/2", "kvadrat tenglamaning kichik ildizi — bu holda FIK atigi 25 %"),
               ("12/4", "eng katta quvvat sharti R = r ni qo‘llash (bunda P = 12 W)"),
               ("12**2/9", "ichki qarshilikni unutib, P = ε²/R formulasini qo‘llash")],
      t2="3**2/((10-sqrt(64))/2)",
      y=Y("Grafikdan: I = 0 da U = ε = 12 V; U = 0 da I_q = 4 A. Kerakli quvvat P = 9 W.",
          "Tashqi qarshilik R (FIK katta bo‘lgan holat).",
          "U(I) grafigi — to‘liq zanjir uchun Om qonuni U = ε − Ir: kesishish nuqtalari EYuK va qisqa tutashuv tokini beradi. Eng katta quvvatdan (12 W) kichik har bir quvvatga ikki xil R mos keladi.",
          "r = ε/I_q; P = ε²R/(R + r)²; η = R/(R + r).",
          "r = 12/4 = 3 Ω. 9 = 144R/(R + 3)² ⇒ R² − 10R + 9 = 0 ⇒ R = 1 Ω (η = 25 %) yoki R = 9 Ω (η = 75 %). FIK katta — R = 9 Ω. Tekshirish: I = 12/12 = 1 A, U = 9 V (grafikda (1; 9) nuqta), P = 9 W.",
          "Quvvat egri chizig‘i R = r atrofida «tepalik» hosil qiladi; berilgan quvvat ikki rejimda olinadi — amalda FIK yuqori bo‘lgan katta qarshilikli rejim tanlanadi."))

# ------------------------------------------------------------------ 23 — murakkablashtirildi
B.asl(23, "murakkablashtirildi", 5, "fzi_095", ["K3", "K6", "K7"], asl_daraja=2,
      integ="Lampalarni ulash + tok quvvati (fzi_093) + Viyet teoremasi",
      sabab="Asl savol bir xil lampalar uchun 4 marta nisbat, 2-daraja. Yangi savolda lampalar har xil: ketma-ket va parallel quvvatlardan nominal quvvatlarni tiklash kerak (yig‘indi va ko‘paytma → kvadrat tenglama).",
      fizik="Asl savol to‘g‘ri edi (160 W). Yangi model: shu tarmoqda P_par = P₁ + P₂, P_ket = P₁P₂/(P₁ + P₂).",
      mat="Javob 50 W ikki usulda: Viyet (P₁ + P₂ = 250, P₁P₂ = 10 000) va tekshirish 200·50/250 = 40 W.",
      savol=("Ikki lampa ketma-ket ulanib, o‘zgarmas kuchlanishli tarmoqqa ulanganda jami 40 W, parallel ulanib shu tarmoqqa "
             "ulanganda esa jami 250 W quvvat iste’mol qiladi. Qarshiliklar o‘zgarmas. Kichik quvvatli lampa shu tarmoqqa "
             "yolg‘iz ulanganda qancha quvvat iste’mol qiladi?"),
      ifoda="(250-sqrt(250**2-4*40*250))/2", birlik="W", r=3,
      xatolar=[("250/2", "lampalarni bir xil deb, parallel quvvatni teng bo‘lish"),
               ("(250+sqrt(250**2-4*40*250))/2", "kvadrat tenglamaning katta ildizi — katta quvvatli lampa"),
               ("250-40", "parallel va ketma-ket quvvatlar ayirmasini olish")],
      t2="1/(1/40 - 1/200)",
      y=Y("Shu tarmoqda: ketma-ket ulanganda P_k = 40 W, parallel ulanganda P_p = 250 W.",
          "Kichik lampaning shu tarmoqdagi quvvati P₂.",
          "Lampalar o‘zgarmas qarshiliklar; P = U²/R. Parallel ulanishda quvvatlar qo‘shiladi, ketma-ket ulanishda esa qarshiliklar qo‘shiladi, ya’ni 1/P lar qo‘shiladi.",
          "P_p = P₁ + P₂; 1/P_k = 1/P₁ + 1/P₂ ⇒ P₁P₂ = P_k·P_p.",
          "P₁ + P₂ = 250, P₁P₂ = 40·250 = 10 000 ⇒ x² − 250x + 10 000 = 0 ⇒ x = (250 ± 150)/2: 200 W va 50 W. Kichigi 50 W. Tekshirish: 200·50/250 = 40 W ✓.",
          "Quvvatlar uchun ketma-ket ulash «parallel qarshiliklar» formulasiga o‘xshaydi — bu o‘xshashlik ko‘p masalani bir qatorga keltiradi."),
      rasm=ch(svg(500, 220,
                  T(130, 22, "ketma-ket: 40 W", fs=14, rang=U1), L(40, 60, 40, 170), L(220, 60, 220, 170),
                  L(40, 60, 82, 60), lampa(95, 60), L(108, 60, 152, 60), lampa(165, 60), L(178, 60, 220, 60),
                  T(95, 90, "L₁", fs=14), T(165, 90, "L₂", fs=14), hman(40, 220, 170, "U"),
                  T(380, 22, "parallel: 250 W", fs=14, rang=U1), L(290, 60, 290, 170), L(470, 60, 470, 170),
                  L(290, 60, 367, 60), lampa(380, 60), L(393, 60, 470, 60), L(330, 60, 330, 110), L(430, 60, 430, 110),
                  L(330, 110, 367, 110), lampa(380, 110), L(393, 110, 430, 110), tugun(330, 60), tugun(430, 60),
                  T(380, 42, "L₁", fs=14), T(380, 140, "L₂", fs=14), hman(290, 470, 170, "U"))))

# ------------------------------------------------------------------ 24 — murakkablashtirildi
B.asl(24, "murakkablashtirildi", 4, "fzi_091", ["K1", "K5", "K8"], asl_daraja=2,
      integ="Aralash ulanish + o‘lchov asbobini noto‘g‘ri ulash (fzi_092)",
      sabab="Asl savol aralash ulanishda tok taqsimoti, 2–3-daraja; C (1 A) varianti asoslanmagan. Yangi savol amaliy xato vaziyatini tahlil qiladi: ideal ampermetr parallel ulansa, u tarmoqlanishni qisqa tutashtiradi.",
      fizik="Asl savol to‘g‘ri edi (1,33 A). Yangi model: ideal ampermetr qarshiligi nol — R₂ va R₃ dagi kuchlanish nolga tushadi, butun tok ampermetrdan o‘tadi.",
      mat="Javob 3 A ikki usulda: I = ε/R₁ va R₂||R₃||0 = 0 ekanini tekshirish.",
      savol=("12 V li manbaga (ichki qarshiligi hisobga olinmaydi) R₁ = 4 Ω li rezistor va unga ketma-ket ulangan parallel ikki "
             "rezistor R₂ = 6 Ω va R₃ = 3 Ω ulangan. R₃ dagi tokni o‘lchamoqchi bo‘lgan o‘quvchi ideal ampermetrni xato bilan "
             "R₃ ga parallel ulab qo‘ydi. Ampermetr nimani ko‘rsatadi?"),
      ifoda="12/4", birlik="A", r=3,
      xatolar=[("12/(4+2)*2/3", "ampermetr R₃ dagi asl tokni ko‘rsatadi deb o‘ylash (1,33 A)"),
               ("12/(4+2)", "ampermetr ulanishi zanjirni o‘zgartirmaydi deb, oldingi umumiy tokni olish"),
               ("12/3", "ampermetr R₃ bilan bir xil kuchlanishda deb, I = ε/R₃ ni hisoblash")],
      t2="12/(4+0)",
      y=Y("ε = 12 V (r = 0), R₁ = 4 Ω, R₂ = 6 Ω || R₃ = 3 Ω; ideal ampermetr (R_A = 0) R₃ ga parallel.",
          "Ampermetr ko‘rsatishi.",
          "Qarshiligi nol bo‘lgan ampermetr parallel ulansa, R₃ (va u bilan parallel R₂) uchlarini qisqa tutashtiradi: ular orasidagi kuchlanish nolga tushadi, ulardan tok o‘tmaydi.",
          "R₂||R₃||R_A = 0 ⇒ R_um = R₁; I = ε/R₁.",
          "I = 12/4 = 3 A — butun tok ampermetrdan o‘tadi; R₂ va R₃ dan tok o‘tmaydi. To‘g‘ri ulanganda esa R₃ dan 1,33 A o‘tgan bo‘lardi.",
          "Ampermetr doim ketma-ket ulanadi; parallel ulangan ampermetr — qisqa tutashuv. Real (kichik qarshilikli) ampermetrda ham natija deyarli shunday bo‘ladi va asbob kuyishi mumkin."),
      rasm=ch(svg(480, 230,
                  vman(60, 50, 180, "ε = 12 V"), hrez(60, 200, 50, "R₁ = 4 Ω"), L(200, 50, 450, 50), L(60, 180, 450, 180),
                  vrez(240, 50, 180, "R₂ = 6 Ω"), vrez(340, 50, 180, "R₃ = 3 Ω"), vasb(450, 50, 180, "A"),
                  *[tugun(x, y) for x in (240, 340) for y in (50, 180)])))

# ------------------------------------------------------------------ 25 — murakkablashtirildi
B.asl(25, "murakkablashtirildi", 5, "fzi_094", ["K3", "K6", "K7", "K8"], asl_daraja=3,
      integ="Joul–Lens qonuni + issiqlik miqdori (fzi_041) + issiqlik isrofi",
      sabab="Asl savol Q = cmΔT va t = Q/(ηP), 3-daraja. Yangi savolda FIK berilmagan: ikki kuchlanishdagi qaynash vaqtlaridan isrof quvvatini chiqarib tashlab, spiral qarshiligini topish kerak.",
      fizik="Asl savol to‘g‘ri edi (7,47 min). Yangi model: (U²/R − P_is)t = Q, P_is ikkala tajribada bir xil (bir xil temperatura oralig‘i).",
      mat="Javob 31,5 Ω ikki usulda: R = (U₁² − U₂²)/(Q/t₁ − Q/t₂) va P_is = 336,5 W ni ikkala tenglamaga qo‘yib tekshirish.",
      savol=("Elektr choynak 220 V da 1,5 l suvni 20 °C dan qaynaguncha 7 minutda, 200 V da esa 9 minutda isitadi. Issiqlik "
             "isrofi quvvati ikkala holatda bir xil deb hisoblansin, c = 4200 J/(kg·K). Choynak spiralining qarshiligini toping."),
      ifoda="(220**2-200**2)/(1.5*4200*80/420-1.5*4200*80/540)", birlik="Ω", r=3,
      xatolar=[("220**2/(1.5*4200*80/420)", "isrofni hisobga olmay, faqat 220 V dagi tajribadan R ni topish"),
               ("200**2/(1.5*4200*80/540)", "isrofni hisobga olmay, faqat 200 V dagi tajribadan R ni topish"),
               ("(220**2-200**2)/(1.5*4200*80/7-1.5*4200*80/9)", "vaqtni sekundga o‘tkazmaslik (minutda qoldirish)")],
      t2="(220**2-200**2)*420*540/(1.5*4200*80*(540-420))",
      y=Y("m = 1,5 kg, ΔT = 80 K, c = 4200 J/(kg·K); U₁ = 220 V, t₁ = 420 s; U₂ = 200 V, t₂ = 540 s; isrof quvvati P_is bir xil.",
          "Spiral qarshiligi R.",
          "Spiral quvvatining bir qismi suvni isitadi, qolgani atrofga isrof bo‘ladi. Ikki tajribada suv bir xil temperatura oralig‘ida isiydi, shuning uchun isrof quvvatini teng deb olish mumkin. Ikki tenglamadan P_is chiqarib tashlanadi.",
          "Q = cmΔT; (U₁²/R − P_is)t₁ = Q; (U₂²/R − P_is)t₂ = Q.",
          "Q = 1,5·4200·80 = 504 000 J. U₁²/R − P_is = 504 000/420 = 1 200 W; U₂²/R − P_is = 504 000/540 ≈ 933,3 W. Ayirsak: (48 400 − 40 000)/R = 266,7 ⇒ R = 31,5 Ω. Tekshirish: P_is = 48 400/31,5 − 1 200 ≈ 336,5 W; 200 V da 1 269,8 − 336,5 ≈ 933,3 W ✓.",
          "Noma’lum isrofni yo‘qotish uchun ikki tajriba natijalarini ayiring — bu laboratoriyada FIK ni bilmasdan qurilma parametrini aniqlashning standart usuli."),
      rasm=ch(svg(600, 230,
                  idish(80, 60, 170, 150, suv_h=120), prujina(100, 180, 230, 180, n=10, a=8),
                  L(100, 180, 100, 30), L(100, 30, 380, 30), L(230, 180, 380, 180),
                  vman(380, 30, 180, "U"), T(165, 110, "1,5 l, 20 °C", fs=14),
                  T(445, 60, "220 V — 7 min", fs=14, anc="start"), T(445, 85, "200 V — 9 min", fs=14, anc="start"))))

# ------------------------------------------------------------------ 26 — murakkablashtirildi
B.asl(26, "murakkablashtirildi", 4, "fzi_096", ["K3", "K6", "K2"], asl_daraja=3,
      integ="To‘liq zanjir uchun Om qonuni + parallel ulash (fzi_091)",
      sabab="Asl savol ikki tenglamadan ε ni topish, 3-daraja; C (14 V) varianti asoslanmagan. Yangi savolda topilgan ε va r keyingi — parallel ulanish holatida ishlatiladi; ichki qarshilikni unutish har bosqichda boshqa xato beradi.",
      fizik="Asl savol to‘g‘ri edi (12 V). Yangi model: ε = 12 V, r = 1 Ω; parallel 2 Ω || 5 Ω = 10/7 Ω.",
      mat="Javob 1,41 A ikki usulda: I = ε/(R_p + r), U = IR_p, I₅ = U/5; va tugun potensiali φ = (12/1)/(1 + 1/2 + 1/5) = 7,06 V.",
      savol=("Manbaga 2 Ω li rezistor ulanganda zanjirda 4 A, 5 Ω li rezistor ulanganda 2 A tok o‘tdi. Shu ikki rezistor parallel "
             "ulanib, manbaga ulansa, 5 Ω li rezistordan qanday tok o‘tadi?"),
      ifoda="(12/(1+10/7))*(10/7)/5", birlik="A", r=3,
      xatolar=[("4*2/5", "ichki qarshilikni unutib, EYuK ni 8 V (4 A·2 Ω) deb olish"),
               ("2*5/5", "ichki qarshilikni unutib, EYuK ni 10 V (2 A·5 Ω) deb olish"),
               ("12/5", "ε = 12 V ni to‘g‘ri topib, parallel ulanishda ichki qarshilikni unutish")],
      t2="(12/1)/(1+1/2+1/5)/5",
      y=Y("R₁ = 2 Ω da I₁ = 4 A; R₂ = 5 Ω da I₂ = 2 A; so‘ng R₁ va R₂ parallel ulanadi.",
          "5 Ω li rezistordagi tok I₅.",
          "Ikki tajriba manbaning ikki noma’lum parametrini (ε, r) beradi. So‘ng parallel tarmoqlanish tashqi qarshilik sifatida qaraladi, tarmoqlanish kuchlanishi esa ichki tushuv hisobiga ε dan kichik.",
          "ε = I₁(R₁ + r) = I₂(R₂ + r); R_p = R₁R₂/(R₁ + R₂); I = ε/(R_p + r); I₅ = IR_p/R₂.",
          "4(2 + r) = 2(5 + r) ⇒ r = 1 Ω, ε = 12 V. R_p = 10/7 ≈ 1,43 Ω; I = 12/2,43 ≈ 4,94 A; U = 4,94·1,43 ≈ 7,06 V; I₅ = 7,06/5 ≈ 1,41 A. Tekshirish: tugun potensiali 12/(1 + 0,5 + 0,2) ≈ 7,06 V.",
          "Manba parametrlarini topgach, har yangi ulanishda tarmoqlanish kuchlanishini qayta hisoblang — u o‘zgarmas emas."),
      rasm=ch(svg(440, 220,
                  vman(60, 50, 180, "ε, r"), L(60, 50, 340, 50), L(60, 180, 340, 180),
                  vrez(220, 50, 180, "2 Ω"), vrez(340, 50, 180, "5 Ω"), tugun(220, 50), tugun(220, 180))))

# ------------------------------------------------------------------ 27
B.asl(27, "saqlandi", 4, "fzi_097", ["K1", "K3", "K8"], asl_daraja=4, t2="12-(12-4)/(6+2)*(6+1)",
      integ="Manbalarni qarama-qarshi ulash + to‘liq zanjir uchun Om qonuni (fzi_096)",
      fizik="Model to‘g‘ri: EYuK lar qarama-qarshi, tok kichik manba ichida uning EYuK iga qarshi o‘tadi (zaryadlanish).",
      mat=f"{TO}: 5 V; ikkinchi usul — tashqi zanjir bo‘ylab: U₂ = ε₁ − I(r₁ + R) = 12 − 7 = 5 V.",
      y=Y("ε₁ = 12 V, ε₂ = 4 V, r₁ = r₂ = 1 Ω, R = 6 Ω; manbalar bir xil qutblari bilan (qarama-qarshi) ketma-ket.",
          "Kichik manba qisqichlaridagi kuchlanish U₂.",
          "Qarama-qarshi yo‘nalgan EYuK lar ayiriladi. Tok katta manbadan chiqib, kichik manba ichidan uning EYuK iga qarshi o‘tadi, shuning uchun kichik manba qisqichlaridagi kuchlanish uning EYuK idan katta.",
          "I = (ε₁ − ε₂)/(R + r₁ + r₂); U₂ = ε₂ + Ir₂.",
          "I = 8/8 = 1 A; U₂ = 4 + 1·1 = 5 V. Tekshirish: zanjirning qolgan qismi bo‘ylab U₂ = ε₁ − I(r₁ + R) = 12 − 7 = 5 V.",
          "Qisqich kuchlanishini zanjirning ikki xil yo‘li bo‘ylab hisoblash — ishoralarni tekshirishning eng ishonchli usuli."),
      xato={"B": "tok yo‘nalishini noto‘g‘ri olish: U₂ = ε₂ − Ir₂",
            "C": "qisqich kuchlanishini EYuK ga teng deb olish",
            "D": "EYuK lar ayirmasini qisqich kuchlanishi deb olish"},
      rasm=ch(svg(440, 220,
                  hman(60, 210, 50, "ε₁ = 12 V, r₁ = 1 Ω", past=False, musbat_chap=False),
                  hman(210, 380, 50, "ε₂ = 4 V, r₂ = 1 Ω", past=False, musbat_chap=True),
                  L(60, 50, 60, 170), L(380, 50, 380, 170), hrez(60, 380, 170, "R = 6 Ω", past=True))))

# ------------------------------------------------------------------ 28 — murakkablashtirildi (grafik)
B.asl(28, "murakkablashtirildi", 5, "fzi_090", ["K4", "K3", "K7", "K8"], asl_daraja=2,
      integ="Nochiziqli element (lampa)ning volt-amper xarakteristikasi + ketma-ket ulash (fzi_091)",
      sabab="Asl savol ikki to‘g‘ri chiziqdan R ni o‘qib, parallel tokni topish, 2-daraja; B (2 A) va C (12 A) variantlari asoslanmagan. Yangi grafikda lampa nochiziqli: uni bitta o‘zgarmas qarshilik bilan almashtirib bo‘lmaydi, javob grafik usulda (kuchlanishlar yig‘indisi) topiladi.",
      fizik="Asl savol to‘g‘ri edi (6 A). Yangi model: ketma-ket ulanishda I bir xil, U_L(I) + U_R(I) = 8 V; grafikda I = 1 A da U_L = 4 V, U_R = 4 V.",
      mat="Javob 1 A ikki usulda: grafikdan nuqta (4 V; 1 A) va «yuk chizig‘i» I = (8 − U)/4 ning lampa egri chizig‘i bilan kesishishi.",
      savol=("Lampa (L) va rezistor (R) uchun tok kuchining kuchlanishga bog‘liqlik grafiklari berilgan. Lampa va rezistor ketma-ket "
             "ulanib, 8 V kuchlanishga ulandi. Zanjirdagi tok kuchini toping."),
      ifoda="1.0", birlik="A", r=3,
      xatolar=[("8/(8/1.5+4)", "lampa qarshiligini 8 V dagi qiymati (8/1,5 Ω) bo‘yicha o‘zgarmas deb olish"),
               ("8/(1/0.5+4)", "lampa qarshiligini grafikning boshlang‘ich qismidan (2 Ω) o‘zgarmas deb olish"),
               ("1.5", "rezistorni unutib, lampaga to‘liq 8 V tushadi deb olish")],
      t2="(8-4)/4",
      y=Y("Grafikdan: rezistor — to‘g‘ri chiziq, 8 V da 2 A (R = 4 Ω); lampa — egri chiziq: (1 V; 0,5 A), (2 V; 0,75 A), (4 V; 1 A), (8 V; 1,5 A). Umumiy kuchlanish 8 V.",
          "Ketma-ket zanjirdagi tok I.",
          "Lampa tolasi qizigan sari qarshiligi ortadi, shuning uchun uning I(U) grafigi egri. Ketma-ket ulanishda tok bir xil, kuchlanishlar qo‘shiladi: grafikda bir xil I ga mos U lar yig‘indisi 8 V bo‘lgan nuqtani topish kerak.",
          "I_L = I_R = I; U_L(I) + IR = 8 V.",
          "I = 1 A ni sinaymiz: lampa grafigidan U_L = 4 V, rezistorda U_R = 1·4 = 4 V; yig‘indi 8 V ✓. Boshqa tokda yig‘indi 8 V dan farq qiladi (masalan, I = 0,75 A da 2 + 3 = 5 V). Demak I = 1 A, lampa qarshiligi shu rejimda 4 Ω.",
          "Nochiziqli element bilan zanjirni grafik usulda yeching: rezistor uchun «yuk chizig‘i» I = (U₀ − U)/R ni lampa grafigi ustiga chizing — kesishish nuqtasi ish rejimi."),
      rasm={"tur": "grafik", "x": "U, V", "y": "I, A", "x_min": 0, "x_max": 8, "y_min": 0, "y_max": 2, "qadam_x": 1,
            "qadam_y": 0.25, "chiziqlar": [{"nuqtalar": [[0, 0], [1, 0.5], [2, 0.75], [4, 1.0], [6, 1.25], [8, 1.5]], "nom": "L"},
                                           {"nuqtalar": [[0, 0], [8, 2]], "nom": "R"}]})

# ------------------------------------------------------------------ 29 — murakkablashtirildi
B.asl(29, "murakkablashtirildi", 5, "fzi_096", ["K3", "K6", "K8"], asl_daraja=3,
      integ="To‘liq zanjir uchun Om qonuni + kondensator (fzi_086): barqaror holatlar o‘rtasidagi o‘tish",
      sabab="Asl savol barqaror holatda q = CU, 3-daraja. Yangi savolda kalit yopilganda zanjir qarshiligi o‘zgaradi va ikki barqaror holat solishtiriladi; «kuchlanish ikki marta kamayadi» degan sodda xulosa ichki qarshilik va R₁ tufayli noto‘g‘ri.",
      fizik="Asl savol to‘g‘ri edi (90 μC). Yangi model: barqaror holatda kondensatordan tok o‘tmaydi; U_C = R₂ (yoki R₂||R₃) dagi kuchlanish.",
      mat="Javob 20 μC: oldin I = 2 A, U_C = 8 V, q = 80 μC; keyin I = 3 A, U_C = 6 V, q = 60 μC. Ikkinchi usul — kuchlanish bo‘lgichi formulasi 12·4/6 va 12·2/4.",
      savol=("EYuK i 12 V, ichki qarshiligi 1 Ω bo‘lgan manbaga R₁ = 1 Ω va R₂ = 4 Ω rezistorlar ketma-ket ulangan; R₂ ga "
             "parallel ravishda 10 μF li kondensator ulangan. Kalit yopilib, R₂ ga parallel ravishda yana R₃ = 4 Ω li rezistor "
             "ulandi. Yangi barqaror holat o‘rnatilganda kondensator zaryadi qanchaga kamayadi?"),
      ifoda="10*(12*4/(4+1+1)-12*2/(2+1+1))", birlik="μC", r=3,
      xatolar=[("10*(12*4/(4+1)-12*2/(2+1))", "manbaning ichki qarshiligini hisobga olmaslik"),
               ("10*(12*4/(4+1+1))/2", "parallel rezistor ulanganda kondensator kuchlanishi ikki marta kamayadi deb olish"),
               ("10*12*2/(2+1+1)", "zaryad o‘zgarishi o‘rniga oxirgi zaryadni olish")],
      t2="10*(8-6)",
      y=Y("ε = 12 V, r = 1 Ω, R₁ = 1 Ω, R₂ = 4 Ω, C = 10 μF (R₂ ga parallel); kalit yopilgach R₃ = 4 Ω ham R₂ ga parallel.",
          "Kondensator zaryadining kamayishi Δq.",
          "Barqaror holatda kondensator orqali tok o‘tmaydi, uning kuchlanishi o‘zi parallel ulangan qismdagi kuchlanishga teng. Kalit yopilgach R₂||R₃ = 2 Ω, umumiy tok ortadi, R₁ va r dagi tushuv ortadi, kondensator kuchlanishi kamayadi.",
          "I = ε/(R₁ + R_x + r); U_C = IR_x; q = CU_C.",
          "Oldin: I = 12/6 = 2 A, U_C = 8 V, q₁ = 80 μC. Keyin: R_x = 2 Ω, I = 12/4 = 3 A, U_C = 6 V, q₂ = 60 μC. Δq = 20 μC. Bu zaryad o‘tish jarayonida kondensatordan R₂ va R₃ orqali razryadlanadi.",
          "Kondensatorli o‘zgarmas tok zanjirlarida har bir barqaror holatni alohida hisoblang: kondensator — uzilish, uning kuchlanishi esa parallel qismdagi kuchlanish."),
      rasm=ch(svg(540, 230,
                  vman(50, 50, 180, "ε = 12 V", "r = 1 Ω"), hrez(50, 190, 50, "R₁ = 1 Ω"), L(190, 50, 330, 50),
                  L(50, 180, 450, 180), vrez(230, 50, 180, "R₂ = 4 Ω"), kondensator(330, 50, 330, 180),
                  T(350, 120, "C", fs=14, anc="start"), hkal(330, 450, 50), vrez(450, 50, 180, "R₃ = 4 Ω"),
                  *[tugun(x, y) for x in (230, 330) for y in (50, 180)])))

# ------------------------------------------------------------------ 30 — murakkablashtirildi
B.asl(30, "murakkablashtirildi", 4, "fzi_094", ["K3", "K6", "K8"], asl_daraja=2,
      sabab="Asl savol (uzunliklar teng) R ∝ 1/d², 2-daraja. Yangi shartda simlar massasi teng: hajm saqlanishi uzunlikni ham bog‘laydi va R ∝ 1/d⁴ bo‘ladi.",
      fizik="Asl savol to‘g‘ri edi (4 marta). Yangi model: m = const ⇒ V = const ⇒ l ∝ 1/S ⇒ R ∝ l/S ∝ 1/S² ∝ 1/d⁴; ketma-ket: Q ∝ R.",
      mat="Javob 16 ikki usulda: (d₂/d₁)⁴ va l₁/l₂ = 4, S₂/S₁ = 4 ⇒ R₁/R₂ = 4·4.",
      savol=("Bir xil materialdan yasalgan, massalari teng ikki simning diametrlari 1 : 2 nisbatda. Simlar ketma-ket ulanib, tok "
             "manbaiga ulandi. Ingichka simda ajralgan issiqlik miqdori yo‘g‘on simdagidan necha marta ko‘p?"),
      ifoda="2**4", birlik="marta", r=3,
      xatolar=[("2**2", "simlar uzunligini teng deb olish — massa tengligidan kelib chiqadigan uzunlik farqini unutish"),
               ("2", "diametrlar nisbatini to‘g‘ridan to‘g‘ri olish"),
               ("2**-4", "ketma-ket ulanishda Q ∝ 1/R deb (parallel ulanish formulasi) nisbatni teskari olish")],
      t2="(4*4)",
      y=Y("Material bir xil (ρ, zichlik), m₁ = m₂, d₁ : d₂ = 1 : 2; simlar ketma-ket.",
          "Q₁/Q₂ (ingichka simdagi issiqlikning yo‘g‘on simdagiga nisbati).",
          "Massalar va zichliklar teng — hajmlar teng: ingichka sim uzunroq. Qarshilik uzunlikka to‘g‘ri, kesim yuzasiga teskari proporsional. Ketma-ket ulanishda tok bir xil, issiqlik Q = I²Rt ∝ R.",
          "S ∝ d²; V = lS = const ⇒ l ∝ 1/d²; R = ρl/S ∝ 1/d⁴; Q₁/Q₂ = R₁/R₂.",
          "S₂/S₁ = 4, demak l₁/l₂ = 4. R₁/R₂ = (l₁/l₂)·(S₂/S₁) = 4·4 = 16. Q₁/Q₂ = 16.",
          "Massa yoki hajm teng bo‘lsa, R ∝ 1/d⁴ — diametr 2 marta farq qilsa, qarshilik 16 marta farq qiladi. Massalari teng simlarda ingichkasi temperatura bo‘yicha ham 16 marta tez isiydi."),
      rasm=ch(svg(460, 200,
                  L(50, 60, 50, 160), L(410, 60, 410, 160), L(50, 60, 70, 60),
                  R(70, 57, 200, 6, fill="#E8ECF8"), L(270, 60, 300, 60), R(300, 51, 60, 18, fill="#E8ECF8"), L(360, 60, 410, 60),
                  T(170, 42, "d, m", fs=14), T(330, 38, "2d, m", fs=14), hman(50, 410, 160, "U"))))

# ================================================================== yangi savollar (qamrov)
B.yangi(("O‘quvchi manbaning ichki qarshiligini aniqlash uchun sxemadagi zanjirni yig‘di: reostat qarshiligini o‘zgartirib, "
         "ampermetr va manba qisqichlariga ulangan voltmetr ko‘rsatishlarini jadvalga yozdi. O‘lchashlardan biri qo‘pol xato "
         "bilan yozilgan. Manbaning ichki qarshiligini toping."),
        "fzi_096", ["K5", "K4", "K8"], daraja=5, ifoda="(3.9-1.5)/(2.0-0.4)", birlik="Ω", r=3,
        xatolar=[("1.5/2.0", "qisqich kuchlanishining tokka nisbatini (tashqi qarshilikni) ichki qarshilik deb olish"),
                 ("(3.9-3.0)/(1.2-0.4)", "xato yozilgan 3-o‘lchashni birinchi o‘lchash bilan birga ishlatish"),
                 ("(3.0-1.5)/(2.0-1.2)", "xato yozilgan 3-o‘lchashni oxirgi o‘lchash bilan birga ishlatish")],
        t2="(3.3-2.1)/(1.6-0.8)", integ="Eksperimental vaziyat: U(I) bog‘lanishi, qo‘pol xatoni aniqlash; to‘liq zanjir uchun Om qonuni",
        sabab="Eksperimental kompetensiya (K5) bo‘limda kam edi: manbaning ε va r ini aniqlash — maktab laboratoriya ishi; jadvaldan qo‘pol xatoni ajratish (K4, K8).",
        y=Y("Jadval: I = 0,4; 0,8; 1,2; 1,6; 2,0 A — U = 3,9; 3,3; 3,0; 2,1; 1,5 V. Voltmetr manba qisqichlarida.",
            "Manbaning ichki qarshiligi r.",
            "To‘liq zanjir uchun Om qonuni: U = ε − Ir — U(I) to‘g‘ri chiziq, uning qiyaligi moduli r ga teng. Chiziqdan chetga chiqqan nuqta qo‘pol xato.",
            "r = −ΔU/ΔI; ε = U + Ir.",
            "Qo‘shni nuqtalar orasidagi qiyaliklar: (3,9 − 3,3)/0,4 = 1,5; (3,3 − 3,0)/0,4 = 0,75; (3,0 − 2,1)/0,4 = 2,25; (2,1 − 1,5)/0,4 = 1,5 Ω. 1-, 2-, 4-, 5-nuqtalar bitta chiziqda, 3-nuqta (3,0 V) chetda — u xato (to‘g‘risi 2,7 V). r = (3,9 − 1,5)/(2,0 − 0,4) = 1,5 Ω, ε = 3,9 + 0,4·1,5 = 4,5 V.",
            "Tajriba natijalarini doim grafikka tushiring: to‘g‘ri chiziqdan chetga chiqqan nuqtani hisobdan chiqaring va qiyalikni eng uzoq nuqtalar orqali toping."),
        rasm=ch(svg(520, 270,
                    L(50, 60, 50, 200), hkal(50, 110, 60), L(110, 60, 136, 60), asbob(150, 60, "A"), L(164, 60, 250, 60),
                    reo_v(250, 60, 200), hman(50, 250, 200, "ε, r", dy=-22), tugun(90, 200), tugun(210, 200),
                    L(90, 200, 90, 240), L(210, 200, 210, 240), hasb(90, 210, 240, "V"),
                    R(320, 30, 90, 30, fill="#E8ECF8"), R(410, 30, 90, 30, fill="#E8ECF8"),
                    T(365, 50, "I, A", fs=14, b=True), T(455, 50, "U, V", fs=14, b=True),
                    *[R(320, 60 + 30 * i, 90, 30) + R(410, 60 + 30 * i, 90, 30)
                      + T(365, 80 + 30 * i, a, fs=14) + T(455, 80 + 30 * i, b, fs=14)
                      for i, (a, b) in enumerate((("0,4", "3,9"), ("0,8", "3,3"), ("1,2", "3,0"), ("1,6", "2,1"), ("2,0", "1,5")))])))

B.yangi(("Volfram tolaning qarshiligi temperaturaga bog‘liqligi grafigi berilgan. Shu toladan yasalgan lampa 220 V da 100 W quvvat "
         "iste’mol qiladi. Lampa xona temperaturasida (20 °C) yoqilgan paytdagi tok ish rejimidagi tokdan necha marta katta?"),
        "fzi_090", ["K4", "K6", "K8"], daraja=5, ifoda="(220**2/100)/(40*(1+0.0045*20))", birlik="marta", r=3,
        xatolar=[("1", "qarshilik temperaturaga bog‘liqligini e’tiborsiz qoldirish"),
                 ("sqrt((220**2/100)/(40*(1+0.0045*20)))", "tok nisbatini qarshiliklar nisbatining ildizi deb olish (P ∝ I² bilan adashtirish)"),
                 ("(220**2/100)/40", "sovuq tola qarshiligini 20 °C emas, 0 °C dagi qiymat (40 Ω) deb olish")],
        t2="484/(40+0.18*20)", integ="Qarshilikning temperaturaga bog‘liqligi (grafik) + tok quvvati (fzi_093)",
        sabab="fzi_090 da qarshilikning temperaturaga bog‘liqligi asl to‘plamda umuman tekshirilmagan edi; grafik kompetensiyasi (K4) bilan birlashtirildi.",
        y=Y("Grafikdan: R(0 °C) = 40 Ω, R(2500 °C) = 490 Ω, bog‘lanish chiziqli. Lampa: 220 V, 100 W; boshlang‘ich temperatura 20 °C.",
            "Yoqilgan paytdagi tokning ish tokiga nisbati I₀/I.",
            "Metall qarshiligi temperatura bilan chiziqli ortadi: R = R₀(1 + αt). Ish rejimida tola qizigan, qarshiligi nominal ma’lumotlardan topiladi; yoqilish paytida tola sovuq. Kuchlanish bir xil, demak toklar nisbati qarshiliklar nisbatiga teskari.",
            "R_ish = U²/P; R(t) = R₀ + kt, k = ΔR/Δt; I₀/I = R_ish/R(20 °C).",
            "R_ish = 220²/100 = 484 Ω (grafikda ≈ 2470 °C ga mos). k = (490 − 40)/2500 = 0,18 Ω/°C, R(20 °C) = 40 + 0,18·20 = 43,6 Ω. I₀/I = 484/43,6 ≈ 11,1.",
            "Cho‘g‘lanma lampalar ko‘pincha aynan yoqilgan paytda kuyadi: tok bir zumda o‘n martadan ortiq katta bo‘ladi. Javobni grafik bilan tekshiring: ish temperaturasi volframning erish temperaturasidan (≈ 3400 °C) past bo‘lishi kerak."),
        rasm={"tur": "grafik", "x": "t, °C", "y": "R, Ω", "x_min": 0, "x_max": 2500, "y_min": 0, "y_max": 500, "qadam_x": 500,
              "qadam_y": 50, "chiziqlar": [{"nuqtalar": [[0, 40], [2500, 490]], "nom": "R"}]})

B.yangi(("Kuchlanishi 12 V bo‘lgan manbaga (ichki qarshiligi hisobga olinmaydi) to‘liq qarshiligi 20 Ω bo‘lgan reostat potensiometr "
         "sifatida ulangan. Sirpang‘ich reostat o‘rtasida turibdi; reostatning pastki yarmiga parallel ravishda 10 Ω li yuklama "
         "ulangan. Yuklamadagi kuchlanishni toping."),
        "fzi_091", ["K3", "K6", "K8"], daraja=4, ifoda="12*(10*10/20)/(10+10*10/20)", birlik="V", r=3,
        xatolar=[("12/2", "yuklamaning ta’sirini hisobga olmay, salt yurish kuchlanishini olish"),
                 ("12-12*(10*10/20)/(10+10*10/20)", "reostatning yuqori yarmidagi kuchlanishni olish"),
                 ("12*10/(20+10+10)", "yuklamani reostatga parallel emas, ketma-ket ulangan deb hisoblash")],
        t2="12/(10/5+1)", integ="Aralash ulanish + kuchlanish bo‘lgichi (potensiometr) va asbobni yuklash (fzi_092)",
        sabab="Potensiometrik ulanish (kuchlanish bo‘lgichi) asl to‘plamda yo‘q edi; yuklama bo‘lgich kuchlanishini kamaytirishi — amaliy muhim natija.",
        y=Y("U = 12 V (r = 0), reostat R₀ = 20 Ω, sirpang‘ich o‘rtada (10 Ω + 10 Ω), yuklama R_yu = 10 Ω pastki yarmiga parallel.",
            "Yuklamadagi kuchlanish U_yu.",
            "Potensiometr — kuchlanish bo‘lgichi. Yuklama ulanmaganda chiqishda U/2 bo‘lardi; yuklama pastki yarmi bilan parallel bo‘lib, uning qarshiligini kamaytiradi va kuchlanishni pasaytiradi.",
            "R_p = R_pastR_yu/(R_past + R_yu); U_yu = U·R_p/(R_yuqori + R_p).",
            "R_p = 10·10/20 = 5 Ω; umumiy qarshilik 10 + 5 = 15 Ω; I = 12/15 = 0,8 A; U_yu = 0,8·5 = 4 V (yuqori yarmida 8 V).",
            "Bo‘lgich chiqishi «qattiq» bo‘lishi uchun yuklama qarshiligi reostat qismlaridan ancha katta bo‘lishi kerak; aks holda kuchlanish salt yurish qiymatidan sezilarli kamayadi."),
        rasm=ch(svg(460, 240,
                    vman(50, 30, 210, "U = 12 V"), L(50, 30, 200, 30), L(200, 30, 200, 50), L(50, 210, 200, 210),
                    L(200, 190, 200, 210), R(192, 50, 16, 140), Ar(262, 120, 210, 120, rang=S, w=1.6),
                    L(262, 120, 330, 120), vrez(330, 120, 210, "R_yu = 10 Ω"), L(200, 210, 330, 210), tugun(200, 210),
                    T(184, 70, "R₀ = 20 Ω", fs=14, anc="end"), T(268, 108, "o‘rtada", fs=13, anc="start"))))

B.yoz()
