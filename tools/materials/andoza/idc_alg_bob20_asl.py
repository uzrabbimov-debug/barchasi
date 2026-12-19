# -*- coding: utf-8 -*-
"""IDC "1-kitob" 20-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Algebraik kasrlar (2-qism)", 229--239-bet, 85 masala.
Javob kaliti kitobning 238--239-betlaridan ko'chirilgan.

Mavzuda chizma yo'q.

    python tools/materials/andoza/idc_alg_bob20_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC_alg_20-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 20, 229, 239, 85
NOM = "Algebraik kasrlar (2-qism)"

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi shu masaladan
# oldin turadi (236-bet).
IQTIDORLI = 73


def _m(s: str) -> str:
    """Kasr vergulini matematik rejimga moslaydi."""
    belgi = "\x00"
    s = s.replace("\\,", belgi)
    s = s.replace(",", "{,}")
    return "$" + s.replace(belgi, "\\,") + "$"


# --- 1-20. Soddalashtiring. -------------------------------------
SODDA1 = [
    r"\left(\dfrac{x}{y}-\dfrac{y}{x}\right):"
    r"\left(\dfrac{1}{x}-\dfrac{1}{y}\right)",
    r"\left(\dfrac{1}{y}-\dfrac{1}{x}\right):"
    r"\left(\dfrac{1}{x}+\dfrac{1}{y}\right)",
    r"\left(\dfrac{y}{x}-\dfrac{x}{y}\right):"
    r"\left(\dfrac{1}{x}+\dfrac{1}{y}\right)",
    r"\left(\dfrac{1}{x-y}+\dfrac{x-3y}{x^{2}-y^{2}}\right)\cdot"
    r"\left(\dfrac{1}{x}+\dfrac{1}{y}\right)",
    r"\left(\dfrac{4}{a+b}-\dfrac{a-7b}{a^{2}-b^{2}}\right)\cdot"
    r"\left(\dfrac{1}{b^{2}}-\dfrac{1}{a^{2}}\right)",
    r"\left(\dfrac{y}{x+y}+\dfrac{x-y}{y}\right):"
    r"\left(\dfrac{y}{x-y}+\dfrac{x+y}{y}\right)",
    r"\left(\dfrac{x+y}{x-y}+\dfrac{x-y}{x+y}\right)\cdot"
    r"\left(1-\dfrac{2y^{2}}{x^{2}+y^{2}}\right)",
    r"\left(\dfrac{a}{a-b}-\dfrac{a^{2}+b^{2}}{a^{2}-b^{2}}\right)"
    r"\cdot(a+b)",
    r"\left(\dfrac{1}{x+5y}-\dfrac{1}{5y-x}\right):"
    r"\dfrac{x}{x^{2}-25y^{2}}",
    r"\left(\dfrac{1}{x+4y}+\dfrac{1}{4y-x}\right):"
    r"\dfrac{y}{x^{2}-16y^{2}}",
    r"\left(\dfrac{x^{2}-y^{2}}{x-y}-\dfrac{x^{3}-y^{3}}{x^{2}-y^{2}}"
    r"\right)\cdot\left(\dfrac{1}{x}+\dfrac{1}{y}\right)",
    r"\left(\dfrac{b}{a+b}+\dfrac{a^{2}+b^{2}}{a^{2}-b^{2}}\right)\cdot"
    r"\dfrac{ab-b^{2}}{a}",
    r"\dfrac{\dfrac{1}{a+b}-\dfrac{1}{a-b}}{\dfrac{3b}{a-b}}",
    r"\dfrac{\dfrac{2}{a+b}+\dfrac{2}{a-b}}{\dfrac{4a}{a-b}}",
    r"\dfrac{\dfrac{1}{a+b}+\dfrac{2}{a-b}}{\dfrac{3a+b}{a+b}}",
    r"\left(\dfrac{x^{2}-y^{2}}{x-y}+\dfrac{x^{3}+y^{3}}{x^{2}-y^{2}}"
    r"\right)\cdot\left(\dfrac{1}{x}-\dfrac{1}{y}\right)",
    r"\dfrac{x^{3}-4x}{x^{2}+4x+4}\cdot"
    r"\left(\dfrac{2}{x-2}-\dfrac{1}{x}\right)",
    r"\dfrac{x^{3}-9x}{x^{2}+6x+9}\cdot"
    r"\left(\dfrac{2}{x-3}-\dfrac{1}{x}\right)",
    r"\dfrac{x^{3}-9x}{2x^{2}+6x}\cdot"
    r"\left(\dfrac{1}{x-3}-\dfrac{1}{x+3}\right)",
    r"\left(\dfrac{1}{x(x+1)}-\dfrac{1}{(x+1)(x+2)}\right)\cdot"
    r"\dfrac{x^{2}+2x}{2}",
]

# --- 21-44. Soddalashtiring. ------------------------------------
SODDA2 = [
    r"\left(\dfrac{1}{(x+1)(x+2)}+\dfrac{1}{(x+2)(x+3)}\right):"
    r"\dfrac{2}{x+1}",
    r"\left(\dfrac{a+3}{a^{2}+a}+\dfrac{1}{a+1}\right):"
    r"\dfrac{4a+6}{a+1}",
    r"\left(\dfrac{1}{a-2}+\dfrac{4}{4-a^{2}}\right):"
    r"\left(a+\dfrac{1}{a+2}\right)",
    r"\left(a-\dfrac{2+a^{2}}{a-1}\right):\dfrac{a^{2}+4a+4}{a^{2}-1}",
    r"\left(\dfrac{2a}{a+2}-\dfrac{3a}{a^{2}+4a+4}\right):"
    r"\dfrac{2a^{2}+a}{a^{2}-4}",
    r"\left(\dfrac{3}{a+3}-\dfrac{5a}{a^{2}+6a+9}\right)\cdot"
    r"\dfrac{a+3}{2a-9}+\dfrac{1}{a+3}",
    r"\left(m^{3}-\dfrac{1+m^{6}}{m^{3}+1}\right):"
    r"\dfrac{m^{2}+m+1}{m^{2}-m+1}",
    r"\left(\dfrac{(a+2)^{2}-4}{a^{2}+3a}\right)^{-1}\cdot"
    r"\dfrac{a+4}{a^{2}-9}+\dfrac{2-a}{a-3}",
    r"\left(\dfrac{(a+3)^{2}-9}{a^{2}+2a}\right)^{-1}\cdot"
    r"\left(\dfrac{a+6}{a^{2}-4}\right)-\dfrac{3-a}{a-2}",
    r"\left(\dfrac{(a-4)^{2}-16}{a^{2}-4a}\right)^{-1}\cdot"
    r"\left(\dfrac{a-8}{a^{2}-16}\right)-\dfrac{a+5}{a+4}",
    r"\dfrac{a^{-2}-b^{-2}}{a^{3}-b^{3}}\cdot\left(a^{2}+ab+b^{2}\right)",
    r"\dfrac{a^{-2}-b^{-2}}{a^{-1}-b^{-1}}",
    r"\left(a^{-1}+b^{-1}\right)\cdot"
    r"\dfrac{(a+b)^{2}-\left(a^{2}+b^{2}\right)}{a^{2}-b^{2}}",
    r"\dfrac{\left(a^{-2}b+ab^{-2}\right)^{-1}}"
    r"{\left(a^{-2}-a^{-1}b^{-1}+b^{-2}\right)^{-1}}\cdot b^{-1}-"
    r"\dfrac{b^{-1}}{a+b}",
    r"\dfrac{\left(a^{2}b^{-1}+a^{-1}b^{2}\right)^{-1}}"
    r"{\left(a-b+a^{-1}b^{2}\right)^{-1}}+\dfrac{a}{a+b}",
    r"\dfrac{\left(a^{2}b^{-1}-a^{-1}b^{2}\right)^{-1}}"
    r"{\left(\dfrac{a}{b}+1+\dfrac{b}{a}\right)^{-1}}:a^{-1}-"
    r"\dfrac{b}{a-b}",
    r"\dfrac{x^{-3}-y^{-3}}{x^{2}+xy+y^{2}}\cdot"
    r"\dfrac{x^{2}\cdot y^{2}}{x-y}",
    r"\dfrac{x^{-3}-8}{x^{-2}+2x^{-1}+4}",
    r"\dfrac{1-a^{-1}+a^{-2}}{1-a+a^{2}}",
    r"\dfrac{2-3a^{-2}+2a}{2a^{3}-3a+2a^{4}}",
    r"\left(\dfrac{1}{x+y}+\dfrac{x-y}{x^{2}-xy+y^{2}}\right):"
    r"\left(\dfrac{4x^{2}-y^{2}}{x^{3}y+y^{4}}\right)",
    r"\left(\dfrac{3}{1-a^{2}}-\dfrac{3}{(a-1)^{2}}\right)\cdot"
    r"(a-1)^{2}-\dfrac{6}{1+a}",
    r"\left(\dfrac{a}{b}+2+\dfrac{b}{a}\right):"
    r"\left(\dfrac{1}{a^{3}}+\dfrac{3}{a^{2}b}+\dfrac{3}{ab^{2}}"
    r"+\dfrac{1}{b^{3}}\right)",
    r"\left(\dfrac{a}{1-\dfrac{b^{2}}{a^{2}}}-"
    r"\dfrac{b}{\dfrac{a^{2}}{b^{2}}-1}\right):"
    r"\left(\dfrac{1}{a^{2}}+\dfrac{1}{ab}+\dfrac{1}{b^{2}}\right)",
]

# --- 45-48. Hisoblang. ------------------------------------------
HISOB = [
    r"\left(\dfrac{1,9}{2,9}-\dfrac{2,9}{1,9}\right):"
    r"\left(\dfrac{1}{1,9}+\dfrac{1}{2,9}\right)",
    r"\dfrac{\dfrac{1}{1,7^{3}}+8}{\dfrac{1}{2,89}-\dfrac{2}{1,7}+4}",
    r"\dfrac{2,1^{3}-1,1^{3}}{6,3^{2}+6,3\cdot 3,3+3,3^{2}}",
    r"\dfrac{(3,5-1,5)^{2}+3,5\cdot 1,5}{0,7^{3}+0,3^{3}}",
]

# --- 49-62. Matnli masalalar. -----------------------------------
MATN = [
    r"$m+\dfrac{1}{m}=9$ bo'lsa, $\dfrac{m^{-2}-m}{m^{-1}-1}$ ning "
    r"qiymatini toping.",
    r"$m+\dfrac{1}{m}=7$ bo'lsa, $\dfrac{m^{-2}-m}{m^{-1}-1}$ ning "
    r"qiymatini toping.",
    r"$\left(\dfrac{a}{bc}+\dfrac{b}{ca}+\dfrac{c}{ab}+\dfrac{2}{a}"
    r"+\dfrac{2}{b}+\dfrac{2}{c}\right):\left(\dfrac{1}{ab}"
    r"+\dfrac{1}{bc}+\dfrac{1}{ca}\right)^{2}$ ning qiymatini "
    r"$a=0{,}(21)$; $b=\dfrac{2}{7}$ va $c=33$ bo'lganda hisoblang.",
    r"$\left(\dfrac{a}{bc}+\dfrac{b}{ca}+\dfrac{c}{ab}+\dfrac{2}{a}"
    r"+\dfrac{2}{b}+\dfrac{2}{c}\right):\left(\dfrac{1}{ab}"
    r"+\dfrac{1}{bc}+\dfrac{1}{ca}\right)^{2}$ ning qiymatini "
    r"$a=\dfrac{1}{12}$; $b=4$ va $c=6$ bo'lganda hisoblang.",
    r"$a,b,c$ haqiqiy sonlar uchun $abc=8$ bo'lsa, "
    r"$\left(a-\dfrac{4}{bc}\right)\cdot\left(b-\dfrac{2}{ac}\right)"
    r"\cdot\left(c+\dfrac{4}{ab}\right)$ ning qiymatini toping.",
    r"$a,b,c$ haqiqiy sonlar uchun $abc=9$ bo'lsa, "
    r"$\left(a-\dfrac{3}{bc}\right)\cdot\left(b-\dfrac{6}{ac}\right)"
    r"\cdot\left(c+\dfrac{3}{ab}\right)$ ning qiymatini toping.",
    r"$\left(\dfrac{1}{1-x}-\dfrac{1}{1+x}-\dfrac{2x}{1+x^{2}}"
    r"-\dfrac{4x^{3}}{1+x^{4}}\right)\cdot"
    r"\left(\dfrac{1}{x^{8}}-1\right)$ ning qiymatini $x=16$ "
    r"bo'lganda hisoblang.",
    r"$\left(\dfrac{1}{2-x}-\dfrac{1}{x+2}-\dfrac{2x}{4+x^{2}}"
    r"-\dfrac{4x^{3}}{16+x^{4}}\right)"
    r"\left(1-\dfrac{256}{x^{8}}\right)$ ning qiymatini $x=32$ "
    r"bo'lganda hisoblang.",
    r"Agar $x+y=2$, $xy=-1$ bo'lsa, "
    r"$\left(x-\dfrac{1}{y}\right)^{2}+\left(y-\dfrac{1}{x}\right)^{2}$ "
    r"ning qiymatini toping.",
    r"Agar $x+y=3$, $xy=-2$ bo'lsa, "
    r"$\left(x+\dfrac{1}{y}\right)^{2}+\left(y+\dfrac{1}{x}\right)^{2}$ "
    r"ning qiymatini toping.",
    r"$\dfrac{x^{2}+mx-8}{x^{2}-4}$ kasr qisqaradigan barcha $m$ "
    r"butun sonlarni toping.",
    r"$\dfrac{x^{2}+mx+12}{x^{2}-9}$ kasr qisqaradigan barcha $m$ "
    r"butun sonlarni toping.",
    r"$\dfrac{x^{2}+mx-3}{x^{2}-1}$ kasr qisqaradigan barcha $m$ "
    r"butun sonlarni toping.",
    r"$\dfrac{x^{2}+mx+12}{x^{3}-x^{2}-4x+4}$ kasr qisqaradigan "
    r"barcha $m$ butun sonlarni toping.",
]

# --- 63-72. Teleskoplanuvchi yig'indilar. -----------------------
YIGINDI = [
    r"\dfrac{1}{2\cdot 3}+\dfrac{1}{3\cdot 4}+\dfrac{1}{4\cdot 5}"
    r"+\ldots+\dfrac{1}{14\cdot 15}",
    r"\dfrac{1}{5\cdot 6}+\dfrac{1}{6\cdot 7}+\dfrac{1}{7\cdot 8}"
    r"+\ldots+\dfrac{1}{99\cdot 100}",
    r"\dfrac{1}{10\cdot 11}+\dfrac{1}{11\cdot 12}+\dfrac{1}{12\cdot 13}"
    r"+\ldots+\dfrac{1}{999\cdot 1000}",
    r"\dfrac{1}{2\cdot 5}+\dfrac{1}{5\cdot 8}+\dfrac{1}{8\cdot 11}"
    r"+\ldots+\dfrac{1}{197\cdot 200}",
    r"\dfrac{1}{4\cdot 8}+\dfrac{1}{8\cdot 12}+\dfrac{1}{12\cdot 16}"
    r"+\ldots+\dfrac{1}{96\cdot 100}",
    r"\dfrac{3}{2\cdot 5}+\dfrac{3}{5\cdot 8}+\dfrac{3}{8\cdot 11}"
    r"+\ldots+\dfrac{3}{95\cdot 98}",
    r"\dfrac{5}{1\cdot 4}+\dfrac{5}{4\cdot 7}+\dfrac{5}{7\cdot 10}"
    r"+\ldots+\dfrac{5}{148\cdot 151}",
    r"\dfrac{11}{3\cdot 6}+\dfrac{11}{6\cdot 9}+\dfrac{11}{9\cdot 12}"
    r"+\ldots+\dfrac{11}{327\cdot 330}",
    r"\dfrac{3}{4}+\dfrac{5}{1\cdot 7}+\dfrac{5}{7\cdot 13}"
    r"+\dfrac{5}{13\cdot 19}+\ldots+\dfrac{5}{91\cdot 97}",
    r"\dfrac{1}{1\cdot 5}+\dfrac{1}{5\cdot 9}+\dfrac{1}{9\cdot 13}"
    r"+\dfrac{1}{13\cdot 17}+\ldots+\dfrac{1}{161\cdot 165}",
]

# --- 73-85. Iqtidorli o'quvchilar uchun. ------------------------
IQT = [
    r"$\dfrac{\left(\dfrac{1}{a}+\dfrac{1}{b}-\dfrac{c}{ab}\right)"
    r"(a+b+c)}{\dfrac{1}{a^{2}}+\dfrac{1}{b^{2}}+\dfrac{2}{ab}"
    r"-\dfrac{c^{2}}{a^{2}b^{2}}}$ ning qiymatini $a=10{,}4$, "
    r"$b=\dfrac{5}{26}$, $c=0{,}124$ bo'lganda hisoblang.",
    r"$\dfrac{\dfrac{1}{a^{2}}+\dfrac{1}{b^{2}}+\dfrac{2}{ab}"
    r"-\dfrac{c^{2}}{a^{2}b^{2}}}{\left(\dfrac{c}{ab}-\dfrac{1}{a}"
    r"-\dfrac{1}{b}\right)(a+b+c)}$ ifodaning qiymatini "
    r"$a=2{,}4$; $b=\dfrac{5}{6}$ bo'lganda hisoblang.",
    r"Agar $a+b+c=8$ va $\dfrac{1}{a}+\dfrac{1}{b}+\dfrac{1}{c}"
    r"=\dfrac{3}{2}$ bo'lsa, $\dfrac{b+c}{a}+\dfrac{a+c}{b}"
    r"+\dfrac{a+b}{c}$ ning qiymatini toping.",
    r"Agar $a+b+c=12$ va $\dfrac{1}{a}+\dfrac{1}{b}+\dfrac{1}{c}"
    r"=\dfrac{25}{6}$ bo'lsa, $\dfrac{b+c}{a}+\dfrac{a+c}{b}"
    r"+\dfrac{a+b}{c}$ ning qiymatini toping.",
    r"Agar $a+b+c=12$ va $\dfrac{1}{a+b}+\dfrac{1}{b+c}"
    r"+\dfrac{1}{c+a}=\dfrac{1}{2}$ bo'lsa, $\dfrac{c}{a+b}"
    r"+\dfrac{a}{b+c}+\dfrac{b}{c+a}$ ning qiymatini toping.",
    r"Agar $a+b+c=6$ va $\dfrac{1}{a+b}+\dfrac{1}{b+c}"
    r"+\dfrac{1}{c+a}=\dfrac{13}{12}$ bo'lsa, $\dfrac{c}{a+b}"
    r"+\dfrac{a}{b+c}+\dfrac{b}{c+a}$ ning qiymatini toping.",
    r"Agar $\dfrac{a}{b+c-a}=\dfrac{b}{a+c-b}=\dfrac{c}{a+b-c}$ "
    r"bo'lsa, $\dfrac{(a+b)(b+c)(c+a)}{abc}$ ifodaning barcha "
    r"qiymatlarini toping.",
    r"Agar $\dfrac{1}{a}+\dfrac{1}{b}+\dfrac{1}{c}=\dfrac{1}{a+b+c}$ "
    r"bo'lsa, $\dfrac{1}{a^{3}}+\dfrac{1}{b^{3}}+\dfrac{1}{c^{3}}"
    r"-\dfrac{1}{a^{3}+b^{3}+c^{3}}$ ning qiymatini toping.",
    r"Agar $xyz=1$ bo'lsa, $\dfrac{1}{xy+y+1}+\dfrac{1}{yz+z+1}"
    r"+\dfrac{1}{xz+x+1}$ ning qiymatini toping.",
    r"Agar $xyz=1$ bo'lsa, $\dfrac{xy}{xy+y+1}+\dfrac{yz}{yz+z+1}"
    r"+\dfrac{zx}{zx+x+1}$ ning qiymatini toping.",
    r"Agar $abc=1$ bo'lsa, $\dfrac{1}{a^{2}b+b^{2}a+1}"
    r"+\dfrac{1}{a^{2}c+c^{2}a+1}+\dfrac{1}{b^{2}c+c^{2}b+1}$ ning "
    r"qiymatini toping.",
    r"Agar $\dfrac{a}{bc}+\dfrac{b}{ac}+\dfrac{c}{ab}=\dfrac{1}{a}"
    r"+\dfrac{1}{b}+\dfrac{1}{c}$ bo'lsa, $\dfrac{a+b}{c}"
    r"+\dfrac{b+c}{a}+\dfrac{c+a}{b}$ ning qiymatini toping.",
    r"Agar $\dfrac{a}{bc}+\dfrac{b}{ac}+\dfrac{c}{ab}=\dfrac{1}{a}"
    r"+\dfrac{1}{b}+\dfrac{1}{c}$ bo'lsa, $\dfrac{a}{b+c}"
    r"+\dfrac{b}{a+c}+\dfrac{c}{b+a}$ ning qiymatini toping.",
]


def masalalar() -> list[tuple[int, str]]:
    m: list[tuple[int, str]] = []
    n = 0

    def qosh(matn: str) -> None:
        nonlocal n
        n += 1
        m.append((n, matn))

    for x in SODDA1:                                    # 1-20
        qosh(_m(x))
    for x in SODDA2:                                    # 21-44
        qosh(_m(x))
    for x in HISOB:                                     # 45-48
        qosh(_m(x))
    for x in MATN:                                      # 49-62
        qosh(x)
    for x in YIGINDI:                                   # 63-72
        qosh(_m(x))
    for x in IQT:                                       # 73-85
        qosh(x)
    return m


# Kitobning 238--239-betlaridagi JAVOBLAR bo'limi.
KALIT = [
    "$-(x+y)$", r"$\dfrac{x-y}{x+y}$", "$y-x$", r"$\dfrac{2}{xy}$",
    r"$\dfrac{3(a+b)}{a^{2}b^{2}}$", r"$\dfrac{x-y}{x+y}$", "$2$",
    "$b$", "$2$", "$-8$", "$1$", "$b$",
    r"$\dfrac{-2}{3(a+b)}$", r"$\dfrac{1}{a+b}$",
    r"$\dfrac{1}{a-b}$", r"$\dfrac{y-2x}{y}$", "$1$", "$1$",
    r"$\dfrac{3}{x+3}$", r"$\dfrac{1}{x+1}$", r"$\dfrac{1}{x+3}$",
    r"$\dfrac{1}{2a}$", r"$\dfrac{1}{(a+1)^{2}}$",
    r"$-\dfrac{a+1}{a+2}$", r"$\dfrac{a-2}{a+2}$", "$0$",
    r"$\dfrac{m-1}{m+1}$", "$-1$", "$1$", "$-1$",
    r"$\dfrac{a+b}{a^{2}b^{2}}$", r"$\dfrac{a+b}{ab}$",
    r"$\dfrac{2}{a-b}$", "$0$", "$1$", "$1$", r"$\dfrac{1}{xy}$",
    r"$\dfrac{1-2x}{x}$", r"$\dfrac{1}{a^{2}}$",
    r"$\dfrac{1}{a^{3}}$", r"$\dfrac{xy}{2x+y}$", "$-6$",
    r"$\dfrac{a^{2}b^{2}}{a+b}$", r"$\dfrac{a^{2}b^{2}}{a+b}$",
    "$-1$", r"$\dfrac{44}{17}$", r"$\dfrac{1}{9}$", "$25$", "$10$",
    "$8$", "$2$", "$2$", "$4{,}5$", r"$\dfrac{8}{3}$", "$0{,}5$",
    r"$-\dfrac{1}{4}$", "$24$", r"$\dfrac{13}{4}$", r"$2;\ -2$",
    r"$-7;\ 7$", r"$2;\ -2$", r"$-8;\ 8;\ -13$",
    r"$\dfrac{13}{30}$", r"$\dfrac{19}{100}$", r"$\dfrac{99}{1000}$",
    r"$\dfrac{33}{200}$", r"$\dfrac{3}{50}$", r"$\dfrac{24}{49}$",
    r"$1\dfrac{99}{151}$", r"$1\dfrac{19}{90}$",
    r"$1\dfrac{223}{388}$", r"$\dfrac{41}{165}$", "$2$",
    r"$-\dfrac{1}{2}$", "$9$", "$47$", "$3$", r"$\dfrac{7}{2}$",
    r"$-1;\ 8$", "$0$", "$1$", "$1$", "$1$", "$6$",
    r"$\dfrac{3}{2}$",
]

BOSH = r"""%% ===============================================================
%%  IDC "1-KITOB" - 20-MAVZU
%%  "Algebraik kasrlar (2-qism)"
%%  (229-239-betlar, 85 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg_bob20_asl.py
%%
%%  73--85-masalalar kitobda "Iqtidorli o'quvchilar uchun"
%%  sarlavhasi ostida turadi. Mavzuda chizma yo'q.
%%
%%  Kompilyatsiya:  xelatex IDC_alg_20-mavzu_asl.tex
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
              20.\ ALGEBRAIK KASRLAR (2-QISM)}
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

# Ustun eniga sig'maydigan uzun ifodalar: mazmun o'zgarmaydi,
# faqat shrift bir pog'ona kichrayadi.
KICHIK: dict[int, str] = {51: r"\small", 52: r"\small", 56: r"\small"}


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
        if no in KICHIK:
            matn = "{%s %s}" % (KICHIK[no], matn)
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
