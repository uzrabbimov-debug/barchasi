# -*- coding: utf-8 -*-
"""Rasmni BET USTIDAN kesib oladi — yozuvlari bilan birga.

NEGA KERAK. `rasm_ajrat.py` PDF ichiga JOYLANGAN rasm obyektini
oladi. Ko'p rasm uchun bu to'g'ri, lekin XARITA uchun noto'g'ri:
darslikda xaritaning bo'yalgan qismi rastr obyekt, joy nomlari
(«Ur», «Uruk», «Shumer», «Fors ko'rfazi») esa ustiga qo'yilgan
VEKTOR MATN. Obyektni ajratganda matn qolib ketadi va varaqda
yozuvsiz rangli dog' chiqadi — izohda va'da qilingan shaharlar
ko'rinmaydi (2026-09-04 da 11-mavzuda shu holat yuzaga keldi).

Chora: rasmning bet ustidagi joyi (`get_image_rects`) topilib,
o'sha to'rtburchak MATN QATLAMI BILAN BIRGA rasmga o'giriladi.

Chekka (`--chekka`) qo'shiladi, chunki sarlavha va shartli belgilar
ko'pincha rasm ramkasidan sal tashqarida turadi.

    python tools/qollanma/rasm_kesim.py "6-sinf" 43 1
    python tools/qollanma/rasm_kesim.py "6-sinf" 43 1 --chekka 14
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import fitz

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))

import tarix_darslik as TD  # noqa: E402

CHIQISH = ILDIZ / "data" / "qollanma_rasmlari"

# 200 dpi: A4 da ~90 mm keladigan rasm uchun bosma sifati yetarli,
# fayl esa `varaq.py` ni shishirmaydi (u 900 px ga kichraytiradi).
DPI = 200


def kes(kitob: str, bet: int, nomer: int, chekka: float = 8.0) -> Path:
    """Betdagi `nomer`-rasmni matn qatlami bilan kesib saqlaydi."""
    yol = TD.pdf_yoli(kitob)
    if not yol:
        mos = [y for y in TD.manbalar() if kitob.lower() in y.lower()]
        if len(mos) != 1:
            raise SystemExit("kitob aniq emas: %d ta mos" % len(mos))
        yol = mos[0]

    d = fitz.open(yol)
    if not 1 <= bet <= d.page_count:
        raise SystemExit("bet %d kitobda yo'q (%d bet)" % (bet, d.page_count))
    sahifa = d[bet - 1]

    rasmlar = sahifa.get_images(full=True)
    if not 1 <= nomer <= len(rasmlar):
        raise SystemExit("betda %d ta rasm bor, %d so'raldi"
                         % (len(rasmlar), nomer))

    joylar = sahifa.get_image_rects(rasmlar[nomer - 1][0])
    if not joylar:
        raise SystemExit("rasmning bet ustidagi joyi topilmadi")
    # Bir rasm betda bir necha marta chizilishi mumkin — eng kattasi olinadi.
    quti = max(joylar, key=lambda r: r.get_area())
    quti = quti + (-chekka, -chekka, chekka, chekka)
    quti = quti & sahifa.rect            # bet chegarasidan chiqmasin

    pix = sahifa.get_pixmap(clip=quti, dpi=DPI)
    CHIQISH.mkdir(parents=True, exist_ok=True)
    nishon = CHIQISH / ("p%03d_%d.png" % (bet, nomer))
    pix.save(nishon)
    d.close()
    return nishon


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("kitob")
    p.add_argument("bet", type=int)
    p.add_argument("nomer", type=int, nargs="?", default=1,
                   help="betdagi rasmning tartib raqami (1 dan)")
    p.add_argument("--chekka", type=float, default=8.0,
                   help="atrofidan qo'shiladigan bo'shliq, punktda")
    a = p.parse_args(argv)

    yol = kes(a.kitob, a.bet, a.nomer, a.chekka)
    print("Yasaldi:", yol, "(%d KB)" % (yol.stat().st_size // 1024))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
