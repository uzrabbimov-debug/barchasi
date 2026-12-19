# -*- coding: utf-8 -*-
"""IDC "1-kitob" 18-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Ko'paytuvchilarga ajratish (2-qism)", 202--214-bet,
128 masala. Javob kaliti kitobning 213--214-betlaridan AYNAN
ko'chirilgan.

SKAN NUQSONI: kitobning 203-beti (18--31-masalalar) PDF ga
tushmagan — PDF da 202-betdan keyin darrov 204-bet keladi. O'sha
14 masala SHARTI yo'q; javoblari esa kalitda bor va ko'chirilgan.
Shart to'qib yozilmaydi, shuning uchun 18--31 o'rniga izoh
qo'yildi. Qog'oz kitobning 203-beti topilganda shu ro'yxatga
qo'shiladi.

Mavzuda chizma yo'q.

    python tools/materials/andoza/idc_alg_bob18_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC_alg_18-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 18, 202, 214, 128
NOM = "Ko'paytuvchilarga ajratish (2-qism)"

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi shu masaladan
# oldin turadi (211-bet).
IQTIDORLI = 113

# Skanga tushmagan 203-betdagi masalalar.
YOQ_BET = set(range(18, 32))
YOQ_MATN = (r"\textit{\small(kitobning 203-beti skanga tushmagan — "
            r"shart yo'q; javobi kalitda bor)}")


def _m(s: str) -> str:
    """Kasr vergulini matematik rejimga moslaydi."""
    belgi = "\x00"
    s = s.replace("\\,", belgi)
    s = s.replace(",", "{,}")
    return "$" + s.replace(belgi, "\\,") + "$"


# --- 1-17. Ko'paytuvchilarga ajrating (kvadratlar ayirmasi). ----
KVADRAT = [
    "x^{2}-25",
    "x^{2}-36",
    "16-x^{2}",
    "49-a^{2}",
    "121-b^{2}",
    "a^{2}-4b^{2}",
    "c^{2}-16d^{2}",
    "4x^{2}-y^{2}",
    "49x^{2}-y^{2}",
    "x^{2}-25y^{2}",
    "121x^{2}-144y^{2}",
    r"\tfrac{a^{2}}{4}-\tfrac{b^{2}}{9}",
    r"\tfrac{x^{2}}{16}-y^{2}",
    r"\tfrac{144}{x^{2}}-\tfrac{9}{y^{2}}",
    "1,44a^{2}-0,09b^{2}",
    "(a+b)^{2}-25",
    "(x-y)^{2}-36",
]

# --- 32-93. Ko'paytuvchilarga ajrating (kub va guruhlash). ------
KUB = [
    "27a^{3}-27a^{2}b+9ab^{2}-b^{3}",
    "8a^{6}+12a^{4}+6a^{2}+1",
    r"\tfrac{a^{3}}{8}+\tfrac{3a^{2}}{4}+\tfrac{3a}{2}+1",
    "-1+3ab-3a^{2}b^{2}+a^{3}b^{3}",
    "a^{3}+b^{3}",
    "a^{3}-b^{3}",
    "x^{3}-8",
    "27+x^{3}",
    "8-125a^{3}",
    r"\tfrac{x^{3}}{8}-1",
    "8a^{3}-125b^{3}",
    "216m^{3}+27n^{3}",
    "343a^{3}+27b^{3}",
    r"a^{3}-\tfrac{1}{27}",
    r"\tfrac{x^{3}}{125}-\tfrac{y^{3}}{8}",
    "x^{6}-y^{3}",
    "a^{9}+b^{6}",
    "27m^{6}+8n^{3}",
    "x^{21}-1",
    "a^{2}+2ab+b^{2}-1",
    "x^{2}+y^{2}+2xy-4",
    "m^{2}+4mn+4n^{2}-p^{2}",
    "4x^{2}+8xy+4y^{2}-9z^{2}",
    "x^{2}+2xy+(y-3)(y+3)",
    "x^{4}+x^{2}+1",
    "a^{4}+9a^{2}+25",
    "a^{4}+4",
    "x^{4}+x^{2}y^{2}+y^{4}",
    "a^{2}-b^{2}-c^{2}+2bc",
    "a^{5}-a",
    "4a^{3}-a",
    "a-9a^{5}",
    "ab^{4}-2a^{3}b^{3}+a^{5}b^{2}",
    r"a^{2}\,(t-1)-b^{2}\,(t-1)",
    r"a^{2}\,(u-2)+b^{2}(2-u)",
    "x^{3}+4x^{2}-9x-36",
    "x^{3}-3x^{2}-9x+27",
    "x^{5}-x^{3}+x^{2}-1",
    "x^{6}-x^{4}-x^{2}+1",
    "a^{5}+a^{2}b^{3}-b^{2}a^{3}-b^{5}",
    "a^{4}-ab^{3}",
    "a^{4}b-b^{4}a",
    "a^{n}-a^{n}b^{4}",
    "a^{n+2}-a^{n}b^{2}",
    "a^{4}-a^{2}b^{2}-a^{2}+b^{2}",
    "a^{5}-a^{3}b^{2}+a^{2}-b^{2}",
    "a^{8}-b^{8}",
    r"\left(a^{2}+4\right)^{2}-16a^{2}",
    r"\left(a^{2}+9\right)^{2}-36a^{2}",
    r"(2x-3y)\left(5x^{2}-3y^{2}\right)"
    r"-(3y-2x)\left(4x^{2}-y^{2}\right)",
    r"(a-b)\left(2a^{2}-3b^{2}\right)"
    r"-(b-a)\left(2b^{2}-a^{2}\right)",
    "a^{7}-a^{4}-2a^{3}+2",
    "a^{5}+b^{8}-a^{3}b^{2}-a^{2}b^{6}",
    "(a+b)(a+b+2)-(a-b)(a-b-2)",
    "(a-b)^{3}+(b-c)^{3}+(c-a)^{3}",
    "(a-2b)^{3}+(2b-c)^{3}+(c-a)^{3}",
    "(a-2)^{3}+(2-b)^{3}+(b-a)^{3}",
    "(x-2y)^{3}+(2y-3z)^{3}+(3z-x)^{3}",
    "(x-3y)^{3}-(z-3y)^{3}+(z-x)^{3}",
    "(a+1)^{3}+(a+2)^{3}-(2a+3)^{3}",
    "(2a-1)^{3}+(4-a)^{3}-(a+3)^{3}",
    r"\left(a^{2}-b^{2}\right)^{3}+\left(b^{2}-c^{2}\right)^{3}"
    r"+\left(c^{2}-a^{2}\right)^{3}",
]

# --- 94-110. Hisoblang. -----------------------------------------
HISOB = [
    r"\dfrac{72^{2}-48^{2}}{120^{2}}",
    r"\dfrac{64^{2}-36^{2}}{100^{2}}",
    r"\dfrac{144^{2}-56^{2}}{200^{2}}",
    r"\dfrac{36^{2}-12^{2}}{27^{2}+2\cdot 27\cdot 21+21^{2}}",
    r"\dfrac{43^{2}-17^{2}}{43^{2}+2\cdot 43\cdot 17+17^{2}}",
    r"\dfrac{51^{2}-2\cdot 51\cdot 29+29^{2}}{51^{2}-29^{2}}",
    r"\dfrac{25^{3}+12^{3}}{37}-25^{2}-12^{2}",
    r"\dfrac{30^{3}+18^{3}}{48}-30^{2}-18^{2}",
    r"\dfrac{41^{3}-9^{3}}{32}-41^{2}-9^{2}",
    r"\dfrac{64^{3}-10^{3}}{54}-64^{2}-10^{2}",
    r"\left(1-\tfrac{1}{2^{2}}\right)\cdot"
    r"\left(1-\tfrac{1}{3^{2}}\right)\cdot"
    r"\left(1-\tfrac{1}{4^{2}}\right)\cdot\ldots\cdot"
    r"\left(1-\tfrac{1}{100^{2}}\right)",
    r"\left(1-\tfrac{1}{3^{2}}\right)\cdot"
    r"\left(1-\tfrac{1}{4^{2}}\right)\cdot"
    r"\left(1-\tfrac{1}{5^{2}}\right)\cdot\ldots\cdot"
    r"\left(1-\tfrac{1}{100^{2}}\right)",
    r"\left(1-\tfrac{1}{4^{2}}\right)\cdot"
    r"\left(1-\tfrac{1}{5^{2}}\right)\cdot\ldots\cdot"
    r"\left(1-\tfrac{1}{1000^{2}}\right)",
    r"\left(1-\tfrac{1}{9^{2}}\right)\cdot"
    r"\left(1-\tfrac{1}{10^{2}}\right)\cdot\ldots\cdot"
    r"\left(1-\tfrac{1}{89^{2}}\right)",
    r"\left(1-\tfrac{1}{5^{2}}\right)\cdot"
    r"\left(1-\tfrac{1}{6^{2}}\right)\cdot\ldots\cdot"
    r"\left(1-\tfrac{1}{96^{2}}\right)",
    r"78^{3}+22^{3}+300\cdot 78\cdot 22",
    r"123^{3}-23^{3}-300\cdot 123\cdot 23",
]

# --- 111-112. Shartli qiymat. -----------------------------------
MATN = [
    r"Agar $x=29$ va $y=30$ bo'lsa, $x^{3}+y^{3}-x^{2}y-y^{2}x$ "
    r"ning qiymatini toping.",
    r"Agar $x=10{,}2$ va $y=-9{,}2$ bo'lsa, "
    r"$x^{3}+x^{2}+y^{3}+y^{2}+5xy$ ning qiymatini toping.",
]

# --- 113-128. Iqtidorli o'quvchilar uchun. ---------------------
IQT = [
    r"Ko'paytuvchilarga ajrating: $a^{12}-b^{12}$",
    r"Ko'paytuvchilarga ajrating: $a^{3}+a^{2}+4$",
    r"Ko'paytuvchilarga ajrating: $a^{3}+a^{2}+18$",
    r"Ko'paytuvchilarga ajrating: $a^{3}+4a^{2}-8$",
    r"Ko'paytuvchilarga ajrating: $a^{3}+9a^{2}-54$",
    r"Ko'paytuvchilarga ajrating:\\ $(a+b+c)^{3}-a^{3}-b^{3}-c^{3}$",
    r"Ko'paytuvchilarga ajrating:\\ $a^{3}+b^{3}+c^{3}-3abc$",
    r"Ko'paytuvchilarga ajrating:\\ $x^{3}+3xy+y^{3}-1$",
    r"Ko'paytuvchilarga ajrating:\\ $2x^{3}+x^{2}+x-1$",
    r"Ko'paytuvchilarga ajrating:\\ $(x-y)^{5}+(y-z)^{5}+(z-x)^{5}$",
    r"Ko'paytuvchilarga ajrating:\\ $a^{8}+a^{6}b^{2}+a^{4}b^{4}"
    r"+a^{2}b^{6}+b^{8}$",
    r"Ko'paytuvchilarga ajrating:\\ $x^{2}y^{2}-x^{2}+4xy-y^{2}+1$",
    r"Ko'paytuvchilarga ajrating:\\ $\left(x^{2}+x+1\right)^{2}"
    r"+3x\left(x^{2}+x+1\right)+2x^{2}$",
    r"Ko'paytuvchilarga ajrating:\\ $a^{4}+b^{4}+c^{4}-2a^{2}b^{2}"
    r"-2a^{2}c^{2}-2b^{2}c^{2}$",
    r"Ko'paytuvchilarga ajrating:\\ $(x+1)(x+3)(x+5)(x+7)+15$",
    r"Ko'paytuvchilarga ajrating: $x^{5}+x+1$",
]


def masalalar() -> list[tuple[int, str]]:
    m: list[tuple[int, str]] = []
    n = 0

    def qosh(matn: str) -> None:
        nonlocal n
        n += 1
        m.append((n, matn))

    for x in KVADRAT:                                   # 1-17
        qosh(_m(x))
    for _ in range(len(YOQ_BET)):                       # 18-31
        qosh(YOQ_MATN)
    for x in KUB:                                       # 32-93
        qosh(_m(x))
    for x in HISOB:                                     # 94-110
        qosh(_m(x))
    for x in MATN:                                      # 111-112
        qosh(x)
    for x in IQT:                                       # 113-128
        qosh(x)
    return m


# Kitobning 213--214-betlaridagi JAVOBLAR bo'limi (1-128).
KALIT = [
    "$(x-5)(x+5)$", "$(x-6)(x+6)$", "$(4-x)(4+x)$",
    "$(7-a)(7+a)$", "$(11-b)(11+b)$", "$(a-2b)(a+2b)$",
    "$(c-4d)(c+4d)$", "$(2x-y)(2x+y)$", "$(7x-y)(7x+y)$",
    "$(x-5y)(x+5y)$", "$(11x-12y)(11x+12y)$",
    r"$\left(\tfrac{a}{2}-\tfrac{b}{3}\right)"
    r"\left(\tfrac{a}{2}+\tfrac{b}{3}\right)$",
    r"$\left(\tfrac{x}{4}-y\right)\left(\tfrac{x}{4}+y\right)$",
    r"$9\left(\tfrac{4}{x}-\tfrac{1}{y}\right)"
    r"\left(\tfrac{4}{x}+\tfrac{1}{y}\right)$",
    r"$\tfrac{9}{100}(4a-b)(4a+b)$",
    "$(a+b-5)(a+b+5)$", "$(x-y-6)(x-y+6)$",
    "$(3-a-b)(3+a+b)$", "$(4-x+y)(4+x-y)$",
    "$(11-2x-3y)(11+2x+3y)$", "$(4a-b)(3b-2a)$",
    "$-(5a+b)(a+3b)$", "$3(y-x)(y+x)$", "$(x-4y)(5x+2y)$",
    "$(5m-3n)(5n-m)$", "$(a+2b)^{2}$", "$(a+3b)^{2}$",
    r"$\left(2a-3b^{2}\right)^{2}$", "$(3x-2y)^{2}$",
    r"$\left(4m^{2}+3n^{2}\right)^{2}$", "$(m+n)^{3}$",
    "$(3a-b)^{3}$", r"$\left(2a^{2}+1\right)^{3}$",
    r"$\left(\tfrac{a}{2}+1\right)^{3}$", "$(ab-1)^{3}$",
    r"$(a+b)\left(a^{2}-ab+b^{2}\right)$",
    r"$(a-b)\left(a^{2}+ab+b^{2}\right)$",
    r"$(x-2)\left(x^{2}+2x+4\right)$",
    r"$(3+x)\left(9-3x+x^{2}\right)$",
    r"$(2-5a)\left(4+10a+25a^{2}\right)$",
    r"$\left(\tfrac{x}{2}-1\right)"
    r"\left(\tfrac{x^{2}}{4}+\tfrac{x}{2}+1\right)$",
    r"$(2a-5b)\left(4a^{2}+10ab+25b^{2}\right)$",
    r"$27(2m+n)\left(4m^{2}-2mn+n^{2}\right)$",
    r"$(7a+3b)\left(49a^{2}-21ab+9b^{2}\right)$",
    r"$\left(a-\tfrac{1}{3}\right)"
    r"\left(a^{2}+\tfrac{1}{3}a+\tfrac{1}{9}\right)$",
    r"$\left(\tfrac{x}{5}-\tfrac{y}{2}\right)"
    r"\left(\tfrac{x^{2}}{25}+\tfrac{xy}{10}+\tfrac{y^{2}}{4}"
    r"\right)$",
    r"$\left(x^{2}-y\right)\left(x^{4}+x^{2}y+y^{2}\right)$",
    r"$\left(a^{3}+b^{2}\right)\left(a^{6}-a^{3}b^{2}+b^{4}\right)$",
    r"$\left(3m^{2}+2n\right)\left(9m^{4}-6m^{2}n+4n^{2}\right)$",
    r"$\left(x^{7}-1\right)\left(x^{14}+x^{7}+1\right)$",
    "$(a+b-1)(a+b+1)$", "$(x+y-2)(x+y+2)$",
    "$(m+2n-p)(m+2n+p)$", "$(2x+2y-3z)(2x+2y+3z)$",
    "$(x+y-3)(x+y+3)$",
    r"$\left(x^{2}-x+1\right)\left(x^{2}+x+1\right)$",
    r"$\left(a^{2}+a+5\right)\left(a^{2}-a+5\right)$",
    r"$\left(a^{2}+2a+2\right)\left(a^{2}-2a+2\right)$",
    r"$\left(x^{2}+xy+y^{2}\right)\left(x^{2}-xy+y^{2}\right)$",
    "$(a-b+c)(a+b-c)$",
    r"$a(a-1)(a+1)\left(a^{2}+1\right)$", "$a(2a-1)(2a+1)$",
    r"$a\left(1-3a^{2}\right)\left(1+3a^{2}\right)$",
    r"$ab^{2}\left(b-a^{2}\right)^{2}$",
    "$(a-b)(a+b)(t-1)$", "$(a-b)(a+b)(u-2)$",
    "$(x-3)(x+3)(x+4)$", "$(x-3)^{2}(x+3)$",
    r"$(x-1)(x+1)^{2}\left(x^{2}-x+1\right)$",
    r"$(x-1)^{2}(x+1)^{2}\left(x^{2}+1\right)$",
    r"$(a-b)(a+b)^{2}\left(a^{2}-ab+b^{2}\right)$",
    r"$a(a-b)\left(a^{2}+ab+b^{2}\right)$",
    r"$ab(a-b)\left(a^{2}+ab+b^{2}\right)$",
    r"$a^{n}\left(1+b^{2}\right)(1-b)(1+b)$",
    "$a^{n}(a-b)(a+b)$", "$(a-1)(a+1)(a-b)(a+b)$",
    r"$(a+1)\left(a^{2}-a+1\right)(a-b)(a+b)$",
    r"$\left(a^{4}+b^{4}\right)\left(a^{2}+b^{2}\right)(a+b)(a-b)$",
    "$(a-2)^{2}(a+2)^{2}$", "$(a-3)^{2}(a+3)^{2}$",
    "$(2x-3y)(3x-2y)(3x+2y)$", "$(a-b)^{2}(a+b)$",
    r"$\left(a^{4}-2\right)(a-1)\left(a^{2}+a+1\right)$",
    r"$\left(a-b^{2}\right)\left(a^{2}+ab^{2}+b^{4}\right)"
    r"(a-b)(a+b)$",
    "$4a(b+1)$", "$3(a-b)(b-c)(c-a)$",
    "$3(a-2b)(2b-c)(c-a)$", "$3(a-2)(2-b)(b-a)$",
    "$3(x-2y)(2y-3z)(3z-x)$", "$3(x-3y)(3y-z)(z-x)$",
    "$-3(a+1)(a+2)(2a+3)$", "$3(2a-1)(a-4)(a+3)$",
    "$3(a-b)(a+b)(b-c)(b+c)(c-a)(c+a)$",
    r"$\dfrac{1}{5}$", r"$\dfrac{7}{25}$", r"$\dfrac{11}{25}$",
    r"$\dfrac{1}{2}$", r"$\dfrac{13}{30}$", r"$\dfrac{11}{40}$",
    "$-300$", "$-540$", "369", "640",
    r"$\dfrac{101}{200}$", r"$\dfrac{101}{150}$",
    r"$\dfrac{3003}{4000}$", r"$\dfrac{80}{89}$",
    r"$\dfrac{97}{120}$",
    "1000000", "1000000", "59", "2",
    # Eng uzun javob - ustunga sig'ishi uchun bir pog'ona kichik.
    r"{\tiny $(a-b)(a+b)\left(a^{2}+b^{2}\right)"
    r"\left(a^{2}+ab+b^{2}\right)\left(a^{2}-ab+b^{2}\right)"
    r"\left(a^{4}-a^{2}b^{2}+b^{4}\right)$}",
    r"$(a+2)\left(a^{2}-a+2\right)$",
    r"$(a+3)\left(a^{2}-2a+6\right)$",
    r"$(a+2)\left(a^{2}+2a-4\right)$",
    r"$(a+3)\left(a^{2}+6a-18\right)$",
    "$3(a+b)(b+c)(a+c)$",
    r"$(a+b+c)\left(a^{2}+b^{2}+c^{2}-ab-bc-ac\right)$",
    r"$(x+y-1)\left(1+x+x^{2}+y-xy+y^{2}\right)$",
    r"$(2x-1)\left(x^{2}+x+1\right)$",
    r"$5(x-y)(y-z)(z-x)\left(x^{2}+y^{2}+z^{2}-xy-yz-zx\right)$",
    r"$\left(a^{4}-a^{3}b+a^{2}b^{2}-ab^{3}+b^{4}\right)"
    r"\left(a^{4}+a^{3}b+a^{2}b^{2}+ab^{3}+b^{4}\right)$",
    "$(1+x-y+xy)(1-x+y+xy)$",
    r"$(1+x)^{2}\left(x^{2}+3x+1\right)$",
    "$(a-b-c)(a+b-c)(a-b+c)(a+b+c)$",
    r"$(x+2)(x+6)\left(x^{2}+8x+10\right)$",
    r"$\left(1+x+x^{2}\right)\left(1-x^{2}+x^{3}\right)$",
]


BOSH = r"""%% ===============================================================
%%  IDC "1-KITOB" - 18-MAVZU
%%  "Ko'paytuvchilarga ajratish (2-qism)"
%%  (202-214-betlar, 128 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg_bob18_asl.py
%%
%%  SKAN NUQSONI: kitobning 203-beti (18-31-masalalar) PDF ga
%%  tushmagan. Ularning SHARTI yo'q, javobi kalitda bor.
%%
%%  113--128-masalalar kitobda "Iqtidorli o'quvchilar uchun"
%%  sarlavhasi ostida turadi. Mavzuda chizma yo'q.
%%
%%  Kompilyatsiya:  xelatex IDC_alg_18-mavzu_asl.tex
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
              18.\ KO'PAYTUVCHILARGA AJRATISH (2-QISM)}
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

%% Bu mavzuning javoblari uzun ko'paytmalar - 4 ustunga sig'maydi,
%% shuning uchun kalit 2 ustunda beriladi.
{\footnotesize
\begin{multicols}{2}
\raggedcolumns
\begin{enumerate}[leftmargin=*,itemsep=1.2pt,topsep=0pt]
%s
\end{enumerate}
\end{multicols}}

\end{document}
"""

# Ustun eniga sig'maydigan uzun ifodalar.
KICHIK = {104: r"\footnotesize", 105: r"\footnotesize",
          106: r"\footnotesize", 107: r"\footnotesize",
          108: r"\footnotesize"}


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
    print("  masala: %d (shundan %d tasining sharti skanda yo'q)"
          % (len(m), len(YOQ_BET)))
    print("  javob kaliti: %d ta" % len(KALIT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
