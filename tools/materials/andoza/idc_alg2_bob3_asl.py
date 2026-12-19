# -*- coding: utf-8 -*-
"""IDC "2-kitob" 3-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Kvadrat funksiya", 34--48-bet.

Manba: `IDC 2.pdf` skani; PDF beti = kitob beti (surilish yo'q).
Ko'chirma KITOBDAGIDEK: shart o'zgartirilmaydi, son qo'shilmaydi.

CHIZMA. Mavzuda to'rt xil chizma bor va TO'RTALASI HAM kitobda bor,
ya'ni to'qilmaydi:

  * 1--10   -- bo'sh koordinata to'ri (o'quvchi grafikni o'zi
               chizadi); kitobda har masalaning yonida ALOHIDA to'r
               turadi, shuning uchun har biriga nusxasi qo'yiladi;
  * 61--70  -- to'r ustiga CHIZILGAN parabola; o'q chegaralari va
               parabola kesishish nuqtalari skandan o'qildi, keyin
               kitob kalitidagi tenglama bilan tasdiqlandi;
  * 71--76  -- raqamsiz sxematik parabola (savol shartining O'ZI
               shu chizma); shakl skandan olindi;
  * 77--80  -- bo'sh o'qlar (o'quvchi eskiz chizadi).

    python tools/materials/andoza/idc_alg2_bob3_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC2_alg_3-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 3, 34, 48, 110
NOM = "Kvadrat funksiya"

SARLAVHA: dict[int, str] = {}
MANBA_YOQ: tuple[int, ...] = ()


# ────────────────────────── chizma yordamchilari ──────────────

def chizma(ichi: str) -> str:
    return r"\chizma{" + ichi + "}"


def _setka(x0: int, x1: int, y0: int, y1: int, ichki: str = "") -> str:
    """Kitobdagi kabi katakli koordinata tekisligi."""
    xl = "\n".join(
        r"  \node[anchor=north,font=\tiny] at (%d,-0.15) {$%d$};" % (i, i)
        for i in range(x0, x1 + 1))
    yl = "\n".join(
        r"  \node[anchor=east,font=\tiny] at (-0.15,%d) {$%d$};" % (j, j)
        for j in range(y0, y1 + 1) if j)
    ich = ""
    if ichki:
        ich = ("  \\begin{scope}\n"
               "    \\clip (%.1f,%.1f) rectangle (%.1f,%.1f);\n"
               "%s\n  \\end{scope}\n"
               % (x0 - 0.5, y0 - 0.5, x1 + 0.5, y1 + 0.5, ichki))
    return (r"\begin{tikzpicture}[x=3.7mm,y=3.7mm,line width=0.35pt]"
            "\n"
            r"  \draw[black!30,line width=0.2pt] (%.1f,%.1f) grid (%.1f,%.1f);"
            % (x0 - 0.5, y0 - 0.5, x1 + 0.5, y1 + 0.5) + "\n"
            + r"  \draw[->] (%.1f,0) -- (%.1f,0);" % (x0 - 0.6, x1 + 1.1)
            + "\n"
            + r"  \draw[->] (0,%.1f) -- (0,%.1f);" % (y0 - 0.6, y1 + 1.1)
            + "\n" + xl + "\n" + yl + "\n" + ich
            + r"\end{tikzpicture}")


def _egri(a: float, b: float, c: float) -> str:
    """`y = ax^2+bx+c` parabolasi (clip ichida chiziladi)."""
    return (r"    \draw[line width=0.65pt,smooth,samples=160,"
            r"domain=-14:14] plot (\x,{%s*\x*\x+%s*\x+%s});"
            % (a, b, c))


def parabola(a: float, b: float, c: float,
             x0: int, x1: int, y0: int, y1: int) -> str:
    return chizma(_setka(x0, x1, y0, y1, _egri(a, b, c)))


def _eskiz(ichki: str = "") -> str:
    """Raqamsiz o'qlar; ixtiyoriy sxematik parabola."""
    ich = ""
    if ichki:
        ich = ("  \\begin{scope}\n"
               "    \\clip (-3.3,-2.5) rectangle (3.4,2.9);\n"
               "%s\n  \\end{scope}\n" % ichki)
    return (r"\begin{tikzpicture}[x=5.4mm,y=5.4mm,line width=0.4pt]"
            "\n"
            r"  \draw[->] (-3.3,0) -- (3.7,0) node[anchor=west]{$x$};"
            "\n"
            r"  \draw[->] (0,-2.5) -- (0,3.2) node[anchor=south]{$y$};"
            "\n" + ich + r"\end{tikzpicture}")


