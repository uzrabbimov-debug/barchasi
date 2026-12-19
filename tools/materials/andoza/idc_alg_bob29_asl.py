# -*- coding: utf-8 -*-
"""IDC "1-kitob" 29-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Viyet teoremasi", 362--377-bet.

Manba: `IDC - 1.pdf` skani; PDF beti = kitob beti - 37.
Ko'chirma KITOBDAGIDEK: shart o'zgartirilmaydi, son qo'shilmaydi.

    python tools/materials/andoza/idc_alg_bob29_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC_alg_29-mavzu_asl.tex")

MAVZU, BET_BOSH = 29, 362
NOM = "Viyet teoremasi"

SARLAVHA: dict[int, str] = {}
MANBA_YOQ: tuple[int, ...] = ()


def ildiz(tenglama: str, ifoda: str) -> str:
    r"""«... tenglama ildizlari $x_1$ va $x_2$ bo'lsa, ... toping.»"""
    return (r"$%s$ tenglama ildizlari $x_{1}$ va $x_{2}$ bo'lsa, "
            r"$%s$ ning qiymatini toping." % (tenglama, ifoda))


MASALALAR: list[str] = []

# ── 362-bet, 1--17 ────────────────────────────────────────────
MASALALAR += [
    r"$-x^{2}+12x-11=0$",
    r"$3x^{2}-5x+1=0$",
    r"$-2x^{2}-10x+8=0$",
    r"$5x^{2}-10x+12=0$",
    r"$ax^{2}+bx+c=0$",
    r"$x^{2}-5x+4=0$",
    r"$x^{2}+11x+24=0$",
    r"$x^{2}-3{,}5x+1{,}5=0$",
    r"$x^{2}+4x-3=0$",
    r"$2x^{2}-7x+4=0$",
    r"$x^{2}-7x+6=0$",
    r"$x^{2}-12x+35=0$",
    r"$x^{2}+6x+8=0$",
    r"$x^{2}-x-20=0$",
    r"$x^{2}-2x-35=0$",
    r"$x^{2}-5x-50=0$",
    r"$x^{2}-10x+16=0$",
]
SARLAVHA[1] = ("1-5. Tenglamalarni keltirilgan kvadrat tenglama "
               "shaklida tasvirlang.")
SARLAVHA[6] = ("6-10. Berilgan kvadrat tenglamalarning ildizlar "
               "yig'indisi va ko'paytmasini toping.")
SARLAVHA[11] = "11-20. Tanlash usuli bilan tenglamalarni yeching."

# ── 363-bet, 18--31 ───────────────────────────────────────────
_S = r"x_{1}+x_{2}+x_{1}x_{2}"
_T = r"\dfrac{1}{x_{1}}+\dfrac{1}{x_{2}}"
MASALALAR += [
    r"$x^{2}-7x-18=0$",
    r"$2x^{2}-5x+2=0$",
    r"$3x^{2}-10x+3=0$",
    ildiz(r"x^{2}+2x-1=0", _S),
    ildiz(r"x^{2}+5x-3=0", _S),
    ildiz(r"x^{2}-3x+1=0", _S),
    ildiz(r"2x^{2}+4x-8=0", _S),
    ildiz(r"3x^{2}-5x+7=0", _S),
    ildiz(r"x^{2}+4x-2=0", _T),
    ildiz(r"x^{2}+9x-12=0", _T),
    ildiz(r"x^{2}+3x-1=0", _T),
    ildiz(r"2x^{2}+6x-2=0", _T),
    ildiz(r"3x^{2}-8x-2=0", _T),
    ildiz(r"x^{2}+3x-1=0",
          r"x_{1}^{2}x_{2}+x_{2}^{2}x_{1}"),
]

