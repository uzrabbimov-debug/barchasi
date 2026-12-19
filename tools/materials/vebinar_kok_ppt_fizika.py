# -*- coding: utf-8 -*-
"""Fizika vebinari — matematika bilan bir xil tuzilma va dizaynda, PPTX.

    python tools/materials/vebinar_kok_ppt_fizika.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import vebinar_kok_ppt as Q                       # noqa: E402
import vebinar_html_fizika as F                   # noqa: E402
from vebinar_fizika import olcha as fizika_olcha  # noqa: E402

Q.FAN = "FIZIKA"
Q.USTOZ = "Ruziyev Akram"
Q.ADMIN = "@nnadminnn"
Q.olcha = fizika_olcha

# sertifikat, silabus va kurs tarkibi HTML wrapper'idan olinadi —
# ikkala formatda bir xil bo'lishi uchun
Q.SERTIFIKAT = F.H.SERTIFIKAT
Q.SERTIFIKATLAR = F.H.SERTIFIKATLAR
Q.XARITA_45 = F.H.XARITA_45
Q.KURS_TARKIBI = F.H.KURS_TARKIBI

Q.FORMULA_PAPKA = Q.ILDIZ / "brand" / "vebinar" / "_formula_kok_fizika"
Q.CHIQISH = Q.ILDIZ / "brand" / "vebinar" / "Fizika-vebinar.pptx"


if __name__ == "__main__":
    Q.qur()