def sxema(a: float, b: float, c: float) -> str:
    return chizma(_eskiz(_egri(a, b, c)))


BOSH_OQ = chizma(_eskiz())          # 77--80: bo'sh o'qlar
KOORD = chizma(_setka(-5, 4, -4, 4))   # 1--10: bo'sh to'r


MASALALAR: list[str] = []

# ── 34--35-bet, 1--10 (bo'sh to'r bilan) ──────────────────────
SARLAVHA[1] = "1-10. Funksiyaning grafigini yasang."
for _f in (r"y=x^{2}", r"y=x^{2}+1", r"y=x^{2}-4", r"y=(x-2)^{2}",
           r"y=x^{2}-4x+5", r"y=x^{2}-2x", r"y=-x^{2}",
           r"y=-x^{2}-6x-7", r"y=-x^{2}+8x-15",
           r"y=-x^{2}+2x+3"):
    MASALALAR.append(r"$%s$" % _f + KOORD)

# ── 35--36-bet, 11--16 ────────────────────────────────────────
SARLAVHA[11] = ("11-16. Funksiyaning $OX$ o'qi bilan kesishish "
                "nuqtalarini toping.")
MASALALAR += [
    r"$y=x^{2}-7x+6$",
    r"$y=x^{2}-2x-15$",
    r"$y=x^{2}-x$",
    r"$y=-x^{2}-6x-8$",
    r"$y=-x^{2}+8x-7$",
    r"$y=-x^{2}+4x+21$",
]

# ── 36-bet, 17--20 ────────────────────────────────────────────
SARLAVHA[17] = ("17-20. Funksiyaning $OY$ o'qi bilan kesishish "
                "nuqtalarini toping.")
MASALALAR += [
    r"$y=x^{2}-4x$",
    r"$y=x^{2}-2x-15$",
    r"$y=9-x^{2}$",
    r"$y=-x^{2}-x+6$",
]

# ── 36--37-bet, 21--30 ────────────────────────────────────────
SARLAVHA[21] = "21-30. Parabola uchining koordinatalarini toping."
MASALALAR += [
    r"$y=x^{2}-1$",
    r"$y=5-x^{2}$",
    r"$y=x^{2}-2x+7$",
    r"$y=x^{2}+4x-11$",
    r"$y=x^{2}+2x+11$",
    r"$y=-x^{2}+4x+35$",
    r"$y=-x^{2}-4x+1$",
    r"$y=-x^{2}-8x+1$",
    r"$y=-3x^{2}-6x-7$",
    r"$y=-2x^{2}-8x-11$",
]

# ── 37-bet, 31--40 ────────────────────────────────────────────
SARLAVHA[31] = "31-35. Parabolaning simmetriya o'qi tenglamasini tuzing."
_SIM = (r"$a$ ning qanday qiymatida $x=%s$ to'g'ri chiziq "
        r"$y=%s$ parabolaning simmetriya o'qi bo'ladi?")
MASALALAR += [
    r"$y=x^{2}$",
    r"$y=x^{2}-2x-19$",
    r"$y=x^{2}-3x+1$",
    r"$y=-x^{2}+4x-6$",
    r"$y=-3x^{2}+3x+20$",
    _SIM % ("4", r"x^{2}+ax-5"),
    _SIM % ("-2", r"3x^{2}-ax+3"),
    _SIM % ("0", r"-2x^{2}+ax-4"),
    _SIM % ("2", r"ax^{2}+3x-7"),
    _SIM % ("-1", r"ax^{2}+5x+6"),
]