# ── 364-bet, 32--42 ───────────────────────────────────────────
_A = r"x_{1}^{2}x_{2}+x_{2}^{2}x_{1}"
_K = r"x_{1}^{2}+x_{2}^{2}"
_N = r"\dfrac{x_{1}}{x_{2}}+\dfrac{x_{2}}{x_{1}}"
MASALALAR += [
    ildiz(r"x^{2}-4x+2=0", _A),
    ildiz(r"x^{2}+5x-1=0", _A),
    ildiz(r"2x^{2}-5x+4=0", _A),
    ildiz(r"5x^{2}+8x-25=0", _A),
    ildiz(r"x^{2}-2x-1=0", _K),
    ildiz(r"x^{2}-3x+1=0", _K),
    ildiz(r"x^{2}-8x+10=0", _K),
    ildiz(r"x^{2}+7x-1=0", _K),
    ildiz(r"2x^{2}+3x-4=0", _K),
    ildiz(r"x^{2}+3x+1=0", _N),
    ildiz(r"x^{2}-4x+2=0", _N),
]

# ── 365-bet, 43--52 ───────────────────────────────────────────
_KU = r"x_{1}^{3}+x_{2}^{3}"
_P = r"x_{1}(x_{2}+1)+x_{2}(x_{1}+1)"
MASALALAR += [
    ildiz(r"x^{2}+x-1=0", _N),
    ildiz(r"x^{2}+3x-3=0", _N),
    ildiz(r"2x^{2}+3x-6=0", _N),
    ildiz(r"x^{2}+2x-1=0", _KU),
    ildiz(r"x^{2}-3x+1=0", _KU),
    ildiz(r"x^{2}+5x-4=0", _KU),
    ildiz(r"x^{2}-3x-3=0", _KU),
    ildiz(r"2x^{2}+3x-1=0", _KU),
    ildiz(r"x^{2}+2x-1=0", _P),
    ildiz(r"x^{2}+4x-6=0", _P),
]

# ── 366-bet, 53--62 ───────────────────────────────────────────
_I2 = (r"\dfrac{1}{x_{1}+2}+\dfrac{1}{x_{2}+2}")
_I3 = (r"\dfrac{1}{x_{1}+2x_{2}}+\dfrac{1}{x_{2}+2x_{1}}")
MASALALAR += [
    ildiz(r"x^{2}-5x+2=0", _P),
    ildiz(r"2x^{2}+3x-7=0", _P),
    ildiz(r"3x^{2}+2x-9=0", _P),
    ildiz(r"x^{2}-2x-1=0", _I2),
    ildiz(r"x^{2}+3x-2=0", _I2),
    ildiz(r"x^{2}+5x-8=0", _I2),
    ildiz(r"x^{2}+3x-7=0", _I2),
    ildiz(r"2x^{2}+5x-1=0", _I2),
    ildiz(r"x^{2}+3x-1=0", _I3),
    ildiz(r"x^{2}-3x-2=0", _I3),
]

# ── 367-bet, 63--72 ───────────────────────────────────────────
MASALALAR += [
    ildiz(r"x^{2}+4x-7=0", _I3),
    ildiz(r"x^{2}+7x-7=0", _I3),
    ildiz(r"2x^{2}+3x-6=0", _I3),
    ildiz(r"x^{2}-4x+1=0", r"\sqrt{x_{1}}+\sqrt{x_{2}}"),
    ildiz(r"x^{2}-9x+4=0",
          r"\dfrac{1}{\sqrt{x_{1}}}+\dfrac{1}{\sqrt{x_{2}}}"),
    ildiz(r"x^{2}-8x+4=0",
          r"\dfrac{\sqrt{x_{1}}}{\sqrt{x_{2}}}"
          r"+\dfrac{\sqrt{x_{2}}}{\sqrt{x_{1}}}"),
    ildiz(r"x^{2}-6x+1=0", r"\sqrt{x_{1}}-\sqrt{x_{2}}"),
    ildiz(r"4x^{2}-7x+1=0",
          r"\dfrac{1}{\sqrt{x_{1}}}-\dfrac{1}{\sqrt{x_{2}}}"),
    r"Ildizlari $2$ va $5$ ga teng bo'lgan keltirilgan kvadrat "
    r"tengama tuzing.",
    r"Ildizlari $-3$ va $1$ ga teng bo'lgan keltirilgan kvadrat "
    r"tengama tuzing.",
]

