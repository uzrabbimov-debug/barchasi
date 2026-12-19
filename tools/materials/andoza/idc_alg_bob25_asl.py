# -*- coding: utf-8 -*-
"""IDC "1-kitob" 25-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Chiziqli funksiya, uning grafigi va xossalari", 297--308-bet.

Manba: `IDC - 1.pdf` skani; PDF beti = kitob beti - 28.
Ko'chirma KITOBDAGIDEK: shart o'zgartirilmaydi, son qo'shilmaydi.

Chizmalar: kitobda Dekart koordinatalar tekisligi (o'qlar + bo'linma
belgilari, katak chiziqlarisiz) beriladi. Ular TikZ da 1:1 qayta
quriladi; nuqtali chizmalarda nuqta joylari javob kaliti bilan
tekshiriladi.

    python tools/materials/andoza/idc_alg_bob25_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC_alg_25-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 25, 297, 308, 115
NOM = "Chiziqli funksiya, uning grafigi va xossalari"

SARLAVHA: dict[int, str] = {}
MANBA_YOQ: tuple[int, ...] = ()


def _oq(nuqtalar: str = "") -> str:
    r"""Dekart koordinatalar tekisligi: $-5..5$ o'qlar, bo'linmalar.

    `nuqtalar` -- qo'shimcha TikZ satrlari (nuqta va yorliqlar).
    """
    x = "\n".join(
        r"  \node[anchor=north,font=\tiny] at (%d,-0.12) {$%d$};" % (i, i)
        for i in range(-5, 6) if i)
    y = "\n".join(
        r"  \node[anchor=east,font=\tiny] at (-0.12,%d) {$%d$};" % (i, i)
        for i in range(-5, 6) if i)
    tik = "\n".join(
        r"  \draw (%d,-0.06) -- (%d,0.06);" % (i, i)
        for i in range(-5, 6) if i)
    tiky = "\n".join(
        r"  \draw (-0.06,%d) -- (0.06,%d);" % (i, i)
        for i in range(-5, 6) if i)
    return (r"\begin{tikzpicture}[x=4.4mm,y=4.4mm,line width=0.4pt]"
            "\n"
            r"  \draw[->] (-5.6,0) -- (6.1,0) node[anchor=west]{$x$};"
            "\n"
            r"  \draw[->] (0,-5.6) -- (0,6.1) node[anchor=south]{$y$};"
            "\n" + tik + "\n" + tiky + "\n" + x + "\n" + y + "\n"
            r"  \node[anchor=north east,font=\tiny] at (-0.12,-0.12) {$O$};"
            "\n" + (nuqtalar + "\n" if nuqtalar else "")
            + r"\end{tikzpicture}")


def _n(*nuqtalar: tuple[str, float, float, str]) -> str:
    r"""Yorliqli nuqtalar: (nom, x, y, yorliq joyi)."""
    s = []
    for nom, x, y, joy in nuqtalar:
        s.append(r"  \fill[black!55] (%s,%s) circle (0.9mm);" % (x, y))
        s.append(r"  \node[anchor=%s,font=\tiny] at (%s,%s) {$%s$};"
                 % (joy, x, y, nom))
    return "\n".join(s)


def chizma(ichi: str) -> str:
    return r"\chizma{" + ichi + "}"


MASALALAR: list[str] = []

# Kitobda "belgilang"/"grafigini yasang" topshiriqlari uchun
# bo'sh Dekart tekisligi beriladi (bir chizma bir necha
# masalaga xizmat qiladi). Ko'chirmada har masalaga o'z
# nusxasi qo'yiladi -- chizma TO'QILMAYDI, ko'paytiriladi.
_KOORD = chizma(_oq())

# ── 297-bet, 1--8 ─────────────────────────────────────────────
# Nuqta joylari javob kaliti bilan tekshirildi:
#   1) A(-3;2) B(1;2) C(4;0);  2) A(-3;-2) B(3;-1) C(0;4).
_RASM = ("Rasmda tasvirlangan $A$, $B$, $C$ nuqtalarning "
         "koordinatalarini yozing.")

MASALALAR += [
    _RASM + chizma(_oq(_n(("A", -3, 2, "south east"),
                          ("B", 1, 2, "south west"),
                          ("C", 4, 0, "south west")))),
    _RASM + chizma(_oq(_n(("A", -3, -2, "north east"),
                          ("B", 3, -1, "north west"),
                          ("C", 0, 4, "south west")))),
    r"$A\,(3;5)$" + _KOORD,
    r"$B\,(-2;3)$" + _KOORD,
    r"$C\,(-3;-1)$" + _KOORD,
    r"$A\,(2;0)$" + _KOORD,
    r"$B\,(-1;-2)$" + _KOORD,
    r"$C\,(2;-3)$" + _KOORD,
]
SARLAVHA[3] = ("3-11. Dekart koordinatalar tekisligida quyidagi "
               "nuqtalarni belgilang.")

# ── 298-bet, 9--20 ────────────────────────────────────────────
_SIM = ("%s nuqtani %s nisbatan simmetrik ko'chirishdan hosil bo'lgan "
        "nuqtaning koordinatasini toping.")
_OX = "$Ox$ o'qiga"
_OY = "$Oy$ o'qiga"
_OB = "koordinata boshiga"

MASALALAR += [
    r"$D\,(5;-2)$" + _KOORD,
    r"$F\,(0;-2)$" + _KOORD,
    _SIM % (r"$(5;2)$", _OX),
    _SIM % (r"$(-1;7)$", _OY),
    _SIM % (r"$(0;-2)$", _OX),
    _SIM % (r"$(a;b)$", _OY),
    _SIM % (r"$(3;2)$", _OB),
    _SIM % (r"$(-1;9)$", _OB),
    _SIM % (r"$(1;-4)$", _OY),
    _SIM % (r"$(a;b)$", _OX),
    _SIM % (r"$(7;-2)$", _OB),
    _SIM % (r"$(4;6)$", _OY),
]

# ── 299-bet, 21--32 ───────────────────────────────────────────
MASALALAR += [
    r"$y\,(x)=4x-1$ funksiyaning $x=6$ dagi qiymatini toping.",
    r"$y\,(x)=x^{2}$ funksiyaning $x=3$ dagi qiymatini toping.",
    r"$y\,(x)=x^{2}-x-12$ funksiyaning $x=-3$ dagi qiymatini toping.",
    r"$y\,(x)=\dfrac{2x+7}{x-1}$ funksiyaning $x=4$ dagi qiymatini "
    r"toping.",
    r"$y\,(x)=x^{3}+2x^{2}+3x-4$ funksiyaning $x=-2$ dagi qiymatini "
    r"toping.",
    r"$y\,(x)=x^{3}-6x^{2}+12x-8$ funksiyaning $x=5$ dagi qiymatini "
    r"toping.",
    r"$x$ ning qanday qiymatida $y=\dfrac{x+6}{2x+4}$ funksiyaning "
    r"qiymati $1$ ga teng bo'ladi?",
    r"$x$ ning qanday qiymatida $y=4x-3$ funksiyaning qiymati $5$ ga "
    r"teng bo'ladi?",
    r"$x$ ning qanday qiymatlarida $y=x^{2}$ funksiyaning qiymati $4$ "
    r"ga teng bo'ladi?",
    r"$x$ ning qanday qiymatida $y=x^{3}$ funksiyaning qiymati $-27$ "
    r"ga teng bo'ladi.",
    r"$y=2x$" + _KOORD,
    r"$y=-x+3$" + _KOORD,
]
SARLAVHA[31] = "31-45. Funksiya grafigini yasang."

# ── 300-bet, 33--40 ───────────────────────────────────────────
MASALALAR += [
    r"$y=4x-1$" + _KOORD,
    r"$y=-\dfrac{x}{2}$" + _KOORD,
    r"$y=3x-1$" + _KOORD,
    r"$y=-x-3$" + _KOORD,
    r"$y=\dfrac{x}{2}+2$" + _KOORD,
    r"$y=-\dfrac{x}{3}+1$" + _KOORD,
    r"$y=-2x+3$" + _KOORD,
    r"$y=4-\dfrac{x}{2}$" + _KOORD,
]

# ── 301-bet, 41--55 ───────────────────────────────────────────
# 46--55 javob kaliti bilan tekshirildi (46: $k=1{,}5$, 53: $k=3$,
# $b=-6$, 55: $k=\frac12$, $b=4$ va h.k.).
MASALALAR += [
    r"$x=4$" + _KOORD,
    r"$y=3$" + _KOORD,
    r"$x=-2$" + _KOORD,
    r"$y=0$" + _KOORD,
    r"$x=0$" + _KOORD,
    r"$k$ ning qanday qiymatida $y=kx$ funksiya grafigi $(2;3)$ "
    r"nuqtadan o'tadi?",
    r"$k$ ning qanday qiymatida $y=kx$ funksiya grafigi $(6;2)$ "
    r"nuqtadan o'tadi?",
    r"$k$ ning qanday qiymatida $y=kx-10$ funksiya grafigi $(-4;14)$ "
    r"nuqtadan o'tadi?",
    r"$k$ ning qanday qiymatida $y=kx+6$ funksiya grafigi "
    r"$(0{,}5;\,4{,}5)$ nuqtadan o'tadi?",
    r"$b$ ning qanday qiymatida $y=3x+b$ funksiya grafigi "
    r"$A(1;-7)$ nuqtadan o'tadi?",
    r"$b$ ning qanday qiymatida $y=6x+b$ funksiya grafigi $(-1;7)$ "
    r"nuqtadan o'tadi?",
    r"$b$ ning qanday qiymatida $y=x^{2}-b$ funksiya grafigi $(3;7)$ "
    r"nuqtadan o'tadi?",
    r"$k$ va $b$ ning qanday qiymatida $y=kx+b$ funksiya grafigi "
    r"$(2;0)$ va $(0;-6)$ nuqtalardan o'tadi?",
    r"$k$ va $b$ ning qanday qiymatida $y=kx+b$ funksiya grafigi "
    r"$(-1;6)$ va $(6;-1)$ nuqtalardan o'tadi?",
    r"$k$ va $b$ ning qanday qiymatida $y=kx+b$ funksiya grafigi "
    r"$(-2;3)$ va $(2;5)$ nuqtalardan o'tadi?",
]

# ── 302-bet, 56--66 ───────────────────────────────────────────
# 56--66 javob kaliti bilan tekshirildi.
MASALALAR += [
    r"$A(2;1)$ va $B(1;-1)$",
    r"$A(-1;7)$ va $B(0;4)$",
    r"$A(-2;-3)$ va $B(0;5)$",
    r"$A(-3;9)$ va $B(2;0)$",
    r"$A(-1;6)$ va $B(3;0)$",
    r"$(2;3)$ va $(3;5)$ nuqtalardan o'tuvchi chiziqli funksiyaning "
    r"burchak koeffitsientini toping.",
    r"$(-1;3)$ va $(1;5)$ nuqtalardan o'tuvchi chiziqli funksiyaning "
    r"burchak koeffitsientini toping.",
    r"Burchak koeffitsiyenti $2$ ga teng bo'lgan va $(1;3)$ nuqtadan "
    r"o'tuvchi to'g'ri chiziq tenglamasini tuzing.",
    r"Burchak koeffitsiyenti $-3$ ga teng bo'lgan va $(2;0)$ nuqtadan "
    r"o'tuvchi to'g'ri chiziq tenglamasini tuzing.",
    r"Burchak koeffitsiyenti $1$ ga teng bo'lgan va $(-1;4)$ nuqtadan "
    r"o'tuvchi to'g'ri chiziq tenglamasini tuzing.",
    r"$y=3x-6$",
]
SARLAVHA[56] = ("56-60. $A$ va $B$ nuqtalardan o'tuvchi chiziqli "
                "funksiya tenglamasini tuzing.")
SARLAVHA[66] = ("66-70. Berilgan to'g'ri chiziqlarning koordinata "
                "o'qlari bilan kesishish nuqtalari koordinatalari "
                "toping.")

# ── 303-bet, 67--80 ───────────────────────────────────────────
# 67--80 javob kaliti bilan tekshirildi.
_UCH = (r"%s to'g'ri chiziq va koordinata o'qlari bilan chegaralangan "
        r"uchburchak yuzini toping.")
MASALALAR += [
    r"$y=4+2x$",
    r"$y=-x+5$",
    r"$2x+3y+6=0$",
    r"$\dfrac{x}{3}-\dfrac{y}{5}=1$",
    _UCH % r"$y=x-6$",
    _UCH % r"$y=x+4$",
    _UCH % r"$y=2x+8$",
    _UCH % r"$y=3x-9$",
    _UCH % r"$y=3x+6$",
    r"$y=3x+2$ va $y=4x-3$",
    r"$y=x+3$ va $y=-2x+6$",
    r"$y=2x-4$ va $y=4x+6$",
    r"$y=3x+7$ va $y=-2x+2$",
    r"$y=-3x+2$ va $y=x+6$",
]
SARLAVHA[76] = ("76-80. Berilgan ikki to'g'ri chiziqning kesishish "
                "nuqtasining koordinatalarini toping.")

# ── 304-bet, 81--86 ───────────────────────────────────────────
def _sxema(k: float | None = None, b: float = 0.0) -> str:
    r"""Bo'linmasiz o'qlar (eskiz); `k` berilsa $y=kx+b$ chizig'i.

    Kitobdagi 81--90-masalalarda faqat eskiz beriladi: o'q nomlari,
    $O$ va (81--85 da) bitta to'g'ri chiziq. Son belgilanmaydi.
    """
    chiziq = ""
    if k is not None:
        x1, x2 = -2.6, 2.6
        y1, y2 = k * x1 + b, k * x2 + b
        chiziq = (r"  \draw (%.2f,%.2f) -- (%.2f,%.2f);"
                  % (x1, y1, x2, y2) + "\n")
    return (r"\begin{tikzpicture}[x=6.2mm,y=6.2mm,line width=0.4pt]"
            "\n"
            r"  \draw[->] (-3,0) -- (3.2,0) node[anchor=west]{$x$};"
            "\n"
            r"  \draw[->] (0,-3) -- (0,3.2) node[anchor=south]{$y$};"
            "\n" + chiziq
            + r"  \node[anchor=north west,font=\tiny] at (0.1,-0.1) {$O$};"
            "\n" r"\end{tikzpicture}")


MASALALAR += [
    chizma(_sxema(0.8, 1.1)),
    chizma(_sxema(0.9, -0.9)),
    chizma(_sxema(-0.9, -0.5)),
    chizma(_sxema(0.8, 0.0)),
    chizma(_sxema(0.0, 1.6)),
    r"$y=kx+b\ (k>0;\,b>0)$" + chizma(_sxema()),
]
SARLAVHA[81] = ("81-85. Chizmada $y=kx+b$ funksiya grafigi "
                "tasvirlangan. $k$ va $b$ koeffitsiyentlarning "
                "ishorasini aniqlang.")
SARLAVHA[86] = ("86-90. $k$ va $b$ larning ishorasini bilgan holda "
                "$y=kx+b$ funksiya grafigi eskizini yasang.")

# ── 305-bet, 87--96 ───────────────────────────────────────────
# 94-masalada kitobda ikki tenglama orasidagi "va" tushib qolgan;
# ko'chirmada tiklandi (matematik mazmun o'zgarmadi).
MASALALAR += [
    r"$y=kx+b\ (k<0;\,b>0)$" + chizma(_sxema()),
    r"$y=kx+b\ (k>0;\,b<0)$" + chizma(_sxema()),
    r"$y=kx+b;\ (k<0;\,b<0)$" + chizma(_sxema()),
    r"$y=kx+b;\ (k<0;\,b=0)$" + chizma(_sxema()),
    r"$y=3x-7$ va $y=3x-10$",
    r"$y=2x-4$ va $y=-2x+1$",
    r"$y=2x-1$ va $y=-0{,}5x+2$",
    r"$y=5x+1$ va $y=-0{,}2x+1$",
    r"$2x+y+3=0$ va $4x+2y-1=0$",
    r"$3x+y-1=0$ va $6x+2y=2$",
]
SARLAVHA[91] = ("91-100. Berilgan to'g'ri chiziqlar tekislikda o'zaro "
                "qanday holatda joylashgan: kesishuvchi, parallel, "
                "perpendikulyar yoki ustma-ust tushadi?")

# ── 306-bet, 97--107 ──────────────────────────────────────────
# 97--105 javob kaliti bilan tekshirildi.
_ESKIZ = (r"$%s$ bo'lsa, $ax+by+c=0$ to'g'ri chiziqning eskizini "
          r"chizing.")
MASALALAR += [
    r"$x-2y-5=0$ va $2x+y-1=0$",
    r"$4x-y-5=0$ va $2y=8x-3$",
    r"$x+y=20$ va $40-2x-2y=0$",
    r"$4x+2y+6=0$ va $6x+3y+8=0$",
    r"$(-2;1)$ nuqtadan o'tib, $y=3x+1$ to'g'ri chiziqqa parallel "
    r"bo'lgan to'g'ri chiziq tenglamasini tuzing.",
    r"$(1;2)$ nuqtadan o'tib, $y=-x+4$ to'g'ri chiziqqa perpendikulyar "
    r"bo'lgan to'g'ri chiziq tenglamasini tuzing.",
    r"$(2;5)$ nuqtadan o'tib, $y=4x-7$ to'g'ri chiziqqa parallel "
    r"bo'lgan to'g'ri chiziq tenglamasini tuzing.",
    r"$(3;4)$ nuqtadan o'tib, $y=3x-1$ to'g'ri chiziqqa perpendikulyar "
    r"bo'lgan to'g'ri chiziq tenglamasini tuzing.",
    r"$(-1;2)$ nuqtadan o'tib, $y=2x+3$ ga perpendikulyar bo'lgan "
    r"to'g'ri chiziq tenglamasini tuzing.",
    _ESKIZ % r"a<0;\,b<0;\,c<0" + chizma(_sxema()),
    _ESKIZ % r"a>0;\,b<0;\,c<0" + chizma(_sxema()),
]

# ── 307-bet, 108--115 ("Iqtidorli o'quvchilar uchun") ──────────
# 108--115 javob kaliti bilan tekshirildi (108: $a=-2$, 110: $13$,
# 112: $2{,}4$, 115: $b=\frac34$ va h.k.).
MASALALAR += [
    r"$a$ ning qanday qiymatida $2y=8+a-(3a+4)x$ va "
    r"$3y=5-2a-(4a-3)x$ to'g'ri chiziqlarning kesishish nuqtasi "
    r"$Oy$ o'qida yotadi?",
    r"$a$ ning qanday qiymatida $y=3x+1$ va $y=2ax-1$ to'g'ri "
    r"chiziqlar kesishish nuqtasining absissasi $2$ ga teng bo'ladi?",
    r"Koordinata o'qlari $\dfrac{x}{5}+\dfrac{y}{12}=1$ to'g'ri "
    r"chiziqdan qanday uzunlikdagi kesma ajratadi?",
    r"Koordinata o'qlari $\dfrac{x}{3}-\dfrac{y}{4}=1$ to'g'ri "
    r"chiziqdan qanday uzunlikdagi kesma ajratadi?",
    r"Koordinata boshidan $3x+4y-12=0$ to'g'ri chiziqqacha bo'lgan "
    r"masofani toping.",
    r"$a$ ning qanday qiymatida $(1;2)$, $(2;5)$ va $(4;a)$ nuqtalar "
    r"bir to'g'ri chiziqda yotadi?",
    r"$a$ ning qanday qiymatida $(2;a)$, $(3;7)$ va $(-1;-1)$ "
    r"nuqtalar bir to'g'ri chiziqda yotadi?",
    r"$f(x)=kx+b$ funksiya $y=-2x+3$ funksiyaga perpendikulyar "
    r"bo'lib, $f(k)=1$ bo'lsa, $b$ ni toping.",
]
IQTIDORLI = 108


def masalalar() -> list[tuple[int, str]]:
    return list(enumerate(MASALALAR, 1))


# Kitobning 308-betidagi JAVOBLAR bo'limi.
# 3--10, 31--45, 86--90, 106, 107 -- "belgilang"/"yasang" turidagi
# topshiriqlar; kitobda javob berilmagan (chiziqcha qo'yiladi).
_YOQ = "---"
KALIT = (
    [r"$A(-3;2)$ $B(1;2)$ $C(4;0)$",
     r"$A(-3;-2)$ $B(3;-1)$ $C(0;4)$"]
    + [_YOQ] * 8
    + [r"$(5;-2)$", r"$(1;7)$", r"$(0;2)$", r"$(-a;b)$", r"$(-3;-2)$",
       r"$(1;-9)$", r"$(-1;-4)$", r"$(a;-b)$", r"$(-7;2)$", r"$(-4;6)$",
       r"$23$", r"$9$", r"$0$", r"$5$", r"$-10$", r"$27$", r"$2$",
       r"$2$", r"$2;\,-2$", r"$-3$"]
    + [_YOQ] * 15
    + [r"$1{,}5$", r"$\tfrac{1}{3}$", r"$-6$", r"$-3$", r"$-10$",
       r"$13$", r"$2$",
       r"$k=3$; $b=-6$", r"$k=-1$; $b=5$", r"$k=\tfrac{1}{2}$; $b=4$",
       r"$y=2x-3$", r"$y=-3x+4$", r"$y=4x+5$",
       r"$y=-\tfrac{9x}{5}+\tfrac{18}{5}$",
       r"$y=-\tfrac{3x}{2}+\tfrac{9}{2}$",
       r"$2$", r"$1$", r"$y=2x+1$", r"$y=-3x+6$", r"$y=x+5$",
       r"$(2;0)$ $(0;-6)$", r"$(-2;0)$ $(0;4)$", r"$(5;0)$ $(0;5)$",
       r"$(-3;0)$ $(0;-2)$", r"$(3;0)$ $(0;-5)$",
       r"$18$", r"$8$", r"$16$", r"$\tfrac{27}{2}$", r"$6$",
       r"$(5;17)$", r"$(1;4)$", r"$(-5;-14)$", r"$(-1;4)$", r"$(-1;5)$",
       r"$k>0$, $b>0$", r"$k>0$, $b<0$", r"$k<0$, $b<0$",
       r"$k>0$, $b=0$", r"$k=0$, $b>0$"]
    + [_YOQ] * 5
    + [r"parallel", r"kesishadi", r"perpendikulyar", r"perpendikulyar",
       r"parallel", r"ustma-ust", r"perpendikulyar", r"parallel",
       r"ustma-ust", r"parallel",
       r"$y=3x+7$", r"$y=x+1$", r"$y=4x-3$",
       r"$y=-\tfrac{x}{3}+5$", r"$y=-\tfrac{x}{2}+\tfrac{3}{2}$"]
    + [_YOQ] * 2
    + [r"$-2$", r"$2$", r"$13$", r"$5$", r"$2{,}4$", r"$11$", r"$5$",
       r"$\tfrac{3}{4}$"]
)

KICHIK: dict[int, str] = {}

BOSH = r"""%% ===============================================================
%%  IDC "1-KITOB" - 25-MAVZU
%%  "Chiziqli funksiya, uning grafigi va xossalari"
%%  (297-308-betlar, 115 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg_bob25_asl.py
%%
%%  108--115-masalalar kitobda "Iqtidorli o'quvchilar uchun"
%%  sarlavhasi ostida turadi.
%%  Chizmalar: kitobdagi Dekart tekisligi (o'q, bo'linma, $O$) va
%%  eskiz o'qlari TikZ da qayta qurilgan. Kitob bitta chizmani bir
%%  necha masalaga umumiy beradi; ko'chirmada har masalaga nusxasi
%%  qo'yildi (chizma to'qilmadi).
%%
%%  Kompilyatsiya:  xelatex IDC_alg_25-mavzu_asl.tex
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
              25.\ CHIZIQLI FUNKSIYA, UNING GRAFIGI VA XOSSALARI}
\fancyfoot[C]{\color{kul}\naz\footnotesize\thepage}

\newcommand{\masala}[1]{%
  \needspace{4\baselineskip}%
  \par\vspace{1.6mm}\noindent
  {\color{brand}\naz\footnotesize\textbf{#1.}}\ \ignorespaces}

\newcommand{\guruh}[1]{%
  \par\vspace{3mm}\noindent
  {\color{brand}\naz\small\textbf{#1}}\par\vspace{0.5mm}}

\newcommand{\chizma}[1]{\par\vspace{1.4mm}\centerline{%
  \resizebox{\ifdim\width>\linewidth \linewidth\else\width\fi}{!}{#1}}%
  \vspace{0.6mm}}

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
    print("  chizmali: %d" % sum(1 for _, x in m if "tikzpicture" in x))
    print("  javob kaliti: %d ta" % len(KALIT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
