# -*- coding: utf-8 -*-
"""IDC "1-kitob" 5-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Qoldiqli bo'lish. Oxirgi raqam", 42--51-bet, 120 masala.
Javob kaliti kitobning 51-betidan AYNAN ko'chirilgan.

Mavzuda chizma yo'q. Kitobning O'Z sarlavhalari saqlangan
("11-20. Quyidagi tengliklar qoldiqli bo'lishni ifodalaydimi?" kabi)
— ular `idc_alg_bob5_qollanma.py` da misol turiga aylanadi.

KITOBDAGI KAMCHILIK. 96- va 97-masalalarda birinchi ko'paytmaning
YUQORI CHEGARASI bosilmagan: "1·2·3·… − 1·3·5·…·41". Ko'chirmada
kitobdagidek qoldirilgan (savol to'qilmaydi), javob kaliti esa
o'zgarmagan: birinchi ko'paytma 10 dan oshsa oxirgi raqami 0 bo'ladi,
shuning uchun kalitdagi 5 va 5 chegaraga bog'liq emas.

    python tools/materials/andoza/idc_alg_bob5_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC_alg_5-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 5, 42, 51, 120
NOM = "Qoldiqli bo'lish. Oxirgi raqam"

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi shu masaladan
# oldin turadi (49-bet).
IQTIDORLI = 108


def _k(n: int, matn: str) -> tuple[int, str]:
    return (n, matn)


def masalalar() -> list[tuple[int, str]]:
    m: list[tuple[int, str]] = []
    a = m.append

    # -- 1-3. Bo'linma va qoldiqni toping. ---------------------
    for i, (son, bol) in enumerate(((235, 16), (444, 44), (590, 15)),
                                   start=1):
        a(_k(i, r"$%d$ sonini $%d$ ga bo'lgandagi bo'linma va qoldiqni "
                r"toping." % (son, bol)))

    # -- 4-7. Bo'luvchini toping. ------------------------------
    for i, (son, bolinma, qoldiq) in enumerate(
            ((125, 15, 5), (169, 10, 9), (327, 18, 3), (244, 30, 4)),
            start=4):
        a(_k(i, r"$%d$ sonini qandaydir songa bo'lganda bo'linma $%d$ "
                r"ga, qoldiq esa $%d$ ga teng bo'ldi. Bo'luvchini "
                r"toping." % (son, bolinma, qoldiq)))

    # -- 8-10. Bo'linuvchini toping. ---------------------------
    for i, (bol, bolinma, qoldiq) in enumerate(
            ((15, 17, 4), (21, 12, 6), (25, 11, 15)), start=8):
        a(_k(i, r"Agar bo'luvchi $%d$ ga, bo'linma $%d$ ga va qoldiq "
                r"$%d$ ga teng bo'lsa, bo'linuvchini toping."
                % (bol, bolinma, qoldiq)))

    # -- 11-20. Tenglik qoldiqli bo'lishni ifodalaydimi? -------
    TENGLIK = [
        r"48=13\cdot 3+9", r"60=16\cdot 4-4", r"30=7\cdot 5-5",
        r"65=6\cdot 10+5", r"121=8\cdot 14+9", r"132=13\cdot 10+2",
        r"160=12\cdot 14-8", r"210=20\cdot 10+10",
        r"300=22\cdot 13+14", r"400=18\cdot 21+22",
    ]
    for i, t in enumerate(TENGLIK, start=11):
        a(_k(i, r"$%s$" % t))

    # -- 21-30. Ko'paytmani berilgan songa bo'lgandagi qoldiq. --
    QOLDIQ = [
        (r"11\cdot 13\cdot 21\cdot 25\cdot 29", 6),
        (r"15\cdot 17\cdot 23\cdot 27\cdot 31", 7),
        (r"12\cdot 32\cdot 19\cdot 47\cdot 53", 10),
        (r"37\cdot 49\cdot 59\cdot 69\cdot 79", 13),
        (r"54\cdot 67\cdot 75\cdot 120\cdot 130", 11),
        (r"35\cdot 27\cdot 65\cdot 45\cdot 27", 8),
        (r"22^{2}\cdot 25^{3}", 6),
        (r"45^{2}\cdot 33^{3}", 7),
        (r"23^{3}\cdot 99^{3}", 7),
        (r"(29\cdot 41)^{3}", 11),
    ]
    for i, (ifoda, bol) in enumerate(QOLDIQ, start=21):
        a(_k(i, r"$%s$ ni $%d$ ga;" % (ifoda, bol)))

    # -- 31-35. Qoldiqdan boshqa qoldiqni topish. --------------
    for i, (katta, qoldiq, kichik) in enumerate(
            ((10, 7, 5), (18, 15, 6), (24, 17, 12), (300, 125, 30),
             (240, 199, 10)), start=31):
        a(_k(i, r"Sonni $%d$ ga bo'lganda $%d$ qoldiq qoladi. Bu sonni "
                r"$%d$ ga bo'lgandagi qoldiqni toping."
                % (katta, qoldiq, kichik)))

    # -- 36-40. Karrali ifodaning qoldig'i. --------------------
    for i, (katta, qoldiq, kof, kichik) in enumerate(
            ((25, 24, 4, 20), (30, 20, 4, 15), (40, 30, 5, 8),
             (75, 18, 3, 9), (50, 49, 2, 4)), start=36):
        a(_k(i, r"$a$ sonini $%d$ ga bo'lganda $%d$ qoldiq qoladi. "
                r"$%da$ sonini $%d$ ga bo'lgandagi qoldiqni toping."
                % (katta, qoldiq, kof, kichik)))

    # -- 41-50. Ikki sonning qoldiqlari bo'yicha amal. ---------
    a(_k(41, r"Ikki sonni $7$ ga bo'lganda mos ravishda $3$ va $5$ "
             r"qoldiq qoladi. Bu sonlar ko'paytmasini $7$ ga "
             r"bo'lgandagi qoldiqni toping."))
    a(_k(42, r"Ikki sonni $8$ ga bo'lganda mos ravishda $5$ va $6$ "
             r"qoldiq qoladi. Bu sonlar ko'paytmasini $8$ ga "
             r"bo'lgandagi qoldiqni toping."))
    a(_k(43, r"Ikki sonni $9$ ga bo'lganda mos ravishda $4$ va $7$ "
             r"qoldiq qoladi. Bu sonlar ko'paytmasini $9$ ga "
             r"bo'lgandagi qoldiqni toping."))
    a(_k(44, r"Ikki sonni $10$ ga bo'lganda mos ravishda $6$ va $9$ "
             r"qoldiq qoladi. Bu sonlar kvadratlari yig'indisini $10$ "
             r"ga bo'lgandagi qoldiqni toping."))
    a(_k(45, r"Ikki sonni $11$ ga bo'lganda mos ravishda $5$ va $2$ "
             r"qoldiq qoladi. Bu sonlar kvadratlari yig'indisini $11$ "
             r"ga bo'lgandagi qoldiqni toping."))
    a(_k(46, r"Ikki sonni $9$ ga bo'lganda mos ravishda $2$ va $7$ "
             r"qoldiq qoladi. Bu sonlar kvadratlari yig'indisini $9$ "
             r"ga bo'lgandagi qoldiqni toping."))
    a(_k(47, r"Ikki sonni $7$ ga bo'lganda mos ravishda $2$ va $4$ "
             r"qoldiq qoladi. Bu sonlar kublari yig'indisini $7$ ga "
             r"bo'lgandagi qoldiqni toping."))
    a(_k(48, r"Ikki sonni $8$ ga bo'lganda mos ravishda $1$ va $3$ "
             r"qoldiq qoladi. Bu sonlar kublari yig'indisini $8$ ga "
             r"bo'lgandagi qoldiqni toping."))
    a(_k(49, r"Ikki sonni $12$ ga bo'lganda mos ravishda $5$ va $6$ "
             r"qoldiq qoladi. Bu sonlar yig'indisining kvadratini $12$ "
             r"ga bo'lgandagi qoldiqni toping."))
    a(_k(50, r"Ikki sonni $11$ ga bo'lganda mos ravishda $8$ va $9$ "
             r"qoldiq qoladi. Bu sonlar yig'indisining kvadratini $11$ "
             r"ga bo'lgandagi qoldiqni toping."))

    # -- 51-55. Qoldiqlari bir xil bo'ladigan bo'luvchi. -------
    for i, (sonlar, oxiri) in enumerate(
            (("12; 38 va 77", "bir xil"), ("24; 57 va 79", "bir xil"),
             ("107; 84 va 153", "bir xil"), ("108; 146 va 241", "teng"),
             ("100; 169 va 215", "teng")), start=51):
        a(_k(i, r"$%s$ sonlarining har birini birdan katta qanday "
                r"natural songa bo'lganda qoldiqlar %s bo'ladi?"
                % (sonlar, oxiri)))

    # -- 56-65. Ifodaning oxirgi raqamini toping. --------------
    OXIRGI = [
        r"36\cdot 57",
        r"12\cdot 13",
        r"14\cdot 28\cdot 12",
        r"13\cdot 27\cdot 39",
        r"12\cdot 13\cdot 14+15\cdot 16\cdot 17",
        r"17\cdot 13\cdot 9+23\cdot 25\cdot 27",
        r"16\cdot 18\cdot 12-7\cdot 5\cdot 13",
        r"27\cdot 29\cdot 41-57\cdot 13\cdot 11",
        r"16\cdot 19\cdot 12-15\cdot 13\cdot 11",
        r"28\cdot 36\cdot 16-19\cdot 17\cdot 16",
    ]
    for i, t in enumerate(OXIRGI, start=56):
        a(_k(i, r"$%s$" % t))

    # -- 66-95. Berilgan ifodalarning oxirgi raqamini toping. --
    DARAJA = [
        r"2^{1001}", r"2^{1502}", r"52^{185}", r"1402^{512}",
        r"3^{202}", r"3^{180}", r"13^{251}", r"523^{11}",
        r"4^{1000}", r"4^{4567}", r"5^{2222}", r"6^{1234}",
        r"7^{1026}", r"7^{123}", r"17^{102}", r"257^{12}",
        r"8^{12}", r"8^{121}", r"28^{503}", r"888^{888}",
        r"9^{9999}", r"29^{30}", r"16^{26^{36^{46^{56}}}}",
        r"34^{43}+43^{34}", r"99^{1015}+1015^{1016}",
        r"21^{2121}-17^{1717}", r"3^{120}+8^{121}",
        r"3015^{3016}+3016^{3017}", r"4^{1015}+7^{1016}",
        r"4\cdot(3^{21}+79^{97})+7",
    ]
    for i, t in enumerate(DARAJA, start=66):
        a(_k(i, r"$%s$" % t))

    # -- 96-107. Oxirgi raqam va qoldiqqa oid masalalar. -------
    # 96, 97: kitobda birinchi ko'paytmaning yuqori chegarasi
    # bosilmagan — AYNAN kitobdagidek ko'chirilgan.
    a(_k(96, r"$1\cdot 2\cdot 3\cdot\ldots\ -\ 1\cdot 3\cdot 5\cdot"
             r"\ldots\cdot 41$ ning oxirgi raqamini toping."))
    a(_k(97, r"$1\cdot 2\cdot 3\cdot\ldots\ +\ 1\cdot 3\cdot 5\cdot"
             r"\ldots\cdot 31$ ning oxirgi raqamini toping."))
    a(_k(98, r"$1\cdot 2\cdot 3\ldots 50-2\cdot 4\cdot 6\cdot\ldots"
             r"\cdot 40$ ning oxirgi raqamini toping."))
    a(_k(99, r"$2,3,4,5,6,7$ ga bo'lganda $1$ qoldiq qoladigan uch "
             r"xonali sonlarni toping?"))
    a(_k(100, r"$4$, $5$, $6$, $9$ sonlariga bo'linganda qoldiqlar bir "
              r"xil bo'ladigan yuzdan katta eng kichik natural sonni "
              r"toping."))
    a(_k(101, r"Sovg'alarni qutiga ikkitadan, uchtadan, to'rttadan, "
              r"beshtadan va oltitadan qilib joylaganda har safar bitta "
              r"sovg'a ortib qolmoqda. Agar sovg'alar $100$ tadan ko'p, "
              r"lekin $150$ tadan kam bo'lsa, sovg'alar sonini "
              r"aniqlang."))
    a(_k(102, r"Sovg'alarni qutiga to'rttadan, oltitadan va "
              r"to'qqiztadan qilib joylaganda har safar bitta sovg'a "
              r"ortib qolmoqda. Agar sovg'alar $120$ tadan ko'p, lekin "
              r"$150$ tadan kam bo'lsa, sovg'alar sonini aniqlang."))
    a(_k(103, r"Konfetlarni qutiga uchtadan, to'rttadan, beshtadan, "
              r"oltitadan qilib joylashtirganda har safar oxirgi qutiga "
              r"$1$ ta konfet yetmay qolyapti. Agar konfetlar soni $1$ "
              r"tadan ko'p bo'lsa, konfetlar soni kamida nechta?"))
    a(_k(104, r"Konfetlarni qutiga beshtadan, oltitadan, to'qqiztadan "
              r"qilib joylashtirganda har safar oxirgi qutiga $2$ ta "
              r"konfet yetmayapti. Konfetlar soni kamida nechta?"))
    a(_k(105, r"Bir bola sharlarni to'rttadan qilib ajratganda $2$ ta; "
              r"beshtadan qilib ajratganda $3$ ta; $10$ tadan qilib "
              r"ajratganda $8$ ta shar yetmayapti. Sharlar soni kamida "
              r"nechta?"))
    a(_k(106, r"Nechta natural sonni $5$ ga bo'lganda bo'linma va "
              r"qoldiq o'zaro teng bo'ladi?"))
    a(_k(107, r"Nechta natural sonni $50$ ga bo'lganda bo'linma va "
              r"qoldiq o'zaro teng bo'ladi?"))

    # -- Iqtidorli o'quvchilar uchun (108-120). ----------------
    a(_k(108, r"Qandaydir tub sonni $60$ ga bo'lganda qoldiq murakkab "
              r"son bo'ldi. Qoldiqni toping."))
    a(_k(109, r"$1+2+3+\ldots+96$ ning oxirgi raqamini toping."))
    a(_k(110, r"$1+2+3+\ldots+137$ ning oxirgi raqamini toping."))
    a(_k(111, r"$1^{2}+2^{2}+3^{2}+\ldots+98^{2}+99^{2}$ sonining "
              r"oxirgi raqamini toping."))
    a(_k(112, r"$1^{2}+2^{2}+3^{2}+\ldots+998^{2}+999^{2}$ sonining "
              r"oxirgi raqamini toping."))
    a(_k(113, r"$1!+2!+3!+\ldots+99!+100!$ sonining oxirgi raqamini "
              r"toping."))
    a(_k(114, r"$1!+2!+3!+\ldots+99!$ sonining oxirgi ikkita raqamini "
              r"toping."))
    a(_k(115, r"$(1!+3!+5!+\ldots+87!)^{2}$ sonining oxirgi raqamini "
              r"toping."))
    a(_k(116, r"$1+1\cdot 3+1\cdot 3\cdot 5+1\cdot 3\cdot 5\cdot 7+"
              r"\ldots+1\cdot 3\cdot 5\cdot\ldots\cdot 47\cdot 49$ "
              r"sonining oxirgi raqamini toping."))
    a(_k(117, r"$7^{101}$ sonini $6$ ga bo'lganda qoldiqni toping."))
    a(_k(118, r"$8^{315}$ sonini $9$ ga bo'lganda qoldiqni toping."))
    a(_k(119, r"$x,y$ natural sonlar bo'lsa, $x^{4}+y^{4}$ soni qanday "
              r"raqamlar bilan tugashi mumkin?"))
    a(_k(120, r"$1!+2!+3!+\ldots+n!=k^{2}$ tenglamani butun sonlarda "
              r"yeching."))
    return m


# Javob kaliti — kitobning 51-betidan AYNAN (o'zgartirilmagan).
KALIT = [
    "14; 11", "10; 4", "39; 5", "8", "16", "18", "8", "259", "258",
    "290",
    "to'g'ri", r"$60=16\cdot 3+12$", r"$30=7\cdot 4+2$", "to'g'ri",
    r"$121=8\cdot 15+1$", "to'g'ri", r"$160=12\cdot 13+4$", "to'g'ri",
    "to'g'ri", r"$400=18\cdot 22+4$",
    "3", "3", "6", "12", "4", "7", "4", "5", "1", "1",
    "2", "3", "5", "5", "9", "16", "5", "6", "0", "2",
    "1", "6", "1", "7", "7", "8", "2", "4", "1", "3",
    "13", "11", "23", "19", "23",
    "2", "6", "4", "9", "4", "4", "1", "2", "3", "0",
    "2", "4", "2", "6", "9", "1", "7", "7", "6", "4",
    "5", "6", "9", "3", "9", "1", "6", "8", "2", "6",
    "9", "1", "6", "3", "4", "4", "9", "1", "5", "5",
    "5", "5", "0", "421, 841", "181", "121", "145", "59", "88", "22",
    "4 ta", "49",
    "49", "6", "3", "0", "0", "3", "13", "9", "9", "1", "8",
    "0, 1, 2, 5, 6, 7",
    r"$n=1,\ k=1$ va $n=3,\ k=3$",
]


BOSH = r"""%% ===============================================================
%%  IDC "1-KITOB" - 5-MAVZU
%%  "Qoldiqli bo'lish. Oxirgi raqam" (42-51-betlar, 120 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg_bob5_asl.py
%%
%%  108--120-masalalar kitobda "Iqtidorli o'quvchilar uchun"
%%  sarlavhasi ostida turadi. Mavzuda chizma yo'q.
%%
%%  Kompilyatsiya:  xelatex IDC_alg_5-mavzu_asl.tex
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
              5.\ QOLDIQLI BO'LISH. OXIRGI RAQAM}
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
\begin{multicols}{4}
\raggedcolumns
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