# ── 368-bet, 73--83 ───────────────────────────────────────────
_BIR = (r"Ildizlaridan biri $%s$ ga teng bo'lgan, ratsional "
        r"koeffitsiyentli keltirilgan kvadrat tenglama tuzing.")
_TESK = (r"Ildizlari $%s$ tenglama ildizlariga teskari sonlar "
         r"bo'lgan kvadrat tenglama tuzing.")
_QARSHI = (r"Ildizlari $%s$ tenglama ildizlariga qarama-qarshi "
           r"sonlar bo'lgan kvadrat tenglama tuzing.")
MASALALAR += [
    r"Ildizlari $7$ va $2$ ga teng bo'lgan keltirilgan kvadrat "
    r"tengama tuzing.",
    _BIR % r"1+\sqrt{2}",
    _BIR % r"2-\sqrt{3}",
    _BIR % r"-1+\sqrt{2}",
    _BIR % r"-2+3\sqrt{2}",
    _TESK % r"x^{2}-10x+21=0",
    _TESK % r"x^{2}+6x+5=0",
    _TESK % r"x^{2}+12x+10=0",
    _QARSHI % r"x^{2}-15x+50=0",
    _QARSHI % r"x^{2}+9x+20=0",
    _QARSHI % r"5x^{2}-7x-6=0",
]


# ── 369-bet, 84--92 ───────────────────────────────────────────
_MASH = (r"$%s$ tenglama ildizlari $x_{1}$ va $x_{2}$ bo'lsa, "
         r"ildizlari $2x_{1}$ va $2x_{2}$ bo'lgan kvadrat "
         r"tenglama tuzing.")
_KATTA = (r"Ildizlari $%s$ tenglama ildizlaridan $5$ ga katta "
          r"bo'lgan kvadrat tenglama tuzing.")
_TESK1 = (r"$x_{1}$; $x_{2}$ sonlari $%s$ tenglama ildizlari "
          r"bo'lsa, ildizlari $x_{1}+\dfrac{1}{x_{2}}$ va "
          r"$x_{2}+\dfrac{1}{x_{1}}$ bo'lgan kvadrat tenglama "
          r"tuzing.")
MASALALAR += [
    _MASH % r"x^{2}-8x+15=0",
    _MASH % r"x^{2}+12x+32=0",
    _MASH % r"5x^{2}-12x+7=0",
    _MASH % r"2x^{2}+7x-5=0",
    _KATTA % r"x^{2}-7x+12=0",
    _KATTA % r"x^{2}+20x+64=0",
    _KATTA % r"2x^{2}-5x+2=0",
    _KATTA % r"3x^{2}+10x+8=0",
    _TESK1 % r"x^{2}-6x+3=0",
]

# ── 370-bet, 93--102 ──────────────────────────────────────────
def kub(tenglama: str, ifoda: str) -> str:
    r"""«... tenglamaning ildizlari x_1; x_2; x_3 bo'lsa, ... toping.»"""
    return (r"$%s$ tenglamaning ildizlari $x_{1}$; $x_{2}$; $x_{3}$ "
            r"bo'lsa, $%s$ ning qiymatini toping." % (tenglama, ifoda))


MASALALAR += [
    _TESK1 % r"x^{2}+9x-6=0",
    _TESK1 % r"3x^{2}-5x+2=0",
    _TESK1 % r"2x^{2}+7x-5=0",
    kub(r"x^{3}+x^{2}-8x+4=0", r"2x_{1}+2x_{2}+2x_{3}"),
    kub(r"2x^{3}+11x^{2}+7x+1=0", r"x_{1}+x_{2}+x_{3}"),
    kub(r"x^{3}+6x^{2}+4x-15=0",
        r"3x_{1}x_{2}+3x_{2}x_{3}+3x_{3}x_{1}"),
    kub(r"4x^{3}+8x^{2}+3x=0",
        r"x_{1}x_{2}+x_{2}x_{3}+x_{3}x_{1}"),
    kub(r"x^{3}+4x^{2}+2x-3=0", r"x_{1}x_{2}x_{3}"),
    kub(r"2x^{3}+7x^{2}+2x-3=0", r"x_{1}x_{2}x_{3}"),
    kub(r"2x^{3}+9x^{2}+7x-3=0",
        r"x_{1}+x_{2}+x_{3}-x_{1}x_{2}x_{3}"),
]

