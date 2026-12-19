# -*- coding: utf-8 -*-
"""IDC "1-kitob" 9-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Nisbat, proporsiya, qism va foiz", 89--99-bet, 120 masala.
Javob kaliti kitobning 98--99-betlaridan AYNAN ko'chirilgan.

Mavzuda chizma yo'q.

SKAN KAMCHILIGI: 119-javob qatori kitob chekkasidan chiqib ketgan --
oxirgi juftlik yarim ko'ringan ("(c, e"). Mazmunan $abc=de$ dan
kelib chiqadigan olti juftlikning oxirgisi $(c;e)$ bo'lishi shart,
shu holda ko'chirilgan.

    python tools/materials/andoza/idc_alg_bob9_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC_alg_9-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 9, 89, 99, 120
NOM = "Nisbat, proporsiya, qism va foiz"

# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi shu masaladan
# oldin turadi (97-bet).
IQTIDORLI = 111


def _m(s: str) -> str:
    """Matematika rejimi; o'nli kasr verguli `{,}` ga aylanadi."""
    return "$" + s.replace(",", "{,}") + "$"


def _t(s: str) -> str:
    """Matn; faqat `{,}` qo'lda yozilgan bo'ladi."""
    return s


# --- 1-8. "N ning a/b qismini toping." ---------------------------
QISM = [(15, 2, 3), (45, 5, 9), (28, 4, 7), (48, 3, 16),
        (100, 11, 20), (380, 5, 19), (330, 5, 11), (680, 8, 17)]

# --- 9-15. "a/b qismi N ga teng bo'lgan sonni toping." -----------
QISM_TESKARI = [(2, 3, "18"), (5, 8, "40"), (1, 3, "12"),
                (4, 7, "24"), (10, 13, "120"), (7, 12, "10{,}5"),
                (11, 7, "121")]

# --- 16-22. "N ning p% ini toping." -----------------------------
FOIZ = [("45", "8 \\%"), ("360", "25\\%"), ("80", "20\\%"),
        ("400", "0{,}5\\%"), ("20", "40\\%"), ("5{,}6", "120\\%"),
        ("3{,}2", "500\\%")]

# --- 23-30. "Sonning p foizi N ga teng bo'lsa, ..." -------------
FOIZ_TESKARI = [("5", "20"), ("4", "10"), ("15", "30"),
                ("24", "4,8"), ("27", "8,1"), ("120", "144"),
                ("12", "18"), ("32", "1024")]

# --- 31-42. Qism va foizga oid matnli masalalar. ----------------
MATN1 = [
    r"Akmal ishning $\tfrac{2}{7}$ qismini bajardi. Ishning qanday "
    r"qismi bajarilmay qoldi?",
    r"Futbol to'pi sotib olish uchun 120 ming so'm pul yig'ildi. "
    r"Bu pul futbol topi narxining $\tfrac{3}{5}$ qismiga teng "
    r"bo'lsa, futbol topi necha so'm turadi?",
    r"O'quvchi kitobning $\tfrac{3}{8}$ qismini o'qib tugatdi. "
    r"Agar kitob tugashiga 160 bet qolgan bo'lsa, kitob necha "
    r"betlik?",
    r"Diskdagi fayllarning $\tfrac{2}{7}$ qismidan nusxa olindi. "
    r"Agar nusxa olinmagan fayllar 20 GB bo'lsa, qancha fayldan "
    r"nusxa olingan?",
    r"Masalalarning $\tfrac{2}{5}$ qismi geometriyaga, qolgani esa "
    r"algebraga oid. Agar o'quvchi jami 20 ta masala yechgan bo'lsa, "
    r"masalalrdan nechtasi algebraga oid edi?",
    r"Ali pulining $\tfrac{1}{3}$ qismini, Vali esa $\tfrac{1}{4}$ "
    r"qismini ishlatdi. Agar ularning pullari 60 mingdan bo'lgan "
    r"bo'lsa, jami qancha pullari qoldi?",
    r"Birinchi kun ishning $\tfrac{1}{3}$ qismi, ikkinchi kuni esa "
    r"$\tfrac{1}{4}$ qismi bajarildi. Ishning qanday qismi "
    r"bajarilmay qoldi?",
    r"50 ning $\tfrac{2}{5}$ qismiga 30 ning $\tfrac{5}{6}$ qismini "
    r"qo'shing.",
    r"Maoshning avval $\tfrac{1}{3}$ qismi, keyin esa $\tfrac{1}{4}$ "
    r"qismi ishlatilganidan keyin 2500000 so'm pul qolgan bo'lsa, "
    r"maosh qancha bo'lganini aniqlang.",
    r"Maftuna pulning $\tfrac{1}{3}$ qismiga kitob, $\tfrac{1}{6}$ "
    r"qismiga daftar va $\tfrac{1}{9}$ qismiga ruchka sotib oldi. "
    r"Agar unda 35 ming so'm puli qolgan bo'lsa, daftar qancha "
    r"turadi?",
    r"300 betli kitobning 20\%i o'qib tugatildi. Necha bet o'qilmay "
    r"qoldi?",
    r"Do'kondagi 200 ming so'mlik kiyim 30\% chegirma bilan "
    r"sotilsa, uni qanchaga sotib olish mumkin?",
]

