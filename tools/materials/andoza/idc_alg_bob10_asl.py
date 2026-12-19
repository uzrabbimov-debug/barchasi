# -*- coding: utf-8 -*-
"""IDC "1-kitob" 10-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Geometrik shakllar", 101--114-bet. Jami 116 masala.

BET XARITASI (futerdagi BOSMA raqamdan o'qildi, taxmin emas):

    PDF  91-- 97  ->  kitob 101--107
    PDF  98--102  ->  kitob 110--114
    PDF 103--108  ->  kitob 116--121 (bu MAVZU 10 EMAS)

Surilish o'zgaruvchan (-10, keyin -12), shuning uchun formula bilan
hisoblab bo'lmaydi.

SKAN NUQSONI: kitobning 108- va 109-betlari PDF ga tushmagan --
PDF 97 (kitob 107) 67-masala bilan tugaydi, PDF 98 (kitob 110)
92-masala bilan boshlanadi. 68--91-masalalarning SHARTI yo'q
(24 ta); javoblari esa 114-betdagi kalitda bor va ko'chirilgan.
Shart TO'QIB YOZILMAYDI -- 18-mavzudagidek izoh qo'yildi.
Kitobning 115-beti ham skanda yo'q, lekin u javob kalitidan
keyingi BO'SH varaq (har mavzuda shunday); mazmun yo'qolmagan.

JAVOB KALITI: kitobning 114-beti (PDF 102), to'liq 1--116.
Sahifa sarlavhasi "10. GEOMETRIK SHAKLLAR" + "JAVOBLAR" bilan
tasdiqlandi.

CHIZMALAR. Mavzuda 49 ta chizma bor va hammasi QAYTA CHIZILDI
(TikZ). Har biri skandan o'qildi, so'ng kitobning BOSMA KALITIGA
algebraik solishtirildi:

  * 26--40 (katakli uchburchak/ko'pburchak) -- uchlari katakdan
    o'qildi, yuzi shoelace bilan hisoblanib kalitga solishtirildi:
    15/15 mos.
  * 51--55 (rektilinear perimetr) -- yorliqlar skandan o'qildi,
    perimetr kalitga mos: 5/5.
  * 56--67 (yoy uzunligi / bo'yalgan yuz) -- radiuslar katak yoki
    nisbatdan o'qildi, natija kalitga mos: 12/12.
  * 96--105 (fazoviy jism) -- o'lchovlar skandan o'qildi, hajm
    kalitga mos: 10/10.
  * 106, 108, 113, 115 -- kalitga mos.

SOURCE_UNCLEAR (2 ta, §12 bo'yicha yashirilmaydi):

  * 97-masala: chizmada "9 cm" yorlig'i bor, lekin kalitdagi
    2373 cm^3 ni faqat 15x11x17 - 15x4x12 beradi; "9" o'lchov
    hech bir yoqqa tushmaydi. Yorliq KITOBDAGIDEK ko'chirildi,
    tuzatilmadi.
  * 107-masala: "Chiziq uzunligini toping" deyilgan, ammo
    chizmada BIRORTA HAM son yo'q -- masala shart bo'yicha
    yechilmaydi. Kalitda 8\pi turadi. Rasm skandagidek
    qayta chizildi, son QO'SHILMADI.

Manba: `IDC - 1.pdf` skani.
Ko'chirma KITOBDAGIDEK: shart o'zgartirilmaydi, son qo'shilmaydi.

    python tools/materials/andoza/idc_alg_bob10_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC_alg_10-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 10, 101, 114, 116
NOM = "Geometrik shakllar"

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi 106-masaladan
# oldin turadi (111-bet).
IQTIDORLI = 106

# Skanga tushmagan 108--109-betlardagi masalalar.
YOQ_BET = set(range(68, 92))
YOQ_MATN = (r"\textit{\small(kitobning 108--109-betlari skanga "
            r"tushmagan — shart yo'q; javobi kalitda bor)}")

SARLAVHA: dict[int, str] = {
    26: "26-35. Chizmadagi kataklar birlik kvadratlar bo'lsa, "
        "uchburchak yuzini toping.",
    36: "36-40. Pik formulasidan foydalanib berilgan shakllar "
        "yuzini hisoblang.",
    51: "51-55. Chizmalarda berilgan shakl perimetrini toping.",
    56: "56-60. Chizmadagi chiziq uzunligini toping.",
    61: "61-70. Bo'yalgan shaklaning yuzini toping",
    96: "96-105. Rasmda berilganlarga ko'ra jism hajmini toping.",
}


# ────────────────────── chizma yordamchilari ──────────────────────

def _burchak(pts: list[tuple[float, float]], i: int) -> str:
    """Yorliqni ko'pburchak MARKAZIDAN teskari tomonga qo'yadi."""
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    x, y = pts[i]
    gor = "west" if x > cx else "east"
    ver = "north" if y < cy else "south"
    return "%s %s" % (ver, gor)


def katak(ken: float, bal: float,
          pts: list[tuple[float, float]], nomlar: str) -> str:
    """Katakli fonda uchlari belgilangan ko'pburchak.

    `pts` — uchlar (katak birligida), `nomlar` — har uchning harfi
    (`pts` bilan bir tartibda). Kataklar birlik kvadrat.
    """
    t = [r"\begin{tikzpicture}[x=5.4mm,y=5.4mm,line width=0.5pt]",
         r"  \draw[gray!55,thin] (0,0) grid (%g,%g);" % (ken, bal),
         r"  \draw[line width=0.9pt] %s -- cycle;"
         % " -- ".join("(%g,%g)" % p for p in pts)]
    for i, (x, y) in enumerate(pts):
        t.append(r"  \fill (%g,%g) circle (1.2pt);" % (x, y))
        t.append(r"  \node[anchor=%s,inner sep=1.5pt,font=\small] "
                 r"at (%g,%g) {$%s$};"
                 % (_burchak(pts, i), x, y, nomlar[i]))
    t.append(r"\end{tikzpicture}")
    return "\n".join(t)


def rekt(pts: list[tuple[float, float]],
         yorliq: list[tuple[int, str]], birlik: str = "3.6mm") -> str:
    """Rektilinear ko'pburchak + tomon yorliqlari.

    `yorliq` — (tomon indeksi, matn) juftliklari; tomon `i` —
    `pts[i]` dan `pts[i+1]` gacha bo'lgan kesma. Yorliq tomonning
    o'rtasiga, ko'pburchak MARKAZIDAN tashqariga qo'yiladi.
    """
    n = len(pts)
    cx = sum(p[0] for p in pts) / n
    cy = sum(p[1] for p in pts) / n
    t = [r"\begin{tikzpicture}[x=%s,y=%s,line width=0.7pt]"
         % (birlik, birlik),
         r"  \draw %s -- cycle;" % " -- ".join("(%g,%g)" % p for p in pts)]
    for i, matn in yorliq:
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        if abs(x1 - x0) < 1e-9:            # tik tomon
            anc = "west" if mx > cx else "east"
        else:                              # yotiq tomon
            anc = "north" if my < cy else "south"
        t.append(r"  \node[anchor=%s,inner sep=2pt,font=\scriptsize] "
                 r"at (%g,%g) {%s};" % (anc, mx, my, matn))
    t.append(r"\end{tikzpicture}")
    return "\n".join(t)


def markaz(tikz: str) -> str:
    """Chizmani alohida markazlangan qatorga qo'yadi."""
    return "\n\n\\par\\vspace{1mm}\\centerline{%%\n%s}\\par\\vspace{1mm}\n" \
        % tikz


