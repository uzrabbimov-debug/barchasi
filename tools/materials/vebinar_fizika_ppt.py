# -*- coding: utf-8 -*-
"""Fizika vebinari — «yashil efir» shablonida.

Quruvchi matematika bilan bir xil, faqat fan sozlamalari almashadi.

    python tools/materials/vebinar_fizika_ppt.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import vebinar_yashil_ppt as Q                   # noqa: E402
from vebinar_fizika import olcha as fizika_olcha  # noqa: E402

# ── Fan ─────────────────────────────────────────────────────────
Q.FAN_KATTA = "FIZIKA"
Q.FAN_QATOR = "FIZIKA · 21-AVGUST"
Q.KUN, Q.OY = "21", "avgust"

# ── Ustoz ───────────────────────────────────────────────────────
Q.USTOZ = "Ruziyev Akram"
Q.LAVOZIM = "FIZIKA USTOZI"
Q.IQTIBOS = ("«Fizikadan qiynalayotganlarning aksariyati qobiliyatsiz "
             "emas — ularga mavzu noto'g'ri tushuntirilgan.»")
Q.DALILLAR = (("16", "yillik o'qituvchilik tajribasi"),
              ("A+", "Milliy sertifikat darajasi"),
              ("83,04", "umumiy to'plagan ball"),
              ("100%", "umumiy ballga nisbatan ko'rsatkich"))

Q.NATIJALAR = (
    ("Odilova Aziza", "A+", "82,08 ball · 100%", "UZ26 910730",
     "odilova.jpg"),
    ("Rustamova Sitora", "A", "68,53 ball · 100%", "UZ26 911463",
     "rustamova.jpg"),
    ("Rayimqulova Madina", "B", "55,83 ball · 85,89%", "UZ26 910772",
     "rayimqulova.jpg"),
)
Q.SERTIFIKAT_PAPKA = Q.ILDIZ / "brand" / "vebinar" / "sertifikat" / "fizika"

# ── Aloqa ───────────────────────────────────────────────────────
Q.KANAL = "t.me/[kanal]"
Q.INSTAGRAM = "instagram.com/[instagram]"
Q.YOUTUBE = "@[youtube]"
Q.ADMIN = "@nnadminnn"

# ── Ko'prik matnlari ────────────────────────────────────────────
Q.MIKRO2 = "Qolgan 31 savolni ham shunday yopmoqchimisiz?"
Q.GAP_KATTA = "16 ta savol. Bittasi ham tasodifiy emas."
Q.GAP_PAST = "Har biri imtihonning aniq savol o'rniga mos keladi."

# ── Fizikaning 45 savol xaritasi ────────────────────────────────
Q.XARITA_45 = [
    "Kinematika",
    "Dinamika. Nyuton qonunlari va kuchlar",
    "Saqlanish qonunlari",
    "Kinematika",
    "Dinamika. Nyuton qonunlari va kuchlar",
    "Dinamika. Nyuton qonunlari va kuchlar",
    "Mexanik tebranishlar va to'lqinlar",
    "Statika va gidro-aerostatika",
    "Statika va gidro-aerostatika",
    "Mexanik tebranishlar va to'lqinlar",
    "Molekulyar-kinetik nazariya asoslari",
    "Issiqlik hodisalari va agregat holatlar",
    "Ideal gaz qonunlari",
    "Termodinamika asoslari",
    "Suyuqlik va qattiq jismlar xossalari",
    "Elektrostatika",
    "O'zgarmas elektr toki",
    "Elektromagnit tebranishlar va to'lqinlar",
    "Elektrostatika",
    "Elektrostatika",
    "O'zgarmas elektr toki",
    "Turli muhitlarda elektr toki",
    "Magnit maydon",
    "Magnit maydon",
    "Elektromagnit induksiya",
    "Elektromagnit tebranishlar va to'lqinlar",
    "Elektromagnit tebranishlar va to'lqinlar",
    "Fotometriya va geometrik optika",
    "Fotometriya va geometrik optika",
    "To'lqin optikasi",
    "To'lqin optikasi",
    "Yorug'likning kvant tabiati",
    "Atom fizikasi",
    "Atom yadrosi fizikasi",
    "Atom yadrosi fizikasi",
    "Kinematika",
    "Saqlanish qonunlari",
    "Statika va gidro-aerostatika",
    "Issiqlik hodisalari va agregat holatlar",
    "Termodinamika asoslari",
    "O'zgarmas elektr toki",
    "Elektromagnit tebranishlar va to'lqinlar",
    "Fotometriya va geometrik optika",
    "Maxsus nisbiylik nazariyasi",
    "Atom fizikasi",
]

# ── Manba va chiqish ────────────────────────────────────────────
Q.olcha = fizika_olcha
Q.FORMULA_PAPKA = Q.ILDIZ / "brand" / "vebinar" / "_formula_yashil_fizika"
Q.CHIQISH = Q.ILDIZ / "brand" / "vebinar" / "Fizika-vebinar-21-avgust.pptx"


if __name__ == "__main__":
    Q.qur()
