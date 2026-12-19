# -*- coding: utf-8 -*-
"""Eski zaxira nusxalarni tozalaydi (disk to'lib qolmasligi uchun).

Har import baza nusxasini (~107 MB) va har Excel yangilanishi kitob
nusxasini saqlaydi. Bir necha bob ketma-ket qilinsa disk to'lib
qoladi va import yarim yo'lda uziladi. Bu skript eng yangi N tasini
qoldirib, qolganini o'chiradi.

    python tools/materials/andoza/idc_tozala.py           # 3 tadan
    python tools/materials/andoza/idc_tozala.py --nechta 5
"""
from __future__ import annotations

import argparse
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]

GURUHLAR = [
    (ILDIZ / "data", "ai_ustoz_backup_*.db"),
    (ILDIZ / "mavzularboyicha" / "matematika", "*_zaxira_*.xlsx"),
]


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--nechta", type=int, default=3,
                   help="nechta eng yangi nusxa qolsin")
    p.add_argument("--tekshir", action="store_true")
    a = p.parse_args()

    jami = 0
    for kat, naqsh in GURUHLAR:
        fayllar = sorted(kat.glob(naqsh),
                         key=lambda f: f.stat().st_mtime, reverse=True)
        eski = fayllar[a.nechta:]
        hajm = sum(f.stat().st_size for f in eski) / 1048576
        print("%-28s %3d ta topildi, %3d ta o'chiriladi (%.0f MB)"
              % (naqsh, len(fayllar), len(eski), hajm))
        if not a.tekshir:
            for f in eski:
                f.unlink()
        jami += hajm
    print("Bo'shatilgan joy: %.0f MB%s"
          % (jami, " (tekshiruv)" if a.tekshir else ""))


if __name__ == "__main__":
    main()