# ── aksonometriya (96--105) ───────────────────────────────────────
# Chuqurlik o'qi: bir birlik chuqurlik = (DX, DY) siljish.
DX, DY = 0.58, 0.40


def orqa(x: float, y: float, ch: float) -> tuple[float, float]:
    """(x,y) nuqtaning `ch` chuqurlikdagi surilgan holati."""
    return x + ch * DX, y + ch * DY


def quti(x: float, y: float, ken: float, bal: float, ch: float,
         old: float = 0.0) -> str:
    """Aksonometrik parallelepiped (faqat KO'RINADIGAN qirralar).

    Old yuzi `old` chuqurlikda, o'lchami `ken` x `bal`, chuqurligi
    `ch`. Yashirin qirralar chizilmaydi.
    """
    x0, y0 = orqa(x, y, old)
    x1, y1 = x0 + ken, y0 + bal
    ax, ay = orqa(x0, y1, ch)          # orqa tepa chap
    bx, by = ax + ken, ay              # orqa tepa o'ng
    cx, cy = orqa(x1, y0, ch)          # orqa past o'ng
    return "\n".join([
        r"  \draw (%.3f,%.3f) rectangle (%.3f,%.3f);" % (x0, y0, x1, y1),
        r"  \draw (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- "
        r"(%.3f,%.3f);" % (x0, y1, ax, ay, bx, by, x1, y1),
        r"  \draw (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);"
        % (x1, y0, cx, cy, bx, by),
    ])


def yorliq(x: float, y: float, anc: str, matn: str,
           ch: float = 0.0) -> str:
    x, y = orqa(x, y, ch)
    return (r"  \node[anchor=%s,inner sep=1.5pt] at (%.3f,%.3f) {%s};"
            % (anc, x, y, matn))


def jism(birlik: str, qismlar: list[str]) -> str:
    return ("\\begin{tikzpicture}[x=%s,y=%s,line width=0.5pt,"
            "font=\\scriptsize]\n%s\n\\end{tikzpicture}"
            % (birlik, birlik, "\n".join(qismlar)))


# ─────────────────────────── masalalar ───────────────────────────
# Masalalar KITOB TARTIBIDA. Ro'yxat indeksi + 1 = kitobdagi raqam.

MASALALAR: list[str] = []

# ── 101-bet, 1--15 ────────────────────────────────────────────
MASALALAR += [
    "Tomoni $8$ m ga teng bo'lgan kvadrat yuzini toping.",
    "Tomoni $12$ cm ga teng bo'lgan kvadrat perimetrini toping.",
    "Perimetri $16$ dm ga teng bo'lgan kvadrat yuzini toping.",
    "Perimetri $24$ m ga teng bo'lgan kvadrat yuzini toping.",
    "Yuzi $121\\ cm^{2}$ ga teng bo'lgan kvadrat perimetrini toping.",
    "Tomonlari $4$ cm va $6$ cm ga teng bo'lgan to'g'ri to'rtburchak "
    "perimetrini toping.",
    "Tomonari $12$ cm va $15$ cm ga teng bo'lgan to'g'ri to'rtburchak "
    "perimetrini toping.",
    "Tomonlari $3$ m va $5$ m ga teng bo'lgan to'g'ri to'rtburchak "
    "yuzini toping.",
    "Tomonlari $12$ m va $7$ m ga teng bo'lgan to'g'ri to'rtburchak "
    "yuzini toping.",
    "Perimetri $24$ m ga teng bo'lgan to'g'ri to'rtburchakning eni "
    "$5$ m ga teng. To'g'ri to'rtburchakning bo'yini toping.",
    "Perimetri $28$ cm ga teng bo'lgan to'g'ri to'rtburchakning bo'yi "
    "$3$ cm ga teng. To'g'ri to'rtburchakning enini toping.",
    "Yuzi $28\\ cm^{2}$ ga teng bo'lgan to'g'ri to'rtburchakning eni "
    "$4$ cm ga teng bo'lsa, uning perimetrini toping.",
    "Yuzi $51\\ m^{2}$ ga teng bo'lgan to'g'ri to'rtburchakning eni "
    "$3$ m ga teng bo'lsa, uning perimetrini toping.",
    "Perimetri $16$ cm ga teng bo'lgan to'g'ri to'rtburchakning eni "
    "$3$ cm ga teng bo'lsa, uning yuzini toping.",
    "Perimetri $22$ m ga teng bo'lgan to'g'ri to'rtburchakning bo'yi "
    "$7$ m ga teng bo'lsa, uning yuzini toping.",
]

# ── 102-bet, 16--27 ───────────────────────────────────────────
MASALALAR += [
    "Tomonining uzunligi $6$ m bo'lgan teng tomonli uchburchak "
    "perimetrini toping.",
    "Tomonlari $3$ cm, $4$ cm va $5$ cm bo'lgan uchburchak "
    "perimetrini toping.",
    "Tomonlari $12$ cm, $14$ cm va $16$ cm bo'lgan uhburchak "
    "perimetrini toping.",
    "Yon tomoni $5$ cm, asosi $4$ cm bo'lgan teng yonli uchburchak "
    "perimetrini toping.",
    "Uchburchakning eng katta tomoni $12$ cm ga teng. Agar qolgan "
    "tomonlari katta tomondan $2$ cm va $3$ cm ga qisqa bo'lsa, "
    "uning perimetrini toping.",
    "To'g'ri burchakli uchburchakning katetlari $5$ cm va $4$ cm ga "
    "teng. Uchburchakning yuzini toping.",
    "To'g'ri burchakli uchburchakning katetlari $12$ m va $6$ m ga "
    "teng. Uning yuzini toping.",
    "To'g'ri burchakli uchburchakning gipotenuzasi $10$ m ga, "
    "gipotenuzaga tushurilgan balandligi esa $4$ m ga teng. "
    "Bu uchburchak yuzini toping.",
    "To'g'ri burchakli uchburchakning yuzi $24\\ m^{2}$ ga teng. "
    "Agar uning bir kateti $6$ m ga teng bo'lsa, ikkinchi katetini "
    "toping.",
    "To'g'ri burchakli uchburchakning yuzi $16\\ cm^{2}$ ga, "
    "gipotenuzasiga tushirilgan balandligi $4$ cm ga teng. "
    "Uchburchak gipotenuzasi uzunligini toping.",
    markaz(katak(6, 4, [(2, 4), (0, 0), (6, 0)], "ABC")),
    markaz(katak(5, 4, [(5, 4), (0, 0), (5, 0)], "ABC")),
]

# ── 103-bet, 28--34 ───────────────────────────────────────────
MASALALAR += [
    markaz(katak(6, 3, [(0, 3), (1, 0), (6, 3)], "ABC")),
    markaz(katak(6, 3, [(0, 3), (6, 0), (6, 3)], "ABC")),
    markaz(katak(6, 3, [(0, 3), (6, 0), (1, 0)], "ABC")),
    markaz(katak(4, 4, [(0, 3), (4, 4), (2, 0)], "ABC")),
    markaz(katak(4, 3, [(0, 2), (4, 3), (2, 0)], "ABC")),
    markaz(katak(4, 4, [(0, 4), (4, 2), (2, 0)], "ABC")),
    markaz(katak(4, 4, [(4, 4), (3, 1), (0, 0)], "ABC")),
]

