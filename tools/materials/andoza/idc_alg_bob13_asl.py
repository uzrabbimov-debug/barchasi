# -*- coding: utf-8 -*-
"""IDC "1-kitob" 13-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "O'lchov birliklar. Birhadlar va algebraik ifodalar",
141--149-bet, 110 masala. Javob kaliti kitobning 149-betidan
AYNAN ko'chirilgan.

MAVZUDA CHIZMA BOR: 86--90 va 109--110 -- to'g'ri burchakli
(pog'onali) shakllar, tomonlari $a$, $b$, $c$, $d$ harflari bilan
belgilangan. Chizmalar TikZ bilan qayta chizilgan; nisbatlari
kitobdagidek, javob kaliti bilan tekshirilgan (86 -> $8a$,
87--88 -> $2(a+b)$, 89--90 va 110 -> $2(a+b+c)$, 109 -> $2(a+b+d)$).

KITOBNING KAMCHILIGI: 37-javobda birlik xato bosilgan --
"1 tel{1}{30} minut" o'rniga "soat" bo'lishi kerak (qiymat to'g'ri).
Kalit AYNAN bosilganidek ko'chirildi.

    python tools/materials/andoza/idc_alg_bob13_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC_alg_13-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 13, 141, 149, 110
NOM = "O'lchov birliklar. Birhadlar va algebraik ifodalar"

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi shu masaladan
# oldin turadi (147-bet).
IQTIDORLI = 101


def _m(s: str) -> str:
    return "$" + s.replace(",", "{,}") + "$"


def _shakl(yol: str, belgilar: str, kenglik: float = 0.30) -> str:
    """Pog'onali shakl: `yol` -- koordinatalar, `belgilar` -- yozuvlar."""
    return (r"\begin{tikzpicture}[scale=%s,baseline=0pt,"
            r"every node/.style={font=\footnotesize}]"
            r"\draw[semithick] %s -- cycle;%s\end{tikzpicture}"
            % (kenglik, yol, belgilar))


# 86-90 va 109-110 chizmalari: (yo'l, belgilar, masshtab)
CHIZMA = {
    86: (r"(0,0) -- (1,0) -- (1,1) -- (2,1) -- (2,2) -- (0,2)",
         r"\node[below] at (0.5,0) {$a$};"
         r"\node[right] at (1,0.5) {$a$};"
         r"\node[below] at (1.5,1) {$a$};"
         r"\node[right] at (2,1.5) {$a$};", 1.10),
    87: (r"(0,0) -- (4,0) -- (4,2) -- (0.8,2) -- (0.8,1.6) -- (0,1.6)",
         r"\node[below] at (2,0) {$b$};"
         r"\node[right] at (4,1) {$a$};", 0.62),
    88: (r"(0,0) -- (2,0) -- (2,1.2) -- (3,1.2) -- (3,3) -- (0,3)",
         r"\node[above] at (1.5,3) {$a$};"
         r"\node[left] at (0,1.5) {$b$};", 0.72),
    89: (r"(0,0) -- (1,0) -- (1,1.2) -- (2,1.2) -- (2,0) -- (3,0)"
         r" -- (3,3) -- (0,3)",
         r"\node[above] at (1.5,3) {$a$};"
         r"\node[right] at (3,1.5) {$b$};"
         r"\node[left] at (1,0.6) {$c$};", 0.72),
    90: (r"(0,0) -- (3,0) -- (3,1.4) -- (2.2,1.4) -- (2.2,0.6)"
         r" -- (0.8,0.6) -- (0.8,1.4) -- (0,1.4)",
         r"\node[below] at (1.5,0) {$a$};"
         r"\node[right] at (3,0.7) {$b$};"
         r"\node[right] at (0.8,1.0) {$c$};", 0.90),
    109: (r"(0,0) -- (3.5,0) -- (3.5,0.8) -- (1.2,0.8) -- (1.2,1.6)"
          r" -- (3.6,1.6) -- (3.6,2.4) -- (0,2.4)",
          r"\node[left] at (0,1.2) {$a$};"
          r"\node[below] at (1.75,0) {$b$};"
          r"\node[above] at (2.4,1.6) {$d$};", 0.72),
    110: (r"(0,0) -- (3.2,0) -- (3.2,2.6) -- (2.0,2.6) -- (2.0,1.8)"
          r" -- (1.5,1.8) -- (1.5,2.2) -- (0,2.2)",
          r"\node[below] at (1.6,0) {$a$};"
          r"\node[right] at (3.2,1.3) {$b$};"
          r"\node[left] at (1.5,2.0) {$c$};", 0.78),
}


