# -*- coding: utf-8 -*-
"""STEREOMETRIYA to'plamining 8-mavzusi ASL KO'CHIRMASI (.tex).

Mavzu: "Silindr", kitobning 81--91-beti, 60 masala. Javob kaliti
91-betdan AYNAN ko'chirilgan.

BET XARITASI: kitob 81..91 = PDF 81..91.

TEKSHIRUV (`scratchpad/st3/oqilgan8.txt`): 60 masalaning HAMMASI
kitob kaliti bilan AYNAN mos keldi; har biri mustaqil hisoblab
tekshirildi. KEY_MISMATCH YO'Q.

SKAN CHEKLOVI VA UNING HAL QILINISHI (taxmin QILINMADI):
  * 51 --- "perpendikulyar kesimi yuzi ... ga" dagi son 88-betning
    o'ng chetida kesilgan edi; 89-bet skanida shu chet ko'rinadi
    ("zi 9pi") -- SOURCE_VERIFIED, kalit 36pi ham shuni tasdiqlaydi
    (36pi = 9pi * 4).

FAQAT CHIZMADA BOR MA'LUMOT (matnda yo'q, shuning uchun chizma
MAJBURIY): 41, 42 (AB, AO_1, burchak), 52, 53 (HF, FE), 54
(EF=12, O_2B, O_2I), 56 (balandlik 12), 60 (AC, BC).

KITOB IMLOSI (AYNAN saqlanadi):
  * 2 --- "Slindr yon sirti"; 31, 41, 42, 43, 48, 53 --- "slindr";
  * 36 --- "$V_{slindr}$";
  * 43 --- "paralllelepiped";
  * 53 --- "radiusi 3ga teng" (probel yo'q);
  * 58, 59 --- "Silidr asosining radiusi".

CHIZMALAR. 18 masalada chizma bor; `idc_ster_silindr`
yordamchilari orqali TikZ da qayta chizilgan
(RECONSTRUCTED_VECTOR). 52 va 53 da kitob idishni QIYSHIQ
chizgan; bu yerda idish tik, suv sathi qiya qilib chizildi ---
matematik jihatdan ayni bir narsa.

    python tools/materials/andoza/idc_ster_bob8_asl.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from idc_ster_prizma import prizma  # noqa: E402
from idc_ster_silindr import (  # noqa: E402
    PUNKTIR, ogdirilgan, ogma, quvur, silindr, tortburchak, yoyilma)

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "STER_8-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 8, 81, 91, 60
NOM = "Silindr"

R, H = 1.45, 2.9
NUQTA4 = {"O": ("mp", 0), "A": ("p", 0), "B": ("u", 0),
          "C": ("u", 180), "D": ("p", 180)}
BELGI4 = {"O": "below", "A": "right", "D": "left",
          "B": "above right", "C": "above left"}


def _quti_silindr() -> str:
    """43-masala: parallelepiped eritilib silindr yasaladi."""
    quti = prizma([(0, 0), (2.0, 0), (2.0, 1.9), (0, 1.9)], 1.9,
                  ("D", "C", "B", "A", "H", "G", "F", "E"),
                  yoz=[("D", "C", "8", 0, -0.30),
                       ("C", "B", "6", 0.26, -0.10),
                       ("D", "H", r"$2\pi$", -0.34, 0)],
                  masshtab=0.74)
    sil = silindr(1.05, 1.8,
                  nuqta={"L": ("u", 180), "P": ("u", 0),
                         "M": ("p", 180), "N": ("p", 0),
                         "O": ("mp", 0)},
                  yoz=[("O", "N", "2", 0, 0.14)],
                  belgi={"L": "above left", "P": "above right",
                         "M": "left", "N": "right", "O": "below"},
                  masshtab=0.74)
    return ("%s\\ $\\Rightarrow$\\ %s" % (quti, sil))


def chizmalar() -> dict[int, str]:
    return {
        1: silindr(R, H, nuqta=NUQTA4, belgi=BELGI4,
                   yoz=[("O", "A", "4", 0, 0.16),
                        ("A", "B", "6", 0.22, 0)]),
        6: silindr(R, H, nuqta=NUQTA4, belgi=BELGI4,
                   chiziq=[("D", "B", PUNKTIR)],
                   yoz=[("D", "B", "10", -0.10, 0.16),
                        ("A", "B", "8", 0.22, 0)]),
        11: silindr(R, H, nuqta=NUQTA4, belgi=BELGI4,
                    yoz=[("O", "A", "2", 0, 0.16),
                         ("A", "B", "3", 0.22, 0)]),
        16: silindr(R, H, nuqta=NUQTA4, belgi=BELGI4,
                    yoz=[("O", "A", "6", 0, 0.16),
                         ("A", "B", "10", 0.24, 0)]),
        21: silindr(R, H, nuqta=NUQTA4, belgi=BELGI4,
                    chiziq=[("O", "B", PUNKTIR)],
                    yoz=[("O", "B", "17", -0.26, 0.06),
                         ("A", "B", "15", 0.24, 0)]),
        26: tortburchak(2.5, 1.85,
                        yoz=[(1.25, 2.10, "4"), (-0.28, 0.92, "3")]),
        31: yoyilma(1.15, 2.5, 2.5, ("A", "B", "B_1", "A_1"),
                    yoz=[(-1.55, 1.25, "$C$")]),
        36: yoyilma(1.15, 2.5, 2.5, ("A", "B", "B_1", "A_1"),
                    yoz=[(-1.70, 1.25, "5"), (-1.55, 2.55, "$C$")]),
        41: silindr(R, H,
                    nuqta={"O_1": ("mu", 0), "A": ("u", 175),
                           "D": ("u", 265), "O": ("mp", 0),
                           "B": ("p", 175), "C": ("p", 265)},
                    belgi={"O_1": "right", "A": "left", "D": "below",
                           "O": "right", "B": "left", "C": "below"},
                    chiziq=[("O_1", "A", ""), ("O_1", "D", ""),
                            ("A", "B", PUNKTIR), ("D", "C", PUNKTIR),
                            ("O_1", "O", PUNKTIR), ("O", "B", PUNKTIR),
                            ("O", "C", PUNKTIR)],
                    yoz=[("O_1", "A", "4", 0, 0.16),
                         ("A", "B", "6", -0.26, 0)],
                    erkin=[(0.30, H - 0.48, r"$60^\circ$")]),
        42: silindr(R, H,
                    nuqta={"O_1": ("mu", 0), "A": ("u", 175),
                           "D": ("u", 305), "O": ("mp", 0),
                           "B": ("p", 175), "C": ("p", 305)},
                    belgi={"O_1": "right", "A": "left", "D": "below",
                           "O": "right", "B": "left", "C": "below"},
                    chiziq=[("O_1", "A", ""), ("O_1", "D", ""),
                            ("A", "B", PUNKTIR), ("D", "C", PUNKTIR),
                            ("O_1", "O", PUNKTIR), ("O", "B", PUNKTIR),
                            ("O", "C", PUNKTIR)],
                    yoz=[("O_1", "A", "6", 0, 0.16),
                         ("A", "B", "10", -0.30, 0)],
                    erkin=[(0.30, H - 0.48, r"$120^\circ$")]),
        43: _quti_silindr(),
        45: quvur(1.55, 0.80, 2.5,
                  nuqta={"A": ("u", 180), "B": ("p", 180),
                         "C": ("p2", 200), "O": ("mp", 0)},
                  belgi={"A": "left", "B": "left", "C": "below",
                         "O": "right"},
                  chiziq=[("O", "B", PUNKTIR), ("O", "C", PUNKTIR)],
                  yoz=[("O", "B", "6", -0.10, 0.16),
                       ("O", "C", "3", 0.02, 0.16),
                       ("A", "B", r"$\frac{30}{\pi}$", -0.34, 0)]),
        47: ogma(1.35, 2.6, 1.05,
                 nuqta={"O": ("mp", 0), "O_1": ("mu", 0),
                        "A": ("p", 0), "B": ("u", 0),
                        "F": ("xy", (2.40, 0.0))},
                 belgi={"O": "below left", "O_1": "above",
                        "A": "below right", "B": "above right",
                        "F": "below right"},
                 chiziq=[("A", "B", ""), ("B", "F", ""),
                         ("O", "A", PUNKTIR)],
                 yoz=[("A", "B", r"$6\sqrt{3}$", -0.34, 0.06),
                      ("O", "A", "4", 0, 0.16),
                      ("A", "F", r"$60^\circ$", -0.30, 0.18)]),
        52: ogdirilgan(1.35, 3.0, suv_chap=2.25, suv_ong=3.0,
                       nuqta={"H": ("xy", (-1.35, 2.25)),
                              "F": ("xy", (-1.35, 3.0)),
                              "E": ("xy", (1.35, 3.0))},
                       belgi={"H": "left", "F": "left",
                              "E": "above right"},
                       yoz=[("H", "F", "3", -0.24, 0),
                            ("H", "E", "9", -1.10, -1.10)]),
        53: ogdirilgan(1.35, 3.0, suv_chap=1.5, suv_ong=3.0,
                       nuqta={"H": ("xy", (-1.35, 1.5)),
                              "F": ("xy", (-1.35, 3.0)),
                              "E": ("xy", (1.35, 3.0))},
                       belgi={"H": "left", "F": "left",
                              "E": "above right"},
                       yoz=[("H", "E", "6", -1.10, -0.75)]),
        54: silindr(1.55, 3.0,
                    nuqta={"O_2": ("mu", 0), "O_1": ("mp", 0),
                           "E": ("u", 180), "F": ("p", 180),
                           "A": ("u", 300), "B": ("u", 30),
                           "D": ("p", 300), "C": ("p", 30),
                           "I": ("xy", (1.03, 2.75))},
                    belgi={"O_2": "left", "O_1": "right",
                           "E": "above left", "F": "below left",
                           "A": "below", "B": "above right",
                           "D": "below", "C": "right",
                           "I": "above right"},
                    chiziq=[("A", "B", ""), ("D", "C", PUNKTIR),
                            ("A", "D", ""), ("B", "C", ""),
                            ("O_2", "B", ""), ("O_2", "I", ""),
                            ("O_1", "O_2", PUNKTIR)],
                    yoz=[("O_2", "B", r"$4\sqrt{2}$", -0.10, 0.22),
                         ("O_2", "I", "4", 0.02, -0.22),
                         ("E", "F", "12", -0.30, 0)]),
        56: silindr(1.55, 3.0,
                    nuqta={"O_2": ("mu", 0), "O_1": ("mp", 0),
                           "B": ("u", 180), "C": ("u", 10),
                           "F": ("u", 65), "A": ("p", 185),
                           "D": ("p", 10), "E": ("p", 320),
                           "G": ("xy", (-0.05, 1.55)),
                           "H": ("xy", (0.95, 1.62))},
                    belgi={"O_2": "above", "O_1": "right",
                           "B": "above left", "C": "above right",
                           "F": "above", "A": "left", "D": "right",
                           "E": "below right", "G": "left",
                           "H": "above right"},
                    chiziq=[("F", "E", PUNKTIR),
                            ("O_2", "O_1", PUNKTIR),
                            ("G", "H", PUNKTIR),
                            ("O_1", "A", PUNKTIR)],
                    yoz=[("F", "E", r"$6\sqrt{5}$", 0.34, 0.20),
                         ("O_1", "A", "10", 0.02, -0.20),
                         ("B", "A", "12", -0.32, 0)]),
        60: silindr(1.45, 2.9,
                    nuqta={"A": ("u", 150), "B": ("p", 330),
                           "C": ("p", 250)},
                    belgi={"A": "above left", "B": "below right",
                           "C": "below left"},
                    chiziq=[("A", "C", PUNKTIR), ("C", "B", PUNKTIR)],
                    yoz=[("A", "C", "12", 0.30, 0.10),
                         ("C", "B", "5", 0, 0.16)]),
    }


MATN: dict[int, str] = {
    1: r"$OA=4$; $BA=6$; $S_{yon}=?$",
    2: r"Silindr asosining radiusi 8 ga, balandligi esa 10 ga "
       r"teng. Slindr yon sirti yuzini toping.",
    3: r"Silindrning balandligi asosining radiusiga teng. Agar "
       r"silindrning yon sirti $32\pi$ ga teng bo'lsa, asosining "
       r"yuzini toping.",
    4: r"Silindr yon sirtining yuzi asosining yuzidan 3 marta "
       r"katta. Silindr balandligini asosining diametriga "
       r"nisbatini toping.",
    5: r"Silindr balandligi asosining radiusidan 2 ga katta. "
       r"Agar silindr yon sirti $96\pi$ ga teng bo'lsa, asosining "
       r"radiusini toping.",
    6: r"$DB=10$; $AB=8$; $S_{yon}=?$",
    7: r"O'q kesimi yuzi 20 ga teng bo'lgan silindrning yon "
       r"sirtini toping.",
    8: r"Silindrning balandligi 5 ga, o'q kesimining diagonali "
       r"13 ga teng. Silindr yon sirti yuzini toping.",
    9: r"Silindr o'q kesimi tomoni 12 ga teng bo'lgan kvadratdan "
       r"iborat. Silindr yon sirtini toping.",
    10: r"Silindr o'q kesimi diagonalining asos tekisligi bilan "
        r"hosil qilgan burchagi kosinusi $\frac{3}{5}$ ga teng. "
        r"Agar silindr yon sirtining yuzi $192\pi$ ga teng bo'lsa, "
        r"uning balandligini toping.",
    11: r"$OA=2$; $AB=3$; $S_{to'la}=?$",
    12: r"Asosining radiusi 3 ga, balandligi 5 ga teng bo'lgan "
        r"silindrning to'la sirtini toping.",
    13: r"Silindrning o'q kesimi perimetri 40 ga teng kvadratdan "
        r"iborat. Silindr to'la sirtini toping.",
    14: r"Silindrning balandligi asosining diametriga teng. Agar "
        r"silindrning to'la sirti $96\pi$ ga teng bo'lsa, "
        r"asosining yuzini toping.",
    15: r"Silindrning to'la sirti yon sirtidan 3 marta katta. "
        r"Silindr asosining radiusini balandligiga nisbatini "
        r"toping.",
    16: r"$OA=6$; $AB=10$; $V=?$",
    17: r"Asosining radiusi 5 ga, balandligi 4 ga teng bo'lgan "
        r"silindr hajmini toping.",
    18: r"Asosining radiusi 5 ga, balandligi 3 ga teng bo'lgan "
        r"silindr hajmini toping.",
    19: r"Silindr asos aylanasining uzunligi $16\pi$ ga, "
        r"balandligi 5 ga teng. Silindr hajmini toping.",
    20: r"Silindr asos aylanasining uzunligi $18\pi$ ga, "
        r"balandligi 4 ga teng. Silindr hajmini toping.",
    21: r"$OB=17$; $AB=15$; $V=?$;",
    22: r"Silindr ostki asosi markazidan ustki asosidagi aylanada "
        r"olingan nuqtagacha bo'lgan masofa 7 ga teng. Agar "
        r"silindr balandligi 4 ga teng bo'lsa, uning hajmini "
        r"toping.",
    23: r"Silindr o'q kesimi yuzi 100 ga teng bo'lgan kvadratdan "
        r"iborat. Silindr hajmini toping.",
    24: r"Silindr o'q kesimi kvadratdan iborat. Silindr yon sirti "
        r"$196\pi$ ga teng bo'lsa, uning hajmini toping.",
    25: r"Silindr balandligi asosining radiusidan 3 marta katta. "
        r"Agar silindr yon sirti $216\pi$ ga teng bo'lsa, uning "
        r"hajmini toping.",
    26: r"Quyidagi $ABCD$ to'g'ri to'rtburchakni $AD$ tomoni "
        r"atrofida $360^\circ$ burchakka aylantirishdan hosil "
        r"bo'lgan jismning hajmini toping.",
    27: r"To'g'ri to'rtburchakning tomonlari 2 va 3 ga teng. Bu "
        r"to'g'ri to'rtburchakni uning kichik tomoni atrofida "
        r"$360^\circ$ ga aylantirishdan hosil bo'lgan jismning "
        r"to'la sirtini toping.",
    28: r"To'g'ri to'rtburchakning bir tomoni 2 ga, diagonali esa "
        r"4 ga teng. Bu to'g'ri to'rtburchakni uning kichik "
        r"tomoni atrofida $360^\circ$ ga aylantirishdan hosil "
        r"bo'lgan jismning hajmini toping.",
    29: r"To'g'ri to'rtburchakning tomonlari 12 va 18 ga teng. Bu "
        r"to'g'ri to'rtburchakni katta tomoni atrofida "
        r"$360^\circ$ ga aylantirishdan hosil bo'lgan jism hajmi "
        r"$V_1$ ga, kichik tomoni atrofida $360^\circ$ ga "
        r"aylantirishdan hosil bo'lgan jism hajmi esa $V_2$ ga "
        r"teng. $\frac{V_1}{V_2}$ ning qiymatini toping.",
    30: r"To'g'ri to'rtburchak bir tomoni 6 ga, diagonali esa 10 "
        r"ga teng. Bu to'g'ri to'rtburchakni katta tomoni "
        r"atrofida $360^\circ$ ga aylantirishdan hosil bo'lgan "
        r"jism hajmi $V_1$ ga, kichik tomoni atrofida $360^\circ$ "
        r"ga aylantirishdan hosil bo'lgan jism hajmi esa $V_2$ ga "
        r"teng. $\frac{V_1}{V_2}$ ning qiymatini toping.",
    31: r"Slindr yon sirtining yoyilmasi $ABA_1B_1$ kvadratdan "
        r"iborat. $AB=12$; $AO=?$",
    32: r"Silindr yon sirtining yoyilmasi tomoni 8 ga teng "
        r"kvadratdan iborat. Silindr hajmini toping.",
    33: r"Tomoni 18 ga teng kvadratdan silindr o'ralgan. Silindr "
        r"hajmini toping.",
    34: r"Silindr yon sirtining yoyilmasi diagonali 8 ga teng "
        r"to'g'ri to'rtburchakdan iborat bo'lib bu diagonal asos "
        r"tekisligi bilan $30^\circ$ burchak tashkil qiladi. "
        r"Silindr hajmini toping.",
    35: r"Silindrning balandligi 5 ga, yon sirti yoyilmasining "
        r"perimetri 26 ga teng. Silindr asosining radiusini "
        r"toping.",
    36: r"$V_{slindr}=\frac{720}{\pi}$; $BA=5$; Silindr yon sirti "
        r"yoyilmasi $ABA_1B_1$; $P_{ABB_1A_1}=?$",
    37: r"Silindr asosining radiusi 3 ga teng. Yon sirtining "
        r"yoyilmasi kvadratdan iborat. Silindr hajmini toping.",
    38: r"Tomonlari 4 va 6 ga teng bo'lgan ikkita to'g'ri "
        r"to'rtburchak berilgan. Bu to'g'ri to'rtburchaklardan "
        r"ikki xil silindr o'ralgan. Silindrlar hajmlari "
        r"nisbatini toping.",
    39: r"Silindr balandligi $h$ ga, yon sirti yoyilmasining "
        r"diagonali $d$ ga teng. Silindr hajmini toping.",
    40: r"Silindr yon sirti yoyilmasining diagonali $d$ ga teng "
        r"bo'lib, asos tekisligi bilan $\alpha$ burchak tashkil "
        r"qiladi. Silindr hajmini toping.",
    41: r"$AB=6$; $AO_1=4$; $\angle AO_1D=60^\circ$; $BOCADO_1$ "
        r"slindr bo'lagining hajmini toping.",
    42: r"$AB=10$; $AO_1=6$; $\angle AO_1D=120^\circ$; "
        r"$BOCADO_1$ slindr bo'lagining hajmini toping.",
    43: r"Qirralari $2\pi, 6, 8$ bo'lgan to'g'ri burchakli "
        r"paralllelepiped eritilib, radiusi 2 ga teng slindr "
        r"yasaldi. $LM=?$",
    44: r"O'lchamlari 9; 6; $3\pi$ ga teng bo'lgan to'g'ri "
        r"burchakli parallelepiped ko'rinishidagi metall eritilib, "
        r"radiusi 3 ga teng bo'lgan silindr shakliga keltirildi. "
        r"Silindrning balandligini toping.",
    45: r"$OB=6$ dm, $OC=3$ dm, $AB=\frac{30}{\pi}dm$. Metall "
        r"quvurlar orasini suv bilan to'ldirish uchun necha litr "
        r"suv zarur bo'ladi?",
    46: r"Radiuslari 2 dm va 4 dm, balandligi esa $\frac{20}{\pi}$ "
        r"dm bo'lgan metall quvurlar ichma ich joylashgan. "
        r"Quvurlar orasini suv bilan to'ldirish uchun necha litr "
        r"suv zarur bo'ladi?",
    47: r"Og'ma slindrda: $AB=6\sqrt{3}$; $OA=4$; "
        r"$\angle BAF=60^\circ$; $V=?$",
    48: r"Og'ma slindr asosining radiusi 3 ga, yasovchisi 8 ga "
        r"teng. Agar yasovchi va asos tekisligi orasidagi "
        r"burchagi $30^\circ$ ga teng bo'lsa, silindr hajmini "
        r"toping.",
    49: r"Og'ma silindr yasovchisi asos tekisligi bilan "
        r"$30^\circ$ li burchak tashkil qiladi. Silindr asosining "
        r"radiusi 8 ga teng bo'lsa, perpendikulyar kesim yuzini "
        r"toping.",
    50: r"Og'ma silindr yasovchisi asos tekisligi bilan "
        r"$60^\circ$ li burchak tashkil qiladi. Silindrning "
        r"perpendikulyar kesim yuzi $20\pi$ ga teng bo'lsa, "
        r"asosining yuzini toping.",
    51: r"Og'ma silindrning perpendikulyar kesimi yuzi $9\pi$ ga, "
        r"yasovchisi 4 ga teng. Silindr hajmini toping.",
    52: r"Balandligi 12 ga, radiusi 4 ga teng bo'lgan silindr "
        r"shakldagi idish suvga to'ldirildi va og'dirildi. "
        r"$HF=9$; $FE=3$; Idishda qolgan suvning hajmini toping.",
    53: r"Balandligi 12 ga, radiusi 3ga teng bo'lgan slindr "
        r"shaklidagi idish suvga to'ldirildi va og'dirildi. "
        r"$HF=6$; Idishda qolgan suvning hajmini toping.",
    54: r"Silindrda: $AD\parallel BC\parallel O_1O_2$; $EF=12$; "
        r"$O_2B=4\sqrt{2}$; $O_2I=4$; $S_{ABCD}=?$",
    55: r"Silindrning balandligi 18 ga, asosining radiusi "
        r"$\sqrt{41}$ ga teng. Silindr o'qiga parallel tekislik "
        r"bilan kesildi. Silindr o'qidan ushbu tekislikkacha "
        r"bo'lgan masofa 4 ga teng. Kesim yuzini toping.",
    56: r"Silindrda: $FE=6\sqrt{5}$; $O_1A=10$; $O_2O_1$ va $FE$ "
        r"orasidagi eng qisqa masofa $GH$ bo'lsa, $GH=?$",
    57: r"$AB=26$ kesmaning uchlari silindrning ostki va ustki "
        r"asoslarida yotadi. Silindrning balandligi 10 ga, "
        r"asosining radiusi 13 ga teng. Silindr o'qi va $AB$ "
        r"kesma orasidagi eng qisqa masofani toping.",
    58: r"Silidr asosining radiusi 12 ga teng. Tekislik silindr "
        r"yon sirtini kesib o'tadi va asos tekisligi bilan "
        r"$60^\circ$ li burchak tashkil qiladi. Kesim yuzini "
        r"toping.",
    59: r"Silidr asosining radiusi 8 ga teng. Tekislik silindr "
        r"yon sirtini kesib o'tadi va asos tekisligi bilan "
        r"$30^\circ$ li burchak tashkil qiladi. Kesim yuzini "
        r"toping.",
    60: r"Silindr ustki asosining aylanasida $A$ nuqta olingan. "
        r"$B$ nuqta silindr ostki asosidagi $A$ dan eng katta "
        r"uzoqlikda joylashgan nuqta. $C$ nuqta ostki asos "
        r"aylanasida shunday olinganki $AC=12$, $BC=5$. $AB$ ni "
        r"toping.",
}

KALIT = [
    r"$48\pi$", r"$160\pi$", r"$16\pi$", r"$\frac{3}{4}$", "6",
    r"$48\pi$", r"$20\pi$", r"$60\pi$", r"$144\pi$", "16",
    r"$20\pi$", r"$48\pi$", r"$150\pi$", r"$16\pi$", "2",
    r"$360\pi$", r"$100\pi$", r"$75\pi$", r"$320\pi$", r"$324\pi$",
    r"$960\pi$", r"$132\pi$", r"$250\pi$", r"$686\pi$", r"$648\pi$",
    r"$48\pi$", r"$30\pi$", r"$24\pi$", r"$\frac{2}{3}$",
    r"$\frac{3}{4}$", r"$\frac{6}{\pi}$", r"$\frac{128}{\pi}$",
    r"$\frac{1458}{\pi}$", r"$\frac{48}{\pi}$", r"$\frac{4}{\pi}$",
    "58", r"$54\pi^2$", "$2:3$ yoki $3:2$",
    r"$\frac{h(d^2-h^2)}{4\pi}$",
    r"$\frac{d^3\sin 2\alpha\cos\alpha}{8\pi}$",
    r"$16\pi$", r"$120\pi$", "24", "18", r"$810\,litr$",
    r"$240\,litr$", r"$144\pi$", r"$36\pi$", r"$32\pi$",
    r"$\frac{40\sqrt{3}\pi}{3}$", r"$36\pi$", r"$168\pi$",
    r"$81\pi$", "96", "180", r"$\sqrt{91}$", "5", r"$288\pi$",
    r"$\frac{128\sqrt{3}\pi}{3}$", "13",
]

BOSH = r"""%% ===============================================================
%%  STEREOMETRIYA - 8-MAVZU
%%  "Silindr"
%%  (81-91-betlar, 60 masala, 18 chizma)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_ster_bob8_asl.py
%%
%%  60/60 masala kitob kaliti bilan tekshirilgan, ziddiyat yo'q.
%%
%%  Kompilyatsiya:  xelatex STER_8-mavzu_asl.tex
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
\fancyhead[L]{\color{brand}\naz\footnotesize 8.\ SILINDR}
\fancyfoot[C]{\color{kul}\naz\footnotesize\thepage}