# --- 43-55. Foizga oid matnli masalalar. ------------------------
MATN2 = [
    r"Ishchining oyligi 6 mln so'm. Agar keyingi oydan oyliklar "
    r"15\% oshayotgan bo'lsa, uning oyligi qanchaga oshadi?",
    r"Maktabdagi 400 o'quvchidan 210 tasi sport to'garaklariga "
    r"qatnashadi. Necha foiz o'quvchi sport to'garaklariga "
    r"qatnashmaydi?",
    r"Turnirda olingan 80 ta medaldan 48 tasi oltin va kumush "
    r"medallar. Bronza medallar jami medallarning necha foizini "
    r"tashkil qiladi?",
    r"Zavodda ishlaydigan 120 nafar ishchidan 48 nafari ayollar. "
    r"Erkaklar jami ishchilarning necha foizini tashkil qiladi?",
    r"Mahsulot narxi 10\% ga oshirilganidan keyin 13200 so'm "
    r"bo'ldi. Mahsulotning dastlabki narxini aniqlang.",
    r"Mahsulot narxi 20\% ga arzonlashtirilgandan so'ng 6400 so'm "
    r"bo'ldi. Mahsulotning dastlabki narxini aniqlang.",
    r"Mahsulot narxi 25\% ga oshirilgandan so'ng 50000 so'm bo'ldi. "
    r"Mahsulotning dastlabki narxini aniqlang.",
    r"500 nafar o'quvchidan 120 nafari a'lo bahoga o'qiydi. A'lo "
    r"bahoga o'qimaydigan o'quvchilar necha foizni tashkil qiladi?",
    r"400 nafar o'quvchidan 150 nafari a'lo bahoga o'qiydi. A'lo "
    r"bahoga o'qimaydigan o'quvchilar necha foizni tashkil qiladi?",
    r"Reja bo'yicha 360 ta detal tayyorlanishi kerak edi. Agar "
    r"414 ta detal tayyorlangan bo'lsa, reja necha foizga orttirib "
    r"bajarilgan?",
    r"Reja bo'yicha 450 ta detal tayyorlanishi kerak edi. Agar "
    r"522 ta detal tayyorlangan bo'lsa, reja necha foizga orttirib "
    r"bajarilgan?",
    r"18 soni 15 sonidan necha foizga ko'p?",
    r"40 soni 50 sonidan necha foizga kam?",
]