# --- 1-8. Uzunlik birliklari. -----------------------------------
UZUNLIK = [
    "1 m 2 cm necha cm ga teng?",
    "2 m 7 dm 3 cm necha cm ga teng?",
    "5 km 54 m necha m ga teng?",
    "3 km 240 m necha km ga teng?",
    "3 m 4 dm 12 cm necha dmga teng?",
    "2546 m necha km ga teng?",
    "3 m 4 dm 42 cm necha mm ga teng?",
    "45 cm 54 mm necha dmga teng?",
]

# --- 9-18. Yuza birliklari. -------------------------------------
YUZA = [
    r"$1\ m^{2}$ ni $dm^{2}$ da ifodalang?",
    r"$3\ m^{2}\ 125\ dm^{2}$ ni $dm^{2}$ da ifodalang.",
    r"$21\ cm^{2}$ ni $dm^{2}$ da ifodalang.",
    r"$2\ dm^{2}\ 3\ cm^{2}$ ni $mm^{2}$ da ifodalang.",
    r"$600\ m^{2}$ ni ar da ifodalang.",
    r"$3{,}2$ ar ni $m^{2}$ da ifodalang.",
    r"$1\ km^{2}$ ni gektarda ifodalang.",
    r"$145\ m^{2}$ ni $km^{2}$ da ifodalang.",
    r"$1\ km^{2}\ 4000\ m^{2}$ ni gektarda ifodalang.",
    r"145 ga 250 ar ni $km^{2}$ da ifodalang.",
]

# --- 19-25. Hajm birliklari. ------------------------------------
HAJM = [
    r"$1\ m^{3}$ ni $dm^{3}$ da ifodalang.",
    r"$2\ dm^{3}\ 120\ cm^{3}$ ni $cm^{3}$ da ifodalang.",
    r"$1000\ m^{3}$ ni $km^{3}$ da ifodalang.",
    r"$1\ m^{3}$ ni litrda ifodalang.",
    r"$25\ m^{3}\ 12\ dm^{3}\ 150\ cm^{3}$ ni litrda ifodalang.",
    r"$10\ cm^{3}$ ni $mm^{3}$ da ifodalang.",
    r"$3\ cm^{3}\ 120\ mm^{3}$ ni $cm^{3}$ da ifodalang.",
]

# --- 26-32. Massa birliklari. -----------------------------------
MASSA = [
    "12 kg ni grammda ifodalang.",
    "140 gramm ni kgda ifoalang.",
    "3 sr 120 kgni kgda ifodalang.",
    "2 t 4 sr 56 kg ni kgda ifodalang.",
    "3 sr 5 kg ni tonnada ifodalang.",
    "12 t 7 sr 12 kg ni grammda ifodalang.",
    "1 t 56 kg 200 grammni srda ifodalang.",
]

# --- 33-40. Vaqt birliklari. ------------------------------------
VAQT = [
    "1 soatni sekundda ifodalang.",
    "1 soat 24 minutni sekundda ifodalang.",
    "2 soat 12 minutni soatda ifodalang.",
    "3 soat, 25 minut, 36 sekundni minutda ifodalang.",
    "1 soat 2 minutni soatda ifodalang.",
    "2 soat 20 minut 50 sekundni minutda ifodalang.",
    "1 sutka 3 soatni soatda ifodalang.",
    "2 sutka 4 soat 6 minutni minutda ifodalang.",
]

