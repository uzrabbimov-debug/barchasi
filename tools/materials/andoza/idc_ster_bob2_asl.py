# -*- coding: utf-8 -*-
"""STEREOMETRIYA to'plamining 2-mavzusi ASL KO'CHIRMASI (.tex).

Mavzu: "Kub", kitobning 17--23-beti, 50 masala. Javob kaliti
23-betdan AYNAN ko'chirilgan.

BET XARITASI. Chop etilgan raqamlar tekshirildi: PDF 18..26
betlarining hammasi o'z raqamini chop etadi, ya'ni 16-betdan
boshlab PDF beti = kitob beti. Shu mavzu: kitob 17..23 = PDF 17..23.

TEKSHIRUV (`scratchpad/st3/oqilgan2.txt`):

  * 49 ta masala kitob kaliti bilan AYNAN mos keldi (har biri
    mustaqil hisoblab tekshirilgan);
  * 46-masala --- KEY_MISMATCH. Matn: "AD=18; (FL+LD) eng kichik
    qiymat qabul qilsa, BL=?", kalit 18*sqrt(5) ~ 40,25. Qirrasi
    18 bo'lgan kubda ikki nuqta orasidagi ENG KATTA masofa ---
    fazoviy diagonal 18*sqrt(3) ~ 31,2. Demak BL 40,25 bo'la
    olmaydi. 18*sqrt(5) --- aslida (FL+LD)min ning o'zi
    (45-masaladagi formula a=18 uchun). Matn ham, kalit ham
    AYNAN saqlanadi; masala SOURCE_VERIFIED deb belgilanMAYDI
    (§11, §12).

CHIZMALAR. 17 masalada chizma bor. Hammasi skandagi kub
proyeksiyasi bo'yicha TikZ da qayta chizilgan
(RECONSTRUCTED_VECTOR): uchlar nomi, ko'rinmas qirralar,
bo'yalgan kesim va son belgilari skandagi bilan bir xil.

UCHLAR NOMI kitobning o'zida ikki xil:
  * 19, 29--33, 44--47 --- pastki yoq D, A, B, C; ustki H, E, F, G
    (H --- D ustida);
  * 43 --- pastki yoq A, B, C, D; ustki E, F, G, H (E --- A ustida).
Ikkalasi ham AYNAN saqlanadi.

    python tools/materials/andoza/idc_ster_bob2_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "STER_2-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 2, 17, 23, 50
NOM = "Kub"

# ── TikZ: 3D -> 2D qiyshiq proyeksiya (kitobdagi ko'rinish) ─────
# y o'qi (chuqurlik) o'ng-yuqoriga qarab suriladi.
DY, DZ = 0.32, 0.285
S = 3.0                       # chizmadagi kub qirrasi


def P(x: float, y: float, z: float) -> str:
    return "(%.2f,%.2f)" % (x + DY * y, z + DZ * y)


def _xy(x, y, z):
    return (x + DY * y, z + DZ * y)


# Pastki yoq D-A-B-C, ustki H-E-F-G (H --- D ustida).
UCH1 = {"D": (0, 0, 0), "A": (S, 0, 0), "B": (S, S, 0),
        "C": (0, S, 0), "H": (0, 0, S), "E": (S, 0, S),
        "F": (S, S, S), "G": (0, S, S)}
# Pastki yoq A-B-C-D, ustki E-F-G-H (E --- A ustida).
UCH2 = {"A": (0, 0, 0), "B": (S, 0, 0), "C": (S, S, 0),
        "D": (0, S, 0), "E": (0, 0, S), "F": (S, 0, S),
        "G": (S, S, S), "H": (0, S, S)}

# Uch nomining yozuv tomoni (chizmadagidek).
TOMON = {"D": "below left", "A": "below", "B": "right",
         "C": "below", "H": "left", "E": "below right",
         "F": "right", "G": "above"}


def _ramka(ichi: str) -> str:
    return ("\\begin{tikzpicture}[scale=0.46,line width=0.6pt,"
            "baseline=0pt]\n%s\n\\end{tikzpicture}" % ichi)


def _qirra(u, a, b, uslub="") -> str:
    return "\\draw%s %s -- %s;" % (
        ("[%s]" % uslub) if uslub else "",
        P(*u[a]), P(*u[b]))


def kub(uch=None, nuqta=None, kesim=(), chiziq=(), yoz=(),
        nomlar=True) -> str:
    """Kub chizmasi.

    `nuqta`  --- qo'shimcha nuqtalar: nom -> (x, y, z) yoki
                 (nom_a, nom_b, t) --- ikki uch orasida t ulush.
    `kesim`  --- bo'yaladigan ko'pburchak (nomlar ro'yxati).
    `chiziq` --- qo'shimcha kesmalar: (nom_a, nom_b, uslub).
    `yoz`    --- son belgilari: (nom_a, nom_b, matn, dx, dy).
    """
    u = dict(uch or UCH1)
    for nom, tavsif in (nuqta or {}).items():
        if len(tavsif) == 3 and isinstance(tavsif[0], str):
            a, b, t = tavsif
            u[nom] = tuple(u[a][i] + (u[b][i] - u[a][i]) * t
                           for i in range(3))
        else:
            u[nom] = tavsif

    # nomlarni koordinata bo'yicha aniqlash (ikkala nomlash uchun)
    def kim(x, y, z):
        for nom, k in (uch or UCH1).items():
            if k == (x, y, z):
                return nom
        raise KeyError((x, y, z))

    past = [kim(0, 0, 0), kim(S, 0, 0), kim(S, S, 0), kim(0, S, 0)]
    ust = [kim(0, 0, S), kim(S, 0, S), kim(S, S, S), kim(0, S, S)]
    yashirin = past[3]          # ko'rinmaydigan pastki uch

    s = []
    if kesim:
        s.append("\\fill[black!22] %s -- cycle;"
                 % " -- ".join(P(*u[n]) for n in kesim))
    # ko'rinadigan qirralar
    kor = [(past[0], past[1]), (past[1], past[2]),
           (ust[0], ust[1]), (ust[1], ust[2]),
           (ust[2], ust[3]), (ust[3], ust[0]),
           (past[0], ust[0]), (past[1], ust[1]),
           (past[2], ust[2])]
    for a, b in kor:
        s.append(_qirra(u, a, b))
    for a, b in ((past[3], past[0]), (past[3], past[2]),
                 (past[3], ust[3])):
        s.append(_qirra(u, a, b, "dashed,line width=0.45pt"))
    for a, b, uslub in chiziq:
        s.append(_qirra(u, a, b, uslub))

    if nomlar:
        for nom in list(uch or UCH1) + list(nuqta or {}):
            joy = TOMON.get(nom, "above right") if nom != yashirin \
                else "below"
            if nom in (nuqta or {}):
                joy = "above left"
            s.append("\\fill %s circle (1.1pt);"
                     "\\node[font=\\tiny,%s=1pt] at %s {$%s$};"
                     % (P(*u[nom]), joy, P(*u[nom]), nom))
    for a, b, matn, dx, dy in yoz:
        m = tuple((u[a][i] + u[b][i]) / 2.0 for i in range(3))
        px, py = _xy(*m)
        s.append("\\node[font=\\tiny,inner sep=1pt] at "
                 "(%.2f,%.2f) {%s};" % (px + dx, py + dy, matn))
    return _ramka("\n".join(s))


# ── Kesilgan / ustiga kub qo'yilgan jism (37--42) ───────────────
def _yuza(pts) -> str:
    return " -- ".join(P(*p) for p in pts)


def kub_oyiq(katta: str, kichik: str, ustiga: bool = False,
             katta_chap: bool = False) -> str:
    """Katta kubdan kichik kub qirqilgan yoki uning ustiga qo'yilgan.

    Kichik kub katta kubning ORQA-CHAP yuqori burchagida ---
    kitobdagi chizmadagidek.
    """
    r = 0.95
    s = []
    # katta kub (oddiy qirralar)
    u = UCH1
    s.append(kub_qobiq())
    if ustiga:
        # kichik kub ustida: x in [0,r], y in [S-r,S], z in [S,S+r]
        b = [(0, S - r, S), (r, S - r, S), (r, S, S), (0, S, S)]
        t = [(x, y, z + r) for x, y, z in b]
        s.append("\\fill[black!8] %s -- cycle;" % _yuza(
            [t[0], t[1], t[2], t[3]]))
        s.append("\\fill[black!16] %s -- cycle;" % _yuza(
            [b[0], b[1], t[1], t[0]]))
        s.append("\\fill[black!12] %s -- cycle;" % _yuza(
            [b[1], b[2], t[2], t[1]]))
        for a, c in ((0, 1), (1, 2), (2, 3), (3, 0)):
            s.append("\\draw %s -- %s;" % (P(*t[a]), P(*t[c])))
        for a, c in ((0, 1), (1, 2)):
            s.append("\\draw %s -- %s;" % (P(*b[a]), P(*b[c])))
        for i in (0, 1, 2):
            s.append("\\draw %s -- %s;" % (P(*b[i]), P(*t[i])))
        belgi = (r / 2 + DY * (S - r / 2) + 0.45,
                 S + r / 2 + DZ * (S - r / 2))
    else:
        # o'yiq: x in [0,r], y in [S-r,S], z in [S-r,S]
        b = [(0, S - r, S - r), (r, S - r, S - r),
             (r, S, S - r), (0, S, S - r)]
        t = [(x, y, S) for x, y, z in b]
        s.append("\\fill[black!10] %s -- cycle;" % _yuza(b))
        s.append("\\fill[black!25] %s -- cycle;" % _yuza(
            [b[0], b[1], t[1], t[0]]))
        for a, c in ((0, 1), (1, 2), (2, 3), (3, 0)):
            s.append("\\draw %s -- %s;" % (P(*b[a]), P(*b[c])))
        for a, c in ((0, 1), (1, 2)):
            s.append("\\draw %s -- %s;" % (P(*t[a]), P(*t[c])))
        for i in (0, 1, 2):
            s.append("\\draw %s -- %s;" % (P(*b[i]), P(*t[i])))
        belgi = (r + DY * (S - r / 2) + 0.45,
                 S - r / 2 + DZ * (S - r / 2))
    s.append("\\node[font=\\tiny] at (%.2f,%.2f) {%s};"
             % (belgi[0], belgi[1], kichik))
    if katta_chap:
        px, py = _xy(0, 0, S / 2)
        s.append("\\node[font=\\tiny] at (%.2f,%.2f) {%s};"
                 % (px - 0.35, py, katta))
    else:
        px, py = _xy(S, S, S / 2)
        s.append("\\node[font=\\tiny] at (%.2f,%.2f) {%s};"
                 % (px + 0.35, py, katta))
    return _ramka("\n".join(s))


def kub_qobiq() -> str:
    """Nomsiz kub qirralari (o'yiq chizmalari uchun)."""
    u = UCH1
    kor = [("D", "A"), ("A", "B"), ("H", "E"), ("E", "F"),
           ("F", "G"), ("G", "H"), ("D", "H"), ("A", "E"),
           ("B", "F")]
    return "\n".join(_qirra(u, a, b) for a, b in kor)


# ── 43: katta kub ustida kichik kub, uchlari nomlangan ──────────
def kub_ikkita() -> str:
    a = S
    r = a / 4.0
    u = dict(UCH2)
    # kichik kub HIJKLMNO: H --- katta kubning ustki orqa-chap uchi
    u["H"] = (0, a, a)
    u["I"] = (r, a, a)
    u["M"] = (r, a - r, a)
    u["L"] = (0, a - r, a)
    u["K"] = (0, a, a + r)
    u["J"] = (r, a, a + r)
    u["N"] = (r, a - r, a + r)
    u["O"] = (0, a - r, a + r)
    joy = {"A": "below left", "B": "below", "C": "right",
           "D": "below", "E": "left", "F": "right", "G": "right",
           "H": "above", "I": "right", "L": "left", "M": "below",
           "K": "above", "J": "above", "N": "above right",
           "O": "left"}
    kat_kor = [("A", "B"), ("B", "C"), ("E", "F"), ("F", "G"),
               ("G", "H"), ("H", "E"), ("A", "E"), ("B", "F"),
               ("C", "G")]
    kat_yash = [("D", "A"), ("D", "C"), ("D", "H")]
    kich_kor = [("L", "M"), ("M", "I"), ("O", "N"), ("N", "J"),
                ("J", "K"), ("K", "O"), ("L", "O"), ("M", "N"),
                ("I", "J")]
    kich_yash = [("H", "I"), ("H", "L"), ("H", "K")]
    s = []
    for a_, b_ in kat_kor + kich_kor:
        s.append(_qirra(u, a_, b_))
    for a_, b_ in kat_yash + kich_yash:
        s.append(_qirra(u, a_, b_, "dashed,line width=0.45pt"))
    s.append(_qirra(u, "M", "D", "dashed,line width=0.45pt"))
    s.append(_qirra(u, "L", "A", "dotted,line width=0.7pt"))
    for nom in ("A", "B", "C", "D", "E", "F", "G", "H", "I", "J",
                "K", "L", "M", "N", "O"):
        s.append("\\fill %s circle (1.0pt);"
                 "\\node[font=\\tiny,%s=1pt] at %s {$%s$};"
                 % (P(*u[nom]), joy[nom], P(*u[nom]), nom))
    m = tuple((u["M"][i] + u["D"][i]) / 2.0 for i in range(3))
    px, py = _xy(*m)
    s.append("\\node[font=\\tiny] at (%.2f,%.2f) {$x$};"
             % (px + 0.30, py))
    return _ramka("\n".join(s))


# ── MASALALAR (kitobdagi matn AYNAN) ────────────────────────────
MATN: dict[int, str] = {
    1: "Kubning yoqlari soni va uchlari soni yig'indisini toping.",
    2: "Kubning yoqlari soni va qirralari soni ko'paytmasini "
       "toping.",
    3: "Qirralari yig'indisi 36 ga teng bo'lgan kub asosining "
       "yuzini toping.",
    4: "Qirralari yig'indisi 48 ga teng bo'lgan kubning to'la "
       "sirtini toping.",
    5: "Qirralari yig'indisi 72 ga teng bo'lgan kubning hajmini "
       "toping.",
    6: "Asosining yuzi 16 ga teng bo'lgan kubning to'la sirti "
       "yuzini toping.",
    7: "To'la sirtining yuzi 150 bo'lgan kubning qirralari "
       "yig'indisini toping.",
    8: "To'la sirtining yuzi 90 ga teng bo'lgan kub asosining "
       "yuzini toping.",
    9: "To'la sirtining yuzi 600 ga teng bo'lgan kubning hajmini "
       "toping.",
    10: "Qirralari yig'indisi 24 ga teng bo'lgan kub hajmini "
        "toping.",
    11: "Hajmi 8 ga teng bo'lgan kubning to'la sirti yuzini "
        "toping.",
    12: "Hajmi 216 ga teng bo'lgan kubning qirralari yig'indisini "
        "toping.",
    13: r"Diagonalining uzunligi $4\sqrt{3}$ bo'lgan kubning "
        r"qirralari yig'indisini toping.",
    14: r"Diagonalining uzunligi $3\sqrt{3}$ ga teng bo'lgan "
        r"kubning to'la sirti yuzini toping.",
    15: r"Barcha qirralari yig'indisi $12\sqrt{3}$ ga teng bo'lgan "
        r"kubning diagonali uzunligini toping.",
    16: r"Diagonali $5\sqrt{6}$ ga teng bo'lgan kubning yon sirti "
        r"yuzini toping.",
    17: "Yon sirtining yuzi 64 ga teng bo'lgan kubning diagonali "
        "uzunligini toping.",
    18: r"Diagonali $2\sqrt{3}$ ga teng bo'lgan kub hajmini "
        r"toping.",
    19: r"$ABCDEFGH$-kub; $AD=5$; $S_{ABGH}=?$",
    20: r"Diagonal kesimining yuzi $36\sqrt{2}$ ga teng bo'lgan "
        r"kubning hajmini toping.",
    21: "Qirrasi 8 ga teng kubning diagonal kesimi yuzini toping.",
    22: r"Asosining diagonali $2\sqrt{6}$ ga teng kubning diagonal "
        r"kesimi yuzini toping.",
    23: r"Kubning qirralari 10\% orttirilsa, uning hajmi qanday "
        r"o'zgaradi?",
    24: "Kubning qirralari 3 marta orttirilsa, uning hajmi qanday "
        "o'zgaradi?",
    25: r"Kubning qirralari 10\% kamaytirilsa, uning hajmi qanday "
        r"o'zgaradi?",
    26: "Kubning qirralari 5 marta kamaytirilsa, kub to'la "
        "sirtining yuzi qanday o'zgaradi?",
    27: "Kubning diagonali bilan asos tekisligi orasidagi burchak "
        "tangensini toping.",
    28: "Kubning diagonali va yon yog'i orasidagi burchak "
        "kosinusini toping.",
    29: r"$ABCDEFGH$-kub; $HD=5$; $DI=IB$; $S_{HFI}=?$",
    30: r"$ABCDEFGH$-kub; $DH=6$; $S_{DGB}=?$",
    31: r"$ABCDEFGH$-kub; $V_{kub}=64$ ; $DI=IB$; $S_{DIH}=?$",
    32: r"$ABCDEFGH$-kub; $HD=5$; $HO=OF$; $OA=?$",
    33: r"$ABCDEFGH$-kub; $AD=8$;$AK=2$; $S_{HKJG}=?$",
    34: "Qirrasining uzunligi 6 dm bo'lgan yog'och kub qirrasi 1cm "
        "bo'lgan kichik kubchalarga ajratib chiqildi. Nechta kubcha "
        "hosil bo'ldi?",
    35: "Sanjar qirrasining uzunligi 8 dm ga teng bo'lgan kubni "
        "qirrasining uzunligi 2 cm ga teng bo'lgan kubchalarga "
        "ajratib chiqdi. So'ngra hosil bo'lgan kubchalarni bir "
        "qatorga terib chiqdi. Hosil bo'lgan qator uzunligini "
        "toping.",
    36: "Yog'och kubning qirralari uzunliklari yig'indisi 60 cm. "
        "Uni arralab 125 ta bir xil o'lchovli kichik kubchalarga "
        "ajratildi. Agar barcha kichik kubchalar bir qator qilib "
        "terib chiqilsa, qatorning uzunligi qanday bo'ladi?",
    37: "Chizmada katta kubdan kichik kub qirqib tashlangan. Hosil "
        "bo'lgan jism hajmini toping.",
    38: "Chizmada katta kubdan kichik kub qirqib tashlangan. Hosil "
        "bo'lgan jism hajmini toping.",
    39: "Chizmada katta kubdan kichik kub qirqib tashlangan. Hosil "
        "bo'lgan jismning to'la sirti yuzini toping.",
    40: "Chizmada katta kubdan kichik kub qirqib tashlangan. Hosil "
        "bo'lgan jismning to'la sirti yuzini toping.",
    41: "Chizmada katta kubning ustiga kichik kub qo'yilgan. Hosil "
        "bo'lgan jismning to'la sirti yuzini toping.",
    42: "Chizmada katta kubning ustiga kichik kub qo'yilgan. Hosil "
        "bo'lgan jismning to'la sirti yuzini toping.",
    43: r"$ABCDEFGH$ va $HIJKLMNO$ kublar; $AE{:}LO=4{:}1$; "
        r"$V_1+V_2=520$; $MD=?$",
    44: r"$ABCDEFGH$-kub; $AD=8$; $CJ{:}JG=3{:}1$; $AJ=?$",
    45: r"$ABCDEFGH$-kub; $AD=8$; $(FL+LD)_{min}=?$",
    46: r"$ABCDEFGH$-kub; $AD=18$; $(FL+LD)$ eng kichik qiymat "
        r"qabul qilsa, $BL=?$",
    47: r"$ABCDEFGH$-kub; $DL=4$;$LA=6$; $MA=8$; $LP\parallel MN$; "
        r"$S_{LPMN}=?$",
    48: "Kubning ikki qo'shni yog'ining ayqash diagonallari "
        "orasidagi burchakni toping.",
    49: "Kubning simmetriya tekisliklari nechta?",
    50: "Kubning qirrasi $a$ ga teng. Kub qo'shni yon yoqlarining "
        "ayqash diagonallari orasidagi masofani toping.",
}


def chizmalar() -> dict[int, str]:
    return {
        19: kub(kesim=("A", "B", "G", "H"),
                yoz=[("D", "A", "5", 0, -0.34)]),
        29: kub(nuqta={"I": ("D", "B", 0.5)},
                chiziq=[("H", "F", ""), ("H", "I", ""),
                        ("F", "I", "")],
                kesim=("H", "F", "I"),
                yoz=[("H", "D", "5", -0.34, 0)]),
        30: kub(chiziq=[("D", "G", ""), ("G", "B", ""),
                        ("D", "B", "dashed,line width=0.45pt")],
                kesim=("D", "G", "B"),
                yoz=[("D", "H", "6", -0.34, 0)]),
        31: kub(nuqta={"I": ("D", "B", 0.5)},
                chiziq=[("D", "I", "dashed,line width=0.45pt"),
                        ("I", "H", ""), ("D", "H", "")],
                kesim=("D", "I", "H")),
        32: kub(nuqta={"O": ("H", "F", 0.5)},
                chiziq=[("H", "F", ""), ("O", "A", "")],
                yoz=[("H", "D", "5", -0.34, 0)]),
        33: kub(nuqta={"K": ("A", "E", 0.25),
                       "J": ("B", "F", 0.25)},
                chiziq=[("H", "K", ""), ("K", "J", ""),
                        ("J", "G", ""), ("G", "H", "")],
                kesim=("H", "K", "J", "G"),
                yoz=[("D", "A", "8", 0, -0.34)]),
        37: kub_oyiq("11", "3", katta_chap=True),
        38: kub_oyiq("8", "2"),
        39: kub_oyiq("5", "2"),
        40: kub_oyiq("10", "4"),
        41: kub_oyiq("10", "3", ustiga=True),
        42: kub_oyiq("8", "2", ustiga=True),
        43: kub_ikkita(),
        44: kub(nuqta={"J": ("C", "G", 0.75)},
                chiziq=[("A", "J", "dotted,line width=0.7pt"),
                        ("C", "J", "dashed,line width=0.45pt"),
                        ("J", "B", "dashed,line width=0.45pt")],
                yoz=[("D", "A", "8", 0, -0.34)]),
        45: kub(nuqta={"L": ("C", "G", 0.5)},
                chiziq=[("D", "L", "dotted,line width=0.7pt"),
                        ("L", "F", "dashed,line width=0.45pt")],
                yoz=[("D", "A", "8", 0, -0.34)]),
        46: kub(nuqta={"L": ("C", "G", 0.5)},
                chiziq=[("D", "L", "dotted,line width=0.7pt"),
                        ("L", "F", "dashed,line width=0.45pt"),
                        ("L", "B", "dashed,line width=0.45pt")],
                yoz=[("D", "A", "18", 0, -0.34)]),
        47: kub(nuqta={"L": ("D", "A", 0.4),
                       "M": ("B", "A", 0.2),
                       "P": ("H", "E", 0.4),
                       "N": ("F", "E", 0.2)},
                chiziq=[("L", "P", ""), ("M", "N", ""),
                        ("P", "N", ""),
                        ("L", "M", "dashed,line width=0.45pt")],
                yoz=[("D", "L", "4", 0, -0.34),
                     ("L", "A", "6", 0, -0.34),
                     ("A", "M", "8", 0.25, -0.20)]),
    }


# ── JAVOBLAR (kitobning 23-betidan AYNAN) ───────────────────────
KALIT = [
    "14", "72", "9", "96", "216", "96", "60", "15", "1000", "8",
    "24", "72", "48", "54",
    "3", "200", r"$4\sqrt{3}$", "8", r"$25\sqrt{2}$", "216",
    r"$64\sqrt{2}$", r"$12\sqrt{2}$",
    r"33,1\% ga ortadi", "27 marta ortadi",
    r"27,1\% ga kamayadi", "25 marta kamayadi",
    r"$\frac{\sqrt{2}}{2}$", r"$\sqrt{\frac{2}{3}}$",
    r"$12,5\sqrt{2}$", r"$18\sqrt{3}$", r"$4\sqrt{2}$",
    r"$\frac{5\sqrt{6}}{2}$", "80", "216000 ta", "1,28 km",
    "1,25 m", "1304", "504",
    "150", "600", "636", "400", r"$6\sqrt{2}$", r"$2\sqrt{41}$",
    r"$8\sqrt{5}$", r"$18\sqrt{5}$", "100", r"$60^\circ$", "9 ta",
    r"$\frac{a}{\sqrt{3}}$",
]


BOSH = r"""%% ===============================================================
%%  STEREOMETRIYA - 2-MAVZU
%%  "Kub"
%%  (17-23-betlar, 50 masala, 17 chizma)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_ster_bob2_asl.py
%%
%%  46-masala KEY_MISMATCH (generator faylidagi izohga qarang).
%%
%%  Kompilyatsiya:  xelatex STER_2-mavzu_asl.tex
%% ===============================================================
\documentclass[11pt]{article}
\usepackage[a4paper,left=12mm,right=12mm,top=16mm,bottom=16mm,
            footskip=10mm]{geometry}
\usepackage{fontspec}
\usepackage{amsmath,amssymb}
\usepackage{xcolor}
\usepackage{enumitem}
\usepackage{array}
\usepackage{graphicx}
\usepackage{fancyhdr}
\usepackage{multicol}
\usepackage{needspace}
\usepackage{tikz}

\setmainfont{Latin Modern Roman}
\newfontfamily\naz{Latin Modern Sans}

\definecolor{brand}{HTML}{2A2E7A}
\definecolor{kul}{HTML}{5C6180}

\setlength{\parindent}{0pt}
\linespread{1.06}
\hyphenpenalty=10000
\exhyphenpenalty=10000
\sloppy
\emergencystretch=3em
\raggedbottom

\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{0.4pt}
\fancyhead[L]{\color{brand}\naz\footnotesize 2.\ KUB}
\fancyfoot[C]{\color{kul}\naz\footnotesize\thepage}

\newcommand{\masala}[1]{%
  \needspace{4\baselineskip}%
  \par\vspace{1.6mm}\noindent
  {\color{brand}\naz\footnotesize\textbf{#1.}}\ \ignorespaces}

\newcommand{\chizma}[1]{\par\vspace{1.2mm}\centerline{%
  \raisebox{0pt}{#1}}\par\vspace{0.9mm}}

\begin{document}

{\centering{\color{brand}\naz\Large\textbf{2.\ Kub}}\par
\vspace{1mm}}

\begin{multicols}{2}
\raggedcolumns
"""

OXIR = r"""
\end{multicols}

\vspace{3mm}
{\centering{\color{brand}\naz\large\textbf{JAVOBLAR}}\par
\vspace{1.5mm}}

{\footnotesize
\begin{multicols}{4}
\raggedcolumns
\begin{enumerate}[leftmargin=*,itemsep=1.2pt,topsep=0pt]
%s
\end{enumerate}
\end{multicols}}

\end{document}
"""


def main() -> int:
    yoq = sorted(set(range(1, JAMI + 1)) - set(MATN))
    ortiq = sorted(set(MATN) - set(range(1, JAMI + 1)))
    if yoq or ortiq:
        raise SystemExit("XATO: masala tartibi uzilgan. "
                         "Yo'q: %s * ortiq: %s" % (yoq, ortiq))
    if len(KALIT) != JAMI:
        raise SystemExit("XATO: kalitda %d ta javob (kerak %d)"
                         % (len(KALIT), JAMI))

    ch = chizmalar()
    tana = [BOSH]
    for no in range(1, JAMI + 1):
        matn = MATN[no]
        if no in ch:
            matn = "%s\\chizma{%s}" % (matn, ch[no])
        tana.append("\n\\masala{%d} %s\n" % (no, matn))
    tana.append(OXIR % "\n".join("\\item %s" % j for j in KALIT))

    CHIQISH.parent.mkdir(parents=True, exist_ok=True)
    CHIQISH.write_text("".join(tana), encoding="utf-8")
    print("Yozildi: %s" % CHIQISH.relative_to(ILDIZ))
    print("  masala: %d" % JAMI)
    print("  chizma: %d" % len(ch))
    print("  javob kaliti: %d ta" % len(KALIT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
