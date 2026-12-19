# -*- coding: utf-8 -*-
"""IDC «Geometriya» 28-bob — "Vektorlar. 2-qism".

Kitobning 349--358-betlari (100 masala) aynan ko'chiriladi: masala
matni va kitobning javob kaliti. Bu bobda chizma yo'q.

94--100-masalalar kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi
ostida turadi.

Yasash:  python tools/materials/andoza/idc_geo_bob28_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = ILDIZ / "oquv_materiallari" / "matematika" / \
    "IDC_geometriya_28-mavzu_asl.tex"
JAMI = 100


def sk(a, b):
    return (r"$\vec a%s$ va $\vec b%s$ vektorlarning skalyar "
            r"ko'paytmasini toping." % (a, b))


def perp(a, b):
    return (r"$m$ ning qanday qiymatlarida $\vec a%s$ va $\vec b%s$ "
            r"vektorlar o'zaro perpendikulyar bo'ladi?" % (a, b))


def burchak_kos(a, b):
    return (r"$\vec a%s$ va $\vec b%s$ vektorlar orasidagi burchakning "
            r"kosinusini toping." % (a, b))


def burchak(a, b):
    return (r"$\vec a%s$ va $\vec b%s$ vektorlar orasidagi burchakni "
            r"toping." % (a, b))


def kol(o, a, b):
    return (r"$%s$ ning qanday qiymatida $\vec a%s$ va $\vec b%s$ "
            r"vektorlar kollinear bo'ladi?" % (o, a, b))


def kol_mn(a, b):
    return (r"$m$ va $n$ ning qanday qiymatlarida $\vec a%s$ va "
            r"$\vec b%s$ vektorlar kollinear bo'ladi?" % (a, b))


def kol_kop(a, s):
    return (r"$\vec a%s$ vektorga kollinear bo'lib, "
            r"$\vec a\cdot\vec b=%s$ shartni qanoatlantiruvchi $\vec b$ "
            r"vektorning koordinatalarini toping." % (a, s))


def birlik_perp(a):
    return (r"$\vec a%s$ vektorga perpendikulyar bo'lgan birlik vektor "
            r"koordinatalarini toping." % a)


MASALALAR = [
    (1, sk("(3;-2)", "(2;1)")),
    (2, sk("(1;4)", "(-3;1)")),
    (3, sk("(4;3)", "(-2;3)")),
    (4, sk("(1;2;-4)", "(3;-1;-1)")),
    (5, sk("(4;-2;3)", "(-2;2;6)")),
    (6, sk("(3;-1;4)", "(-2;-5;1)")),
    (7, sk(r"(\cos 10^\circ;\sin 10^\circ)",
           r"(\cos 10^\circ;\sin 10^\circ)")),
    (8, sk(r"(\cos 15^\circ;\sin 15^\circ)",
           r"(\cos(-15^\circ);\sin(-15^\circ))")),
    (9, sk(r"(\sin 36^\circ;\sin 24^\circ)",
           r"(\cos 24^\circ;\cos 36^\circ)")),
    (10, r"$\vec a=2\vec i-3\vec j-\vec k$ va "
         r"$\vec b=3\vec i+\vec j-5\vec k$ vektorlarning skalyar "
         r"ko'paytmasini toping."),

    (11, r"$m$ ning qanday qiymatlarida $\vec a(-2m;4;7)$ va "
         r"$\vec b(3;4m;6)$ vektorlarning skalyar ko'paytmasi $2$ ga "
         r"teng bo'ladi?"),
    (12, r"$m$ ning qanday qiymatlarida $\vec a(m;-2;4)$ va "
         r"$\vec b\left(m;2m;\dfrac{3}{4}\right)$ vektorlarning skalyar "
         r"ko'paytmasi $0$ ga teng bo'ladi?"),
    (13, r"$m$ ning qanday qiymatlarida $\vec a(-2;4m;6m)$ va "
         r"$\vec b(5;8;2)$ vektorlarning skalyar ko'paytmasi $34$ ga "
         r"teng bo'ladi?"),
    (14, r"$m$ ning qanday qiymatlarida $\vec a(6m;2;-3m)$ va "
         r"$\vec b\left(-2;4m;\dfrac{3}{m}\right)$ vektorlarning skalyar "
         r"ko'paytmasi $-1$ ga teng bo'ladi?"),
    (15, r"$m$ ning qanday qiymatlarida $\vec a(5;-2;m)$ va "
         r"$\vec b(-4;m;3)$ vektorlarning skalyar ko'paytmasi $2$ ga "
         r"teng bo'ladi?"),

    (16, r"Agar $|\vec a|=3$; $|\vec b|=4$ va bu vektorlar orasidagi "
         r"burchak $60^\circ$ ga teng bo'lsa, $\vec a\cdot\vec b$ ning "
         r"qiymatini toping."),
    (17, r"Agar $|\vec a|=2$; $|\vec b|=7$ va bu vektorlar orasidagi "
         r"burchak $120^\circ$ ga teng bo'lsa, $\vec a\cdot\vec b$ ning "
         r"qiymatini toping."),
    (18, r"Agar $|\vec a|=6\sqrt2$; $|\vec b|=5$ va bu vektorlar "
         r"orasidagi burchak $45^\circ$ ga teng bo'lsa, "
         r"$\vec a\cdot\vec b$ ning qiymatini toping."),
    (19, r"Agar $|\vec a|=2\sqrt3$; $|\vec b|=12$ va bu vektorlar "
         r"orasidagi burchak $30^\circ$ ga teng bo'lsa, "
         r"$\vec a\cdot\vec b$ ning qiymatini toping."),
    (20, r"Agar $|\vec a|=4\sqrt2$; $|\vec b|=1$ va bu vektorlar "
         r"orasidagi burchak $135^\circ$ ga teng bo'lsa, "
         r"$\vec a\cdot\vec b$ ning qiymatini toping."),

    (21, perp("(2;-2)", "(3;m)")),
    (22, perp("(m-1;6)", "(3;-4)")),
    (23, perp("(m;2m-1)", "(3;-1)")),
    (24, perp("(1;2;3)", "(-2;1;m-4)")),
    (25, perp("(0;2;4)", "(-7;m;-1)")),
    (26, perp("(2;-2;3)", "(m+3;m-6;m+1)")),
    (27, r"$\vec a(x;-4;3)$ va $\vec b(x;x;-4)$ vektorlar o'zaro "
         r"perpendikulyar bo'ladigan $x$ ning barcha qiymatlari "
         r"ko'paytmasini toping."),
    (28, r"$\vec a(x;-1;4)$ va $\vec b(x;x;-5)$ vektorlar o'zaro "
         r"perpendikulyar bo'ladigan $x$ ning barcha qiymatlari "
         r"ko'paytmasini toping."),
    (29, r"$|\vec a|=2$; $|\vec b|=1$ bo'lsa, $k$ ning qanday "
         r"qiymatlarida $\vec a+k\vec b$ va $\vec a-k\vec b$ vektorlar "
         r"o'zaro perpendikulyar bo'ladi?"),
    (30, r"$|\vec a|=9$; $|\vec b|=3$ bo'lsa, $k$ ning qanday "
         r"qiymatlarida $\vec a+k\vec b$ va $\vec a-k\vec b$ vektorlar "
         r"o'zaro perpendikulyar bo'ladi?"),
    (31, r"$\vec a(9;2)$ va $\vec b(2;1)$ vektorlar berilgan bo'lsin. "
         r"$x$ ning qanday qiymatlarida $\vec a+x\vec b$ va $\vec b$ "
         r"vektorlar o'zaro perpendikulyar bo'ladi?"),
    (32, r"$\vec a(3;-7)$ va $\vec b(-1;1)$ vektorlar berilgan bo'lsin. "
         r"$x$ ning qanday qiymatlarida $\vec a+x\vec b$ va $\vec b$ "
         r"vektorlar o'zaro perpendikulyar bo'ladi?"),
    (33, r"$\vec a(2;4)$ va $\vec b(-1;3)$ vektorlar berilgan bo'lsin. "
         r"$x$ ning qanday qiymatlarida $\vec a+x\vec b$ va $\vec b$ "
         r"vektorlar o'zaro perpendikulyar bo'ladi?"),
    (34, r"Agar $|\vec a|=2$; $|\vec b|=1$ va bu vektorlar orasidagi "
         r"burchak $60^\circ$ ga teng. $k$ ning qanday qiymatida "
         r"$\vec a+k\vec b$ va $\vec b$ vektorlar o'zaro perpendikulyar "
         r"bo'ladi?"),
    (35, r"Agar $|\vec a|=3$; $|\vec b|=2$ va bu vektorlar orasidagi "
         r"burchak $60^\circ$ ga teng. $k$ ning qanday qiymatida "
         r"$2\vec a-k\vec b$ va $\vec b$ vektorlar o'zaro perpendikulyar "
         r"bo'ladi?"),
    (36, r"Agar $|\vec a|=4\sqrt2$; $|\vec b|=2$ va bu vektorlar "
         r"orasidagi burchak $45^\circ$ ga teng. $k$ ning qanday "
         r"qiymatida $\vec a-k\vec b$ va $\vec b$ vektorlar o'zaro "
         r"perpendikulyar bo'ladi?"),

    (37, r"$\vec m$ va $\vec n$ lar o'zaro perpendikulyar birlik "
         r"vektorlar bo'lsa, $|3\vec m-4\vec n|$ ning qiymatini toping."),
    (38, r"$\vec m$ va $\vec n$ lar o'zaro perpendikulyar birlik "
         r"vektorlar bo'lsa, $|5\vec m+12\vec n|$ ning qiymatini toping."),
    (39, r"$\vec m$ va $\vec n$ lar o'zaro perpendikulyar birlik "
         r"vektorlar bo'lsa, $|2\vec m-4\vec n|$ ning qiymatini toping."),
    (40, r"$\vec m$ va $\vec n$ lar o'zaro perpendikulyar birlik "
         r"vektorlar bo'lsa, $|5\vec m+5\vec n|$ ning qiymatini toping."),
    (41, r"Agar $|\vec a|=3$; $|\vec b|=4$ va bu vektorlar orasidagi "
         r"burchak $60^\circ$ ga teng bo'lsa, $|\vec a-2\vec b|$ ning "
         r"qiymatini toping."),
    (42, r"Agar $|\vec a|=2\sqrt2$; $|\vec b|=1$ va bu vektorlar "
         r"orasidagi burchak $45^\circ$ ga teng bo'lsa, "
         r"$|3\vec a+\vec b|$ ning qiymatini toping."),
    (43, r"Agar $|\vec a|=\sqrt3$; $|\vec b|=2$ va bu vektorlar "
         r"orasidagi burchak $150^\circ$ ga teng bo'lsa, "
         r"$|2\vec a+\vec b|$ ning qiymatini toping."),
    (44, r"Agar $|\vec a|=5$; $|\vec b|=4$ va bu vektorlar orasidagi "
         r"burchak $120^\circ$ ga teng bo'lsa, $|\vec a-\vec b|$ ning "
         r"qiymatini toping."),
    (45, r"$\vec a$ va $\vec b$ birlik vektorlar orasidagi burchak "
         r"$60^\circ$ ga teng. $|\vec a+\vec b|$ ning qiymatini toping."),
    (46, r"$\vec a$ va $\vec b$ birlik vektorlar orasidagi burchak "
         r"$30^\circ$ ga teng. $|2\vec a-\sqrt3\,\vec b|$ ning qiymatini "
         r"toping."),
    (47, r"$\vec a$ va $\vec b$ birlik vektorlar orasidagi burchak "
         r"$45^\circ$ ga teng. $|\sqrt2\,\vec a+2\vec b|$ ning qiymatini "
         r"toping."),

    (48, r"$\vec a$ va $\vec b$ lar o'zaro perpendikulyar birlik "
         r"vektorlar bo'lsa, $2\vec a+3\vec b$ va $\vec a+\vec b$ "
         r"vektorlar skalyar ko'paytmasini toping."),
    (49, r"$\vec a$ va $\vec b$ lar o'zaro perpendikulyar birlik "
         r"vektorlar bo'lsa, $\vec a-\vec b$ va $3\vec a+\vec b$ "
         r"vektorlar skalyar ko'paytmasini toping."),
    (50, r"Agar $|\vec a|=2$; $|\vec b|=3$ va bu vektorlar orasidagi "
         r"burchak $\dfrac{\pi}{3}$ ga teng bo'lsa, $\vec a+2\vec b$ va "
         r"$2\vec a+\vec b$ vektorlar skalyar ko'paytmasini toping."),
    (51, r"Agar $|\vec a|=\sqrt2$; $|\vec b|=2$ va bu vektorlar "
         r"orasidagi burchak $\dfrac{\pi}{4}$ ga teng bo'lsa, "
         r"$5\vec a+\vec b$ va $\vec a-3\vec b$ vektorlar skalyar "
         r"ko'paytmasini toping."),

    (52, birlik_perp("(-3;4)")),
    (53, birlik_perp("(5;12)")),
    (54, birlik_perp("(2;2)")),
    (55, birlik_perp("(2;4)")),
    (56, r"$\vec a=\vec i+\vec k$ va $\vec b=\vec i-\vec j$ vektorlarga "
         r"perpendikulyar bo'lgan birlik vektor koordinatalarini toping."),
    (57, r"$\vec a=\vec i+\vec j+\vec k$ va $\vec b=\vec i-\vec k$ "
         r"vektorlarga perpendikulyar bo'lgan birlik vektor "
         r"koordinatalarini toping."),

    (58, r"$A(3;2)$ nuqtadan o'tuvchi va $\vec a(2;4)$ vektorga "
         r"perpendikulyar bo'lgan to'g'ri chiziq tenglamasini tuzing."),
    (59, r"$A(-3;4)$ nuqtadan o'tuvchi va $\vec a(3;2)$ vektorga "
         r"perpendikulyar bo'lgan to'g'ri chiziq tenglamasini tuzing."),
    (60, r"$A(5;-2)$ nuqtadan o'tuvchi va $\vec a(1;3)$ vektorga "
         r"perpendikulyar bo'lgan to'g'ri chiziq tenglamasini tuzing."),
    (61, r"$A(-1;-4)$ nuqtadan o'tuvchi va $\vec a(-2;3)$ vektorga "
         r"parallel bo'lgan to'g'ri chiziq tenglamasini tuzing."),
    (62, r"$A(2;6)$ nuqtadan o'tuvchi va $\vec a(3;-1)$ vektorga "
         r"parallel bo'lgan to'g'ri chiziq tenglamasini tuzing."),
    (63, r"$A(4;7)$ nuqtadan o'tuvchi va $\vec a(6;12)$ vektorga "
         r"parallel bo'lgan to'g'ri chiziq tenglamasini tuzing."),

    (64, r"$\overrightarrow{AB}(4;2)$; $\overrightarrow{BC}(-2;1)$ va "
         r"$\overrightarrow{CD}(3;1)$ lar $ABCD$ to'rtburchakning "
         r"tomonlarini ifodalovchi vektorlar bo'lsa, shu "
         r"to'rtburchakning diagonallaridan iborat vektorlar skalyar "
         r"ko'paytmasi modulini toping."),
    (65, r"$\overrightarrow{AB}(-1;5)$; $\overrightarrow{BC}(2;-2)$ va "
         r"$\overrightarrow{CD}(4;-1)$ lar $ABCD$ to'rtburchakning "
         r"tomonlarini ifodalovchi vektorlar bo'lsa, shu "
         r"to'rtburchakning diagonallaridan iborat vektorlar skalyar "
         r"ko'paytmasi modulini toping."),

    (66, r"$|\vec a|=2$; $|\vec b|=3$ va "
         r"$\left(2\vec a-\vec b\right)^2+\left(\vec a+\vec b\right)^2=32$ "
         r"bo'lsa, $\vec a$ va $\vec b$ vektorlar orasidagi burchakni "
         r"toping."),
    (67, r"$|\vec a|=2\sqrt2$; $|\vec b|=3$ va "
         r"$\left(\vec a-\vec b\right)^2+\left(\vec a-2\vec b\right)^2=97$ "
         r"bo'lsa, $\vec a$ va $\vec b$ vektorlar orasidagi burchakni "
         r"toping."),

    (68, burchak_kos("(-1;2)", "(6;-3)")),
    (69, burchak_kos("(3;2)", "(-1;5)")),
    (70, burchak_kos("(3;4;0)", "(4;4;2)")),
    (71, burchak("(3;2)", "(5;-1)")),
    (72, burchak(r"(\sqrt3;3)", r"(6;2\sqrt3)")),
    (73, burchak("(2;1)", "(3;-1)")),
    (74, burchak("(7;3)", "(5;-2)")),
    (75, burchak("(1;-2;2)", "(3;-3;0)")),

    (76, kol("k", "(-5;3)", "(10;a)")),
    (77, kol("k", "(4k;1)", "(2;5)")),
    (78, kol("k", "(-3;k)", "(1;6)")),
    (79, kol("k", "(a-3;3)", "(2a+1;4)")),
    (80, kol("k", "(5a-1;4)", "(a+2;3)")),
    (81, kol_mn("(m;4;-6)", "(2;-2;n)")),
    (82, kol_mn("(-2;m-1;n+2)", "(6;1-2m;n-2)")),
    (83, kol_mn("(m-1;3;n-1)", "(m+1;6;n+1)")),
    (84, kol_mn("(-1;3n;4)", "(n;n;m)")),
    (85, kol_mn("(m;m;2)", "(-3;2m+1;n)")),

    (86, kol_kop("(-6;3;2)", "98")),
    (87, kol_kop("(-2;3;-4)", "-58")),
    (88, kol_kop("(2;-4;6)", "28")),
    (89, kol_kop("(1;3;-2)", "-42")),

    (90, r"$\vec a(7;24)$ vektorga yo'nalishdosh bo'lgan birlik vektor "
         r"koordinatalarini toping."),
    (91, r"$\vec a(2;2;1)$ vektorga qarama-qarshi yo'nalgan birlik "
         r"vektor koordinatalarini toping."),
    (92, r"$\vec a(7;-4;4)$ vektorga yo'nalishdosh bo'lgan vektor "
         r"koordinatalarini toping."),
    (93, r"$\vec a(7;-6;6)$ vektorga qarama-qarshi yo'nalgan birlik "
         r"vektor koordinatalarini toping."),

    (94, r"$k$ ning qanday qiymatlarida $A(3;2)$; $B(5;6)$ va "
         r"$C(k;14)$ nuqtalar bir to'g'ri chiziqda yotadi?"),
    (95, r"$k$ ning qanday qiymatlarida $A(-1;1)$; $B(1;7)$ va "
         r"$C(5;k)$ nuqtalar bir to'g'ri chiziqda yotadi?"),
    (96, r"$k$ ning qanday qiymatlarida $A(-1;-4)$; $B(2;k+3)$ va "
         r"$C(k+1;8)$ nuqtalar bir to'g'ri chiziqda yotadi?"),
    (97, r"Uchlari $A(0;0)$; $B\left(\sqrt3;-1\right)$; $C(0;4)$ va "
         r"$D(-\sqrt3;5)$ nuqtalarda bo'lgan to'rtburchakning "
         r"diagonallari orasidagi o'tkir burchakni toping."),
    (98, r"Uchlari $A(4;4)$; $B(-1;1)$ va $C(13;3)$ nuqtalarda bo'lgan "
         r"$ABC$ uchburchakning $AD$ medianasi bo'yicha yo'nalgan birlik "
         r"vektor koordinatalarini toping."),
    (99, r"Uchlari $A(2;3;-1)$; $B(5;5;0)$ va $C(1;6;-4)$ nuqtalarda "
         r"bo'lgan $ABC$ uchburchakning $A$ burchagini toping."),
    (100, r"Uchta uchining koordinatalari $A(4;3)$; $B(5;3)$; $C(6;5)$ "
          r"bo'lgan parallelogrammning diagonallari orasidagi o'tkir "
          r"burchakni toping."),
]

KALIT = [
    "$4$", "$1$", "$1$", "$5$", "$6$", "$3$", "$1$",
    r"$\dfrac{\sqrt3}{2}$", r"$\dfrac{\sqrt3}{2}$", "$8$",
    "$-4$", "$1$ yoki $3$", "$1$", "$-2$", "$22$",
    "$6$", "$-7$", "$30$", "$36$", "$-4$",
    "$3$", "$9$", "$-1$", "$4$", "$2$", "$-7$", "$-12$", "$-20$",
    r"$\pm2$", r"$\pm3$", "$-4$", "$5$", "$-1$", "$-1$",
    r"$\dfrac{3}{2}$", "$2$",
    "$5$", "$13$", r"$2\sqrt5$", r"$5\sqrt2$", "$7$", r"$\sqrt{85}$",
    "$2$", r"$\sqrt{61}$", r"$\sqrt3$", "$1$", r"$\sqrt{10}$",
    "$5$", "$2$", "$41$", "$-30$",
    r"$\left(\dfrac45;\dfrac35\right)$ yoki "
    r"$\left(-\dfrac45;-\dfrac35\right)$",
    r"$\left(\dfrac{12}{13};-\dfrac{5}{13}\right)$ yoki "
    r"$\left(-\dfrac{12}{13};\dfrac{5}{13}\right)$",
    r"$\left(\dfrac{1}{\sqrt2};-\dfrac{1}{\sqrt2}\right)$; "
    r"$\left(-\dfrac{1}{\sqrt2};\dfrac{1}{\sqrt2}\right)$",
    r"$\left(\dfrac{2}{\sqrt5};-\dfrac{1}{\sqrt5}\right)$; "
    r"$\left(-\dfrac{2}{\sqrt5};\dfrac{1}{\sqrt5}\right)$",
    r"$\left(\dfrac{1}{\sqrt3};\dfrac{1}{\sqrt3};-\dfrac{1}{\sqrt3}\right)$ "
    r"yoki $\left(-\dfrac{1}{\sqrt3};-\dfrac{1}{\sqrt3};"
    r"\dfrac{1}{\sqrt3}\right)$",
    r"$\left(\dfrac{1}{\sqrt6};-\dfrac{2}{\sqrt6};"
    r"\dfrac{1}{\sqrt6}\right)$ yoki "
    r"$\left(-\dfrac{1}{\sqrt6};\dfrac{2}{\sqrt6};"
    r"-\dfrac{1}{\sqrt6}\right)$",
    "$x+2y-7=0$", "$3x+2y+1=0$", "$x+3y+1=0$", "$3x+2y+11=0$",
    "$x+3y-20=0$", "$-2x+y+1=0$",
    "$8$", "$3$", r"$60^\circ$", r"$135^\circ$",
    r"$-\dfrac45$", r"$\dfrac{7\sqrt2}{26}$", r"$\dfrac{14}{15}$",
    r"$45^\circ$", r"$30^\circ$", r"$45^\circ$", r"$45^\circ$",
    r"$45^\circ$",
    "$-6$", r"$\dfrac{1}{10}$", "$-18$", "$-7{,}5$", "$1$",
    "$m=-4$; $n=3$", "$m=2$; $n=-1$", "$m=3$; $n=3$",
    r"$m=\dfrac43$; $n=-\dfrac13$", "$m=-2$; $n=3$",
    r"$\vec b(-12;6;4)$", r"$\vec b(4;-6;8)$", r"$\vec b(1;-2;3)$",
    r"$\vec b(-3;-9;6)$",
    r"$\left(\dfrac{7}{25};\dfrac{24}{25}\right)$",
    r"$\left(-\dfrac23;-\dfrac23;-\dfrac13\right)$",
    r"$\left(\dfrac79;-\dfrac49;\dfrac49\right)$",
    r"$\left(-\dfrac{7}{11};\dfrac{6}{11};-\dfrac{6}{11}\right)$",
    "$k=9$", "$k=19$", "$2$ yoki $-11$", r"$30^\circ$",
    r"$\left(\dfrac{\sqrt2}{2};-\dfrac{\sqrt2}{2}\right)$",
    r"$90^\circ$", r"$45^\circ$",
]

BOSH = r"""%% ═══════════════════════════════════════════════════════════════
%%  IDC "GEOMETRIYA" TO'PLAMI — 28-MAVZU
%%  "Vektorlar. 2-qism" (349–358-betlar, 100 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN — qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_geo_bob28_asl.py
%%
%%  94--100-masalalar kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi
%%  ostida turadi. Bobda chizma yo'q.
%%
%%  Kompilyatsiya:  xelatex IDC_geometriya_28-mavzu_asl.tex
%% ═══════════════════════════════════════════════════════════════
\documentclass[11pt]{article}
\usepackage[a4paper,left=12mm,right=12mm,top=16mm,bottom=16mm,
            footskip=10mm]{geometry}
\usepackage{fontspec}
\usepackage{amsmath,amssymb}
\usepackage{xcolor}
\usepackage{enumitem}
\usepackage{array}
\usepackage{graphicx}
\usepackage{tikz}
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

\usetikzlibrary{calc,arrows.meta,angles,quotes,intersections}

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
\fancyhead[L]{\color{brand}\naz\footnotesize 28.\ VEKTORLAR.\ 2-QISM}
\fancyfoot[C]{\color{kul}\naz\footnotesize\thepage}

\newcommand{\masala}[1]{%
  \needspace{4\baselineskip}%
  \vspace{2.6mm}\par\noindent
  \raisebox{-0.18em}{\colorbox{usulbg}{\small\textbf{\,#1\,}}}\hspace{2mm}}
\newcommand{\guruh}[2]{%
  \needspace{5\baselineskip}%
  \vspace{2.8mm}\par\noindent
  {\color{brand}\naz\small\textbf{#1.}}\ \small #2\par}
\newcommand{\chizma}[1]{\par\vspace{1.2mm}\centerline{#1}\vspace{0.8mm}}

\begin{document}

{\centering
{\color{brand}\naz\Large\textbf{28.\ Vektorlar.\ 2-qism}}\par
\vspace{1mm}
{\color{kul}\naz\small IDC «Geometriya», 349--358-betlar\ \ ·\ \ 100 masala}
\par\vspace{2.5mm}}

\begin{multicols}{2}
"""

OXIR = r"""
\end{multicols}

\vspace{3mm}
{\centering{\color{brand}\naz\large\textbf{JAVOBLAR}}\par\vspace{1.5mm}}

{\footnotesize
\begin{multicols}{4}
\begin{enumerate}[leftmargin=*,itemsep=0.6pt,topsep=0pt]
%s
\end{enumerate}
\end{multicols}}

\end{document}
"""


def main() -> int:
    raqamlar = [x[0] for x in MASALALAR]
    if raqamlar != list(range(1, JAMI + 1)):
        yoq = sorted(set(range(1, JAMI + 1)) - set(raqamlar))
        raise SystemExit("XATO: masala tartibi uzilgan. Yo'q: %s" % yoq)
    if len(KALIT) != JAMI:
        raise SystemExit("XATO: kalitda %d ta javob (kerak %d)"
                         % (len(KALIT), JAMI))

    tana = [BOSH]
    for no, matn in MASALALAR:
        if no == 94:
            tana.append("\n\\vspace{2mm}\\par\\noindent"
                        "{\\color{brand}\\naz\\small\\textbf{Iqtidorli "
                        "o'quvchilar uchun}}\\par\n")
        tana.append("\n\\masala{%d} %s\n" % (no, matn))
    tana.append(OXIR % "\n".join("\\item %s" % j for j in KALIT))

    CHIQISH.write_text("".join(tana), encoding="utf-8")
    print("Yozildi: %s" % CHIQISH.relative_to(ILDIZ))
    print("  masala: %d (chizmasiz)" % len(MASALALAR))
    print("  javob kaliti: %d ta" % len(KALIT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
