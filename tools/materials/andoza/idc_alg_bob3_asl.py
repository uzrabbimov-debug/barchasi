# -*- coding: utf-8 -*-
"""IDC "1-kitob" 3-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Sonlarni tub ko'paytuvchilarga ajratish, EKUB va EKUK",
23--31-bet, 110 masala. Javob kaliti kitobning 31-betidan AYNAN
ko'chirilgan.

Mavzuda chizma yo'q. Kitobning O'Z sarlavhalari saqlangan
("31-40. Berilgan sonlarning eng katta umumiy bo'luvchisini (EKUB)
toping." kabi) — ular `idc_alg_bob3_qollanma.py` da misol turiga
aylanadi.

Ikki joyda kitobning o'zi to'liq emas:

  * 50-masala skanda bulg'angan (25-bet, o'ng ustun oxiri). Raqamlar
    shakli "AAA, BB va CCC" ko'rinishida o'qiladi, javob kaliti esa
    3000. EKUK(100; x; 250)=3000 shartini qanoatlantiruvchi YAGONA
    ikki xonali x — 24 (48 da 6000, 72 da 9000 chiqadi). Shuning
    uchun masala "100, 24 va 250" deb ko'chirilgan.
  * 109-masala isbot masalasi ("isbotlang") — kitob kalitida uning
    javobi yo'q, ko'chirmada ham o'sha o'rin ochiq qoldirilgan.

    python tools/materials/andoza/idc_alg_bob3_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC_alg_3-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 3, 23, 31, 110
NOM = "Sonlarni tub ko'paytuvchilarga ajratish, EKUB va EKUK"

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi shu masaladan
# oldin turadi (30-bet).
IQTIDORLI = 101


def _k(n: int, matn: str) -> tuple[int, str]:
    return (n, matn)


def masalalar() -> list[tuple[int, str]]:
    m: list[tuple[int, str]] = []
    a = m.append

    # -- 1-20. Hisoblang. --------------------------------------
    HISOB = [
        r"5!",
        r"4!+3!",
        r"0!+1!+2!+3!",
        r"2!\cdot 5!",
        r"\dfrac{6!}{240}",
        r"\dfrac{6!}{4!}",
        r"\dfrac{7!}{5!}",
        r"\dfrac{4!+5!}{4!}",
        r"\dfrac{6!-5!}{5!}",
        r"\dfrac{4!+5!}{4!-3!}",
        r"12^{0}",
        r"3^{4}",
        r"5^{3}",
        r"4^{2}-2^{4}",
        r"12\cdot 2^{3}",
        r"(2\cdot 3^{3}-6^{2}):9",
        r"(4^{3}-6!:4!):17",
        r"(174:87+2!)^{3}-8^{2}",
        r"\dfrac{10^{2}+24^{2}}{26^{2}}",
        r"\dfrac{1^{3}+2^{3}+3^{3}+4^{3}}{(1+2+3+4)^{2}}",
    ]
    for i, t in enumerate(HISOB, start=1):
        a(_k(i, r"$%s$" % t))

    # -- 21-30. Sonlarni tub ko'paytuvchilarga ajrating. --------
    AJRAT = [32, 72, 60, 196, 180, 270, 720, 1440, 900, 1001]
    for i, n in enumerate(AJRAT, start=21):
        a(_k(i, r"$%d$" % n))

    # -- 31-40. EKUB toping. -----------------------------------
    EKUB = [
        "48 va 60", "72 va 192", "200 va 360", "84 va 350",
        "121 va 154", "1440 va 1200", "1001 va 3080",
        "24; 36 va 80", "120; 96 va 180", "36; 180; 276 va 420",
    ]
    for i, t in enumerate(EKUB, start=31):
        a(_k(i, t))

    # -- 41-50. EKUK toping. -----------------------------------
    # 50-masala: skan bulg'angan, kalit (3000) bo'yicha tiklangan.
    EKUK = [
        "6 va 28", "48 va 45", "36 va 21", "40 va 24", "52 va 65",
        "120 va 144", "35 va 42", "12; 18 va 45", "25; 40 va 12",
        "100; 24 va 250",
    ]
    for i, t in enumerate(EKUK, start=41):
        a(_k(i, t))

    # -- 51-55. EKUB va EKUK ustida amallar. -------------------
    a(_k(51, r"$12$ va $16$ sonlarining eng katta umumiy bo'luvchisi "
             r"va eng kichik umumiy karralisi yig'indisini toping."))
    a(_k(52, r"$24$ va $30$ sonlarining eng kichik umumiy karralisi "
             r"$100$ dan qancha ortiq?"))
    a(_k(53, r"$20$ va $24$ sonlarining eng kichik umumiy karralisini "
             r"eng katta umumiy bo'luvchisiga nisbatini toping."))
    a(_k(54, r"$42$ va $154$ sonlari eng kichik umumiy karralisining "
             r"eng katta umumiy bo'luvchisiga nisbatini toping."))
    a(_k(55, r"$210$ va $280$ sonlari eng kichik umumiy karralisining "
             r"eng katta umumiy bo'luvchisiga nisbatini toping."))

    # -- 56-65. EKUB va EKUK ga oid matnli masalalar. ----------
    a(_k(56, r"Elbekda $16$ ta kitob va $24$ ta daftar bor. U barcha "
             r"daftar va kitoblarni har bir do'stiga teng bo'ladigan "
             r"qilib bo'lib bermoqchi. U eng ko'pi bilan nechta "
             r"do'stiga daftar va kitob bera oladi?"))
    a(_k(57, r"To'g'ri to'rtburchak shaklidagi istirohat bog'ning eni "
             r"va bo'yi mos ravishda $120$~m va $108$~m ga teng. "
             r"Istirohat bog'i chegarasi bo'ylab oralaridagi masofa "
             r"bir xil qilib chiroqlar o'rnatildi. Chiroqlar orasidagi "
             r"masofa eng ko'pi bilan necha metr bo'la oladi?"))
    a(_k(58, r"To'g'ri to'rtburchakning tomonlari $48$ va $64$ ga "
             r"teng. To'g'ri to'rtburchakni kamida nechta bir xil "
             r"kvadratlar bilan qoplash mumkin?"))
    a(_k(59, r"Eni, bo'yi va balandligi mos ravishda $12$, $6$ va $4$ "
             r"bo'lgan xonaga kub shaklidagi qutilar bilan "
             r"to'ldirilmoqda. Barcha qutilar bir xil o'lchamli va "
             r"xona to'liq to'ldirildi. Xonaga eng kamida nechta quti "
             r"ketgan?"))
    a(_k(60, r"Sinfda $16$ ta o'g'il bola va $12$ ta qiz bola bor. "
             r"O'qituvchi bolalarni va qizlarni bir xil sondagi "
             r"o'quvchi bo'lgan guruhlarga bo'lmoqchi. Bitta guruhda "
             r"faqat qizlar yoki faqat o'g'il bolalar bo'lishi kerak "
             r"bo'lsa, bir guruhda eng ko'pi bilan nechta o'quvchi "
             r"bo'lishi mumkin?"))
    a(_k(61, r"Hasan $18$ ga karrali sonlar qatorini, Husan esa $15$ "
             r"ga karrali sonlar qatorini yozmoqda. Ular tuzgan "
             r"qatorlardagi birinchi umumiy sonni toping."))
    a(_k(62, r"Hasan $27$ ga karrali sonlar qatorini, Husan esa $45$ "
             r"ga karrali sonlar qatorini yozmoqda. Ular tuzgan "
             r"qatorlardagi birinchi umumiy sonni toping."))
    a(_k(63, r"Avtobus bekatidan A yo'nalishli avtobuslar har $24$ "
             r"minutda, B yo'nalishli avtobuslar esa har $18$ minutda "
             r"jo'naydi. Agar A va B yo'nalishli avtobuslar soat "
             r"$11{:}00$ da bekatdan bir paytda jo'nashgan bo'lsa, "
             r"keyingi safar A va B yo'nalishli avtobuslar soat "
             r"nechada yana bir paytda jo'nashadi?"))
    a(_k(64, r"Avtobus bekatidan A yo'nalishli avtobuslar har $15$ "
             r"minutda, B yo'nalishli avtobuslar esa har $16$ minutda "
             r"jo'naydi. Agar A va B yo'nalishli avtobuslar soat "
             r"$12{:}00$ da bekatdan bir paytda jo'nashgan bo'lsa, "
             r"keyingi safar A va B yo'nalishli avtobuslar soat "
             r"nechada yana bir paytda jo'nashadi?"))
    a(_k(65, r"Alisherning qadami uzunligi $60$~sm, akasiniki esa "
             r"$72$~sm. Agar ular bir joydan, bir yo'nalishda qadam "
             r"tashlashni boshlashsa, qancha masofada ularning "
             r"qadamlari birinchi marta ustma-ust tushadi?"))

    # -- 66-70. Kesmada berilgan son bilan o'zaro tub sonlar. ---
    OZTUB = [("[8;25]", 21), ("[3;18]", 15), ("[15;30]", 32),
             ("[12;30]", 36), ("[7;25]", 22)]
    for i, (kesma, n) in enumerate(OZTUB, start=66):
        a(_k(i, r"$%s$ kesmada $%d$ bilan o'zaro tub bo'lgan sonlar "
                r"nechta?" % (kesma, n)))

    # -- 71-75. Oraliqdagi o'zaro tub sonlar juftliklari soni. --
    for i, kesma in enumerate(("[4;8]", "[3;6]", "[12;15]", "[20;24]",
                               "[30;36]"), start=71):
        a(_k(i, r"$%s$" % kesma))

    # -- 76-78. Hisoblang. -------------------------------------
    for i, (x, y) in enumerate(((12, 8), (16, 36), (25, 60)), start=76):
        a(_k(i, r"$EKUB(%d;%d)\cdot EKUK(%d;%d)$" % (x, y, x, y)))

    # -- 79-90. EKUB, EKUK va ko'paytma bog'lanishi. -----------
    a(_k(79, r"Ikki natural sonning EKUBi va EKUKi mos ravishda $6$ "
             r"va $72$ ga teng bo'lsa, bu sonlarning ko'paytmasini "
             r"toping."))
    a(_k(80, r"Ikki natural sonning EKUBi va EKUKi mos ravishda $15$ "
             r"va $135$ ga teng bo'lsa, bu sonlarning ko'paytmasini "
             r"toping."))
    a(_k(81, r"Ikki natural sonning ko'paytmasi $720$ ga, EKUBi $12$ "
             r"ga teng bo'lsa, bu sonlarning EKUKini toping."))
    a(_k(82, r"Ikki natural sonning ko'paytmasi $7200$ ga, EKUBi $10$ "
             r"ga teng bo'lsa, bu sonlarning EKUKini toping."))
    a(_k(83, r"Ikki natural sonning ko'paytmasi $2400$ ga, EKUKi $120$ "
             r"ga teng bo'lsa, bu sonlarning EKUBini toping."))
    a(_k(84, r"Ikki natural sonning ko'paytmasi $864$ ga, EKUKi $72$ "
             r"ga teng bo'lsa, bu sonlarning EKUBini toping."))
    a(_k(85, r"O'zaro tub sonlarning EKUKi $84$ ga teng bo'lsa, "
             r"ularning ko'paytmasini toping."))
    a(_k(86, r"Agar $x,y,p,t$ turli tub sonlar bo'lsa $a=x^{3}yp^{2}$ "
             r"va $b=x^{2}pt^{3}$ sonlarining EKUBi va EKUKini "
             r"toping."))
    a(_k(87, r"Agar $x,t,k,m,n$ turli tub sonlar bo'lsa "
             r"$a=x^{4}t^{3}k^{2}m$ va $b=t^{2}km^{3}n$ larning EKUBi "
             r"va EKUKini toping."))
    a(_k(88, r"O'zaro tub sonlar juftligini hosil qilish uchun $330$ "
             r"va $420$ sonlarining har birini qanday natural songa "
             r"bo'lish kerak?"))
    a(_k(89, r"O'zaro tub sonlar juftligini hosil qilish uchun $125$ "
             r"va $240$ sonlarining har birini qanday natural songa "
             r"bo'lish kerak?"))
    a(_k(90, r"$EKUK(2^{n};5^{n})=100$ bo'lsa, $n$ ning qiymatini "
             r"toping."))

    # -- 91-100. Shartlarni qanoatlantiruvchi x, y natural sonlar. -
    SISTEMA = [
        ("EKUB", 12, "x+y=96"), ("EKUB", 15, "x+y=150"),
        ("EKUB", 11, "x+y=99"), ("EKUB", 20, "x+y=140"),
        ("EKUB", 9, "x+y=99"), ("EKUK", 72, "xy=432"),
        ("EKUK", 24, "xy=48"), ("EKUK", 160, "xy=640"),
        ("EKUK", 180, "xy=1800"), ("EKUK", 240, "xy=1920"),
    ]
    for i, (fn, qiymat, shart) in enumerate(SISTEMA, start=91):
        a(_k(i, r"$\begin{cases}%s(x;y)=%d\\ %s\end{cases}$"
                % (fn, qiymat, shart)))

    # -- Iqtidorli o'quvchilar uchun (101-110). -----------------
    a(_k(101, r"$k!$ soni $4040$ ga bo'linadigan eng kichik $k$ "
              r"natural sonni toping."))
    a(_k(102, r"$6\times 9$ to'g'ri to'rtburchak $54$ ta birlik "
              r"kvadratchalardan tashkil topgan. To'g'ri to'rtburchak "
              r"diagonali kvadrat tomonlari orqali nechta qismga "
              r"bo'linadi?"))
    a(_k(103, r"$50!$ soni qanday eng kichik natural songa "
              r"bo'linmaydi?"))
    a(_k(104, r"Agar $11!=\overline{3991a800}$ bo'lsa, $a$ raqamni "
              r"toping."))
    a(_k(105, r"Agar $12!=\overline{4790a1600}$ bo'lsa, $a$ raqamni "
              r"toping."))
    a(_k(106, r"$10$ ga bo'linmaydigan ikkita natural son ko'paytmasi "
              r"$10000$ ga teng bo'lsa, bu sonlar yig'indisini "
              r"toping."))
    a(_k(107, r"Raqamlari ko'paytmasi $2500$ ga teng bo'lgan natural "
              r"son mavjudmi? $2110$ ga teng bo'lgani-chi? $1900$ ga "
              r"teng bo'lgani-chi?"))
    a(_k(108, r"Beshta shunday murakkab ikki xonali son mavjudmi, "
              r"ulardan ixtiyoriy ikkitasi o'zaro tub sonlar bo'lsin?"))
    a(_k(109, r"$n$ natural sonning ixtiyoriy qiymatida $2n+3$ va "
              r"$3n+4$ sonlari har doim o'zaro tub bo'lishini "
              r"isbotlang."))
    a(_k(110, r"$a$ va $b$ o'zaro tub natural sonlar uchun $7a=8b$ "
              r"tenglik o'rinli bo'lsa, $a+b$ ni toping."))
    return m


# Javob kaliti — kitobning 31-betidan AYNAN (o'zgartirilmagan).
# 109-masala javobi kitobda YO'Q (isbot masalasi).
KALIT = [
    "120", "30", "10", "240", "3", "30", "42", "6", "5", "8",
    "1", "81", "125", "0", "96", "2", "2", "0", "1", "1",
    r"$2^{5}$", r"$2^{3}\cdot 3^{2}$", r"$2^{2}\cdot 3\cdot 5$",
    r"$2^{2}\cdot 7^{2}$", r"$2^{2}\cdot 3^{2}\cdot 5$",
    r"$2\cdot 3^{3}\cdot 5$", r"$2^{4}\cdot 3^{2}\cdot 5$",
    r"$2^{5}\cdot 3^{2}\cdot 5$", r"$2^{2}\cdot 3^{2}\cdot 5^{2}$",
    r"$7\cdot 11\cdot 13$",
    "12", "24", "40", "14", "11", "240", "77", "4", "12", "12",
    "84", "720", "252", "120", "260", "720", "210", "180", "600",
    "3000",
    "52", "20", "30", "33", "12", "8", "12 m", "12", "36", "4",
    "90", "135", "12:12", "16:00", "360",
    "11 ta", "8 ta", "8 ta", "6 ta", "9 ta",
    "7", "4", "4", "6", "12",
    "96", "576", "1500", "432", "2025",
    "60", "720", "20", "12", "84",
    r"$B=x^{2}p$;\ \ $K=x^{3}yp^{2}t^{3}$",
    r"$B=t^{2}km$;\ \ $K=x^{4}t^{3}k^{2}m^{3}n$",
    "30", "5", "2",
    r"$(12;84)$, $(36;60)$, $(60;36)$, $(84;12)$",
    r"$(15;135)$, $(45;105)$, $(105;45)$, $(135;15)$",
    r"$(11;88)$, $(22;77)$, $(44;55)$, $(55;44)$, $(77;22)$, "
    r"$(88;11)$",
    r"$(20;120)$, $(40;100)$, $(60;80)$, $(80;60)$, $(100;40)$, "
    r"$(120;20)$",
    r"$(9;90)$, $(18;81)$, $(27;72)$, $(36;63)$, $(45;54)$, "
    r"$(54;45)$, $(63;36)$, $(72;27)$, $(81;18)$, $(90;9)$",
    r"$(6;72)$, $(18;24)$, $(24;18)$, $(72;6)$",
    r"$(2;24)$, $(6;8)$, $(8;6)$, $(24;2)$",
    r"$(4;160)$, $(20;32)$, $(32;20)$, $(160;4)$",
    r"$(10;180)$, $(20;90)$, $(90;20)$, $(180;10)$",
    r"$(8;240)$, $(16;120)$, $(24;80)$, $(40;48)$, $(48;40)$, "
    r"$(80;24)$, $(120;16)$, $(240;8)$",
    "101", "12", "53", "6", "0", "641", "ha, yo'q, yo'q",
    "mavjud emas",
    r"\textit{(kitobda javob berilmagan)}",
    "15",
]


BOSH = r"""%% ===============================================================
%%  IDC "1-KITOB" - 3-MAVZU
%%  "Sonlarni tub ko'paytuvchilarga ajratish, EKUB va EKUK"
%%  (23-31-betlar, 110 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg_bob3_asl.py
%%
%%  101--110-masalalar kitobda "Iqtidorli o'quvchilar uchun"
%%  sarlavhasi ostida turadi. Mavzuda chizma yo'q.
%%
%%  Kompilyatsiya:  xelatex IDC_alg_3-mavzu_asl.tex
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
              3.\ SONLARNI TUB KO'PAYTUVCHILARGA AJRATISH,
              EKUB VA EKUK}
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
\begin{multicols}{3}
\begin{enumerate}[leftmargin=*,itemsep=0.6pt,topsep=0pt]
%s
\end{enumerate}
\end{multicols}}

\end{document}
"""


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
    tana.append(OXIR % "\n".join("\\item %s" % j for j in KALIT))

    CHIQISH.parent.mkdir(parents=True, exist_ok=True)
    CHIQISH.write_text("".join(tana), encoding="utf-8")
    print("Yozildi: %s" % CHIQISH.relative_to(ILDIZ))
    print("  masala: %d" % len(m))
    print("  javob kaliti: %d ta" % len(KALIT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