# --- 41-45. Ifodaning qiymatini hisoblang. ----------------------
QIYMAT = [
    r"$(a+2b)^{2}$ ifodaning qiymatini $a=-2{,}3$ va $b=1{,}1$ "
    r"bo'lganda hisoblang.",
    r"$\dfrac{4a+6b}{2a-3b}$ ifodaning qiymatini $a=5$ va $b=3$ "
    r"bo'lganda hisoblang.",
    r"$\dfrac{4a+3b-2c}{a+b+c}$ ifodaning qiymatini $a=7$; $b=-6$ "
    r"va $c=2$ bo'lganda hisoblang.",
    r"$S=2ab+2bc+2ca$ bo'lsa, $S$ ning qiymatini $a=1{,}2$; $b=2$ "
    r"va $c=3$ bo'lganda hisoblang.",
    r"$S=\dfrac{a+b}{2}h$ bo'lsa, $S$ ning qiymatini $a=4$; "
    r"$b=1{,}2$ va $h=5$ bo'lganda hisoblang.",
]

# --- 46-55. Algebraik ifoda tuzing. -----------------------------
IFODA_TUZ = [
    r"$a$ sonning uchlangani bilan $b$ sonning ikkilangani "
    r"yig'indisi;",
    r"$a$ va $b$ sonlar yig'indisining kvadrati;",
    r"$a$ va $b$ sonlar kublari ayirmasi;",
    r"$a$ va $b$ sonlar yig'indisining kubi;",
    r"$a$ soni bilan $b$ sonining kvadrati yig'indisi;",
    r"$a$ sonining kubi bilan $b$ sonining kvadrati ayirmasi;",
    r"$a$ va $b$ sonlari yig'indisi bilan shu sonlar ayirmasining "
    r"ko'paytmasi;",
    r"$a$ sonining kubi bilan $b$ sonining ikkilangani yig'indisi;",
    r"$a$, $b$, $c$ sonlarining kvadratlari yig'indisi;",
    r"$a$ va $b$ sonlar yig'indisining shu sonlar ayirmasiga "
    r"nisbati.",
]

# --- 56-65. Ifodalarni qavslarsiz yozing. -----------------------
QAVS = [
    "a-(b-c-d)",
    "x-(y+z-t)",
    "m+(-n-k+l)",
    "a-(b+(c-d))",
    "a-(-b-(c-d))",
    "a-(b-(c-(d-(e+f))))",
    "x-(y-z-(a-b)-d)",
    "a-(b-(c-(d-(e-f))))",
    "a+(b-(c+(d-(e+f))))",
    "a-(b+(c+(d-(e-f))))",
]

# --- 66-80. Standart shaklda yozing. ----------------------------
BIRHAD = [
    r"\left(\tfrac{2}{7}a^{2}b\right)\cdot"
    r"\left(1\tfrac{3}{11}a^{3}b^{2}\right)",
    r"1\tfrac{3}{7}a^{3}bc^{2}\cdot 1\tfrac{2}{5}a^{4}c^{3}",
    r"1,5a^{3}c\cdot\left(-2,5\ bc^{4}\right)\cdot 2,4a^{2}bc",
    r"\left(2a^{4}b^{3}c\right)\cdot"
    r"\left(-1\tfrac{1}{2}ab^{2}c^{5}\right)\cdot 2,5c",
    r"\left(5a^{3}bc^{4}\right)^{3}",
    r"8a^{3}b^{4}c^{2}:\left(-2a^{2}bc^{2}\right)",
    r"\left(12a^{6}b^{3}c^{3}\right):(6abc)",
    r"2,7a^{3}b^{2}c:\left(1,5ab^{2}c\right)",
    r"2a^{4}(a+b)^{3}:\left(-a^{3}(a+b)^{2}\right)",
    r"3,2a^{5}(a-b)^{7}:\left(1,6a^{4}(a-b)^{3}\right)",
    r"\left(1\tfrac{1}{2}a^{2}b^{4}c^{3}\right)^{2}",
    r"\left(2a^{2}bc^{3}\right)^{2}\cdot"
    r"\left(\tfrac{5}{4}abc^{2}\right)",
    r"\left(1\tfrac{1}{2}abc\right)^{3}\cdot"
    r"\left(\tfrac{8}{9}a^{2}bc^{2}\right)",
    r"\left(\tfrac{5ab}{6}\right)^{2}\cdot a^{3}b^{2}",
    r"\left(2,5abc^{3}\right)^{2}\cdot\left(2a^{2}b^{2}c\right)^{4}",
]