# --- 56-65. Proporsiyadan x ni toping. --------------------------
PROPORSIYA = [
    "24:x = 35:140",
    "40:x = 12:9",
    "2:3x = 5:12",
    "4:7x = 8:21",
    r"2\tfrac{4}{5}:x = 2:1\tfrac{3}{7}",
    r"3\tfrac{3}{10}:5 = x:2\tfrac{3}{11}",
    "3,2:x = 4,8:1,2",
    "2,4:x = 2,5:15",
    "1,5:8x = 2,5:40",
    "4,2:7x = 2,5:3,6",
]

# --- 66-80. Masshtab va proporsional bog'lanish. ----------------
MATN3 = [
    r"$1:5$ masshtabli chizma berilgan. Uzunligi 20 cm bo'lgan jism "
    r"chizmada necha cm joy oladi?",
    r"$1{:}1000$ masshtabli xaritada tasvirlangan 2 cm lik "
    r"yo'lakning uzunligi necha m ga teng?",
    r"$1{:}10\,000\,000$ masshtabli xaritada 2 shahar orasidagi "
    r"masofa 3 cm ga teng. Bu shaharlar orasidagi masofa necha km?",
    r"$1{:}4\,000\,000$ masshtabli ikki shahar tasvirlangan. Agar "
    r"ular orasidagi masofa 200 km bo'lsa, xaritada shaharlar "
    r"orasidagi masofa necha cm?",
    r"Orasidagi masofa 150 km bo'lgan ikki shahar "
    r"$1{:}3\,000\,000$ masshtabli xaritada orasidagi masofa necha "
    r"cm bo'ladi?",
    r"Bola 5 soatda 18 km yo'l bosdi. Xuddi shu tezlik bilan "
    r"8 soatda qancha yo'l bosib o'tadi?",
    r"800 g eritmada 120 g tuz bor, 600 g shunday eritmada necha g "
    r"tuz bor?",
    r"100 kg mevadan 60 l meva sharbati olinadi. 300 l meva "
    r"sharbati olinishi uchun qancha meva kerak?",
    r"5 litr yog'ning narxi 90 ming so'm bo'lsa, 7 litr yog'ni "
    r"qanchaga sotib olish mumkin?",
    r"Usta 20 ta detalni 6 kunda tayyorlaydi. U 9 kunda nechta "
    r"detal tayyorlaydi?",
    r"Bir ishni 6 ta usta 20 kunda bajaradi. Shu ishni 12 kunda "
    r"bajarish uchun nechta usta kerak?",
    r"Ma'lum miqdordagi pulga 20000 so'mlik mahsulotdan 12 kg sotib "
    r"olishi mumkin. Xuddi shu pulga 15000 so'mlik mahsulotdan "
    r"necha kg sotib olish mumkin?",
    r"O'quvchi kuniga 40 sahifa o'qib kitobni 7 kunda tugatdi. "
    r"Agar u kuniga 35 sahifa o'qiganida necha kunda tugatar edi?",
    r"Haydovchi 80 km/soat tezlik bilan 6 soatda manzilga yetib "
    r"boradi. U 5 soatda manziliga yetib borishi uchun tezligi "
    r"qanday bo'lishi kerak?",
    r"Ma'lum ishni 4 kishi 6 kunda tugata oladi. Xuddi shu ishni "
    r"8 kishi necha kunda tugatadi?",
]