# ── 371-bet, 103--112 ─────────────────────────────────────────
_TESKUB = (r"\dfrac{1}{x_{1}}+\dfrac{1}{x_{2}}+\dfrac{1}{x_{3}}")
_KVKUB = r"x_{1}^{2}+x_{2}^{2}+x_{3}^{2}"
MASALALAR += [
    kub(r"10x^{3}+17x^{2}-2x-1=0",
        r"x_{1}^{2}x_{2}^{2}x_{3}^{2}"),
    kub(r"12x^{3}+23x^{2}+9x+1=0",
        r"4x_{1}x_{2}+4x_{2}x_{3}+4x_{3}x_{1}"),
    kub(r"6x^{3}+7x^{2}-x-2=0",
        r"\dfrac{x_{1}x_{2}x_{3}}{x_{1}+x_{2}+x_{3}}"),
    kub(r"x^{3}-x^{2}-4x+4=0", _TESKUB),
    kub(r"x^{3}-3x^{2}-x+6=0", _TESKUB),
    kub(r"x^{3}-2x^{2}+1=0", _TESKUB),
    kub(r"x^{3}-6x^{2}+4x+1=0", _TESKUB),
    kub(r"x^{3}-2x^{2}-2x+3=0", _KVKUB),
    kub(r"x^{3}-5x^{2}+5x+2=0", _KVKUB),
    kub(r"3x^{3}-5x^{2}-x+2=0", _KVKUB),
]

# ── 372-bet, 113--120 ─────────────────────────────────────────
_JUFT = (r"\dfrac{1}{x_{1}x_{2}}+\dfrac{1}{x_{2}x_{3}}"
         r"+\dfrac{1}{x_{3}x_{1}}")
MASALALAR += [
    kub(r"2x^{3}-x^{2}-7x-3=0", _KVKUB),
    kub(r"x^{3}-5x^{2}+5x+2=0", _JUFT),
    kub(r"x^{3}-4x^{2}+9=0", _JUFT),
    kub(r"x^{3}-x^{2}-7x+3=0", _JUFT),
    kub(r"x^{3}-4x^{2}+3x+2=0", _JUFT),
    kub(r"x^{3}-2x^{2}-2x+1=0",
        r"(x_{1}+1)(x_{2}+1)(x_{3}+1)"),
    kub(r"x^{3}-3x^{2}-9x+2=0",
        r"(x_{1}+2)(x_{2}+2)(x_{3}+2)"),
    kub(r"x^{3}-5x+2=0",
        r"(x_{1}-1)(x_{2}-1)(x_{3}-1)"),
]

# ── 373-bet, 121--128 ─────────────────────────────────────────
_AGAR = (r"Agar $x_{1}$, $x_{2}$ sonlari $%s$ tenglamaning "
         r"ildizlari bo'lsa, $%s$ ning qiymatini toping.")
