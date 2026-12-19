# -*- coding: utf-8 -*-
"""IDC "1-kitob" 4-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Bo'linuvchanlik. Sonning natural bo'luvchilar soni va
yig'indisi", 33--40-bet, 100 masala. Javob kaliti kitobning
40-betidan AYNAN ko'chirilgan.

Mavzuda chizma yo'q. Kitobning O'Z sarlavhalari saqlangan
("1-10. Berilgan sonlarning natural bo'luvchilari sonini aniqlang."
kabi) — ular `idc_alg_bob4_qollanma.py` da misol turiga aylanadi.

    python tools/materials/andoza/idc_alg_bob4_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC_alg_4-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 4, 33, 40, 100
NOM = "Bo'linuvchanlik. Sonning natural bo'luvchilar soni va yig'indisi"

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi shu masaladan
# oldin turadi (39-bet).
IQTIDORLI = 91


def _k(n: int, matn: str) -> tuple[int, str]:
    return (n, matn)


def _kop(bosh: int, oxir: int) -> str:
    """`a·(a+1)·(a+2)·…·(b-1)·b` ko'rinishidagi ko'paytma."""
    return (r"$%d\cdot %d\cdot %d\cdot\ldots\cdot %d\cdot %d$"
            % (bosh, bosh + 1, bosh + 2, oxir - 1, oxir))


def masalalar() -> list[tuple[int, str]]:
    m: list[tuple[int, str]] = []
    a = m.append

    # -- 1-10. Natural bo'luvchilari sonini aniqlang. -----------
    for i, n in enumerate((36, 100, 96, 144, 160, 248, 196, 120, 240,
                           360), start=1):
        a(_k(i, r"$%d$" % n))

    # -- 11-20. Natural bo'luvchilari yig'indisini toping. ------
    for i, n in enumerate((40, 48, 60, 56, 240, 144, 105, 180, 550,
                           231), start=11):
        a(_k(i, r"$%d$" % n))

    # -- 21-30. Umumiy natural bo'luvchilari sonini toping. -----
    UMUMIY = [
        "120 va 144", "180 va 250", "270 va 240", "135 va 195",
        "432 va 576", "196 va 441", "1001 va 1430", "140; 180 va 220",
        "80; 112 va 144", "162; 180 va 252",
    ]
    for i, t in enumerate(UMUMIY, start=21):
        a(_k(i, t))

    # -- 31-40. Hisoblash natijasining bo'luvchilari soni. ------
    a(_k(31, r"$12\cdot 30$"))
    a(_k(32, r"$20\cdot 36\cdot 28$"))
    a(_k(33, r"$48\cdot 70\cdot 144$"))
    a(_k(34, r"$100\cdot 198\cdot 324$"))
    a(_k(35, r"$4\cdot 5\cdot 6\cdot\ldots\cdot 10$"))
    a(_k(36, r"$5\cdot 10\cdot 15\cdot\ldots\cdot 35\cdot 40$"))
    a(_k(37, r"$\dfrac{8!}{6!}$"))
    a(_k(38, r"$\dfrac{25!}{23!}$"))
    a(_k(39, r"$\dfrac{50!}{48!}$"))
    a(_k(40, r"$\dfrac{35!}{33!}$"))

    # -- 41-45. m ni toping. -----------------------------------
    a(_k(41, r"$2^{3}\cdot 3^{m}$ ning natural bo'luvchilar soni $20$ "
             r"ta bo'lsa, $m$ ni toping."))
    a(_k(42, r"$3^{4}\cdot 5^{m}$ ning natural bo'luvchilar soni $15$ "
             r"ta bo'lsa, $m$ ni toping."))
    a(_k(43, r"$3^{3}\cdot 2^{2}\cdot 5^{m}$ ning natural bo'luvchilar "
             r"soni $36$ bo'lsa, $m$ ni toping."))
    a(_k(44, r"$7^{2}\cdot 11^{3}\cdot 13^{m}$ ning natural "
             r"bo'luvchilar soni $48$ ta bo'lsa, $m$ ni toping."))
    a(_k(45, r"$19^{2}\cdot 13^{4}\cdot 11^{m}$ ning natural "
             r"bo'luvchilar soni $45$ ta bo'lsa, $m$ ni toping."))

    # -- 46-55. Ko'paytma p ning qanday eng katta darajasiga
    #           bo'linadi? -------------------------------------
    DARAJA = [
        (1, 64, 2), (1, 243, 3), (1, 125, 5), (1, 147, 7), (1, 121, 11),
        (65, 128, 2), (31, 99, 3), (41, 145, 5), (22, 210, 7),
        (33, 132, 11),
    ]
    for i, (bosh, oxir, p) in enumerate(DARAJA, start=46):
        a(_k(i, r"%s ko'paytma $%d$ ning qanday eng katta darajasiga "
                r"bo'linadi?" % (_kop(bosh, oxir), p)))

    # -- 56-65. Nechta nol raqami bilan tugashini aniqlang. -----
    NOL = [(1, 100), (1, 200), (1, 125), (1, 625), (1, 250),
           (21, 50), (41, 120), (101, 175), (81, 200), (126, 625)]
    for i, (bosh, oxir) in enumerate(NOL, start=56):
        a(_k(i, _kop(bosh, oxir)))

    # -- 66-80. Oraliqdagi bo'linadigan/bo'linmaydigan sonlar. --
    a(_k(66, r"$1$ dan $200$ gacha natural sonlar orasidan nechtasi "
             r"$2$ ga bo'linadi?"))
    a(_k(67, r"$1$ dan $100$ gacha natural sonlar orasidan nechtasi "
             r"$3$ ga bo'linadi?"))
    a(_k(68, r"$1$ dan $400$ gacha natural sonlar orasidan nechtasi "
             r"$5$ ga bo'linadi?"))
    a(_k(69, r"$1$ dan $300$ gacha natural sonlar orasidan nechtasi "
             r"$7$ ga bo'linadi?"))
    a(_k(70, r"$1$ dan $60$ gacha natural sonlar orasidan nechtasi "
             r"$3$ ga bo'linmaydi?"))
    a(_k(71, r"$1$ dan $40$ gacha natural sonlar orasidan nechtasi "
             r"$5$ ga bo'linmaydi?"))
    a(_k(72, r"$101$ dan $300$ gacha natural sonlar orasidan nechtasi "
             r"$10$ ga bo'linadi?"))
    a(_k(73, r"$41$ dan $100$ gacha natural sonlar orasidan nechtasi "
             r"$8$ ga bo'linadi?"))
    a(_k(74, r"$101$ dan $200$ gacha natural sonlar orasidan nechtasi "
             r"$5$ ga bo'linmaydi?"))
    a(_k(75, r"$51$ dan $170$ gacha natural sonlar orasidan nechtasi "
             r"$10$ ga bo'linmaydi?"))
    a(_k(76, r"$1$ dan $200$ gacha natural sonlar orasidan nechtasi "
             r"$4$ va $6$ ga bo'linadi?"))
    a(_k(77, r"$1$ dan $200$ gacha natural sonlar orasidan nechtasi "
             r"$6$, $9$ va $10$ ga bo'linadi?"))
    a(_k(78, r"$1$ dan $400$ gacha natural sonlar orasidan nechtasi "
             r"$8$ va $10$ ga bo'linadi?"))
    a(_k(79, r"$1$ dan $300$ gacha natural sonlar orasidan nechtasi "
             r"$4$, $6$ va $10$ ga bo'linadi?"))
    a(_k(80, r"$1$ dan $200$ gacha natural sonlar orasidan nechtasi "
             r"$12$ va $16$ ga bo'linadi?"))

    # -- 81-90. Bo'luvchilar soni va nollar. -------------------
    for i, n in enumerate((48, 240, 576), start=81):
        a(_k(i, r"Ko'paytmasi $%d$ ga teng bo'lgan nechta natural "
                r"sonlar juftligi mavjud?" % n))
    a(_k(84, r"$100$; $121$; $120$; $144$ va $154$ sonlaridan "
             r"nechtasining natural bo'luvchilari soni toq?"))
    a(_k(85, r"$96$; $125$; $196$; $256$ va $324$ sonlaridan "
             r"nechtasining natural bo'luvchilari soni toq?"))
    a(_k(86, r"Dastlabki $100$ ta tub son ko'paytmasi nechta $0$ bilan "
             r"tugaydi?"))
    a(_k(87, r"$2$, $3$, $4$ va $5$ ga qoldiqsiz bo'linadigan eng "
             r"kichik uch xonali sonni toping."))
    a(_k(88, r"$3$, $4$, $5$, $6$ va $7$ sonlariga qoldiqsiz "
             r"bo'linadigan $3$ xonali sonlar nechta?"))
    a(_k(89, r"$1$ dan $300$ gacha natural sonlar orasidan nechtasi "
             r"$3$ ga va $5$ ga bir vaqtda bo'linmaydi?"))
    a(_k(90, r"%s ko'paytma $10$ ning qanday eng katta darajasiga "
             r"bo'linadi?" % _kop(1, 100)))

    # -- Iqtidorli o'quvchilar uchun (91-100). -----------------
    a(_k(91, r"%s ko'paytma $4$ ning qanday eng katta darajasiga "
             r"bo'linadi?" % _kop(1, 100)))
    a(_k(92, r"%s ko'paytma $80$ ning qanday eng katta darajasiga "
             r"bo'linadi?" % _kop(1, 125)))
    a(_k(93, r"%s ko'paytma $45$ ning qanday eng katta darajasiga "
             r"bo'linadi?" % _kop(1, 125)))
    a(_k(94, r"$1$ dan $200$ gacha natural sonlar orasidan nechtasi "
             r"$2$ ga ham, $5$ ga ham bo'linmaydi?"))
    a(_k(95, r"$300\cdot 40!$ soni nechta $0$ bilan tugaydi?"))
    a(_k(96, r"$123!+124!$ soni nechta $0$ bilan tugaydi?"))
    a(_k(97, r"$n$ toq natural sonning bo'luvchilar soni $20$ ta "
             r"bo'lsa, $4n$ ning natural bo'luvchilar sonini toping."))
    a(_k(98, r"$a$ va $b$ o'zaro tub sonlar. $a$ ning natural "
             r"bo'luvchilar soni $18$ ta, $b$ ning natural bo'luvchilar "
             r"soni $20$ ta. $ab$ sonining natural bo'luvchilar soni "
             r"nechta?"))
    a(_k(99, r"$30$ ga bo'linadigan va aniq $30$ ta natural "
             r"bo'luvchiga ega bo'lgan sonlarni toping."))
    a(_k(100, r"$42$ ga bo'linadigan va aniq $42$ ta natural "
              r"bo'luvchiga ega bo'lgan sonlarni toping."))
    return m


# Javob kaliti — kitobning 40-betidan AYNAN (o'zgartirilmagan).
KALIT = [
    "9", "9", "12", "15", "12", "8", "9", "16", "20", "24",
    "90", "124", "168", "120", "744", "403", "192", "546", "1116",
    "384",
    "8", "4", "8", "4", "15", "3", "4", "6", "5", "6",
    "24", "84", "160", "252", "192", "480", "8", "24", "18", "16",
    "4", "2", "2", "3", "2",
    "63", "121", "31", "24", "12", "64", "34", "26", "31", "11",
    "24", "49", "31", "156", "62", "8", "19", "19", "30", "125",
    "100", "33", "80", "42", "40", "32", "20", "7", "80", "108",
    "16", "2", "10", "5", "4",
    "5 ta", "10 ta", "11 ta", "3 ta", "3 ta", "1 ta", "120", "2",
    "280", "24",
    "48", "29", "29", "80", "11", "31", "60", "360",
    "11250, 4050, 7500, 1620, 1200, 720",
    "2117682, 71442, 1411788, 20412, 9408, 4032",
]


BOSH = r"""%% ===============================================================
%%  IDC "1-KITOB" - 4-MAVZU
%%  "Bo'linuvchanlik. Sonning natural bo'luvchilar soni va yig'indisi"
%%  (33-40-betlar, 100 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg_bob4_asl.py
%%
%%  91--100-masalalar kitobda "Iqtidorli o'quvchilar uchun"
%%  sarlavhasi ostida turadi. Mavzuda chizma yo'q.
%%
%%  Kompilyatsiya:  xelatex IDC_alg_4-mavzu_asl.tex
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
              4.\ BO'LINUVCHANLIK. SONNING NATURAL BO'LUVCHILAR
              SONI VA YIG'INDISI}
\fancyfoot[C]{\color{kul}\naz\footnotesize\thepage}

\newcommand{\masala}[1]{%
  \needspace{4\baselineskip}%
  \vspace{2.6mm}\par\noindent
  \raisebox{-0.18em}{\colorbox{usulbg}{\small\textbf{\,#1\,}}}\hspace{2mm}}

\begin{document}
\raggedcolumns
\begin{multicols}{2}
"""

OXIR = r"""
\end{multicols}

\vspace{3mm}
{\centering{\color{brand}\naz\large\textbf{JAVOBLAR}}\par\vspace{1.5mm}}

{\footnotesize
\begin{multicols}{3}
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
