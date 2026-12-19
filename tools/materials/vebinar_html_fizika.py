# -*- coding: utf-8 -*-
"""Fizika vebinari — matematika bilan bir xil tuzilma va dizaynda.

Faqat fan sozlamalari almashadi; slayd arxetiplari, ranglar, tipografika
va ketma-ketlik `vebinar_html.py` dan meros olinadi.

    python tools/materials/vebinar_html_fizika.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import vebinar_html as H                          # noqa: E402
from vebinar_fizika import olcha as fizika_olcha  # noqa: E402

# ── Fan ─────────────────────────────────────────────────────────
H.FAN = "FIZIKA"
H.USTOZ = "Ruziyev Akram"
H.ADMIN = "@nnadminnn"
H.olcha = fizika_olcha
H.MISOL_SONI = len(fizika_olcha())

# ── Sertifikatlar ───────────────────────────────────────────────
H.SERTIFIKAT = H.ILDIZ / "brand" / "vebinar" / "sertifikat" / "fizika"
H.SERTIFIKATLAR = [
    ("odilova.jpg", "Odilova Aziza", "A+", "82,08 ball · 100%"),
    ("rustamova.jpg", "Rustamova Sitora", "A", "68,53 ball · 100%"),
    ("rayimqulova.jpg", "Rayimqulova Madina", "B", "55,83 ball · 85,89%"),
]

# ── Fizikaning 45 savol xaritasi (silabus uchun) ────────────────
H.XARITA_45 = [
    "Kinematika", "Dinamika. Nyuton qonunlari", "Saqlanish qonunlari",
    "Kinematika (murakkab)", "Dinamika. Kuchlar",
    "Dinamika. Bog'langan jismlar", "Mexanik tebranishlar",
    "Statika", "Gidro-aerostatika", "Mexanik to'lqinlar",
    "Molekulyar-kinetik nazariya", "Issiqlik hodisalari",
    "Ideal gaz qonunlari", "Termodinamika asoslari",
    "Suyuqlik va qattiq jismlar",
    "Elektrostatika", "O'zgarmas elektr toki",
    "Elektromagnit tebranishlar", "Elektr maydon kuchlanganligi",
    "Kondensatorlar", "Elektr zanjirlari",
    "Turli muhitlarda elektr toki", "Magnit maydon",
    "Amper va Lorens kuchlari", "Elektromagnit induksiya",
    "O'zgaruvchan tok", "Elektromagnit to'lqinlar",
    "Fotometriya", "Geometrik optika", "To'lqin optikasi",
    "Difraksiya va interferensiya", "Yorug'likning kvant tabiati",
    "Atom fizikasi", "Atom yadrosi", "Radioaktivlik",
    "Ochiq: kinematika", "Ochiq: saqlanish qonunlari",
    "Ochiq: gidrostatika", "Ochiq: issiqlik hodisalari",
    "Ochiq: termodinamika", "Ochiq: elektr toki",
    "Ochiq: elektromagnit tebranishlar", "Ochiq: optika",
    "Ochiq: nisbiylik nazariyasi", "Ochiq: atom fizikasi",
]

# ── Kurs tarkibi ────────────────────────────────────────────────
H.KURS_TARKIBI = [
    "Jonli darslar — har kuni, yozuvi bilan",
    "Fizikadan test bazasi",
    "Mavzu qo'llanmalari (PDF)",
    "Mock imtihon — real format, real vaqt",
    "Zaif mavzu tahlili",
]

# ── Chiqish fayllari ────────────────────────────────────────────
H.CHIQISH = H.ILDIZ / "brand" / "vebinar" / "Fizika-vebinar.html"
H.JADVAL = H.ILDIZ / "brand" / "vebinar" / "SLAYD_JADVALI_FIZIKA.md"


if __name__ == "__main__":
    H.qur()