# ── 37--38-bet, 41--50 ────────────────────────────────────────
SARLAVHA[41] = ("41-50. Funksiyaning kesishish nuqtalari "
                "koordinatalarini toping.")
_KES = r"$y=%s$ va $y=%s$"
MASALALAR += [
    _KES % (r"x", r"-x^{2}+4x-2"),
    _KES % (r"2x-1", r"x^{2}+4x-9"),
    _KES % (r"x+12", r"-x^{2}+5x+9"),
    _KES % (r"3x-5", r"x^{2}+4x-25"),
    _KES % (r"14x-7", r"-x^{2}+18x-11"),
    _KES % (r"x^{2}+3x-2", r"x^{2}+5x-4"),
    _KES % (r"x^{2}+x+4", r"-x^{2}-6x-1"),
    _KES % (r"2x^{2}-6x+3", r"x^{2}-x-1"),
    _KES % (r"2x^{2}+3x-1", r"x^{2}+4x-1"),
    _KES % (r"x^{2}+3x-3", r"-x^{2}-x+3"),
]

# ── 38--40-bet, 51--60 ────────────────────────────────────────
SARLAVHA[51] = ("51-57. Berilgan nuqtalardan o'tuvchi parabola "
                "tenglamasini tuzing.")
SARLAVHA[58] = ("58-60. Uchi $A$ nuqtada bo'lgan va $B$ nuqtadan "
                "o'tuvchi parabola tenglamasini tuzing.")
MASALALAR += [
    r"$(2;-4)$, $(-1;\,-4)$ va $(1;-6)$;",
    r"$(1;3)$, $(3;-5)$ va $(2;0)$;",
    r"$(1;2)$, $(0;3)$ va $(2;9)$;",
    r"$(-1;-3)$, $(2;6)$ va $(1;1)$;",
    r"$(2;0)$, $(3;0)$ va $(1;4)$;",
    r"$(-1;0)$, $(3;0)$ va $(1;4)$;",
    r"$(0;20)$, $(4;0)$ va $(5;0)$;",
    r"$A=(2;-1)$, $B=(0;3)$;",
    r"$A=(1;4)$, $B=(0;6)$;",
    r"$A=(3;2)$, $B=(1;-2)$;",
]

# ── 40--42-bet, 61--70 (chizilgan parabolalar) ────────────────
SARLAVHA[61] = ("61-70. Berilgan chizmalarga ko'ra kvadrat "
                "funksiyalarning tenglamasini tuzing.")
MASALALAR += [
    parabola(1, 2, -3, -4, 3, -4, 2),
    parabola(1, -3, -4, -2, 5, -6, 2),
    parabola(1, 2, 0, -4, 1, -1, 3),
    parabola(-1, 3, -2, -1, 5, -4, 1),
    parabola(-2, 0, 2, -2, 2, -2, 2),
    parabola(1, 3, 1, -4, 1, -2, 2),
    parabola(1, 2, -4, -4, 2, -5, 1),
    parabola(1, 2, 2, -4, 2, -1, 6),
    parabola(-1, -2, 2, -3, 2, -2, 3),
    parabola(-1, -3, -3, -4, 1, -5, 0),
]

# ── 42--43-bet, 71--76 (raqamsiz sxema) ───────────────────────
SARLAVHA[71] = ("71-76. Chizmada $y=ax^{2}+bx+c$ funksiya grafigi "
                "tasvirlangan. Grafikdan foydalanib $a$; $b$; $c$; "
                "$x_{0}$; $y_{0}$ va $D=b^{2}-4ac$ larning "
                "ishoralarini aniqlang (bunda $(x_{0};y_{0})-$"
                "parabola uchining koordinatalari).")