# ── 104-bet, 35--42 ───────────────────────────────────────────
MASALALAR += [
    markaz(katak(4, 3, [(4, 3), (3, 1), (0, 0)], "ABC")),
    markaz(katak(5, 4, [(2, 4), (0, 2), (2, 0), (5, 2)], "ABCD")),
    markaz(katak(4, 4, [(1, 4), (0, 1), (1, 0), (4, 3)], "ABCD")),
    markaz(katak(6, 4, [(0, 2), (2, 4), (6, 3), (4, 0), (2, 0)],
                 "ABCDE")),
    markaz(katak(5, 4, [(0, 3), (3, 4), (5, 2), (4, 0), (1, 1)],
                 "ABCDE")),
    markaz(katak(7, 4, [(2, 3), (4, 4), (7, 2), (5, 0), (3, 0),
                        (0, 1)], "ABCDEF")),
    "Radiusi $5$cm ga teng bo'lgan aylana uzunligini toping.",
    "Radiusi $2$cm ga teng bo'lgan aylana uzunligini toping.",
]

# ── 105-bet, 43--55 ───────────────────────────────────────────
MASALALAR += [
    "Diametri $12$ cm ga teng bo'lgan aylana uzunligini toping.",
    "Uzunligi $16\\pi$ m ga teng bo'lgan aylana radiusini toping.",
    "Uzunligi $12\\pi$ cm ga teng bo'lgan aylana diametrini toping.",
    "Radiusi $6$ cm bo'lgan doira yuzini toping.",
    "Radiusi $12$ cm bo'lgan doira yuzini toping.",
    "Diametri $14$ cm bo'lgan doira yuzini toping.",
    "Yuzi $121\\pi\\ cm^{2}$ bo'lgan doira radiusini toping.",
    "Yuzi $144\\pi\\ cm^{2}$ bo'lgan doira diametrini toping.",
]

# 51 — yorliqlari to'liq berilgan rektilinear shakl (perimetr 48).
MASALALAR += [markaz(rekt(
    [(2, 6), (8, 6), (8, 4), (10, 4), (10, 6), (14, 6), (14, 2),
     (12, 2), (12, 0), (10, 0), (10, 2), (6, 2), (6, 0), (4, 0),
     (4, 2), (0, 2), (0, 4), (2, 4)],
    [(0, "6"), (1, "2"), (2, "2"), (3, "2"), (4, "4"), (5, "4"),
     (6, "2"), (7, "2"), (8, "2"), (9, "2"), (10, "4"), (11, "2"),
     (12, "2"), (13, "2"), (14, "4"), (15, "2"), (16, "2"),
     (17, "2")]))]

# 52 — faqat gabarit berilgan zinapoya (17 cm x 20 cm, perimetr 74).
MASALALAR += [markaz(rekt(
    [(8, 20), (13.5, 20), (13.5, 16), (17, 16), (17, 0), (9.5, 0),
     (9.5, 5), (3.5, 5), (3.5, 8), (0, 8), (0, 14), (4.5, 14),
     (4.5, 17), (8, 17)],
    [], birlik="2.4mm").replace(
        r"\end{tikzpicture}",
        "  \\draw[line width=0.3pt,|<->|] (-2,0) -- (-2,20)\n"
        "    node[midway,anchor=east,font=\\scriptsize] {20 cm};\n"
        "  \\draw[line width=0.3pt,|<->|] (0,-2) -- (17,-2)\n"
        "    node[midway,anchor=north,font=\\scriptsize] {17 cm};\n"
        r"\end{tikzpicture}"))]

# 53 — o'ng tomoni 2 + 5 + 5 = 12 cm, asosi 16 cm (perimetr 56).
MASALALAR += [markaz(rekt(
    [(6, 12), (11.5, 12), (11.5, 10), (13.5, 10), (13.5, 5),
     (16, 5), (16, 0), (3.5, 0), (3.5, 6), (0, 6), (0, 8.5),
     (4, 8.5), (4, 10.5), (6, 10.5)],
    [(1, "2 cm"), (3, "5 cm"), (5, "5 cm"), (6, "16 cm")],
    birlik="2.9mm"))]

# 54 — perimetr 36.
MASALALAR += [markaz(rekt(
    [(3, 7), (8, 7), (8, 6), (7, 6), (7, 2), (10, 2), (10, 0),
     (2, 0), (2, 2), (0, 2), (0, 4), (3, 4)],
    [(0, "5 cm"), (1, "1 cm"), (4, "3 cm"), (6, "8 cm"),
     (9, "2 cm")], birlik="4.4mm"))]

# 55 — perimetr 28.
MASALALAR += [markaz(rekt(
    [(0, 7), (3, 7), (3, 6), (7, 6), (7, 3), (1, 3), (1, 0), (0, 0)],
    [(0, "3 cm"), (1, "1 cm"), (3, "3 cm"), (4, "6 cm"),
     (6, "1 cm"), (7, "7 cm")], birlik="5.2mm"))]

# ── 106-bet, 56--61 ───────────────────────────────────────────
# 56 — 4x3 to'g'ri to'rtburchakning uch tomoni + r=2 yarim aylana.
MASALALAR += [markaz(r"""\begin{tikzpicture}[x=6mm,y=6mm,line width=0.5pt]
  \draw[gray!55,thin] (0,0) grid (4,3);
  \draw[line width=0.9pt] (0,0) -- (0,3) -- (4,3) -- (4,0);
  \draw[line width=0.9pt] (0,0) arc (180:0:2);
\end{tikzpicture}""")]

# 57 — 6 birlikli asos, r=2 chorak aylana (14 + \pi).
MASALALAR += [markaz(r"""\begin{tikzpicture}[x=6mm,y=6mm,line width=0.5pt]
  \draw[gray!55,thin] (0,0) grid (6,3);
  \draw[line width=0.9pt] (0,3) -- (2,3);
  \draw[line width=0.9pt] (2,3) arc (180:270:2);
  \draw[line width=0.9pt] (4,1) -- (6,1) -- (6,0) -- (0,0) -- (0,3);
\end{tikzpicture}""")]

# 58 — 8x2 to'g'ri to'rtburchak; ustida r=2, tagida r=1 yarim aylana.
MASALALAR += [markaz(r"""\begin{tikzpicture}[x=5.4mm,y=5.4mm,line width=0.5pt]
  \draw[line width=0.9pt]
    (0,0) -- (0,2) -- (2,2) arc (180:0:2) -- (8,2) -- (8,0)
    -- (5,0) arc (0:180:1) -- cycle;
\end{tikzpicture}""")]

# 59 — asos 8; chorak (r=2) + yarim (r=2) + chorak (r=2) yoylar.
MASALALAR += [markaz(r"""\begin{tikzpicture}[x=5.4mm,y=5.4mm,line width=0.5pt]
  \draw[line width=0.9pt]
    (0,0) arc (180:90:2) arc (180:0:2) arc (90:0:2) -- cycle;
\end{tikzpicture}""")]

# 60 — chapda va o'ngda r=2, tepada va pastda r=1 yarim aylanalar.
MASALALAR += [markaz(r"""\begin{tikzpicture}[x=5.4mm,y=5.4mm,line width=0.5pt]
  \draw[gray!55,thin] (-3,-3) grid (3,3);
  \draw[line width=0.9pt]
    (-1,2) arc (90:270:2) arc (180:360:1) arc (270:450:2)
    arc (0:180:1);
\end{tikzpicture}""")]

