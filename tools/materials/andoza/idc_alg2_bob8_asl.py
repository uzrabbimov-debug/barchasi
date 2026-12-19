# -*- coding: utf-8 -*-
"""IDC "2-kitob" 8-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Ratsional ko'rsatkichli daraja va uning xossalari",
103--117-bet.

Manba: `IDC 2.pdf` skani; PDF beti = kitob beti (surilish yo'q).
Ko'chirma KITOBDAGIDEK: shart o'zgartirilmaydi, son qo'shilmaydi.

CHIZMA YO'Q.

MANBA HOLATI. 130 masalaning 130 tasi ham skandan o'qildi va
kitobning 115--116-betidagi javob kaliti bilan hisoblab
tekshirildi (130/130 mos). Ikki o'rin mayda terilgan:

  * 9-masaladagi $y$ ning ko'rsatkichi 500 dpi da qayta o'qildi
    ($\\tfrac16$); kalit ($x$) ham shuni beradi.
  * 116-masaladagi ildiz ko'rsatkichi (4) skandan o'qildi;
    kalit ($2$) uni bir qiymatli tasdiqlaydi --- ifoda
    $\\sqrt[n]{16}$ ga teng, ya'ni $n=4$.

Ikkalasi ham matn SKANDAN o'qilgan, kalit faqat TASDIQ uchun
ishlatilgan holat --- `SOURCE_VERIFIED`.

    python tools/materials/andoza/idc_alg2_bob8_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC2_alg_8-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 8, 103, 117, 130
NOM = "Ratsional ko'rsatkichli daraja va uning xossalari"

IQTIDORLI = 124
MANBA_YOQ: tuple[int, ...] = ()

SARLAVHA: dict[int, str] = {
    1: "1-20. Soddalashtiring.",
    21: ("21-30. $x$ ning qanday qiymatlarida ifoda ma'noga ega "
         "bo'ladi?"),
    41: "41-80. Hisoblang:",
    81: "81-86. Sonlarni taqqoslang.",
    87: "87-90. Sonlarni o'sish tartibida yozing.",
    91: "91-100. Kasrning maxrajini irratsionallikdan qutqaring.",
    101: "101-115. Soddalashtiring.",
}


def r(n: int, ich: str) -> str:
    """n-darajali ildiz."""
    return r"\sqrt{%s}" % ich if n == 2 else r"\sqrt[%d]{%s}" % (n, ich)


def sodda_agar(shart: str, ifoda: str) -> str:
    return (r"Agar $%s$ bo'lsa, $%s$ ni soddalashtiring."
            % (shart, ifoda))


def hisobla(ifoda: str) -> str:
    return r"Hisoblang: $%s$" % ifoda


def hisobla_ni(ifoda: str) -> str:
    return r"$%s$ ni hisoblang." % ifoda


# ── 103--104-bet, 1--20: soddalashtiring ──────────────────────
MASALALAR: list[str] = [
    r"$\left(\dfrac{a^{2}b^{-3}}{a^{3}b^{-1}}\right)^{2}$",
    r"$\dfrac{\left(a^{2}b^{3}\right)^{-2}\left(ab^{-1}\right)^{3}}"
    r"{a^{-2}b^{3}}$",
    r"$\dfrac{xy^{2}\left(x^{-1}y^{3}\right)^{3}}{x^{4}y^{5}}$",
    r"$\dfrac{\left(xy^{4}\right)^{-2}"
    r"\left(x^{-3}y^{4}\right)^{-1}}"
    r"{\left(x^{3}y^{-1}\right)^{-2}}$",
    r"$\dfrac{\left(x^{3}y^{-1}\right)^{-3}x^{-1}y^{2}}"
    r"{(xy)^{3}x^{-3}}$",
    r"$a^{\frac{1}{3}}\cdot a^{\frac{1}{2}}:a^{\frac{5}{6}}$",
    r"$\dfrac{a^{-\frac{2}{5}}\cdot a^{\frac{6}{5}}"
    r":a^{\frac{2}{5}}}{a^{-\frac{8}{5}}}$",
    r"$\left(b\cdot\left(a^{\frac{1}{3}}b^{-\frac{5}{3}}\right)^{-3}"
    r"\cdot a^{-1}\right)^{\frac{1}{2}}$",
    r"$\left(x^{-\frac{1}{2}}\cdot y^{-\frac{1}{3}}\right)"
    r"^{\frac{1}{2}}\cdot\left(x^{\frac{5}{4}}\cdot "
    r"y^{\frac{1}{6}}\right)$",
    r"$\left(x^{\frac{1}{4}}\cdot y^{-\frac{3}{2}}\right)^{-2}"
    r"\cdot\left(x^{\frac{1}{2}}\cdot y^{-\frac{2}{3}}\right)^{3}$",
    r"$x\cdot x^{2}\cdot x\sqrt{x}$",
    r"$x\sqrt{x}\cdot" + r(3, "x") + "$",
    r"$x^{2}\cdot\left(\sqrt{x^{-1}}\right)^{6}$",
    "$" + r(3, "x" + r(4, "x")) + "$",
    "$x" + r(2, "x" + r(3, "x")) + "$",
    "$x^{2}" + r(3, "x" + r(4, "x" + r(2, "x"))) + "$",
    "$x" + r(4, "x" + r(3, "x^{2}" + r(2, "x"))) + "$",
    r"$\dfrac{x^{2}%s}{%s}$" % (r(3, "x" + r(5, "x^{2}")),
                                r(15, "x^{4}")),
    r"$\dfrac{x%s}{x%s}$" % (r(4, "x" + r(3, "x^{2}")),
                             r(6, "x" + r(5, "x"))),
    r"$\dfrac{%s}{%s}$" % (r(2, "x" + r(3, "x" + r(4, "x"))),
                           r(3, "x" + r(4, "x" + r(5, "x")))),
]

# ── 105-bet, 21--30: aniqlanish sohasi ────────────────────────
MASALALAR += [
    "$" + r(2, "x-2") + "$",
    "$" + r(2, "1+x") + "$",
    "$" + r(4, "x^{3}-8") + "$",
    "$" + r(3, "2x-2") + "$",
    "$" + r(6, "9-x^{2}") + "$",
    "$" + r(3, "x^{2}-16") + "$",
    "$" + r(4, r"\dfrac{x}{3-x}") + "$",
    "$" + r(6, r"\dfrac{2-x}{x+3}") + "$",
    "$" + r(3, r"\dfrac{x-2}{x^{2}-4}") + "$",
    "$" + r(3, "-x^{2}+3x-2") + "$",
]

# ── 105--106-bet, 31--40 ──────────────────────────────────────
MASALALAR += [
    sodda_agar("a>0", "%s-%s+%s" % (r(4, "a^{4}"), r(5, "a^{5}"),
                                    r(6, "a^{6}"))),
    sodda_agar("a<0", "%s-%s+%s" % (r(2, "a^{2}"), r(3, "a^{3}"),
                                    r(4, "a^{4}"))),
    sodda_agar("a<0", "%s+%s-%s" % (r(3, "a^{3}"), r(4, "a^{4}"),
                                    r(5, "a^{5}"))),
    sodda_agar("x<0<y", "%s+%s+%s" % (r(4, "(x-y)^{4}"),
                                      r(6, "x^{6}"), r(3, "y^{3}"))),
    sodda_agar("x<0<y<z", "%s+%s+%s" % (r(2, "(x-y)^{2}"),
                                        r(3, "(y-z)^{3}"),
                                        r(4, "(z-x)^{4}"))),
    sodda_agar("a<0<b", "%s+%s-%s-%s"
               % (r(3, "a^{3}"), r(2, "b^{2}"), r(2, "a^{2}"),
                  r(2, "a^{2}-2ab+b^{2}"))),
    sodda_agar("a<0<b", "%s+%s+%s"
               % (r(3, "-a^{3}"), r(5, "(-b)^{5}"),
                  r(4, "\\left(a^{2}-2ab+b^{2}\\right)^{2}"))),
    hisobla("%s+%s+%s"
            % (r(3, r"\left(2-\sqrt{5}\right)^{3}"),
               r(4, r"\left(3-\sqrt{5}\right)^{4}"),
               r(2, r"\left(2-\sqrt{5}\right)^{2}"))),
    hisobla("%s+%s+%s"
            % (r(5, r"\left(\sqrt{7}-3\right)^{5}"),
               r(2, r"\left(2-\sqrt{7}\right)^{2}"),
               r(4, r"\left(\sqrt{7}-1\right)^{4}"))),
    hisobla("%s+%s-%s"
            % (r(4, r"\left(2\sqrt{3}-3\sqrt{2}\right)^{4}"),
               r(3, r"\left(3\sqrt{3}-2\sqrt{2}\right)^{3}"),
               r(4, r"\left(-\sqrt{3}-\sqrt{2}\right)^{4}"))),
]

# ── 106--110-bet, 41--80: hisoblang ───────────────────────────
MASALALAR += [
    r"$8^{\frac{4}{3}}+16^{\frac{5}{4}}$",
    r"$16^{\frac{1}{2}}+8^{\frac{1}{3}}$",
    r"$27^{\frac{2}{3}}-16^{\frac{3}{4}}$",
    r"$81^{\frac{3}{4}}+27^{\frac{1}{3}}$",
    r"$125^{\frac{2}{3}}-343^{\frac{1}{3}}$",
    r"$2^{3}\cdot 4^{2}$",
    r"$2^{-2}\cdot 8^{2}$",
    r"$3^{-1}\cdot 9^{2}$",
    r"$5^{4}\cdot 25^{-2}$",
    r"$\left(5^{-1}\right)^{3}:25^{-2}$",
    "$%s-0{,}5%s$" % (r(3, r"27\cdot 8"), r(5, "32")),
    "$3\\cdot%s+%s$" % (r(3, "-27"), r(3, r"10\cdot 100")),
    "$%s-%s$" % (r(2, r(3, "64")), r(3, r(2, "64"))),
    "$%s-%s$" % (r(3, r(4, "96")), r(4, r(3, "96"))),
    "$%s-%s$" % (r(3, "-2^{3}"), r(3, "(-2)^{3}")),
    r"$27^{\frac{2}{3}}-\left(\dfrac{1}{16}\right)^{-0{,}5}$",
    r"$%s\cdot%s-\dfrac{%s\cdot%s}{5^{-1}}$"
    % (r(3, "48"), r(3, r"1\dfrac{1}{3}"), r(3, "5"), r(3, "25")),
    r"$2\cdot%s\cdot%s\cdot%s-\dfrac{%s-%s}{%s}$"
    % (r(3, "10"), r(3, "2{,}5"), r(3, r"\dfrac{8}{25}"),
       r(3, "27"), r(3, "8"), r(3, "64")),
    r"$%s\cdot%s\cdot%s\cdot%s-\dfrac{%s}{%s}$"
    % (r(2, "3"), r(3, "-3"), r(2, "27"), r(3, "9"),
       r(5, "2"), r(5, "-64")),
    r"$%s\cdot%s\cdot%s\cdot%s+\dfrac{%s}{%s}$"
    % (r(3, "-5"), r(2, "8"), r(3, "25"), r(2, "32"),
       r(5, "-729"), r(5, "3")),
    r"$\dfrac{%s+%s}{%s+%s}$" % (r(2, "40"), r(2, "90"),
                                 r(2, "160"), r(2, "360")),
    r"$\dfrac{%s+%s}{%s}$" % (r(3, "48"), r(3, "162"), r(3, "750")),
    r"$\dfrac{%s+%s}{%s}$" % (r(4, "32"), r(4, "162"), r(4, "1250")),
    r"$\dfrac{%s+%s}{%s}$" % (r(3, "54"), r(3, "16"), r(3, "250")),
    r"$\dfrac{%s+%s+%s}{%s}$" % (r(3, "81"), r(3, "24"), r(3, "3"),
                                 r(3, "192")),
    r"$\dfrac{%s\cdot%s}{%s}$" % (r(3, "36"), r(3, "96"), r(3, "16")),
    r"$\dfrac{%s\cdot%s}{%s}$" % (r(3, "63"), r(3, "72"), r(3, "21")),
    r"$\dfrac{%s\cdot%s}{%s\cdot%s}$" % (r(4, "52"), r(4, "48"),
                                         r(4, "26"), r(4, "6")),
    r"$\dfrac{%s\cdot%s\cdot%s}{%s\cdot%s\cdot%s}$"
    % (r(4, "125"), r(4, "20"), r(2, "2"),
       r(6, "2"), r(3, "2"), r(2, "2")),
    r"$\dfrac{%s\cdot%s\cdot%s}{%s\cdot%s\cdot%s}$"
    % (r(6, "12"), r(3, "12"), r(2, "12"),
       r(4, "24"), r(4, "6"), r(2, "3")),
    r"$%s\cdot%s$" % (r(3, r"2-\sqrt{5}"), r(3, r"2+\sqrt{5}")),
    r"$%s\cdot%s$" % (r(4, r"6+\sqrt{11}"), r(4, r"6-\sqrt{11}")),
    r"$%s\cdot%s$" % (r(5, r"\sqrt{43}+\sqrt{11}"),
                      r(5, r"\sqrt{43}-\sqrt{11}")),
    r"$%s\cdot%s$" % (r(3, r"4\sqrt{2}-\sqrt{5}"),
                      r(3, r"4\sqrt{2}+\sqrt{5}")),
    r"$%s\cdot%s$" % (r(4, r"5\sqrt{2}+\sqrt{34}"),
                      r(4, r"5\sqrt{2}-\sqrt{34}")),
    r"$%s\cdot%s$" % (r(2, r"2-\sqrt{3}"), r(4, r"7+4\sqrt{3}")),
    r"$%s\cdot%s$" % (r(3, r"\sqrt{3}+\sqrt{2}"),
                      r(6, r"5-2\sqrt{6}")),
    r"$%s\cdot%s$" % (r(4, r"\sqrt{2}+1"), r(8, r"3-2\sqrt{2}")),
    r"$\dfrac{%s}{%s}$" % (r(6, r"19+8\sqrt{3}"),
                           r(3, r"4+\sqrt{3}")),
    r"$\dfrac{%s}{%s}$" % (r(2, r"\sqrt{5}-2"),
                           r(4, r"9-4\sqrt{5}")),
]

# ── 110--111-bet, 81--90: taqqoslash / tartiblash ─────────────
MASALALAR += [
    r"$%s$ va $%s$" % (r(4, "26"), r(2, "5")),
    r"$%s$ va $%s$" % (r(4, "4"), r(3, "3")),
    r"$-%s$ va $-%s$" % (r(10, "10"), r(4, r(5, "99"))),
    r"$%s$ va $%s$" % (r(4, "3"), r(8, r(2, "72"))),
    r"$%s$ va $%s$" % (r(2, "2" + r(3, "3")), r(3, "5")),
    r"$-%s$ va $-%s$" % (r(2, "2" + r(3, "6")), r(3, "5" + r(2, "2"))),
    r"$%s$; $%s$; va $%s$" % (r(2, "2"), r(3, "3"), r(4, "4")),
    r"$%s$; $%s$ va $%s$" % (r(2, "3"), r(4, "4"), r(6, "18")),
    r"$%s$; $%s$ va $%s$" % (r(5, "3"), r(3, "2"), r(15, "30")),
    r"$%s$; $%s$ va $%s$" % (r(5, "4"), r(6, "3" + r(5, "3")),
                             r(10, "25")),
]

# ── 111--112-bet, 91--100: maxrajni irratsionallikdan qutqarish
MASALALAR += [
    r"$\dfrac{3}{\sqrt{2}}$",
    r"$\dfrac{1}{\sqrt{7}}$",
    r"$\dfrac{5}{%s}$" % r(3, "4"),
    r"$\dfrac{2}{%s}$" % r(5, "-49"),
    r"$\dfrac{1}{%s-%s}$" % (r(3, "3"), r(3, "2")),
    r"$\dfrac{29}{3+%s}$" % r(3, "2"),
    r"$\dfrac{1}{\sqrt{3}+%s}$" % r(4, "2"),
    r"$\dfrac{1}{%s-\sqrt{2}}$" % r(4, "3"),
    r"$\dfrac{2}{%s-%s}$" % (r(4, "2"), r(4, "3")),
    r"$\dfrac{3}{%s+%s}$" % (r(3, "3"), r(3, "2")),
]

# ── 112--113-bet, 101--115: soddalashtiring ───────────────────
MASALALAR += [
    r"$\dfrac{x-y}{3\sqrt{x}-3\sqrt{y}}$",
    r"$\dfrac{a-a^{0{,}5}b^{0{,}5}}{a^{0{,}5}+2b^{0{,}5}}"
    r"\cdot\dfrac{a-4b}{a-b}$",
    r"$\dfrac{a-b}{%s-%s}$" % (r(4, "a"), r(4, "b")),
    r"$\dfrac{\sqrt{x}-\sqrt{y}}{\sqrt{x}+2%s+\sqrt{y}}"
    r"$" % r(4, "xy"),
    r"$\dfrac{x^{\frac{4}{3}}-x^{\frac{1}{3}}}"
    r"{x+x^{\frac{2}{3}}+x^{\frac{1}{3}}}$",
    r"$\dfrac{%s-%s}{xy}\cdot\dfrac{%s}{%s+%s}$"
    % (r(3, "x^{2}"), r(3, "y^{2}"), r(3, "xy"),
       r(3, "xy"), r(3, "x^{2}")),
    r"$\dfrac{a^{\frac{3}{4}}-4a^{\frac{1}{4}}}"
    r"{a^{\frac{1}{2}}-4a^{\frac{1}{4}}+4}"
    r"\cdot\dfrac{a^{\frac{1}{2}}-2a^{\frac{1}{4}}}"
    r"{a^{\frac{1}{4}}+2}$",
    r"$\dfrac{%s-%s}{%s+%s}+\dfrac{a+b}{%s-%s+%s}$"
    % (r(3, "a^{2}"), r(3, "b^{2}"), r(3, "a"), r(3, "b"),
       r(3, "a^{2}"), r(3, "ab"), r(3, "b^{2}")),
    r"$\dfrac{8a-27b}{4%s-9%s}:\dfrac{4%s+6%s+9%s}"
    r"{\left(2%s+3%s\right)^{2}}$"
    % (r(3, "a^{2}"), r(3, "b^{2}"), r(3, "a^{2}"), r(3, "ab"),
       r(3, "b^{2}"), r(3, "a"), r(3, "b")),
    r"$\dfrac{%s}{\sqrt{x}-\sqrt{y}}+\dfrac{1}{%s+%s}$"
    % (r(4, "y"), r(4, "x"), r(4, "y")),
    r"$\dfrac{2}{%s-1}-\dfrac{3%s}{\sqrt{x}-1}+\dfrac{1}{%s+1}$"
    % (r(4, "x"), r(4, "x"), r(4, "x")),
    r"$\dfrac{x+y}{%s-%s+%s}-\dfrac{%s-%s}{%s+%s}$"
    % (r(3, "x^{2}"), r(3, "xy"), r(3, "y^{2}"),
       r(3, "x^{2}"), r(3, "y^{2}"), r(3, "x"), r(3, "y")),
    r"$\dfrac{8x^{\frac{3}{4}}-1}"
    r"{4x^{\frac{1}{2}}+2x^{\frac{1}{4}}+1}"
    r"-\dfrac{9x^{\frac{1}{2}}-1}{3x^{\frac{1}{4}}-1}$",
    r"$\dfrac{a^{-\frac{1}{2}}-b^{-\frac{1}{2}}}"
    r"{a^{-\frac{1}{4}}-b^{-\frac{1}{4}}}$",
    r"$\left(m-\dfrac{1+m^{2}}{m+1}\right):"
    r"\dfrac{%s+%s+1}{%s-%s+1}$"
    % (r(3, "m^{2}"), r(3, "m"), r(3, "m^{2}"), r(3, "m")),
]

# ── 114-bet, 116--123 ─────────────────────────────────────────
MASALALAR += [
    r"$\left(%s+\dfrac{1}{%s}\right):"
    r"\left(%s+\dfrac{1}{%s}\right)$ ni hisoblang."
    % (r(4, "32"), r(4, "2"), r(4, "2"), r(4, "32")),
    hisobla_ni(r(8, r"\dfrac{3^{200}-3^{192}+3^{184}}"
                    r"{3^{208}-3^{200}+3^{192}}")),
    hisobla_ni(r(7, "2^{12}+4^{6}+16^{3}+64^{2}")),
    hisobla_ni(r(5, "3^{24}+9^{12}+27^{8}")),
    hisobla_ni(r(4, r"97\cdot 103+9")),
    hisobla_ni(r(4, r"220\cdot 230+25")),
    hisobla_ni(r(3, r"99\cdot 10101+1")),
    hisobla_ni(r(3, r"61\cdot 3541-1")),
]

# ── 114--115-bet, 124--130: iqtidorli o'quvchilar uchun ───────
MASALALAR += [
    r"$\dfrac{1}{%s+1}\cdot\dfrac{3}{%s+1}\cdot"
    r"\dfrac{5}{%s+1}\cdot\dfrac{7}{\sqrt{a}+1}=%s-1$ bo'lsa, "
    r"$a$ ni toping."
    % (r(16, "a"), r(8, "a"), r(4, "a"), r(16, "a")),
    r"$\left(%s-1\right)\left(%s+1\right)\left(%s+1\right)"
    r"=\dfrac{a}{\sqrt{3}+1}$ bo'lsa, $a$ ni toping."
    % (r(8, "3"), r(8, "3"), r(4, "3")),
    r"$%s=x$ bo'lsa, $x^{3}$ ning qiymatini hisoblang."
    % r(4, r"64" + r(4, "64" + r(4, r"64\ldots"))),
    r"$%s=x$ bo'lsa, $x^{3}$ ning qiymatini toping."
    % r(7, r"25" + r(7, "25" + r(7, r"25\ldots"))),
    r"$%s=x$ bo'lsa, $x^{11}$ ning qiymatini toping."
    % r(4, "5" + r(3, "4" + r(4, "5" + r(3, r"4\ldots")))),
    r"$y=x^{2}-2+%s$ bo'lsa, $y$ ning haqiqiy qiymatini toping."
    % r(4, "-x^{2}+6x-9"),
    r"$y=\dfrac{20}{x}+%s$ bo'lsa, $y$ ning haqiqiy qiymatini "
    r"toping." % r(6, "-x^{2}+4x-4"),
]


def masalalar() -> list[tuple[int, str]]:
    return list(enumerate(MASALALAR, 1))


# Kitobning 115--116-betidagi javoblar bo'limi (130/130).
KALIT = [
    r"$a^{-2}b^{-4}$", r"$a\cdot b^{-12}$", r"$x^{-6}y^{6}$",
    r"$x^{7}y^{-14}$", r"$x^{-10}y^{2}$", r"$1$", r"$a^{2}$",
    r"$a^{-1}b^{3}$", r"$x$", r"$xy$",
    r"$x^{\frac{9}{2}}$", r"$x^{\frac{11}{6}}$", r"$x^{-1}$",
    r"$x^{\frac{5}{12}}$", r"$x^{\frac{5}{3}}$",
    r"$x^{\frac{59}{24}}$", r"$x^{\frac{35}{24}}$",
    r"$x^{\frac{11}{5}}$", r"$x^{\frac{13}{60}}$",
    r"$x^{\frac{11}{40}}$",
    r"$[2;\infty)$", r"$[-1;\infty)$", r"$[2;\infty)$",
    r"$\mathbf{R}$", r"$[-3;3]$", r"$\mathbf{R}$", r"$[0;3)$",
    r"$(-3;2]$", r"$(-\infty;-2)\cup(-2;2)\cup(2;\infty)$",
    r"$\mathbf{R}$",
    r"$a$", r"$-3a$", r"$-a$", r"$2(y-x)$", r"$2(y-x)$",
    r"$3a$", r"$-2a$", r"$3-\sqrt{5}$", r"$3\sqrt{7}-6$", r"$0$",
    r"$48$", r"$6$", r"$1$", r"$30$", r"$18$", r"$128$", r"$16$",
    r"$27$", r"$1$", r"$5$", r"$5$", r"$1$", r"$0$", r"$0$",
    r"$0$", r"$5$", r"$-21$", r"$\tfrac{15}{4}$",
    r"$-\tfrac{53}{2}$", r"$-83$",
    r"$\tfrac{1}{2}$", r"$1$", r"$1$", r"$1$", r"$1{,}5$",
    r"$6$", r"$6$", r"$2$", r"$5$", r"$2$",
    r"$-1$", r"$\sqrt{5}$", r"$2$", r"$3$", r"$2$", r"$1$",
    r"$1$", r"$1$", r"$1$", r"$1$",
    r"$>$", r"$<$", r"$<$", r"$>$", r"$<$", r"$>$",
    r"$\sqrt{2}=\sqrt[4]{4}<\sqrt[3]{3}$",
    r"$\sqrt[3]{4}<\sqrt[6]{18}<\sqrt{3}$",
    r"$\sqrt[5]{3}<\sqrt[15]{30}<\sqrt[3]{2}$",
    r"$\sqrt[6]{3\sqrt[5]{3}}<\sqrt[5]{4}<\sqrt[10]{25}$",
    r"$\dfrac{3\sqrt{2}}{2}$", r"$\dfrac{\sqrt{7}}{7}$",
    r"$\dfrac{5\sqrt[3]{2}}{2}$",
    r"$-\dfrac{2\sqrt[5]{343}}{7}$",
    r"$\sqrt[3]{9}+\sqrt[3]{6}+\sqrt[3]{4}$",
    r"$9-3\sqrt[3]{2}+\sqrt[3]{4}$",
    r"$\dfrac{\left(3+\sqrt{2}\right)"
    r"\left(\sqrt{3}-\sqrt[4]{2}\right)}{7}$",
    r"$-\left(\sqrt{2}+\sqrt[4]{3}\right)\left(2+\sqrt{3}\right)$",
    r"$-2\left(\sqrt[4]{2}+\sqrt[4]{3}\right)"
    r"\left(\sqrt{2}+\sqrt{3}\right)$",
    r"$\dfrac{3\left(\sqrt[3]{9}-\sqrt[3]{6}+\sqrt[3]{4}\right)}{5}$",
    r"$\dfrac{\sqrt{x}+\sqrt{y}}{3}$",
    r"$\dfrac{a-2\sqrt{ab}}{\sqrt{a}+\sqrt{b}}$",
    r"$\left(\sqrt{a}+\sqrt{b}\right)"
    r"\left(\sqrt[4]{a}+\sqrt[4]{b}\right)$",
    r"$\dfrac{\sqrt[4]{x}-\sqrt[4]{y}}{\sqrt[4]{x}+\sqrt[4]{y}}$",
    r"$\sqrt[3]{x}-1$",
    r"$\dfrac{\sqrt[3]{x}-\sqrt[3]{y}}{x\sqrt[3]{y^{2}}}$",
    r"$\sqrt{a}$", r"$2\sqrt[3]{a}$",
    r"$2\sqrt[3]{a}+3\sqrt[3]{b}$",
    r"$\dfrac{\sqrt[4]{x}}{\sqrt{x}-\sqrt{y}}$",
    r"$\dfrac{1}{\sqrt{x}-1}$", r"$2\sqrt[3]{y}$",
    r"$-\sqrt[4]{x}-2$",
    r"$\dfrac{\sqrt[4]{a}+\sqrt[4]{b}}{\sqrt[4]{ab}}$",
    r"$\dfrac{\sqrt[3]{m}-1}{\sqrt[3]{m}+1}$",
    r"$2$", r"$\tfrac{1}{3}$", r"$4$", r"$243$", r"$10$",
    r"$15$", r"$100$", r"$60$",
    r"$106$", r"$2$", r"$64$", r"$5$", r"$500$",
    r"$y=7$", r"$y=10$",
]

KICHIK: dict[int, str] = {n: r"\small" for n in (
    2, 4, 5, 7, 8, 9, 10, 18, 19, 20,
    34, 35, 36, 37, 38, 39, 40,
    57, 58, 59, 60, 69, 70,
    102, 104, 106, 107, 108, 109, 111, 112, 113, 115,
    116, 117, 124, 125, 126, 127, 128, 129, 130)}

BOSH = r"""%% ===============================================================
%%  IDC "2-KITOB" - 8-MAVZU
%%  "Ratsional ko'rsatkichli daraja va uning xossalari"
%%  (103-117-betlar, 130 masala, chizmasiz)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg2_bob8_asl.py
%%
%%  124--130-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.
%%
%%  Kompilyatsiya:  xelatex IDC2_alg_8-mavzu_asl.tex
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
\fancyhead[L]{\color{brand}\naz\footnotesize
  8.\ RATSIONAL KO'RSATKICHLI DARAJA}
\fancyfoot[C]{\color{kul}\naz\footnotesize\thepage}

\newcommand{\masala}[1]{%
  \needspace{4\baselineskip}%
  \par\vspace{1.6mm}\noindent
  {\color{brand}\naz\footnotesize\textbf{#1.}}\ \ignorespaces}

\newcommand{\guruh}[1]{%
  \par\vspace{3mm}\noindent
  {\color{brand}\naz\small\textbf{#1}}\par\vspace{0.5mm}}

\newcommand{\chizma}[1]{\par\vspace{1.4mm}\centerline{%
  \raisebox{0pt}{#1}}\par\vspace{1.0mm}}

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
    if [x[0] for x in m] != list(range(1, JAMI + 1)):
        raise SystemExit("XATO: masala tartibi uzilgan.")
    if len(KALIT) != JAMI:
        raise SystemExit("XATO: kalitda %d ta javob (kerak %d)"
                         % (len(KALIT), JAMI))

    tana = [BOSH]
    for no, matn in m:
        if no in KICHIK:
            matn = "{%s %s}" % (KICHIK[no], matn)
        if no == IQTIDORLI:
            tana.append("\n\\vspace{2mm}\\par\\noindent"
                        "{\\color{brand}\\naz\\small\\textbf{Iqtidorli "
                        "o'quvchilar uchun}}\\par\n")
        if no in SARLAVHA:
            tana.append("\n\\guruh{%s}\n" % SARLAVHA[no])
        tana.append("\n\\masala{%d} %s\n" % (no, matn))
    tana.append(OXIR % "\n".join("\\item %s" % j for j in KALIT))

    CHIQISH.parent.mkdir(parents=True, exist_ok=True)
    CHIQISH.write_text("".join(tana), encoding="utf-8")
    chizmali = sum(1 for _, t in m if "tikzpicture" in t)
    print("Yozildi: %s" % CHIQISH.relative_to(ILDIZ))
    print("  masala: %d" % len(m))
    print("  chizmali: %d" % chizmali)
    print("  javob kaliti: %d ta" % len(KALIT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