MASALALAR += [
    sxema(1, 1.6, -0.96),
    sxema(-1, -1.2, 1.44),
    sxema(1, 1.6, 0.64),
    sxema(-1, 0.8, -0.66),
    sxema(1, -2.4, 0.84),
    sxema(-1, 2.4, -0.84),
]

# ── 43--44-bet, 77--80 (bo'sh o'qlar) ─────────────────────────
SARLAVHA[77] = ("77-80. Berilgan shartlar asosida $y=ax^{2}+bx+c$ "
                "kvadrat funksiya grafigi eskizini yasang. Bunda "
                "$D=b^{2}-4ac$ va $(x_{0};y_{0})$ parabola uchining "
                "koordinatalari.")
MASALALAR += [
    r"$a>0$, $x_{0}<0$, $y_{0}<0$, $c<0$;" + BOSH_OQ,
    r"$a<0$, $x_{0}>0$, $y_{0}<0$, $c<0$;" + BOSH_OQ,
    r"$a>0$, $b>0$, $c>0$, $D>0$;" + BOSH_OQ,
    r"$a>0$, $b<0$, $c<0$, $D>0$;" + BOSH_OQ,
]

# ── 44-bet, 81--88 ────────────────────────────────────────────
SARLAVHA[81] = ("81-85. Kvadrat funksiyaning o'sish va kamayish "
                "oraliqlarini toping.")
SARLAVHA[86] = "86-90. Kvadrat funksiyaning qiymatlar sohasini toping."
MASALALAR += [
    r"$y=x^{2}$",
    r"$y=-x^{2}-1$",
    r"$y=(x-3)^{2}$",
    r"$y=-x^{2}-6x+5$",
    r"$y=3x^{2}-12x+5$",
    r"$y=x^{2}+4$",
    r"$y=-x^{2}+7$",
    r"$y=x^{2}-2x-24$",
]

# ── 45-bet, 89--98 ────────────────────────────────────────────
_C2 = (r"$c$ ning qanday qiymatlarida $y=%s$ funksiya grafigi "
       r"absissa o'qi bilan $2$ ta nuqtada kesishadi?")
_CYQ = (r"$c$ ning qanday qiymatlarida $y=%s$ funksiya grafigi "
        r"absissa o'qi bilan kesishmaydi?")
_URIN = (r"$%s$ ning qanday qiymatlarida $y=%s$ funksiya grafigi "
         r"absissa o'qiga urinadi?")
_YUQ = (r"$c$ ning qanday qiymatlarida $y=%s$ funksiya grafigi "
        r"absissa o'qidan yuqorida yotadi?")
MASALALAR += [
    r"$y=-x^{2}-4x+5$",
    r"$y=-x^{2}-12x+67$",
    _C2 % r"x^{2}+6x+c",
    _C2 % r"x^{2}+3x+c",
    _CYQ % r"3x^{2}+4x-c",
    _CYQ % r"5x^{2}+4x-c",
    _URIN % ("c", r"x^{2}+ax+4"),
    _URIN % ("a", r"-x^{2}+ax-9"),
    _YUQ % r"x^{2}+6x+c",
    _YUQ % r"2x^{2}-8x+c",
]

# ── 46-bet, 99--105 ───────────────────────────────────────────
_PAST = (r"$c$ ning qanday qiymatlarida $y=%s$ funksiya grafigi "
         r"absissa o'qidan pastda yotadi?")
MASALALAR += [
    _PAST % r"-x^{2}+5x-c",
    _PAST % r"-2x^{2}+7x-c",
    r"$f(x)=4-ax^{2}$ va $g(x)=b+x$ funksiyalar $x=1$ va $x=2$ "
    r"nuqtalarda teng qiymatlarni qabul qilsa, $a+b$ yig'indini "
    r"toping.",
    r"$a$ ning qanday qiymatlarida $y=ax^{2}-6x+a$ funksiyaning "
    r"grafigi koordinatalar sistemasining I va II choraklarida "
    r"joylashgan bo'ladi?",
    r"$a$ ning qanday qiymatlarida $y=a$ to'g'ri chiziq "
    r"$y=ax^{2}-8$ parabolaga urinadi?",
    r"$y=4x^{2}-8x+1$ parabolaning simmetriya o'qidan koordinata "
    r"boshigacha bo'lgan masofani aniqlang.",
    r"$b$ ning qanday qiymatlarida $y=x^{2}+bx+9$ parabola "
    r"absissa o'qiga urinadi?",
]
IQTIDORLI = 101

