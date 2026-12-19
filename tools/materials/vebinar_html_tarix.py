# -*- coding: utf-8 -*-
"""Tarix vebinari — HTML deck (matematika bilan bir xil shablon).

    python tools/materials/vebinar_html_tarix.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import vebinar_html as H                          # noqa: E402
import vebinar_kok_ppt_tarix as T                 # noqa: E402
from vebinar_tarix import olcha as tarix_olcha    # noqa: E402

H.FAN = "TARIX"
H.USTOZ = "Karimov Rufat"
H.ADMIN = "@nnadminnn"
H.olcha = tarix_olcha
H.MISOL_SONI = len(tarix_olcha())
H.SERTIFIKATLAR = []
H.KURS_TARKIBI = T.Q.KURS_TARKIBI
H.XARITA_45 = T.Q.XARITA_45
H.CHIQISH = H.ILDIZ / "brand" / "vebinar" / "Tarix-vebinar.html"
H.JADVAL = H.ILDIZ / "brand" / "vebinar" / "SLAYD_JADVALI_TARIX.md"


if __name__ == "__main__":
    H.qur()
