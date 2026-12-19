# -*- coding: utf-8 -*-
"""`bet` oralig'idan manbani aniqlaydigan YAGONA joy.

Nega kerak. Savol `(manba_id, manba_bet, manba_raqam)` bilan yagona
ataladi. `bet` esa manba ichidagi bo'lim/fayl kodi bo'lib, oraliqlar
manbalar orasida taqsimlangan. Agent bitta JSON faylga bir necha
manbadan savol yig'ishi mumkin (mavzuni to'ldirish uchun tabiiy),
import esa butun faylga BITTA manba yozardi -- natijada Innova va
Usmonov savollari «Ruziyev» deb belgilanib qolardi.

Manba nomi mahsulotning sifat da'vosi qismi: savol qayerdan
kelganini bilmasak, kalit ishonchliligini ham baholay olmaymiz.
Shuning uchun manba `bet` dan hisoblanadi, fayl nomidan emas.

    from manbalar import manba_nomi
    manba_nomi(1108)  -> "Ruziyev mavzuli testlar"
    manba_nomi(3014)  -> "Innova to'plam 2023"
"""
from __future__ import annotations

# (quyi, yuqori, nom, yo'l) -- oraliqlar kesishmaydi
ORALIQLAR = [
    (1, 999, "DTM 2019",
     "mavzularboyicha/fizika/yangi/Fizika DTM 2019 Baza.pdf"),
    (1000, 1999, "Ruziyev mavzuli testlar",
     "mavzularboyicha/fizika/Ruziyev Akram Fizika milliy sertifikat"),
    (2000, 2099, "Ruziyev mavzuli testlar",
     "mavzularboyicha/fizika/Ruziyev Akram Fizika milliy sertifikat"),
    (3000, 3999, "Innova to'plam 2023",
     "mavzularboyicha/fizika/Ruziyev Akram Fizika milliy sertifikat"
     "/Fizika kitoblar/Innova to'plam 2023 (orginal).pdf"),
    (4000, 4999, "Usmonov test to'plami",
     "mavzularboyicha/fizika/Ruziyev Akram Fizika milliy sertifikat"
     "/Fizika kitoblar"),
    (5000, 5999, "Ruziyev mavzuli testlar",
     "mavzularboyicha/fizika/Ruziyev Akram Fizika milliy sertifikat"),
    # 6500+ -- «Fizika telegramdan yigilganlar» papkasidagi yakka
    # to'plamlar. Har fayl o'z kodini oladi (bet), savol raqami esa
    # fayl ichidagi paragraf/test raqami.
    (6540, 6541, "Do'stov masalalar to'plami",
     "mavzularboyicha/fizika/Fizika telegramdan yigilganlar"
     "/Do`stov Mexanika Masala.pdf"),
    (6543, 6543, "DTM 2004-2019 variantlari",
     "mavzularboyicha/fizika/Fizika telegramdan yigilganlar"
     "/Fizika 2004-2019 variantlar.pdf"),
    (6544, 6544, "Milliy sertifikat na'munaviy testlar (mmm)",
     "mavzularboyicha/fizika/Fizika telegramdan yigilganlar/mmm (5).pdf"),
    (6545, 6545, "Spin Fizika-2023 variantlari",
     "mavzularboyicha/fizika/Fizika telegramdan yigilganlar"
     "/Spin. Fizika-2023 Variantlar(1) (2).pdf"),
    (6546, 6546, "Testlar to'plami",
     "mavzularboyicha/fizika/Fizika telegramdan yigilganlar"
     "/Testlar to`plami!!!  (2).pdf"),
]

# DTM kitobining varaqlari 1..999 oralig'ida, Ruziyev nazorat
# testlarining kodlari ham (11..410) shu yerga tushadi. Ularni
# ajratish uchun DTM qatorlarida `bolim` to'ldirilgan bo'ladi --
# `manba_nomi` ni faqat `bolim` YO'Q qatorlarga qo'llang.
NAZORAT_QUYI, NAZORAT_YUQORI = 11, 999


def manba_nomi(bet: int, dtm: bool = False) -> str:
    """`bet` qaysi to'plamga tegishli. `dtm=True` -- DTM kitobi qatori."""
    if dtm:
        return "DTM 2019"
    if NAZORAT_QUYI <= bet <= NAZORAT_YUQORI:
        return "Ruziyev mavzuli testlar"
    for quyi, yuqori, nom, _ in ORALIQLAR:
        if quyi <= bet <= yuqori:
            return nom
    raise ValueError(f"bet={bet} hech bir oraliqqa tushmadi -- "
                     f"yangi manba qo'shilsa `ORALIQLAR` ga yozing")


def manba_yoli(nom: str) -> str:
    for _, _, n, yol in ORALIQLAR:
        if n == nom:
            return yol
    raise ValueError(f"`{nom}` manbasining yo'li noma'lum")


def nomlar() -> list[str]:
    korilgan, natija = set(), []
    for _, _, nom, _ in ORALIQLAR:
        if nom not in korilgan:
            korilgan.add(nom)
            natija.append(nom)
    return natija


# ── Savollar tartibi ────────────────────────────────────────────
# Qism-mavzu ichida savollar shu tartibda beriladi: avval Innova,
# keyin BMBA yillar bazalari, keyin DTM, oxirida qolganlari. Har
# blok ichida OSONDAN QIYINGA (`daraja` 1..5).
#
# Sabab: birinchi marta ishlayotgan o'quvchi qiyin savolga duch
# kelsa to'xtab qoladi. Manba tartibi esa mustaqil talab -- Innova
# tushunarli tuzilgan, DTM esa imtihon darajasi.
MANBA_TARTIBI = {
    "Innova to'plam 2023": 1,
    "BMBA yillar bazalari": 2,
    "DTM 2019": 3,
    "DTM 2020": 3,
    "DTM 2021": 4,
    "DTM 2004-2019 variantlari": 4,
}
QOLGANLAR_TARTIBI = 5


def savol_tartibi(manba_nom: str, daraja: int | None,
                  bet: int = 0, raqam: int = 0) -> tuple:
    """Qism-mavzu ichidagi saralash kaliti.

    (manba bloki, qiyinlik, manbadagi o'rin) -- oxirgisi bir xil
    qiyinlikdagi savollar tartibi barqaror bo'lishi uchun.
    """
    return (MANBA_TARTIBI.get(manba_nom, QOLGANLAR_TARTIBI),
            daraja if daraja is not None else 3, bet, raqam)