# --- 81-90. To'g'ri/teskari proporsional bo'laklarga bo'lish. ---
BOLAK = [
    r"18 sonini 2 va 7 sonlariga to'g'ri proporsional bo'laklarga "
    r"bo'ling",
    r"28 sonini $\tfrac{1}{2}$ va $\tfrac{1}{6}$ sonlariga to'g'ri "
    r"proporsional bo'laklarga bo'ling",
    r"42 sonini 3; 4 va 7 sonlariga to'g'ri proporsional "
    r"bo'laklarga bo'ling.",
    r"100 sonini 1; 2; 3 va 4 sonlariga to'g'ri proporsional "
    r"bo'laklarga bo'ling.",
    r"240 sonini 2,8; 5,6 va 3,6 sonlariga to'g'ri proporsional "
    r"bo'laklarga bo'ling.",
    r"52 sonini 5 va 8 sonlariga teskari proporsional bo'laklarga "
    r"bo'ling.",
    r"70 sonini $\tfrac{1}{2}$ va $\tfrac{1}{3}$ sonlariga teskari "
    r"proporsional bo'laklarga bo'ling.",
    r"12 sonini 7; 14 va 28 sonlariga teskari proporsional "
    r"bo'laklarga bo'ling.",
    r"74 sonini 4; 5 va 6 sonlariga teskari proporsional "
    r"bo'laklarga bo'ling.",
    r"1,4 sonini 2; 4 va 8 sonlariga teskari proporsional "
    r"bo'laklarga bo'ling.",
]

# --- 91-95. "N ning a/b qismiga M ning qanday qismi ..." --------
QOSHIL = [
    (36, 2, 3, 24, 120, 30),
    (48, 5, 6, 30, 200, 28),
    (35, 2, 7, 40, 80, 20),
    (100, 2, 5, 200, 400, 25),
    (120, 5, 8, 20, 180, 50),
]

# --- 96-100. Ikki foizning yig'indisi necha foiz. ---------------
FOIZ_YIG = [(100, 40, 120, 15, 200), (200, 20, 150, 40, 400),
            (150, 60, 180, 10, 150), (250, 20, 240, 50, 500),
            (300, 15, 50, 30, 250)]

# --- 101-118. Foizli o'zgarish. ---------------------------------
MATN4 = [
    r"Ko'paytuvchilardan biri 10\% ga, ikkinchisi 20\% ga "
    r"orttirilsa, ko'paytma necha foizga ortadi?",
    r"Ko'paytuvchilardan biri 20\% ga, ikkinchisi 15\% ga "
    r"orttirilsa, ko'paytma necha foizga ortadi?",
    r"To'g'ri to'rtburchakning eni 20\% ga, bo'yi 30\% ga "
    r"kamaytirilsa, uning yuzi necha foizga kamayadi?",
    r"To'g'ri to'rtburchakning eni 30\% ga, bo'yi 40\% ga "
    r"kamaytirilsa, uning yuzi necha foizga kamayadi?",
    r"Kasrning surati 50\% ga, maxraji 20\% ga orttirilsa, uning "
    r"qiymati qanday o'zgaradi?",
    r"Kasrning surati 50\% ga, maxraji 20\% ga kamaytirilsa, uning "
    r"qiymati qanday o'zgaradi?",
    r"Birinchi kuni butun ish rejasining $\tfrac{1}{3}$ qismi "
    r"bajarildi. Ikkinchi kuni esa birinchi kunda bajarilgan "
    r"ishning $\tfrac{1}{4}$ qismicha ko'p ish bajarilgan bo'lsa, "
    r"shu ikki kunda ish rejasining qanday qismi bajarilgan?",
    r"Birinchi kuni butun ish rejasining $\tfrac{1}{4}$ qismi "
    r"bajarildi. Ikkinchi kuni esa birinchi kunda bajarilgan "
    r"ishning $\tfrac{1}{5}$ qismicha ko'p ish bajarilgan bo'lsa, "
    r"shu ikki kunda ish rejasining qanday qismi bajarilgan?",
    r"Birinchi kun butun yo'lning $\tfrac{1}{3}$ qismi bosib "
    r"o'tildi. Ikkinchi kun esa qolgan yo'lning $\tfrac{1}{2}$ "
    r"qismi bosib o'tildi. Shundan so'ng manzilga 12 km yo'l "
    r"qolgan bo'lsa, butun yo'l necha km edi?",
    r"Birinchi kun butun yo'lning $\tfrac{2}{7}$ qismi bosib "
    r"o'tildi. Ikkinchi kun esa qolgan yo'lning $\tfrac{3}{5}$ "
    r"qismi bosib o'tildi. Shundan so'ng manzilga 14 km yo'l "
    r"qolgan bo'lsa, butun yo'l necha km edi?",
]

