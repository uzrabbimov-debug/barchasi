# -*- coding: utf-8 -*-
"""IDC "1-kitob" 1-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Natural sonlar va ular ustida amallar", 4--12-bet, 110 masala.
Javob kaliti kitobning 11--12-betlaridan AYNAN ko'chirilgan.

Bu mavzuda CHIZMA YO'Q — hammasi matn va formula. Shuning uchun
geometriya ko'chirmalaridagi TikZ apparati bu yerda kerak emas.

Kitobning O'Z sarlavhalari saqlangan ("1-20. Hisoblang." kabi):
ular `idc_alg_bob1_qollanma.py` da misol turiga aylanadi. Sarlavhasiz
oraliqlar uchun tur nomi masalalarning MAZMUNIDAN olingan — savol
to'qilmagan, faqat guruh nomlangan.

    python tools/materials/andoza/idc_alg_bob1_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC_alg_1-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 1, 4, 12, 110
NOM = "Natural sonlar va ular ustida amallar"

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi shu masaladan
# oldin turadi (10-bet).
IQTIDORLI = 101


def _k(n: int, matn: str) -> tuple[int, str]:
    return (n, matn)


def masalalar() -> list[tuple[int, str]]:
    m: list[tuple[int, str]] = []
    a = m.append

    # ── 1-20. Hisoblang. ────────────────────────────────────────
    a(_k(1, r"$18-3\cdot 2$"))
    a(_k(2, r"$5\cdot 6+7\cdot 8$"))
    a(_k(3, r"$3\cdot 2+7\cdot 13$"))
    a(_k(4, r"$8\cdot 3+7\cdot 6-5\cdot 9$"))
    a(_k(5, r"$27:3+4\cdot 7$"))
    a(_k(6, r"$4\cdot 7\cdot 25-5\cdot 6\cdot 20$"))
    a(_k(7, r"$20:5\cdot 4$"))
    a(_k(8, r"$23-(18+2)$"))
    a(_k(9, r"$6\cdot(25-17)$"))
    a(_k(10, r"$18\cdot 7-13\cdot(12-5)$"))
    a(_k(11, r"$122+(83-(25-12))$"))
    a(_k(12, r"$72+18\cdot 4-8\cdot 12:3$"))
    a(_k(13, r"$48:(12-4\cdot 2)+24:6$"))
    a(_k(14, r"$(192:6-12):(16-2\cdot 7)$"))
    a(_k(15, r"$120:12-(169:13-12)$"))
    a(_k(16, r"$64:(4+2\cdot 8-144:12)$"))
    a(_k(17, r"$84-48:4+15\cdot(2+3\cdot 0)$"))
    a(_k(18, r"$2\cdot 15+3\cdot 10+6\cdot 5$"))
    a(_k(19, r"$111:3+12\cdot(9-6:2)$"))
    a(_k(20, r"$(156:2-18):2+3\cdot(18:6+2)$"))

    # ── 21-26. Yig'indini ko'paytmaga almashtirib hisoblang. ────
    a(_k(21, r"$12+12+12+12+12$"))
    a(_k(22, r"$3033+3033+3033+3033$"))
    a(_k(23, r"$\underbrace{4+4+\ldots+4}_{1019\ \text{marta}}$"))
    a(_k(24, r"$\underbrace{1035+1035+\ldots+1035}_{10\ \text{marta}}$"))
    a(_k(25, r"$\underbrace{145-55+\ldots+145-55+145-55}"
             r"_{14\ \text{ta son}}$"))
    a(_k(26, r"$\underbrace{17-6+17-6+\ldots+17-6}_{48\ \text{ta son}}$"))

    a(_k(27, r"Agar $47+47+\ldots+47=4747$ bo'lsa, yig'indida nechta "
             r"son qatnashgan?"))
    a(_k(28, r"Agar $60+60+\ldots+60=2400$ bo'lsa, yig'indida nechta "
             r"son qatnashgan?"))
    a(_k(29, r"$60+60+\ldots+60=3000$ yig'indidagi barcha $60$ sonlari "
             r"$70$ ga o'zgartirilsa, yig'indining qiymati nechaga teng "
             r"bo'ladi?"))
    a(_k(30, r"$30+30+\ldots+30=6060$ yig'indidagi barcha $30$ sonlari "
             r"$80$ ga o'zgartirilsa, yig'indining qiymati nechaga teng "
             r"bo'ladi?"))

    # ── 31-35. Qulay usulda hisoblang. ─────────────────────────
    a(_k(31, r"$28+148+72+52$"))
    a(_k(32, r"$19+32+81+168$"))
    a(_k(33, r"$12+24+36+64+76+88$"))
    a(_k(34, r"$32+38+44+56+62+68$"))
    a(_k(35, r"$1248+1452+8752+2548$"))

    # ── 36-45. Qulay usulda hisoblang. ─────────────────────────
    a(_k(36, r"$47\cdot 52+47\cdot 48$"))
    a(_k(37, r"$157\cdot 43-147\cdot 43$"))
    a(_k(38, r"$356\cdot 73+644\cdot 27+73\cdot 644+27\cdot 356$"))
    a(_k(39, r"$7\cdot 55-7\cdot 45+3\cdot 55-3\cdot 45$"))
    a(_k(40, r"$37\cdot 59+37\cdot 41+63\cdot 59+41\cdot 63$"))
    a(_k(41, r"$14\cdot 27-14\cdot 24+16\cdot 49-16\cdot 46$"))
    a(_k(42, r"$28\cdot 43+57\cdot 81+43\cdot 72+57\cdot 19$"))
    a(_k(43, r"$12\cdot 13+13\cdot 24+36\cdot 47+60\cdot 64$"))
    a(_k(44, r"$67\cdot 43-43\cdot 37-30\cdot 23-20\cdot 10$"))
    a(_k(45, r"$128\cdot 247+247\cdot 172+300\cdot 253$"))

    # ── 46-51. Narx va miqdor (matnli). ────────────────────────
    a(_k(46, r"Daftarning narxi 5000 so'm, ruchkaning narxi 3000 so'm. "
             r"4 ta daftar va 3 ta ruchka necha so'm turadi?"))
    a(_k(47, r"Bolaning yoshi onasining yoshidan 24 ga kam, otasining "
             r"yoshi esa onasining yoshidan 5 ga ko'p. Agar bolaning "
             r"yoshi 12 ga teng bo'lsa, otaning yoshini toping."))
    a(_k(48, r"Fermer xo'jaligida iyul oyida 300 tonna sut mahsulotlari "
             r"yetishtirildi. Bu miqdor iyun oyidagidan 17 tonnaga ko'p, "
             r"lekin avgust oyidagidan 23 tonnaga kam ekani ma'lum. Yoz "
             r"oylarida fermada jami necha tonna sut mahsulotlari "
             r"yetishtirilgan?"))
    a(_k(49, r"4 kg pomidor uchun 36000 so'm to'landi. 5 kg pomidor "
             r"necha so'm turadi?"))
    a(_k(50, r"12 ta daftar uchun 48000 so'm to'landi. 14 ta daftar "
             r"necha so'm turadi?"))
    a(_k(51, r"5 kg kartoshka 15000 so'm, 7 kg piyoz 28000 so'm bo'lsa, "
             r"3 kg kartoshka va 4 kg piyoz necha so'm bo'ladi?"))

    # ── 52-56. Harakat va ish unumdorligi. ─────────────────────
    a(_k(52, r"Ozod har kuni 36 km dan yo'l bosib manzilga 10 kunda "
             r"yetib bordi. Agar Ozod dastlabki manzilga 9 kunda qaytib "
             r"kelmoqchi bo'lsa, kuniga o'rtacha necha km yo'l bosishi "
             r"kerak?"))
    a(_k(53, r"Jasur har kuni 48 km dan yo'l bosib manzilga 6 kunda "
             r"yetib bordi. Agar Jasur dastlabki manzilga 8 kunda qaytib "
             r"kelmoqchi bo'lsa, kuniga o'rtacha necha km yo'l bosishi "
             r"kerak?"))
    a(_k(54, r"Jasur har kuni 36 km, Ozod esa 48 km yo'l bosadi. Agar "
             r"ular bir vaqtda, bir joydan yo'lga chiqsa, 288 km bo'lgan "
             r"masofaga qaysi biri oldinroq yetib boradi? Necha kun "
             r"oldinroq boradi?"))
    a(_k(55, r"Usta bir kunda 24 ta detal tayyorlaydi. Usta 6 kunda "
             r"nechta detal tayyorlasa, shogirdi 8 kunda shuncha detal "
             r"tayyorlaydi. Usta va shogird birgalikda ishlab 3 kunda "
             r"nechta detal tayyorlashadi?"))
    a(_k(56, r"Barno bir soatda 36 ta misol yechadi. Malika 6 soatda "
             r"nechta misol yechsa, Barno 8 soatda shuncha misol yechadi. "
             r"Barno va Malika birgalikda 3 soatda nechta misol yechadi?"))

    # ── 57-60. Amal natijasini tiklash. ────────────────────────
    a(_k(57, r"40 soni dastlab 5 marta, keyin yana 80 ga orttirildi. "
             r"Hosil bo'lgan son dastlabkisidan necha marta ortiq?"))
    a(_k(58, r"30 soni dastlab 5 marta, keyin yana 90 ga orttirildi. "
             r"Hosil bo'lgan son dastlabkisidan necha marta ortiq?"))
    a(_k(59, r"24 va 8 sonlarining ko'paytmasiga teng bo'lishi uchun "
             r"120 ga qanday sonni qo'shish kerak?"))
    a(_k(60, r"3600 va 24 sonlarining bo'linmasini hosil qilish uchun "
             r"200 dan qanday sonni ayirish kerak?"))

    # ── 61-65. Berilgan qo'sh tengsizliklarni qanoatlantiruvchi
    #           barcha natural sonlarni yozing. ─────────────────
    a(_k(61, r"$1\le n\le 9$"))
    a(_k(62, r"$2<n<7$"))
    a(_k(63, r"$3<n\le 8$"))
    a(_k(64, r"$12\le n<15$"))
    a(_k(65, r"$21<n\le 25$"))

    # ── 66-70. Quyida berilgan qatorda nechta natural son
    #           qatnashgan? ────────────────────────────────────
    a(_k(66, r"$1;\ 2;\ 3;\ \ldots;\ 45;\ 46;$"))
    a(_k(67, r"$5;\ 6;\ 7\ \ldots;\ 100$"))
    a(_k(68, r"$6;\ 7;\ 8\ \ldots;\ 97;\ 98$"))
    a(_k(69, r"$23;\ 24;\ 25\ \ldots\ 123,\ 124$"))
    a(_k(70, r"$11;\ 12;\ 13;\ \ldots;\ 74;\ 75;$"))

    # ── 71-75. Hisoblang. ──────────────────────────────────────
    a(_k(71, r"$8\cdot 10000+5\cdot 1000+3\cdot 100+7\cdot 10+9$"))
    a(_k(72, r"$6\cdot 10000+9\cdot 1000+100+5\cdot 10+7$"))
    a(_k(73, r"$10000+5\cdot 1000+4\cdot 10+2$"))
    a(_k(74, r"$3\cdot 10000+4\cdot 100+2\cdot 10+7$"))
    a(_k(75, r"$2\cdot 10000+4\cdot 10$"))

    # ── 76-80. Ko'p xonali sonlarni xona birliklari yig'indisi
    #           ko'rinishida yozing. ─────────────────────────────
    a(_k(76, r"$87032$"))
    a(_k(77, r"$221057$"))
    a(_k(78, r"$129807$"))
    a(_k(79, r"$65472$"))
    a(_k(80, r"$10007$"))

    # ── 81-90. Raqamlardan son tuzish. ─────────────────────────
    a(_k(81, r"Eng kichik uch xonali son bilan eng katta ikki xonali "
             r"son yig'indisini toping."))
    a(_k(82, r"Turli raqamlar bilan yozilgan eng katta ikki xonali "
             r"sonni yozing."))
    a(_k(83, r"Nechta ikki xonali son chapdan o'ngga va o'ngdan chapga "
             r"bir xil o'qiladi?"))
    a(_k(84, r"Turli raqamlar bilan yozilgan eng katta uch xonali "
             r"sonni yozing."))
    a(_k(85, r"Turli raqamlar bilan yozilgan eng kichik uch xonali "
             r"sonni yozing."))
    a(_k(86, r"Bir xonali natural sonlar nechta? Ikki xonali, uch "
             r"xonali sonlar-chi?"))
    a(_k(87, r"3042 sonidan katta va 6 raqami bilan tugaydigan eng "
             r"kichik to'rt xonali son nechaga teng?"))
    a(_k(88, r"Barcha raqamlar yordamida, ularni takrorlamasdan "
             r"yozilgan eng katta va eng kichik 10 xonali sonni yozing."))
    a(_k(89, r"3 va 4 raqamlaridan foydalanib nechta ikki xonali son "
             r"yozish mumkin? (Raqamlar takrorlanishi mumkin)"))
    a(_k(90, r"2, 3, 4 raqamlaridan ularni takrorlamasdan nechta uch "
             r"xonali son yozish mumkin? Bu sonlarni o'sish tartibida "
             r"joylashtiring."))

    # ── 91-94. Yig'indining o'zgarishi. ────────────────────────
    a(_k(91, r"Qo'shiluvchilardan biri 18 ga, ikkinchisi 16 ga "
             r"oshirilsa, yig'indining qiymati qanchaga oshadi?"))
    a(_k(92, r"12 ta son yig'indisi 100 ga teng. Agar har bir "
             r"qo'shiluvchi 5 ga orttirilsa, yig'indi nechaga teng "
             r"bo'ladi?"))
    a(_k(93, r"Yig'indida ishtirok etayotgan har bir qo'shiluvchi 4 ga "
             r"orttirilsa, yig'indi 36 ga ortadi. Yig'indida nechta son "
             r"qatnashgan?"))
    a(_k(94, r"Yig'indida ishtirok etayotgan har bir qo'shiluvchi 3 ga "
             r"orttirilsa, yig'indi 24 ga ortadi. Yig'indida nechta son "
             r"qatnashgan?"))

    # ── 95-100. Raqamlar sonini hisoblash va aralash. ──────────
    a(_k(95, r"1 dan 20 gacha bo'lgan sonlar ketma-ket bitta son kabi "
             r"yozildi: $1234\ldots 1920$. Necha xonali son hosil "
             r"bo'ldi?"))
    a(_k(96, r"1 dan 99 gacha bo'lgan sonlar ketma-ket bitta son kabi "
             r"yozildi: $1234\ldots 9899$. Necha xonali son hosil "
             r"bo'ldi?"))
    a(_k(97, r"1, 2, 3, 4 raqamlaridan foydalanib nechta turli raqamli "
             r"4 xonali son hosil qilish mumkin?"))
    a(_k(98, r"O'quvchi birinchi kuni 1 ta, ikkinchi kuni 2 ta, "
             r"uchinchi kuni 3 ta masala yechdi va hokazo. U dastlabki "
             r"20 kunda jami nechta masala yechgan?"))
    a(_k(99, r"Uchta javonda 210 ta kitob bor. Birinchi javondan "
             r"ikkinchisiga 10 ta, ikkinchi javondan uchinchisiga 20 ta "
             r"kitob olib qo'yilsa, javonlardagi kitoblar soni teng "
             r"bo'ladi. Dastlab har bir javonda nechtadan kitob "
             r"bo'lgan?"))
    a(_k(100, r"3879143 sonidan shunday 3 ta raqam o'chirildiki, "
              r"natijada eng katta son hosil bo'ldi. Hosil bo'lgan "
              r"sonni toping."))

    # ── Iqtidorli o'quvchilar uchun (101-110). ─────────────────
    a(_k(101, r"Hisoblang: $1+2+3+\ldots+200$"))
    a(_k(102, r"Agar $a=1+3+5+\ldots+25$ va $b=4+12+20+\ldots+100$ "
              r"bo'lsa, $\dfrac{b}{a}$ ni toping."))
    a(_k(103, r"Futbol to'pi sotib olish uchun bir nechta bola 12000 "
              r"so'mdan pul yig'moqchi edi. Yana ikkita bola kelib "
              r"qo'shilganidan keyin, to'p sotib olish uchun har bir "
              r"bola 10000 so'mdan berishi yetarli bo'ldi. To'p narxini "
              r"aniqlang."))
    a(_k(104, r"Ikki sonning yig'indisi 4675 ga teng. Qo'shiluvchilardan "
              r"biri 0 raqami bilan tugaydi. Agar shu raqam o'chirilsa, "
              r"ikkinchi qo'shiluvchi hosil bo'ladi. Bu sonlarni toping."))
    a(_k(105, r"Ikki sonning yig'indisi 700 ga teng. Agar birinchi sonni "
              r"5 marta, ikkinchi sonni 2 marta orttirsak, hosil bo'lgan "
              r"sonlar yig'indisi 2900 ga teng bo'ladi. Berilgan sonlarni "
              r"toping."))
    a(_k(106, r"1 dan 2024 gacha bo'lgan natural sonlar "
              r"$123\ldots 20232024$ ko'rinishida bir qatorga yozildi. "
              r"Ketma-ket kelgan 100 ta raqam yig'indisi eng kamida "
              r"nechaga teng bo'lishi mumkin?"))
    a(_k(107, r"Ma'lum bir yilning yanvar oyida to'rtta juma va to'rt "
              r"dushanba bor edi. Shu oyning 20-kuni haftaning qaysi "
              r"kuni edi?"))
    a(_k(108, r"100 ta natural son yig'indisi 103 ga teng. Bu sonlarning "
              r"ko'paytmasining eng katta qiymatini toping."))
    a(_k(109, r"Kitob betlarini sahifalash 3-betdan boshlanadi. Kitobni "
              r"sahifalash uchun 1042 ta raqam ishlatildi. Kitob necha "
              r"sahifali?"))
    a(_k(110, r"Maktab o'quvchisi 100 gacha bo'lgan natural sonlarni bir "
              r"qatorga, ketma-ket, bitta son kabi yozdi: "
              r"$1234\ldots 9899100$. Bu sonning toq o'rinda turgan "
              r"raqamlarini o'chirdi. Keyin yana hosil bo'lgan sonning "
              r"toq o'rindagi raqamlarini o'chirdi. Bu ishni qatorda "
              r"bitta raqam qolguncha davom ettirdi. Oxirida qolgan "
              r"raqamni toping."))
    return m


# Javob kaliti — kitobning 11--12-betidan AYNAN (o'zgartirilmagan).
KALIT = [
    "12", "86", "97", "21", "37", "100", "16", "3", "48", "35",
    "192", "112", "16", "10", "9", "8", "102", "90", "109", "45",
    "60", "12132", "4076", "10350", "630", "264", "101", "40", "3500",
    "16160",
    "300", "300", "300", "300", "14000", "4700", "430", "100000", "100",
    "10000",
    "90", "10000", "6000", "400", "150000", "29000", "41", "906", "45000",
    "56000",
    "25000", "40 km", "36 km", "Ozod, 2 kun", "126 ta", "252", "7", "8",
    "72", "50",
    "1, 2, 3, 4, 5, 6, 7, 8, 9", "3, 4, 5, 6", "4, 5, 6, 7, 8",
    "12, 13, 14", "22, 23, 24, 25",
    "46", "96", "93", "102", "65",
    "85379", "69157", "15042", "30427", "20040",
    r"$8\cdot 10000+7\cdot 1000+3\cdot 10+2$",
    r"$2\cdot 100000+2\cdot 10000+1\cdot 1000+5\cdot 10+7$",
    r"$1\cdot 100000+2\cdot 10000+9\cdot 1000+8\cdot 100+7$",
    r"$6\cdot 10000+5\cdot 1000+4\cdot 100+7\cdot 10+2$",
    r"$1\cdot 10000+7$",
    "199", "98", "9", "987", "102",
    "1 xonali --- 9 ta, 2 xonali --- 90 ta, 3 xonali --- 900 ta",
    "3046", "9876543210, \\ 1023456789", "4",
    "6 ta: 234, 243, 324, 342, 423, 432",
    "34", "160", "9", "8", "31", "189", "24", "210", "80, 80, 50", "9143",
    "20100", "4", "120000", "4250 va 425", "500 va 200", "145",
    "Yakshanba", "8", "384", "6",
]


BOSH = r"""%% ═══════════════════════════════════════════════════════════════
%%  IDC "1-KITOB" — 1-MAVZU
%%  "Natural sonlar va ular ustida amallar" (4–12-betlar, 110 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN — qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg_bob1_asl.py
%%
%%  101--110-masalalar kitobda "Iqtidorli o'quvchilar uchun"
%%  sarlavhasi ostida turadi. Mavzuda chizma yo'q.
%%
%%  Kompilyatsiya:  xelatex IDC_alg_1-mavzu_asl.tex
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
              1.\ NATURAL SONLAR VA ULAR USTIDA AMALLAR}
\fancyfoot[C]{\color{kul}\naz\footnotesize\thepage}

\newcommand{\masala}[1]{%
  \needspace{4\baselineskip}%
  \vspace{2.6mm}\par\noindent
  \raisebox{-0.18em}{\colorbox{usulbg}{\small\textbf{\,#1\,}}}\hspace{2mm}}

\begin{document}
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
