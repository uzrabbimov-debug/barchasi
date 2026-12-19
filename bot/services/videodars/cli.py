# -*- coding: utf-8 -*-
"""Alohida jarayonda render: `python -m bot.services.videodars.cli <kod> <chiqish.mp4>`.

Render CPU'ni 1–2 daqiqa band qiladi. Uni bot jarayonining ichida
qilsak, shu vaqt davomida bot boshqa foydalanuvchilarga sekin javob
beradi. Shuning uchun bot bu buyruqni `nice` bilan alohida ishga tushiradi.
"""
import sys

from . import SHABLONLAR, render


def main() -> int:
    if len(sys.argv) != 3 or sys.argv[1] not in SHABLONLAR:
        print("foydalanish: cli <kod> <chiqish.mp4>", file=sys.stderr)
        return 2
    render(SHABLONLAR[sys.argv[1]], sys.argv[2])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