# --- 111-120. Iqtidorli o'quvchilar uchun. ----------------------
IQT = [
    r"Uchta son yig'indisi 82 ga teng. Birinchi sonning ikkinchi "
    r"songa nisbati $3:4$ va ikkinchi sonning uchinchi songa "
    r"nisbati $3:5$ kabi bo'lsa, bu sonlarni toping.",
    r"Uchta son yig'indisi 132 ga teng. Birinchi sonning ikkinchi "
    r"songa nisbati $4:5$ va ikkinchi sonning uchinchi songa "
    r"nisbati $2:3$ kabi bo'lsa, bu sonlarni toping.",
    r"Proporsiyani tashkil qiluvchi to'rtta sondan dastlabki "
    r"uchtasi o'zaro $6:4:9$ nisbatda. Agar proporsiyaning birinchi "
    r"va to'rtinchi hadlari yig'indisi 144 ga teng bo'lsa, bu "
    r"sonlarni toping.",
    r"Proporsiyani tashkil qiluvchi to'rtta sondan dastlabki "
    r"uchtasi o'zaro $2:3:6$ nisbatda. Agar proporsiyaning birinchi "
    r"va to'rtinchi hadlari yig'indisi 44 ga teng bo'lsa, bu "
    r"sonlarni toping.",
    r"Bosib o'tilishi kerak bo'lgan masofa 20\% ga ortirilib, "
    r"tezlik 20\% kamaytirilsa, yo'lni bosib o'tishga ketadigan "
    r"vaqt qanday o'zgaradi?",
    r"Bosib o'tilishi kerak bo'lgan masofa 40\% ga kamaytirilib, "
    r"tezlik 50\% orttirilsa, yo'lni bosib o'tishga ketadigan vaqt "
    r"qanday o'zgaradi?",
    r"Mahsulot narxi 25\% ga oshirildi. Mahsulotning dastlabki "
    r"narxini hosil qilish uchun uning yangi narxi necha \% ga "
    r"kamaytirilishi kerak.",
    r"Mahsulot narxi 50\% ga kamaytirildi. Mahsulotning dastlabki "
    r"narxini hosil qilish uchun uning yangi narxi necha \% ga "
    r"oshirilishi kerak?",
    r"$ab=\dfrac{de}{c}$ tenglikdan to'g'ri proporsional "
    r"juftliklarni toping.",
    r"$ab=\dfrac{de}{c}$ tenglikdan teskari proporsional "
    r"juftliklarni toping.",
]


def masalalar() -> list[tuple[int, str]]:
    m: list[tuple[int, str]] = []
    n = 0

    def qosh(matn: str) -> None:
        nonlocal n
        n += 1
        m.append((n, matn))

    for son, s, mx in QISM:                             # 1-8
        qosh(r"%d ning $\tfrac{%d}{%d}$ qismini toping." % (son, s, mx))
    for s, mx, son in QISM_TESKARI:                     # 9-15
        qosh(r"$\tfrac{%d}{%d}$ qismi %s ga teng bo'lgan sonni "
             r"toping." % (s, mx, son))
    for son, p in FOIZ:                                 # 16-22
        qosh(r"$%s$ ning $%s$ ini toping." % (son, p))
    for p, son in FOIZ_TESKARI:                         # 23-30
        qosh(r"Sonning %s foizi %s ga teng bo'lsa, sonning o'zini "
             r"toping." % (p, son.replace(",", "{,}")))
    for x in MATN1:                                     # 31-42
        qosh(x)
    for x in MATN2:                                     # 43-55
        qosh(x)
    for x in PROPORSIYA:                                # 56-65
        qosh(_m(x))
    for x in MATN3:                                     # 66-80
        qosh(x)
    for x in BOLAK:                                     # 81-90
        qosh(x)
    for a, s, mx, b, c, p in QOSHIL:                    # 91-95
        qosh(r"%d ning $\tfrac{%d}{%d}$ qismiga %d ning qanday qismi "
             r"qo'shilsa, yig'indi %d ning %d\%% iga teng bo'ladi?"
             % (a, s, mx, b, c, p))
    for a, pa, b, pb, c in FOIZ_YIG:                    # 96-100
        qosh(r"%d ning %d\%% iga %d ning %d\%% i qo'shilsa, yig'indi "
             r"%d ning necha foiziga teng bo'ladi?"
             % (a, pa, b, pb, c))
    for x in MATN4:                                     # 101-110
        qosh(x)
    for x in IQT:                                       # 111-120
        qosh(x)
    return m


