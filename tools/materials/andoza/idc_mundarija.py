# -*- coding: utf-8 -*-
"""IDC "Geometriya" kitobining bosma mundarijasi va uni reyestr bilan
solishtirish.

    venv/Scripts/python.exe tools/materials/andoza/idc_mundarija.py

Mundarija kitobning 2-varag'idan (muqovadan keyingi bet) ko'chirilgan.
Kitobda har qatorning o'ng tomonidagi son -- bobning BOSHLANISH beti;
bob oxiri keyingi bob boshlanishidan bitta kam, oxirgi bob esa 381-bet
bilan tugaydi.

Skript `idc_boblar.py` reyestridagi nom va betlarni shu mundarija bilan
solishtiradi: nomi, boshlanish va tugash beti. Farq bo'lsa chiqish kodi 1.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from idc_boblar import BOBLAR                            # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

OXIRGI_BET = 381

# (bob, kitobdagi nom, boshlanish beti) -- bosma mundarijadan
MUNDARIJA = [
    (1, "Burchaklar va masofalar", 3),
    (2, "Parallel to'g'ri chiziqlarda burchaklar", 12),
    (3, "Uchburchakda burchaklar", 21),
    (4, "Uchburchak tengsizligi", 39),
    (5, "To'g'ri burchakli uchburchak", 50),
    (6, "Sinuslar va kosinuslar teoremasi", 64),
    (7, "Uchburchak yuzi. 1-qism", 80),
    (8, "Uchburchak bissektrisasi va uning xossalari", 94),
    (9, "Uchburchak medianasi va uning xossalari", 108),
    (10, "Uchburchaklar o'xshashligi", 121),
    (11, "Uchburchak yuzi. 2-qism", 137),
    (12, "To'rtburchaklar", 152),
    (13, "Romb va uning xossalari", 167),
    (14, "Parallelogramm va uning xossalari", 180),
    (15, "Trapetsiya", 194),
    (16, "Trapetsiya yuzi", 208),
    (17, "Ko'pburchaklar", 220),
    (18, "Aylana va doira", 231),
    (19, "Aylanada burchaklar", 245),
    (20, "Vatar, urinma va kesuvchining xossalari", 258),
    (21, "Uchburchakka ichki chizilgan aylana", 271),
    (22, "Uchburchakka tashqi chizilgan aylana", 284),
    (23, "To'rtburchak va aylana", 297),
    (24, "Trapetsiya va aylana", 311),
    (25, "Ko'pburchak va aylana", 322),
    (26, "Koordinatalar sistemasi", 332),
    (27, "Vektorlar. 1-qism", 341),
    (28, "Vektorlar. 2-qism", 349),
    (29, "To'g'ri chiziq va aylana tenglamasi", 360),
    (30, "Cheva, Menelay, Karno va Styuart teoremalari", 373),
]


def betlar() -> dict[int, tuple[str, int, int]]:
    """Mundarijadan har bobning nomi va bet oralig'i."""
    natija = {}
    for i, (raqam, nom, bosh) in enumerate(MUNDARIJA):
        oxir = (MUNDARIJA[i + 1][2] - 1 if i + 1 < len(MUNDARIJA)
                else OXIRGI_BET)
        natija[raqam] = (nom, bosh, oxir)
    return natija


def main() -> int:
    kitob = betlar()
    farq = []
    print("=== IDC Geometriya: mundarija <-> reyestr ===")
    if set(kitob) != set(BOBLAR):
        farq.append("bob raqamlari to'plami farq qiladi")
    for raqam in sorted(kitob):
        nom, bosh, oxir = kitob[raqam]
        b = BOBLAR.get(raqam)
        if not b:
            farq.append("%d-bob reyestrda yo'q" % raqam)
            continue
        xato = []
        if b.nom != nom:
            xato.append("nom: '%s' != '%s'" % (b.nom, nom))
        if b.bet_bosh != bosh:
            xato.append("bosh bet: %d != %d" % (b.bet_bosh, bosh))
        if b.bet_oxir != oxir:
            xato.append("oxirgi bet: %d != %d" % (b.bet_oxir, oxir))
        if xato:
            farq.append("%d-bob -- %s" % (raqam, "; ".join(xato)))
        print("  %-4s %2d. %-46s %3d-%3d bet"
              % ("OK" if not xato else "XATO", raqam, nom, bosh, oxir))
    print()
    if farq:
        print("NATIJA: %d ta farq" % len(farq))
        for f in farq:
            print("  - %s" % f)
        return 1
    print("NATIJA: reyestr kitob mundarijasi bilan AYNAN mos (30 bob)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