# --- 81-85. Ifodaning qiymatini hisoblang. ----------------------
QIYMAT2 = [
    r"$\left(15a^{4}b^{3}c^{2}\right):\left(5a^{3}b^{3}c\right)$ "
    r"ifodaning qiymatini $a=0{,}5$; $b=2{,}7$; $c=4$ bo'lganda "
    r"hisoblang.",
    r"$\left(a^{2}b^{3}\right)^{3}\cdot\left(a^{-1}b^{-2}\right)^{4}$"
    r" ifodaning qiymatini $a=5$; $b=4$ bo'lganda hisoblang.",
    r"$\left(3a^{4}b^{7}\right)^{4}:\left(9a^{8}b^{13}\right)^{2}$ "
    r"ifodaning qiymatini $a=1{,}14$ va $b=2{,}5$ bo'lganda "
    r"hisoblang.",
    r"$\left(1{,}2a^{3}b^{2}c\right)^{4}:"
    r"\left(1{,}2a^{4}b^{3}c\right)^{3}$ ifodaning qiymatini "
    r"$a=0{,}27$; $b=0{,}6$; $c=1{,}25$ bo'lganda hisoblang.",
    r"$4a^{2}\cdot\left(a^{-1}b^{2}\right)^{3}\cdot"
    r"\left(ab^{-2}\right)^{2}$ ifodaning qiymatini $a=0{,}25$; "
    r"$b=3$ bo'lganda hisoblang.",
]

# --- 91-100. Matnli masalalar. ----------------------------------
MATNLI = [
    r"Birinchi kuni $a$ dona mahsulot tayyorlandi. Ikkinchi kuni "
    r"birinchi kundagidan $b$ dona ko'p mahsulot tayyorlangan. Shu "
    r"ikki kunda qancha mahsulot tayyorlangan?",
    r"Har biri $a$ so'mdan $b$ dona daftar va har biri $c$ so'mdan "
    r"$d$ dona kitob sotib olindi. Xarid uchun jami qancha pul "
    r"to'langan?",
    r"$a$ dona qutining har birida $b$ tadan qalam bor. Jami "
    r"qalamlar sonini toping.",
    r"Konsertga 3 so'mlik $a$ dona va 4 so'mlik $2a$ dona bilet "
    r"sotilgan. Jami tushum qanchaga teng bo'lgan?",
    r"Hasanning puli Husanning pulidan $a$ so'mga ko'p. Hasan "
    r"Husanga necha so'm pul bersa, ularning pullari teng bo'ladi?",
    r"Hasan Husandan $a$ yoshga katta. Agar Husan $b$ yoshda "
    r"bo'lsa, ularning yoshlari yig'indisini toping.",
    r"Do'konga $a$ tonna mahsulot keltirildi. Birinchi uch kun "
    r"davomida har kuni $b$ tonnadan, keyingi to'rt kun davomida "
    r"har kuni $c$ tonnadan mahsulot sotilgan bo'lsa, do'konda "
    r"necha tonna mahsulot qolgan?",
    r"$a$ ta yuzlik, $b$ ta o'nlik va $c$ ta birlikdan iborat uch "
    r"xonali sonni xona birliklari yig'indisi ko'rinishida yozing.",
    r"$a$ ta o'quvchidan $b$ tasi darslarga kelmadi. Qolgan "
    r"o'quvchilar musobaqa uchun $c$ ta guruhlarga bo'lingan. Har "
    r"bir guruhda nechtadan o'quvchi bor?",
    r"Matematika olimpiadasida $a$ nafar o'quvchi qatnashdi. "
    r"Ulardan $(100-a)$ nafari topshiriqlarni bajarishda "
    r"xatoliklarga yo'l qo'ydi. Nechta o'quvchi olimpiada "
    r"topshiriqlarini xatosiz bajargan?",
]