# 61 — r=2 doira; chapga va pastga radiuslar; chap-past chorakdan
#      tashqarisi bo'yalgan (3\pi).
MASALALAR += [markaz(r"""\begin{tikzpicture}[x=5.4mm,y=5.4mm,line width=0.5pt]
  \draw[gray!55,thin] (-3,-3) grid (3,3);
  \fill[black!18] (0,0) circle (2);
  \fill[white] (0,0) -- (-2,0) arc (180:270:2) -- cycle;
  \draw[line width=0.9pt] (0,0) circle (2);
  \draw[line width=0.9pt] (-2,0) -- (0,0) -- (0,-2);
  \fill (-2,0) circle (1.6pt) (0,0) circle (1.6pt) (0,-2) circle (1.6pt);
\end{tikzpicture}""")]

# ── 107-bet, 62--67 ───────────────────────────────────────────
# 62 — tomoni 4 kvadrat + r=2 yarim aylana (16 + 2\pi).
MASALALAR += [markaz(r"""\begin{tikzpicture}[x=5.4mm,y=5.4mm,line width=0.5pt]
  \fill[black!18] (0,0) rectangle (4,4);
  \fill[black!18] (4,0) arc (270:90:2) -- cycle;
  \draw[line width=0.9pt] (0,0) -- (0,4) -- (4,4) arc (90:-90:2)
    -- (0,0);
  \draw[line width=0.9pt] (4,0) -- (4,4);
  \fill (0,0) circle (1.6pt) (0,4) circle (1.6pt)
        (4,0) circle (1.6pt) (4,4) circle (1.6pt);
\end{tikzpicture}""")]

# 63 — r=4 yarim aylana; ichida r=3 va r=1 yarim aylanalar (3\pi).
MASALALAR += [markaz(r"""\begin{tikzpicture}[x=4.4mm,y=4.4mm,line width=0.5pt]
  \fill[black!18] (0,0) arc (180:0:4) -- cycle;
  \fill[white] (0,0) arc (180:0:3) -- cycle;
  \fill[white] (6,0) arc (180:0:1) -- cycle;
  \draw[line width=0.8pt] (0,0) -- (8,0);
  \draw[line width=0.8pt] (0,0) arc (180:0:4);
  \draw[line width=0.8pt] (0,0) arc (180:0:3);
  \draw[line width=0.8pt] (6,0) arc (180:0:1);
  \fill (0,0) circle (1.6pt) (6,0) circle (1.6pt) (8,0) circle (1.6pt);
\end{tikzpicture}""")]

# 64 — r=3 yarim aylana - r=2 yarim aylana + pastdagi r=1 (3\pi).
MASALALAR += [markaz(r"""\begin{tikzpicture}[x=5.4mm,y=5.4mm,line width=0.5pt]
  \fill[black!18] (0,0) arc (180:0:3) -- cycle;
  \fill[white] (0,0) arc (180:0:2) -- cycle;
  \fill[black!18] (4,0) arc (180:360:1) -- cycle;
  \draw[line width=0.8pt] (0,0) -- (6,0);
  \draw[line width=0.8pt] (0,0) arc (180:0:3);
  \draw[line width=0.8pt] (0,0) arc (180:0:2);
  \draw[line width=0.8pt] (4,0) arc (180:360:1);
  \fill (0,0) circle (1.6pt) (4,0) circle (1.6pt) (6,0) circle (1.6pt);
\end{tikzpicture}""")]

# 65 — tomoni 2 kvadrat; chap, o'ng va past tomonida r=1 yarim
#      doira qo'shilgan, tepasida r=1 yarim doira o'yilgan (\pi + 4).
MASALALAR += [markaz(r"""\begin{tikzpicture}[x=7mm,y=7mm,line width=0.5pt]
  \fill[black!18] (-1,1) arc (180:360:1) arc (90:-90:1)
    arc (0:-180:1) arc (-90:-270:1) -- cycle;
  \draw[line width=0.8pt] (-1,1) arc (180:360:1) arc (90:-90:1)
    arc (0:-180:1) arc (-90:-270:1) -- cycle;
  \fill (-1,1) circle (1.6pt) (1,1) circle (1.6pt)
        (-1,-1) circle (1.6pt) (1,-1) circle (1.6pt);
\end{tikzpicture}""")]

# 66 — tomoni 2 kvadrat; ichida chap va o'ng tomonga tayangan
#      ikkita r=1 yarim doira (oq), tepasida va o'ngida r=1
#      yarim doira (bo'yalgan). Javob 4.
MASALALAR += [markaz(r"""\begin{tikzpicture}[x=8mm,y=8mm,line width=0.5pt]
  \fill[black!18] (0,0) rectangle (2,2);
  \fill[white] (0,2) arc (90:-90:1) -- cycle;
  \fill[white] (2,0) arc (-90:-270:1) -- cycle;
  \fill[black!18] (0,2) arc (180:0:1) -- cycle;
  \fill[black!18] (2,2) arc (90:-90:1) -- cycle;
  \draw[line width=0.8pt] (0,0) rectangle (2,2);
  \draw[line width=0.8pt] (0,2) arc (90:-90:1);
  \draw[line width=0.8pt] (2,0) arc (-90:-270:1);
  \draw[line width=0.8pt] (0,2) arc (180:0:1);
  \draw[line width=0.8pt] (2,2) arc (90:-90:1);
  \node[anchor=east,font=\scriptsize] at (0,1) {$2$};
\end{tikzpicture}""")]

# 67 — r=2 yarim aylanali "stadion" + ichki r=2 doira (2\pi + 8).
MASALALAR += [markaz(r"""\begin{tikzpicture}[x=6mm,y=6mm,line width=0.5pt]
  \fill[black!18] (0,-2) arc (270:90:2) -- (2,2) arc (90:-90:2)
    -- cycle;
  \fill[white] (0,-2) arc (270:450:2) -- cycle;
  \draw[line width=0.8pt] (0,-2) arc (270:90:2) -- (2,2)
    arc (90:-90:2) -- cycle;
  \draw[line width=0.8pt] (0,0) circle (2);
  \draw[line width=0.8pt] (0,-2) -- (0,2);
  \node[anchor=north,font=\scriptsize] at (1,-2) {$2$};
\end{tikzpicture}""")]

# ── 108--109-bet, 68--91: SKANDA YO'Q ─────────────────────────
MASALALAR += [YOQ_MATN] * 24

# ── 110-bet, 92--96 ───────────────────────────────────────────
MASALALAR += [
    "Eni va bo'yi $5$ ga teng bo'lgan to'g'ri burchakli "
    "parallelepipedning to'la sirti $130$ ga teng bo'lsa, uning "
    "balandligini toping.",
    "Hajmi $128$ ga teng bo'lgan to'g'ri burchakli "
    "parallelepipedning asosi kvadratdan iborat. Agar parallelepiped "
    "balandligi $8$ ga teng bo'lsa, uning qirralar yig'indisini "
    "toping.",
    "Qirralari yig'indisi $48$ ga teng bo'lgan to'g'ri burchakli "
    "parallelepipedning eni va bo'yi $3$ va $5$ ga teng. "
    "Parallelepiped hajmini toping.",
    "Asosi kvadratdan iborat bo'lgan to'g'ri burchakli parallelepiped "
    "hajmi $150$ ga teng. Agar parallelpiped balandligi $6$ ga teng "
    "bo'lsa, uning to'la sirti yuzini toping.",
]


# ── 110-bet, 96; 111-bet, 97--105 ─────────────────────────────
# Aksonometrik jismlar: chuqurlik o'qi (0.55,0.38).