# ── 46--47-bet, 106--110 ──────────────────────────────────────
MASALALAR += [
    r"$y=ax^{2}+bx+c$, $y=bx^{2}+cx+a$, $y=cx^{2}+ax+b$ "
    r"parabolalar bitta nuqtada kesishishini isbotlang.",
    r"$y=x^{2}+ax+b$ va $y=x^{2}+cx+d$ parabolalar $(1;1)$ "
    r"nuqtada kesishadi. U holda $c^{6}-b^{5}=a^{5}+d^{6}$ ni "
    r"isbotlang.",
    r"$a+b=30$ shartni qanoatlantiruvchi $(a;b)$ natural sonlar "
    r"juftliklari uchun barcha $y=x^{2}+ax+b$ parabolalar "
    r"berilgan. Bu parabolalar barchasi bitta nuqtada "
    r"kesishishini isbotlang.",
    r"$y=kx+b$ to'g'ri chiziq $y=x^{2}$ parabolani absissasi $f$ "
    r"va $d$ bo'lgan nuqtalarda, $OX$ o'qini esa absissasi $F$ "
    r"bo'lgan nuqtada kesadi. U holda "
    r"$\dfrac{1}{F}=\dfrac{1}{f}+\dfrac{1}{d}$ tenglikni "
    r"isbotlang.",
    r"$y=x^{2}$ parabolada $A$, $B$, $C$, $D$ nuqtalar olingan "
    r"bo'lib, $AB$ va $CD$ to'g'ri chiziqlar $OY$ o'qida "
    r"kesishadi. Agar $A$, $B$, $C$ nuqtalarning absissalari mos "
    r"ravishda $a$, $b$, $c$ bo'lsa, $D$ nuqtaning absissasini "
    r"toping.",
]


def masalalar() -> list[tuple[int, str]]:
    return list(enumerate(MASALALAR, 1))