# --- 101-110. Iqtidorli o'quvchilar uchun. ----------------------
IQT = [
    r"Kitobning narxi $a\%$ ga oshirildi. Uning dastlabki narxini "
    r"hosil qilish uchun, yangi narxini necha foizga kamaytirish "
    r"kerak?",
    r"Kitobning narxi $a\%$ ga kamaytirildi. Uning dastlabki "
    r"narxini hosil qilish uchun, yangi narxini necha foizga "
    r"oshirish kerak?",
    r"Kemaning daryo oqimi bo'yicha tezligi $x$ km/soat, oqimga "
    r"qarshi tezligi esa $y$ km/soat bo'lsa, daryo oqimining "
    r"tezligini toping.",
    r"Kemaning daryo oqimi bo'yicha tezligi $x$ km/soat, oqimga "
    r"qarshi tezligi esa $y$ km/soat bo'lsa, katerning turg'un "
    r"suvdagi tezligini toping.",
    r"To'g'ri to'rtburchakning yuzi $S$ ga, bo'yi $a$ ga teng. "
    r"To'g'ri to'rtburchakning perimetrini toping.",
    r"To'g'ri to'rtburchak perimetri $p$ ga, tomonlari ayirmasi "
    r"$d$ ga teng. To'g'ri to'rtburchak yuzini toping.",
    r"Teng yonli uchburchakning perimetri $p$ ga teng. Agar uning "
    r"asosi yon tomonidan $a$ ga uzun bo'lsa, uchburchak yon "
    r"tomoni uzunligini toping.",
    r"Teng yonli uchburchakning perimetri $p$ ga teng. "
    r"Uchburchakning yon tomoni asosidan $n$ marta uzun. "
    r"Uchburchak asosi uzunligini toping.",
]


def masalalar() -> list[tuple[int, str]]:
    m: list[tuple[int, str]] = []
    n = 0

    def qosh(matn: str) -> None:
        nonlocal n
        n += 1
        m.append((n, matn))

    for x in UZUNLIK:                                   # 1-8
        qosh(x)
    for x in YUZA:                                      # 9-18
        qosh(x)
    for x in HAJM:                                      # 19-25
        qosh(x)
    for x in MASSA:                                     # 26-32
        qosh(x)
    for x in VAQT:                                      # 33-40
        qosh(x)
    for x in QIYMAT:                                    # 41-45
        qosh(x)
    for x in IFODA_TUZ:                                 # 46-55
        qosh(x)
    for x in QAVS:                                      # 56-65
        qosh(_m(x))
    for x in BIRHAD:                                    # 66-80
        qosh(_m(x))
    for x in QIYMAT2:                                   # 81-85
        qosh(x)
    for no in (86, 87, 88, 89, 90):                     # 86-90
        yol, belgi, msh = CHIZMA[no]
        qosh(r"Shakl perimetrini toping.\par\vspace{1mm}"
             + _shakl(yol, belgi, msh))
    for x in MATNLI:                                    # 91-100
        qosh(x)
    for x in IQT[:8]:                                   # 101-108
        qosh(x)
    for no in (109, 110):                               # 109-110
        yol, belgi, msh = CHIZMA[no]
        qosh(r"Shakl perimetrini toping.\par\vspace{1mm}"
             + _shakl(yol, belgi, msh))
    return m