# 96 — asos 12x15x3 dm; ustida blok (5 keng, 6 balandlik, 8
#      chuqurlik), old tomonda 7 dm ochiq yo'lak qoladi.
MASALALAR += [markaz(jism("2.3mm", [
    quti(0, 0, 12, 3, 15),
    quti(6, 3, 5, 6, 8, old=7),
    yorliq(6, 0, "north", "$12$ dm"),
    yorliq(12, 0, "north west", "$15$ dm", ch=7.5),
    yorliq(12, 1.5, "west", "$3$ dm", ch=15),
    yorliq(11, 6, "west", "$6$ dm", ch=11),
    yorliq(9.5, 3, "north west", "$7$ dm", ch=3.5),
    yorliq(8.5, 9, "south", "$5$ dm", ch=11),
]))]

# 97 — 15x11x17 cm; o'ng qismining old yuzi 5 cm balandlikdan
#      yuqorida 4 cm ichkariga botiq. Faqat ko'rinadigan qirralar.
def _97() -> str:
    o = orqa
    P = "(%.3f,%.3f)"
    q = []
    # old yuzlar
    q.append(r"  \draw (0,0) rectangle (6,17);")
    q.append(r"  \draw (6,0) rectangle (15,5);")
    q.append(r"  \draw " + P % o(6, 5, 4) + " rectangle " + P % o(15, 17, 4)
             + ";")
    # javon (5 cm balandlikdagi gorizontal yuza)
    q.append(r"  \draw (6,5) -- (15,5) -- " + P % o(15, 5, 4) + " -- "
             + P % o(6, 5, 4) + ";")
    # chap plita: tepa yuzi va o'ng yon yuzi
    q.append(r"  \draw (0,17) -- " + P % o(0, 17, 11) + " -- "
             + P % o(6, 17, 11) + " -- (6,17);")
    q.append(r"  \draw (6,17) -- " + P % o(6, 17, 4) + ";")
    # ustki blok: tepa yuzi
    q.append(r"  \draw " + P % o(6, 17, 4) + " -- " + P % o(6, 17, 11)
             + " -- " + P % o(15, 17, 11) + " -- " + P % o(15, 17, 4) + ";")
    # o'ng yon yuz
    q.append(r"  \draw (15,0) -- " + P % o(15, 0, 11) + " -- "
             + P % o(15, 17, 11) + ";")
    q += [
        yorliq(7.5, 0, "north", "$15$ cm"),
        yorliq(3, 17, "south", "$6$ cm"),
        yorliq(6, 17, "south east", "$4$ cm", ch=2),
        yorliq(15, 8.5, "west", "$17$ cm", ch=11),
        yorliq(15, 0, "north west", "$11$ cm", ch=5.5),
        yorliq(10.5, 5, "south", "$5$ cm"),
    ]
    return jism("1.9mm", q)


MASALALAR += [markaz(_97())]

# 98 — 16x8x9 cm; tepasidan 6 keng, 4 chuqur o'yiq (U shakl).
MASALALAR += [markaz(r"""\begin{tikzpicture}[x=1.9mm,y=1.9mm,line width=0.5pt,
    font=\scriptsize]
  \def\dx{0.58}\def\dy{0.40}
  \draw (0,0) -- (0,9) -- (5,9) -- (5,5) -- (11,5) -- (11,9)
        -- (16,9) -- (16,0) -- cycle;
  \draw (0,9) -- ++(8*\dx,8*\dy) -- ++(5,0) -- (5,9);
  \draw (5,5) -- ++(8*\dx,8*\dy) -- ++(6,0) -- (11,5);
  \draw (5,5) ++(8*\dx,8*\dy) -- ++(0,4);
  \draw (11,5) ++(8*\dx,8*\dy) -- ++(0,4);
  \draw (11,9) -- ++(8*\dx,8*\dy) -- ++(5,0) -- (16,9);
  \draw (16,0) -- ++(8*\dx,8*\dy);
  \node[anchor=north] at (8,0) {$16$ cm};
  \node[anchor=south] at (2.5,9) {$5$ cm};
  \node[anchor=south] at (13.5,9) {$5$ cm};
  \node[anchor=west] at (11.4,7) {$4$ cm};
  \node[anchor=west] at (16+8*\dx+0.4,8*\dy/2+4) {$9$ cm};
  \node[anchor=north west] at (16+4*\dx,4*\dy) {$8$ cm};
\end{tikzpicture}""")]

# 99 — pastki qism 15x11x15 cm, ustidagi qism 15x7x6 cm
#      (oldi tekis, orqa tepasida 4 cm chuqurlikdagi o'yiq).
MASALALAR += [markaz(jism("1.7mm", [
    quti(0, 0, 15, 15, 11),
    quti(0, 15, 15, 6, 7),
    yorliq(7.5, 0, "north", "$15$ cm"),
    yorliq(0, 10.5, "east", "$21$ cm"),
    yorliq(7.5, 21, "south", "$9$ cm", ch=7),
    yorliq(15, 18, "west", "$15$ cm", ch=7),
    yorliq(15, 15, "north west", "$4$ cm", ch=9),
    yorliq(15, 0, "north west", "$11$ cm", ch=5.5),
]))]

# 100 — asos 13x7x3 dm; ustida blok (yorliqlari 4, 8, 4 dm).
MASALALAR += [markaz(jism("2.3mm", [
    quti(0, 0, 13, 3, 7),
    quti(1, 3, 5, 4, 4, old=2),
    yorliq(6.5, 0, "north", "$13$ dm"),
    yorliq(13, 0, "north west", "$7$ dm", ch=3.5),
    yorliq(13, 1.5, "west", "$3$ dm", ch=7),
    yorliq(6, 7, "west", "$4$ dm", ch=6),
    yorliq(7.5, 5.5, "south west", "$8$ dm", ch=4),
    yorliq(1, 5, "east", "$4$ dm", ch=2),
]))]

# 101 — zinapoyali prizma: eni 11, chuqurlik 6, chapdan 7, o'ngdan
#       10 balandlik, ustki pog'ona 5 cm.
MASALALAR += [markaz(r"""\begin{tikzpicture}[x=2.6mm,y=2.6mm,line width=0.5pt,
    font=\scriptsize]
  \def\dx{0.58}\def\dy{0.40}
  \draw (0,0) -- (11,0) -- (11,10) -- (6,10) -- (6,7) -- (0,7)
        -- cycle;
  \draw (0,7) -- ++(6*\dx,6*\dy) -- ++(6,0);
  \draw (6,10) -- ++(6*\dx,6*\dy) -- ++(5,0) -- (11,10);
  \draw (6,7) ++(6*\dx,6*\dy) -- ++(0,3);
  \draw (11,0) -- ++(6*\dx,6*\dy);
  \node[anchor=north] at (5.5,0) {$11$ cm};
  \node[anchor=east] at (3,8.6) {$7$ cm};
  \node[anchor=west] at (11+6*\dx+0.4,6*\dy+5) {$10$ cm};
  \node[anchor=south] at (8.5+3*\dx,10+3*\dy) {$5$ cm};
  \node[anchor=north west] at (11+3*\dx,3*\dy) {$6$ cm};
\end{tikzpicture}""")]

