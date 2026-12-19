# -*- coding: utf-8 -*-
"""IDC "1-kitob" 2-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Bo'linish belgilari, tub va murakkab sonlar", 14--21-bet,
105 masala. Javob kaliti kitobning 20--21-betlaridan AYNAN
ko'chirilgan.

Bu mavzuda ham CHIZMA YO'Q. Kitobning O'Z sarlavhalari saqlangan
("31-50. a raqamining qanday qiymatlarida..." kabi): ular
`idc_alg_bob2_qollanma.py` da misol turiga aylanadi.

Kitobning javob kalitida 102-masala javobi YO'Q (u "ko'rsating"
turidagi isbot masalasi) — kalitda shu o'rin ochiq qoldirilgan.

    python tools/materials/andoza/idc_alg_bob2_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC_alg_2-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 2, 14, 21, 105
NOM = "Bo'linish belgilari, tub va murakkab sonlar"

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi shu masaladan
# oldin turadi (19-bet).
IQTIDORLI = 91


def _k(n: int, matn: str) -> tuple[int, str]:
    return (n, matn)


def masalalar() -> list[tuple[int, str]]:
    m: list[tuple[int, str]] = []
    a = m.append

    # -- 1-4. Sonning barcha natural bo'luvchilari. -------------
    for i, n in enumerate((12, 100, 36, 48), start=1):
        a(_k(i, r"$%d$ sonining barcha natural bo'luvchilarini yozing."
             % n))

    # -- 5-10. Karrali sonlar. ---------------------------------
    a(_k(5, r"$25$ dan oshmaydigan $5$ ga karrali natural sonlarni "
            r"yozing."))
    a(_k(6, r"$20$ dan oshmaydigan $3$ ga karrali natural sonlarni "
            r"yozing."))
    a(_k(7, r"$8$ ga karrali ikki xonali sonlarni yozing."))
    a(_k(8, r"$100$ dan oshmaydigan $5$ ga karrali natural sonlar "
            r"nechta?"))
    a(_k(9, r"$40$ dan oshmaydigan $6$ ga karrali natural sonlar "
            r"nechta?"))
    a(_k(10, r"$12$ ga karrali ikki xonali sonlar nechta?"))

    # -- 11-30. Bo'linish belgilari bo'yicha ajratish. ----------
    AJRAT = [
        ("2065, 1020, 24567, 86245, 98468, 95684", "2"),
        ("1428, 547, 8642, 94560, 34762, 983456", "2"),
        ("5019, 2978, 30459, 83423, 49871, 22257", "3"),
        ("5891, 77139, 12987, 25489, 98701, 54630", "3"),
        ("2457, 54878, 65428, 30196, 52784, 26198", "4"),
        ("9872, 3686, 7462, 87964, 56872, 99846", "4"),
        ("25780, 6955, 23547, 55542, 98751, 98420", "5"),
        ("8694, 8745, 236540, 10007, 45870, 20000", "5"),
        ("5291, 8752, 93642, 124782, 36480, 98754", "6"),
        ("56324, 98456, 5217, 235476, 2548, 82446", "6"),
        ("6442, 84564, 45872, 25948, 35472, 65244", "8"),
        ("8654, 54248, 65844, 36546, 25478, 89600", "8"),
        ("364581, 123453, 456387, 95403, 8546310", "9"),
        ("85320, 986541, 556621, 9654876, 565659", "9"),
        ("25480, 88965, 96540, 78120, 963547", "10"),
        ("10000, 8974520, 656565, 7890, 89750", "10"),
        ("87542, 22440, 6578132, 94820, 4562910", "11"),
        ("97262, 95478, 25460, 95370, 9681220", "11"),
        ("6248, 95460, 87252, 335420, 785640", "12"),
        ("3620, 45878, 658720, 69720, 25488", "12"),
    ]
    for i, (sonlar, b) in enumerate(AJRAT, start=11):
        a(_k(i, r"%s sonlardan $%s$ ga bo'linadiganlarini ajratib "
                r"yozing." % (sonlar, b)))

    # -- 31-50. a raqamining qanday qiymatlarida ko'p xonali
    #           sonlar berilgan songa bo'linadi? ----------------
    RAQAM = [
        ("239a", "2"), ("458a", "2"), ("674a", "3"), ("645a", "3"),
        ("482a", "4"), ("964a", "4"), ("129a", "5"), ("259a", "5"),
        ("487a", "6"), ("975a", "6"), ("734a", "8"), ("196a", "8"),
        ("662a", "9"), ("210a", "9"), ("456a", "10"), ("829a", "10"),
        ("3654a", "11"), ("1862a", "11"), ("546a", "12"), ("478a", "12"),
    ]
    for i, (son, b) in enumerate(RAQAM, start=31):
        a(_k(i, r"$\overline{%s}$ soni $%s$ ga;" % (son, b)))

    # -- 51-56. Berilgan qatorlardan tub sonlarni ajratib yozing. -
    QATOR = [
        "1, 2, 3, 5, 7, 9, 11, 13, 15",
        "17, 19, 21, 23, 27, 29, 31",
        "37, 39, 41, 43, 47, 49, 53",
        "57, 59, 61, 67, 71, 73, 77",
        "79, 83, 87, 89, 97, 99, 101",
        "103, 107, 109, 111, 113, 121",
    ]
    for i, q in enumerate(QATOR, start=51):
        a(_k(i, q))

    # -- 57-60. Oraliqdagi tub va murakkab sonlar soni. ---------
    a(_k(57, r"$[15;35]$ kesmada nechta tub son mavjud?"))
    a(_k(58, r"$(10;50)$ oraliqda nechta tub son mavjud?"))
    a(_k(59, r"$(70;100)$ oraliqda nechta tub son mavjud?"))
    a(_k(60, r"$(30;50)$ oraliqda murakkab sonlar nechta?"))

    # -- 61-65. Tengliklarni qanoatlantiruvchi x, y tub sonlar. -
    for i, t in enumerate((r"xy=14", r"xy=35", r"x+y=15", r"x+y=21",
                           r"x+y=20"), start=61):
        a(_k(i, r"$%s$" % t))

    # -- 66-70. Tomonlari tub son bo'lgan to'g'ri to'rtburchak. -
    a(_k(66, r"To'g'ri to'rtburchak bo'yi va enining uzunligi tub "
             r"sonlar bo'lib, perimetri $26$ bo'lsa, uning yuzini "
             r"toping."))
    a(_k(67, r"To'g'ri to'rtburchak bo'yi va enining uzunligi tub "
             r"sonlar bo'lib, perimetri $38$ bo'lsa, uning yuzini "
             r"toping."))
    a(_k(68, r"To'g'ri to'rtburchak bo'yi va enining uzunligi tub "
             r"sonlar bo'lib, yuzi $51$ bo'lsa, uning perimetrini "
             r"toping."))
    a(_k(69, r"To'g'ri to'rtburchak bo'yi va enining uzunligi tub "
             r"sonlar bo'lib, yuzi $77$ bo'lsa, uning perimetrini "
             r"toping."))
    a(_k(70, r"To'g'ri to'rtburchak bo'yi va enining uzunligi tub "
             r"sonlar bo'lib, yuzi $143$ bo'lsa, uning perimetrini "
             r"toping."))

    # -- 71-75. Shunday a natural sonni topingki, bunda: --------
    a(_k(71, r"$5a$ tub son;"))
    a(_k(72, r"$a+2$ va $a-1$ ifodalarning har biri tub son;"))
    a(_k(73, r"$(a-2)(a+8)$ ifodaning qiymati tub son;"))
    a(_k(74, r"$a$ va $\dfrac{a}{5}+2$ ifodalarning har biri tub son;"))
    a(_k(75, r"$a,\ a+2,\ a+10$ ifodalarning har biri tub son bo'lsin."))

    # -- 76-90. Noma'lum raqamli sonlarning bo'linuvchanligi. ---
    a(_k(76, r"$a$ raqamining qanday qiymatlarida $\overline{54a47}$ "
             r"soni $3$ ga bo'linadi?"))
    a(_k(77, r"$a$ ning qanday qiymatida $\overline{12a478}$ soni $11$ "
             r"ga bo'linadi?"))
    a(_k(78, r"$a$ raqamining qanday qiymatlarida $7321+\overline{a43}$ "
             r"yig'indi $3$ ga bo'linadi?"))
    a(_k(79, r"$a$ raqamining qanday qiymatlarida "
             r"$\overline{4a25}+\overline{6a19}$ yig'indi $3$ ga "
             r"bo'linadi?"))
    a(_k(80, r"$\overline{23x0y}$ soni $2$ ga qoldiqsiz bo'linsa, "
             r"$x+y$ ning eng katta qiymatini toping."))
    a(_k(81, r"Turli raqamli $\overline{53a4}$ soni $3$ ga "
             r"bo'linadigan $a$ raqamining nechta qiymati mavjud?"))
    a(_k(82, r"$a$ raqamining qanday qiymatlarida $\overline{357aa}$ "
             r"soni $4$ ga qoldiqsiz bo'linadi?"))
    a(_k(83, r"$x$ raqamining nechta qiymatida turli raqamli "
             r"$\overline{7x3y}$ soni $3$ va $4$ ga qoldiqsiz "
             r"bo'linadi?"))
    a(_k(84, r"$x$ raqamining qanday qiymatlarida $\overline{38x4y}$ "
             r"besh xonali toq son $3$ va $5$ ga qoldiqsiz bo'linadi?"))
    a(_k(85, r"$\overline{453xy}$ juft son bo'lib, $3$ va $5$ ga "
             r"qoldiqsiz bo'linadi. $x$ ning qabul qilish mumkin "
             r"bo'lgan qiymatlari yig'indisini toping."))
    a(_k(86, r"$\overline{6abcd}$ soni $5$ ga qoldiqsiz bo'linadi. "
             r"$a+b+c+d$ ning eng katta qiymatini toping."))
    a(_k(87, r"$\overline{2716xy}$ soni $5$ va $8$ ga qoldiqsiz "
             r"bo'linadigan $x$ ning qiymatlari yig'indisini toping."))
    a(_k(88, r"$a$ va $b$ ning qanday qiymatlarida $\overline{4a7b}$ "
             r"soni $45$ ga bo'linadi?"))
    a(_k(89, r"$5019$ sonini eng kamida necha marta ketma-ket yozilsa, "
             r"hosil bo'lgan son $9$ ga bo'linadi?"))
    a(_k(90, r"$1010$ sonini eng kamida necha marta ketma-ket yozilsa, "
             r"hosil bo'lgan son $9$ ga bo'linadi?"))

    # -- Iqtidorli o'quvchilar uchun (91-105). ------------------
    a(_k(91, r"$\overline{3a256b}$ soni $11$ ga qoldiqsiz bo'linsa, "
             r"$a+b$ ning barcha qiymatlarini toping."))
    a(_k(92, r"$\overline{x6y5z}$ soni $11$ ga va $5$ ga qoldiqsiz "
             r"bo'linsa, $x+y$ ning eng katta va eng kichik "
             r"qiymatlarini toping."))
    # 93-95. a va b raqamlarni toping, agar:
    a(_k(93, r"$\overline{a13b}$ soni $72$ ga bo'linsa;"))
    a(_k(94, r"$\overline{9a8b}$ soni $72$ ga bo'linsa;"))
    a(_k(95, r"$\overline{4a2b}$ soni $44$ ga bo'linsa."))
    a(_k(96, r"$123\ldots 9899100$ soni $9$ ga bo'linadimi?"))
    a(_k(97, r"$123\ldots 484950$ sonini $9$ ga bo'lganda qoldiqni "
             r"toping."))
    a(_k(98, r"$5119$ sonini eng kamida necha marta ketma-ket yozilsa, "
             r"hosil bo'lgan son $11$ ga bo'linadi?"))
    a(_k(99, r"$A$ soni $9$ ga bo'linadigan $2222$ xonali son bo'lsin. "
             r"$A$ sonining raqamlari yig'indisi $B$ ga, $B$ sonining "
             r"raqamlari yig'indisi $D$ ga teng. $D$ sonining raqamlari "
             r"yig'indisini toping."))
    a(_k(100, r"$1,2,3,4,5,6$ raqamlarini bir martadan ishlatib olti "
              r"xonali son yozildi. Hosil bo'lgan son $11$ ga "
              r"bo'linishi mumkinmi?"))
    a(_k(101, r"$1,2,3,4,5,6,7$ raqamlarini bir martadan ishlatib $11$ "
              r"ga bo'linadigan biror yetti xonali son yozing."))
    a(_k(102, r"$\underbrace{111\ldots 111}_{27\ \text{ta}}$ soni $27$ "
              r"ga bo'linishini ko'rsating."))
    a(_k(103, r"Ikkita murakkab son yig'indisi ko'rinishida yozib "
              r"bo'lmaydigan barcha tub sonlarni toping."))
    a(_k(104, r"$p$ va $p^2+2$ sonlari tub son bo'ladigan barcha $p$ "
              r"larni toping."))
    a(_k(105, r"$1;2;3\ldots 2023;2024;2025$ sonlar to'plamidan eng "
              r"ko'pi bilan nechta son tanlab olish mumkin, bunda "
              r"tanlangan sonlardan ixtiyoriy ikkitasining ayirmasi "
              r"murakkab son bo'lsin."))
    return m


# Javob kaliti — kitobning 20--21-betidan AYNAN (o'zgartirilmagan).
# 102-masala javobi kitobda YO'Q (isbot masalasi).
KALIT = [
    "1,2,3,4,6,12",
    "1,2,4,5,10,20,25,50,100",
    "1,2,3,4,6,9,12,18,36",
    "1,2,3,4,6,8,12,16,24,48",
    "5,10,15,20,25",
    "3,6,9,12,15,18",
    "16,24,32,40,48,56,64,72,80,88,96",
    "20", "6", "8",
    "1020,98468,95684",
    "1428,8642,94560,34762,983456",
    "5019,30459,22257",
    "77139,12987,54630",
    "65428,30196,52784",
    "9872,87964,56872",
    "25780,6955,98420",
    "8745,236540,45870,20000",
    "93642,124782,36480,98754",
    "235476,82446",
    "45872,35472",
    "54248,89600",
    "364581,123453,8546310",
    "85320,9654876,565659",
    "25480,96540,78120",
    "10000,8974520,7890,89750",
    "22440,6578132,94820,4562910",
    "97262,95370",
    "95460,87252,785640",
    "69720,25488",
    "0,2,4,6,8", "0,2,4,6,8", "1,4,7", "0,3,6,9", "0,4,8", "0,4,8",
    "0,5", "0,5", "2,8", "0,6", "4", "0,8", "4", "6", "0", "0",
    "2", "3", "0", "8",
    "2,3,5,7,11,13",
    "17,19,23,29,31",
    "37,41,43,47,53",
    "59,61,67,71,73",
    "79,83,89,97,101",
    "103,107,109,113",
    "5", "11", "6", "14",
    r"$(2;7)$, $(7;2)$", r"$(5;7)$, $(7;5)$", r"$(2;13)$, $(13;2)$",
    r"$(2;19)$, $(19;2)$",
    r"$(3;17)$, $(17;3)$, $(7;13)$, $(13;7)$",
    "22", "34", "40", "36", "48",
    "1", "3", "3", "5", "3",
    "1,4,7", "6", "1,4,7", "0,3,6,9", "17", "3 ta", "0,4,8", "6 ta",
    "1,4,7", "18", "32", "12",
    r"$a=7,\ b=0$;\ \ $a=2,\ b=5$",
    "3", "9", "6,17",
    r"$(x+y)_{\min}=6$;\ \ $(x+y)_{\max}=17$",
    r"$a=8,\ b=6$", r"$a=2,\ b=8$",
    r"$a=6,\ b=0$;\ \ $a=2,\ b=4$;\ \ $a=9,\ b=8$",
    "yo'q", "6", "11", "9", "yo'q", "1375264",
    r"\textit{(kitobda javob berilmagan)}",
    "$2;3;5;7;11$", "3", "507 ta",
]


BOSH = r"""%% ===============================================================
%%  IDC "1-KITOB" - 2-MAVZU
%%  "Bo'linish belgilari, tub va murakkab sonlar"
%%  (14-21-betlar, 105 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg_bob2_asl.py
%%
%%  91--105-masalalar kitobda "Iqtidorli o'quvchilar uchun"
%%  sarlavhasi ostida turadi. Mavzuda chizma yo'q.
%%
%%  Kompilyatsiya:  xelatex IDC_alg_2-mavzu_asl.tex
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

\setmainfont{Latin Modern Roman}
\newfontfamily\naz{Latin Modern Sans}

\definecolor{brand}{HTML}{2A2E7A}
\definecolor{nazbg}{HTML}{F4F5FB}
\definecolor{nazbr}{HTML}{C9CDE8}
\definecolor{kul}{HTML}{5C6180}
\definecolor{usulbg}{HTML}{EEF0F9}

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
\fancyhead[L]{\color{brand}\naz\footnotesize
              2.\ BO'LINISH BELGILARI, TUB VA MURAKKAB SONLAR}
\fancyfoot[C]{\color{kul}\naz\footnotesize\thepage}

\newcommand{\masala}[1]{%
  \needspace{4\baselineskip}%
  \vspace{2.6mm}\par\noindent
  \raisebox{-0.18em}{\colorbox{usulbg}{\small\textbf{\,#1\,}}}\hspace{2mm}}

\begin{document}
\begin{multicols}{2}
"""

OXIR = r"""
\end{multicols}

\vspace{3mm}
{\centering{\color{brand}\naz\large\textbf{JAVOBLAR}}\par\vspace{1.5mm}}

{\footnotesize
\begin{multicols}{4}
\begin{enumerate}[leftmargin=*,itemsep=0.6pt,topsep=0pt]
%s
\end{enumerate}
\end{multicols}}

\end{document}
"""


def _uziluvchan(javob: str) -> str:
    """Uzun raqam ro'yxatida vergul ortidan qatorni uzishga ruxsat."""
    if "$" in javob or "\\" in javob:
        return javob
    return javob.replace(",", r",\allowbreak ")


def main() -> int:
    m = masalalar()
    raqamlar = [x[0] for x in m]
    if raqamlar != list(range(1, JAMI + 1)):
        yoq = sorted(set(range(1, JAMI + 1)) - set(raqamlar))
        ortiq = sorted(set(raqamlar) - set(range(1, JAMI + 1)))
        raise SystemExit("XATO: masala tartibi uzilgan. Yo'q: %s · ortiq: %s"
                         % (yoq, ortiq))
    if len(KALIT) != JAMI:
        raise SystemExit("XATO: kalitda %d ta javob (kerak %d)"
                         % (len(KALIT), JAMI))

    tana = [BOSH]
    for no, matn in m:
        if no == IQTIDORLI:
            tana.append("\n\\vspace{2mm}\\par\\noindent"
                        "{\\color{brand}\\naz\\small\\textbf{Iqtidorli "
                        "o'quvchilar uchun}}\\par\n")
        tana.append("\n\\masala{%d} %s\n" % (no, matn))
    tana.append(OXIR % "\n".join("\\item %s" % _uziluvchan(j)
                                 for j in KALIT))

    CHIQISH.parent.mkdir(parents=True, exist_ok=True)
    CHIQISH.write_text("".join(tana), encoding="utf-8")
    print("Yozildi: %s" % CHIQISH.relative_to(ILDIZ))
    print("  masala: %d" % len(m))
    print("  javob kaliti: %d ta" % len(KALIT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
