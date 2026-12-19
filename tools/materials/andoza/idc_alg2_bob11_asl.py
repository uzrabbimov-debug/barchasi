# -*- coding: utf-8 -*-
"""IDC "2-kitob" 11-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Arifmetik progressiya", 146--158-bet (javob kaliti
159--160-betda, 161-bet -- "Qaydlar uchun" bo'sh varaq).

Manba: `IDC 2.pdf` skani; PDF beti = kitob beti (surilish yo'q).
Ko'chirma KITOBDAGIDEK: shart o'zgartirilmaydi, son qo'shilmaydi.

CHIZMA YO'Q.

MANBA HOLATI. 127 masalaning 127 tasi ham skandan o'qildi va
kitobning 159--160-betidagi javob kaliti bilan hisoblab
tekshirildi (127/127 mos) --- `SOURCE_VERIFIED`.

121--127-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.

Mavzu boshidagi izoh (a_n, d, S_n belgilari) kitobdagidek
1-masaladan oldin beriladi.

    python tools/materials/andoza/idc_alg2_bob11_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC2_alg_11-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 11, 146, 158, 127
NOM = "Arifmetik progressiya"

IQTIDORLI = 121
MANBA_YOQ: tuple[int, ...] = ()

SARLAVHA: dict[int, str] = {
    1: ("$a_n$ --- arifmetik progressiyaning $n$-hadi, "
        "$d$ --- ayirmasi, $S_n$ --- dastlabki $n$ ta hadi "
        "yig'indisi bo'lsin."),
    31: ("31-40. Berilgan ma'lumotlarga ko'ra $n$ ning "
         "qiymatini toping."),
    41: ("41-50. Arifmetik progressiyaning $n$-hadi "
         "formulasini toping."),
    96: ("96-105. Agar $a_1, a_2, a_3\\ldots$ sonlari arifmetik "
         "progressiyani tashkil etsa, quyidagilar arifmetik "
         "progressiyani tashkil etadimi?"),
}


def bersa(berilgan: str, soralgan: str) -> str:
    return r"$%s$ bo'lsa, $%s$=?" % (berilgan, soralgan)


# ── 146--148-bet, 1--30 ───────────────────────────────────────
MASALALAR: list[str] = [
    bersa(r"a_1=5,\ d=-3", "a_{20}"),
    bersa(r"a_1=-3,\ d=-2", "a_{15}"),
    bersa(r"a_1=-5,\ d=9", "a_5"),
    bersa(r"a_1=-11,\ d=-2", "a_7"),
    bersa(r"a_1=7,\ d=-7", "a_{21}"),
    bersa(r"a_1=5,\ d=2", "a_{12}"),
    bersa(r"a_1=-5,\ d=3", "a_7"),
    bersa(r"a_1=12,\ d=0{,}5", "a_{11}"),
    bersa(r"a_1=8,\ d=1", "a_{31}"),
    bersa(r"a_1=10,\ d=2", "a_4"),
    bersa(r"a_6=3,\ d=0{,}5", "a_1"),
    bersa(r"a_7=12,\ a_1=3", "a_{10}"),
    bersa(r"a_1=2,\ a_2=4", "a_{13}"),
    bersa(r"a_6=21,\ a_1=-1", "a_5"),
    bersa(r"a_6=6{,}2,\ a_{31}=21{,}2", "d"),
    bersa(r"a_{11}=26,\ a_{41}=44", "a_1"),
    bersa(r"a_{10}=23,\ a_{18}=27", "a_4"),
    bersa(r"a_3=13,\ a_6=22", "a_5"),
    bersa(r"a_{12}=6,\ a_1=-5", "d"),
    bersa(r"a_2=-7,\ a_7=18", "a_1"),
    r"Agar $a_7=7$ va $a_{12}-a_5=14$ bo'lsa, $a_1$=?",
    r"Agar $a_4+a_8=14$, $d=1$ bo'lsa, $a_{200}$=?",
    r"Agar $a_2+a_6=12$, $a_3+a_9=20$ bo'lsa, $a_1$=?",
    bersa(r"a_{10}-a_7=12,\ a_5+a_6=28", "a_8"),
    bersa(r"a_7+a_9=42,\ a_9+a_{15}=90", "a_{10}"),
    bersa(r"a_2=5,\ d=3", "a_3+a_7"),
    bersa(r"a_{13}-a_7=36,\ a_2=9", r"a_8\cdot a_9"),
    bersa(r"a_1=1,\ a_5=5+x,\ a_{15}=10+3x", "a_{13}"),
    bersa(r"a_1=2+x,\ a_4=3+2x,\ a_{10}=10-2x", "x"),
    bersa(r"a_5-a_3=16", "a_{20}-a_{10}"),
]

# ── 148--149-bet, 31--40: n ning qiymati ──────────────────────
MASALALAR += [
    r"$a_1=0$; $d=0{,}5$; $a_n=6$;",
    r"$a_1=-3{,}5$; $d=4$; $a_n=48{,}5$;",
    r"$a_2=2$; $d=1$, $a_n=18$;",
    r"$a_3=5{,}5$; $a_1=1{,}5$; $a_n=11{,}5$;",
    r"$a_n=15$; $a_1=5$; $d=0{,}5$;",
    r"$a_1=-2{,}7$; $a_n=3{,}8$; $d=0{,}1$;",
    r"$a_1=-12$; $a_2=-10{,}5$; $a_n=0$;",
    r"$a_7=8$; $a_8=7$; $a_n=-10$;",
    r"$a_{15}=2{,}5$; $a_{14}=-2$; $a_n=11{,}5$;",
    r"$a_{10}=-12$; $a_{11}=-11{,}5$; $a_n=0$.",
]

# ── 149--150-bet, 41--50: n-hadi formulasi ────────────────────
MASALALAR += [
    r"$a_1=2$ va $d=3$;",
    r"$a_1=4$ va $d=-3$;",
    r"$a_1=3$ va $a_2=5$;",
    r"$a_1=7$ va $a_2=10$;",
    r"$a_2=7$ va $a_4=10$;",
    r"$a_5=11$ va $a_7=19$;",
    r"$a_8=15$ va $d=-6$;",
    r"$a_2=-2$ va $a_{10}=14$;",
    r"$a_4=-2{,}5$ va $d=-0{,}75$;",
    r"$a_3=\dfrac73$ va $d=\dfrac13$.",
]

# ── 150-bet, 51--55 ───────────────────────────────────────────
MASALALAR += [
    r"Agar $a_7=13$ va $d=\dfrac{a_{12}-a_5}{a_4-a_3}$ bo'lsa, "
    r"$a_{12}$ ni toping.",
    r"Agar $a_{12}=4$ va $d=\dfrac{a_7-a_1}{a_{14}-a_{11}}$ "
    r"bo'lsa, $a_4$ ning qiymatini toping.",
    r"Agar $a_2=3$ va $a_8=\dfrac{a_{65}-a_{11}}{a_7-a_5}$ "
    r"bo'lsa, $a_{14}$ ning qiymatini toping.",
    r"Agar $a_{11}=7$ va $a_3=\dfrac{a_3-a_7}{a_{12}-a_{14}}$ "
    r"bo'lsa, $a_{19}$ ning qiymatini toping.",
    r"Agar $a_2=\dfrac{a_{13}-a_5}{a_4-a_2}$ va "
    r"$d=\dfrac{a_{11}-a_3}{a_7-a_3}$ bo'lsa, $a_7$ ni toping.",
]

# ── 151-bet, 56--65 ───────────────────────────────────────────
MASALALAR += [
    r"Hadlari $a_n=2n+1$ formula bilan berilgan ketma-ketlikning "
    r"oltinchi va yettinchi hadlari yig'indisini toping.",
    r"Hadlari $a_n=3n-2$ formula bilan berilgan ketma-ketlikning "
    r"sakkizinchi hadini toping.",
    r"Hadlari $a_n=n+8$ formula bilan berilgan ketma-ketlikning "
    r"dastlabki beshta hadini toping.",
    r"Hadlari $a_n=3n+1$ formula bilan berilgan ketma-ketlikning "
    r"beshinchi va oltinchi hadlari nisbatini toping.",
    r"Hadlari $a_n=2n-7$ formula bilan berilgan ketma-ketlikning "
    r"o'ninchi va ikkinchi hadi farqini toping.",
    r"Hadlari $a_n=8-n$ formula bilan berilgan ketma-ketlikning "
    r"musbat hadlari ko'paytmasini toping.",
    r"Hadlari $a_n=\dfrac{n-6}{4}$ formula bilan berilgan "
    r"ketma-ketlikning uchinchi va oltinchi hadlari ayirmasini "
    r"toping.",
    r"Hadlari $a_n=\dfrac{9-2n}{3}$ formula bilan berilgan "
    r"ketma-ketlikning o'n birinchi va yigirmanchi hadlari "
    r"yig'indisini toping.",
    r"Hadlari $a_n=25-2n$ formula bilan berilgan ketma-ketlikning "
    r"nechta hadi musbat?",
    r"Hadlari $a_n=2n-25$ formula bilan berilgan ketma-ketlikning "
    r"dastlabki musbat hadini toping.",
]

# ── 152-bet, 66--75 ───────────────────────────────────────────
MASALALAR += [
    r"Agar arifmetik progressiyada $a_3+a_5=12$ bo'lsa, "
    r"$a_4^{2}+4$ ni toping.",
    r"Agar arifmetik progressiyada $a_{20}+a_{12}=75$ bo'lsa, "
    r"$a_{29}+a_3$ yig'indini toping.",
    r"Agar arifmetik progressiyada $a_{15}+a_{25}=72$ bo'lsa, "
    r"$a_7+a_{33}$ yig'indini toping.",
    r"Agar arifmetik progressiyada $a_4+a_8=12$ bo'lsa, "
    r"$a_1+a_6+a_{11}$ yig'indini toping.",
    r"Agar arifmetik progressiyada $a_7+a_9+a_{11}+a_{13}=26$ "
    r"bo'lsa, $a_1+a_{10}+a_{19}$ yig'indini toping.",
    r"$3$; $a+1$ va $13$ sonlari arifmetik progressiyani tashkil "
    r"qilsa, $a^{2}+5$ ni toping.",
    r"$x+3$; $2x-1$ va $4x-7$ sonlari arifmetik progressiyaning "
    r"ketma-ket hadlari bo'lsa, $3x-8$ toping.",
    r"$x$ ning qanday qiymatlarida $x-3$; $x^{2}-x-2$ va $7x-1$ "
    r"sonlari musbat hadli arifmetik progressiyaning ketma-ket "
    r"hadlari bo'ladi?",
    r"$x$ ning qanday qiymatlarida $x-2$; $x^{2}-x-1$ va $4x-3$ "
    r"sonlari arifmetik progressiyaning ketma-ket hadlari "
    r"bo'ladi?",
    r"$\sqrt{x+3}$; $\sqrt{x+8}$; $\sqrt{x+15}$ sonlari arifmetik "
    r"progressiyani tashkil qilsa, $x$ ni toping.",
]

# ── 153--154-bet, 76--85 ──────────────────────────────────────
MASALALAR += [
    r"$-2{,}7$ va $4{,}2$ sonlari orasiga 22 ta son shunday "
    r"joylashtirildiki, natijada arifmetik progressiyani tashkil "
    r"qiluvchi sonlar qatori hosil bo'ldi. Hosil bo'lgan "
    r"progressiyaning ayirmasini toping.",
    r"$-3{,}2$ va $4{,}5$ sonlari orasiga 10 ta son shunday "
    r"joylashtirildiki, natijada arifmetik progressiyani tashkil "
    r"qiluvchi sonlar qatori hosil bo'ldi. Hosil bo'lgan "
    r"progressiyaning ayirmasini toping.",
    r"3 va 52 sonlari orasiga 6 ta son shunday joylashtirildiki, "
    r"natijada arifmetik progressiyani tashkil qiluvchi sonlar "
    r"qatori hosil bo'ldi. Hosil bo'lgan progressiyaning "
    r"to'rtinchi hadini toping.",
    r"2 va 50 sonlari orasiga 7 ta son shunday joylashtirildiki, "
    r"natijada arifmetik progressiyani tashkil qiluvchi sonlar "
    r"qatori hosil bo'ldi. Joylashtirilgan sonlar yig'indisini "
    r"toping.",
    r"4 va 28 sonlari orasiga 11 ta son shunday joylashtirildiki, "
    r"natijada arifmetik progressiyani tashkil qiluvchi sonlar "
    r"qatori hosil bo'ldi. Joylashtirilgan sonlarning "
    r"birinchisini toping.",
    r"$-5{,}5$ va $6{,}5$ sonlari orasiga 23 ta son shunday "
    r"joylashtirildiki, natijada arifmetik progressiyani tashkil "
    r"qiluvchi sonlar qatori hosil bo'ldi. Bu progressiyaning "
    r"uchinchi va to'rtinchi hadlari yig'indisini toping.",
    r"$8, a, b, c, d, e, 32$ arifmetik progressiyaning ketma-ket "
    r"hadlari bo'lsa, $a+b+c-d-e$ ifodaning qiymatini toping.",
    r"13 va 34 sonlari orasiga 6 ta son shunday joylashtirildiki, "
    r"natijada arifmetik progressiyani tashkil qiluvchi sonlar "
    r"qatori hosil bo'ldi. Joylashtirilgan sonlarning "
    r"to'rtinchisini toping.",
    r"3 va 28 sonlari orasiga $n$ ta son shunday "
    r"joylashtirildiki, natijada arifmetik progressiyani tashkil "
    r"qiluvchi sonlar qatori hosil bo'ldi. Bu progressiyaning "
    r"ayirmasi $\dfrac53$ ga teng bo'lsa, $n$ ni toping.",
    r"2 va $k$ sonlari orasiga 10 ta son shunday "
    r"joylashtirildiki natijada arifmetik progressiyani tashkil "
    r"qiluvchi sonlar qatori hosil bo'ldi. Bu progressiyaning "
    r"uchinchi hadi 14 ga teng bo'lsa, $k$ ni toping.",
]

# ── 154--155-bet, 86--95: matnli masalalar ────────────────────
MASALALAR += [
    r"Poyezd 1 soatda 50 km yo'l bosib o'tadi. Agar u har soatda "
    r"oldingi soatda bosib o'tgan yo'lidan 5 km ko'p yo'l bosib "
    r"o'tsa, 5-soatda necha km yo'l bosib o'tadi?",
    r"Poyezd 1 soatda 100 km yo'l bosib o'tadi. Agar u har soatda "
    r"oldingi soatda bosib o'tgan yo'lidan 10 km kam yo'l bosib "
    r"o'tsa, 5 soatda manzilga yetib boradi. U oxirgi soatda "
    r"necha km yo'l bosib o'tadi?",
    r"Birinchi poyezd soatiga 100 km yo'l bosib o'tadi. Ikkinchi "
    r"poyezd esa 1-soatda 50 km yo'l bosib o'tadi va har soatda "
    r"oldingi soatda bosib o'tgan yo'lidan 10 km ko'proq masofani "
    r"bosib o'tadi. Nechanchi soatda birinchi va ikkinchi "
    r"poyezdlar bir xil masofani bosib o'tadi?",
    r"Mamlakat yillik yalpi ichki mahsuloti 2000-yilda 120 mlrd "
    r"dollarni tashkil qilgan. Agar u yiliga 3 mlrd dollarga "
    r"o'sayotgan bo'lsa, 2030-yilda yillik yalpi ichki mahsulot "
    r"qanchani tashkil qiladi?",
    r"Mamlakat yillik yalpi ichki mahsuloti 2005-yilda 70 mlrd "
    r"dollarni tashkil qilgan. Agar u yiliga 2 mlrd dollarga "
    r"o'sayotgan bo'lsa, 2015-yilda yillik yalpi ichki mahsulot "
    r"qanchani tashkil qilgan?",
    r"Odil 21 yoshida shahar aholisi 2 mln 300 mingta edi. Shahar "
    r"aholisi yiliga 50 mingtaga oshsa, Odil 30 yoshga to'lganda "
    r"shahar aholisi qanchani tashkil etadi?",
    r"Odil 21 yoshida shahar aholisi 1 mln 200 mingta edi. Shahar "
    r"aholisi yiliga 40 mingtaga oshsa, Odil 35 yoshga to'lganda "
    r"shahar aholisi qanchani tashkil etadi?",
    r"Birinchi shahar aholisi 2 mln 100 ming, ikkinchi shahar "
    r"aholisi esa 2 mln 400 mingni tashkil etadi. Birinchi shahar "
    r"aholisi yiliga 50 ming oshib, ikkinchi shahar aholisi "
    r"100 mingga kamayadi. Ikkala shahar aholisi tenglashgan "
    r"paytda har birida qanchadan aholi bo'ladi?",
    r"Birinchi shahar aholisi 1 mln 200 ming, ikkinchi shahar "
    r"aholisi esa 2 mln 600 mingni tashkil etadi. Birinchi shahar "
    r"aholisi yiliga 100 ming oshib, ikkinchi shahar aholisi "
    r"40 mingga kamayadi. Ikkala shahar aholisi tenglashgan "
    r"paytda har birida qanchadan aholi bo'ladi?",
    r"Birinchi shahar aholisi 3 mln 200 ming, ikkinchi shahar "
    r"aholisi esa 2 mln 200 mingni tashkil etadi. Birinchi shahar "
    r"aholisi yiliga 100 ming, ikkinchi shahar aholisi esa yiliga "
    r"30 mingga oshadi. Birinchi shahar aholisi ikkinchi shahar "
    r"aholisidan ikki barobar ko'p bo'lgan paytda shaharlarning "
    r"har birida qanchadan aholi bo'ladi?",
]

# ── 155--156-bet, 96--105: tashkil etadimi? ───────────────────
MASALALAR += [
    r"$2a_1; 2a_2; 2a_3; \ldots$",
    r"$a_1+1; a_2+2; a_3+3; \ldots$",
    r"$a_1; a_3; a_5; \ldots$",
    r"$a_1+a_2; a_2+a_3; a_3+a_4; \ldots$",
    r"$\dfrac{1}{a_1}; \dfrac{1}{a_2}; \dfrac{1}{a_3}; \ldots$",
    r"$a_1\cdot a_2; a_2\cdot a_3; a_3\cdot a_4; \ldots$",
    r"$\sqrt{a_1}; \sqrt{a_2}; \sqrt{a_3}; \ldots$",
    r"$a_2-a_1; a_3-a_1; a_4-a_1; \ldots$",
    r"$a_1^{2}; a_2^{2}; a_3^{2}; \ldots$",
    r"$a_2^{2}-a_1^{2}; a_3^{2}-a_2^{2}; a_4^{2}-a_3^{2}; \ldots$",
]

# ── 156--157-bet, 106--120 ────────────────────────────────────
MASALALAR += [
    r"$-97, -93, -89, \ldots$ arifmetik progressiyaning eng "
    r"kichik musbat hadini toping.",
    r"$79, 75, 71, \ldots$ arifmetik progressiyaning eng katta "
    r"manfiy hadini toping.",
    r"$7, 10, 13, \ldots$ arifmetik progressiyaning 100 dan katta "
    r"eng kichik hadini toping.",
    r"$3, 7, 11, \ldots$ arifmetik progressiyaning 100 dan katta, "
    r"200 dan kichik hadlari nechta?",
    r"$1, 7, 13, \ldots$ arifmetik progressiyaning 50 dan katta, "
    r"300 dan kichik hadlari nechta?",
    r"$-\dfrac18; -\dfrac{1}{10}; \ldots$ arifmetik "
    r"progressiyaning manfiy hadlari nechta?",
    r"$-21; -19{,}5; \ldots$ arifmetik progressiyaning manfiy "
    r"hadlari nechta?",
    r"$25; 23{,}5; \ldots$ arifmetik progressiyaning musbat "
    r"hadlari nechta?",
    r"$18; 17{,}2; \ldots$ arifmetik progressiyaning musbat "
    r"hadlari nechta?",
    r"Arifmetik progressiyada "
    r"$\dfrac{(a_4-a_1)^{2}+(a_3-a_2)^{2}}"
    r"{(a_5+a_6-a_3-a_1)^{2}}$ ni hisoblang.",
    r"$\begin{cases}a_9+a_{11}=40\\ a_9\cdot a_{10}=370"
    r"\end{cases}$ bo'lsa, arifmetik progressiyaning uchinchi "
    r"hadini toping.",
    r"Arifmetik progressiyada $a_{15}^{2}-a_3^{2}=24$ va "
    r"$a_{10}+a_8=6$ bo'lsa, $a_4$ ni toping.",
    r"Arifmetik progressiyada $a_8\cdot a_3+a_{17}\cdot a_8=48$; "
    r"$a_{12}+a_8=24$ bo'lsa, $a_5$ ni toping.",
    r"Arifmetik progressiyaning hadlari uchun "
    r"$\dfrac{a_5+a_4+a_9+a_{10}}{a_6+a_7+a_8}$ nisbatini "
    r"hisoblang.",
    r"Arifmetik progressiyaning hadlari uchun "
    r"$\dfrac{a_1+a_5+a_9}{a_3+a_7}$ nisbatini hisoblang.",
]

# ── 157--158-bet, 121--127: iqtidorli o'quvchilar uchun ───────
MASALALAR += [
    r"Agar $a_1, a_2, \ldots, a_n$ sonlari arifmetik "
    r"progressiyani tashkil qilsa, "
    r"$\dfrac{1}{a_2\cdot a_4}+\dfrac{1}{a_4\cdot a_6}+\ldots"
    r"+\dfrac{1}{a_{98}\cdot a_{100}}$ yig'indini toping.",
    r"$a_1, a_2, \ldots, a_{2021}$ sonlari arifmetik "
    r"progressiyaning ketma-ket hadlari bo'lsa, "
    r"$\dfrac{\dfrac{1}{\sqrt{a_1}+\sqrt{a_2}}"
    r"+\dfrac{1}{\sqrt{a_2}+\sqrt{a_3}}+\ldots"
    r"+\dfrac{1}{\sqrt{a_{498}}+\sqrt{a_{499}}}}"
    r"{\dfrac{1}{\sqrt{a_1}+\sqrt{a_{499}}}}$ ni "
    r"soddalashtiring.",
    r"$x^{2}-4x-1=0$ tenglamaning ildizlari qandaydir arifmetik "
    r"progressiyaning birinchi va uchinchi hadlari bo'lsa, bu "
    r"progressiyaning ikkinchi hadini toping.",
    r"$x^{3}-12x^{2}+ax-(a+4)=0$ tenglamaning 3 ta haqiqiy ildizi "
    r"mavjud bo'lib, ular arifmetik progressiyani tashkil qilsa, "
    r"$a$ ning qiymatini toping.",
    r"Progressiyaning dastlabki 4 ta hadi yig'indisi 24 ga, "
    r"oxirgi 4 ta yig'indisi 88 ga teng bo'lsa, progressiyaning "
    r"birinchi va oxirgi hadlari yig'indisini toping.",
    r"Ayirmasi musbat bo'lgan arifmetik progressiyaning dastlabki "
    r"3 ta hadi yig'indisi 21 ga, kvadratlari yig'indisi esa "
    r"149 ga teng. Shu progressiyaning 10-hadini toping.",
    r"Agar $\dfrac1x; \dfrac1y; \dfrac1z$ arifmetik progressiya "
    r"tashkil etsa, $\dfrac{y}{x}+\dfrac{y}{z}$ ni hisoblang.",
]


def masalalar() -> list[tuple[int, str]]:
    return list(enumerate(MASALALAR, 1))


KICHIK: dict[int, str] = {n: r"\small" for n in (
    list(range(51, 56)) + list(range(56, 66)) + list(range(66, 96))
    + list(range(106, 128)))}


# Kitobning 159--160-betidagi javoblar bo'limi (127/127).
KALIT = [
    r"$-52$", r"$-31$", r"$31$", r"$-23$", r"$-133$", r"$27$",
    r"$13$", r"$17$", r"$38$", r"$16$", r"$0{,}5$", r"$16{,}5$",
    r"$26$", r"$16{,}6$", r"$0{,}6$", r"$20$", r"$20$", r"$19$",
    r"$1$", r"$-12$", r"$-5$", r"$201$", r"$0$", r"$24$", r"$33$",
    r"$28$", r"$2295$", r"$-17$", r"$5/6$", r"$80$",
    r"$13$", r"$14$", r"$18$", r"$6$", r"$21$", r"$66$", r"$9$",
    r"$25$", r"$17$", r"$34$",
    r"$3n-1$", r"$7-3n$", r"$2n+1$", r"$3n+4$", r"$1{,}5n+4$",
    r"$4n-9$", r"$63-6n$", r"$2n-6$", r"$0{,}5-0{,}75n$",
    r"$\tfrac13 n+\tfrac43$",
    r"$48$", r"$-12$", r"$51$", r"$12$", r"$14$",
    r"$28$", r"$22$", r"$9, 10, 11, 12, 13$", r"$\tfrac{16}{19}$",
    r"$16$", r"$5040$", r"$-\tfrac34$", r"$-\tfrac{44}{3}$",
    r"12 ta", r"$1$", r"$40$", r"$75$", r"$72$", r"$18$",
    r"$19{,}5$", r"$54$", r"$-2$", r"$5$", r"$3;\ \tfrac12$",
    r"$1$", r"$0{,}3$", r"$0{,}7$", r"$24$", r"$182$", r"$6$",
    r"$-8{,}5$", r"$-4$", r"$25$", r"$14$", r"$68$", r"$70$",
    r"$60$", r"$6$", r"$210$", r"$90$",
    r"$2\,750\,000$", r"$1\,760\,000$", r"$2\,200\,000$",
    r"$2\,200\,000$", r"$6\,200\,000$ va $3\,100\,000$",
    r"ha", r"ha", r"ha", r"ha", r"yo'q", r"yo'q", r"yo'q", r"ha",
    r"yo'q", r"ha",
    r"$3$", r"$-1$", r"$103$", r"25 ta", r"41 ta", r"5 ta",
    r"14 ta", r"17 ta", r"23 ta", r"$\tfrac{10}{49}$",
    r"$9{,}5$", r"$\tfrac43$", r"$-13$", r"$\tfrac43$",
    r"$\tfrac32$", r"$\dfrac{49}{a_2a_{100}}$", r"$498$", r"$2$",
    r"$44$", r"$28$", r"$15$", r"$2$",
]

BOSH = r"""%% ===============================================================
%%  IDC "2-KITOB" - 11-MAVZU
%%  "Arifmetik progressiya"
%%  (146-158-betlar, 127 masala, chizmasiz)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg2_bob11_asl.py
%%
%%  121--127-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.
%%
%%  Kompilyatsiya:  xelatex IDC2_alg_11-mavzu_asl.tex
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
  11.\ ARIFMETIK PROGRESSIYA}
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