# 102 — 25x15x15 cm; orqa tepasidan 10 keng, 7 chuqur, 5 balandlik
#       o'yiq.
MASALALAR += [markaz(r"""\begin{tikzpicture}[x=1.5mm,y=1.5mm,line width=0.5pt,
    font=\scriptsize]
  \def\dx{0.58}\def\dy{0.40}
  \draw (0,0) rectangle (25,15);
  \draw (0,15) -- ++(15*\dx,15*\dy) -- ++(25,0) -- (25,15);
  \draw (25,0) -- ++(15*\dx,15*\dy);
  \draw (5+8*\dx,15+8*\dy) -- ++(0,-5) -- ++(10,0) -- ++(0,5);
  \draw (5+8*\dx,15+8*\dy-5) -- ++(7*\dx,7*\dy) -- ++(10,0)
        -- ++(0,5);
  \draw (5+8*\dx+10,15+8*\dy-5) -- ++(7*\dx,7*\dy);
  \node[anchor=north] at (12.5,0) {$25$ cm};
  \node[anchor=west] at (25+15*\dx+0.5,15*\dy+7.5) {$15$ cm};
  \node[anchor=north west] at (25+7*\dx,7*\dy) {$15$ cm};
  \node[anchor=south] at (10+8*\dx,15+8*\dy+0.2) {$10$ cm};
  \node[anchor=east] at (5+8*\dx-0.3,15+8*\dy-2.5) {$5$ cm};
  \node[anchor=north west] at (5+8*\dx+10+3.5*\dx,15+8*\dy-5+3.5*\dy)
    {$7$ cm};
\end{tikzpicture}""")]

# 103 — 13x12x3 dm plita; ustida 5x6 dm to'g'ri to'rtburchakli teshik.
MASALALAR += [markaz(r"""\begin{tikzpicture}[x=2.4mm,y=2.4mm,line width=0.5pt,
    font=\scriptsize]
  \def\dx{0.58}\def\dy{0.40}
  \draw (0,0) -- (13,0) -- (13,3) -- (0,3) -- cycle;
  \draw (0,3) -- ++(12*\dx,12*\dy) -- ++(13,0) -- (13,3);
  \draw (13,0) -- ++(12*\dx,12*\dy);
  \draw (4+3*\dx,3+3*\dy) -- ++(5,0) -- ++(6*\dx,6*\dy) -- ++(-5,0)
        -- cycle;
  \node[anchor=north] at (6.5,0) {$13$ dm};
  \node[anchor=east] at (0,1.5) {$3$ dm};
  \node[anchor=south east] at (5*\dx,5*\dy+3) {$12$ dm};
  \node[anchor=south east] at (4+3*\dx+3*\dx,3+3*\dy+3*\dy) {$6$ dm};
  \node[anchor=north] at (6.5+3*\dx,3+3*\dy) {$5$ dm};
\end{tikzpicture}""")]

# 104 — zinapoyali prizma: eni 9, chuqurlik 5, chapdan 6, o'ngdan 3,
#       pog'ona keni 4 cm.
MASALALAR += [markaz(r"""\begin{tikzpicture}[x=3mm,y=3mm,line width=0.5pt,
    font=\scriptsize]
  \def\dx{0.58}\def\dy{0.40}
  \draw (0,0) -- (9,0) -- (9,3) -- (5,3) -- (5,6) -- (0,6) -- cycle;
  \draw (0,6) -- ++(5*\dx,5*\dy) -- ++(5,0) -- (5,6);
  \draw (5,3) -- ++(5*\dx,5*\dy) -- ++(4,0) -- (9,3);
  \draw (5,3) ++(5*\dx,5*\dy) -- ++(0,3);
  \draw (9,0) -- ++(5*\dx,5*\dy);
  \node[anchor=north] at (4.5,0) {$9$ cm};
  \node[anchor=east] at (0,3) {$6$ cm};
  \node[anchor=west] at (9+5*\dx+0.4,5*\dy+1.5) {$3$ cm};
  \node[anchor=south] at (7+2.5*\dx,3+2.5*\dy) {$4$ cm};
  \node[anchor=north west] at (9+2.5*\dx,2.5*\dy) {$5$ cm};
\end{tikzpicture}""")]

# 105 — trapetsiya asosli prizma: asoslari 19 va 11, balandligi 8,
#       chuqurligi 6 dm.
MASALALAR += [markaz(r"""\begin{tikzpicture}[x=2.2mm,y=2.2mm,line width=0.5pt,
    font=\scriptsize]
  \def\dx{0.58}\def\dy{0.40}
  \draw (0,0) -- (19,0) -- (11,8) -- (0,8) -- cycle;
  \draw (0,8) -- ++(6*\dx,6*\dy) -- ++(11,0) -- (11,8);
  \draw (11,8) ++(6*\dx,6*\dy) -- ++(8,-8);
  \draw (19,0) -- ++(6*\dx,6*\dy);
  \node[anchor=north] at (9.5,0) {$19$ dm};
  \node[anchor=east] at (0,4) {$8$ dm};
  \node[anchor=south] at (5.5+3*\dx,8+6*\dy) {$11$ dm};
  \node[anchor=south east] at (3*\dx,8+3*\dy) {$6$ dm};
\end{tikzpicture}""")]

# ── 111-bet, 106 (Iqtidorli o'quvchilar uchun) ────────────────
MASALALAR += ["Bo'yalgan shakl yuzini toping." + markaz(
    r"""\begin{tikzpicture}[x=6.5mm,y=6.5mm,line width=0.5pt,
    font=\scriptsize]
  \fill[black!18] (0,4) -- (4,4) arc (0:-90:4) -- cycle;
  \fill[black!18] (0,4) arc (180:0:2) -- cycle;
  \fill[white] (0,4) arc (90:-90:2) -- cycle;
  \draw[line width=0.8pt] (0,0) -- (0,4);
  \draw[line width=0.8pt] (0,4) arc (180:0:2);
  \draw[line width=0.8pt] (4,4) arc (0:-90:4);
  \draw[line width=0.8pt] (0,4) arc (90:-90:2);
  \node[anchor=east] at (0,2) {$4$};
\end{tikzpicture}""")]

# ── 112-bet, 107--112 ─────────────────────────────────────────
# 107 — chizmada BIRORTA SON YO'Q (SOURCE_UNCLEAR; §12).
MASALALAR += ["Chiziq uzunligini toping." + markaz(
    r"""\begin{tikzpicture}[x=4.4mm,y=4.4mm,line width=0.7pt]
  % markaziy tana: tepa va past yarim aylana (r=2) + tik yon tomonlar
  \draw (-2,1) arc (180:0:2) -- (2,-1) arc (0:-180:2) -- cycle;
  % chap ilmoq
  \draw (-2,1) .. controls (-3.6,1.0) and (-4.6,0.1) .. (-4.4,-1.2);
  \draw (-4.4,-1.2) .. controls (-4.2,-0.2) and (-3.1,-0.9) .. (-2,-1);
  % o'ng ilmoq
  \draw (2,1) .. controls (3.6,1.0) and (4.6,0.1) .. (4.4,-1.2);
  \draw (4.4,-1.2) .. controls (4.2,-0.2) and (3.1,-0.9) .. (2,-1);
\end{tikzpicture}""")]