# Kitobning 98--99-betlaridagi JAVOBLAR bo'limi (1-120).
KALIT = [
    "10", "25", "16", "9", "55", "100", "150", "320", "27", "64",
    "36", "42", "156", "18", "77", "3,6", "90", "16", "2", "8",
    "6,72", "16", "400", "250", "200", "20", "30", "120", "150",
    "3200", r"$\tfrac{5}{7}$", "200 000", "256", "8 GB", "12",
    "85 000", r"$\tfrac{5}{12}$", "45", "6000000", "15 ming", "240",
    "140 ming", "900 ming", "47,5\\%", "40\\%", "60\\%", "12000",
    "8000", "40000", "76\\%", "62,5\\%", "15\\%", "16\\%", "20\\%",
    "20\\%", "96", "30", "1,6", "1,5", "2", "1,5", "0,8", "14,4",
    "3", "0,864", "4cm", "20m", "300km", "5cm", "5cm", "28,8", "90",
    "500", "126 ming", "30", "10", "16", "8", "96km/soat", "3",
    "4 va 14", "21 va 7", "9;12 va 21", "10;20;30 va 40",
    "56;112 va 72", "32 va 20", "28 va 42",
    r"$\tfrac{48}{7}$; $\tfrac{24}{7}$ va $\tfrac{12}{7}$",
    "30;24 va 20", "0,8;0,4 va 0,2", r"$\tfrac{1}{2}$",
    r"$\tfrac{8}{15}$", r"$\tfrac{3}{20}$", r"$\tfrac{3}{10}$",
    r"$\tfrac{3}{4}$", "29\\%", "25\\%", "72\\%", "34\\%", "24\\%",
    "32", "38", "44", "58", "25\\% ga ortadi", "37,5\\% ga kamayadi",
    r"$\tfrac{3}{4}$", r"$\tfrac{11}{20}$", "36", "49", "18,24,40",
    "32,40,60", "72;48;108 va 72", "8;12;24 va 36",
    "50\\% ga ortadi", "60\\% ga kamayadi", "20\\%", "100\\%",
    "$(a;d)$, $(a;e)$, $(b;d)$, $(b;e)$, $(c;d)$, $(c;e)$",
    "$(a;b)$, $(a;c)$, $(b;c)$, $(d;e)$",
]


BOSH = r"""%% ===============================================================
%%  IDC "1-KITOB" - 9-MAVZU
%%  "Nisbat, proporsiya, qism va foiz" (89-99-betlar, 120 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg_bob9_asl.py
%%
%%  111--120-masalalar kitobda "Iqtidorli o'quvchilar uchun"
%%  sarlavhasi ostida turadi. Mavzuda chizma yo'q.
%%
%%  Kompilyatsiya:  xelatex IDC_alg_9-mavzu_asl.tex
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
              9.\ NISBAT, PROPORSIYA, QISM VA FOIZ}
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