\newcommand{\masala}[1]{%
  \needspace{4\baselineskip}%
  \par\vspace{1.6mm}\noindent
  {\color{brand}\naz\footnotesize\textbf{#1.}}\ \ignorespaces}

\newcommand{\chizma}[1]{\par\vspace{1.2mm}\centerline{%
  \raisebox{0pt}{#1}}\par\vspace{0.9mm}}

\begin{document}

{\centering{\color{brand}\naz\Large\textbf{8.\ Silindr}}\par
\vspace{1mm}}

\begin{multicols}{2}
\raggedcolumns
"""

OXIR = r"""
\end{multicols}

\vspace{3mm}
{\centering{\color{brand}\naz\large\textbf{JAVOBLAR}}\par
\vspace{1.5mm}}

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
    yoq = sorted(set(range(1, JAMI + 1)) - set(MATN))
    ortiq = sorted(set(MATN) - set(range(1, JAMI + 1)))
    if yoq or ortiq:
        raise SystemExit("XATO: masala tartibi uzilgan. "
                         "Yo'q: %s * ortiq: %s" % (yoq, ortiq))
    if len(KALIT) != JAMI:
        raise SystemExit("XATO: kalitda %d ta javob (kerak %d)"
                         % (len(KALIT), JAMI))

    ch = chizmalar()
    tana = [BOSH]
    for no in range(1, JAMI + 1):
        matn = MATN[no]
        if no in ch:
            matn = "%s\\chizma{%s}" % (matn, ch[no])
        tana.append("\n\\masala{%d} %s\n" % (no, matn))
    tana.append(OXIR % "\n".join("\\item %s" % j for j in KALIT))

    CHIQISH.parent.mkdir(parents=True, exist_ok=True)
    CHIQISH.write_text("".join(tana), encoding="utf-8")
    print("Yozildi: %s" % CHIQISH.relative_to(ILDIZ))
    print("  masala: %d" % JAMI)
    print("  chizma: %d" % len(ch))
    print("  javob kaliti: %d ta" % len(KALIT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
