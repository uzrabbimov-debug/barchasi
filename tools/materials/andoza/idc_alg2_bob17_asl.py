# -*- coding: utf-8 -*-
"""IDC-2 ning 17-mavzusi ASL KO'CHIRMASI (.tex).

Mavzu: "Funksiya (2-qism)", kitobning 243--255-beti, 110 masala.
Javob kaliti 256--257-betdan AYNAN ko'chirilgan.

BET XARITASI: skanda 227--254-betlarda varaqlar juft-juft
almashgan (`scratchpad/.../i2m16/kb.py`); 255-betdan keyin
almashuv yo'q.

TEKSHIRUV (`scratchpad/.../i2m17/oqilgan17.txt`): 110 masalaning
HAMMASI kitob kaliti bilan mos. KEY_MISMATCH YO'Q.

MAKET QARORI (mazmun o'zgarmagan): kitobda 1--30 masalaning
variantlari ("a)... e)...") BEShTALIK GURUH SARLAVHASIDA bir
marta beriladi. Qo'llanma generatori guruh sarlavhasini olib
tashlaydi, shuning uchun bu yerda ro'yxat guruhning har bir
masalasi matniga AYNAN takrorlab qo'yildi --- aks holda savol
qo'llanmada yechib bo'lmaydigan bo'lib qolardi. Birorta ifoda,
son yoki variant o'zgartirilmadi.

CHIZMALAR (RECONSTRUCTED_VECTOR):
  * 1--30 --- grafik guruh ro'yxatidagi funksiyaning O'ZI;
    qaysi biri ekani kitob kalitidan olindi va har bir chizma
    skandagi grafik bilan ko'z bilan solishtirib tasdiqlandi
    (vertex, kesishish nuqtalari, asimptotalar).
  * 96--100 --- kitob funksiyaning formulasini BERMAYDI (faqat
    grafik). 96--99 uchun formula grafikdagi tugun nuqtalar va
    kalit bilan bir qiymatli aniqlandi:
      96: y = x/(2-x)   [f(1)=1, f^-1(-2)=4 -> 5]
      97: y = 2x^3 + 1  [f(0)=1, f^-1(3)=1 -> 2]
      98: y = log_2 x   [f(2)=1, f^-1(0)=1 -> 2]
      99: y = 2^x       [f(1)=2, f^-1(4)=2 -> 4]
    100 uchun yagona formula aniqlanmaydi (kitobdagi egri chiziq
    hech qanday sodda formulaga to'liq mos kelmaydi), shuning
    uchun u SKANDAN O'QILGAN TUGUN NUQTALARDAN o'tkazilgan
    silliq egri sifatida chizildi; savol uchun kerak bo'lgan
    (0;1) va (1;2) nuqtalari aniq saqlangan. SOURCE_UNCLEAR +
    ANSWER_KEY_ALIGNMENT_VERIFIED.

    python tools/materials/andoza/idc_alg2_bob17_asl.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from idc_alg_grafik import egri, grafik  # noqa: E402

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC2_alg_17-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 17, 243, 255, 110
NOM = "Funksiya (2-qism)"

# Guruh ro'yxatlari --- kitobdagi matn AYNAN.
G1 = (r"Chizmalardan $a)y=x^2$ \ $b)y=x^2-2$, \ $c)y=(x-1)^2-4$, "
      r"\ $d)y=-(x-3)^2+5$ \ $e)y=2x^2-2$ funksiyalarning "
      r"grafigini toping.")
G2 = (r"Chizmalardan $a)y=|x|$ \ $b)y=|x|-3$, \ $c)y=|x+2|+1$, "
      r"\ $d)y=-|x+1|-2$ \ $e)y=2|x|-2$ funksiyalarning "
      r"grafigini toping.")
G3 = (r"Chizmalardan $a)y=x^3$ \ $b)y=x^3+2$, \ $c)y=(x+1)^3-2$, "
      r"\ $d)y=-(x-1)^3+2$ \ $e)y=2x^3-2$ funksiyalarning "
      r"grafigini toping.")
G4 = (r"Chizmalardan $a)y=\sqrt{x}$ \ $b)y=\sqrt{x}-1$, "
      r"\ $c)y=\sqrt{x+2}-1$, \ $d)y=-\sqrt{x+2}+3$ "
      r"\ $e)y=\sqrt{2x-1}+1$ funksiyalarning grafigini toping.")
G5 = (r"Chizmalardan $a)y=2^x$ \ $b)y=2^x-1$, \ $c)y=2^{x+1}-1$, "
      r"\ $d)y=-2^{x+2}+3$ \ $e)y=2^{2x}-3$ funksiyalarning "
      r"grafigini toping.")
G6 = (r"Chizmalardan $a)y=\frac{1}{x}$ \ $b)y=\frac{1}{x}+1$, "
      r"\ $c)y=\frac{3}{x-2}+1$, \ $d)y=-\frac{2}{x-2}-1$ "
      r"\ $e)y=\frac{1}{2x+1}+1$ funksiyalarning grafigini toping.")

KUB = "(\\x)*(\\x)*(\\x)"


def chizmalar() -> dict[int, str]:
    d: dict[int, str] = {}
    # 1--5: kvadrat funksiyalar
    d[1] = grafik([("-(((\\x)-3)*((\\x)-3))+5", 0.0, 6.0)],
                  xmin=-1, xmax=6, ymin=-4, ymax=6)
    d[2] = grafik([("(\\x)*(\\x)-2", -2.44, 2.44)],
                  xmin=-3, xmax=3, ymin=-3, ymax=4)
    d[3] = grafik([("(\\x)*(\\x)", -2.0, 2.0)],
                  xmin=-3, xmax=3, ymin=-1, ymax=4)
    d[4] = grafik([("2*(\\x)*(\\x)-2", -1.73, 1.73)],
                  xmin=-3, xmax=3, ymin=-3, ymax=4)
    d[5] = grafik([("((\\x)-1)*((\\x)-1)-4", -1.83, 3.83)],
                  xmin=-3, xmax=4, ymin=-5, ymax=4)
    # 6--10: modul
    d[6] = grafik([("abs((\\x)+2)+1", -6.0, 2.0)],
                  xmin=-6, xmax=2, ymin=-1, ymax=5)
    d[7] = grafik([("abs(\\x)", -3.0, 3.0)],
                  xmin=-3, xmax=3, ymin=-1, ymax=3)
    d[8] = grafik([("-abs((\\x)+1)-2", -4.0, 3.0)],
                  xmin=-4, xmax=3, ymin=-6, ymax=1)
    d[9] = grafik([("2*abs(\\x)-2", -3.0, 3.0)],
                  xmin=-3, xmax=3, ymin=-3, ymax=4)
    d[10] = grafik([("abs(\\x)-3", -5.0, 5.0)],
                   xmin=-5, xmax=5, ymin=-4, ymax=3)
    # 11--15: kub funksiyalar
    d[11] = grafik([("%s+2" % KUB, -1.8, 1.6)],
                   xmin=-3, xmax=3, ymin=-4, ymax=6)
    d[12] = grafik([(KUB, -1.58, 1.58)],
                   xmin=-2, xmax=2, ymin=-4, ymax=4)
    d[13] = grafik([("-(((\\x)-1)*((\\x)-1)*((\\x)-1))+2", -0.6, 2.6)],
                   xmin=-2, xmax=4, ymin=-4, ymax=6)
    d[14] = grafik([("2*%s-2" % KUB, -1.14, 1.44)],
                   xmin=-2, xmax=2, ymin=-5, ymax=4)
    d[15] = grafik([("((\\x)+1)*((\\x)+1)*((\\x)+1)-2", -2.82, 0.82)],
                   xmin=-4, xmax=2, ymin=-5, ymax=4)
    # 16--20: kvadrat ildiz
    d[16] = grafik([("sqrt(2*(\\x)-1)+1", 0.5, 5.0)],
                   xmin=-1, xmax=6, ymin=-1, ymax=4)
    d[17] = grafik([("sqrt(\\x)-1", 0.0, 6.0)],
                   xmin=-1, xmax=6, ymin=-2, ymax=3)
    d[18] = grafik([("sqrt((\\x)+2)-1", -2.0, 5.0)],
                   xmin=-3, xmax=5, ymin=-2, ymax=3)
    d[19] = grafik([("sqrt(\\x)", 0.0, 6.0)],
                   xmin=-1, xmax=6, ymin=-1, ymax=3)
    d[20] = grafik([("-sqrt((\\x)+2)+3", -2.0, 5.0)],
                   xmin=-3, xmax=5, ymin=-1, ymax=4)
    # 21--25: ko'rsatkichli
    d[21] = grafik([("-pow(2,(\\x)+2)+3", -5.0, 0.81)],
                   xmin=-5, xmax=2, ymin=-4, ymax=4)
    d[22] = grafik([("pow(2,(\\x)+1)-1", -4.0, 1.58)],
                   xmin=-4, xmax=2, ymin=-2, ymax=5)
    d[23] = grafik([("pow(2,2*(\\x))-3", -3.0, 1.5)],
                   xmin=-3, xmax=2, ymin=-4, ymax=5)
    d[24] = grafik([("pow(2,\\x)-1", -3.0, 2.58)],
                   xmin=-3, xmax=3, ymin=-2, ymax=5)
    d[25] = grafik([("pow(2,\\x)", -3.0, 2.32)],
                   xmin=-3, xmax=3, ymin=-1, ymax=5)
    # 26--30: giperbolalar (ikki shox)
    d[26] = grafik([("-2/((\\x)-2)-1", -2.0, 1.6),
                    ("-2/((\\x)-2)-1", 2.67, 6.0)],
                   xmin=-2, xmax=6, ymin=-4, ymax=4)
    d[27] = grafik([("3/((\\x)-2)+1", -3.0, 1.4),
                    ("3/((\\x)-2)+1", 2.75, 7.0)],
                   xmin=-3, xmax=7, ymin=-4, ymax=5)
    d[28] = grafik([("1/(2*(\\x)+1)+1", -4.0, -0.625),
                    ("1/(2*(\\x)+1)+1", -0.375, 4.0)],
                   xmin=-4, xmax=4, ymin=-3, ymax=5)
    d[29] = grafik([("1/(\\x)+1", -4.0, -0.25),
                    ("1/(\\x)+1", 0.25, 4.0)],
                   xmin=-4, xmax=4, ymin=-3, ymax=5)
    d[30] = grafik([("1/(\\x)", -4.0, -0.25),
                    ("1/(\\x)", 0.25, 4.0)],
                   xmin=-4, xmax=4, ymin=-4, ymax=4)
    # 96--100: grafikdan o'qiladigan funksiyalar
    d[96] = grafik([("-2/((\\x)-2)-1", -3.0, 1.6),
                    ("-2/((\\x)-2)-1", 2.67, 6.0)],
                   xmin=-3, xmax=6, ymin=-4, ymax=4)
    d[97] = grafik([("2*%s+1" % KUB, -1.1, 1.14)],
                   xmin=-1, xmax=5, ymin=-1, ymax=4)
    d[98] = grafik([("ln(\\x)/ln(2)", 0.13, 5.5)],
                   xmin=-1, xmax=5, ymin=-3, ymax=4)
    d[99] = grafik([("pow(2,\\x)", -2.0, 2.0)],
                   xmin=-2, xmax=5, ymin=-3, ymax=4)
    d[100] = egri([(-1.35, -2.0), (-1.1, -1.1), (-0.85, 0.0),
                   (-0.4, 0.6), (0.0, 1.0), (0.5, 1.6), (1.0, 2.0),
                   (1.5, 2.4), (2.0, 3.2), (2.15, 3.6)],
                  xmin=-2, xmax=3, ymin=-2, ymax=3)
    return d


def _guruh(matn: str) -> dict:
    return matn


MATN: dict[int, str] = {}
for _n in range(1, 6):
    MATN[_n] = G1
for _n in range(6, 11):
    MATN[_n] = G2
for _n in range(11, 16):
    MATN[_n] = G3
for _n in range(16, 21):
    MATN[_n] = G4
for _n in range(21, 26):
    MATN[_n] = G5
for _n in range(26, 31):
    MATN[_n] = G6

_QIYMAT = [
    r"$y=4x-3$", r"$y=2-x$", r"$y=x^2$", r"$y=x^2+4x+4$",
    r"$y=x^2-2x+3$", r"$y=-x^2-6x+3$", r"$y=3x^2-7x+2$",
    r"$y=\sqrt{x}$", r"$y=\sqrt{2x-1}-1$", r"$y=3\sqrt{x+1}+1$",
    r"$y=3-\sqrt{x}$", r"$y=|x|$", r"$y=|2x-1|-2$",
    r"$y=3\,|x|+1$", r"$y=4-|5x+4|$", r"$y=\frac{1}{x}$",
    r"$y=-\frac{2}{x+2}$", r"$y=\frac{3}{x}+1$",
    r"$y=\frac{2x-5}{x-2}$", r"$y=\frac{4x+3}{x+1}$",
    r"$y=|x|+|x+2|$", r"$y=|x-2|+|x-3|$", r"$y=2\,|x|+|x-1|$",
    r"$y=|x|+3\,|x-2|$", r"$y=|x|+|x-1|+|x-2|$",
    r"$y=\sqrt{x^2+4}$", r"$y=\sqrt{9-x^2}$",
    r"$y=\sqrt{x^2-6x+13}$", r"$y=\sqrt{x^2-x-12}$",
    r"$y=\sqrt{-x^2-4x}$", r"$y=x+\frac{1}{x}$",
    r"$y=x+\frac{4}{x}$", r"$y=x^2+\frac{25}{x^2}$",
    r"$y=-x^2-\frac{9}{x^2}$", r"$y=x^4+\frac{36}{x^4}$",
    r"$y=\frac{|x-4|}{x-4}$",
    r"$y=\frac{|x+1|}{x+1}+\frac{\sqrt{x^2}}{x}$",
    r"$y=x^2+6x+|x+3|$", r"$y=|x^2+1|+\sqrt{x}$",
    r"$y=|x^2+2x+2|+\sqrt{x+1}$",
]
for _i, _s in enumerate(_QIYMAT):
    MATN[31 + _i] = _s

_TESKARI = [
    r"$y=x+3$", r"$y=3x-4$", r"$y=6-2x$", r"$y=6x+1$",
    r"$y=12-5x$", r"$y=\frac{3x+1}{x-2}$", r"$y=\frac{5x}{x+4}$",
    r"$y=\frac{x+4}{2x-1}$", r"$y=\frac{5x+9}{7x-8}$",
    r"$y=\frac{4x-7}{3x+5}$", r"$y=\frac{2x^2-5x+2}{x-2}$",
    r"$y=\frac{2x^2-5x-7}{2x-7}$", r"$y=\frac{x^2-5x+6}{x-3}$",
    r"$y=\frac{3x^2-13x+4}{x-4}$",
    r"$y=\frac{12x^2-7x+1}{3x-1}$",
    r"$y=(x-3)^2+5$, bunda $x\in[3;\infty)$;",
    r"$y=(x+2)^2-3$, bunda $x\in(-\infty;-2]$;",
    r"$y=x^2-2x-3$ , bunda $x\in[1;\infty)$;",
    r"$y=x^2+6x+8$, bunda $x\in(-\infty;-3]$;",
    r"$y=2x^2-2x-1$, bunda $x\in\left[\frac{1}{2};\infty\right).$",
]
for _i, _s in enumerate(_TESKARI):
    MATN[71 + _i] = _s

MATN[91] = (r"$f(x)=2x-4$ bo'lsa, $f(1)+f^{-1}(2)$ ni toping.")
MATN[92] = (r"$f(x)=\frac{3}{x-2}$ bo'lsa, $f(5)-f^{-1}(3)$ ni "
            r"toping.")
MATN[93] = (r"$f(x)=\frac{3x}{x-4}$ bo'lsa, $f(3)+f^{-1}(7)$ ni "
            r"toping.")
MATN[94] = (r"$f(x)=\frac{x-3}{3x-1}$ bo'lsa, $f(1)+f^{-1}(1)$ ni "
            r"toping.")
MATN[95] = (r"$f(x)=\frac{3x+4}{2x-1}$ bo'lsa, $f(2)+f^{-1}(7)$ ni "
            r"toping.")
MATN[96] = r"Grafik yordamida $f(1)+f^{-1}(-2)$ ni hisoblang."
MATN[97] = r"Grafik yordamida $f(0)+f^{-1}(3)$ ni hisoblang."
MATN[98] = r"Grafik yordamida $f(2)+f^{-1}(0)$ ni hisoblang."
MATN[99] = r"Grafik yordamida $f(1)+f^{-1}(4)$ ni hisoblang."
MATN[100] = r"Grafik yordamida $f(1)+f^{-1}(1)$ ni hisoblang."
MATN[101] = (r"$f(2)=4; f(3)=6; f(4)=8$ bo'lsa, "
             r"$f^{-1}(4)+f^{-1}(8)\cdot f^{-1}(6)$ ni toping.")
MATN[102] = (r"$f(1)=3; f(3)=7; f(4)=8$ bo'lsa, "
             r"$\left(f^{-1}(7)+f^{-1}(8)\right):f^{-1}(3)$ ni "
             r"toping.")
MATN[103] = (r"$y=|x|+|x-1|+|x-2|+...+|x-100|$ ning eng kichik "
             r"qiymatini toping.")
MATN[104] = (r"$y=|x|+|x+2|+|x+4|+...+|x+80|$ ning eng kichik "
             r"qiymatini toping.")
MATN[105] = (r"$f(x)=\frac{5x}{x^2+x+4}$ ning qiymatlar sohasini "
             r"toping.")
MATN[106] = (r"$f(x)=\frac{7x}{x^2+3x+9}$ ning qiymatlar sohasini "
             r"toping.")
MATN[107] = (r"$f(x)=\frac{4x^2}{x^4+6x^2+9}$ ning qiymatlar "
             r"sohasini toping.")
MATN[108] = (r"$f(x)=\frac{x^2-4x+6}{x^2-4x+5}$ ning qiymatlar "
             r"sohasini toping.")
MATN[109] = (r"$f(x)=\frac{x^2+6x+12}{x^2+6x+10}$ ning qiymatlar "
             r"sohasini toping.")
MATN[110] = (r"$f(x)=\frac{x^2+8x+17}{x^2+8x+20}$ ning qiymatlar "
             r"sohasini toping.")

IQTIDORLI_BOSH = 101

KALIT = [
    "d", "b", "a", "e", "c", "c", "a", "d", "e", "b",
    "b", "a", "d", "e", "c", "e", "b", "c", "a", "d",
    "d", "c", "e", "b", "a", "d", "c", "e", "b", "a",
    r"$(-\infty;\infty)$", r"$(-\infty;\infty)$", r"$[0;\infty)$",
    r"$[0;\infty)$", r"$[2;\infty)$", r"$(-\infty;12]$",
    r"$\left[-\frac{25}{12};\infty\right)$", r"$[0;\infty)$",
    r"$[-1;\infty)$", r"$[1;\infty)$", r"$(-\infty;3]$",
    r"$[0;\infty)$", r"$[-2;\infty)$", r"$[1;\infty)$",
    r"$(-\infty;4]$",
    r"$(-\infty;0)\cup(0;\infty)$", r"$(-\infty;0)\cup(0;\infty)$",
    r"$(-\infty;1)\cup(1;\infty)$", r"$(-\infty;2)\cup(2;\infty)$",
    r"$(-\infty;4)\cup(4;\infty)$",
    r"$[2;\infty)$", r"$[1;\infty)$", r"$[1;\infty)$",
    r"$[2;\infty)$", r"$[2;\infty)$", r"$[2;\infty)$", r"$[0;3]$",
    r"$[2;\infty)$", r"$[0;\infty)$", r"$[0;2]$",
    r"$(-\infty;-2]\cup[2;\infty)$",
    r"$(-\infty;-4]\cup[4;\infty)$",
    r"$[10;\infty)$", r"$(-\infty;6]$", r"$[12;\infty)$",
    r"$\{-1;1\}$", r"$\{-2;0;2\}$", r"$[-9;\infty)$",
    r"$[1;\infty)$", r"$[1;\infty)$",
    r"$y=x-3$", r"$y=\frac{x+4}{3}$", r"$y=\frac{6-x}{2}$",
    r"$y=\frac{x-1}{6}$", r"$y=\frac{12-x}{5}$",
    r"$y=\frac{2x+1}{x-3}$", r"$y=\frac{4x}{5-x}$",
    r"$y=\frac{x+4}{2x-1}$", r"$y=\frac{8x+9}{7x-5}$",
    r"$y=\frac{7+5x}{4-3x}$", r"$y=\frac{x+1}{2}$", r"$y=x-1$",
    r"$y=x+2$", r"$y=\frac{x+1}{3}$", r"$y=\frac{x+1}{4}$",
    r"$y=3+\sqrt{x-5}$", r"$y=-2-\sqrt{x+3}$",
    r"$y=1+\sqrt{x+4}$", r"$y=-3-\sqrt{x+1}$",
    r"$y=\frac{1+\sqrt{2x+3}}{2}$",
    "1", "$-2$", "$-2$", "$-2$", r"$\frac{13}{3}$",
    "5", "2", "2", "4", "2",
    "14", "7", "2550", "840",
    r"$\left[-\frac{5}{3};1\right]$",
    r"$\left[-\frac{7}{3};\frac{7}{9}\right]$",
    r"$\left[0;\frac{1}{3}\right]$", r"$(1;2]$", r"$(1;3]$",
    r"$\left[\frac{1}{4};1\right)$",
]

BOSH = r"""%% ===============================================================
%%  IDC-2 - 17-MAVZU
%%  "Funksiya (2-qism)"
%%  (243-255-betlar, 110 masala, 35 chizma)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash:
%%    python tools/materials/andoza/idc_alg2_bob17_asl.py
%%
%%  110/110 masala kitob kaliti bilan tekshirilgan, ziddiyat yo'q.
%%
%%  Kompilyatsiya:  xelatex IDC2_alg_17-mavzu_asl.tex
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
\fancyhead[L]{\color{brand}\naz\footnotesize 17.\ FUNKSIYA (2-QISM)}
\fancyfoot[C]{\color{kul}\naz\footnotesize\thepage}

\newcommand{\masala}[1]{%
  \needspace{4\baselineskip}%
  \par\vspace{1.6mm}\noindent
  {\color{brand}\naz\footnotesize\textbf{#1.}}\ \ignorespaces}

\newcommand{\chizma}[1]{\par\vspace{1.2mm}\centerline{%
  \raisebox{0pt}{#1}}\par\vspace{0.9mm}}

\begin{document}

{\centering{\color{brand}\naz\Large\textbf{17.\ Funksiya (2-qism)}}\par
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
        if no == IQTIDORLI_BOSH:
            tana.append("\n\\vspace{2mm}\\par\\noindent{\\color{brand}"
                        "\\naz\\footnotesize\\textbf{Iqtidorli "
                        "o'quvchilar uchun}}\\par\n")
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