# Kitobning 149-betidagi JAVOBLAR bo'limi (1-110).
KALIT = [
    "102 cm", "273 cm", "5054 m", "3,24 km", "35,2 dm", "2,546 km",
    "3820 mm", "5,04 dm", "$100\\ dm^{2}$", "$425\\ dm^{2}$",
    "$0,21\\ dm^{2}$", "$20300\\ mm^{2}$", "6 ar", "$320\\ m^{2}$",
    "100 ga", "$0,000145\\ km^{2}$", "100,4 ga", "$1,475\\ km^{2}$",
    "$1000\\ dm^{3}$", "$2120\\ cm^{3}$", "$0,000001\\ km^{3}$",
    "1000 litr", "25012,15 litr", "$10000\\ mm^{3}$",
    "$3,12\\ cm^{3}$", "12000 gramm", "0,14 kg", "420 kg", "2456 kg",
    "0,305 tonna", "12712000 gramm", "10,562 sr", "3600 sekund",
    "5040 sekund", "2,2 soat", "205,6 minut",
    r"$1\tfrac{1}{30}$ minut", r"$140\tfrac{5}{6}$ minut", "27 soat",
    "3126 minut",
    "0,01", "38", "2", "24", "13",
    "$3a+2b$", "$(a+b)^{2}$", "$a^{3}-b^{3}$", "$(a+b)^{3}$",
    "$a+b^{2}$", "$a^{3}-b^{2}$", "$(a+b)(a-b)$", "$a^{3}+2b$",
    "$a^{2}+b^{2}+c^{2}$", r"$\tfrac{a+b}{a-b}$",
    "$a-b+c+d$", "$x-y-z+t$", "$m-n-k+l$", "$a-b-c+d$",
    "$a+b+c-d$", "$a-b+c-d+e+f$", "$x-y+z+a-b+d$",
    "$a-b+c-d+e-f$", "$a+b-c-d+e+f$", "$a-b-c-d+e-f$",
    r"$\tfrac{4}{11}a^{5}b^{3}$", "$2a^{7}bc^{5}$",
    "$-9a^{5}b^{2}c^{6}$", "$-7,5a^{5}b^{5}c^{7}$",
    "$125a^{9}b^{3}c^{12}$", "$-4ab^{3}$", "$2a^{5}b^{2}c^{2}$",
    "$1,8a^{2}$", "$-2a(a+b)$", "$2a(a-b)^{4}$",
    r"$\tfrac{9}{4}a^{4}b^{8}c^{6}$", "$5a^{5}b^{3}c^{8}$",
    "$3a^{5}b^{4}c^{5}$", r"$\tfrac{25}{36}a^{5}b^{4}$",
    "$100a^{10}b^{10}c^{10}$",
    "6", "100", "6,25", "2,5", "9",
    "$8a$", "$2(a+b)$", "$2(a+b)$", "$2(a+b+c)$", "$2(a+b+c)$",
    "$2a+b$", "$ab+cd$", "$ab$", "$11a$", r"$\tfrac{a}{2}$",
    "$2b+a$", "$a-3b-4c$", "$100a+10b+c$", r"$\tfrac{a-b}{c}$",
    "$2a-100$",
    r"$\tfrac{100a}{100+a}$", r"$\tfrac{100a}{100-a}$",
    r"$\tfrac{x-y}{2}$", r"$\tfrac{x+y}{2}$",
    r"$2a+\tfrac{2S}{a}$", r"$\tfrac{p^{2}-4d^{2}}{16}$",
    r"$\tfrac{p-a}{3}$", r"$\tfrac{p}{2n+1}$",
    "$2(a+b+d)$", "$2(a+b+c)$",
]


BOSH = r"""%% ===============================================================
%%  IDC "1-KITOB" - 13-MAVZU
%%  "O'lchov birliklar. Birhadlar va algebraik ifodalar"
%%  (141-149-betlar, 110 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg_bob13_asl.py
%%
%%  101--110-masalalar kitobda "Iqtidorli o'quvchilar uchun"
%%  sarlavhasi ostida turadi.
%%  Chizmalar: 86-90 va 109-110 (pog'onali shakllar).
%%
%%  Kompilyatsiya:  xelatex IDC_alg_13-mavzu_asl.tex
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
              13.\ O'LCHOV BIRLIKLAR. BIRHADLAR VA ALGEBRAIK IFODALAR}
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