MASALALAR += [
    "$A$; $B$ va $C$ nuqtalar mos ravishda o'rtacha, kichik va katta "
    "radiusli aylana markazlari. $C$ nuqta $AB$ kesma o'rtasi. "
    "Agar $BD=8$ bo'lsa, bo'yalgan sohalarning chegaralari "
    "uzunliklari yig'indisini toping." + markaz(
        r"""\begin{tikzpicture}[x=3.4mm,y=3.4mm,line width=0.5pt,
    font=\scriptsize]
  \fill[black!18,even odd rule] (2,0) circle (6) (4,0) circle (4);
  \fill[black!18,even odd rule] (4,0) circle (4) (0,0) circle (2);
  \fill[white] (0,0) circle (2);
  \draw[line width=0.8pt] (2,0) circle (6);
  \draw[line width=0.8pt] (4,0) circle (4);
  \draw[line width=0.8pt] (0,0) circle (2);
  \draw[line width=0.8pt] (0,0) -- (8,0);
  \fill (0,0) circle (1.5pt) (2,0) circle (1.5pt)
        (4,0) circle (1.5pt) (8,0) circle (1.5pt);
  \node[anchor=south east] at (0,0) {$B$};
  \node[anchor=south east] at (2,0) {$C$};
  \node[anchor=south east] at (4,0) {$A$};
  \node[anchor=south west] at (8,0) {$D$};
\end{tikzpicture}"""),
    "Eni, bo'yi va balandligi $7,8$ va $9$ ga teng bo'lgan to'g'ri "
    "burchakli parallelepiped sirti bo'yab chiqildi. Parallelepiped "
    "birlik kubchalarga ajratilganda nechta kubning ko'pi bilan "
    "$1$ ta yog'i bo'yalgan?",
    "Qirrasi $5$ cm bo'lgan kubning sirti qizil rangga bo'yaldi. "
    "Kub tomoni $1$ cm bo'lgan kichik kubchalarga bo'lib chiqildi. "
    "Agar $1\\ cm^{2}$ yuzani bo'yash uchun $0{,}5$ gramm bo'yoq "
    "ketsa, kubchalarning bo'yalmay qolgan yoqlarini bo'yash uchun "
    "qancha bo'yoq kerak?",
    "Tomonlari $1000\\times1000$ bo'lgan kvadrat shaklidagi maydon "
    "tomonlari $4\\times4$ va $3\\times6$ bo'lgan maydonchalarga "
    "panjara bilan ajratib chiqildi. Panjaralarning umumiy "
    "uzunligini toping.",
    "Tomonlari $1000\\times1000$ bo'lgan kvadrat shaklidagi maydon "
    "tomonlari $12\\times6$ va $20\\times5$ bo'lgan maydonchalarga "
    "panjara bilan ajratib chiqildi. Panjaralarning umumiy "
    "uzunligini toping.",
]

# ── 113-bet, 113--116 ─────────────────────────────────────────


def _piramida() -> str:
    """113-masala: 8+6+4+2 = 20 birlik kvadratdan iborat shakl."""
    qator = [(0, 8), (1, 7), (2, 6), (3, 5)]      # (chap, o'ng)
    t = [r"\begin{tikzpicture}[x=3.4mm,y=3.4mm,line width=0.5pt,"
         r"font=\scriptsize]"]
    for y, (a, b) in enumerate(qator):
        t.append(r"  \fill[black!12] (%d,%d) rectangle (%d,%d);"
                 % (a, y, b, y + 1))
        for x in range(a, b):
            t.append(r"  \draw (%d,%d) rectangle (%d,%d);"
                     % (x, y, x + 1, y + 1))
    t += [r"  \draw[line width=0.8pt,densely dashed] (0,0) -- (7,2);",
          r"  \node[anchor=north east] at (0,0) {$A$};",
          r"  \node[anchor=south west] at (7,2) {$B$};",
          r"\end{tikzpicture}"]
    return "\n".join(t)


def _oltiburchak(cx: float, cy: float, s: float, burish: float) -> str:
    """Markazi (cx,cy), tomoni s bo'lgan muntazam oltiburchak."""
    import math
    pts = []
    for k in range(6):
        a = math.radians(burish + 60 * k)
        pts.append("(%.3f,%.3f)" % (cx + s * math.cos(a),
                                    cy + s * math.sin(a)))
    return " -- ".join(pts)


def _114() -> str:
    a, b = 3.0, 5.0          # to'g'ri to'rtburchak eni va bo'yi
    import math
    h = math.sqrt(3) / 2.0
    t = [r"\begin{tikzpicture}[x=3.2mm,y=3.2mm,line width=0.5pt]"]
    # tepa va past: tomoni a bo'lgan oltiburchak (tomoni yotiq)
    for cy, sgn in ((b + a * h, 1), (-a * h, -1)):
        t.append(r"  \fill[black!12] %s -- cycle;"
                 % _oltiburchak(a / 2.0, cy, a, 30))
        t.append(r"  \draw %s -- cycle;"
                 % _oltiburchak(a / 2.0, cy, a, 30))
    # chap va o'ng: tomoni b bo'lgan oltiburchak (tomoni tik)
    for cx in (-b * h, a + b * h):
        t.append(r"  \fill[black!12] %s -- cycle;"
                 % _oltiburchak(cx, b / 2.0, b, 0))
        t.append(r"  \draw %s -- cycle;"
                 % _oltiburchak(cx, b / 2.0, b, 0))
    t.append(r"  \fill[black!12] (0,0) rectangle (%g,%g);" % (a, b))
    t.append(r"  \draw[line width=0.9pt] (0,0) rectangle (%g,%g);"
             % (a, b))
    t.append(r"\end{tikzpicture}")
    return "\n".join(t)


MASALALAR += [
    "Quyida berilgan shakl bir nechta teng kvadratlardan tashkil "
    "topgan. Bu shaklni $AB$ kesma bo'yicha qirqib ikkita bo'lakka "
    "ajratildi. Bu bo'laklarning yuzlari nisbatini toping."
    + markaz(_piramida()),
    "To'g'ri to'rtburchakning barcha tomonlariga rasmdagidek teng "
    "tomonli oltiburchaklar chizildi. Natijada hosil bo'lgan "
    "shaklning perimetri $65$ cm bo'ldi. Shunga ko'ra, to'g'ri "
    "to'rtburchakning perimetrini toping." + markaz(_114()),
    "Quyida berilgan shaklda uchta $ABCD$, $DEFG$ va $GHIJ$ kvadrat "
    "o'zaro yonma-yon joylashtirilgan. Kvadratlarning tomonlari "
    "uzunliklari $6$ cm, $4$ cm va $2$ cm bo'lsa, bo'yalgan "
    "shaklning yuzini toping$(cm^{2})$." + markaz(
        r"""\begin{tikzpicture}[x=3.4mm,y=3.4mm,line width=0.5pt,
    font=\scriptsize]
  \fill[black!12] (0,0) rectangle (6,6);
  \fill[black!12] (6,0) rectangle (10,4);
  \fill[black!12] (10,0) rectangle (12,2);
  \fill[white] (0,0) -- (6,6) -- (12,2) -- cycle;
  \draw (0,0) rectangle (6,6);
  \draw (6,0) rectangle (10,4);
  \draw (10,0) rectangle (12,2);
  \draw[line width=0.8pt] (0,0) -- (6,6);
  \draw[line width=0.8pt] (0,0) -- (12,2);
  \node[anchor=north east] at (0,0) {$A$};
  \node[anchor=south east] at (0,6) {$B$};
  \node[anchor=south west] at (6,6) {$C$};
  \node[anchor=north] at (6,0) {$D$};
  \node[anchor=south west] at (6,4) {$E$};
  \node[anchor=south west] at (10,4) {$F$};
  \node[anchor=north] at (10,0) {$G$};
  \node[anchor=south west] at (10,2) {$H$};
  \node[anchor=south west] at (12,2) {$I$};
  \node[anchor=north west] at (12,0) {$J$};
\end{tikzpicture}"""),
    "$4$ ta kvadrat quyidagicha terib chiqildi. Agar $O$ nuqta o'zi "
    "yotgan kesmaning o'rtasi bo'lsa, bo'yalgan qism yuzi shakl "
    "yuzining qanday qismini tashkil qiladi?" + markaz(
        r"""\begin{tikzpicture}[x=13mm,y=13mm,line width=0.5pt,
    font=\scriptsize]
  \fill[black!45] (-1.5,-0.5) -- (-0.5,-0.5) -- (-0.5,-0.16667)
    -- cycle;
  \fill[black!45] (-0.5,-0.16667) -- (0,0) -- (-0.5,0) -- cycle;
  \fill[black!45] (0,0) -- (0.5,0.16667) -- (0.5,0) -- cycle;
  \fill[black!45] (0.5,0.16667) -- (1.5,0.5) -- (0.5,0.5) -- cycle;
  \draw (-0.5,-1) rectangle (0.5,0);
  \draw (-0.5,0) rectangle (0.5,1);
  \draw (-1.5,-0.5) rectangle (-0.5,0.5);
  \draw (0.5,-0.5) rectangle (1.5,0.5);
  \draw[line width=0.8pt] (-1.5,-0.5) -- (1.5,0.5);
  \fill (0,0) circle (1.1pt);
  \node[anchor=south east,inner sep=1.5pt] at (0,0) {$O$};
\end{tikzpicture}"""),
]