MASALALAR += [
    _AGAR % (r"x^{2}+5x-3=0", r"x^{2}+5x"),
    _AGAR % (r"x^{2}-3x+1=0",
             r"\dfrac{x_{1}^{2}+1}{x_{1}}"
             r"+\dfrac{x_{2}^{2}+1}{x_{2}}"),
    _AGAR % (r"-x^{2}+4x+3=0",
             r"\dfrac{x_{1}^{2}}{4x_{1}+3}"
             r"+\dfrac{x_{2}^{2}}{4x_{2}+3}"),
    _AGAR % (r"3x^{2}-5x-2=0",
             r"(6x_{1}-5)^{2}+(6x_{2}-5)^{2}"),
    _AGAR % (r"4x^{2}-5x-1=0",
             r"\dfrac{4x_{1}^{2}-1}{x_{2}}"
             r"+\dfrac{4x_{2}^{2}-1}{x_{1}}"),
    ildiz(r"2x^{2}+3x-15=0", r"|x_{1}-x_{2}|"),
    ildiz(r"x^{2}-5x-12=0", r"|x_{1}^{2}-x_{2}^{2}|"),
    r"$x_{1}$; $x_{2}$ sonlari $5x^{2}+2x-13=0$ tenglamaning "
    r"ildizlari bo'lsa, $25x_{1}^{3}-69x_{1}$ va "
    r"$25x_{2}^{3}-69x_{2}$ ni hisoblang.",
]

# ── 374-bet, 129--135 ─────────────────────────────────────────
MASALALAR += [
    r"$x_{1}$; $x_{2}$ va $x_{3}$ sonlari $5x^{3}-12x^{2}-3x=0$ "
    r"tenglamaning ildizlari bo'lsa, "
    r"$x_{1}^{2}+x_{2}^{2}+x_{3}^{2}$ ni hisoblang.",
    r"$x_{1}$; $x_{2}$; $x_{3}$ sonlari $2x^{3}+6x^{2}-7x=0$ "
    r"tenglama ildizlari bo'lsa, "
    r"$x_{1}^{3}+x_{2}^{3}+x_{3}^{3}$ ni toping.",
    r"$x_{1}$; $x_{2}$ sonlari $2x^{2}-x-13=0$ tenglamaning "
    r"ildizlari bo'lsa, $x_{1}^{3}=\dfrac{27x_{1}+13}{4}$ va "
    r"$x_{2}^{3}=\dfrac{27x_{2}+13}{4}$ ekanligini ko'rsating.",
    r"$x_{1}$ va $x_{2}$ sonlari $x^{2}+3x+1=0$ tenglama "
    r"ildizlari bo'lsa, $\left(\dfrac{x_{1}}{x_{2}+1}\right)^{2}"
    r"+\left(\dfrac{x_{2}}{x_{1}+1}\right)^{2}$ ning qiymatini "
    r"toping.",
    r"$x_{1}$ va $x_{2}$ sonlari $x^{2}+3x+1=0$ tenglama "
    r"ildizlari bo'lsa, "
    r"$\left(\dfrac{x_{1}-1}{x_{2}+1}\right)^{2}"
    r"+\left(\dfrac{x_{2}-1}{x_{1}+1}\right)^{2}$ ning qiymatini "
    r"toping.",
    r"$a$ ning nechta butun qiymatida $x^{2}+ax+12=0$ "
    r"tenglamaning ildizlari butun sonlar bo'ladi?",
    r"$x^{2}-mx+2$ tenglamaning ildizlari $a$ va $b$, "
    r"$x^{2}-px+q=0$ tenglamaning ildizlari "
    r"$a+\dfrac{1}{b}$ va $b+\dfrac{1}{a}$ bo'lsa, $q$ ning "
    r"qiymatini toping.",
]

# ── 375-bet, 136--143 ─────────────────────────────────────────
_BUTUN = (r"$a$ ning qanday qiymatlarida $%s$ tenglama turli "
          r"butun ildizlarga ega bo'ladi?")
_ESS = (r"$%s$ tenglama ildizlari $x_{1}$; $x_{2}$; $x_{3}$ "
        r"bo'lsin. Agar $S=\sqrt{x_{1}}+\sqrt{x_{2}}"
        r"+\sqrt{x_{3}}$ bo'lsa, $%s$ ning qiymatini toping.")
