# -*- coding: utf-8 -*-
"""IDC "1-kitob" 6-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Oddiy kasrlar va ular ustida amallar", 57--68-bet,
152 masala. Javob kaliti kitobning 67--68-betlaridan AYNAN
ko'chirilgan.

Mavzuda chizma yo'q. Kitobning O'Z sarlavhalari saqlangan
("1-15. Kasrlarni qisqartiring." kabi) — ular
`idc_alg_bob6_qollanma.py` da misol turiga aylanadi.

    python tools/materials/andoza/idc_alg_bob6_asl.py
"""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC_alg_6-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 6, 57, 68, 152
NOM = "Oddiy kasrlar va ular ustida amallar"

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi shu masaladan
# oldin turadi (66-bet).
IQTIDORLI = 143


def _k(n: int, matn: str) -> tuple[int, str]:
    return (n, matn)


def _kasr(s: int, m: int) -> str:
    return r"\dfrac{%d}{%d}" % (s, m)


def _aralash(b: int, s: int, m: int) -> str:
    return r"%d\tfrac{%d}{%d}" % (b, s, m)


def masalalar() -> list[tuple[int, str]]:
    m: list[tuple[int, str]] = []
    a = m.append

    # -- 1-15. Kasrlarni qisqartiring. -------------------------
    QISQART = [(10, 24), (14, 35), (42, 56), (12, 30), (64, 768),
               (48, 576), (96, 144), (48, 360), (248, 930), (222, 370),
               (108, 432), (210, 294), (192, 288), (924, 1001),
               (2160, 2520)]
    for i, (s, mx) in enumerate(QISQART, start=1):
        a(_k(i, r"$%s$" % _kasr(s, mx)))

    # -- 16-25. Aralash kasrlarni noto'g'ri kasrga aylantiring. -
    ARALASH = [(2, 1, 8), (5, 11, 12), (1, 3, 10), (12, 4, 7),
               (4, 3, 11), (2, 45, 46), (6, 23, 25), (8, 17, 18),
               (1, 99, 101), (14, 3, 11)]
    for i, (b, s, mx) in enumerate(ARALASH, start=16):
        a(_k(i, r"$%s$" % _aralash(b, s, mx)))

    # -- 26-35. Noto'g'ri kasrlarni aralash kasrga keltiring. ---
    NOTOGRI = [(41, 10), (49, 8), (55, 12), (77, 9), (120, 17),
               (200, 19), (240, 41), (1000, 33), (1200, 53),
               (1001, 101)]
    for i, (s, mx) in enumerate(NOTOGRI, start=26):
        a(_k(i, r"$%s$" % _kasr(s, mx)))

    # -- 36-45. Kasrlarni umumiy maxrajga keltiring. -----------
    a(_k(36, r"$%s$ va $%s$" % (_kasr(5, 6), _kasr(7, 8))))
    a(_k(37, r"$%s$ va $%s$" % (_kasr(3, 10), _kasr(11, 15))))
    a(_k(38, r"$%s$ va $%s$" % (_kasr(12, 35), _kasr(5, 14))))
    a(_k(39, r"$%s$ va $%s$" % (_kasr(31, 48), _kasr(17, 18))))
    a(_k(40, r"$%s$ va $%s$" % (_kasr(5, 11), _kasr(7, 9))))
    a(_k(41, r"$%s$ va $%s$" % (_kasr(16, 21), _kasr(5, 28))))
    a(_k(42, r"$%s$ va $%s$" % (_kasr(4, 65), _kasr(22, 39))))
    a(_k(43, r"$%s$ va $%s$" % (_kasr(5, 42), _kasr(7, 112))))
    a(_k(44, r"$%s$; $%s$ va $%s$"
             % (_kasr(3, 32), _kasr(5, 48), _kasr(7, 120))))
    a(_k(45, r"$%s$; $%s$ va $%s$"
             % (_kasr(5, 42), _kasr(3, 35), _kasr(7, 15))))

    # -- 46-50. Kasrlarni taqqoslang. --------------------------
    TAQQOS = [((2, 3), (5, 6)), ((5, 8), (3, 4)), ((2, 13), (5, 39)),
              ((5, 18), (7, 24)), ((6, 49), (2, 21))]
    for i, ((s1, m1), (s2, m2)) in enumerate(TAQQOS, start=46):
        a(_k(i, r"$a=%s$; $b=%s$" % (_kasr(s1, m1), _kasr(s2, m2))))

    # -- 51-60. a, b, c sonlarini o'sish tartibida joylashtiring.
    UCHTA = [((2, 3), (3, 4), (7, 12)), ((5, 6), (7, 8), (19, 24)),
             ((11, 16), (7, 12), (23, 24)), ((5, 9), (11, 24), (17, 36)),
             ((11, 15), (19, 24), (31, 40)), ((2, 5), (77, 160), (109, 240)),
             ((8, 13), (8, 11), (8, 15)), ((2, 3), (4, 7), (8, 11)),
             ((6, 11), (9, 17), (3, 5)), ((5, 8), (3, 5), (10, 17))]
    for i, ((s1, m1), (s2, m2), (s3, m3)) in enumerate(UCHTA, start=51):
        a(_k(i, r"$a=%s$; $b=%s$ va $c=%s$"
                % (_kasr(s1, m1), _kasr(s2, m2), _kasr(s3, m3))))

    # -- 61-135. Amallarni bajaring. ---------------------------
    AMAL = [
        r"\dfrac{5}{12}+\dfrac{1}{12}",
        r"\dfrac{4}{13}+\dfrac{7}{13}",
        r"1\tfrac{45}{49}+\dfrac{4}{49}",
        r"2\tfrac{1}{24}+3\tfrac{7}{24}",
        r"1\tfrac{19}{20}+3\tfrac{7}{20}",
        r"\dfrac{12}{25}-\dfrac{7}{25}",
        r"1\tfrac{33}{75}-\dfrac{28}{75}",
        r"10\tfrac{7}{9}-8\tfrac{1}{9}",
        r"2\tfrac{13}{24}-1\tfrac{19}{24}",
        r"12\tfrac{1}{9}-7\tfrac{7}{9}",
        r"\dfrac{5}{12}\cdot\dfrac{28}{75}",
        r"\dfrac{35}{39}\cdot\dfrac{52}{105}",
        r"1\tfrac{5}{17}\cdot 3\tfrac{1}{11}",
        r"2\tfrac{5}{19}\cdot 1\tfrac{14}{43}",
        r"11\tfrac{1}{11}\cdot 1\tfrac{5}{61}",
        r"\dfrac{6}{25}:\dfrac{12}{35}",
        r"\dfrac{72}{85}:\dfrac{48}{51}",
        r"2\tfrac{4}{11}:1\tfrac{7}{45}",
        r"3\tfrac{1}{17}:1\tfrac{5}{34}",
        r"\dfrac{30}{31}:1\tfrac{7}{93}",
        r"\dfrac{5}{8}+\dfrac{7}{12}",
        r"\dfrac{2}{3}-\dfrac{21}{40}",
        r"\dfrac{4}{5}-\dfrac{3}{8}",
        r"\dfrac{4}{21}+\dfrac{5}{6}",
        r"1\tfrac{5}{12}+3\tfrac{9}{16}",
        r"2\tfrac{7}{8}-1\tfrac{7}{12}",
        r"3\tfrac{5}{16}+2\tfrac{7}{24}",
        r"3\tfrac{1}{30}-1\tfrac{11}{45}",
        r"4\tfrac{23}{24}+7\tfrac{15}{16}",
        r"6\tfrac{3}{8}-4\tfrac{11}{12}",
        r"2-\dfrac{4}{7}",
        r"4-2\tfrac{1}{6}",
        r"8-4\tfrac{2}{5}",
        r"7-2\tfrac{6}{11}",
        r"12-7\tfrac{12}{17}",
        r"\dfrac{4}{\ \tfrac{2}{7}\ }",
        r"\dfrac{3}{\ \tfrac{6}{5}\ }",
        r"\dfrac{\ \tfrac{5}{6}\ }{2}",
        r"\dfrac{\ \tfrac{3}{7}\ }{8}",
        r"\dfrac{\ \tfrac{4}{7}\ }{\ \tfrac{6}{5}\ }",
        r"2+\dfrac{4}{3+\dfrac{5}{3-\frac{1}{2}}}",
        r"2+\dfrac{4+\dfrac{2-\frac{1}{4}}{3}}{7}",
        r"\left(\dfrac{2}{7}+\dfrac{5}{3}\right):\dfrac{2}{7}-"
        r"\dfrac{1}{4}",
        r"\dfrac{5}{3}:\left(\dfrac{5}{3}:\dfrac{2}{3}\right)+"
        r"\dfrac{1}{3}\cdot\dfrac{15}{20}-\dfrac{1}{12}",
        r"\left(3-\left(\dfrac{2}{5}+\left(\dfrac{1}{4}:\dfrac{6}{7}-"
        r"\dfrac{1}{2}\right)\right):\dfrac{1}{2}\right)-1\tfrac{3}{5}",
        r"\left(\dfrac{1}{199}+\dfrac{1}{200}\right):"
        r"\left(\dfrac{1}{199}-\dfrac{1}{200}\right)",
        r"\left(1\tfrac{3}{20}+2\tfrac{5}{12}\right)\cdot 120",
        r"\dfrac{10}{16}+\dfrac{3}{2}\cdot\left(\dfrac{17}{4}:17\right)"
        r"+3\tfrac{3}{4}:\dfrac{5}{6}",
        r"\left(\dfrac{14}{15}+\dfrac{5}{2}+\dfrac{3}{10}\right)\cdot"
        r"\dfrac{8}{7}\cdot\dfrac{3}{4}+\dfrac{5}{10}",
        r"\dfrac{3}{4}:\dfrac{5}{6}+2\tfrac{1}{2}\cdot\dfrac{2}{5}-"
        r"1:1\tfrac{1}{9}",
        r"\left(\dfrac{2}{15}+1\tfrac{7}{12}\right)\cdot\dfrac{30}{103}-"
        r"\left(2:2\tfrac{1}{4}\right)\cdot\dfrac{9}{32}",
        r"4\cdot\left(\dfrac{17}{5}-\dfrac{47}{40}\right)+"
        r"12\tfrac{1}{2}:6\tfrac{1}{4}+3",
        r"\dfrac{\left(1+\frac{1}{2}\right):"
        r"\left(2\frac{2}{3}+1\frac{5}{6}\right)}"
        r"{\left(2\frac{7}{10}-1\frac{2}{5}\right)\cdot"
        r"\left(1\frac{1}{2}-1\frac{6}{13}\right)}",
        r"\left(1\tfrac{1}{2}+3\tfrac{1}{3}-1\tfrac{1}{6}\right)\cdot"
        r"\left(1\tfrac{1}{4}+2\tfrac{1}{11}\right)",
        r"\dfrac{2\frac{1}{3}\cdot 1\frac{1}{2}+2\frac{3}{4}\cdot"
        r"3\frac{2}{11}}{\frac{9}{4}+10}",
        r"\dfrac{\left(2\frac{1}{3}\cdot 1\frac{1}{2}+3\cdot"
        r"1\frac{1}{3}\right):\frac{5}{2}}"
        r"{\left(1\frac{1}{2}+3\frac{1}{2}\right)\cdot 1\frac{1}{5}}",
        r"\dfrac{\left(\frac{49}{9}-2\right):"
        r"\left(1\frac{1}{3}+\frac{7}{18}\right)}"
        r"{\left(2\frac{1}{4}+3\frac{3}{4}\right)\cdot"
        r"\left(5-3\frac{1}{3}\right)}",
        r"\left(2\tfrac{1}{3}+1\tfrac{1}{4}\right)\cdot"
        r"\left(3\tfrac{2}{3}-2\tfrac{1}{6}\right):"
        r"\left(\dfrac{2}{5}+\dfrac{5}{9}\right)",
        r"\dfrac{\left(100\frac{2}{3}-99\frac{1}{3}\right)\cdot"
        r"\left(101\frac{1}{3}-100\frac{2}{3}\right)}"
        r"{\left(102\frac{1}{3}-99\frac{2}{3}\right)\cdot"
        r"\left(101\frac{1}{3}-99\frac{1}{3}\right)}",
        r"\dfrac{\left(52\frac{1}{6}-51\frac{1}{7}\right)\cdot"
        r"\left(5\frac{2}{3}-2\frac{1}{2}\right)}"
        r"{\left(102\frac{5}{6}-102\frac{2}{11}\right)\cdot"
        r"\left(8-7\frac{1}{12}\right)}",
        r"\dfrac{1\frac{1}{2}+3\frac{1}{3}-1\frac{1}{6}}"
        r"{2\frac{4}{9}+1\frac{1}{3}\cdot 2\frac{1}{3}}\cdot"
        r"\left(3\tfrac{7}{11}-2\tfrac{1}{2}\right)",
        r"\left(1\tfrac{5}{12}-\dfrac{5}{6}\right)\cdot"
        r"\left(5-2\tfrac{1}{3}\right)-"
        r"\left(3\tfrac{1}{3}-1\tfrac{2}{3}\right)\cdot"
        r"\left(2\tfrac{1}{4}-1\tfrac{1}{3}\right)",
        r"1+\dfrac{2+\dfrac{2-\frac{1}{2}}{2}}"
        r"{3+\dfrac{1}{3-\frac{1}{4}}}",
        r"\dfrac{5}{7}:\dfrac{\dfrac{4}{7}+\dfrac{1+\frac{1}{5}}{2}}"
        r"{\ \frac{3}{70}\ }",
        r"\dfrac{1+\dfrac{1-\frac{1}{3}}{2}}{2-\dfrac{1-\frac{1}{3}}{4}}",
        r"\left(1+\dfrac{1}{2}\right)\cdot\left(1+\dfrac{1}{3}\right)"
        r"\cdot\left(1+\dfrac{1}{4}\right)\cdot\ldots\cdot"
        r"\left(1+\dfrac{1}{99}\right)",
        r"\left(1+\dfrac{1}{5}\right)\cdot\left(1+\dfrac{1}{6}\right)"
        r"\cdot\left(1+\dfrac{1}{7}\right)\cdot\ldots\cdot"
        r"\left(1+\dfrac{1}{99}\right)",
        r"\left(1-\dfrac{1}{2}\right)\cdot\left(1-\dfrac{1}{3}\right)"
        r"\cdot\left(1-\dfrac{1}{4}\right)\cdot\ldots\cdot"
        r"\left(1-\dfrac{1}{100}\right)",
        r"\left(1-\dfrac{1}{5}\right)\cdot\left(1-\dfrac{1}{6}\right)"
        r"\cdot\left(1-\dfrac{1}{7}\right)\cdot\ldots\cdot"
        r"\left(1-\dfrac{1}{100}\right)",
        r"\left(1+\dfrac{2}{3}\right)\cdot\left(1+\dfrac{2}{4}\right)"
        r"\cdot\left(1+\dfrac{2}{5}\right)\cdot\ldots\cdot"
        r"\left(1+\dfrac{2}{58}\right)",
        r"\left(1+\dfrac{2}{5}\right)\cdot\left(1+\dfrac{2}{6}\right)"
        r"\cdot\left(1+\dfrac{2}{7}\right)\cdot\ldots\cdot"
        r"\left(1+\dfrac{2}{88}\right)",
        r"\left(1+\dfrac{2}{7}\right)\cdot\left(1+\dfrac{2}{8}\right)"
        r"\cdot\left(1+\dfrac{2}{9}\right)\cdot\ldots\cdot"
        r"\left(1+\dfrac{2}{54}\right)",
        r"\left(1-\dfrac{2}{9}\right)\cdot\left(1-\dfrac{2}{10}\right)"
        r"\cdot\left(1-\dfrac{2}{11}\right)\cdot\ldots\cdot"
        r"\left(1-\dfrac{2}{56}\right)",
        r"\left(1-\dfrac{2}{3}\right)\cdot\left(1-\dfrac{2}{4}\right)"
        r"\cdot\left(1-\dfrac{2}{5}\right)\cdot\ldots\cdot"
        r"\left(1-\dfrac{2}{100}\right)",
        r"\left(1-\dfrac{2}{6}\right)\cdot\left(1-\dfrac{2}{7}\right)"
        r"\cdot\left(1-\dfrac{2}{8}\right)\cdot\ldots\cdot"
        r"\left(1-\dfrac{2}{80}\right)",
    ]
    for i, t in enumerate(AMAL, start=61):
        a(_k(i, r"$%s$" % t))

    # -- 136-142. Kasrlar orasidagi kasrlar; eng kichik son. ---
    a(_k(136, r"$\dfrac{2}{3}$ va $\dfrac{3}{4}$ sonlari orasida "
              r"maxraji $48$ ga teng nechta oddiy kasr mavjud?"))
    a(_k(137, r"$\dfrac{3}{10}$ va $\dfrac{7}{20}$ sonlari orasida "
              r"maxraji $100$ ga teng nechta kasr mavjud?"))
    a(_k(138, r"$\dfrac{4}{5}$ va $\dfrac{7}{8}$ sonlari orasida va "
              r"maxraji $40$ ga teng barcha oddiy kasrlar yig'indisini "
              r"toping."))
    a(_k(139, r"$\dfrac{1}{2}$ va $\dfrac{7}{12}$ sonlari orasida "
              r"maxraji $96$ ga teng nechta qisqarmas kasr mavjud?"))
    a(_k(140, r"$\dfrac{2}{3}$ va $\dfrac{3}{4}$ sonlari orasida "
              r"maxraji $48$ ga teng barcha oddiy kasrlar yig'indisini "
              r"toping."))
    a(_k(141, r"$\dfrac{3}{8}$; $\dfrac{5}{9}$ va $\dfrac{5}{12}$ "
              r"sonlariga ko'paytirganda natijada butun son bo'ladigan "
              r"eng kichik natural sonni toping."))
    a(_k(142, r"$\dfrac{3}{4}$; $\dfrac{4}{5}$ va $\dfrac{7}{8}$ "
              r"sonlariga bo'lganda bo'linmada butun son bo'ladigan eng "
              r"kichik natural sonni toping."))

    # -- Iqtidorli o'quvchilar uchun (143-152). ----------------
    for i, (s, mx) in enumerate(((10, 7), (30, 13), (35, 11)), start=143):
        a(_k(i, r"$a;b;c$ natural sonlar uchun "
                r"$\dfrac{%d}{%d}=a+\dfrac{1}{b+\frac{1}{c}}$ tenglik "
                r"o'rinli bo'lsa, $100a+10b+c$ ifodaning qiymatini "
                r"toping." % (s, mx)))
    a(_k(146, r"$a=\dfrac{6}{7}$; $b=\dfrac{76}{77}$; "
              r"$c=\dfrac{776}{777}$ kasrlarni o'sish tartibida "
              r"yozing."))
    a(_k(147, r"$a=\dfrac{9}{8}$; $b=\dfrac{89}{88}$; "
              r"$c=\dfrac{889}{888}$ kasrlarni o'sish tartibida "
              r"yozing."))
    a(_k(148, r"Qiymati $\dfrac{2}{3}$ ga teng va surati $120$ dan "
              r"kichik nechta kasr mavjud?"))
    a(_k(149, r"$\dfrac{1}{2\cdot 3}+\dfrac{1}{3\cdot 4}+"
              r"\dfrac{1}{4\cdot 5}+\ldots+\dfrac{1}{14\cdot 15}$"))
    a(_k(150, r"$\dfrac{1}{2\cdot 5}+\dfrac{1}{5\cdot 8}+"
              r"\dfrac{1}{8\cdot 11}+\ldots+\dfrac{1}{197\cdot 200}$"))
    a(_k(151, r"$\dfrac{3}{4}+\dfrac{5}{1\cdot 7}+\dfrac{5}{7\cdot 13}+"
              r"\dfrac{5}{13\cdot 19}+\ldots+\dfrac{5}{91\cdot 97}$"))
    a(_k(152, r"$\dfrac{1\cdot 4+2}{2\cdot 5+2}\cdot"
              r"\dfrac{3\cdot 6+2}{4\cdot 7+2}\cdot"
              r"\dfrac{5\cdot 8+2}{6\cdot 9+2}\cdot\ldots\cdot"
              r"\dfrac{47\cdot 50+2}{48\cdot 51+2}$ ko'paytmaning "
              r"qiymatini toping."))
    return m