def masalalar() -> list[tuple[int, str]]:
    return list(enumerate(MASALALAR, 1))


# Kitobning 114-betidagi JAVOBLAR bo'limi (1--116, AYNAN).
KALIT = [
    "$64\\ m^{2}$", "$48\\ cm$", "$16\\ dm^{2}$", "$36\\ m^{2}$",
    "$44$ cm", "$20$ cm", "$54$ cm", "$15\\ m^{2}$", "$84\\ m^{2}$",
    "$7$ m", "$11$ cm", "$22$ cm", "$40$ m", "$15\\ cm^{2}$",
    "$28\\ m^{2}$", "$18$ m", "$12$ cm", "$42$ cm", "$14$ cm",
    "$31$ cm", "$10\\ cm^{2}$", "$36\\ m^{2}$", "$20\\ m^{2}$",
    "$8$ m", "$8$ cm",
    "$12$", "$10$", "$9$", "$9$", "$7{,}5$", "$7$", "$5$", "$6$",
    "$4$", "$2{,}5$", "$10$", "$8$", "$15$", "$12$", "$16{,}5$",
    "$10\\pi\\ cm$", "$4\\pi\\ cm$", "$12\\pi\\ cm$", "$8$m",
    "$12$cm", "$36\\pi\\ cm^{2}$", "$144\\pi\\ cm^{2}$",
    "$49\\ cm^{2}$", "$11$ cm", "$24$ cm",
    "$48$ cm", "$74$ cm", "$56$ cm", "$36$ cm", "$28$ cm",
    "$10+2\\pi$", "$14+\\pi$", "$14+3\\pi$", "$8+4\\pi$", "$6\\pi$",
    "$3\\pi$", "$16+2\\pi$", "$3\\pi$", "$3\\pi$", "$\\pi+4$",
    "$4$", "$2\\pi+8$",
    "$4\\pi$", "$19$", "$7+2\\pi$", "$125$", "$54$", "$64$", "$48$",
    "$54$", "$64$", "$144$", "$600$", "$64$", "$27$",
    "$120$", "$48$", "$3$", "$24$", "$36$", "$3$", "$13$", "$44$",
    "$126$", "$208$",
    "$120$", "$4$", "$64$", "$60$", "$170$",
    "$780dm^{3}$", "$2373cm^{3}$", "$960cm^{3}$", "$3105cm^{3}$",
    "$333dm^{3}$", "$552cm^{3}$", "$5275cm^{3}$", "$378dm^{3}$",
    "$210cm^{3}$", "$720dm^{3}$",
    "$4\\pi$", "$8\\pi$", "$24\\pi$", "$424$", "$300g$",
    "$502000$", "$252000$",
    "$\\dfrac{2}{3}$", "$\\dfrac{65}{6}$", "$26$", "$\\dfrac{5}{48}$",
]

BOSH = r"""%% ===============================================================
%%  IDC-1 · 10-mavzu «Geometrik shakllar» — ASL KO'CHIRMA
%%  Ichki hujjat. O'quvchiga BERILMAYDI.
%% ===============================================================
\documentclass[10pt,a4paper]{article}
\usepackage{fontspec}
\usepackage{amsmath,amssymb}
\usepackage[a4paper,margin=14mm]{geometry}
\usepackage{multicol}
\usepackage{enumitem}
\usepackage{tikz}
\usepackage{xcolor}
\usetikzlibrary{calc}
\setmainfont{Times New Roman}
\definecolor{brand}{HTML}{1B2A6B}
\newcommand{\naz}{}
\newcommand{\masala}[1]{\par\vspace{1.2mm}\noindent
  \textbf{#1.}~\ignorespaces}
\newcommand{\guruh}[1]{\par\vspace{2mm}\noindent
  {\bfseries #1}\par\vspace{0.8mm}}
\setlength{\parindent}{0pt}
\setlength{\columnsep}{7mm}

\begin{document}
{\centering{\color{brand}\Large\textbf{10. GEOMETRIK SHAKLLAR}}\par
 \vspace{1mm}{\small 101--114-bet · 116 masala}\par\vspace{3mm}}

\begin{multicols}{2}
"""

OXIR = r"""
\end{multicols}

\vspace{3mm}
{\centering{\color{brand}\naz\large\textbf{JAVOBLAR}}\par\vspace{1.5mm}}

{\footnotesize
\begin{multicols}{4}
\raggedcolumns
\begin{enumerate}[leftmargin=*,itemsep=1.2pt,topsep=0pt]
%s
\end{enumerate}
\end{multicols}}

\end{document}
"""

KICHIK: dict[int, str] = {}


def main() -> int:
    m = masalalar()
    raqamlar = [x[0] for x in m]
    if raqamlar != list(range(1, JAMI + 1)):
        yoq = sorted(set(range(1, JAMI + 1)) - set(raqamlar))
        ortiq = sorted(set(raqamlar) - set(range(1, JAMI + 1)))
        raise SystemExit("XATO: masala tartibi uzilgan. Yo'q: %s, ortiq: %s"
                         % (yoq, ortiq))
    if len(KALIT) != JAMI:
        raise SystemExit("XATO: kalitda %d ta javob (kerak %d)"
                         % (len(KALIT), JAMI))

    tana = [BOSH]
    for no, matn in m:
        if no in KICHIK:
            matn = "{%s %s}" % (KICHIK[no], matn)
        if no in SARLAVHA:
            tana.append("\n\\guruh{%s}\n" % SARLAVHA[no])
        if no == IQTIDORLI:
            tana.append("\n\\vspace{2mm}\\par\\noindent"
                        "{\\color{brand}\\naz\\small\\textbf{Iqtidorli "
                        "o'quvchilar uchun}}\\par\n")
        tana.append("\n\\masala{%d} %s\n" % (no, matn))
    tana.append(OXIR % "\n".join("\\item %s" % j for j in KALIT))

    CHIQISH.parent.mkdir(parents=True, exist_ok=True)
    CHIQISH.write_text("".join(tana), encoding="utf-8")
    print("Yozildi: %s" % CHIQISH.relative_to(ILDIZ))
    print("  masala: %d" % len(m))
    print("  chizmali: %d"
          % sum(1 for _, x in m if "tikzpicture" in x))
    print("  sharti yo'q (skan nuqsoni): %d" % len(YOQ_BET))
    print("  javob kaliti: %d ta" % len(KALIT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