MASALALAR += [
    _BUTUN % r"x^{2}+ax+2a=0",
    _BUTUN % r"x^{2}+ax+3a=0",
    r"$rx^{2}+(r+1)x+r-1=0$ tenglama turli butun yechimlarga "
    r"ega bo'ladigan $r$ ning barcha haqiqiy qiymatlarini "
    r"toping.",
    r"$x^{2}+3x-7=0$ tenglama ildizlari $\alpha$ va $\beta$ "
    r"bo'lsa, $\alpha^{2}-\beta^{2}+3\alpha-3\beta$ ning "
    r"qiymatini toping.",
    r"Agar $x^{2}-3x+1=0$ bo'lsa, $x^{2}-2x+\dfrac{1}{x}$ ning "
    r"qiymatini toping.",
    r"Agar $x^{2}+x-3=0$ tenglamaning ildizlari $x_{1}$ va "
    r"$x_{2}$ bo'lsa, $x_{1}^{3}-4x_{2}^{2}+19$ ning qiymatini "
    r"toping.",
    _ESS % (r"x^{3}-9x^{2}+11x-1=0", r"S^{4}-18S^{2}-8S"),
    _ESS % (r"x^{3}-4x^{2}+4x-1=0", r"S^{4}-8S^{2}-8S"),
]

# ── 376-bet, 144--145 ─────────────────────────────────────────
_ABC = (r"$%s$ tenglama ildizlari $a$, $b$, $c$ bo'lsa, "
        r"$(a+b)^{3}+(b+c)^{3}+(c+a)^{3}$ ning qiymatini toping.")
MASALALAR += [
    _ABC % r"x^{3}-10x+3=0",
    _ABC % r"8x^{3}-14x+6=0",
]

JAMI = 145
IQTIDORLI = 131

KALIT = [
    r"$x^{2}-12x+11=0$",
    r"$x^{2}-\tfrac{5}{3}x+\tfrac{1}{3}=0$",
    r"$x^{2}+5x-4=0$",
    r"$x^{2}-2x+2{,}4=0$",
    r"$x^{2}+\tfrac{b}{a}x+\tfrac{c}{a}=0$",
    r"$x_{1}+x_{2}=5$; $x_{1}x_{2}=4$",
    r"$x_{1}+x_{2}=-11$; $x_{1}x_{2}=24$",
    r"$x_{1}+x_{2}=3{,}5$; $x_{1}x_{2}=1{,}5$",
    r"$x_{1}+x_{2}=-4$; $x_{1}x_{2}=-3$",
    r"$x_{1}+x_{2}=3{,}5$; $x_{1}x_{2}=2$",
    r"$1;\,6$", r"$5;\,7$", r"$-2;\,-4$", r"$5;\,-4$",
    r"$7;\,-5$", r"$10;\,-5$", r"$2;\,8$", r"$9;\,-2$",
    r"$2;\,0{,}5$", r"$3;\,\tfrac{1}{3}$",
    r"$-3$", r"$-8$", r"$4$", r"$-6$", r"$4$",
    r"$2$", r"$\tfrac{3}{4}$", r"$3$", r"$3$", r"$-4$",
    r"$3$", r"$8$", r"$5$", r"$5$", r"$8$",
    r"$6$", r"$7$", r"$44$", r"$51$", r"$\tfrac{25}{4}$",
    r"$7$", r"$6$", r"$-3$", r"$-5$", r"$-\tfrac{11}{4}$",
    r"$-14$", r"$18$", r"$-185$", r"$54$", r"$-\tfrac{45}{8}$",
    r"$-4$", r"$-16$", r"$9$", r"$-\tfrac{17}{2}$",
    r"$-\tfrac{20}{3}$",
    r"$\tfrac{6}{7}$", r"$-\tfrac{1}{4}$", r"$\tfrac{1}{14}$",
    r"$-\tfrac{1}{9}$", r"$-1$",
    r"$-\tfrac{9}{17}$", r"$\tfrac{9}{16}$",
    r"$-\tfrac{12}{25}$", r"$-\tfrac{3}{13}$", r"$-3$",
    r"$\sqrt{6}$", r"$\tfrac{\sqrt{13}}{2}$", r"$4$",
    r"$\pm2$", r"$\pm\sqrt{3}$",
    r"$x^{2}-7x+10=0$", r"$x^{2}+2x-3=0$", r"$x^{2}-9x+14=0$",
    r"$x^{2}-2x-1=0$", r"$x^{2}-4x+1=0$", r"$x^{2}+2x-1=0$",
    r"$x^{2}+4x-14=0$", r"$21x^{2}-10x+1=0$",
    r"$5x^{2}+6x+1=0$", r"$10x^{2}+12x+1=0$",
    r"$x^{2}+15x+50=0$", r"$x^{2}-9x+20=0$",
    r"$5x^{2}+7x-6=0$",
    r"$x^{2}-16x+60=0$", r"$x^{2}+24x+128=0$",
    r"$5x^{2}-24x+28=0$", r"$x^{2}+7x-10=0$",
    r"$x^{2}-17x+72=0$", r"$x^{2}+10x-11=0$",
    r"$2x^{2}-25x+77=0$", r"$3x^{2}-20x+33=0$",
    r"$3x^{2}-24x+16=0$", r"$6x^{2}+45x-25=0$",
    r"$6x^{2}-25x+25=0$", r"$10x^{2}+21x-9=0$",
    r"$-2$", r"$-5{,}5$", r"$12$", r"$\tfrac{3}{4}$", r"$3$",
    r"$\tfrac{3}{2}$", r"$-6$", r"$\tfrac{1}{100}$", r"$3$",
    r"$-\tfrac{2}{7}$", r"$1$", r"$\tfrac{1}{6}$", r"$0$",
    r"$-4$", r"$8$", r"$15$", r"$\tfrac{31}{9}$",
    r"$\tfrac{29}{4}$", r"$-2{,}5$", r"$-\tfrac{4}{9}$",
    r"$-\tfrac{1}{3}$", r"$-2$", r"$0$", r"$0$", r"$2$",
    r"$3$", r"$6$", r"$2$", r"$98$", r"$-\tfrac{165}{4}$",
    r"$\tfrac{\sqrt{129}}{2}$", r"$5\sqrt{73}$", r"$-26$; $-26$",
    r"$\tfrac{174}{25}$", r"$-\tfrac{117}{2}$",
    r"---", r"$18$", r"$35$", r"$6$", r"$4{,}5$",
    r"$9$; $-1$", r"$-4$; $16$", r"$1$; $-\tfrac{1}{7}$",
    r"$0$", r"$2$", r"$0$", r"$-37$", r"$0$",
    r"$9$", r"$\tfrac{9}{4}$",
]