def _j(s: int, mx: int) -> str:
    """Javob kalitidagi kasr — kitobdagi ko'rinishda."""
    return r"$\tfrac{%d}{%d}$" % (s, mx)


def _ja(b: int, s: int, mx: int) -> str:
    return r"$%d\tfrac{%d}{%d}$" % (b, s, mx)


# Javob kaliti — kitobning 67--68-betidan AYNAN (o'zgartirilmagan).
KALIT = [
    _j(5, 12), _j(2, 5), _j(3, 4), _j(2, 5), _j(1, 12), _j(1, 12),
    _j(2, 3), _j(2, 15), _j(4, 15), _j(3, 5), _j(1, 4), _j(5, 7),
    _j(2, 3), _j(12, 13), _j(6, 7),
    _j(17, 8), _j(71, 12), _j(13, 10), _j(88, 7), _j(47, 11),
    _j(137, 46), _j(173, 25), _j(161, 18), _j(200, 101), _j(157, 11),
    _ja(4, 1, 10), _ja(6, 1, 8), _ja(4, 7, 12), _ja(8, 5, 9),
    _ja(7, 1, 17), _ja(10, 10, 19), _ja(5, 35, 41), _ja(30, 10, 33),
    _ja(22, 34, 53), _ja(9, 92, 101),
    r"$\tfrac{20}{24}$ va $\tfrac{21}{24}$",
    r"$\tfrac{9}{30}$ va $\tfrac{22}{30}$",
    r"$\tfrac{24}{70}$ va $\tfrac{25}{70}$",
    r"$\tfrac{93}{144}$ va $\tfrac{136}{144}$",
    r"$\tfrac{45}{99}$ va $\tfrac{77}{99}$",
    r"$\tfrac{64}{84}$ va $\tfrac{15}{84}$",
    r"$\tfrac{12}{195}$ va $\tfrac{110}{195}$",
    r"$\tfrac{40}{336}$ va $\tfrac{21}{336}$",
    r"$\tfrac{45}{480}$, $\tfrac{50}{480}$ va $\tfrac{28}{480}$",
    r"$\tfrac{25}{210}$, $\tfrac{18}{210}$ va $\tfrac{98}{210}$",
    "$a<b$", "$a<b$", "$a>b$", "$a<b$", "$a>b$",
    "$c<a<b$", "$c<a<b$", "$b<a<c$", "$b<c<a$", "$a<c<b$",
    "$a<c<b$", "$c<a<b$", "$b<a<c$", "$b<a<c$", "$c<b<a$",
    _j(1, 2), _j(11, 13), "2", _ja(5, 1, 3), _ja(5, 3, 10),
    _j(1, 5), _ja(1, 1, 15), _ja(2, 2, 3), _j(3, 4), _ja(4, 1, 3),
    _j(7, 45), _j(4, 9), "4", "3", "12",
    _j(7, 10), _j(9, 10), _ja(2, 1, 22), _ja(2, 2, 3), _j(9, 10),
    _ja(1, 5, 24), _j(17, 120), _j(17, 40), _ja(1, 1, 42),
    _ja(4, 47, 48), _ja(1, 7, 24), _ja(5, 29, 48), _ja(1, 71, 90),
    _ja(12, 43, 48), _ja(1, 11, 24),
    _ja(1, 3, 7), _ja(1, 5, 6), _ja(3, 3, 5), _ja(4, 5, 11),
    _ja(4, 5, 17),
    "14", _ja(2, 1, 2), _j(5, 12), _j(3, 56), _j(10, 21),
    _ja(2, 4, 5), _ja(2, 55, 84), _ja(6, 7, 12), _j(5, 6),
    _ja(1, 1, 60),
    "399", "428", _ja(5, 1, 2), _ja(3, 7, 10), "1",
    _j(1, 4), _ja(13, 9, 10), _ja(6, 2, 3), _ja(12, 1, 4), "1",
    _j(1, 2), _j(1, 5), _ja(5, 5, 8), _j(1, 6), _ja(5, 3, 7),
    _j(3, 4), _j(1, 36), _ja(1, 121, 148), _j(15, 574), _j(8, 11),
    "50", "20", _j(1, 100), _j(1, 25), "295",
    "267", "55", _j(1, 55), _j(1, 4950), _j(1, 316),
    "3", "4", _ja(1, 27, 40), "3", _ja(2, 1, 8), "72", "84",
    "123", "234", "352",
    "$a<b<c$", "$c<b<a$", "59",
    _j(13, 30), _j(33, 200), _ja(1, 223, 388), _j(1, 25),
]


BOSH = r"""%% ===============================================================
%%  IDC "1-KITOB" - 6-MAVZU
%%  "Oddiy kasrlar va ular ustida amallar" (57-68-betlar, 152 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg_bob6_asl.py
%%
%%  143--152-masalalar kitobda "Iqtidorli o'quvchilar uchun"
%%  sarlavhasi ostida turadi. Mavzuda chizma yo'q.
%%
%%  Kompilyatsiya:  xelatex IDC_alg_6-mavzu_asl.tex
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
              6.\ ODDIY KASRLAR VA ULAR USTIDA AMALLAR}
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
\begin{enumerate}[leftmargin=*,itemsep=1.2pt,topsep=0pt]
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