# Kitobning 47--48-betidagi javoblar bo'limi.
# 1--10 (grafik yasash), 77--80 (eskiz) va 106--110 (isbot)
# uchun kitobda javob CHOP ETILMAGAN.
_YOQ = r"---"
KALIT = [_YOQ] * 10 + [
    r"$(1;0)$, $(6;0)$", r"$(5;0)$, $(-3;0)$", r"$(1;0)$, $(0;0)$",
    r"$(-4;0)$, $(-2;0)$", r"$(1;0)$, $(7;0)$", r"$(7;0)$, $(-3;0)$",
    r"$(0;0)$", r"$(0;-15)$", r"$(0;9)$", r"$(0;6)$",
    r"$(0;-1)$", r"$(0;5)$", r"$(1;6)$", r"$(-2;-15)$",
    r"$(-1;10)$", r"$(2;39)$", r"$(-2;5)$", r"$(-4;17)$",
    r"$(-1;-4)$", r"$(-2;-3)$",
    r"$x=0$", r"$x-1=0$", r"$x-1{,}5=0$", r"$x-2=0$",
    r"$x-0{,}5=0$", r"$-8$", r"$-12$", r"$0$",
    r"$-\tfrac{3}{4}$", r"$2{,}5$",
    r"$(1;1)$, $(2;2)$", r"$(2;3)$, $(-4;-9)$",
    r"$(1;13)$, $(3;15)$", r"$(4;7)$, $(-5;-20)$", r"$(2;21)$",
    r"$(1;2)$",
    r"$(-1;4)$, $\left(-\tfrac{5}{2};\tfrac{31}{4}\right)$",
    r"$(1;-1)$, $(4;11)$", r"$(1;4)$, $(0;-1)$",
    r"$(1;1)$, $(-3;-3)$",
    r"$y=x^{2}-x-6$", r"$y=-x^{2}+4$", r"$y=4x^{2}-5x+3$",
    r"$y=x^{2}+2x-2$", r"$y=2x^{2}-10x+12$",
    r"$y=-x^{2}+2x+3$", r"$y=x^{2}-9x+20$", r"$y=x^{2}-4x+3$",
    r"$y=2x^{2}-4x+6$", r"$y=-x^{2}+6x-7$",
    r"$y=x^{2}+2x-3$", r"$y=x^{2}-3x-4$", r"$y=x^{2}+2x$",
    r"$y=-x^{2}+3x-2$", r"$y=-2x^{2}+2$", r"$y=x^{2}+3x+1$",
    r"$y=x^{2}+2x-4$", r"$y=x^{2}+2x+2$", r"$y=-x^{2}-2x+2$",
    r"$y=-x^{2}-3x-3$",
    r"$a>0$, $b>0$, $c<0$, $D>0$, $x_{0}<0$, $y_{0}<0$",
    r"$a<0$, $b<0$, $c>0$, $D>0$, $x_{0}<0$, $y_{0}>0$",
    r"$a>0$, $b>0$, $c>0$, $D=0$, $x_{0}<0$, $y_{0}=0$",
    r"$a<0$, $b>0$, $c<0$, $D<0$, $x_{0}>0$, $y_{0}<0$",
    r"$a>0$, $b<0$, $c>0$, $D>0$, $x_{0}>0$, $y_{0}<0$",
    r"$a<0$, $b>0$, $c<0$, $D>0$, $x_{0}>0$, $y_{0}>0$",
] + [_YOQ] * 4 + [
    r"$(-\infty;0]$ kamayadi, $[0;\infty)$ o'sadi",
    r"$(-\infty;0]$ o'sadi, $[0;\infty)$ kamayadi",
    r"$(-\infty;3]$ kamayadi, $[3;\infty)$ o'sadi",
    r"$(-\infty;-3]$ o'sadi, $[-3;\infty)$ kamayadi",
    r"$(-\infty;2]$ kamayadi, $[2;\infty)$ o'sadi",
    r"$[4;\infty)$", r"$(-\infty;7]$", r"$[-25;\infty)$",
    r"$(-\infty;9]$", r"$(-\infty;103]$",
    r"$c<9$", r"$c<\tfrac{9}{4}$", r"$c<-\tfrac{4}{3}$",
    r"$c<-\tfrac{4}{5}$", r"$a=\pm4$", r"$a=\pm6$",
    r"$c>9$", r"$c>8$", r"$c>6{,}25$", r"$c>6{,}125$",
    r"$3$", r"$(3;\infty)$", r"$-8$", r"$1$", r"$b=\pm6$",
] + [_YOQ] * 5

KICHIK: dict[int, str] = {}
KICHIK.update({n: r"\small" for n in (
    36, 37, 38, 39, 40, 71, 77, 78, 79, 80, 91, 92, 93, 94, 95,
    96, 97, 98, 99, 100, 101, 102, 103, 104, 105, 106, 107, 108,
    109, 110)})

BOSH = r"""%% ===============================================================
%%  IDC "2-KITOB" - 3-MAVZU
%%  "Kvadrat funksiya"
%%  (34-48-betlar, 110 masala, 30 chizma)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg2_bob3_asl.py
%%
%%  101--110-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.
%%
%%  Kompilyatsiya:  xelatex IDC2_alg_3-mavzu_asl.tex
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
\fancyhead[L]{\color{brand}\naz\footnotesize 3.\ KVADRAT FUNKSIYA}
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
    chizmali = sum(1 for _, t in m if "tikzpicture" in t)
    print("Yozildi: %s" % CHIQISH.relative_to(ILDIZ))
    print("  masala: %d" % len(m))
    print("  chizmali: %d" % chizmali)
    print("  javob kaliti: %d ta" % len(KALIT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