KICHIK: dict[int, str] = {}
KICHIK.update({n: r"\small" for n in (92, 93, 94, 95, 103, 104, 105,
                                      122, 123, 125, 128, 131,
                                      132, 133, 135, 138)})

BOSH = r"""%% ===============================================================
%%  IDC "1-KITOB" - 29-MAVZU
%%  "Viyet teoremasi"
%%  (362-377-betlar, 145 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg_bob29_asl.py
%%
%%  131--145-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.
%%
%%  Kompilyatsiya:  xelatex IDC_alg_29-mavzu_asl.tex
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
              29.\ VIYET TEOREMASI}
\fancyfoot[C]{\color{kul}\naz\footnotesize\thepage}

\newcommand{\masala}[1]{%
  \needspace{4\baselineskip}%
  \par\vspace{1.6mm}\noindent
  {\color{brand}\naz\footnotesize\textbf{#1.}}\ \ignorespaces}

\newcommand{\guruh}[1]{%
  \par\vspace{3mm}\noindent
  {\color{brand}\naz\small\textbf{#1}}\par\vspace{0.5mm}}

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


def masalalar() -> list[tuple[int, str]]:
    return list(enumerate(MASALALAR, 1))


def main() -> int:
    m = masalalar()
    raqamlar = [x[0] for x in m]
    if raqamlar != list(range(1, JAMI + 1)):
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
    print("Yozildi: %s" % CHIQISH.relative_to(ILDIZ))
    print("  masala: %d" % len(m))
    print("  javob kaliti: %d ta" % len(KALIT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
